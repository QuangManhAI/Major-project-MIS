"""Tạo file Excel giả lập đợt tăng lương theo đánh giá hiệu suất + thăng chức năm 2025 (hiệu lực 01/01/2026).

Dữ liệu giả: 26 nhân viên lấy theo danh sách trong backup tpc_hr; lương và điểm đánh giá là số giả lập.
Chạy: py odoo/scripts/gen_tang_luong.py  ->  odoo/data/tang_luong_2025.xlsx
"""
import datetime as dt
import os
import random

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "tang_luong_2025.xlsx")
random.seed(2025)

# (Họ tên, Bộ phận, Chức danh) theo hr_employee trong tpc_hr_2026-11-10_07-06-26.zip
EMPLOYEES = [
    ("Nguyễn Minh Khôi", "Quản lý", "Quản lý cửa hàng"), ("Trần Ngọc Ánh", "Quản lý", "Trợ lý quản lý"),
    ("Lê Hoàng Nam", "Quản lý", "Giám sát ca"), ("Phạm Khánh Linh", "Nhân sự", "Chuyên viên nhân sự"),
    ("Võ Gia Huy", "Nhân sự", "Trợ lý nhân sự"), ("Đặng Minh Quân", "Bếp", "Bếp trưởng"),
    ("Bùi Đức Anh", "Bếp", "Tổ trưởng bếp"), ("Hoàng Nhật Minh", "Bếp", "Nhân viên bếp"),
    ("Nguyễn Bảo Trân", "Bếp", "Nhân viên chế biến"), ("Phan Quốc Bảo", "Bếp", "Nhân viên làm bánh"),
    ("Trương Thảo Vy", "Phục vụ", "Tổ trưởng phục vụ"), ("Đỗ Anh Khoa", "Phục vụ", "Nhân viên phục vụ"),
    ("Huỳnh Ngọc Hân", "Phục vụ", "Nhân viên phục vụ"), ("Dương Tuấn Kiệt", "Phục vụ", "Nhân viên phục vụ"),
    ("Lý Phương Thảo", "Phục vụ", "Nhân viên phục vụ"), ("Mai Thanh Tùng", "Thu ngân", "Trưởng nhóm thu ngân"),
    ("Hồ Mỹ Duyên", "Thu ngân", "Nhân viên thu ngân"), ("Vũ Quang Huy", "Thu ngân", "Nhân viên thu ngân"),
    ("Đinh Lan Anh", "Thu ngân", "Nhân viên thu ngân"), ("Ngô Thiên Ân", "Thu ngân", "Nhân viên thu ngân"),
    ("Cao Minh Khang", "Kho vận", "Quản lý kho"), ("Tạ Hải Yến", "Kho vận", "Nhân viên kho"),
    ("Lâm Trung Hiếu", "Kho vận", "Nhân viên kiểm kê"), ("Châu Kim Ngân", "Giao nhận", "Nhân viên giao nhận"),
    ("Trịnh Bảo Ngọc", "Giao nhận", "Nhân viên đóng gói"),
]
# Lương tháng cơ sở năm 2025 theo chức danh (đ/tháng, giả lập)
BASE_WAGE = {
    "Quản lý cửa hàng": 18_000_000, "Trợ lý quản lý": 12_500_000, "Giám sát ca": 10_000_000,
    "Chuyên viên nhân sự": 11_000_000, "Trợ lý nhân sự": 8_500_000, "Bếp trưởng": 13_000_000,
    "Tổ trưởng bếp": 9_500_000, "Nhân viên bếp": 7_200_000, "Nhân viên chế biến": 7_000_000,
    "Nhân viên làm bánh": 7_400_000, "Tổ trưởng phục vụ": 8_800_000, "Nhân viên phục vụ": 6_800_000,
    "Trưởng nhóm thu ngân": 8_800_000, "Nhân viên thu ngân": 7_000_000, "Quản lý kho": 11_000_000,
    "Nhân viên kho": 7_200_000, "Nhân viên kiểm kê": 7_200_000, "Nhân viên giao nhận": 7_500_000,
    "Nhân viên đóng gói": 6_600_000,
}
DEPTS = ["Quản lý", "Nhân sự", "Bếp", "Phục vụ", "Thu ngân", "Kho vận", "Giao nhận"]
CRITERIA = [("Chuyên cần & đúng giờ", 0.25), ("Chất lượng công việc / audit", 0.30),
            ("Phục vụ khách hàng / khiếu nại", 0.20), ("Thái độ & làm việc nhóm", 0.25)]
# Ngưỡng điểm dưới (tăng dần, để MATCH xấp xỉ), mã, tên, % tăng
RATINGS = [(0, "D", "Chưa đạt", 0.00), (65, "C", "Đạt", 0.04), (80, "B", "Tốt", 0.07), (90, "A", "Xuất sắc", 0.10)]
TARGET = {"A": (91, 97), "B": (81, 88), "C": (68, 78), "D": (55, 63)}
PLAN = list("AAAA" + "B" * 9 + "C" * 9 + "DDD")
COMMENTS = {"A": "Vượt chỉ tiêu, được khách hàng khen", "B": "Hoàn thành tốt nhiệm vụ",
            "C": "Đạt yêu cầu, cần cải thiện tốc độ", "D": "Đi trễ nhiều lần, có khiếu nại"}
# Bậc trong lộ trình nghề nghiệp của cửa hàng (1 = nhân viên ... 5 = quản lý cửa hàng)
LEVEL = {"Quản lý cửa hàng": 5, "Trợ lý quản lý": 4, "Bếp trưởng": 4, "Giám sát ca": 3,
         "Chuyên viên nhân sự": 3, "Quản lý kho": 3, "Tổ trưởng bếp": 2, "Tổ trưởng phục vụ": 2,
         "Trưởng nhóm thu ngân": 2, "Trợ lý nhân sự": 2}
# Đề xuất thăng chức của QLCH (giả lập); Trương Thảo Vy xếp loại C nên sẽ không đủ điều kiện
PROMOTIONS = {"Mai Thanh Tùng": "Giám sát ca", "Đinh Lan Anh": "Trưởng nhóm thu ngân",
              "Lý Phương Thảo": "Tổ trưởng phục vụ", "Trương Thảo Vy": "Giám sát ca"}

FONT = "Arial"
BLUE, GREEN = Font(name=FONT, color="0000FF"), Font(name=FONT, color="008000")
BOLD, NORMAL = Font(name=FONT, bold=True), Font(name=FONT)
HEAD = Font(name=FONT, bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
INPUT_FILL = PatternFill("solid", fgColor="FFFF00")
TOTAL_FILL = PatternFill("solid", fgColor="DDEBF7")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
VND = '#,##0;(#,##0);"-"'
PCT = '0.0%;(0.0%);"-"'


def header(ws, row, titles, widths):
    for c, (t, w) in enumerate(zip(titles, widths), 1):
        cell = ws.cell(row, c, t)
        cell.font, cell.fill, cell.border = HEAD, HEAD_FILL, BOX
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.row_dimensions[row].height = 45


def put(ws, row, col, value, font=NORMAL, fmt=None):
    cell = ws.cell(row, col, value)
    cell.font, cell.border = font, BOX
    if fmt:
        cell.number_format = fmt
    return cell


wb = Workbook()

# 1. Chính sách: mọi tham số đầu vào nằm ở đây
po = wb.active
po.title = "Chính sách"
po.column_dimensions["A"].width, po.column_dimensions["B"].width = 38, 16
po.column_dimensions["C"].width, po.column_dimensions["D"].width = 14, 60
po["A1"] = "CHÍNH SÁCH TĂNG LƯƠNG THEO HIỆU SUẤT – KỲ ĐÁNH GIÁ NĂM 2025"
po["A1"].font = Font(name=FONT, bold=True, size=13)
po["A2"] = ("Chữ xanh dương / nền vàng = ô nhập liệu, có thể sửa. Chữ đen = công thức. "
            "Dữ liệu giả lập phục vụ đồ án, không phải lương thật.")
po["A2"].font = Font(name=FONT, italic=True, color="595959")

params = [("Ngày hiệu lực tăng lương", dt.date(2026, 1, 1), "dd/mm/yyyy", "Giả định: áp dụng từ đầu năm 2026"),
          ("Giờ công chuẩn / tháng", 208, "#,##0", "Giả định: 26 ngày x 8 giờ, dùng để quy đổi lương giờ"),
          ("Làm tròn lương mới đến (đ)", 1000, "#,##0", "Giả định: làm tròn đến nghìn đồng"),
          ("Lương tối thiểu vùng I 2026 (đ/tháng)", 5_310_000, VND,
           "Nguồn: Nghị định 293/2025/NĐ-CP, áp dụng từ 01/01/2026 (TP.HCM vùng I)")]
po["A4"], po["A4"].font = "Tham số chung", BOLD
for i, (label, val, fmt, note) in enumerate(params, 5):
    put(po, i, 1, label)
    c = put(po, i, 2, val, BLUE, fmt)
    c.fill = INPUT_FILL
    po.cell(i, 4, note).font = Font(name=FONT, italic=True, color="595959")
P_DATE, P_HOURS, P_ROUND, P_MIN = "'Chính sách'!$B$5", "'Chính sách'!$B$6", "'Chính sách'!$B$7", "'Chính sách'!$B$8"

po["A10"], po["A10"].font = "Tiêu chí đánh giá (thang 0–100)", BOLD
put(po, 11, 1, "Tiêu chí", BOLD), put(po, 11, 2, "Trọng số", BOLD)
for i, (name, w) in enumerate(CRITERIA, 12):
    put(po, i, 1, name)
    put(po, i, 2, w, BLUE, "0%").fill = INPUT_FILL
put(po, 16, 1, "Tổng trọng số (phải = 100%)", BOLD)
put(po, 16, 2, "=SUM(B12:B15)", BOLD, "0%")
po["D16"] = '=IF(ROUND(B16,4)=1,"OK","Kiểm tra lại: tổng trọng số khác 100%")'
po["D16"].font = Font(name=FONT, bold=True, color="C00000")

po["A18"], po["A18"].font = "Bảng xếp loại và mức tăng lương", BOLD
for c, t in enumerate(["Điểm tổng từ", "Mã", "Xếp loại", "% tăng lương"], 1):
    put(po, 19, c, t, BOLD)
for i, (lo, code, name, pct) in enumerate(RATINGS, 20):
    put(po, i, 1, lo, BLUE, "0").fill = INPUT_FILL
    put(po, i, 2, code, BLUE)
    put(po, i, 3, name, BLUE)
    put(po, i, 4, pct, BLUE, "0%").fill = INPUT_FILL
po["A25"] = "Ngưỡng điểm phải xếp tăng dần (công thức dùng MATCH xấp xỉ)."
po["A25"].font = Font(name=FONT, italic=True, color="595959")
R_LO, R_CODE, R_NAME, R_PCT = ("'Chính sách'!$A$20:$A$23", "'Chính sách'!$B$20:$B$23",
                               "'Chính sách'!$C$20:$C$23", "'Chính sách'!$D$20:$D$23")

po["A27"], po["A27"].font = "Thăng chức", BOLD
for i, (label, val, fmt, note) in enumerate([
        ("% tăng thêm khi thăng chức", 0.10, "0%", "Cộng thêm vào % tăng theo hiệu suất"),
        ("Điểm tổng tối thiểu để được thăng chức", 80, "0", "Giả định: chỉ xếp loại A hoặc B được thăng chức")], 28):
    put(po, i, 1, label)
    put(po, i, 2, val, BLUE, fmt).fill = INPUT_FILL
    po.cell(i, 4, note).font = Font(name=FONT, italic=True, color="595959")
po["A30"] = "Lương mới của người thăng chức = MAX(lương hiện tại x (1 + % hiệu suất + % thăng chức), lương sàn chức danh mới)."
po["A30"].font = Font(name=FONT, italic=True, color="595959")
P_PROMO, P_PROMO_MIN = "'Chính sách'!$B$28", "'Chính sách'!$B$29"

po["A32"], po["A32"].font = "Thang lương sàn theo chức danh (giả lập)", BOLD
for c, t in enumerate(["Chức danh", "Bậc", "Lương sàn (đ/tháng)"], 1):
    put(po, 33, c, t, BOLD)
titles = sorted(BASE_WAGE, key=lambda j: (-LEVEL.get(j, 1), -BASE_WAGE[j]))
for i, job in enumerate(titles, 34):
    put(po, i, 1, job, BLUE)
    put(po, i, 2, LEVEL.get(job, 1), BLUE, "0")
    put(po, i, 3, BASE_WAGE[job], BLUE, VND).fill = INPUT_FILL
J_LAST = 33 + len(titles)
J_NAME, J_FLOOR = f"'Chính sách'!$A$34:$A${J_LAST}", f"'Chính sách'!$C$34:$C${J_LAST}"

# 2. Danh sách tăng lương từng nhân viên
ws = wb.create_sheet("Tăng lương")
ws["A1"] = "BẢNG ĐÁNH GIÁ HIỆU SUẤT VÀ ĐỀ XUẤT TĂNG LƯƠNG NĂM 2025 – CỬA HÀNG DEMO LVS"
ws["A1"].font = Font(name=FONT, bold=True, size=13)
ws["A2"] = ("Nhập lương hiện tại, điểm 4 tiêu chí và chức danh đề xuất thăng chức (chữ xanh); "
            "các cột còn lại tự tính theo sheet Chính sách.")
ws["A2"].font = Font(name=FONT, italic=True, color="595959")
cols = ["Mã NV", "Họ tên", "Bộ phận", "Chức danh hiện tại", "Lương hiện tại (đ/tháng)"] + [c for c, _ in CRITERIA] +        ["Điểm tổng", "Mã xếp loại", "Xếp loại", "% tăng theo hiệu suất", "Đề xuất thăng chức lên",
        "Được thăng chức", "% tăng do thăng chức", "Chức danh sau đợt", "Lương sàn chức danh mới (đ/tháng)",
        "Tổng % tăng", "Lương mới (đ/tháng)", "Mức tăng (đ/tháng)", "% tăng thực tế", "Lương giờ hiện tại (đ)",
        "Lương giờ mới (đ)", "Ngày hiệu lực", "≥ lương tối thiểu vùng", "Nhận xét của QLCH"]
header(ws, 4, cols, [9, 22, 11, 22, 15, 12, 13, 14, 13, 9, 9, 10, 11, 20, 12, 11, 20, 15, 9, 15, 13, 10,
                     12, 12, 12, 11, 40])
first = 5
random.shuffle(PLAN)
for k, ((name, dept, job), rating) in enumerate(zip(EMPLOYEES, PLAN)):
    r = first + k
    wage = round(BASE_WAGE[job] * random.uniform(0.97, 1.03), -5)
    lo, hi = TARGET[rating]
    target = random.uniform(lo, hi)
    scores = [max(40, min(100, round(target + random.uniform(-6, 6)))) for _ in CRITERIA]
    # chỉnh tiêu chí cuối để điểm tổng không lệch sang hạng khác do làm tròn
    rest = sum(s * w for s, (_, w) in zip(scores[:-1], CRITERIA[:-1]))
    scores[-1] = max(40, min(100, round((target - rest) / CRITERIA[-1][1])))
    put(ws, r, 1, f"TPC{k + 1:03d}")
    put(ws, r, 2, name), put(ws, r, 3, dept), put(ws, r, 4, job)
    put(ws, r, 5, wage, BLUE, VND)
    for j, s in enumerate(scores):
        put(ws, r, 6 + j, s, BLUE, "0")
    put(ws, r, 10, f"=ROUND(F{r}*'Chính sách'!$B$12+G{r}*'Chính sách'!$B$13"
                   f"+H{r}*'Chính sách'!$B$14+I{r}*'Chính sách'!$B$15,1)", fmt="0.0")
    put(ws, r, 11, f"=INDEX({R_CODE},MATCH(J{r},{R_LO},1))")
    put(ws, r, 12, f"=INDEX({R_NAME},MATCH(J{r},{R_LO},1))")
    put(ws, r, 13, f"=INDEX({R_PCT},MATCH(J{r},{R_LO},1))", fmt=PCT)
    put(ws, r, 14, PROMOTIONS.get(name), BLUE).fill = INPUT_FILL
    put(ws, r, 15, f'=IF(N{r}="","Không",IF(J{r}>={P_PROMO_MIN},"Có","Không đủ điều kiện"))')
    put(ws, r, 16, f'=IF(O{r}="Có",{P_PROMO},0)', fmt=PCT)
    put(ws, r, 17, f'=IF(O{r}="Có",N{r},D{r})')
    put(ws, r, 18, f'=IF(O{r}="Có",INDEX({J_FLOOR},MATCH(N{r},{J_NAME},0)),0)', fmt=VND)
    put(ws, r, 19, f"=M{r}+P{r}", fmt=PCT)
    put(ws, r, 20, f"=MAX(ROUND(E{r}*(1+S{r})/{P_ROUND},0)*{P_ROUND},R{r})", fmt=VND)
    put(ws, r, 21, f"=T{r}-E{r}", fmt=VND)
    put(ws, r, 22, f"=IF(E{r}=0,0,U{r}/E{r})", fmt=PCT)
    put(ws, r, 23, f"=ROUND(E{r}/{P_HOURS},0)", fmt=VND)
    put(ws, r, 24, f"=ROUND(T{r}/{P_HOURS},0)", fmt=VND)
    put(ws, r, 25, f"={P_DATE}", GREEN, "dd/mm/yyyy")
    put(ws, r, 26, f'=IF(T{r}>={P_MIN},"Đạt","Dưới mức")')
    note = COMMENTS[rating] + ("; đề xuất thăng chức " + PROMOTIONS[name] if name in PROMOTIONS else "")
    put(ws, r, 27, note, BLUE)
last = first + len(EMPLOYEES) - 1
dv = DataValidation(type="list", formula1=f"={J_NAME}", allow_blank=True)
dv.error, dv.prompt = "Chọn chức danh có trong thang lương (sheet Chính sách)", "Để trống nếu không thăng chức"
ws.add_data_validation(dv)
dv.add(f"N{first}:N{last}")
t = last + 1
for c in range(1, 28):
    put(ws, t, c, None, BOLD).fill = TOTAL_FILL
ws.cell(t, 1).value = "Tổng / BQ"
for c, f, fmt in [(5, f"=SUM(E{first}:E{last})", VND), (10, f"=AVERAGE(J{first}:J{last})", "0.0"),
                  (15, f'=COUNTIF(O{first}:O{last},"Có")', '0" người"'),
                  (20, f"=SUM(T{first}:T{last})", VND), (21, f"=SUM(U{first}:U{last})", VND),
                  (22, f"=IF(E{t}=0,0,T{t}/E{t}-1)", PCT), (23, f"=AVERAGE(W{first}:W{last})", VND),
                  (24, f"=AVERAGE(X{first}:X{last})", VND)]:
    ws.cell(t, c).value, ws.cell(t, c).number_format = f, fmt
ws.cell(t, 22).comment = Comment("% tăng bình quân gia quyền theo quỹ lương = tổng lương mới / tổng lương cũ - 1", "TPC")
ws.freeze_panes = "C5"
ws.auto_filter.ref = f"A4:AA{last}"

# 3. Tổng hợp theo bộ phận và theo xếp loại
sm = wb.create_sheet("Tổng hợp")
sm["A1"] = "TỔNG HỢP ĐỢT TĂNG LƯƠNG NĂM 2025"
sm["A1"].font = Font(name=FONT, bold=True, size=13)
E = "'Tăng lương'!"
rng = lambda col: f"{E}${col}${first}:${col}${last}"
header(sm, 3, ["Bộ phận", "Số NV", "Quỹ lương cũ (đ/tháng)", "Quỹ lương mới (đ/tháng)",
               "Chênh lệch (đ/tháng)", "% tăng BQ", "Chi phí tăng thêm (đ/năm)", "Điểm BQ"],
       [16, 9, 18, 18, 16, 10, 20, 10])
for i, d in enumerate(DEPTS, 4):
    put(sm, i, 1, d)
    put(sm, i, 2, f"=COUNTIF({rng('C')},A{i})", fmt="0")
    put(sm, i, 3, f"=SUMIF({rng('C')},A{i},{rng('E')})", fmt=VND)
    put(sm, i, 4, f"=SUMIF({rng('C')},A{i},{rng('T')})", fmt=VND)
    put(sm, i, 5, f"=D{i}-C{i}", fmt=VND)
    put(sm, i, 6, f"=IF(C{i}=0,0,D{i}/C{i}-1)", fmt=PCT)
    put(sm, i, 7, f"=E{i}*12", fmt=VND)
    put(sm, i, 8, f"=IF(B{i}=0,0,SUMIF({rng('C')},A{i},{rng('J')})/B{i})", fmt="0.0")
dt_ = 4 + len(DEPTS)
put(sm, dt_, 1, "Toàn cửa hàng", BOLD)
for c, f, fmt in [(2, f"=SUM(B4:B{dt_ - 1})", "0"), (3, f"=SUM(C4:C{dt_ - 1})", VND),
                  (4, f"=SUM(D4:D{dt_ - 1})", VND), (5, f"=D{dt_}-C{dt_}", VND),
                  (6, f"=IF(C{dt_}=0,0,D{dt_}/C{dt_}-1)", PCT), (7, f"=E{dt_}*12", VND),
                  (8, f"=AVERAGE({rng('J')})", "0.0")]:
    put(sm, dt_, c, f, BOLD, fmt)
for c in range(1, 9):
    sm.cell(dt_, c).fill = TOTAL_FILL
put(sm, dt_ + 1, 1, "Kiểm tra số NV", Font(name=FONT, italic=True, color="595959"))
sm.cell(dt_ + 1, 2, f'=IF(B{dt_}=COUNTA({rng("B")}),"OK","Lệch")').font = Font(name=FONT, bold=True, color="C00000")

rr = dt_ + 3
for c, tt in enumerate(["Mã xếp loại", "Xếp loại", "% tăng", "Số NV", "Tỷ lệ NV", "Mức tăng (đ/tháng)"], 1):
    put(sm, rr, c, tt, HEAD).fill = HEAD_FILL
for i in range(len(RATINGS)):
    r, src = rr + 1 + i, 23 - i  # A → D
    put(sm, r, 1, f"='Chính sách'!B{src}", GREEN)
    put(sm, r, 2, f"='Chính sách'!C{src}", GREEN)
    put(sm, r, 3, f"='Chính sách'!D{src}", GREEN, "0%")
    put(sm, r, 4, f"=COUNTIF({rng('K')},A{r})", fmt="0")
    put(sm, r, 5, f"=D{r}/$B${dt_}", fmt=PCT)
    put(sm, r, 6, f"=SUMIF({rng('K')},A{r},{rng('U')})", fmt=VND)

# Thăng chức: số đề xuất, số được duyệt và phần tăng thêm so với chỉ tăng theo hiệu suất
pr = rr + len(RATINGS) + 3
for c, tt in enumerate(["Thăng chức", "Giá trị"], 1):
    put(sm, pr, c, tt, HEAD).fill = HEAD_FILL
for i, (label, f, fmt) in enumerate([
        ("Số đề xuất thăng chức", f'=COUNTIF({rng("N")},"?*")', "0"),
        ("Số được thăng chức", f'=COUNTIF({rng("O")},"Có")', "0"),
        ("Số không đủ điều kiện", f'=COUNTIF({rng("O")},"Không đủ điều kiện")', "0"),
        ("Mức tăng của nhóm thăng chức (đ/tháng)", f'=SUMIF({rng("O")},"Có",{rng("U")})', VND),
        ("Trong đó do thăng chức (đ/tháng)",
         f'=B{pr + 4}-SUMPRODUCT(({rng("O")}="Có")*(ROUND({rng("E")}*(1+{rng("M")})/{P_ROUND},0)*{P_ROUND}-{rng("E")}))',
         VND)], pr + 1):
    put(sm, i, 1, label)
    put(sm, i, 2, f, fmt=fmt)
sm.cell(pr + 5, 2).comment = Comment("Phần vượt so với trường hợp chỉ tăng theo hiệu suất "
                                     "(gồm % thăng chức và phần bù lên lương sàn chức danh mới)", "TPC")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.save(OUT)
print("saved", os.path.abspath(OUT))
