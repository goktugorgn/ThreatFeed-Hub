# Proje özeti

ThreatFeed Hub, SGB zararlı bağlantı API’sini ve yerel TXT kaynaklarını güvenlik duvarları ile DNS filtrelerine uygun listelere dönüştürür. Sürekli çalışan bir sunucu veya harici veritabanı gerektirmeden GitHub Actions üzerinde çalışması hedeflenir. Panel ve belgeler Türkçedir.

## Başarı ölçütleri

- Tüm sayfalar ve kaynak kimlikleri doğrulanır. Hatalı tam tarama, başarılı imleci ve yayımlanan dosyaları değiştiremez.
- Aynı veri, politika ve zaman aralığı aynı liste özetini üretir. Lite döneminden çıkan kayıtlar yeni veri gelmese bile listeyi değiştirebilir. Başka bir kaynakta kalan gösterge korunur. Özel izinler bütün engelleme kurallarından önce uygulanır.
- Zararlı URL yolundan tüm alan adını engelleyen bir kural kendiliğinden türetilmez. Kaynakta olmayan protokol, güven veya zaman bilgisi uydurulmaz.
- Ürün sınırına sığmayan liste belirli bir sırayla parçalanır. Sessiz kesme yapılmaz. Ürün biçimi doğrulanmış olsa da donanım testinin ayrı olduğu belirtilir.
- Durum ve envanter başarılı yayınla birlikte kalıcı hale gelir. Eski yayın yeni bir commit ile geri alınabilir. Özel raporlar yayımlanmaz.

## Kapsam ve izinler

Bu kurulumda sahibi SGB için izinli olduğunu bildirdi ve kaynağın açık kalmasını istedi. Kapsam bağımsız doğrulanmadı. [SGB kullanım koşulları](https://siberguvenlik.gov.tr/yasal-uyarilar) ve [veri kaynağı kaydı](../docs/threat-sources.md) geçerlidir. Başka kaynağa izin devretme. MIT yazılım lisansıdır. SGB marka veya kurum onayı iddiası yoktur.

Sistemin kapsamı savunma amaçlı pasif işlemedir. Kaynaktan alınan hiçbir göstergeye HTTP veya DNS doğrulaması yapılmaz. Yeni kaynaklar kendiliğinden etkinleştirilmez. Ek adaptör, canlı cihaz ayarı, Pages dağıtımı ve yeni entegrasyonlar kullanıcıdan gelen hedefe göre ele alınır.
