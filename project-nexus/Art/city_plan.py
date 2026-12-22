"""City plan in world plan coordinates (x east, y north, metres). Shared by the street builder and the layout writer."""
import math, numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity
PI = math.pi; G = .12; SEA = -4.5      # pavement level, water level
CANAL = sbox(-262, -98, 262, -78)
def fillet(P, R, n=10):
    """Closed polyline with rounded corners, R per corner."""
    o = []; P = [np.array(p, float) for p in P]
    for i, p in enumerate(P):
        a, b = P[i-1], P[(i+1) % len(P)]; u = (a-p)/np.linalg.norm(a-p); v = (b-p)/np.linalg.norm(b-p); r = R[i] if hasattr(R, '__len__') else R; th = math.acos(np.clip(u@v, -1, 1)); d = r/math.tan(th/2); s, e = p+u*d, p+v*d; c = p+(u+v)/np.linalg.norm(u+v)*r/math.sin(th/2); A0 = math.atan2(*(s-c)[::-1]); A1 = math.atan2(*(e-c)[::-1]); dA = (A1-A0+PI) % (2*PI)-PI
        o += [tuple(c+r*np.array([math.cos(A0+dA*k/n), math.sin(A0+dA*k/n)])) for k in range(n+1)]
    return o
LOOP = fillet([(-150, -200), (-150, 196), (150, 196), (150, -200)], [32, 55, 38, 46])           # clockwise seen from above
ROADS = [('loop', LineString(LOOP+LOOP[:1]), 14, 4), ('avenue', LineString([(0, -200), (0, -20)]), 16, 9), ('street_s', LineString([(-150, -20), (150, -20)]), 10, 3.5), ('street_n', LineString([(-150, 110), (150, 110)]), 10, 3.5),
         ('side_w', LineString([(-75, -20), (-75, 196)]), 9, 3.5), ('side_e', LineString([(75, -20), (75, 196)]), 9, 3.5), ('lane', LineString([(-150, -140), (150, -140)]), 8, 3.5), ('side_sw', LineString([(-75, -200), (-75, -140)]), 9, 3.5), ('side_se', LineString([(75, -200), (75, -140)]), 9, 3.5)]
# V2: roads that lead out of the core to the bridges of the new districts
EXT = [('ext_s', LineString([(0, -200), (0, -246)]), 10, 3.4), ('ext_s2', LineString([(104, -200), (104, -246)]), 9, 3), ('ext_sw', LineString([(-134, -186), (-152, -194), (-176, -200), (-200, -206), (-218, -218), (-231, -231)]), 9.4, 3.2), ('ext_se', LineString([(130, -186), (150, -196), (176, -201), (200, -206), (218, -218), (231, -231)]), 9.4, 2.8),
       ('ext_e', LineString([(150, -17), (163, -15.2), (176, -14), (200, -13.4), (224, -13), (246, -13)]), 10, 3.2), ('ext_w', LineString([(-150, -20), (-176, -19), (-200, -17.5), (-224, -16.4), (-246, -16)]), 9, 3)]
ROADS += EXT; NEWROAD = unary_union([l.buffer(w/2+s_-.4, cap_style=2, join_style=1) for _, l, w, s_ in EXT])
LAND = Polygon([(-246, -216), (-216, -246), (216, -246), (246, -216), (246, 243), (-246, 243)])
def _rounded(g, r=5): return g.buffer(r, 12).buffer(-r, 12)
ROAD = _rounded(unary_union([l.buffer(w/2, cap_style=2, join_style=1, quad_segs=12) for _, l, w, _ in ROADS]))
WALK = unary_union([l.buffer(w/2+s, cap_style=2, join_style=1, quad_segs=12) for _, l, w, s in ROADS]).difference(ROAD)
BR = {'avenue': sbox(-17, -98, 17, -78), 'west': sbox(-162, -98, -138, -78), 'east': sbox(138, -98, 162, -78)}   # bridge decks
BRIDGES = unary_union(list(BR.values()))
SURF = unary_union([LAND.difference(CANAL), BRIDGES])
PLAZA = sbox(-70.5+3.5, -15+3.5, 70.5-3.5, 105-3.5); PC = (0, 45)
# ---------------------------------------------------------------- buildings: name -> (width, depth, y offset of the box centre)
FP = dict(house_a=(12, 12, 0), house_b=(9.4, 13.2, 0), house_c=(15, 15, 0), house_d=(15, 12, 0), mid_terrace=(32, 26, 0), mid_corner=(30, 24, 0), mid_atelier=(26, 18, 0), mid_court=(36, 28, 0), tower_spindle=(49.2, 49.2, 0), tower_sail=(46, 18, 0), tower_lantern=(33, 33, 0), tower_ziggurat=(48.2, 50, 0), tower_arbor=(35, 35, 0), tower_gate=(47, 25.4, 0), arcade_hall=(28.8, 22.6, 0), garage_workshop=(30.6, 20.6, 0), market_hall=(49, 25, 0))
HT = dict(house_a=19, house_b=15, house_c=25, house_d=17, mid_terrace=46, mid_corner=44, mid_atelier=56, mid_court=30, tower_spindle=222, tower_sail=156, tower_lantern=138, tower_ziggurat=219, tower_arbor=111, tower_gate=108, arcade_hall=16, garage_workshop=10, market_hall=16)
B = []   # (name, x, y, yaw) yaw clockwise, 0 = front looks north (+y)
def put(n, x, y, yaw=0): B.append((n, x, y, yaw))
def row(names, x, y, along, face, gap=.6):
    """Row of buildings with fronts on a line starting at (x,y), running east ('x') or north ('y'). face: yaw of the fronts. None/number = spacing."""
    p = 0
    for n in names:
        if not isinstance(n, str): p += n; continue
        w, d, _ = FP[n]; a = math.radians(face); fx, fy = math.sin(a), math.cos(a); c = p+w/2; put(n, x+(c if along == 'x' else 0)-fx*d/2, y+(c if along == 'y' else 0)-fy*d/2, face); p += w+gap
    return p
put('tower_spindle', 0, 152, 180)
# west of the plaza: arcade hall between houses
put('house_c', -91.2, -3.6, 90); row(['house_b', 'house_a'], -83.5, 5, 'y', 90); put('arcade_hall', -95.2, 46, 90); row(['house_a', 'house_d', 'house_b'], -83.5, 62.6, 'y', 90)
put('mid_corner', -124.5, 4.2, 270); row(['house_d', 'house_b', 'house_a'], -138.6, 19.6, 'y', 270); put('tower_lantern', -121, 85, 0)
# east of the plaza
row(['house_d', 'house_b', 'house_a', 'house_a'], 83.5, -11, 'y', 270); put('tower_arbor', 112, 61, 270); put('house_c', 91.2, 93.7, 270); row(['house_a', 'house_d', 'house_b'], 138.6, -11, 'y', 90); put('mid_atelier', 126, 91.6, 0)
# north blocks
put('mid_court', -114, 133, 180); 
row(['house_b', 'house_a', 'house_d'], -83.5, 147.2, 'y', 90); put('mid_atelier', -111.5, 163, 0)
put('mid_corner', 98.2, 131.2, 180); row(['house_a', 'house_c'], 138.6, 119, 'y', 90); put('tower_lantern', 108, 166.4, 0)
# canal north side
row(['mid_corner', 'house_a', 'house_b', 'house_d'], 18, -29.2, 'x', 0); row(['mid_court'], 101, -29.2, 'x', 0)
row(['house_c', 'mid_atelier', 'house_a', 'mid_terrace'], -137.5, -29.2, 'x', 0); row(['house_d'], -34.4, -29.2, 'x', 0)
row(['house_b', 'house_a', 'house_b', 'house_a'], 54, -69.5, 'x', 180); row(['house_a', 'house_b', 'house_a', 'house_d'], -136, -70, 'x', 180)
# canal south side, fronts towards the lane, gardens on the quay
row(['house_c', 'house_a', 'house_b'], 17.6, -132.2, 'x', 180); row(['house_d', 'mid_atelier', 'house_a'], 80, -132.2, 'x', 180)
row(['house_b', 'house_a', 'house_c'], -55, -132.2, 'x', 180); row(['house_a', 'mid_atelier', 'house_b'], -132, -132.2, 'x', 180)
# south blocks along the grand avenue and boulevard
put('mid_terrace', 31, -164.4, 270); row(['house_a', 'house_b', 'house_a'], 67, -188, 'y', 90)
put('mid_terrace', -31, -164.4, 90); row(['house_d', 'house_b', 'house_b'], -67, -188, 'y', 270)
put('mid_court', 113, -162, 180); put('mid_corner', -112, -162, 180); 
# west outer blocks
put('tower_ziggurat', -190, 40, 90); put('tower_gate', -193, -164, 90); row(['mid_terrace'], -161.6, -70, 'y', 90); row(['house_d', 'house_a', 'house_b'], -161.6, -33, 'y', 90); row(['house_a', 'house_c', 'mid_court'], -161.6, 74, 'y', 90); put('house_c', -183.5, 160, 90); put('house_a', -169, -124, 90)
# east outer blocks: garage on the race loop
put('garage_workshop', 172.4, -40, 270); row(['house_c', 'mid_atelier', 'house_a'], 161.6, -19, 'y', 270); put('mid_court', 175.8, 58, 270); row(['house_b', 'house_d', 'mid_corner'], 161.6, 80, 'y', 270); put('tower_sail', 194, -160, 90)
put('tower_arbor', 204, 122, 270); row(['house_d', 'house_b', 'house_a', 'mid_terrace'], 219, -66, 'y', 90); row(['house_a', 'house_c'], 219, 20, 'y', 90); row(['house_a', 'house_b'], 161.6, -126, 'y', 270); row(['house_b', 'house_a', 'house_d'], 161.6, -190, 'y', 270); row(['house_c', 'house_a'], 175, 170, 'y', 270)
put('tower_sail', -205, 118, 270); row(['house_a', 'house_b', 'house_d'], -219, -62, 'y', 270); row(['mid_terrace'], -219, 152, 'y', 270); row(['house_a', 'house_c', 'house_b'], -161.6, -196, 'y', 90)
# harbour front and northern edge
put('market_hall', 66, -226, 0); row(['house_a', 'house_b', 'house_a', 'house_d'], -118, -211.6, 'x', 0); row(['house_c', 'house_b', 'house_a'], 100, -211.6, 'x', 0)
row(['house_a', 'house_d', 'house_b', 'house_a', 'house_c', 'house_a', 'house_b'], -112, 207.6, 'x', 180); row(['house_b', 'house_a', 'house_c', 'house_a', 'house_d', 'house_b', 'house_a'], 18, 207.6, 'x', 180)
def footprint(b, grow=0): n, x, y, yaw = b; w, d, oy = FP[n]; return affinity.translate(affinity.rotate(sbox(-w/2-grow, -d/2-grow, w/2+grow, d/2+grow), -yaw, origin=(0, 0)), x, y)
GONE = [b for b in B if footprint(b, .3).intersects(NEWROAD)]
B = [b for b in B if not footprint(b, .3).intersects(NEWROAD)]   # houses that stood where the new roads run
TAKEN = unary_union([footprint(b) for b in B])
# ---------------------------------------------------------------- green areas, trees and furniture
def garden_beds():
    g = [sbox(30, 124, 66, 181), sbox(-66, 124, -30, 181)]; g += [sbox(a, -116, b, -104) for a, b in ((20, 60), (64, 100), (104, 135), (-60, -20), (-100, -64), (-135, -104))]
    g += [sbox(-58, -66, -20, -48), sbox(20, -66, 48, -56), sbox(104, 8, 122, 40), sbox(-104, -186, -86, -178), sbox(-160, 170, -140, 184) if 0 else sbox(190, 60, 217, 95), sbox(-217, 72, -194, 92), sbox(-217, -6, -192, 8), sbox(162, -108, 215, -101), sbox(-215, -108, -162, -101), sbox(90, -190, 134, -181), sbox(-160+0, 222, -20, 229), sbox(20, 222, 160, 229), sbox(-30, -240, -12, -218), sbox(12, -240, 30, -218)]
    g += [sbox(sx*236.2-2, y, sx*236.2+2, y+15) for sx in (-1, 1) for y in list(range(-70, 205, 24))+[-206, -182, -158, -134]]+[sbox(x, -238, x+15, -234) for x in (-206, -182, -158, -134, -110, -86, 128, 176)]
    k = TAKEN.buffer(1.2, join_style=2); w = unary_union([ROAD, WALK]).buffer(.8); return [q for p in g for q in _parts(p.intersection(LAND).difference(k).difference(w)) if q.area > 30]
def _parts(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']
def along(name, off, step, start=6, side=1, clear=7):
    """Points beside a road, off metres outside the kerb. Returns (x, y, yaw towards the road)."""
    _, l, w, s = [r for r in ROADS if r[0] == name][0]; others = unary_union([q.buffer(v/2) for n, q, v, _ in ROADS if n != name]); o = []; d = start
    while d < l.length-2:
        p, q = l.interpolate(d), l.interpolate(d+.1); t = np.array([q.x-p.x, q.y-p.y])/.1; n = np.array([t[1], -t[0]])*side; x, y = p.x+n[0]*(w/2+off), p.y+n[1]*(w/2+off); P = Point(x, y); d += step
        if P.distance(others) < clear or P.distance(ROAD) < off-.25 or CANAL.buffer(1.5).contains(P) or not SURF.contains(P): continue
        o.append((x, y, math.degrees(math.atan2(-n[0], -n[1])) % 360))
    return o
def furnish():
    I = []; rng = np.random.default_rng(4); pits = []; used = []
    def add(m, x, y, yaw=0, s=1, z=G, pit=False, r=.6, force=False):
        P = Point(x, y)
        if not force and (P.distance(TAKEN) < r or any((x-a)**2+(y-b)**2 < (r+c)**2 for a, b, c in used)): return False
        I.append((m, x, y, z, yaw % 360, s)); used.append((x, y, r)); pit and pits.append((x, y)); return True
    tr = lambda sp, x, y, s=1, pit=True, r=1.0: add(sp, x, y, rng.uniform(0, 360), s*rng.uniform(.85, 1.12), pit=pit, r=r)
    for sd in (1, -1):
        for x, y, a in along('avenue', 1.5, 24, 14, sd, 5): add('street_lamp', x, y, a+90); add('banner', x, y, a+(90 if sd > 0 else -90), 1, 3.0, force=True)
        for x, y, a in along('avenue', 1.5, 12, 8, sd, 6): tr('tree_plane', x, y, .72)
        for x, y, a in along('avenue', 6.6, 12, 8, sd, 6): tr('tree_plane', x, y, .66)
        for x, y, a in along('avenue', 3.6, 24, 20, sd, 6): add('bench', x, y, a+180, r=1); add('bin', x, y+2.2, a, r=.4)
        for k, (x, y, a) in enumerate(along('loop', 1.0, 27, 9+13*(sd > 0), sd, 9)): add('street_lamp_tall', x, y, a)
        for k, (x, y, a) in enumerate(along('loop', 1.2, 13.5, 16, sd, 9)): tr(['tree_ginkgo', 'tree_plane', 'tree_cypress'][k//4 % 3], x, y, .7 if k//4 % 3 == 1 else .85)
        for n, sp in (('street_s', 'tree_ginkgo'), ('street_n', 'tree_blossom'), ('side_w', 'tree_blossom'), ('side_e', 'tree_ginkgo'), ('lane', 'tree_blossom'), ('side_sw', 'tree_ginkgo'), ('side_se', 'tree_blossom')):
            for x, y, a in along(n, .9, 26, 13+11*(sd > 0), sd, 7): add('street_lamp', x, y, a+90)
            for x, y, a in along(n, 1.1, 13, 18, sd, 7): tr(sp, x, y, .72)
            for k, (x, y, a) in enumerate(along(n, .9, 39, 21, sd, 7)): add(['bench', 'bin', 'planter_round'][k % 3], x, y, a+(180 if k % 3 == 0 else 0), .8 if k % 3 == 2 else 1, r=.8)
    # plaza: trees and cafes on the long sides, clear 92 x 92 m in the middle
    for sx in (-1, 1):
        for k in range(9): tr('tree_plane' if k % 2 else 'tree_ginkgo', sx*63, -5+k*12.4, .8); k < 8 and add('street_lamp', sx*56.5, 1+k*12.4, 0) if k % 2 == 0 else (k < 8 and add('bench', sx*56.5, 1+k*12.4, -90*sx, r=1.1))
        for k in range(6): y = 2+k*17.5; add('cafe_table', sx*59.6, y, 40*k, r=1.2); add('parasol', sx*59.6+.75, y+.75, 20*k, force=True); add('cafe_table', sx*66.0, y+4, 70*k, r=1.2)
    for x in (-44, -30, 30, 44): add('planter_round', x, 98.4, 0, 1.2, r=1.2); add('planter_round', x, -8.4, 0, 1.2, r=1.2)
    add('fountain', 0, 94.5, 0, 1, r=7); add('statue', -46, 95, 180, 1, r=2); add('statue', 46, 95, 180, 1, r=2); add('kiosk', -56, 98, 160, r=2.5); add('kiosk', 56, 98, 200, r=2.5); add('kiosk', 24, -224, 0, r=2.5)
    for x in range(-60, 61, 5): (abs(x) < 9 or abs(x) > 12) and add('bollard', x, -14.4, 0, r=.2)
    add('holo_terminal', -20, 98, 180, r=.8); add('holo_terminal', 20, 98, 180, r=.8); add('holo_terminal', -22, -9, 0, r=.8); add('vending_machine', -80.6, 60.8, 90, r=.4); add('vending_machine', -80.6, 31.2, 90, r=.4)
    # harbour promenade and quays
    for k in range(-20, 21): x = k*11; y = -243 if abs(x) < 214 else 0; (y and k % 2 == 0 and add('street_lamp', x, y, 90)); (y and k % 2 and add('bench', x, y, 180, r=1))
    for x, y, a in ((-60, -251, 180), (150, -251, 180)): add('sky_dock', x, y, a, r=6, force=True, z=0)
    for sx in (-1, 1):
        for k in range(13): y = -68+k*24; add('street_lamp', sx*243, y, 0); add('bench', sx*242.6, y+12, 90*sx, r=1); k % 2 and tr('tree_plane', sx*224, y+6, .7, r=1)
        for k in range(6): add('planter_long', sx*225, -195+k*17, 90, r=1.7)
    for k in range(-15, 16):
        x = k*8.6
        if 17 < abs(x) < 137: (k % 2 == 0 and add('street_lamp', x, -76.2, 90)); (k % 2 and add('bench', x, -75.9, 180, r=1)); (k % 2 == 0 and add('street_lamp', x, -99.8, 90)); (k % 2 and add('bench', x, -100.2, 0, r=1))
    for k, x in enumerate(np.arange(-228, 229, 13.0)):
        if all(abs(x-c) > w for c, w in ((0, 22), (-150, 15), (150, 15), (-36, 9))): add('ivy', x, -78.16, 180, 1, .35, force=True); add('ivy', x+5, -97.84, 0, 1, .35, force=True)
    for k in range(5): add('market_stall', 45+k*10.5, -211.2+.0, 0, r=1.8) if 0 else None
    for x, y, a in ((30, -216, 90), (30, -224.5, 90), (-40, -222, 200), (-46, -222, 170), (-40, -231, 20), (97, -226, 270)): add('market_stall', x, y, a, r=2)
    for x, y, a in ((14, -168, 270), (-14, -112, 90)): add('tram_stop', x-1.0*(1 if x > 0 else -1)*0, y, a, r=2.4)
    for x, y, a in ((12.5, -11.2, 0), (-12.5, -28.8, 180), (-12.5, -11.2, 90), (12.5, -28.8, 270), (-66.8, 101.2, 180), (66.8, 101.2, 180), (-83.2, 118.8, 0), (83.2, 118.8, 0), (-66.5, -11.6, 90), (66.5, -11.6, 270), (11.6, -133.2, 0), (-11.6, -146.8, 180), (-139.6, 118, 90), (139.6, 118, 270)): add('traffic_light', x, y, a, r=.3)
    for sx in (-1, 1): add('statue', sx*9.5, 226, 180, 1.15, r=2); [add('hedge', sx*(15+k*4.1), 238.5, 0, 1, r=1.9) for k in range(20)]
    add('statue', 0, -230, 0, 1.4, r=3)
    # gardens
    for g in garden_beds():
        x0, y0, x1, y1 = g.bounds; n = int(g.area/52); inn = g.buffer(-1.4)
        for _ in range(n*5):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if n > 0 and inn.contains(Point(x, y)) and tr(['tree_blossom', 'tree_plane', 'tree_ginkgo', 'tree_cypress'][int(rng.integers(4))], x, y, .8, False, 2.0): n -= 1
        for _ in range(int(g.area/26)):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if inn.contains(Point(x, y)): k = int(rng.integers(4)); add(['bush', 'flower_bed', 'bush', 'rock_a'][k], x, y, rng.uniform(0, 360), rng.uniform(.7, 1.1), r=1.0)
    I = [i for i in I if i[3] > 2 or i[0] in ('sky_dock', 'ivy') or NEWROAD.distance(Point(i[1], i[2])) > .5]; pits = [p for p in pits if NEWROAD.distance(Point(p)) > 1.4]
    return I, pits
def check():
    bad = 0; F = [footprint(b) for b in B]
    for i, b in enumerate(B):
        r = F[i].intersection(ROAD).area; w = F[i].intersection(WALK).area; c = F[i].difference(LAND.difference(CANAL)).area
        if r > .1 or c > .1 or w > 12: print('  !', b, 'road %.1f walk %.1f water %.1f' % (r, w, c)); bad += 1
        for j in range(i):
            a = F[i].intersection(F[j]).area
            if a > .2: print('  ! overlap', b, B[j], round(a, 1)); bad += 1
    print(len(B), 'buildings,', bad, 'problems'); return bad
if __name__ == '__main__':
    import sys; check(); from PIL import Image, ImageDraw; s = 2.2; im = Image.new('RGB', (1120, 1120), (60, 110, 120)); d = ImageDraw.Draw(im); T = lambda c: [(560+x*s, 545-y*s) for x, y in c]
    for g, c in ((LAND.difference(CANAL), (150, 150, 120)), (WALK, (190, 180, 160)), (PLAZA, (215, 200, 175)), (BRIDGES, (200, 200, 200)), (ROAD, (70, 70, 72))):
        for p in (g.geoms if hasattr(g, 'geoms') else [g]): d.polygon(T(p.exterior.coords), fill=c); [d.polygon(T(h.coords), fill=(150, 150, 120)) for h in p.interiors]
    d.polygon(T(PLAZA.exterior.coords), fill=(215, 200, 175)); d.polygon(T(CANAL.exterior.coords), fill=(60, 110, 120)); d.polygon(T(BRIDGES.geoms[0].exterior.coords), fill=(200, 200, 200)); [d.polygon(T(g.exterior.coords), fill=(110, 150, 70)) for g in garden_beds()]
    for b in B: P = footprint(b); h = HT[b[0]]; d.polygon(T(P.exterior.coords), fill=(255-min(h, 220), 120, 60+min(h, 190)), outline=(0, 0, 0)); a = math.radians(b[3]); d.line(T([(b[1], b[2]), (b[1]+math.sin(a)*8, b[2]+math.cos(a)*8)]), fill=(255, 255, 255), width=2); d.text(T([(b[1]-8, b[2])])[0], b[0].split('_')[1][:6], fill=(255, 255, 255))
    im.save(sys.argv[1])
    I, pits = furnish(); C = dict(tree=(30, 90, 30), street=(255, 230, 90), bench=(150, 80, 40)); im = Image.open(sys.argv[1]); d = ImageDraw.Draw(im)
    for m, x, y, z, a, s_ in I: q = T([(x, y)])[0]; c = C.get(m.split('_')[0], (200, 60, 160)); d.ellipse([q[0]-2, q[1]-2, q[0]+2, q[1]+2], fill=c)
    import collections; print(len(I), collections.Counter(i[0] for i in I)); im.save(sys.argv[1])
