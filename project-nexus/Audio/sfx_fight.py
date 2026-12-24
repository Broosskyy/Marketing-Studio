"""Strength of blows, warnings of enemies, guard and shield. These lie on top of the sound of the material, so each keeps to its own register:
impacts below 400 Hz, warnings between 600 Hz and 3 kHz with a clear rhythm, guard and shield in metal and glass."""
from families import *


# ------------------------------------------------------------------ strength of a blow, played on top of the material
@clip('impact_medium', 3, gain=.75, peak=-3)
def _(r, v):   # a fist into a full bag
    d = .26
    return thud(r, d, (185 + 15 * v, 62), .11, (700, .03), 1.1) + .25 * bp(white(N(d), r), 700, 2600) * dec(d, .03, .0003) * 3


@clip('impact_heavy', 3, gain=.8, peak=-1.5)
def _(r, v):   # weight arrives in two parts: contact, then the mass behind it
    d = .55
    b = 1.1 * thud(r, d, (150 - 8 * v, 40), .26, (520, .06), 1.3)
    b += .5 * bp(white(N(d), r), 500, 3400) * dec(d, .035, .0002) * 3
    add(b, thud(r, .4, (92, 34), .24, (240, .06), .8), .026 + .004 * v, .8)
    return sat(nz(rev(nz(b), 'street', .16, v + 1, 1, .2)), 1.9)


@clip('impact_crit', 2, gain=1, peak=-3)
def _(r, v):   # the good spot: a bright crack with a short ring, no bass of its own
    d = .4
    y = hit(d, mtof(88 + 2 * v) * np.array([1, 1.51, 2.32, 3.9]), .22, r, 15000, 1.5, .5, -3)
    y += .9 * hp(white(N(d), r) * dec(d, .012, .0001), 2600) * 2 + .5 * thud(r, d, (240, 80), .07, (1500, .02))
    return rev(nz(y), 'room', .16, v + 2, 1, .15)


@clip('impact_kill', 2, gain=.7, peak=-2)
def _(r, v):   # closes the sentence: deep blow and a falling tail
    d = .7
    y = 1.1 * thud(r, d, (140, 34), .34, (420, .07), 1.1) + .35 * whoosh(r, d, 160, 900, .08, .9, 1.5)
    y += .22 * nz(modal(d, mtof(50 + 2 * v) * np.array([1, 1.5, 2.01]), .5, r, .8, -4))
    return sat(nz(rev(nz(y), 'street', .2, v + 3, 1, .3)), 1.6)


@clip('impact_armour', 3, gain=.9, peak=-3)
def _(r, v):   # thick plate: hard contact, choked at once
    d = .32
    y = hit(d, plate(240 + 40 * v, 14, r), .1, r, 5200, 1.2, .3, -1) + .5 * thud(r, d, (170, 75), .06, (1400, .02))
    return rev(sat(nz(y), 1.8), 'shell', .3, v + 1, 1, .1)


@clip('impact_immune', 2, gain=.85, peak=-5)
def _(r, v):   # slides off: a tick and a thin whine that goes away
    d = .3
    n = N(d)
    y = clunk(r, 2600 + 300 * v, .03, .3, 9000, .1, 6)[:n]
    return y + .4 * nz(sine(sweep(d, 4200 + 400 * v, 2600, .5), n)) * dec(d, .14, .004)


@clip('hit_flesh', 4, gain=.9, peak=-3)
def _(r, v):   # cloth and body: dull slap, no ring
    d = .22
    y = thud(r, d, (170 + 14 * v, 78), .07, (1100, .025), 1.8)
    return y + .5 * bp(white(N(d), r), 1100, 4200) * dec(d, .045, .001) * (1 + .5 * wander(N(d), r, 60)) * 2.4


@clip('hurt_suit', 3, gain=.75, peak=-2)
def _(r, v):   # heard from inside the armour: plate, frame, a complaint of the joints
    d = .45
    y = .9 * hit(d, plate(200 + 30 * v, 16, r), .16, r, 3800, .9, .4, -2) + .9 * thud(r, d, (130, 48), .16, (900, .04))
    add(y, servo(r, .16, 180 + 40 * v, 420), .05, .14)
    return rev(sat(nz(y), 1.9), 'shell', .5, v + 1, 1, .15)


@clip('hurt_body', 3, gain=.65, peak=-3)
def _(r, v):
    d = .3
    y = thud(r, d, (150 + 10 * v, 64), .1, (900, .03), 1.4)
    b = white(N(.2), r) * pts(.2, [(0, 0), (.02, 1), (.2, 0)], 'cos')         # air pushed out
    add(y, nz(formants(b, [(620 + 60 * v, 3, 2), (1350, 4, 1.4), (2700, 5, .8)])), .02, .4)
    return y


# ------------------------------------------------------------------ warnings: the ear knows the kind of attack before the eye has found the enemy
def call(r, notes, d, colour, drive=1.6):
    """short sung signal: notes are (time, midi, length)"""
    b = np.zeros(N(d))
    for t, m, k in notes:
        n = N(k)
        s = colour(mtof(m), n)
        add(b, nz(s) * np.minimum(1, np.minimum(T(k) / .003, (k - T(k)) / .02)), t, .8)
    return sat(nz(b), drive)


@clip('warn_melee', gain=.47, peak=-2)
def _(r, v):   # one drawn edge that rises: a blade being raised. Answer on its end.
    d = .42
    n = N(d)
    f = pts(d, [(0, 1250), (.3, 2350), (d, 2500)], 'exp')
    y = nz(sine(f, n) + .5 * sine(f * 1.51, n) + .35 * sine(f * 2.76, n)) * pts(d, [(0, .55), (.02, .8), (.3, 1), (d, 0)], 'cos')
    y = y * (1 + .3 * wander(n, r, 70)) + .8 * nz(bp(white(n, r), 2600, 8000)) * pts(d, [(0, 1), (.03, .4), (.3, .55), (d, 0)], 'cos') * .5
    return rev(nz(y), 'room', .14, 2, 1, .12)


@clip('warn_ranged', gain=.31, peak=-3)
def _(r, v):   # two quick pips and a higher one: somebody has taken aim
    y = call(r, ((0, 83, .05), (.085, 83, .05), (.17, 90, .13)), .36, lambda f, n: fm(f, 2.0, .9, n) + .3 * pulse(f, n, .3))
    return rev(y, 'street', .12, 2, 1, .15)


@clip('warn_area', gain=.83, peak=-2)
def _(r, v):   # a hollow pulse that gets faster: leave the circle
    d = .62
    b = np.zeros(N(d))
    t, gap = 0., .15
    while t < .5:
        s = modal(.12, mtof(67) * np.array([1, 1.5, 2.01, 3.02]), .11, r, .4, -2) + .6 * thud(r, .12, (190, 100), .05, (900, .015))
        add(b, s, t, .55 + .5 * t / .5)
        t += gap
        gap *= .74
    return rev(sat(nz(b), 1.6), 'street', .16, 3, 1, .2)


@clip('warn_heavy', gain=.75, peak=-1.5)
def _(r, v):   # a minor second in brass, twice, with a floor under it: do not block
    b = call(r, ((0, 57, .13), (.17, 57, .32)), .52, lambda f, n: formants(saw(f, n) + saw(f * 1.0595, n) + .6 * pulse(f * .5, n, .3), [(700, 2, 1.4), (1700, 3, 1.3), (3100, 4, .7)]), 2.4)
    for t in (0, .17):
        add(b, thud(r, .25, (120, 48), .14, (500, .03)), t, .5)
    return rev(nz(b), 'street', .2, 2, 1, .25)


@clip('warn_grab', gain=.56, peak=-2)
def _(r, v):   # closes in: a tone that is pulled down while a rattle tightens
    d = .6
    n = N(d)
    u = T(d) / d
    f = 1500 * 2 ** (-1.5 * u)
    y = nz(fm(f, .5, 2.4, n)) * pts(d, [(0, .8), (d * .8, 1), (d, 0)], 'cos') * (.55 + .45 * np.sign(np.sin(2 * np.pi * phase(12 + 30 * u, n))))
    return rev(lp(nz(y), 7000) + .35 * whoosh(r, d, 300, 2600, .85, 1.6, 1.8), 'room', .16, 3, 1, .12)


# ------------------------------------------------------------------ guard, shield, defeat
@clip('guard_break', gain=.6, peak=-1)
def _(r, v):   # the frame gives way: one deep blow, a tear, then pieces
    d = 1.1
    y = 1.1 * thud(r, d, (150, 38), .32, (700, .08), 1.3) + .9 * hit(d, plate(190, 24, r), .3, r, 5200, 1.2, .5, -2)
    tear = nz(saw(sweep(d, 900, 160, .35), N(d)) * (1 + .8 * wander(N(d), r, 90))) * dec(d, .3)
    y += .35 * bp(tear, 400, 5000)
    y += .8 * debris(r, d, 60, .22, (700, 6000), 'metal') + .5 * debris(r, d, 40, .2, (1800, 8000), 'glass')
    return sat(nz(rev(nz(y), 'street', .24, 4, 1, .4)), 2.1)


@clip('shield_break', gain=.55, peak=-1.5)
def _(r, v):   # the energy skin bursts: glass without weight, and the hum falls away under it
    d = .95
    n = N(d)
    y = .9 * debris(r, d, 90, .16, (1600, 9000), 'glass') + 1.1 * hit(d, 520 * np.array(GLASS), .28, r, 14000, 1.3, .5, -1)
    y += .5 * nz(fm(sweep(d, 620, 90, .8), 1.5, 2.2, n)) * dec(d, .7, .002) + .5 * arc(d, r, 260, 6500) * dec(d, .14)
    return rev(sat(nz(y), 1.7), 'hall', .16, 2, 1, .4)


@clip('shield_back', gain=.55, peak=-4)
def _(r, v):   # closes again: three cells click in, a calm fifth
    d = .7
    b = np.zeros(N(d))
    for i, m in enumerate((74, 78, 81)):
        add(b, tech(r, .3, .1), i * .075, .35)
        add(b, shimmer(r, .5, mtof(m), lfo=4) * dec(.5, .45, .01), i * .075, .4)
    return rev(nz(b), 'hall', .18, 3, 1, .4)


@clip('downed', gain=.8, peak=-2)
def _(r, v):   # strength leaves: the core runs down, knees and plates meet the ground
    d = 1.9
    n = N(d)
    g = 2 ** (-2.4 * (T(d) / d) ** .8)
    y = nz(tvf(sum(saw(mtof(m) * g * (1 + e), n, r.random()) for m in (50, 57) for e in (-.004, .004)), sweep(d, 2600, 120, 1.4), 1.4)) * dec(d, 1.6, .01) * .7
    add(y, thud(r, .6, (110, 36), .3, (500, .07)), .42, .9)
    add(y, clunk(r, 420, .14, .3, 4200, 1.), .43, .5)
    add(y, thud(r, .5, (90, 34), .24, (400, .06)), .86, .7)
    return rev(sat(nz(y), 1.6), 'street', .24, 3, 1, .5)


@clip('revive', gain=.5, peak=-3)
def _(r, v):   # the core catches again: two tries, then it holds
    d = 1.7
    b = np.zeros(N(d))
    for t, k in ((0, .35), (.26, .55)):
        add(b, core_(r, .3), t, k)
        add(b, arc(.1, r, 220, 5200) * dec(.1, .08), t, .25)
    add(b, core_(r, 1.1), .52, .9)
    add(b, subdrop(.9, 55, 73.4, .8, .05), .52, .7)
    add(b, light(r, .9, .2), .6, .45)
    return rev(sat(nz(b), 1.5), 'hall', .2, 4, 1, .6)


def core_(r, d):
    n = N(d)
    y = sum(g * saw(mtof(q) * (1 + e), n, r.random()) for q, g in ((38, 1), (45, .6), (50, .6)) for e in (-.003, .003))
    return nz(tvf(y, pts(d, [(0, 120), (d * .35, 2400), (d, 260)], 'exp'), 1.8)) * pts(d, [(0, 0), (d * .2, 1), (d, 0)], 'cos')


# ------------------------------------------------------------------ blades by weight
@clip('swing_light', 3, gain=.42, peak=-5)
def _(r, v):   # short blade: high and quick
    d = .2 + .02 * v
    return whoosh(r, d, 420 + 40 * v, 4200, [.42, .5, .46][v], 1.6, 2.4, .5)


# ------------------------------------------------------------------ voices of the newer enemies. No words, no recordings of people.
@clip('troop_alert', 3, gain=.5, peak=-4)
def _(r, v):   # a radio opens: click, two syllables without language, click
    d = .55
    b = np.zeros(N(d))
    add(b, clunk(r, 2100, .03, .08, 8000, .1), 0, .5)
    t = .04
    for k, m, (a, z) in ((.13, 45 + 2 * v, ((640, 520), (1500, 1100))), (.22, 48 + v, ((420, 760), (1900, 1300)))):
        n = N(k)
        src = saw(mtof(m) * (1 + .05 * wander(n, r, 14)), n) + .25 * white(n, r)
        f1, f2 = np.linspace(*a, n), np.linspace(*z, n)
        s = formants(src, [(f1, 5, 2), (f2, 6, 1.5), (2650, 6, .7)]) * pts(k, [(0, 0), (.015, 1), (k * .7, .8), (k, 0)], 'cos')
        add(b, nz(s), t, .8)
        t += k + .02
    b = bp(b, 420, 3400) + .06 * bp(white(N(d), r), 600, 3400) * (T(d) < t)
    add(b, clunk(r, 1700, .03, .08, 8000, .1), min(t, d - .1), .35)
    return rev(sat(nz(b), 2.6), 'street', .16, v + 1, 1, .2)


@clip('troop_down', 3, gain=.6, peak=-3)
def _(r, v):   # gear and body meet the ground
    d = .8
    b = np.zeros(N(d))
    add(b, thud(r, .4, (115, 44), .18, (600, .05), 1.3), .0, 1.)
    add(b, clunk(r, 520 + 60 * v, .12, .3, 4600, .7), .012, .55)
    add(b, thud(r, .3, (140, 60), .1, (900, .03)), .13 + .03 * v, .5)
    add(b, debris(r, .5, 40, .12, (700, 4200), 'metal'), .05, .3)
    return rev(sat(nz(b), 1.7), 'street', .18, v + 2, 1, .2)


@clip('hound_growl', 3, gain=.6, peak=-2)
def _(r, v):   # brass throat: an animal made of valves
    d = .62
    f = pts(d, [(0, 70 + 6 * v), (d * .5, 118 + 8 * v), (d, 82)])
    y = growl(r, d, f, .7, .6, .4, ((360, 560, 420), (900, 1150, 850), (2200, 2500, 2100)))
    y = y * pts(d, [(0, .3), (.03, .8), (d * .6, 1), (d, 0)], 'cos')
    add(y, clunk(r, 700, .08, .2, 5000, .5), 0, .5)
    y += .25 * modal(d, plate(260, 10, r), .3, r) * dec(d, .5)
    return rev(sat(nz(y), 2.), 'street', .2, v + 1, 1, .3)


@clip('wraith_breath', 2, gain=.6, peak=-3)
def _(r, v):   # paper and wind: folds open
    d = .7
    n = N(d)
    y = whoosh(r, d, 500, 3400, .7, 2., 1.8) + .7 * nz(shadow(r, d, .2))
    folds = scatter(d, rate_times(d, lambda t: 12 + 90 * (t / d) ** 2, r), lambda q, t: q.uniform(.3, 1) * bp(white(N(.018), q), 1600, 7500) * dec(.018, .014, .0006), r)
    return rev(nz(y + .7 * nz(folds)), 'hall', .2, v + 2, 1, .4)
