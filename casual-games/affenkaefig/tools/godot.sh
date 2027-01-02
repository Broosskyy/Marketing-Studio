#!/bin/sh
# Baut die Godot-Version fuers Web nach dist-godot/. GODOT zeigt auf Godot 4.8, die Web-Vorlagen muessen installiert sein.
cd "$(dirname "$0")/../godot" || exit 1; G=${GODOT:-godot}; mkdir -p ../dist-godot
[ -d data/a ] || python3 ../tools/pack-geo.py
[ -d data/b ] || python3 ../tools/klein.py
touch data/a/.gdignore data/b/.gdignore
[ -f data/anbauten.bin ] || "${GODOT:-godot}" --headless --path . -s tools/anbauten.gd   # Hauskoerper, die in haeuser.bin fehlen
[ "$1" = import ] && "$G" --headless --path . --import 2>&1 | grep -E "ERROR|error" | head -20
"$G" --headless --path . --export-release Web ../dist-godot/index.html 2>&1 | grep -E "ERROR|WARNING|error" | head -30
"$G" --headless --path . -s tools/luft.gd -- "$PWD/../dist-godot/luft.pck" res://data/b/ res://data/f/ 2>&1 | grep -E "ERROR|Paket"
"$G" --headless --path . -s tools/luft.gd -- "$PWD/../dist-godot/foto.pck" res://data/a/ res://data/g/ res://data/form/affe_nah.bin 2>&1 | grep -E "ERROR|Paket"
for k in welt:data/natur/,data/autos/,data/moebel/,data/form/affe.bin,data/form/putz.bin leute:data/form/; do "$G" --headless --path . -s tools/luft.gd -- "$PWD/../dist-godot/${k%%:*}.pck" $(echo "${k#*:}" | tr , '\n' | sed 's#^#res://#') 2>&1 | grep -E "ERROR|Paket"; done # leute ohne die feinste Stufe
gzip -9 -c ../dist-godot/index.wasm > ../dist-godot/motor.pck; rm -f ../dist-godot/index.png; ls -la ../dist-godot | awk '{print $5,$9}' | grep -E "wasm|pck"
