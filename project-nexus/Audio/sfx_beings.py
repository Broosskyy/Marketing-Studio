"""Beings that can be played. String of beads: glass, wood, stone and iron knocking on a cord. Star system: a sung glass core, gravity as a low breath, stone bodies.
Oath knight: plate, a long blade, a heavy shield and a bell for the vow."""
from parts import *


# ---- string of beads
MAT = dict(glass=((3100, 5230, 7900, 9800), .16, 12000, .25), wood=((620, 1010, 1730, 2600), .05, 3800, .6), stone=((980, 1710, 2900, 4300), .045, 5600, .7),
           iron=((1240, 2230, 3610, 5170, 7000), .22, 8000, .4), amber=((1500, 2420, 3700), .04, 5000, .5))


def bead(r, mat, d=.3, low=1.):
    f, t, hard, c = MAT[mat]
    return hit(d, [x * low * r.uniform(.94, 1.06) for x in f], t, r, hard, c)


def knock(r, d=.35, low=1.):   # two beads of different matter meet
    a, b = r.choice(['glass', 'wood', 'stone', 'iron', 'amber'], 2, replace=False)
    y = np.zeros(N(d))
    add(y, bead(r, a, d, low), 0, .8)
    add(y, bead(r, b, d, low), .002, .7)
    return y


def rattle(r, d, n, spread=1.5, low=1., g=.8):   # the whole string, dense at first
    y = np.zeros(N(d + .3))
    for i in range(n):
        add(y, knock(r, .25, low), d * (i / n) ** spread, g * r.uniform(.35, 1))
    return y


@clip('bead_click', 5, gain=.6, peak=-5)
def _(r, v): return knock(r, .3)


@clip('bead_roll', 4, gain=.4, peak=-8)
def _(r, v): return lp(knock(r, .2, .8), 4000)


@clip('bead_roll_loop', gain=.55, peak=-4, loop=True)
def _(r, v):   # big balls over paving: a rumble with the seams of the stones, clicks of the cord above it
    d = 2.4; n = N(d); t = T(d)
    low = pnoise(n, bandshape(150, 1.1), r); mid = pnoise(n, bandshape(620, 1.), r)
    seam = .55 + .45 * np.maximum(0, np.sin(2 * np.pi * 10 / d * 2 * t + .5 * np.sin(2 * np.pi * 3 / d * t))) ** 3
    y = 1.1 * nz(low) * seam + .5 * nz(mid) * seam ** 2
    for i in range(26):
        cadd(y, bead(r, r.choice(['wood', 'stone', 'glass', 'amber']), .15, .9), int(r.uniform(0, n)), .10 * r.uniform(.4, 1))
    return sat(nz(y), 1.5, circ=True)


@clip('bead_land', 3, gain=.8, peak=-2)
def _(r, v):
    y = np.zeros(N(.7)); add(y, thud(r, .4, (150, 55), .16, (900, .04)), 0, .9); add(y, rattle(r, .22, 9, 1.4, .85), .004, .55)
    return y


@clip('bead_whip', 3, gain=.7, peak=-4)
def _(r, v):   # the cord goes through the air, beads run along it
    y = np.zeros(N(.62)); add(y, whoosh(r, .46, 260, 2100 + 200 * v, .62, 1.6, 2.4), 0, 1.); add(y, rattle(r, .24, 8, .8, 1.1), .06, .30)
    return y


@clip('bead_crack', 3, gain=.9, peak=-1)
def _(r, v):   # the end of a whip is faster than sound
    d = .7; y = np.zeros(N(d)); c = friedlander(.35, .02); add(y, nz(c), 0, 1.1); add(y, nz(hp(white(N(.09), r), 2200)) * dec(.09, .045, .0002), 0, .8)
    add(y, bead(r, 'iron', .5, .7), .003, .5); add(y, thud(r, .3, (210, 70), .11, (1600, .02)), .001, .7)
    return rev(sat(nz(y), 2.2), 'street', .28, 3 + v, 1, .3)


@clip('bead_throw', 3, gain=.7, peak=-4)
def _(r, v):
    y = np.zeros(N(.4)); add(y, bead(r, 'wood', .2, .8), 0, .7); add(y, whoosh(r, .3, 500, 3000, .25, 2, 1.8), .005, .8)
    return y


@clip('bead_catch', 4, gain=.6, peak=-5)
def _(r, v):
    y = knock(r, .3, 1.1); add(y, knock(r, .2, 1.25), .035, .5); add(y, knock(r, .2, 1.4), .06, .25)
    return y


@clip('bead_knock', 5, gain=.85, peak=-2)
def _(r, v):   # a ball of stone hits somebody
    y = np.zeros(N(.45)); add(y, thud(r, .35, (240, 80), .1, (1900, .02), 1.2), 0, 1.); add(y, bead(r, ['stone', 'glass', 'iron', 'wood', 'amber'][v], .4, .75), 0, .8)
    return sat(nz(y), 1.7)


@clip('bead_squeeze', 3, gain=.7, peak=-4)
def _(r, v):   # cord under load, beads pressed together
    d = .32; n = N(d); creak = tvf(saw(90 + 40 * T(d) / d + 9 * wander(n, r, 40), n), 700 + 900 * T(d) / d, 5, 'bp') * np.hanning(n)
    y = .8 * nz(creak); add(y, rattle(r, .1, 5, 1, .8), .02, .7)
    return y[:n]


@clip('bead_sort', gain=.65, peak=-5)
def _(r, v):   # beads run past each other, the last one falls into place
    y = np.zeros(N(.7))
    for i in range(9): add(y, bead(r, 'glass' if i % 2 else 'wood', .12, .8 + i * .07), .018 * i, .35 + .03 * i)
    add(y, bead(r, 'glass', .45, .8), .19, 1.)
    return rev(y, 'room', .18, 5, 1, .15)


@clip('bead_spill', 2, gain=.8, peak=-3)
def _(r, v):   # everything falls on stone, bounces and comes to rest
    d = 1.3; y = np.zeros(N(d + .3))
    for i in range(13):
        t, h, m = r.uniform(0, .16), r.uniform(.20, .32), r.choice(['glass', 'wood', 'stone', 'iron', 'amber']); g = 1.; lo = r.uniform(.6, 1.2)
        while t < d and h > .015: add(y, bead(r, m, .22, lo), t, g * .5); t += h; h *= .62; g *= .66
    return y


@clip('bead_snap', 2, gain=.8, peak=-2)
def _(r, v):   # the cord tears
    y = np.zeros(N(.6)); add(y, nz(hp(white(N(.05), r), 1500)) * dec(.05, .02, .0001), 0, .9); add(y, modal(.5, [196, 294, 392, 590, 785], .4, r, .5, -4) * dec(.5, .4, .002), 0, .7); add(y, rattle(r, .2, 6, 1.2), .02, .5)
    return y


@clip('bead_thread', 4, gain=.55, peak=-5)
def _(r, v):   # the cord slips through one more bead
    y = np.zeros(N(.4)); add(y, whoosh(r, .11, 1500, 5200, .7, 3, 1.5), 0, .5); add(y, bead(r, ['wood', 'amber', 'stone', 'glass'][v], .3, .9 + .08 * v), .09, 1.)
    return y


@clip('bead_rise', gain=.75, peak=-3)
def _(r, v):   # tightened: a plucked string with thirteen weights on it stands up
    d = 1.5; y = np.zeros(N(d)); add(y, modal(1.4, [98, 147, 196, 294, 441, 588], 1.1, r, .45, -3), .03, 1.); add(y, rattle(r, .3, 13, .7, 1.), 0, .5); add(y, whoosh(r, .5, 200, 1500, .6), 0, .4)
    return rev(sat(nz(y), 1.4), 'street', .25, 9, 1, .4)


@clip('bead_gather', 2, gain=.65, peak=-5)
def _(r, v): return rattle(r, .20, 11, .75, 1.05)


@clip('bead_hit', 3, gain=.8, peak=-3)
def _(r, v):
    y = rattle(r, .16, 8, 1.7, .8); add(y, thud(r, .28, (180, 70), .1, (1300, .03)), 0, .9)
    return y


@clip('bead_block', 3, gain=.8, peak=-3)
def _(r, v):
    y = np.zeros(N(.6)); add(y, bead(r, 'iron', .5, .62), 0, 1.); add(y, rattle(r, .12, 7, 1.3, .9), .004, .6)
    return y


# ---- star system: rubbed glass, stone, and a very low breath
def glass(r, d, f, t60=1.2, bright=1.):   # a rubbed wine glass: few clean partials, slow start, beating
    n = N(d); t = T(d); y = np.zeros(n)
    for k, (h, a) in enumerate(((1, 1), (2.76, .35 * bright), (5.4, .16 * bright), (8.9, .06 * bright))):
        y += a * np.sin(2 * np.pi * f * h * t * (1 + r.uniform(-.0015, .0015)) + r.uniform(0, 6)) * np.exp(-6.91 * t / (t60 / (1 + k * .8))) * (1 + .15 * np.sin(2 * np.pi * r.uniform(3, 6) * t))
    return y * np.minimum(1, t / .012)


def stone(r, d=.5, f=1.):
    y = np.zeros(N(d)); add(y, thud(r, d, (190 * f, 70 * f), .12, (1500, .025), 1.2), 0, 1.); add(y, hit(d, [x * f * r.uniform(.95, 1.05) for x in (720, 1310, 2140, 3300)], .06, r, 5000, .6), 0, .6)
    return y


@clip('orb_hum', gain=.5, peak=-6, loop=True)
def _(r, v):
    d = 4.; n = N(d); t = T(d); y = np.zeros(n)
    for f, a in ((110, 1.), (165.25, .55), (220.5, .45), (330.25, .22), (441, .16), (661.5, .07)):
        f = np.round(f * d) / d; y += a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * (1 + .35 * np.sin(2 * np.pi * np.round(r.uniform(.25, 1.2) * d) / d * t + r.uniform(0, 6)))
    return nz(y) + .12 * nz(pnoise(n, bandshape(900, .8), r))


@clip('orb_chime', 3, gain=.55, peak=-6)
def _(r, v): return rev(glass(r, 1., [880, 988, 1175][v], .8), 'room', .3, 3 + v, 1, .3)


@clip('orb_pass', 2, gain=.4, peak=-9)
def _(r, v): return whoosh(r, .4, 200, 900, .5, 2.5)


@clip('orb_sweep', 3, gain=.8, peak=-3)
def _(r, v):   # five worlds pass, one after the other
    y = np.zeros(N(.75))
    for i in range(5): add(y, whoosh(r, .34 - .02 * i, 130 + 60 * i, 620 + 240 * i + 40 * v, .5, 2.2, 2.6, .15), .02 + .045 * i, .9 - .1 * i)
    add(y, glass(r, .6, 220 * [1, 1.06, .94][v], .5), 0, .3)
    return sat(nz(y), 1.5)


@clip('orb_stone', 4, gain=.85, peak=-2)
def _(r, v): return sat(nz(stone(r, .5, [1, .85, 1.15, .95][v])), 1.7)


@clip('orb_throw', 3, gain=.7, peak=-4)
def _(r, v):
    y = np.zeros(N(.5)); add(y, whoosh(r, .36, 300, 2000, .2, 2, 1.6), 0, 1.); add(y, glass(r, .45, 330 + 40 * v, .4), 0, .35)
    return y


@clip('orb_sling', gain=.85, peak=-2)
def _(r, v):   # once around, faster and faster, then gone
    d = 1.3; n = N(d); u = np.minimum(1, T(d) / .5); y = np.zeros(n); f = 90 + 520 * u ** 2.4
    x = tvf(white(n, r), f * 2.2, 3, 'bp') * (u ** 1.5) * np.where(T(d) < .5, 1, np.exp(-(T(d) - .5) * 7)); x *= 1 + .7 * np.sin(2 * np.pi * np.cumsum(1.2 + 9 * u ** 2) / SR)
    y += 1. * nz(x); y += .5 * np.sin(2 * np.pi * np.cumsum(f * .5) / SR) * u * np.exp(-np.maximum(0, T(d) - .5) * 8); add(y, blast(r, .7, .8, .02, (6000, 500), (300, 80, .2), (90, 38, .25, .8)), .5, .5)
    return sat(nz(y), 1.6)


@clip('orb_fall', gain=.85, peak=-3)
def _(r, v):   # rises, hangs, comes down burning
    d = .62; n = N(d); t = T(d); f = np.where(t < .28, 300 + 900 * t / .28, 1200 - 900 * (t - .28) / .34); e = np.where(t < .28, .35 * t / .28, .35 + .65 * (t - .28) / .34)
    y = nz(tvf(white(n, r), f, 2, 'bp') * e) + .5 * nz(lp(white(n, r), 260) * e) + .25 * nz(hp(white(n, r), 3000) * (r.random(n) > .985) * e)
    return sat(nz(y), 1.6)


@clip('orb_capture', gain=.9, peak=-2)
def _(r, v):   # everything is drawn in: a sound played backwards, then a beating low tone
    d = 2.4; n = N(d); t = T(d); y = np.zeros(n); a = blast(r, .5, .7, .02, (5000, 400), (260, 70, .2), (80, 36, .25, .8))[::-1]; add(y, a[-N(.45):], 0, .7)
    w = np.minimum(1, t / .4) * np.minimum(1, (d - t) / .5); y += .8 * w * np.sin(2 * np.pi * 55 * t + 2 * np.sin(2 * np.pi * 2.3 * t)); y += .3 * w * nz(tvf(white(n, r), 380 + 260 * np.sin(2 * np.pi * 2.3 * t), 3, 'bp'))
    return sat(nz(y), 1.5)


@clip('orb_release', gain=.9, peak=-1)
def _(r, v):
    y = np.zeros(N(1.4)); add(y, blast(r, 1., .9, .03, (9000, 600), (420, 90, .25), (110, 40, .3, 1.)), 0, .9); add(y, glass(r, 1.2, 392, 1.), 0, .4)
    return rev(sat(nz(y), 1.6), 'street', .22, 4, 1, .4)


@clip('orb_corona', gain=.9, peak=-1)
def _(r, v):   # the core takes a breath and flares
    y = np.zeros(N(1.6)); add(y, nz(glass(r, .3, 440, 1.)[::-1]), 0, .5); add(y, blast(r, 1.1, 1.1, .03, (8000, 700), (380, 80, .3), (100, 38, .35, 1.)), .26, 1.); add(y, nz(tvf(white(N(.9), r), 2600 * np.exp(-T(.9) * 2) + 300, 1.4, 'bp') * dec(.9, .7, .01)), .26, .4); add(y, glass(r, 1.2, 660, 1.1), .26, .35)
    return rev(sat(nz(y), 1.6), 'street', .22, 5, 1, .4)


@clip('orb_eclipse', gain=.95, peak=-2)
def _(r, v):   # the day goes away: everything sinks by an octave, a choir of glass stays
    d = 4.2; n = N(d); t = T(d); y = np.zeros(n); f = 110 * 2 ** (-np.minimum(1, t / .9)); w = np.minimum(1, t / .5) * np.minimum(1, np.maximum(0, d - t) / .3)
    y += w * (np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 1.504) / SR)); y += .35 * w * nz(pnoise(n, bandshape(140, .8), r))
    for k, h in enumerate((220, 261.6, 330, 392)): y += .16 * np.minimum(1, np.maximum(0, t - .5 - .3 * k) / .5) * w * np.sin(2 * np.pi * h * t * (1 + .001 * k)) * (1 + .3 * np.sin(2 * np.pi * (3 + k) * t))
    return sat(nz(y), 1.4)


@clip('orb_burst', gain=1., peak=-.5)
def _(r, v):   # and comes back all at once
    y = np.zeros(N(2.4)); add(y, blast(r, 1.8, 1.8, .05, (12000, 700), (500, 80, .4), (95, 32, .6, 1.3)), 0, 1.); add(y, glass(r, 2., 523, 1.8), 0, .3); add(y, glass(r, 2., 784, 1.6), .03, .22)
    return rev(sat(nz(y), 1.9), 'street', .3, 6, 1, .8)


@clip('orb_land', 2, gain=.6, peak=-6)
def _(r, v):
    y = np.zeros(N(.6)); add(y, thud(r, .5, (120, 48), .22, (300, .05), .4), 0, 1.); add(y, glass(r, .5, 196 + 30 * v, .4), 0, .3)
    return y


@clip('orb_rise', 2, gain=.6, peak=-5)
def _(r, v):
    y = np.zeros(N(.6)); add(y, whoosh(r, .5, 160, 1100, .3, 1.8), 0, .8); add(y, glass(r, .5, 294 + 36 * v, .5), .01, .5)
    return y


@clip('orb_dash', 2, gain=.75, peak=-3)
def _(r, v):
    y = np.zeros(N(.55)); add(y, whoosh(r, .42, 220, 2600, .22, 1.6, 1.8), 0, 1.); add(y, thud(r, .3, (130, 50), .12, (600, .03), .5), 0, .6)
    return y


@clip('orb_hit', 3, gain=.85, peak=-3)
def _(r, v):   # glass is struck and holds
    y = np.zeros(N(.8)); add(y, hit(.7, [x * r.uniform(.96, 1.04) for x in (1240, 2960, 4980, 7300)], .35, r, 11000, .5), 0, .8); add(y, thud(r, .3, (170, 70), .1, (1200, .03)), 0, .8)
    return y


@clip('orb_block', 3, gain=.8, peak=-3)
def _(r, v):
    y = np.zeros(N(.6)); add(y, stone(r, .5, .8), 0, 1.); add(y, stone(r, .3, 1.2), .03, .4)
    return y


@clip('orb_break', gain=.95, peak=-1)
def _(r, v):   # the core bursts, stones fall
    d = 2.; y = np.zeros(N(d)); add(y, nz(friedlander(.4, .02)), 0, .7); add(y, debris(r, .9, 90, .22, (2200, 9000), 'glass' if False else 'stone', 1.), .01, .6)
    for i in range(14): add(y, hit(.4, [x * r.uniform(.8, 1.3) for x in (2200, 4100, 6900)], .2, r, 12000, .3), abs(r.normal(0, .16)), .35)
    for i, tt in enumerate((.42, .55, .62, .8, 1.02, 1.2)): add(y, stone(r, .4, r.uniform(.8, 1.3)), tt, .5 * .85 ** i)
    return sat(nz(y), 1.4)


@clip('orb_kindle', gain=.85, peak=-3)
def _(r, v):   # a light is lit and glass closes around it
    y = np.zeros(N(1.5)); add(y, whoosh(r, .4, 200, 2400, .85, 1.4), 0, .7); add(y, glass(r, 1.1, 440, 1.), .32, .8); add(y, glass(r, 1., 660, .9), .36, .5)
    return rev(y, 'street', .25, 7, 1, .4)


@clip('orb_whole', gain=.8, peak=-3)
def _(r, v):   # five notes stand together
    y = np.zeros(N(2.)); [add(y, glass(r, 1.7, f, 1.5), .012 * i, .5) for i, f in enumerate((220, 330, 440, 554, 660))]; add(y, thud(r, .6, (90, 40), .4, (200, .1), .3), 0, .6)
    return rev(y, 'street', .3, 8, 1, .6)


# ---- oath knight: plate, a long blade that rings, a bell for every promise
def plates(r, d=.4, f=1., n=3, g=1.):   # a few plates slide over each other and strike
    y = np.zeros(N(d + .1))
    for i in range(n): add(y, hit(.22, [x * f * r.uniform(.93, 1.07) for x in (540, 1190, 2050, 3170, 4600)], .07, r, 5200, .5), r.uniform(0, d * .45) if i else 0, g * (1 if i == 0 else r.uniform(.25, .6)))
    return y


def steel(r, d, f, t60=.9, hard=11000):   # the blade
    return hit(d, [f * x * r.uniform(.996, 1.004) for x in (1, 1.51, 2.32, 3.24, 4.41, 5.9, 7.3)], t60, r, hard, .3)


def bell(r, d, f, t60=2.2):   # hum, prime, minor third, fifth, octave: heard as one deep promise
    n = N(d); t = T(d); y = np.zeros(n)
    for h, a, q in ((.5, .55, 1.3), (1, 1, 1), (1.19, .5, .8), (1.5, .4, .65), (2, .7, .6), (2.66, .22, .4), (4.1, .12, .25)): y += a * np.sin(2 * np.pi * f * h * t * (1 + r.uniform(-.001, .001))) * np.exp(-6.91 * t / (t60 * q))
    add(y, hit(min(d, .2), [f * 6.1, f * 9.7], .05, r, 7000, .6), 0, .2); return y * np.minimum(1, t / .002)


@clip('oath_step', 6, gain=.55, peak=-7)
def _(r, v):
    y = np.zeros(N(.36)); add(y, thud(r, .22, (120, 55), .08, (900, .03)), 0, .8); add(y, plates(r, .16, r.uniform(.85, 1.1), 3, .8), .012, .45); return y


@clip('oath_rustle', 4, gain=.4, peak=-10)
def _(r, v):
    y = np.zeros(N(.45)); add(y, plates(r, .3, 1.15, 5, .6), 0, .6); add(y, whoosh(r, .35, 300, 700, .4, 1.2), 0, .35); return lp(y, 7000)


@clip('oath_land', 3, gain=.85, peak=-2)
def _(r, v):
    y = np.zeros(N(.8)); add(y, thud(r, .5, (130, 42), .2, (900, .05), 1.4), 0, 1.); add(y, plates(r, .4, .8, 7), .006, .6); return y


@clip('oath_dash', 2, gain=.75, peak=-4)
def _(r, v):
    y = np.zeros(N(.55)); add(y, whoosh(r, .4, 220, 1300, .4, 1.4), 0, .9); add(y, plates(r, .3, .95, 5), .02, .5); return y


@clip('oath_swing', 3, gain=.75, peak=-4)
def _(r, v):   # wide steel through the air
    y = np.zeros(N(.62)); add(y, whoosh(r, .5, 160, 1500 + 150 * v, .5, 1.8, 2.8), 0, 1.); add(y, steel(r, .5, 610, .35) * .2, .10, .5); return y


@clip('oath_heavy', 2, gain=.85, peak=-3)
def _(r, v):
    y = np.zeros(N(.95)); add(y, whoosh(r, .8, 90, 1100, .55, 1.4, 2.6), 0, 1.); add(y, whoosh(r, .5, 400, 2600, .7, 2.2), .15, .4); add(y, plates(r, .3, .85, 4), 0, .35); return y


@clip('oath_cut', 4, gain=.9, peak=-1)
def _(r, v):   # edge on armour: a short crack, then the blade rings
    y = np.zeros(N(.8)); add(y, thud(r, .25, (210, 80), .08, (2200, .03), 1.6), 0, 1.); add(y, steel(r, .7, [720, 660, 790, 700][v], .5), .002, .55); add(y, debris(r, .3, 80, .1, (2500, 9000), 'metal', .5), .01, .25); return sat(nz(y), 1.6)


@clip('oath_cleave', 3, gain=1., peak=-.5)
def _(r, v):
    y = np.zeros(N(1.2)); add(y, thud(r, .6, (170, 45), .25, (1600, .06), 1.8), 0, 1.2); add(y, steel(r, 1., [430, 460, 405][v], .8), .003, .6); add(y, debris(r, .6, 90, .2, (900, 6000), 'metal'), .01, .35); return sat(nz(y), 1.9)


@clip('oath_block', 4, gain=.9, peak=-2)
def _(r, v):   # a tall shield takes it
    y = np.zeros(N(.7)); add(y, thud(r, .35, (180, 85), .14, (1300, .04), 1.4), 0, 1.); add(y, hit(.6, plate([310, 285, 335, 300][v], 9, r), .3, r, 5200, .6), .001, .7); return y


@clip('oath_parry', 2, gain=1., peak=-.5)
def _(r, v):   # turned around: a clear bell above the blow
    y = np.zeros(N(1.7)); add(y, thud(r, .3, (240, 90), .1, (3000, .03), 1.8), 0, 1.); add(y, steel(r, 1.2, 980, 1.1), .002, .6); add(y, bell(r, 1.6, 784, 1.5), .012, .6); return rev(y, 'street', .25, 3, 1, .5)


@clip('oath_hit', 4, gain=.85, peak=-2)
def _(r, v):
    y = np.zeros(N(.5)); add(y, thud(r, .3, (160, 70), .1, (1800, .04), 1.3), 0, 1.); add(y, plates(r, .2, r.uniform(.85, 1.15), 4), .002, .7); return y


@clip('oath_ram', gain=.9, peak=-2)
def _(r, v):   # shield forward, five steps in one breath
    y = np.zeros(N(1.1)); add(y, whoosh(r, 1., 110, 900, .35, 1.2, 1.8), 0, .9)
    for i in range(5): add(y, thud(r, .2, (130, 55), .07, (900, .03)), .10 + .115 * i, .55); add(y, plates(r, .1, .9, 2), .11 + .115 * i, .3)
    return y


@clip('oath_crash', 3, gain=1., peak=-.5)
def _(r, v):
    y = np.zeros(N(.95)); add(y, thud(r, .5, (150, 42), .22, (1400, .06), 1.8), 0, 1.2); add(y, hit(.8, plate(240, 10, r), .45, r, 4600, .7), .002, .7); add(y, debris(r, .5, 80, .16, (800, 6000), 'metal'), .02, .3); return sat(nz(y), 1.7)


@clip('oath_vow', gain=.9, peak=-2)
def _(r, v):   # one bell for everybody who is named
    y = np.zeros(N(2.4)); [add(y, bell(r, 2.2 - .2 * i, f, 2), .10 * i, .6) for i, f in enumerate((294, 370, 440))]; return rev(y, 'hall', .3, 5, 1, .8)


@clip('oath_kept', gain=.8, peak=-3)
def _(r, v):
    y = np.zeros(N(1.6)); add(y, bell(r, 1.5, 587, 1.3), 0, .7); add(y, bell(r, 1.4, 880, 1.1), .07, .6); return rev(y, 'room', .3, 6, 1, .5)


@clip('oath_release', gain=1., peak=-.5)
def _(r, v):   # the light leaves the blade
    y = np.zeros(N(1.7)); add(y, whoosh(r, .9, 300, 3600, .2, 1.1, 1.8), 0, 1.); add(y, thud(r, .7, (120, 35), .4, (500, .1), 1.3), 0, .9); add(y, bell(r, 1.5, 440, 1.2), .01, .55); add(y, bell(r, 1.4, 659, 1.), .03, .4); return rev(y, 'street', .3, 7, 1, .5)


@clip('oath_verdict', gain=1., peak=-.5)
def _(r, v):   # sword and body come down in the stone
    y = np.zeros(N(2.2)); add(y, blast(r, 1.2, 1.4, .02, (7000, 500), (420, 80, .35), (95, 30, .55, 1.2), .5, 2.2), 0, 1.); add(y, steel(r, 1.2, 330, 1.), .004, .45); add(y, bell(r, 1.8, 220, 1.7), .01, .5); add(y, debris(r, 1.1, 90, .4, (400, 4500), 'stone'), .03, .5); return sat(nz(y), 1.4)


@clip('oath_circle', gain=1., peak=-1)
def _(r, v):   # a choir of bells grows until the sword goes down
    n = N(1.3); t = T(1.3); y = np.zeros(n)
    for f, a in ((147, 1), (220, .8), (294, .7), (370, .5), (440, .5), (587, .3)): y += a * np.sin(2 * np.pi * f * t + .4 * np.sin(2 * np.pi * r.uniform(4, 6) * t)) * (t / 1.3) ** 1.7
    add(y, nz(whoosh(r, 1.2, 120, 2600, .92, 1.2)), 0, .7); return nz(y) * np.minimum(1, (1.3 - t) / .04)


@clip('oath_blade', 4, gain=.75, peak=-3)
def _(r, v):   # a blade of light falls
    y = np.zeros(N(.7)); add(y, whoosh(r, .16, 1200, 6000, .9, 2.), 0, .5); add(y, steel(r, .55, [1175, 1320, 1047, 1480][v], .4), .10, .6); add(y, thud(r, .3, (200, 70), .1, (2500, .03)), .10, .7); return y


@clip('oath_gather', gain=.85, peak=-3)
def _(r, v):   # light is drawn in along the ground
    y = np.zeros(N(.75)); add(y, whoosh(r, .5, 180, 3800, .92, 1.3), 0, .8); add(y, bell(r, .7, 294, .9)[::-1] * .6, 0, .6); return y


@clip('oath_burst', gain=1., peak=-.5)
def _(r, v):
    y = np.zeros(N(2.)); add(y, blast(r, .9, .8, .015, (9000, 700), (520, 100, .25), (105, 34, .5, 1.1), .4, 1.8), 0, .9); [add(y, bell(r, 1.8, f, 1.7), .012 * i, .45) for i, f in enumerate((220, 330, 440, 554))]; return rev(y, 'street', .3, 9, 1, .6)


@clip('oath_lock', 4, gain=.85, peak=-3)
def _(r, v):   # a plate closes
    y = np.zeros(N(.45)); add(y, clunk(r, [620, 540, 700, 580][v], .09, .3), .03, 1.); add(y, ratchet(r, 2, .02, 2400), 0, .35); add(y, plates(r, .12, .9, 2), .032, .5); return y


@clip('oath_seal', gain=.9, peak=-2)
def _(r, v):
    y = np.zeros(N(1.5)); add(y, clunk(r, 420, .14, .4), 0, 1.); add(y, bell(r, 1.4, 440, 1.3), .03, .6); add(y, whoosh(r, .5, 400, 3200, .3, 1.5), .02, .4); return rev(y, 'room', .25, 4, 1, .4)


@clip('oath_draw', gain=.9, peak=-2)
def _(r, v):   # the blade comes out of nothing, long and clear
    y = np.zeros(N(1.6)); add(y, whoosh(r, .45, 900, 7000, .75, 2.4), 0, .5); add(y, steel(r, 1.4, 523, 1.5) * np.minimum(1, T(1.4) / .05), .12, .9); return rev(y, 'room', .2, 2, 1, .4)


@clip('oath_wave', gain=1., peak=-1)
def _(r, v):   # it runs out over the ground
    y = np.zeros(N(1.8)); add(y, thud(r, .9, (100, 30), .5, (400, .15), 1.4), 0, 1.); add(y, whoosh(r, 1.2, 1500, 160, .08, 1., 1.6), 0, .8); add(y, bell(r, 1.6, 294, 1.5), .01, .4); return y


@clip('oath_open', gain=.85, peak=-3)
def _(r, v):
    y = np.zeros(N(1.)); add(y, plates(r, .5, 1.05, 9), 0, .8); add(y, whoosh(r, .6, 2400, 300, .2, 1.3), 0, .6); add(y, bell(r, .9, 370, .8), .02, .3); return y


@clip('oath_fall', gain=.95, peak=-1)
def _(r, v):
    y = np.zeros(N(1.8)); add(y, thud(r, .6, (120, 40), .25, (900, .06), 1.5), .45, 1.); add(y, plates(r, .8, .8, 14), .05, .7); add(y, steel(r, 1., 610, .8), .75, .5); add(y, steel(r, .7, 640, .5), .98, .3); return y

# ---------------------------------------------------------------- the ember giant: basalt outside, embers inside
def rock(r, d=.5, low=1., n=60, g=.5):   # one heavy stone meets another
    y = np.zeros(N(d + .25)); add(y, thud(r, d, (120 * low, 38 * low), .16, (1300, .05), 1.6), 0, 1.); add(y, debris(r, d * .9, n, d * .3, (400, 3800), 'stone'), .01, g); return y


@clip('ember_step', 5, gain=.8, peak=-3)
def _(r, v): y = np.zeros(N(.6)); add(y, rock(r, .32, r.uniform(.85, 1.05), 22, .3), 0, .9); return sat(nz(y), 1.3)


@clip('ember_grind', 4, gain=.4, peak=-7)
def _(r, v): y = np.zeros(N(.5)); add(y, debris(r, .4, 34, .14, (300, 2600), 'stone'), 0, .8); return lp(y, 3200)


@clip('ember_land', 2, gain=1., peak=-1)
def _(r, v): y = np.zeros(N(1.4)); add(y, rock(r, .9, .7, 110, .5), 0, 1.); return sat(nz(y), 1.6)


@clip('ember_swing', 3, gain=.8, peak=-4)
def _(r, v):   # something that heavy moves the air like a door
    y = np.zeros(N(.9)); add(y, whoosh(r, .75, 60, 520, .55, 1.4, 1.5), 0, 1.); add(y, debris(r, .5, 26, .2, (300, 2400), 'stone'), .05, .25); return y


@clip('ember_fist', 4, gain=1., peak=-1)
def _(r, v): y = np.zeros(N(.8)); add(y, rock(r, .4, 1.1, 50, .5), 0, 1.); add(y, thud(r, .2, (260, 80), .06, (3200, .03), 1.5), 0, .7); return sat(nz(y), 1.8)


@clip('ember_slam', 3, gain=1., peak=-.5)
def _(r, v): y = np.zeros(N(2.)); add(y, blast(r, 1.2, 1.5, .012, (5200, 380), (300, 60, .35), (80, 26, .6, 1.3), .5, 2.3), 0, 1.); add(y, debris(r, 1.3, 130, .4, (300, 4200), 'stone'), .03, .6); return sat(nz(y), 1.5)


@clip('ember_stamp', gain=1., peak=-.5)
def _(r, v): y = np.zeros(N(2.)); add(y, rock(r, 1.1, .6, 120, .5), 0, 1.); add(y, whoosh(r, 1., 50, 300, .3, 1.6, 1.4), .05, .7); return sat(nz(y), 1.7)


@clip('ember_column', 5, gain=.9, peak=-2)
def _(r, v):   # a pillar shoots out of the ground
    y = np.zeros(N(.8)); add(y, whoosh(r, .14, 200, 1500, .8, 1.6), 0, .5); add(y, rock(r, .4, r.uniform(1.1, 1.5), 45, .7), .06, 1.); return sat(nz(y), 1.4)


@clip('ember_tear', gain=.95, peak=-1.5)
def _(r, v): y = np.zeros(N(1.1)); add(y, debris(r, .8, 150, .3, (250, 3600), 'stone'), 0, .9); add(y, rock(r, .6, .8, 30, .3), .22, .8); return sat(nz(y), 1.4)


@clip('ember_throw', 2, gain=.85, peak=-3)
def _(r, v): y = np.zeros(N(.9)); add(y, whoosh(r, .7, 120, 1300, .25, 1.3, 1.8), 0, 1.); add(y, thud(r, .3, (110, 45), .1, (700, .04)), 0, .6); return y


@clip('ember_bomb', 3, gain=.95, peak=-1)
def _(r, v): y = np.zeros(N(1.3)); add(y, blast(r, .8, .9, .012, (6000, 500), (380, 80, .22), (95, 34, .35, 1.), .5, 2.), 0, 1.); add(y, debris(r, .7, 50, .25, (500, 4600), 'stone'), .03, .45); return sat(nz(y), 1.4)


@clip('ember_vent', gain=1., peak=-1)
def _(r, v):   # steam through a dozen stone pipes: a hiss with a chord in it
    n = N(1.8); t = T(1.8); a = np.minimum(1, t / .015) * np.exp(-t * 2.4); y = nz(whoosh(r, 1.8, 2600, 700, .08, .8, 1.2)) * a * 1.2
    for f in (98, 147, 175, 233, 294): y += .20 * a * np.sin(2 * np.pi * f * t * (1 + .01 * np.exp(-t * 9)) + r.uniform(0, 6))
    add(y, thud(r, .5, (90, 34), .2, (900, .06), 1.4), 0, .9); return rev(nz(y), 'street', .25, 11, 1, .5)


@clip('ember_erupt', gain=1.05, peak=-.3)
def _(r, v):
    y = np.zeros(N(4.)); add(y, blast(r, 2.6, 2.4, .02, (7000, 300), (240, 45, .7), (70, 22, 1.1, 1.5), .6, 2.5), 0, 1.); add(y, whoosh(r, 2.6, 70, 420, .15, 1.8, 1.3), .1, .9); add(y, debris(r, 2.6, 260, .9, (250, 4500), 'stone'), .1, .55); return sat(rev(nz(y), 'street', .3, 12, 1, .6), 1.4)


@clip('ember_hit', 4, gain=.85, peak=-2)
def _(r, v): y = np.zeros(N(.55)); add(y, rock(r, .28, 1.4, 34, .8), 0, 1.); return y


@clip('ember_block', 4, gain=.8, peak=-3)
def _(r, v): y = np.zeros(N(.5)); add(y, thud(r, .22, (210, 95), .07, (2400, .03), 1.2), 0, 1.); add(y, debris(r, .22, 16, .07, (900, 4200), 'stone'), .004, .5); return y


@clip('ember_gather', gain=.95, peak=-2)
def _(r, v):   # the ground wakes up
    n = N(1.); t = T(1.); y = nz(whoosh(r, 1., 45, 260, .9, 1.6)) * (t / 1.) ** .7; y += .6 * np.sin(2 * np.pi * np.cumsum(34 + 26 * t) / SR) * t; add(y, debris(r, .8, 70, .5, (250, 2400), 'stone'), .1, .4); return nz(y) * np.minimum(1, (1. - t) / .05)


@clip('ember_burst', gain=1., peak=-.5)
def _(r, v): y = np.zeros(N(2.)); add(y, blast(r, 1.1, 1.1, .015, (7500, 500), (420, 80, .3), (95, 30, .55, 1.2), .5, 2.), 0, 1.); add(y, debris(r, 1., 110, .4, (350, 4200), 'stone'), .02, .5); return sat(rev(nz(y), 'street', .25, 13, 1, .5), 1.3)


@clip('ember_rise', gain=1., peak=-1)
def _(r, v):   # it breathes in: the pipes on the shoulders sound for the first time
    n = N(1.9); t = T(1.9); a = np.minimum(1, t / .12) * np.exp(-np.maximum(0, t - .5) * 2.6); y = np.zeros(n)
    for f, g in ((49, 1.), (73.4, .9), (98, .8), (147, .55), (196, .3), (220, .25)): y += g * a * np.tanh(1.6 * np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 5 * t)))
    return rev(nz(lp(y, 1500) + .25 * nz(whoosh(r, 1.9, 300, 1400, .3, 1.2))), 'street', .3, 14, 1, .6)


@clip('ember_open', gain=.9, peak=-2)
def _(r, v): y = np.zeros(N(1.5)); add(y, rock(r, .5, 1., 40, .4), 0, .8); add(y, debris(r, 1.2, 170, .45, (300, 4600), 'stone'), .05, .8); return y


@clip('ember_fall', gain=1., peak=-1)
def _(r, v):
    y = np.zeros(N(2.6)); [add(y, rock(r, .6, .8 - .05 * i, 60, .6), .28 * i + r.uniform(0, .08), 1. - .1 * i) for i in range(5)]; add(y, debris(r, 2., 200, .8, (250, 4000), 'stone'), .2, .5); return sat(nz(y), 1.4)

# ---------------------------------------------------------------- the cloud: air, water and small lightning
def crackle(r, d, n, bright=1.):   # sparks that do not know yet where to go
    y = np.zeros(N(d + .1))
    for _ in range(n): k = N(r.uniform(.002, .012)); b = r.normal(0, 1, k) * np.linspace(1, 0, k) ** 2; add(y, b, r.uniform(0, d) * r.uniform(.2, 1), r.uniform(.3, 1))
    return y - lp(y, 1400 * bright)


def breath(r, d, lo, hi, peak, k=1.4): return nz(whoosh(r, d, lo, hi, peak, k))


@clip('cloud_wind', gain=.45, peak=-7, loop=True)
def _(r, v):
    n = N(3.); t = T(3.); y = lp(r.normal(0, 1, n), 900) - lp(r.normal(0, 1, n), 160); y *= 1 + .35 * np.sin(2 * np.pi * t / 3 * 2) + .2 * np.sin(2 * np.pi * t / 3 * 5 + 1); k = N(.4); f = np.linspace(0, 1, k); y[:k] = y[:k] * f + y[-k:] * (1 - f); return nz(y[:-k])


@clip('cloud_puff', 4, gain=.7, peak=-5)
def _(r, v): y = np.zeros(N(.6)); add(y, breath(r, .4, 260, 1500, .15), 0, .9); add(y, thud(r, .2, (150, 80), .07, (500, .03)), 0, .5); return y


@clip('cloud_charge', 3, gain=.5, peak=-7)
def _(r, v): y = np.zeros(N(.35)); add(y, crackle(r, .26, 34, 1.5) * np.linspace(.2, 1, N(.36)), 0, .8); return y


@clip('cloud_zap', 5, gain=.85, peak=-3)
def _(r, v):   # a small bolt: a crack, then the air closes
    y = np.zeros(N(.6)); k = N(.012); add(y, r.normal(0, 1, k) * np.linspace(1, .1, k), 0, 1.2); add(y, crackle(r, .16, 46, 1.2), .004, .9); add(y, thud(r, .25, (240, 90), .08, (3000, .03)), .004, .7); return sat(nz(y), 1.5)


@clip('cloud_thunder', 3, gain=1., peak=-.8)
def _(r, v):
    y = np.zeros(N(2.6)); add(y, crackle(r, .22, 90, 1.), 0, 1.); add(y, blast(r, 1.2, 1.6, .012, (8500, 420), (260, 50, .5), (80, 28, .8, 1.2), .5, 2.), .02, 1.)
    n = N(2.2); t = T(2.2); roll = lp(r.normal(0, 1, n), 170) * (np.exp(-t * 1.9) * (1 + .7 * np.sin(2 * np.pi * r.uniform(3, 5) * t))); add(y, nz(roll), .12, .6); return rev(nz(y), 'street', .3, 21 + v, 1, .6)


@clip('cloud_inhale', gain=.8, peak=-4)
def _(r, v): return breath(r, .5, 200, 2200, .9) * np.minimum(1, (np.arange(N(.5))[::-1] / N(.03)))


@clip('cloud_gust', 2, gain=1., peak=-1.5)
def _(r, v): y = np.zeros(N(1.4)); add(y, breath(r, 1.2, 120, 1900, .12, 1.1), 0, 1.); add(y, thud(r, .4, (100, 40), .15, (600, .06)), 0, .7); return y


@clip('cloud_rain', gain=.8, peak=-4)
def _(r, v):   # five seconds of a shower that passes
    n = N(4.8); t = T(4.8); y = r.normal(0, 1, n); y = (y - lp(y, 1800)) * .35; a = np.minimum(1, t / .25) * np.minimum(1, (4.8 - t) / .8)
    for _ in range(420): k = N(.02); f = r.uniform(900, 3400); q = np.sin(2 * np.pi * f * np.arange(k) / SR * (1 + .3 * np.linspace(0, 1, k))) * np.linspace(1, 0, k) ** 2; add(y, q, r.uniform(0, 4.7), r.uniform(.1, .5))
    return nz(y[:n]) * a


@clip('cloud_shelter', gain=.9, peak=-2)
def _(r, v): y = np.zeros(N(1.6)); add(y, breath(r, 1., 180, 1300, .3), 0, .9); [add(y, bell(r, 1.3, f, .8), .06 * i, .28) for i, f in enumerate((392, 494, 587))]; return rev(y, 'room', .3, 24, 1, .5)


@clip('cloud_storm', gain=1., peak=-1)
def _(r, v): n = N(1.3); t = T(1.3); y = breath(r, 1.3, 60, 900, .85, 1.5); y = y + .7 * nz(lp(r.normal(0, 1, n), 120)) * (t / 1.3); add(y, crackle(r, 1.1, 120), .1, .5); return nz(y) * np.minimum(1, (1.3 - t) / .05)


@clip('cloud_hit', 4, gain=.8, peak=-3)
def _(r, v): y = np.zeros(N(.5)); add(y, thud(r, .22, (190, 80), .08, (900, .04)), 0, .9); add(y, breath(r, .3, 300, 2400, .1), 0, .7); return y


@clip('cloud_block', 3, gain=.7, peak=-4)
def _(r, v): y = np.zeros(N(.4)); add(y, thud(r, .2, (120, 70), .08, (420, .05)), 0, 1.); add(y, breath(r, .3, 200, 800, .2), 0, .4); return y


@clip('cloud_dash', 2, gain=.8, peak=-3)
def _(r, v): return breath(r, .6, 240, 2600, .25, 1.2)


@clip('cloud_gather', gain=.85, peak=-3)
def _(r, v): y = np.zeros(N(.8)); add(y, breath(r, .7, 140, 2000, .92, 1.3), 0, 1.); add(y, crackle(r, .5, 26), .2, .3); return y


@clip('cloud_burst', gain=1., peak=-.8)
def _(r, v): y = np.zeros(N(1.8)); add(y, crackle(r, .2, 90), 0, 1.); add(y, blast(r, .9, .9, .012, (9000, 600), (380, 80, .3), (100, 36, .5, 1.), .4, 1.8), .01, .9); add(y, breath(r, 1.1, 160, 1500, .1), .03, .6); return rev(nz(y), 'street', .28, 25, 1, .6)


@clip('cloud_rise', gain=.7, peak=-5)
def _(r, v):   # its voice: a soft slide upwards, breath more than tone
    n = N(.8); t = T(.8); f = 330 + 260 * (t / .8) ** 1.4; y = np.sin(2 * np.pi * np.cumsum(f) / SR + .5 * np.sin(2 * np.pi * 6 * t)) * np.sin(np.pi * t / .8) ** 1.3; return rev(nz(.6 * y + .6 * breath(r, .8, 400, 1800, .5)[:n]), 'room', .3, 26, 1, .5)


@clip('cloud_open', gain=.75, peak=-4)
def _(r, v): return breath(r, .9, 1800, 220, .2, 1.2)


@clip('cloud_fall', gain=.9, peak=-3)
def _(r, v):
    n = N(1.6); t = T(1.6); f = 520 * np.exp(-t * 1.1); y = .5 * np.sin(2 * np.pi * np.cumsum(f) / SR + .6 * np.sin(2 * np.pi * 5 * t)) * np.exp(-t * 1.6); a = r.normal(0, 1, n); add(y, nz(a - lp(a, 2000)) * np.exp(-t * 2.2), 0, .4); add(y, breath(r, 1.4, 900, 160, .2), 0, .7); return nz(y)
