"""Kiểm thử thuật toán của tpc_labour_planning bằng Python thuần (không cần Odoo).

Chạy:  py -m unittest discover -s odoo/tests_offline -v
Số liệu kiểm tra lấy từ báo cáo (Mục 5.6, Bảng 5.1) – file Excel của doanh nghiệp.
"""
import importlib.util
import os
import unittest
from datetime import date

HERE = os.path.dirname(__file__)
PATH = os.path.join(HERE, "..", "addons", "tpc_labour_planning", "models", "planning_algo.py")
spec = importlib.util.spec_from_file_location("planning_algo", PATH)
algo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(algo)

COL, WAGE, PROD = 0.1365, 40254, 330000


def emp(i, stations, max_h=30, **kw):
    d = {"id": i, "stations": set(stations), "max_week_hours": max_h, "week_hours": {},
         "busy": {}, "leave_dates": set(), "availability": None}
    d.update(kw)
    return d


class TestRequiredHours(unittest.TestCase):
    def test_vi_du_ngay_24_08_2026(self):
        # Mục 5.6.1: 27.465.622 đ × 13,65% ÷ 40.254 đ/giờ = 93,14 giờ
        self.assertEqual(algo.required_hours(27465622, COL, WAGE), 93.14)

    def test_tong_thang_8_khop_forecast_wh(self):
        # Tổng doanh thu dự báo × 13,65% ÷ 40.254 phải ra 4.863,44 giờ (Bảng 5.1)
        forecast_total = 4863.44 * WAGE / COL
        self.assertAlmostEqual(algo.required_hours(forecast_total, COL, WAGE), 4863.44, places=2)

    def test_khong_thap_hon_gio_toi_thieu(self):
        self.assertEqual(algo.required_hours(5_000_000, COL, WAGE, min_hours=60), 60)

    def test_cach_tinh_theo_nang_suat(self):
        self.assertEqual(algo.required_hours(33_000_000, COL, WAGE, method="productivity",
                                             productivity_target=PROD), 100.0)

    def test_doanh_thu_0(self):
        self.assertEqual(algo.required_hours(0, COL, WAGE), 0.0)

    def test_luong_0_bao_loi(self):
        with self.assertRaises(ValueError):
            algo.required_hours(1_000_000, COL, 0)


class TestAllocate(unittest.TestCase):
    T = [{"id": 1, "hours": 8, "weight": 1, "min_staff": 1},
         {"id": 2, "hours": 4, "weight": 2, "min_staff": 1},
         {"id": 3, "hours": 8, "weight": 1, "min_staff": 2}]

    def test_chia_theo_ty_trong(self):
        # 96 giờ: khung 1 = 96×1/4/8 = 3; khung 2 = 96×2/4/4 = 12; khung 3 = 3
        self.assertEqual(algo.allocate_slots(96, self.T), [(1, 3), (2, 12), (3, 3)])

    def test_ngay_vang_van_giu_toi_thieu(self):
        self.assertEqual(algo.allocate_slots(4, self.T), [(1, 1), (2, 1), (3, 2)])

    def test_gio_toi_thieu(self):
        self.assertEqual(algo.min_hours_from_templates(self.T), 8 + 4 + 16)


class TestAssign(unittest.TestCase):
    D = date(2026, 8, 3)

    def slot(self, key, station="PV", f=10, t=14, d=None):
        return {"key": key, "date": d or self.D, "station": station, "hour_from": f, "hour_to": t}

    def test_chi_gan_nguoi_dat_quay(self):
        r = algo.assign([self.slot("a", "BEP")], [emp(1, ["PV"]), emp(2, ["BEP"])])
        self.assertEqual(r["a"], 2)

    def test_khong_ai_dat_quay_thi_de_trong(self):
        r = algo.assign([self.slot("a", "GIAO")], [emp(1, ["PV"])])
        self.assertIsNone(r["a"])

    def test_bo_qua_nguoi_co_don_nghi(self):
        r = algo.assign([self.slot("a")], [emp(1, ["PV"], leave_dates={self.D}), emp(2, ["PV"])])
        self.assertEqual(r["a"], 2)

    def test_khong_trung_ca(self):
        r = algo.assign([self.slot("a", f=10, t=14), self.slot("b", f=12, t=16)], [emp(1, ["PV"])])
        self.assertEqual(r, {"a": 1, "b": None})

    def test_khong_vuot_gio_toi_da_tuan(self):
        e = emp(1, ["PV"], max_h=30)
        e["week_hours"][algo.week_key(self.D)] = 28
        r = algo.assign([self.slot("a")], [e])
        self.assertIsNone(r["a"])

    def test_uu_tien_nguoi_it_gio(self):
        a, b = emp(1, ["PV"]), emp(2, ["PV"])
        a["week_hours"][algo.week_key(self.D)] = 10
        r = algo.assign([self.slot("x")], [a, b])
        self.assertEqual(r["x"], 2)

    def test_chia_deu_khi_bang_gio(self):
        r = algo.assign([self.slot("x", f=8, t=12), self.slot("y", f=14, t=18)],
                        [emp(1, ["PV"]), emp(2, ["PV"])])
        self.assertEqual(sorted(r.values()), [1, 2])

    def test_lich_ranh(self):
        e = emp(1, ["PV"], availability={self.D: [(16, 22)]})
        r = algo.assign([self.slot("a", f=10, t=14), self.slot("b", f=17, t=21)], [e])
        self.assertEqual(r, {"a": None, "b": 1})


class TestMetrics(unittest.TestCase):
    def test_col_thang_8(self):
        # Bảng 5.1: 5.881,95 giờ, doanh thu 1.530.167.916 đ -> %COL 15,47%
        cost, col, prod = algo.labour_metrics(1530167916, 5881.95, WAGE)
        self.assertAlmostEqual(col * 100, 15.47, places=2)
        self.assertEqual(round(prod), 260146)

    def test_du_bao_cung_thu(self):
        h = {date(2026, 7, 27): 30e6, date(2026, 7, 20): 34e6, date(2026, 7, 13): 0}
        self.assertEqual(algo.suggest_forecast(h, date(2026, 8, 3)), 32_000_000)
        self.assertIsNone(algo.suggest_forecast({}, date(2026, 8, 3)))


if __name__ == "__main__":
    unittest.main()
