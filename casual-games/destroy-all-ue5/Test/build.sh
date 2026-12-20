#!/bin/sh
export ZIG_GLOBAL_CACHE_DIR=/tmp/zigcache
set -e
cd "$(dirname "$0")"
zig c++ -target wasm32-freestanding -nostdlib -fno-exceptions -fno-rtti -O3 -c port.cpp -o /tmp/da.o
zig wasm-ld --no-entry --allow-undefined --export-all --strip-all /tmp/da.o -o city.wasm
python3 pack.py
