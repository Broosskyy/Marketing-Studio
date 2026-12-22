"""Places of V2 one can enter: customs house, station hall, tea house, research lab, tenement flat, Old Post Office, cistern house, Undercroft.

Every builder returns through m; anchors are written into ANCH as local coordinates (x, y, z, yaw clockwise) so that the layout and the model never drift apart.
"""
from city_lib import *
from city_rooms import *

ANCH = {}
PLACES = {}


def place(lods=3, dist=2.0):
    def d(f):
        PLACES[f.__name__] = (f, lods, dist)
        return f
    return d


# ---------------------------------------------------------------- Saltgate customs house, 36 x 22 m, front +y
ANCH['customs_house'] = dict(customs_door=(-3, 12.6, 0, 180), customs_office=(-12, -5.5, 5.0, 0), customs_vault=(12.5, -6, .1, 0), customs_roof=(-4, 2, 9.9, 0), customs_worker_1=(14.8, -8.6, .1, 270))


@place()
def customs_house(m):
    W, D, H1, H2 = 36, 22, 5.0, 9.8
    P = rect(W, D)
    door = (W/2+3-1.5, W/2+3+1.5, 0, 3.2)      # front wall runs from +x to -x
    win = lambda n, w, z0, z1, L, skip=(): [(L*(i+.5)/n-w/2, L*(i+.5)/n+w/2, z0, z1) for i in range(n) if i not in skip]
    f1 = [door]+win(9, 1.6, 1.2, 3.8, W, (5,))
    f2 = win(9, 1.5, H1+1, H1+3.4, W)
    for e in range(4):
        a, b = P[e], P[(e+1) % 4]
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        g1 = f1 if e == 2 else win(8 if e == 0 else 4, 1.4, 1.6, 3.8, L, (6, 7) if e == 0 else (0,) if e == 1 else ())
        g2 = f2 if e == 2 else win(8 if e == 0 else 4, 1.4, H1+1, H1+3.4, L)
        wall(m, a, b, 0, H2, g1+g2, .45, 'limestone', 'plaster_white')
        glaze(m, a, b, [h for h in g1+g2 if h is not door], .45, 'iron_black')
    slab(m, rect(W-.9, D-.9), .1, .1, 'paving', 'concrete')
    slab(m, Polygon(rect(W-.9, D-.9)).difference(sbox(10, 3.2, 16.6, 10.4)), H1, .3, 'wood', 'plaster_white')
    slab(m, Polygon(P).difference(sbox(10, -10.2, 13, -3.4)), H2, .35, 'paving', 'plaster_white')
    parapet(m, P, H2, 1.1, 'limestone')
    stair(m, 14.8, 4.0, .1, H1, 6.2, 2.6, 0, 'limestone')
    stair(m, 11.4, -10.0, H1, H2, 6.4, 2.6, 0, 'steel_dark', solid=False)
    bulkhead(m, 11.4, -8.2, H2, 3.6, 4.2, 2.6) if 0 else None


# ---------------------------------------------------------------- Old Post Office, 44 (x) x 40 (y) m, front +y, roof arena
ANCH['post_office'] = dict(post_door=(0, 21.8, 0, 180), post_roof=(0, 0, 20.0, 0))


@place()
def post_office(m):
    W, D, H = 44, 40, 20
    P = rect(W, D)
    hs = [6, 4.6, 4.7, 4.7]
    S = dict(wall='limestone', trim='limestone_dark', frame='wood', w=1.9, h=2.6)
    for e in range(4):
        facade(m, P[e], P[(e+1) % 4], 0, hs, S, 4.4, lambda k, i, n: ('e' if i == n//2 and e == 2 else 'a') if k == 0 else 'w')
    ground = [(.2, 0), (.2, .7), (0, .8)]
    m.band(P, ground, 'limestone_dark')
    m.band(P, CORN(H-.9, .9, 1.0), 'limestone')
    parapet(m, P, H, 1.1)
    flatroof(m, P, H, 'paving')
    if m.c:
        m.c.prism(P, 0, H, 'c')


ANCH['cistern_house'] = dict(undercroft_door=(0, 7.6, 0, 180))


@place()
def cistern_house(m):
    P = ngon(5.6, 8, a0=PI/8)
    m.prism(P, 0, 4.2, 'limestone_dark', col=True)
    m.lathe([(6.1, 4.1), (6.1, 4.5), (5.2, 4.9), (4.4, 6.6), (2.6, 8.0), (.8, 8.6), (.8, 9.6), (0, 10.2)], 24 if m.lod == 0 else 8, 'patina')
    m.box(-1.6, 1.6, 4.9, 6.2, 0, 3.4, 'limestone', .05, col=True)
    m.box(-1.1, 1.1, 6.18, 6.24, .05, 2.8, 'iron_black')


# ---------------------------------------------------------------- the Undercroft: flooded cistern, own space. y runs from the entrance (-) to the Fold engine (+)
ANCH['undercroft'] = dict(undercroft_origin=(0, 0, 0, 0), undercroft_start=(0, -44, 1.0, 0), undercroft_valve_1=(-29, -12, 1.0, 270), undercroft_valve_2=(29, 2, 1.0, 90), undercroft_valve_3=(-29, 24, 4.0, 270), undercroft_mirror_1=(-14, -22, 1.0, 45), undercroft_mirror_2=(14, -8, 1.0, 315), undercroft_mirror_3=(-14, 8, 1.0, 135), undercroft_mirror_4=(14, 24, 4.0, 225), undercroft_engine=(0, 27, 1.0, 0), undercroft_exit=(0, 47, 4.0, 180))
WALKS = [((-4, -50, 4, -36), 1), ((-34, -26, 34, -18), 1), ((-34, -16, -24, 12), 1), ((24, -12, 34, 28), 1), ((-20, -26, -10, 12), 1), ((10, -12, 20, 28), 4), ((-10, 14, 10, 34), 1), ((-34, 18, -20, 30), 4), ((-8, 40, 8, 52), 4), ((10, -12, 20, -4), 1)]


@place(2)
def undercroft(m):
    W, D = 80, 116
    m.box(-W/2, W/2, -D/2, D/2, -3.4, -3, 'concrete_dark', col=True)
    for s in (-1, 1):
        m.box(s*(W/2), s*(W/2+1), -D/2, D/2, -3, 22, 'limestone_dark', col=True)
        m.box(-W/2, W/2, s*D/2, s*(D/2+1), -3, 22, 'limestone_dark', col=True)
    m.box(-W/2, W/2, -D/2, D/2, 22, 23, 'concrete_dark', col=True)
    for (a, b, c, d), z in WALKS:
        z = 4 if (a, b, c, d) == (10, -12, 20, 28) and 0 else z
        if (a, b, c, d) == (10, -12, 20, 28):
            b = 16
        m.box(a, c, b, d, -3, z, 'limestone', .06, col=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    for n in a or PLACES:
        nx.reset()
        f, l, dist = PLACES[n]
        make(n, f, dist=dist, lods=l)
