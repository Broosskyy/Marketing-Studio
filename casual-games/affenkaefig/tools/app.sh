#!/bin/sh
# Baut die Apps nach dist-app/: tools/app.sh android|windows|linux
# Braucht GODOT (4.8 mit Exportvorlagen). Android zusaetzlich: in den Godot-Editoreinstellungen Java- und Android-SDK-Pfad.
# Signiert wird mit GODOT_ANDROID_KEYSTORE_RELEASE_PATH, _USER und _PASSWORD. Den Schluessel nie ins Repo legen.
cd "$(dirname "$0")/.." || exit 1; G=${GODOT:-godot}
command -v "$G" >/dev/null || { echo "Godot nicht gefunden: GODOT=/pfad/zu/godot setzen"; exit 1; }
mkdir -p dist-app; Z0=$PWD/dist-app
[ "$1" = android ] || [ -f godot/data/h/stoff_farbe.bin ] || echo "Hinweis: die 2k-Oberflaechen fehlen (data/h), die App nimmt die 1k-Fassung. Siehe README, tools/pack-stoffe.py"
# Im Browser kommen Luftbilder als eigene Pakete nach, in der App stecken sie mit drin: Bau aus einer Kopie ohne .gdignore
K=$(mktemp -d); trap 'rm -rf "$K"' EXIT; cp -r godot/. "$K"; rm -f "$K"/data/*/.gdignore; cd "$K" || exit 1
case "$1" in
  android) Z=Affenkaefig.apk; P=Android;; windows) Z=Affenkaefig.exe; P=Windows;; linux) Z=Affenkaefig.x86_64; P=Linux;; *) echo "android, windows oder linux?"; exit 1;;
esac
"$G" --headless --path . --import </dev/null >/dev/null 2>&1
"$G" --headless --path . --export-release "$P" "$Z0/$Z" </dev/null 2>&1 | grep -E -A3 "ERROR|WARNING|rror:" | head -20
ls -la "$Z0/$Z"
