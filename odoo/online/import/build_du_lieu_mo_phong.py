"""Sinh dữ liệu demo còn thiếu cho Odoo bản web.

  07a_ung_vien_candidate.xlsx  hr.candidate  – 20 ứng viên tên giả (từ bản sao lưu tpc_hr cũ của nhóm)
  07b_ho_so_ung_tuyen.xlsx     hr.applicant  – vị trí, nguồn, giai đoạn của 20 hồ sơ
  08_cham_cong_mau.xlsx        hr.attendance – chấm công 1 ngày (03/08/2026) để demo nút “Cập nhật giờ chấm công”
  09_don_nghi_mau.xlsx         hr.leave      – 3 đơn nghỉ trong tuần 03–09/08/2026 để demo P5 và Auto Plan tránh người nghỉ

Dự báo dùng số thật: xem build_du_bao_that.py.

Chạy:  py odoo/online/import/build_du_lieu_mo_phong.py
"""
import math
import os
from datetime import date, datetime, timedelta

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
COMPANY = "[tên công ty trên Odoo]"
WAGE, COL = 40254, 0.1365

APPLICANTS = [  # (họ tên, email, vị trí, nguồn, giai đoạn) – nguồn trống trong bản cũ được điền xoay vòng
    ("Nguyễn Gia Bảo", "Nhân viên phục vụ", "Phòng tuyển dụng gửi", "Mới"),
    ("Trần Khánh Vy", "Nhân viên bếp", "Standee", "Đã liên hệ"),
    ("Lê Minh Đức", "Nhân viên thu ngân", "Fanpage", "Hẹn phỏng vấn"),
    ("Phạm Ngọc Mai", "Nhân viên phục vụ", "Website Jobs", "Mới"),
    ("Võ Anh Tú", "Nhân viên bếp", "Người quen giới thiệu", "Đã liên hệ"),
    ("Đặng Hà My", "Trợ lý quản lý", "Phòng tuyển dụng gửi", "Hẹn phỏng vấn"),
    ("Bùi Quốc Đạt", "Nhân viên giao nhận", "Standee", "Đã phỏng vấn"),
    ("Hoàng Yến Nhi", "Nhân viên phục vụ", "Fanpage", "Mới"),
    ("Phan Đức Thịnh", "Nhân viên bếp", "Website Jobs", "Đề nghị nhận việc"),
    ("Đỗ Thùy Dương", "Nhân viên thu ngân", "Website Jobs", "Đã liên hệ"),
    ("Huỳnh Tuấn Anh", "Nhân viên phục vụ", "Người quen giới thiệu", "Hẹn phỏng vấn"),
    ("Dương Bảo Châu", "Nhân viên bếp", "Standee", "Mới"),
    ("Lý Hoài Nam", "Nhân viên đóng gói", "Fanpage", "Đã phỏng vấn"),
    ("Mai Diệu Linh", "Nhân viên thu ngân", "Website Jobs", "Đã liên hệ"),
    ("Hồ Trọng Nghĩa", "Giám sát ca", "Phòng tuyển dụng gửi", "Hẹn phỏng vấn"),
    ("Vũ Như Ý", "Nhân viên phục vụ", "Người quen giới thiệu", "Đề nghị nhận việc"),
    ("Ngô Mạnh Hùng", "Nhân viên bếp", "Standee", "Mới"),
    ("Đinh Tuệ Nhi", "Nhân viên phục vụ", "Fanpage", "Nhận việc"),
    ("Cao Phúc An", "Nhân viên giao nhận", "Website Jobs", "Đã phỏng vấn"),
    ("Tạ Thanh Bình", "Nhân viên thu ngân", "Phòng tuyển dụng gửi", "Nhận việc"),
]

# Bảng 4.2 – bình quân một ngày theo thứ, tháng 8/2026 (doanh thu nghìn đ, giờ thực tế, giờ định mức)
WEEKDAY = {0: (33588, 165.1, 93.5), 1: (51707, 205.6, 168.5), 2: (65802, 218.1, 208.1), 3: (31373, 171.7, 100.4),
           4: (40697, 164.9, 115.0), 5: (56830, 198.4, 195.4), 6: (63952, 204.6, 210.3)}
TOTAL_SALES, TOTAL_ACT, TOTAL_FC = 1530167916, 5881.95, 4863.44


def save(name, header, rows, guide, widths=None):
    wb = Workbook()
    ws = wb.active
    ws.title = "Import"
    ws.append(header)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9E2F3")
    for r in rows:
        ws.append(r)
    for i in range(len(header)):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = (widths or {}).get(i, 20)
    g = wb.create_sheet("Huong dan")
    for line in guide:
        g.append([line])
    g.column_dimensions["A"].width = 130
    wb.save(os.path.join(HERE, name))


def email(name):
    import unicodedata
    s = unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode().lower().replace("đ", "d")
    return ".".join(s.split()) + "@example.com"


def noise(i, amp):
    """Dao động cố định (không ngẫu nhiên) trong khoảng ±amp."""
    return 1 + amp * math.sin(i * 2.399)


def scale(values, total, ndigits):
    f = total / sum(values)
    out = [round(v * f, ndigits) for v in values]
    out[-1] = round(out[-1] + total - sum(out), ndigits)  # dồn phần lệch làm tròn vào ngày cuối
    return out


def main():
    # ---------- 07 ứng viên ----------
    save("07a_ung_vien_candidate.xlsx", ["partner_name", "email_from"],
         [[n, email(n)] for n, *_ in APPLICANTS],
         ["Bước 1. Tuyển dụng → Ứng viên (Candidates) → dạng danh sách → ⚙ → Nhập bản ghi.",
          "20 ứng viên tên giả lấy từ bản sao lưu CSDL cũ của nhóm, email @example.com.",
          "Nếu phiên bản Odoo không có menu Ứng viên (Candidates) thì bỏ file này, nhập thẳng file 07b (Odoo tự tạo ứng viên từ cột partner_name)."])
    save("07b_ho_so_ung_tuyen.xlsx", ["partner_name", "candidate_id", "email_from", "job_id", "source_id", "stage_id"],
         [[n, n, email(n), j, s, st] for n, j, s, st in APPLICANTS],
         ["Bước 2 (SAU file 07a, file 02 vị trí và khi đã tạo giai đoạn, nguồn). Tuyển dụng → Hồ sơ ứng tuyển → dạng danh sách → ⚙ → Nhập bản ghi.",
          "candidate_id khớp theo tên ứng viên ở file 07a; nếu không có model Ứng viên thì chọn 'Không nhập' cho cột này.",
          "job_id, source_id, stage_id khớp theo tên: tên vị trí, nguồn, giai đoạn trên Odoo phải giống hệt.",
          "Có đủ 6 giai đoạn để chụp pipeline; 2 hồ sơ ở 'Nhận việc' dùng để demo nút Tạo nhân viên."],
         {0: 22, 1: 22, 2: 30, 3: 22, 4: 24, 5: 20})

    # ---------- 08 chấm công 03/08/2026 ----------
    shifts = [("Nguyễn Minh Khôi", 7, 15), ("Trần Ngọc Ánh", 14, 22), ("Lê Hoàng Nam", 10, 18), ("Đặng Minh Quân", 9, 17),
              ("Bùi Đức Anh", 15, 23), ("Hoàng Nhật Minh", 10, 14), ("Nguyễn Bảo Trân", 17, 22), ("Phan Quốc Bảo", 17, 22),
              ("Trương Thảo Vy", 10, 18), ("Đỗ Anh Khoa", 10, 14), ("Huỳnh Ngọc Hân", 17, 22), ("Dương Tuấn Kiệt", 16, 22),
              ("Lý Phương Thảo", 11, 15), ("Mai Thanh Tùng", 9, 17), ("Hồ Mỹ Duyên", 15, 22), ("Vũ Quang Huy", 17, 22),
              ("Châu Kim Ngân", 16, 22), ("Trịnh Bảo Ngọc", 17, 22), ("Tạ Hải Yến", 17, 22)]
    day = date(2026, 8, 3)
    # Odoo nhập Datetime theo múi giờ của người nhập; ghi giờ Việt Nam
    rows = [[n, datetime.combine(day, datetime.min.time()) + timedelta(hours=f),
             datetime.combine(day, datetime.min.time()) + timedelta(hours=t)] for n, f, t in shifts]
    total = sum(t - f for _, f, t in shifts)
    save("08_cham_cong_mau.xlsx", ["employee_id", "check_in", "check_out"], rows,
         [f"Chấm công mẫu ngày 03/08/2026 cho 19 nhân viên, tổng {total} giờ (dữ liệu giả để demo).",
          "Chấm công → Chấm công (dạng danh sách) → ⚙ → Nhập bản ghi. Giờ ghi theo giờ Việt Nam; người nhập phải đặt múi giờ Asia/Ho_Chi_Minh.",
          "Sau khi nhập: Nhân công TPC → Dự báo & giờ công → chọn ngày 03/08/2026 → Hành động → Cập nhật giờ chấm công: cột Giờ chấm công sẽ ra "
          f"khoảng {total} giờ (Odoo có thể trừ giờ nghỉ trưa theo lịch làm việc)."],
         {0: 22, 1: 20, 2: 20})

    # ---------- 09 đơn nghỉ ----------
    save("09_don_nghi_mau.xlsx", ["employee_id", "holiday_status_id", "request_date_from", "request_date_to", "name"],
         [["Đỗ Anh Khoa", "[tên loại nghỉ phép năm trên Odoo]", "2026-08-04", "2026-08-05", "Về quê"],
          ["Hồ Mỹ Duyên", "[tên loại nghỉ phép năm trên Odoo]", "2026-08-07", "2026-08-07", "Thi học kỳ"],
          ["Hoàng Nhật Minh", "[tên loại nghỉ không lương trên Odoo]", "2026-08-08", "2026-08-09", "Việc gia đình"]],
         ["Thay cột holiday_status_id bằng đúng tên loại nghỉ trên Odoo (Ngày nghỉ → Cấu hình → Loại nghỉ).",
          "Ngày nghỉ → Quản lý → Đơn nghỉ (dạng danh sách) → ⚙ → Nhập bản ghi. Sau đó duyệt đơn (hoặc để quy tắc tpc_hr_mo_rong tự hoàn tất cấp hai).",
          "Demo: Auto Plan tuần 03–09/08 sẽ không xếp 3 người này vào các ngày nghỉ."],
         {1: 36, 2: 16, 3: 16, 4: 20})


if __name__ == "__main__":
    main()
