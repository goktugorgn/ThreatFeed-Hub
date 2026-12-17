# Karar günlüğü

Kararları sabit numarayla ekle. Değişiklikte eski kaydı kaybetmeden yerine geçen kararı ve etkisini belirt. İlk kayıtlar 17 Aralık 2026 tarihli uygulama ve testlerden derlendi.

| No | Karar ve gerekçe | Bedeli ve kontrol |
| --- | --- | --- |
| K01 | GitHub Actions, ayrı veri dalı ve statik panel sürekli sunucuyu gereksiz kılar. | Zamanlama ve RAW önbelleği gecikebilir. Çoklu dosya okurken commit’e sabitle. |
| K02 | SQLite geçici, JSONL kalıcıdır. Kaynak ilişkileri korunur ve binary veritabanı geçmişe girmez. | Artımlı işlem de envanteri okur. Yerel sürüm ve Git boyutunu izle. |
| K03 | URL yolunu koru, tam alan adını varsayılan listeye taşıma. İzin kuralları özel engeller dahil önceliklidir. | Alan adını tümden engellemek için ayrı inceleme gerekir. |
| K04 | Adayı eksiksiz doğruladıktan sonra yerel işaretçiyi değiştir. Uzak dalı yalnızca ileri taşı. | Disk kesintileri ve DAG geçmişi için bağımsız yedek ve dal koruması gerekir. |
| K05 | SFOS 22.0 öncelikli. Ürün parçaları kritik seviye, güven ve değere göre sıralanır. | Parça bölme toplam cihaz kapasitesini artırmaz. Onaysız biçimleri işaretle. |
| K06 | SGB ve yeniden dağıtım proje sahibinin izin beyanı ile açık. Atıf durum ve panelde korunur. | İzin farklı depolara taşınamaz. Hassas içerik açık Git geçmişinde kalır. |
| K07 | Türkçe belgeler, kullanıcı görselleri ve gerçek CI sonucuna bağlı rozet kullanılır. | SVG sürüm rozeti ve paket sürümü birlikte güncellenir. |
| K08 | İlk taramada kaynak kayıt sayısı değişti. Tüm sayfalara işlem başlangıcıyla sabit tarih üst sınırı eklendi. | API anlık görüntü garantisi vermiyor. Sayfalama kontrolleri devam eder. İlk düzeltme `3123e01`. |
| K09 | Model bağımsız Markdown ve SHA-256 zincirli JSONL günlük aynı depoda tutulur. | Elle özet gerekir. Git geçmişi ile karşılaştırma yapılmalıdır. Özet zinciri dijital imza değildir. |
| K10 | İlk tam yayını tekrar denemek için kullanılan geçici commit mesajı tetikleyicisi kaldırıldı. | Yeni depoda ilk gönderim, saatlik zamanlama ve elle çalıştırma korunur. Sonraki kod gönderimleri tarama başlatmaz. |
| K11 | İlk yayında tek bir SGB oltalama URL’sinin sorgusu altı konumda gizli bilgi uyarısı üretti. Parametreleri silerek hedefi genişletme. Hassas parametreli URL’yi eski envanterden ve yeni girdiden tamamen çıkar. | Eski commit geçmişte kalır. Yalnızca bu commit'in altı konumu kural ve satır numarasıyla kayıtlıdır. Yeni Git geçmişi ile Actions yayın adayını ayrı tara. Aday taraması başarısızsa gönderme. |
| K12 | Her başarılı canlı senkronizasyondan sonra yeniden kullanılabilir Pages iş akışını çağır. Açık panelde yayın kimliğini dakikada bir kontrol et. | Denemeler dağıtıma gitmez. Paketleme ile dağıtımın yetkileri ayrıdır. Pages başarısızlığında aynı yayını elle yeniden dağıt. |
| K13 | Kullanıcı isteğiyle K11’in token filtresi SGB kaynaklı göstergeler için kaldırıldı. Tam adresleri koru. Gitleaks uyarısını ilgili sürümün SGB envanteri ve parametre konumuyla doğrula. | Sabit satır istisnaları kaldırıldı. Kaynak dışındaki eşleşmeler ve farklı gizli bilgi kuralları yayını engeller. SGB parametrelerinin işlevi doğrulanmadı. İçerikleri ziyaret etme. |
| K14 | GitHub README içinde iframe çalışmadığı için Dashboard özetini yerel HTML tablosu, açılır bölümler ve canlı bağlantılarla göster. | Başarılı Pages dağıtımı sonrasında yalnızca sayı değiştiğinde varsayılan dala README commit’i gönderilir. Korumalı dal veya eşzamanlı değişiklik işlemi durdurabilir. |
| K15 | İlk iki saatlik fırsatta GitHub zamanlayıcı olayı kaydedilmedi. Saatlik hedefi koru, 47. dakikada bir yedek kontrol daha yap. Zamanlanmış işte bütün kaynaklar güncelse istek ve yayın yapma. | Ek Actions çalışması vardır. İkisi de aynı GitHub zamanlayıcısına bağlıdır. Kullanılan imleç kaynak zamanıdır. Pages yalnızca başarılı Git gönderiminden sonra çalışır. |
| K16 | Tüm desteklenen güvenlik duvarı ve DNS filtresi profilleri (`sophos`, `fortigate`, `paloalto`, `watchguard`, `opnsense`, `pfsense`, `adguard`, `pihole`) `config/settings.toml` içinde ürün bazlı dosya boyutu ve satır sınırlarıyla etkinleştirildi. | `feeds` dalındaki dosya ve parça sayısı artar. FortiOS (10 MB / 131.072 satır), WatchGuard (2 MB dinamik alias), PAN-OS (30 EDL / LF) ve OPNsense/pfSense bellek sınırları gözetildi; fiziksel cihaz testleri yapılmamıştır. |
