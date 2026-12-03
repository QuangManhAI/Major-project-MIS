from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    """Mỗi cửa hàng là một công ty con; định mức nhân công đặt trên hồ sơ cửa hàng."""
    _inherit = "res.company"

    tpc_store_code = fields.Char("Mã cửa hàng", help="Ví dụ LVS, PXL – dùng làm tiền tố mã nhân viên")
    tpc_col_target = fields.Float("%COL mục tiêu", default=0.1365, digits=(6, 4),
                                  help="Tỷ lệ 0–1. Mục tiêu công ty giao: 13,65%")
    tpc_productivity_target = fields.Float("Năng suất mục tiêu (đ/giờ)", default=330000)
    tpc_avg_wage_hour = fields.Float("Lương bình quân/giờ (đ)", default=40254,
                                     help="Lấy từ sheet Store Performance; P7 cập nhật hằng tháng")
    tpc_hours_method = fields.Selection(
        [("col", "Theo %COL mục tiêu"), ("productivity", "Theo năng suất mục tiêu")],
        string="Cách tính giờ đề xuất", default="col", required=True)
    tpc_alert_threshold = fields.Float("Ngưỡng cảnh báo %COL", default=0.1365, digits=(6, 4))
    tpc_alert_user_ids = fields.Many2many(
        "res.users", "tpc_company_alert_user_rel", "company_id", "user_id",
        string="Người nhận cảnh báo", help="Quản lý cửa hàng và quản lý khu vực")
    tpc_store_manager_id = fields.Many2one("res.users", "Quản lý cửa hàng",
                                           help="Người nhận việc cần làm 'Xem lại xếp ca'")

    @api.constrains("tpc_col_target", "tpc_alert_threshold", "tpc_avg_wage_hour", "tpc_productivity_target")
    def _check_tpc_targets(self):
        for c in self:
            if not 0 < c.tpc_col_target < 1 or not 0 < c.tpc_alert_threshold < 1:
                raise ValidationError("%COL mục tiêu và ngưỡng cảnh báo phải nằm trong khoảng 0–1 (13,65% = 0,1365).")
            if c.tpc_avg_wage_hour <= 0 or c.tpc_productivity_target <= 0:
                raise ValidationError("Lương bình quân/giờ và năng suất mục tiêu phải lớn hơn 0.")
