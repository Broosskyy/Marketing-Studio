"""Voxel kit for the invading reality: solid cubes with real chamfers, raised maze relief, glowing line caps. Dimensions in metres."""
import nx, bpy, math, random
import numpy as np
from mathutils import Matrix, Vector
BK, VI, MA, CY, LI, YE, OR, WH, CO = 'px_black px_violet px_magenta px_cyan px_lime px_yellow px_orange px_white px_core'.split()
AX = np.eye(3)
DIRS = [(a, s) for a in range(3) for s in (1, -1)]

def mesh(name, quads, mats, names, maskv=None):
    """quads: (n,4,3) with triangles as repeated last corner. Verts are welded, faces stay flat."""
    Q = np.concatenate(quads) if isinstance(quads, list) else quads; M = np.concatenate(mats) if isinstance(mats, list) else mats
    k = np.round(Q.reshape(-1, 3)*2e4).astype(np.int64); _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel().reshape(-1, 4)
    V = Q.reshape(-1, 3)[first]; F = [tuple(dict.fromkeys(f)) for f in inv.tolist()]; ok = [i for i, f in enumerate(F) if len(f) > 2]
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], [F[i] for i in ok]); [me.materials.append(nx.mat(n)) for n in names]; me.polygons.foreach_set('material_index', M[ok].astype(np.int32)); me.update(); me.shade_flat()
    return nx._link(me, name)

class Vox:
    """Cube grid. lo/hi in metres; cube centres lie at (i+.5)*c so that x = 0 is a cube boundary."""
    def __init__(self, c, lo, hi):
        self.c = c; self.o = np.floor(np.array(lo)/c+1e-6).astype(int)-2; n = np.ceil(np.array(hi)/c-1e-6).astype(int)+2-self.o
        self.a = np.zeros(n, np.uint8); self.names = [None]; self.X, self.Y, self.Z = np.meshgrid(*[(np.arange(n[i])+self.o[i]+.5)*c for i in range(3)], indexing='ij')
    def id(self, m):
        if m not in self.names: self.names.append(m)
        return self.names.index(m)
    def fill(self, sel, m, only=None):
        """only: 'new' keeps existing cubes, 'old' recolours existing cubes."""
        s = sel & (self.a == 0) if only == 'new' else sel & (self.a > 0) if only == 'old' else sel; self.a[s] = self.id(m) if m else 0; return self
    def carve(self, sel): return self.fill(sel, None)
    def box(self, lo, hi, m, only=None, mir=False):
        """Corners in cube units (may be negative)."""
        for q in ((1, -1) if mir else (1,)):
            a, b = np.minimum(lo, hi), np.maximum(lo, hi)
            if q < 0: a, b = np.array([-b[0], a[1], a[2]]), np.array([-a[0], b[1], b[2]])
            s = tuple(slice(max(0, int(a[i]-self.o[i])), max(0, int(b[i]-self.o[i]))) for i in range(3)); sel = np.zeros(self.a.shape, bool); sel[s] = True; self.fill(sel, m, only)
        return self
    def art(self, rows, at, ax, pal, d=1, only=None, flip=False):
        """Pixel art. rows top to bottom, at = lower left cube; ax 'xz' faces Y, 'yz' faces X, 'xy' lies flat."""
        h = len(rows)
        for j, r in enumerate(rows):
            for i, ch in enumerate(r[::-1] if flip else r):
                if ch not in pal: continue
                u, w = i, h-1-j; p = {'xz': (at[0]+u, at[1], at[2]+w), 'yz': (at[0], at[1]+u, at[2]+w), 'xy': (at[0]+u, at[1]+w, at[2])}[ax]; e = {'xz': (1, d, 1), 'yz': (d, 1, 1), 'xy': (1, 1, d)}[ax]
                self.box(p, np.add(p, e), pal[ch], only)
        return self
    def mirror(self):
        """Copy the +X half to -X."""
        i = np.arange(self.a.shape[0]); src = -(i+self.o[0])-1-self.o[0]; ok = (src >= 0) & (src < len(i)) & (i+self.o[0] < 0); self.a[i[ok]] = self.a[src[ok]]; return self
    def solid(self): return self.a > 0
    @staticmethod
    def sh(s, a, d):
        """s sampled at neighbour in direction d along axis a."""
        r = np.zeros_like(s); q = [slice(None)]*3; p = [slice(None)]*3
        if d > 0: q[a], p[a] = slice(None, -1), slice(1, None)
        else: q[a], p[a] = slice(1, None), slice(None, -1)
        r[tuple(q)] = s[tuple(p)]; return r
    def surface(self): s = self.solid(); return s & ~np.logical_and.reduce([self.sh(s, a, d) for a, d in DIRS])
    def out(self, bev=.09, name='vox', skip_down=False):
        """Mesh with chamfered convex cube edges (bev as a fraction of the cube size)."""
        s = self.solid(); c, h = self.c, self.c/2; b = bev*c; Q, M = [], []; vis = {(a, d): s & ~self.sh(s, a, d) for a, d in DIRS}
        cen = lambda i: np.stack([self.X[i], self.Y[i], self.Z[i]], 1)
        def put(P, want, mi):
            P = np.stack(P, 1); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); fl = (n*want).sum(1) < 0; P[fl] = P[fl][:, ::-1]; Q.append(P); M.append(mi)
        for (a, d) in DIRS:
            i = np.nonzero(vis[(a, d)] & (self.Z > c if skip_down and a == 2 and d < 0 else True)); C = cen(i); n = AX[a]*d; u, w = (a+1) % 3, (a+2) % 3; mi = self.a[i]-1; P = []
            iu, iw = {q: vis[(u, q)][i]*b for q in (1, -1)}, {q: vis[(w, q)][i]*b for q in (1, -1)}
            for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P.append(C+n*h+AX[u]*(su*(h-iu[su]))[:, None]+AX[w]*(sw*(h-iw[sw]))[:, None])
            put(P, n, mi)
        if b > 0:
            for a in range(3):
                for e in range(a+1, 3):
                    f = 3-a-e
                    for d1 in (1, -1):
                        for d2 in (1, -1):
                            both = vis[(a, d1)] & vis[(e, d2)]; i = np.nonzero(both); C = cen(i); mi = self.a[i]-1; A, E = AX[a]*d1, AX[e]*d2
                            t = {q: (h-vis[(f, q)][i]*b)*q for q in (1, -1)}; p = lambda q, X1, X2: C+X1*h+X2*(h-b)+AX[f]*t[q][:, None]
                            put([p(-1, A, E), p(1, A, E), p(1, E, A), p(-1, E, A)], A+E, mi)
                            for q in (1, -1):   # small end caps where the chamfer runs into a neighbour
                                k = np.nonzero(both & self.sh(s, f, q) & ~self.sh(both, f, q)); C2 = cen(k); T = [C2+A*h+E*(h-b)+AX[f]*q*h, C2+E*h+A*(h-b)+AX[f]*q*h, C2+A*h+E*h+AX[f]*q*h]; put(T+[T[2]], -AX[f]*q, self.a[k]-1)
            for sx in (1, -1):
                for sy in (1, -1):
                    for sz in (1, -1):
                        i = np.nonzero(vis[(0, sx)] & vis[(1, sy)] & vis[(2, sz)]); C = cen(i); S = np.array([sx, sy, sz]); T = [C+S*(np.full(3, h-b)+AX[k]*b) for k in range(3)]; put(T+[T[2]], S, self.a[i]-1)
        return mesh(name, Q, M, self.names[1:])
    def dirs_of(self, field):
        """Dominant outward axis and sign per cell from a distance field."""
        g = np.stack(np.gradient(field)); k = np.abs(g).argmax(0); s = np.take_along_axis(g, k[None], 0)[0]; return k, np.where(s >= 0, 1, -1)
    def caps(self, sel, axis, sign, mat, w=.62, h=.22, bev=.25, dirs=DIRS):
        """Glowing raised line on the outer face of the selected cubes. mat: name or function(centre) -> name. Returns masked object."""
        s = self.solid(); c = self.c; Q, M, names = [], [], []
        for a, d in dirs:
            m = sel & (axis == a) & (sign == d) & s & ~self.sh(s, a, d); u, v = (a+1) % 3, (a+2) % 3; I = np.argwhere(m)
            if not len(I): continue
            S = set(map(tuple, I)); eu, ev = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]; single = set(S)
            for ax_, e in ((u, eu), (v, ev)):
                for q in S:
                    if tuple(np.subtract(q, e)) in S: continue
                    r = [q]
                    while tuple(np.add(r[-1], e)) in S: r.append(tuple(np.add(r[-1], e)))
                    if len(r) > 1: single -= set(r)
                    elif q not in single or ax_ == u: continue
                    A = (np.array(r[0])+self.o+.5)*c; B = (np.array(r[-1])+self.o+.5)*c; mid = (A+B)/2; nm = mat(mid) if callable(mat) else mat
                    if nm not in names: names.append(nm)
                    hu, hv = (abs((B-A)[u])/2+w*c/2, abs((B-A)[v])/2+w*c/2); n = AX[a]*d; base = mid+n*c/2; k = names.index(nm); t = h*c; g = min(bev*w*c, t*.9)
                    lo = [base+AX[u]*x*hu+AX[v]*y*hv for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; md = [p+n*(t-g) for p in lo]; hi = [base+n*t+AX[u]*x*(hu-g)+AX[v]*y*(hv-g) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    if bev <= 0: md = hi = [p+n*t for p in lo]
                    F = [hi]+[[lo[i], lo[(i+1) % 4], md[(i+1) % 4], md[i]] for i in range(4)]+([[md[i], md[(i+1) % 4], hi[(i+1) % 4], hi[i]] for i in range(4)] if bev > 0 else [])
                    for f in F:
                        f = np.array(f); nn = np.cross(f[1]-f[0], f[2]-f[0]); Q.append(f if (nn*(f.mean(0)-mid)).sum() > 0 else f[::-1]); M.append(k)
        if not Q: return None
        return nx.mask(mesh('caps', np.array(Q), np.array(M), names), 1)

# ---------------------------------------------------------------- distance fields on the grid
def ell(v, c, r, n=2):
    q = np.stack([(np.abs(v.X-c[0])/r[0])**n, (np.abs(v.Y-c[1])/r[1])**n, (np.abs(v.Z-c[2])/r[2])**n]).sum(0)**(1/n); return (q-1)*min(r)
def capsule(v, a, b, ra, rb, n=2):
    a, b = np.array(a, float), np.array(b, float); P = np.stack([v.X, v.Y, v.Z], -1); t = np.clip(((P-a)@(b-a))/max((b-a)@(b-a), 1e-9), 0, 1); D = np.abs(P-a-t[..., None]*(b-a)); return (D**n).sum(-1)**(1/n)-(ra+(rb-ra)*t)
def path(v, P, R, n=2, steps=24):
    from kit import curve
    C = curve(P, steps); r = np.interp(np.linspace(0, len(R)-1, steps), range(len(R)), R); d = None
    for i in range(steps-1): q = capsule(v, C[i], C[i+1], r[i], r[i+1], n); d = q if d is None else np.minimum(d, q)
    return d
def union(*d, k=0):
    o = d[0]
    for q in d[1:]:
        if k: h = np.clip(.5+.5*(q-o)/k, 0, 1); o = q*(1-h)+o*h-k*h*(1-h)
        else: o = np.minimum(o, q)
    return o

def maze(n, m, pitch=3, seed=1, braid=.25, wall=1):
    """Boolean wall map of a perfect maze with some loops, (n*pitch, m*pitch) cubes, tileable lookup."""
    R = random.Random(seed); W = np.ones((n*pitch, m*pitch), bool)
    for i in range(n):
        for j in range(m): W[i*pitch+wall:(i+1)*pitch, j*pitch+wall:(j+1)*pitch] = False
    def link(a, b):
        (i, j), (k, l) = a, b
        if i != k: q = (max(i, k) % n)*pitch if abs(i-k) == 1 else 0; W[q:q+wall, j*pitch+wall:(j+1)*pitch] = False
        else: q = (max(j, l) % m)*pitch if abs(j-l) == 1 else 0; W[i*pitch+wall:(i+1)*pitch, q:q+wall] = False
    seen = {(0, 0)}; st = [(0, 0)]
    while st:
        i, j = st[-1]; N = [((i+a) % n, (j+b) % m) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; N = [q for q in N if q not in seen]
        if not N: st.pop(); continue
        q = R.choice(N); link((i, j), q); seen.add(q); st.append(q)
    for _ in range(int(n*m*braid)): i, j = R.randrange(n-1), R.randrange(m-1); link((i, j), R.choice([(i+1, j), (i, j+1)]))
    return W

class Q:
    """Coordinates quantised to n-cube blocks: fields sampled on it give broad flat terraces that carry the maze."""
    def __init__(self, v, n=3, ny=None):
        f = lambda A, k: (np.floor(A/(v.c*k)+1e-6)+.5)*v.c*k
        self.X, self.Y, self.Z = f(v.X, n), f(v.Y, ny or n), f(v.Z, n)

def hide(v, sel, seed=3, pitch=3, wallmat=BK, line=MA, braid=.25, w=.6, h=.24, raised=1, bev=0, dirs=DIRS):
    """Maze relief on every exposed face of v where `sel` holds (call before details are added). Returns the glowing line object."""
    s = v.solid(); I = np.indices(v.a.shape)+v.o[:, None, None, None]; ax = np.full(s.shape, -1); sg = np.zeros(s.shape, int)
    for a, d in dirs:
        W = maze(24, 24, pitch, seed+a*2+(d > 0), braid); u, t = (a+1) % 3, (a+2) % 3; m = W[I[u] % W.shape[0], I[t] % W.shape[1]]
        q = (~s & v.sh(s, a, -d) if raised else s & ~v.sh(s, a, d)) & m & sel & (ax < 0); ax[q] = a; sg[q] = d
    if raised: v.fill(ax >= 0, wallmat)
    return v.caps(ax >= 0, ax, sg, line, w, h, bev)

def grow(v, s, n):
    """Dilate a solid by n cubes (box metric)."""
    for _ in range(n):
        for a in range(3): s = s | v.sh(s, a, 1) | v.sh(s, a, -1)
    return s

def limb(v, a, e, wa, wb, m, step=3):
    """Limb of stacked snapped blocks from a to e. Half widths in cubes. Returns the block list [(centre, half, u)]."""
    a, e = np.array(a, float), np.array(e, float); n = max(2, int(np.ceil(np.linalg.norm(e-a)/(v.c*step)))+1); o = []; k = int(np.abs(e-a).argmax())
    for i in range(n):
        u = i/(n-1); p = np.round((a+(e-a)*u)/v.c).astype(int); w = int(round(wa+(wb-wa)*u)); h = np.full(3, w); h[k] = int(np.ceil(abs((e-a)[k])/(n-1)/v.c/2))+1; v.box(p-h, p+h, m); o.append((p, h, u))
    return o

def studs(v, density=.3, seed=5, h=.24, w=.84, skip=(WH, CO)):
    """Raise random cubes a little on broad faces so that surfaces read as stacked cubes. Same colour as the cube below."""
    R = np.random.default_rng(seed); s = v.solid(); pick = R.random(s.shape) < density; o = []; f = {(a, d): s & ~v.sh(s, a, d) for a, d in DIRS}
    for a, d in DIRS:
        if (a, d) == (2, -1): continue
        flat = f[(a, d)] & np.logical_and.reduce([v.sh(f[(a, d)], e, q) for e in range(3) if e != a for q in (1, -1)]); chk = np.indices(s.shape).sum(0) % 2 == 0   # alternate cells never merge into runs
        for i, n in enumerate(v.names):
            if i == 0 or n in skip: continue
            m = flat & pick & chk & (v.a == i)
            if m.any(): c = v.caps(m, np.full(s.shape, a), np.full(s.shape, d), n, w, h, 0, [(a, d)]); nx.mask(c, 0); o.append(c)
    return o
