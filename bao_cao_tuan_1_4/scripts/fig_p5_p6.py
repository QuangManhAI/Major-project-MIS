"""P5 – Xét duyệt nghỉ phép và P6 – Đánh giá hiệu suất, tăng lương, thăng chức: AS-IS và TO-BE.

AS-IS của P5, P6 là giả định (chưa phỏng vấn), cần xác nhận bằng câu 18–21 Phụ lục A.
"""
import bpmn
from bpmn import *

# Vẽ theo bảng ký hiệu của nhóm (Hình 2.1 báo cáo Nhóm 7), không theo màu mặc định của bpmn.py
bpmn.use_team_style()
from bpmn import SYS_FILL, PAIN_FILL

OUT = "../figures/"


def p5_as_is():
    d = Diagram(1460)
    d.pool("THE PIZZA COMPANY", [("nv", "Nhân viên", 95),
                                 ("ql", "Quản lý cửa hàng", 200),
                                 ("ns", "Phòng Nhân sự", 110)])
    d.event("s", 85, "nv", "start", label="Cần nghỉ")
    d.task("t1", 185, "nv", "Nhắn Zalo / gọi\nxin nghỉ", "manual")
    d.task("t2", 300, "ql", "Nhận tin, xem lịch\nca (Excel / giấy)", "manual")
    d.gateway("g1", 410, "ql", "x", "Đồng ý?", lpos="t")
    d.task("t3", 410, "ql", "Trả lời từ chối\nqua Zalo", "manual", dy=65, h=46)
    d.event("x1", 520, "ql", "end", label="Không được nghỉ", dy=65, lpos="r")
    d.task("t4", 520, "ql", "Tự sửa lịch ca", "manual", fill=PAIN_FILL)
    d.task("t5", 640, "ql", "Gọi điện tìm\nngười thay", "manual", fill=PAIN_FILL)
    d.gateway("g2", 750, "ql", "x", "Có người\nthay?", lpos="r")
    d.task("t7", 870, "ql", "Báo NV kết quả\nqua Zalo", "manual", dy=-45, h=46)
    d.event("e1", 975, "ql", "end", label="Đã cho nghỉ", dy=-45, lpos="r")
    d.task("t6", 870, "ql", "Chạy ca\nthiếu người", "manual", dy=50, h=46, fill=PAIN_FILL)
    d.event("e2", 975, "ql", "end", label="Ca thiếu người", dy=50, lpos="r")
    d.event("s3", 1090, "ns", "start", "timer", "Cuối tháng")
    d.task("t8", 1200, "ns", "Đối chiếu ngày nghỉ\nvới chấm công", "manual", fill=PAIN_FILL, w=118)
    d.task("t9", 1320, "ns", "Cập nhật số dư\nphép (Excel)", "manual", fill=PAIN_FILL)
    d.event("e9", 1420, "ns", "end")
    d.store("ds", 1240, d.at("ql", 55), "Excel\nphép năm")
    d.note("n1", 1060, d.lane_edge("ql", "top") + 10,
           "Giả định – cần xác nhận (câu 13, 18–19).\nKhông có lịch sử đơn nghỉ; QLCH không\nbiết NV còn bao nhiêu ngày phép; lịch\nnghỉ không gắn với lịch ca", w=215)
    d.flow("s", "t1")
    d.flow("t1", "t2", route="hv")
    d.flow("t2", "g1")
    d.flow("g1", "t3", route="v", label="Không", lab_dx=6, lab_dy=10)
    d.flow("t3", "x1")
    d.flow("g1", "t4", label="Có")
    d.flow("t4", "t5"); d.flow("t5", "g2")
    d.flow("g2", "t7", route="vh", label="Có", lab_dx=4, lab_dy=-4)
    d.flow("t7", "e1")
    d.flow("g2", "t6", route="vh", label="Không", lab_dx=4, lab_dy=14)
    d.flow("t6", "e2")
    d.flow("s3", "t8"); d.flow("t8", "t9"); d.flow("t9", "e9")
    d.assoc("t9", "ds", via=[(1320, d.at("ql", 55))], src="t", dst="r")
    d.save(OUT + "p5_asis.pdf"); d.save(OUT + "p5_asis.png")


def p6_as_is():
    d = Diagram(1460)
    d.pool("THE PIZZA COMPANY", [("ql", "Quản lý cửa hàng", 130),
                                 ("ns", "Phòng Nhân sự", 150),
                                 ("bod", "Ban điều hành", 95)])
    d.event("s", 85, "ql", "start", "timer", "Cuối năm")
    d.task("t1", 190, "ql", "Chấm NV trên file\nExcel riêng", "manual", fill=PAIN_FILL)
    d.task("t2", 310, "ql", "Email đề xuất tăng\nlương, thăng chức", "send")
    d.store("ds", 190, d.at("ns", 10), "Nhiều file\nExcel rời")
    d.task("t3", 420, "ns", "Gộp file của\ncác cửa hàng", "manual", fill=PAIN_FILL)
    d.task("t4", 540, "ns", "Tính lương mới\nbằng tay", "manual", fill=PAIN_FILL)
    d.gateway("g1", 650, "ns", "x", "Đủ thông\ntin?", lpos="b")
    d.task("t6", 650, "ql", "Chỉnh lại\nđề xuất", "manual")
    d.task("t7", 760, "ns", "Trình ban\nđiều hành", "send")
    d.task("t8", 870, "bod", "Duyệt quỹ lương", "manual")
    d.gateway("g2", 980, "bod", "x", "Duyệt?", lpos="r")
    d.task("t9", 1090, "ns", "Sửa lương trên\nhợp đồng / HRIS", "manual", fill=PAIN_FILL)
    d.task("t10", 1210, "ns", "Báo cửa hàng\nqua email", "send")
    d.event("e9", 1330, "ql", "end", label="NV biết\nlương mới", lpos="r")
    d.note("n1", 850, d.lane_edge("ql", "top") + 10,
           "Giả định – cần xác nhận (câu 20–21).\nTiêu chí mỗi cửa hàng hiểu một kiểu;\ncông thức rải rác nhiều file; không kiểm\ntra lương sàn khi thăng chức", w=210)
    d.flow("s", "t1"); d.flow("t1", "t2")
    d.flow("t2", "t3", route="hv")
    d.flow("t3", "t4"); d.flow("t4", "g1")
    d.flow("g1", "t6", route="v", label="Không", lab_dx=4, lab_dy=-12)
    d.flow("t6", "t2", via=[(650, d.at("ql", -50)), (310, d.at("ql", -50))], src="t", dst="t")
    d.flow("g1", "t7", label="Có")
    d.flow("t7", "t8", route="hv")
    d.flow("t8", "g2")
    d.flow("g2", "t4", via=[(980, d.at("bod", 38)), (540, d.at("bod", 38))], src="b", dst="b",
           label="Không – tính lại", lab_at=1, lab_dx=-420, lab_dy=-3)
    d.flow("g2", "t9", route="vh", label="Có", lab_dx=4, lab_dy=-6)
    d.flow("t9", "t10")
    d.flow("t10", "e9", route="hv")
    d.assoc("t3", "ds", route="h", dst="r")
    d.save(OUT + "p6_asis.pdf"); d.save(OUT + "p6_asis.png")


def p5_to_be():
    d = Diagram(1560)
    d.pool("THE PIZZA COMPANY", [("nv", "Nhân viên", 95),
                                 ("ql", "Quản lý cửa hàng", 115),
                                 ("sys", "Hệ thống Odoo\n(Time Off, add-on)", 150),
                                 ("ns", "Phòng Nhân sự", 100)])
    d.event("s", 85, "nv", "start", label="Cần nghỉ")
    d.task("t1", 190, "nv", "Gửi đơn nghỉ trên\ncổng nhân viên", "user")
    d.task("t2", 310, "sys", "Kiểm tra số dư phép\nvà ca đã công bố", "service", fill=SYS_FILL, w=118)
    d.gateway("g1", 425, "sys", "x", "Đủ số\ndư?", lpos="r")
    d.task("t3", 425, "sys", "Trả đơn, gợi ý\nnghỉ không lương", "send", fill=SYS_FILL, dy=52, h=44)
    d.event("x1", 530, "sys", "end", label="Đơn bị trả", dy=52, lpos="r")
    d.task("t4", 540, "ql", "Xem đơn, lịch ca\nvà người thay", "user")
    d.gateway("g2", 655, "ql", "x", "Duyệt?", lpos="t")
    d.task("t5", 655, "sys", "Báo từ chối\nkèm lý do", "send", fill=SYS_FILL, dy=-30, h=44, w=96)
    d.event("x2", 745, "sys", "end", label="Bị từ chối", dy=-30, lpos="b")
    d.gateway("g3", 790, "ql", "x", "> 3 ngày?", lpos="t")
    d.task("t6", 900, "ns", "Duyệt cấp 2", "user")
    d.gateway("g4", 1010, "ql", "x")
    d.task("t7", 1125, "sys", "Trừ số dư phép, loại\nNV khỏi đề xuất ca", "service", fill=SYS_FILL, w=125)
    d.gateway("g5", 1245, "sys", "x", "Trùng ca đã\ncông bố?", lpos="b")
    d.task("t8", 1245, "ql", "Tìm người thay\n(đổi ca – P3)", "user", sub=True)
    d.gateway("g6", 1350, "sys", "x")
    d.task("t9", 1440, "sys", "Báo kết quả\ncho NV", "send", fill=SYS_FILL, w=96)
    d.event("e9", 1525, "sys", "end", label="Hoàn tất", lpos="b")
    d.store("ds", 310, d.at("ns", 8), "Số dư phép\n(allocation)")
    d.note("n1", 330, d.lane_edge("nv", "top") + 12,
           "Nộp trước Thứ Năm để kịp\nxếp ca tuần sau (giả định,\ncần xác nhận câu 13)", w=150)
    d.flow("s", "t1"); d.flow("t1", "t2", route="hv")
    d.flow("t2", "g1")
    d.flow("g1", "t3", route="v", label="Không", lab_dx=6, lab_dy=10)
    d.flow("t3", "x1")
    d.flow("g1", "t4", route="vh", label="Có", lab_dx=4, lab_dy=-4)
    d.flow("t4", "g2")
    d.flow("g2", "t5", route="v", label="Không", lab_dx=4, lab_dy=14)
    d.flow("t5", "x2")
    d.flow("g2", "g3", label="Có")
    d.flow("g3", "t6", route="vh", label="Có", lab_dx=4, lab_dy=14)
    d.flow("t6", "g4", via=[(1010, d.at("ns", 0))], src="r", dst="b")
    d.flow("g3", "g4", label="Không")
    d.flow("g4", "t7", route="hv")
    d.flow("t7", "g5")
    d.flow("g5", "t8", route="v", label="Có", lab_dx=4, lab_dy=-10)
    d.flow("t8", "g6", route="hv")
    d.flow("g5", "g6", label="Không", lab_dx=2, lab_dy=12)
    d.flow("g6", "t9"); d.flow("t9", "e9")
    d.assoc("ds", "t2", route="v")
    d.point("n1b", 330, d.lane_edge("nv", "top") + 12 + 26)
    d.assoc("t1", "n1b", route="h")
    d.save(OUT + "p5_tobe.pdf"); d.save(OUT + "p5_tobe.png")


def p6_to_be():
    d = Diagram(1480)
    d.pool("THE PIZZA COMPANY", [("ql", "Quản lý cửa hàng", 110),
                                 ("sys", "Hệ thống Odoo\n(Employees, add-on)", 150),
                                 ("ns", "Phòng Nhân sự", 100),
                                 ("bod", "Ban điều hành", 90)])
    d.event("s", 85, "sys", "start", "timer", "Tháng 12\nkỳ đánh giá")
    d.task("t1", 190, "sys", "Mở kỳ đánh giá,\nsinh phiếu theo NV", "service", fill=SYS_FILL)
    d.task("t2", 310, "ql", "Chấm 4 tiêu chí,\nđề xuất thăng chức", "user", multi=True)
    d.task("t3", 430, "sys", "Tính điểm, xếp loại,\n% tăng, lương mới", "rule", fill=SYS_FILL, w=118)
    d.gateway("g1", 550, "sys", "x", "Đề xuất thăng chức\nvà điểm ≥ 80?", lpos="b")
    d.task("t4", 660, "sys", "+10% và áp lương\nsàn chức danh mới", "rule", fill=SYS_FILL, dy=-40, h=46, w=118)
    d.gateway("g2", 770, "sys", "x")
    d.task("t5", 880, "ns", "Rà soát bảng\ntăng lương", "user")
    d.gateway("g3", 990, "ns", "x", "Hợp lệ?", lpos="b")
    d.task("t6", 1100, "bod", "Phê duyệt\nquỹ lương", "user")
    d.task("t7", 1220, "sys", "Tạo phiên bản lương\nmới từ 01/01", "service", fill=SYS_FILL)
    d.task("t8", 1335, "sys", "Đổi chức danh, ghi\nlịch sử, báo NV", "send", fill=SYS_FILL)
    d.event("e9", 1430, "sys", "end", label="Lương mới\ncó hiệu lực")
    d.store("ds", 430, d.at("ns", 8), "Chính sách\ntăng lương")
    d.note("n1", 650, d.lane_edge("ql", "top") + 40,
           "Xếp loại A ≥ 90: +10%; B ≥ 80: +7%;\nC ≥ 65: +4%; D: 0%. Lương mới không\nthấp hơn lương tối thiểu vùng I", w=200)
    d.flow("s", "t1")
    d.flow("t1", "t2", route="hvh")
    d.flow("t2", "t3", route="hvh")
    d.flow("t3", "g1")
    d.flow("g1", "t4", route="vh", label="Có", lab_dx=4, lab_dy=-4)
    d.flow("t4", "g2", route="hv")
    d.flow("g1", "g2", label="Không")
    d.flow("g2", "t5", route="vh")
    d.flow("t5", "g3")
    d.flow("g3", "t2", via=[(990, d.at("ql", -40)), (310, d.at("ql", -40))], src="t", dst="t",
           label="Không – trả về chỉnh", lab_at=1, lab_dx=-170, lab_dy=-3)
    d.flow("g3", "t6", route="hv", label="Có", lab_dx=6, lab_dy=-4)
    d.flow("t6", "t7", route="hv")
    d.flow("t7", "t8"); d.flow("t8", "e9")
    d.assoc("ds", "t3", route="v")
    d.point("n1b", 660, d.lane_edge("ql", "top") + 40 + 49)
    d.assoc("t4", "n1b", route="v")
    d.save(OUT + "p6_tobe.pdf"); d.save(OUT + "p6_tobe.png")


if __name__ == "__main__":
    p5_as_is(); p5_to_be(); p6_as_is(); p6_to_be()
