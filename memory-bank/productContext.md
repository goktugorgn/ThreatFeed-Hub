# Kullanıcı ve ürün bağlamı

## İş akışları

- Ağ yöneticisi **Liste gezgini** üzerinden ürün, tür ve kategori seçer. RAW bağlantısını alır, cihazın kapasitesini kontrol eder ve önce izleme modunda çalışır. Parçalı listelerde tüm numaralar gereklidir.
- İşletim sorumlusu **Sistem sağlığı** ekranında son başarılı yayını görür. Sonraki başarısız girişimleri Actions geçmişinden kontrol eder. Güncellik, kaynakların en eski başarılı kontrolüne göre değerlendirilir.
- Geliştirici önce çevrimdışı örnek ve testleri kullanır. Yerel kuralları açık depoya eklemez. Yeni sağlayıcı için veri hakkı, şema ve hatalı yanıt testleri gerekir.

## Arayüz ve iletişim

- Türkçe ve kısa anlatım kullan. Kod ve makine anahtarları sürümler arasında uyumlu kalmalı. Sahte durum, gösterge veya grafik üretme. Test görüntülerini açıkça etiketle.
- Marka dosyaları kullanıcı tarafından sağlanan `src/media/icon.png` ve adı özellikle bu şekilde kaydedilen `src/media/baner.jpeg`. Ana sayfada banner, Türkçe hızlı başlangıçta ikon, panelde logo ve sekme simgesi kullanılır. Test rozeti ana dalın gerçek CI sonucuna bağlıdır.
- [Ana rehber](../README.md), [Türkçe kısa yol](../README.tr.md), [Sophos](../docs/sophos.md) ve [ürün matrisi](../docs/vendors.md) birlikte güncel tutulur. Sophos önceliklidir. URL satırı ve Pi-hole uyumluluğu bağımsız test gerektirir.

## Liste seçimi

[Dashboard](../README.md#dashboard) üzerinden `#explorer`, `#explorer/categories`, `#explorer/devices` ve `#explorer/lite` açılır. Tam listede yaş sınırı yoktur. Lite, cihazın desteklediği alan adı ve IPv4 türlerine uygulanır. Bir tür için 90, 180 veya 365 günden birini seç. Aynı dönemin tüm numaralı parçalarını ayrı abonelikler olarak ekle. Bir parçayı aramak setin diğer parçalarını gizlemez.

Kaynağın yayın tarihi tehdidin bugün etkin olup olmadığını göstermez. Paneldeki dosya değişim zamanı, kaynak kaydının yayın tarihi ve son taramanın başlangıcı ayrı bilgilerdir.

## Kavramlar

Kaynak kayıt sayısı, benzersiz gösterge sayısı ve politika sonrası yayımlanan satırlar farklı ölçülerdir. Kategoriler çakışabilir. `domains.txt` doğrudan bildirilen adları taşır. `url-hosts.txt` ayrı bir inceleme listesidir. `all.txt` karma tür beklemeyen cihazlara bağlanmaz. Hata sonucu boş tam tarama reddedilir. Belirli bir türün gerçekten boş olması geçerli olabilir.
