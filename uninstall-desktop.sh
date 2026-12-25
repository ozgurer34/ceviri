#!/usr/bin/env bash
set -euo pipefail

DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
DESKTOP_FILE="$DATA_HOME/applications/ceviri.desktop"
ICON_FILE="$DATA_HOME/icons/hicolor/scalable/apps/ceviri.svg"

rm -f "$DESKTOP_FILE" "$ICON_FILE"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$DATA_HOME/applications" || true
fi

if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 --noincremental || true
fi

echo "Çeviri uygulamasının menü kaydı ve simgesi kaldırıldı."
echo "Proje dosyalarına dokunulmadı."
