"""Çalışan bir veya daha fazla adresi uçtan uca test eder (gerçek bir arıza enjekte eder).

Kullanım:
    python scripts/smoke_test.py http://34.116.186.148 https://RENDER-ADRESI
Yalnızca Python standart kütüphanesini kullanır. Adresler aynı anda test edilir (~15 sn);
uyuyan Render servisinin uyanması bunun üstüne bir dakika kadar ekleyebilir.
Çıktı Markdown tablosudur (docs/TEST_SONUCLARI.md altına kopyalanabilir).
"""
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

SURUM = "2.0.0"
ALARM_SINIRI = 12  # sn; plan 7-10 sn öngörüyor


def iste(url, govde=None, timeout=20):
    """(HTTP kodu, gövde, ms) döner. govde verilirse POST gönderir."""
    veri = None if govde is None else json.dumps(govde).encode()
    istek = urllib.request.Request(url, data=veri, headers={"Content-Type": "application/json"})
    basla = time.perf_counter()
    try:
        with urllib.request.urlopen(istek, timeout=timeout) as r:
            kod, metin = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        kod, metin = e.code, e.read().decode()
    return kod, metin, (time.perf_counter() - basla) * 1000


def test_et(adres):
    """Bir adresteki bütün kontrolleri sırayla yapar: [(ad, beklenen, gelen, ms, başarılı)]."""
    kok = adres.rstrip("/")
    sonuc = []
    arac = {}  # enjekte edilen araç ve arıza zamanı

    def kontrol(ad, beklenen, islev):
        try:
            tamam, gelen, ms = islev()
        except Exception as exc:  # bağlantı hatası, beklenmeyen yanıt vb.
            tamam, gelen, ms = False, f"HATA: {type(exc).__name__}: {exc}", 0
        sonuc.append((ad, beklenen, gelen, ms, tamam))

    def health():
        kod, metin, ms = iste(kok + "/health", timeout=90)  # uyuyan servis uyanabilsin
        v = json.loads(metin)
        return (kod == 200 and v["status"] == "ok" and v["version"] == SURUM,
                f"{kod}, {v['environment']}, {v['version']}, Python {v.get('python')}", ms)

    def sayfa():
        kod, metin, ms = iste(kok + "/")
        return kod == 200 and "Arıza enjekte et" in metin, f"{kod}, {len(metin)} karakter", ms

    def durum():
        kod, metin, ms = iste(kok + "/api/durum")
        araclar = json.loads(metin)["araclar"]
        icinde = all(0 <= a["x"] <= 100 and 0 <= a["y"] <= 100 for a in araclar)
        return (kod == 200 and len(araclar) == 10 and icinde,
                f"{kod}, {len(araclar)} araç, koordinatlar {'0-100' if icinde else 'DIŞARIDA'}", ms)

    def gecersiz():
        kod, _, ms = iste(kok + "/api/ariza", {"arac_id": 99})
        return kod == 400, str(kod), ms

    def ariza():
        kod, metin, ms = iste(kok + "/api/ariza", {})
        if kod == 201:
            arac.update(json.loads(metin))
        return kod == 201, f"{kod}, İHA {arac.get('arac_id', '-')}", ms

    def ikinci():
        kod, _, ms = iste(kok + "/api/ariza", {"arac_id": arac["arac_id"]})
        return kod == 409, str(kod), ms

    def alarm():
        basla = time.monotonic()
        ilk = None
        # Alarm düştükten sonra 3 sn daha sorulur: ikinci kez yazılmadığı da görülsün.
        while True:
            gecen = time.monotonic() - (ilk or basla)
            if gecen > (3 if ilk else ALARM_SINIRI + 1):
                break
            v = json.loads(iste(kok + "/api/durum")[1])
            bulunan = [a for a in v["alarmlar"]
                       if a["arac_id"] == arac["arac_id"] and a["zaman"] >= arac["ariza_zamani"]]
            if bulunan and ilk is None:
                ilk = time.monotonic()
            time.sleep(1)
        if ilk is None:
            return False, f"{ALARM_SINIRI} sn içinde alarm yok", 0
        # Süre sunucu saatiyle ölçülür; iki saat arasındaki fark sonucu etkilemez.
        sure = bulunan[0]["zaman"] - arac["ariza_zamani"]
        return (len(bulunan) == 1 and sure <= ALARM_SINIRI,
                f"{len(bulunan)} alarm, {sure:.1f} sn, {bulunan[0]['sicaklik']} °C", sure * 1000)

    kontrol("GET /health", f"200, ok, {SURUM}", health)
    kontrol("GET /", "200, sayfa açılır", sayfa)
    kontrol("GET /api/durum", "200, 10 araç, 0-100", durum)
    kontrol("POST /api/ariza (araç 99)", "400", gecersiz)
    kontrol("POST /api/ariza (rastgele)", "201", ariza)
    kontrol("POST /api/ariza (aynı araç)", "409", ikinci)
    kontrol("Arıza sonrası alarm", f"{ALARM_SINIRI} sn içinde tek alarm", alarm)
    return sonuc


def main(adresler):
    if not adresler:
        print(__doc__)
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolu
    with ThreadPoolExecutor(len(adresler)) as havuz:
        sonuclar = list(havuz.map(test_et, adresler))
    hepsi = True
    for adres, sonuc in zip(adresler, sonuclar):
        gecen = sum(s[4] for s in sonuc)
        hepsi &= gecen == len(sonuc)
        print(f"\n### {adres}  ({gecen}/{len(sonuc)} başarılı, {time.strftime('%Y-%m-%d %H:%M')})\n")
        print("| Kontrol | Beklenen | Gelen | Süre | Sonuç |")
        print("|---|---|---|---|---|")
        for ad, beklenen, gelen, ms, tamam in sonuc:
            print(f"| `{ad}` | {beklenen} | {gelen} | {ms:.0f} ms | {'✅' if tamam else '❌'} |")
    return 0 if hepsi else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
