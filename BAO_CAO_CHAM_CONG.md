# Báo cáo hiện trạng tính năng chấm công – TPC

> Cập nhật: 17/12/2026 · Số liệu kiểm tra trực tiếp trên Odoo online `edu-tpc.odoo.com`

## 1. Tóm tắt

Quy trình chấm công P4 **đã hoàn thành ở mức Kiosk** (báo cáo nhóm, mục 5.7.4 và 6.3): nhân viên chọn tên và nhập PIN trên màn hình Kiosk của Odoo (máy tính bảng đặt tại quán), dữ liệu vào `hr.attendance`, tác vụ 23:00 cộng giờ công và gửi cảnh báo %COL. Phần **chưa có** là tích hợp thiết bị chấm công riêng (vân tay/thẻ) qua API. Đây là **phần mở rộng**, không phải lỗ hổng.

- **Đã có và đã kiểm thử:** Kiosk "chọn tên + PIN" (4 nhân viên thử nghiệm, Huỳnh Ngọc Hân check-in thành công), nút "Cập nhật giờ chấm công", tác vụ 23:00, "Gửi cảnh báo %COL" (22/31 ngày tháng 08/2026 vượt 13,65%, gửi email và tạo việc "Xem lại xếp ca").
- **Còn thiếu:** PIN mới gán cho 4/49 nhân viên; chưa đối chiếu chấm công với 249 ca tối ưu tuần 31/08 – 06/09/2026 (đã viết phân hệ `odoo/online/tpc_cham_cong`, chờ nhập lên Odoo; số liệu chấm công mô phỏng 01–06/09 đã có); chưa tích hợp máy chấm công qua API (chính báo cáo nhóm cũng ghi ở phần hạn chế là "chưa tích hợp API thời gian thực").
- **Đề xuất mở rộng:** máy chấm công giả lập (API kiểu ZKTeco) cùng bộ đồng bộ đẩy vào Odoo, chạy **song song** với Kiosk, khoảng 2–3 ngày công. Khi xong, hệ thống khép kín vòng: ML dự báo → xếp ca tối ưu → chấm công → so sánh kế hoạch với thực tế.

---

## 2. Hiện trạng

Dữ liệu chấm công vào `hr.attendance` từ Kiosk Odoo (chọn tên + PIN) hoặc import Excel. Sau đó nút "Cập nhật giờ chấm công" (hoặc tác vụ 23:00) cộng giờ vào bảng Dự báo & giờ công TPC và gửi cảnh báo.

```
Kiosk (tên + PIN) / import Excel ──► hr.attendance ──► [nút "Cập nhật giờ chấm công" / 23:00]
                                                        │
                                                        ▼
                         x_tpc_forecast: Giờ chấm công → Giờ thực tế → Chi phí nhân công
                                         → %COL thực tế → Vượt ngưỡng %COL
```

### 2.1. Thành phần đã có

| Thành phần | Vị trí | Người làm | Ngày |
|---|---|---|---|
| Kiosk chấm công Odoo, chế độ "chọn tên thủ công + mã PIN"; PIN thử nghiệm cho 4 nhân viên (báo cáo nhóm, mục 5.7.4, Hình 5.31–5.33) | Cấu hình ứng dụng Chấm công trên Odoo online | Nhóm 7 | trước 05/12/2026 |
| "Gửi cảnh báo %COL": gắn nhãn "Đã cảnh báo", ghi log phiếu ngày, tạo việc "Xem lại xếp ca", gửi email quản lý (Hình 5.34–5.35) | Server action trên Odoo online | Nhóm 7 | trước 05/12/2026 |
| Trường *Giờ chấm công* (`x_attendance_hours`) trên `x_tpc_forecast` | `odoo/online/build_online_module.py` | uyenctm6956-web | 03/12/2026 |
| Nút "Cập nhật giờ chấm công": cộng `worked_hours` của các lượt chấm công đã có giờ ra, theo cửa hàng và ngày | `build_online_module.py` (`action_tpc_refresh_attendance`) | uyenctm6956-web | 03/12/2026 |
| Tác vụ tự chạy 23:00 gọi nút trên | `build_online_module.py` | uyenctm6956-web | 03/12/2026 |
| Chuỗi tính toán: Giờ thực tế → Chi phí nhân công → %COL thực tế → Vượt ngưỡng %COL | các trường compute trên `x_tpc_forecast` | uyenctm6956-web | 03/12/2026 |
| File chấm công mẫu 1 ngày (03/08/2026) để demo | `odoo/online/import/build_du_lieu_mo_phong.py` → `08_cham_cong_mau.xlsx` | uyenctm6956-web | 05/12/2026 |
| 249 ca nháp tuần 31/08 – 06/09/2026 từ bộ xếp ca tối ưu | Odoo Planning (`planning.slot`) | Code: QuangManhAI; đẩy lên Odoo: myuyen22706 | 13/12/2026 |

### 2.2. Dữ liệu chấm công trên Odoo (kiểm tra ngày 17/12/2026)

- **26 bản ghi** `hr.attendance`:
  - 23 bản ghi của 20 nhân viên ngày 03/08/2026 (dữ liệu mẫu import);
  - 3 bản ghi của Huỳnh Ngọc Hân ngày 04–05/12/2026: đây là các lượt **kiểm thử Kiosk** trong mục 5.7.4 (một lượt chỉ dài 18 giây, check-in rồi check-out ngay để chụp màn hình).
- 24 bản ghi do tài khoản myuyen22706 tạo; 2 bản ghi do một tài khoản khác mà quyền MCP không xem được tên.
- **Cập nhật 18/12/2026:** tài khoản hoanggsonn3112 đã tạo **253 bản ghi chấm công mô phỏng** (lô `x_tpc_batch = DEMO-CC-2026-09`, ngày tạo 17/12/2026) cho 01/09 – 06/09/2026. Trong đó 57 bản ghi là phần Odoo tự tách ra (tăng ca). Số liệu này phủ 196/211 ca; các ca còn lại không có chấm công (vắng). Ngày 31/08/2026 (38 ca) chưa có chấm công mô phỏng.
- Chỉ **4/49 nhân viên** có mã PIN (ví dụ Huỳnh Ngọc Hân: 1038), đúng như cấu hình thử nghiệm trong báo cáo. Mã PIN dùng cho cả Kiosk lẫn việc ghép lượt quẹt từ máy với nhân viên.
- Cảnh báo 22 ngày tháng 08/2026 tính trên giờ công thực tế từ file Excel của doanh nghiệp (Actual WH), không phải từ chấm công Kiosk.

---

## 3. Khoảng trống

Luồng Kiosk → %COL → cảnh báo đã chạy được. Các khoảng trống dưới đây là để **nâng cấp**: mở rộng Kiosk ra toàn bộ nhân viên, so chấm công với lịch ca tối ưu, và bổ sung kênh máy chấm công (phần báo cáo nhóm tự ghi là hạn chế "chưa tích hợp API thời gian thực").

| # | Khoảng trống | Hậu quả | Ưu tiên |
|---|---|---|---|
| 1 | Chỉ 4/49 nhân viên có mã PIN | 45 nhân viên còn lại chưa chấm công Kiosk được, cũng chưa ghép được lượt quẹt từ máy | **Cao** |
| 2 | Không so chấm công với ca đã xếp (`planning.slot`) | Không đo được đi muộn, về sớm, vắng ca; không đánh giá được lịch tối ưu | **Cao** |
| 3 | ~~Chưa có chấm công cho tuần 31/08 – 06/09/2026~~ Đã có số liệu mô phỏng 01–06/09 (lô DEMO-CC-2026-09); còn thiếu 31/08 | Đủ để chạy đối chiếu và so %COL khi áp lịch ML + tối ưu | Thấp |
| 4 | Chưa tích hợp máy chấm công qua API (giả lập hay thật) | Chỉ có kênh Kiosk; chưa có phần tích hợp hệ thống, đúng hạn chế báo cáo đã nêu | Trung bình |
| 5 | Không lưu log thô lượt quẹt | Không truy vết được khi số giờ sai | Trung bình |
| 6 | Không xử lý ngoại lệ: quên check-out, quẹt trùng, mã lạ | Nút hiện tại bỏ qua lượt thiếu giờ ra nên giờ công bị thiếu mà không ai biết | Trung bình |
| 7 | Không có báo cáo chuyên cần | Quản lý không thấy ai hay đi muộn, ca nào thiếu người | Trung bình |

---

## 4. Kiến trúc đề xuất

Cần thêm 4 phần (đánh dấu ★): máy chấm công giả lập, bộ đồng bộ (bridge), log chấm công thô và báo cáo chuyên cần. Kiosk giữ nguyên, chạy song song như một kênh chấm công thứ hai. Các phần mới nối vào đúng chỗ đã có: bridge chỉ cần tạo `hr.attendance` giống Kiosk, phần còn lại do nút "Cập nhật giờ chấm công" và tác vụ 23:00 xử lý.

```
┌──────────── Cửa hàng – mạng LAN ────────────┐        ┌──────── Odoo online (cloud) ────────┐
│                                             │  API   │                                     │
│  ★ Máy chấm công giả lập    ★ Bộ đồng bộ    │ ─────► │  ★ Log chấm công thô                │
│    API kiểu ZKTeco     ──►    (bridge)      │        │    x_tpc_cham_cong_log              │
│    GET /api/attlog            5 phút/lần    │ ─────► │    hr.attendance                    │
│    nút "Quẹt thẻ" demo        ghép vào/ra   │        │      │ nút / 23:00                  │
│    theo lịch ca tối ưu        lọc trùng     │        │      ▼                              │
│                               PIN → NV      │        │    Dự báo & giờ công → %COL         │
│                               UTC+7 → UTC   │        │    planning.slot (249 ca tối ưu)    │
│                                             │        │      │  + hr.attendance             │
└─────────────────────────────────────────────┘        │      ▼                              │
                                                       │  ★ Báo cáo chuyên cần               │
                                                       │    kế hoạch vs thực tế              │
                                                       └─────────────────────────────────────┘
```

Bridge chạy trên máy tính cửa hàng, cùng mạng LAN với máy chấm công, vì máy thật (ZKTeco, Hikvision) thường không gọi thẳng lên cloud được. Odoo online không cài được module Python tự viết, nên bridge ghi dữ liệu qua API.

### 4.1. Yêu cầu chức năng

| Mã | Yêu cầu | Thành phần |
|---|---|---|
| YC1 | Trả log quẹt qua `GET /api/attlog?from=…`; mỗi lượt gồm mã PIN, thời gian, loại vào/ra | Máy giả lập |
| YC2 | Sinh lượt quẹt theo 249 ca tối ưu, kèm lỗi cố ý: đi muộn 5–15 phút, quên quẹt ra, quẹt trùng, mã lạ | Máy giả lập |
| YC3 | Kéo log mới từ lần đồng bộ trước, 5 phút/lần; chạy lại không tạo bản ghi trùng | Bridge |
| YC4 | Ghép vào/ra theo nhân viên và ngày; bỏ qua quẹt lặp trong 2 phút; đổi giờ UTC+7 sang UTC | Bridge |
| YC5 | Ghi mọi lượt quẹt vào log thô với trạng thái: Hợp lệ, Thiếu giờ ra, Trùng, Không khớp nhân viên | Odoo (`x_tpc_cham_cong_log`) |
| YC6 | Tạo `hr.attendance` cho cặp hợp lệ, rồi gọi "Cập nhật giờ chấm công" | Bridge → Odoo |
| YC7 | So với `planning.slot`: đi muộn, về sớm, vắng ca; dashboard kế hoạch so với thực tế | Odoo |
| YC8 | Gán mã PIN cho đủ 49 nhân viên | Odoo (dữ liệu) |

### 4.2. Phương án nhẹ hơn

Dùng Automation rule kiểu "On webhook" của Odoo: máy giả lập POST thẳng vào URL do Odoo cấp, server action tạo `hr.attendance`. Không cần bridge, nhưng kém sát thực tế và khó xử lý ngoại lệ (YC4, YC5).

---

## 5. Kế hoạch, demo và rủi ro

Ước tính 2–3 ngày công, làm theo thứ tự để lúc nào cũng có bản chạy được.

### 5.1. Các bước

- [ ] **Ngày 1:** gán mã PIN cho 49 nhân viên; tạo model log `x_tpc_cham_cong_log`; viết máy giả lập sinh lượt quẹt từ lịch ca tối ưu.
- [ ] **Ngày 2:** viết bộ đồng bộ (ghép vào/ra, lọc trùng, đánh dấu thiếu giờ ra), ghi `hr.attendance`, gọi "Cập nhật giờ chấm công".
- [ ] **Ngày 3:** đối chiếu với `planning.slot` (đi muộn, về sớm, vắng ca); dashboard chuyên cần và kế hoạch so với thực tế.

Cấu trúc thư mục gợi ý:

```
chamcong/
├── may_gia_lap.py      # FastAPI giả lập máy chấm công (YC1, YC2)
├── sync_cham_cong.py   # bridge đồng bộ vào Odoo (YC3–YC6)
└── README.md           # cách chạy demo
```

### 5.2. Kịch bản demo (khoảng 2 phút)

1. Mở trang máy giả lập, bấm "Quẹt thẻ" cho 3 nhân viên, trong đó 1 người đi muộn 10 phút.
2. Chạy bộ đồng bộ (hoặc chờ chu kỳ 5 phút).
3. Vào Odoo: thấy lượt chấm công mới, log gắn cờ "Đi muộn", %COL thực tế của ngày cập nhật và cảnh báo nếu vượt ngưỡng.

### 5.3. Rủi ro và lưu ý

- **Odoo online không cài được module Python tự viết.** Bộ đồng bộ phải chạy ngoài Odoo và ghi qua API; model log tạo bằng trường tùy chỉnh `x_` như các model TPC hiện có.
- **Dữ liệu Odoo dùng chung cả nhóm.** Ghi log và chấm công thử vào tuần 31/08 – 06/09/2026, gắn nhãn để xóa được; **giữ nguyên** 3 lượt Kiosk ngày 04–05/12 vì là bằng chứng kiểm thử trong báo cáo.
- **API key** đọc từ `.env` (đã gitignore), dùng tài khoản riêng có quyền tối thiểu; không đưa key vào code hay báo cáo.
- **Múi giờ:** Odoo lưu giờ UTC, máy chấm công ghi giờ Việt Nam (UTC+7). Bộ đồng bộ phải đổi giờ, nếu không lượt quẹt ca tối sẽ rơi sang ngày khác.
- **Câu hỏi mở:** nhóm chọn phương án bridge hay webhook; ai giữ tài khoản API dành cho bộ đồng bộ.
