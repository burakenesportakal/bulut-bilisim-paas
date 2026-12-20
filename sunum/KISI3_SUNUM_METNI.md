# Kişi 3 sunum metni ve 6 dakikalık demo planı (09:00-15:00)
Konuşma metni her slaydın notlarında da var (PowerPoint → Notlar). `[ ]` yerlerini gerçek değerlerle doldur.

| Süre | Slayt | Ne yapılır |
|---|---|---|
| 09:00-09:20 | 1 PaaS başlık | Kendini tanıt; "sunucu yönetmedik, kodu ve iki komutu verdik" |
| 09:20-10:20 | 2 Sağlayıcı ve hazır ortam | Render, Free plan, Python 3.12 + Gunicorn, sınırlar, neden bu sağlayıcı |
| 10:20-11:30 | 3 Uyarlama ve yayımlama | Kod değişmedi; build/start komutu, `$PORT`, `APP_ENV=PaaS`; Logs'ta dağıtımı göster |
| 11:30-12:40 | 4 Canlı demo | Adres → 90 → "1 saat 30 dakika"; `/api/convert?minutes=90`; `/health` (`environment: PaaS`); `-10` hatası |
| 12:40-14:10 | 5 Platformun yaptıkları | **Canlı otomatik dağıtım:** küçük commit push → Render Events'te yeni dağıtım → Logs → live. Sonra Logs / Metrics / Deploys / Environment sekmelerini göster; uyku modunu söyle; kendi kurulum süreni ver |
| 14:10-15:00 | 6 IaaS karşılaştırma girdisi | Tabloyu oku, sözü Kişi 1'e ver |

## Demo öncesi
- **Otomatik dağıtım demosu için** hazırla: depoda tek satırlık değişiklik (ör. README'ye bir satır) ve `git push`. Dağıtım 2-4 dk sürer, o yüzden sunumdan önce bir kez dene; zaman yetmezse Render'da **Deploys** geçmişini ve önceki bir otomatik dağıtımı göster.
- Panelden doğrulanan süreler (Deploys sekmesi): ilk dağıtım 46,7 sn; otomatik dağıtımlar 40,2 sn ve 29 sn. Render uyku modu uyarısı: 50 sn veya daha fazla gecikme.
- Oturumdan ~2 dk önce adresi aç (ücretsiz plan uyku modundan ~1 dk'da uyanır).
- Sekmeler hazır: ana sayfa, `/api/convert?minutes=90`, `/health`, Render paneli (Logs).
- Yedek: `docs/ekran/paas_*.png` dosyalarını slayt 4'ün sağ kutusuna koy.
- Panel ekran görüntülerinde e-posta, token, gizli ortam değişkeni görünmesin.

## Olası sorular
- *Uyku modu neden?* Ücretsiz planda 15 dk trafik yoksa süreç durur; ücretli planda yok.
- *Port nasıl belirlendi?* Platform `$PORT` verir, Gunicorn `--bind 0.0.0.0:$PORT` ile dinler.
- *IaaS'a göre ne kaybettik?* OS erişimi, ağ/port kontrolü, özel yazılım kurma esnekliği.
- *Yeni sürüm nasıl yayınlanır?* `git push` → otomatik dağıtım.

## Görev 6: birleştirme
```powershell
python scripts/kisi3_slaytlar.py https://GERCEK-ADRES.onrender.com   # slayt 4'teki adresi günceller
python scripts/sunum_birlestir.py sunum/Kisi2_Slaytlar.pptx          # Kişi 1 + 2 + 3 → sunum/YMH437_Sunum_Birlesik.pptx
```
`scripts/sunum_birlestir.py` içindeki `EKIP` listesine üç üye adını yaz. Sonra PowerPoint'te aç, PDF olarak da kaydet (yedek).

## Teslim öncesi kontrol (PDF'teki liste)
- [ ] IaaS: sağlayıcı, VM, disk, gerekçe, yazılım yığını
- [ ] IaaS: adres ve çalışan örnek istek/yanıt
- [ ] PaaS: sağlayıcı, hazır ortam, çalışma zamanı
- [ ] PaaS: adres ve çalışan işlev
- [ ] Karşılaştırmada ekip / sağlayıcı sorumlulukları ayrı
- [ ] Tek PPTX/PDF, üç üye adı, iki adres
- [ ] Canlı demo denendi, yedek ekran görüntüleri hazır
- [ ] **Teslim ve oturum (21 veya 28 Aralık) durumu hocayla / e-Kampüs'ten teyit edildi** (son yükleme 18 Aralık'tı)
