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
```bash
sudo apt update && sudo apt install -y python3-venv git
git clone <DEPO-URL> app && cd app && git checkout v1.0
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
APP_ENV=IaaS .venv/bin/gunicorn app:app --bind 0.0.0.0:8000   # deneme
```
Sürekli çalışma için `/etc/systemd/system/sure.service`:
```ini
[Unit]
Description=Calisma Suresi Hesaplayici
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/app
Environment=APP_ENV=IaaS
ExecStart=/home/ubuntu/app/.venv/bin/gunicorn app:app --bind 0.0.0.0:8000 --workers 2
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload && sudo systemctl enable --now sure
journalctl -u sure -f      # günlükler
```
Güvenlik grubunda / güvenlik duvarında 8000 (veya Nginx ile 80/443) portunu açın; SSH (22) yalnızca kendi IP'nize açık kalsın.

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
