# tpc_labour_planning – Xếp ca theo dự báo doanh thu (Odoo 18 Community)

Phân hệ add-on (Python) do nhóm 7 tự viết cho đồ án HTTTQL – The Pizza Company. Hiện thực quy trình TO-BE P3 (xếp ca) và P4 (theo dõi %COL hằng ngày).

## Chức năng
| Yêu cầu | Chức năng | Nơi trong mã |
|---|---|---|
| FR10 | Nhập dự báo từ .xlsx đúng mẫu đang dùng; nhập lại không trùng (khoá cửa hàng + ngày) | `wizard/forecast_import.py` |
| FR11 | Giờ đề xuất = doanh thu dự báo × %COL mục tiêu ÷ lương bình quân/giờ (hoặc ÷ năng suất 330.000 đ/giờ), không thấp hơn giờ tối thiểu của các khung ca | `models/planning_algo.py::required_hours` |
| FR12 | Đề xuất ca nháp: chỉ người đạt quầy, không trùng ca, không vượt giờ tối đa/tuần, loại người có đơn nghỉ đã duyệt, theo lịch rảnh, ưu tiên người ít giờ | `wizard/shift_generate.py`, `planning_algo.assign` |
| FR13 | Chặn công bố khi còn ca trống | `models/shift.py::action_publish` |
| FR14 | “Ca của tôi” cho nhân viên (chỉ ca đã công bố của mình) | `views/shift_views.xml`, `security/security.xml` |
| FR15 | Nhân viên khai lịch rảnh | `models/availability.py` |
| FR16 | In bảng ca tuần (PDF) | `report/shift_week_report.xml` |
| FR17–18 | Giờ thực tế từ Chấm công; %COL, Productivity theo ngày | `models/sales_forecast.py` |
| FR19 | Tác vụ 23:00: cập nhật chấm công 7 ngày, gửi email + việc cần làm khi vượt ngưỡng (mỗi ngày chỉ cảnh báo một lần) | `_cron_daily_col`, `data/cron.xml` |
| FR20, FR22 | Pivot/biểu đồ theo thứ, tháng, cửa hàng; view SQL `tpc_labour_report` cho Power BI | `models/labour_report.py` |
| UC11-2a | Thiếu dự báo: trung bình cùng thứ 4 tuần gần nhất, đánh dấu “ước tính” | `suggest_missing_forecasts` |

Phân quyền 3 nhóm: Nhân viên → Quản lý cửa hàng → Quản lý khu vực; dữ liệu tách theo cửa hàng (mỗi cửa hàng là một công ty).

## Cài đặt (Docker, thư mục `odoo/`)
```bash
docker compose up -d
docker compose exec odoo odoo -d tpc_hr -i tpc_labour_planning --stop-after-init   # cài
docker compose restart odoo
```
Sau đó: Thiết lập → Công ty → tab “Định mức nhân công”; Nhân công TPC → Cấu hình → Khung ca mẫu; gán kỹ năng loại “Quầy làm việc” cấp “Đạt” cho nhân viên.

## Kiểm thử
```bash
# 19 bài kiểm thử thuật toán, không cần Odoo:
py -m unittest discover -s odoo/tests_offline -v
# 14 bài kiểm thử trong Odoo (CSDL riêng, không đụng dữ liệu thật):
docker compose exec odoo odoo -d test_tpc -i tpc_labour_planning --test-tags /tpc_labour_planning --stop-after-init
```

## Power BI
Chạy `scripts/powerbi_readonly.sql` để tạo tài khoản chỉ đọc, rồi trong Power BI: Get Data → PostgreSQL → máy chủ, CSDL `tpc_hr` → chọn view `tpc_labour_report` (và bảng `tpc_shift` nếu cần).
