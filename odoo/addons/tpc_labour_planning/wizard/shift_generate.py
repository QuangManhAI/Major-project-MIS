from datetime import timedelta

from odoo import _, fields, models
from odoo.exceptions import UserError

from ..models import planning_algo as algo


class TpcShiftGenerate(models.TransientModel):
    """Đề xuất ca nháp cho các ngày dự báo được chọn (UC12)."""
    _name = "tpc.shift.generate"
    _description = "Đề xuất ca nháp"

    forecast_ids = fields.Many2many("tpc.sales.forecast", string="Các ngày", required=True)
    replace_drafts = fields.Boolean("Xoá ca nháp cũ của các ngày này", default=True)
    result = fields.Text("Kết quả", readonly=True)

    def action_generate(self):
        self.ensure_one()
        Shift = self.env["tpc.shift"]
        Template = self.env["tpc.shift.template"]
        if self.replace_drafts:
            Shift.search([("forecast_id", "in", self.forecast_ids.ids), ("state", "=", "draft")]).unlink()

        total_created = total_empty = 0
        for company, forecasts in self.forecast_ids.grouped("company_id").items():
            templates = Template.search([("company_id", "=", company.id)])
            if not templates:
                raise UserError(_("Cửa hàng %s chưa có khung ca mẫu.", company.name))
            # tpc_station_ids là trường tính không lưu nên lọc bằng Python
            employees = self.env["hr.employee"].search([("company_id", "=", company.id)]).filtered(
                "tpc_station_ids")
            emp_data = self._employee_data(employees, forecasts)
            slot_vals = {}
            slots = []
            for fc in forecasts.sorted("date"):
                day_templates = templates.filtered(lambda t: t.applies_to(fc.date))
                alloc = algo.allocate_slots(fc.required_hours, [
                    {"id": t.id, "hours": t.hours, "weight": t.weight, "min_staff": t.min_staff}
                    for t in day_templates])
                # Khung cao điểm xếp trước để người rảnh được ưu tiên cho giờ đông khách
                for tmpl_id, people in sorted(alloc, key=lambda a: not Template.browse(a[0]).is_peak):
                    t = Template.browse(tmpl_id)
                    for k in range(people):
                        key = (fc.id, t.id, k)
                        slots.append({"key": key, "date": fc.date, "station": t.station_id.id,
                                      "hour_from": t.hour_from, "hour_to": t.hour_to})
                        slot_vals[key] = {"company_id": company.id, "forecast_id": fc.id, "template_id": t.id,
                                          "date": fc.date, "station_id": t.station_id.id,
                                          "hour_from": t.hour_from, "hour_to": t.hour_to}
            assignment = algo.assign(slots, emp_data)
            vals_list = [dict(slot_vals[s["key"]], employee_id=assignment[s["key"]] or False) for s in slots]
            Shift.create(vals_list)
            total_created += len(vals_list)
            total_empty += sum(1 for v in vals_list if not v["employee_id"])

        hours = sum(self.forecast_ids.mapped("required_hours"))
        self.result = (f"Đã tạo {total_created} ca nháp cho {len(self.forecast_ids)} ngày "
                       f"(giờ đề xuất {hours:,.1f}).\n"
                       f"Ca thiếu người: {total_empty}. Lọc 'Thiếu người' để gán tay hoặc huỷ trước khi công bố.")
        return {"type": "ir.actions.act_window", "res_model": self._name, "res_id": self.id,
                "view_mode": "form", "target": "new"}

    def action_open_shifts(self):
        action = self.env["ir.actions.act_window"]._for_xml_id("tpc_labour_planning.action_tpc_shift")
        action["domain"] = [("forecast_id", "in", self.forecast_ids.ids)]
        action["context"] = {"search_default_group_date": 1}
        return action

    def _employee_data(self, employees, forecasts):
        """Dữ liệu đầu vào cho thuật toán: quầy đạt, giờ đã có trong tuần, ca đã có, ngày nghỉ, lịch rảnh."""
        dates = forecasts.mapped("date")
        d_from = algo.week_key(min(dates))
        d_to = algo.week_key(max(dates)) + timedelta(days=6)
        existing = self.env["tpc.shift"].search([("employee_id", "in", employees.ids), ("state", "!=", "cancelled"),
                                                 ("date", ">=", d_from), ("date", "<=", d_to)])
        avail = self.env["tpc.availability"].search([("employee_id", "in", employees.ids),
                                                     ("date", ">=", d_from), ("date", "<=", d_to)])
        Shift = self.env["tpc.shift"]
        out = []
        for emp in employees:
            week_hours, busy = {}, {}
            for s in existing.filtered(lambda x: x.employee_id == emp):
                wk = algo.week_key(s.date)
                week_hours[wk] = week_hours.get(wk, 0.0) + s.hours
                busy.setdefault(s.date, []).append((s.hour_from, s.hour_to))
            emp_avail = avail.filtered(lambda a: a.employee_id == emp)
            availability = None
            if emp_avail:
                availability = {}
                for a in emp_avail:
                    availability.setdefault(a.date, []).append((a.hour_from, a.hour_to))
            out.append({
                "id": emp.id,
                "stations": set(emp.tpc_station_ids.ids),
                "max_week_hours": emp.tpc_max_hours_week or 48,
                "week_hours": week_hours,
                "busy": busy,
                "leave_dates": {d for d in dates if Shift._employee_on_leave(emp, d)},
                "availability": availability,
            })
        return out
