"""Music engine: instruments, circular mixer (tails wrap so loops are exact), loudness based balancing, mastering."""
from dsp import *
from functools import lru_cache

NAMES = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), 'maj7': (0, 4, 7, 11), 'maj9': (0, 4, 7, 11, 14), 'm7': (0, 3, 7, 10), 'm9': (0, 3, 7, 10, 14),
        '7': (0, 4, 7, 10), '9': (0, 4, 7, 10, 14), 'sus4': (0, 5, 7), 'sus2': (0, 2, 7), 'add9': (0, 4, 7, 14), '6': (0, 4, 7, 9),
        'm6': (0, 3, 7, 9), '7sus4': (0, 5, 7, 10), '9sus4': (0, 5, 7, 10, 14), 'maj7#11': (0, 4, 7, 11, 18), 'dim': (0, 3, 6), 'dim7': (0, 3, 6, 9),
        '5': (0, 7), 'madd9': (0, 3, 7, 14), 'aug': (0, 4, 8)}


def pc(s):
    k = NAMES[s[0]]
    for c in s[1:]:
        k += 1 if c == '#' else -1
    return k % 12


def chord(s):
    """'Dmaj9/F#' -> (pitch classes, bass pitch class, root)"""
    bass = None
    if '/' in s:
        s, b = s.split('/')
        bass = pc(b)
    i = 2 if len(s) > 1 and s[1] in '#b' else 1
    root = pc(s[:i])
    return [(root + q) % 12 for q in QUAL[s[i:]]], root if bass is None else bass, root


def voice(pcs, prev, lo, hi):
    """closest voice leading into [lo, hi]"""
    out = []
    ref = sorted(prev) if prev else [(lo + hi) / 2 + 3 * (i - len(pcs) / 2) for i in range(len(pcs))]
    used = set()
    for p in pcs:
        c = [m for m in range(lo, hi + 1) if m % 12 == p and m not in used]
        c = c or [m for m in range(lo, hi + 1) if m % 12 == p]
        m = min(c, key=lambda q: min(abs(q - z) for z in ref) + .02 * abs(q - (lo + hi) / 2) + sum(1.5 for u in used if abs(u - q) < 2))
        used.add(m)
        out.append(m)
    return sorted(out)


def low(p, lo):
    """lowest midi note >= lo with pitch class p"""
    return lo + (p - lo) % 12


def ar(d, a, rel):
    """attack, hold for d, release rel"""
    t = T(d + rel)
    e = np.minimum(1, t / max(a, 1e-3))
    e = np.sin(np.pi / 2 * e) ** 1.5
    x = np.clip((t - d) / rel, 0, 1)
    return e * (.5 + .5 * np.cos(np.pi * x)) ** 1.4


SEED = [0]


def _r():
    SEED[0] += 1
    return np.random.default_rng(90000 + SEED[0])


# ---------------------------------------------------------------- sustained voices (stereo)
def section(m, d, a=.2, rel=.45, br=1., nv=6, det=7, vib=.0028, body=((290, 1.2, 3), (560, 1.6, 3), (1150, 2, 2.5), (2700, 2, 3)), noise=.02, swell=0.):
    """bowed string section"""
    r = _r()
    n = N(d + rel)
    t = T(d + rel)
    y = np.zeros((n, 2))
    f0 = mtof(m)
    for i in range(nv):
        dl = r.uniform(0, .025)
        vb = vib * np.minimum(1, t / .5) * np.sin(2 * np.pi * (r.uniform(4.9, 6.1) * t + r.random()))
        f = f0 * 2 ** (r.normal(0, det) / 1200) * (1 + vb + .0012 * wander(n, r, 6))
        y += pan(saw(f, n, r.random()), (i / (nv - 1) * 2 - 1) * .75) / nv
    y += noise * hp(white(n, r), 2200)[:, None]
    e = ar(d, a, rel)
    if swell:
        e = e * (1 - swell + swell * np.sin(np.pi * np.clip(t / (d + rel), 0, 1)))
    fc = np.clip(f0 * 2.2 + 2300 * br * (.45 + .55 * e), 200, 12000)
    y = tvf(y, fc, .6)
    return eq(y, *[('pk', f, q, g) for f, q, g in body]) * e[:, None] * 1.8


@lru_cache(4000)
def spicc(m, v10, k=0):
    r = _r()
    d = .24
    n = N(d)
    v = v10 / 10
    f0 = mtof(m)
    y = np.zeros((n, 2))
    for i in range(4):
        y += pan(saw(f0 * 2 ** (r.normal(0, 6) / 1200) * (1 + .012 * np.exp(-T(d) / .012)), n, r.random()), (i - 1.5) * .4) / 4
    y += .12 * bp(white(n, r), 900, 6000)[:, None] * dec(d, .05)[:, None] * 3
    y = tvf(y, f0 * 1.6 + 5200 * v * np.exp(-T(d) / .05) + 400, .8)
    return eq(y, ('pk', 420, 1.2, 3), ('pk', 1300, 1.6, 3)) * (dec(d, .26 + .5 / (1 + f0 / 200), .006) * v)[:, None] * 2.4


def brass(m, d, v=.8, a=.05, rel=.18, nv=3, growl=0.):
    r = _r()
    n = N(d + rel)
    t = T(d + rel)
    f0 = mtof(m)
    e = ar(d, a, rel)
    e = e * (.78 + .22 * np.exp(-t / .16)) if a < .1 else e
    y = np.zeros((n, 2))
    for i in range(nv):
        vb = .0022 * np.clip((t - .35) / .4, 0, 1) * np.sin(2 * np.pi * (5.1 * t + r.random()))
        f = f0 * 2 ** (r.normal(0, 5) / 1200) * (1 - .018 * np.exp(-t / .03) + vb + .0015 * wander(n, r, 9))
        y += pan(saw(f, n, r.random()), (i - (nv - 1) / 2) * .5) / nv
    fc = np.clip(f0 * (1.1 + 7.5 * v * e ** 1.6) + 250 * v, 120, 13000)
    y = tvf(y, fc, 1.0)
    if growl:
        y = y * (1 + growl * wander(n, r, 55))[:, None]
    y = np.tanh(y * (1 + 2.2 * v)) / (1 + .6 * v)
    return eq(y, ('pk', 480, 1.4, 2.5), ('pk', 1500, 1.5, 2.5)) * (e * v)[:, None] * 1.5


def choir(m, d, a=.35, rel=.7, vowel='a', nv=5, br=1.):
    F = dict(a=((710, 6, 1.5), (1150, 8, 1.1), (2700, 9, .55)), o=((430, 6, 1.6), (820, 8, 1.), (2600, 9, .3)),
             u=((340, 6, 1.6), (720, 8, .7), (2400, 9, .2)), e=((480, 6, 1.4), (1850, 9, .8), (2600, 9, .6)))[vowel]
    r = _r()
    n = N(d + rel)
    t = T(d + rel)
    y = np.zeros((n, 2))
    for i in range(nv):
        f = mtof(m) * 2 ** (r.normal(0, 9) / 1200) * (1 + .005 * np.minimum(1, t / .6) * np.sin(2 * np.pi * (r.uniform(4.8, 5.9) * t + r.random())) + .002 * wander(n, r, 5))
        y += pan(saw(f, n, r.random()), (i / (nv - 1) * 2 - 1) * .8) / nv
    y = lp(y, 2600 * br, 1) + .05 * np.stack([white(n, r), white(n, r)], 1)
    y = formants(y, F) + .05 * y
    return y * ar(d, a, rel)[:, None] * 2.2


def pad(m, d, a=.6, rel=1.2, fc=1100, mv=.35, nv=5, det=11):
    r = _r()
    n = N(d + rel)
    t = T(d + rel)
    y = np.zeros((n, 2))
    for i in range(nv):
        y += pan(saw(mtof(m) * 2 ** ((i - (nv - 1) / 2) * det / nv * 2 / 1200), n, r.random()), (-1) ** i * .25 * i) / nv
    y = tvf(y, fc * 2 ** (mv * np.sin(2 * np.pi * (r.uniform(.12, .3) * t + r.random()))), .8, passes=2)
    return y * ar(d, a, rel)[:, None] * 1.5


def flute(m, d, v=.8, prev=None, rel=.16):
    """breathy lead, whistle register, slides from the previous note"""
    r = _r()
    n = N(d + rel)
    t = T(d + rel)
    gl = 0 if prev is None else (prev - m) * np.exp(-t / .018)
    f = mtof(m + gl) * (1 + .0045 * np.clip((t - .22) / .4, 0, 1) * np.sin(2 * np.pi * 5.3 * t) + .001 * wander(n, r, 8))
    p = 2 * np.pi * phase(f, n)
    e = ar(d, .045, rel)
    y = np.sin(p) + (.32 * e) * np.sin(2 * p + .3) + .13 * e ** 2 * np.sin(3 * p) + .05 * np.sin(4 * p)
    b = tvf(white(n, r), np.clip(f * 2, 200, 9000), 1.5, 'bp') * (.35 + 1.1 * np.exp(-t / .04))
    y = (y + .5 * b) * e * v * (1 + .06 * np.sin(2 * np.pi * 5.3 * t))
    return np.stack([y, y], 1) * .7


# ---------------------------------------------------------------- struck and plucked (mono, cached)
@lru_cache(4000)
def harp(m, v10, d=1.6, br=.55):
    """karplus strong"""
    r = np.random.default_rng(int(m) * 17 + v10)
    f = mtof(m)
    L = SR / f - .5
    k = int(L)
    fr = L - k
    n = N(d)
    ex = np.zeros(n)
    b = r.uniform(-1, 1, k)
    b = lp(np.concatenate([b, b]), 1200 + 7500 * br * v10 / 10, 1)[k:]
    b = b - np.roll(b, int(k * .22))
    ex[:k] = b
    g = 10 ** (-3 / (f * min(2.8, 1.2 + 260 / f)))
    a = np.zeros(k + 3)
    a[0] = 1
    a[k] -= g * .5 * (1 - fr)
    a[k + 1] -= g * .5
    a[k + 2] -= g * .5 * fr
    y = ss.lfilter([1], a, ex)
    y = eq(y, ('pk', 210, 1.2, 3), ('pk', 2400, 1, 2))
    y *= np.minimum(1, (d - T(d)) / .15)
    return y / np.abs(y).max() * v10 / 10


@lru_cache(4000)
def felt(m, v10, d=3.):
    """felted upright piano: stretched partials, two stage decay, hammer and key noise"""
    r = np.random.default_rng(int(m) * 31 + v10)
    f = mtof(m)
    v = v10 / 10
    t = T(d)
    B = 3.5e-4 * 2 ** ((m - 60) / 14)
    y = np.zeros(len(t))
    t60 = 6.5 * 2 ** (-(m - 48) / 18)
    for k in range(1, 22):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        a = np.exp(-fk / (900 + 1900 * v)) * abs(np.sin(np.pi * k * .127)) * 2.2 + (.5 if k == 1 else 0)
        dk = t60 / (1 + .35 * k)
        for s in (-.35, .4):
            y += .5 * a * np.sin(2 * np.pi * (fk + s * .5) * t + r.random()) * (.75 * np.exp(-6.9 * t / (dk * .35)) + .25 * np.exp(-6.9 * t / dk))
    y *= 1 - np.exp(-t / .0035)
    y += .10 * lp(white(len(t), r), 700) * dec(d, .06) * 3 + .015 * bp(white(len(t), r), 1500, 4000) * dec(d, .03)
    y *= np.minimum(1, (d - t) / .4)
    return y / np.abs(y).max() * v


@lru_cache(4000)
def celesta(m, v10, d=1.8, br=1.):
    f = mtof(m)
    r = np.random.default_rng(int(m) + 99)
    y = sum(g * np.sin(2 * np.pi * f * k * T(d) + r.random()) * np.exp(-6.9 * T(d) / (tt * 2 ** (-(m - 72) / 30)))
            for k, g, tt in ((1, 1, 2.2), (2.003, .18, 1.2), (4.01, .32 * br, .7), (6.8, .10 * br, .25), (10.2, .06 * br, .12)))
    y *= (1 - np.exp(-T(d) / .001)) * np.minimum(1, (d - T(d)) / .2)
    return y / np.abs(y).max() * v10 / 10


@lru_cache(4000)
def synpluck(m, v10, d=.45, fc=5200, res=2., wave='saw', dk=.16):
    r = np.random.default_rng(int(m) + 5)
    n = N(d)
    f = mtof(m)
    y = sum(saw(f * 2 ** (c / 1200), n, r.random()) for c in (-6, 7)) if wave == 'saw' else pulse(f, n, .3) + pulse(f * 1.004, n, .4)
    y = tvf(y, f + 200 + fc * v10 / 10 * np.exp(-T(d) / (dk / 2.5)), res)
    y *= dec(d, dk * 3.2, .002)
    return y / np.abs(y).max() * v10 / 10


@lru_cache(2000)
def bass(m, d, kind='round', v10=8):
    r = np.random.default_rng(int(m) + 300)
    n = N(d + .05)
    t = T(d + .05)
    f = mtof(m)
    e = np.minimum(1, t / .004) * np.clip((d + .05 - t) / .05, 0, 1)
    v = v10 / 10
    if kind == 'round':      # finger bass: triangle body, filtered saw, sub
        y = tvf(saw(f, n), f * 1.5 + 1300 * v * np.exp(-t / .12), 1.) * .8 + np.sin(2 * np.pi * f * t) * .9
        y *= np.exp(-t / 2.2)
    elif kind == 'reese':    # wide moving saws
        y = sum(saw(f * 2 ** (c / 1200), n, r.random()) for c in (-17, -5, 6, 16)) * .3 + .4 * saw(f * .5, n) * 0
        y = tvf(y, 260 + 1500 * v * np.exp(-t / .13) + 120 * np.sin(2 * np.pi * 1.7 * t), 1.6)
        y = np.tanh(2.2 * y) * .8 + .8 * np.sin(2 * np.pi * f * t)
    elif kind == 'slap':     # snappy funk synth
        y = tvf(saw(f, n) + .5 * pulse(f, n, .3), f + 3600 * v * np.exp(-t / .055) + 260, 2.6)
        y = np.tanh(1.6 * y) + .7 * np.sin(2 * np.pi * f * t)
        y *= np.exp(-t / .5)
    else:                    # grind: distorted pick bass doubled an octave up
        y = saw(f, n) + .8 * saw(f * 2.004, n, .3) + .5 * pulse(f * 1.5, n, .5)
        y = np.tanh(6 * tvf(y, 900 + 3200 * v * np.exp(-t / .09), 1.3))
        y = eq(y, ('pk', 750, 1, 4), ('lp', 4800, .7, 0)) * .7 + .9 * np.sin(2 * np.pi * f * t)
    return y * e * v


# ---------------------------------------------------------------- drums
@lru_cache(None)
def drum(kind, k=0):
    r = np.random.default_rng(zlib.crc32(kind.encode()) % 9999 + k)
    if kind == 'kick':
        d = .42
        y = np.sin(2 * np.pi * phase(49 + 150 * np.exp(-T(d) / .018) + 700 * np.exp(-T(d) / .0025), N(d))) * dec(d, .40, .0006)
        y = np.tanh(2.1 * y) + .20 * hp(white(N(d), r), 1800) * dec(d, .02, .0001)
    elif kind == 'kicksoft':
        d = .4
        y = np.sin(2 * np.pi * phase(49 + 75 * np.exp(-T(d) / .02), N(d))) * dec(d, .32, .002) + .08 * lp(white(N(d), r), 1600) * dec(d, .03)
    elif kind == 'boom':
        d = 1.8
        y = np.sin(2 * np.pi * phase(36.7 + 70 * np.exp(-T(d) / .05), N(d))) * dec(d, 1.5, .002) + .5 * lp(white(N(d), r), 420) * dec(d, .5) * 2
        y = np.tanh(1.8 * y)
    elif kind == 'taiko':
        d = .9
        f = [73.4, 82.4, 98, 110][k % 4]
        y = sum(g * np.sin(2 * np.pi * phase(f * m * (1 + .35 * np.exp(-T(d) / .018)), N(d)) + r.random()) * dec(d, .75 / m ** .8, .001)
                for m, g in zip(MEMBRANE[:7], (1, .6, .45, .3, .3, .2, .15)))
        y += .5 * bp(white(N(d), r), 250, 3200) * dec(d, .07) * 2.2 + .3 * hp(white(N(d), r), 3000) * dec(d, .015)
        y = np.tanh(1.5 * y)
    elif kind == 'snare':
        d = .34
        y = .8 * np.sin(2 * np.pi * phase(196 + 85 * np.exp(-T(d) / .012), N(d))) * dec(d, .13) + .4 * np.sin(2 * np.pi * 392 * T(d)) * dec(d, .09)
        y += eq(hp(white(N(d), r), 900), ('pk', 4200, .8, 5)) * (dec(d, .24) + .8 * dec(d, .04)) * 1.5
        y = np.tanh(1.7 * y)
    elif kind == 'snarebig':
        d = .8
        y = np.pad(drum('snare', k), (0, N(d) - N(.34))) + .7 * np.sin(2 * np.pi * phase(120 + 60 * np.exp(-T(d) / .02), N(d))) * dec(d, .3)
        y += .6 * bp(white(N(d), r), 600, 7000) * dec(d, .6)
        y = np.tanh(1.5 * y)
    elif kind == 'clap':
        d = .3
        e = sum(np.where(T(d) >= q, np.exp(-np.maximum(T(d) - q, 0) / w), 0) for q, w in ((0, .006), (.011, .006), (.022, .007), (.031, .055)))
        y = bp(white(N(d), r), 900, 7000) * e
    elif kind in ('hat', 'ohat', 'ride'):
        d = dict(hat=.09, ohat=.42, ride=1.1)[kind]
        fs = np.array([263, 400, 421, 474, 587, 845]) * (1.52 if kind != 'ride' else 1.2)
        y = sum(pulse(f, N(d), .5, r.random()) for f in fs) / 6
        y = hp(y, 6500 if kind != 'ride' else 4200) * 1.6 + .5 * hp(white(N(d), r), 8000)
        y *= dec(d, dict(hat=.06, ohat=.4, ride=1.)[kind], .0004)
    elif kind == 'shaker':
        d = .11
        y = bp(white(N(d), r), 4200, 12000) * pts(d, [(0, 0), (.018, 1), (.04, .35), (d, 0)])
    elif kind == 'rim':
        d = .09
        y = modal(d, [820, 1710, 2480, 3900], .06, r, .4, -2) + .3 * hp(white(N(d), r), 3000) * dec(d, .01)
    elif kind == 'crash':
        d = 2.8
        y = modal(d, np.sort(r.uniform(320, 11500, 90)), 3.2, r, .28, 0) * 2
        y = hp(y, 420) + .55 * hp(white(N(d), r), 3800) * (dec(d, 1.9) + .8 * dec(d, .2))
        y *= np.minimum(1, (d - T(d)) / .6)
    elif kind == 'swell':
        d = 2.5
        y = (hp(drum('crash', k)[:N(d)][::-1].copy(), 500)) * (T(d) / d) ** 1.5
        y *= np.minimum(1, (d - T(d)) / .02)
    elif kind == 'tom':
        d = .5
        f = [98, 110, 147, 196][k % 4]
        y = np.sin(2 * np.pi * phase(f * (1 + .5 * np.exp(-T(d) / .025)), N(d))) * dec(d, .4, .001) + .3 * bp(white(N(d), r), 400, 4000) * dec(d, .04)
        y = np.tanh(1.6 * y)
    elif kind == 'metal':
        d = .7
        y = modal(d, plate(330, 26, r), .5, r, .4, -1) + .4 * hp(white(N(d), r), 2500) * dec(d, .04)
    elif kind == 'glitch':
        d = .1
        y = crush(white(N(d), r) * 2, 2500 + 900 * k, 2) * dec(d, .07) + .4 * pulse(220 * (1 + k), N(d), .25) * dec(d, .05)
    elif kind == 'tick':
        d = .04
        y = modal(d, [3100, 5200], .025, r) + .4 * hp(white(N(d), r), 5000) * dec(d, .006)
    return nz(y)


def kmeter(x, thr=-35):
    """gated k weighted loudness of a stereo buffer"""
    y = x if x.ndim == 2 else np.stack([x, x], 1)
    y = y[::1]
    y = eq(y, ('hs', 1700, .7, 4), ('hp', 40, .5, 0))
    h = N(.1)
    p = np.array([(y[i:i + 4 * h] ** 2).mean(0).sum() for i in range(0, len(y) - 4 * h, h)])
    g = p[p > p.max() * db(thr)]
    return 10 * np.log10(g.mean() + 1e-15) - .7


# ---------------------------------------------------------------- song
class Song:
    def __init__(self, bpm, bars, seed=1, loop=True, extra=0.):
        self.bpm, self.bars, self.loop = bpm, bars, loop
        self.beat = 60 / bpm
        self.n = int(round(bars * 4 * self.beat * SR)) + N(extra)
        self.b = {}
        self.r = np.random.default_rng(seed)
        self.kicks = []
        SEED[0] = seed * 5000

    def put(self, bus, x, beat, g=1., p=None, hum=.006):
        if bus not in self.b:
            self.b[bus] = np.zeros((self.n, 2))
        if p is not None and x.ndim == 1:
            x = pan(x, p)
        at = beat * self.beat + (self.r.uniform(0, 1) * hum if hum else 0)
        cadd(self.b[bus], x, at * SR, g)

    def hit(self, bus, kind, beat, g=1., p=0., k=None, hum=.004):
        if kind.startswith('kick') and g > .5:
            self.kicks.append(beat)
        self.put(bus, drum(kind, int(self.r.integers(4)) if k is None else k), beat, g * self.r.uniform(.92, 1.05), p, hum)

    def pattern(self, bus, kind, bar, s, g=1., p=0., k=None, swing=0.):
        """16 step string: digits are velocities"""
        L = len(s)
        for i, c in enumerate(s):
            if c not in '.- ':
                self.hit(bus, kind, bar * 4 + i * 4 / L + (swing * 4 / L if i % 2 else 0), g * int(c) / 9, p, k)

    def duck(self, depth=.5, rel=.16):
        g = np.zeros(self.n)
        e = np.exp(-T(rel * 4) / rel) * np.minimum(1, T(rel * 4) / .004)
        for b in set(np.round(self.kicks, 3)):
            i = int(b * self.beat * SR) % self.n
            idx = (i + np.arange(len(e))) % self.n
            g[idx] = np.maximum(g[idx], e)
        return 1 - depth * g

    def delay(self, x, beats, fb=.45, damp=3500, hpf=250):
        """tempo synced ping pong, closed form so it wraps"""
        tau = beats * self.beat
        m = x.mean(1)
        def H(f, odd):
            z = np.exp(-2j * np.pi * f * tau) / (1 + 1j * f / damp) * fb
            return z * (1 if not odd else z) / (1 - z * z) / (1 + (hpf / f) ** 2)
        return np.stack([cfilt(m, lambda f: H(f, False)), cfilt(m, lambda f: H(f, True))], 1) / fb

    def mix(self, plan, report=''):
        """plan: bus -> dict(l=loudness target, eq, rev, dly, duck, comp, sat, width)"""
        out = np.zeros((self.n, 2))
        send = np.zeros((self.n, 2))
        for name, p in plan.items():
            if name not in self.b:
                raise KeyError(name)
            x = self.b[name]
            if p.get('eq'): x = ceq(x, *p['eq'])
            if p.get('comp'): x = ctile(lambda a: comp(a, p['comp'][0] + 20 * np.log10(np.abs(x).max()), p['comp'][1], .006, .09), x)
            if p.get('sat'): x = sat(x / np.abs(x).max(), p['sat'], circ=True, os_=2)
            if 'width' in p:
                mid, sd = x.mean(1, keepdims=True), (x[:, :1] - x[:, 1:]) / 2 * p['width']
                x = mid + np.concatenate([sd, -sd], 1)
            if p.get('duck'): x = x * self.duck(p['duck'])[:, None]
            x = x * db(p['l'] - kmeter(x))
            if p.get('dly'): x = x + p['dly'][1] * self.delay(x, p['dly'][0], *p['dly'][2:])
            out += x
            send += x * p.get('rev', .15)
        w = cconv(send, ir('hall', 3, True))
        w = ceq(w, ('hp', 180, .7, 0), ('pk', 350, .8, -3))
        return out + w


TARGET = {40: -3, 63: 0, 125: 0, 250: -2.5, 500: -4, 1000: -6, 2000: -8.5, 4000: -11, 8000: -14.5, 14000: -18.5}


def octaves(x):
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X = (np.abs(np.fft.rfft(x, axis=0)) ** 2).sum(1)
    return np.array([10 * np.log10(X[(f > c / 1.414) & (f < c * 1.414)].sum() + 1e-9) for c in TARGET])


def match(stems, amount=.6, lim=5., dark=0.):
    """gentle tonal balance towards a reference slope, measured on the sum, same curve for all stems"""
    c = np.array(list(TARGET))
    e = np.array(list(TARGET.values())) + dark * np.log2(c / 250).clip(0) - octaves(sum(stems))
    e = np.clip((e - np.median(e)) * amount, -lim, lim)
    e = np.where(c >= 8000, np.maximum(e, 0), e)
    e = np.convolve(np.pad(e, 1, 'edge'), [.2, .6, .2], 'valid')
    print('   tone eq', dict(zip(c.tolist(), e.round(1).tolist())))
    H = lambda f: db(np.interp(np.log2(f), np.log2(c), e))
    return [cfilt(x, H) for x in stems]


def master(stems, target=-14., ceil=.84, tone=(), glue=(-14, 1.8), dark=0.):
    """glue compression and limiting decided on the sum, applied equally to every stem"""
    n = len(stems[0])
    stems = match(stems, dark=dark)
    tone = tone or (('hp', 28, .7, 0),)
    stems = [ceq(x, *tone) for x in stems]
    s = sum(stems)
    for it in range(3):
        g = db(target - kmeter(s))
        stems = [x * g for x in stems]
        s = s * g
        if it == 0:
            e = 20 * np.log10(follow(np.concatenate([s, s]), .015, .18)[n:] * 1.4 + 1e-6)
            c = db(-np.maximum(e - glue[0], 0) * (1 - 1 / glue[1]))
            stems = [x * c[:, None] for x in stems]
        else:
            stems = [np.tanh(x * .9) / .9 if len(stems) == 1 else x for x in stems]
        s = sum(stems)
        c = limit_gain(s, ceil, True)
        stems = [x * c[:, None] for x in stems]
        s = sum(stems)
    print(f'   master: loudness {kmeter(s):.1f}, peak {np.abs(s).max():.2f}, last gain reduction {20*np.log10(c.min()):.1f} dB', flush=True)
    return [x - x.mean(0) for x in stems]
