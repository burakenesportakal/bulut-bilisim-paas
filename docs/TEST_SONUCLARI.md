# Test sonuçları (Kişi 1 · Görev 3)

## 1. Birim testleri (Python unittest)
Komut: `python -m unittest -v`

```
test_api_cases (tests.test_app.ApiTests.test_api_cases) ... ok
test_api_missing (tests.test_app.ApiTests.test_api_missing) ... ok
test_api_negative (tests.test_app.ApiTests.test_api_negative) ... ok
test_api_text (tests.test_app.ApiTests.test_api_text) ... ok
test_health (tests.test_app.ApiTests.test_health) ... ok
test_home_error (tests.test_app.ApiTests.test_home_error) ... ok
test_home_form (tests.test_app.ApiTests.test_home_form) ... ok
test_home_result (tests.test_app.ApiTests.test_home_result) ... ok
test_parse_rejects_negative (tests.test_app.ConvertTests.test_parse_rejects_negative) ... ok
test_parse_rejects_text (tests.test_app.ConvertTests.test_parse_rejects_text) ... ok
test_values (tests.test_app.ConvertTests.test_values) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.020s

OK
```

## 2. Yerel sunucuda canlı test (Gunicorn)
Komut: `gunicorn app:app --bind 127.0.0.1:8000` ardından `python scripts/smoke_test.py http://127.0.0.1:8000`

### http://127.0.0.1:8000  (9/9 başarılı, 2026-12-20 14:24)

| İstek | Beklenen | Gelen | Süre | Sonuç | Yanıt |
|---|---|---|---|---|---|
| `/health` | 200 | 200 | 13 ms | ✅ | `{"environment":"yerel","status":"ok","time":"2026-1` |
| `/api/convert?minutes=0` | 200 | 200 | 1 ms | ✅ | `{"hours":0,"input":0,"minutes":0,"text":"0 saat 0 dakika"}` |
| `/api/convert?minutes=59` | 200 | 200 | 1 ms | ✅ | `{"hours":0,"input":59,"minutes":59,"text":"0 saat 59 dakika"}` |
| `/api/convert?minutes=60` | 200 | 200 | 1 ms | ✅ | `{"hours":1,"input":60,"minutes":0,"text":"1 saat 0 dakika"}` |
| `/api/convert?minutes=90` | 200 | 200 | 1 ms | ✅ | `{"hours":1,"input":90,"minutes":30,"text":"1 saat 30 dakika"}` |
| `/api/convert?minutes=1440` | 200 | 200 | 1 ms | ✅ | `{"hours":24,"input":1440,"minutes":0,"text":"24 saat 0 dakika"}` |
| `/api/convert?minutes=-10` | 400 | 400 | 1 ms | ✅ | `{"error":"Dakika negatif olamaz."}` |
| `/api/convert?minutes=abc` | 400 | 400 | 1 ms | ✅ | `{"error":"'abc' geçerli bir tam sayı değil. Örnek: 90"}` |
| `/?minutes=90` | 200 | 200 | 5 ms | ✅ | `HTML: 1 saat 30 dakika` |

## 3. Yerel ekran görüntüleri
- `ekran/yerel_90dk.png`: 90 dakika → 1 saat 30 dakika
- `ekran/yerel_negatif_hata.png`: negatif girişte hata mesajı
- `ekran/yerel_health.png`: /health yanıtı

## 4. IaaS ve PaaS çapraz testi
Adresler gelince: `python scripts/smoke_test.py <IaaS-URL> <PaaS-URL> >> docs/TEST_SONUCLARI.md`
