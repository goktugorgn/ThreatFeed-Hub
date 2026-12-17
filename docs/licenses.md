# Lisans ve tedarik zinciri kaydı

- Yazılımın lisansı [MIT](../LICENSE). SGB içerikleri ve üçüncü taraf veriler bu kapsamın dışındadır. [SGB koşullarını](https://siberguvenlik.gov.tr/yasal-uyarilar) inceleyin.
- Tek çalışma zamanı bağımlılığı [idna 3.22](https://pypi.org/project/idna/3.22/) paketidir. BSD-3-Clause lisansı paket metadata ve dağıtım dosyası üzerinden kontrol edildi. GitHub ve Docker kurulumları wheel dosyasının SHA-256 özetini doğrular.
- Yerel ortamda incelenen geliştirme araçları arasında pytest, pytest-cov, Ruff, mypy, build, hatchling, pre-commit ve PyYAML MIT lisanslıdır. Bandit, pip-audit ve tarayıcı testi için Playwright Apache-2.0 lisanslıdır. Coverage Apache-2.0, pathspec ve certifi MPL-2.0 kullanır. Araçlar yayımlanan wheel içine gömülmez.
- Gitleaks ve actionlint yerel denetim için GitHub sürüm özetleri doğrulanarak kullanıldı. Eylemler commit kimliğiyle sabitlendi. Geliştirme gereksinimlerinde doğrudan sürümler sabittir. Dolaylı bağımlılıkların tamamı özet kilidine alınmamıştır. Docker taban etiketi hareketlidir. Üretimde seçilen imaj özetini ve imzaları ayrıca kaydedin.
