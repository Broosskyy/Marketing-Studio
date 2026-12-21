#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${UNITY:?Set UNITY to the licensed 6000.3.31f1 Editor executable}"
mkdir -p Builds
case "${1:-}" in
  web) target=WebGL; method=Web ;;
  android) target=Android; method=Android ;;
  linux) target=Linux64; method=Linux ;;
  *) echo "Use web, android or linux"; exit 2 ;;
esac
"$UNITY" -batchmode -nographics -quit -projectPath "$PWD" -buildTarget "$target" \
    -executeMethod "Kranich.Editor.Ship.$method" -logFile "$PWD/Builds/$method.log"
case "$method" in
  Web) python3 Tools/serve.py --check ;;
  Android)
    python3 - <<'PY'
import zipfile
with zipfile.ZipFile('Builds/Kranichbucht.apk') as apk:
    assert apk.testzip() is None
    for name in ('AndroidManifest.xml','lib/arm64-v8a/libunity.so','lib/arm64-v8a/libil2cpp.so'):
        assert apk.getinfo(name).file_size>0
PY
    if command -v apksigner >/dev/null; then apksigner verify --verbose Builds/Kranichbucht.apk; fi ;;
  Linux) test -x Builds/Linux/Kranichbucht.x86_64 ;;
esac
