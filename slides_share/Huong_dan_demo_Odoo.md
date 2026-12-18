![1797500381297](image/Huong_dan_demo_Odoo/1797500381297.png)

# Hướng dẫn demo hệ thống trên Odoo – Nhóm 7

Hệ thống: **https://edu-tpc.odoo.com** (Odoo Online 20, công ty "The Pizza Company") · Thời lượng: **bản đầy đủ khoảng 15 phút**, bản rút gọn 8 phút (các bước đánh dấu ⭐).

Demo đi theo vòng dữ liệu P1 → P7, rồi kết thúc bằng phần Machine Learning và xếp ca tối ưu. Mỗi bước gồm: **vào đâu**, **làm gì**, **nói gì**, và **lưu ý**.

> Tên menu viết theo giao diện tiếng Việt. Nếu Odoo hiển thị hơi khác, tìm theo tên ứng dụng ở màn hình chính.

---

## 0. Chuẩn bị (làm trước buổi demo 15 phút)

| Việc                                                                                                                                                                          | Vì sao                                                                  |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ |
| Đăng nhập bằng tài khoản có quyền quản trị (Nhân sự, Kế hoạch, Bảng lương, Kế toán)                                                                         | Thiếu quyền thì không thấy menu Đối chiếu %COL và Bảng lương |
| **Hồ sơ người dùng → Múi giờ = Asia/Ho_Chi_Minh**, ngôn ngữ Tiếng Việt                                                                                       | Sai múi giờ thì ca 9:00 sẽ hiện thành 2:00                         |
| Mở sẵn các tab theo thứ tự: Tuyển dụng · eLearning · Kế hoạch · Nhân công TPC · Ngày nghỉ · Đánh giá · Bảng lương · Kế toán · Bảng điều khiển | Đỡ mất thời gian chuyển trang                                       |
| Zoom trình duyệt 90%, tắt thông báo hệ điều hành                                                                                                                      | Màn hình chiếu thấy đủ cột                                        |
| Mở thư mục ảnh dự phòng: `bao_cao_7_inter/images/` và `notebooks/latek/figures/`                                                                                    | Odoo Online có thể chậm hoặc giới hạn truy cập                    |
| Không đăng nhập cùng lúc từ nhiều máy                                                                                                                                 | Odoo Online có thể tạm khóa vì "quá nhiều yêu cầu"              |

### Những thao tác KHÔNG làm trong buổi demo

| Thao tác                                                                        | Hậu quả                                                                                        |
| -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| "Đề xuất ca trống cho Planning" trên tuần 03 – 09/08 hoặc 31/08 – 06/09 | Sinh thêm ca trùng với ca đã có                                                            |
| "Tạo hợp đồng lương mới" ở Đánh giá                                   | Hợp đồng 2026 đã tạo rồi (Thảo đã 8,8 triệu), bấm lại sẽ tạo trùng               |
| "Áp lương BQ/giờ cho P4" ở Đối chiếu %COL                                | Đổi đơn giá 40.254 đ/giờ của cả công ty, làm thay đổi mọi con số %COL trên slide |
| Hủy hoặc đặt lại đợt lương tháng 8                                     | Mất 25 bút toán đã ghi sổ                                                                  |
| Bấm Publish tuần 03 – 09/08                                                   | Đây là lịch "trước" dùng để so sánh trên slide                                        |

---

## 1. ⭐ P1 – Tuyển dụng (1 phút)

**Vào:** Tuyển dụng → vị trí đang tuyển → xem dạng Kanban.

**Làm:**

1. Chỉ các cột giai đoạn: 20 ứng viên trải từ "Mới" tới "Hợp đồng đã ký".
2. Mở một ứng viên → tab nguồn (UTM): Facebook, website, giới thiệu…
3. Chỉ một ứng viên đã ký hợp đồng → nút **Nhân viên** (đã thành hồ sơ nhân viên).

**Nói:** "Ứng viên nhận việc được chuyển thành hồ sơ nhân viên, không phải nhập lại. Mỗi nhân viên có mã TPC001 – 049."

## 2. P2 – Đào tạo và kỹ năng quầy (1 phút)

**Vào:** eLearning → danh sách khóa học.

**Làm:**

1. Mở khóa "Bếp – Make line": bài học, quiz, chứng nhận.
2. Chuyển sang **Nhân viên** → mở một nhân viên bếp → tab **Kỹ năng**: kỹ năng trạm ở mức "Đạt".
3. Tab **Kế hoạch** của nhân viên: vai trò Planning tương ứng.

**Nói:** "Có 6 khóa: 5 khóa theo quầy và 1 khóa An toàn vệ sinh thực phẩm cho cả 26 người, tổng 51 lượt ghi danh. Kỹ năng trạm đạt thì mới được xếp vào vai trò đó ở P3."

## 3. ⭐ P3 – Xếp ca theo dự báo (2 phút)

**Vào:** Nhân công TPC → **Dự báo & giờ công**.

**Làm:**

1. Lọc tuần 03 – 09/08/2026. Chỉ các cột: Doanh thu dự báo · Giờ tối thiểu · **Giờ đề xuất** (tự tính = doanh thu × 13,65% ÷ 40.254).
2. Mở **Kế hoạch** (Planning) → tuần 03 – 09/08 → xem theo Vai trò: 226 ca (88 đã công bố, 138 ca nháp chưa có người).
3. Chọn các ca → Hành động → **"Kiểm tra ca trống trước khi công bố"** → hệ thống báo còn ca chưa có người, chặn công bố.

**Nói:** "Giờ đề xuất đi thẳng từ doanh thu dự báo. Auto Plan gán người theo vai trò và kỹ năng, ca trống thì không cho công bố."

**Lưu ý:** chỉ xem, không chạy "Đề xuất ca trống cho Planning".

## 4. P4 – Chấm công và %COL hằng ngày (1,5 phút)

**Vào:** Chấm công → **Chế độ Kiosk**.

**Làm:**

1. Cho xem màn hình kiosk: nhân viên chọn tên, nhập PIN. **Không cần chấm thật.**
2. Nhân công TPC → **Báo cáo %COL**: %COL thực tế theo ngày, các ngày vượt ngưỡng được tô.
3. (Bản đầy đủ) Bật chế độ nhà phát triển → Thiết lập → Kỹ thuật → **Hành động theo lịch** → "TPC: %COL hằng ngày và cảnh báo (23:00)".

**Nói:** "Mỗi 23:00 hệ thống tự tính %COL. Vượt ngưỡng thì gửi email và giao việc cho quản lý cửa hàng."

## 5. ⭐ P5 – Nghỉ phép (1 phút)

**Vào:** Ngày nghỉ → Quản lý → Tất cả đơn.

**Làm:**

1. Mở đơn của **Lý Phương Thảo**: nghỉ không lương 08 – 09/12/2026, trạng thái **Đã duyệt**.
2. Phần phân bổ: 25 phân bổ 12 ngày phép năm 2026, cộng dồn mỗi tháng. Các phân bổ này đang **chờ duyệt**, nên nói là "đã lập, chờ cán bộ ngày nghỉ duyệt".
3. Mở **Kế hoạch** → tuần 07 – 13/12: hai ngày nghỉ hiện trên dòng của Thảo.

**Nói:** "Đơn duyệt xong hiện ngay trên lịch ca, quản lý không xếp nhầm người nghỉ. Nghỉ không lương sẽ tự trừ ở P7."

## 6. ⭐ P6 – Đánh giá và tăng lương (1,5 phút)

**Vào:** Nhân công TPC → **Chấm điểm đánh giá (P6)**.

**Làm:**

1. Danh sách 25 phiếu năm 2025: điểm, xếp loại A/B/C/D, lương đề xuất, chi phí tăng.
2. Mở phiếu của **Thảo**: 95,5 điểm, loại A, đề xuất thăng **Tổ trưởng phục vụ**.
3. Nhân công TPC → Cấu hình → **Thang lương sàn**: 19 chức danh, 6,6 – 18 triệu đ.
4. Mở hồ sơ Thảo → hợp đồng từ 01/01/2026: **8.800.000 đ**, chức danh mới.

**Nói:** "Quản lý chỉ nhập 4 ô điểm, hệ thống tính xếp loại và lương mới. Duyệt xong thì hợp đồng 01/01 được tạo tự động. Quỹ lương 2026 tăng 7,04%."

**Lưu ý:** không bấm "Tạo hợp đồng lương mới".

## 7. ⭐ P7 – Lương, sổ cái, đối chiếu %COL (2 phút)

**Vào:** Bảng lương → **Đợt lương** → "thg 8 2026".

**Làm:**

1. Đợt lương có 25 phiếu, trạng thái đã thanh toán. Mở phiếu của Thảo: lương gộp, các khoản BHXH, BHYT, BHTN, thuế TNCN và thực lĩnh.
2. Kế toán → Bút toán → tìm **SLR/2026/08**: 25 bút toán, tổng **Nợ 622 = 286.328.575 đ**.
3. Nhân công TPC → **Đối chiếu %COL (P7)** → "The Pizza Company 08/2026": **%COL sổ cái 18,71%** so với ước tính P4 15,47%.

**Nói:** "Bảng lương ghi sổ một lần, kế toán không nhập lại. %COL thật lấy từ TK 622. Chênh 3,24 điểm vì đơn giá P4 chưa gồm 23,5% doanh nghiệp đóng. Lương ở đây là dữ liệu giả lập nên 18,71% chỉ minh họa cách đối chiếu."

**Tùy chọn (chỉ khi nhóm đã thống nhất):** Kế toán → bút toán nháp "Chi lương tháng 08/2026 qua Techcombank" (Nợ 334 / Có 112) → **Ghi sổ**. Đây là việc đang ghi "còn lại" ở slide Tổng kết. Nếu bấm thì nhớ sửa slide.

## 8. ⭐ Dashboard (1 phút)

**Vào:** Bảng điều khiển → nhóm Nhân sự → **"TPC – Nhân công & %COL: Trước và Sau"**.

**Làm:** chỉ các ô: tháng 8 làm 5.882 giờ so với định mức 4.863 giờ · %COL thực tế 15,47% · %COL nếu xếp theo đề xuất 12,79%.

**Nói:** "Cột Trước là số thật. Cột Sau là mô phỏng nếu xếp theo đề xuất. Dashboard đọc trực tiếp dữ liệu Odoo."

## 9. ⭐ Machine Learning và xếp ca tối ưu (3 phút)

**Vào:** Nhân công TPC → **Dự báo & giờ công** → lọc 31/08 – 06/09/2026.

**Làm:**

1. Chỉ 7 dòng mới. Mở dòng **01/09**: doanh thu dự báo 78,6 triệu → giờ đề xuất 266,5 giờ. Kéo xuống chatter: ghi chú "Nguồn dự báo: mô hình ML, huấn luyện đến CN 30/08/2026".
2. Mở dòng **31/08**: chatter ghi ML dự báo 59,7 triệu, TPC dự báo 28,0 triệu, **thực tế 54,5 triệu**.
3. Mở **Kế hoạch** → tuần **31/08 – 06/09** → xem theo Nhân viên: **249 ca nháp**, ghi chú "Tối ưu CP-SAT (dự báo ML)", 42 nhân viên, ca dài 4 – 8 tiếng, bắt đầu so le.
4. Chuyển sang xem theo Vai trò, mở thứ Bảy 05/09: phục vụ tăng dần tới cao điểm tối, không có khoảng trống 14 – 17h.
5. Bấm "tuần trước" về tuần 03 – 09/08 để so: lịch cũ dồn người buổi trưa, có khoảng trống buổi chiều.
6. (Tùy chọn) Chỉnh một ca bằng cách kéo thả, rồi giải thích: "Quản lý chỉnh xong mới bấm **Publish**." Chỉ bấm Publish thật nếu nhóm muốn gửi lịch cho nhân viên.

**Nói:** "Mỗi chủ nhật, một lệnh `python notebooks/van_hanh_tuan.py` huấn luyện lại mô hình, ghi dự báo vào Odoo và xếp ca tối ưu dưới dạng ca nháp. Odoo vẫn là nơi tác nghiệp, quản lý vẫn là người duyệt."

**(Bản đầy đủ) Chạy trực tiếp script** trên máy đã cài môi trường, trong thư mục dự án:

```bash
python notebooks/van_hanh_tuan.py --sunday 2026-08-30
```

Khoảng 30 giây sẽ in ra bảng dự báo 7 ngày và dòng `CP-SAT: OPTIMAL | gap 0.00% | ... 249 ca`. Script chỉ ghi file CSV trong `notebooks/output/`, không ghi vào Odoo, nên chạy lại bao nhiêu lần cũng an toàn.

---

## Bản rút gọn 8 phút

P1 (1') → P3 (2') → P5 (1') → P6 (1') → P7 (1,5') → Dashboard (0,5') → ML + xếp ca (1'). Bỏ eLearning, kiosk và cron. Ở phần ML chỉ làm bước 1, 3 và 5.

## Khi gặp sự cố

| Sự cố                                              | Cách xử lý                                                                        |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------ |
| "Rate limit exceeded / Keep calm and breathe deeply" | Đợi 1 – 2 phút, chuyển sang ảnh dự phòng, nói tiếp phần đang trình bày |
| Ca hiển thị lệch 7 tiếng                         | Sửa múi giờ người dùng thành Asia/Ho_Chi_Minh rồi tải lại trang            |
| Không thấy menu Nhân công TPC                    | Tài khoản thiếu quyền. Đăng nhập tài khoản quản trị                       |
| Lịch tuần 31/08 trống                             | Kiểm tra bộ lọc (bỏ "Ca của tôi"), chọn đúng tuần 31/08 – 06/09/2026      |
