"""Reusable sound building blocks: blasts, arcs, servos, clunks, debris, growls."""
from dsp import *


def blast(r, d=1.0, T_ms=1.0, bang=.03, sweepf=(12000, 900), body=(700, 120, .3), sub=(130, 42, .3, 1.), crack=.8, drive=2.6):
    """explosive discharge: pressure wave, gas burst, pushed low body, sub drop"""
    n = N(d)
    x = np.zeros(n)
    j = lambda: r.uniform(.94, 1.06)
    add(x, friedlander(T_ms * j()), 0, 1.5)
    add(x, -friedlander(T_ms * 1.6), .0012 * T_ms * j(), .5)
    g = white(n, r) * dec(d, bang * 4 * j(), .0003)
    g = tvf(g, sweep(d, sweepf[0] * j(), sweepf[1], bang * 5), .8)
    x += 2.5 * g
    c = hp(white(n, r) * dec(d, .014, .0001), 3200)
    x += crack * 1.7 * c
    b = tvf(white(n, r), sweep(d, body[0] * j(), body[1], body[2]), 1.1, 'lp', passes=2)
    x += 1.5 * nz(b * dec(d, body[2], .002))
    s = np.sin(2 * np.pi * phase(sweep(d, sub[0] * j(), sub[1], sub[2] * .5), n)) * dec(d, sub[2], .002)
    x += sub[3] * s
    x = eq(x, ('pk', 2300, .7, 3.5), ('hs', 6000, .7, 2.5))
    return sat(x * .6, drive, .12)


def clunk(r, f=900, t60=.09, d=.25, hard=6000, weight=.6, k=9):
    """small dense metal part locking"""
    y = hit(d, plate(f, k, r), t60, r, hard, .5, .5, -2)
    th = np.sin(2 * np.pi * phase(sweep(d, 190, 85, .05), N(d))) * dec(d, .07, .001)
    return nz(y + weight * th)


def ratchet(r, n=5, gap=.022, f=2200, d=None):
    d = d or n * gap + .1
    b = np.zeros(N(d))
    for i in range(n):
        add(b, clunk(r, f * r.uniform(.93, 1.08), .03, .06, 9000, .1, 6), i * gap * r.uniform(.95, 1.05), r.uniform(.6, 1))
    return b


def servo(r, d, f0, f1, shape=None, gear=11.3, rough=.25, bright=3500):
    """electric actuator: commutator buzz, gear mesh whine, bearing noise"""
    n = N(d)
    u = shape if shape is not None else pts(d, [(0, 0), (d * .22, 1), (d * .7, .92), (d, 0)], 'cos')
    f = (f0 + (f1 - f0) * u) * (1 + .006 * wander(n, r, 18))
    y = .5 * saw(f, n) + .35 * np.sin(2 * np.pi * phase(f * 2.01, n)) + .3 * fm(f * gear / 4, .25, 1.2, n)
    y *= 1 + rough * np.sin(2 * np.pi * phase(f / 6.5, n))
    nn = bp(white(n, r), 1800, 7500) * (.4 + .6 * np.abs(np.sin(np.pi * phase(f / 3, n))))
    y = tvf(y, bright * (.35 + .65 * u), 1.4) + .35 * nn
    y = eq(y, ('pk', 1250, 2.5, 6), ('pk', 2900, 4, 5), ('hp', 160, .7, 0))
    e = np.clip(u * 3, 0, 1) * np.minimum(1, np.minimum(T(d) / .012, (d - T(d)) / .02))
    return nz(sat(y * e * .6, 1.8))


def arc(d, r, rate=140, bright=5000, dens=None):
    """electrical arc: irregular discharge impulses ringing in ionised air"""
    n = N(d)
    y = np.zeros(n)
    t = 0.
    while t < d:
        k = rate if dens is None else rate * max(dens(t), .05)
        t += r.gamma(2.2, 1 / (2.2 * k))
        i = N(t)
        if i < n:
            y[i] += r.choice([-1, 1]) * r.pareto(2.5) + .3 * r.standard_normal()
    y = np.clip(y, -4, 4)
    z = bp(white(n, r), 2500, 14000) * np.minimum(follow(y, .0004, .004) * 9, 1.5)
    q = formants(y, [(bright * r.uniform(.25, .35), 3, 5), (bright * .7, 4, 5), (bright * 1.4, 3, 5), (320, 2, 7)])
    return nz(sat(q + .8 * z, 2.2))


def debris(r, d, rate0=60, tau=.35, f=(600, 5000), mat='stone', g=1.):
    """falling fragments, thinning out over time"""
    def grain(r, t):
        f0 = np.exp(r.uniform(np.log(f[0]), np.log(f[1])))
        a = r.uniform(.15, 1) ** 1.6 * np.exp(-t / (tau * 2.2))
        if mat == 'stone':
            dd = r.uniform(.02, .06)
            z = bp(white(N(dd), r), f0 * .6, f0 * 1.8) * dec(dd, dd * .9, .0004) * 3
            z = z + .5 * modal(dd, [f0, f0 * 1.71, f0 * 2.6], dd * .6, r)
        elif mat == 'metal':
            z = modal(.25, plate(f0, 7, r), r.uniform(.06, .22), r)
        elif mat == 'glass':
            z = modal(.3, [f0 * q for q in GLASS[:5]], r.uniform(.06, .3), r, .4, -1)
        else:   # voxel: tuned square crumbs
            dd = r.uniform(.02, .07)
            z = pulse(mtof(np.round(r.uniform(60, 96) / 3) * 3), N(dd), .25) * dec(dd, dd)
        return a * z
    return g * scatter(d, rate_times(d, lambda t: rate0 * np.exp(-t / tau), r), grain, r)


def whoosh(r, d, f0, f1, peak_at=.5, q=1.3, sharp=2.2, air=.35):
    """aerodynamic pass: a broadband vortex band that rises and falls with speed"""
    n = N(d)
    u = T(d) / d
    e = np.where(u < peak_at, (u / peak_at), (1 - u) / (1 - peak_at)) ** sharp
    f = f0 + (f1 - f0) * e
    x = white(n, r)
    y = tvf(x, f, q, 'bp') * 2.4 + .6 * tvf(x, f * 2.3, q * 1.4, 'bp') + air * hp(x, 5000) * e
    y += .9 * tvf(white(n, r), f * .35, 1., 'lp', passes=2)
    return nz(y * e * (1 + .15 * wander(n, r, 30)))


def growl(r, d, f, rough=.6, sub=.7, breath=.5, vowel=((420, 700, 380), (950, 1250, 800), (2500, 2700, 2200)), jit=.04):
    """animal voice: jittered glottal train with period doubling, moving formants and pulsed breath"""
    n = N(d)
    f = np.broadcast_to(f, (n,)) * (1 + jit * wander(n, r, 35) + jit * .7 * wander(n, r, 9))
    ph = phase(f, n)
    g = np.maximum(0, np.sin(2 * np.pi * ph)) ** 3 * (1 + rough * np.sign(np.sin(np.pi * ph)) * .5)
    g = g * (1 + .45 * wander(n, r, 60))
    g2 = np.maximum(0, np.sin(np.pi * ph + .6)) ** 5
    br = white(n, r) * (g * .9 + .15)
    src = np.diff(g + sub * g2, prepend=0) * 14 + breath * br
    u = np.linspace(0, 1, n)
    k = np.linspace(0, 1, len(vowel[0]))
    F = [np.interp(u, k, v) for v in vowel]
    y = formants(src, [(F[0], 3.2, 2.2), (F[1], 4.5, 1.5), (F[2], 5, .9), (F[0] * .42, 1.6, 1.6)]) + .15 * src
    return nz(sat(nz(y), 3.2, .15))


def thud(r, d=.4, f=(110, 45), t60=.25, noise=(500, .08), hard=1.):
    n = N(d)
    y = np.sin(2 * np.pi * phase(sweep(d, f[0], f[1], t60 * .5), n)) * dec(d, t60, .002)
    z = lp(white(n, r) * dec(d, noise[1], .001), noise[0], 2)
    return nz(sat(y + hard * .7 * nz(z), 1.8))
