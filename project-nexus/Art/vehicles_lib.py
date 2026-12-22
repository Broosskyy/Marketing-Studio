"""Shared modelling kit for the vehicles: smooth key-line lofts, projected cuts and inlays, wheels, lamps, seats.

2D shapes are drawn in a projection. axis 'x': (y, z), side view. axis 'y': (x, z), front view. axis 'z': (x, y), top view.
"""
import nx, bpy, bmesh, math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import Akima1DInterpolator
from scipy.ndimage import gaussian_filter1d

# glass must not darken the cabin in the baked occlusion
_glass = set()
_bake = nx.bake_ao
def _bake_noglass(P, N, occ, rays=32, dist=1.5):
    if _glass:
        c = np.round(occ.reshape(-1, 3, 3).mean(1), 3); keep = np.array([tuple(r) not in _glass for r in c.tolist()])
        occ = occ.reshape(-1, 3, 3)[keep].reshape(-1, 3)
    return _bake(P, N, occ, rays, dist)
nx.bake_ao = _bake_noglass
_tris0 = nx._tris
def _tris_clean(ob):
    """Degenerate slivers have no normal: give them the face normal or straight up."""
    d = _tris0(ob); N = d['N']; bad = ~(np.linalg.norm(N, axis=1) > .5)
    if bad.any():
        t = d['P'].reshape(-1, 3, 3); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); l = np.linalg.norm(n, axis=1, keepdims=True); n = np.where(l > 1e-12, n/np.maximum(l, 1e-12), [[0, 0, 1.]]); N = N.copy(); N[bad] = np.repeat(n, 3, 0)[bad]; d['N'] = N.astype(np.float32)
    return d
nx._tris = _tris_clean

def see_through(ob):
    """Register a glass object so that it is ignored as an occluder."""
    c = np.round(nx._tris(ob)['P'].reshape(-1, 3, 3).mean(1), 3); _glass.update(tuple(r) for r in c.tolist()); return ob

# ---------------------------------------------------------------- curves in 2D

def curve(pts, n=8, closed=False, tension=.5):
    """Catmull-Rom through points of any dimension."""
    P = np.array(pts, float); m = len(P); out = []
    for i in range(m if closed else m-1):
        p1, p2 = P[i], P[(i+1) % m]
        p0 = P[i-1] if closed or i else 2*p1-p2; p3 = P[(i+2) % m] if closed or i < m-2 else 2*p2-p1
        for k in range(n):
            t = k/n; a, b = (p2-p0)*tension, (p3-p1)*tension
            out.append((2*t**3-3*t*t+1)*p1+(t**3-2*t*t+t)*a+(-2*t**3+3*t*t)*p2+(t**3-t*t)*b)
    if not closed: out.append(P[-1])
    return np.array(out)

def rpoly(pts, r=.03, n=5):
    """Polygon with rounded corners. r is a number or one radius per corner."""
    P = np.array(pts, float); m = len(P); out = []; R = [r]*m if not hasattr(r, '__len__') else r
    for i in range(m):
        p, a, b = P[i], P[i-1]-P[i], P[(i+1) % m]-P[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); a, b = a/la, b/lb
        ang = math.acos(np.clip(a@b, -1, 1)); d = min(R[i]/max(math.tan(ang/2), 1e-3), la*.48, lb*.48)
        if R[i] <= 0 or ang > 3.1: out.append(p); continue
        s, e = p+a*d, p+b*d
        for k in range(n+1): t = k/n; out.append((1-t)**2*s+2*t*(1-t)*p+t*t*e)
    return np.array(out)

def area(p): p = np.asarray(p); q = np.roll(p, -1, 0); return .5*np.sum(p[:, 0]*q[:, 1]-q[:, 0]*p[:, 1])

def grow(p, d, closed=True):
    """Offset a polyline sideways. Closed polygons grow outwards for positive d."""
    p = np.asarray(p, float); a = np.roll(p, 1, 0); b = np.roll(p, -1, 0)
    if not closed: a[0], b[-1] = 2*p[0]-p[1], 2*p[-1]-p[-2]
    e1, e2 = p-a, b-p; e1 /= np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-9); e2 /= np.maximum(np.linalg.norm(e2, axis=1, keepdims=True), 1e-9)
    n = np.stack([e1[:, 1]+e2[:, 1], -e1[:, 0]-e2[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    c = np.clip((n*np.stack([e1[:, 1], -e1[:, 0]], 1)).sum(1, keepdims=True), .5, 1); s = -1 if closed and area(p) < 0 else 1
    d = np.asarray(d, float); d = d[:, None] if d.ndim else d
    return p+n/c*d*s

def flip(p):
    """Mirror a 2D shape in its first coordinate."""
    return [(-a, b) for a, b in p]

def to3(p, axis, h):
    p = np.asarray(p, float); k = np.full(len(p), h) if np.ndim(h) == 0 else np.asarray(h)
    return np.stack({'x': (k, p[:, 0], p[:, 1]), 'y': (p[:, 0], k, p[:, 1]), 'z': (p[:, 0], p[:, 1], k)}[axis], 1)

def _fix(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob

def prism(poly, axis, lo, hi, mat='_cut'):
    n = len(poly); v = np.concatenate([to3(poly, axis, lo), to3(poly, axis, hi)])
    f = [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    return _fix(nx.from_arrays('prism', v, f, mat, smooth=False))

def strip(path, axis, w, lo, hi, mat='_cut', closed=False):
    """Prism over a line of width w (number or one width per point)."""
    p = np.asarray(path, float); w = np.asarray(w, float)/2; a, b = grow(p, w, closed), grow(p, -w, closed); n = len(p)
    v = np.concatenate([to3(a, axis, lo), to3(b, axis, lo), to3(b, axis, hi), to3(a, axis, hi)]); f = []
    for i in range(n if closed else n-1):
        j = (i+1) % n
        for k in range(4): q = (k+1) % 4; f.append((k*n+i, k*n+j, q*n+j, q*n+i))
    if not closed: f += [(0, n, 2*n, 3*n), (n-1, 4*n-1, 3*n-1, 2*n-1)]
    return _fix(nx.from_arrays('strip', v, f, mat, smooth=False))

# ---------------------------------------------------------------- lofted skins

class Skin:
    """Symmetric body from key lines. lines: [(xs, zs, crease)] from bottom centre to top centre, sampled at control stations ys."""
    def __init__(self, ys, lines, at, per=4, smooth=.05, tail=None, nose=None, deform=None):
        D = np.linspace(ys[0], ys[-1], 600); sg = smooth/(D[1]-D[0]); X, Z = [], []
        for xs, zs, *c in lines:
            for src, dst in ((xs, X), (zs, Z)):
                src = np.full(len(ys), src, float) if np.ndim(src) == 0 else np.asarray(src, float)
                v = Akima1DInterpolator(ys, src, method='makima')(D); g = gaussian_filter1d(np.concatenate([2*v[0]-v[200:0:-1], v, 2*v[-1]-v[-2:-202:-1]]), sg)[200:-200]; dst.append(np.interp(at, D, g))
        X, Z = np.array(X).T, np.array(Z).T; cr = [l[2] if len(l) > 2 else 0 for l in lines]; K = len(lines); rings = []
        per = [per]*(K-1) if np.ndim(per) == 0 else per
        for i, y in enumerate(at):
            p = np.stack([X[i], Z[i]], 1); g = np.concatenate([[[-p[1, 0], p[1, 1]]], p, [[-p[-2, 0], p[-2, 1]]]]); half = []
            for k in range(K-1):
                a, b, c, d = g[k], g[k+1], g[k+2], g[k+3]; L = np.linalg.norm(c-b); e = c-b
                la, lc = np.linalg.norm(b-a), np.linalg.norm(d-c)
                t0 = ((c-b)/max(L, 1e-6)*la+(b-a)/max(la, 1e-6)*L)/max(la+L, 1e-6)*L; t1 = ((d-c)/max(lc, 1e-6)*L+(c-b)/max(L, 1e-6)*lc)/max(lc+L, 1e-6)*L
                t0 = t0*(1-cr[k])+e*cr[k]; t1 = t1*(1-cr[k+1])+e*cr[k+1]
                for q in range(per[k]):
                    t = q/per[k]; half.append((2*t**3-3*t*t+1)*b+(t**3-2*t*t+t)*t0+(-2*t**3+3*t*t)*c+(t**3-t*t)*t1)
            half.append(p[-1]); half = np.array(half); rings.append(np.concatenate([np.c_[half[:, 0], np.full(len(half), y), half[:, 1]], np.c_[-half[-2:0:-1, 0], np.full(len(half)-2, y), half[-2:0:-1, 1]]]))
        def shrink(r, spec, s):
            zc = (r[:, 2].min()+r[:, 2].max())/2; o = []
            for f, d in spec: q = r.copy(); q[:, 0] *= f; q[:, 2] = zc+(q[:, 2]-zc)*f; q[:, 1] += d*s; o.append(q)
            return o
        if tail: rings = shrink(rings[0], tail, -1)[::-1]+rings
        if nose: rings = rings+shrink(rings[-1], nose, 1)
        self.G = np.array(rings)
        if deform: s = self.G.shape; self.G = deform(self.G.reshape(-1, 3).copy()).reshape(s)
        self.base = None; self.base = self.solid('_ref_base'); self.base.hide_render = True; self._bvh()
    @classmethod
    def grid(cls, G):
        """Skin from an array of closed rings [n, k, 3]."""
        s = cls.__new__(cls); s.G = np.asarray(G, float); s.base = None; s.base = s.solid('_ref_base'); s.base.hide_render = True; s._bvh(); return s
    @classmethod
    def blob(cls, st, axis='z', n=24, per=3, round=(0, 0), deform=None):
        """Superellipse sections along an axis: (pos, half_a, half_b, power, off_a, off_b). round: (start, end) dome heights."""
        S = curve([(list(q)+[0]*6)[:6] if len(q) > 3 else (*q, 2.2, 0, 0) for q in st], per); L = []
        def ring(q, a, b, p, oa, ob, f=1): return to3([(x+oa, y+ob) for x, y in ell(a*f, b*f, n, p)], axis, q)
        if round[0]: L += [ring(S[0][0]-round[0]*(math.cos(t)), *S[0][1:], f=math.sin(t)) for t in np.radians([10, 28, 48, 68])]
        L += [ring(*q) for q in S]
        if round[1]: L += [ring(S[-1][0]+round[1]*(math.cos(t)), *S[-1][1:], f=math.sin(t)) for t in np.radians([68, 48, 28, 10])]
        G = np.array(L)
        if deform: G = deform(G.reshape(-1, 3)).reshape(G.shape)
        return cls.grid(G)
    def _bvh(self):
        self.tree = BVHTree.FromObject(self.base, bpy.context.evaluated_depsgraph_get())
    def solid(self, name='skin', mat='car_paint', lift=0, shift=(0, 0, 0)):
        """Closed triangulated solid, moved along its normals by lift and translated by shift."""
        G = self.G; nu, nv = G.shape[:2]; v = G.reshape(-1, 3)
        if lift:
            me = self.base.data; n = np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); v = v+n[:len(v)]*lift
        if self.base is None:
            a = np.concatenate([v, [G[0].mean(0), G[-1].mean(0)]])
        else: a = np.concatenate([v, [v[:nv].mean(0), v[-nv:].mean(0)]])
        c0, c1 = len(v), len(v)+1; f = []
        for i in range(nu-1):
            for j in range(nv):
                k = (j+1) % nv; q = (i*nv+j, i*nv+k, (i+1)*nv+k, (i+1)*nv+j); m = j < nv//2
                f += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if m else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
        for j in range(nv): k = (j+1) % nv; f += [(c0, k, j), (c1, (nu-1)*nv+j, (nu-1)*nv+k)]
        ob = _fix(nx.from_arrays(name, a+np.array(shift), f, mat)); return nx.sharp(ob, 46)
    def hit(self, o, d):
        """First surface point along a ray."""
        p = self.tree.ray_cast(Vector(o), Vector(d).normalized()); return p[0], p[1]
    def side(self, y, z, s=1): return self.hit((s*4, y, z), (-s, 0, 0))
    def top(self, x, y): return self.hit((x, y, 9), (0, 0, -1))
    def front(self, x, z): return self.hit((x, 9, z), (0, -1, 0))
    def rear(self, x, z): return self.hit((x, -9, z), (0, 1, 0))

AX = {'+x': ('x', (1, 0, 0)), '-x': ('x', (-1, 0, 0)), '+y': ('y', (0, 1, 0)), '-y': ('y', (0, -1, 0)), '+z': ('z', (0, 0, 1)), '-z': ('z', (0, 0, -1))}
FAR = 14

def dup(ob, name=None):
    o = nx._link(ob.data.copy(), name or ob.name); return o

def _box(me):
    c = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); return (c.min(0), c.max(0)) if len(c) else (np.zeros(3), np.zeros(3))

def csg(a, b, op='DIFFERENCE', keep=False, solver='EXACT'):
    """Boolean with a plausibility check: a cut may never make the part bigger. Falls back to another solver, then to a nudged cutter."""
    src = a.data.copy(); lo, hi = _box(src); ok = False
    for attempt, sv in enumerate((solver, 'MANIFOLD', 'EXACT', 'EXACT', 'MANIFOLD')):
        if attempt: a.data = src.copy()
        if attempt > 1: b.data.transform(Matrix.Translation((7e-4*attempt, -5e-4*attempt, 6e-4*attempt)))
        m = a.modifiers.new('b', 'BOOLEAN'); m.object = b; m.operation = op; m.solver = sv
        if hasattr(m, 'material_mode'): m.material_mode = 'TRANSFER'
        nx.apply(a); l, h = _box(a.data); n = len(a.data.polygons)
        ok = n > 0 and (op == 'UNION' or bool((l > lo-1e-3).all() and (h < hi+1e-3).all()))
        if ok or op == 'UNION' or len(src.vertices) == 0: break
    if not ok and op == 'DIFFERENCE': print('cut failed', a.name, b.name); a.data = src.copy()
    if not keep: bpy.data.objects.remove(b)
    return a

def span(side, near=0):
    s = sum(AX[side][1]); return (near, FAR) if s > 0 else (-FAR, -near)

def shallow(cutter, solid, side, depth):
    """Limit a cutter to `depth` below the surface of `solid`, measured along the projection."""
    d = AX[side][1]; s = nx.paint(dup(solid), cutter.data.materials[0].name if cutter.data.materials else '_cut'); s.data.transform(Matrix.Translation([-c*depth for c in d])); return csg(cutter, s)

def groove(target, solid, path, side, w=.006, depth=.012, closed=True, mat='car_trim', near=0):
    """Panel gap along a projected path."""
    c = strip(path, AX[side][0], w, *span(side, near), mat, closed); return csg(target, shallow(c, solid, side, depth))

def recess(target, solid, poly, side, depth=.05, mat='car_trim', near=0):
    c = prism(poly, AX[side][0], *span(side, near), mat); return csg(target, shallow(c, solid, side, depth))

def through(target, poly, side, near=0, mat='car_trim', lo=None, hi=None):
    a, b = span(side, near); return csg(target, prism(poly, AX[side][0], a if lo is None else lo, b if hi is None else hi, mat))

def normals_from(ob, refs, tol=6e-4, cos=.5, any_dist=False):
    """Give faces that lie on a reference skin the smooth normals of that skin. Everything else stays split by angle."""
    refs = refs if isinstance(refs, (list, tuple)) else [refs]; nx.sharp(ob, 46); me = ob.data; R = []
    for r in refs:
        d = nx._tris(r); t = d['P'].reshape(-1, 3, 3); V = [Vector(p) for p in d['P']]; F = np.arange(len(V)).reshape(-1, 3).tolist()
        R.append((BVHTree.FromPolygons(V, F), d['P'].reshape(-1, 3, 3), d['N'].reshape(-1, 3, 3)))
    N = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); co = [v.co for v in me.vertices]; n_hit = 0
    for p in me.polygons:
        best = None
        for tree, T, TN in R:
            hc = tree.find_nearest(p.center, .05 if not any_dist else 9)
            if hc[0] is None or hc[1].dot(p.normal) < cos: continue
            hs = [tree.find_nearest(co[v], .05 if not any_dist else 9) for v in p.vertices]; e = max(h[3] if h[3] is not None else 9 for h in hs)
            if (any_dist or e < tol) and (best is None or e < best[0]): best = (e, hs, hc, T, TN)
        if not best: continue
        n_hit += 1; e, hs, hc, T, TN = best; cn = np.array(p.normal)
        for l, h in zip(p.loop_indices, hs):
            t = T[h[2]]; a, b, c = t; v0, v1, v2 = b-a, c-a, np.array(h[0])-a; d00, d01, d11, d20, d21 = v0@v0, v0@v1, v1@v1, v2@v0, v2@v1; dn = d00*d11-d01*d01
            if abs(dn) < 1e-16: n = TN[h[2]].mean(0)
            else: q = (d11*d20-d01*d21)/dn; w = (d00*d21-d01*d20)/dn; n = TN[h[2]][0]*(1-q-w)+TN[h[2]][1]*q+TN[h[2]][2]*w
            if n@cn > .35: N[l] = n/max(np.linalg.norm(n), 1e-9)
    me.normals_split_custom_set(N.tolist()); return ob

def drop_mat(ob, name='_cut'):
    """Delete the faces that carry a material, and the slot."""
    me = ob.data; ids = [i for i, m in enumerate(me.materials) if m and m.name == name]
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ids], context='FACES'); bm.to_mesh(me); bm.free()
    for i in sorted(ids, reverse=True): me.materials.pop(index=i)
    return ob

def skirt(ob, depth, direction=None):
    """Give an open patch a folded edge that goes inwards."""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); nm = {v: v.normal.copy() for v in bm.verts}; ed = [e for e in bm.edges if e.is_boundary]
    src = {v for e in ed for v in e.verts}; r = bmesh.ops.extrude_edge_only(bm, edges=ed); new = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in new:
        o = min((e.other_vert(v) for e in v.link_edges if e.other_vert(v) in src), key=lambda u: (u.co-v.co).length)
        v.co += (Vector(direction) if direction else -nm[o])*depth
    for f in r['geom']:
        if isinstance(f, bmesh.types.BMFace): f.smooth = True
    bm.to_mesh(me); bm.free(); return ob

def patch(skin, cutter, mat, lift=0, depth=0, mask=None, name='patch', solid=None, normals=True):
    """Piece of the skin inside a cutter, lifted by `lift`, with a folded edge of `depth`."""
    s = solid or skin.solid('p', mat, lift); ref = dup(s) if normals else None; nx.paint(s, mat); csg(s, cutter, 'INTERSECT'); drop_mat(s); s.name = name
    if len(s.data.polygons) == 0: print('empty patch', name)
    if depth: skirt(s, depth)
    if normals: normals_from(s, ref); bpy.data.objects.remove(ref)
    if mask is not None: nx.mask(s, mask)
    return s

def inlay(skin, path, side, w, mat='brass', lift=.0025, depth=.008, closed=False, mask=1, near=0, name='inlay'):
    return patch(skin, strip(path, AX[side][0], w, *span(side, near), '_cut', closed), mat, lift, depth, mask, name)

def panel(skin, poly, side, mat, lift=0, depth=0, mask=None, near=0, name='panel', limit=None):
    c = prism(poly, AX[side][0], *span(side, near), '_cut')
    return patch(skin, c, mat, lift, depth, mask, name)

def clean_refs():
    for o in list(bpy.data.objects):
        if o.name.startswith('_ref'): bpy.data.objects.remove(o)

def lod(ob, ratio, name=None, normals=True, ref=None, cos=.5, keep_cuts=False):
    """Decimated copy with the normals of the original."""
    o = dup(ob, name or ob.name+'_lod1')
    if o.data.has_custom_normals:
        bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_symmetry = False
    if keep_cuts:   # only thin out the clean skin, never the edges of cuts
        cnt = np.bincount([p.material_index for p in o.data.polygons]); main = int(cnt.argmax()); bad = {v for p in o.data.polygons if p.material_index != main for v in p.vertices}
        g = o.vertex_groups.new(name='free'); g.add([i for i in range(len(o.data.vertices)) if i not in bad], 1, 'REPLACE'); m.vertex_group = 'free'
    nx.apply(o); nx.sharp(o, 40)
    if normals: normals_from(o, ref or ob, any_dist=True, cos=cos)
    return o

def drop_small(ob, size):
    """Remove loose parts whose bounding box diagonal is below size. For LODs."""
    bm = bmesh.new(); bm.from_mesh(ob.data); seen = set(); kill = []
    for v in bm.verts:
        if v in seen: continue
        st, comp = [v], []; seen.add(v)
        while st:
            a = st.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        c = np.array([x.co for x in comp])
        if np.linalg.norm(c.max(0)-c.min(0)) < size: kill += comp
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(ob.data); bm.free(); return ob

def count(ob): ob.data.calc_loop_triangles(); return len(ob.data.loop_triangles)

def turn(ob, m, about=(0, 0, 0)):
    """Rotate about a point with a mathutils matrix or euler degrees."""
    R = m if isinstance(m, Matrix) else nx.euler(m); ob.data.transform(Matrix.Translation(about) @ R.to_4x4() @ Matrix.Translation([-c for c in about])); return ob

def ring(ob, n, axis='z', about=(0, 0, 0), start=0, name='ring'):
    """Radial array, joined."""
    out = []
    for i in range(n): o = dup(ob); turn(o, Matrix.Rotation(math.radians(start+360*i/n), 4, axis.upper()), about); out.append(o)
    bpy.data.objects.remove(ob); return nx.join(out, name)

def bolts(points, r, h, axis='z', mat='brass', n=6):
    return nx.join([nx.cyl(r, h, n, mat, axis, p) for p in points], 'bolts')

# ---------------------------------------------------------------- parts shared by several vehicles

def loops(L, mat=None, cap=True, angle=35, name='loops', closed=False):
    """Skin a list of closed 3D loops with equal point counts."""
    k = len(L[0]); v = np.concatenate([np.asarray(l, float) for l in L]); m = len(L); f = []
    for i in range(m if closed else m-1):
        for j in range(k): f.append((i*k+j, i*k+(j+1) % k, ((i+1) % m)*k+(j+1) % k, ((i+1) % m)*k+j))
    if cap and not closed: f += [tuple(range(k))[::-1], tuple(range((m-1)*k, m*k))]
    return nx.sharp(_fix(nx.from_arrays(name, v, f, mat)), angle)

def ell(a, b, n=16, p=2.0, start=0):
    """Superellipse, p=2 round, p=4 boxy."""
    o = []
    for i in range(n): t = start+2*math.pi*i/n; c, s = math.cos(t), math.sin(t); o.append((a*math.copysign(abs(c)**(2/p), c), b*math.copysign(abs(s)**(2/p), s)))
    return o

def pod(stations, mat, axis='y', n=20, p=2.2, angle=35, name='pod', cap=True):
    """Rounded body of revolution-like sections: stations = [(pos, half_a, half_b, off_a, off_b)] along an axis."""
    L = []
    for q, a, b, *o in stations:
        oa, ob_ = (o+[0, 0])[:2] if o else (0, 0); L.append(to3([(x+oa, y+ob_) for x, y in ell(a, b, n, p)], axis, q))
    return loops(L, mat, cap, angle, name)

def wheel(r, w, side, rim=.72, spokes=9, style='feather', seg=38, face='rim', accent='brass', tread=30, disc='steel', line=True, tyre='tire', hub='brass', blocks=True):
    """Wheel around the X axis at the origin. side: +1 outer face towards +X. Returns the spinning mesh."""
    R = r*rim; h = w/2; b = min(.028, h*.3); o = []
    def L(profile, m, name='l', a=30, sg=None): return nx.lathe(profile, sg or seg, m, 'x', name=name, smooth_angle=a)
    g = .007 if r < .6 else r*.02; T = [(R-.004, -h*.80), (R+.006, -h*.86), (R+(r-R)*.45, -h*1.02), (r-b*.9, -h*.98), (r-.004, -h+b*1.1)]
    if tread:
        for c in (-.42, 0, .42): T += [(r, h*(c-.09)), (r-g, h*c), (r, h*(c+.09))]
    T += [(r-.004, h-b*1.1), (r-b*.9, h*.98), (R+(r-R)*.45, h*1.02), (R+.006, h*.86), (R-.004, h*.80)]
    o.append(L(T, tyre, a=28))
    if tread and blocks:
        t = nx.box((h*.40, 2*math.pi*r/tread*.74, .012), (0, 0, 0), tyre, rot=(0, 0, 14)); bl = []
        for i in range(tread):
            for s in (-1, 1): q = dup(t); q.data.transform(Matrix.Rotation(2*math.pi*(i+(.5 if s > 0 else 0))/tread, 4, 'X') @ Matrix.Translation((s*h*.70, 0, r-.0068)) @ nx.euler((0, s*6, s*14))); bl.append(q)
        bpy.data.objects.remove(t); o.append(nx.join(bl, 'tread'))
    o.append(L([(R-.004, -h*.84), (R+.012, -h*.86), (R-.020, -h*.68), (R-.020, h*.62), (R+.004, h*.80), (R+.014, h*.88), (R+.004, h*.93), (R-.008, h*.86), (R-.032, h*.56), (R-.036, -h*.68), (R-.004, -h*.84)], face, a=25))
    if line: o.append(nx.mask(L([(R+.024, h*.955), (R+.027, h*1.0), (R+.033, h*1.0), (R+.036, h*.96)], accent), 1))
    xf = h*.60; rh = R*.20; sp = []
    if style == 'feather':
        for i in range(spokes):
            a0 = 2*math.pi*i/spokes; L2 = []
            for k in range(6):
                u = k/5; rr = rh*.8+(R-.026-rh*.8)*u; a = a0+.46*u**1.4; ww = (.020+.030*math.sin(math.pi*min(1, u*1.05)**.8)+.006*u)*r/.35; th = .012*r/.35; x = xf-.020*(1-u)**2-.030*u*(1-u)*2+.008*u; tw = .32*(1-u)
                er, et = np.array([0, math.cos(a), math.sin(a)]), np.array([0, -math.sin(a), math.cos(a)]); c = er*rr+np.array([x, 0, 0]); ex = np.array([1, 0, 0])
                et2, ex2 = et*math.cos(tw)-ex*math.sin(tw), ex*math.cos(tw)+et*math.sin(tw)
                L2.append([c+et2*p*ww+ex2*q*th for p, q in ((-1, -.3), (-.92, .35), (-.15, 1), (.15, 1), (.92, .35), (1, -.3), (.5, -1.2), (-.5, -1.2))])
            sp.append(loops(L2, face, angle=30))
    elif style == 'star':
        for i in range(spokes):
            q = nx.sweep([(xf-.012, 0, rh*.6), (xf-.004, 0, R*.55), (xf+.004, 0, R-.02)], [(-.024*r/.35, -.012), (-.016*r/.35, .010), (.016*r/.35, .010), (.024*r/.35, -.012)], face, up=(1, 0, 0), scale=[1.15, .8, 1.25]); turn(q, Matrix.Rotation(2*math.pi*i/spokes, 4, 'X')); sp.append(q)
    elif style == 'dish':
        o.append(L([(R-.03, h*.55), (R*.86, h*.62), (R*.72, h*.50), (R*.40, h*.42), (rh, h*.62)], face, a=20))
        q = nx.cyl(R*.075, .012, 10, 'car_trim', 'x', (h*.555, 0, R*.60)); sp.append(ring(q, spokes, 'x'))
    if style != 'dish': o.append(L([(R-.036, -h*.10), (R*.92, -h*.12), (R*.55, -h*.20), (0, -h*.2)], 'steel_dark'))
    o += sp
    o.append(L([(0, xf-.05), (rh*1.2, xf-.05), (rh*1.25, xf-.012), (rh*1.1, xf), (rh*.95, xf+.004)], 'steel_dark', a=30, sg=max(16, seg//2)))
    o.append(L([(rh*1.02, xf-.004), (rh*.98, xf+.010), (rh*.72, xf+.016), (rh*.66, xf+.028), (rh*.30, xf+.036), (0, xf+.037)], hub, a=30, sg=max(16, seg//2)))
    if style != 'dish':
        o.append(ring(nx.cyl(.0075*r/.35, .014, 6, accent, 'x', (xf, 0, rh*1.12)), 5, 'x', start=20))
        if disc: o.append(L([(R*.30, h*.12), (R*.40, h*.20), (R*.42, h*.10), (R*.81, h*.08), (R*.81, -h*.13), (R*.3, -h*.15)], disc, a=30))
    ob = nx.join(o, 'wheel')
    if side < 0: ob.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
    return ob

def caliper(r, w, side, rim=.72, mat='brass', angle=35, trail=1):
    """Brake caliper hugging the disc. Does not spin."""
    R = r*rim; h = w/2; o = []; L = []
    for k in range(9):
        a = math.radians(angle+(k-4)*9.5); f = math.sin(math.pi*(k+.6)/9.2)**.35; ri, ra = R*.60, R*(.60+.335*f)
        L.append([(x, math.cos(a)*q, math.sin(a)*q) for x, q in ((-h*.34, ri), (-h*.34, ra), (-h*.22, ra+.004), (h*.24, ra+.004), (h*.34, ra), (h*.34, ri))])
    o.append(loops(L, mat, angle=50))
    for d in (-16, 0, 16): a = math.radians(angle+d); o.append(nx.cyl(R*.075, h*.76, 10, 'steel_dark', 'x', (0, math.cos(a)*R*.77, math.sin(a)*R*.77)))
    o.append(nx.pipe([(-h*.3, math.cos(math.radians(angle-30))*R*.7, math.sin(math.radians(angle-30))*R*.7), (-h*.8, 0, R*.62), (-h*1.4, 0, R*.7)], .006, 'rubber', 6))
    o.append(nx.cyl(R*.17, h*1.0, 14, 'steel_dark', 'x', (-h*.75, 0, 0), bev=.006))
    ob = nx.join(o, 'caliper')
    if side < 0: ob.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
    return ob

def seat(main='leather', shell='car_trim', piping='brass', w=.24, detail=1):
    """Bucket seat, hip point near the origin, faces +Y, floor at about z=-.16."""
    st = [((0, .27, -.015), .84, .045), ((0, .25, .012), .92, .062), ((0, .10, .0), .98, .066), ((0, -.08, -.018), 1, .068), ((0, -.20, .015), 1, .070), ((0, -.265, .13), 1, .066), ((0, -.30, .28), 1.0, .062), ((0, -.335, .43), .94, .055), ((0, -.36, .55), .74, .048), ((0, -.375, .63), .50, .046), ((0, -.385, .72), .46, .044), ((0, -.39, .765), .36, .026)]
    bol = [.2, .55, .9, 1, 1, 1, 1.05, .9, .5, .25, .2, .1]; P = curve([s[0] for s in st], 2); W = curve([[s[1], s[2], b] for s, b in zip(st, bol)], 2); L, LS = [], []
    for i, p in enumerate(P):
        t = P[min(i+1, len(P)-1)]-P[max(i-1, 0)]; t /= np.linalg.norm(t); side = np.array([1, 0, 0]); up = np.cross(t, side); a, th, b = W[i]; a *= w
        S = [(-1, -.9), (-1.04, .2), (-1.0, .9+b*.75), (-.86, 1+b*.85), (-.70, .85+b*.45), (-.58, .62), (-.3, .52), (0, .50), (.3, .52), (.58, .62), (.70, .85+b*.45), (.86, 1+b*.85), (1.0, .9+b*.75), (1.04, .2), (1, -.9), (.5, -1), (-.5, -1)]
        L.append([p+side*x*a+up*z*th for x, z in S]); LS.append([p+side*x*a*1.05+up*(z*th-.012) for x, z in ((-1, -1.0), (-1.06, .1), (-1.03, .75+b*.45), (-.98, .1), (-.9, -.8), (.9, -.8), (.98, .1), (1.03, .75+b*.45), (1.06, .1), (1, -1.0), (.6, -1.25), (-.6, -1.25))])
    o = [loops(L, main, angle=60), loops(LS[2:-8], shell, angle=40)]
    for s in (-1, 1): o.append(nx.pipe([np.array(l[3 if s < 0 else 11])+(0, 0, .001) for l in L[1:-7]], .0045, piping, 5))
    for i in (5, 7, 10, 12, 14): p = L[i]; o.append(nx.pipe([p[k] for k in (5, 6, 7, 8, 9)], .0035, 'leather_dark', 4))
    o += [nx.box((.05, .46, .03), (s*.15, 0, -.13), 'steel_dark', .006, 1) for s in (-1, 1)]+[nx.box((.36, .30, .07), (0, -.02, -.09), shell, .015, 1)]
    return nx.join(o, 'seat')

def steering_wheel(r=.165, mat='leather_dark', metal='brass'):
    """Rim in the XZ plane, facing -Y (the driver), hub at the origin."""
    n = 32; path = [(r*math.cos(2*math.pi*i/n), 0, r*(.96 if math.sin(2*math.pi*i/n) > -.75 else .90)*math.sin(2*math.pi*i/n)) for i in range(n)]
    o = [nx.sweep(path, ell(.0135, .0165, 8), mat, closed=True, up=(0, 1, 0), smooth_angle=60)]
    for a in (-8, 188, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); o.append(nx.sweep([(c*.03, .018, s*.03), (c*r*.55, .012, s*r*.55), (c*r*.97, 0, s*r*.93)], [(-.017, -.004), (-.013, .004), (.013, .004), (.017, -.004)], metal, up=(0, -1, 0), scale=[1.3, .85, 1.1]))
    o += [nx.lathe([(0, -.012), (.030, -.010), (.044, 0), (.046, .02), (.03, .04), (0, .04)], 20, 'car_trim', 'y'), nx.mask(nx.lathe([(.022, -.0125), (.026, -.0155), (.031, -.0125)], 20, metal, 'y'), 1), nx.cyl(.022, .22, 12, 'steel_dark', 'y', (0, .13, 0))]
    return nx.join(o, 'steering')

def lamp(r, at, axis='y', s=1, glow='headlight', body='car_trim', bez='brass', depth=None):
    """Round projector: reflector bowl, ribs, emissive core, metal bezel. s: facing direction along the axis."""
    d = depth or r*.9; at = np.array(at, float); k = {'x': 0, 'y': 1, 'z': 2}[axis]
    o = [nx.lathe([(r*1.02, -d), (r*1.06, 0), (r*.98, r*.10), (r*.86, -r*.12)], 18, bez, axis), nx.lathe([(r*.86, -r*.10), (r*.74, -d*.55), (r*.42, -d*.85), (0, -d*.9)], 18, 'rim', axis),
         nx.lathe([(r*.46, -d*.88), (r*.48, -d*.42), (r*.40, -d*.30), (r*.22, -d*.20), (0, -d*.17)], 14, glow, axis), nx.lathe([(r*.50, -d*.86), (r*.55, -d*.40), (r*.47, -d*.38)], 14, body, axis)]
    ob = nx.join(o, 'lamp')
    if s < 0: ob.data.transform(Matrix.Rotation(math.pi, 4, 'X' if axis != 'x' else 'Z'))
    ob.data.transform(Matrix.Translation(at)); return ob

def frame(ob, y, z=(0, 0, 1)):
    """Orient a part modelled along +Y / +Z to a direction."""
    y = Vector(y).normalized(); x = y.cross(Vector(z)).normalized(); z = x.cross(y); return Matrix((x, y, z)).transposed().to_4x4()

def place(ob, at, y=None, z=(0, 0, 1)):
    ob.data.transform(Matrix.Translation(at) @ (frame(ob, y, z) if y is not None else Matrix())); return ob

def slim(ob, ratio, refs=None, tol=.008):
    """Collapse redundant slivers left by cuts. refs: skins that give the normals back."""
    n = ob.name; o = lod(ob, ratio, n+'_s', False, keep_cuts=bool(refs)); bpy.data.objects.remove(ob); o.name = n
    if refs: normals_from(o, refs, tol, .7)
    return o

def piston(a, b, r=.05, mat='steel_dark', rod='steel', ring_='brass', split=.55, n=8):
    """Hydraulic cylinder between two points with eyes at both ends."""
    a, b = Vector(a), Vector(b); d = b-a; L = d.length; m = a+d*split; q = d.normalized()
    o = [nx.pipe([a+q*r*.6, m], r, mat, n), nx.pipe([m-q*r, b-q*r*.5], r*.58, rod, n), nx.pipe([m-q*r*.55, m+q*r*.25], r*1.16, ring_, n), nx.pipe([a+q*r*1.3, a+q*r*1.8], r*1.10, ring_, n)]
    s = q.cross(Vector((0, 1, 0))); s = s if s.length > .2 else q.cross(Vector((1, 0, 0))); s.normalize()
    for p in (a, b): o.append(nx.pipe([p-s*r*1.0, p+s*r*1.0], r*.95, ring_, n))
    return nx.join(o, 'piston')

def joint(at, r, w, axis='x', cap='brass', drum='steel_dark', n=28, bolt=8, glow=None):
    n = n*5//8
    """Drum joint with stepped caps and bolts."""
    h = w/2; o = [nx.lathe([(0, -h), (r*.62, -h), (r*.70, -h*.90), (r*.92, -h*.88), (r, -h*.80), (r, -h*.22), (r*.93, -h*.18), (r*.93, h*.18), (r, h*.22), (r, h*.80), (r*.92, h*.88), (r*.70, h*.90), (r*.62, h), (0, h)], n, drum, axis, smooth_angle=30)]
    for s in (-1, 1):
        o.append(nx.lathe([(r*.60, s*h*.97), (r*.58, s*h*1.06), (r*.38, s*h*1.06), (r*.36, s*h*1.02), (r*.19, s*h*1.02), (r*.16, s*h*1.10), (0, s*h*1.10)], n, cap, axis, smooth_angle=30)); o.append(nx.mask(nx.lathe([(r*.80, s*h*.87), (r*.85, s*h*.96), (r*.90, s*h*.86)], n, cap, axis), 1))
        if bolt:
            for i in range(bolt): t = 2*math.pi*i/bolt; c, q = r*.49*math.cos(t), r*.49*math.sin(t); o.append(nx.cyl(r*.05, h*.06, 5, 'steel', axis, {'x': (s*h*1.08, c, q), 'y': (c, s*h*1.08, q), 'z': (c, q, s*h*1.08)}[axis]))
        if glow: o.append(nx.mask(nx.lathe([(r*.24, s*h*1.03), (r*.26, s*h*1.05), (r*.33, s*h*1.05), (r*.35, s*h*1.03)], n, glow, axis), 1))
    ob = nx.join(o, 'joint'); ob.data.transform(Matrix.Translation(at)); return ob

def hose(pts, r=.03, mat='rubber', n=6, clamp='brass', per=4):
    P = curve(pts, per); o = [nx.pipe(P, r, mat, n)]
    for a, b in ((0, 1), (-2, -1)): p, q = Vector(P[a]), Vector(P[b]); o.append(nx.pipe([p, p+(q-p).normalized()*r*1.6], r*1.35, clamp, n))
    return nx.join(o, 'hose')

def ceramic(S, mat='armor_primary', holes=(), grooves=(), lines=(), w=.016, d=.03, line='armor_metal', lw=.03, hollow=0, below=None, gap='armor_dark', keep=None):
    """Shell from a skin with recesses (poly, side, depth, material), gaps (path, side, closed) and raised accent lines (path, side, closed)."""
    o = S.solid(mat=mat); sol = dup(o)
    if hollow: csg(o, S.solid(mat=gap, lift=-hollow))
    if below is not None: csg(o, prism([(-9, -9), (9, -9), (9, below), (-9, below)], 'x', -9, 9, gap))
    for poly, side, dep, *m in holes: recess(o, sol, poly, side, dep, m[0] if m else gap)
    for path, side, *c in grooves: groove(o, sol, path, side, w, d, c[0] if c else False, gap)
    normals_from(o, S.base); out = [o]; bpy.data.objects.remove(sol)
    for path, side, *c in lines: out.append(inlay(S, path, side, lw, line, .008, .02, c[0] if c else False))
    if keep is not None: keep.append(S)
    return nx.join(out, 'ceramic')

def shift(ob, x=0, y=0, z=0): ob.data.transform(Matrix.Translation((x, y, z))); return ob

def bolt_row(S, pts, side, r=.03, mat='armor_metal'):
    """Domed bolts seated on a skin."""
    f = {'+x': lambda a, b: S.side(a, b, 1), '-x': lambda a, b: S.side(a, b, -1), '+z': S.top, '+y': S.front, '-y': S.rear}[side]; o = []
    for a, b in pts:
        p, n = f(a, b)
        if p is None: continue
        q = nx.lathe([(r, -r*.2), (r, r*.25), (r*.75, r*.5), (0, r*.55)], 6, mat); q.data.transform(Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()); o.append(q)
    return nx.join(o, 'bolts')
