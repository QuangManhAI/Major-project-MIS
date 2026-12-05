"""Nội dung 6 khoá đào tạo theo quầy cho eLearning (P2 – Onboarding và đào tạo).

Tài liệu MẪU do nhóm 7 biên soạn từ quy trình chung ngành F&B, quy định an toàn thực phẩm
và các ý từ buổi phỏng vấn quản lý khu vực (kiểm tra hạn dùng đầu mỗi ca, nhãn cam cho hàng
hết hạn trong ngày, huỷ bill cần quản lý duyệt, training plan 2 tuần).
KHÔNG phải tài liệu nội bộ của The Pizza Company; cửa hàng thay bằng tài liệu chuẩn của quầy khi có.

Mỗi khoá: mô tả, 3 bài học (HTML) mỗi bài 2 câu hỏi nhanh, và 6 câu bài kiểm tra cuối khoá (đạt 80%).
Mỗi câu hỏi: (câu hỏi, [đáp án...], chỉ số đáp án đúng).
"""

COURSES = [
    {
        "code": "phuc_vu",
        "name": "Quầy Phục vụ",
        "skill": "Phục vụ",
        "desc": "Đón khách, nhận gọi món, phục vụ món, xử lý phàn nàn và dọn bàn theo chuẩn phục vụ của cửa hàng.",
        "lessons": [
            ("Đón khách và nhận gọi món", 0.25, """
<h3>Mục tiêu</h3><p>Sau bài này, nhân viên chào đón khách đúng chuẩn và ghi nhận gọi món chính xác.</p>
<h3>Đón khách</h3><ul>
<li>Chào khách trong vòng 10 giây kể từ khi khách vào cửa, mỉm cười và nhìn vào khách.</li>
<li>Hỏi số người, hỏi khách dùng tại chỗ hay mang về, dẫn khách tới bàn phù hợp.</li>
<li>Đưa thực đơn, giới thiệu chương trình khuyến mãi đang áp dụng.</li></ul>
<h3>Nhận gọi món</h3><ul>
<li>Nhập món trực tiếp vào máy POS hoặc thiết bị gọi món; đọc lại toàn bộ món, cỡ bánh, đế bánh và ghi chú cho khách xác nhận.</li>
<li>Hỏi khách về dị ứng thực phẩm hoặc món cần kiêng; ghi rõ vào phần ghi chú.</li>
<li>Gợi ý thêm món phù hợp (nước, món phụ, tráng miệng) một lần, không ép khách.</li>
<li>Báo thời gian chờ dự kiến khi bếp đang đông.</li></ul>"""),
            ("Phục vụ món và chăm sóc bàn", 0.25, """
<h3>Phục vụ món</h3><ul>
<li>Kiểm tra món đúng phiếu gọi món trước khi mang ra: đúng bàn, đúng món, đủ dụng cụ ăn.</li>
<li>Đặt bánh pizza ở giữa bàn, giới thiệu tên món, chúc khách ngon miệng.</li>
<li>Món nóng mang ra ngay khi bếp báo xong; không để món chờ ở quầy ra món.</li></ul>
<h3>Chăm sóc bàn</h3><ul>
<li>Quay lại hỏi thăm sau 2–3 phút khách bắt đầu ăn.</li>
<li>Thu dọn đĩa trống, rót thêm nước, để ý khách cần gọi thêm.</li>
<li>Khi khách gọi thanh toán, mang hoá đơn trong vòng 2 phút.</li></ul>
<h3>Dọn và chuẩn bị bàn</h3><ul>
<li>Dọn bàn ngay khi khách rời đi, lau bàn và ghế bằng khăn sạch theo màu quy định.</li>
<li>Bày lại dụng cụ ăn, kiểm tra sàn quanh bàn trước khi xếp khách mới.</li></ul>"""),
            ("Xử lý phàn nàn của khách", 0.25, """
<h3>Vì sao quan trọng</h3><p>Số phàn nàn của khách là một chỉ tiêu cửa hàng được giao. Xử lý tốt tại bàn giúp khách không phải phản ánh lên tổng đài hay ứng dụng đánh giá.</p>
<h3>Các bước xử lý</h3><ol>
<li><b>Lắng nghe</b> hết ý của khách, không ngắt lời.</li>
<li><b>Xin lỗi</b> vì trải nghiệm chưa tốt, kể cả khi lỗi chưa rõ ràng.</li>
<li><b>Hành động</b>: đổi món, làm lại món hoặc báo quản lý ca ngay nếu vượt quyền.</li>
<li><b>Cảm ơn</b> khách đã góp ý, quay lại kiểm tra khách đã hài lòng chưa.</li></ol>
<h3>Những điều không làm</h3><ul>
<li>Không tranh cãi hay đổ lỗi cho bộ phận khác trước mặt khách.</li>
<li>Không tự ý giảm giá, huỷ món trên hoá đơn: việc này cần quản lý ca duyệt.</li></ul>"""),
        ],
        "quiz": [
            [("Nhân viên phục vụ cần chào khách trong khoảng thời gian nào kể từ khi khách vào cửa?", ["Trong vòng 10 giây", "Khi khách đã ngồi vào bàn", "Khi khách gọi"], 0),
             ("Sau khi nhập món vào POS, nhân viên phải làm gì?", ["Đọc lại món, cỡ bánh, ghi chú để khách xác nhận", "Chuyển ngay sang bàn khác", "Đưa phiếu cho bếp mà không cần đọc lại"], 0)],
            [("Trước khi mang món ra bàn cần kiểm tra điều gì?", ["Đúng bàn, đúng món, đủ dụng cụ ăn", "Chỉ cần đúng bàn", "Không cần kiểm tra vì bếp đã làm đúng"], 0),
             ("Khi khách yêu cầu thanh toán, hoá đơn nên được mang ra trong khoảng", ["2 phút", "10 phút", "Khi rảnh tay"], 0)],
            [("Bước đầu tiên khi khách phàn nàn là", ["Lắng nghe hết ý của khách", "Giải thích lỗi là do bếp", "Gọi quản lý ngay, không nghe khách"], 0),
             ("Ai được duyệt việc huỷ món hoặc giảm giá trên hoá đơn?", ["Quản lý ca", "Nhân viên phục vụ", "Thu ngân tự quyết"], 0)],
        ],
        "cert": [
            ("Khách hỏi món có chứa đậu phộng không vì bị dị ứng. Bạn làm gì?", ["Ghi rõ vào ghi chú, hỏi bếp hoặc quản lý ca để trả lời chính xác", "Trả lời 'chắc không có' cho nhanh", "Khuyên khách gọi món khác mà không ghi chú"], 0),
            ("Gợi ý thêm món cho khách nên thực hiện thế nào?", ["Gợi ý một lần món phù hợp, không ép khách", "Gợi ý liên tục đến khi khách mua", "Không bao giờ gợi ý"], 0),
            ("Món đã xong ở quầy ra món nhưng bạn đang bận bàn khác. Cách xử lý đúng?", ["Báo đồng nghiệp hoặc quản lý ca mang món ra ngay", "Để món chờ đến khi xong việc", "Mang món về lại bếp"], 0),
            ("Thứ tự các bước xử lý phàn nàn là", ["Lắng nghe – Xin lỗi – Hành động – Cảm ơn", "Xin lỗi – Giảm giá – Cảm ơn", "Giải thích – Lắng nghe – Hành động"], 0),
            ("Khi khách rời bàn, việc đầu tiên cần làm là", ["Dọn và lau bàn, ghế, bày lại dụng cụ", "Xếp khách mới vào ngay", "Đợi cuối ca dọn một lần"], 0),
            ("Khách phàn nàn bánh nguội. Bạn nên", ["Xin lỗi, báo bếp làm lại hoặc báo quản lý ca", "Giải thích là do khách ăn chậm", "Tự huỷ món trên hoá đơn"], 0),
        ],
    },
    {
        "code": "thu_ngan",
        "name": "Quầy Thu ngân",
        "skill": "Thu ngân",
        "desc": "Thanh toán trên POS, xử lý tiền mặt và thanh toán điện tử, huỷ bill có duyệt, kiểm két cuối ca.",
        "lessons": [
            ("Thanh toán trên máy POS", 0.25, """
<h3>Quy trình thanh toán</h3><ol>
<li>Mở đúng bàn hoặc đúng đơn mang về trên POS, đọc lại tổng tiền cho khách.</li>
<li>Áp dụng mã khuyến mãi, thẻ thành viên trước khi chốt hoá đơn.</li>
<li>Hỏi hình thức thanh toán: tiền mặt, thẻ, chuyển khoản hoặc ví điện tử.</li>
<li>In hoá đơn, đưa khách kiểm tra, cảm ơn khách.</li></ol>
<h3>Lưu ý</h3><ul>
<li>Mỗi thu ngân đăng nhập bằng mã của mình; không dùng chung tài khoản POS.</li>
<li>Đơn của đối tác giao đồ ăn được nhập đúng kênh để báo cáo doanh thu theo kênh chính xác.</li></ul>"""),
            ("Xử lý tiền mặt và thanh toán điện tử", 0.25, """
<h3>Tiền mặt</h3><ul>
<li>Đếm tiền khách đưa trước mặt khách, đọc to số tiền nhận và số tiền thối.</li>
<li>Kiểm tra tiền giả với tờ mệnh giá lớn; để tiền khách đưa trên mặt két cho đến khi thối xong.</li>
<li>Tiền trong két xếp theo mệnh giá; không để tiền cá nhân trong khu vực quầy.</li></ul>
<h3>Thẻ, chuyển khoản, ví điện tử</h3><ul>
<li>Chỉ xác nhận đơn khi máy POS hoặc ứng dụng báo giao dịch thành công.</li>
<li>Với chuyển khoản, kiểm tra đúng số tiền và nội dung trên ứng dụng ngân hàng của cửa hàng, không dựa vào ảnh chụp màn hình khách đưa.</li></ul>"""),
            ("Huỷ bill, hoàn tiền và kiểm két cuối ca", 0.25, """
<h3>Huỷ bill và hoàn tiền</h3><ul>
<li>Mọi thao tác huỷ bill, xoá món, hoàn tiền đều cần quản lý ca duyệt bằng thẻ hoặc mã quản lý.</li>
<li>Ghi lý do huỷ đầy đủ; báo cáo huỷ bill được quản lý khu vực kiểm tra định kỳ.</li></ul>
<h3>Kiểm két cuối ca</h3><ol>
<li>In báo cáo cuối ca từ POS.</li>
<li>Đếm tiền mặt cùng quản lý ca, ghi vào biên bản giao ca.</li>
<li>Đối chiếu tiền mặt, thẻ, chuyển khoản với báo cáo POS; chênh lệch phải ghi rõ và báo quản lý.</li>
<li>Bàn giao két cho ca sau hoặc nộp quỹ theo quy định.</li></ol>"""),
        ],
        "quiz": [
            [("Mã khuyến mãi nên được áp dụng vào lúc nào?", ["Trước khi chốt hoá đơn", "Sau khi in hoá đơn", "Sau khi khách đã thanh toán"], 0),
             ("Thu ngân đăng nhập POS như thế nào?", ["Bằng mã riêng của mình", "Dùng chung một tài khoản", "Dùng mã của quản lý"], 0)],
            [("Khi nhận tiền mặt, thu ngân cần", ["Đếm trước mặt khách, đọc to số tiền nhận và thối", "Bỏ ngay vào két rồi đếm sau", "Không cần đếm với tờ mệnh giá nhỏ"], 0),
             ("Khách chuyển khoản, căn cứ xác nhận là", ["Thông báo trên ứng dụng ngân hàng của cửa hàng", "Ảnh chụp màn hình của khách", "Lời khách nói đã chuyển"], 0)],
            [("Ai duyệt thao tác huỷ bill?", ["Quản lý ca", "Thu ngân", "Nhân viên phục vụ"], 0),
             ("Kiểm két cuối ca cần đối chiếu với", ["Báo cáo cuối ca từ POS", "Số tiền ước lượng", "Sổ tay cá nhân"], 0)],
        ],
        "cert": [
            ("Khách đưa tờ 500.000 đ cho hoá đơn 320.000 đ. Bạn nên", ["Để tờ tiền trên mặt két, đọc to số nhận và số thối 180.000 đ", "Bỏ tờ tiền vào két rồi thối", "Thối tiền mà không nói gì"], 0),
            ("Đơn từ ứng dụng giao đồ ăn phải được nhập", ["Đúng kênh đối tác trên POS", "Như khách tại chỗ", "Không cần nhập"], 0),
            ("Khách muốn bỏ một món sau khi đã in hoá đơn. Bạn", ["Gọi quản lý ca duyệt huỷ món, ghi lý do", "Tự xoá món trên POS", "Từ chối khách"], 0),
            ("Cuối ca thiếu 50.000 đ so với báo cáo POS. Cách đúng là", ["Ghi rõ chênh lệch trong biên bản giao ca và báo quản lý", "Tự bù tiền và không báo", "Bỏ qua vì số tiền nhỏ"], 0),
            ("Tiền cá nhân của thu ngân được để ở đâu?", ["Ngoài khu vực quầy thu ngân", "Trong két", "Trong ngăn kéo quầy"], 0),
            ("Máy POS báo giao dịch thẻ thất bại nhưng khách nói đã bị trừ tiền. Bạn", ["Không xác nhận đơn, báo quản lý ca kiểm tra", "Xác nhận đơn theo lời khách", "Yêu cầu khách trả tiền mặt thêm lần nữa ngay"], 0),
        ],
    },
    {
        "code": "make_line",
        "name": "Bếp – Make line",
        "skill": "Bếp - Make line",
        "desc": "Chuẩn bị quầy, làm bánh pizza đúng định lượng, nướng và kiểm tra chất lượng bánh.",
        "lessons": [
            ("Chuẩn bị quầy Make line đầu ca", 0.25, """
<h3>Trước khi bắt đầu</h3><ul>
<li>Rửa tay, đội mũ trùm tóc, đeo tạp dề và găng tay theo quy định.</li>
<li>Kiểm tra hạn dùng của nguyên liệu trên quầy; hàng hết hạn trong ngày có nhãn tròn màu cam.</li>
<li>Kiểm tra nhiệt độ tủ mát của quầy topping, ghi vào sổ theo dõi.</li></ul>
<h3>Sắp xếp quầy</h3><ul>
<li>Bổ sung đủ đế bánh, sốt, phô mai, topping cho giờ cao điểm theo dự báo của quản lý ca.</li>
<li>Xếp topping theo thứ tự quen dùng; dụng cụ định lượng (muỗng, cân) đặt sẵn đúng vị trí.</li>
<li>Bảng định lượng chuẩn (portion chart) dán ở nơi dễ nhìn.</li></ul>"""),
            ("Làm bánh đúng định lượng", 0.25, """
<h3>Thứ tự làm bánh</h3><ol>
<li>Đọc phiếu: đúng món, đúng cỡ, đúng loại đế, ghi chú của khách.</li>
<li>Trải sốt đều, chừa viền theo quy định của cỡ bánh.</li>
<li>Rắc phô mai, sau đó xếp topping theo đúng định lượng trên bảng.</li>
<li>Kiểm tra lại bánh với phiếu trước khi đưa vào lò.</li></ol>
<h3>Vì sao phải đúng định lượng</h3><ul>
<li>Bánh đồng đều chất lượng giữa các ca, các cửa hàng.</li>
<li>Kiểm soát chi phí nguyên liệu; thừa topping cũng là sai định lượng.</li>
<li>Khách có ghi chú dị ứng: dùng dụng cụ sạch riêng, báo quản lý ca nếu không chắc.</li></ul>"""),
            ("Nướng bánh và kiểm tra chất lượng", 0.25, """
<h3>Nướng</h3><ul>
<li>Vận hành lò theo thông số chuẩn của cửa hàng; không tự ý đổi nhiệt độ hoặc tốc độ băng chuyền.</li>
<li>Không đặt bánh chồng lên nhau trên băng chuyền.</li></ul>
<h3>Kiểm tra bánh ra lò</h3><ul>
<li>Viền vàng đều, phô mai chảy đều, đáy bánh không cháy.</li>
<li>Bánh không đạt thì làm lại và báo quản lý ca; ghi vào sổ hàng huỷ.</li></ul>
<h3>Vệ sinh</h3><ul>
<li>Lau quầy sau mỗi đợt cao điểm; thay găng khi chuyển từ việc bẩn sang làm bánh.</li>
<li>Cuối ca: phủ kín nguyên liệu, dán nhãn ngày, cất tủ mát theo nguyên tắc nhập trước xuất trước.</li></ul>"""),
        ],
        "quiz": [
            [("Hàng hết hạn trong ngày được nhận biết bằng", ["Nhãn tròn màu cam", "Nhãn xanh", "Không có dấu hiệu"], 0),
             ("Lượng nguyên liệu chuẩn bị cho giờ cao điểm dựa vào", ["Dự báo của quản lý ca", "Cảm tính của nhân viên", "Số lượng hôm qua"], 0)],
            [("Thứ tự đúng khi làm bánh là", ["Sốt – phô mai – topping", "Topping – sốt – phô mai", "Phô mai – topping – sốt"], 0),
             ("Cho thêm topping nhiều hơn bảng định lượng là", ["Sai định lượng, làm tăng chi phí", "Tốt vì khách vui", "Không ảnh hưởng"], 0)],
            [("Bánh ra lò bị cháy đáy, bạn", ["Làm lại, báo quản lý ca, ghi sổ hàng huỷ", "Vẫn giao cho khách", "Cạo phần cháy rồi giao"], 0),
             ("Thông số lò được thay đổi bởi", ["Không tự ý thay đổi; theo thông số chuẩn", "Nhân viên mới", "Bất kỳ ai thấy bánh chậm"], 0)],
        ],
        "cert": [
            ("Trước khi làm bánh đầu ca, việc bắt buộc là", ["Rửa tay, đội mũ trùm tóc, đeo găng", "Chỉ cần đeo tạp dề", "Bắt đầu ngay cho kịp"], 0),
            ("Phiếu ghi khách dị ứng tôm. Bạn", ["Dùng dụng cụ sạch riêng, không để topping tôm rơi vào bánh, báo quản lý nếu không chắc", "Làm như bình thường", "Gỡ tôm ra khỏi bánh đã làm"], 0),
            ("Tủ mát quầy topping cần", ["Kiểm tra nhiệt độ và ghi sổ đầu ca", "Chỉ kiểm tra khi hỏng", "Không cần kiểm tra"], 0),
            ("Cuối ca, nguyên liệu còn lại được", ["Phủ kín, dán nhãn ngày, cất tủ mát theo nhập trước xuất trước", "Để nguyên trên quầy", "Đổ bỏ hết"], 0),
            ("Khi chuyển từ đổ rác sang làm bánh, bạn phải", ["Rửa tay và thay găng mới", "Lau găng vào tạp dề", "Làm tiếp ngay"], 0),
            ("Mục đích của bảng định lượng chuẩn là", ["Bánh đồng đều chất lượng và kiểm soát chi phí", "Trang trí quầy", "Chỉ dùng cho nhân viên mới"], 0),
        ],
    },
    {
        "code": "cut_pack",
        "name": "Bếp – Cut & Pack",
        "skill": "Bếp - Cut & Pack",
        "desc": "Cắt bánh, đóng hộp, kiểm tra đơn và bàn giao cho phục vụ, giao hàng hoặc đối tác.",
        "lessons": [
            ("Cắt bánh và đóng hộp", 0.25, """
<h3>Cắt bánh</h3><ul>
<li>Dùng dao lăn sạch, cắt đều theo số miếng quy định cho từng cỡ bánh.</li>
<li>Cắt dứt khoát qua viền để miếng bánh tách được, không kéo lệch topping.</li></ul>
<h3>Đóng hộp</h3><ul>
<li>Chọn đúng cỡ hộp; đặt bánh giữa hộp, không để bánh chạm nắp.</li>
<li>Dán tem niêm phong cho đơn mang về và đơn giao hàng.</li>
<li>Ghi hoặc dán nhãn món lên hộp khi đơn có nhiều bánh giống nhau về hình thức.</li></ul>"""),
            ("Kiểm tra đơn trước khi bàn giao", 0.25, """
<h3>Đối chiếu phiếu</h3><ol>
<li>Đếm đủ số bánh, đúng cỡ, đúng loại đế theo phiếu.</li>
<li>Kiểm tra món phụ, nước, sốt chấm, dụng cụ ăn kèm.</li>
<li>Kiểm tra ghi chú đặc biệt của khách (không hành, thêm tương ớt…).</li>
<li>Đánh dấu đã kiểm trên phiếu, gắn phiếu vào túi đơn.</li></ol>
<h3>Thời gian</h3><ul>
<li>Bánh ra lò được cắt và đóng hộp ngay để giữ nóng.</li>
<li>Đơn chờ người giao: đặt trên kệ giữ nóng, không chồng quá số hộp quy định.</li></ul>"""),
            ("Bàn giao đơn cho giao hàng và đối tác", 0.25, """
<h3>Bàn giao</h3><ul>
<li>Đơn tại chỗ: chuyển ra quầy ra món, báo phục vụ số bàn.</li>
<li>Đơn giao hàng của cửa hàng: giao cho nhân viên giao hàng kèm phiếu, cho vào túi giữ nhiệt.</li>
<li>Đơn đối tác giao đồ ăn: kiểm tra mã đơn với tài xế trước khi giao, không giao nhầm đơn.</li></ul>
<h3>Vệ sinh khu vực</h3><ul>
<li>Lau thớt, dao lăn sau mỗi đợt cao điểm; thay dao lăn khi chuyển từ món có hải sản sang món khác nếu khách có ghi chú dị ứng.</li>
<li>Bổ sung hộp, túi, sốt chấm trước giờ cao điểm.</li></ul>"""),
        ],
        "quiz": [
            [("Đơn giao hàng phải có", ["Tem niêm phong trên hộp", "Chỉ cần túi nilon", "Không cần niêm phong"], 0),
             ("Bánh được cắt theo", ["Số miếng quy định cho từng cỡ bánh", "Tuỳ ý người cắt", "Yêu cầu của tài xế"], 0)],
            [("Trước khi bàn giao, cần kiểm tra", ["Số bánh, cỡ, đế, món phụ, ghi chú", "Chỉ số bánh", "Không cần kiểm tra"], 0),
             ("Đơn đang chờ người giao được đặt ở", ["Kệ giữ nóng", "Trên sàn", "Trong tủ mát"], 0)],
            [("Giao đơn cho tài xế đối tác cần", ["Đối chiếu mã đơn với tài xế", "Giao đơn bất kỳ đang có", "Để tài xế tự lấy"], 0),
             ("Bổ sung hộp, túi, sốt chấm nên làm khi nào?", ["Trước giờ cao điểm", "Khi đã hết", "Cuối ngày"], 0)],
        ],
        "cert": [
            ("Đơn có 3 hộp pizza giống nhau về hình thức. Bạn nên", ["Ghi hoặc dán nhãn món lên từng hộp", "Để nguyên, khách tự mở xem", "Gộp chung một túi không ghi"], 0),
            ("Phiếu ghi 'không hành' nhưng bánh có hành. Bạn", ["Báo Make line làm lại, không giao bánh sai", "Gỡ hành rồi giao", "Giao vì khách khó biết"], 0),
            ("Thiếu sốt chấm khi đóng đơn. Bạn", ["Bổ sung đủ trước khi bàn giao", "Giao thiếu, ghi chú sau", "Bỏ qua"], 0),
            ("Tài xế đối tác đến lấy nhưng mã đơn không khớp. Bạn", ["Không giao, kiểm tra lại đơn với thu ngân hoặc quản lý ca", "Giao đơn gần giống nhất", "Giao đơn đã chờ lâu nhất"], 0),
            ("Đặt bánh vào hộp đúng cách là", ["Đặt giữa hộp, không chạm nắp, đúng cỡ hộp", "Dùng hộp lớn nhất cho mọi bánh", "Gấp đôi bánh cho vừa hộp"], 0),
            ("Đơn giao hàng của cửa hàng được bàn giao", ["Cho nhân viên giao hàng kèm phiếu, trong túi giữ nhiệt", "Đặt ở cửa sau", "Đưa cho khách đang ăn tại chỗ"], 0),
        ],
    },
    {
        "code": "giao_hang",
        "name": "Giao hàng",
        "skill": "Giao hàng",
        "desc": "Nhận đơn, kiểm tra đơn, giao an toàn, thu tiền và xử lý tình huống khi giao hàng.",
        "lessons": [
            ("Nhận và kiểm tra đơn", 0.25, """
<h3>Trước khi đi</h3><ul>
<li>Đối chiếu phiếu: tên khách, địa chỉ, số điện thoại, số món, hình thức thanh toán.</li>
<li>Kiểm tra tem niêm phong, cho đơn vào túi giữ nhiệt, đóng kín túi.</li>
<li>Mang đủ tiền thối khi đơn thanh toán tiền mặt; ghi nhận giờ xuất phát.</li></ul>
<h3>Thiết bị</h3><ul>
<li>Kiểm tra xe, mũ bảo hiểm, áo đồng phục, túi giữ nhiệt sạch trước ca.</li></ul>"""),
            ("An toàn giao thông khi giao hàng", 0.25, """
<h3>Nguyên tắc</h3><ul>
<li>Luôn đội mũ bảo hiểm cài quai đúng cách, chấp hành tốc độ và tín hiệu giao thông.</li>
<li>Không dùng điện thoại khi đang điều khiển xe; dừng hẳn ở nơi an toàn nếu cần xem bản đồ hoặc gọi khách.</li>
<li>Trời mưa lớn, đường ngập: báo quản lý ca để thông báo khách, không cố đi qua đoạn ngập sâu.</li></ul>
<h3>Hàng hoá trên xe</h3><ul>
<li>Túi giữ nhiệt đặt chắc chắn, hộp bánh nằm phẳng.</li>
<li>An toàn của nhân viên quan trọng hơn thời gian giao.</li></ul>"""),
            ("Giao cho khách và thu tiền", 0.25, """
<h3>Khi đến nơi</h3><ul>
<li>Gọi khách khi đến gần, chào khách, xác nhận tên và đơn hàng.</li>
<li>Giao bánh nằm phẳng, mời khách kiểm tra số món.</li>
<li>Thu tiền đúng số trên hoá đơn, đếm trước mặt khách, thối tiền chính xác.</li></ul>
<h3>Tình huống</h3><ul>
<li>Không liên lạc được khách: gọi lại, nhắn tin, báo cửa hàng; chờ theo thời gian quy định của cửa hàng.</li>
<li>Khách phàn nàn thiếu món hoặc bánh nguội: xin lỗi, báo quản lý ca để xử lý, không tự hứa đền bù.</li>
<li>Về cửa hàng: nộp tiền và phiếu cho thu ngân, ghi nhận giờ hoàn thành.</li></ul>"""),
        ],
        "quiz": [
            [("Đơn được bảo quản khi giao bằng", ["Túi giữ nhiệt đóng kín", "Túi nilon", "Đặt trên giỏ xe"], 0),
             ("Trước khi xuất phát cần đối chiếu", ["Tên, địa chỉ, số món, hình thức thanh toán", "Chỉ địa chỉ", "Không cần đối chiếu"], 0)],
            [("Cần xem bản đồ khi đang đi, bạn", ["Dừng hẳn ở nơi an toàn rồi xem", "Vừa chạy vừa xem", "Nhờ khách chỉ đường qua loa ngoài"], 0),
             ("Đường ngập sâu trên tuyến giao, bạn", ["Báo quản lý ca, không cố đi qua", "Cố đi cho kịp giờ", "Bỏ đơn quay về không báo"], 0)],
            [("Khách phàn nàn thiếu món, bạn", ["Xin lỗi và báo quản lý ca xử lý", "Hứa giảm giá 50%", "Tranh luận với khách"], 0),
             ("Sau khi giao xong, tiền thu được", ["Nộp cho thu ngân kèm phiếu", "Giữ đến cuối tuần", "Để lại trên xe"], 0)],
        ],
        "cert": [
            ("Đồ bảo hộ bắt buộc khi giao hàng là", ["Mũ bảo hiểm cài quai đúng cách", "Chỉ áo đồng phục", "Không bắt buộc"], 0),
            ("Đơn thanh toán tiền mặt, trước khi đi bạn cần", ["Mang đủ tiền thối", "Không cần chuẩn bị", "Nhờ khách chuyển khoản"], 0),
            ("Gọi khách ba lần không được. Bạn", ["Nhắn tin, báo cửa hàng và chờ theo thời gian quy định", "Để đơn ở cửa rồi về", "Huỷ đơn ngay"], 0),
            ("Khi giao, hộp bánh phải", ["Nằm phẳng trong túi giữ nhiệt", "Dựng đứng cho gọn", "Để ngoài túi cho nhanh"], 0),
            ("Điều quan trọng hơn thời gian giao là", ["An toàn của nhân viên", "Tốc độ", "Không có"], 0),
            ("Khi thu tiền của khách, bạn", ["Đếm trước mặt khách và thối chính xác", "Nhận rồi đi ngay", "Làm tròn có lợi cho mình"], 0),
        ],
    },
    {
        "code": "atvstp",
        "name": "An toàn vệ sinh thực phẩm (ATVSTP)",
        "skill": "ATVSTP",
        "desc": "Khoá bắt buộc cho mọi nhân viên: vệ sinh cá nhân, kiểm soát hạn dùng, nhiệt độ bảo quản, chống nhiễm chéo.",
        "lessons": [
            ("Vệ sinh cá nhân", 0.25, """
<h3>Rửa tay đúng cách</h3><ul>
<li>Rửa tay với xà phòng ít nhất 20 giây, rửa cả kẽ ngón và móng tay.</li>
<li>Rửa tay khi bắt đầu ca, sau khi đi vệ sinh, sau khi chạm rác, tiền, điện thoại, nguyên liệu sống, và khi chuyển việc.</li></ul>
<h3>Trang phục</h3><ul>
<li>Đồng phục sạch, mũ trùm tóc, tạp dề; móng tay cắt ngắn, không sơn móng.</li>
<li>Không đeo nhẫn, vòng tay, đồng hồ khi chế biến.</li></ul>
<h3>Sức khoẻ</h3><ul>
<li>Bị tiêu chảy, sốt, ho nhiều hoặc có vết thương hở ở tay: báo quản lý ca trước khi vào ca.</li></ul>"""),
            ("Kiểm soát hạn dùng và nhiệt độ", 0.25, """
<h3>Hạn dùng</h3><ul>
<li>Quản lý kiểm tra hạn dùng nguyên liệu và sản phẩm ở từng quầy vào đầu mỗi ca: ca sáng, ca chiều và ca tối.</li>
<li>Hàng hết hạn trong ngày được dán nhãn tròn màu cam để mọi người dễ nhận biết.</li>
<li>Nguyên liệu đã mở dán nhãn ngày mở và hạn dùng sau khi mở.</li>
<li>Xuất hàng theo nguyên tắc nhập trước xuất trước, hàng gần hết hạn dùng trước.</li></ul>
<h3>Nhiệt độ</h3><ul>
<li>Vùng nhiệt độ nguy hiểm cho vi khuẩn phát triển là từ 5 °C đến 60 °C.</li>
<li>Thực phẩm lạnh giữ dưới 5 °C, thực phẩm nóng giữ trên 60 °C; ghi nhiệt độ tủ mát, tủ đông vào sổ.</li></ul>"""),
            ("Chống nhiễm chéo và vệ sinh khu vực", 0.25, """
<h3>Chống nhiễm chéo</h3><ul>
<li>Tách riêng dụng cụ, thớt cho thực phẩm sống và thực phẩm chín theo màu quy định.</li>
<li>Thực phẩm sống để ngăn dưới, thực phẩm chín và rau ăn ngay để ngăn trên trong tủ mát.</li>
<li>Khách có ghi chú dị ứng: dùng dụng cụ sạch riêng và báo quản lý ca.</li></ul>
<h3>Vệ sinh khu vực</h3><ul>
<li>Làm sạch bề mặt tiếp xúc thực phẩm sau mỗi đợt làm việc và theo lịch vệ sinh của cửa hàng.</li>
<li>Rác có nắp đậy, đổ đúng giờ; không để rác gần khu vực chế biến.</li>
<li>Phát hiện côn trùng hoặc dấu hiệu chuột: báo quản lý ngay.</li></ul>
<h3>Căn cứ</h3><p>Luật An toàn thực phẩm số 55/2010/QH12 và các quy định hướng dẫn; tiêu chí kiểm tra vệ sinh của bộ phận audit nội bộ.</p>"""),
        ],
        "quiz": [
            [("Thời gian rửa tay với xà phòng tối thiểu là", ["20 giây", "5 giây", "2 phút"], 0),
             ("Nhân viên bị tiêu chảy trước ca làm việc nên", ["Báo quản lý ca trước khi vào ca", "Vẫn làm bình thường", "Chỉ cần đeo găng"], 0)],
            [("Vùng nhiệt độ nguy hiểm là", ["5 °C đến 60 °C", "0 °C đến 5 °C", "Trên 75 °C"], 0),
             ("Nhãn tròn màu cam trên nguyên liệu có nghĩa là", ["Hết hạn trong ngày", "Hàng mới nhập", "Hàng khuyến mãi"], 0)],
            [("Trong tủ mát, thực phẩm sống được để", ["Ngăn dưới", "Ngăn trên cùng", "Chung với rau ăn ngay"], 0),
             ("Phát hiện dấu hiệu chuột trong kho, bạn", ["Báo quản lý ngay", "Tự xử lý, không báo", "Bỏ qua"], 0)],
        ],
        "cert": [
            ("Hạn dùng ở các quầy được kiểm tra khi nào?", ["Đầu mỗi ca: sáng, chiều, tối", "Mỗi tuần một lần", "Khi có đoàn kiểm tra"], 0),
            ("Nguyên tắc xuất hàng trong kho là", ["Nhập trước xuất trước, hàng gần hết hạn dùng trước", "Lấy hàng mới nhất", "Lấy hàng gần cửa nhất"], 0),
            ("Thực phẩm nóng chờ phục vụ phải giữ ở nhiệt độ", ["Trên 60 °C", "Từ 20 °C đến 40 °C", "Dưới 5 °C"], 0),
            ("Khi chế biến, nhân viên không được", ["Đeo nhẫn, vòng tay, đồng hồ", "Đội mũ trùm tóc", "Mặc tạp dề"], 0),
            ("Nguyên liệu đã mở bao bì cần", ["Dán nhãn ngày mở và hạn dùng sau khi mở", "Để nguyên không ghi", "Dùng hết trong 1 giờ"], 0),
            ("Dùng chung thớt cho thịt sống và rau ăn ngay sẽ gây", ["Nhiễm chéo", "Không ảnh hưởng", "Rau ngon hơn"], 0),
        ],
    },
]
