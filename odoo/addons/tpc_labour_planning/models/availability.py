from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TpcAvailability(models.Model):
    """Lịch rảnh nhân viên tự khai. Ngày không khai được coi là rảnh cả ngày,
    nhưng nếu trong tuần đã khai ít nhất một khung thì chỉ xếp vào các khung đã khai."""
    _name = "tpc.availability"
    _description = "Lịch rảnh của nhân viên"
    _order = "date, hour_from"

    employee_id = fields.Many2one("hr.employee", "Nhân viên", required=True, index=True,
                                  default=lambda s: s.env.user.employee_id)
    company_id = fields.Many2one(related="employee_id.company_id", store=True)
    date = fields.Date("Ngày", required=True)
    hour_from = fields.Float("Từ", required=True, default=8.0)
    hour_to = fields.Float("Đến", required=True, default=22.0)
    note = fields.Char("Ghi chú")

    @api.constrains("hour_from", "hour_to")
    def _check_hours(self):
        for a in self:
            if not 0 <= a.hour_from < a.hour_to <= 24:
                raise ValidationError("Giờ rảnh: 'Từ' phải trước 'Đến' và trong khoảng 0–24.")
