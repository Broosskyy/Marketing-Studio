#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
base=https://github.com/godotengine/godot-builds/releases/download/4.8-stable
curl -fsSL --retry 3 "$base/Godot_v4.8-stable_linux.x86_64.zip" -o "$work/godot.zip"
curl -fsSL --retry 3 "$base/Godot_v4.8-stable_export_templates.tpz" -o "$work/templates.tpz"
unzip -q "$work/godot.zip" -d "$work"
unzip -q "$work/templates.tpz" -d "$work/template"
engine="$work/Godot_v4.8-stable_linux.x86_64"
chmod +x "$engine"
export XDG_DATA_HOME="$work/data"
mkdir -p "$XDG_DATA_HOME/godot/export_templates"
mv "$work/template/templates" "$XDG_DATA_HOME/godot/export_templates/4.8.stable"
"$engine" --version
"$engine" --headless --path . --editor --import --quit 2>&1 | tee "$work/import.log"
if grep -E 'SCRIPT ERROR|Parse Error|ERROR:' "$work/import.log"; then exit 1; fi
"$engine" --headless --path . --quit-after 120 2>&1 | tee "$work/smoke.log"
if grep -E 'SCRIPT ERROR|Parse Error|ERROR:' "$work/smoke.log"; then exit 1; fi
"$engine" --headless --path . --script res://tests/gameplay_checks.gd 2>&1 | tee "$work/gameplay.log"
if grep -E 'SCRIPT ERROR|Parse Error|ERROR:' "$work/gameplay.log"; then exit 1; fi
mkdir -p "$work/site"
"$engine" --headless --path . --export-release Web "$work/site/index.html" 2>&1 | tee "$work/export.log"
if grep -E 'SCRIPT ERROR|Parse Error|ERROR:' "$work/export.log"; then exit 1; fi
for f in index.html index.wasm index.pck; do test -s "$work/site/$f"; done
mkdir -p dist
cp -a "$work/site/." dist/
python3 tools/finish_web_export.py dist "${VERCEL_GIT_COMMIT_SHA:-local}"
