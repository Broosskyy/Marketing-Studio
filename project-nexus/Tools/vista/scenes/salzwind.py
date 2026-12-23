"""Ysmere: Windkliff, coast of wind and salt. Region 5."""
from nature import *
def edge(x, z): return x-10+20*np.sin(z/70+.6)+16*(nfbm(x/60, z/60, 0, 4, 3)-.5)-34*np.exp(-((z-150)/46)**2)*0+42*np.exp(-((z-168)/44)**2)*-1   # > 0 is the sea side, bay at z = 168
def height(x, z):
    e = edge(x, z); top = 27+9*(nfbm(x/90, z/90, 0, 4, 7)-.5)+10*smooth(40, 260, -x)+26*smooth(210, 330, z); k = smooth(7, -5, e); led = np.floor(k*5+nfbm(x/7, z/7, 0, 3, 9)*1.3)/5; cl = np.clip(led*.65+k*.35, 0, 1); bay = np.exp(-((z-160)/42)**2)*smooth(-95, -20, x)*smooth(40, 10, e*0+np.abs(z-160)*.5); y = -5-3*smooth(0, 60, e)+(top+5)*cl
    slope = 2+np.maximum(-e-6, 0)*.42; y = np.where(np.abs(z-160) < 95, y+(np.minimum(y, slope)-y)*smooth(62, 34, np.abs(z-160)), y); y = np.where((k > .02) & (np.abs(z-160) < 60), np.maximum(y, -2+3.6*k), y)
    p = smooth(9, 4, np.abs(x-34)-20)*smooth(8, 4, np.abs(z-62)-28); y = y+(1.35-y)*p*(y < 3) + 0*x; return y+.5*(nfbm(x/5, z/5, 0, 3, 5)-.5)*(1-p)
def mask(x, z, y, ny): return smooth(8, 16, y)*smooth(.8, .93, ny), smooth(1.5, .2, np.abs(x+13-5*np.sin(z/17))-.9)*(z < 90), smooth(.9, .1, y), smooth(3.4, 2.2, y)*smooth(-3, 0, y)
def mats():
    basics(); town_mats(); folk_mats(); mat('coast', 'ground', '7f9148', 'c2b48f', 'e4ddca', e='dcc99c', power=.9, k=(.86, .6, .05), scale=.2, bump=1.2, rough=.95, spec=.2); mat('chalk', 'rock', 'eae4d4', 'bdb49e', '8a9a58', k=(.5, .5, .5, .6), scale=.35, bump=1.4, rough=.95, spec=.15); mat('whitewash', 'plaster', 'f6f3ea', 'ddd5c4', 'a89f8a', k=(.4, .2), scale=.8, rough=.92, spec=.3); mat('bluetile', 'tiles', '3f7f9c', '2d5f7a', '8a9a80', k=(.24, .28, .25, 1), bump=1.6, rough=.45, spec=.9); mat('salt', 'snow', 'f8f6f2', 'e9dde0', 'f2d9dc', k=(.2, .3, .6), scale=1.2, bump=1.2, rough=.8, spec=.4)
    mat('brine', 'flat', 'ffffff', 'f2f2f2', k=(1,), scale=.35, rough=.03, spec=1.3, bump=.02); mat('sail', 'cloth', 'ffffff', 'f3ead8', k=(0, 160, 0), trans=.45, rough=.9, spec=.15); mat('net', 'cloth', '7a8a80', '55665e', k=(.05, 90, 0), rough=1, spec=.1, trans=.2); mat('fish', 'flat', 'a9b8bd', '6b7d86', k=(1,), scale=20, rough=.3, spec=1.4); mat('salve', 'leaf', 'a9b07a', '8d9a5c', 'c9b8c9', k=(.2,), trans=.3, rough=.7, spec=.3)
def lighthouse(h=26, r=3.1): m = Model(('whitewash', lathe([(r*1.35, 0), (r*1.12, 1.4), (r*.95, h*.4), (r*.72, h)], 40)), ('trimstone', lathe([(r*.72, h-.2), (r*1.15, h+.2), (r*1.15, h+.5), (r*.6, h+.5)], 40)), ('pane', lathe([(r*.6, h+.5), (r*.6, h+3)], 12, smooth=False)), ('lampglow', ball(.5, 2, (0, h+1.7, 0))), ('bluetile', lathe([(.02, h+5.6), (r*.3, h+4.4), (r*.8, h+3)], 40)), ('brass', tube([(0, h+5.5, 0), (0, h+7, 0)], .06, 6))); [m.add('bluetile', lathe([(r*q*1.004, y), (r*q*.992, y+2.4)], 40)) for q, y in ((.985, h*.3), (.84, h*.66))]; [m.put(window(.6, 1.1, 0, None, True), T((0, y, 0), a) @ T((0, 0, r*q))) for y, q, a in ((5, 1.04, 200), (11, .95, 150), (17, .85, 210))]; return m.done()
def sailmill(col=(1, 1, 1), h=9): m = windmill(h, 2.7, 6.4, 'whitewash', 'bluetile', None, 8, 8); return _sails(m, h, col)
def _sails(m, h, col):
    for k in range(8): q = math.radians(8+k*45); u = np.array([math.cos(q), math.sin(q), 0]); v = np.array([-math.sin(q), math.cos(q), 0]); c = np.array([0, h+.95, 2.7*1.18+.05]); m.add('sail', cloth(tuple(c+u*1.1), tuple(c+u*6.2), tuple(c+u*5.8+v*2.6), tuple(c+u*1.3+v*.7), -.5, 12, 0, .02, k).tint(col if k % 2 else (.97, .94, .86)))
    return m.done()
def town(s, L):
    V = [s.model(house(40+k, 5.6+(k % 3)*.6, 6.4, 1+(k % 2), 2.6, 0, None, (1, 1, 1), .05, 'bluetile' if k % 3 else 'tile', None, frames=False, chimney=k % 2 == 0)) for k in range(5)]; W = []
    for m in s.models[-5:]: m.parts = [('whitewash' if n == 'plaster' else n, x) for n, x in m.parts]
    rng = R(12)
    for r in range(8):
        for k in range(9):
            z = 108+k*11.5+rng.uniform(-2.2, 2.2)+(r % 2)*5; x = None
            for q in np.arange(40, -140, -1.): 
                if edge(np.array(q), np.array(z)) < -9-r*9.4: x = q; break
            if x is None: continue
            y = float(L.y(x, z)); 
            if y > 38 or y < 1.4: continue
            s.place(V[rng.integers(5)], T((x+rng.uniform(-1.5, 1.5), y-.35, z), 90+rng.normal(0, 14)-(z-160)*.35, rng.uniform(.95, 1.12)))
def pans(s, x0=15, x1=53, z0=36, z1=88, nx=5, nz=8, y=1.32):
    rng = R(3); m = Model(); w, d = (x1-x0)/nx, (z1-z0)/nz; P = [(.93, .62, .66), (.95, .8, .8), (.55, .8, .8), (.9, .9, .88), (.85, .5, .52), (.7, .86, .84)]
    for i in range(nx):
        for k in range(nz):
            cx, cz = x0+(i+.5)*w, z0+(k+.5)*d; m.add('brine', quad((cx-w*.47, y+.06, cz-d*.45), (cx+w*.47, y+.06, cz-d*.45), (cx+w*.47, y+.06, cz+d*.45), (cx-w*.47, y+.06, cz+d*.45)).tint(P[int(rng.integers(len(P)))]))
            if rng.random() < .6: [m.add('salt', lathe([(.01, .75), (.3, .5), (.85, .05), (1., 0)], 18).at(cx+w*(-.3+.2*q), y+.05, cz+d*.3, 0, rng.uniform(.7, 1.1))) for q in range(int(rng.integers(2, 5)))]
    for i in range(nx+1): m.add('stone', box(.5, .5, z1-z0+.5, (x0+i*w, y-.22, (z0+z1)/2), .08)); m.add('salt', box(.62, .06, z1-z0, (x0+i*w, y+.27, (z0+z1)/2), .02))
    for k in range(nz+1): m.add('stone', box(x1-x0+.5, .5, .5, ((x0+x1)/2, y-.22, z0+k*d), .08)); m.add('salt', box(x1-x0, .06, .62, ((x0+x1)/2, y+.27, z0+k*d), .02))
    s.place(m)
@shot('salzwind_weit', 2560, 1280)
def weit():
    s = Scene(); mats(); L = Land(height, mask); rng = R(1); s.add('coast', L.mesh((-4, 30), 420, 820, 2., .06)); s.add('water', sheet(0, (30, 120), 2600, 560, L, 1.)); s.light(watOn=1, watY=0, waveA=.09, waveS=5, watA=(.24, .034, .03), watS=(.012, .075, .075), caus=.6)
    town(s, L); pans(s); lh = np.array([74., 236.]); s.add('chalk', pillar(22, 11, 4, 120, 80, .7, .1, 1., .6), T((lh[0], -5, lh[1]))); s.place(lighthouse(30), T((lh[0], 16.4, lh[1]))); s.add('chalk', pillar(30, 7, 9, 100, 80, .5, .2, 1., .6), T((104, -6, 188))); s.add('chalk', pillar(17, 5, 6, 100, 80, .6, .2, 1., .6), T((58, -5, 206)))
    for x, z, a, c in ((-31, 62, 118, (.86, .3, .2)), (-47, 92, 110, (.25, .5, .7)), (-26, 228, 150, (.9, .7, .25)), (-58, 246, 140, (.86, .3, .2)), (-8, 262, 160, (.3, .6, .5)), (-70, 40, 100, (.9, .7, .25))): s.place(sailmill(c), L.on(x, z, a, 1.2, -.3))
    for x, z, a, q, c in ((66, 128, 200, 1., (.93, .87, .74)), (128, 268, 150, 1.25, (.8, .3, .22)), (178, 150, 230, 1.1, (.95, .9, .8)), (240, 420, 120, 1.3, (.3, .5, .62))): s.place(ship(16, (1, .9, .8), c), T((x, -.6, z), a, q, 0, -5))
    rb = [s.model(rowboat(4.4, c)) for c in ((.4, .75, 1.1), (1.3, .5, .4), (1.2, 1.1, .8))]; [s.place(rb[k % 3], T((x, -.12, z), a)) for k, (x, z, a) in enumerate(((31, 118, 30), (24, 141, 70), (36, 150, 200), (22, 172, 100), (41, 176, 10), (30, 190, 60)))]; [s.place(jetty(22, 2.4, 1.1, 5), T((22, 0, z), 84)) for z in (132, 162, 184)]
    b = [s.model(bush(k, .8, .6, .06, 'salve', dense=1.8)) for k in range(3)]; place_mix(s, b, L.scatter(rng, 1500, (-90, 14, 4, 130), lambda x, z, y: (y > 12)*(np.abs(x+13-5*np.sin(z/17)) > 2.2)*(nfbm(x/14, z/14, 0, 3, 5) > .5)*1., (.3, 1.2), .4), .15, 3); meadow(s, L, rng, (-9, 0, -4), (4, 0, 40), lambda x, z, y: (y > 12)*smooth(1.1, 2.2, np.abs(x+13-5*np.sin(z/17))), 26, 2600, .24, colours=((.86, .45, .62), (1, 1, 1), (.98, .85, .4)), flower=.5, tint=(1.05, 1.0, .85))
    y = lambda x, z: float(L.y(x, z)); s.place(dressed('villager', 'walk', .15, seed=1, col=(.7, .3, .2)), T((-10.3, y(-10.3, 5.2), 5.2), 8)); s.place(quadruped('ram'), L.on(-15.6, 11.5, 60), (.95, .92, .86)); s.place(quadruped('ram'), L.on(-17.4, 14, 110, .8), (.9, .86, .78)); [s.place(fence(2.4, 1., k), T((-6.6+.25*k, y(-6.6+.25*k, 5+2.45*k)-.05, 5+2.45*k), 84)) for k in range(7)]
    s.add('chalk', cliffrock(5, 3, (2.2, 1.2, 1.8)), T((-15.5, y(-15.5, 6), 6), 40)); massif(s, 'coast', 2400, 210, 5200, 1300, 5, (260, 90), -10, 1/700., 1.2, -1600)
    birds(s, (14, 35, 42), 14, 12, 1.4, (.97, .97, .96), 5, 60); s.light(sunD=sun(-118, 44), sunC=(12, 10.6, 8.6), zen=(.09, .28, .78), hor=(.6, .8, .95), glow=(.6, .5, .4), **cumulus(.44, 900, 2100, 1500), fogD=.0001, fogY=0, fogH=70, fogN=.3, cshade=1); s.look((-11.6, y(-11.6, -1)+2.9, -1), (9.5, 21.5, 90), 44); s.post = dict(ev=.05); return s

@shot('salzwind_nah', 2560, 1440)
def nah():
    """Harbour before the storm."""
    s = Scene(); mats(); rng = R(9); L = Land(lambda x, z: np.where(x < 0, 0, 0)+1.2-6*smooth(-2.2, 1.6, x+.8*np.sin(z/5)+1.2*(nfbm(x/3, z/3, 0, 3, 2)-.5))+.7*(nfbm(x/6, z/6, 0, 4, 1)-.5)+7*smooth(-9, -24, x), lambda x, z, y, ny: (smooth(-8, -13, x), 0*x, smooth(.7, .1, y), smooth(.0, .5, y)*smooth(-7, -5, x))); s.add('coast', L.mesh((0, 20), 160, 520, 1.9, .06)); s.add('water', sheet(0, (20, 60), 1500, 460, L, 1.3)); s.light(watOn=1, watY=0, waveA=.2, waveS=4.5, watA=(.3, .07, .055), watS=(.01, .05, .055))
    s.place(jetty(24, 3., 1.15, 5), T((2.6, 0, 9.5), 8)); s.place(jetty(9, 2, 1.1, 5), T((7.4, 0, 18), 98)); s.place(ship(17, (1, .85, .75), (.8, .34, .25), 2, True), T((12.6, -.3, 25), 24, 1, 0, 3)); s.place(rowboat(4.4, (.45, .8, 1.1)), T((5.9, .04, 9.6), 12, 1, -3, 5)); s.place(rowboat(4, (1.3, .55, .4)), T((-.9, .06, 13.8), 170, 1, 2, -4)); s.place(rowboat(4.4, (1.2, 1.1, .8), False), T((-5.6, .72, 7.6), 70, 1, 0, 14))
    for k, (x, z, a, sd) in enumerate(((-12, 9, 84, 41), (-12.6, 17.4, 92, 42), (-11.2, 26, 100, 44), (-9.5, 35, 120, 43), (-19, 13, 90, 41), (-19.5, 22.5, 90, 44))):
        h = house(sd, 6, 6.8, 1+(k % 2), 2.6, 0, None, (1, 1, 1), .55, 'bluetile' if k % 3 else 'tile', None, frames=False); h.parts = [('whitewash' if n == 'plaster' else n, x_) for n, x_ in h.parts]; s.place(h, L.on(x, z, a, 1, -.3))
    rk = Model(); [rk.add('timber', beam((x, 0, z), (x, 2.2, z*.1), .08)) for x in (-1.9, 1.9) for z in (-.7, .7)]; [rk.add('timber', beam((-2.2, y, z), (2.2, y, z), .05)) for y, z in ((2.15, 0), (1.5, .22), (1.5, -.22))]; [rk.add('fish', ball(1, 2, (x, y-.2, z), (.05, .17, .02))) for y, z in ((2.15, 0), (1.5, .22), (1.5, -.22)) for x in np.arange(-1.7, 1.8, .24)]; s.place(rk, L.on(-4.4, 12.2, 72)); s.add('net', cloth((-7.6, 2.9, 14.6), (-6.4, 2.7, 18.2), (-6.1, .9, 18.4), (-7.2, .8, 14.4), .5, 20, 6, .1)); [s.add('timber', tube([(x, .4, z), (x, 3, z)], .06, 6)) for x, z in ((-7.6, 14.6), (-6.4, 18.2))]
    P = [('wanderer', 'walk', .1, 0, 1.75, 4.1, 10, 1.2), ('villager', 'talk', .8, 2, 4.0, 10.2, 250, 1.2), ('villager', 'patrol', .3, 1, 2.8, 10.6, 75, 1.2), ('villager', 'walk', .4, 5, 3.9, 15.8, 186, 1.2), ('villager', 'wave', .6, 7, 9.4, 18.2, 40, 1.15)]
    for kd, po, t, sd, x, z, a, y in P: s.place(dressed(kd, po, t, seed=sd), T((x, y, z), a))
    [s.place(o, T(p, a)) for o, p, a in ((barrel(), (1.2, 1.2, 7.4), 0), (crate(.62), (1.25, 1.2, 8.4), 14), (basket((.75, .8, .85), 2, .3), (1.3, 1.82, 8.4), 0), (sack(1), (4.3, 1.2, 7.9), 0), (sack(2), (4.5, 1.2, 8.4), 60), (crate(.55), (4.1, 1.2, 13.4), 30), (barrel(), (4.6, 1.2, 13), 0))]; mill = sailmill((.86, .3, .2)); s.place(mill, L.on(-27, 30, 118, 1.1)); s.place(sailmill((.9, .7, .25)), L.on(-31, 52, 125, 1.1)); s.place(lamppost(3, True), T((.75, 1.15, 10.6), 0))
    s.add('chalk', pillar(24, 13, 4, 120, 80, .7, .1, 1., .6), T((52, -6, 150))); s.place(lighthouse(30), T((52, 17.4, 150))); s.add('chalk', pillar(34, 9, 9, 100, 80, .5, .2, 1., .6), T((92, -7, 120))); c = cloth((0, 0, 0), (0, 1.5, 0), (2.3, 1.2, .9), (2.4, .1, .7), 0, 18, 3, .12, 2); s.add('cloth', c.tint((.75, .22, .16)), T((1.05, 3.6, 13.9))); s.add('timber', tube([(1.05, 1, 13.9), (1.05, 5.3, 13.9)], .05, 6)); birds(s, (6, 7, 22), 9, 6, 1.4, (.96, .96, .95), 8, 100)
    s.light(sunD=sun(-64, 13), sunC=(12, 7.6, 4.4), zen=(.1, .16, .27), hor=(.36, .42, .5), glow=(.9, .5, .25), anti=(.2, .22, .3), skyK=2., c0=(700, 2200, .74, 1500), c0b=(.005, .16, 0, 1.6), cloudC=(.75, .77, .84), cAmbLo=(.2, .23, .3), cAmbHi=(.4, .43, .52), fogD=.0011, fogY=0, fogH=30, fogN=.8, fogS=30, cshade=0); s.look((1.4, 2.75, .3), (2.6, 3.35, 14), 52, .006, 8); s.post = dict(ev=0.); return s
