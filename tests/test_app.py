"""Kişi 1 - Görev 3: Test senaryoları. Çalıştırma: python -m unittest -v"""
import unittest

from app import ConversionError, app, convert, parse_minutes


class ConvertTests(unittest.TestCase):
    def test_values(self):
        cases = {0: (0, 0), 59: (0, 59), 60: (1, 0), 90: (1, 30), 1440: (24, 0)}
        for minutes, expected in cases.items():
            with self.subTest(minutes=minutes):
                self.assertEqual(convert(minutes), expected)

    def test_parse_rejects_negative(self):
        with self.assertRaises(ConversionError):
            parse_minutes("-5")

    def test_parse_rejects_text(self):
        for raw in ("abc", "1.5", "", "  "):
            with self.subTest(raw=raw), self.assertRaises(ConversionError):
                parse_minutes(raw)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_api_cases(self):
        cases = {0: (0, 0), 59: (0, 59), 60: (1, 0), 90: (1, 30), 1440: (24, 0)}
        for minutes, (h, m) in cases.items():
            with self.subTest(minutes=minutes):
                r = self.client.get(f"/api/convert?minutes={minutes}")
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.get_json()["hours"], h)
                self.assertEqual(r.get_json()["minutes"], m)

    def test_api_negative(self):
        r = self.client.get("/api/convert?minutes=-10")
        self.assertEqual(r.status_code, 400)
        self.assertIn("negatif", r.get_json()["error"])

    def test_api_text(self):
        r = self.client.get("/api/convert?minutes=abc")
        self.assertEqual(r.status_code, 400)
        self.assertIn("error", r.get_json())

    def test_api_missing(self):
        r = self.client.get("/api/convert")
        self.assertEqual(r.status_code, 400)

    def test_health(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["status"], "ok")

    def test_home_form(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Hesapla", r.get_data(as_text=True))

    def test_home_result(self):
        r = self.client.get("/?minutes=90")
        self.assertIn("1 saat 30 dakika", r.get_data(as_text=True))

    def test_home_error(self):
        r = self.client.get("/?minutes=-3")
        self.assertEqual(r.status_code, 400)
        self.assertIn("negatif", r.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main(verbosity=2)
