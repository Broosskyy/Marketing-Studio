"""World: the Fold, ambiences (all circular, sample exact), weather, props, traversal."""
from sfx_vehicles import *


def stereo(n):
    return np.zeros((n, 2))


# ------------------------------------------------------------------ the fold
@clip('portal_open', gain=.95, kind='sfx')
def _(r, v):   # 4 s: reality rips like cloth, hangs, then drops open
    d = 4.
    n = N(d)
    t = T(d)
    k = 2.45
    u = np.clip(t / k, 0, 1)
    b = np.zeros(n)
    # fibres snapping, denser and denser
    rip = np.zeros(n)
    for s in rate_times(k, lambda q: 14 + 520 * (q / k) ** 2.4, r):
        f = r.uniform(900, 7500) * (1.3 - .5 * s / k)
        m = r.uniform(.002, .009)
        g = bp(white(N(m) + 40, r), f * .6, min(f * 1.7, 18000)) * dec(m + 40 / SR, m, .0002)[:N(m) + 40]
        add(rip, g, s, (.25 + .75 * (s / k) ** 1.2) * r.uniform(.2, 1.) ** 2)
    zz = tvf(white(n, r), 700 * 2 ** (2.6 * u ** 1.5 + .5 * wander(n, r, 9)), 2.6, 'bp') * np.where(t < k, u ** 1.4, 0) * (1 + .7 * wander(n, r, 55))
    b += 1.5 * nz(rip) + 1.1 * nz(zz)
    # glass harmonics bending upward against a sinking drone
    for m, z in ((74, 14), (79, 11), (86, 15), (62, 6)):
        f = mtof(m + z * u ** 2 + .5 * wander(n, r, 5))
        b += .11 * np.sin(2 * np.pi * phase(f, n) + .8 * np.sin(2 * np.pi * phase(f * 1.41, n))) * np.where(t < k, u ** 1.6, 0)
    dr = nz(tvf(saw(pts(d, [(0, 55), (k, 31)]), n) + saw(pts(d, [(0, 58.3), (k, 32)]), n), 120 + 900 * u ** 2, 2.5))
    b += .5 * dr * np.where(t < k, .2 + .8 * u, 0)
    b *= np.where((t > k - .07) & (t < k), .15, 2.1)            # held breath
    e = d - k
    ne = N(e)
    add(b, blast(r, e, 4, .08, (9000, 350), (500, 50, .9), (105, 27, 1.2, 1.7), .8, 3.6), k, 1.7)
    op = nz(sum(saw(mtof(q) * (1 + c), ne, r.random()) for q in (26, 38, 44, 50, 57, 63) for c in (-.006, .006)))
    op = tvf(op, pts(e, [(0, 200), (.08, 9000), (e, 500)], 'exp') * (1 + .3 * np.sin(2 * np.pi * phase(9, ne))), 1.8) * dec(e, 2.2, .01)
    add(b, nz(op), k, .8)
    add(b, debris(r, e, 90, .4, (1800, 9000), 'glass', .6), k)
    add(b, crush(debris(r, e, 60, .4, mat='vox', g=.35), 9000, 4), k + .05)
    return sat(nz(rev(nz(b), 'huge', .3, 9, 1, .8)), 2.)[:N(4.6)]


@clip('portal_loop', gain=.5, peak=-4, loop=True)
def _(r, v):
    d = 6.
    n = N(d)
    t = T(d)
    q = lambda f: np.round(f * d) / d
    y = sum(g * saw(q(mtof(m) * (1 + c)), n, r.random()) for m, g in ((26, 1), (33, .7), (38, .7), (44, .4), (51, .25)) for c in (-.005, .005))
    lf = np.sin(2 * np.pi * t / 3) + .5 * np.sin(2 * np.pi * t * 5 / 6 + 1)
    y = nz(ctile(lambda a, m: tvf(a, 420 * 2 ** (.9 * m), 3.), y, lf))
    air = pnoise(n, tilt(-1, 150, 9000, 1), r)
    air = ctile(lambda a, m: tvf(a, 1300 * 2 ** (1.1 * m), 3., 'bp'), air, np.roll(lf, n // 5))
    tear = np.zeros(n)
    for _ in range(150):
        m = r.uniform(.002, .02)
        f = r.uniform(1200, 6500)
        cadd(tear, bp(white(N(m) + 40, r), f * .7, f * 1.5) * dec(m + 40 / SR, m)[:N(m) + 40], r.integers(n), r.uniform(.1, 1) ** 2)
    vox = np.zeros(n)
    for i in range(24):
        cadd(vox, crush(pulse(mtof(62 + [0, 1, 6, 7, 12, 13][r.integers(6)]), N(.09), .25) * dec(.09, .09), 8000, 4), r.integers(n), r.uniform(.03, .12))
    gl = sum(np.sin(2 * np.pi * q(f) * t + 1.5 * np.sin(2 * np.pi * q(w) * t)) * (1 + .7 * np.sin(2 * np.pi * q(z) * t)) for f, w, z in ((1245, .5, .33), (1661, .67, .5), (2217, .83, .17)))
    x = y + .4 * nz(air) + .3 * nz(tear) + vox + .035 * gl
    x = .75 * x + .35 * cconv(x, ir('huge', 4))
    return sat(nz(x), 1.6, circ=True)


# ------------------------------------------------------------------ ambience kit
def bird(r, kind):
    """syrinx: fast glides with a second membrane"""
    if kind == 0:      # descending warble
        seq = [(i * .085, .07, 4200 - 230 * i + r.uniform(-150, 150), 5200 - 300 * i) for i in range(r.integers(4, 8))]
    elif kind == 1:    # two note call
        f = r.uniform(2600, 3300)
        seq = [(0, .16, f * 1.25, f * 1.22), (.2, .24, f, f * .97)]
    elif kind == 2:    # chatter
        f = r.uniform(3500, 5200)
        seq = [(i * .06, .035, f * r.uniform(.9, 1.2), f * r.uniform(.7, .9)) for i in range(r.integers(5, 12))]
    elif kind == 3:    # dove
        f = r.uniform(420, 500)
        seq = [(0, .22, f, f * 1.12), (.3, .5, f * 1.15, f), (.95, .3, f * .98, f * .95)]
    else:              # gull
        seq = [(i * .34, .27, 1500 * r.uniform(.95, 1.05) * (1 + .1 * (i == 0)), 950) for i in range(r.integers(2, 5))]
    L = seq[-1][0] + seq[-1][1] + .02
    b = np.zeros(N(L))
    for t, k, a, z in seq:
        n = N(k)
        u = np.linspace(0, 1, n)
        f = a * (z / a) ** u * (1 + (.02 if kind != 3 else .004) * np.sin(2 * np.pi * r.uniform(25, 60) * T(k)))
        if kind == 4:
            y = formants(saw(f, n) + .6 * saw(f * 1.02, n), [(1900, 2, 1), (3200, 3, .8)])
        else:
            y = np.sin(2 * np.pi * phase(f, n)) + .2 * np.sin(2 * np.pi * phase(f * 2, n) + 1)
            if kind == 3:
                y += .4 * lp(white(n, r), 900)
        add(b, nz(y) * np.sin(np.pi * u) ** .8, t, r.uniform(.6, 1))
    return b


def far(x, dist):
    """distance: air absorption"""
    return lp(x, 14000 / (1 + dist * 1.6), 1) / (1 + dist)


def murmur(r, d, f0):
    """one distant talker: syllabic glottal phrases through wandering vowels, unintelligible"""
    n = N(d)
    y = np.zeros(n)
    V = [(700, 1150), (400, 2000), (300, 2250), (450, 850), (330, 800), (600, 1700)]
    t = r.uniform(0, 1)
    while t < d - 1.2:
        for _ in range(r.integers(3, 11)):
            k = r.uniform(.09, .22)
            if t + k > d - .3:
                break
            m = N(k)
            f = f0 * 2 ** (r.normal(0, .12) - .12 * np.linspace(0, 1, m))
            a, b_ = V[r.integers(6)], V[r.integers(6)]
            s = lp(saw(f, m) + .12 * white(m, r), 2600, 1)
            u = np.linspace(0, 1, m)
            s = formants(s, [(a[0] + (b_[0] - a[0]) * u, 5, 1.5), (a[1] + (b_[1] - a[1]) * u, 8, .9)])
            if r.random() < .3:
                s[:N(.03)] += .3 * bp(white(N(.03), r), 2500, 6500)
            add(y, s * np.sin(np.pi * u) ** .7, t, r.uniform(.5, 1))
            t += k * r.uniform(.8, 1.15)
        t += r.uniform(.3, 1.8)
    return nz(y)


def tram(r):
    """copper roofed tram: rail rumble, joint clicks, curve squeal, bell"""
    d = 9.
    n = N(d)
    e = np.exp(-.5 * ((T(d) - 4.4) / 1.7) ** 2)
    y = (nz(lp(white(n, r), 240)) + .35 * nz(bp(white(n, r), 500, 1500))) * e
    f = 330 * (1 + .02 * np.tanh((4.4 - T(d)) * 1.5))
    y += .10 * nz(saw(f, n) + saw(f * 2.01, n)) * e
    for k in np.arange(1.2, 7.8, .62):
        for q in (0, .11):
            add(y, clunk(r, 520, .08, .2, 3000, .8), k + q, .28 * e[N(k)])
    sq = sine(2350 * (1 + .012 * wander(n, r, 6)), n) + .5 * sine(3540 * (1 + .01 * wander(n, r, 5)), n)
    y += .10 * nz(sq) * np.exp(-.5 * ((T(d) - 5.6) / .6) ** 2) * (1 + .5 * wander(n, r, 30))
    for k in (2.6, 2.95):
        add(y, modal(1.6, 1180 * np.array(BELL[1:8]), 1.4, r, .5, -4), k, .30)
    return y * np.minimum(1, np.minimum(T(d), d - T(d)) / 1.5), np.linspace(-.9, .9, n)


def place(buf, x, at, p, g=1.):
    cadd(buf, pan(x, p) if np.ndim(p) == 0 else pan(x, p), at * SR, g)


@clip('city_loop', gain=.5, peak=-3, loop=True, kind='loop')
def _(r, v):   # meridian at golden hour, 30 s stereo
    d = 30.
    n = N(d)
    t = T(d)
    bed = pnoise(n, lambda f: tilt(-5.5, 45, 1800, 1)(f), r, 2)
    bed = bed * (1 + .22 * np.stack([wander(n, r, .5, periodic=True) for _ in (0, 1)], 1))
    leaf = pnoise(n, lambda f: bandshape(3600, .9)(f), r, 2) * np.clip(.5 + .7 * wander(n, r, .35, periodic=True), .05, 2)[:, None]
    dry = .062 * bed + .010 * leaf
    wet = stereo(n)
    for i in range(6):
        s, p = car_pass(r, r.uniform(5, 8), .5)
        cadd(wet, pan(far(s, 1.6), p * r.choice([-1, 1]) * .8), (i * 5 + r.uniform(0, 3)) * SR, .42)
    s, p = tram(r)
    cadd(wet, pan(far(s, .8), p), 9 * SR, .75)
    for i in range(16):
        kd = r.choice([0, 1, 2, 2, 3, 0])
        b = bird(r, kd)
        for q in range(r.integers(1, 3)):
            place(wet, far(b, r.uniform(.4, 2.)), i * 30 / 16 + r.uniform(0, 1.5) + q * r.uniform(.7, 1.6), r.uniform(-1, 1), .28 if kd != 3 else .32)
    for q in (4.2, 21.5):
        place(wet, far(bird(r, 4), 1.8), q, r.uniform(-.8, .8), .5)
    for i in range(12):
        place(wet, far(murmur(r, 9.5, r.choice([105, 125, 190, 215, 235])), 1.2), r.uniform(0, 30), r.uniform(-.9, .9), .2)
    hn = sum(np.sin(2 * np.pi * f * T(3.4)) * g for f, g in ((87.3, 1), (110, .8), (174.6, .5), (261.6, .25), (349, .15)))   # harbour ship
    place(wet, far(nz(sat(hn, 1.5)) * pts(3.4, [(0, 0), (.4, 1), (2.6, .9), (3.4, 0)], 'cos'), 1.5), 15.5, -.45, .45)
    for i, m in enumerate((74, 69, 71, 66)):                                          # a clock tower quotes the hero motif shape
        place(wet, far(modal(3.5, mtof(m - 12) * np.array(BELL), 3.2, r, .6, -3), 2.), 24.5 + .8 * i, .55, .34)
    foot = 0.
    while foot < 7:
        place(wet, far(thud(r, .1, (300, 140), .04, (2600, .02)), .8), 1 + foot, -.7 + foot * .2, .11)
        foot += r.uniform(.5, .56)
    return dry + crev(wet, 'plaza', .55, 3, .8)


@clip('wild_loop', gain=.45, peak=-4, loop=True, kind='loop')
def _(r, v):   # gardens and coast hills
    d = 24.
    n = N(d)
    y = stereo(n)
    g = wander(n, r, .3, periodic=True)
    for ch in range(2):
        gg = .8 * g + .3 * wander(n, r, .6, periodic=True)
        w = ctile(lambda a, m: tvf(a, 420 * 2 ** (.9 * m), .7), pnoise(n, tilt(-3, 50, 5000, 1), r), gg)
        lf = pnoise(n, lambda f: bandshape(4200, .75)(f) + .3 * bandshape(1500, .6)(f), r) * np.clip(.45 + .7 * gg, .04, 2) * (1 + .4 * wander(n, r, 18, periodic=True))
        y[:, ch] = .085 * w / w.std() * 2 ** (.5 * gg) + .026 * lf
    wet = stereo(n)
    t = T(d)
    for f, pn, rate in ((4650, -.6, 13), (5120, .7, 16), (4300, .1, 11)):     # crickets
        am = np.maximum(0, np.sin(2 * np.pi * rate * t)) ** 4 * np.clip(np.sin(2 * np.pi * np.round(d / 3.1) / d * t + pn * 5) * 3, 0, 1)
        y += pan(np.sin(2 * np.pi * np.round(f * d) / d * t) * am, pn) * .022
    for i in range(20):
        kd = r.integers(0, 4)
        place(wet, far(bird(r, kd), r.uniform(.2, 1.6)), i * d / 20 + r.uniform(0, 1), r.uniform(-1, 1), .22)
    for i in range(3):                                                        # insects flying by
        k = r.uniform(1.4, 2.4)
        u = np.linspace(-1, 1, N(k))
        place(wet, lp(saw(190 * (1 + .04 * wander(N(k), r, 6)) * (1 - .04 * np.tanh(u * 3)), N(k)), 1500) * np.exp(-u * u * 7), i * 8 + 3, u * r.choice([-1, 1]), .06)
    return y + crev(wet, 'plaza', .4, 6, .9)


@clip('voxel_loop', gain=.45, peak=-4, loop=True, kind='loop')
def _(r, v):   # inside the invading game reality: quantised weather, distant machine lullaby
    d = 24.
    n = N(d)
    t = T(d)
    y = stereo(n)
    for ch in range(2):
        w = pnoise(n, tilt(-3, 60, 3000, 1), r)
        w = np.repeat(w[::9], 9)[:n]                                          # blocky wind
        w = w * (1 + .5 * np.repeat(wander(n, r, .8, periodic=True)[::5512], 5512)[:n])
        y[:, ch] = clp(w, 5000, 1) * .055
    q = lambda f: np.round(f * d) / d
    for m, p in ((38, -.2), (45, .3), (50, 0), (56, -.5), (61, .6)):
        a = 1 + .8 * np.sin(2 * np.pi * r.integers(1, 5) / d * t + r.random() * 6)
        y += pan(tri(q(mtof(m) * 1.002), n) * a, p) * .035
    wet = stereo(n)
    for i in range(40):                                                       # crystalline block droplets
        m = [62, 65, 69, 74, 76, 81, 86][r.integers(7)]
        k = .5
        s = (pulse(mtof(m), N(k), [.125, .25, .5][r.integers(3)]) * .5 + np.sin(2 * np.pi * mtof(m + 12) * T(k))) * dec(k, .35, .003)
        place(wet, lp(crush(s, 14700, 5), 5200), r.integers(0, 96) * .25, r.uniform(-.9, .9), r.uniform(.04, .16))
    for i in range(7):
        place(wet, far(thud(r, .5, (140, 50), .3, (600, .06)), 1.2), r.uniform(0, 24), r.uniform(-.8, .8), .4)
        place(wet, far(crush(debris(r, .8, 40, .25, mat='vox'), 9000, 4), 1.), r.uniform(0, 24), r.uniform(-.8, .8), .22)
    return y + crev(wet, 'huge', .7, 4, .7)


def bubble(r, f):
    """minnaert bubble: rising sine under exponential decay"""
    k = min(.12, 40 / f)
    return np.sin(2 * np.pi * phase(f * (1 + .35 * T(k) / k), N(k))) * dec(k, k * .9, .001)


@clip('water_loop', gain=.5, peak=-4, loop=True, kind='loop')
def _(r, v):   # canal: lapping, bubbles, thin trickle
    d = 12.
    n = N(d)
    y = stereo(n)
    for ch in range(2):
        g = wander(n, r, 1.3, periodic=True)
        a = ctile(lambda a, m: tvf(a, 620 * 2 ** (.8 * m), 1.1, 'bp'), pnoise(n, tilt(-2, 80, 6000, 1), r), g)
        y[:, ch] = .07 * a / a.std() * (.6 + .4 * np.clip(g, -1, 2)) + .010 * pnoise(n, bandshape(3300, .8), r)
    for i in range(1500):
        f = np.exp(r.uniform(np.log(380), np.log(3600)))
        cadd(y, pan(bubble(r, f), r.uniform(-1, 1)), r.integers(n), .28 * r.uniform(.1, 1) ** 2.2 * (500 / f) ** .3)
    for i in range(9):   # laps against stone
        k = r.uniform(.5, 1.)
        s = tvf(white(N(k), r), pts(k, [(0, 350), (k * .4, 1500), (k, 400)], 'exp'), .9, 'bp') * np.hanning(N(k)) ** 1.5
        cadd(y, pan(s, r.uniform(-.8, .8)), i * n / 9 + r.integers(20000), 1.1)
    return crev(y, 'street', .18, 5, .95)


@clip('rain_loop', gain=.7, peak=-4, loop=True, kind='loop')
def _(r, v):   # individual drops on stone, leaves and copper over a dense wash
    d = 12.
    n = N(d)
    y = pnoise(n, lambda f: bandshape(5200, 1.1)(f) + .5 * bandshape(1500, 1.)(f) + .25 * bandshape(300, .8)(f), r, 2) * .07
    y *= (1 + .12 * wander(n, r, .8, periodic=True))[:, None]
    bank = []
    for i in range(60):
        f = np.exp(r.uniform(np.log(900), np.log(9000)))
        k = .03
        z = bp(white(N(k), r), f * .7, min(f * 1.5, 19000)) * dec(k, r.uniform(.004, .02), .0002) * 2.5
        if i % 6 == 0:
            z = z + .8 * modal(k, plate(f * .4, 5, r), .03, r)
        if i % 9 == 0:
            z = add(z, bubble(r, min(f, 2600)), 0, .7)
        bank.append(z)
    for i in range(5200):
        cadd(y, pan(bank[r.integers(60)], r.uniform(-1, 1)), r.integers(n), 1.1 * r.uniform(.05, 1) ** 4)
    return limit(y / 2, .8, True)


@clip('thunder', 2, gain=.9)
def _(r, v):   # tortuous channel: many shock arrivals, closer strike for variant 1
    d = [5., 6.][v]
    n = N(d)
    b = np.zeros(n)
    spread = [1.3, 2.6][v]
    for i in range([170, 210][v]):
        t = spread * r.beta(1.2, 2.6) + (0 if v == 0 else .25)
        g = r.pareto(2.2) * .4 + .15
        w = friedlander(r.uniform(1.5, 14) * (1 + v), .12)
        add(b, w, t, min(g, 2.5) * r.choice([1, 1, -1]) * np.exp(-t * .8))
    b = lp(b, [6500, 1300][v], 1)
    if v == 0:
        add(b, arc(.5, r, 500, 5000, lambda t: np.exp(-t / .12)) * dec(.5, .4), 0, .9)
    rum = nz(lp(white(n, r), 130, 3) * (1 + .7 * wander(n, r, 5))) * pts(d, [(0, 0), (.3, 1), (2.5, .6), (d, 0)], 'cos')
    b = nz(b) + .75 * rum
    b = eq(b, ('pk', 700, .5, 4))
    return sat(nz(rev(nz(b), 'huge', .6, 5 + v, .9, 1.5)), 2.)


# ------------------------------------------------------------------ props
@clip('crate_break', gain=.7, peak=-1.5)
def _(r, v):
    d = 1.1
    b = np.zeros(N(d))
    add(b, thud(r, .4, (170, 65), .16, (1200, .05), 1.4), 0, 1.)
    for i in range(16):       # planks: short, inharmonic, lossy bars
        t = r.exponential(.05) if i < 10 else r.uniform(.15, .6)
        f = r.uniform(190, 900)
        w = modal(.2, f * np.array([1, 2.7, 5.1, 7.9]), r.uniform(.05, .11), r, .7, -2) + .8 * nz(bp(white(N(.2), r), f, min(f * 7, 16000)) * dec(.2, .03))
        add(b, w, t, r.uniform(.3, .8) * (1 if i < 10 else .35))
    for t in rate_times(.25, 70, r):   # splinter cracks
        add(b, hp(white(N(.01), r) * dec(.01, .006, .0001), 2000), t, r.uniform(.3, 1.4))
    return rev(sat(nz(b), 2.2), 'street', .22, 4, 1, .4)


@clip('glass_break', gain=.6, peak=-2)
def _(r, v):
    d = 1.5
    b = np.zeros(N(d))
    add(b, hp(white(N(.05), r) * dec(.05, .03, .0001), 1800), 0, 1.5)
    add(b, hit(.4, plate(900, 18, r), .14, r, 14000, 1., .3, 0), 0, .8)
    b += debris(r, d, 420, .13, (2400, 9500), 'glass', .8) + debris(r, d, 34, .45, (3000, 8000), 'glass', .5)
    add(b, thud(r, .2, (260, 100), .07, (2000, .02)), 0, .5)
    return rev(sat(nz(b), 1.8), 'street', .2, 3, 1, .4)


def bells(r, d, notes, gap, t60=1.2, br=-6, at=0., g=.5, mat=(1, 2.0, 3.01, 4.17, 5.43)):
    b = np.zeros(N(d))
    for i, m in enumerate(notes):
        k = min(d - at - i * gap, t60 * 1.2)
        add(b, modal(k, mtof(m) * np.array(mat), t60, r, .7, br), at + i * gap, g)
    return b


@clip('chest_open', gain=.6, peak=-3)
def _(r, v):   # brass latch, stone lid, light spills out
    d = 2.
    b = np.zeros(N(d))
    add(b, ratchet(r, 4, .035, 1500), 0, .6)
    add(b, clunk(r, 480, .18, .4, 4500, 1.), .17, .9)
    sc = lp(white(N(.6), r), 900) * pts(.6, [(0, 0), (.15, 1), (.6, 0)], 'cos') * (1 + .8 * wander(N(.6), r, 60)) * 2
    add(b, sc, .24, .5)
    b += bells(r, d, (62, 69, 73, 76, 81), .075, 1.3, -6, .5, .32)
    add(b, shimmer(r, 1.4, mtof(74), .015) * pts(1.4, [(0, 0), (.4, 1), (1.4, 0)], 'cos'), .5, .16)
    return rev(sat(nz(b), 1.4), 'hall', .3, 4, 1, 1.)


@clip('pickup', 3, gain=.45, peak=-5)
def _(r, v):
    a = [(74, 81), (76, 83), (78, 85)][v]
    b = bells(r, .55, a, .055, .4, -7, 0, .6)
    add(b, clunk(r, 1700, .03, .08, 9000, .2), 0, .35)
    add(b, whoosh(r, .2, 900, 4200, .4, 1.4), 0, .12)
    return rev(b, 'room', .2, 3, 1, .2)


@clip('pickup_rare', gain=.6, peak=-3)
def _(r, v):
    d = 1.6
    b = bells(r, d, (74, 81, 85, 83, 81, 88), .075, 1.2, -6, .02, .42)
    add(b, thud(r, .4, (150, 73), .25, (900, .03)), 0, .6)
    add(b, shimmer(r, 1.4, mtof(86), .02, lfo=8) * dec(1.4, 1.3, .1), .1, .18)
    add(b, whoosh(r, .7, 600, 7000, .7, 1.5, 1.6), 0, .16)
    return rev(sat(nz(b), 1.3), 'hall', .32, 3, 1, 1.)


@clip('coin', 2, gain=.4, peak=-6)
def _(r, v):
    b = np.zeros(N(.6))
    f = [2650, 2980][v]
    m = f * np.array([1, 1.48, 2.07, 2.93, 3.61, 5.2])
    for t, g in ((0, .7), (.052, 1.), (.13, .25)):
        add(b, hit(.45, m * r.uniform(.985, 1.015), .34, r, 15000, .4, .4, -2), t, g)
    return rev(b, 'room', .15, v + 1, 1, .15)


@clip('craft', gain=.6, peak=-3)
def _(r, v):   # hammer, hammer, press, seal
    d = 1.5
    b = np.zeros(N(d))
    for t, g in ((0, .7), (.21, .8), (.42, 1.)):
        add(b, hit(.6, plate(690, 14, r, .5), .4, r, 9000, .9, .45, -2), t, .55 * g)
        add(b, thud(r, .2, (210, 85), .08, (1800, .02)), t, .7 * g)
    add(b, servo(r, .3, 200, 700), .55, .12)
    add(b, clunk(r, 360, .2, .4, 4500, 1.4), .84, 1.)
    add(b, nz(hp(white(N(.4), r), 2500) * dec(.4, .35, .005)), .86, .2)
    b += bells(r, d, (69, 74, 78), .05, .8, -7, .9, .25)
    return rev(sat(nz(b), 1.7), 'room', .28, 5, 1, .3)


@clip('buy', gain=.5, peak=-4, kind='ui')
def _(r, v):
    b = np.zeros(N(.9))
    for i, t in enumerate((0, .045, .08)):
        add(b, hit(.4, 2700 * np.array([1, 1.48, 2.07, 2.93]) * r.uniform(.95, 1.08), .25, r, 13000, .3, .4, -3), t, .4)
    add(b, clunk(r, 700, .08, .2, 5000, .8), .1, .6)
    b += bells(r, .9, (74, 78, 81), .05, .7, -7, .12, .35)
    return rev(widen(b, r), 'room', .2, 3, 1, .2)


@clip('sell', gain=.5, peak=-4, kind='ui')
def _(r, v):
    b = np.zeros(N(.9))
    add(b, clunk(r, 800, .07, .2, 5000, .8), 0, .6)
    for i in range(6):
        add(b, hit(.35, 2500 * np.array([1, 1.48, 2.07, 2.93]) * r.uniform(.9, 1.15), .2, r, 13000, .3, .4, -3), .06 + .045 * i * r.uniform(.8, 1.2), .4 * .88 ** i)
    b += bells(r, .9, (81, 76), .07, .5, -7, .08, .25)
    return rev(widen(b, r), 'room', .2, 4, 1, .2)


@clip('equip', gain=.5, peak=-4, kind='ui')
def _(r, v):
    b = np.zeros(N(.6))
    add(b, bp(white(N(.08), r), 900, 5000) * pts(.08, [(0, 0), (.06, 1), (.08, 0)]), 0, .5)
    add(b, clunk(r, 620, .1, .25, 6000, 1.), .07, 1.)
    add(b, clunk(r, 1500, .04, .1, 9000, .2), .12, .5)
    b += bells(r, .6, (74,), 0, .5, -7, .1, .22)
    return rev(widen(b, r), 'shell', .25, 5, 1, .1)


@clip('block_place', gain=.45, peak=-5)
def _(r, v):
    d = .22
    y = thud(r, d, (230, 105), .09, (1400, .025), 1.2) + .4 * modal(d, 330 * np.array([1, 2.4, 4.1]), .07, r)
    y += .12 * crush(pulse(mtof(62), N(d), .5) * dec(d, .06), 11000, 4)
    return rev(sat(nz(y), 1.6), 'room', .14, 3, 1, .1)


@clip('block_break', 3, gain=.5, peak=-4)
def _(r, v):
    d = .4
    y = .8 * thud(r, d, (200, 80), .1, (1600, .04)) + debris(r, d, 170, .07, (500, 4200), 'stone', 1.) + .5 * crush(debris(r, d, 70, .07, mat='vox'), 11000, 4)
    y += .5 * crush(white(N(d), r) * 2 * dec(d, .09), 7000 + 1500 * v, 3)
    return rev(sat(nz(y), 1.9), 'room', .16, 3 + v, 1, .1)


# ------------------------------------------------------------------ play
@clip('checkpoint', gain=.55, peak=-4)
def _(r, v):
    d = 1.3
    b = bells(r, d, (69, 74, 81), .07, 1., -6, 0, .5)
    add(b, whoosh(r, .5, 500, 5200, .3, 1.5), 0, .35)
    add(b, thud(r, .3, (160, 73), .2, (900, .03)), 0, .6)
    return rev(sat(nz(b), 1.3), 'hall', .25, 2, 1, .7)


def signal_horn(r, d, m, bright):
    n = N(d)
    y = sum(saw(mtof(m) * (1 + c), n, r.random()) for c in (-.004, 0, .004)) + .5 * saw(mtof(m + 7), n) + .4 * pulse(mtof(m - 12), n, .4)
    y = tvf(y, pts(d, [(0, 500), (.03, bright), (d, bright * .4)], 'exp'), 1.2)
    return nz(y) * np.minimum(1, np.minimum(T(d) / .006, (d - T(d)) / (d * .5)))


@clip('race_tick', gain=.6, peak=-3, kind='ui')
def _(r, v):
    y = np.zeros(N(.4))
    add(y, signal_horn(r, .3, 62, 2600), 0, .7)
    add(y, thud(r, .25, (190, 73), .12, (2200, .02)), 0, .8)
    return rev(widen(sat(nz(y), 1.5), r), 'street', .18, 2, 1, .3)


@clip('race_go', gain=.75, peak=-2, kind='ui')
def _(r, v):
    y = np.zeros(N(1.1))
    add(y, signal_horn(r, 1., 74, 5200) + .6 * signal_horn(r, 1., 81, 5200), 0, .7)
    add(y, thud(r, .5, (190, 50), .3, (2500, .03)), 0, 1.)
    add(y, whoosh(r, .8, 300, 5200, .1, 1.3, 1.4), 0, .4)
    return rev(widen(sat(nz(y), 1.7), r), 'street', .25, 2, 1, .7)


@clip('platform_pad', gain=.6, peak=-3)
def _(r, v):   # coiled spring plate
    d = .7
    n = N(d)
    y = thud(r, d, (160, 60), .14, (1500, .03))
    f = pts(d, [(0, 110), (.18, 340), (d, 420)], 'exp')
    sp = fm(f, 1.5, 2.5 * dec(d, .4), n) * (1 + .5 * np.sin(2 * np.pi * phase(pts(d, [(0, 32), (d, 14)]), n)))
    y += .55 * nz(sp) * dec(d, .55, .005) + .45 * whoosh(r, d, 300, 3200, .2, 1.3, 1.4)
    return rev(sat(nz(y), 1.5), 'street', .16, 3, 1, .3)


@clip('ring_boost', gain=.6, peak=-3)
def _(r, v):
    d = 1.1
    y = .9 * whoosh(r, d, 350, 6000, .14, 1.4, 1.2) + .6 * subdrop(d, 90, 147, .4, .01)
    y += bells(r, d, (74, 78, 81, 86), .03, .9, -5, .02, .35, BELL[1:8]) + .3 * shimmer(r, d, mtof(74) * pts(d, [(0, 1), (.2, 1.5), (d, 1.5)]), lfo=10) * dec(d, .8)
    return rev(sat(nz(y), 1.4), 'hall', .22, 4, 1, .6)
