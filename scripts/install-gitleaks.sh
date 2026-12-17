#!/usr/bin/env bash
set -euo pipefail
dir=$(mktemp -d "$RUNNER_TEMP/gitleaks.XXXXXX")
cd "$dir"
curl --retry 3 --max-time 60 --fail --silent --show-error --location https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz -o gitleaks.tgz
echo "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb  gitleaks.tgz" | sha256sum -c -
tar xzf gitleaks.tgz gitleaks
echo "$dir" >> "$GITHUB_PATH"
