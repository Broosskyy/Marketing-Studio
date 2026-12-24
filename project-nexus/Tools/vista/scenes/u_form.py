"""Universes made of form: Tangra (geometric), Setzland (laid from blocks), Schwungland (abstract and playful), Hallgrund (matter is sound)."""
from kin import *
def wanderer(seed=3, pose='idle', t=.4, col=None): return dressed('wanderer', pose, t, seed=seed, col=col)
SOFT_ = dict(zen=(.16, .34, .74), hor=(.8, .8, .82), glow=(.9, .55, .3))

# ---------------------------------------------------------------- 1 Tangra
def tangra_ground(s, size=6., n=70, seed=1, cols=((.95, .9, .8), (.93, .84, .7), (.9, .78, .64)), h=lambda x, z: 0*x, mt='chalk'):
    """Triangles as ground, each a plate of its own, every one a little higher or lower than the next."""
    rng = R(seed); a = size; k = a*3**.5/2; P = np.array([(-a/2, 0, -k/3), (a/2, 0, -k/3), (0, 0, 2*k/3)]); top = P*[.985, 1, .985]; m = cham(np.concatenate([top-[0, 3, 0], top]), .05); ids = [s.model(Model((mt, m.tint(c)))) for c in cols]; Ms = [[] for _ in cols]
    for i in range(-n, n):
        for j in range(-10, n):
            for q in (0, 1): x = (i+.5*(j % 2)+.5*q)*a; z = j*k+q*k/3; y = float(h(x, z)); Ms[int(rng.integers(len(cols)))].append(T((x, y+rng.choice([0, 0, 0, 0, .05, .11])*size/6, z), 180*q))
    [s.place(i, np.stack(M)) for i, M in zip(ids, Ms) if M]
@shot('u_tangra', 2560, 1280)
def f():
    """Evening in the valley of the bodies: everything that fits together holds together."""
    s = Scene(); kin_mats(); rng = R(4); hills = lambda x, z: 26*smooth(70, 260, np.abs(x-10))*(.35+.65*nfbm(x/90, z/90, 0, 3, 2))+30*smooth(330, 560, z); tangra_ground(s, 9, 54, 1, h=lambda x, z: np.round(hills(np.float64(x), np.float64(z))/2)*2)
    A, B, C_, D, K = (.93, .45, .3), (.14, .36, .42), (.96, .9, .78), (.93, .7, .32), (.2, .2, .24); m = Model(('chalk', cham(solid('dodeca', 62), .9).tint(A))); s.place(m, T((74, 36, 330), 20, 1, 14, 8)); [s.add('goldline', ring(74+6*q, .9, 120, 8), T((74, 40, 330), 30, 1, 70+8*q, 12)) for q in (0, 1)]
    towers = [(-46, 96, 6, 7, 58, B), (-60, 132, 4, 9, 84, C_), (-30, 158, 3, 10, 66, D), (-84, 176, 8, 11, 112, A), (30, 176, 5, 8, 46, C_), (-14, 236, 6, 12, 96, B), (138, 210, 4, 12, 74, D), (-128, 250, 3, 18, 128, C_), (180, 300, 6, 14, 96, B), (-190, 330, 5, 20, 150, D)]
    for x, z, n, r, h, c in towers:
        y = float(hills(np.float64(x), np.float64(z)))-3; cut = rng.uniform(.4, .7); M = T((x, y, z), rng.uniform(0, 90)); s.place(Model(('chalk', cham(prism(n, r, h*cut, r*.82), .25).tint(c)), ('goldline', cham(prism(n, r*.6, 1.2), .1).at(0, h*cut+.8, 0)), ('chalk', cham(prism(n, r*.82, h*(1-cut), r*.12 if n % 2 else r*.6, 180/n), .25).at(0, h*cut+3, 0).tint(C_ if c != C_ else B))), M); [s.place(Model(('dark_', box(.9, 1.5, .1, (0, 0, 0)))), M @ T((0, 0, 0), 360/n*j+180/n) @ T((0, h*cut*v, r*math.cos(pi/n)*(1-.18*v)+.02))) for j in range(n) for v in (.2, .32, .44, .56, .68, .8) if rng.random() < .5]
    for k, (x, y, z, r, kd, c) in enumerate(((-22, 40, 120, 7, 'octa', D), (18, 62, 210, 10, 'icosa', C_), (-70, 104, 220, 12, 'cube', B), (120, 96, 260, 9, 'octa', D), (36, 30, 120, 4.5, 'tetra', B), (-6, 88, 300, 14, 'octa', A))): s.place(Model(('chalk', cham(solid(kd, r), r*.03).tint(c))), T((x, y, z), k*37, 1, k*21, k*13))
    [s.place(Model((mt, cham(prism(n, 4.2, .16, None, 90/n), .03).at(M=T((0, 4.8, 0), 0, 1, 90))), ('goldline', cham(prism(4, .16, 2.2, None, 45), .02))), T((x, 0, z), a)) for mt, n, x, z, a in (('glassrose', 3, -8.6, 22, -28), ('glassblue', 6, -17.5, 33, -40), ('glassgold', 5, 12.5, 27, -20), ('glassmint', 4, 22.5, 40, -34))]
    s.place(kanter(0, 2.4), T((1.9, .1, 11.4), 205)); s.place(kanter(2, 1.0), T((3.4, .1, 10.3), 230)); s.place(kanter(1, 2.1), T((5.2, .1, 14.6), 220)); s.place(wanderer(3, 'talk', .3), T((-.2, .1, 10.6), 60)); [s.place(kanter(k % 3, 2+.3*(k % 2), ((A, B, C_), (B, D, C_), (D, B, A))[k % 3]), T((x, .1, z), a)) for k, (x, z, a) in enumerate(((-16, 48, 120), (-13, 50, 260), (14, 62, 190), (4, 74, 10), (-26, 74, 60)))]
    s.light(sunD=sun(-62, 15), sunC=(16, 10.4, 6.2), zen=(.1, .32, .66), hor=(.62, .74, .78), glow=(1.6, .8, .36), glowP=5, anti=(.42, .56, .72), c1=(3600, 4100, .3, 3000), c1b=(.0009, .3, 0, 2), cloudC=(1, .92, .86), fogD=.0011, fogY=0, fogH=70, fogC=(.97, .97, .98)); s.look((-1.2, 2.15, 1.6), (6, 17.5, 70), 52, .004, 10); s.post = dict(ev=.25, bloom=.05); return s

# ---------------------------------------------------------------- 2 Setzland
def blocktree(seed=0, h=9.):
    """Tree of laid plates on a post."""
    rng = R(seed); m = Model(); y = 0; [m.add('walnut', brick(.9, 1., .9, (0, k*1.02, 0), .05)) for k in range(int(h*.38))]; y = int(h*.38)*1.02; n = 5+seed % 3
    for k in range(n): w = (h*.52)*(1-.78*(k/(n-1))**1.3)*rng.uniform(.85, 1.1); hh = h*.62/n; c = [(.34, .5, .26), (.45, .58, .26), (.27, .44, .3), (.62, .62, .26)][int(rng.integers(4))]; q = 2 if w > 2 else 1; [m.add('glaze', brick(w/q-.05, hh-.05, w/q-.05, ((i-(q-1)/2)*w/q+rng.uniform(-.2, .2), y, (j-(q-1)/2)*w/q+rng.uniform(-.2, .2)), .05).tint(c)) for i in range(q) for j in range(q)]; y += hh
    return m.done()
def blockhouse(seed=0, w=7, d=6, f=2, col=(.78, .36, .2)):
    """House of laid woods with a roof of stepped glazed slabs."""
    rng = R(seed); m = Model(); y = 0; a, b = (('oakblock', 'maple'), ('maple', 'walnut'), ('walnut', 'maple'))[seed % 3]
    for r in range(f*3):
        for q in (-1, 1):
            off = (r % 2)*.6; [m.add(a if (r//3) % 2 == 0 else b, brick(1.18, .98, .8, (x, y, q*d/2), .04)) for x in np.arange(-w/2+off, w/2+.1, 1.2) if not (q == 1 and r % 3 == 1 and abs(abs(x)-w*.27) < .7) and not (q == 1 and r < 2 and abs(x) < .7)]; [m.add(a if (r//3) % 2 == 0 else b, brick(.8, .98, 1.18, (q*w/2, y, z), .04)) for z in np.arange(-d/2+.9-off, d/2-.3, 1.2)]
        y += 1.
    m.add('glowwarm', box(w-1.6, .1, d-1.6, (0, 1.5, 0))) if False else m.add('panelit', box(w-.8, f*3-.6, d-.9, (0, .3, 0))); n = int(d/1.6)+1
    for k in range(n): dd = d+1.6-k*(d+1)/n; m.add('glaze', brick(w+1.4-.0*k, .55, dd, (0, y+k*.57, 0), .06).tint(tuple(np.array(col)*(1-.05*(k % 2)))))
    m.add('walnut', brick(.8, 1.6, .8, (w*.25, y+n*.57-.6, -.4), .04)); return m.done()
@shot('u_setzland', 2560, 1280)
def f():
    """Laid, not grown: a whole country that somebody can take apart and put together again."""
    s = Scene(); kin_mats(); rng = R(7); N = 78
    H = lambda x, z: 1.5+5*smooth(8, 30, np.abs(x-6-9*np.sin(z/26)))*(.5+nfbm(x/22, z/22, 0, 3, 5))+34*smooth(40, 120, np.hypot(x+30, z-100)*0+np.abs(x-6))*nfbm(x/40, z/40, 0, 3, 8)**1.4+26*smooth(110, 170, z)*nfbm(x/30, z/30, 0, 3, 11); tops = [(.46, .56, .24), (.56, .62, .28), (.38, .5, .26), (.7, .66, .3)]; ids = {}
    def place(mt, w, h, col, M):
        k = (mt, w, h, col)
        if k not in ids: ids[k] = [s.model(Model((mt, brick(w-.04, h-.03, w-.04, (0, 0, 0), .05).tint(col)))), []]
        ids[k][1].append(M)
    I_, J_ = np.meshgrid(np.arange(-N-1, N+1)*2., 4+np.arange(-1, N+34)*2., indexing='ij'); HG = np.round(H(I_, J_)); FG = (nfbm(I_/20, J_/20, 0, 2, 3)*6).astype(int) % 4; hg = lambda x, z: HG[int(round(x/2))+N+1, int(round((z-4)/2))+1]
    for i in range(-N, N):
        for j in range(0, N+34):
            w = 2.; x, z = i*w, 4+j*w; y = float(hg(x, z)); river = abs(x-6-9*math.sin(z/26)) < 5.5; nb = min(float(hg(min(x+a, 2.*N-2), z+b)) for a, b in ((2, 0), (-2, 0), (0, -2)))
            if river: place('blockglass', 2., 1., (1, 1, 1), T((x, -1.+.06*rng.random(), z))); place('maple', 2., 1., (1, 1, 1), T((x, -2.4, z))); continue
            place('glaze', 2., 1., tops[int(rng.integers(4)) if rng.random() < .3 else FG[i+N+1, j+1]], T((x, y-1, z), 90*int(rng.integers(4))))
            for q in range(int(min(12, max(1, y-min(nb, y)+1)))): place(('oakblock', 'walnut', 'maple', 'oakblock')[int(y-q) % 4], 2., 1., (1, 1, 1), T((x, y-2-q, z), 90*int(rng.integers(2))))
    [s.place(i, np.stack(M)) for i, M in ids.values()]; Y = lambda x, z: float(np.round(H(np.float64(np.round(x/2)*2), np.float64(np.round((z-4)/2)*2+4)))); tr = [s.model(blocktree(k, 7+k*1.3)) for k in range(6)]
    for _ in range(330):
        x, z = rng.uniform(-120, 130), rng.uniform(22, 210)
        if abs(x-6-9*math.sin(z/26)) > 10 and nfbm(np.float64(x/25), np.float64(z/25), 0, 3, 14) > .5 and np.hypot(x+16, z-52) > 13: s.place(tr[int(rng.integers(6))], T((np.round(x/2)*2, Y(x, z), np.round(z/2)*2), 90*int(rng.integers(4)), rng.uniform(.8, 1.15)))
    for k, (x, z, a, w, f_, c) in enumerate(((-18, 40, 90, 7, 2, (.78, .34, .2)), (-26, 56, 90, 8, 3, (.18, .42, .46)), (-14, 60, 180, 7, 2, (.88, .68, .3)), (-24, 74, 180, 7, 2, (.78, .34, .2)), (26, 62, 270, 7, 2, (.18, .42, .46)), (30, 82, 270, 8, 3, (.78, .34, .2)))): s.place(blockhouse(k, w, 6, f_, c), T((x, Y(x, z)-.0, z), a))
    # the unfinished tower: half laid, half still in the air
    B = Model(); r = 0
    for lv in range(34): a0 = lv*.21; q = 13-lv*.13; k = int(2*pi*q/2.5); [B.add(('oakblock', 'maple', 'walnut')[(lv//4) % 3], brick(2.35, 1.95, 1.6, (0, 0, 0), .06), T((math.cos(a)*q, lv*2., math.sin(a)*q), 90-math.degrees(a))) for a in a0+np.arange(k)*2*pi/k if not (lv > 25 and (math.sin(a*1.5+lv*.4) > 1.2-.045*(lv-20)))]
    s.place(B, T((70, 14, 170))); [s.place(Model((('oakblock', 'maple', 'walnut')[k % 3], brick(2.35, 1.95, 1.6, (0, 0, 0), .06))), T((70+rng.normal(0, 13), 78+rng.uniform(0, 26), 170+rng.normal(0, 9)), rng.uniform(0, 360), 1, rng.normal(0, 12), rng.normal(0, 12))) for k in range(26)]
    yy = 2.; [s.place(Model(('oakblock' if k % 2 else 'maple', brick(1.95, .5, 2.95, (0, 0, 0), .05))), T((-6+k*2., 1.8+(1.1 if k > 1 else .55*k)*(1 if k < 9 else max(0, 1-.5*(k-8))), 19))) for k in range(0, 9)]; s.place(setzling(0, 1.75, True), T((-2.9, 2.9, 19.3), 200)); s.place(setzling(1, 1.5), T((-.6, 3.45, 18.6), 160)); s.place(Model(('glaze', brick(.9, .5, .5, (0, 0, 0), .03).tint((.88, .68, .3)))), T((10.3, 3.9, 19), 8, 1, 6)); s.place(setzling(4, 1.6), T((-5.6, 2.3, 13.4), 60)); s.place(wanderer(3, 'point', .5), T((-3.9, Y(-3.9, 13), 13.), 38)); [s.place(setzling(k+5, 1.7), T((x, Y(x, z), z), a)) for k, (x, z, a) in enumerate(((-14, 34, 100), (-12.4, 48, 200), (20, 46, 260)))]
    s.light(sunD=sun(-58, 34), sunC=(13, 11, 8), **SOFT_, **cumulus(.42, 800, 1800, 1500), fogD=.0007, fogY=0, fogH=60); s.look((-7.6, 5.7, 3.2), (6.5, 8.6, 46), 54, .006, 14); s.post = dict(ev=.0); return s

# ---------------------------------------------------------------- 3 Schwungland
@shot('u_schwungland', 2560, 1280)
def f():
    """Nothing here loses its swing. Whoever rolls, rolls on; whoever falls, comes back up."""
    s = Scene(); kin_mats(); rng = R(5); C1, C2, C3, C4, C5 = (.94, .4, .32), (.98, .93, .84), (.12, .25, .46), (.45, .78, .68), (.97, .75, .3); cen = [(-34, 62, 20, 26), (38, 84, 26, 34), (-70, 140, 38, 44), (16, 170, 34, 40), (96, 170, 46, 48), (-10, 270, 60, 70), (-150, 230, 60, 60), (150, 300, 80, 80)]
    H = lambda x, z: sum(h*np.exp(-((x-a)**2+(z-b)**2)/(r*r)) for a, b, h, r in cen)+1.2*np.sin(x/9+np.sin(z/13))*smooth(14, 40, z); x, z = np.meshgrid(np.linspace(-1, 1, 760)**3*150+np.linspace(-1, 1, 760)*170, 2+np.linspace(0, 1, 640)**1.8*430); y = H(x, z); g = grid_mesh(x, y, z); pal = [np.array(c, np.float32)**2.2 for c in (C4, C2, C4, C5, C1, C2, C3)]; k = np.floor(np.maximum(y+1.2, 0)/3.4+.18*np.sin(x/7)*0).astype(int).reshape(-1); c = np.stack(pal)[np.where(y.reshape(-1) < 2.2, 0, 1+(k % 6))]; g.c[:, :3] = c; s.add('felt', g)
    def track(P, r=1.5, wall_=.16, col=C2, n=300):
        """Half pipe along a curve, lacquered, open to the sky."""
        P = curve(P, 40) if len(P) < 40 else np.asarray(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); side = np.cross((0, 1, 0), d); side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6); up = np.cross(d, side); a = np.linspace(-1.75, 1.75, 17)
        for rr, cc in ((r, col), (r+wall_, C1)): Q = P[:, None]+side[:, None]*np.sin(a)[None, :, None]*rr-up[:, None]*np.cos(a)[None, :, None]*rr; s.add('lacquer', grid_mesh(Q[..., 0], Q[..., 1], Q[..., 2]).tint(cc))
        for q in (-1.75, 1.75): s.add('goldline', tube(P+side*math.sin(q)*(r+wall_/2)-up*math.cos(q)*(r+wall_/2), .12, 8))
        return P, up
    a = np.linspace(0, 2*pi*2.2, 150); tr = np.concatenate([curve([(-66, 48, 150), (-52, 40, 120), (-30, 27, 92)], 24), np.stack([-6+24*np.cos(a+2.4)*(1-.0*a), 27.5-1.35*a, 76+24*np.sin(a+2.4)], 1), curve([(-9.3, 8.6, 99), (2, 5.8, 88), (9, 4.4, 62), (4, 3.2, 40), (-4, 2.9, 30), (-13, 3.4, 22)], 24)[24:]]); P, up = track(tr, 2.1)
    b = np.linspace(0, 2*pi, 90); L_ = np.stack([52+0*b+8*b/pi, 40+15*(1-np.cos(b)), 112+15*np.sin(b)], 1); track(np.concatenate([curve([(110, 66, 176), (80, 50, 140), (56, 41, 100)], 20), L_, curve([(68, 40, 112), (64, 36, 130), (40, 34, 150)], 20)]), 2.6, .2, C4)
    [s.add('goldline', tube([(p[0], p[1]-2.1, p[2]), (p[0], float(H(p[0], p[2]))-1, p[2])], .16, 8)) for p in P[8::16]]
    for k, (x_, z_, r) in enumerate(((22, 34, 5.2), (-22, 46, 3.6), (46, 58, 7.5), (-52, 88, 8.), (70, 118, 11), (-104, 160, 14), (36, 190, 12))): s.place(bands(r, STRIPES[k % 4], 9), T((x_, float(H(x_, z_))+r*.93, z_), k*40, 1, 30+k*17, k*23))
    for k in (40, 90, 150, 196): s.place(bands(1.75, STRIPES[(k//40) % 4], 7), T(P[k]+up[k]*-.3, k*31, 1, k*7))
    tree = [s.model(Model(('goldline', tube([(0, 0, 0), (0, 3, 0)], .13, 8)), *[('felt', ball(1.5-.32*j, 3, (0, 3.6+1.75*j-.12*j*j, 0)).tint((C4, C1, C5, C3)[(j+q) % 4])) for j in range(4)])) for q in range(4)]
    for _ in range(170):
        x_, z_ = rng.uniform(-130, 150), rng.uniform(34, 280); y_ = float(H(x_, z_))
        if np.min(np.hypot(tr[:, 0]-x_, tr[:, 2]-z_)) > 5.5 and abs(x_-1) > 5+z_*.02: s.place(tree[int(rng.integers(4))], T((x_, y_-.1, z_), 0, rng.uniform(.7, 1.5)))
    [s.place(Model(('goldline', tube([(0, 0, 0), (0, 4.4, 0), (1.1, 5.2, 0), (2, 4.6, 0)], .09, 8)), ('goldline', lathe([(.05, .1), (.35, 0), (.45, -.5), (.75, -.8), (.68, -.8), (.4, -.45)], 28).at(2, 4.5, 0))), T((x_, float(H(x_, z_)), z_), a_)) for x_, z_, a_ in ((10.5, 23, 200), (-14, 33, 20), (17, 46, 160))]
    s.place(kuller(0, 1.25, 12), T((2.4, float(H(2.4, 12.4)), 12.4), 200)); s.place(kuller(1, .8, -8), T((4.4, float(H(4.4, 11.2)), 11.2), 230)); s.place(kuller(2, 1.0, 16), T((5.6, float(H(5.6, 14.6)), 14.6), 215)); s.place(kuller(3, .7), T((-3.6, float(H(-3.6, 15.4)), 15.4), 160)); s.place(wanderer(3, 'run', .3), T((-.4, float(H(-.4, 11)), 11.), 40)); [s.place(kuller(k, 1+.2*(k % 3), 14), T((x_, float(H(x_, z_)), z_), a_)) for k, (x_, z_, a_) in enumerate(((12, 40, 200), (14.5, 44, 190), (-18, 60, 120)))]
    s.light(sunD=sun(-48, 38), sunC=(13.5, 11.8, 9), zen=(.16, .42, .8), hor=(.84, .86, .84), glow=(.8, .5, .3), **cumulus(.36, 700, 1500, 900), fogD=.0006, fogY=0, fogH=60); s.look((-1.6, 3.4, 1.), (3.4, 11.4, 50), 54, .004, 12); s.post = dict(ev=.28, sat=1.05); return s

# ---------------------------------------------------------------- 12 Hallgrund
@shot('u_hallgrund', 2560, 1280)
def f():
    """Matter is sound: the bell has been struck, and the land is still standing as long as the tone lasts."""
    s = Scene(); kin_mats(); mat('porceland', 'flat', 'f4efe6', 'd9d4cc', k=(.7,), scale=.12, rough=.32, spec=.9, bump=.12, trans=.1); src = [(8, 78, 9.5, 5.2, 0), (-74, 130, 7, 6.4, 1.2), (92, 170, 12, 8., .4), (-20, 270, 16, 9.5, 2.)]
    def H(x, z):
        y = 0*x-3.2
        far = smooth(84, 150, np.hypot(x-8, z-78))   # near the bell only its own rings, so that the steps follow the net without teeth
        for k_, (a, b, h, w, ph) in enumerate(src): r = np.hypot(x-a, z-b); y = y+(1 if k_ == 0 else far)*h*np.exp(-r/46)*(1.1+np.cos(r/w*2*pi*.5+ph))
        return y
    r_, a_ = np.meshgrid(np.concatenate([np.linspace(.05, 96, 660), 96+np.linspace(0, 1, 260)[1:]**1.8*420]), np.linspace(-pi, pi, 1300)); x, z = 8+np.sin(a_)*r_, 78+np.cos(a_)*r_;   # rings around the bell: the steps run along the rows of the net
    y = H(x, z); st = 1.; f_ = y/st; yy = (np.floor(f_)+smooth(.0, .42, f_-np.floor(f_)))*st; g = grid_mesh(x, yy, z); g = g if g.n[:, 1].mean() > 0 else Mesh(g.v, g.f[:, ::-1], None, g.uv, g.c); e = f_-np.floor(f_); lay = np.floor(f_); c = np.ones((x.size, 3), np.float32); gold = ((lay % 5) == 2).reshape(-1); c[gold] = np.array([.86, .62, .26]); ind = ((lay % 5) == 0).reshape(-1); c[ind] = np.array([.2, .27, .5]); g.c[:, :3] = c; s.add('porceland', g)
    mat('blackwater', 'water', '0a0e1c', k=(.4, .0)); s.add('blackwater', sheet(-1.4, (0, 200), 2600, 200)); s.light(watOn=1, watY=-1.4, waveA=.012, waveS=1.4, watA=(.6, .4, .25), watS=(.004, .008, .02))
    Yb = float(H(8., 78.)); s.place(Model(('brasskin', lathe([(.4, 15.4), (2.6, 15.), (4.6, 13.2), (5.6, 9.6), (6.6, 5), (8.6, 1.6), (10.2, .3), (9.8, 0), (9.1, .5), (7.8, 2)], 96)), ('goldline', ring(6.75, .22, 90, 8).at(M=T((0, 5, 0), 0, 1, 90))), ('goldline', ring(5.75, .2, 90, 8).at(M=T((0, 9.6, 0), 0, 1, 90))), ('goldline', ring(1.6, .4, 40, 10).at(0, 16.6, 0)), ('darkiron', ball(1.6, 3, (0, -1.2, 0))), ('darkiron', tube([(0, 0, 0), (0, 10, 0)], .3, 8))), T((8, Yb+3.2, 78), 0, 1, 0, 7)); ar = curve([(8+q*13, Yb+h_, 78) for q, h_ in ((-1.05, -3), (-.98, 7), (-.76, 16.5), (-.36, 22.6), (0, 24.2), (.36, 22.6), (.76, 16.5), (.98, 7), (1.05, -3))], 10); s.add('porcelain', tube(ar, .62+.6*np.abs(np.linspace(-1, 1, len(ar)))**2, 16)); s.add('goldline', tube([(8, Yb+24, 78), (8, Yb+20.6, 78)], .28, 10))
    rng = R(3)
    for k in range(9): # houses that grew where voices meet: stacks of rings
        a, b = ((-22, 52), (-30, 66), (32, 58), (40, 84), (-10, 104), (-52, 100), (60, 120), (22, 118), (-36, 134))[k]; h = rng.uniform(8, 19); yb = float(H(float(a), float(b))); m = Model(); n = int(h/.42); t = np.linspace(0, 1, n); w = (2.6+1.7*np.sin(t*pi*rng.uniform(1.6, 2.8)+k))*(1-t**4*.7)
        for j in range(n): m.add('porcelain' if j % 9 != 4 else 'goldline', lathe([(w[j]*.7, .16), (w[j], .13), (w[j]*1.02, .05), (w[j]*.99, 0), (w[j]*.7, 0)], 48).at(0, j*.42, 0))
        m.add('glowwarm', cyl(.5, h*.86, 16, at=(0, .2, 0))); s.place(m, T((a, yb-.5, b)))
    Y = lambda x, z: float((np.floor(H(np.float64(x), np.float64(z))/st)+1)*st); s.place(hallwesen(0, 2.4), T((2.6, Y(2.6, 15.6), 15.6), 250)); s.place(hallwesen(1, 1.6), T((4.1, Y(4.1, 15.2), 15.2), 260)); s.place(hallwesen(2, 2.7), T((-5.6, Y(-5.6, 17), 17), 130)); s.place(dressed('monk', 'talk', .4, seed=3, col=(.62, .2, .14)), T((1., Y(1., 15.8), 15.8), 75))
    s.light(sunD=sun(66, 12), sunC=(12, 7.6, 4.6), zen=(.08, .13, .36), hor=(.72, .6, .66), glow=(1.3, .66, .36), glowP=4, anti=(.34, .34, .6), c1=(3600, 4100, .32, 3000), c1b=(.0009, .3, 0, 2), cloudC=(1, .86, .86), fogD=.0016, fogY=-1, fogH=14, fogC=(.95, .96, .99)); s.look((-1.2, float(H(2.6, 15.6))+3.9, 3.2), (4.6, 7.6, 60), 54, .004, 13); s.post = dict(ev=.05, bloom=.07); return s
