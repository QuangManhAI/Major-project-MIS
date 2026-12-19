# Lõi suy luận dự báo (Extra Trees huấn luyện offline) và xếp ca (tham lam) bằng Python thuần cho phân hệ tpc_du_bao_ml.
# File này KHÔNG import gì: build_ml_module.py chép nguyên văn vào hành động máy chủ của Odoo
# (safe_eval chỉ có sẵn biến datetime), còn backtest_ml.py exec cùng đoạn mã này để kiểm tra offline.
# Trong hàm chỉ dùng vòng for tường minh: comprehension/generator/lambda bên trong def tạo closure,
# safe_eval có thể chặn; build_ml_module.py kiểm tra không còn closure nào.
# Bảng WORK_*, MIN_CREW, STATION_CAP, ROLES, OPEN_FROM do build_ml_module.py sinh và chèn vào trước.

# ------------------------------------------------------------------ 1. Lịch
# Ngày nghỉ lễ Việt Nam (gồm ngày nghỉ bù); Tết Nguyên Đán dùng thêm cửa sổ ±7 ngày
HOLIDAYS = set(['2025-01-01', '2025-01-28', '2025-01-29', '2025-01-30', '2025-01-31', '2025-04-07', '2025-04-30',
                '2025-05-01', '2025-09-01', '2025-09-02',
                '2026-01-01', '2026-02-16', '2026-02-17', '2026-02-18', '2026-02-19', '2026-02-20', '2026-04-27',
                '2026-04-30', '2026-05-01', '2026-09-01', '2026-09-02',
                '2027-01-01', '2027-02-05', '2027-02-06', '2027-02-07', '2027-02-08', '2027-02-09', '2027-04-16',
                '2027-04-30', '2027-05-01', '2027-09-02', '2027-09-03'])
TET = [datetime.date(2025, 1, 29), datetime.date(2026, 2, 17), datetime.date(2027, 2, 6)]
SPECIAL = ['02-14', '03-08', '06-01', '10-20', '11-20', '12-24', '12-25', '12-31']
PAYDAY = [1, 2, 3, 4, 5, 15, 16]
FEATURES = ['Thứ trong tuần', 'Ngày trong tháng', 'Lễ', 'Cửa sổ Tết', 'Ngày đặc biệt', 'Ngày lương',
            'Trễ 7 ngày', 'Trễ 14 ngày', 'Trễ 21 ngày', 'Trễ 28 ngày', 'TB cùng thứ 4 tuần', 'TB 7 ngày',
            'Độ lệch 28 ngày', 'Cùng kỳ năm trước']
HORIZON = 7
ONE_DAY = datetime.timedelta(days=1)


# ------------------------------------------------------------------ 2. Đặc trưng
# sales: {date: doanh thu (đ)} chỉ gồm các ngày đã biết. Mọi đặc trưng lùi ít nhất 7 ngày nên dự báo
# thẳng được 7 ngày tới. Mục tiêu là tỷ lệ doanh thu / TB 28 ngày trước đó: cây quyết định không ngoại suy
# được mặt bằng doanh thu mới, tỷ lệ thì có (vai trò giống phép log của notebook).
def ml_row(day, sales):
    w7, w28, lags = [], [], []
    for k in range(7, 35):
        v = sales.get(day - k * ONE_DAY)
        if k in (7, 14, 21, 28):
            lags.append(v)
        if v is not None:
            w28.append(v)
            if k < 14:
                w7.append(v)
    if len(w7) < 5 or len(w28) < 20:
        return None
    m28 = sum(w28) / len(w28)
    if m28 <= 0:
        return None
    ss = 0.0
    for v in w28:
        ss += (v - m28) ** 2
    known = []
    for v in lags:
        if v is not None:
            known.append(v)
    same = sum(known) / len(known) if known else m28
    tet = 0.0
    for t in TET:
        if abs((t - day).days) <= 7:
            tet = 1.0
    x = [float(day.weekday()), float(day.day), 1.0 if day.strftime('%Y-%m-%d') in HOLIDAYS else 0.0, tet,
         1.0 if day.strftime('%m-%d') in SPECIAL else 0.0, 1.0 if day.day in PAYDAY else 0.0]
    for v in lags:
        x.append((v if v is not None else same) / m28)
    x += [same / m28, sum(w7) / len(w7) / m28, (ss / (len(w28) - 1)) ** 0.5 / m28]
    # 364 ngày = 52 tuần, cùng thứ; chưa đủ một năm dữ liệu thì thay bằng TB cùng thứ 4 tuần
    ly = sales.get(day - 364 * ONE_DAY)
    x.append((ly if ly else same) / m28)
    return {'x': x, 'base': m28}


# ------------------------------------------------------------------ 3. Suy luận Extra Trees (cây huấn luyện offline)
# Cây do train_ml_model.py huấn luyện bằng sklearn rồi xuất ra MODEL (tpc_du_bao_ml_model.py, build nhúng vào trước).
# Mỗi cây (f, v, r) theo thứ tự duyệt trước: f[i] = đặc trưng (-1 là lá), v[i] = ngưỡng hoặc giá trị lá,
# r[i] = chỉ số con phải; con trái là nút i + 1. Đi theo x[f] <= v như sklearn. Vòng lặp không gọi hàm nên nhanh
# cả khi safe_eval của Odoo 20 bọc mọi lời gọi hàm.
def et_rand(st):
    """Số giả ngẫu nhiên trong [0, 1): LCG 64 bit (hằng số MMIX của Knuth); safe_eval không có module random."""
    st[0] = (st[0] * 6364136223846793005 + 1442695040888963407) % 18446744073709551616
    return (st[0] // 2048) / 9007199254740992.0


def et_value(tree, x):
    f, v, r = tree
    i = 0
    while f[i] >= 0:
        i = i + 1 if x[f[i]] <= v[i] else r[i]
    return v[i]


def ml_predict(model, row):
    s = 0.0
    for tree in model['trees']:
        s += et_value(tree, row['x'])
    return max(s / len(model['trees']), 0.3) * row['base']


def ml_mape(pairs):
    s, n = 0.0, 0
    for p in pairs:
        if p[0]:
            s += abs(p[0] - p[1]) / p[0]
            n += 1
    return s / n * 100 if n else 0.0


def ml_known(sales, upto):
    known = {}
    for d in sales:
        if d <= upto:
            known[d] = sales[d]
    return known


def ml_forecast(model, sales, upto, horizon=HORIZON):
    """Dự báo upto+1 … upto+horizon chỉ bằng dữ liệu đến hết ngày upto."""
    known = ml_known(sales, upto)
    out = {}
    for k in range(1, horizon + 1):
        d = upto + k * ONE_DAY
        row = ml_row(d, known)
        if row is not None:
            out[d] = ml_predict(model, row)
    return out


# ------------------------------------------------------------------ 3b. Giả lập doanh thu (demo khi chưa nối POS)
# Doanh thu ngày d = doanh thu cùng thứ năm trước (364 ngày) × tỷ lệ tăng trưởng 56 ngày gần nhất × nhiễu ±7%.
# Nhiễu lấy từ et_rand với seed theo ngày: chạy lại cho đúng số cũ. Năm sau giả lập tiếp từ chính số giả lập.
def sim_ratio(sales, upto):
    a = b = 0.0
    for k in range(56):
        d = upto - k * ONE_DAY
        ly = sales.get(d - 364 * ONE_DAY)
        if sales.get(d) and ly:
            a += sales[d]
            b += ly
    return a / b if b else 1.0


def sim_special(day):
    return day.strftime('%m-%d') in SPECIAL or day.strftime('%Y-%m-%d') in HOLIDAYS


def sim_sales(day, sales, ratio):
    # lùi 364 ngày giữ đúng thứ nhưng làm trượt ngày lễ: ngày lễ/đặc biệt lấy đúng ngày dương lịch năm trước,
    # ngày thường mà 364 ngày trước rơi vào lễ thì lùi thêm một tuần
    prev = day - 364 * ONE_DAY
    if sim_special(day):
        prev = day - (366 if day.month > 2 and day.year % 4 == 0 else 365) * ONE_DAY
    elif sim_special(prev):
        prev = prev - 7 * ONE_DAY
    base = sales.get(prev)
    if not base:
        vals = []
        for k in (7, 14, 21, 28):
            v = sales.get(day - k * ONE_DAY)
            if v:
                vals.append(v)
        base = sum(vals) / len(vals) if vals else 0.0
        ratio = 1.0
    st = [day.toordinal() * 2654435761]
    z = 0.0
    for i in range(12):
        z += et_rand(st)
    return round(base * ratio * (1 + 0.07 * (z - 6)))


# ------------------------------------------------------------------ 4. Nhu cầu người theo giờ × quầy
# Cột h của WORK_*/MIN_CREW là khung OPEN_FROM+h giờ. Hệ số k chọn bằng chia đôi sao cho tổng người·giờ
# bằng ngân sách %COL của ngày (doanh thu × %COL / lương giờ − giờ quản lý), như notebook xếp ca.
def ml_need(work, m, k):
    out = []
    for r in range(len(ROLES)):
        row = []
        for h in range(len(work[r])):
            row.append(min(max(k * work[r][h] * m, MIN_CREW[r][h]), STATION_CAP[r]))
        out.append(row)
    return out


def ml_total(need):
    s = 0.0
    for row in need:
        s += sum(row)
    return s


def need_for_day(day, sales_vnd, col, wage, mgmt_hours_day):
    work = WORK_WE if day.weekday() >= 5 else WORK_WD
    m = sales_vnd / 1e6
    budget = sales_vnd * col / wage - mgmt_hours_day
    lo, hi = 0.0, 10.0
    for i in range(30):
        mid = (lo + hi) / 2
        if ml_total(ml_need(work, m, mid)) < budget:
            lo = mid
        else:
            hi = mid
    out = []
    for row in ml_need(work, m, (lo + hi) / 2):
        ints = []
        for v in row:
            ints.append(int(v + 0.5))
        out.append(ints)
    return out


# ------------------------------------------------------------------ 5. Dựng ca 4–8 giờ phủ nhu cầu từng giờ
# WASTE 1,5 chọn bằng thử tuần 31/08–06/09/2026: 0,4 → %COL 14,56%, thiếu 165 người·giờ; 1,5 → 14,50%, thiếu 88
SHIFT_MIN, SHIFT_MAX, WASTE = 4, 8, 1.5


def build_shifts(need):
    """Quét từ giờ mở cửa: giờ nào còn thiếu người thì mở một ca bắt đầu từ đó, chọn độ dài 4–8 giờ
    phủ được nhiều giờ thiếu nhất (mỗi giờ thừa trừ WASTE). Trả [(giờ bắt đầu tính từ OPEN_FROM, số giờ)]."""
    H = len(need)
    cov = [0] * H
    shifts = []
    for h in range(H):
        while cov[h] < need[h]:
            best = None
            for L in range(SHIFT_MIN, SHIFT_MAX + 1):
                s = max(0, min(h, H - L))
                score = 0.0
                for t in range(s, s + L):
                    score += 1.0 if cov[t] < need[t] else -WASTE
                if best is None or score > best[0] or (score == best[0] and L > best[2]):
                    best = (score, s, L)
            for t in range(best[1], best[1] + best[2]):
                cov[t] += 1
            shifts.append((best[1], best[2]))
    return shifts


# ------------------------------------------------------------------ 6. Gán nhân viên (tham lam)
# emps: [{'id', 'roles': [tên quầy], 'max_h': giờ tối đa/tuần, 'off': {ordinal ngày nghỉ phép}}]
# busy: {emp_id: [(ordinal ngày, giờ bắt đầu, giờ kết thúc, week_key)]}, gồm cả ca đã có sẵn trong Planning;
# week_key tính sẵn một lần để vòng lặp trong ml_pick không gọi hàm (safe_eval của Odoo 20 bọc mọi lời gọi).
# Ràng buộc như mô hình CP-SAT: 1 ca/ngày, ≤ giờ tối đa tuần, ≤ 6 ngày/tuần, nghỉ ≥ 12 giờ giữa hai ca.
MAX_DAYS, MIN_REST, FT_MIN = 6, 12, 40


def week_key(od):
    iso = datetime.date.fromordinal(od).isocalendar()
    return iso[0] * 100 + iso[1]


def ml_pick(emps, busy, role, od, start, end, L):
    wk = week_key(od)
    best = None
    for e in emps:
        if role not in e['roles'] or od in e.get('off', ()):
            continue
        hours, ndays, ok = 0, 0, True
        for b in busy.get(e['id'], []):
            if b[0] == od:
                ok = False
            if b[0] == od - 1 and b[0] * 24 + b[2] + MIN_REST > od * 24 + start:
                ok = False
            if b[0] == od + 1 and od * 24 + end + MIN_REST > b[0] * 24 + b[1]:
                ok = False
            if b[3] == wk:
                hours += b[2] - b[1]
                ndays += 1
        if not ok or hours + L > e['max_h'] or ndays >= MAX_DAYS:
            continue
        # ưu tiên người toàn thời gian chưa đủ 40 giờ, rồi người ít giờ trong tuần, rồi người ít quầy
        key = (0 if e['max_h'] >= 48 and hours < FT_MIN else 1, hours, len(e['roles']), e['id'])
        if best is None or key < best[0]:
            best = (key, e['id'])
    return best[1] if best else False


def assign_day(day, need, emps, busy):
    """need: nhu cầu nguyên theo ROLES × giờ. Trả [(emp_id hoặc False, quầy, giờ bắt đầu, số giờ)];
    ca dài xếp trước để người toàn thời gian nhận ca dài."""
    od = day.toordinal()
    todo = []
    for r in range(len(ROLES)):
        for sh in build_shifts(need[r]):
            todo.append((-sh[1], OPEN_FROM + sh[0], ROLES[r]))
    todo.sort()
    out = []
    for t in todo:
        L, start, role = -t[0], t[1], t[2]
        emp = ml_pick(emps, busy, role, od, start, start + L, L)
        if emp:
            busy.setdefault(emp, []).append((od, start, start + L, week_key(od)))
        out.append((emp, role, start, L))
    return out
