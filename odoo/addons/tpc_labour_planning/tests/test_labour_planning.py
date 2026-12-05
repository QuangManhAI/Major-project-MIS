"""Kiểm thử trong Odoo:  odoo-bin -d test_tpc -i tpc_labour_planning --test-tags /tpc_labour_planning --stop-after-init"""
from datetime import date, datetime

from odoo.exceptions import UserError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestLabourPlanning(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env["res.company"].create({
            "name": "TPC Test LVS", "tpc_col_target": 0.1365, "tpc_avg_wage_hour": 40254,
            "tpc_alert_threshold": 0.1365})
        cls.env.user.company_ids |= cls.company
        cls.env = cls.env(context=dict(cls.env.context, allowed_company_ids=[cls.company.id]))
        cls.station_type = cls.env.ref("tpc_labour_planning.skill_type_station")
        cls.passed = cls.env.ref("tpc_labour_planning.skill_level_passed")
        cls.learning = cls.env.ref("tpc_labour_planning.skill_level_learning")
        cls.service = cls.env.ref("tpc_labour_planning.station_service")
        cls.kitchen = cls.env.ref("tpc_labour_planning.station_makeline")
        cls.tmpl = cls.env["tpc.shift.template"].create({
            "name": "Phục vụ trưa", "company_id": cls.company.id, "station_id": cls.service.id,
            "hour_from": 10, "hour_to": 14, "weight": 1, "min_staff": 1, "is_peak": True})
        cls.ok = cls._employee("NV đạt Phục vụ", cls.service, cls.passed)
        cls.ok2 = cls._employee("NV đạt Phục vụ 2", cls.service, cls.passed)
        cls.learner = cls._employee("NV đang học", cls.service, cls.learning)

    @classmethod
    def _employee(cls, name, skill, level):
        emp = cls.env["hr.employee"].create({"name": name, "company_id": cls.company.id,
                                             "tpc_max_hours_week": 30})
        cls.env["hr.employee.skill"].create({"employee_id": emp.id, "skill_id": skill.id,
                                             "skill_level_id": level.id, "skill_type_id": cls.station_type.id})
        return emp

    def _forecast(self, day, sales, **kw):
        return self.env["tpc.sales.forecast"].create(dict(
            {"company_id": self.company.id, "date": day, "forecast_sales": sales}, **kw))

    def test_station_chi_tinh_cap_dat(self):
        self.assertIn(self.service, self.ok.tpc_station_ids)
        self.assertFalse(self.learner.tpc_station_ids)

    def test_gio_de_xuat_ngay_24_08(self):
        # Ví dụ trong báo cáo: 27.465.622 × 13,65% ÷ 40.254 = 93,14 giờ (cao hơn giờ tối thiểu 4 giờ)
        fc = self._forecast(date(2026, 8, 24), 27465622)
        self.assertAlmostEqual(fc.required_hours, 93.14, places=2)

    def test_gio_toi_thieu_khi_doanh_thu_thap(self):
        fc = self._forecast(date(2026, 8, 25), 100000)
        self.assertEqual(fc.required_hours, 4.0)  # 1 người × 4 giờ của khung mẫu

    def test_col_va_vuot_nguong(self):
        fc = self._forecast(date(2026, 8, 26), 30e6, actual_sales=27465622, actual_wh_input=136.0)
        self.assertAlmostEqual(fc.col_actual, 136 * 40254 / 27465622, places=6)
        self.assertTrue(fc.over_threshold)

    def test_trung_ngay_bi_chan(self):
        self._forecast(date(2026, 8, 27), 1e6)
        with self.assertRaises(Exception):
            with self.env.cr.savepoint():
                self._forecast(date(2026, 8, 27), 2e6)

    def test_de_xuat_ca_chi_gan_nguoi_dat_quay(self):
        fc = self._forecast(date(2026, 8, 3), 1e6)  # chỉ cần 1 người tối thiểu
        wiz = self.env["tpc.shift.generate"].create({"forecast_ids": [(6, 0, fc.ids)]})
        wiz.action_generate()
        shifts = fc.shift_ids
        self.assertTrue(shifts)
        self.assertNotIn(self.learner, shifts.employee_id)
        self.assertTrue(shifts.employee_id <= (self.ok | self.ok2))

    def test_khong_gan_tay_nguoi_chua_dat(self):
        with self.assertRaises(ValidationError):
            self.env["tpc.shift"].create({"company_id": self.company.id, "date": date(2026, 8, 4),
                                          "station_id": self.service.id, "hour_from": 10, "hour_to": 14,
                                          "employee_id": self.learner.id})

    def test_khong_trung_ca(self):
        vals = {"company_id": self.company.id, "date": date(2026, 8, 5), "station_id": self.service.id,
                "employee_id": self.ok.id}
        self.env["tpc.shift"].create(dict(vals, hour_from=10, hour_to=14))
        with self.assertRaises(ValidationError):
            self.env["tpc.shift"].create(dict(vals, hour_from=12, hour_to=16))

    def test_chan_cong_bo_khi_con_ca_trong(self):
        empty = self.env["tpc.shift"].create({"company_id": self.company.id, "date": date(2026, 8, 6),
                                              "station_id": self.kitchen.id, "hour_from": 10, "hour_to": 14})
        self.assertTrue(empty.is_unfilled)
        with self.assertRaises(UserError):
            empty.action_publish()
        empty.action_cancel()
        self.assertEqual(empty.state, "cancelled")

    def test_cong_bo(self):
        s = self.env["tpc.shift"].create({"company_id": self.company.id, "date": date(2026, 8, 7),
                                          "station_id": self.service.id, "hour_from": 10, "hour_to": 14,
                                          "employee_id": self.ok.id})
        s.action_publish()
        self.assertEqual(s.state, "published")

    def test_canh_bao_chi_gui_mot_lan(self):
        self.company.tpc_store_manager_id = self.env.user
        fc = self._forecast(date(2026, 8, 10), 30e6, actual_sales=20e6, actual_wh_input=120)
        fc.action_send_col_alert()
        self.assertTrue(fc.alert_sent)
        self.assertTrue(fc.activity_ids)
        with self.assertRaises(UserError):
            fc.action_send_col_alert()

    def test_du_bao_uoc_tinh(self):
        for d in (date(2026, 7, 27), date(2026, 7, 20)):
            self._forecast(d, 0, actual_sales=30e6 if d.day == 27 else 34e6)
        done = self.env["tpc.sales.forecast"].suggest_missing_forecasts(
            self.company, date(2026, 8, 3), date(2026, 8, 3))
        self.assertEqual(done.forecast_sales, 32e6)
        self.assertTrue(done.is_estimated)

    def test_bao_cao_sql(self):
        self._forecast(date(2026, 8, 11), 30e6, actual_sales=30e6, actual_wh_input=110)
        self.env.flush_all()
        rows = self.env["tpc.labour.report"].search([("company_id", "=", self.company.id),
                                                     ("date", "=", date(2026, 8, 11))])
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows.excess_hours, 110 - rows.required_hours, places=2)

    def test_gio_cham_cong(self):
        fc = self._forecast(date(2026, 8, 12), 30e6)
        # 09:00–13:00 giờ Việt Nam = 02:00–06:00 UTC
        self.env["hr.attendance"].create({"employee_id": self.ok.id,
                                          "check_in": datetime(2026, 8, 12, 2, 0),
                                          "check_out": datetime(2026, 8, 12, 6, 0)})
        fc.with_user(self.env.user).with_context(tz="Asia/Ho_Chi_Minh").action_refresh_attendance()
        self.assertAlmostEqual(fc.attendance_hours, 4.0, places=1)
        self.assertAlmostEqual(fc.actual_hours, 4.0, places=1)
