"""Kharst: Tiefenhall, city of the dwarves inside the mountain. Region 3."""
from post import *
def mats():
    basics(); town_mats(); folk_mats(); mat('cave', 'rock', '66666a', '3c3c42', '4a4c48', k=(.35, .5, .6, 0), scale=.12, bump=1.6, rough=.9, spec=.4); mat('hewn', 'brick', '86807a', '605c5a', '3c3530', k=(2.4, 1.1, .5, .25), bump=1.2, rough=.75, spec=.6); mat('polish', 'rock', '54504e', '35322f', '33302e', k=(.1, .15, .2, 0), scale=.5, bump=.3, rough=.32, spec=1.1); mat('skylight', 'flat', 'dff2ff', e='8cc4ff', power=38, light=True, bump=0); mat('floor', 'cobble', '7b6f62', '4e4640', '2d2825', k=(.62, .5, 0), bump=.6, rough=.38, spec=.9); mat('gold', 'metal', 'd9a441', '8a6426', k=(.25, 0), rough=.28, scale=3)
    mat('forge', 'lava', '2a1710', '120a08', e='ff8238', power=1.05, k=(.55, 1, 1), scale=.35, light=True, rough=.9); mat('fire', 'flat', 'ffffff', e='ff9a42', power=20, light=True, bump=0); mat('winlit', 'flat', '40301c', e='ffb765', power=1.5, light=True, bump=0, rough=.3); mat('crystal', 'ice', 'a9e6ff', '6fc4ff', k=(.2,), rough=.05); mat('crylight', 'flat', 'c8f2ff', e='4fb4ff', power=.15, light=True, bump=0); mat('crydeep', 'flat', 'd8c8ff', e='9a6bff', power=.15, light=True, bump=0)
def vault(w=62, h=66, z0=-40, z1=330, seed=1, mt='cave', amp=.36, floor=-34, n=(150, 230)):
    """Cavern along z, seen from inside."""
    a = np.linspace(-pi*.02, pi*1.02, n[0])[None]; z = np.linspace(z0, z1, n[1])[:, None]; q = nfbm(np.cos(a)*2.2+seed, np.sin(a)*2.2, z/42, 6, seed); e = 1-smooth(.82, 1, (z-z0)/(z1-z0))**2*.75; r = 1+amp*(q-.5)*2; st = np.maximum(nfbm(np.cos(a)*9+seed, z/7, 0, 3, 4)-.6, 0)*np.sin(np.clip(a, 0, pi))**2*26; return grid_mesh(-np.cos(a)*w*r*e, floor+np.sin(np.clip(a, 0, pi))**.8*(h-floor)*r*e-st, z+0*a)
@cached
def dpillar(h=46, r=3.2):
    """Eight-sided pillar with bands and golden inlays."""
    m = Model(('polish', lathe([(r*1.7, 0), (r*1.7, 1.2), (r*1.35, 2.2), (r*1.35, 3), (r, 4.4), (r*.9, h*.5), (r, h-6), (r*1.4, h-4), (r*1.5, h-3), (r*2.1, h-.8), (r*2.1, h)], 8, smooth=False)))
    for y, q in ((4.9, 1.03), (h*.33, .99), (h*.66, .98), (h-6.6, 1.04)): m.add('gold', lathe([(r*q, y), (r*q*1.05, y+.12), (r*q*1.05, y+.5), (r*q, y+.62)], 8, smooth=False))
    for k in range(8): a = 22.5+45*k; [m.add('gold', plate([(-.5, 0), (0, .9), (.5, 0), (0, -.9)], .08), T(yaw=a) @ T((0, y, r*.945*math.cos(pi/8)*q+.02))) for y, q in ((h*.2, .97), (h*.5, .92), (h*.82, .98))]
    return m.done()
@cached
def dhouse(seed=0, w=9, h=8, d=6):
    """House front cut from the rock: battered walls, stepped lintels, lit openings."""
    rng = R(seed); m = Model(('hewn', extrude([(-w/2, -d), (w/2, -d), (w/2, 0), (-w/2, 0)], h))); [m.add('polish', box(w+.5*(1+k), .5, d+.4*(1+k), (0, h-.5+.5*k, -d/2), .06)) for k in range(3)]
    for s in (-1, 1): m.add('polish', box(1., h, .8, (s*(w/2-.4), 0, .1), .08)); m.add('gold', box(.5, .5, .06, (s*(w/2-.4), h*.72, .53), .02))
    n = 3 if w > 8 else 2
    for f in range(max(1, int(h/3.6))):
        for k in range(n):
            x = (k-(n-1)/2)*w*.27; y = .2+3.5*f; dr = f == 0 and k == n//2; ww, hh = (1.3, 2.4) if dr else (.95, 1.5); y += 0 if dr else .9; m.add('polish', plate([(-ww*.75, -.1), (-ww*.75, hh*.75), (-ww*.35, hh+.35), (ww*.35, hh+.35), (ww*.75, hh*.75), (ww*.75, -.1), (ww*.5, -.1), (ww*.5, hh*.7), (ww*.25, hh), (-ww*.25, hh), (-ww*.5, hh*.7), (-ww*.5, -.1)], .3), T((x, y, .1))); lit = rng.random() < .72; m.add('winlit' if lit else 'pane', plate([(-ww*.5, -.1), (-ww*.5, hh*.7), (-ww*.25, hh), (ww*.25, hh), (ww*.5, hh*.7), (ww*.5, -.1)], .04), T((x, y, .02)))
            if lit and not dr: m.add('iron', box(.05, hh, .05, (x, y, .08))); m.add('iron', box(ww, .05, .05, (x, y+hh*.45, .08)))
    return m.done()
def brazier(h=1.3, s=1.): m = Model(('iron', lathe([(.12, 0), (.3, 0), (.08, .2), (.06, h-.3), (.42, h), (.38, h), (.05, h-.15)][::1], 8, smooth=False)), ('fire', many(ico(1).at(M=T(s=(.09, .2, .09))), [T((math.cos(a)*.16, h+.08+.05*(k % 3), math.sin(a)*.16), a*50, .8+.35*(k % 2), 8*math.cos(a), 8*math.sin(a)) for k, a in enumerate(np.linspace(0, 2*pi, 8)[:-1])]))); return Model().put(m, T(s=s))
@cached
def statue(h=30):
    """Dwarf king leaning on a hammer, cut from one block."""
    s = h/10.; m = Model(); b = lambda x, y, z, w, hh, d, mt='hewn', bv=.12: m.add(mt, box(w*s, hh*s, d*s, (x*s, y*s, z*s), bv*s)); b(0, -.6, 0, 6.2, .8, 4.6, 'polish'); [b(q*1.05, .2, 0, 1.6, 2.6, 1.9) for q in (-1, 1)]; [b(q*1.1, .1, .45, 1.8, .8, 2.7, 'polish') for q in (-1, 1)]; b(0, 2.6, 0, 4., .7, 2.4, 'polish'); b(0, 2.75, 1.15, 1., .5, .25, 'gold', .05)
    m.add('hewn', Mesh(*(lambda q: (q.v*[s, s, s], q.f))(extrude([(-2.1, -1.1), (2.1, -1.1), (2.3, .7), (1.2, 1.3), (-1.2, 1.3), (-2.3, .7)], 3.6))).flat().at(0, 3.2*s, 0)); [m.add('polish', lathe([(.02, 1.), (.8, .75), (1.25, .1), (1.2, -.5), (.6, -.6)], 8, smooth=False).at(M=T((q*2.5*s, 6.3*s, 0), 0, s))) for q in (-1, 1)]; [m.add('hewn', tube([(q*2.7*s, 6.2*s, 0), (q*2.8*s, 4.9*s, .5*s), (q*.55*s, 4.3*s, 2.1*s)], [.72*s, .62*s, .5*s], 8).flat()) for q in (-1, 1)]
    b(0, 6.7, .1, 1.9, 1.9, 1.8); m.add('hewn', plate([(-1.05, 0), (-1.3, -1.2), (-.75, -2.9), (0, -3.5), (.75, -2.9), (1.3, -1.2), (1.05, 0), (.5, .35), (-.5, .35)], .7).at(M=T((0, 7.3*s, 1.15*s), 0, s, 6))); [m.add('gold', box(.28*s, .28*s, .16*s, (q*.55*s, 5.1*s, 1.78*s), .04*s)) for q in (-1, 1)]; m.add('polish', lathe([(.02, 1.35), (.7, 1.15), (1.18, .45), (1.25, -.1), (1.2, -.35)], 8, smooth=False).at(M=T((0, 8.3*s, .05*s), 0, s))); m.add('gold', lathe([(1.27, .0), (1.36, .05), (1.36, .35), (1.24, .4)], 8, smooth=False).at(M=T((0, 8.2*s, .05*s), 0, s))); b(0, 7.45, 1.05, .42, .75, .4); [b(q*.5, 7.95, .95, .45, .16, .2, 'winlit', .02) for q in (-1, 1)]
    m.add('polish', tube([(0, .4*s, 2.2*s), (0, 4.6*s, 2.1*s)], .22*s, 8)); b(0, .1, 2.2, 2.6, 1.3, 1.25, 'polish'); [b(q*1.32, .2, 2.2, .14, 1.1, 1.05, 'gold', .03) for q in (-1, 1)]; return m.done()

@shot('tiefenhall_weit', 2560, 1280)
def weit():
    s = Scene(); mats(); rng = R(4); s.add('cave', vault()); s.add('cave', grid_mesh(*(lambda x, z: (x, -33+7*nfbm(x/22, z/22, 0, 5, 6), z))(*np.meshgrid(np.linspace(-75, 75, 200), np.linspace(-40, 330, 260))))); s.add('forge', grid_mesh(*(lambda x, z: (x+9*np.sin(z/37)+5*np.sin(z/16), 0*x-28.6+.2*nfbm(x/2, z/2, 0, 2, 1), z))(*np.meshgrid(np.linspace(-5, 5, 12), np.linspace(-40, 300, 160)))))
    br = Model(('floor', box(9, .5, 210, (0, -.5, 105)))); br.add('hewn', box(9.6, 1.6, 210, (0, -2.1, 105), .1)); [br.add('hewn', box(.7, 1.1, 210, (q*4.6, 0, 105), .08)) for q in (-1, 1)]; [br.add('polish', box(1.1, 1.7, 1.1, (q*4.6, 0, z), .1)) for q in (-1, 1) for z in range(4, 210, 14)]
    for z in range(18, 150, 28): br.add('hewn', extrude([(-4.4, -1.8), (4.4, -1.8), (4.4, 1.8), (-4.4, 1.8)], 32).at(0, -33, z)); br.add('hewn', archway(28, 12, 11.6, 8.6).at(0, -13.6, z+14, 90))
    s.place(br); bz = s.model(brazier(1.1, 1.15)); [s.place(bz, T((q*4.6, 1.7, z))) for q in (-1, 1) for z in range(4, 210, 14)]
    p = s.model(dpillar(76, 4.)); [s.place(p, T((q*(22+z*.06), -30, z), 22.5)) for q in (-1, 1) for z in (28, 78)]
    V = [s.model(dhouse(k, 8+(k % 3)*1.5, 7.5+3.6*(k % 2), 7)) for k in range(6)]; ter = Model()
    for q in (-1, 1):
        for f, (x, y) in enumerate(((31, -13), (37.5, -1.5), (44.5, 11.5), (51, 24))):
            ter.add('hewn', box(26, 3.2, 205, (q*(x+11), y-3.2, 122), .1)); ter.add('polish', box(.5, .9, 205, (q*(x-1.8), y, 122), .05)); z = 22+rng.uniform(0, 6)
            while z < 142: k = rng.integers(6); s.place(V[k], T((q*(x+3.2), y, z), -90*q)); (rng.random() < .3) and s.place(bz, T((q*(x-1), y, z+4.5))); z += 9.6+rng.uniform(0, 3.4)
    s.place(ter); [s.place(ropebridge((-29.5, y, z), (29.5, y, z+4), 1.8, 4, step=.4, seed=z), None) for y, z in ((-1.5, 97), (11.5, 140))]
    st = s.model(statue(50)); [s.place(st, T((q*20, -4, 146), 180-9*q)) for q in (-1, 1)]; g = Model(('hewn', archway(26, 46, 9.5, 8, point=.35)), ('hewn', box(130, 30, 8, (0, 46, 0))), ('gold', archway(21, 27, 9.6, .5, point=.35).at(0, 0, 4.2))); s.place(g, T((0, -3, 178), 180)); [s.add('hewn', box(60, 62, 8, (q*42, -8, 178))) for q in (-1, 1)]; s.add('floor', box(74, 2, 44, (0, -3.02, 156)))
    s.add('fire', lathe([(.1, 24), (2.4, 17), (3.6, 7), (2.6, 0)], 18).at(0, 6, 206)); s.add('polish', lathe([(9, -4), (7, 0), (5, 2), (5.4, 6), (4, 6.2)], 8, smooth=False).at(0, 0, 206))   # heart fire behind the gate
    c = [(-26, 55, 54), (24, 58, 84), (-20, 60, 116), (30, 54, 44), (4, 63, 100), (-6, 60, 38)]
    for k, q in enumerate(c): [s.add('skylight', lathe([(.01, l), (r_*.8, l*.8), (r_, 0)], 6, smooth=False), T(np.array(q)+rng.normal(0, 1.5, 3), rng.random()*360, 1, rng.uniform(150, 210), rng.uniform(-30, 30))) for l, r_ in ((13, 1.7), (9, 1.2), (6, .9), (10, 1.3), (7, 1.))]
    for k, (kd, po, t, x, z, a, tl) in enumerate((('miner', 'walk', .1, -1.6, 7.2, 4, 'pick'), ('miner', 'walk', .5, -.5, 7.9, 6, ''), ('smith', 'talk', .8, 2.5, 13, 200, 'hammer'), ('miner', 'idle', .8, 3.1, 14, 230, ''), ('smith', 'walk', .3, .6, 24, 180, ''), ('miner', 'walk', .2, -2, 36, 0, ''))): s.place(dressed(kd, po, t, seed=k*2, tool=tl), T((x, 0, z), a, np.array([1.12, .78, 1.12])))
    s.place(dressed('wanderer', 'idle', .4, seed=0), T((1.1, 0, 7.6), -8)); s.place(cart(False), T((3., 0, 19), 185, .9)); s.place(barrel(), T((3.6, 0, 8.4))); s.place(crate(.7), T((3.5, 0, 9.4), 20))
    s.light(sunC=(0, 0, 0), skyK=0, zen=(0, 0, 0), hor=(0, 0, 0), gnd=(0, 0, 0), glow=(0, 0, 0), anti=(0, 0, 0), bounces=7, fogD=.0019, fogY=-20, fogH=60, fogC=(.96, .97, .98), clampV=5, fogN=.6, fogS=24, fogFar=500); s.look((-2.9, 5.6, -5.5), (1.2, 7.4, 60), 56); s.post = dict(ev=-.45, bloom=.06, denoise=2); return s

@shot('tiefenhall_nah', 2560, 1440)
def nah():
    """Quiet lake below the halls: crystals, boat, two miners resting."""
    s = Scene(); mats(); rng = R(7); s.add('cave', vault(24, 24, -18, 95, 5, amp=.5, floor=-3, n=(260, 260))); L = Land(lambda x, z: -2.6+3.5*smooth(1.2, 5.4, np.abs(x+2.2*np.sin(z/9)+1.5)-3.2*smooth(6, 16, z)-3*smooth(30, 60, z))+1.1*(nfbm(x/5, z/5, 0, 5, 3)-.5)+2.2*smooth(9, 20, np.abs(x))*nfbm(x/7, z/7, 0, 4, 8)); x = L.mesh((0, 12), 95, 520, 1.8, .06); x.c[:] = 1; s.add('cave', x); s.add('water', sheet(0, (0, 38), 60, 60)); s.light(watOn=1, watY=0, waveA=.004, waveS=.8, watA=(.18, .035, .02), watS=(.004, .03, .04))
    def cluster(p, n, l, mt, M=None):
        m = Model()
        for k in range(n): q = l*rng.uniform(.35, 1.)*(1.25 if k == 0 else 1); r_ = q*.13; m.add('crystal' if k % 3 else mt, lathe([(.001, q), (r_*.75, q*.84), (r_, q*.12), (r_*.8, 0)], 6, smooth=False), T((rng.normal(0, l*.16), -.1, rng.normal(0, l*.16)), rng.random()*360, 1, rng.uniform(-38, 38)*(k > 0), rng.uniform(-38, 38)*(k > 0)))
        s.place(m, T(p, rng.random()*360) if M is None else M)
    for k, (x, z, n, l) in enumerate(((-6.2, 9, 9, 2.4), (6.6, 13, 8, 3.2), (-9.5, 19, 10, 4.4), (10, 25, 9, 5), (-7.5, 32, 8, 4), (4.3, 6.3, 6, 1.), (13, 41, 9, 7), (-14, 47, 9, 8), (2, 66, 10, 9), (-4.4, 5.2, 5, .7))): cluster((x, float(L.y(x, z))-.1, z), n, l, 'crydeep' if k % 3 == 2 else 'crylight')
    for k in range(9): a = rng.uniform(-1, 1); z = rng.uniform(16, 66); cluster(None, 7, rng.uniform(2.5, 5.5), 'crylight' if k % 3 else 'crydeep', T((a*15, 21-5*abs(a), z), 0, 1, 180))
    s.place(jetty(5.2, 1.7, .42, 2.), T((1.75, 0, 5.4), -28)); s.place(rowboat(3.8, (.7, .55, .4)), T((-1.6, -.16, 8.6), 118)); s.place(lantern(1.3, True, .1), T((3.1, 1.75, 6.9))); s.add('timber', tube([(3.4, .3, 7.1), (3.4, 1.9, 7.1), (3.1, 1.92, 6.9)], .035, 6)); s.place(brazier(.5, .5), T((3.9, float(L.y(3.9, 6.4)), 6.4)))
    s.place(dressed('miner', 'sit', .3, seed=2, tool=''), T((.35, .44-.36, 7.4), -30, np.array([1.1, .8, 1.1]))); s.place(dressed('smith', 'talk', .6, seed=0), T((1.8, .44, 6.9), -92, np.array([1.12, .78, 1.12]))); s.place(dressed('wanderer', 'idle', .9, seed=0), T((1.1, .44, 4.6), -16)); s.place(crate(.5), T((2.5, .44, 5.4), 10)); s.place(barrel(.26, .6), T((2.5, .44, 6.2)))
    mat('fillblue', 'flat', 'ffffff', e='6fb8ff', power=3.2, light=True, bump=0); s.add('fillblue', quad((-7, 17, -9), (7, 17, -9), (7, 19, 1), (-7, 19, 1))); s.add('fillblue', quad((-6, 21, 34), (6, 21, 34), (6, 21, 44), (-6, 21, 44)))
    dr = Model(('hewn', archway(7, 8, 2.1, 1.4, point=.4)), ('winlit', box(3.8, 4.4, .1, (0, 0, -1)))); s.place(dr, T((8.6, 1.5, 48), 200)); s.place(dpillar(17, 1.), T((4.7, .5, 47), 0)); s.place(dpillar(17, 1.), T((12.3, .5, 49), 0)); mu = [s.model(mushroom(.3+.12*k, .16+.05*k, .03, .5, k)) for k in range(3)]; place_mix(s, mu, L.scatter(rng, 260, (-10, 9, 2, 24), lambda x, z, y: (y > .15)*(nfbm(x/2, z/2, 0, 2, 9) > .58)*1., (.5, 1.4)), .2, 1, (.7, .85, 1.))
    s.light(sunC=(0, 0, 0), skyK=0, zen=(0, 0, 0), hor=(0, 0, 0), gnd=(0, 0, 0), glow=(0, 0, 0), anti=(0, 0, 0), bounces=7, fogD=.006, fogY=0, fogH=9, fogC=(.94, .97, .98), clampV=5, fogN=.6, fogS=7, fogFar=150); mark(s, L.on(4.3, 7.6, 215)); s.look((.1, 1.95, .2), (.6, 2.35, 14), 54, .01, 7); s.post = dict(ev=-.55, bloom=.06, denoise=2); return s
