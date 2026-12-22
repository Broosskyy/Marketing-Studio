"""Enterable landmarks: arcade hall, garage workshop, market hall, showroom."""
from city_lib import *
from city_houses import ground, lineup
from city_towers import area, disc, sector, garden

def wallbox(m, p, q, z0, z1, t, holes, out, inn, rev='limestone', col=True, z=0):
    """Straight wall with rectangular holes [(x0,x1,z0,z1)], outer face on the edge, thickness inward, box colliders."""
    L = math.hypot(q[0]-p[0], q[1]-p[1]); xs = sorted({0, L, *[h[0] for h in holes], *[h[1] for h in holes]})
    with m.edge(p, q):
        for a, b in zip(xs, xs[1:]):
            c = (a+b)/2; hs = sorted([(h[2], h[3]) for h in holes if h[0] < c < h[1]]); zc = z0; cells = []
            for u, v in hs: cells.append((zc, u)); zc = v
            cells.append((zc, z1))
            for u, v in cells:
                if v-u < .01: continue
                m.q(a, b, u, v, 0, out); m.raw([(b, t, u), (a, t, u), (a, t, v), (b, t, v)], [(0, 1, 2, 3)], inn)
                if m.c and col: m.c.box(a, b, 0, t, u, v, 'c')
        for x0, x1, u, v in holes:
            m.raw([(x0, 0, u), (x0, t, u), (x0, t, v), (x0, 0, v)], [(0, 1, 2, 3)], rev); m.raw([(x1, t, u), (x1, 0, u), (x1, 0, v), (x1, t, v)], [(0, 1, 2, 3)], rev); m.raw([(x0, t, v), (x1, t, v), (x1, 0, v), (x0, 0, v)], [(0, 1, 2, 3)], rev)
            if u > z0+.02: m.raw([(x0, 0, u), (x1, 0, u), (x1, t, u), (x0, t, u)], [(0, 1, 2, 3)], rev)
def glazed(m, x0, x1, z0, z1, y, n, mat='brass', nz=(.75,), glass='glass_clear'):
    m.q(x0, x1, z0, z1, y+.04, glass); bars(m, x0, x1, z0, z1, y, .1, mat, n, nz, .07); m.raw([(x1, y+.05, z0), (x0, y+.05, z0), (x0, y+.05, z1), (x1, y+.05, z1)], [(0, 1, 2, 3)], glass)
    if m.c: m.c.box(x0, x1, y, y+.08, z0, z1, 'c')
def stairs(m, x0, x1, y0, y1, z0, z1, mat='wood', side='steel_dark'):
    """Straight flight rising from y0 to y1."""
    n = max(3, round((z1-z0)/.18)); s = 1 if y1 > y0 else -1
    for i in range(n): a = y0+(y1-y0)*i/n; b = y0+(y1-y0)*(i+1)/n; m.box(x0, x1, a, b+.03*s, z0+(z1-z0)*(i+1)/n-.06, z0+(z1-z0)*(i+1)/n, mat)
    for x in (x0, x1): m.raw([(x-.04, y0, z0), (x-.04, y1, z1-.02), (x-.04, y1, z1-.35), (x-.04, y0+.3*s, z0), (x+.04, y0, z0), (x+.04, y1, z1-.02), (x+.04, y1, z1-.35), (x+.04, y0+.3*s, z0)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (3, 2, 6, 7)] if s > 0 else [(3, 2, 1, 0), (4, 5, 6, 7), (1, 5, 4, 0), (7, 6, 2, 3)], side)
    if m.c: V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]; m.c.raw(V, [(0, 1, 2, 3), (3, 2, 1, 0)], 'c')
def pendant(m, x, y, z, l=1.5, r=.35, mat='brass'):
    m.tube([(x, y, z), (x, y, z-l)], .02, 'steel_dark', 4); m.lathe([(.05, z-l+.12), (r*.5, z-l), (r, z-l-.22), (r*.93, z-l-.22), (0, z-l-.05)], 14 if m.lod == 0 else 6, mat, x, y); m.lathe([(0, z-l-.3), (r*.35, z-l-.22), (r*.3, z-l-.08), (0, z-l-.04)], 8, 'lamp_warm', x, y)
def stool(m, x, y, z=0, mat='fabric_awning'): m.lathe([(.22, z), (.2, z+.04), (.05, z+.07), (.04, z+.66), (.19, z+.68), (.2, z+.76), (0, z+.79)], 10, 'brass', x, y); m.lathe([(.2, z+.70), (.215, z+.77), (.14, z+.82), (0, z+.83)], 10, mat, x, y); m.c and m.c.cbox(x, y, z, .35, .35, .8, 'c')
def sofa(m, x, y, z, w, yaw, mat='fabric_teal'):
    with m.at((x, y, z), yaw): m.cbox(0, 0, .12, w, .85, .33, mat, .07, col=True); m.cbox(0, -.36, .4, w, .22, .55, mat, .08, col=True); [m.cbox(s*(w/2-.1), 0, .3, .2, .85, .38, mat, .07) for s in (-1, 1)]; [m.cbox(s*(w/2-.15), t*.3, 0, .06, .06, .12, 'brass', skip='bt') for s in (-1, 1) for t in (-1, 1)]

@building
def arcade_hall(m):
    """Deco picture-palace arcade. 28 x 22 m, entrance 8 x 4.8 m on +y, mezzanine at the back."""
    W, D, H = 28, 22, 8.4; P = rect(W, D); t = .5; IN = 'plaster_rose'
    holes = [(10, 18, 0, 4.8), (1.4, 8.4, .6, 4.4), (19.6, 26.6, .6, 4.4)]; det = m.lod == 0
    wallbox(m, P[2], P[3], 0, H, t, holes, 'limestone', IN); 
    for e in (0, 1, 3):
        L = W if e == 0 else D; hh = [] if e == 0 else [(9.2, 13.2, 0, 3.6)] if e == 1 else []
        wallbox(m, P[e], P[(e+1) % 4], 0, H, t, hh, 'limestone', IN)
        with m.edge(P[e], P[(e+1) % 4]):
            k = 5 if e == 0 else 4
            for i in range(k+1): x = min(max(L*i/k, .4), L-.4); m.box(x-.4, x+.4, -.3, 0, 0, H+.6, 'limestone_dark', .05, skip='kb')
            if m.lod < 2:
                for i in range(k): x = L*(i+.5)/k; (e, i) in ((1, 2), (1, 1)) or m.box(x-1.2, x+1.2, -.05, 0, 4.6, 7.2, 'facade', skip='k'); m.box(x-1.35, x+1.35, -.14, 0, 7.2, 7.45, 'brass', skip='k')
    ground(m, [P[2], P[3], P[0], P[1]], h=.6) if m.lod else None
    m.band(P, CORN(H-.2, .7, .9), 'limestone'); parapet(m, P, H+.7, .8); 
    # vaulted roof strip over the hall, flat walkable sides
    n = 14 if det else 6; A = [(7*math.cos(PI*i/n), H+.7+3.6*math.sin(PI*i/n)) for i in range(n+1)]; m.sheet([[(x, D/2-.6, z) for x, z in A], [(x, -D/2+.6, z) for x, z in A]], 'patina', flip=False); m.poly([(x, D/2-.6, z) for x, z in A[::-1]], 'limestone'); m.poly([(x, -D/2+.6, z) for x, z in A], 'limestone')
    for s in (-1, 1): m.box(s*7, s*13.75, -D/2+.25, D/2-.25, H+.4, H+.72, 'paving', skip='blr', col=True)
    if m.c: m.c.sheet([[(x, D/2-.6, z) for x, z in A[::2]], [(x, -D/2+.6, z) for x, z in A[::2]]], 'c')
    if det: [m.sheet([[(x*1.02, y+.15, (z-H)*1.02+H) for x, z in A], [(x*1.02, y-.15, (z-H)*1.02+H) for x, z in A]], 'brass') for y in (-8, -4, 0, 4, 8)]
    ac(m, 10, -8, H+.72); ac(m, -10.5, -7, H+.72); vent(m, 9, 3, H+.72); planter(m, -13, -12, -3, 8, H+.72, leaf='leaf')
    # stepped facade crest with marquee
    with m.edge(P[2], P[3]):
        for j, (hw, z, d) in enumerate(((9, 2.6, .35), (6.6, 4.4, .55), (4.2, 6.0, .75), (1.8, 7.4, .95))): m.box(W/2-hw, W/2+hw, -d, .5, H-1.6+j*.05, H+z, 'limestone', .1, skip='b', col=j == 0); m.lod < 2 and m.box(W/2-hw-.05, W/2+hw+.05, -d-.06, .5, H+z, H+z+.14, 'brass', .03)
        for s in (-1, 1):
            m.box(W/2+s*4.8-.5, W/2+s*4.8+.5, -.8, 0, 0, H+1.5, 'ceramic_teal', .12, skip='b', col=True)
            if m.lod < 2: [m.box(W/2+s*4.8-.35+i*.3, W/2+s*4.8-.25+i*.3, -.86, -.8, 1.2, H+1, 'sign_teal' if i == 1 else 'brass', skip='k') for i in range(3)]
        m.box(W/2-4.3, W/2+4.3, -3.4, 0, 5.0, 5.8, 'iron_black', .1, col=True); m.box(W/2-4.1, W/2+4.1, -3.2, -.1, 4.96, 5.0, 'lamp_warm', skip='t')
        if m.lod < 2:
            with m.at((0, -3.4, 0)): signboard(m, W/2-4.1, W/2+4.1, 5.08, .64, 'black_gloss', 'sign_coral', 11)
            for j, (r, g) in enumerate(((2.9, 'sign_amber'), (2.45, 'sign_coral'), (2.0, 'sign_teal'))): m.arcs(W/2, H-1.0, r, r+.12, 0, 180, 20 if det else 8, -1.15, -.9, g)
            m.box(W/2-1.6, W/2+1.6, -1.15, -.9, H-1.0, H-.85, 'sign_amber', skip='k'); [m.box(W/2+a-.35, W/2+a+.35, -1.2, -.9, H-.6+b, H-.0+b, 'sign_white', skip='k') for a, b in ((-.8, 0), (.8, 0), (0, .7))]
            for x0, x1, _, _ in holes[1:]: glazed(m, x0, x1, .6, 4.4, .2, 5); awning(m, x0-.2, x1+.2, 5.0, 1.4, .4, 'fabric_teal')
        else: m.q(1.4, 8.4, .6, 4.4, -.03, 'facade_shop', (0, 2, 0, 1)); m.q(19.6, 26.6, .6, 4.4, -.03, 'facade_shop', (0, 2, 0, 1)); m.q(10, 18, 0, 4.8, -.03, 'glass')
    if m.lod: m.box(-W/2+t, W/2-t, -D/2+t, D/2-t, 0, .05, 'paving_dark', skip='blrfk'); return
    # ------------ interior
    x1, y1 = W/2-t, D/2-t; F = sbox(-x1, -y1, x1, D/2); isl = [disc(2.6, 32, 0, 4.5)]+[sbox(s*9-3, -4, s*9+3, 7) for s in (-1, 1)]; I = unary_union(isl); rim = I.buffer(.25, join_style=2).difference(I)
    m.flat(F.difference(unary_union([I, rim])), .05, 'paving_dark'); m.flat(rim, .05, 'brass'); m.flat(unary_union(isl[1:]), .05, 'fabric_teal'); m.flat(isl[0], .05, 'ceramic_white'); m.c.box(-W/2, W/2, -D/2, D/2+.3, -.3, .05, 'c'); m.box(-4, 4, D/2-.02, D/2+.7, 0, .05, 'limestone_dark', skip='b')
    # ceiling: flat sides with coffers, vault in the middle
    zc = H-.1
    for s in (-1, 1):
        m.raw([(s*7, -y1, zc), (s*x1, -y1, zc), (s*x1, y1, zc), (s*7, y1, zc)], [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], 'plaster_white'); m.box(s*7-.25, s*7+.25, -y1, y1, zc-.6, zc+.1, 'limestone', .05); m.box(s*7-.27, s*7+.27, -y1, y1, zc-.66, zc-.6, 'sign_teal', skip='t')
        for y in (-7, -3, 1, 5, 9): m.box(s*7, s*x1, y-.15, y+.15, zc-.35, zc, 'limestone', skip='t')
        for y in (-5, -1, 3, 7): pendant(m, s*10.2, y, zc, 1.6, .42)
        for y in (-7, -3, 1, 5): m.cbox(s*7, y, .05, .9, .9, .5, 'limestone_dark', .06, col=True); m.lathe([(.36, .55), (.3, .8), (.28, 6.6), (.5, 7.3), (.5, 7.7)], 14, 'ceramic_teal', s*7, y); m.lathe([(.33, 2.2), (.36, 2.25), (.33, 2.3)], 14, 'brass', s*7, y); m.c.cyl(s*7, y, .5, H-.5, .34, 'c', 6)
    A2 = [(6.8*math.cos(PI*i/16), zc+3.3*math.sin(PI*i/16)) for i in range(17)]; m.sheet([[(x, y1, z) for x, z in A2], [(x, -y1, z) for x, z in A2]], 'plaster_white', flip=True); [m.poly([(x, y, z) for x, z in (A2 if y > 0 else A2[::-1])], 'plaster_rose') for y in (y1, -y1)]
    for y in (-8, -4, 0, 4, 8): B = [(6.7*math.cos(PI*i/12), zc+3.2*math.sin(PI*i/12)) for i in range(13)]; m.tube([(x, y, z) for x, z in B], .1, 'brass', 6); m.tube([(x*.97, y+.3, z-.1) for x, z in B[2:-2]], .035, 'sign_amber', 4)
    # wall light bands and panelling
    for s in (-1, 1): m.box(s*(x1-.06), s*x1, -y1, -1.9 if s > 0 else y1, .05, 1.1, 'wood'); m.box(s*(x1-.06), s*x1, 2.3 if s > 0 else -y1, y1, .05, 1.1, 'wood'); m.box(s*(x1-.05), s*x1, -y1, y1, 5.2, 5.28, 'sign_coral'); m.box(s*(x1-.05), s*x1, -y1, y1, 5.5, 5.58, 'sign_teal')
    # prize counter island
    m.lathe([(1.9, .05), (1.9, .2), (2.0, .25), (2.0, 1.0), (2.15, 1.05), (2.15, 1.12), (1.35, 1.12), (1.35, .05)], 28, 'wood', 0, 4.5); m.lathe([(2.02, .3), (2.04, .32), (2.04, .42), (2.02, .44)], 28, 'sign_amber', 0, 4.5); m.lathe([(1.1, .05), (1.1, .3), (.35, .35), (.3, 2.6), (1.2, 2.9), (1.2, 3.0), (0, 3.2)], 20, 'brass', 0, 4.5); m.c.prism(ngon(2.1, 10, 0, 4.5), .05, 1.12, 'c')
    for i in range(10): a = 2*PI*i/10; m.lathe([(0, 1.5), (.16, 1.6), (.2, 1.75), (.14, 1.9), (0, 1.95)], 8, ['ceramic_teal', 'fabric_awning', 'brass', 'ceramic_white'][i % 4], .75*math.cos(a), 4.5+.75*math.sin(a)); m.tube([(0, 4.5, 1.4), (.75*math.cos(a), 4.5+.75*math.sin(a), 1.5)], .03, 'brass', 4)
    for i in range(6): a = 2*PI*i/6+.3; stool(m, 2.75*math.cos(a), 4.5+2.75*math.sin(a), .05)
    # mezzanine with stairs, booths below
    m.box(-x1, x1, -y1, -5.6, 3.95, 4.25, 'wood', .04, col=True); m.box(-x1, x1, -5.62, -5.5, 3.85, 4.35, 'brass', .03); rail(m, [(-9.7, -5.7, 4.25), (x1, -5.7, 4.25)], 1.05, style='deco'); stairs(m, -x1+.3, -x1+3.0, .6, -5.6, .05, 4.25); rail(m, [(-x1+3.05, .5, .1), (-x1+3.05, -5.6, 4.25)], 1.0)
    for x in (-8, -2.6, 2.6, 8): m.cyl(x, -5.9, .05, 3.95, .14, 'brass', 10, col=True)
    for x in (-5, 0, 5, 10): sofa(m, x, -9.8, .05, 2.6, 0); m.cyl(x, -8.5, .05, .75, .06, 'brass', 8); m.cyl(x, -8.5, .75, .8, .55, 'wood', 16, col=True); pendant(m, x, -8.6, 3.95, .8, .3)
    for x in (-6, 0, 6): sofa(m, x, -9.6, 4.25, 3, 0, 'fabric_awning'); m.cyl(x, -8.2, 4.25, 4.95, .05, 'brass', 8); m.cyl(x, -8.2, 4.95, 5.0, .5, 'ceramic_white', 16)
    for i in range(3): x = -8+i*8; m.box(x-1.6, x+1.6, -y1, -y1+.08, 5.6, 7.4, 'hologram', skip='f'); m.box(x-1.75, x+1.75, -y1, -y1+.05, 5.45, 7.55, 'brass')
    for x, y in ((-x1+.8, y1-.9), (x1-.8, y1-.9)): m.lathe([(.4, .05), (.5, .7), (.46, .75), (.4, .7)], 12, 'ceramic_teal', x, y); shrub(m, x, y, .7, 1.1, 'leaf', 7)
    m.sock += [('entrance', (0, D/2, 0))]

@building
def garage_workshop(m):
    """Brick-free workshop in limestone and patina steel. 30 x 20 m, vehicle door 9 x 5.6 m on +y, side door 4 m."""
    W, D, H = 30, 20, 7.2; P = rect(W, D); t = .45; det = m.lod == 0; IN = 'plaster_white'
    door = (4, 13, 0, 5.6); wins = [(15.5, 21.5, 1.0, 5.0), (22.7, 28.7, 1.0, 5.0)]; wallbox(m, P[2], P[3], 0, H, t, [door]+wins, 'limestone', IN, 'limestone_dark'); wallbox(m, P[0], P[1], 0, H, t, [(3+i*6.4, 7.6+i*6.4, 3.6, 5.8) for i in range(4)], 'limestone', IN); wallbox(m, P[1], P[2], 0, H, t, [(12, 16, 0, 3.8)], 'limestone', IN, 'limestone_dark'); wallbox(m, P[3], P[0], 0, H, t, [(3, 8, 3.4, 5.8), (11, 16, 3.4, 5.8)], 'limestone', IN)
    m.band(P, STRING(H-.6, .25, .6), 'patina')
    for e in range(4):
        with m.edge(P[e], P[(e+1) % 4]):
            L = W if e % 2 == 0 else D; xs = [.45, 3.4, 13.6, 14.9, 22.1, 29.55] if e == 2 else [L*i/4 if 0 < i < 4 else (.45 if i == 0 else L-.45) for i in range(5)]
            if e == 1: xs = [.45, 5.5, 11.3, 16.7, 19.55]
            for x in xs: m.box(x-.4, x+.4, -.28, 0, 0, H-.5, 'limestone_dark', .05, skip='kb')
    if m.lod < 2:
        with m.edge(P[2], P[3]):
            for a, b, c, d in wins: glazed(m, a, b, c, d, .15, 6, 'patina', (.33, .66))
            m.box(3.6, 13.4, -.55, .5, 5.6, 6.5, 'patina', .1); m.box(4, 13, .1, .16, 5.1, 5.6, 'steel', skip='') ; [m.box(4, 13, .08, .1, 5.1+i*.12, 5.14+i*.12, 'steel_dark', skip='k') for i in range(4)]
            m.box(4.2, 12.8, -.62, -.55, 6.36, 6.42, 'lamp_warm', skip='k')
            with m.at((0, -.1, 0)): m.box(7.2, 27, -.15, .1, 7.3, 9.1, 'iron_black', .06); [m.box(8+i*2.5, 8.2+i*2.5, .1, .8, 7, 8.8, 'steel_dark') for i in range(8)]; [m.arcs(9+0, 8.2, .42, .6, 30, 330, 14, -.24, -.15, 'sign_amber') for _ in (0,)]; signboard(m, 10.2, 26.6, 7.6, 1.15, 'iron_black', 'sign_amber', 21)
            for s in (3.55, 13.45): m.box(s-.12, s+.12, -.7, -.28, 0, 1.1, 'brass', .04, col=True); lamp(m, s, -.3, 4.4, 1.5)
        with m.edge(P[0], P[1]): [glazed(m, 3+i*6.4, 7.6+i*6.4, 3.6, 5.8, .15, 4, 'patina', (.5,)) for i in range(4)]
        with m.edge(P[3], P[0]): [glazed(m, a, a+5, 3.4, 5.8, .15, 4, 'patina', (.5,)) for a in (3, 11)]
        with m.edge(P[1], P[2]): m.box(11.6, 16.4, -1.4, 0, 4.0, 4.2, 'patina', .04); lamp(m, 11.3, -.3, 2.8)
    else:
        with m.edge(P[2], P[3]): [m.q(a, b, c, d, -.02, 'facade_shop', (0, 2, 0, 1)) for a, b, c, d in wins]; m.q(4, 13, 0, 5.6, -.02, 'glass'); m.box(7.2, 27, -.15, .3, 7.3, 9.1, 'sign_amber')
    # saw-tooth roof, four north lights
    n = 4; w = (W-1)/n
    for i in range(n):
        a = -W/2+.5+i*w; b = a+w; y0, y1 = -D/2+.45, D/2-.45; zt = H+2.4; m.raw([(a, y0, zt), (a, y1, zt), (b, y1, H+.1), (b, y0, H+.1)], [(3, 2, 1, 0)], 'patina', [(0, 0), (D, 0), (D, 7.6), (0, 7.6)]); m.raw([(a, y0, H+.1), (a, y1, H+.1), (a, y1, zt), (a, y0, zt)], [(3, 2, 1, 0)], 'glass_clear' if det else 'glass')
        for y, f in ((y0, 0), (y1, 1)): V = [(a, y, H), (b, y, H), (b, y, H+.1), (a, y, zt)]; m.raw(V, [(0, 1, 2, 3) if not f else (3, 2, 1, 0)], 'limestone'); (det and m.raw([(x, y+(-.2 if f else .2), z) for x, y, z in V], [(3, 2, 1, 0) if not f else (0, 1, 2, 3)], 'plaster_white'))
        if m.lod < 2: [m.tube([(a, y0+(y1-y0)*j/6, H+.1), (a, y0+(y1-y0)*j/6, zt)], .06, 'steel_dark', 4) for j in range(7)]
        if det:
            m.raw([(a, y0, zt-.12), (a, y1, zt-.12), (b, y1, H-.02), (b, y0, H-.02)], [(0, 1, 2, 3)], 'wood_light', [(0, 0), (D, 0), (D, 7.6), (0, 7.6)])
            for j in range(1, 5): y = -D/2+j*D/5; m.tube([(a, y, H-.1), (b, y, H-.1)], .09, 'steel_dark', 6); m.tube([(a, y, zt-.2), (b, y, H-.1)], .07, 'steel_dark', 6); [m.tube([(a+w*k/4, y, H-.1), (a+w*k/4, y, H+2.2-2.2*k/4)], .04, 'steel_dark', 4) for k in (1, 2, 3)]
        if m.c: m.c.raw([(a, y0, zt), (a, y1, zt), (b, y1, H+.1), (b, y0, H+.1), (a, y0, H), (a, y1, H)], [(3, 2, 1, 0), (0, 1, 5, 4), (4, 5, 1, 0), (0, 1, 2, 3)], 'c')
    parapet(m, P, H, .7, t=.45); vent(m, 12, 6, H+.6, 2.4, .35)
    if m.lod: m.q if 0 else m.raw([(-14.5, -9.5, .04), (14.5, -9.5, .04), (14.5, 9.5, .04), (-14.5, 9.5, .04)], [(0, 1, 2, 3)], 'concrete_dark'); return
    # ------------ interior (door is on the +x half: x 2..11)
    x1, y1 = W/2-t, D/2-t; F = sbox(-x1, -y1, x1, y1); ln = unary_union([sbox(3, -6, 10, 7).buffer(.12, join_style=2).difference(sbox(3, -6, 10, 7)), sbox(-7.1, -3.1, -.9, 5.1).difference(sbox(-7, -3, -1, 5))]); m.flat(F.difference(ln), .04, 'concrete'); m.flat(ln, .04, 'sign_amber' if 0 else 'roadpaint'); m.c.box(-W/2, W/2, -D/2, D/2, -.3, .04, 'c'); m.raw([(2, D/2-t, .04), (11, D/2-t, .04), (11, D/2+.5, 0), (2, D/2+.5, 0)], [(0, 1, 2, 3)] if 0 else [(0, 1, 2, 3)], 'steel_dark'); m.raw([(x1, 2, .04), (W/2+.4, 2, 0), (W/2+.4, 6, 0), (x1, 6, .04)], [(0, 1, 2, 3)], 'steel_dark')
    # two post lift
    for s in (-1, 1):
        x = -4+s*2.1; m.cbox(x, 1, .04, .55, .6, .06, 'steel_dark'); m.cbox(x, 1, .1, .32, .36, 3.6, 'fabric_awning' if 0 else 'gun_accent', .04, col=True); m.cbox(x-s*.22, 1, .7, .2, .5, .4, 'steel_dark', .03)
        for d in (-1, 1): m.tube([(x-s*.25, 1+d*.15, .8), (x-s*1.2, 1+d*1.2, .8)], .07, 'steel_dark', 4); m.cyl(x-s*1.2, 1+d*1.2, .78, .92, .12, 'rubber', 10)
    m.box(-6.2, -1.8, .85, 1.15, 3.7, 3.9, 'gun_accent', .04)
    # tool wall and lockers at the back
    m.box(-14, -6.5, -y1, -y1+.06, 1.2, 3.1, 'wood', col=False); r = m.r
    for i in range(26): x = -13.7+i*.28; l = r.uniform(.3, .75); k = i % 4; m.box(x-.02, x+.02, -y1+.06, -y1+.1, 2.9-l, 2.9, 'steel' if k else 'wood_light'); m.box(x-.05, x+.05, -y1+.06, -y1+.11, 2.9-l-.08, 2.9-l, ['steel', 'gun_accent', 'brass', 'steel_dark'][k])
    m.box(-14, -6.5, -y1, -y1+.75, .85, .95, 'wood', .02, col=True); [m.box(-14+i*1.9, -14+i*1.9+1.7, -y1, -y1+.7, .06, .84, 'gun_accent' if i % 2 else 'steel_dark', .03, col=True) for i in range(4)]; [m.box(-13.8+i*1.9, -13.8+i*1.9+1.3, -y1+.7, -y1+.73, .2+j*.2, .23+j*.2, 'steel') for i in range(4) for j in range(3)]
    for i in range(6): m.box(-5.6+i*.62, -5.6+i*.62+.6, -y1, -y1+.55, .04, 2.1, 'patina' if i % 2 else 'ceramic_teal', .02, col=True); m.box(-5.3+i*.62-.12, -5.3+i*.62+.12, -y1+.55, -y1+.57, 1.6, 1.85, 'steel_dark')
    # tyre rack
    for s in (.4, 5.6): m.box(s-.04, s+.04, -y1+.1, -y1+.9, .04, 3.2, 'steel_dark', col=True)
    for z in (.5, 1.6, 2.7):
        m.box(.4, 5.6, -y1+.15, -y1+.2, z, z+.06, 'steel'); m.box(.4, 5.6, -y1+.75, -y1+.8, z, z+.06, 'steel')
        for i in range(12): x = .75+i*.42; ob = [(.2, x-.12), (.33, x-.13), (.36, x-.08), (.36, x+.08), (.33, x+.13), (.2, x+.12)]; V = [(xx, -y1+.48+rr*math.cos(2*PI*k/14), z+.42+rr*math.sin(2*PI*k/14)) for rr, xx in ob for k in range(14)]; m.raw(V, [(j*14+k, (j+1)*14+k, (j+1)*14+(k+1) % 14, j*14+(k+1) % 14) for j in range(5) for k in range(14)], 'rubber')
    # mezzanine office over the +x back corner
    m.box(8, x1, -y1, -4.6, 3.5, 3.75, 'wood', .04, col=True); rail(m, [(8, -y1+.1, 3.75), (8, -4.7, 3.75), (11.4, -4.7, 3.75)], 1.05); stairs(m, x1-2.2, x1-.2, 1.6, -4.6, .04, 3.75); m.cyl(8.2, -4.8, .04, 3.5, .1, 'steel_dark', 8, col=True); sofa(m, 10.5, -8.6, 3.75, 2.4, 0, 'leather'); m.cyl(10.5, -7.3, 3.75, 4.2, .5, 'wood', 14)
    sofa(m, x1-.8, -8.2, .04, 2.6, 0, 'leather') if 0 else None; sofa(m, 12, -8.8, .04, 3, 0, 'leather'); m.cyl(12, -7.4, .04, .42, .6, 'wood', 16, col=True)
    # crane rail, hoses, lamps, compressor, engine stand, drums
    m.box(-x1, x1, -3.15, -2.85, 6.6, 6.85, 'gun_accent', .04); m.cbox(2, -3, 6.1, .7, .6, .5, 'steel_dark', .05); m.tube([(2, -3, 6.1), (2, -3, 3.6)], .025, 'steel', 4); m.arcs(2, 3.45, .07, .13, -60, 220, 10, -3.05, -2.95, 'brass', back=True)
    for x in (-11, -4, 3, 10): [pendant(m, x, y, 7, 1.3, .5, 'patina') for y in (-1, 5)]
    m.lathe([(0, .5), (.42, .55), (.45, .7), (.45, 1.9), (.42, 2.05), (0, 2.1)], 16, 'patina', -13.6, 5); m.cbox(-13.6, 5, .04, .7, .7, .45, 'steel_dark', .04, col=True); m.tube([(-13.2, 5, 1.2), (-12.7, 5.2, .5), (-12.3, 5.8, .1), (-11.4, 5.6, .08), (-11.2, 6.6, .08)], .03, 'rubber', 6)
    m.cbox(-11, 2.5, .04, 1.1, .8, .12, 'steel_dark', .03); m.cbox(-11, 2.5, .16, .1, .1, .7, 'steel_dark'); m.cbox(-11, 2.5, .8, .8, .6, .6, 'steel', .08, col=True); [m.cyl(-11.3+i*.2, 2.5, 1.4, 1.62, .06, 'brass', 8) for i in range(4)]; [m.tube([(-11.3+i*.2, 2.85, 1.2), (-11.3+i*.2, 3.05, 1.1), (-11, 3.1, .8)], .035, 'copper', 6) for i in range(4)]
    for x, y, c in ((-13.8, 7.8, 'ceramic_teal'), (-13.1, 8.4, 'gun_accent'), (-12.6, 7.6, 'steel_dark')): m.lathe([(.29, .04), (.3, .1), (.3, .34), (.315, .36), (.3, .38), (.3, .64), (.315, .66), (.3, .68), (.3, .9), (.26, .93), (0, .93)], 14, c, x, y); m.c.cyl(x, y, 0, .93, .3, 'c', 6)
    m.box(-x1+.02, -x1+.08, -6, -1, 1.4, 3.0, 'hologram', skip='l'); m.box(-x1, -x1+.05, -6.15, -.85, 1.25, 3.15, 'brass')

@building
def market_hall(m):
    """Open arched market hall with copper roof and glazed ridge. 48 x 24 m, arches 5.8 m wide and 5.9 m high."""
    W, D, H = 48, 24, 7.6; P = rect(W, D); t = .7; seg = 14 if m.lod == 0 else 6; ins = 'limestone'
    for e in range(4):
        L = W if e % 2 == 0 else D; k = 6 if e % 2 == 0 else 3; w = L/k
        with m.edge(P[e], P[(e+1) % 4]):
            for i in range(k):
                c = (i+.5)*w; hw = 2.9
                if m.lod == 2: m.q(i*w, (i+1)*w, 0, H, 0, 'limestone'); m.q(c-hw, c+hw, 0, 5.4, -.03, 'glass'); continue
                opening(m, i*w, (i+1)*w, 0, H, c-hw, c+hw, 0, 5.9, t, 'limestone', hw, 'limestone_dark', seg)
                with m.at((L if 0 else 0, 0, 0)):   # inner face
                    zs = 5.9-hw; A = [(c-hw*math.cos(PI*j/seg), zs+hw*math.sin(PI*j/seg)) for j in range(seg+1)]; m.raw([((i+1)*w, t, 0), (c+hw, t, 0), (c+hw, t, H), ((i+1)*w, t, H)], [(0, 1, 2, 3)], ins); m.raw([(c-hw, t, 0), (i*w, t, 0), (i*w, t, H), (c-hw, t, H)], [(0, 1, 2, 3)], ins)
                    for (a, za), (b, zb) in zip(A, A[1:]): m.raw([(b, t, zb), (a, t, za), (a, t, H), (b, t, H)], [(0, 1, 2, 3)], ins)
                m.arcs(c, zs, hw, hw+.35, 0, 180, seg, -.12, 0, 'limestone_dark', inner=True); m.box(c-.3, c+.3, -.3, 0, 5.75, 6.5, 'patina', .05, skip='k')
                if m.lod == 0: # tympanum grille and lamp
                    for j in range(1, 6): a = PI*j/6; m.tube([(c+.9*math.cos(a), .35, zs+.9*math.sin(a)+.6), (c+(hw)*math.cos(a), .35, zs+hw*math.sin(a))], .035, 'iron_black', 4)
                    m.arcs(c, zs+.6, .82, .92, 0, 180, 10, .3, .4, 'brass', back=True); m.box(c-hw, c+hw, .3, .4, zs+.5, zs+.6, 'iron_black'); awning(m, c-hw-.1, c+hw+.1, 3.6, 1.8, .6, ['fabric_awning', 'fabric_teal'][(i+e) % 2]) if (i+e) % 2 == 0 and e % 2 == 0 and i not in (2, 3) else lamp(m, i*w+.9, -.02, 3.6, 1.4)
                if m.c:
                    m.c.box(i*w, c-hw, 0, t, 0, H, 'c'); m.c.box(c+hw, (i+1)*w, 0, t, 0, H, 'c'); m.c.box(c-hw, c-hw*.6, 0, t, zs+hw*.55, H, 'c'); m.c.box(c+hw*.6, c+hw, 0, t, zs+hw*.55, H, 'c'); m.c.box(c-hw, c+hw, 0, t, 5.8, H, 'c')
            for i in range(k+1):
                x = min(max(i*w, .5), L-.5); m.box(x-.5, x+.5, -.35, 0, 0, H, 'limestone', .08, skip='kb')
                if m.lod < 2: m.box(x-.3, x+.3, -.42, -.35, 1, H-.8, 'ceramic_teal', skip='k')
    m.band(P, CORN(H-.3, .9, 1.1), 'limestone'); dentils(m, P, H-.55, .5, .3, .3, .8)
    # roof: two copper slopes with glazed lantern and end gables
    zr, zl = H+.8, H+5.2; x1, y1 = W/2-.2, D/2-.2; rx = 4.2; uvs = lambda l: [(0, 0), (l, 0), (l, 9), (0, 9)]
    for s in (-1, 1): V = [(-x1, s*y1, zr), (x1, s*y1, zr), (x1-0, s*3, zl), (-x1, s*3, zl)]; f = (0, 1, 2, 3) if s < 0 else (3, 2, 1, 0); m.raw(V, [f], 'patina', [uvs(W)[k] for k in range(4)]); m.c and m.c.raw(V, [f, f[::-1]], 'c'); (m.lod == 0 and m.raw([(x, y, z-.12) for x, y, z in V], [f[::-1]], 'wood_light'))
    if m.lod == 0:
        for i in range(49):
            x = -x1+2*x1*i/48
            for s in (-1, 1): m.raw([(x-.03, s*y1, zr), (x+.03, s*y1, zr), (x, s*y1, zr+.08), (x-.03, s*3, zl), (x+.03, s*3, zl), (x, s*3, zl+.08)], [(0, 2, 5, 3), (2, 1, 4, 5)] if s < 0 else [(3, 5, 2, 0), (5, 4, 1, 2)], 'patina')
    for s in (-1, 1):
        G = [(-y1, zr), (y1, zr), (3, zl), (-3, zl)]; f = (0, 1, 2, 3) if s > 0 else (3, 2, 1, 0); m.raw([(s*x1, y, z) for y, z in G], [f], 'limestone'); m.raw([(s*(x1-.3), y, z) for y, z in G], [f[::-1]], 'limestone')
        with m.edge((s*x1, -s*12), (s*x1, s*12)):
            if m.lod < 2: m.arcs(12, zr+.6, 2.6, 2.9, 0, 180, seg, -.15, 0, 'brass'); m.raw([(12+2.6*math.cos(PI*j/seg), -.06, zr+.6+2.6*math.sin(PI*j/seg)) for j in range(seg+1)], [range(seg+1)], 'glass'); [m.tube([(12, -.1, zr+.6), (12+2.6*math.cos(PI*j/6), -.1, zr+.6+2.6*math.sin(PI*j/6))], .05, 'brass', 4) for j in range(1, 6)]
        m.box(-x1, x1, s*3-.12, s*3+.12, zl, zl+.25, 'limestone'); m.raw([(-x1, s*3, zl+.25), (x1, s*3, zl+.25), (x1, s*3, zl+1.6), (-x1, s*3, zl+1.6)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'glass_clear' if m.lod == 0 else 'glass')
        if m.lod < 2: [m.box(-x1+i*2*x1/16-.06, -x1+i*2*x1/16+.06, s*3-.08, s*3+.08, zl+.25, zl+1.6, 'patina', skip='bt') for i in range(17)]
    m.box(-x1-.4, x1+.4, -3.5, 3.5, zl+1.6, zl+1.8, 'patina', .05, col=True); m.box(-x1+.5, x1-.5, -1.2, 1.2, zl+1.8, zl+1.84, 'wood', skip='b'); planter(m, -14, 14, 2.2, 3.0, zl+1.8, .4, 'limestone', 'leaf')
    if m.c:
        for s in (-1, 1): m.c.box(-x1, x1, s*3-.1, s*3+.1, zl, zl+1.7, 'c')
    if m.lod: m.raw([(-23.4, -11.4, .05), (23.4, -11.4, .05), (23.4, 11.4, .05), (-23.4, 11.4, .05)], [(0, 1, 2, 3)], 'paving'); return
    # ------------ interior
    F = sbox(-W/2, -D/2, W/2, D/2); lane = unary_union([sbox(-23, -1.6, 23, 1.6)]+[sbox(x-1.6, -11, x+1.6, 11) for x in (-12, 12)]); ln = lane.buffer(.2, join_style=2).difference(lane); m.flat(F.difference(unary_union([lane, ln])), .05, 'paving'); m.flat(lane, .05, 'paving_dark'); m.flat(ln, .05, 'limestone'); m.c.box(-W/2, W/2, -D/2, D/2, -.3, .05, 'c'); m.band(P, [(.4, 0), (.4, .03), (0, .05)], 'limestone_dark')
    for x in range(-16, 17, 8):
        for s in (-1, 1):
            m.cbox(x, s*5.2, .05, .7, .7, .6, 'limestone', .06, col=True); m.lathe([(.2, .65), (.15, 1.0), (.14, 7.4), (.3, 8.0)], 12, 'patina', x, s*5.2); m.c.cyl(x, s*5.2, .6, 8, .16, 'c', 5)
            for d in (-1, 1): m.tube([(x+d*.1, s*5.2, 6.2), (x+d*.8, s*5.2, 7.2), (x+d*2.4, s*5.2, 7.9)], .06, 'patina', 6)
            pendant(m, x, s*7.6, 8, 2.2, .45); m.tube([(x, s*5.2, 8), (x, s*3, zl)], .09, 'patina', 6); m.tube([(x, s*y1, zr-.1), (x, s*5.2, 8.0+.1), (x, 0, 9.4)], .08, 'patina', 6)
        m.tube([(x, -5.2, 8), (x, 5.2, 8)], .08, 'patina', 6); m.tube([(x, 0, 8), (x, 0, zl+1.5)], .06, 'patina', 6); pendant(m, x+4 if x < 16 else 20, 0, zl+1.6, 4.5, .8)
    for s in (-1, 1): m.tube([(-x1, s*5.2, 8), (x1, s*5.2, 8)], .1, 'patina', 6); m.tube([(-x1, s*3, zl-.05), (x1, s*3, zl-.05)], .1, 'patina', 6)
    r = m.r   # built-in stalls along both sides
    for i, x in enumerate((-20, -16, -8, -4, 4, 8, 16, 20)):
        for s in (-1, 1):
            if (i*2+(s > 0)) % 5 == 0 or (x == 4 and s < 0): continue
            with m.at((x, s*8.2, .05), 0 if s > 0 else 180):   # counter faces the aisle at -y
                c = ['wood', 'ceramic_teal', 'ceramic_white', 'wood_light'][(i+(s > 0)) % 4]; m.box(-1.5, 1.5, -.5, .4, 0, .85, c, .03, skip='b', col=True); m.box(-1.6, 1.6, -.65, .5, .85, .93, 'limestone', .02)
                for j in range(4): a = -1.15+j*.77; m.raw([(a-.33, -.55, .93), (a+.33, -.55, .93), (a+.33, .3, 1.18), (a-.33, .3, 1.18), (a-.33, .3, .93), (a+.33, .3, .93)], [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2)], 'wood'); col = r.choice(['fabric_awning', 'brass', 'leaf', 'terracotta', 'plaster_ochre', 'ceramic_teal']); col = 'fabric_teal' if col == 'leaf' else col; [m.lathe([(0, z), (.07, z+.05), (.07, z+.1), (0, z+.14)], 6, col, a-.2+.2*u, -.42+.24*v) for u in range(3) for v in range(4) for z in [.95+.07*v]]
                for a in (-1.5, 1.5): m.box(a-.04, a+.04, .42, .5, .9, 2.5, 'brass')
                m.box(-1.6, 1.6, .4, .52, 2.45, 2.75, 'wood'); m.box(-1.3, 1.3, .38, .4, 2.52, 2.68, ['sign_amber', 'sign_teal', 'sign_coral'][i % 3], skip='k')

@building
def showroom_stage(m):
    """Round gallery with a colonnade and an oculus dome around an 8 m podium. The rotating plate is the separate node `turntable`."""
    n = 64 if m.lod == 0 else 24; R = 16
    m.flat(disc(8.2, n).difference(disc(7.9, n)), .02, 'brass'); m.flat(disc(7.9, n).difference(disc(4, n)), .02, 'limestone'); m.flat(disc(R, n).difference(disc(8.2, n)).difference(disc(12.2, n).difference(disc(11.9, n))), .02, 'paving_dark' if 0 else 'black_gloss'); m.flat(disc(12.2, n).difference(disc(11.9, n)), .02, 'brass')
    m.lathe([(4.35, 0), (4.35, .1), (4.2, .16), (4.2, .30), (4.0, .36), (3.72, .36), (3.72, .30)], n, 'limestone'); m.lathe([(4.215, .18), (4.215, .27)], n, 'lamp_warm'); m.lathe([(3.8, .361), (3.74, .361)][::-1], n, 'brass') if 0 else None
    if m.c: m.c.prism(ngon(R, 24), -.3, .02, 'c'); m.c.prism(ngon(4.2, 24), 0, .36, 'c')
    # wall drum seen from inside, niches with light
    for i in range(16):
        a0, a1 = 360*i/16, 360*(i+1)/16; A = [rad(a0+(a1-a0)*j/4) for j in range(5)]
        ent = i == 4  # opening towards +y (90 deg) is centred on segment 3.5..4.5
        pts = [(R*math.cos(a), R*math.sin(a)) for a in A]; mat = 'plaster_white' if i % 2 else 'limestone'
        m.sheet([[(*p, 0) for p in pts], [(*p, 7.4) for p in pts]], mat)
        a = rad(a0); x, y = 13.6*math.cos(a), 13.6*math.sin(a); m.lathe([(.62, .02), (.62, .22), (.5, .34), (.46, .5), (.40, 6.4), (.66, 6.9), (.66, 7.3)], 20 if m.lod == 0 else 8, 'limestone', x, y); m.lathe([(.5, .42), (.53, .46), (.5, .5)], 20, 'brass', x, y) if m.lod == 0 else None; m.c and m.c.cyl(x, y, 0, 7.2, .5, 'c', 6)
        am = rad((a0+a1)/2)
        with m.at((R*math.cos(am), R*math.sin(am), 0), math.degrees(am)-90), m.edge((-1, 0), (1, 0)):
            if i % 2 == 0: m.box(-.6, 2.6, -.12, .1, .5, 6.2, 'brass', .03); m.box(-.45, 2.45, -.16, -.1, .65, 6.05, ['glass', 'hologram'][i % 4 == 0], skip='k')
            else: m.box(-.2, 2.2, -.9, 0, .0, .45, 'wood', .05, col=True); m.box(-.2, 2.2, -.05, 0, 6.3, 6.4, 'lamp_warm', skip='k'); m.lod == 0 and shrub(m, 1, -.45, 1.0, 1.0, 'leaf', 8); m.lod == 0 and m.lathe([(.3, .45), (.42, .9), (.34, 1.05), (.3, .9)], 12, 'ceramic_teal', 1, -.45)
    m.lathe([(R, 7.2), (12.6, 7.2), (12.6, 7.5), (12.3, 7.6), (12.3, 7.9)][::-1], n, 'limestone'); m.lathe([(12.32, 7.62), (12.32, 7.86)][::-1], n, 'lamp_warm')
    dome = [(12.3*math.cos(rad(t)), 7.9+5.2*math.sin(rad(t))) for t in range(0, 73, 9)]; m.lathe(dome[::-1], n, 'plaster_white'); r0, z0 = dome[-1]; m.lathe([(r0, z0+.8), (r0, z0)], n, 'brass'); m.lathe([(0, z0+.8), (r0, z0+.8)][::-1] if 0 else [(0, z0+.8), (r0, z0+.8)], n, 'lamp_warm')
    if m.lod == 0:
        for i in range(24): a = 2*PI*i/24; m.tube([(r*.992*math.cos(a), r*.992*math.sin(a), z-.05) for r, z in dome], .07, 'brass', 5)
        for r, z in dome[2::2]: m.lathe([(r*.985, z-.12), (r*.985, z+.02)][::-1], n, 'limestone')
    for i in range(8): a = 2*PI*(i+.5)/8; x, y = 6.6*math.cos(a), 6.6*math.sin(a); m.lathe([(.14, .02), (.12, .06), (.02, .1), (.02, .9), (.06, .94), (0, .98)], 8, 'brass', x, y); b = 2*PI*(i+1.5)/8; m.tube([(6.6*math.cos(a+(b-a)*t), 6.6*math.sin(a+(b-a)*t), .88-.9*t*(1-t)) for t in [j/8 for j in range(9)]], .03, 'fabric_awning', 5)
    if m.c:
        for i in range(24): a, b = 2*PI*i/24, 2*PI*(i+1)/24; m.c.raw([(R*math.cos(a), R*math.sin(a), 0), (R*math.cos(b), R*math.sin(b), 0), (R*math.cos(b), R*math.sin(b), 8), (R*math.cos(a), R*math.sin(a), 8)], [(3, 2, 1, 0), (0, 1, 2, 3)], 'c')
def turntable():
    m = MB(0); n = 64; m.lathe([(3.68, .30), (3.68, .37), (3.64, .4), (3.4, .4)], n, 'brass'); m.flat(disc(3.4, n).difference(disc(2.6, n)), .4, 'black_gloss'); m.lathe([(2.6, .4), (2.52, .405), (2.44, .4)], n, 'brass'); m.flat(disc(2.44, n), .4, 'black_gloss')
    for i in range(24): a = 2*PI*i/24; m.box(3.0, 3.25, -.03, .03, .4, .406, 'lamp_warm') if 0 else m.raw([(r*math.cos(a+d), r*math.sin(a+d), .404) for r, d in ((2.8, -.008), (3.2, -.008), (3.2, .008), (2.8, .008))], [(0, 1, 2, 3)], 'sign_amber')
    return m.build('turntable')
LAND = ['arcade_hall', 'garage_workshop', 'market_hall', 'showroom_stage']
def export(n): make(n, REG[n], dist=2.0, extra=(lambda M: M.add(turntable(), 'turntable', collider='mesh')) if n == 'showroom_stage' else None)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'prev': lineup(a[2:], a[1], gap=10)
    elif a and a[0] == 'in':  # interior view: in out.png name tx ty tz dist yaw pitch
        nx.reset(); m = MB(0, nx.hash_name(a[2]) % 9999); m.c = MB(0); REG[a[2]](m); m.build(a[2]); v = [float(x) for x in a[3:]]
        for x, y, z in ((-9, 0, 4.5), (9, 0, 4.5), (0, 4, 5), (0, -7, 3)): l = bpy.data.lights.new('l', 'POINT'); l.energy = 260; l.color = (1, .8, .6); l.shadow_soft_size = .4; o = bpy.data.objects.new('l', l); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o)
        nx.preview('x', target=v[:3], dist=v[3], yaw=v[4], pitch=v[5], lens=22, size=(900, 520), samples=16, path=a[1], exposure=.6)
    else:
        for n in a or LAND: nx.reset(); export(n)
