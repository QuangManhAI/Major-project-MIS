"""Nhập đợt tăng lương (hiệu suất + thăng chức) từ odoo/data/tang_luong_2025.xlsx vào Odoo qua XML-RPC.

Lương mới được tính lại từ ô nhập liệu + sheet Chính sách (cùng quy tắc với công thức Excel),
nên không cần mở file bằng Excel trước.
- Odoo 19+ (có hr.version): mỗi nhân viên có phiên bản lương cũ và phiên bản mới từ ngày hiệu lực.
- Người được thăng chức: cập nhật chức danh (job_title, job_id) trên hồ sơ nhân viên.
- Odoo 17/18: cài hr_contract, tạo HĐ cũ (đã kết thúc) + HĐ mới (đang chạy).
Chạy: py odoo/scripts/import_tang_luong.py [--dry-run]
Tài khoản qua biến môi trường ODOO_URL, ODOO_DB, ODOO_USER, ODOO_PASSWORD.
"""
import bisect
import datetime as dt
import os
import sys
import xmlrpc.client
from decimal import ROUND_HALF_UP, Decimal

from openpyxl import load_workbook

XLSX = os.path.join(os.path.dirname(__file__), "..", "data", "tang_luong_2025.xlsx")
URL = os.environ.get("ODOO_URL", "http://localhost:8069")
DB = os.environ.get("ODOO_DB", "major-project-mis")
USER = os.environ.get("ODOO_USER", "admin")
PWD = os.environ.get("ODOO_PASSWORD", "admin")
OLD_START = "2025-01-01"


def read_plan():
    wb = load_workbook(XLSX)
    po, ws = wb["Chính sách"], wb["Tăng lương"]
    eff = po["B5"].value.date() if isinstance(po["B5"].value, dt.datetime) else po["B5"].value
    hours, step = po["B6"].value, po["B7"].value
    weights = [po.cell(r, 2).value for r in range(12, 16)]
    bands = [tuple(po.cell(r, c).value for c in range(1, 5)) for r in range(20, 24)]
    los = [b[0] for b in bands]
    promo_pct, promo_min = po["B28"].value, po["B29"].value
    floor = {}
    for r in range(34, po.max_row + 1):
        if po.cell(r, 1).value:
            floor[po.cell(r, 1).value] = po.cell(r, 3).value
    col = {ws.cell(4, c).value: c for c in range(1, ws.max_column + 1)}
    get = lambda r, h: ws.cell(r, col[h]).value
    crit = [ws.cell(4, c).value for c in range(6, 10)]
    rows = []
    for r in range(5, ws.max_row + 1):
        code = get(r, "Mã NV")
        if not code or not str(code).startswith("TPC"):
            break
        old = get(r, "Lương hiện tại (đ/tháng)")
        # làm tròn half-up như ROUND của Excel, tránh lệch xếp loại ở sát ngưỡng (vd 79,95)
        raw = sum(Decimal(str(get(r, h))) * Decimal(str(w)) for h, w in zip(crit, weights))
        score = float(raw.quantize(Decimal("0.1"), ROUND_HALF_UP))
        _, rating, label, pct = bands[bisect.bisect_right(los, score) - 1]
        target = get(r, "Đề xuất thăng chức lên")
        promoted = bool(target) and score >= promo_min
        total = pct + (promo_pct if promoted else 0)
        new = max(round(old * (1 + total) / step) * step, floor[target] if promoted else 0)
        rows.append({"code": code, "name": get(r, "Họ tên"), "job": get(r, "Chức danh hiện tại"), "old": old,
                     "score": score, "rating": rating, "label": label, "pct": pct, "new": new,
                     "target": target, "promoted": promoted, "note": get(r, "Nhận xét của QLCH")})
    return eff, hours, rows


eff, hours, rows = read_plan()
print(f"Hiệu lực {eff:%d/%m/%Y}, {len(rows)} nhân viên")
for p in rows:
    promo = (" thăng chức -> " + p["target"]) if p["promoted"] else (" (không đủ ĐK thăng chức)" if p["target"] else "")
    print(f"{p['code']} {p['name']:<20} {p['score']:5.1f} {p['rating']} {p['pct']:4.0%} "
          f"{p['old']:>12,.0f} -> {p['new']:>12,.0f} (+{p['new'] / p['old'] - 1:5.1%}){promo}")
old_sum, new_sum = sum(p["old"] for p in rows), sum(p["new"] for p in rows)
print(f"Quỹ lương {old_sum:,.0f} -> {new_sum:,.0f} (+{new_sum / old_sum - 1:.2%})")
if "--dry-run" in sys.argv:
    sys.exit(0)

uid = xmlrpc.client.ServerProxy(URL + "/xmlrpc/2/common").authenticate(DB, USER, PWD, {})
if not uid:
    sys.exit(f"Không đăng nhập được {DB} với user {USER}: đặt ODOO_USER / ODOO_PASSWORD")
M = xmlrpc.client.ServerProxy(URL + "/xmlrpc/2/object", allow_none=True)
CTX = {"context": {"lang": "vi_VN", "tz": "Asia/Ho_Chi_Minh"}}


def x(model, method, *args, **kw):
    kw = {**CTX, **kw}
    return M.execute_kw(DB, uid, PWD, model, method, list(args), kw)


has_model = lambda m: bool(x("ir.model", "search", [("model", "=", m)]))
use_version = has_model("hr.version") and "wage" in x("hr.version", "fields_get", attributes=["type"])
if not use_version and not has_model("hr.contract"):
    ids = x("ir.module.module", "search", [("name", "=", "hr_contract")])
    x("ir.module.module", "button_immediate_install", ids)
    print("installed hr_contract")

eff_s, end_s = eff.isoformat(), (eff - dt.timedelta(days=1)).isoformat()
missing = []
for p in rows:
    emp = x("hr.employee", "search", [("name", "=", p["name"])], limit=1)
    if not emp:
        missing.append(p["name"]); continue
    emp = emp[0]
    if use_version:
        # phiên bản hiện có sớm nhất = lương cũ; thêm/ghi phiên bản từ ngày hiệu lực = lương mới
        vers = x("hr.version", "search_read", [("employee_id", "=", emp)], fields=["date_version"],
                 order="date_version")
        base = [v["id"] for v in vers if v["date_version"] < eff_s] or [vers[0]["id"]]
        x("hr.version", "write", base[:1], {"wage": p["old"], "date_version": OLD_START,
                                            "contract_date_start": OLD_START})
        cur = [v["id"] for v in vers if v["date_version"] == eff_s]
        created = not cur
        if cur:
            x("hr.version", "write", cur, {"wage": p["new"]})
        else:
            x("hr.version", "create", {"employee_id": emp, "date_version": eff_s, "wage": p["new"]})
    else:
        for name, start, end, wage, state in [(f"HĐLĐ 2025 – {p['name']}", OLD_START, end_s, p["old"], "close"),
                                              (f"HĐLĐ 2026 – {p['name']}", eff_s, False, p["new"], "open")]:
            vals = {"name": name, "employee_id": emp, "date_start": start, "date_end": end, "wage": wage}
            cid = x("hr.contract", "search", [("name", "=", name)], limit=1)
            created = not cid
            cid = cid[0] if cid else x("hr.contract", "create", vals)
            x("hr.contract", "write", [cid], {**vals, "state": state})
    if p["promoted"]:
        job = x("hr.job", "search", [("name", "=", p["target"])], limit=1)
        x("hr.employee", "write", [emp], {"job_title": p["target"], **({"job_id": job[0]} if job else {})})
    if created:  # chạy lại script chỉ cập nhật số, không ghi chatter trùng
        x("hr.employee", "message_post", [emp],
          body=f"Tăng lương theo đánh giá năm 2025: điểm {p['score']}, xếp loại {p['rating']} – {p['label']} "
               f"(+{p['pct']:.0%})"
               f"{'; thăng chức ' + p['job'] + ' → ' + p['target'] if p['promoted'] else ''}. Lương {p['old']:,.0f} đ → {p['new']:,.0f} đ/tháng, hiệu lực {eff:%d/%m/%Y}. "
               f"Nhận xét: {p['note']}")
print("done", len(rows) - len(missing), "nhân viên;", "thiếu:", missing or "không")
