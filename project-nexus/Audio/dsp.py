"""Project Nexus audio: shared synthesis toolbox. Everything is generated, no samples."""
import os, subprocess, zlib
from functools import lru_cache
import numpy as np
from scipy import signal as ss
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', 'Unity', 'Assets', 'Nexus', 'Resources', 'Audio'))
CLIPS = {}   # name -> dict(fn, args, meta)


def clip(name, n=0, peak=-1.0, gain=0.8, kind='sfx', loop=False):
    """Register a generator. fn(r, v) returns mono (n,) or stereo (n,2)."""
    def deco(fn):
        names = [name] if not n else [f'{name}_{i + 1}' for i in range(n)]
        for i, nm in enumerate(names):
            CLIPS[nm] = dict(fn=fn, v=i, peak=peak, gain=gain, kind=kind, loop=loop, family=name if n else nm)
        return fn
    return deco


def rng(name):
    return np.random.default_rng(zlib.crc32(name.encode()))


def N(d):
    return int(round(d * SR))


def T(d):
    return np.arange(N(d)) / SR


def db(x):
    return 10 ** (x / 20)


def mtof(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


# ---------------------------------------------------------------- envelopes
def pts(d, p, curve='lin'):
    t = T(d)
    tt = [a for a, _ in p]
    vv = np.array([b for _, b in p], float)
    if curve == 'exp':
        return np.exp(np.interp(t, tt, np.log(np.maximum(vv, 1e-5))))
    y = np.interp(t, tt, vv)
    if curve == 'cos':
        k = np.clip(np.searchsorted(tt, t, 'right') - 1, 0, len(tt) - 2)
        a, b = np.array(tt)[k], np.array(tt)[k + 1]
        u = np.clip((t - a) / np.maximum(b - a, 1e-9), 0, 1)
        u = .5 - .5 * np.cos(np.pi * u)
        y = vv[k] + (vv[k + 1] - vv[k]) * u
    return y


def dec(d, t60, a=0.0005):
    t = T(d)
    e = np.exp(-6.91 * t / t60)
    if a > 0:
        e = e * (1 - np.exp(-t / (a / 3)))
    return e


def sweep(d, f0, f1, t60):
    """exponential glide f0 -> f1, reaching it (to -60 dB) after t60"""
    return f1 + (f0 - f1) * np.exp(-6.91 * T(d) / t60)


# ---------------------------------------------------------------- sources
def white(n, r):
    return r.standard_normal(n) * 0.33


def pnoise(n, shape, r, ch=1):
    """periodic noise of n samples whose magnitude follows shape(f). Seamless by construction."""
    f = np.fft.rfftfreq(n, 1 / SR)
    m = shape(np.maximum(f, 1e-3))
    m[0] = 0
    out = []
    for _ in range(ch):
        s = m * (r.standard_normal(len(f)) + 1j * r.standard_normal(len(f)))
        y = np.fft.irfft(s, n)
        out.append(y / (np.std(y) + 1e-12))
    return out[0] if ch == 1 else np.stack(out, 1)


def tilt(slope_db, lo=20, hi=18000, order=2):
    """spectral shape with slope in dB/oct, band limited"""
    def f_(f):
        return (f / 1000) ** (slope_db / 6.02) / np.sqrt(1 + (lo / f) ** (2 * order)) / np.sqrt(1 + (f / hi) ** (2 * order))
    return f_


def bandshape(fc, octs=.5):
    return lambda f: np.exp(-.5 * (np.log2(f / fc) / octs) ** 2)


def phase(f, n):
    f = np.broadcast_to(np.asarray(f, float), (n,))
    return np.cumsum(f) / SR


def sine(f, n, ph=0.):
    return np.sin(2 * np.pi * (phase(f, n) + ph))


def _blep(p, dt):
    y = 2 * p - 1
    t = p / dt
    y = y - np.where(p < dt, t + t - t * t - 1, 0)
    t = (p - 1) / dt
    return y - np.where(p > 1 - dt, t * t + t + t + 1, 0)


def saw(f, n, ph=0.):
    dt = np.maximum(np.broadcast_to(np.asarray(f, float), (n,)) / SR, 1e-7)
    return _blep((ph + np.cumsum(dt)) % 1, dt)


def pulse(f, n, w=.5, ph=0.):
    dt = np.maximum(np.broadcast_to(np.asarray(f, float), (n,)) / SR, 1e-7)
    p = ph + np.cumsum(dt)
    return .5 * (_blep(p % 1, dt) - _blep((p + w) % 1, dt))


def tri(f, n, ph=0.):
    p = (ph + phase(f, n)) % 1
    return 4 * np.abs(p - .5) - 1


def fm(fc, ratio, index, n, fb=0.):
    p = phase(fc, n)
    m = np.sin(2 * np.pi * p * ratio)
    if fb:
        m = np.sin(2 * np.pi * p * ratio + fb * m)
    return np.sin(2 * np.pi * p + index * m)


def wander(n, r, rate, depth=1.0, periodic=False):
    """smooth random control signal, about +-depth"""
    if periodic:
        k = max(2, int(round(n / SR * rate)))
        v = r.standard_normal(k)
        v = v - v.mean()
        y = np.interp(np.arange(n) / n * k, np.arange(-3, k + 4), np.concatenate([v[-3:], v, v[:4]]))
        w = max(3, int(SR / rate / 2))
        y = uniform_filter1d(y, min(w, n // 2), mode='wrap')
        return depth * y
    k = int(n / SR * rate) + 5
    v = r.standard_normal(k)
    x = np.arange(n) / SR * rate + 1
    i = x.astype(int)
    u = x - i
    u = u * u * (3 - 2 * u)
    return depth * (v[i] * (1 - u) + v[i + 1] * u) * .8


def friedlander(T_ms, d=.03, b=1.6):
    t = T(d) * 1000 / T_ms
    x = (1 - t) * np.exp(-b * t)
    x[0] *= .5
    return x


# ---------------------------------------------------------------- filters
def _f(x, sos):
    return ss.sosfilt(sos, x, axis=0)


def lp(x, f, o=2):
    return _f(x, ss.butter(o, min(f, SR * .49), 'low', fs=SR, output='sos'))


def hp(x, f, o=2):
    return _f(x, ss.butter(o, f, 'high', fs=SR, output='sos'))


def bp(x, a, b, o=2):
    return _f(x, ss.butter(o, [a, min(b, SR * .49)], 'band', fs=SR, output='sos'))


def rbj(kind, f, q=.707, g=0.):
    f = np.clip(np.asarray(f, float), 10, SR * .48)
    w = 2 * np.pi * f / SR
    c, s = np.cos(w), np.sin(w)
    al = s / (2 * np.asarray(q, float))
    A = 10 ** (np.asarray(g, float) / 40)
    one = np.ones_like(w)
    if kind == 'lp':
        b0, b1, b2, a0, a1, a2 = (1 - c) / 2, 1 - c, (1 - c) / 2, 1 + al, -2 * c, 1 - al
    elif kind == 'hp':
        b0, b1, b2, a0, a1, a2 = (1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + al, -2 * c, 1 - al
    elif kind == 'bp':
        b0, b1, b2, a0, a1, a2 = al, 0 * w, -al, 1 + al, -2 * c, 1 - al
    elif kind == 'pk':
        b0, b1, b2, a0, a1, a2 = 1 + al * A, -2 * c, 1 - al * A, 1 + al / A, -2 * c, 1 - al / A
    elif kind == 'ls':
        q_ = 2 * np.sqrt(A) * al
        b0, b1, b2 = A * ((A + 1) - (A - 1) * c + q_), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - q_)
        a0, a1, a2 = (A + 1) + (A - 1) * c + q_, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - q_
    elif kind == 'hs':
        q_ = 2 * np.sqrt(A) * al
        b0, b1, b2 = A * ((A + 1) + (A - 1) * c + q_), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - q_)
        a0, a1, a2 = (A + 1) - (A - 1) * c + q_, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - q_
    return np.stack([b0 / a0 * one, b1 / a0 * one, b2 / a0 * one, one, a1 / a0 * one, a2 / a0 * one], -1)


def eq(x, *bands):
    """eq(x, ('pk', f, q, dB), ('ls', f, q, dB)...)"""
    for k, f, q, g in bands:
        x = _f(x, rbj(k, f, q, g)[None])
    return x


def tvf(x, fc, q=.707, kind='lp', block=64, passes=1):
    """time varying biquad, coefficients refreshed every block"""
    n = len(x)
    ix = np.minimum(np.arange(0, n, block) + block // 2, n - 1)
    fc = np.broadcast_to(np.asarray(fc, float), (n,))[ix]
    qq = np.broadcast_to(np.asarray(q, float), (n,))[ix]
    s = rbj(kind, fc, qq)
    for _ in range(passes):
        zi = np.zeros((2,) + x.shape[1:])
        y = np.empty_like(x, dtype=float)
        for j in range(len(ix)):
            a = j * block
            y[a:a + block], zi = ss.lfilter(s[j, :3], s[j, 3:], x[a:a + block], axis=0, zi=zi)
        x = y
    return x


def cfilt(x, H):
    """circular filter: H(f) complex or magnitude response. Keeps loops seamless."""
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    h = H(np.maximum(f, 1e-3))
    X = np.fft.rfft(x, axis=0)
    return np.fft.irfft(X * (h if x.ndim == 1 else h[:, None]), n, axis=0)


def csos(x, sos):
    return cfilt(x, lambda f: ss.sosfreqz(sos, f, fs=SR)[1])


def clp(x, f, o=2): return csos(x, ss.butter(o, f, 'low', fs=SR, output='sos'))
def chp(x, f, o=2): return csos(x, ss.butter(o, f, 'high', fs=SR, output='sos'))
def cbp(x, a, b, o=2): return csos(x, ss.butter(o, [a, b], 'band', fs=SR, output='sos'))


def ceq(x, *bands):
    return csos(x, np.concatenate([rbj(k, f, q, g)[None] for k, f, q, g in bands]))


def ctile(fn, x, *mod):
    """run a causal process over two periods and keep the second one"""
    t = lambda a: np.concatenate([a, a]) if isinstance(a, np.ndarray) else a
    return fn(t(x), *[t(m) for m in mod])[len(x):]


def cconv(x, h):
    """circular convolution (reverb tails wrap around the loop point)"""
    n = len(x)
    if h.ndim > x.ndim:
        x = np.stack([x] * 2, 1)
    if x.ndim > h.ndim:
        h = np.stack([h] * 2, 1)
    m = -(-len(h) // n) * n
    hh = np.pad(h, ((0, m - len(h)),) + ((0, 0),) * (h.ndim - 1)).reshape((-1, n) + h.shape[1:]).sum(0)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(hh, axis=0), n, axis=0)


# ---------------------------------------------------------------- shaping
def sat(x, drive=2., asym=0., circ=False, os_=4):
    n = len(x)
    y = ss.resample(x, n * os_, axis=0) if circ else ss.resample_poly(x, os_, 1, axis=0)
    y = np.tanh(drive * y + asym) - np.tanh(asym)
    y = y / np.tanh(drive)
    y = ss.resample(y, n, axis=0) if circ else ss.resample_poly(y, 1, os_, axis=0)[:n]
    return y


def fold(x, g):
    return np.sin(np.pi / 2 * g * x)


def crush(x, rate, bits=5):
    """sample and hold (rate may be an array) plus quantisation"""
    p = np.floor(phase(rate, len(x)) + 1e-9)
    first = np.concatenate([[True], np.diff(p) > 0])
    idx = np.maximum.accumulate(np.where(first, np.arange(len(x)), 0))
    q = 2 ** (bits - 1)
    return np.round(x[idx] * q) / q


def follow(x, att=.002, rel=.08):
    a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    f1 = ss.lfilter([1 - np.exp(-1 / (att * SR))], [1, -np.exp(-1 / (att * SR))], a)
    f2 = ss.lfilter([1 - np.exp(-1 / (rel * SR))], [1, -np.exp(-1 / (rel * SR))], a)
    return np.maximum(f1, f2)


def comp(x, thr=-18, ratio=3, att=.004, rel=.1, makeup=0.):
    e = 20 * np.log10(follow(x, att, rel) * 1.4 + 1e-6)
    g = db(-np.maximum(e - thr, 0) * (1 - 1 / ratio) + makeup)
    return x * (g if x.ndim == 1 else g[:, None])


def limit_gain(x, ceil=.89, circ=False):
    a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    g = np.minimum(1, ceil / np.maximum(a, 1e-9))
    mode = 'wrap' if circ else 'nearest'
    out = np.ones_like(g)
    for w in (N(.003) | 1, N(.06) | 1):
        out = np.minimum(out, uniform_filter1d(minimum_filter1d(g, w, mode=mode), w, mode=mode))
    return out


def limit(x, ceil=.89, circ=False):
    g = limit_gain(x, ceil, circ)
    return x * (g if x.ndim == 1 else g[:, None])


# ---------------------------------------------------------------- resonant bodies
MEMBRANE = [1, 1.594, 2.136, 2.296, 2.653, 2.918, 3.156, 3.5, 3.6, 4.06]
BAR = [1, 2.756, 5.404, 8.933, 13.345, 18.64]
BELL = [.5, 1, 1.19, 1.5, 2, 2.51, 2.66, 3.01, 4.17, 5.43, 6.8]
GLASS = [1, 2.32, 4.25, 6.63, 9.38, 12.2]


def plate(f0, k, r, aspect=.72, jit=.02):
    """stiff plate mode frequencies"""
    m = np.array([(a * a + (b * aspect) ** 2) for a in range(1, 9) for b in range(1, 9)])
    m = np.sort(m / m.min())[:k]
    return f0 * m * (1 + jit * r.standard_normal(len(m)))


def modal(d, freqs, t60, r, damp=.6, tiltdb=-3., amps=None):
    """sum of damped sines. t60 is the ring of the lowest mode, higher modes die faster (damp)."""
    t = T(d)
    y = np.zeros(len(t))
    f0 = min(freqs)
    for i, f in enumerate(freqs):
        if f > 17000:
            continue
        tt = t60 * (f0 / f) ** damp
        a = (f / f0) ** (tiltdb / 6.02) * (r.uniform(.5, 1.1) if amps is None else amps[i])
        m = min(len(t), int(tt * 1.3 * SR) + 1)
        y[:m] += a * np.sin(2 * np.pi * f * t[:m] + r.uniform(0, .6)) * np.exp(-6.91 * t[:m] / tt)
    return y / (np.max(np.abs(y)) + 1e-9)


def hit(d, freqs, t60, r, hard=6000, click=.4, damp=.6, tiltdb=-3.):
    """struck object: modal body plus a filtered contact transient"""
    y = lp(modal(d, freqs, t60, r, damp, tiltdb), hard)
    c = white(N(d), r) * dec(d, .012, .0002)
    c = bp(c, hard * .25, min(hard * 1.6, 19000))
    y = y + click * c / (np.max(np.abs(c)) + 1e-9)
    return y / (np.max(np.abs(y)) + 1e-9)


def formants(x, fs):
    """parallel vowels: [(f, q, gain)], f may be arrays"""
    y = 0
    for f, q, g in fs:
        y = y + g * (tvf(x, f, q, 'bp') if np.ndim(f) else _f(x, rbj('bp', f, q)[None]))
    return y


# ---------------------------------------------------------------- mixing
def add(buf, x, at=0., g=1.):
    i = N(at)
    if i >= len(buf):
        return buf
    m = min(len(x), len(buf) - i)
    if buf.ndim == 2 and x.ndim == 1:
        x = np.stack([x, x], 1)
    buf[i:i + m] += g * x[:m]
    return buf


def cadd(buf, x, at_samples, g=1.):
    """add with wrap around"""
    n = len(buf)
    if buf.ndim == 2 and x.ndim == 1:
        x = np.stack([x, x], 1)
    i = int(round(at_samples)) % n
    k = 0
    while k < len(x):
        m = min(len(x) - k, n - i)
        buf[i:i + m] += g * x[k:k + m]
        k += m
        i = 0
    return buf


def pan(x, p):
    a = (np.asarray(p) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2


def widen(x, r, ms=14):
    """mono to decorrelated stereo with short velvet noise tails"""
    L = N(ms / 1000)
    out = []
    for _ in range(2):
        h = np.zeros(L)
        h[0] = 1
        k = r.integers(20, L, 10)
        h[k] += r.choice([-1, 1], 10) * .32 * np.exp(-k / L * 2)
        out.append(ss.fftconvolve(x, h)[:len(x)])
    return np.stack(out, 1) * .85


def nz(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def scatter(d, times, fn, r):
    buf = np.zeros(N(d))
    for t in times:
        add(buf, fn(r, t), t)
    return buf


def rate_times(d, rate, r):
    """poisson times, rate(t) in events per second"""
    t, out = 0., []
    while t < d:
        k = max(rate(t) if callable(rate) else rate, .2)
        t += r.exponential(1 / k)
        if t < d:
            out.append(t)
    return out


# ---------------------------------------------------------------- spaces
@lru_cache(None)
def ir(kind, seed=1, stereo=False):
    P = dict(  # length, t60 low, t60 high, brightness, early taps (n, from, to), tap gain, diffuse gain, onset
        street=(2.2, 1.7, .45, 5200, (9, .03, .38), .62, .8, .02),
        plaza=(3.6, 2.9, .7, 4200, (12, .05, .7), .6, .85, .04),
        room=(.6, .4, .22, 7000, (8, .004, .035), .8, .7, .003),
        shell=(.28, .16, .1, 7500, (7, .001, .012), 1.0, .6, .001),
        hall=(3.4, 2.7, 1.3, 7500, (10, .015, .09), .5, 1.0, .018),
        huge=(6., 5.2, 1.5, 5000, (8, .03, .2), .4, 1.0, .03),
        plate=(2., 1.7, 1.2, 11000, (4, .002, .01), .2, 1.0, .001),
    )[kind]
    L, lo, hi, br, (k, a, b), tg, dg, on = P
    out = []
    for ch in range(2 if stereo else 1):
        r = np.random.default_rng(1000 + seed * 7 + ch)
        rt = np.random.default_rng(500 + seed)   # shared tap pattern
        n = N(L)
        t = np.arange(n) / SR
        y = np.zeros(n)
        edges = [40, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]
        for i in range(len(edges) - 1):
            u = i / (len(edges) - 2)
            t60 = lo * (hi / lo) ** u
            z = bp(r.standard_normal(n), edges[i], edges[i + 1])
            fc = np.sqrt(edges[i] * edges[i + 1])
            y += z * np.exp(-6.91 * t / t60) / np.sqrt(1 + (fc / br) ** 4) * (1 if fc > 200 else .7)
        y *= 1 - np.exp(-t / on)
        y *= dg / np.sqrt(np.sum(y ** 2))
        for j in range(k):
            tt = a * (b / a) ** ((j + rt.uniform(0, .8)) / k) * (1 + .03 * ch * rt.uniform(-1, 1))
            m = N(.002 + .045 * tt / .4)
            s = r.standard_normal(m) * np.exp(-np.arange(m) / m * 4)
            s = lp(np.pad(s, (0, 200)), max(900, br * (1 - .8 * j / k)), 1)
            s *= tg * .5 * (1 - .65 * j / k) * rt.uniform(.6, 1.2) / np.sqrt(np.sum(s ** 2))
            add(y, s, tt)
        out.append(y / np.sqrt(np.sum(y ** 2)))
    return out[0] if not stereo else np.stack(out, 1)


def rev(x, kind='street', wet=.4, seed=1, dry=1., tail=None):
    """convolution reverb. wet is relative to the energy of the dry signal"""
    h = ir(kind, seed, x.ndim == 2)
    if x.ndim == 1:
        w = ss.fftconvolve(x, h)
    else:
        w = ss.fftconvolve(x, h, axes=0)
    if tail is not None:
        w = w[:len(x) + N(tail)]
    y = wet * w
    y[:len(x)] += dry * x
    return y


def crev(x, kind='hall', wet=.3, seed=1, dry=1.):
    h = ir(kind, seed, True)
    w = cconv(x, h)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    return dry * x + wet * w


# ---------------------------------------------------------------- finishing
def finish(x, peak=-1., loop=False, trim=-64.):
    x = np.asarray(x, float)
    if loop:
        x = x - x.mean(0)
        return x * db(peak) / np.max(np.abs(x))
    x = hp(x, 18, 2)
    a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    a = uniform_filter1d(a, 441)
    k = np.nonzero(a > a.max() * db(trim))[0]
    x = x[:min(len(x), k[-1] + 1)].copy()
    n = len(x)
    f = min(N(.12), n // 5)
    w = np.ones(n)
    w[-f:] = .5 + .5 * np.cos(np.pi * np.arange(f) / f)
    w[:12] = np.arange(12) / 12
    x = x * (w if x.ndim == 1 else w[:, None])
    return x * db(peak) / np.max(np.abs(x))


def loud(m):
    """loudest 100 ms, k weighted"""
    m = m if m.ndim == 1 else m.mean(1)
    y = eq(np.pad(m, (0, 4410)), ('hs', 1700, .7, 4), ('hp', 40, .5, 0))
    p = np.convolve(y ** 2, np.ones(4410) / 4410)[::441]
    return 10 * np.log10(p.max() + 1e-12) - .7


def encode(path, x, q=5):
    ch = 1 if x.ndim == 1 else 2
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', 'pipe:0',
                    '-c:a', 'libvorbis', '-q:a', str(q), '-map_metadata', '-1', '-fflags', '+bitexact', path],
                   input=x.astype('<f4').tobytes(), check=True)


def decode(path, ch):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', str(ch), 'pipe:1'],
                       capture_output=True, check=True).stdout
    y = np.frombuffer(b, '<f4').astype(float)
    return y if ch == 1 else y.reshape(-1, 2)


def write(name, x):
    """encode, decode, and lower the level if the codec overshoots"""
    p = os.path.join(OUT, name + '.ogg')
    ch = 1 if x.ndim == 1 else 2
    for _ in range(4):
        encode(p, x)
        y = decode(p, ch)
        pk = np.max(np.abs(y))
        if pk <= .97:
            break
        x = x * (.955 / pk)
    return y
