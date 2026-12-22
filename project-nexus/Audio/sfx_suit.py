"""HALCYON suit: ceramic plates, brass joints, teal glow, amber core. Steps, cloth, flight."""
from sfx_combat import *


def core(r, d, m=38, open_=2600):
    """amber reactor: warm D drone waking up"""
    n = N(d)
    y = sum(g * saw(mtof(q) * (1 + e), n, r.random()) for q, g in ((m, 1), (m + 7, .6), (m + 12, .6), (m + 16, .3)) for e in (-.003, .003))
    y = tvf(y, pts(d, [(0, 90), (d * .35, open_), (d, 260)], 'exp'), 1.8)
    return nz(y) * pts(d, [(0, 0), (d * .3, 1), (d * .5, .6), (d, 0)], 'cos')


def latch(r, i, k):
    """ceramic shell plate seating on a brass rib, higher plates are smaller"""
    f = 420 * 2 ** (i / k * 1.7)
    b = np.zeros(N(.32))
    add(b, bp(white(N(.035), r), 1500, 8000) * pts(.035, [(0, 0), (.03, 1), (.035, .4)]), 0, .3)
    add(b, clunk(r, f * r.uniform(.95, 1.05), .1, .25, 7500, .9), .035, 1.)
    add(b, modal(.25, f * np.array([2.0, 3.3, 5.1, 7.7]), .13, r, .4, -2), .036, .2)
    return b


@clip('suit_on', gain=.9, peak=-1, n=0)
def _(r, v):   # 3.2 s
    d = 3.2
    b = np.zeros(N(d))
    add(b, clunk(r, 1500, .06, .15), 0, .45)
    add(b, servo(r, .55, 110, 520), .03, .11)
    # cascade accelerates up the body, one servo per limb
    t, gap = .2, .17
    for i in range(14):
        add(b, latch(r, i, 14), t, .55 + .02 * i)
        if i % 3 == 0:
            add(b, servo(r, .3, 170 + 30 * i, 620 + 60 * i, gear=9 + i * .3), t - .04, .085)
        t += gap
        gap = max(.055, gap * .885)
    add(b, clunk(r, 250, .32, .6, 4200, 1.6), 1.62, 1.05)       # chest closes
    add(b, thud(r, .5, (130, 40), .35, (900, .05)), 1.62, .7)
    ig = 1.86                                                   # core ignition
    add(b, whoosh(r, .26, 200, 5000, .95, 1.8, 1.6), ig - .24, .35)
    add(b, subdrop(1.1, 52, 73.4, 1.0, .06), ig, .8)
    add(b, core(r, 1.34), ig - .02, .62)
    add(b, arc(.3, r, 260, 6500) * dec(.3, .2), ig, .3)
    for i, m in enumerate((62, 69, 73, 76)):                    # motif of light: d a c# e
        add(b, modal(1.0, mtof(m + 12) * np.array([1, 2.01, 3.0, 4.2]), 1., r, .6, -6), ig + .1 + i * .075, .15)
    hz = 2.55                                                   # pressurise and seal
    hs = hp(white(N(.5), r), 2500) * pts(.5, [(0, 0), (.02, 1), (.12, .35), (.5, 0)]) + .5 * bp(white(N(.5), r), 700, 1800) * dec(.5, .4, .01)
    add(b, nz(hs), hz, .4)
    add(b, clunk(r, 640, .14, .3, 6000, 1.2), hz - .02, .7)
    b = comp(nz(b), -20, 2.5, .004, .09, 4)
    return sat(nz(rev(b, 'room', .24, 7, 1, .02)), 1.9)


@clip('suit_off', gain=.8, peak=-2)
def _(r, v):   # 1.6 s
    d = 1.6
    b = np.zeros(N(d))
    hs = hp(white(N(.45), r), 2200) * pts(.45, [(0, 0), (.01, 1), (.45, 0)])
    add(b, nz(hs), 0, .4)
    n = N(1.1)
    pd = nz(tvf(saw(sweep(1.1, 147, 40, 1.4), n) + saw(sweep(1.1, 148, 40.5, 1.4), n), sweep(1.1, 2600, 120, 1.), 2)) * dec(1.1, 1., .01)
    add(b, pd, .02, .5)
    t = .1
    for i in range(11):
        add(b, latch(r, 10 - i, 14), t, .6 - .02 * i)
        t += .05 + .008 * i
    add(b, servo(r, .5, 160, 700, pts(.5, [(0, .9), (.1, 1), (.5, 0)], 'cos')), .3, .12)
    add(b, clunk(r, 330, .25, .5, 4000, 1.3), 1.05, .9)
    return sat(nz(rev(b, 'room', .24, 7, 1, .02)), 1.7)


@clip('helmet_close', gain=.65, peak=-2)
def _(r, v):
    b = np.zeros(N(.8))
    add(b, servo(r, .22, 380, 1500), 0, .17)
    add(b, latch(r, 6, 14), .14, .5)
    add(b, latch(r, 9, 14), .19, .5)
    add(b, clunk(r, 560, .14, .3, 6500, 1.), .23, 1.)
    add(b, nz(hp(white(N(.25), r), 3000) * dec(.25, .22, .004)), .25, .3)
    add(b, shimmer(r, .4, mtof(81), lfo=14) * dec(.4, .35, .02), .3, .16)
    return rev(sat(nz(b), 1.6), 'shell', .4, 8, 1, .15)


@clip('overdrive_on', gain=.9)
def _(r, v):   # 2.2 s: core pushed past the red line
    d = 2.2
    n = N(d)
    t = T(d)
    b = np.zeros(n)
    k = .72
    u = np.clip(t / k, 0, 1)
    ris = nz(tvf(saw(73.4 * 2 ** (2 * u), n) + saw(74 * 2 ** (2 * u), n), 250 + 7000 * u ** 2, 2.5)) * np.where(t < k, .1 + .9 * u ** 1.5, 0)
    b += .6 * ris
    for i in range(7):
        add(b, latch(r, 4 + i, 14), .08 + .085 * i, .35)
    e = d - k
    x = blast(r, e, 3, .06, (11000, 500), (600, 65, .6), (120, 36, .9, 1.6), .9, 3.6)
    add(b, x, k, 1.1)
    ne = N(e)
    f = 73.4 * (1 + .012 * wander(ne, r, 14))
    eng = saw(f, ne) + saw(f * 1.5, ne) + saw(f * 2.01, ne) + saw(f * .5, ne)
    eng = sat(nz(tvf(eng, pts(e, [(0, 9000), (.4, 2600), (e, 500)], 'exp') * (1 + .35 * np.sin(2 * np.pi * phase(pts(e, [(0, 24), (e, 9)]), ne))), 2.2)), 3.5)
    add(b, eng * pts(e, [(0, 1), (.5, .7), (e, 0)], 'cos'), k, .55)
    add(b, arc(e, r, 240, 6500, lambda q: np.exp(-q / .4)) * dec(e, 1.), k, .4)
    return sat(nz(rev(nz(b), 'street', .24, 3, 1, .02)), 2.2)


def voices(r, d, notes, vowel=((620, 720), (1050, 1180), (2700, 2800)), per=3, vib=5.2, attack=.6, detune=.006):
    """wordless choir"""
    n = N(d)
    y = np.zeros(n)
    for m in notes:
        for _ in range(per):
            f = mtof(m) * (1 + r.normal(0, detune) + .006 * np.sin(2 * np.pi * (vib * r.uniform(.9, 1.1) * T(d) + r.random())) + .003 * wander(n, r, 4))
            y += saw(f, n, r.random())
    y = lp(y, 3500, 1) + .25 * white(n, r) * len(notes) * per * .3
    u = np.linspace(0, 1, n)
    y = formants(y, [(vowel[0][0] + (vowel[0][1] - vowel[0][0]) * u, 5, 1.6), (vowel[1][0] + (vowel[1][1] - vowel[1][0]) * u, 7, 1.), (vowel[2][0] * np.ones(n), 8, .5)]) + .06 * y
    return nz(y) * np.minimum(1, T(d) / attack) ** 1.3


@clip('ascend_on', gain=.9, peak=-1.5)
def _(r, v):   # 3 s supernatural
    d = 3.
    n = N(d)
    b = np.zeros(n)
    k = 1.35
    a = voices(r, k, (50, 57, 61, 64), ((330, 700), (800, 1250), (2500, 2800)), 3, attack=k)
    add(b, a, 0, .6)
    pre = whoosh(r, k, 180, 6500, .98, 2., 1.7)
    add(b, pre, 0, .45)
    e = d - k
    c = voices(r, e, (50, 57, 62, 66, 69, 74), attack=.02) * dec(e, 2.6, .01)
    add(b, c, k, .8)
    add(b, subdrop(e, 110, 36.7, 1.5), k, .95)
    add(b, blast(r, e, 3, .04, (9000, 500), (500, 70, .5), (90, 36, .6, .7), .4, 2.4), k, .5)
    for i, m in enumerate((74, 81, 85, 83, 81, 88)):            # hero motif as bells
        add(b, modal(1.4, mtof(m) * np.array(BELL[1:9]), 1.5, r, .7, -6), k + .06 + i * .11, .2)
    add(b, shimmer(r, e, mtof(86), .02, lfo=9) * dec(e, 1.8, .05), k, .14)
    return sat(nz(rev(nz(b), 'huge', .42, 6, 1, .6))[:N(3.4)], 1.6)


@clip('ascend_loop', gain=.4, peak=-7, loop=True)
def _(r, v):
    d = 6.
    n = N(d)
    q = lambda f: np.round(f * d) / d
    t = T(d)
    y = np.zeros((n, 2))
    for i, m in enumerate((38, 50, 57, 62, 66, 69, 74, 76, 81)):
        for ch in range(2):
            for e in (-.004, .003):
                f = q(mtof(m) * (1 + e * (1 + .3 * ch)))
                a = 1 + .6 * np.sin(2 * np.pi * (q(r.uniform(.3, 1.1)) * t + r.random()))
                y[:, ch] += a * .78 ** i * (np.sin(2 * np.pi * (f * t + r.random())) + .25 * np.sin(2 * np.pi * (2 * f * t + r.random())))
    air = pnoise(n, lambda f: bandshape(2500, .5)(f) + .6 * bandshape(6000, .4)(f) + .8 * bandshape(400, .7)(f), r, 2)
    am = 1 + .5 * wander(n, r, 1.5, periodic=True)
    x = y / np.abs(y).max() + .05 * air * am[:, None]
    x = crev(x, 'hall', .5, 2, .8)
    return x.mean(1)   # mono so the game can place it in the world


@clip('servo', 3, gain=.35, peak=-6)
def _(r, v):
    d = [.32, .24, .42][v]
    b = np.zeros(N(d + .12))
    add(b, servo(r, d, [210, 320, 170][v], [820, 1100, 640][v], gear=[11.3, 9.2, 13.1][v]), 0, .8)
    add(b, clunk(r, 1300 + 250 * v, .05, .12), d - .02, .45)
    return rev(b, 'shell', .2, v + 1, 1, .08)


# ------------------------------------------------------------------ steps
def step(r, heel, toe, gap=.09):
    b = np.zeros(N(.45))
    add(b, heel, 0, 1.)
    add(b, toe, gap * r.uniform(.8, 1.2), .5 * r.uniform(.8, 1.2))
    return b


@clip('step_stone', 5, gain=.4, peak=-6)
def _(r, v):
    def c(f):
        y = .8 * thud(r, .16, (210 * r.uniform(.9, 1.1), 95), .06, (f, .025), 1.6)
        y += .45 * bp(white(N(.16), r), 1600, 6500) * dec(.16, .03) * 3
        return y + debris(r, .16, 90, .04, (1800, 7000), 'stone', .35)
    return rev(step(r, c(r.uniform(1300, 2100)), c(r.uniform(2200, 3200))), 'street', .16, v + 1, 1, .15)


@clip('step_grass', 4, gain=.36, peak=-7)
def _(r, v):
    def c(k):
        g = np.zeros(N(.2))
        for t in rate_times(.13, lambda t: 420 * np.exp(-((t - .035) / .04) ** 2), r):   # blades snapping
            f = r.uniform(1800, 8500)
            z = bp(white(N(.012), r), f * .7, min(f * 1.4, 18000)) * dec(.012, .01, .0004)
            add(g, z, t, r.uniform(.2, 1))
        return nz(g) * .8 + .8 * thud(r, .2, (120, 65), .07, (420, .04), 1.) * k
    return step(r, c(1.), c(.4), .11)


@clip('step_metal', 4, gain=.42, peak=-6)
def _(r, v):
    def c(k):
        y = hit(.4, plate([185, 210, 170, 230][v] * r.uniform(.98, 1.02), 22, r), .28, r, 4500, .7, .45, -2)
        return y * k + .7 * thud(r, .4, (190, 85), .07, (1800, .02)) * k
    return rev(step(r, c(1.), c(.7)), 'room', .24, v + 3, 1, .2)


@clip('step_suit', 4, gain=.45, peak=-5)
def _(r, v):   # armoured boot: weight, sole plate, ankle actuator
    b = np.zeros(N(.45))
    add(b, servo(r, .14, 240, 620 + 50 * v), 0, .13)
    add(b, thud(r, .3, (140, 52), .15, (800, .04), 1.2), .02, 1.)
    add(b, clunk(r, 640 + 60 * v, .08, .2, 5200, .4), .022, .5)
    add(b, clunk(r, 1150 + 70 * v, .05, .15, 7000, .2), .1, .28)
    add(b, debris(r, .2, 90, .05, (900, 5000), 'stone', .3), .02)
    return rev(b, 'street', .15, v + 1, 1, .15)


@clip('cloth', 2, gain=.28, peak=-9)
def _(r, v):
    d = .34 + .08 * v
    n = N(d)
    x = white(n, r)
    f = 1500 * 2 ** (1.1 * wander(n, r, 14))
    y = tvf(x, f, .8, 'bp') + .35 * tvf(x, f * 2.7, .9, 'bp')
    e = pts(d, [(0, 0), (.05, .8), (.12, .35), (.2, 1), (d, 0)], 'cos') * (1 + .6 * wander(n, r, 45))
    return y * e


# ------------------------------------------------------------------ flight
def jet(r, d, periodic=True, thr=1.):
    n = N(d)
    q = lambda f: np.round(f * d) / d
    a = pnoise(n, lambda f: bandshape(110, .7)(f) * 1.2 + bandshape(420, .8)(f) + .55 * bandshape(1700, .9)(f) + .3 * bandshape(5200, .7)(f), r)
    tb = 1 + .22 * wander(n, r, 28, periodic=True) + .16 * wander(n, r, 7, periodic=True)
    a = a * tb
    for g, tau in ((.55, .0031), (.35, .0047)):   # nozzle resonances
        a = cfilt(a, lambda f, g=g, tau=tau: 1 / (1 - g * np.exp(-2j * np.pi * f * tau) / (1 + 1j * f / 3500)))
    t = T(d)
    whine = sum(g * np.sin(2 * np.pi * (q(f) * t) + .8 * np.sin(2 * np.pi * q(3.) * t)) for f, g in ((1174.7, .5), (2349.3, .3), (3524, .15), (587.3, .4)))
    drone = sum(saw(q(f), n, r.random()) for f in (73.4, 74.1, 110.2))
    return nz(sat(.32 * a / np.std(a) * thr + .02 * whine + .05 * drone, 1.6, circ=True))


@clip('thruster_start', gain=.65, peak=-2)
def _(r, v):
    d = .9
    j = jet(r, d + .3)[:N(d)]
    b = j * pts(d, [(0, 0), (.09, .1), (.13, 1), (.35, .6), (d, 0)], 'cos') * .8
    add(b, arc(.12, r, 160, 6500), 0, .4)
    add(b, clunk(r, 1200, .05, .12), 0, .4)
    add(b, thud(r, .5, (150, 48), .3, (1100, .08)), .1, .9)
    b += .3 * whoosh(r, d, 400, 3800, .18, 1.5, 1.4)
    return rev(sat(nz(b), 1.8), 'street', .18, 2, 1, .4)


@clip('thruster_loop', gain=.45, peak=-4, loop=True)
def _(r, v):
    return jet(r, 4.)


@clip('thruster_boost', gain=.8, peak=-1)
def _(r, v):
    d = 1.5
    j = jet(r, d + .5, thr=1.4)[:N(d)]
    b = j * pts(d, [(0, .2), (.05, 1), (.5, .75), (d, 0)], 'cos')
    b = tvf(b, pts(d, [(0, 1500), (.08, 14000), (d, 900)], 'exp'), .8)
    b += .9 * blast(r, d, 2.2, .04, (9000, 700), (600, 90, .4), (120, 40, .55, 1.2), .6, 3.)
    b += .45 * whoosh(r, d, 300, 5200, .1, 1.6, 1.3)
    f = pts(d, [(0, 420), (.18, 1900), (d, 900)], 'exp')
    b += .12 * (sine(f, N(d)) + .5 * sine(f * 2.01, N(d))) * pts(d, [(0, 0), (.1, 1), (d, 0)])
    return sat(nz(rev(nz(b), 'street', .25, 5, 1, .8)), 2.)


@clip('wind_loop', gain=.4, peak=-4, loop=True)
def _(r, v):   # rushing air in flight, gusts and whistling edges
    d = 10.
    n = N(d)
    y = np.zeros((n, 2))
    g0 = wander(n, r, .7, periodic=True)
    for ch in range(2):
        g = .7 * g0 + .4 * wander(n, r, 1.1, periodic=True)
        w = pnoise(n, tilt(-3.5, 45, 9000, 1), r)
        w = ctile(lambda a, m: tvf(a, 700 * 2 ** (1.1 * m), .8), w, g)
        hw = pnoise(n, tilt(0, 200, 12000, 1), r)
        wh = ctile(lambda a, m: tvf(a, 1050 * 2 ** (.35 * m), 14, 'bp'), hw, g)
        wh2 = ctile(lambda a, m: tvf(a, 2300 * 2 ** (.3 * m), 9, 'bp'), hw, g)
        y[:, ch] = (w / w.std() + .28 * wh / wh.std() * np.clip(.6 + g, 0, 2) + .2 * wh2 / wh2.std()) * 2 ** (.55 * g)
    return y


@clip('sonic_boom', gain=1.)
def _(r, v):   # n wave double crack rolling over the city
    b = np.zeros(N(2.2))
    nw = pts(.09, [(0, 0), (.0008, 1), (.084, -1), (.0846, 0), (.09, 0)])
    add(b, sat(nw * 1.3, 2.5), 0, 1.3)
    for at in (0, .0845):
        add(b, blast(r, .8, 1.2, .02, (12000, 700), (700, 70, .35), (90, 32, .5, 1.2), 1.2, 3.2), at, .7)
    b += .3 * whoosh(r, 2.2, 90, 1600, .08, .8, 1.3)
    b = rev(nz(b), 'plaza', .7, 11, 1, 3.)
    return sat(nz(b), 2.4)
