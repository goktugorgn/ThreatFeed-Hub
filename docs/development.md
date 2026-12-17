# Geliştirici rehberi

Python 3.12+ ve Git kurulu bir ortamda çalışın. Proje kökünde sanal ortamı etkinleştirin.

```bash
python -m pip install -r requirements-dev.txt
python -m pip install -e . --no-build-isolation
pre-commit install
ruff check .
ruff format --check .
mypy src
pytest -q --cov=threatfeed --cov-report=term-missing --cov-report=html
python -m build --no-isolation
bandit -r src scripts -ll
pip-audit -r requirements-dev.txt
actionlint .github/workflows/*.yml
gitleaks dir --redact src
PYTHONPATH=src python -m threatfeed.scanning
```

Normal pytest çalışması DNS çözümlemesini engeller. Git entegrasyon testi geçici yerel bir depoya gönderim yapar. Ağ testi isteğe bağlıdır. `threatfeed check-api` tek bir küçük sayfa ister. Tam ölçekli deneme çalışmasını tekrarlı bağlantı testi olarak kullanmayın.

## Performans ve tarayıcı

```bash
PYTHONPATH=src python scripts/benchmark.py --count 1000000
python -m pip install playwright==1.66.0
PYTHONPATH=src python scripts/browser_test.py
```

Performans testi macOS ve Linux üzerinde `resource` kullanır. Tam işlemden sonra %1 ek kayıtla delta yürütür. Tarayıcı testi yerel Chrome, localhost erişimi ve ayrı bir geçici profille çalışır. Ekran görüntüleri `var/` altına yazılır. Her iki test sentetiktir. API anahtarı veya canlı IOC kullanılmaz.

## Genişletme

Yeni adaptör için `sources.Adapter` sözleşmesini izleyin. Kaynak kimliğini, doğrulanmış türünü, yayın zamanını ve kayıt kimliğini koruyun. HTTPS hedefini, filtreleri ve sayfa kurallarını doğrulayın. Kimlik bilgilerini ortamdan alın. Adaptörü yapılandırma doğrulamasına ve senkronizasyon seçim noktasına bağlayın. Yeniden dağıtımı ve etkinliği varsayılan olarak kapalı tutun. Başarısız sayfa ve iki kaynaklı silme testleri ekleyin.

Ürünler ortak düz metin biçimini kullanıyorsa `exporters.PRODUCTS` tablosu ve profil seçim motoru yeterlidir. Farklı sözdizimi için ayrı dönüştürücü, doğrulayıcı, belge bağlantısı ve kabul testi ekleyin. JSONL satır değişikliklerinde `SCHEMA` değerini yükseltin. Güncellemeden önce geri alma uyumluluğunu gözden geçirin.
