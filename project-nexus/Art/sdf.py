"""Signed distance sculpting: smooth organic forms and fitted armour plates with exact normals."""
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification
try: import nx, bpy   # only files that build meshes need Blender, clips and fields do not
except ImportError: nx = bpy = None

def V(*a): return np.array(a, np.float32)
def length(p): return np.sqrt((p*p).sum(-1))
def smin(a, b, k):
    h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
def union(k, *d):
    r = d[0]
    for x in d[1:]: r = smin(r, x, k)
    return r

def sphere(p, c, r): return length(p-V(*c))-r
def ellipsoid(p, c, r, rot=None):
    q = p-V(*c)
    if rot is not None: q = q @ rotm(rot)
    r = V(*r); k0 = length(q/r); k1 = length(q/(r*r)); return k0*(k0-1)/np.maximum(k1, 1e-6)
def rotm(deg):
    """Columns are the rotated axes: q @ R maps world into the rotated frame."""
    a, b, c = np.radians(deg); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return (Z@Y@X).astype(np.float32)
def box(p, c, half, r=0, rot=None):
    q = p-V(*c)
    if rot is not None: q = q @ rotm(rot)
    q = np.abs(q)-(V(*half)-r); return length(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
def cone(p, a, b, ra, rb):
    """Capsule with two radii (linear blend, slightly inexact, fine for sculpting)."""
    a, b = V(*a), V(*b); ab = b-a; t = np.clip(((p-a)@ab)/(ab@ab), 0, 1); return length(p-a-t[..., None]*ab)-(ra+(rb-ra)*t)
def flatcone(p, a, b, ra, rb, flat=(1, 1, 1)):
    f = V(*flat); return cone(p/f, V(*a)/f, V(*b)/f, ra, rb)*float(f.min())
def curve(p, pts, radii, k=0.0):
    r = None
    for i in range(len(pts)-1):
        d = cone(p, pts[i], pts[i+1], radii[i], radii[i+1]); r = d if r is None else (smin(r, d, k) if k else np.minimum(r, d))
    return r
def torus(p, c, R, r, axis=2, sy=1, rot=None):
    q = p-V(*c)
    if rot is not None: q = q @ rotm(rot)
    o = [i for i in range(3) if i != axis]; a, b = q[..., o[0]], q[..., o[1]]/sy; return np.sqrt((np.sqrt(a*a+b*b)-R)**2+q[..., axis]**2)-r
def plane(p, c, n):
    n = V(*n); n = n/np.linalg.norm(n); return (p-V(*c))@n
def cylinder(p, a, b, r, rnd=0):
    a, b = V(*a), V(*b); ab = b-a; L = np.linalg.norm(ab); u = ab/L; q = p-a; t = q@u; d = length(q-t[..., None]*u); x = d-r+rnd; y = np.abs(t-L/2)-L/2+rnd
    return np.minimum(np.maximum(x, y), 0)+np.sqrt(np.maximum(x, 0)**2+np.maximum(y, 0)**2)-rnd
def shell(d, inner, outer, k=.0025): return smax(d-outer, inner-d, k)
def sym(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def noise(p, f, seed=0):
    """Cheap smooth noise from rotated sines, about -1..1."""
    r = np.random.default_rng(seed); s = 0
    for i in range(5):
        d = r.normal(size=3); d /= np.linalg.norm(d); s = s+np.sin((p@d.astype(np.float32))*f*(1+.37*i)+r.uniform(0, 6.28))
    return s/2.6

def grad(f, p, e=6e-4):
    g = np.stack([f(p+V(*(e*(np.arange(3) == i))))-f(p-V(*(e*(np.arange(3) == i)))) for i in range(3)], -1); return g/np.maximum(length(g)[..., None], 1e-9)

def sample(f, lo, hi, h, c=5):
    """Two-level sampling: evaluate only blocks near the surface."""
    lo, hi = np.array(lo, float), np.array(hi, float); n = (np.ceil((hi-lo)/h/c).astype(int))*c+1
    ax = [lo[i]+h*np.arange(n[i]) for i in range(3)]; cx = [a[::c] for a in ax]
    G = np.stack(np.meshgrid(*cx, indexing='ij'), -1).astype(np.float32); D = f(G.reshape(-1, 3)).reshape(G.shape[:3]).astype(np.float32)
    F = np.repeat(np.repeat(np.repeat(D, c, 0), c, 1), c, 2)[:n[0], :n[1], :n[2]]
    near = np.abs(D) < h*c*2.2; near = near[:-1, :-1, :-1] | near[1:, :-1, :-1] | near[:-1, 1:, :-1] | near[:-1, :-1, 1:] | near[1:, 1:, :-1] | near[1:, :-1, 1:] | near[:-1, 1:, 1:] | near[1:, 1:, 1:]
    m = np.repeat(np.repeat(np.repeat(near, c, 0), c, 1), c, 2); M = np.zeros(F.shape, bool); M[:m.shape[0], :m.shape[1], :m.shape[2]] = m; M[1:, 1:, 1:] |= m[:F.shape[0]-1, :F.shape[1]-1, :F.shape[2]-1]
    I = np.argwhere(M); P = (lo+I*h).astype(np.float32); d = np.concatenate([f(P[i:i+400000]) for i in range(0, len(P), 400000)]) if len(P) else np.zeros(0)
    F[M] = d; return F, lo

def mesh(name, f, lo, hi, h=.004, tris=4000, material=None, mirror_x=False, project=True):
    """Polygonise f<0. mirror_x: f describes the +X half only and gets mirrored across x=0 without welding needs (parts away from the centre)."""
    F, o = sample(f, lo, hi, h); assert F.min() < 0 < F.max(), name+' is empty'
    v, t, _, _ = marching_cubes(F, 0, spacing=(h,)*3, gradient_direction='ascent'); v = (v+o).astype(np.float32); t = t.astype(np.int32)
    if tris and len(t) > tris:
        v, t = fast_simplification.simplify(v, t, target_reduction=1-tris/len(t), agg=5); v = v.astype(np.float32)
    n = grad(f, v)
    if project: v = v-n*np.clip(f(v), -h, h)[:, None]; n = grad(f, v)
    fn = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]])
    if (fn*n[t[:, 0]]).sum() < 0: t = t[:, ::-1]
    if mirror_x:
        k = len(v); v = np.concatenate([v, v*V(-1, 1, 1)]); n = np.concatenate([n, n*V(-1, 1, 1)]); t = np.concatenate([t, t[:, ::-1]+k])
    ob = nx.from_arrays(name, v, t, material); a = ob.data.attributes.new('sdf_normal', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', n.astype(np.float32).ravel())
    ob.data.normals_split_custom_set_from_vertices(n.tolist()); return ob

def verts(ob):
    a = np.empty(len(ob.data.vertices)*3, np.float32); ob.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
