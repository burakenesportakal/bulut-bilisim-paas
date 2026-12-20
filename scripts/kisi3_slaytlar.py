"""Kişi 3 PaaS slaytlarını üretir (Kişi 1 şablonunu kullanır).
Kullanım: python scripts/kisi3_slaytlar.py [PAAS_URL]
Çıktı: sunum/Kisi3_Slaytlar.pptx
"""
import sys
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Emu, Pt

URL = sys.argv[1] if len(sys.argv) > 1 else "https://calisma-suresi-paas.onrender.com"
NAVY, TEAL, ORANGE, LIGHT, GREY = (RGBColor.from_string(c) for c in
                                  ("1B2A3A", "136B67", "E07A3F", "E6F2F1", "5A6B7A"))
WHITE = RGBColor(255, 255, 255)

prs = Presentation("sunum/Kisi1_Slaytlar.pptx")
ids = prs.slides._sldIdLst
for sid in list(ids):
    prs.part.drop_rel(sid.rId)
    ids.remove(sid)
L = {l.name: l for l in prs.slide_layouts}


def box(s, x, y, w, h, fill, line=None):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    sh.adjustments[0] = 0.05
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line: sh.line.color.rgb = line
    else: sh.line.fill.background()
    return sh


def text(s, x, y, w, h, lines, size=16, color=NAVY, bold=False, font="Calibri"):
    tb = s.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame; tf.word_wrap = True
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    for i, ln in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = ln
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = font
        p.space_after = Pt(4)
    return tb


def pic(s, path, x, y, w):
    import os
    if not os.path.exists(path):
        return text(s, x, y, w, 400000, f"[Ekran görüntüsü: {path}]", 14, GREY)
    p = s.shapes.add_picture(path, Emu(x), Emu(y), width=Emu(w))
    p.line.color.rgb = GREY; p.line.width = Pt(0.75)
    return p


def slide(layout, title, notes):
    s = prs.slides.add_slide(L[layout])
    s.placeholders[100].text = title
    s.notes_slide.notes_text_frame.text = notes
    return s


def table(s, x, y, w, rows, widths, size=13):
    t = s.shapes.add_table(len(rows), len(rows[0]), Emu(x), Emu(y), Emu(w), Emu(420000 * len(rows))).table
    for j, cw in enumerate(widths):
        t.columns[j].width = Emu(int(w * cw))
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = val
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size); r.font.name = "Calibri"
                    r.font.bold = i == 0 or j == 0
                    r.font.color.rgb = WHITE if i == 0 else NAVY
            c.fill.solid(); c.fill.fore_color.rgb = TEAL if i == 0 else (LIGHT if i % 2 else WHITE)


# 1 Bölüm başlığı
s = slide("DARK", "PaaS: yönetilen platform üzerinde yayın",
          "(09:00-09:20) Ben [Kişi 3]. Aynı uygulamayı şimdi Render adlı bir PaaS hizmetine yayımladım. "
          "Burada sunucu, işletim sistemi veya servis yönetmedim; yalnızca kodu ve iki komutu verdim.")
s.placeholders[101].text = "Kişi 3 · Render Web Service · Python 3.12 · Gunicorn"

# 2 Sağlayıcı ve hazır ortam
s = slide("CONTENT", "Sağlayıcı ve hazır çalışma ortamı",
          "(09:20-10:20) Sağlayıcı olarak Render'ı seçtim: ücretsiz plan, GitHub'dan otomatik dağıtım, HTTPS hazır. "
          "Ücretsiz planda 512 MB RAM ve 0.1 CPU var, 15 dakika trafik yoksa uyuyor. Uygulama veritabanı kullanmadığı için "
          "bu sınırlar yeterli. Çalışma zamanı Python 3.12; sürümü ortam değişkeniyle seçiyoruz, kurulumu platform yapıyor.")
table(s, 548640, 1463040, 5600000, [
    ["Özellik", "Seçim"],
    ["Sağlayıcı / hizmet", "Render · Web Service"],
    ["Plan ve kaynak", "Free · 512 MB RAM · 0.1 CPU"],
    ["Çalışma zamanı", "Python 3.12 + Gunicorn"],
    ["Dağıtım yöntemi", "GitHub · main · otomatik"],
    ["Bölge", "Frankfurt"],
    ["Maliyet / sınır", "0 TL · 15 dk boşta uyku"],
], [0.4, 0.6], 14)
pic(s, "docs/ekran/paas_ortam.png", 6350000, 1463040, 5300000)
text(s, 6350000, 4120000, 5300000, 400000, "Render paneli: servis ayarları (gerçek ekran görüntüsü)", 13, GREY)
text(s, 548640, 5500000, 11064240, 400000, "Disk, işletim sistemi ve ağ ayarı yok: bunları platform yönetiyor.", 16, GREY)

# 3 Uyarlama ve yayımlama
s = slide("CONTENT", "Uygulamayı uyarlama ve yayımlama",
          "(10:20-11:30) Kod hiç değişmedi, v1.0 aynen kullanıldı. Panelde depoyu bağladım, build komutuna pip install, "
          "start komutuna gunicorn yazdım. Port'u platform $PORT ile veriyor, kodumuz zaten oradan okuyor. "
          "Create dedikten sonra loglarda build ve yayın adımlarını izledim; yaklaşık 47 saniyede adres hazırdı (Render panelindeki Deploys geçmişinde Blueprint dağıtımı 46,7 sn). "
          "Sağ alttaki görüntü gerçek dağıtım günlüğü: gunicorn başladı, 'Your service is live'.")
steps = [("1  Depoyu bağla", "GitHub · main dalı"),
         ("2  Komutları gir", "build: pip install -r requirements.txt"),
         ("3  Ortam değişkeni", "APP_ENV=PaaS · Python 3.12 (.python-version)"),
         ("4  Yayımla", "Platform kurar, başlatır, HTTPS verir")]
for i, (h, d) in enumerate(steps):
    x = 548640 + i * 2800000
    box(s, x, 1400000, 2600000, 1650000, TEAL if i % 2 == 0 else NAVY)
    text(s, x + 200000, 1550000, 2200000, 400000, h, 18, WHITE, True)
    text(s, x + 200000, 2050000, 2200000, 900000, d, 14, WHITE)
box(s, 548640, 3300000, 5400000, 2600000, LIGHT)
text(s, 780000, 3450000, 4950000, 2400000,
     ["Start command:", "gunicorn app:app --bind 0.0.0.0:$PORT", "",
      "Kod değişikliği: yok (aynı v1.0).",
      "Eklenen tek dosya: render.yaml (New → Blueprint → Apply).",
      "Sonraki sürüm: git push → otomatik dağıtım."], 15, NAVY)
pic(s, "docs/ekran/paas_dagitim.png", 6200000, 3300000, 5400000)

# 4 Canlı demo
s = slide("CONTENT", "Canlı demo: PaaS adresinde çalışan uygulama",
          "(11:30-12:40) Adresi açıyorum. 90 yazıp hesapla: 1 saat 30 dakika. Şimdi /api/convert?minutes=90 ve /health. "
          "Health yanıtında environment alanı PaaS görünüyor. Negatif girişte anlaşılır hata dönüyor. "
          "Yedek olarak ekran görüntüleri hazır (docs/ekran/paas_*.png).")
box(s, 548640, 1463040, 5300000, 4300000, NAVY)
text(s, 800000, 1650000, 4800000, 400000, "Erişim adresi", 16, RGBColor.from_string("8FB8B5"), True)
text(s, 800000, 2100000, 4800000, 800000, URL, 20, WHITE, True)
text(s, 800000, 3100000, 4800000, 2400000,
     ["/  → form ve sonuç",
      "/api/convert?minutes=90",
      '  → {"hours": 1, "minutes": 30}',
      "/health  → status: ok, environment: PaaS",
      "/api/convert?minutes=-10  → 400 hata"], 14, WHITE, font="Consolas")
box(s, 6126480, 1463040, 5486400, 4300000, WHITE, GREY)
import os
from PIL import Image
if os.path.exists("docs/ekran/paas_90dk.png"):
    Image.open("docs/ekran/paas_90dk.png").crop((230, 150, 870, 550)).save("docs/ekran/_paas_90dk_kirpik.png")
    s.shapes.add_picture("docs/ekran/_paas_90dk_kirpik.png", Emu(6200000), Emu(1700000), width=Emu(5300000))
else:
    text(s, 6400000, 3300000, 5000000, 800000,
         "[Ekran görüntüsü: docs/ekran/paas_90dk.png]", 16, GREY)

# 5 Otomatik dağıtım ve hazır özellikler
s = slide("CONTENT", "Platformun bizim yerimize yaptıkları",
          "(12:40-14:10) Burada canlı gösteriyorum: depoya küçük bir değişiklik push ediyorum. Render bunu görüyor ve kendiliğinden "
          "yeni dağıtım başlatıyor; SSH, git pull, restart yok. Panelde Logs, Metrics, Deploys ve Environment hazır geliyor. "
          "Bir de gerçek bulgu: ücretsiz planda 15 dakika boşta kalınca servis uyuyor; Render uyarısına göre ilk istek 50 saniye veya daha fazla gecikebiliyor. "
          "Panelde Deploys sekmesinde görülüyor: ilk dağıtım 46,7 saniye, push ile kendiliğinden başlayan sonrakiler 29 ve 40 saniye sürdü.")
box(s, 548640, 1463040, 5300000, 4300000, NAVY)
text(s, 800000, 1650000, 4800000, 400000, "Canlı: git push → otomatik dağıtım", 18, RGBColor.from_string("8FB8B5"), True)
text(s, 800000, 2250000, 4800000, 3300000,
     ["1  Depoya küçük bir commit push et",
      "2  Render: Events → yeni dağıtım başlar",
      "3  Logs: build → start → live",
      "4  Aynı adres yeni sürümü sunar",
      "",
      "IaaS'ta karşılığı: SSH → git pull →",
      "systemctl restart"], 16, WHITE)
feats = [("Logs", "Günlükler panelde hazır"), ("Metrics", "CPU / bellek grafiği"),
         ("Deploys", "Geçmiş ve geri alma"), ("Environment", "APP_ENV değişkeni"),
         ("Health check", "/health'i platform izler"), ("Uyku modu", "Free: 15 dk boşta → ilk istek 50+ sn")]
for i, (h, d) in enumerate(feats):
    x = 6126480 + (i % 2) * 2800000
    y = 1463040 + (i // 2) * 1450000
    box(s, x, y, 2680000, 1330000, LIGHT)
    text(s, x + 180000, y + 150000, 2350000, 400000, h, 18, TEAL, True)
    text(s, x + 180000, y + 650000, 2350000, 600000, d, 14, NAVY)

# 6 Karşılaştırma girdisi
s = slide("CONTENT", "IaaS'ta elle kurduğumuz, PaaS'ta platform sağladı",
          "(14:10-15:00) Bu tablo karşılaştırmanın özeti. IaaS'ta VM, Python, Gunicorn, systemd ve HTTPS'i biz kurduk; "
          "PaaS'ta bunların çoğunu platform üstlendi. Biz kodu ve başlangıç komutunu verdik. Karşılığında işletim "
          "sistemine erişim yok ve ücretsiz planda uyku modu var. Sözü [Kişi 1]e bırakıyorum.")
table(s, 548640, 1417320, 11064240, [
    ["IaaS'ta elle", "PaaS'ta nasıl sağlandı"],
    ["VM ve disk oluşturma", "Plan seçimi; disk görünmez"],
    ["apt ile Python, venv, Git kurulumu", "Sürüm dosyayla seçilir, platform kurar"],
    ["git clone + pip install", "Platform depoyu çeker, build komutunu çalıştırır"],
    ["systemd ile sürekli çalışma", "Platform süreci izler ve yeniden başlatır"],
    ["Güvenlik grubu, Nginx, Let's Encrypt", "HTTPS ve ağ erişimi otomatik"],
    ["journalctl ile günlükler", "Panelde Logs sekmesi"],
    ["SSH → git pull → restart", "git push → otomatik dağıtım"],
], [0.45, 0.55], 15)

for lay in prs.slide_layouts:  # alt bilgi Kişi 1'e özel kalmasın
    for sh in lay.shapes:
        if sh.has_text_frame and "Kişi 1" in sh.text_frame.text:
            for r in sh.text_frame.paragraphs[0].runs:
                r.text = r.text.replace("· Kişi 1", "· PaaS (Kişi 3)")
prs.save("sunum/Kisi3_Slaytlar.pptx")
print("sunum/Kisi3_Slaytlar.pptx", len(prs.slides._sldIdLst), "slayt")
