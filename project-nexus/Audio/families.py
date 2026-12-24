"""Families of sound: one short word each for the worlds an effect can come from. The engine plays them as fam_<name> (Core/Combat/Families.cs), and
new powers, vehicles and weapons build their own sounds from the same functions, so that everything of one family stays related.

Every function takes (r, d, size): random source, length in seconds, size 0 (a spark) to 1 (a siege weapon). Larger means lower, longer and slower,
not louder: loudness is decided in the mix. All start within three milliseconds, because they sit on a moment of contact."""
from sfx_combat import *


def kinetic(r, d, size=.3):
    """a bullet or a stone: dry knock, nothing rings"""
    y = thud(r, d, (260 - 120 * size, 90 - 40 * size), .06 + .12 * size, (1800 - 900 * size, .02 + .03 * size), 1.4)
    return y + .5 * bp(white(N(d), r), 1400, 6000) * dec(d, .03 + .03 * size, .0002) * 3


def steel(r, d, size=.3):
    """an edge: thin plate modes that die quickly, and air that is cut"""
    f = 2300 * 2 ** (-1.6 * size) * r.uniform(.95, 1.05)
    y = hit(d, plate(f, 12, r, .45), .22 + .4 * size, r, 15000, 1.2, .35, -1)
    return y + .5 * hp(white(N(d), r), 4500) * dec(d, .06, .0003) * 2


def fire(r, d, size=.3):
    """catches, breathes and crackles; the pitch of the breath rises like the flame"""
    n = N(d)
    u = T(d) / d
    roar = tvf(white(n, r), (380 - 160 * size) * 2 ** (1.4 * u), .9, 'bp') * (1 + .6 * wander(n, r, 26))
    y = nz(roar) * pts(d, [(0, .2), (.03, 1), (d * .4, .6), (d, 0)], 'cos')
    pops = scatter(d, rate_times(d, lambda t: 60 * np.exp(-t / (d * .4)), r), lambda q, t: q.uniform(.2, 1) * bp(white(N(.02), q), 900, 7500) * dec(.02, .012, .0002) * 3, r)
    return y + .8 * pops + .5 * thud(r, d, (170 - 70 * size, 60), .1 + .15 * size, (700, .04))


def frost(r, d, size=.3):
    """grows edges: a creak that climbs in small steps, then grains of glass"""
    n = N(d)
    f = 900 * 2 ** (-.8 * size)
    steps = np.cumsum(r.random(12) < .8) / 12
    climb = f * 2 ** (1.3 * np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 12), steps))
    creak = pulse(climb * .06, n, .08) * dec(d, d * .7)
    y = .6 * nz(formants(creak, [(climb * 1.5, 9, 2), (climb * 2.7, 9, 1.4), (climb * 4.6, 8, 1)]))
    y += .8 * debris(r, d, 70, d * .3, (2200, 9000), 'glass')
    return y + .6 * hit(d, f * 2 * np.array(GLASS[:5]), .16 + .2 * size, r, 14000, 1., .5, -2)


def storm(r, d, size=.3):
    """a discharge: everything in the first ten milliseconds, then it only fizzes"""
    y = arc(d, r, 420 - 160 * size, 6500 - 2000 * size, lambda t: np.exp(-t / (.05 + .1 * size))) * dec(d, d * .8, .0002)
    y += 1.1 * hp(white(N(d), r) * dec(d, .014, .0001), 2200) * 2
    return y + (.3 + .5 * size) * subdrop(d, 190 - 60 * size, 55, .12 + .2 * size, .001)


def nature(r, d, size=.3):
    """leaves and wood: many small dry touches carried by one breath of wind, a hollow knock underneath"""
    leaves = scatter(d, rate_times(d, lambda t: 260 * np.exp(-((t - d * .25) / (d * .3)) ** 2), r),
                     lambda q, t: q.uniform(.2, 1) * bp(white(N(.014), q), 1800, 8000) * dec(.014, .012, .0004), r)
    knock = modal(d, (330 - 170 * size) * np.array([1, 2.7, 4.9, 7.4]), .09 + .1 * size, r, .9, -5)
    return .8 * nz(leaves) + .35 * whoosh(r, d, 260, 1700, .3, .9, 1.4) + .7 * knock


def light(r, d, size=.3):
    """a line drawn in brightness: clean fifths that appear one after another"""
    y = np.zeros(N(d))
    for i, m in enumerate((74, 81, 86, 93)):
        add(y, modal(d, mtof(m - 12 * size) * np.array([1, 2.0, 3.01]), d * .8, r, .5, -6), .022 * i, .5 * .8 ** i)
    return y + .25 * hp(white(N(d), r) * dec(d, .02, .0002), 5000)


def shadow(r, d, size=.3):
    """runs downwards: a breath without attack in the highs, two low tones that rub against each other"""
    n = N(d)
    g = 2 ** (-1.1 * T(d) / d)
    f = (150 - 60 * size) * g
    y = nz(sine(f, n) + .8 * sine(f * 1.06, n) + .3 * sine(f * 1.98, n)) * dec(d, d, .003)
    breath = tvf(white(n, r), 1300 * g ** 1.6, 1.8, 'bp')
    return y + .7 * nz(breath) * pts(d, [(0, .5), (d * .25, 1), (d, 0)], 'cos') + .4 * thud(r, d, (120, 45), .1, (300, .05))


def arcane(r, d, size=.3):
    """circles: bell partials beat against each other while a filter turns around them"""
    n = N(d)
    root = mtof(69 - 12 * size)
    y = sum(modal(d, root * np.array([1, 1.19, 1.5, 2.51, 3.01]) * (1 + e), d * .9, r, .5, -3) for e in (-.006, .007))
    turn = 1100 * 2 ** (1.2 * np.sin(2 * np.pi * phase(pts(d, [(0, 9), (d, 3)]), n)))
    y = nz(tvf(y, turn, 1.2, 'lp')) + .3 * whoosh(r, d, 700, 2600, .2, 2.4, 1.3)
    return y + .3 * thud(r, d, (200, 80), .07, (900, .03))


def tech(r, d, size=.3):
    """clicks into place: a relay, a short servo and one calm tone"""
    y = np.zeros(N(d))
    add(y, clunk(r, 1700 - 900 * size, .05 + .05 * size, min(d, .2), 8000, .3), 0, .9)
    add(y, servo(r, min(.12, d * .6), 420 - 160 * size, 900 - 300 * size, bright=4200), .012, .16)
    tone = shimmer(r, d * .8, mtof(74 - 12 * size), lfo=3) * dec(d * .8, d * .5, .004)
    return add(y, tone, .03, .3)


def cyber(r, d, size=.3):
    """broken pictures: steps instead of glides, everything in coarse squares"""
    n = N(d)
    k = np.repeat(r.choice([1, 1.5, 2, 3, .75, .5], 14), n // 14 + 1)[:n]
    y = pulse(mtof(69 - 12 * size) * k, n, .25) * dec(d, d * .6, .001)
    y = .6 * y + .7 * crush(white(n, r) * 2, sweep(d, 13000, 1500, d * .7), 3) * dec(d, .08 + .08 * size)
    return crush(nz(y), 14700, 5) + .5 * thud(r, d, (240, 80), .07, (900, .02))


def force(r, d, size=.3):
    """moved air: a blow without any material, felt more than heard"""
    y = subdrop(d, 150 - 70 * size, 40, .16 + .3 * size, .002) + .9 * whoosh(r, d, 120, 1300 - 500 * size, .08, .9, 1.4)
    return y + .5 * lp(white(N(d), r), 900) * dec(d, .05 + .06 * size, .001) * 3


def heal(r, d, size=.3):
    """settles: soft thirds from above, no attack"""
    y = np.zeros(N(d))
    for i, m in enumerate((81, 78, 74)):
        add(y, modal(d, mtof(m - 5 * size) * np.array([1, 2, 3.01]), d * .8, r, .7, -9), .05 * i, .5)
    return lp(y, 5200) + .16 * whoosh(r, d, 900, 3600, .35, 1.4, 1.6)


def engine(r, d, rpm, cylinders=4, load=.6, intake=.5):
    """combustion engine for new vehicles. rpm is a number or a curve; loops when it is constant and fits whole turns into d."""
    n = N(d)
    f = np.broadcast_to(np.asarray(rpm, float) / 60 * cylinders / 2, (n,))
    ph = phase(f, n)
    fire_ = np.maximum(0, np.sin(2 * np.pi * ph)) ** (6 - 4 * load) * (1 + .12 * np.sin(2 * np.pi * ph / cylinders))
    y = nz(np.diff(fire_, prepend=0)) + .5 * nz(sine(f * .5, n)) + .25 * load * nz(saw(f * 2, n))
    y = formants(y, [(110, 1.2, 2), (310, 1.8, 1.4), (900, 2, .8 * load), (2300, 2.5, .4 * load)]) + .3 * y
    air = bp(white(n, r), 400, 3200) * (fire_ * .8 + .2)
    return nz(sat(nz(y) + intake * nz(air) * .3, 1.4 + 1.6 * load))


def electric(r, d, f0, f1, load=.5):
    """electric drive for new vehicles: pole whine with its inverter tone, quiet bearings"""
    n = N(d)
    f = pts(d, [(0, f0), (d, f1)])
    y = sine(f, n) + .5 * sine(f * 2.02, n) + .25 * load * saw(f * .5, n) + .12 * sine(f * 6.03 + 900, n)
    return nz(y + .25 * bp(white(n, r), 1500, 6000) * (.4 + .6 * load))


LENGTH = dict(kinetic=.22, steel=.4, fire=.6, frost=.55, storm=.34, nature=.5, light=.6, shadow=.6, arcane=.7, tech=.34, cyber=.34, force=.38, heal=.9)
ROOM = dict(kinetic='street', steel='room', fire='street', frost='room', storm='street', nature='street', light='hall', shadow='hall', arcane='hall', tech='room', cyber='room', force='street', heal='hall')

# measured with verify.py: all thirteen are equally loud, so that a family is a colour and never an advantage
GAIN = dict(kinetic=.9, steel=1, fire=.62, frost=.54, storm=1, nature=.6, light=.47, shadow=.65, arcane=.82, tech=.8, cyber=1, force=.52, heal=.48)

def register(name, fn):
    @clip('fam_' + name, 2, gain=GAIN.get(name, .6), peak=-4)
    def _(r, v):
        d = LENGTH[name]
        return rev(sat(nz(fn(r, d, .25 + .2 * v)), 1.5), ROOM[name], .16, v + 1, 1, .25)


for _n, _f in list(dict(kinetic=kinetic, steel=steel, fire=fire, frost=frost, storm=storm, nature=nature, light=light, shadow=shadow, arcane=arcane, tech=tech, cyber=cyber, force=force, heal=heal).items()):
    register(_n, _f)
