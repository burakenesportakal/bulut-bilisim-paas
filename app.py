"""Çalışma Süresi Hesaplayıcı - YMH437 Bulut Bilişim dönem projesi.

Aynı kod hem IaaS (VM + Gunicorn) hem PaaS üzerinde çalışır.
WSGI giriş noktası: app:app
"""
import os
import platform
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request

APP_VERSION = "1.0.0"
MAX_MINUTES = 1_000_000  # makul üst sınır

app = Flask(__name__)
app.json.ensure_ascii = False  # Türkçe karakterler okunabilir kalsın


class ConversionError(ValueError):
    """Geçersiz kullanıcı girdisi."""


def parse_minutes(raw):
    """Metin girdiyi doğrular ve tam sayı dakikaya çevirir."""
    if raw is None or str(raw).strip() == "":
        raise ConversionError("Lütfen bir dakika değeri girin.")
    text = str(raw).strip()
    try:
        value = int(text)
    except ValueError:
        raise ConversionError(f"'{text}' geçerli bir tam sayı değil. Örnek: 90")
    if value < 0:
        raise ConversionError("Dakika negatif olamaz.")
    if value > MAX_MINUTES:
        raise ConversionError(f"Dakika en fazla {MAX_MINUTES} olabilir.")
    return value


def convert(minutes):
    """Dakikayı saat ve dakikaya ayırır. Örn. 90 -> (1, 30)."""
    if minutes < 0:
        raise ConversionError("Dakika negatif olamaz.")
    return divmod(minutes, 60)


def describe(hours, minutes):
    return f"{hours} saat {minutes} dakika"


def environment_name():
    # Her ortamda farklı ayarlanabilir: APP_ENV=IaaS veya APP_ENV=PaaS
    return os.environ.get("APP_ENV", "yerel")


@app.route("/", methods=["GET", "POST"])
def index():
    result = error = None
    raw = request.values.get("minutes")
    if raw is not None:
        try:
            total = parse_minutes(raw)
            h, m = convert(total)
            result = {"total": total, "hours": h, "minutes": m, "text": describe(h, m)}
        except ConversionError as exc:
            error = str(exc)
    status = 400 if error else 200
    return render_template(
        "index.html", result=result, error=error, raw=raw or "",
        env=environment_name(), version=APP_VERSION,
    ), status


@app.get("/api/convert")
def api_convert():
    try:
        total = parse_minutes(request.args.get("minutes"))
    except ConversionError as exc:
        return jsonify(error=str(exc)), 400
    h, m = convert(total)
    return jsonify(input=total, hours=h, minutes=m, text=describe(h, m))


@app.get("/health")
def health():
    return jsonify(
        status="ok",
        version=APP_VERSION,
        environment=environment_name(),
        python=platform.python_version(),
        time=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


if __name__ == "__main__":
    # Yerel geliştirme için. Üretimde: gunicorn app:app
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
