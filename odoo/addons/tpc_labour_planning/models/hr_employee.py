from odoo import api, fields, models

STATION_TYPE_XMLID = "tpc_labour_planning.skill_type_station"


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    tpc_employee_code = fields.Char("Mã NV", index=True, copy=False)
    tpc_employment_type = fields.Selection([("ft", "Toàn thời gian"), ("pt", "Bán thời gian")],
                                           string="Loại hợp đồng", default="pt")
    tpc_max_hours_week = fields.Float("Giờ tối đa/tuần", default=30)
    tpc_station_ids = fields.Many2many(
        "hr.skill", string="Quầy đã đạt", compute="_compute_tpc_station_ids",
        help="Kỹ năng thuộc loại 'Quầy làm việc' ở cấp độ 100% (Đạt). Chỉ các quầy này được xếp ca.")

    _sql_constraints = [
        ("tpc_employee_code_uniq", "unique(tpc_employee_code, company_id)", "Mã nhân viên đã tồn tại trong cửa hàng."),
    ]

    @api.onchange("tpc_employment_type")
    def _onchange_tpc_employment_type(self):
        self.tpc_max_hours_week = 48 if self.tpc_employment_type == "ft" else 30

    @api.depends("employee_skill_ids.skill_id", "employee_skill_ids.skill_level_id.level_progress")
    def _compute_tpc_station_ids(self):
        station_type = self.env.ref(STATION_TYPE_XMLID, raise_if_not_found=False)
        for emp in self:
            if not station_type:
                emp.tpc_station_ids = False
                continue
            emp.tpc_station_ids = emp.employee_skill_ids.filtered(
                lambda s: s.skill_type_id == station_type and s.skill_level_id.level_progress >= 100
            ).skill_id
