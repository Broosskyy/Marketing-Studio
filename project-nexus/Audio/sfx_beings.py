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
