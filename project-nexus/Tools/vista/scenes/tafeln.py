"""Material boards: six materials of a region as slabs of 1.5 m in the same daylight. The names stand in inhalt.py."""
from elven import *
import importlib, inhalt

def board(region, names):
    basics(); town_mats(); folk_mats(); forest_mats(); m = importlib.import_module('scenes.'+region); hasattr(m, 'mats') and m.mats(); s = Scene(); mat('boardback', 'plaster', '3a4044', '32383c', '2c3134', k=(.2,), rough=.9, spec=.2); s.add('boardback', box(16, .2, 6, (0, -.2, 0))); s.add('boardback', box(16, 6, .2, (0, 0, 1.4)))
    for k, n in enumerate(names):
        x = (k-2.5)*1.62; s.add(n, box(1.5, 1.5, .16, bev=.03).at(M=T((x, .03, .55), 0, 1, 10)))
        s.add(n, ball(.3, 4, (0, 0, 0)).at(x+.42, .3, -.35))
    s.light(sunD=sun(-140, 42), sunC=(9, 7.8, 6), zen=(.3, .42, .62), hor=(.75, .8, .85), glow=(.6, .5, .35), sunR=.03); s.look((0, 1.5, -9.2), (0, .74, .2), 11.6); s.post = dict(ev=.15, vig=.1); return s
def add(w): shot('tafel_'+w['id'], 1536, 288, 200)(lambda: board(w['id'], [n for n, _ in w['tafel']]))
for w_ in inhalt.WELTEN: add(w_)
