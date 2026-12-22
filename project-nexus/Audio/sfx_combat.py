"""Melee and abilities. HALCYON's own technology speaks in D: brass modes, teal shimmer, amber low core."""
from parts import *


def shimmer(r, d, f, spread=.012, k=(1, 1.5, 2, 3, 4.02), lfo=5., bright=.6):
    """glassy energy tone made of slowly beating partials"""
    n = N(d)
    y = np.zeros(n)
    for i, m in enumerate(k):
        for s in (-1, 1):
            y += bright ** i * np.sin(2 * np.pi * (phase(f * m * (1 + s * spread * r.uniform(.3, 1) / m), n) + r.random())) \
                * (1 + .35 * np.sin(2 * np.pi * (lfo * r.uniform(.6, 1.4) * T(d) + r.random())))
    return nz(y)


def subdrop(d, f0, f1, t60, a=.003):
    return np.sin(2 * np.pi * phase(sweep(d, f0, f1, t60 * .7), N(d))) * dec(d, t60, a)


def boom(r, d, size=1., gravel=.3, tail='plaza', wet=.5, tl=2., seed=1):
    """layered explosion: snap, fireball with turbulent flutter, ground wave, debris"""
    n = N(d)
    x = blast(r, d, 2 + 5 * size, .05 + .1 * size, (9000, 320), (700 - 250 * size, 60, .5 + 1.0 * size),
              (115 - 30 * size, 30, .5 + 1.0 * size, 1.5), .9, 3.8)
    turb = 1 + .55 * wander(n, r, 22) + .3 * wander(n, r, 55)
    fire = tvf(white(n, r), sweep(d, 3800, 240, .8 + size), .8) * dec(d, .7 + 1.4 * size, .02) * turb
    x = x + .8 * nz(fire)
    # second collapse, a beat later
    add(x, lp(white(n, r), 220) * dec(d, .6 + size, .08), .09 + .07 * size, 2.2)
    x += debris(r, d, 45, .25 + .35 * size, (350, 4200), 'stone', gravel)
    y = rev(nz(x), tail, wet, seed, 1, tl)
    return sat(nz(eq(y, ('pk', 60, .7, -2.5), ('pk', 1300, .5, 4.5), ('hs', 5000, .7, 3))), 2.4)


# ------------------------------------------------------------------ melee
@clip('swing', 4, gain=.5, peak=-4)
def _(r, v):
    d = [.3, .34, .27, .38][v]
    y = whoosh(r, d, 260 + 30 * v, 2100 + 260 * v, [.45, .55, .4, .6][v], 1.2, 2.6)
    n = len(y)
    hum = sine(pts(d, [(0, 150), (d * .5, 235), (d, 140)]), n) * whoosh(r, d, 200, 300, .5) * .3
    return y + hum


@clip('swing_heavy', gain=.62, peak=-3)
def _(r, v):
    d = .62
    y = whoosh(r, d, 90, 1100, .6, .9, 2.4, .2) + .6 * whoosh(r, d, 55, 260, .62, 1.6, 2)
    n = len(y)
    c = saw(pts(d, [(0, 55), (d * .6, 98), (d, 52)]), n) * (T(d) / d) ** 1.5 * np.minimum(1, (d - T(d)) / .2)
    return sat(nz(y + .3 * lp(c, 500)), 1.6)


@clip('blade_hit', 3, gain=.68, peak=-1.5)
def _(r, v):   # hot edge bites: steel, sizzle, body
    d = .6
    f = [1180, 1420, 990][v]
    y = hit(d, plate(f, 16, r, .5), .4, r, 13000, 1.1, .4, -1)
    y += .8 * arc(d, r, 380, 6500) * dec(d, .16)
    y += .8 * thud(r, d, (230, 62), .16, (1800, .03))
    y += .35 * bp(white(N(d), r), 3500, 9000) * dec(d, .3, .01) * (1 + .6 * wander(N(d), r, 70))
    return rev(sat(nz(y), 2.2), 'room', .22, v + 1, 1, .2)


@clip('parry', gain=.8, peak=-1)
def _(r, v):   # ringing, triumphant, unmistakable
    d = 1.3
    y = hit(d, mtof(86) * np.array([1, 1.5, 2.01, 2.76, 3.98, 5.4, 6.9]), 1.1, r, 16000, 1.4, .4, -1.5)
    y += .5 * modal(d, plate(640, 18, r), .35, r, .5, -1)
    y += .8 * thud(r, d, (280, 70), .16, (3000, .02))
    y += .4 * hp(white(N(d), r) * dec(d, .12), 6000)
    return rev(sat(nz(y), 1.8), 'hall', .3, 2, 1, 1.)


@clip('block', gain=.62, peak=-2)
def _(r, v):
    d = .45
    y = hit(d, plate(310, 22, r), .26, r, 8000, 1.4, .45, -1) + .55 * thud(r, d, (190, 65), .15, (2200, .04)) + .5 * clunk(r, 1250, .09, d, 9000, .2)
    return rev(sat(nz(y), 2.), 'room', .22, 3, 1, .2)


@clip('hammer_slam', gain=1.)
def _(r, v):
    d = 1.6
    y = 1.2 * thud(r, d, (135, 32), .75, (700, .14), 1.4)
    y += .8 * hit(d, plate(175, 26, r), .8, r, 4500, 1., .5, -3)
    y += .7 * blast(r, d, 2.4, .04, (8000, 400), (600, 70, .5), (100, 34, .6, 1.), .8, 3.)
    y += debris(r, d, 90, .35, (300, 3800), 'stone', .5)
    y = rev(nz(y), 'street', .45, 4, 1, 1.4)
    return sat(nz(eq(y, ('pk', 1500, .5, 5), ('hs', 5000, .7, 3))), 2.6)


@clip('blade_on', gain=.6, peak=-3)
def _(r, v):   # plasma edge draws itself out of the gauntlet
    d = .75
    n = N(d)
    f = pts(d, [(0, 36), (.16, 160), (.3, 92), (d, 98)], 'exp')
    y = tvf(saw(f, n) + saw(f * 1.008, n, .3) + .5 * saw(f * 2.003, n, .6), pts(d, [(0, 200), (.12, 7500), (.35, 2200), (d, 1200)], 'exp'), 2.2)
    y = nz(y) * pts(d, [(0, 0), (.05, 1), (.3, .7), (d, 0)], 'cos')
    y += .7 * arc(d, r, 330, 7000) * dec(d, .22) + .4 * whoosh(r, d, 400, 5200, .18, 1.5, 1.2)
    add(y, clunk(r, 1300, .06, .15), 0, .5)
    return rev(sat(nz(y), 1.8), 'room', .2, 2, 1, .2)


@clip('blade_loop', gain=.4, peak=-6, loop=True)
def _(r, v):
    d = 2.
    n = N(d)
    y = sum(g * saw(f, n, r.random()) for f, g in ((98, 1), (98.5, .9), (196, .4), (147, .3)))
    lfo = 1 + .18 * np.sin(2 * np.pi * 7 * T(d)) + .12 * np.sin(2 * np.pi * 11.5 * T(d) + 1)
    y = ctile(lambda a, m: tvf(a, 1100 * m ** 2, 1.8), y, lfo) * lfo
    hiss = pnoise(n, bandshape(5200, .5), r) * (1 + .5 * wander(n, r, 40, periodic=True))
    crk = np.zeros(n)
    for _ in range(26):
        cadd(crk, arc(.04, r, 300, 6000) * dec(.04, .03), r.integers(n), r.uniform(.05, .3))
    return sat(nz(y) + .07 * hiss + crk, 1.5, circ=True)


@clip('shield_throw', gain=.65, peak=-2)
def _(r, v):
    d = .75
    n = N(d)
    spin = .5 + .5 * np.sin(2 * np.pi * phase(pts(d, [(0, 9), (.2, 17), (d, 21)]), n))
    y = whoosh(r, d, 350, 2600, .22, 1.4, 1.5) * (.35 + .65 * spin)
    y += .3 * nz(modal(d, mtof(69) * np.array([1, 1.51, 2.76, 4.1, 5.4]), .7, r, .4, -2)) * (.3 + .7 * spin)
    add(y, clunk(r, 900, .08, .2, 6000, 1.), 0, .6)
    return rev(nz(y), 'street', .22, 3, 1, .5)


@clip('shield_catch', gain=.7, peak=-2)
def _(r, v):
    b = np.zeros(N(.8))
    w = whoosh(r, .18, 500, 2600, .92, 1.4, 1.5)
    add(b, w, 0, .4)
    add(b, hit(.6, mtof(69) * np.array([1, 1.51, 2.76, 4.1, 5.4, 6.7]), .4, r, 9000, .9, .5, -2), .16, .9)
    add(b, thud(r, .3, (210, 70), .14, (1500, .03)), .16, .9)
    add(b, clunk(r, 1100, .06, .15), .235, .4)
    return rev(sat(nz(b), 1.7), 'room', .22, 2, 1, .2)


# ------------------------------------------------------------------ abilities
@clip('dash', 2, gain=.62, peak=-2)
def _(r, v):
    d = .5
    y = whoosh(r, d, 240, 3400 + 500 * v, .16, 1.0, 1.3)
    y += .8 * subdrop(d, 170, 48, .3) + .35 * shimmer(r, d, mtof(62 + 5 * v)) * dec(d, .3, .01)
    y += .5 * blast(r, d, 1.4, .012, (6000, 700), (500, 120, .12), (120, 50, .15, .6), .3, 2.)
    return rev(sat(nz(y), 1.8), 'street', .2, v + 2, 1, .4)


@clip('shield_up', gain=.6, peak=-3)
def _(r, v):
    d = 1.1
    n = N(d)
    y = np.zeros(n)
    for i, m in enumerate((50, 57, 62, 66, 69)):
        s = shimmer(r, d - i * .045, mtof(m), lfo=7) * pts(d - i * .045, [(0, 0), (.09, 1), (.35, .55), (d - i * .045, 0)], 'cos')
        add(y, s, i * .045, .42)
    y += .5 * whoosh(r, d, 300, 4200, .2, 1.8, 1.4) + .6 * subdrop(d, 60, 92, .5, .04)
    add(y, clunk(r, 700, .1, .2), 0, .4)
    return rev(sat(nz(y), 1.4), 'hall', .22, 3, 1, .8)


@clip('shield_down', gain=.52, peak=-4)
def _(r, v):
    d = .8
    n = N(d)
    g = 2 ** (-1.1 * (T(d) / d) ** 1.4)
    y = sum(shimmer(r, d, mtof(m) * g, lfo=11) for m in (69, 66, 62, 57)) * dec(d, .75, .01)
    y = nz(tvf(y, sweep(d, 7000, 300, .8), 1.4)) + .3 * whoosh(r, d, 200, 2200, .1, 1.4, 1.6) + .35 * arc(d, r, 120, 4500) * dec(d, .3)
    return rev(nz(y), 'hall', .2, 2, 1, .6)


@clip('missiles', 3, gain=.7, peak=-1.5)
def _(r, v):   # micro missile: pop, ignition, screaming departure
    d = 1.05
    n = N(d)
    b = np.zeros(n)
    add(b, thud(r, .25, (260, 80), .1, (2600, .03)), 0, 1.)
    add(b, clunk(r, 1500, .05, .1), 0, .4)
    e = pts(d, [(0, 0), (.05, 0), (.075, 1), (.3, .75), (d, 0)], 'cos') ** 1.3
    f = pts(d, [(0, 900), (.09, 3200 + 300 * v), (d, 700)], 'exp')
    fl = 1 + .5 * wander(n, r, 60)
    b += 1.6 * nz(tvf(white(n, r), f, 1.2, 'bp') + .5 * tvf(white(n, r), f * .22, 1.2, 'bp')) * e * fl
    b += .22 * nz(sine(f * .62 * (1 + .01 * wander(n, r, 30)), n) + .5 * sine(f * .93, n)) * e
    return rev(sat(nz(b), 2.2), 'street', .3, v + 4, 1, .9)


@clip('beam_start', gain=.75, peak=-1.5)
def _(r, v):
    d = .8
    n = N(d)
    f = sweep(d, 640, 73.4, .3)
    y = nz(tvf(saw(f, n) + saw(f * 1.007, n) + saw(f * 1.5, n), sweep(d, 14000, 1500, .5), 1.8)) * dec(d, 1.1, .004)
    y += .9 * blast(r, d, 1.5, .03, (14000, 900), (700, 110, .3), (120, 40, .4, 1.), 1., 2.8) + .6 * arc(d, r, 350, 7000) * dec(d, .3)
    return rev(sat(nz(y), 2.), 'street', .25, 3, 1, .6)


def beam(r, d, root=73.4, circ=True, bright=1500):
    """coherent energy column: stacked saws, comb motion, roaring air"""
    n = N(d)
    q = lambda f: np.round(f * d) / d   # whole cycles per loop
    y = sum(g * saw(q(root * k), n, r.random()) for k, g in
            ((1, 1), (1.006, .9), (.994, .9), (1.5, .5), (2.007, .6), (2.99, .35), (4.01, .25)))
    m = q(6.5)
    lfo = np.sin(2 * np.pi * m * T(d)) + .6 * np.sin(2 * np.pi * q(10.7) * T(d) + 1)
    y = ctile(lambda a, l: tvf(a, bright * 2 ** (.55 * l), 2.4), y, lfo)
    air = pnoise(n, lambda f: bandshape(900, 1.)(f) + .5 * bandshape(4300, .6)(f), r) * (1 + .3 * wander(n, r, 25, periodic=True))
    sing = sum(np.sin(2 * np.pi * (q(root * k) * T(d) + r.random())) * (1 + .5 * np.sin(2 * np.pi * (q(w) * T(d) + r.random()))) for k, w in ((8, 3.3), (12, 4.7), (16.05, 5.9)))
    return nz(sat(.8 * nz(y) + .11 * air + .1 * sing, 2., circ=True))


@clip('beam_loop', gain=.6, peak=-3, loop=True)
def _(r, v):
    return beam(r, 3.)


@clip('beam_end', gain=.6, peak=-3)
def _(r, v):
    d = .8
    n = N(d)
    f = 73.4 * 2 ** (-1.2 * T(d) / d)
    y = nz(tvf(saw(f, n) + saw(f * 1.007, n) + .5 * saw(f * 2.01, n), sweep(d, 5000, 120, .8), 2.)) * dec(d, .7)
    y += .5 * whoosh(r, d, 300, 2800, .05, 1.2, 1.4) + .4 * arc(d, r, 200, 5000) * dec(d, .35)
    return rev(sat(nz(y), 1.7), 'street', .35, 4, 1, .8)


@clip('emp', gain=.9)
def _(r, v):   # inhale, crack, and every circuit nearby dies
    d = 2.2
    n = N(d)
    b = np.zeros(n)
    k = .28
    s = whoosh(r, k, 200, 5000, .97, 1.8, 1.6)
    add(b, s, 0, .6)
    e = 1.9
    ne = N(e)
    x = blast(r, e, 1.8, .04, (15000, 600), (600, 70, .5), (130, 30, .8, 1.5), 1.2, 3.4)
    z = arc(e, r, 380, 6500, lambda t: np.exp(-t / .3)) * dec(e, 1.2)
    f = sweep(e, 1700, 40, 1.1)
    w = nz(fm(f, 1.007, 3 * dec(e, .8), ne) + .6 * pulse(f * .5, ne, .3)) * dec(e, 1.2)
    w = crush(w, sweep(e, 22000, 2500, 1.), 6)
    add(b, x + .7 * z + .5 * w, k)
    # dying relays
    for t in np.cumsum(r.uniform(.04, .16, 9)) + k + .15:
        add(b, arc(.05, r, 400, 4000) * dec(.05, .04), t, .3 * r.uniform(.4, 1))
    return sat(nz(rev(b, 'plaza', .4, 5, 1, 1.4)), 2.)


@clip('gravity_well', gain=.85, peak=-1.5)
def _(r, v):   # 4 s: space folds, everything leans in, then collapses
    d = 4.
    n = N(d)
    t = T(d)
    pull = pts(d, [(0, 0), (.5, .5), (3.2, 1), (3.35, .1), (d, 0)], 'cos')
    rot = 2 * np.pi * phase(pts(d, [(0, .8), (3.2, 7)]), n)
    low = nz(saw(pts(d, [(0, 62), (3.2, 34)]), n) + saw(pts(d, [(0, 62.7), (3.2, 34.6)]), n))
    low = tvf(low, 180 + 420 * (.5 + .5 * np.sin(rot)) * pull, 3.)
    sh = 0   # shepard tones falling for ever
    for i in range(7):
        u = (i / 7 + t / 5.) % 1
        sh = sh + np.sin(2 * np.pi * phase(1600 * 2 ** (-6 * u), n)) * np.sin(np.pi * u) ** 2
    air = tvf(white(n, r), 300 * 2 ** (1.6 * np.sin(rot * .5) + 1.2 * pull), 2.5, 'bp') * 3
    y = 1.0 * nz(low) + .42 * nz(sh) + .6 * nz(air) * (.7 + .3 * np.sin(rot))
    y = y * pull * (1 + .25 * np.sin(rot))
    y += .5 * debris(r, d, 16, 9., (250, 2600), 'stone') * pull
    b = nz(y)
    x = blast(r, .8, 4, .06, (4000, 300), (400, 60, .5), (95, 28, .7, 1.7), .5, 3.5)
    add(b, x, 3.22, 1.1)
    add(b, subdrop(.5, 150, 38, .4), 0, .6)
    return sat(nz(rev(b, 'huge', .3, 2, 1, .4)), 1.8)


def slowtape(r, d, up):
    n = N(d)
    u = T(d) / d
    k = 2 ** (-3.2 * (u if not up else 1 - u) ** 1.2)
    chord = sum(saw(mtof(m) * k * (1 + dt), n, r.random()) for m in (50, 57, 62, 66) for dt in (-.003, .003))
    y = tvf(chord, 200 + 5200 * k, 1.5)
    tick = np.maximum(0, np.sin(2 * np.pi * phase(13 * k, n))) ** 24 * bp(white(n, r), 900, 6000) * 4
    return nz(y), tick, k


@clip('time_slow_in', gain=.72, peak=-2)
def _(r, v):
    d = 1.6
    y, tick, k = slowtape(r, d, False)
    b = y * pts(d, [(0, 0), (.03, 1), (d, .1)]) * .7 + tick * .5
    b += .9 * subdrop(d, 120, 30, 1.4, .05) + .4 * whoosh(r, d, 150, 4500, .1, 1.2, 1.3)
    add(b, thud(r, .5, (160, 45), .3), 0, .8)
    return sat(nz(rev(b, 'huge', .35, 3, 1, 1.2)), 1.5)


@clip('time_slow_out', gain=.7, peak=-2)
def _(r, v):
    d = 1.1
    y, tick, k = slowtape(r, d, True)
    b = (y * .7 + tick * .5 + .6 * whoosh(r, d, 150, 5200, .93, 1.4, 1.8)) * pts(d, [(0, .05), (d * .92, 1), (d, 0)])
    b = np.pad(b, (0, N(.4)))
    add(b, thud(r, .4, (220, 60), .25, (2500, .04)), d * .94, .9)
    add(b, shimmer(r, .4, 587) * dec(.4, .4), d * .94, .25)
    return sat(nz(rev(b, 'hall', .25, 3, 1, .8)), 1.6)


@clip('chain', 3, gain=.68, peak=-1.5)
def _(r, v):   # lightning hop
    d = .5
    n = N(d)
    y = arc(d, r, 520, 6000 + 900 * v, lambda t: np.exp(-t / .09)) * dec(d, .32, .0003)
    y += .8 * hp(white(n, r) * dec(d, .02, .0001), 2500) + .5 * blast(r, d, .6, .01, (14000, 1500), (900, 140, .12), (170, 55, .15, .7), 1., 2.4)
    y += .3 * nz(saw(sweep(d, 2600, 120, .2), n) * dec(d, .2))
    return rev(sat(nz(y), 2.4), 'street', .28, v + 2, 1, .8)


@clip('teleport', gain=.72, peak=-2)
def _(r, v):
    b = np.zeros(N(1.5))
    a = whoosh(r, .34, 250, 6500, .96, 2.2, 1.8) + .5 * shimmer(r, .34, 294 * 2 ** (2 * (T(.34) / .34) ** 2)) * (T(.34) / .34) ** 2
    add(b, a, 0, .7)
    add(b, thud(r, .5, (240, 40), .35, (3000, .02)), .345, 1.1)
    add(b, friedlander(.8), .345, .9)
    p = whoosh(r, .5, 200, 3600, .06, 1.2, 1.3)
    add(b, p, .35, .5)
    for i, m in enumerate((86, 81, 78, 74, 69)):
        add(b, modal(.6, mtof(m) * np.array([1, 2.01, 3.9]), .5, r, .6, -6), .37 + .035 * i, .2)
    return rev(sat(nz(b), 1.6), 'hall', .3, 4, 1, 1.)


@clip('heal', gain=.55, peak=-4)
def _(r, v):   # warm breath and rising brass bells
    d = 1.8
    b = np.zeros(N(d))
    for i, m in enumerate((62, 66, 69, 74, 78, 81)):
        add(b, modal(1.2, mtof(m) * np.array([1, 2, 3.01, 4.2]), 1.2, r, .7, -7), .08 * i, .3)
    n = N(d)
    pad = sum(tvf(saw(mtof(m) * (1 + k), n, r.random()), pts(d, [(0, 300), (.6, 2200), (d, 500)]), 1.) for m in (50, 57, 66) for k in (-.004, .004))
    b += .5 * nz(pad) * pts(d, [(0, 0), (.45, 1), (d, 0)], 'cos')
    b += .22 * whoosh(r, d, 700, 5000, .35, 1.4, 1.6)
    return rev(nz(b), 'hall', .35, 5, 1, 1.4)


@clip('ultimate_charge', gain=.85, peak=-1)
def _(r, v):   # 2.5 s riser
    d = 2.5
    n = N(d)
    t = T(d)
    u = t / d
    f = 36.7 * 2 ** (3 * u ** 1.5)
    y = sum(saw(f * k * (1 + e), n, r.random()) * g for k, g in ((1, 1), (2, .8), (3, .5), (4, .4)) for e in (-.006, .006))
    y = nz(tvf(y, 160 + 9000 * u ** 2.2, 2.))
    trem = .5 + .5 * np.sign(np.sin(2 * np.pi * phase(4 + 28 * u ** 2, n)))
    trem = lp(trem, 180, 1)
    y = y * (1 - .55 * trem * u)
    sh = 0
    for i in range(6):
        w = (i / 6 + t / 3.2) % 1
        sh = sh + np.sin(2 * np.pi * phase(110 * 2 ** (5 * w), n)) * np.sin(np.pi * w) ** 2
    y += .4 * nz(sh) + .6 * whoosh(r, d, 120, 7500, .985, 1.8, 1.5) + .6 * arc(d, r, 30, 6500, lambda q: .3 + 8 * (q / d) ** 2) * u
    y += .7 * lp(white(n, r), 90) * 3 * u
    y = y * (.08 + .92 * u ** 1.3) * np.minimum(1, (d - t) / .015)
    return np.clip(sat(nz(y), 2.), -1, 1)


@clip('ultimate_blast', gain=1.)
def _(r, v):   # huge, 6 s
    d = 4.2
    n = N(d)
    b = np.zeros(n)
    add(b, boom(r, 3.6, 1.35, .35, 'plaza', .4, .3, 7), 0, 1.)
    add(b, friedlander(9., .12), 0, .8)
    add(b, subdrop(d, 95, 24, 3.2, .004), .02, 1.1)
    ch = sum(saw(mtof(m) * (1 + e), n, r.random()) for m in (26, 38, 45, 50, 57, 62, 66) for e in (-.007, 0, .007))
    ch = nz(tvf(ch, sweep(d, 13000, 180, 2.4), 1.1)) * dec(d, 3.4, .01)
    b += .5 * ch
    b += .45 * nz(tvf(white(n, r), pts(d, [(0, 9000), (.5, 1500), (d, 250)], 'exp'), .8, 'lp')) * dec(d, 3.6, .02) * (1 + .5 * wander(n, r, 14))
    b += .4 * arc(d, r, 260, 6000, lambda t: np.exp(-t / .5)) * dec(d, 2.2)
    for i, m in enumerate((74, 81, 85, 88)):
        add(b, modal(3., mtof(m) * np.array([1, 2.01, 2.76, 4.1]), 2.8, r, .5, -5), .25 + i * .09, .09)
    y = rev(nz(b), 'huge', .5, 3, 1, 2.6)
    y = sat(nz(y), 2.8)[:N(6.0)]
    return y


@clip('boom_small', 3, gain=.8)
def _(r, v):
    return boom(r, 1.1, .12 + .05 * v, .3, 'street', .36, 1.1, 1 + v)


@clip('boom_big', 3, gain=1.)
def _(r, v):
    return boom(r, 2.6, .85 + .15 * v, .38, 'plaza', .5, 2.2, 3 + v)


@clip('shockwave', gain=.9)
def _(r, v):
    d = 1.5
    y = 1.2 * thud(r, d, (120, 30), .8, (500, .1)) + .9 * whoosh(r, d, 70, 1900, .07, .9, 1.4) + .6 * friedl(d)
    y += .4 * tvf(white(N(d), r), sweep(d, 2800, 90, 1.), 3, 'bp') * dec(d, 1.) * 3
    y += debris(r, d, 40, .3, (300, 3000), 'stone', .3)
    return sat(nz(rev(nz(y), 'street', .42, 6, 1, 1.4)), 2.3)


def friedl(d):
    y = np.zeros(N(d))
    return add(y, friedlander(6., .08))


@clip('land_heavy', gain=.85)
def _(r, v):   # superhero landing: foot, knee, fist, stone gives way
    d = 1.3
    b = np.zeros(N(d))
    add(b, thud(r, .8, (125, 34), .5, (650, .1), 1.3), 0, 1.2)
    add(b, clunk(r, 380, .16, .35, 3800, .8), .0, .5)
    add(b, thud(r, .4, (150, 50), .2, (900, .05)), .085, .55)
    add(b, clunk(r, 760, .1, .25, 5200, .6), .095, .4)
    b += debris(r, d, 120, .22, (350, 4200), 'stone', .6)
    b += .35 * whoosh(r, d, 160, 1200, .06, .8, 1.6)
    return sat(nz(rev(nz(b), 'street', .3, 2, 1, .8)), 2.3)


@clip('land_soft', gain=.5, peak=-5)
def _(r, v):
    d = .4
    b = .7 * thud(r, d, (120, 62), .1, (1500, .05), 1.6) + .8 * bp(white(N(d), r), 900, 4500) * dec(d, .12, .008)
    add(b, clunk(r, 1100, .05, .12, 5000, .3), .02, .2)
    return rev(nz(b), 'street', .14, 1, 1, .2)
