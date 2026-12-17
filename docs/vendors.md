# Ürün biçimleri ve sınırlar

17 Aralık 2026 tarihinde erişilen üretici belgelerine göre sınırlı bir alt küme uygulanır. Paneldeki **belgelenmiş biçim** ibaresi dosya biçimi içindir. Cihaz, sürüm, toplam kapasite ve abonelik ayrıca teyit edilmelidir. Tüm çıktılar satır başına tek kayıt içerir. Yorum, joker, aralık ve yeni URL şeması üretilmez. Adres olarak HTTPS RAW kullanılır. İçerikteki URL şeması ile indirme bağlantısının şeması farklı kavramlardır.

| Ürün ve ayar anahtarı | Bu sürümde üretilen dosyalar | Doğrulanan özellikler ve sınırlar |
|---|---|---|
| [Sophos Firewall 22.0](sophos.md) • sophos | IPv4, alan adı, deneme amaçlı URL | Xstream Protection. Cihaz kotası geçerli. CIDR, IPv6 ve wildcard yok. URL satırında protokol davranışı belirsiz |
| [FortiOS 7.6.4](https://docs.fortinet.com/document/fortigate/7.6.4/administration-guide/9463/external-feeds) • fortigate | Alan adı, IPv4 ve IPv6 ayrı TXT (≤100 bin satır, ≤8 MB parçalar) | Tekil harici liste dosyası en fazla 10 MB olabilir; giriş/eski modellerde tek liste sınırı 131.072 satırdır. Harici IP listesi tekil IP, aralık ve alt ağ alabilir. Belgede cihaz sınıflarına göre 128/64/32 MB ve global kapasite sınırları var. [Yenileme](https://docs.fortinet.com/document/fortigate/7.6.4/administration-guide/379433/configuring-an-external-feed) 1–43.200 dakika, varsayılan 5. URL kategorisi üretilmez |
| [PAN-OS EDL](https://docs.paloaltonetworks.com/network-security/security-policy/administration/objects/external-dynamic-lists/formatting-guidelines-for-an-external-dynamic-list) • paloalto | Alan adı, IPv4, IPv6 ve CIDR (≤100 bin satır, ≤8 MB parçalar) | IP ve domain aynı dosyada kullanılamaz. LF satır sonu kullanılır. Alan adında şema bulunmaz. Başta joker desteklenir. Cihaz başına en fazla 30 özel EDL tanımlanabilir; [giriş sınırı modele bağlıdır](https://docs.paloaltonetworks.com/ngfw/help/10-1/objects/objects-external-dynamic-lists). [Beş dakikalık seçenek](https://docs.paloaltonetworks.com/network-security/security-policy/administration/objects/external-dynamic-lists/configure-the-firewall-to-access-an-external-dynamic-list) mevcuttur |
| [WatchGuard Fireware](https://www.watchguard.com/help/docs/help-center/en-us/Content/en-US/Fireware/intrusionprevention/blocked%20_sites_external_list_c.html) • watchguard | IPv4 ve IPv4 CIDR (≤50 bin satır, ≤1,5 MB parçalar) | Statik Blocked Sites veritabanı sınırı 250.000 IP adresidir. HTTP/HTTPS Custom Dynamic Alias dosyaları en fazla 2 MB olabilir; yenileme 20–43.200 dakikadır |
| [OPNsense URL Tables](https://docs.opnsense.org/manual/aliases.html) • opnsense | IPv4, IPv6 (≤50 bin satır, ≤4 MB parçalar) | Satır başına bir adres. # ile başlayan satırlar atlanır. Yenileme ayarlanabilir. Varsayılan Firewall Maximum Table Entries 400.000’dir; PHP bellek ve zaman aşımı sınırları gözetilmelidir |
| [pfSense URL Table IPs](https://docs.netgate.com/pfsense/en/latest/firewall/aliases-types.html) • pfsense | IPv4, IPv6 ve CIDR (≤100 bin satır, ≤8 MB parçalar) | Ağ öneki kabul edilir. Yenileme aralığı gün olarak seçilir, günlük kontrol yapılır. Varsayılan Firewall Maximum Table Entries 400.000’dir; 40.000 örneği sabit üst sınır olarak yorumlanmamalıdır |
| [AdGuard Home](https://adguard-dns.io/kb/general/dns-filtering-syntax/) • adguard | Tam alan adı (tek parça, ≤1 milyon satır) | Düz alan adı yalnızca kendisini kapsar. Alt alanları da engelleyen Adblock gösterimi farklıdır. # ve ! yorum desteklenir; kapasite RAM/CPU ile sınırlıdır |
| [Pi-hole Gravity](https://docs.pi-hole.net/core/pihole-command/) • pihole | Deneme amaçlı düz alan adı (tek parça, ≤1 milyon satır) | Abonelikleri Gravity işler. `pihole -g` ile yenileme yapılabilir. Sabit satır limiti yoktur (bellekle sınırlıdır); sürüm bazlı düz dosya ayrıştırma ayrıntıları yeterince teyit edilmedi. Panel doğrulanmış etiketi göstermez |

Tabloda yer almayan kayıt ve dosya boyutu sınırları, yorum ve joker kuralları, şema ayrıntıları, yenileme aralığı veya lisans koşulları ilgili sürüm için doğrulanamadı. Boş bilgi sınırsız veya ücretsiz anlamına gelmez. Aynı ürünün farklı sürümlerine otomatik olarak genellemeyin. Profil eklemek için [ayarlar](configuration.md) bölümünü izleyin.

## Lite Feed

**Tam (Full)** profilinde tarih sınırı yoktur. Kaynağın hâlen sunduğu ve cihazın desteklediği kayıtlar yıllar önce yayımlanmış olabilir. **Lite 365** son 365 günle sınırlıdır.

Lite için SGB’nin kaydı yayımladığı tarih esas alınır. Örneğin 200 gün önce yayımlanan bir IPv4 adresini bugün tekrar indirsek bile bu adres yalnızca 365 günlük Lite listesine ve tam listeye girer. Kaynakta kaldığı sürece 365 günü geçtiğinde de tam listede kalabilir. Yayın tarihi tek başına tehdidin bugün etkin veya etkisiz olduğunu göstermez.

Tam set cihazın kapasitesini aşıyorsa [Liste gezgini → Lite Feed](https://goktugorgn.github.io/ThreatFeed-Hub/#explorer/lite) bölümünde cihazınızı seçin. Önce 90 günlük kayıt sayısını ve boyutu kontrol edin. Kapasite uygunsa 180 veya 365 güne genişletin. Dönemler iç içedir. Aynı tür için tek bir dönem seçin. Daha eski tehditler kapsam dışında kalır. Dosya büyüklüğü yeni kayıtlarla değişebilir.

| Ürün | Lite türleri |
|---|---|
| Sophos Firewall, FortiGate, Palo Alto | Alan adı ve IPv4, ayrı dosyalarda |
| WatchGuard, OPNsense, pfSense | IPv4 |
| AdGuard Home, Pi-hole | Alan adı |

Örneğin FortiGate için son 90 günün ilk alan adı parçası `feeds/vendors/fortigate/lite-90d/domains-001.txt` yolundadır. **Tüm URL’leri kopyala** seçilen türün bütün parçalarını satır başına bir adres olarak verir. Her adresi ayrı bir abonelik olarak ekleyin. Parça sayısı değişebileceği için manifesti izleyin. Cihazın toplam kapasitesini de kontrol edin.

[Zaman aralığı ve profil ayarları](configuration.md#ürün-profilleri) tüm ürünlerde aynı kurallara uyar. IPv6, CIDR ve URL için ürünün desteklediği tam seti kullanın. URL’den türetilen alan adları Lite’a girmez. Yukarıdaki biçim ve doğrulama sınırları Lite için de geçerlidir.
