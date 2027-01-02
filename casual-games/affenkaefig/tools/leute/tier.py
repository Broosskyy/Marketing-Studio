# Der Affe: Menschennetz zu Schaedel, Schultern und Armen eines Menschenaffen umgeformt, dazu Fell. Wird von person.py benutzt.
import numpy as np, koerper as k, kleider as kl
from mathutils import Vector
N3 = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def stp(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def g(q, m, w): return np.exp(-(((q - np.array(m)) / np.array(w)) ** 2).sum(-1))  # weicher Fleck um m, Breite je Achse
def schaedel(q):
    """Versatz je Punkt des Kopfes; q = Lage in der Grundform ab Augenhoehe, auf die rechte Seite gespiegelt"""
    D = np.zeros_like(q); x, y, z = q.T; vorn = stp(.0, .07, z)
    m = np.exp(-(x / .050) ** 2 - ((y + .068) / .040) ** 2) * vorn; D[:, 2] += .046 * m; D[:, 1] -= .008 * m                                   # Schnauze vor
    D[:, 0] += x * .62 * np.exp(-((y + .070) / .030) ** 2 - (x / .046) ** 4) * vorn                                                                            # breiter Mund
    lo = np.exp(-(x / .03) ** 2 - ((y + .052) / .010) ** 2) * vorn; D[:, 2] += .006 * lo                                                       # lange Oberlippe gewoelbt
    ki = np.exp(-(x / .045) ** 2 - ((y + .108) / .022) ** 2) * vorn; D[:, 2] -= .012 * ki; D[:, 1] -= .010 * ki
    na = g(q, (0, -.036, .122), (.026, .019, .034)); D[:, 2] -= .031 * na; D[:, 0] += x * 1.15 * na; D[:, 1] += .006 * na                          # Nase flach und breit
    ru = np.exp(-(x / .014) ** 2 - ((y + .010) / .020) ** 2) * vorn; D[:, 2] -= .010 * ru                                                      # Nasenruecken eingesunken
    br = np.exp(-((y - .021 - .10 * np.clip(x - .03, 0, .1)) / .0115) ** 2) * stp(.072, .045, x) * stp(.04, .075, z); D[:, 2] += .019 * br; D[:, 1] += .002 * br # Ueberaugenwulst
    st = stp(.030, .105, y) * stp(-.02, .07, z); D[:, 2] -= .026 * st; D[:, 1] -= .004 * st                                                    # fliehende Stirn
    D[:, 1] += .016 * np.exp(-(x / .060) ** 2 - ((z - .000) / .085) ** 2) * stp(.04, .12, y)                                                   # Scheitelkamm
    D[:, 0] += .008 * stp(.02, -.05, y) * stp(.030, .07, x) * stp(-.03, .05, z) * stp(-.15, -.09, y)                                           # Kiefer
    D[:, 0] += .006 * g(q, (.055, -.02, .075), (.02, .018, .03)); D[:, 2] += .006 * g(q, (.045, -.018, .09), (.02, .014, .03))
    return D
def form(V):
    V = V.copy(); M = k.gewichte(); C = k.V0 * .1; hy = k.gelenk(C, 'l-eye')[1]; kopf = np.clip(M[:, 2], 0, 1); q = C - [0, hy, 0]; s = np.sign(q[:, 0]); qs = q.copy(); qs[:, 0] = np.abs(q[:, 0])
    au = (k.gelenk(C, 'l-eye') - [0, hy, 0])[None]; au = np.abs(au) * [1, 1, 1]; D = schaedel(qs); De = schaedel(au); w = np.exp(-((np.linalg.norm((qs - au) * [1, 1.25, .8], axis=1)) / .0185) ** 4)[:, None]  # Augen und Lider wandern gemeinsam
    for h in ('helper-l-eye', 'helper-r-eye'): w[sorted({i for f in k.G[h] for i in k.F[f]})] = 1
    D = D * (1 - w) + De * w; D[:, 0] *= np.where(s == 0, 1, s); V += D * kopf[:, None]
    # Kopf groesser, vorgeschoben und tiefer zwischen den Schultern
    hj = k.gelenk(V, 'neck'); ha = np.clip(M[:, 2] + M[:, 15] * .5, 0, 1)[:, None]; f = 1.30; V += ha * ((V - hj) * (f - 1) + [0, -.050, .046])
    nk = np.clip(M[:, 15], 0, 1)[:, None]; V += nk * (V - hj) * [.34, 0, .24]
    # Rumpf breiter und tiefer, Arme ziehen mit
    for x, a in ((-1, [3, 4, 13]), (1, [5, 6, 14])):
        mh = 'r' if x < 0 else 'l'; arm = M[:, a].sum(1)[:, None]; sh = k.gelenk(V, mh + '-shoulder'); sy = sh[1]; halb = (V[:, :1] * x > 0) * 1.
        r = np.exp(-((V[:, 1:2] - sy + .10) / .26) ** 2) * (1 - ha) * (1 - arm) * halb; V += r * np.c_[V[:, 0] * .22, np.zeros(len(V)), (V[:, 2] - sh[2]) * .16]; V += arm * [x * abs(sh[0]) * .19, -.014, .016]
    ba = np.exp(-((V[:, 1] - k.gelenk(V, 'l-upper-leg')[1] - .17) / .13) ** 2) * (1 - M[:, [3, 4, 5, 6, 13, 14]].sum(1)); V[:, 2] += ba * np.where(V[:, 2] > 0, .030, .0) ; V[:, 0] += ba * V[:, 0] * .10
    for x, a, un, hd in ((-1, [3, 4, 13], [4, 13], 13), (1, [5, 6, 14], [6, 14], 14)):  # Arme laenger, Unterarme und Haende kraeftiger
        mh = 'r' if x < 0 else 'l'; A = k.gelenk(V, mh + '-shoulder'); E = k.gelenk(V, mh + '-elbow'); H = k.gelenk(V, mh + '-hand'); d = (H - A) / np.linalg.norm(H - A); arm = M[:, a].sum(1)[:, None]; t = ((V - A) @ d)[:, None]; L = np.linalg.norm(H - A); ra = V - A - d * t
        dick = np.interp(t[:, 0] / L, [0, .25, .5, .68, .9, 1.0], [.10, .22, .20, .34, .30, .0])[:, None]; V += arm * (d * np.maximum(t, 0) * .19 + ra * dick * (1 - M[:, hd:hd + 1])); H2 = k.gelenk(V, mh + '-hand'); V += M[:, hd:hd + 1] * (V - H2) * .30
    hi = k.gelenk(V, 'l-upper-leg')[1]; f = .82; V[:, 1] = np.where(V[:, 1] < hi, V[:, 1] * f, V[:, 1] - hi * (1 - f))  # kurze, kraeftige Beine
    for x, a in ((-1, [7, 8]), (1, [9, 10])):
        mh = 'r' if x < 0 else 'l'; A = k.gelenk(V, mh + '-upper-leg'); H = k.gelenk(V, mh + '-ankle'); w = M[:, a].sum(1) * stp(A[1] + .02, A[1] - .12, V[:, 1]); c = A + (H - A) * np.clip((A[1] - V[:, 1]) / (A[1] - H[1]), 0, 1)[:, None]; V += (V - c) * [1, 0, 1] * (w * .12)[:, None]; V[:, 0] += x * .022 * M[:, a + [11 if x < 0 else 12]].sum(1)
    V[:, 1] -= V[:13380, 1].min(); return V
LEUTE = {'affe': dict(tier=True, p=dict(mann=1, hoehe=.6, gewicht=.62, kraft=.95, mimik=.15), haut='8a6048', haar='3a2318', auge='8a4612', fris='fell', oben=dict(art='hoodie', f='b0131b', f2='17171b', bd='ffb80a', druck=('AFFEN', 'KÄFIG', 'KÖLN · MENDIG'), arm=1.42, kragen=.034, saum=-.085, weit=.020, aermel=.026), hose=dict(f='26282d', art='cargo', rohr=.092, lang=.93), schuh=('eeeae2', 'c01a22', 'ffb80a'))}
def outfits(L):
    """Ein Koerper, viele Farben: Fell, Haut, Hoodie, Aermel, Hose, Sohle, Schuh, Kordel, Muster"""
    import affe; r = []
    for n, (fe, ha, sa, sb, ho, so, sc, bd, mu) in affe.LOOKS.items(): ha = {'classic': '8e6650', 'bucket': 'a87a5a', 'white': 'b08a7c', 'circus': '9a6c50'}.get(n, ha); r.append((n, {**L, 'haut': ha, 'haar': fe, 'oben': {**L['oben'], 'f': sa, 'f2': sb, 'bd': bd, 'muster': mu}, 'hose': {**L['hose'], 'f': ho, 'muster': mu}, 'schuh': (so, sc, bd)}))
    return r
def fellfeld(q, M, ohr):  # 0 nackt, 1 Fell; q = Grundform ab Augenhoehe
    x = np.abs(q[:, 0]); y = q[:, 1]; z = q[:, 2]; f = np.sqrt((x / np.interp(y, [-.12, -.07, -.02, .03], [.050, .056, .058, .050])) ** 2 + ((y + .040) / np.where(y > -.04, .056, .072)) ** 2) - 1; f = np.where(z > .02, f, np.maximum(f, (.05 - z) * 12)); kopf = stp(-.02, .14, f) * (1 - stp(.2, .6, ohr))
    hand = M[:, [13, 14]].sum(1); k_ = stp(.3, .6, M[:, 2] + M[:, 15]); return np.clip(k_ * kopf + (1 - k_) * (1 - stp(.25, .7, hand)), 0, 1)
def fell(V, Fk, C, N, hy, rng, frei, ohr, B, J):
    """Fellstraehnen auf allen sichtbaren behaarten Stellen"""
    M = k.gewichte(); q = C - [0, hy, 0]; fm = fellfeld(q, M, ohr); T = np.array([t for f in Fk for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2]]); T = T[(fm[T].mean(1) > .25) & frei[T].all(1)]; kopf = (M[T][:, :, 2] + M[T][:, :, 15]).mean(1) > .5; a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); aus = []; num = 0
    for teil, n in ((kopf, 3600), (~kopf, 4200)):
        Q = T[teil]; w = a[teil] * np.clip(fm[Q].mean(1), .3, 1); i = rng.choice(len(Q), n, p=w / w.sum()); b = rng.dirichlet((1, 1, 1), n)[..., None]; r = (V[Q[i]] * b).sum(1); m = N3((N[Q[i]] * b).sum(1)); c = (q[Q[i]] * b).sum(1); dicht = (fm[Q[i]] * b[..., 0]).sum(1); ha = (M[Q[i]][:, :, [13, 14]].sum(-1) * b[..., 0]).sum(1)
        for j in range(n):
            p, n0, c0 = r[j], m[j], c[j]; num += 1; h = B.ray_cast(Vector(p + n0 * .001), Vector(n0), .05)[0]
            if h is not None: continue
            if teil is kopf:
                s = np.sign(c0[0]) or 1; oben_ = stp(.0, .08, c0[1]); hint = stp(.06, -.04, c0[2]); fl = np.array([s * .10, -.15, -1.]) * oben_ + np.array([s * .25 * (1 - hint), -1., -.45 + .1 * hint]) * (1 - oben_); L = np.interp(c0[1], [-.16, -.06, .02, .09, .14], [.034, .034, .024, .018, .022]) * (1 + .35 * hint) * np.clip(.35 + dicht[j], .4, 1)
            else:
                s = np.sign(p[0]); H = J['hand'] * [s, 1, 1]; E = J['fore'] * [s, 1, 1]; d = N3(H - E); fl = d * .9 + np.array([0, -.75, -.12]); L = .046 * (1 - .68 * np.clip(ha[j] * 1.5, 0, 1)) * np.clip(.3 + dicht[j], .4, 1)
            fl = N3(fl - n0 * (fl @ n0)); L *= rng.uniform(.75, 1.25); z = rng.normal(0, .16, 3); d_ = N3(n0 * .75 + fl + z); pk, nk = [p - n0 * .002], [n0]; G = 3
            for g_ in range(G): p = pk[-1] + d_ * L / G; pk.append(p); nk.append(n0); d_ = N3(d_ + fl * .55 - n0 * .22 + np.array([0, -.10, 0]))
            aus.append((np.array(pk), np.array(nk), (.0125 if teil is kopf else .0115) * rng.uniform(.75, 1.3), num))
    return aus
def haut(z, uv, fm, L, kopf, C_, maske, fbm, rau, H):
    """Gesicht, Haende und die Haut unter dem Fell"""
    ha, hr = C_(L['haut']), C_(L['haar']); x = np.abs(z[:, 0]); y = z[:, 1]; s = z.copy(); s[:, 0] = x; nn = fbm(z * 16); fl = fbm(z * 60); ha = ha * np.array([.50, .46, .44]) + .012; h = ha * (.72 + .22 * nn + .16 * fl)[:, None] * (1 - .22 * (1 - kopf))[:, None]; G = lambda X, Y, Z, W: np.exp(-(((s - np.array([X, Y, Z])) / W) ** 2).sum(-1))
    dunkel = .30 * G(.032, -.002, .10, .020) + .28 * np.exp(-((y - .008) / .006) ** 2) * stp(.06, .03, x) + .22 * G(0, -.035, .12, .022) + .25 * stp(.03, .06, x) * (z[:, 2] > .02); h *= (1 - np.clip(dunkel, 0, .6) * kopf)[:, None]; h = h * (1 - (.10 * G(0, -.085, .11, .03) * kopf)[:, None] * np.array([-.6, .2, .4]))
    li = stp(.25, .75, maske('lips', uv)) * kopf; h *= (1 - .22 * li)[:, None]; mu = np.exp(-((y + .0673) / .0013) ** 2) * stp(.030, .024, x) * kopf * (z[:, 2] > .05); h *= (1 - .82 * mu)[:, None]; h *= (1 - .85 * np.clip(G(.0105, -.0425, .110, .0062) * 1.3, 0, 1) * kopf)[:, None]; im = stp(.3, .7, maske('inside-mouth', uv)); h = h * (1 - im)[:, None] + np.array([.16, .05, .05]) * im[:, None]
    e = np.hypot((x - .0314) / .0130, y / .0058); h *= (1 - .70 * np.exp(-((e - 1.02) / .20) ** 2) * kopf * (z[:, 2] > .06))[:, None]; fa = falten(z, x, y, kopf, rau); h *= (1 - .30 * fa)[:, None]; fn = stp(.3, .6, maske('fingernails', uv)); h = h * (1 - .55 * fn)[:, None]
    f = stp(.10, .55, fm + .35 * (fbm(z * 210, 2) - .5)); st = fbm(z * np.array([150, 40, 150]), 2); h = h * (1 - f)[:, None] + (hr * (.30 + .75 * st)[:, None]) * f[:, None]; return h, np.where(f > .5, .80, np.where(fn > .5, .35, .50 + .08 * fl - .08 * li))
def falten(z, x, y, kopf, rau):  # Runzeln: Stirnwulst, um Nase und Maul
    w = rau(z * 42) * .006; a = np.exp(-((np.sin((y + w) * 560)) / .30) ** 2) * stp(.028, .036, y) * stp(.060, .050, y) * stp(.05, .03, x); q = np.hypot(x / 1.1, y + .045) + w; b = np.exp(-((np.sin(q * 620)) / .28) ** 2) * stp(.030, .036, q) * stp(.056, .050, q) * (z[:, 2] > .04); c = np.exp(-((np.sin((y + w * .7) * 760)) / .3) ** 2) * stp(.012, .006, x) * stp(-.022, -.014, y) * stp(.010, .004, y); return np.clip(.8 * a + .7 * b + .8 * c, 0, 1) * kopf
