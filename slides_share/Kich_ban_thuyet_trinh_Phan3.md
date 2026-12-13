# Kịch bản thuyết trình – Nhóm 7 · Tuần 5 – 7 (toàn bộ 32 slide)

Deck: `slides_share/Nhom7_Tuan5-7.html` · Tổng thời lượng mục tiêu: **khoảng 19 phút**, chưa tính demo và hỏi đáp.

| Phần | Slide | Thời lượng | Mốc |
|---|---|---|---|
| Mở đầu + 01 Nghiệp vụ điều chỉnh | 1 – 10 | 5 phút 25 giây | 0:00 → 5:25 |
| 02 Phân hệ mở rộng tpc_hr_mo_rong | 11 – 18 | 4 phút 30 giây | 5:25 → 9:55 |
| 03 Dự báo doanh thu và tối ưu xếp ca | 19 – 30 | 7 phút 50 giây | 9:55 → 17:45 |
| Kết | 31 – 32 | 1 phút 05 giây | 17:45 → 18:50 |

Nếu chia người nói, nên đổi người ở đầu mỗi phần (slide 3, 11, 19). Người nói Phần 3 làm luôn phần kết. Người chuyển phần nói một câu nối, ví dụ: "Tiếp theo, bạn … sẽ trình bày phần …".

Quy ước:
- Chữ thường là lời nói. *Chữ nghiêng* là hành động (chuyển slide, chỉ vào hình).
- Mốc thời gian **tính từ đầu buổi** (cộng dồn). Nếu chậm hơn mốc quá 30 giây, bỏ các câu đánh dấu (Rút gọn).
- Bấm vào hình trên slide để phóng to, bấm lần nữa để đóng.
- Nếu chỉ được 8 phút cho riêng Phần 3, đọc từ slide 19 và tính mốc từ 9:55.

---

# PHẦN MỞ ĐẦU VÀ PHẦN 01 – Nghiệp vụ điều chỉnh (slide 1 – 10)

## Slide 1 – Trang bìa · 0:00 → 0:30

Kính chào thầy và các bạn. Nhóm 7 xin báo cáo tiến độ tuần 5 đến 7 của đề tài hệ thống nhân sự cho The Pizza Company, dưới sự hướng dẫn của thầy Lê Hữu Thanh Tùng.

Hôm nay nhóm trình bày ba phần: nghiệp vụ điều chỉnh, phân hệ mở rộng P5 – P7 trên Odoo Online 20, và phần mới là dự báo doanh thu cùng tối ưu xếp ca.

## Slide 2 – So với tuần 1 – 4 · 0:30 → 1:15

*Chỉ cột phải của bảng.* So với tuần 1 – 4, có ba thay đổi lớn.

Thứ nhất, **phạm vi mở từ 4 lên 7 quy trình**: thêm nghỉ phép, đánh giá và tính lương.

Thứ hai, **nền tảng chuyển từ Odoo 18 chạy Docker lên Odoo Online 20**. Bản Online không cho chạy mã Python, nên hai phân hệ của nhóm được viết lại hoàn toàn bằng dữ liệu XML.

Thứ ba, P3 và P4 được nâng cấp: Auto Plan gán người cho ca, chặn công bố khi còn ca trống, và %COL được đối chiếu với chi phí thật trên sổ cái. Dự báo doanh thu không còn lập trên Excel mà do mô hình Machine Learning đảm nhận.

## Slide 3 – Trang mở đầu Phần 01 · 1:15 → 1:25

Phần 1 nói về nghiệp vụ. P3, P4 chỉ đổi cách chạy. P5, P6, P7 là quy trình mới, nhóm trình bày theo AS-IS rồi TO-BE.

## Slide 4 – P3, P4 trên Odoo 20 · 1:25 → 2:10

P3 và P4 giữ nguyên logic tuần 1 – 4. Với tuần 03 – 09/08, hệ thống đề xuất **226 ca, 1.082 giờ** từ doanh thu dự báo.

*Chỉ hình thứ nhất.* Auto Plan gán được 88 ca theo vai trò và kỹ năng quầy. Vẫn còn 138 ca chưa có người vì đội hiện tại không đủ người có kỹ năng, nên hệ thống **chặn công bố** cho tới khi quản lý xử lý xong.

Ở P4, nhân viên chấm công bằng kiosk và mã PIN thay cho sổ giấy. *Chỉ hình cuối.* 23 giờ mỗi ngày, hệ thống tự tính %COL và giao việc cho quản lý nếu vượt ngưỡng.

## Slide 5 – AS-IS P5: Nghỉ phép · 2:10 → 2:40

Hiện nay, nhân viên xin nghỉ qua Zalo hoặc gọi điện, không có lịch sử. Số phép do nhân sự đối chiếu Excel vào cuối tháng. Lịch nghỉ tách rời lịch ca, nên quản lý thường chỉ phát hiện thiếu người vào đúng ngày đó rồi phải gọi người thay.

## Slide 6 – TO-BE P5 · 2:40 → 3:15

Trong quy trình mới, nhân viên gửi đơn trên điện thoại. Hệ thống **kiểm tra số phép**: đủ thì gửi quản lý, thiếu thì gợi ý nghỉ không lương.

Đơn được duyệt hai cấp. Đơn từ 3 ngày trở xuống được tự hoàn tất cấp hai để giảm việc cho nhân sự.

Quan trọng nhất là **liên thông**: người nghỉ bị loại khỏi đề xuất ca ở P3, ngày nghỉ không lương tự trừ lương ở P7.

## Slide 7 – AS-IS P6: Đánh giá và tăng lương · 3:15 → 3:45

Hiện nay mỗi cửa hàng chấm điểm một kiểu trên file Excel riêng, tiêu chí không thống nhất. Nhân sự gộp file, tính lương mới bằng tay, sai thì trả về. Sau đó lại phải sửa lương trên từng hợp đồng.

## Slide 8 – TO-BE P6 · 3:45 → 4:20

Quy trình mới dùng **một bảng chính sách chung** trên 100 điểm: chuyên cần 25, chất lượng 30, phục vụ 20, thái độ 25.

Mức tăng theo xếp loại: A tăng 10%, B 7%, C 4%, D giữ nguyên. Thăng chức được cộng thêm 10%.

Ban điều hành xem tổng chi phí tăng cả năm trước khi duyệt. Duyệt xong, hệ thống **tự tạo hợp đồng mới từ 01/01**.

## Slide 9 – AS-IS P7: Tính lương · 4:20 → 4:50

Hiện nay nhân sự tính lương trên Excel từ bảng chấm công gửi lên. Kế toán nhập lại bảng lương và hạch toán tay, nên bảng lương bị nhập hai lần. Vì vậy %COL hằng ngày chỉ là ước tính bằng lương bình quân. Chi phí nhân công thật chỉ biết được sau khi khóa sổ.

## Slide 10 – TO-BE P7 · 4:50 → 5:25

Trong quy trình mới, lương tính từ dữ liệu có sẵn: chấm công, ngày nghỉ đã duyệt ở P5, hợp đồng ở P6.

Bảng lương **ghi sổ một lần**: Nợ 622, Có 334 và 338. Khi chi lương thì Nợ 334, Có 112.

Từ đó, %COL lấy từ sổ cái là số thật, và lương bình quân giờ được cập nhật ngược lại cho P4.

---

# PHẦN 02 – Phân hệ mở rộng tpc_hr_mo_rong (slide 11 – 18)

## Slide 11 – Trang mở đầu Phần 02 · 5:25 → 5:35

Phần 2 là trọng tâm kỹ thuật của tuần 5 – 7: phân hệ **tpc_hr_mo_rong**, nối P5, P6, P7 vào phân hệ Nhân công TPC đã làm ở tuần 1 – 4.

## Slide 12 – Phân hệ viết bằng XML · 5:35 → 6:10

Vì Odoo Online không chạy mã Python, phân hệ chỉ gồm XML và CSV. Phân hệ có:
- thang lương sàn cho **19 chức danh**, từ 6,6 đến 18 triệu đồng;
- phiếu đánh giá chỉ cần nhập 4 ô điểm, còn xếp loại, lương đề xuất và chi phí tăng tự tính;
- mô hình Đối chiếu %COL theo tháng, kèm 3 hành động và 1 quy tắc tự động.

(Rút gọn) Odoo 20 đổi cơ chế phân quyền, nên nhóm phải viết lại tệp phân quyền mới nhập được. *Chỉ hình.* Phân hệ hiện ở trạng thái **Đã cài đặt** trên edu-tpc.

## Slide 13 – Bảy quy trình thành một vòng · 6:10 → 6:55

*Đi theo các ô từ trái sang phải.* Bảy quy trình nối thành một vòng, **mỗi số chỉ nhập một lần**.

Ứng viên nhận việc ở P1 thành hồ sơ nhân viên. Kỹ năng đạt ở P2 mở quyền xếp ca. Ca công bố ở P3 thành giờ kế hoạch. Giờ chấm công ở P4 đi sang lương. Ngày nghỉ ở P5 bị loại khỏi ca. Lương mới từ P6 vào hợp đồng. P7 ghi chi phí thật vào Nợ 622.

Vòng khép lại ở P7: %COL thực tế cập nhật đơn giá giờ cho P4. Nếu lệch quá 1 điểm, hệ thống giao việc điều chỉnh định mức ở P3.

## Slide 14 – P5 chạy thật · 6:55 → 7:25

Trên hệ thống đã có **25 phân bổ 12 ngày phép** năm 2026, cộng mỗi tháng 1 ngày, duyệt hai cấp.

Ví dụ: Lý Phương Thảo nghỉ không lương 08 – 09/12, đơn đã duyệt. *Chỉ hình phải.* Mở lịch Kế hoạch tuần đó, hai ngày nghỉ hiện ngay trên dòng của Thảo, nên quản lý không xếp nhầm.

## Slide 15 – P6: 25 phiếu đánh giá · 7:25 → 8:05

Nhóm chạy 25 phiếu đánh giá năm 2025. *Chỉ bảng.* Có 4 người loại A, 9 loại B, 9 loại C, 3 loại D. Quỹ lương tháng tăng từ 216,6 lên 231,8 triệu, tức **tăng 7,04%**. Tính cả 23,5% doanh nghiệp đóng, chi phí tăng thêm cả năm là 225,9 triệu đồng.

Ví dụ Thảo: 95,5 điểm, loại A, thăng Tổ trưởng phục vụ, lương từ 6,7 lên 8,8 triệu là mức sàn của chức danh mới. Kết quả khớp với bảng Excel nhóm lập độc lập.

## Slide 16 – P7: Đợt lương tháng 8 · 8:05 → 8:40

Đợt lương tháng 8 sinh **25 bút toán**. Tổng Nợ 622 là **286,3 triệu đồng**. Bên Có gồm thực lĩnh 207,4 triệu ở TK 334, còn lại là BHXH, BHYT, BHTN, kinh phí công đoàn và thuế TNCN.

Hạch toán theo Thông tư 99/2025. Nhóm đổi tài khoản Nợ của 40 quy tắc lương từ 6421 sang 622, để toàn bộ lương cửa hàng được tính vào %COL.

## Slide 17 – Đối chiếu %COL · 8:40 → 9:15

*Chỉ hai số lớn.* P4 ước tính %COL tháng 8 là 15,47%. Sổ cái cho 18,71%, cao hơn **3,24 điểm**.

Cần đọc đúng con số này. Đơn giá của P4 chưa gồm 23,5% doanh nghiệp đóng, còn sổ cái đã gồm. Ngoài ra, lương là của 25 nhân sự giả lập, chỉ doanh thu là số thật. Vì vậy 18,71% chỉ để minh họa cách đối chiếu, không phải kết luận về cửa hàng. Khi lệch quá 1 điểm, hệ thống tạo việc cần làm cho quản lý.

## Slide 18 – Dashboard Trước và Sau · 9:15 → 9:55

Dashboard đặt hai cột cạnh nhau: **Trước là số thật, Sau là mô phỏng**.

Tháng 8 cửa hàng làm 5.882 giờ, vượt định mức 20,9%. %COL thực tế 15,47%, 22 trên 31 ngày vượt 13,65%. Nếu xếp theo đề xuất, %COL chỉ còn 12,79%, dư địa khoảng **41 triệu đồng mỗi tháng**.

Nhưng đề xuất này vẫn dựa trên dự báo Excel và ca cố định. Phần 3 sẽ trả lời câu hỏi: làm sao để có dự báo và lịch ca tốt hơn.

---

# PHẦN 03 – Dự báo doanh thu và tối ưu xếp ca (slide 19 – 30)

## Slide 19 – Trang mở đầu Phần 03 · 9:55 → 10:10

Phần 1 và Phần 2 cho thấy Odoo đã chạy đủ bảy quy trình. Phần 3 trả lời một câu hỏi khó hơn: **số giờ công Odoo đề xuất có đáng tin không?** Nhóm thêm hai mô hình: Machine Learning để dự báo doanh thu, và CP-SAT để xếp ca.

## Slide 20 – Vì sao cần dự báo · 10:10 → 10:55

*Chỉ vào công thức.* Ở P3, giờ công đề xuất bằng doanh thu dự báo nhân 13,65%, chia cho 40.254 đồng một giờ. Như vậy, dự báo lệch bao nhiêu phần trăm thì lịch ca lệch bấy nhiêu phần trăm.

Hiện nay cửa hàng tự lập dự báo trên Excel. Trong 8 tháng đầu 2026, dự báo này sai trung bình **15,2%** và thường **thấp hơn thực tế**, nên có nhiều ngày xếp thiếu người.

*Chỉ dải sơ đồ dưới cùng.* Đây là luồng nhóm đề xuất: dữ liệu bán hàng, mô hình ML, dự báo 7 ngày ghi vào Odoo, dựng nhu cầu theo giờ và vai trò, CP-SAT xếp ca, rồi đưa vào Planning.

## Slide 21 – Dữ liệu và phương pháp · 10:55 → 11:35

Dữ liệu là **608 ngày bán hàng thật**, từ tháng 1/2025 đến tháng 8/2026, tách theo 5 kênh bán.

Nguyên tắc quan trọng nhất là **không dùng thông tin tương lai**. Quản lý lập lịch vào chủ nhật, lúc đó chưa biết doanh thu tuần sau, nên mọi đặc trưng doanh thu đều lùi ít nhất 7 ngày.

*Chỉ hình K-Fold.* Nhóm đánh giá bằng Time Series K-Fold: luôn học trên quá khứ, kiểm tra trên các tuần ngay sau đó. Tháng 6 đến 8/2026 được cất riêng, chỉ dùng một lần ở bước cuối. (Rút gọn) Nếu xáo trộn ngẫu nhiên như K-Fold thông thường, sai số trông tốt hơn tới 1 điểm, tức là lạc quan giả.

## Slide 22 – So sánh 14 thuật toán · 11:35 → 12:15

Nhóm so sánh 14 thuật toán thuộc 4 nhóm: tuyến tính, khoảng cách, cây và mạng nơ-ron. **Cả 14 thuật toán đều thắng baseline** "lấy doanh thu cùng thứ tuần trước". Nhóm cây và boosting dẫn đầu, sai số khoảng 17%.

*Chỉ hình dưới.* Mạng nơ-ron xếp cuối. Với khoảng 600 ngày dữ liệu, mô hình nhiều tham số dễ học thuộc lòng. Đó cũng là lý do nhóm không dùng Deep Learning như LSTM.

## Slide 23 – Tinh chỉnh và chọn mô hình · 12:15 → 12:50

Biểu đồ loss cho thấy sai số kiểm định chạm đáy ở khoảng 110 đến 300 cây, sau đó tăng nhẹ, tức là bắt đầu quá khớp. Nhóm dùng mốc này để giới hạn khi tinh chỉnh.

Sau tinh chỉnh, mô hình được chọn là **Extra Trees học trên log doanh thu**, sai số kiểm định chéo 15,97%. Học trên log giúp mô hình tối ưu theo sai số phần trăm, đúng với cách chấm điểm.

## Slide 24 – Kết quả so với dự báo của TPC · 12:50 → 13:35

Đây là kết quả trên 92 ngày mô hình chưa từng thấy, tháng 6 đến 8/2026. Mô hình được huấn luyện lại mỗi chủ nhật, đúng như khi vận hành thật.

So với dự báo hiện tại của TPC:
- sai số ngày giảm **12,3%**, từ 12,61% xuống 11,05%;
- độ lệch hệ thống giảm **58,9%**, tức là mô hình không còn dự báo thấp kéo dài;
- **số ngày xếp thiếu người giảm từ 33 xuống 21**.

*Chỉ biểu đồ trên.* Đường cam của mô hình bám đường đen thực tế sát hơn, rõ nhất vào các ngày thường.

## Slide 25 – Baseline và tác động lên %COL · 13:35 → 14:10

So với baseline thống kê, mô hình giảm 27,3% sai số. Kiểm định bootstrap cho khoảng tin cậy 95% không chứa 0, nên **mức cải thiện có ý nghĩa thống kê**.

Về nghiệp vụ, nếu xếp ca theo dự báo mới, %COL kế hoạch là **13,31%**, sát định mức 13,65% nhất trong ba phương án. (Rút gọn) *Chỉ hình phải.* Mô hình dựa chủ yếu vào thứ trong tuần, doanh thu cùng thứ các tuần trước và ngày lễ, khớp với kinh nghiệm của quản lý, nên dễ giải thích.

## Slide 26 – Cách xếp ca hiện tại · 14:10 → 14:45

Dự báo mới chỉ cho biết cần bao nhiêu giờ mỗi ngày. Câu hỏi tiếp theo là **ai làm vai trò gì, từ mấy giờ**.

*Chỉ bảng.* Dữ liệu cho thấy cửa hàng xếp người gần như cố định. Ngày vắng nhất xếp **158%** số giờ cần, ngày đông nhất chỉ đủ **93%**. Lịch ca cố định trong Odoo dồn người buổi trưa và bỏ trống 14 đến 17 giờ. Kết quả là %COL 8 tháng lên 14,56%, vượt định mức.

## Slide 27 – Nhu cầu theo giờ × vai trò · 14:45 → 15:30

TPC chỉ có doanh thu theo ngày, nhưng có tách theo 5 kênh. Nhóm dựng nhu cầu theo giờ từ đó. Mỗi kênh có đường cong giờ riêng: ăn tại chỗ đông buổi tối, giao hàng đông buổi trưa. Mỗi vai trò gắn với kênh thực sự tạo ra việc cho nó. Ví dụ, Grab và ShopeeFood chiếm khoảng 30% doanh thu nhưng **không cần tài xế của cửa hàng**.

*Chỉ khung xanh lá.* Vì chưa có dữ liệu POS theo giờ, nhóm kiểm tra độ nhạy: dịch giờ cao điểm 1 tiếng hoặc đổi độ nhọn 30%, tổng nhu cầu chỉ lệch khoảng 1%. Giả định này chỉ ảnh hưởng giờ bắt đầu ca, không ảnh hưởng tổng giờ công.

## Slide 28 – Mô hình CP-SAT · 15:30 → 16:15

Bài toán xếp ca được giải bằng Google OR-Tools CP-SAT cho **42 nhân viên**, gồm 13.860 biến nhị phân.

*Chỉ bảng.* Có 7 ràng buộc cứng theo hợp đồng và Bộ luật Lao động: tối đa một ca mỗi ngày, đúng kỹ năng, không vượt giờ hợp đồng, tối đa 6 ngày một tuần, nghỉ ít nhất 12 tiếng giữa hai ca, và số người mỗi trạm nằm giữa sàn và trần.

Hàm mục tiêu là tối thiểu giờ công, cộng phạt nặng cho mỗi giờ thiếu người. Solver tìm được **lời giải tối ưu trong khoảng 3 giây**. *Chỉ hình.* Đây là lịch thứ Bảy: ca dài 4 đến 8 tiếng, bắt đầu so le theo nhu cầu.

(Nói thật) 24 nhân viên bán thời gian là dữ liệu mô phỏng, thêm vào để quy mô đội khớp với giờ công thật của cửa hàng.

## Slide 29 – Kết quả xếp ca · 16:15 → 17:00

Trên tuần thử nghiệm 3 đến 9/8, so với lịch ca hiện có trong Odoo, lịch tối ưu:
- giảm **22,6% giờ công**, %COL từ 20% xuống 15,5%;
- giảm 78% người·giờ thiếu và 80% người·giờ thừa;
- giảm **91,8% số giờ cao điểm bị thiếu người**, từ 196 xuống 16.

So với giờ công cửa hàng thực tế đã dùng, lịch tối ưu vẫn tiết kiệm 5,9%. *Chỉ hình.* Đường xám là lịch cũ, đường xanh là lịch tối ưu, bám sát vùng nhu cầu ở cả 5 vai trò.

## Slide 30 – Phát hiện và vận hành thật · 17:00 → 17:45

*Chỉ biểu đồ trái.* Có một phát hiện cho doanh nghiệp: vào thứ Hai và thứ Năm, ngay cả lịch tối ưu cũng vượt định mức, vì mỗi trạm luôn cần ít nhất một người. TPC có thể gộp trạm vào giờ vắng, hoặc áp định mức %COL theo tuần.

*Chỉ cột phải.* Phần này không chỉ nằm trên giấy. Nhóm đã **chạy thật cho tuần 31/8 đến 6/9**: huấn luyện lại vào chủ nhật 30/8, ghi dự báo vào Odoo, rồi CP-SAT xếp 249 ca nháp vào Planning. Riêng ngày 31/8 đã có số thật: TPC dự báo 28 triệu, mô hình dự báo 59,7 triệu, thực tế 54,5 triệu.

Quản lý vẫn là người duyệt và bấm công bố. Hai mô hình chỉ hỗ trợ ra quyết định.

---

# PHẦN KẾT (slide 31 – 32)

## Slide 31 – Tổng kết · 17:45 → 18:40

*Chỉ cột trái.* Những việc đã chạy được trên edu-tpc:
- phân hệ tpc_hr_mo_rong cài được trên Odoo 20;
- P6 tính lương mới khớp bảng Excel lập độc lập;
- P7 ghi sổ 25 bút toán, Nợ bằng Có;
- dashboard tự cập nhật từ dữ liệu Odoo;
- dự báo ML giảm 12,3% sai số so với TPC, CP-SAT giảm 22,6% giờ công so với lịch Odoo.

*Chỉ cột phải.* Những việc còn lại: ghi sổ bút toán chi lương, duyệt 25 phân bổ phép và chạy thử đơn nghỉ tự hoàn tất, xác nhận sơ đồ AS-IS với cửa hàng, cần bảng lương thật để kiểm chứng số Sau, và chạy xếp ca nhiều tuần liên tiếp. Việc cuối cần thêm dữ liệu POS theo giờ và nguyện vọng của nhân viên.

## Slide 32 – Cảm ơn · 18:40 → 18:50

Phần trình bày của nhóm 7 đến đây là hết. Tiếp theo, nhóm xin demo trực tiếp trên Odoo. Em xin cảm ơn thầy và các bạn đã lắng nghe.

---

## Chuẩn bị câu hỏi

| Câu hỏi có thể gặp | Gợi ý trả lời |
|---|---|
| Vì sao chuyển từ Odoo 18 Docker lên Odoo Online 20? | Online gần với cách doanh nghiệp nhỏ triển khai thật (không tự vận hành máy chủ) và có sẵn Bảng lương, Kế toán, Planning bản Enterprise. Đổi lại không chạy được Python, nên phân hệ viết bằng XML/CSV. |
| Vì sao %COL sổ cái (18,71%) khác P4 (15,47%)? | Đơn giá P4 chưa gồm 23,5% doanh nghiệp đóng, còn lương là của 25 nhân sự giả lập. Con số chỉ để minh họa cơ chế đối chiếu. Hành động "Áp lương BQ/giờ cho P4" sẽ kéo P4 về sát sổ cái. |
| Vì sao còn 138 ca chưa có người ở tuần 03 – 09/08? | Odoo lúc đó chỉ có 18 người có vai trò, không đủ người có kỹ năng. Hệ thống chặn công bố, đúng thiết kế. Phần 3 bổ sung đội bán thời gian và xếp ca tối ưu. |
| Thang điểm và mức tăng P6 lấy từ đâu? | Nhóm đề xuất dựa trên tiêu chí cửa hàng đang chấm. Các mức này là tham số trong bảng chính sách, ban điều hành đổi được mà không sửa phân hệ. |
| Dữ liệu ít, mô hình có đáng tin không? | Đánh giá trên 92 ngày chưa từng thấy, kiểm định bootstrap có ý nghĩa ở mức 95%. Hạn chế: một cửa hàng, 20 tháng. Cần theo dõi thêm khi vận hành. |
| Sao không dùng LSTM / Deep Learning? | Khoảng 600 điểm dữ liệu. MLP đã xếp cuối trong 14 thuật toán vì quá khớp. Mô hình cây vừa chính xác hơn vừa giải thích được. |
| Đường cong giờ là giả định, sao tin được? | Kiểm tra độ nhạy: tổng nhu cầu chỉ lệch ±1%. Khi có dữ liệu POS theo giờ, chỉ cần thay đường cong, phần còn lại giữ nguyên. |
| 24 nhân viên bán thời gian có thật không? | Không, là dữ liệu mô phỏng. Odoo ban đầu chỉ có 18 người có vai trò, tối đa khoảng 630 giờ/tuần, trong khi cửa hàng dùng khoảng 1.330 giờ/tuần. Bài toán sẽ vô nghiệm nếu không bổ sung. |
| Nhân viên bận học thì sao? | Chưa đưa vào mô hình. Có thể thêm ràng buộc "không xếp" hoặc chi phí phạt. Quản lý vẫn chỉnh ca nháp trước khi công bố. |
| Vì sao ML chưa chạy trong Odoo? | Odoo Online không cho chạy mã Python. Mô hình chạy bên ngoài mỗi chủ nhật (một lệnh) rồi ghi kết quả vào Odoo. |
| Lợi ích bằng tiền? | So với lịch Odoo hiện tại tiết kiệm khoảng 14,7 triệu đ/tuần. So với giờ công thực tế khoảng 3,2 triệu đ/tuần. |
