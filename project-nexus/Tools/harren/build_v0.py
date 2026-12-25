"""Simple first versions of the large buildings, replaced one by one by places.py and castle.py."""
from houses import *
def lathe_m(prof, seg): m = lathe(prof, seg); return m
def towr(m, x, z, r, h, rh, y=-3, seg=(24, 14, 8), top='harren_slate', cren=False):
    s = seg[m.lv]; m.add('harren_stone_big', lathe([(r*1.1, y), (r*1.02, 1.4), (r*.98, h), (r*1.14, h+.8), (r*1.14, h+2.2)], s).at(x, 0, z)); m.add('harren_stone_big', lathe([(r*.9, h+1.2), (r*.9, h+2.2)], s).at(x, 0, z)) if cren else m.add(top, lathe([(r*1.36, h+2.0), (r*1.16, h+2.9), (r*.66, h+rh*.55+2), (.03, h+rh+2)], s).at(x, 0, z))
