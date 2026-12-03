from odoo import fields, models, tools


class TpcLabourReport(models.Model):
    """View SQL tổng hợp theo ngày – dùng cho pivot/graph trong Odoo và cho Power BI
    (Power BI đọc thẳng view `tpc_labour_report` trong PostgreSQL bằng tài khoản chỉ đọc)."""
    _name = "tpc.labour.report"
    _description = "Báo cáo nhân công theo ngày"
    _auto = False
    _order = "date desc"

    date = fields.Date("Ngày", readonly=True)
    company_id = fields.Many2one("res.company", "Cửa hàng", readonly=True)
    weekday = fields.Char("Thứ", readonly=True)
    forecast_sales = fields.Float("Doanh thu dự báo", readonly=True)
    actual_sales = fields.Float("Doanh thu thực tế", readonly=True)
    required_hours = fields.Float("Giờ đề xuất", readonly=True)
    actual_hours = fields.Float("Giờ thực tế", readonly=True)
    excess_hours = fields.Float("Giờ thừa", readonly=True)
    labour_cost = fields.Float("Chi phí nhân công", readonly=True)
    planned_cost = fields.Float("Chi phí theo đề xuất", readonly=True)
    scheduled_hours = fields.Float("Giờ đã xếp ca", readonly=True)
    unfilled_shifts = fields.Integer("Ca thiếu người", readonly=True)
    over_threshold = fields.Boolean("Vượt ngưỡng", readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT f.id, f.date, f.company_id, f.weekday,
                       f.forecast_sales, f.actual_sales, f.required_hours, f.actual_hours,
                       CASE WHEN f.actual_hours > 0 THEN f.actual_hours - f.required_hours ELSE 0 END AS excess_hours,
                       f.labour_cost,
                       f.required_hours * c.tpc_avg_wage_hour AS planned_cost,
                       COALESCE(s.scheduled_hours, 0) AS scheduled_hours,
                       COALESCE(s.unfilled, 0) AS unfilled_shifts,
                       f.over_threshold
                  FROM tpc_sales_forecast f
                  JOIN res_company c ON c.id = f.company_id
             LEFT JOIN (SELECT forecast_id,
                               SUM(hours) FILTER (WHERE state = 'published') AS scheduled_hours,
                               COUNT(*) FILTER (WHERE state = 'draft' AND employee_id IS NULL) AS unfilled
                          FROM tpc_shift GROUP BY forecast_id) s ON s.forecast_id = f.id
            )""")
