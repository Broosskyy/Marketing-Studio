"""Mesh building blocks with numpy: every function returns a Mesh, uv is in metres so that stone, wood and tiles keep their size.
Axes as in Unity: x right, y up, z forward."""
import numpy as np, math
pi = math.pi

class Mesh:
    __slots__ = ('v', 'f', 'n', 'uv', 'c')
    def __getstate__(s): return dict(v=s.v.astype(np.float32), f=s.f.astype(np.uint32), n=s.n.astype(np.float16), uv=s.uv.astype(np.float32), c=s.c.astype(np.float16))   # half the size on the disk
    def __setstate__(s, d):
        d = d[1] if isinstance(d, tuple) else d
        for k, t in (('v', np.float32), ('f', np.int64), ('n', np.float32), ('uv', np.float32), ('c', np.float32)): setattr(s, k, d[k].astype(t, copy=False))
    def __init__(s, v, f, n=None, uv=None, c=None):
        s.v = np.asarray(v, np.float32).reshape(-1, 3); s.f = np.asarray(f, np.int64).reshape(-1, 3); s.n = None if n is None else np.asarray(n, np.float32); m = len(s.v)
        s.uv = np.zeros((m, 2), np.float32) if uv is None else np.asarray(uv, np.float32); s.c = np.ones((m, 4), np.float32) if c is None else np.asarray(c, np.float32)
        if s.n is None: s.smooth()
    def smooth(s):
        a, b, c = (s.v[s.f[:, k]] for k in range(3)); n = np.cross(b-a, c-a); o = np.zeros_like(s.v); [np.add.at(o, s.f[:, k], n) for k in range(3)]; s.n = o/np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12); return s
    def flat(s):
        i = s.f.reshape(-1); v = s.v[i]; a, b, c = v[0::3], v[1::3], v[2::3]; n = np.cross(b-a, c-a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); return Mesh(v, np.arange(len(i)).reshape(-1, 3), np.repeat(n, 3, 0), s.uv[i], s.c[i])
    def at(s, x=0, y=0, z=0, yaw=0, scale=1, M=None):
        M = T((x, y, z), yaw, scale) if M is None else M; R = M[:3, :3]; I = np.linalg.inv(R).T; n = s.n @ I.T; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); return Mesh(s.v @ R.T+M[:3, 3], s.f, n, s.uv, s.c)
    def tint(s, rgb=None, a=None):
        """Colour factor as seen on screen, alpha as a mask."""
        c = s.c.copy()
        if rgb is not None: c[:, :3] = c[:, :3]*np.maximum(np.asarray(rgb, np.float32), 0)**2.2
        if a is not None: c[:, 3] = a
        return Mesh(s.v, s.f, s.n, s.uv, c)

def T(p=(0, 0, 0), yaw=0, s=1, pitch=0, roll=0):
    """Transform: scale, roll (about z), pitch (about x), yaw (about y), move. Degrees."""
    a, b, c = math.radians(yaw), math.radians(pitch), math.radians(roll); Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    M = np.eye(4); M[:3, :3] = Y @ X @ Z @ np.diag(np.broadcast_to(np.asarray(s, float), 3)); M[:3, 3] = p; return M
def frame(p, d, up=(0, 1, 0), s=1):
    """Transform whose y axis points along d."""
    d = np.asarray(d, float); d = d/np.linalg.norm(d); u = np.asarray(up, float); x = np.cross(u, d)
    if np.linalg.norm(x) < 1e-4: x = np.cross((1, 0, 0), d)
    x /= np.linalg.norm(x); z = np.cross(x, d); M = np.eye(4); M[:3, 0] = x*s; M[:3, 1] = d*s; M[:3, 2] = z*s; M[:3, 3] = p; return M

def join(ms):
    ms = [m for m in ms if m is not None and len(m.v)]
    if not ms: return Mesh(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)))
    o = np.cumsum([0]+[len(m.v) for m in ms[:-1]]); return Mesh(np.concatenate([m.v for m in ms]), np.concatenate([m.f+k for m, k in zip(ms, o)]), np.concatenate([m.n for m in ms]), np.concatenate([m.uv for m in ms]), np.concatenate([m.c for m in ms]))
def many(m, Ms, tints=None):
    """Copies of m under many transforms, vectorised."""
    Ms = np.asarray(Ms, np.float32); k, n = len(Ms), len(m.v)
    if not k: return join([])
    R = Ms[:, :3, :3]; v = np.einsum('kij,nj->kni', R, m.v)+Ms[:, None, :3, 3]; I = np.linalg.inv(R).transpose(0, 2, 1); q = np.einsum('kij,nj->kni', I, m.n); q /= np.maximum(np.linalg.norm(q, axis=2, keepdims=True), 1e-12); c = np.repeat(m.c[None], k, 0)
    if tints is not None: c = c.copy(); t = np.asarray(tints, np.float32); c[:, :, :t.shape[1]] *= t[:, None, :]
    return Mesh(v.reshape(-1, 3), (m.f[None]+np.arange(k)[:, None, None]*n).reshape(-1, 3), q.reshape(-1, 3), np.repeat(m.uv[None], k, 0).reshape(-1, 2), c.reshape(-1, 4))

def quad(a, b, c, d, uv=None):
    a, b, c, d = (np.asarray(x, float) for x in (a, b, c, d)); w, h = np.linalg.norm(b-a), np.linalg.norm(d-a); n = np.cross(b-a, d-a); n = n/max(np.linalg.norm(n), 1e-12)
    return Mesh([a, b, c, d], [[0, 1, 2], [0, 2, 3]], [n]*4, [[0, 0], [w, 0], [w, h], [0, h]] if uv is None else uv)
def box(sx, sy, sz, at=(0, 0, 0), bev=0, base=True, seedoff=0):
    """Box standing on at (base) or centred there, optional chamfer."""
    x, y, z = sx/2, sy/2, sz/2; b = min(bev, x*.9, y*.9, z*.9); out = []; c = np.asarray(at, float)+(0, y if base else 0, 0); o = seedoff
    F = [((0, 0, 1), (1, 0, 0), (0, 1, 0), x, y, z), ((0, 0, -1), (-1, 0, 0), (0, 1, 0), x, y, z), ((1, 0, 0), (0, 0, -1), (0, 1, 0), z, y, x), ((-1, 0, 0), (0, 0, 1), (0, 1, 0), z, y, x), ((0, 1, 0), (1, 0, 0), (0, 0, -1), x, z, y), ((0, -1, 0), (1, 0, 0), (0, 0, 1), x, z, y)]
    V, Fc, N, U = [], [], [], []
    for n, u, w, a, h, d in F:
        n, u, w = np.array(n, float), np.array(u, float), np.array(w, float); k = len(V); long = sx if abs(u[0]) else sz
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(n*d+u*i*(a-b)+w*j*(h-b)); N.append(n); U.append((i*a+a+o, j*h+h) if a >= h*.999 or n[1] == 0 and sy <= max(sx, sz) else (j*h+h+o, i*a+a) if n[1] else (i*a+a+o, j*h+h))
        Fc += [[k, k+1, k+2], [k, k+2, k+3]]
    if b > 0:
        P = lambda sgn, k: np.array([sgn[0]*(x-(b if k != 0 else 0)), sgn[1]*(y-(b if k != 1 else 0)), sgn[2]*(z-(b if k != 2 else 0))])
        def add(ps):
            k = len(V); ps = np.array(ps); n = np.cross(ps[1]-ps[0], ps[2]-ps[0]); n = n/np.linalg.norm(n); n = n if np.dot(n, ps.mean(0)) > 0 else -n; V.extend(ps); N.extend([n]*len(ps)); U.extend([(p[0]+p[2]+x+o, p[1]+y) for p in ps]); Fc.extend([[k, k+1, k+2]]+([[k, k+2, k+3]] if len(ps) == 4 else []))
        for i in (-1, 1):
            for j in (-1, 1):
                add([P((i, j, -1), 0), P((i, j, 1), 0), P((i, j, 1), 1), P((i, j, -1), 1)]); add([P((i, -1, j), 0), P((i, 1, j), 0), P((i, 1, j), 2), P((i, -1, j), 2)]); add([P((-1, i, j), 1), P((1, i, j), 1), P((1, i, j), 2), P((-1, i, j), 2)])
                for k in (-1, 1): add([P((i, j, k), 0), P((i, j, k), 1), P((i, j, k), 2)])
    return Mesh(np.array(V)+c, Fc, N, U)
def beam(a, b, w, h=None, bev=.01, up=(0, 1, 0)):
    """Timber from a to b, uv along the length."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.linalg.norm(d); m = box(w, L, h or w, bev=bev); m.uv = m.uv[:, ::-1] if L > w else m.uv; v = m.v; m.uv = np.stack([v[:, 1], (v[:, 0]+v[:, 2])], 1).astype(np.float32); return m.at(M=frame(a, d, up))
def lathe(prof, seg=32, arc=360, cap=False, smooth=True):
    """Turned shape from (radius, height) points."""
    p = np.asarray(prof, float); a = np.radians(np.linspace(0, arc, seg+1)); r, y = p[:, 0], p[:, 1]; v = np.stack([np.outer(np.cos(a), r), np.tile(y, (seg+1, 1)), np.outer(np.sin(a), r)], 2); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(y)))]); rm = max(r.max(), 1e-3)
    uv = np.stack([np.repeat((a*rm)[:, None], len(p), 1), np.tile(L, (seg+1, 1))], 2); k = len(p); i = np.arange(seg)[:, None]*k+np.arange(k-1); f = np.concatenate([np.stack([i, i+1, i+k+1], 2).reshape(-1, 3), np.stack([i, i+k+1, i+k], 2).reshape(-1, 3)])
    t = np.gradient(p, axis=0); n2 = np.stack([t[:, 1], -t[:, 0]], 1); n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9); n = np.stack([np.outer(np.cos(a), n2[:, 0]), np.tile(n2[:, 1], (seg+1, 1)), np.outer(np.sin(a), n2[:, 0])], 2); m = Mesh(v.reshape(-1, 3), f, n.reshape(-1, 3), uv.reshape(-1, 2)); return m if smooth else m.flat()
def cyl(r, h, seg=20, r2=None, at=(0, 0, 0), cap=True, bev=0):
    r2 = r if r2 is None else r2; b = bev; s = lathe([(r-b, 0), (r, b), (r2, h-b), (r2-b, h)] if b else [(r, 0), (r2, h)], seg); ms = [s if not b else s.flat() if seg < 9 else s]
    if cap: a = np.linspace(0, 2*pi, seg, endpoint=False); ms += [Mesh(np.concatenate([[[0, y, 0]], np.stack([np.cos(a)*q, np.full(seg, y), np.sin(a)*q], 1)]), [[0, 1+i, 1+(i+1) % seg] for i in range(seg)], np.tile([0, z, 0], (seg+1, 1)), np.concatenate([[[0, 0]], np.stack([np.cos(a)*q, np.sin(a)*q], 1)])) for y, q, z in ((h, r2-b, 1), (0, r-b, -1)) if q > 0]
    return join(ms).at(*at)
def tube(path, r, seg=8, caps=False, twist=0):
    """Round bar along a path, radius per point or one for all."""
    p = np.asarray(path, float); n = len(p); r = np.broadcast_to(np.asarray(r, float), n); d = np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); u = np.array([0, 1, 0.]) if abs(d[0][1]) < .9 else np.array([1, 0, 0.]); U = []
    for k in range(n): u = u-d[k]*np.dot(u, d[k]); u /= max(np.linalg.norm(u), 1e-9); U.append(u)
    U = np.array(U); W = np.cross(d, U); a = np.linspace(0, 2*pi, seg+1); nn = np.cos(a)[None, :, None]*U[:, None]+np.sin(a)[None, :, None]*W[:, None]; v = p[:, None]+nn*r[:, None, None]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); uv = np.stack([np.repeat(L[:, None], seg+1, 1), np.outer(r, a)], 2)
    i = np.arange(n-1)[:, None]*(seg+1)+np.arange(seg); s = seg+1; f = np.concatenate([np.stack([i, i+1, i+s+1], 2).reshape(-1, 3), np.stack([i, i+s+1, i+s], 2).reshape(-1, 3)]); return Mesh(v.reshape(-1, 3), f, nn.reshape(-1, 3), uv.reshape(-1, 2))
_ico = {}
def ico(k=2):
    """Unit sphere from an icosahedron."""
    if k in _ico: v, f = _ico[k]; return Mesh(v, f, v, np.stack([np.arctan2(v[:, 0], v[:, 2]), v[:, 1]], 1))
    if k == 0:
        t = (1+5**.5)/2; v = np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], float); f = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    else:
        m = ico(k-1); v, f = m.v.astype(float), m.f; e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel()+len(v); q = len(f); a, b, c = inv[:q], inv[q:2*q], inv[2*q:]; v = np.concatenate([v, (v[u[:, 0]]+v[u[:, 1]])/2]); f = np.concatenate([np.stack(x, 1) for x in ((f[:, 0], a, c), (f[:, 1], b, a), (f[:, 2], c, b), (a, b, c))])
    v /= np.linalg.norm(v, axis=1, keepdims=True); _ico[k] = (v, f); return ico(k)
def ball(r, k=2, at=(0, 0, 0), s=(1, 1, 1)): return ico(k).at(M=T(at, 0, np.asarray(s, float)*r))

# ---------------------------------------------------------------- noise in numpy
_TAB = np.random.default_rng(77).random(65536, dtype=np.float32); _POOL = None
def _vn(x, y, z, seed):
    """Value noise of one block, z None = flat."""
    i, j = np.floor(x), np.floor(y); u, v = (x-i).astype(np.float32), (y-j).astype(np.float32); u, v = u*u*u*(u*(u*6-15)+10), v*v*v*(v*(v*6-15)+10); a = i.astype(np.int64)*73856093+seed; b = j.astype(np.int64)*19349663; b1 = b+19349663; a1 = a+73856093
    def s(c): h = lambda p, q: _TAB[((n := p ^ q ^ c) ^ (n >> 15)) & 0xffff]; p, q = h(a, b), h(a, b1); p += (h(a1, b)-p)*u; q += (h(a1, b1)-q)*u; q -= p; q *= v; q += p; return q
    if z is None: return s(seed*83492791)
    k = np.floor(z); w = (z-k).astype(np.float32); w = w*w*w*(w*(w*6-15)+10); c = k.astype(np.int64)*83492791+seed*7919; p = s(c); return p+(s(c+83492791)-p)*w
def _blocks(f, shape, *arrays):
    """Runs f over pieces that fit into the cache, on up to three threads."""
    global _POOL; n = int(np.prod(shape)); step = 1 << 15; q = [None if a is None else a.reshape(-1) for a in arrays]
    if n <= step: return f(*q).reshape(shape)
    if _POOL is None: from concurrent.futures import ThreadPoolExecutor; _POOL = ThreadPoolExecutor(3)
    return np.concatenate(list(_POOL.map(lambda o: f(*(None if a is None else a[o:o+step] for a in q)), range(0, n, step)))).reshape(shape)
def _args(x, y, z): flat = np.ndim(z) == 0 and float(z) == 0; x, y, z = np.broadcast_arrays(*(np.asarray(q, np.float64) for q in (x, y, z))); return x, y, None if flat else z
def vnoise(x, y, z=0., seed=0): x, y, z = _args(x, y, z); d = int(seed) & 0xffff; return _blocks(lambda a, b, c: _vn(a, b, c, d), x.shape, x, y, z)
def nfbm(x, y, z=0., o=5, seed=0, gain=.5, ridge=False):
    x, y, z = _args(x, y, z)
    def f(x, y, z):
        s, a, t = 0, 1, 0
        for q in range(o): n = _vn(x, y, z, (int(seed)+q*17) & 0xffff); n = 1-np.abs(n*2-1) if ridge else n; s = s+a*n; t += a; a *= gain; x, y = (x*.8-y*.6)*2.03+13.7, (x*.6+y*.8)*2.03-7.1; z = None if z is None else z*2.03+5.3
        return s/t
    return _blocks(f, x.shape, x, y, z)
def smooth(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)

def rock(k=4, seed=0, s=(1, 1, 1), rough=.35, flatb=True, cuts=9):
    """Boulder: sphere cut by random planes, then noise."""
    r = np.random.default_rng(seed); m = ico(k); v = m.v.astype(float).copy()
    for _ in range(cuts): n = r.normal(size=3); n /= np.linalg.norm(n); d = r.uniform(.55, .9); q = v @ n; v -= np.outer(np.maximum(q-d, 0)*.92, n)
    f = 1+rough*(nfbm(v[:, 0]*1.7+seed*3, v[:, 1]*1.7, v[:, 2]*1.7, 4, seed)-.5)+rough*.35*(nfbm(v[:, 0]*6, v[:, 1]*6+seed, v[:, 2]*6, 3, seed+5)-.5); v *= f[:, None]*np.asarray(s, float)
    if flatb: v[:, 1] = np.where(v[:, 1] < -.35*s[1], -.35*s[1]+(v[:, 1]+.35*s[1])*.1, v[:, 1])
    return Mesh(v, m.f)

def grid_mesh(X, Y, Z, uv=None, c=None):
    """Surface from three 2D arrays."""
    a, b = X.shape; v = np.stack([X, Y, Z], 2).reshape(-1, 3); i = np.arange(a-1)[:, None]*b+np.arange(b-1); f = np.concatenate([np.stack([i, i+1, i+b+1], 2).reshape(-1, 3), np.stack([i, i+b+1, i+b], 2).reshape(-1, 3)])
    if uv is None: P = np.stack([X, Y, Z], 2); U = np.concatenate([np.zeros((a, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); W = np.concatenate([np.zeros((1, b)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)], 0); uv = np.stack([U, W], 2)
    return Mesh(v, f, None, np.asarray(uv).reshape(-1, 2), None if c is None else np.asarray(c).reshape(-1, 4))
def cloth(p00, p10, p11, p01, sag=.3, n=16, folds=0, fold=.05, seed=0, both=True):
    """Hanging cloth between four corners."""
    u, v = np.meshgrid(np.linspace(0, 1, n*2), np.linspace(0, 1, n)); P = sum(np.asarray(p, float)*w[..., None] for p, w in ((p00, (1-u)*(1-v)), (p10, u*(1-v)), (p11, u*v), (p01, (1-u)*v))); s = 4*u*(1-u); P[..., 1] -= sag*(s*.6+4*v*(1-v)*.4*s); N = np.cross(np.asarray(p10, float)-p00, np.asarray(p01, float)-p00); N = N if N.any() else np.cross(np.asarray(p10, float)-p00, np.asarray(p11, float)-p00); N = N/np.linalg.norm(N)
    if folds: P += (np.sin(u*folds*2*pi+3*nfbm(u*2, v, 0, 2, seed))*fold*(.4+.6*v))[..., None]*N
    P += ((nfbm(u*4, v*4, 0, 3, seed)-.5)*fold)[..., None]*N; return grid_mesh(P[..., 0], P[..., 1], P[..., 2])
def rope(a, b, sag=.3, r=.012, n=14): t = np.linspace(0, 1, n)[:, None]; p = np.asarray(a, float)*(1-t)+np.asarray(b, float)*t; p[:, 1] -= (4*t*(1-t))[:, 0]*sag; return tube(p, r, 5)
def extrude(poly, h, uvs=1):
    """Vertical prism over a simple polygon in x, z. Ear clipping."""
    p = np.asarray(poly, float); area = .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); p = p if area > 0 else p[::-1]; n = len(p); idx = list(range(n)); tri = []; cr = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); guard = 0
    while len(idx) > 3 and guard < 9999:
        guard += 1
        for k in range(len(idx)):
            i, j, l = idx[k-1], idx[k], idx[(k+1) % len(idx)]
            if cr(p[i], p[j], p[l]) <= 1e-12: continue
            if any(cr(p[i], p[j], p[q]) >= 0 and cr(p[j], p[l], p[q]) >= 0 and cr(p[l], p[i], p[q]) >= 0 for q in idx if q not in (i, j, l)): continue
            tri.append((i, j, l)); idx.pop(k); break
        else: break
    tri.append(tuple(idx[:3])); top = Mesh(np.stack([p[:, 0], np.full(n, h), p[:, 1]], 1), tri, np.tile([0, 1, 0], (n, 1)), p); bot = Mesh(np.stack([p[:, 0], np.zeros(n), p[:, 1]], 1), tri, np.tile([0, -1, 0], (n, 1)), p); L = 0; ms = [top, bot]
    for i in range(n):
        a, b = p[i], p[(i+1) % n]; w = np.linalg.norm(b-a)
        if w < 1e-9: continue
        ms.append(quad((a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], h, b[1]), (a[0], h, a[1]), [[L, 0], [L+w, 0], [L+w, h], [L, h]])); q = np.array([(b-a)[1], 0, -(b-a)[0]])/w; ms[-1].n[:] = q; L += w
    return join(ms)
def plate(poly, t):
    """Upright plate: polygon in x, y with thickness t in z."""
    m = extrude(poly, t); v = m.v[:, [0, 2, 1]].copy(); v[:, 2] -= t/2; return Mesh(v, m.f, m.n[:, [0, 2, 1]], m.uv, m.c)
def archway(w, h, r, thick, legs=True, seg=16, point=0):
    """Wall bay with an arched opening: width w, height h, opening radius r (point > 0 makes it pointed)."""
    a = np.linspace(pi, 0, seg+1); x = np.cos(a)*r; y = np.sin(a)*r*(1+point*(1-np.abs(np.cos(a)))); sy = h-(r*(1+point))-max(.25*r, .2); y0 = max(sy, .1); P = [(-w/2, 0), (-w/2, h), (w/2, h), (w/2, 0), (r, 0)]+[(q, y0+p) for q, p in zip(x[::-1], y[::-1])]+[(-r, 0)]; return plate(P, thick)

# ---------------------------------------------------------------- finished meshes on disk
_SRC = None
def cached(fn):
    """Keeps the result of a mesh function in out/cache. The key holds the arguments and the source of the shared kits."""
    import functools, hashlib, pickle, os, inspect; here = os.path.dirname(os.path.abspath(__file__)); fold = here+'/out/cache'
    @functools.wraps(fn)
    def g(*a, **k):
        global _SRC
        if _SRC is None: _SRC = hashlib.sha1(b''.join(open(f'{here}/{n}.py', 'rb').read() for n in ('kit',))).hexdigest()
        body = inspect.getsource(inspect.getmodule(fn)) if k.pop('_whole', True) else ''; h = hashlib.sha1(repr((fn.__name__, a, sorted(k.items()), _SRC, body)).encode()).hexdigest()[:20]; f = f'{fold}/{fn.__name__}_{h}.pkl'
        if os.path.exists(f): return pickle.load(open(f, 'rb'))
        r = fn(*a, **k); os.makedirs(fold, exist_ok=True); pickle.dump(r, open(f+'.tmp', 'wb'), 4); os.replace(f+'.tmp', f); return r
    return g
