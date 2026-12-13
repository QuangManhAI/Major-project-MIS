"""Vận hành hằng tuần: dự báo doanh thu (ML) + xếp ca tối ưu (CP-SAT) cho tuần kế tiếp.

Chạy vào chủ nhật (ngày lập lịch). Ví dụ: chủ nhật 30/08/2026 -> xếp ca tuần 31/08 – 06/09/2026.

    python notebooks/van_hanh_tuan.py --sunday 2026-08-30

Đầu ra (notebooks/output/):
    du_bao_ml_<tuần>.csv      doanh thu dự báo 7 ngày -> ghi vào x_tpc_forecast.x_ml_forecast
    lich_toi_uu_<tuần>.csv    ca làm tối ưu -> ghi vào Odoo Planning dưới dạng ca nháp

Logic giữ nguyên như notebooks/machine_learning.ipynb và notebooks/xep_ca_toi_uu.ipynb.
"""
import argparse
import time
from collections import defaultdict
from pathlib import Path

import holidays
import joblib
import numpy as np
import pandas as pd
from ortools.sat.python import cp_model
from sklearn.base import clone

ROOT = Path(__file__).resolve().parents[1]
XL = ROOT / "odoo/data/Data_do_an.xlsx"
OUT = ROOT / "notebooks/output"
EMPS = ROOT / "notebooks/data/nhan_vien_planning.csv"

COL_TARGET, WAGE, HORIZON, SEED = 0.1365, 40_254, 7, 42
CALIB_FROM = "2026-01-01"   # hiệu chỉnh k trên khối 2026 (có giờ công thực tế), như notebook xếp ca

# ---------------------------------------------------------------- 1. Dữ liệu
RENAME = {"Date": "date", "Dine in": "di", "Delivery": "dl", "TA - Ecom": "tae", "TA - Customer": "tac",
          "Aggregator": "agg", "Total Sales": "sales", "Forecast Sales": "tpc_forecast", "Actual WH": "actual_wh"}
CH = ["di", "dl", "tae", "tac", "agg"]


def load_sales():
    raw = pd.read_excel(XL, sheet_name="Sales data", header=None)
    blocks = []
    for a, b in [(0, 17), (19, 45)]:
        blk = raw.iloc[4:, a:b + 1].copy()
        blk.columns = raw.iloc[3, a:b + 1].astype(str).str.strip()
        blk = blk[[c for c in blk.columns if c in RENAME]].rename(columns=RENAME)
        blk["date"] = pd.to_datetime(blk["date"], errors="coerce")
        num = blk.columns.drop("date")
        blk[num] = blk[num].apply(pd.to_numeric, errors="coerce")
        blocks.append(blk.dropna(subset=["date"]).query("sales > 0"))
    df = pd.concat(blocks).sort_values("date").set_index("date").asfreq("D")
    df[CH] = df[CH].fillna(0)
    return df


# ---------------------------------------------------------------- 2. Dự báo ML
SPECIAL_DAYS = ["02-14", "03-08", "06-01", "10-20", "11-20", "12-24", "12-25", "12-31"]


def build_features(s, horizon=HORIZON):
    X = pd.DataFrame(index=s.index)
    idx = s.index
    X["dow"] = idx.day_of_week
    X["month"] = idx.month
    X["day"] = idx.day
    X["weekofyear"] = idx.isocalendar().week.astype(int).values
    X["is_weekend"] = (idx.day_of_week >= 5).astype(int)
    vn = holidays.Vietnam(years=range(idx.year.min(), idx.year.max() + 2))
    X["is_holiday"] = idx.isin(pd.to_datetime(list(vn.keys()))).astype(int)
    tet = pd.to_datetime([d for d, n in vn.items() if "Tết Nguyên Đán" in n or n == "29 Tết"])
    X["tet_window"] = [int((np.abs((tet - d).days) <= 7).any()) for d in idx]
    X["special_day"] = idx.strftime("%m-%d").isin(SPECIAL_DAYS).astype(int)
    X["is_payday"] = idx.day.isin([1, 2, 3, 4, 5, 15, 16]).astype(int)
    for lag in [7, 14, 21, 28]:
        X[f"lag_{lag}"] = s.shift(lag)
    X["lag_364"] = s.shift(364)
    base = s.shift(horizon)
    X["roll7_mean"] = base.rolling(7).mean()
    X["roll28_mean"] = base.rolling(28).mean()
    X["roll28_std"] = base.rolling(28).std()
    X["same_dow_mean_4w"] = X[["lag_7", "lag_14", "lag_21", "lag_28"]].mean(axis=1)
    return X


def forecast_week(df, sunday, week):
    """Huấn luyện lại đến chủ nhật (walk-forward), dự báo 7 ngày sau. Không dùng dữ liệu sau chủ nhật."""
    bundle = joblib.load(OUT / "model_final.joblib")
    s = df["sales"].loc[:sunday].reindex(pd.date_range(df.index.min(), week[-1]))
    X = build_features(s)[bundle["features"]]
    ok = X["roll28_mean"].notna() & s.notna()
    model = clone(bundle["model"]).fit(X[ok].loc[:sunday], s[ok].loc[:sunday])
    return pd.Series(model.predict(X.loc[week]), index=week), bundle["name"]


# ---------------------------------------------------------------- 3. Nhu cầu giờ × vai trò
HOURS = np.arange(9, 23)
ROLES = ["Phục vụ", "Thu ngân", "Bếp - Make line", "Bếp - Cut & Pack", "Giao hàng"]
MGMT_HOURS_WEEK = 3 * 48
INTENSITY = pd.DataFrame({
    "Phục vụ":          [1.8, 0.0, 0.0, 0.1, 0.0],
    "Thu ngân":         [0.4, 0.2, 0.3, 0.8, 0.3],
    "Bếp - Make line":  [0.7, 0.7, 0.7, 0.7, 0.7],
    "Bếp - Cut & Pack": [0.2, 0.6, 0.6, 0.6, 0.6],
    "Giao hàng":        [0.0, 1.8, 0.0, 0.0, 0.0],
}, index=CH).T.loc[ROLES]
STATION_CAP = pd.Series({"Phục vụ": 8, "Thu ngân": 3, "Bếp - Make line": 6,
                         "Bếp - Cut & Pack": 4, "Giao hàng": 6})[ROLES]


def bump(mu, sd):
    return np.exp(-0.5 * ((HOURS + 0.5 - mu) / sd) ** 2)


def profiles(weekend):
    open_ = ((HOURS >= 10) & (HOURS < 22)).astype(float)
    base = 0.15 * open_
    if weekend:
        di = base + 0.9 * bump(12.5, 1.1) + 1.2 * bump(18.8, 1.3) + 0.25 * bump(15.5, 1.5)
        dl = base + 0.8 * bump(12.0, 1.0) + 1.2 * bump(19.0, 1.3)
    else:
        di = base + 0.7 * bump(12.0, 0.8) + 1.2 * bump(19.0, 1.1)
        dl = base + 1.0 * bump(11.8, 0.8) + 1.1 * bump(19.2, 1.2)
    p = {"di": di, "dl": dl, "agg": dl, "tae": dl, "tac": 0.5 * di + 0.5 * dl}
    return {k: v * open_ / (v * open_).sum() for k, v in p.items()}


def min_crew():
    m = pd.DataFrame(0, index=ROLES, columns=HOURS)
    m.loc[:, (HOURS >= 10) & (HOURS < 22)] = 1
    m.loc["Giao hàng", HOURS >= 21] = 0
    m.loc[["Phục vụ", "Bếp - Make line"], 9] = 1
    m.loc[["Phục vụ", "Bếp - Make line", "Thu ngân"], 22] = 1
    return m


MIN_CREW = min_crew()


def workload(channel_sales, dates):
    out = np.zeros((len(dates), len(ROLES), len(HOURS)))
    I = INTENSITY[CH].values
    for i, d in enumerate(dates):
        p = profiles(d.day_of_week >= 5)
        out[i] = I @ np.array([channel_sales.loc[d, c] / 1e6 * p[c] for c in CH])
    return out


def to_need(work, scale):
    return np.minimum(np.maximum(scale * work, MIN_CREW.values), STATION_CAP.values[:, None])


def calibrate(work, total_sales, n_days):
    budget = total_sales * COL_TARGET / WAGE - MGMT_HOURS_WEEK / 7 * n_days
    lo, hi = 0.0, 10.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if to_need(work, mid).sum() < budget else (lo, mid)
    return mid


def channel_split(sales, total, dates):
    rows = {}
    for d in dates:
        prev = sales.index.intersection([d - pd.Timedelta(weeks=k) for k in range(1, 5)])
        share = sales.loc[prev, CH].div(sales.loc[prev, "sales"], axis=0).mean()
        rows[d] = share / share.sum() * total.loc[d]
    return pd.DataFrame(rows).T


# ---------------------------------------------------------------- 4. CP-SAT
SHIFT_LEN = [4, 5, 6, 7, 8]
OPEN_FROM, CLOSE_AT = int(HOURS[0]), int(HOURS[-1]) + 1
OPTIONS = [(s, L) for L in SHIFT_LEN for s in range(OPEN_FROM, CLOSE_AT - L + 1)]
LAMBDA_UNDER, EPS_OVER, MAX_DAYS, FT_MIN_HOURS, MIN_REST = 3, 1, 6, 40, 12


def solve_schedule(need, emps, week, time_limit=60):
    D, R, H = need.shape
    target = np.rint(need).astype(int)
    m = cp_model.CpModel()
    x, cover, by_ed = {}, defaultdict(list), defaultdict(list)
    for e in emps.itertuples():
        for d in range(D):
            for role in e.roles:
                r = ROLES.index(role)
                for s, L in OPTIONS:
                    v = m.NewBoolVar(f"x_{e.employee_id}_{d}_{r}_{s}_{L}")
                    x[e.employee_id, d, r, s, L] = v
                    by_ed[e.employee_id, d].append((v, s, L))
                    for h in range(s, s + L):
                        cover[d, r, h - OPEN_FROM].append(v)
    for vs in by_ed.values():
        m.AddAtMostOne(v for v, _, _ in vs)                                       # (1)
    for e in emps.itertuples():
        days = [by_ed[e.employee_id, d] for d in range(D)]
        hours = sum(L * v for day in days for v, _, L in day)
        m.Add(hours <= int(e.gio_toi_da_tuan))                                    # (3)
        if e.gio_toi_da_tuan >= 48:
            m.Add(hours >= FT_MIN_HOURS)                                          # (4)
        m.Add(sum(v for day in days for v, _, _ in day) <= MAX_DAYS)              # (5)
        for d in range(D - 1):                                                    # (6)
            for E in range(OPEN_FROM + MIN_REST, CLOSE_AT + 1):
                late = [v for v, s, L in days[d] if s + L >= E]
                early = [v for v, s, L in days[d + 1] if s < E - MIN_REST]
                if late and early:
                    m.Add(sum(late) + sum(early) <= 1)
    under, over = {}, {}
    for d in range(D):
        for r in range(R):
            for h in range(H):
                staff = sum(cover[d, r, h]) if cover[d, r, h] else 0
                m.Add(staff >= int(MIN_CREW.values[r, h]))                        # (7)
                m.Add(staff <= int(STATION_CAP.values[r]))
                u = m.NewIntVar(0, int(target[d, r, h]), f"u_{d}_{r}_{h}")
                o = m.NewIntVar(0, int(STATION_CAP.values[r]), f"o_{d}_{r}_{h}")
                m.Add(staff + u >= int(target[d, r, h]))
                m.Add(staff - o <= int(target[d, r, h]))
                under[d, r, h], over[d, r, h] = u, o
    m.Minimize(10 * sum(L * v for (_, _, _, _, L), v in x.items())
               + 10 * LAMBDA_UNDER * sum(under.values()) + EPS_OVER * sum(over.values()))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = 8
    solver.parameters.random_seed = SEED
    t0 = time.time()
    status = solver.Solve(m)
    gap = 100 * (1 - solver.BestObjectiveBound() / solver.ObjectiveValue())
    print(f"CP-SAT: {solver.StatusName(status)} | gap {gap:.2f}% | {time.time() - t0:.1f}s | {len(x):,} biến")
    rows = [{"employee_id": e, "ngay": week[d], "vai_tro": ROLES[r], "bat_dau": s, "ket_thuc": s + L, "so_gio": L}
            for (e, d, r, s, L), v in x.items() if solver.Value(v)]
    sched = pd.DataFrame(rows).merge(emps[["employee_id", "ten", "loai"]], on="employee_id")
    return sched.sort_values(["ngay", "vai_tro", "bat_dau", "ten"]).reset_index(drop=True)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sunday", default="2026-08-30", help="ngày lập lịch (chủ nhật)")
    sunday = pd.Timestamp(ap.parse_args().sunday)
    assert sunday.day_of_week == 6, "Ngày lập lịch phải là chủ nhật"
    week = pd.date_range(sunday + pd.Timedelta(days=1), periods=7)
    tag = f"{week[0]:%d_%m}_{week[-1]:%d_%m_%Y}"

    df = load_sales()
    hist = df.loc[:sunday].dropna(subset=["sales"])

    fc, name = forecast_week(df, sunday, week)
    out_fc = pd.DataFrame({"date": week.date, "ml_forecast": fc.round(0).values,
                           "tpc_forecast": df["tpc_forecast"].reindex(week).values,
                           "actual_sales": df["sales"].reindex(week).values})
    out_fc["ml_required_hours"] = (out_fc.ml_forecast * COL_TARGET / WAGE).round(2)
    out_fc.to_csv(OUT / f"du_bao_ml_{tag}.csv", index=False)
    print(f"Mô hình {name}, huấn luyện đến {sunday:%d/%m/%Y}")
    print(out_fc.to_string(index=False))

    cal = hist.loc[CALIB_FROM:]
    scale = calibrate(workload(cal[CH], cal.index), cal.sales.sum(), len(cal))
    need = to_need(workload(channel_split(hist, fc, week), week), scale)
    print(f"Hệ số hiệu chỉnh k = {scale:.4f}; tổng nhu cầu {need.sum():,.0f} người·giờ")

    emps = pd.read_csv(EMPS)
    emps["roles"] = emps.vai_tro.str.split("|")
    sched = solve_schedule(need, emps, week)
    sched.to_csv(OUT / f"lich_toi_uu_{tag}.csv", index=False)

    tot = sched.so_gio.sum() + MGMT_HOURS_WEEK
    print(f"{len(sched)} ca, {sched.so_gio.sum()} giờ theo vai trò, {tot} giờ cả quản lý, "
          f"%COL kế hoạch {tot * WAGE / fc.sum() * 100:.2f}% | {sched.employee_id.nunique()}/{len(emps)} nhân viên")


if __name__ == "__main__":
    main()
