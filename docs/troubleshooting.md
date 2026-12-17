# İşletim ve sorun giderme

| Belirti | Yapılacak kontrol |
|---|---|
| Kaynak veya dağıtım hatası | `threatfeed list-sources` ile etkinlik, kullanım hakkı ve ayar dosyasını denetleyin. Yerel kaynak yolu TOML dosyasına göredir |
| HTTP 429, 5xx veya zaman aşımı | İstek hızını artırmayın. Bir sonraki çalışma zamanını bekleyin. Gerekirse `delay` ve tarama aralığını artırın |
| Şema veya sayfalama hatası | `threatfeed check-api` ve resmî tanımı karşılaştırın. Kayıt sayısı tarama sırasında değişmiş olabilir. Son sağlam yayını koruyun |
| Beklenmeyen hacim farkı | Önce kaynak toplamı, filtreler ve önceki manifesti karşılaştırın. Meşru değişiklikte `threatfeed sync --mode full --dry-run --approve-volume` ile doğrulayın. Sonra denemesiz çalıştırın. Bu seçenek bozuk veya eksik sayfaları, boş kaynağı ve sabit sınırları geçersiz kılmaz |
| Süreç kilitli | Başka bir yazıcının çalışmadığını doğrulayın. Zorla sonlandırılan süreçten kalan boş `var/.sync-lock` dizinini yalnızca bundan eminseniz kaldırın |
| Bozuk durum | `threatfeed validate` çalıştırın. Auto geçersiz envanterde yeniden tam tarama dener. Yönetilmeyen Git dalı veya güvensiz bağlantı engellenir. Gerekirse [geçmişten geri alın](github-actions.md) |
| Git gönderimi reddedildi | Yetki, dal koruması ve eşzamanlı güncellemeyi inceleyin. Yeni çalışmayı güncel dal ile başlatın. Geçmişi zorla değiştirmeyin |
| Panel güncel değil | Kaynak zamanlarına ve Actions geçmişine bakın. Senkronizasyon çalışmasında Pages paketleme ve dağıtım işlerini kontrol edin. Son başarılı liste sürümünü gerekirse Paneli yayımla iş akışıyla yeniden dağıtın. Dosyaları doğrudan file:// üzerinden açmayın |
| Cihaz beklenenden az kayıt yükledi | İndirme kodunu, TXT bağlantısını, lisansı, kotayı, türü ve tüm parçaları karşılaştırın. Engellemeye geçmeden önce farkı açıklayın |

## Yerel işletim

`var/current` son yayına işaret eder. Her sürümün kimliği `metadata/status.json` içindedir. Disk doluluğunu izleyin. Çalışan işlemler yokken eski nesilleri doğrulanmış yedeklere taşıyabilirsiniz. Güncel sürümü, bir önceki sağlam sürümü ve etkin istemcilerin kullandığı dosyaları koruyun. Sabit bağlantılı listeleri yerinde değiştirmeyin. `var/private` içindeki eşleşme raporlarını kurumunuzun gizlilik politikasına göre yönetin.

Linux üzerinde sürüm dizininde `sha256sum -c metadata/checksums.sha256`, macOS üzerinde `shasum -a 256 -c metadata/checksums.sha256` çalıştırabilirsiniz. Uygulama içinde `threatfeed validate` bunlara ek olarak durum tutarlılığını inceler.

Kapsayıcı UTC zamanlarını kullanır ve bir işlem bittikten bir saat sonra yenisini başlatır. SIGTERM alırsa yeni döngü başlatmaz, sürmekte olan işi bitirmeye çalışır. Docker Compose 45 dakika bekler. Healthcheck son başarılı sürüm ve güncellik üzerinden çalışır. Özel ayarlarda `output` kalıcı birimin altında kalmalıdır. Kapsayıcı UID 10001 ile çalışır.
