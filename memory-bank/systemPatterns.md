# Sistem haritası ve korunan kurallar

## Kodun izleneceği sıra

| Sorumluluk | Giriş noktası | Kritik davranış |
| --- | --- | --- |
| Komut satırı ve ayarlar | [cli.py](../src/threatfeed/cli.py), [config.py](../src/threatfeed/config.py) | TOML ve kaynak hedefleri doğrulanır. CLI kodları 0 başarı, 1 işlem hatası, 2 kullanım veya yapılandırma hatası |
| SGB ve yerel TXT | [sources](../src/threatfeed/sources), [network.py](../src/threatfeed/network.py) | TLS ve genel IP kontrolü, tek hedef, sıralı istek, sıkıştırma limiti, sabit tarih aralığı |
| Model ve politika | [models.py](../src/threatfeed/models.py), [normalization.py](../src/threatfeed/normalization.py) | IDNA, ipaddress, yolu koruyan URL, SGB token alanlarının korunması ve diğer kaynaklarda hassas parametre filtresi, özel ağ filtresi, izin önceliği, bilinmeyen kategoride güvenli dosya adı |
| Uzlaştırma | [sync.py](../src/threatfeed/sync.py), [storage.py](../src/threatfeed/storage.py) | Geçici SQLite, kaynak ve ID anahtarı, kalıcı sıralı JSONL, politika sonrası benzersiz liste |
| Çıktı | [exporters](../src/threatfeed/exporters), [publishing.py](../src/threatfeed/publishing.py) | Genel listeler ve ürün parçaları, değişmeyen içerikte sabit bağlantı, doğrulama sonrası tek işaretçi değişimi |
| GitHub | [publish.py](../scripts/publish.py), [iş akışları](../.github/workflows) | Özel Git indeksi, güvenli dosya ağacı, hedef dalın ucunu kontrol etme, Actions üzerinde gönderim öncesi Gitleaks taraması, zorlamasız gönderim ve geri alma |
| Panel | [web](../src/threatfeed/web) | HTML, CSS, JavaScript. Yalnızca genel metadata. Ortak yayın kimliği kontrolü. Dış kaynak, anahtar ve tıklanabilir IOC yok |
| İşletim | [worker.py](../src/threatfeed/worker.py), [notifications.py](../src/threatfeed/notifications.py) | İsteğe bağlı Docker zamanlayıcısı ve genel HTTPS webhook. Bildirim hatası geçerli yayını etkilemez |

## Lite üretimi

[Ürün seçimi](../src/threatfeed/exporters/vendor.py) izin kurallarından geçen kayıtlarda SGB’nin `date` alanından gelen `published_at` değerini kullanır. Geçici SQLite tablosunda UTC karşılığı saklanır. Saat dilimi yoksa UTC varsayılır. Tarihsiz ve gelecekteki kayıtlar Lite kapsamına girmez. Dönemin iki sınırı dahildir. Artımlı tarama da mevcut envanteri yeniden süzer. Kalıcı JSONL şeması değişmedi.

[Panel](../src/threatfeed/web/app.js) süreyi yayın başlangıcından çıkarır ve iki sınırı İstanbul saatinde gösterir. Dosyaları ürün, profil, kategori ve tür bazında gruplar. Filtreleme ve sayfalama set bütünlüğünü korur.

## Durum ve tutarlılık

- İşlem başlangıcı UTC imleçtir. `date_filter` açıkken taramanın bütün sayfalarında aynı `date_lte` kullanılır. Artımlı taramada ek olarak örtüşmeli `date_gte` kullanılır. İstekler 1, yanıtlar 0 tabanlıdır. İlk sayfanın tekrar okunması, adet ve ID kontrolleri kaldırılmamalı.
- Eksik ya da bozuk durumda otomatik kip tam taramaya döner. Artımlı sonuçta görünmeyen kayıt silinmez. Tam taramada bir kaynaktan düşen gösterge diğer kaynaktaki ilişkiyle yaşayabilir. `--approve-volume` yalnızca göreli hacim eşiklerini aşmaya izin verir.
- `var/current` son yerel sürümü gösterir. `var/private` özel rapordur. Kaynak envanteri `inventory/part-*.jsonl`, durum `inventory/state.json`. JSONL dizisinin sütun sırası IOC sınıfına bağlıdır. Şema değişiminde geriye uyumluluk, tam tarama ve geri alma birlikte ele alınır.
- `metadata/status.json` sonuç ve kaynak zamanlarını, `statistics.json` sayıları, `manifest.json` dosyaları, `history.json` son 720 yayını, `metrics.json` izleme sayılarını, `checksums.sha256` TXT özetlerini taşır. `seal.json` diğer dosyaları bağlar. Git commit'i, yayın UUID'si ve manifest özeti üç farklı kimliktir.
- Her başarılı canlı senkronizasyon, geri alma dahil, panel dağıtımını çağırır. Elle yeniden dağıtım da mümkündür. Dağıtım sonrası [README sayaçları](../scripts/readme_dashboard.py) yalnızca sayılar değiştiğinde güncellenir. Pages’e yalnızca statik dosyalar, listeler ve genel metadata gider. Durum ve envanterin bulunduğu herkese açık yayın dalına hassas veriler eklenemez.

Ayrıntılı kararlar için [mimari](../docs/architecture.md), [kaynak sözleşmesi](../docs/threat-sources.md) ve [güvenlik politikası](../SECURITY.md) birlikte okunmalıdır.
