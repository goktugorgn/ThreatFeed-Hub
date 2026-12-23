<h1 align="center">
  <img src="src/media/baner.jpeg" alt="ThreatFeed Hub" width="100%">
</h1>

<p align="center">
  Güvenlik duvarları ve DNS filtreleri için <strong>saatlik tehdit listeleri</strong>.
</p>

<p align="center">
  <a href="https://github.com/goktugorgn/ThreatFeed-Hub/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://github.com/goktugorgn/ThreatFeed-Hub/actions/workflows/ci.yml/badge.svg?branch=main&amp;event=push" alt="main dalındaki son test ve güvenlik sonuçları"></a>
  <a href="pyproject.toml"><img src=".github/badges/python.svg" alt="Python 3.12 ve üzeri"></a>
  <a href=".github/workflows/hourly.yml"><img src=".github/badges/schedule.svg" alt="GitHub saat başı, Cloudflare yedeği 30. dakikada"></a>
  <a href="CHANGELOG.md"><img src=".github/badges/release.svg" alt="Sürüm 0.1.0"></a>
  <a href="LICENSE"><img src=".github/badges/license.svg" alt="MIT lisansı"></a>
  <a href="https://github.com/goktugorgn"><img src=".github/badges/developer.svg" alt="Geliştirici Göktuğ Örgün"></a>
</p>

<p align="center">
  <a href="#dashboard"><strong>Dashboard</strong></a> ·
  <a href="README.tr.md">Hızlı başlangıç</a> ·
  <a href="docs/github-actions.md">GitHub Actions</a> ·
  <a href="#tehdit-listeleri">Liste adresleri</a> ·
  <a href="docs/sophos.md">Sophos Firewall</a> ·
  <a href="docs/vendors.md">Ürün uyumluluğu</a>
</p>

---

**ThreatFeed Hub**, Siber Güvenlik Başkanlığının (SGB) zararlı bağlantı verilerini ve kendi metin listelerinizi tek bir envanterde toplar. Alan adlarını, IP adreslerini, ağları ve URL’leri ayrı dosyalara yazar. GitHub Actions ile çalıştırdığınızda sürekli açık bir sunucuya veya harici veritabanına ihtiyaç duymazsınız.

Bir URL’nin yalnızca belirli bir yolu zararlıysa alan adının tamamını engellemez. Kaynak eksik yanıt verirse veya kayıt sayısı beklenmedik ölçüde değişirse **son geçerli yayını korur**.

## Nereden başlamalıyım?

| Amacınız | İzlenecek yol |
| --- | --- |
| Sistemi kendi bilgisayarınızda denemek | [Örnek verilerle çevrimdışı çalıştırın](README.tr.md) |
| Listeleri GitHub üzerinden otomatik yayımlamak | [Depoyu hazırlayın ve ilk tam taramayı başlatın](docs/github-actions.md) |
| Güvenlik duvarına liste bağlamak | [Ürününüzün desteklediği türleri ve sınırları inceleyin](docs/vendors.md) |
| Özel engeller veya istisnalar eklemek | [İzin ve engel listelerini düzenleyin](docs/configuration.md) |

## Dashboard

<div align="center">
<table>
  <tr>
    <th colspan="3" align="center">
      <a href="https://goktugorgn.github.io/ThreatFeed-Hub/#overview">Canlı Dashboard ↗</a>
      &nbsp; · &nbsp;
      <a href="https://goktugorgn.github.io/ThreatFeed-Hub/#explorer">Liste gezgini</a>
      &nbsp; · &nbsp;
      <a href="https://goktugorgn.github.io/ThreatFeed-Hub/#health">Sistem&nbsp;sağlığı</a>
    </th>
  </tr>
  <tr>
    <td colspan="3" align="center">Toplam gösterge &nbsp; <strong><!-- tfh:total -->513.245</strong></td>
  </tr>
  <tr>
    <td align="center" width="300"><sub>Alan adı</sub><br><strong><!-- tfh:domain -->486.981</strong></td>
    <td align="center" width="300"><sub>IPv4</sub><br><strong><!-- tfh:ipv4 -->19.337</strong></td>
    <td align="center" width="300"><sub>URL</sub><br><strong><!-- tfh:url -->6.927</strong></td>
  </tr>
  <tr>
    <td colspan="3" align="left">
      <details>
        <summary><strong>Tehdit kategorileri</strong></summary>
        <table>
          <tr><td>Finansal oltalama</td><td align="right"><strong><!-- tfh:financial-phishing -->262.067</strong></td></tr>
          <tr><td>Oltalama</td><td align="right"><strong><!-- tfh:phishing -->115.869</strong></td></tr>
          <tr><td>Zararlı yazılım</td><td align="right"><strong><!-- tfh:malware -->76.336</strong></td></tr>
          <tr><td>Komuta ve kontrol</td><td align="right"><strong><!-- tfh:c2 -->57.499</strong></td></tr>
          <tr><td>Siber saldırı</td><td align="right"><strong><!-- tfh:cyber-attack -->1.491</strong></td></tr>
        </table>
        <sub>Bir gösterge birden fazla kategoride yer alabilir.</sub>
      </details>
    </td>
  </tr>
  <tr>
    <td colspan="3" align="left">
      <details>
        <summary><strong>Ağlar ve IPv6</strong></summary>
        <table>
          <tr><td>IPv4 CIDR</td><td align="right"><strong><!-- tfh:ipv4-cidr -->0</strong></td></tr>
          <tr><td>IPv6</td><td align="right"><strong><!-- tfh:ipv6 -->0</strong></td></tr>
          <tr><td>IPv6 CIDR</td><td align="right"><strong><!-- tfh:ipv6-cidr -->0</strong></td></tr>
        </table>
      </details>
    </td>
  </tr>
  <tr>
    <td colspan="3" align="center">
      <sub>Başarılı dağıtımdan sonra otomatik güncellenir &nbsp; · &nbsp; <a href="https://github.com/goktugorgn/ThreatFeed-Hub/actions/workflows/hourly.yml">Saat başı</a> &nbsp; · &nbsp; <a href="https://github.com/goktugorgn/ThreatFeed-Hub/actions/workflows/sync.yml">Yedek ve elle başlatılan işler</a> &nbsp; · &nbsp; <a href="https://goktugorgn.github.io/ThreatFeed-Hub/metadata/status.json">Yayın bilgileri</a></sub>
    </td>
  </tr>
</table>
</div>

### Hangi listeyi kullanmalıyım?

[Dashboard → Liste gezgini](https://goktugorgn.github.io/ThreatFeed-Hub/#explorer) üzerinden ihtiyacınıza uygun listeyi veya cihaz setini seçin.

**Tam liste (Full) 365 günle sınırlı değildir.** Kaynağın sunduğu ve kontrollerden geçen kayıtlar arasından seçtiğiniz türe ve cihaza uyanların tamamını içerir. Yıllar önce yayımlanmış kayıtlar da listede olabilir.

**Lite Feed** aynı veriyi kaynakta yayımlandığı tarihe göre süzer. Cihazınızın kapasitesi sınırlıysa tek bir dönem seçin. Örneğin 120 gün önce yayımlanmış bir alan adı 180 ve 365 günlük listelerde yer alır, 90 günlük listede yer almaz. Her güncellemede dönem ileri kayar. Kayıt tarihi, tehdidin bugün hâlâ etkin olup olmadığını göstermez.

| İhtiyaç | Nereden ulaşırım? |
|---|---|
| Alan adı, IP, ağ veya URL listesi | [Genel listeler](https://goktugorgn.github.io/ThreatFeed-Hub/#explorer) bölümünde gösterge türünü seçin. |
| Yalnızca oltalama, zararlı yazılım veya başka bir tehdit sınıfı | [Kategoriler](https://goktugorgn.github.io/ThreatFeed-Hub/#explorer/categories) bölümünde kategori ve türü seçin. |
| Güvenlik duvarı veya DNS filtresi için tam set | [Cihaz setleri](https://goktugorgn.github.io/ThreatFeed-Hub/#explorer/devices) bölümünde cihazınızı seçin. |
| Sınırlı cihaz kapasitesi | [Lite Feed](https://goktugorgn.github.io/ThreatFeed-Hub/#explorer/lite) bölümünde cihazınıza göre son **90, 180 veya 365 günün** alan adlarını veya IPv4 adreslerini alın. Daha eski kayıtlar kapsam dışındadır. |

Karttaki kayıt sayısını ve dosya boyutunu [cihaz sınırlarıyla](docs/vendors.md) karşılaştırın. Abonelik için **URL kopyala**, yerel dosya için **İndir** düğmesini kullanın. Birden fazla parça varsa **Tüm URL’leri kopyala** ile adresleri alın ve her parçayı cihaza ayrı ayrı ekleyin. Dosya adına tıklayarak adresi, kaynağı ve SHA-256 değerini görebilirsiniz.

## Yerel kurulum

Python 3.12 veya daha yeni bir sürüm ve Git gerekir. macOS veya Linux’ta proje klasöründen başlayın.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
threatfeed list-sources
threatfeed check-api
```

Windows PowerShell’de sanal ortamı `.venv\Scripts\Activate.ps1` ile etkinleştirin. Yayın için sembolik bağlantı oluşturma yetkisi gerekir. WSL de kullanabilirsiniz.

`check-api` iki kayıtla bağlantıyı ve yanıt şemasını denetler. Tehdit adreslerini ekrana yazmaz. İlk tam tarama ise tüm sayfaları indirir.

> [!IMPORTANT]
> Bu kurulumda SGB kaynağı ve saatlik yayın açıktır. Başka bir kurulumda [SGB’nin yazılı izin ve kaynak gösterme koşullarını](https://siberguvenlik.gov.tr/yasal-uyarilar) kontrol edin. MIT lisansı yazılımı ve belgelerini kapsar. Tehdit verileri kendi kullanım koşullarına tabidir.

```bash
threatfeed sync --mode full
threatfeed validate
threatfeed status
threatfeed stats
threatfeed dashboard build
```

Son komutun döndürdüğü `directory` değerini aşağıdaki komutta kullanın. Yalnızca dışa aktarılan dizini sunun. `var/` altında özel raporlar ve envanter de bulunur.

```bash
python -m http.server 8080 --bind 127.0.0.1 --directory var/export-YAYIN_KLASORU
```

Tarayıcıda [yerel paneli açın](http://127.0.0.1:8080).

## GitHub üzerinden yayın

1. Boş bir depo oluşturun ve varsayılan dalı `main` yapın. Özel listeleri, `.env` dosyasını ve `var/` dizinini depoya eklemeyin.
2. [Actions izinlerini yapılandırın](docs/github-actions.md). İş akışıyla birlikte `main` dalını oluşturan ilk gönderim tam tarama ve yayın başlatır. Kurulum sırasında otomatik yayını duraklatmak için gönderimden önce `ENABLE_SYNC=false` depo değişkenini tanımlayın.
3. **Actions → Tehdit listelerini yayımla** ekranında sonucu izleyin. Elle başlatmak için **Run workflow** ekranında `full` seçin. Deneme için `dry_run` seçili kalsın. Gerçek yayın için seçeneği kaldırın.
4. İlk başarılı yayında oluşan `feeds` dalında `metadata/manifest.json` dosyasını kontrol edin. Panelde **Liste gezgini → URL kopyala** ile cihazın kullanacağı adresi alın.

## Tehdit listeleri

Her TXT dosyası UTF-8 ve LF satır sonları kullanır. Her satırda tek bir gösterge bulunur. Yorum, boş satır ve BOM yoktur.

| Dosya | Ne zaman kullanılır? |
| --- | --- |
| `feeds/domains.txt` | Doğrudan bildirilen alan adlarını engellemek için |
| `feeds/ipv4.txt` · `feeds/ipv6.txt` | Tekil IP adreslerini filtrelemek için |
| `feeds/ipv4-cidr.txt` · `feeds/ipv6-cidr.txt` | CIDR destekleyen ürünlere ağ önekleri aktarmak için |
| `feeds/urls.txt` | Tam yolu ve büyük/küçük harf ayrımını korumak için |
| `feeds/url-hosts.txt` | URL’lerden çıkarılan alan adlarını ayrıca incelemek için |
| `feeds/all.txt` | Birden fazla gösterge türünü işleyebilen araçlar için |
| `feeds/categories/<kategori>/` | Oltalama, finansal oltalama, zararlı yazılım, komuta ve kontrol veya siber saldırı kayıtlarını ayırmak için |
| `feeds/vendors/<ürün>/<profil>/` | Ürüne özel listeler için. Seçilen türün tüm numaralı parçalarını ekleyin |

### RAW adresleri

`KURUM` ve `DEPO` alanlarını kendi GitHub bilgilerinizle değiştirin. İlk `feeds` dal adı, ikincisi o daldaki dizindir. Özel depolarda anonim erişim kullanılamaz.

```text
https://raw.githubusercontent.com/KURUM/DEPO/feeds/feeds/domains.txt
https://raw.githubusercontent.com/KURUM/DEPO/feeds/feeds/ipv4.txt
https://raw.githubusercontent.com/KURUM/DEPO/feeds/feeds/categories/phishing/domains.txt
https://raw.githubusercontent.com/KURUM/DEPO/feeds/feeds/vendors/sophos/full/ipv4-001.txt
```

**Sophos Firewall**, **FortiGate**, **Palo Alto**, **WatchGuard**, **OPNsense**, **pfSense**, **AdGuard Home** ve **Pi-hole** profilleri `feeds/vendors/<ürün>/full/` altında varsayılan olarak açıktır ve her biri kendi dosya boyutu ile satır sınırlarına göre parçalanır. Fiziksel cihaz testleri yapılmadı. Sophos URL sözdizimi, ürün sınırları ve Pi-hole düz metin uyumu için [doğrulama sınırlarını inceleyin](docs/vendors.md).

## Senkronizasyon nasıl çalışır?

```mermaid
flowchart LR
  A[SGB API] --> C[Doğrulama]
  B[Yerel TXT] --> C
  C --> D[Envanter ve istisnalar]
  D --> E{Yayın kontrolleri}
  E -->|Geçti| F[Listeler ve panel]
  E -->|Hata| G[Son geçerli yayın]
```

| Yöntem | Davranış |
| --- | --- |
| `auto` | İlk çalışmada, durum geçersiz olduğunda veya son tam taramadan 24 saat sonra tam tarama yapar. Arada kaynak sıklığına göre artımlı tarar ya da önbelleği kullanır. |
| `full` | Her kaynağın güncel kayıtlarını baştan alır. Bir kaynaktan kaldırılan gösterge başka bir etkin kaynakta varsa korunur. |
| `delta` | Son başarılı işlemin başlangıcından altı saat geriye gider ve alt sınırı gün başına yuvarlar. Yanıtta görünmeyen kayıtları silmez. |

<details>
<summary><strong>Günlük komutlar ve dışa aktarma</strong></summary>

```bash
threatfeed sync --mode auto --json-log
threatfeed sync --mode delta --source sgb --dry-run
threatfeed list-feeds
threatfeed export --vendor sophos
threatfeed export --format csv
threatfeed export --format json
threatfeed sync --help
```

`--dry-run` mevcut yayın ve durum dosyalarını korur. Varsayılan [ayar dosyasını](config/settings.toml) değiştirmeden çalışmak için komutun sonuna `--config dosya.toml` ekleyin.

</details>

<details>
<summary><strong>Docker ile saatlik tarama</strong></summary>

```bash
docker compose build
docker compose up -d
docker compose exec hub python -m threatfeed.cli status
docker compose logs hub
docker compose down
```

Kapsayıcı saatlik tarama yapar. Web sunucusu açmaz. Envanter ve yayınlar `/app/var` altında saklanır. `docker compose down -v` kalıcı birimi siler. [İşletim ve sorun giderme](docs/troubleshooting.md) rehberinden günlükleri ve disk kullanımını kontrol edin.

</details>

<details>
<summary><strong>Testler ve geliştirme</strong></summary>

```bash
python -m pip install -r requirements-dev.txt
pytest --cov=threatfeed
ruff check .
mypy src
```

Test rozeti, `main` dalına yapılan son gönderimin [GitHub Actions sonuçlarını](https://github.com/goktugorgn/ThreatFeed-Hub/actions/workflows/ci.yml) gösterir. Yerel testler ve sentetik performans ölçümleri [doğrulama raporunda](docs/report.md) yer alır.

</details>

## Belgeler

| Konu | Rehberler |
| --- | --- |
| Kurulum | [Ayarlar](docs/configuration.md) · [GitHub Actions ve geri alma](docs/github-actions.md) · [Sorun giderme](docs/troubleshooting.md) |
| Veri ve ürünler | [SGB API](docs/threat-sources.md) · [Ürün matrisi](docs/vendors.md) · [Sophos Firewall](docs/sophos.md) |
| Geliştirme | [Mimari](docs/architecture.md) · [Geliştirici rehberi](docs/development.md) · [Test raporu](docs/report.md) · [Değişiklikler](CHANGELOG.md) |
| Proje hafızası | [Yeni oturuma başla](AGENTS.md) · [Son durum](memory-bank/activeContext.md) · [Kararlar](memory-bank/decisions.md) · [İşlem günlüğü](memory-bank/audit.jsonl) |

### Farklı bir modelle devam etmek

Depoyu okuyabilen bir asistana önce [AGENTS.md](AGENTS.md) dosyasını okutun. Sohbet geçmişi gerekmez. Depoya erişemeyen bir model için aşağıdaki komutla tek dosyalık bir [devir paketi](memory-bank/README.md) oluşturun. İçeriği paylaşmadan önce gözden geçirin.

```bash
python3 scripts/memory.py context --full --json > handoff.json
```

---

<p align="center">
  <img src="src/media/icon.png" alt="ThreatFeed Hub simgesi" width="64" height="64"><br>
  <strong>ThreatFeed Hub</strong> · <a href="https://github.com/goktugorgn">Göktuğ Örgün</a>
</p>
<p align="center">
  <a href="CONTRIBUTING.md">Katkıda bulunma</a> ·
  <a href="SECURITY.md">Güvenlik</a> ·
  <a href="LICENSE">MIT lisansı</a> ·
  <a href="docs/licenses.md">Bağımlılıklar</a>
</p>
