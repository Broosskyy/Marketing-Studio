"""Half-timbered houses for the game: three levels of detail from one description. Fronts face +z, the ground floor stands on y = 0 and reaches 1.6 m into the ground."""
from nxo import *
R = np.random.default_rng
PL, TI, ST, RO, WI, PK, TR, IR = 'harren_plaster', 'harren_timber', 'harren_stone', 'harren_tile', 'harren_window', 'harren_plank', 'harren_trim', 'harren_iron'

class Lod(Model):
    """Model with a level: 0 real beams, 1 flat ones, 2 only the big shapes."""
    def __init__(s, lv): super().__init__(); s.lv = lv; s.rng = R(5)
def face(m, mat, M, x0, y0, x1, y1, z=0, uv0=(0, 0), cell=0, rnd=None):
    """Rectangle in the plane of a wall (x right, y up, seen from +z), in cells when the shade needs corners."""
    nx, ny = (1, 1) if not cell else (max(1, int(round((x1-x0)/cell))), max(1, int(round((y1-y0)/cell)))); X, Y_ = np.meshgrid(np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1)); v = np.stack([X, Y_, np.full(X.shape, z)], 2).reshape(-1, 3); i = np.arange(ny)[:, None]*(nx+1)+np.arange(nx); f = np.concatenate([np.stack([i, i+1, i+nx+2], 2).reshape(-1, 3), np.stack([i, i+nx+2, i+nx+1], 2).reshape(-1, 3)]); c = np.ones((len(v), 4), np.float32)
    if rnd is not None: c[:, 2] = rnd
    m.add(mat, Mesh(v, f, np.tile([0, 0, 1.], (len(v), 1)), v[:, :2]+np.asarray(uv0), c), M)
def bar(m, mat, M, a, b, w=.17, t=.07, z=0., ends=True):
    """Timber on a wall from a to b (x, y), width w, stands out by t. Flat on the lower levels."""
    a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]])*w/2; P = [a-n, b-n, b+n, a+n]; o = m.rng.random(2)*[3, 1]; V, N, U, F = [], [], [], []
    def q(ps, nn, us): k = len(V); V.extend(ps); N.extend([nn]*4); U.extend(us); F.extend([[k, k+1, k+2], [k, k+2, k+3]])
    f3 = lambda p, zz: (p[0], p[1], zz); zf = z+(t if m.lv == 0 else .03); us = [o, o+[L, 0], o+[L, w], o+[0, w]]; q([f3(p, zf) for p in P], (0, 0, 1), us)
    if m.lv == 0:
        for i, j, nn in ((0, 1, (-n[0], -n[1], 0)), (2, 3, (n[0], n[1], 0))): e = np.array(nn)/np.linalg.norm(nn); q([f3(P[i], z), f3(P[j], z), f3(P[j], zf), f3(P[i], zf)], e, [o, o+[L, 0], o+[L, t], o+[0, t]])
        if ends:
            for i, j, s in ((3, 0, -1), (1, 2, 1)): q([f3(P[i], z), f3(P[j], z), f3(P[j], zf), f3(P[i], zf)], (d[0]*s, d[1]*s, 0), [o, o+[w, 0], o+[w, t], o+[0, t]])
    m.add(mat, Mesh(V, F, N, U), M)
def block(m, mat, sx, sy, sz, at=(0, 0, 0), M=None, sides='nswetb', uvs=1.):
    """Box standing on at, only the named faces: s front +z, n back, e +x, w -x, t top, b bottom."""
    x, y, z = sx/2, sy, sz/2; o = m.rng.random(2)*2; V, N, U, F = [], [], [], []
    for k, n, c, us in (('s', (0, 0, 1), [(-x, 0, z), (x, 0, z), (x, y, z), (-x, y, z)], (sx, sy)), ('n', (0, 0, -1), [(x, 0, -z), (-x, 0, -z), (-x, y, -z), (x, y, -z)], (sx, sy)), ('e', (1, 0, 0), [(x, 0, z), (x, 0, -z), (x, y, -z), (x, y, z)], (sz, sy)), ('w', (-1, 0, 0), [(-x, 0, -z), (-x, 0, z), (-x, y, z), (-x, y, -z)], (sz, sy)), ('t', (0, 1, 0), [(-x, y, z), (x, y, z), (x, y, -z), (-x, y, -z)], (sx, sz)), ('b', (0, -1, 0), [(-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z)], (sx, sz))):
        if k not in sides: continue
        b = len(V); V += c; N += [n]*4; a, h = us; u = [(0, 0), (a, 0), (a, h), (0, h)]; u = [(q[1], q[0]) for q in u] if h > a*1.5 and mat.startswith(('harren_timber', 'harren_plank')) else u; U += [(o[0]+q[0], o[1]+q[1]) for q in u]; F += [[b, b+1, b+2], [b, b+2, b+3]]
    V = np.array(V, float)+at; m.add(mat, Mesh(V, F, N, np.array(U)*uvs), M)
def pane(m, M, x, y, w, h, z, room=True):
    """Glass with a room behind it. One unit of uv is a room of 4 x 3.5 m."""
    i = m.rng.integers(0, 60, 2); u0 = .5-w/8+(m.rng.random()-.5)*.3; v0 = .30; uv = [(i[0]+u0, i[1]+v0), (i[0]+u0+w/4, i[1]+v0), (i[0]+u0+w/4, i[1]+v0+h/3.5), (i[0]+u0, i[1]+v0+h/3.5)]; m.add(WI, Mesh([(x-w/2, y, z), (x+w/2, y, z), (x+w/2, y+h, z), (x-w/2, y+h, z)], [[0, 1, 2], [0, 2, 3]], [(0, 0, 1)]*4, uv), M)
def window(m, M, x, y, w=.9, h=1.2, shut=None, flowers=0, bars=2, frame=TI, sill=True, z=0.):
    """Casement in a wall. y is the lower edge of the glass."""
    f = .08
    if m.lv == 2: pane(m, M, x, y, w, h, z+.04); return
    if m.lv == 1:
        face(m, frame, M, x-w/2-f, y-f, x+w/2+f, y+h+f, z+.025); pane(m, M, x, y, w, h, z+.05); face(m, frame, M, x-.025, y, x+.025, y+h, z+.065); face(m, frame, M, x-w/2, y+h*.56-.02, x+w/2, y+h*.56+.02, z+.065)
    else:
        pane(m, M, x, y, w, h, z+.02); t = .10
        for a, b in (((x-w/2-f/2, y-f), (x-w/2-f/2, y+h+f)), ((x+w/2+f/2, y-f), (x+w/2+f/2, y+h+f))): bar(m, frame, M, a, b, f, t, z)
        for q in (y-f/2, y+h+f/2): bar(m, frame, M, (x-w/2, q), (x+w/2, q), f, t, z)
        for k in range(1, bars): q = x-w/2+w*k/bars; bar(m, frame, M, (q, y), (q, y+h), .045, .035, z+.02, False)
        nr = max(2, int(round(h/.42)))
        for k in range(1, nr): q = y+h*k/nr; bar(m, frame, M, (x-w/2, q), (x+w/2, q), .032, .03, z+.02, False)
        if sill: block(m, frame if frame != TI else TI, w+.3, .06, .2, (0, 0, 0), M @ T((x, y-f-.05, z+.09)), 'sewtb')
    if shut:
        for s in (-1, 1):
            sw = w*.52; cx = x+s*(w/2+f+sw/2+.01)
            if m.lv == 0: block(m, shut, sw, h+.08, .045, (0, 0, 0), M @ T((cx, y-.04, z+.05)), 'nsewtb', 1); [block(m, IR, sw*.8, .035, .012, (0, 0, 0), M @ T((cx, y+h*q, z+.078)), 'stb') for q in (.18, .78)]
            else: face(m, shut, M, cx-sw/2, y-.04, cx+sw/2, y+h+.04, z+.05)
    if flowers: flowerbox(m, M @ T((x, y-.36, z+.10)), w+.12, flowers)
def tuft(m, mat, P, size, up=.45, n=1, w=.62):
    """Small cards of leaves around points. Four triangles each."""
    rng = m.rng; P = np.asarray(P, float); N = len(P); a = rng.random(N)*2*pi; c, s = np.cos(a), np.sin(a); d = np.stack([c*(1-up), np.full(N, up), s*(1-up)], 1)+rng.normal(0, .22, (N, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); r = np.cross(d, rng.normal(size=(N, 3))); r /= np.linalg.norm(r, axis=1, keepdims=True); z = (size*rng.uniform(.75, 1.25, N))[:, None]; v = np.stack([P-r*z*w, P+r*z*w, P+r*z*w+d*z*1.3, P-r*z*w+d*z*1.3], 1).reshape(-1, 3); i = np.arange(N)[:, None]*4; nn = np.cross(r, d); nn = nn*np.sign(nn[:, 1:2]+1e-6)+[0, .5, 0]; nn /= np.linalg.norm(nn, axis=1, keepdims=True); return Mesh(v, np.concatenate([i+[0, 1, 2], i+[0, 2, 3]]), np.repeat(nn, 4, 0), np.tile([[0, 0], [1, 0], [1, 1], [0, 1]], (N, 1)))
def flowerbox(m, M, w, kind=1):
    if m.lv == 2: return
    block(m, PK, w, .2, .2, (0, 0, .1), M, 'sewb' if m.lv == 0 else 'se'); rng = m.rng; n = int(w*(11 if m.lv == 0 else 3)); p = np.stack([rng.uniform(-w/2, w/2, n), np.full(n, .16), rng.uniform(.03, .19, n)], 1); m.add('harren_oak', tuft(m, 'l', p, .17 if m.lv == 0 else .32), M); col = ('harren_petal_red', 'harren_petal_rose', 'harren_petal_gold')[kind % 3]; k = int(w*(22 if m.lv == 0 else 6)); q = np.stack([rng.uniform(-w/2, w/2, k), rng.uniform(.17, .42, k), rng.uniform(-.0, .30, k)], 1); s = .042 if m.lv == 0 else .075; o = Mesh([(0, 1, 0), (1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, -1, 0)], [[0, 2, 1], [0, 3, 2], [0, 4, 3], [0, 1, 4], [5, 1, 2], [5, 2, 3], [5, 3, 4], [5, 4, 1]]); m.add(col, many(o, [T(a, rng.random()*90, s*rng.uniform(.7, 1.3)) for a in q]), M)
def door(m, M, x, w=1.05, h=2.05, z=0., mat=PK, step=True, arch=False):
    if m.lv == 2: face(m, mat, M, x-w/2, 0, x+w/2, h, z+.03); return
    if m.lv == 1: face(m, TI, M, x-w/2-.14, 0, x+w/2+.14, h+.16, z+.02); face(m, mat, M, x-w/2, 0, x+w/2, h, z+.045)
    else:
        n = max(4, int(w/.2)); [block(m, mat, w/n-.008, h, .05, (0, 0, 0), M @ T((x-w/2+w*(k+.5)/n, 0, z+.03)), 'sew') for k in range(n)]
        for q in (h*.2, h*.78): bar(m, IR, M, (x-w/2+.04, q), (x+w/2-.18, q), .05, .02, z+.055)
        m.add(IR, lathe([(.05, 0), (.06, .02), (.045, .035)], 8), M @ T((x+w*.34, h*.48, z+.06), 0, 1, 90))
        for s in (-1, 1): bar(m, TI, M, (x+s*(w/2+.075), 0), (x+s*(w/2+.075), h), .15, .15, z)
        bar(m, TI, M, (x-w/2-.2, h+.09), (x+w/2+.2, h+.09), .19, .17, z)
    if step: block(m, TR, w+.6, .3, .55, (0, 0, 0), M @ T((x, -.16, z+.27)), 'sewt'); block(m, TR, w+1., .3, .5, (0, 0, 0), M @ T((x, -.30, z+.75)), 'sewt')

def frames(m, M, w, h, rng, op, n, style, y0=0.):
    """Timber frame of one storey: posts, rails, braces in the free bays."""
    t = .17; xs = np.linspace(-w/2+t/2, w/2-t/2, n+1)
    for x in xs: bar(m, TI, M, (x, y0+t), (x, y0+h-t), t*rng.uniform(.9, 1.12), .06)
    for y in (y0+t/2, y0+h-t/2): bar(m, TI, M, (-w/2, y), (w/2, y), t*1.1, .085)
    if m.lv == 2: return
    for k in range(n):
        a, b = xs[k]+t/2, xs[k+1]-t/2; o = op.get(k)
        if o:   # rail under and over the window
            bar(m, TI, M, (a, y0+o[0]-.15), (b, y0+o[0]-.15), t*.75, .05); hh = y0+o[0]-.22
            if o[0] > .7 and rng.random() < .55 and m.lv < 2:
                if style % 3 == 0: bar(m, TI, M, (a, y0+t), (b, hh), .11, .045); bar(m, TI, M, (a, hh), (b, y0+t), .11, .05)
                elif style % 3 == 1: c = (a+b)/2; bar(m, TI, M, (a, y0+t), (c, hh), .11, .045); bar(m, TI, M, (b, y0+t), (c, hh), .11, .045)
                else: [bar(m, TI, M, (a+(b-a)*q, y0+t), (a+(b-a)*q, hh), .10, .045) for q in (.33, .67)]
            continue
        e = k in (0, n-1); mid = y0+h*.5
        if style % 4 == 3 and e: bar(m, TI, M, (a, y0+t) if k == 0 else (b, y0+t), (b, y0+h-t) if k == 0 else (a, y0+h-t), .15, .05); bar(m, TI, M, (a, mid+.4) if k else (a+.0, mid+.4), (b, mid+.4), .11, .045); continue
        bar(m, TI, M, (a, mid), (b, mid), t*.8, .05); r = rng.random()
        if r < .45: p, q = ((a, y0+t), (b, mid)) if (k < n/2) else ((a, mid), (b, y0+t)); bar(m, TI, M, p, q, .12, .045); r2 = rng.random(); r2 < .5 and bar(m, TI, M, (p[0], mid) if k < n/2 else (a, y0+h-t), (b, y0+h-t) if k < n/2 else (b, mid), .12, .045)
        elif r < .62: bar(m, TI, M, (a, y0+t), (b, mid), .11, .045); bar(m, TI, M, (a, mid), (b, y0+t), .11, .05)
def roof(m, M, L, D, h, over=.5, gover=.42, top=RO, under=PK, sag=.05, flare=.12, seed=0, trim=TI, t=.11):
    """Pitched roof, ridge along x, walls end at y = 0. Slightly bent like an old one."""
    lv = m.lv; nx, nv = ((12, 7), (5, 3), (2, 2))[lv]; u = np.linspace(-1, 1, nx); v = np.linspace(0, 1, nv); X, V_ = np.meshgrid(u*(L/2+gover), v); sl = h/(D/2); run = V_*(D/2+over); wob = (nfbm(X*.5+seed*3.1, V_*2, 0, 2, seed)-.5)*.09*(lv < 2); lift = flare*np.maximum(V_-.7, 0)**2*11*over*(lv < 2)
    y = h-run*sl+lift-sag*h*(1-(X/(L/2+gover))**2)*(1-V_*.75)*(lv < 2)+wob; ed = 1/max(h, 1); cur = lambda k: None
    for s in (1, -1):
        Z = s*run; W = V_*math.hypot(D/2+over, h); m.add(top, up_grid(X, y+t, Z, np.stack([X*s+seed*1.7+9, -W], 2)), M)
        if lv < 2: m.add(under, up_grid(X, y-.02, Z, np.stack([W, X], 2), -1), M)
        k = nv-1; q = np.stack([X[k], y[k], Z[k]], 1)
        if lv < 2: m.add(trim, strip(q+[0, -.03, 0], q+[0, t+.03, 0], (0, .2, s)), M)
        for e in (0, nx-1):
            q = np.stack([X[:, e], y[:, e], Z[:, e]], 1); sx = -1 if e == 0 else 1
            if lv < 2: m.add(trim, strip(q+[sx*.03, -.14, 0], q+[sx*.03, t+.03, 0], (sx, 0, 0)), M); lv == 0 and (m.add(trim, strip(q+[sx*.03, t+.03, 0], q+[-sx*.10, t+.03, 0], (0, 1, 0)), M), m.add(trim, strip(q+[sx*.03, -.14, 0], q+[-sx*.06, -.14, 0], (0, -1, 0)), M))
    if lv == 0:
        n = int((L+2*gover)/.34); xs = np.linspace(-L/2-gover+.12, L/2+gover-.12, n); c = np.interp(xs, X[0], y[0])+t; cap = lathe([(.115, 0), (.135, .40)], 6, 180); cap = Mesh(cap.v @ np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float), cap.f, cap.n @ np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float), cap.uv); m.add(top, many(cap, [T((a-.2, b-.035, 0)) for a, b in zip(xs, c)]), M)
    elif lv == 1: q = np.stack([X[0], y[0]+t+.06, 0*X[0]], 1); [m.add(top, strip(q, q+[0, -.10, s*.16], (0, .6, s)), M) for s in (1, -1)]
    return lambda x, z: h-abs(z)*sl-sag*h*(1-(x/(L/2+gover))**2)*(1-abs(z)/(D/2)*.75)
def up_grid(X, Y_, Z, uv, s=1):
    m = grid_mesh(X, Y_, Z, uv); m.n = m.n*np.sign(m.n[:, 1:2]+1e-9)*s; return m
def strip(a, b, n):
    """Band between two lines with one normal."""
    k = len(a); v = np.concatenate([a, b]); i = np.arange(k-1); f = np.concatenate([np.stack([i, i+1, i+k+1], 1), np.stack([i, i+k+1, i+k], 1)]); n = np.asarray(n, float)/np.linalg.norm(n); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]); w = np.linalg.norm(b[0]-a[0]); return Mesh(v, f, np.tile(n, (2*k, 1)), np.concatenate([np.stack([s, 0*s], 1), np.stack([s, 0*s+w], 1)]))
def tri(m, mat, M, b, h, z=0.):
    """Gable wall, in three strips so that the shade has corners."""
    if m.lv == 2: m.add(mat, Mesh([(-b/2, 0, z), (b/2, 0, z), (0, h, z)], [[0, 1, 2]], [(0, 0, 1)]*3, [(-b/2, 0), (b/2, 0), (0, h)]), M); return
    ys = np.linspace(0, h, 5); V, F = [], []
    for y in ys: q = b/2*(1-y/h); V += [(-q, y, z), (0, y, z), (q, y, z)]
    for k in range(4): a = k*3; F += [[a, a+1, a+4], [a, a+4, a+3], [a+1, a+2, a+5], [a+1, a+5, a+4]]
    V = np.array(V); m.add(mat, Mesh(V, F, np.tile([0, 0, 1.], (len(V), 1)), V[:, :2]), M)
def chimney(m, M, h, w=.72, d=.6, mat=ST):
    block(m, mat, w, h, d, (0, 0, 0), M, 'nswe'); block(m, TR, w+.18, .14, d+.18, (0, h, 0), M, 'nswetb')
    if m.lv == 0: [m.add(RO, cyl(.11, .34, 8, .09).at(q*.17, h+.14, 0), M) for q in (-1, 1)]
def dormer(m, M, wall, top=RO, w=1.25, h=1.15, dep=2.2):
    """Small house on the slope, front at z = 0, grows backwards into the roof."""
    block(m, wall, w, h, dep, (0, 0, -dep/2), M, 'sew'); window(m, M, 0, .2, .7, .8, sill=False)
    if m.lv < 2: [bar(m, TI, M, (s*(w/2-.05), 0), (s*(w/2-.05), h), .10, .05) for s in (-1, 1)]; tri(m, wall, M @ T((0, h, 0)), w, .62)
    G = M @ T((0, h, -dep/2+.12), 90); r = .72
    for s in (1, -1): x = np.array([[-dep/2-.3, dep/2], [-dep/2-.3, dep/2]]); z = s*np.array([[0, 0], [w/2+.2]*2]); y = np.array([[r, r], [r-(w/2+.2)*r/(w/2+.05)]*2])+.03; m.add(top, up_grid(x, y+.05, z, np.stack([x+3, -np.abs(z)*1.4], 2)), G); m.lv < 2 and (m.add(PK, up_grid(x, y-.02, z, np.stack([np.abs(z), x], 2), -1), G), m.add(TI, strip(np.stack([x[:, 0]-.02, y[:, 0]-.08, z[:, 0]], 1), np.stack([x[:, 0]-.02, y[:, 0]+.09, z[:, 0]], 1), (-1, 0, 0)), G))
SHUT = ('harren_plank', 'harren_cloth_green', 'harren_cloth_red', 'harren_cloth_blue')

def house(lv, seed=0, w=7, d=8, floors=2, fh=2.6, jet=.35, rh=None, turn=False, base=ST, wall=PL, top=RO, shop=False, dorm=1, chim=1, shut=None, flowers=.45, style=None, bay=False, sign=None, lift=True, sidew=.5, stone_up=False, inn=None, arcade=False):
    """floors counts the storeys below the roof. turn: eaves to the street. Returns model, and the colliders on level 0."""
    m = Lod(lv); rng = R(seed+100); m.rng = R(seed+900+lv); style = seed if style is None else style; y = 0.; W, D = w, d; cols = []; cell = (.95, 2.4, 0)[lv]; shut = SHUT[seed % 4] if shut is None else shut
    for f in range(floors):
        h = fh*(1.08 if f == 0 else 1.); g = (f == 0 and base == ST) or stone_up; mt = base if g else wall
        if f == 0: block(m, ST, W+.18, 2.05, D+.18, (0, -1.6, 0), None, 'nswet'); cols.append(box_col('house', (W+.1, h+1.6, D+.1), (0, h/2-.8, 0)) if not inn else box_col('house', (W+.18, 1.70, D+.18), (0, -.75, 0)))
        else: cols.append(box_col('floor', (W, h, D), (0, y+h/2, 0)))
        if inn and f == 0:
            open_ground(m, W, D, h, mt, seed, sidew, arcade, cols); lv == 0 and inn(m, W, D, h, cols)
        for side, (a, b, yaw) in enumerate(((W, D, 0), (D, W, 90), (W, D, 180), (D, W, 270))):
            if inn and f == 0: continue
            F = T((0, y, 0), yaw) @ T((0, 0, b/2)); y0 = .46 if f == 0 and lv < 2 else 0; face(m, mt, F, -a/2, y0, a/2, h, 0, (seed*1.37+side*2.1, y), cell if lv != 1 else (1.3 if f == 0 else 2.4)); n = max(2, int(round(a/1.65))); bw = a/n; op = {}; dk = n//2 if n % 2 else n//2-(seed % 2)
            for k in range(n):
                x = -a/2+bw*(k+.5); r = rng.random(3)
                if f == 0 and side == 0 and k == dk: door(m, F, x); op[k] = (0, 2.2); continue
                if f == 0 and side == 0 and shop: window(m, F, x, .92, bw*.76, 1.3, bars=4); op[k] = (.92, 1.3); continue
                if r[0] < (.82 if side == 0 else sidew): ww, hh, yy = (.86, 1.16, .92) if f else (.8, 1.0, 1.05); window(m, F, x, yy, ww, hh, shut if r[1] < .6 and bw > 1.62 and not (shop and f == 0) else None, 1+int(r[2]*9) if r[2] < flowers and side in (0, 2) and f else 0); op[k] = (yy, hh)
            if not g: frames(m, F, a, h, rng, op, n, style)
            if lv == 0 and f == 0 and g and side < 4: [block(m, TR, (.42 if q % 2 else .30)*(.42 if shop and side == 0 else 1), .30, .06, (0, 0, 0), F @ T((s*(a/2-(.21 if q % 2 else .15)*(.42 if shop and side == 0 else 1)), .18+q*.33, .02)), 'sewtb') for s in (-1, 1) for q in range(int((h-.3)/.33))]
        y += h
        if f < floors-1 and jet:
            nb = max(4, int(W/1.0)); 
            if lv < 2: [block(m, TI, .16, .2, .5, (0, 0, 0), T((q, y-.2, s*(D/2+jet*.4)), 0), 'sewb' if s > 0 else 'newb') for q in np.linspace(-W/2+.15, W/2-.15, nb) for s in (1, -1)]
            D += 2*jet; W += jet; face_down(m, W, D, y)
    a, b = (W, D) if turn else (D, W); rh = rh or b*rng.uniform(.56, .70); G = T((0, y, 0), 0 if turn else 90); on = roof(m, G, a, b, rh, top=top, seed=seed)
    for s in (90, 270):
        E = G @ T(yaw=s) @ T((0, 0, a/2)); tri(m, wall if not stone_up else base, E, b, rh*.985)
        if lv < 2 and not stone_up:
            for q in (-.26, 0, .26): bar(m, TI, E, (q*b, .05), (q*b, rh*(1-abs(q)*2)-.12), .15, .055)
            bar(m, TI, E, (-b*.30, rh*.38), (b*.30, rh*.38), .15, .07); bar(m, TI, E, (-b/2+.1, .09), (b/2-.1, .09), .18, .085)
            if style % 2: bar(m, TI, E, (-b*.26, .1), (-b*.10, rh*.38), .11, .045); bar(m, TI, E, (b*.26, .1), (b*.10, rh*.38), .11, .045)
            else: bar(m, TI, E, (-b*.26, rh*.38), (0, .1), .11, .045); bar(m, TI, E, (b*.26, rh*.38), (0, .1), .11, .045)
        if lv < 2 or s == 90: window(m, E, b*.13 if not stone_up else 0, rh*.13, .74, .85, flowers=0); lv < 2 and window(m, E, 0+.0*b, rh*.50, .5, .6, sill=False)
        if lv == 0 and lift and s == (90 if turn else 270) and seed % 3 == 0: block(m, TI, .16, .18, 1.0, (0, rh*.80, .4), E, 'sewtb'); m.add('harren_rope', tube([(0, rh*.80, .8), (0, rh*.45, .8)], .015, 4), E)
    v = np.array([(-a/2-.3, 0, -b/2-.35), (-a/2-.3, 0, b/2+.35), (-a/2-.3, rh+.1, 0), (a/2+.3, 0, -b/2-.35), (a/2+.3, 0, b/2+.35), (a/2+.3, rh+.1, 0)]); cols.append(mesh_col('roof', Mesh(v, [[0, 1, 2], [3, 5, 4], [0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2], [0, 3, 4], [0, 4, 1]]).flat().at(M=G), True))
    if chim: cx, cz = (a*.24, b*.17) if seed % 2 else (-a*.26, -b*.15); ch = 1.15+rh*(abs(cz)/(b/2)); chimney(m, G @ T((cx, rh*(1-abs(cz)/(b/2))-.35, cz)), ch+.2)
    if dorm:
        for s in (1, -1):
            nd = min(dorm+(a > 9), max(1, int(a/3.2)))
            for q in range(nd):
                if rng.random() > .8: continue
                x = (q-(nd-1)/2)*3.1+rng.uniform(-.3, .3); zz = b*.33; dormer(m, G @ T((x, 0, 0), 0 if s > 0 else 180) @ T((0, on(x, zz)-.02, zz)), wall if not stone_up else base, top)
    if bay and floors > 1:   # oriel on the front of the first upper storey
        h0 = fh*1.08; F = T((0, h0+.25, d/2+jet)); bw = 2.0; up = floors == 2; bh = fh-(.5 if up else .1); br = .16 if up else .75; block(m, wall, bw, bh, .8, (0, 0, .4), F, 'sewb'); window(m, F @ T((0, 0, .8)), 0, .62, 1.3, 1.2, bars=3, flowers=1+seed % 3); [bar(m, TI, F @ T((0, 0, .8)), (q*(bw/2-.08), 0), (q*(bw/2-.08), bh), .16, .05) for q in (-1, 1)]; x = np.array([[-bw/2-.2, bw/2+.2]]*2); zz = np.array([[0, 0], [1.1, 1.1]]); m.add(top, up_grid(x, np.array([[br, br], [0, 0.]])+bh+.02, zz, np.stack([x, -zz*1.2], 2)), F); [m.add(wall, Mesh([(q*bw/2, bh, 0), (q*bw/2, bh, .8), (q*bw/2, bh+br, 0)], [[0, 1, 2]], [(q, 0, 0)]*3, [(0, 0), (.8, 0), (0, .7)]), F) for q in (-1, 1)]; lv == 0 and [block(m, TI, .14, .5, .5, (0, 0, 0), F @ T((q*.7, -.5, .25)), 'sewb') for q in (-1, 1)]
    if sign and lv < 2: hang(m, T((w*.5-.5, fh*1.08-.30, d/2)), sign)
    return m, cols
def open_ground(m, W, D, h, mt, seed, sidew, arcade, cols):
    """Ground floor with real openings, floor and ceiling. The door stands open."""
    from walls import wallm, floor, leaf; rng = R(seed+500); lv = m.lv; t = .42
    for side, (a, b, yaw) in enumerate(((W, D, 0), (D, W, 90), (W, D, 180), (D, W, 270))):
        F = T(yaw=yaw) @ T((0, 0, b/2)); n = max(2, int(round(a/1.9))); bw = a/n; hs = []
        if side == 0 and arcade: hs = [(x, .12, 2.5, h-.55, 'arch') for x in (-a*.32, 0, a*.32)]
        else:
            for k in range(n):
                x = -a/2+bw*(k+.5)
                if side == 0 and k == n//2: hs.append((x, .12, 1.25, 2.15, 'door')); lv == 0 and leaf(m, F @ T((x, .12, 0)), 1.2, 2.12); lv == 1 and face(m, 'harren_plank_dark', F, x-.62, .12, x+.62, 2.27, -.2)
                elif side == 0 or rng.random() < sidew: hs.append((x, 1.0, 1.05, 1.15, 'win'))
        wallm(m, mt, F, a, h, t, hs, cols if lv == 0 else None, inner='harren_plaster')
    if lv < 2: floor(m, 'harren_plank' if not arcade else 'harren_flag', W-.1, D-.1, .12); floor(m, 'harren_plank_dark', W-.1, D-.1, h-.02, up=-1)
    if lv == 0: [block(m, 'harren_timber_dark', W-.7, .22, .2, (0, 0, 0), T((0, h-.24, z))) for z in np.linspace(-D/2+1.2, D/2-1.2, 4)]; not arcade and block(m, TR, 2.0, .3, 1.1, (0, 0, 0), T((0 if (int(round(W/1.9)) % 2) else W/max(2, int(round(W/1.9)))/2, -.2, D/2+.5)), 'sewt')
def face_down(m, W, D, y):
    if m.lv < 2: v = [(-W/2, y, -D/2), (W/2, y, -D/2), (W/2, y, D/2), (-W/2, y, D/2)]; m.add(PK, Mesh(v, [[0, 1, 2], [0, 2, 3]], [(0, -1, 0)]*4, [(q[2], q[0]) for q in v]))
    else: v = [(-W/2, y, -D/2), (W/2, y, -D/2), (W/2, y, D/2), (-W/2, y, D/2)]; m.add(TI, Mesh(v, [[0, 1, 2], [0, 2, 3]], [(0, -1, 0)]*4, [(q[2], q[0]) for q in v]))
def hang(m, M, kind='shield'):
    """Sign on an iron arm that reaches over the street."""
    m.add(IR, tube([(0, .55, 0), (0, .55, 1.15)], .022, 5), M); m.add(IR, tube([(0, .15, .02), (0, .52, .8)], .015, 4), M); P = {'shield': [(-.36, .1), (-.36, -.35), (0, -.72), (.36, -.35), (.36, .1)], 'round': [(math.cos(a)*.38, -.3+math.sin(a)*.38) for a in np.linspace(0, 2*pi, 14, endpoint=False)], 'board': [(-.55, .05), (-.55, -.5), (.55, -.5), (.55, .05)]}[kind]
    q = plate(P, .06); m.add('harren_plank_dark', q.at(yaw=90), M @ T((0, .33, .68))); q = plate([(a*.82, b*.82-.045) for a, b in P], .075); m.add('harren_brass' if kind != 'board' else 'harren_cloth_gold', q.at(yaw=90), M @ T((0, .33, .68)))
def make(name, sock=(), floor=True, **k):
    L = [house(lv, **k) for lv in range(3)]; write(name, [q[0] for q in L], L[0][1], rays=40, dist=2.6, sockets=sock)

# 22 different houses. Size, storeys, gable or eaves, frame, dormers, shutters, oriel and sign all change.
TYPES = [dict(w=6.4, d=8.2, floors=2), dict(w=7.2, d=8.6, floors=3), dict(w=8.4, d=8.0, floors=2, turn=True, dorm=2), dict(w=5.6, d=8.4, floors=3, jet=.3), dict(w=9.6, d=8.4, floors=2, turn=True, dorm=3, shop=True, sign='board'), dict(w=7.0, d=9.2, floors=2, bay=True), dict(w=6.8, d=7.6, floors=2, base=PL, chim=1), dict(w=7.8, d=8.8, floors=3, bay=True, shop=True, sign='round'), dict(w=6.0, d=7.4, floors=1, dorm=1, rh=5.0), dict(w=10.4, d=8.8, floors=2, turn=True, dorm=3, bay=True), dict(w=6.6, d=8.8, floors=3, shop=True, sign='shield', jet=.42),
         dict(w=8.8, d=7.6, floors=1, turn=True, rh=5.4, dorm=2), dict(w=7.4, d=8.2, floors=2, jet=.5, shop=True), dict(w=5.8, d=8.0, floors=2, base=PL), dict(w=8.2, d=9.6, floors=3, turn=True, dorm=2, jet=.3), dict(w=7.0, d=8.0, floors=2, jet=.0, style=3), dict(w=6.2, d=9.0, floors=2, rh=5.6, bay=True), dict(w=9.0, d=8.2, floors=3, turn=True, shop=True, sign='shield', dorm=2), dict(w=7.6, d=7.8, floors=2, style=2, sign='board'), dict(w=6.4, d=7.2, floors=1, rh=4.6, base=PL), dict(w=11.5, d=9.4, floors=3, dorm=3, bay=True, jet=.4, turn=True, sign='round', style=3), dict(w=8.0, d=8.6, floors=2, rh=6.6, dorm=1, style=1)]
FARM = [dict(w=7.6, d=11.5, floors=1, rh=5.6, top='harren_thatch', base=ST, turn=False, dorm=0, flowers=.2), dict(w=11, d=7.4, floors=1, rh=5.2, turn=True, top='harren_thatch', base=PL, dorm=1), dict(w=8.4, d=8.0, floors=2, turn=True, top='harren_shingle', dorm=0, jet=0)]
if __name__ == '__main__':
    a = sys.argv[1:]
    for k, q in enumerate(TYPES):
        if not a or str(k) in a: make(f'house_{k:02d}', seed=k, **q)
    for k, q in enumerate(FARM):
        if not a or 'farm' in a: make(f'farm_{k}', seed=40+k, **q)
