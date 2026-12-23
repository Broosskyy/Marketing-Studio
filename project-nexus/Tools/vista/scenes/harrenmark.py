"""Harrenmark: meadow kingdom around the bridge town Eichfurt. Region 1, also the stage of the classic fantasy opening."""
from post import *

RIVER = curve([(-620, 760), (-330, 520), (-190, 360), (-60, 262), (60, 214), (190, 206), (330, 150), (470, 20), (640, -160)], 10); PATHW = curve([(-3, -14), (0, 6), (6, 34), (-6, 80), (-34, 130), (-30, 176), (-12, 214), (6, 262), (24, 300), (44, 330)], 8); FAR_ROAD = curve([(44, 330), (90, 372), (150, 420), (230, 470), (330, 560), (420, 740)], 8)
CH = np.array([165., 372.])   # castle hill
def height(x, z):
    r = np.hypot(x, z); d, _ = segd(x, z, RIVER); y = 3.4+9*(nfbm(x/260+3, z/260, 0, 4, 3)-.5)+34*smooth(900, 2400, np.hypot(x, z-200))*nfbm(x/700+1, z/700, 0, 4, 9)
    y = y+37*np.exp(-((x+6)/72)**2-(np.where(z > -4, z+4, 0)/47)**2)+1.2*(nfbm(x/22, z/22, 0, 3, 5)-.5)*smooth(6, 30, r)+24*smooth(120, 420, -x)*smooth(-100, 300, z)*nfbm(x/300, z/300, 0, 3, 8)
    c = np.hypot(x-CH[0], (z-CH[1])*1.1)*(1+.25*(nfbm(x/45, z/45, 0, 3, 2)-.5)); k_ = smooth(100, 50, c); k_ = np.where(k_ < 1, (np.floor(k_*4+nfbm(x/16, z/16, 0, 3, 7)*1.6)/4*.45+k_*.55), 1); y = y+(43-y)*np.clip(k_, 0, 1)*smooth(104, 88, c)+5*(nfbm(x/8, z/8, 0, 4, 4)-.5)*smooth(104, 84, c)*smooth(44, 60, c)
    town = smooth(95, 60, np.hypot((x-52)*.8, z-330)); y = y*(1-town*.85)+town*.85*(6.5+(z-300)*.045); y = np.minimum(y, -2.6+(d-7)*.36*(1+.3*nfbm(x/14, z/14, 0, 2, 1))+0*x) if False else y+(np.minimum(y, -2.8+np.maximum(d-10, 0)*.42)-y)*smooth(52, 24, d); return y
def fieldid(x, z): a = .5; u, v = x*math.cos(a)+z*math.sin(a), -x*math.sin(a)+z*math.cos(a); w = 74+0*u; q = np.floor(u/w); return q*7+np.floor((v+13*np.sin(q*5))/118)*13, np.minimum(np.abs((u/w) % 1-.5), np.abs(((v+13*np.sin(q*5))/118) % 1-.5))
def crop(x, z, y):
    """Fields only on the gentle ground beyond the river. 0 none, 1 wheat, 2 dark, 3 meadow."""
    i, e = fieldid(x, z); k = np.array([1, 2, 3, 2, 1, 3, 2, 1, 4, 2])[(vnoise(i*1.7+.5, i*.31)*997).astype(int) % 10]; ok = (np.hypot(x, z) > 95) & (np.hypot((x-60)*.8, z-330) > 104) & (np.hypot(x-CH[0], z-CH[1]) > 128) & (segd(x, z, RIVER)[0] > 32) & (z < 1500) & (e < .478); return np.where(ok & (nfbm(x/420+5, z/420, 0, 2, 6) > .4), k, 0)
def mask(x, z, y, ny):
    p = np.minimum(segd(x, z, PATHW)[0]-1.1, segd(x, z, FAR_ROAD)[0]-1.6); d, _ = segd(x, z, RIVER); town = smooth(74, 52, np.hypot((x-52)*.8, z-330)); c = crop(x, z, y); soft = smooth(.48, .43, fieldid(x, z)[1])*smooth(32, 42, d); c = np.where((c == 4) & (np.hypot(x, z) < 330), 1, c); return 1-.0*x, np.maximum(smooth(1.1, -.2, p), np.maximum(town*.9, np.where(c == 4, .85, 0)*soft)), np.maximum(smooth(17, 12, d)*.7*(y < 1.2), np.where(c == 2, .42, 0)*soft), np.where(c == 1, 1., 0)*soft

def stage(s, seed=0, lit=.12, detail=1):
    basics(); town_mats(); folk_mats(); mat('land', 'ground', '66803a', '86704f', '8f8878', e='b6924a', power=.95, k=(.78, 1, .05), scale=.22, bump=1.1, rough=.95, spec=.25); mat('range', 'ground', '46583c', '55544a', '62666c', e='e4ebf4', power=.6, k=(.93, 0, .001), scale=.004, bump=.6, rough=.95, spec=.1); mat('rockgrey', 'rock', '9a9484', '736c5e', '5f7034', k=(.5, .5, .5, .8), scale=.6, bump=1.3)
    return Land(height, mask)
def town(s, L, lit=.12, near=False):
    rng = R(4); V = [s.model(house(k, 6.4+(k % 3)*.7, 7.6+(k % 2)*1.4, 2+(k % 5 == 1), wall=[(1, 1, 1), (1, .93, .78), (.95, .84, .72), (.9, .95, .88), (1, .88, .8)][k % 5], lit=lit, top='tile' if k % 4 else 'slate', shop=k % 3 == 0)) for k in range(7)]; P = []
    for ring_, (rr, n) in enumerate(((15, 7), (26, 12), (37, 17), (48, 22), (59, 27))):
        for k in range(n):
            a = (k+.5*(ring_ % 2)+rng.normal(0, .06))/n*2*pi; x, z = 52+math.sin(a)*rr*1.25, 330+math.cos(a)*rr; gap = min(abs((a-g+pi) % (2*pi)-pi)*rr for g in (3.75, .9))
            if gap < 4.6 or segd(np.array(x), np.array(z), RIVER)[0] < 19: continue
            P.append((x, z, math.degrees(math.atan2(52-x, 330-z))+rng.normal(0, 7)+(0 if rng.random() < .8 else 90)))
    for x, z, a in P: s.place(V[rng.integers(len(V))], T((x, float(L.y(x, z))-.15, z), a, rng.uniform(.95, 1.08)), np.full(3, rng.uniform(.9, 1.06)))
    ch = Model(('stone', box(9, 9, 20)), ('stone', box(6, 17, 6, (0, 0, -12)))).put(gable(20.6, 9, 7, top='slate'), T((0, 9, 0), 90)); ch.add('slate', lathe([(.02, 13), (1.6, 6.5), (4.6, 0)], 4, smooth=False).at(0, 17, -12, 45)); [ch.put(window(1., 3.4, lit > 0, None, True, 0, 'trimstone', 2), T((q*4.5, 3.4, z), q*90)) for q in (-1, 1) for z in (-7, -2.5, 2, 6.5)]; ch.put(window(1.4, 2.4, 0, None, True, 0, 'trimstone'), T((0, 12.5, -15), 180)); s.place(ch, L.on(66, 346, 160, 1, -.3)); return V

@shot('harrenmark_weit', 2560, 1280)
def weit():
    s = Scene(); L = stage(s); rng = R(1); cam = (2.4, 0, -9.); cy = float(L.y(cam[0], cam[2]))+3.4; s.add('land', L.mesh((0, 20), 3600, 820, 3.0, .012)); s.add('water', sheet(0, (60, 260), 1400, 260, L, 0)); s.light(watOn=1, watY=0, waveA=.035, waveS=1.6)
    town(s, L); s.place(castle(0, .1), T((CH[0], 40.2, CH[1]), 205)); s.place(bridge(3, 9.5, 5, 4.2), T((-23, 0, 196), math.degrees(math.atan2(22, 42))))
    for x, z, a in ((-150, 250, 150), (-205, 300, 165), (262, 262, 190)): s.place(windmill(ang=20+x), L.on(x, z, a, 1.15))
    s.place(watermill(lit=.2), L.on(86, 231, 15)); V = [house(20+k, 7, 9, 1, rh=5, top='thatch', base='stone' if k else None, lit=.1) for k in range(2)]
    for x, z, a in ((-120, 170, 60), (-138, 190, 150), (-96, 158, 20), (190, 236, 100), (240, 180, 30), (-250, 420, 10), (-330, 330, 80)): s.place(V[int(x) % 2], L.on(x, z, a, 1, -.1))
    # woods: closed on the hills, single trees and hedges between the fields, bushes along the river
    far = woods(s, seed=30); fir = farfirs(s, seed=40); free = lambda x, z: (np.hypot((x-52)*.8, z-330) > 80) & (np.hypot(x-CH[0], z-CH[1]) > 60) & (np.hypot(x, z) > 95) & (segd(x, z, PATHW)[0] > 7) & (segd(x, z, FAR_ROAD)[0] > 7)
    def wood(x, z, y): f = nfbm(x/210+2, z/210, 0, 4, 12); dr = segd(x, z, RIVER)[0]; k = smooth(.53, .58, f+.16*smooth(500, 1400, np.hypot(x, z))-.1*(np.abs(x-60) < 130)*(z < 520)); return np.where((dr > 17) & free(x, z) & (crop(x, z, y) == 0), np.maximum(k, np.where(dr < 27, .28, .012)), 0)
    M = L.scatter(rng, 70000, (-1000, 1000, 60, 1500), wood, (.75, 1.3), mind=6.2, sink=.3); q = nfbm(M[:, 0, 3]/160, M[:, 2, 3]/160, 0, 3, 77) > .54; place_mix(s, far, M[~q], .17, 2); place_mix(s, fir, M[q], .15, 4)
    i = L.scatter(rng, 9000, (-520, 560, 90, 900), lambda x, z, y: np.where((fieldid(x, z)[1] > .474) & (crop(x+4, z+4, y)+crop(x-4, z-4, y) > 0) & (segd(x, z, RIVER)[0] > 26), .7, 0), (.16, .4), mind=2.6); place_mix(s, far, i, .16, 3)
    i = L.scatter(rng, 1500, (CH[0]-110, CH[0]+110, CH[1]-110, CH[1]+110), lambda x, z, y: np.where((np.hypot(x-CH[0], z-CH[1]) > 58) & (np.hypot(x-CH[0], z-CH[1]) < 108) & (np.hypot((x-52)*.8, z-330) > 74), .32, 0), (.35, .8), mind=4, sink=.3); place_mix(s, far+fir, i, .16, 6)
    wh = [s.model(wheat(k, 4.4, 900, 1.05)) for k in range(3)]; near_ = lambda x, z, y: np.where(((lambda c: np.where((c == 4) & (np.hypot(x, z) < 330), 1, c))(crop(x, z, y)) == 1) & (fieldid(x, z)[1] < .46), 1, 0); place_mix(s, wh, L.scatter(rng, 26000, (-230, 280, 88, 330), near_, (.9, 1.15), mind=2.4), .12, 8)
    big = s.model(broadleaf(3, 14.5, .52, .24, .74, 2.6, .19, n1=20, n2=12, n3=9, lean=.08)); s.place(big, L.on(-11.8, 9., 40, 1.05)); near = oaks(s, 2, 1, (8, 11), 60); [s.place(near[k % 2], L.on(x, z, x*9, q)) for k, (x, z, q) in enumerate(((36, 44, .9), (47, 60, 1.1), (-40, 52, .95), (-56, 70, 1.1), (30, 88, .8)))]
    b = [s.model(bush(k, .9, 1., dense=1.8)) for k in range(2)]; place_mix(s, b, L.scatter(rng, 150, (-46, 50, 12, 100), lambda x, z, y: np.where(segd(x, z, PATHW)[0] > 4.5, .5, 0), (.6, 1.4)), .12, 5)
    pd = lambda x, z: segd(x, z, PATHW)[0]; meadow(s, L, rng, cam, (6, 0, 60), lambda x, z, y: smooth(1., 2.1, pd(x, z)), 30, 2600, .27)
    [s.place(fence(2.4, 1., k), T((x, float(L.y(x, z))-.06, z), 90+a)) for k, (x, z, a) in enumerate([(6.6+.3*q+.04*q*q, 5+2.3*q, 9+3*q*.5) for q in range(9)])]; s.place(signpost(2.5, ((8, 1.), (-70, .8), (150, .7))), L.on(3.4, 7.2, 0)); s.place(R_ := rock(4, 2, (.8, .5, .7)), None) if False else None
    s.place(dressed('wanderer', 'walk', .12, seed=0), L.on(-.15, 3.4, 8)); s.place(quadruped('horse', walk=.12), L.on(2.9, 3.4, 16), (.5, .33, .2)) if False else None
    massif(s, 'range', 7200, 1650, 19000, 5200, 3, (420, 150), 20, 1/1900., 1.5, 600, 0, lambda x: .62+.55*np.exp(-((x+.1)/.16)**2), 760); massif(s, 'range', 4200, 520, 13000, 2600, 8, (300, 110), 10, 1/950., 1.2, -900, 0, None, 1400)
    birds(s, (22, cy+9, 70), 9, 9, 1.1); s.light(sunD=sun(-72, 23), sunC=(10.5, 8.2, 5.4), zen=(.12, .31, .8), hor=(.6, .72, .88), glow=(.9, .55, .28), glowP=5, **cumulus(.47, 1100, 2600, 2100), fogD=.00013, fogY=0, fogH=90, fogC=(.97, .98, 1.), fogN=.6, fogS=120, cshade=1)
    s.look((cam[0], cy, cam[2]), (19, cy-15.5, 90), 37); s.post = dict(ev=.1); return s

def garland(s, a, b, n=14, sag=.8, col='lampglow'):
    """Cord with small lights."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, n+2)[1:-1, None]; p = a*(1-t)+b*t; p[:, 1] -= (4*t*(1-t))[:, 0]*sag; s.add('rope', rope(a, b, sag, .008, 20)); s.add('fairy', many(ico(1).at(scale=.028), [T(q-[0, .05, 0]) for q in p]))
@shot('harrenmark_nah', 2560, 1440)
def nah():
    """Eichfurt, market square at blue hour."""
    s = Scene(); basics(); town_mats(); folk_mats(); rng = R(3); mat('rockgrey', 'rock', '8f8a7d', '6c675b', '55682c', k=(.5, .5, .5, .8), scale=.4); mat('fairy', 'flat', 'ffffff', e='ffa04c', power=20, light=True, bump=0); mat('grassy', 'ground', '4f6a2e', '6b583e', '8a8478', k=(.6, 1, .05), scale=.3)
    x, z = np.meshgrid(np.linspace(-40, 40, 160), np.linspace(-14, 90, 200)); s.add('cobble', grid_mesh(x, .06*(nfbm(x/5, z/5, 0, 3, 2)-.5)+.0*z+.012*np.maximum(z-30, 0)**1.15, z, np.stack([x, z], 2)))
    H_ = [(-11.6, 4, 90, 1, 3), (-12.2, 12.4, 93, 2, 2), (-12.6, 21., 86, 5, 3), (-9.8, 30.5, 118, 6, 2), (-1.6, 36.2, 178, 4, 3), (12.2, 4.2, 270, 7, 2), (12.8, 12.8, 266, 8, 3), (12.2, 21.4, 272, 3, 2), (13.6, 30, 250, 9, 3), (-3.4, 47, 172, 10, 3), (15, 41, 215, 11, 2), (-12, 41, 140, 12, 3)]
    for k, (x, z, a, sd, fl) in enumerate(H_): s.place(house(sd, 7.2+(sd % 3)*.5, 8.2, fl, lit=.62, shop=k % 2 == 0, wall=[(1, 1, 1), (1, .9, .72), (.92, .82, .7), (.86, .92, .84), (1, .84, .74)][sd % 5], top='tile' if sd % 4 else 'slate'), T((x, 0, z), a))
    s.place(castle(0, .55), T((30, 34, 128), 205)); s.add('rockgrey', pillar(38, 44, 3, 120, 60, .5, 0, 1., .55, 1.), T((30, -3, 128)))
    for k, (x, z, a, c, g) in enumerate(((-6.6, 8.6, 62, (.72, .2, .15), 0), (-6.9, 13.8, 88, (.2, .36, .5), 1), (-5.6, 19.4, 120, (.75, .55, .15), 2), (6.9, 9.4, 292, (.25, .42, .25), 0), (7.2, 15., 268, (.6, .25, .4), 2), (5.4, 21, 235, (.7, .3, .12), 1))): s.place(stall(k+3, 2.9, 1.7, c, g, True), T((x, 0, z), a))
    s.place(well(), T((.9, 0, 17.4), 20)); lind = s.model(broadleaf(8, 9.5, .34, .3, .6, 1.5, .13, n1=17, n2=10, n3=8)); s.place(lind, T((-1.2, .1, 24.5))); s.add('stone', lathe([(1.9, 0), (1.9, .55), (1.5, .6), (1.4, .3), (.01, .3)], 30).at(-1.2, 0, 24.5))
    [s.place(lamppost(), T(p, a)) for p, a in (((-3.9, 0, 5.2), 0), ((4.6, 0, 12.2), 180), ((-3.8, 0, 17.4), 0), ((3.9, 0, 26), 180))]; [s.place(bracketlamp(), T((x, 3., z), a)) for x, z, a in ((-7.9, 6.4, 90), (8.2, 6.6, 270), (8.6, 17, 270))]
    for a, b, g in (((-8, 5.6, 6), (8.4, 5.9, 9), 1.5), ((8.4, 5.9, 9), (-8.2, 5.8, 15), 1.5), ((-8.2, 5.8, 15), (8.4, 5.6, 21), 1.4), ((8.4, 5.6, 21), (-7, 5.6, 28), 1.3)): garland(s, a, b, 22, g)
    P = [('wanderer', 'walk', .12, 0, -1.15, 3.3, 6), ('villager', 'talk', 1., 1, -4.7, 9.4, 250), ('villager', 'talk', 2.2, 2, -3.9, 8.6, 60), ('knight', 'idle_hero', .4, 4, 3.3, 9.6, 215), ('mage', 'talk', .8, 0, 4.4, 8.9, 290), ('villager', 'walk', .3, 5, 1.5, 12.9, 186), ('ranger', 'walk', .15, 6, -1.6, 14.6, 20), ('villager', 'wave', .7, 3, 5.9, 14.8, 262), ('villager', 'idle', .2, 9, -5.3, 14.2, 268), ('villager', 'walk', .5, 7, 2.9, 20, 160), ('villager', 'talk', .3, 6, -2.7, 19.5, 150), ('villager', 'talk', 1.3, 11, -2.1, 18.8, 320), ('monk', 'walk', .2, 2, 2.6, 26, 190)]
    for kd, po, t, sd, x, z, a in P: s.place(dressed(kd, po, t, seed=sd), T((x, .02, z), a))
    s.place(quadruped('horse'), T((7.4, 0, 5.1), 200), (.42, .27, .16)); s.place(cart(True, 1), T((-7.6, 0, 3.6), 24)); [s.place(m_, T(p, a)) for m_, p, a in ((barrel(), (5.9, 0, 6.6), 0), (barrel(), (6.5, 0, 6.2), 30), (crate(.6), (5.5, 0, 6.), 12), (sack(1), (5.8, .6, 6.05), 0), (bench(), (3.1, 0, 17.6), 80))]
    s.place(banner(.9, 2.6, (.55, .1, .08)), T((-7.75, 5.6, 9.5), 90)); s.place(banner(.9, 2.6, (.12, .24, .45)), T((8.1, 5.6, 11.5), 270))
    s.light(sunD=sun(-28, -3.5), sunC=(0, 0, 0), zen=(.05, .1, .3), hor=(.34, .3, .44), glow=(1.25, .5, .2), glowP=2.4, glowH=5, anti=(.3, .25, .4), gnd=(.03, .03, .04), skyK=.3, starA=.6, c1=(3500, 3900, .42, 2600), c1b=(.0012, .3, 0, 3), cloudC=(.9, .62, .6), cAmbLo=(.35, .2, .25), cAmbHi=(.2, .2, .34), fogD=.0022, fogH=9, fogC=(.95, .95, .97), fogN=.6, fogS=14)
    mark(s, T((3.3, 0, 4.4), 205)); s.look((.35, 1.72, -1.9), (.45, 2.75, 16), 47, .012, 8.5); s.post = dict(ev=-.5, bloom=.08, denoise=1); return s
