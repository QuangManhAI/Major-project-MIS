"""Huấn luyện Extra Trees OFFLINE (sklearn) và xuất cây cho phân hệ tpc_du_bao_ml – Odoo chỉ chạy suy luận.

Đặc trưng tính bằng đúng hàm ml_row trong tpc_du_bao_ml_core.py (cùng đoạn mã chạy trong Odoo), nên mô hình
huấn luyện ở đây và đặc trưng Odoo tính ra khớp nhau từng con số.

1. Walk-forward từng tuần 01/06 – 30/08/2026 (cùng kỳ test của notebook): MAPE so với dự báo TPC, "cùng thứ tuần trước".
2. Huấn luyện mô hình cuối trên toàn bộ doanh thu thật (2025 + 2026) rồi ghi odoo/online/tpc_du_bao_ml_model.py.
   Sau đó chạy build_ml_module.py và nhập lại phân hệ. Huấn luyện lại định kỳ (vd. hằng tháng) khi có thêm dữ liệu thật.

Chạy:  py -3.9 odoo/online/train_ml_model.py   (cần pandas, openpyxl, sklearn; đọc odoo/data/Data_do_an.xlsx)
"""
import datetime
import os
import sys

import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import build_ml_module  # noqa: E402

G = {"datetime": datetime, "MODEL": None}
exec(compile(build_ml_module.prelude(with_model=False), "core", "exec"), G)
OUT = os.path.join(HERE, "tpc_du_bao_ml_model.py")
# số cây/độ sâu vừa phải để file mô hình nhỏ (nhúng vào hành động máy chủ); notebook dùng 587 cây, sâu 12
PARAMS = dict(n_estimators=60, max_depth=10, min_samples_leaf=3, max_features=0.6, random_state=42, n_jobs=-1)


def load():
    raw = pd.read_excel(os.path.join(ROOT, "odoo/data/Data_do_an.xlsx"), sheet_name="Sales data", header=None)
    out, tpc = {}, {}
    for a, b in [(0, 17), (19, 45)]:
        blk = raw.iloc[4:, a:b + 1].copy()
        blk.columns = raw.iloc[3, a:b + 1].astype(str).str.strip()
        for _, r in blk.iterrows():
            d = pd.to_datetime(r.get("Date"), errors="coerce")
            s = pd.to_numeric(r.get("Total Sales"), errors="coerce")
            if pd.notna(d) and pd.notna(s) and s > 0:
                out[d.date()] = float(s)
                f = pd.to_numeric(r.get("Forecast Sales"), errors="coerce") if "Forecast Sales" in blk.columns else None
                if f is not None and pd.notna(f) and f > 0:
                    tpc[d.date()] = float(f)
    return out, tpc


def dataset(sales, upto):
    X, y, days = [], [], []
    for d in sorted(sales):
        if d <= upto:
            row = G["ml_row"](d, sales)
            if row is not None:
                X.append(row["x"])
                y.append(sales[d] / row["base"])
                days.append(d)
    return X, y, days


def fit(sales, upto):
    X, y, days = dataset(sales, upto)
    return ExtraTreesRegressor(**PARAMS).fit(X, y), days


def predict(m, sales, d):
    row = G["ml_row"](d, sales)
    return max(m.predict([row["x"]])[0], 0.3) * row["base"]


def export(m, days, mape):
    """Mỗi cây: 3 danh sách theo thứ tự duyệt trước – f (đặc trưng, -1 = lá), v (ngưỡng hoặc giá trị lá),
    r (chỉ số con phải; con trái luôn là nút kế tiếp). Hàm et_value trong lõi duyệt đúng định dạng này."""
    trees = []
    for est in m.estimators_:
        t = est.tree_
        f, v, r, pos = [], [], [], {}

        def walk(n):
            pos[n] = len(f)
            if t.children_left[n] == -1:
                f.append(-1); v.append(round(float(t.value[n][0][0]), 5)); r.append(-1)
                return
            i = len(f)
            f.append(int(t.feature[n])); v.append(round(float(t.threshold[n]), 6)); r.append(0)
            walk(t.children_left[n])
            r[i] = len(f)
            walk(t.children_right[n])
        walk(0)
        trees.append((f, v, r))
    info = {"trained_from": days[0].isoformat(), "trained_to": days[-1].isoformat(), "n_train": len(days),
            "n_trees": len(trees), "mape_walk_forward": round(float(mape), 2),
            "importance": [round(float(x), 4) for x in m.feature_importances_]}
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# Sinh bởi train_ml_model.py – đừng sửa tay. Extra Trees (sklearn) huấn luyện offline, Odoo chỉ suy luận.\n")
        fh.write("MODEL = {'info': %r,\n 'trees': [\n" % info)
        for tr in trees:
            fh.write("  (%r, %r, %r),\n" % tr)
        fh.write(" ]}\n")
    return info


def check_same(m, sales, days):
    """Duyệt cây bằng et_value của lõi phải cho đúng số sklearn."""
    exec(compile(open(OUT, encoding="utf-8").read(), OUT, "exec"), G)
    worst = 0.0
    for d in days[-60:]:
        row = G["ml_row"](d, sales)
        worst = max(worst, abs(G["ml_predict"](G["MODEL"], row) - predict(m, sales, d)))
    return worst


def main():
    sales, tpc = load()
    mape = G["ml_mape"]
    start, end = datetime.date(2026, 6, 1), datetime.date(2026, 8, 30)
    rows, origin = [], start - datetime.timedelta(days=1)
    while origin < end:
        known = G["ml_known"](sales, origin)
        m, _ = fit(known, origin)
        for k in range(1, 8):
            d = origin + datetime.timedelta(days=k)
            if d <= end and d in sales:
                rows.append((d, sales[d], predict(m, known, d)))
        origin += datetime.timedelta(days=7)
    ml = mape([(a, f) for _, a, f in rows])
    print(f"Walk-forward 01/06–30/08/2026 ({len(rows)} ngày): Extra Trees {ml:.2f}% · "
          f"TPC {mape([(a, tpc[d]) for d, a, _ in rows if d in tpc]):.2f}% · "
          f"cùng thứ tuần trước {mape([(a, sales[d - datetime.timedelta(7)]) for d, a, _ in rows]):.2f}%")
    m, days = fit(sales, max(sales))
    info = export(m, days, ml)
    nodes = sum(len(t.tree_.feature) for t in m.estimators_)
    print(f"Mô hình cuối: {info['n_train']} ngày ({info['trained_from']} → {info['trained_to']}), {info['n_trees']} cây, "
          f"{nodes} nút, file {os.path.getsize(OUT) / 1024:.0f} KB")
    print(f"Lệch giữa et_value (Odoo) và sklearn: {check_same(m, sales, days):.6f} đ")


if __name__ == "__main__":
    main()
