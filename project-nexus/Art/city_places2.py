"""Second part of the places: foundry, planetarium dome, metro entrances, Undercroft water."""
from city_places import *


# ---------------------------------------------------------------- foundry, 56 x 30 m, front +y, open casting hall
ANCH['foundry'] = dict(foundry_door=(0, 17.0, 0, 180), foundry_inside=(0, 4, .1, 180), foundry_catwalk=(-10, -12.8, 7.0, 90))


@place()
def foundry(m):
    W, D, H = 56, 30, 12
    P = rect(W, D)
    m.prism(P, -3, 0, 'concrete_dark', top=False)
    gates = [(W/2-6, W/2+6, 0, 7.5), (6, 13, 0, 5.5), (43, 50, 0, 5.5)]
    front = gates+[(x-1.5, x+1.5, 7.0, 10.6) for x in (3, 9.5, 16.5, 39.5, 46.5, 53)]+[(W/2-5, W/2+5, 8.6, 11)]
    front = [h for h in front if h[3] <= 7.5 or h[2] >= 6.9]
    for e in range(4):
        a, b = P[e], P[(e+1) % 4]
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        hs = front if e == 2 else holes(round(L/5.6), 3.2, 1.6, 4.6, L)+holes(round(L/5.6), 3.2, 6.6, 10.4, L)
        if m.lod == 2:
            with m.edge(a, b):
                m.q(0, L, 0, H, 0, 'brick')
                [m.q(*h[:2], *h[2:], -.03, 'facade') for h in hs]
            continue
        wall(m, a, b, 0, H, hs, .5, 'brick', 'brick_soot')
        glaze(m, a, b, [h for h in hs if h[2] > .1], .5, 'iron_black', 4, (.33, .66))
        surround(m, a, b, hs, 'limestone_dark', .24, .1)
        with m.edge(a, b):
            n = round(L/5.6)
            for i in range(n+1):
                x = min(max(L*i/n, .45), L-.45)
                if not any(h[2] == 0 and h[0]-.5 < x < h[1]+.5 for h in hs):
                    m.box(x-.45, x+.45, -.25, 0, 0, H, 'brick', skip='kb')
    m.band(P, CORN(H-.5, .4, .7), 'limestone_dark')
    slab(m, rect(W-1, D-1), .1, .1, 'concrete', 'concrete_dark')
    # roof: two gables with a glazed monitor on the ridge
    for s in (-1, 1):
        V = [(-W/2-.4, s*(D/2+.5), H-.1), (W/2+.4, s*(D/2+.5), H-.1), (W/2+.4, s*4, H+5), (-W/2-.4, s*4, H+5)]
        uv = [(0, 0), (W, 0), (W, 12), (0, 12)]
        m.raw(V if s < 0 else V[::-1], [(0, 1, 2, 3)], 'corrugated', uv)
        m.raw([(x, y, z-.12) for x, y, z in (V[::-1] if s < 0 else V)], [(0, 1, 2, 3)], 'corrugated_ochre' if 0 else 'corrugated', uv)
        with m.edge((s*W/2-.4*s, s*4) if s > 0 else (-W/2+.4, -4), (-s*W/2+.4*s, s*4) if s > 0 else (W/2-.4, -4)):
            pass
        G_ = [(-W/2+1, s*4, H+5), (W/2-1, s*4, H+5), (W/2-1, s*4, H+7.4), (-W/2+1, s*4, H+7.4)]
        m.raw(G_ if s < 0 else G_[::-1], [(0, 1, 2, 3)], 'facade', [(0, 0), (16, 0), (16, 1), (0, 1)])
        m.raw(G_[::-1] if s < 0 else G_, [(0, 1, 2, 3)], 'facade', [(0, 0), (16, 0), (16, 1), (0, 1)])
        m.raw([(-W/2, s*4.7, H+7.2), (W/2, s*4.7, H+7.2), (W/2, 0, H+9), (-W/2, 0, H+9)][::1 if s < 0 else -1], [(0, 1, 2, 3)], 'corrugated', uv)
        if m.c:
            m.c.raw(V if s < 0 else V[::-1], [(0, 1, 2, 3)], 'c')
            m.c.raw([(-W/2, s*4.7, H+7.2), (W/2, s*4.7, H+7.2), (W/2, 0, H+9), (-W/2, 0, H+9)][::1 if s < 0 else -1], [(0, 1, 2, 3)], 'c')
        x = s*W/2
        V = [(x, -D/2, H-.1), (x, D/2, H-.1), (x, 4, H+5), (x, 4, H+7.2), (x, 0, H+9), (x, -4, H+7.2), (x, -4, H+5)]
        for q in (V, V[::-1]):
            m.raw(q, [tuple(range(7))], 'brick')
    for x in range(-22, 23, 11):
        if m.lod < 2:
            for s in (-1, 1):
                m.tube([(x, s*D/2-.6*s, H-.6), (x, s*4, H+4.6), (x, 0, H+5.2)], .16, 'steel_dark', 5)
            m.tube([(x, -D/2+.6, H-.8), (x, D/2-.6, H-.8)], .13, 'steel_dark', 5)
    # chimneys
    for x in (-20, 20):
        m.lathe([(2.0, 0), (1.9, H), (1.5, 30), (1.9, 30.6), (1.9, 31.6), (1.2, 31.8), (1.2, 30)], 14 if m.lod == 0 else 8, 'brick', x, -17.2)
        for z in (15, 21, 27):
            m.lathe([(1.86, z), (1.95, z+.1), (1.95, z+.7), (1.8, z+.8)], 14 if m.lod == 0 else 8, 'limestone_dark', x, -17.2)
        if m.c:
            m.c.prism(ngon(1.8, 7, x, -17.2), -3, 31, 'c')
    with m.edge(P[2], P[3]):
        signboard(m, W/2-8, W/2+8, 7.6, .9, 'iron_black', 'sign_coral', 55)
    # inside: three furnaces, travelling crane, catwalk along the back, casting beds
    for x in (-18, 0, 18):
        m.lathe([(2.7, .1), (2.7, 1.0), (2.3, 1.4), (2.1, 4.6), (1.3, 6.0), (1.1, 8.4), (1.1, H+2)], 14 if m.lod == 0 else 8, 'brick_soot', x, -8.4)
        for z in (1.2, 2.6, 4.2):
            m.lod < 2 and m.lathe([(2.36, z), (2.46, z+.05), (2.46, z+.3), (2.3, z+.35)], 14, 'steel_dark', x, -8.4)
        m.box(x-.8, x+.8, -6.35, -5.95, .5, 2.0, 'iron_black')
        m.box(x-.6, x+.6, -5.98, -5.92, .6, 1.8, 'molten')
        m.box(x-.35, x+.35, -5.9, 1.4, .1, .34, 'steel_dark')
        m.box(x-.22, x+.22, -5.9, 1.2, .3, .36, 'molten')
        if m.c:
            m.c.prism(ngon(2.5, 8, x, -8.4), .1, 7, 'c')
            m.c.box(x-.4, x+.4, -5.9, 1.4, .1, .36, 'c')
        m.box(x-1.6, x+1.6, 1.4, 4.0, .1, .6, 'limestone_dark', col=True)
        m.lod < 2 and [m.box(x-1.3+i*.7, x-.8+i*.7, 1.7, 3.7, .6, .64, 'molten' if i < 2 else 'copper') for i in range(4)]
    slab(m, sbox(-27.4, -14.4, 27.4, -11), 7.0, .2, 'steel_dark', 'steel_dark')
    rail(m, [(-27.3, -11.1, 7), (22, -11.1, 7)], 1.05, 'steel_dark')
    stair(m, 25.5, 3.4, .1, 7.0, 14.4, 1.8, 180, 'steel_dark', solid=False)
    if m.lod < 2:
        for s in (-1, 1):
            m.box(-27.4, 27.4, s*11.4-.2, s*11.4+.2, 9.0, 9.5, 'corrugated_ochre')
        m.box(4.6, 6.4, -11.6, 11.6, 9.5, 10.4, 'corrugated_ochre')
        m.box(4.4, 6.6, 1.6, 3.4, 10.4, 11.1, 'steel_dark')
        m.tube([(5.5, 2.5, 10.4), (5.5, 2.5, 5.4)], .05, 'steel', 4)
        m.lathe([(.5, 3.4), (.9, 3.8), (1.0, 5.0), (.85, 5.0), (.8, 4.8)], 12, 'iron_black', 5.5, 2.5)
        m.lathe([(.82, 4.8), (0, 4.8)], 12, 'molten', 5.5, 2.5)
        for x, y in ((-24, 8), (-23, 4), (24, 9), (12, 9.5), (-11, 10.5)):
            m.cbox(x, y, .1, 1.8, 1.4, 1.0, 'rust', .04, col=True)
        for x in (-14, 0, 14):
            pendant(m, x, 6, H-.8, 2.0, .6)


# ---------------------------------------------------------------- planetarium of the tech quarter, 44 m across, front +y
ANCH['tech_dome'] = dict(dome_door=(0, 23.2, 0, 180), dome_inside=(0, 9, .1, 180), dome_top=(0, 0, 25.0, 0))


def _dome(M):
    m = MB(0)                     # orrery that turns slowly
    for i, (r, k) in enumerate(((2.2, 'copper'), (3.8, 'brass'), (5.6, 'patina'))):
        a = i*2.1
        m.tube([(r*math.cos(2*PI*j/40), r*math.sin(2*PI*j/40), 0) for j in range(41)], .05, 'brass', 5)
        m.lathe([(0, -.45), (.32, -.32), (.45, 0), (.32, .32), (0, .45)], 12, k, r*math.cos(a), r*math.sin(a))
    m.lathe([(0, -.9), (.64, -.64), (.9, 0), (.64, .64), (0, .9)], 16, 'lamp_warm')
    o = m.build('spin_orrery', 35)
    o.data.transform(nx.Matrix.Translation((0, 0, 9)))
    M.add(o, 'spin_orrery', pivot=(0, 0, 9), ao=False)


@place(extra=_dome)
def tech_dome(m):
    n = 40 if m.lod == 0 else 20 if m.lod == 1 else 12
    m.lathe([(21.6, -4), (21.6, .1)], n, 'concrete')
    R0 = 20.0
    k = n
    door = [i for i in range(k) if abs(((i+.5)/k*360-90+180) % 360-180) < (10.5 if k == 40 else 20)]
    # ring wall with fins; an opening of about 20 degrees faces +y
    for i in range(k):
        a, b = 2*PI*i/k, 2*PI*(i+1)/k
        A, B = (R0*math.cos(a), R0*math.sin(a)), (R0*math.cos(b), R0*math.sin(b))
        z0 = 4.2 if i in door else 0
        L = math.hypot(B[0]-A[0], B[1]-A[1])
        with m.edge(A, B):
            m.q(0, L, z0, 5.4, 0, 'ceramic_white')
            if i not in door:
                pane(m, .25, L-.25, 1.0, 4.4, -.02, 3, 4, 'facade', 0, i*3)
            m.raw([(L, .5, z0), (0, .5, z0), (0, .5, 5.4), (L, .5, 5.4)], [(0, 1, 2, 3)], 'ceramic_teal')
            if i in door:
                m.raw([(0, .5, z0), (L, .5, z0), (L, 0, z0), (0, 0, z0)], [(0, 1, 2, 3)], 'ceramic_white')
            elif m.lod < 2:
                m.box(-.12, .12, -.6, .3, 0, 5.6, 'brass', skip='b')
            if m.c:
                m.c.box(0, L, 0, .5, z0, 5.4, 'c')
    for i in (door[0], door[-1]+1):
        a = 2*PI*i/k
        with m.at((0, 0, 0), math.degrees(a)):
            m.box(R0-.55, R0+.7, -.3, .3, 0, 5.4, 'ceramic_white', col=True)
    m.lathe([(R0-.4, 5.3), (R0+1.4, 5.5), (R0+1.4, 6.0), (18.6, 6.1)], n, 'ceramic_white')
    m.lathe([(R0+1.42, 5.6), (R0+1.5, 5.75), (R0+1.42, 5.9)], n, 'sign_teal')
    prof = [(18.6*math.cos(t), 6.1+18.6*math.sin(t)) for t in np.linspace(0, PI/2*.94, 12 if m.lod == 0 else 7)]
    for i in range(len(prof)-1):
        m.lathe([prof[i], prof[i+1]], n, 'patina' if i % 4 != 2 else 'glass')
        m.lathe([(prof[i+1][0]-.2, prof[i+1][1]-.2), (prof[i][0]-.2, prof[i][1]-.2)], n, 'ceramic_teal')
    if m.lod < 2:
        for i in range(12):
            a = 2*PI*i/12
            m.tube([((r+.05)*math.cos(a), (r+.05)*math.sin(a), z) for r, z in prof], .16, 'brass', 5)
    r1, z1 = prof[-1]
    m.lathe([(r1+.6, z1-.3), (r1+.9, z1), (r1+.6, z1+.4), (0, z1+.5)], 20, 'ceramic_white')
    if m.c:
        m.c.lathe(prof[::2]+[prof[-1]], 14, 'c')
        m.c.lathe([(R0+1.4, 5.5), (R0+1.4, 6.0), (18.6, 6.1)], 14, 'c')
        m.c.prism(ngon(r1+.8, 8), z1-.3, z1+.5, 'c')
    m.lathe([(R0+1.6, .1), (0, .1)], n, 'ceramic_white')
    m.lod < 2 and m.lathe([(8.2, .112), (7.8, .112)], n, 'brass')
    if m.c:
        m.c.prism(ngon(R0+1.6, 20), -4, .1, 'c')
    # canopy
    m.box(-4.4, 4.4, R0-.4, R0+4, 4.4, 4.75, 'ceramic_white', .06, col=True)
    for s in (-1, 1):
        m.tube([(s*4, R0+3.7, 0), (s*4, R0+3.7, 4.4)], .1, 'brass', 8)
    # inside: benches in rings and consoles
    if m.lod < 2:
        for r_, c in ((11, 26), (14, 34)):
            for i in range(c):
                a = 2*PI*i/c
                if abs(((math.degrees(a)-90+180) % 360)-180) < 16:
                    continue
                with m.at((r_*math.cos(a), r_*math.sin(a), .1), math.degrees(a)+90):
                    m.box(-1.1, 1.1, -.28, .28, 0, .46, 'wood_light')
                    if m.c:
                        m.c.box(-1.1, 1.1, -.28, .28, 0, .46, 'c')
        m.lathe([(1.4, .1), (1.4, .8), (.9, 1.1), (.3, 1.3), (.2, 7.6), (0, 7.6)], 18, 'ceramic_teal')
        if m.c:
            m.c.cyl(0, 0, .1, 7, 1.2, 'c', 8)
        for i in range(24):
            a = 2*PI*i/24
            m.lathe([(0, 0), (.1, .02), (0, .05)], 5, 'lamp_warm', 19*math.cos(a), 19*math.sin(a)) if 0 else m.cbox(19.3*math.cos(a), 19.3*math.sin(a), 4.9, .5, .5, .12, 'lamp_warm')


# ---------------------------------------------------------------- metro entrance pavilion, 5 x 7 m
ANCH['metro_entry'] = dict()


def _entry(M):
    leaf(M, 'door_metro_l', (-1.5, 3.05, .05), 1.5, 2.6, 'patina', 0, 'glass', hinge=1, glass=True)
    leaf(M, 'door_metro_r', (1.5, 3.05, .05), 1.5, 2.6, 'patina', 0, 'glass', hinge=-1, glass=True)


@place(extra=_entry)
def metro_entry(m):
    P = rect(4.6, 6.4)
    m.prism(P, -2, .05, 'limestone_dark', col=True)
    for (a, b, hs) in ((P[0], P[1], []), (P[1], P[2], [(.6, 5.8, 1.0, 2.7)]), (P[2], P[3], [(.8, 3.8, .05, 2.7)]), (P[3], P[0], [(.6, 5.8, 1.0, 2.7)])):
        wall(m, a, b, .05, 3.0, hs, .18, 'ceramic_teal', 'ceramic_white')
        glaze(m, a, b, [h for h in hs if h[2] > .5], .18, 'brass', 4, ())
    n = 14 if m.lod == 0 else 6
    G = [[(2.7*math.cos(PI*i/n), y, 3.0+1.2*math.sin(PI*i/n)) for i in range(n+1)] for y in (-3.4, 4.2)]
    m.sheet(G, 'patina', flip=True)
    m.sheet(G, 'wood_light')
    if m.c:
        m.c.sheet([r[::2] for r in G], 'c', flip=True)
    for y, f in ((-3.38, 1), (3.0, -1)):
        V = [(2.6*math.cos(PI*i/n), y, 3.0+1.1*math.sin(PI*i/n)) for i in range(n+1)]
        m.raw(V[::f], [tuple(range(n+1))], 'glass')
        m.raw(V[::-f], [tuple(range(n+1))], 'glass')
    m.box(-1.6, 1.6, 4.0, 4.2, 3.0, 3.5, 'iron_black')
    m.box(-1.4, 1.4, 4.2, 4.23, 3.1, 3.4, 'sign_teal')
    for i in range(5):
        m.box(-1.6, 1.6, 1.2-i*.5, 1.7-i*.5, .055+i*.001, .06+i*.001, 'iron_black' if i > 2 else 'steel_dark', skip='b')
    m.box(-1.7, 1.7, -2.9, -1.4, .06, 2.6, 'iron_black')
    m.lathe([(0, 4.6), (.35, 4.7), (.5, 5.05), (.35, 5.4), (0, 5.5)], 12, 'lamp_warm', 0, 3.8)
    m.tube([(0, 3.8, 4.0), (0, 3.8, 4.7)], .06, 'brass', 6)


@part
def uc_water(M):
    """Water surface of the Undercroft; the story may raise or lower it."""
    m = MB(0)
    k = 16
    m.sheet([[(-UW/2+UW*i/k, -UD/2+UD*j/k, 0) for i in range(k+1)] for j in range(k+1)], 'water')
    M.add(m.build('water', None), 'water', ao=False)


if __name__ == '__main__':
    a = sys.argv[1:]
    import city_places as CP
    for n in a or ['foundry', 'tech_dome', 'metro_entry', 'uc_water']:
        nx.reset()
        if n in PARTS:
            M = nx.Model(n)
            PARTS[n](M)
            M.export('city', ao_rays=8, ao_dist=1.5)
            continue
        f, l, dist = PLACES[n]
        make(n, f, dist=dist, lods=l, extra=EXTRA.get(n))
