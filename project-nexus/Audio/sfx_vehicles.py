"""Vehicles. Engines are combustion pulse trains fed through exhaust, intake and body resonances (periodic)."""
from sfx_combat import *


def engine(r, d, rpm, load=.7, cyl=6, bright=1.):
    """flat six: per cylinder firing pulses with fixed imbalance (half orders) and cycle to cycle jitter"""
    n = N(d)
    cyc = rpm / 120                       # full four stroke cycles per second
    total = int(round(cyc * d))           # whole cycles in the loop
    rr = np.random.default_rng(77)        # same engine at every speed
    amp = 1 + .22 * rr.standard_normal(cyl)
    off = np.arange(cyl) / cyl + .012 * rr.standard_normal(cyl)
    P = n / total
    exh = np.zeros(n)
    m = N(.03)
    tt = np.arange(m) / SR
    w = .00035 + .22 / rpm                 # shorter pulses at speed
    kern = (tt / w) * np.exp(1 - tt / w) - .55 * (tt / (w * 2.6)) * np.exp(1 - tt / (w * 2.6))
    fire = np.zeros(n)
    burst = np.zeros(n)
    for c in range(total):
        for k in range(cyl):
            p = (c + off[k]) * P + r.normal(0, .0035 * P / cyl)
            g = amp[k] * (1 + .10 * r.standard_normal())
            i = int(np.floor(p)) % n
            fr = p - np.floor(p)
            fire[i] += g * (1 - fr)
            fire[(i + 1) % n] += g * fr
    exh = np.fft.irfft(np.fft.rfft(fire) * np.fft.rfft(np.pad(kern, (0, n - m))), n)
    env = np.fft.irfft(np.fft.rfft(fire) * np.fft.rfft(np.pad(np.exp(-tt / (w * 1.4)), (0, n - m))), n)
    nse = pnoise(n, tilt(-2, 150, 9000, 1), r) * env          # combustion and flow noise ride on each pulse
    x = exh / exh.std() + .30 * nse / nse.std()
    x = ceq(x, ('hs', 420, .6, 9))
    L = lambda f, fc: 1 / (1 + 1j * f / fc)
    # two bank headers of unequal length, then collector and tailpipe
    x = cfilt(x, lambda f: .5 / (1 + .62 * np.exp(-2j * np.pi * f * .0038) * L(f, 2600)) + .5 / (1 + .58 * np.exp(-2j * np.pi * f * .0051) * L(f, 2200)))
    x = cfilt(x, lambda f: 1 / (1 - .5 * np.exp(-2j * np.pi * f * .0118) * L(f, 1400)))
    x = nz(x)
    x = sat(x, 2.2 + 2.8 * load, .3, circ=True)               # metal edge
    x = ceq(x, ('pk', 115, 1.2, 4), ('pk', 480, 1.1, 2 + 2 * load), ('pk', 1250, 1., 5 + 2 * load), ('pk', 2900, 1.2, 5 + 3 * bright), ('hs', 7500, .7, -4))
    # intake honk
    it = cfilt(np.abs(env - env.mean()), lambda f: rbj_h('bp', 340 + rpm * .05, 3, f) + .5 * rbj_h('bp', 900 + rpm * .06, 4, f))
    x = nz(x) + .30 * load * nz(it)
    # crank driven gears and valvetrain
    t = np.arange(n) / SR
    fr = total / d
    gw = sum(np.sin(2 * np.pi * (fr * 2 * o) * t + r.random() * 6) * g for o, g in ((17, .5), (23, .35), (34, .3), (51, .15)))
    tick = np.zeros(n)
    tk = clunk(r, 2600, .018, .03, 9000, 0, 5)
    for c in range(total * 6):
        cadd(tick, tk, (c + .37) * n / (total * 6), .5 + .5 * r.random())
    x = nz(x) + .035 * bright * gw + .10 * tick / (1 + rpm / 3000)
    return nz(chp(x, 32))


def rbj_h(kind, f0, q, f):
    s = rbj(kind, f0, q)
    z = np.exp(-2j * np.pi * f / SR)
    return (s[0] + s[1] * z + s[2] * z * z) / (1 + s[4] * z + s[5] * z * z)


@clip('engine_low', gain=.5, peak=-3, loop=True)
def _(r, v):
    return engine(r, 4.8, 1500, .35, bright=.5)


@clip('engine_mid', gain=.55, peak=-3, loop=True)
def _(r, v):
    return engine(r, 4.8, 3500, .7, bright=.8)


@clip('engine_high', gain=.6, peak=-3, loop=True)
def _(r, v):
    return engine(r, 4.8, 6500, 1., bright=1.)


@clip('skid_loop', gain=.5, peak=-3, loop=True)
def _(r, v):   # tyre squeal: several stick slip oscillators over scrubbed rubber noise
    d = 3.
    n = N(d)
    y = np.zeros(n)
    for f, g in ((870, 1), (1010, .8), (1240, .5), (690, .5)):
        w = wander(n, r, 9, periodic=True)
        ph = np.cumsum(f * (1 + .02 * w)) / SR
        ph *= np.round(ph[-1]) / ph[-1]
        jit = .2 * wander(n, r, 160, periodic=True)
        s = np.sin(2 * np.pi * ph + jit) + .5 * np.sin(4 * np.pi * ph + 2 * jit) + .25 * np.sin(6 * np.pi * ph + 3 * jit)
        y += g * s * np.clip(.6 + .6 * wander(n, r, 6, periodic=True), 0, 1.6)
    nn = pnoise(n, lambda f: bandshape(950, .55)(f) + .35 * bandshape(2600, .6)(f) + .5 * bandshape(210, .7)(f), r)
    x = .34 * nz(y) + .22 * nn * (1 + .4 * wander(n, r, 45, periodic=True))
    return sat(x, 1.7, circ=True)


@clip('turbo', gain=.5, peak=-3)
def _(r, v):   # blow off: spool drop, flutter, vent
    d = .95
    n = N(d)
    t = T(d)
    f = pts(d, [(0, 5200), (.12, 6400), (.3, 3100), (d, 1500)], 'exp')
    sp = (sine(f, n) + .4 * sine(f * 1.503, n)) * pts(d, [(0, .2), (.12, 1), (.35, .2), (d, 0)], 'cos')
    fl = np.where(t < .14, 0, .5 + .5 * np.sin(2 * np.pi * phase(pts(d, [(0, 34), (.14, 34), (d, 17)]), n)) ** 3)
    vent = nz(tvf(white(n, r), pts(d, [(0, 1500), (.15, 5200), (d, 900)], 'exp'), .8, 'bp')) * pts(d, [(0, 0), (.13, 0), (.15, 1), (d, 0)]) ** 1.4 * (.35 + .65 * np.abs(fl))
    y = .16 * sp + vent + .3 * nz(tvf(white(n, r), 420, 1.2, 'bp')) * pts(d, [(0, 0), (.14, 0), (.17, 1), (d, 0)]) * np.abs(fl)
    return rev(sat(nz(y), 1.6), 'street', .14, 2, 1, .3)


@clip('horn', gain=.6, peak=-3)
def _(r, v):   # twin disc horns, a brass minor third with a friendly city echo
    d = .85
    n = N(d)
    y = np.zeros(n)
    for f, g in ((392.5, 1), (466.8, .9)):
        s = pulse(f * (1 - .012 * np.exp(-T(d) / .02)), n, .16, r.random())
        y += g * s
    y = formants(y, [(1150, 2.5, 1.5), (2300, 3.5, 1.4), (3600, 4, .8), (500, 1.5, .8)])
    e = pts(d, [(0, 0), (.012, 1), (.62, .95), (.66, 0), (d, 0)])
    y = sat(nz(y), 1.8) * e
    add(y, clunk(r, 1500, .02, .05), .64, .06)
    return rev(y, 'street', .3, 4, 1, .8)


@clip('door_car', gain=.55, peak=-4)
def _(r, v):
    b = np.zeros(N(.6))
    add(b, clunk(r, 1500, .035, .1, 6000, .2), 0, .35)
    add(b, clunk(r, 900, .04, .1, 4500, .3), .035, .35)
    air = lp(white(N(.2), r), 320) * pts(.2, [(0, 0), (.15, 1), (.2, 0)]) * 3
    add(b, air, .04, .3)
    add(b, thud(r, .35, (118, 62), .15, (850, .05), 1.3), .22, 1.1)
    add(b, clunk(r, 480, .07, .2, 3800, .5), .222, .45)
    add(b, clunk(r, 1900, .03, .08, 8000, .1), .24, .25)
    return rev(b, 'street', .16, 1, 1, .25)


@clip('crash', 2, gain=.95)
def _(r, v):   # bodywork: hit, crumple, glass, trailing trim
    d = 1.9
    n = N(d)
    b = np.zeros(n)
    add(b, thud(r, .8, (120, 38), .4, (700, .09), 1.3), 0, 1.2)
    add(b, hit(1., plate(150 - 25 * v, 34, r), .5, r, 6000, 1.2, .4, -1), 0, 1.)
    t = 0.                                         # crumpling: dense buckling events
    while t < .42:
        t += r.exponential(.011 + .05 * t)
        f = r.uniform(180, 900)
        add(b, hit(.2, plate(f, 14, r), r.uniform(.04, .16), r, r.uniform(3000, 9000), 1., .4, -1), t, .55 * np.exp(-t / .22) * r.uniform(.4, 1))
    scr = tvf(white(n, r), 1900 * 2 ** (.6 * wander(n, r, 18)), 3, 'bp') * pts(d, [(0, 0), (.05, 1), (.5, 0), (d, 0)]) * 3
    b += .5 * scr + debris(r, d, 170, .24, (2600, 8500), 'glass', .42) + debris(r, d, 34, .5, (700, 4200), 'metal', .5)
    # one hubcap settles
    g, t = .2, .7
    gap = .13
    while gap > .02:
        add(b, modal(.25, plate(820, 8, r), .18, r), t, g)
        t += gap
        gap *= .8
        g *= .88
    b = eq(nz(b), ('pk', 60, .7, -3), ('pk', 1500, .5, 5), ('hs', 5000, .7, 3))
    return sat(nz(rev(nz(b), 'street', .32, 5 + v, 1, .9)), 2.6)


@clip('tank_loop', gain=.55, peak=-3, loop=True)
def _(r, v):   # v12 diesel with turbine whistle
    d = 4.
    n = N(d)
    y = engine(r, d, 900, .8, 12, .3)
    y = clp(y, 1800, 1) + .7 * nz(pnoise(n, bandshape(62, .5), r))
    t = T(d)
    wh = sum(np.sin(2 * np.pi * np.round(f * d) / d * t + 1.2 * np.sin(2 * np.pi * .5 * t)) * g for f, g in ((1840, 1), (2760, .5)))
    knock = np.zeros(n)
    for c in range(90):
        cadd(knock, clunk(r, 700, .03, .06, 3500, .4, 5), c * n / 90, r.uniform(.3, 1))
    return sat(nz(y) + .028 * wh + .16 * knock, 1.8, circ=True)


@clip('tank_tracks_loop', gain=.5, peak=-3, loop=True)
def _(r, v):   # link by link on sprockets, with stone crushed underneath
    d = 3.2
    n = N(d)
    y = np.zeros(n)
    K = 40
    for c in range(K):
        a = c * n / K + r.normal(0, 130)
        cadd(y, hit(.3, plate(240 * [1, 1.09, .94, 1.03][c % 4], 18, r), .13, r, 4800, .8, .4, -2), a, r.uniform(.5, .85))
        cadd(y, thud(r, .2, (105, 60), .1, (500, .04)), a + 300, r.uniform(.5, .8))
        cadd(y, clunk(r, 1500, .04, .08, 7000, .1), a + n / K * .45, r.uniform(.1, .3))
    sq = np.zeros(n)
    for c in range(5):
        k = r.uniform(.12, .25)
        cadd(sq, sine(pts(k, [(0, 1350), (k / 2, 1620), (k, 1480)]), N(k)) * np.hanning(N(k)), c * n / 5 + r.integers(6000), r.uniform(.05, .12))
    gr = pnoise(n, lambda f: bandshape(1400, 1.)(f) + bandshape(300, .7)(f), r) * np.clip(.5 + .6 * wander(n, r, 30, periodic=True), 0, 2)
    return sat(nz(y) + sq + .13 * gr, 1.8, circ=True)


@clip('mech_step', 2, gain=.95)
def _(r, v):
    d = 1.5
    b = np.zeros(N(d))
    add(b, servo(r, .3, 70, 260, gear=7), 0, .1)
    a = .2
    add(b, thud(r, 1.2, (92 - 8 * v, 29), .75, (480, .13), 1.2), a, 1.3)
    add(b, hit(1., plate(118 + 14 * v, 30, r), .7, r, 3800, .8, .45, -3), a, .65)
    add(b, clunk(r, 320, .2, .4, 4500, .6), a + .13, .4)
    add(b, nz(hp(white(N(.35), r), 1600) * dec(.35, .3, .01)), a + .16, .16)
    b += np.pad(debris(r, d - a, 80, .25, (300, 3000), 'stone', .5), (N(a), 0))[:len(b)]
    b = eq(nz(b), ('pk', 55, .7, -3), ('pk', 1300, .5, 7), ('hs', 5000, .7, 4))
    return sat(nz(rev(nz(b), 'street', .36, 3 + v, 1, 1.)), 2.3)


@clip('mech_servo_loop', gain=.4, peak=-5, loop=True)
def _(r, v):
    d = 2.4
    n = N(d)
    t = T(d)
    q = lambda f: np.round(f * d) / d
    u = np.sin(2 * np.pi * t * q(.83)) * .5 + .5
    f = 150 + 120 * u
    ph = np.cumsum(f) / SR
    ph *= np.round(ph[-1]) / ph[-1]
    y = .5 * _blep_saw(ph, f) + .4 * np.sin(2 * np.pi * 3 * ph) + .3 * np.sin(2 * np.pi * 7 * ph + 1.3 * np.sin(2 * np.pi * ph)) + .14 * np.sin(2 * np.pi * 11 * ph)
    y = ctile(lambda a, m: tvf(a, 500 + 2300 * m, 1.8), y, u)
    y = y * (1 + .3 * np.sin(2 * np.pi * ph / round(ph[-1]) * 74))
    hyd = pnoise(n, lambda f: bandshape(2100, .7)(f) + .7 * bandshape(240, .6)(f), r) * (.4 + .6 * u)
    return sat(nz(y) + .12 * hyd, 1.8, circ=True)


def _blep_saw(ph, f):
    from dsp import _blep
    return _blep(ph % 1, f / SR)


@clip('hover_loop', gain=.4, peak=-5, loop=True)
def _(r, v):   # repulsor craft: beating low fifths, soft air cushion
    d = 4.
    n = N(d)
    t = T(d)
    q = lambda f: np.round(f * d) / d
    y = sum(g * saw(q(f), n, r.random()) for f, g in ((55, 1), (55.75, 1), (82.5, .7), (110.5, .5), (165, .3)))
    y = ctile(lambda a, m: tvf(a, 420 * 2 ** (.6 * m), 2.2), y, np.sin(2 * np.pi * .75 * t))
    pul = 1 + .3 * np.sin(2 * np.pi * 5.25 * t)
    air = pnoise(n, lambda f: bandshape(650, .9)(f) + .3 * bandshape(3800, .6)(f), r)
    s = sum(np.sin(2 * np.pi * q(f) * t + 2 * np.sin(2 * np.pi * q(w) * t)) for f, w in ((660, .5), (990, .75), (1322, 1.25)))
    return sat(nz(y) * pul + .11 * air * pul + .05 * s, 1.5, circ=True)


def car_pass(r, d, near=1.):
    """tyres and motor approaching and leaving with doppler and distance filtering"""
    n = N(d)
    x = np.linspace(-1, 1, n) * d / 2 * r.uniform(9, 15)
    y0 = r.uniform(5, 14) / near
    dist = np.sqrt(x ** 2 + y0 ** 2)
    g = y0 / dist
    v = np.gradient(dist) * SR
    dop = 1 / (1 + v / 343)
    ty = tvf(white(n, r), 900 * dop * (.5 + g), .6, 'bp') * 3 + 1. * lp(white(n, r), 260)
    f = r.uniform(48, 82) * dop
    en = lp(saw(f, n) + .6 * saw(f * 2, n) + .4 * saw(f * .5, n), 420)
    s = (ty + .55 * en) * g ** 1.3
    return s * np.minimum(1, np.minimum(T(d), d - T(d)) / (d * .3)), np.clip(x / (y0 + np.abs(x)) * 1.1, -1, 1)


@clip('traffic_loop', gain=.4, peak=-4, loop=True)
def _(r, v):   # mono bed to place on roads
    d = 14.
    n = N(d)
    y = .10 * pnoise(n, lambda f: tilt(-5, 40, 2500, 1)(f), r) * (1 + .3 * wander(n, r, .8, periodic=True))
    for i in range(7):
        s, _ = car_pass(r, r.uniform(4, 6.5), r.uniform(.6, 1.6))
        cadd(y, s, i * n / 7 + r.integers(-20000, 20000), r.uniform(.5, 1))
    return .85 * y + .3 * cconv(y, ir('street', 4))
