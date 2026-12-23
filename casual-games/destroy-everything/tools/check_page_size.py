#!/usr/bin/env python3
"""Checks that every 64-bit native library in an APK is built for 16 KB memory pages (Google Play rule)."""
import struct, sys, zipfile

wrong = 0
with zipfile.ZipFile(sys.argv[1]) as apk:
    libraries = [n for n in apk.namelist() if n.endswith(".so") and ("arm64-v8a" in n or "x86_64" in n)]
    for name in libraries:
        data = apk.read(name)
        table, (size, count) = struct.unpack_from("<Q", data, 32)[0], struct.unpack_from("<HH", data, 54)
        aligns = [struct.unpack_from("<Q", data, table + i * size + 48)[0] for i in range(count)
                  if struct.unpack_from("<I", data, table + i * size)[0] == 1]
        good = bool(aligns) and min(aligns) >= 16384
        wrong += not good
        print("%s %s: %s" % ("OK" if good else "WRONG", name, sorted(set(aligns))))
if not libraries: print("WRONG no 64-bit libraries found")
sys.exit(1 if wrong or not libraries else 0)
