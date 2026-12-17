# Sophos Firewall • SFOS 22.0

[Üçüncü taraf tehdit listesi kurulumu](https://docs.sophos.com/nsg/sophos-firewall/22.0/Help/en-us/webhelp/onlinehelp/AdministratorHelp/ActiveThreatResponse/ConfigureFeeds/ThirdPartyThreatFeeds/ConfigureThirdPartyThreatFeeds/index.html), [lisans tablosu](https://docs.sophos.com/nsg/sophos-firewall/22.0/help/en-us/webhelp/onlinehelp/AdministratorHelp/ActiveThreatResponse/Requirements/Licenses/index.html) ve [kapasite yönetimi](https://docs.sophos.com/nsg/sophos-firewall/22.0/help/en-us/webhelp/onlinehelp/AdministratorHelp/ActiveThreatResponse/ConfigureFeeds/ThirdPartyThreatFeeds/ManageThirdPartyThreatFeeds/index.html) esas alınmıştır. Cihaz üzerinde denenmedi.

## Kurulum sırası

1. Cihazın SFOS sürümünü ve **Xstream Protection** paketini doğrulayın. **Active threat response → Third-party threat feeds** ekranındaki toplam gösterge ve depolama kotasını inceleyin. Kullanılabilir alan modele göre değişir.
2. Panelde **Liste gezgini → Cihaz setleri** bölümünden Sophos’u seçin. Tam listede tarih sınırı yoktur. Kapasite yetmiyorsa [Lite Feed](vendors.md#lite-feed) bölümünde kaynak yayın tarihine göre son 90, 180 veya 365 günün kayıtlarını seçebilirsiniz. `feeds/vendors/sophos/full/ipv4-001.txt` ve `domains-001.txt` ile başlayın. Birden çok parça varsa her parça için ayrı tanım gerekir. Toplam kapasiteyi kontrol edin. Bölme işlemi cihazın toplam kotasını artırmaz.
3. **Add** ile tanım ekleyin. İlk denemede **Monitor** seçin. IP için **IPv4 address**, alan adları için **Domain** seçin. Düz metin dosyasının HTTPS RAW bağlantısını girin. Her satırda tek gösterge vardır. Genel karma listeyi kullanmayın.
4. Açık RAW için **No authentication** seçin. Sunucu sertifikası doğrulamasını etkinleştirin. Kimlik doğrulaması gerektiren özel dağıtımda korumalı bir hizmet ve cihazın desteklediği kimlik mekanizmasını kullanın.
5. Cihazın sunduğu sorgulama sıklığını seçin. XGS 87/87w, 88/88w ve 107/107w için belgede yalnızca 24 saat, 7 gün ve 30 gün seçenekleri bulunur. Her cihazda saatlik yenileme beklemeyin.
6. İçe alınan gösterge sayısı, hata günlükleri ve kota kullanımını manifestle karşılaştırın. Yanlış pozitifleri, istisnaları ve bütün parçaları denetleyin. Engelleme kararı kurumun değişiklik yönetimi sürecinden geçmelidir.

## Biçim sınırları

SFOS 22.0 IPv4, alan adı ve URL türlerini ayrı ayrı tanımlar. IPv6, IP aralığı, ağ/CIDR, joker alan adı ve düzenli ifade desteklenmez. Üretilen dosyalarda yorum bulunmaz. URL satırındaki şema gereksinimi, yorum davranışı ve tüm modeller için geçerli tek kayıt veya bayt üst sınırı doğrulanamadı. `urls-001.txt` özgün URL biçimini koruyan bir adaydır. Doğrulanmış uyumluluk etiketi almaz. URL kayıtları üzerinden alan adının tamamını engellemeyin.

Varsayılan 50.000 satır, 8.000.000 bayt ve en fazla 64 parça proje ayarıdır. Donanım kapasitesine göre `[vendors.sophos]` bölümünü düzenleyin. Kota yetmiyorsa örneğin `profiles = ["phishing", "c2"]` kullanın. Kapsam daralmasını belgeleyin.
