#!/bin/sh
# Build once, then run both halves of the scripted walkthrough side by side and print the short results.
cd "$(dirname "$0")"; export SIM_OUT=${SIM_OUT:-/tmp/nexus-sim}; mkdir -p "$SIM_OUT"; python3 build.py build || exit 1
for p in ${PARTS:-opening city play arms menus show person modes online look}; do (timeout 600 python3 build.py ${T:-700} $p > "$SIM_OUT/$p.txt" 2>&1) & done; wait
for p in ${PARTS:-opening city play arms menus show person modes online look}; do echo "== $p"; grep -E "^(PASS|FAIL)|EXCEPT|ERROR|at Nexus|^[0-9]+ x |^passed|LIMIT|missing" "$SIM_OUT/$p.txt" | cut -c1-${W:-420} | head -${N:-50}; done
