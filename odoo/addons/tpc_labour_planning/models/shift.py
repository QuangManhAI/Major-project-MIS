from datetime import datetime, time, timedelta

import pytz

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from . import planning_algo as algo
from .sales_forecast import DEFAULT_TZ


class TpcShift(models.Model):
    _name = "tpc.shift"
    _description = "Ca làm việc"
    _inherit = ["mail.thread"]
    _order = "date, hour_from, station_id"

    name = fields.Char(compute="_compute_name", store=True)
    company_id = fields.Many2one("res.company", "Cửa hàng", required=True, index=True,
                                 default=lambda s: s.env.company)
    forecast_id = fields.Many2one("tpc.sales.forecast", "Ngày dự báo", ondelete="set null", index=True)
    template_id = fields.Many2one("tpc.shift.template", "Khung ca")
    date = fields.Date("Ngày", required=True, index=True)
    station_id = fields.Many2one("hr.skill", "Quầy", required=True)
    hour_from = fields.Float("Bắt đầu", required=True)
    hour_to = fields.Float("Kết thúc", required=True)
    hours = fields.Float("Số giờ", compute="_compute_hours", store=True, aggregator="sum")
    start_datetime = fields.Datetime("Từ", compute="_compute_datetimes", store=True)
    end_datetime = fields.Datetime("Đến", compute="_compute_datetimes", store=True)
    employee_id = fields.Many2one("hr.employee", "Nhân viên", index=True, tracking=True,
                                  domain="[('company_id', '=', company_id)]")
    user_id = fields.Many2one(related="employee_id.user_id", store=True)
    state = fields.Selection([("draft", "Nháp"), ("published", "Đã công bố"), ("cancelled", "Đã huỷ")],
                             default="draft", required=True, tracking=True)
    is_unfilled = fields.Boolean("Thiếu người", compute="_compute_unfilled", store=True)
    warning = fields.Char("Cảnh báo", compute="_compute_unfilled", store=True)

    @api.depends("date", "station_id", "hour_from", "hour_to")
    def _compute_name(self):
        for s in self:
            if s.date and s.station_id:
                s.name = (f"{s.station_id.name} {s.date.strftime('%d/%m')} "
                          f"{_fmt(s.hour_from)}–{_fmt(s.hour_to)}")
            else:
                s.name = False

    @api.depends("hour_from", "hour_to")
    def _compute_hours(self):
        for s in self:
            s.hours = max(s.hour_to - s.hour_from, 0.0)

    @api.depends("date", "hour_from", "hour_to")
    def _compute_datetimes(self):
        tz = pytz.timezone(self.env.user.tz or DEFAULT_TZ)
        for s in self:
            if not s.date:
                s.start_datetime = s.end_datetime = False
                continue
            base = datetime.combine(s.date, time.min)
            s.start_datetime = _to_utc(tz, base + timedelta(hours=s.hour_from))
            s.end_datetime = _to_utc(tz, base + timedelta(hours=s.hour_to))

    @api.depends("employee_id", "state")
    def _compute_unfilled(self):
        for s in self:
            s.is_unfilled = s.state == "draft" and not s.employee_id
            s.warning = "Thiếu NV đạt quầy" if s.is_unfilled else False

    # ------------------------------------------------------------------ ràng buộc
    @api.constrains("employee_id", "station_id", "date", "hour_from", "hour_to", "state")
    def _check_assignment(self):
        for s in self.filtered(lambda x: x.employee_id and x.state != "cancelled"):
            emp = s.employee_id
            if s.station_id not in emp.tpc_station_ids:
                raise ValidationError(_("%(emp)s chưa đạt quầy %(st)s nên không thể xếp vào ca này.",
                                        emp=emp.name, st=s.station_id.name))
            same_day = self.search([("id", "!=", s.id), ("employee_id", "=", emp.id), ("date", "=", s.date),
                                    ("state", "!=", "cancelled")])
            if any(algo.overlaps(s.hour_from, s.hour_to, o.hour_from, o.hour_to) for o in same_day):
                raise ValidationError(_("%s đã có ca trùng giờ ngày %s.", emp.name, s.date.strftime("%d/%m/%Y")))
            week = algo.week_key(s.date)
            week_shifts = self.search([("employee_id", "=", emp.id), ("state", "!=", "cancelled"),
                                       ("date", ">=", week), ("date", "<", week + timedelta(days=7))])
            total = sum(week_shifts.mapped("hours"))
            if emp.tpc_max_hours_week and total > emp.tpc_max_hours_week + 1e-6:
                raise ValidationError(_("%(emp)s vượt giờ tối đa/tuần (%(t).1f/%(m).1f giờ).",
                                        emp=emp.name, t=total, m=emp.tpc_max_hours_week))
            if s._employee_on_leave(emp, s.date):
                raise ValidationError(_("%s có đơn nghỉ đã duyệt ngày %s.", emp.name, s.date.strftime("%d/%m/%Y")))

    def _employee_on_leave(self, employee, day):
        tz = pytz.timezone(self.env.user.tz or DEFAULT_TZ)
        start = _to_utc(tz, datetime.combine(day, time.min))
        end = start + timedelta(days=1)
        return bool(self.env["hr.leave"].sudo().search_count([
            ("employee_id", "=", employee.id), ("state", "=", "validate"),
            ("date_from", "<", end), ("date_to", ">", start)]))

    # ------------------------------------------------------------------ hành động
    def action_publish(self):
        """Công bố ca. Chặn nếu trong các ca được chọn còn ca chưa có người (UC12)."""
        drafts = self.filtered(lambda s: s.state == "draft")
        empty = drafts.filtered(lambda s: not s.employee_id)
        if empty:
            raise UserError(_("Còn %s ca chưa có người. Hãy gán người hoặc huỷ các ca này "
                              "(lọc 'Thiếu người') trước khi công bố.", len(empty)))
        drafts.write({"state": "published"})
        for emp, shifts in drafts.grouped("employee_id").items():
            if emp.user_id:
                lines = "<br/>".join(s.name for s in shifts.sorted(lambda x: (x.date, x.hour_from)))
                shifts[:1].message_notify(partner_ids=emp.user_id.partner_id.ids,
                                          subject="Lịch ca mới đã công bố", body=f"Ca của bạn:<br/>{lines}")
        return True

    def action_cancel(self):
        self.write({"state": "cancelled"})
        return True

    def action_reset_draft(self):
        self.filtered(lambda s: s.state == "cancelled").write({"state": "draft"})
        return True


def _fmt(h):
    return f"{int(h):02d}:{int(round((h % 1) * 60)):02d}"


def _to_utc(tz, naive_local):
    return tz.localize(naive_local).astimezone(pytz.utc).replace(tzinfo=None)
