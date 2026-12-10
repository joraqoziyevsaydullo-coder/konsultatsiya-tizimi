import unittest
from datetime import datetime, timedelta

import konsultatsiya as k

HOZIR = datetime(2026, 12, 10, 10, 0)


class ParolTest(unittest.TestCase):          # oq quti: parol_tekshir tarmoqlari
    def test_qisqa(self):
        self.assertEqual(k.parol_tekshir("ab1"), "Uzunlik 8-20 belgi bo'lishi kerak")

    def test_uzun(self):
        self.assertEqual(k.parol_tekshir("a1" * 11), "Uzunlik 8-20 belgi bo'lishi kerak")

    def test_raqamsiz(self):
        self.assertEqual(k.parol_tekshir("abcdefgh"), "Kamida bitta raqam bo'lishi kerak")

    def test_togri(self):
        self.assertEqual(k.parol_tekshir("abcdefg1"), "OK")

    def test_chegara_8_va_20(self):             # qora quti: chegaraviy qiymatlar
        self.assertEqual(k.parol_tekshir("abcdef1" + "x"), "OK")       # 8
        self.assertEqual(k.parol_tekshir("a" * 19 + "1"), "OK")        # 20
        self.assertNotEqual(k.parol_tekshir("abcdef1"), "OK")          # 7
        self.assertNotEqual(k.parol_tekshir("a" * 20 + "1"), "OK")     # 21


class VaqtTest(unittest.TestCase):
    def test_format(self):
        self.assertIn("Format", k.vaqt_tekshir("ertaga", HOZIR))

    def test_otgan(self):
        self.assertIn("kelajakda", k.vaqt_tekshir("2026-12-09 10:00", HOZIR))

    def test_ish_vaqtidan_tashqari(self):
        self.assertIn("09:00", k.vaqt_tekshir("2026-12-11 08:30", HOZIR))
        self.assertIn("09:00", k.vaqt_tekshir("2026-12-11 17:00", HOZIR))

    def test_qadam(self):
        self.assertIn("09:00", k.vaqt_tekshir("2026-12-11 10:15", HOZIR))

    def test_togri(self):
        self.assertEqual(k.vaqt_tekshir("2026-12-11 09:00", HOZIR), "OK")
        self.assertEqual(k.vaqt_tekshir("2026-12-11 16:30", HOZIR), "OK")


class TizimTest(unittest.TestCase):
    def setUp(self):
        self.db = k.ulanish(":memory:")
        k.royxatdan_otish(self.db, "ali", "parol1234")

    def test_royxat_band_login(self):
        self.assertEqual(k.royxatdan_otish(self.db, "ali", "parol1234"), "Bu login band")

    def test_royxat_zaif_parol(self):
        self.assertNotEqual(k.royxatdan_otish(self.db, "vali", "123"), "OK")

    def test_parol_xeshlanadi(self):
        xesh = self.db.execute("SELECT parol_xesh FROM users").fetchone()[0]
        self.assertNotIn(b"parol1234", xesh)

    def test_kirish(self):
        self.assertTrue(k.kirish(self.db, "ali", "parol1234", HOZIR))
        self.assertFalse(k.kirish(self.db, "ali", "xato1234", HOZIR))
        self.assertFalse(k.kirish(self.db, "yoq", "parol1234", HOZIR))

    def test_blok(self):
        for _ in range(5):
            k.kirish(self.db, "ali", "xato1234", HOZIR)
        self.assertFalse(k.kirish(self.db, "ali", "parol1234", HOZIR))
        kech = HOZIR + timedelta(minutes=16)
        self.assertTrue(k.kirish(self.db, "ali", "parol1234", kech))

    def test_yozilish_va_band(self):
        v = "2026-12-11 10:00"
        self.assertEqual(k.yozilish(self.db, "ali", "Karimov", v, HOZIR), "OK")
        self.assertEqual(k.yozilish(self.db, "vali", "Karimov", v, HOZIR), "Bu vaqt band")

    def test_bekor_qilish(self):
        k.yozilish(self.db, "ali", "Karimov", "2026-12-11 10:00", HOZIR)
        yid = k.yozuvlarim(self.db, "ali")[0][0]
        self.assertFalse(k.bekor_qilish(self.db, "vali", yid))   # begona talaba
        self.assertTrue(k.bekor_qilish(self.db, "ali", yid))
        self.assertEqual(k.yozuvlarim(self.db, "ali"), [])


if __name__ == "__main__":
    unittest.main()
