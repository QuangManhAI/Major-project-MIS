from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TpcShiftTemplate(models.Model):
    _name = "tpc.shift.template"
    _description = "Khung ca mẫu"
    _order = "company_id, hour_from, station_id"

    name = fields.Char("Tên khung ca", required=True)
    company_id = fields.Many2one("res.company", "Cửa hàng", required=True, default=lambda s: s.env.company)
    station_id = fields.Many2one("hr.skill", "Quầy", required=True,
                                 domain="[('skill_type_id.name', '=', 'Quầy làm việc')]")
    hour_from = fields.Float("Bắt đầu", required=True)
    hour_to = fields.Float("Kết thúc", required=True)
    hours = fields.Float("Số giờ", compute="_compute_hours", store=True)
    is_peak = fields.Boolean("Cao điểm")
    weight = fields.Float("Tỷ trọng giờ công", default=1.0,
                          help="Phần giờ công đề xuất của ngày chia cho khung này theo tỷ lệ với tổng tỷ trọng")
    min_staff = fields.Integer("Số NV tối thiểu", default=1)
    weekday_ids = fields.Char("Áp dụng thứ", default="0123456",
                              help="Chuỗi thứ áp dụng: 0 = thứ Hai … 6 = Chủ nhật")
    active = fields.Boolean(default=True)

    @api.depends("hour_from", "hour_to")
    def _compute_hours(self):
        for t in self:
            t.hours = max(t.hour_to - t.hour_from, 0.0)

    @api.constrains("hour_from", "hour_to", "min_staff", "weight", "weekday_ids")
    def _check_values(self):
        for t in self:
            if not 0 <= t.hour_from < t.hour_to <= 24:
                raise ValidationError(f"Khung ca '{t.name}': giờ bắt đầu phải trước giờ kết thúc, trong 0–24.")
            if t.min_staff < 0 or t.weight < 0:
                raise ValidationError(f"Khung ca '{t.name}': số NV tối thiểu và tỷ trọng không được âm.")
            if t.weekday_ids and not set(t.weekday_ids) <= set("0123456"):
                raise ValidationError(f"Khung ca '{t.name}': 'Áp dụng thứ' chỉ gồm các chữ số 0–6.")

    def applies_to(self, day):
        self.ensure_one()
        return str(day.weekday()) in (self.weekday_ids or "0123456")
