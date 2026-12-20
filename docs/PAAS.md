# PaaS bölümü (Kişi 3 · Burak)

> `[ ]` ile işaretli yerler yeni servis açılınca gerçek değerlerle doldurulur. Sağlayıcı bilgileri Render dokümanlarına dayanır; panelde gördüğünüz farklıysa panelin değerini yazın.

## 1. Sağlayıcı seçimi: Render Web Service
| Ölçüt | Değer |
|---|---|
| Neden Render | Ücretsiz plan, Git deposundan otomatik dağıtım, Python desteği, otomatik HTTPS |
| Plan | Free web service (512 MB RAM, 0.1 CPU); uygulama tek bir hafif Flask süreci olduğu için yeterli |
| Sınırlar | 15 dk istek gelmezse uyur, ilk istek 50 sn veya daha fazla sürebilir; aylık 750 ücretsiz örnek saati |
| Disk | **Geçici:** yerel dosyalar yeniden başlatmada, yeni dağıtımda ve uykuda silinir |
| Maliyet | 0 TL |
| Bölge | Frankfurt |
| Çalışma zamanı | Python 3.12 (`.python-version` dosyasından), Gunicorn |

## 2. Uyarlama: ortak kodda değişiklik yok
VM'de çalışan commit'in aynısı kullanılır. Farkı yalnızca ayarlar yaratır:
| Ayar | Değer |
|---|---|
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn app:app --bind 0.0.0.0:$PORT` (port platformdan gelir) |
| `APP_ENV` | `PaaS` |
| `DB_PATH` | Verilmez; SQLite dosyası uygulama klasöründe (`alarmlar.db`), yani geçici diskte oluşur |
| Health check path | `/health` |

## 3. Yayımlama adımları
1. Kodu Render'ın gördüğü depoya gönderin:
   ```powershell
   git switch main2
   git pull
   git push paas main2
   ```
2. Render panelinde **New → Web Service → bulut-bilisim-paas**. Blueprint kullanmayın: `render.yaml` eski servise ve `main` dalına bağlı.
3. Alanlar: Name `filo-izleme-paas`, Branch `main2`, Region Frankfurt, Runtime Python 3, Instance Type Free. Komutlar, `APP_ENV` ve health yolu yukarıdaki gibi.
4. Logs sekmesinde `Your service is live` satırını bekleyin; adresi ve dağıtım süresini not edin.

Eski `calisma-suresi-paas` servisi (v1.0) yedek olarak açık kalır.

| | Değer |
|---|---|
| Canlı adres | [ ] |
| Kurulan commit | [ ] (VM ile aynı olmalı) |
| İlk dağıtım süresi | [ ] |

## 4. Test
```powershell
python scripts/smoke_test.py https://RENDER-ADRESI
```
Beklenen 7/7; çıktı `docs/TEST_SONUCLARI.md` dosyasına eklenir. Sonuç: [ ]

## 5. Kalıcılık deneyi
1. **Arıza enjekte et**'e basın, sayfa açıkken alarmı bekleyin (7-10 sn). Ekran görüntüsü: `paas_once.png`
2. Render'da **Manual Deploy → Restart service**. Süreyi not edin.
3. Sayfayı yenileyin. Ekran görüntüsü: `paas_sonra.png`

| | Değer |
|---|---|
| Önceki alarm sayısı | [ ] |
| Sonraki alarm sayısı | [ ] (beklenen: 0) |
| Yeniden başlatma süresi | [ ] |

Beklenen olmazsa küçük bir commit push'layıp yeni dağıtımla deneyin ve sunum cümlesini gördüğünüz sonuca göre yazın.

**Veriyi korumak için:** ücretli planda kalıcı disk ya da yönetilen PostgreSQL.

### Ekran görüntüleri (`docs/ekran/`, gizli bilgi olmasın)
- [ ] `paas_filo_ortam.png`: yeni servisin ayarları
- [ ] `paas_filo_dagitim.png`: başarılı dağıtım günlüğü
- [ ] `paas_once.png` ve `paas_sonra.png`: deney

Dosyalar hazır olunca slaytlar:
```powershell
python scripts/kisi3_slaytlar.py --url https://RENDER-ADRESI --dagitim "47 sn" --once 1 --sonra 0
```

## 6. IaaS ile fark
| IaaS'ta elle yaptığımız | PaaS'ta nasıl sağlandı |
|---|---|
| VM ve disk oluşturma, boyut seçimi | Plan seçmek yeterli (512 MB / 0.1 CPU) |
| `apt install python3 python3-venv` | `.python-version` ile sürüm seçilir, platform kurar |
| Kodu SSH ile gönderme + `pip install -r requirements.txt` | Platform depoyu çeker, build komutunu çalıştırır |
| systemd servisi (`Restart=always`) | Platform süreci izler, çökerse yeniden başlatır |
| Güvenlik duvarı, port açma, Nginx | Port `$PORT` ile verilir; ağ erişimi otomatik |
| HTTPS (alan adı verilirse Let's Encrypt) | `onrender.com` adresinde otomatik sertifika |
| `journalctl -u sure` | Panelde Logs sekmesi |
| `gonder.sh` ile yeni sürüm | `git push` → otomatik dağıtım |
| `/var/lib/sure` kalıcı klasörü | Ücretsiz planda kalıcı disk yok |
| İşletim sistemi yamaları | Sağlayıcı |

Bedeli: geçici disk, uyku modu, sınırlı CPU/RAM, işletim sistemine erişim yok.

## 7. Önceki sürüm (v1.0) ölçümleri
Çalışma Süresi Hesaplayıcı, https://calisma-suresi-paas.onrender.com, 20 Aralık 2026:
- Canlı test 9/9, Python 3.12.16, sıcak yanıt süresi ~85 ms.
- İlk dağıtım 46,7 sn; push ile başlayan dağıtımlar 40,2 sn ve 29 sn (Render Deploys geçmişi).

Sunum bitince, hocaya sorduktan sonra servisleri askıya alın (Suspend).
