"""Plants grown by rule: broadleaf trees, conifers, bushes, grass, flowers, ferns, reeds, mushrooms, vines. Everything vectorised, leaves are real geometry."""
from vista import *

def stems(P, R, seg):
    """Tubes for many stems at once. P: (n, k, 3) points, R: (n, k) radii."""
    n, k = P.shape[:2]; d = np.gradient(P, axis=1); d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); ref = np.where(np.abs(d[:, :1, 1:2]) < .85, [[[0, 1, 0.]]], [[[1, 0, 0.]]]); u = np.cross(d, np.broadcast_to(ref, d.shape)); u /= np.maximum(np.linalg.norm(u, axis=2, keepdims=True), 1e-9); w = np.cross(d, u)
    a = np.linspace(0, 2*pi, seg+1); N = np.cos(a)[None, None, :, None]*u[:, :, None]+np.sin(a)[None, None, :, None]*w[:, :, None]; V = P[:, :, None]+N*R[:, :, None, None]; L = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); uv = np.stack([np.repeat(L[:, :, None], seg+1, 2), R[:, :, None]*a[None, None]], 3)
    s = seg+1; i = (np.arange(n)[:, None, None]*k*s+np.arange(k-1)[None, :, None]*s+np.arange(seg)[None, None]).reshape(-1); f = np.concatenate([np.stack([i, i+1, i+s+1], 1), np.stack([i, i+s+1, i+s], 1)]); return Mesh(V.reshape(-1, 3), f, N.reshape(-1, 3), uv.reshape(-1, 2))

def children(rng, P, R, n, t0, t1, ang, ratio, shape, k, curve=0, wander=.12, rr=.6, minr=.004, updown=0, Lbase=None, flat=0):
    """n children on every stem: angle from the parent, length share, bending towards up (curve > 0) or down."""
    m, pk = P.shape[:2]; L = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1) if Lbase is None else Lbase; t = t0+(t1-t0)*(np.arange(n)[None]+rng.random((m, n)))/n; x = t*(pk-1); i = np.clip(x.astype(int), 0, pk-2); f = (x-i)[..., None]; row = np.arange(m)[:, None]; p = P[row, i]*(1-f)+P[row, i+1]*f; d = P[row, i+1]-P[row, i]; d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); r = R[row, i]*(1-f[..., 0])+R[row, i+1]*f[..., 0]
    az = (np.arange(n)[None]*2.39996+rng.random((m, 1))*6.28+rng.normal(0, .35, (m, n))); ref = np.where(np.abs(d[..., 1:2]) < .8, [[[0, 1, 0.]]], [[[1, 0, 0.]]]); u = np.cross(d, np.broadcast_to(ref, d.shape)); u /= np.maximum(np.linalg.norm(u, axis=2, keepdims=True), 1e-9); w = np.cross(d, u)
    if flat: az = np.where(np.arange(n)[None] % 2 == 0, 0, pi)+rng.normal(0, .25, (m, n))
    a = np.radians(ang)*(1+rng.normal(0, .14, (m, n))); a = a if np.ndim(ang) == 0 or np.shape(ang) != () else a; e = np.cos(a)[..., None]*d+np.sin(a)[..., None]*(np.cos(az)[..., None]*u+np.sin(az)[..., None]*w); e = e.reshape(-1, 3); ln = (L[:, None]*ratio*shape(t)*(1+rng.normal(0, .16, (m, n)))).reshape(-1); ln = np.maximum(ln, .02)
    Q = np.zeros((m*n, k, 3)); Q[:, 0] = p.reshape(-1, 3); g = e
    for j in range(1, k): g = g+np.array([0, curve/k, 0])+rng.normal(0, wander, g.shape); g = g/np.linalg.norm(g, axis=1, keepdims=True); Q[:, j] = Q[:, j-1]+g*(ln/(k-1))[:, None]
    r0 = np.maximum(np.minimum(r.reshape(-1)*rr, ln*.05), minr); return Q, r0[:, None]*np.linspace(1, .3, k)[None], ln

def leaves(rng, P, n, size, t0=.15, up=.5, aspect=.5, spread=.06, soft=.55, centre=None, fold=.25, hang=0, tint=None):
    """n leaves on every stem: folded diamonds."""
    m, k = P.shape[:2]; t = t0+(1-t0)*rng.random((m, n)); x = t*(k-1); i = np.clip(x.astype(int), 0, k-2); f = (x-i)[..., None]; row = np.arange(m)[:, None]; p = (P[row, i]*(1-f)+P[row, i+1]*f).reshape(-1, 3); d = (P[row, i+1]-P[row, i]).reshape(-1, 3); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); N = len(p); p = p+rng.normal(0, spread, (N, 3))
    a = rng.normal(size=(N, 3)); a = a+d*.7+np.array([0, -hang, 0]); a /= np.linalg.norm(a, axis=1, keepdims=True); nn = rng.normal(size=(N, 3))*(1-up)+np.array([0, up*1.5, 0]); s = np.cross(a, nn); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); nn = np.cross(s, a); z = (size*(1+rng.normal(0, .25, N)))[:, None]; w = z*aspect*.5
    v = np.stack([p, p+a*z*.45+s*w+nn*w*fold, p+a*z, p+a*z*.45-s*w+nn*w*fold], 1); c = P.reshape(-1, 3).mean(0) if centre is None else np.asarray(centre, float); o = p-c; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9); q = nn*np.sign((nn*o).sum(1, keepdims=True)+1e-9)*(1-soft)+o*soft+rng.normal(0, .12, (N, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True)
    b = np.arange(N)[:, None]*4; F = np.concatenate([b+[0, 1, 2], b+[0, 2, 3]]); C = np.ones((N, 4, 4), np.float32); h = np.clip((p[:, 1]-p[:, 1].min())/max(np.ptp(p[:, 1]), .01), 0, 1); C[..., :3] = (.62+.38*h**.7)[:, None, None]*(1 if tint is None else tint); return Mesh(v.reshape(-1, 3), F, np.repeat(q, 4, 0), None, C.reshape(-1, 4))

@cached
def broadleaf(seed=0, h=11, r=.28, bare=.28, spread=.62, dense=1., leaf=.15, bark='bark', green='leaf', up=.35, lean=.05, n1=16, n2=9, n3=7, droop=0, aspect=.55, crown=None, wob=.05, detail=1.):
    """Broadleaf tree: trunk, three orders of branches, leaves on the last."""
    rng = np.random.default_rng(seed); k = 9; y = np.linspace(0, 1, k); a = rng.random()*6.28; w = np.cumsum(rng.normal(0, wob, (k, 2)), 0)*h*.12; T0 = np.stack([w[:, 0]+math.cos(a)*lean*h*y**1.5, y*h*.86, w[:, 1]+math.sin(a)*lean*h*y**1.5], 1)[None]; T0[0, 0, [0, 2]] = 0; R0 = (r*((1-y)**.75*.9+.1)*(1+.55*np.exp(-y*16)))[None]
    sh = crown or (lambda t: .35+.75*np.sin(np.clip((t-bare)/(1-bare), 0, 1)**.75*pi*.86+.28)); A, RA, LA = children(rng, T0, R0, n1, bare, .98, 62, spread, sh, 7, up, .13, .55, .02, Lbase=np.array([h*.86])); B, RB, LB = children(rng, A, RA, n2, .25, 1, 48, .5, lambda t: 1.15-.6*t, 5, up*.6-droop, .16, .55, .008); C, RC, LC = children(rng, B, RB, n3, .2, 1, 46, .5, lambda t: 1.1-.5*t, 4, .1-droop*1.6, .2, .6, .004)
    big = RA[:, 0] > 0; m = Model((bark, stems(T0, R0, 12)), (bark, stems(A, RA, 7)), (bark, stems(B, RB, 4)), (bark, stems(C, RC, 3))); c = np.array([T0[0, -1, 0]*.7, h*(.5+bare*.4), T0[0, -1, 2]*.7]); nl = int(13*dense*detail); m.add(green, leaves(rng, C, nl, leaf, .1, .45, aspect, leaf*.45, centre=c, hang=droop)); m.add(green, leaves(rng, B, int(8*dense), leaf, .3, .45, aspect, leaf*.4, centre=c, hang=droop)); return m.done()

@cached
def fartree(seed=0, h=10, w=4., green='leaf', leaf=.42, n=3400, crown=.2, bark='bark', shape='round'):
    """Tree for the distance: lumps of foliage covered with leaves, closed and light."""
    rng = np.random.default_rng(seed); m = Model((bark, tube([(0, -.4, 0), (rng.normal(0, .15), h*.3, 0), (0, h*.6, 0)], [.03*h, .022*h, .01*h], 6))); k = 13 if shape == 'round' else 6; c = []
    for i in range(k):
        t = i/(k-1); a = i*2.4+rng.random(); q = math.sin((.18+.78*t)*pi)**.7 if shape == 'round' else 1-t*.9; y = h*(crown+(.86-crown)*t); r = w*(.27 if shape == 'round' else .46)*(.6+.5*q)*rng.uniform(.75, 1.3); e = w*.5*q*(0 if i == k-1 else 1)*rng.uniform(.75, 1.2); c.append((math.cos(a)*e, y, math.sin(a)*e, r))
    P, N_ = [], []
    for x, y, z, r in c: b = ico(2); f = 1+.32*(nfbm(b.v[:, 0]*1.6+x+seed, b.v[:, 1]*1.6+y, b.v[:, 2]*1.6+z, 3, seed)-.5); v = b.v*f[:, None]*[r, r*.82, r]+[x, y, z]; m.add(green, Mesh(v*1, b.f).tint((.8, .84, .74))); d = rng.normal(size=(n//k, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); P.append(d*[r, r*.82, r]*rng.uniform(.92, 1.16, (len(d), 1))+[x, y, z]); N_.append(d)
    P, N_ = np.concatenate(P), np.concatenate(N_); a = np.cross(N_, rng.normal(size=N_.shape)); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(N_, a)+N_*.55*rng.normal(0, 1, (len(N_), 1)); s = leaf*rng.uniform(.6, 1.2, (len(P), 1)); v = np.stack([P-a*s*.5, P-b*s*.32, P+a*s*.5, P+b*s*.32], 1).reshape(-1, 3); i = np.arange(len(P))[:, None]*4; f = np.concatenate([i+[0, 1, 2], i+[0, 2, 3]]); lt = np.clip(.72+.4*(P[:, 1]-h*crown)/(h*(1-crown)), .6, 1.1); C = np.ones((len(v), 4)); C[:, :3] = np.repeat(lt*rng.uniform(.8, 1.15, len(P)), 4)[:, None]; C[:, 3] = np.repeat(rng.random(len(P)), 4); m.add(green, Mesh(v, f, np.repeat(N_, 4, 0), None, C)); return m.done()
@cached
def conifer(seed=0, h=16, r=.24, spread=.2, green='needle', bark='bark', bare=.08, n=120, droop=.55, dense=1., snow=0):
    """Spruce: drooping boughs around a straight trunk, twigs with needle tufts."""
    rng = np.random.default_rng(seed); k = 8; y = np.linspace(0, 1, k); T0 = np.stack([np.cumsum(rng.normal(0, .012, k))*h*.2, y*h, np.cumsum(rng.normal(0, .012, k))*h*.2], 1)[None]; T0[0, 0, [0, 2]] = 0; R0 = (r*(1-y*.96)*(1+.4*np.exp(-y*18)))[None]
    A, RA, LA = children(rng, T0, R0, n, bare, .995, 80, spread, lambda t: (1-t)**.82*(1+.18*np.sin(t*70))+.035, 6, -droop, .05, .35, .008, Lbase=np.array([h])); B, RB, LB = children(rng, A, RA, 15, .12, 1, 52, .42, lambda t: 1.05-.75*t, 4, -.25, .08, .5, .003, flat=1)
    m = Model((bark, stems(T0, R0, 10)), (bark, stems(A, RA, 4)), (bark, stems(B, RB, 3))); c = np.array([0, h*.35, 0]); sz = .16*(h/16)**.4; m.add(green, leaves(rng, B, int(15*dense), sz, .02, .25, .2, .035, soft=.45, centre=c, hang=.25)); m.add(green, leaves(rng, A, int(26*dense), sz, .25, .3, .2, .05, soft=.45, centre=c, hang=.2))
    if snow: q = leaves(rng, B, int(7*snow), .24, .15, 1., .8, .02, soft=.2, centre=c); q.v[:, 1] += .03; m.add('snowleaf', q); q = leaves(rng, A, int(12*snow), .3, .3, 1., .8, .02, soft=.2, centre=c); q.v[:, 1] += .04; m.add('snowleaf', q)
    return m.done()

@cached
def bush(seed=0, r=1., h=1.1, leaf=.09, green='leaf', bark='bark', dense=1., n=26):
    rng = np.random.default_rng(seed); a = rng.random(n)*6.28; e = rng.uniform(.25, 1.45, n); d = np.stack([np.cos(a)*np.cos(e), np.sin(e), np.sin(a)*np.cos(e)], 1); L = 1/np.sqrt((np.cos(e)/r)**2+(np.sin(e)/h)**2)*rng.uniform(.75, 1.05, n); t = np.linspace(0, 1, 5); P = d[:, None]*(L[:, None]*t[None])[..., None]+rng.normal(0, .04*r, (n, 5, 3))*t[None, :, None]; R = np.full((n, 1), .012*r)*np.linspace(1, .4, 5)[None]
    B, RB, _ = children(rng, P, R, 8, .3, 1, 50, .42, lambda t: 1.1-.4*t, 4, .1, .2, .6, .003); return Model((bark, stems(P, R, 4)), (bark, stems(B, RB, 3)), (green, leaves(rng, B, int(15*dense), leaf, .05, .4, .55, leaf*.6, centre=(0, h*.2, 0))), (green, leaves(rng, P, int(12*dense), leaf, .35, .4, .55, leaf*.6, centre=(0, h*.2, 0)))).done()

def blades(rng, p, h, w, bend, seg=3, tip=.12, dark=.45, tint=None):
    """Grass blades: tapered bent strips. p (n, 3), h, w (n)."""
    n = len(p); a = rng.random(n)*6.28; d = np.stack([np.cos(a), np.zeros(n), np.sin(a)], 1); s = np.stack([-np.sin(a), np.zeros(n), np.cos(a)], 1); t = np.linspace(0, 1, seg+1)[None, :, None]; H = h[:, None, None]; b = (bend*(.4+rng.random(n)))[:, None, None]; c = p[:, None]+np.array([0, 1, 0])*H*t*(1-.35*b*t)+d[:, None]*H*b*t**2; wd = w[:, None, None]*(1-t*(1-tip)); v = np.stack([c-s[:, None]*wd, c+s[:, None]*wd], 2).reshape(-1, 3); m = 2*(seg+1); i = np.arange(n)[:, None, None]*m+np.arange(seg)[None, :, None]*2; f = np.concatenate([(i+np.array([0, 1, 3])).reshape(-1, 3), (i+np.array([0, 3, 2])).reshape(-1, 3)])
    q = np.array([0, 1., 0])*.8+(-d*.45+rng.normal(0, .25, (n, 3))); q /= np.linalg.norm(q, axis=1, keepdims=True); C = np.ones((n, seg+1, 2, 4), np.float32); C[..., :3] = (dark+(1-dark)*np.linspace(0, 1, seg+1)**.8)[None, :, None, None]
    if tint is not None: C[..., :3] *= tint[:, None, None, :]
    return Mesh(v, f, np.repeat(q, m, 0), None, C.reshape(-1, 4))
@cached
def grass(seed=0, size=2., n=900, h=.28, w=.006, bend=.6, mt='blade', clump=.6, seeds=0):
    rng = np.random.default_rng(seed); p = np.zeros((n, 3)); q = rng.random((n*3, 2))*size-size/2; k = nfbm(q[:, 0]*2.3+seed, q[:, 1]*2.3, 0, 2)+rng.random(n*3)*(1-clump); q = q[np.argsort(-k)[:n]]; p[:, [0, 2]] = q; hh = h*np.clip(rng.normal(1, .3, n), .35, 1.9)*(.75+.6*nfbm(q[:, 0]*1.7+9, q[:, 1]*1.7, seed, 2)); m = Model((mt, blades(rng, p, hh, np.full(n, w)*(1+rng.random(n)*.6), bend)))
    if seeds: i = rng.choice(n, seeds, False); hh2 = hh[i]*1.5+.12; m.add('straw', blades(rng, p[i], hh2, np.full(seeds, .0025), .25, 3, .8, .8)); 
    return m.done()
@cached
def flowers(seed=0, size=2., n=26, h=.3, petal='petal', colours=((1, 1, 1),), r=.028, np_=7, core='yolk'):
    rng = np.random.default_rng(seed); q = rng.random((n*4, 2))*size-size/2; k = nfbm(q[:, 0]*1.6+seed*7, q[:, 1]*1.6, 0, 2); q = q[np.argsort(-k)[:n]]; p = np.zeros((n, 3)); p[:, [0, 2]] = q; hh = h*rng.uniform(.6, 1.25, n); m = Model(('blade', blades(rng, p, hh, np.full(n, .0035), .12, 3, .8, .5))); a = np.linspace(0, 2*pi, np_, endpoint=False); fl = join([Mesh([(0, 0, 0), (math.cos(x-.35)*r*.7, .006, math.sin(x-.35)*r*.7), (math.cos(x)*r, .002+r*.15, math.sin(x)*r), (math.cos(x+.35)*r*.7, .006, math.sin(x+.35)*r*.7)], [[0, 1, 2], [0, 2, 3]], [(0, 1, 0)]*4) for x in a]); top = p+np.array([0, 1, 0])*(hh*.96)[:, None]
    M = [T(t, rng.random()*360, rng.uniform(.7, 1.3), rng.normal(0, 22), rng.normal(0, 22)) for t in top]; col = np.array(colours)[rng.integers(0, len(colours), n)]*rng.uniform(.8, 1, (n, 1)); m.add(petal, many(fl, M, col)); m.add(core, many(ico(1).at(scale=r*.3), M)); return m.done()
@cached
def fern(seed=0, r=.7, n=13, green='fern'):
    rng = np.random.default_rng(seed); ms = []
    for k in range(n):
        a = k/n*6.28+rng.normal(0, .2); L = r*rng.uniform(.7, 1.15); t = np.linspace(0, 1, 26); x = L*t; y = L*(1.05*t-1.0*t**2.2)*rng.uniform(.8, 1.2); c = np.stack([x, y, 0*t], 1); w = L*.3*np.sin(np.clip(t*1.02+.08, 0, 1)*pi)**.8*(1-t*.5); v, f = [], []
        for s in (-1, 1): i = len(v)*1; b = np.stack([c-[.006, 0, 0], c+[.02*L/.7, 0, 0], c+np.stack([.05*L+0*t, -.22*w, s*w], 1)], 1).reshape(-1, 3); f.append(np.arange(len(b)).reshape(-1, 3)+(0 if s < 0 else len(b))); v.append(b)
        m = Mesh(np.concatenate(v), np.concatenate(f)); m.n[:] = m.n*.2+np.array([0, 1, 0]); m.n /= np.linalg.norm(m.n, axis=1, keepdims=True); m.c[:, :3] = (.55+.45*np.clip(m.v[:, :1]/L, 0, 1)); ms.append(m.at(yaw=math.degrees(a)))
    return Model((green, join(ms))).done()
@cached
def reeds(seed=0, size=1.6, n=170, h=1.7, heads=26, mt='reed'):
    rng = np.random.default_rng(seed); q = rng.normal(0, size*.28, (n, 2)); p = np.zeros((n, 3)); p[:, [0, 2]] = q; hh = h*np.clip(rng.normal(.8, .2, n), .3, 1.25); m = Model((mt, blades(rng, p, hh, np.full(n, .009), .35, 5, .08, .5))); i = rng.choice(n, heads, False); m.add('reedhead', join([tube([p[j]+[0, hh[j]*.2, 0], p[j]+[0, hh[j]*.95, 0]], .004, 4) for j in i]+[tube(np.array([[0, 0, 0], [0, .02, 0], [0, .15, 0], [0, .17, 0]])+p[j]+[0, hh[j]*.95, 0], [.004, .014, .014, .003], 6) for j in i])); return m.done()
@cached
def wheat(seed=0, size=2., n=700, h=.95):
    rng = np.random.default_rng(seed); p = np.zeros((n, 3)); p[:, [0, 2]] = rng.random((n, 2))*size-size/2; hh = h*np.clip(rng.normal(1, .08, n), .7, 1.2); m = Model(('wheat', blades(rng, p, hh, np.full(n, .0035), .16, 3, .7, .55))); q = p+np.array([0, 1, 0])*(hh*.93)[:, None]; m.add('wheat', blades(rng, q, np.full(n, .11), np.full(n, .011), .5, 2, .3, .9)); return m.done()
def mushroom(h=1., r=.45, stem=.09, dome=.5, seed=0, cap='cap', leg='stem', gill='gill', bend=.12, seg=36, lip=.12, glow=False):
    """Mushroom with gills under the cap."""
    rng = np.random.default_rng(seed); a = rng.random()*6.28; t = np.linspace(0, 1, 10); b = bend*h; P = np.stack([np.cos(a)*b*t**2, h*t, np.sin(a)*b*t**2], 1); R = stem*h*(1-.35*t+.45*np.exp(-t*9)); m = Model((leg, tube(P, R, 14))); e = np.linspace(0, 1, 16); D = r*dome; prof = [(1e-3, D)]+[(r*math.sin(x*pi/2)**(1.1), D*math.cos(x*pi/2)**.9) for x in e[1:]]+[(r*.985, -D*lip), (r*.93, -D*lip*1.1)]; c = lathe(prof, seg); q = c.v; ang = np.arctan2(q[:, 2], q[:, 0]); wb = 1+.06*np.sin(ang*3+seed)+.04*np.sin(ang*7+seed*2); q[:, 0] *= wb; q[:, 2] *= wb; q[:, 1] += .05*D*np.sin(ang*2+seed)*(np.hypot(q[:, 0], q[:, 2])/r)**2; c.smooth(); m.add(cap, c.at(*P[-1]))
    n = 64; w = np.linspace(0, 2*pi, n, endpoint=False); s0, s1 = R[-1]*.9, r*.95; y0, y1 = -D*.02, -D*lip*.9; g = [Mesh([(math.cos(x)*s0, y0, math.sin(x)*s0), (math.cos(x)*s1, y1, math.sin(x)*s1), (math.cos(x)*s1, y1+D*.1, math.sin(x)*s1), (math.cos(x)*s0*1.2, y0+D*.32, math.sin(x)*s0*1.2)], [[0, 1, 2], [0, 2, 3]]) for x in w]; m.add(gill, join(g).at(*P[-1])); m.add(gill, lathe([(s0, D*.12), (r*.9, -D*lip*.3)], seg).at(*P[-1])); return m.done()
def cover(rng, mesh, n, size, mask=None, off=.03, aspect=.7, hang=.6, mt='ivy'):
    """Leaves lying on a surface, e.g. ivy. mask(points, normals) -> probability."""
    a, b, c = (mesh.v[mesh.f[:, k]] for k in range(3)); ar = np.linalg.norm(np.cross(b-a, c-a), axis=1); i = rng.choice(len(ar), n, p=ar/ar.sum()); u = rng.random((n, 2)); fl = u.sum(1) > 1; u[fl] = 1-u[fl]; p = a[i]+(b-a)[i]*u[:, :1]+(c-a)[i]*u[:, 1:]; q = mesh.n[mesh.f[i, 0]]
    if mask is not None: k = rng.random(n) < mask(p, q); p, q = p[k], q[k]
    n = len(p); d = rng.normal(size=(n, 3))+np.array([0, -hang*2, 0]); d -= (d*q).sum(1, keepdims=True)*q*.85; d /= np.linalg.norm(d, axis=1, keepdims=True); s = np.cross(d, q+rng.normal(0, .35, (n, 3))); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); z = (size*(1+rng.normal(0, .3, n)))[:, None]; p = p+q*(off*rng.random((n, 1))+.005); w = z*aspect*.5; v = np.stack([p, p+d*z*.4+s*w, p+d*z+q*z*.12, p+d*z*.4-s*w], 1); nn = q+rng.normal(0, .3, (n, 3)); nn /= np.linalg.norm(nn, axis=1, keepdims=True); b = np.arange(n)[:, None]*4; return Mesh(v.reshape(-1, 3), np.concatenate([b+[0, 1, 2], b+[0, 2, 3]]), np.repeat(nn, 4, 0))
@cached
def palm(seed=0, h=8, r=.16, n=22, L=2.9, green='palm', bark='bark'):
    rng = np.random.default_rng(seed); a = rng.random()*6.28; t = np.linspace(0, 1, 12); P = np.stack([np.cos(a)*h*.22*t**1.8, h*t, np.sin(a)*h*.22*t**1.8], 1); m = Model((bark, tube(P, r*(1.25-.5*t+.5*np.exp(-t*12))*(1+.05*np.sin(np.arange(12)*3)), 10))); ms = []
    for k in range(n):
        e = rng.uniform(-.25, 1.2); l = L*rng.uniform(.8, 1.1); s = np.linspace(0, 1, 34); x = l*(s*math.cos(e*.8)); y = l*(s*math.sin(e)*.9-.75*s**2.2); c = np.stack([x, y, 0*s], 1); w = l*.24*np.sin(np.clip(s*.93+.09, 0, 1)*pi)**.6; v = []
        for q in (-1, 1): b = np.stack([c, c+[l*.022, 0, 0], c+np.stack([.13*l*(1-s*.4), -.6*w, q*w], 1)], 1).reshape(-1, 3); v.append(b)
        b = np.concatenate(v); f = Mesh(b, np.arange(len(b)).reshape(-1, 3)); f.n[:] = f.n*.3+np.array([0, 1, 0]); f.n /= np.linalg.norm(f.n, axis=1, keepdims=True); ms.append(f.at(yaw=k*137.5+rng.normal(0, 12)))
    m.add(green, join(ms).at(*P[-1])); return m.done()

def basics():
    """Plant materials of the temperate world."""
    mat('bark', 'wood', '5d4a38', '3b2e23', '4a5a2c', k=(.07, .02, .8), bump=2.2, rough=.95, spec=.3); mat('barklight', 'wood', '8b7c68', '5f5344', '5f6b3a', k=(.09, .015, .4), bump=1.6, rough=.95, spec=.3)
    mat('leaf', 'leaf', '6d8f2f', '486f1f', '9aa83a', k=(.1,), trans=.42, rough=.55, spec=.6); mat('leafdark', 'leaf', '456b2a', '2f5220', '6f8a35', k=(.08,), trans=.38, rough=.5, spec=.6); mat('needle', 'leaf', '2f5230', '23402a', '4a6b35', k=(.1,), trans=.18, rough=.6, spec=.4); mat('blade', 'leaf', '7c9a3a', '5b8129', 'b0a75a', k=(.12,), trans=.4, rough=.6, spec=.35)
    mat('straw', 'leaf', 'c9b673', 'a8924e', trans=.3, rough=.8, spec=.3); mat('wheat', 'leaf', 'd8b45a', 'c09540', 'e4c878', k=(.2,), trans=.35, rough=.7, spec=.3); mat('petal', 'leaf', 'ffffff', 'f2f2f2', trans=.35, rough=.6, spec=.2); mat('yolk', 'flat', 'e8b028', rough=.8); mat('fern', 'leaf', '5f8a30', '44702a', '86a040', k=(.15,), trans=.42, rough=.5, spec=.5); mat('reed', 'leaf', '7d8f43', '9a9450', 'b7a566', k=(.25,), trans=.35, rough=.6, spec=.3); mat('reedhead', 'flat', '5a3a22', '7a5532', k=(1,), scale=8, rough=.95); mat('ivy', 'leaf', '3f6a27', '2c4f1e', '6f8a35', k=(.1,), trans=.3, rough=.4, spec=.7)
    mat('cap', 'flat', 'b5482a', 'd98a4a', k=(1,), scale=2.5, rough=.45, trans=.1); mat('stem', 'flat', 'e4d8c0', 'c4b393', k=(1,), scale=5, rough=.8, trans=.1); mat('gill', 'flat', 'e9dcc4', 'cbb594', k=(.6,), scale=9, rough=.9, trans=.45)
