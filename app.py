"""Filo İzleme - YMH437 Bulut Bilişim dönem projesi.

Aynı kod hem IaaS (VM + Gunicorn) hem PaaS (Render) üzerinde çalışır.
WSGI giriş noktası: app:app

Bellekte durum tutulmaz: konum ve sıcaklık saatten, arızalar veritabanından hesaplanır.
Böylece birden çok Gunicorn işçisi aynı sonucu verir.
"""
import os
import platform
import random
import time
from contextlib import closing

from flask import Flask, jsonify, render_template, request

import cekirdek

APP_VERSION = "2.0.0"
ARACLAR = range(1, 11)   # 10 İHA: 1-10
LISTE_SINIRI = 20        # ekrandaki alarm listesi; alarm_sayisi her zaman toplamdır

app = Flask(__name__)
app.json.ensure_ascii = False  # Türkçe karakterler okunabilir kalsın


def ortam_adi():
    # Her ortamda farklı ayarlanır: APP_ENV=IaaS veya APP_ENV=PaaS
    return os.environ.get("APP_ENV", "yerel")


def simdi():
    return time.time()


def aktif_arizalar(db, t):
    """Son ARIZA_SURESI saniyedeki arızalar: {arac_id: kayıt}."""
    satirlar = db.execute(
        "SELECT id, arac_id, ariza_zamani, alarm_zamani FROM alarmlar WHERE ariza_zamani >= ?",
        (t - cekirdek.ARIZA_SURESI,))
    return {s["arac_id"]: s for s in satirlar}


def alarm_sayisi(db):
    return db.execute("SELECT COUNT(*) FROM alarmlar WHERE alarm_zamani IS NOT NULL").fetchone()[0]


def ariza_ekle(db, arac_id, t):
    """Arızayı kaydeder; araç zaten arızalıysa None döner.

    Kontrol ve ekleme tek SQL cümlesidir: iki işçi aynı anda çağırsa da tek kayıt oluşur.
    """
    with db:
        imlec = db.execute(
            "INSERT INTO alarmlar (arac_id, ariza_zamani) SELECT ?, ? WHERE NOT EXISTS "
            "(SELECT 1 FROM alarmlar WHERE arac_id = ? AND ariza_zamani >= ?)",
            (arac_id, t, arac_id, t - cekirdek.ARIZA_SURESI))
        return imlec.lastrowid if imlec.rowcount == 1 else None


@app.after_request
def onbellek_kapat(yanit):
    yanit.headers["Cache-Control"] = "no-store"
    return yanit


@app.get("/")
def index():
    return render_template("index.html", ortam=ortam_adi(), surum=APP_VERSION,
                           esik=int(cekirdek.ESIK))


@app.get("/api/durum")
def api_durum():
    t = simdi()
    with closing(cekirdek.baglan()) as db:
        arizalar = aktif_arizalar(db, t)
        araclar = []
        for arac_id in ARACLAR:
            ariza = arizalar.get(arac_id)
            derece = cekirdek.sicaklik(arac_id, t, ariza["ariza_zamani"] if ariza else None)
            if ariza and ariza["alarm_zamani"] is None and derece > cekirdek.ESIK:
                cekirdek.alarm_yaz(db, ariza["id"], t, derece)
            x, y = cekirdek.konum(arac_id, t)
            araclar.append({"id": arac_id, "x": round(x, 2), "y": round(y, 2),
                            "sicaklik": round(derece, 1), "arizali": ariza is not None})
        alarmlar = [
            {"id": s["id"], "arac_id": s["arac_id"], "sicaklik": round(s["sicaklik"], 1),
             "zaman": s["alarm_zamani"]}
            for s in db.execute("SELECT * FROM alarmlar WHERE alarm_zamani IS NOT NULL "
                                "ORDER BY alarm_zamani DESC, id DESC LIMIT ?", (LISTE_SINIRI,))]
        toplam = alarm_sayisi(db)
    return jsonify(ortam=ortam_adi(), araclar=araclar, alarmlar=alarmlar, alarm_sayisi=toplam)


@app.post("/api/ariza")
def api_ariza():
    """Gövde {"arac_id": 3}; gövde ya da arac_id yoksa rastgele sağlam bir araç seçilir."""
    govde = {}
    if request.get_data().strip():
        govde = request.get_json(force=True, silent=True)
        if not isinstance(govde, dict):
            return jsonify(error='Gövde JSON nesnesi olmalı. Örnek: {"arac_id": 3}'), 400
    arac_id = govde.get("arac_id")
    # type() kontrolü: JSON'daki true, Python'da 1 sayılmasın
    if arac_id is not None and (type(arac_id) is not int or arac_id not in ARACLAR):
        return jsonify(error=f"Geçersiz araç. 1-{len(ARACLAR)} arasında bir tam sayı verin."), 400

    t = simdi()
    with closing(cekirdek.baglan()) as db:
        if arac_id is not None:
            adaylar = [arac_id]
        else:
            arizalar = aktif_arizalar(db, t)
            adaylar = [a for a in ARACLAR if a not in arizalar]
            random.shuffle(adaylar)
        for aday in adaylar:
            kayit_id = ariza_ekle(db, aday, t)
            if kayit_id is not None:
                return jsonify(id=kayit_id, arac_id=aday, ariza_zamani=t), 201
    mesaj = f"İHA {arac_id} zaten arızalı." if arac_id is not None else "Bütün araçlar zaten arızalı."
    return jsonify(error=mesaj), 409


@app.get("/health")
def health():
    with closing(cekirdek.baglan()) as db:
        toplam = alarm_sayisi(db)
    return jsonify(status="ok", environment=ortam_adi(), version=APP_VERSION,
                   python=platform.python_version(), alarm_sayisi=toplam)


if __name__ == "__main__":
    # Yerel geliştirme için. Üretimde: gunicorn app:app
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
