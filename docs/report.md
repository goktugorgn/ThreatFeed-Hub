# Teslim ve doğrulama raporu

17 Aralık 2026 • macOS • Python 3.14.11 • yerel sürüm 0.1.0

## Sonuç

Python paketi, SGB ve yerel TXT adaptörleri, SQLite çalışma envanteri, tam ve artımlı senkronizasyon, kategori ve ürün çıktıları, Türkçe panel ve Git otomasyonu oluşturuldu. Kaynak, zamanlama ve dağıtım ayarları proje sahibinin izin beyanına göre açıktır. Yerel Git deposu main dalında başlatıldı. Uzak depo bağlanmadı, dışarıya gönderim veya üretim cihazı değişikliği yapılmadı.

| Kontrol | Gözlenen sonuç |
|---|---|
| pytest | 75 test geçti. Kaynak paketinin satır kapsamı %96, senkronizasyon %97, yayın modülü %100 |
| Hata senaryoları | 429, 5xx, zaman aşımı, bozuk JSON, şema, tekrar, sayfa kayması, eksik sayfa, boş kaynak, hacim, disk, kilit, sembolik bağlantı ve Git gönderim hataları sınandı |
| Git | Geçici yerel depolarda ilk yayın, ikinci sürüm, geri alma, Pages için ayrı paket ve çakışma kontrolleri sınandı |
| Paket | Kaynak arşivi ve wheel derlendi. Kurulu komutla çevrimdışı yedi gösterge ve 59 TXT dosyası doğrulandı. Python 3.15.3 üzerinde de paket kurulumu, API kontrolü ve çevrimdışı deneme yapıldı |
| Arayüz | Chrome’da 1360×980 koyu ve 390×850 açık görünüm incelendi. Ürün filtresi, arama, kopyalama, TXT indirme, grafik, sağlık sekmesi ve metadata erişim hatası sınandı |
| Canlı API | İki kayıtlık CLI kontrolünde ilk olarak 512.125, son kontrolde 512.126 toplam kayıt bildirildi. Sayfalama, alan türleri, kategori sözlüğü ve bazı filtreler ayrı sınırlı sorgularla incelendi. [Ayrıntılar](threat-sources.md) |
| Statik kontroller | Ruff, biçim, mypy, Bandit (orta ve yüksek önem), actionlint, YAML ve pre-commit yapılandırma denetimleri geçti. Gitleaks proje dosyalarında gizli bilgi bulmadı |
| Bağımlılıklar | pip-audit taramasında incelenen geliştirme ortamı ve doğrudan sürümlerde bilinen açık bildirilmedi. Bu yalnızca tarama tarihini kapsar |

## Sentetik ölçüm

`PYTHONPATH=src python scripts/benchmark.py --count 1000000` kullanıldı. Girdi SGB biçimli test sayfalarındaki benzersiz örnek alan adlarıdır. Ağ ve dashboard kopyalama kapalıdır. Genel listeler, kategori, Sophos parçaları, yerel yayın ve doğrulama dahildir. Tek koşu üretim kapasitesi taahhüdü değildir.

| İşlem | Son gösterge | Duvar saati | CPU | Süreç tepe belleği |
|---|---:|---:|---:|---:|
| Tam | 1.000.000 | 25,54 s | 25,38 s | 481,38 MiB |
| Artımlı, 10.000 yeni | 1.010.000 | 20,84 s | 20,74 s | 835,84 MiB |

İki işlem aynı süreçte ölçüldü. Bellek sütunu o ana kadarki en yüksek RSS değeridir. Delta envanteri geri okur ve tüm listeleri yeniden denetler. Gerçek veri dağılımı, ağ, API bekleme süreleri, cihazlar ve Git gönderimi farklı sonuçlar verebilir.

## Üretim öncesi kontrol listesi

- [ ] Yazılı izin kapsamının hedef depo, geçmiş, veri dönüştürme ve dağıtım yöntemini kapsadığını kurum içinde teyit edin. Atıf bilgilerini koruyun.
- [ ] [Depo ve izin adımlarını](github-actions.md) tamamlayın. İlk kontrollü çalışmadan önce zamanlamanın açık olduğunu hesaba katın.
- [ ] Tam denemede örnek sayıları, alanları, geçersiz oranını ve parça sayısını inceleyin. Tam yayın sonrasında SHA-256 değerlerini ve bağımsız bir istemciden RAW erişimini doğrulayın.
- [ ] Artımlı güncelleme ve günlük uzlaştırmayı izleyin. İstisnaları ve önceki sürüme dönüşü bir test deposunda sınayın.
- [ ] Cihazın firmware, lisans ve kapasitesini [ürün matrisinden](vendors.md) kontrol edin. Önce izleme moduyla doğrulayın.
- [ ] Güncellik için harici izleme, disk takibi, hata bildirimi ve müdahale sorumlusu belirleyin.

## Doğrulanmamış alanlar ve sonraki adımlar

Canlı tam tarama veya bütün SGB filtreleri sınanmadı. Değişiklik ve silme imleci ile tek zamanlı görüntü garantisi yoktur. GitHub-hosted Actions, Pages, gerçek webhook teslimi, fiziksel güvenlik ürünleri, Windows ve Python 3.12 çalıştırılmadı. Docker bu makinede kurulu değildi. Compose YAML sözdizimi incelendi. İmaj derlemesi ve konteyner sağlığı doğrulanmadı.

İlk öncelikler test deposunda canlı tam ve artımlı çalışma, SFOS 22.0 URL satırı doğrulaması, Pi-hole ayrıştırma testi ve gerçek kota ölçümüdür. Daha sonra imzalı manifest, dışarıdan güncellik alarmı, saklama politikası, daha kapsamlı genel son ek denetimi ve izinleri bağımsız doğrulanmış ek adaptörler değerlendirilebilir.
