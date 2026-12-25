"""Small things: market, streets, farms, forest, moor, camps, post station, ferry, ruin."""
from walls import *
from places import hearth, candle, mug, table, bench, chandelier, spire
from castle import hanging, pennant, round_tower, lump
DK = 'harren_timber_dark'; GLOW = 'harren_lamp'; FAIRY = 'harren_fairy'
def pole(m, a, b, r=.05, mat=DK, M=None, n=6): m.add(mat, tube([a, b], r, (n, 5, 4)[m.lv]), M)
def awning(m, M, w, d, y0, y1, c1, c2, n=9):
    """Striped cloth roof with a scalloped front edge."""
    n = n if m.lv < 2 else 1; xs = np.linspace(-w/2, w/2, n+1)
    for k in range(n):
        c = c1 if k % 2 == 0 else c2; r = 5 if m.lv == 0 else 2; t = np.linspace(0, 1, r); X = np.array([[xs[k]]*r, [xs[k+1]]*r]); Z = np.stack([t*d]*2); Y = y1+(y0-y1)*Z/d-.10*np.sin(Z/d*pi)
        m.add(c, up_grid(X, Y, Z, np.stack([X, Z], 2)), M); m.lv < 2 and m.add(c, up_grid(X, Y-.012, Z, np.stack([X, Z], 2), -1), M)
        a = np.linspace(0, pi, 6 if m.lv == 0 else 3); cx = (xs[k]+xs[k+1])/2; hw = (xs[k+1]-xs[k])/2; P = [(cx-hw, y0, d), (cx+hw, y0, d)]+[(cx+math.cos(q)*hw, y0-.20-math.sin(q)*.11, d+.02) for q in a]
        for nz in (1, -1): m.add(c, Mesh([(p[0], p[1], p[2]+nz*.004) for p in P], [[0, i, i+1] for i in range(1, len(P)-1)], [(0, 0, nz)]*len(P), [(p[0], p[1]) for p in P]), M)
def stall(m, cols, kind=0):
    """Market stall 2.9 x 1.8 m, open to +z."""
    w, d = 2.9, 1.7; [pole(m, (s*w/2, 0, z), (s*w/2, h, z), .05) for s in (-1, 1) for z, h in ((-d/2, 2.75), (d/2+.1, 2.3))]; awning(m, T((0, 0, -d/2-.15)), w+.4, d+.75, 2.2, 2.8, 'harren_cloth_red', 'harren_cloth'); bx(m, PK, w-.1, .07, 1.05, (0, .86, .28)); bx(m, 'harren_cloth', w-.05, .46, .03, (0, .42, .82)); m.lv < 2 and [bx(m, PK, w-.1, .12, .05, (0, .93, z)) for z in (.80, -.24)]; bcol(cols, 'stall', (w, 1.05, 1.1), (0, .52, .28)); [bcol(cols, 'post', (.12, 2.4, .12), (s*w/2, 1.2, -d/2)) for s in (-1, 1)]
    if m.lv == 2: bx(m, ('harren_apple', 'harren_bread', 'harren_cloth_blue', 'harren_cloth_gold')[kind], w-.4, .2, .8, (0, .93, .28)); return
    xs = (-1.0, -.34, .33, 1.0)
    if kind == 0:
        for x, f in zip(xs, ('harren_apple', 'harren_green', 'harren_petal_gold', 'harren_apple')): crate(m, T((x, .93, .28), 0, 1.0), .60, f)
        [crate(m, T((x, 0, 1.15), a), .55, f) for x, a, f in ((-1.0, 8, 'harren_green'), (.9, -10, 'harren_apple'))]
    elif kind == 1:
        rng = m.rng
        for x in xs: bx(m, 'harren_cloth', .56, .02, .8, (x, .93, .28)); heap(m, 'harren_bread', T((x, 1.0, .28)), .25, .36, .16, .10)
        [barrel(m, T((x, 0, 1.2)), .30, .75) for x in (1.1,)]
    elif kind == 2:
        for k, c in enumerate(('harren_cloth_blue', 'harren_cloth_red', 'harren_cloth_gold', 'harren_cloth_green', 'harren_cloth_blue', 'harren_cloth')): m.add(c, cyl(.10, .85, 10).at(M=T((-1.1+.42*k, 1.04, .72), 0, 1, -90))) if False else m.add(c, cyl(.10, .85, 10 if m.lv == 0 else 6).at(M=T((-1.1+.42*k, 1.03, -.15), 0, 1, 90)))
        pole(m, (-w/2, 2.25, -.4), (w/2, 2.25, -.4), .025); [m.add(c, cloth((x-.28, 2.22, -.4), (x+.28, 2.22, -.4), (x+.26, 1.25, -.38), (x-.26, 1.25, -.38), .03, 6, 2, .05)) for x, c in ((-.9, 'harren_cloth_gold'), (0, 'harren_cloth_green'), (.9, 'harren_cloth_red'))]
    else:
        rng = m.rng
        for k in range(16): x, z = -1.2+.32*(k % 8)+rng.normal(0, .02), .05+.42*(k//8); h = rng.uniform(.16, .32); m.add(('harren_brass', 'harren_tile', 'harren_plank', 'harren_iron')[k % 4], lathe([(.05, 0), (.095, h*.35), (.085, h*.7), (.04, h*.86), (.055, h)], 9 if m.lv == 0 else 6).at(x, .93, z))
        [m.add('harren_tile', lathe([(.13, 0), (.24, .22), (.20, .46), (.12, .55), (.15, .60)], 10).at(x, 0, z)) for x, z in ((-1.1, 1.2), (-.65, 1.32))]
    lampion(m, T((0, 2.35, .3)), .9)
def well(m, cols):
    n = (20, 12, 8)[m.lv]; m.add(ST, lathe([(1.05, -.6), (1.05, .8)], n)); m.add(ST, lathe([(.74, .8), (.74, -.6)], n)); m.add(TR, lathe([(1.12, .78), (1.12, .92), (.68, .92), (.68, .78)], n)); m.add('harren_iron', lathe([(.74, -.1), (.01, -.1)], n)); [bx(m, DK, .16, 2.5, .16, (s*.92, .6, 0)) for s in (-1, 1)]; m.add(DK, cyl(.09, 1.8, 8).at(M=T((-.9, 2.05, 0), 90, 1, 90)))
    x = np.array([[-1.35, 1.35], [-1.35, 1.35]]); [m.add('harren_shingle', up_grid(x, np.array([[3.75]*2, [2.9]*2]), s*np.array([[0, 0], [1.0, 1.0]]), np.stack([x, -np.array([[0, 0], [1.3, 1.3]])], 2))) for s in (-1, 1)]; [m.add(PK, up_grid(x, np.array([[3.72]*2, [2.86]*2]), s*np.array([[0, 0], [1.0, 1.0]]), np.stack([x, np.array([[0, 0], [1.3, 1.3]])], 2), -1)) for s in (-1, 1)]; [tri(m, PK, T((s*.98, 2.95, 0), 90*s), 1.5, .72) for s in (-1, 1)]
    if m.lv < 2: m.add('harren_rope', tube([(.1, 2.0, .08), (.1, 1.3, .08)], .018, 4)); m.add(PK, lathe([(.12, 0), (.16, .28)], 10).at(.1, 1.02, .08)); [m.add('harren_rope', lathe([(.105, x), (.105, x+.12)], 8).at(M=T((-.2, 2.05, 0), 90, 1, 90))) for x in (0, .13, .26)]; m.add(TR, lathe([(1.7, -.3), (1.7, .16), (1.05, .16)], n))
    bcol(cols, 'well', (2.0, 1.6, 2.0), (0, .3, 0)); bcol(cols, 'well', (2.0, 1.6, 2.0), (0, .3, 0), yaw=45); [bcol(cols, 'post', (.2, 2.4, .2), (s*.92, 1.9, 0)) for s in (-1, 1)]
def planter(m, cols):
    """Round bench of stone for the linden tree on the square."""
    n = (28, 16, 10)[m.lv]; m.add(ST, lathe([(1.75, -.4), (1.75, .42)], n)); m.add(TR, lathe([(1.88, .42), (1.88, .54), (1.35, .54), (1.35, .30)], n)); m.add('harren_hay' if False else 'dirt' if False else 'harren_bark_floor' if False else 'harren_green', lathe([(1.35, .36), (.01, .46)], n)); a = np.linspace(0, 2*pi, 8, endpoint=False); cols is not None and cols.append(mesh_col('planter', lathe([(.01, -.3), (1.85, -.3), (1.85, .5), (.01, .5)], 12), True)); m.lv < 2 and m.add('harren_oak', tuft(m, 'l', np.stack([np.cos(np.linspace(0, 6.28, 60))*1.05, np.full(60, .4), np.sin(np.linspace(0, 6.28, 60))*1.05], 1), .22)); m.lv < 2 and m.add('harren_petal_rose', many(ico(0), [T((math.cos(q)*rr, .62, math.sin(q)*rr), 0, .045) for q, rr in zip(m.rng.random(60)*6.28, m.rng.uniform(.75, 1.25, 60))]))
def lamppost(m, cols):
    bx(m, TR, .42, .35, .42, (0, -.1, 0)); pole(m, (0, .2, 0), (0, 3.15, 0), .055, IR); pole(m, (0, 3.0, 0), (.55, 3.12, 0), .03, IR); m.lv < 2 and m.add(IR, tube([(0, 2.5, 0), (.2, 2.62, 0), (.36, 3.02, 0)], .018, 4)); lampion(m, T((.52, 3.12, 0)), 1.35); bcol(cols, 'post', (.3, 3.2, .3), (0, 1.6, 0))
def bracket(m, cols): pole(m, (0, 0, 0), (0, .1, .62), .025, IR); pole(m, (0, -.4, 0), (0, .04, .5), .016, IR); lampion(m, T((0, .1, .6)), 1.15)
def banner_wall(m, cols): pole(m, (0, 0, 0), (0, .05, .55), .03, IR); hanging(m, T((0, 0, .32)), .85, 2.5, 'harren_cloth_red')
def cart(m, cols, load=0):
    """Two wheels, shafts towards +z."""
    bx(m, PK, 1.25, .08, 2.1, (0, .72, 0)); [bx(m, PK, .05, .42, 2.1, (s*.62, .8, 0)) for s in (-1, 1)]; bx(m, PK, 1.2, .42, .05, (0, .8, -1.03)); [bx(m, DK, .08, .08, 3.4, (s*.5, .66, .65)) for s in (-1, 1)]; n = (18, 12, 8)[m.lv]
    for s in (-1, 1):
        W_ = T((s*.76, .56, -.1), 90); a = np.linspace(0, 2*pi, n+1); [m.add(DK, strip(np.stack([np.cos(a)*r0, np.sin(a)*r0, 0*a+z], 1), np.stack([np.cos(a)*r1, np.sin(a)*r1, 0*a+z], 1), (0, 0, q)), W_) for z, q, r0, r1 in ((.04, 1, .46, .56), (-.04, -1, .46, .56))]; w = lathe([(.56, -.04), (.56, .04)], n); m.add(IR, Mesh(w.v[:, [0, 2, 1]], w.f, w.n[:, [0, 2, 1]], w.uv), W_); m.add(DK, ball(.1, 1, (0, 0, 0)), W_); m.lv < 2 and [bx(m, DK, .05, 1.0, .05, (0, -.5, 0), M=W_ @ T(roll=k*30)) if False else bx(m, DK, .05, .98, .05, M=W_ @ T(roll=k*30) @ T((0, -.49, 0))) for k in range(6)]
    pole(m, (0, 0, 1.9), (0, .7, 1.9), .05); bcol(cols, 'cart', (1.6, 1.3, 2.2), (0, .65, 0))
    if load == 0: m.add('harren_hay', lump(m, 3), T((0, .8, 0), 0, (.72, 1.0, 1.05)))
    else: [barrel(m, T((x, .8, z)), .29, .8) for x, z in ((-.28, -.6), (.3, -.5), (-.05, .1))]; crate(m, T((.05, .8, .7), 9), .6)
def goods(m, cols): barrel(m, T((-.5, 0, 0)), .36, .95); barrel(m, T((.25, 0, -.25)), .33, .88); crate(m, T((.95, 0, .1), 14), .62); crate(m, T((.95, .44, .05), 40), .5); m.add('harren_sack', sack(m), T((-.1, 0, .55), 20)); m.add('harren_sack', sack(m), T((.45, 0, .6), 110, .9)); bcol(cols, 'goods', (2.1, 1., .95), (.2, .5, .05))
def sack(m): q = lathe([(.03, 0), (.27, .03), (.31, .32), (.24, .60), (.08, .70), (.11, .78), (.02, .78)], (12, 8, 5)[m.lv]); f = 1+.16*(nfbm(q.v[:, 0]*5+3, q.v[:, 1]*5, q.v[:, 2]*5, 2, 2)-.5); return Mesh(q.v*f[:, None], q.f, q.n, q.uv)
def sacks(m, cols): [m.add('harren_sack', sack(m), T(p, a, 1, 0, r)) for p, a, r in (((0, 0, 0), 0, 0), ((.55, 0, .1), 50, 4), ((.25, 0, .55), 120, -5), ((.3, .52, .2), 200, 12))]; bcol(cols, 'goods', (1.2, .9, 1.1), (.28, .45, .25))
def bench_p(m, cols): bench(m, np.eye(4), 1.8, .46, True, cols)
def tables(m, cols):
    """Table of the tavern outside."""
    table(m, np.eye(4), 1.9, .8, cols=cols); [bench(m, T((0, 0, s*.75)), 1.8, cols=cols) for s in (-1, 1)]; m.lv < 2 and ([mug(m, T((x, .76, z))) for x, z in ((-.6, .2), (.4, -.2), (.1, .25))], candle(m, T((-.1, .76, 0)), .12), m.add('harren_bread', ball(.11, 1, (0, 0, 0), (1.5, .7, 1)), T((-.4, .83, -.1), 30)))
def woodpile(m, cols):
    n = 0; rng = m.rng
    for r_ in range(5):
        for k in range(9-r_ % 2): m.add('harren_bark_white' if rng.random() < .15 else 'harren_timber', cyl(.13*rng.uniform(.85, 1.1), 1.0, (8, 6, 4)[m.lv]).at(M=T((-1.15+.28*k+.14*(r_ % 2), .13+.235*r_, -.5), 0, 1, 90)))
    [bx(m, DK, .1, 1.35, .1, (s*1.38, 0, 0)) for s in (-1, 1)]; bcol(cols, 'wood', (2.8, 1.25, 1.), (0, .62, 0))
def fence(m, cols):
    """2.4 m of post and rail along x."""
    rng = m.rng; [bx(m, 'harren_timber_grey', .13, 1.45, .13, (s*1.2, -.35, 0), 7*s) for s in ((-1,) if True else (-1, 1))]; [pole(m, (-1.25, y+rng.normal(0, .02), .07), (1.25, y+rng.normal(0, .03), .07), .05, 'harren_timber_grey') for y in (.42, .85)]; bcol(cols, 'fence', (2.4, 1.05, .14), (0, .5, .05))
def wattle(m, cols):
    """Woven fence of the gardens, 2 m."""
    n = 7 if m.lv < 2 else 2; [pole(m, (-1+2*k/(n-1), -.3, 0), (-1+2*k/(n-1), 1.0, 0), .03) for k in range(n)]
    if m.lv == 2: bx(m, 'harren_timber_grey', 2, .85, .06); return
    for r_ in range(9 if m.lv == 0 else 4): x = np.linspace(-1.05, 1.05, 13 if m.lv == 0 else 7); y = .10+(.095 if m.lv == 0 else .22)*r_; m.add('harren_timber_grey', tube(np.stack([x, y+0*x, np.cos((x+1)*3*pi+pi*(r_ % 2))*.04], 1), .028 if m.lv == 0 else .07, 4))
    bcol(cols, 'fence', (2, 1., .12), (0, .5, 0))
def drystone(m, cols):
    """2.5 m of dry stone wall."""
    rng = m.rng; n = (0, 0, 0)[m.lv]; bx(m, ST, 2.5, 1.15, .46, (0, -.35, 0)); k = 11 if m.lv == 0 else 5 if m.lv == 1 else 0; [m.add('harren_stone_dark', rockm(s, .5), T((-1.2+2.4*(s+.5)/k, .84, 0), s*50, (.21 if k > 6 else .4, .14, .27))) for s in range(k)]; bcol(cols, 'wall', (2.5, 1.0, .5), (0, .45, 0))
def rockm(seed, rough=.6, k=1):
    m = ico(k); v = m.v.astype(float); rng = R(seed)
    for _ in range(7): d = rng.normal(size=3); d /= np.linalg.norm(d); h = rng.uniform(.55, .85); e = np.maximum(v @ d-h, 0); v = v-e[:, None]*d
    v *= (1+rough*.35*(nfbm(v[:, 0]*2+seed, v[:, 1]*2, v[:, 2]*2, 3, seed)-.5))[:, None]; q = Mesh(v, m.f); q = q.flat() if k < 3 else q; a = np.abs(q.n); u = np.where((a[:, 0] > a[:, 1])[:, None], q.v[:, [2, 1]], q.v[:, [0, 2]]); q.uv = (u*1.2).astype(np.float32); return q
def rock(m, cols, seed=0, s=(1.6, 1.1, 1.3)): q = rockm(seed, .8, (3, 2, 1)[m.lv]).at(M=T((0, s[1]*.25, 0), 0, np.array(s))); m.add('harren_rock', q); cols is not None and cols.append(mesh_col('rock', rockm(seed, .8, 1).at(M=T((0, s[1]*.25, 0), 0, np.array(s)*.96)), True))
def rocks(m, cols): [m.add('harren_rock', rockm(k+20, .8, (2, 1, 0)[m.lv]), T((x, .05, z), 60*k, (a, a*.7, a*.85))) for k, (x, z, a) in enumerate(((0, 0, .55), (.8, .3, .32), (-.6, .6, .26), (.3, -.7, .2), (1.2, -.3, .16)))]
def haystack(m, cols): n = (16, 10, 7)[m.lv]; q = lathe([(1.25, -.1), (1.42, .5), (1.25, 1.3), (.75, 2.1), (.12, 2.6), (.01, 2.62)], n); f = 1+.10*(nfbm(q.v[:, 0]*3, q.v[:, 1]*3, q.v[:, 2]*3, 2, 1)-.5); m.add('harren_hay', Mesh(q.v*f[:, None], q.f, q.n, q.uv)); pole(m, (0, 2.3, 0), (0, 3.1, 0), .04); bcol(cols, 'hay', (2.2, 2.2, 2.2), (0, 1.1, 0))
def sheaves(m, cols):
    for k in range(4): a = k*pi/2; m.add('harren_hay', lathe([(.30, 0), (.12, .62), (.27, 1.15), (.02, 1.2)], (10, 7, 4)[m.lv]).at(M=T((math.cos(a)*.28, 0, math.sin(a)*.28), 0, 1, -14*math.sin(a), 14*math.cos(a))))
def signpost(m, cols):
    pole(m, (0, -.4, 0), (0, 2.6, 0), .075); m.lv < 2 and [m.add(ST, rockm(k, .5, 0), T((math.cos(k*1.3)*.25, 0, math.sin(k*1.3)*.25), k*40, .16)) for k in range(5)]
    for y, a, l in ((2.25, 12, 1.05), (1.95, 100, .85), (1.66, 205, .95)): F = T((0, y, 0), a); m.add(PK, plate([(.05, -.12), (l-.16, -.12), (l, 0), (l-.16, .12), (.05, .12)], .045), F @ T((0, 0, .08))); m.lv == 0 and bx(m, DK, l*.55, .03, .012, (l*.45, -.015, .108), M=F)
    bcol(cols, 'post', (.2, 2.5, .2), (0, 1.2, 0))
def shrine(m, cols):
    """Wayside shrine with a candle."""
    bx(m, ST, .7, 1.2, .6, (0, -.2, 0)); bx(m, TR, .85, .12, .75, (0, 1., 0)); bx(m, ST, .12, .8, .5, (-.27, 1.12, 0)); bx(m, ST, .12, .8, .5, (.27, 1.12, 0)); bx(m, ST, .5, .8, .08, (0, 1.12, -.21)); G = T((0, 1.92, 0), 90); X = np.array([[-.4, .4]]*2); [m.add('harren_shingle', up_grid(X, np.array([[.5]*2, [-.05]*2]), s*np.array([[0, 0], [.5, .5]]), np.stack([X, X*0], 2)), G) for s in (-1, 1)]; [tri(m, PK, T((0, 1.9, s*.26), 0 if s > 0 else 180), .8, .48) for s in (-1, 1)]; candle(m, T((.05, 1.12, .02)), .16) if m.lv < 2 else None; m.lv < 2 and m.add('harren_petal_red', many(ico(0), [T((x, 1.16, .2), 0, .035) for x in (-.16, -.1, -.13, .17)])); bcol(cols, 'shrine', (.8, 2.3, .7), (0, 1.1, 0))
def laundry(m, cols):
    """Rope with washing between two houses, 6 m."""
    m.add('harren_rope', rope((-3, 0, 0), (3, .1, 0), .35, .012, 12)); m.lv < 2 and [m.add(c, both(cloth((x-w/2, -.27, 0), (x+w/2, -.27, 0), (x+w/2, -.27-h, .02), (x-w/2, -.27-h, .02), .02, 6, 2, .05))) for x, w, h, c in ((-1.9, .8, .9, 'harren_cloth'), (-.9, .6, .7, 'harren_cloth_blue'), (0, .9, 1.05, 'harren_cloth'), (1.0, .55, .8, 'harren_cloth_red'), (1.8, .7, .75, 'harren_cloth'))]
def both(q): return join([q, Mesh(q.v, q.f[:, ::-1], -q.n, q.uv)])
def string_lights(m, cols, L=17., sag=1.5, flags=True):
    """Lights and pennants on a cord along x, from 0 to L."""
    t = np.linspace(0, 1, 40); y = -4*t*(1-t)*sag; m.add('harren_rope', tube(np.stack([t*L, y, 0*t], 1)[::1 if m.lv == 0 else 3], .012 if m.lv < 2 else .02, 4)); n = int(L/.62)
    for k in range(n):
        q = (k+.5)/n; p = (q*L, -4*q*(1-q)*sag, 0)
        if k % 2 == 0: m.add(FAIRY, ico(1 if m.lv == 0 else 0).at(M=T((p[0], p[1]-.09, 0), 0, .055 if m.lv == 0 else .07)))
        elif flags and m.lv < 2: c = ('harren_cloth_red', 'harren_cloth_gold', 'harren_cloth_blue', 'harren_cloth')[(k//2) % 4]; m.add(c, both(Mesh([(p[0]-.15, p[1], 0), (p[0]+.15, p[1], 0), (p[0], p[1]-.36, .03)], [[0, 1, 2]], [(0, 0, 1)]*3, [(0, 0), (.3, 0), (.15, .36)])))
def windmill(m, cols):
    """Post mill of the fields with four sails."""
    n = (16, 12, 8)[m.lv]; m.add('harren_stone_big', lathe([(3.1, -1.5), (2.6, 3.4)], n)); m.add(PL, lathe([(2.55, 3.4), (2.0, 9.4)], n)); m.add(TI, lathe([(2.75, 3.3), (2.75, 3.6), (2.5, 3.6)], n)); m.add(TI, lathe([(2.02, 9.2), (2.2, 9.5), (2.2, 9.7)], n)); q = lathe([(2.45, 9.55), (1.7, 10.7), (.05, 12.4)], n); q.uv = np.stack([q.uv[:, 0], -q.v[:, 1]], 1).astype(np.float32); m.add('harren_shingle', q); m.lv < 2 and m.add(PK, lathe([(.1, 9.6), (2.45, 9.55)], n)); door(m, T((0, .1, 2.72), 0, 1, -5), 0); [window(m, T(yaw=a) @ T((0, y, 2.58-(y-3.4)*.09), 0, 1, -5.2), 0, 0, .8, 1.0) for a, y in ((0, 5.0), (120, 6.4), (240, 4.6), (0, 7.6))]
    H = T((0, 9.7, 2.1), 0, 1, -8); m.add(DK, cyl(.17, 1.7, 8).at(M=T((0, 0, -.6), 0, 1, 90)), H); m.add(DK, ball(.3, 1, (0, 0, 1.1)), H)
    for k in range(4):
        F = H @ T((0, 0, 1.0), 0, 1, 0, 90*k+22); bx(m, DK, .16, 6.6, .12, (0, 0, 0), M=F); bx(m, TI, .07, 5.2, .05, (.95, 1.3, 0), M=F); m.lv < 2 and [bx(m, TI, 1.05, .05, .04, (.48, 1.3+.43*j, 0), M=F) for j in range(13)]; c = grid_mesh(np.array([[.1, .92], [.1, .92]]), np.array([[1.35]*2, [6.4]*2]), np.array([[-.03]*2]*2), np.array([[[0, 0], [.8, 0]], [[0, 5.], [.8, 5.]]])); m.add('harren_cloth', both(c.flatn((0, 0, 1))), F)
    cols is not None and cols.append(mesh_col('mill', lathe([(.01, -1.5), (3.0, -1.5), (2.6, 3.4), (2.0, 9.4), (.01, 12.4)], 10), True))
def rowboat(m, cols):
    n = 13 if m.lv == 0 else 7; t = np.linspace(-1, 1, n); w = .62*np.sqrt(np.clip(1-np.abs(t)**2.6, 0, 1))+.02; prof = np.linspace(-1, 1, 9 if m.lv == 0 else 5); X = w[:, None]*np.sign(prof)*np.abs(prof)**.7; Y = .52*np.abs(prof)**2.2+.18*np.abs(t[:, None])**3; Z = np.repeat(t[:, None]*1.9, len(prof), 1); q = grid_mesh(X, Y, Z, np.stack([Z, Y+X], 2)); u = q.n*np.sign(q.n[:, 1:2]+1e-9); m.add(PK, Mesh(q.v, q.f, u, q.uv)); m.add(PK, Mesh(q.v*[1.05, 1, 1.02]-[0, .03, 0], q.f, -u, q.uv)); [bx(m, PK, 1.05, .05, .26, (0, .34, z)) for z in (-.8, .2, 1.1)]; m.lv < 2 and [bx(m, PK, .06, .05, 2.2, (s*.25, .42, .1), 7*s) for s in (-1, 1)]; bcol(cols, 'boat', (1.2, .5, 3.6), (0, .2, 0))
def jetty(m, cols):
    """Landing of the ferry: 8 m of planks towards +z, deck at y = 0."""
    n = 27 if m.lv == 0 else 9; [bx(m, 'harren_plank_grey', 2.6+m.rng.uniform(-.1, .1), .07, 8/n-.02, (0, -.07, -1.+8*(k+.5)/n)) for k in range(n)]; [pole(m, (s*1.15, -3.2, z), (s*1.15, .9 if z > 3 or s < 0 else -.05, z), .09) for s in (-1, 1) for z in (.4, 3.4, 6.6)]; [bx(m, DK, .14, .16, 8, (s*1.05, -.23, 3)) for s in (-1, 1)]; m.add('harren_rope', rope((-1.15, .75, .4), (-1.15, .75, 3.4), .2, .02, 8)); m.add('harren_rope', rope((-1.15, .75, 3.4), (-1.15, .75, 6.6), .2, .02, 8)); lampion(m, T((-1.15, 1.75, 6.6)), 1.1); pole(m, (-1.15, .8, 6.6), (-1.15, 1.8, 6.6), .03, IR); bcol(cols, 'jetty', (2.6, .3, 8.), (0, -.15, 3.)); m.add('harren_rope', lathe([(.28, 0), (.36, .06), (.28, .12), (.2, .06), (.28, 0)], 12).at(.7, 0, 6.)) if m.lv == 0 else None
def raft(m, cols): bx(m, 'harren_plank_grey', 3.2, .22, 5.2, (0, -.05, 0)); [bx(m, DK, .12, .9, .12, (s*1.5, .15, z)) for s in (-1, 1) for z in (-2, 0, 2)]; [bx(m, DK, .08, .08, 4.2, (s*1.5, .95, 0)) for s in (-1, 1)]; barrel(m, T((.9, .17, 1.6)), .3, .8); bcol(cols, 'raft', (3.2, .3, 5.2), (0, .02, 0)); [bcol(cols, 'rail', (.12, .9, 4.2), (s*1.5, .6, 0)) for s in (-1, 1)]
def boardwalk(m, cols):
    """4 m of planks over the moor along z, deck at y = 0."""
    n = 14 if m.lv == 0 else 5; [bx(m, 'harren_plank_grey', 1.7+m.rng.uniform(-.12, .12), .06, 4/n-.035, (m.rng.uniform(-.04, .04), -.06, -2+4*(k+.5)/n), m.rng.uniform(-2, 2)) for k in range(n)]; [bx(m, DK, .1, .12, 4., (s*.6, -.18, 0)) for s in (-1, 1)]; [pole(m, (s*.72, -2.2, z), (s*.72, .05+m.rng.uniform(0, .12), z), .06) for s in (-1, 1) for z in (-1.4, 1.4)]; bcol(cols, 'boards', (1.75, .24, 4.12), (0, -.12, 0))
def marsh_lamp(m, cols): pole(m, (0, -1.6, 0), (.12, 2.2, 0), .05, 'harren_timber_grey'); pole(m, (.10, 2.1, 0), (.62, 2.25, 0), .03, 'harren_timber_grey'); lampion(m, T((.6, 2.24, 0)), 1.2)
def tent(m, cols):
    """Ridge tent, open to +z."""
    l, w, h = 3.4, 1.7, 2.1; X, Z = np.meshgrid(np.linspace(0, 1, 5), np.linspace(-l/2, l/2, 6)); 
    for s in (-1, 1): x = s*X*w; y = h*(1-X)-.12*np.sin(X*pi)*(1+.3*np.cos(Z*3.6)); m.add('harren_cloth', up_grid(x, y, Z, np.stack([Z, X*2.5], 2))); m.add('harren_cloth', up_grid(x*.985, y-.02, Z, np.stack([Z, X*2.5], 2), -1))
    m.add('harren_cloth', both(Mesh([(-w, 0, -l/2), (w, 0, -l/2), (0, h, -l/2)], [[0, 1, 2]], [(0, 0, -1)]*3, [(-w, 0), (w, 0), (0, h)]))); m.add('harren_cloth', both(Mesh([(-w, 0, l/2), (-w*.35, 0, l/2+.3), (0, h, l/2)], [[0, 1, 2]], [(0, 0, 1)]*3, [(-w, 0), (0, 0), (0, h)]))); [pole(m, (0, 0, z), (0, h+.12, z), .04) for z in (-l/2, l/2)]; bx(m, 'harren_cloth_green', .9, .14, 2., (-.6, .02, -.2)); m.lv < 2 and [m.add('harren_rope', tube([(0, h, z), (0, .0, z*1.75)], .01, 3)) for z in (-l/2, l/2)]; cols is not None and [cols.append(box_col('tent', (.08, 2.6, l), (s*.85, 1.0, 0), 0)) for s in (-1, 1)]; bcol(cols, 'tent', (2.4, 1.6, .1), (0, .8, -l/2))
def campfire(m, cols):
    [m.add('harren_rock', rockm(k, .6, 1 if m.lv == 0 else 0), T((math.cos(k*.63)*.62, .05, math.sin(k*.63)*.62), k*70, (.19, .14, .16))) for k in range(10)]; [m.add(DK, tube([(math.cos(a)*.46, .05, math.sin(a)*.46), (-math.cos(a)*.05, .42, -math.sin(a)*.05)], .05, 5)) for a in np.arange(5)*1.26]; [m.add(GLOW, lathe([(0, 0), (.13*q, hh*.25), (.07*q, hh*.65), (.002, hh)], 6).at(x, .08, z)) for x, z, hh, q in ((0, 0, .85, 1.1), (.14, .08, .55, .8), (-.12, .1, .6, .8), (.02, -.15, .5, .8))]; bcol(cols, 'fire', (.9, .4, .9), (0, .2, 0))
    [m.add('harren_bark', cyl(.21, 1.9, (10, 7, 5)[m.lv]).at(M=T((math.sin(a)*1.9-math.cos(a)*.95, .2, math.cos(a)*1.9+math.sin(a)*.95), math.degrees(a)+90, 1, 90))) for a in (0, 2.1, 4.2)]; m.lv < 2 and ([pole(m, (s*.75, 0, 0), (s*.68, 1.25, 0), .03, IR) for s in (-1, 1)], pole(m, (-.75, 1.22, 0), (.75, 1.22, 0), .022, IR), m.add(IR, lathe([(.05, 0), (.2, .06), (.23, .22), (.19, .32)], 10).at(0, .72, 0)), m.add(IR, tube([(0, 1.2, 0), (0, 1.0, 0)], .01, 3)))
def oathstone(m, cols):
    """Standing stone as tall as two people, with a ring and signs that shine a little."""
    k = (3, 2, 1)[m.lv]; q = ico(k); v = q.v.astype(float); v = np.sign(v)*np.abs(v)**.62; v *= (1+.14*(nfbm(v[:, 0]*2, v[:, 1]*2, v[:, 2]*2, 3, 4)-.5))[:, None]; v = v*[.62, 1.75, .30]; v[:, 0] *= 1-.18*np.clip(v[:, 1]/1.7, -1, 1); o = Mesh(v+[0, 1.35, 0], q.f); o.uv = np.stack([o.v[:, 0]+o.v[:, 2], o.v[:, 1]], 1).astype(np.float32)*.8; m.add('harren_rock', o); m.add(ST, lathe([(1.5, -.4), (1.5, .16), (.4, .2)], (24, 14, 8)[m.lv])); a = np.linspace(0, 2*pi, 25); z = .345
    if m.lv < 2: m.add('harren_seam', tube(np.stack([np.cos(a)*.30, 2.05+np.sin(a)*.30, np.full(25, z)], 1), .018, 4)); [m.add('harren_seam', tube([(x0, y0, z), (x1, y1, z)], .015, 4)) for x0, y0, x1, y1 in ((-.2, 1.5, .2, 1.5), (0, 1.35, 0, 1.75), (-.15, 1.15, .15, .95), (.15, 1.15, -.15, .95), (0, 1.86, 0, 2.24))]
    bcol(cols, 'stone', (1.25, 3.2, .65), (0, 1.5, 0)); cols is not None and cols.append(mesh_col('stone', lathe([(.01, -.3), (1.5, -.3), (1.5, .16), (.01, .2)], 10), True))
def stump(m, cols): n = (14, 9, 6)[m.lv]; q = lathe([(.52, -.2), (.36, .12), (.33, .5)], n); m.add('harren_bark', q); m.add(PK, lathe([(.33, .5), (.01, .52)], n)); [m.add('harren_bark', tube([(math.cos(a)*.25, .12, math.sin(a)*.25), (math.cos(a)*.8, -.08, math.sin(a)*.8)], .09, 5)) for a in np.arange(5)*1.3]; bcol(cols, 'stump', (.6, .5, .6), (0, .25, 0))
def log(m, cols): m.add('harren_bark', cyl(.34, 4.6, (12, 8, 5)[m.lv], .27).at(M=T((0, .28, -2.3), 0, 1, 90))); m.lv < 2 and (m.add('harren_ivy', tuft(m, 'l', np.stack([m.rng.normal(0, .16, 26), np.full(26, .56), m.rng.uniform(-1.9, 1.5, 26)], 1), .26)), m.add('harren_bark', tube([(0, .4, .8), (.5, .9, 1.2)], .07, 5))); bcol(cols, 'log', (.6, .62, 4.6), (0, .3, 0))
def fern(m, cols):
    rng = m.rng; n = (13, 7, 4)[m.lv]; a = np.arange(n)*2.4+rng.normal(0, .2, n); P, F, N, U = [], [], [], []
    for q in a:
        l = rng.uniform(.65, .95); d = np.array([math.cos(q), 0, math.sin(q)]); s = np.array([-d[2], 0, d[0]]); k0 = len(P)
        for t in (0, .5, 1.): c = d*l*t*.95+np.array([0, l*(.95*t-.75*t*t)*1.1, 0]); w = .30; P += [c-s*w*.5, c+s*w*.5]; N += [np.array([-d[0]*.3, .95, -d[2]*.3])]*2; U += [(0, t), (1, t)]
        F += [[k0, k0+1, k0+3], [k0, k0+3, k0+2], [k0+2, k0+3, k0+5], [k0+2, k0+5, k0+4]]
    q = Mesh(np.array(P), F, np.array(N), np.array(U)); m.add('harren_fir', q)
def mushrooms(m, cols):
    if m.lv == 2: m.add('harren_apple', cyl(.09, .15, 5))
    if m.lv < 2:
        for k in range(7): p = m.rng.normal(0, .28, 2); h = m.rng.uniform(.1, .2); m.add('harren_cloth', cyl(.025, h, 6).at(p[0], 0, p[1])); m.add('harren_apple', lathe([(.0, h-.01), (.09, h-.01), (.075, h+.045), (.0, h+.075)], 9).at(p[0], 0, p[1]))
def hollow_tree(m, cols):
    """Very old oak, hollow and big enough to stand in, open to +z."""
    n = (18, 12, 7)[m.lv]; a = np.linspace(.42, 2*pi-.42, n); y = np.array([-.4, .5, 1.6, 2.7, 4.2, 6.2, 8.4]); r = np.array([2.7, 1.95, 1.65, 1.55, 1.35, 1.05, .7]); A, Y = np.meshgrid(a, y); op = np.clip((3.0-Y)/.6, 0, 1)*0+1; f = 1+.16*np.sin(A*7+Y*.6)+.10*np.sin(A*3+1)
    for s, g in ((1, 1.), (-1, .80)): B = np.where(Y > 2.8, (A-pi)*(pi/(pi-.42))+pi, A); X = np.sin(B)*r[:, None]*f*g; Z = np.cos(B)*r[:, None]*f*g; q = grid_mesh(X, Y, Z, np.stack([A*1.6, Y], 2)); d = np.stack([np.sin(B), 0*B, np.cos(B)], 2).reshape(-1, 3); q.n = q.n*np.sign((q.n*d).sum(1, keepdims=True)+1e-9)*s; m.add('harren_bark', q)
    rng = m.rng; ends = []
    for k in range(11): b = k*2.4+.2; h = 4.4+.36*k; p = [(math.sin(b)*.9, h, math.cos(b)*.9), (math.sin(b)*2.6, h+1.2, math.cos(b)*2.6), (math.sin(b+.2)*4.6, h+1.9+.2*k, math.cos(b+.2)*4.6)]; m.add('harren_bark', tube(p, np.array([.32, .2, .08]), (7, 5, 4)[m.lv])); ends += p[1:]
    from trees import wind_cards, crown_shade; e = np.array(ends); N = (620, 260, 110)[m.lv]; i = rng.integers(0, len(e), N); P = e[i]+rng.normal(0, .95, (N, 3))+[0, .7, 0]; c = np.array([0, 7.5, 0]); q = crown_shade(wind_cards(rng, P, P-c+rng.normal(0, 1.5, (N, 3)), (1.25, 1.9, 2.9)[m.lv], c), c, np.array([6., 4., 6.])); q.c[:, 0] *= 1; m.add('harren_oak_dark', q)
    if cols is not None: [cols.append(box_col('trunk', (1.0, 5, .45), (math.sin(b)*1.65, 2.2, math.cos(b)*1.65), math.degrees(b))) for b in np.linspace(.75, 2*pi-.75, 9)]
def station(m, cols):
    """The abandoned post station: stone below, slate above, blue door, a lamp that still burns."""
    def room(m, W, D, h, cols): B = T((-1.2, .12, -.6)); bx(m, PK, 3.0, 1.0, .5, M=B); bcol(cols, 'counter', (3., 1., .5), (0, .5, 0), B); bx(m, DK, 3.2, .07, .7, (0, 1.0, 0), M=B); [bx(m, PK, .04, 1.7, .32, (-3.0+k*.5, .6, -D/2+.62)) for k in range(9)]; [bx(m, PK, 4.05, .04, .32, (-1., .6+k*.42, -D/2+.62)) for k in range(5)]; [bx(m, 'harren_cloth' if k % 3 else 'harren_sack', .30, .05+.03*(k % 3), .24, (-2.75+(k*3 % 8)*.5, .65+(k % 4)*.42, -D/2+.64)) for k in range(19)]; hearth(m, T((W/2-.42, .12, -.6), 270), 1.7, h-.2, cols); table(m, T((1.6, .12, 1.7), 20), 1.4, .8, cols=cols); candle(m, T((1.6, .88, 1.7)), .14); crate(m, T((-3.0, .12, 2.2), 12)); crate(m, T((-3.0, .55, 2.2), 40), .42); chandelier(m, T((0, h-.2, .8)), .5, .3)
    h, c = house(m.lv, seed=3, w=8.6, d=7.6, floors=1, fh=2.9, turn=True, dorm=2, chim=1, rh=5.0, top='harren_slate', inn=room, flowers=0); m.parts += h.parts; cols is not None and cols.extend(c); F = T((0, 0, 3.8)); bx(m, 'harren_cloth_blue', 2.4, .5, .07, (0, 2.62, .12), M=F); m.lv < 2 and m.add('harren_brass', lathe([(.0, .34), (.09, .31), (.13, .1), (.19, 0), (.17, 0)], 14).at(1.7, 2.45, .35), F); hang(m, T((-2.6, 2.3, 3.8)), 'round') if m.lv < 2 else None
    G = T((3.2, 0, 4.5)); bx(m, 'harren_cloth_blue', .55, 1.15, .42, (0, .15, 0), M=G); bx(m, IR, .65, .1, .5, (0, 1.3, 0), M=G); bx(m, 'harren_brass', .34, .05, .02, (0, 1.05, .215), M=G); bcol(cols, 'box', (.55, 1.4, .42), (0, .7, 0), G)
def ruin(m, cols):
    """The fallen academy: a round hall without roof, broken columns, one tall window front still standing."""
    lv = m.lv; rng = m.rng; S_ = 'harren_stone_big'; R0 = 11.5; hs_ = (9.8, 8.2, 5.0, 2.4, 1.2, 0, .8, 2.2, 3.6, 1.5, 0, 0, 1.6, 4.4, 7.0, 9.0)
    for k, h in enumerate(hs_):
        if h == 0: continue
        F = T(yaw=k*22.5+180) @ T((0, 0, R0)); w = 2*R0*math.tan(pi/16)+.05; H = [(0, 1.6, 1.7, 5.6, 'arch')] if h > 7.9 else [(0, 1.6, 1.7, h-1.6+.01, 'door')] if False else []; wallm(m, S_, F, w, h, .9, H, None, y0=-.8, cell=1.6); bcol(cols, 'wall', (w, h+.8, .9), (0, (h-.8)/2, -.45), F) if h > .5 else None
        [m.add(S_, box(.8, .5+.4*rng.random(), .85).at(M=T((x, h-.12, -.45), 6*x)), F) for j, x in enumerate(rng.uniform(-w*.42, w*.42, 4 if lv < 2 else 1))]; F2 = F @ T((w/2, 0, .1)); bx(m, 'harren_trim', .7, max(h*.92, .8), .9, (0, -.6, -.1), M=F2) if h > 2 else None; bcol(cols, 'pier', (.7, max(h, .8), .9), (0, h/2-.2, -.1), F2) if h > 2 else None
    n = (18, 10, 6)[lv]
    for k in range(8):
        a = k*pi/4+.2; h = (5.6, 1.4, 5.6, 3.2, .9, 2.4, 5.6, 4.1)[k]; M = T((math.sin(a)*7.2, 0, math.cos(a)*7.2)); m.add('harren_trim', lathe([(.72, -.5), (.72, .25), (.55, .42), (.48, .55), (.44, h)], n), M); m.add('harren_trim', lathe([(.44, h), (.01, h+.06)], n), M); bcol(cols, 'column', (.95, h+.4, .95), (0, h/2, 0), M); h > 5 and m.add('harren_trim', lathe([(.44, h), (.70, h+.35), (.74, h+.55), (.01, h+.56)], n), M)
    for x, z, a in ((3.4, 2.6, 40), (-4.6, -1.2, 110), (1.5, -5.0, 160)): m.add('harren_trim', cyl(.44, 2.3, n).at(M=T((x, .42, z), a, 1, 90))); bcol(cols, 'column', (.8, .8, 2.3), (0, 0, 1.15), T((x, .42, z), a))
    floor(m, 'harren_flag', 13.5, 13.5, .10, cell=1.5); [m.add('harren_rock', rockm(k, .7, 1 if lv < 2 else 0), T((rng.uniform(-10, 10), .1, rng.uniform(-10, 10)), k*50, rng.uniform(.2, .5)*np.array([1, .7, 1]))) for k in range(26 if lv < 2 else 8)]; m.lv < 2 and m.add('harren_ivy', tuft(m, 'l', np.concatenate([np.stack([math.sin(math.radians(k*22.5+180))*(R0+.12)+rng.normal(0, .5, 60)*math.cos(math.radians(k*22.5)), np.minimum(np.abs(rng.normal(0, 2.8, 60)), hs_[k]-.3), math.cos(math.radians(k*22.5+180))*(R0+.12)-rng.normal(0, .5, 60)*math.sin(math.radians(k*22.5))], 1) for k in (0, 1, 2, 3, 13, 14, 15)]), .5)); m.add('harren_seam', tube(np.stack([np.sin(np.linspace(0, 2*pi, 33))*2.4, np.full(33, .13), np.cos(np.linspace(0, 2*pi, 33))*2.4], 1), .03, 4)); m.add(ST, lathe([(1.3, 0), (1.3, .7), (1.45, .8), (.01, .82)], n)); bcol(cols, 'altar', (2.3, .85, 2.3), (0, .4, 0)); bcol(cols, 'floor', (13.5, .6, 13.5), (0, -.2, 0))
def gatepost(m, cols):
    """Old pillar at the end of a road or an estate."""
    bx(m, ST, .8, 2.6, .8, (0, -.4, 0)); bx(m, TR, 1., .16, 1., (0, 2.2, 0)); m.add(TR, ball(.3, 1 if m.lv else 2, (0, 2.62, 0))); bcol(cols, 'post', (.85, 2.8, .85), (0, 1.1, 0))
def scarecrow(m, cols): pole(m, (0, -.3, 0), (0, 1.9, 0), .05); pole(m, (-.8, 1.45, 0), (.8, 1.5, 0), .04); m.add('harren_sack', ball(.17, 1, (0, 1.95, 0))); m.add('harren_cloth_blue', lathe([(.38, .75), (.30, 1.2), (.24, 1.55), (.05, 1.68)], 9)); [m.add('harren_cloth_blue', tube([(s*.2, 1.5, 0), (s*.72, 1.42, 0)], .10, 6)) for s in (-1, 1)]; m.add('harren_hay', lathe([(.42, 2.02), (.18, 2.06), (.13, 2.26), (.01, 2.3)], 10))
def garden(m, cols):
    """Bed with cabbages and herbs, 3 x 2 m."""
    bx(m, 'harren_earth', 3.0, .22, 2.0, (0, -.1, 0)); P = [(x, .16, z) for x in np.linspace(-1.2, 1.2, 6) for z in (-.65, 0, .65)]; m.add('harren_green', many(ico(1 if m.lv == 0 else 0), [T(p, 40*i, .15+.03*(i % 3)) for i, p in enumerate(P[:9])])); m.lv < 2 and m.add('harren_oak', tuft(m, 'l', np.array(P)[9:].repeat(6, 0)+m.rng.normal(0, .08, (54, 3)), .26)); m.lv < 2 and m.add('harren_petal_gold', many(ico(0), [T((p[0]+m.rng.normal(0, .12), .45, p[2]+m.rng.normal(0, .12)), 0, .045) for p in P[9:] for _ in range(3)]))
def target(m, cols):
    """Straw target of the castle guard."""
    [pole(m, (s*.55, 0, -.25), (s*.2, 1.75, 0), .05) for s in (-1, 1)]; pole(m, (0, 0, -.8), (0, 1.6, 0), .05); F = T((0, 1.15, .06), 0, 1, -8)
    for r, c, z in ((.62, 'harren_hay', .1), (.42, 'harren_cloth_red', .115), (.26, 'harren_cloth', .13), (.11, 'harren_cloth_gold', .145)): m.add(c, plate([(math.cos(a)*r, math.sin(a)*r) for a in np.linspace(0, 2*pi, 18 if m.lv == 0 else 9, endpoint=False)], z*2 if r > .6 else .03), F @ T((0, 0, 0 if r > .6 else z)))
    bcol(cols, 'target', (1.2, 1.8, .5), (0, .9, 0))
ALL = dict(stall_0=(stall, dict(kind=0)), stall_1=(stall, dict(kind=1)), stall_2=(stall, dict(kind=2)), stall_3=(stall, dict(kind=3)), well=(well, {}), planter=(planter, {}), lamppost=(lamppost, {}), bracket=(bracket, {}), banner_wall=(banner_wall, {}), cart_0=(cart, dict(load=0)), cart_1=(cart, dict(load=1)), goods=(goods, {}), sacks=(sacks, {}), bench=(bench_p, {}), tables=(tables, {}), woodpile=(woodpile, {}), fence=(fence, {}), wattle=(wattle, {}), drystone=(drystone, {}), rock_a=(rock, dict(seed=1)), rock_b=(rock, dict(seed=5, s=(2.6, 1.9, 2.0))), rock_c=(rock, dict(seed=9, s=(.9, .8, 1.1))), rocks=(rocks, {}), haystack=(haystack, {}), sheaves=(sheaves, {}), signpost=(signpost, {}), shrine=(shrine, {}), laundry=(laundry, {}), string_17=(string_lights, dict(L=17.)), string_10=(string_lights, dict(L=10., sag=.9)), windmill=(windmill, {}), rowboat=(rowboat, {}), jetty=(jetty, {}), raft=(raft, {}), boardwalk=(boardwalk, {}), marsh_lamp=(marsh_lamp, {}), tent=(tent, {}), campfire=(campfire, {}), oathstone=(oathstone, {}), stump=(stump, {}), log=(log, {}), fern_bush=(fern, {}), mushrooms=(mushrooms, {}), tree_hollow=(hollow_tree, {}), station=(station, {}), ruin=(ruin, {}), gatepost=(gatepost, {}), scarecrow=(scarecrow, {}), garden=(garden, {}), target=(target, {}))
if __name__ == '__main__':
    a = sys.argv[1:]
    for n, (f, k) in ALL.items():
        if a and not any(n.startswith(q) for q in a): continue
        L = []; C = []
        for lv in range(3): m = Lod(lv); m.rng = R(len(n)*31+7); f(m, C if lv == 0 else None, **k); L.append(m)
        hanging_ = n in ('bracket', 'banner_wall', 'laundry', 'string_17', 'string_10', 'jetty', 'boardwalk'); write(n, L, C, rays=36, dist=1.6, floor=not hanging_)
