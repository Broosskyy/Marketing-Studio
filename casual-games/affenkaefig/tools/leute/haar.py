# Frisuren aus Haarstreifen: Straehnen wachsen aus der Kopfhaut, fallen mit der Schwerkraft und weichen Kopf und Schultern aus.
import sys, os; sys.path[:0] = [os.path.dirname(__file__), os.path.dirname(__file__) + '/../form']
import numpy as np, sdf as A
from mathutils import Vector
V = A.V; norm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
MIT = np.array([0, .035, .055])  # Kopfmitte, gemessen ab Augenhoehe der Grundform
def feld(q, hoch=0.):  # > 0: hier wachsen Haare (q ab Augenhoehe)
    w = np.arctan2(np.abs(q[..., 0]), q[..., 2] - MIT[2]); return q[..., 1] - np.interp(w, [0, .45, .75, 1.0, 1.2, 1.38, 1.5, 1.95, 2.15, 2.6, 3.15], [.070, .069, .056, .038, .004, -.018, .016, .012, -.030, -.062, -.068]) - hoch
def bart(q):  # > 0: Bartwuchs
    x = np.abs(q[..., 0]); y = q[..., 1]; w = np.arctan2(x, q[..., 2] - MIT[2]); o = np.interp(x, [0, .012, .026, .034, .05, .07], [-.050, -.052, -.060, -.062, -.045, -.018]); mund = np.hypot(x / .027, (y + .0685) / .0135) - 1; u = np.interp(w, [0, .8, 1.3], [-.112, -.108, -.075])
    return np.minimum(np.minimum(np.minimum((o - y), (y - u)) * 1., mund * .014), (1.42 - w) * .05)
ART = {  # Anzahl, Laenge, Breite, Glieder, Lage ueber der Haut, Schwerkraft, Streuung
    'kurz': (620, (.022, .036), .013, 4, (.003, .012), .25, .35), 'seite': (620, (.045, .075), .014, 5, (.004, .022), .35, .25), 'lang': (620, (.34, .44), .017, 12, (.003, .016), 2.2, .10), 'bob': (560, (.19, .23), .016, 9, (.004, .022), 2.2, .08), 'zopf': (420, (.13, .17), .018, 7, (.002, .008), .0, .10), 'afro': (1500, (.050, .068), .013, 5, (.0, .0), .0, .5), 'locken': (560, (.13, .2), .020, 9, (.006, .032), 1.1, .45)}
def frisur(art, P, F, C, N, B, hy, rng, mehr=1., kopfteile=0):
    """P,F,C,N Kopfhaut mit Grundform-Lage C; B Baum aus Kopf und Kleidung. Gibt Streifen [(Punkte, Aussen, Breite, Nummer)]"""
    n, la, br, gl, lage, schwer, streu = ART[art]; n = int(n * mehr); T = np.array([t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2]]); q = C - [0, hy, 0]; fh = feld(q); T = T[(fh[T] > .002).all(1)]; a = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
    k = rng.choice(len(T), n * 4, p=a / a.sum()); u = rng.random((n * 4, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); b = np.c_[1 - u.sum(1), u]; r = (P[T[k]] * b[..., None]).sum(1); qn = (q[T[k]] * b[..., None]).sum(1); nn = norm((N[T[k]] * b[..., None]).sum(1))
    aus = []; wahl = [0]; d = np.linalg.norm(r - r[0], axis=1)  # gleichmaessig verteilen
    for _ in range(n - 1): i = int(d.argmax()); wahl.append(i); d = np.minimum(d, np.linalg.norm(r - r[i], axis=1))
    haupt = np.array([0, r[:, 1].max() - .09, (r[:, 2].max() + r[:, 2].min()) / 2]); knoten = haupt + [0, .015, -.125]
    for num, i in enumerate(wahl):
        p, q0, n0 = r[i].copy(), qn[i], nn[i]; L = rng.uniform(*la); s = L / gl; h = lage[0] + (lage[1] - lage[0]) * rng.random() ** 1.3; z = rng.normal(0, streu, 3); sg = np.sign(q0[0] - .018 + rng.normal(0, .007)) if art in ('lang', 'bob', 'locken') else 1.
        vorn = np.clip((q0[2] - .05) / .08, 0, 1)
        if art == 'kurz': ziel = np.array([.15, -.25, .55 - .2 * vorn]) if q0[1] > .05 else np.array([0, -.8, -.5]); d_ = norm(n0 * .9 + ziel); h *= np.clip(.35 + (q0[1] + .02) * 9, .3, 1)
        elif art == 'seite': ziel = np.array([.9, .1, -.25 + .3 * vorn]) if q0[1] > .045 else np.array([0, -.8, -.6]); d_ = norm(n0 * (1. + .5 * vorn) + ziel); h *= np.clip(.25 + (q0[1]) * 10, .2, 1.3); L *= np.clip(.3 + q0[1] * 9, .35, 1.1); s = L / gl
        elif art == 'zopf': ziel = norm(knoten - p); d_ = norm(ziel + n0 * .15)
        elif art == 'afro': ziel = n0; d_ = norm(n0 + z * .7)
        else: ziel = np.array([sg * 1., -.2, -.35 - .3 * vorn]); d_ = norm(n0 * .5 + ziel)
        pk, nk = [p + n0 * -.001], [n0]; phase = rng.random() * 6.28
        for g in range(gl):
            f = g / gl; zi = ziel
            if art in ('lang', 'bob', 'locken'): zi = ziel * max(0, 1 - f * 4) + np.array([-.16 * p[0] / .08, -1, -.10 if p[1] > haupt[1] - .12 else -.2 * np.sign(q0[2] - .05)]) * min(1, .3 + f * 4) * schwer
            elif art == 'zopf': zi = norm(knoten - p) * 2
            elif art != 'afro': zi = ziel + np.array([0, -schwer, 0]) * f
            if art == 'locken': zi = zi + np.array([np.cos(phase + g * 1.9), 0, np.sin(phase + g * 1.9)]) * 1.1
            if art == 'afro': zi = norm(n0 + np.array([np.cos(phase + g * 2.2), np.sin(phase * 2 + g * 2), np.sin(phase + g * 2.2)]) * .8)
            d_ = norm(d_ * .45 + norm(zi + z * (.5 if art != 'zopf' else .3)) * .55); p = p + d_ * s
            if art == 'zopf' and np.linalg.norm(p - knoten) < .02: pk.append(knoten.copy()); nk.append(n0); break
            o, m, nr, _ = B.find_nearest(Vector(p)); o, m = np.array(o), np.array(m); t = (p - o) @ m; hh = h * (1 if art in ('zopf',) else min(1, .35 + f * 1.6)) + .0015 + (.011 if nr >= kopfteile else 0)
            if art != 'afro' and (t < hh or (t > hh * 1.7 and art in ('kurz', 'seite', 'zopf'))): p = p + m * (hh - t) * (1 if t < hh else .5)
            a_ = p - haupt; a_[1] *= .3; pk.append(p.copy()); nk.append(norm(m * .5 + norm(a_) * .5) if t < .05 else norm(a_))
        if len(pk) > 2: aus.append((np.array(pk), np.array(nk), br * rng.uniform(.7, 1.25), num))
    if art == 'zopf':
        for j in range(70):  # der Schweif
            p = knoten + rng.normal(0, .007, 3); d_ = norm(np.array([rng.normal(0, .25), .15, -1.])); pk, nk = [p], [V(0, .3, -1)]; L = rng.uniform(.24, .34); az = rng.normal(0, 1, 2) * .012
            for g in range(10):
                d_ = norm(d_ * .6 + np.array([az[0] * 3, -1, -.06 + az[1]]) * .4); p = p + d_ * L / 10; o, m, _, _ = B.find_nearest(Vector(p)); o, m = np.array(o), np.array(m); t = (p - o) @ m
                if t < .012: p = p + m * (.012 - t)
                pk.append(p.copy()); nk.append(norm(np.array([p[0] * 12 + az[0] * 20, .1, -1 + az[1] * 30])))
            aus.append((np.array(pk), np.array(nk), .020, 10000 + j))
    return aus
def vollbart(P, F, C, N, hy, rng, n=420, lang=(.009, .017)):
    T = np.array([t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2]]); q = C - [0, hy, 0]; T = T[(bart(q)[T] > .001).all(1)]; a = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); aus = []
    for num, i in enumerate(rng.choice(len(T), n, p=a / a.sum())):
        b = rng.dirichlet((1, 1, 1)); p = (P[T[i]] * b[:, None]).sum(0); m = norm((N[T[i]] * b[:, None]).sum(0)); d = norm(np.array([rng.normal(0, .3), -1, .1]) + m * .55); L = rng.uniform(*lang); pk = [p - m * .001]
        for g in range(3): d = norm(d + m * .1); pk.append(pk[-1] + d * L / 3)
        aus.append((np.array(pk), np.repeat(m[None], 4, 0), .010 * rng.uniform(.7, 1.2), 20000 + num))
    return aus
def streifen(S, jede=1, glied=1, breit=1.):
    """Netz aus Streifen: Punkte, Normalen, UV (8 Spalten im Haarbild), Dreiecke, Farbwurf"""
    P, N, U, T, K = [], [], [], [], []; o = 0
    for z, (p, n, b, num) in enumerate(S):
        if z % jede: continue
        if glied > 1: i = sorted({*range(0, len(p), glied), len(p) - 1}); p, n = p[i], n[i]
        t = norm(np.gradient(p, axis=0)); q = norm(np.cross(t, n)); m = len(p); f = np.linspace(0, 1, m); w = b * breit * .5 * np.interp(f, [0, .2, .8, 1], [.75, 1, .9, .55]); sp = (num * 7 + num // 3) % 8
        kr = np.cross(q, t) * 1.; kr *= np.sign((kr * n).sum(1, keepdims=True)); P += [p - q * w[:, None] - kr * (w * .25)[:, None], p + q * w[:, None] - kr * (w * .25)[:, None]]; N += [norm(kr + n * .6 - q * .45)] + [norm(kr + n * .6 + q * .45)]; U += [np.c_[np.full(m, (sp + .04) / 8), f], np.c_[np.full(m, (sp + .96) / 8), f]]; K += [np.full(2 * m, (num * .618) % 1)]
        for j in range(m - 1): T += [(o + j, o + m + j, o + m + j + 1), (o + j, o + m + j + 1, o + j + 1)]
        o += 2 * m
    return np.concatenate(P), np.concatenate(N), np.concatenate(U), np.array(T), np.concatenate(K)
def haube(S, r, h, B=None):
    """Geschlossene Form um alle Straehnen, fuer grosse Entfernung und als Fuellung"""
    from scipy.spatial import cKDTree
    Q = np.concatenate([np.concatenate([p[:-1] + (p[1:] - p[:-1]) * f for f in (0, .33, .67)] + [p[-1:]]) for p, *_ in S]); I = np.concatenate([np.full(3 * (len(p) - 1) + 1, k) for k, (p, *_) in enumerate(S)]); b = cKDTree(Q)
    v, t = A.netz(lambda p: (b.query(p, k=3)[0].mean(-1) - r).astype(np.float32), Q.min(0) - r * 2 - h, Q.max(0) + r * 2 + h, h); return v, t, I[b.query(v)[1]]
def haarbild(ziel, W=1024, Ho=1024):
    """Acht Spalten mit Straehnen: Helligkeit, Tiefe, Zufall je Haar, Deckung"""
    from PIL import Image, ImageDraw
    rng = np.random.default_rng(5); s = 2; a = Image.new('RGBA', (W * s, Ho * s), (0, 0, 0, 0)); d = ImageDraw.Draw(a); B = W * s / 8
    for sp in range(8):
        n = [230, 200, 260, 180, 240, 150, 210, 280][sp]
        for i in range(n):
            x0 = (sp + .5 + np.clip(rng.normal(0, .2), -.4, .4)) * B; x1 = (sp + .5 + np.clip((x0 / B - sp - .5) * rng.uniform(.7, 1.15) + rng.normal(0, .05), -.42, .42)) * B; e = Ho * s * (1 - abs(rng.normal(0, .14))); t = np.linspace(0, 1, 24); w = rng.normal(0, 5); ph = rng.random() * 6; x = x0 + (x1 - x0) * t ** 1.5 + np.sin(t * 5 + ph) * w; he = int(rng.integers(150, 245)); ti = int(255 * (i + 1) / n); z = int(rng.integers(0, 255)); br = rng.choice([1, 2, 2, 3])
            for j in range(23): b = max(1, br * (1 - t[j] ** 3)); d.line([(x[j], t[j] * e), (x[j + 1], t[j + 1] * e + 1)], fill=(int(he * (.55 + .45 * ti / 255)), ti, z, 255), width=int(round(b)))
    a = np.asarray(a).reshape(Ho, s, W, s, 4).astype(float).transpose(0, 2, 1, 3, 4).reshape(Ho, W, 4, 4); al = a[..., 3].mean(-1); c = (a[..., :3] * a[..., 3:]).sum(2) / np.maximum(a[..., 3:].sum(2), 1); c = A.fuell(c, al > 8); A.schreibe(ziel, {'netze': []}, {'haar': A.webp(np.concatenate([c, al[..., None]], -1).astype(np.uint8), 88)})
