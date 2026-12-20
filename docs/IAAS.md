# IaaS dağıtımı (Kişi 2)

Uygulama bir Ubuntu ya da Debian sanal makinesinde Gunicorn + systemd ile çalışır; dışarıya Nginx açılır.
`[ ]` ile işaretli yerler VM açıldıktan sonra gerçek değerlerle doldurulacak.

```
İnternet ──► Sağlayıcı güvenlik kuralları (22 yalnızca bizim IP, 80, 443)
         ──► ufw (VM içi güvenlik duvarı)
         ──► Nginx :80/:443
         ──► Gunicorn 127.0.0.1:8000  (systemd servisi "sure", 2 işçi, "sure" kullanıcısı)
         ──► Flask uygulaması (app:app, APP_ENV=IaaS)
```

## Özet (sunum ve karşılaştırma için)
| | Değer |
|---|---|
| Sağlayıcı / hizmet | Google Cloud Compute Engine |
| Bölge | europe-central2-a (Varşova) |
| VM boyutu | e2-medium: 2 vCPU, 4 GB RAM |
| Sistem diski | 10 GB (kurulumdan sonra 2,4 GB dolu) |
| İşletim sistemi | Debian 13 (trixie), x86_64 |
| Yazılım yığını | Python 3.13.5, venv, Flask 3.1.3, Gunicorn 27.0.1, Nginx 1.26.3, systemd, ufw |
| Erişim adresi | http://34.116.186.148 (geçici dış IP; VM durdurulursa değişir) |
| Kod sürümü | `4d0d612` (main + Debian uyarlaması) |
| Çapraz test (smoke_test.py) | 9/9 (20 Aralık 2026) |
| İlk kurulum süresi | Panelde VM oluşturma ~2 dk + kurulum betiği 28 sn (toplam ~3 dk) |
| Yeni sürüm yayınlama süresi | 12 sn (`gonder.sh` tekrar çalıştırılır) |

Kurulum betiği sürümleri ve kaynak bilgilerini VM'de `/opt/sure/kurulum-bilgisi.txt` dosyasına yazar; tabloyu oradan doldurun.

## 1. Sağlayıcı ve kaynak seçimi (Görev 1)
- **Sağlayıcı:** Ekibin erişebildiği hesap seçilir. Öğrenci hesabı varsa Azure for Students ya da AWS'nin ücretsiz kullanım koşulları uygundur. Güncel ücretsiz kota ve kredi koşullarını sağlayıcının sayfasından kontrol edin.
- **Boyut:** Uygulama tek bir hafif Flask süreci; 1 vCPU ve 1 GB RAM yeterli (Azure `B1s`, AWS `t3.micro` / `t2.micro` sınıfı). Gunicorn 2 işçiyle çalışır.
- **Disk:** İşletim sistemi + Python ortamı yaklaşık 3-4 GB tutar. Sağlayıcının varsayılan sistem diski (10-30 GB) yeterlidir; ayrı bir veri diski gerekmez çünkü veritabanı yok.
- **İşletim sistemi:** Ubuntu 24.04 LTS (Python 3.12) ya da Debian 13 (Python 3.13). Betik ikisinde de denendi.
- **Bölge:** Türkiye'ye yakın bir Avrupa bölgesi (gecikme düşük).

## 2. Sanal makineyi oluşturma (Görev 2)
Panelde yapılacaklar:
1. Ubuntu 24.04 LTS imajıyla VM oluşturun, yukarıdaki boyutu seçin.
2. Kimlik doğrulamayı **SSH anahtarı** yapın (şifre değil). İndirilen `.pem` dosyasını depoya koymayın.
3. Ağ / güvenlik kuralları:

   | Port | Kaynak | Neden |
   |---|---|---|
   | 22 (SSH) | Yalnızca kendi IP adresiniz (`x.x.x.x/32`); Google Cloud'da panelin tarayıcıdan SSH düğmesi için ayrıca `35.235.240.0/20` | Yönetim |
   | 80 (HTTP) | Her yer | Uygulama |
   | 443 (HTTPS) | Her yer | Alan adıyla HTTPS kurulursa |

   Azure'da "Network security group", AWS'de "Security group", Google Cloud'da "VPC firewall rules" ayarıdır (Google Cloud'un hazır `default-allow-ssh` kuralı 22'yi herkese açar; kaynağı kendi IP'nizle sınırlayın). Mobil internet gibi IP'si değişen bir bağlantıdaysanız IP değişince kuralı güncelleyin; bu sırada tarayıcıdan SSH çalışmaya devam eder, uygulama (80) etkilenmez. 8000 portunu açmayın: Gunicorn yalnızca VM'in içinden erişilebilir.
4. Genel (public) IP adresini not edin. Sunum boyunca adres değişmesin diye mümkünse statik IP seçin.

Ekran görüntüsü: VM özet sayfası (boyut, disk, işletim sistemi, bölge) ve güvenlik kuralları. Abonelik kimliği ve hesap e-postası görünmesin.

## 3-4. Yazılım yığını ve yayın (Görev 3 ve 4)
Depo özel olduğu için VM'de `git clone` yapılmaz; kod bilgisayarınızdan SSH ile gönderilir. VM'e GitHub şifresi ya da anahtarı konmaz.

Depo klasöründen tek komut:
```bash
SSH_KEY=~/.ssh/ymh437.pem deploy/iaas/gonder.sh ubuntu@VM_IP
```
Azure'da kullanıcı adı genelde `azureuser`, AWS Ubuntu imajında `ubuntu`'dur; Google Cloud'da SSH anahtarını eklerken verdiğiniz kullanıcı adıdır. Belirli bir sürümü göndermek için sonuna commit, dal ya da etiket yazın (`... ubuntu@VM_IP main`).

`gonder.sh` kodu paketleyip VM'e kopyalar ve `deploy/iaas/kurulum.sh`'yi çalıştırır:

| Adım | Ne yapılır |
|---|---|
| 1 | `apt` ile Python 3, venv, Nginx (ve ufw) kurulur |
| 2 | Giriş yapamayan `sure` servis kullanıcısı oluşturulur |
| 3 | Kod `/opt/sure/app` klasörüne kopyalanır (root'a ait; servis yalnızca okuyabilir) |
| 4 | `/opt/sure/venv` sanal ortamına `requirements.txt` kurulur |
| 5 | `sure.service` systemd servisi kurulur: Gunicorn `127.0.0.1:8000`, çökerse 3 sn içinde yeniden başlar, açılışta otomatik başlar |
| 6 | Nginx 80 numaralı porttan gelen istekleri Gunicorn'a iletir |
| 7 | ufw yalnızca SSH, HTTP ve HTTPS'e izin verir; `/health` ve 90 dakika örneği VM içinden kontrol edilir |

**HTTPS (isteğe bağlı):** Bir alan adı VM'in IP'sine yönlendirildiyse Let's Encrypt sertifikası otomatik alınır:
```bash
DOMAIN=sure.ornek.com EMAIL=ad@ornek.com SSH_KEY=~/.ssh/ymh437.pem deploy/iaas/gonder.sh ubuntu@VM_IP
```
Alan adı yoksa uygulama HTTP ile yayınlanır. Uygulama kullanıcıdan gizli bilgi almadığı için bu kabul edilebilir; sunumda belirtin.

**Gizli bilgiler:** Kodda ya da depoda şifre, anahtar yok. Ortam adı `/etc/sure.env` dosyasından okunur.

## 5. Test (Görev 5)
Başka bir cihazdan (ör. telefon) `http://VM_IP/` açılır, 90 dakika girilir. Bilgisayardan:
```bash
python3 scripts/smoke_test.py http://VM_IP
```
Çıktıdaki tabloyu aşağıya yapıştırın. Kişi 1 aynı komutu iki adresle birlikte çalıştırır.

### http://34.116.186.148  (9/9 başarılı, 2026-12-20 19:01)

| İstek | Beklenen | Gelen | Süre | Sonuç | Yanıt |
|---|---|---|---|---|---|
| `/health` | 200 | 200 | 178 ms | ✅ | `{"environment":"IaaS","python":"3.13.5","status":"ok","time":"2026-12-` |
| `/api/convert?minutes=0` | 200 | 200 | 176 ms | ✅ | `{"hours":0,"input":0,"minutes":0,"text":"0 saat 0 dakika"}` |
| `/api/convert?minutes=59` | 200 | 200 | 198 ms | ✅ | `{"hours":0,"input":59,"minutes":59,"text":"0 saat 59 dakika"}` |
| `/api/convert?minutes=60` | 200 | 200 | 180 ms | ✅ | `{"hours":1,"input":60,"minutes":0,"text":"1 saat 0 dakika"}` |
| `/api/convert?minutes=90` | 200 | 200 | 176 ms | ✅ | `{"hours":1,"input":90,"minutes":30,"text":"1 saat 30 dakika"}` |
| `/api/convert?minutes=1440` | 200 | 200 | 177 ms | ✅ | `{"hours":24,"input":1440,"minutes":0,"text":"24 saat 0 dakika"}` |
| `/api/convert?minutes=-10` | 400 | 400 | 246 ms | ✅ | `{"error":"Dakika negatif olamaz."}` |
| `/api/convert?minutes=abc` | 400 | 400 | 183 ms | ✅ | `{"error":"'abc' geçerli bir tam sayı değil. Örnek: 90"}` |
| `/?minutes=90` | 200 | 200 | 208 ms | ✅ | `HTML: 1 saat 30 dakika` |

VM yeniden başlatıldıktan sonra servis ve Nginx kendiliğinden açıldı, `/health` 200 döndü; günlükte hata yok.

Kaydedilecek ekran görüntüleri: ana sayfada 90 dakika sonucu, `/health` yanıtı (`"environment": "IaaS"`), `systemctl status sure`, `kurulum-bilgisi.txt`.

### Sorun giderme
| Belirti | Bakılacak yer |
|---|---|
| Sayfa hiç açılmıyor | Sağlayıcıdaki güvenlik kuralında 80 açık mı? VM içinde `sudo ufw status` |
| 502 Bad Gateway | Gunicorn çalışmıyor: `systemctl status sure`, `journalctl -u sure -n 50` |
| Nginx başlamıyor | `sudo nginx -t` |
| VM içinden çalışıyor mu? | `curl http://127.0.0.1:8000/health` (Gunicorn), `curl http://127.0.0.1/health` (Nginx) |

## Bakım
- **Yeni sürüm:** Aynı `gonder.sh` komutu tekrar çalıştırılır; kod ve bağımlılıklar güncellenir, servis yeniden başlar.
- **İşletim sistemi güncellemesi:** `sudo apt update && sudo apt upgrade -y`. Ubuntu güvenlik yamalarını `unattended-upgrades` ile kendisi de kurar.
- **Günlükler:** `journalctl -u sure -f` (uygulama), `/var/log/nginx/access.log` (web istekleri).
- **Maliyet:** Sunumdan (21 veya 28 Aralık 2026) sonra VM, disk ve genel IP silinir. Azure'da kaynak grubunu silmek hepsini birden kaldırır. Durdurulan (deallocated) VM için disk ve statik IP ücreti sürebilir.

## Yerel deneme
Betikler gerçek VM'den önce Docker'da systemd ve SSH çalışan Ubuntu 24.04 ve Debian 13 kapsayıcılarında denendi (20 Aralık 2026); sonuçlar ikisinde de aynı:
- `gonder.sh` ile sıfırdan kurulum başarılı; çapraz test Nginx üzerinden 9/9.
- İkinci çalıştırma (güncelleme) sorunsuz; sürüm bilgisi güncellendi.
- Gunicorn süreci zorla kapatıldığında systemd yeniden başlattı.
- Kapsayıcı yeniden başlatıldığında servis ve Nginx kendiliğinden açıldı.
- Servis kullanıcısı uygulama dosyalarını değiştiremiyor; Gunicorn yalnızca `127.0.0.1:8000`'i dinliyor.

Bu deneme panel ayarlarını (güvenlik kuralları, genel IP) kapsamaz; gerçek VM'de 5. adımdaki test yine yapılmalı.
