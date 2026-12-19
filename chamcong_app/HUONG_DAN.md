# App máy chấm công TPC (điện thoại đóng vai máy chấm công)

App Android cho nhân viên **chọn tên → nhập PIN** để vào ca / ra ca. App gọi thẳng **API Kiosk có sẵn của Odoo**, không cần server trung gian, không cần API key (giống chế độ đẩy ADMS của máy ZKTeco). Bản ghi vào Odoo là `hr.attendance` với kiểu chấm công *Kiosk*, sau đó module `tpc_cham_cong_bo_sung` so với ca đã xếp và ghi kết quả vào bảng *Chuyên cần* và *Log quẹt thẻ* (app **Nhân công TPC → Chấm công máy**).

```
[Điện thoại – app]  ── HTTPS, JSON-RPC ──►  Odoo /hr_attendance/manual_selection  →  hr.attendance
```

## Chức năng

| Màn hình | Nội dung |
|---|---|
| Máy chấm công | Đồng hồ, ngày; danh sách nhân viên lấy từ Odoo kèm mã TPC (chấm xanh = đang trong ca); ô tìm theo tên (gõ không dấu cũng được) hoặc mã: gõ `007` hay `tpc007` đều ra TPC007 |
| Nhập PIN | Bàn phím số; ghi rõ sẽ VÀO CA hay RA CA; để quên 20 giây tự quay lại |
| Kết quả | Xanh lá = vào ca, xanh dương = ra ca (kèm số giờ vừa làm), đỏ = sai PIN / lỗi mạng; rung; tự tắt sau 3 giây |
| Nhật ký | 200 lượt gần nhất lưu trong máy, giống bộ nhớ log của máy chấm công thật |
| Cài đặt | Lần đầu mở app, hoặc **giữ lâu dải đỏ tiêu đề 1,5 giây**: dán đường link Kiosk, đặt tên máy |

Màn hình luôn sáng khi mở app. Danh sách nhân viên tự làm mới mỗi phút (kéo xuống để làm mới ngay).

## Cài đặt lần đầu trong app

1. Trên Odoo: **Chấm công → Cấu hình → Chế độ Kiosk**, sao chép đường link Kiosk (dạng `https://edu-tpc.odoo.com/hr_attendance/<mã>`).
2. Dán vào app, bấm **Kiểm tra và lưu**. App gọi thử Odoo, đúng thì vào màn hình máy chấm công.

Đường link này là bí mật (ai có nó là chấm công được nếu biết PIN), **không đưa vào git hay báo cáo**. PIN nhân viên đặt trong Odoo, cả 49 nhân viên theo quy ước `1000 + ID` (ví dụ Huỳnh Ngọc Hân: 1038, Bùi Văn Long: 1058).

## Chạy thử nhanh bằng Expo Go (không cần build)

1. Cài **Expo Go** từ CH Play lên điện thoại.
2. Trên máy tính:
   ```bash
   cd chamcong_app
   npm install
   npx expo start
   ```
3. Điện thoại và máy tính chung Wi-Fi → mở Expo Go, quét mã QR hiện trong terminal.
   Khác mạng thì chạy `npx expo start --tunnel`.

## Build file APK để cài như app thật

Build trên cloud của Expo (miễn phí, không cần Android Studio), cần tài khoản tại https://expo.dev:

```bash
cd chamcong_app
npx eas-cli@latest login
npx eas-cli@latest build -p android --profile apk
```

Lần đầu EAS hỏi tạo project và khoá ký app (keystore): chọn **Yes** cho tất cả. Build xong (khoảng 10–20 phút) EAS in ra đường link tải APK; mở link đó trên điện thoại, cài (cho phép "cài từ nguồn không xác định").

## Kịch bản demo

Chuẩn bị trước buổi demo:
- Trong **Planning**, xếp ca **đúng ngày demo** cho 2–3 nhân viên demo (ví dụ ca bắt đầu sớm hơn giờ demo 10 phút để ra trạng thái *Đi muộn*). Không có ca thì bước đối chiếu không có gì để so.
- Kiểm tra các nhân viên đó đã có PIN.

Trên lớp:
1. Đặt điện thoại trên bàn như máy chấm công. Nhân viên A chọn tên, nhập PIN → màn hình xanh "VÀO CA 09:12".
2. Thử nhập sai PIN → màn hình đỏ "Sai mã PIN", Odoo không ghi gì.
3. Mở Odoo trên máy chiếu: **Chấm công** thấy ngay lượt mới, kiểu *Kiosk*.
4. Nhân viên A chấm lần nữa → "RA CA", kèm số giờ đã làm.
5. Bấm menu **Nhân công TPC → Cập nhật chuyên cần (Kiosk/App)** (hoặc trong Planning chọn ca → Hành động → *Cập nhật chuyên cần*), rồi mở **Chấm công máy → Chuyên cần (kế hoạch và thực tế)**: ca hôm nay hiện *Đi muộn* / *Đúng giờ*; **Log quẹt thẻ** có các lượt máy `KIOSK-APP`.

## Giới hạn

- **Giờ chấm công là giờ server Odoo lúc nhận yêu cầu.** App không gửi giờ, nên không làm chế độ offline (gửi muộn sẽ sai giờ) và không dùng app để tạo dữ liệu quá khứ.
- API Kiosk là API nội bộ của Odoo, không có tài liệu chính thức; nếu Odoo nâng cấp đổi tên đường dẫn, sửa trong `odoo.js`.
- App chưa có iPhone: build iOS cần máy Mac và tài khoản Apple Developer.

## Cấu trúc code

| File | Vai trò |
|---|---|
| `odoo.js` | 3 hàm gọi Odoo: `parseKioskUrl`, `getEmployees`, `punch` |
| `App.js` | Toàn bộ giao diện: máy chấm công, PIN, kết quả, nhật ký, cài đặt |
| `app.json` | Tên app, package `com.tpc.chamcong`, quyền rung |
| `eas.json` | Hồ sơ build `apk` |

## Mã nhân viên (TPC…)

API Kiosk của Odoo không trả mã nhân viên và chỉ cho lọc theo tên, nên app tự suy mã từ ID: **mã = `TPC` + (ID − 25)** (đúng cho cả 49 nhân viên, kiểm tra 19/12/2026). Nếu sau này thêm nhân viên có mã không theo quy luật này, sửa `CODE_OFFSET` trong `odoo.js` hoặc bỏ phần mã.
