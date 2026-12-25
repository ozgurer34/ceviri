#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$APP_DIR/.venv/bin/python"

if [[ ! -x "$PYTHON" ]]; then
    echo "Hata: Proje sanal ortamı bulunamadı: $PYTHON" >&2
    echo "Kurulum için README.md dosyasındaki adımları izleyin." >&2
    exit 1
fi

exec "$PYTHON" "$APP_DIR/main.py" "$@"
