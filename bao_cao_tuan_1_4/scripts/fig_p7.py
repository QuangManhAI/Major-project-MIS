"""P7 – Ghi nhận chi phí lương và đối chiếu %COL (kế toán chi phí nhân công): AS-IS và TO-BE.

AS-IS là giả định (chưa làm việc với phòng Kế toán), cần xác nhận trước khi chốt.
Vẽ theo bảng ký hiệu của nhóm (Hình 2.1 báo cáo Nhóm 7).
"""
import bpmn
from bpmn import *

bpmn.use_team_style()
from bpmn import SYS_FILL, PAIN_FILL

OUT = "../figures/"


def as_is():
    d = Diagram(1460)
    d.pool("THE PIZZA COMPANY", [("ql", "Quản lý cửa hàng", 100),
                                 ("ns", "Phòng Nhân sự", 125),
                                 ("kt", "Phòng Kế toán", 130)])
    d.event("s", 85, "ql", "start", "timer", "Cuối tháng")
    d.task("t1", 190, "ql", "Gửi bảng chấm\ncông (Excel)", "send")
    d.task("t2", 310, "ns", "Tính lương tháng\ntrên Excel", "manual", fill=PAIN_FILL)
    d.task("t3", 430, "ns", "Gửi bảng lương\ncho Kế toán", "send")
    d.store("ds", 430, d.at("kt", -12), "Excel\nbảng lương")
    d.task("t4", 560, "kt", "Nhập lại bảng lương,\nhạch toán thủ công", "manual", fill=PAIN_FILL, w=118)
    d.gateway("g1", 680, "kt", "x", "Khớp chấm\ncông?", lpos="t")
    d.task("t5", 795, "kt", "Chi lương qua\nngân hàng", "manual")
    d.task("t6", 915, "kt", "Lập báo cáo chi phí\nnhân công (Excel)", "manual", fill=PAIN_FILL, w=118)
    d.task("t7", 1040, "kt", "Gửi QLKV chi phí\nnhân công tháng", "send")
    d.event("e9", 1150, "kt", "end", label="Có COL thực tế\n(sau khoá sổ)", lpos="b")
    d.note("n1", 720, d.lane_edge("ql", "top") + 10,
           "Giả định – cần xác nhận với phòng Kế toán.\nBảng lương nhập 2 lần (NS rồi Kế toán);\n%COL thật chỉ có sau khoá sổ, nên P4\nphải dùng lương trung bình/giờ để ước tính", w=235)
    d.flow("s", "t1")
    d.flow("t1", "t2", route="hv")
    d.flow("t2", "t3")
    d.flow("t3", "t4", route="hv")
    d.flow("t4", "g1")
    d.flow("g1", "t2", via=[(680, d.at("kt", 52)), (225, d.at("kt", 52)), (225, d.at("ns", 0))],
           src="b", dst="l", label="Không – hỏi lại NS", lab_at=1, lab_dx=-300, lab_dy=-3)
    d.flow("g1", "t5", label="Có")
    d.flow("t5", "t6"); d.flow("t6", "t7"); d.flow("t7", "e9")
    d.assoc("ds", "t4", route="h")
    d.save(OUT + "p7_asis.pdf"); d.save(OUT + "p7_asis.png")


def to_be():
    d = Diagram(1560)
    d.pool("THE PIZZA COMPANY", [("sys", "Hệ thống Odoo\n(Accounting, add-on)", 150),
                                 ("ns", "Phòng Nhân sự", 125),
                                 ("kt", "Phòng Kế toán", 110),
                                 ("kv", "Quản lý\nkhu vực", 95)])
    d.event("s", 85, "sys", "start", "timer", "Ngày cuối\ntháng")
    d.task("t1", 190, "sys", "Tổng hợp giờ công\n(P4) và lương (P6)", "service", fill=SYS_FILL, w=118)
    d.task("t2", 315, "sys", "Tính chi phí lương\ntừng nhân viên", "rule", fill=SYS_FILL, w=118)
    d.task("t3", 430, "ns", "Kiểm tra bảng\nchi phí lương", "user")
    d.gateway("g1", 540, "ns", "x", "Đúng?", lpos="b")
    d.task("t3b", 660, "ns", "Sửa chấm công /\nphiên bản lương", "user", w=110)
    d.task("t4", 660, "sys", "Tạo bút toán nháp\nNợ 622, 642 – Có 334, 338", "service", fill=SYS_FILL, w=140)
    d.task("t5", 800, "kt", "Kiểm tra và\nghi sổ bút toán", "user")
    d.task("t6", 920, "kt", "Thanh toán lương\nNợ 334 – Có 112", "user", w=110)
    d.task("t7", 1040, "sys", "Tính %COL thực tế,\nso với ước tính P4", "service", fill=SYS_FILL, w=118)
    d.store("ds", 1040, d.at("kt", 0), "Sổ cái\n(account.move)")
    d.gateway("g2", 1155, "sys", "x", "Lệch quá\nngưỡng?", lpos="t")
    d.task("t8", 1265, "sys", "Cảnh báo QLKV", "send", fill=SYS_FILL, dy=42, h=46)
    d.task("t9", 1265, "kv", "Xem nguyên nhân,\nchỉnh định mức (P3)", "user", sub=True, w=118)
    d.gateway("g3", 1385, "sys", "x")
    d.event("e9", 1480, "sys", "end", label="Đóng kỳ\nlương tháng", lpos="b")
    d.note("n1", 110, d.lane_edge("kt", "top") + 12,
           "Tài khoản theo TT200 (gợi ý, cần xác nhận):\n622 chi phí nhân công trực tiếp (NV quầy, bếp);\n642 chi phí quản lý; 334 phải trả người lao\nđộng; 338 BHXH/BHYT/BHTN; 112 tiền gửi NH", w=250)
    d.flow("s", "t1"); d.flow("t1", "t2")
    d.flow("t2", "t3", route="hv")
    d.flow("t3", "g1")
    d.flow("g1", "t3b", label="Không")
    d.flow("t3b", "t1", via=[(660, d.at("ns", 47)), (190, d.at("ns", 47))], src="b", dst="b",
           label="Tính lại", lab_at=1, lab_dx=-200, lab_dy=-3)
    d.flow("g1", "t4", route="vh", label="Có", lab_dx=4, lab_dy=-6)
    d.flow("t4", "t5", via=[(800, d.at("sys", 0))], src="r", dst="t")
    d.flow("t5", "t6")
    d.flow("t6", "t7", via=[(980, d.at("kt", 0)), (980, d.at("sys", 0))], src="r", dst="l")
    d.flow("t7", "g2")
    d.flow("g2", "t8", route="vh", label="Có", lab_dx=4, lab_dy=14)
    d.flow("g2", "g3", label="Không")
    d.flow("t8", "t9", route="v")
    d.flow("t9", "g3", route="hv")
    d.flow("g3", "e9")
    d.assoc("t5", "ds", route="h")
    d.assoc("ds", "t7", route="v")
    d.save(OUT + "p7_tobe.pdf"); d.save(OUT + "p7_tobe.png")


if __name__ == "__main__":
    as_is(); to_be()
