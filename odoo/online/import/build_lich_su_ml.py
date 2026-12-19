"""Tạo file nhập "Doanh thu lịch sử (dữ liệu huấn luyện)" cho phân hệ tpc_du_bao_ml từ sheet 'Sales data'.

Chỉ lấy các ngày TRƯỚC 01/01/2026 (năm 2025): từ 2026 trở đi doanh thu đã nằm trong Dự báo & giờ công.
Extra Trees cần năm 2025 cho đặc trưng "cùng kỳ năm trước": backtest 06–08/2026 MAPE 11,06% khi có, 13,48% khi không.
Chỉ đọc cột ngày và tổng doanh thu, không đọc sheet có thông tin cá nhân. File ghi vào odoo/data/.

Chạy:  py -3.9 odoo/online/import/build_lich_su_ml.py
Rồi trên Odoo: Nhân công TPC → Dự báo ML & xếp ca → Doanh thu lịch sử → ⚙ → Nhập bản ghi → Tải tệp lên → Nhập.
"""
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from train_ml_model import load  # noqa: E402  (cùng hàm đọc Excel dùng để huấn luyện mô hình)

OUT = os.path.join(HERE, "..", "..", "data", "lich_su_doanh_thu_ml.xlsx")
COMPANY = "The Pizza Company"   # tên công ty trên edu-tpc


def main():
    sales, _ = load()
    days = sorted(d for d in sales if d.year < 2026)
    wb = Workbook()
    ws = wb.active
    ws.title = "Import"
    ws.append(["id", "Cửa hàng", "Ngày", "Doanh thu thực tế (đ)"])
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9E2F3")
    for d in days:
        ws.append([f"tpc_ml_ls_{d:%Y%m%d}", COMPANY, d.strftime("%Y-%m-%d"), round(sales[d])])
    for col, w in zip("ABCD", [22, 22, 12, 22]):
        ws.column_dimensions[col].width = w
    wb.save(OUT)
    print(f"Đã ghi {os.path.normpath(OUT)}: {len(days)} ngày, {days[0]:%d/%m/%Y} – {days[-1]:%d/%m/%Y}; "
          f"cột id dạng tpc_ml_ls_YYYYMMDD nên nhập lại chỉ cập nhật, không tạo trùng")


if __name__ == "__main__":
    main()
