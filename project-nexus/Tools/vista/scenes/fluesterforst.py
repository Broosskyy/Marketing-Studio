"""Fluesterforst with the tree town Lindenhall. Region 2."""
from elven import *
from post import mark
STREAM = curve([(-6, -30), (-3, 0), (4, 26), (-5, 52), (6, 84), (2, 130), (14, 200)], 8)
def height(x, z): d, _ = segd(x, z, STREAM); w = 9+5*nfbm(z/30, 0*z, 0, 2, 3); return -.5+26*smooth(w, w+58, d)+5*(nfbm(x/24, z/24, 0, 5, 2)-.5)*smooth(3, 14, d)+1.*(nfbm(x/4, z/4, 0, 3, 8)-.5)-1.1*smooth(5, 1.5, d)
def mask(x, z, y, ny): d, _ = segd(x, z, STREAM); return 1-smooth(.42, .7, nfbm(x/7, z/7, 0, 4, 21))*.55, 0*x, smooth(6, 2.5, d), 0*x
def stage(s): basics(); town_mats(); folk_mats(); forest_mats(); return Land(height, mask)
def ferns(s, L, rng, area, n, keep=None): f = [s.model(fern(k, .8, 14)) for k in range(3)]; place_mix(s, f, L.scatter(rng, n, area, keep or (lambda x, z, y: smooth(3, 6, segd(x, z, STREAM)[0])*(nfbm(x/6, z/6, 0, 3, 4) > .47)), (.6, 1.5), .3, .05), .18, 1)
def stones(s, L, rng, area, n, sc=(.2, 1.3), keep=None): f = [s.model(Model(('mossrock', rock(3, k, (1, .75, 1.1))))) for k in range(4)]; place_mix(s, f, L.scatter(rng, n, area, keep or (lambda x, z, y: smooth(9, 4, segd(x, z, STREAM)[0])), sc, .6, .2), .12, 2)

@shot('fluesterforst_weit', 2560, 1280)
def weit():
    s = Scene(); L = stage(s); rng = R(2); s.add('moss', L.mesh((0, 60), 460, 520, 1.8, .1)); s.add('water', sheet(-.75, (0, 60), 230, 200, L, .5)); s.light(watOn=1, watY=-.75, waveA=.02, waveS=.6)
    G = [s.model(giant(k, 62+6*k, 3.1+.3*k)) for k in range(3)]; M = L.scatter(rng, 1500, (-230, 230, 24, 400), lambda x, z, y: np.where((np.abs(x-2-z*.03) > 50+z*.02) & (np.hypot(x-10, z-215) > 62), 1, 0), (.72, 1.12), mind=20, sink=1.2); place_mix(s, G, M, .12, 1)
    home = [(-29, 56, 2.95, 0), (33, 78, 3.2, 1), (-34, 116, 3.1, 2), (34, 142, 3., 0)]; Y_ = [18, 22, 25, 29]   # trees that carry houses
    for k, (x, z, r, g) in enumerate(home):
        y = float(L.y(x, z))-1.2; s.place(G[g], T((x, y, z), k*70)); s.place(treehouse(r*.92, 7.6, 1+(k % 2), k, top='goldroof' if k == 2 else 'leafroof'), T((x, Y_[k], z), [130, 40, 140, 30][k])); s.place(treehouse(r*.8, 5.6, 1, k+5), T((x, Y_[k]+12.5, z), 90*k)); s.place(spiral(r*.8, r*.8+1.5, Y_[k], Y_[k]+12.4, 1.6, k), T((x, 0, z))); s.place(spiral(r*1., r+1.6, y+3, Y_[k], 1.4, k*2), T((x, 0, z)))
    for a, b, sg in (((-22.6, 18, 59), (26.4, 22, 74.6), 4.6), ((27.6, 22, 83), (-27.6, 25, 112), 5.4), ((-27, 25, 119), (27, 29, 139), 4.8)): s.place(ropebridge(a, b, 1.5, sg, seed=int(a[2]))); p = np.linspace(0, 1, 11)[1:-1]; [s.place(teardrop(1.6, .25), T(np.array(a)*(1-q)+np.array(b)*q+[0, 1.05-4*q*(1-q)*sg, 0])) for q in p]
    s.place(giant(9, 132, 8.2, 'whitebark', 'goldleaf', 1.0, 170000, 19, .34, .42, 11, .55, 160, 8.6), T((10, float(L.y(10, 215))-2, 215)))   # the First Lime Tree, landmark
    s.place(treehouse(8, 15.5, 2, 11, top='goldroof', lamps=14), T((10, 30, 215), 180)); s.place(treehouse(7, 12, 1, 12, lamps=10), T((10, 48, 215), 180))
    # where we stand: a deck with two people, a pavilion, a branch above
    s.add('pale', lathe([(.01, 0), (5.2, 0), (5.3, -.14), (5.1, -.4), (3, -.8)], 60).at(-3.6, 19.2, 6.5)); s.place(rail(5.05, 104, 440), T((-3.6, 19.2, 6.5))); s.place(ropebridge((-5.2, 19.2, 11.3), (-23, 18, 51), 1.5, 2.6, seed=9)); s.place(dressed('ranger', 'idle_hero', .5, seed=6, col=(.2, .3, .16)), T((-3.5, 19.2, 9.2), 12)); s.place(dressed('wanderer', 'point', .6, seed=0), T((-2.35, 19.2, 9.6), 20)); s.place(pavilion(1.25, 2.4, 6, roof=1.7), T((-6.7, 19.2, 8.2)))
    br = s.model(broadleaf(5, 9, .2, .1, .6, 1.5, .11, green='elfleaf', n1=14, n2=9, n3=8)); s.place(br, T((-13.5, 23.4, 8.5), 30, 1, 0, -62)); s.place(br, T((10.4, 27.5, 10.5), 200, .8, 0, 82))
    ferns(s, L, rng, (-60, 60, 20, 120), 2600); stones(s, L, rng, (-20, 24, 10, 160), 420, (.4, 2.4)); birds(s, (12, 40, 90), 8, 14, 1.2, (.95, .95, .92), 3, 40)
    s.light(sunD=sun(-58, 34), sunC=(15, 12.2, 7.6), zen=(.2, .42, .72), hor=(.72, .82, .74), glow=(.9, .75, .35), fogD=.0027, fogY=0, fogH=34, fogC=(.93, .98, .93), fogN=.5, fogS=26, fogG=.62, fogFar=700, **cumulus(.4)); s.look((-1.2, 21.5, .6), (3.4, 28.2, 60), 50); s.post = dict(ev=-.1, denoise=2.5); return s

@shot('fluesterforst_nah', 2560, 1440)
def nah():
    """Forest floor below Lindenhall at dusk, lanterns and fireflies."""
    s = Scene(); L = stage(s); rng = R(5); s.add('moss', L.mesh((0, 12), 220, 620, 2.2, .05)); s.add('water', sheet(-.75, (0, 40), 90, 160, L, .5)); s.light(watOn=1, watY=-.75, waveA=.012, waveS=.5)
    G = [s.model(giant(k, 62+6*k, 3.1+.3*k)) for k in range(3)]; P = [(-12.5, 15, 0, 1.), (13.5, 21, 1, .95), (-15, 38, 2, .95), (17, 47, 0, 1), (-13, 66, 1, 1), (14, 78, 2, 1.1), (-30, 30, 1, .9), (33, 34, 2, .9), (-32, 60, 0, 1), (36, 66, 1, 1), (0, 110, 0, 1.2), (-26, 100, 2, 1.1), (28, 105, 1, 1.1)]
    for x, z, g, q in P: s.place(G[g], L.on(x, z, x*31, q, -1.))
    for k, (x, z, y, r) in enumerate(((-12.5, 15, 11, 2.9), (13.5, 21, 13, 3.), (-15, 38, 15, 2.9), (17, 47, 12, 3), (-13, 66, 17, 3.1))): s.place(treehouse(r, 6.8, 1, k, top='goldroof' if k == 3 else 'leafroof', lamps=10), T((x, float(L.y(x, z))+y-3, z), 90*k)); k < 4 and s.place(spiral(r*1.12, r*1.12+1.5, float(L.y(x, z))+1.2, float(L.y(x, z))+y-3, .9, 2.4+k), T((x, 0, z)))
    s.place(ropebridge((-6.6, 10.2, 18), (7.6, 12.2, 21), 1.5, 1.9, seed=3)); s.place(ropebridge((-9, 14.6, 40), (11, 11.6, 45), 1.5, 2.2, seed=4))
    PV = (5.6, 12.); s.place(pavilion(2.3, 2.9, 8), L.on(*PV, 20, 1, -.1)); s.place(bench(1.5), L.on(5.6, 13.1, 170, 1, .27))
    for x, z in ((-2.6, 4.2), (3.6, 6.2), (-3.4, 9.6), (2.9, 16.5), (-3.2, 21.5), (3.2, 27), (-2.8, 33)): y = float(L.y(x, z)); s.add('pale', tube([(x, y-.1, z), (x+.1, y+1.3, z), (x+.35*np.sign(-x), y+2.1, z), (x+.62*np.sign(-x), y+1.98, z)], [.05, .04, .03, .015], 7)); s.place(teardrop(1.25, .12), T((x+.62*np.sign(-x), y+1.98, z)))
    st = [s.model(Model(('mossrock', rock(3, 30+k, (.62, .3, .55))))) for k in range(3)]; [s.place(st[k % 3], T((x, -.72+.06*(k % 2), z), k*50)) for k, (x, z) in enumerate(((-2.6, 7.6), (-1.7, 8.3), (-.7, 8.9), (.4, 9.4), (1.5, 9.9), (2.5, 10.6)))]
    s.place(dressed('wanderer', 'walk', .1, seed=0, tool='lantern'), T((.35, -.44, 9.35), 48)); s.place(dressed('ranger', 'wave', .8, seed=6, col=(.2, .32, .18)), L.on(3.0, 10.2, 236, 1, .05)); s.place(dressed('mage', 'sit', .2, seed=0, col=(.35, .4, .3), tool=''), L.on(5.6, 13.0, 200, 1, .27)); deer = s.model(quadruped('deer')); s.place(deer, L.on(-6.2, 13.5, 116), (.62, .42, .27)); s.place(deer, L.on(-7.6, 15.6, 80, .82), (.6, .44, .3))
    ferns(s, L, rng, (-18, 18, 1, 50), 2600); stones(s, L, rng, (-9, 9, 0, 60), 300, (.15, .8)); mu = [s.model(mushroom(.16+.05*k, .09+.02*k, .018, .5, k)) for k in range(3)]; place_mix(s, mu, L.scatter(rng, 500, (-9, 9, 2, 22), lambda x, z, y: (nfbm(x/2, z/2, 0, 2, 31) > .62)*1., (.6, 1.5)), .15)
    meadow(s, L, rng, (0, 0, 0), (0, 0, 20), lambda x, z, y: smooth(2.8, 4.4, segd(x, z, STREAM)[0])*(nfbm(x/5, z/5, 0, 3, 14) > .44), 16, 1500, .2, flower=.35, colours=((.75, .8, 1), (1, 1, 1), (.8, .6, 1)), tint=(.8, .95, .8))
    p = np.stack([rng.uniform(-9, 9, 130), rng.uniform(.1, 5, 130), rng.uniform(3, 34, 130)], 1); p[:, 1] += np.maximum(L.y(p[:, 0], p[:, 2]), -.6); s.add('firefly', many(ico(0).at(scale=.013), [T(q) for q in p]))
    s.light(sunD=sun(18, -2), sunC=(0, 0, 0), zen=(.07, .18, .42), hor=(.2, .38, .5), glow=(.7, .5, .3), skyK=1.0, starA=.3, fogD=.011, fogY=-1, fogH=16, fogC=(.86, .96, .97), fogN=.8, fogS=9, fogFar=400); mark(s, L.on(-3.3, 7.3, 152)); s.look((-.55, 1.45, 1.2), (.7, 2.75, 14), 50, .01, 8.2); s.post = dict(ev=-.6, bloom=.1, denoise=2.2); return s
