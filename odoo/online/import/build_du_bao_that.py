"""Chuyển sheet 'Sales data' của file doanh nghiệp (Data_do_an.xlsx) thành file nhập dự báo cho Odoo bản web.

Chỉ đọc sheet 'Sales data' (doanh thu, giờ công); không đọc các sheet có thông tin cá nhân.
File kết quả chứa số liệu thật của doanh nghiệp nên được ghi vào odoo/data/ (bị .gitignore chặn, không đưa lên GitHub).

Chạy:  py odoo/online/import/build_du_bao_that.py "C:/Users/<bạn>/Downloads/Data_do_an.xlsx"
"""
import os
import sys

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "data", "du_bao_2026_nhap_odoo.xlsx")
COMPANY = "[tên công ty trên Odoo]"
WAGE, COL = 40254, 0.1365


def load(path):
    raw = pd.read_excel(path, sheet_name="Sales data", header=None)
    b = raw.iloc[4:, 19:46].copy()
    b.columns = ["year", "month", "week", "day", "diw", "date", "DI", "HD", "TA_Ecom", "TA_Cus", "Aggr", "sales",
                 "tc_DI", "tc_HD", "tc_Ecom", "tc_Cus", "tc_Aggr", "tc", "guest", "bp_target", "fc_sales", "fc_docket",
                 "completion", "fc_wh", "act_wh", "col", "prod"]
    b = b[pd.to_numeric(b["act_wh"], errors="coerce").notna()].copy()
    b["date"] = pd.to_datetime(b["date"])
    for c in ["sales", "fc_sales", "bp_target", "fc_wh", "act_wh"]:
        b[c] = pd.to_numeric(b[c], errors="coerce").fillna(0.0)
    return b.sort_values("date")


def main(path):
    b = load(path)
    wb = Workbook()
    ws = wb.active
    ws.title = "Import"
    ws.append(["id", "Cửa hàng", "Ngày", "Doanh thu dự báo", "Doanh thu thực tế", "BP Target", "Forecast WH", "Actual WH"])
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9E2F3")
    for r in b.itertuples():
        ws.append([f"tpc_fc_main_{r.date:%Y%m%d}", COMPANY, r.date.strftime("%Y-%m-%d"), round(r.fc_sales),
                   round(r.sales), round(r.bp_target), round(r.fc_wh, 2), round(r.act_wh, 2)])
    for col, w in zip("ABCDEFGH", [24, 26, 12, 18, 18, 14, 12, 12]):
        ws.column_dimensions[col].width = w

    aug = b[b.date.dt.month == 8]
    over = int(((aug.act_wh * WAGE / aug.sales) > COL).sum())
    g = wb.create_sheet("Huong dan")
    for line in [
        "SỐ LIỆU THẬT của doanh nghiệp (sheet Sales data, file Data_do_an.xlsx) – chỉ dùng trong nhóm, không đăng công khai.",
        f"{len(b)} ngày, từ {b.date.min():%d/%m/%Y} đến {b.date.max():%d/%m/%Y}.",
        f"Kiểm tra tháng 8/2026: doanh thu {aug.sales.sum():,.0f} đ; Forecast WH {aug.fc_wh.sum():,.2f}; Actual WH {aug.act_wh.sum():,.2f}; "
        f"số ngày %COL vượt 13,65% = {over} (khớp Bảng 5.1 của báo cáo).",
        "Trước khi nhập: thay cột 'Cửa hàng' bằng đúng tên công ty trên Odoo (chọn cả cột → Tìm & thay thế).",
        "Nhân công TPC → Dự báo & giờ công → dạng danh sách → ⚙ → Nhập bản ghi → Tải tệp lên → Kiểm tra → Nhập.",
        "Cột id dạng tpc_fc_main_YYYYMMDD: nhập lại cùng file chỉ cập nhật, không tạo trùng.",
        "Muốn demo nhanh: chỉ giữ các dòng tháng 8 (31 dòng) rồi nhập.",
        "Lưu ý tháng 1/2026: Forecast WH trong file không theo công thức 13,65% (đã ghi trong Mục 5.6.5 của báo cáo).",
    ]:
        g.append([line])
    g.column_dimensions["A"].width = 130
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print(f"Đã ghi {os.path.normpath(OUT)}: {len(b)} ngày; T8 doanh thu {aug.sales.sum():,.0f}, "
          f"FWH {aug.fc_wh.sum():,.2f}, AWH {aug.act_wh.sum():,.2f}, vượt ngưỡng {over} ngày")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Cần đường dẫn tới Data_do_an.xlsx")
    main(sys.argv[1])
