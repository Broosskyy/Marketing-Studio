"""Kopfputz der Affen: Kopfhoerer, Brillen, Huete, Helm. Jedes Teil ein eigenes Abstandsfeld, damit die Kanten sauber bleiben.
Aufruf: python putz.py <ziel.bin>. Masse im Spiel: Augen bei (+-.05, 1.966, .272), Ohren bei (+-.15, 1.943, .125), Scheitel 2.19 mit Fell"""
import sys, os; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d + '/../form']
import numpy as np, sdf as A
from sdf import V, ln, su, sm, si, ell, kap, box, tor, rot, spg, fbm
KOPF = V(0, 1.91362, .11120); Cc = lambda h: [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
def scheibe(s, c, R, b, r):  # Zylinder mit Achse x, runde Kante
    q = s - V(*c); k = np.stack([np.hypot(q[..., 1], q[..., 2]) - R, np.abs(q[..., 0]) - b], -1) + r; return ln(np.maximum(k, 0)) + np.minimum(k.max(-1), 0) - r
def profil(p, L, d, z=1.18, mz=.118):  # Schale aus einem Linienzug (Radius, Hoehe), vorn und hinten laenger
    r = np.hypot(p[..., 0], (p[..., 2] - mz) / z); q = np.stack([r, p[..., 1]], -1); m = 9.
    for a, b in zip(L[:-1], L[1:]): a, b = V(*a), V(*b); e = b - a; t = np.clip(((q - a) @ e) / (e @ e), 0, 1); m = np.minimum(m, ln(q - a - t[..., None] * e))
    return m - d
H = {}
def teil(n, f, farbe, rauh=.6, metall=0., licht=0., h=.0035, ziel=(900, 220), kasten=((-.33, 1.80, -.22), (.33, 2.52, .47))): H.setdefault(n, []).append((f, Cc(farbe), rauh, metall, licht, h, ziel, kasten))
def phones(n, akzent, huelle='131316'):
    m = V(0, 2.022, .118); K = ((-.24, 1.86, .03), (.24, 2.24, .21)); wi = lambda p: np.hypot(p[..., 0], (p[..., 1] - m[1]) * .93)
    def band(p): r = wi(p); k = np.stack([np.abs(r - .187) - .0055, np.abs(p[..., 2] - m[2]) - .017], -1) + .005; return np.maximum(ln(np.maximum(k, 0)) + np.minimum(k.max(-1), 0) - .005, 2.01 - p[..., 1])
    def polster(p): r = wi(p); k = np.stack([np.abs(r - .174) - .010, np.abs(p[..., 2] - m[2]) - .020], -1) + .0095; return np.maximum(ln(np.maximum(k, 0)) + np.minimum(k.max(-1), 0) - .0095 + .0012 * np.sin(np.arctan2(p[..., 0], p[..., 1] - m[1]) * 42), 2.13 - p[..., 1])
    teil(n, band, huelle, .32, .2, ziel=(900, 160), kasten=K); teil(n, polster, '1d1c1e', .85, ziel=(700, 120), kasten=K)
    teil(n, lambda p: np.minimum(kap(spg(p), (.187, 2.03, .118), (.190, 1.965, .118), .0075), kap(spg(p), (.190, 1.985, .100), (.190, 1.985, .136), .007)), 'b9bcc2', .25, .9, ziel=(300, 80), kasten=K)
    def ohr(p): q = spg(p) - V(.160, 1.945, .120); return np.hypot(np.hypot(q[..., 1], q[..., 2] / .92) - .036, q[..., 0]) - .0205
    teil(n, ohr, '232124', .8, ziel=(900, 200), kasten=K); teil(n, lambda p: sm(.006, scheibe(spg(p), (.190, 1.945, .120), .056, .020, .010), scheibe(spg(p), (.212, 1.945, .120), .036, .006, .003)), huelle, .28, .15, ziel=(1100, 220), kasten=K)
    teil(n, lambda p: np.hypot(np.hypot(spg(p)[..., 1] - 1.945, spg(p)[..., 2] - .120) - .044, spg(p)[..., 0] - .2095) - .0032, akzent, .3, .0, .8, ziel=(500, 120), kasten=K); teil(n, lambda p: scheibe(spg(p), (.2065, 1.945, .120), .030, .003, .002), akzent, .4, .1, ziel=(300, 80), kasten=K)
def glas(p):  # Wanderer-Form: oben breit, um den Kopf gebogen
    s = spg(p); x = s[..., 0] - .058; y = s[..., 1] - 1.957; z = s[..., 2] - (.366 - 1.9 * s[..., 0] ** 2 + .12 * y); w = .047 + .10 * y - .0; return (np.abs(x / w) ** 2.8 + np.abs((y + .002) / .034) ** 2.8 + 1e-9) ** (1 / 2.8) * .038 - .038, z
def brille(n, rahmen, scheibe_='0a0a0e', hell=0.):
    K = ((-.19, 1.89, .06), (.19, 2.03, .39))
    def ra(p): d, z = glas(p); a = np.hypot(np.maximum(np.abs(d) - .0035, 0), np.maximum(np.abs(z) - .0035, 0)) - .0035; s = spg(p); return su(.006, a, kap(s, (0, 1.968, .366), (.018, 1.966, .366), .0042))
    teil(n, ra, rahmen, .25, h=.0028, ziel=(1500, 260), kasten=K); teil(n, lambda p: (lambda d, z: np.maximum(d, np.abs(z - .0005) - .0016))(*glas(p)), scheibe_, .05, .3, hell, h=.0026, ziel=(500, 90), kasten=K)
    teil(n, lambda p: np.minimum(kap(spg(p), (.108, 1.970, .344), (.158, 1.972, .15), .0052, .0045), kap(spg(p), (.158, 1.972, .15), (.158, 1.945, .085), .0045)), rahmen, .25, ziel=(360, 90), kasten=K)
def hut(n, L, farbe, dick=.0045, rauh=.9, **q): teil(n, lambda p: profil(p, L, dick) + .0016 * (fbm(p * 55, 2) - .5) * (rauh > .7), farbe, rauh, ziel=(2600, 420), **q)
phones('classic', 'e0262c'); phones('shades', 'ffb80a'); brille('shades', '141416')
hut('bucket', [(.255, 1.972), (.248, 1.975), (.172, 2.062), (.163, 2.075), (.146, 2.188), (.135, 2.200), (0, 2.206)], 'ffb80a'); teil('bucket', lambda p: np.maximum(profil(p, [(.1675, 2.078), (.1625, 2.112)], .0045), 0 * p[..., 0] - 1), 'e0262c', .8, ziel=(500, 120)); brille('bucket', 'b0131b')
hm = lambda p, d: ell(p, (0, 2.015, .115), (.166 + d, .196 + d, .206 + d)); un = lambda p: np.interp(p[..., 2], [-.1, .02, .09, .15, .20, .34], [1.915, 1.915, 1.975, 1.985, 2.035, 2.055]) - p[..., 1]
teil('tactic', lambda p: su(.004, np.maximum(np.maximum(hm(p, .014), -hm(p, .003)), un(p)), np.maximum(np.abs(hm(p, .014)) - .0035, np.abs(un(p)) - .006)), '4a5238', .78, ziel=(2600, 420)); teil('tactic', lambda p: box(spg(p), (.176, 2.030, .11), (.007, .011, .070), .003), '1a1b18', .6, ziel=(260, 60)); teil('tactic', lambda p: np.minimum(box(p, (0, 2.090, .322), (.024, .030, .012), .004, rot('x', -.35)), box(p, (0, 2.118, .345), (.020, .010, .030), .004)), '1a1b18', .5, ziel=(400, 90))
NR = rot('x', -.35); nr = lambda p: (spg(p) - V(.034, 2.132, .375)) @ NR
teil('tactic', lambda p: (lambda q: np.minimum(np.maximum(np.hypot(q[..., 0], q[..., 1]) - .025, np.abs(q[..., 2]) - .040), np.maximum(np.hypot(q[..., 0], q[..., 1]) - .029, np.abs(q[..., 2] - .030) - .010)))(nr(p)), '20221f', .42, .2, ziel=(900, 200)); teil('tactic', lambda p: (lambda q: np.maximum(np.hypot(q[..., 0], q[..., 1]) - .0225, np.abs(q[..., 2] - .0395) - .003))(nr(p)), '35ff6a', .1, 0, 1.6, ziel=(240, 60)); teil('tactic', lambda p: np.minimum(kap(spg(p), (.172, 1.99, .13), (.120, 1.81, .22), .0055), kap(spg(p), (.120, 1.81, .22), (0, 1.752, .27), .0055)), '2a2c24', .85, ziel=(500, 120), kasten=((-.2, 1.73, .1), (.2, 2.02, .32)))
hut('circus', [(.262, 2.082), (.250, 2.070), (.17, 2.058), (.163, 2.066), (.158, 2.20), (.176, 2.385), (.168, 2.392), (0, 2.394)], '16141a', .005, .5); teil('circus', lambda p: profil(p, [(.1655, 2.076), (.1625, 2.125)], .0045), 'c01a22', .45, ziel=(500, 120))
kp = lambda p, d: ell(p, (0, 2.030, .112), (.163 + d, .178 + d, .200 + d)); naht = lambda p: np.abs(np.sin(np.arctan2(p[..., 0], p[..., 2] - .112) * 3))
teil('storm', lambda p: np.maximum(np.maximum(kp(p, .006), -kp(p, -.002)), 2.045 - p[..., 1]) + .002 * np.exp(-(naht(p) / .03) ** 2), '203a6a', .88, ziel=(2200, 380)); teil('storm', lambda p: (lambda x, z: np.maximum(np.maximum(np.abs(p[..., 1] - 2.050 + 1.6 * x * x + .12 * (z - .30)) - .004, np.hypot(x / .150, (z - .27) / .195) * .15 - .15), .285 - z - .2 * np.abs(x)))(p[..., 0], p[..., 2]), '7fc4ff', .8, ziel=(700, 140), kasten=((-.2, 1.96, .2), (.2, 2.1, .5)))
go = lambda p, d: (np.abs(p[..., 0] / (.098 + d)) ** 4 + np.abs((p[..., 1] - 2.118) / (.030 + d)) ** 4 + 1e-9) ** .25 * .04 - .04; gz = lambda p: p[..., 2] - (.318 - 2.2 * p[..., 0] ** 2 - .35 * (p[..., 1] - 2.118))
teil('storm', lambda p: np.hypot(np.maximum(np.abs(go(p, 0)) - .005, 0), np.maximum(np.abs(gz(p)) - .013, 0)) - .004, '15171c', .4, ziel=(900, 180)); teil('storm', lambda p: np.maximum(go(p, 0), np.abs(gz(p) - .009) - .002), 'ff8a2a', .06, .5, .15, ziel=(300, 60)); teil('storm', lambda p: np.maximum(np.maximum(np.abs(kp(p, .010)) - .003, np.abs(p[..., 1] - 2.112 + .05 * (p[..., 2] - .2)) - .014), p[..., 2] - .300), '24262c', .9, ziel=(600, 120))
phones('white', '4fd0ff', 'e8e6e0'); brille('white', 'e0262c')
vi = lambda p, d: ell(p, (0, 1.97, .125), (.178 + d, .9, .252 + d)); teil('cyber', lambda p: np.maximum(np.maximum(np.maximum(vi(p, .006), -vi(p, -.004)), np.abs(p[..., 1] - 1.968) - .030 + .09 * np.clip(.25 - p[..., 2], 0, 1)), .10 - p[..., 2]), '101018', .2, .6, ziel=(1500, 300)); teil('cyber', lambda p: np.maximum(np.maximum(np.maximum(vi(p, .009), -vi(p, .002)), np.abs(p[..., 1] - 1.968) - .011), .20 - p[..., 2]), '18f0ff', .1, 0, 2.2, ziel=(600, 120)); teil('cyber', lambda p: np.minimum(scheibe(spg(p), (.176, 1.955, .120), .034, .012, .005), kap(p, (.186, 1.975, .10), (.200, 2.20, .02), .0045, .002)), '1c1c28', .3, .7, ziel=(700, 140)); teil('cyber', lambda p: np.hypot(np.hypot(spg(p)[..., 1] - 1.955, spg(p)[..., 2] - .120) - .024, spg(p)[..., 0] - .188) - .003, 'ff2a9a', .2, 0, 2., ziel=(400, 90))
phones('gold', 'f6efe4', 'c8920c'); brille('gold', 'd8a010')
def zacken(p):
    d = 9.; r = np.random.default_rng(4)
    for a, hoch, l in [(i / 9 * 2 * np.pi, .35, .15) for i in range(9)] + [(i / 6 * 2 * np.pi + .4, .85, .22) for i in range(6)] + [(0, 1.5, .27)]:
        n = V(np.sin(a) * np.cos(hoch), np.sin(hoch), np.cos(a) * np.cos(hoch) - .25); n /= ln(n); m = V(0, 2.03, .09); o = m + n * V(.11, .13, .13); e = o + n * l * r.uniform(.85, 1.15) + V(0, .07, -.03); mi = (o + e) / 2 + V(0, -.018, 0); d = su(.02, d, kap(p, o, mi, .050, .032), kap(p, mi, e, .032, .002))
    return np.maximum(d, -ell(p, (0, 1.99, .125), (.12, .15, .165)))
teil('super', zacken, 'e8c040', .55, 0, .2, h=.0045, ziel=(3200, 500), kasten=((-.36, 1.95, -.34), (.36, 2.56, .38)))
def main(ziel):
    aus = {}; kopf = dict(putz=sorted(H))
    for n, L in H.items():
        for st in (0, 1):
            X = [[], [], [], [], []]; o = 0
            for f, c, ra, me, li, h, zi, (lo, hi) in L:
                v, t = netze(f, lo, hi, h); (v, t), = A.blender(v, t, (zi[st],)) if len(t) > zi[st] else [(v, t)]; N = A.grad(f, v, .0015); X[0].append(v - KOPF); X[1].append(N); X[2].append(t + o); X[3].append(np.tile(np.array([*c, 1], np.float32), (len(v), 1))); X[4].append(np.tile(np.array([ra, me + 2 * round(li * 10)], np.float32), (len(v), 1))); o += len(v)
            for q, x in zip('vntcm', X): x = np.concatenate(x); aus[f'{n}{st}{q}'] = np.ascontiguousarray(x.astype(np.int32 if q == 't' else np.float32))
            print(n, st, o, len(aus[f'{n}{st}t']), flush=True)
    A.schreibe(ziel, kopf, aus); print(os.path.getsize(ziel) / 1e6, 'MB')
_n = {}
def netze(f, lo, hi, h):
    if id(f) not in _n: _n[id(f)] = A.netz(f, lo, hi, h)
    return _n[id(f)]
if __name__ == '__main__': main(sys.argv[1])
