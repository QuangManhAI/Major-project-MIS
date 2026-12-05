"""Sinh file nhập eLearning cho Odoo từ noi_dung.py.

Kết quả (cùng thư mục):
  04_khoa_hoc.xlsx        -> slide.channel  (6 khoá)
  05_bai_hoc.xlsx         -> slide.slide    (18 bài dạng Bài viết, mỗi bài 2 câu hỏi nhanh)
  06_bai_kiem_tra.xlsx    -> survey.survey  (6 bài kiểm tra cấp chứng chỉ, đạt 80%)
  giao_trinh.json         -> nội dung cho script dựng giáo trình PDF

Chạy:  py odoo/online/elearning/build_elearning.py
"""
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from noi_dung import COURSES

HERE = os.path.dirname(os.path.abspath(__file__))


def shuffled(answers, correct, seed):
    """Xoay vòng đáp án theo seed để đáp án đúng không luôn đứng đầu (cố định, chạy lại ra giống nhau)."""
    k = seed % len(answers)
    order = list(range(len(answers)))[k:] + list(range(len(answers)))[:k]
    return [(answers[i], i == correct) for i in order]


def write(name, header, rows, guide, widths=None):
    wb = Workbook()
    ws = wb.active
    ws.title = "Import"
    ws.append(header)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9E2F3")
    for r in rows:
        ws.append(r)
    for i, _ in enumerate(header):
        col = ws.cell(1, i + 1).column_letter
        ws.column_dimensions[col].width = (widths or {}).get(i, 22)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=False, vertical="top")
    g = wb.create_sheet("Huong dan")
    for line in guide:
        g.append([line])
    g.column_dimensions["A"].width = 130
    wb.save(os.path.join(HERE, name))


def main():
    # ---------- 04 khoá học ----------
    rows = [[c["name"], f"<p>{c['desc']}</p><p>Tài liệu mẫu do nhóm biên soạn; cửa hàng thay bằng tài liệu chuẩn của quầy khi có.</p>",
             "training", "invite" if c["code"] != "atvstp" else "public", "members", True]
            for c in COURSES]
    write("04_khoa_hoc.xlsx",
          ["name", "description", "channel_type", "enroll", "visibility", "is_published"], rows,
          ["Bước 1. eLearning → Khoá học → (dạng danh sách) bánh răng → Nhập bản ghi → chọn file này → Kiểm tra → Nhập.",
           "channel_type = training: khoá có lộ trình, theo dõi tiến độ từng học viên.",
           "enroll = invite: quản lý ghi danh nhân viên mới vào khoá của quầy được phân; khoá ATVSTP để public cho mọi người tự vào học.",
           "visibility = members: chỉ người đã ghi danh mới thấy nội dung.",
           "Nếu Odoo báo không có cột nào, chọn tay trong cột 'Trường Odoo' (tên trường có thể khác nhẹ giữa các phiên bản)."],
          {1: 60})

    # ---------- 05 bài học + câu hỏi nhanh ----------
    hdr = ["name", "channel_id", "slide_category", "sequence", "completion_time", "is_published", "html_content",
           "question_ids/question", "question_ids/answer_ids/text_value", "question_ids/answer_ids/is_correct"]
    rows = []
    seed = 0
    for c in COURSES:
        for li, (title, hours, html) in enumerate(c["lessons"]):
            lesson_cells = [title, c["name"], "article", li + 1, hours, True, html.strip()]
            first_row_of_lesson = True
            for q, answers, correct in c["quiz"][li]:
                seed += 1
                for ai, (text, ok) in enumerate(shuffled(answers, correct, seed)):
                    lc = lesson_cells if first_row_of_lesson else [""] * len(lesson_cells)
                    qc = [q] if ai == 0 else [""]
                    rows.append(lc + qc + [text, ok])
                    first_row_of_lesson = False
    write("05_bai_hoc.xlsx", hdr, rows,
          ["Bước 2 (SAU file 04). eLearning → Nội dung (Contents) → bánh răng → Nhập bản ghi → chọn file này.",
           "Mỗi bài học là một Bài viết (slide_category = article), nội dung HTML ở cột html_content; thời lượng tính bằng giờ (0,25 = 15 phút).",
           "Mỗi bài có 2 câu hỏi nhanh (question_ids). Dòng có ô bài học trống là câu hỏi/đáp án tiếp theo của bài ở dòng trên; dòng có ô câu hỏi trống là đáp án tiếp theo của câu hỏi ở dòng trên.",
           "Cột channel_id khớp theo TÊN khoá đã nhập ở file 04.",
           "Nếu nhập lồng câu hỏi bị lỗi: bỏ chọn 3 cột question_ids khi nhập (chỉ nhập bài học), rồi thêm câu hỏi tay trong từng bài (tab Câu hỏi) theo sheet 'Cau hoi' của file này."],
          {0: 34, 1: 26, 6: 50, 7: 50, 8: 50})
    # thêm sheet câu hỏi dạng dễ đọc để nhập tay khi cần
    from openpyxl import load_workbook
    wb = load_workbook(os.path.join(HERE, "05_bai_hoc.xlsx"))
    ws = wb.create_sheet("Cau hoi")
    ws.append(["Khoá", "Bài", "Câu hỏi", "Đáp án A", "Đáp án B", "Đáp án C", "Đáp án đúng"])
    for c in COURSES:
        for li, (title, _h, _x) in enumerate(c["lessons"]):
            for q, answers, correct in c["quiz"][li]:
                ws.append([c["name"], title, q] + answers + ["ABC"[correct]])
    for col, w in zip("ABCDEFG", [24, 34, 60, 40, 40, 40, 12]):
        ws.column_dimensions[col].width = w
    wb.save(os.path.join(HERE, "05_bai_hoc.xlsx"))

    # ---------- 06 bài kiểm tra cấp chứng chỉ ----------
    hdr = ["title", "certification", "scoring_type", "scoring_success_min", "description",
           "question_and_page_ids/title", "question_and_page_ids/question_type",
           "question_and_page_ids/suggested_answer_ids/value",
           "question_and_page_ids/suggested_answer_ids/is_correct",
           "question_and_page_ids/suggested_answer_ids/answer_score"]
    rows = []
    for c in COURSES:
        survey_cells = [f"Kiểm tra cuối khoá – {c['name']}", True, "scoring_with_answers", 80,
                        f"<p>6 câu, đạt từ 80% (5/6 câu). Đạt thì quản lý chuyển kỹ năng '{c['skill']}' sang cấp Đạt và gán vai trò Planning tương ứng.</p>"]
        first = True
        for qi, (q, answers, correct) in enumerate(c["cert"]):
            for ai, (text, ok) in enumerate(shuffled(answers, correct, qi + len(c["code"]))):
                sc = survey_cells if first else [""] * len(survey_cells)
                qc = [q, "simple_choice"] if ai == 0 else ["", ""]
                rows.append(sc + qc + [text, ok, 1 if ok else 0])
                first = False
    write("06_bai_kiem_tra.xlsx", hdr, rows,
          ["Bước 3. Khảo sát (Surveys) → bánh răng → Nhập bản ghi → chọn file này. Tạo 6 bài kiểm tra cấp chứng chỉ.",
           "certification = TRUE, scoring_type = scoring_with_answers, scoring_success_min = 80: đạt từ 80% (5/6 câu).",
           "Bước 4. Mở từng khoá eLearning → Thêm nội dung → loại Chứng chỉ (Certification) → chọn bài kiểm tra tương ứng.",
           "Bước 5. Khi nhân viên đạt: Nhân viên → hồ sơ → Kỹ năng 'Quầy làm việc' chuyển Đang học → Đạt, và thêm vai trò Planning của quầy (nối P2 với P3).",
           "Nếu nhập lồng câu hỏi bị lỗi: tạo bài kiểm tra tay và chép câu hỏi từ sheet 'Cau hoi'."],
          {0: 40, 4: 50, 5: 60, 7: 50})
    wb = load_workbook(os.path.join(HERE, "06_bai_kiem_tra.xlsx"))
    ws = wb.create_sheet("Cau hoi")
    ws.append(["Bài kiểm tra", "Câu hỏi", "Đáp án A", "Đáp án B", "Đáp án C", "Đáp án đúng"])
    for c in COURSES:
        for qi, (q, answers, correct) in enumerate(c["cert"]):
            sh = shuffled(answers, correct, qi + len(c["code"]))
            ws.append([c["name"], q] + [t for t, _ in sh] + ["ABC"[[ok for _, ok in sh].index(True)]])
    for col, w in zip("ABCDEF", [28, 60, 40, 40, 40, 12]):
        ws.column_dimensions[col].width = w
    wb.save(os.path.join(HERE, "06_bai_kiem_tra.xlsx"))

    # ---------- dữ liệu cho giáo trình PDF ----------
    with open(os.path.join(HERE, "giao_trinh.json"), "w", encoding="utf-8") as fh:
        json.dump([{"code": c["code"], "name": c["name"], "desc": c["desc"],
                    "lessons": [{"title": t, "html": h.strip()} for t, _x, h in c["lessons"]]}
                   for c in COURSES], fh, ensure_ascii=False, indent=1)

    n_q = sum(len(q) for c in COURSES for q in c["quiz"])
    n_c = sum(len(c["cert"]) for c in COURSES)
    correct_pos = [i for c in COURSES for qi, (q, a, k) in enumerate(c["cert"])
                   for i, (_t, ok) in enumerate(shuffled(a, k, qi + len(c["code"]))) if ok]
    print(f"{len(COURSES)} khoá, {sum(len(c['lessons']) for c in COURSES)} bài, {n_q} câu hỏi nhanh, {n_c} câu kiểm tra")
    print("vị trí đáp án đúng (bài kiểm tra):", {p: correct_pos.count(p) for p in sorted(set(correct_pos))})


if __name__ == "__main__":
    main()
