"""Weapons: one signature per gun. Pressure wave, gas, body, sub, action mechanics, tuned identity, street tail."""
from parts import *


def gun(r, x, tail='street', wet=.35, seed=1, tl=1.2, mech=None, tone=None, glue=1.7):
    if tone is not None:
        x = add(np.pad(x, (0, max(0, len(tone) - len(x)))), tone)
    y = rev(nz(x), tail, wet, seed, 1, tl)
    if mech is not None:
        for at, g, m in mech:
            add(y, m, at, g)
    y = eq(y, ('pk', 260, .9, -3), ('pk', 2600, .7, 3), ('hs', 7000, .7, 2))
    return sat(nz(y), glue)


@clip('shot_vesper', 3, gain=.8)
def _(r, v):   # courier sidearm, brass ceramics: snappy with a short brass ring
    x = blast(r, .5, .7, .014, (13000, 1800), (900, 170, .15), (185, 62, .16, .9), 1., 3.)
    ring = modal(.35, [1480, 2217, 3951, 5920, 7400], .3, r, .5, -2) * .16
    return gun(r, x, wet=.3, seed=v + 1, tl=.55, tone=ring,
               mech=[(.028, .16, clunk(r, 2100, .05, .1)), (.062, .12, clunk(r, 1500, .06, .12))])


@clip('shot_lark', 4, gain=.62)
def _(r, v):   # light smg: dry, papery, quick
    x = blast(r, .3, .45, .009, (15000, 2600), (1200, 230, .08), (210, 85, .09, .65), 1.1, 2.6)
    n = N(.09)
    chirp = sine(sweep(.09, 5200, 900, .05), n) * dec(.09, .045) * .22
    return gun(r, x, wet=.22, seed=v + 3, tl=.3, tone=chirp, mech=[(.02, .2, clunk(r, 2900, .03, .07, 10000, .1))])


@clip('shot_sirocco', 4, gain=.72)
def _(r, v):   # assault rifle, hot desert wind: hard crack and pushed low mids
    x = blast(r, .5, .9, .02, (12000, 1200), (800, 140, .18), (155, 55, .17, 1.), 1., 3.6)
    air = whoosh(r, .22, 700, 3600, .12, 1., 1.4) * .16
    return gun(r, x, wet=.33, seed=v + 1, tl=.6, tone=air,
               mech=[(.035, .13, clunk(r, 1300, .06, .12)), (.07, .1, clunk(r, 1900, .04, .1))])


@clip('shot_gravel', 3, gain=.92)
def _(r, v):   # shotgun: wide, chesty, pellets in the air
    x = blast(r, .8, 2.2, .04, (9000, 500), (620, 85, .34), (120, 38, .34, 1.35), .8, 4.)
    pel = debris(r, .25, 260, .05, (1800, 7000), 'stone', .16)
    return gun(r, x, wet=.5, seed=v + 5, tl=1.3, tone=pel, mech=[(.0, .1, clunk(r, 700, .1, .2))], glue=2.2)


@clip('shot_longshore', 2, gain=1.)
def _(r, v):   # long rifle: supersonic crack, then a rolling harbour echo
    x = blast(r, .9, 1.6, .03, (16000, 700), (900, 90, .3), (150, 36, .4, 1.3), 1.6, 4.2)
    y = np.zeros(N(1.2))
    add(y, friedlander(.35, .01), 0, 1.6)
    add(y, hp(white(N(.03), r) * dec(.03, .02, .0001), 5000), 0, 1.4)
    add(y, x, .006)
    y = rev(y, 'plaza', .55, 2 + v, 1, 2.2)
    add(y, clunk(r, 1100, .1, .2), .09, .06)
    return sat(nz(y), 2.1)


@clip('shot_helix', 2, gain=.9)
def _(r, v):   # coil launcher: two counter rotating magnetic tones spiralling out of a heavy thump
    d = .8
    n = N(d)
    x = blast(r, d, 2.6, .02, (6000, 600), (500, 90, .3), (110, 34, .42, 1.5), .4, 2.6)
    spin = 2 * np.pi * phase(sweep(d, 46, 14, .6), n)
    a = fm(sweep(d, 940, 130, .5), 1.41, 2.4 * dec(d, .5), n) * (1 + .8 * np.sin(spin))
    b = fm(sweep(d, 620, 190, .5), 2.73, 1.8 * dec(d, .4), n) * (1 - .8 * np.sin(spin))
    tone = (a + b) * dec(d, .55, .003) * .3 + arc(d, r, 260, 5200) * dec(d, .12) * .35
    return gun(r, x, wet=.36, seed=8 + v, tl=1.1, tone=tone, mech=[(.16, .08, servo(r, .3, 200, 900))])


@clip('charge_arclight', gain=.6, peak=-3)
def _(r, v):
    d = 1.4
    n = N(d)
    u = T(d) / d
    f = 110 * 2 ** (2.6 * u ** 1.6)
    y = sum(saw(f * k, n, r.random()) * g for k, g in ((1, .5), (1.005, .5), (1.5, .35), (2.99, .2)))
    y = tvf(y, 300 + 6500 * u ** 2, 3.5)
    y *= 1 + .5 * u * np.sin(2 * np.pi * phase(14 + 50 * u ** 2, n))
    y = nz(y) + .8 * arc(d, r, 60, 6500, lambda t: .3 + 5 * (t / d) ** 2) * u ** 1.3
    y += .35 * whoosh(r, d, 300, 6000, .97, 2.5, 1.6)
    y = y * (.12 + .88 * u ** 1.2) * np.minimum(1, (d - T(d)) / .03)
    return rev(sat(nz(y), 1.6), 'shell', .3, 1, 1, .2)


@clip('shot_arclight', 2, gain=.95)
def _(r, v):   # released lightning: tearing arc, thunder underneath, molten tail
    d = 1.1
    n = N(d)
    x = blast(r, d, 1.2, .05, (16000, 700), (800, 75, .45), (140, 33, .5, 1.3), 1.5, 3.2)
    a = arc(d, r, 420, 7000, lambda t: np.exp(-t / .16)) * dec(d, .55, .0004)
    s = nz(tvf(saw(sweep(d, 1900, 58, .32), n) + saw(sweep(d, 1911, 87, .36), n), sweep(d, 12000, 260, .5), 2.)) * dec(d, .6)
    y = x + .75 * a + .42 * s
    y = rev(nz(y), 'plaza', .42, 4 + v, 1, 1.8)
    return sat(nz(y), 2.2)


@clip('shot_triad', 3, gain=.74)
def _(r, v):   # burst rifle: each of three barrels rings a chord tone (d, f sharp, a)
    x = blast(r, .4, .8, .014, (13000, 1500), (950, 160, .13), (170, 60, .14, .9), .95, 3.)
    f = mtof([74, 78, 81][v])
    n = N(.4)
    t = (fm(f, 2.0, 1.6 * dec(.4, .2), n) + .5 * fm(f * 2.005, 3.5, 1.0 * dec(.4, .1), n)) * dec(.4, .3) * .26
    return gun(r, x, wet=.28, seed=v + 2, tl=.55, tone=t, mech=[(.03, .15, clunk(r, 1700 + 200 * v, .05, .1))])


@clip('shot_cannon', gain=1.)
def _(r, v):   # tank main gun
    x = blast(r, 1.8, 5.5, .12, (5000, 260), (420, 55, .9), (88, 26, 1.0, 1.9), .7, 5.)
    y = np.zeros(N(2.0))
    add(y, x)
    add(y, hit(1.4, plate(92, 26, r), 1.1, r, 2600, .2, .5, -4), .012, .3)
    add(y, clunk(r, 260, .3, .5, 3000, .8), .46, .16)
    y += debris(r, 2.0, 40, .5, (300, 2600), 'stone', .12)
    y = rev(nz(y), 'plaza', .62, 9, 1, 2.8)
    return sat(nz(y), 2.6)


@clip('shot_gatling', 4, gain=.66)
def _(r, v):
    x = blast(r, .26, 1.1, .012, (9500, 900), (800, 120, .1), (140, 58, .11, 1.1), .8, 4.2)
    m = hit(.2, plate(420, 14, r), .14, r, 5500, .3) * .3
    return gun(r, x, wet=.22, seed=11 + v, tl=.3, tone=m, mech=[(.03, .16, clunk(r, 950 + 90 * v, .05, .1))])


@clip('enemy_shot', 3, gain=.62)
def _(r, v):   # invading game bolts: heavy pulse wave drop, crushed, with real air behind it
    d = .5
    n = N(d)
    s = pulse(sweep(d, 1500 - 140 * v, 95, .22), n, .25) + .7 * pulse(sweep(d, 760, 47, .26), n, .5)
    s = crush(s * dec(d, .3), sweep(d, 22000, 5000, .3), 4)
    s = eq(s, ('lp', 7500, .7, 0))
    x = blast(r, d, 1.2, .012, (8000, 900), (600, 110, .13), (130, 48, .2, 1.), .5, 2.4)
    y = rev(nz(s) * .62 + x * .8, 'street', .28, 13 + v, 1, .5)
    return sat(nz(y), 1.9)


# ------------------------------------------------------------------ handling
@clip('reload_out', gain=.5, peak=-4)
def _(r, v):
    b = np.zeros(N(.6))
    add(b, clunk(r, 2400, .04, .1, 9000, .2), 0, .6)                      # catch
    sl = bp(white(N(.16), r), 900, 5200) * pts(.16, [(0, .1), (.05, 1), (.16, .1)])
    add(b, sl * (1 + .5 * np.sin(2 * np.pi * 95 * T(.16))), .035, .9)   # slide along rails
    add(b, clunk(r, 820, .12, .25, 4200, .7), .19, .8)
    add(b, hit(.25, [1900, 3140, 4720, 6600], .16, r, 9000, .1), .2, .15)
    return rev(b, 'shell', .22, 3, 1, .1)


@clip('reload_in', gain=.55, peak=-3)
def _(r, v):
    b = np.zeros(N(.6))
    sl = bp(white(N(.12), r), 700, 4200) * pts(.12, [(0, .05), (.1, 1), (.12, .3)])
    add(b, sl, 0, .7)
    add(b, clunk(r, 620, .13, .3, 4800, 1.2), .115, 1.)
    add(b, clunk(r, 1750, .06, .15, 9000, .3), .142, .7)
    add(b, sine(sweep(.3, 300, 640, .2), N(.3)) * dec(.3, .25, .03), .16, .1)  # cell wakes up
    return rev(b, 'shell', .22, 3, 1, .1)


@clip('reload_rack', gain=.58, peak=-3)
def _(r, v):
    b = np.zeros(N(.7))
    add(b, clunk(r, 1300, .06, .15, 7000, .5), 0, .7)
    s = bp(white(N(.13), r), 1200, 7000) * pts(.13, [(0, .2), (.07, 1), (.13, .2)])
    add(b, s, .01, .7)
    add(b, clunk(r, 900, .1, .2, 6000, .6), .135, .8)
    add(b, .6 * s[::-1], .16, .7)
    add(b, clunk(r, 700, .16, .35, 7500, 1.3), .27, 1.1)
    add(b, modal(.4, [2090, 3460, 5210, 7350], .3, r, .4, -2), .272, .16)
    return rev(b, 'shell', .25, 4, 1, .15)


@clip('dry', gain=.80, peak=-6)
def _(r, v):
    b = np.zeros(N(.2))
    add(b, clunk(r, 2700, .025, .08, 11000, .15), 0, .5)
    add(b, clunk(r, 1650, .05, .12, 8000, .35), .018, 1)
    return rev(b, 'shell', .2, 2, 1, .05)


@clip('weapon_swap', gain=.5, peak=-4)
def _(r, v):
    b = np.zeros(N(.6))
    add(b, whoosh(r, .22, 300, 1500, .5, .9, 2), 0, .45)
    add(b, clunk(r, 1450, .05, .12), .1, .4)
    add(b, clunk(r, 760, .12, .3, 5200, .9), .2, 1.)
    add(b, ratchet(r, 3, .02, 2600), .23, .3)
    return rev(b, 'shell', .22, 5, 1, .1)


@clip('weapon_form', gain=.62, peak=-2)
def _(r, v):   # the gun rebuilds itself in the hand
    b = np.zeros(N(1.3))
    add(b, clunk(r, 1100, .08, .2), 0, .6)
    add(b, servo(r, .42, 160, 760), .03, .4)
    for i, (t, f) in enumerate([(.12, 1900), (.17, 1600), (.215, 1750), (.255, 1350), (.3, 1500), (.34, 1100)]):
        add(b, clunk(r, f, .06, .15, 8000, .4), t, .35 + .06 * i)
    add(b, servo(r, .3, 300, 1150), .36, .34)
    add(b, ratchet(r, 6, .017, 2500), .46, .4)
    add(b, clunk(r, 420, .25, .5, 5000, 1.5), .63, 1.15)
    add(b, modal(.6, [740, 1110, 1480, 2220, 2960], .6, r, .3, -4), .64, .24)
    return rev(b, 'room', .25, 6, 1, .25)


# ------------------------------------------------------------------ impacts
@clip('hit_metal', 3, gain=.6, peak=-2)
def _(r, v):
    d = .55
    f = [520, 390, 660][v]
    y = hit(d, plate(f, 24, r), .42, r, 8500, .9, .45, -1.5)
    y += .45 * thud(r, d, (240, 90), .1, (1500, .03))
    y += .25 * debris(r, d, 50, .08, (2500, 8000), 'metal')
    return rev(sat(nz(y), 2.2), 'room', .22, v + 1, 1, .2)


@clip('hit_pixel', 4, gain=.58, peak=-2)
def _(r, v):   # solid chunk that shatters into tuned squares and coarse noise
    d = .32
    n = N(d)
    f = mtof([57, 60, 55, 62][v])
    s = pulse(f * np.repeat([4, 2, 3, 1.5, 1, .75, .5, .5], n // 8 + 1)[:n], n, .25) * dec(d, .18)
    z = crush(white(n, r) * 2.4, sweep(d, 15000, 1600, .2), 3) * dec(d, .15)
    th = thud(r, d, (260, 70), .1, (900, .03))
    dbr = debris(r, d, 110, .07, mat='vox')
    y = crush(nz(.55 * s + .75 * z + .3 * dbr), 14700, 5) + .9 * th
    return rev(sat(lp(nz(y), 11000), 2.), 'room', .15, v + 2, 1, .1)


@clip('hit_shield', 2, gain=.58, peak=-3)
def _(r, v):   # energy membrane: glassy hum dents and wobbles back
    d = .8
    n = N(d)
    f = [330, 392][v]
    w = 1 + .05 * np.sin(2 * np.pi * phase(sweep(d, 34, 9, .5), n)) * dec(d, .5)
    y = sum(g * fm(f * k * w, 1.5, 1.8 * dec(d, .25), n) * dec(d, tt) for k, g, tt in ((1, 1, .7), (2.32, .5, .45), (4.25, .3, .3)))
    y = nz(y) * .7 + .6 * arc(d, r, 300, 6000) * dec(d, .09) + .7 * thud(r, d, (300, 110), .1, (2500, .02))
    return rev(sat(y, 1.4), 'hall', .16, v + 1, 1, .5)


@clip('hit_crit', gain=.72, peak=-1.5)
def _(r, v):
    d = .7
    y = .9 * thud(r, d, (210, 58), .22, (2500, .03))
    y += .6 * hit(d, plate(880, 12, r), .3, r, 12000, 1.2, .4, 0)
    y += .32 * modal(d, [1760, 2637, 3520, 5274], .6, r, .3, -3)
    y += .35 * hp(white(N(d), r) * dec(d, .07), 4500)
    return rev(sat(nz(y), 2.4), 'room', .22, 3, 1, .2)


@clip('hit_confirm', gain=.5, peak=-5, kind='ui')
def _(r, v):   # short, dry, woody metal tick
    d = .09
    y = modal(d, [2350, 3710, 5630], .055, r, .5, -3) + .6 * modal(d, [980, 1460], .035, r) + .5 * hp(white(N(d), r) * dec(d, .006, .0001), 4000)
    return np.stack([y, y], 1)


@clip('kill_confirm', gain=.6, peak=-3, kind='ui')
def _(r, v):
    b = np.zeros(N(.7))
    add(b, thud(r, .3, (190, 60), .16, (1800, .02)), 0, .9)
    add(b, modal(.2, [2350, 3710, 5630], .08, r, .5, -3), 0, .5)
    for i, m in enumerate((74, 81)):
        add(b, modal(.6, mtof(m) * np.array([1, 2.0, 3.01, 5.4]), .5, r, .7, -5), .045 + .06 * i, .42)
    return rev(widen(b, r, 10), 'room', .16, 4, 1, .15)


@clip('ricochet', 3, gain=.5, peak=-3)
def _(r, v):   # tumbling slug: doppler whine with spin flutter
    d = [.7, .85, .6][v]
    n = N(d)
    f = pts(d, [(0, [3900, 3100, 4700][v]), (.08, [3500, 2850, 4100][v]), (d, [1300, 900, 1900][v])], 'exp')
    spin = np.abs(np.sin(np.pi * phase(pts(d, [(0, 95), (d, 38)]), n)))
    w = (np.sin(2 * np.pi * phase(f, n)) + .35 * np.sin(2 * np.pi * phase(f * 2.02, n))) * (.3 + .7 * spin)
    w = w + tvf(white(n, r), f, 9, 'bp') * 2.5
    y = nz(w) * pts(d, [(0, .2), (.03, 1), (d, .0)], 'lin') ** 1.6
    add(y, hit(.2, plate(1300, 12, r), .1, r, 12000, 1.), 0, 1.)
    return rev(y, 'street', .3, 3 + v, 1, .6)


@clip('casing', 3, gain=.35, peak=-6)
def _(r, v):   # brass bouncing on limestone
    b = np.zeros(N(.9))
    f = [3300, 3900, 2900][v]
    t, gap, g = 0., [.17, .14, .19][v], 1.
    modes = f * np.array([1, 1.52, 2.31, 2.95, 4.1])
    while gap > .011:
        a = hit(.2, modes * r.uniform(.99, 1.01), .12 * r.uniform(.6, 1.1), r, 14000, .35, .4, -1)
        add(b, a, t, g)
        t += gap
        gap *= .62
        g *= .66
    return rev(b, 'room', .16, v + 1, 1, .15)
