"""Buildings and things, all parametric. Fronts face +z, everything stands on y = 0."""
from plants import *
R = np.random.default_rng

def town_mats():
    mat('timber', 'wood', '5a3f29', '3a281a', '6b6a50', k=(.24, 0, .35), bump=1.4, rough=.85, spec=.4); mat('plank', 'wood', '7d5f42', '5b432d', '73705a', k=(.17, .012, .45), bump=1.6, rough=.85, spec=.4); mat('plankgrey', 'wood', '8e8474', '6b6255', '7a7a68', k=(.16, .012, .5), bump=1.6, rough=.9, spec=.3)
    mat('plaster', 'plaster', 'efe4cc', 'c9b48c', 'a08e70', k=(.55, .3), scale=.8, bump=1.2, rough=.92, spec=.3); mat('stone', 'brick', 'b0a48c', '857a66', '6a604f', k=(.52, .27, .9, .32), bump=1.5, rough=.88, spec=.4); mat('stonebig', 'brick', 'b9ae98', '92876f', '6d6352', k=(.95, .45, .8, .3), bump=1.8, rough=.88, spec=.4); mat('trimstone', 'plaster', 'cdc1a8', 'a3967c', '8d8168', k=(.6, .2), scale=1.5, bump=1.4, rough=.85, spec=.4)
    mat('tile', 'tiles', '9c5338', '71402f', '6a6c3c', k=(.2, .26, .3, 1), bump=1.6, rough=.8, spec=.5); mat('slate', 'tiles', '5f6468', '474b50', '6f7850', k=(.24, .24, .3, .3), bump=1.5, rough=.6, spec=.8); mat('shingle', 'tiles', '7d6a52', '554635', '6b7a3a', k=(.15, .3, .5, 0), bump=1.8, rough=.9, spec=.3); mat('thatch', 'thatch', 'b89a5c', '86693a', bump=1.5, rough=.95, spec=.2)
    mat('pane', 'flat', '2c3a40', '20292c', k=(.5,), rough=.07, spec=1.6, bump=.1); mat('panelit', 'flat', '40301c', e='ff9c42', power=2.6, light=True, rough=.2, bump=0); mat('lampglow', 'flat', 'ffffff', e='ff9440', power=42, light=True, bump=0); mat('lampglass', 'glass', 'ffffff', c='fff2d8', rough=.1); mat('iron', 'metal', '3b3a3a', '5a3a28', k=(.4, 0), rough=.55, scale=6, bump=1); mat('brass', 'metal', 'c89a48', '6d5a30', k=(.35, 0), rough=.3, scale=4); mat('rope', 'cloth', 'b09a6c', '8a744c', k=(.02, 300, 0), rough=.95, spec=.2); mat('water', 'water', '1d3a3a', k=(.8, .9))
    mat('cloth', 'cloth', 'ffffff', 'f3ead8', k=(0, 420, 0), trans=.3, rough=.95, spec=.15, bump=1); mat('stripe', 'cloth', 'ffffff', 'e9dfc9', k=(.55, 420, 0), trans=.3, rough=.95, spec=.15); mat('cobble', 'cobble', '948b7d', '70685c', '4a4338', k=(.13, .9, .3), bump=1.3, rough=.82, spec=.5); mat('fruit', 'flat', 'ffffff', 'e0e0e0', k=(1,), scale=9, rough=.45); mat('bread', 'flat', 'c08a4a', '8f5a28', k=(1,), scale=14, rough=.8); mat('dirt', 'flat', '6b553c', '4a3a28', k=(1,), scale=2, rough=1, spec=.1); mat('hay', 'thatch', 'cdb06a', '98793e', bump=1.6, rough=1, spec=.1)

def gable(w, d, h, over=.45, gover=.35, t=.1, top='tile', under='plank', sag=.06, flare=.12, seed=0, ridge=True, trim='timber'):
    """Pitched roof, ridge along x, standing on y = 0 at the walls."""
    m = Model(); nx, nv = 14, 8; u = np.linspace(-1, 1, nx); v = np.linspace(0, 1, nv); X, V_ = np.meshgrid(u*(w/2+gover), v); sl = h/(d/2); run = V_*(d/2+over); wob = (nfbm(X*.6+seed*3, V_*2, 0, 2, seed)-.5)*.07
    for s in (1, -1):
        Y = h-run*sl+flare*np.maximum(V_-.72, 0)**2*12*over-sag*h*(1-(X/(w/2+gover))**2)*(1-V_*.7)+wob; Z = s*run; L = V_*math.hypot(d/2+over, h); m.add(top, grid_mesh(X, Y+t, Z, np.stack([X+seed*1.7, L], 2))); m.add(under, grid_mesh(X, Y, Z, np.stack([L, X], 2)))
        k = nv-1; m.add(trim, tube(np.stack([X[k], Y[k]+t*.45, Z[k]], 1), t*.62, 4))
        for e in (0, nx-1): m.add(trim, tube(np.stack([X[:, e], Y[:, e]+t*.35, Z[:, e]], 1), t*.95, 4))
    if ridge: n = int((w+2*gover)/.36); xs = np.linspace(-w/2-gover, w/2+gover, n); half = lathe([(.115, 0), (.125, .4)], 8, 180).at(M=T((0, 0, 0), 0, 1, 0, -90)); half = half.at(M=T((-.2, 0, 0), 0, 1, -90)); m.add(top, many(half, [T((x, h+t*.75-sag*h*(1-(x/(w/2+gover))**2), 0), 0, 1, 0, 2) for x in xs]))
    return m
def hip(w, d, h, over=.5, t=.1, top='tile', under='plank', curve=.0, trim='timber'):
    """Hipped roof. curve > 0 sweeps the corners up."""
    m = Model(); r = max(w-d, 0)/2; W, D = w/2+over, d/2+over; n = 12; v = np.linspace(0, 1, n)[:, None]; q = np.linspace(-1, 1, 15)[None]; prof = lambda s: h*((1-s)**(1+curve)-(over/(d/2+over))*0)
    for (ax, s) in (('z', 1), ('z', -1), ('x', 1), ('x', -1)):
        if ax == 'z': X = q*(r+v*(W-r)); Z = s*v*D+0*q
        else: X = s*(r+v*(W-r))+0*q; Z = q*v*D
        Y = prof(v)+curve*.45*np.abs(q)**4*v**3*over*2-h*over/(d/2+over)*.0; L = v*math.hypot(D, h)+0*q; Q = X if ax == 'z' else Z; m.add(top, grid_mesh(X, Y+t, Z, np.stack([Q+0*Y, L], 2))); m.add(under, grid_mesh(X, Y, Z, np.stack([L, Q+0*Y], 2))); m.add(trim, tube(np.stack([X[-1], Y[-1]+t*.4, Z[-1]], 1), t*.7, 4)); m.add(trim, tube(np.stack([X[:, -1], Y[:, -1]+t, Z[:, -1]], 1), t*.8, 5))
    if r: m.add(trim, tube([(-r, h+t, 0), (r, h+t, 0)], t*1.1, 6))
    return m

def window(w=.9, h=1.2, lit=0, shutters=None, sill=True, flowers_=0, frame_='timber', bars=2, rng=None):
    m = Model(('panelit' if lit else 'pane', quad((-w/2, 0, .03), (w/2, 0, .03), (w/2, h, .03), (-w/2, h, .03)))); f = .07
    for a, b in (((-w/2, 0), (-w/2, h)), ((w/2, 0), (w/2, h)), ((-w/2-f/2, h), (w/2+f/2, h)), ((-w/2-f/2, 0), (w/2+f/2, 0))): m.add(frame_, beam((*a, .05), (*b, .05), f, .1, 0, (0, 0, 1)))
    for k in range(1, bars): x = -w/2+w*k/bars; m.add(frame_, beam((x, 0, .045), (x, h, .045), .035, .05, 0, (0, 0, 1)))
    for k in range(1, max(2, int(h/.42))): y = h*k/max(2, int(h/.42)); m.add(frame_, beam((-w/2, y, .045), (w/2, y, .045), .03, .05, 0, (0, 0, 1)))
    if sill: m.add(frame_, box(w+.24, .07, .2, (0, -.09, .08), .01))
    if shutters is not None:
        for s in (-1, 1): m.add('plank', box(w/2, h+.06, .045, (s*(w*.76), -.03, .07), .008).tint(np.array(shutters)*1.6)); [m.add('iron', box(w*.4, .04, .02, (s*(w*.72), y, .1))) for y in (h*.2, h*.8)]
    if flowers_: rng = rng or R(1); m.add('plank', box(w+.1, .2, .22, (0, -.29, .2), .01)); p = np.stack([rng.uniform(-w/2, w/2, 60), rng.uniform(-.12, .1, 60), rng.uniform(.1, .32, 60)], 1); m.add('ivy', leaves(rng, np.repeat(p[:, None], 3, 1)+np.array([0, .05, 0])*np.arange(3)[None, :, None], 7, .09, 0, .6, .7, .05, tint=1)); m.add('petal', many(ico(1).at(scale=.045), [T(p[i]+[0, .1, .05], 0, rng.uniform(.6, 1.2)) for i in range(34)], np.array([[(.9, .16, .14), (.95, .5, .6), (1, .85, .4)][int(flowers_*7+i) % 3] for i in range(34)])))
    return m
def door(w=1.05, h=2.05, arch_=False, col=(1, 1, 1), step=True, frame_='timber'):
    m = Model(('plank', box(w, h, .07, (0, 0, .04), .01).tint(col))); [m.add('iron', box(w*.72, .05, .02, (-.1, y, .085))) for y in (h*.2, h*.78)]; m.add('iron', lathe([(.05, 0), (.06, .02), (.05, .04)], 10).at(M=T((w*.34, h*.48, .09), 0, 1, 90)))
    for s in (-1, 1): m.add(frame_, box(.15, h+.05, .18, (s*(w/2+.07), 0, .03), .012))
    m.add(frame_, box(w+.44, .17, .2, (0, h+.03, .03), .012)); step and m.add('trimstone', box(w+.5, .16, .5, (0, 0, .3), .03)); return m
def lantern(s=1., lit=True, hang=0, mt='iron'):
    """Glass lantern, hanging point on top."""
    m = Model((mt, lathe([(.001, 0), (.05, -.03), (.12, -.08), (.115, -.1)], 6, smooth=False)), (mt, lathe([(.1, -.36), (.115, -.38), (.05, -.42), (.001, -.43)], 6, smooth=False)), ('lampglow' if lit else 'pane', lathe([(.001, -.32), (.03, -.28), (.034, -.2), (.012, -.13), (.001, -.11)], 8)))
    for k in range(6): a = k/6*2*pi; m.add(mt, beam((math.cos(a)*.105, -.37, math.sin(a)*.105), (math.cos(a)*.108, -.09, math.sin(a)*.108), .012, .012, 0))
    m.add(mt, tube([(0, 0, 0), (0, .05+hang, 0)], .008, 5)); return Model().put(m, T(s=s)) if s != 1 else m
def lamppost(h=3.1, lit=True): m = Model(('iron', cyl(.13, .25, 8)), ('iron', tube([(0, 0, 0), (0, h, 0)], [.06, .04], 8)), ('iron', tube([(0, h-.3, 0), (.2, h-.02, 0), (.45, h, 0), (.55, h-.12, 0)], .018, 6))); return m.put(lantern(1.15, lit), T((.55, h-.16, 0)))
def bracketlamp(lit=True): return Model(('iron', tube([(0, 0, .02), (0, .22, .25), (0, .2, .5), (0, .1, .55)], .016, 6)), ('iron', box(.1, .3, .03, (0, -.1, .02)))).put(lantern(.95, lit), T((0, .08, .55)))

def framing(w, h, n, rng, brace=.6, t=.17, mid=True, openings=()):
    """Timber frame in front of a wall."""
    m = Model(); xs = np.linspace(-w/2+t/2, w/2-t/2, n+1); z = .03
    for x in xs: m.add('timber', beam((x, 0, z), (x, h, z), t*rng.uniform(.9, 1.1), .12, .012, (0, 0, 1)))
    for y in (t*.45, h-t*.45): m.add('timber', beam((-w/2, y, z+.012), (w/2, y, z+.012), t*1.1, .13, .012, (0, 0, 1)))
    for k in range(n):
        a, b = xs[k], xs[k+1]
        if k in openings: continue
        if mid: m.add('timber', beam((a, h*.52, z), (b, h*.52, z), t*.8, .1, .01, (0, 0, 1)))
        if rng.random() < brace:
            f = rng.random() < .5 if k not in (0, n-1) else k == 0; p, q = ((a, t), (b, h-t)) if not f else ((a, h-t), (b, t))
            if rng.random() < .35: m.add('timber', beam((a, t, z), (b, h-t, z), t*.7, .09, .01, (0, 0, 1))); m.add('timber', beam((a, h-t, z), (b, t, z), t*.7, .095, .01, (0, 0, 1)))
            else: m.add('timber', beam((*p, z), (*q, z), t*.75, .09, .01, (0, 0, 1)))
    return m
@cached
def house(seed=0, w=7, d=8, floors=2, fh=2.7, jet=.35, rh=None, wall=(1, 1, 1), lit=0., top='tile', base='stone', shop=False, chimney=True, frames=True, dorm=True, shut=True, flowers_=.4, turn=False):
    """Town house of timber and plaster on a stone ground floor. Gable faces front unless turn."""
    rng = R(seed); m = Model(); y = 0; W, D = w, d; sc = [(.32, .42, .30), (.5, .24, .18), (.25, .36, .46), (.6, .5, .3)][seed % 4] if shut else None
    for f in range(floors):
        h = fh*(1.08 if f == 0 else 1); g = f == 0 and base; m.add(base if g else 'plaster', box(W, h, D, (0, y, 0)).tint(None if g else wall)); m.add('stone', box(W+.16, .5, D+.16, (0, -.1, 0), .03)) if f == 0 else None
        for side, (a, b, yaw) in enumerate(((W, D, 0), (D, W, 90), (W, D, 180), (D, W, 270))):
            F = T((0, y, 0), yaw) @ T((0, 0, b/2)); n = max(2, int(round(a/1.75))); bw = a/n; op = []
            for k in range(n):
                x = -a/2+bw*(k+.5)
                if f == 0 and side == 0 and k == (n//2 if n % 2 else n//2-(seed % 2)): m.put(door(col=rng.uniform(.7, 1.3, 3)), F @ T((x, 0, 0))); op.append(k); continue
                if f == 0 and side == 0 and shop: m.put(window(bw*.8, 1.35, lit > 0, None, True, 0, bars=4), F @ T((x, .85, 0))); op.append(k); continue
                if rng.random() < (.78 if side in (0, 2) else .5): L = rng.random() < lit; m.put(window(.85 if f else .8, 1.15 if f else 1., L, sc if rng.random() < .6 and bw > 1.7 else None, True, rng.random()+.3 if rng.random() < flowers_ and side == 0 and f else 0, rng=rng), F @ T((x, .95 if f else 1.05, 0))); op.append(k)
            if not g and frames: m.put(framing(a, h, n, rng, openings=op), F)
        y += h
        if f < floors-1 and jet:
            for q in np.linspace(-W/2+.2, W/2-.2, 6): m.add('timber', box(.16, .2, D+2*jet+.1, (q, y-.1, 0), .015))
            W += 2*jet*.5; D += 2*jet
    a, b = (W, D) if turn else (D, W); rh = rh or b*.62; M = T((0, y, 0), 0 if turn else 90); m.put(gable(a, b, rh, top=top, seed=seed), M)
    for s in (0, 180): # gable walls
        G = M @ T(yaw=90+s) @ T((0, 0, a/2)); m.add('plaster', Mesh([(-b/2, 0, 0), (b/2, 0, 0), (0, rh*.97, 0)], [[0, 1, 2]], [(0, 0, 1)]*3, [(-b/2, 0), (b/2, 0), (0, rh)]).tint(wall), G)
        if frames:
            for q in (-.25, 0, .25): m.add('timber', beam((q*b, 0, .02), (q*b, rh*(1-abs(q)*2)-.1, .02), .15, .1, .01, (0, 0, 1)), G)
            m.add('timber', beam((-b*.3, rh*.38, .03), (b*.3, rh*.38, .03), .15, .1, .01, (0, 0, 1)), G)
        m.put(window(.7, .85, rng.random() < lit, None, True, 0), G @ T((b*.125, rh*.42 if frames else rh*.3, .02)))
    if chimney: cx, cz = (a*.22, b*.16) if seed % 2 else (-a*.25, -b*.14); C_ = Model(('stone', box(.75, rh*.9+.9, .62, (cx, 0, cz), .02)), ('trimstone', box(.92, .14, .8, (cx, rh*.9+.9, cz), .03))); C_.add('tile', cyl(.12, .35, 8, .09).at(cx-.17, rh*.9+1.02, cz)); C_.add('tile', cyl(.12, .3, 8, .09).at(cx+.17, rh*.9+1.02, cz)); m.put(C_, M @ T((0, .1, 0)))
    if dorm and a > 6:
        for s in (-1, 1):
            if rng.random() < .75: q = Model(('plaster', box(1.25, 1.2, 1.6).tint(wall))).put(gable(1.7, 1.45, .72, .22, .16, .07, top, sag=0, ridge=False), T((0, 1.2, 0), 90)); q.put(window(.7, .8, rng.random() < lit, None, True), T((0, .2, .8))); m.put(q, M @ T((rng.uniform(-.2, .2)*a, rh*.24, s*b*.27), 0 if s > 0 else 180))
    return m.done()
def stonehouse(seed=0, w=6, d=7, floors=1, lit=0., wall='stone', top='slate', col=(1, 1, 1), rh=None, fh=2.6, door_=True): return house(seed, w, d, floors, fh, 0, rh, col, lit, top, wall, False, True, False, False, True, 0)

def crenels(L, t=.6, h=.85, w=.75, gap=.6, mt='stone'): n = max(1, int(L/(w+gap))); s = L/n; return join([box(w, h, t, ((k-(n-1)/2)*s, 0, 0), .03) for k in range(n)])
@cached
def tower(r=3, h=14, seg=28, roofh=6., mt='stonebig', top='slate', lit=0., seed=0, over=1.16, cren=False, slits=True):
    """Round tower with a corbelled top and a cone."""
    rng = R(seed); m = Model((mt, lathe([(r*1.14, 0), (r*1.04, 1.2), (r, 2), (r*.97, h), (r*over, h+.7), (r*over, h+2.2)], seg)), ('trimstone', lathe([(r*over*1.02, h+.62), (r*over*1.06, h+.7), (r*over*1.02, h+.82)], seg)))
    for k in range(18): a = k/18*2*pi; m.add('trimstone', box(.3, .7, .5, (0, h-.05, r+.12), .03), T(yaw=math.degrees(a)))
    if cren: m.add(mt, join([box(.8, .9, .5, (0, h+2.2, r*over-.25), .03).at(yaw=k*360/12) for k in range(12)])); m.add('plank', cyl(r*over*.96, .1, seg, at=(0, h+1.9, 0)))
    if roofh: m.add(top, lathe([(r*over*1.2, 0), (r*over*1.05, roofh*.13), (r*over*.62, roofh*.5), (r*.2, roofh*.86), (.02, roofh)][::-1], seg).at(0, h+2.1, 0)); m.add('iron', tube([(0, h+2+roofh, 0), (0, h+3.6+roofh, 0)], .04, 6)); m.add('iron', ball(.13, 2, (0, h+2.4+roofh, 0)))
    if slits:
        for k in range(int(h*r*.35)): a = rng.random()*360; y = rng.uniform(2, h-1.5); L = rng.random() < lit; m.put(window(.5, 1.1, L, None, True, 0, 'trimstone', 1), T((0, y, 0), a) @ T((0, 0, r*(1-.03*y/h)-.02)))
    return m.done()
def wallrun(L, h=8, t=2., mt='stonebig'): m = Model((mt, box(L, h, t)), (mt, crenels(L, .5, .95).at(0, h, t/2-.25)), ('trimstone', box(L, .22, t+.3, (0, h-.35, 0), .04))); return m
@cached
def castle(seed=0, lit=0.):
    """Castle on a hill top about 60 m wide: ring wall, gate house, five towers, keep and hall."""
    m = Model(); P = [(-26, -14), (-8, -24), (18, -20), (29, 2), (14, 20), (-18, 18)]; n = len(P); hs = [15, 11, 17, 12, 14, 19]
    for k in range(n):
        a, b = np.array(P[k], float), np.array(P[(k+1) % n], float); c = (a+b)/2; d = b-a; L = np.linalg.norm(d); m.put(wallrun(L, 8.5), T((c[0], 0, c[1]), math.degrees(math.atan2(d[0], d[1]))-90+180)); m.put(tower([2.8, 2.4, 3.2, 2.6, 3, 3.4][k], hs[k], roofh=[6, 0, 7.5, 5.5, 0, 8.5][k], seed=k, lit=lit, cren=k in (1, 4)), T((a[0], -1, a[1])))
    m.put(house(3, 11, 20, 3, 4., 0, 9.5, (1, 1, 1), lit, 'slate', 'stonebig', frames=False, shut=False, flowers_=0), T((5, 1.5, 4), 70)); m.put(tower(4.6, 27, 32, 11, seed=9, lit=lit), T((-9, 1, 2))); m.put(tower(2.1, 33, 20, 8, seed=11, lit=lit), T((-13.2, 1, -1.6))); m.put(house(5, 8, 13, 2, 3.4, 0, 6, (1, 1, 1), lit, 'tile', 'stone', shut=False), T((-16, 1, 9), 20)); m.put(house(6, 7, 9, 2, 3.2, .3, None, (1, .95, .85), lit), T((15, 1, -8), -30))
    for s in (-1, 1): m.put(tower(2.3, 12, 20, 5.5, seed=20+s, lit=lit), T((5+s*4.6, -1, -23.4)))
    m.add('stonebig', archway(7, 12, 2.1, 3).at(5, 0, -23.4)); m.add('stonebig', crenels(7, .5).at(5, 12, -24.6)); return m.done()

@cached
def bridge(n=3, span=9, w=5, h=5, mt='stone', hump=1.2):
    """Stone arch bridge along z, deck at y = h, piers go down to 0."""
    m = Model(); L = n*span; pr = .9; r = span/2-pr; zs = np.linspace(-L/2-6, L/2+6, 61); top = lambda z: h+hump*(1-np.minimum(np.abs(z)/(L/2+6), 1)**2); P = [(z, top(z)) for z in zs]; Q = [(L/2+6, 0)]
    for k in range(n-1, -1, -1): c = -L/2+span*(k+.5); a = np.linspace(0, pi, 15); y0 = h-.75-r*.92+hump*.5; y0 = max(y0, .3); Q += [(c+r, 0)]+[(c+math.cos(x)*r, y0+math.sin(x)*r*.92) for x in a]+[(c-r, 0)]
    Q += [(-L/2-6, 0)]; pl = plate(P+Q, w); v = pl.v[:, [2, 1, 0]]; nn = pl.n[:, [2, 1, 0]]; m.add(mt, Mesh(v, pl.f, nn, pl.uv, pl.c)); m.add('cobble', grid_mesh(np.stack([np.full(61, -w/2+.4), np.full(61, w/2-.4)]), np.stack([top(zs)+.03]*2), np.stack([zs]*2)))
    for s in (-1, 1): v = np.stack([np.stack([np.full(61, s*(w/2-.02-o)), top(zs)+y, zs], 1) for o, y in ((0, -.25), (0, .85), (.36, .85), (.36, -.05))]); m.add(mt, grid_mesh(v[..., 0], v[..., 1], v[..., 2])); m.add('trimstone', join([box(.5, .16, .98, (s*(w/2-.2), top(z)+.85, z), .03) for z in np.linspace(-L/2-5.5, L/2+5.5, int(L+11))]))
    for k in range(1, n): c = -L/2+span*k; [m.add(mt, extrude([(0, -pr), (1.6, 0), (0, pr)], h*.62).at(s*w/2-(0 if s > 0 else 0), 0, c, 0 if s > 0 else 180)) for s in (-1, 1)]
    return m.done()
def wheel(r=2.4, w=.9, n=14): # water wheel, axle along x
    m = Model(); a = np.linspace(0, 2*pi, 33)
    for s in (-w/2, w/2): m.add('plank', tube(np.stack([0*a+s, np.sin(a)*r, np.cos(a)*r], 1), .09, 5)); [m.add('timber', beam((s, 0, 0), (s, math.sin(q)*r, math.cos(q)*r), .11, .09)) for q in np.linspace(0, 2*pi, 8, endpoint=False)]
    for q in np.linspace(0, 2*pi, n*2, endpoint=False): m.add('plank', box(w, .05, .55, (0, 0, 0), base=False), T((0, math.sin(q)*(r+.12), math.cos(q)*(r+.12)), 0, 1, -math.degrees(q)))
    m.add('timber', tube([(-w, 0, 0), (w, 0, 0)], .16, 8)); return m.done()
def watermill(seed=3, lit=.5): return house(seed, 7.5, 9, 2, 2.8, .25, None, (1, .96, .86), lit, 'shingle').put(wheel(), T((4.5, 1.4, .5)))
def windmill(h=9, r=2.7, sails=6.2, mt='plaster', top='shingle', cloth_='cloth', n=4, ang=15, lit=0., tint=(1, 1, 1)):
    m = Model((mt, lathe([(r*1.15, 0), (r, 1), (r*.76, h)], 28).tint(tint)), (top, lathe([(.02, 3.1), (r*.45, 2.2), (r*.82, .7), (r*.95, 0)], 28).at(0, h, 0)), ('timber', tube([(0, h+.7, 0), (0, h+.95, r*1.15)], .16, 8))); m.put(door(), T((0, 0, r*1.08), 0, 1, -3)); [m.put(window(.6, .9, lit > 0, None), T((0, y, 0), a) @ T((0, 0, r*(1-.24*y/h)+.02))) for y, a in ((3.4, 20), (6, -25), (3.4, 150), (5.5, 90))]
    for k in range(n):
        q = math.radians(ang+k*360/n); u = np.array([math.cos(q), math.sin(q), 0]); v = np.array([-math.sin(q), math.cos(q), 0]); c = np.array([0, h+.95, r*1.18]); m.add('timber', beam(c, c+u*sails, .16, .13, .01, (0, 0, 1))); e = lambda a, b, z=0.: c+u*a+v*b+np.array([0, 0, z])
        for a in np.linspace(1.2, sails-.1, 9): m.add('timber', beam(e(a, 0), e(a, 1.25), .05, .04, 0, (0, 0, 1)))
        m.add('timber', beam(e(1.2, 1.25), e(sails-.1, 1.25), .06, .05, 0, (0, 0, 1))); cloth_ and m.add(cloth_, cloth(e(1.3, .05, .06), e(sails-.15, .05, .06), e(sails-.15, 1.22, .1), e(1.3, 1.22, .1), .0, 8, 2, .05, k))
    return m.done()

# ---------------------------------------------------------------- things
def barrel(r=.32, h=.85): y = np.linspace(0, 1, 9); return Model(('plank', Mesh(*(lambda q: (q.v, q.f, q.n, q.uv[:, ::-1]))(lathe(np.stack([r*(.82+.18*np.sin(y*pi)), y*h], 1), 18)))), ('plank', cyl(r*.8, .02, 18, at=(0, h-.05, 0))), *[('iron', lathe([(r*(.835+.18*math.sin(q*pi)), q*h-.02), (r*(.835+.18*math.sin(q*pi)), q*h+.03)], 18)) for q in (.1, .3, .7, .9)]).done()
def crate(s=.6, h=None):
    h = h or s; m = Model(('plank', box(s*.96, h*.96, s*.96, (0, .01, 0))))
    for x in (-1, 1):
        for z in (-1, 1): m.add('plank', box(.07, h, .07, (x*(s/2-.03), 0, z*(s/2-.03)), .006))
    for y in (0, h-.08):
        for a in range(4): m.add('plank', box(s, .08, .035, (0, y, s/2), .005), T(yaw=a*90))
    return m.done()
def sack(seed=0, h=.6): rng = R(seed); a = lathe([(.02, 0), (.2, .02), (.27, .18), (.24, .38), (.12, .5), (.09, .54), (.13, .62)], 18); a.v[:, 0] *= rng.uniform(.9, 1.15); a.v += (np.stack([nfbm(a.v[:, 0]*7+seed, a.v[:, 1]*7, a.v[:, 2]*7, 2, s) for s in (1, 2, 3)], 1)-.5)*.06; return Model(('cloth', a.smooth().tint((.72, .6, .42)).at(scale=h/.6)))
def basket(col=(.8, .2, .1), seed=0, r=.3, k=1): rng = R(seed); p = np.stack([rng.uniform(-1, 1, 70), rng.uniform(0, 1, 70), rng.uniform(-1, 1, 70)], 1); p = p[np.hypot(p[:, 0], p[:, 2]) < .85]; return Model(('hay', lathe([(r*.75, 0), (r, .25), (r*1.04, .27), (r*.95, .25)], 16)), ('fruit', many(ico(2).at(scale=.055*k), [T((x*r*.95, .2+y*.1*(1-math.hypot(x, z)*.8), z*r*.95), 0, rng.uniform(.8, 1.15)) for x, y, z in p], np.clip(np.array(col)*rng.uniform(.75, 1.15, (len(p), 1)), 0, 1)))).done()
@cached
def stall(seed=0, w=2.8, d=1.7, col=(.75, .2, .16), goods=0, lit=False):
    """Market stall with awning and goods."""
    rng = R(seed); m = Model(); h0, h1 = 2.35, 2.75
    for x in (-w/2, w/2): m.add('timber', beam((x, 0, d/2), (x, h0, d/2), .09)); m.add('timber', beam((x, 0, -d/2), (x, h1, -d/2), .09)); m.add('timber', beam((x, h0, d/2), (x, h1, -d/2), .07))
    m.add('timber', beam((-w/2, h0, d/2), (w/2, h0, d/2), .07)); m.add('timber', beam((-w/2, h1, -d/2), (w/2, h1, -d/2), .07)); a = cloth((-w/2-.15, h0+.02, d/2+.45), (w/2+.15, h0+.02, d/2+.45), (w/2+.15, h1+.08, -d/2-.1), (-w/2-.15, h1+.08, -d/2-.1), .14, 14, 0, .04, seed); st = np.where((np.floor(a.uv[:, 0]/.28) % 2)[:, None] > 0, np.array(col)[None], np.array([.93, .88, .78])[None])**2.2; a.c[:, :3] = st; m.add('cloth', a.flat())
    n = 13; xs = np.linspace(-w/2-.15, w/2+.15, n); [m.add('cloth', cloth((p, h0+.02, d/2+.45), (q, h0+.02, d/2+.45), (q, h0-.2-.05*(k % 2), d/2+.47), (p, h0-.2-.05*(k % 2), d/2+.47), 0, 5, 0, .01).tint(col if k % 2 else (.93, .88, .78))) for k, (p, q) in enumerate(zip(xs[:-1], xs[1:]))]
    m.add('plank', box(w, .06, .9, (0, .82, .25), .01)); m.add('cloth', cloth((-w/2, .82, .72), (w/2, .82, .72), (w/2, .18, .74), (-w/2, .18, .74), 0, 10, 7, .035, seed).tint(np.array(col)*.55+.3)); [m.add('timber', beam((x, 0, z), (x, .82, z), .07)) for x in (-w/2+.1, w/2-.1) for z in (-.15, .6)]
    pal = [[(.78, .12, .08), (.86, .5, .1), (.45, .6, .15), (.85, .72, .2), (.5, .12, .3)], [(.72, .5, .25)]*5, [(.8, .4, .08), (.75, .6, .1), (.5, .1, .06), (.35, .45, .12), (.85, .8, .7)]][goods % 3]; k = int(w/.62)
    for i in range(k):
        x = -w/2+.34+i*(w-.68)/max(k-1, 1)
        if goods % 3 == 1: m.add('bread', many(ico(2).at(M=T(s=(.16, .07, .09))), [T((x+rng.normal(0, .06), .92+.07*(j//4), .25+rng.normal(0, .13)), rng.random()*360) for j in range(9)]))
        elif goods % 3 == 2: m.add('fruit', lathe([(.001, .24), (.05, .2), (.2, .02), (.21, 0)], 16).at(x, .92, .25).tint(pal[i % 5])); m.add('hay', lathe([(.2, .88), (.25, .96), (.24, .98), (.22, .95)], 16).at(x, 0, .25))
        else: m.put(basket(pal[(i+seed) % 5], seed*7+i, .26), T((x, .88, .25)))
    m.put(crate(.5), T((-w/2-.45, 0, .5), 12)); m.put(basket(pal[seed % 5], seed, .3), T((-w/2-.45, .5, .5))); m.put(barrel(), T((w/2+.45, 0, .1))); m.put(sack(seed), T((w/2+.5, 0, .75), 40))
    if lit: m.put(lantern(1., True, .1), T((0, h0+.18, d/4)))
    return m.done()
def cart(load=True, seed=0):
    m = Model(('plank', box(1.5, .07, 2.6, (0, .85, 0), .01))); [m.add('plank', box(.05, .45, 2.6, (s*.74, .9, 0), .01)) for s in (-1, 1)]; [m.add('timber', beam((s*.5, .85, 1.2), (s*.42, .75, 3.), .08)) for s in (-1, 1)]; a = np.linspace(0, 2*pi, 25); m.add('timber', tube([(-.95, .62, -.2), (.95, .62, -.2)], .05, 6))
    for s in (-1, 1):
        x = s*.92; m.add('timber', tube(np.stack([0*a+x, .62+np.sin(a)*.58, -.2+np.cos(a)*.58], 1), .045, 6)); m.add('timber', join([beam((x, .62, -.2), (x, .62+math.sin(q)*.56, -.2+math.cos(q)*.56), .045) for q in np.linspace(0, 2*pi, 10, endpoint=False)])); m.add('iron', tube(np.stack([0*a+x, .62+np.sin(a)*.635, -.2+np.cos(a)*.635], 1), .02, 4))
    if load: rng = R(seed); m.add('hay', rock(3, seed, (.72, .5, 1.15), .3).at(0, 1.15, 0)); m.add('straw', blades(rng, np.stack([rng.uniform(-.6, .6, 260), rng.uniform(1.3, 1.55, 260), rng.uniform(-1, 1, 260)], 1), np.full(260, .3), np.full(260, .006), 1.5))
    return m.done()
def fence(L=2.4, h=1., seed=0): rng = R(seed); return Model(*[('plankgrey', box(.1, h*rng.uniform(1.05, 1.25), .1, (x, 0, 0), .015).at(M=T(roll=rng.normal(0, 2)))) for x in (-L/2, L/2)], *[('plankgrey', beam((-L/2-.1, h*y+rng.normal(0, .03), .06), (L/2+.1, h*y+rng.normal(0, .03), .06), .09, .04)) for y in (.4, .85)]).done()
def well(): m = Model(('stone', lathe([(.95, 0), (.95, .85), (.7, .85), (.7, -.4)], 22)), ('trimstone', lathe([(.68, .85), (.68, .97), (1.03, .97), (1.03, .85)], 22)), ('timber', tube([(-1, 1.75, 0), (1, 1.75, 0)], .06, 8)), ('rope', tube([(0, 1.75, 0), (0, .9, 0)], .015, 5))); [m.add('timber', box(.13, 2.3, .13, (s*.95, 0, 0), .01)) for s in (-1, 1)]; m.put(gable(2.3, 1.5, .75, .25, .1, .06, 'shingle', sag=0, ridge=False), T((0, 2.2, 0))); m.add('plank', lathe([(.13, 0), (.16, .28), (.14, .28)], 12).at(.3, .97, .3)); return m.done()
def banner(w=.8, h=2.2, col=(.6, .1, .1), emblem=True, seed=0): m = Model(('cloth', cloth((-w/2, 0, 0), (w/2, 0, 0), (w/2, -h, .05), (-w/2, -h, .05), 0, 16, 1.5, .06, seed).tint(col))); m.add('timber', tube([(-w/2-.1, .02, 0), (w/2+.1, .02, 0)], .025, 6)); emblem and m.add('brass', lathe([(.17*w/.8, 0), (.2*w/.8, .012), (.17*w/.8, .024)], 24).at(M=T((0, -h*.35, .1), 0, 1, 90))); return m
def bench(L=1.6): return Model(('plank', box(L, .06, .34, (0, .42, 0), .01)), *[('timber', box(.08, .42, .28, (s*(L/2-.2), 0, 0), .01)) for s in (-1, 1)]).done()
def table(L=1.8, w=.8): return Model(('plank', box(L, .06, w, (0, .74, 0), .012)), *[('timber', box(.09, .74, .09, (s*(L/2-.15), 0, q*(w/2-.12)), .01)) for s in (-1, 1) for q in (-1, 1)]).done()
def signpost(h=2.6, arms=((40, .9), (200, .8), (300, .7)), seed=0): m = Model(('timber', box(.14, h, .14, bev=.02)), ('timber', lathe([(.001, .16), (.12, 0)], 4, smooth=False).at(0, h, 0))); [m.add('plank', plate([(0, -.11), (L*.85, -.11), (L, 0), (L*.85, .11), (0, .11)], .04), T((0, h-.35-.3*k, 0), a)) for k, (a, L) in enumerate(arms)]; return m.done()
def rowboat(L=4., col=(1, 1, 1), oars=True):
    t = np.linspace(-1, 1, 25); a = np.linspace(0, pi, 11); w = .72*(1-np.abs(t)**2.6)*L/4+.02; k = .62+.35*np.abs(t)**2.5; X = -np.cos(a)[None]*w[:, None]; Y = k[:, None]-np.sin(a)[None]**.7*(k[:, None]-.06-.25*np.abs(t[:, None])**4); Z = np.repeat(t[:, None]*L/2, 11, 1); h = grid_mesh(X, Y, Z, np.stack([Z, np.cumsum(np.ones_like(X), 1)*.16], 2)); m = Model(('plank', h.tint(col)), ('plank', grid_mesh(X*.94, Y+.03, Z*.97, np.stack([Z, np.cumsum(np.ones_like(X), 1)*.16], 2)).tint((.8, .75, .7)))); [m.add('timber', tube(np.stack([s*w, k+.01, t*L/2], 1), .035, 6)) for s in (-1, 1)]; [m.add('plank', box(1.25*L/4, .04, .25, (0, .4, z*L/4))) for z in (-.9, 0, .9)]
    if oars: [m.add('timber', tube([(s*.3, .5, -.2), (s*1.7, .35, -.9)], .025, 6)) for s in (-1, 1)]
    return m.done()
def ship(L=16., col=(1, 1, 1), sail=(.95, .9, .78), masts=2, furled=False, emblem=None):
    """Two-masted trader."""
    t = np.linspace(-1, 1, 41); a = np.linspace(0, pi, 15); B = L*.14; w = B*(1-np.abs(t)**3.2*np.where(t > 0, 1, .55)); k = L*(.13+.075*np.abs(t)**2.2+.02*(t < -.55)); keel = np.where(t > .5, (t-.5)**2*L*.4, 0); X = -np.cos(a)[None]*w[:, None]*(1-.12*np.sin(a)[None]); Y = k[:, None]-np.sin(a)[None]**.62*(k[:, None]-keel[:, None]+L*.02); Z = np.repeat(t[:, None]*L/2, 15, 1); uv = np.stack([Z, np.cumsum(np.ones_like(X), 1)*.3], 2); m = Model(('plank', grid_mesh(X, Y, Z, uv).tint(col)), ('plank', grid_mesh(X*.96, Y+.05, Z*.985, uv))); [m.add('timber', tube(np.stack([s*w, k+.03, t*L/2], 1), .1, 6)) for s in (-1, 1)]
    m.add('plank', grid_mesh(np.stack([-w*.95, w*.95], 1), np.repeat((k-.75)[:, None], 2, 1), np.stack([t*L/2]*2, 1), np.stack([np.stack([t*L/2]*2, 1), np.stack([-w, w], 1)], 2))); m.add('timber', tube([(0, L*.2, L*.45), (0, L*.3, L*.68)], .12, 6)); m.add('plank', box(B*1.5, L*.1, L*.2, (0, L*.13, -L*.37), .05).tint(col))
    for q in range(masts):
        z = L*(.16-.33*q); H = L*(.95-.13*q); m.add('timber', tube([(0, .5, z), (0, H, z)], [.2, .1], 8)); W = L*.27*(1-.12*q)
        for y0, y1, ww in ((.24, .56, 1.), (.6, .84, .74)):
            m.add('timber', tube([(-W*ww, H*y1, z+.18), (W*ww, H*y1, z+.18)], .08, 6))
            if furled: m.add('cloth', tube(np.stack([np.linspace(-W*ww, W*ww, 20), H*y1-.12+.05*np.sin(np.arange(20)*1.3), np.full(20, z+.25)], 1), .2, 8).tint(sail)); continue
            u, v = np.meshgrid(np.linspace(-1, 1, 24), np.linspace(0, 1, 14)); m.add('cloth', grid_mesh(u*W*ww*(1+.06*v), H*(y1+(y0-y1)*v)+.25*v*(1-u*u), z+.25+L*.075*np.sin(np.clip(v*1.05, 0, 1)*pi*.85)*(1-.55*u*u)).tint(sail))
        [m.add('rope', tube([(s*B*.95, L*.15, z+o), (0, H*.86, z)], .02, 4)) for s in (-1, 1) for o in (-1, 0, 1)]
    m.add('cloth', cloth((0, L*.28, L*.62), (0, L*.8, L*.17), (0, L*.3, L*.22), (0, L*.3, L*.22), 0, 14, 1, .1).tint(sail)); return m.done()
def jetty(L=12, w=2.2, h=1., deep=3.): rng = R(5); m = Model(); n = int(L/.24); m.add('plankgrey', join([box(w+rng.uniform(-.08, .1), .06, .21, (0, h, -L/2+(k+.5)*L/n), .008, seedoff=k*3) for k in range(n)])); [m.add('timber', tube([(s*(w/2-.1), -deep, z), (s*(w/2-.1)+.02, h+(.8 if i % 2 else .1), z)], .13, 8)) for i, z in enumerate(np.linspace(-L/2+.3, L/2-.3, int(L/2.4)+1)) for s in (-1, 1)]; [m.add('timber', box(.14, .16, L, (s*(w/2-.25), h-.16, 0))) for s in (-1, 1)]; return m.done()
def stairs(w=2., n=10, rise=.17, run=.32, mt='trimstone', solid=True): return join([box(w, rise*(k+1) if solid else rise, run*1.02, (0, 0 if solid else rise*k, run*(k+.5)), .015) for k in range(n)])
def column(h=6, r=.45, mt='trimstone', flutes=True, seg=40):
    p = lathe([(r*1.02, .5), (r, 1), (r*.86, h-.6)], seg); a = np.arctan2(p.v[:, 2], p.v[:, 0]); q = 1-(.045*(.5+.5*np.cos(a*16)) if flutes else 0); p.v[:, 0] *= q; p.v[:, 2] *= q; p.smooth(); return Model((mt, p), (mt, box(r*2.8, .25, r*2.8, bev=.03)), (mt, lathe([(r*1.3, .25), (r*1.36, .35), (r*1.05, .5)], 24)), (mt, lathe([(r*.86, h-.6), (r*1.0, h-.5), (r*1.25, h-.22)], 24)), (mt, box(r*2.7, .22, r*2.7, (0, h-.22, 0), .03))).done()
def dome(r=3, pointed=1., mt='mosaic', drum=0, seg=48, ribs=0, finial='brass'):
    t = np.linspace(0, 1, 18); m = Model((mt, lathe([(r*math.cos(x*pi/2)**(.85)+.001, drum+r*pointed*math.sin(x*pi/2)**1.05) for x in t][::-1], seg))); drum and m.add('trimstone', lathe([(r*1.02, 0), (r*1.02, drum), (r*1.08, drum+.1), (r, drum+.2)], seg)); ribs and [m.add('trimstone', tube([(r*1.01*math.cos(x*pi/2)**.85, drum+r*pointed*math.sin(x*pi/2)**1.05, 0) for x in t], .06*r/3, 5), T(yaw=k*360/ribs)) for k in range(ribs)]
    finial and m.add(finial, lathe([(.001, 1.5), (.03, 1.1), (.12, .95), (.03, .8), (.16, .55), (.05, .3), (.1, 0)], 12).at(0, drum+r*pointed, 0, 0, max(.6, r/4))); return m
def ropebridge(a, b, w=1.4, sag=2.5, rail=1.05, step=.26, seed=0, mt='plankgrey'):
    """Hanging bridge between two points."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.linalg.norm(d); f = d/L; f0 = f*[1, 0, 1]; f0 /= np.linalg.norm(f0); s = np.array([f0[2], 0, -f0[0]]); n = int(L/step); t = (np.arange(n)+.5)/n; P = a+d*t[:, None]; P[:, 1] -= 4*t*(1-t)*sag; rng = R(seed); yaw = math.degrees(math.atan2(f0[0], f0[2])); sl = np.degrees(np.arctan2(np.gradient(P[:, 1]), np.hypot(np.gradient(P[:, 0]), np.gradient(P[:, 2])))); m = Model((mt, many(box(w, .05, step*.82, bev=.008), [T(P[k], yaw+rng.normal(0, 1.5), 1, -sl[k], rng.normal(0, 1.2)) for k in range(n)], rng.uniform(.75, 1.15, (n, 3)).mean(1, keepdims=True)*np.ones((1, 3)))))
    for q in (-1, 1):
        o = s*q*w*.5; m.add('rope', tube(P+o, .03, 5)); m.add('rope', tube(P+o+[0, rail, 0]+s*q*.06, .028, 5)); m.add('rope', tube(P+o+[0, rail*.5, 0]+s*q*.03, .015, 4)); m.add('rope', join([tube([P[k]+o, P[k]+o+[0, rail, 0]+s*q*.06], .012, 4) for k in range(0, n, 5)]))
    return m.done()
