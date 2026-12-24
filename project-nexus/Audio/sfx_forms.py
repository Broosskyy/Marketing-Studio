"""Changes of form in stages. The long sounds suit_on, overdrive_on and ascend_on have their ignition at a fixed second, the clips have it somewhere else
(suit: 1.86 s in the sound, 2.62 s in the motion). Here every stage is a file of its own that the plate, the visor or the event of the clip starts."""
from sfx_suit import *


@clip('suit_start', gain=.55, peak=-3)
def _(r, v):   # the pack wakes up: catch, motor, breath of cold air
    b = np.zeros(N(1.1))
    add(b, clunk(r, 1500, .06, .15), 0, .6)
    add(b, servo(r, .75, 110, 520), .02, .3)
    add(b, nz(hp(white(N(.5), r), 2200) * dec(.5, .4, .004)), .01, .22)
    add(b, latch(r, 1, 14), .16, .5)
    return sat(nz(rev(b, 'room', .2, 7, 1, .1)), 1.6)


@clip('suit_plate', 8, gain=.8, peak=-4)
def _(r, v):   # one plate seats. Low ones for the trunk, high ones for hands and head; the engine picks the pitch.
    b = np.zeros(N(.4))
    y = latch(r, 3 + v, 14)
    add(b, y[N(.03):], 0, 1.)      # without the slide before the contact: the contact is what one sees
    add(b, servo(r, .16, 240 + 20 * v, 620 + 30 * v, gear=10), .0, .12)
    return rev(b, 'room', .2, v + 1, 1, .08)


@clip('suit_chest', gain=.75, peak=-1)
def _(r, v):   # the two halves over the heart
    b = np.zeros(N(.9))
    add(b, clunk(r, 250, .32, .6, 4200, 1.6), 0, 1.05)
    add(b, thud(r, .5, (130, 40), .35, (900, .05)), 0, .8)
    add(b, latch(r, 2, 14)[N(.03):], .05, .4)
    return sat(nz(rev(b, 'room', .22, 7, 1, .1)), 1.8)


@clip('suit_ignite', gain=.75, peak=-1)
def _(r, v):   # core burns: light, pressure, motif d a c# e
    b = np.zeros(N(1.9))
    add(b, subdrop(1.2, 52, 73.4, 1.0, .004), 0, .9)
    add(b, core(r, 1.6)[N(.12):], 0, .62)
    add(b, arc(.3, r, 260, 6500) * dec(.3, .2, .0005), 0, .45)
    add(b, thud(r, .5, (150, 45), .3, (1400, .03)), 0, .7)
    for i, m in enumerate((62, 69, 73, 76)):
        add(b, modal(1.0, mtof(m + 12) * np.array([1, 2.01, 3.0, 4.2]), 1., r, .6, -6), .05 + i * .075, .17)
    return sat(nz(rev(comp(nz(b), -20, 2.5, .004, .09, 4), 'room', .24, 7, 1, .05)), 1.8)


def climb(r, d, lo, hi, end):
    """something that grows and never arrives: cut off by the burst"""
    n = N(d)
    u = np.clip(T(d) / d, 0, 1)
    return nz(tvf(saw(lo * 2 ** (hi * u), n) + saw(lo * 1.008 * 2 ** (hi * u), n), 250 + end * u ** 2, 2.5)) * (.12 + .88 * u ** 1.5)


@clip('form_rise_over', gain=.6, peak=-4)
def _(r, v):   # past the red line
    d = 1.5
    b = .7 * climb(r, d, 73.4, 2.4, 7500)
    for i in range(10):
        add(b, latch(r, 4 + i, 14), .02 + .12 * i, .3)
    b[-N(.12):] *= np.linspace(1, 0, N(.12))
    return sat(nz(b), 1.8)


@clip('form_burst_over', gain=.65)
def _(r, v):
    e = 1.7
    n = N(e)
    b = 1.1 * blast(r, e, 3, .06, (11000, 500), (600, 65, .6), (120, 36, .9, 1.6), .9, 3.6)
    f = 73.4 * (1 + .012 * wander(n, r, 14))
    y = saw(f, n) + saw(f * 1.5, n) + saw(f * 2.01, n) + saw(f * .5, n)
    y = sat(nz(tvf(y, pts(e, [(0, 9000), (.4, 2600), (e, 500)], 'exp'), 2.2)), 3.5)
    add(b, y * pts(e, [(0, 1), (.5, .7), (e, 0)], 'cos'), 0, .55)
    add(b, arc(e, r, 240, 6500, lambda q: np.exp(-q / .4)) * dec(e, 1.), 0, .4)
    return sat(nz(rev(nz(b), 'street', .24, 3, 1, .1)), 2.)


@clip('form_rise_sun', gain=.8, peak=-4)
def _(r, v):   # a breath of many voices that is held
    d = 2.4
    b = .6 * voices(r, d, (50, 57, 61, 64), ((330, 700), (800, 1250), (2500, 2800)), 3, attack=d)
    add(b, whoosh(r, d, 180, 6500, .98, 2., 1.7), 0, .45)
    b[-N(.15):] *= np.linspace(1, 0, N(.15))
    return nz(b)


@clip('form_burst_sun', gain=.7, peak=-1.5)
def _(r, v):
    e = 2.4
    b = .8 * voices(r, e, (50, 57, 62, 66, 69, 74), attack=.012) * dec(e, 2.6, .004)
    add(b, subdrop(e, 110, 36.7, 1.5, .004), 0, .95)
    add(b, blast(r, e, 3, .04, (9000, 500), (500, 70, .5), (90, 36, .6, .7), .4, 2.4), 0, .5)
    return sat(nz(rev(nz(b), 'hall', .3, 5, 1, .1)), 1.6)
