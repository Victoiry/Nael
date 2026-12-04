#!/bin/bash
# 🍎 ShortAction — compilation d'un .app macOS avec PyInstaller.
# Usage : ./scripts/compiler-macos.sh
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -m pip install --upgrade pyinstaller >/dev/null 2>&1 || true
python3 -m pip install -r requirements.txt -r requirements-macos.txt >/dev/null 2>&1 || true

python3 -m PyInstaller \
    --name ShortAction \
    --windowed \
    --noconfirm \
    --paths src \
    --add-data "translations:translations" \
    main.py

# signature ad-hoc (obligatoire pour que la permission TCC survive aux relances)
codesign --force --deep --sign - "dist/ShortAction.app" 2>/dev/null || true

echo
echo "✅ Compilation terminée : dist/ShortAction.app"
echo "   Pensez à accorder la permission « Suivi de la saisie » au premier lancement."