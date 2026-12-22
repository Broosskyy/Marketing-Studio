"""Creatures: voxel invaders, Mawgrid the labyrinth eater, security bots and Motte the brass moth."""
from sfx_combat import *


def chip(r, d, notes, w=.25, rate=None):
    """stepped arpeggio on a pulse channel"""
    n = N(d)
    k = len(notes)
    f = mtof(np.array(notes))[np.minimum((np.arange(n) * k // n), k - 1)]
    return pulse(f, n, w)


def pxvoice(r, d, f, w=.25, bits=4, rate=11025, breath=.35):
    """small voxel throat: pulse source, jaw formant, hold down crush, a bit of air"""
    n = N(d)
    f = np.broadcast_to(f, (n,)) * (1 + .03 * wander(n, r, 45))
    s = pulse(f, n, w) + .5 * pulse(f * .5, n, .5)
    s = s + breath * white(n, r) * (1 + np.sign(np.sin(2 * np.pi * phase(f, n))))
    u = T(d) / d
    s = formants(s, [(600 + 900 * np.sin(np.pi * u), 2.5, 1.6), (1900 + 500 * np.sin(np.pi * u), 4, 1.), (300 * np.ones(n), 1.5, 1.)]) + .3 * s
    return crush(nz(s), rate, bits)


@clip('px_spawn', gain=.6, peak=-3)
def _(r, v):   # cubes assemble: rising crumbs, then a solid drop
    d = 1.1
    b = np.zeros(N(d))
    t, i = 0., 0
    while t < .62:
        k = .035
        f = mtof(45 + [0, 3, 7, 10][i % 4] + 12 * (i // 4))
        add(b, crush(pulse(f, N(k), .25) * dec(k, .06), 16000, 4), t, .3 + .02 * i)
        add(b, thud(r, .08, (200 + 25 * i, 110 + 10 * i), .05, (1500, .02)), t, .25)
        t += .036
        i += 1
    b += .3 * crush(whoosh(r, d, 200, 4200, .56, 1.6, 1.8), 12000, 5)
    add(b, thud(r, .4, (190, 44), .28, (1500, .05), 1.2), .62, 1.1)
    add(b, crush(pulse(sweep(.3, 440, 110, .2), N(.3), .5) * dec(.3, .25), 9000, 4), .62, .4)
    return rev(sat(nz(b), 1.9), 'street', .2, 3, 1, .4)


@clip('px_step', 3, gain=.35, peak=-7)
def _(r, v):
    d = .16
    y = thud(r, d, (170 - 15 * v, 70), .07, (1100, .025), 1.2)
    y = y + .45 * crush(bp(white(N(d), r), 700, 3500) * dec(d, .05) * 3, 7000, 4) + .2 * pulse(mtof(45 + 3 * v), N(d), .25) * dec(d, .06)
    return sat(nz(y), 1.5)


@clip('px_chirp', 4, gain=.42, peak=-5)
def _(r, v):   # curious, slightly menacing gibberish
    seq = [[(0, .09, 300, 520), (.1, .13, 480, 260)], [(0, .06, 420, 430), (.07, .06, 560, 540), (.14, .15, 640, 240)],
           [(0, .22, 190, 350), (.23, .07, 520, 700)], [(0, .05, 700, 500), (.06, .05, 600, 420), (.12, .05, 500, 350), (.18, .12, 300, 180)]][v]
    b = np.zeros(N(.45))
    for t, k, a, z in seq:
        y = pxvoice(r, k, pts(k, [(0, a), (k, z)], 'exp'), [.25, .5, .125, .25][v]) * np.minimum(1, np.minimum(T(k), k - T(k)) / .006)
        add(b, y, t, 1.)
    return rev(lp(b, 9000), 'street', .12, v + 1, 1, .2)


@clip('px_death', 4, gain=.6, peak=-2.5)
def _(r, v):   # squeal collapses into a heap of cubes
    d = .85
    b = np.zeros(N(d))
    k = .26
    y = pxvoice(r, k, pts(k, [(0, 700 - 60 * v), (.05, 900), (k, 130)], 'exp'), .25, 4, sweep(k, 16000, 4000, k)) * dec(k, .35)
    add(b, y, 0, .7)
    add(b, thud(r, .4, (230, 52), .22, (2000, .04)), .05, 1.)
    b += np.pad(debris(r, d - .07, 120, .16, mat='vox', g=.55), (N(.07), 0))[:len(b)]
    b += np.pad(debris(r, d - .07, 80, .18, (500, 3500), 'stone', .7), (N(.07), 0))[:len(b)]
    for i in range(6):
        add(b, thud(r, .1, (260 * r.uniform(.8, 1.3), 120), .05, (1500, .02)), .12 + .07 * i + r.uniform(0, .03), .4 * .78 ** i)
    return rev(sat(nz(b), 2.), 'street', .2, v + 2, 1, .3)


# ------------------------------------------------------------------ boss
def beast(r, d, f, rough=.75, jaw=None, broken=.5):
    """three throats, sub, and the arcade cabinet that swallowed it"""
    n = N(d)
    jaw = jaw or ((300, 760, 700, 360), (850, 1350, 1150, 780), (2300, 2900, 2600, 2000))
    y = growl(r, d, f, rough, .9, .6, jaw, .06)
    y += .75 * growl(r, d, f * .497, .9, 1., .4, tuple(tuple(q * .72 for q in j) for j in jaw), .07)
    y += .4 * growl(r, d, f * 2.6, .5, .3, .9, tuple(tuple(q * 1.35 for q in j) for j in jaw), .09)
    env = follow(y, .004, .05)
    env = env / env.max()
    g = np.zeros(n)                     # hardware: gated detuned pulse arps, ring mod, falling sample clock
    step_ = N(.031)
    notes = 2. ** (np.array([0, 3, 6, 11, 12, 15, 18, 1]) / 12)
    seq = notes[r.integers(0, 8, n // step_ + 1)] * r.choice([1, 2, 4], n // step_ + 1)
    ff = np.broadcast_to(f, (n,)) * np.repeat(seq, step_)[:n]
    g = pulse(ff, n, .25) + .6 * pulse(ff * 1.013, n, .125)
    gate = np.repeat((r.random(n // step_ + 1) > .3).astype(float), step_)[:n]
    g = crush(g * gate, pts(d, [(0, 5200), (d * .35, 13000), (d, 2100)], 'exp'), 3)
    ring = y * np.sign(np.sin(2 * np.pi * phase(pts(d, [(0, 90), (d * .4, 310), (d, 47)]), n)))
    y = y + broken * (.40 * g * env + .5 * crush(ring, 8000, 4))
    y += .8 * lp(y, 160)
    return nz(y)


@clip('boss_roar', 3, gain=1.)
def _(r, v):
    d = [2.9, 2.3, 3.4][v]
    f = [pts(d, [(0, 48), (.25, 104), (1.2, 92), (d, 36)], 'exp'), pts(d, [(0, 82), (.12, 142), (.9, 76), (d, 40)], 'exp'),
         pts(d, [(0, 36), (.7, 68), (1.3, 122), (2.2, 88), (d, 31)], 'exp')][v]
    e = [pts(d, [(0, 0), (.09, .8), (.35, 1), (1.7, .8), (d, 0)], 'cos'), pts(d, [(0, 0), (.03, 1), (1.2, .7), (d, 0)], 'cos'),
         pts(d, [(0, 0), (.6, .45), (1.2, 1), (2.3, .8), (d, 0)], 'cos')][v]
    y = beast(r, d, f, broken=[.5, .75, .6][v]) * e
    y = sat(comp(nz(y), -20, 3, .005, .1, 6), 2.8)
    y += .5 * subdrop(d, 60, 30, 2.2, .1)
    return sat(nz(rev(nz(y), 'plaza', .42, 3 + v, 1, 1.9)), 1.8)


@clip('boss_step', 2, gain=1.)
def _(r, v):
    d = 1.8
    b = 1.5 * thud(r, d, (78 - 6 * v, 25), 1.2, (380, .2), 1.2)
    b += .4 * hit(d, plate(84, 30, r), .8, r, 2600, .8, .5, -4)
    b += debris(r, d, 110, .35, (220, 2600), 'stone', .6)
    b += .3 * crush(debris(r, d, 40, .25, mat='vox'), 9000, 4)
    b = eq(nz(b), ('pk', 50, .7, -3), ('pk', 1100, .5, 8), ('hs', 5000, .7, 4))
    return sat(nz(rev(nz(b), 'plaza', .45, 6 + v, 1, 1.6)), 2.6)


@clip('boss_bite', gain=.95)
def _(r, v):
    d = 1.1
    b = np.zeros(N(d))
    add(b, beast(r, .4, pts(.4, [(0, 60), (.4, 150)], 'exp')) * pts(.4, [(0, 0), (.3, 1), (.4, .3)]), 0, .7)
    a = .36
    add(b, whoosh(r, .3, 150, 1900, .9, 1., 1.6), a - .28, .5)
    add(b, thud(r, .6, (190, 42), .35, (1300, .06), 1.4), a, 1.4)
    for i in range(9):      # teeth of cabinet steel meshing
        add(b, clunk(r, r.uniform(420, 1500), .14, .3, 8000, .5), a + .004 * i + r.uniform(0, .02), .5)
    add(b, crush(pulse(sweep(.25, 900, 60, .16), N(.25), .25) * dec(.25, .2), 7000, 3), a, .5)
    b += np.pad(debris(r, .6, 90, .12, (500, 4000), 'stone', .5), (N(a), len(b)))[:len(b)]
    return sat(nz(rev(nz(b), 'street', .3, 6, 1, .9)), 2.5)


@clip('boss_beam', gain=.95)
def _(r, v):   # 3 s: corrupted light vomited in a column
    d = 3.
    n = N(d)
    u = pts(d, [(0, 0), (.42, .3), (.46, 1), (2.6, .9), (d, 0)], 'cos')
    x = beam(r, d, 55, bright=1900)
    f = 55 * 2 ** (pts(d, [(0, -1), (.45, 0), (d, -.15)]))
    g = np.repeat(mtof(33 + np.array([0, 12, 6, 13, 24, 18, 1, 25])[r.integers(0, 8, 110)]), N(d) // 110 + 1)[:n]
    c = crush(pulse(g * 2, n, .125) + pulse(g, n, .25), 9000 * (1 + .5 * np.sin(2 * np.pi * phase(7, n))), 3)
    b = (x + .42 * c + .5 * beast(r, d, f * 1.3, broken=.2)) * u
    pre = whoosh(r, .46, 150, 6000, .97, 2, 1.7) + .6 * arc(.46, r, 90, 6000)
    add(b, pre, 0, .7)
    add(b, blast(r, 1., 2.5, .05, (12000, 600), (600, 70, .5), (110, 34, .7, 1.4), 1., 3.4), .44, 1.1)
    b += .35 * arc(d, r, 170, 6500) * u
    return sat(nz(rev(nz(b), 'plaza', .3, 8, 1, 1.)), 2.3)


@clip('boss_hurt', gain=.9)
def _(r, v):
    d = 1.15
    y = beast(r, d, pts(d, [(0, 210), (.06, 330), (.35, 170), (d, 62)], 'exp'), .6, ((700, 1000, 500, 350), (1500, 1900, 1200, 850), (2900, 3300, 2700, 2200)), .9)
    y = sat(y * pts(d, [(0, 0), (.015, 1), (.4, .75), (d, 0)], 'cos'), 3.)
    add(y, thud(r, .4, (180, 50), .22, (1500, .04)), 0, .7)
    return sat(nz(rev(nz(y), 'plaza', .36, 4, 1, 1.2)), 1.7)


@clip('boss_death', gain=1.)
def _(r, v):   # 6 s: last roar loses its clock, hardware shuts down, maze collapses
    b = np.zeros(N(5.2))
    d = 3.6
    n = N(d)
    y = beast(r, d, pts(d, [(0, 70), (.35, 150), (1.2, 105), (2.4, 48), (d, 17)], 'exp'), .8, None, .9)
    y = y * pts(d, [(0, 0), (.08, 1), (2., .85), (d, 0)], 'cos')
    y = .6 * y + .6 * crush(y, pts(d, [(0, 20000), (1.4, 9000), (d, 700)], 'exp'), 5)
    add(b, sat(nz(y), 2.4), 0, .9)
    ar = [81, 78, 74, 71, 69, 65, 62, 59, 57, 53, 50, 45, 41, 38, 33, 29, 26, 21]        # game over cascade
    t = 1.5
    for i, m in enumerate(ar):
        k = .07 + .014 * i
        add(b, crush(pulse(mtof(m) * (1 - .15 * T(k) / k), N(k), .25) * dec(k, k * 1.6), 14000 * .86 ** i + 1200, 4), t, .3)
        t += k * .8
    add(b, blast(r, 2., 5, .1, (6000, 300), (450, 50, .9), (95, 26, 1.3, 1.6), .7, 3.6), 3.35, 1.25)
    b[N(3.35):] += debris(r, 5.2 - 3.35, 120, .5, (220, 3200), 'stone', .7)[:len(b) - N(3.35)]
    b[N(3.45):] += debris(r, 5.2 - 3.45, 70, .4, mat='vox', g=.35)[:len(b) - N(3.45)]
    add(b, subdrop(2.4, 70, 22, 2.2), 2.7, .5)
    return sat(nz(rev(nz(b), 'huge', .38, 5, 1, 1.6)), 2.1)[:N(6.2)]


# ------------------------------------------------------------------ bots, motte
@clip('bot_alert', gain=.6, peak=-3)
def _(r, v):   # brass klaxon throat, two stern rising calls
    b = np.zeros(N(.75))
    for t, m, k in ((0, 62, .16), (.2, 69, .34)):
        n = N(k)
        f = mtof(m) * (1 + .03 * np.exp(-T(k) / .02)) * (1 + .004 * np.sin(2 * np.pi * 27 * T(k)))
        s = formants(saw(f, n) + saw(f * 1.5, n) * .6 + pulse(f * .5, n, .3) * .6, [(900, 2, 1.4), (2100, 3, 1.2), (3400, 4, .6)])
        add(b, sat(nz(s), 2.) * np.minimum(1, np.minimum(T(k) / .006, (k - T(k)) / .03)), t, .8)
    add(b, clunk(r, 1400, .05, .1), 0, .4)
    add(b, servo(r, .3, 200, 700), .4, .1)
    return rev(b, 'street', .28, 3, 1, .6)


@clip('bot_death', gain=.75, peak=-1.5)
def _(r, v):
    d = 1.4
    n = N(d)
    b = np.zeros(n)
    add(b, blast(r, .8, 1.5, .03, (11000, 700), (700, 100, .3), (140, 45, .35, 1.), .9, 3.), 0, 1.)
    f = pts(d, [(0, 620), (.2, 760), (d, 45)], 'exp') * (1 + .06 * wander(n, r, 22))
    vo = formants(saw(f, n) + pulse(f * .5, n, .3), [(700, 2.5, 1.4), (1700, 3.5, 1.)])
    add(b, nz(crush(nz(vo), 11000, 5)) * dec(d, 1.1, .02), .05, .5)
    b += .45 * arc(d, r, 90, 5500, lambda t: np.exp(-t / .5)) + debris(r, d, 50, .3, (500, 3500), 'metal', .7)
    add(b, clunk(r, 340, .2, .5, 4500, 1.2), .72, .7)
    return sat(nz(rev(nz(b), 'street', .3, 5, 1, .6)), 2.)


@clip('motte_chirp', 4, gain=.42, peak=-6)
def _(r, v):   # tiny music box throat, wing flutter, warm brass overtone
    seq = [[(0, .11, 86, 93), (.13, .2, 90, 88)],                                  # hello
           [(0, .07, 93, 88), (.09, .07, 88, 93), (.18, .07, 93, 98), (.27, .2, 97, 95)],  # delighted
           [(0, .3, 81, 88)],                                                      # question
           [(0, .14, 88, 84), (.17, .28, 85, 78)]][v]                              # worried
    b = np.zeros(N(.75))
    for t, k, a, z in seq:
        n = N(k)
        u = np.linspace(0, 1, n)
        f = mtof(a + (z - a) * u ** [.6, .7, 1.8, .8][v]) * (1 + .013 * np.sin(2 * np.pi * 17 * T(k)) * u)
        y = fm(f, 2.0, .9 * np.exp(-3 * u) + .15, n) + .3 * fm(f * .5, 3.0, .6, n) + .16 * np.sin(2 * np.pi * phase(f * 2.76, n)) * np.exp(-5 * u)
        add(b, nz(y) * np.sin(np.pi * np.minimum(1, u * 1.02) ** .55) ** 1.2, t, 1.)
        add(b, modal(.3, mtof(z) * np.array([1, 2.76, 5.4]), .3, r, .5, -8), t + k * .8, .16)
    fl = bp(white(len(b), r), 1200, 5200) * np.maximum(0, np.sin(2 * np.pi * 43 * np.arange(len(b)) / SR)) ** 3
    b += .25 * fl * pts(.75, [(0, 0), (.05, 1), (.4, .6), (.6, 0), (.75, 0)])
    return rev(b, 'room', .2, v + 1, 1, .25)
