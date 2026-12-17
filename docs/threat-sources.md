# SGB kaynak sözleşmesi

Kaynak T.C. Cumhurbaşkanlığı Siber Güvenlik Başkanlığı [Zararlı Bağlantılar](https://siberguvenlik.gov.tr/zararli-baglantilar) hizmetidir. [Swagger arayüzü](https://siberguvenlik.gov.tr/api/), [OpenAPI 1.1 tanımı](https://siberguvenlik.gov.tr/api/openapi.yaml), [kategori sözlüğü](https://siberguvenlik.gov.tr/api/address-description/index) ve [resmî SSS](https://siberguvenlik.gov.tr/sss) incelendi.

## 17 Aralık 2026 tarihli kontroller

`GET https://siberguvenlik.gov.tr/api/address/index` TLS doğrulaması ile çalıştı. Kimlik doğrulama istenmedi. İlk iki örnekle çalışan paket kontrolünde toplam 512.125 kayıt bildirildi. Bu anlık toplam bir alt sınır değildir. Gerçek zararlı adresler `main` kod dalına eklenmedi ve bu adreslere istek gönderilmedi; üretilen canlı engel listeleri ayrı `feeds` dalında yayımlanır.

| Parametre | Sözleşme ve gözlem |
|---|---|
| `type` | OpenAPI türleri domain, url, ip, ip6 ve ip6net. Alan adı, URL ve IPv6 filtreleri örneklendi. ip6net sorgusu boş döndü |
| `desc`, `source`, `connectiontype` | Belgelenmiş dize filtreleri. Her birinin eşleşme davranışı ayrı sınanmadı |
| `criticality_level` | Belgelenmiş 1–10 arası tamsayı. Filtre sınırları canlı sınanmadı |
| `date_gte`, `date_lte` | Tarih ve zaman örnekleriyle sonuçlar değişti. Kesin zaman dilimi, dahil olma sınırı ve güncelleme anı garantisi belirtilmiyor |
| `page`, `per-page` | 1. istek sayfası yanıtta 0, 2. sayfa 1 döndü. 1000 kayıtlık ikinci sayfada 513 sayfa bildirildi. Belgelenmiş aralık 1–9999 |
| `q` | Belgelenmiş arama dizesi. Eşleştirme mantığı sınanmadı |

Üst düzey alanlar `totalCount`, `count`, `pageCount`, `page` ve `models`. Örneklerde `id` ve `criticality_level` tamsayı, `url`, `type`, `desc`, `source`, `date` ve `connectiontype` dizelerdi. `date` saat dilimsiz kesirli saniye içerebiliyor. Satırda beklenen tür veya zorunlu alan değişirse işlem başarısız olur. Geçersiz gösterge oranı ayrı denetlenir. `source` yayıncı kodudur. Adaptör adı ile karıştırılmaz.

Canlı kategori sözlüğündeki PH oltalamayı, BP finansal oltalamayı, MD/MI/MU sırasıyla zararlı yazılım alan adını, IP’sini ve URL’sini, MC komuta merkezini ve CA siber saldırıyı ifade eder. Bir URL örnekleminde protokol olmadan yol bilgisi görüldü. Protokol eklenmez. Alan adı ayrı `url-hosts.txt` dosyasına çıkarılır. Doğrudan alan adı kaydı olmayan URL sunucusu kendiliğinden ana listeye geçmez.

## İmleç ve yük sınırları

İstekler seridir. Varsayılan 5.000 satır, 1 saniye bekleme, 30 saniye bağlantı ve okuma zaman aşımı, üç ek deneme ve 8 MiB sayfa sınırı kullanılır. HTTP 429 ve belirli 5xx yanıtları için artan bekleme ve sayısal Retry-After dikkate alınır. Yönlendirme kabul edilmez. Gzip açıldıktan sonra sınır tekrar uygulanır.

Örnek yanıtta `Cache-Control: private, max-age=3600` gözlendi. Sayfaların ortak bir veri görüntüsünden geldiğine ilişkin garanti bulunmadı. Sayfa numarası, toplam, sayfa boyutu, benzersiz kimlikler ve çok sayfalı sorgularda ilk sayfanın tekrar okunması kontrol edilir. Aynı sayıda kayıtla meydana gelen tüm eşzamanlı değişiklikler saptanamayabilir.

Tarih filtresi açıkken tam ve artımlı tarama, başlangıç anını UTC olarak saniye hassasiyetinde `date_lte` ile her sayfada ve ilk sayfa kontrolünde gönderir. Bu sınır, tarama devam ederken daha yeni tarihli kayıtların sayfalara girmesini önlemeye yardımcı olur. Geri tarihli değişiklikler hâlâ sonuçları etkileyebilir.

Artımlı tarama, önceki başarılı işlem imlecinden örtüşme süresini çıkararak UTC gününü `date_gte` ile gönderir. Bu tarih tüm geriye dönük düzeltmeleri kapsamayabilir. Günlük tam tarama eski değişiklikleri ve silmeleri uzlaştırır. Güvenilir sonuç alınamazsa `date_filter=false` ile tam taramaya dönün ve `interval_minutes` aralığını artırın.

## Haklar

[Resmî yasal uyarılar](https://siberguvenlik.gov.tr/yasal-uyarilar) yeniden dağıtım ve değişiklik için yazılı izin ve kaynak atfı koşulları içerir. Bu kurulumda izin proje sahibinin beyanına dayanır. İzin belgesi ve kapsamı bağımsız doğrulanmadı. Kaynak atfı `metadata/status.json` ile panelde yer alır. İzin metnini veya özel yazışmaları depoya eklemeyin. Başka bir kullanıcının aynı haklara sahip olduğu varsayılamaz.

## URL parametreleri

SGB’den alınan URL’lerde `token` veya adı bu sözcükle biten parametreler, değerleri ve tekrarlarıyla birlikte korunur. Yolu kısaltmak veya parametreyi silmek engelleme kapsamını değiştirebilir. Bu adresler pasif göstergelerdir. Değerlerin geçerliliği sınanmaz.

Yerel kaynaklar, izin ve engel dosyalarındaki token filtresi sürer. Bütün kaynaklarda dolu `apikey`, `password`, `passwd`, `secret` son ekli parametreler ile URL içinde kullanıcı bilgisi reddedilir. [Gitleaks kaynak denetimi](github-actions.md#yayın-öncesi-gizli-bilgi-kontrolü) yayın öncesinde ayrıca uygulanır.
