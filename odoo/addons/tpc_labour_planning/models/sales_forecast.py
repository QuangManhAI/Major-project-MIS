from datetime import datetime, time, timedelta

import pytz

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from . import planning_algo as algo

DEFAULT_TZ = "Asia/Ho_Chi_Minh"


def day_bounds_utc(env, day):
    """Đầu và cuối một ngày theo giờ Việt Nam, đổi sang UTC (naive) để so với trường Datetime."""
    tz = pytz.timezone(env.user.tz or DEFAULT_TZ)
    start = tz.localize(datetime.combine(day, time.min)).astimezone(pytz.utc).replace(tzinfo=None)
    return start, start + timedelta(days=1)


class TpcSalesForecast(models.Model):
    """Một dòng = một ngày của một cửa hàng: dự báo, giờ đề xuất, giờ thực tế, %COL."""
    _name = "tpc.sales.forecast"
    _description = "Dự báo doanh thu và giờ công theo ngày"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, company_id"
    _rec_name = "date"

    company_id = fields.Many2one("res.company", "Cửa hàng", required=True, index=True,
                                 default=lambda s: s.env.company)
    currency_id = fields.Many2one(related="company_id.currency_id")
    date = fields.Date("Ngày", required=True, index=True)
    weekday = fields.Selection([(str(i), n) for i, n in enumerate(
        ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"])],
        string="Thứ", compute="_compute_weekday", store=True)
    forecast_sales = fields.Monetary("Doanh thu dự báo", tracking=True)
    is_estimated = fields.Boolean("Dự báo ước tính", readonly=True,
                                  help="Không có dự báo, hệ thống lấy trung bình cùng thứ của 4 tuần gần nhất")
    actual_sales = fields.Monetary("Doanh thu thực tế", tracking=True)
    bp_target = fields.Monetary("Doanh thu kế hoạch (BP)")
    forecast_wh_file = fields.Float("Forecast WH (file DN)", help="Cột Forecast WH trong file doanh nghiệp, để đối chiếu")
    actual_wh_input = fields.Float("Actual WH nhập tay", help="Dùng khi chưa có dữ liệu chấm công")

    required_hours = fields.Float("Giờ đề xuất", compute="_compute_required_hours", store=True)
    attendance_hours = fields.Float("Giờ chấm công", readonly=True)
    actual_hours = fields.Float("Giờ thực tế", compute="_compute_metrics", store=True)
    variance_hours = fields.Float("Chênh lệch giờ", compute="_compute_metrics", store=True,
                                  help="Giờ thực tế − giờ đề xuất; dương là thừa giờ")
    labour_cost = fields.Monetary("Chi phí nhân công", compute="_compute_metrics", store=True)
    col_actual = fields.Float("%COL thực tế", compute="_compute_metrics", store=True, digits=(6, 4),
                              aggregator="avg")
    col_planned = fields.Float("%COL theo đề xuất", compute="_compute_metrics", store=True, digits=(6, 4),
                               aggregator="avg")
    productivity = fields.Float("Productivity (đ/giờ)", compute="_compute_metrics", store=True, aggregator="avg")
    over_threshold = fields.Boolean("Vượt ngưỡng %COL", compute="_compute_metrics", store=True)
    alert_sent = fields.Boolean("Đã cảnh báo", readonly=True, copy=False)
    shift_ids = fields.One2many("tpc.shift", "forecast_id", "Ca làm việc")
    shift_count = fields.Integer(compute="_compute_shift_count")
    unfilled_count = fields.Integer("Ca thiếu người", compute="_compute_shift_count")

    _sql_constraints = [
        ("company_date_uniq", "unique(company_id, date)", "Mỗi cửa hàng chỉ có một dòng dự báo cho một ngày."),
    ]

    @api.depends("date")
    def _compute_weekday(self):
        for r in self:
            r.weekday = str(r.date.weekday()) if r.date else False

    def _min_hours(self):
        self.ensure_one()
        templates = self.env["tpc.shift.template"].search([("company_id", "=", self.company_id.id)])
        templates = templates.filtered(lambda t: t.applies_to(self.date)) if self.date else templates
        return algo.min_hours_from_templates([{"min_staff": t.min_staff, "hours": t.hours} for t in templates])

    @api.depends("forecast_sales", "date", "company_id.tpc_col_target", "company_id.tpc_avg_wage_hour",
                 "company_id.tpc_hours_method", "company_id.tpc_productivity_target")
    def _compute_required_hours(self):
        for r in self:
            c = r.company_id
            r.required_hours = algo.required_hours(
                r.forecast_sales, c.tpc_col_target, c.tpc_avg_wage_hour, method=c.tpc_hours_method,
                productivity_target=c.tpc_productivity_target, min_hours=r._min_hours() if r.date else 0.0)

    @api.depends("attendance_hours", "actual_wh_input", "actual_sales", "required_hours",
                 "company_id.tpc_avg_wage_hour", "company_id.tpc_alert_threshold")
    def _compute_metrics(self):
        for r in self:
            wage = r.company_id.tpc_avg_wage_hour
            r.actual_hours = r.attendance_hours or r.actual_wh_input
            cost, col, prod = algo.labour_metrics(r.actual_sales, r.actual_hours, wage)
            r.labour_cost = cost
            r.col_actual = col
            r.productivity = prod
            r.col_planned = (r.required_hours * wage / r.actual_sales) if r.actual_sales else 0.0
            r.variance_hours = r.actual_hours - r.required_hours if r.actual_hours else 0.0
            r.over_threshold = bool(r.actual_sales and col > r.company_id.tpc_alert_threshold)

    def _compute_shift_count(self):
        for r in self:
            r.shift_count = len(r.shift_ids.filtered(lambda s: s.state != "cancelled"))
            r.unfilled_count = len(r.shift_ids.filtered(lambda s: s.state == "draft" and not s.employee_id))

    def action_recompute_hours(self):
        """Tính lại giờ đề xuất sau khi sửa định mức hoặc khung ca mẫu."""
        self.env.add_to_compute(self._fields["required_hours"], self)
        self._recompute_recordset(["required_hours"])
        self.modified(["required_hours"])
        self.flush_recordset()
        return True

    # ------------------------------------------------------------------ chấm công
    def action_refresh_attendance(self):
        """Cộng giờ chấm công (hr.attendance) của nhân viên cửa hàng trong ngày."""
        Attendance = self.env["hr.attendance"].sudo()
        for r in self:
            start, end = day_bounds_utc(self.env, r.date)
            atts = Attendance.search([("employee_id.company_id", "=", r.company_id.id),
                                      ("check_in", ">=", start), ("check_in", "<", end),
                                      ("check_out", "!=", False)])
            r.attendance_hours = round(sum(atts.mapped("worked_hours")), 2)
        return True

    # ------------------------------------------------------------------ dự báo ước tính
    @api.model
    def suggest_missing_forecasts(self, company, date_from, date_to):
        """Tạo/điền dự báo còn thiếu bằng trung bình cùng thứ 4 tuần trước (UC11, luồng phụ 2a)."""
        history_recs = self.search([("company_id", "=", company.id), ("actual_sales", ">", 0),
                                    ("date", ">=", date_from - timedelta(days=28)), ("date", "<", date_to)])
        history = {h.date: h.actual_sales for h in history_recs}
        day, done = date_from, self.browse()
        while day <= date_to:
            rec = self.search([("company_id", "=", company.id), ("date", "=", day)], limit=1)
            if not rec or not rec.forecast_sales:
                value = algo.suggest_forecast(history, day)
                if value:
                    vals = {"forecast_sales": value, "is_estimated": True}
                    if rec:
                        rec.write(vals)
                    else:
                        rec = self.create(dict(vals, company_id=company.id, date=day))
                    done |= rec
            day += timedelta(days=1)
        return done

    # ------------------------------------------------------------------ cảnh báo
    def action_send_col_alert(self):
        """Gửi một email tổng hợp cho người nhận cảnh báo của từng cửa hàng, ghi chú vào từng ngày
        và giao việc cần làm 'Xem lại xếp ca' cho quản lý cửa hàng. Ngày đã cảnh báo không gửi lại."""
        todo = self.filtered(lambda r: r.over_threshold and not r.alert_sent)
        if not todo:
            raise UserError(_("Không có ngày nào vượt ngưỡng %COL cần cảnh báo."))
        todo._send_alerts()
        return True

    def _send_alerts(self):
        activity_type = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        for company in self.company_id:
            days = self.filtered(lambda r: r.company_id == company).sorted("date")
            threshold = company.tpc_alert_threshold * 100
            rows = "".join(
                f"<tr><td>{d.date.strftime('%d/%m/%Y')}</td><td style='text-align:right'>{d.col_actual * 100:.2f}%</td>"
                f"<td style='text-align:right'>{d.actual_hours:,.1f}</td><td style='text-align:right'>{d.required_hours:,.1f}</td></tr>"
                for d in days)
            body = (f"<p>Cửa hàng <b>{company.name}</b> có {len(days)} ngày %COL vượt ngưỡng {threshold:.2f}%.</p>"
                    "<table border='1' cellpadding='4' style='border-collapse:collapse'>"
                    "<tr><th>Ngày</th><th>%COL</th><th>Giờ thực tế</th><th>Giờ đề xuất</th></tr>"
                    f"{rows}</table><p>Vui lòng xem lại xếp ca các ngày tới.</p>")
            emails = [u.email for u in company.tpc_alert_user_ids if u.email]
            if emails:
                self.env["mail.mail"].sudo().create({
                    "subject": f"[TPC] Cảnh báo %COL – {company.name} – {len(days)} ngày",
                    "body_html": body, "email_to": ",".join(emails),
                    "email_from": company.email or self.env.user.email_formatted,
                })
            for d in days:
                d.message_post(body=f"Cảnh báo: %COL {d.col_actual * 100:.2f}% vượt ngưỡng {threshold:.2f}%.")
            manager = company.tpc_store_manager_id or (company.tpc_alert_user_ids[:1])
            if manager and activity_type:
                days[0].activity_schedule(
                    activity_type_id=activity_type.id, user_id=manager.id,
                    summary=f"Xem lại xếp ca: {len(days)} ngày vượt %COL",
                    note=", ".join(d.date.strftime("%d/%m") for d in days))
            days.write({"alert_sent": True})

    @api.model
    def _cron_daily_col(self):
        """Tác vụ 23:00: cập nhật giờ chấm công 7 ngày gần nhất và gửi cảnh báo ngày vượt ngưỡng."""
        today = fields.Date.context_today(self)
        recs = self.search([("date", ">=", today - timedelta(days=7)), ("date", "<=", today)])
        recs.action_refresh_attendance()
        pending = recs.filtered(lambda r: r.over_threshold and not r.alert_sent)
        if pending:
            pending._send_alerts()

    # ------------------------------------------------------------------ điều hướng
    def action_open_shifts(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id("tpc_labour_planning.action_tpc_shift")
        action["domain"] = [("forecast_id", "=", self.id)]
        action["context"] = {"default_forecast_id": self.id, "default_date": self.date}
        return action

    def action_generate_shifts(self):
        return {
            "type": "ir.actions.act_window", "res_model": "tpc.shift.generate", "view_mode": "form",
            "target": "new", "context": {"default_forecast_ids": self.ids},
        }
