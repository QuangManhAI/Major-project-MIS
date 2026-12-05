{
    "name": "TPC Nhân sự mở rộng (P5–P7, Odoo Online)",
    "version": "1.0",
    "summary": "Chấm điểm đánh giá và lương đề xuất (P6), tự hoàn tất cấp hai đơn nghỉ ngắn (P5), đối chiếu %COL thực tế từ sổ cái (P7)",
    "description": """
Phân hệ DỮ LIỆU (chỉ XML) của nhóm 7 – Đồ án HTTTQL, nhập trên Odoo Online qua
Ứng dụng → Nhập phân hệ (bật chế độ nhà phát triển). Cần cài trước tpc_labour_online.
- P6: bốn ô điểm, điểm tổng, xếp loại, % tăng, thăng chức, lương đề xuất, chi phí tăng thêm cả năm
  trên phiếu đánh giá; lương sàn trên vị trí công việc; hành động "Tạo hợp đồng lương mới".
- P5: quy tắc tự động hoàn tất cấp hai cho đơn nghỉ từ 3 ngày trở xuống.
- P7: mô hình Đối chiếu %COL, hành động "Tính %COL thực tế" (chi phí TK 622 / doanh thu thực tế),
  cập nhật lương bình quân một giờ cho P4 và tạo việc cần làm khi lệch quá ngưỡng.
""",
    "author": "Nhóm 7 – HTTTQL",
    "category": "Human Resources",
    "license": "LGPL-3",
    "depends": ["tpc_labour_online", "hr_appraisal", "hr_holidays", "hr_payroll", "account", "base_automation"],
    "data": [
        "data/fields_appraisal.xml",
        "data/model_col.xml",
        "security/ir.access.csv",
        "data/server_actions.xml",
        "data/automation.xml",
        "views/views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": False,
}
