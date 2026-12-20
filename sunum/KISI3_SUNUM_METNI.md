# PaaS sunum metni ve 6 dakikalık demo planı (09:00-15:00, Burak)
Tam konuşma metni her slaydın notlarında (PowerPoint → Notlar); notları `scripts/kisi3_slaytlar.py` üretir.

| Süre | Slayt | Ne yapılır |
|---|---|---|
| 09:00-09:45 | 1 PaaS başlık | **Deneyi başlat:** arıza enjekte et, alarm düşene kadar bekle (7-10 sn), alarm sayısını söyle, sonra Render'da **Manual Deploy → Restart service** |
| 09:45-10:45 | 2 Sağlayıcı ve hazır ortam | Render, Free plan, Python 3.12 + Gunicorn, uyku modu, **geçici disk** |
| 10:45-12:00 | 3 Uyarlama ve yayımlama | Kod değişmedi; build/start komutu, `$PORT`, `APP_ENV=PaaS`, `DB_PATH` verilmedi |
| 12:00-14:00 | 4 Canlı demo | Sayfayı yenile, alarm sayısına bak, farkı açıkla |
| 14:00-14:30 | 5 Platformun yaptıkları | Deploys geçmişinden otomatik dağıtımı göster, Logs / Metrics / Environment |
| 14:30-15:00 | 6 IaaS karşılaştırması | Tablonun son satırını vurgula, sözü Selim'e ver |

## Ana cümle (slayt 4)
"Aynı kod, aynı arıza. Yeniden başlattım ve alarm listesi boş. Kodda hata yok; ücretsiz planın diski geçici. Burada sunucu kurmadık, ama veriyi nerede saklayacağımızı ayrıca düşünmemiz gerekiyor."

Bu cümle deneyin beklenen sonucudur ve **henüz denenmedi**. Deneyde farklı bir sonuç çıkarsa cümleyi değiştirin.

## Demo öncesi
- Oturumdan birkaç dakika önce sayfayı açın ve açık bırakın; sayfa her saniye istek gönderdiği için servis uyumaz.
- Sekmeler: uygulama sayfası, `/health`, Render paneli (giriş yapılmış, servis sayfasında).
- Alarm yalnızca sayfa açıkken yazılır. Yeniden başlatmadan önce listede göründüğünden emin olun.
- **Canlı push yapmayın.** Push yeni dağıtım başlatır ve alarmları o da siler. 09.30'dan sonra kimse push yapmasın.
- Yeniden başlatma sırasında sayfa "Sunucuya ulaşılamıyor, yeniden deneniyor" diyebilir; servis açılınca kendisi toparlanır.
- Yedek: `docs/ekran/paas_once.png` ve `paas_sonra.png`.
- Panel ekranında e-posta, token ve gizli değişken görünmesin.

## Olası sorular
- **PaaS'ta veriyi nasıl korurdunuz?** Ücretli planda kalıcı disk ya da yönetilen PostgreSQL bağlardık.
- **Render uykuya geçerse?** 15 dakika istek gelmezse uyur, ilk istek 50 saniye veya daha fazla gecikebilir. Sayfa açıkken her saniye istek gittiği için uyumaz.
- **Uykuda da veri silinir mi?** Evet, Render ücretsiz planda yerel dosyaların uykuda da kaybolduğunu belirtiyor.
- **Port nasıl belirlendi?** Platform `$PORT` verir, Gunicorn `--bind 0.0.0.0:$PORT` ile dinler.
- **IaaS'a göre ne kaybettik?** İşletim sistemi erişimi, ağ/port kontrolü, özel yazılım kurma esnekliği, ücretsiz kalıcı disk.
- **Yapay zekâ kullandınız mı?** Evet, kod ve belgelerde yararlandık.

## Sunumu birleştirme
1. `scripts/kisi3_slaytlar.py`'yi gerçek değerlerle çalıştırın (komut: `docs/PAAS.md`, bölüm 5).
2. `scripts/sunum_birlestir.py` içindeki `EKIP` listesine üç ad soyadı yazın, kapak başlığını "Filo İzleme" yapın.
3. `python scripts/sunum_birlestir.py sunum/Kisi2_Slaytlar.pptx`
4. PowerPoint'te açıp her slayta bakın, PDF olarak da kaydedin.

## Teslim öncesi kontrol
- [ ] IaaS: sağlayıcı, VM, disk, gerekçe, yazılım yığını, adres ve örnek yanıt
- [ ] PaaS: sağlayıcı, hazır ortam, çalışma zamanı, adres ve çalışan işlev
- [ ] Karşılaştırmada ekip / sağlayıcı sorumlulukları ayrı
- [ ] Tek PPTX/PDF, üç üye adı, iki adres
- [ ] Slaytlarda "bekleniyor", "90 dakika", "hesaplayıcı" ya da `[ ]` kalmadı
- [ ] Canlı demo denendi, dört önce/sonra görüntüsü hazır
- [ ] Teslim ve oturum durumu hocayla teyit edildi (son yükleme 18 Aralık'tı)
