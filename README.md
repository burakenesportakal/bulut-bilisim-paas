# Filo İzleme

YMH437 Bulut Bilişim dönem projesi. Haritada 10 İHA hareket eder. Birinin motor sıcaklığı 90 °C'yi geçince alarm oluşur ve SQLite veritabanına yazılır.
Aynı kod (v2.0.0) hem **IaaS** (Google Cloud VM) hem **PaaS** (Render) üzerinde çalışır.

**Deney:** İki ortamda da alarm üretilir ve servis yeniden başlatılır. VM'de kayıt kalıcı diskte durur; Render'ın ücretsiz planında yerel disk geçicidir.

Veriler simülasyondur. Önceki uygulama (Çalışma Süresi Hesaplayıcı, v1.0) `main` dalında yedek olarak durur.

## Dosyalar
```
app.py                 Flask uygulaması (WSGI giriş noktası: app:app)
cekirdek.py            Konum, sıcaklık, alarm kaydı (SQLite)
templates/index.html   SVG harita ve alarm listesi (dış kütüphane yok)
tests/test_app.py      unittest testleri
scripts/smoke_test.py  Canlı adres testi (bir veya daha fazla adres)
deploy/iaas/           VM kurulum betikleri (ayrıntı: docs/IAAS.md)
docs/                  Gereksinimler, test sonuçları, karşılaştırma, ekran görüntüleri
sunum/                 Slaytlar ve konuşma metinleri
```

## Uç noktalar
| İstek | Yanıt |
|---|---|
| `GET /` | Harita ve alarm listesi |
| `GET /api/durum` | `{ortam, araclar: [{id, x, y, sicaklik, arizali}], alarmlar: [{id, arac_id, sicaklik, zaman}], alarm_sayisi}` |
| `POST /api/ariza` | Gövde `{"arac_id": 3}`; boşsa rastgele araç. Başarılı 201, geçersiz araç 400, araç zaten arızalı 409 |
| `GET /health` | `{status: "ok", environment, version: "2.0.0", python, alarm_sayisi}` |

`alarmlar` son 20 kaydı yeniden eskiye verir; `alarm_sayisi` toplamdır. `zaman` Unix saatidir (saniye).

## Nasıl çalışır?
1. Konum ve normal sıcaklık (60-70 °C) saatten hesaplanır; arka planda döngü yoktur.
2. Arıza enjekte edilince `alarmlar` tablosuna başlangıç saati yazılır.
3. Aracın sıcaklığı saniyede 3 °C artar, 7-10 saniyede 90 °C'yi geçer.
4. `/api/durum` bunu fark eder ve alarmı aynı satıra bir kez yazar. Kimse durum istemezse alarm yazılmaz.
5. 60 saniye sonra motor normale döner, alarm kaydı kalır.

Bellekte durum tutulmaz; bu yüzden VM'deki iki Gunicorn işçisi aynı sonucu verir.

## Ortam değişkenleri
| Değişken | VM (IaaS) | Render (PaaS) |
|---|---|---|
| `APP_ENV` | `IaaS` | `PaaS` |
| `DB_PATH` | `/var/lib/sure/alarmlar.db` | Verilmez; uygulama klasöründeki `alarmlar.db` kullanılır |
| `PORT` | Kullanılmaz (Gunicorn 127.0.0.1:8000) | Platform verir |

## Yerelde çalıştırma
Linux / macOS:
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
flask --app app run            # http://127.0.0.1:5000
python -m unittest -v          # 18 test
```
Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m flask --app app run
.venv\Scripts\python -m unittest -v
```

## Yayımlama
- **IaaS:** `SSH_KEY=~/.ssh/ANAHTAR deploy/iaas/gonder.sh KULLANICI@VM_IP` (ayrıntı: [docs/IAAS.md](docs/IAAS.md)). Servis dosyasında `StateDirectory=sure` ve `DB_PATH` satırları olmalı; yoksa SQLite açılamaz ve uygulama 500 verir.
- **PaaS:** Render'da `main2` dalından yeni bir Web Service (ayrıntı: [docs/PAAS.md](docs/PAAS.md)). `render.yaml` eski servise ve `main` dalına bağlıdır, yeni sürümde kullanılmaz.

## Doğrulama
```bash
python scripts/smoke_test.py http://34.116.186.148 https://RENDER-ADRESI
```
Her adres için 7/7 başarılı olmalı. Betik gerçek bir arıza enjekte eder, yani her çalıştırma alarm sayısını 1 artırır.
