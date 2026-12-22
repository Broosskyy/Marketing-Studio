#!/bin/sh
# Build once, then run the parts of the scripted walkthrough side by side and print the short results.
# PARTS="city play" picks parts, J=2 limits how many run at once, T is the simulated time limit in seconds.
cd "$(dirname "$0")"; export SIM_OUT=${SIM_OUT:-/tmp/nexus-sim}; mkdir -p "$SIM_OUT"; python3 build.py build || exit 1
export T; PARTS=${PARTS:-opening city districts play arms moves powers troops postmaster menus show person modes online look chapter2 chapter3 chapter4 chapter5 chapter6 sidequests replay}
printf '%s\n' $PARTS | xargs -P "${J:-4}" -I{} sh -c 'timeout 900 python3 build.py ${T:-1500} {} > "$SIM_OUT/{}.txt" 2>&1; true'
for p in $PARTS; do echo "== $p"; grep -E "^(PASS|FAIL)|EXCEPT|ERROR|at Nexus|^[0-9]+ x |^passed|LIMIT|missing" "$SIM_OUT/$p.txt" | cut -c1-${W:-420} | head -${N:-50}; done
