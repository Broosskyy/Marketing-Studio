"""Ebbstadt: city that belongs to the land for six hours and to the sea for six. Region 9."""
from post import *
def mats():
    basics(); town_mats(); folk_mats(); mat('pearl', 'plaster', 'ece3d2', 'c4b69e', '93a085', k=(.6, .33), scale=.7, bump=1.3, rough=.7, spec=.6); mat('pearlbrick', 'brick', 'd9cdb8', 'a99b84', '7d8f78', k=(1.1, .5, .8, .28), bump=1.4, rough=.75, spec=.5); mat('seablue', 'mosaic', '1f6f8c', '2f9a96', 'e8dcc0', k=(.42,), rough=.18, spec=1.2); mat('seagold', 'mosaic', '2a8a8e', '1f5f86', 'd9a640', k=(.5,), rough=.16, spec=1.3); mat('wetsand', 'sand', 'c0a67e', 'a08864', '8a7d6a', k=(7, .7, 1.1, .3), scale=1, bump=1.2, rough=.32, spec=1.1); mat('seabed', 'sand', 'd8c69c', 'b8a47c', '9a8d78', k=(5, .5, 1.4, .3), scale=1, bump=1.4, rough=.8, spec=.4); mat('algae', 'flat', '4f8a3a', '2c5a34', k=(1,), scale=3, trans=.4, rough=.3, spec=.9); mat('kelp', 'flat', '8a9434', '5a6e2a', k=(1,), scale=1.5, trans=.5, rough=.3, spec=.8)
    mat('coralred', 'flat', 'd85a4a', 'f08a6a', k=(1,), scale=9, rough=.8, trans=.1, bump=1); mat('coralviolet', 'flat', '8a5aa8', 'b88ad0', k=(1,), scale=9, rough=.8, trans=.1, bump=1); mat('coralgold', 'flat', 'e0a840', 'f0d080', k=(1,), scale=9, rough=.8, trans=.1, bump=1); mat('shell', 'flat', 'f2e4d8', 'd8b8a8', k=(1,), scale=5, rough=.3, spec=1.2); mat('fishgold', 'flat', 'f0a030', 'f8d070', k=(1,), scale=8, rough=.3, spec=1.4); mat('fishblue', 'flat', '3a7ad0', '8ad0f0', k=(1,), scale=8, rough=.3, spec=1.4); mat('fishsilver', 'metal', 'd8e4ea', 'a0b4c0', k=(.2, 0), rough=.25); mat('pearllamp', 'flat', 'ffffff', e='a8fff0', power=9, light=True, bump=0)
@cached
def arcade(n=6, w=3.2, h=5.4, seed=0, top=True, broken=.0, mt='pearlbrick'):
    rng = R(seed); m = Model()
    for k in range(n+1): m.put(column(3.6, .3, 'pearl', False, 20), T((k*w-n*w/2, 0, 0)))
    for k in range(n):
        if rng.random() < broken: continue
        x = (k+.5)*w-n*w/2; a = np.linspace(0, pi, 15); r = w/2-.3; P = [(x-w/2, 3.6), (x-w/2, h), (x+w/2, h), (x+w/2, 3.6), (x+r, 3.6)]+[(x+math.cos(q)*r, 3.6+math.sin(q)*r*.86) for q in a[1:-1]]+[(x-r, 3.6)]; m.add(mt, plate(P, .7)); top and m.add('pearl', box(w, .3, 1.1, (x, h, 0), .04)); top and m.add('seablue', box(w, .5, .06, (x, h-.62, .37)))
    return m.done()
@cached
def palace(seed=0, w=14, fl=2, dome_=4.6, mt='seablue'):
    """Domed hall with arcades around it."""
    m = Model(('pearl', box(w+3, .7, w+3, (0, 0, 0), .1)), ('pearl', box(w+4.4, .35, w+4.4, (0, 0, 0), .1))); y = .7
    for f in range(fl):
        q = w*(1-.24*f); n = max(3, int(q/3.1)); m.add('pearlbrick', box(q-2.6, 5.7, q-2.6, (0, y, 0)))
        for a in range(4): m.put(arcade(n, q/n, 5.4, seed+a), T((0, y, 0), a*90) @ T((0, 0, q/2))); [m.add('pane', plate([(-.6, 0), (-.6, 2.1), (0, 2.9), (.6, 2.1), (.6, 0)], .08), T((0, y+.2, 0), a*90) @ T((x, 0, q/2-1.28))) for x in np.linspace(-q/2+1.8, q/2-1.8, n)]
        m.add('pearl', box(q+.8, .28, q+.8, (0, y+5.7, 0), .06)); y += 5.95
    d = dome(dome_, 1.12, mt, 2.2, 56, 8); m.put(d, T((0, y, 0))); s_ = w*(1-.24*(fl-1))/2-1.; [m.put(dome(1.15, 1.3, 'seagold' if mt == 'seablue' else 'seablue', 1.6, 24), T((q*s_, y, r*s_))) for q in (-1, 1) for r in (-1, 1)]; return m.done()
@cached
def minaret(h=24, r=1.5, seed=0): m = Model(('pearl', lathe([(r*1.7, 0), (r*1.6, 1.2), (r*1.1, 2.2), (r*.92, h*.6), (r*1.35, h*.63), (r*1.35, h*.66), (r*.78, h*.66), (r*.7, h*.9), (r*1.05, h*.92), (r*1.05, h*.94)], 28)), ('seablue', lathe([(r*1.02, h*.3), (r*.99, h*.36)], 28))); [m.put(column(h*.0+2.6, .09, 'pearl', False, 10), T((math.cos(a)*r*.8, h*.94, math.sin(a)*r*.8))) for a in np.linspace(0, 2*pi, 9)[:-1]]; m.put(dome(r*1.02, 1.5, 'seagold', 0, 28), T((0, h*.94+2.6, 0))); return m.done()
@cached
def coral(seed=0, h=1., kind='coralred', n=9):
    rng = R(seed); P = np.zeros((n, 5, 3)); a = rng.random(n)*6.28; q = rng.uniform(.1, .45, n)*h; u = np.linspace(0, 1, 5); P[..., 0] = np.cos(a)[:, None]*q[:, None]*u; P[..., 2] = np.sin(a)[:, None]*q[:, None]*u; P[..., 1] = u*h*rng.uniform(.5, 1, n)[:, None]-.05; R_ = np.linspace(.055, .03, 5)[None]*h*np.ones((n, 1)); B, RB, _ = children(rng, P, R_, 5, .3, 1, 46, .5, lambda t: 1.1-.3*t, 4, .5, .15, .8, .012*h); C, RC, _ = children(rng, B, RB, 3, .3, 1, 42, .5, lambda t: 1.1-.3*t, 3, .4, .15, .85, .01*h); return Model((kind, stems(P, R_, 7)), (kind, stems(B, RB, 6)), (kind, stems(C, np.maximum(RC, .011*h), 5))).done()
@cached
def weed(seed=0, h=5., n=16, mt='kelp', sway=.5):
    rng = R(seed); V = Model(); 
    for k in range(n): x, z = rng.normal(0, .3, 2); hh = h*rng.uniform(.5, 1.1); t = np.linspace(0, 1, 16); w = .09*np.sin(t*pi*.93+.12)*(1+.25*np.sin(t*40)); cx = x+sway*h*.16*np.sin(t*4+seed+k*.3)*t; cz = z+sway*h*.1*np.cos(t*3.3+k)*t; a = rng.random()*pi+t*2; V.add(mt, grid_mesh(cx[:, None]+np.cos(a)[:, None]*w[:, None]*[-1, 1], np.repeat(t[:, None]*hh, 2, 1), cz[:, None]+np.sin(a)[:, None]*w[:, None]*[-1, 1]))
    return V.done()
def fishm(mt='fishgold', L=.3): t = np.linspace(0, 1, 12); a = np.linspace(0, 2*pi, 11); w = np.sin(t**.8*pi)**.8*.026+.003; hh = np.sin(t**.75*pi)**.85*.058+.008; return Model((mt, grid_mesh(np.cos(a)[None]*w[:, None]*L/.3, np.sin(a)[None]*hh[:, None]*L/.3, (.5-t)[:, None]*L+0*a[None])), (mt, Mesh(np.array([(0, 0, -.44), (0, .2, -.74), (0, 0, -.6), (0, -.2, -.74)])*L, [[0, 1, 2], [0, 2, 3], [2, 1, 0], [3, 2, 0]])), (mt, Mesh(np.array([(0, .16, .15), (0, .3, -.1), (0, .13, -.2)])*L, [[0, 1, 2], [2, 1, 0]]))).done()
@shot('ebbstadt_weit', 2560, 1280)
def weit():
    s = Scene(); mats(); rng = R(8); h = lambda x, z: -.16+.42*(nfbm(x/34, z/16, 0, 4, 3)-.5)+.1*(nfbm(x/5, z/3, 0, 3, 5)-.5)+2.*smooth(6, 0, np.abs(x+2.5*np.sin(z/18)-1))*0+9*smooth(260, 420, np.abs(x))*nfbm(x/90, z/90, 0, 3, 2); L = Land(h, None); x = L.mesh((0, 50), 900, 700, 2.4, .03); x.c[:] = 1; s.add('wetsand', x); s.add('water', sheet(-.17, (0, 100), 2600, 240, L, .0)); s.light(watOn=1, watY=-.17, waveA=.006, waveS=1.2, watA=(.3, .06, .05), watS=(.012, .05, .05))
    way = curve([(-1.5, -6), (0, 10), (5, 30), (2, 56), (9, 84), (12, 112)], 12); d = np.gradient(way, axis=0)
    for k in range(0, len(way)-1): a = math.degrees(math.atan2(d[k, 0], d[k, 1])); [s.add('pearl', box(1.05, .26, .92, (q*1.06, -.06, 0), .05), T((way[k, 0], .03*rng.random(), way[k, 1]), a+rng.normal(0, 3))) for q in (-1, 0, 1)]
    P = [s.model(palace(1, 17, 3, 5.2)), s.model(palace(2, 12, 2, 4., 'seagold')), s.model(palace(3, 9.5, 1, 3.4)), s.model(palace(4, 11, 2, 3.4, 'seagold'))]; M_ = [s.model(minaret(27+6*k, 1.6, k)) for k in range(2)]; A = [s.model(arcade(7, 3.2, 5.4, k, broken=.18*k)) for k in range(3)]
    for m, x, z, a, q in ((0, 13, 132, 8, 1.45), (1, -21, 92, 20, 1.1), (2, 28, 74, -16, 1.1), (3, -38, 128, 30, 1.2), (1, 52, 118, -20, 1.25), (2, -13, 62, 14, .9), (3, 78, 168, 0, 1.4), (1, -72, 176, 24, 1.4), (0, -22, 214, 10, 1.3), (2, 42, 214, -8, 1.5), (3, 20, 98, 4, .8), (2, -56, 92, 40, 1.)): s.place(P[m], T((x, -.4, z), a, q))
    for m, x, z, q in ((0, -4, 112, 1.), (1, 33, 124, 1.1), (0, -32, 102, .9), (1, 58, 150, 1.2), (0, -58, 150, 1.15), (1, 4, 190, 1.25), (0, 90, 130, .9)): s.place(M_[m], T((x, -.4, z), 0, q))
    for m, x, z, a in ((0, -12.5, 34, 78), (1, -9.5, 58-3, 82), (2, 16.5, 40, 96), (1, 19, 62, 100), (2, -26, 50, 40), (0, 38, 52, -30)): s.place(A[m], T((x, -.35, z), a))
    s.place(statue_(9.5), T((-6.6, -.5, 24), 160)); w1 = [s.model(weed(k, 1.1, 22, 'algae', .1)) for k in range(3)]; co = [s.model(coral(k, .5, c)) for k, c in enumerate(('coralred', 'coralviolet', 'coralgold'))]; sh = s.model(Model(('shell', lathe([(.001, .2), (.09, .17), (.16, .08), (.19, 0)], 12))))
    q = [T((x, -.2, z), rng.random()*360, rng.uniform(.5, 1.3)) for x, z in zip(rng.uniform(-24, 28, 200), rng.uniform(5, 60, 200)) if segd(np.array(x), np.array(z), way[::8])[0] > 2.6]; place_mix(s, co, q[:110], .1, 2); place_mix(s, [sh], [T((x, float(h(np.array(x), np.array(z))), z), rng.random()*360, rng.uniform(.25, .9)) for x, z in zip(rng.uniform(-14, 16, 160), rng.uniform(3, 40, 160))], .15, 3)
    st = [s.model(Model(('mossrock_', rock(3, k, (1, .6, 1.1))))) for k in range(2)] if 'mossrock_' in MATS else []; b = [s.model(rowboat(4.4, c, False)) for c in ((.45, .85, 1.), (1.3, .6, .4))]; s.place(b[0], T((6.8, .05, 16), 40, 1, 0, 16)); s.place(b[1], T((-10.5, .05, 19), -60, 1, 0, -14)); s.place(b[0], T((14, .05, 47), 80, 1, 0, 12))
    s.place(dressed('wanderer', 'walk', .12, seed=0), T((-.9, .21, 6.4), 8)); s.place(dressed('villager', 'crouch', .3, seed=1, col=(.2, .45, .5)), T((3.7, .0, 9.2), 230)); s.place(basket((.95, .85, .75), 1, .28), T((4.2, .0, 8.6))); s.place(dressed('villager', 'walk', .5, seed=6), T((4.2, .2, 27), 190)); birds(s, (8, 9, 44), 16, 13, 1.3, (.97, .96, .95), 5, 110)
    s.light(sunD=sun(-68, 11), sunC=(12.5, 7.6, 4.6), zen=(.14, .3, .62), hor=(.95, .72, .62), glow=(1.7, .8, .4), glowP=3, glowH=4, anti=(.6, .5, .7), c1=(2600, 3000, .47, 2300), c1b=(.0012, .3, 0, 3.4), cloudC=(1, .95, .95), cAmbLo=(.5, .4, .5), cAmbHi=(.6, .55, .75), fogD=.0011, fogY=0, fogH=26, fogC=(.98, .97, .97), fogN=.6, fogS=50); s.look((-3.2, 2.7, -1.5), (3.2, 8.4, 60), 48); s.post = dict(ev=.0); return s
def statue_(h=9):
    """Sea woman holding a bowl, half sunk."""
    m = Model()
    for n, x in dressed('monk', 'cheer', .4, seed=1).parts: x = x.at(0, 0, 0); x.c = np.ones_like(x.c); m.add('pearl', x)
    o = Model().put(m, T((0, .85, 0))); o.add('pearl', box(1.3, .85, 1.3, (0, 0, 0), .05)); o.add('seablue', box(1.32, .25, 1.32, (0, .3, 0))); return Model().put(o, T(s=h/1.8*.8)).done()

@shot('ebbstadt_nah', 2560, 1440)
def nah():
    """The same street at high tide, seen under water."""
    s = Scene(); mats(); rng = R(9); h = lambda x, z: -.05+.35*(nfbm(x/8, z/8, 0, 4, 3)-.5)+.9*smooth(7, 13, np.abs(x)); L = Land(h, None); x = L.mesh((0, 20), 160, 420, 2., .06); x.c[:] = 1; s.add('seabed', x); W = 11.5; s.add('water', sheet(W, (0, 30), 300, 120)); s.light(watOn=1, watY=W, waveA=.12, waveS=5, watA=(.11, .032, .015), watS=(.003, .013, .024), caus=1.1, causS=.5)
    for k in range(26): a = 6*math.sin(k*3.1); [s.add('pearl', box(1.05, .26, .92, (q*1.08+.6*math.sin(k/4), -.02, k*1.02), .05), T((0, 0, 0), 0)) for q in (-1, 0, 1)]
    A = [s.model(arcade(6, 3.2, 5.4, k, broken=.17*k)) for k in range(2)]; s.place(A[0], T((-5.6, 0, 11), 90)); s.place(A[1], T((6.2, 0, 13), 90)); s.place(A[1], T((-6.6, 0, 32), 90)); s.place(A[0], T((7.2, 0, 34), 90)); P = [s.model(palace(2, 12, 1, 4., 'seagold')), s.model(palace(3, 9.5, 1, 3.4))]; s.place(P[0], T((1.6, -.3, 46), 4)); s.place(P[1], T((-17, -.3, 21), 80)); s.place(P[1], T((18.5, -.3, 24), 80)); s.place(statue_(6.4), T((-2.7, -.2, 15.5), 160)); s.place(minaret(27, 1.6, 0), T((-9, -.3, 44)))
    k3 = ('coralred', 'coralviolet', 'coralgold'); co = [s.model(coral(k, .5+.45*(k % 3), k3[k % 3], 9+k)) for k in range(6)]; M = []
    for _ in range(300):
        x, z = rng.uniform(-13, 13), rng.uniform(2.4, 40)
        if abs(x-.6*math.sin(z/4)) > 2.3 and nfbm(np.array(x/3), np.array(z/3), 0, 2, 4) > .47: M.append(T((x, float(h(np.array(x), np.array(z)))-.04, z), rng.random()*360, rng.uniform(.5, 1.35)))
    place_mix(s, co, M, .12, 2); kp = [s.model(weed(k, 6.5+1.5*k, 15)) for k in range(3)]; g = [s.model(weed(9+k, .7, 30, 'algae')) for k in range(3)]; [s.place(kp[k % 3], T((x, -.1, z), k*40, q)) for k, (x, z, q) in enumerate(((-4.3, 6.4, .7), (5.0, 8.4, .8), (-8, 9, 1), (9.5, 12, 1.1), (-4.6, 20, 1), (5.2, 22, 1), (9, 19, 1.1), (-10, 27, 1.1), (4.8, 31, 1), (-4, 34, 1)))]; place_mix(s, g, [T((x, -.05, z), rng.random()*360, rng.uniform(.5, 1.3)) for x, z in zip(rng.uniform(-12, 12, 260), rng.uniform(2, 38, 260)) if abs(x-.6*math.sin(z/4)) > 1.9], .15, 3)
    for mt, c, n, sp, a, L_ in (('fishgold', (2.7, 2.6, 7.6), 46, (1.3, .8, 1.5), 250, .24), ('fishblue', (-2.2, 3.4, 11), 60, (1.7, .9, 2.), 70, .22), ('fishsilver', (1.4, 5.6, 19), 150, (4.5, 1.2, 4), 100, .34), ('fishgold', (-3.6, 1.2, 5.6), 12, (.6, .4, .6), 40, .2)): f = s.model(fishm(mt, L_)); s.place(f, np.stack([T(np.array(c)+rng.normal(0, .55, 3)*sp, a+rng.normal(0, 13), rng.uniform(.75, 1.25), rng.normal(0, 7)) for _ in range(n)]))
    m, F = person('juno', 'fly', .3, None, 0, None, None, None, bones=True); m2 = Model().put(m); s.place(m2, T((.75, 1.9, 5.6), -62)); m, F = person('base_f2', 'hover', .4, None, 0, [], 'bun', None, bones=True); m3 = Model().put(m).put(skirt(F, .1, (.15, .5, .5), .15, .13, 9, 1)); s.place(m3, T((-.5, 1.2, 8.4), 130)); lam = Model(('pearl', lathe([(.3, 0), (.16, .2), (.1, 1.6), (.2, 1.75)], 12)), ('pearllamp', ball(.2, 2, (0, 1.95, 0)))); [s.place(lam, T((x, 0, z))) for x, z in ((-2.9, 9), (3.2, 12), (-3.1, 21), (3.4, 25))]
    b = np.stack([rng.normal(1.1, .16, 40), 2.5+rng.random(40)*6.5, rng.normal(6.5, .2, 40)], 1); s.add('shell', many(ball(1, 1), [T(p, 0, rng.uniform(.012, .04)) for p in b]))
    s.light(sunD=sun(18, 58), sunC=(26, 24, 20), zen=(.2, .42, .8), hor=(.7, .82, .95), skyK=4.5, bounces=7, clampV=6); mark(s, T((2.6, -.1, 5.2), 205)); s.look((.35, 1.65, -.2), (.15, 3.0, 14), 58, .006, 7); s.post = dict(ev=-.1, bloom=.07, denoise=1); return s
