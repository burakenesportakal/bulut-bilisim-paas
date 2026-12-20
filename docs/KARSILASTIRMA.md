# IaaS ve PaaS karşılaştırması (Kişi 1 · Görev 5)

> `[ ]` ile işaretli yerler Kişi 2 ve Kişi 3'ün gerçek bilgileriyle doldurulacak. Diğer satırlar iki modelin genel farkını anlatır; sağlayıcıya göre küçük farklar olabilir.

## Ortamlar
| | IaaS (Kişi 2) | PaaS (Kişi 3) |
|---|---|---|
| Sağlayıcı / hizmet | Google Cloud Compute Engine | [ ör. Render Web Service / Azure App Service ] |
| Bölge | europe-central2-a (Varşova) | [ ] |
| Kaynak | e2-medium: 2 vCPU, 4 GB RAM, 10 GB disk, Debian 13 | [ ör. Free/Starter plan, 512 MB RAM ] |
| Erişim adresi | http://34.116.186.148 | [ https://... ] |
| Kod sürümü | v1.0 | v1.0 |
| Python | 3.13.5 | [ ] |
| Çapraz test (smoke_test.py) | 9/9 | [ 9/9 ] |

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
| Uygulama kodu | **Ekip** | **Ekip** |

## Kurulum, dağıtım ve bakım
| Ölçüt | IaaS | PaaS |
|---|---|---|
| İlk kurulum süresi | Panelde VM ~2 dk + kurulum betiği 28 sn (toplam ~3 dk) | [ ör. ~20 dk ] |
| Kurulum adımı sayısı | Panel (VM, disk, güvenlik duvarı, SSH anahtarı) + 1 komut (betik 7 adım) | [ ör. depo bağla + 2 ayar ] |
| Yeni sürüm yayınlama | 12 sn, elle tek komut | [ ör. ~2 dk, otomatik ] |
| Kontrol / esneklik | Yüksek: her şey ayarlanabilir | Sınırlı: platformun sunduğu kadar |
| Bakım yükü | Yüksek: OS yaması, güvenlik, servis | Düşük: platform üstleniyor |
| Maliyet | Saatlik VM + disk ücreti (e2-medium ücretsiz kotaya girmez) [ panel tahmini ] | [ ör. ücretsiz plan, uyku modu ] |
| Soğuk başlatma | Yok (VM sürekli açık) | [ ör. ücretsiz planda ilk istek ~30-50 sn ] |

## Sonuç (sunumda 15:00-18:00 arası)
- Aynı kod, hiç değişmeden iki ortamda da aynı sonucu verdi (`/api/convert?minutes=90` → 1 saat 30 dakika).
- **IaaS** tam kontrol verir ama işletim sisteminden servise kadar her katmanı ekip yönetir.
- **PaaS** sunucu yönetimini ortadan kaldırır; ekip yalnızca kodu ve başlangıç komutunu verir. Karşılığında esneklik ve bazı ayarlar sağlayıcıya bağlıdır.
- Bu ölçekteki basit bir web uygulaması için PaaS daha hızlı ve az bakım gerektirir; özel yazılım, ağ ya da donanım ihtiyacı varsa IaaS tercih edilir.

## Teknik doğrulama
- [ ] Kişi 2 (IaaS) tabloyu onayladı
- [ ] Kişi 3 (PaaS) tabloyu onayladı
