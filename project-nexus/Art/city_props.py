"""Street furniture, transport, parkour pieces, arcade and shop interiors."""
from city_lib import *
from city_towers import area, disc, sector, garden
from city_land import glazed, stool, pendant, wallbox, stairs
from city_houses import ground
P_ = {}
def prop(lods=2, dist=.8, extra=None, col=True):
    def d(f): P_[f.__name__] = (f, lods, dist, extra); return f
    return d

@prop()
def street_lamp(m):
    m.lathe([(.26, 0), (.26, .12), (.18, .2), (.15, .7), (.10, .82), (.075, 1.0), (.055, 4.6), (.10, 4.7), (.05, 4.8)], 12, 'patina'); m.lathe([(.12, .75), (.13, .79), (.1, .84)], 12, 'brass'); m.c and m.c.cyl(0, 0, 0, 4.8, .14, 'c', 6)
    for s in (-1, 1):
        m.tube([(0, 0, 4.5), (s*.25, 0, 4.95), (s*.62, 0, 5.12), (s*.85, 0, 4.98)], .03, 'patina', 6); m.tube([(0, 0, 4.2), (s*.22, 0, 4.42), (s*.3, 0, 4.7)], .02, 'brass', 5); m.lathe([(0, 4.97), (.16, 4.93), (.30, 4.78), (.31, 4.74), (.25, 4.74)], 14, 'patina', s*.85, 0); m.lathe([(0, 4.52), (.10, 4.55), (.19, 4.66), (.2, 4.76), (.1, 4.8)], 12, 'lamp_warm', s*.85, 0)
@prop()
def street_lamp_tall(m):
    m.lathe([(.32, 0), (.32, .15), (.22, .25), (.2, .9), (.12, 1.1), (.09, 1.3), (.06, 8.2)], 12, 'iron_black'); m.lathe([(.16, 1.0), (.18, 1.08), (.13, 1.16)], 12, 'brass'); m.c and m.c.cyl(0, 0, 0, 8.4, .16, 'c', 6)
    m.tube([(0, 0, 8.1), (0, .4, 8.8), (0, 1.3, 9.1), (0, 2.3, 8.95)], .05, 'iron_black', 8); m.tube([(0, 0, 7.4), (0, .5, 8.0), (0, 1.1, 8.95)], .025, 'brass', 5); m.box(-.17, .17, 1.7, 2.7, 8.82, 8.98, 'iron_black', .04); m.box(-.13, .13, 1.76, 2.64, 8.8, 8.82, 'lamp_warm', skip='t')
    for s in (-1, 1): m.box(s*.05, s*.62, -.01, .01, 5.2, 6.9, 'fabric_teal' if s > 0 else 'fabric_awning'); m.tube([(0, 0, 6.95), (s*.68, 0, 6.95)], .02, 'brass', 5)
@prop()
def bench(m):
    for s in (-1, 1): m.tube([(s*.75, .28, 0), (s*.75, .24, .38), (s*.75, -.18, .42), (s*.75, -.3, .92)], .03, 'iron_black', 6); m.tube([(s*.75, -.32, 0), (s*.75, -.16, .4)], .03, 'iron_black', 6); m.tube([(s*.75, .22, .4), (s*.75, .3, .62), (s*.75, -.18, .66)], .022, 'brass', 6)
    for i in range(5): m.box(-.95, .95, -.2+i*.1, -.115+i*.1, .43, .465, 'wood', .008)
    for i in range(4): y = -.215-i*.028; m.box(-.95, .95, y-.02, y+.012, .55+i*.1, .635+i*.1, 'wood', .008)
    m.c and m.c.box(-.95, .95, -.32, .28, 0, .47, 'c')
@prop()
def planter_round(m):
    k = 24; m.lathe([(.62, 0), (.55, .06), (.6, .12), (.85, .5), (.92, .72), (.92, .8), (.8, .8), (.78, .7)], k, 'limestone'); m.lathe([(.885, .52), (.93, .56), (.93, .6), (.915, .64)], k, 'brass'); m.poly([(.8*math.cos(2*PI*i/12), .8*math.sin(2*PI*i/12), .7) for i in range(12)], 'dirt'); m.c and m.c.cyl(0, 0, 0, .8, .9, 'c', 8)
    shrub(m, 0, 0, .75, 1.0, 'leaf_dark', 8); [shrub(m, .5*math.cos(a), .5*math.sin(a), .72, .55, c, 5) for a, c in ((.4, 'blossom'), (2.5, 'leaf_gold'), (4.4, 'leaf'))]
@prop()
def planter_long(m):
    planter(m, -1.6, 1.6, -.4, .4, 0, .65, 'limestone', 'leaf_dark', 1.3, .85); [m.box(s*1.2-.06, s*1.2+.06, -.43, .43, .02, .6, 'brass', .01) for s in (-1, 1)]
@prop(3)
def hedge(m):
    m.box(-2, 2, -.35, .35, 0, .28, 'limestone', .03, skip='b'); m.c and m.c.box(-2, 2, -.35, .35, 0, 1.25, 'c')
    if m.lod == 2: m.box(-1.95, 1.95, -.4, .4, .28, 1.25, 'leaf_dark'); return
    for i in range(14 if m.lod == 0 else 6):
        n = 14 if m.lod == 0 else 6; x = -1.75+3.5*i/(n-1)
        for a in (90, -90): card(m, (x, (.12 if a > 0 else -.12), .25+m.r.uniform(-.05, .1)), .95, 1.0, a+m.r.uniform(-25, 25), m.r.uniform(8, 22), 'leaf_dark')
        card(m, (x, 0, .8), .9, .7, m.r.uniform(0, 360), 70, 'leaf_dark'); (i % 3 == 0 and card(m, (x, 0, .55), .8, .75, 0 if i else 180, 10, 'leaf'))
@prop()
def flower_bed(m):
    P = rrect(4, 1.6, .7, 5 if m.lod == 0 else 2); m.band(P, [(0, 0), (0, .3), (-.03, .33), (-.17, .33), (-.2, .25)], 'limestone'); m.poly([(*p, .26) for p in offset(P, -.2)], 'dirt'); m.c and m.c.prism(P, 0, .33, 'c')
    for i in range(16): shrub(m, m.r.uniform(-1.7, 1.7), m.r.uniform(-.45, .45), .24, m.r.uniform(.3, .5), ['blossom', 'leaf_gold', 'leaf', 'blossom'][i % 4], 4)
@prop()
def cafe_table(m):
    m.lathe([(.26, 0), (.24, .03), (.04, .07), (.03, .7), (.12, .72), (.38, .725), (.39, .74), (.38, .76), (0, .76)], 18, 'iron_black'); m.lathe([(.37, .762), (.36, .765), (0, .765)], 18, 'limestone'); m.lathe([(0, .765), (.035, .77), (.04, .85), (.03, .85)], 8, 'ceramic_white', .15, .08); m.lathe([(.05, .765), (.07, .79), (.06, .9), (.03, .94)], 8, 'ceramic_teal', -.08, -.1)
    for a in (20, 145, 265):
        with m.at((.72*math.cos(rad(a)), .72*math.sin(rad(a)), 0), a+90):
            [m.tube([(x, y, 0), (x*.85, y*.85, .45)], .014, 'iron_black', 5) for x in (-.18, .18) for y in (-.18, .18)]; m.lathe([(0, .44), (.2, .445), (.215, .46), (.2, .475), (0, .48)], 12, 'wood_light'); m.tube([(-.17, .17, .46), (-.19, .25, .72), (-.1, .27, .88), (.1, .27, .88), (.19, .25, .72), (.17, .17, .46)], .014, 'iron_black', 5); m.box(-.12, .12, .25, .27, .66, .84, 'wood_light')
    m.c and m.c.cyl(0, 0, 0, .76, .38, 'c', 8)
@prop()
def parasol(m):
    m.lathe([(.32, 0), (.3, .08), (.05, .1)], 14, 'limestone_dark'); m.lathe([(.028, .08), (.028, 2.6), (.05, 2.66), (0, 2.8)], 8, 'wood'); k = 8; R = 1.55
    for i in range(k):
        a, b = 2*PI*i/k, 2*PI*(i+1)/k; c = 'fabric_awning' if i % 2 else 'fabric_cream'; A, B, T = (R*math.cos(a), R*math.sin(a), 2.15), (R*math.cos(b), R*math.sin(b), 2.15), (0, 0, 2.68); mi = tuple((np.array(A)*.55+np.array(T)*.45)+[0, 0, .07]); mj = tuple((np.array(B)*.55+np.array(T)*.45)+[0, 0, .07]); m.raw([A, B, mj, mi, T, (A[0], A[1], 1.98), (B[0], B[1], 1.98)], [(0, 1, 2, 3), (3, 2, 4), (5, 6, 1, 0), (3, 2, 1, 0), (4, 2, 3), (0, 1, 6, 5)], c); m.tube([(0, 0, 2.3), ((mi[0]), mi[1], mi[2]-.04)], .008, 'wood', 4)
    m.c and m.c.cyl(0, 0, 0, 2.2, .1, 'c', 5)
@prop(3)
def market_stall(m):
    m.box(-1.5, 1.5, -.55, .55, .08, .88, 'wood', .02, col=True); m.box(-1.6, 1.6, -.65, .75, .88, .95, 'wood_light', .015); [m.box(x-.05, x+.05, y-.05, y+.05, 0, 2.7 if y < 0 else 2.35, 'wood', .01) for x in (-1.5, 1.5) for y in (-.6, .7)]
    with m.at((0, -.6, 0), 180): awning(m, -1.75, 1.75, 2.78, 1.9, .5, 'fabric_teal' if 0 else 'fabric_awning')
    if m.lod > 1: return
    cols = ['fabric_awning', 'brass', 'plaster_ochre', 'terracotta', 'fabric_teal', 'ceramic_white']
    for j in range(4):
        a = -1.15+j*.77; m.raw([(a-.34, .7, .95), (a+.34, .7, .95), (a+.34, -.1, 1.2), (a-.34, -.1, 1.2), (a-.34, -.1, .95), (a+.34, -.1, .95)], [(1, 0, 3, 2), (0, 4, 3), (1, 2, 5)], 'wood')
        if m.lod == 0: [m.lathe([(0, z-.02), (.065, z+.03), (.065, z+.08), (0, z+.12)], 6, cols[(j+(u > 1)) % 6], a-.24+.16*u, .6-.17*v) for u in range(4) for v in range(4) for z in [.97+.053*v]]
    with m.at((0, .76, 0), 180): signboard(m, -1.2, 1.2, .3, .4, 'wood', 'sign_amber', 6)
    [m.lathe([(0, 2.2), (.09, 2.24), (.11, 2.34), (0, 2.42)], 8, 'lamp_warm', x, .1) for x in (-.8, .8)]
@prop(3)
def kiosk(m):
    n = 8; O = ngon(1.7, 8, a0=PI/8); m.prism(O, 0, .25, 'limestone_dark'); I = ngon(1.5, 8, a0=PI/8); m.band(I, [(0, .25), (0, 1.05), (.12, 1.05), (.12, 1.13), (-.2, 1.13)], 'ceramic_teal'); m.poly([(*p, 1.12) for p in I], 'wood')
    for i, p in enumerate(I): m.cyl(*p, .25, 2.7, .06, 'brass', 8, top=False)
    m.c and m.c.prism(O, 0, 3.3, 'c')
    for i in range(8):
        if i not in (1, 2): a, b = I[i], I[(i+1) % 8]; m.raw([(*a, 1.12), (*b, 1.12), (*b, 2.6), (*a, 2.6)], [(0, 1, 2, 3)], 'glass')
    m.lathe([(1.5, 2.6), (2.15, 2.66), (2.2, 2.75), (2.1, 2.82), (1.3, 3.25), (.5, 3.7), (.3, 3.75), (.25, 4.0), (.05, 4.3), (0, 4.8)], 24 if m.lod == 0 else 8, 'patina'); m.lathe([(2.16, 2.68), (2.23, 2.74), (2.16, 2.8)], 24 if m.lod == 0 else 8, 'lamp_warm')
    if m.lod == 0:
        for i in range(8):
            a, b = I[i], I[(i+1) % 8]
            with m.edge(a, b): m.box(.12, 1.03, -.04, 0, .4, .92, 'wood', .02, skip='k'); m.box(.0, 1.15, -.05, 0, 2.35, 2.6, 'iron_black', skip='k')
        [m.box(-.5+i*.18, -.38+i*.18, .8, 1.1, 1.13, 1.38, c, .01) for i, c in enumerate(['fabric_awning', 'ceramic_white', 'fabric_teal', 'brass', 'ceramic_white', 'terracotta'])]; stool(m, .4, 2.3); stool(m, -.9, 2.1)
@prop(3)
def tram_stop(m):
    m.box(-5, 5, -1.6, 1.6, 0, .3, 'limestone', .05, skip='b', col=True); m.box(-4.9, 4.9, 1.25, 1.45, .3, .305, 'sign_amber', skip='b')
    for x in (-3.6, 0, 3.6): m.tube([(x, -1.2, .3), (x, -1.2, 2.2), (x, -.9, 2.9), (x, -.1, 3.25), (x, 1.2, 3.35)], .09, 'patina', 8); m.c and m.c.cbox(x, -1.2, .3, .2, .2, 3, 'c')
    n = 8; Y = [-1.6+3.3*i/n for i in range(n+1)]; z = lambda y: 3.0+.5*math.sin((y+1.6)/3.3*PI*.62); m.sheet([[(x, y, z(y)) for y in Y] for x in (-4.6, 4.6)], 'glass_clear'); m.sheet([[(x, y, z(y)-.05) for y in Y] for x in (-4.6, 4.6)], 'glass_clear', flip=True)
    for x in (-4.6, -2.3, 0, 2.3, 4.6): m.tube([(x, y, z(y)) for y in Y], .05, 'brass', 5)
    m.box(-3.4, 3.4, -1.3, -1.24, .8, 2.3, 'glass_clear'); m.box(-3, 3, -1.15, -.75, .72, .78, 'wood', .02); [m.box(x-.04, x+.04, -1.1, -.8, .3, .72, 'brass') for x in (-2.5, 0, 2.5)]; m.c and m.c.box(-4.6, 4.6, -1.6, 1.7, 3.0, 3.4, 'c')
    with m.at((0, 1.72, 0), 180): m.box(-1.8, 1.8, -.06, .06, 2.9, 3.35, 'iron_black', .03); m.box(-1.7, 1.7, -.08, -.06, 2.98, 3.27, 'sign_teal', skip='k')
@prop()
def traffic_light(m):
    m.lathe([(.16, 0), (.16, .15), (.07, .25), (.055, 3.3), (.09, 3.35), (0, 3.45)], 10, 'iron_black'); m.c and m.c.cyl(0, 0, 0, 3.4, .1, 'c', 5); m.tube([(0, 0, 3.2), (0, .3, 3.25), (0, .34, 3.25)], .03, 'brass', 5); m.box(-.17, .17, .1, .34, 2.35, 3.3, 'patina', .06)
    for i, c in enumerate(('sign_teal', 'sign_amber', 'sign_coral')):
        z = 2.53+i*.3
        with m.at((0, .34, 0), 180): m.raw([(.095*math.cos(2*PI*k/12), -.012, z+.095*math.sin(2*PI*k/12)) for k in range(12)], [range(12)], c); m.arcs(0, z, .1, .13, 10, 170, 8, -.13, 0, 'patina', back=False)
@prop()
def bollard(m): m.lathe([(.14, 0), (.14, .06), (.1, .1), (.085, .7), (.115, .74), (.115, .8), (.08, .9), (0, .95)], 14, 'iron_black'); m.lathe([(.117, .75), (.122, .77), (.117, .79)], 14, 'lamp_warm'); m.c and m.c.cyl(0, 0, 0, .95, .12, 'c', 6)
@prop()
def bin(m):
    m.lathe([(.24, 0), (.24, .05), (.27, .08), (.29, .85), (.26, .88)], 16, 'patina'); [m.lathe([(r, z), (r+.015, z+.02), (r, z+.04)], 16, 'brass') for r, z in ((.272, .14), (.288, .76))]; m.lathe([(.27, 1.0), (.3, 1.03), (.2, 1.14), (0, 1.18)], 16, 'patina'); [m.cbox(.25*math.cos(a), .25*math.sin(a), .86, .03, .03, .17, 'brass') for a in (0, 1.57, 3.14, 4.71)]; m.lathe([(0, .7), (.25, .7)][::-1], 12, 'rubber'); m.c and m.c.cyl(0, 0, 0, 1.15, .3, 'c', 8)
@prop(2, extra=None)
def crate(m):
    s = .5; m.cbox(0, 0, .05, .9, .9, .9, 'wood_light', skip=''); 
    for x in (-1, 1):
        for y in (-1, 1): m.cbox(x*.45, y*.45, 0, .1, .1, 1.0, 'wood', .012)
        for z in (0, .9): m.box(-.4, .4, x*.5-(.1 if x > 0 else 0), x*.5+(0 if x > 0 else .1), z, z+.1, 'wood', .012); m.box(x*.5-(.1 if x > 0 else 0), x*.5+(0 if x > 0 else .1), -.4, .4, z, z+.1, 'wood', .012)
    if m.lod == 0:
        for a in range(4):
            with m.at((0, 0, 0), a*90): m.raw([(-.4, -.49, .1), (-.28, -.49, .1), (.4, -.49, .78), (.4, -.49, .9), (.28, -.49, .9), (-.4, -.49, .22), (-.4, -.45, .22), (-.28, -.45, .1), (.4, -.45, .78), (.28, -.45, .9)], [(0, 1, 2, 3, 4, 5), (5, 4, 9, 6), (1, 7, 8, 2)], 'wood'); [m.cbox(x*.45, -.505, z, .05, .02, .05, 'brass') for x in (-1, 1) for z in (.03, .92)]
    m.c and m.c.cbox(0, 0, 0, 1, 1, 1, 'c')
@prop()
def canister(m):
    m.lathe([(.26, 0), (.3, .04), (.3, .16), (.24, .2)], 18, 'steel_dark'); m.lathe([(.22, .18), (.22, .92)], 18, 'glass'); m.lathe([(.12, .2), (.15, .35), (.12, .55), (.15, .75), (.12, .92)], 12, 'gun_glow'); m.lathe([(.24, .9), (.3, .95), (.3, 1.06), (.22, 1.14), (.1, 1.16), (.1, 1.24), (0, 1.26)], 18, 'gun_accent'); [m.tube([(.255*math.cos(a), .255*math.sin(a), .1), (.255*math.cos(a), .255*math.sin(a), 1.0)], .025, 'brass', 6) for a in [i*PI/3 for i in range(6)]]; m.tube([(-.14, 0, 1.12), (-.14, 0, 1.32), (.14, 0, 1.32), (.14, 0, 1.12)], .02, 'steel', 6); m.lathe([(.302, .97), (.31, 1.0), (.302, 1.03)], 18, 'gun_hot'); m.c and m.c.cyl(0, 0, 0, 1.2, .3, 'c', 8)
@prop(3)
def billboard(m):
    for x in (-3, 3): m.tube([(x, -.35, 0), (x, -.35, 6.8)], .11, 'steel_dark', 6); m.tube([(x, -1.7, 0), (x, -.4, 4.5)], .07, 'steel_dark', 6); m.tube([(x, -1.7, 0), (x, -.35, 1.8)], .05, 'steel_dark', 4)
    m.box(-4.2, 4.2, -.25, .0, 2.2, 7.0, 'patina', .06, col=True); m.box(-4.35, 4.35, -.2, .12, 6.95, 7.2, 'brass', .04); m.box(-4.35, 4.35, -.2, .12, 2.0, 2.25, 'brass', .04); [m.box(s*4.2-.12, s*4.2+.12, -.2, .14, 2.1, 7.1, 'brass', .04) for s in (-1, 1)]
    m.raw([(4.0, .06, 2.4), (-4.0, .06, 2.4), (-4.0, .06, 6.8), (4.0, .06, 6.8)], [(0, 1, 2, 3)], 'hologram', [(0, 0), (1, 0), (1, 1), (0, 1)]); m.box(-3.9, 3.9, .1, .9, 1.55, 1.6, 'steel_dark'); m.lod == 0 and rail(m, [(-3.9, .88, 1.6), (3.9, .88, 1.6)], .9, 'steel_dark', col=False)
    if m.lod == 0: [m.tube([(x, 0, 7.1), (x, .7, 7.6), (x, 1.0, 7.45)], .025, 'brass', 5) or m.lathe([(0, 7.42), (.1, 7.36), (.12, 7.3)], 8, 'lamp_warm', x, 1.0) for x in (-2.8, 0, 2.8)]
@prop()
def banner(m):
    m.tube([(0, 0, 0), (0, 1.35, .05)], .03, 'brass', 6); m.lathe([(0, 0), (.06, .06), (0, .12)], 8, 'brass', 0, 1.4); m.cbox(0, .03, -.15, .16, .06, .4, 'brass', .02); G = [[(.03*math.sin(z*2+y*3), .25+y*.95, -.02-z) for y in (0, .33, .66, 1)] for z in [0, .8, 1.6, 2.4, 3.2]]
    for f in (0, 1): m.sheet(G, 'fabric_teal', flip=bool(f)); m.sheet([[(p[0]+(.004 if f else -.004), .25+(p[1]-.25)*.12+.42, p[2]) for p in r] for r in G], 'fabric_cream', flip=bool(f))
    b = [(.03*math.sin(3.2*2+y*3), .25+y*.95, -3.22) for y in (0, .5, 1)]; m.raw([*b, (0, .725, -3.8)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'fabric_awning')
@prop()
def holo_terminal(m):
    m.lathe([(.42, 0), (.42, .06), (.3, .1)], 20, 'limestone_dark'); m.box(-.16, .16, -.12, .08, .08, 1.0, 'ceramic_white', .05); m.box(-.03, .03, .08, .095, .15, .95, 'gun_glow', skip='f'); A = [(-.45, .14, .98), (.45, .14, .98), (.45, -.14, 1.18), (-.45, -.14, 1.18)]; m.raw([(x, y, z-.07) for x, y, z in A]+A, [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)][0:0] or [(0, 3, 2, 1), (4, 7, 3, 0), (5, 4, 0, 1), (6, 5, 1, 2), (7, 6, 2, 3)][::1], 'ceramic_white') if 0 else m.box(-.45, .45, -.14, .14, .98, 1.05, 'ceramic_white', .03); m.box(-.4, .4, -.1, .1, 1.05, 1.055, 'gun_glow', skip='b')
    m.raw([(.55, -.05, 1.2), (-.55, -.05, 1.2), (-.55, -.05, 1.95), (.55, -.05, 1.95)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'hologram', [(0, 0), (1, 0), (1, 1), (0, 1)]); [m.tube([(s*.42, 0, 1.0), (s*.6, -.05, 1.2), (s*.6, -.05, 1.9)], .015, 'brass', 6) for s in (-1, 1)]; m.c and m.c.cbox(0, 0, 0, .8, .4, 1.1, 'c')
@prop(3)
def antenna_mast(m):
    m.cbox(0, 0, 0, 1.6, 1.6, .3, 'concrete_dark', .04, col=True); [m.tube([(x*.6, y*.6, .3), (x*.12, y*.12, 9)], .05, 'steel_dark', 5) for x in (-1, 1) for y in (-1, 1)]
    for i in range(7):
        t0, t1 = i/7, (i+1)/7; r0, r1 = .6-.48*t0, .6-.48*t1; z0, z1 = .3+8.7*t0, .3+8.7*t1; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for a, b in zip(C, C[1:]+C[:1]): m.lod == 0 and m.tube([(a[0]*r0, a[1]*r0, z0), (b[0]*r1, b[1]*r1, z1)], .022, 'steel', 4)
    antenna(m, 0, 0, 8.8, 4.5)
    for z, a in ((4, 0), (6, 140)):
        with m.at((0, 0, z), a): m.ob(nx.lathe([(0, 0), (.35, .05), (.62, .2), (.7, .36), (.66, .36), (.58, .22), (.33, .09), (0, .04)], 18 if m.lod == 0 else 8, 'ceramic_white', axis='y', at=(0, .35, 0))); m.tube([(0, .3, 0), (0, .85, 0)], .03, 'brass', 5)
    m.c and m.c.prism(rect(.6, .6), .3, 9, 'c')
@prop()
def awning_unit(m):
    with m.at((0, 0, 0), 180): awning(m, -1.6, 1.6, 3.2, 1.6, .55)
@prop()
def railing(m): rail(m, [(-2, 0, 0), (2, 0, 0)], 1.05, style='deco')
@prop()
def railing_glass(m): rail(m, [(-2, 0, 0), (2, 0, 0)], 1.1, style='glass')
@prop(3, 1.5)
def fountain(m):
    n = 48 if m.lod == 0 else 16; m.lathe([(6.6, 0), (6.6, .15), (6.2, .17), (6.2, .32), (5.8, .34), (5.75, .75), (5.9, .8), (5.9, .92), (5.2, .92), (5.2, .3)], n, 'limestone'); m.lathe([(0, .70), (5.22, .70)][::-1], n, 'water'); m.lathe([(5.205, .74), (5.15, .78), (5.205, .82)], n, 'brass')
    m.lathe([(1.5, .3), (1.4, .9), (.8, 1.3), (.55, 2.2), (.9, 2.5), (2.5, 2.95), (2.75, 3.15), (2.7, 3.25), (2.3, 3.1)], n//2, 'limestone'); m.lathe([(0, 3.12), (2.42, 3.12)][::-1], n//2, 'water'); m.lathe([(.5, 3.0), (.35, 3.6), (.3, 4.3), (.5, 4.5), (1.2, 4.75), (1.32, 4.88), (1.05, 4.82)], n//2, 'patina'); m.lathe([(0, 4.83), (1.12, 4.83)][::-1], n//2, 'water'); m.lathe([(.2, 4.8), (.16, 5.4), (.3, 5.6), (.42, 5.95), (.3, 6.3), (.1, 6.5), (0, 7.1)], 14, 'brass')
    if m.lod < 2:
        for i in range(8):
            a = 2*PI*i/8; c, s = math.cos(a), math.sin(a); p = [(4.4*c, 4.4*s, .8), (3.9*c, 3.9*s, 2.2), (3.2*c, 3.2*s, 3.0), (2.4*c, 2.4*s, 3.2), (1.9*c, 1.9*s, 3.1)]; m.tube(p, .05, 'water', 6, radii=[.03, .04, .05, .07, .1]); m.lathe([(.22, .5), (.18, .8), (.05, .95)], 8, 'brass', 4.4*c, 4.4*s)
        for i in range(12): a = 2*PI*(i+.5)/12; c, s = math.cos(a), math.sin(a); t = .22; m.raw([(2.72*math.cos(a-t), 2.72*math.sin(a-t), 3.2), (2.72*math.cos(a+t), 2.72*math.sin(a+t), 3.2), (3.0*math.cos(a+t), 3.0*math.sin(a+t), 2.4), (3.0*math.cos(a-t), 3.0*math.sin(a-t), 2.4), (3.1*math.cos(a+t), 3.1*math.sin(a+t), .7), (3.1*math.cos(a-t), 3.1*math.sin(a-t), .7)], [(3, 2, 1, 0), (5, 4, 2, 3)], 'water', [(i*.3, 2), (i*.3+.3, 2), (i*.3+.3, 1.4), (i*.3, 1.4), (i*.3+.3, 0), (i*.3, 0)]) if i % 2 == 0 else None
    if m.c: m.c.prism(ngon(6.2, 12), 0, .3, 'c'); m.c.band(ngon(5.9, 16), [(0, 0), (0, .92), (-.65, .92), (-.65, .3)], 'c'); m.c.prism(ngon(1.5, 8), 0, 2.9, 'c'); m.c.prism(ngon(2.7, 10), 2.5, 3.2, 'c', bot=True); m.c.prism(ngon(1.1, 6), 3.2, 5.8, 'c')
@prop(3, 1.2)
def statue(m):
    """The Courier: a stylised winged figure holding a ring, on a stepped plinth."""
    m.prism(chrect(3.2, 3.2, .5), 0, .35, 'limestone_dark', col=True); m.prism(chrect(2.6, 2.6, .4), .35, .7, 'limestone'); m.prism(chrect(2.0, 2.0, .35), .7, 2.6, 'limestone', col=True, P1=chrect(1.7, 1.7, .3)); m.prism(chrect(2.1, 2.1, .35), 2.6, 2.85, 'limestone'); m.box(-.6, .6, 1.0, 1.03, 1.2, 2.1, 'brass')
    b = 'patina'; k = 14 if m.lod == 0 else 6
    def limb(p, r): m.tube(p, .1, b, k, radii=r)
    limb([(-.22, .1, 2.85), (-.24, .0, 3.35), (-.17, .06, 3.9), (-.1, 0, 4.4)], [.09, .13, .14, .19]); limb([(.35, -.45, 2.9), (.28, -.3, 3.35), (.2, 0, 3.85), (.1, 0, 4.4)], [.08, .12, .15, .19]); m.box(-.32, -.12, -.05, .35, 2.85, 2.97, b, .04)
    limb([(0, 0, 4.25), (0, .02, 4.6), (0, .03, 4.95), (0, .0, 5.3), (0, 0, 5.5), (0, .02, 5.62)], [.24, .2, .27, .3, .12, .1]); limb([(0, .03, 5.58), (0, .05, 5.72), (0, .05, 5.86), (0, .03, 6.0)], [.1, .16, .17, .07])
    limb([(.28, 0, 5.32), (.5, .1, 5.7), (.42, .15, 6.2), (.2, .15, 6.6)], [.11, .09, .075, .06]); limb([(-.28, 0, 5.32), (-.62, .05, 5.15), (-.95, .25, 5.3)], [.11, .08, .06])
    m.ob(nx.lathe([(.55, -.05), (.62, 0), (.55, .05), (.48, 0), (.55, -.05)], 24 if m.lod == 0 else 10, 'brass', axis='y', at=(.05, .15, 7.1)))
    for s in (-1, 1):
        for i in range(6): a = rad(25+i*17); l = 1.9-.16*i; d = (s*math.cos(a), -.25, math.sin(a)); p = np.array([s*.15, -.22, 5.0]); q = p+np.array(d)*l; w = np.array([s*math.sin(a), 0, -math.cos(a)])*.14; m.raw([p, p+w, q+w*.6, q, p+[0, -.05, 0], p+w+[0, -.05, 0], q+w*.6+[0, -.05, 0], q+[0, -.05, 0]], [(0, 1, 2, 3), (3, 2, 1, 0), (7, 6, 5, 4), (4, 5, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], 'brass')
    G = [[(x*(1+.25*t), -.2-.35*t+.08*math.sin(x*9), 5.3-2.3*t) for x in (-.3, -.1, .1, .3)] for t in (0, .33, .66, 1)]; m.sheet(G, b); m.sheet(G, b, flip=True)
@prop()
def vending_machine(m):
    m.cbox(0, 0, .08, 1.05, .8, 1.95, 'ceramic_teal', .06, col=True); m.cbox(0, 0, 0, .95, .7, .08, 'steel_dark', skip='bt'); m.box(-.57, .57, -.43, .43, 1.95, 2.1, 'brass', .04)
    with m.at((0, .4, 0), 180): m.box(-.42, .2, -.02, 0, .75, 1.85, 'black_gloss', .01, skip='k'); m.box(.26, .44, -.04, 0, 1.0, 1.7, 'steel', .015, skip='k'); m.box(.29, .41, -.045, -.04, 1.45, 1.62, 'gun_glow', skip='k'); [m.cbox(.35, -.05, 1.1+i*.09, .05, .02, .05, 'brass') for i in range(3)]; m.box(-.35, .13, -.03, 0, .3, .55, 'steel_dark', .02, skip='k'); m.box(-.48, .48, -.05, 0, 1.9, 1.93, 'sign_coral', skip='k'); [m.lathe([(0, z), (.045, z+.01), (.045, z+.16), (.02, z+.2), (0, z+.2)], 8, c, -.34+i*.15, -.05) for z in (.82, 1.12, 1.42) for i, c in enumerate(['sign_amber', 'fabric_teal', 'sign_coral', 'ceramic_white'])]

# ---------------------------------------------------------------- monorail, bridges for it, sky dock
def _rail_section(m, path):
    pr = [(-.45, -1.1), (.45, -1.1), (.55, -.95), (.42, -.75), (.42, -.2), (.6, -.08), (.6, 0), (-.6, 0), (-.6, -.08), (-.42, -.2), (-.42, -.75), (-.55, -.95)]
    m.ob(nx.sweep(path, pr, 'limestone')); m.ob(nx.sweep(path, [(-.12, 0), (.12, 0), (.12, .07), (-.12, .07)], 'steel')); [m.ob(nx.sweep(path, [(s*.56-.03, -.05), (s*.56+.06, -.05), (s*.56+.06, .04), (s*.56-.03, .04)], 'brass')) for s in (-1, 1)] if m.lod == 0 else None
@prop(2, 1.5)
def rail_track(m):
    """20 m straight, runs along y from -10 to 10. Rail top is z=0."""
    _rail_section(m, [(0, -10, 0), (0, 10, 0)]); m.c and m.c.box(-.6, .6, -10, 10, -1.1, 0, 'c')
    if m.lod == 0: [m.box(-.62, .62, y-.12, y+.12, -1.14, -.02, 'patina', .02, skip='t') for y in (-9.6, 0, 9.6)]; [m.box(s*.45-.02, s*.45+.02, -9, 9, -.52, -.46, 'lamp_warm') for s in (-1, 1)]
@prop(2, 1.5)
def rail_curve(m):
    """90 degree curve, radius 30, starts at (0,0) heading +y, ends at (30,30) heading +x (clockwise)."""
    n = 24 if m.lod == 0 else 10; p = [(30-30*math.cos(PI/2*i/n), 30*math.sin(PI/2*i/n), 0) for i in range(n+1)]; _rail_section(m, p)
    if m.c:
        for a, b in zip(p[::3], p[3::3]):
            with m.edge(a[:2], b[:2]): m.c.box(0, math.hypot(b[0]-a[0], b[1]-a[1]), -.6, .6, -1.1, 0, 'c')
@prop(3, 2)
def rail_pylon(m):
    """Carries the track 10 m above ground (rail top z=10); foot continues to z=-8 for use in water."""
    k = 14 if m.lod == 0 else 8; m.lathe([(1.5, -8), (1.5, -.2), (1.7, 0), (1.7, .5), (1.2, .9), (.72, 1.6), (.55, 5), (.62, 7.0), (1.0, 8.0)], k, 'limestone'); m.lathe([(.74, 1.5), (.8, 1.6), (.74, 1.7)], k, 'brass')
    if m.lod < 2:
        for s in (-1, 1): m.tube([(0, 0, 6.2), (s*.7, 0, 7.4), (s*1.15, 0, 8.6), (s*.95, 0, 9.4)], .2, 'patina', 8, radii=[.3, .26, .2, .16])
    m.cbox(0, 0, 8.0, 2.0, 1.1, .92, 'limestone', .1); m.c and (m.c.cyl(0, 0, -8, .8, 1.6, 'c', 8), m.c.cyl(0, 0, .8, 8.9, .75, 'c', 6))
@prop(3, 1.2)
def monorail_car(m):
    """Suspended nose to nose tram, 13 m long along y, sits on a rail whose top is z=0."""
    L = 13; n = 26 if m.lod == 0 else 10; S = lambda t: (min(1, (1-abs(2*t-1)**5)**.45+.02)); Y = [(-L/2)+L*i/n for i in range(n+1)]; sec = [(-1.0, -.55), (-1.22, .1), (-1.32, .8), (-1.32, 1.5), (-1.22, 2.2), (-.9, 2.75), (-.4, 2.98), (.4, 2.98), (.9, 2.75), (1.22, 2.2), (1.32, 1.5), (1.32, .8), (1.22, .1), (1.0, -.55)]
    G = [[(x*(.55+.45*S(i/n)), y, .55+(z-.55)*(.25+.75*S(i/n))+.0) for x, z in sec] for i, y in enumerate(Y)]
    for j in range(13): m.sheet([[G[i][j], G[i][j+1]] for i in range(n+1)], 'glass' if j in (3, 9) or (0) else 'ceramic_white' if j in (4, 5, 6, 7, 8) else 'fabric_awning' if 0 else ('ceramic_teal' if j in (1, 11) else 'ceramic_white'), flip=True)
    m.sheet([[G[i][13], G[i][0]] for i in range(n+1)], 'steel_dark', flip=True); [m.poly([p for p in (G[i] if i else G[i][::-1])], 'glass') for i in (0, n)]
    if m.lod < 2:
        for j in (3, 5, 8, 10): m.tube([(p[0]*1.005, p[1], p[2]) for p in [G[i][j] for i in range(n+1)]], .03, 'brass', 5)
        for y in (-3.6, 0, 3.6):
            for s in (-1, 1): m.box(s*1.3, s*1.36, y-.7, y+.7, .0, 2.2, 'ceramic_teal', .02); m.box(s*1.33, s*1.375, y-.55, y+.55, .8, 2.0, 'glass')
        for s in (-1, 1): [m.box(x-.12, x+.12, s*L/2-.06, s*L/2+.06, .35, .5, 'headlight', .02) for x in (-.42, .42)]
        m.box(-.5, .5, -4, 4, 2.95, 3.12, 'patina', .06); m.box(-1.25, 1.25, -5, 5, .1, .16, 'wood', skip='b') if 0 else None
    [m.box(s*.72-.2, s*.72+.2, y-1.0, y+1.0, -1.2, .1, 'steel_dark', .05) for s in (-1, 1) for y in (-3.8, 3.8)]; m.c and m.c.box(-1.35, 1.35, -L/2, L/2, -.5, 3.0, 'c')
@prop(3, 2)
def sky_dock(m):
    """Mooring tower for sky-ships: pier deck 18 x 8 m at z=14 with a cradle and a crane."""
    [m.tube([(x, y, -8), (x*.8, y*.8, 14)], .4, 'patina', 8) for x in (-5, 5) for y in (-3.2, 3.2)]
    for z in (3, 8.5): r = 1-.2*(z+8)/22; [m.tube([(a[0]*r*5, a[1]*r*3.2, z), (b[0]*r*5, b[1]*r*3.2, z)], .16, 'patina', 5) for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]
    if m.lod == 0: [m.tube([(s*5*.95, y*3.2*.95, -1), (-s*5*.84, y*3.2*.84, 10)], .08, 'brass', 5) for s in (-1, 1) for y in (-1, 1)]
    m.box(-9, 9, -4, 4, 13.6, 14, 'limestone', .1, col=True); m.box(-8.8, 8.8, -3.8, 3.8, 14, 14.03, 'wood', skip='b'); m.box(-9.05, 9.05, -4.05, 4.05, 13.7, 13.78, 'brass'); rail(m, [(-8.8, -3.8, 14), (8.8, -3.8, 14)], 1.1); rail(m, [(-8.8, 3.8, 14), (-8.8, -3.8, 14)], 1.1); rail(m, [(8.8, -3.8, 14), (8.8, 3.8, 14)], 1.1)
    [m.cbox(x, 3.6, 14, .5, .5, .7, 'brass', .06, col=True) for x in (-7, -2.5, 2.5, 7)]; m.cbox(-5.5, -1.5, 14, 3, 3, 3, 'ceramic_white', .1, col=True); m.lathe([(2.4, 17), (2.4, 17.2), (1.2, 18.2), (.2, 18.6), (.05, 20.5), (0, 20.5)], 16, 'patina', -5.5, -1.5); m.box(-6.5, -4.5, .0, .03, 15.1, 16.4, 'glass'); m.box(-4.0, -3.96, -2.4, -.6, 15.1, 16.4, 'glass')
    m.tube([(6, -2, 14), (6, -2, 20)], .22, 'steel_dark', 8); m.tube([(6, -3.6, 19.6), (6, 7.5, 20.6)], .16, 'gun_accent', 6); m.tube([(6, 7, 20.5), (6, 7, 16)], .03, 'steel', 4); m.lod == 0 and m.tube([(6, -2, 22), (6, 4, 20.4)], .04, 'steel', 4); m.tube([(6, -2, 20), (6, -2, 22)], .1, 'steel_dark', 5)
    if m.lod < 2: [m.box(x-.15, x+.15, 3.85, 4.12, 13.82, 13.98, 'sign_coral') for x in range(-8, 9, 4)]
    # lift shaft down to the quay
    m.box(-1.3, 1.3, -6.4, -3.9, -2, 16.8, 'glass_clear', skip='b'); [m.cbox(x, y, -3, .2, .2, 20, 'brass') for x in (-1.3, 1.3) for y in (-6.4, -3.9)]; m.c and m.c.box(-1.3, 1.3, -6.4, -3.9, -2, 16.8, 'c')

# ---------------------------------------------------------------- parkour (top surface at z=0)
def _pk(m, P, th=.45, top='paving'):
    m.band(P, [(-.5, -th-.25), (-.12, -th), (0, -th*.8), (0, -.12), (-.04, -.06)], 'ceramic_white'); m.band(P, [(0, -.3), (.03, -.27), (.03, -.2), (0, -.17)], 'gun_glow'); m.band(P, [(-.04, -.07), (-.04, 0), (-.3, 0)], 'brass'); m.poly([(*p, 0) for p in offset(P, -.3)], top); m.poly([(*p, -th-.25) for p in offset(P, -.5)[::-1]], 'steel_dark'); m.c and m.c.prism(P, -th-.2, 0, 'c', bot=True)
    if m.lod == 0: m.lathe([(0, -th-.75), (.18, -th-.7), (.42, -th-.45), (.5, -th-.25)], 16, 'patina'); m.lathe([(.2, -th-.72), (.3, -th-.62), (.16, -th-.66)], 16, 'gun_glow')
@prop()
def pk_platform_a(m): _pk(m, chrect(4, 4, .5))
@prop()
def pk_platform_b(m): _pk(m, chrect(6, 3, .5)); planter(m, 1.9, 2.6, -.9, .9, 0, .4, 'ceramic_white', 'leaf', 1, .6)
@prop()
def pk_platform_c(m): _pk(m, ngon(1.5, 28 if m.lod == 0 else 12), top='wood')
@prop()
def pk_mover(m):
    _pk(m, chrect(4, 3, .8), top='steel_dark'); [m.box(-1.2+i*.8-.3, -1.2+i*.8+.3, s*1.0-.05, s*1.0+.05, 0, .012, 'sign_amber', skip='b') for i in range(4) for s in (-1, 1)]; [m.ob(nx.lathe([(.34, -.12), (.42, -.1), (.42, .1), (.34, .12), (.34, -.12)], 20, 'brass', axis='x', at=(s*2.15, 0, -.35))) for s in (-1, 1)]; [m.lathe([(0, -.45), (.2, -.35), (0, -.25)], 10, 'gun_hot', s*2.15, 0) for s in (-1, 1)]
@prop()
def pk_bumper(m):
    n = 32 if m.lod == 0 else 14; m.lathe([(0, -.35), (1.2, -.35), (1.45, -.2), (1.5, 0), (1.42, .12), (1.25, .14)], n, 'ceramic_white'); m.lathe([(1.28, .1), (1.22, .2), (1.12, .2), (1.08, .12)], n, 'gun_hot'); m.lathe([(1.1, .12), (.9, .17), (.45, .22), (0, .24)], n, 'fabric_teal'); [m.lathe([(r+.05, .235-.09*r*r), (r, .26-.09*r*r), (r-.05, .235-.09*r*r)], n, 'gun_glow') for r in (.35, .7)]; [m.cbox(1.36*math.cos(a), 1.36*math.sin(a), .08, .16, .16, .12, 'brass', .03) for a in [i*PI/4 for i in range(8)]]; m.c and m.c.prism(ngon(1.45, 12), -.35, .2, 'c')
@prop()
def pk_ring(m):
    """Boost ring, inner diameter 6 m, faces +y, centre at the origin."""
    n = 40 if m.lod == 0 else 18; m.ob(nx.lathe([(3.0, -.12), (3.08, -.3), (3.4, -.34), (3.55, -.15), (3.55, .15), (3.4, .34), (3.08, .3), (3.0, .12), (3.0, -.12)], n, 'ceramic_white', axis='y')); m.ob(nx.lathe([(2.99, -.09), (2.96, 0), (2.99, .09)], n, 'gun_glow', axis='y')); [m.ob(nx.lathe([(3.2, s*.33), (3.24, s*.36), (3.28, s*.33)], n, 'brass', axis='y')) for s in (-1, 1)]
    for i in range(6): a = 2*PI*i/6+PI/6; c, s = math.cos(a), math.sin(a); M = np.array([[c, 0, -s, 3.5*c], [0, 1, 0, 0], [s, 0, c, 3.5*s], [0, 0, 0, 1]]); 
    for i in range(6):
        a = 2*PI*i/6+PI/6
        with m.at(M=[[math.cos(a), 0, -math.sin(a), 0], [0, 1, 0, 0], [math.sin(a), 0, math.cos(a), 0], [0, 0, 0, 1]]): m.box(3.35, 3.85, -.42, .42, -.35, .35, 'patina', .07); m.box(3.84, 3.88, -.25, .25, -.05, .05, 'gun_hot'); [m.raw([(3.5, s*.42, -.22), (3.5, s*.42, .22), (3.15, s*.42, 0)], [(0, 1, 2), (2, 1, 0)], 'sign_teal') for s in (-1, 1)]
@prop()
def pk_beam(m):
    m.box(-.3, .3, -4, 4, -.35, 0, 'limestone', .05, col=True); [m.box(s*.3, s*.33, -3.8, 3.8, -.22, -.14, 'gun_glow') for s in (-1, 1)]; [m.box(-.36, .36, y-.15, y+.15, -.4, .01, 'brass', .03) for y in (-3.8, 0, 3.8)]
@prop()
def pk_goal(m):
    _pk(m, ngon(3, 32 if m.lod == 0 else 12)); n = 24 if m.lod == 0 else 10
    for r in (2.2, 1.5, .8): m.lathe([(r+.06, .001), (r+.06, .012), (r-.06, .012), (r-.06, .001)], n, 'gun_glow')
    A = [(-2.4*math.cos(PI*i/n), 0, 1.6+2.4*math.sin(PI*i/n)) for i in range(n+1)]; m.tube([(-2.4, 0, 0)]+A+[(2.4, 0, 0)], .16, 'brass', 8); m.tube([(x*.9, 0, 1.6+(z-1.6)*.9) for x, y, z in A], .05, 'sign_amber', 6); [m.cbox(s*2.4, 0, 0, .7, .7, .5, 'limestone', .06, col=True) for s in (-1, 1)]; m.lathe([(0, 4.1), (.35, 4.45), (0, 5.0)], 6, 'gun_hot')

# ---------------------------------------------------------------- interiors
@prop(2, .6)
def arcade_cabinet(m):
    """Meridian cabinet: ceramic shell, fluted brass flanks, hooded 4:3 screen (separate node `screen`)."""
    side = [(-.42, 0), (.36, 0), (.36, .78), (.5, .9), (.5, .98), (.2, 1.06), (.06, 1.72), (.34, 1.84), (.38, 2.12), (.1, 2.2), (-.42, 2.12)]   # y,z  front = +y
    for s in (-1, 1): m.ob(nx.extrude(side, .06, 'ceramic_teal', bev=.012 if m.lod == 0 else 0, axis='x', at=(s*.40, 0, 0))); m.tube([(s*.40, y, z) for y, z in side], .022, 'brass', 6, closed=True, up=(1, 0, 0))
    F = [((-.42, 2.12), (-.42, 0), 'wood'), ((.36, 0), (.36, .78), 'ceramic_white'), ((.36, .78), (.5, .9), 'steel_dark'), ((.5, .9), (.5, .98), 'brass'), ((.5, .98), (.2, 1.06), 'steel_dark'), ((.2, 1.06), (.06, 1.72), 'iron_black'), ((.06, 1.72), (.34, 1.84), 'steel_dark'), ((.34, 1.84), (.38, 2.12), 'sign_amber'), ((.38, 2.12), (.1, 2.2), 'ceramic_white'), ((.1, 2.2), (-.42, 2.12), 'ceramic_white')]
    for (y0, z0), (y1, z1), mt in F: m.raw([(.38, y0, z0), (-.38, y0, z0), (-.38, y1, z1), (.38, y1, z1)], [(0, 1, 2, 3)], mt)
    with m.at((0, .36, 0), 180): [m.box(-.3+i*.1-.015, -.3+i*.1+.015, -.02, 0, .12, .7, 'brass', skip='k') for i in range(7)]; m.box(-.14, .14, -.035, 0, .32, .56, 'steel_dark', .01, skip='k'); m.box(-.03, .03, -.045, -.03, .44, .5, 'gun_hot', skip='k')
    z = lambda y: 1.06-(y-.2)/.3*.08
    for sx, c in ((-.2, 'fabric_awning'),): m.lathe([(.04, z(.34)), (.045, z(.34)+.015), (0, z(.34)+.02)], 10, 'brass', sx, .34); m.tube([(sx, .34, z(.34)), (sx, .33, z(.34)+.09)], .01, 'steel', 6); m.lathe([(0, z(.34)+.08), (.028, z(.34)+.1), (0, z(.34)+.135)], 10, c, sx, .33)
    for i, (x, y) in enumerate(((.06, .33), (.15, .37), (.24, .36), (.10, .26), (.19, .29))): m.lathe([(.028, z(y)-.002), (.028, z(y)+.012), (.02, z(y)+.014), (.02, z(y)+.024), (0, z(y)+.026)], 10, ['sign_coral', 'sign_teal', 'sign_amber', 'sign_white', 'sign_coral'][i], x, y)
    m.box(-.36, .36, -.44, -.42, .3, 1.8, 'steel_dark'); m.c and m.c.box(-.43, .43, -.42, .48, 0, 2.15, 'c')
def _screen(M):
    m = MB(0); a, b = np.array([0, .185, 1.115]), np.array([0, .075, 1.66]); u = (b-a)/np.linalg.norm(b-a); nrm = np.array([0, u[2], -u[1]]); h = .51; w = h*4/3; c = (a+b)/2+nrm*.012; X = np.array([1, 0, 0]); p = lambda s, t: c+X*s*w/2+u*t*h/2
    m.raw([p(1, -1), p(-1, -1), p(-1, 1), p(1, 1)], [(0, 1, 2, 3)], 'black_gloss', [(0, 0), (1, 0), (1, 1), (0, 1)]); M.add(m.build('screen'), 'screen')
P_['arcade_cabinet'] = (P_['arcade_cabinet'][0], 2, .6, _screen)
@prop(2, .8)
def workbench(m):
    m.box(-1.5, 1.5, -.42, .42, .86, .95, 'wood', .015, col=True); m.box(-1.52, 1.52, .4, .44, .85, .96, 'brass', .008); [m.box(s*1.35-.06, s*1.35+.06, y-.06, y+.06, 0, .86, 'steel_dark', .01) for s in (-1, 1) for y in (-.34, .34)]; m.box(-1.45, 1.45, -.36, .36, .2, .24, 'steel'); m.box(.5, 1.42, -.38, .38, .3, .84, 'ceramic_teal', .02); [m.box(.54, 1.38, .38, .4, .34+i*.17, .48+i*.17, 'ceramic_teal', .008) or m.box(.82, 1.1, .4, .42, .42+i*.17, .44+i*.17, 'brass') for i in range(3)]
    m.box(-1.5, 1.5, -.46, -.42, .95, 1.95, 'patina', .01); m.box(-1.4, 1.4, -.36, -.28, 1.9, 1.95, 'steel_dark'); m.box(-1.35, 1.35, -.35, -.29, 1.88, 1.9, 'lamp_warm', skip='t')
    if m.lod: return
    [m.box(-1.3+i*.19-.018, -1.3+i*.19+.018, -.42, -.39, 1.25, 1.25+.2+.08*(i % 4), ['steel', 'wood_light', 'brass'][i % 3], .005) or m.box(-1.3+i*.19-.04, -1.3+i*.19+.04, -.42, -.38, 1.42+.08*(i % 4), 1.5+.08*(i % 4), 'steel_dark', .008) for i in range(9)]
    m.box(-1.25, -.95, .1, .4, .95, 1.02, 'steel_dark', .02); m.box(-1.2, -1.0, .15, .35, 1.02, 1.12, 'steel_dark', .02); [m.box(-1.22, -.98, y, y+.05, 1.12, 1.24, 'steel', .01) for y in (.14, .29)]; m.tube([(-1.1, .25, 1.16), (-1.1, .52, 1.16)], .015, 'steel', 6)
    m.box(-.5, .3, -.2, .25, .95, .965, 'fabric_teal'); m.box(-.35, .0, -.05, .1, .965, 1.05, 'gun_body', .02); m.tube([(0, .02, 1.02), (.22, .02, 1.02)], .02, 'gun_metal', 8); m.lathe([(0, .97), (.05, .98), (.05, 1.08), (0, 1.09)], 10, 'gun_glow', .15, .18)
    m.lathe([(.09, .95), (.09, .97), (.015, .98)], 12, 'brass', .85, -.2); m.tube([(.85, -.2, .97), (.8, -.2, 1.35), (.6, 0, 1.55)], .014, 'brass', 6); m.lathe([(.02, 1.58), (.1, 1.5), (.09, 1.49)], 12, 'ceramic_teal', .58, .02); m.lathe([(0, 1.49), (.06, 1.5), (0, 1.54)], 8, 'lamp_warm', .58, .02); [m.box(1.0+i*.13, 1.1+i*.13, -.3, -.1, .95, 1.1+.05*i, ['gun_accent', 'ceramic_white', 'brass'][i], .01) for i in range(3)]
@prop(2, .8)
def shop_counter(m):
    n = 24 if m.lod == 0 else 8; A = [rad(200+140*i/n) for i in range(n+1)]; arc = lambda r, z: [(r*math.cos(a), r*math.sin(a)+2.6, z) for a in A]   # bulges towards -y; flip to face +y
    with m.at((0, 0, 0), 180), m.at((0, .0, 0)):
        Q = lambda r0, z0, r1, z1, mt: m.sheet([arc(r0, z0), arc(r1, z1)], mt, flip=True)
        Q(2.6, 0, 2.6, .12, 'steel_dark'); Q(2.6, .12, 2.68, .16, 'brass'); Q(2.68, .16, 2.68, .3, 'lamp_warm'); Q(2.68, .3, 2.75, .34, 'brass'); Q(2.75, .34, 2.75, 1.0, 'wood'); Q(2.75, 1.0, 2.9, 1.04, 'brass'); Q(2.9, 1.04, 2.9, 1.1, 'limestone'); Q(2.9, 1.1, 2.1, 1.1, 'limestone'); Q(2.1, 1.1, 2.1, 0, 'wood')
        for e in (0, n): a = A[e]; c, s = math.cos(a), math.sin(a); V = [(r*c, r*s+2.6, z) for r, z in ((2.1, 0), (2.75, 0), (2.75, 1.0), (2.9, 1.04), (2.9, 1.1), (2.1, 1.1))]; m.raw(V, [range(6) if e == 0 else range(5, -1, -1)], 'limestone')
        if m.lod == 0:
            for i in range(0, n+1, 2): a = A[i]; m.tube([(2.76*math.cos(a), 2.76*math.sin(a)+2.6, .36), (2.76*math.cos(a), 2.76*math.sin(a)+2.6, .98)], .022, 'brass', 5)
        if m.c: [m.c.raw([(r*math.cos(a), r*math.sin(a)+2.6, z) for a in (A[i], A[min(i+n//4, n)]) for r in (2.1, 2.88) for z in (0, 1.1)], [(0, 1, 3, 2), (4, 6, 7, 5), (2, 3, 7, 6), (0, 4, 5, 1), (1, 5, 7, 3)], 'c') for i in range(0, n, n//4)]
        x, y = 2.5*math.cos(rad(235)), 2.5*math.sin(rad(235))+2.6; m.cbox(x, y, 1.1, .5, .36, .06, 'brass', .015); m.cbox(x, y, 1.16, .42, .3, .22, 'ceramic_teal', .03); m.box(x-.19, x+.19, y+.0, y+.04, 1.38, 1.62, 'hologram')
        for i, a in enumerate((262, 280, 300)): x, y = 2.5*math.cos(rad(a)), 2.5*math.sin(rad(a))+2.6; m.lathe([(.16, 1.1), (.16, 1.14), (.03, 1.16), (.03, 1.24)], 12, 'brass', x, y); m.lathe([(0, 1.24), (.11, 1.3), (.13, 1.42), (.08, 1.52), (0, 1.55)], 12, ['gun_glow', 'gun_hot', 'ceramic_white'][i], x, y)
@prop(2, 1)
def portal_gate(m):
    """7 m ring gate facing +y. Energy surface is the separate node `disc`."""
    n = 48 if m.lod == 0 else 20; cz = 4.0
    m.ob(nx.lathe([(2.9, -.18), (3.0, -.36), (3.3, -.42), (3.5, -.22), (3.5, .22), (3.3, .42), (3.0, .36), (2.9, .18), (2.9, -.18)], n, 'limestone', axis='y', at=(0, 0, cz))); m.ob(nx.lathe([(2.88, -.1), (2.84, 0), (2.88, .1)], n, 'gun_glow', axis='y', at=(0, 0, cz))); [m.ob(nx.lathe([(3.12, s*.42), (3.17, s*.46), (3.22, s*.42)], n, 'brass', axis='y', at=(0, 0, cz))) for s in (-1, 1)]
    for i in range(12):
        a = 2*PI*i/12
        with m.at(M=[[math.cos(a), 0, -math.sin(a), 0], [0, 1, 0, 0], [math.sin(a), 0, math.cos(a), cz], [0, 0, 0, 1]]): m.box(2.95, 3.72, -.5, .5, -.2, .2, 'patina' if i % 3 else 'brass', .05); m.box(3.05, 3.55, .5, .52, -.05, .05, 'gun_glow'); m.box(3.05, 3.55, -.52, -.5, -.05, .05, 'gun_glow')
    m.prism(chrect(6.4, 4.4, .8), 0, .25, 'limestone_dark', col=True); m.prism(chrect(5.2, 3.2, .6), .25, .55, 'limestone', col=True); [m.cbox(s*2.7, 0, .25, 1.3, 1.6, 2.0, 'limestone', .12, col=True) for s in (-1, 1)]; [m.tube([(s*3.2, .9, .3), (s*3.9, .7, 1.8), (s*3.75, .4, 3.2)], .07, 'copper', 6) for s in (-1, 1)]; [m.tube([(s*3.2, -.9, .3), (s*3.9, -.7, 1.8), (s*3.75, -.4, 3.2)], .07, 'copper', 6) for s in (-1, 1)]
    m.box(-1.6, 1.6, 1.0, 1.05, .55, .56, 'gun_glow', skip='b')
    if m.c: [m.c.raw([(r*math.cos(b), y, cz+r*math.sin(b)) for b in (a, a+PI/6) for r in (2.9, 3.6) for y in (-.45, .45)], [(0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], 'c') for a in [i*PI/6 for i in range(12)]]
def _disc(M):
    m = MB(0); n = 48; V = [(2.9*math.cos(2*PI*i/n), 0, 4+2.9*math.sin(2*PI*i/n)) for i in range(n)]; uv = [(.5-.5*math.cos(2*PI*i/n), .5+.5*math.sin(2*PI*i/n)) for i in range(n)]; m.raw(V+[(0, 0, 4)], [(i, n, (i+1) % n) for i in range(n)]+[((i+1) % n, n, i) for i in range(n)], 'hologram', uv+[(.5, .5)]); M.add(m.build('disc'), 'disc', pivot=(0, 0, 4))
P_['portal_gate'] = (P_['portal_gate'][0], 2, 1, _disc)

def sheet(names, out, cols=8, cell=4.0, **k):
    nx.reset()
    for i, n in enumerate(names):
        m = MB(0, nx.hash_name(n) % 9999); m.c = MB(0); P_[n][0](m); o = m.build(n); P = np.concatenate(m.P); a, b = P.min(0), P.max(0); s = min(1, cell*.85/max((b-a)[:2].max(), (b-a)[2]*.8)); o.scale = (s, s, s); c = (a+b)/2*s; o.location = (-(i % cols)*cell-c[0]+cols*cell/2, -(i//cols)*cell-c[1], -a[2]*s if a[2] < 0 else 0); print(n, m.tris(), a.round(2), b.round(2), len(m.mats), flush=True)
    r = (len(names)-1)//cols+1; nx.preview('x', target=(cell/2, -(r-1)*cell/2, cell*.3), dist=cols*cell*1.35, yaw=8, pitch=32, size=(1500, int(1500*(r*.62+.35)/cols*1.15)), samples=14, path=out, **k)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'prev': sheet(a[2:] or list(P_), a[1])
    else:
        for n in a or list(P_): nx.reset(); f, l, d, x = P_[n]; make(n, f, lods=l, dist=d, extra=x, rays=24)
