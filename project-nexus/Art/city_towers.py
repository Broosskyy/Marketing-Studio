"""Six towers: spindle (hero, roof deck at z=160), sail, lantern, ziggurat, arbor, gate."""
from city_lib import *
from city_houses import ground, lineup

def area(m, g, z0, z1, mat, topmat=None, col=False, lip=None):
    """Extruded shapely polygon with an optional raised lip material."""
    if m.far: m.flat(g, z1, topmat or mat); return
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        p = shapely.geometry.polygon.orient(p.simplify(.01), 1); E = list(p.exterior.coords)[:-1]; m.band(E, [(0, z0), (0, z1)], mat)
        for h in p.interiors: m.band(list(h.coords)[:-1], [(0, z0), (0, z1)], mat)
        if lip and m.lod == 0: m.band(E, [(0, z1), (.05, z1), (.05, z1+.08), (-.16, z1+.08), (-.16, z1-.1)], lip)
        m.flat(p, z1 if not lip else z1-.02, topmat or mat)
        if col and m.c: m.c.band(E, [(0, z0), (0, z1+.05)], 'c'); m.c.flat(p, z1+.05, 'c')
def sector(r0, r1, a0, a1, n=10): A = [rad(a0+(a1-a0)*i/n) for i in range(n+1)]; return Polygon([(r1*math.cos(a), r1*math.sin(a)) for a in A]+[(r0*math.cos(a), r0*math.sin(a)) for a in A[::-1]])
def disc(r, n=48, x=0, y=0): return Polygon(ngon(r, n, x, y))
def garden(m, g, z, h=.5, mat='limestone', n=8, size=.9, top='grass', leaf=('leaf_dark', 'leaf', 'blossom', 'leaf_gold')):
    """Raised bed with shrubs scattered inside."""
    area(m, g, z, z+h, mat, top, col=True, lip=mat)
    if m.lod > 1: return
    b = g.buffer(-.45); x0, y0, x1, y1 = b.bounds; k = 0
    for _ in range(n*12):
        x, y = m.r.uniform(x0, x1), m.r.uniform(y0, y1)
        if k < n and b.contains(Point(x, y)): shrub(m, x, y, z+h, size*m.r.uniform(.6, 1.2), m.r.choice(leaf), 5); k += 1
def ledge_plants(m, P, z, inset=.75, mat='leaf_dark', l=2.4, only=None):
    """Planting strip along a setback with trailing plants over the edge."""
    if m.lod > 1: return
    n = len(P)
    for i in range(n):
        if only is not None and i not in only: continue
        a, b = P[i], P[(i+1) % n]; L = math.hypot(b[0]-a[0], b[1]-a[1])
        if L < 2: continue
        with m.edge(a, b): planter(m, .5, L-.5, .12, .12+inset, z, .5, 'limestone', mat, .8, 1.0, col=False); hang(m, .5, L-.5, -.38, z+.3, l, mat, 1.4)

@building
def tower_spindle(m):
    """Hero tower. Octagonal shaft, petal corbels, garden deck r=26 with a launch tongue towards +y. Deck level exactly z=160."""
    n = 48 if m.lod == 0 else 24 if m.lod == 1 else 12
    B = chrect(46, 46, 9); m.band(B, [(1.6, 0), (1.6, .3), (1.1, .3), (1.1, .6), (.6, .6), (.6, .9), (0, .9), (0, 1.2)], 'limestone_dark'); m.poly([(*p, 1.2) for p in B], 'paving')
    P1 = chrect(40, 40, 9); curtain(m, P1, 1.2, 17, 7.9, 5.6, 'limestone', 'limestone', 1.4, .9, .3, 1.2, 1.0, feature=2); m.band(P1, CORN(16.6, 1.5, 1.6), 'limestone'); dentils(m, P1, 16.3, 1.0, .45, .5, 1.2); flatroof(m, P1, 18.2, 'paving')
    if m.lod < 2:
        for i in range(8):
            a, b = P1[i], P1[(i+1) % 8]; L = math.hypot(b[0]-a[0], b[1]-a[1])
            with m.edge(a, b):
                if L > 15: m.box(L/2-3.2, L/2+3.2, -2.6, .3, 1.2, 1.35, 'limestone_dark'); m.box(L/2-3.6, L/2+3.6, -2.8, 0, 7.2, 7.7, 'brass', .08); [m.box(L/2+s*1.45-1.25, L/2+s*1.45+1.25, .2, .5, 1.3, 6.4, 'glass') for s in (-1, 1)]; [m.lathe([(.32, 1.35), (.24, 1.7), (.22, 6.6), (.42, 7.2)], 12, 'patina', L/2+s*3.1, -2.3) for s in (-1, 1)]; m.box(L/2-2.6, L/2+2.6, -2.88, -2.8, 7.3, 7.6, 'sign_amber', skip='k')
    ledge_plants(m, P1, 18.2)
    S = [(chrect(31, 31, 8.2), 18.2, 62), (chrect(27, 27, 7), 62, 108), (chrect(23.4, 23.4, 6), 108, 150)]
    for k, (P, a, b) in enumerate(S):
        curtain(m, P, a, b, 3.7, 3.7, 'limestone', 'ceramic_white', .7, .55, .14, 1.0, .4, feature=6, fmat='patina', ribtop=1.6 if k < 2 else 0, sub='brass', u0=k*11)
        m.band(P, [(.05, b-1), (.45, b-.8), (.45, b), (-2.5, b)], 'limestone')
        if k < 2: ledge_plants(m, P, b, .7, 'leaf' if k else 'leaf_dark', 3.5)
        for i in range(8):   # brass corner blades, stepping in with the shaft
            if m.lod == 2: break
            q = P[i]; r = math.hypot(*q); d = (q[0]/r, q[1]/r)
            with m.at((0, 0, 0), math.degrees(math.atan2(d[1], d[0]))): m.box(r-.2, r+.75, -.16, .16, a, b+2.6, 'brass', .06)
    # petal corbels
    prof = [(11.9, 132), (12.6, 138), (14.2, 144), (17.2, 150), (21.5, 155), (25.4, 157.6)]
    m.lathe([(11.0, 140), (12.4, 146), (15.5, 151.5), (20, 155.6), (25.2, 157.7)], n, 'ceramic_white')
    if m.lod < 2:
        for i in range(16):
            with m.at((0, 0, 0), 360*(i+.5)/16):
                w = .34; o = [(r+.55, z-.35) for r, z in prof]; inn = [(10.5, 134), (11.2, 140), (12.6, 146), (15.7, 151.5), (20.2, 155.6), (25.4, 157.7)]
                m.sheet([[(r, -w, z) for r, z in o], [(r, w, z) for r, z in o]], 'brass'); m.sheet([[(r, -w, z) for r, z in inn], [(r, -w, z) for r, z in o]], 'limestone'); m.sheet([[(r, w, z) for r, z in o], [(r, w, z) for r, z in inn]], 'limestone')
        for r, z in ((13.2, 147.4), (17.6, 153.4)): m.lathe([(r, z-.3), (r+.35, z), (r, z+.3)], n, 'brass')
    # deck
    ch = 4.6; lx = lambda R: math.sqrt(R*R-ch*ch); tong = sbox(-ch, 20, ch, 38); D = unary_union([disc(26, n), tong]); De = list(shapely.geometry.polygon.orient(D, 1).exterior.coords)[:-1]
    m.lathe([(25.2, 157.7), (26.4, 157.9), (26.4, 158.3), (26.1, 158.4), (26.1, 158.9), (26.4, 159.0), (26.4, 159.5), (26, 159.5)], n, 'limestone'); m.lathe([(26.12, 158.45), (26.12, 158.85)], n, 'lamp_warm')
    lawnL = sector(12.5, 21.5, 125, 205, 14); lawnR = sector(12.5, 21.5, -25, 55, 14); pool = sector(12.5, 20.5, 225, 262, 10); wood = sector(11, 22.5, 268, 330, 12); ax = sbox(-3, 7, 3, 25)
    ring = disc(24.6, n).difference(disc(23.4, n)); inlay = disc(11.2, n).difference(disc(10.4, n)); used = unary_union([lawnL, lawnR, pool, wood])
    base = D.difference(unary_union([used, ring, inlay, ax])) if m.lod == 0 else D.difference(used); m.flat(base.difference(sbox(-3.9, 25.2, 3.9, 37.6)) if m.lod == 0 else base, 160, 'paving')
    if m.lod == 0: ins = sbox(-3.9, 25.2, 3.9, 37.6); rb = unary_union([sbox(-3.9, y, 3.9, y+.12) for y in (25.2, 27.7, 30.2, 32.7, 35.2, 37.48)]+[sbox(x-.06, 25.2, x+.06, 37.6) for x in (-2.4, 2.4)]); m.flat(ins.difference(rb).difference(sbox(-2.4, 25, 2.4, 38)), 160, 'limestone'); m.flat(ins.intersection(sbox(-2.4, 25, 2.4, 38)).difference(rb), 160, 'wood'); m.flat(rb, 160, 'brass')
    if m.lod == 0: m.flat(unary_union([ring, inlay]).difference(unary_union([ax, wood])), 160, 'limestone'); m.flat(ax, 160, 'limestone_dark'); 
    m.flat(wood, 160, 'wood'); m.band(De, [(0, 159.5), (0, 160)], 'limestone')
    garden(m, lawnL, 160, .45, n=16, size=1.0); garden(m, lawnR, 160, .45, n=16, size=1.0); area(m, pool, 160, 160.5, 'limestone', 'water', col=True, lip='brass')
    m.box(-ch, ch, 24, 38, 158.9, 159.5, 'steel_dark', skip='t'); 
    if m.lod < 2:
        for s in (-1, 1): m.tube([(s*3.4, 37, 158.9), (s*3.4, 31, 156.6), (s*3.4, 23.5, 155.2)], .28, 'brass', 8); m.box(s*(ch-.35), s*(ch-.2), 25.5, 37.8, 160, 160.03, 'sign_teal', skip='b')
        for i in range(4): y = 28+i*2.5; m.raw([(-1.6, y, 160.02), (0, y+1.1, 160.02), (1.6, y, 160.02), (1.6, y+.35, 160.02), (0, y+1.45, 160.02), (-1.6, y+.35, 160.02)], [(0, 1, 4, 5), (1, 2, 3, 4)][::1], 'sign_teal') if 0 else m.raw([(-1.6, y, 160.02), (-1.6, y+.35, 160.02), (0, y+1.45, 160.02), (0, y+1.1, 160.02), (1.6, y+.35, 160.02), (1.6, y, 160.02)], [(0, 3, 2, 1), (3, 5, 4, 2)], 'sign_teal')
        m.box(-ch, ch, 37.8, 38.05, 159.4, 160.02, 'brass')
    a0 = math.degrees(math.asin(ch/25.7)); A = [rad(90+a0+(360-2*a0)*i/40) for i in range(41)]; rail(m, [(ch-.12, 37.6, 160), (ch-.12, 25.3, 160)][::-1] and [(-ch+.12, 37.6, 160), (-ch+.12, 25.2, 160)], 1.1, style='glass'); rail(m, [(ch-.12, 25.2, 160), (ch-.12, 37.6, 160)], 1.1, style='glass'); rail(m, [(25.7*math.cos(a), 25.7*math.sin(a), 160) for a in A], 1.1, style='glass')
    if m.lod == 0:
        for s in (-1, 1): m.cbox(s*(ch-.12), 37.7, 160, .3, .3, 1.35, 'brass', .05); m.cbox(s*(ch-.12), 37.7, 161.35, .22, .22, .2, 'sign_coral', .04)
    # crown house on the deck
    C1 = ngon(8.6, 16, a0=PI/16); C2 = ngon(6.4, 16, a0=PI/16); curtain(m, C1, 160, 177, 4.25, 3.4, 'limestone', 'ceramic_white', .6, .35, .12, .9, .4, feature=2, fmat='brass'); m.band(C1, CORN(176.6, 1.1, 1.1), 'limestone'); flatroof(m, C1, 177.5, 'paving')
    if m.lod < 2:
        for y, yw in ((8.5, 0), (-8.5, 180)):
            with m.at((0, 0, 160), yw): m.box(-1.9, 1.9, 8.2, 9.6, 3.4, 3.7, 'brass', .05); [m.cbox(s*1.7, 9.3, 0, .22, .22, 3.4, 'brass', .03, skip='bt') for s in (-1, 1)]; [m.box(s*.8-.75, s*.8+.75, 8.45, 8.75, .02, 3.1, 'glass') for s in (-1, 1)]; m.box(-1.6, 1.6, 9.6, 9.66, 3.45, 3.65, 'sign_teal')
    curtain(m, C2, 177.5, 191, 3.4, 2.5, 'limestone', 'patina', .45, .4, .1, .8, .3, ribtop=1.2); m.band(C2, CORN(190.6, .7, .8), 'brass'); k = 24 if m.lod == 0 else 10
    m.lathe([(5.4, 191.2), (5.4, 196.5)], k, 'facade'); m.lathe([(5.5, 191.2), (6.1, 191.3), (6.1, 192), (5.5, 192.1)], k, 'patina'); m.lathe([(5.4, 196.3), (6.3, 196.6), (6.3, 197.1), (5.2, 197.4), (4.3, 199.4), (2.6, 201.6), (1.5, 203), (1.3, 206), (.9, 206.6), (.5, 214), (.12, 222), (0, 222)], k, 'patina')
    if m.lod < 2:
        for i in range(12): a = 2*PI*i/12; m.tube([(5.6*math.cos(a), 5.6*math.sin(a), 191.4), (5.6*math.cos(a), 5.6*math.sin(a), 196.6)], .16, 'brass', 6)
        for z, r in ((204, 2.1), (208.5, 1.5), (212.5, 1.0)): m.lathe([(r-.14, z), (r, z-.12), (r+.14, z), (r, z+.12), (r-.14, z)], k, 'brass'); [m.tube([(0, 0, z), (r*math.cos(a), r*math.sin(a), z)], .05, 'brass', 4) for a in (0, PI/2, PI, 1.5*PI)]
        m.lathe([(0, 221.6), (.3, 222), (0, 222.5)], 8, 'sign_coral')
    if m.c:
        c = m.c; c.prism(B, 0, 1.2, 'c'); c.prism(P1, 1.2, 18.2, 'c'); [c.prism(P, a, b, 'c') for P, a, b in S]; c.prism(ngon(11, 8), 140, 151, 'c'); c.prism(ngon(12, 12), 150, 159.4, 'c', top=False, P1=ngon(26, 12)); c.band(De, [(0, 159.2), (0, 160)], 'c'); c.flat(D, 160, 'c'); c.box(-ch, ch, 22, 38, 159, 159.95, 'c'); c.prism(C1, 160, 177.5, 'c'); c.prism(C2, 177.5, 191.5, 'c'); c.prism(ngon(6, 8), 191.5, 197.4, 'c'); c.prism(ngon(1.4, 6), 197, 214, 'c')
        m.sock += [('launch_edge', (0, 38, 160)), ('deck', (0, 14, 160))]

@building
def tower_sail(m):
    """Lens plan with terraces that climb like a sail, ceramic spine and brass rigging. 42 x 18 m, 152 m."""
    N = 16 if m.lod == 0 else 8 if m.lod == 1 else 5; f = lambda x: 1.2+7.6*max(0, 1-(x/21)**2)**.8
    def lens(xr): X = [-21+(xr+21)*i/N for i in range(N+1)]; return [(x, -f(x)) for x in X]+[(x, f(x)) for x in X[::-1]]
    T = [(21, 0, 30), (18, 30, 54), (14, 54, 78), (9, 78, 100), (3, 100, 120), (-5, 120, 138)]; ground(m, lens(21), h=1, z=0)
    for k, (xr, a, b) in enumerate(T):
        P = lens(xr); curtain(m, P, a, b, 3.75, 3.1, 'ceramic_white', 'ceramic_white', .38, .5, .4, .85, .45, feature=4, fmat='wood', sub=False, u0=k*17); m.band(P, [(.3, b-1.1), (.6, b-.9), (.6, b+.9), (.3, b+1), (-.3, b+1), (-.3, b)], 'ceramic_white'); flatroof(m, P, b, 'wood' if k < 5 else 'paving'); x2 = T[k+1][0] if k < 5 else -21
        if m.c: m.c.prism(P, a, b, 'c'); m.c.band(P, [(.5, b), (.5, b+1), (-.3, b+1), (-.3, b)], 'c')
        if k < 5:
            mid = (xr+x2)/2; w = f(xr)*.75; garden(m, sbox(xr-1.8, -w, xr-.6, w), b, .55, 'ceramic_white', 5, 1.0); garden(m, sbox(x2+.4, f(mid)-2.0, xr-2.2, f(mid)-.9), b, .5, 'ceramic_white', 3, .8)
            with m.edge((xr, -f(xr)), (xr, f(xr))): hang(m, 0, 2*f(xr), -.65, b+1, 4.5, 'leaf', 1.5)
    # spine
    n = 14 if m.lod == 0 else 6; Zs = [156*i/n for i in range(n+1)]; e = [(-21.5-2.6*math.sin(PI*min(1, z/156)*.95)**1.0-.6, z) for z in Zs]; inn = [(-19.5+(2.5*(z-138)/18 if z > 138 else 0)*-1, z) for z in Zs]
    for s in (-1, 1): G = [[(x, s*(.95-.5*z/156), z) for x, z in e], [(x, s*(.95-.5*z/156), z) for x, z in inn]]; m.sheet(G, 'ceramic_white', flip=s > 0)
    m.sheet([[(x, .95-.5*z/156, z) for x, z in e], [(x, -.95+.5*z/156, z) for x, z in e]], 'brass'); m.sheet([[(x, -.95+.5*z/156, z) for x, z in inn], [(x, .95-.5*z/156, z) for x, z in inn]], 'ceramic_white')
    # rigging: a bow from the masthead to the prow with stays to the terraces
    q = lambda t: ((1-t)**2*-20.5+2*t*(1-t)*11+t*t*22.6, 0, (1-t)**2*155+2*t*(1-t)*140+t*t*2.0)
    if m.lod < 2:
        for s in (-1, 1): m.tube([(x, s*(1.0+2.2*math.sin(PI*t)), z) for t in [i/20 for i in range(21)] for x, _, z in [q(t)]], .28, 'brass', 8)
        for i in range(1, 12):
            x, _, z = q(i/12.5); y = 1.0+2.2*math.sin(PI*i/12.5); m.tube([(x, -y, z), (x, y, z)], .12, 'brass', 5); zt = [b for xr, a, b in T if xr >= x-6]; 
            m.tube([(x, 0, z), (x-7, 0, (zt[-1] if zt else 30)+.2)], .05, 'steel', 4)
    m.cyl(-14, 0, 138, 141, 2.6, 'ceramic_white', 16, col=True); antenna(m, -14, 0, 141, 9); ac(m, -9, 1, 138); vent(m, -9, -1.8, 138)
    if m.c: m.c.box(-24, -19.6, -.9, .9, 0, 150, 'c')
    with m.edge((3, f(0)), (-3, f(0))):
        if m.lod < 2: m.box(-1, 7, -2.8, 0, 4.4, 4.9, 'brass', .08); m.box(-.7, 6.7, -2.88, -2.8, 4.5, 4.8, 'sign_teal', skip='k')

@building
def tower_lantern(m):
    """Octagonal limestone tower with giant arches, buttress finials and a glass lantern under a copper dome. d 32 m, 136 m."""
    A = PI/8; o = lambda r: ngon(r/math.cos(PI/8), 8, a0=A); T = [(15, 0, 46), (12.4, 46, 82), (9.8, 82, 104)]; ground(m, o(15.6), h=1.2)
    for k, (r, a, b) in enumerate(T):
        P = o(r); hz = b-11 if m.lod < 2 else b; w = 2*r*math.tan(PI/8); curtain(m, P, a, hz, 3.75, 2.9 if k < 2 else 2.7, 'limestone', 'patina' if k == 1 else 'limestone_dark', .6, .45, .12, 1.1, .4, feature=5, sub='brass' if k == 0 else True, u0=k*13)
        for i in range(8):
            p, q = P[i], P[(i+1) % 8]
            if m.lod < 2:
                with m.edge(p, q):
                    hw = w/2-1.4; seg = 14 if m.lod == 0 else 6; H = 11; zs = hz+H-1.6-hw*.8; opening(m, 0, w, hz, hz+H, w/2-hw, w/2+hw, hz+.05, zs+hw*.8, 1.0, 'limestone', hw*.8, 'limestone_dark', seg)
                    V = [(w/2-hw, 1.0, hz), (w/2+hw, 1.0, hz)]+[(w/2+hw*math.cos(PI*j/seg), 1.0, zs+hw*.8*math.sin(PI*j/seg)) for j in range(seg+1)]; m.raw(V, [range(len(V))], 'facade', [(p_[0]/3.5+i*5, (p_[2]-hz)/3.7) for p_ in V])
                    if m.lod == 0:
                        for t in (-.6, -.2, .2, .6): m.box(w/2+hw*t-.09, w/2+hw*t+.09, .75, 1.0, hz, zs+hw*.8*math.sqrt(1-t*t), 'brass', skip='bkt')
                        for z in (hz+3.6, hz+7.2): m.box(w/2-hw, w/2+hw, .6, 1.0, z-.25, z+.25, 'patina', skip='klr')
                        G = [[(w/2+R*math.cos(PI*j/seg), y_, zs+(R-hw+hw*.8)*math.sin(PI*j/seg)) for j in range(seg+1)] for R, y_ in ((hw, -.25), (hw+.45, -.25))]; m.sheet(G, 'brass'if 0 else 'limestone', flip=True); m.sheet([[(x, 0, z) for x, y_, z in G[1]], G[1]], 'limestone')
        m.band(P, CORN(b-.5, 1.0, 1.3), 'limestone'); dentils(m, P, b-.85, .55, .35, .32, .9); flatroof(m, P, b+.8, 'paving')
        if m.c: m.c.prism(P, a, b+.8, 'c')
        ledge_plants(m, P, b+.8, .7, 'leaf' if k else 'leaf_dark', 2.6)
        for p in P:
            R = math.hypot(*p); d = math.degrees(math.atan2(p[1], p[0]))
            with m.at((0, 0, 0), d):
                m.box(R-.7, R+.75, -.75, .75, a, b+1.6, 'limestone', .12, skip='b')
                if m.lod < 2: m.box(R+.75, R+.85, -.2, .2, a+3, b-1, 'brass', skip='l'); m.lathe([(.85, b+1.6), (.85, b+1.9), (.45, b+2.3), (.65, b+3.1), (.3, b+4.1), (.12, b+5.6), (0, b+5.7)], 10 if m.lod == 0 else 5, 'patina', R, 0)
    k = 32 if m.lod == 0 else 12; m.lathe([(7.4, 104.8), (7.4, 116)], k, 'facade'); m.lathe([(7.4, 104.8), (8.0, 104.8), (8.0, 106), (7.5, 106.3)], k, 'limestone')
    if m.lod < 2:
        for i in range(16): a = 2*PI*i/16; x, y = 7.7*math.cos(a), 7.7*math.sin(a); m.lathe([(.34, 106), (.24, 106.5), (.22, 114.6), (.4, 115.4)], 8 if m.lod == 0 else 4, 'limestone', x, y)
        for z in (109.4, 112.8): m.lathe([(7.4, z), (7.65, z), (7.65, z+.25), (7.4, z+.25)], k, 'brass')
    m.lathe([(7.4, 115.4), (8.6, 115.7), (8.6, 116.5), (7.6, 116.8), (7.2, 118.8), (6.2, 121.2), (4.6, 123.2), (2.5, 124.6), (1.7, 125), (1.7, 127.6), (2.1, 128), (1.2, 129.2), (.35, 131), (.08, 138), (0, 138)], k, 'patina')
    if m.lod == 0:
        for i in range(16): a = 2*PI*(i+.5)/16; m.tube([(r*math.cos(a), r*math.sin(a), z) for r, z in ((7.7, 116.8), (7.3, 118.8), (6.3, 121.25), (4.65, 123.3), (2.5, 124.7))], .12, 'brass', 5)
    if m.c: m.c.prism(ngon(8, 10), 104.8, 118, 'c'); m.c.prism(ngon(7, 10), 118, 124, 'c', P1=ngon(2.5, 10))

@building
def tower_ziggurat(m):
    """Grand stepped skyscraper with a sky-ship mast. 46 m base, 218 m."""
    def notch(w, c): a = w/2; b = a-c; return [(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)]
    T = [(46, 5, 0, 32), (37, 5, 32, 84), (29, 4, 84, 138), (21.5, 3.2, 138, 176)]; main = (0, 3, 6, 9)
    for k, (w, c, a, b) in enumerate(T):
        P = notch(w, c); curtain(m, P, a, b, 4 if k == 0 else 3.7, 4.0, 'limestone', 'limestone_dark' if k % 2 else 'patina', 1.0, .6, .1, 1.1, .5, edges=main, feature=7, ribtop=2.2, sub='brass', u0=k*19); curtain(m, P, a, b-3, 4 if k == 0 else 3.7, 5, 'limestone', 'limestone', 1.0, .25, .1, 1.7, .35, edges=[1, 2, 4, 5, 7, 8, 10, 11], sub=False, u0=k*7)
        m.band(P, [(0, b-3), (.35, b-2.8), (.35, b+1), (-.4, b+1), (-.4, b)], 'limestone'); flatroof(m, P, b, 'paving')
        if m.lod < 2:
            for e in main:
                p, q = P[e], P[(e+1) % 12]; L = math.hypot(q[0]-p[0], q[1]-p[1])
                with m.edge(p, q):   # stepped central crest on each face
                    for j, (hw, h, d) in enumerate(((L*.30, 3.6, .8), (L*.2, 5.6, .95), (L*.1, 8.0, 1.1))): m.box(L/2-hw, L/2+hw, -d, .5, b-6+j*.8, b+h, 'limestone', .1, skip='b')
                    m.box(L/2-.5, L/2+.5, -1.35, -.9, b-9, b+9.2, 'brass', .08)
                    for s in (-1, 1): m.box(L/2+s*L*.15-.2, L/2+s*L*.15+.2, -1.1, -.8, b-7, b+5, 'brass', .05)
        if m.c: m.c.prism(P, a, b, 'c'); m.c.band(P, [(.3, b), (.3, b+1), (-.4, b+1), (-.4, b)], 'c')
        if k < 3:
            for i in (1, 4, 7, 10):
                q = P[i]; s = (1 if q[0] > 0 else -1, 1 if q[1] > 0 else -1); garden(m, sbox(*sorted((s[0]*(w/2-c-2.6), s[0]*(w/2-c-.7))), *sorted((s[1]*(w/2-c-2.6), s[1]*(w/2-.9)))) if 0 else Polygon(rect(1.8, 1.8, s[0]*(w/2-c-1.6), s[1]*(w/2-1.7))), b, .6, 'limestone', 3, 1.4)
    if m.lod < 2:   # entrances
        for e in main:
            P = notch(46, 5); p, q = P[e], P[(e+1) % 12]; L = 36
            with m.edge(p, q): opening(m, L/2-6.5, L/2+6.5, 0, 13, L/2-3.2, L/2+3.2, .1, 10, .45, 'limestone', 3.2, 'brass', 10); m.box(L/2-6.5, L/2+6.5, -.95, -.0, 0, 13, 'limestone', skip='kfb'); 
        for e in main:
            P = notch(46, 5); p, q = P[e], P[(e+1) % 12]; L = 36
            with m.edge(p, q), m.at((0, -.95, 0)): opening(m, L/2-6.5, L/2+6.5, 0, 13, L/2-3.2, L/2+3.2, .1, 10, .9, 'limestone', 3.2, 'brass', 12 if m.lod == 0 else 6); m.arcs(L/2, 6.8, 3.2, 3.8, 0, 180, 12, -.2, 0, 'brass', inner=False); m.box(L/2-4.5, L/2+4.5, -2.4, 0, 4.6, 5.0, 'patina', .06); m.box(L/2-4.2, L/2+4.2, -2.5, -2.4, 4.68, 4.92, 'sign_amber', skip='k')
    # crown
    k = 8; z = 176; W = 9
    for w, h in ((15, 8), (11.5, 7), (8, 6)):
        P = chrect(w, w, w*.18); m.prism(P, z, z+h, 'limestone', topmat='paving', col=True); m.band(P, [(.0, z+h-.8), (.3, z+h-.6), (.3, z+h), (0, z+h+.02)], 'brass')
        if m.lod < 2:
            for i in range(8):
                p, q = P[i], P[(i+1) % 8]; L = math.hypot(q[0]-p[0], q[1]-p[1])
                if L > 4:
                    with m.edge(p, q):
                        for j in range(5): x = L*(j+.5)/5; m.box(x-L*.055, x+L*.055, -.05, 0, z+.8, z+h-1.4, 'lamp_warm' if j % 2 == 0 else 'facade', skip='k'); m.box(x-L*.1-.08, x-L*.1+.08, -.5, 0, z, z+h+.9, 'brass', skip='k')
        z += h
    n = 16 if m.lod == 0 else 6; m.lathe([(3.4, z), (3.4, z+1), (2.4, z+1.4), (2.0, z+7), (3.2, z+7.6), (3.2, z+8.2), (1.6, z+8.8), (1.0, z+14), (.15, z+22), (0, z+22)], n, 'patina')
    if m.lod < 2: m.lathe([(3.6, z+7.7), (3.9, z+7.9), (3.6, z+8.1)], n, 'lamp_warm'); [m.lathe([(r-.12, z+h), (r, z+h-.12), (r+.12, z+h), (r, z+h+.12), (r-.12, z+h)], n, 'brass') for r, h in ((2.0, 11), (1.5, 14), (1.1, 17))]; m.lathe([(0, z+21.7), (.35, z+22.1), (0, z+22.6)], 8, 'sign_coral')
    if m.c: m.c.prism(ngon(2.6, 6), z, z+9, 'c')
    tank(m, 11, -6, 138, 1.4, 3); ac(m, -11.5, 5, 138); ac(m, 14.5, 9, 84, 2.4, 1.6, 1.6); tank(m, -15, -11, 84, 1.6, 3)

@building
def tower_arbor(m):
    """Vertical garden: rippling ceramic terraces around a glass core. d 36 m, 101 m."""
    F = 24; fh = 4.0; n = 48 if m.lod == 0 else 20 if m.lod == 1 else 10; R = lambda a, f: 14.6+2.5*math.cos(3*a+f*.42)*(1-.25*f/F)-.10*f+.7*math.cos(5*a-f*.3); Pc = ngon(11.2, 24 if m.lod < 2 else 10); Z = 6+F*fh
    B = ngon(15.5, 32 if m.lod == 0 else 12); ground(m, B, h=.8); curtain(m, B, 0, 5.6, 5.6, 3, 'limestone', 'limestone', .5, .3, .15, 1.2, .5, u0=3, sub=False); curtain(m, Pc, 5.6, Z, fh, 2.9, 'ceramic_white', 'ceramic_white', .28, .2, .1, .5, .3, sub=False)
    for f in range(F+1):
        if m.lod == 2 and f % 4: continue
        z = 6+f*fh; th = .55; P = [(R(2*PI*i/n, f)*math.cos(2*PI*i/n), R(2*PI*i/n, f)*math.sin(2*PI*i/n)) for i in range(n)]
        m.band(P, [(-1.4, z-th-.25), (-.15, z-th), (.1, z-th*.6), (.1, z-.05), (0, z)] if m.lod == 0 else [(-.8, z-th), (0, z-th*.6), (0, z)], 'ceramic_white'); top = 'grass' if f == F else 'wood' if f % 2 else 'paving'; k = len(Pc) if m.lod < 2 else 10
        m.flat(Polygon(P).difference(Polygon(offset(Pc, -.3))) if f < F else Polygon(P), z, top)
        if m.lod < 2: m.poly([(*p, z-th-.25) for p in offset(P, -1.4)[::-1]], 'ceramic_white')
        if m.c: m.c.prism(P[::2], z-th, z, 'c', bot=True)
        if m.lod == 0: 
            Q = offset(P, -.18); m.band(Q, [(.03, z+1.0), (.03, z+1.07), (-.05, z+1.07), (-.05, z+1.0)], 'brass'); m.band(Q, [(0, z+.05), (0, z+.95)], 'glass_clear')
            if m.c: m.c.band(P[::2], [(0, z), (0, z+1.05), (-.05, z+1.05), (-.05, z)], 'c')
        elif m.lod == 1: m.band(P, [(-.1, z), (-.1, z+1)], 'glass_clear')
        if m.lod < 2 and f < F:
            for j in range(3):   # planting in the lobes
                a0 = (-f*.42+2*PI*j)/3
                for da in ((-.26, 0, .26) if m.lod == 0 else (0,)):
                    a = a0+da; r = R(a, f)-.75; shrub(m, r*math.cos(a), r*math.sin(a), z+.05, m.r.uniform(.9, 1.5), m.r.choice(['leaf_dark', 'leaf', 'leaf', 'blossom', 'leaf_gold']), 4)
                    if m.lod == 0: c = R(a, f)+.12; d = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-d[1], d[0], 0]); p = c*d+[0, 0, z+.25]; l = m.r.uniform(1.2, 2.4); m.raw([p-t, p+t, p+t+[0, 0, -l]+d*.05, p-t+[0, 0, -l]+d*.05], [(1, 0, 3, 2)], 'leaf_dark', [(0, 0), (1, 0), (1, 1), (0, 1)])
    if m.lod < 2:   # branching trunk columns
        for i in range(6): a = 2*PI*i/6+.3; m.tube([(r*math.cos(a+t), r*math.sin(a+t), z) for r, z, t in ((17.6, 0, 0), (15.6, 3, .02), (13.2, 6, .05), (12.0, 14, .1), (11.8, 40, .3), (11.8, 70, .5), (11.8, Z, .7))], .45, 'wood', 8, radii=[.75, .6, .5, .42, .36, .3, .22])
    zt = Z; garden(m, sector(5, 9.5, 20, 160, 12), zt, .5, 'ceramic_white', 14, 1.4); garden(m, sector(6, 10, 210, 320, 12), zt, .5, 'ceramic_white', 10, 1.2); m.cyl(0, 0, zt, zt+3.2, 2.8, 'ceramic_white', 20, col=True); m.lathe([(3.4, zt+3.1), (3.4, zt+3.35), (0, zt+4.1)], 20 if m.lod == 0 else 8, 'patina'); antenna(m, 0, 0, zt+4, 5)
    if m.c: m.c.prism(B, 0, 5.6, 'c'); m.c.prism(Pc[::2], 5.6, Z, 'c')

@building
def tower_gate(m):
    """Twin slabs tied by a garden bridge and a crowning beam, open between z=5 and 40. 46 x 24 m, 104 m."""
    for s, Ht in ((-1, 92), (1, 104)):
        P = chrect(14, 24, 1.6, s*16, 0); ground(m, P, h=1); curtain(m, P, 0, 6, 6, 4.4, 'limestone_dark', 'limestone_dark', .8, .4, .2, 1.2, .5, sub=False); m.band(P, CORN(5.7, .7, .7), 'limestone')
        curtain(m, P, 6.4, Ht, 3.7, 3.6, 'plaster_ochre' if s < 0 else 'limestone', 'copper' if s < 0 else 'patina', .75, .5, .12, 1.15, .45, feature=5, sub='brass', u0=s*20+30, ribtop=1.8); m.band(P, [(.1, Ht-1), (.4, Ht-.8), (.4, Ht), (-1, Ht)], 'limestone'); flatroof(m, P, Ht, 'paving'); parapet(m, offset(P, -.3), Ht, 1.0)
        if m.c: m.c.prism(P, 0, Ht, 'c')
        if m.lod < 2:
            with m.edge(P[1], P[2]) if s > 0 else m.edge(P[5], P[6]):   # climbing gardens on the outer faces
                for z in (18, 33, 48, 63, 78): planter(m, .3, 2.0, -.9, -.05, z, .5, 'limestone'); hang(m, 0, 2.3, -.85, z+.4, 6)
            with m.edge(P[4], P[5]):
                L = math.hypot(P[5][0]-P[4][0], P[5][1]-P[4][1])
                for j, z in enumerate((21.2, 36, 50.8, 65.6, 80.4)): balcony(m, 1, L-1, z, 1.5, {**STY, 'rail': 'brass'})
        bulkhead(m, s*17, -7, Ht, 4, 3, 2.8, 'limestone'); tank(m, s*14, 6, Ht); planter(m, s*21-.5 if s > 0 else -21.5, s*21+.5 if s > 0 else -20.5, -6, 6, Ht); solar(m, s*18, 2, Ht, 4, 2); solar(m, s*18, 5, Ht, 4, 2)
    # garden bridge at 40 m
    a = 9.05; m.box(-a, a, -6, 6, 39.0, 40, 'limestone', .1, col=True); m.box(-a, a, -5.8, 5.8, 40, 40.02, 'wood', skip='b'); n = 14 if m.lod == 0 else 6
    for y in (-6, 6):   # parabolic arch below
        A = [(-a+2*a*i/n, 33+6*(1-(2*i/n-1)**2)) for i in range(n+1)]; [m.sheet([[(x, y-.35, z+.05*f) for x, z in A], [(x, y+.35, z+.05*f) for x, z in A]], 'patina', flip=bool(f)) for f in (0, 1)] if m.lod < 2 else None
        if m.lod == 0: m.tube([(x, y, z) for x, z in A], .4, 'patina', 6); [m.tube([(x, y, z), (x, y, 39)], .14, 'brass', 5) for x, z in A[1:-1:2]]
    rail(m, [(-a, 5.85, 40), (a, 5.85, 40)], 1.1, style='glass'); rail(m, [(a, -5.85, 40), (-a, -5.85, 40)], 1.1, style='glass'); garden(m, sbox(-7, 3.0, 7, 4.8), 40, .5, n=8, size=1.1); garden(m, sbox(-7, -4.8, 7, -3.0), 40, .5, n=8, size=1.1)
    with m.edge((a, 6), (-a, 6)): hang(m, .4, 2*a-.4, 0, 39.9, 4, 'leaf', 1.6)
    with m.edge((-a, -6), (a, -6)): hang(m, .4, 2*a-.4, 0, 39.9, 4, 'leaf_dark', 1.6)
    # crowning beam with penthouse glazing
    B = rect(18.2, 13); curtain(m, B, 80, 88, 4, 4.5, 'limestone', 'brass', .7, .5, .2, 1, .4, edges=(0, 2), sub='brass'); m.box(-a, a, -6.9, 6.9, 79, 80, 'limestone', .1); m.box(-a, a, -6.9, 6.9, 88, 89, 'limestone', .1, col=True); flatroof(m, B, 89.02, 'wood'); rail(m, [(-a, 6.7, 89), (a, 6.7, 89)], 1.1, style='glass'); rail(m, [(a, -6.7, 89), (-a, -6.7, 89)], 1.1, style='glass'); planter(m, -6, 6, -.6, .6, 89, leaf='leaf')
    if m.c: m.c.box(-a, a, -6.8, 6.8, 79, 88.5, 'c')
TOWERS = ['tower_spindle', 'tower_sail', 'tower_lantern', 'tower_ziggurat', 'tower_arbor', 'tower_gate']
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'prev': lineup(a[2:], a[1], gap=16)
    else:
        for n in a or TOWERS: nx.reset(); make(n, REG[n], dist=3)
