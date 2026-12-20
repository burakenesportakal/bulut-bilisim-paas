# Kişi 2 – IaaS sunum notları (03:00-09:00)

Değerler 20 Aralık 2026'da kurulan Google Cloud VM'den alındı (`docs/IAAS.md` özet tablosu, VM'deki `/opt/sure/kurulum-bilgisi.txt`).

## Slaytlar
1. **IaaS: ne aldık, ne kurduk?** Sağlayıcı, bölge, VM boyutu, disk, işletim sistemi. Panel ekran görüntüsü.
2. **Neden bu kaynaklar?** 1 vCPU / 1 GB yeterli; veritabanı yok, ayrı disk gerekmedi; maliyet ve ücretsiz kota.
3. **Mimari.** İnternet → güvenlik kuralları → ufw → Nginx → Gunicorn (systemd) → Flask. `docs/IAAS.md` başındaki şema.
4. **Yazılım yığını ve kurulum.** Paket listesi ve sürümler; tek komutla kurulum (`gonder.sh`), betiğin 7 adımı.
5. **Güvenlik.** SSH yalnızca anahtarla ve iki kaynaktan (kendi IP'miz, Google'ın tarayıcıdan SSH aralığı); Gunicorn dışarıya kapalı; servis kendi kullanıcısıyla, dosyaları değiştiremez; kodda gizli bilgi yok.
6. **Canlı demo ve test.** Erişim adresi, 90 dakika örneği, `/health`, smoke_test 9/9.
7. **Bakımda ekibin işi.** Yeni sürüm, işletim sistemi güncellemesi, günlükler, maliyet ve kaynakları kapatma.

## Konuşma metni (yaklaşık 6 dakika)
**(03:00-04:00)** IaaS tarafında Google Cloud Compute Engine üzerinde bir sanal makine kullandık. Varşova bölgesinde (europe-central2), e2-medium boyutunda, yani 2 vCPU ve 4 GB bellekli bir Debian 13 makine açtık; sistem diski 10 GB ve kurulumdan sonra yalnızca 2,4 GB'ı dolu. Uygulamamız tek bir hafif Flask süreci ve veritabanı kullanmıyor; bu yüzden ayrı bir veri diskine gerek olmadı, aslında daha küçük bir makine de yeterdi.

**(04:00-05:00)** Ağ tarafını da biz ayarladık. Sağlayıcının güvenlik kurallarında yalnızca 80 ve 443'ü herkese açtık; SSH'yi ise herkese değil, yalnızca iki kaynağa açtık: kendi IP adresimiz ve Google'ın tarayıcıdan SSH hizmetinin adres aralığı. Giriş şifreyle değil, yalnızca anahtarla yapılıyor. Mobil internette IP'miz değişirse paneldeki tarayıcıdan SSH ile yine bağlanabiliyoruz. Makinenin içinde ayrıca ufw güvenlik duvarı var. Uygulama sunucusu Gunicorn dışarıya hiç açık değil; yalnızca makinenin içinden, Nginx üzerinden erişiliyor.

**(05:00-06:30)** Yazılım yığınını kendimiz kurduk: Python 3.13, sanal ortam, Flask, Gunicorn ve Nginx. Bunu elle tekrar tekrar yapmamak için bir kurulum betiği yazdık. Bilgisayarımızdan tek komutla kod VM'e kopyalanıyor; betik paketleri kuruyor, ayrı bir servis kullanıcısı açıyor, bağımlılıkları yüklüyor, Gunicorn'u systemd servisi olarak tanımlıyor ve Nginx'i önüne koyuyor. systemd sayesinde uygulama çökerse birkaç saniyede yeniden başlıyor, makine yeniden açılırsa kendiliğinden açılıyor. Depomuz özel olduğu için VM'e GitHub anahtarı koymadık; kod SSH üzerinden gidiyor.

**(06:30-08:00)** Şimdi canlı gösteriyorum: 34.116.186.148. 90 dakika giriyorum, 1 saat 30 dakika. /health adresinde ortamın IaaS olduğu ve Python sürümü görünüyor. Test betiğimiz bu adrese 9 istek gönderdi, 9'u da başarılı. Makineyi yeniden başlattığımızda da uygulama kendiliğinden açıldı.

**(08:00-09:00)** IaaS'ın bize kattığı iş şu: işletim sistemi güncellemeleri, güvenlik duvarı, servis yönetimi, günlükler ve yeni sürüm yayınlama bizim sorumluluğumuzda. Yeni sürümü aynı komutu tekrar çalıştırarak yaklaşık 12 saniyede yayınlıyoruz; panelde makineyi açmak yaklaşık 2 dakika, ilk kurulum betiği 28 saniye sürdü. Karşılığında her katmanı istediğimiz gibi ayarlayabiliyoruz. Sunumdan sonra makineyi ve diski silerek maliyeti kapatacağız. Şimdi aynı uygulamanın PaaS tarafı için sözü [Kişi 3]e bırakıyorum.

## Olası sorular
- **Neden Nginx, Gunicorn'u doğrudan açmadınız mı?** Nginx bağlantıları ve yavaş istemcileri karşılar, HTTPS'i yönetir; Gunicorn yalnızca uygulamayı çalıştırır ve dışarıya kapalı kalır.
- **Uygulama çökerse ne olur?** systemd `Restart=always` ile 3 saniye içinde yeniden başlatır; denedik.
- **HTTPS var mı?** Alan adımız olmadığı için şu an HTTP. Uygulama kullanıcıdan gizli bilgi almıyor; betik bir alan adı verildiğinde Let's Encrypt sertifikasını otomatik alıp HTTPS'e yönlendiriyor. Güvenlik duvarında 443 de açık.
- **Ölçeklemek gerekirse?** VM boyutunu büyütmek ya da birden fazla VM ve yük dengeleyici; ikisi de bizim işimiz. PaaS'ta bu panelden yapılıyor.
