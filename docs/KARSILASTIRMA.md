# IaaS ve PaaS karşılaştırması (Kişi 1 · Görev 5)

> `[ ]` ile işaretli yerler v2.0.0 iki ortama kurulunca gerçek sonuçla doldurulacak. "v1.0 ölçümü" yazan süreler önceki uygulamaya aittir; yeni kurulumda yeniden ölçülecek.

## Ortamlar
| | IaaS (Kişi 2) | PaaS (Kişi 3) |
|---|---|---|
| Sağlayıcı / hizmet | Google Cloud Compute Engine | Render Web Service |
| Bölge | europe-central2-a (Varşova) | Frankfurt |
| Kaynak | e2-medium: 2 vCPU, 4 GB RAM, 10 GB disk, Debian 13 | Free plan: 512 MB RAM, 0.1 CPU |
| Erişim adresi | http://34.116.186.148 | [ yeni servis adresi ] |
| Kod sürümü | [ v2.0.0 commit ] | [ aynı commit ] |
| Python | 3.13.5 | 3.12.16 |
| Veritabanı dosyası | `/var/lib/sure/alarmlar.db` (kalıcı disk) | Uygulama klasöründe `alarmlar.db` (geçici disk) |
| Çapraz test (smoke_test.py) | [ /7 ] | [ /7 ] |

## Sorumluluk paylaşımı: kim ne yaptı?
| Katman | IaaS | PaaS |
|---|---|---|
| Fiziksel donanım, ağ, veri merkezi | Sağlayıcı | Sağlayıcı |
| Sanal makine ve disk oluşturma | **Ekip** (boyut, disk, bölge seçimi) | Sağlayıcı (görünmez) |
| İşletim sistemi kurulumu ve güncelleme | **Ekip** (`apt update/upgrade`) | Sağlayıcı |
| Güvenlik duvarı / port açma | **Ekip** (güvenlik grubu, 22/80/443) | Sağlayıcı (yalnızca HTTPS açık) |
| Python çalışma zamanı | **Ekip** (`apt install python3-venv`) | Sağlayıcı (sürüm dosyayla seçilir) |
| Bağımlılık kurulumu | **Ekip** (`pip install -r requirements.txt`) | Platform otomatik (build komutu) |
| WSGI sunucusu ve süreklilik | **Ekip** (Gunicorn + systemd servisi) | Ekip yalnızca başlangıç komutunu yazar |
| HTTPS sertifikası | **Ekip** (Nginx + Let's Encrypt, isteğe bağlı) | Sağlayıcı (otomatik) |
| Yeni sürüm yayınlama | **Ekip** (`gonder.sh`: SSH ile kopyala → bağımlılıklar → servis yeniden başlat) | `git push` ile otomatik dağıtım |
| Günlük kayıtları (log) | **Ekip** (`journalctl -u servis`) | Panelde hazır |
| Ölçekleme | Ekip (VM büyüt / yeni VM) | Panelden plan / örnek sayısı |
| Veri kalıcılığı | **Ekip** (kalıcı klasör, yedekleme) | **Ekip** karar verir: ücretsiz planda disk geçici; kalıcı disk ya da yönetilen veritabanı ayrıca eklenir |
| Uygulama kodu | **Ekip** | **Ekip** |

## Kurulum, dağıtım ve bakım
| Ölçüt | IaaS | PaaS |
|---|---|---|
| İlk kurulum süresi | Panelde VM ~2 dk + kurulum betiği 28 sn (toplam ~3 dk; v1.0 ölçümü) | İlk dağıtım 47 sn (v1.0 ölçümü; panelde form doldurma hariç) |
| Kurulum adımı sayısı | Panel (VM, disk, güvenlik duvarı, SSH anahtarı) + 1 komut (betik 7 adım) | Depo bağla + form (dal, build/start komutu, `APP_ENV`, health yolu) |
| Yeni sürüm yayınlama | 12 sn, elle tek komut (v1.0 ölçümü) | 29-40 sn, push ile otomatik (v1.0 ölçümü) |
| Kontrol / esneklik | Yüksek: her şey ayarlanabilir | Sınırlı: platformun sunduğu kadar |
| Bakım yükü | Yüksek: OS yaması, güvenlik, servis | Düşük: platform üstleniyor |
| Maliyet | Saatlik VM + disk ücreti (e2-medium ücretsiz kotaya girmez) [ panel tahmini ] | Ücretsiz plan (0 TL) |
| Soğuk başlatma | Yok (VM sürekli açık) | 15 dk istek gelmezse uyur; ilk istek 50 sn veya daha fazla gecikebilir |

## Kalıcılık deneyi
Aynı adımlar iki ortamda da uygulanır: arıza enjekte et → alarmı bekle → servisi yeniden başlat → alarm sayısına bak.

| | IaaS (VM) | PaaS (Render Free) |
|---|---|---|
| Yeniden başlatma | `sudo systemctl restart sure` | Manual Deploy → Restart service |
| Önceki alarm sayısı | [ ] | [ ] |
| Sonraki alarm sayısı | [ ] (beklenen: aynı) | [ ] (beklenen: 0) |
| Neden | Dosya VM'in kalıcı diskinde, uygulama klasörünün dışında | Ücretsiz planda yerel dosyalar yeniden başlatmada silinir |

PaaS sonucu beklenenden farklı çıkarsa slayt cümlesi görülen sonuca göre yazılır.

## Sonuç (sunumda 15:00-18:00 arası)
- Aynı commit, hiç değişmeden iki ortamda çalışır; farkı yalnızca ortam ayarları ve disk yaratır.
- **IaaS:** Kontrol ve sorumluluk ekipte. Kalıcı klasörü biz ayarladık; yedekleme ve güncelleme de bizim işimiz.
- **PaaS:** Yayın çok daha kolay, ama platformun kurallarına göre tasarlamak gerekir. Veri için ücretli kalıcı disk ya da yönetilen veritabanı bağlanır.
- Gerçek bir projede PaaS ile yönetilen bir veritabanı kullanırdık; özel yazılım, ağ ya da donanım ihtiyacı varsa IaaS.

## Teknik doğrulama
- [ ] Yunus (IaaS) tabloyu onayladı
- [ ] Burak (PaaS) tabloyu onayladı
