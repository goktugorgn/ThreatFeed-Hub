# Yapılandırma başvurusu

[Ana dosya](../config/settings.toml) TOML biçimindedir. Bilinmeyen anahtarlar, geçersiz tipler ve sınırlar reddedilir. `--config` her alt komuttan sonra kullanılabilir. `output` çalışma klasörüne, kural ve dosya kaynakları TOML dizinine görelidir. Actions çalışma alanını geçici bir dizine yönlendirir.

| Ayarlar | Anlamı |
|---|---|
| `project`, `dashboard`, `stale_hours` | Panel başlığı, statik dosyaları üretme, en eski bağlantı için saat sınırı |
| `output`, `state`, `branch` | Yerel kök, sürüm içindeki envanter dizini, Git yayın dalı |
| `level` | DEBUG, INFO, WARNING veya ERROR. `--verbose` ve `--json-log` desteklenir |
| `full_hours`, `overlap_hours` | Tam uzlaştırma aralığı ve artımlı sorgunun geriye dönük payı |
| `min_valid`, `max_records`, `max_bytes` | En az benzersiz gösterge, TXT başına azami satır ve bayt |
| `max_drop`, `max_growth` | Kaynak ve genel liste sayılarında izin verilen oransal azalma ve artış |
| `max_invalid` | Kaynak başına geçersiz kayıt oranı. Tamamı geçersiz bir yanıt reddedilir |
| `special_ips`, `include_url_hosts` | Özel ağları kabul etme ve URL alan adlarını genel alan adı listesine katma. İkisi de varsayılan olarak kapalı |
| `allowlist`, `denylist`, `min_prefix4`, `min_prefix6` | Özel kuralları etkinleştirme, izinli en geniş IPv4 ve IPv6 ağı |
| `webhook_host` | Yalnızca HTTPS hedefinin alan adı. Boş olduğunda bildirimler kapalı |

## Kaynak ekleme

Her `[sources.ad]` tablosu bir kaynaktır. `enabled` alımı, `redistribution` yayın yetkisini belirtir. `terms` izin dayanağını açıklar. SGB URL'si resmî HTTPS adresiyle tam eşleşmelidir. Dosya kaynağında yalnızca aynı dizindeki güvenli bir TXT adı kabul edilir. `types` kabul edilen türler, `min_records` ve `max_records` kaynak envanterinin sert sınırlarıdır. `interval_minutes` otomatik taramanın asgari aralığıdır. `date_filter=false` güvenilmez tarih filtresini devre dışı bırakır.

HTTP için `timeout`, `delay` ve `backoff` saniye cinsindedir. `retries` ilk deneme sonrasındaki ek girişimleri, `page_size` bir sayfadaki kayıt sayısını, `max_response` sıkıştırılmış ve açılmış yanıt için ayrı ayrı geçerli bayt sınırını belirler. SGB sayfası 1–9999 kayıt olabilir. Yerel dosyada da `max_response` uygulanır. Mevcut iki adaptör kimlik bilgisi almaz. Anahtar isteyen yeni bir adaptör için güvenilir hedef, başlık ve `api_key_env` doğrulaması birlikte eklenmelidir.

```toml
[sources.kurum]
enabled = true
adapter = "file"
endpoint = "private-list.txt"
terms = "Kurum içi kullanım"
redistribution = false
interval_minutes = 60
types = ["domain", "ipv4", "ipv6", "ipv4-cidr", "ipv6-cidr", "url"]
```

Yerel kullanımda yukarıdaki dosyayı TOML yanına koyun. Her satıra tek değer yazın. SGB'yi istemiyorsanız kendi kopyanızda `sources.sgb.enabled=false` yapın. Dağıtımı onaysız bir kaynak etkinse GitHub yayını durur.

## İstisnalar ve özel engeller

`allowlist/` ve `denylist/` altında `domains.txt`, `ipv4.txt`, `ipv6.txt`, `networks.txt`, `urls.txt` okunur. Boş ve # ile başlayan satırlar atlanır. Alan adı kuralı tam eşleşir. `*.example.org` yalnızca alt alanları kapsar ve yalnızca izin listesinde kullanılabilir. Kökü ayrıca yazın. Başında nokta bulunan kurallar reddedilir. Genel son ekler için yerleşik kontroller sınırlıdır. Wildcard kuralını eklemeden önce etki alanını inceleyin.

İzin verilen bir domain aynı sunucunun URL’lerini de eler. İzinli bir IP ile çakışan CIDR bütünüyle elenir. Daha dar kurallara otomatik bölünmez. İzinler özel engellerden önce uygulanır. Yerel eşleşme raporu `var/private/<yayın>.jsonl` içinde gösterge ve kural çiftlerinden oluşur. Ham kural dosyaları Git dışında kalır. Özel verileri açık yayın ile birleştirmeyin. İstisnaların etkisi, ham envanter ve yayın karşılaştırıldığında anlaşılabilir.

## Ürün profilleri

```toml
[vendors.fortigate]
profiles = ["full", "lite-90d", "lite-180d", "lite-365d", "phishing", "financial-phishing", "malware", "c2", "critical", "high-confidence", "custom"]
categories = ["MI", "MC"]
critical = 9
confidence = 90
records = 25000
bytes = 4000000
shards = 32
```

Varsayılan sekiz üründe `full` ve üç [Lite profili](vendors.md#lite-feed) açıktır. Bir ürünün `profiles` dizisinden kullanmadığınız dönemleri kaldırabilirsiniz. Örneğin `["full", "lite-90d"]` seçimi o üründe tam seti ve son 90 günü üretir. Kaldırılan profillerin adreslerine bağlı cihazları yayın öncesinde kontrol edin.

Ürün profili `full` kayıt yaşına sınır koymaz. `full_hours` ise kaynağın tamamının kaç saatte bir yeniden taranacağını belirler. Örneğin 24 saatlik tarama aralığında da tam listede yıllar önce yayımlanmış kayıtlar bulunabilir.

Lite, senkronizasyonun başlangıç anından geriye doğru 90, 180 veya 365 gün sayar. İki sınır da dahildir. Kaynak yayın zamanı (`published_at`, SGB için `date`) UTC’ye çevrilir. Saat dilimi belirtilmemişse UTC kabul edilir. İndirme zamanı kullanılmaz. Tarihsiz yerel satırlar ve geleceğe tarihli kayıtlar Lite’a girmez. İzin kuralları uygulanır. Aynı gösterge için dönem içinde en az bir uygun kayıt varsa gösterge bir kez yazılır. Her yayında mevcut envanter yeniden süzülür. Artımlı taramada da süresi dolan kayıtlar Lite’tan çıkar. Tam setin kapsamı korunur.

`custom` özgün kategori kodlarını seçer. `critical` kaynak kritikliğini 1–10 ölçeğinde karşılaştırır. `high-confidence` kayıt güven puanını veya açıkça tanımlanmış `default_confidence` yerel politikasını 0–100 ölçeğinde kullanır. SGB güven puanı sağlamaz. Eşik için kanıt yoksa liste boş kalır. Yerel varsayım özgün IOC alanına yazılmaz. Ürünler, doğrudan bildirilen kayıtları alır.

Parçalar azalan kritiklik, azalan güven ve artan gösterge sırasıyla oluşturulur. Bayt veya kayıt sınırında sonraki parçaya geçilir. Parça sınırı yetersizse tüm aday reddedilir. Hiçbir eksik liste yayımlanmaz. Cihaz abonelikleri için manifestteki parça değişikliklerini izleyin.

## Bildirimler

`webhook_host` alanına güvendiğiniz sunucuyu, `THREATFEED_WEBHOOK` ortam değişkenine aynı sunucudaki tam HTTPS URL'sini girin. Yalnızca olay kodu ve uygulama adını taşıyan JSON POST gönderilir. Başarılı tam işlem, uyarı, gecikmiş kaynak ve hata türleri ayrılır. Teslim sorunu yayını geri almaz. Teams, Slack, Discord ve SMTP için özel biçim uygulanmadı. Genel webhook alıcısı kullanın.
