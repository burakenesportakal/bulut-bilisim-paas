"""Kişi 1 - Görev 5: Aynı örnek girişleri bir veya daha fazla adreste test eder.

Kullanım:
    python scripts/smoke_test.py http://127.0.0.1:8000 https://iaas-adresi https://paas-adresi
Yalnızca Python standart kütüphanesini kullanır; ek kurulum gerekmez.
Çıktıyı Markdown tablosu olarak verir (docs/ altına kopyalanabilir).
"""
import json
import sys
import time
import urllib.error
import urllib.request

CASES = [
    # (yol, beklenen HTTP kodu, beklenen JSON alanları)
    ("/health", 200, {"status": "ok"}),
    ("/api/convert?minutes=0", 200, {"hours": 0, "minutes": 0}),
    ("/api/convert?minutes=59", 200, {"hours": 0, "minutes": 59}),
    ("/api/convert?minutes=60", 200, {"hours": 1, "minutes": 0}),
    ("/api/convert?minutes=90", 200, {"hours": 1, "minutes": 30}),
    ("/api/convert?minutes=1440", 200, {"hours": 24, "minutes": 0}),
    ("/api/convert?minutes=-10", 400, {}),
    ("/api/convert?minutes=abc", 400, {}),
    ("/?minutes=90", 200, None),  # HTML: "1 saat 30 dakika" içermeli
]


def fetch(url):
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            code, body = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        code, body = e.code, e.read().decode()
    return code, body, (time.perf_counter() - start) * 1000


def check(base):
    rows, ok_count = [], 0
    for path, exp_code, exp_fields in CASES:
        try:
            code, body, ms = fetch(base.rstrip("/") + path)
            ok = code == exp_code
            if ok and exp_fields:
                data = json.loads(body)
                ok = all(data.get(k) == v for k, v in exp_fields.items())
            if ok and exp_fields is None:
                ok = "1 saat 30 dakika" in body
            if ok and exp_code == 400:
                ok = "error" in body or "hata" in body
            shown = body.strip().replace("\n", " ")[:70] if exp_fields is not None else "HTML: 1 saat 30 dakika"
        except Exception as exc:  # bağlantı hatası vb.
            code, ms, ok, shown = "-", 0, False, f"HATA: {exc}"
        ok_count += ok
        rows.append(f"| `{path}` | {exp_code} | {code} | {ms:.0f} ms | {'✅' if ok else '❌'} | `{shown}` |")
    return rows, ok_count


def main(urls):
    if not urls:
        print(__doc__)
        return 2
    failed = False
    for base in urls:
        rows, ok = check(base)
        print(f"\n### {base}  ({ok}/{len(CASES)} başarılı, {time.strftime('%Y-%m-%d %H:%M')})\n")
        print("| İstek | Beklenen | Gelen | Süre | Sonuç | Yanıt |")
        print("|---|---|---|---|---|---|")
        print("\n".join(rows))
        failed |= ok != len(CASES)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
