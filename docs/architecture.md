# Uygulama planı ve mimari kararlar

**17 Aralık 2026.** Sırasıyla kaynak sözleşmesi ve çekirdek işlem hattı, doğrulama ve atomik yayın, Git otomasyonu, ürün profilleri, Türkçe panel ve işletim araçları geliştirildi.

## Veri akışı

1. TOML anahtarları ve sınırları doğrulanır. Tek yazıcı kilidi alınır. Yeni bir geçici dizin ve SQLite işlem veritabanı oluşturulur.
2. Varsa `current` bağlantısının yalnızca aynı kökteki bir sürüme gittiği denetlenir. Önceki sürümün dosya özetleri ve manifesti doğrulanır. Durum güvenilir değilse artımlı tarama iptal edilir. Önceki genel TXT satır sayıları hacim denetiminde kullanılmaya devam eder.
3. Seçilen adaptör sayfaları sırayla işler. SGB kayıt anahtarı kaynak adı ile kayıt kimliğinin birleşimidir. Dosya kaynağında satırın özeti kullanılır. Tam taramada seçilen kaynağın eski kayıtları yeniden oluşturulur. Artımlı işlem aynı kimliği günceller ve sonuçta görünmeyen kayıtları taşır. Birden fazla kaynaktan gelen aynı gösterge ortak çıktı satırına dönüşür. Farklı kategori ve kaynak ilişkileri kaybolmaz.
4. İzin kuralları kaynak verisinden ayrı değerlendirilir. Kullanıcının engel kayıtları da aynı kontrolden geçer. Genel dosyalarda sıralanmış benzersiz değerler, ürün listelerinde ise öncelik sırası kullanılır. Kategoriler hem özgün kod hem güvenli dosya adıyla temsil edilir. Bilinmeyen koddan dosya yolu türetmek için SHA-256 öneki kullanılır.
5. Tarihçe, durum, envanter, metrikler ve manifest aday dizinde hazırlanır. SHA-256, bayt ve satır sayıları, türler, kategori toplamları ve yayın kimlikleri denetlenir. Boş bir tür dosyasına `empty` işareti verilir. Boş bir tam kaynak veya boş birleşik envanter yayımlanamaz.
6. Geçerli aday `releases/<kimlik>` altına taşınır. Geçici sembolik bağlantı tek `os.replace` işlemiyle `current` olur. Kesinti sırasında eski işaretçi korunur. Aynı dosya sistemi gerekir. Bu model işletim sistemi çökmesine karşı fiziksel disk yazma garantisi vermez.
7. GitHub'da yayın dizini bağımsız bir Git ağacına çevrilir. Yalnızca başarılı hızlı ileri sarma uzak dalı değiştirir. Yerel `private` altındaki eşleşme raporları ve geçici SQLite dosyası eklenmez.

## Neden SQLite ve JSONL?

Sıralama, birleştirme ve kaynak bazındaki farklar diskte yapılır. SQLite dosyasını her saat Git'e göndermek yerine veriler kaynak ve kayıt kimliğine göre sıralanmış, en çok 12.000 satırlık JSON dizileri biçiminde saklanır. Her satır bir IOC kaydıdır. Sütun sırası [IOC sınıfında](../src/threatfeed/models.py) tanımlıdır. Sıra veya anlam değişirse şema sürümünü yükseltin. Salt okunur kayıtlar aynı alınma zamanını korur. Değişmeyen TXT ve envanter için dosya sistemi destekliyorsa sabit bağlantı kullanılır. Eski dosyaları yerinde düzenlemeyin.

Durum kalıcıdır. Kimlik, kaynak başarı zamanları, tam ve artımlı imleçler, sayımlar, süre ve özetler aynı yayındadır. `attempted` başarılı yayını oluşturan girişim zamanıdır. Sonraki başarısız denemeler iş akışı geçmişinde ve günlüklerde kalır. Başarısız girişimi göstermek için geçerli yayının durumu değiştirilmez.

Kök envanterde alınan özgün sınıflandırma ve yayıncı saklanır. Kaynak sağlamadıysa güven, ilk ve son görülme boş kalır. Eklenen ve silinen sayıları politika öncesi benzersiz göstergeleri, değiştirilmiş sayısı aynı kayıt kimliğindeki içerik farklarını, panel toplamı politika sonrası benzersiz göstergeleri anlatır. Çoklu kategorilerde toplamlar üst üste binebilir. Kaynak kartları ham geçerli kayıt sayısını gösterir. En fazla 720 başarılı işlem saklanır. Yerel sürümlerde otomatik silme yapılmaz.

## Tutarlılık sınırları

Yayın kimliği rastgele bir UUID, manifest kimliği ise manifest baytlarının SHA-256 özetidir. `seal.json` kendi dışındaki dosyaların göreli yollarını ve özetlerini içerir. Bunlar bozulma denetimidir. Yetkili bir saldırganın tüm ağacı yeniden yazmasına karşı kriptografik imza sağlamaz. Dal koruması, erişim denetimi ve gerekirse harici imza doğrulaması kullanın.
