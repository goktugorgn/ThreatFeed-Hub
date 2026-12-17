# Teslim ve doğrulama raporu

17 Aralık 2026 • macOS • Python 3.14.11 • yerel sürüm 0.1.0

## Sonuç

Python paketi, SGB ve yerel TXT adaptörleri, SQLite çalışma envanteri, tam ve artımlı senkronizasyon, kategori ve ürün çıktıları, Türkçe panel ve Git otomasyonu oluşturuldu. Kaynak, zamanlama ve dağıtım ayarları proje sahibinin izin beyanına göre açıktır. [GitHub deposunda](https://github.com/goktugorgn/ThreatFeed-Hub) kod ve proje hafızası `main`, yayınlar `feeds` dalındadır. Üretim cihazlarında değişiklik yapılmadı.

## Canlı yayın ve oturum devri

[İlk tam taramada](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50007802908) kaynak toplamı değişti. Denetimler tutarsız yayını durdurdu. Tüm sayfalara sabit `date_lte` üst sınırı eklendi. [Düzeltmenin CI süreci](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50008463833) ve [yeniden çalıştırılan tam tarama](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50008463882) başarıyla tamamlandı.

17 Aralık 2026 saat 11:29 TRT’de ilk tam tarama 104 istekle 512.127 kayıt okudu. 653 kayıt geçersizdi. 511.433 gösterge yayımlandı. [Yayın kanıtlarında](../memory-bank/progress.md) ilk sürümün kimliği, manifest özeti ve dağılımı yer alır. Ayrı bir Git kopyasında 60 dosyanın tamamı satır sayısı, bayt sayısı ve SHA-256 kontrolünü geçti. RAW üzerinden üç dosya ayrıca denetlendi. Sabit IPv4 bağlantısı ile ilgili commit'in içeriği eşleşti.

[Proje hafızası](../memory-bank/README.md) eklendikten sonra 88 yerel test geçti. İlk yayında tek bir dış URL altı konumda gizli bilgi uyarısı üretti. Değerlerin geçerliliği denenmedi. [Düzeltme sonrasında](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50012535684) mevcut envanter yeniden işlendi. Hassas parametre içeren iki URL çıkarıldı. 511.431 gösterge ve 60 dosya doğrulandı. Yeni yayın dizininde bağımsız Gitleaks kontrolü geçti. İlk commit hâlâ geçmişte yer alır. [Güvenlik kontrolü](github-actions.md#yayın-öncesi-gizli-bilgi-kontrolü) bu kayıt için uygulanan sınırlamayı açıklar.

[İlk filtre değişikliğinin CI çalışması](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50012535771) Python 3.12 ve 3.14 üzerinde 99’ar testi %96 satır kapsamıyla tamamladı. GitHub Actions test rozeti `main` gönderimlerini izler. [Geliştirme rehberi](development.md) ve [yayın rehberi](github-actions.md) çalıştırma adımlarını içerir.

## İlk artımlı yayın ve GitHub Pages

[İlk canlı artımlı çalışma](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50013739753) 17 Aralık 2026’da elle başlatıldı. 26 geçerli kayıttan üç yeni alan adı eklendi. Silinen veya değişen gösterge olmadı. Toplam 511.434 gösterge, 60 liste ve ilerleyen kaynak imleci önceki sürümle karşılaştırıldı. [Ayrıntılar](../memory-bank/progress.md)

Aynı çalışmada [Türkçe panel](https://goktugorgn.github.io/ThreatFeed-Hub/) otomatik yayımlandı. Chrome’da HTTPS yanıtı, yayın kimliği, manifest, mobil görünüm ve Sophos IPv4 dosyası doğrulandı. Envanter ve bütünlük dosyası Pages üzerinden erişilemedi. Açık sekmenin otomatik yenilenmesi ve geçici bağlantı hatasından dönüşü yerel verilerle sınandı.

## SGB URL politikası

Kullanıcı talebiyle SGB kayıtlarındaki token parametrelerini koruyan kaynak kontrolü eklendi. İki eski URL güncel SGB kaynağında özgün değerleriyle eşleşti. Değerler kimlik doğrulamada kullanılmadı. [CI çalışmasında](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50015713007) Python 3.12 ve 3.14 üzerinde 107’şer test geçti, kaynak kapsamı %96 oldu. Geçmişteki altı genel uyarı için dosya, envanter, kural ve konum kontrolleri geçti. Eski sabit satır istisnaları kaldırıldı. [Denetim ayrıntıları](github-actions.md#yayın-öncesi-gizli-bilgi-kontrolü)

[Yeni tam taramada](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50015760215) iki URL geri geldi. Eksilen veya değişen başka gösterge olmadı. 511.436 gösterge ve 60 liste doğrulandı. Hem RAW hem de Pages URL dosyasında özgün iki kayıt ve dosya özeti doğrulandı.

## İlk yerel sürümün ölçümleri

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
- [x] [GitHub Actions](github-actions.md) ile ilk canlı yayını tamamlayın.
- [x] Tam yayın sonrasında sayıları, dosya özetlerini ve bağımsız bir istemciden RAW erişimini doğrulayın.
- [x] İlk artımlı yayını ve otomatik Pages dağıtımını doğrulayın.
- [ ] Zamanlanmış çalışmayı ve günlük uzlaştırmayı izleyin. İstisnaları ve önceki sürüme dönüşü bir test deposunda sınayın.
- [ ] Cihazın firmware, lisans ve kapasitesini [ürün matrisinden](vendors.md) kontrol edin. Önce izleme moduyla doğrulayın.
- [ ] Güncellik için harici izleme, disk takibi, hata bildirimi ve müdahale sorumlusu belirleyin.

## Doğrulanmamış alanlar ve sonraki adımlar

Bazı SGB filtrelerinin davranışı canlı ortamda sınanmadı. Değişiklik ve silme imleci ile tek zamanlı görüntü garantisi yoktur. GitHub Actions üzerinde Python 3.12 ve 3.14 sınandı. Gerçek webhook teslimi, fiziksel güvenlik ürünleri ve Windows doğrulanmadı. Docker bu makinede kurulu değildi. Compose YAML sözdizimi incelendi. İmaj derlemesi ve konteyner sağlığı doğrulanmadı.

Öncelikler saatlik zamanlamanın takibi, SFOS 22.0 URL satırı doğrulaması, Pi-hole ayrıştırma testi ve gerçek kota ölçümüdür. Daha sonra imzalı manifest, dışarıdan güncellik alarmı, saklama politikası, daha kapsamlı genel son ek denetimi ve izinleri bağımsız doğrulanmış ek adaptörler değerlendirilebilir.
