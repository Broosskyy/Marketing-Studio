"""Props of the V2 districts: old town, harbour, works, tech quarter, parks, and the second rail line.

Run: python city_props2.py [name ...] | prev <out.png> name ... | rail
"""
import city_plan2 as P2
from city_lib import *
from city_quarter import washing

KIT = {}


def prop(lods=2, dist=.8):
    def deco(f):
        KIT[f.__name__] = (f, lods, dist)
        REG[f.__name__] = f
        return f
    return deco


def post(m, x, y, z0, z1, r=.05, mat='iron_black', n=6, col=False):
    m.lathe([(r*1.6, z0), (r*1.6, z0+.12), (r, z0+.2), (r, z1)], n, mat, x, y)
    if col and m.c:
        m.c.cyl(x, y, z0, z1, max(r, .08), 'c', 5)


# ---------------------------------------------------------------- old town
@prop()
def lamp_lane(m):
    """Low iron lantern for lanes and stairs."""
    m.lathe([(.2, -.3), (.2, .1), (.12, .2), (.09, .7), (.05, .9), (.045, 2.9), (.09, 2.95)], 10, 'iron_black')
    m.lathe([(.1, 2.95), (.17, 3.4), (.17, 3.42)], 6, 'lamp_warm')
    m.lathe([(.22, 3.4), (.2, 3.48), (.08, 3.64), (.03, 3.8), (0, 3.8)], 6, 'iron_black')
    if m.c:
        m.c.cyl(0, 0, 0, 3.4, .1, 'c', 6)


@prop()
def wash_line(m):
    """Clothes line across a lane, 8 m between the hooks, hooks at z=0."""
    washing(m, (-4, 0, 0), (4, 0, 0), .35)


@prop()
def lantern_line(m):
    """Festoon of small lamps across a street, 12 m, hooks at z=0."""
    n = 12
    z = lambda t: -.9*4*t*(1-t)
    m.tube([(-6+12*i/n, 0, z(i/n)) for i in range(n+1)], .015, 'iron_black', 3)
    for i in range(1, n):
        t = i/n
        m.lathe([(0, z(t)-.22), (.07, z(t)-.14), (.05, z(t)-.02), (0, z(t))], 6, 'lamp_warm', -6+12*t, 0)


@prop(3, 1.2)
def lane_arch(m):
    """Buttress arch between two houses, clear width 5.6 m, clear height 3.6 m."""
    W, D = 8, 2.2
    for y, s in ((D/2, 1), (-D/2, -1)):
        with m.edge((s*W/2, y), (-s*W/2, y)):
            opening(m, 0, W, -1, 5.6, 1.2, W-1.2, -1, 2.1, D/2, 'limestone', 1.9, 'limestone_dark', 14 if m.lod == 0 else 6)
    for s in (-1, 1):
        m.q3((s*W/2, -s*D/2, -1), (s*W/2, s*D/2, -1), (s*W/2, s*D/2, 5.6), (s*W/2, -s*D/2, 5.6), 'limestone') if hasattr(m, 'q3') else m.raw([(s*W/2, -s*D/2, -1), (s*W/2, s*D/2, -1), (s*W/2, s*D/2, 5.6), (s*W/2, -s*D/2, 5.6)], [(0, 1, 2, 3)], 'limestone')
    m.raw([(-W/2-.1, -D/2-.1, 5.6), (W/2+.1, -D/2-.1, 5.6), (W/2+.1, D/2+.1, 5.6), (-W/2-.1, D/2+.1, 5.6), (-W/2-.1, 0, 6.5), (W/2+.1, 0, 6.5)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], 'terracotta')
    if m.c:
        for s in (-1, 1):
            m.c.box(*sorted((s*W/2, s*(W/2-1.2))), -D/2, D/2, -1, 5.6, 'c')
        m.c.box(-W/2, W/2, -D/2, D/2, 4.2, 6, 'c')


@prop()
def well(m):
    m.lathe([(1.5, -.4), (1.5, .1), (1.15, .12), (1.1, .85), (1.2, .9), (1.2, 1.05), (.85, 1.05), (.85, .3), (0, .3)], 20 if m.lod == 0 else 10, 'limestone')
    m.lathe([(.84, .5), (0, .5)], 16, 'glass')
    for s in (-1, 1):
        m.box(s*1.0-.07, s*1.0+.07, -.07, .07, 1.0, 2.7, 'wood')
    m.tube([(-1.2, 0, 2.3), (1.2, 0, 2.3)], .07, 'wood', 6)
    m.tube([(0, 0, 2.3), (0, 0, 1.2)], .015, 'fabric_cream', 3)
    m.lathe([(.11, .95), (.16, 1.25), (.14, 1.25)], 8, 'copper')
    m.raw([(-1.4, -.8, 2.65), (1.4, -.8, 2.65), (1.4, .8, 2.65), (-1.4, .8, 2.65), (-1.4, 0, 3.3), (1.4, 0, 3.3)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], 'terracotta')
    if m.c:
        m.c.cyl(0, 0, -.3, 1.05, 1.2, 'c', 8)


@prop()
def barrel(m):
    m.lathe([(.27, 0), (.34, .3), (.36, .45), (.34, .62), (.27, .92), (.24, .9), (0, .9)], 12, 'wood')
    for z, r in ((.14, .31), (.34, .352), (.58, .352), (.78, .31)):
        m.lathe([(r, z), (r+.012, z+.01), (r+.012, z+.05), (r, z+.06)], 12, 'iron_black')
    if m.c:
        m.c.cyl(0, 0, 0, .92, .34, 'c', 7)


@prop()
def barrel_stack(m):
    for x, y, z in ((-.75, 0, .36), (0, 0, .36), (.75, 0, .36), (-.38, 0, .98), (.38, 0, .98)):
        P = [(-.46, .27), (-.2, .34), (0, .36), (.2, .34), (.46, .27)]
        n = 10
        G = [[(x+r*math.cos(2*PI*i/n), y+t, z+r*math.sin(2*PI*i/n)) for i in range(n+1)] for t, r in P]
        m.sheet(G, 'wood', flip=False)
        for t, f in ((-.46, 1), (.46, -1)):
            m.raw([(x+.27*math.cos(2*PI*i/n), y+t, z+.27*math.sin(2*PI*i/n)) for i in range(n)], [tuple(range(n))[::f]], 'wood_light')
    if m.c:
        m.c.box(-1.1, 1.1, -.46, .46, 0, 1.25, 'c')


@prop()
def cart(m):
    """Vendor's hand cart with a striped roof."""
    m.box(-1.1, 1.1, -.55, .55, .75, .95, 'wood', col=True)
    m.box(-1.05, 1.05, -.5, .5, .95, 1.1, 'wood_light', skip='b')
    for s in (-1, 1):
        n = 14
        m.tube([(-.35+.42*math.cos(2*PI*i/n), s*.62, .42+.42*math.sin(2*PI*i/n)) for i in range(n+1)], .035, 'iron_black', 4)
        if m.lod == 0:
            for i in range(5):
                a = PI*i/5
                m.tube([(-.35+.4*math.cos(a), s*.62, .42+.4*math.sin(a)), (-.35-.4*math.cos(a), s*.62, .42-.4*math.sin(a))], .014, 'wood', 3)
        m.tube([(1.0, s*.45, .85), (1.75, s*.4, .95)], .03, 'wood', 5)
        m.box(.85, .93, s*.45-.04, s*.45+.04, 0, .75, 'wood')
    for x in (-1, 1):
        for y in (-.5, .5):
            m.box(x-.03, x+.03, y-.03, y+.03, .95, 2.3, 'wood')
    for i in range(6):
        a, b = -1.25+2.5*i/6, -1.25+2.5*(i+1)/6
        c = 'fabric_awning' if i % 2 else 'fabric_cream'
        m.raw([(a, -.8, 2.2), (b, -.8, 2.2), (b, 0, 2.6), (a, 0, 2.6), (b, .8, 2.2), (a, .8, 2.2)], [(0, 1, 2, 3), (3, 2, 4, 5), (3, 2, 1, 0), (5, 4, 2, 3)], c)
    for i in range(14 if m.lod == 0 else 4):
        x, y = m.r.uniform(-.9, .9), m.r.uniform(-.38, .38)
        m.lathe([(0, 1.08), (.09, 1.13), (.1, 1.2), (.05, 1.27), (0, 1.28)], 6, m.r.choice(['terracotta', 'brass', 'patina', 'fabric_awning']), x, y)


@prop()
def pots(m):
    for i, (x, y, s) in enumerate(((-.5, 0, .3), (.1, .15, .36), (.6, -.1, .26))):
        m.lathe([(s*.6, 0), (s, s*1.6), (s*1.1, s*1.65), (s*.9, s*1.65), (0, s*1.5)], 9, 'terracotta', x, y)
        shrub(m, x, y, s*1.5, s*2.2, ('leaf', 'blossom', 'leaf_dark')[i], 4)
    if m.c:
        m.c.box(-.8, .9, -.3, .5, 0, .6, 'c')


@prop()
def stone_bench(m):
    m.box(-1, 1, -.28, .28, .38, .5, 'limestone', .02)
    for s in (-1, 1):
        m.box(s*.7-.14, s*.7+.14, -.22, .22, -.2, .38, 'limestone_dark', skip='b')
    if m.c:
        m.c.box(-1, 1, -.28, .28, 0, .5, 'c')


@prop()
def fence_iron(m):
    """Iron fence, 4 m."""
    for x in (-2, 2):
        m.box(x-.07, x+.07, -.07, .07, -.3, 1.4, 'iron_black')
        m.lathe([(0, 1.6), (.07, 1.5), (.05, 1.4)], 6, 'brass', x, 0)
    for z in (.2, 1.1):
        m.box(-2, 2, -.02, .02, z, z+.05, 'iron_black')
    if m.lod == 0:
        for i in range(1, 16):
            x = -2+4*i/16
            m.box(x-.014, x+.014, -.014, .014, .1, 1.28, 'iron_black')
    if m.c:
        m.c.box(-2, 2, -.06, .06, -.3, 1.4, 'c')


@prop()
def gazebo(m):
    n = 8
    m.prism(ngon(3.4, n), -.5, .35, 'limestone', col=True)
    for i in range(n):
        a = 2*PI*(i+.5)/n
        m.lathe([(.12, .35), (.08, .5), (.07, 3.1), (.12, 3.2)], 7, 'patina', 3*math.cos(a), 3*math.sin(a))
        if m.c:
            m.c.cyl(3*math.cos(a), 3*math.sin(a), .3, 3.2, .1, 'c', 5)
    m.lathe([(3.3, 3.1), (3.5, 3.25), (3.5, 3.35), (2.2, 4.3), (.8, 4.9), (.3, 5.5), (.06, 6.4), (0, 6.4)], n, 'patina')
    m.lathe([(0, 3.2), (3.3, 3.15)], n, 'wood_light')
    m.lathe([(.05, 3.1), (.2, 2.8), (.14, 2.6), (0, 2.6)], 8, 'lamp_warm')


@prop()
def swing(m):
    for s in (-1, 1):
        for y in (-.9, .9):
            m.tube([(s*2, y, 0), (s*2, 0, 2.6)], .05, 'fabric_awning', 6)
    m.tube([(-2, 0, 2.6), (2, 0, 2.6)], .06, 'brass', 6)
    for x in (-.9, .9):
        for q in (-.25, .25):
            m.tube([(x+q, 0, 2.6), (x+q, 0, .55)], .012, 'iron_black', 3)
        m.box(x-.3, x+.3, -.13, .13, .5, .55, 'wood')


# ---------------------------------------------------------------- harbour
@prop()
def container_teal(m, mat='corrugated_teal'):
    """Freight container 6.1 x 2.4 x 2.6 m."""
    m.box(-3.05, 3.05, -1.2, 1.2, .12, 2.55, mat, skip='', col=True)
    for x in (-3.02, 3.02):
        for y in (-1.17, 1.17):
            m.box(x-.09, x+.09, y-.09, y+.09, 0, 2.62, 'steel_dark')
    for z in (.08, 2.54):
        for y in (-1.2, 1.2):
            m.box(-3.05, 3.05, y-.05, y+.05, z, z+.1, 'steel_dark')
    if m.lod == 0:
        for y in (-.6, -.2, .2, .6):
            m.tube([(3.12, y, .2), (3.12, y, 2.5)], .025, 'steel', 4)
        m.box(-2.2, -.6, 1.2, 1.215, 1.3, 2.1, 'fabric_cream')
        m.box(-2.2, -.6, -1.215, -1.2, 1.3, 2.1, 'fabric_cream')


@prop()
def container_red(m):
    container_teal(m, 'corrugated_red')


@prop()
def container_ochre(m):
    container_teal(m, 'corrugated_ochre')


@prop(3, 2)
def crane_quay(m):
    """Portal crane on rails: legs 12 m apart, boom over the water (+y), 30 m high."""
    for x in (-5, 5):
        for y in (-6, 6):
            m.box(x-.55, x+.55, y-.55, y+.55, 0, 15, 'gun_accent' if 0 else 'corrugated_ochre', col=True)
            m.box(x-1.1, x+1.1, y-.4, y+.4, 0, .9, 'steel_dark', col=True)
        m.box(x-.5, x+.5, -6, 6, 10.4, 11.4, 'corrugated_ochre')
        if m.lod < 2:
            m.tube([(x, -6, 2), (x, 6, 10.4)], .16, 'steel_dark', 5)
    for y in (-6, 6):
        m.box(-5, 5, y-.5, y+.5, 14, 15.2, 'corrugated_ochre')
    m.box(-5.5, 5.5, -7, 7, 15.2, 15.6, 'steel_dark', col=True)
    m.lathe([(2.2, 15.6), (2.2, 17)], 14, 'steel')
    m.box(-2.4, 2.4, -6.4, 2.6, 17, 20.4, 'corrugated_red', col=True)
    m.box(1.0, 2.6, 2.2, 4.4, 17.4, 19.8, 'ceramic_white')
    m.box(1.05, 2.55, 4.38, 4.44, 18.0, 19.6, 'glass')
    for s in (-1, 1):
        A, B = np.array((s*1.2, 2.4, 18.6)), np.array((s*.5, 25, 29))
        C, D = np.array((s*1.2, 1.2, 20.6)), np.array((s*.5, 24.4, 30.2))
        m.tube([A, B], .16, 'corrugated_ochre', 5)
        m.tube([C, D], .13, 'corrugated_ochre', 5)
        if m.lod == 0:
            for i in range(11):
                p, q = A+(B-A)*i/11, C+(D-C)*(i+.5)/11
                m.tube([p, q], .05, 'steel_dark', 3)
                m.tube([q, A+(B-A)*(i+1)/11], .05, 'steel_dark', 3)
    m.tube([(0, -5, 20.4), (0, -4, 26), (0, 24.6, 29.8)], .06, 'steel', 4)
    m.tube([(0, -4, 20.4), (0, -4, 26)], .2, 'corrugated_ochre', 5)
    m.tube([(0, 25, 29), (0, 25, 11)], .05, 'steel', 4)
    m.box(-.35, .35, 24.6, 25.4, 9.8, 11, 'fabric_awning')
    m.lod == 0 and m.lathe([(0, 29.9), (.2, 30.1), (0, 30.5)], 6, 'sign_coral', 0, 24.6)


@prop(2, 1)
def crane_small(m):
    """Swinging quay crane for the fishing boats."""
    m.lathe([(.9, -.3), (.9, .4), (.5, .6), (.4, 5.4), (0, 5.5)], 10, 'steel_dark')
    m.tube([(0, 0, 4.6), (0, 5.6, 6.2)], .16, 'corrugated_ochre', 6)
    m.tube([(0, 0, 2.2), (0, 3.4, 5.5)], .1, 'corrugated_ochre', 5)
    m.tube([(0, 5.5, 6.1), (0, 5.5, 2.4)], .02, 'iron_black', 3)
    m.box(-.8, .8, 5, 6, 1.9, 2.4, 'fabric_teal')
    if m.c:
        m.c.cyl(0, 0, -.3, 5.4, .6, 'c', 7)


def hull(m, L, W, z0, z1, mat, sheer=.6, stern=.8, keel=None, inner=None, floor=.35):
    """Boat hull along +y; z0 keel, z1 gunwale amidships."""
    n = 14 if m.lod == 0 else 7
    q = 6
    G = []
    for i in range(n+1):
        t = i/n
        w = W/2*(stern+(1-stern)*math.sin(min(1, t*2.2)*PI/2))*(1-max(0, (t-.5)/.5)**2.4)
        zt = z1+sheer*((2*t-1)**2)*(1 if t > .5 else .45)
        zb = z0+(zt-z0)*max(0, (t-.72)/.28)**2*.75
        y = -L/2+L*t
        r = []
        for j in range(2*q+1):
            a = PI*j/(2*q)
            r.append((-math.cos(a)*max(w, .02), y, zt-(zt-zb)*math.sin(a)**.62))
        G.append(r)
    m.sheet(G, mat, flip=True)
    m.raw(G[0], [tuple(range(2*q+1))[::-1]], mat)
    k = [[G[i][0], G[i][2*q]] for i in range(n+1)]
    d = [[(p[0]*.94, p[1], p[2]-floor) for p in r] for r in k]
    m.sheet(d, inner or 'wood_light', flip=False)
    m.sheet([[r[0], (r[0][0]*.94, r[0][1], r[0][2]-floor)] for r in k], inner or 'wood_light', flip=True)
    m.sheet([[r[1], (r[1][0]*.94, r[1][1], r[1][2]-floor)] for r in k], inner or 'wood_light', flip=False)
    for j in (0, 2*q):
        m.tube([G[i][j] for i in range(n+1)], .06, 'wood', 5)
    if m.c:
        m.c.sheet([r[::3] for r in G], 'c', flip=True)
        m.c.sheet(d, 'c', flip=False)
    return G


@prop(3, 1.2)
def boat_fish(m):
    """Fishing boat, 12 m, waterline z=0."""
    hull(m, 12, 3.8, -.8, 1.2, 'fabric_teal', .9, .8)
    m.box(-1.2, 1.2, -4.2, -1.4, .8, 3.0, 'ceramic_white', .05, col=True)
    m.box(-1.4, 1.4, -4.4, -1.1, 3.0, 3.12, 'fabric_awning')
    m.box(-1.22, 1.22, -4.0, -1.38, 2.1, 2.8, 'glass')
    m.tube([(0, .4, .8), (0, .4, 7)], .09, 'wood', 6)
    m.tube([(0, .5, 2.4), (0, 4.6, 5.6)], .06, 'wood', 5)
    m.tube([(0, .4, 7), (0, 5.8, 2.1)], .015, 'iron_black', 3)
    m.tube([(0, .4, 7), (0, -5.6, 1.6)], .015, 'iron_black', 3)
    for i in range(4):
        m.box(-.9+.1*i, .2+.1*i, 1.4+i*.55, 1.9+i*.55, .82, 1.1, 'wood_light')
    for s in (-1, 1):
        for y in (-3, 0, 2.6):
            m.lathe([(0, .35), (.17, .45), (.17, .8), (0, .9)], 6, 'fabric_cream', s*1.95*(1 if y < 1 else .86), y)
    m.lathe([(0, 7), (.09, 7.1), (0, 7.3)], 5, 'lamp_warm', 0, .4)


@prop(3, 1.2)
def boat_sail(m):
    """Lateen sailing boat, 10 m, sail furled half way."""
    hull(m, 10, 3, -.7, .9, 'wood', .8, .7)
    m.tube([(0, .6, .4), (0, .6, 8.4)], .1, 'wood', 6)
    a, b = np.array((0, 4.4, 2.0)), np.array((0, -3.2, 10.2))
    m.tube([a, b], .07, 'wood', 5)
    c = np.array((.5, -3.8, 1.6))
    n = 7
    G = []
    for i in range(n+1):
        t = i/n
        p, q = a+(b-a)*t, a+(c-a)*t
        G.append([p+(q-p)*u+np.array((.55*math.sin(PI*u)*math.sin(PI*min(1, t*1.1)), 0, 0)) for u in np.linspace(0, 1, 6)])
    m.sheet(G, 'fabric_cream')
    m.sheet(G, 'fabric_cream', flip=True)
    m.box(-1.1, 1.1, -3.4, -2.9, .6, .7, 'wood_light')


@prop(3, 1.5)
def barge(m):
    """Cargo barge, 26 m, with a wheel house and covered hatches."""
    hull(m, 26, 6.4, -1.4, 1.5, 'corrugated_red', .5, .9, floor=.5, inner='steel_dark')
    m.box(-2.2, 2.2, -11.4, -7, 1, 3.8, 'ceramic_white', .05, col=True)
    m.box(-2.25, 2.25, -11, -6.95, 2.5, 3.5, 'glass')
    m.box(-2.6, 2.6, -11.8, -6.4, 3.8, 3.95, 'steel_dark')
    m.lathe([(.4, 3.9), (.4, 6), (.5, 6), (.5, 6.4), (.3, 6.4)], 10, 'fabric_awning', 0, -10.4)
    for i in range(3):
        y = -5+i*5
        m.box(-2.3, 2.3, y, y+4.4, 1.0, 1.9, 'corrugated_teal' if i != 1 else 'corrugated_ochre', col=True)
    m.tube([(0, 10.4, 1.4), (0, 10.4, 5)], .08, 'steel_dark', 5)


@prop()
def rowboat(m):
    hull(m, 4.4, 1.5, -.25, .45, 'patina', .3, .7, floor=.28)
    for y in (-1.1, .3):
        m.box(-.62, .62, y-.13, y+.13, .28, .33, 'wood')


@prop()
def bollard_quay(m):
    m.lathe([(.34, 0), (.34, .06), (.22, .14), (.2, .5), (.33, .62), (.33, .7), (.18, .78), (0, .8)], 10, 'iron_black')
    if m.c:
        m.c.cyl(0, 0, 0, .8, .3, 'c', 6)


@prop()
def net_rack(m):
    for s in (-1, 1):
        m.tube([(s*2, -.5, 0), (s*2, 0, 2.3), (s*2, .5, 0)], .05, 'wood', 5)
    m.tube([(-2.3, 0, 2.3), (2.3, 0, 2.3)], .06, 'wood', 5)
    n = 10
    G = [[(-1.9+3.8*i/n, .1+.28*j/4+.08*math.sin(i*1.9+j), 2.3-j*.5+.07*math.sin(i*1.3)) for i in range(n+1)] for j in range(5)]
    m.sheet(G, 'fabric_teal')
    m.sheet(G, 'fabric_teal', flip=True)
    for i in range(5):
        m.lathe([(0, .02), (.12, .12), (0, .24)], 6, 'fabric_awning', -1.6+.8*i, .55)
    if m.c:
        m.c.box(-2, 2, -.3, .4, 0, 2.3, 'c')


@prop()
def pallet_goods(m):
    for x in (-.5, 0, .5):
        m.box(x-.06, x+.06, -.5, .5, 0, .1, 'wood_light')
    for i in range(5):
        y = -.5+i*.22
        m.box(-.6, .6, y, y+.13, .1, .13, 'wood_light')
    for x, y, z, k in ((-.3, -.24, .13, 'fabric_cream'), (.28, -.24, .13, 'fabric_cream'), (-.3, .24, .13, 'leather'), (.28, .24, .13, 'fabric_cream'), (0, 0, .5, 'fabric_cream'), (-.05, .28, .5, 'leather')):
        m.cbox(x, y, z, .54, .44, .36, k, .1)
    if m.c:
        m.c.box(-.6, .6, -.5, .5, 0, .9, 'c')


@prop()
def fish_stall(m):
    """Counter with ice trays for the fish market."""
    m.box(-1.6, 1.6, -.5, .5, 0, .85, 'ceramic_teal', col=True)
    m.raw([(-1.7, .6, .86), (-1.7, -.6, 1.12), (1.7, -.6, 1.12), (1.7, .6, .86)], [(3, 2, 1, 0), (0, 1, 2, 3)], 'ceramic_white')
    for i in range(18 if m.lod == 0 else 5):
        x, y = -1.5+(i % 9)*.36, -.3+(i//9)*.5
        z = 1.0-y*.215
        m.raw([(x-.05, y+.2, z), (x+.05, y+.2, z), (x+.03, y-.2, z+.09), (x-.03, y-.2, z+.09), (x, y, z+.1)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'steel' if i % 3 else 'fabric_awning')
    for s in (-1, 1):
        m.box(s*1.6-.04, s*1.6+.04, -.55, -.47, 0, 2.5, 'steel_dark')
        m.box(s*1.6-.04, s*1.6+.04, .8, .88, 0, 2.2, 'steel_dark')
    m.raw([(-1.9, 1.1, 2.15), (1.9, 1.1, 2.15), (1.9, -.8, 2.6), (-1.9, -.8, 2.6)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'fabric_teal')


@prop(3, 2)
def lighthouse(m):
    """Mole light, 26 m, round with a spiral band and a gallery."""
    n = 20 if m.lod == 0 else 10
    m.lathe([(4.6, -4), (4.6, 1), (4.2, 1.2)], n, 'limestone_dark')
    m.lathe([(4.2, 1.2), (0, 1.2)], n, 'paving')
    pr = [(3.0, 1.2), (2.7, 6), (2.35, 12), (2.1, 18), (2.1, 19)]
    for i in range(len(pr)-1):
        m.lathe([pr[i], pr[i+1]], n, 'plaster_white' if i % 2 == 0 else 'plaster_coral')
    m.lathe([(2.1, 18.6), (3.1, 19.2), (3.1, 19.5), (0, 19.5)], n, 'limestone')
    rail(m, [(2.9*math.cos(2*PI*i/12), 2.9*math.sin(2*PI*i/12), 19.5) for i in range(12)], 1.0, closed=True)
    m.lathe([(1.5, 19.5), (1.5, 22.4)], 10, 'glass_clear')
    m.lathe([(.5, 19.6), (.7, 20.4), (.7, 21.4), (.4, 22)], 10, 'lamp_warm')
    m.lathe([(1.7, 22.4), (1.8, 22.6), (1.2, 23.8), (.3, 24.5), (.05, 26), (0, 26)], 10, 'patina')
    m.box(-.6, .6, 2.6, 3.1, 1.2, 3.4, 'wood')
    if m.c:
        m.c.prism(ngon(4.4, 8), -4, 1.2, 'c')
        m.c.prism(ngon(2.7, 8), 1.2, 19.5, 'c')
        m.c.prism(ngon(3.1, 8), 19.2, 19.5, 'c')
        m.c.prism(ngon(1.5, 6), 19.5, 24, 'c')


# ---------------------------------------------------------------- the Works
@prop(2, 1.2)
def pipe_bridge(m):
    """Pipe portal over a street, clear 12 m wide, 5.6 m high, pipes run on to the sides."""
    for x in (-7, 7):
        for y in (-1, 1):
            m.box(x-.15, x+.15, y-.15, y+.15, -.5, 6.4, 'steel_dark')
        if m.c:
            m.c.box(x-.2, x+.2, -1.2, 1.2, -.5, 6.4, 'c')
        m.tube([(x, -1, .2), (x, 1, 5.6)], .06, 'steel_dark', 4)
    for y in (-1, 1):
        m.box(-7.6, 7.6, y-.12, y+.12, 6.0, 6.4, 'steel_dark')
        if m.lod == 0:
            for i in range(8):
                x = -7+14*i/8
                m.tube([(x, y, 6.4), (x+.875, y, 7.6), (x+1.75, y, 6.4)], .05, 'steel_dark', 3)
        m.box(-7.4, 7.4, y-.08, y+.08, 7.55, 7.7, 'steel_dark')
    for y, r, k in ((-.55, .34, 'copper'), (.2, .26, 'steel'), (.75, .18, 'corrugated_ochre')):
        m.tube([(-9, y, 0), (-9, y, 6.4+r+.3), (9, y, 6.4+r+.3), (9, y, 0)], r, k, 8)
        for x in (-9, 9):
            if m.c:
                m.c.cyl(x, y, 0, 6.6, r, 'c', 5)
    if m.c:
        m.c.box(-9, 9, -1.1, 1.1, 6, 7.7, 'c')


@prop()
def pipe_run(m):
    """Ground pipes on saddles, 6 m, with a valve wheel."""
    for x in (-2.2, 2.2):
        m.box(x-.15, x+.15, -.6, .6, 0, .35, 'concrete')
    for y, r, k in ((-.3, .24, 'copper'), (.28, .18, 'steel')):
        m.tube([(-3, y, .35+r), (3, y, .35+r)], r, k, 8)
        for x in (-3, -1, 1, 3):
            m.lod == 0 and m.tube([(x-.05, y, .35+r), (x+.05, y, .35+r)], r+.06, 'steel_dark', 8)
    m.tube([(.4, .28, .7), (.4, .28, 1.15)], .04, 'steel_dark', 5)
    m.lathe([(.26, 1.12), (.28, 1.15), (.26, 1.18), (.22, 1.15), (.26, 1.12)], 12, 'fabric_awning', .4, .28)
    if m.c:
        m.c.box(-3, 3, -.55, .5, 0, .85, 'c')


@prop()
def ingots(m):
    for k in range(3):
        for i in range(4-k):
            x = -.75+k*.25+i*.5
            m.raw([(x-.22, -.6, k*.24), (x+.22, -.6, k*.24), (x+.22, .6, k*.24), (x-.22, .6, k*.24), (x-.15, -.55, k*.24+.22), (x+.15, -.55, k*.24+.22), (x+.15, .55, k*.24+.22), (x-.15, .55, k*.24+.22)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'copper' if (i+k) % 3 else 'steel')
    if m.c:
        m.c.box(-1, 1, -.6, .6, 0, .7, 'c')


@prop()
def scrap_heap(m):
    r = m.r
    n = 26 if m.lod == 0 else 9
    for i in range(n):
        a, q = r.uniform(0, 2*PI), r.uniform(0, 1)**.6
        x, y, z = 2*q*math.cos(a), 2*q*math.sin(a), 1.1*(1-q)
        with m.at((x, y, z), r.uniform(0, 360)):
            m.box(-r.uniform(.3, .7), r.uniform(.3, .7), -.2, r.uniform(.1, .3), -.3, r.uniform(.05, .5), r.choice(['rust', 'steel_dark', 'copper', 'corrugated_ochre', 'steel']))
    if m.c:
        m.c.prism(ngon(2, 7), 0, .7, 'c')
        m.c.prism(ngon(1.1, 7), .7, 1.2, 'c')


@prop()
def crucible(m):
    """Casting ladle on a rail wagon with glowing metal."""
    m.box(-1.2, 1.2, -1.6, 1.6, .5, .8, 'steel_dark', col=True)
    for x in (-1, 1):
        for y in (-1, 1):
            with m.at((x*1.1, y*1.0, .42)):
                m.tube([(-.08, 0, 0), (.08, 0, 0)], .4, 'steel', 12)
    m.lathe([(.7, .8), (1.05, 1.2), (1.2, 2.6), (1.3, 2.7), (1.15, 2.7), (1.05, 2.45)], 16 if m.lod == 0 else 8, 'iron_black')
    m.lathe([(1.08, 2.45), (0, 2.45)], 12, 'lamp_warm')
    for s in (-1, 1):
        m.tube([(s*1.2, 0, 1.9), (s*1.6, 0, 1.9)], .16, 'steel', 7)
        m.box(s*1.5-.12, s*1.5+.12, -.3, .3, .8, 2.2, 'steel_dark')
    if m.c:
        m.c.prism(ngon(1.25, 7), .8, 2.7, 'c')


@prop()
def fence_mesh(m):
    """Works fence, 4 m."""
    for x in (-2, 0, 2):
        m.box(x-.05, x+.05, -.05, .05, -.4, 2.3, 'steel_dark')
    for z in (.1, 1.2, 2.2):
        m.box(-2, 2, -.03, .03, z, z+.06, 'steel_dark')
    if m.lod == 0:
        for i in range(1, 20):
            x = -2+4*i/20
            m.box(x-.01, x+.01, -.01, .01, .1, 2.25, 'steel')
    if m.c:
        m.c.box(-2, 2, -.08, .08, -.4, 2.3, 'c')


# ---------------------------------------------------------------- tech quarter
@prop()
def lamp_blade(m):
    """Slim ceramic lamp with a lit edge."""
    m.raw([(-.16, -.08, -.3), (.16, -.08, -.3), (.16, .08, -.3), (-.16, .08, -.3), (-.08, -.05, 5.4), (.08, -.05, 5.4), (.08, .05, 5.4), (-.08, .05, 5.4)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], 'ceramic_white')
    m.raw([(-.08, 0, 5.3), (.08, 0, 5.3), (.06, 1.7, 5.9), (-.06, 1.7, 5.9), (-.08, 0, 5.42), (.08, 0, 5.42), (.06, 1.7, 5.97), (-.06, 1.7, 5.97)], [(4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (2, 3, 7, 6)], 'ceramic_white')
    m.raw([(-.08, 0, 5.3), (.08, 0, 5.3), (.06, 1.7, 5.9), (-.06, 1.7, 5.9)], [(3, 2, 1, 0)], 'lamp_warm')
    m.box(-.17, .17, -.09, .09, .2, .3, 'brass')
    if m.c:
        m.c.box(-.16, .16, -.1, .1, 0, 5.4, 'c')


@prop()
def solar_tree(m):
    """Petal canopy that collects light, one can sit below it."""
    m.lathe([(.5, -.3), (.45, .1), (.2, .6), (.14, 3), (.3, 3.6)], 10, 'ceramic_white')
    for i in range(5):
        a = 2*PI*i/5
        c, s = math.cos(a), math.sin(a)
        T = lambda r, t, z: (r*c-t*s, r*s+t*c, z)
        V = [T(.2, 0, 3.5), T(1.6, -.8, 4.3), T(2.9, -.5, 4.6), T(3.2, 0, 4.6), T(2.9, .5, 4.6), T(1.6, .8, 4.3)]
        m.raw(V, [(0, 1, 2, 3, 4, 5)], 'glass')
        m.raw([(x, y, z-.08) for x, y, z in V], [(5, 4, 3, 2, 1, 0)], 'ceramic_teal')
        m.tube([(x, y, z-.03) for x, y, z in V+V[:1]], .045, 'brass', 4)
    m.lathe([(1.5, .42), (1.6, .46), (1.5, .5), (1.1, .5), (1.05, .42)], 18, 'wood_light')
    m.lathe([(1.2, -.2), (1.2, .42)], 14, 'ceramic_white')
    if m.c:
        m.c.cyl(0, 0, -.2, .5, 1.5, 'c', 9)
        m.c.cyl(0, 0, .5, 4, .2, 'c', 5)


@prop()
def pod_seat(m):
    n = 14 if m.lod == 0 else 8
    G = [[(1.1*math.cos(a)*math.cos(b), .85*math.sin(b)+.1, 1.05+1.05*math.sin(a)*math.cos(b)) for a in np.linspace(-PI*.5, PI*1.5, n+1)] for b in np.linspace(-PI/2, .35, 6)]
    m.sheet(G, 'ceramic_white')
    m.sheet([[(x*.93, y*.93+.02, 1.05+(z-1.05)*.93) for x, y, z in r] for r in G], 'fabric_awning', flip=True)
    m.box(-.8, .8, -.45, .35, .42, .55, 'fabric_cream', .04)
    if m.c:
        m.c.box(-1, 1, -.7, .3, 0, .5, 'c')
        m.c.box(-1, 1, -.8, -.6, 0, 2.1, 'c')


@prop()
def charge_post(m):
    m.box(-.22, .22, -.16, .16, 0, 1.5, 'ceramic_white', .05, col=True)
    m.box(-.16, .16, .155, .17, .95, 1.3, 'screen_teal' if 0 else 'sign_teal')
    m.tube([(.2, 0, 1.1), (.4, .1, .7), (.35, .15, .4), (.22, .1, .75)], .025, 'iron_black', 5)
    m.box(-.24, .24, -.18, .18, 1.5, 1.56, 'brass')


@prop()
def sculpture_ring(m):
    """Three interlocked rings, slowly corroding brass."""
    m.prism(ngon(2, 10), -.4, .5, 'limestone', col=True)
    n = 26 if m.lod == 0 else 12
    for k, (r, t, mat) in enumerate(((2.2, 0, 'brass'), (1.7, 1.1, 'copper'), (1.2, 2.2, 'patina'))):
        P = []
        for i in range(n+1):
            a = 2*PI*i/n
            x, y, z = r*math.cos(a), r*math.sin(a)*math.sin(t+.4), r*math.sin(a)*math.cos(t+.4)*.9
            P.append((x*math.cos(k)-y*math.sin(k), x*math.sin(k)+y*math.cos(k), z+2.8))
        m.tube(P, .13, mat, 6)
    if m.c:
        m.c.cyl(0, 0, .5, 4.6, 1.2, 'c', 7)


@prop()
def bike_rack(m):
    for i in range(4):
        x = -.9+i*.6
        m.tube([(x, -.35, 0), (x, -.35, .7), (x, .35, .7), (x, .35, 0)], .03, 'steel', 5)
    for k, x in enumerate((-.75, .45)):
        c = ('fabric_awning', 'fabric_teal')[k]
        for y in (-.55, .55):
            m.tube([(x, y+.33*math.cos(2*PI*i/12), .34+.33*math.sin(2*PI*i/12)) for i in range(13)], .025, 'iron_black', 4)
        m.tube([(x, -.55, .34), (x, -.15, .8), (x, .4, .8), (x, .55, .34)], .025, c, 4)
        m.tube([(x, -.15, .8), (x, .05, .34), (x, .4, .8)], .025, c, 4)
        m.box(x-.08, x+.08, -.3, -.02, .92, .97, 'leather')
        m.tube([(x-.25, .42, 1.0), (x, .4, .95), (x+.25, .42, 1.0)], .02, 'steel', 4)
    if m.c:
        m.c.box(-1, 1, -.4, .4, 0, .7, 'c')


# ---------------------------------------------------------------- roofs
@prop()
def roof_garden(m):
    """Raised beds and a pergola for flat roofs, 4 x 3 m."""
    planter(m, -2, 2, -1.5, -.7, 0, .5, 'wood', 'leaf', 1.2, .9)
    planter(m, -2, 2, .8, 1.5, 0, .5, 'wood', 'leaf_dark', 1.2, .7)
    m.box(-.8, .8, -.25, .25, .4, .47, 'wood_light')
    for s in (-1, 1):
        m.box(s*.6-.05, s*.6+.05, -.2, .2, 0, .4, 'wood')


@prop()
def pigeon_loft(m):
    m.box(-1, 1, -.7, .7, .6, 2.1, 'wood_light', col=True)
    for x in (-.85, .85):
        for y in (-.55, .55):
            m.box(x-.05, x+.05, y-.05, y+.05, 0, .6, 'wood')
    m.raw([(-1.2, -.95, 2.05), (1.2, -.95, 2.05), (1.2, .95, 2.05), (-1.2, .95, 2.05), (-1.2, 0, 2.7), (1.2, 0, 2.7)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], 'corrugated_red')
    for i in range(4):
        for j in range(2):
            m.box(-.8+i*.45, -.55+i*.45, .7, .72, .85+j*.6, 1.15+j*.6, 'iron_black')


# ---------------------------------------------------------------- second rail line, built along the real curve
def rail_chunks(step=130):
    """Arc ranges of the second line: (name, start, end)."""
    L = P2.RAIL2_LINE.length
    n = round(L/step)
    return [(f'rail2_{i:02d}', L*i/n, L*(i+1)/n) for i in range(n)]


def rail_point(s):
    p = P2.RAIL2_LINE.interpolate(s)
    q = P2.RAIL2_LINE.interpolate(min(s+.5, P2.RAIL2_LINE.length))
    o = P2.RAIL2_LINE.interpolate(max(s-.5, 0))
    d = np.array([q.x-o.x, q.y-o.y])
    return np.array([p.x, p.y]), d/np.linalg.norm(d)


def pylon_spots(blocked):
    """Positions along the line about every 24 m, moved off streets."""
    out = []
    L = P2.RAIL2_LINE.length
    s = 6
    last = -30
    while s < L-4:
        for k in (0, 2, -2, 4, -4, 6, -6, 8, -8, 10, -10):
            p, d = rail_point(min(max(s+k, 3), L-3))
            if s+k > last+8 and not blocked.intersects(P2.Point(*p).buffer(1.7)):
                out.append((min(max(s+k, 3), L-3), p, d))
                last = s+k
                break
        s += 24
    return out


def rail_piece(m, s0, s1, c, spots, ground, line=None):
    """Part of the line. With `line` (list of points) a single track is laid along it: the turning loops."""
    st = 4 if m.lod == 0 else 8 if m.lod == 1 else 16
    n = max(2, round((s1-s0)/st))
    pts = [rail_point(s0+(s1-s0)*i/n) for i in range(n+1)]
    if line is not None:
        q = [np.array(p[:2], float) for p in line[::1 if m.lod < 2 else 2]]
        pts = [(p, (q[min(i+1, len(q)-1)]-q[max(i-1, 0)])/np.linalg.norm(q[min(i+1, len(q)-1)]-q[max(i-1, 0)])) for i, p in enumerate(q)]
        n = len(pts)-1
    loc = [np.array([p[0]-c[0], p[1]-c[1]]) for p, d in pts]
    nor = [np.array([-d[1], d[0]]) for p, d in pts]
    z = P2.RAIL_Z

    def strip(o0, z0, o1, z1, mat, flip=False):
        m.sheet([[(*(a+t*o0), z0), (*(a+t*o1), z1)] for a, t in zip(loc, nor)], mat, flip=flip)
    # shallow viaduct trough that carries both rails
    w = 4.4 if line is None else 1.2
    prof = [(-w, z-.9), (-w/2, z-1.7), (w/2, z-1.7), (w, z-.9), (w, z-.55), (-w, z-.55)]
    for a, b in zip(prof, prof[1:]+prof[:1]):
        strip(a[0], a[1], b[0], b[1], 'limestone' if a[1] != z-.55 else 'paving', False)
    for s in (-3.4, 3.4) if line is None else (0,):
        sec = [(s-.45, z-.55), (s+.45, z-.55), (s+.5, z), (s-.5, z)]
        for a, b in ((1, 2), (2, 3), (3, 0)):
            strip(sec[a][0], sec[a][1], sec[b][0], sec[b][1], 'concrete')
        if m.lod == 0:
            sec = [(s-.12, z), (s+.12, z), (s+.12, z+.07), (s-.12, z+.07)]
            for a, b in ((1, 2), (2, 3), (3, 0)):
                strip(sec[a][0], sec[a][1], sec[b][0], sec[b][1], 'steel')
    if m.lod < 2:
        for s in (.05-w, w-.05):
            for h in (.15, .5):
                m.tube([(*(a+t*s), z+h) for a, t in zip(loc, nor)], .03, 'patina', 4)
            m.lod == 0 and [m.tube([(*(a+t*s), z-.55), (*(a+t*s), z+.5)], .035, 'patina', 4) for a, t in zip(loc, nor)]
    if m.c:
        for i in range(0, n, 2):
            j = min(i+2, n)
            a, b = loc[i], loc[j]
            L = np.linalg.norm(b-a)
            with m.edge(tuple(a), tuple(b)):
                m.c.box(0, L, -w, w, z-1.7, z-.55, 'c')
    for s, p, d in spots:
        if line is None and not s0 <= s < s1:
            continue
        x, y = p-np.array(c)
        g = ground(*p)
        k = 12 if m.lod == 0 else 6
        m.lathe([(1.5, g-3), (1.5, g+.3), (1.0, g+.7), (.75, g+1.6), (.7, z-3.4), (1.1, z-2.6), (1.9, z-1.75)], k, 'limestone', x, y)
        m.lod < 2 and m.lathe([(.78, g+1.5), (.86, g+1.6), (.78, g+1.7)], k, 'brass', x, y)
        if m.c:
            m.c.prism(ngon(1.1, 6, x, y), g-2, z-1.7, 'c')


def rail_build():
    ground = lambda x, y: P2.Z(x, y) if P2.isle_of(x, y) else -7.0
    from city_plan import ROAD
    blocked = unary_union([P2.kerbs(i).buffer(.3) for i in P2.ISLE]+[P2.lanes(i) for i in P2.ISLE]+[P2.LineString(P2.CHASE).buffer(5.5), ROAD.buffer(4)])
    spots = pylon_spots(blocked)
    out = {}
    for n, a, b in rail_chunks():
        c = np.round(rail_point((a+b)/2)[0])
        nx.reset()
        make(n, lambda m: rail_piece(m, a, b, c, spots, ground), dist=1.6)
        out[n] = c
    for n, line in P2.rail_bulbs().items():
        c = np.round(np.mean([p[:2] for p in line], axis=0))
        k = len(line)//2
        sp = [(0, np.array(line[i][:2]), None) for i in (k//2, k, k+k//2) if not blocked.intersects(P2.Point(*line[i][:2]).buffer(1.6))]
        nx.reset()
        make(n, lambda m: rail_piece(m, 0, 1, c, sp, ground, line), dist=1.6)
        out[n] = c
    return out


def plank_(L):
    """Boards laid from roof to roof, with a rope on one side. Origin in the middle, runs along +y."""
    def f(m):
        r = m.r
        for k in range(3):
            x = -.42+k*.42
            m.box(x-.19, x+.19, -L/2+r.uniform(-.15, .1), L/2+r.uniform(-.1, .15), -.06, 0, 'wood_light' if k == 1 else 'wood', .01)
        for y in np.linspace(-L/2+.6, L/2-.6, max(2, round(L/2.2))):
            m.box(-.66, .66, y-.06, y+.06, -.13, -.06, 'wood')
        for s in (-1, 1):
            m.tube([(.7, s*(L/2-.3), -.2), (.7, s*(L/2-.3), 1.1)], .035, 'wood', 5)
        m.tube([(.7, -L/2+.3, 1.05), (.7, 0, .85), (.7, L/2-.3, 1.05)], .018, 'fabric_cream', 4)
        if m.c:
            m.c.box(-.66, .66, -L/2, L/2, -.1, 0, 'c')
    return f


for _k in (6, 9, 12):
    REG[f'roof_plank_{_k}'] = plank_(_k)
    KIT[f'roof_plank_{_k}'] = (REG[f'roof_plank_{_k}'], 2, 1.5)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'prev':
        import city_quarter
        city_quarter.lineup(a[2:], a[1], 1, 24, 14, keep=False)
    elif a and a[0] == 'rail':
        from shapely.ops import unary_union
        rail_build()
    else:
        for n in a or KIT:
            f, l, d = KIT[n]
            nx.reset()
            make(n, f, dist=d, lods=l)
