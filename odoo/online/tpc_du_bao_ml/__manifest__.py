{
    "name": "TPC Dự báo ML và xếp ca (Odoo Online)",
    "version": "1.0",
    "summary": "Dự báo doanh thu 7 ngày (Extra Trees huấn luyện offline, suy luận hằng ngày) và tự xếp ca trong Odoo",
    "description": """
Phân hệ DỮ LIỆU (chỉ XML) của nhóm 7, nhập qua Ứng dụng → Nhập phân hệ. Cần cài trước tpc_labour_online.
- Extra Trees (60 cây) huấn luyện offline bằng sklearn (train_ml_model.py), cây nhúng vào phân hệ; Odoo chỉ suy luận:
  mỗi đêm tính đặc trưng từ doanh thu mới nhất, dự báo 7 ngày sau ngày thực tế cuối cùng (cửa sổ trượt theo ngày).
- Từ doanh thu dự báo: nhu cầu người theo giờ × quầy, dựng ca 4–8 giờ, gán nhân viên theo quầy,
  giờ tối đa tuần, ≤ 6 ngày/tuần, nghỉ ≥ 12 giờ, nghỉ phép đã duyệt (thay CP-SAT bằng thuật toán tham lam).
- An toàn dữ liệu: chỉ thêm trường mới và mô hình mới; chỉ ghi đè Doanh thu dự báo ở dòng do phân hệ tạo
  hoặc dòng còn trống; không đụng ngày đã có ca của người khác hay ca đã công bố; chỉ xoá ca nháp tên "TPC ML" của chính nó.
""",
    "author": "Nhóm 7 – HTTTQL",
    "category": "Human Resources",
    "license": "LGPL-3",
    "depends": ["tpc_labour_online", "planning", "hr_holidays"],
    "data": [
        "data/models.xml",
        "security/ir.access.csv",
        "data/server_actions.xml",
        "data/cron.xml",
        "views/views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": False,
}
