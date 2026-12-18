{
    "name": "TPC Chấm công theo ca (P4, Odoo Online)",
    "version": "1.0",
    "summary": "Đối chiếu chấm công Kiosk với ca Planning: đi muộn, về sớm, vắng, thiếu check-out; gán mã PIN Kiosk",
    "description": """
Phân hệ DỮ LIỆU (chỉ XML) của nhóm 7 – Đồ án HTTTQL, nhập trên Odoo Online qua
Ứng dụng → Nhập phân hệ (bật chế độ nhà phát triển). Cần cài trước tpc_labour_online.
- Trên mỗi ca Planning: giờ check-in/out thực tế, giờ làm thực tế, số phút đi muộn/về sớm
  và trạng thái chuyên cần (Đúng giờ, Đi muộn, Về sớm, Muộn & về sớm, Thiếu check-out, Vắng).
- Hành động "Đối chiếu chấm công" trên danh sách ca và tác vụ tự động 23:05 cho 7 ngày gần nhất.
- Màn hình "Chuyên cần theo ca (P4)": danh sách, pivot, biểu đồ giờ xếp ca so với giờ thực tế.
- Hành động "Gán mã PIN Kiosk" trên danh sách nhân viên (PIN = 1000 + ID, chỉ gán khi chưa có).
""",
    "author": "Nhóm 7 – HTTTQL",
    "category": "Human Resources",
    "license": "LGPL-3",
    "depends": ["tpc_labour_online", "hr_attendance", "planning"],
    "data": [
        "data/fields.xml",
        "data/server_actions.xml",
        "data/cron.xml",
        "views/views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": False,
}
