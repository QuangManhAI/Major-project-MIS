"""Ghép báo cáo V5 = V4 (xuất từ Pages) + mục 5.10–5.12 mới (muc_5_10_v5.html in ra new.pdf bằng Chrome).

- Trang 129 (V4): xoá phần "5.10. Tổng kết" cũ ở nửa dưới, vì tổng kết được viết lại thành 5.12 ở cuối phần mới.
- Chèn các trang mới sau trang 129, đánh số 111…; các trang sau đó cộng thêm số trang mới.
- Mục lục, danh mục hình (thêm 1 trang), danh mục bảng, bookmark và đoạn "Thứ ba" ở 7.3 được cập nhật.

Chạy:  py -3.9 bao_cao_7_inter/v5/build_v5.py   (cần PyMuPDF; new.pdf in trước bằng Chrome headless)
"""
import os
import re

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "DoAnHTTTQL_Nhom7_v4.pdf")
NEW = os.path.join(HERE, "new.pdf")
OUT = os.path.join(HERE, "..", "DoAnHTTTQL_Nhom7_v5.pdf")
TIMES = "C:/Windows/Fonts/times.ttf"
CALIBRI = "C:/Windows/Fonts/calibri.ttf"
FT, FC = fitz.Font(fontfile=TIMES), fitz.Font(fontfile=CALIBRI)
WHITE = (1, 1, 1)
STEP, WRAP = 28.73, 23.7          # khoảng cách dòng mục lục; dòng thứ hai của mục dài
RIGHT = 522.0

d = fitz.open(SRC)
new = fitz.open(NEW)
N = new.page_count
FIRST_NEW = 111                   # số trang in của trang mới đầu tiên (trang 129 của V4 là số 110)


def wipe(page, rect):
    page.add_redact_annot(fitz.Rect(rect), fill=WHITE)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)


def fonts(page):
    page.insert_font(fontname="TNR", fontfile=TIMES)
    page.insert_font(fontname="CAL", fontfile=CALIBRI)


def footer(page, label):
    """Số trang Calibri 11, canh phải ở x=523 như bản Pages."""
    wipe(page, (440, 812, 560, 834))
    fonts(page)
    page.insert_text((523 - FC.text_length(label, 11), 826.3), label, fontname="CAL", fontsize=11)


def toc_line(page, y, x, text, num, wrap_x=72.0):
    """Một dòng mục lục: chữ, dấu chấm dẫn, số trang canh phải. Mục dài tự xuống dòng. Trả về y dòng kế."""
    fonts(page)
    size, base = 13, 11.58
    nw = FT.text_length(num, size)
    room = RIGHT - nw - 12
    if x + FT.text_length(text, size) > room:
        words, line = text.split(" "), ""
        while words and x + FT.text_length((line + " " + words[0]).strip(), size) <= RIGHT:
            line = (line + " " + words.pop(0)).strip()
        if not words:                               # dòng hai phải có chữ, không chỉ dấu chấm
            line, words = line.rsplit(" ", 1)[0], [line.rsplit(" ", 1)[1]]
        page.insert_text((x, y + base), line, fontname="TNR", fontsize=size)
        text, x, y = " ".join(words), wrap_x, y + WRAP
    page.insert_text((x, y + base), text, fontname="TNR", fontsize=size)
    x0 = x + FT.text_length(text, size) + 3
    dot = FT.text_length(".", size)
    n = int((RIGHT - nw - 2 - x0) / dot)
    page.insert_text((RIGHT - nw - 2 - n * dot, y + base), "." * n, fontname="TNR", fontsize=size)
    page.insert_text((RIGHT - nw, y + base), num, fontname="TNR", fontsize=size)
    return y + STEP


# ---------------------------------------------------------------- trang mới: số trang và vị trí các đề mục
heads = ["5.10. ", "5.10.1. ", "5.10.2. ", "5.10.3. ", "5.10.4. ", "5.11. ", "5.12. "]
titles, at = {}, {}
for i, pg in enumerate(new):
    footer(pg, str(FIRST_NEW + i))
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            bold = any("Bold" in s["font"] for s in l["spans"])
            for h in heads:
                if bold and t.startswith(h) and h not in at:
                    at[h], titles[h] = i, t
# chú thích lấy nguyên văn từ HTML (hai hình đặt cạnh nhau làm text trích từ PDF bị trộn dòng), trang tìm trong PDF
html = open(os.path.join(HERE, "muc_5_10_v5.html"), encoding="utf-8").read()
caps = [" ".join(re.sub(r"<[^>]+>", "", c).replace("&amp;", "&").split())
        for c in re.findall(r'<(?:figcaption|p class="cap")>(.*?)</(?:figcaption|p)>', html, re.S)]
figs = {}
for c in caps:
    key = re.match(r"(Hình|Bảng) 5\.\d+\. ", c).group(0)
    pages = [i for i, pg in enumerate(new) if pg.search_for(key)]
    figs[key] = (c, FIRST_NEW + pages[-1])          # chú thích nằm dưới hình/bảng: lần xuất hiện cuối
assert len(at) == len(heads), at
print("Đề mục:", {h: FIRST_NEW + i for h, i in at.items()})


def shift(n):
    return str(n + N)


# ---------------------------------------------------------------- mục lục (trang 3, 7, 8)
p3 = d[2]
for y, label, num in [(158.2, "DANH MỤC BẢNG BIỂU", "viii"), (186.9, "DANH MỤC TỪ VIẾT TẮT", "x")]:
    wipe(p3, (60, y - 2, 545, y + 17))
    toc_line(p3, y, 72, label, num)

p7, p8 = d[6], d[7]
wipe(p7, (60, 410, 545, 760))
wipe(p8, (60, 68, 545, 190))
rows = [(85, titles["5.10. "], at["5.10. "]), (98, titles["5.10.1. "], at["5.10.1. "]),
        (98, titles["5.10.2. "], at["5.10.2. "]), (98, titles["5.10.3. "], at["5.10.3. "]),
        (98, titles["5.10.4. "], at["5.10.4. "]), (85, titles["5.11. "], at["5.11. "]),
        (85, titles["5.12. "], at["5.12. "])]
rows = [(x, t, str(FIRST_NEW + i)) for x, t, i in rows] + [
    (72, "CHƯƠNG 6: QUY TRÌNH VẬN HÀNH THỰC TẾ", shift(111)),
    (85, "6.1. Quy trình tuyển dụng và đào tạo kỹ năng quầy", shift(111)),
    (85, "6.2. Quy trình lập lịch ca làm việc theo dự báo doanh thu", shift(111)),
    (85, "6.3. Quy trình chấm công Kiosk và kiểm soát %COL hằng ngày", shift(112)),
    (85, "6.4. Quy trình xét duyệt nghỉ phép liên thông xếp ca", shift(112)),
    (85, "6.5. Quy trình đánh giá hiệu suất, tính lương và quản trị trên Dashboard", shift(113)),
    (72, "CHƯƠNG 7: ĐÁNH GIÁ VÀ KẾT LUẬN", shift(114)),
    (85, "7.1. Đánh giá kết quả đạt được", shift(114)),
    (85, "7.2. Hạn chế của đề tài", shift(115)),
    (85, "7.3. Hướng phát triển trong tương lai", shift(116)),
    (72, "TÀI LIỆU THAM KHẢO", shift(117)),
    (72, "PHỤ LỤC A: BỘ CÂU HỎI PHỎNG VẤN CHÍNH THỨC", shift(120)),
    (72, "PHỤ LỤC B: PHIẾU KHẢO SÁT (GOOGLE FORM)", shift(122)),
    (72, "PHỤ LỤC C: MẪU BIÊN BẢN PHỎNG VẤN", shift(123)),
    (72, "PHỤ LỤC D: MINH CHỨNG QUÁ TRÌNH LÀM VIỆC", shift(124)),
]
page, y = p7, 412.7
for x, t, num in rows:
    if y > 735:
        page, y = p8, 73.1
    y = toc_line(page, y, x, t, num, wrap_x=72 if x == 85 else x)

# ---------------------------------------------------------------- danh mục bảng (trang 17): thêm 5.13–5.16 trước 7.1
p17 = d[16]
wipe(p17, (60, 395, 545, 416))
y = 397.7
for k in sorted(x for x in figs if x.startswith("Bảng")):
    t, num = figs[k]
    y = toc_line(p17, y, 72, t, str(num))
toc_line(p17, y, 72, "Bảng 7.1. Đối chiếu kết quả triển khai với các giá trị cải tiến từ V1 đến V10", shift(115))

# ---------------------------------------------------------------- số trang La Mã: trang 16–18 lùi một (thêm 1 trang danh mục hình)
for idx, lab in [(15, "viii"), (16, "ix"), (17, "x")]:
    footer(d[idx], lab)

# ---------------------------------------------------------------- trang 129: bỏ "5.10. Tổng kết" cũ (viết lại thành 5.12)
wipe(d[128], (60, 456, 545, 790))

# ---------------------------------------------------------------- số trang thân bài sau phần chèn
for idx in range(129, d.page_count):
    sp = [s for b in d[idx].get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]
          if s["bbox"][1] > 805 and s["text"].strip().isdigit()]
    assert len(sp) == 1, (idx + 1, sp)
    footer(d[idx], shift(int(sp[0]["text"])))

# ---------------------------------------------------------------- 7.3, đoạn "Thứ ba": tầng dự báo đã vào vận hành (mục 5.10)
p136 = d[135]
wipe(p136, (70, 229, 545, 340))
fonts(p136)
txt = ("Thứ ba, tầng dự báo và xếp ca đã chạy hằng đêm trong Odoo (mục 5.10) nhưng còn dùng doanh thu "
       "giả lập thay cho POS và thuật toán xếp ca tham lam. Bước tiếp theo là nối doanh thu POS thật, "
       "tự động hoá huấn luyện lại hằng tháng, chạy CP-SAT trên máy chủ riêng để ghi lịch tối ưu "
       "cả tuần vào Planning. Khi có dữ liệu POS theo giờ, chỉ cần thay đường cong giờ giả định; mô hình dự báo "
       "có thể bổ sung lịch khuyến mãi, mô hình xếp ca bổ sung nguyện vọng của nhân viên.")
# canh đều hai bên bằng tay (insert_textbox không giãn chữ với font nhúng), dòng cách 18,3 pt như bản gốc
words, lines, cur = txt.split(" "), [], []
for w in words:
    if cur and FT.text_length(" ".join(cur + [w]), 13) > 526.2 - 72:
        lines.append(cur)
        cur = []
    cur.append(w)
lines.append(cur)
assert len(lines) <= 6, len(lines)
sp = FT.text_length(" ", 13)
for k, ln in enumerate(lines):
    y, x = 231.6 + 11.58 + k * 18.3, 72.0
    gap = sp if k == len(lines) - 1 else (526.2 - 72 - sum(FT.text_length(w, 13) for w in ln)) / max(len(ln) - 1, 1)
    for w in ln:
        p136.insert_text((x, y), w, fontname="TNR", fontsize=13)
        x += FT.text_length(w, 13) + gap

# ---------------------------------------------------------------- ghép trang
d.delete_page(18)                                   # trang trắng "x" cuối phần mở đầu
fig_page = d.new_page(pno=15, width=595, height=842)  # danh mục hình, trang tiếp theo (vii)
y = 73.1
for k in sorted(x for x in figs if x.startswith("Hình")):
    t, num = figs[k]
    y = toc_line(fig_page, y, 72, t, str(num))
footer(fig_page, "vii")
d.insert_pdf(new, start_at=129)

# ---------------------------------------------------------------- bookmark
toc = []
for lvl, title, pno in fitz.open(SRC).get_toc():
    if title.startswith("5.10. Tổng kết"):
        for h in heads:
            toc.append([2 if h.count(".") == 2 else 3, titles[h], 130 + at[h]])
        continue
    if pno > 129:
        pno += N
    elif title in ("DANH MỤC BẢNG BIỂU", "DANH MỤC TỪ VIẾT TẮT"):
        pno += 1
    toc.append([lvl, title, pno])
d.set_toc(toc)
d.set_metadata({**d.metadata, "title": "v5", "creator": "Pages + build_v5.py"})
d.save(OUT, garbage=3, deflate=True)
print(f"Đã ghi {os.path.normpath(OUT)}: {d.page_count} trang (V4 143 + {N} trang mới); hình/bảng mới: {sorted(figs)}")
