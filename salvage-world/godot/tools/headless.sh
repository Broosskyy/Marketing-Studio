#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export SALVAGE_RESULTS="$(pwd)/../benchmarks/godot/linux-headless"
mkdir -p "$SALVAGE_RESULTS"
for kind in bots physics; do
    for count in 10 50 100; do
        "${GODOT:-godot}" --headless --fixed-fps 60 -- --bench "$kind" "$count" High
    done
done
