# Güncel devir • 17 Aralık 2026

## Hedef ve iş durumu

ThreatFeed Hub’ın ilk canlı SGB yayını ve farklı dil modelleri arasında kesintisiz devir. Çalışma ana dalı `main`. Kullanıcının talebiyle SGB, yeniden dağıtım ve saatlik zamanlama açık. GitHub bağlantısı kuruldu. Yeni bir oturumda işlem yetkisini güncel kullanıcı isteğinden al.

- İlk sürüm `74d9ec0` GitHub’a gönderildi. Test rozeti gerçek GitHub Actions iş akışına bağlı. Ana README, panel, hızlı kurulum ve marka dosyaları Türkçe dağıtımın parçasıdır.
- İlk tam tarama sırasında kaynak sayısı değişti. Sistem eksik yayını engelledi. `3123e01` düzeltmesi ile başlangıç zamanı tüm SGB sayfalarında üst sınır oldu. Sayfa kontrolleri korunuyor.
- [İkinci tam tarama](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50008463882) ilk canlı yayını üretti. 17 Aralık 2026 08:29 UTC itibarıyla 512.127 kayıt indirildi, 653 geçersiz kayıt ayrıldı, 511.433 gösterge yayımlandı. [Yayın commit’i](https://github.com/goktugorgn/ThreatFeed-Hub/commit/e26dd01f8843ee370fd92938d69f748a7de48a02) üzerinde 60 dosyanın tümü doğrulandı. [Düzeltmenin CI sonucu](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50008463833) başarılıdır.
- Proje hafızası, devir komutu, eklemeli işlem günlüğü ve bütünlük kontrolleri eklendi. Kararların gerekçesi [karar kaydında](decisions.md). [İlk filtre denetiminde](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50012535771) Python 3.12 ve 3.14 için 99’ar test geçti. Kapsam %96.
- [İlk yayının denetimi](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50011415987) tek bir SGB URL’sinin altı kopyası için uyarı verdi. K11 o sırada uygulanan filtreyi açıklar. K13 SGB token alanlarına ilişkin kararı değiştirdi. İlk commit geçmişte kaldı. Eski yayını doğrudan geri yükleme. [Yeniden oluşturulan yayın](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50012535684) iki URL’yi ayıkladı. Bu aşamadaki `feeds` ucu `4ab03c9`, toplam 511.431 gösterge. Önbellek kullanıldı ve kaynak imleci değişmedi. 60 dosya ve ayrı gizli bilgi taraması doğrulandı.
- [İlk canlı artımlı tarama](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50013739753) 17 Aralık 2026 08:48 UTC’de elle başlatıldı. SGB 26 geçerli kayıt döndürdü. Üç alan adı eklendi, silme olmadı. 511.434 gösterge ve 60 dosya doğrulandı. Bu aşamadaki `feeds` ucu `f666662`, yayın kimliği `7b426d8acaa740d7b2ee2d3596265033`.
- [Canlı panel bağlantısı](../README.md#dashboard) ve [işletim rehberi](../docs/github-actions.md) güncellendi. GitHub Pages etkin. Artımlı çalışmada paket ve dağıtım işleri otomatik geçti. Canlı Chrome kontrolünde kimlik ve manifest eşleşti, mobil görünüm ve Sophos IPv4 dosyası doğrulandı. Görünür sekme yeni sürümü dakikada bir kontrol eder.
- [SGB URL’lerini geri yükleyen tam tarama](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50015760215) 17 Aralık 2026 09:13 UTC’de tamamlandı. İki özgün adres SGB’den tekrar geldi, başka kayıt eklenmedi veya silinmedi. Son doğrulanan yayın `43f01e2`, kimlik `c870f67ce06c438bb6427f22020f0ec9`. 6.927 URL dahil 511.436 gösterge. RAW ve Pages üzerinde iki kayıt da doğrulandı. K13 geçerli. Genel token uyarılarında SGB kaynağını, kuralı ve konumu denetle. Eski satır istisnalarını geri getirme. [107 test ve güvenlik işi](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50015713007) geçti.
- [README Dashboard](../README.md#dashboard) özetinde GitHub destekli tablo ve açılır ayrıntılar var. [Pages iş akışında](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50019757778) son paket elle yeniden dağıtıldı, README işi aynı sayaçlarla gereksiz commit üretmedi. Tam taramadan sonraki otomatik Pages dağıtımı da geçti. Canlı panel ve README sayıları eşleşti. Denetim anında (17 Aralık 2026 09:25 UTC) GitHub, depo genelinde zamanlayıcıyla başlatılmış bir çalışma göstermedi.
- Sıradaki kontrol ilk zamanlanmış çalışmadır. Son kaynak imlecinden 55 dakika geçmediyse otomatik işlem önbelleği kullanabilir. İşlem türünü ve kaynak imlecini birlikte incele. Ayrıca tam tarama başlatma.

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
