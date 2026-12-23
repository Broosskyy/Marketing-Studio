#!/usr/bin/env python3
"""Fills the native libraries of a Godot Android template up to full 16 KB pages.

Only for the PC emulator with 16 KB memory pages: it imitates them with 4 KB ones and fails when a
library ends in the middle of such a page. Real devices do not need this.
"""
import os, sys, zipfile

path = sys.argv[1]
with zipfile.ZipFile(path) as source, zipfile.ZipFile(path + ".new", "w") as target:
    for item in source.infolist():
        data = source.read(item)
        if item.filename.endswith(".so"): data += bytes(-len(data) % 16384)
        target.writestr(item, data, compress_type=item.compress_type)
os.replace(path + ".new", path)
print("padded " + path)
