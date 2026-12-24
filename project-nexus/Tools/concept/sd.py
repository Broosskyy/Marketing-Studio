"""Shape language: signed distance nodes that write WGSL for the renderer and can also be evaluated with numpy
(collision for cloth, export as a mesh later). Metres, z up, a figure faces +Y, its right side is +X."""
import numpy as np

def V(*a): return np.array(a[0] if len(a) == 1 and np.ndim(a[0]) else a, float)
def nrm(v): v = np.asarray(v, float); return v/max(np.linalg.norm(v), 1e-12)
def lerp(a, b, t): return V(a)*(1-t)+V(b)*t
def rot(x=0, y=0, z=0):
    """Degrees, applied x, then y, then z. Columns are the rotated axes."""
    a, b, c = np.radians([x, y, z]); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Z@Y@X
def axis_rot(ax, deg):
    x, y, z = nrm(ax); c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); C = 1-c
    return np.array([[c+x*x*C, x*y*C-z*s, x*z*C+y*s], [y*x*C+z*s, c+y*y*C, y*z*C-x*s], [z*x*C-y*s, z*y*C+x*s, c+z*z*C]])
def look(z, y=(0, 1, 0)):
    """Frame whose local z is the given direction and whose local y is as close as possible to the hint."""
    z = nrm(z); y = V(y); x = np.cross(y, z)
    if np.linalg.norm(x) < 1e-4: x = np.cross((1, 0, 0) if abs(z[0]) < .8 else (0, 1, 0), z)
    x = nrm(x); return np.stack([x, np.cross(z, x), z], 1)
def F(x): s = f'{float(x):.5f}'.rstrip('0'); return s+'0' if s.endswith('.') else s
def v3(v): return f'vec3f({F(v[0])},{F(v[1])},{F(v[2])})'
def ln(a): return np.sqrt((a*a).sum(-1))
def _smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25

class Ctx:
    """Collects data rows, volume textures and part functions while a figure is written."""
    def __init__(s): s.data = []; s.bricks = []; s.n = 0; s.fn = []; s.out = []
    def push(s, rows): o = len(s.data); s.data += [tuple(map(float, r)) for r in rows]; return o
    def var(s, pre='q'): s.n += 1; return f'{pre}{s.n}'
    def brick(s, b):
        for i, x in enumerate(s.bricks):
            if x is b: return i
        s.bricks.append(b); return len(s.bricks)-1

class N:
    """Node. lo, hi: box around the surface. w(c, p): WGSL expression, may add statements to c.out."""
    lo = V(-1, -1, -1); hi = V(1, 1, 1)
    def __or__(s, o): return U(0, s, o)
    def __and__(s, o): return I(0, s, o)
    def __sub__(s, o): return C(0, s, o)
    def at(s, t, R=None, k=1.0): return X(s, t, R, k)
    def grow(s, r): return Grow(s, r)
    def shell(s, t): return Shell(s, t)
    def sym(s): return Sym(s)
    def disp(s, code, amp, safe=1.): return Disp(s, code, amp, safe)
    def pts(s): return s.lo, s.hi

class P(N):
    """Primitive from a WGSL template with {p} and a numpy function."""
    def __init__(s, code, lo, hi, f): s.code = code; s.lo = V(lo); s.hi = V(hi); s.f = f
    def w(s, c, p): return s.code.replace('{p}', p)
    def ev(s, x): return s.f(x)

def ball(c, r): c = V(c); return P(f'(length({{p}}-{v3(c)})-{F(r)})', c-r, c+r, lambda x: ln(x-c)-r)
def _rel(c, R):
    if R is None: return f'({{p}}-{v3(c)})'
    R = np.asarray(R); return f'vec3f(dot({{p}}-{v3(c)},{v3(R[:, 0])}),dot({{p}}-{v3(c)},{v3(R[:, 1])}),dot({{p}}-{v3(c)},{v3(R[:, 2])}))'
def _ext(c, R, h): h = V(h); e = h if R is None else np.abs(np.asarray(R))@h; return V(c)-e, V(c)+e
def ell(c, r, R=None):
    c, r = V(c), V(r); lo, hi = _ext(c, R, r)
    def f(x): q = x-c; q = q if R is None else q@R; k0 = ln(q/r); return k0*(k0-1)/np.maximum(ln(q/(r*r)), 1e-5)
    return P(f'ell({_rel(c, R)},{v3(r)})', lo, hi, f)
def box(c, h, r=0, R=None):
    c, h = V(c), V(h); r = min(r, h.min()*.999); lo, hi = _ext(c, R, h)
    def f(x): q = x-c; q = q if R is None else q@R; q = np.abs(q)-(h-r); return ln(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
    return P(f'box({_rel(c, R)},{v3(h)},{F(r)})', lo, hi, f)
def cone(a, b, ra, rb=None):
    a, b = V(a), V(b); rb = ra if rb is None else rb; v = b-a; L = max(v@v, 1e-9)
    def f(x): t = np.clip((x-a)@v/L, 0, 1); return ln(x-a-t[..., None]*v)-(ra+(rb-ra)*t)
    return P(f'cone({{p}},{v3(a)},{v3(b)},{F(ra)},{F(rb)})', np.minimum(a-ra, b-rb), np.maximum(a+ra, b+rb), f)
def cyl(a, b, ra, rb=None, r=.002):
    """Capped cylinder or cone frustum with rounded rims."""
    a, b = V(a), V(b); rb = ra if rb is None else rb; v = b-a; L = np.linalg.norm(v); u = v/L; e = np.sqrt(np.maximum(1-u*u, 0))
    def f(x): q = x-a; t = q@u; X_ = ln(q-t[..., None]*u)-(ra+(rb-ra)*np.clip(t/L, 0, 1))+r; Y = np.abs(t-L/2)-L/2+r; return np.minimum(np.maximum(X_, Y), 0)+np.sqrt(np.maximum(X_, 0)**2+np.maximum(Y, 0)**2)-r
    return P(f'frus({{p}},{v3(a)},{v3(b)},{F(ra)},{F(rb)},{F(r)})', np.minimum(a-e*ra, b-e*rb), np.maximum(a+e*ra, b+e*rb), f)
def torus(c, R_, r, R=None):
    c = V(c); lo, hi = _ext(c, R, (R_+r, R_+r, r))
    def f(x): q = x-c; q = q if R is None else q@R; return np.sqrt((np.sqrt(q[..., 0]**2+q[..., 1]**2)-R_)**2+q[..., 2]**2)-r
    return P(f'torus({_rel(c, R)},{F(R_)},{F(r)})', lo, hi, f)
def plane(c, n):
    """Half space, inside is against n. Use only to cut."""
    c, n = V(c), nrm(n); return P(f'dot({{p}}-{v3(c)},{v3(n)})', V(-9, -9, -9), V(9, 9, 9), lambda x: (x-c)@n)

class Rows(N):
    """Primitive with a table: tube, balls, segs."""
    def __init__(s, kind, pts, k=0): s.kind = kind; s.p = np.array(pts, float); s.k = k; r = s.p[:, 3:4]; s.lo = (s.p[:, :3]-r).min(0); s.hi = (s.p[:, :3]+r).max(0)
    def w(s, c, p): o = c.push(s.p); n = len(s.p); return f'segs({p},{o},{n//2})' if s.kind == 'segs' else f'{s.kind}({p},{o},{n},{F(s.k)})'
    def ev(s, x):
        d = np.full(x.shape[:-1], 1e9)
        if s.kind == 'balls': it = ((q, q) for q in s.p)
        elif s.kind == 'segs': it = zip(s.p[::2], s.p[1::2])
        else: it = zip(s.p[:-1], s.p[1:])
        for a, b in it: e = cone(a[:3], b[:3], a[3], b[3]).ev(x) if a is not b else ln(x-a[:3])-a[3]; d = _smin(d, e, s.k) if s.k else np.minimum(d, e)
        return d
def spline(pts, n=10):
    """Catmull-Rom through points of any dimension, n steps per span."""
    p = np.array(pts, float); p = np.concatenate([[2*p[0]-p[1]], p, [2*p[-1]-p[-2]]]); out = []
    for i in range(1, len(p)-2):
        t = np.arange(n)[:, None]/n; a, b, c, d = p[i-1:i+3]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(out+[p[-2:-1]])
def tube(pts, r, k=0, smooth=0):
    """Tube through points; r one radius, two (start, end) or one per point. smooth: spline steps per span."""
    p = np.array(pts, float); r = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r)); q = np.concatenate([p, r[:, None]], 1)
    if smooth: q = spline(q, smooth)
    q[:, 3] = np.maximum(q[:, 3], 2e-4); return Rows('tube', q, k)
def balls(pts, r, k=0): p = np.array(pts, float); return Rows('balls', np.concatenate([p, np.broadcast_to(np.asarray(r, float).reshape(-1, 1), (len(p), 1))], 1), k)
def segs(pairs, ra, rb=None):
    rb = ra if rb is None else rb; q = []
    for i, (a, b) in enumerate(pairs): q += [(*a, ra[i] if np.ndim(ra) else ra), (*b, rb[i] if np.ndim(rb) else rb)]
    return Rows('segs', q)

def _poly(q, pts):
    p = np.array(pts, float); d = np.full(q.shape[:-1], 1e9); s = np.ones(q.shape[:-1])
    for i in range(len(p)):
        a, b = p[i], p[i-1]; e = b-a; w = q-a; c = w-e*np.clip(w@e/(e@e), 0, 1)[..., None]; d = np.minimum(d, (c*c).sum(-1)); c1, c2, c3 = q[..., 1] >= a[1], q[..., 1] < b[1], e[0]*w[..., 1] > e[1]*w[..., 0]; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s*np.sqrt(d)
def ext(pts, h, bev=0, r=.001, c=(0, 0, 0), R=None):
    """Extruded polygon (local x, y), half thickness h along local z, bev > 0 grinds the rim to a slope."""
    c = V(c); a = np.array(pts, float); lo2, hi2 = a.min(0), a.max(0); m = np.append((lo2+hi2)/2, 0); e = np.append((hi2-lo2)/2, h); lo, hi = _ext(c+(m if R is None else R@m), R, e)
    class E(N):
        def w(s, cx, p): o = cx.push([(*q, 0, 0) for q in a]); return f'ext({_rel(c, R).replace("{p}", p)},{o},{len(a)},{F(h)},{F(bev)},{F(r)})'
        def ev(s, x): q = x-c; q = q if R is None else q@R; A = _poly(q[..., :2], a)+r; B = np.abs(q[..., 2])-h+r; d = np.minimum(np.maximum(A, B), 0)+np.sqrt(np.maximum(A, 0)**2+np.maximum(B, 0)**2)-r; return np.maximum(d, (A+B+bev)*.7071) if bev else d
    n = E(); n.lo, n.hi = lo, hi; return n
def rev(pts, r=.001, c=(0, 0, 0), R=None):
    """Turned body: polygon (radius, z) around local z."""
    c = V(c); a = np.array(pts, float); m = np.maximum(a[:, 0].max(), 0)+r; z0, z1 = a[:, 1].min()-r, a[:, 1].max()+r; mid = V(0, 0, (z0+z1)/2); lo, hi = _ext(c+(mid if R is None else R@mid), R, (m, m, (z1-z0)/2))
    class E(N):
        def w(s, cx, p): o = cx.push([(*q, 0, 0) for q in a]); return f'rev({_rel(c, R).replace("{p}", p)},{o},{len(a)},{F(r)})'
        def ev(s, x): q = x-c; q = q if R is None else q@R; return _poly(np.stack([np.sqrt(q[..., 0]**2+q[..., 1]**2), q[..., 2]], -1), a)-r
    n = E(); n.lo, n.hi = lo, hi; return n
def wall(pts, t):
    """Closed profile for rev() from an open line with thickness t (inside offset)."""
    p = np.array(pts, float); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); return np.concatenate([p, (p+n*t)[::-1]])

class Loft(N):
    """Cloth-like tube from sections (z, cx, cy, rx, ry, fold, turn). th: half thickness (0 = solid). cut > 0 opens it at the front (+y) by that half angle in degrees, cut < 0 at the back."""
    def __init__(s, rows, folds=0, seed=0, th=0, cut=0):
        s.r = [tuple(q)+(0,)*(7-len(q)) for q in rows]; s.a = (folds, seed, th, np.radians(cut)); q = np.array(s.r); m = q[:, 5]+th+.004
        s.lo = V((q[:, 1]-np.maximum(q[:, 3], q[:, 4])-m).min(), (q[:, 2]-np.maximum(q[:, 3], q[:, 4])-m).min(), q[:, 0].min()); s.hi = V((q[:, 1]+np.maximum(q[:, 3], q[:, 4])+m).max(), (q[:, 2]+np.maximum(q[:, 3], q[:, 4])+m).max(), q[:, 0].max())
    def w(s, c, p):
        o = c.push([x for q in s.r for x in ((q[0], q[1], q[2], np.radians(q[6])), (q[3], q[4], q[5], 0))]); return f'loft({p},{o},{len(s.r)},{F(s.a[0])},{F(s.a[1])},{F(s.a[2])},{F(s.a[3])})'
    def ev(s, x):
        q = np.array(s.r); z = x[..., 2]; g = [np.interp(z, q[:, 0], q[:, i]) for i in range(1, 5)]; Q = np.stack([x[..., 0]-g[0], x[..., 1]-g[1]], -1); r = np.stack(g[2:], -1); k0 = ln(Q/r); d = k0*(k0-1)/np.maximum(ln(Q/(r*r)), 1e-4)
        if s.a[2]: d = np.abs(d)-s.a[2]
        return np.maximum(d, np.maximum(q[0, 0]-z, z-q[-1, 0]))
loft = Loft

class Brick(N):
    """Volume with baked distances (float array x, y, z). attr: optional second volume with four channels for the material (gA)."""
    def __init__(s, d, lo, h, attr=None): s.d = np.ascontiguousarray(d.astype(np.float16)); s.o = V(lo); s.h = h; s.sz = (np.array(d.shape)-1)*h; s.lo = s.o+0; s.hi = s.o+s.sz; s.attr = attr; m = np.argwhere(d < h); s.lo, s.hi = (s.o+m.min(0)*h, s.o+m.max(0)*h) if len(m) else (s.lo, s.hi)
    def w(s, c, p):
        i = c.brick(s); h = s.h/2
        if s.attr is not None: c.out.append(f'gA=brka(t{i}a,{p},{v3(s.o-h)},{v3(s.sz+s.h)});')
        return f'brk(t{i},{p},{v3(s.o-h)},{v3(s.sz+s.h)})'
    def ev(s, x):
        from scipy.ndimage import map_coordinates
        if 'd32' not in s.__dict__: s.d32 = s.d.astype(np.float32)
        u = (np.asarray(x)-s.o)/s.h; c = np.clip(u, 0, np.array(s.d.shape)-1.001); d = map_coordinates(s.d32, c.reshape(-1, 3).T, order=1, mode='nearest', prefilter=False).reshape(c.shape[:-1]); e = ln((u-c)*s.h); return np.where(e > 1e-6, np.maximum(d, 0)*.7+e, d)

class Plain(N):
    """Brick without its attribute volume."""
    def __init__(s, n): s.n = n; s.lo, s.hi = n.lo, n.hi
    def w(s, c, p): i = c.brick(s.n); h = s.n.h/2; return f'brk(t{i},{p},{v3(s.n.o-h)},{v3(s.n.sz+s.n.h)})'
    def ev(s, x): return s.n.ev(x)

class U(N):
    """Union, k > 0 blends."""
    def __init__(s, k, *n): s.k = k; s.n = [x for x in n if x is not None]; s.lo = np.min([x.lo for x in s.n], 0)-k*.25; s.hi = np.max([x.hi for x in s.n], 0)+k*.25
    def w(s, c, p):
        v = c.var('d'); c.out.append(f'var {v}={s.n[0].w(c, p)};')
        for x in s.n[1:]: e = x.w(c, p); c.out.append(f'{v}=smin({v},{e},{F(s.k)});' if s.k else f'{v}=min({v},{e});')
        return v
    def ev(s, x):
        d = s.n[0].ev(x)
        for n in s.n[1:]: d = _smin(d, n.ev(x), s.k) if s.k else np.minimum(d, n.ev(x))
        return d
class I(N):
    def __init__(s, k, *n): s.k = k; s.n = n; s.lo = np.max([x.lo for x in n], 0); s.hi = np.min([x.hi for x in n], 0); s.hi = np.maximum(s.hi, s.lo+1e-3)
    def w(s, c, p):
        v = c.var('d'); c.out.append(f'var {v}={s.n[0].w(c, p)};')
        for x in s.n[1:]: e = x.w(c, p); c.out.append(f'{v}=smax({v},{e},{F(s.k)});' if s.k else f'{v}=max({v},{e});')
        return v
    def ev(s, x):
        d = s.n[0].ev(x)
        for n in s.n[1:]: d = -_smin(-d, -n.ev(x), s.k) if s.k else np.maximum(d, n.ev(x))
        return d
class C(N):
    """First minus the others."""
    def __init__(s, k, a, *n): s.k = k; s.a = a; s.n = n; s.lo, s.hi = a.lo, a.hi
    def w(s, c, p):
        v = c.var('d'); c.out.append(f'var {v}={s.a.w(c, p)};')
        for x in s.n: e = x.w(c, p); c.out.append(f'{v}=smax({v},-({e}),{F(s.k)});' if s.k else f'{v}=max({v},-({e}));')
        return v
    def ev(s, x):
        d = s.a.ev(x)
        for n in s.n: d = -_smin(-d, n.ev(x), s.k) if s.k else np.maximum(d, -n.ev(x))
        return d
class Grow(N):
    def __init__(s, n, r): s.n = n; s.r = r; s.lo = n.lo-max(r, 0); s.hi = n.hi+max(r, 0)
    def w(s, c, p): return f'({s.n.w(c, p)}-{F(s.r) if s.r >= 0 else "("+F(s.r)+")"})'
    def ev(s, x): return s.n.ev(x)-s.r
class Shell(N):
    """Skin of half thickness t around the surface."""
    def __init__(s, n, t): s.n = n; s.t = t; s.lo = n.lo-t; s.hi = n.hi+t
    def w(s, c, p): return f'(abs({s.n.w(c, p)})-{F(s.t)})'
    def ev(s, x): return np.abs(s.n.ev(x))-s.t
class Disp(N):
    """Displacement: WGSL expression of p (local position), about -1..1, times amp. safe below 1 shortens the steps of the ray where deep cracks would let it slip through."""
    def __init__(s, n, code, amp, safe=1.): s.n = n; s.code = code; s.amp = amp; s.safe = safe; s.lo = n.lo-abs(amp); s.hi = n.hi+abs(amp)
    def w(s, c, p):
        v = c.var('d'); c.out.append(f'var {v}={s.n.w(c, p)};'); m = abs(s.amp)*1.6+.002; c.out.append(f'if(abs({v})<{F(m*2.5)}){{let p={p};{v}-={F(s.amp)}*({s.code});}}else{{{v}-={F(abs(s.amp))}*sign({v});}}'+(f'{v}*={F(s.safe)};' if s.safe < 1 else '')); return v
    def ev(s, x): return s.n.ev(x)
class Warp(N):
    """Domain warp: WGSL expression for the new position from p. The caller vouches for the box."""
    def __init__(s, n, code, grow=.02): s.n = n; s.code = code; s.lo = n.lo-grow; s.hi = n.hi+grow
    def w(s, c, p): v = c.var(); c.out.append(f'var {v}=vec3f(0);{{let p={p};{v}={s.code};}}'); return s.n.w(c, v)
    def ev(s, x): return s.n.ev(x)
class X(N):
    """Placed copy: rotation R (columns = local axes), then position t, scale k."""
    def __init__(s, n, t=(0, 0, 0), R=None, k=1.0):
        s.n = n; s.t = V(t); s.R = np.eye(3) if R is None else np.asarray(R, float); s.k = k; a, b = n.lo, n.hi; m = (a+b)/2*k; e = np.abs(s.R)@((b-a)/2*k); s.lo = s.t+s.R@m-e; s.hi = s.t+s.R@m+e
    def w(s, c, p):
        v = c.var(); e = _rel(s.t, s.R if not np.allclose(s.R, np.eye(3)) else None).replace('{p}', p); c.out.append(f'let {v}={e}'+(f'/{F(s.k)}' if s.k != 1 else '')+';'); e = s.n.w(c, v); return f'({e})*{F(s.k)}' if s.k != 1 else e
    def ev(s, x): return s.n.ev(((x-s.t)@s.R)/s.k)*s.k
class Sym(N):
    """Mirror across local x = 0; the child describes the +x side."""
    def __init__(s, n): s.n = n; m = max(abs(n.lo[0]), abs(n.hi[0])); s.lo = V(-m, n.lo[1], n.lo[2]); s.hi = V(m, n.hi[1], n.hi[2])
    def w(s, c, p): v = c.var(); c.out.append(f'let {v}=vec3f(abs({p}.x),{p}.yz);'); return s.n.w(c, v)
    def ev(s, x): y = x.copy(); y[..., 0] = np.abs(y[..., 0]); return s.n.ev(y)

def quat(R):
    """Rotation matrix to quaternion (x, y, z, w)."""
    from scipy.spatial.transform import Rotation
    return Rotation.from_matrix(np.asarray(R)).as_quat()
class Inst(N):
    """Many copies of one small node: rows (position, R, scale). The material gets a = (local position, number of the copy 0..1)."""
    def __init__(s, n, items, k=0):
        s.n = n; s.it = [(V(t), np.eye(3) if R is None else np.asarray(R, float), float(q)) for t, R, q in items]; s.k = k; s.rad = float(np.linalg.norm(np.maximum(np.abs(n.lo), np.abs(n.hi)))); lo, hi = [], []
        for t, R, q in s.it: x = X(n, t, R, q); lo.append(x.lo); hi.append(x.hi)
        s.lo, s.hi = np.min(lo, 0)-k*.3, np.max(hi, 0)+k*.3
    def w(s, c, p):
        i = len(c.fn); keep, c.out = c.out, []; e = s.n.w(c, 'p'); c.fn.append(f'fn tm{i}(p:vec3f)->f32{{ {" ".join(c.out)} return {e}; }}'); c.out = keep; o = c.push([x for t, R, q in s.it for x in ((*t, q), quat(R))]); d = c.var('d'); j = c.var('j'); N_ = len(s.it)
        mn = f'{d}=smin({d},e,{F(s.k)});' if s.k else ''
        c.out.append(f'var {d}=INF;var a{j}=vec4f(0);for(var {j}=0;{j}<{N_};{j}++){{let a=D[{o}+2*{j}];let q0={p}-a.xyz;let bd=length(q0)-{F(s.rad)}*a.w;if(bd<{d}){{if(bd>{F(max(.02, s.k*1.2))}){{{d}=bd;}}else{{let b=D[{o}+2*{j}+1];let u=-b.xyz;let q=(q0+2.*cross(u,cross(u,q0)+b.w*q0))/a.w;let e=tm{i}(q)*a.w;if(e<{d}+{F(s.k)}){{if(e<{d}){{a{j}=vec4f(q,(f32({j})+.5)/{F(N_)});}}{mn or d+"=min("+d+",e);"}}}}}}}}}gA=a{j};'); return d
    def ev(s, x):
        d = np.full(x.shape[:-1], 1e9)
        for t, R, q in s.it:
            b = ln(x-t)-s.rad*q; m = b < np.minimum(d, .02); far = (b < d) & ~m; d = np.where(far, b, d)
            if m.any(): d[m] = np.minimum(d[m], s.n.ev(((x[m]-t)@R)/q)*q)
        return d

class Mat:
    """Surface: code sets fields of M (col, rough, metal, f0, emi, sss, ssc, coat, sheen, tl, th, bump) from p, q (local), a, n, nv, v; height is a WGSL expression in metres for bump."""
    def __init__(s, code, height=None, eps=.0006, ior=0, step=None): s.code = code; s.height = height; s.eps = eps; s.ior = ior

class Fig:
    """A figure: list of parts (node, material) plus studio settings."""
    def __init__(s, name, height=1.8, **kw): s.name = name; s.parts = []; s.height = height; s.dens = None; s.volcol = 'return vec3f(0);'; s.sigm = 0; s.vlo = None; s.vhi = None; s.kw = kw; s.step = .85; s.dark = 0; s.extra = ''; s.note = {}
    def add(s, node, mat, frame=None, own=False):
        """frame: (t, R) for local texture coordinates q. own: node already sets them."""
        if node is not None: s.parts.append((node, mat, frame))
        return node
    def fog(s, dens, sigma, lo, hi, glow=None): s.dens = dens; s.sigm = sigma; s.vlo = V(lo); s.vhi = V(hi); s.volcol = glow or s.volcol
    def box(s, skip=None):
        lo = np.min([n.lo for n, m, f in s.parts if m is not skip], 0); hi = np.max([n.hi for n, m, f in s.parts if m is not skip], 0)
        if s.vlo is not None: lo, hi = np.minimum(lo, s.vlo), np.maximum(hi, s.vhi)
        return lo, hi

def write(fig, human=None):
    """WGSL pieces for a figure. human: Mat that marks the scale person."""
    c = Ctx(); mats = []; parts = []; body = []
    def mid(m):
        for i, x in enumerate(mats):
            if x is m: return i+1
        mats.append(m); return len(mats)
    for i, (n, m, fr) in enumerate(fig.parts):
        k = mid(m); c.out = []; c.n = 0; e = n.w(c, 'p'); parts.append(f'fn part{i}(p:vec3f)->f32{{ {" ".join(c.out)} return {e}; }}'); mc, h = (n.lo+n.hi)/2, (n.hi-n.lo)/2+.002; q = 'p' if fr is None else _rel(fr[0], fr[1]).replace('{p}', 'p')
        sel = f'gG=min(gG,b);' if m.ior else 'd=min(d,b);'; best = 'gG' if m.ior else 'd'; hit = 'gG=e;gGm=' if m.ior else 'd=e;gM='; keep = '' if m.ior else ''
        a0 = 'let a0=gA;gA=vec4f(0);'; body.append(f'{{let b=bound(p-{v3(mc)},{v3(h)});if(b<{best}){{if(b>.03){{{sel}}}else{{{a0}let e=part{i}(p);if(e<{best}){{{hit}{k}u;gQ={q};gE={F(m.eps)};}}else{{gA=a0;}}}}}}}}')
    bm = '\n'.join(f'case {i+1}u:{{return {m.height};}}' for i, m in enumerate(mats) if m.height); mm = '\n'.join(f'case {i+1}u:{{{m.code} {"M.bump=1.;" if m.height else ""}{f"M.ior={F(m.ior)};" if m.ior else ""}}}' for i, m in enumerate(mats))
    bind = []; k = 5; text = '\n'.join(c.fn+parts); c.tex = []
    for i, b in enumerate(c.bricks):          # only what the code really reads may be bound
        for n_, a in ((f't{i}', b.d), (f't{i}a', b.attr)):
            if n_+',' in text: bind.append(f'@group(0) @binding({k}) var {n_}:texture_3d<f32>;'); k += 1; c.tex.append(a)
    lo, hi = fig.box(); src = {'BIND': '\n'.join(bind), 'PARTS': '\n'.join([fig.extra]+c.fn+parts), 'MAP': '\n'.join(body), 'BUMP': bm, 'MATER': mm, 'DENS': fig.dens or 'return vec4f(0);', 'VOLCOL': fig.volcol, 'SIGM': F(fig.sigm)}
    const = dict(GLASS='true' if any(m.ior for m in mats) else 'false', HUMAN=f'{mats.index(human)+1}u' if human in mats else '999u', STEP=F(fig.step))
    return src, const, c, (lo-.004, hi+.004)

class Halfcut(N):
    """Half space given by a WGSL expression of p (inside where negative); for cutting with a drawn edge."""
    def __init__(s, code, grad=1.6): s.code = code; s.g = grad; s.lo = V(-9, -9, -9); s.hi = V(9, 9, 9)
    def w(s, c, p): v = c.var('d'); c.out.append(f'var {v}=0.;{{let p={p};{v}=({s.code})/{F(s.g)};}}'); return v
    def ev(s, x): return x[..., 0]+.055
class Rays(N):
    """Tapered rods (a, b, ra, rb); the material reads a.x = 0 at the root to 1 at the tip."""
    def __init__(s, rows): s.r = [(V(a), V(b), float(p), float(q)) for a, b, p, q in rows]; s.lo = np.min([np.minimum(a, b) for a, b, *_ in s.r], 0)-.02; s.hi = np.max([np.maximum(a, b) for a, b, *_ in s.r], 0)+.02
    def w(s, c, p):
        o = c.push([y for a, b, q, r in s.r for y in ((*a, q), (*b, r))]); d, i, t = c.var('d'), c.var('i'), c.var('t'); c.out.append(f'var {d}=INF;var {t}=0.;for(var {i}=0;{i}<{len(s.r)};{i}++){{let a=D[{o}+2*{i}];let b=D[{o}+2*{i}+1];let v=b.xyz-a.xyz;let q={p}-a.xyz;let h=clamp(dot(q,v)/dot(v,v),0.,1.);let e=length(q-v*h)-mix(a.w,b.w,h);if(e<{d}){{{d}=e;{t}=h;}}}}gA=vec4f({t},0.,0.,0.);'); return d
    def ev(s, x):
        d = np.full(x.shape[:-1], 1e9)
        for a, b, p, q in s.r: v = b-a; h = np.clip((x-a)@v/(v@v), 0, 1); d = np.minimum(d, ln(x-a-h[..., None]*v)-(p+(q-p)*h))
        return d
class Boxes(N):
    """Many rounded boxes from data: rows (centre, half sizes, R, radius). a = (local position / half size, number 0..1)."""
    def __init__(s, rows, k=0):
        s.b = [(V(c), V(h), np.eye(3) if R is None else np.asarray(R, float), float(r)) for c, h, R, r in rows]; s.k = k; e = [np.abs(R)@h for c, h, R, r in s.b]; s.lo = np.min([c-x for (c, *_), x in zip(s.b, e)], 0); s.hi = np.max([c+x for (c, *_), x in zip(s.b, e)], 0)
    def w(s, c, p):
        o = c.push([x for q, h, R, r in s.b for x in ((*q, r), quat(R), (*h, np.linalg.norm(h)))]); d, i = c.var('d'), c.var('i'); n = len(s.b)
        c.out.append(f'var {d}=INF;var a{i}=vec4f(0);for(var {i}=0;{i}<{n};{i}++){{let a=D[{o}+3*{i}];let h=D[{o}+3*{i}+2];let q0={p}-a.xyz;let bd=length(q0)-h.w;if(bd<{d}){{let b=D[{o}+3*{i}+1];let u=-b.xyz;let q=q0+2.*cross(u,cross(u,q0)+b.w*q0);let z=abs(q)-(h.xyz-a.w);let e=length(max(z,vec3f(0)))+min(max(z.x,max(z.y,z.z)),0.)-a.w;if(e<{d}){{{d}=e;a{i}=vec4f(q/h.xyz,(f32({i})+.5)/{F(n)});}}}}}}gA=a{i};'); return d
    def ev(s, x):
        d = np.full(x.shape[:-1], 1e9)
        for c, h, R, r in s.b: q = np.abs((x-c)@R)-(h-r); d = np.minimum(d, ln(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r)
        return d
class Tris(N):
    """Folded sheet from flat triangles (a, b, c), half thickness t. a = (side -1/+1, distance to the nearest fold, number 0..1, 0)."""
    def __init__(s, tr, t=.0022): s.t = t; s.tr = np.array(tr, float).reshape(-1, 3, 3); s.lo = s.tr.min((0, 1))-t-.002; s.hi = s.tr.max((0, 1))+t+.002
    def w(s, c, p):
        rows = []
        for q in s.tr: m = q.mean(0); rows += [(*m, np.linalg.norm(q-m, axis=1).max()), (*q[0], 0), (*q[1], 0), (*q[2], 0)]
        o = c.push(rows); d, i = c.var('d'), c.var('i'); n = len(s.tr)
        c.out.append(f'var {d}=INF;var a{i}=vec4f(0);for(var {i}=0;{i}<{n};{i}++){{let m=D[{o}+4*{i}];if(length({p}-m.xyz)-m.w-{F(s.t)}<{d}){{let a=D[{o}+4*{i}+1].xyz;let b=D[{o}+4*{i}+2].xyz;let c=D[{o}+4*{i}+3].xyz;let ba=b-a;let cb=c-b;let ac=a-c;let pa={p}-a;let pb={p}-b;let pc={p}-c;let nn=normalize(cross(ba,ac));let e1=length(pa-ba*clamp(dot(pa,ba)/dot(ba,ba),0.,1.));let e2=length(pb-cb*clamp(dot(pb,cb)/dot(cb,cb),0.,1.));let e3=length(pc-ac*clamp(dot(pc,ac)/dot(ac,ac),0.,1.));let ed=min(e1,min(e2,e3));let ins=sign(dot(cross(ba,nn),pa))+sign(dot(cross(cb,nn),pb))+sign(dot(cross(ac,nn),pc));let h=dot(nn,pa);let e=select(ed,abs(h),abs(ins)>2.5)-{F(s.t)};if(e<{d}){{{d}=e;a{i}=vec4f(sign(h),ed,(f32({i})+.5)/{F(n)},0.);}}}}}}gA=a{i};'); return d
    def ev(s, x):
        d = np.full(x.shape[:-1], 1e9); sh = x.shape[:-1]; X_ = x.reshape(-1, 3); d = d.reshape(-1)
        for a, b, c in s.tr:
            n = np.cross(b-a, a-c); n = n/max(np.linalg.norm(n), 1e-9); g = lambda p, q: ln(X_-p-np.clip((X_-p)@(q-p)/max((q-p)@(q-p), 1e-9), 0, 1)[:, None]*(q-p)); ed = np.minimum(g(a, b), np.minimum(g(b, c), g(c, a))); i = np.sign((X_-a)@np.cross(b-a, n))+np.sign((X_-b)@np.cross(c-b, n))+np.sign((X_-c)@np.cross(a-c, n)); d = np.minimum(d, np.where(np.abs(i) > 2.5, np.abs((X_-a)@n), ed)-s.t)
        return d.reshape(sh)
