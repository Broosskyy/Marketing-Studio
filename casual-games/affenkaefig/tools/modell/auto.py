"""Autos ohne echte Vorbilder: Karosserie als Volumen aus Seiten-, Front- und Draufsicht, Scheiben, Fugen, Lichter und Radkaesten werden herausgeschnitten.
python3 auto.py <zwischenordner> [typen ...], danach godot --headless --path godot -s tools/autobacken.gd -- <zwischenordner>   braucht numpy, scipy, manifold3d. Masse in Metern, x rechts, y oben, Nase nach +z"""
import sys, os, gzip, struct, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.interpolate import PchipInterpolator as Pch
from manifold3d import Manifold as M, CrossSection as C, Mesh, JoinType, OpType
LACK, KUNST, GUMMI, CHROM, GLAS, REFLEKTOR, ROT, ORANGE, SCHILD, INNEN, FUGE, LACK2, LICHT, ROTLICHT, KLAR, GLANZ, FELGE, BLAU = range(18)
def smax(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h * h * k * .25
def kurve(P): P = sorted(P); f = Pch([p[0] for p in P], [p[1] for p in P], extrapolate=False); lo, hi = P[0], P[-1]; return lambda t: np.where(t <= lo[0], lo[1], np.where(t >= hi[0], hi[1], np.nan_to_num(f(np.clip(t, lo[0], hi[0])))))
def poly(P, r=0.0, n=20):  # Vieleck mit runden Ecken
    c = C([np.array(P, float)]); c = c if c.area() > 0 else C([np.array(P[::-1], float)])
    return rund(c, r, n)
def rund(c, r, n=20): return c if r <= 0 else c.offset(-r, JoinType.Round, 2, n).offset(2 * r, JoinType.Round, 2, n).offset(-r, JoinType.Round, 2, n)
def innen(c, d): return c.offset(-d, JoinType.Round, 2, 20)
def ring(c, b): return c - innen(c, b)
def linie(P, b): return sum((C.hull_points([[a[0] - b / 2, a[1]], [a[0] + b / 2, a[1]], [a[0], a[1] - b / 2], [a[0], a[1] + b / 2], [e[0] - b / 2, e[1]], [e[0] + b / 2, e[1]], [e[0], e[1] - b / 2], [e[0], e[1] + b / 2]]) for a, e in zip(P, P[1:])), C())
def quer(c, a, b): return M.extrude(c, b - a).transform([[0, 0, 1, a], [0, 1, 0, 0], [1, 0, 0, 0]])       # Umriss (z, y), laeuft von x=a bis b
def laengs(c, a, b): return M.extrude(c, b - a).translate((0, 0, a))                                       # Umriss (x, y), laeuft in z
def hoch(c, a, b): return M.extrude(c, b - a).transform([[1, 0, 0, 0], [0, 0, 1, a], [0, 1, 0, 0]])        # Umriss (x, z), laeuft in y
def beide(m): return m + m.mirror((1, 0, 0))
def quader(gr, p, r=0.0, n=12):
    if r <= 0: return M.cube(gr, True).translate(p)
    s = M.sphere(r, n); return M.batch_hull([s.translate([(gr[i] / 2 - r) * v[i] for i in range(3)]) for v in np.ndindex(2, 2, 2) for v in [[q * 2 - 1 for q in v]]]).translate(p)
def dreh(P, n=40): return M.revolve(C([np.array(P, float)]) if C([np.array(P, float)]).area() > 0 else C([np.array(P[::-1], float)]), n).transform([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]])  # Profil (Radius, x) um die x-Achse
def rohr(a, b, r, n=10):
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); w = d / l; u = np.cross(w, [0, 1, 0] if abs(w[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(w, u)
    return M.cylinder(l, r, r, n).transform(np.column_stack([u, v, w, a]))
class Huelle:
    def __init__(s, f, lo, hi, n): s.f, s.lo, s.hi, s.n, s.C = f, np.array(lo, float), np.array(hi, float), n, {}
    def grad(s, p):
        e = 2e-3; g = np.stack([s.f(p + np.eye(3)[i] * e) - s.f(p - np.eye(3)[i] * e) for i in range(3)], -1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12)
    def __call__(s, d=0.0):
        if d in s.C: return s.C[d]
        V, F, idx = [], [], {}
        for a in range(3):
            b, c = (a + 1) % 3, (a + 2) % 3
            for e in (-1, 1):
                U = np.linspace(-1, 1, s.n[b] + 1); W = np.linspace(-1, 1, s.n[c] + 1); g = np.empty((len(U), len(W)), int)
                for i, u in enumerate(U):
                    for j, w in enumerate(W):
                        q = [0, 0, 0]; q[a], q[b], q[c] = e, u, w; k = tuple(round(t, 6) for t in q)
                        if k not in idx: idx[k] = len(V); V.append(q)
                        g[i, j] = idx[k]
                for i in range(len(U) - 1):
                    for j in range(len(W) - 1):
                        q = [g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]]; q = q if e > 0 else q[::-1]
                        F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if (i + j) % 2 else [[q[1], q[2], q[3]], [q[1], q[3], q[0]]]
        q = np.array(V, float); m, h = (s.lo + s.hi) / 2, (s.hi - s.lo) / 2; o = m + q * h * [.55, .25, .84]
        for _ in range(40): aus = s.f(o) > d - .05; o = np.where(aus[:, None], m + (o - m) * .92, o)  # Strahlen muessen innen beginnen
        r = m + q * h * 1.25 - o; lo = np.zeros(len(q)); hi = np.ones(len(q))
        for _ in range(26): t = (lo + hi) / 2; drin = s.f(o + r * t[:, None]) < d; lo = np.where(drin, t, lo); hi = np.where(drin, hi, t)
        m = M(Mesh(np.array(o + r * lo[:, None], np.float32), np.array(F, np.uint32))); assert m.volume() > 0, (m.status(), m.volume()); s.C[d] = m; return m
    def punkt(s, x, y, von):  # Oberflaeche laengs z
        a, b = 0.0, 3.0 * von
        for _ in range(30): t = (a + b) / 2; a, b = (t, b) if s.f(np.array([[x, y, t]]))[0] < 0 else (a, t)
        return a
class Bau:
    def __init__(s): s.art, s.teile, s.tol = {}, [], .0006
    def mat(s, m, stoff, f=None): m = m.as_original(); s.art[m.original_id()] = (stoff, f); return m
    def dazu(s, m, stoff=None, f=None): s.teile.append(m if stoff is None else s.mat(m, stoff, f))
    def netz(s):
        P, N, S = [], [], []
        for m in s.teile:
            if m.is_empty(): continue
            g = m.simplify(s.tol).to_mesh(); V = np.asarray(g.vert_properties)[:, :3].astype(float); T = np.asarray(g.tri_verts).astype(int); R = np.asarray(g.run_index) // 3
            for i, oid in enumerate(g.run_original_id):
                t = T[R[i]:R[i + 1]]
                if not len(t): continue
                stoff, f = s.art[int(oid)]; p = V[t]; fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); fl = np.linalg.norm(fn, axis=1); ok = fl > 1e-9; t, p, fn = t[ok], p[ok], fn[ok] / fl[ok, None]; fl = fl[ok]
                if not len(t): continue
                if f: n = f(p.reshape(-1, 3)).reshape(-1, 3, 3); q = np.einsum('ijk,ik->ij', n, fn); n = n * np.where(np.median(q) < 0, -1, 1); q = np.einsum('ijk,ik->ij', n, fn); n = np.where((q > .3)[..., None], n, fn[:, None])
                else:  # Flaechen bis 40 Grad glatt verbinden
                    n = np.zeros_like(p); _, key = np.unique(np.round(p.reshape(-1, 3), 5), axis=0, return_inverse=True); key = key.reshape(-1); o = np.argsort(key, kind='stable'); gr = np.split(o, np.flatnonzero(np.diff(key[o])) + 1); fi = np.repeat(np.arange(len(t)), 3); n = n.reshape(-1, 3)
                    for G in gr: a = fn[fi[G]]; w = (a @ a.T > .766) * fl[fi[G]]; b = w @ a; n[G] = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-12)
                    n = n.reshape(-1, 3, 3)
                P.append(p.reshape(-1, 3)); N.append(n.reshape(-1, 3)); S.append(np.full(len(t) * 3, stoff))
        return np.concatenate(P), np.concatenate(N), np.concatenate(S)
def schreibe(pfad, netze):  # je Netz: Ecken als halbe Gleitkommazahlen, Normale und Stoff als Bytes, Dreiecke (fuer Godot im Uhrzeigersinn)
    with gzip.GzipFile(pfad, 'wb', 9, mtime=0) as o:
        for P, N, S in netze:
            k = np.column_stack([np.round(P * 5000), np.round(N * 120), S]).astype(np.int32); u, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); T = inv.reshape(-1, 3)[:, ::-1]
            T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; n = np.round((N[i] * .5 + .5) * 255).clip(0, 255).astype(np.uint8)
            o.write(struct.pack('<II', len(i), T.size)); o.write(P[i].astype('<f4').tobytes()); o.write(np.column_stack([n, S[i].astype(np.uint8)]).tobytes()); o.write(T.astype('<u4').tobytes())
# ---- Bauplaene. T: Oberkante des Unterbaus (z, y); nase/heck: Endflaeche (y, z); dach (z, y); ws/hs: Scheibenlinien unten -> oben (z, y); tum: halbe Breite der Kabine unten, oben
BU = {'A': [(0, 0), (.5, 1), (1, 0), (.8, .35), (.2, .35)], 'K': [(0, 1), (0, 0), (0, .4), (1, 1), (.35, .6), (1, 0)], '2': [(0, .8), (.25, 1), (.75, 1), (1, .8), (1, .6), (0, 0), (1, 0)], '0': [(0, .2), (.3, 0), (.7, 0), (1, .2), (1, .8), (.7, 1), (.3, 1), (0, .8), (0, .2)], '7': [(0, 1), (1, 1), (.35, 0)]}
def plan(**k): return k
NASE = [(.15, 1.98), (.3, 2.08), (.46, 2.13), (.6, 2.11), (.72, 2.03), (.85, 1.82)]; HECKF = [(.15, -2.0), (.32, -2.1), (.5, -2.14), (.7, -2.12), (.9, -2.07)]
P = {
 'kombi': plan(b=.92, rad=(1.3, -1.25, .34), T=[(-2.1, .97), (-1, .95), (.6, .93), (1.05, .935), (1.5, .885), (1.9, .79), (2.1, .69)], nase=NASE, heck=HECKF, dach=[(-2.1, 1.40), (-1.6, 1.455), (-.6, 1.48), (.0, 1.46), (.35, 1.40)], ws=[(1.12, .92), (.12, 1.47)], hs=[(-2.1, .95), (-1.84, 1.47)], tum=(.85, .60), saeulen=[(-.36, -.40, .075), (-1.28, -1.30, .07)], tueren=[(.84, -.36), (-.38, -1.12)], reling=True),
 'klein': plan(b=.89, rad=(1.2, -1.2, .33), T=[(-1.9, 1.0), (-.8, .97), (.6, .94), (1.0, .945), (1.4, .9), (1.72, .80), (1.9, .68)], nase=[(y, z - .25) for y, z in NASE], heck=[(.15, -1.76), (.32, -1.86), (.5, -1.89), (.72, -1.84), (.95, -1.74)], dach=[(-1.8, 1.44), (-1.3, 1.50), (-.4, 1.52), (.1, 1.49), (.4, 1.42)], ws=[(1.13, .93), (.18, 1.50)], hs=[(-1.76, .98), (-1.42, 1.51)], tum=(.83, .59), saeulen=[(-.34, -.38, .08), (-1.16, -.98, .15)], tueren=[(.82, -.35), (-.37, -1.02)]),
 'limo': plan(b=.925, rad=(1.36, -1.34, .345), T=[(-2.3, .97), (-2.1, 1.0), (-1.7, .985), (-1, .94), (.6, .915), (1.05, .92), (1.55, .865), (2.0, .77), (2.2, .67)], nase=[(y, z + .1) for y, z in NASE], heck=[(.15, -2.16), (.32, -2.27), (.5, -2.32), (.75, -2.32), (.95, -2.28)], dach=[(-1.5, 1.27), (-1.05, 1.385), (-.5, 1.435), (-.05, 1.43), (.35, 1.36)], ws=[(1.16, .9), (.1, 1.44)], hs=[(-1.92, .95), (-.86, 1.43)], tum=(.84, .58), saeulen=[(-.40, -.44, .075)], tueren=[(.84, -.4), (-.42, -1.2)]),
 'suv': plan(b=.95, rad=(1.35, -1.3, .38), T=[(-2.2, 1.06), (-1, 1.045), (.6, 1.03), (1.05, 1.04), (1.5, 1.0), (1.95, .92), (2.15, .82)], nase=[(.2, 1.98), (.35, 2.1), (.55, 2.17), (.75, 2.16), (.88, 2.08), (1.0, 1.9)], heck=[(.2, -2.02), (.38, -2.14), (.6, -2.19), (.8, -2.17), (1.02, -2.1)], dach=[(-2.1, 1.60), (-1.6, 1.655), (-.6, 1.685), (.0, 1.665), (.35, 1.60)], ws=[(1.1, 1.02), (.2, 1.67)], hs=[(-2.12, 1.04), (-1.82, 1.67)], tum=(.88, .66), saeulen=[(-.36, -.40, .085), (-1.28, -1.34, .1)], tueren=[(.82, -.37), (-.39, -1.12)], reling=True, derb=True, boden=.27),
 'sport': plan(b=.97, rad=(1.4, -1.35, .36), T=[(-2.2, .93), (-1.9, .95), (-1.3, .93), (-.6, .86), (.5, .815), (.95, .825), (1.4, .80), (1.9, .68), (2.15, .56)], nase=[(.12, 2.1), (.24, 2.2), (.38, 2.22), (.5, 2.19), (.62, 2.1), (.74, 1.96), (.88, 1.7)], heck=[(.12, -2.0), (.3, -2.12), (.5, -2.19), (.72, -2.21), (.9, -2.16)], dach=[(-1.9, .95), (-1.3, 1.10), (-.75, 1.2), (-.3, 1.235), (.05, 1.21), (.4, 1.1)], ws=[(1.08, .78), (-.05, 1.25)], hs=[(-2.0, .90), (-.85, 1.25)], tum=(.84, .55), saeulen=[(-.58, -.66, .1)], tueren=[(.84, -.52)], tief=True, boden=.14, sk=.05),
 'van': plan(b=1.0, rad=(1.5, -1.45, .38), T=[(-2.45, 1.18), (.9, 1.16), (1.4, 1.17), (1.85, 1.12), (2.2, 1.0), (2.4, .88)], nase=[(.2, 2.2), (.35, 2.34), (.55, 2.4), (.8, 2.38), (.95, 2.3), (1.1, 2.1)], heck=[(.2, -2.36), (.4, -2.42), (.8, -2.43), (1.2, -2.42)], dach=[(-2.4, 2.06), (-2.0, 2.13), (.2, 2.13), (.7, 2.08), (1.1, 1.96)], ws=[(1.98, 1.12), (1.0, 2.05)], hs=[(-2.43, 1.1), (-2.33, 2.12)], tum=(.95, .84), saeulen=[(.72, .68, .1), (-.72, -.72, .1)], tueren=[(1.5, .68), (.66, -.72)], boden=.25, kast=True, zweiton=True)}
def auto(typ, fein):
    p = P[typ]; b, (zv, zh, R) = p['b'], p['rad']; T, NA, HE, DA = (kurve(p[k]) for k in ('T', 'nase', 'heck', 'dach')); sp = .035 if p.get('tief') else .062; bo = p.get('boden', .19); tief = p.get('tief'); kast = p.get('kast'); derb = p.get('derb'); SK = p.get('sk', .07); z0 = min(z for _, z in p['heck']); z1 = max(z for _, z in p['nase']); gurt = float(T(0.0))
    BO = kurve([(z0, bo + .12), (zh - .5, bo), (zv + .45, bo), (z1, bo + (.03 if tief else .07))]); pr = kurve([(bo, .90), (bo + .16, .955), (bo + .32, .99), (gurt - .32, .998), (gurt - .17, .985), (gurt - .145, .962), (gurt, .925)] if not kast else [(bo, .93), (.5, .985), (.75, 1), (1.0, .99), (1.2, .965)])
    def unter(q):
        x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; r = x / b; lg = np.clip((z - (zv + zh) / 2) / ((z1 - z0) / 2), -1, 1); w = b * pr(y) * (1 - (.055 if not kast else .03) * lg ** 4)
        for zr in (zv, zh): w = w + (.028 if derb or tief else .016) * np.exp(-((z - zr) / (R + .1)) ** 4) * np.exp(-((y - R) / (R + .12)) ** 4)
        w = w - (.016 if not kast else .006) * np.exp(-((y - .56) / .12) ** 2) * np.exp(-((z - (zv + zh) / 2) / .85) ** 4)
        buk = (.05 * np.exp(-((z - zv) / .42) ** 2) * np.exp(-((x - .74) / .17) ** 2) + .03 * np.exp(-((z - zh) / .5) ** 2) * np.exp(-((x - .8) / .15) ** 2)) if tief else 0
        d = smax(x - w, (y - T(z) - buk + .035 * r ** 2.5 + (.02 * np.exp(-((x - .5) / .07) ** 2) * (z > 1.0) * (z - 1.0) if not kast else 0)) * .97, SK if not kast else .05)
        d = smax(d, (z - NA(y) + (.27 if tief else .34 if not kast else .22) * r ** 3) * .8, .07); d = smax(d, (HE(y) + (.2 if not kast else .06) * r ** 3.5 - z) * .9, .07); return smax(d, BO(z) - y, .05)
    (a0, a1), (c0, c1) = p['ws'], p['hs']; tu, to = p['tum']; yd = max(y for _, y in p['dach']); yu = gurt - .06
    def strich(L, y): (z_0, y_0), (z_1, y_1) = L; t = (y - y_0) / (y_1 - y_0); return z_0 + (z_1 - z_0) * t
    nv = abs(a1[1] - a0[1]) / np.hypot(a1[0] - a0[0], a1[1] - a0[1]); nh = abs(c1[1] - c0[1]) / np.hypot(c1[0] - c0[0], c1[1] - c0[1]); zm = (a1[0] + c1[0]) / 2
    def kb(y): t = (y - gurt) / (yd - gurt); return tu + (to - tu) * np.sign(t) * np.abs(t) ** 1.25
    def kabine(q):
        x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; r = x / tu; k = .06 if not kast else .05
        d = smax((x - kb(y) + .05 * ((z - zm) / 1.6) ** 4 * (not kast)) * .93, (y - DA(z) + .045 * r ** 2.2) * .98, .11 if not kast else .1); wo = .035 * np.sin(np.clip((y - a0[1]) / (a1[1] - a0[1]), 0, 1) * np.pi)
        d = smax(d, (z - strich(p['ws'], y) + .17 * r ** 2.4 - wo) * nv, k); d = smax(d, (strich(p['hs'], y) + (.12 if not kast else .05) * r ** 2.6 - z - wo * .6) * nh, k); return smax(d, yu - y, .01)
    n = ((20, 14, 76), (18, 12, 54)) if fein else ((10, 9, 38), (10, 10, 30)); U = Huelle(unter, (-b * 1.03, bo, z0), (b * 1.03, max(y for _, y in p['T']), z1), n[0]); K = Huelle(kabine, (-tu * 1.02, yu, c0[0] + .02), (tu * 1.02, yd, a0[0] + .05), n[1]); B = Bau(); B.tol = .0006 if fein else .004; gU, gK = U.grad, K.grad; weg = []; kw = []
    def tasche(c, t, stoff, H=None, liste=None): H = H or U; (weg if liste is None else liste).append((B.mat(c, FUGE), B.mat(H(-t), stoff, H.grad)))
    def lage(c, oben, unten, stoff, H=None): H = H or U; B.dazu((B.mat(H(oben), stoff, H.grad) ^ B.mat(c, stoff)) - B.mat(H(unten), stoff))
    vorn = lambda c: laengs(c, .9, 3); hint = lambda c: laengs(c, -3, -.9); seit = lambda c: beide(quer(c, b * .6, 1.4)); sym = lambda P, r: (lambda c: c + c.mirror((1, 0)))(poly(P, r))
    # Radkaesten
    for zr in (zv, zh): weg.append((B.mat(beide(quer(C.circle(R + sp, 44 if fein else 20).translate((zr, R)), b * .5, 1.5)), KUNST), None))
    if fein and (derb or not tief):
        for zr in (zv, zh): kr = C.circle(R + (.125 if derb else .078), 56).translate((zr, R)) - C.circle(R + sp, 56).translate((zr, R)); lage(seit(kr ^ C.square((3, 3)).translate((zr - 1.5, bo + .03))), .010 if derb else .006, -.03, KUNST if derb else LACK)
    # Innenraum
    zi0, zi1 = c0[0] + .25, a0[0] - .22; kab = M()
    if fein: weg.append((B.mat(quader((b * 1.5, .62, zi1 - zi0), (0, gurt - .25, (zi0 + zi1) / 2)), INNEN), None))
    # Scheinwerfer, Kuehler, Rueckleuchten
    e = b - .02
    if tief: SW = [(.50, .60), (.90, .68), (e, .60), (.86, .55), (.55, .53)]; GR = [(-.62, .24), (.62, .24), (.70, .40), (.3, .44), (-.3, .44), (-.70, .40)]; RL = [(.30, .76), (.93, .79), (.95, .73), (.34, .70)]; KZ, KZh = .0, .42
    elif kast: SW = [(.58, .96), (.84, 1.0), (.95, .90), (.92, .72), (.66, .72)]; GR = [(-.52, .74), (.52, .74), (.54, .90), (-.54, .90)]; RL = [(.80, 1.30), (.945, 1.30), (.97, .76), (.80, .76)]; KZ, KZh = .5, .62
    elif derb: SW = [(.52, .90), (.86, .94), (.93, .86), (.86, .77), (.56, .77)]; GR = [(-.47, .62), (.47, .62), (.51, .88), (-.51, .88)]; RL = [(.56, .97), (.90, 1.0), (.95, .86), (.84, .72), (.74, .72), (.72, .86), (.56, .88)]; KZ, KZh = .48, .74
    else: f = gurt - .93; SW = [(.50, .735 + f), (.84, .775 + f), (.90, .70 + f), (.80, .62 + f), (.54, .625 + f)]; GR = [(-.42, .55), (.42, .55), (.47, .73 + f), (-.47, .73 + f)]; RL = {'kombi': [(.60, .90), (.88, .94), (.92, .76), (.80, .68), (.60, .76)], 'klein': [(.62, .97), (.85, 1.0), (.90, .80), (.74, .72), (.62, .80)], 'limo': [(.44, .90), (.88, .93), (.93, .80), (.70, .74), (.44, .82)]}[typ]; KZ, KZh = .42, .62
    sw, rl, gr = sym(SW, .022), sym(RL, .022), poly(GR, .035)
    if fein:
        vr = lambda c: laengs(c, z1 - .5, 3); tasche(vr(sw), .075, REFLEKTOR); lage(vr(innen(sw, .004)), -.002, -.008, KLAR); g = poly(SW, .022); mx = np.mean([q[0] for q in SW]); my = np.mean([q[1] for q in SW])
        for i, dx in enumerate((-.1, .07) if not kast else (0,)): x = mx + dx; y = my; z = U.punkt(x, y, 1); rr = .036 if not kast else .07; B.dazu(beide(M.sphere(rr, 18).translate((x, y, z - .055))), LICHT); B.dazu(beide(dreh([(rr + .003, -.02), (rr + .016, -.02), (rr + .016, .03), (rr + .003, .03)], 24).rotate((0, -90, 0)).translate((x, y, z - .045))), CHROM)
        u0 = innen(g, .012); dr = u0 - u0.translate((0, .016)); lage(vr(dr + dr.mirror((1, 0))), -.012, -.05, LICHT)
        hr = lambda c: laengs(c, -3, z0 + (.34 if not kast else .1)); tasche(hr(rl), .05, KUNST); lage(hr(innen(rl, .004)), .0, -.025, ROT); g = innen(rl, .022); lage(hr(ring(g, .012)), .0015, -.01, ROTLICHT)
        tasche(vorn(gr), .07, FUGE); g = innen(gr, .004); x0, y0, x1, y1 = gr.bounds()
        if tief: waben = sum((C.circle(.030, 6).translate((i * .054 + (j % 2) * .027, y0 + j * .047)) for i in range(-16, 17) for j in range(0, 7)), C()); lage(vorn(g - waben), -.012, -.03, GLANZ)
        else: lage(vorn(sum((C.square((2, .011)).translate((-1, y0 + .012 + i * .032)) for i in range(12)), C()) ^ g), -.008, -.032, GLANZ); lage(vorn(ring(gr, .012)), .004, -.02, CHROM if typ in ('limo', 'suv', 'kombi') else GLANZ)
        yz = (y0 + y1) / 2 if not tief else .60; z = U.punkt(0, yz, 1); B.dazu(M.cylinder(.03, .052, .05, 28).translate((0, yz, z - .008)), CHROM); B.dazu(M.cylinder(.034, .036, .034, 24).translate((0, yz, z - .008)), GLANZ)
        # untere Oeffnung, Nebellampen
        yn = bo + .15; un = poly([(-.5, yn - .05), (.5, yn - .05), (.56, yn + .05), (-.56, yn + .05)], .02); nl = sym([(.66, yn - .05), (.82, yn - .03), (.84, yn + .05), (.64, yn + .05)], .018)
        if not tief: tasche(vorn(un), .06, FUGE); lage(vorn(sum((C.square((2, .01)).translate((-1, yn - .05 + i * .028)) for i in range(5)), C()) ^ innen(un, .003)), -.012, -.03, KUNST); tasche(vorn(nl), .03, KUNST); x = .735; B.dazu(beide(M.sphere(.03, 14).scale((1, 1, .5)).translate((x, yn, U.punkt(x, yn, 1) - .028))), LICHT)
        else: lu = sym([(.74, .26), (.88, .30), (.88, .44), (.80, .44)], .02); tasche(vorn(lu), .06, FUGE); lage(hoch(C.square((2.0, .2)).translate((-1, 2.02)), .1, .165), .045, -.05, KUNST)
        # Fugen: Haube, Heckklappe, Tueren, Tankdeckel
        fb = .006; yb = bo + .11
        for i, (za, ze) in enumerate(p['tueren']):
            zk = ze if not (ze < zh + R + .2) else max(ze, zh + R + .09); t = [(za, yb), (za, gurt + .3), (ze, gurt + .3), (ze, .62 if zk > ze else yb), (zk, yb)]; tasche(seit(ring(poly(t, .03), fb)), .022, FUGE)
            gz, gy = ze + .17, gurt - .135 if not kast else gurt - .2; tasche(seit(C.circle(1, 24).scale((.075, .026)).translate((gz, gy))), .014, LACK); lage(seit(poly([(gz - .1, gy - .006), (gz + .1, gy - .006), (gz + .1, gy + .012), (gz - .1, gy + .012)], .008)), .024, .013, LACK if not derb else KUNST); lage(seit(C.circle(.012, 10).translate((gz - .085, gy)) + C.circle(.012, 10).translate((gz + .085, gy))), .014, -.01, LACK)
        hb = [(-.70, a0[0] - .06), (.70, a0[0] - .06), (.60, z1 - .24), (0, z1 - .13), (-.60, z1 - .24)] if not kast else [(-.78, 1.93), (.78, 1.93), (.62, 2.25), (-.62, 2.25)]; tasche(hoch(ring(poly(hb, .05), fb), .5, 1.6), .02, FUGE)
        yk = KZh - .12 if not tief else .68; tasche(hint(ring(poly([(-.60, yk), (.60, yk), (.66, 1.6), (-.66, 1.6)], .05), fb)), .02, FUGE)
        if typ == 'limo': tasche(hoch(ring(poly([(-.62, -2.5), (.62, -2.5), (.64, -1.95), (-.64, -1.95)], .03), fb), .8, 1.6), .02, FUGE)
        tasche(quer(ring(C.circle(.075, 28).translate((zh + .02, gurt - .16)), .005), b * .6, 1.4), .012, FUGE)
        # Stossfaenger hinten: Nummernschildmulde, Strahler
        km = poly([(-.29, KZh - .075), (.29, KZh - .075), (.27, KZh + .075), (-.27, KZh + .075)], .02); tasche(hint(km), .022, LACK if not tief else KUNST); rs = sym([(.56, bo + .16), (.74, bo + .17), (.74, bo + .195), (.56, bo + .19)], .008); lage(hint(rs), .003, -.01, ROT)
    else: lage(laengs(sw, z1 - .5, 3), .004, -.05, LICHT); lage(laengs(rl, -3, z0 + .34), .004, -.05, ROT); lage(vorn(gr), .003, -.05, GLANZ)
    # Kabine: Scheibenausschnitte aus der Seitenansicht
    yy = np.linspace(yu, yd + .1, 12); D = np.linspace(c1[0] - .3, a1[0] + .5, 30); form = poly([(float(strich(p['ws'], y)), y) for y in yy] + [(float(strich(p['hs'], y)), y) for y in yy[::-1]]) ^ poly([(z, float(DA(z))) for z in D[::-1]] + [(D[0], yu - .1), (D[-1], yu - .1)]); gu = poly([(z, float(T(z)) + .035) for z in np.linspace(z0, z1, 24)] + [(z1, 3), (z0, 3)])
    grob = rund(innen(form, .062 if not kast else .085) ^ gu, .03) ; feld = grob.offset(.016, JoinType.Round, 2, 16)
    if kast: feld = feld ^ C.square((6, 3)).translate((-2.3, 0)); grob = grob ^ C.square((6, 3)).translate((-2.27, 0))
    fe = grob
    for (o1, o2, br) in p['saeulen']: fe = fe - C([np.array([(o1 - br / 2, yu), (o1 + br / 2, yu), (o2 + br / 2, yd), (o2 - br / 2, yd)])])
    dz = a0[0] - .21 if not kast else 1.42; fe = fe - C([np.array([(dz - .2 - .018, yu), (dz - .2 + .018, yu), (dz - .2 + .018, yd), (dz - .2 - .018, yd)])]) if kast else fe; fe = rund(fe, .018, 16)
    def schirm(u, d, rb): ys = np.linspace(u, yd - d, 8); w = [float(kb(y)) - rb for y in ys]; return poly([(-a, y) for a, y in zip(w, ys)] + [(a, y) for a, y in zip(w[::-1], ys[::-1])], .05)
    fs = schirm(gurt + .0, .075 if not kast else .1, .085); hs = schirm(max(gurt, c0[1]) + .05, .085 if not kast else .1, .12); zt = zm; fsc = laengs(fs, zt + .2, 3); hsc = laengs(hs, -3, zt - .3)
    if tief: hsc = laengs(schirm(.96, .05, .2), -3, zt - .3)
    sei = beide(quer(fe, .3, 1.4)); rahmen = beide(quer(feld, .3, 1.4)); schirme = fsc + hsc; frit = laengs(fs.offset(.014), zt + .2, 3) + laengs(hs.offset(.014), -3, zt - .3)
    aussen = B.mat(K(0.0), LACK if not p.get('zweiton') else LACK2, gK); hohl = B.mat(K(-.03), INNEN, gK)
    if fein:
        offen_ = B.mat(quader((3, .1, 8), (0, yu, 0)), INNEN); wand = aussen - hohl - offen_; schwarz = B.mat(rahmen, GLANZ); gsch = B.mat(K(0.0), GLANZ, gK)
        loch = B.mat(sei + schirme, FUGE); B.dazu(wand - schwarz - loch); B.dazu(((gsch ^ schwarz) - hohl) - loch)
        gl = (sei + schirme); B.dazu((B.mat(K(-.007), GLAS, gK) - B.mat(K(-.011), GLAS)) ^ B.mat(beide(quer(fe.offset(.008), .3, 1.4)) + laengs(fs.offset(.008), zt + .2, 3) + (laengs(hs.offset(.008), -3, zt - .3) if not tief else laengs(schirm(.955, .045, .19), -3, zt - .3)), GLAS))
        # Wischer, Antenne, Reling
        zb = gurt + .035; lage(vorn(linie([(.62, zb), (.02, zb + .035)], .016) + linie([(-.02, zb), (-.62, zb + .03)], .016)), .016, .004, KUNST, K)
        za = c1[0] + .16; ya = float(DA(za)); B.dazu(M.hull_points([(0, ya + .055, za - .05), (.014, ya - .02, za - .06), (-.014, ya - .02, za - .06), (.016, ya - .02, za + .06), (-.016, ya - .02, za + .06), (0, ya, za + .1)]), LACK if not p.get('zweiton') else LACK2)
        if p.get('reling'):
            zs = np.linspace(c1[0] + .12, a1[0] - .2, 14); xr = to - .07
            def hh(z):
                a, c = gurt, 3.0
                for _ in range(24): t = (a + c) / 2; a, c = (t, c) if kabine(np.array([[xr, t, z]]))[0] < 0 else (a, t)
                return a
            pt = [(xr, hh(z) + .04 * min(1, 4 * min(i, 13 - i) / 13), z) for i, z in enumerate(zs)]; B.dazu(beide(M.batch_boolean([M.hull(quader((.022, .022, .01), a) + quader((.022, .022, .01), c)) for a, c in zip(pt, pt[1:])], OpType.Add)), CHROM if typ != 'suv' else GLANZ)
        # Sitze, Lenkrad, Armaturen
        for zs in ([.02, -.86] if not tief and not kast else [-.15] if tief else [.95]):
            for x in (-.37, .37): yS = gurt - .1; h = (yd - gurt) * .56; B.dazu(quader((.46, h + .2, .13), (0, 0, 0), .05).rotate((-10, 0, 0)).translate((x, gurt + h * .5 - .1, zs - .2)), INNEN); B.dazu(quader((.25, .15, .09), (0, 0, 0), .04).rotate((-8, 0, 0)).translate((x, gurt + h + .1, zs - .27)), INNEN); B.dazu(quader((.48, .14, .5), (x, gurt - .36, zs + .03), .05), INNEN)
        zl = a0[0] - .62; B.dazu(B.mat(quader((b * 1.44, .30, .42), (0, gurt - .12, zl + .32), .07), INNEN)); B.dazu(M.revolve(C.circle(.014, 8).translate((.175, 0)), 28).rotate((-22, 0, 0)).translate((.37, gurt + .02, zl - .02)), KUNST)
    else:
        gsch = B.mat(K(0.0), GLAS, gK); al = B.mat(rahmen + schirme, GLAS); B.dazu(aussen - al); B.dazu(gsch ^ al)
    # Spiegel
    sz, sy = (a0[0] - .33, gurt + .075) if not kast else (1.52, gurt + .14); sx = b * .985 + .045; gs = (.19, .125, .13) if not kast else (.15, .24, .13); kug = M.sphere(.5, 24 if fein else 10)
    scha = quader(gs, (sx, sy, sz), .05, 16 if fein else 6); ganz = scha.trim_by_plane((0, 0, 1), sz - gs[2] * .30); B.dazu(beide(ganz), LACK if not (derb or kast) else KUNST); B.dazu(beide(quader((gs[0] - .03, gs[1] - .03, .01), (sx, sy, sz - gs[2] * .30))), SCHILD if False else CHROM)
    if fein: B.dazu(beide(M.hull(quader((.02, .03, .07), (float(kb(sy)) - .01, sy - .075, sz + .02)) + quader((.05, .02, .05), (sx - .05, sy - .055, sz + .02)))), KUNST)
    # Unterkante aus Kunststoff
    L = B.mat(U(0.0), LACK, gU)
    for c, t in weg: L = L - (c - t if t is not None else c)
    hk = bo + (.095 if not derb else .17); un = B.mat(M.cube((4, hk + 1, 8), True).translate((0, (hk - 1) / 2, 0)), KUNST); B.dazu(L - un); L2 = B.mat(U(0.0), KUNST, gU)
    for c, t in weg: L2 = L2 - (c - t if t is not None else c)
    B.dazu(L2 ^ un)
    # Kennzeichen, Auspuff, Spoiler, Leuchtbalken
    if True:
        for v, y in ((1, KZ if not tief else .30), (-1, KZh)):
            z = U.punkt(0, y, v) + v * (.004 if v > 0 else -.016)
            B.dazu(quader((.52, .11, .012), (0, y, z)), SCHILD)
            if fein: zg = C.batch_boolean([linie(np.array(q) * [.036, .062] + [x - .018, -.031], .011) for x, q in zip((-.19, -.135, -.03, .03, .09, .15), (BU['A'], BU['K'], BU['2'], BU['0'], BU['2'], BU['7']))], OpType.Add); g2 = M.extrude(zg, .003).translate((0, y, z + .006)) if v > 0 else M.extrude(zg, .003).rotate((0, 180, 0)).translate((0, y, z - .006)); B.dazu(g2, FUGE); B.dazu(quader((.035, .11, .002), (-.2425 * v, y, z + .0065 * v)), BLAU)
    if fein:
        for x in ((.52,) if not tief else (.42, .54)): z = U.punkt(x, bo + .1, -1); q = dreh([(.026, -.1), (.036, -.1), (.036, .04), (.026, .04)], 20).rotate((0, 90, 0)).translate((x, bo + .1, z + .055)); B.dazu(beide(q), CHROM)
    if tief: fl = quer(poly([(-2.28, 1.12), (-2.0, 1.085), (-1.98, 1.10), (-2.12, 1.135)], .006), -.78, .78); B.dazu(fl, KUNST); B.dazu(beide(quader((.03, .2, .14), (.5, 1.02, -2.1))), KUNST); B.dazu(beide(quader((.014, .1, .3), (.785, 1.11, -2.13))), KUNST)
    if typ == 'kombi' or typ == 'klein' or typ == 'suv': z = c1[0]; y = float(DA(z)); B.dazu(quer(poly([(z + .16, y + .006), (z - .13, y - .012), (z - .14, y - .03), (z + .1, y - .05)], .005), -to * .9, to * .9), LACK if typ != 'suv' else GLANZ)
    return B.netz()
def bus(fein):  # offener Doppeldecker, 10.4 m; rechts (-x) sind die Tueren
    L, D, R = 5.2, 2.42, .48; n = (16, 14, 70) if fein else (4, 6, 14); za, ze = 3.2, -3.1
    def f(q):
        x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; r = x / 1.25; d = smax(x - 1.25 + .05 * np.clip((.75 - y) / .5, 0, 1) ** 2, y - D, .05); d = smax(d, z - L + .26 * r ** 4 + .10 * np.clip((y - 1.0) / 1.3, 0, 1) ** 2, .12); d = smax(d, -L + .1 * r ** 6 - z, .1); return smax(d, .3 - y, .06)
    U = Huelle(f, (-1.27, .3, -L), (1.27, D, L), n); B = Bau(); g = U.grad; weg = []
    def tasche(c, t, stoff): weg.append((B.mat(c, FUGE), B.mat(U(-t), stoff, g)))
    def lage(c, o, u, stoff): B.dazu((B.mat(U(o), stoff, g) ^ B.mat(c, stoff)) - B.mat(U(u), stoff))
    def feld(c, rand=.03): tasche(c[0], .05, FUGE); lage(c[1], -.005, -.03, GLAS)
    re = lambda x0, y0, x1, y1, r=.05: poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r); paar = lambda fn, c: (fn(c), fn(innen(c, .006))); vorn = lambda c: laengs(c, 3.9, 6); hint = lambda c: laengs(c, -6, -4.6); li = lambda c: quer(c, .9, 1.5); rt = lambda c: quer(c, -1.5, -.9)
    for z in (za, ze): weg.append((B.mat(beide(quer(C.circle(R + .07, 40 if fein else 16).translate((z, R)), .8, 1.5)), KUNST), None))
    scheibe = poly([(-1.3, .98), (1.3, .98), (1.3, 1.90), (-1.3, 1.90)], .02); anzeige = re(-.98, 1.98, .98, 2.25); heck = re(-1.0, 1.35, 1.0, 1.86, .07)
    feld(paar(vorn, scheibe)); tasche(vorn(anzeige), .02, GLANZ); feld(paar(hint, heck)); tasche(hint(re(-.98, 1.98, .98, 2.25)), .02, GLANZ)
    tuer = [(3.78, 4.72), (-.55, .75)]; FL = [(-4.75, -3.72), (-3.62, -2.2), (-2.1, -.68), (-.58, .94), (1.04, 2.46), (2.56, 3.72)]
    for a, b in FL + [(3.84, 4.62)]: feld(paar(li, re(a, 1.3, b, 1.9)))
    for a, b in FL:
        for t0, t1 in tuer:
            if a < t1 and b > t0: a, b = (t1 + .08, b) if t1 - a < b - t0 else (a, t0 - .08)
        if b - a > .3: feld(paar(rt, re(a, 1.3, b, 1.9)))
    for a, b in tuer:
        m = (a + b) / 2; tasche(rt(ring(re(a, .36, b, 1.97, .04), .014)), .03, FUGE)
        for u, v in ((a + .05, m - .025), (m + .025, b - .05)): feld(paar(rt, re(u, .48, v, 1.9, .04)))
    gelb = beide(quer(C.square((20, .07)).translate((-10, 1.14)), .9, 1.5)); gz = []
    sw = poly([(.66, .74), (1.16, .82), (1.2, .68), (1.12, .58), (.68, .58)], .03); sw = sw + sw.mirror((1, 0)); rl = re(.98, .62, 1.14, 1.2, .03); rl = rl + rl.mirror((1, 0)); gr = poly([(-.55, .50), (.55, .50), (.6, .72), (-.6, .72)], .03)
    if fein:
        tasche(vorn(sw), .08, REFLEKTOR); lage(vorn(innen(sw, .005)), -.002, -.01, GLAS if False else KLAR); tasche(hint(rl), .03, KUNST); lage(hint(innen(rl, .005)), .002, -.02, ROT); lage(hint(innen(rl, .05)), .005, -.02, ROTLICHT); tasche(vorn(gr), .05, FUGE); lage(vorn(sum((C.square((3, .014)).translate((-1.5, .52 + i * .036)) for i in range(6)), C()) ^ innen(gr, .004)), -.006, -.03, GLANZ)
        for x in (.80, .98): z = U.punkt(x, .69, 2); B.dazu(beide(M.sphere(.05, 18).translate((x, .69, z - .06))), LICHT); B.dazu(beide(dreh([(.055, -.02), (.07, -.02), (.07, .03), (.055, .03)], 24).rotate((0, -90, 0)).translate((x, .69, z - .05))), CHROM)
        for a, b in [(-4.9, -3.75), (-2.45, -1.55), (-1.5, -.65), (1.0, 1.9)]: tasche(beide(quer(ring(re(a, .42, b, 1.08, .03), .008), .9, 1.5)), .015, FUGE)
        tasche(hint(ring(re(-.85, .55, .85, 1.25, .04), .008)), .015, FUGE); lage(hint(sum((C.square((1.1, .018)).translate((-.55, .95 + i * .045)) for i in range(5)), C())), .003, -.02, FUGE)
        lage(vorn(linie([(-.1, 1.0), (-.85, 1.12)], .022) + linie([(.75, 1.0), (.05, 1.12)], .022)), .02, .004, KUNST); B.dazu(quader((.6, .13, .012), (0, .44, U.punkt(0, .44, 2) + .004)), SCHILD); B.dazu(quader((.6, .13, .012), (0, .5, U.punkt(0, .5, -2) - .004)), SCHILD)
        for e, w in ((1, 0), (-1, 0)): B.dazu(M.batch_boolean([rohr(a, b, .02, 8) for a, b in (((e * 1.1, 2.16, L - .25), (e * 1.36, 2.2, L + .16)), ((e * 1.36, 2.2, L + .16), (e * 1.38, 1.95, L + .2)))], OpType.Add), KUNST); B.dazu(quader((.2, .4, .12), (e * 1.38, 1.76, L + .2), .05, 14), KUNST); B.dazu(quader((.16, .35, .01), (e * 1.38, 1.76, L + .14)), CHROM)
    else: lage(vorn(sw), .004, -.05, LICHT); lage(hint(rl), .004, -.05, ROT); lage(vorn(gr), .003, -.05, GLANZ)
    for lo, hi, st in ((-1, .5, KUNST), (.5, 1.14, LACK), (1.14, 1.21, LACK2), (1.21, 1.26, LACK), (1.26, 1.94, GLANZ), (1.94, 4, LACK)):
        X = B.mat(U(0.0), st, g) ^ B.mat(quader((4, hi - lo, 14), (0, (lo + hi) / 2, 0)), st)
        for c, t in weg: X = X - (c - t if t is not None else c)
        B.dazu(X)
    # Oberdeck: Bruestung, Gelaender, Sitze, Treppe
    um = re(-1.24, -L + .03, 1.24, L - .12, .28); wand = ring(um, .055); B.dazu(hoch(innen(um, .05), D - .02, D + .012), KUNST); B.dazu(hoch(wand, D - .05, D + .46), LACK); B.dazu(hoch(ring(um.offset(.012), .08), D + .455, D + .49), LACK2)
    pts = innen(um, .03).to_polygons()[0]; pts = np.array(pts); B.dazu(M.batch_boolean([rohr((a[0], D + .93, a[1]), (b[0], D + .93, b[1]), .024, 8 if fein else 4) for a, b in zip(pts, np.roll(pts, -1, 0)) if np.linalg.norm(a - b) > .01], OpType.Add), CHROM)
    for z in np.linspace(-L + .4, L - .5, 8): B.dazu(beide(rohr((1.21, D + .4, z), (1.21, D + .93, z), .02, 8 if fein else 4)), CHROM)
    if fein: B.dazu(hoch(C.square((2.2, .02)).translate((-1.1, L - .16)), D + .48, D + .80).rotate((0, 0, 0)), GLAS)
    for i in range(6):
        z = -4.1 + i * 1.0
        for x in (-.95, -.50, .50, .95):
            if x > 0 and i == 5 or x > 0 and i == 4: continue
            if fein: B.dazu(quader((.41, .09, .42), (x, D + .42, z), .035, 10), LACK2); B.dazu(quader((.41, .52, .075), (0, 0, 0), .03, 10).rotate((-10, 0, 0)).translate((x, D + .70, z - .23)), LACK2); B.dazu(rohr((x - .17, D + .93, z - .285), (x + .17, D + .93, z - .285), .014, 6), CHROM)
            else: B.dazu(quader((.41, .09, .42), (x, D + .42, z)), LACK2); B.dazu(quader((.41, .52, .06), (x, D + .70, z - .24)), LACK2)
            if fein: B.dazu(rohr((x, D, z), (x, D + .4, z), .03, 8), KUNST)
    for e in (-.8, .8): B.dazu(quader((.55, .95, .5), (e, D + .48, L - .5), .05 if fein else 0), KUNST); B.dazu(dreh([(0, -.01), (.2, -.01), (.2, .015), (0, .015)], 24).rotate((0, 90, 0)).translate((e, D + .6, L - .76)), LACK2)
    return B.netz()
def rad(R, stil, fein):  # Aussenseite zeigt nach +x
    n = 56 if fein else 18; B = Bau(); h = .105 if stil != 'sport' else .125; f = R * (.69 if stil != 'sport' else .74); q = R * .035
    pr = [(f - .012, -h * .86), (f + .02, -h * .95), (R * .9, -h), (R * .965, -h * .88), (R, -h * .66)]
    if fein:
        for x in (-.42, 0, .42): pr += [(R, (x - .07) * h), (R - .009, (x - .045) * h), (R - .009, (x + .045) * h), (R, (x + .07) * h)]
    pr += [(R, h * .66), (R * .965, h * .88), (R * .9, h), (f + .02, h * .95), (f - .012, h * .86)]; B.dazu(dreh(pr, n), GUMMI)
    B.dazu(dreh([(f - .012, -h * .9), (f + .004, -h * .9), (f + .004, h * .9), (f + .010, h * .97), (f - .006, h * .99), (f - .022, h * .8), (f - .03, h * .2), (f - .03, -h * .9)], n), FELGE)
    sch = [(0, h * .62), (R * .2, h * .66), (f * .6, h * .74), (f - .01, h * .86), (f - .01, h * .70), (f * .6, h * .50), (R * .2, h * .3), (0, h * .3)]; sc = B.mat(dreh(sch, n), FELGE)
    k, i0, sp = {'kombi': (5, .24, .20), 'klein': (7, .25, .15), 'limo': (10, .26, .10), 'suv': (5, .28, .26), 'sport': (5, .22, .13), 'van': (12, .5, .22)}[stil]
    for i in range(k):
        a = i * 2 * np.pi / k; w = np.pi / k; ra, ri = f * .93, f * (i0 + .1); L = [(ri * np.cos(a + t), ri * np.sin(a + t)) for t in np.linspace(-w * .45, w * .45, 4)]; da = w * (1 - sp); L += [(ra * np.cos(a + t), ra * np.sin(a + t)) for t in np.linspace(da, -da, 9)]; c = poly(L, f * .035, 12 if fein else 4)
        if stil == 'van': c = C.circle(f * .1, 14 if fein else 5).translate((f * .72 * np.cos(a), f * .72 * np.sin(a)))
        sc = sc - B.mat(quer(c, -.1, .3), FELGE)
    B.dazu(sc); B.dazu(dreh([(0, h * .6), (R * .1, h * .6), (R * .1, h * .72), (R * .085, h * .76), (0, h * .77)], 20 if fein else 8), GLANZ)
    if fein:
        B.dazu(dreh([(R * .2, -.01), (f * .8, -.01), (f * .8, .012), (R * .2, .012)], 40), CHROM)
        for i in range(5): a = i * 2 * np.pi / 5 + .3; B.dazu(rohr((h * .6, R * .155 * np.sin(a), R * .155 * np.cos(a)), (h * .74, R * .155 * np.sin(a), R * .155 * np.cos(a)), .0095, 6), CHROM)
    B.dazu(dreh([(0, -h * .8), (f - .02, -h * .8), (f - .02, -h * .3), (0, -h * .3)], n // 2), FUGE); return B.netz()
def mach(a):
    o, t = a; r = P[t]['rad'][2] if t in P else .48; q = 'van' if t == 'bus' else t; k = (bus(True), bus(False)) if t == 'bus' else (auto(t, True), auto(t, False)); N = [*k, rad(r, q, True), rad(r, q, False)]; schreibe(f'{o}/{t}.bin', N); return t, [len(n[0]) // 3 for n in N], os.path.getsize(f'{o}/{t}.bin') // 1024
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    with ProcessPoolExecutor(4) as x:
        for r in x.map(mach, [(sys.argv[1], t) for t in (sys.argv[2:] or [*P, 'bus'])]): print(*r, 'KB')
