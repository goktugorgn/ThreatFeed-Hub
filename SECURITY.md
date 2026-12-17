# Güvenlik politikası

Güvenlik açığını depo yöneticisine GitHub Private Vulnerability Reporting üzerinden özel olarak iletin. Bu özellik kapalıysa kuruluşunuzun özel güvenlik kanalını kullanın. Açık bir issue içine müşteri verisi, gerçek gösterge, token, yayınlanmamış güvenlik açığı veya özel liste eklemeyin. Sürüm, etki ve ayrılmış test adresleriyle tekrar üretim adımlarını paylaşın.

- SGB için yalnızca izinli HTTPS hedefi kullanılır. TLS sertifikası doğrulanır. Hedef IP çözümlemesi kontrol edilir. Yönlendirme izlenmez. IOC’lere bağlantı veya DNS sorgusu yapılmaz.
- Yerel klasörlere yazma hakkını uygulama kullanıcısıyla sınırlayın. Sembolik bağlantı kontrolleri, başka bir kullanıcının aynı anda yazabildiği bir üst dizini güvenilir yapmaz. Özel listeler ve bildirim sırları Git kapsamı dışında kalmalıdır.
- Kaynak verisi ve URL yolları hassas bilgi içerebilir. Genel envanter, özel kurallarla filtrelenmiş özgün kaynak kayıtlarını da içerir. Hassas kurumsal listeler için ayrı ve kapalı ortam kullanın. Yayın öncesinde veri sınıflandırması yapın.
- SHA-256, kapsam ve tutarlılık kontrolleri kaynak zehirlenmesini bütünüyle önlemez. Kaynak değişimlerini ve yanlış pozitifleri izleyin. İstisnaları gözden geçirin. Üretime önce gözlem modunda alın.
- Yazma iznine sahip iş akışını varsayılan dal ile sınırlayın. GitHub Secrets kullanın. Bağımlılıkları ve eylem kimliklerini düzenli inceleyin. İmza ve bağımsız dış güncellik izlemesi yüksek güven gerektiren ortamlarda eklenmelidir.
