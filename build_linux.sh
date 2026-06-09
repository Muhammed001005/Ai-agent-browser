#!/usr/bin/env bash
set -euo pipefail

echo "Installing dependencies..."
pip install -r requirements.txt pyinstaller

echo "Building executable..."
pyinstaller --noconfirm --onefile --windowed \
    --name "GodotAIBuilder" \
    --add-data "godotai:godotai" \
    main.py

echo ""
echo "Done! Find the binary at:  dist/GodotAIBuilder"
