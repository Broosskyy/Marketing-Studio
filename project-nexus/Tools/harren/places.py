"""The large buildings of Eichfurt and the mill: church, tavern, guildhall, smithy, water mill. All can be entered on the ground floor."""
from walls import *
OAK, DK, GLOW = 'harren_timber', 'harren_timber_dark', 'harren_lamp'
def hearth(m, M, w=1.9, h=2.9, cols=None):
    """Open fireplace against a wall, front towards +z."""
    [bx(m, 'harren_stone_dark', .32, 1.15, .75, (s*(w/2-.16), 0, .38), M=M) for s in (-1, 1)]; bx(m, 'harren_stone_dark', w, h-1.15, .62, (0, 1.15, .31), M=M); bx(m, DK, w+.3, .16, .9, (0, 1.12, .42), M=M); bx(m, 'harren_stone_dark', w-.6, .12, 1.0, (0, 0, .5), M=M); bx(m, 'black' if False else 'harren_iron', w-.64, 1.1, .04, (0, .05, .04), M=M)
    for k in range(4): m.add(DK, cyl(.07, .8, 7).at(M=T((0, 0, 0), 0, 1, 0, 90)), M @ T((.4, .2+.09*(k % 2), .32+.11*k), 12*(k-1.5)))
    [m.add(GLOW, ball(.09, 1, (x, .24+y, .42+z), (1.3, .8, 1)), M) for x, y, z in ((-.2, 0, 0), (.05, .06, .1), (.24, 0, -.05), (0, 0, -.1))]
    for x, hh, z in ((-.18, .42, .4), (.02, .60, .46), (.2, .36, .38)): m.add(GLOW, lathe([(.0, 0), (.075, hh*.25), (.04, hh*.65), (.002, hh)], 6).at(x, .26, z), M)
    bcol(cols, 'hearth', (w, h, .95), (0, h/2, .47), M)
def candle(m, M, h=.16): m.add('harren_cloth', cyl(.022, h, 6), M); m.add(GLOW, lathe([(0, 0), (.014, .02), (0, .06)], 5).at(0, h+.005, 0), M)
def mug(m, M): m.add(PK, cyl(.05, .13, 8), M); m.add('harren_cloth', cyl(.048, .02, 8).at(0, .125, 0), M)
def chandelier(m, M, r=.7, drop=.9):
    m.add('harren_rope', tube([(0, 0, 0), (0, -drop, 0)], .018, 4), M); a = np.linspace(0, 2*pi, 17); m.add(DK, tube(np.stack([np.cos(a)*r, np.full(17, -drop-.35), np.sin(a)*r], 1), .05, 5), M)
    for k in range(4): a = k*pi/2; m.add('harren_rope', tube([(0, -drop, 0), (math.cos(a)*r, -drop-.33, math.sin(a)*r)], .012, 4), M)
    for k in range(8): a = k*pi/4; candle(m, M @ T((math.cos(a)*r, -drop-.31, math.sin(a)*r)), .13)
def tavern_room(m, W, D, h, cols):
    zb = -D/2+.42
    bx(m, PK, 4.6, 1.08, .12, (-1.2, .12, zb+1.65)); bx(m, DK, 4.8, .08, .62, (-1.2, 1.2, zb+1.5)); bx(m, PK, .12, 1.08, 1.6, (1.05, .12, zb+.85)); bcol(cols, 'bar', (4.8, 1.2, .6), (-1.2, .7, zb+1.5)); [bx(m, DK, .07, .95, .03, (-3.3+k*.7, .18, zb+1.73)) for k in range(7)]
    for y in (.9, 1.45, 2.0):
        bx(m, PK, 4.2, .05, .32, (-1.2, y, zb+.17))
        for k in range(15):
            if m.rng.random() < .82: x = -3.1+k*.27; hh = m.rng.uniform(.16, .3); m.add(('harren_brass', 'harren_cloth_green', 'harren_bread', 'harren_cloth_blue')[int(m.rng.integers(4))], lathe([(.06, 0), (.065, hh*.6), (.02, hh*.8), (.022, hh)], 7).at(x, y+.05, zb+.17))
    [barrel(m, T((-W/2+.95+k*.8, .12, zb+.6), 0, 1.0), .36, .95) for k in range(1)]
    for k in range(3): M = T((3.0+k*.95 if k < 2 else 3.5, .5 if k < 2 else 1.28, zb+.6)) @ T((0, 0, -.4), 0, 1, 90); barrel(m, M, .40, .9)
    bx(m, DK, 2.4, .4, .7, (3.5, .1, zb+.6)); bcol(cols, 'casks', (2.3, 1.7, 1.), (3.5, .85, zb+.6)); hearth(m, T((W/2-.42, .12, .9), 270), 2.1, h-.15, cols)
    for x, z, yaw in ((-3.4, .4, 90), (-3.2, 3.0, 4), (.2, 1.0, 87), (2.9, 3.0, -5)):
        M = T((x, .12, z), yaw); table(m, M, 1.9, .82, cols=cols); [bench(m, M @ T((0, 0, s*.72)), 1.8) for s in (-1, 1)]; candle(m, M @ T((.1, .76, 0)), .12); [mug(m, M @ T((q, .76, s*.24))) for q, s in ((-.6, 1), (.5, -1), (-.1, -1))]; m.add('harren_bread', ball(.12, 1, (0, 0, 0), (1.5, .7, 1)), M @ T((-.35, .83, 0), 30))
    [chandelier(m, T((x, h-.2, .8)), .62, .35) for x in (-2.4, 2.0)]; m.add('harren_cloth_red', cloth((-1.6, 2.6, zb+.03), (1., 2.6, zb+.03), (1., 2.6, zb+.03), (-1.6, 2.6, zb+.03), 0, 3)) if False else None
def tavern(m, cols): h, c = house(m.lv, seed=5, w=11.4, d=9.4, floors=3, fh=2.75, turn=True, dorm=3, bay=True, sign='shield', style=1, inn=tavern_room, jet=.32, flowers=.8, chim=1, rh=6.0); m.parts += h.parts; cols is not None and cols.extend(c)
def guild_room(m, W, D, h, cols):
    M = T((0, .12, -1.6)); table(m, M, 3.4, 1.1, cols=cols); [bench(m, M @ T((0, 0, s*.9)), 3.2) for s in (-1, 1)]; [candle(m, M @ T((x, .76, 0)), .2) for x in (-1, 0, 1)]; chandelier(m, T((0, h-.2, -1.4)), .8, .25); [crate(m, T((-W/2+1.1, .12, -D/2+1.1+k*.7), 5*k)) for k in range(2)]; m.add('harren_cloth_blue', cloth((-2.2, 2.5, -D/2+.46), (-.8, 2.5, -D/2+.46), (-.8, .7, -D/2+.46), (-2.2, .7, -D/2+.46), .02, 6, 2, .03)); m.add('harren_cloth_gold', cloth((.8, 2.5, -D/2+.46), (2.2, 2.5, -D/2+.46), (2.2, .7, -D/2+.46), (.8, .7, -D/2+.46), .02, 6, 2, .03))
def turret(m, M, r=1.0, h=2.6, spire=4.2, clock=True):
    """Small tower on a ridge, with clock faces."""
    bx(m, PK, 2*r, h, 2*r, M=M); [bx(m, OAK, .18, h, .18, (a*r, 0, b*r), M=M) for a in (-1, 1) for b in (-1, 1)] if m.lv < 2 else None
    for k in range(4):
        F = M @ T((0, 0, 0), 90*k) @ T((0, 0, r))
        if clock: m.add('harren_cloth', plate([(math.cos(a)*r*.68, h*.58+math.sin(a)*r*.68) for a in np.linspace(0, 2*pi, 20 if m.lv == 0 else 10, endpoint=False)], .08), F); m.lv < 2 and (bar(m, IR, F, (0, h*.58), (.1, h*.58+r*.52), .07, .03, .05), bar(m, IR, F, (0, h*.58), (r*.36, h*.58-.08), .08, .03, .05), m.add('harren_brass', tube(np.stack([np.cos(np.linspace(0, 2*pi, 21))*r*.70, h*.58+np.sin(np.linspace(0, 2*pi, 21))*r*.70, np.full(21, .05)], 1), .05, 4), F))
    m.add('harren_slate', lathe([(r*1.75, h-.1), (r*1.25, h+spire*.18), (r*.62, h+spire*.45), (.05, h+spire)], 4).at(M=T(yaw=45)), M); m.add('harren_brass', ball(.13, 1, (0, h+spire+.05, 0)), M); m.lv < 2 and m.add(IR, cyl(.03, .9, 5).at(0, h+spire, 0), M)
def guildhall(m, cols): h, c = house(m.lv, seed=9, w=11.5, d=9.0, floors=3, fh=2.9, turn=False, dorm=2, bay=True, style=3, inn=guild_room, arcade=True, jet=.3, flowers=.9, chim=1, rh=7.6, shut='harren_cloth_red'); m.parts += h.parts; cols is not None and cols.extend(c); y = 2.9*1.08+2.9*2; turret(m, T((0, y+7.0, 1.2)))
def smithy(m, cols):
    h, c = house(m.lv, seed=13, w=5.8, d=8.2, floors=2, dorm=1, jet=.25, style=0); X = T((-2.5, 0, 0)); m.parts += [(n, q.at(M=X)) for n, q in h.parts]; cols is not None and cols.extend(moved(c, X)); lv = m.lv
    x0, x1, z0, z1 = .55, 6.0, -3.9, 3.4; w, d = x1-x0, z1-z0; cx, cz = (x0+x1)/2, (z0+z1)/2; bx(m, ST, w, 1.75, d, (cx, -1.6, cz)); floor(m, 'harren_cobble', w-.1, d-.1, .16, (cx, cz)); bcol(cols, 'house', (w, 1.75, d), (cx, -.72, cz)); wallm(m, ST, T((cx, 0, z0), 180), w, 2.9, .4, [(-.6, 1.3, 1., .9, 'win')], cols, y0=.1); wallm(m, ST, T((x1, 0, cz), 90), d, 1.1, .35, [], cols, y0=.1)
    [bx(m, OAK, .24, 3.0, .24, (a, .12, b)) for a, b in ((x1-.2, z1-.2), (cx, z1-.2), (x0+.2, z1-.2), (x1-.2, cz-.4))]; cols is not None and [bcol(cols, 'post', (.26, 3, .26), (a, 1.6, b)) for a, b in ((x1-.2, z1-.2), (cx, z1-.2), (x0+.2, z1-.2))]; [bx(m, OAK, w, .24, .22, (cx, y, z)) for y, z in ((3.05, z1-.2), (3.05, cz-.4))]
    X_, Z_ = np.meshgrid(np.linspace(x0-.3, x1+.45, 6 if lv < 2 else 2), [z0-.5, cz, z1+.7]); Y_ = 4.75-(Z_-z0)*.20+(nfbm(X_, Z_, 0, 2, 5)-.5)*.06*(lv < 2); m.add('harren_shingle', up_grid(X_, Y_+.12, Z_, np.stack([X_, -Z_], 2))); m.add(PK, up_grid(X_, Y_, Z_, np.stack([Z_, X_], 2), -1)); m.add(OAK, strip(np.stack([X_[-1], Y_[-1]-.08, Z_[-1]], 1), np.stack([X_[-1], Y_[-1]+.15, Z_[-1]], 1), (0, 0, 1))); m.add(OAK, strip(np.stack([X_[:, -1], Y_[:, -1]-.08, Z_[:, -1]], 1), np.stack([X_[:, -1], Y_[:, -1]+.15, Z_[:, -1]], 1), (1, 0, 0))); m.add(ST, Mesh([(x1, 1.1, z0), (x1, 1.1, z0), (x1, 1.1, z0)], [[0, 1, 2]])) if False else None; bcol(cols, 'roof', (w+.6, .16, d+1.2), (cx, 4.0, cz)) if False else None
    M = T((4.9, .14, -2.6)); bx(m, 'harren_stone_dark', 1.9, .95, 1.7, M=M); bx(m, 'harren_stone_dark', 1.9, 1.2, .3, (0, .95, -.7), M=M); m.add('harren_stone_dark', lathe([(1.25, 0), (.55, 1.5), (.45, 4.0)], 4).at(M=T((0, 2.1, -.15), 45)), M); bcol(cols, 'forge', (1.9, 3., 1.7), (0, 1.5, 0), M)
    if lv < 2: rng = m.rng; q = many(ico(0), [T((rng.uniform(-.55, .55), .98+rng.random()*.1, rng.uniform(-.35, .55)), rng.random()*360, rng.uniform(.07, .13)) for _ in range(60 if lv == 0 else 16)]); m.add(GLOW, q, M); q = many(ico(0), [T((rng.uniform(-.75, .75), .97+rng.random()*.06, rng.uniform(-.45, .75)), rng.random()*360, rng.uniform(.06, .12)) for _ in range(60 if lv == 0 else 12)]); m.add('harren_iron', q, M)
    if lv == 2: return
    A = T((2.9, .16, -.4), 20); m.add(DK, cyl(.30, .55, 10), A); bx(m, IR, .2, .22, .3, (0, .55, 0), M=A); bx(m, IR, .26, .16, .74, (0, .77, 0), M=A); m.add(IR, lathe([(.12, 0), (.004, .38)], 8).at(M=T((0, .85, .36), 0, 1, 90)), A); bcol(cols, 'anvil', (.6, .95, .9), (0, .48, 0), A); bx(m, PK, 2.2, .1, .75, (1.9, .95, -3.05)); [bx(m, OAK, .12, .82, .6, (a, .14, -3.05)) for a in (1., 2.8)]; bcol(cols, 'bench', (2.2, 1., .75), (1.9, .6, -3.05)); barrel(m, T((3.2, .15, -2.9)), .36, .8); [bar(m, IR, T((1.9, 0, z0+.05)), (-.9+k*.3, 1.75), (-.9+k*.3, 2.35+.1*(k % 3)), .05, .04) for k in range(7)] if lv == 0 else None
    G = T((5.0, .16, 1.9)); m.add('harren_trim', lathe([(.001, -.09), (.42, -.09), (.45, 0), (.42, .09), (.001, .09)], 16).at(M=T((0, .75, 0), 0, 1, 0, 90)), G); [bx(m, OAK, .08, .85, .5, (s*.2, 0, 0), M=G) for s in (-1, 1)]; bcol(cols, 'grind', (.6, 1.1, .9), (0, .55, 0), G); lampion(m, T((cx, 3.05, z1-.2))); hang(m, T((x1-.2, 2.55, z1-.05)), 'round') if lv == 0 else None
def spire(m, M, r, h, mat='harren_slate', n=8, flare=1.28):
    pr = [(r*flare, -.25), (r*1.02, h*.07), (r*.72, h*.28), (r*.36, h*.64), (.05, h)]; q = lathe(pr, n).at(M=T(yaw=180/n)).flat() if n <= 8 and m.lv < 2 else lathe(pr, n).at(M=T(yaw=180/n)); q.uv = np.stack([np.arctan2(q.v[:, 0], q.v[:, 2])*r, -q.v[:, 1]], 1).astype(np.float32); m.add(mat, q, M); m.add('harren_brass', ball(.2, 1, (0, h+.12, 0)), M); m.lv < 2 and (m.add('harren_brass', cyl(.045, 1.5, 5).at(0, h, 0), M), bx(m, 'harren_brass', .8, .08, .08, (0, h+.95, 0), M=M)); m.lv < 2 and m.add(PK, lathe([(r*flare, -.25), (.01, -.2)], n).at(M=T(yaw=180/n)), M)
def church(m, cols):
    lv = m.lv; S_, H, W, F_ = 'harren_stone_big', 7.4, 10.4, .32; z0, z1 = -8.2, 8.0; L = z1-z0; zc = (z0+z1)/2
    bx(m, S_, W+.5, 1.95, L+.5, (0, -1.6, zc)); bx(m, S_, 6.4, 1.95, 6., (0, -1.6, 10.7)); m.add(S_, extrude([(-4.1, -8), (4.1, -8), (4.1, -10.2), (2.6, -12.9), (-2.6, -12.9), (-4.1, -10.2)], 1.95).at(0, -1.6, 0)); bcol(cols, 'house', (W+.5, 1.92, L+.5), (0, -.64, zc)); bcol(cols, 'house', (6.4, 1.92, 6.), (0, -.64, 10.7)); bcol(cols, 'house', (8.2, 1.92, 5), (0, -.64, -10.5))
    win = [(-L/2+L*(k+.5)/5, 2.3, 1.25, 3.9, 'lancet') for k in range(5)]
    for s in (1, -1):
        wallm(m, S_, T((s*W/2, 0, zc), 90*s), L, H, .7, win, cols, y0=F_, inner='harren_plaster')
        for k in range(6):
            z = z0+L*k/5; z = min(max(z, z0+.4), z1-.4); M = T((s*(W/2), 0, z), 90*s); bx(m, S_, .8, 4.6, 1.1, (0, -.5, .5), M=M); V = np.array([(-.4, 4.1, 1.05), (.4, 4.1, 1.05), (.4, 5.9, 0), (-.4, 5.9, 0)], float); m.add('harren_trim', quad(*V, [[0, 0], [.8, 0], [.8, 2], [0, 2]]).flatn((0, .5, .86)), M); [m.add(S_, Mesh([(q*.4, 4.1, 0), (q*.4, 4.1, 1.05), (q*.4, 5.9, 0)], [[0, 1, 2]], [(q, 0, 0)]*3, [(0, 0), (1.05, 0), (0, 1.8)]), M) for q in (-1, 1)] if lv < 2 else None; bcol(cols, 'buttress', (.8, 5, 1.1), (0, 2., .5), M)
    M = T((0, H, zc), 90); on = roof(m, M, L, W, 6.8, .45, .1, 'harren_slate', 'harren_plank_dark', .015, .10, 2)
    for z, yaw in ((z1, 0), (z0, 180)): E = T((0, 0, z), yaw); wallm(m, S_, E, W, H, .7, [(0, F_, 2.0, 3.1, 'arch')] if yaw == 0 else [(0, F_, 6.2, 6.6, 'arch')], cols, y0=F_, inner='harren_plaster'); tri(m, S_, E @ T((0, H, 0)), W, 6.7); lv < 2 and tri(m, 'harren_plaster', E @ T((0, H, -.7), 180), W, 6.7)
    # choir with five sides
    P = [(4.1, -8.2), (4.1, -10.2), (2.6, -12.9), (-2.6, -12.9), (-4.1, -10.2), (-4.1, -8.2)]
    for k in range(5): a, b = np.array(P[k], float), np.array(P[k+1], float); c = (a+b)/2; ln = np.linalg.norm(b-a); n = np.array([(b-a)[1], -(b-a)[0]]); n = n*np.sign(n @ (c-[0, -9.])); wallm(m, S_, T((c[0], 0, c[1]), math.degrees(math.atan2(n[0], n[1]))), ln, 6.6, .55, [(0, 2.2, 1.15, 3.5, 'lancet')], cols, y0=F_, inner='harren_plaster')
    apex = (0, 11.2, -8.4); Q = [np.array([p[0]*1.1, 6.45, -9+(p[1]+9)*1.1]) for p in P]
    for k in range(5): a, b = Q[k], Q[k+1]; n = np.cross(b-a, np.array(apex)-a); n = n*np.sign(n[1]); w = np.linalg.norm(b-a); m.add('harren_slate', Mesh([a, b, apex], [[0, 1, 2]], [n/np.linalg.norm(n)]*3, [(0, 0), (w, 0), (w/2, 6)])); lv < 2 and m.add('harren_plaster', Mesh([a, b, apex], [[0, 1, 2]], [-n/np.linalg.norm(n)]*3, [(0, 0), (w, 0), (w/2, 6)]))
    # tower
    tw, th, tz = 5.8, 19.5, 10.7
    for k in range(4):
        E = T((0, 0, tz), 90*k) @ T((0, 0, tw/2)); hs = [(s*1.05, 14.6, 1.1, 3.2, 'lancet') for s in (-1, 1)]+[(0, 9.2, .7, 1.8, 'lancet')]
        if k == 0: hs = hs[:2]+[(0, 5.4, 1.2, 3.0, 'lancet'), (0, F_, 2.2, 3.7, 'arch')]
        if k == 2: hs = [(0, F_, 2.0, 3.1, 'arch')]+hs[:2]
        wallm(m, S_, E, tw, th, .8, hs, cols, y0=F_, cell=1.6)
        for y in (5.0, 8.6, 13.8, th-.2): bx(m, 'harren_trim', tw+.36, .28, .2, (0, y, .06), M=E, sides='swetb')
        if lv < 2 or k == 0: G = E @ T((0, 11.9, .0)); m.add('harren_cloth', plate([(math.cos(a)*.95, math.sin(a)*.95) for a in np.linspace(0, 2*pi, 24 if lv == 0 else 12, endpoint=False)], .14), G); bar(m, IR, G, (0, 0), (.12, .74), .08, .03, .08); bar(m, IR, G, (0, 0), (.46, -.12), .1, .03, .08); lv < 2 and m.add('harren_brass', tube(np.stack([np.cos(np.linspace(0, 2*pi, 25))*.98, np.sin(np.linspace(0, 2*pi, 25))*.98, np.full(25, .08)], 1), .06, 4), G)
        for s in (-1, 1): bx(m, 'harren_trim', .55, th-.6, .16, (s*(tw/2-.2), F_, .03), M=E, sides='swe')
    spire(m, T((0, th, tz)), tw/2, 13.5); lv == 0 and floor(m, 'harren_plank', tw-1.6, tw-1.6, 5.2, (0, tz), up=-1); lv == 0 and [m.add('harren_brass', lathe([(.0, .62), (.18, .6), (.24, .3), (.42, 0), (.40, .02), (.0, .1)], 14).at(x, 15.2, tz)) for x in (-.7, .7)]
    stairs(m, 'harren_trim', T((0, -.2, tz+tw/2+.95), 180), 3.2, 3, .17, .32, cols)
    if lv == 2: return
    floor(m, 'harren_flag', W-1.2, L, F_, (0, zc)); floor(m, 'harren_flag', 4.4, 5.4, F_, (0, 10.8)); floor(m, 'harren_flag', 7.4, 5.0, F_+.004, (0, -10.3))
    if lv == 1: face(m, 'harren_plank_dark', T((0, 0, tz+tw/2-.5)), -1.2, F_, 1.2, 4.1); return
    for s in (-1, 1): leaf(m, T((s*.55, F_, tz+tw/2-.1)), 1.08, 3.2, 96, hinge=s)
    for k in range(7):
        for s in (-1, 1): bench(m, T((s*2.35, F_, 5.6-k*1.45), 180), 3.0, .46, True, cols)
    bx(m, 'harren_trim', 3.0, .24, 2.4, (0, F_, -8.9)); bcol(cols, 'step', (3., .24, 2.4), (0, F_+.12, -8.9)); bx(m, 'harren_stone', 2.1, .95, .9, (0, F_+.24, -9.2)); bx(m, 'harren_cloth', 2.3, .05, 1.02, (0, F_+1.19, -9.2)); bx(m, 'harren_cloth_red', .6, .8, .012, (0, F_+.42, -8.73)); bcol(cols, 'altar', (2.2, 1.2, .95), (0, F_+.8, -9.2)); [candle(m, T((x, F_+1.24, -9.2)), .3) for x in (-.8, -.55, .55, .8)]; bx(m, 'harren_brass', .1, .9, .08, (0, F_+1.24, -9.35)); bx(m, 'harren_brass', .5, .1, .08, (0, F_+1.75, -9.35))
    for z in np.linspace(z0+1.6, z1-1.6, 5):   # open roof frame
        bx(m, OAK, W-1.2, .26, .24, (0, H-.3, z)); bx(m, OAK, .22, 5.4, .22, (0, H-.1, z)); [m.add(OAK, box(.18, 5.6, .18).at(M=T((s*3.4, H-.3, z), 0, 1, 0, s*41))) for s in (-1, 1)]
    [chandelier(m, T((0, H-.3, z)), .85, 2.2) for z in (-4.5, 0, 4.5)]; [m.add(c, cloth((s*(W/2-.74), 6.6, z-.5), (s*(W/2-.74), 6.6, z+.5), (s*(W/2-.74), 3.4, z+.5), (s*(W/2-.74), 3.4, z-.5), .02, 6, 2, .05)) for s in (-1, 1) for z, c in ((z0+L/5, 'harren_cloth_blue'), (z0+L*2/5, 'harren_cloth_gold'), (z0+L*3/5, 'harren_cloth_blue'), (z0+L*4/5, 'harren_cloth_gold'))]
def mill_room(m, W, D, h, cols):
    M = T((-.9, .12, -1.2)); bx(m, OAK, 2.6, .55, 2.6, M=M); m.add('harren_trim', cyl(1.05, .32, 20).at(0, .55, 0), M); m.add('harren_stone', cyl(1.0, .32, 20).at(0, .9, 0), M); m.add(PK, lathe([(.32, 1.25), (.62, 1.95), (.58, 1.95), (.05, 1.3)], 4).at(M=T(yaw=45)), M); m.add(OAK, cyl(.12, h-.6, 8).at(0, .5, 0), M); bcol(cols, 'stones', (2.6, 1.9, 2.6), (0, .95, 0), M); m.add(OAK, cyl(.16, 3.4, 8).at(M=T((0, 0, 0), 0, 1, -90)), M @ T((1.8, .9, .2))); rng = m.rng
    for k in range(7): q = lathe([(.03, 0), (.27, .03), (.30, .35), (.24, .62), (.08, .72), (.11, .80), (.02, .8)], 9).at(M=T((2.3+.55*(k % 3), .12+(.0 if k < 6 else .6), 1.4+.6*(k//3)), rng.random()*360, 1, 0, rng.uniform(-6, 6))); m.add('harren_sack', q)
    bcol(cols, 'sacks', (1.7, .8, 1.4), (2.85, .5, 1.8)); barrel(m, T((3.0, .12, -3.)), .35, .8); crate(m, T((-3., .12, 2.6), 14), .6, 'harren_hay')
def mill(m, cols):
    h, c = house(m.lv, seed=17, w=8.4, d=9.0, floors=2, fh=2.75, dorm=1, jet=.3, style=1, inn=mill_room, rh=5.6, top='harren_shingle', flowers=.6); m.parts += h.parts; cols is not None and cols.extend(c); lv = m.lv
    bx(m, 'harren_stone_big', 9.4, 4.4, .7, (0, -4.2, -4.6)); bx(m, 'harren_stone_big', .7, 4.0, 3.2, (4.0, -4.2, -6.2)); bcol(cols, 'quay', (9.4, 4.4, .7), (0, -2, -4.6)); bcol(cols, 'pier', (.7, 4., 3.2), (4., -2.2, -6.2))
    W_ = T((.4, -.55, -6.25)); r = 2.75; n = 16; seg = 32 if lv == 0 else 16; a = np.linspace(0, 2*pi, seg+1)   # wheel turns around x? its axle points along z... the paddles hang over the river
    for z in (-.62, .62): c1 = np.stack([np.cos(a)*r, np.sin(a)*r, np.full(seg+1, z)], 1); c0 = c1*[.86, .86, 1]; [m.add(OAK, strip(c0+[0, 0, q*.05], c1+[0, 0, q*.05], (0, 0, q)), W_) for q in (-1, 1)]; lv < 2 and [m.add(OAK, Mesh(*(lambda s: (s.v, s.f, np.concatenate([np.stack([np.cos(a), np.sin(a), 0*a], 1)*g]*2), s.uv))(strip(c_+[0, 0, -.05], c_+[0, 0, .05], (0, 1, 0)))), W_) for c_, g in ((c0, -1), (c1, 1))]
    for k in range(n): F = W_ @ T(roll=360*k/n); bx(m, PK, .06, .62, 1.24, (0, r*.80, 0), M=F); lv < 2 and k % 2 == 0 and [bx(m, OAK, .13, r*.9, .10, (0, 0, z), M=F) for z in (-.62, .62)]
    m.add(DK, cyl(.17, 3.2, 10).at(M=T((0, 0, 1.9), 0, 1, -90)), W_)
if __name__ == '__main__':
    a = sys.argv[1:]
    for n, f in dict(church=church, tavern=tavern, guildhall=guildhall, smithy=smithy, mill=mill).items():
        if not a or n in a: out(n, f, rays=32)
