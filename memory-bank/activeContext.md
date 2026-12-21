# Güncel devir • 21 Aralık 2026

## Son doğrulanan durum

- 21 Aralık 15.25 TSİ kontrolünde son başarılı yayın #99 (`4ecaf93`). Cloudflare #100 ve #101'i başlattı. İkisi de Gitleaks doğrulamasında durdu. #100 artımlı yeniden üretiminde altı bulgudan biri sütun kayması yüzünden reddedildi. Yapay veride de Gitleaks 8.30.1 aynı satırdaki 465. sütunu dosyadaki konuma bağlı olarak 93 veya 466 bildirdi. #101'in ayrıntılı raporu yok. Canlı ayarlar değişmedi.
- K21 uygulandı. #100 için geçici alanda oluşturulan artımlı adayda yedi ekleme sonrasında bağımsız satır taramasıyla altı bulgu doğrulandı. Yapay sınır testinde envanter kaldırılınca yayın reddedildi. [CI](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50801002745) geçti.
- 21 Aralık 16.25 TSİ kontrolünde [#102](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50801123814) Gitleaks liste satırı 293195 üzerinde durdu. Pages atlandı. #99 durum, istatistik ve manifest dosyaları canlı panelle birebir aynı. Üç saatlik güncellik eşiği aşıldı. Yerel artımlı yaklaşım tam adayın hatasını üretmedi. Önceki yayından bir satırın ortasına tarama parçası sınırı denk getirildiğinde kısmi bulgu üretildi. #102 ile aynı neden olduğu kanıtlanmadı.
- K22 uygulandı. Kısmi bulgu testi önceki kodda başarısız oldu, satır sınırları korununca geçti. #99 adayında altı bulgu doğrulandı. Geçici tarama dizinini kontrol edecek şekilde teslim testleri güncellendi. 125 Python ve 8 Worker testi geçti. Sıradaki kontrol yeni kodla tam senkronizasyon, Pages dağıtımı ve yayın kimlikleri.

## 18 Aralık tarihli önceki kontroller

- GitHub ve yerel `main` kontrol anında `3b74da8` üzerinde eşleşti. [Son CI](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50181185283) geçti. Uygulama değişikliği `1fe6009`. SGB etkin. Yeni bir gönderim, canlı yayın veya cihaz değişikliği için güncel kullanıcı isteğini esas al.
- [18 Aralık 02.10 TSİ artımlı yayın](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50180362935) elle başlatıldı. [feeds commit’i](https://github.com/goktugorgn/ThreatFeed-Hub/commit/e480ac7e384258141643fdda03caa81c0c19d520) için yayın kimliği `8c2803770ed847dbaf952c7d828d6072`. 511.674 benzersiz gösterge, 120 dosya, sıfır ekleme ve silme. Manifest özeti, panel dosyaları, README’deki 12 sayaç ve dört bağlantı karşılaştırıldı. Bu sayılar o yayına aittir.
- [Liste gezgini](../README.md#dashboard) genel, kategori, cihaz ve Lite görünümlerini içerir. Full profilinde yaş sınırı yoktur. Lite için kaynak yayın tarihine göre son 90, 180 veya 365 gün seçilir. Sekiz üründe 33 set ve 34 Lite dosyası doğrulandı. Sophos 365 günlük alan adı listesi iki parçaydı. Parça sayısı değişebilir. [Ürün rehberi](../docs/vendors.md#lite-feed) ve [kararlar](decisions.md) K19–K20 geçerli.
- GitHub saat başında, Cloudflare Worker 30. dakikada kontrol eder. [GitHub zamanlayıcısı](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50149900932) 17 Aralık 23.26 TSİ’de, [Cloudflare yedeği](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50173554227) 18 Aralık 01.31 TSİ’de başarılı yayın yaptı. Her iki yol da Actions üzerinde çalışır. Saat başında kesin başlangıç garantisi yoktur.

## Sonraki kontrol

Bir sonraki otomatik çalışmada tetikleyici, kaynak imleci ve yayın kimliğini karşılaştır. Son tarama güncelse yedek iş açılmayabilir. Yeni yayın oluşursa Lite dönemlerinin `metadata/status.json` içindeki `started` ile ilerlediğini ve numaralı parçaların eksiksiz olduğunu doğrula. Fiziksel cihaz kabulü ve günlük tam uzlaştırma takibi [açık işlerde](progress.md#sıradaki-doğrulamalar).

[Önceki devir notu](https://github.com/goktugorgn/ThreatFeed-Hub/blob/3b74da83636531fd106b913f299fb0d41b5cd90b/memory-bank/activeContext.md) ilk kurulum ve geçici zamanlama denemelerini içerir. Geçmişteki izinler ve eski cron değerleri güncel talimat değildir.

## İlk kontroller

1. `git status --short --branch`, `git log -3 --oneline`, `python3 scripts/memory.py check` çalıştır. Yerel değişiklikleri incele.
2. [İş akışı geçmişini](https://github.com/goktugorgn/ThreatFeed-Hub/actions/workflows/sync.yml) kontrol et. Çalışan bir tarama varsa yenisini başlatma. Başarısızsa yalnızca güvenli hata kategorisini, kayıt sayılarını ve kaynak şemasını incele.
3. Yayın kimliği, manifest özeti ve örnek RAW dosyalarını aynı Git SHA'sında doğrula. Bağımsız istemciden en yeni durumu kontrol et. Adres içeriklerini sohbet veya hafızaya ekleme.
4. Sonraki geliştirme için [iş listesine](progress.md) bak. Gerçek cihaz ayarları ve bildirim gönderimleri ayrı kullanıcı kararı gerektirir.

## Devir komutları

```bash
python3 scripts/memory.py context
python3 scripts/memory.py context --full --json > handoff.json
```

Bu komutlar ağ kullanmaz. Envantere, özel liste ve sırlara erişmeleri gerekmez. Döküm harici bir modele kendiliğinden gönderilmez.
