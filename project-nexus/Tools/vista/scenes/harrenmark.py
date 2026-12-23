"""Harrenmark: meadow kingdom around the bridge town Eichfurt. Region 1, also the stage of the classic fantasy opening."""
from nature import *

RIVER = curve([(-620, 760), (-330, 520), (-190, 360), (-60, 262), (60, 214), (190, 206), (330, 150), (470, 20), (640, -160)], 10); PATHW = curve([(-3, -14), (0, 6), (6, 34), (-6, 80), (-34, 130), (-30, 176), (-12, 214), (6, 262), (24, 300), (44, 330)], 8); FAR_ROAD = curve([(44, 330), (90, 372), (150, 420), (230, 470), (330, 560), (420, 740)], 8)
CH = np.array([165., 372.])   # castle hill
def height(x, z):
    r = np.hypot(x, z); d, _ = segd(x, z, RIVER); y = 3.4+9*(nfbm(x/260+3, z/260, 0, 4, 3)-.5)+34*smooth(900, 2400, np.hypot(x, z-200))*nfbm(x/700+1, z/700, 0, 4, 9)
    y = y+17*np.exp(-((x+6)/64)**2-((z+4)/56)**2)+1.2*(nfbm(x/22, z/22, 0, 3, 5)-.5)*smooth(6, 30, r)+24*smooth(120, 420, -x)*smooth(-100, 300, z)*nfbm(x/300, z/300, 0, 3, 8)
    c = np.hypot(x-CH[0], (z-CH[1])*1.1)*(1+.25*(nfbm(x/45, z/45, 0, 3, 2)-.5)); y = y+(41-y)*smooth(108, 46, c)+4*(nfbm(x/9, z/9, 0, 4, 4)-.5)*smooth(110, 80, c)*smooth(40, 60, c)
    town = smooth(95, 60, np.hypot((x-52)*.8, z-330)); y = y*(1-town*.85)+town*.85*(6.5+(z-300)*.045); y = np.minimum(y, -2.6+(d-7)*.36*(1+.3*nfbm(x/14, z/14, 0, 2, 1))+0*x) if False else y+(np.minimum(y, -2.8+np.maximum(d-6, 0)*.42)-y)*smooth(46, 20, d); return y
def fieldid(x, z): a = .5; u, v = x*math.cos(a)+z*math.sin(a), -x*math.sin(a)+z*math.cos(a); w = 74+0*u; q = np.floor(u/w); return q*7+np.floor((v+13*np.sin(q*5))/118)*13, np.minimum(np.abs((u/w) % 1-.5), np.abs(((v+13*np.sin(q*5))/118) % 1-.5))
def crop(x, z, y):
    """Fields only on the gentle ground beyond the river. 0 none, 1 wheat, 2 dark, 3 meadow."""
    i, e = fieldid(x, z); k = np.floor(vnoise(i*1.7+.5, i*.31)*3.99); ok = (np.hypot(x, z) > 95) & (np.hypot((x-60)*.8, z-330) > 104) & (np.hypot(x-CH[0], z-CH[1]) > 128) & (segd(x, z, RIVER)[0] > 32) & (z < 1500) & (e < .478); return np.where(ok & (nfbm(x/420+5, z/420, 0, 2, 6) > .4), k, 0)
def mask(x, z, y, ny):
    p = np.minimum(segd(x, z, PATHW)[0]-1.1, segd(x, z, FAR_ROAD)[0]-1.6); d, _ = segd(x, z, RIVER); town = smooth(74, 52, np.hypot((x-52)*.8, z-330)); c = crop(x, z, y); return 1-.0*x, np.maximum(smooth(1.1, -.2, p), np.maximum(town*.9, np.where(c == 2, .85, 0))), smooth(13, 8, d)*.7*(y < 1.2), np.where(c == 1, 1., 0)

def stage(s, seed=0, lit=.12, detail=1):
    basics(); town_mats(); folk_mats(); mat('land', 'ground', '66803a', '86704f', '8f8878', e='c9a552', power=.95, k=(.72, 1, .05), scale=.22, bump=1.1, rough=.95, spec=.25); mat('range', 'ground', '5d7050', '6a6450', '8c8d92', e='e9eef5', power=.6, k=(.78, 0, .001), scale=.012, bump=1, rough=.95, spec=.1); mat('rockgrey', 'rock', '9a9484', '736c5e', '5f7034', k=(.5, .5, .5, .8), scale=.6, bump=1.3)
    return Land(height, mask)
def town(s, L, lit=.12, near=False):
    rng = R(4); V = [s.model(house(k, 6.4+(k % 3)*.7, 7.6+(k % 2)*1.4, 2+(k % 5 == 1), wall=[(1, 1, 1), (1, .93, .78), (.95, .84, .72), (.9, .95, .88), (1, .88, .8)][k % 5], lit=lit, top='tile' if k % 4 else 'slate', shop=k % 3 == 0)) for k in range(7)]; P = []
    for ring_, (rr, n) in enumerate(((17, 7), (31, 13), (45, 18), (59, 23))):
        for k in range(n):
            a = (k+.5*(ring_ % 2)+rng.normal(0, .06))/n*2*pi; x, z = 52+math.sin(a)*rr*1.25, 330+math.cos(a)*rr; gap = min(abs((a-g+pi) % (2*pi)-pi)*rr for g in (3.75, .9))
            if gap < 6.5 or segd(np.array(x), np.array(z), RIVER)[0] < 19: continue
            P.append((x, z, math.degrees(math.atan2(52-x, 330-z))+rng.normal(0, 7)+(0 if rng.random() < .8 else 90)))
    for x, z, a in P: s.place(V[rng.integers(len(V))], T((x, float(L.y(x, z))-.15, z), a, rng.uniform(.95, 1.08)), np.full(3, rng.uniform(.9, 1.06)))
    ch = Model(('stone', box(9, 9, 20)), ('stone', box(6, 17, 6, (0, 0, -12)))).put(gable(20.6, 9, 7, top='slate'), T((0, 9, 0), 90)); ch.add('slate', lathe([(.02, 13), (1.6, 6.5), (4.6, 0)], 4, smooth=False).at(0, 17, -12, 45)); [ch.put(window(1., 3.4, lit > 0, None, True, 0, 'trimstone', 2), T((q*4.5, 3.4, z), q*90)) for q in (-1, 1) for z in (-7, -2.5, 2, 6.5)]; ch.put(window(1.4, 2.4, 0, None, True, 0, 'trimstone'), T((0, 12.5, -15), 180)); s.place(ch, L.on(66, 346, 160, 1, -.3)); return V

@shot('harrenmark_weit', 2560, 1280)
def weit():
    s = Scene(); L = stage(s); rng = R(1); cam = (2.4, 0, -9.); cy = float(L.y(cam[0], cam[2]))+2.6; s.add('land', L.mesh((0, 20), 3600, 820, 3.0, .012)); s.add('water', sheet(0, (60, 260), 1400, 260, L, 0)); s.light(watOn=1, watY=0, waveA=.035, waveS=1.6)
    town(s, L); s.place(castle(0, .1), T((CH[0], 40.2, CH[1]), 205)); s.place(bridge(3, 9.5, 5, 4.2), T((-23, 0, 196), math.degrees(math.atan2(22, 42))))
    for x, z, a in ((-150, 250, 150), (-205, 300, 165), (262, 262, 190)): s.place(windmill(ang=20+x), L.on(x, z, a, 1.15))
    s.place(watermill(lit=.2), L.on(86, 231, 15)); V = [house(20+k, 7, 9, 1, rh=5, top='thatch', base='stone' if k else None, lit=.1) for k in range(2)]
    for x, z, a in ((-120, 170, 60), (-138, 190, 150), (-96, 158, 20), (190, 236, 100), (240, 180, 30), (-250, 420, 10), (-330, 330, 80)): s.place(V[int(x) % 2], L.on(x, z, a, 1, -.1))
    # woods: dense on the hills, single trees and hedges between the fields
    far = oaks(s, 3, .5, seed=30); fir = spruces(s, 2, .5, seed=40)
    def wood(x, z, y): f = nfbm(x/240+2, z/240, 0, 4, 12); return np.where((segd(x, z, RIVER)[0] > 18) & (np.hypot((x-60)*.8, z-330) > 92) & (np.hypot(x-CH[0], z-CH[1]) > 62) & (np.hypot(x, z) > 90) & (segd(x, z, PATHW)[0] > 7) & (segd(x, z, FAR_ROAD)[0] > 7) & (crop(x, z, y) == 0), smooth(.5, .62, f+.12*smooth(700, 1500, np.hypot(x, z))-.14*(np.abs(x-60) < 130)*(z < 520))+.012, 0)
    M = L.scatter(rng, 26000, (-1100, 1100, 60, 1700), wood, (.7, 1.25), mind=5.5); place_mix(s, far*2+fir, M, .16, 2, (.95, .97, .9))
    i = L.scatter(rng, 5200, (-520, 560, 90, 900), lambda x, z, y: np.where((fieldid(x, z)[1] > .474) & (crop(x+4, z+4, y)+crop(x-4, z-4, y) > 0) & (segd(x, z, RIVER)[0] > 26), .55, 0), (.18, .42), mind=3); place_mix(s, far, i, .16, 3)
    big = s.model(broadleaf(3, 13.5, .5, .2, .74, 1.5, .15, n1=19, n2=11, n3=8, lean=.1)); s.place(big, L.on(-15.5, 7.5, 40, 1.02)); near = oaks(s, 2, 1, (8, 11), 60); [s.place(near[k % 2], L.on(x, z, x*9, q)) for k, (x, z, q) in enumerate(((31, 33, .9), (42, 46, 1.1), (-34, 40, .95), (-48, 62, 1.1), (27, 70, .8), (-22, 84, .9)))]
    b = [s.model(bush(k, .9, 1.)) for k in range(2)]; place_mix(s, b, L.scatter(rng, 130, (-46, 50, 4, 90), lambda x, z, y: np.where(segd(x, z, PATHW)[0] > 4.5, .55, 0), (.6, 1.4)), .12, 5)
    pd = lambda x, z: segd(x, z, PATHW)[0]; meadow(s, L, rng, cam, (6, 0, 60), lambda x, z, y: smooth(1., 2.1, pd(x, z)), 30, 2600, .27)
    [s.place(fence(2.4, 1., k), T((x, float(L.y(x, z))-.06, z), 90+a)) for k, (x, z, a) in enumerate([(8.3+.18*q+.035*q*q, 1.5+2.3*q, 7+3*q*.5) for q in range(9)])]; s.place(signpost(2.5, ((8, 1.), (-70, .8), (150, .7))), L.on(5.2, 3.6, 0)); s.place(R_ := rock(4, 2, (.8, .5, .7)), None) if False else None
    s.place(dressed('wanderer', 'walk', .12, seed=0), L.on(1.1, 1.2, 8)); s.place(quadruped('horse', walk=.12), L.on(2.9, 3.4, 16), (.5, .33, .2)) if False else None
    massif(s, 'range', 5200, 1500, 15000, 4200, 3, (420, 150), 20, 1/1500., 1.5, 600, 0, lambda x: .75+.5*np.exp(-((x+.12)/.22)**2)); massif(s, 'range', 3300, 420, 9000, 2200, 8, (300, 110), 10, 1/800., 1.2, -900)
    birds(s, (22, cy+9, 70), 9, 9, 1.1); s.light(sunD=sun(-62, 21), sunC=(9.5, 7.3, 4.7), zen=(.17, .36, .78), hor=(.86, .8, .74), glow=(1., .62, .3), glowP=5, **cumulus(.42), fogD=.00016, fogY=0, fogH=70, fogC=(.98, .97, .95), fogN=.7, fogS=90, cshade=1)
    s.look((cam[0], cy, cam[2]), (18, cy-7.5, 90), 40); s.post = dict(ev=.1); return s
