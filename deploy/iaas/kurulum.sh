#!/usr/bin/env bash
# Kişi 2 – IaaS: Ubuntu ya da Debian VM üzerinde uygulamayı kurar ya da günceller (Görev 3 ve 4).
#
# Kullanım (VM üzerinde):
#   sudo bash kurulum.sh /uygulama/klasoru
# Genelde doğrudan çağrılmaz; bilgisayarınızdan deploy/iaas/gonder.sh çalıştırılır.
#
# İsteğe bağlı ortam değişkenleri:
#   APP_ENV=IaaS        Sayfada ve /health'te görünen ortam adı
#   SURUM=<commit>      Kurulan kod sürümü (gonder.sh doldurur)
#   DOMAIN=ornek.com    Verilirse Let's Encrypt ile HTTPS kurulur (EMAIL de gerekir)
#   EMAIL=ad@ornek.com  Let's Encrypt bildirim adresi
#   UFW=0               VM içi güvenlik duvarını kurma (varsayılan 1: yalnızca 22, 80, 443 açık)
#
# Betik tekrar çalıştırılabilir: ikinci çalıştırmada yalnızca kodu ve bağımlılıkları günceller.
set -euo pipefail

KAYNAK="${1:-}"
APP_USER=sure
APP_DIR=/opt/sure
APP_ENV_ADI="${APP_ENV:-IaaS}"
SURUM="${SURUM:-bilinmiyor}"
DOMAIN="${DOMAIN:-}"
EMAIL="${EMAIL:-}"
UFW="${UFW:-1}"
BURASI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

log() { printf '\n==> %s\n' "$*"; }
hata() { printf 'HATA: %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || hata "sudo ile çalıştırın."
[ -n "$KAYNAK" ] && [ -f "$KAYNAK/app.py" ] && [ -f "$KAYNAK/requirements.txt" ] \
  || hata "Kullanım: sudo bash kurulum.sh /uygulama/klasoru (içinde app.py ve requirements.txt olmalı)"
[ -z "$DOMAIN" ] || [ -n "$EMAIL" ] || hata "DOMAIN verildiyse EMAIL de verilmeli."

. /etc/os-release
case "${ID:-}" in ubuntu|debian) ;; *) echo "UYARI: Betik Ubuntu ve Debian için yazıldı, bu sistem: ${PRETTY_NAME:-bilinmiyor}" ;; esac

log "1/7 Paketler (Python 3, venv, Nginx)"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q python3 python3-venv nginx curl rsync
[ "$UFW" = 1 ] && apt-get install -y -q ufw

log "2/7 Servis kullanıcısı: $APP_USER (giriş yapamaz, yalnızca uygulamayı çalıştırır)"
id -u "$APP_USER" >/dev/null 2>&1 || useradd --system --user-group --home-dir "$APP_DIR" --shell /usr/sbin/nologin "$APP_USER"

log "3/7 Uygulama dosyaları: $APP_DIR/app"
mkdir -p "$APP_DIR/app"
rsync -a --delete \
  --exclude '.git' --exclude '.venv' --exclude '__pycache__' \
  --exclude 'deploy' --exclude 'docs' --exclude 'sunum' \
  "$KAYNAK"/ "$APP_DIR/app"/
echo "$SURUM" > "$APP_DIR/app/SURUM"

log "4/7 Sanal ortam ve bağımlılıklar"
[ -x "$APP_DIR/venv/bin/python" ] || python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/pip" install -q --upgrade pip
"$APP_DIR/venv/bin/pip" install -q -r "$APP_DIR/app/requirements.txt"
chown -R root:root "$APP_DIR"   # servis kullanıcısı dosyaları okuyabilir ama değiştiremez

log "5/7 systemd servisi (Gunicorn, 127.0.0.1:8000)"
printf 'APP_ENV=%s\n' "$APP_ENV_ADI" > /etc/sure.env
install -m 644 "$BURASI/sure.service" /etc/systemd/system/sure.service
systemctl daemon-reload
systemctl enable sure >/dev/null
systemctl restart sure

log "6/7 Nginx (80 → 127.0.0.1:8000)"
install -m 644 "$BURASI/nginx-sure.conf" /etc/nginx/sites-available/sure
[ -z "$DOMAIN" ] || sed -i "s/server_name _;/server_name $DOMAIN;/" /etc/nginx/sites-available/sure
ln -sf /etc/nginx/sites-available/sure /etc/nginx/sites-enabled/sure
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl enable nginx >/dev/null
systemctl restart nginx

if [ "$UFW" = 1 ]; then
  log "Güvenlik duvarı (ufw): yalnızca SSH, HTTP ve HTTPS"
  # Port numarasıyla: uygulama profilleri (OpenSSH, Nginx Full) her dağıtımda bulunmayabilir.
  ufw allow 22/tcp >/dev/null       # önce SSH: bağlantı kopmasın
  ufw allow 80/tcp >/dev/null
  ufw allow 443/tcp >/dev/null
  ufw --force enable >/dev/null
  ufw status | sed -n '1,12p'
fi

if [ -n "$DOMAIN" ]; then
  log "HTTPS: Let's Encrypt ($DOMAIN)"
  apt-get install -y -q certbot python3-certbot-nginx
  certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos -m "$EMAIL" --redirect
fi

log "7/7 Doğrulama"
for _ in $(seq 1 20); do
  curl -fsS http://127.0.0.1/health >/dev/null 2>&1 && break
  sleep 1
done
echo "/health                 → $(curl -fsS http://127.0.0.1/health)"
echo "/api/durum              → $(curl -fsS http://127.0.0.1/api/durum | python3 -c 'import json, sys; d = json.load(sys.stdin); print(len(d["araclar"]), "araç, ortam", d["ortam"] + ", alarm sayısı", d["alarm_sayisi"])')"

BILGI="$APP_DIR/kurulum-bilgisi.txt"
{
  echo "Kurulum zamanı : $(date -u '+%Y-%m-%d %H:%M UTC')"
  echo "Kod sürümü     : $SURUM"
  echo "İşletim sistemi: ${PRETTY_NAME:-?} (çekirdek $(uname -r), $(uname -m))"
  echo "Python         : $("$APP_DIR/venv/bin/python" --version 2>&1)"
  echo "Flask          : $("$APP_DIR/venv/bin/python" -c 'import flask, importlib.metadata as m; print(m.version("flask"))')"
  echo "Gunicorn       : $("$APP_DIR/venv/bin/gunicorn" --version 2>&1)"
  echo "Nginx          : $(nginx -v 2>&1 | sed 's/^nginx version: //')"
  echo "vCPU           : $(nproc)"
  echo "Bellek         : $(free -h | awk '/^Mem:/ {print $2}')"
  echo "Sistem diski   : $(df -h / | awk 'NR==2 {print $2" toplam, "$3" dolu, "$4" boş"}')"
  echo "Veritabanı     : /var/lib/sure/alarmlar.db (SQLite, kalıcı disk)"
  echo "Servis         : $(systemctl is-active sure) / Nginx: $(systemctl is-active nginx)"
} > "$BILGI"
log "Kurulum tamam. Sunum ve karşılaştırma için bilgiler ($BILGI):"
cat "$BILGI"
