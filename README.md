# Çalışma Süresi Hesaplayıcı

YMH437 Bulut Bilişim dönem projesi. Kullanıcı dakika girer, uygulama saat ve dakika karşılığını gösterir (90 → 1 saat 30 dakika).
Aynı kod (v1.0) hem **IaaS** (sanal sunucu) hem **PaaS** (yönetilen platform) üzerinde yayımlanır.

## Dosyalar
```
app.py                 Flask uygulaması (WSGI giriş noktası: app:app)
templates/index.html   Ana sayfa formu
requirements.txt       Flask, Gunicorn
Procfile               PaaS başlangıç komutu (Heroku/Render tarzı)
.python-version        PaaS için Python sürümü
tests/test_app.py      unittest testleri
scripts/smoke_test.py  Canlı adres testi (IaaS + PaaS çapraz test)
deploy/iaas/           IaaS kurulum betikleri, systemd servisi, Nginx ayarı (Kişi 2)
docs/                  Gereksinimler, test sonuçları, karşılaştırma, ekran görüntüleri
```

## Uç noktalar
| Yol | Yanıt |
|---|---|
| `/` | Dakika giriş formu ve sonuç |
| `/api/convert?minutes=90` | `{"input": 90, "hours": 1, "minutes": 30, "text": "1 saat 30 dakika"}` |
| `/api/convert?minutes=-10` | HTTP 400 `{"error": "Dakika negatif olamaz."}` |
| `/health` | HTTP 200 `{"status": "ok", "version": "1.0.0", "environment": "IaaS", ...}` |

## Yerelde çalıştırma (Linux / macOS)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run            # http://127.0.0.1:5000
python -m unittest -v          # 11 test
```

## Ortam değişkenleri
| Değişken | Açıklama | Örnek |
|---|---|---|
| `APP_ENV` | Sayfada ve /health'te görünen ortam adı | `IaaS` veya `PaaS` |
| `PORT` | Dinlenecek port (PaaS genelde kendisi verir) | `8000` |

## IaaS (Kişi 2): Ubuntu VM
Ubuntu 24.04 VM'de Nginx → Gunicorn (systemd servisi) → Flask. VM açıldıktan sonra depo klasöründen tek komut:
```bash
SSH_KEY=~/.ssh/anahtar.pem deploy/iaas/gonder.sh ubuntu@VM_IP
```
Kod SSH ile kopyalanır (depo özel olduğu için VM'de `git clone` yapılmaz), `deploy/iaas/kurulum.sh` paketleri, servisi,
Nginx'i ve güvenlik duvarını kurar. Yeni sürüm için aynı komut tekrar çalıştırılır. Panel ayarları, HTTPS, test ve bakım:
[docs/IAAS.md](docs/IAAS.md).

## PaaS (Kişi 3): Render
Depoda hazır `render.yaml` (Blueprint) var:
1. render.com'da GitHub ile giriş yap, `mselim13/bulut-bilisim` deposuna erişim ver.
2. **New > Blueprint** seç, bu depoyu seç, **Apply** de. Servis adı: `calisma-suresi-paas`.
3. Dağıtım bitince adres `https://calisma-suresi-paas.onrender.com` benzeri olur (ad doluysa Render sonek ekler).

Blueprint'in yaptığı ayarlar (elle **New > Web Service** ile kurarsan aynılarını gir):
- Runtime: Python 3 (sürüm `.python-version` dosyasından), plan: Free, bölge: Frankfurt, dal: `main`
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app --bind 0.0.0.0:$PORT`
- Health check path: `/health`
- Environment: `APP_ENV=PaaS`

Not: Free planda servis 15 dk boşta kalınca uyur; ilk istek ~1 dk sürebilir. Demodan önce adresi bir kez açın.

Azure App Service'te başlangıç komutu: `gunicorn --bind=0.0.0.0 --timeout 600 app:app`

## Doğrulama
```bash
python scripts/smoke_test.py https://IAAS-ADRESI https://PAAS-ADRESI
```
Her iki adres için 9/9 başarılı olmalı.
