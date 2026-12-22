"""Warehouses, factories and laboratories of the V2 districts. Fronts face +y, foundations reach 4 m down.
Run: python city_works.py [name ...] | prev <out.png> name ...
"""
from city_lib import *
import city_quarter as Q
from city_quarter import CAT, roof_gable


def big(group, w, d):
    def deco(f):
        CAT[f.__name__] = dict(w=w, d=d, group=group, o={})
        REG[f.__name__] = f
        return f
    return deco


def footing(m, P, mat='concrete_dark'):
    m.prism(P, -4, 0, mat, top=False)
    m.band(P, [(.12, 0), (.12, .6), (0, .7)], mat)


def gate(m, x0, x1, z0, z1, mat='corrugated_teal', frame='steel_dark'):
    """Sliding warehouse gate (facade frame)."""
    m.box(x0, x1, -.12, 0, z0, z1, mat, skip='k')
    m.box(x0-.25, x1+.6, -.2, 0, z1, z1+.22, frame, skip='k')
    if m.lod == 0:
        for x in (x0, (x0+x1)/2, x1):
            m.box(x-.07, x+.07, -.17, -.12, z0, z1, frame, skip='k')
        for z in (z0+.1, (z0+z1)/2):
            m.box(x0, x1, -.17, -.12, z, z+.12, frame, skip='k')


def hoist(m, x, z):
    """Loading beam with rope and hook (facade frame)."""
    if m.lod > 1:
        return
    m.box(x-.12, x+.12, -2.2, 0, z, z+.3, 'steel_dark')
    m.raw([(x, 0, z-1.2), (x, -1.8, z), (x, 0, z)], [(0, 1, 2), (2, 1, 0)], 'steel_dark')
    m.tube([(x, -2, z), (x, -2, z-3.5)], .025, 'iron_black', 4)
    m.lathe([(0, z-3.9), (.14, z-3.75), (.1, z-3.5), (0, z-3.45)], 6, 'brass', x, -2)


def brick_hall(m, W, D, hs, wall, roofmat, rh, gates=2, along='y', arches=True, hoists=1, trim='limestone', mark='sign_white'):
    P = rect(W, D)
    footing(m, P)
    S = dict(wall=wall, trim=trim, frame='iron_black', w=1.5, h=2.0, sill=.9, surround=False)
    n = max(3, round(W/3.6))
    gs = {n//2} if gates == 1 else {1, n-2}
    facade(m, P[2], P[3], 0, hs, S, W/n, lambda k, i, nn: 'b' if k == 0 and i in gs else 'a' if arches else 'w')
    facade(m, P[0], P[1], 0, hs, S, W/n, lambda k, i, nn: 'a' if arches else 'w')
    for e in (1, 3):
        facade(m, P[e], P[(e+1) % 4], 0, hs, S, 3.8, lambda k, i, nn: ('a' if arches else 'w') if (i+k) % 2 == 0 else 'b', pil=.6)
    Z = sum(hs)
    with m.edge(P[2], P[3]):
        for i in gs:
            gate(m, i*W/n+.25, (i+1)*W/n-.25, 0, hs[0]-.9, m.r.choice(['corrugated_teal', 'corrugated_red', 'corrugated_ochre']))
        for i in range(hoists):
            hoist(m, W*(i+1)/(hoists+1), Z-.8)
        signboard(m, W*.32, W*.68, hs[0]-.55, .8, 'iron_black', mark, 5)
        for i in range(n+1):
            x = min(max(W*i/n, .3), W-.3)
            m.lod < 2 and m.box(x-.3, x+.3, -.16, 0, 0, Z, wall, skip='kbt')
    m.band(P, STRING(hs[0]-.2, .12, .25), trim)
    m.band(P, [(0, Z-.4), (.2, Z-.3), (.2, Z), (0, Z+.02)], trim)
    roof_gable(m, W, D, Z, rh, along, roofmat, .3, wall)
    if m.lod < 2:
        for i in range(3):
            y = -D*.3+i*D*.3
            if along == 'y':
                vent(m, 0, y, Z+rh-.1, .9, .3)
            else:
                vent(m, W*(-.3+i*.3), 0, Z+rh-.1, .9, .3)
    if m.c:
        m.c.prism(P, -4, Z, 'c')


@big('ware', 16, 24)
def wh_brick(m):
    """Brick store with round windows, hoist beam and slate roof."""
    brick_hall(m, 16, 24, [4.8, 3.6, 3.4], 'brick', 'slate', 4.2, 1)


@big('ware', 24, 18)
def wh_wide(m):
    brick_hall(m, 24, 18, [5.4, 3.8], 'brick_pale', 'corrugated_red', 3.4, 2, 'x', hoists=2, mark='sign_amber')


@big('ware', 14, 20)
def wh_tall(m):
    brick_hall(m, 14, 20, [4.6, 3.4, 3.4, 3.4], 'brick_soot', 'corrugated', 3.6, 1, hoists=1, mark='sign_teal')


@big('ware', 22, 30)
def shed_metal(m):
    """Corrugated shed with an arched roof and ribbon windows."""
    W, D, H = 22, 30, 6.4
    P = rect(W, D)
    footing(m, P)
    m.band(P, [(0, 0), (0, 1.4), (-.05, 1.4)], 'concrete')
    m.prism(offset(P, -.05), 1.4, H, 'corrugated_teal', top=False)
    n = 14 if m.lod == 0 else 7
    R = [(W/2+.3)*math.cos(PI*i/n) for i in range(n+1)]
    Zr = [H+4.2*math.sin(PI*i/n) for i in range(n+1)]
    s = np.concatenate([[0], np.cumsum([math.hypot(R[i+1]-R[i], Zr[i+1]-Zr[i]) for i in range(n)])])
    G = [[(R[i], y, Zr[i]) for i in range(n+1)] for y in (-D/2-.3, D/2+.3)]
    m.sheet(G, 'corrugated', [[(y, v) for v in s] for y in (0, D)], flip=True)
    if m.c:
        m.c.sheet([r[::2] for r in G], 'c', flip=True)
        m.c.prism(P, -4, H, 'c')
    for y, f in ((-D/2, 1), (D/2, -1)):
        V = [(R[i], y, Zr[i]) for i in range(n+1)]
        m.raw(V, [tuple(range(n+1))[::-f]], 'corrugated_teal')
    if m.lod == 0:
        for j in range(7):
            y = -D/2+D*j/6
            m.tube([(R[i], y, Zr[i]+.05) for i in range(n+1)], .08, 'steel_dark', 4)
    with m.edge(P[2], P[3]):
        gate(m, 6, 16, 0, 5, 'corrugated_ochre')
        m.box(2, 4, -.06, 0, .1, 2.3, 'wood', skip='k')
        lamp(m, 5, 0, 4.4, 1.6)
        lamp(m, 17, 0, 4.4, 1.6)
        signboard(m, 7, 15, 6.0, 1.0, 'iron_black', 'sign_amber', 8)
    for e in (1, 3):
        a, b = P[e], P[(e+1) % 4]
        with m.edge(a, b):
            pane(m, 1.5, D-1.5, 4.2, 5.6, -.05, 3, 3.2)
            if m.lod == 0:
                for i in range(10):
                    x = 1.5+(D-3)*i/9
                    m.box(x-.06, x+.06, -.1, 0, 4.1, 5.7, 'steel_dark', skip='k')


@big('works', 34, 26)
def saw_factory(m):
    """Saw-tooth factory hall with a brick office front."""
    W, D, H = 34, 26, 7
    P = rect(W, D)
    footing(m, P)
    S = dict(wall='brick', trim='limestone_dark', frame='iron_black', w=2.2, h=3.4, sill=1.1, surround=False, nx=4, nz=(.33, .66))
    for e in range(4):
        facade(m, P[e], P[(e+1) % 4], 0, [H], S, 3.8, lambda k, i, n: 'e' if e == 2 and i == n//2 else 'b' if e == 2 and i in (1, n-2) else 'w', pil=.5)
    with m.edge(P[2], P[3]):
        n = round(W/3.8)
        for i in (1, n-2):
            gate(m, i*W/n+.2, (i+1)*W/n-.2, 0, 4.4, 'corrugated_ochre')
        signboard(m, 9, 25, 5.7, 1.1, 'iron_black', 'sign_coral', 3)
    k = 5
    w = W/k
    for i in range(k):
        x0, x1 = -W/2+i*w, -W/2+(i+1)*w
        m.raw([(x0, -D/2, H), (x1, -D/2, H), (x1, D/2, H), (x0, D/2, H), (x1-.4, -D/2, H+3), (x1-.4, D/2, H+3)], [(0, 1, 4), (2, 3, 5)], 'brick')
        m.raw([(x0, D/2, H), (x0, -D/2, H), (x1-.4, -D/2, H+3), (x1-.4, D/2, H+3)], [(0, 1, 2, 3)], 'corrugated', [(0, 0), (D, 0), (D, 7), (0, 7)])
        with m.edge((x1, -D/2), (x1, D/2)):
            m.q(0, D, H, H+3, .2, 'facade', (0, D/2.4, 0, 1))
            if m.lod == 0:
                for j in range(12):
                    x = D*j/11
                    m.box(x-.05, x+.05, .02, .3, H, H+3, 'steel_dark', skip='kbt')
        if m.c:
            m.c.raw([(x0, -D/2, H), (x1, -D/2, H), (x1, D/2, H), (x0, D/2, H), (x1-.4, -D/2, H+3), (x1-.4, D/2, H+3)], [(0, 1, 4), (2, 3, 5), (3, 0, 4, 5), (1, 2, 5, 4)], 'c')
    if m.c:
        m.c.prism(P, -4, H, 'c')
    for y in (-8, 8):
        m.lathe([(1.2, H), (1.1, 19), (1.35, 19.2), (1.35, 19.8), (1.0, 19.9)], 12, 'brick_soot', -W/2+3, y)
        if m.c:
            m.c.prism(ngon(1.2, 6, -W/2+3, y), H, 19.8, 'c')


@big('works', 20, 20)
def gas_holder(m):
    """Telescopic gas holder inside its guide frame."""
    n = 28 if m.lod == 0 else 12
    m.lathe([(9.6, -4), (9.6, .8), (9.1, .8)], n, 'concrete')
    m.lathe([(8.6, .8), (8.6, 7.4), (8.3, 7.6), (8.3, 12.6), (7.9, 12.9), (4, 13.9), (0, 14.3)], n, 'corrugated_teal')
    k = 12
    for i in range(k):
        a = 2*PI*i/k
        x, y = 9.4*math.cos(a), 9.4*math.sin(a)
        m.box(x-.16, x+.16, y-.16, y+.16, .8, 17, 'iron_black', skip='b')
    for z in (6, 11.4, 16.8):
        m.lathe([(9.25, z), (9.55, z), (9.55, z+.3), (9.25, z+.3)], k, 'iron_black')
    if m.lod == 0:
        for i in range(k):
            a, b = 2*PI*i/k, 2*PI*(i+1)/k
            for z0, z1 in ((6.2, 11.4), (11.6, 16.8)):
                m.tube([(9.4*math.cos(a), 9.4*math.sin(a), z0), (9.4*math.cos(b), 9.4*math.sin(b), z1)], .03, 'iron_black', 3)
    if m.c:
        m.c.prism(ngon(9.5, 12), -4, 13, 'c')


@big('works', 12, 12)
def silo_row(m):
    """Three clustered silos with a head house."""
    for x, y in ((-3.4, -2.6), (3.4, -2.6), (0, 3)):
        n = 18 if m.lod == 0 else 8
        m.lathe([(3.1, -4), (3.1, 16), (1.2, 18.4), (0, 18.6)], n, 'concrete', x, y)
        for z in (4, 8, 12, 15.6):
            m.lod < 2 and m.lathe([(3.1, z), (3.2, z+.05), (3.2, z+.3), (3.1, z+.35)], n, 'concrete_dark', x, y)
        if m.c:
            m.c.prism(ngon(3.1, 8, x, y), -4, 17, 'c')
    m.box(-4, 4, -3, 3, 17.6, 21.4, 'corrugated_red', col=True)
    m.box(-4.3, 4.3, -3.3, 3.3, 21.4, 21.7, 'steel_dark')
    with m.edge((4, 3), (-4, 3)):
        pane(m, .8, 7.2, 19, 20.6, -.05, 2.4, 3)
    m.tube([(5, 5.4, 0), (4.2, 3.4, 19)], .5, 'steel', 8)


@big('works', 15, 13)
def pump_house(m):
    """Brick pump house with a clock gable and a copper lantern."""
    P = rect(15, 13)
    footing(m, P)
    S = dict(wall='brick', trim='limestone', frame='iron_black', w=2.4, h=4.2, sill=.8, surround=True, nx=3, nz=(.4,))
    for e in range(4):
        facade(m, P[e], P[(e+1) % 4], 0, [6.6], S, 3.75, lambda k, i, n: 'e' if e == 2 and i == 1 else 'a')
    m.band(P, CORN(6.3, .5, .7), 'limestone')
    roof_gable(m, 15, 13, 7, 3.6, 'x', 'slate', .3, 'brick')
    m.box(-2.6, 2.6, 5.4, 6.9, 6.8, 10.6, 'brick', skip='b')
    m.raw([(-2.9, 7, 10.5), (2.9, 7, 10.5), (0, 7, 12.4), (-2.9, 4.4, 10.5), (2.9, 4.4, 10.5), (0, 4.4, 12.4)], [(1, 0, 2), (0, 3, 5, 2), (4, 1, 2, 5)], 'limestone')
    with m.edge((2.6, 6.9), (-2.6, 6.9)):
        m.arcs(2.6, 8.8, 0.02, 1.2, 0, 360, 18, -.08, 0, 'fabric_cream', inner=False)
        m.arcs(2.6, 8.8, 1.2, 1.45, 0, 360, 18, -.16, 0, 'brass')
        m.box(2.56, 2.64, -.14, -.08, 8.8, 9.7, 'iron_black')
        m.box(2.6, 3.3, -.14, -.08, 8.76, 8.84, 'iron_black')
    m.lathe([(1.3, 10.4), (1.3, 12.2), (1.7, 12.3), (1.2, 13.4), (.3, 14.2), (.05, 15.6)], 10, 'patina', -4.5, 0)
    if m.c:
        m.c.prism(P, -4, 7, 'c')


@big('works', 18, 11)
def tank_farm(m):
    """Three storage tanks with walkways."""
    m.box(-9, 9, -5.5, 5.5, -4, .5, 'concrete', col=True, skip='b')
    n = 18 if m.lod == 0 else 8
    for i, (x, h, k) in enumerate(((-5.6, 7, 'corrugated_ochre'), (0, 8.6, 'corrugated'), (5.6, 6.2, 'corrugated_red'))):
        m.lathe([(2.5, .5), (2.5, h), (1.8, h+.7), (0, h+1)], n, k, x, 0)
        m.lod < 2 and rail(m, [(x+2.4*math.cos(2*PI*j/8), 2.4*math.sin(2*PI*j/8), h) for j in range(8)], .9, 'steel_dark', closed=True, col=False)
        if m.c:
            m.c.prism(ngon(2.5, 8, x, 0), .5, h+.6, 'c')
    if m.lod < 2:
        for z in (1.2, 1.7):
            m.tube([(-8.4, 3.6, z), (8.4, 3.6, z)], .16, 'copper' if z < 1.5 else 'steel', 6)
        for x in (-5.6, 0, 5.6):
            m.tube([(x, 2.4, 1.2), (x, 3.6, 1.2)], .16, 'copper', 6)
            m.lathe([(.32, 1.62), (.32, 1.68)], 10, 'fabric_awning', x, 3.6)


# ---------------------------------------------------------------- tech quarter: ceramic shells, brass ribs, planted terraces
def shell(m, P, z0, z1, fh, wall='ceramic_white', rib='brass', bay=3, feature=None):
    curtain(m, P, z0, z1, fh, bay, rib, wall, .16, .28, .1, 1.1, .25, sub=False, feature=feature, fmat='ceramic_teal')


@big('tech', 24, 18)
def tc_terrace(m):
    """Slabs that step back, every roof is a garden."""
    footing(m, rect(24, 18), 'concrete')
    z = 0
    P = rrect(24, 18, 4, 3 if m.lod else 5)
    for k, (w, d, y, h) in enumerate(((24, 18, 0, 4.6), (22, 14, -2, 7.4), (17, 11, -3, 7.4), (11, 8, -4, 3.8))):
        P = rrect(w, d, 3.4, 2 if m.lod else 4, 0, y)
        shell(m, P, z, z+h, 3.7 if k else 4.6, feature=2 if k else None)
        z += h
        m.band(P, [(0, z-.1), (.5, z), (.5, z+.35), (.2, z+.4), (0, z+.4)], 'ceramic_white')
        m.poly([(*p, z+.35) for p in P], 'paving' if k < 3 else 'ceramic_teal')
        if m.c:
            m.c.prism(P, z-h if k else -4, z+.35, 'c')
        if k < 3:
            planter(m, -w/2+3, w/2-3, y+d/2-1.5, y+d/2-.5, z+.35, .45, 'ceramic_white', 'leaf', 1.2, .8)
            rail(m, [(x, yy, z+.35) for x, yy in P], 1.0, 'brass', 'glass', closed=True)
    antenna(m, 0, -4, z+.4, 7)
    with m.edge((12, 9), (-12, 9)):
        m.box(9.6, 14.4, -2.2, .3, 3.3, 3.55, 'brass', .05)
        m.box(10.4, 13.6, -.12, 0, 0, 3, 'glass', skip='k')


@big('tech', 17, 17)
def tc_drum(m):
    """Round laboratory tower with vertical fins and a lantern."""
    n = 32 if m.lod == 0 else 16
    footing(m, ngon(8, 16), 'concrete')
    P = ngon(7.6, n)
    m.lathe([(8.2, 0), (8.2, .5), (7.7, .6)], n, 'concrete')
    shell(m, P, .5, 24, 3.9, 'ceramic_white', 'ceramic_white', 2.4)
    if m.lod < 2:
        for i in range(n//2):
            a = 4*PI*i/n
            with m.at((0, 0, 0), a*180/PI):
                m.raw([(7.7, -.09, 4.2), (8.5, -.09, 6), (8.9, -.09, 22), (7.7, -.09, 25), (7.7, .09, 4.2), (8.5, .09, 6), (8.9, .09, 22), (7.7, .09, 25)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], 'brass' if i % 4 == 0 else 'ceramic_white')
    m.lathe([(7.7, 24), (8.3, 24.3), (8.3, 25), (7.4, 25.2), (6.8, 25.2)], n, 'ceramic_white')
    m.poly([(*p, 25) for p in ngon(7.4, n)], 'paving')
    m.lathe([(3.4, 25), (3.4, 28.4)], n//2, 'facade')
    m.lathe([(3.6, 28.4), (3.9, 28.7), (3.6, 29.2), (2.2, 30.6), (.5, 31.3), (.08, 34), (0, 34)], n//2, 'patina')
    if m.c:
        m.c.prism(ngon(7.9, 12), -4, 25, 'c')
        m.c.prism(ngon(3.6, 8), 25, 30, 'c')


@big('tech', 18, 18)
def tc_spire(m):
    """Tower of turned storeys with planted corners, 66 m."""
    footing(m, rrect(18, 18, 3, 3), 'concrete')
    z, k = 0, 6 if m.lod == 0 else 3 if m.lod == 1 else 1
    tiers = [(17.5, 7.6), (16.6, 11.4), (15.4, 11.4), (14, 11.4), (12.2, 11.4), (9.6, 7.6)]
    for i, (w, h) in enumerate(tiers):
        P = [(x*math.cos(i*.21)-y*math.sin(i*.21), x*math.sin(i*.21)+y*math.cos(i*.21)) for x, y in rrect(w, w, 3.4, max(k-2, 1))]
        shell(m, P, z, z+h, 3.8, 'ceramic_white' if i % 2 == 0 else 'ceramic_teal', 'brass', 2.9, feature=1 if i in (1, 4) else None)
        z += h
        m.band(P, [(0, z-.1), (.6, z+.05), (.6, z+.4), (.1, z+.45)], 'ceramic_white')
        m.poly([(*p, z+.42) for p in offset(P, .1)], 'paving')
        if m.lod < 2:
            for j in range(4):
                a = i*.21+PI/4+j*PI/2
                q = w*.55
                shrub(m, q*math.cos(a), q*math.sin(a), z+.4, 1.3, 'leaf', 5)
        if m.c:
            m.c.prism(P, z-h if i else -4, z+.42, 'c')
    m.lathe([(2.6, z+.4), (2.0, z+3), (.5, z+4), (.12, z+13), (0, z+13)], 12, 'patina')


@big('tech', 26, 16)
def tc_wave(m):
    """Low research wing under a wave roof."""
    W, D, H = 26, 16, 6
    P = rect(W, D)
    footing(m, P, 'concrete')
    shell(m, P, 0, H, 6, 'ceramic_white', 'brass', 2.6)
    n = 26 if m.lod == 0 else 10
    zf = lambda x: H+1.2+1.1*math.sin(x/W*2*PI*1.25+.6)
    X = [-W/2-1+(W+2)*i/n for i in range(n+1)]
    G = [[(x, y, zf(x)) for x in X] for y in (-D/2-1, D/2+1.6)]
    m.sheet(G, 'ceramic_teal', flip=False)
    m.sheet([[(x, y, z-.35) for x, y, z in r] for r in G], 'wood_light', flip=True)
    for g, f in ((G[0], False), (G[1], True)):
        m.sheet([[(x, y, z-.35) for x, y, z in g], g], 'ceramic_white', flip=f)
    for i in (0, n):
        a, b = G[0][i], G[1][i]
        m.raw([a, b, (b[0], b[1], b[2]-.35), (a[0], a[1], a[2]-.35)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'ceramic_white')
    for (a, b) in ((P[0], P[1]), (P[2], P[3])):
        s = 1 if a[1] < 0 else -1
        m.sheet([[(x, a[1], H-.1) for x in X[1:-1]], [(x, a[1], zf(x)-.3) for x in X[1:-1]]], 'facade', flip=s < 0)
    if m.c:
        m.c.prism(P, -4, H, 'c')
        m.c.sheet([r[::2] for r in G], 'c', flip=False)
        m.c.sheet([[(x, y, z-.35) for x, y, z in r[::2]] for r in G], 'c', flip=True)
    with m.edge(P[2], P[3]):
        m.box(11.4, 14.6, -.14, 0, 0, 3.2, 'glass', skip='k')
        m.box(11.2, 14.8, -1.8, 0, 3.2, 3.4, 'brass')


@big('tech', 14, 14)
def tc_green(m):
    """Glass house: ribbed vault full of plants."""
    W, D = 14, 14
    footing(m, rect(W, D), 'concrete')
    m.band(rect(W, D), [(0, 0), (0, .9), (-.3, .9)], 'ceramic_white')
    n = 16 if m.lod == 0 else 8
    A = [PI*i/n for i in range(n+1)]
    prof = [(W/2*math.cos(a), .9+7.2*math.sin(a)**.8) for a in A]
    G = [[(x, y, z) for x, z in prof] for y in (-D/2, D/2)]
    m.sheet(G, 'glass_clear', flip=True)
    for y in (-D/2, D/2):
        m.raw([(x, y, z) for x, z in prof], [tuple(range(n+1))[::-1 if y > 0 else 1]], 'glass_clear')
    for j in range(8 if m.lod == 0 else 3):
        y = -D/2+D*j/(7 if m.lod == 0 else 2)
        m.tube([(x, y, z) for x, z in prof], .07, 'brass', 4)
    if m.lod == 0:
        for i in range(2, n-1, 2):
            m.tube([(prof[i][0], -D/2, prof[i][1]), (prof[i][0], D/2, prof[i][1])], .04, 'brass', 3)
    if m.lod < 2:
        for i in range(10):
            shrub(m, m.r.uniform(-4.5, 4.5), m.r.uniform(-5, 5), .5, m.r.uniform(1.4, 3), m.r.choice(['leaf', 'leaf_dark']), 6)
    if m.c:
        m.c.sheet([r[::2] for r in G], 'c', flip=True)
        m.c.prism(rect(W, D), -4, 6.6, 'c')


@big('tech', 12, 12)
def tc_mast(m):
    """Signal mast 62 m high with ring platforms, a landmark of the quarter."""
    footing(m, ngon(5.5, 8), 'concrete')
    n = 12 if m.lod == 0 else 6
    m.lathe([(5.5, 0), (5.2, 1.4), (2.6, 4), (1.7, 12), (1.2, 40), (.7, 52), (.2, 62), (0, 62)], n, 'ceramic_white')
    for z, r in ((14, 4.4), (24, 3.8), (34, 3.2), (43, 2.6)):
        m.lathe([(1.4, z-1.2), (r, z), (r+.25, z+.15), (r, z+.4), (1.2, z+.4)], 20 if m.lod == 0 else 8, 'ceramic_teal')
        m.lod == 0 and m.lathe([(r+.28, z+.1), (r+.34, z+.17), (r+.28, z+.26)], 20, 'sign_teal')
        if m.lod < 2:
            for i in range(3):
                a = 2*PI*i/3+z
                m.tube([(r*math.cos(a), r*math.sin(a), z+.4), (r*math.cos(a), r*math.sin(a), z+3)], .05, 'brass', 4)
        if m.c:
            m.c.prism(ngon(r, 8), z-.6, z+.4, 'c', bot=True)
    for i in range(3):
        a = 2*PI*i/3
        m.tube([(5*math.cos(a), 5*math.sin(a), 0), (2.0*math.cos(a), 2.0*math.sin(a), 13)], .3, 'brass', 6)
    m.lathe([(0, 61.6), (.4, 62), (0, 62.5)], 8, 'sign_coral')
    if m.c:
        m.c.prism(ngon(2.6, 8), -4, 14, 'c')
        m.c.prism(ngon(1.4, 6), 14, 60, 'c')


@big('works', 9, 9)
def stack_tower(m):
    """Old boiler chimney, 44 m, banded brick."""
    footing(m, rect(8, 8))
    m.prism(chrect(7, 7, .8), 0, 6, 'brick', topmat='limestone_dark')
    m.band(chrect(7, 7, .8), CORN(5.6, .35, .6), 'limestone')
    n = 16 if m.lod == 0 else 8
    m.lathe([(2.5, 6), (1.7, 40), (2.2, 41), (2.2, 42.4), (1.9, 43), (1.4, 43), (1.4, 41)], n, 'brick')
    for z in (12, 20, 28, 36):
        r = 2.5-.8*(z-6)/34
        m.lathe([(r, z), (r+.08, z+.05), (r+.08, z+.7), (r-.02, z+.75)], n, 'limestone')
    if m.c:
        m.c.prism(rect(7, 7), -4, 6, 'c')
        m.c.prism(ngon(2.3, 8), 6, 42, 'c')


if __name__ == '__main__':
    a = sys.argv[1:]
    mine = [k for k, v in CAT.items() if v['group'] in ('ware', 'works', 'tech')]
    if a and a[0] == 'prev':
        Q.lineup(a[2:], a[1], 3)
    else:
        for n in a or mine:
            nx.reset()
            make(n, REG[n])
