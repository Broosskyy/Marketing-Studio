#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
exe="$PWD/Builds/Linux/Kranichbucht.x86_64"
test -x "$exe"
base="$(mktemp -d "$PWD/Builds/run.XXXXXX")"
echo "$base"
timeout 90 "$exe" -batchmode -nographics -baySmoke -logFile "$base/route.log"
grep -F 'PASS pickup / extract / trade' "$base/route.log"
for q in 0 1 2; do
    mkdir "$base/$q"
    args=(-screen-width 1920 -screen-height 1080 -screen-fullscreen 0 -bayProfile "$q" -bayReport "$base/$q")
    timeout 150 "$exe" "${args[@]}" -logFile "$base/$q/wharf.log"
    for mode in bots physics; do
        for n in 10 50 100; do
            timeout 150 "$exe" "${args[@]}" -bayLoad "$mode" "$n" -logFile "$base/$q/$mode-$n.log"
            test -s "$base/$q/$mode-$n.json"
        done
    done
done
