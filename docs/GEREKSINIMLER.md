# Gereksinimler ve kabul ölçütleri (Kişi 1 · Görev 1)

**Uygulama:** Çalışma Süresi Hesaplayıcı. Kullanıcı dakika girer, uygulama saat ve dakika karşılığını gösterir.
Python + Flask, tek kod tabanı, veritabanı yok. Aynı sürüm IaaS ve PaaS'ta çalışır.

## İşlevsel gereksinimler
| # | Gereksinim |
|---|---|
| G1 | `/` ana sayfası tek bir dakika giriş formu ve sonuç alanı gösterir. |
| G2 | `GET /api/convert?minutes=N` JSON döner: `{"input": N, "hours": H, "minutes": M, "text": "H saat M dakika"}` |
| G3 | `GET /health` HTTP 200 ve `{"status": "ok", ...}` döner (sürüm, ortam adı, Python sürümü dahil). |
| G4 | Negatif, ondalıklı, boş veya metin girişte açıklayıcı Türkçe hata gösterilir (API'de HTTP 400 + `error`). |
| G5 | Ortam adı `APP_ENV` değişkeninden okunur (IaaS / PaaS) ve sayfa altında görünür. Demo sırasında hangi ortamda olduğumuz anlaşılır. |
| G6 | Port `PORT` değişkeninden okunur (PaaS uyumu). WSGI giriş noktası `app:app`. |

## İşlevsel olmayan gereksinimler
- Kodda şifre, anahtar veya kişisel bilgi yok.
- Ek bağımlılık yalnızca Flask ve Gunicorn.
- Arayüz mobilde de okunur.

## Kabul ölçütleri
| Giriş | Beklenen |
|---|---|
| 0 | 0 saat 0 dakika |
| 59 | 0 saat 59 dakika |
| 60 | 1 saat 0 dakika |
| 90 | 1 saat 30 dakika |
| 1440 | 24 saat 0 dakika |
| -10 | HTTP 400, "Dakika negatif olamaz." |
| abc | HTTP 400, "'abc' geçerli bir tam sayı değil." |
| /health | HTTP 200, status: ok |

Bu ölçütler hem `tests/test_app.py` (unittest) hem de `scripts/smoke_test.py` (canlı adres testi) ile otomatik kontrol edilir.
