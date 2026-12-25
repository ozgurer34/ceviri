#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
RUN_SCRIPT="$APP_DIR/run.sh"
PYTHON="$APP_DIR/.venv/bin/python"
ICON_SOURCE="$APP_DIR/assets/ceviri_logo.svg"

DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
APPLICATIONS_DIR="$DATA_HOME/applications"
ICONS_DIR="$DATA_HOME/icons/hicolor/scalable/apps"
DESKTOP_FILE="$APPLICATIONS_DIR/ceviri.desktop"

for file in "$APP_DIR/main.py" "$RUN_SCRIPT" "$ICON_SOURCE"; do
    if [[ ! -f "$file" ]]; then
        echo "Hata: Gerekli dosya bulunamadı: $file" >&2
        exit 1
    fi
done

if [[ ! -x "$PYTHON" ]]; then
    echo "Hata: .venv bulunamadı. Önce README.md içindeki kurulumu tamamlayın." >&2
    exit 1
fi

chmod +x "$RUN_SCRIPT"
mkdir -p "$APPLICATIONS_DIR" "$ICONS_DIR"
install -m 644 "$ICON_SOURCE" "$ICONS_DIR/ceviri.svg"

# Desktop Entry Exec alanı için özel karakterleri kaçır.
escape_desktop_value() {
    local value="$1"
    value="${value//\\/\\\\}"
    value="${value//\"/\\\"}"
    value="${value//\`/\\\`}"
    value="${value//\$/\\\$}"
    value="${value//%/%%}"
    printf '%s' "$value"
}

EXEC_PATH="$(escape_desktop_value "$RUN_SCRIPT")"
APP_PATH="$(escape_desktop_value "$APP_DIR")"

cat > "$DESKTOP_FILE" <<EOF_DESKTOP
[Desktop Entry]
Version=1.0
Type=Application
Name=Çeviri
GenericName=Metin Çevirisi
Comment=Otomatik dil algılamalı masaüstü çeviri uygulaması
Exec="$EXEC_PATH"
Path="$APP_PATH"
Icon=ceviri
Terminal=false
Categories=Utility;Office;
Keywords=translate;translation;translator;çeviri;
StartupNotify=true
StartupWMClass=ceviri
EOF_DESKTOP

chmod 644 "$DESKTOP_FILE"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPLICATIONS_DIR" || true
fi

if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 --noincremental || true
fi

echo "Çeviri uygulaması kullanıcı hesabına kaydedildi."
echo "Başlatıcı: $DESKTOP_FILE"
echo "Simge: $ICONS_DIR/ceviri.svg"
