# PaaS bölümü (Kişi 3)

> `[ ]` ile işaretli yerler dağıtım sırasında gerçek değerlerle doldurulur. Sağlayıcı bilgileri Render dokümanlarına dayanır; panelde gördüğünüzle farklıysa panelin değerini yazın.

## 1. Sağlayıcı seçimi: Render Web Service
| Ölçüt | Değer |
|---|---|
| Neden Render | Ücretsiz plan, Git deposundan otomatik dağıtım, Python desteği, HTTPS otomatik, kart gerektirmeden başlanabilir (panelde teyit edin) |
| Plan | Free web service (512 MB RAM, 0.1 CPU) |
| Sınırlar | 15 dk trafik yoksa uyur, ilk istek 50 sn veya daha fazla sürebilir; aylık 750 ücretsiz örnek saati; yerel disk kalıcı değil |
| Maliyet | 0 TL (uygulama veritabanı kullanmıyor, kalıcı disk gerekmiyor) |
| Alternatif | Azure App Service (F1 ücretsiz plan, Azure hesabı gerekir) |
| Bölge | Frankfurt (render.yaml) |
| Çalışma zamanı | Python 3.12 (`.python-version` dosyasından), Gunicorn |

## 2. Uyarlama (Görev 2): ortak kodda değişiklik yok
Uygulama kodu (`app.py`) v1.0 ile aynı. Eklenenler yalnızca dağıtım ayarı:
| Ayar | Değer |
|---|---|
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn app:app --bind 0.0.0.0:$PORT` (port platformdan gelir) |
| Ortam değişkenleri | `APP_ENV=PaaS` (Python sürümü `.python-version` dosyasından okunur) |
| Health check path | `/health` |
| Dosyalar | `Procfile` (zaten vardı), `render.yaml` (Kişi 1 ekledi, Blueprint; servis adı `calisma-suresi-paas`) |

## 3. Yayımlama adımları (panelde, ~15-20 dk)
1. render.com → GitHub ile giriş (kendi hesabınız; şifreyi kimseyle paylaşmayın).
2. **New → Web Service** → depoyu seçin (organizasyon/başka kişinin deposuysa Render GitHub uygulamasına erişim izni verin veya depoyu kendi hesabınıza fork'layın).
3. Branch: `main` (veya `v1.0` etiketinin olduğu commit). Runtime: **Python 3**. Instance type: **Free**.
4. Build / Start command'ları yukarıdaki gibi girin. Environment'a `APP_ENV=PaaS` ekleyin.
   - Daha kolayı: **New → Blueprint** → depoyu seç → **Apply**; `render.yaml` her şeyi otomatik ayarlar.
5. **Create Web Service**. Logs sekmesinde `Build successful` ve `Your service is live` satırlarını bekleyin.
6. Adresi kaydedin: `https://calisma-suresi-paas.onrender.com` (ad doluysa Render sonek ekler)

## 4. Test (Görev 4)
```powershell
python scripts/smoke_test.py https://calisma-suresi-paas.onrender.com
```
İlk istek uyku modundan uyanırken 50+ sn sürebilir; testten önce adresi tarayıcıda bir kez açın.

| İstek | Beklenen | Sonuç |
|---|---|---|
| `/health` | 200, `status: ok`, `environment: PaaS` | ✅ |
| `/api/convert?minutes=90` | 200, hours 1, minutes 30 | ✅ |
| `/api/convert?minutes=0 / 59 / 60 / 1440` | 0:0, 0:59, 1:0, 24:0 | ✅ |
| `/api/convert?minutes=-10` | 400, hata mesajı | ✅ |
| `/api/convert?minutes=abc` | 400, hata mesajı | ✅ |
| Telefon / başka tarayıcıdan ana sayfa | Form açılır, 90 → 1 saat 30 dakika | [ ] (elle denenecek) |
| Smoke test toplamı | 9/9 | ✅ 9/9 (2026-12-20 18:48) |

### Alınacak ekran görüntüleri (`docs/ekran/` altına koyun; gizli bilgi olmasın)
- [ ] `paas_ortam.png`: servis ayarları (plan, runtime, bölge, build/start komutu)
- [ ] `paas_dagitim.png`: Events / Logs sayfasında başarılı dağıtım
- [x] `paas_90dk.png`: PaaS adresinde 90 dk sonucu
- [x] `paas_health.png`: `/health` yanıtı (`environment: PaaS`)
- [x] `paas_hata.png`: negatif girişte hata

**Canlı adres:** https://calisma-suresi-paas.onrender.com · Render'daki Python: 3.12.16 · `/health` → `environment: PaaS` · yanıt süreleri ~85 ms (sıcak) .

**Render Deploys geçmişi (panelden):** Blueprint dağıtımı 46,7 sn; push ile otomatik tetiklenen dağıtımlar 40,2 sn ve 29 sn. Kaynak: `burakenesportakal/bulut-bilisim-paas`, Auto-Deploy: On Commit.

## 5. IaaS ile fark (Görev 5)
Sunumda "elle kurduğumuz X, PaaS'ta nasıl sağlandı" cümlesi için:
| IaaS'ta elle yaptığımız | PaaS'ta nasıl sağlandı |
|---|---|
| VM ve disk oluşturma, boyut seçimi | Yok; plan seçmek yeterli (512 MB / 0.1 CPU), disk görünmez |
| `apt install python3-venv git` | `.python-version` ile çalışma zamanı seçilir, platform kurar |
| `git clone` + `pip install -r requirements.txt` | Platform depoyu çeker, build command'ı çalıştırır |
| systemd servisi (`Restart=always`) | Platform süreci izler, çökerse yeniden başlatır |
| Güvenlik grubu / port açma | Yalnızca HTTPS dışarı açık, port `$PORT` ile verilir |
| HTTPS (Nginx + Let's Encrypt) | `onrender.com` adresinde otomatik sertifika |
| `journalctl -u sure` | Panelde Logs sekmesi |
| SSH → `git pull` → restart | `git push` → otomatik dağıtım (Auto-Deploy) |
| İşletim sistemi yamaları | Sağlayıcı |
Bedeli: ücretsiz planda uyku modu (soğuk başlatma), sınırlı CPU/RAM, işletim sistemine erişim yok.

Sunum öncesi ısınma: oturumdan ~2 dk önce adresi açın (uyku modu demoyu geciktirmesin). Sunum bitince gereksiz kaynakları kapatın (Suspend/Delete).
