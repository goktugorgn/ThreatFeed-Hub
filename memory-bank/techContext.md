# Teknik çalışma ortamı

Kaynak depo [goktugorgn/ThreatFeed-Hub](https://github.com/goktugorgn/ThreatFeed-Hub). Kod dalı `main`, üretilen veri dalı `feeds`. Ayarlar [config/settings.toml](../config/settings.toml) içinde. Gerçek çalışma için sırların sohbetten taşınması gerekmez. SGB anahtar istemez. GitHub Actions kendi geçici tokenını kullanır.

## Yayını doğrulama

`main` üzerinde uygulama güncellenince Pages içeriği bir sonraki başarılı liste yayınıyla yenilenir. Yalnızca Pages paketini yeniden dağıtmak mevcut `feeds` dalındaki paneli kullanır. [Saatlik akış](../.github/workflows/hourly.yml) ve [yedek zamanlayıcı](../ops/cloudflare-scheduler/worker.mjs) ortak yayın akışına bağlanır. Tarayıcıda eski görünüm kalırsa önbelleği atlayarak yenile ve yayın kimliğini karşılaştır.

## Yeni bir makinede

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install -e . --no-build-isolation
python scripts/memory.py check
python scripts/memory.py context
```

Bellek komutları yalnızca Python 3.12+ standart kütüphanesini kullanır. Kısa devir için bağımlılık kurulumu gerekmez. Yazılımın tek çalışma zamanı bağımlılığı idna. Yönetilen paket dosyaları `pyproject.toml`, `requirements.txt` ve `requirements-dev.txt`. Üretim kurulumu wheel özetini de doğrular. Ortamın kendi sanal ortam yolunu kullan.

## Çevrimdışı test sırası

```bash
ruff check .
ruff format --check .
mypy src scripts/memory.py
pytest -q --cov=threatfeed --cov-report=term-missing
python -m build --no-isolation
threatfeed sync --mode full --config tests/fixtures/offline.toml
threatfeed validate --config tests/fixtures/offline.toml
```

- Testler geçici Git depoları kullanır ve DNS’i yasaklar. Çevrimdışı örneğin çıktı kökü `var/offline`. Üretim ayarında SGB etkin olduğundan yanlışlıkla ayar bayrağını atlama.
- İlgili ek kontroller `actionlint .github/workflows/*.yml`, `bandit -r src scripts -ll`, `PYTHONPATH=src python -m threatfeed.scanning`. Bağımlılık denetimi ağ kullanır. Tarayıcı testi Playwright ve Chrome gerektirir. [Geliştirme rehberi](../docs/development.md) ayrıntıları içerir.
- Yeni bir testten önce önceki ölçümü [teslim raporunda](../docs/report.md) bul. Bir milyonluk sentetik ölçüm ağ süresini kapsamaz. Gerçek SGB hızını bundan çıkarsama.

## Yayın kontrolü

İlk olarak [Actions](https://github.com/goktugorgn/ThreatFeed-Hub/actions) sayfasında tetikleyici, commit, deneme numarası ve sonucu kontrol et. Başarılı son yayın başarısız son denemeyi gizleyebilir. Okuma erişimi varsa `git ls-remote --heads origin main feeds` ile dal uçlarını öğren. Tek bir feeds SHA'sı üzerinden genel durum, istatistik ve manifesti oku. Ham IOC listesini veya envanteri modele verme. Karşılaştırmalar için yalnızca sayılar ve özetler gerekir.

Kurtarma için [GitHub rehberi](../docs/github-actions.md) ve [sorun giderme](../docs/troubleshooting.md) kullan. Gizli bilgi, ham HTTP gövdesi veya özel kural satırlarını paylaşma. Saat başında GitHub hourly.yml, 30. dakikada Cloudflare Worker kontrol eder. İki yol da sync.yml kullanır. Güncel kaynaklar yeni yayın üretmez. GitHub geçmişinde hem hourly.yml hem sync.yml kayıtlarına bak. Çalışmanın gerçekten başladığını ve bittiğini ayrıca doğrula.
