{
    "name": "TPC Chấm công – bổ sung Kiosk/App (P4, Odoo Online)",
    "version": "1.0",
    "summary": "Cập nhật bảng Chuyên cần và Log quẹt thẻ (phần Chấm công máy) từ lượt chấm Kiosk / app điện thoại",
    "description": """
Phân hệ DỮ LIỆU (chỉ XML) của nhóm 7 – Đồ án HTTTQL, nhập trên Odoo Online qua
Ứng dụng → Nhập phân hệ (bật chế độ nhà phát triển). Cần cài trước tpc_labour_online.

BỔ SUNG cho phần "Chấm công máy" đã có trên Odoo (bảng x_tpc_chuyen_can và x_tpc_cham_cong_log,
máy giả lập ZK-SIM-Q1, lô DEMO-CC-2026-09). Phân hệ này KHÔNG tạo bảng, trường hay màn hình mới,
chỉ ghi thêm vào hai bảng đó:
- Hành động "Cập nhật chuyên cần": với mỗi ca Planning đã bắt đầu, so lượt chấm công (hr.attendance)
  với giờ ca, tạo hoặc cập nhật dòng Chuyên cần của ca đó (Đúng giờ, Đi muộn, Về sớm, Đi muộn và về sớm,
  Thiếu giờ ra, Vắng ca; cho phép lệch 5 phút). Lượt chấm Kiosk / app được ghi vào Log quẹt thẻ
  với máy "KIOSK-APP".
- Hành động "Cập nhật chuyên cần 7 ngày" (menu và danh sách Chấm công) và tác vụ tự động 23:05.
- Chỉ xử lý ca từ 07/09/2026: không sửa, không xoá dữ liệu tuần demo 31/08 – 06/09/2026.
""",
    "author": "Nhóm 7 – HTTTQL",
    "category": "Human Resources",
    "license": "LGPL-3",
    "depends": ["tpc_labour_online", "hr_attendance", "planning"],
    "data": [
        "data/server_actions.xml",
        "data/cron.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": False,
}
