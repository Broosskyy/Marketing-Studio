"""Hohenklang: monastery of the wind on stone pillars above the sea of clouds. Region 4."""
from post import *
def mats():
    basics(); town_mats(); folk_mats(); mat('karst', 'rock', '9b9184', '6d6459', '5f7238', k=(.6, .55, .5, 1.1), scale=.09, bump=1.7, rough=.92, spec=.3); mat('redwood', 'wood', '8a3324', '5e2119', '6b4a30', k=(.3, .01, .1), bump=.8, rough=.55, spec=.6); mat('whitewall', 'plaster', 'f1e9da', 'd3c6ac', 'a89878', k=(.4, .15), scale=.8, rough=.9); mat('glaze', 'tiles', '2f6f78', '22505a', '7d8a4a', k=(.26, .3, .2, 1), bump=1.8, rough=.32, spec=1.2); mat('glazegold', 'tiles', 'c8912e', '94661e', '7d7a3a', k=(.26, .3, .22, 1), bump=1.8, rough=.35, spec=1.2)
    mat('bronze', 'metal', '9c6b38', '4d6a58', k=(.45, 0), rough=.38, scale=2, bump=.6); mat('flagstone', 'brick', 'a89c88', '84786a', '6c6254', k=(1.1, 1.1, .5, 0), bump=.8, rough=.8, spec=.5); mat('paperlit', 'flat', 'fff0d0', e='ffa24a', power=2.4, light=True, bump=0); mat('paperred', 'flat', 'ffd0b0', e='ff6a38', power=4, light=True, bump=0); mat('pinetuft', 'leaf', '3f6b35', '2c5030', '6f8a45', k=(.12,), trans=.25, rough=.6, spec=.4); mat('blossom', 'leaf', 'f6c3cf', 'f0a4b8', 'fbe6ea', k=(.25,), trans=.5, rough=.6, spec=.3)
@cached
def temple(w=9, d=8, tiers=3, seed=0, lit=.8, top='glaze', step=.74, h=3.1, over=1.5):
    """Hall with swept roofs, one above the other."""
    rng = R(seed); m = Model(('flagstone', box(w+3.4, 1.1, d+3.4, (0, 0, 0), .06)), ('trimstone', box(w+3.8, .22, d+3.8, (0, 1.1, 0), .05)), ('flagstone', stairs(2.6, 6, .22, .34, 'x').at(0, 0, d/2+1.9+2, 180))); y = 1.32; W, D = w, d
    for t in range(tiers):
        hh = h*(1 if t == 0 else .72); m.add('whitewall', box(W-.5, hh, D-.5, (0, y, 0)))
        for a, L_, dd in ((0, W, D), (90, D, W), (180, W, D), (270, D, W)):
            G = T((0, y, 0), a) @ T((0, 0, dd/2)); n = max(3, int(L_/1.7)); xs = np.linspace(-L_/2+.12, L_/2-.12, n+1); [m.add('redwood', cyl(.15 if t == 0 else .1, hh, 10), G @ T((x, 0, 0))) for x in xs]; m.add('redwood', beam((-L_/2, hh-.12, 0), (L_/2, hh-.12, 0), .24, .2), G); m.add('redwood', beam((-L_/2, hh*.3, -.12), (L_/2, hh*.3, -.12), .12, .1), G)
            for k in range(n):
                x = (xs[k]+xs[k+1])/2; bw = xs[k+1]-xs[k]-.34
                if a == 0 and t == 0 and k == n//2: m.add('redwood', box(bw, hh*.86, .1, (x, 0, -.16)), G); m.add('brass', ball(.07, 2, (x+.2, hh*.4, -.09)), G); continue
                m.add('paperlit' if rng.random() < lit else 'pane', box(bw, hh*.52, .04, (x, hh*.33, -.2)), G); [m.add('redwood', box(.035, hh*.52, .04, (x+bw*q, hh*.33, -.16)), G) for q in (-.34, -.11, .11, .34)]; [m.add('redwood', box(bw, .035, .04, (x, hh*(.33+.52*q), -.16)), G) for q in (.33, .66)]
        y += hh; rh = 1.5+W*.13 if t < tiers-1 else W*.42; r = hip(W, D, rh, over*(1-.12*t), .13, top, 'redwood', .75, 'glazegold' if top == 'glaze' else 'redwood'); m.put(r, T((0, y-.25, 0)))
        for sx in (-1, 1):
            for sz in (-1, 1): q = over*(1-.12*t); m.add('bronze', lathe([(.001, 0), (.05, -.02), (.09, -.2), (.12, -.24)], 10).at(sx*(W/2+q-.1), y-.3+.2, sz*(D/2+q-.1)))
        y += rh*.62 if t < tiers-1 else rh; W *= step; D *= step
    m.add('brass', lathe([(.001, 2.2), (.04, 1.6), (.16, 1.4), (.05, 1.2), (.24, .8), (.08, .5), (.32, .2), (.2, -.1)], 14).at(0, y-.35, 0)); return m.done()
@cached
def windpine(seed=0, h=5., mt='pinetuft', n=5200, leaf=.17):
    """Pine bent by the wind: leaning trunk, flat pads of needles."""
    rng = R(seed); t = np.linspace(0, 1, 12); a = seed*2.4; P = np.stack([h*.5*t**1.6*math.cos(a)+.12*h*np.sin(t*5+seed), h*.8*t, h*.5*t**1.6*math.sin(a)+.1*h*np.cos(t*4+seed)-.1*h], 1); m = Model(('bark', tube(P, .055*h*(1-t*.75), 9))); c = []; A = []
    for k in range(8): q = .35+.62*k/7; i = int(q*11); d = np.array([math.cos(k*2.4+seed), .16, math.sin(k*2.4+seed)]); L = h*(.42-.2*(q-.35)); e = P[i]+d*L; m.add('bark', tube([P[i], P[i]+d*L*.5+[0, -.04*h, 0], e], [.018*h, .012*h, .006*h], 5)); c += [(*(e+[0, .06*h, 0]), .19*h), (*(P[i]+d*L*.62+[0, .05*h, 0]), .13*h)]
    c.append((*P[-1], .2*h)); from elven import foliage; foliage(m, rng, c, n, leaf, mt, (.55, .6, .5));
    for name, x in m.parts[-len(c)-1:]: pass
    return m.done()
def flags(s, a, b, n=18, sag=1.2, seed=0, size=.42):
    """Line of prayer flags."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, n+2)[1:-1]; s.add('rope', rope(a, b, sag, .012, 24)); d = (b-a)/np.linalg.norm(b-a); col = [(.2, .4, .75), (.95, .93, .88), (.8, .16, .12), (.25, .55, .28), (.95, .75, .2)]; m = Model()
    for k, q in enumerate(t): p = a*(1-q)+b*q-np.array([0, 4*q*(1-q)*sag, 0]); u = d*size*.45; w = np.array([.12*math.sin(k*2+seed), -size*1.15, .16+.1*math.cos(k*1.7+seed)]); m.add('cloth', cloth(tuple(p-u), tuple(p+u), tuple(p+u+w), tuple(p-u+w*.95), 0, 7, 1.2, .03, k).tint(col[k % 5]))
    s.place(m)
def crest(h, r, seed, **k): return pillar(h, r, seed, 150, 170, k.get('taper', .5), k.get('waist', .16), 1.12, k.get('rough', .62), 1.)
def topping(s, P, r, seed, n=60, pine=None, sc=1.):
    """Grass, bushes and pines on top of a pillar."""
    rng = R(seed); b = s.b; q = []
    for k in range(n): a = rng.random()*6.283; e = r*math.sqrt(rng.random())*.98; q.append(T((P[0]+math.cos(a)*e, P[1]-.15, P[2]+math.sin(a)*e), rng.random()*360, rng.uniform(.4, 1.1)*sc))
    place_mix(s, b, np.stack(q), .15, seed); [s.place(s.p[int(rng.integers(len(s.p)))], T((P[0]+math.cos(a)*r*.86, P[1]-.2, P[2]+math.sin(a)*r*.86), rng.random()*360, rng.uniform(.8, 1.5)*sc)) for a in rng.random(pine or 3)*6.283]
def bell(h=2.6, r=1.1): return Model(('bronze', lathe([(.001, h), (r*.35, h*.985), (r*.62, h*.9), (r*.74, h*.7), (r*.8, h*.4), (r*.88, h*.14), (r, 0), (r*.9, 0), (r*.75, h*.4), (r*.6, h*.85)], 48)), *[('bronze', lathe([(r*q, h*y-.03), (r*q+.05, h*y), (r*q, h*y+.03)], 48)) for y, q in ((.18, .87), (.45, .79), (.72, .73))], ('bronze', tube([(-.18, h-.05, 0), (-.16, h+.25, 0), (.16, h+.25, 0), (.18, h-.05, 0)], .06, 8)))

@shot('hohenklang_weit', 2560, 1280)
def weit():
    s = Scene(); mats(); rng = R(6); s.b = [s.model(bush(k, .9, .8, .1, dense=1.7)) for k in range(3)]; s.p = [s.model(windpine(k, 4.5+k)) for k in range(3)]
    P = [(-30, 0, 92, 15, 1), (12, 15, 122, 21, 2), (47, 4, 96, 12, 3), (-66, 11, 150, 14, 4), (84, 24, 175, 17, 5), (-112, 30, 230, 20, 6), (24, 46, 235, 22, 7), (142, 40, 300, 24, 8), (-40, 70, 420, 34, 9), (-190, 58, 420, 30, 10), (250, 80, 520, 40, 11), (100, 95, 640, 46, 12)]
    for x, y, z, r, k in P: s.add('karst', crest(130+y, r, k), T((x, -130, z), k*40))
    for i, (x, y, z, r, k) in enumerate(P): topping(s, (x, y, z), r, k, 90 if i < 7 else 40, 5, 1 if i < 7 else 2.2)
    Tm = [s.model(temple(12, 10, 4, 1, .75)), s.model(temple(8, 7, 2, 2, .7, 'glazegold')), s.model(temple(7, 7, 3, 3, .8)), s.model(temple(5, 5, 1, 4, .9, 'glazegold'))]
    for m, x, y, z, a, q in ((0, 12, 15, 124, 200, 1.25), (1, 1, 15, 112, 220, 1), (1, 24, 15, 111, 160, 1), (3, 13, 15, 106.5, 190, 1), (2, -31, 0, 94, 165, 1.05), (3, -23, 0, 86, 200, 1), (1, 47, 4, 97, 235, 1), (2, -66, 11, 150, 150, 1.2), (2, 84, 24, 175, 220, 1.3), (1, -112, 30, 230, 150, 1.6), (0, 24, 46, 235, 190, 1.3), (2, 142, 40, 300, 220, 1.7), (0, -40, 70, 420, 180, 1.8), (0, 250, 80, 520, 200, 2.)): s.place(Tm[m], T((x, y-.4, z), a, q))
    for a, b, g in (((-21, .4, 81), (0, 15.2, 104.5), 3.5), ((37.5, 4.4, 90), (28, 15.2, 108), 2.6), ((-54, 11.2, 142), (-39, .4, 104), 5), ((58, 4.5, 104), (72, 24, 164), 6), ((29, 15.4, 140), (24, 46, 214), 9)): s.place(ropebridge(a, b, 1.6, g, step=.34, seed=int(a[2]))); flags(s, (a[0], a[1]+3, a[2]), (b[0], b[1]+3, b[2]), 34, g*.8, 1, .8)
    # near ledge with the pilgrim and a bell frame
    s.add('karst', crest(90, 6.6, 21, rough=.4, taper=.7), T((-6.4, -82.2, 8.5), 30)); topping(s, (-6.4, 7.7, 9.5), 5.2, 33, 26, 0, .5); s.place(s.p[2], T((-10.6, 7.5, 12), 200, 1.15)); Y = 7.82; s.place(dressed('wanderer', 'idle_hero', .3, seed=0), T((-2.9, Y, 10.6), 24)); s.place(dressed('monk', 'point', .7, seed=5), T((-4.1, Y, 11.1), 40)); fr = Model(*[('redwood', box(.24, 3.1, .24, (q*1.25, 0, 0), .02)) for q in (-1, 1)], ('redwood', box(3.4, .26, .3, (0, 3., 0), .02))); fr.put(hip(3.2, 1.2, .8, .5, .1, 'glaze', 'redwood', .7), T((0, 3.25, 0))); fr.put(bell(1.35, .58), T((0, 1.35, 0))); s.place(fr, T((-6.9, Y-.05, 11.6), 25)); s.place(ropebridge((-2.2, Y, 13.2), (-20, .3, 80), 1.6, 5.5, step=.34, seed=2)); flags(s, (-7.9, Y+3.6, 12), (-24, 6, 79), 46, 5, 3, .6)
    for x, y, z, a, c in ((26, 31, 78, 60, (.85, .25, .12)), (-16, 38, 118, 40, (.95, .75, .2)), (62, 46, 150, 75, (.2, .42, .75))): g = Model(('cloth', cloth((0, 0, 2.2), (-3.6, .5, -1.2), (0, .15, -.9), (0, 0, 2.2), -.3, 12, 0, 0).tint(c)), ('cloth', cloth((0, 0, 2.2), (3.6, .5, -1.2), (0, .15, -.9), (0, 0, 2.2), -.3, 12, 0, 0).tint(np.array(c)*.9))); s.place(g, T((x, y, z), a, 1.3, 4, 12))   # wind gliders
    birds(s, (6, 24, 60), 11, 14, 1.2, (.96, .96, .94), 4, 70)
    s.light(sunD=sun(104, 13), sunC=(13, 8.6, 5.2), zen=(.13, .3, .72), hor=(.86, .7, .62), glow=(1.5, .72, .3), glowP=4, anti=(.6, .45, .6), c0=(-62, -16, .93, 92), c0b=(.09, .42, 1, 1.5), c1=(4200, 4700, .4, 3600), c1b=(.0011, .3, 0, 3.2), cloudC=(1, .97, .95), cAmbLo=(.5, .5, .66), cAmbHi=(.72, .72, .92), fogD=.0011, fogY=-20, fogH=60, fogC=(.97, .97, .98), fogN=.3, fogS=60, cshade=1); s.look((0, 11.6, -2), (3.5, 14.6, 90), 46); s.post = dict(ev=-.1); return s

@shot('hohenklang_nah', 2560, 1440)
def nah():
    """Evening bell in the courtyard."""
    s = Scene(); mats(); rng = R(8); s.b = [s.model(bush(k, .9, .8, .1, dense=1.7)) for k in range(3)]; s.p = [s.model(windpine(k, 4.5+k)) for k in range(3)]; x, z = np.meshgrid(np.linspace(-15, 15, 90), np.linspace(-6, 27, 90)); s.add('flagstone', grid_mesh(x, .03*(nfbm(x/2, z/2, 0, 3, 1)-.5), z, np.stack([x, z], 2))); s.add('karst', crest(110, 22, 3, rough=.35), T((0, -110.3, 9)))
    s.place(temple(10, 8, 3, 5, .95), T((-10.8, 0, 21), 128)); s.place(temple(6, 6, 2, 6, .95, 'glazegold'), T((11.4, 0, 17.5), 232)); par = Model(); [par.add('trimstone', box(2.2, .95, .4, (x, 0, 26.6), .05)) for x in np.arange(-5, 9, 2.25)]; [par.add('trimstone', box(.55, 1.3, .55, (x+1.12, 0, 26.6), .06)) for x in np.arange(-5, 9, 2.25)]; s.place(par)
    pv = Model(('flagstone', box(6.4, .55, 6.4, bev=.05)), ('flagstone', stairs(2.4, 3, .18, .32, 'x').at(0, 0, -4.1))); [pv.add('redwood', cyl(.19, 3.9, 14, at=(q*2.45, .55, w*2.45))) for q in (-1, 1) for w in (-1, 1)]; [pv.add('redwood', box(5.6, .3, .26, (0, 4.2, w*2.45), .02)) for w in (-1, 1)]; [pv.add('redwood', box(.26, .3, 5.6, (w*2.45, 4.2, 0), .02)) for w in (-1, 1)]; pv.add('redwood', box(5, .34, .34, (0, 4.42, 0), .02)); pv.put(hip(5.2, 5.2, 2.5, 1.5, .14, 'glaze', 'redwood', .8, 'glazegold'), T((0, 4.45, 0))); pv.add('brass', ball(.22, 2, (0, 7.2, 0))); pv.put(bell(2.3, 1.02), T((0, 1.65, 0))); pv.add('timber', tube([(-.2, 2.4, -1.35), (.1, 2.38, -3.1)], .11, 12)); [pv.add('rope', tube([(x, 2.45, z), (x, 4.4, z)], .015, 4)) for x, z in ((-.17, -1.55), (.06, -2.8))]; s.place(pv, T((1.9, 0, 13.6), 6))
    s.place(dressed('monk', 'melee_1', .15, seed=1), T((1.95, 0, 9.6), 8)); s.place(dressed('wanderer', 'idle', .4, seed=0), T((-1.5, 0, 6.2), 24)); [s.place(dressed('monk', po, t, seed=k), T((x, 0, z), a)) for k, (po, t, x, z, a) in enumerate((('walk', .2, -5.6, 13.2, 100), ('walk', .5, -6.6, 12.9, 98), ('sit', .2, 7.4, 11, 262), ('idle', .6, -4.4, 18.5, 160)))]
    s.place(bench(1.7), T((7.9, 0, 11), 82)); lam = Model(('trimstone', lathe([(.32, 0), (.3, .15), (.12, .3), (.1, 1.1), (.3, 1.25), (.32, 1.35)], 6, smooth=False)), ('paperlit', box(.34, .4, .34, (0, 1.36, 0))), ('trimstone', lathe([(.02, 2.25), (.12, 2.1), (.5, 1.84), (.52, 1.76), (.2, 1.76)], 6, smooth=False))); [s.place(lam, T(p)) for p in ((-3.4, 0, 9.2), (5.6, 0, 8.2), (-3.2, 0, 16.6), (6.2, 0, 18.2))]
    ch = s.model(broadleaf(4, 6.4, .22, .28, .72, 1.6, .11, green='blossom', n1=15, n2=10, n3=8, lean=.2)); s.place(ch, T((-7.2, 0, 9.6), 100)); s.add('trimstone', lathe([(1.35, 0), (1.35, .4), (1.05, .42), (1.0, .2)], 28).at(-7.2, 0, 9.6)); s.add('blossom', many(quad((-.03, 0, -.02), (.03, 0, -.02), (.03, 0, .02), (-.03, 0, .02)), [T((-7.2+rng.normal(0, 2.4), .035, 9.4+rng.normal(0, 2.2)), rng.random()*360, 1, rng.normal(0, 12)) for _ in range(420)]))
    flags(s, (-6, 6.6, 18), (.2, 5.6, 11.4), 22, .9, 1, .42); flags(s, (3.6, 5.6, 11.2), (9.4, 6.4, 14.5), 18, .7, 2, .42); lan = [s.model(Model(('paperred' if k else 'paperlit', lathe([(.001, .2), (.1, .17), (.16, 0), (.1, -.17), (.001, -.2)], 14)), ('brass', cyl(.06, .03, 10, at=(0, .18, 0))))) for k in range(2)]; [s.place(lan[k % 2], T((x, y, z))) for k, (x, y, z) in enumerate(((-.6, 3.7, 10.7), (4.4, 3.7, 10.9), (-6.6, 3.3, 16.8), (-8.2, 3.3, 14.6), (8.6, 3.2, 14.2), (9.6, 3.2, 12.6)))]
    for x, y, z, r, k in ((-38, 6, 82, 13, 41), (34, 14, 96, 15, 42), (6, 20, 170, 20, 43), (-90, 26, 200, 20, 44), (92, 34, 230, 24, 45)): s.add('karst', crest(120+y, r, k), T((x, y-120, z), k*30)); topping(s, (x, y, z), r, k, 60, 5, 1.4); s.place(temple(8, 7, 3, 3, .9), T((x, y-.4, z), 180+x, 1.3))
    birds(s, (-4, 17, 60), 7, 12, 1.2, (.2, .16, .2), 6, 260)
    s.light(sunD=sun(-13, 3.2), sunC=(8., 4.2, 2.2), sunR=.012, zen=(.08, .17, .46), hor=(.72, .5, .5), glow=(2.0, .85, .35), glowP=3.2, glowH=4, anti=(.4, .3, .55), skyK=1.7, starA=.25, c0=(-62, -20, .93, 92), c0b=(.09, .42, 1, 1.5), c1=(4200, 4900, .5, 3600), c1b=(.0012, .3, 0, 3.4), cloudC=(1, .9, .88), cAmbLo=(.42, .3, .46), cAmbHi=(.4, .38, .62), fogD=.0016, fogY=-20, fogH=50, fogC=(.97, .95, .96), fogN=.4, fogS=40); mark(s, T((4.1, 0, 7.), 205)); s.look((-.9, 1.7, -.2), (.55, 3.05, 13), 52, .008, 9.5); s.post = dict(ev=-.1, bloom=.08); return s
