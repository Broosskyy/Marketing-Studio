"""Everything a body does without fighting: steps on twelve floors, the layer of the body on top, landing, sliding, climbing, grapple, brakes, holster.
A step file is one contact of one foot, heel and ball. The clip says when, Core/Sound/Footing.cs says how loud and how high."""
from sfx_suit import *


# ------------------------------------------------------------------ floors. Ground layer only: no armour, no cloth.
@clip('step_grate', 4, gain=.42, peak=-6)
def _(r, v):   # open catwalk: thin bars that rattle, nothing solid below
    def c(k):
        d = .36
        y = hit(d, plate([420, 470, 390, 510][v] * r.uniform(.98, 1.02), 16, r, .3), .2, r, 7000, .9, .4, -1)
        for t in np.sort(r.uniform(.006, .06, 4)):
            add(y, clunk(r, r.uniform(1500, 3200), .035, .08, 9000, .1, 6), t, r.uniform(.1, .3))
        return (y + .35 * thud(r, d, (170, 90), .05, (1600, .02))) * k
    return rev(step(r, c(1.), c(.75)), 'shell', .3, v + 1, 1, .1)


@clip('step_wood', 4, gain=.42, peak=-6)
def _(r, v):   # board over a hollow: short knock, a little creak now and then
    def c(k):
        d = .24
        y = modal(d, [148, 171, 139, 160][v] * r.uniform(.97, 1.03) * np.array([1, 2.1, 3.4, 5.2, 7.7]), .11, r, .8, -4)
        y += .7 * thud(r, d, (170, 88), .06, (1500, .02), 1.2) + .3 * bp(white(N(d), r), 900, 3800) * dec(d, .025, .0003) * 3
        return y * k
    b = step(r, c(1.), c(.6))
    if v == 2:
        n = N(.16)
        add(b, nz(formants(pulse(pts(.16, [(0, 62), (.16, 96)]) * (1 + .1 * wander(n, r, 30)), n, .1), [(700, 8, 2), (1500, 9, 1)])) * pts(.16, [(0, 0), (.05, 1), (.16, 0)], 'cos'), .10, .12)
    return rev(b, 'room', .14, v + 1, 1, .12)


@clip('step_soil', 4, gain=.38, peak=-7)
def _(r, v):   # packed earth: dull, crumbs
    def c(k):
        d = .2
        return (thud(r, d, (130 + 8 * v, 62), .07, (620, .035), 1.5) + debris(r, d, 130, .035, (700, 3600), 'stone', .4)) * k
    return step(r, c(1.), c(.55), .1)


@clip('step_sand', 4, gain=.28, peak=-7)
def _(r, v):   # sinks in and slides: no knock at all
    d = .32
    n = N(d)
    e = pts(d, [(0, .15), (.02, 1), (.09, .45), (.15, .75), (d, 0)], 'cos')
    y = bp(white(n, r), 700 + 90 * v, 5200) * e * (1 + .8 * wander(n, r, 130))
    return nz(y) + .35 * thud(r, d, (105, 58), .06, (300, .05), .8)


@clip('step_water', 4, gain=.32, peak=-5)
def _(r, v):   # shallow water: slap, then drops that sing
    d = .5
    b = nz(bp(white(N(d), r), 500, 4600) * pts(d, [(0, .3), (.008, 1), (.05, .45), (.12, .5), (.24, 0), (d, 0)], 'cos') * (1 + .7 * wander(N(d), r, 70)))
    for t in np.sort(r.uniform(.03, .32, 9)):
        k = r.uniform(.025, .06)
        f = r.uniform(600, 2100)
        add(b, sine(f * 2 ** (1.1 * T(k) / k), N(k)) * dec(k, k, .003), t, r.uniform(.08, .28) * (1 - t))
    return rev(b + .5 * thud(r, d, (140, 70), .05, (700, .03)), 'street', .1, v + 1, 1, .1)


@clip('step_snow', 4, gain=.28, peak=-7)
def _(r, v):   # compressed crystals: a dry squeak made of many small breaks
    d = .3
    f = 1500 + 160 * v
    g = scatter(d, rate_times(d, lambda t: 900 * np.exp(-((t - .06) / .055) ** 2), r), lambda q, t: q.uniform(.2, 1) * bp(white(N(.006), q), f * (1 + 2.2 * t), f * (2.6 + 3 * t)) * dec(.006, .005, .0003), r)
    return nz(g) + .5 * thud(r, d, (110, 62), .07, (420, .04), .9)


@clip('step_glass', 4, gain=.5, peak=-7)
def _(r, v):   # thick pane: short clear knock with a dark body
    def c(k):
        d = .22
        return (hit(d, [610, 680, 560, 640][v] * r.uniform(.98, 1.02) * np.array(GLASS[:4]), .08, r, 9000, .8, .5, -4) + .8 * thud(r, d, (190, 105), .06, (1300, .015))) * k
    return rev(step(r, c(1.), c(.6)), 'room', .16, v + 1, 1, .12)


@clip('step_cloth', 3, gain=.42, peak=-9)
def _(r, v):   # carpet and canvas swallow almost all of it
    d = .2
    return thud(r, d, (118 + 8 * v, 62), .06, (420, .035), 1.2) + .3 * bp(white(N(d), r), 600, 2400) * dec(d, .06, .004) * 2


@clip('step_pixel', 3, gain=.38, peak=-7)
def _(r, v):   # tuned block: a square knock from the Terraces
    d = .16
    n = N(d)
    f = mtof([52, 55, 50][v])
    y = .5 * pulse(f * 2 ** (-.5 * T(d) / d), n, .25) * dec(d, .07, .001) + .4 * crush(white(n, r), 9000, 4) * dec(d, .03)
    return crush(nz(y), 14700, 6) + .7 * thud(r, d, (170, 80), .06, (700, .02))


# ------------------------------------------------------------------ the body on top of the floor
@clip('body_soft', 4, gain=.3, peak=-9)
def _(r, v):   # Juno: sole, laces, trouser leg. Hardly there.
    d = .16
    n = N(d)
    return bp(white(n, r), 1300, 5200) * pts(d, [(0, .6), (.012, 1), (.05, .3), (.08, .6), (d, 0)], 'cos') * (1 + .5 * wander(n, r, 60)) + .25 * thud(r, d, (190, 110), .03, (1200, .01))


@clip('body_servo', 5, gain=.42, peak=-6)
def _(r, v):   # HALCYON: sole plate sets, ankle motor catches the weight, everything within a tenth of a second
    b = np.zeros(N(.34))
    add(b, clunk(r, [760, 820, 710, 880, 790][v], .06, .2, 6200, .5), 0, .75)
    add(b, servo(r, .1, 330 + 25 * v, 690 + 45 * v, bright=4200), .014, .17)
    add(b, clunk(r, [1500, 1380, 1620, 1450, 1560][v], .035, .1, 8000, .15), .066 + .008 * r.random(), .3)
    return rev(b, 'shell', .22, v + 1, 1, .08)


@clip('body_heavy', 5, gain=.46, peak=-3)
def _(r, v):   # BASALT: three hundred kilograms. The blow first, then plates that follow.
    b = np.zeros(N(.62))
    add(b, thud(r, .5, (104 + 4 * v, 33), .24, (420, .06), 1.1), 0, 1.1)
    add(b, clunk(r, [330, 300, 360, 315, 345][v], .13, .3, 3600, 1.2), .004, .7)
    add(b, servo(r, .2, 95, 210 + 12 * v, bright=1900), .03, .16)
    for t in (.07, .115):
        add(b, clunk(r, r.uniform(620, 980), .06, .16, 5200, .4), t + .012 * r.random(), .26)
    return rev(sat(nz(b), 1.6), 'street', .14, v + 1, 1, .15)


@clip('rustle_suit', 3, gain=.3, peak=-9)
def _(r, v):   # plates slide over each other when an arm or the trunk moves
    d = .26
    b = np.zeros(N(d))
    for t in (0, *r.uniform(.03, .14, 2)):     # the first plate answers at once
        add(b, clunk(r, r.uniform(1300, 2300), .03, .08, 7000, .1, 6), t, r.uniform(.2, .5))
    return b + .5 * bp(white(N(d), r), 1600, 6500) * pts(d, [(0, .2), (.05, 1), (d, 0)], 'cos')


@clip('rustle_heavy', 3, gain=.36, peak=-7)
def _(r, v):
    d = .4
    b = np.zeros(N(d))
    for t in (0, *r.uniform(.05, .2, 2)):
        add(b, clunk(r, r.uniform(420, 820), .08, .2, 4200, .7), t, r.uniform(.3, .6))
    return b + .4 * bp(white(N(d), r), 500, 2600) * pts(d, [(0, .2), (.08, 1), (d, 0)], 'cos')


@clip('servo_heavy', 2, gain=.36, peak=-7)
def _(r, v):   # hydraulics of the large frame
    d = .5 + .08 * v
    return rev(servo(r, d, 70, 170 + 20 * v, gear=6.3, rough=.45, bright=1500), 'shell', .3, v + 1, 1, .1)


# ------------------------------------------------------------------ landing: body layer, the floor plays its own step underneath
@clip('land_light', 3, gain=.6, peak=-5)
def _(r, v):   # both feet, knees give way, a hand of cloth
    d = .36
    b = thud(r, d, (150 + 8 * v, 72), .08, (1100, .03), 1.5)
    add(b, thud(r, .2, (140, 80), .05, (900, .02)), .035 + .008 * v, .5)
    add(b, bp(white(N(.2), r), 1200, 4800) * pts(.2, [(0, 0), (.04, 1), (.2, 0)], 'cos'), .04, .5)
    return b


@clip('land_suit', 3, gain=.62, peak=-3)
def _(r, v):   # sole plates, then the knee motors take the load
    d = .62
    b = np.zeros(N(d))
    add(b, thud(r, .5, (130, 46), .17, (760, .05), 1.3), 0, 1.)
    add(b, clunk(r, 620 + 50 * v, .1, .25, 5200, .6), .003, .6)
    add(b, servo(r, .26, 520, 230, bright=3600), .03, .2)
    add(b, clunk(r, 1250, .04, .12, 7000, .2), .14 + .02 * v, .3)
    return rev(sat(nz(b), 1.6), 'street', .16, v + 1, 1, .15)


@clip('land_giant', 2, gain=.62, peak=-1)
def _(r, v):   # the ground answers
    d = 1.
    b = np.zeros(N(d))
    add(b, thud(r, .9, (98, 27), .5, (380, .09), 1.2), 0, 1.3)
    add(b, clunk(r, 250 + 30 * v, .2, .45, 3000, 1.4), .004, .8)
    add(b, servo(r, .45, 190, 80, bright=1500), .05, .2)
    b += debris(r, d, 70, .2, (300, 3400), 'stone', .45)
    return rev(sat(nz(b), 2.), 'street', .24, v + 1, 1, .4)


# ------------------------------------------------------------------ sliding, climbing, walls, grapple
def scrape(r, d, lo, hi, grain, ring=None):
    n = N(d)
    y = pnoise(n, lambda f: 1 / np.sqrt(1 + (lo / f) ** 6) / np.sqrt(1 + (f / hi) ** 5), r)
    y = y * (1 + grain * np.clip(wander(n, r, 55, periodic=True), -1, 2)) * (1 + .3 * wander(n, r, 7, periodic=True))
    if ring:
        q = pnoise(n, lambda f: sum(np.exp(-.5 * (np.log2(f / g) / .02) ** 2) for g in ring), r)
        y = nz(y) + .35 * nz(q) * (1 + .5 * wander(n, r, 20, periodic=True))
    return nz(y)


@clip('slide_cloth', gain=.7, peak=-6, loop=True)
def _(r, v):
    return scrape(r, 2., 500, 3800, .5)


@clip('slide_suit', gain=.5, peak=-4, loop=True)
def _(r, v):   # plates over stone: grit and a few singing edges
    return scrape(r, 2., 260, 5600, .9, (840, 1310, 2170))


@clip('slide_heavy', gain=.6, peak=-3, loop=True)
def _(r, v):
    return scrape(r, 2., 90, 2600, 1.1, (310, 470, 930))


@clip('climb_grab', 3, gain=.8, peak=-5)
def _(r, v):   # a hand finds the edge
    d = .24
    y = thud(r, d, (230 + 20 * v, 120), .05, (1800, .02), 1.4) + .6 * bp(white(N(d), r), 1400, 6000) * dec(d, .06, .002) * 2
    return y + debris(r, d, 40, .06, (1500, 5000), 'stone', .25)


@clip('climb_pull', 2, gain=.5, peak=-7)
def _(r, v):   # body drawn over the edge
    d = .5
    n = N(d)
    return bp(white(n, r), 700, 4200) * pts(d, [(0, 0), (.12, .9), (.25, .5), (.36, .8), (d, 0)], 'cos') * (1 + .6 * wander(n, r, 40))


@clip('grapple_fire', gain=.62, peak=-2)
def _(r, v):   # gas, then line running out
    d = .5
    y = .9 * thud(r, d, (300, 90), .07, (3200, .02), 1.6) + .7 * hp(white(N(d), r), 1800) * dec(d, .1, .0004)
    line = nz(pulse(sweep(d, 260, 90, .5), N(d), .12) * bp(white(N(d), r), 1200, 7000))
    return rev(sat(nz(y + .5 * line * dec(d, .42, .01)), 1.8), 'street', .16, 2, 1, .2)


@clip('grapple_hit', 2, gain=.95, peak=-2.5)
def _(r, v):   # claw bites
    d = .4
    y = hit(d, plate(720 + 80 * v, 12, r), .14, r, 9000, 1.3, .4, -1) + .5 * thud(r, d, (210, 90), .06, (1500, .02))
    add(y, ratchet(r, 3, .018, 2400, .12), .05, .35)
    return rev(nz(y), 'street', .2, v + 1, 1, .2)


@clip('grapple_loop', gain=.4, peak=-6, loop=True)
def _(r, v):   # winch under load
    d = 2.
    n = N(d)
    q = lambda f: np.round(f * d) / d
    y = saw(q(118), n, r.random()) + .6 * saw(q(236.5), n, r.random()) + .4 * sine(q(1180), n)
    tick = np.maximum(0, np.sin(2 * np.pi * q(34) * T(d))) ** 12
    air = pnoise(n, bandshape(3200, .6), r)
    return sat(nz(ctile(lambda a: lp(a, 2400), y)) + .25 * nz(air * (.3 + tick)), 1.4, circ=True)


# ------------------------------------------------------------------ flight
@clip('flight_brake', gain=.5, peak=-3)
def _(r, v):   # nozzles swing forward, air piles up
    d = .75
    j = jet(r, d + .3, thr=1.1)[:N(d)] * pts(d, [(0, .3), (.05, 1), (.3, .7), (d, 0)], 'cos')
    return rev(sat(nz(.8 * j + .7 * whoosh(r, d, 260, 1900, .12, .9, 1.3) + .4 * thud(r, d, (120, 52), .14, (600, .05))), 1.6), 'street', .16, 3, 1, .3)


# ------------------------------------------------------------------ weapons in the hand, breath
@clip('draw_gun', 2, gain=.8, peak=-5)
def _(r, v):   # leaves the holder: catch, slide of metal, grip closes
    b = np.zeros(N(.34))
    add(b, clunk(r, 1500 + 200 * v, .04, .1, 8000, .2), 0, .6)
    add(b, bp(white(N(.12), r), 1800, 6000) * pts(.12, [(0, .3), (.05, 1), (.12, 0)], 'cos'), .015, .4)
    add(b, clunk(r, 820, .07, .18, 5600, .5), .13, .7)
    return rev(b, 'room', .12, v + 1, 1, .1)


@clip('stow_gun', 2, gain=.8, peak=-6)
def _(r, v):
    b = np.zeros(N(.36))
    add(b, bp(white(N(.12), r), 1400, 5000) * pts(.12, [(0, .5), (.04, 1), (.12, 0)], 'cos'), 0, .4)
    add(b, clunk(r, 640 + 60 * v, .09, .2, 4800, .7), .1, .8)
    add(b, clunk(r, 1700, .03, .08, 8000, .1), .15, .35)
    return rev(b, 'room', .12, v + 3, 1, .1)


@clip('pump_rack', 2, gain=.56, peak=-3)
def _(r, v):   # back, forward
    b = np.zeros(N(.36))
    for t, f, k in ((0, 760, .85), (.125 + .01 * v, 560, 1.)):
        add(b, bp(white(N(.07), r), 1200, 5200) * pts(.07, [(0, .4), (.03, 1), (.07, 0)], 'cos'), t, .4)
        add(b, clunk(r, f, .09, .2, 5600, .8), t + .045, k)
    return rev(sat(nz(b), 1.5), 'room', .14, v + 1, 1, .12)


@clip('effort_breath', 4, gain=.55, peak=-8)
def _(r, v):   # a short push of air, no voice
    d = .2 + .03 * v
    n = N(d)
    x = white(n, r) * pts(d, [(0, .1), (.02, 1), (.08, .5), (d, 0)], 'cos')
    return formants(x, [(560 + 70 * v, 2.4, 1.6), (1350 + 90 * v, 3.2, 1.4), (2800, 4, .9)]) + .12 * hp(x, 4000)
