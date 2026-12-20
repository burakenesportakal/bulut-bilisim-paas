"""PaaS slaytlarını üretir (Kişi 1 şablonunu kullanır): sunum/Kisi3_Slaytlar.pptx

Servis açılıp deney yapılınca gerçek değerlerle yeniden çalıştırın:

    pip install python-pptx
    python scripts/kisi3_slaytlar.py --url https://RENDER-ADRESI --dagitim "47 sn" --once 1 --sonra 0

docs/ekran/ altında şu dosyalar varsa slaytlara kendiliğinden girer:
    paas_filo_ortam.png    yeni servisin ayarları       (slayt 2)
    paas_filo_dagitim.png  yeni servisin dağıtım günlüğü (slayt 3)
    paas_once.png          yeniden başlatmadan önce      (slayt 4)
    paas_sonra.png         yeniden başlattıktan sonra    (slayt 4)
Verilmeyen değerler "bekleniyor" ya da "v1.0 ölçümü" olarak görünür.
"""
import argparse
import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Emu, Pt

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--url", help="yeni Render servisinin adresi")
ap.add_argument("--dagitim", help="yeni servisin ilk dağıtım süresi, ör. 47 sn")
ap.add_argument("--once", type=int, help="yeniden başlatmadan önceki alarm sayısı")
ap.add_argument("--sonra", type=int, help="yeniden başlattıktan sonraki alarm sayısı")
A = ap.parse_args()
if (A.once is None) != (A.sonra is None):
    ap.error("--once ve --sonra birlikte verilmeli")
if A.once == 0:
    ap.error("--once en az 1 olmalı: deney, yeniden başlatmadan önce alarm üretmeyi gerektirir")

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


def pic(s, path, x, y, w, h, bekleyen):
    """Görseli w x h alanına oranını koruyarak sığdırır; dosya yoksa bekleyen metnini yazar."""
    if not os.path.exists(path):
        box(s, x, y, w, h, LIGHT)
        return text(s, x + 150000, y + h // 2 - 130000, w - 300000, 300000, bekleyen, 14, GREY)
    gw, gh = Image.open(path).size
    oran = min(w / gw, h / gh)
    pw, ph = int(gw * oran), int(gh * oran)
    p = s.shapes.add_picture(path, Emu(x + (w - pw) // 2), Emu(y), Emu(pw), Emu(ph))
    p.line.color.rgb = GREY; p.line.width = Pt(0.75)
    return p


def panel(ad):
    """(dosya, not): yeni servisin görüntüsü yoksa önceki servisinki, açıkça etiketlenerek."""
    yeni = f"docs/ekran/paas_filo_{ad}.png"
    if os.path.exists(yeni):
        return yeni, ""
    return f"docs/ekran/paas_{ad}.png", " · önceki servis (v1.0)"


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
          "(09:00-09:45) Ben Burak. Aynı uygulamayı Render adlı bir PaaS hizmetinde yayımladım. Önce deneyi başlatıyorum: "
          "arızayı veriyorum, 10 saniye içinde alarm düşecek. Alarm sayısını aklınızda tutun. Şimdi Render panelinden "
          "servisi yeniden başlatıyorum. O açılırken Render'ı anlatayım.")
s.placeholders[101].text = "Burak · Render Web Service · Python 3.12 · Gunicorn"

# 2 Sağlayıcı ve hazır ortam
s = slide("CONTENT", "Sağlayıcı ve hazır çalışma ortamı",
          "(09:45-10:45) Sağlayıcı olarak Render'ı seçtim: ücretsiz plan, GitHub'dan otomatik dağıtım, HTTPS hazır. "
          "Ücretsiz planda 512 MB RAM ve 0.1 CPU var; uygulamamız tek bir hafif Flask süreci olduğu için yeterli. "
          "15 dakika istek gelmezse servis uyuyor. Deneyimiz için önemli sınır ise disk: ücretsiz planda yerel disk geçici. "
          "Python sürümünü .python-version dosyasıyla seçtik, kurulumu platform yaptı.")
table(s, 548640, 1463040, 5600000, [
    ["Özellik", "Seçim"],
    ["Sağlayıcı / hizmet", "Render · Web Service"],
    ["Plan ve kaynak", "Free · 512 MB RAM · 0.1 CPU"],
    ["Çalışma zamanı", "Python 3.12 + Gunicorn"],
    ["Dağıtım yöntemi", "GitHub · main2 · otomatik"],
    ["Bölge", "Frankfurt"],
    ["Maliyet / sınır", "0 TL · 15 dk boşta uyku"],
    ["Disk", "Geçici: yeniden başlatmada silinir"],
], [0.4, 0.6], 14)
gorsel, etiket = panel("ortam")
pic(s, gorsel, 6350000, 1463040, 5300000, 2600000, "Servis ayarları: ekran görüntüsü bekleniyor")
text(s, 6350000, 4150000, 5300000, 400000, "Render paneli: servis ayarları" + etiket, 13, GREY)
text(s, 548640, 5500000, 11064240, 400000,
     "Sunucu, işletim sistemi ve ağ ayarı yok: bunları platform yönetiyor.", 16, GREY)

# 3 Uyarlama ve yayımlama
sure = A.dagitim or "47 sn (v1.0 ölçümü)"
s = slide("CONTENT", "Uygulamayı uyarlama ve yayımlama",
          "(10:45-12:00) VM'deki commit'in aynısını kullandım, kodda değişiklik yok. Panelde depoyu bağladım; build komutuna "
          "pip install, start komutuna gunicorn yazdım. Portu platform $PORT ile veriyor. Ortam adını APP_ENV ile PaaS yaptım. "
          "DB_PATH vermedim, yani SQLite dosyası uygulama klasöründe, geçici diskte. "
          f"İlk dağıtım süresi: {sure}. Sağdaki görüntü gerçek dağıtım günlüğü.")
steps = [("1  Depoyu bağla", "GitHub · main2 dalı"),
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
      "Kod değişikliği: yok (VM ile aynı commit).",
      f"İlk dağıtım: {sure}",
      "Sonraki sürüm: git push → otomatik dağıtım."], 15, NAVY)
gorsel, etiket = panel("dagitim")
pic(s, gorsel, 6200000, 3300000, 5400000, 2600000, "Dağıtım günlüğü: ekran görüntüsü bekleniyor")
text(s, 6200000, 5960000, 5400000, 300000, "Render dağıtım günlüğü" + etiket, 13, GREY)

# 4 Canlı demo
if A.once is None:
    sonuc = ["Sonuç: bekleniyor"]
    anlatim = "[Deney yapılınca betiği --once ve --sonra ile yeniden çalıştırın; bu bölüm sonuca göre yazılır.]"
elif A.sonra == 0:
    sonuc = [f"Sonuç: {A.once} alarm → 0 alarm", "Kod aynı, disk geçici"]
    anlatim = (f"Yeniden başlatmadan önce {A.once} alarm vardı, şimdi liste boş. Kodda hata yok; ücretsiz planın diski "
               "geçici. Burada sunucu kurmadık, ama veriyi nerede saklayacağımızı ayrıca düşünmemiz gerekiyor. "
               "Ücretli planda kalıcı disk ya da yönetilen PostgreSQL bağlardık.")
else:
    sonuc = [f"Sonuç: {A.once} alarm → {A.sonra} alarm"]
    anlatim = (f"Yeniden başlatmadan önce {A.once} alarm vardı, şimdi {A.sonra}. Beklediğimiz gibi silinmedi; yine de "
               "Render ücretsiz planda yerel dosyaların kalıcılığına söz vermiyor, veriyi orada saklamazdık.")
s = slide("CONTENT", "Canlı demo: yeniden başlatınca alarm kalıyor mu?",
          "(12:00-14:00) Demoya dönüyorum ve sayfayı yeniliyorum. Aynı kod, aynı arıza. " + anlatim +
          " Yedek: docs/ekran/paas_once.png ve paas_sonra.png.")
box(s, 548640, 1463040, 5300000, 4500000, NAVY)
ACIK = RGBColor.from_string("8FB8B5")
text(s, 800000, 1650000, 4800000, 400000, "Erişim adresi", 16, ACIK, True)
text(s, 800000, 2050000, 4850000, 600000, A.url or "bekleniyor", 18, WHITE, True)
text(s, 800000, 2800000, 4800000, 400000, "Deney", 16, ACIK, True)
text(s, 800000, 3200000, 4800000, 1600000,
     ["1  Arıza enjekte et, alarmı bekle",
      "2  Alarm sayısını not et",
      "3  Render: Manual Deploy → Restart service",
      "4  Sayfayı yenile, sayıya yeniden bak"], 16, WHITE)
text(s, 800000, 4950000, 4800000, 900000, sonuc, 20, WHITE, True)
for y, ad, etiket in ((1463040, "once", "Önce"), (3763040, "sonra", "Sonra")):
    text(s, 6126480, y, 700000, 300000, etiket, 16, TEAL, True)
    pic(s, f"docs/ekran/paas_{ad}.png", 6850000, y, 4750000, 2200000, f"paas_{ad}.png bekleniyor")

# 5 Otomatik dağıtım ve hazır özellikler
s = slide("CONTENT", "Platformun bizim yerimize yaptıkları",
          "(14:00-14:30) Depoya push yapınca Render bunu görüyor ve yeni dağıtımı kendiliğinden başlatıyor. Panelde Deploys "
          "geçmişinden gösteriyorum; canlı push yapmıyorum. Önceki serviste push ile başlayan dağıtımlar 29 ve 40 saniye "
          "sürdü. Logs, Metrics ve Environment da hazır geliyor. Uyku modu ise ücretsiz planın bedeli: 15 dakika istek "
          "gelmezse ilk istek 50 saniye veya daha fazla gecikebiliyor.")
box(s, 548640, 1463040, 5300000, 4300000, NAVY)
text(s, 800000, 1650000, 4800000, 400000, "git push → otomatik dağıtım", 18, ACIK, True)
text(s, 800000, 2250000, 4800000, 3300000,
     ["1  Depoya commit push edilir",
      "2  Render yeni dağıtımı başlatır",
      "3  Logs: build → start → live",
      "4  Aynı adres yeni sürümü sunar",
      "",
      "IaaS'ta karşılığı: gonder.sh'yi elle",
      "çalıştırmak (SSH ile kopyala, kur,",
      "servisi yeniden başlat)"], 16, WHITE)
feats = [("Logs", "Günlükler panelde hazır"), ("Metrics", "CPU / bellek grafiği"),
         ("Deploys", "Geçmiş ve geri alma"), ("Environment", "APP_ENV değişkeni"),
         ("Health check", "/health'i platform izler"), ("Uyku modu", "15 dk boşta → ilk istek 50+ sn")]
for i, (h, d) in enumerate(feats):
    x = 6126480 + (i % 2) * 2800000
    y = 1463040 + (i // 2) * 1450000
    box(s, x, y, 2680000, 1330000, LIGHT)
    text(s, x + 180000, y + 150000, 2350000, 400000, h, 18, TEAL, True)
    text(s, x + 180000, y + 650000, 2350000, 600000, d, 14, NAVY)

# 6 Karşılaştırma girdisi
s = slide("CONTENT", "IaaS'ta elle kurduğumuz, PaaS'ta platform sağladı",
          "(14:30-15:00) IaaS'ta VM, Python, Gunicorn servisi, Nginx ve güvenlik duvarını biz kurduk; PaaS'ta bunları platform "
          "üstlendi. Son satır istisna: VM'deki kalıcı klasörün ücretsiz planda karşılığı yok, veriyi ayrıca çözmemiz "
          "gerekiyor. Sözü Selim'e bırakıyorum.")
table(s, 548640, 1417320, 11064240, [
    ["IaaS'ta elle", "PaaS'ta nasıl sağlandı"],
    ["VM ve disk oluşturma", "Plan seçimi yeterli"],
    ["apt ile Python ve venv kurulumu", "Sürüm dosyayla seçilir, platform kurar"],
    ["Kodu SSH ile gönderme + pip install", "Platform depoyu çeker, build komutunu çalıştırır"],
    ["systemd ile sürekli çalışma", "Platform süreci izler ve yeniden başlatır"],
    ["Güvenlik duvarı, Nginx", "Ağ erişimi ve HTTPS otomatik"],
    ["journalctl ile günlükler", "Panelde Logs sekmesi"],
    ["gonder.sh ile yeni sürüm", "git push → otomatik dağıtım"],
    ["/var/lib/sure kalıcı klasörü", "Ücretsiz planda kalıcı disk yok"],
], [0.45, 0.55], 15)

for lay in prs.slide_layouts:  # alt bilgi Kişi 1'e özel kalmasın
    for sh in lay.shapes:
        if sh.has_text_frame and "Kişi 1" in sh.text_frame.text:
            for r in sh.text_frame.paragraphs[0].runs:
                r.text = r.text.replace("· Kişi 1", "· PaaS (Kişi 3)")
prs.save("sunum/Kisi3_Slaytlar.pptx")
print("sunum/Kisi3_Slaytlar.pptx", len(prs.slides._sldIdLst), "slayt")
