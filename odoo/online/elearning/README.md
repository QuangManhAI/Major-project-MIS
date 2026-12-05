# Tài liệu eLearning (P2 – Onboarding và đào tạo)

6 khoá theo quầy: Phục vụ, Thu ngân, Bếp – Make line, Bếp – Cut & Pack, Giao hàng, ATVSTP.
Mỗi khoá 3 bài (Bài viết), mỗi bài 2 câu hỏi nhanh, và 1 bài kiểm tra cấp chứng chỉ 6 câu (đạt 80%).
Nội dung là tài liệu MẪU do nhóm biên soạn (quy trình chung F&B, quy định ATTP, ý từ phỏng vấn), không phải tài liệu nội bộ của TPC.

## Thứ tự nhập vào Odoo (cần app eLearning và Khảo sát)
1. `04_khoa_hoc.xlsx` – eLearning → Khoá học → bánh răng → Nhập bản ghi.
2. `05_bai_hoc.xlsx` – eLearning → Nội dung → Nhập bản ghi (bài học + câu hỏi nhanh).
3. `06_bai_kiem_tra.xlsx` – Khảo sát → Nhập bản ghi (6 bài kiểm tra cấp chứng chỉ).
4. Mỗi khoá: Thêm nội dung → Chứng chỉ → chọn bài kiểm tra tương ứng.
5. (Tuỳ chọn) Thêm nội dung → Tài liệu → tải `giao_trinh_pdf/Giao_trinh_<quầy>.pdf`.

Mỗi file Excel có sheet "Huong dan". Nếu nhập lồng câu hỏi lỗi, sheet "Cau hoi" có câu hỏi dạng bảng để nhập tay.
Sửa nội dung ở `noi_dung.py` rồi chạy `py build_elearning.py` để sinh lại file.
