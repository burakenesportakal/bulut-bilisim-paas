# Gereksinimler ve kabul ölçütleri (Kişi 1 · Selim)

**Uygulama:** Filo İzleme v2.0.0. Haritada 10 İHA izlenir; motor sıcaklığı 90 °C'yi geçen araç için alarm kaydedilir.
Python + Flask + SQLite, tek kod tabanı. Aynı commit IaaS ve PaaS'ta çalışır.

## İşlevsel gereksinimler
| # | Gereksinim |
|---|---|
| G1 | `/` solda 10 araçlı SVG harita, sağda alarm listesi ve toplam alarm sayısı, üstte ortam adı ve **Arıza enjekte et** düğmesi gösterir. Sayfa saniyede bir yenilenir. |
| G2 | `GET /api/durum` ortamı, 10 aracı (konum 0-100), alarmları ve toplam alarm sayısını JSON döner. |
| G3 | `POST /api/ariza` verilen ya da rastgele bir araca arıza verir: 201, geçersiz araç 400, zaten arızalı 409. |
| G4 | Arızalı aracın sıcaklığı saniyede 3 °C artar; 90 °C geçilince **tek** alarm yazılır. 60 saniye sonra motor normale döner, alarm kalır. |
| G5 | `GET /health` HTTP 200, `status: ok`, sürüm, ortam, Python sürümü ve alarm sayısını döner. |
| G6 | Ortam adı `APP_ENV`, veritabanı yolu `DB_PATH` değişkeninden okunur. WSGI giriş noktası `app:app`. |

## İşlevsel olmayan gereksinimler
- Kodda şifre, anahtar veya kişisel bilgi yok.
- Ek bağımlılık yalnızca Flask ve Gunicorn; dış harita servisi ve JavaScript kütüphanesi yok.
- Bellekte durum ve arka plan iş parçacığı yok; birden çok işçi aynı sonucu verir.
- Arayüz mobilde de okunur.

## Kabul ölçütleri
| Kontrol | Beklenen |
|---|---|
| `/health` | 200, `version: 2.0.0` |
| `/api/durum` | 10 araç, koordinatlar 0-100 |
| Arıza sonrası | 12 saniye içinde tek alarm |
| Araç 99 | 400 |
| Aynı araca ikinci arıza | 409 |
| Uygulamayı kapatıp açma (yerel) | Alarm duruyor |

İlk beş ölçüt hem `tests/test_app.py` hem `scripts/smoke_test.py` ile otomatik kontrol edilir; sonuncusu elle denenir (`docs/TEST_SONUCLARI.md`).
