#!/usr/bin/env bash
# Kişi 2 – IaaS: Kodu bilgisayarınızdan VM'e gönderir ve kurulum.sh'yi çalıştırır.
# Depo özel (private) olduğu için VM'de git clone yerine kod SSH üzerinden kopyalanır;
# VM'e GitHub şifresi ya da anahtarı koymak gerekmez.
#
# Kullanım (depo kök klasöründen):
#   deploy/iaas/gonder.sh ubuntu@VM_IP [SÜRÜM]
#     SÜRÜM: commit, dal ya da etiket (varsayılan: HEAD). Kaydedilmemiş değişiklikler gönderilmez.
#
# Örnekler:
#   SSH_KEY=~/.ssh/ymh437.pem deploy/iaas/gonder.sh ubuntu@20.10.30.40
#   deploy/iaas/gonder.sh azureuser@20.10.30.40 main
#   DOMAIN=sure.ornek.com EMAIL=ad@ornek.com deploy/iaas/gonder.sh ubuntu@20.10.30.40
# Yeni sürüm yayınlamak için aynı komutu tekrar çalıştırmak yeterli.
set -euo pipefail

HEDEF="${1:-}"
REF="${2:-HEAD}"
[ -n "$HEDEF" ] || { sed -n '2,15p' "$0"; exit 1; }

cd "$(git rev-parse --show-toplevel)"
SURUM="$(git rev-parse --short "$REF")"
[ "$REF" = HEAD ] || SURUM="$REF ($SURUM)"

SSH_OPTS=(-o StrictHostKeyChecking=accept-new)
[ -z "${SSH_KEY:-}" ] || SSH_OPTS+=(-i "$SSH_KEY")
[ -z "${SSH_PORT:-}" ] || SSH_OPTS+=(-o "Port=$SSH_PORT")   # 22 dışında bir port kullanılıyorsa

GECICI="$(mktemp -d)"
trap 'rm -rf "$GECICI"' EXIT
git archive --format=tar.gz -o "$GECICI/kod.tar.gz" "$REF"
tar -czf "$GECICI/kurulum.tar.gz" -C deploy iaas

echo "==> $SURUM sürümü $HEDEF adresine gönderiliyor"
scp "${SSH_OPTS[@]}" "$GECICI/kod.tar.gz" "$GECICI/kurulum.tar.gz" "$HEDEF:/tmp/"

ENV_SATIRI="APP_ENV=$(printf %q "${APP_ENV:-IaaS}") SURUM=$(printf %q "$SURUM") UFW=$(printf %q "${UFW:-1}")"
[ -z "${DOMAIN:-}" ] || ENV_SATIRI+=" DOMAIN=$(printf %q "$DOMAIN") EMAIL=$(printf %q "${EMAIL:-}")"

ssh -t "${SSH_OPTS[@]}" "$HEDEF" "set -e
  rm -rf /tmp/sure-kod /tmp/iaas && mkdir -p /tmp/sure-kod
  tar -xzf /tmp/kod.tar.gz -C /tmp/sure-kod
  tar -xzf /tmp/kurulum.tar.gz -C /tmp
  sudo $ENV_SATIRI bash /tmp/iaas/kurulum.sh /tmp/sure-kod
  rm -rf /tmp/kod.tar.gz /tmp/kurulum.tar.gz /tmp/sure-kod /tmp/iaas"

HOST="${HEDEF#*@}"
echo
echo "==> Bitti. Tarayıcıda: http://$HOST/   (alan adı verdiyseniz https://${DOMAIN:-$HOST}/)"
echo "    Çapraz test: python3 scripts/smoke_test.py http://$HOST"
