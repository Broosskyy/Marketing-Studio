"""Places of V2 one can enter: customs house, station hall, tea house, research lab, tenement flat, Old Post Office, cistern house, metro passage, Undercroft.

Anchors are written into ANCH as local coordinates (x, y, z, yaw clockwise) so that the layout and the model never drift apart.
Nodes named door_* open when somebody comes near, nodes named lift_* travel to the socket <name>_top (see Runtime/World/Movers.cs).
Run: python city_places.py [name ...]
"""
from city_lib import *
from city_rooms import *
from city_quarter import roof_gable

ANCH = {}
PLACES = {}
EXTRA = {}


def place(lods=3, dist=2.0, extra=None):
    def d(f):
        PLACES[f.__name__] = (f, lods, dist)
        EXTRA[f.__name__] = extra
        REG[f.__name__] = f
        return f
    return d


def holes(n, w, z0, z1, L, skip=()):
    """n equal window openings spread over a wall of length L."""
    return [(L*(i+.5)/n-w/2, L*(i+.5)/n+w/2, z0, z1) for i in range(n) if i not in skip]


def surround(m, p, q, hs, mat='limestone', w=.16, d=.09, sill=True, key=False):
    """Stone frames around wall openings, on the outside."""
    if m.lod > 1:
        return
    with m.edge(p, q):
        for x0, x1, z0, z1 in hs:
            for a, b in ((x0-w, x0), (x1, x1+w)):
                m.box(a, b, -d, 0, z0, z1, mat, skip='kbt')
            m.box(x0-w-.06, x1+w+.06, -d-.04, 0, z1, z1+w*1.5, mat, skip='k')
            if sill:
                m.box(x0-w-.05, x1+w+.05, -d-.1, 0, z0-.14, z0, mat, skip='k')
            if key:
                m.box((x0+x1)/2-.13, (x0+x1)/2+.13, -d-.1, 0, z1-.05, z1+w*2.2, mat, skip='k')


def lift(M, name, x, y, z0, z1, w=2.6, d=2.6, mat='brass'):
    """Lift platform as its own node, pivot in the middle of its floor. The socket <name>_top marks the upper stop."""
    m = MB(0)
    m.box(-w/2, w/2, -d/2, d/2, -.16, 0, 'steel_dark')
    m.box(-w/2+.1, w/2-.1, -d/2+.1, d/2-.1, 0, .02, 'wood', skip='b')
    for a in (-1, 1):
        for b in (-1, 1):
            m.box(a*(w/2-.05)-.04, a*(w/2-.05)+.04, b*(d/2-.05)-.04, b*(d/2-.05)+.04, 0, 1.05, mat, skip='b')
        m.box(a*(w/2-.05)-.03, a*(w/2-.05)+.03, -d/2, d/2, 1.0, 1.06, mat)
    m.box(w/2-.35, w/2-.12, -.12, .12, 0, 1.15, mat)
    m.box(w/2-.37, w/2-.10, -.14, .14, 1.15, 1.2, 'sign_teal')
    o = m.build(name, 35)
    o.data.transform(nx.Matrix.Translation((x, y, z0)))
    M.add(o, name, pivot=(x, y, z0), collider='convex', ao=False)
    M.socket(name+'_top', (x, y, z1))


def hall_fittings(m, top):
    """What makes the customs hall a working room: beams, inlaid floor, queue ropes, inspection tables and double racks."""
    for y in (-8.2, -4.4, -.6, 3.2, 7.0):
        m.box(-17.3, 9, y-.16, y+.16, top-.62, top-.29, 'wood', skip='t')
    for x in (-4.6, -1.4):
        m.box(x-.09, x+.09, -9.9, 9.9, .1, .108, 'brass', skip='b')
    m.box(-4.5, -1.5, -9.9, 9.9, .1, .106, 'fabric_awning', skip='b')
    for x in (-14.6, -12.4, -10.2, -8.0, -5.8):                      # queue in front of the counter
        m.lathe([(.2, .1), (.2, .14), (.03, .18), (.03, 1.02), (.06, 1.05), (0, 1.1)], 8, 'brass', x, 3.5)
    for a in (-14.6, -12.4, -10.2, -8.0):
        m.tube([(a, 3.5, .98), (a+1.1, 3.5, .78), (a+2.2, 3.5, .98)], .025, 'fabric_awning', 5)
    for x, y in ((-8.6, -1.6), (-12.6, -1.6)):                       # inspection tables with half opened parcels
        table(m, x, y, .1, 2.6, 1.1)
        m.cbox(x-.6, y, .86, .7, .5, .42, 'wood_light', .02)
        m.cbox(x+.5, y+.1, .86, .5, .5, .3, 'leather', .02)
        m.lod == 0 and m.cbox(x+.05, y-.2, .86, .3, .22, .03, 'fabric_cream')
        chair(m, x+.3, y-1.1, .1, 180)
        pendant(m, x, y, top-.3, 2.1)
    for x in (2.2, 6.0):                                             # double racks for held goods
        for side, yaw in ((.32, 0), (-.32, 180)):
            shelf(m, x, -1.0+side, .1, 3.4, 3.0, .6, yaw, 'steel_dark', ('leather', 'wood_light', 'fabric_cream', 'copper'))


def shaft(m, x, y, z0, z1, w=3.0, d=3.0):
    """Open iron guide frame of a lift."""
    for a in (-1, 1):
        for b in (-1, 1):
            m.box(x+a*w/2-.07, x+a*w/2+.07, y+b*d/2-.07, y+b*d/2+.07, z0, z1, 'iron_black')
            if m.c:
                m.c.box(x+a*w/2-.07, x+a*w/2+.07, y+b*d/2-.07, y+b*d/2+.07, z0, z1, 'c')
    z = z0+3
    while z < z1+.1:
        for a in (-1, 1):
            m.box(x+a*w/2-.04, x+a*w/2+.04, y-d/2, y+d/2, z-.06, z+.06, 'iron_black')
            m.box(x-w/2, x+w/2, y+a*d/2-.04, y+a*d/2+.04, z-.06, z+.06, 'iron_black')
        z += 3
    m.box(x-w/2-.2, x+w/2+.2, y-d/2-.2, y+d/2+.2, z1, z1+.25, 'patina')


def sofa(m, x, y, z, w=1.9, yaw=0, mat='fabric_teal'):
    if m.lod > 1:
        return
    with m.at((x, y, z), yaw):
        m.box(-w/2, w/2, -.42, .42, .12, .44, mat, .06)
        m.box(-w/2, w/2, .24, .46, .4, .95, mat, .08)
        for s in (-1, 1):
            m.box(s*w/2-.1, s*w/2+.1, -.42, .46, .12, .66, mat, .06)
        if m.c:
            m.c.box(-w/2, w/2, -.42, .46, 0, .5, 'c')


def bed(m, x, y, z, yaw=0):
    if m.lod > 1:
        return
    with m.at((x, y, z), yaw):
        m.box(-.95, .95, -1.05, 1.05, .1, .34, 'wood', .02)
        m.box(-.9, .9, -1.0, 1.0, .34, .56, 'fabric_cream', .07)
        m.box(-.93, .93, -1.02, .45, .5, .62, 'fabric_teal', .05)
        m.box(-.95, .95, 1.0, 1.1, 0, 1.15, 'wood', .03)
        for s in (-1, 1):
            m.cbox(s*.42, .72, .56, .66, .4, .14, 'fabric_cream', .06)
        if m.c:
            m.c.box(-.95, .95, -1.05, 1.1, 0, .6, 'c')


def desk(m, x, y, z, yaw=0, screen=True):
    with m.at((x, y, z), yaw):
        m.box(-.9, .9, -.4, .4, .7, .76, 'wood')
        for s in (-1, 1):
            m.box(s*.62-.22, s*.62+.22, -.36, .36, 0, .7, 'wood_light')
        if screen and m.lod < 2:
            m.box(-.34, .34, -.12, -.06, .86, 1.28, 'steel_dark', .02)
            m.box(-.31, .31, -.062, -.052, .89, 1.25, 'screen')
            m.box(-.05, .05, -.12, -.04, .76, .88, 'steel_dark')
            m.box(-.24, .24, .06, .22, .76, .785, 'iron_black')
            m.lathe([(.05, .76), (.05, .86), (.04, .86)], 8, 'ceramic_white', .55, .1)
        if m.c:
            m.c.box(-.9, .9, -.4, .4, 0, .76, 'c')


def counter(m, x0, x1, y0, y1, z, h=1.1, front='wood', top='limestone'):
    m.box(x0, x1, y0, y1, z, z+h-.06, front)
    m.box(x0-.06, x1+.06, y0-.06, y1+.06, z+h-.06, z+h, top, .015)
    if m.c:
        m.c.box(x0, x1, y0, y1, z, z+h, 'c')


def column(m, x, y, z0, z1, r=.35, mat='limestone', cap='brass', col=True):
    n = 14 if m.lod == 0 else 7
    m.lathe([(r*1.5, z0), (r*1.5, z0+.2), (r*1.15, z0+.34), (r, z0+.5), (r*.9, z1-.55), (r*1.25, z1-.25), (r*1.5, z1-.2), (r*1.5, z1)], n, mat, x, y)
    m.lod == 0 and m.lathe([(r*.93, z1-.7), (r*1.02, z1-.66), (r*.93, z1-.6)], n, cap, x, y)
    if col and m.c:
        m.c.cyl(x, y, z0, z1, r, 'c', 6)


# ---------------------------------------------------------------- Saltgate customs house, 36 x 22 m, front +y
ANCH['customs_house'] = dict(customs_door=(-3, 12.6, 0, 180), customs_office=(-12, -5.5, 5.0, 0), customs_vault=(12.5, -6, .1, 0), customs_roof=(-4, 2, 9.9, 0), customs_worker_1=(-14.2, -7.4, .1, 60), customs_stairs=(11.6, 8.4, .1, 0))


def _customs(M):
    leaf(M, 'door_customs_l', (-4.45, 10.8, 0.1), 1.45, 3.0, 'wood', 0, 'wood_light', hinge=1)
    leaf(M, 'door_customs_r', (-1.55, 10.8, 0.1), 1.45, 3.0, 'wood', 0, 'wood_light', hinge=-1)
    leaf(M, 'door_vault', (9.0, -1.0, 0.1), 2.4, 2.9, 'steel_dark', 0, 'steel', hinge=1, t=.22)
    leaf(M, 'door_office', (-5, -2.2, 5.0), 1.2, 2.3, 'wood', 90, 'wood_light', hinge=1)


@place(extra=_customs)
def customs_house(m):
    W, D, H1, H2 = 36, 22, 5.0, 9.8
    P = rect(W, D)
    m.prism(P, -3, 0, 'limestone_dark', top=False)
    door = (W/2+3-1.5, W/2+3+1.5, 0, 3.2)      # front wall runs from +x to -x
    f1 = [door]+holes(9, 1.6, 1.2, 3.8, W, (5,))
    f2 = holes(9, 1.5, H1+1, H1+3.4, W)
    for e in range(4):
        a, b = P[e], P[(e+1) % 4]
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        g1 = f1 if e == 2 else holes(8 if e == 0 else 4, 1.4, 1.6, 3.8, L, (6, 7) if e == 0 else (0,) if e == 1 else ())
        g2 = f2 if e == 2 else holes(8 if e == 0 else 4, 1.4, H1+1, H1+3.4, L)
        if m.lod == 2:
            with m.edge(a, b):
                m.q(0, L, 0, H2, 0, 'limestone')
                for x0, x1, z0, z1 in g1+g2:
                    m.q(x0, x1, z0, z1, -.03, 'facade')
            continue
        wall(m, a, b, 0, H2, g1+g2, .45, 'limestone', 'plaster_white')
        glaze(m, a, b, [h for h in g1+g2 if h is not door], .45, 'iron_black')
        surround(m, a, b, [h for h in g1+g2 if h is not door], 'limestone_dark', key=True)
        with m.edge(a, b):          # corner stones and iron bars on the ground floor
            for i in range(int(H2/.55)):
                w = .62 if i % 2 else .42
                m.lod == 0 and [m.box(x0, x1, -.06, 0, i*.55, i*.55+.5, 'limestone_dark', skip='k') for x0, x1 in ((0, w), (L-w, L))]
            if m.lod == 0:
                for x0, x1, z0, z1 in g1:
                    if z0 > .1:
                        for k in range(1, 5):
                            x = x0+(x1-x0)*k/5
                            m.box(x-.015, x+.015, -.1, -.07, z0, z1, 'iron_black', skip='bt')
    m.band(P, [(.16, 0), (.16, .8), (0, .95)], 'limestone_dark')
    m.band(P, STRING(H1-.25, .14, .3), 'limestone_dark')
    m.band(P, CORN(H2-.5, .6, .8), 'limestone_dark')
    with m.edge(P[2], P[3]):          # portal, balcony, coat of arms, sign
        x = W/2+3
        for s in (-1, 1):
            m.lathe([(.36, 0), (.36, .3), (.26, .45), (.23, 3.4), (.36, 3.7), (.36, 3.85)], 12 if m.lod == 0 else 6, 'limestone', x+s*2, -.75)
            if m.c:
                m.c.cyl(x+s*2, -.75, 0, 3.8, .3, 'c', 6)
        m.box(x-2.6, x+2.6, -1.3, 0, 3.85, 4.3, 'limestone', .04)
        balcony(m, x-2.5, x+2.5, 4.35, 1.2, plants=False)
        signboard(m, x-6.5, x+6.5, H2-1.35, .75, 'iron_black', 'sign_amber', 12)
        if m.lod < 2:
            m.arcs(x, H2+1.4, 0, 1.25, 0, 180, 10, -.2, .25, 'limestone')
            m.arcs(x, H2+1.4, .5, .72, 0, 360, 14, -.3, -.18, 'brass')
            for k in range(3):
                m.box(x-.05+(k-1)*.3, x+.05+(k-1)*.3, -.28, -.18, H2+1.1, H2+1.75, 'brass')
        for k in (-1, 1):
            lamp(m, x+k*2.0, -1.1, 4.0) if 0 else lamp(m, x+k*3.2, 0, 3.4)
    m.box(-5, -1, 11, 12, -.2, .1, 'limestone_dark', .03, skip='b', col=True)
    slab(m, rect(W-.9, D-.9), .1, .1, 'paving', 'concrete')
    up = Polygon(rect(W-.9, D-.9)).difference(sbox(13.3, 3.4, 16.4, 9.9))
    slab(m, up, H1, .3, 'wood', 'plaster_white')
    slab(m, Polygon(P).difference(sbox(10, -10.2, 13, -3.4)), H2, .35, 'paving', 'plaster_white')
    parapet(m, P, H2, 1.1, 'limestone')
    stair(m, 14.85, 9.7, .1, H1, 6.3, 2.6, 180, 'limestone')
    stair(m, 11.5, -10.0, H1, H2, 6.6, 2.6, 0, 'steel_dark', solid=False)
    rail(m, [(13.3, 3.4, H1), (13.3, 9.9, H1)], 1.05)
    # stair house on the roof
    for a, b in (((9.8, -10.4), (13.2, -10.4)), ((13.2, -10.4), (13.2, -3.4)), ((9.8, -3.4), (9.8, -10.4))):
        wall(m, a, b, H2, H2+2.5, (), .2, 'plaster_ochre', 'plaster_white')
    m.box(9.6, 13.4, -10.6, -3.1, H2+2.5, H2+2.68, 'patina', col=True)
    # ground floor: hall, sorting room with the vault, stairs
    wall(m, (17.55, -1.0), (6, -1.0), .1, H1-.3, [(17.55-11.4, 17.55-9.0, .1, 3.0)], .35, 'limestone', 'steel')
    wall(m, (6, -1.0), (6, -10.55), .1, H1-.3, (), .35, 'limestone', 'steel')
    wall(m, (-9, -3.0), (-17.55, -3.0), .1, H1-.3, [(3.2, 4.8, .1, 2.6)], .25, 'plaster_ochre', 'plaster_white')
    wall(m, (-9, -10.55), (-9, -3.0), .1, H1-.3, (), .25, 'plaster_ochre', 'plaster_white')
    # upper floor: office on the left, long file room
    wall(m, (-5, 10.55), (-5, -10.55), H1, H2-.35, [(11.55, 12.75, H1, H1+2.35), (2, 6, H1+1.1, H1+2.8)], .2, 'wood_light', 'plaster_white')
    if m.lod < 2:
        glaze(m, (-5, 10.55), (-5, -10.55), [(2, 6, H1+1.1, H1+2.8)], .2, 'wood', 4)
        for x in (-7.5, .5, 7):
            for y in (5.5, -.2 if x < 6 else 5.6):
                column(m, x, y, .1, H1-.3, .26)
        counter(m, -13.5, -6.5, 5.2, 6.0, .1, 1.15)
        for x in (-12.5, -10.8, -9.1, -7.4):
            m.box(x-.02, x+.02, 5.3, 5.9, 1.25, 2.3, 'glass_clear') if m.lod == 0 else None
        shelf(m, -10, 9.9, .1, 3.4, 2.4, .5, 0)
        shelf(m, -14.5, 9.9, .1, 3.4, 2.4, .5, 0)
        for x, y, w, h in ((2.4, -8.8, 1.6, 1.4), (4.4, -8.6, 1.2, .9), (2.2, -6.6, 1.0, .8), (-4.6, -8.8, 1.8, 1.2), (-6.8, -8.4, 1.2, 1.6), (-1.5, -9.2, 1.4, 1.0), (4.6, 2.2, 1.2, 1.1), (5.3, 6.8, 1.4, 1.5), (-1.6, -4.2, 1.5, .9), (1.8, 1.6, 1.0, .7)):
            m.cbox(x, y, .1, w, w*.8, h, m.r.choice(['wood', 'wood_light', 'leather']), .04, col=True)
            m.lod == 0 and m.cbox(x, y, .1+h*.4, w+.03, w*.8+.03, .07, 'steel_dark')
        for y in (-3.4, -6.2, -8.6):
            shelf(m, 17.1, y, .1, 2.2, 2.6, .6, 270, 'steel_dark', ('brass', 'fabric_cream', 'copper', 'steel'))
        shelf(m, 9.0, -10.1, .1, 3.0, 2.6, .6, 180, 'steel_dark', ('brass', 'fabric_cream', 'copper', 'steel'))
        hall_fittings(m, H1)
        for x, y in ((-16.2, -9.4), (-11, -9.6), (-16.6, -5)):
            m.cbox(x, y, .1, .9, .9, .5, 'wood_light', .03, col=True)
        # office
        desk(m, -12, -8.1, H1, 0)
        chair(m, -12, -9.0, H1, 180)
        m.box(-15, -9, -10.3, -4, H1, H1+.012, 'fabric_awning', skip='b')
        shelf(m, -17.2, -6, H1, 3, 2.3, .4, 90)
        shelf(m, -17.2, 1, H1, 3, 2.3, .4, 90)
        table(m, -11, 5, H1, 3.2, 1.3)
        for x in (-12, -11, -10):
            chair(m, x, 3.9, H1, 180)
            chair(m, x, 6.1, H1, 0)
        sofa(m, -11.6, 9.3, H1, 1.9, 180, 'leather')
        for x in (-1.5, 2.5, 6.5):
            for y in (-8.6, -5.2, 3.6, 7.6):
                if not (x > 6 and y < 0):
                    shelf(m, x, y, H1, 2.6, 2.3, .4, 0 if y > 0 else 180)
        table(m, 0, -1.2, H1, 2.2, 1.0)
        for x, y, z in ((-11, 7.5, H1-.3), (-2.8, 3, H1-.3), (3.5, 3, H1-.3), (-2.8, -5.5, H1-.3), (12.5, -5.5, H1-.3), (-13, -6.8, H1-.3), (-12, -5.8, H2-.35), (-11, 5, H2-.35), (1, 0, H2-.35), (8, 1, H2-.35)):
            pendant(m, x, y, z, 1.2)
    ac(m, -12, -6, H2)
    ac(m, -9.6, -6, H2)
    skylight(m, 5, 5.5, H2, 4, 2.6)
    vent(m, -14, 5, H2, 1.6, .3)
    m.cbox(-10, 5.6, H2, 2.2, 1.2, 1.1, 'wood', .04, col=True)
    m.cbox(2, -7.4, H2, 1.6, 1.6, 1.2, 'wood_light', .04, col=True)
    antenna(m, 16, 9, H2, 5)


# ---------------------------------------------------------------- station hall, 64 x 30 m, front +y (to the square), rail behind it at platform level 9.3
ANCH['station_hall'] = dict(station_door=(0, 17.0, 0, 180), station_inside=(0, 6, .1, 180), station_gallery=(0, -11.5, 4.75, 0), station_platform=(6, -17.6, 9.3, 0), station_roof=(-26, 0, 13.6, 90))
SW, SD, SH, SG, SP = 64, 30, 9.3, 4.75, 9.3


def _station(M):
    lift(M, 'lift_station', 19.4, -12.6, .1, SP, 2.6, 2.6)


@place(extra=_station)
def station_hall(m):
    W, D, H = SW, SD, SH
    P = rect(W, D)
    m.prism(P, -3, 0, 'limestone_dark', top=False)
    x0, x1 = -21, 21            # the vaulted hall; wings stand left and right of it
    arches = [(-16.5, 5.2), (-9.4, 5.2), (0, 9.2), (9.4, 5.2), (16.5, 5.2)]
    front = [(W/2-c-w/2, W/2-c+w/2, 0 if k == 2 else 1.0 if k in (0, 4) else 0, 6.2 if k != 2 else 7.6) for k, (c, w) in enumerate(arches)]
    wing = [(W/2-c-1.1, W/2-c+1.1, z, z+2.6) for c in (-29, -25.2, 25.2, 29) for z in (1.4, 6.0)]
    back = [(W/2+c-w/2, W/2+c+w/2, z0, z1) for c, w, z0, z1 in ((6, 5.2, SP, SP+3.4), (19.4, 2.8, SP, SP+3.4), (-9, 4.2, 5.6, 8.6), (-16, 4.2, 5.6, 8.6), (12.8, 3.0, 5.6, 8.6))]
    Hs = 13.2
    for e, hs in ((2, front+wing), (0, back+[(W/2+c-1.1, W/2+c+1.1, z, z+2.6) for c in (-29, -25.2, 25.2, 29) for z in (1.4, 6.0)])):
        a, b = P[e], P[(e+1) % 4]
        if m.lod == 2:
            with m.edge(a, b):
                m.q(0, W, 0, Hs, 0, 'brick')
                for h in hs:
                    m.q(h[0], h[1], h[2], h[3], -.03, 'facade')
            continue
        wall(m, a, b, 0, Hs, hs, .6, 'brick', 'plaster_white')
        glass = [h for h in hs if h[2] > .5 and not (e == 0 and h[2] == SP)]
        glaze(m, a, b, glass, .6, 'patina', 4, (.33, .66))
        surround(m, a, b, hs, 'limestone', .3, .14, key=True)
        if e == 2:                 # transoms above the open doorways
            for h in hs:
                if h[2] == 0:
                    glaze(m, a, b, [(h[0], h[1], 3.4, h[3])], .6, 'patina', 5, (.45,))
                    with m.edge(a, b):
                        m.box(h[0], h[1], .1, .5, 3.25, 3.45, 'patina')
                        for k in (1, 2):
                            x = h[0]+(h[1]-h[0])*k/3
                            m.box(x-.09, x+.09, .15, .4, 0, 3.3, 'patina', col=True)
    for e in (1, 3):
        a, b = P[e], P[(e+1) % 4]
        hs = holes(6, 2, 1.4, 4.0, D)+holes(6, 2, 6.0, 8.6, D)
        if m.lod == 2:
            with m.edge(a, b):
                m.q(0, D, 0, Hs, 0, 'brick')
                [m.q(*h[:2], *h[2:], -.03, 'facade') for h in hs]
            continue
        wall(m, a, b, 0, Hs, hs, .6, 'brick', 'plaster_white')
        glaze(m, a, b, hs, .6, 'patina', 2)
        surround(m, a, b, hs, 'limestone', .24, .12)
    m.band(P, [(.2, 0), (.2, 1.0), (0, 1.2)], 'limestone_dark')
    m.band(P, STRING(4.9, .16, .35), 'limestone')
    m.band(P, CORN(Hs-.7, .7, 1.0), 'limestone')
    with m.edge(P[2], P[3]):
        for x in [W/2+c for c in (-22.6, 22.6, -12.9, 12.9, -5.6, 5.6)]:
            m.box(x-.5, x+.5, -.4, 0, 0, Hs-.7, 'limestone', .04, skip='k')
        signboard(m, W/2-9, W/2+9, 8.8, 1.5, 'iron_black', 'sign_amber', 31)
        if m.lod < 2:
            for k, (c, w) in enumerate(arches):
                lamp(m, W/2+c+w/2+.7, -.05, 3.6, 1.5) if abs(c) < 17 else None
        # glass canopy over the doors
        for s in range(9):
            x = W/2-14+s*3.5
            m.tube([(x, 0, 6.6 if abs(x-W/2) > 5 else 8.2), (x, -3.6, 4.6)], .05, 'patina', 5)
        m.raw([(W/2-14.2, 0, 4.9), (W/2+14.2, 0, 4.9), (W/2+14.2, -3.8, 4.55), (W/2-14.2, -3.8, 4.55)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'glass_clear')
        m.box(W/2-14.3, W/2+14.3, -3.95, -3.75, 4.4, 4.7, 'patina')
    # wings: floor inside is closed, they only carry the outside
    for s in (-1, 1):
        a = s*x1
        wall(m, (a, -D/2+.6) if s > 0 else (a, D/2-.6), (a, D/2-.6) if s > 0 else (a, -D/2+.6), 0, Hs, [(5, 8, .1, 3.2), (13, 16, .1, 3.2), (21, 24, .1, 3.2)], .4, 'plaster_ochre', 'plaster_ochre')
        for y0, y1 in ((-9.4, -6.4), (-1.4, 1.6), (6.6, 9.6)):
            ya, yb = (y0, y1)
            m.box(*sorted((a+s*1.6, a+s*1.7)), ya-.6, yb+.6, .1, 3.4, 'wood', col=True)
            m.lod < 2 and m.box(*sorted((a+s*1.5, a+s*1.6)), ya, yb, 1.1, 2.4, 'sign_amber' if ya > 0 else 'screen')
            m.box(*sorted((a+s*.5, a+s*1.7)), ya-.6, yb+.6, 3.4, 3.6, 'wood', col=True)
        m.box(*sorted((a, s*W/2)), -D/2+.3, D/2-.3, Hs-.35, Hs, 'paving', col=True)
    for s in (-1, 1):
        parapet(m, [(s*(W/2)-(0 if s > 0 else -11), -D/2), (s*(W/2)+(0 if s < 0 else 0)-(0 if s > 0 else 0), -D/2), (s*W/2, D/2), (s*W/2-s*11, D/2)][:0] or rect(11, D, s*(W/2-5.5), 0), Hs, .9, 'limestone')
    slab(m, rect(W-1.2, D-1.2), .1, .1, 'paving', 'concrete')
    if m.lod < 2:
        for r_ in (7.5, 5.2):
            m.flat(Point(0, 1).buffer(r_, 20).difference(Point(0, 1).buffer(r_-.5, 20)), .108, 'patina')
        m.flat(sbox(-20, -6.2, 20, -5.8), .108, 'copper')
        m.flat(sbox(-20, 12.6, 20, 13.0), .108, 'copper')
    # vault: ribs and bands of glass
    n = 18 if m.lod == 0 else 10 if m.lod == 1 else 6
    prof = [((x1+.4)*math.cos(PI*i/n), Hs-.4+7.4*math.sin(PI*i/n)**.9) for i in range(n+1)]
    ys = np.linspace(-D/2, D/2, 7)
    for i in range(n):
        A, B = prof[i], prof[i+1]
        mid = (i+.5)/n
        mat = 'glass_clear' if .24 < mid < .76 else 'patina'
        for s in (1, -1):
            V = [(A[0], ys[0], A[1]), (A[0], ys[-1], A[1]), (B[0], ys[-1], B[1]), (B[0], ys[0], B[1])]
            m.raw(V if s > 0 else V[::-1], [(0, 1, 2, 3)], mat if s > 0 or mat == 'glass_clear' else 'wood_light')
        if m.c:
            m.c.raw([(A[0], ys[0], A[1]), (A[0], ys[-1], A[1]), (B[0], ys[-1], B[1]), (B[0], ys[0], B[1])], [(0, 1, 2, 3), (3, 2, 1, 0)], 'c')
    if m.lod < 2:
        for y in ys:
            m.tube([(x, y, z-.15) for x, z in prof], .22, 'patina', 6)
        for i in range(2, n-1, 2):
            m.tube([(prof[i][0], -D/2, prof[i][1]-.1), (prof[i][0], D/2, prof[i][1]-.1)], .09, 'patina', 4)
    for y, s in ((D/2-.3, 1), (-D/2+.3, -1)):           # gable windows with a clock
        V = [(x, y, z) for x, z in prof]
        m.raw(V[::1] if s < 0 else V[::-1], [tuple(range(n+1))], 'glass_clear')
        m.raw(V[::-1] if s < 0 else V, [tuple(range(n+1))], 'glass_clear')
        for i in range(2, n-1, 2):
            m.lod < 2 and m.box(prof[i][0]-.08, prof[i][0]+.08, y-.1, y+.1, Hs-.4, prof[i][1], 'patina', skip='b')
        m.box(-x1, x1, y-.3, y+.3, Hs-.6, Hs, 'limestone')
    with m.edge((21, D/2+.05), (-21, D/2+.05)):
        k = 28 if m.lod == 0 else 14
        m.arcs(21, Hs+3.4, 0, 2.0, 0, 360, k, -.3, .3, 'ceramic_white', inner=False)
        m.arcs(21, Hs+3.4, 2.0, 2.35, 0, 360, k, -.45, .35, 'brass')
        for a in range(12):
            q = rad(a*30)
            m.lod == 0 and m.box(21+1.7*math.sin(q)-.06, 21+1.7*math.sin(q)+.06, -.34, -.3, Hs+3.4+1.7*math.cos(q)-.14, Hs+3.4+1.7*math.cos(q)+.14, 'iron_black')
        m.raw([(21-.07, -.36, Hs+3.4), (21+.07, -.36, Hs+3.4), (21+.9, -.36, Hs+4.6), (21+.8, -.36, Hs+4.65)], [(0, 1, 2, 3)], 'iron_black')
        m.raw([(21-.05, -.38, Hs+3.4), (21+.05, -.38, Hs+3.4), (21-1.2, -.38, Hs+4.3), (21-1.25, -.38, Hs+4.2)], [(0, 1, 2, 3)], 'iron_black')
    # clock tower on the left wing
    T = chrect(6.4, 6.4, .8, -W/2+3.8, 9)
    m.prism(T, Hs-.2, 27, 'brick', top=False)
    for z in (17, 21.4, 26.4):
        m.band(T, CORN(z, .35, .6), 'limestone')
    m.prism(offset(T, .5), 27, 27.5, 'limestone', bot=True)
    m.lathe([(3.6, 27.5), (3.4, 28.4), (2.2, 31), (1.0, 32.4), (.9, 34), (.3, 35.6), (.06, 39), (0, 39)], 12, 'patina', -W/2+3.8, 9)
    for a, b in (((-W/2+7, 12.2), (-W/2+.6, 12.2)), ((-W/2+7, 5.8), (-W/2+7, 12.2)), ((-W/2+.6, 12.2), (-W/2+.6, 5.8)), ((-W/2+.6, 5.8), (-W/2+7, 5.8))):
        with m.edge(a, b):
            m.arcs(3.2, 24, 0, 1.7, 0, 360, 20 if m.lod == 0 else 10, -.12, .1, 'lamp_warm' if m.lod < 2 else 'ceramic_white', inner=False)
            m.arcs(3.2, 24, 1.7, 1.95, 0, 360, 20 if m.lod == 0 else 10, -.24, .1, 'brass')
            m.box(3.14, 3.26, -.18, -.12, 24, 25.4, 'iron_black')
            m.box(3.2, 4.1, -.18, -.12, 23.94, 24.06, 'iron_black')
            m.box(2.7, 3.7, -.04, .1, 18.2, 20.6, 'facade')
    if m.c:
        m.c.prism(T, Hs-.2, 27.5, 'c')
        m.c.prism(ngon(3.2, 6, -W/2+3.8, 9), 27.5, 31, 'c')
    # gallery along the back wall, stairs up to the platform
    slab(m, Polygon([(-20.6, -14.4), (17.6, -14.4), (17.6, -9.4), (-20.6, -9.4)]).difference(sbox(-20.6, -14.4, -20.5, -14)), SG, .35, 'wood', 'plaster_white')
    for x in (-19, -13, -7, -1, 5, 11, 17):
        column(m, x, -9.8, .1, SG-.35, .24, 'patina')
    stair(m, -15.5, -2.0, .1, SG, 7.4, 3.0, 180, 'limestone')
    rail(m, [(-13.9, -9.45, SG), (17.5, -9.45, SG)], 1.05)
    rail(m, [(-20.5, -9.45, SG), (-17.1, -9.45, SG)], 1.05)
    rail(m, [(17.5, -9.45, SG), (17.5, -14.3, SG)], 1.05)
    stair(m, -5.6, -13.1, SG, SP, 7.0, 2.4, 270, 'steel_dark', solid=False)
    slab(m, sbox(1.4, -14.4, 10.6, -11.9), SP, .3, 'paving', 'steel_dark')
    rail(m, [(3.0, -11.95, SP), (10.6, -11.95, SP), (10.6, -14.3, SP)], 1.05)
    # platform outside
    slab(m, sbox(-9, -18.5, 31, -15.02), SP, .5, 'paving', 'limestone_dark')
    for x in (-7, 1, 14, 22, 29):
        column(m, x, -16.8, -2, SP-.5, .5, 'limestone')
        m.lathe([(.14, SP), (.1, SP+.4), (.09, SP+3.6)], 8, 'patina', x, -16)
    m.raw([(-9.5, -14.9, SP+4.1), (31.5, -14.9, SP+4.1), (31.5, -18.7, SP+3.7), (-9.5, -18.7, SP+3.7)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'patina')
    m.box(-9.5, 31.5, -18.8, -18.65, SP+3.5, SP+3.9, 'wood')
    m.flat(sbox(-9, -18.4, 31, -18.0), SP+.01, 'ceramic_white')
    rail(m, [(-8.95, -18.45, SP), (-8.95, -15.1, SP)], 1.1)
    rail(m, [(30.95, -15.1, SP), (30.95, -18.45, SP)], 1.1)
    shaft(m, 19.4, -12.6, .1, SP+3.2, 3.0, 3.0)
    slab(m, sbox(17.95, -14.45, 20.85, -14.1), SP, .3, 'paving', 'steel_dark')
    if m.lod < 2:
        for x in (-3, 12, 25):
            m.box(x-1, x+1, -15.9, -15.4, SP+.4, SP+.5, 'wood', col=True)
            m.box(x-.9, x+.9, -15.8, -15.5, SP, SP+.4, 'patina')
        # hall furniture: departure board, ticket desks, benches, kiosk, lamps
        m.box(-6, 6, -9.75, -9.5, 5.95, 8.4, 'iron_black', skip='f')
        m.q(-6, 6, 5.95, 8.4, -9.75, 'steel')      # its back hangs right in front of the gallery
        for i in range(5):
            m.box(-5.7, 5.7, -9.5, -9.46, 6.15+i*.44, 6.42+i*.44, 'sign_amber' if i == 4 else 'iron_black')
            for j in range(9):
                m.box(-5.6+j*1.25, -5.6+j*1.25+m.r.uniform(.5, 1.05), -9.48, -9.44, 6.17+i*.44, 6.36+i*.44, 'sign_amber' if (i+j) % 4 else 'sign_teal')
        for x, y in ((-10, 3), (-10, 7), (10, 3), (10, 7)):
            for s in (-1, 1):
                m.box(x-2, x+2, y+s*.1, y+s*.55, .5, .58, 'wood')
            m.box(x-2, x+2, y-.06, y+.06, .5, 1.1, 'wood')
            for a in (-1.6, 1.6):
                m.box(x+a-.05, x+a+.05, y-.5, y+.5, .1, .5, 'iron_black')
            if m.c:
                m.c.box(x-2, x+2, y-.55, y+.55, .1, .6, 'c')
        P8 = ngon(2.1, 8, 0, 1, PI/8)
        m.prism(P8, .1, 1.1, 'wood', topmat='limestone', col=True)
        for x, y in P8:
            m.box(x*.98-.05, x*.98+.05, 1+(y-1)*.98-.05, 1+(y-1)*.98+.05, 1.1, 2.7, 'brass')
        m.prism(offset(P8, .35), 2.7, 2.85, 'patina', bot=True)
        m.lathe([(.5, 2.85), (.45, 4.2), (.9, 4.3), (.9, 5.4), (.5, 5.6), (0, 5.9)], 12, 'brass', 0, 1)
        for i in range(4):
            a = i*PI/2
            m.lathe([(0, 0), (.36, 0)], 12, 'lamp_warm', 0, 0) if 0 else None
        for x in (-14, 0, 14):
            for y in (-3, 9):
                if x or y > 0:
                    pendant(m, x, y, 13.6, 6.2, .7)
        for x in (-19.6, 19.6):
            planter(m, x-.6, x+.6, 11.2, 13.2, .1, .6, 'ceramic_teal', 'leaf')
        for x in (-3.4, 3.4):
            m.box(x-1, x+1, 13.2, 14.2, .1, .14, 'steel_dark', skip='b') if m.lod == 0 else None


# ---------------------------------------------------------------- tea house at the Weighhouse square, 14 x 13 m, front +y, roof terrace
ANCH['tea_house'] = dict(tea_door=(0, 8.0, 0, 180), tea_inside=(0, 3.2, .1, 180), tea_roof=(-2.6, 2.4, 3.9, 0))


def _tea(M):
    leaf(M, 'door_tea', (-.62, 6.35, .1), 1.24, 2.45, 'wood', 0, hinge=1, glass=True)


@place(extra=_tea)
def tea_house(m):
    W, D, H = 14, 13, 3.8
    P = rect(W, D)
    m.prism(P, -4, 0, 'limestone_dark', top=False)
    door = (W/2-.65, W/2+.65, 0, 2.6)
    f = [door, (1, 5.4, .7, 2.9), (8.6, 13, .7, 2.9)]
    for e in range(4):
        a, b = P[e], P[(e+1) % 4]
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        hs = f if e == 2 else holes(3, 1.5, 1.1, 2.9, L) if e != 3 else holes(3, 1.5, 1.1, 2.9, L, (2,))
        if m.lod == 2:
            with m.edge(a, b):
                m.q(0, L, 0, H, 0, 'plaster_coral')
                [m.q(*h[:2], *h[2:], -.03, 'facade_shop') for h in hs]
            continue
        wall(m, a, b, 0, H, hs, .35, 'plaster_coral', 'wood_light')
        glaze(m, a, b, [h for h in hs if h is not door], .35, 'wood', 4 if e == 2 else 2, (.7,))
        surround(m, a, b, hs, 'wood', .12, .06, e != 2)
    m.band(P, [(.12, 0), (.12, .5), (0, .6)], 'limestone_dark')
    with m.edge(P[2], P[3]):
        for x0, x1 in ((.7, 5.7), (8.3, 13.3)):
            awning(m, x0, x1, 3.2, 1.7, .5, 'fabric_teal', 'fabric_cream')
        signboard(m, 4.6, 9.4, 3.25, .5, 'wood', 'sign_amber', 77)
        lamp(m, 5.95, 0, 2.6)
        lamp(m, 8.05, 0, 2.6)
        # teapot sign above the door
        m.lathe([(0, 4.75), (.5, 4.85), (.72, 5.3), (.5, 5.7), (.16, 5.85), (.1, 6.0), (0, 6.02)], 14, 'copper', 7, .4)
        m.tube([(7.65, .4, 5.2), (8.2, .4, 5.35), (8.4, .4, 5.8)], .1, 'copper', 6)
        m.tube([(6.4, .4, 5.6), (6.0, .4, 5.5), (6.0, .4, 5.1), (6.4, .4, 5.0)], .06, 'copper', 6)
    m.box(-1.2, 1.2, 6.5, 7.2, -.4, .05, 'limestone_dark', .03, skip='b', col=True)
    slab(m, rect(W-.7, D-.7), .1, .1, 'wood', 'concrete')
    slab(m, rect(W, D), H, .3, 'wood', 'wood')
    # outside stair to the roof terrace on the left side
    stair(m, -8.05, 5.6, -.1, H, 7.0, 1.9, 180, 'limestone')
    m.box(-9.0, -7, -3.4, -1.4, H-.3, H, 'limestone', col=True)
    m.box(-8.9, -7.1, -3.3, -1.5, -4, H-.3, 'limestone_dark', col=True)
    r_ = [(-7, 6.3), (-7, .2)]
    rail(m, [(-6.95, -1.3, H), (-6.95, 6.35, H), (6.9, 6.35, H), (6.9, -6.4, H), (-6.95, -6.4, H), (-6.95, -3.5, H)], 1.05)
    rail(m, [(-8.95, -1.4, H), (-8.95, -3.35, H), (-7.0, -3.35, H)], 1.05)
    if m.lod < 2:
        for x in (-5, 1.4):
            for y in (-5, -.6):
                m.box(x-.07, x+.07, y-.07, y+.07, H, H+2.5, 'wood', skip='b')
        for i in range(9):
            x = -5.3+i*.88
            m.box(x-.04, x+.04, -5.4, -.2, H+2.5, H+2.62, 'wood')
        for i in range(12):
            card(m, (m.r.uniform(-5, 1.4), m.r.uniform(-5, -.6), H+2.6), 1.3, 1.3, m.r.uniform(0, 360), 80, 'blossom' if i % 3 == 0 else 'leaf')
        for x, y in ((-3.4, -3.8), (-.4, -3.4), (4.4, 3.6), (4.2, -2)):
            table(m, x, y, H, .9, .9, .74)
            for a in range(3):
                q = a*2.1+x
                chair(m, x+.75*math.cos(q), y+.75*math.sin(q), H, math.degrees(q)-90)
        planter(m, -6.6, -3.4, 5.6, 6.2, H, .45, 'terracotta', 'leaf')
        planter(m, 1, 6.4, 5.6, 6.2, H, .45, 'terracotta', 'leaf')
        # room: bar with tins, tables, stove, lamps
        counter(m, -5.6, 2.4, -3.6, -2.9, .1, 1.1, 'ceramic_teal', 'wood')
        shelf(m, -3.6, -6.0, .1, 3.6, 2.7, .4, 0, 'wood', ('ceramic_white', 'ceramic_teal', 'copper', 'brass'))
        shelf(m, .4, -6.0, .1, 3.6, 2.7, .4, 0, 'wood', ('ceramic_white', 'ceramic_teal', 'copper', 'brass'))
        for x in (-4.6, -3.9, -3.2):
            m.lathe([(0, 1.2), (.16, 1.22), (.2, 1.36), (.12, 1.5), (0, 1.56)], 10, 'copper', x, -3.25)
        m.lathe([(.32, 1.2), (.36, 1.3), (.3, 2.0), (.12, 2.2), (.1, 2.4), (0, 2.4)], 12, 'brass', 1.4, -3.25)
        for x in (-4.6, -3.1, -1.6, -.1, 1.4):
            m.lathe([(.2, .1), (.04, .16), (.04, .74), (.19, .78), (.19, .84), (0, .85)], 9, 'wood', x, -2.2)
        for x, y in ((-4.8, 3.8), (-4.8, .8), (4.8, 4.0), (4.8, 1.0), (4.8, -2.4)):
            table(m, x, y, .1, 1.1, .9, .74)
            chair(m, x-.85, y, .1, 90)
            chair(m, x+.85, y, .1, 270)
            m.lathe([(0, .85), (.1, .86), (.12, .95), (.06, 1.03), (0, 1.05)], 9, 'ceramic_teal', x, y)
        m.lathe([(.5, .1), (.5, .3), (.42, .4), (.42, 1.3), (.2, 1.5), (.12, 1.6), (.12, 3.4)], 12, 'iron_black', 5.8, -5.3)
        m.box(5.55, 6.05, -4.9, -4.86, .5, .9, 'lamp_warm')
        for x, y in ((-4.8, 2.3), (0, 2.5), (4.8, 2.4), (-2, -3.2), (4.8, -2.4)):
            pendant(m, x, y, H-.3, 1.0, .28)
        m.box(-1.6, 1.6, .6, 3.4, .1, .112, 'fabric_awning', skip='b')


# ---------------------------------------------------------------- tenement, 16 x 15 m, front +y: stairwell, the flat that becomes the player's home, roof
FZ = [0, 3.4, 6.6, 9.8, 13.0]
ANCH['tenement'] = dict(home_street=(3.6, 9.4, 0, 180), home_door=(1.0, -1.6, FZ[2]+.02, 90), home_inside=(-2.2, 1.0, FZ[2]+.02, 270), home_bed=(-6.0, -4.6, FZ[2]+.62, 0), home_desk=(-3.0, 5.2, FZ[2]+.02, 0), home_window=(-5.6, 6.2, FZ[2]+.02, 0), home_roof=(-3, 2, FZ[4]+.02, 0),
                        home_slot_1=(-6.9, 1.6, FZ[2]+.02, 90), home_slot_2=(-6.9, -.6, FZ[2]+.02, 90), home_slot_3=(-3.4, -6.7, FZ[2]+.02, 0), home_slot_4=(-1.2, -6.7, FZ[2]+.02, 0), home_slot_5=(-.4, 6.4, FZ[2]+.02, 180), home_slot_6=(-3.6, -1.6, FZ[2]+.02, 0), home_slot_7=(-6.9, 4.4, FZ[2]+.02, 90), home_slot_8=(-.6, 3.2, FZ[2]+.02, 270))


def _home(M):
    leaf(M, 'door_house', (3.0, 7.35, .1), 1.3, 2.5, 'wood', 0, hinge=1)
    leaf(M, 'door_home', (.6, -2.2, FZ[2]), 1.1, 2.3, 'wood', 90, hinge=1)


@place(extra=_home)
def tenement(m):
    W, D, H = 16, 15, FZ[4]
    P = rect(W, D)
    S = dict(wall='brick', trim='limestone', frame='wood_light', w=1.3, h=1.8, rail='iron_black')
    m.prism(P, -4, 0, 'limestone_dark', top=False)
    door = (W/2-3.0-1.35, W/2-3.0, 0, 2.7)
    home = {2: [(9.0, 10.8, FZ[2]+.8, FZ[2]+2.6), (12.4, 14.6, FZ[2]+.5, FZ[2]+2.6)], 3: [(1.2, 2.8, FZ[2]+.8, FZ[2]+2.6), (9.6, 11.2, FZ[2]+.8, FZ[2]+2.6)], 0: [(2, 3.4, FZ[2]+.9, FZ[2]+2.5), (5, 6.4, FZ[2]+.9, FZ[2]+2.5)], 1: []}
    stairw = [(D-6.8, D-5.6, z+1.6, z+2.9) for z in (FZ[1], FZ[2], FZ[3])]
    for e in range(4):
        a, b = P[e], P[(e+1) % 4]
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        if m.lod == 2:
            facade(m, a, b, 0, [3.4, 3.2, 3.2, 3.2], S, 3.2)
            continue
        real = home[e]+([door] if e == 2 else [])+(stairw if e == 1 else [])
        wall(m, a, b, 0, H, real, .35, 'brick', 'plaster_white')
        glaze(m, a, b, home[e]+(stairw if e == 1 else []), .35, 'wood_light', 2, (.62,))
        surround(m, a, b, real, 'limestone', .14, .07)
        with m.edge(a, b):          # painted windows of the neighbours
            n = max(3, round(L/3.1))
            for k, z in enumerate(FZ[:4]):
                for i in range(n):
                    c = L*(i+.5)/n
                    if k == 2 and (e != 2 or c > 8) and e != 1 or any(h[0]-.9 < c < h[1]+.9 and h[2] < z+2.7 and h[3] > z+.8 for h in real) or (e == 0 and k == 0):
                        continue
                    pane(m, c-.65, c+.65, z+.85, z+2.6, -.02, 3.2, 3.2, 'facade', z, e*7)
                    if m.lod == 0:
                        bars(m, c-.65, c+.65, z+.85, z+2.6, -.06, .07, 'wood_light')
                        m.box(c-.8, c+.8, -.14, 0, z+.7, z+.84, 'limestone', skip='k')
                        m.box(c-.8, c+.8, -.1, 0, z+2.62, z+2.84, 'limestone', skip='k')
                    if e == 2 and k in (1, 3) and i % 2 == 0:
                        balcony(m, c-1, c+1, z+.12, 1.1, {**STY, **S}, True) if m.lod == 0 else m.box(c-1, c+1, -1.1, 0, z, z+1, 'iron_black')
            if e == 2:
                m.box(12.0, 15.0, -1.2, 0, FZ[2]-.05, FZ[2]+.1, 'limestone', col=True)
                rail(m, [(12.05, -.05, FZ[2]+.1), (12.05, -1.15, FZ[2]+.1), (14.95, -1.15, FZ[2]+.1), (14.95, -.05, FZ[2]+.1)], 1.0)
                lamp(m, 3.4, 0, 3.0)
                signboard(m, 6.4, 15, 2.95, .4, 'wood', 'sign_coral', 41)
                awning(m, 6.2, 15.2, 2.85, 1.4, .45, 'fabric_awning', 'fabric_cream')
                for c0, c1 in ((6.4, 9.2), (9.6, 12.4), (12.8, 15.2)):
                    pane(m, c0, c1, .5, 2.8, -.03, 3, 3, 'facade_shop')
    m.band(P, [(.12, 0), (.12, .6), (0, .7)], 'limestone_dark')
    m.band(P, STRING(FZ[1]-.2, .12, .25), 'limestone')
    m.band(P, CORN(H-.35, .45, .6), 'limestone')
    # floors; the stairwell lies in x 1.2..7.6, y -7.1..2
    well = sbox(2.6, -4.6, 7.65, 3.4)
    full = Polygon(rect(W-.7, D-.7))
    slab(m, full, .1, .1, 'paving', 'concrete')
    for k in (1, 2, 3):
        slab(m, full.difference(well), FZ[k], .25, 'wood' if k == 2 else 'paving', 'plaster_white')
    slab(m, Polygon(P).difference(well), H, .3, 'paving', 'plaster_white')
    if m.c or m.lod < 2:
        for k in range(4):
            z0, z1 = FZ[k]+(.1 if k == 0 else 0), FZ[k+1]
            zm = (z0+z1)/2
            stair(m, 3.85, -4.6, z0, zm, 5.4, 2.3, 0, 'limestone', solid=False)
            slab(m, sbox(2.6, .8, 7.65, 3.4), zm, .2, 'limestone', 'limestone_dark')
            stair(m, 6.45, .8, zm, z1, 5.4, 2.3, 180, 'limestone', solid=False)
    # stairwell walls: west wall with the doors, north wall towards the front rooms
    west = [(4.9, 6.0, FZ[2], FZ[2]+2.35)]
    wall(m, (.6, 7.15), (.6, -7.15), FZ[1], H-.3, [(8.25, 9.35, FZ[2], FZ[2]+2.35)], .2, 'plaster_sage', 'plaster_white')
    wall(m, (7.65, 3.4), (.8, 3.4), FZ[1], H-.3, (), .2, 'plaster_white', 'plaster_sage')
    wall(m, (.8, 7.15), (.8, -7.15), .1, FZ[1]-.25, (), .2, 'plaster_sage', 'plaster_sage')
    if m.lod < 2:
        for k in (1, 3):              # closed doors of the neighbours
            m.box(.8, .88, -3.4, -2.3, FZ[k], FZ[k]+2.3, 'wood_light')
            m.box(.88, .92, -2.5, -2.44, FZ[k]+1, FZ[k]+1.14, 'brass')
        for i in range(6):
            m.box(.82, 1.0, 5+i*.35-.15, 5+i*.35+.15, 1.2, 1.6, 'brass')
        # the flat: kitchen, bath corner, bed, table. home_slot_* stay free for furniture
        F = FZ[2]
        m.box(-5.4, -2.4, -.4, 3.2, F, F+.012, 'fabric_awning', skip='b')
        counter(m, -5.6, -4.5, 6.4, 7.1, F, .95, 'ceramic_teal', 'wood') if 0 else None
        bed(m, -6.2, -5.6, F, 0) if 0 else bed(m, -6.4, -5.6, F, 180)
        desk(m, -3.0, 6.6, F, 0)
        chair(m, -3.0, 5.9, F, 180)
        counter(m, .0, .55, -6.9, -3.4, F, .95, 'patina', 'wood') if 0 else counter(m, -.15, .5, 4.2, 6.0, F, .95, 'patina', 'wood')
        table(m, -4.0, 1.4, F, 1.2, .9)
        chair(m, -4.9, 1.4, F, 90)
        chair(m, -3.1, 1.4, F, 270)
        for x, y in ((-4, 1.4), (-5.6, -4), (-2.6, -4), (-2, 5)):
            pendant(m, x, y, FZ[3]-.25, .8)
        for k in range(4):
            pendant(m, 5.1, 2.4, FZ[k+1]-.3 if k < 3 else H-.3, .6, .18) if k else None
    # roof: stair house, washing, garden
    for a, b in (((7.7, -4.7), (7.7, 3.5)), ((7.7, 3.5), (2.5, 3.5)), ((2.5, 3.5), (2.5, -4.7))):
        wall(m, a, b, H, H+2.6, (), .2, 'brick', 'plaster_white')
    m.box(2.3, 7.9, -5.3, 3.7, H+2.6, H+2.8, 'patina', col=True)
    parapet(m, P, H, 1.0, 'brick')
    if m.lod < 2:
        from city_quarter import washing
        for x in (-7, 0):
            m.tube([(x, -5.5, H), (x, -5.5, H+2)], .04, 'iron_black', 4)
            m.tube([(x, -4, H), (x, -4, H+2)], .04, 'iron_black', 4)
        washing(m, (-7, -5.5, H+1.95), (0, -5.5, H+1.95), .2)
        washing(m, (-7, -4, H+1.95), (0, -4, H+1.95), .2)
        planter(m, -7.2, -1, 6.2, 7, H, .5, 'wood', 'leaf')
        table(m, -4.4, 4, H, 1.4, .8)
        chair(m, -5.5, 4, H, 90)
        chair(m, -3.3, 4, H, 270)
    tank(m, -5.5, -1, H, 1.1, 1.9)


# ---------------------------------------------------------------- research lab, 30 x 24 m, front +y
ANCH['research_lab'] = dict(lab_door=(0, 14.0, 0, 180), lab_inside=(0, 8.6, .1, 180), lab_core=(0, 4.4, .1, 180), lab_upper=(-8, 0, 5.1, 90), lab_roof=(6, 4, 10.3, 0))


def _lab(M):
    leaf(M, 'door_lab_l', (-1.5, 11.75, .1), 1.5, 2.9, 'ceramic_teal', 0, 'glass', hinge=1, glass=True)
    leaf(M, 'door_lab_r', (1.5, 11.75, .1), 1.5, 2.9, 'ceramic_teal', 0, 'glass', hinge=-1, glass=True)
    lift(M, 'lift_lab', 12.0, -8.6, .1, 10.2, 2.6, 2.6, 'ceramic_white')
    m = MB(0)                     # specimen: Fold shard that hovers and turns
    for i in range(3):
        a = 2*PI*i/3
        r, h = .42, 1.5-.35*i
        c, s = .34*math.cos(a), .34*math.sin(a)
        V = [(c+r*.5*math.cos(2*PI*j/5), s+r*.5*math.sin(2*PI*j/5), 0) for j in range(5)]
        m.raw(V+[(c*1.3, s*1.3, h*.72), (c*.9, s*.9, -h*.55)], [(j, (j+1) % 5, 5) for j in range(5)]+[((j+1) % 5, j, 6) for j in range(5)], 'fold_energy' if i == 0 else 'foldstone')
    o = m.build('spin_shard', None)
    o.data.transform(nx.Matrix.Translation((0, 0, 2.3)))
    M.add(o, 'spin_shard', pivot=(0, 0, 2.3), ao=False)


@place(extra=_lab)
def research_lab(m):
    W, D, H1, H2 = 30, 24, 5.0, 10.2
    P = chrect(W, D, 3)
    m.prism(P, -4, 0, 'concrete', top=False)
    N = len(P)
    for e in range(N):
        a, b = P[e], P[(e+1) % N]
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        fr = abs(a[1]-D/2) < .1 and abs(b[1]-D/2) < .1
        n = max(1, round(L/3))
        hs = [(L*i/n+.18, L*(i+1)/n-.18, z0, z1) for i in range(n) for z0, z1 in ((.5, H1-.6), (H1+.6, H2-.5))]
        door = (L/2-1.55, L/2+1.55, 0, 3.1)
        if fr:
            hs = [h for h in hs if h[2] > 2 or h[1] < door[0]-.05 or h[0] > door[1]+.05]
        if m.lod == 2:
            with m.edge(a, b):
                m.q(0, L, 0, H2, 0, 'ceramic_white')
                [m.q(*h[:2], *h[2:], -.03, 'facade') for h in hs]
            continue
        wall(m, a, b, 0, H2, hs+([door] if fr else []), .3, 'ceramic_white', 'ceramic_white')
        glaze(m, a, b, hs, .3, 'brass', 1, (.75,))
        with m.edge(a, b):
            for i in range(n+1):
                x = L*i/n
                m.box(x-.1, x+.1, -.35, 0, .2, H2+.5, 'brass', skip='k') if m.lod == 0 or i % 2 == 0 else None
            if fr:
                m.box(L/2-3.4, L/2+3.4, -3, 0, 3.4, 3.65, 'ceramic_white', .06, col=True)
                m.box(L/2-3.3, L/2+3.3, -2.9, -.1, 3.36, 3.4, 'lamp_warm', skip='t')
                signboard(m, L/2-4.4, L/2+4.4, H1+.02, .5, 'ceramic_teal', 'sign_teal', 90)
                for s in (-1, 1):
                    m.tube([(L/2+s*3.1, -2.8, 0), (L/2+s*3.1, -2.8, 3.4)], .09, 'brass', 8)
    m.band(P, [(0, H2-.3), (.9, H2-.1), (.9, H2+.25), (0, H2+.3)], 'ceramic_white')
    m.band(P, [(.05, H1-.35), (.2, H1-.3), (.2, H1+.2), (.05, H1+.25)], 'ceramic_teal')
    I_ = Polygon(offset(P, -.3))
    slab(m, I_, .1, .1, 'ceramic_white', 'concrete')
    void = Point(0, 0).buffer(5.6, 16)
    lft = sbox(10.6, -10, 13.4, -7.2)
    st = sbox(-13.6, -9.4, -11, -2.6)
    slab(m, I_.difference(void).difference(lft).difference(st), H1, .3, 'ceramic_white', 'ceramic_white')
    slab(m, Polygon(P).difference(Point(0, 0).buffer(4.2, 16)).difference(lft), H2, .35, 'paving', 'ceramic_white')
    stair(m, -12.3, -9.3, .1, H1, 6.7, 2.3, 0, 'ceramic_white', solid=False)
    k = 28 if m.lod == 0 else 12
    ring = [(5.6*math.cos(2*PI*i/k), 5.6*math.sin(2*PI*i/k), H1) for i in range(k)]
    rail(m, ring, 1.05, 'brass', 'glass', closed=True)
    rail(m, [(-10.95, -2.6, H1), (-10.95, -9.4, H1), (-13.6, -9.4, H1)], 1.05, 'brass', 'glass')
    # dome over the well
    m.lathe([(4.6, H2), (4.6, H2+.6), (4.3, H2+.6)], k, 'ceramic_white')
    m.lathe([(4.3, H2+.6), (3.9, H2+2.0), (2.8, H2+3.2), (1.3, H2+3.9), (0, H2+4.1)], k, 'glass_clear')
    for i in range(8):
        a = 2*PI*i/8
        m.lod < 2 and m.tube([(r*math.cos(a), r*math.sin(a), H2+z) for r, z in ((4.3, .6), (3.9, 2.0), (2.8, 3.2), (1.3, 3.9), (0, 4.1))], .07, 'brass', 5)
    if m.c:
        m.c.prism(ngon(4.4, 10), H2, H2+2, 'c')
    parapet(m, offset(P, .5), H2+.05, .8, 'ceramic_white', 'brass')
    shaft(m, 12, -8.6, .1, H2+3, 3.0, 3.0)
    # the vessel with the shard
    m.lathe([(2.4, .1), (2.4, .5), (1.9, .7), (1.5, .75)], k, 'ceramic_teal')
    m.lathe([(1.5, .75), (1.5, 4.0)], k, 'glass_clear')
    m.lathe([(1.6, 3.9), (1.9, 4.1), (1.6, 4.6), (.5, 4.9), (.16, 5.2), (.16, H2+3.9)], k, 'brass')
    m.lod < 2 and m.lathe([(1.52, .74), (1.6, .8), (1.52, .86)], k, 'sign_teal')
    if m.c:
        m.c.prism(ngon(2.3, 10), .1, .6, 'c')
        m.c.prism(ngon(1.6, 10), .6, 4.8, 'c')
    if m.lod < 2:
        for a in range(4):
            q = PI/4+a*PI/2
            x, y = 4.0*math.cos(q), 4.0*math.sin(q)
            with m.at((x, y, .1), math.degrees(q)+90):
                m.box(-.8, .8, -.3, .3, 0, .95, 'ceramic_white', .04)
                m.raw([(-.75, -.28, .96), (.75, -.28, .96), (.75, .28, 1.3), (-.75, .28, 1.3)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'screen')
                if m.c:
                    m.c.box(-.8, .8, -.3, .3, 0, 1.2, 'c')
        for y in (4.6, 0, -4.6):
            counter(m, 8.4, 12.4, y-.5, y+.5, .1, .92, 'ceramic_teal', 'ceramic_white')
            for i in range(6):
                x = 8.8+i*.65
                m.lathe([(0, 1.02), (.09, 1.02), (.05, 1.18), (.05, 1.3)], 7, m.r.choice(['glass', 'copper', 'ceramic_white']), x, y+m.r.uniform(-.25, .25))
            m.lathe([(.2, .1), (.04, .16), (.04, .66), (.19, .7), (.19, .76), (0, .76)], 9, 'steel', 10.4, y-1)
        for i in range(4):
            y = 7.6-i*2.1
            m.cbox(-12.8, y, .1, 1.0, 1.4, 2.3, 'steel_dark', .03, col=True)
            for j in range(6):
                m.box(-12.29, -12.27, y-.55, y+.55, .35+j*.34, .45+j*.34, 'sign_teal' if (i+j) % 3 else 'sign_amber')
        for x, y in ((-6, -10.6), (0, -10.6), (6, -10.6)):
            shelf(m, x, y, .1, 4, 2.4, .5, 0, 'ceramic_white', ('glass', 'copper', 'ceramic_teal', 'patina'))
        for x, y, a in ((-9.6, 6.6, 0), (-9.6, 3.0, 180), (9.4, 6.6, 0), (9.4, 3, 180)):
            desk(m, x, y, H1, a)
            chair(m, x, y+(.9 if a == 0 else -.9), H1, a)
        sofa(m, 0, -9.8, H1, 2.6, 0, 'fabric_cream')
        table(m, 0, -8.4, H1, 1.4, .7, .45, 'ceramic_white', 'brass')
        for x, y in ((-10, 8), (10, 8), (-10, -5), (10, -3), (0, -9)):
            pendant(m, x, y, H1-.3, .5, .4)
            pendant(m, x, y, H2-.35, .7, .4)
        planter(m, -13, -7, 9.2, 10.4, H2, .5, 'ceramic_white', 'leaf')
        planter(m, 7, 13, 9.2, 10.4, H2, .5, 'ceramic_white', 'leaf')
        for y in (-7, -2.5, 2):
            solar(m, -10, y, H2, 3.6, 1.7)
    antenna(m, 5, -8, H2, 7)


# ---------------------------------------------------------------- Old Post Office, 44 (x) x 40 (y) m, front +y, roof arena 40 x 36 m
ANCH['post_office'] = dict(post_door=(0, 27.0, 0, 180), post_roof=(0, 0, 20.0, 0), post_lift=(24.2, -8, 0, 270))


def _post(M):
    lift(M, 'lift_post', 24.2, -8, .1, 20.0, 2.8, 2.8, 'brass')


@place(extra=_post)
def post_office(m):
    W, D, H = 44, 40, 20
    P = rect(W, D)
    hs = [6.6, 4.4, 4.5, 4.5]
    S = dict(wall='limestone', trim='limestone_dark', frame='wood', w=1.9, h=2.7, rail='patina')
    m.prism(P, -4, 0, 'limestone_dark', top=False)
    for e in range(4):
        facade(m, P[e], P[(e+1) % 4], 0, hs, S, 4.0, lambda k, i, n: ('e' if i == n//2 and e == 2 else 'a') if k == 0 else 'a' if k == 3 else 'w', pil=.7)
    m.band(P, [(.3, 0), (.3, 1.0), (0, 1.2)], 'limestone_dark')
    m.band(P, STRING(6.3, .25, .5), 'limestone_dark')
    m.band(P, CORN(H-1.1, 1.1, 1.2), 'limestone')
    parapet(m, P, H, 1.1)
    flatroof(m, P, H, 'paving')
    if m.lod == 0:
        m.flat(sbox(-18, -16, 18, 16).difference(sbox(-17.6, -15.6, 17.6, 15.6)), H+.008, 'copper')
        m.flat(Point(0, 0).buffer(7, 24).difference(Point(0, 0).buffer(6.5, 24)), H+.008, 'copper')
        m.flat(Point(0, 0).buffer(3, 24).difference(Point(0, 0).buffer(2.6, 24)), H+.008, 'patina')
    # portico with six columns, steps and a letter in stone
    for i in range(6):
        x = -12.5+i*5
        n = 16 if m.lod == 0 else 8
        m.lathe([(1.0, 1.0), (1.0, 1.3), (.8, 1.6), (.7, 2), (.62, 12.2), (.9, 12.8), (1.05, 13.0), (1.05, 13.3)], n, 'limestone', x, 24.4)
        if m.c:
            m.c.cyl(x, 24.4, 0, 13.3, .72, 'c', 7)
    for k in range(6):
        m.box(-15.5-k*.0, 15.5+k*.0, 20, 26.8-k*.34+.0, k*.166-.6 if k == 0 else k*.166, (k+1)*.166, 'limestone_dark', skip='b')
    if m.c:
        m.c.raw([(-15.5, 27, 0), (15.5, 27, 0), (15.5, 25.0, 1.0), (-15.5, 25.0, 1.0), (15.5, 20, 1.0), (-15.5, 20, 1.0)], [(1, 0, 3, 2), (2, 3, 5, 4)], 'c')
        for s in (-1, 1):
            m.c.box(*sorted((s*15.5, s*15.6)), 20, 25, 0, 1, 'c')
    m.box(-14.4, 14.4, 20, 25.6, 13.3, 14.8, 'limestone', .05, col=True)
    V = [(-14.8, 25.9, 14.8), (14.8, 25.9, 14.8), (0, 25.9, 18.6), (-14.8, 20, 14.8), (14.8, 20, 14.8), (0, 20, 18.6)]
    m.raw(V, [(1, 0, 2), (0, 3, 5, 2), (4, 1, 2, 5)], 'limestone')
    if m.c:
        m.c.raw(V, [(1, 0, 2), (0, 3, 5, 2), (4, 1, 2, 5)], 'c')
    with m.edge((14.8, 25.92), (-14.8, 25.92)):
        c = 14.8
        m.box(c-2, c+2, -.18, 0, 15.3, 17.2, 'patina', .04)
        m.raw([(c-2, -.2, 17.2), (c, -.24, 16.1), (c+2, -.2, 17.2)], [(0, 1, 2)], 'brass')
        m.lathe([(0, 0), (.3, 0)], 8, 'brass') if 0 else None
    with m.edge((14.4, 25.62), (-14.4, 25.62)):
        signboard(m, 3, 25.8, 13.6, .9, 'limestone_dark', 'sign_amber', 60)
    # roof: low cover at the edge of the arena, dead letter boxes, mail chutes, two lanterns
    for x, y, w, d, h in ((-19.4, -10, 1.6, 5, 1.3), (19.4, 9, 1.6, 5, 1.3), (-10, 18, 5, 1.4, 1.3), (10, -18, 5, 1.4, 1.3), (-19, 14, 2.4, 2.4, 2.6), (19, -17, 2.4, 2.4, 2.6)):
        m.cbox(x, y, H, w, d, h, 'patina' if h > 2 else 'limestone', .06, col=True)
        m.cbox(x, y, H+h, w+.2, d+.2, .14, 'brass' if h > 2 else 'limestone_dark', .03)
    for s in (-1, 1):
        m.lathe([(.5, H), (.4, H+.4), (.16, H+.6), (.12, H+4), (.5, H+4.2)], 9, 'patina', s*20, s*18.6)
        m.lathe([(.12, H+4.1), (.42, H+4.4), (.42, H+5), (.1, H+5.4)], 9, 'lamp_warm', s*20, s*18.6)
        m.lathe([(.5, H+5.0), (.1, H+5.6), (.03, H+6.4), (0, H+6.4)], 9, 'patina', s*20, s*18.6)
    # lift on the east side
    shaft(m, 24.2, -8, 0, H+3.2, 3.2, 3.2)
    m.box(22.0, 22.9, -9.4, -6.6, H-.2, H, 'steel_dark', col=True)
    if m.c:
        m.c.prism(P, -4, H, 'c')


# ---------------------------------------------------------------- cistern house: entrance to the Undercroft
ANCH['cistern_house'] = dict(undercroft_door=(0, 7.8, 0, 180))


def _cistern(M):
    leaf(M, 'door_cistern_l', (-1.2, 6.12, .05), 1.2, 2.7, 'patina', 0, 'iron_black', hinge=1)
    leaf(M, 'door_cistern_r', (1.2, 6.12, .05), 1.2, 2.7, 'patina', 0, 'iron_black', hinge=-1)


@place(extra=_cistern)
def cistern_house(m):
    P = ngon(5.6, 8, a0=PI/8)
    n = 24 if m.lod == 0 else 8
    m.prism(P, -4, 4.2, 'limestone_dark', col=True)
    for i in range(8):
        x, y = P[i]
        m.box(x*.99-.35, x*.99+.35, y*.99-.35, y*.99+.35, -1, 4.2, 'limestone')
        a, b = P[i], P[(i+1) % 8]
        if i != 1:
            with m.edge(a, b):
                L = math.hypot(b[0]-a[0], b[1]-a[1])
                m.arcs(L/2, 2.0, 0, 1.1, 0, 180, 8, -.02, .1, 'iron_black', inner=False)
                m.q(L/2-1.1, L/2+1.1, .8, 2.0, -.02, 'iron_black')
                m.lod == 0 and m.arcs(L/2, 2.0, 1.1, 1.35, 0, 180, 8, -.1, 0, 'limestone')
    m.lathe([(6.1, 4.1), (6.1, 4.5), (5.2, 4.9), (4.4, 6.6), (2.6, 8.0), (.8, 8.6), (.8, 9.6), (0, 10.2)], n, 'patina')
    for i in range(8):
        a = 2*PI*i/8+PI/8
        m.lod < 2 and m.tube([(r*math.cos(a), r*math.sin(a), z) for r, z in ((5.25, 4.9), (4.45, 6.6), (2.65, 8.0), (.8, 8.6))], .09, 'copper', 5)
    m.box(-2.0, 2.0, 4.9, 6.2, -1, 3.6, 'limestone', .05, col=True)
    m.raw([(-2.3, 6.4, 3.6), (2.3, 6.4, 3.6), (0, 6.4, 4.8), (-2.3, 4.8, 3.6), (2.3, 4.8, 3.6), (0, 4.8, 4.8)], [(1, 0, 2), (0, 3, 5, 2), (4, 1, 2, 5)], 'limestone')
    with m.edge((2, 6.2), (-2, 6.2)):
        m.arcs(2, 4.02, .0, .34, 0, 360, 14, -.28, 0, 'brass')
        for s in (-1, 1):
            lamp(m, 2+s*1.6, -.02, 2.6)
    if m.lod < 2:                      # water spouts that feed two basins
        for s in (-1, 1):
            m.lathe([(1.0, -.5), (1.0, .55), (.85, .55), (.85, .4)], 12, 'limestone', s*4.6, 5.2)
            m.lathe([(.86, .42), (0, .42)], 12, 'glass', s*4.6, 5.2)
            if m.c:
                m.c.cyl(s*4.6, 5.2, -.5, .55, .95, 'c', 8)


# ---------------------------------------------------------------- metro passage, reached from the station square; own space, straight tunnel along y
ANCH['metro_passage'] = dict(metro_origin=(0, 0, 0, 0), metro_in=(0, -25.5, .1, 0), metro_out=(0, 25.5, .1, 180), metro_center=(0, 0, .1, 0))


def _metro(M):
    m = MB(0)                       # an old train that was never sent out again
    L = 18
    m.box(-1.35, 1.35, -L/2, L/2, .1, 2.7, 'fabric_teal' if 0 else 'patina', .25)
    m.box(-1.37, 1.37, -L/2+.6, L/2-.6, 1.1, 2.1, 'glass')
    m.box(-1.38, 1.38, -L/2+.3, L/2-.3, .85, 1.0, 'brass')
    for y in (-6, -2, 2, 6):
        for s in (-1, 1):
            m.box(*sorted((s*1.36, s*1.41)), y-.6, y+.6, .2, 2.3, 'copper')
    for y in (-6.4, 6.4):
        m.box(-1.0, 1.0, y-1, y+1, -.5, .1, 'steel_dark')
    for s in (-1, 1):
        m.box(s*.7-.2, s*.7+.2, L/2-.02, L/2+.05, .5, .8, 'lamp_warm')
    o = m.build('train', 35)
    o.data.transform(nx.Matrix.Translation((-5.6, 6, -.6)))
    M.add(o, 'train', pivot=(-5.6, 6, -.6), collider='box')


@place(2, 2.0, extra=_metro)
def metro_passage(m):
    L = 56
    n = 14 if m.lod == 0 else 8
    pr = [(9.2*math.cos(PI*i/n), 1.0+5.6*math.sin(PI*i/n)) for i in range(n+1)]
    G = [[(x, y, z) for x, z in pr] for y in np.linspace(-L/2, L/2, 8)]
    m.sheet(G, 'ceramic_white', flip=True)
    for y in np.linspace(-L/2, L/2, 8):
        m.tube([(x*.985, y, z-.05) for x, z in pr], .16, 'ceramic_teal', 5)
    for s in (-1, 1):
        m.box(*sorted((s*9.2, s*9.5)), -L/2, L/2, -1.2, 1.0, 'ceramic_teal', col=True)
    m.box(-3.4, 9.2, -L/2, L/2, -1.2, .1, 'paving', col=True)
    m.box(-9.2, -3.4, -L/2, L/2, -1.4, -1.0, 'concrete_dark', col=True)
    m.flat(sbox(-3.4, -L/2, -3.0, L/2), .11, 'ceramic_white')
    for x in (-6.3, -4.9):
        m.box(x-.06, x+.06, -L/2, L/2, -1.0, -.85, 'steel')
    for i in range(int(L/1.1)):
        m.lod == 0 and m.box(-7, -4.2, -L/2+i*1.1, -L/2+i*1.1+.35, -1.02, -.93, 'wood', skip='b')
    for y, s in ((-L/2, 1), (L/2, -1)):
        V = [(x, y, z) for x, z in pr]
        m.raw(V if s < 0 else V[::-1], [tuple(range(n+1))], 'limestone_dark')
        m.box(-9.2, 9.2, min(y, y-s*.4), max(y, y-s*.4), -1.4, 6.8, 'limestone_dark', col=True)
        m.box(-1.6, 1.6, min(y, y+s*.12), max(y, y+s*.12), .1, 3.0, 'iron_black')
        m.box(-1.9, 1.9, min(y, y+s*.2), max(y, y+s*.2), 3.0, 3.5, 'sign_amber' if y < 0 else 'sign_teal')
        m.raw([(-9.2, y+s*.02, -1), (-3.4, y+s*.02, -1), (-3.4, y+s*.02, 3.2), (-9.2, y+s*.02, 3.2)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'iron_black')
    if m.c:
        m.c.sheet([r[::2] for r in (G[0], G[-1])], 'c')
        m.c.sheet([r[::2] for r in (G[0], G[-1])], 'c', flip=True)
    for y in (-18, -9, 0, 9, 18):
        column(m, 3.4, y, .1, 6.2, .32, 'ceramic_teal')
        m.lod < 2 and m.box(3.05, 3.75, y-.35, y+.35, 2.4, 2.75, 'lamp_warm')
    if m.lod < 2:
        for y in (-13, 4, 14):
            m.box(8.2, 8.9, y-1.2, y+1.2, .5, .6, 'wood', col=True)
            m.box(8.3, 8.8, y-1.1, y+1.1, .1, .5, 'patina')
        for y in (-20, -5, 10, 22):
            m.box(9.0, 9.1, y-1.4, y+1.4, 1.2, 2.8, 'fabric_awning' if y % 4 else 'fabric_teal')
            m.box(8.98, 9.12, y-1.5, y+1.5, 1.1, 1.2, 'brass')
        counter(m, 6.4, 8.8, 19, 20, .1, 1.1, 'patina', 'wood')
        shelf(m, 7.6, 21.4, .1, 2.6, 2.2, .4, 0)
        for x, y in ((6, -23), (7.5, -22), (5.5, 24)):
            m.cbox(x, y, .1, .9, .9, .8, 'wood', .03, col=True)


# ---------------------------------------------------------------- the Undercroft: flooded cistern, own space. y runs from the entrance (-) to the Fold engine (+)
ANCH['undercroft'] = dict(undercroft_origin=(0, 0, 0, 0), undercroft_start=(-3, -46, 1.0, 0), undercroft_valve_1=(-29, -12, 1.0, 270), undercroft_valve_2=(29, 2, 1.0, 90), undercroft_valve_3=(-29, 24, 4.0, 270), undercroft_mirror_1=(-14, -22, 1.0, 45), undercroft_mirror_2=(14, -8, 1.0, 315), undercroft_mirror_3=(-14, 8, 1.0, 135), undercroft_mirror_4=(14, 24, 4.0, 225), undercroft_engine=(0, 27, 1.0, 0), undercroft_exit=(0, 47, 4.0, 180))
UW, UD, UTOP = 80, 116, 19.0
WALKS = [   # (x0, y0, x1, y1), level
    ((-5, -54, 5, -36), 1), ((-34, -27, 34, -17), 1), ((-34, -17, -24, 14), 1), ((24, -17, 34, 14), 1), ((-20, -17, -9, 14), 1), ((9, -17, 20, 2), 1), ((-12, 15, 12, 36), 1), ((-35, 17, -20, 31), 4), ((9.5, 15.5, 20, 31), 4), ((-9, 41, 9, 56), 4)]


def walks():
    """Union of the walkways per level."""
    lo = unary_union([sbox(*b) for b, z in WALKS if z == 1])
    hi = unary_union([sbox(*b) for b, z in WALKS if z == 4])
    return lo.difference(hi), hi


@place(2, 3.0)
def undercroft(m):
    W, D, T = UW, UD, UTOP
    r = m.r
    m.box(-W/2, W/2, -D/2, D/2, -3.6, -3.2, 'moss_wet', col=True)
    # dark shell behind the vaults, so that no gap between them shows daylight
    m.raw([(x, y, z) for z in (-3.7, T+9) for x, y in ((-W/2-1.6, -D/2-1.6), (W/2+1.6, -D/2-1.6), (W/2+1.6, D/2+1.6), (-W/2-1.6, D/2+1.6))], [(1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)], 'seabed')
    slab(m, Polygon(rect(W+3.2, D+3.2)).difference(Point(0, 26.5).buffer(15.4, 8)), T+9, .2, 'seabed', 'seabed', col=False)
    lo, hi = walks()
    for g, z in ((lo, 1.0), (hi, 4.0)):
        for p in g.geoms if hasattr(g, 'geoms') else [g]:
            ring = list(shapely.geometry.polygon.orient(p, 1).exterior.coords)[:-1]
            m.flat(p, z, 'stone_wet')
            for a, b in zip(ring, ring[1:]+ring[:1]):
                m.raw([(*a, -3.3), (*b, -3.3), (*b, z), (*a, z)], [(0, 1, 2, 3)], 'limestone_dark')
                L = math.hypot(b[0]-a[0], b[1]-a[1])
                with m.edge(a, b):
                    m.box(0, L, -.12, .35, z-.22, z+.05, 'limestone', skip='k')
                    m.lod == 0 and m.box(0, L, -.05, .02, z-1.6, z-1.35, 'copper', skip='k')
                if m.c:
                    m.c.raw([(*a, -3.3), (*b, -3.3), (*b, z), (*a, z)], [(0, 1, 2, 3)], 'c')
            if m.c:
                m.c.flat(p, z, 'c')
    # stairs between the levels
    stair(m, -27, 11.4, 1, 4, 5.6, 4, 0, 'limestone', handrail=None)
    stair(m, 5.0, 28.0, 1, 4, 4.5, 3.4, 270, 'limestone', handrail=None)
    stair(m, 0, 35.8, 1, 4, 5.4, 4, 0, 'limestone', solid=True, handrail=None)
    # outer walls with blind arches, niches and pipes
    for (a, b, L) in (((W/2, -D/2), (W/2, D/2), D), ((-W/2, D/2), (-W/2, -D/2), D), ((-W/2, -D/2), (W/2, -D/2), W), ((W/2, D/2), (-W/2, D/2), W)):
        with m.edge(b, a):
            n = round(L/9.67)
            w = L/n
            m.q(0, L, -3.3, T+4, .9, 'limestone_dark')
            for i in range(n+1):
                m.box(i*w-1.1, i*w+1.1, -.2, .9, -3.3, T-7, 'limestone', skip='kb')
            for i in range(n):
                m.arcs(i*w+w/2, T-7, w/2-1.1, w/2+.4, 0, 180, 12 if m.lod == 0 else 6, -.2, .9, 'limestone')
                if m.lod == 0 and i % 3 == 1:
                    m.lathe([(.35, 3.2), (.5, 3.5), (.3, 4.4), (0, 4.5)], 8, 'brass', i*w+w/2, .3)
                    m.lathe([(.12, 3.5), (.3, 3.8), (.22, 4.3), (0, 4.5)], 8, 'lamp_warm', i*w+w/2, .1)
            for z in (T-4.4, T-3.6):
                m.tube([(0, .3, z), (L, .3, z)], .24, 'copper' if z > T-4 else 'patina', 7)
        if m.c:
            with m.edge(b, a):
                m.c.box(0, L, 0, 1.4, -3.4, T+4, 'c')
    # columns and ribbed vaults on a 13.33 x 14.5 m grid
    gx, gy = np.linspace(-W/2, W/2, 7), np.linspace(-D/2, D/2, 9)
    keep = [(x, y) for x in gx[1:-1] for y in gy[1:-1] if not (abs(x) < 8 and 12 < y < 40)]
    n = 14 if m.lod == 0 else 7
    for x, y in keep:
        m.lathe([(1.7, -3.3), (1.7, -.4), (1.35, .1), (1.0, .8), (.92, 8.5), (1.2, 9.2), (1.7, 9.8), (1.9, 10.0), (1.9, 10.5)], n, 'limestone', x, y)
        m.lod == 0 and m.lathe([(1.0, 8.2), (1.1, 8.35), (.98, 8.5)], n, 'patina', x, y)
        if m.c:
            m.c.cyl(x, y, -3.3, 10.5, 1.0, 'c', 7)
    dx, dy = gx[1]-gx[0], gy[1]-gy[0]
    k = 6 if m.lod == 0 else 3
    zv = lambda u, v: 10.5+7.6*max(math.sin(PI*u)**.7 if 0 < u < 1 else 0, math.sin(PI*v)**.7 if 0 < v < 1 else 0)
    for x in gx[:-1]:
        for y in gy[:-1]:
            if abs(x+dx/2) < 14 and 12 < y+dy/2 < 41:
                continue
            S_ = [[(x+dx*i/k, y+dy*j/k, zv(i/k, j/k)) for i in range(k+1)] for j in range(k+1)]
            m.sheet(S_, 'concrete_dark', flip=True)
            if m.lod == 0:
                for c in (((0, 0), (1, 1)), ((1, 0), (0, 1))):
                    m.tube([(x+dx*(c[0][0]+(c[1][0]-c[0][0])*t), y+dy*(c[0][1]+(c[1][1]-c[0][1])*t), zv(t, t)-.1) for t in np.linspace(0, 1, 9)], .22, 'limestone', 5)
    # the open well above the engine: a round shaft with daylight
    R0 = 15.5
    kk = 28 if m.lod == 0 else 14
    m.lathe([(R0, T+18), (R0, T-1)], kk, 'limestone_dark', 0, 26.5)
    m.lathe([(R0, T-1), (R0+1, T-1.2)], kk, 'limestone', 0, 26.5)
    cover = sbox(-20, 7, 20, 44).difference(Point(0, 26.5).buffer(R0+.4, 8))
    for V in [q for q in [cover]]:
        c = MB(0)
        c.flat(V, 0, 'c')
        for f in c.F:
            q = np.concatenate(c.P)[list(f)]
            m.raw([(p[0], p[1], T-1.1) for p in q[::-1]], [tuple(range(len(q)))], 'concrete_dark')
    m.lathe([(R0+.2, T+17), (0, T+17.5)], kk, 'lamp_moon' if 0 else 'lamp_warm', 0, 26.5) if 0 else None
    for i in range(12):
        a = 2*PI*i/12
        m.lod == 0 and m.box(R0*math.cos(a)-.3, R0*math.cos(a)+.3, 26.5+R0*math.sin(a)-.3, 26.5+R0*math.sin(a)+.3, T-1, T+17, 'patina')
    for z in (T+3, T+8, T+13):
        m.lathe([(R0-.02, z), (R0-.7, z+.2), (R0-.7, z+.5), (R0-.02, z+.7)], kk, 'patina', 0, 26.5)
    if m.c:
        m.c.box(-W/2, W/2, -D/2, D/2, T+18, T+19, 'c')
    # engine dais, broken masonry, moss, chains
    m.prism(ngon(8.5, 16, 0, 27), 1.0, 1.02, 'patina', sides=False)
    for i in range(16):
        a = 2*PI*i/16
        m.lod == 0 and m.raw([(8.4*math.cos(a-.03), 27+8.4*math.sin(a-.03), 1.03), (8.4*math.cos(a+.03), 27+8.4*math.sin(a+.03), 1.03), (5*math.cos(a+.05), 27+5*math.sin(a+.05), 1.03), (5*math.cos(a-.05), 27+5*math.sin(a-.05), 1.03)], [(0, 1, 2, 3)], 'brass')
    for i in range(46 if m.lod == 0 else 14):
        x, y = r.uniform(-W/2+2, W/2-2), r.uniform(-D/2+2, D/2-2)
        q = Point(x, y)
        if lo.buffer(1.2).contains(q) or hi.buffer(1.2).contains(q):
            continue
        with m.at((x, y, -3.3), r.uniform(0, 360)):
            m.box(-r.uniform(.4, 1.4), r.uniform(.4, 1.2), -.5, .6, 0, r.uniform(.6, 2.6), r.choice(['limestone_dark', 'moss_wet', 'limestone_dark']), .05)
    if m.lod == 0:
        for x, y in ((-20, -30), (20, -30), (-7, -40), (7, -40), (-30, 5), (30, 8), (-20, 36), (20, 38)):
            hang(m, x-1.2, x+1.2, y, r.uniform(9, 11), r.uniform(2.5, 5), 'leaf_dark')
    m.box(-2.4, 2.4, 56.6, 57.2, 4, 8.6, 'patina', .05, col=True)
    m.box(-1.9, 1.9, 56.5, 56.62, 4, 8.1, 'iron_black')
    m.box(-2.4, 2.4, -57.2, -56.6, 1, 5.4, 'patina', .05, col=True)
    m.box(-1.9, 1.9, -56.62, -56.5, 1, 4.9, 'iron_black')


# ---------------------------------------------------------------- movable parts of the Undercroft, each its own model with named nodes
PARTS = {}


def part(f):
    PARTS[f.__name__] = f
    return f


@part
def uc_mirror(M):
    """Mirror on a turntable. Node `turn` rotates about the vertical axis, socket `ray` sits in the middle of the glass."""
    m = MB(0)
    m.lathe([(1.1, 0), (1.1, .12), (.8, .2), (.75, .4)], 18, 'limestone')
    m.lathe([(.78, .22), (.84, .27), (.78, .32)], 18, 'brass')
    M.add(m.build('base', 35), 'base', collider='convex')
    m = MB(0)
    m.lathe([(.7, 0), (.7, .1), (.2, .16), (.16, .5)], 16, 'patina')
    for s in (-1, 1):
        m.tube([(0, 0, .45), (s*.8, 0, .8), (s*1.1, 0, 1.6)], .07, 'brass', 7)
    k = 24
    C_ = [(1.0*math.cos(2*PI*i/k), 1.6+1.0*math.sin(2*PI*i/k)) for i in range(k)]
    m.raw([(x, .05, z) for x, z in C_], [tuple(range(k))[::-1]], 'steel')
    m.raw([(x, -.05, z) for x, z in C_], [tuple(range(k))], 'copper')
    m.tube([(x, 0, z) for x, z in C_+C_[:1]], .09, 'brass', 7)
    for i in range(6):
        a = 2*PI*i/6+.3
        m.lathe([(0, 0), (.1, 0)], 4, 'brass') if 0 else m.cbox(1.08*math.cos(a), 0, 1.6+1.08*math.sin(a)-.08, .16, .2, .16, 'copper', .03)
    o = m.build('turn', 35)
    o.data.transform(nx.Matrix.Translation((0, 0, .4)))
    M.add(o, 'turn', pivot=(0, 0, .4), collider='convex')
    M.socket('ray', (0, .1, 2.0), parent='turn')


@part
def uc_valve(M):
    """Water valve: pipe stand, node `wheel` turns about y (towards the player), node `needle` shows the level."""
    m = MB(0)
    m.box(-.7, .7, -.5, .3, 0, .25, 'limestone', .04)
    m.tube([(-1.6, -.35, 0), (-1.6, -.35, 1.1), (1.6, -.35, 1.1), (1.6, -.35, 0)], .3, 'copper', 12)
    for x in (-.8, .8):
        m.tube([(x-.08, -.35, 1.1), (x+.08, -.35, 1.1)], .4, 'patina', 12)
    m.lathe([(.42, .8), (.5, 1.0), (.5, 1.3), (.3, 1.6), (.2, 1.9), (0, 1.95)], 14, 'patina', 0, -.35)
    m.tube([(0, -.2, 1.15), (0, .32, 1.15)], .07, 'steel', 8)
    m.tube([(.9, -.35, 1.4), (.9, -.35, 1.9)], .06, 'copper', 7)
    m.tube([(.9, -.42, 2.1), (.9, -.2, 2.1)], .26, 'brass', 16)
    m.tube([(.9, -.21, 2.1), (.9, -.185, 2.1)], .21, 'ceramic_white', 16)
    M.add(m.build('body', 35), 'body', collider='convex')
    m = MB(0)
    k = 20
    m.tube([(.52*math.cos(2*PI*i/k), 0, .52*math.sin(2*PI*i/k)) for i in range(k+1)], .05, 'fabric_awning', 7)
    for i in range(5):
        a = 2*PI*i/5
        m.tube([(0, 0, 0), (.5*math.cos(a), 0, .5*math.sin(a))], .035, 'steel', 5)
    m.tube([(0, -.08, 0), (0, .08, 0)], .1, 'brass', 10)
    o = m.build('wheel', 35)
    o.data.transform(nx.Matrix.Translation((0, .36, 1.15)))
    M.add(o, 'wheel', pivot=(0, .36, 1.15))
    m = MB(0)
    m.raw([(-.02, 0, 0), (.02, 0, 0), (0, 0, .18)], [(0, 1, 2), (2, 1, 0)], 'fabric_awning')
    o = m.build('needle', None)
    o.data.transform(nx.Matrix.Translation((.9, -.18, 2.1)))
    M.add(o, 'needle', pivot=(.9, -.18, 2.1), ao=False)


@part
def uc_platform(M):
    """Moving stone platform 4.4 x 4.4 m, top at z=0."""
    m = MB(0)
    m.box(-2.2, 2.2, -2.2, 2.2, -.5, 0, 'limestone', .1)
    m.box(-1.9, 1.9, -1.9, 1.9, 0, .015, 'stone_wet', skip='b')
    for a in (-1, 1):
        for b in (-1, 1):
            m.cbox(a*1.85, b*1.85, -.7, .5, .5, .72, 'patina', .05)
    m.lathe([(1.2, -.5), (.9, -.9), (.3, -1.1), (0, -1.1)], 12, 'copper')
    m.lathe([(.5, -1.05), (0, -1.2)], 12, 'fold_energy')
    M.add(m.build('platform', 35), 'platform', collider='convex')


@part
def uc_gate(M):
    """Sluice gate 4 m wide, node `gate` moves up by 3 m."""
    m = MB(0)
    for s in (-1, 1):
        m.box(*sorted((s*2.0, s*2.6)), -.5, .5, 0, 7, 'limestone', .05)
    m.box(-2.6, 2.6, -.5, .5, 6.4, 7.2, 'limestone_dark', .05)
    M.add(m.build('frame', 35), 'frame', collider='mesh')
    m = MB(0)
    m.box(-2.05, 2.05, -.12, .12, 0, 3.2, 'patina')
    for x in (-1.4, -.5, .5, 1.4):
        m.box(x-.09, x+.09, -.2, .2, 0, 3.2, 'copper')
    for z in (.4, 1.6, 2.8):
        m.box(-2.05, 2.05, -.17, .17, z, z+.14, 'iron_black')
    M.add(m.build('gate', 35), 'gate', collider='convex')


@part
def fold_engine(M):
    """The Fold engine: a pre-war machine of three nested rings around a dark core. Nodes ring_a, ring_b, ring_c, core, petals."""
    m = MB(0)
    n = 36
    m.lathe([(4.6, 0), (4.6, .35), (4.2, .5), (3.6, .55), (3.2, .9), (2.2, 1.1), (1.7, 1.8), (1.2, 2.2), (0, 2.25)], n, 'patina')
    m.lathe([(4.25, .5), (4.33, .56), (4.25, .62)], n, 'brass')
    m.lathe([(3.25, .9), (3.34, .97), (3.25, 1.04)], n, 'fold_energy')
    for i in range(6):
        a = 2*PI*i/6
        c, s = math.cos(a), math.sin(a)
        m.tube([(4.2*c, 4.2*s, .3), (5.0*c, 5.0*s, 2.4), (4.9*c, 4.9*s, 5.2), (3.9*c, 3.9*s, 7.6), (2.4*c, 2.4*s, 9.0)], .3, 'limestone', 8, radii=[.55, .42, .36, .3, .2])
        m.tube([(4.5*c-.3*s, 4.5*s+.3*c, .5), (5.25*c, 5.25*s, 3.0), (4.5*c, 4.5*s, 6.6)], .07, 'copper', 6)
        m.lathe([(0, 0), (.32, .1), (.32, .5), (0, .62)], 8, 'brass', 0, 0) if 0 else m.cbox(5.05*c, 5.05*s, 2.6, .7, .7, .7, 'brass', .12)
    m.lathe([(2.5, 8.8), (2.7, 9.0), (2.5, 9.4), (1.6, 9.7), (.6, 10.4), (.2, 12.6), (0, 12.6)], n, 'patina')
    for i in range(12):
        a = 2*PI*(i+.5)/12
        m.tube([(3.0*math.cos(a), 3.0*math.sin(a), .95), (1.75*math.cos(a), 1.75*math.sin(a), 1.7)], .1, 'copper', 5)
    M.add(m.build('frame', 35), 'frame', collider='mesh')
    Z = 5.2

    def ring(name, r, w, mat, mat2, studs, glow):
        m = MB(0)
        k = 48
        for i in range(k):
            if i % (k//4) == 0 and name != 'ring_a':
                continue
            a, b = 2*PI*i/k, 2*PI*(i+1)/k
            q = lambda t, rr, zz: (rr*math.cos(t), rr*math.sin(t), zz)
            V = [q(a, r, -w), q(b, r, -w), q(b, r, w), q(a, r, w), q(a, r-.22, -w*.7), q(b, r-.22, -w*.7), q(b, r-.22, w*.7), q(a, r-.22, w*.7)]
            m.raw(V, [(0, 1, 2, 3), (5, 4, 7, 6), (1, 0, 4, 5), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6)], mat)
        for i in range(studs):
            a = 2*PI*(i+.5)/studs
            with m.at((0, 0, 0), math.degrees(a)):
                m.box(r-.02, r+.12, -.16, .16, -w*.6, w*.6, mat2, .03)
                m.box(r+.12, r+.14, -.07, .07, -w*.35, w*.35, glow)
        o = m.build(name, 35)
        o.data.transform(nx.Matrix.Translation((0, 0, Z)))
        M.add(o, name, pivot=(0, 0, Z), ao=False)
    ring('ring_a', 3.3, .34, 'brass', 'patina', 16, 'fold_energy')
    ring('ring_b', 2.6, .28, 'copper', 'brass', 12, 'fold_energy')
    ring('ring_c', 1.9, .22, 'patina', 'copper', 8, 'fold_energy')
    m = MB(0)
    V, F = [], []
    g = (1+5**.5)/2
    for a, b in ((0, 1), (0, -1)):
        pass
    ico = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for f in F:                    # cracked shell around a light
        P3 = np.array([ico[i] for i in f])/1.9*.95
        c = P3.mean(0)
        Q = c+(P3-c)*.86
        m.raw([tuple(p*1.06) for p in Q], [(0, 1, 2)], 'foldstone')
        m.raw([tuple(p*.92) for p in P3], [(0, 1, 2)], 'fold_energy')
    o = m.build('core', None)
    o.data.transform(nx.Matrix.Translation((0, 0, Z)))
    M.add(o, 'core', pivot=(0, 0, Z), ao=False)
    M.socket('light', (0, 0, Z))


UC_PARTS = [('fold_engine', 0, 27, 1.02, 0), ('uc_mirror', -14, -22, 1.0, 45), ('uc_mirror', 14, -8, 1.0, 315), ('uc_mirror', -14, 8, 1.0, 135), ('uc_mirror', 14, 24, 4.0, 225), ('uc_valve', -32.4, -12, 1.0, 90), ('uc_valve', 32.4, 2, 1.0, 270), ('uc_valve', -33.4, 24, 4.0, 90)]
UC_LIGHTS = [(0, 27, 7, (.45, .9, 1), 26, 7), (0, 27, 24, (.8, .9, 1), 34, 5), (0, -46, 5, (1, .75, .45), 14, 4), (-29, -12, 4.5, (1, .7, .4), 13, 4), (29, 2, 4.5, (1, .7, .4), 13, 4), (-29, 24, 7.5, (1, .7, .4), 13, 4), (-14, -22, 5, (.5, .85, 1), 12, 3), (14, -8, 5, (.5, .85, 1), 12, 3), (-14, 8, 5, (.5, .85, 1), 12, 3), (14, 24, 8, (.5, .85, 1), 12, 3), (0, 50, 8, (1, .75, .45), 14, 4), (0, -22, 6, (.6, .8, .9), 16, 3)]
UC_LIGHTS = [(*l[:5], round(l[5]*1.5, 1)) for l in UC_LIGHTS]


if __name__ == '__main__':
    a = sys.argv[1:]
    for n in a or list(PLACES)+list(PARTS):
        nx.reset()
        if n in PARTS:
            M = nx.Model(n)
            PARTS[n](M)
            M.export('city', ao_rays=16, ao_dist=1.5)
            continue
        f, l, dist = PLACES[n]
        make(n, f, dist=dist, lods=l, extra=EXTRA.get(n))
