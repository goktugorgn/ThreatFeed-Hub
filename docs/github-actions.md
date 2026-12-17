# GitHub Actions ile kurulum ve işletim

## 1. Depoyu hazırlayın

1. GitHub'da **New repository** ile boş bir depo açın. Ağ cihazı anonim olarak RAW dosyalarını okuyacaksa depo herkese açık olmalıdır. Böyle bir depoda envanter, geçmiş ve geri alınmış kayıtlar da herkese görünür. Yalnızca izin kapsamındaki verileri yükleyin.
2. Bu sürümde kaynak ve zamanlama açıktır. Boş depoda `main` dalını yayın iş akışıyla birlikte oluşturan ilk gönderim, otomatik tam tarama ve yayın başlatır. Sonraki gönderimler bu taramayı tekrarlamaz. Önce deneme yapmak için ilk gönderimden önce **Settings → Secrets and variables → Actions → Variables → New repository variable** altında `ENABLE_SYNC` değerini geçici olarak `false` yapabilirsiniz. Değişken yoksa veya değeri `true` ise zamanlama çalışır.
3. Kodunuzu `main` dalına aktarın. Proje kökünde `.github/workflows`, `config` ve `src` görünmelidir. Bir üst dizini yüklemeyin. Yerel olarak başlıyorsanız boş depo için şu adımları kendi GitHub adresinizle uygulayın. Uzak gönderimden önce dosya listesini inceleyin.

```bash
git init -b main
git add .
git diff --cached --stat
git commit -m "ThreatFeed Hub kurulumu"
git remote add origin https://github.com/KURUM/DEPO.git
git push -u origin main
```

4. **Settings → Actions → General** altında GitHub tarafından sağlanan eylemlere izin verin. Varsayılan token iznini salt okunur tutun. Yayın ve README güncellemesi için `contents: write` gerekir. Saatlik çağrı ortak iş akışına yalnızca gerekli depo ve Pages yetkilerini aktarır. Kuruluş kısıtlarının ve dal kurallarının otomasyonun `feeds` dalına yazmasına izin verdiğini doğrulayın. Kişisel token veya PR onay yetkisi gerekmez. [GitHub izinleri](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)
5. `main` ve yayın dalına yazabilen kullanıcıları sınırlandırın. İş akışı, ayar ve bağımlılık değişiklikleri için inceleme isteyin. Varsayılan dalı ve yayın dalını birbirinden ayrı tutun. Önceden `feeds` dalı oluşturmayın.
6. SGB anahtar istemez. İsteğe bağlı bildirimler için **Settings → Secrets and variables → Actions → Secrets → New repository secret** altında `THREATFEED_WEBHOOK` saklayın. [Ayarlar](configuration.md) içindeki hedef alan adını da belirtin.

## 2. İlk doğrulama ve yayın

İlk gönderimden sonra **Actions → Tehdit listelerini yayımla** ekranını kontrol edin. Otomatik tam tarama başladıysa bitmesini bekleyin. Başarılı bir ilk yayın varsa aynı taramayı tekrar başlatmanız gerekmez. Aşağıdaki manuel adımları otomatik başlangıcı kapattıysanız veya iş akışını var olan dala eklediyseniz uygulayın.

**Actions → Tehdit listelerini yayımla → Run workflow** ekranında varsayılan dalı seçin. `mode=full`, `dry_run=true`, `approve_volume=false` ve boş `rollback` ile başlatın. Özet ekranında kaynak kayıt sayısı, geçersiz oranı, parça adedi ve değişiklikleri kontrol edin. Denemede dal oluşmaz. Canlı yayın için aynı işlemi deneme seçeneğini kaldırarak çalıştırın. Bu yeni bir tarama yapar.

GitHub geçici bir Ubuntu makinesi başlatır. `GITHUB_TOKEN` checkout adımında kullanılır. Kod, ayrı bir Git dizin indeksi ile hedef dalı okur. İlk yayın bağımsız bir kök commit oluşturur. Sonrakiler son commit'i ebeveyn alır. Başka bir işlem dalı değiştirdiyse yayın durur. Geçici gönderim hatalarında üç deneme yapılır. Force push yoktur. Başarısız bir işlem son başarılı dalı değiştirmez. Ağ kopması halinde uzak dalın gerçekten hangi commit'e işaret ettiğini kontrol edin.

**Code** ekranında `feeds` dalına geçin. `metadata/status.json`, `metadata/manifest.json`, `metadata/checksums.sha256` ve seçilen listeyi inceleyin. Kayıt sayısı, ürün kapasitesi ve lisansı uygunsa RAW düğmesinin bağlantısını alın. `/blob/` içeren GitHub arayüz bağlantısı liste adresi olamaz. Özel depoda URL içine token koymayın.

## 3. Otomasyon, güncellik ve sınırlar

- Geçici olarak duraklattıysanız `ENABLE_SYNC` değişkenini `true` yapın. Her saat başında [hourly.yml](../.github/workflows/hourly.yml) ortak [sync.yml](../.github/workflows/sync.yml) iş akışını çağırır. Örneğin 18.00 Türkiye saati için GitHub hedefi 15.00 UTC, yedek kontrol 15.30 UTC’dir. GitHub yoğun saat başlarında gecikebilir. İş akışı son sağlam yayındaki gerçek kaynak imlecini, ayar imzasını ve günlük tam uzlaştırma süresini inceler. Varsayılan SGB aralığı 55 dakikadır. Bütün etkin kaynaklar güncelse kontrol özete kaydedilir. Kaynağa istek gönderilmez, yeni commit veya Pages dağıtımı oluşmaz. Kaynak zamanı geldiyse `auto` çalışır. [GitHub zamanlaması](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows) gecikebilir. 45 dakika görev sınırı ve ortak eşzamanlılık grubu vardır. Hiç başlamayan görev bildirim gönderemez. Dış izleme ile `metadata/metrics.json` içindeki başarı zamanını ve `status.json` içindeki en eski kaynak zamanını kontrol edin.
- Saatin 30. dakikasında [Cloudflare Worker](../ops/cloudflare-scheduler/worker.mjs) önce genel RAW durum dosyasını okur. Erişim veya JSON hatasında GitHub Contents API’sini dener. Bu iki isteğe de Actions anahtarı eklenmez. Tüm kaynaklar sağlıklıysa, imleçleri 55 dakikadan yeniyse ve tam tarama 24 saatini doldurmadıysa hiçbir iş açmaz. Aksi halde `main` üzerindeki son 100 çalışma içinde `hourly.yml` ve `sync.yml` işlerini arar. Bekleyen veya çalışan iş varsa geri çekilir. Yayın bilgisi okunamazsa kesin kontrolü Actions yapar. İş listesi alınamazsa Worker hata verir.
- Çağrı gerektiğinde `fallback=true`, `mode=auto`, `dry_run=false`, `approve_volume=false` ve boş geri alma alanı kullanılır. `ENABLE_SYNC=false` hem GitHub zamanlamasını hem yedek çağrının yayın adımını durdurur. Elle yapılan işlemlerde `fallback` kapalı kalmalıdır. İki tetikleme aynı anda gelirse ortak Actions grubu işleri sıraya alır. İkinci iş güncel kaynakları yeniden sorgulamaz. İki yöntem de GitHub Actions çalıştırıcılarına bağımlıdır. Bir Pages hatası varsa yayın kimliğini denetleyip paneli ayrıca yeniden dağıtın.
- Worker kurulumu için aşağıdaki adımları izleyin.
  1. GitHub’da yalnızca `goktugorgn/ThreatFeed-Hub` deposuna erişebilen, fine-grained bir token oluşturun ve **Actions: Read and write** iznini verin. Token’ı başka yere veya depoya yazmayın.
  2. Node.js/npm bulunan ortamda depo kökünden aşağıdaki komutları çalıştırın. `secret put` token’ı gizli istem olarak alır; komuta veya dosyaya yapıştırmayın.
     ```bash
     npx wrangler login
     npx wrangler secret put GITHUB_TOKEN --config ops/cloudflare-scheduler/wrangler.jsonc
     npx wrangler deploy --config ops/cloudflare-scheduler/wrangler.jsonc
     ```
     Wrangler yapılandırması Worker’ı `threatfeed-hub-scheduler` adıyla dağıtır ve `30 * * * *` UTC cron tetikleyicisini kurar.
  3. İlk çalışmadan sonra Cloudflare Worker günlüklerindeki sonucu kontrol edin. `fresh` güncel yayın, `busy` bekleyen veya süren çalışma, `dispatched` kabul edilen istek anlamına gelir. Son durumda Actions’ta **Cloudflare yedek kontrolü** çalışmasını ve aynı `feeds` commit’indeki yayın bilgilerini doğrulayın. Worker, yönlendirmeleri izlemez. İş listesi veya tetikleme isteği başarısız olursa HTTP kodu günlüğe yazılır. Token süresi dolarsa yenileyin.
- RAW yanıtı önbellekten gelebilir. Sabit bir önbellek süresine güvenmeyin. Aynı dala ait ayrı istekler farklı yayınlar görebilir. Tutarlılık gereken istemci Git commit SHA'sını bir kez çözüp URL'deki ilk `feeds` yerine SHA koymalı, aynı SHA'dan manifest ve TXT indirmeli ve SHA-256 değerlerini denetlemelidir. Paneldeki yayın kimliği Git SHA'sından ayrıdır.
- [GitHub tek dosya sınırı](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) 100 MiB üzerindeki normal Git dosyalarını engeller. Varsayılan TXT üst sınırı 90.000.000 bayttır. Sık güncellenen büyük bir envanterde depo geçmişini, [Actions kotalarını](https://docs.github.com/en/actions/reference/limits) ve trafiği izleyin. RAW hizmetinin kesin teslim süresi yoktur. Yüksek trafikte yetkili bir dağıtım sunucusu planlayın.
- PR iş akışı salt okunur çalışır. CI test ve derlemeye ek olarak güvenlik denetimini çağırır. Güvenlik akışı pazartesileri UTC 04.31'de de çalışır. [checkout](https://github.com/actions/checkout/releases/tag/v7.0.1), [setup-python](https://github.com/actions/setup-python/releases/tag/v7.1.0), [upload-pages-artifact](https://github.com/actions/upload-pages-artifact/releases/tag/v5.0.1) ve [deploy-pages](https://github.com/actions/deploy-pages/releases/tag/v5.0.1) sürüm commit'lerine sabitlendi.

### Onay bekleyen testler

`Testler` çalışması `action_required` ile durduysa özet ekranını açın. Bakımcı onayı isteniyorsa değişiklikleri ve iş akışını inceledikten sonra yalnızca o çalışma için **Approve and run** seçin. Bu işlem depo genelindeki onay politikasını değiştirmez. `ci.yml` ile `sync.yml` ayrı iş akışlarıdır. Saatlik kontrol için `event=schedule` filtresine bakın. Hiç olay yoksa kaynak taraması başlamamıştır.

### İki dal ve botun kontrolü

| Dal | Botun yaptığı işlem | Nasıl kontrol edilir? |
| --- | --- | --- |
| `main` | Kod, belgeler ve iş akışları. Başarılı Pages dağıtımından sonra yalnızca değişen README sayaçları için bot commit’i oluşur. | [Kod geçmişi](https://github.com/goktugorgn/ThreatFeed-Hub/commits/main/) |
| `feeds` | Doğrulanmış liste, envanter, metadata ve panel varlıkları. Başarılı her gerçek yayında dalın ucuna bir commit eklenir. | [Yayın geçmişi](https://github.com/goktugorgn/ThreatFeed-Hub/commits/feeds/) |

[Zamanlanmış çalışmaları](https://github.com/goktugorgn/ThreatFeed-Hub/actions/workflows/hourly.yml?query=event%3Aschedule) olay türüne göre inceleyin. Kod gönderimindeki atlanmış işler, elle çalıştırılan taramalar ve zamanlayıcı olayları ayrıdır. Zamanlayıcı çalıştığında önce iş özetine bakın. Yeni yayın oluştuysa `feeds` dalında `metadata/status.json` içindeki kaynak imlecini ve `revision` alanını Pages ile karşılaştırın. İlk dalın commit sayısıyla ikinci dalın commit sayısının eşit olması beklenmez. `feeds` dalını silmeyin veya kod dalına birleştirmeyin.

## 4. GitHub Pages ile canlı panel

[Canlı panel](https://goktugorgn.github.io/ThreatFeed-Hub/) her başarılı senkronizasyondan sonra otomatik güncellenir. Yeni bir depoda [Settings → Pages → Source → GitHub Actions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) seçin.

`sync.yml` yayın işi başarılı olunca `pages.yml` iş akışını çağırır. Tam, artımlı, önbellekten oluşturulan yayınlar ve geri almalar bu kapsamdadır. Deneme, hata veya atlanan işlem paneli değiştirmez. Paketleme işi `feeds` dalının doğrulanmış sürümünü okur ve gizli bilgi kontrolü yapar. Yalnızca panel varlıkları, TXT listeleri ve genel metadata dağıtılır. Envanter ile özel raporlar Pages paketine girmez. Dağıtım görevi `pages: write` ve `id-token: write` alır.

Açık ve görünür sekme dakikada bir, arka plandaki sekme yeniden görünür olduğunda yayın kimliğini kontrol eder. Yeni yayın algılanınca istatistik, geçmiş ve manifest aynı sürüme aitse panel yenilenir. Geçici hata olursa önceki veriler uyarıyla gösterilir. Önbellek nedeniyle değişikliklerin görünmesi gecikebilir.

Dağıtım başarısızsa `feeds` dalına yapılmış gönderim geçerliliğini korur. **Actions → Paneli yayımla → Run workflow** ile son sürümü yeniden dağıtın. Tam taramayı tekrarlamak gerekmez. Paneldeki yayın kimliği ile aynı dalın `metadata/status.json` dosyasındaki `revision` alanının ilk 12 karakterini karşılaştırın.

### README’deki Dashboard

[Dashboard](../README.md#dashboard) son başarılı dağıtımın sayılarını GitHub tablosunda gösterir. GitHub README içinde iframe ve betik çalıştırmaya izin vermediğinden filtreler ve grafikler [canlı Dashboard](https://goktugorgn.github.io/ThreatFeed-Hub/) üzerinde açılır. Kategoriler ve ağlar README içinde genişletilebilir.

Paketleme işi doğrulanmış istatistiklerden yalnızca sayısal sayaçları çıkarır. Dağıtım tamamlanınca ayrı `readme` işi varsayılan dalın güncel README dosyasındaki `tfh` işaretlerinin yanındaki sayıları günceller. Bu iş `contents: write` kullanır. Sayılar aynıysa commit oluşmaz. Değiştiyse bot yalnızca README dosyasını gönderir. Hatalı sayaç veya eksik işaret varsa işlem durur. Zorlamalı gönderim yapılmaz. Dal koruması gönderimi engellerse Pages yayını geçerliliğini korur.

## 5. Geri alma

Zamanlamayı geçici durdurun. `feeds` geçmişinden son sağlam commit'in 40 haneli SHA'sını alın. Yayın iş akışında `rollback` alanına girip denemeyi kapatın. Hedefin mevcut dalın atası olması, kaynakların onaylı ve içeriğin doğrulanabilir olması gerekir. Aynı dosya ağacı yeni commit olarak eklenir. Önceki tarih ve yayın kimliği korunur. Panel eski veriyi güncel saymayabilir. Geri alma başarılı olursa panel de otomatik dağıtılır. Kök nedeni giderdikten sonra tam tarama ve doğrulama yapın.

## Yayın öncesi gizli bilgi kontrolü

GitHub Actions, SHA-256 özeti sabitlenmiş Gitleaks aracını kurar. Senkronizasyonda gönderilecek dizinin tamamı, geri almada hedef sürüm, Pages işleminde kaynak sürüm taranır. Tarayıcı kurulamazsa veya aday kontrolden geçemezse yayın durur. Ham eşleşmeleri Actions günlüklerine yazmayın. Yerel incelemede içerikleri göstermeden `gitleaks dir --redact --ignore-gitleaks-allow <yayın-dizini>` kullanın.

Ham Gitleaks raporu SGB’nin herkese açık URL göstergelerinde genel anahtar uyarısı verebilir. Proje denetimini depo kökünde `PYTHONPATH=src python -m threatfeed.scanning` ile çalıştırın. Tüm Git dallarını inceler. Bir yayın geçmişi uyarısının değerlendirilebilmesi için ilgili commit’in `origin/feeds` geçmişinde olması gerekir. Aday ve geçmiş kontrolleri yalnızca özgün SGB envanterinde bulunan bir URL’nin token alanıyla örtüşen `generic-api-key` eşleşmelerine izin verir. Dosyanın türü, satır ve sütun aralığı da denetlenir. Kural başka bir yerde eşleşirse işlem durur. Sağlayıcıya özgü kurallar korunur. Sabit satır istisnası yoktur.

Dış kaynaklı değerleri kimlik doğrulamada kullanmayın ve tehdit adreslerini açmayın. Genel göstergeler listelerde ve Git geçmişinde açık biçimde bulunur. İnceleme sırasında URL ve parametre değerlerini günlüklerde veya hata raporlarında paylaşmayın.
