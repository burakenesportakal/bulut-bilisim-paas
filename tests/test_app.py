"""Birim ve API testleri. Çalıştırma: python -m unittest -v

Her test kendi geçici veritabanını kullanır; saat sahte olduğu için beklemeden biter.
"""
import os
import tempfile
import threading
import unittest
from contextlib import closing
from unittest import mock

import app as uygulama
import cekirdek

T0 = 1_800_000_000.0


class Temel(unittest.TestCase):
    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.t = T0
        for hedef, ad, deger in (
            (cekirdek, "DB_PATH", os.path.join(klasor.name, "test.db")),
            (uygulama, "simdi", lambda: self.t),
        ):
            yama = mock.patch.object(hedef, ad, deger)
            yama.start()
            self.addCleanup(yama.stop)
        self.client = uygulama.app.test_client()

    def durum(self):
        r = self.client.get("/api/durum")
        self.assertEqual(r.status_code, 200)
        return r.get_json()

    def ariza(self, **govde):
        return self.client.post("/api/ariza", json=govde)


class CekirdekTests(unittest.TestCase):
    def test_konum_harita_icinde(self):
        for arac_id in uygulama.ARACLAR:
            for s in range(0, 200):
                x, y = cekirdek.konum(arac_id, T0 + s)
                self.assertTrue(0 <= x <= 100 and 0 <= y <= 100, (arac_id, s, x, y))

    def test_normal_sicaklik_60_70(self):
        for arac_id in uygulama.ARACLAR:
            for s in range(0, 200):
                self.assertTrue(60 <= cekirdek.sicaklik(arac_id, T0 + s) <= 70)

    def test_esik_en_gec_10_saniyede_asilir(self):
        for arac_id in uygulama.ARACLAR:
            for baslangic in range(0, 70):
                t = T0 + baslangic
                self.assertLess(cekirdek.sicaklik(arac_id, t + 6, t), cekirdek.ESIK)
                self.assertGreater(cekirdek.sicaklik(arac_id, t + 10.1, t), cekirdek.ESIK)

    def test_60_saniye_sonra_normale_doner(self):
        self.assertGreater(cekirdek.sicaklik(3, T0 + 60, T0), cekirdek.ESIK)
        self.assertLessEqual(cekirdek.sicaklik(3, T0 + 61, T0), 70)


class DurumTests(Temel):
    def test_on_arac_ve_alanlar(self):
        d = self.durum()
        self.assertEqual(set(d), {"ortam", "araclar", "alarmlar", "alarm_sayisi"})
        self.assertEqual([a["id"] for a in d["araclar"]], list(range(1, 11)))
        for a in d["araclar"]:
            self.assertEqual(set(a), {"id", "x", "y", "sicaklik", "arizali"})
            self.assertFalse(a["arizali"])
        self.assertEqual((d["alarmlar"], d["alarm_sayisi"]), ([], 0))

    def test_ariza_tek_alarm_uretir(self):
        self.assertEqual(self.ariza(arac_id=3).status_code, 201)
        self.assertEqual(self.durum()["alarm_sayisi"], 0)  # henüz eşiğin altında
        for _ in range(60):
            self.t += 1
            d = self.durum()
        self.assertEqual(d["alarm_sayisi"], 1)
        alarm = d["alarmlar"][0]
        self.assertEqual(alarm["arac_id"], 3)
        self.assertGreater(alarm["sicaklik"], 90)
        self.assertLessEqual(alarm["zaman"] - T0, 12)

    def test_motor_normale_doner_alarm_kalir(self):
        self.ariza(arac_id=3)
        self.t += 12
        self.assertTrue(self.durum()["araclar"][2]["arizali"])
        self.t += 60
        d = self.durum()
        self.assertFalse(d["araclar"][2]["arizali"])
        self.assertLessEqual(d["araclar"][2]["sicaklik"], 70)
        self.assertEqual(d["alarm_sayisi"], 1)

    def test_alarmlar_yeniden_eskiye(self):
        for arac_id in (4, 7):
            self.ariza(arac_id=arac_id)
            self.t += 12
            self.durum()
        self.assertEqual([a["arac_id"] for a in self.durum()["alarmlar"]], [7, 4])

    def test_liste_sinirli_sayi_toplam(self):
        with closing(cekirdek.baglan()) as db, db:
            db.executemany("INSERT INTO alarmlar (arac_id, ariza_zamani, alarm_zamani, sicaklik) "
                           "VALUES (1, ?, ?, 91)", [(i, i + 8) for i in range(30)])
        d = self.durum()
        self.assertEqual((len(d["alarmlar"]), d["alarm_sayisi"]), (uygulama.LISTE_SINIRI, 30))

    def test_es_zamanli_istekler_tek_alarm_yazar(self):
        self.ariza(arac_id=5)
        self.t += 12
        engel = threading.Barrier(8)
        kodlar = []

        def iste():
            engel.wait()
            kodlar.append(uygulama.app.test_client().get("/api/durum").status_code)

        isler = [threading.Thread(target=iste) for _ in range(8)]
        [i.start() for i in isler]
        [i.join() for i in isler]
        self.assertEqual(kodlar, [200] * 8)
        self.assertEqual(self.durum()["alarm_sayisi"], 1)


class ArizaTests(Temel):
    def test_basarili(self):
        r = self.ariza(arac_id=3)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.get_json()["arac_id"], 3)

    def test_gecersiz_arac_400(self):
        for deger in (99, 0, 11, -1, "3", 3.5, True, [3]):
            with self.subTest(deger=deger):
                r = self.ariza(arac_id=deger)
                self.assertEqual(r.status_code, 400)
                self.assertIn("error", r.get_json())

    def test_bozuk_govde_400(self):
        for govde in ("{bozuk", "[1]", "null", "5"):
            with self.subTest(govde=govde):
                r = self.client.post("/api/ariza", data=govde, content_type="application/json")
                self.assertEqual(r.status_code, 400)

    def test_zaten_arizali_409_sonra_yeniden_olur(self):
        self.assertEqual(self.ariza(arac_id=3).status_code, 201)
        self.assertEqual(self.ariza(arac_id=3).status_code, 409)
        self.t += 61
        self.assertEqual(self.ariza(arac_id=3).status_code, 201)

    def test_bos_govde_rastgele_arac(self):
        secilen = [self.client.post("/api/ariza").get_json()["arac_id"] for _ in range(5)]
        secilen += [self.ariza().get_json()["arac_id"] for _ in range(5)]
        self.assertEqual(sorted(secilen), list(range(1, 11)))  # arızalı araç yeniden seçilmez
        self.assertEqual(self.client.post("/api/ariza").status_code, 409)

    def test_es_zamanli_ariza_tek_kayit(self):
        engel = threading.Barrier(8)
        kodlar = []

        def gonder():
            engel.wait()
            kodlar.append(uygulama.app.test_client().post("/api/ariza", json={"arac_id": 6}).status_code)

        isler = [threading.Thread(target=gonder) for _ in range(8)]
        [i.start() for i in isler]
        [i.join() for i in isler]
        self.assertEqual(sorted(kodlar), [201] + [409] * 7)


class SayfaTests(Temel):
    def test_health(self):
        with mock.patch.dict(os.environ, {"APP_ENV": "IaaS"}):
            r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        veri = r.get_json()
        self.assertEqual(set(veri), {"status", "environment", "version", "python", "alarm_sayisi"})
        self.assertEqual((veri["status"], veri["version"], veri["environment"], veri["alarm_sayisi"]),
                         ("ok", "2.0.0", "IaaS", 0))

    def test_ana_sayfa(self):
        with mock.patch.dict(os.environ, {"APP_ENV": "PaaS"}):
            html = self.client.get("/").get_data(as_text=True)
        self.assertIn("Arıza enjekte et", html)
        self.assertIn('<span class="ortam">PaaS</span>', html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
