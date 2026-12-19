"""Sinh phân hệ dữ liệu tpc_du_bao_ml (suy luận Extra Trees + xếp ca tham lam chạy ngay trong Odoo Online).

Huấn luyện trong safe_eval của Odoo Online quá chậm (bị cắt vì quá thời gian), nên tách hai nơi:
- train_ml_model.py huấn luyện Extra Trees bằng sklearn trên máy, xuất cây ra tpc_du_bao_ml_model.py;
- Odoo chỉ suy luận: tính đặc trưng, duyệt cây, dựng ca và gán người (Python thuần trong tpc_du_bao_ml_core.py).
Script này nhúng mô hình + lõi vào hành động máy chủ, kiểm tra safe_eval chạy được (không import, không thuộc tính "_",
không f-string, không closure, không .localize), rồi ghi XML và đóng gói .zip.

Chạy:  py -3.9 odoo/online/train_ml_model.py   (khi cần huấn luyện lại)
       py -3.12 odoo/online/build_ml_module.py
"""
import ast
import math
import os
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "tpc_du_bao_ml"
MOD = os.path.join(HERE, NAME)
FC = "tpc_labour_online.model_x_tpc_forecast"
RUN = "model_x_tpc_ml_run"
HIST = "model_x_tpc_ml_lich_su"

# ------------------------------------------------------------------ bảng nhu cầu (giống notebooks/van_hanh_tuan.py)
HOURS = list(range(9, 23))
ROLES = ["Phục vụ", "Thu ngân", "Bếp - Make line", "Bếp - Cut & Pack", "Giao hàng"]
CH = ["di", "dl", "tae", "tac", "agg"]
# giờ công cho 1 triệu doanh thu mỗi kênh, theo quầy (INTENSITY của notebook)
INTENSITY = {
    "Phục vụ":          [1.8, 0.0, 0.0, 0.1, 0.0],
    "Thu ngân":         [0.4, 0.2, 0.3, 0.8, 0.3],
    "Bếp - Make line":  [0.7, 0.7, 0.7, 0.7, 0.7],
    "Bếp - Cut & Pack": [0.2, 0.6, 0.6, 0.6, 0.6],
    "Giao hàng":        [0.0, 1.8, 0.0, 0.0, 0.0],
}
STATION_CAP = [8, 3, 6, 4, 6]
# Odoo chỉ có tổng doanh thu, không có doanh thu theo kênh: dùng tỷ trọng kênh bình quân 01–08/2026
# (sheet Sales data: tại chỗ 38,94%, giao hàng 14,82%, TA-Ecom 4,10%, TA-khách 12,62%, aggregator 29,52%)
SHARE = [0.3894, 0.1482, 0.0410, 0.1262, 0.2952]
MGMT_HOURS_DAY = 3 * 48 / 7


def bump(h, mu, sd):
    return math.exp(-0.5 * ((h + 0.5 - mu) / sd) ** 2)


def profiles(weekend):
    open_ = [1.0 if 10 <= h < 22 else 0.0 for h in HOURS]
    base = [0.15 * o for o in open_]
    if weekend:
        di = [b + 0.9 * bump(h, 12.5, 1.1) + 1.2 * bump(h, 18.8, 1.3) + 0.25 * bump(h, 15.5, 1.5) for b, h in zip(base, HOURS)]
        dl = [b + 0.8 * bump(h, 12.0, 1.0) + 1.2 * bump(h, 19.0, 1.3) for b, h in zip(base, HOURS)]
    else:
        di = [b + 0.7 * bump(h, 12.0, 0.8) + 1.2 * bump(h, 19.0, 1.1) for b, h in zip(base, HOURS)]
        dl = [b + 1.0 * bump(h, 11.8, 0.8) + 1.1 * bump(h, 19.2, 1.2) for b, h in zip(base, HOURS)]
    tac = [0.5 * a + 0.5 * b for a, b in zip(di, dl)]
    p = {"di": di, "dl": dl, "agg": dl, "tae": dl, "tac": tac}
    out = {}
    for k, v in p.items():
        v = [x * o for x, o in zip(v, open_)]
        out[k] = [x / sum(v) for x in v]
    return out


def work_table(weekend):
    p = profiles(weekend)
    return [[round(sum(INTENSITY[r][c] * SHARE[c] * p[CH[c]][i] for c in range(5)), 5) for i in range(len(HOURS))]
            for r in ROLES]


def min_crew():
    m = {r: [1 if 10 <= h < 22 else 0 for h in HOURS] for r in ROLES}
    m["Giao hàng"] = [0 if h >= 21 else v for v, h in zip(m["Giao hàng"], HOURS)]
    for r in ["Phục vụ", "Bếp - Make line"]:
        m[r][0] = 1
    for r in ["Phục vụ", "Bếp - Make line", "Thu ngân"]:
        m[r][-1] = 1
    return [m[r] for r in ROLES]


def prelude(with_model=True):
    """Hằng số + lõi; with_model nhúng thêm MODEL (cây Extra Trees do train_ml_model.py xuất) cho hành động dự báo."""
    consts = (f"ROLES = {ROLES!r}\nOPEN_FROM = {HOURS[0]}\nSTATION_CAP = {STATION_CAP!r}\n"
              f"MIN_CREW = {min_crew()!r}\nWORK_WD = {work_table(False)!r}\nWORK_WE = {work_table(True)!r}\n"
              f"MGMT_HOURS_DAY = {MGMT_HOURS_DAY!r}\n")
    with open(os.path.join(HERE, "tpc_du_bao_ml_core.py"), encoding="utf-8") as fh:
        code = consts + fh.read()
    if with_model:
        path = os.path.join(HERE, "tpc_du_bao_ml_model.py")
        if not os.path.exists(path):
            raise SystemExit("Chưa có tpc_du_bao_ml_model.py – chạy py -3.9 odoo/online/train_ml_model.py trước")
        with open(path, encoding="utf-8") as fh:
            code = fh.read() + "\n" + code
    return code


# ------------------------------------------------------------------ kiểm tra mã cho safe_eval
def check_code(code, where):
    tree = ast.parse(code, where)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            raise SystemExit(f"{where}: safe_eval cấm import")
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            raise SystemExit(f"{where}: safe_eval cấm thuộc tính '{node.attr}'")
        if isinstance(node, ast.Attribute) and node.attr == "localize":
            raise SystemExit(f"{where}: Odoo 20 dùng ZoneInfo, không có .localize – dùng replace(tzinfo=...)")
        if isinstance(node, ast.JoinedStr):
            raise SystemExit(f"{where}: tránh f-string, dùng %")
        if isinstance(node, ast.FunctionDef):
            for sub in ast.walk(node):
                if sub is not node and isinstance(sub, (ast.FunctionDef, ast.Lambda, ast.ListComp, ast.SetComp,
                                                        ast.DictComp, ast.GeneratorExp)):
                    raise SystemExit(f"{where}: hàm {node.name} (dòng {sub.lineno}) tạo closure – dùng vòng for")
    compile(code, where, "exec")


# ------------------------------------------------------------------ hành động chính
MAIN = """
tz = timezone(env.user.tz or 'Asia/Ho_Chi_Minh')
utc = timezone('UTC')
SLOT_NAME = 'TPC ML'
t0 = time.time()


# Odoo 20: timezone() trả ZoneInfo (không có .localize như pytz) – gắn múi giờ bằng replace(tzinfo=...)
def to_utc(day, hours):
    local = (datetime.datetime.combine(day, datetime.time(0, 0)) + datetime.timedelta(hours=hours)).replace(tzinfo=tz)
    return local.astimezone(utc).replace(tzinfo=None)


def to_local(dt):
    loc = dt.replace(tzinfo=utc).astimezone(tz)
    return loc.date().toordinal(), loc.hour + loc.minute / 60.0


def fmt(v):
    s = '%d' % round(v)
    out = ''
    while len(s) > 3:
        out = '.' + s[-3:] + out
        s = s[:-3]
    return s + out


THU = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']


def label(d):
    return '%s %s' % (THU[d.weekday()], d.strftime('%d/%m/%Y'))


Forecast = env['x_tpc_forecast']
Slot = env['planning.slot']
Run = env['x_tpc_ml_run']
role_ids = dict((r.name, r.id) for r in env['planning.role'].search([('name', 'in', ROLES)]))
companies = Forecast.search([('x_actual_sales', '>', 0)]).mapped('x_company_id')
if not companies:
    raise UserError('Chưa có ngày nào có doanh thu thực tế trong Dự báo & giờ công.')
runs = Run
for company in companies:
    rows = Forecast.search([('x_company_id', '=', company.id), ('x_date', '!=', False)], order='x_date')
    by_date = dict((r.x_date, r) for r in rows)
    actual = dict((r.x_date, r.x_actual_sales) for r in rows if r.x_actual_sales > 0)
    anchor = max(actual)
    # "Khởi tạo demo" chạy lại cửa sổ trượt với mốc lùi về quá khứ: chỉ dùng dữ liệu đến mốc đó
    if env.context.get('tpc_ml_anchor'):
        anchor = min(anchor, datetime.date.fromordinal(env.context['tpc_ml_anchor']))
    # lịch sử trước khi có Odoo (bảng riêng, không ảnh hưởng báo cáo %COL); trùng ngày thì lấy số trên Odoo
    sales = dict((h.x_date, h.x_sales) for h in env['x_tpc_ml_lich_su'].search(
        [('x_company_id', '=', company.id), ('x_sales', '>', 0)]))
    sales.update(actual)
    # chỉ suy luận: cây đã huấn luyện offline (MODEL), đặc trưng lấy từ doanh thu mới nhất nên cửa sổ vẫn trượt
    fc = ml_forecast(MODEL, sales, anchor)
    if not fc:
        raise UserError('%s: cần ít nhất 5 tuần doanh thu liên tục trước ngày dự báo.' % company.name)

    # ngày quá khứ chưa có dự báo ML (lần chạy đầu): điền dự báo trước 7 ngày – mọi đặc trưng lùi ≥ 7 ngày nên
    # không nhìn thấy doanh thu của chính ngày đó
    window = [d for d in sorted(actual) if anchor - 27 * ONE_DAY <= d <= anchor]
    for d in window:
        if not by_date[d].x_ml_forecast:
            row = ml_row(d, sales)
            if row is not None:
                by_date[d].write({'x_ml_forecast': round(ml_predict(MODEL, row))})
    # sai số thực tế 28 ngày gần nhất: dự báo ML đã đưa ra so với doanh thu thực tế, cạnh dự báo TPC và cùng thứ tuần trước
    live_pairs = [(actual[d], by_date[d].x_ml_forecast) for d in window if by_date[d].x_ml_forecast]
    tpc_pairs = [(actual[d], by_date[d].x_forecast_sales) for d in window
                 if by_date[d].x_forecast_sales and not by_date[d].x_ml_auto]
    naive_pairs = [(actual[d], sales[d - 7 * ONE_DAY]) for d in window if (d - 7 * ONE_DAY) in sales]

    # ghi dự báo 7 ngày tới; chỉ ghi đè "Doanh thu dự báo" ở dòng do phân hệ này tạo hoặc dòng còn trống
    col = company.x_tpc_col_target or 0.1365
    wage = company.x_tpc_avg_wage_hour or 40254.0
    for d in sorted(fc):
        r = by_date.get(d)
        vals = {'x_ml_forecast': round(fc[d]), 'x_ml_anchor': anchor}
        if not r:
            vals.update({'x_company_id': company.id, 'x_date': d, 'x_forecast_sales': round(fc[d]), 'x_ml_auto': True})
            by_date[d] = Forecast.create(vals)
        else:
            if r.x_ml_auto or not r.x_forecast_sales:
                vals.update({'x_forecast_sales': round(fc[d]), 'x_ml_auto': True})
            r.write(vals)

    # chọn ngày cần xếp: bỏ ngày đã có ca của người khác, ngày đã công bố, ngày đã xếp theo đúng dữ liệu này
    # "Khởi tạo demo" chỉ xếp ngày kế tiếp ở các mốc trung gian (tpc_ml_plan_days=1) cho nhanh
    days = sorted(fc)[:env.context.get('tpc_ml_plan_days') or HORIZON]
    lo, hi = to_utc(days[0] - 7 * ONE_DAY, 0), to_utc(days[-1] + 7 * ONE_DAY, 24)
    plan_days, notes = [], []
    for d in days:
        day_slots = Slot.search([('company_id', '=', company.id), ('start_datetime', '>=', to_utc(d, 0)),
                                 ('start_datetime', '<', to_utc(d, 24))])
        mine = day_slots.filtered(lambda s: s.name == SLOT_NAME)
        if day_slots - mine:
            notes.append('%s: đã có lịch nhập tay, giữ nguyên' % d.strftime('%d/%m'))
        elif mine.filtered(lambda s: s.state == '2_published'):   # Odoo 20: '1_draft' / '2_published'
            notes.append('%s: đã công bố, giữ nguyên' % d.strftime('%d/%m'))
        elif mine and by_date[d].x_ml_plan_anchor == anchor:
            notes.append('%s: đã xếp theo dữ liệu đến %s' % (d.strftime('%d/%m'), anchor.strftime('%d/%m')))
        else:
            mine.unlink()
            plan_days.append(d)

    emps = []
    res_of = {}
    for e in env['hr.employee'].search([('company_id', '=', company.id), ('planning_role_ids', '!=', False)]):
        off = set()
        for lv in env['hr.leave'].search([('employee_id', '=', e.id), ('state', '=', 'validate'),
                                          ('date_from', '<', hi), ('date_to', '>', lo)]):
            k = to_local(lv.date_from)[0]
            while k <= to_local(lv.date_to)[0]:
                off.add(k)
                k += 1
        emps.append({'id': e.id, 'roles': e.planning_role_ids.mapped('name'), 'off': off,
                     'max_h': e.resource_calendar_id.hours_per_week or 48})
        res_of[e.id] = e.resource_id.id
    # Odoo 20: ca gắn người qua resource_ids (many2many); employee_ids chỉ là trường tính từ resource_ids
    busy = {}
    for s in Slot.search([('company_id', '=', company.id), ('start_datetime', '<', hi), ('end_datetime', '>', lo),
                          ('resource_ids', '!=', False)]):
        a, b = to_local(s.start_datetime), to_local(s.end_datetime)
        for emp_id in s.employee_ids.ids:
            busy.setdefault(emp_id, []).append((a[0], a[1], b[1] if b[0] == a[0] else 24 + b[1], week_key(a[0])))

    shifts = filled = 0
    plan_lines = []
    for d in plan_days:
        sales_d = by_date[d].x_forecast_sales
        need = need_for_day(d, sales_d, col, wage, MGMT_HOURS_DAY)
        vals = []
        hours = empty = 0
        for emp, role, start, L in assign_day(d, need, emps, busy):
            vals.append({'name': SLOT_NAME, 'company_id': company.id, 'role_id': role_ids.get(role, False),
                         'resource_ids': [(6, 0, [res_of[emp]] if emp else [])],
                         'start_datetime': to_utc(d, start), 'end_datetime': to_utc(d, start + L)})
            hours += L
            if emp:
                filled += 1
            else:
                empty += 1
        shifts += len(vals)
        Slot.create(vals)
        by_date[d].write({'x_ml_plan_anchor': anchor})
        plan_lines.append('%s: doanh thu dự báo %s đ → %s ca, %s giờ quầy, %s ca chưa có người (giờ đề xuất %.0f)' % (
            label(d), fmt(sales_d), len(vals), hours, empty, by_date[d].x_required_hours))

    info = MODEL['info']
    coef = sorted(zip(FEATURES, info['importance']), key=lambda t: -t[1])
    runs |= Run.create({
        'x_company_id': company.id, 'x_anchor': anchor,
        'x_train_from': datetime.datetime.strptime(info['trained_from'], '%Y-%m-%d').date(),
        'x_model_to': datetime.datetime.strptime(info['trained_to'], '%Y-%m-%d').date(),
        'x_n_train': info['n_train'], 'x_n_trees': info['n_trees'], 'x_seconds': round(time.time() - t0, 1),
        'x_backtest_mape': info['mape_walk_forward'], 'x_live_mape': round(ml_mape(live_pairs), 2),
        'x_tpc_mape': round(ml_mape(tpc_pairs), 2), 'x_naive_mape': round(ml_mape(naive_pairs), 2),
        'x_shift_count': shifts, 'x_open_count': shifts - filled,
        'x_forecast_text': '\\n'.join('%s   %s đ' % (label(d), fmt(fc[d])) for d in sorted(fc)),
        'x_plan_text': '\\n'.join(plan_lines + notes) or 'Không có ngày nào cần xếp',
        'x_coef_text': '\\n'.join('%-22s %5.1f%%' % (n, b * 100) for n, b in coef),
    })

r = runs[:1]
action = {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
    'title': 'Đã dự báo 7 ngày sau %s' % r.x_anchor.strftime('%d/%m/%Y'), 'type': 'success', 'sticky': True,
    'message': 'Mô hình Extra Trees huấn luyện offline đến %s. Sai số 28 ngày gần nhất: ML %.1f%% · dự báo TPC %s · '
               'cùng thứ tuần trước %.1f%%. Xếp %s ca mới (%s ca chưa có người), %.1f giây. '
               'Chi tiết: Dự báo ML & xếp ca → Lịch sử dự báo.'
               % (r.x_model_to.strftime('%d/%m/%Y'), r.x_live_mape,
                  ('%.1f%%' % r.x_tpc_mape) if r.x_tpc_mape else 'không có số',
                  r.x_naive_mape, r.x_shift_count, r.x_open_count, r.x_seconds)}}
"""


# Giả lập doanh thu thay cho máy POS (demo): điền doanh thu thực tế từ sau ngày thực tế cuối đến hôm qua
# (đến hôm nay nếu đã sau 22:00 hoặc gọi từ "Khởi tạo demo"). Dòng giả lập gắn cờ x_ml_gia_lap.
SIM = """
tz = timezone(env.user.tz or 'Asia/Ho_Chi_Minh')
now = datetime.datetime.now(tz)
last = now.date() if (env.context.get('tpc_ml_sim_today') or now.hour >= 22) else now.date() - ONE_DAY
Forecast = env['x_tpc_forecast']
created = filled = 0
for company in Forecast.search([('x_actual_sales', '>', 0)]).mapped('x_company_id'):
    rows = Forecast.search([('x_company_id', '=', company.id), ('x_date', '!=', False)])
    by_date = dict((r.x_date, r) for r in rows)
    actual = dict((r.x_date, r.x_actual_sales) for r in rows if r.x_actual_sales > 0)
    sales = dict((h.x_date, h.x_sales) for h in env['x_tpc_ml_lich_su'].search(
        [('x_company_id', '=', company.id), ('x_sales', '>', 0)]))
    sales.update(actual)
    d = max(actual) + ONE_DAY
    ratio = sim_ratio(sales, max(actual))
    while d <= last:
        v = sim_sales(d, sales, ratio)
        sales[d] = v
        if d in by_date:
            # dòng đã có (vd. dự báo 01–06/09 của Sơn) chỉ được điền cột thực tế đang trống
            by_date[d].write({'x_actual_sales': v, 'x_ml_gia_lap': True})
            filled += 1
        else:
            Forecast.create({'x_company_id': company.id, 'x_date': d, 'x_actual_sales': v,
                             'x_ml_gia_lap': True, 'x_ml_auto': True})
            created += 1
        d += ONE_DAY
action = {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
    'title': 'Giả lập doanh thu đến %s' % last.strftime('%d/%m/%Y'), 'type': 'info', 'sticky': False,
    'message': 'Tạo %s ngày mới, điền doanh thu cho %s ngày đã có dòng.' % (created, filled)}}
"""

# Nút "Khởi tạo demo": giả lập doanh thu đến hết hôm nay, rồi chạy lại cửa sổ trượt với mốc từ 7 ngày trước đến
# hôm nay, nên mỗi ngày trong tuần qua đều có dự báo và ca do ML xếp trước khi diễn ra, như khi chạy thật hằng đêm.
# Chỉ suy luận (không huấn luyện) nên chạy trong vài giây.
DEMO = """
if env['x_tpc_ml_lich_su'].search_count([]) < 300:
    raise UserError('Chưa nhập Doanh thu lịch sử 2025 (Dự báo ML & xếp ca → Doanh thu lịch sử → ⚙ → Nhập bản ghi, '
                    'file lich_su_doanh_thu_ml.xlsx). Giả lập và đặc trưng "cùng kỳ năm trước" cần số này.')
env.ref('tpc_du_bao_ml.action_tpc_ml_gia_lap').with_context(tpc_ml_sim_today=True).run()
today = datetime.datetime.now(timezone(env.user.tz or 'Asia/Ho_Chi_Minh')).date()
ml = env.ref('tpc_du_bao_ml.action_tpc_ml_run')
for k in range(7, -1, -1):
    d = today - datetime.timedelta(days=k)
    # mốc trung gian chỉ xếp ngày kế tiếp; mốc hôm nay xếp đủ 7 ngày tới
    action = ml.with_context(tpc_ml_anchor=d.toordinal(), tpc_ml_plan_days=1 if k else 0).run()
"""

CLEAN = """
rows = env['x_tpc_forecast'].search([('x_ml_gia_lap', '=', True)])
own = rows.filtered(lambda r: r.x_ml_auto)
n_own, n_other = len(own), len(rows - own)
(rows - own).write({'x_actual_sales': 0.0, 'x_ml_gia_lap': False})
own.unlink()
action = {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
    'title': 'Đã xoá doanh thu giả lập', 'type': 'warning', 'sticky': False,
    'message': 'Xoá %s dòng do giả lập tạo, trả cột thực tế về 0 cho %s dòng có sẵn. '
               'Ca "TPC ML" trong Planning giữ nguyên.' % (n_own, n_other)}}
"""


# ------------------------------------------------------------------ mô hình và trường
DEFINED = {}   # trường đã khai báo theo mô hình, để kiểm tra depends trỏ tới trường khai báo trước


def field(model_xmlid, name, ttype, label, **kw):
    rid = f"field_{model_xmlid.split('.')[-1].replace('model_', '', 1)}_{name}"
    if kw.get("depends") and model_xmlid != FC:   # FC: depends có thể là trường sẵn có của tpc_labour_online
        missing = [d for d in kw["depends"].split(",") if d.split(".")[0] not in DEFINED.get(model_xmlid, ())]
        if missing:
            raise SystemExit(f"{rid}: depends {missing} chưa khai báo phía trên – Odoo sẽ báo 'Trường không xác định'")
    DEFINED.setdefault(model_xmlid, set()).add(name)
    out = [f'    <record id="{rid}" model="ir.model.fields">',
           f'        <field name="name">{name}</field>',
           f'        <field name="model_id" ref="{model_xmlid}"/>',
           f'        <field name="ttype">{ttype}</field>',
           f'        <field name="field_description">{escape(label)}</field>']
    if kw.get("relation"):
        out.append(f'        <field name="relation">{kw["relation"]}</field>')
    if kw.get("on_delete"):
        out.append(f'        <field name="on_delete">{kw["on_delete"]}</field>')
    if kw.get("help"):
        out.append(f'        <field name="help">{escape(kw["help"])}</field>')
    if kw.get("compute"):
        check_code(kw["compute"], rid)
        out += [f'        <field name="depends">{kw["depends"]}</field>',
                f'        <field name="compute">{escape(kw["compute"])}</field>',
                '        <field name="store" eval="True"/>',
                '        <field name="readonly" eval="True"/>']
    out.append('    </record>')
    return "\n".join(out)


def build_models():
    parts = ['<?xml version="1.0" encoding="utf-8"?>', "<odoo>",
             "    <!-- Thêm trường vào Dự báo & giờ công (không đổi trường cũ) -->",
             field(FC, "x_ml_forecast", "float", "Dự báo ML (đ)",
                   help="Dự báo Extra Trees gần nhất trước ngày này. Ngày quá khứ chưa có thì lấy dự báo walk-forward"),
             field(FC, "x_ml_auto", "boolean", "Dòng do ML tạo",
                   help="Bật: phân hệ Dự báo ML được ghi đè Doanh thu dự báo của dòng này"),
             field(FC, "x_ml_anchor", "date", "ML: dữ liệu đến ngày"),
             field(FC, "x_ml_plan_anchor", "date", "ML: xếp ca theo dữ liệu đến"),
             field(FC, "x_ml_gia_lap", "boolean", "Doanh thu giả lập",
                   help="Doanh thu thực tế do hành động Giả lập doanh thu sinh ra (demo khi chưa nối POS)"),
             field(FC, "x_ml_ape", "float", "Sai số ML (%)", depends="x_ml_forecast,x_actual_sales", compute=
                   "for record in self:\n"
                   "    a, f = record.x_actual_sales, record.x_ml_forecast\n"
                   "    record['x_ml_ape'] = round(abs(a - f) / a * 100, 2) if a and f else 0.0"),
             "",
             "    <!-- Lịch sử mỗi lần huấn luyện / dự báo / xếp ca -->",
             f'    <record id="{RUN}" model="ir.model">',
             '        <field name="name">Lần chạy dự báo ML TPC</field>',
             '        <field name="model">x_tpc_ml_run</field>',
             '    </record>',
             field(RUN, "x_company_id", "many2one", "Cửa hàng", relation="res.company", on_delete="cascade")]
    # trường tính toán phải khai báo SAU các trường nó phụ thuộc (Odoo kiểm tra depends ngay khi tạo)
    for name, ttype, label in [
        ("x_anchor", "date", "Dữ liệu thực tế đến ngày"), ("x_train_from", "date", "Huấn luyện từ ngày"),
        ("x_model_to", "date", "Mô hình huấn luyện đến ngày"),
        ("x_n_train", "integer", "Số ngày huấn luyện (offline)"), ("x_n_trees", "integer", "Số cây"),
        ("x_seconds", "float", "Thời gian suy luận + xếp ca (giây)"),
        ("x_backtest_mape", "float", "MAPE walk-forward lúc huấn luyện offline (%)"),
        ("x_live_mape", "float", "MAPE dự báo ML 28 ngày gần nhất (%)"),
        ("x_tpc_mape", "float", "MAPE dự báo TPC, cùng 28 ngày (%)"),
        ("x_naive_mape", "float", "MAPE cùng thứ tuần trước, cùng 28 ngày (%)"),
        ("x_shift_count", "integer", "Số ca mới"), ("x_open_count", "integer", "Ca chưa có người"),
        ("x_forecast_text", "text", "Dự báo 7 ngày tới"), ("x_plan_text", "text", "Xếp ca"),
        ("x_coef_text", "text", "Mức quan trọng đặc trưng (giảm phương sai)"),
    ]:
        parts.append(field(RUN, name, ttype, label))
    parts.append(field(RUN, "x_name", "char", "Lần chạy", depends="x_anchor", compute=
                       "for record in self:\n"
                       "    record['x_name'] = 'Dữ liệu đến %s' % record.x_anchor.strftime('%d/%m/%Y') if record.x_anchor else 'Lần chạy'"))
    parts += ["",
              "    <!-- Doanh thu lịch sử trước khi dùng Odoo, chỉ để huấn luyện (đặc trưng cùng kỳ năm trước) -->",
              f'    <record id="{HIST}" model="ir.model">',
              '        <field name="name">Doanh thu lịch sử huấn luyện ML</field>',
              '        <field name="model">x_tpc_ml_lich_su</field>',
              '    </record>',
              field(HIST, "x_company_id", "many2one", "Cửa hàng", relation="res.company", on_delete="cascade"),
              field(HIST, "x_date", "date", "Ngày"),
              field(HIST, "x_sales", "float", "Doanh thu thực tế (đ)"),
              field(HIST, "x_name", "char", "Tên", depends="x_date", compute=
                    "for record in self:\n"
                    "    record['x_name'] = record.x_date.strftime('%d/%m/%Y') if record.x_date else ''"),
              "</odoo>", ""]
    return "\n".join(parts)


def server_action(xmlid, name, code, model=FC, bind_list=False):
    """bind_list: hiện trong ⚙ Hành động của danh sách model (chọn một dòng rồi bấm), không cần mục menu riêng."""
    check_code(code, xmlid)
    bind = (f'        <field name="binding_model_id" ref="{model}"/>\n'
            f'        <field name="binding_view_types">list</field>\n') if bind_list else ''
    return (f'    <record id="{xmlid}" model="ir.actions.server">\n'
            f'        <field name="name">{escape(name)}</field>\n'
            f'        <field name="model_id" ref="{model}"/>\n' + bind +
            f'        <field name="state">code</field>\n'
            f'        <field name="code">{escape(code)}</field>\n'
            f'    </record>')


def cron(xmlid, name, action, utc_hour, utc_minute, comment, active=True):
    code = "env.ref('%s.%s').run()" % (NAME, action)
    check_code(code, xmlid)
    return f"""    <record id="{xmlid}" model="ir.cron">
        <field name="name">{escape(name)}</field>
        <field name="model_id" ref="{FC}"/>
        <field name="state">code</field>
        <field name="code">{escape(code)}</field>
        <field name="interval_number">1</field>
        <field name="interval_type">days</field>
        <!-- {comment} -->
        <field name="nextcall" eval="(DateTime.now().replace(hour={utc_hour}, minute={utc_minute}, second=0)).strftime('%Y-%m-%d %H:%M:%S')"/>
        <field name="active" eval="{active}"/>
    </record>"""


def build_actions():
    core = prelude()
    actions = "\n".join([
        '<?xml version="1.0" encoding="utf-8"?>', "<odoo>",
        server_action("action_tpc_ml_run", "Chạy dự báo ML và xếp ca 7 ngày tới", core + MAIN),
        server_action("action_tpc_ml_gia_lap", "Giả lập doanh thu đến hôm qua (thay POS)", prelude(with_model=False) + SIM),
        server_action("action_tpc_ml_demo", "Bổ sung doanh thu đến hôm nay và chạy lại 7 ngày qua", DEMO,
                      model=RUN, bind_list=True),
        # gắn vào Lịch sử dự báo (không gắn vào Dự báo & giờ công để không hiện trên màn hình chung của nhóm)
        server_action("action_tpc_ml_xoa_gia_lap", "Xoá doanh thu giả lập", CLEAN, model=RUN, bind_list=True),
        "</odoo>", ""])
    crons = "\n".join([
        '<?xml version="1.0" encoding="utf-8"?>', '<odoo noupdate="1">',
        cron("cron_tpc_ml_gia_lap", "TPC: giả lập doanh thu cuối ngày (23:20) – tắt khi có POS thật",
             "action_tpc_ml_gia_lap", 16, 20, "23:20 giờ Việt Nam = 16:20 UTC, sau 22:00 nên điền cả ngày hôm nay"),
        cron("cron_tpc_ml_run", "TPC: dự báo ML và xếp ca (trượt cửa sổ hằng ngày, 23:30)",
             "action_tpc_ml_run", 16, 30, "23:30 giờ Việt Nam = 16:30 UTC, sau cron %COL 23:00 của tpc_labour_online"),
        "</odoo>", ""])
    return actions, crons


VIEWS = f"""<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Dự báo theo ngày: thực tế, dự báo TPC, dự báo ML -->
    <record id="view_forecast_ml_list" model="ir.ui.view">
        <field name="name">x_tpc_forecast.ml.list</field>
        <field name="model">x_tpc_forecast</field>
        <field name="priority">90</field>
        <field name="arch" type="xml">
            <list create="0" default_order="x_date desc" decoration-danger="x_ml_ape &gt; 25">
                <field name="x_date"/>
                <field name="x_weekday" optional="show"/>
                <field name="x_actual_sales" sum="Tổng"/>
                <field name="x_ml_forecast" sum="Tổng"/>
                <field name="x_ml_ape" avg="TB"/>
                <field name="x_forecast_sales" optional="show"/>
                <field name="x_required_hours" optional="show"/>
                <field name="x_ml_auto" optional="show"/>
                <field name="x_ml_gia_lap" optional="hide"/>
                <field name="x_ml_anchor" optional="hide"/>
                <field name="x_ml_plan_anchor" optional="hide"/>
                <field name="x_company_id" optional="hide"/>
            </list>
        </field>
    </record>
    <record id="view_forecast_ml_graph" model="ir.ui.view">
        <field name="name">x_tpc_forecast.ml.graph</field>
        <field name="model">x_tpc_forecast</field>
        <field name="priority">90</field>
        <field name="arch" type="xml">
            <graph type="line" sample="0">
                <field name="x_date" interval="day"/>
                <field name="x_actual_sales" type="measure"/>
                <field name="x_ml_forecast" type="measure"/>
                <field name="x_forecast_sales" type="measure"/>
            </graph>
        </field>
    </record>
    <record id="action_forecast_ml" model="ir.actions.act_window">
        <field name="name">Dự báo ML theo ngày</field>
        <field name="res_model">x_tpc_forecast</field>
        <field name="view_mode">list,graph,form</field>
        <field name="domain">[('x_ml_forecast', '>', 0)]</field>
        <field name="view_ids" eval="[(5, 0, 0),
            (0, 0, {{'view_mode': 'list', 'view_id': ref('view_forecast_ml_list')}}),
            (0, 0, {{'view_mode': 'graph', 'view_id': ref('view_forecast_ml_graph')}})]"/>
    </record>

    <!-- Lịch sử dự báo (mỗi lần chạy suy luận + xếp ca) -->
    <record id="view_ml_run_list" model="ir.ui.view">
        <field name="name">x_tpc_ml_run.list</field>
        <field name="model">x_tpc_ml_run</field>
        <field name="arch" type="xml">
            <list create="0" default_order="id desc">
                <field name="create_date" string="Chạy lúc"/>
                <field name="x_anchor"/>
                <field name="x_n_train"/>
                <field name="x_seconds" optional="show"/>
                <field name="x_live_mape"/>
                <field name="x_tpc_mape"/>
                <field name="x_naive_mape"/>
                <field name="x_shift_count"/>
                <field name="x_open_count"/>
                <field name="x_company_id" optional="hide"/>
            </list>
        </field>
    </record>
    <record id="view_ml_run_form" model="ir.ui.view">
        <field name="name">x_tpc_ml_run.form</field>
        <field name="model">x_tpc_ml_run</field>
        <field name="arch" type="xml">
            <form create="0" edit="0">
                <sheet>
                    <div class="oe_title"><h1><field name="x_name"/></h1></div>
                    <group>
                        <group string="Mô hình (Extra Trees huấn luyện offline bằng sklearn)">
                            <field name="x_company_id"/>
                            <field name="x_train_from"/>
                            <field name="x_model_to"/>
                            <field name="x_anchor"/>
                            <field name="x_n_train"/>
                            <field name="x_n_trees"/>
                            <field name="x_seconds"/>
                        </group>
                        <group string="Sai số">
                            <field name="x_backtest_mape"/>
                            <field name="x_live_mape"/>
                            <field name="x_tpc_mape"/>
                            <field name="x_naive_mape"/>
                            <field name="x_shift_count"/>
                            <field name="x_open_count"/>
                        </group>
                    </group>
                    <notebook>
                        <page string="Dự báo 7 ngày"><field name="x_forecast_text" nolabel="1"/></page>
                        <page string="Xếp ca"><field name="x_plan_text" nolabel="1"/></page>
                        <page string="Mức quan trọng đặc trưng"><field name="x_coef_text" nolabel="1"/></page>
                    </notebook>
                </sheet>
            </form>
        </field>
    </record>
    <record id="action_ml_run" model="ir.actions.act_window">
        <field name="name">Lịch sử dự báo</field>
        <field name="res_model">x_tpc_ml_run</field>
        <field name="view_mode">list,form</field>
    </record>

    <!-- Doanh thu lịch sử: nhập bằng Nhập bản ghi (file do build_lich_su_ml.py sinh) -->
    <record id="view_ml_lich_su_list" model="ir.ui.view">
        <field name="name">x_tpc_ml_lich_su.list</field>
        <field name="model">x_tpc_ml_lich_su</field>
        <field name="arch" type="xml">
            <list editable="bottom" default_order="x_date desc">
                <field name="x_date"/>
                <field name="x_sales" sum="Tổng"/>
                <field name="x_company_id" optional="hide"/>
            </list>
        </field>
    </record>
    <record id="action_ml_lich_su" model="ir.actions.act_window">
        <field name="name">Doanh thu lịch sử (dữ liệu huấn luyện)</field>
        <field name="res_model">x_tpc_ml_lich_su</field>
        <field name="view_mode">list</field>
        <field name="help" type="html"><p>Nhập doanh thu các ngày trước khi dùng Odoo (⚙ → Nhập bản ghi).
            Mô hình dùng để tính đặc trưng "cùng kỳ năm trước"; không ảnh hưởng báo cáo %COL.</p></field>
    </record>

    <!-- Ca do ML xếp -->
    <record id="action_ml_slots" model="ir.actions.act_window">
        <field name="name">Ca do ML xếp</field>
        <field name="res_model">planning.slot</field>
        <field name="view_mode">list,form</field>
        <field name="domain">[('name', '=', 'TPC ML')]</field>
        <field name="context">{{'search_default_group_by_start_datetime': 1}}</field>
    </record>
</odoo>
"""

MENUS = """<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <menuitem id="menu_tpc_ml" name="Dự báo ML &amp; xếp ca" parent="tpc_labour_online.menu_tpc_root" sequence="25"/>
    <menuitem id="menu_tpc_ml_run" name="Chạy dự báo &amp; xếp ca 7 ngày tới" parent="menu_tpc_ml" sequence="1" action="action_tpc_ml_run"/>
    <menuitem id="menu_tpc_ml_forecast" name="Dự báo ML theo ngày" parent="menu_tpc_ml" sequence="2" action="action_forecast_ml"/>
    <menuitem id="menu_tpc_ml_slots" name="Ca do ML xếp" parent="menu_tpc_ml" sequence="3" action="action_ml_slots"/>
    <menuitem id="menu_tpc_ml_history" name="Lịch sử dự báo" parent="menu_tpc_ml" sequence="4" action="action_ml_run"/>
    <!-- dữ liệu nền: để trong Cấu hình; khởi tạo/xoá giả lập nằm trong ⚙ Hành động của danh sách, không lên menu -->
    <menuitem id="menu_tpc_ml_lich_su" name="Doanh thu lịch sử (dự báo ML)" parent="tpc_labour_online.menu_tpc_config" sequence="20" action="action_ml_lich_su"/>

    <!-- Nhập phân hệ (base_import_module) không tự xoá bản ghi đã bỏ khỏi phân hệ: xoá tường minh những gì bản trước
         tạo ra. Bản ghi không còn thì Odoo chỉ ghi cảnh báo, không lỗi. -->
    <delete model="ir.ui.menu" id="menu_tpc_ml_demo"/>
    <delete model="ir.ui.menu" id="menu_tpc_ml_xoa_gia_lap"/>
    <delete model="ir.cron" id="cron_tpc_ml_demo"/>
    <delete model="ir.actions.server" id="action_tpc_ml_demo_chay"/>
</odoo>
"""

# cùng định dạng ir.access với tpc_hr_mo_rong (đã nhập thành công trên edu-tpc)
ACCESS = """id,name,model_id/id,group_id/id,operation,domain
access_ml_run_user,Lần chạy ML: nhân viên chỉ đọc,model_x_tpc_ml_run,base.group_user,r,
access_ml_run_hr,Lần chạy ML: nhân sự toàn quyền,model_x_tpc_ml_run,hr.group_hr_user,crud,
access_ml_lich_su_user,Doanh thu lịch sử ML: nhân viên chỉ đọc,model_x_tpc_ml_lich_su,base.group_user,r,
access_ml_lich_su_hr,Doanh thu lịch sử ML: nhân sự toàn quyền,model_x_tpc_ml_lich_su,hr.group_hr_user,crud,
"""

MANIFEST = '''{
    "name": "TPC Dự báo ML và xếp ca (Odoo Online)",
    "version": "1.0",
    "summary": "Dự báo doanh thu 7 ngày (Extra Trees huấn luyện offline, suy luận hằng ngày) và tự xếp ca trong Odoo",
    "description": """
Phân hệ DỮ LIỆU (chỉ XML) của nhóm 7, nhập qua Ứng dụng → Nhập phân hệ. Cần cài trước tpc_labour_online.
- Extra Trees (60 cây) huấn luyện offline bằng sklearn (train_ml_model.py), cây nhúng vào phân hệ; Odoo chỉ suy luận:
  mỗi đêm tính đặc trưng từ doanh thu mới nhất, dự báo 7 ngày sau ngày thực tế cuối cùng (cửa sổ trượt theo ngày).
- Từ doanh thu dự báo: nhu cầu người theo giờ × quầy, dựng ca 4–8 giờ, gán nhân viên theo quầy,
  giờ tối đa tuần, ≤ 6 ngày/tuần, nghỉ ≥ 12 giờ, nghỉ phép đã duyệt (thay CP-SAT bằng thuật toán tham lam).
- An toàn dữ liệu: chỉ thêm trường mới và mô hình mới; chỉ ghi đè Doanh thu dự báo ở dòng do phân hệ tạo
  hoặc dòng còn trống; không đụng ngày đã có ca của người khác hay ca đã công bố; chỉ xoá ca nháp tên "TPC ML" của chính nó.
""",
    "author": "Nhóm 7 – HTTTQL",
    "category": "Human Resources",
    "license": "LGPL-3",
    "depends": ["tpc_labour_online", "planning", "hr_holidays"],
    "data": [
        "data/models.xml",
        "security/ir.access.csv",
        "data/server_actions.xml",
        "data/cron.xml",
        "views/views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": False,
}
'''


def main():
    actions, cron = build_actions()
    files = {"__manifest__.py": MANIFEST, "data/models.xml": build_models(), "data/server_actions.xml": actions,
             "data/cron.xml": cron, "views/views.xml": VIEWS, "views/menus.xml": MENUS,
             "security/ir.access.csv": ACCESS}
    for rel, text in files.items():
        path = os.path.join(MOD, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    zpath = os.path.join(HERE, NAME + ".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in files:
            z.write(os.path.join(MOD, rel), NAME + "/" + rel)
    print("Đã ghi", MOD, "và", zpath)


if __name__ == "__main__":
    main()
