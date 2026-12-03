{
    "name": "TPC Labour Planning – Xếp ca theo dự báo doanh thu",
    "version": "18.0.1.0.0",
    "summary": "Dự báo doanh thu, giờ công đề xuất, xếp ca theo kỹ năng quầy, báo cáo %COL hằng ngày",
    "description": """
Phân hệ do nhóm 7 (Đồ án HTTTQL) tự phát triển cho The Pizza Company:
- Import dự báo doanh thu từ file Excel đúng mẫu cửa hàng đang dùng
- Tính giờ công đề xuất theo %COL mục tiêu (hoặc năng suất mục tiêu)
- Đề xuất ca nháp: chỉ gán nhân viên đã đạt quầy, không trùng ca, không vượt giờ tối đa,
  loại nhân viên có đơn nghỉ đã duyệt, tôn trọng lịch rảnh
- Chặn công bố lịch còn ca trống; nhân viên xem "Ca của tôi"
- Báo cáo %COL, Productivity theo ngày; cảnh báo tự động lúc 23:00
- In bảng ca tuần (PDF); view SQL cho Power BI
""",
    "author": "Nhóm 7 – HTTTQL",
    "category": "Human Resources",
    "license": "LGPL-3",
    "depends": ["mail", "hr", "hr_skills", "hr_attendance", "hr_holidays"],
    "external_dependencies": {"python": ["openpyxl"]},
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/skill_data.xml",
        "data/cron.xml",
        "views/res_company_views.xml",
        "views/hr_employee_views.xml",
        "views/sales_forecast_views.xml",
        "views/shift_template_views.xml",
        "views/shift_views.xml",
        "views/availability_views.xml",
        "views/labour_report_views.xml",
        "wizard/forecast_import_views.xml",
        "wizard/shift_generate_views.xml",
        "report/shift_week_report.xml",
        "views/menus.xml",
    ],
    "demo": ["data/shift_template_demo.xml"],
    "application": True,
    "installable": True,
}
