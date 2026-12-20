# Kişi 1 (Selim) sunum metni
Bölümler: 0-3 dk giriş (slayt 1-3), 15-18 dk karşılaştırma ve sonuç (slayt 4-7).
Bu dosyayı `scripts/kisi1_slaytlar.py` üretir; değişikliği oradaki NOTLAR listesinde yapın.

Slayt 4 ve 5'in metni iki ortamın test edildiğini ve Render'da kaydın silindiğini varsayar. Demodaki sonuç farklı çıkarsa metni gördüğünüz sonuca göre düzeltin.

## Slayt 1: Filo İzleme: aynı uygulama, iki bulut modeli

(00:00-00:30) Merhaba, biz Selim, Yunus ve Burak. On İHA'yı izleyen bir uygulama yaptık. Motor sıcaklığı 90 dereceyi geçen araç için alarm kaydediyor. Aynı kodu iki bulut modelinde çalıştırdık ve aynı deneyi yaptık: servisi yeniden başlatınca alarm kayıtlarına ne oluyor?

## Slayt 2: On İHA'yı izler, aşırı ısınanı kaydeder

(00:30-01:30) Solda harita, sağda alarm listesi var. Arıza enjekte et düğmesine basınca bir aracın motoru saniyede 3 derece ısınıyor, 7-10 saniyede 90 dereceyi geçiyor ve alarm veritabanına bir kez yazılıyor. 60 saniye sonra motor normale dönüyor ama alarm kaydı kalıyor. Veriler simülasyon; amacımız telemetri üretmek değil, iki bulut modelini aynı yükle karşılaştırmak.

## Slayt 3: Tek Git deposu, iki dağıtım yolu

(01:30-03:00) Tek bir Git deposu var. Yunus bu kodu Google Cloud'da bir sanal makineye kurdu, Burak aynı commit'i Render'a bağladı. Kodda ortam için değişiklik yok; ortam adı ve veritabanı yolu ortam değişkenlerinden okunuyor. Alarmlar ikisinde de SQLite dosyasında. Fark, dosyanın durduğu diskte: VM'de kalıcı disk, Render'ın ücretsiz planında geçici disk. VM'de iki Gunicorn işçisi çalıştığı için bellekte durum tutmadık; konum ve sıcaklık saatten, arızalar veritabanından geliyor. Şimdi söz Yunus'ta.

## Slayt 4: Aynı testler: yerelde ve iki bulutta

(15:00-15:30) Uygulamayı 18 birim testiyle denedik. Canlı test betiği her iki adrese aynı 7 kontrolü uyguluyor: sağlık, sayfa, 10 araç, geçersiz araç, arıza, ikinci arıza ve 12 saniye içinde tek alarm. Yani uygulama iki ortamda da aynı davranıyor. Yeniden başlatmadaki fark koddan değil, diskten geliyor.

## Slayt 5: Kim neyi yönetti?

(15:30-16:30) Donanım her iki modelde de sağlayıcının. IaaS'ta sanal makineden HTTPS'e kadar her şey bizdeydi. PaaS'ta bunları platform üstlendi. Ama son iki satıra bakın: uygulama kodu ve verinin kalıcılığı iki modelde de bizim sorumluluğumuz. VM'de kalıcı klasörü biz ayarladık; Render'da ücretsiz planın diski geçici olduğu için veriyi nerede saklayacağımızı ayrıca düşünmemiz gerekiyor.

## Slayt 6: Kurulum, dağıtım ve bakım

(16:30-17:15) Süreleri slayttan okuyun. VM'de kurulum için makineyi açıp betiği çalıştırdık; yeni sürüm tek komut ama elle. Render'da depoyu bağladık; yeni sürüm git push ile kendiliğinden yayımlanıyor. Bakım IaaS'ta bizde, PaaS'ta platformda. PaaS'ın bedeli geçici disk, uyku modu ve daha az esneklik.

## Slayt 7: Kontrol sizdeyse sorumluluk da sizde

(17:15-18:00) IaaS'ta kontrol ve sorumluluk bizde. PaaS'ta yayın çok daha kolay, ama platformun kurallarına göre tasarlamak gerekiyor. Gerçek bir projede PaaS ile yönetilen bir veritabanı kullanırdık. Dinlediğiniz için teşekkürler, sorularınızı alabiliriz.

## Olası sorular (Selim)
- **Veriler gerçek mi?** Hayır, simülasyon. Amaç telemetri üretmek değil, iki bulut modelini aynı yükle karşılaştırmak.
- **Kimse sayfaya bakmıyorsa alarm oluşur mu?** Bu sürümde hayır; kontrol sayfa durum istediğinde yapılıyor. Gerçek sistemde araçlar veri gönderir ve ayrı bir işçi süreç kontrol ederdi.
- **İki işçi aynı alarmı iki kez yazar mı?** Hayır. Güncelleme yalnızca alarm saati boşsa yapılıyor ve SQLite yazmaları sıraya sokuyor.
