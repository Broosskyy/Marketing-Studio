"""Ganze Menschen fuer das Spiel: Koerper (koerper.py), Kleidung als Stoff (kleider.py), Haare, Schuhe, Bemalung, vier Stufen.
Aufruf: MH=<Ordner mpfb2> python person.py <name> <ziel.bin> [Pixel]"""
import sys, os, time; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, _d + '/../form']
import numpy as np, bpy, koerper as k, kleider as kl, haar as H, schuh as S, sdf as A, tier
from sdf import V as v3, ln, mix, stp, rau, fbm, webp, bild
from mathutils import Vector
F_ = np.float32; MASS = 1 / .82; C = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F_)
eu = lambda **q: {'caucasian': 1., **q}
LEUTE = {
 'lena': dict(p=dict(mann=0, hoehe=.68, gewicht=.46, kraft=.5, brust=.5, gesicht={'nose/nose-scale-vert': -.2, 'cheek/cheek-bones': .3, 'mouth/mouth-scale-horiz': .1}), haut='dfae92', haar='4a2a18', auge='4a6a78', fris='lang', oben=dict(f='b0131b', druck=('JUBI', 'LÄUM', 'AFFENKÄFIG 2027')), hose=dict(f='2e4566', art='jeans', rohr=.060), schuh=('f0eee8', 'e9e6df', 'b0131b')),
 'jonas': dict(p=dict(mann=1, hoehe=.62, gewicht=.5, kraft=.62, gesicht={'chin/chin-prominent': .3, 'nose/nose-hump': .3}), haut='d3a184', haar='3a2416', auge='41687e', fris='kurz', stoppel=.55, oben=dict(f='17171a', druck=('TEA', 'MENDIG', 'TEST EVENT AREA'), df='ffb80a'), hose=dict(f='33496b', art='jeans', rohr=.072), schuh=('efece4', '2a2a2e', 'efece4')),
 'aylin': dict(p=dict(mann=0, hoehe=.62, gewicht=.45, kraft=.5, brust=.5, herkunft={'caucasian': .7, 'asian': .3}, gesicht={'nose/nose-width2': -.2, 'eyebrows/eyebrows-angle': .2}), haut='c38e6a', haar='171110', auge='3a2412', fris='lang', oben=dict(f='ebe7de', druck=('AFFEN', 'KÄFIG', '2025'), weit=.018), hose=dict(f='1c1c20', art='stoff', rohr=.06), schuh=('ffffff', 'b0131b', 'ffffff')),
 'emre': dict(p=dict(mann=1, hoehe=.56, gewicht=.55, kraft=.7, herkunft={'caucasian': .75, 'asian': .15, 'african': .1}, gesicht={'nose/nose-hump': .5, 'chin/chin-width': .3}), haut='b47b56', haar='120d0b', auge='38200f', fris='seite', bart=True, oben=dict(f='a5121a', druck=('AFFEN', 'KÄFIG', '2026')), hose=dict(f='1e1f24', art='jeans', rohr=.07), schuh=('f0eee8', 'a5121a', 'f0eee8')),
 'zoe': dict(p=dict(mann=0, hoehe=.6, gewicht=.5, kraft=.58, brust=.5, herkunft={'african': 1.}), haut='6b4430', haar='100c0a', auge='2a180e', fris='afro', oben=dict(f='e0a010', druck=('AFFEN', 'KÄFIG', '2024'), saum=.05), hose=dict(f='5f7ea6', art='jeans', rohr=.085), schuh=('f0eee8', '1c1c20', 'e0a010')),
 'malik': dict(p=dict(mann=1, hoehe=.66, gewicht=.48, kraft=.72, herkunft={'african': 1.}, gesicht={'chin/chin-width': .2}), haut='573626', haar='0c0908', auge='24140c', fris='rasur', stoppel=.9, oben=dict(f='e9e5db', druck=('RHEIN', 'AUDIO', 'KÖLN'), weit=.02), hose=dict(f='6b6750', art='stoff', rohr=.1, lang=.52), schuh=('ffffff', '1b1b20', 'b0131b'), socke='ecebe6'),
 'mia': dict(p=dict(mann=0, hoehe=.66, gewicht=.42, kraft=.52, brust=.45, gesicht={'nose/nose-point': .3, 'cheek/cheek-bones': .2}), haut='e6b79d', haar='c39a55', auge='5585a8', fris='zopf', oben=dict(f='17171b', druck=('RHEIN', 'AUDIO', 'LABEL'), df='f4ecdc', saum=.04), hose=dict(f='7f97b8', art='jeans', rohr=.09, lang=.36), schuh=('ffffff', 'e9e6df', 'ff2a9a'), socke='f2f2f0'),
 'finn': dict(p=dict(mann=1, hoehe=.58, gewicht=.42, kraft=.48, gesicht={'nose/nose-point': .2}), haut='e2b194', haar='9c5a26', auge='4a7a5a', fris='seite', sommer=1., stoppel=.25, oben=dict(f='2d5480', art='hoodie', arm=1.93, weit=.024, aermel=.026), hose=dict(f='75644c', art='stoff', rohr=.074), schuh=('e8e4da', '74482a', 'e8e4da')),
 'nova': dict(p=dict(mann=0, hoehe=.66, gewicht=.44, kraft=.6, brust=.45, herkunft={'caucasian': .5, 'asian': .5}, gesicht={'cheek/cheek-bones': .4}), haut='d9a88c', haar='d62a80', auge='3a8a7a', fris='bob', oben=dict(f='15151d', muster='neon', saum=.05), hose=dict(f='20212a', art='cargo', rohr=.078), schuh=('18e0f0', '1c1c24', 'ff2a9a')),
 'rave': dict(p=dict(mann=1, hoehe=.6, gewicht=.45, kraft=.58), haut='cb9a7c', haar='d9d5ca', auge='2a6a5a', fris='locken', stoppel=.3, oben=dict(f='46206e', muster='batik', weit=.024, aermel=.026), hose=dict(f='17171b', art='cargo', rohr=.085), schuh=('18e0f0', '20202a', 'ff2a9a')),
 'ida': dict(p=dict(mann=0, alt=.45, hoehe=.62, gewicht=.56, kraft=.5, brust=.55), haut='dba78a', haar='9a4320', auge='4a7a4a', fris='locken', sommer=.7, oben=dict(f='47683f', muster='blumen', weit=.02, aermel=.028, saum=-.06), hose=dict(f='5d4a36', art='stoff', rohr=.085), schuh=('e8e4da', '6a4426', 'd8b060')),
 'security': dict(p=dict(mann=1, alt=.35, hoehe=.70, gewicht=.62, kraft=.9, gesicht={'chin/chin-width': .5, 'neck/neck-scale-horiz': .4}), haut='c48e6c', haar='1a1512', auge='3a2a1a', fris='rasur', stoppel=.7, oben=dict(f='15161b', weit=.012), weste=dict(f='24262c', druck=('EVT', 'MEDIA', 'CREW'), df='ffe000'), hose=dict(f='1a1b21', art='cargo', rohr=.08), schuh=('15151a', '17171c', '17171c'), stiefel=True)}
def dreiecke(F): return np.array([t for f in F for t in [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]], int)
def saum(P, F, tief=.018, dick=.005):  # Stoffkante nach innen umschlagen
    z = {}
    for f in F:
        for i in range(len(f)): z[(f[i], f[(i + 1) % len(f)])] = 1
    r = [e for e in z if (e[1], e[0]) not in z]; rp = sorted({i for e in r for i in e}); N = kl.normale(P, F); nb = {i: [] for i in rp}; rs = set(rp)
    for f in F:
        for i in f:
            if i in rs: nb[i] += [j for j in f if j not in rs]
    neu = {}; Q = list(P); R = np.array([P[nb[i]].mean(0) - P[i] if nb[i] else [0, 0, 0] for i in rp]); m = {i: j for j, i in enumerate(rp)}; L = [[] for _ in rp]
    for a, b in r: L[m[a]].append(m[b]); L[m[b]].append(m[a])
    for _ in range(6): R = np.array([(R[j] + sum(R[q] for q in L[j])) / (1 + len(L[j])) for j in range(len(rp))])
    for j, i in enumerate(rp): d = R[j] / max(1e-6, np.linalg.norm(R[j])); neu[i] = (len(Q), len(Q) + 1); Q += [P[i] - N[i] * dick, P[i] + d * tief - N[i] * dick * 1.2]
    G = list(F)
    for a, b in r: G += [[b, a, neu[a][0], neu[b][0]], [neu[b][0], neu[a][0], neu[a][1], neu[b][1]]]
    return np.array(Q), G, rp
def randweite(P, rp): from scipy.spatial import cKDTree; return cKDTree(P[rp]).query(P)[0] if len(rp) else np.full(len(P), 9.)
def glatt_w(W, F, n=12): return kl.lap(len(W), F, W, n, .6)
class Teil:  # ein Stueck der Figur in voller Feinheit
    def __init__(s, nr, P, F, W, c=None, uv=None, rand=None, zu=None): s.nr, s.P, s.T, s.W = nr, np.asarray(P, float), dreiecke(F) if not isinstance(F, np.ndarray) else F, W; s.c = s.P.copy() if c is None else c; s.uv = np.zeros((len(s.P), 2)) if uv is None else uv; s.r = np.full(len(s.P), 9.) if rand is None else rand; s.zu = np.zeros(len(s.P)) if zu is None else zu
def kapuze(J, N=40, M=14):  # liegt im Nacken: Wulst um den Hals, hinten dick, vorn offen
    P, F = [], []
    for i in range(N + 1):
        w = (i / N * 2 - 1) * 2.75 + np.pi; hi = .5 - .5 * np.cos(w); hi = (1 + np.cos(w - np.pi)) / 2; r0 = .078 + .018 * hi; m = J['neck'] + [np.sin(w) * r0, .012 - .030 * (1 - hi) + .004 * hi, np.cos(w) * (r0 + .03 * hi) - .012]; a = .013 + .034 * hi ** 1.5; b = .020 + .050 * hi ** 1.3; aus = np.array([np.sin(w), -.25 - .5 * hi, np.cos(w)]); aus /= np.linalg.norm(aus); up = np.array([0, 1, 0]) - aus * aus[1]; up /= np.linalg.norm(up)
        for j in range(M): x = j / M * 2 * np.pi; f = 1 + .10 * np.sin(x * 3 + w * 2); P.append(m + aus * np.cos(x) * a * f - up * (-np.sin(x) * b * f + b * .35 * hi))
    for i in range(N):
        for j in range(M): a, b = i * M + j, i * M + (j + 1) % M; F.append([a, b, b + M, a + M])
    F += [list(range(M))[::-1], list(range(N * M, N * M + M))]; return np.array(P), F
def buendchen(P, F, W, hoch=.010, dick=.0036, M=72, Q=8):
    """Gestricktes Band um jede Oeffnung, deckt den Schnitt sauber ab"""
    n = {}; [(n.setdefault(a, []).append(b), n.setdefault(b, []).append(a)) for a, b in kl.rand_(F)]; frei = set(n); N = kl.normale(P, F); A_, B_, C_ = [], [], []; weich = lambda x, z: np.fft.irfft(np.fft.rfft(x, axis=0) * (np.arange(M // 2 + 1) <= z)[:, None], M, axis=0)
    while frei:
        a = frei.pop(); r = [a]
        while True:
            w = [b for b in n[r[-1]] if b in frei]
            if not w: break
            r.append(w[0]); frei.discard(w[0])
        if len(r) < 14 or a not in n[r[-1]]: continue
        r = np.array(r + [a]); q = P[r]; l = np.r_[0, np.cumsum(ln(np.diff(q, axis=0)))]; x = np.linspace(0, l[-1], M, endpoint=False); q = weich(np.stack([np.interp(x, l, q[:, j]) for j in range(3)], 1), 7); o = weich(np.stack([np.interp(x, l, N[r][:, j]) for j in range(3)], 1), 5); t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t /= ln(t)[:, None]; o -= t * (o * t).sum(1)[:, None]; o /= np.maximum(ln(o), 1e-6)[:, None]; u = np.cross(t, o); g = W[r[np.searchsorted(l, x).clip(0, len(r) - 1)]]; b = sum(map(len, A_))
        for j in range(Q): w = j / Q * 2 * np.pi; A_.append(q + o * (np.cos(w) * dick + .001) + u * np.sin(w) * hoch); C_.append(g)
        for i in range(M):
            for j in range(Q): c, d, i2, j2 = b + j * M + i, b + (j + 1) % Q * M + i, b + j * M + (i + 1) % M, b + (j + 1) % Q * M + (i + 1) % M; B_.append([c, i2, j2, d])
    if not A_: return None
    A_ = np.concatenate(A_); C_ = np.concatenate(C_); T_ = np.array(dreiecke(B_)).reshape(-1, 3); h = len(A_) // (M * Q); nach = np.concatenate([np.tile(A_[i * M * Q:(i + 1) * M * Q].reshape(Q, M, 3).mean(0), (Q, 1)) for i in range(h)]); e0 = A_[T_]; aus = (np.cross(e0[:, 1] - e0[:, 0], e0[:, 2] - e0[:, 0]) * (e0.mean(1) - nach[T_].mean(1))).sum(1); T_ = np.where(aus[:, None] < 0, T_[:, ::-1], T_); return A_, T_, C_
LEUTE |= tier.LEUTE
_u = np.zeros((len(k.V0), 2)); [_u.__setitem__(f, k.UV[g]) for g_ in k.G['body'] for f, g in [(k.F[g_], k.FT[g_])]]; WZ = None
def baue(name):
    global WZ, KV; WZ = maske('aureolae', _u) > .3
    L = LEUTE[name]; t0 = time.time(); H.bpy = bpy; bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(sum(map(ord, name))); mann = L['p']['mann'] > .5; V = k.haltung(k.forme(L['p'])); V = tier.form(V) if L.get('tier') else V; J = kl.mitten(V); Ca = k.V0 * .1; hy = k.gelenk(Ca, 'l-eye')[1]; Fk = [k.F[f] for f in k.G['body']]; B = kl.baum(V, Fk); N = kl.normale(V, Fk); T = []
    weg = kl.M[:, [2, 13, 14, 11, 12]].sum(1) > .6; Vg = kl.lap(len(V), Fk, V, 5, .5); br = np.clip(kl.M[:, 1] * 1.5, 0, 1)[:, None]; Vg = V * (1 - br) + (Vg + N * .004) * br; wd = np.sqrt(((Vg[:, None] - V[:13380][WZ[:13380]][::3][None]) ** 2).sum(-1)).min(1); Vg = kl.lap(len(V), Fk, Vg, 80, (.6 * np.clip((.06 - wd) / .04, 0, 1))[:, None]); B = kl.baum(Vg, Fk); koe = kl.objekt('k', Vg, [f for f in Fk if not weg[f].any()])
    kl.WARZE[:] = [V[i] for i in range(13380) if WZ[i]]
    def gew(P, F, glatt=12): return glatt_w(kl.M[kl.naechste(P, V)], F, glatt)
    o = L['oben']; h = L['hose']; P, F = kl.hose(V, B, lang=h.get('lang', .95), rohr=h['rohr']); pin = np.clip((P[:, 1] - J['leg'][1] - .05) / .03, 0, 1); P, F = kl.simuliere(kl.objekt('h', P, F), [koe], 30, pin=pin, steif=25, biege=1.2, schrumpf=-.04); P = kl.randglatt(P, F, 4); ho = kl.objekt('ho', P, F); W = gew(P, F); P, F, r = saum(P, F); W = np.r_[W, W[np.repeat(r, 2)]]; T.append(Teil(3, P, F, W, rand=randweite(P, r))); Ph, Fh = P, F
    P, F = kl.oberteil(V, B, arm=o.get('arm', .55 if mann else .42), saum=o.get('saum', -.03), kragen=o.get('kragen', .012 if mann else .020), tief=o.get('tief', .010 if mann else .022), unten=.92 if mann else 1.0, eng=1.15 if o.get('art') == 'hoodie' else 0., weit=o.get('weit', .014), aermel=o.get('aermel', .02)); hood = o.get('art') == 'hoodie'; P, F = kl.simuliere(kl.objekt('o', P, F), [koe, ho], 40, pin=kl.schulterhalt(P, J), steif=14 if hood else 10, biege=1.5 if hood else .15, schrumpf=-.05 if hood else -.03); P = kl.randglatt(kl.lap(len(P), F, P, 2, .5), F, 8); ob = kl.objekt('ob', P, F); W = gew(P, F); bd = buendchen(P, F, W); P, F, r = saum(P, F); W = np.r_[W, W[np.repeat(r, 2)]]; T.append(Teil(2, P, F, W, rand=randweite(P, r))); Bo = kl.baum(P, F); T.append(Teil(2, *bd))
    hn = kl.normale(Ph, Fh); unter = np.array([Bo.ray_cast(Vector(x - m * .012), Vector(m), .09)[0] is not None for x, m in zip(Ph, hn)], float); unter = np.clip(kl.lap(len(Ph), Fh, unter[:, None], 6) * 1.6 - .3, 0, 1); T[0].P = Ph - hn * unter * .016  # Hose unter dem Hemd schmaler, sonst drueckt sie beim Gehen durch
    if hood: P, F = kapuze(J); F = [f[::-1] for f in F]; W = np.zeros((len(P), 16)); W[:, 1] = 1; T.append(Teil(2, P, F, W))
    if 'weste' in L: P, F = kl.oberteil(V, B, arm=-.10, saum=.06, kragen=.03, weit=.032, aermel=0, tief=.05); P = kl.abstand(P, kl.baum(*(lambda q: (q.P, q.T.tolist()))(T[1])), .008); P = kl.lap(len(P), F, P, 3); W = gew(P, F); W[:, 1] += W[:, [3, 4, 5, 6]].sum(1); W[:, [3, 4, 5, 6]] = 0; bd = buendchen(P, F, W, .010, .0075); T.append(Teil(5, *bd)); P, F, r = saum(P, F, .02, .012); W = np.r_[W, W[np.repeat(r, 2)]]; T.append(Teil(5, P, F, W, rand=randweite(P, r)))
    print(name, 'Kleidung', round(time.time() - t0, 1), flush=True)
    # Schuhe
    st = bool(L.get('stiefel')); sv, sn = S.netz_(st, .021 if st else .018); sn = sn[:, ::-1]; tl = S.teile(sv[sn].mean(1), st); wer = tl.argmin(-1)
    for s, x in ((-1, 11), (1, 12)):
        i = np.nonzero((kl.M[:, x] > .5) & (np.arange(len(V)) < 13380))[0]; fu = V[i]; kn = J['foot'] * [s, 1, 1]; ze = fu[fu[:, 2] > fu[:, 2].max() - .03].mean(0); fe = fu[fu[:, 2] < fu[:, 2].min() + .03].mean(0); d = (ze - fe) * [1, 0, 1]; le = np.linalg.norm(d) + .045; d /= np.linalg.norm(d); q = np.array([d[2], 0, -d[0]]) * s
        P = fe * [1, 0, 1] - d * .022 + sv[:, :1] * q * le * 1.0 + sv[:, 1:2] * [0, le, 0] + sv[:, 2:] * d * le; P[:, 1] -= .03 * le; W = np.zeros((len(P), 16)); W[:, x] = 1; D = sn if s > 0 else sn[:, ::-1]
        for a in range(4):
            g = D[wer == a]; u, g2 = np.unique(g, return_inverse=True); T.append(Teil(6 + a, P[u], g2.reshape(-1, 3), W[u], c=sv[u].astype(float), rand=np.full(len(u), 9.)))
    # Haut, nur wo man sie sieht
    sicht = np.ones(len(V), bool); Bh = kl.baum(Ph, Fh); Bw = [Bo, Bh]
    for i in np.nonzero(kl.M[:, 2] < .5)[0]:
        if i < 13380: sicht[i] = not any(b.ray_cast(Vector(V[i]) - Vector(N[i]) * .028, Vector(N[i]), .10)[0] is not None for b in Bw)
    sicht[(V[:, 1] < (.30 if st else .10)) & (kl.M[:, [8, 10, 11, 12]].sum(1) > .5)] = False; F_h = [f for f in Fk]
    for _ in range(2): s2 = sicht.copy(); [s2.__setitem__(f, True) for f in F_h if sicht[f].any()]; sicht = s2
    sicht[(V[:, 1] < .07) & (kl.M[:, [8, 10, 11, 12]].sum(1) > .5)] = False
    wd = np.sqrt(((V[:13380, None] - V[:13380][WZ[:13380]][::3][None]) ** 2).sum(-1)).min(1); sicht[:13380][wd < .075] = False
    F1 = [(f, k.FT[g]) for f, g in zip(Fk, k.G['body']) if sicht[f].any() and not (V[f, 1] < .05).all()]; ek = {}; I, U, G = [], [], []  # an UV-Naehten trennen
    for f, g in F1:
        z = []
        for a, b in zip(f, g):
            if (a, b) not in ek: ek[(a, b)] = len(I); I.append(a); U.append(k.UV[b])
            z.append(ek[(a, b)])
        G.append(z)
    I = np.array(I); hq = Ca[I] - [0, hy, 0]; kopfhaut = V[I].copy(); T.append(Teil(0, kopfhaut, G, kl.M[I], c=hq, uv=np.array(U), zu=(kl.M[I][:, 2] > .3) * 1.)); T[-1].N = N[I]
    for s in ('l', 'r'):
        Fe = [k.F[f] for f in k.G[f'helper-{s}-eye']]; i = sorted({j for f in Fe for j in f}); m = {a: b for b, a in enumerate(i)}; c0 = Ca[i].mean(0); e = V[i]; W = np.zeros((len(i), 16)); W[:, 2] = 1; T.append(Teil(1, e, [[m[j] for j in f] for f in Fe], W, c=(Ca[i] - c0) / np.linalg.norm(Ca[i] - c0, axis=1).max()))
    # Haare
    St = []; Fkopf = [f for f in Fk if (kl.M[f, 2] > .5).all()]; Ba = kl.baum(np.r_[V, T[1].P], Fkopf + [f for f in Fk if (kl.M[f, 15] > .3).any() and not (kl.M[f, 2] > .5).all()] + [[a + len(V) for a in t] for t in T[1].T.tolist()])
    if L.get('tier'): ohr = maske('ears', _u); fm = tier.fellfeld(Ca - [0, hy, 0], kl.M, ohr); T[-3].r = (10 + fm[I]).astype(float); St = tier.fell(V, [f for f in Fk if sicht[f].all()], Ca, N, hy, rng, sicht, ohr, kl.baum(np.r_[P_ := T[1].P, T[0].P], T[1].T.tolist() + [[a + len(P_) for a in t] for t in T[0].T.tolist()]), J); KV = (V[:13380] + [0, .022, 0]) * MASS
    elif L['fris'] != 'rasur': St = H.frisur(L['fris'], V, Fkopf, Ca, N, Ba, hy, rng, kopfteile=len(Fkopf))
    Sb = H.vollbart(V, Fkopf, Ca, N, hy, rng) if L.get('bart') else []; print(name, 'Haare', len(St), len(Sb), round(time.time() - t0, 1), flush=True)
    for t in T: t.P = (t.P + [0, .022, 0]) * MASS
    St = [((p + [0, .022, 0]) * MASS, n, b * MASS, z) for p, n, b, z in St]; Sb = [((p + [0, .022, 0]) * MASS, n, b * MASS, z) for p, n, b, z in Sb]; J = {a: (np.array(b) + [0, .022, 0]) * MASS for a, b in k.punkte(V).items()}; return L, T, St, Sb, J
K11 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 8, 10, 4, 6, 1]  # Fuesse, Haende und Hals laufen auf den elf Knochen des Spiels
def elf(W): X = np.zeros((len(W), 11)); [X.__setitem__((slice(None), b), X[:, b] + W[:, a]) for a, b in enumerate(K11) if a != 15]; X[:, 1] += W[:, 15] * .55; X[:, 2] += W[:, 15] * .45; return X
def vier(X): i = np.argsort(-X, 1)[:, :4]; w = np.take_along_axis(X, i, 1); w = np.where(w < .02, 0, w); w /= np.maximum(w.sum(1, keepdims=True), 1e-6); return i.astype(np.uint8), w.astype(F_)
_ma = {}
def maske(n, uv):
    if n not in _ma: from PIL import Image; _ma[n] = np.asarray(Image.open(f'{k.W}/textures/mpfb_{n}.jpg').convert('L'), F_) / 255
    m = _ma[n]; x = np.clip(uv[:, 0] * 2048 - .5, 0, 2046); y = np.clip((1 - uv[:, 1]) * 2048 - .5, 0, 2046); i, j = x.astype(int), y.astype(int); a, b = x - i, y - j; return (m[j, i] * (1 - a) + m[j, i + 1] * a) * (1 - b) + (m[j + 1, i] * (1 - a) + m[j + 1, i + 1] * a) * b
def braue(q, L): x = np.abs(q[:, 0]); mi = np.interp(x, [.010, .016, .028, .038, .046, .053], [.0150, .0168, .0194, .0204, .0180, .0135]); br = np.interp(x, [.009, .013, .03, .044, .054], [.0, .0044, .0044, .0028, .0006]) * (1.02 if L['p']['mann'] > .5 else .80); d = np.abs(q[:, 1] - mi) / np.maximum(br, 1e-4); return stp(1.25, .5, d) * (q[:, 2] > .03) * (x > .0095) * (x < .0535)
def hoehe(nr, a, L):  # feines Relief in Metern
    p, q = a['p'], a['c']; h = np.zeros(len(p), F_); m = nr == 0
    if m.any():
        z = q[m]; kopf = a['zu'][m]; po = fbm(z * 700, 2) - .5; li = maske('lips', a['uv'][m]); h0 = po * .00011 + (fbm(z * 180, 2) - .5) * .00016; h0 += li * (np.sin(z[:, 0] * 2600 + rau(z * 300) * 4) * .00012 - .0000); al = L['p'].get('alt', 0) + .12
        h0 -= kopf * al * .0006 * np.exp(-((np.sin((z[:, 1] + .004 * rau(z * 30)) * 420)) / .35) ** 2) * stp(.03, .045, z[:, 1]) * stp(.075, .06, z[:, 1]) * stp(.05, .03, np.abs(z[:, 0])); x = np.abs(z[:, 0]); h0 -= kopf * al * .0010 * np.exp(-((x - np.interp(z[:, 1], [-.066, -.035], [.031, .019])) / .0022) ** 2) * stp(-.070, -.06, z[:, 1]) * stp(-.03, -.04, z[:, 1]); h0 += braue(z, L) * kopf * .0004 * (fbm(z * np.array([300, 900, 300]), 2)); fn = maske('fingernails', a['uv'][m]); h0 += stp(.3, .6, fn) * .0005
        if L.get('tier'): h0 = po * .0004 - .0022 * tier.falten(z, x, z[:, 1], kopf, rau) + stp(.3, .6, fn) * .0005 + (a['r'][m] - 10) * (fbm(z * np.array([150, 40, 150]), 2) - .5) * .004
        h[m] = h0
    for i in (2, 5):
        m = nr == i
        if m.any(): z = p[m]; r = a['r'][m]; na = np.exp(-((r - .024) / .0016) ** 2) + .6 * np.exp(-((r - .019) / .0012) ** 2); rippe = (np.sin(ln(z[:, [0, 2]] - [0, z[:, 2].mean()]) * 0 + np.arctan2(z[:, 0], z[:, 2]) * 260) * .0005) * (r < .02) if i == 2 else 0; h[m] = -na * .0009 + rippe + (fbm(z * np.array([22, 9, 22]), 3) - .5) * .006 * (1 if i == 2 else .3)
        if i == 5 and m.any(): h[m] += .004 * stp(.0, .25, np.abs(np.sin(p[m][:, 1] * 62)))
    m = nr == 3
    if m.any(): z = p[m]; r = a['r'][m]; sn = np.abs(a['naht'][m]); h[m] = -.0012 * np.exp(-(sn / .0022) ** 2) + .0010 * np.exp(-((sn - .006) / .003) ** 2) - .0009 * np.exp(-((r - .03) / .0016) ** 2) + (fbm(z * np.array([16, 22, 16]), 3) - .5) * .009 + a['tasche'][m] * .0025
    m = nr == 7
    if m.any(): z = q[m]; h[m] = -.0012 * (np.abs(((z[:, 1] * 1.2 + z[:, 2] * .9) * 9) % 1 - .5) < .03) + (fbm(z * 130, 2) - .5) * .0006
    m = nr == 6
    if m.any(): z = q[m]; h[m] = .0012 * np.sign(np.sin(z[:, 2] * 150)) * (z[:, 1] < .05) - .0016 * np.exp(-((z[:, 1] - .07) / .005) ** 2)
    m = nr == 10
    if m.any(): h[m] = (fbm(p[m] * np.array([150, 14, 150]), 2) - .5) * .004
    return h
def farbe(nr, a, L):
    p, q = a['p'], a['c']; n = len(p); c = np.zeros((n, 3), F_); r = np.full(n, .85, F_); w = np.ones(n, F_); f7 = fbm(p * 7); mann = L['p']['mann'] > .5
    m = nr == 0
    if m.any() and L.get('tier'): c[m], r[m] = tier.haut(q[m], a['uv'][m], a['r'][m] - 10, L, a['zu'][m], C, maske, fbm, rau, H)
    elif m.any():
        z = q[m]; uv = a['uv'][m]; kopf = a['zu'][m] > .5; ha = C(L['haut']); hr = C(L['haar']); x = np.abs(z[:, 0]); y = z[:, 1]; s = z.copy(); s[:, 0] = x; hell = ha.mean(); K = kopf[:, None]; nn = fbm(z * 14); fl = fbm(z * 55)
        h = ha * (.93 + .10 * nn + .07 * fl)[:, None]; g = lambda X, Y, Z, W: np.exp(-(ln(s - v3(X, Y, Z)) / W) ** 2)
        rot = (.55 * g(.040, -.032, .085, .022) + .65 * g(0, -.036, .125, .014) + .7 * stp(.3, .7, maske('ears', uv)) + .25 * g(0, -.095, .11, .016)) * kopf * (.5 + .9 * fl); rot += (1 - kopf) * .35 * stp(.35, .7, nn); h = h * mix(np.ones(3), v3(1.07, .80, .76) if hell > .45 else v3(1.05, .86, .82), np.clip(rot, 0, 1)[:, None]); gelb = stp(.02, .05, y) * kopf * .35; h = h * mix(np.ones(3), v3(1.02, 1., .93), gelb[:, None])
        lid = stp(.15, .8, maske('eyelids', uv)) * kopf; h = h * (1 - (.18 if not mann else .09) * lid)[:, None] * mix(np.ones(3), v3(1., .90, .90), lid[:, None]); h = h * (1 - .16 * g(.030, -.013, .10, .009) * kopf)[:, None]
        e = np.hypot((x - .0314) / .0125, (y - .0) / .0052); kante = np.exp(-((e - 1.02) / .17) ** 2) * kopf * (z[:, 2] > .06); h = h * (1 - np.where(y > -.0005, .88 if not mann else .6, .45 if not mann else .22) * kante)[:, None]; h = mix(h, ha * v3(1., .62, .58), (np.exp(-(ln(s[:, :2] - v3(.0195, -.0008)) / .0022) ** 2) * kopf)[:, None])
        li = stp(.25, .75, maske('lips', uv)); lf = (ha * v3(.84, .50, .50) if not mann else ha * v3(.90, .66, .63)) if hell > .45 else ha * v3(1.12, .74, .74); h = mix(h, lf * (.85 + .3 * fl)[:, None], (li * .85)[:, None]); mu = np.exp(-((y + .0673) / .0011) ** 2) * stp(.027, .022, x) * kopf * (z[:, 2] > .05); h = h * (1 - .75 * mu)[:, None]; im = stp(.3, .7, maske('inside-mouth', uv)); h = mix(h, v3(.16, .05, .05), im[:, None]); na = g(.0095, -.0435, .108, .0042) * kopf; h = h * (1 - .55 * na)[:, None]
        if L.get('sommer'): sp = stp(.72, .80, rau(z * 620)) * stp(.35, .6, fbm(z * 40)) * np.clip(g(.03, -.022, .10, .035) + .7 * g(0, -.02, .12, .02) + .25 * g(0, .05, .1, .05) + .35 * (1 - kopf), 0, 1); h = h * (1 - .38 * L['sommer'] * sp[:, None] * v3(.6, .9, 1.1))
        ba = stp(-.006, .006, H.bart(z)) * kopf
        if L.get('stoppel') or L.get('bart'): d = L.get('stoppel', 1.1); pu = stp(.45, .62, rau(z * 1500)); h = mix(h, hr * .7 + ha * .22, (ba * np.clip(d * (.30 + .65 * pu), 0, .95))[:, None])
        elif mann: h = h * (1 - .05 * ba)[:, None]
        br = braue(z, L) * kopf; hb = stp(.30, .62, fbm(np.stack([z[:, 0] * 260, z[:, 1] * 900 - x * 500, z[:, 2] * 200], -1), 2)); h = mix(h, hr * .55, (br * (.22 + .66 * hb) * .9)[:, None])
        hf = H.feld(z) + .007 * (fbm(z * 130, 2) - .5); hk = stp(-.0015, .0055, hf) * kopf; ras = L['fris'] == 'rasur'; pu = stp(.38, .62, rau(z * 1250)); h = mix(h, (hr * .8 + ha * (.20 if ras else .06)) * (.8 + .4 * fl)[:, None], (hk * ((.62 + .36 * pu) if ras else .93))[:, None])
        fn = stp(.3, .6, maske('fingernails', uv)); nl = C(L['schuh'][2]) if not mann else ha * v3(1.06, .96, .94); h = mix(h, nl, (fn * (.85 if not mann else .6))[:, None]); kn = fbm(z * 90) * (1 - kopf); c[m] = h; rr = .46 + .05 * fl - .06 * (g(0, .04, .1, .045) + g(0, -.03, .12, .016)) * kopf - .14 * li * (not mann) - .05 * li; rr = np.where(hk > .5, .62, rr); rr = np.where(fn > .5, .30, rr); r[m] = np.maximum(rr, .28)
    m = nr == 1
    if m.any(): z = q[m]; d = ln(z[:, :2] - v3(0, 0)); d = np.where(z[:, 2] < 0, 9, d); au = C(L['auge']); w_ = np.arctan2(z[:, 1], z[:, 0]); st = .7 + .7 * rau(np.stack([np.cos(w_) * 14, np.sin(w_) * 14, d * 6], -1)); e = (v3(.62, .47, .36) if L.get('tier') else v3(.90, .87, .84)) * (1 - .10 * stp(.55, .9, d))[:, None] * mix(np.ones(3), v3(1, .86, .84), stp(.6, 1., d)[:, None]); ir = au * (st * np.interp(d, [0, .2, .36, .46, .50], [.9, 1.25, 1.0, .65, .25]))[:, None]; e = mix(e, ir, stp(.52, .47, d)[:, None]); e = e * stp(.16, .20, d)[:, None]; e = np.where((ln(z[:, :2] - v3(-.14, .17)) < .055)[:, None], .95, e); c[m] = e * (1 - .45 * stp(.05, .45, z[:, 1]))[:, None]; r[m] = .06
    for i, was in ((2, 'oben'), (5, 'weste')):
        m = nr == i
        if not m.any(): continue
        D = L[was]; z = p[m]; rd = a['r'][m]; sh = C(D['f']); fd = .95 + .10 * fbm(z * 60, 2); f = sh * np.ones((m.sum(), 1)); mu = D.get('muster'); by = a['brust']; ws = np.ones(m.sum(), F_) if (mu or i == 5 or was != 'oben') else np.zeros(m.sum(), F_); x = np.abs(z[:, 0]); y = z[:, 1]
        if mu == 'batik': w_ = np.arctan2(z[:, 0], y - by + .1) * 3 + ln((z - v3(0, by - .1, 0))[:, :2]) * 30 + 3.5 * fbm(z * 7); t = .5 + .5 * np.sin(w_); f = mix(sh * 1., C('e02a8a'), (t ** 1.6)[:, None]); f = mix(f, C('ff9a2a'), ((.5 + .5 * np.sin(w_ * .5 + 1)) ** 4)[:, None]); f = mix(f, v3(.95, .92, .88), (stp(.62, .75, fbm(z * 16)) * .55)[:, None])
        if mu == 'neon': l1 = np.abs((y * 9 + x * 4) % 1 - .5) < .045; f = np.where((l1 & (y < by + .06))[:, None], C('18f0ff'), f); f = np.where((np.abs(x - .12 - .1 * (by - y)) < .004)[:, None], C('ff2a9a'), f)
        if mu == 'blumen':
            G = 11.; u = np.stack([np.arctan2(z[:, 0], z[:, 2]) * .20 * G, y * G], -1); ce = np.floor(u); 
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1): e_ = ce + [dx, dy]; zf = rau(np.c_[e_ * 7.31, e_[:, :1] * 3.7]); zf2 = rau(np.c_[e_ * 3.17 + 9, e_[:, 1:] * 5.1]); d_ = u - e_ - .5 - np.stack([zf - .5, zf2 - .5], -1) * .8; rr_ = ln(d_); bl = .17 + .10 * np.cos(np.arctan2(d_[:, 1], d_[:, 0]) * 5 + zf * 9) + .1 * zf2; f = np.where((rr_ < bl)[:, None], np.where((rr_ < .07)[:, None], C('ffcf3a'), np.where((zf > .5)[:, None], C('f2e4d0'), C('d86a5a'))), f)
        if mu == 'tarn': f = tarn(z, f)
        if 'f2' in D:
            ar = a['w'][m][:, 3:7].sum(1); f2 = C(D['f2']); J = a['J']; s2 = np.stack([x, y, z[:, 2]], 1); ach = J['fore'] - J['arm']; t_ = ((s2 - J['arm']) @ ach) / (ach @ ach); aer = stp(.10, .16, t_ + .35 * np.clip(y - J['arm'][1], -.1, .1)) * (ar > .25); g_ = f2 * np.ones((m.sum(), 1))
            if mu == 'streifen': f = np.where((np.sin(z[:, :1] * 48) > 0), f, C('f2ead8')); g_ = np.where((np.sin(t_ * 24) > 0)[:, None], sh, C('f2ead8'))
            if mu == 'tarn': g_ = tarn(z + 3, g_)
            if mu == 'neon': g_ = np.where((np.abs((t_ * 2.4) % 1 - .5) < .05)[:, None], C('ff2a9a'), g_)
            f = mix(f, g_, aer[:, None])
            if mu != 'neon': f = np.where(((np.abs(t_ - .46) < .022) | (np.abs(t_ - .54) < .022))[:, None] * (aer > .5)[:, None], C(D['bd']), f)
        if D.get('druck'): s_ = druck(z, D['druck'], by); df = C(D['df']) if 'df' in D else C('17171b') if sh.mean() > .45 else C('f4ecdc'); ris = 1 - .25 * stp(.55, .75, fbm(z * 130, 2)); f = mix(f, df, (s_ * ris)[:, None]); ws = np.maximum(ws, stp(.15, .5, s_))
        if D.get('art') == 'hoodie': f = np.where((rd < .045)[:, None], f * .82, f); ta = (np.abs(x - .0) < .17) & (z[:, 2] > 0); tl = np.abs(np.maximum(x - .15 - .0, np.abs(y - by + .36) - .10)) < .002; f = np.where((ta & tl)[:, None], f * .55, f); ko = (np.abs(x - .035 - .004 * np.sin(y * 60)) < .0035) & (z[:, 2] > 0) & (y > by + .0) & (y < by + .17); f = np.where(ko[:, None], v3(.90, .88, .84), f); ws = np.maximum(ws, ko * 1.)
        if i == 5: ref = (np.abs(y - by + .23) < .022); f = np.where(ref[:, None], v3(.80, .82, .80), np.where((np.abs(np.abs(y - by + .23) - .032) < .010)[:, None], C('ffe000'), f)); f = np.where(((x < .0045) & (z[:, 2] > 0))[:, None], v3(.06, .06, .06), f)
        kr = np.where(rd < .022, .93, 1.); c[m] = f * (fd * kr * (.92 + .16 * f7[m]))[:, None]; r[m] = .90; w[m] = ws
    m = nr == 3
    if m.any():
        D = L['hose']; z = p[m]; f = C(D['f']) * np.ones((m.sum(), 1)); f = tarn(z, f * .85) if D.get('muster') == 'tarn' else f; sn = np.abs(a['naht'][m]); rd = a['r'][m]; y = z[:, 1]; vo = z[:, 2] > 0; J = a['J']
        if D['art'] == 'jeans': kn = np.exp(-((y - J['shin'][1]) / .13) ** 2) * .28 + np.exp(-((y - J['leg'][1] + .2) / .17) ** 2) * .36; mi = np.exp(-((np.abs(z[:, 0]) - J['leg'][0] * 1.15) / .05) ** 2); wa = kn * mi * vo * (.6 + .8 * fbm(z * np.array([9, 30, 9]), 3)); fa = (.80 + .28 * fbm(z * np.array([420, 60, 420]), 2)) * (.9 + .2 * f7[m]); f = f * fa[:, None]; f = mix(f, mix(f, v3(.74, .80, .88), .55), np.clip(wa, 0, 1)[:, None]); st = (np.abs(sn - .007) < .0011) | (np.abs(rd - .030) < .0011) | (np.abs(a['tasche'][m] - .5) < .16); f = np.where((st & (np.sin(y * 900 + z[:, 0] * 700) > -.5))[:, None], C('b9803a') * .9, f); f = f * (1 - .25 * np.exp(-(sn / .003) ** 2))[:, None]
        else: f = f * (.92 + .16 * fbm(z * 60, 2))[:, None] * (1 - .25 * np.exp(-(sn / .003) ** 2))[:, None] * (1 - .35 * (np.abs(a['tasche'][m] - .5) < .2))[:, None]
        c[m] = f; r[m] = .9
    so, ob, bd = map(C, L['schuh'])
    m = nr == 6; z = q[m]; c[m] = np.where((np.abs(z[:, 1:2] - .07) < .006), bd * np.ones((m.sum(), 1)), so * (.86 + .2 * f7[m])[:, None] * (1 - .35 * stp(.05, .0, z[:, 1]))[:, None]); r[m] = .6
    m = nr == 7; z = q[m]; st_ = np.abs(z[:, 1] - .20 + (z[:, 2] - .45) * .35) < .022; f = np.where((st_ & (np.abs(z[:, 2] - .42) < .16) & (not L.get('stiefel')))[:, None], bd, ob); f = np.where((z[:, 2] > .80)[:, None], ob * .9 + .05, f); c[m] = f * (.88 + .2 * f7[m])[:, None]; r[m] = .58
    m = nr == 8; c[m] = ob * .85; r[m] = .85; m = nr == 9; c[m] = (so if not L.get('stiefel') else ob * 1.5) * np.where(np.sin(q[m][:, :1] * 400) > 0, 1, .86); r[m] = .85
    m = nr == 10
    if m.any(): hr = C(L['haar']); st = fbm(p[m] * np.array([170, 12, 170]), 2); c[m] = hr * (.42 + .95 * st)[:, None]; r[m] = .5
    return np.clip(c, 0, 1), r, w
def tarn(z, f): a = fbm(z * 5 + 3); b = fbm(z * 6 + 11); return np.where((a > .55)[:, None], f * .45, np.where((b > .54)[:, None], f * 1.25 + .06, f))
_dr = {}
def druck(z, tx, by, b=.345):  # eigener Schriftzug auf Brust und Ruecken
    from PIL import Image, ImageDraw, ImageFont; from fontTools.ttLib import TTFont; import io
    W, Hh = 1800, 1050
    if tx not in _dr:
        t = TTFont(_d + '/../../godot/schrift/bowlby.woff2'); t.flavor = None; B = io.BytesIO(); t.save(B); im = Image.new('L', (W, Hh)); d = ImageDraw.Draw(im)
        for hoch, y, s in ((285, 225, tx[0]), (285, 555, tx[1]), (150, 870, tx[2])):
            g = 60
            while True:
                B.seek(0); f = ImageFont.truetype(B, g + 12); q = d.textbbox((0, 0), s, font=f)
                if q[2] - q[0] > 1620 or q[3] - q[1] > hoch: break
                g += 12
            B.seek(0); d.text((W / 2, y), s, 255, ImageFont.truetype(B, g), 'mm')
        _dr[tx] = np.asarray(im, F_) / 255
    a = _dr[tx]; vo = z[:, 2] > 0; ks = np.where(vo, .86, 1.1); mi = by - np.where(vo, .005, .0); x = np.where(vo, 1, -1) * z[:, 0] / (b * ks) + .5; y = (mi - z[:, 1]) / (b * ks * .583) + .5; i = np.clip(x * W, 0, W - 1).astype(int); j = np.clip(y * Hh, 0, Hh - 1).astype(int); return a[j, i] * (np.abs(x - .5) < .5) * (np.abs(y - .5) < .5)
def extra(a, L, J):  # Naehte und Taschen der Hose
    p = a['p']; s = p.copy(); s[:, 0] = np.abs(s[:, 0]); y = p[:, 1]; my = np.interp(y, [J['foot'][1], J['shin'][1], J['leg'][1], J['leg'][1] + .2], [J['foot'][2], J['shin'][2], J['leg'][2], J['leg'][2]]); mx = np.interp(y, [J['foot'][1], J['shin'][1], J['leg'][1]], [J['foot'][0], J['shin'][0], J['leg'][0]]); a['naht'] = np.where(s[:, 0] > mx, p[:, 2] - my + .012, 9.); l = J['leg'][1]; t = np.zeros(len(p), F_); art = L['hose']['art']
    box = lambda cx, cy, bx, by, k: 1 - stp(-k, k, np.maximum(np.abs(s[:, 0] - cx) - bx, np.abs(y - cy) - by)); hi = p[:, 2] < 0; t = np.where(hi, box(J['leg'][0] * .95, l - .0, .062, .068, .004), t); q = np.hypot(s[:, 0] - J['leg'][0] - .115, y - l - .125); t = np.where(~hi, 1 - stp(.105, .113, q), t)
    if art == 'cargo': t = np.maximum(t, (np.abs(p[:, 2] - my) < .075) * (s[:, 0] > mx) * (1 - stp(-.004, .004, np.abs(y - (J['shin'][1] + l) / 2 + .02) - .085)))
    a['tasche'] = t; a['J'] = J; a['brust'] = J['arm'][1] - .135 * MASS * (1. if L['p']['mann'] > .5 else .72); return a
def verdeckung(P, N, T, n=28, weit=.22):
    b = kl.BVHTree.FromPolygons([tuple(x) for x in P], T.tolist()); g = np.pi * (3 - 5 ** .5); D = np.array([[np.cos(g * i) * (1 - ((i + .5) / n)) ** .5, np.sin(g * i) * (1 - (i + .5) / n) ** .5, ((i + .5) / n) ** .5] for i in range(n)]); aus = np.zeros(len(P))
    for i in range(len(P)):
        m = N[i]; t = np.cross(m, [0, 1, .1]); t /= max(1e-6, np.linalg.norm(t)); u = np.cross(m, t); o = Vector(P[i] + m * .004); s = 0
        for d in D:
            h = b.ray_cast(o, Vector(t * d[0] + u * d[1] + m * d[2]), weit)[3]
            if h is not None: s += 1 - h / weit
        aus[i] = 1 - s / n
    return aus
def backe(hoch, lo, LS, J, W):
    """Bemalung und Relief der feinen Figur auf die Stufe uebertragen"""
    v, t, n, uv = lo; P, N, T, attr, nr = hoch; tri, bar = A.raster(uv, t, W); da = tri >= 0; Q = t[tri[da]]; b = bar[da][..., None]; p = (v[Q] * b).sum(1).astype(float); M = (n[Q] * b).sum(1); M /= np.maximum(ln(M), 1e-6)[:, None]; B = kl.BVHTree.FromPolygons([tuple(x) for x in P], T.tolist()); f = np.zeros(len(p), int); q = np.zeros((len(p), 3))
    for i, x in enumerate(p.tolist()): h = B.find_nearest(x); f[i] = h[2]; q[i] = h[0]
    K = T[f]; A0, B0, C0 = P[K[:, 0]], P[K[:, 1]], P[K[:, 2]]; e0, e1, e2 = B0 - A0, C0 - A0, q - A0; d00, d01, d11, d20, d21 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1), (e2 * e0).sum(1), (e2 * e1).sum(1); de = np.maximum(d00 * d11 - d01 * d01, 1e-16); y = np.clip((d11 * d20 - d01 * d21) / de, 0, 1); z = np.clip((d00 * d21 - d01 * d20) / de, 0, 1 - y); w = np.stack([1 - y - z, y, z], -1)[..., None]; g = (N[K] * w).sum(1); g /= np.maximum(ln(g), 1e-6)[:, None]; u = (g * M).sum(1) < .05; g[u] = M[u]
    a = {x: (o[K] * (w if o.ndim > 1 else w[..., 0])).sum(1).astype(F_) for x, o in attr.items()}; a['p'] = q.astype(F_); ni = nr[f]; L = LS[0][1]; a = extra(a, L, J); g0 = g.copy()
    e1, e2 = v[Q[:, 1]] - v[Q[:, 0]], v[Q[:, 2]] - v[Q[:, 0]]; u1, u2 = uv[Q[:, 1]] - uv[Q[:, 0]], uv[Q[:, 2]] - uv[Q[:, 0]]; d = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; d = np.where(np.abs(d) < 1e-12, 1e-12, d); tx = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / d[:, None]; bx = (e2 * u1[:, :1] - e1 * u2[:, :1]) / d[:, None]; tx -= M * (tx * M).sum(-1)[:, None]; tx /= np.maximum(ln(tx), 1e-9)[:, None]; ha = np.sign((np.cross(M, tx) * bx).sum(-1)); bt = np.cross(M, tx) * ha[:, None]
    if W >= 512:  # Relief als Bild, daraus die Neigung in Pixeln
        hb = np.zeros((W, W), F_); hb[da] = hoehe(ni, a, L); hb = A.fuell(hb, da); px = np.sqrt(np.maximum(1e-12, np.abs(np.linalg.norm(np.cross(e1, e2), axis=1) / np.abs(d)))) / W; gy, gx = np.gradient(hb); gx, gy = gx[da] / px, gy[da] / px; g = g - tx * np.clip(gx, -.7, .7)[:, None] - bt * np.clip(gy, -.7, .7)[:, None]; g /= ln(g)[:, None]
    tn = np.stack([(g * tx).sum(-1), (g * bt).sum(-1), np.maximum((g * M).sum(-1), .05)], -1); tn /= ln(tn)[:, None]; F0 = [farbe(ni, a, l) for _, l in LS]; r = F0[0][1]; return [bild(np.c_[c, ws], da) for c, _, ws in F0], bild(np.c_[tn[:, :2] * .5 + .5, a['ao'], r], da)
def verein(T):
    P = np.concatenate([t.P for t in T]); o = np.cumsum([0] + [len(t.P) for t in T]); Tr = np.concatenate([t.T + o[i] for i, t in enumerate(T)]); N = []
    for t in T:  # an UV-Naehten gemeinsam glaetten
        if hasattr(t, 'N'): N.append(t.N); continue
        N.append(A.normalen(t.P, t.T))
    nr = np.concatenate([np.full(len(t.T), t.nr) for t in T]); at = {'c': np.concatenate([t.c for t in T]), 'uv': np.concatenate([t.uv for t in T]), 'r': np.concatenate([t.r for t in T]) , 'zu': np.concatenate([t.zu for t in T]), 'w': np.concatenate([elf(t.W) for t in T])}; return P, np.concatenate(N), Tr, at, nr
def guss(hi, h=.0095, R=.024):
    """Alle Huellen zu einer geschlossenen Haut verschmelzen, sonst reisst das Vereinfachen fuer die Ferne Loecher"""
    from scipy.spatial import cKDTree; from scipy import ndimage as nd; from skimage.measure import marching_cubes
    P, N, Tr, at, nr = hi; A0, B0, C0 = P[Tr[:, 0]], P[Tr[:, 1]], P[Tr[:, 2]]; fl = ln(np.cross(B0 - A0, C0 - A0)) / 2; n = np.ceil(fl / (h * .5) ** 2).astype(int).clip(1, 400); i = np.repeat(np.arange(len(Tr)), n); u = np.random.default_rng(1).random((len(i), 2)); u = np.where((u.sum(1) > 1)[:, None], 1 - u, u); pk = np.r_[P, A0[i] + (B0 - A0)[i] * u[:, :1] + (C0 - A0)[i] * u[:, 1:]]
    lo = pk.min(0) - R - 4 * h; gr = np.ceil((pk.max(0) + R + 4 * h - lo) / h).astype(int); belegt = np.zeros(gr, bool); belegt[tuple(np.round((pk - lo) / h).astype(int).T)] = True; frei = nd.distance_transform_edt(~belegt) * h > R; l, _ = nd.label(frei); frei = l == l[0, 0, 0]
    f = nd.gaussian_filter(R - h * .5 - nd.distance_transform_edt(~frei) * h, .8); l, k = nd.label(f < 0); f[(l > 0) & (l != 1 + np.argmax(np.bincount(l.ravel())[1:]))] = h
    v, t, _, _ = marching_cubes(f, 0); v = v * h + lo; t = t.astype(int); vol = (v[t[:, 0]] * np.cross(v[t[:, 1]], v[t[:, 2]])).sum(); t = t if vol > 0 else t[:, ::-1]; return v, t, cKDTree(P).query(v)[1]
def main(name, ziel, px=1024, teste=False):
    L, T, St, Sb, J = baue(name); LS = tier.outfits(L) if L.get('tier') else [(name, L)]; t0 = time.time(); aus = {}; kopf = dict(netze=[], looks={}, mensch=True, frau=L['p']['mann'] < .5, hemd=L['oben']['f'] if not L['oben'].get('muster') and 'weste' not in L else '', druck_hell=bool(C(L['oben']['f']).mean() <= .45), haar=L['haar'], haare={a: b['haar'] for a, b in LS}, gelenke={a: list(map(float, b)) for a, b in J.items()}); lang = L['fris'] in ('lang', 'bob', 'zopf', 'locken', 'afro'); alle = St + Sb
    def mit_haube(r, h):
        if not St: return T
        v, t, i = H.haube([(p[g] - n_[g] * (0 if r > .01 or L.get('tier') else .004 if L['fris'] == 'afro' else .011), n_[g], b_, z_) for p, n_, b_, z_ in St for g in [p[:, 1] > (J['arm'][1] + .12 if r < .01 else 0)] if g.sum() > 1], r, h); t = t[:, ::-1]; W = kl.M[cKDTree(KV).query(v)[1]] if L.get('tier') else np.tile(np.eye(16)[2], (len(v), 1)); return T + [Teil(10, v, t, W)]
    from scipy.spatial import cKDTree
    hoch = [mit_haube(.008, .011) if lang else T, mit_haube(.014, .016)]; HN = []
    for x in hoch: P, N, Tr, at, nr = verein(x); at['ao'] = verdeckung(P, N, Tr); HN.append((P, N, Tr, at, nr))
    print(name, 'fein', [len(h[2]) for h in HN], round(time.time() - t0, 1), flush=True); LO = []
    for hi, ziele in ((HN[0], (26000, 9000)), (HN[1], (1500, 320))):
        P, N, Tr, at, nr = hi; ge, ix = np.unique(np.round(P, 5), axis=0, return_inverse=True); ix = ix.ravel(); tq = ix[Tr]; tq = tq[(tq[:, 0] != tq[:, 1]) & (tq[:, 1] != tq[:, 2]) & (tq[:, 0] != tq[:, 2])]; W = np.zeros((len(ge), 11)); W[ix] = at['w']; ce = np.zeros((len(ge), 3)); ce[ix] = at['c']; zu = np.zeros(len(ge)); zu[ix] = at['zu']; rd = np.full(len(ge), 9.); rd[ix] = at['r']; py = np.zeros(len(ge)); pn = np.zeros(len(P)); pn[Tr.ravel()] = np.repeat(nr, 3); py[ix] = pn
        if ziele[0] < 5000: ge, tq, ix = guss(hi); ce, zu, rd = at['c'][ix], at['zu'][ix], at['r'][ix]; py = pn[ix]
        ges = (zu > .5) * (ce[:, 2] > .03) * (np.abs(ce[:, 0]) < .055) * (ce[:, 1] > -.1) * (ce[:, 1] < .035); di = np.where(ges > 0, 1., np.where(py == 1, .55, np.where(zu > .5, .6, np.where((py == 0), .55, np.where((py >= 6) & (py <= 9), .35, np.where(py == 10, .5, np.where(rd < .004, .8, .42))))))); grob = ziele[0] < 5000; mitte = A.blender(ge, tq, (6000,), di * .5 + .25) if grob else []; LO += [(a, b, hi) for a, b in (A.blender(*mitte[0], ziele) + mitte if grob else A.blender(ge, tq, ziele, di))]  # mit starken Gewichten bleibt das Vereinfachen ganz unten stecken
    from scipy.spatial import cKDTree
    Wp = (px, px // 2, px // 4, px // 8, px // (4 if L.get('tier') else 2)); Wp = Wp if not teste else Wp[:2]
    for j, W in enumerate(Wp):
        v, t, hi = LO[j]; P, N, Tr, at, nr = hi; v = v.astype(F_); n = A.normalen(v, t); b = cKDTree(P); d, i = b.query(v, k=4); g = (N[i] * (n[:, None] * N[i]).sum(-1, keepdims=True).clip(0) * (1 / (d + 1e-4))[..., None]).sum(1); g = np.where(ln(g)[:, None] > 1e-6, g, n); n2 = (g / np.maximum(ln(g), 1e-6)[:, None]).astype(F_)
        X = (at['w'][i] * (1 / (d + 1e-4))[..., None]).sum(1); X /= X.sum(1, keepdims=True); hk = np.clip((v[:, 1] - J['neck'][1]) / (J['head'][1] - J['neck'][1]), 0, 1) * (np.abs(v[:, 0]) < .16); vw = v.copy(); mi = np.array([0, J['head'][1] + .06, J['head'][2]], F_); vw = mi + (vw - mi) * (1 + hk[:, None] * (1.15 if j in (0, 1, 4) else .5)); _, t2, _, uv, m = A.entfalte(vw, t, n2, W, (5, 3, 2, 2, 3)[j]); v, n2, X = v[m], n2[m], X[m]; fb, rl = backe(hi, (v, t2, n2, uv), LS, J, W); ki, kw = vier(X); a = f'n{j}'; kopf['netze'].append(dict(punkte=len(v), dreiecke=len(t2), px=W))
        for q, x in dict(v=v, n=n2, uv=uv, t=t2[:, ::-1].astype(np.int32), k=ki, w=kw).items(): aus[a + q] = np.ascontiguousarray(x)
        [aus.__setitem__(a + ln_, webp(b_, (80 if L.get('tier') else 86) if j == 0 else 80)) for (ln_, _), b_ in zip(LS, fb)]; aus[a + 'rel'] = webp(rl if j or W < 2048 else rl.reshape(W // 2, 2, W // 2, 2, 4).mean((1, 3)).astype(np.uint8), 84); print(name, 'Stufe', j, len(v), len(t2), round(time.time() - t0, 1), flush=True)
        if j < 2 and alle:
            v, n, uv, t, z = H.streifen(St, 1 if j == 0 else 2, 1 if j == 0 else 2, 1. if j == 0 else 1.7) if St else H.streifen(Sb)
            if Sb and St: v_, n_, uv_, t_, z_ = H.streifen(Sb, 1 if j == 0 else 2, 1, 1. if j == 0 else 1.7); t = np.r_[t, t_ + len(v)]; v, n, uv, z = np.r_[v, v_], np.r_[n, n_], np.r_[uv, uv_], np.r_[z, z_]
            X = np.zeros((len(v), 11)); f = np.clip((v[:, 1] - J['neck'][1] + .05) / .12, 0, 1); X[:, 2] = f * .75 + .25; X[:, 1] = 1 - X[:, 2]; X = elf(kl.M[cKDTree(KV).query(v)[1]]) if L.get('tier') else X; ki, kw = vier(X); kopf['netze'][-1]['haar'] = len(t)
            for q, x in dict(v=v.astype(F_), n=n.astype(F_), uv=uv.astype(F_), t=t[:, ::-1].astype(np.int32), k=ki, w=kw, z=z.astype(F_)).items(): aus[a + 'h' + q] = np.ascontiguousarray(x)
    nah = {a: x for a, x in aus.items() if a.startswith('n0')}; A.schreibe(ziel.replace('.bin', '_nah.bin'), {}, nah); A.schreibe(ziel, kopf, {a: x for a, x in aus.items() if a not in nah}); print(name, [round(os.path.getsize(z) / 1e6, 2) for z in (ziel, ziel.replace('.bin', '_nah.bin'))], 'MB', round(time.time() - t0, 1))
if __name__ == '__main__':
    if sys.argv[1] == 'haar': H.haarbild(sys.argv[2])
    else: main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2048, len(sys.argv) > 4)
