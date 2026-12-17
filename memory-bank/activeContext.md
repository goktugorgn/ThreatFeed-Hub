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
- [Yedek zamanlama güncellemesi](https://github.com/goktugorgn/ThreatFeed-Hub/commit/458390ac5c045fe52506eda23f00ef58afa23c61) ile saatlik `:17` hedefine `:47` yedek kontrolü eklendi; zamanlanmış `auto` çalışmada tüm etkin kaynaklar güncelse API sorgusu, yeni commit ve Pages dağıtımı atlanır. İlgili [push iş akışı](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50028506274) kural gereği `skipped` tamamlandı.
- 17 Aralık 2026 11:09–11:18 UTC devir kontrollerinde `sync.yml` dahil tüm iş akışları `active` durumdaydı ancak depo genelinde `schedule` olayı sayısı hâlâ `0` idi (10:17, 10:47 ve 11:17 UTC pencerelerinde çalışma kaydı oluşmadı; `50028506274` push çalışması da 10:10:58Z yerine 10:56:22Z’de değerlendirildi). `origin/feeds` ucu `43f01e245000e9672fad562ceae39cec3fa8d8d5` (`511.436` gösterge, `60` manifest dosyası, `revision` `c870f67ce06c438bb6427f22020f0ec9`) üzerinde güncel kalmayı sürdürdü; RAW ve Pages `HTTP 200` yanıtları doğrulandı.
- [docs/threat-sources.md](../docs/threat-sources.md) içinde gerçek zararlı adreslerin `main` kod dalına eklenmediği ve canlı listelerin `feeds` dalında yayımlandığı netleştirildi.
- Elle başlatılan [artımlı çalışma](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50041993544) 17 Aralık 2026 11:29 UTC’de tamamlandı; `origin/feeds` ucu `e72f41c547b07a74e4d1bc61cce8fa5baa38ce03`, `revision` `d434466732e64f109664399f8d1b4414`, `manifest_id` `d874076a5691d270a123e921f592cd6d57da24b1575c9a46b67e86abc2e1fe49`, SGB’den `48` kayıttan `+22` yeni alan adı ile toplam `511.458` gösterge yayımlandı ve `pages / readme` adımı `661e2d8` commit’iyle README sayaçlarını güncelledi.
- Kullanıcı onayıyla [ayar dosyası](../config/settings.toml), [ürün matrisi](../docs/vendors.md) ve [README](../README.md) içinde tüm desteklenen ürünler (`sophos`, `fortigate`, `paloalto`, `watchguard`, `opnsense`, `pfsense`, `adguard`, `pihole`) üreticiye özgü parça/bayt sınırlarıyla etkinleştirildi. Çevrimdışı sentetik doğrulamada `load`, bozuk ayar kontrolleri ve `validate(..., deep=True)` ile `21` ürün dosyası geçti. `01d7f6a` commit’i için [GitHub CI ve güvenlik çalışması](https://github.com/goktugorgn/ThreatFeed-Hub/actions/runs/50045675572) (`11:48 UTC`) `success` olarak tamamlandı.
- Sıradaki kontrol GitHub Actions tarafında `sync.yml` zamanlayıcısının (`12:17 UTC` / `12:47 UTC` sonrasında `event=schedule`) ilk kez tetiklenmesini izlemek ve yeni ürün listelerinin bir sonraki yayında (`feeds` ve `Liste gezgini`) göründüğünü doğrulamaktır. Tam taramayı gerekmedikçe elle başlatma.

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
