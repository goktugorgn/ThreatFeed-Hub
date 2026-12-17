<p align="center">
  <img src="src/media/icon.png" alt="ThreatFeed Hub simgesi" width="124" height="124">
</p>

<h1 align="center">ThreatFeed Hub</h1>

<p align="center">Örnek verilerle başlayın, ardından SGB bağlantısını doğrulayın.</p>

<p align="center">
  <a href="https://goktugorgn.github.io/ThreatFeed-Hub/">Canlı panel</a> ·
  <a href="README.md">Ana sayfa</a> ·
  <a href="docs/github-actions.md">GitHub Actions</a> ·
  <a href="docs/sophos.md">Sophos Firewall</a>
</p>

---

## İnternete bağlanmadan ilk deneme

Python 3.12+ ve bağımlılıklar kurulduktan sonra aşağıdaki örnek yerel dosyayı işler. Ayrılmış örnek alan adları kullanılır. Çıktılar gerçek tehdit verisi değildir ve canlı yayın dizininden ayrıdır.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
threatfeed sync --mode full --config tests/fixtures/offline.toml
threatfeed validate --config tests/fixtures/offline.toml
python -m http.server 8080 --bind 127.0.0.1 --directory var/offline/current
```

[Tarayıcıda açın](http://127.0.0.1:8080). İlk yayında geçmiş grafiği boş kalır. Sunucuyu Ctrl+C ile durdurun. Yukarıdaki dizin yalnızca test verisi içerir. Kurumsal yayınlarda `dashboard build` ile envanterden ayrılmış çıktıyı kullanın.

## SGB ile kullanım

1. [SGB koşullarını](https://siberguvenlik.gov.tr/yasal-uyarilar) ve kurumunuzun izin kapsamını doğrulayın. Proje sahibinin beyanına göre SGB etkinleştirilmiştir.
2. `threatfeed check-api` ile bağlantıyı sınayın. Kimlik bilgisi gerekmez.
3. `threatfeed sync --mode full` çalıştırın. Ardından `threatfeed validate` ve `threatfeed stats` ile sonuçları kontrol edin.
4. `threatfeed dashboard build` çıktısındaki dizini localhost üzerinde sunun. [Liste gezgininde](https://goktugorgn.github.io/ThreatFeed-Hub/#explorer) **Cihaz setleri** veya **Lite Feed** bölümünden ürün ve tür seçin. Tam liste (Full) için yaş sınırı yoktur. [Lite Feed](docs/vendors.md#lite-feed) yalnızca kaynağın son 90, 180 veya 365 günde yayımladığı kayıtları içerir. Parça sayısını kontrol edin. SHA-256 değerini görmek için dosya adına tıklayın.
5. [GitHub kurulumu](docs/github-actions.md) ile saatte bir güncelleyin. [Sophos kurulumunda](docs/sophos.md) gözlem moduyla başlayın. [Sorun giderme](docs/troubleshooting.md) belgesinde geri dönüş adımları bulunur.
