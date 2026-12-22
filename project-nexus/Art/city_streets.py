"""Streets, plaza, quay walls and bridges. The ground is one seamless partition cut into ~123 m chunks, no overlapping paint."""
from city_lib import *
import city_plan as C
from city_plan import ROADS, ROAD, WALK, LAND, CANAL, SURF, PLAZA, PC, BR, BRIDGES, G, SEA
def _u(l): return unary_union(l) if l else Polygon()
def strip(l, o, w): return (l.parallel_offset(abs(o), 'left' if o > 0 else 'right', join_style=1, resolution=12) if abs(o) > 1e-6 else l).buffer(w/2, cap_style=2, join_style=1, quad_segs=12)
def marks():
    """Lane paint and crossings as polygons."""
    X = []; keep = []
    for n, l, w, s in ROADS:
        for n2, l2, w2, _ in ROADS:
            if n == n2: continue
            for p in C._parts(l.intersection(l2.buffer(.01))) or [g for g in [l.intersection(l2)] if not g.is_empty]:
                p = p.centroid; keep.append(p.buffer(max(w, w2)/2+9.5)); 
                if n == 'loop' or n2.startswith('ext_') or n.startswith('ext_'): continue
                d = l.project(p)
                for sg in (-1, 1):
                    e = d+sg*(w2/2+7.0)
                    if 3 < e < l.length-3:
                        a, b = l.interpolate(e-.1), l.interpolate(e+.1); t = np.array([b.x-a.x, b.y-a.y])/.2; nn = np.array([-t[1], t[0]]); c = np.array([(a.x+b.x)/2, (a.y+b.y)/2]); k = int((w-.6)/1.0)
                        for i in range(k): q = c+nn*(i-(k-1)/2)*1.0; X.append(Polygon([tuple(q+t*u*1.7+nn*v*.27) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
                        sl = c+t*sg*3.0+nn*(w/4)*sg*-1; X.append(Polygon([tuple(sl+t*u*.2+nn*v*(w/4-.35)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    K = _u(keep); L = []
    for n, l, w, s in ROADS:
        d = 0
        while d < l.length: L.append(strip(shapely.ops.substring(l, d, d+3), 0, .15)); d += 7
        for o in (w/2-.5, -(w/2-.5)):
            if n in ('loop', 'avenue'): L.append(strip(l, o, .14))
        if n == 'avenue': L += [strip(shapely.ops.substring(l, d, d+2), o, .12) for o in (4, -4) for d in range(0, int(l.length), 8)]
    paint = unary_union([_u(L).difference(K), _u(X)])
    chk = [sbox(-150-6.5+i*.8, 20+j*.8, -150-6.5+i*.8+.8, 20+j*.8+.8) for i in range(16) for j in range(3) if (i+j) % 2 == 0]; paint = unary_union([paint.difference(sbox(-157, 18, -143, 24.4)), _u(chk)]+[sbox(x, y, x+.2, y+4) for x in (-155.2, -151.6, -148.4+0, -144.9) for y in (10, 2)]+[sbox(x, y+3.8, x+2.4, y+4) for x in (-155.2, -147.3) for y in (10, 2)])
    dr = []
    for n, l, w, s in ROADS:
        for d in np.arange(9, l.length-3, 22):
            for o in (w/2-.28, -(w/2-.28)): dr.append(strip(shapely.ops.substring(l, d, d+.8), o, .42))
    man = [l.interpolate(d).buffer(.38, 8) for n, l, w, s in ROADS for d in np.arange(16, l.length-3, 41)]
    return paint.intersection(ROAD).buffer(0), _u(dr).intersection(ROAD), _u([affinity_shift(m, 1.9) for m in man]).intersection(ROAD)
from shapely import affinity
def affinity_shift(g, d): return affinity.translate(g, d, d)
def plaza():
    """Inlaid compass star. Returns {material: polygon}."""
    c = Point(PC); R = lambda r, n=24: c.buffer(r, n); ring = lambda a, b: R(b).difference(R(a)); ray = []; ray2 = []
    for i in range(16):
        a = 2*PI*i/16; l = 38 if i % 4 == 0 else 33 if i % 2 == 0 else 26; w = .135 if i % 2 == 0 else .09; P = lambda r, t: (PC[0]+r*math.sin(t), PC[1]+r*math.cos(t)); m = 14
        ray.append(Polygon([P(12.5, a), P(m+2, a-w), P(l, a)])); ray2.append(Polygon([P(12.5, a), P(l, a), P(m+2, a+w)]))
    bz = _u([ring(12, 12.3), ring(40.4, 40.7), ring(45.3, 45.6), ring(6.0, 6.2)]+[strip(LineString([(x, -12), (x, 102)]), 0, .12) for x in (-50, 50)])
    lime = unary_union([_u([r for i, r in enumerate(ray2) if i % 2 == 0]), ring(40.7, 42.6), ring(8.5, 10), ring(43.6, 45.3), R(3.2)]); teal = unary_union([ring(3.2, 6.0), ring(38.9, 40.4), _u([r for i, r in enumerate(ray2) if i % 2])]).difference(lime); dark = unary_union([_u([r for i, r in enumerate(ray) if i % 2 == 0]), ring(42.6, 43.6), ring(10, 12)]).difference(teal)
    outside = PLAZA.difference(R(45.6)); grid = _u([strip(LineString([(x, -12), (x, 102)]), 0, .5) for x in range(-60, 61, 10) if abs(x) != 50]+[strip(LineString([(-68, y), (68, y)]), 0, .5) for y in range(-5, 101, 10)]).intersection(outside); ax = sbox(-3.2, 91, 3.2, 102).intersection(outside); ax2 = sbox(-3.2, -12, 3.2, 0).intersection(outside)
    field = R(38.9).difference(unary_union([dark, teal, lime])); och = field.intersection(R(24)).difference(R(23)); lime = unary_union([lime, grid, ax, ax2, field.difference(R(24)), field.intersection(R(23))]).difference(bz).difference(dark).difference(teal); teal = teal.difference(bz); och = och.difference(bz); dark = dark.difference(unary_union([bz, lime])); rest = PLAZA.difference(unary_union([lime, dark, bz, teal, och])); return {'ceramic_teal': teal, 'limestone_dark': och, 'limestone': lime, 'paving_dark': dark, 'brass': bz.intersection(PLAZA), 'paving': rest}
def partition(pits):
    paint, dr, man = marks(); road = ROAD.intersection(SURF); metal = unary_union([dr, man]); paint = paint.difference(metal); D = {}
    low = {'asphalt': road.difference(unary_union([paint, metal])), 'roadpaint': paint.intersection(road), 'steel_dark': metal.intersection(road)}
    top = SURF.difference(ROAD); kerb = ROAD.buffer(.32, 12).difference(ROAD).intersection(top); beds = _u(C.garden_beds()); pit = _u([sbox(x-.75, y-.75, x+.75, y+.75) for x, y in pits]).difference(unary_union([kerb, beds])); pr = pit.buffer(.14, join_style=2).difference(pit).difference(kerb)
    band = ROAD.buffer(2.65, 12).difference(ROAD.buffer(2.35, 12)); q = unary_union([LAND.difference(CANAL).buffer(-.001).boundary.buffer(4.2, join_style=2).difference(LAND.difference(CANAL).boundary.buffer(3.8, join_style=2))]).intersection(top).difference(sbox(-300, 230, 300, 300)); bed_edge = beds.buffer(.3, join_style=2).difference(beds)
    pz = {k: v.difference(unary_union([pit, pr, kerb])) for k, v in plaza().items()}; acc = unary_union([kerb, pit, pr, beds, bed_edge, PLAZA]); lime = unary_union([band.intersection(top).difference(BRIDGES), q]).difference(acc)
    walk = unary_union([WALK, BRIDGES]).intersection(top).difference(unary_union([acc, lime])); rest = top.difference(unary_union([acc, lime, walk])); gate = sbox(-9, 210, 9, 243)
    hi = {'curb': kerb, 'dirt': pit, 'iron_black': pr, 'grass': beds, 'limestone': unary_union([lime, bed_edge, pz['limestone']]), 'paving': unary_union([walk, pz['paving']]), 'paving_dark': unary_union([rest, pz['paving_dark']]), 'brass': pz['brass'], 'ceramic_teal': pz['ceramic_teal'], 'limestone_dark': pz['limestone_dark']}
    prom = hi['paving_dark'].difference(C.Polygon(C.LOOP).buffer(12)); gr = _u([sbox(x-.2, -250, x+.2, 243) for x in np.arange(-246+6, 246, 12)]+[sbox(-250, y-.2, 250, y+.2) for y in np.arange(-240, 243, 12)]).intersection(prom); hi['paving_dark'] = hi['paving_dark'].difference(prom); hi['paving'] = unary_union([hi['paving'], prom.difference(gr)]); hi['limestone'] = unary_union([hi['limestone'], gr]); return low, hi
def chunks(pits):
    low, hi = partition(pits); out = []; N = 4; s = 492/N
    tot = sum(v.area for v in low.values())+sum(v.area for v in hi.values()); print('area check', round(tot), round(SURF.area))
    for i in range(N):
        for j in range(N):
            x0, y0 = -246+i*s, -249+j*s; bx = sbox(x0, y0, x0+s, y0+s); nx.reset(); m = MB(0); cx, cy = x0+s/2, y0+s/2; n = f'street_{i}{j}'
            with m.at((-cx, -cy, 0)):
                for k, g in low.items(): m.flat(g.intersection(bx), 0, k)
                for k, g in hi.items(): m.flat(g.intersection(bx), G, k)
                E = ROAD.intersection(SURF.buffer(.5)).boundary.intersection(bx)   # kerb faces
                for l in (E.geoms if hasattr(E, 'geoms') else [E]):
                    if l.geom_type != 'LineString': continue
                    c = list(l.coords)
                    for a, b in zip(c, c[1:]):
                        L = math.hypot(b[0]-a[0], b[1]-a[1])
                        if L < 1e-3 or (abs(a[1]+98) < .01 and abs(b[1]+98) < .01): continue
                        nn = (-(b[1]-a[1])/L*.05, (b[0]-a[0])/L*.05); mid = Point((a[0]+b[0])/2+nn[0], (a[1]+b[1])/2+nn[1])
                        if not ROAD.contains(mid): a, b = b, a
                        m.raw([(*a, 0), (*b, 0), (*b, G), (*a, G)], [(3, 2, 1, 0)] if 0 else [(0, 1, 2, 3)], 'curb'); 
            if not m.F: continue
            M = nx.Model(n); M.add(m.build(n, 20), n, collider='mesh', ao=False); M.export('city', ao_rays=0); out.append((n, cx, cy))
    return out
def quay():
    nx.reset(); m = MB(0); N_ = [(-246, 243), (-246, -78), (246, -78), (246, 243)]; S_ = [(246, -98), (-246, -98), (-246, -216), (-216, -246), (216, -246), (246, -216)]; import city_plan2 as C2; gaps = unary_union([BRIDGES.buffer(.3), *C2.DECKS.values(), sbox(-44.2, -82, -41.8, -74), sbox(-62, -250, -58, -240), sbox(148, -250, 152, -240)]); wall = [(.7, -9), (.55, SEA+.9), (.35, SEA+1.0), (.12, -1.0), (.12, -.75), (.3, -.7), (.3, -.35), (.12, -.3), (0, -.3), (0, G)]; cop = [(.0, G-.02), (.12, G+.02), (.12, G+.42), (.06, G+.5), (-.42, G+.5), (-.48, G+.42), (-.48, G)]
    for P, cl in ((N_, False), (S_, True)):
        m.band(P, wall, 'limestone', cl); L = LineString(P+(P[:1] if cl else [])).difference(gaps)
        for l in (L.geoms if hasattr(L, 'geoms') else [L]):
            c = list(l.coords); m.band(c, cop, 'limestone_dark', False)
            for e, s in ((0, 1), (-1, -1)): a, b = np.array(c[e]), np.array(c[1 if e == 0 else -2]); t = (b-a)/np.linalg.norm(b-a)*s; n = np.array([t[1], -t[0]]); m.raw([(*(a+n*o), z) for o, z in cop], [range(7) if e else range(6, -1, -1)], 'limestone_dark')
        for a, b in zip(P, P[1:]+(P[:1] if cl else [])):   # pilasters, mooring rings, ladders
            l = math.hypot(b[0]-a[0], b[1]-a[1])
            with m.edge(a, b):
                for i in range(int(l//12)): x = 6+i*12; m.box(x-.5, x+.5, -.75, -.1, -9, -.72, 'limestone_dark', .06, skip='kb'); (i % 3 == 0 and m.arcs(x+4, -1.7, .22, .28, 0, 360, 10, -.5, -.42, 'iron_black', back=False)); (i % 5 == 2 and [m.box(x+6+s-.03, x+6+s+.03, -.62, -.56, SEA-1, G+.3, 'iron_black') for s in (-.25, .25)]+[m.box(x+5.75, x+6.25, -.62, -.58, SEA-1+k*.35, SEA-.96+k*.35, 'iron_black') for k in range(15)])
    # hidden ledge under the avenue bridge with stairs from the quay
    zl = -3.5; m.box(-34, 34, -80.5, -78.1, -9, zl, 'limestone', skip='kb', col=False); m.box(-34, 34, -80.55, -80.3, zl, zl+.12, 'limestone_dark', .03)
    k = 20
    for i in range(k): x = -44+i*.5; z = G+(zl-G)*(i+1)/k; m.box(x, x+.5+.02, -80.4, -78.1, -9, z, 'limestone_dark', skip='kb')
    m.box(-44.4, -44, -80.5, -78, -9, G+.5, 'limestone', .04, skip='b'); [m.tube([(x, -80.35, z), (x, -80.35, z+1)], .03, 'brass', 5) for x, z in ((-43.5, 0), (-39, -1.7), (-34.5, zl))]; m.tube([(-43.5, -80.35, 1), (-39, -80.35, -.7), (-34.5, -80.35, zl+1)], .035, 'brass', 6)
    o = m.build('quay'); M = nx.Model('quay'); M.add(o, 'quay', collider='mesh'); M.export('city', ao_rays=16, ao_dist=2.5)
def bridge(name, w, pillars):
    """Stone arch bridge along y, 20 m span, centre of the deck at the origin (road level z=0)."""
    def f(m):
        n = 20 if m.lod == 0 else 8; Y = [-10+20*i/n for i in range(n+1)]; zz = lambda y: -.75-2.1*(abs(y)/10)**2.2; a = w/2
        m.sheet([[(-a, y, zz(y)) for y in Y], [(a, y, zz(y)) for y in Y]], 'limestone', flip=True)
        for s in (-1, 1):
            A = [(s*a, y, zz(y)) for y in Y]; m.sheet([A, [(s*a, y, G) for y in Y]], 'limestone', flip=s < 0); m.sheet([[(s*(a+.12), y, zz(y)) for y in Y], [(s*(a+.12), y, zz(y)+.55) for y in Y]], 'limestone_dark', flip=s < 0); m.sheet([[(s*a, y, zz(y)) for y in Y], [(s*(a+.12), y, zz(y)) for y in Y]], 'limestone_dark', flip=s < 0); m.sheet([[(s*(a+.12), y, zz(y)+.55) for y in Y], [(s*a, y, zz(y)+.55) for y in Y]], 'limestone_dark', flip=s < 0)
            x0, x1 = sorted((s*(a-.45), s*(a+.12))); m.box(x0, x1, -10.6, 10.6, G-.1, G+.22, 'limestone', .04, skip='b'); m.box(x0-.03, x1+.03, -10.6, 10.6, G+.88, G+1.06, 'limestone', .04); m.c and m.c.box(x0, x1, -10.6, 10.6, G-.1, G+1.06, 'c')
            for i in range(9): y = -10.3+20.6*i/8; m.box(x0-.02, x1+.02, y-.22, y+.22, G+.2, G+.9, 'limestone', skip='bt')
            if m.lod == 0: [m.lathe([(.08, G+.2), (.09, G+.28), (.055, G+.36), (.12, G+.55), (.06, G+.78), (.09, G+.9)], 6, 'limestone', (x0+x1)/2, -10.3+20.6*(i+.2+.2*j)/8) for i in range(8) for j in range(4)]
            for y in (-10.3, 10.3):
                m.cbox(s*(a-.16), y, -1, .9, .9, 2.5 if not pillars else 4.2, 'limestone', .08, col=True); h = 1.5 if not pillars else 3.2; m.cbox(s*(a-.16), y, h, 1.1, 1.1, .18, 'brass', .04); m.lathe([(.12, h+.18), (.08, h+.4), (.06, h+.9), (.16, h+1.0)], 8, 'patina', s*(a-.16), y); m.lathe([(.14, h+1.0), (.27, h+1.2), (.27, h+1.5), (.1, h+1.75), (0, h+1.95)], 10, 'lamp_warm', s*(a-.16), y)
            with m.edge((s*(a+.12), -s*3), (s*(a+.12), s*3)): m.lod < 2 and (m.arcs(3, -.32, .28, .4, 0, 360, 14, -.08, 0, 'brass'), m.box(1.2, 4.8, -.02, 0, -.45, -.2, 'patina', skip='k'))
        if m.c: Yc = Y[::4]; m.c.sheet([[(-a, y, zz(y)) for y in Yc], [(a, y, zz(y)) for y in Yc]], 'c', flip=True)
    nx.reset(); make(name, f, dist=2)
def export_all():
    import json; _, pits = C.furnish(); ch = chunks(pits); quay(); bridge('bridge_avenue', 34, True); bridge('bridge_side', 24, False); return ch
CH = [(f'street_{i}{j}', -246+(i+.5)*123, -249+(j+.5)*123) for i in range(4) for j in range(4)]
if __name__ == '__main__': export_all()
