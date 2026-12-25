"""Harrenstein: curtain wall with towers and gatehouse, the great tower that can be climbed, hall and knights' house. Origin is the middle of the yard, y = 0 is its ground."""
from walls import *
from places import spire, hearth, chandelier, candle
S_, ST2, SL = 'harren_stone_big', 'harren_stone', 'harren_slate_blue'
V = [(-.8, -28.), (-18, -22), (-29, -2), (-23, 19), (-4, 29), (18, 24), (29, 6), (25, -14), (10.8, -28.)]   # curtain wall from the left gate tower round to the right one
GX, GZ = 5., -28.; TX, TZ = -9., 2.; TH = 28.; TR_ = 4.6
def ring_box(m, mat, r, y, h, t, n, M=None, gap=.45):
    """Crenels on a circle."""
    for k in range(n): bx(m, mat, 2*pi*r/n*(1-gap), h, t, (0, 0, 0), M=(np.eye(4) if M is None else M) @ T((0, y, 0), 360*(k+.5)/n) @ T((0, 0, r)), sides='nswet')
def round_tower(m, cols, x, z, r, h, rh, cone=True, y0=-7., slits=3, seed=0, banner=None):
    n = (24, 14, 8)[m.lv]; M = T((x, 0, z)); m.add(S_, lathe([(r*1.13, y0), (r*1.02, .6), (r, 1.2), (r, h-1.6)], n), M); m.add('harren_trim', lathe([(r, h-1.9), (r*1.06, h-1.6), (r*1.18, h-.7), (r*1.18, h-.5), (r*1.16, h-.5)], n), M); m.add(S_, lathe([(r*1.16, h-.5), (r*1.16, h+1.5)], n), M)
    if m.lv < 2: m.add('harren_trim', lathe([(r, h*.55-.14), (r*1.03, h*.55-.1), (r*1.03, h*.55+.1), (r, h*.55+.14)], n), M)
    if cone:
        q = lathe([(r*1.42, h+1.35), (r*1.12, h+2.1), (r*.62, h+1.35+rh*.52), (.05, h+1.35+rh)], n); q.uv = np.stack([q.uv[:, 0], -q.v[:, 1]*1.1], 1).astype(np.float32); m.add(SL, q, M); m.lv < 2 and m.add('harren_plank_dark', lathe([(r*1.0, h+1.42), (r*1.42, h+1.35)], n), M); m.add('harren_brass', ball(.16, 1, (0, h+1.4+rh, 0)), M)
        if m.lv < 2: m.add(IR, cyl(.035, 2.0, 5).at(0, h+rh+1.3, 0), M); m.add(banner or 'harren_cloth_red', pennant(1.5, .55, seed), M @ T((0, h+rh+2.85, 0), 65))
    else: m.add(S_, lathe([(r*.96, h+1.5), (r*.96, h+.1)], n), M); m.add('harren_flag', lathe([(r*.96, h+.1), (.01, h+.12)], n), M); ring_box(m, S_, r*1.06, h+1.5, .8, r*.2, 10, M)
    for k in range(6):
        for y in (h*.30, h*.72):
            a = 60*k+25*seed+(30 if y > h*.5 else 0); F = M @ T(yaw=a) @ T((0, 0, r-.03)); lit = (k+seed) % 3 == 0 and y > h*.5
            if m.lv < 2: bx(m, 'harren_trim', .62, 1.5, .1, (0, y-.2, 0), M=F, sides='swet')
            pane(m, F, 0, y, .32, 1.05, .08) if lit else face(m, IR, F, -.14, y, .14, y+1.05, .08)
    cols is not None and cols.append(mesh_col('tower', lathe([(.01, y0), (r*1.03, y0), (r*1.03, h+1.4), (.01, h+1.5 if not cone else h+rh)], 12).at(M=M), True))
def turret_(m, x, z, r, h, k):
    """Small round turret that grows out of the side of a tall tower."""
    n = (14, 9, 6)[m.lv]; a = k*2.1; M = T((x+math.sin(a)*r*1.05, h*.52, z+math.cos(a)*r*1.05)); q = lathe([(1.55, 6.4), (1.25, 7.0), (.70, 9.6), (.04, 12.6)], n); q.uv = np.stack([q.uv[:, 0], -q.v[:, 1]*1.1], 1).astype(np.float32); m.add('harren_trim', lathe([(.05, -2.0), (.6, -1.1), (1.15, -.2), (1.2, 0)], n), M); m.add(S_, lathe([(1.12, 0), (1.12, 6.5)], n), M); m.add(SL, q, M); m.lv < 2 and (m.add('harren_plank_dark', lathe([(1.05, 6.5), (1.55, 6.4)], n), M), m.add('harren_brass', ball(.12, 1, (0, 12.7, 0)), M)); [pane(m, M @ T(yaw=b), 0, 3.4, .34, 1.1, 1.14) for b in (30, 150, 270)]
def keep(m, cols):
    """The high keep behind the hall: a square tower with four corner turrets and a slender lantern tower on top. Closed."""
    lv = m.lv; w, H = 8.2, 33.
    for s in range(4):
        F = T(yaw=90*s) @ T((0, 0, w/2)); face(m, S_, F, -w/2, -6, w/2, H, 0, (s*5., 0), (2.2, 6, 0)[lv])
        for y in (9.5, 20.5, H-1.0): lv < 2 and bx(m, 'harren_trim', w+.3, .34, .22, (0, y, .08), M=F, sides='stb')
        for y in (5.5, 12.5, 16.5, 24., 28.):
            for x in (-1.9, 1.9): lv < 2 and bx(m, 'harren_trim', 1.0, .16, .22, (x, y-.16, .08), M=F, sides='sewtb'); pane(m, F, x, y, .62, 1.9, .05)
        bx(m, 'harren_trim', w+1.4, .5, .75, (0, H-.4, .30), M=F, sides='sewb'); bx(m, S_, w+1.4, 1.1, .5, (0, H, .40), M=F, sides='nsewt'); [bx(m, S_, .9, .9, .5, (x, H+1.1, .40), M=F, sides='nsewt') for x in (-2.8, -.95, .95, 2.8)]
        lv < 2 and s in (0, 2, 3) and hanging(m, F @ T((0, 19.6, .02)), 1.7, 6.0, ('harren_cloth_red', None, 'harren_cloth_blue', 'harren_cloth_red')[s])
        c = T(yaw=90*s+45) @ T((0, 0, w*.707+.1)); n = (16, 10, 6)[lv]; m.add('harren_trim', lathe([(.05, H-9.4), (.9, H-8.2), (1.62, H-6.8), (1.66, H-6.5)], n), c); m.add(S_, lathe([(1.55, H-6.5), (1.55, H+3.4)], n), c); q = lathe([(2.15, H+3.2), (1.7, H+4.0), (.95, H+7.8), (.05, H+13.2)], n); q.uv = np.stack([q.uv[:, 0], -q.v[:, 1]*1.1], 1).astype(np.float32); m.add(SL, q, c); lv < 2 and (m.add('harren_plank_dark', lathe([(1.5, H+3.45), (2.15, H+3.2)], n), c), m.add('harren_brass', ball(.15, 1, (0, H+13.3, 0)), c)); pane(m, c, 0, H, .4, 1.4, 1.58)
    floor(m, 'harren_flag', w+1.2, w+1.2, H+.05); n = (20, 12, 8)[lv]; m.add(S_, lathe([(2.7, H), (2.6, H+12.0)], n)); m.add('harren_trim', lathe([(2.6, H+11.2), (3.2, H+12.2), (3.2, H+12.6), (2.6, H+12.6)], n)); q = lathe([(3.7, H+12.4), (2.9, H+13.6), (1.65, H+20.), (.5, H+27.5), (.05, H+31.)], n); q.uv = np.stack([q.uv[:, 0], -q.v[:, 1]*1.1], 1).astype(np.float32); m.add(SL, q); lv < 2 and m.add('harren_plank_dark', lathe([(2.6, H+12.7), (3.7, H+12.4)], n)); m.add('harren_brass', ball(.34, 1, (0, H+31.2, 0))); m.add(IR, cyl(.06, 3.6, 5).at(0, H+31.2, 0)); m.add('harren_cloth_gold', pennant(3.2, 1.3, 1), T((0, H+34.6, 0), 65))
    for k in range(8): F = T(yaw=45*k) @ T((0, 0, 2.62)); [pane(m, F, 0, y, .55, 2.0, .06) for y in (H+3.4, H+8.0) if (k+(y > H+5)) % 2 == 0]
    bcol(cols, 'keep', (w+.1, H+7.4, w+.1), (0, (H-6)/2+.6, 0)); bcol(cols, 'keep', (5.4, 14, 5.4), (0, H+6, 0)); cols is not None and cols.append(mesh_col('keep', lathe([(3.6, H+12.4), (1.65, H+20), (.05, H+31)], 10), True))
def pennant(l, h, seed=0, both=True):
    """Flag in the wind, both sides."""
    x = np.linspace(0, 1, 9); X, V_ = np.meshgrid(x, [0, 1]); W = np.sin(X*7+seed)*.12*X; Y = -(V_*h)*(1-X*.55)-X*h*.12+(-.0); g = grid_mesh(X*l, Y, W, np.stack([X*l, V_*h], 2)); n = np.stack([-np.gradient(W, axis=1).ravel()*4, 0*W.ravel(), np.ones(W.size)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); a = Mesh(g.v, g.f, n, g.uv); b = Mesh(g.v, g.f, -n, g.uv); return join([a, b])
def hanging(m, M, w, h, mat, crest='harren_cloth_gold'):
    """Long banner on a wall, with a stripe and a simple crest."""
    n = 7 if m.lv == 0 else 3; X, Y = np.meshgrid(np.linspace(-w/2, w/2, n), np.linspace(0, -h, n+2)); tail = np.where(Y <= -h+1e-6, -np.abs(X)*-.7, 0); Z = .10+.05*np.sin(X*7+Y*1.3)*(-Y/h); g = grid_mesh(X, Y+tail*1., Z, np.stack([X, Y], 2)); m.add(mat, g.flatn((0, 0, 1)), M); m.lv < 2 and (m.add(DKT, tube([(-w/2-.15, 0, .1), (w/2+.15, 0, .1)], .035, 5), M), m.add(crest, plate([(0, .42), (.28, .12), (.17, -.38), (-.17, -.38), (-.28, .12)], .02).at(0, -h*.40, .19), M))
DKT = 'harren_timber_dark'
def merlons(m, M, w, y, t=.55, lv2=True):
    n = max(2, int(w/2.0)); [bx(m, S_, w/n*.58, .95, t, (-w/2+w*(k+.5)/n, y, -t/2), M=M, sides='nswet') for k in range(n)]
def curtain(m, cols):
    lv = m.lv; H = 7.6
    for k in range(len(V)-1):
        a, b = np.array(V[k]), np.array(V[k+1]); c = (a+b)/2; L = np.linalg.norm(b-a); n = np.array([(b-a)[1], -(b-a)[0]])/L; n = n*np.sign(n @ c); yaw = math.degrees(math.atan2(n[0], n[1])); F = T((c[0], 0, c[1]), yaw) @ T((0, 0, .95)); cell = (1.8, 5, 0)[lv]
        face(m, S_, F, -L/2, -7, L/2, H+1.0, 0, (k*3., 0), cell); face(m, S_, F @ T((0, 0, -.55), 180), -L/2, H, L/2, H+1.0); face(m, S_, F @ T((0, 0, -1.9), 180), -L/2, -1.5, L/2, H, 0, (k*5., 0), cell); bx(m, 'harren_flag', L, .02, 1.36, (0, H-.02, -1.23), M=F, sides='t'); bx(m, S_, L, .02, .55, (0, H+.98, -.275), M=F, sides='t'); merlons(m, F, L, H+1.0)
        if lv < 2: bx(m, 'harren_trim', L, .24, .16, (0, H-.35, .04), M=F, sides='stb'); bx(m, 'harren_trim', L, .3, .2, (0, -.1, .05), M=F, sides='st'); [(bx(m, 'harren_trim', .5, 1.5, .08, (x, 3.3, 0), M=F, sides='swet'), face(m, IR, F, x-.1, 3.5, x+.1, 4.6, .1)) for x in np.arange(-L/2+5, L/2-4, 5.5)]
        bcol(cols, 'wall', (L, H+7, 1.9), (0, (H-7)/2, -.95), F); bcol(cols, 'parapet', (L, 1.9, .55), (0, H+.95, -.275), F)
        if lv == 0 and 0 < k < 7: G = F @ T((0, 0, -1.9), 180); [(m.add('harren_ivy', tuft(m, 'l', np.stack([m.rng.normal(x, .9, 26), np.abs(m.rng.normal(0, 2.0, 26)), np.full(26, .06)], 1), .5), G)) for x in (L*.22,) if k % 2]
    spec = {1: (3.2, 15.5, 11.5), 2: (3.7, 20.5, 14.5), 3: (3.1, 16.5, 12.), 4: (3.6, 27.0, 17.), 5: (3.4, 21.5, 15.), 6: (3.8, 24.0, 16.5), 7: (3.2, 16.2, 12.)}
    for k, (r, h, rh) in spec.items(): h > 20 and turret_(m, V[k][0], V[k][1], r, h, k); round_tower(m, cols, V[k][0], V[k][1], r, h, rh, True, seed=k, banner=('harren_cloth_red', 'harren_cloth_gold', 'harren_cloth_blue')[k % 3])
    # gatehouse with two towers
    for s in (-1, 1): round_tower(m, cols, GX+s*5.0, GZ-.2, 2.9, 14.6, 11.5, True, seed=8+s)
    for z, yaw, arc in ((GZ-2.2, 180, 1), (GZ+3.6, 0, 1)): E = T((GX, 0, z), yaw); wallm(m, S_, E, 7.4, 10.6, .9, [(0, -.6, 3.7, 5.4, 'arch'), (-1.5, 6.6, .8, 1.7, 'lancet'), (1.5, 6.6, .8, 1.7, 'lancet')], cols, y0=-.6, ring=.4); merlons(m, E, 7.4, 10.6); bx(m, 'harren_trim', 7.4, .26, .2, (0, 6.0, .06), M=E, sides='stb'); yaw == 180 and (hanging(m, E @ T((0, 9.9, .02)), 1.15, 3.6, 'harren_cloth_red'), [lampion(m, E @ T((q*2.3, 4.2, .35)), 1.2) for q in (-1, 1)])
    for s in (-1, 1): bx(m, ST2, .5, 5.6, 4.2, (GX+s*2.1, -.5, GZ+.7), sides='ew'); bcol(cols, 'wall', (1.6, 6, 4.2), (GX+s*2.7, 2.4, GZ+.7)); bx(m, S_, .4, 5.6, 5.8, (GX+s*3.5, 5.0, GZ+.7), sides='ew')
    floor(m, 'harren_plank_dark', 3.8, 4.2, 4.86, (GX, GZ+.7), up=-1); floor(m, 'harren_flag', 7.2, 5.6, 10.0, (GX, GZ+.7)); floor(m, 'harren_cobble', 3.8, 6.0, .03, (GX, GZ+.7)); bcol(cols, 'roof', (7.2, .5, 5.8), (GX, 10., GZ+.7))
    if lv < 2:   # portcullis half up, doors open
        [bx(m, IR, .09, 2.4, .09, (GX-1.65+.41*k, 3.0-(.14 if k % 2 else 0), GZ-.95)) for k in range(9)]; [bx(m, IR, 3.6, .08, .07, (GX, y, GZ-.95)) for y in (3.4, 4.0, 4.6)]
        for s in (-1, 1): bx(m, 'harren_plank_dark', .12, 4.0, 1.75, (GX+s*1.76, .02, GZ+1.55)); [bx(m, IR, .15, .1, 1.7, (GX+s*1.75, y, GZ+1.55)) for y in (.7, 2.0, 3.3)]
    # stair to the wall walk on the left of the gate
    a, b = np.array(V[0]), np.array(V[1]); d = (b-a)/np.linalg.norm(b-a); n = np.array([-d[1], d[0]]); n = n*np.sign(-(n @ (a+b)/2)); p = a+d*15.6+n*2.0; stairs(m, ST2, T((p[0], 0, p[1]), math.degrees(math.atan2(-d[0], -d[1]))), 1.7, 38 if lv < 2 else 12, .2 if lv < 2 else 7.6/12, .32 if lv < 2 else .32*38/12, cols)
def great(m, cols):
    """The great tower: door, winding stair, open gallery with a roof on posts. Its axis is the origin."""
    lv = m.lv; N = (16, 16, 10)[lv]; r = TR_; w = 2*r*math.tan(pi/N); t = 1.05; door = 0
    for k in range(N):
        F = T(yaw=360*k/N) @ T((0, 0, r)); hs = []
        if k == door: hs = [(0, 0, 1.3, 2.5, 'arch'), (0, 14, .5, 1.6, 'lancet'), (0, 23.5, .7, 1.8, 'lancet')]
        elif k % 4 == 2: hs = [(0, 7.+(k % 3)*2, .5, 1.6, 'lancet'), (0, 17.+(k % 3)*2, .5, 1.6, 'lancet')]
        elif k % 4 == 0: hs = [(0, 11.+k*.4, .5, 1.6, 'lancet'), (0, 23.5, .7, 1.8, 'lancet')]
        if lv == 2: face(m, S_, F, -w/2, -6, w/2, TH); [face(m, IR, F, -.2, q[1], .2, q[1]+1.5, .03) for q in hs]; continue
        bx(m, S_, w*1.13, 6.0, .5, (0, -6, .1), M=F, sides='st'); wallm(m, S_, F, w, TH, t, hs, cols, cell=2.0, ring=.14, inner=ST2)
        for y in (.0, 9.6, 19.2): bx(m, 'harren_trim', w*1.02, .26, .14, (0, y, .06), M=F, sides='stb')
        bx(m, 'harren_trim', .34, 1.0, 1.1, (0, TH-1.25, .5), M=F, sides='sewb'); bx(m, 'harren_trim', w*1.2, .3, 1.15, (0, TH-.31, .55), M=F, sides='sb')
    n = (32, 20, 10)[lv]; R0, R1 = r-t, r+1.1; m.add('harren_flag', lathe([(R1, TH), (R0-.02, TH)], n)); m.add(S_, lathe([(R1, TH-.05), (R1, TH+.55)], n)); m.add(S_, lathe([(R1, TH+.55), (R1-.42, TH+.55)], n)); m.add(S_, lathe([(R1-.42, TH+.55), (R1-.42, TH)], n)); ring_box(m, S_, R1-.21, TH+.55, .75, .42, 14)
    if cols is not None:
        for k in range(16): F = T(yaw=360*k/16) @ T((0, 0, R1-.2)); bcol(cols, 'parapet', (2*R1*math.tan(pi/16), 1.35, .42), (0, TH+.62, 0), F); bcol(cols, 'gallery', (2*R1*math.tan(pi/16), .4, R1-R0), (0, TH-.2, -(R1-R0)/2+.2), F)
    for k in range(8): F = T(yaw=45*k+22.5) @ T((0, 0, r-.5)); bx(m, DKT, .24, 3.3, .24, (0, TH, 0), M=F); bcol(cols, 'post', (.26, 3.3, .26), (0, TH+1.65, 0), F); lv == 0 and [bx(m, DKT, .12, 1.0, .12, (q*.35, TH+2.5, 0), M=F, roll=-q*40) for q in (-1, 1)]
    q = lathe([(r*1.36, TH+2.95), (r*1.02, TH+4.0), (r*.58, TH+10.5), (.24, TH+20.5), (.05, TH+23.0)], n); q.uv = np.stack([q.uv[:, 0], -q.v[:, 1]*1.1], 1).astype(np.float32); m.add(SL, q); m.add('harren_plank_dark', lathe([(.02, TH+3.4), (r*1.0, TH+3.2), (r*1.36, TH+2.95)], n)); m.add('harren_brass', ball(.30, 1, (0, TH+23.1, 0))); m.add(IR, cyl(.05, 3.4, 5).at(0, TH+23.1, 0)); m.add('harren_cloth_red', pennant(2.6, 1.1, 2), T((0, TH+26.3, 0), 65))
    if lv: face(m, 'harren_plank_dark', T((0, 0, r-.3)), -.65, 0, .65, 2.3) if lv == 1 else None; return
    # winding stair: 3.5 m a turn round a post
    per = 20; turn = 3.5; total = TH/turn; k_ = int(round(total*per)); rise = TH/k_; a0 = 2*pi/N*0+.0; r0, r1 = .55, R0+.02
    m.add(ST2, cyl(r0+.02, TH+1.0, 12)); floor(m, 'harren_flag', 2*R0, 2*R0, .02); bcol(cols, 'post', (.8, TH+1, .8), (0, TH/2, 0))
    an = lambda k: a0-2*pi*k/per
    P = lambda a, rr, y: (math.sin(a)*rr, y, math.cos(a)*rr)
    for k in range(k_):
        a, b = an(k)+.35, an(k+1)+.35; y = rise*(k+1); y1 = y-.34; ns = (0, 1, 0); m.add(ST2, quad(P(a, r0, y), P(a, r1, y), P(b, r1, y), P(b, r0, y), [[0, 0], [2.9, 0], [2.9, 1.1], [0, .2]]).flatn(ns)); d = np.array([math.cos(a), 0, -math.sin(a)]); m.add(ST2, quad(P(a, r0, y-rise-.02), P(a, r1, y-rise-.02), P(a, r1, y), P(a, r0, y), [[0, 0], [2.9, 0], [2.9, .2], [0, .2]]).flatn(d)); k > 8 and m.add(ST2, quad(P(a, r0, y1-rise), P(a, r1, y1-rise), P(b, r1, y1), P(b, r0, y1), [[0, 0], [2.9, 0], [2.9, 1.1], [0, .2]]).flatn((0, -1, 0)))
    s = np.linspace(0, k_, k_//2+1); a = np.array([an(q)+.35 for q in s]); y = s*rise; I_ = np.stack([np.sin(a)*(r0-.1), y, np.cos(a)*(r0-.1)], 1); O_ = np.stack([np.sin(a)*(r1+.15), y, np.cos(a)*(r1+.15)], 1); dn = np.array([0, -.3, 0]); cols.append(mesh_col('stairs', join([strip(I_, O_, (0, 1, 0)), strip(I_+dn, O_+dn, (0, -1, 0))])))
    e = an(k_)+.35; F = T((math.sin(e+.0)*(R0-.9), 0, math.cos(e+.0)*(R0-.9)), math.degrees(e))
    for k in range(1, 7): F = T(yaw=22.5*k*2+math.degrees(e)+20) @ T((0, 0, R0+.1)); bx(m, DKT, .1, 1.0, .1, (0, TH, 0), M=F)
    aa = np.linspace(e+.7, e+2*pi-.5, 24); m.add(DKT, tube(np.stack([np.sin(aa)*(R0+.1), np.full(24, TH+1.0), np.cos(aa)*(R0+.1)], 1), .045, 6)); [lampion(m, T((math.sin(an(q)+.35)*(R0-.25), rise*q+2.7, math.cos(an(q)+.35)*(R0-.25)))) for q in range(14, k_, 26)]
def hall_room(m, W, D, h, cols):
    M = T((0, .12, -D/2+1.6)); bx(m, 'harren_trim', 5.0, .3, 2.4, M=M); bcol(cols, 'step', (5., .3, 2.4), (0, .15, 0), M); bx(m, DKT, 1.0, .5, .8, (0, .3, -.3), M=M); bx(m, DKT, 1.0, 2.0, .16, (0, .3, -.72), M=M); bx(m, 'harren_cloth_red', .8, .06, .6, (0, .8, -.28), M=M); [bx(m, DKT, .12, .8, .8, (s*.5, .3, -.3), M=M) for s in (-1, 1)]
    for s in (-1, 1): Q = T((s*4.6, .12, .6), 90); table(m, Q, 4.6, 1.0, cols=cols); [bench(m, Q @ T((0, 0, q*.85)), 4.4, cols=cols) for q in (-1, 1)]; [candle(m, Q @ T((x, .76, 0)), .2) for x in (-1.4, 0, 1.4)]
    bx(m, 'harren_cloth_red', 1.6, .015, D-2.6, (0, .125, .9)); hearth(m, T((-W/2+.42, .12, -1.), 90), 2.6, h-.2, cols); [chandelier(m, T((x, h-.2, .4)), .9, .5) for x in (-4.6, 0, 4.6)]
    for s, c in ((-1, 'harren_cloth_red'), (1, 'harren_cloth_blue')): hanging(m, T((s*3.2, h-.35, -D/2+.40)), 1.2, 2.4, c)
def hall(m, cols):
    h, c = house(m.lv, seed=21, w=18.5, d=10, floors=2, fh=3.7, turn=True, dorm=2, jet=0, stone_up=True, base=S_, top=SL, rh=7.2, inn=hall_room, chim=1, flowers=0, sidew=.8, shut='harren_cloth_red'); m.parts += h.parts; cols is not None and cols.extend(c); M = T((0, 0, 5.05)); [hanging(m, M @ T((x, 7.1, 0)), 1.0, 3.0, 'harren_cloth_red') for x in (-7.2, 7.2)] if m.lv < 2 else None
def knights(m, cols): h, c = house(m.lv, seed=8, w=13, d=7.2, floors=2, fh=2.9, turn=True, dorm=3, jet=.35, top=SL, style=3, flowers=.2, rh=5.0); m.parts += h.parts; cols is not None and cols.extend(c)
def stable(m, cols):
    """Open shed against the wall, horses' stalls and hay. Front towards +z."""
    w, d = 11., 4.4; lv = m.lv; X, Z = np.meshgrid(np.linspace(-w/2-.4, w/2+.4, 8 if lv < 2 else 2), [-d/2, 0, d/2+.6]); Y = 4.3-(Z+d/2)*.27; m.add('harren_shingle', up_grid(X, Y+.12, Z, np.stack([X, -Z], 2))); m.add(PK, up_grid(X, Y, Z, np.stack([Z, X], 2), -1)); m.add(TI, strip(np.stack([X[-1], Y[-1]-.1, Z[-1]], 1), np.stack([X[-1], Y[-1]+.15, Z[-1]], 1), (0, 0, 1)))
    [m.add(TI, strip(np.stack([X[:, e], Y[:, e]-.1, Z[:, e]], 1), np.stack([X[:, e], Y[:, e]+.15, Z[:, e]], 1), (q, 0, 0))) for e, q in ((0, -1), (-1, 1))]
    for k in range(5): x = -w/2+.15+(w-.3)*k/4; bx(m, TI, .22, 3.1, .22, (x, 0, d/2-.2)); bcol(cols, 'post', (.24, 3.1, .24), (x, 1.55, d/2-.2)); bx(m, PK, .1, 1.35, d-1.0, (x, 0, -.3)); bcol(cols, 'stall', (.14, 1.4, d-1.), (x, .7, -.3))
    bx(m, TI, w, .22, .2, (0, 3.0, d/2-.2))
    if lv < 2: [m.add('harren_hay', lump(m, k), T((-w/2+1.5+(w-.3)*k/4, 0, -1.2), 50*k)) for k in range(4)]; [bx(m, PK, 1.9, .35, .5, (-w/2+1.5+(w-.3)*k/4, .7, -d/2+.45)) for k in range(4)]
def lump(m, k):
    v = ico(2 if m.lv == 0 else 1); f = 1+.35*(nfbm(v.v[:, 0]*3+k, v.v[:, 1]*3, v.v[:, 2]*3, 2, k)-.5); q = Mesh(v.v*f[:, None]*[.85, .7, .8], v.f); q.uv = np.stack([q.v[:, 0]+q.v[:, 1], q.v[:, 2]], 1).astype(np.float32); return q
if __name__ == '__main__':
    a = sys.argv[1:]
    for n, f in dict(castle_wall=curtain, castle_tower=great, castle_hall=hall, castle_knights=knights, castle_stable=stable, castle_keep=keep).items():
        if not a or n in a: out(n, f, rays=32, dist=3.2)
