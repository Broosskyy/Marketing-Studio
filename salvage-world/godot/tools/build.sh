#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
mkdir -p build
"$GODOT" --headless --import
for test in traverse loop route; do
    "$GODOT" --headless --fixed-fps 60 -s "tests/$test.gd" > "build/$test.log" 2>&1 || { cat "build/$test.log"; exit 1; }
    cat "build/$test.log"
    if grep -Eq 'ERROR:|^FAIL ' "build/$test.log"; then exit 1; fi
done
time "$GODOT" --headless --export-release "Windows Desktop" build/SalvageWorld.exe
test -s build/SalvageWorld.exe
