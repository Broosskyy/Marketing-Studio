"""Cinder Syndicate machines, the brass moth Motte and the collectables. Millimetres (kit.py)."""
from kit import *
from kit import _place
import numpy as np, math
IB, SD, CU, BR, CR, EM, LD = 'iron_black', 'steel_dark', 'copper', 'brass', 'sign_coral', 'taillight', 'leather_dark'
GB, GL, GA = 'gun_body', 'gun_glow', 'gun_accent'
sph = lambda r, m, at, sq=1, seg=18, n=10, ax='z', mats=None: lathe([(r*math.sin(t), -r*sq*math.cos(t)) for t in np.linspace(0, math.pi, n)], m, at, ax, seg, mats, 70)

def multipatch(G, col, th):
    """Grid of points G[i][j] (mm) with a material per cell, as a thin closed sheet."""
    G = np.array(G); n, m = G.shape[:2]; names = []; f, mi = [], []
    for i in range(n-1):
        for j in range(m-1):
            c = col(i, j); names.append(c) if c not in names else 0; f.append((i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j)); mi.append(names.index(c))
    ob = nx.from_arrays('wing', G.reshape(-1, 3)*S, f); [ob.data.materials.append(nx.mat(q)) for q in names]; ob.data.polygons.foreach_set('material_index', mi)
    q = ob.modifiers.new('s', 'SOLIDIFY'); q.thickness = th*S; q.offset = 0; nx.apply(ob); return fin(ob, 60)

def moth_wing(root, lead, margin, nr, sub, bands, colour, arch, scallop, side):
    """Stained-glass wing: ribs fan out of the root, cross veins divide the cells. Returns parts."""
    L = np.array(curve([(*p, 0) for p in lead], 60))[:, :2]; M = np.array(curve([(*p, 0) for p in margin], nr*40+1))[:, :2]; R = np.array(root[:2], float); nu = nr*sub
    vs = np.linspace(0, 1, 11); lt = np.interp(vs, np.linspace(0, 1, 60), range(60)); G = []; bend0 = np.array([L[int(t)] for t in lt])-(R+(L[-1]-R)*vs[:, None])
    for i in range(nu+1):
        u = i/nu; m = M[int(round(u*(len(M)-1)))]; w = (i % sub)/sub; m = R+(m-R)*(1+scallop*math.sin(math.pi*w)); P = R+(m-R)*vs[:, None]+bend0*(1-u)**1.5
        z = root[2]+arch*np.sin(math.pi*vs*.9)*(1-.35*u)+vs*root[3]; G.append(np.concatenate([P, z[:, None]], 1))
    G = np.array(G); f = lambda A: A*np.array([side, 1, 1])
    o = [multipatch(f(G), lambda i, j: colour(i//sub, j/10), 1.0)]; d = np.array([0, 0, .6])
    for i in range(0, nu+1, sub): r = 2.6 if i == 0 else 1.5; P = f(G[i]+d); o.append(nx.sweep([p*S for p in P], [(a*S, b*S) for a, b in circle_(1, 4)], BR, scale=[r*(1.2-.75*t) for t in vs]))
    for v in bands: j = int(round(v*10)); P = f(G[:, j]+d); o.append(nx.pipe([p*S for p in P], (1.9 if j == 10 else 1.1)*S, BR, 5 if j == 10 else 4))
    return o, G

def circle_(r, n): return [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)) for i in range(n)]

def motte():
    """Brass moth, 0.5 m span, origin at the body centre. Stained-glass wings, ruff of ceramic feathers, big lamp eyes."""
    b = Build('motte', 'creatures'); b.node('body'); a = lambda *o: b.add('body', *o)
    a(loft([(-46, 16, 15, 0, 2, BR), (-42, 24, 23, 0, 2.1, BR), (-36, 27, 26, 1, 2.1, SD), (-33, 26, 25, 1, 2.1), (-10, 36, 34, 2, 2.2), (14, 38, 36, 3, 2.2), (34, 32, 31, 4, 2.1, SD), (37, 28, 27, 4, 2, SD), (46, 20, 20, 5, 2, SD)], BR, 26))
    # ruff: three rows of overlapping feathers
    for k, (y, r, n, l, m) in enumerate(((14, 35, 15, 34, GB), (24, 32, 13, 30, 'fabric_cream'), (33, 27, 11, 25, GB))):
        for i in range(n):
            t = 360/n*(i+.5*(k % 2)); L = []
            for u in np.linspace(0, 1, 5): w = 9.0*(math.sin(math.pi*(.16+.78*u))**.7)*(1-.35*u*u)+.15; y_ = y-l*u*.95+4; h = r+3+9*math.sin(u*2.0)-3*u; L.append(np.array([(-w, y_, h-2.0), (0, y_, h), (w, y_, h-2.0), (0, y_, h-3)]))
            q = loops(L, m if i % 4 else 'fabric_awning' if k == 1 else m, angle=70); q.data.transform(Matrix.Translation((0, 0, 3*S)) @ nx.euler((0, t, 0))); a(q)
    # chest engine window and folded legs
    t, g = porthole((0, 0), 9, 1, x=0); 
    for o in (t, g): o.data.transform(Matrix.Translation((0, 6*S, -33.5*S)) @ nx.euler((0, 90, 0)))
    a(t, line(g))
    for s in (1, -1):
        for y, rx in ((26, 14), (6, 0), (-14, -14)):
            a(hose([(s*18, y, -24, 0), (s*36, y+rx*.6, -38, 8), (s*30, y+rx, -58, 6), (s*38, y+rx*1.3, -70, 0)], 2.4, BR, 7, 3), sph(3.8, CU, (s*35, y+rx*.6, -37.5), seg=10, n=6), sph(3, SD, (s*38, y+rx*1.3, -70), seg=8, n=5))
        a(lathe([(0, 30), (9, 30), (11, 33), (11, 38), (7, 41), (0, 41)], CU, (0, 16, 21), 'x', 14) if s > 0 else nx.copy(lathe([(0, 30), (9, 30), (11, 33), (11, 38), (7, 41), (0, 41)], CU, (0, 16, 21), 'x', 14), scale=(-1, 1, 1)))
        q = lathe([(0, 26), (7, 26), (9, 29), (9, 34), (6, 36), (0, 36)], CU, (0, -14, 13), 'x', 12); a(q if s > 0 else nx.move(q, scale=(-1, 1, 1)))
    b.sock('cargo', (0, 0, -78))
    # head
    b.node('head', (0, 42, 6)); h = lambda *o: b.add('head', *o); hc = (0, 66, 10)
    h(sph(34, BR, hc, .94, 26, 14, 'y'))
    h(line(slab([(38, 38, 4), (52, 46.5, 10), (70, 48, 14), (88, 39, 10), (97, 25, 3), (93, 23, 2), (84, 34, 10), (68, 42, 14), (52, 40, 10), (40, 34, 2)], [(0, 3), (1, 5)], GA)))
    for s in (1, -1):
        R = nx.euler((0, 0, -s*38)) ; C0 = Matrix.Translation((s*17*S, 80*S, 13*S))
        e = [sph(18.5, 'black_gloss', (0, 0, 0), .8, 24, 12, 'y'), lathe([(17.8, -1), (21.5, 0), (22.4, 3), (21, 6), (18.4, 7), (17.2, 5.5)], BR, seg=26), line(lathe([(14.6, 9.0), (14.8, 10), (11.2, 12.6), (10.4, 12.4)], GL, seg=24)), sph(3.6, 'sign_white', (5.5, 13.6, 6.5), .5, 10, 6, 'y'), sph(1.8, 'sign_white', (-5, 14.2, -4.5), .5, 8, 5, 'y')]
        lid = loops([_l for _l in [np.array([(r*math.cos(t), y, r*math.sin(t)) for r, y in ((21.6, 1), (21.2, 7), (18.8, 11.6), (16.2, 13.4), (15.6, 12.6), (18.6, 8), (19.6, 2))]) for t in np.linspace(math.radians(28), math.radians(152), 14)]], GB, angle=50); e.append(lid)
        for o in e: o.data.transform(C0 @ R @ nx.euler((6, 0, 0)))
        h(*e); h(nx.move(line(lathe([(0, 0), (4.6, 0), (4, 1.6), (0, 2)], GA, seg=12)), (s*17.5*S, 94*S, -8*S), (0, 0, -s*22)))
    h(nx.pipe([tuple(v*S for v in (0, 98+9*math.sin(t)*(1-t/9), -9-9*(1-math.cos(t))*(1-t/9)-t)) for t in np.linspace(0, 5.6, 18)], 1.7*S, CU, 7)); h(lathe([(5.5, 96), (5.5, 100), (3, 101), (0, 101)], CU, (0, 0, -8), seg=12))
    for y, z in ((50, 38), ): h(screw((0, y, z+3.5), 3, CU, 1, ax='z'))
    # feathered antennae
    for s, sd in ((-1, 'l'), (1, 'r')):
        n = 'antenna_'+sd; b.node(n, (s*11, 74, 41), 'head'); P = curve([(s*11, 74, 40), (s*17, 84, 60), (s*36, 100, 76), (s*62, 112, 78)], 16); b.add(n, sph(4.6, CU, P[0], seg=12, n=8), nx.sweep([p*S for p in P], [(x*S, y*S) for x, y in circle_(1, 7)], BR, scale=[2.5-1.5*i/15 for i in range(16)]))
        for i in range(3, 15):
            t = P[i+1]-P[i-1] if i < 15 else P[i]-P[i-1]; t = t/np.linalg.norm(t); k = np.cross(t, (0, 0, 1)); k = k/np.linalg.norm(k); l = 15*math.sin(math.pi*(i-1.5)/14.5)+2
            for q in (1, -1): b.add(n, nx.sweep([P[i]*S, (P[i]+k*q*l*.6+t*l*.35)*S, (P[i]+k*q*l+t*l*.9)*S], [(-1.3*S, 0), (0, .5*S), (1.3*S, 0), (0, -.5*S)], CU if i % 2 else BR, scale=(1, 1, .3)))
        b.add(n, line(sph(4.4, GL, P[-1], seg=12, n=8)))
    # wings
    fc = lambda r, v: 'fabric_awning' if v >= .8 else (GB if r % 2 else 'ceramic_teal') if v >= .5 else ('ceramic_teal' if r % 2 else GB) if v >= .3 else BR
    hc_ = lambda r, v: 'ceramic_teal' if v >= .8 else 'fabric_awning' if v >= .5 else GB if v >= .3 else BR
    for s, sd in ((-1, 'l'), (1, 'r')):
        n = f'wing_{sd}1'; b.node(n, (s*34, 16, 24)); o, G = moth_wing((36, 16, 25, 30), [(36, 16), (100, 70), (170, 112), (228, 128)], [(228, 128), (252, 96), (240, 44), (206, 2), (150, -20), (92, -22)], 7, 3, (.3, .5, .8, 1), fc, 16, .035, s); b.add(n, *o)
        c = G[3*3+1][6]*np.array([s, 1, 1]); b.add(n, *spot(c+(0, 0, 1.0), 15))
        b.add(n, *[line(sph(2.6, GL, G[i*3][10]*np.array([s, 1, 1]), seg=8, n=6)) for i in range(1, 7)], sph(8, BR, (s*36, 16, 24), seg=14, n=8))
        n = f'wing_{sd}2'; b.node(n, (s*28, -14, 14)); o, G = moth_wing((30, -14, 15, 6), [(30, -14), (80, -8), (130, -2), (176, -8)], [(176, -8), (192, -46), (172, -92), (132, -128), (122, -176), (96, -146), (62, -110), (46, -76)], 7, 3, (.3, .5, .8, 1), hc_, 9, .04, s); b.add(n, *o)
        c = G[2*3+1][6]*np.array([s, 1, 1]); b.add(n, *spot(c+(0, 0, 1.0), 10), sph(7, BR, (s*30, -14, 14), seg=14, n=8), line(sph(4, GL, G[12][10]*np.array([s, 1, 1]), seg=10, n=6)))
    # abdomen: telescoping segments with light rings
    b.node('tail', (0, -42, 0)); t = lambda *o: b.add('tail', *o); z = lambda y: -.0016*(y+42)**2; q = []
    for i in range(6):
        y = -46-i*17; r = 27-3.3*i-(2 if i == 5 else 0); m = [BR, GB, CU, GB, BR, CU][i]; q += [(y, r-4, r-5, z(y), 2, GL), (y-2.5, r-4, r-5, z(y), 2, SD), (y-3, r-1.4, r-2, z(y), 2, m), (y-5, r, r-1, z(y), 2, m), (y-13, r-1, r-2, z(y-13), 2, m), (y-16.5, r-5, r-6, z(y-16), 2, SD)]
    t(loft(q, BR, 22)); nx.mask(b.p['tail'][-1], 0); y = -149; t(line(loft([(y, 5, 5, z(y), 2), (y-3, 9, 9, z(y), 2), (y-14, 9.5, 9.5, z(y-10), 2), (y-26, 5, 5, z(y-20), 2), (y-33, .5, .5, z(y-26), 2)], GL, 16)))
    for i in range(4): t(nx.move(frame([(0, 6, 0), (-10, 13, 6), (-24, 11, 6), (-34, 2, 0)], 2.2, 2, BR, c=.4), (0, (y+2)*S, z(y-8)*S), (0, i*90+45, 0)))
    b.sock('glow', (0, y-20, z(y-20)), 'tail'); return b.done(ao=.06), dict(c=(0, -.02, .01), d=1.12, yaw=22, pitch=14, yaw2=165, pitch2=46, ground=False)

def spot(c, r):
    o = [torus(r, 1.6, BR, c, 'z', 24, 6), lathe([(0, .4), (r-.6, .4), (r-1, 1.2), (r*.62, 1.6)], 'black_gloss', c, 'z', 24), line(lathe([(r*.62, 1.3), (r*.6, 2.4), (r*.36, 2.8), (r*.34, 1.4)], GL, c, 'z', 20)), lathe([(r*.3, 1.4), (r*.24, 3), (0, 3.4)], GA, c, 'z', 12)]
    return o

# ================================================================ Cinder Syndicate
def grill(x, y, z, w, h, n, hot=EM, m=SD):
    """Furnace mouth facing +Y: recessed ember plate behind curved bars."""
    e = [(x-w, z-h, 26), (x+w, z-h, 26), (x+w*.82, z+h, 40), (x-w*.82, z+h, 40)]
    o = [slab(e, [(0, 8), (6, 14), (18, 14), (24, 6)], CU, 'y', at=y), line(slab([(q[0], q[1], q[2]) for q in e], [(20, 7), (21, 8)], hot, 'y', at=y))]
    for i in range(n): k = x-w+22+i*(2*w-44)/(n-1); s = 1-abs(k-x)/w*.25; o.append(slab([(k-6, z-h*s), (k+6, z-h*s), (k+5, z+h*s), (k-5, z+h*s)], rim(13, 3), m, 'y', at=y+6))
    return o

def cinder_warden():
    """Walking furnace, 2.45 m. Barrel chest with ember grill, lantern head, cannon right, riveted shield left."""
    b = Build('cinder_warden', 'creatures'); b.node('pelvis', (0, 0, 1130)); a = lambda *o: b.add('pelvis', *o)
    a(loft([(1010, 90, 90, 0, 3, SD), (1016, 130, 120, 0, 3.4), (1110, 190, 140, 0, 3.4), (1150, 180, 132, 0, 3, SD), (1156, 150, 110, 0, 2.6, SD), (1230, 140, 105, 0, 2.6, SD)], IB, 24, 'z')); a(lathe([(0, -250), (84, -250), (96, -238), (96, 238), (84, 250), (0, 250)], SD, (0, 0, 1110), 'x', 20))
    for s in (1, -1): a(slab([(-150, 1130, 14), (150, 1130, 14), (120, 900, 40), (0, 850, 20), (-120, 900, 40)], [(0, 6), (4, 12), (22, 12), (24, 9), (30, 9), (32, 12)], IB, at=s*212)); a(screw((224, 0, 1040), 26, CU, s, 12)); a(shift(slab([(-70, 1140, 10), (70, 1140, 10), (50, 930, 16), (0, 890, 10), (-50, 930, 16)], [(0, 6), (4, 12), (18, 12), (20, 9), (26, 9), (28, 12)], IB if s > 0 else CU, 'y', at=0), s*140, rot=(s*4, 0, 0)))
    a(slab([(-120, 1090, 10), (120, 1090, 10), (96, 700, 6), (30, 660, 10), (-30, 690, 10), (-100, 670, 6)], [(0, 3), (2, 5)], LD, 'y', at=165), slab([(-128, 1084, 6), (128, 1084, 6), (126, 1112, 6), (-126, 1112, 6)], rim(8, 3), CU, 'y', at=166), *[screw((x, 174, 1098), 7, IB, 1, 4, 'y') for x in (-90, 0, 90)])
    b.node('torso', (0, 0, 1230), 'pelvis'); t = lambda *o: b.add('torso', *o)
    t(loft([(1220, 130, 110, 0, 2.6, CU), (1240, 176, 150, 0, 2.7, CU), (1262, 176, 150, 0, 2.7, SD), (1266, 160, 140, 0, 2.7, SD), (1280, 250, 200, 0, 3), (1420, 336, 254, 6, 3), (1600, 372, 266, 4, 3.2), (1604, 380, 272, 4, 3.2, CU), (1640, 380, 272, 4, 3.2, CU), (1644, 370, 262, 4, 3.2), (1800, 320, 226, -10, 3), (1856, 180, 160, -16, 2.8, SD), (1860, 150, 130, -10, 2.6, CU), (1890, 140, 120, -10, 2.4, CU), (1896, 100, 90, -10, 2.4, SD)], IB, 32, 'z'))
    t(*grill(0, 264, 1450, 150, 110, 7)); [t(screw((x, 268+4, 1622), 9, IB, 1, 5, 'y')) for x in (-140, -70, 0, 70, 140)]; [t(screw((x, 264-abs(x)*.16, 1300), 9, CU, 1, 5, 'y')) for x in (-150, 0, 150)]
    t(*[slab([(-120, 1690+i*34, 4), (120, 1690+i*34, 4), (112, 1704+i*34, 4), (-112, 1704+i*34, 4)], rim(12, 3), SD, 'y', at=246-i*16) for i in range(3)], line(slab([(-60, 1664, 4), (60, 1664, 4), (60, 1676, 4), (-60, 1676, 4)], [(0, 6)], CR, 'y', at=262)))
    # boiler back with twin stacks, valve wheel and hoses
    t(lathe([(0, -270), (120, -270), (150, -240), (160, -180), (160, 180), (150, 240), (120, 270), (0, 270)], IB, (0, -250, 1560), 'z', 24), *[torus(161, 9, CU, (0, -250, z), 'z', 24, 6) for z in (1390, 1560, 1730)])
    for s in (1, -1):
        t(lathe([(0, 1600), (60, 1600), (60, 1960), (78, 1966), (78, 1994), (62, 2000), (64, 2130), (88, 2190), (94, 2230), (84, 2236), (58, 2190), (52, 2100)], SD, (s*205, -270, 0), 'z', 16, [None, None, CU, CU, CU, None, None, CU, CU, EM, EM]), hose([(s*150, -330, 1420, 0), (s*250, -330, 1330, 60), (s*220, -120, 1262, 60), (s*150, -40, 1250, 0)], 20, LD, 10), hose([(s*60, -390, 1500, 0), (s*60, -470, 1500, 40), (s*140, -440, 1700, 60), (s*180, -300, 1700, 0)], 14, CU, 8))
    t(torus(64, 8, CU, (0, -428, 1560), 'y', 24, 8), rod(9, -430, -396, SD, (0, 0, 1560)), *[nx.move(nx.box((118*S, 7*S, 9*S), (0, 0, 0), CU), (0, -.428, 1.56), (0, r, 0)) for r in (0, 60, 120)])
    b.node('head', (0, 10, 1900), 'torso'); h = lambda *o: b.add('head', *o)
    h(rod(70, 1880, 1950, SD, (0, 10, 0), 'z', 18, 6), loft([(1936, 96, 100, 24, 3, CU), (1946, 122, 128, 24, 3, CU), (1962, 122, 128, 24, 3, SD), (1966, 112, 118, 24, 3), (2060, 120, 126, 24, 3.2), (2150, 112, 116, 18, 3), (2196, 78, 82, 10, 2.6, SD), (2200, 50, 54, 8, 2.4, SD), (2216, 46, 50, 8, 2.4, SD)], IB, 26, 'z'))
    v = slab([(-94, 2046, 14), (94, 2046, 14), (100, 2096, 12), (60, 2106, 12), (-60, 2106, 12), (-100, 2096, 12)], [(0, 10), (4, 16), (10, 16), (12, 8)], CU, 'y', at=146); h(v, line(slab([(-84, 2058, 8), (84, 2058, 8), (88, 2090, 8), (-88, 2090, 8)], [(0, 14)], CR, 'y', at=146)), *[slab([(x-4, 2050), (x+4, 2050), (x+4, 2100), (x-4, 2100)], rim(20, 2), SD, 'y', at=146) for x in (-44, 0, 44)])
    h(slab([(100, 1960, 6), (168, 1970, 10), (176, 2030, 14), (150, 2044, 6), (100, 2036, 6)], rim(54, 10, 16, CU), IB), *[rod(7, 150, 178, CU, (x, 0, 1996+z), seg=8) for x in (-26, 0, 26) for z in (0, 20)]); h(slab([(-90, 2150, 10), (70, 2196, 8), (60, 2230, 10), (-60, 2262, 16), (-130, 2230, 8)], [(0, 6), (3, 13), (10, 13)], CU))
    for s in (1, -1): h(lathe([(0, 108), (44, 108), (50, 114), (50, 128), (40, 136), (16, 136), (14, 130), (0, 130)], CU, (0, 10, 2060), 'x', 18) if s > 0 else nx.copy(lathe([(0, 108), (44, 108), (50, 114), (50, 128), (40, 136), (16, 136), (14, 130), (0, 130)], CU, (0, 10, 2060), 'x', 18), scale=(-1, 1, 1)))
    for s, sd in ((-1, 'l'), (1, 'r')):
        X = s*450; n = 'upperarm_'+sd; b.node(n, (s*330, 0, 1720), 'torso'); u = lambda *o: b.add(n, *o)
        u(rod(80, 270, 420, SD, (0, 0, 1720), 'x', 18, 8) if s > 0 else nx.move(rod(80, 270, 420, SD, (0, 0, 1720), 'x', 18, 8), scale=(-1, 1, 1)))
        p = loft([(1560, 140, 160, 0, 3, CU), (1572, 168, 194, 0, 3, CU), (1600, 168, 194, 0, 3, SD), (1604, 160, 186, 0, 3, SD), (1620, 160, 186, 0, 3), (1740, 172, 200, 0, 3), (1850, 140, 168, 0, 2.8, CU), (1862, 132, 160, 0, 2.8, CU), (1904, 74, 104, 0, 2.6)], IB, 24, 'z'); u(nx.move(p, (s*478*S, 0, 0))); [u(screw((s*478+dx, 194-abs(dx)*.10, 1586), 9, IB, 1, 5, 'y')) for dx in (-90, 0, 90)]
        u(line(slab([(-80, 1700, 6), (80, 1700, 6), (72, 1722, 6), (-72, 1722, 6)], [(0, 8)], CR, at=s*646)))
        q = loft([(1420, 70, 74, 0, 2.6, CU), (1428, 88, 92, 0, 2.8, CU), (1446, 88, 92, 0, 2.8), (1560, 100, 106, 0, 2.8)], IB, 18, 'z'); u(nx.move(q, ((X+s*20)*S, 0, 0)), rod(58, 1380, 1620, SD, (X+s*20, 0, 0), 'z', 16, 6), *[rod(17, 1370, 1610, CU, (X+s*20+dx, dy, 0), 'z', 10, 3) for dx, dy in ((0, 74), (s*62, -44), (-s*62, -44))], lathe([(0, -92), (70, -92), (82, -80), (82, 80), (70, 92), (0, 92)], IB, (X+s*20, 0, 1350), 'x', 18), *[screw((X+s*20+q*92, 0, 1350), 34, CU, 1 if X+s*20+q*92 > 0 else -1, 10, 'x', 6) for q in (1, -1)])
        m = 'forearm_'+sd; b.node(m, (X+s*20, 0, 1350), n); f = lambda *o: b.add(m, *o); XX = X+s*20
        if s > 0:   # cannon arm pointing forward
            c = (XX, 0, 1270); f(slab([(-120, 1240, 30), (60, 1200, 20), (100, 1290, 10), (60, 1390, 20), (-60, 1420, 30), (-130, 1360, 30)], rim(62, 8), SD, at=XX), lathe([(0, -190), (76, -190), (92, -172), (92, -40), (100, -34), (100, 0), (92, 6), (92, 250), (104, 258), (104, 300), (88, 310), (78, 420), (96, 432), (100, 500), (90, 512), (60, 512), (54, 440), (0, 430)], IB, c, 'y', 24, [CU, CU, None, CU, CU, CU, None, CU, CU, CU, SD, CU, CU, CU, SD, EM, EM]))
            f(*[slab([(-10+i*44, 1330), (12+i*44, 1330), (4+i*44, 1384, 4), (-14+i*44, 1384, 4)], rim(52, 4), CU, at=XX) for i in range(5)], line(tube(90, 96, 60, 84, CR, c, seg=24)), line(tube(90, 96, 120, 144, CR, c, seg=24)), line(tube(90, 96, 180, 204, CR, c, seg=24)), hose([(XX+40, -180, 1250, 0), (XX+60, -260, 1300, 40), (XX+40, -200, 1440, 60), (XX+20, -90, 1470, 0)], 17, LD, 9)); b.sock('muzzle', (XX, 520, 1270), m)
        else:
            f(rod(50, 1130, 1350, SD, (XX, 20, 0), 'z', 14, 5), loft([(1020, 70, 76, 30, 3, CU), (1030, 92, 98, 30, 3, CU), (1052, 92, 98, 30, 3), (1200, 100, 106, 24, 3), (1290, 84, 90, 16, 3, CU), (1306, 60, 64, 12, 3, CU)], IB, 20, 'z')); q = b.p[m].pop(); f(nx.move(q, (XX*S, 0, 0)))
            f(slab([(-46, 910, 14), (96, 900, 20), (110, 1010, 16), (-50, 1020, 16)], rim(62, 12), SD, at=XX), *[frame([(70, 930, 0), (124, 905, 24), (120, 846, 20), (64, 838, 0)], 26, 26, CU if i == 1 else IB, c=5, x=XX-42+i*42) for i in range(3)], frame([(-30, 930, 0), (-10, 870, 20), (40, 840, 0)], 28, 26, IB, c=5, x=XX+66))
            b.node('shield', (XX-90, 40, 1180), m); g = lambda *o: b.add('shield', *o); Xs = -(XX-150)
            K = [(-250, 880, 40), (0, 760, 60), (330, 860, 60), (400, 1180, 80), (330, 1500, 60), (0, 1610, 60), (-250, 1500, 40), (-290, 1190, 80)]
            pl = [slab(K, [(0, 8), (6, 18), (34, 18), (38, 12), (52, 12), (56, 18)], IB), slab(K, [(-14, 4), (-10, 10), (10, 10), (14, 6)], CU), slab([(-110, 1010, 40), (60, 930, 40), (230, 1010, 40), (260, 1190, 60), (230, 1370, 40), (60, 1440, 40), (-110, 1370, 40), (-140, 1190, 60)], [(0, 20), (8, 34), (26, 34), (30, 26), (44, 26), (50, 38)], IB), line(slab([(-60, 1180, 5), (180, 1180, 5), (180, 1200, 5), (-60, 1200, 5)], [(0, 44)], CR)), line(slab([(50, 1070, 5), (70, 1070, 5), (70, 1310, 5), (50, 1310, 5)], [(0, 44)], CR))]
            an = [(-200, 960), (0, 850), (260, 930), (330, 1190), (260, 1440), (0, 1530), (-200, 1430), (-240, 1190)]; pl += [screw((18, y, z), 15, CU, 0, 9) for y, z in an]; pl += [lathe([(0, 38), (46, 38), (52, 44), (52, 56), (34, 66), (0, 66)], CU, (0, 60, 1190), 'x', 18)]
            for o in pl: nx.move(o, (-(abs(XX)+140)*S, 0, 0), scale=(-1, 1, 1)); g(o)
            g(rod(26, abs(XX)+60, abs(XX)+130, SD, (0, 20, 1180), 'x', 12)); nx.move(b.p['shield'][-1], scale=(-1, 1, 1))
        # legs
        X = s*190; n = 'thigh_'+sd; b.node(n, (X, 0, 1080), 'pelvis'); u = lambda *o: b.add(n, *o); off = lambda *o: [nx.move(q, (X*S, 0, 0)) for q in o]
        u(rod(56, 700, 1080, SD, (X, 0, 0), 'z', 16, 6), *off(loft([(740, 90, 98, 10, 3, CU), (750, 114, 124, 12, 3, CU), (774, 114, 124, 12, 3), (900, 134, 150, 12, 3), (1010, 104, 116, 4, 3, SD), (1016, 70, 80, 0, 3, SD)], IB, 20, 'z')), *[rod(16, 660, 800, CU, (X+dx, -70, 0), 'z', 10, 3) for dx in (-34, 34)])
        m = 'shin_'+sd; b.node(m, (X, 0, 650), n); f = lambda *o: b.add(m, *o); f(lathe([(0, -98), (72, -98), (84, -86), (84, 86), (72, 98), (0, 98)], SD, (X, 0, 650), 'x', 18), *[screw((X+q*98, 0, 650), 36, CU, 1 if X+q*98 > 0 else -1, 10, 'x', 6) for q in (1, -1)], rod(50, 130, 620, SD, (X, -10, 0), 'z', 14, 5))
        f(*off(loft([(170, 100, 106, 0, 3, CU), (180, 130, 134, 0, 3, CU), (206, 130, 134, 0, 3), (380, 148, 156, -4, 3), (520, 112, 122, -4, 3, SD), (530, 70, 80, 0, 3, SD)], IB, 22, 'z'))); f(slab([(60, 560, 20), (104, 590, 20), (118, 680, 20), (84, 760, 24), (60, 740, 10), (72, 650, 30)], rim(58, 14, 20, CU), IB, at=X), *grill(X, 138, 330, 54, 84, 3)); f(rod(15, 230, 560, CU, (X, -140, 0), 'z', 10, 3))
        k = 'foot_'+sd; b.node(k, (X, -10, 130), m); g = lambda *o: b.add(k, *o); g(lathe([(0, -84), (56, -84), (64, -76), (64, 76), (56, 84), (0, 84)], SD, (X, -10, 122), 'x', 16), slab([(-170, 0, 8), (230, 0, 8), (250, 40, 14), (200, 90, 30), (60, 140, 30), (-110, 130, 30), (-190, 60, 24)], rim(112, 20, 26, CU, 5, 4), IB, at=X), slab([(-176, 0), (236, 0), (236, 16, 4), (-176, 16, 4)], rim(120, 5), 'rubber', at=X), *[slab([(214, 0, 4), (280, 0, 8), (262, 46, 14), (206, 62, 8)], rim(28, 7), CU, at=X+dx) for dx in (-72, 0, 72)])
    return b.done(ao=.6, scale=1.06), dict(c=(0, 0, 1.2), d=6.4, yaw=30, pitch=7, yaw2=208, pitch2=10)

def cinder_hornet():
    """Soot-black hornet drone, 1.3 m, origin at the body centre. rotor_1..4 spin about Z (front l, front r, rear l, rear r)."""
    b = Build('cinder_hornet', 'creatures'); b.node('body'); a = lambda *o: b.add('body', *o); s_ = []
    a(loft([(-120, 50, 46, 0, 2.4, SD), (-110, 92, 80, 4, 2.6), (0, 128, 104, 8, 2.8), (110, 118, 92, 4, 2.8), (150, 88, 70, 0, 2.6, CU), (166, 92, 74, 0, 2.6, CU), (170, 60, 50, 0, 2.4, SD), (200, 54, 46, 0, 2.4, SD)], IB, 26))
    for i in range(6): y = -118-i*46; r = 74-i*10+(6 if i < 2 else 0); dz = -.0011*(y+118)**2; s_ += [(y, r-16, r-16, dz, 2.2, SD), (y-6, r-16, r-16, dz, 2.2, SD), (y-7, r, r, dz, 2.3, CU if i % 2 else IB), (y-34, r-3, r-3, dz-6, 2.3, CU if i % 2 else IB), (y-40, r-14, r-14, dz-8, 2.2, SD)]
    a(loft(s_, IB, 22)); a(line(horn([(0, -388, -100), (0, -440, -140), (0, -500, -210)], 20, EM, 1, 10)), torus(21, 6, CU, (0, -390, -101), 'y', 16, 6))
    a(slab([(-110, 90, 10), (90, 96, 20), (120, 84, 6), (60, 140, 20), (-70, 176, 14), (-140, 150, 8)], [(0, 5), (4, 14), (12, 14)], CU), *[line(slab([(-80+i*44, 104, 3), (-62+i*44, 104, 3), (-70+i*44, 140-i*6, 3), (-88+i*44, 142-i*6, 3)], [(0, 17)], CR)) for i in range(3)])
    for y, z in ((-60, 60), (60, 60), (0, -40)): a(screw((116-abs(y)*.12+(4 if y == 0 else 0), y, z), 10, CU, 0, 8))
    a(loft([(186, 54, 48, 0, 2.6, SD), (196, 86, 74, 0, 2.8), (270, 96, 80, 0, 2.8), (316, 78, 62, -6, 2.6, CU), (324, 70, 54, -6, 2.6, SD)], IB, 24))
    for s in (1, -1):   # clustered lamps
        for x, z, r, y_, t in ((37, 12, 27, 330, 14), (92, 14, 17, 268, 74), (17, -32, 9, 330, 4), (90, -28, 10, 278, 70)):
            q = [lathe([(r+6, -20), (r+6, 4), (r, 9), (r-3, 4)], CU, seg=18), line(lathe([(r-2, 2), (r*.6, 8), (0, 10)], CR, seg=16))]
            for o in q: o.data.transform(Matrix.Translation((s*x*S, (y_-4)*S, z*S)) @ nx.euler((0, 0, -s*t))); a(o)
        a(horn([(s*30, 316, -46), (s*62, 372, -66), (s*24, 404, -84)], 15, SD, .7, 8)); a(hose([(s*70, 170, -30, 0), (s*120, 120, -84, 40), (s*70, -40, -96, 30), (s*40, -110, -60, 0)], 11, LD, 8))
    for i, (sx, y0, y1, z1, x1) in enumerate(((-1, 60, 210, 70, 400), (1, 60, 210, 70, 400), (-1, -60, -230, 100, 360), (1, -60, -230, 100, 360))):
        a(nx.sweep([p*S for p in openpath([(sx*80, y0, 40, 0), (sx*(x1-230), (y0+y1)/2, z1+36, 60), (sx*(x1-118), y1*.96, z1, 0)], 5)], [(p*S, q*S) for p, q in ((-24, -12), (-18, -16), (18, -16), (24, -12), (24, 12), (18, 16), (-18, 16), (-24, 12))], IB, scale=np.linspace(1.2, .8, 8)), hose([(sx*90, y0+18, 20, 0), (sx*(x1-230), (y0+y1)/2+22, z1+4, 50), (sx*(x1-120), y1*.96+10, z1-20, 0)], 7, CU, 7))
        c = (sx*x1, y1, z1); a(lathe([(118, -34), (128, -38), (138, -30), (142, 0), (138, 26), (128, 36), (120, 32), (116, 0), (118, -34)], IB, c, 'z', 32, [CU, CU, None, None, CU, CU, SD, SD])); a(*[nx.move(nx.box((118*S, 9*S, 14*S), (64*S, 0, -16*S), SD), [q*S for q in c], (0, 0, r+20)) for r in (0, 120, 240)], line(slab([(sx*x1-22, y1+(138 if y1 > 0 else -142)-4), (sx*x1+22, y1+(138 if y1 > 0 else -142)-4), (sx*x1+22, y1+(138 if y1 > 0 else -142)+6, 2), (sx*x1-22, y1+(138 if y1 > 0 else -142)+6, 2)], [(0, 9)], CR, 'z', at=z1)))
        n = f'rotor_{i+1}'; b.node(n, c); r = lambda *o: b.add(n, *o); r(lathe([(0, -10), (22, -10), (24, 14), (14, 28), (0, 30)], CU, c, 'z', 14))
        for k in range(5):
            L = []
            for u in np.linspace(0, 1, 5): t = math.radians(38-24*u); w = 20+10*math.sin(math.pi*u); x = 18+u*92; dy = w*math.cos(t); dz = w*math.sin(t)*.7; L.append(np.array([(x, -dy, -dz+4), (x, 0, 2), (x, dy, dz+4), (x, 0, 6)]))
            q = loops(L, SD, angle=60); r(nx.move(q, [v*S for v in c], (0, 0, k*72), (sx, 1, 1)))
    b.node('gun', (0, 70, -96)); g = lambda *o: b.add('gun', *o); c = (0, 0, -140); g(rod(26, -110, -70, SD, (0, 70, 0), 'z', 14), slab([(-60, -170, 14), (120, -172, 10), (140, -140, 8), (120, -106, 10), (-40, -106, 20)], rim(34, 6, 9, CU), IB), tube(12, 20, 130, 330, SD, c, seg=16, c=3, inner=EM), tube(12, 27, 296, 336, CU, c, seg=16, c=4, inner=EM), *[torus(23, 5, CU, (0, 160+i*26, -140), 'y', 16, 6) for i in range(4)], lathe([(0, -34), (40, -34), (44, -28), (44, 28), (40, 34), (0, 34)], CU, (0, 20, -186), 'x', 18), line(lathe([(28, 34.5), (0, 36)], CR, (0, 20, -186), 'x', 14)), line(nx.copy(lathe([(28, 34.5), (0, 36)], CR, (0, 20, -186), 'x', 14), scale=(-1, 1, 1))))
    b.sock('muzzle', (0, 340, -140), 'gun'); return b.done(ao=.4), dict(c=(0, 0, 0), d=3.3, yaw=34, pitch=20, yaw2=150, pitch2=24, ground=False)

# ================================================================ collectables (origin at the centre, chest on the ground)
def star(R, r, n, rot=90, f=2): return [((R if i % 2 == 0 else r)*math.cos(math.radians(rot+i*180/n)), (R if i % 2 == 0 else r)*math.sin(math.radians(rot+i*180/n)), f) for i in range(2*n)]
def loot_credit():
    b = Build('loot_credit', 'creatures'); b.node('body'); a = lambda *o: b.add('body', *o)
    a(lathe([(104, -9), (104, -15), (112, -20), (136, -20), (146, -13), (146, 13), (136, 20), (112, 20), (104, 15), (104, 9)], BR, seg=48), slab([(108*math.cos(t), 108*math.sin(t)) for t in np.linspace(0, 2*math.pi, 33)[:-1]], [(0, 9)], GB, 'y'))
    for i in range(36): a(nx.move(nx.box((7*S, 30*S, 5*S), (0, 0, 146*S), BR, 1*S, 1), rot=(0, i*10, 0)))
    for i in range(16): a(nx.move(slab([(-2.4, 62, 1), (2.4, 62, 1), (5, 98, 2), (-5, 98, 2)], [(0, 11), (1, 12.5)], GA if i % 2 else BR, 'y'), rot=(0, i*22.5, 0)))
    b.node('glow'); b.add('glow', line(slab(star(58, 26, 6, 90, 3), [(0, 12), (3, 16), (9, 19)], GL, 'y'))); a(torus(62, 4, BR, (0, 13, 0), 'y', 32, 6), torus(62, 4, BR, (0, -13, 0), 'y', 32, 6)); return b.done(ao=.08), dict(c=(0, 0, 0), d=1.0, yaw=28, pitch=12, ground=False)
def loot_alloy():
    b = Build('loot_alloy', 'creatures'); b.node('body'); a = lambda *o: b.add('body', *o)
    def bar(x, z, m, dy=0): q = loops([_place(ring([(-44+e, -26), (44-e, -26), (34-e, 26), (-34+e, 26)], 0), y, 'y') for y, e in ((-130+dy, 10), (-122+dy, 1), (122+dy, 1), (130+dy, 10))], m); r = slab([(-20, -78, 4), (20, -78, 4), (20, 78, 4), (-20, 78, 4)], [(0, 25.4), (1, 26.6), (4, 26.6), (6, 24)], m, 'z'); return [nx.move(q, (x*S, 0, z*S)), nx.move(r, (x*S, dy*S, z*S))]
    a(*bar(-48, -52, 'steel'), *bar(48, -52, 'steel', 8), *bar(0, 4, CU, -6)); [a(slab([(-104, -82, 10), (104, -82, 10), (92, -20, 14), (50, 34, 14), (-50, 34, 14), (-92, -20, 14)], [(0, 9), (2, 11)], BR, 'y', at=y)) for y in (-58, 58)]
    b.node('glow'); b.add('glow', *[line(slab([(-34, 35, 2), (34, 35, 2), (34, 40, 2), (-34, 40, 2)], [(0, 6)], GL, 'y', at=y)) for y in (-58, 58)], line(tube(12, 20, -30, 30, GL, (0, 0, 52), 'y', 14, inner=GL))); a(rod(12, -44, 44, GB, (0, 0, 52)), slab([(-20, 28), (20, 28), (14, 46, 4), (-14, 46, 4)], rim(48, 3), BR, 'y')); return b.done(ao=.1), dict(c=(0, 0, 0), d=1.05, yaw=40, pitch=24, ground=False)
def loot_prism():
    b = Build('loot_prism', 'creatures'); b.node('body'); a = lambda *o: b.add('body', *o); b.node('glow'); hx_ = lambda r, z, rot=0: np.array([(r*math.cos(math.radians(60*i+rot)), r*math.sin(math.radians(60*i+rot)), z) for i in range(6)])
    b.add('glow', line(loops([hx_(1, -130), hx_(52, -52, 6), hx_(58, 34, 12), hx_(30, 92, 16), hx_(26, 94, 16)], 'ceramic_teal', angle=5)), line(loops([hx_(1, -96), hx_(20, -30), hx_(20, 40), hx_(1, 100)], GL, angle=5)))
    for r, h, x, t in ((24, 74, 62, 24), (18, 56, -58, -28)): q = line(loops([hx_(1, -h), hx_(r, -h*.4, 8), hx_(r, h*.45, 14), hx_(r*.4, h*.9, 20)], 'ceramic_teal', angle=5)); b.add('glow', nx.move(q, (x*S, 0, -10*S), (0, t, 0)))
    for i in range(6): t = math.radians(60*i+9); b.add('glow', line(hose([(56*math.cos(t), 56*math.sin(t), -50, 0), (61*math.cos(t+.05), 61*math.sin(t+.05), 34, 0)], 2.2, GL, 6)))
    a(torus(98, 7, BR, (0, 0, -14), 'z', 40, 8), torus(98, 3, GA, (0, 0, -4), 'z', 40, 6)); [a(slab([(52, -20, 2), (100, -20, 3), (100, -8, 3), (56, -6, 2)], rim(4, 1), BR, 'y'), ) or nx.move(b.p['body'][-1], rot=(0, 0, i*120+30)) for i in range(3)]; [a(nx.move(lathe([(0, 0), (9, 0), (9, 8), (0, 14)], BR, (0, 100, -14)), rot=(0, 0, i*120+120))) for i in range(3)]
    return b.done(ao=.1), dict(c=(0, 0, 0), d=1.05, yaw=25, pitch=16, ground=False)
def loot_heart():
    b = Build('loot_heart', 'creatures'); b.node('body'); a = lambda *o: b.add('body', *o); T = np.linspace(0, 2*math.pi, 41)[:-1]; H = [(9.6*16*math.sin(t)**3*.86, 9.6*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*.86+14) for t in T]; H = np.array(H)
    f = lambda k, y: np.stack([H[:, 0]*k, np.full(40, y), (H[:, 1]-10)*k+10], 1)
    a(loops([f(.40, -46), f(.72, -36), f(.90, -14), f(.90, 14), f(.72, 36), f(.40, 46)], GA, [None]*5, angle=30), loops([f(.88, -15), f(1.0, -17), f(1.06, -9), f(1.06, 9), f(1.0, 17), f(.88, 15)], BR, caps=(False, False)))
    b.node('glow'); b.add('glow', *[line(loops([f(.34, s*46), f(.34, s*50), f(.26, s*53)], GL, caps=(False, True))) for s in (1, -1)])
    return b.done(ao=.08), dict(c=(0, 0, 0), d=1.05, yaw=28, pitch=10, ground=False)
def chest():
    """Deco strongbox, 0.95 m wide, lid hinge at the back edge."""
    b = Build('chest', 'creatures'); b.node('base'); a = lambda *o: b.add('base', *o); rr = lambda w, d, r: [(-w, -d, r), (w, -d, r), (w, d, r), (-w, d, r)]
    P = lambda k, z, r=50: _place(ring(rr(440+k, 280+k, r), 0, 4), z, 'z')
    a(loops([P(-10, 30), P(4, 44), P(4, 90), P(-4, 96), P(-4, 104), P(4, 110), P(18, 300), P(18, 350), P(4, 362), P(-26, 362), P(-30, 352), P(-34, 130), P(-60, 118)], GB, [BR, BR, BR, SD, BR, None, None, BR, BR, BR, SD, SD], angle=50))
    for x in (-1, 1):
        for y in (-1, 1): a(loft([(0, 40, 40, y*262, 3, BR), (6, 52, 52, y*262, 3, BR), (40, 58, 58, y*262, 3, BR), (54, 44, 44, y*262, 3, BR)], BR, 16, 'z')); nx.move(b.p['base'][-1], (x*.42, 0, 0)); a(frame([(y*296, 60, 0), (y*306, 200, 0), (y*304, 352, 0)], 60, 14, BR, c=4, x=x*330), *[screw((x*330, y*312, z), 9, GB, y, 5, 'y') for z in (120, 300)])
    a(line(plate([(-250, 180, 14), (250, 180, 14), (230, 240, 14), (-230, 240, 14)], 284, 303, GA, 3, ax='y')), *[plate([(-190+i*36, 256, 3), (-180+i*36, 256, 3), (-180+i*36, 330, 3), (-190+i*36, 330, 3)], 284, 306, BR, 2, ax='y') for i in range(11) if i not in (4, 5, 6)])
    b.node('lid', (0, -290, 362)); l = lambda *o: b.add('lid', *o); D = lambda k, z, q=0: _place(ring(rr(440+k, 280+k-q, 50), 0, 4), z, 'z')
    l(loops([D(-30, 366), D(4, 366), D(18, 378), D(18, 420), D(4, 428), D(4, 436), D(14, 442), D(0, 500), D(-60, 560), D(-150, 592), D(-158, 588), D(-164, 588), D(-172, 594)], GB, [BR, BR, BR, SD, SD, None, None, None, None, BR, BR, None], angle=40)); l(*[frame([(y*300, 380, 0), (y*300, 470, 30), (y*225, 565, 40), (y*110, 600, 10), (0, 602, 0)], 60, 14, BR, c=4, x=x*330) for x in (1, -1) for y in (1, -1)])
    l(slab([(-70, 300, 14), (70, 300, 14), (90, 370, 14), (60, 450, 20), (-60, 450, 20), (-90, 370, 14)], [(0, 14), (4, 22), (12, 22), (14, 18), (20, 18), (22, 24)], BR, 'y', at=296), line(nx.move(lathe([(34, 0), (30, 6), (14, 9), (0, 10)], GL, seg=24), (0, 318*S, 374*S))), torus(37, 5, GB, (0, 320, 374), 'y', 24, 6)); l(slab([(-120, -60, 20), (120, -60, 20), (120, 60, 20), (-120, 60, 20)], [(0, 5), (4, 9), (10, 9), (12, 6)], BR, 'z', at=596), line(slab(star(46, 20, 6, 90, 2), [(0, 10), (3, 13)], GL, 'z', at=598)))
    b.node('glow', (0, 0, 200), 'base'); b.add('glow', line(slab(rr(370, 210, 40), [(0, 4)], GL, 'z', at=130)), line(slab(star(110, 50, 6, 90, 4), [(0, 10), (4, 16)], 'gun_hot', 'z', at=250))); b.sock('loot', (0, 0, 300), 'base'); return b.done(ao=.25), dict(c=(0, 0, .32), d=3.4, yaw=32, pitch=26, yaw2=200, pitch2=16, pose={'lid': (62, 0, 0)})

def loot_voxel():
    from voxkit import Vox, BK, VI, MA, CY, LI, YE, OR, WH, CO, studs
    b = Build('loot_voxel', 'creatures', 1); b.node('body'); v = Vox(.05, (-.3, -.3, -.3), (.3, .3, .3)); B = v.box; B((-2, -2, -2), (2, 2, 2), BK); [B(np.where(np.arange(3) == k, -3, -1), np.where(np.arange(3) == k, 3, 1), [MA, CY, LI][k]) for k in range(3)]
    for x in (-2, 1):
        for y in (-2, 1):
            for z in (-2, 1): B((x, y, z), (x+1, y+1, z+1), VI)
    b.add('body', nx.mask(v.out(.12), 0)); b.node('orbit'); v = Vox(.05, (-.3, -.3, -.3), (.3, .3, .3)); [v.box(p, np.add(p, (1, 1, 1)), m) for p, m in (((3, 3, 1), MA), ((-4, -4, -2), CY), ((3, -4, 2), YE), ((-4, 3, -3), LI))]; b.add('orbit', v.out(.12)); return b.done(ao=.12), dict(c=(0, 0, 0), d=1.05, yaw=32, pitch=22, ground=False)

MECH = {f.__name__: f for f in (motte, cinder_warden, cinder_hornet, loot_credit, loot_alloy, loot_prism, loot_voxel, loot_heart, chest)}
