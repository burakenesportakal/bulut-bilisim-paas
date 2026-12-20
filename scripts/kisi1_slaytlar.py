"""Kişi 1 (Selim) slaytlarını Filo İzleme içeriğiyle günceller: sunum/Kisi1_Slaytlar.pptx

7 slaydın sayısı ve sırası korunur; scripts/sunum_birlestir.py buna göre çalışır.
Betik tekrar çalıştırılabilir. İki ortam kurulunca gerçek sonuçlarla yeniden çalıştırın:

    pip install python-pptx
    python scripts/kisi1_slaytlar.py --iaas-test 7/7 --paas-test 7/7 \\
        --paas-url https://RENDER-ADRESI \\
        --iaas-kurulum "~3 dk" --iaas-surum "12 sn" --paas-kurulum "47 sn" --paas-surum "35 sn"

Verilmeyen sonuçlar slaytta "bekleniyor", verilmeyen süreler "v1.0 ölçümü" olarak görünür.
Konuşma notları da yazılır; aynı metin sunum/SUNUM_METNI.md dosyasına kaydedilir.
"""
import argparse
import copy

from pptx import Presentation
from pptx.util import Inches

DOSYA = "sunum/Kisi1_Slaytlar.pptx"
EKRAN = "docs/ekran/yerel_filo.png"

BASLIKLAR = [
    "Filo İzleme: aynı uygulama, iki bulut modeli",
    "On İHA'yı izler, aşırı ısınanı kaydeder",
    "Tek Git deposu, iki dağıtım yolu",
    "Aynı testler: yerelde ve iki bulutta",
    "Kim neyi yönetti?",
    "Kurulum, dağıtım ve bakım",
    "Kontrol sizdeyse sorumluluk da sizde",
]

NOTLAR = [
    "(00:00-00:30) Merhaba, biz Selim, Yunus ve Burak. On İHA'yı izleyen bir uygulama yaptık. Motor sıcaklığı "
    "90 dereceyi geçen araç için alarm kaydediyor. Aynı kodu iki bulut modelinde çalıştırdık ve aynı deneyi "
    "yaptık: servisi yeniden başlatınca alarm kayıtlarına ne oluyor?",

    "(00:30-01:30) Solda harita, sağda alarm listesi var. Arıza enjekte et düğmesine basınca bir aracın motoru "
    "saniyede 3 derece ısınıyor, 7-10 saniyede 90 dereceyi geçiyor ve alarm veritabanına bir kez yazılıyor. "
    "60 saniye sonra motor normale dönüyor ama alarm kaydı kalıyor. Veriler simülasyon; amacımız telemetri "
    "üretmek değil, iki bulut modelini aynı yükle karşılaştırmak.",

    "(01:30-03:00) Tek bir Git deposu var. Yunus bu kodu Google Cloud'da bir sanal makineye kurdu, Burak aynı "
    "commit'i Render'a bağladı. Kodda ortam için değişiklik yok; ortam adı ve veritabanı yolu ortam "
    "değişkenlerinden okunuyor. Alarmlar ikisinde de SQLite dosyasında. Fark, dosyanın durduğu diskte: VM'de "
    "kalıcı disk, Render'ın ücretsiz planında geçici disk. VM'de iki Gunicorn işçisi çalıştığı için bellekte "
    "durum tutmadık; konum ve sıcaklık saatten, arızalar veritabanından geliyor. Şimdi söz Yunus'ta.",

    "(15:00-15:30) Uygulamayı 18 birim testiyle denedik. Canlı test betiği her iki adrese aynı 7 kontrolü "
    "uyguluyor: sağlık, sayfa, 10 araç, geçersiz araç, arıza, ikinci arıza ve 12 saniye içinde tek alarm. "
    "Yani uygulama iki ortamda da aynı davranıyor. Yeniden başlatmadaki fark koddan değil, diskten geliyor.",

    "(15:30-16:30) Donanım her iki modelde de sağlayıcının. IaaS'ta sanal makineden HTTPS'e kadar her şey "
    "bizdeydi. PaaS'ta bunları platform üstlendi. Ama son iki satıra bakın: uygulama kodu ve verinin "
    "kalıcılığı iki modelde de bizim sorumluluğumuz. VM'de kalıcı klasörü biz ayarladık; Render'da ücretsiz "
    "planın diski geçici olduğu için veriyi nerede saklayacağımızı ayrıca düşünmemiz gerekiyor.",

    "(16:30-17:15) Süreleri slayttan okuyun. VM'de kurulum için makineyi açıp betiği çalıştırdık; yeni sürüm "
    "tek komut ama elle. Render'da depoyu bağladık; yeni sürüm git push ile kendiliğinden yayımlanıyor. Bakım "
    "IaaS'ta bizde, PaaS'ta platformda. PaaS'ın bedeli geçici disk, uyku modu ve daha az esneklik.",

    "(17:15-18:00) IaaS'ta kontrol ve sorumluluk bizde. PaaS'ta yayın çok daha kolay, ama platformun "
    "kurallarına göre tasarlamak gerekiyor. Gerçek bir projede PaaS ile yönetilen bir veritabanı kullanırdık. "
    "Dinlediğiniz için teşekkürler, sorularınızı alabiliriz.",
]


def yaz(sekil, *satirlar):
    """Paragrafları yazar; biçim mevcut paragraflardan alınır (yetmezse son ikisi sırayla tekrarlanır)."""
    govde = sekil.text_frame._txBody
    eski = list(govde.p_lst)
    for i, satir in enumerate(satirlar):
        kaynak = eski[i] if i < len(eski) else eski[max(0, len(eski) - 2 + (i - len(eski)) % 2)]
        p = copy.deepcopy(kaynak)
        p.r_lst[0].t.text = satir
        for fazla in p.r_lst[1:]:
            p.remove(fazla)
        govde.append(p)
    for p in eski:
        govde.remove(p)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--iaas-url", default="http://34.116.186.148")
    a.add_argument("--paas-url", default="bekleniyor")
    a.add_argument("--iaas-test", help="ör. 7/7")
    a.add_argument("--paas-test", help="ör. 7/7")
    a.add_argument("--iaas-kurulum", help="v2.0.0 ile ölçülen süre")
    a.add_argument("--iaas-surum", help="v2.0.0 ile ölçülen süre")
    a.add_argument("--paas-kurulum", help="v2.0.0 ile ölçülen süre")
    a.add_argument("--paas-surum", help="v2.0.0 ile ölçülen süre")
    a.add_argument("--ekip", default="Selim · Yunus · Burak")
    s = a.parse_args()

    sunu = Presentation(DOSYA)
    slaytlar = list(sunu.slides)
    assert len(slaytlar) == 7, "7 slayt bekleniyordu"
    ad = [{sh.name: sh for sh in sl.shapes} for sl in slaytlar]
    for sl, baslik, notu in zip(slaytlar, BASLIKLAR, NOTLAR):
        yaz(sl.placeholders[100], baslik)
        sl.notes_slide.notes_text_frame.text = notu

    # 1 Kapak: başlık iki satır
    yaz(slaytlar[0].placeholders[100], "Filo İzleme", "Aynı uygulama, iki bulut modeli")
    yaz(slaytlar[0].placeholders[101], "IaaS: Google Cloud VM · PaaS: Render", f"Ekip: {s.ekip}")

    # 2 Uygulama
    n = ad[1]
    yaz(n["Text 2"], "Dört adım")
    yaz(n["Text 3"], "İzle: 10 araç haritada hareket eder", "Arıza enjekte et: bir motor ısınmaya başlar",
        "Sıcaklık artar: saniyede 3 °C", "Alarm kaydedilir: 90 °C geçilince bir kez")
    yaz(n["Text 4"], "90°")
    yaz(n["Text 5"], "alarm eşiği (°C)")
    yaz(n["Text 7"], "1 kayıt")
    yaz(n["Text 8"], "SQLite veritabanında")
    yaz(n["Text 9"], "Python + Flask · SQLite · dış harita servisi yok")
    resim = n["Image 0"]
    _, rid = resim.part.get_or_add_image_part(EKRAN)
    resim._element.blipFill.blip.rEmbed = rid
    resim._element.nvPicPr.cNvPr.set("descr", "Filo İzleme ekranı: haritada araçlar, sağda alarm listesi")

    # 3 Mimari
    n = ad[2]
    yaz(n["Text 3"], "app.py · cekirdek.py", "index.html", "Sürüm: v2.0.0")
    yaz(n["Text 7"], "IaaS: Google Cloud VM")
    yaz(n["Text 8"], "Debian 13 · Nginx", "Gunicorn (2 işçi) + systemd", "SQLite → kalıcı disk")
    yaz(n["Text 10"], "PaaS: Render")
    yaz(n["Text 11"], "Yönetilen web hizmeti", "Gunicorn ($PORT)", "SQLite → geçici disk")
    yaz(n["Text 13"], "İki adreste aynı uç noktalar")
    yaz(n["Text 14"], "/", "harita ve alarm listesi", "/api/durum", "araçlar ve alarmlar",
        "POST /api/ariza", "arıza enjekte eder", "/health", "sürüm, ortam, alarm sayısı")
    yaz(n["Text 15"], "Kod iki ortam için değiştirilmedi; farkı ortam ayarları ve disk yaratıyor.")

    # 4 Testler
    n = ad[3]
    yaz(n["Text 2"], "18/18")
    yaz(n["Text 3"], "birim ve API testi (yerel)")
    for sayi, etiket, sonuc, ortam in (("Text 5", "Text 6", s.iaas_test, "IaaS"),
                                       ("Text 8", "Text 9", s.paas_test, "PaaS")):
        yaz(n[sayi], sonuc or "–")
        yaz(n[etiket], f"{ortam} adresinde canlı test" + ("" if sonuc else ": bekleniyor"))
    tablo = n["Table 0"].table
    for r, satir in enumerate((
            ("Kontrol", "Beklenen", "Kontrol", "Beklenen"),
            ("/health", "200, version 2.0.0", "Araç 99", "HTTP 400"),
            ("/api/durum", "10 araç, konum 0-100", "Rastgele arıza", "HTTP 201"),
            ("Ana sayfa", "HTTP 200", "Aynı araca 2. arıza", "HTTP 409"))):
        for c, metin in enumerate(satir):
            yaz(tablo.cell(r, c), metin)
    yaz(n["Text 10"], "7. kontrol: arızadan sonra 12 saniye içinde tek alarm. Araç: scripts/smoke_test.py")

    # 5 Kim neyi yönetti: "Veri kalıcılığı" satırı bir kez eklenir
    n = ad[4]
    tablo = n["Table 0"].table
    if not any(r.cells[0].text == "Veri kalıcılığı" for r in tablo.rows):
        son = tablo._tbl.tr_lst[-1]
        son.addprevious(copy.deepcopy(son))
        satir = tablo.rows[len(tablo.rows) - 2]
        yaz(satir.cells[0], "Veri kalıcılığı")
        yaz(satir.cells[1], "Ekip (kalıcı klasör)")
        yaz(satir.cells[2], "Ekip (ücretsiz planda disk geçici)")
    for r in tablo.rows:
        r.height = Inches(0.5)
    yaz(n["Text 2"], "7 / 8")
    yaz(n["Text 4"], "2 / 8")

    # 6 Süreç
    n = ad[5]
    def sure(baslik, deger):
        return baslik if deger else f"{baslik} (v1.0 ölçümü)"
    yaz(n["Text 3"], sure("İlk kurulum", s.iaas_kurulum))
    yaz(n["Text 4"], f"{s.iaas_kurulum or '~3 dk'}: VM, disk, SSH, kurulum betiği")
    yaz(n["Text 5"], sure("Yeni sürüm", s.iaas_surum))
    yaz(n["Text 6"], f"{s.iaas_surum or '12 sn'}: gonder.sh, tek komut ama elle")
    yaz(n["Text 8"], "OS yamaları, güvenlik, günlük, yedekleme")
    yaz(n["Text 10"], "Tam kontrol, kalıcı disk, soğuk başlatma yok")
    yaz(n["Text 13"], sure("İlk kurulum", s.paas_kurulum))
    yaz(n["Text 14"], f"{s.paas_kurulum or '47 sn'}: depo bağla, build/start komutu")
    yaz(n["Text 15"], sure("Yeni sürüm", s.paas_surum))
    yaz(n["Text 16"], f"{s.paas_surum or '29-40 sn'}: git push → otomatik dağıtım")
    yaz(n["Text 20"], "Geçici disk, uyku modu, daha az esneklik")

    # 7 Sonuç
    yaz(slaytlar[6].placeholders[101],
        "IaaS: kalıcı diski biz ayarladık; yedekleme ve güncelleme de bizde.",
        "PaaS: yayın çok daha kolay; verinin nerede duracağını ayrıca tasarlamak gerekir.",
        f"IaaS: {s.iaas_url}   ·   PaaS: {s.paas_url}")

    sunu.save(DOSYA)
    with open("sunum/SUNUM_METNI.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("# Kişi 1 (Selim) sunum metni\n"
                "Bölümler: 0-3 dk giriş (slayt 1-3), 15-18 dk karşılaştırma ve sonuç (slayt 4-7).\n"
                "Bu dosyayı `scripts/kisi1_slaytlar.py` üretir; değişikliği oradaki NOTLAR listesinde yapın.\n\n"
                "Slayt 4 ve 5'in metni iki ortamın test edildiğini ve Render'da kaydın silindiğini varsayar. "
                "Demodaki sonuç farklı çıkarsa metni gördüğünüz sonuca göre düzeltin.\n")
        for i, (baslik, notu) in enumerate(zip(BASLIKLAR, NOTLAR), 1):
            f.write(f"\n## Slayt {i}: {baslik}\n\n{notu}\n")
        f.write("""
## Olası sorular (Selim)
- **Veriler gerçek mi?** Hayır, simülasyon. Amaç telemetri üretmek değil, iki bulut modelini aynı yükle karşılaştırmak.
- **Kimse sayfaya bakmıyorsa alarm oluşur mu?** Bu sürümde hayır; kontrol sayfa durum istediğinde yapılıyor. Gerçek sistemde araçlar veri gönderir ve ayrı bir işçi süreç kontrol ederdi.
- **İki işçi aynı alarmı iki kez yazar mı?** Hayır. Güncelleme yalnızca alarm saati boşsa yapılıyor ve SQLite yazmaları sıraya sokuyor.
""")
    print(DOSYA, "ve sunum/SUNUM_METNI.md güncellendi")


if __name__ == "__main__":
    main()
