"""Interface (stereo, brass and ceramic, D major) and the arcade cabinet (true chip waveforms)."""
from sfx_world import *


def ui(y, r, wet=.16, room='room', tail=.2, ms=9):
    return rev(widen(y, r, ms), room, wet, 6, 1, tail)


def tock(r, f, d=.08, t60=.045, hard=8000):
    """small ceramic key with a felt edge"""
    return hit(d, f * np.array([1, 2.42, 4.3, 6.1]), t60, r, hard, .25, .5, -5)


@clip('ui_move', gain=.44, peak=-9, kind='ui')
def _(r, v):
    return ui(tock(r, 1480, .06, .03) + .4 * tock(r, 740, .06, .03), r, .08, 'shell', .05)


@clip('ui_click', gain=.4, peak=-6, kind='ui')
def _(r, v):
    b = np.zeros(N(.16))
    add(b, tock(r, 980, .1, .05), 0, 1.)
    add(b, thud(r, .08, (240, 120), .04, (2000, .01)), 0, .5)
    add(b, tock(r, 1960, .08, .05), .028, .5)
    return ui(b, r, .1, 'shell', .06)


@clip('ui_back', gain=.36, peak=-7, kind='ui')
def _(r, v):
    b = np.zeros(N(.18))
    add(b, tock(r, 1320, .08, .04), 0, .7)
    add(b, tock(r, 880, .1, .06), .04, 1.)
    return ui(b, r, .1, 'shell', .06)


@clip('ui_open', gain=.42, peak=-6, kind='ui')
def _(r, v):
    b = np.zeros(N(.7))
    add(b, whoosh(r, .3, 500, 3800, .55, 1.4), 0, .45)
    add(b, clunk(r, 1200, .05, .12, 7000, .3), .02, .3)
    b += bells(r, .7, (62, 69, 74), .045, .5, -8, .05, .4)
    return ui(b, r, .22)


@clip('ui_close', gain=.4, peak=-7, kind='ui')
def _(r, v):
    b = np.zeros(N(.6))
    add(b, whoosh(r, .24, 400, 2600, .3, 1.4), 0, .4)
    b += bells(r, .6, (74, 69, 62), .04, .35, -8, .0, .38)
    add(b, clunk(r, 800, .06, .15, 5000, .5), .13, .4)
    return ui(b, r, .2)


@clip('ui_objective', gain=.55, peak=-4, kind='ui')
def _(r, v):   # first three notes of the hero motif, struck brass
    d = 1.7
    b = bells(r, d, (62, 69, 73), .15, 1.2, -5, 0, .55, BELL[1:8])
    add(b, thud(r, .5, (110, 73), .35, (500, .03)), 0, .5)
    add(b, shimmer(r, 1.2, mtof(74)) * dec(1.2, 1., .1), .3, .14)
    return ui(b, r, .3, 'hall', .9, 14)


@clip('ui_reward', gain=.6, peak=-3, kind='ui')
def _(r, v):
    d = 2.
    b = bells(r, d, (74, 78, 81, 86, 90), .065, 1.3, -6, 0, .42)
    for t in rate_times(.7, 26, r):
        add(b, modal(.4, r.choice([5274, 5920, 7040, 4699]) * np.array([1, 1.48]), .25, r), .15 + t, .07)
    add(b, thud(r, .4, (150, 73), .25, (900, .03)), 0, .5)
    n = N(1.6)
    pad = nz(tvf(sum(saw(mtof(m) * (1 + c), n, r.random()) for m in (50, 57, 62, 66) for c in (-.004, .004)), pts(1.6, [(0, 400), (.3, 3000), (1.6, 400)], 'exp'), 1.))
    add(b, pad * pts(1.6, [(0, 0), (.08, 1), (1.6, 0)], 'cos'), 0, .4)
    return ui(sat(nz(b), 1.3), r, .3, 'hall', 1., 14)


@clip('ui_levelup', gain=.7, peak=-2, kind='ui')
def _(r, v):   # full motif as a small fanfare over a swelling chord
    d = 2.8
    b = np.zeros(N(d))
    seq = [(0, 62, .3), (.16, 69, .3), (.38, 73, .3), (.60, 71, .1), (.69, 69, .1), (.80, 76, 1.8)]
    for t, m, k in seq:
        for o, g in ((0, .5), (12, .25)):
            nn = N(k + .15)
            s = sum(saw(mtof(m + o) * (1 + c), nn, r.random()) for c in (-.004, .001, .005))
            s = tvf(s, pts(k + .15, [(0, 500), (.05, 4500), (k + .15, 1200)], 'exp'), 1.1)
            add(b, nz(s) * np.minimum(1, np.minimum(T(k + .15) / .012, (k + .15 - T(k + .15)) / .12)), t, g)
        add(b, modal(1.4, mtof(m + 12) * np.array(BELL[1:8]), 1.2, r, .7, -5), t, .3)
    n = N(2.)
    ch = nz(tvf(sum(saw(mtof(m) * (1 + c), n, r.random()) for m in (38, 50, 57, 62, 66, 69) for c in (-.005, .005)), pts(2., [(0, 300), (.05, 4000), (2., 300)], 'exp'), 1.))
    add(b, ch * dec(2., 2., .01), .8, .7)
    add(b, thud(r, .8, (130, 40), .5, (900, .06)), .8, .9)
    add(b, whoosh(r, .8, 200, 6500, .97, 1.7, 1.7), 0, .3)
    add(b, hp(white(n, r), 5000) * dec(2., 1.4, .002), .8, .3)
    return ui(sat(nz(b), 1.6), r, .3, 'hall', 1., 16)


@clip('ui_error', gain=.42, peak=-6, kind='ui')
def _(r, v):   # soft low refusal, two muted knocks a semitone apart
    b = np.zeros(N(.5))
    for t, m in ((0, 51), (.11, 50)):
        k = .22
        s = nz(tvf(saw(mtof(m), N(k)) + saw(mtof(m) * 1.01, N(k)), sweep(k, 1500, 250, .15), 1.4)) * dec(k, .18, .003)
        add(b, s, t, .7)
        add(b, thud(r, .15, (170, 85), .08, (900, .02)), t, .6)
    return ui(b, r, .12)


# ------------------------------------------------------------------ arcade cabinet
def ch(notes, step_, w=.25, d8=True, tail=None):
    """[(midi, steps)] on a pulse channel with 4 bit volume decay"""
    out = []
    for m, k in notes:
        n = N(step_ * k)
        if m is None:
            out.append(np.zeros(n)); continue
        vol = np.ceil(15 * np.exp(-2.2 * np.arange(n) / n)) / 15
        out.append(pulse(mtof(m), n, w) * vol)
    y = np.concatenate(out)
    return np.concatenate([y, np.zeros(N(.02))])


def lfsr(n, rate, r):
    return np.repeat(r.choice([-1., 1.], int(n / SR * rate) + 2), int(SR / rate))[:n] if rate < SR else r.choice([-1., 1.], n)


def cab(y, r):
    """small cabinet speaker"""
    return lp(hp(y, 110), 9500)


@clip('arc_blip', gain=.35, peak=-7)
def _(r, v): return cab(ch([(81, 1), (88, 1.4)], .032, .25), r)


@clip('arc_eat', gain=.38, peak=-7)
def _(r, v):
    k = .11
    f = 300 + 900 * np.floor(T(k) / k * 8) / 8
    y = pulse(f, N(k), .5) * np.ceil(15 * (1 - .6 * T(k) / k)) / 15
    return cab(np.concatenate([y, .8 * pulse(f * 1.5, N(k), .25) * dec(k, .1)]), r)


@clip('arc_hit', gain=.45, peak=-5)
def _(r, v):
    k = .34
    f = 520 * 2 ** (-3.5 * np.floor(T(k) / k * 16) / 16)
    return cab((.6 * pulse(f, N(k), .5) + .8 * lfsr(N(k), 7350, r)) * np.ceil(15 * dec(k, .4, 0)) / 15, r)


@clip('arc_win', gain=.5, peak=-5)
def _(r, v):
    s = .075
    a = [(74, 1), (81, 1), (85, 1), (83, .5), (81, .5), (88, 2), (86, 1), (90, 5)]
    b = [(66, 1), (69, 1), (76, 1), (74, .5), (73, .5), (80, 2), (78, 1), (81, 5)]
    c = [(50, 1), (50, 1), (57, 1), (57, 1), (52, 2), (57, 1), (50, 5)]
    y = .5 * ch(a, s, .25) + .35 * ch(b, s, .125)
    t = np.concatenate([tri(mtof(m), N(s * k)) for m, k in c])
    return cab(add(y, .3 * t), r)


@clip('arc_lose', gain=.5, peak=-5)
def _(r, v):
    s = .12
    y = .5 * ch([(74, 1), (73, 1), (72, 1), (70, 1), (69, 1), (65, 1), (62, 4)], s, .5) + .35 * ch([(65, 1), (64, 1), (63, 1), (61, 1), (60, 1), (56, 1), (53, 4)], s, .25)
    z = lfsr(len(y), 2200, r)
    return cab(add(y, .12 * z * np.linspace(0, 1, len(z)) ** 3), r)


@clip('arc_level', gain=.48, peak=-5)
def _(r, v):
    s = .05
    up = [(m, 1) for m in (62, 66, 69, 74, 66, 69, 74, 78, 69, 74, 78, 81, 74, 78, 81, 86)] + [(90, 4)]
    return cab(.5 * ch(up, s, .125) + .3 * np.concatenate([np.zeros(N(.03)), ch(up, s, .25)])[:len(ch(up, s))], r)
