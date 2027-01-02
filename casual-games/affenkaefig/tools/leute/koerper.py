# Menschen aus dem MakeHuman-Grundnetz hm08 (CC0, enthalten im Python-Paket "anny" unter data/mpfb2): Koerper, Gesicht, Gewichte, Haltung.
# Laenge in Metern, y oben, Blick nach +z. Alle Figuren sind Erwachsene.
import gzip, json, os, itertools
import numpy as np
W = os.environ.get('MH', 'mh/y/anny/data/mpfb2')
_t = {}
def ziel(n):  # Verformung: Punktnummern, Versatz
    if n not in _t:
        with gzip.open(f'{W}/targets/{n}.target.gz', 'rt') as f: a = np.array([[float(x) for x in z.split()] for z in f if z.strip() and z[0] != '#']).reshape(-1, 4)
        _t[n] = (a[:, 0].astype(int), a[:, 1:])
    return _t[n]
def netz():
    V, T, F, FT, G, g = [], [], [], [], {}, ''
    for z in open(f'{W}/3dobjs/base.obj'):
        p = z.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': T.append([float(x) for x in p[1:3]])
        elif p[0] == 'g': g = p[1]
        elif p[0] == 'f': q = [x.split('/') for x in p[1:]]; G.setdefault(g, []).append(len(F)); F.append([int(x[0]) - 1 for x in q]); FT.append([int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in q])
    return np.array(V), np.array(T), F, FT, G
V0, UV, F, FT, G = netz()
def ecken(v, lo, mi, hi):  # 0..1 auf zwei benachbarte Stufen verteilen
    return {lo: 1 - 2 * v, mi: 2 * v} if v < 0.5 else {mi: 2 - 2 * v, hi: 2 * v - 1}
def forme(p):
    V = V0.copy()
    def dazu(n, k):
        if abs(k) > 1e-4: i, d = ziel(n); V[i] += d * k
    ge = {'female': 1 - p['mann'], 'male': p['mann']}; al = {'young': 1 - p.get('alt', 0), 'old': p.get('alt', 0)}; mu = ecken(p.get('kraft', .5), 'minmuscle', 'averagemuscle', 'maxmuscle'); ge_ = ecken(p.get('gewicht', .5), 'minweight', 'averageweight', 'maxweight')
    for r, k in p.get('herkunft', {'caucasian': 1}).items():
        for (g, x), (a, y) in itertools.product(ge.items(), al.items()): dazu(f'macrodetails/{r}-{g}-{a}', k * x * y)
    h = p.get('hoehe', .5); pr = p.get('ideal', .6); cu = ecken(p.get('brust', .45), 'mincup', 'averagecup', 'maxcup')
    for (g, x), (a, y), (m, z), (w, q) in itertools.product(ge.items(), al.items(), mu.items(), ge_.items()):
        k = x * y * z * q; dazu(f'macrodetails/universal-{g}-{a}-{m}-{w}', k); dazu(f'macrodetails/height/{g}-{a}-{m}-{w}-' + ('minheight' if h < .5 else 'maxheight'), k * abs(h - .5) * 2)
        try: dazu(f'macrodetails/proportions/{g}-{a}-{m}-{w}-' + ('uncommonproportions' if pr < .5 else 'idealproportions'), k * abs(pr - .5) * 2)
        except FileNotFoundError: pass
        if g == 'female':
            for c, b in cu.items():
                if c != 'averagecup': dazu(f'breast/{g}-{a}-{m}-{w}-{c}-maxfirmness', k * b * .5); dazu(f'breast/{g}-{a}-{m}-{w}-{c}-averagefirmness', k * b * .5)
    for n, k in p.get('gesicht', {}).items():  # "nose/nose-width": -1..1, auf beiden Seiten gleich
        o, n = n.split('/'); paar = next((e for e in (('incr', 'decr'), ('up', 'down'), ('out', 'in'), ('forward', 'backward'), ('convex', 'concave')) if any(os.path.exists(f'{W}/targets/{o}/{s}{n}-{e[0]}.target.gz') for s in ('', 'l-'))), None)
        for s in ('', 'l-', 'r-'):
            d = f'{o}/{s}{n}' + ('-' + paar[k < 0] if paar else '')
            if os.path.exists(f'{W}/targets/{d}.target.gz'): dazu(d, abs(k))
    dazu('breast/nipple-point-decr', 1.); dazu('breast/nipple-size-decr', 1.); mi = p.get('mimik', .4); r = max(p.get('herkunft', {'caucasian': 1}).items(), key=lambda x: x[1])[0]; [dazu(f'expression/units/{r}/{n}', mi * f) for n, f in (('mouth-corner-puller', 1), ('eye-left-opened-up', .35), ('eye-right-opened-up', .35), ('eyebrows-left-up', .3), ('eyebrows-right-up', .3))]
    V *= .1; V[:, 1] -= V[[i for f in G['body'] for i in F[f]], 1].min(); return V
def gelenk(V, n): return V[sorted({i for f in G['joint-' + n] for i in F[f]})].mean(0)
# Unser Skelett (affe.gd) und die Knochen des Spielskeletts von MakeHuman
K = ['hips', 'chest', 'head', 'armL', 'foreL', 'armR', 'foreR', 'legL', 'shinL', 'legR', 'shinR', 'footL', 'footR', 'handL', 'handR', 'neck']
_A = {'Root': 0, 'pelvis': 0, 'spine_01': 0, 'spine_02': 1, 'spine_03': 1, 'neck_01': 15, 'head': 2}
for s, a, f, h, l, n, u in (('r', 3, 4, 13, 7, 8, 11), ('l', 5, 6, 14, 9, 10, 12)):  # unser L liegt bei -x, das ist bei MakeHuman rechts
    _A |= {f'clavicle_{s}': 1, f'upperarm_{s}': a, f'lowerarm_{s}': f, f'hand_{s}': h, f'thigh_{s}': l, f'calf_{s}': n, f'foot_{s}': u, f'ball_{s}': u} | {f'{x}_0{i}_{s}': h for x in ('index', 'middle', 'ring', 'pinky', 'thumb') for i in (1, 2, 3)}
_w = json.load(open(f'{W}/rigs/standard/weights.game_engine.json'))['weights']
def gewichte(namen=None):  # je Punkt 16 Anteile
    M = np.zeros((len(V0), len(K)))
    for b, l in _w.items():
        for i, k in l: M[int(i), _A[b]] += k
    s = M.sum(1, keepdims=True); M[(s == 0)[:, 0], 0] = 1; return M / M.sum(1, keepdims=True)
def drehe(V, M, o, a, ax):  # Punkte mit Gewicht M um Achse ax durch o drehen
    ax = np.asarray(ax, float); ax /= np.linalg.norm(ax); x = V - o; c, s = np.cos(a), np.sin(a); y = x * c + np.cross(ax, x) * s + ax * (x @ ax)[:, None] * (1 - c); return V + (y - x) * M[:, None]
def haltung(V):  # Arme auf 45 Grad, Finger locker, Fuesse gerade: so erwarten es die Posen im Spiel
    M = gewichte()
    fing = {}
    for b, l in _w.items():
        if b[-5:-1] in ('_01_', '_02_', '_03_'): a = np.zeros(len(V)); a[[int(i) for i, _ in l]] = [k for _, k in l]; fing[b] = a
    for s, mh, x in (('r', 'r', -1), ('l', 'l', 1)):
        sh = gelenk(V, mh + '-shoulder'); el = gelenk(V, mh + '-elbow'); ha = gelenk(V, mh + '-hand')
        arm = M[:, [3, 4, 13] if x < 0 else [5, 6, 14]].sum(1); un = M[:, [4, 13] if x < 0 else [6, 14]].sum(1)
        d = el - sh; w = np.arctan2(d[1], d[0] * x); V = drehe(V, arm, sh, (np.radians(-43.4) - w) * x, (0, 0, 1)); sh = gelenk(V, mh + '-shoulder'); el = gelenk(V, mh + '-elbow'); d = el - sh
        V = drehe(V, arm, sh, np.arctan2(d[2], d[0] * x) * x, (0, 1, 0)); el = gelenk(V, mh + '-elbow'); ha = gelenk(V, mh + '-hand'); d = ha - el
        V = drehe(V, un, el, (np.radians(-43.4) - np.arctan2(d[1], d[0] * x)) * x, (0, 0, 1)); el = gelenk(V, mh + '-elbow'); ha = gelenk(V, mh + '-hand'); d = ha - el; V = drehe(V, un, el, (np.arctan2(d[2], d[0] * x) - np.radians(8)) * x, (0, 1, 0))
        ha = gelenk(V, mh + '-hand'); ach = gelenk(V, mh + '-finger-5-1') - gelenk(V, mh + '-finger-2-1')
        for f, n in (('index', 2), ('middle', 3), ('ring', 4), ('pinky', 5)):
            for g, k in ((1, 14 + 3 * n), (2, 24 + 3 * n), (3, 14)):
                a = sum(fing[f'{f}_0{j}_{s}'] for j in range(g, 4)); o = gelenk(V, f'{mh}-finger-{n}-{g}'); V = drehe(V, a, o, np.radians(k) * x, ach)
        hi = gelenk(V, mh + '-upper-leg'); an = gelenk(V, mh + '-ankle'); bein = M[:, [7, 8, 11] if x < 0 else [9, 10, 12]].sum(1); fu = M[:, 11 if x < 0 else 12]  # Beine fast parallel
        w = np.arctan2((an[0] - hi[0]) * x, hi[1] - an[1]) - np.radians(1.2); V = drehe(V, bein, hi, -w * x, (0, 0, 1)); V = drehe(V, fu, gelenk(V, mh + '-ankle'), w * .7 * x, (0, 0, 1))
    V[:, 1] -= V[:13380, 1].min(); return V
def punkte(V):  # Gelenke fuer affe.gd
    g = lambda n: gelenk(V, n); m = lambda a: (g('l-' + a) + g('r-' + a) * [-1, 1, 1]) / 2; h = m('upper-leg'); return {'hips': [0, h[1], h[2]], 'chest': (g('spine-3') * [0, 1, 1]).tolist(), 'neck': (g('neck') * [0, 1, 1]).tolist(), 'head': (g('head') * [0, 1, 1]).tolist(), 'arm': m('shoulder').tolist(), 'fore': m('elbow').tolist(), 'hand': m('hand').tolist(), 'leg': h.tolist(), 'shin': m('knee').tolist(), 'foot': m('ankle').tolist()}
