"""Town houses and mid-rise blocks."""
from city_lib import *

def door_steps(m, x, y): m.box(x-1.2, x+1.2, y, y+.9, 0, .16, 'limestone_dark', .02, skip='b')
def ground(m, P, z=.0, h=.5, mat='limestone_dark'): m.band(P, [(.1, z), (.1, z+h*.8), (.0, z+h)], mat)
def mansard(m, P, z, h, ins, mat='patina', top=None):
    """Steep roof with a flat walkable top."""
    Q = offset(P, -ins); n = len(P)
    for i in range(n):
        a, b, c, d = P[i], P[(i+1) % n], Q[(i+1) % n], Q[i]; L = math.hypot(b[0]-a[0], b[1]-a[1]); sl = math.hypot(h, ins)
        m.raw([(*a, z), (*b, z), (*c, z+h), (*d, z+h)], [(0, 1, 2, 3)], mat, [(0, 0), (L, 0), (L-ins, sl), (ins, sl)])
        if mat != 'terracotta' and m.lod == 0:
            with m.edge(a, b):
                k = int(L/.9)
                for j in range(1, k): x = L*j/k; t = min(1, x/ins if x < L/2 else (L-x)/ins); m.raw([(x-.02, 0, z), (x+.02, 0, z), (x, -.05, z+.03), (x-.02, ins*t, z+h*t), (x+.02, ins*t, z+h*t), (x, ins*t-.05, z+h*t+.03)], [(0, 2, 5, 3), (2, 1, 4, 5)], mat)
    if m.c: m.c.raw([(*p, z) for p in P]+[(*p, z+h) for p in Q], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n, 2*n))], 'c')
    flatroof(m, Q, z+h, top or 'concrete'); return Q
def dormer(m, x, y, z, w=1.5, h=1.7, d=1.6, trim='limestone', roof='patina', yaw=0):
    """Dormer looking towards +y at (x,y)."""
    with m.at((x, y, z), yaw), m.edge((w/2, 0), (-w/2, 0)):
        if m.lod == 0: opening(m, 0, w, 0, h, .22, w-.22, .25, h-.2, .15, trim, .5); pane(m, .22, w-.22, .25, h-.2, .15, 3, 3); bars(m, .22, w-.22, .25, h-.65, .09, .06, 'wood', 2, ())
        else: m.q(0, w, 0, h, 0, trim); pane(m, .25, w-.25, .3, h-.3, -.03, 3, 3)
        m.raw([(0, 0, 0), (0, 0, h), (0, d, h)], [(0, 1, 2)], trim); m.raw([(w, 0, 0), (w, d, h), (w, 0, h)], [(0, 1, 2)], trim); k = 6; A = [(w/2-(w/2+.12)*math.cos(PI*i/k), h+(.42)*math.sin(PI*i/k)) for i in range(k+1)]
        m.sheet([[(a, -.15, b) for a, b in A], [(a, d+.5, b) for a, b in A]], roof, flip=True); m.poly([(a, -.15, b) for a, b in A[::-1]], trim)
        m.raw([(-.12, -.15, h), (w+.12, -.15, h), (w+.12, 0, h), (-.12, 0, h)], [(3, 2, 1, 0)], trim)
def chimney(m, x, y, z, h=1.8):
    m.cbox(x, y, z-1.5, .9, .6, h+1.5, 'limestone_dark', .03, skip='b', col=True); m.cbox(x, y, z+h, 1.05, .75, .14, 'limestone', .03)
    if m.lod == 0:
        for d in (-.2, .2): m.lathe([(.11, z+h+.14), (.14, z+h+.5), (.10, z+h+.5)], 8, 'terracotta', x+d, y)

@building
def house_a(m):
    """Bakery house: ochre, mansard with dormers, striped awning. 12 x 12 m."""
    W, D = 12, 12; P = rect(W, D); hs = [4.4, 3.3, 3.3, 3.1]; Z = sum(hs); S = dict(wall='plaster_ochre', frame='wood_light')
    kf = lambda k, i, n: ('s' if i != 1 else 'e') if k == 0 else 'd' if (k == 1 or (k == 2 and i == 1)) else 'a' if k == 3 else 'w'
    facade(m, P[2], P[3], 0, hs, S, 3, kf, bal=lambda k, i, n: (k == 1 and i in (0, 3)) or (k == 2 and i == 1)); facade(m, P[0], P[1], 0, hs, S, 3, lambda k, i, n: 'e' if k == 0 and i == 1 else 'w')
    for e in (1, 3): facade(m, P[e], P[(e+1) % 4], 0, hs, S, 4, lambda k, i, n: 'w' if i != 1 else 'b', u0=e*7)
    ground(m, P); m.band(P, STRING(4.15), 'limestone'); m.band(P, STRING(Z-3.2, .1, .2), 'limestone'); m.band(P, CORN(Z-.3), 'limestone'); dentils(m, P, Z-.42)
    Q = mansard(m, offset(P, -.2), Z+.45, 2.9, 1.5, 'terracotta'); 
    for x in (-3.2, 0, 3.2): dormer(m, x, D/2-.55, Z+.55)
    for x in (-2.5, 2.5): dormer(m, x, -D/2+.55, Z+.55, yaw=180)
    zt = Z+3.35; rail(m, [(*p, zt) for p in offset(Q, -.1)], .9, closed=True); chimney(m, -4, -1.5, zt); chimney(m, 4, 1, zt); ac(m, 1.5, -2.5, zt); vent(m, -1.5, 2, zt); planter(m, -1.5, 2.2, 3.1, 3.8, zt, .4, 'terracotta')
    with m.edge(P[2], P[3]):
        awning(m, .2, 2.95, 3.75); awning(m, 6.1, 11.8, 3.75); signboard(m, 6.6, 11.4, 3.62, .5, 'wood', 'sign_amber', 3); m.box(12.2-.2, 12.2-.12, -1.1, 0, 3.0, 3.06, 'brass')
        m.arcs(11.95, 2.55, .25, .42, 0, 360, 14, -.75, -.68, 'sign_coral', back=True)
    if m.c: m.c.prism(P, 0, Z+.4, 'c')
@building
def house_b(m):
    """Slim canal house: stepped deco gable in white ceramic and teal, bay window. 9 x 13 m."""
    W, D = 9, 13; P = rect(W, D); hs = [4.2, 3.3, 3.3]; Z = sum(hs); S = dict(wall='plaster_white', trim='ceramic_teal', frame='wood', rail='brass')
    facade(m, P[2], P[3], 0, hs, S, 3, lambda k, i, n: 'e' if (k, i) == (0, 2) else 's' if k == 0 else 'b' if i == 1 else 'd', bal=lambda k, i, n: k == 1 and i != 1); facade(m, P[0], P[1], 0, hs, S, 3, lambda k, i, n: 'w')
    for e in (1, 3): facade(m, P[e], P[(e+1) % 4], 0, hs, S, 4.33, lambda k, i, n: 'w' if (k+i) % 2 == 0 else 'b')
    ground(m, P); m.band(P, STRING(3.95), 'ceramic_teal')
    # projecting half round bay
    z0, z1 = 4.4, 10.4; n = 6; B = [(1.35*math.cos(PI*i/n), D/2+1.05*math.sin(PI*i/n)) for i in range(n+1)]
    if m.lod < 2:
        for z, h in ((z0, .9), (z0+3.0, .9), (z1-.5, .7)): m.band(B, [(.05, z), (.05, z+h)], 'ceramic_teal', False); m.band(B, [(.05, z+h), (.14, z+h), (.14, z+h+.08), (-.1, z+h+.08)], 'brass', False)
        for i in range(n): a, b = B[i], B[i+1]; m.raw([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2, 3)], 'facade', [(i*.18, 0), (i*.18+.18, 0), (i*.18+.18, 1.8), (i*.18, 1.8)]); (m.lod == 0 and m.tube([(*a, z0), (*a, z1)], .05, 'brass', 4))
        m.raw([(0, D/2, z0-1.1)]+[(*b, z0) for b in B], [(0, i+2, i+1) for i in range(n)], 'ceramic_teal'); m.raw([(0, D/2, z1+1.0)]+[(*b, z1+.28) for b in B], [(0, i+1, i+2) for i in range(n)], 'patina')
        if m.c: m.c.prism(B, z0, z1+.4, 'c', bot=True)
    # stepped gables hiding a terracotta roof with a ridge deck
    st = [(4.5, 1.2), (3.6, 1.1), (2.6, 1.0), (1.6, .9)]
    for sg in (1, -1):
        z = Z
        with m.at((0, 0, 0), 0 if sg > 0 else 180):
            for w, h in st: m.box(-w, w, D/2-.4, D/2+.06, z, z+h, 'plaster_white', col=True); m.box(-w-.08, w+.08, D/2-.48, D/2+.14, z+h, z+h+.14, 'ceramic_teal', .03); z += h+.0
            if m.lod < 2: m.arcs(0, Z+1.5, .5, .72, 0, 360, 16, D/2+.06, D/2+.06, 'brass', inner=False, outer=False) if 0 else None
            with m.edge((4.5, D/2), (-4.5, D/2)):
                if m.lod == 0: m.arcs(4.5, Z+1.7, .62, .85, 0, 360, 18, -.14, -.05, 'brass')
                if m.lod < 2: m.raw([(4.5+.62*math.cos(2*PI*i/18), -.08, Z+1.7+.62*math.sin(2*PI*i/18)) for i in range(18)], [range(18)], 'facade', [(.5+.2*math.cos(2*PI*i/18), .5+.2*math.sin(2*PI*i/18)) for i in range(18)])
            for x in (-1.2, 1.2): m.cbox(x, D/2-.17, z, .3, .3, .7, 'brass', .04) if m.lod < 2 else None
    h = 3.2; zr = Z+.0
    for s_ in (-1, 1):
        V = [(s_*4.7, -D/2+.3, zr-.15), (s_*4.7, D/2-.3, zr-.15), (s_*1.1, D/2-.3, zr+h), (s_*1.1, -D/2+.3, zr+h)]; uv = [(0, 0), (D, 0), (D, 4.8), (0, 4.8)]; m.raw(V if s_ > 0 else V[::-1], [(0, 1, 2, 3)], 'terracotta', uv if s_ > 0 else uv[::-1])
        if m.lod == 0: m.tube([(s_*4.75, -D/2+.3, zr-.12), (s_*4.75, D/2-.3, zr-.12)], .09, 'copper', 6)
        if m.c: m.c.raw(V if s_ > 0 else V[::-1], [(0, 1, 2, 3)], 'c')
    m.box(-1.1, 1.1, -D/2+.3, D/2-.3, zr+h-.1, zr+h, 'wood', col=True, skip='b'); rail(m, [(-1.05, -D/2+.5, zr+h), (-1.05, D/2-.5, zr+h)], .9); rail(m, [(1.05, D/2-.5, zr+h), (1.05, -D/2+.5, zr+h)], .9)
    with m.edge(P[2], P[3]): awning(m, .3, 5.8, 3.6, 1.3, .45, 'fabric_teal'); signboard(m, .5, 5.6, 3.5, .42, 'ceramic_teal', 'sign_white', 9)
    if m.c: m.c.prism(P, 0, Z, 'c')
@building
def house_c(m):
    """Corner cafe with a round turret and copper bell roof. 15 x 15 m, faces +y and +x."""
    W = 15; r = 3.6; P0 = rect(W, W); hs = [4.6, 3.4, 3.4, 3.4]; Z = sum(hs); c = W/2-r; n = 12 if m.lod == 0 else 6; cor = [(c+r*math.cos(rad(-0+90*i/n)), c+r*math.sin(rad(90*i/n))) for i in range(n+1)]; P = [(-W/2, -W/2), (W/2, -W/2)]+cor+[(-W/2, W/2)]; S = dict(wall='limestone', trim='limestone_dark', frame='patina', rail='patina')
    N = len(P); front = lambda k, i, n: 's' if k == 0 else 'd' if (i+k) % 2 == 0 else 'w'
    facade(m, P[0], P[1], 0, hs, S, 3.75, lambda k, i, n: 'e' if (k, i) == (0, 1) else 'w'); facade(m, P[1], P[2], 0, hs, S, 3.6, front, bal=lambda k, i, n: k and (i+k) % 2 == 0); facade(m, P[-2], P[-1], 0, hs, S, 3.6, front, bal=lambda k, i, n: k and (i+k) % 2 == 0, u0=9); facade(m, P[-1], P[0], 0, hs, S, 3.75, lambda k, i, n: 'w' if i % 2 else 'b')
    # glazed corner drum
    T = cor; zt = Z+4.2
    for i in range(n):
        a, b = T[i], T[i+1]; u = i*.5*12/n
        m.raw([(*a, 0), (*b, 0), (*b, Z), (*a, Z)], [(0, 1, 2, 3)], 'facade', [(u/2, 0), (u/2+.25*12/n, 0), (u/2+.25*12/n, 4), (u/2, 4)])
    full = ngon(r+.0, 24 if m.lod == 0 else 10, c, c)
    z = 0
    for k, h in enumerate(hs):
        m.band(T, [(.0, z+(.0 if k else 0)), (.12, z), (.12, z+(.9 if k else .5)), (0, z+(.9 if k else .5))], 'limestone', False); m.band(T, [(0, z+h-.75), (.16, z+h-.7), (.16, z+h-.05), (0, z+h)], 'limestone' if k else 'brass', False); z += h
    if m.lod == 0:
        for i in range(0, n+1, 2): a = T[i]; m.cyl(*a, 0, Z, .16, 'limestone', 6, top=False)
    m.band(full, [(-.02, Z+.5), (-.02, zt)], 'facade' if m.lod else 'limestone'); 
    if m.lod < 2:
        k = len(full)
        for i in range(0, k, 2 if m.lod == 0 else 5):
            a, b = full[i], full[(i+1) % k]
            with m.edge(a, b): L = math.hypot(b[0]-a[0], b[1]-a[1]); m.box(.1, L-.1, -.04, .0, Z+1.3, zt-.6, 'facade', skip='k')
    m.lathe([(r+.05, zt-.35), (r+.5, zt-.1), (r+.5, zt+.1), (r+.1, zt+.25), (r*.86, zt+1.0), (r*.62, zt+2.1), (r*.33, zt+3.0), (r*.2, zt+3.5), (r*.22, zt+4.3), (r*.1, zt+4.6), (.05, zt+6.4), (0, zt+6.5)], 24 if m.lod == 0 else 8, 'patina', c, c); m.lathe([(r*.24, zt+3.6), (r*.27, zt+3.7), (r*.24, zt+3.8)], 12, 'brass', c, c) if m.lod == 0 else None
    ground(m, P); m.band(P, STRING(4.3), 'limestone'); m.band(P, CORN(Z-.35, .6, .85), 'limestone'); dentils(m, [P[0], P[1], P[2], cor[-1], P[-1]][:3]+[P[-2], P[-1]], Z-.5) if 0 else None
    parapet(m, P, Z+.5, .9); flatroof(m, P, Z+.5, 'paving'); planter(m, -6.8, -6, -6, 3, Z+.5); planter(m, -4, 2.5, 6.1, 6.9, Z+.5, leaf='leaf'); bulkhead(m, -3.5, -5, Z+.5, wall='limestone'); skylight(m, 1.5, 0, Z+.5); ac(m, 4.5, -5, Z+.5); vent(m, 2.5, -4.5, Z+.5)
    with m.edge(P[-2], P[-1]): awning(m, .3, 10.8, 3.95, 1.8, .6, 'fabric_teal')
    with m.edge(P[1], P[2]): awning(m, .4, 11, 3.95, 1.8, .6, 'fabric_teal')
    if m.c: m.c.prism(P, 0, Z+.5, 'c'); m.c.prism(ngon(r, 10, c, c), Z+.5, zt+1, 'c'); m.c.prism(ngon(r*.7, 8, c, c), zt+1, zt+3, 'c')
@building
def house_d(m):
    """Rose villa in two volumes: arcade ground floor, pergola roof garden. 15 x 12 m."""
    P = rect(15, 12); A = rect(8, 12, -3.5, 0); B = rect(7, 12, 4, 0); h1 = [4.2, 3.3, 3.3, 3.3]; h2 = [4.2, 3.3]; S = dict(wall='plaster_rose', frame='wood_light'); S2 = dict(wall='plaster_white', frame='wood_light')
    Z1, Z2 = sum(h1), sum(h2)
    facade(m, A[2], A[3], 0, h1, S, 2.7, lambda k, i, n: 's' if k == 0 and i != 1 else 'e' if k == 0 else 'a' if k == 3 else 'd' if i == 1 else 'w', bal=lambda k, i, n: k in (1, 2) and i == 1); facade(m, A[0], A[1], 0, h1, S, 2.7); facade(m, A[3], A[0], 0, h1, S, 4, lambda k, i, n: 'w' if i != 1 else 'b'); facade(m, A[1], A[2], Z2, h1[2:], S, 4, u0=5)
    facade(m, B[2], B[3], 0, h2, S2, 3.5, lambda k, i, n: 's' if k == 0 else 'a'); facade(m, B[0], B[1], 0, h2, S2, 3.5, lambda k, i, n: 'e' if (k, i) == (0, 0) else 'w'); facade(m, B[1], B[2], 0, h2, S2, 4, lambda k, i, n: 's' if k == 0 and i == 2 else 'w', u0=11)
    ground(m, P); m.band(P, STRING(3.95), 'limestone'); m.band(A, CORN(Z1-.3, .5, .7), 'limestone'); dentils(m, A, Z1-.45); 
    parapet(m, A, Z1+.4, .9, 'plaster_rose'); flatroof(m, A, Z1+.4, 'paving'); parapet(m, B, Z2, 1, 'plaster_white'); flatroof(m, B, Z2+.03, 'wood')
    # pergola on the lower roof
    if m.lod < 2:
        for x in (1.3, 6.9):
            for y in (-1, 4.6): m.cbox(x, y, Z2, .2, .2, 2.7, 'wood', .02, skip='bt', col=True)
        for y in (-1, 4.6): m.box(.9, 7.2, y-.08, y+.08, Z2+2.7, Z2+2.9, 'wood')
        for i in range(12 if m.lod == 0 else 5): y = -1.4+6.4*i/(11 if m.lod == 0 else 4); 0
        for i in range(11): x = 1+6.1*i/10; m.box(x-.04, x+.04, -1.5, 5.1, Z2+2.9, Z2+3.02, 'wood', skip='b')
        for i in range(9): card(m, (m.r.uniform(1.4, 6.8), m.r.uniform(-.8, 4.6), Z2+2.95), 1.7, 1.7, m.r.uniform(0, 360), 86, 'blossom')
        with m.edge((7.2, 5), (.9, 5)): hang(m, .1, 6.2, 0, Z2+2.95, .9, 'blossom')
    planter(m, 1, 7, 5.05, 5.6, Z2, .5, 'plaster_white', 'leaf'); planter(m, 6.55, 7.15, -5.5, -2, Z2, .5, 'plaster_white'); tank(m, -5.5, -3.8, Z1+.4, 1.1, 2); bulkhead(m, -1.6, -3.8, Z1+.4, 2.6, 2.4, 2.5, 'plaster_rose'); solar(m, -4.5, 2, Z1+.4); solar(m, -1.6, 2, Z1+.4, 2.2); vent(m, -3.6, -4.6, Z1+.4)
    with m.edge(B[2], B[3]): awning(m, .3, 6.7, 3.6, 1.7); signboard(m, 1, 6, 3.6, .42, 'wood', 'sign_coral', 5)
    with m.edge(A[2], A[3]): hang(m, .2, 2.4, -.05, Z1-.4, 3.2); signboard(m, 5.6, 7.7, 3.62, .4, 'iron_black', 'sign_teal', 4)
    if m.c: m.c.prism(A, 0, Z1+.4, 'c'); m.c.prism(B, 0, Z2+.03, 'c')

@building
def mid_terrace(m):
    """Stepped garden terraces. 32 x 26 m, 40 m high, terraces face +y."""
    W, D = 32, 26; fh = 3.7; S = dict(wall='plaster_white', trim='limestone', frame='wood', w=2.7, h=2.5, sill=.15, nx=3, nz=(), surround=False, rail='brass'); z = 0; y1 = D/2; st = 5
    Pg = rect(W, D); facade(m, Pg[2], Pg[3], 0, [5], S, 4, lambda k, i, n: 'e' if i == 4 else 's')
    for e in (0, 1, 3): facade(m, Pg[e], Pg[(e+1) % 4], 0, [5], S, 4.2, lambda k, i, n: 'w')
    ground(m, Pg); m.band(Pg, CORN(4.6, .8, .6), 'limestone'); z = 5
    for s_ in range(st):
        d0 = s_*3.6; P = [(-W/2, -D/2), (W/2, -D/2), (W/2, D/2-d0-3.6), (-W/2, D/2-d0-3.6)]; hs = [fh, fh] if s_ < st-1 else [fh, fh]; H = sum(hs); yb = D/2-d0
        S1 = {**S, 'wall': 'plaster_white' if s_ % 2 == 0 else 'plaster_ochre'}
        facade(m, P[2], P[3], z, hs, S1, 4, lambda k, i, n: 'd', bal=lambda k, i, n: k == 1 and (i+s_) % 2 == 0, u0=s_*8); facade(m, P[0], P[1], z, hs, S1, 4, lambda k, i, n: 'w', u0=s_*8, bal=lambda k, i, n: k == 1 and i % 3 == 1)
        for e in (1, 3): facade(m, P[e], P[(e+1) % 4], z, hs, S1, 4.4, lambda k, i, n: 'w' if (i+k) % 2 else 'b', u0=e*8+s_)
        # terrace deck in front
        m.raw([(-W/2, yb-3.6, z+.02), (W/2, yb-3.6, z+.02), (W/2, yb, z+.02), (-W/2, yb, z+.02)], [(0, 1, 2, 3)], 'wood'); planter(m, -W/2+.1, W/2-.1, yb-.75, yb-.02, z, .55, 'limestone', 'leaf_dark' if s_ % 2 else 'leaf', 1.2, .85); rail(m, [(-W/2+.1, yb-3.6, z), (-W/2+.1, yb-.1, z)], 1, style='glass'); rail(m, [(W/2-.1, yb-.1, z), (W/2-.1, yb-3.6, z)], 1, style='glass'); rail(m, [(W/2-.1, yb-.05, z+.5), (-W/2+.1, yb-.05, z+.5)], .6, style='glass')
        with m.edge((W/2, yb), (-W/2, yb)): hang(m, .3, W-.3, .0, z+.45, 1.9, 'leaf_dark' if s_ % 2 else 'leaf', 1.5)
        m.band([(W/2, yb-3.6), (W/2, yb), (-W/2, yb), (-W/2, yb-3.6)], [(0, z-.35), (.18, z-.3), (.18, z+.02), (0, z+.04)], 'limestone', False)
        if m.lod == 0:
            for i in range(3): x = -11+i*11+m.r.uniform(-2, 2); m.cbox(x, yb-1.9, z, 1.2, .5, .42, 'wood', .02); m.cbox(x+1.3, yb-2, z, .45, .45, .55, 'terracotta', .04); shrub(m, x+1.3, yb-2, z+.5, .6, 'leaf', 5)
        if m.c: m.c.prism(P, z, z+H, 'c')
        z += H; m.band(P, STRING(z-.3, .18, .3), 'limestone')
    zt = z; P = [(-W/2, -D/2), (W/2, -D/2), (W/2, D/2-st*3.6), (-W/2, D/2-st*3.6)]; parapet(m, P, zt); flatroof(m, P, zt, 'paving'); tank(m, -12, -8, zt); tank(m, -8.5, -8.4, zt, 1.1, 2.2); bulkhead(m, 3, -8, zt, 5, 3.4, 3); solar(m, 9, -8, zt, 4, 2); solar(m, 13, -8, zt, 3.5, 2); ac(m, -3, -9, zt); antenna(m, 3, -8, zt+3.1, 7)
    if m.c: m.c.prism(Pg, 0, 5, 'c')
@building
def mid_corner(m):
    """Curved flatiron with a glazed prow, copper lantern and shops. 30 x 24 m, 36 m."""
    W, D, r = 30, 24, 9; n = 14 if m.lod == 0 else 7; c = (W/2-r, D/2-r); cor = [(c[0]+r*math.cos(rad(90*i/n)), c[1]+r*math.sin(rad(90*i/n))) for i in range(n+1)]; P = [(-W/2, -D/2), (W/2, -D/2)]+cor+[(-W/2, D/2)]; hs = [5]+[3.6]*7; Z = sum(hs); S = dict(wall='limestone', trim='limestone_dark', frame='steel_dark', w=1.9, h=2.35, sill=.5, rail='iron_black')
    kf = lambda k, i, n: 's' if k == 0 else 'a' if k == 7 else 'd' if k in (1, 5) else 'w'
    facade(m, P[1], P[2], 0, hs, S, 3.75, kf, bal=lambda k, i, n: k == 5 or (k == 1 and i % 2)); facade(m, P[-2], P[-1], 0, hs, S, 3.5, kf, bal=lambda k, i, n: k == 5 or (k == 1 and i % 2), u0=20); facade(m, P[0], P[1], 0, hs, S, 4.2, lambda k, i, n: 'w' if i % 3 else 'b'); facade(m, P[-1], P[0], 0, hs, S, 4, lambda k, i, n: 'w' if i in (1, 4) else 'b')
    curtain(m, cor+[(c[0], c[1])], 0, Z, 3.6, 3, 'brass', 'limestone', .3, .22, .15, 1.0, .3, edges=range(n), sub=False, feature=4, fmat='patina')
    ground(m, P); m.band(P, STRING(4.7, .2, .4), 'limestone'); m.band(P, STRING(Z-3.7, .15, .3), 'limestone'); m.band(P, CORN(Z-.4, .9, 1.1), 'limestone'); dentils(m, [P[0], P[1], P[2]], Z-.6, .5, .28, .26, .8); parapet(m, P, Z+.7, 1); flatroof(m, P, Z+.7, 'paving')
    zt = Z+.7; k = 20 if m.lod == 0 else 8; cx, cy = c; m.lathe([(6.2, zt), (6.2, zt+.8), (5.6, zt+.9)], k, 'limestone', cx, cy); m.lathe([(5.4, zt+.9), (5.4, zt+4.6)], k, 'facade', cx, cy)
    if m.lod < 2:
        for i in range(k): a = 2*PI*i/k; m.cyl(cx+5.5*math.cos(a), cy+5.5*math.sin(a), zt+.9, zt+4.6, .16, 'brass', 6, top=False)
    m.lathe([(5.4, zt+4.5), (6.1, zt+4.7), (6.1, zt+5.0), (5.3, zt+5.3), (4.6, zt+6.6), (3.2, zt+7.9), (1.4, zt+8.6), (1.2, zt+10), (.4, zt+10.6), (.06, zt+13), (0, zt+13)], k, 'patina', cx, cy)
    planter(m, -14, -13, -8, 8, zt, leaf='leaf'); planter(m, -11, -2, 10.4, 11.4, zt); bulkhead(m, -9, -8, zt, 4, 3, 2.8, 'limestone'); skylight(m, -7, 1, zt, 5, 3); skylight(m, 0, -5, zt, 4, 3); ac(m, 8, -9, zt); ac(m, 10.5, -9, zt); vent(m, 5, -9, zt)
    with m.edge(P[-2], P[-1]):
        for i in (0, 2, 4): awning(m, i*3.5+.3, i*3.5+3.2, 4.3)
        signboard(m, 8, 13, 4.25, .5, 'iron_black', 'sign_teal', 2)
    with m.edge(P[1], P[2]):
        for i in (0, 2): awning(m, i*3.75+.3, i*3.75+3.4, 4.3, mat='fabric_teal')
        for z in (10, 17, 24): hang(m, 4, 7, -.1, z, 3)
    if m.c: m.c.prism(P, 0, zt, 'c'); m.c.prism(ngon(6, 10, cx, cy), zt, zt+5.2, 'c'); m.c.prism(ngon(4, 8, cx, cy), zt+5.2, zt+7.5, 'c')
@building
def mid_atelier(m):
    """Teal ceramic loft tower with double height arches and saw-tooth studio roof. 26 x 18 m, 54 m."""
    W, D = 26, 18; P = rect(W, D); Pi = offset(P, -.35); z = 5.4; H = 7.6; nt = 6; ground(m, P); S = dict(wall='limestone', trim='limestone_dark', frame='brass')
    for e in range(4): facade(m, P[e], P[(e+1) % 4], 0, [5.4], S, 4.33 if e % 2 == 0 else 4.5, lambda k, i, n: ('e' if i == 3 else 's') if e == 2 else 'w', u0=e*7)
    m.band(P, CORN(5.0, .7, .8), 'limestone'); n = [6, 4, 6, 4]; Zt = z+nt*H
    for e in range(4):
        a, b = P[e], P[(e+1) % 4]; L = math.hypot(b[0]-a[0], b[1]-a[1]); w = L/n[e]
        with m.edge(a, b):
            if m.lod == 2: m.q(0, L, z, Zt, 0, 'ceramic_teal'); [pane(m, i*w+.8, (i+1)*w-.8, z+.5, Zt-1, -.05, w, 3.8, 'facade', z, e*9) for i in range(n[e])]; continue
            for f in range(nt):
                zz = z+f*H
                for i in range(n[e]):
                    x0, x1 = i*w, (i+1)*w; c = (x0+x1)/2; hw = w/2-.6
                    if m.lod == 1: m.q(x0, x1, zz, zz+H, 0, 'ceramic_teal'); pane(m, c-hw, c+hw, zz+.6, zz+H-.9, -.04, w, 3.8, 'facade', zz, e*9); continue
                    opening(m, x0, x1, zz, zz+H, c-hw, c+hw, zz+.6, zz+H-.6, .4, 'ceramic_teal', hw, 'limestone', 10); zs = zz+H-.6-hw; k = 10
                    V = [(c-hw, .4, zz+.6), (c+hw, .4, zz+.6)]+[(c+hw*math.cos(PI*j/k), .4, zs+hw*math.sin(PI*j/k)) for j in range(k+1)]; m.raw(V, [range(len(V))], 'facade', [(e*9+p[0]/w, f*2+(p[2]-zz)/3.8) for p in V])
                    m.arcs(c, zs, hw, hw+.14, 0, 180, k, -.07, 0, 'brass', inner=False)
                    for x in (c-hw/3, c+hw/3): m.box(x-.04, x+.04, .28, .4, zz+.6, zs+hw*.94, 'brass', skip='bkt')
                    m.box(c-hw, c+hw, .1, .4, zz+3.7, zz+4.2, 'limestone', skip='klr'); m.box(c-hw, c+hw, .26, .4, zz+2.3, zz+2.36, 'brass', skip='klr'); m.box(c-hw, c+hw, .26, .4, zs, zs+.06, 'brass', skip='klr')
                    if (i+f*2+e) % 5 == 0: balcony(m, c-hw, c+hw, zz+.62, 1.3, {**STY, 'rail': 'brass'})
                if m.lod == 0 and f: m.box(0, L, -.12, 0, zz-.14, zz+.14, 'limestone', skip='klr')
            for i in range(n[e]+1): x = min(max(i*w, .25), L-.25); m.box(x-.25, x+.25, -.2, 0, z, Zt, 'limestone', skip='kbt')
    m.band(P, CORN(Zt, .8, 1.0), 'limestone'); parapet(m, P, Zt+1, 1, 'ceramic_teal'); zt = Zt+1; flatroof(m, P, zt, 'paving')
    for i in range(3):
        x0 = -11+i*4.6; y0, y1 = -7, 3; m.raw([(x0, y0, zt), (x0+4.4, y0, zt), (x0+4.4, y1, zt), (x0, y1, zt), (x0+.3, y0, zt+3.2), (x0+.3, y1, zt+3.2)], [(1, 2, 5, 4), (0, 1, 4), (2, 3, 5)], 'patina'); m.raw([(x0, y0, zt), (x0+.3, y0, zt+3.2), (x0+.3, y1, zt+3.2), (x0, y1, zt)], [(0, 1, 2, 3)], 'glass')
        if m.lod == 0: [m.tube([(x0-.03, y0+j*2, zt), (x0+.27, y0+j*2, zt+3.2)], .05, 'brass', 4) for j in range(6)]
        if m.c: m.c.raw([(x0, y0, zt), (x0+4.4, y0, zt), (x0+4.4, y1, zt), (x0, y1, zt), (x0+.3, y0, zt+3.2), (x0+.3, y1, zt+3.2)], [(1, 2, 5, 4), (0, 1, 4), (2, 3, 5), (0, 4, 5, 3)], 'c')
    planter(m, -12, 3, 7.3, 8.3, zt, leaf='leaf'); planter(m, 11.4, 12.3, -7, 7, zt); tank(m, 7.5, -5, zt); bulkhead(m, 6.5, 2, zt, 3.4, 3); ac(m, 9.8, -1.5, zt)
    if m.c: m.c.prism(P, 0, zt, 'c')
@building
def mid_court(m):
    """U-shaped garden court with arcades and a roof bridge. 36 x 28 m, 26 m, court opens to +y."""
    W, D = 36, 28; w = 11; P = [(-W/2, -D/2), (W/2, -D/2), (W/2, D/2), (W/2-w, D/2), (W/2-w, -D/2+w), (-W/2+w, -D/2+w), (-W/2+w, D/2), (-W/2, D/2)]; hs = [4.6]+[3.4]*6; Z = sum(hs); S = dict(wall='plaster_ochre', trim='limestone', frame='wood', w=1.5, h=2.1); S2 = {**S, 'wall': 'plaster_white'}
    for e in range(8):
        inner = e in (3, 4, 5); st = e in (2, 6); facade(m, P[e], P[(e+1) % 8], 0, hs, S2 if inner else S, 3.67 if not inner else 3.5, (lambda k, i, n: 's' if k == 0 else 'd' if k % 2 else 'w') if inner or st else (lambda k, i, n: 'w' if (i+(k > 0)) % 4 else 'b'), bal=(lambda k, i, n: k and k % 2 and (i+k//2) % 2 == 0) if inner else (lambda k, i, n: st and i == 1 and k in (1, 3, 5)), u0=e*10)
    ground(m, P); m.band(P, STRING(4.3, .16, .34), 'limestone'); m.band(P, STRING(Z-3.5, .12, .24), 'limestone'); m.band(P, CORN(Z-.3, .55, .7), 'limestone'); parapet(m, P, Z+.4, 1, 'plaster_ochre'); zt = Z+.4; m.flat(Polygon(P), zt, 'paving')
    # roof bridge between the wings, planted
    a = W/2-w; m.box(-a, a, 8, 12, zt-1.0, zt, 'limestone', .08, col=True); rail(m, [(-a, 12-.1, zt), (a, 12-.1, zt)], 1.05, style='glass'); rail(m, [(a, 8.1, zt), (-a, 8.1, zt)], 1.05, style='glass'); m.box(-a, a, 8.2, 11.8, zt, zt+.02, 'wood', skip='b')
    with m.edge((a, 12), (-a, 12)): hang(m, .2, 2*a-.2, 0, zt-.3, 3.6, 'leaf', 1.5)
    with m.edge((-a, 8), (a, 8)): hang(m, .2, 2*a-.2, 0, zt-.3, 2.6, 'leaf_dark', 1.5)
    # court garden with a pool
    m.raw([(-a, -D/2+w, .06), (a, -D/2+w, .06), (a, D/2, .06), (-a, D/2, .06)], [(0, 1, 2, 3)], 'paving'); m.cbox(0, 3, 0, 6, 9, .5, 'limestone', .06, skip='bt', col=True); m.raw([(-2.7, -1.2, .4), (2.7, -1.2, .4), (2.7, 7.2, .4), (-2.7, 7.2, .4)], [(0, 1, 2, 3)], 'water')
    if m.lod < 2: m.band(rect(6, 9, 0, 3), [(.08, .48), (.08, .58), (-.35, .58), (-.35, .3)], 'limestone')
    for sx in (-1, 1): planter(m, sx*5.6-.5, sx*5.6+.5, -1, 8, 0, .55, leaf='leaf_dark')
    for x, y in ((-12.5, -8), (12.5, -8)): tank(m, x, y, zt)
    bulkhead(m, 0, -9, zt, 4.5, 3.2, 2.8, 'plaster_ochre'); [solar(m, -14.5+i*0, -3+i*3, zt, 3.6, 1.8) for i in range(4)]; planter(m, 12, 17.4, 12.6, 13.4, zt, leaf='leaf'); planter(m, 16.4, 17.3, -4, 9, zt); skylight(m, 5.5, -8.5, zt); ac(m, -5, -11, zt)
    if m.c: m.c.prism(P, 0, zt, 'c', top=False); m.c.flat(Polygon(P), zt, 'c')
HOUSES = ['house_a', 'house_b', 'house_c', 'house_d', 'mid_terrace', 'mid_corner', 'mid_atelier', 'mid_court']
def lineup(names, out, gap=8, yaw=28, pitch=16, size=(1100, 620), **k):
    nx.reset(); x = 0; obs = []; W = 0; Z = 0
    for n in names:
        m = MB(0, nx.hash_name(n) % 9999); m.c = MB(0); REG[n](m); o = m.build(n); P = np.concatenate(m.P); a, b = P[:, 0].min(), P[:, 0].max(); o.location.x = x-a; x += b-a+gap; Z = max(Z, P[:, 2].max()); print(n, m.tris(), P.min(0).round(1), P.max(0).round(1), len(m.mats), flush=True)
    d = max(x, Z*1.7)*1.25; nx.preview('x', target=(x/2, 0, Z*.45), dist=k.pop('dist', d), yaw=yaw, pitch=pitch, size=size, samples=k.pop('samples', 12), path=out, **k)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'prev': lineup(a[2:], a[1])
    else:
        for n in a or HOUSES: nx.reset(); make(n, REG[n])
