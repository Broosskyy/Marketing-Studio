"""Baeume fuers Spiel: python3 baum.py <ordner> schreibt je Art ein Netz (nah und mittel). Einheitsbaum: Hoehe 1, Kronenradius 1.
Format: Anzahl Ecken, Anzahl Indizes, dann Ort(3f) Normale(3f) UV(2f) Farbe(4 Byte: Schatten, Schwingen, Kartenebene, Rinde) und Indizes(u32)"""
import numpy as np, sys, struct, math
class Netz:
    def __init__(s): s.P, s.N, s.U, s.C, s.I = [], [], [], [], []
    def dazu(s, P, N, U, C, I): b = sum(map(len, s.P)); s.P.append(np.asarray(P, float)); s.N.append(np.asarray(N, float)); s.U.append(np.asarray(U, float)); s.C.append(np.asarray(C, float)); s.I.append(np.asarray(I, int) + b)
    def raus(s, f):
        P, N, U, C, I = (np.concatenate(q) for q in (s.P, s.N, s.U, s.C, s.I)); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
        with open(f, 'wb') as o: o.write(struct.pack('<II', len(P), len(I))); [o.write(q) for q in (P.astype('<f4').tobytes(), N.astype('<f4').tobytes(), U.astype('<f4').tobytes(), np.clip(C * 255 + .5, 0, 255).astype('u1').tobytes(), I.astype('<u4').tobytes())]
        print(f.split('/')[-1], len(P), 'Ecken', len(I) // 3, 'Dreiecke')
norm = lambda v: v / (np.linalg.norm(v) + 1e-9)
def rohr(n, W, R, k, umf=2.0):  # Ast entlang der Punkte W mit Radien R
    W, R = np.array(W), np.array(R); P, N, U, C = [], [], [], []; l = 0; T = norm(W[1] - W[0]); A = norm(np.cross(T, [.3, .1, 1.] if abs(T[1]) > .5 else [0., 1., 0.]))
    for i, w in enumerate(W):
        T = norm(W[min(i + 1, len(W) - 1)] - W[max(i - 1, 0)]); A = norm(A - T * A.dot(T)); B = np.cross(T, A); l += np.linalg.norm(w - W[i - 1]) if i else 0
        for j in range(k + 1): a = j / k * 2 * math.pi; d = A * math.cos(a) + B * math.sin(a); P.append(w + d * R[i]); N.append(d); U.append((j / k * umf, l * 1.0)); C.append((.75, min(1, max(0, w[1] - 3) / 14), 0, 1))
    I = []; [I.extend((i * (k + 1) + j, (i + 1) * (k + 1) + j, i * (k + 1) + j + 1, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1)) for i in range(len(W) - 1) for j in range(k)]; n.dazu(P, N, U, C, I)
def karte(n, fuss, hoch, quer, gr, eb, mitte, form, kn=.16):  # Zweigkarte, in der Mitte geknickt; Normale zeigt aus der Krone heraus
    hoch = norm(hoch); quer = norm(quer - hoch * quer.dot(hoch)); z = np.cross(quer, hoch); P, N, U, C = [], [], [], []
    for y in (0, 1):
        for x in (-1, 0, 1): p = fuss + hoch * gr * y + quer * gr * .5 * x - z * gr * kn * abs(x); P.append(p); d = (p - mitte) / form; N.append(norm(norm(d) + z * .25 * np.sign(z.dot(d)) + np.array([0, .25, 0]))); r = min(1, np.linalg.norm(d)); U.append(((x + 1) / 2, 1 - y)); C.append((.34 + .66 * r ** 1.6 * (.75 + .25 * min(1, max(0, d[1] + .6))), .25 + .75 * r, (eb + .5) / 8, 0))
    n.dazu(P, N, U, C, [0, 3, 1, 1, 3, 4, 1, 4, 2, 2, 4, 5])
def biege(p, d, l, n, rng, wild, auf):  # Wuchslinie: etwas krumm, strebt nach oben (auf > 0) oder haengt
    W = [p]; d = norm(d)
    for _ in range(n): d = norm(d + rng.normal(0, wild, 3) + np.array([0, auf, 0])); W.append(W[-1] + d * l / n)
    return W, d
def laub(saat, nah=True, karg=False):  # 12 m hoch gebaut, Krone 4,1 m Radius
    rng = np.random.default_rng(saat); n = Netz(); H = 12.; M = np.array([0, 7.3, 0]); F = np.array([4.1, 4.6, 4.1]); St, _ = biege(np.zeros(3), np.array([rng.normal(0, .04), 1, rng.normal(0, .04)]), 9.6, 9, rng, .055, .06); St = [St[0] - [0, .3, 0]] + St[1:]
    R = [.30, .215, .19, .175, .155, .13, .105, .08, .05, .02]; rohr(n, St if nah else St[::3], R if nah else R[::3], 12 if nah else 5)
    ziele = []; at = lambda h: (lambda i, f: np.array(St[i]) * (1 - f) + np.array(St[i + 1]) * f)(min(8, int(h / 9.6 * 9)), h / 9.6 * 9 - min(8, int(h / 9.6 * 9))); na = 17
    for i in range(na):
        h = 2.9 + 6.2 * (i / (na - 1)) ** .9; a = i * 2.39996 + rng.normal(0, .25); p = at(h); st = .25 + 1.0 * i / na; d = np.array([math.cos(a), st, math.sin(a)]); ziel = max(.9, F[0] * math.sqrt(max(.06, 1 - ((h + .9 - M[1]) / F[1]) ** 2)) * rng.uniform(.78, 1.0)); W, dd = biege(p, d, ziel, 5, rng, .11, .05)
        r0 = .085 * (1 - .55 * i / na); (nah or i % 3 == 0 and not karg) and rohr(n, W if nah else W[::5], np.linspace(r0, .014, 6) if nah else [r0, .02], 6 if nah else 3)
        for j in range(5):
            k = 1 + j * .8; q = W[int(k)] * (1 - k % 1) + W[min(5, int(k) + 1)] * (k % 1); s = -1 if j % 2 else 1; e = norm(W[-1] - W[0]); sd = norm(np.cross(e, [0, 1, 0])) * s; dd2 = norm(e * .7 + sd * rng.uniform(.6, 1.1) + np.array([0, rng.uniform(-.1, .55), 0])); W2, d3 = biege(q, dd2, rng.uniform(.8, 1.35) * (1.15 - .1 * j), 3, rng, .16, .03); nah and rohr(n, W2, [.028, .02, .013, .006], 3); ziele += [(W2[2], d3), (W2[3], d3)] if nah else [(W2[2], d3)]
        ziele += [(W[-1], dd), (W[-2], norm(dd + rng.normal(0, .5, 3)))]
    if karg: ziele = ziele[::3]
    for p, d in ziele:
        g = rng.uniform(1.15, 1.6) if nah else rng.uniform(2.9, 3.5) if karg else rng.uniform(2.0, 2.5); m = 3 if nah else 1 if karg else 2
        for c in range(m): dv = norm(d * .55 + norm((p - M) / F) * .5 + rng.normal(0, .33, 3) + np.array([0, .1, 0])); qv = norm(np.cross(dv, [0, 1, 0]) + rng.normal(0, .45, 3)); karte(n, p - dv * g * .38, dv, qv, g, rng.integers(0, 4), M, F)
    return n, H, 4.1
def fichte(saat, nah=True, karg=False):  # 14 m, Quirle mit haengenden Aesten
    rng = np.random.default_rng(saat); n = Netz(); H = 14.; rohr(n, [[0, -.3, 0], [0, 4, 0], [.05, 9, 0], [0, 13.6, 0]], [.24, .18, .10, .012], 10 if nah else 4); M = np.array([0, 4.5, 0]); F = np.array([3., 9.5, 3.]); q = 21 if nah else 7 if karg else 10
    for i in range(q):
        h = 1.3 + 12.1 * (i / (q - 1)) ** .92; L = 3.0 * (1 - (h - .6) / 14.) ** .82 + .25; m = (7 if nah else 4 if karg else 5) if i < q - 4 else 4
        for j in range(m):
            a = j / m * 2 * math.pi + i * 1.9 + rng.normal(0, .14); l = L * rng.uniform(.85, 1.1); d = np.array([math.cos(a), -.22 + .5 * i / q, math.sin(a)]); p = np.array([0, h + rng.normal(0, .1), 0]); qv = np.array([-math.sin(a), rng.normal(0, .22), math.cos(a)]); karte(n, p, d, qv, l * 1.05, 4 + rng.integers(0, 2), M, F, .10)
            if nah and l > 1.0: karte(n, p + norm(d) * l * .3 + [0, -.05, 0], d + [0, .12, 0], qv + rng.normal(0, .35, 3), l * .75, 4 + rng.integers(0, 2), M, F, .1)
    n and karte(n, np.array([0, 12.7, 0]), np.array([0, 1., 0]), np.array([1., 0, 0]), 1.4, 4, M, F, .05); return n, H, 3.0
def busch(saat, nah=True, karg=False):  # 2 m
    rng = np.random.default_rng(saat); n = Netz(); M = np.array([0, .7, 0]); F = np.array([1.05, 1.2, 1.05]); z = 46 if nah else 14
    for i in range(z): y = 1 - (i + .4) / z * 1.15; r = math.sqrt(max(0, 1 - y * y)); a = i * 2.39996; d = np.array([math.cos(a) * r, y + .2, math.sin(a) * r]); g = rng.uniform(.85, 1.15) * (1 if nah else 1.5); p = M + np.array([d[0] * .55, d[1] * .5, d[2] * .55]); karte(n, p - norm(d) * g * .35, norm(d + rng.normal(0, .3, 3) + [0, .3, 0]), np.cross(d, [0, 1, 0]) + rng.normal(0, .4, 3), g, rng.integers(0, 4), M, F)
    return n, 2., 1.05
if __name__ == '__main__':
    z = sys.argv[1] + '/'
    for name, f, saat in (('laub0', laub, 2), ('laub1', laub, 9), ('fichte', fichte, 4), ('busch', busch, 6)):
        for nah, karg, kurz in ((True, False, ''), (False, False, '_m'), (False, True, '_k')):
            if name == 'laub1' and not nah: continue
            n, H, R = f(saat, nah, karg); n.P = [p / [R, H, R] for p in n.P]; n.raus(z + f"{name}{kurz}.bin")
