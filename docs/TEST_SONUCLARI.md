# Test sonuçları (Kişi 1 · Selim) · v2.0.0

## 1. Birim ve API testleri
Komut: `python -m unittest -v` (Python 3.14.5; aynı testler Python 3.11.15 ile de 18/18 geçti)

```
test_basarili (tests.test_app.ArizaTests.test_basarili) ... ok
test_bos_govde_rastgele_arac (tests.test_app.ArizaTests.test_bos_govde_rastgele_arac) ... ok
test_bozuk_govde_400 (tests.test_app.ArizaTests.test_bozuk_govde_400) ... ok
test_es_zamanli_ariza_tek_kayit (tests.test_app.ArizaTests.test_es_zamanli_ariza_tek_kayit) ... ok
test_gecersiz_arac_400 (tests.test_app.ArizaTests.test_gecersiz_arac_400) ... ok
test_zaten_arizali_409_sonra_yeniden_olur (tests.test_app.ArizaTests.test_zaten_arizali_409_sonra_yeniden_olur) ... ok
test_60_saniye_sonra_normale_doner (tests.test_app.CekirdekTests.test_60_saniye_sonra_normale_doner) ... ok
test_esik_en_gec_10_saniyede_asilir (tests.test_app.CekirdekTests.test_esik_en_gec_10_saniyede_asilir) ... ok
test_konum_harita_icinde (tests.test_app.CekirdekTests.test_konum_harita_icinde) ... ok
test_normal_sicaklik_60_70 (tests.test_app.CekirdekTests.test_normal_sicaklik_60_70) ... ok
test_alarmlar_yeniden_eskiye (tests.test_app.DurumTests.test_alarmlar_yeniden_eskiye) ... ok
test_ariza_tek_alarm_uretir (tests.test_app.DurumTests.test_ariza_tek_alarm_uretir) ... ok
test_es_zamanli_istekler_tek_alarm_yazar (tests.test_app.DurumTests.test_es_zamanli_istekler_tek_alarm_yazar) ... ok
test_liste_sinirli_sayi_toplam (tests.test_app.DurumTests.test_liste_sinirli_sayi_toplam) ... ok
test_motor_normale_doner_alarm_kalir (tests.test_app.DurumTests.test_motor_normale_doner_alarm_kalir) ... ok
test_on_arac_ve_alanlar (tests.test_app.DurumTests.test_on_arac_ve_alanlar) ... ok
test_ana_sayfa (tests.test_app.SayfaTests.test_ana_sayfa) ... ok
test_health (tests.test_app.SayfaTests.test_health) ... ok

----------------------------------------------------------------------
Ran 18 tests in 0.736s

OK
```

## 2. Yerel canlı test
Aynı veritabanını kullanan iki ayrı sunucu süreci (VM'deki iki Gunicorn işçisinin benzeri; Windows'ta Gunicorn çalışmadığı için Waitress ile) açıldı ve `scripts/smoke_test.py` ikisine birden uygulandı. İkisi de 7/7; ilkinin çıktısı:

### http://127.0.0.1:8121  (7/7 başarılı, 2026-12-20 19:41)

| Kontrol | Beklenen | Gelen | Süre | Sonuç |
|---|---|---|---|---|
| `GET /health` | 200, ok, 2.0.0 | 200, yerel, 2.0.0, Python 3.14.5 | 139 ms | ✅ |
| `GET /` | 200, sayfa açılır | 200, 7492 karakter | 5 ms | ✅ |
| `GET /api/durum` | 200, 10 araç, 0-100 | 200, 10 araç, koordinatlar 0-100 | 3 ms | ✅ |
| `POST /api/ariza (araç 99)` | 400 | 400 | 1 ms | ✅ |
| `POST /api/ariza (rastgele)` | 201 | 201, İHA 2 | 8 ms | ✅ |
| `POST /api/ariza (aynı araç)` | 409 | 409 | 3 ms | ✅ |
| `Arıza sonrası alarm` | 12 sn içinde tek alarm | 1 alarm, 10.0 sn, 91.4 °C | 10023 ms | ✅ |

Ek denemeler:
- **Tek alarm:** İki süreç aynı anda 14 saniye boyunca toplam 24 binden fazla kez `/api/durum` ile yoklandı; bir arıza için tek alarm yazıldı.
- **Yerel kalıcılık:** Süreçler kapatılıp açıldı, alarm sayısı 1 olarak kaldı.
- **Kesinti:** Sunucu kapalıyken sayfa "Sunucuya ulaşılamıyor, yeniden deneniyor" uyarısı verdi, sunucu açılınca kendiliğinden toparlandı.

Ekran görüntüsü: `ekran/yerel_filo.png`

## 3. IaaS ve PaaS canlı testi
IaaS testi yapıldı, PaaS servisi henüz açılmadı. PaaS açılınca çalıştırın ve çıktıyı buraya ekleyin:
```bash
python scripts/smoke_test.py http://34.116.186.148 https://RENDER-ADRESI
```
### http://34.116.186.148  (7/7 başarılı, 2026-12-20 19:52)

| Kontrol | Beklenen | Gelen | Süre | Sonuç |
|---|---|---|---|---|
| `GET /health` | 200, ok, 2.0.0 | 200, IaaS, 2.0.0, Python 3.13.5 | 198 ms | ✅ |
| `GET /` | 200, sayfa açılır | 200, 7490 karakter | 156 ms | ✅ |
| `GET /api/durum` | 200, 10 araç, 0-100 | 200, 10 araç, koordinatlar 0-100 | 176 ms | ✅ |
| `POST /api/ariza (araç 99)` | 400 | 400 | 160 ms | ✅ |
| `POST /api/ariza (rastgele)` | 201 | 201, İHA 10 | 163 ms | ✅ |
| `POST /api/ariza (aynı araç)` | 409 | 409 | 152 ms | ✅ |
| `Arıza sonrası alarm` | 12 sn içinde tek alarm | 1 alarm, 10.7 sn, 92.8 °C | 10744 ms | ✅ |

Test öncesi alarm sayısı 1, sonrası 2.

Önceki uygulamanın (v1.0) canlı sonuçları `docs/IAAS.md` ve `docs/PAAS.md` içindedir.
