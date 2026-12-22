"""Kestrel Rally: the Kestrel body raised on block tyres with bolted arches, roof scoop, lamp bars, rack and skid plate."""
import nx, sys
import vehicles_kestrel as K
from vehicles_lib import *

K.RF, K.RR, K.FLARE, K.LIP, K.LIFT, K.BLOCKS = .392, .402, .048, 'car_trim', .085, True
WHEELS = (('f', K.HF, .375, .265, .865), ('r', K.HR, .385, .305, .870))
B_, T, D = 'brass', 'car_trim', 'steel_dark'

def dome_lamp(at, r, yaw=0, cover=False):
    q = [nx.lathe([(0, -r*.95), (r*.5, -r*.85), (r*.98, -r*.2), (r*1.02, 0)], 16, T, 'y', smooth_angle=50), lamp(r, (0, 0, 0), depth=r*.55), nx.box((r*1.9, .006, .008), (0, r*.08, 0), B_, 0), nx.box((.008, .006, r*1.9), (0, r*.08, 0), B_, 0), nx.pipe([(0, -r*.4, -r*.9), (0, -r*.4, -r*1.5)], r*.12, D, 6)]
    return shift(turn(nx.join(q, 'dome'), (0, 0, yaw)), *at)

def extra(B, S, G):
    two = (1, -1)
    # broad stripe pair over bonnet and roof, beside the brass spine
    for s in two:
        B.append(patch(S, strip([(s*.105, 2.02), (s*.105, .80)], 'z', .11, .45, 3), 'car_paint_c', .002, .006)); B.append(patch(G, strip([(s*.105, .02), (s*.105, -.40)], 'z', .11, .7, 3), 'car_paint_c', .002, .006))
    # roof scoop
    P = Skin.blob([(.08, .10, .02, 2.4, 0, 1.165), (.38, .19, .055, 2.8, 0, 1.225), (.70, .235, .085, 3.2, 0, 1.262), (.88, .24, .088, 3.4, 0, 1.262)], 'y', 28, 3); hole = rpoly([(-.205, 1.215), (.205, 1.215), (.205, 1.320), (-.205, 1.320)], .035, 3)
    B.append(shift(ceramic(P, K.SKIN, holes=[(hole, '+y', .12, T)], lines=[(grow(hole, .008), '+y', True), ([(0, 1), (0, .05)], '+z')], lw=.008, line=B_, w=.005, d=.008), 0, -1)); B += [nx.box((.008, .05, .09), (x, -.17, 1.268), B_, 0) for x in (-.10, 0, .10)]
    # roof rack with bar lamps, spare wheel and tool roll
    z = 1.355; rk = lambda x, y: (x, y, z)
    for s in two:
        B.append(nx.pipe([rk(s*.42, .02), rk(s*.44, -.50), rk(s*.40, -1.10)], .013, T, 8))
        for y in (-.05, -.50, -.98): g = G.top(s*.40, y)[0]; B.append(nx.pipe([(s*.40, y, z), (s*(.40+.02), y, g.z-.01)], .010, B_, 6)); B.append(nx.cyl(.022, .012, 10, T, at=(s*.42, y, g.z+.003)))
    B += [nx.pipe([rk(-.43, y), rk(.43, y)], .010, T, 6) for y in (.0, -.40, -.62, -.84, -1.06)]
    B += [dome_lamp((x, .045, z+.055), .062) for x in (-.33, -.115, .115, .33)]
    w = wheel(.33, .20, 1, rim=.60, style='star', spokes=7, seg=24, tread=18, disc=None); turn(w, (0, -90, 0)); B.append(shift(w, 0, -.76, z+.115)); B.append(nx.sweep([(-.42, -.76, z), (-.30, -.76, z+.21), (0, -.76, z+.235), (.30, -.76, z+.21), (.42, -.76, z)], [(-.022, -.003), (.022, -.003), (.022, .003), (-.022, .003)], 'leather', up=(0, 0, 1)))
    # nose: bull bar with two large lamps, skid plate, tow eye
    bar = curve([(-.62, 1.98, .30), (-.50, 2.20, .33), (-.25, 2.31, .34), (.25, 2.31, .34), (.50, 2.20, .33), (.62, 1.98, .30)], 4); B.append(nx.pipe(bar, .017, D, 8))
    for s in two: B.append(nx.pipe(curve([(s*.25, 2.31, .34), (s*.25, 2.35, .46), (s*.25, 2.29, .585)], 3), .013, D, 8)); B.append(dome_lamp((s*.25, 2.37, .455), .092, -s*4)); B.append(nx.pipe([(s*.30, 2.29, .34), (s*.28, 1.95, .24)], .012, D, 6))
    B.append(nx.bevel(loops([[(-w, y, z), (w, y, z), (w, y, z-.018), (-w, y, z-.018)] for y, z, w in ((2.17, .325, .42), (2.05, .20, .50), (1.75, .125, .52), (1.05, .115, .52))], 'steel', angle=20), .005, 1))
    for k in range(4): B.append(nx.box((.60, .035, .010), (0, 1.62-.16*k, .100), D, .003, 1))
    for s in two:
        for y, zz in ((1.86, .150), (1.5, .112), (1.15, .108)): B.append(nx.cyl(.016, .02, 6, B_, at=(s*.45, y, zz)))
        # sliders, mud flaps, bonnet straps, snorkel, ladder
        B.append(nx.pipe(curve([(s*.80, .88, .20), (s*.955, .78, .19), (s*.965, 0, .19), (s*.955, -.66, .19), (s*.80, -.78, .20)], 4), .024, D, 8)); B += [nx.pipe([(s*.95, y, .19), (s*.74, y, .17)], .015, D, 6) for y in (.5, -.05, -.5)]
        for y in (.955, -1.77): B.append(nx.box((.27, .012, .27), (s*.86, y, .155), 'rubber', .004, 1)); B.append(nx.box((.27, .018, .03), (s*.86, y, .275), B_, .004, 1))
        for x, y in ((.40, 1.60), (.46, 1.05)): p = S.top(s*x, y)[0]; B += [nx.cyl(.022, .012, 12, T, at=p), nx.cyl(.010, .035, 8, B_, at=p, bev=.003)]
    sn = curve([(.60, .80, .80), (.63, .66, .86), (.635, .40, .99), (.60, .22, 1.13), (.60, .18, 1.24)], 4); B.append(nx.pipe(sn, .030, T, 10)); B.append(nx.bevel(nx.box((.10, .10, .09), (.60, .19, 1.28), T, 0, taper=(.9, .8)), .015, 1)); B += [nx.box((.075, .008, .010), (.60, .243, 1.255+.018*k), B_, 0) for k in range(3)]
    for x in (-.72, -.60): B.append(nx.pipe([(x*.62, -1.12, 1.345), (x*.75, -1.62, .985), (x*.92, -1.98, .84)], .010, B_, 6)) if False else None
    B.append(nx.pipe([(0, -2.20, .30), (0, -2.30, .30), (0, -2.33, .335), (0, -2.30, .37), (0, -2.26, .35)], .014, B_, 8))
K.EXTRA = extra

if __name__ == '__main__':
    nx.reset(); S, G = K.skins(); P = K.build(S, G); m = K.assemble('kestrel_rally', P, WHEELS); print('tris', m.tris(0), 'lod1', m.tris(1), 'body', count(m.nodes[0]['ob']))
    if 'x' in sys.argv: m.export('vehicles', ao_dist=.6)
    K.show('kestrel_rally', 'final' in sys.argv, ((38, 13), (150, 15)), (0, 0, .68))
