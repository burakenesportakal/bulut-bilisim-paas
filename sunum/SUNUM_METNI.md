# Kişi 1 sunum metni (toplam ~6 dk)
Bölümler: 00:00-03:00 giriş (slayt 1-3), 15:00-18:00 karşılaştırma ve sonuç (slayt 4-7). Köşeli parantezli yerleri gerçek değerlerle doldur.

## Slayt 1: Aynı uygulama, iki bulut modeli

(00:00-00:30) Merhaba, biz [ekip]. Projemizde tek bir basit web uygulamasını hem IaaS hem PaaS üzerinde yayımladık ve iki deneyimi karşılaştırdık. Ben uygulamayı ve entegrasyonu, [Kişi 2] IaaS tarafını, [Kişi 3] PaaS tarafını hazırladı.

## Slayt 2: Dakikayı saate çeviren tek sayfalık bir uygulama

(00:30-01:30) Uygulamamız Çalışma Süresi Hesaplayıcı. Kullanıcı dakika girer, uygulama saat ve dakika karşılığını gösterir: 90 dakika 1 saat 30 dakika eder. Negatif ya da metin girişte açıklayıcı hata verir. Basit tuttuk çünkü amaç uygulamanın kendisi değil, aynı kodun iki farklı bulut modelinde nasıl yayımlandığını göstermek.

## Slayt 3: Tek kod tabanı, iki dağıtım yolu

(01:30-03:00) Mimarimiz şöyle: tek bir Git deposu ve v1.0 etiketi var. Kişi 2 bu sürümü bir Ubuntu sanal makineye Gunicorn ve systemd ile kurdu, Kişi 3 aynı sürümü yönetilen bir PaaS hizmetine bağladı. Kodda ortam için hiçbir değişiklik yapmadık; port ve ortam adı ortam değişkenlerinden okunuyor. Her iki adreste de aynı üç uç nokta var. Şimdi sözü IaaS kısmı için [Kişi 2]ye bırakıyorum.

## Slayt 4: Aynı testler, üç ortamda aynı sonuç

(15:00-15:45) Entegrasyon aşamasında aynı örnek girişleri yerelde, IaaS adresinde ve PaaS adresinde test ettim. Yerelde 11 birim testi geçti; canlı test betiği iki adrese de aynı 9 isteği gönderdi ve hepsi beklenen sonucu verdi. Yani kullanıcı açısından iki ortam arasında fark yok; fark arka planda kimin ne yönettiğinde.

## Slayt 5: Kim neyi yönetti?

(15:45-16:45) Bu tablo karşılaştırmanın özeti. Donanım her iki modelde de sağlayıcının. IaaS tarafında sanal makineden işletim sistemine, Python kurulumundan Gunicorn servisine ve güvenlik duvarına kadar her şeyi biz yönettik. PaaS tarafında ise yalnızca kodu ve başlangıç komutunu verdik; geri kalanını platform üstlendi.

## Slayt 6: Kurulum, dağıtım ve bakım

(16:45-17:30) Süreç açısından: IaaS ilk kurulumu bizim için yaklaşık [X] dakika sürdü, PaaS yaklaşık [Y] dakika. Yeni sürüm yayınlamak IaaS'ta SSH ile bağlanıp kodu çekmek ve servisi yeniden başlatmak demek; PaaS'ta git push yeterli. Bakım yükü IaaS'ta bizde, PaaS'ta platformda. Köşeli parantezli değerleri Kişi 2 ve 3'ün gerçek ölçümleriyle güncelleyin.

## Slayt 7: Kontrol mü, hız mı?

(17:30-18:00) Sonuç olarak: aynı kod iki ortamda da aynı sonucu verdi. IaaS bize tam kontrol verdi ama her katmanın bakımı bizdeydi. PaaS sunucu yönetimini ortadan kaldırdı ve yayını hızlandırdı. Bizim gibi basit bir web uygulaması için PaaS daha uygun; özel ihtiyaçlar varsa IaaS. Dinlediğiniz için teşekkürler, sorularınızı alabiliriz.
