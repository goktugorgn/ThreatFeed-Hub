# İlerleme, kanıtlar ve açık işler

## 18 Aralık 2026 itibarıyla

- [Saatlik GitHub çalışması](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50149900932) ve [Cloudflare yedek çalışması](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50173554227) için senkronizasyon, paket, dağıtım ve README işleri geçti. Zamanlama gecikmeleri izlenmeli.
- [İlk Lite yayını](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50178345755) sekiz üründe 33 set üretti. [Kapsam açıklamalarıyla sonraki yayın](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50180362935) sırasında dört görünüm ve üç TSİ aralığı canlıda kontrol edildi. 34 Lite dosyasının Pages ve RAW kopyaları aynı manifestle eşleşti. Önceki yayınların sayıları aşağıda tarihsel kanıt olarak tutulur.

## Tamamlanan uygulama

| Kapsam | Gözlenen sonuç ve kanıt |
| --- | --- |
| Temel işlem hattı | SGB ve yerel dosya, tam ve artımlı tarama, merkezi ayarlar, doğrulama, envanter. [Kaynak kod](../src/threatfeed) |
| Yayın güvenliği | Tekrarlı tarama, eksik sayfa, şema hatası, disk, kilit, istisnalar, geri alma ve son sağlam yayının korunması. [Testler](../tests) |
| Otomasyon | [İlk CI](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50007802927) Python 3.12 ve 3.14 için 75’er test, derleme ve güvenlik adımlarını geçti. [İkinci CI](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50008463833) sabit tarih sınırını da sınadı. |
| Ürünler | Varsayılan tüm desteklenen profiller (Sophos, FortiGate, Palo Alto, WatchGuard, OPNsense, pfSense, AdGuard Home, Pi-hole), ürün sınırlarına göre parçalar ve açık doğrulama sınırları. [Ürünler](../docs/vendors.md) |
| Arayüz | Türkçe panel, tema, mobil, kopyalama, indirme ve hata görünümü yerel Chrome’da sınandı. [Tarayıcı testi](../scripts/browser_test.py) |
| Ölçüm | Sentetik tam tarama 1.000.000 kayıt, artımlı işlem 10.000 ekleme. [Koşullar ve ölçümler](../docs/report.md) |
| Devir | [Bellek rehberi](README.md), [günlük](audit.jsonl), çevrimdışı bağlam üretimi, önceki Git sürümüne göre doğrulama ve CI. |

## Canlı yayın kanıtı

[İlk tam tarama](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50007802908) kaynak toplamı değiştiğinde güvenli biçimde durdu. [İkinci çalışma](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50008463882) kalite denetimlerinden geçti. İlk yayının karşılaştırma değerleri aşağıdadır.

| Ölçüm | Değer |
| --- | --- |
| `feeds` commit | `e26dd01f8843ee370fd92938d69f748a7de48a02` |
| Yayın kimliği | `421963eb6184493fa1409e0934d3aedd` |
| Manifest SHA-256 | `93391de333c44905c279b108652357c7f8828f82d669a1317ffd7873a0f53329` |
| SGB imleci | `2026-12-17T08:16:55.800007+00:00` |
| İndirilen / geçerli / geçersiz | 512.127 / 511.474 / 653 |
| Alan adı / IPv4 / URL | 485.484 / 19.022 / 6.927 |
| Bağımsız kontrol | 60 dosyanın tamamında SHA-256, bayt ve satır sayısı eşleşti. Alan adı, IPv4 ve ilk Sophos IPv4 parçası RAW üzerinden de doğrulandı. |

Sonraki yayınlarda bu sayılar değişebilir. Güncel sonucu aynı commit üzerinden incele.

## Güvenlik düzeltmesi sonrası yayın

[İlk denetim](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50011415987) tek bir dış URL’nin altı tarihsel kopyasını işaretledi. Parametrelerin geçerliliği denenmedi. [K11](decisions.md) sonrasında aynı envanter [Actions ile yeniden işlendi](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50012535684). İki URL çıkarıldı. [CI](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50012535771) iki Python sürümünde 99’ar test, %96 kapsam ve başarılı güvenlik taraması bildirdi.

| Ölçüm | 17 Aralık 2026 08:41 UTC |
| --- | --- |
| `feeds` commit | `4ab03c9344d54576587cda76a61b5a850c7b19b9` |
| Yayın kimliği | `b80b20ac6d4043709fc9131bdf1af4d9` |
| Manifest SHA-256 | `d0fb1f25c4294e26d6985ab53457f184c5e38cda069c523619afc3a99040beed` |
| Toplam / alan adı / IPv4 / URL | 511.431 / 485.484 / 19.022 / 6.925 |
| Kaynak imleci | Önceki tam taramayla aynı. İşlem türü `cached`. |
| Bağımsız kontrol | Son sürümün 60 dosyası manifestle eşleşti. Eski eşleşme dosyalarda yoktu. Ayrı dizin taramasında Gitleaks bulgu bildirmedi. |

## İlk artımlı senkronizasyon

[17 Aralık 2026 tarihli çalışma](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50013739753) elle `delta` modunda başlatıldı. Hacim onayı verilmedi. SGB tek istekte 26 geçerli kayıt döndürdü. Önceki yayına göre üç alan adı eklendi. Çıkarılan ve değiştirilen gösterge sayısı sıfır. 485.487 alan adı, 19.022 IPv4 ve 6.925 URL ile toplam 511.434 göstergeye ulaşıldı. Önceki listeyle bağımsız küme farkı ve manifestteki 60 dosyanın satır, boyut ve SHA-256 kontrolleri geçti.

| Ölçüm | Sonuç |
| --- | --- |
| `feeds` commit | `f666662a8d43c93d37e8abb3d95276ae90c324fe` |
| Yayın kimliği | `7b426d8acaa740d7b2ee2d3596265033` |
| Manifest SHA-256 | `c7ee569fd80865e633daa37bb499d09379ba0876780c63d9cdbff8481d08abaa` |
| Yeni SGB imleci | `2026-12-17T08:48:33.802408+00:00` |
| Son tam tarama | `2026-12-17T08:16:55.800007+00:00` korundu |

### Canlı panel

[Panel](../README.md#dashboard) GitHub Pages üzerinde etkin. Yukarıdaki taramada hem paket hazırlama hem de dağıtım adımı başarılı oldu. HTTPS yanıtı 200, panel durumu sağlıklı ve yayın kimliği aynıydı. Chrome’da 390 piksel görünüm, manifest özeti ve Sophos IPv4 indirmesi doğrulandı. Envanter durumu ve bütünlük dosyası Pages üzerinden 404 döndürdü. Yerel tarayıcı testi otomatik güncellemeyi, filtrelerin korunmasını ve hata sonrası toparlanmayı kapsıyor.

## SGB URL’lerinin geri alınması

[17 Aralık 2026 09:13 UTC tam taraması](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50015760215) ve otomatik Pages dağıtımı başarılı oldu. Geri gelen iki adres, ilk yayın ile filtreli sürüm arasındaki farkla birebir eşleşti. İkisi de envanterde, birleşik listede, URL listesinde ve Sophos URL parçasında bulundu. RAW ve Pages URL dosyalarının özetleri manifestle eşleşti. Altı genel Gitleaks uyarısının tamamını kaynak ve parametre konumuyla doğruladık. İlke [K13](decisions.md) ile kayıtlıdır.

| Ölçüm | Değer |
| --- | --- |
| `feeds` commit | `43f01e245000e9672fad562ceae39cec3fa8d8d5` |
| Yayın kimliği | `c870f67ce06c438bb6427f22020f0ec9` |
| Manifest SHA-256 | `805dd575fa24f55326f3dfc96f19671b2ece2fc942a1d7e32dc196939411bd2c` |
| Toplam / alan adı / IPv4 / URL | 511.436 / 485.487 / 19.022 / 6.927 |
| Eklenen / silinen / değiştirilen | 2 / 0 / 0 |
| SGB imleci | `2026-12-17T09:00:45.737828+00:00` |

## GitHub README Dashboard özeti

[İlk kontrol](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50019721650) ve [Pages yeniden dağıtımı](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50019757778) başarılı. Bu yeniden dağıtım zaten doğrulanmış paketle elle başlatıldı. README sayılarını değiştirecek fark bulunmadı. Özet yalnızca sayısal verileri kullanır. Açılır ayrıntılar ve canlı Dashboard bağlantıları GitHub üzerinde sınandı. Satır dışındaki kullanıcı düzenlemelerini koruma, bozuk sayaç ve işaretler, sayılar değişmediğinde aynı içerik üretme testleri [test dosyasında](../tests/test_readme_dashboard.py) bulunur.

## Çoklu ürün ve belge güncellemesi

[17 Aralık 2026 11:29 UTC artımlı çalışması](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50041993544) sonrasında `feeds` ucu `e72f41c547b07a74e4d1bc61cce8fa5baa38ce03` (`revision` `d434466732e64f109664399f8d1b4414`, `511.458` gösterge), `main` üzerinde `pages / readme` commit’i `661e2d8` olarak doğrulandı. Ardından `01d7f6a` ile 8 ürün profilinin tamamı ürün bazlı dosya/satır sınırlarıyla etkinleştirildi ve [GitHub CI çalışması](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50045675572) (`ci.yml` + güvenlik) `success` olarak tamamlandı.

## Sıradaki doğrulamalar

| Öncelik | İş ve kabul ölçütü |
| --- | --- |
| 1 | Sonraki otomatik çalışmada GitHub ve Cloudflare tetiklemelerini ayır. Aynı dönemde gereksiz ikinci yayın olup olmadığını kontrol et. Kaynak imleci yalnızca başarıda ilerlemeli. Silme olmayan artımlı taramada önceki kayıtların kaybolmadığını, aynı SHA üzerindeki dosya ve manifest uyumunu denetle. |
| 2 | Günlük tam uzlaştırmayı ve beklenmeyen hacim hata akışını izle. Değişen veri miktarını anlamadan hacim onayı verme. Saatlik görevin gecikmesini gerçek başarısızlıktan ayır. |
| 3 | Yetkili test ortamında SFOS 22.0 için URL satırını, Pi-hole düz metin alımını, kapasiteyi ve yenilemeyi ölç. Belgelenmemiş uyumluluk etiketini ancak kanıtla değiştir. |
| 4 | Docker bulunan ortamda imajı derle. Sağlık kontrolü, UID 10001, kalıcı birim ve SIGTERM davranışını kontrol et. Windows yerel kullanımını ayrıca doğrula. |
| 5 | İstenirse genel webhook teslimini ayrıca doğrula. Sonraki seçenekler imzalı manifest, disk saklama politikası ve dış güncellik izlemesidir. |

## Bilinen işletim sınırları

GitHub RAW önbelleği eski bir sürümü döndürebilir. Karşılaştırma için commit'e sabitlenmiş adres kullanın. SGB tek zamanlı görüntü garantisi sunmaz. Yayın tarihi eski kayıt düzeltmelerini göstermeyebilir. Taramanın bütünlük denetimlerini gevşetmeyin. Durum hatasında son tutarlı yayın korunmalı, hata bilgisi Actions geçmişinden alınmalıdır.
