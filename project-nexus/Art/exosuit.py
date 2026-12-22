"""Exosuits of V2, built on the real body of the wearer instead of the V1 field body.

A plate is an outline drawn on the skin (u across, v along a limb or up the torso), lifted to a shell with bevels, steps, cuts and light strips.
Node names stay <bone>__<slot>_<piece>, so transformation, damage and paint code work unchanged.
Use: exosuit.py halcyon|basalt [-lo] [-p] [-x]
"""
import os
import sys
import numpy as np
from scipy.ndimage import map_coordinates, spline_filter
from scipy.spatial import cKDTree
import nx
import human as H
from cast import CAST
from sdf import V, box, cone, cylinder, ellipsoid, fast_simplification, grad, length, marching_cubes, sample, shell, smax, smin, sym, torus, verts
import body as B

PRI, SEC, DARK, METAL, GLOW, CORE = 'armor_primary', 'armor_secondary', 'armor_dark', 'armor_metal', 'armor_glow', 'armor_core'
Q = 1.
SHOTS = nx.DRAFTS

CACHE = SHOTS.rstrip('/')+'_fields/'


def ramp(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def polygon(u, v, pts, rnd=.006):
    """Signed distance to a polygon with rounded corners."""
    P = np.array(pts, np.float32)
    c = P.mean(0)
    d = np.full(u.shape, 1e9, np.float32)
    inside = np.zeros(u.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b-a
        t = np.clip(((u-a[0])*e[0]+(v-a[1])*e[1])/(e@e), 0, 1)
        d = np.minimum(d, (u-a[0]-t*e[0])**2+(v-a[1]-t*e[1])**2)
        cross = (a[1] > v) != (b[1] > v)
        inside ^= cross & (u < e[0]*(v-a[1])/(e[1] if abs(e[1]) > 1e-9 else 1e-9)+a[0])
    d = np.sqrt(d)
    d = np.where(inside, -d, d)
    # round the corners: shrink, then grow
    return np.where(d < -rnd*3, d, d+rnd*.35*np.exp(-(d/rnd)**2))


def line(u, v, pts):
    P = np.array(pts, np.float32)
    d = np.full(u.shape, 1e9, np.float32)
    for a, b in zip(P[:-1], P[1:]):
        e = b-a
        t = np.clip(((u-a[0])*e[0]+(v-a[1])*e[1])/max(e@e, 1e-12), 0, 1)
        d = np.minimum(d, (u-a[0]-t*e[0])**2+(v-a[1]-t*e[1])**2)
    return np.sqrt(d)


def mesh(name, f, lo, hi, h, tris, material, crease=32):
    """Polygons of f < 0 with weighted normals, so that flat faces stay flat and edges stay crisp."""
    F, o = sample(f, lo, hi, h)
    assert F.min() < 0 < F.max(), name+' is empty'
    v, t, _, _ = marching_cubes(F, 0, spacing=(h,)*3, gradient_direction='ascent')
    v, t = (v+o).astype(np.float32), t.astype(np.int32)
    n = grad(f, v)
    v = v-n*np.clip(f(v), -h, h)[:, None]
    if len(t) > tris:
        v, t = fast_simplification.simplify(v, t, target_reduction=1-tris/len(t), agg=2.5)
        v, t = v.astype(np.float32), t.astype(np.int32)
        n = grad(f, v)
        v = v-n*np.clip(f(v), -h, h)[:, None]*.8
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    fn = np.cross(b-a, c-a)
    if (fn*n[t[:, 0]]).sum() < 0:
        t, fn = t[:, ::-1].copy(), -fn
    area = np.linalg.norm(fn, axis=1)
    ok = area > 1e-12
    t, fn, area = t[ok], fn[ok], area[ok]
    un = fn/area[:, None]
    # normal of a corner: area weighted mean of the faces around it that lie within the crease angle
    vi, fi = t.ravel(), np.repeat(np.arange(len(t)), 3)
    order = np.argsort(vi, kind='stable')
    start = np.searchsorted(vi[order], np.arange(len(v)))
    count = np.bincount(vi, minlength=len(v))
    out = np.zeros((len(vi), 3))
    lim = np.cos(np.radians(crease))
    for k in range(count.max()):
        has = count[vi] > k
        g = fi[order[start[vi[has]]+k]]
        near = (un[g]*un[fi[has]]).sum(1) > lim
        w = np.where(near, area[g], 0)[:, None]
        out[has] += un[g]*w
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
    ob = nx.from_arrays(name, v, t, material)
    if len(ob.data.loops) == len(out):
        ob.data.normals_split_custom_set(out.tolist())
    return ob


def bolt(at, n, r, material):
    """Six sided screw head."""
    u = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0))
    u /= np.linalg.norm(u)
    w = np.cross(n, u)
    P, F = [], []
    for rr, hh in ((1, -.002), (1, .0010), (.82, .0020), (.40, .0020), (.34, .0008)):
        for i in range(6 if rr != 1 else 6):
            a = np.pi/3*i
            P.append(at+(u*np.cos(a)+w*np.sin(a))*r*rr+n*hh)
    for j in range(4):
        for i in range(6):
            F.append((j*6+i, j*6+(i+1) % 6, j*6+6+(i+1) % 6, j*6+6+i))
    F.append(tuple(range(24, 30)))
    ob = nx.from_arrays('bolt', P, F, material)
    nx.sharp(ob, 30)
    return ob


class Field:
    """Smooth signed distance to a piece of body mesh."""

    def __init__(self, v, f, calm=0, grow=0., reach=.013, k=26):
        self.reach, self.k, self.g = reach, k, None
        use = np.unique(f)
        ids = np.full(len(v), -1)
        ids[use] = np.arange(len(use))
        f = ids[f]
        v = v[use].astype(np.float64)
        if calm:
            from cloth import relax
            r = relax(v, f, calm)
            n = H.normals(r, f)
            v = r+n*np.maximum(((v-r)*n).sum(1), 0)[:, None]*.6       # never sink into the body much
            v = relax(v, f, 4)
        n = H.normals(v, f)
        fn = n[f].mean(1)
        self.v = v
        self.p = np.concatenate([v, v[f].mean(1)])+0.
        self.n = np.concatenate([n, fn/np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)])
        self.tree, self.grow = cKDTree(self.p), grow

    def _bake(self):
        """Values on a grid with cubic interpolation: ten times faster than asking the mesh each time."""
        import hashlib
        h = self.h = min(.005, self.reach*.55)
        store = f'{CACHE}{hashlib.md5(self.p.tobytes()+repr((h, self.reach, self.k)).encode()).hexdigest()}.npy'
        self.o = self.v.min(0)-.075
        if os.path.exists(store):
            self.g = np.load(store)
            return
        n = np.ceil((self.v.max(0)+.075-self.o)/h).astype(int)+1
        q = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)*h+self.o
        d, _ = self.tree.query(q, k=1, workers=2)
        near = d < (.055 if self.reach > .01 else .022)
        out = d.copy()
        i = self.tree.query(q[~near], k=1, workers=2)[1]
        side_ = np.sign(((q[~near]-self.p[i])*self.n[i]).sum(1))
        out[~near] = d[~near]*np.where(side_ == 0, 1, side_)
        out[near] = np.concatenate([self.exact(c) for c in np.array_split(q[near], max(1, near.sum()//60000))])
        self.g = spline_filter(out.reshape(n).astype(np.float32), 3).astype(np.float32)
        os.makedirs(CACHE, exist_ok=True)
        np.save(store, self.g)

    def __call__(self, p):
        if self.g is None:
            self._bake()
        s = p.shape[:-1]
        q = (np.asarray(p, np.float64).reshape(-1, 3)-self.o)/self.h
        lim = np.array(self.g.shape)-1.001
        c = np.clip(q, 0, lim)
        out = map_coordinates(self.g, c.T, order=3, prefilter=False, mode='nearest')+np.sqrt((((q-c)*self.h)**2).sum(1))
        return (out-self.grow).reshape(s).astype(np.float32)

    def exact(self, q):
        k = min(self.k, len(self.p))
        d, i = self.tree.query(q, k=k, workers=2)
        d0 = d[:, 0]
        w = np.exp(-(d**2-d0[:, None]**2)/self.reach**2)              # a wide soft kernel, so that plates come out smooth
        w /= w.sum(1, keepdims=True)
        o = (((q[:, None]-self.p[i])*self.n[i]).sum(-1)*w).sum(1)
        o = np.where(np.abs(o) > .05, np.sign(o)*np.maximum(np.abs(o), d0*.9), o)
        return o


class Limb:
    """u: way around the limb, v: way along it, zero angle at the direction front."""

    def __init__(self, a, b, front, radius):
        self.o = np.array(a, np.float64)
        self.d = H.unit(np.array(b, float)-a)
        f = np.array(front, float)
        self.f = H.unit(f-self.d*(f@self.d))
        self.s = np.cross(self.d, self.f)
        self.r = radius

    def __call__(self, p):
        q = p-self.o.astype(np.float32)
        return np.arctan2(q@self.s.astype(np.float32), q@self.f.astype(np.float32))*self.r, q@self.d.astype(np.float32), np.full(p.shape[:-1], -1., np.float32)


def front(p):
    return p[..., 0], p[..., 2], .01-p[..., 1]


def fronts(p):
    return np.abs(p[..., 0]), p[..., 2], .01-p[..., 1]


def backs(p):
    return np.abs(p[..., 0]), p[..., 2], p[..., 1]+.03


def back(p):
    return p[..., 0], p[..., 2], p[..., 1]+.03


def side(p):
    return p[..., 1], p[..., 2], .045-p[..., 0]


def around(p):
    """Helmet: angle from the face around the vertical axis, height."""
    return np.abs(np.arctan2(p[..., 0], p[..., 1]+.012))*.092, p[..., 2], np.full(p.shape[:-1], -1., np.float32)


class Suit:
    glow, metal, dark = GLOW, METAL, DARK

    def __init__(self, name, wearer='juno', fit=None):
        self.name = name
        self.fit = fit = fit or H.Fit(H.shape(**CAST[wearer]['traits']))
        self.hd = {k: np.array(v, float) for k, v in fit.head.items()}
        self.m = nx.Model(name)
        self.m.bones = [tuple(b) for b in fit.bones]
        self.weights = {}
        F = H.F[H.faces('body')]
        top = np.array(fit.names)[fit.w.argmax(1)]
        self.F, self.top = F, top

        def part(names, calm=0, grow=0., reach=.013):
            ok = np.isin(top, names)
            return Field(fit.v, F[ok[F].any(1)], calm, grow, reach)
        fingers = [n for n in fit.names if n[:2] in ('f1', 'f2', 'f3', 'f4', 'th') and n.endswith('_r') and n not in ('thigh_r',)]
        self.torso = part(['chest', 'spine', 'hips', 'neck', 'clav_r', 'clav_l'], 60)
        t = self.torso
        fill = lambda p: smin(t(p), ellipsoid(sym(p), (0, .020, 1.364), (.132, .100, .108)), .05)      # one calm chest shape instead of two
        self.chest = type('Chest', (), dict(v=t.v, __call__=lambda _, p: fill(p)))()
        self.trunk = part(['chest', 'spine', 'hips', 'thigh_r', 'thigh_l'], 30)
        self.neck = part(['neck', 'chest', 'head'], 10)
        self.arm = part(['clav_r', 'arm_r', 'chest'], 30)
        self.upper = part(['arm_r'], 6)
        self.elbow = part(['arm_r', 'fore_r'], 6)
        self.fore = part(['fore_r'], 6)
        self.hand = part(['hand_r', 'fing_r', 'thumb_r']+fingers, 1, reach=.0055)
        self.thigh = part(['thigh_r', 'hips'], 10)
        self.leg = part(['thigh_r', 'shin_r'], 8)
        self.shin = part(['shin_r'], 8)

    def _mesh(self, f, lo, hi, h, tris, mt):
        if Q < .5:
            h *= 1.35
        try:
            return mesh('part', f, lo, hi, h, max(int(tris*(.80 if Q > .5 else .20)), 60), mt)
        except AssertionError:
            print('EMPTY', self.now, mt)

    def put(self, parts, bone, node, both=False):
        parts = [p for p in parts if p]
        if not parts:
            return
        ob = nx.join(parts) if len(parts) > 1 else parts[0]
        L = [(ob, 'r')]
        if both:
            L.append((nx.mirror(ob), 'l'))
        for o, s in L:
            b = bone+'_'+s if bone+'_'+s in self.hd else bone
            n = f'{b}__{node}'+(f'_{s}' if both else '')
            o.name = n
            self.m.add(o, n, pivot=tuple(self.hd[b]))

    def plate(self, node, bone, base, frame, outline, mat=PRI, inner=.007, outer=.019, bevel=.007, both=False, steps=(), cuts=(), glows=(), slots=(), bolts=(), rim=None, ridge=None, h=.0023, tris=1500, soft=.004, holes=(), extra=None, keep=False):
        """steps: (outline, height). cuts, slots: (path, width). glows: (path, width). rim: material of a slim lower frame. ridge: (path, width, height)."""
        self.now = node
        src = getattr(base, 'v', self.fit.v)
        u, v, g = frame(src.astype(np.float32))
        P = np.array(outline)
        near = (polygon(u, v, outline) < .012) & (g < .02)
        if frame in (fronts, backs, around):
            pass
        elif both:
            near &= src[:, 0] > -.02
        lo, hi = src[near].min(0)-outer-.016, src[near].max(0)+outer+.016
        for s in steps:
            lo, hi = lo-abs(s[1]), hi+abs(s[1])

        def region(p):
            a, b, c = frame(p)
            return np.maximum(polygon(a, b, outline), c), a, b

        def top(a, b):
            t = np.full(a.shape, outer, np.float32)
            for o, hh in steps:
                t = t+hh*ramp(.0018, -.0018, polygon(a, b, o))
            if ridge:
                t = t+ridge[2]*np.clip(1-line(a, b, ridge[0])/ridge[1], 0, 1)
            return t

        def body(p):
            d = base(p)
            r, a, b = region(p)
            t = top(a, b)
            f = smax(smax(d-t, inner-d, soft), r, bevel)
            for path, w in cuts:
                f = smax(f, -np.maximum(line(a, b, path)-max(w, .0028)/2, t-.0042-d), .0010)
            for path, w in glows:
                f = smax(f, -np.maximum(line(a, b, path)-w/2-.0008, t-.0042-d), .0010)
            for path, w in slots:
                f = smax(f, -np.maximum(line(a, b, path)-w/2, t-.0085-d), .0018)
            for o in holes:
                f = smax(f, -polygon(a, b, o), .003)
            return extra(p, f) if extra else f
        parts = [self._mesh(body, lo, hi, h, tris, mat)]
        if bolts and parts[0] and Q > .5:
            q = np.random.default_rng(1).uniform(lo, hi, (400000, 3)).astype(np.float32)
            a, b, c = frame(q)
            for bu, bv, br in bolts:
                near = q[((a-bu)**2+(b-bv)**2 < .003**2) & (c < 0)]
                if not len(near):
                    continue
                near = near[np.abs(base(near)-outer) < .006]
                if len(near):
                    at = near[np.argmin(np.abs(body(near)))][None]
                    for _ in range(6):
                        n = grad(base, at)
                        at = at-n*body(at)[:, None]*.9
                    parts.append(bolt(at[0].astype(float), n[0].astype(float), br, self.metal if mat != self.metal else self.dark))
        if rim and Q > .5:
            def frame_(p):
                d = base(p)
                r, a, b = region(p)
                return smax(smax(d-(inner+(outer-inner)*.45), inner*.4-d, .002), smax(r-.0042, -r-.012, .002), .003)
            parts.append(self._mesh(frame_, lo, hi, h, int(tris*.55), rim))
        if glows:
            def light(p):
                d = base(p)
                r, a, b = region(p)
                t = top(a, b)
                g = np.min([line(a, b, path)-w/2 for path, w in glows], 0)
                return np.maximum(np.maximum(np.maximum(d-t+.0016, t-.006-d), g), r+.002)
            x = self._mesh(light, lo, hi, .0018, 260*len(glows), self.glow)
            if x:
                nx.mask(x, 1)
            parts.append(x)
        if keep:
            return parts
        self.put(parts, bone, node, both)

    def solid(self, node, bone, items, both=False, keep=False):
        """items: (field, lo, hi, material, tris, h)."""
        self.now = node
        out = []
        for f, lo, hi, mt, tr, h in items:
            x = self._mesh(f, lo, hi, h, tr, mt)
            if x and mt in (GLOW, CORE, self.glow):
                nx.mask(x, 1)
            out.append(x)
        if keep:
            return out
        self.put(out, bone, node, both)

    # ------------------------------------------------------------ parts that all suits share
    def undersuit(self, grow=.0035):
        """The body itself in armoured fabric, with quilted muscle panels pressed into it."""
        fit, F = self.fit, self.F
        z = fit.v[F][:, :, 2]
        keep = (z.max(1) < self.hd['head'][2]+.012) & (z.min(1) > .085)
        F = F[keep]
        from cloth import relax
        v = fit.v.astype(float)
        use = np.unique(F)
        r = relax(v, F, 8)
        hand = ramp(.0, .06, np.abs(v[:, 0])-self.hd['hand_r'][0]+.02)[:, None]
        v = r*(1-hand)+relax(v, F, 1)*hand
        n = H.normals(v, F)
        v = v+n*(grow*(1-hand)+.0016*hand)
        ids = np.full(len(v), -1)
        ids[use] = np.arange(len(use))
        F = ids[F]
        v, w = v[use], fit.w[use]
        print('undersuit quads', len(F))
        if Q > .5:
            v, F, w = refine(v, F, w)
            n = H.normals(v, F)
            v = v-n*self.quilt(v)[:, None]
        if len(F)*2 > (30000 if Q > .5 else 9000):                     # hands of the source mesh are very fine
            T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
            tree = cKDTree(v)
            goal = 30000 if Q > .5 else 9000
            nv, F = fast_simplification.simplify(v.astype(np.float32), T.astype(np.int32), target_reduction=1-goal/len(T), agg=2.5)
            d, i = tree.query(nv, k=3)
            k = 1/np.maximum(d, 1e-5)
            w = (w[i]*(k/k.sum(1, keepdims=True))[..., None]).sum(1)
            v = nv
        ob = nx.from_arrays('undersuit', v, F, 'undersuit')
        self.m.add(ob, 'undersuit')
        from people import top4
        self.weights['undersuit'] = top4(w)

    def quilt(self, v):
        """Pressed seams, metres deep."""
        x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
        hd = self.hd
        d = np.zeros(len(v))

        def seam(q, where, depth=.0022, w=.0035):
            d[:] = np.maximum(d, depth*np.exp(-(q/w)**2)*where)
        waist = (x < .16) & (z > .98) & (z < 1.30)
        for k in np.arange(1.02, 1.29, .026):
            seam(z-k-.10*(x-.06), waist & (np.abs(y-.02) < .2), .0014, .0028)
        for a, b, r in (('thigh_r', 'shin_r', .3), ('shin_r', 'foot_r', .3), ('arm_r', 'fore_r', .3), ('fore_r', 'hand_r', .3)):
            A, D = hd[a], hd[b]-hd[a]
            L = np.linalg.norm(D)
            D = D/L
            q = np.stack([x, y, z], 1)-A
            t = q@D
            rad = q-t[:, None]*D
            ang = np.arctan2(rad[:, 1], rad[:, 0])
            on = (t > .02) & (t < L-.01) & (np.linalg.norm(rad, axis=1) < .11)
            for g in (-2.2, -.75, .75, 2.2):
                seam((ang-g)*np.linalg.norm(rad, axis=1), on)
        return d


def refine(v, f, w):
    """One subdivision of quads, positions on the smooth surface."""
    f = np.asarray(f)
    e = np.stack([f, np.roll(f, -1, 1)], -1)
    key = np.sort(e.reshape(-1, 2), 1)
    uq, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    c = v[f].mean(1)
    m = v[uq].mean(1)
    acc = np.zeros_like(m)
    np.add.at(acc, inv, np.repeat(c, 4, 0))
    m = np.where((cnt > 1)[:, None], (m*2+acc)/4+0*m, m)
    m = np.where((cnt > 1)[:, None], (v[uq].sum(1)+acc)/4, m)
    # Catmull-Clark for the old points
    n = np.zeros(len(v))
    np.add.at(n, f.ravel(), 1)
    fp = np.zeros_like(v)
    np.add.at(fp, f.ravel(), np.repeat(c, 4, 0))
    ep = np.zeros_like(v)
    en = np.zeros(len(v))
    mid = v[uq].mean(1)
    for k in (0, 1):
        np.add.at(ep, uq[:, k], mid)
        np.add.at(en, uq[:, k], 1)
    edge = np.zeros(len(v), bool)
    edge[uq[cnt == 1].ravel()] = True
    nn = np.maximum(n, 1)[:, None]
    p = (fp/nn+2*ep/np.maximum(en, 1)[:, None]+(nn-3)*v)/nn
    p = np.where(edge[:, None], v, p)
    N, E = len(v), len(uq)
    ei = N+inv.reshape(-1, 4)
    fi = N+E+np.arange(len(f))
    quads = np.concatenate([np.stack([f[:, k], ei[:, k], fi, ei[:, k-1]], 1) for k in range(4)])
    return np.concatenate([p, m, c]), quads, np.concatenate([w, w[uq].mean(1), w[f].mean(1)])


# ---------------------------------------------------------------- HALCYON: light flight suit
def halcyon():
    s = Suit('halcyon')
    hd = s.hd
    s.undersuit()
    T, tr = s.torso, s.trunk
    core = V(0, .0, 1.352)
    # ---- chest
    C = s.chest
    s.plate('chest_breast', 'chest', C, front, [(.022, 1.452), (.066, 1.476), (.126, 1.460), (.158, 1.412), (.156, 1.350), (.138, 1.292), (.098, 1.258), (.030, 1.266), (.036, 1.30), (.046, 1.345), (.045, 1.37), (.034, 1.41)], PRI, .008, .021, both=True, rim=DARK,
            steps=[([(.056, 1.446), (.112, 1.440), (.136, 1.402), (.137, 1.376), (.100, 1.386), (.060, 1.402)], .0034)], cuts=[([(.054, 1.345), (.098, 1.326), (.146, 1.346)], .0028)], glows=[([(.070, 1.374), (.100, 1.364), (.130, 1.352)], .0030)], bolts=[(.066, 1.300, .0045), (.120, 1.312, .0045)], tris=3000)
    s.plate('chest_sternum', 'chest', C, fronts, [(-.05, 1.444), (.012, 1.444), (.024, 1.410), (.036, 1.366), (.035, 1.335), (.022, 1.284), (.012, 1.254), (-.05, 1.254)], DARK, .008, .0265, rim=DARK,
            cuts=[([(.0, 1.306), (.0, 1.27)], .0028)], steps=[([(-.05, 1.430), (.007, 1.430), (.016, 1.402), (-.05, 1.394)], .0025)], tris=2400,
            extra=lambda p, f: smax(f, -(length((p-core)[..., [0, 2]])-.0245), .003))
    q = np.array([[0, .02, 1.352]])
    for _ in range(40):                                                # surface of the chest in front of the core
        q[0, 1] += float(-s.chest(q.astype(np.float32))[0])*.8
    y0 = float(q[0, 1])
    c = lambda a: (0, y0+a, 1.352)
    s.solid('chest_core', 'chest', [
        (lambda p: smax(cylinder(p, c(.008), c(.024), .023, .002), -cylinder(p, c(.018), c(.04), .0175, .001), .001), (-.04, y0-.01, 1.31), (.04, y0+.05, 1.40), METAL, 900, .0018),
        (lambda p: np.maximum(cylinder(p, c(.010), c(.021), .0168, .002), -np.min([box(p, c(.0215), (.03, .0035, .0013), 0, (0, r, 0)) for r in (0, 60, 120)], 0)), (-.04, y0-.01, 1.31), (.04, y0+.05, 1.40), CORE, 900, .0016),
        (lambda p: np.min([box(p-V(np.cos(np.radians(r))*.0205, 0, np.sin(np.radians(r))*.0205), c(.024), (.0035, .0022, .0022), .0008, (0, -r, 0)) for r in range(0, 360, 60)], 0), (-.04, y0-.01, 1.31), (.04, y0+.05, 1.40), DARK, 500, .0016)])
    s.plate('chest_collarbone', 'chest', T, lambda p: (p[..., 0], p[..., 1], 1.40-p[..., 2]), [(.062, .036), (.118, .030), (.136, -.004), (.128, -.050), (.074, -.062), (.060, -.02)], DARK, .005, .017, both=True, tris=700)

    s.plate('chest_rib', 'chest', T, front, [(.026, 1.256), (.072, 1.252), (.104, 1.246), (.126, 1.270), (.122, 1.232), (.104, 1.198), (.060, 1.196), (.034, 1.226)], SEC, .006, .016, both=True, rim=DARK, cuts=[([(.034, 1.246), (.070, 1.234), (.112, 1.250)], .0016), ([(.046, 1.220), (.070, 1.214), (.106, 1.224)], .0016)], tris=1500)
    s.plate('chest_flank', 'chest', T, side, [(-.062, 1.318), (.030, 1.322), (.046, 1.270), (.030, 1.205), (-.040, 1.205), (-.066, 1.260)], DARK, .005, .014, both=True, slots=[([(-.044, 1.292-.022*i), (.020, 1.300-.022*i)], .0055) for i in range(4)], tris=1500)
    for i, (z, w) in enumerate(((1.216, .036), (1.166, .044), (1.116, .046))):
        s.plate(f'belt_abs{i}', 'spine', tr, front, [(.003, z+.002), (w, z+.018), (w+.012, z+.004), (w+.006, z-.024), (.003, z-.036)], PRI if i != 1 else SEC, .006, .0165-.001*i, both=True, bevel=.006, cuts=[([(.010, z-.022), (w, z-.008)], .0014)] if i != 1 else (), tris=700)
        s.plate(f'belt_oblique{i}', 'spine', tr, front, [(w+.016, z+.022), (w+.070, z+.040), (w+.084, z+.016), (w+.072, z-.014), (w+.014, z-.022)], DARK, .005, .0135, both=True, tris=600)
    # ---- collar and helmet
    neck = s.torso
    ring = lambda p: p[..., 2]-1.500+.42*(p[..., 1]-.02)-.10*np.abs(p[..., 0])
    s.solid('chest_gorget', 'chest', [(lambda p: smax(shell(neck(p), .006+.10*np.clip(ring(p)+.02, 0, .05), .017+.10*np.clip(ring(p)+.02, 0, .05), .003), np.abs(ring(p))-.021, .005), (-.13, -.12, 1.42), (.13, .15, 1.58), DARK, 2600, .0028),
                                      (lambda p: smax(shell(neck(p), .012+.10*np.clip(ring(p)+.02, 0, .05), .0205+.10*np.clip(ring(p)+.02, 0, .05), .002), np.abs(ring(p)-.012)-.0045, .002), (-.13, -.12, 1.42), (.13, .15, 1.58), PRI, 1400, .0022)])
    helmet(s)
    # ---- back
    s.plate('back_plate', 'chest', T, backs, [(-.05, 1.470), (.046, 1.470), (.110, 1.444), (.142, 1.390), (.122, 1.318), (.070, 1.262), (.030, 1.238), (-.05, 1.238)], PRI, .008, .021, rim=DARK, steps=[([(.060, 1.440), (.104, 1.426), (.124, 1.388), (.108, 1.330), (.074, 1.300), (.066, 1.36)], .0030)], cuts=[([(.052, 1.47), (.052, 1.36), (.070, 1.262)], .0016)], glows=[([(.078, 1.424), (.104, 1.398)], .0026)], tris=3600)
    for i in range(5):
        z = 1.222-.040*i
        s.plate(f'back_spine{i}', 'chest' if i == 0 else 'spine', tr, backs, [(-.05, z+.016), (.014, z+.016), (.030, z+.004), (.020, z-.016), (-.05, z-.016)], DARK if i % 2 else PRI, .006, .019-.001*i, bevel=.006, tris=420)
        if i < 4:
            s.plate(f'back_lat{i}', 'chest' if i == 0 else 'spine', tr, back, [(.036, z+.010), (.096-.004*i, z+.030), (.100-.004*i, z+.004), (.040, z-.018)], DARK, .005, .013, both=True, tris=460)
    ys = -float(T(V(0, -.10, 1.36)[None])[0])-.10
    by = ys-.028
    pod = lambda p: smin(ellipsoid(p, (.066, by-.022, 1.372), (.034, .036, .098), (6, 8, 0)), box(p, (.032, by-.002, 1.375), (.034, .020, .062), .014), .016)
    s.solid('back_pack', 'chest', [
        (lambda p: smax(smax(pod(p), -np.maximum(np.abs(p[..., 2]-1.398+.4*(p[..., 0]-.06))-.0012, -pod(p)-.004), .001), -np.maximum(np.min([np.abs(p[..., 2]-1.332+.012*i) for i in range(3)], 0)-.0028, np.maximum(-pod(p)-.006, p[..., 1]-by+.028)), .0015), (-.0, by-.08, 1.24), (.13, by+.05, 1.50), PRI, 2600, .0028),
        (lambda p: smax(ellipsoid(p, (.066, by-.020, 1.470), (.026, .028, .012), (6, 8, 0)), -ellipsoid(p, (.066, by-.020, 1.480), (.020, .022, .012), (6, 8, 0)), .002), (.02, by-.07, 1.44), (.11, by+.03, 1.50), DARK, 500, .0022)], both=True)
    s.solid('back_unit', 'chest', [
        (lambda p: smin(box(sym(p), (0, by-.006, 1.372), (.026, .028, .080), .012), box(sym(p), (0, by+.004, 1.30), (.038, .018, .022), .010), .012), (-.07, by-.06, 1.26), (.07, by+.05, 1.48), DARK, 1400, .0030),
        (lambda p: np.min([box(p, (0, by-.036, 1.412-.022*i), (.012, .0032, .0062), .002) for i in range(4)], 0), (-.03, by-.05, 1.32), (.03, by-.02, 1.44), GLOW, 400, .0018)])
    N0, N1 = V(.070, by-.030, 1.292), V(.076, by-.046, 1.228)
    s.solid('back_nozzle', 'chest', [
        (lambda p: smax(cone(p, N0, N1, .021, .0265), -cone(p, N0+(N1-N0)*.55, N1+(N1-N0)*.5, .015, .026), .002), (.03, by-.11, 1.18), (.12, by+.02, 1.33), DARK, 1100, .0024),
        (lambda p: np.minimum(torus((p-N0-(N1-N0)*.45), (0, 0, 0), .0245, .0028), torus(p-N1+(N1-N0)*.05, (0, 0, 0), .0262, .0030)), (.03, by-.11, 1.18), (.12, by+.02, 1.33), METAL, 700, .0022),
        (lambda p: np.maximum(cone(p, N0+(N1-N0)*.60, N0+(N1-N0)*.72, .016, .017), -1), (.04, by-.10, 1.20), (.11, by+.01, 1.30), GLOW, 200, .0024)], both=True)
    arms(s)
    legs(s)
    wings(s, by)
    weapons(s, by)
    return s


def helmet(s, wide=0.):
    he = lambda p: smin(smax(ellipsoid(sym(p), (0, -.010, 1.654), (.090+wide, .108, .090)), np.abs(p[..., 0])-.0835-wide, .022), smin(ellipsoid(sym(p), (0, .016, 1.612), (.066+wide, .080, .062)), cone(sym(p), (.018, .052, 1.590), (.0, .070, 1.572), .036, .026), .03), .03)
    class E(Field):
        def __init__(self):
            a, b = np.meshgrid(np.linspace(-np.pi, np.pi, 90), np.linspace(-1.5, 1.5, 60))
            d = np.stack([np.cos(b)*np.sin(a), np.cos(b)*np.cos(a), np.sin(b)], -1).reshape(-1, 3)
            t = np.full(len(d), .07)
            for _ in range(30):
                t -= he((V(0, 0, 1.64)+d*t[:, None]).astype(np.float32))*.8
            self.v = V(0, 0, 1.64)+d*t[:, None]
        def __call__(self, p):
            return he(p)
    e = E()
    floor = lambda p: 1.556-.10*np.clip(p[..., 1], -.1, .1)*-0-.12*np.clip(p[..., 1]-.02, 0, .1)-p[..., 2]
    base = lambda p, f: smax(f, floor(p), .003)
    s.solid('helmet_liner', 'head', [(lambda p: smax(shell(he(p), -.004, .005, .002), floor(p), .003), (-.11, -.14, 1.52), (.11, .13, 1.77), DARK, 2600, .0036)])
    brow = [(-.05, 1.676), (.022, 1.672), (.060, 1.684), (.110, 1.698), (.134, 1.696)]
    s.plate('helmet_shell', 'head', e, around, brow+[(.142, 1.664), (.152, 1.610), (.162, 1.560), (.178, 1.50), (.4, 1.50), (.4, 1.9), (-.05, 1.9)], PRI, .006, .0155, bevel=.004, extra=base, h=.0026, tris=5200,
            cuts=[([(.176, 1.56), (.180, 1.640), (.150, 1.700), (.128, 1.760)], .0016), ([(.31, 1.612), (.205, 1.612), (.178, 1.60)], .0016)], steps=[([(.198, 1.672), (.196, 1.630), (.4, 1.630), (.4, 1.672)], -.0035)], slots=[([(.215, 1.660-.012*i), (.262, 1.660-.012*i)], .0045) for i in range(3)])
    s.plate('visor_glass', 'head', e, around, [(-.05, 1.674), (.022, 1.670), (.060, 1.682), (.110, 1.696), (.130, 1.692), (.126, 1.672), (.098, 1.652), (.052, 1.640), (.022, 1.626), (-.05, 1.626)], 'visor', .003, .0115, bevel=.003, extra=base, tris=1500)
    s.plate('visor_brow', 'head', e, around, [(-.05, 1.690), (.020, 1.687), (.062, 1.700), (.112, 1.713), (.138, 1.710), (.136, 1.700), (.110, 1.698), (.060, 1.684), (.022, 1.672), (-.05, 1.676)], DARK, .008, .0215, bevel=.004, extra=base, tris=1300)
    s.plate('helmet_cheek', 'head', e, around, [(.030, 1.622), (.056, 1.637), (.100, 1.649), (.130, 1.668), (.139, 1.664), (.148, 1.610), (.150, 1.560), (.120, 1.50), (.030, 1.50), (.034, 1.58)], PRI, .006, .0165, bevel=.004, extra=base, tris=2400,
            cuts=[([(.060, 1.500), (.068, 1.590), (.108, 1.622), (.142, 1.632)], .0016)], glows=[([(.082, 1.584), (.112, 1.604)], .0024)])
    s.plate('helmet_mask', 'head', e, around, [(-.05, 1.622), (.020, 1.622), (.027, 1.618), (.030, 1.58), (.026, 1.50), (-.05, 1.50)], DARK, .005, .0205, bevel=.005, extra=base, tris=1600, slots=[([(.008, 1.604), (.008, 1.572)], .0036), ([(.0175, 1.600), (.0175, 1.576)], .0036)], ridge=([(-.05, 1.612), (.03, 1.612)], .008, .003))
    s.plate('helmet_crest', 'head', e, lambda p: (np.abs(p[..., 0]), -p[..., 1], 1.64-p[..., 2]), [(-.05, -.082), (.004, -.082), (.0085, -.040), (.0085, .085), (-.05, .100)], SEC, .010, .0195, bevel=.004, tris=900)
    s.solid('helmet_ear', 'head', [
        (lambda p: smax(cylinder(p, (.080+wide, -.014, 1.640), (.1015+wide, -.014, 1.640), .025, .004), -cylinder(p, (.0985+wide, -.014, 1.640), (.12+wide, -.014, 1.640), .017, .001), .001), (.06, -.06, 1.60), (.13, .03, 1.68), DARK, 800, .0022),
        (lambda p: np.minimum(torus(p-V(.0995+wide, -.014, 1.640), (0, 0, 0), .0135, .0014, 0), cylinder(p, (.09+wide, -.014, 1.640), (.1005+wide, -.014, 1.640), .006, .001)), (.07, -.05, 1.61), (.13, .02, 1.67), GLOW, 400, .0014),
        (lambda p: smax(box(p, (.0965+wide, -.050, 1.672), (.0036, .046, .0085), .002, (-28, 0, 6)), .0-(p[..., 1]+.11), .002), (.07, -.13, 1.63), (.13, .02, 1.73), PRI, 400, .0020)], both=True)


def arms(s, k=1.):
    hd = s.hd
    A, E, W = hd['arm_r'], hd['fore_r'], hd['hand_r']
    out = Limb(A, E, (.80, 0, .60), .062)
    s.plate('shoulder_cap', 'arm', s.arm, out, [(-.056, -.040), (.0, -.062), (.056, -.040), (.084, .018), (.068, .068), (.0, .086), (-.068, .068), (-.084, .018)], PRI, .011, .027, both=True, rim=DARK, steps=[([(-.036, -.018), (.0, -.032), (.036, -.018), (.050, .020), (.040, .048), (.0, .060), (-.040, .048), (-.050, .020)], .0035)], glows=[([(-.050, .054), (.0, .070), (.050, .054)], .0026)], bolts=[(.0, -.004, .006)], tris=3000)
    s.plate('shoulder_lame1', 'arm', s.arm, out, [(-.064, .076), (.0, .092), (.064, .076), (.062, .104), (.0, .122), (-.062, .104)], SEC, .008, .019, both=True, tris=900)
    s.plate('shoulder_lame2', 'arm', s.upper, out, [(-.056, .112), (.0, .128), (.056, .112), (.052, .150), (.0, .172), (-.052, .150)], DARK, .006, .016, both=True, cuts=[([(-.05, .134), (0, .150), (.05, .134)], .0014)], tris=900)
    s.plate('arm_inner', 'arm', s.upper, Limb(A, E, (-.2, 1, 0), .045), [(-.026, .110), (.026, .110), (.030, .200), (.0, .216), (-.030, .200)], DARK, .005, .0125, both=True, slots=[([(-.012, .135+.016*i), (.012, .135+.016*i)], .005) for i in range(4)], tris=700)
    s.plate('arm_elbow', 'fore', s.elbow, Limb(E-H.unit(E-A)*.05, E+H.unit(E-A)*.05, (.15, -1, .1), .042), [(-.024, .020), (.0, .008), (.024, .020), (.030, .050), (.020, .082), (.0, .092), (-.020, .082), (-.030, .050)], SEC, .008, .021, both=True, rim=DARK, bolts=[(0, .05, .008)], tris=900)
    L = float(np.linalg.norm(W-E))
    f = Limb(E, W, (.72, -.45, .53), .040)
    s.plate('arm_gauntlet', 'fore', s.fore, f, [(-.040, .058), (.0, .040), (.040, .058), (.060, .110), (.050, L-.030), (.030, L-.012), (-.030, L-.012), (-.050, L-.030), (-.060, .110)], PRI, .007, .019, both=True, rim=DARK,
            steps=[([(-.022, .075), (.022, .075), (.028, .120), (.018, L-.040), (-.018, L-.040), (-.028, .120)], .0060)], cuts=[([(-.055, .130), (-.028, .150)], .0016), ([(.055, .130), (.028, .150)], .0016)], glows=[([(0, .092), (0, .140)], .0028)], slots=[([(-.010, .165+.011*i), (.010, .165+.011*i)], .0042) for i in range(3)], tris=3000)
    s.plate('arm_under', 'fore', s.fore, Limb(E, W, (-.72, .45, -.53), .040), [(-.032, .070), (.032, .070), (.034, .140), (.024, L-.030), (-.024, L-.030), (-.034, .140)], SEC, .006, .015, both=True, cuts=[([(-.03, .130), (.0, .144), (.03, .130)], .0016)], tris=900)
    s.plate('arm_cuff', 'fore', s.fore, f, [(-.2, L-.016), (.2, L-.016), (.2, L-.001), (-.2, L-.001)], DARK, .004, .0145, both=True, tris=900)
    # hand: back plate and one shell per finger joint
    back_ = Limb(W, hd['fing_r'], (.80, .0, .60), .030)
    s.plate('hand_back', 'hand', s.hand, back_, [(-.026, .012), (.026, .012), (.034, .050), (.030, .078), (-.030, .078), (-.034, .050)], PRI, .0035, .0115, both=True, bevel=.004, cuts=[([(-.010, .02), (-.012, .078)], .0014), ([(.010, .02), (.012, .078)], .0014)], h=.0022, tris=900)
    kn = [(hd[f'f{i}a_r'], hd[f'f{i}b_r']) for i in (1, 2, 3, 4)]
    up = H.unit(np.array([.80, 0, .60]))
    s.solid('hand_knuckles', 'hand', [(lambda p: np.min([smax(smax(s.hand(p)-.0075, .002-s.hand(p), .0015), smax(length(p-(a*.7+b*.3+up*.008).astype(np.float32))-.0125, -(p-(a*.5+b*.5).astype(np.float32))@up.astype(np.float32), .002), .002) for a, b in kn], 0), (.49, -.07, .87), (.60, .08, .99), DARK, 900, .0020)], both=True)


def legs(s):
    hd = s.hd
    tr = s.trunk
    z = lambda p: p[..., 2]
    Hp, K, Fo = hd['thigh_r'], hd['shin_r'], hd['foot_r']
    s.solid('belt_ring', 'hips', [(lambda p: smax(shell(tr(p), .006, .0165, .003), np.abs(z(p)-1.046-.10*p[..., 1])-.014, .004), (-.21, -.16, .99), (.21, .18, 1.10), DARK, 2600, .0030)])
    yb = [0.]
    q = np.array([[0, .10, 1.050]], np.float32)
    for _ in range(40):
        q[0, 1] -= tr(q)[0]*.8
    y = float(q[0, 1])
    s.solid('belt_clasp', 'hips', [(lambda p: smin(box(sym(p), (0, y+.016, 1.052), (.024, .008, .017), .005), box(sym(p), (.026, y+.012, 1.052), (.012, .007, .010), .003), .003), (-.06, y-.01, 1.02), (.06, y+.05, 1.09), METAL, 700, .0020), (lambda p: box(p, (0, y+.0245, 1.052), (.011, .0022, .0045), .001), (-.03, y, 1.03), (.03, y+.04, 1.07), CORE, 160, .0014)])
    s.plate('belt_front', 'hips', tr, fronts, [(-.05, 1.022), (.040, 1.026), (.050, 1.004), (.026, .940), (.012, .905), (-.05, .905)], DARK, .006, .017, cuts=[([(-.05, .985), (.0, .980), (.044, .998)], .0016)], tris=900)
    s.plate('belt_tasset', 'hips', tr, side, [(-.066, 1.022), (.050, 1.030), (.074, .985), (.060, .925), (.018, .872), (-.030, .880), (-.074, .950)], PRI, .010, .024, both=True, rim=DARK, steps=[([(-.046, 1.004), (.036, 1.010), (.052, .980), (.040, .934), (.012, .900), (-.020, .906), (-.052, .955)], .0032)], cuts=[([(-.05, .962), (.0, .950), (.05, .972)], .0016)], glows=[([(-.026, .988), (.020, .992)], .0026)], bolts=[(.006, .918, .005)], tris=2200)
    s.plate('belt_rear', 'hips', tr, back, [(.012, 1.020), (.070, 1.026), (.092, .990), (.080, .945), (.040, .925), (.014, .950)], DARK, .006, .015, both=True, cuts=[([(.012, .985), (.050, .972), (.09, .985)], .0016)], tris=900)
    t = Limb(Hp, K, (.42, .90, 0), .072)
    L = float(np.linalg.norm(K-Hp))
    s.plate('leg_cuisse', 'thigh', s.thigh, t, [(-.060, .100), (.010, .080), (.078, .098), (.092, .175), (.076, .310), (.040, .360), (-.034, .360), (-.068, .310), (-.080, .175)], PRI, .007, .0195, both=True, rim=DARK,
            steps=[([(-.034, .128), (.008, .115), (.048, .128), (.056, .180), (.044, .280), (.022, .312), (-.018, .312), (-.040, .280), (-.048, .180)], .0035)], cuts=[([(-.064, .215), (.0, .240), (.074, .215)], .0016)], glows=[([(-.026, .286), (.0, .296), (.028, .286)], .0026)], bolts=[(-.034, .146, .0045), (.044, .146, .0045)], tris=3000)
    s.plate('leg_outer', 'thigh', s.thigh, Limb(Hp, K, (1, -.35, 0), .072), [(-.046, .120), (.030, .120), (.034, .200), (.022, .310), (-.030, .310), (-.050, .200)], DARK, .006, .015, both=True, slots=[([(-.018, .160+.018*i), (.018, .160+.018*i)], .0058) for i in range(5)], tris=1300)
    kn = Limb(K-H.unit(Fo-K)*.06, K+H.unit(Fo-K)*.06, (.05, 1, 0), .058)
    s.plate('leg_knee', 'shin', s.leg, kn, [(-.034, .010), (.0, -.004), (.034, .010), (.044, .050), (.030, .098), (.0, .116), (-.030, .098), (-.044, .050)], SEC, .010, .026, both=True, rim=DARK, steps=[([(-.018, .026), (.0, .016), (.018, .026), (.024, .050), (.016, .078), (.0, .090), (-.016, .078), (-.024, .050)], .004)], tris=1300)
    g = Limb(K, Fo, (.08, 1, 0), .050)
    L = float(np.linalg.norm(Fo-K))
    s.plate('leg_greave', 'shin', s.shin, g, [(-.034, .066), (.0, .050), (.034, .066), (.052, .120), (.048, .240), (.036, L-.040), (.0, L-.026), (-.036, L-.040), (-.048, .240), (-.052, .120)], PRI, .007, .019, both=True, rim=DARK, ridge=([(0, .06), (0, L-.03)], .022, .0055),
            cuts=[([(-.05, .160), (-.020, .178), (.0, .182), (.020, .178), (.05, .160)], .0016)], glows=[([(-.031, .200), (-.026, .300)], .0026), ([(.031, .200), (.026, .300)], .0026)], tris=3000)
    s.plate('leg_calf', 'shin', s.shin, Limb(K, Fo, (.1, -1, 0), .055), [(-.040, .050), (.040, .050), (.054, .110), (.044, .220), (.018, .285), (-.018, .285), (-.044, .220), (-.054, .110)], SEC, .007, .018, both=True, rim=DARK, steps=[([(-.020, .075), (.020, .075), (.024, .130), (.014, .215), (-.014, .215), (-.024, .130)], -.0035)], slots=[([(-.011, .100+.016*i), (.011, .100+.016*i)], .0055) for i in range(6)], tris=2000)
    ft = lambda p: smin(B.foot(p), s.shin(p), .02)
    s.solid('boot_upper', 'foot', [
        (lambda p: smax(smax(shell(ft(p), .002, .012, .003), np.maximum(z(p)-.158-.25*np.clip(-p[..., 1], -.05, .1), .016-z(p)), .005), smax(p[..., 1]-.090, -(np.abs(z(p)-.098-.25*p[..., 1])-.0010), .001), .003), (.03, -.14, -.02), (.2, .14, .22), PRI, 2200, .0030),
        (lambda p: smax(shell(ft(p), .008, .0165, .003), np.abs(z(p)-.142-.25*np.clip(-p[..., 1], -.05, .1))-.0085, .003), (.03, -.14, .08), (.2, .14, .22), DARK, 800, .0026),
        (lambda p: smax(shell(ft(p), .008, .0175, .003), np.maximum(np.abs(p[..., 1]-.030+.55*(z(p)-.07))-.012, .03-z(p)), .003), (.03, -.10, .0), (.2, .14, .2), SEC, 700, .0026)], both=True)
    s.plate_toe = None
    s.solid('boot_toe', 'toe', [(lambda p: smax(shell(B.foot(p), .001, .0115, .003), np.maximum(.094-p[..., 1], .014-z(p)), .003), (.04, .06, -.02), (.2, .24, .1), PRI, 900, .0028)], both=True)
    s.solid('boot_sole', 'foot', [(lambda p: smax(smax(smin(cone(p*V(1, 1, 0), (.110, -.052, 0), (.110, -.03, 0), .049, .049), cone(p*V(1, 1, 0), (.110, -.03, 0), (.116, .06, 0), .045, .050), .01), np.maximum(np.abs(z(p)-.006)-.014, p[..., 1]-.092), .003), .0035-np.abs(((p[..., 1]) % .024)-.012)-np.clip(z(p)+.004, 0, 1)*3, .001), (.03, -.13, -.03), (.2, .12, .05), DARK, 900, .0030)], both=True)
    s.solid('boot_front', 'toe', [(lambda p: smax(cone(p*V(1, 1, 0), (.114, .08, 0), (.118, .125, 0), .050, .050), np.maximum(np.abs(z(p)-.006)-.013, .095-p[..., 1]), .003), (.04, .07, -.03), (.2, .2, .05), DARK, 400, .0032)], both=True)


def wings(s, by):
    """Three slim blades per side. The game folds and spreads them around their pivots."""
    for i in range(3):
        L = (.70, .60, .47)[i]
        a = np.radians((36, 12, -14)[i])
        d = V(np.cos(a), -.30, np.sin(a))
        d = d/np.linalg.norm(d)
        n = np.cross(d, V(0, 1, 0))
        n /= np.linalg.norm(n)
        u = np.cross(n, d)
        O = V(.092, by-.026, 1.425-.040*i)
        R = np.stack([d, n, u], 1).astype(np.float32)

        def loc(p, O=O, R=R):
            q = (p-O)@R
            return q[..., 0], q[..., 1], q[..., 2]

        def blade(p, L=L, m=0., t0=0., t1=1., thick=.0052, lo=-1., hi=1.):
            x, y, z = loc(p)
            t = np.clip(x/L, 0, 1)
            w = .036*(1-t**2.4*.90)*(.55+.45*ramp(0, .25, t))
            c = -.034*t*t                                              # swept back
            e = np.maximum(y-c-w*hi, c+w*lo-y)
            return smax(smax(e+m, np.abs(z)-thick*(1-.55*t)*np.clip(1.15-((y-c)/w)**2*.75, .25, 1), .003), np.maximum(L*t0-x, x-L*t1), .003)
        e = O+d*L
        lo, hi = np.minimum(O, e)-.06, np.maximum(O, e)+.06
        parts = [s._mesh(lambda p: blade(p, t0=.10, lo=-.38), lo, hi, .0030, 1500, (PRI, SEC, PRI)[i]),
                 s._mesh(lambda p: blade(p, t0=.06, t1=.90, lo=-1., hi=-.46), lo, hi, .0030, 900, DARK),
                 s._mesh(lambda p: np.maximum(blade(p, t0=.14, t1=.86, thick=.0074, lo=-.455, hi=-.375), -1), lo, hi, .0020, 500, GLOW),
                 s._mesh(lambda p, O=O: smin(cylinder(p, O-(n*.013), O+(n*.013), .0165, .003), cone(p, O, O+d*.075, .012, .007), .006), O-.05, O+.10, .0026, 700, DARK),
                 s._mesh(lambda p, O=O: cylinder(p, O-(n*.0155), O+(n*.0155), .0075, .001), O-.03, O+.03, .0020, 260, METAL)]
        if parts[2]:
            nx.mask(parts[2], 1)
        ob = nx.join([p for p in parts if p])
        lf = nx.mirror(ob)
        s.m.add(ob, f'chest__wing_{i}_r', pivot=tuple(map(float, O)))
        s.m.add(lf, f'chest__wing_{i}_l', pivot=tuple(map(float, O*V(-1, 1, 1))))


def weapons(s, by, big=1.):
    """Overdrive hardware: shoulder cannons and forearm blades."""
    k = big
    R = V(.112, by+.010, 1.535)
    can = lambda p: smin(box(p, R+V(0, .010, 0), (.019*k, .058*k, .020*k), .006), box(p, R+V(0, .075*k, .002), (.012*k, .045*k, .012*k), .004), .006)
    s.solid('weapon_cannon', 'chest', [
        (lambda p: smax(can(p), -np.maximum(np.abs(p[..., 1]-R[1]-.012)-.0012, -can(p)-.004), .001), (.04, by-.08, 1.47), (.18, by+.18, 1.60), PRI, 1400, .0028),
        (lambda p: smax(cylinder(p, R+V(0, .10*k, .002), R+V(0, .185*k, .002), .0088*k, .001), -cylinder(p, R+V(0, .16*k, .002), R+V(0, .22*k, .002), .0055*k), .001), (.07, by, 1.50), (.16, by+.24, 1.58), DARK, 500, .0020),
        (lambda p: np.min([torus(p, R+V(0, (.118+.018*i)*k, .002), .0095*k, .0022, 1) for i in range(3)], 0), (.07, by, 1.50), (.16, by+.24, 1.58), METAL, 500, .0018),
        (lambda p: cone(p, R+V(0, -.01, -.015), V(.092, by-.01, 1.47), .009, .012), (.05, by-.05, 1.44), (.15, by+.05, 1.55), DARK, 260, .0030),
        (lambda p: box(p, R+V(0, .010, .0205*k), (.0035, .036*k, .0018), .0006), (.07, by-.06, 1.52), (.15, by+.10, 1.59), GLOW, 160, .0016)], both=True)
    E, W = s.hd['fore_r'].astype(np.float32), s.hd['hand_r'].astype(np.float32)
    fd = (W-E)/np.linalg.norm(W-E)
    o = H.unit(np.array([.72, -.45, .53]))
    o = (o-fd*(o@fd))
    o = (o/np.linalg.norm(o)).astype(np.float32)
    sd = np.cross(fd, o).astype(np.float32)

    def fb(p, m=0., lo=-1.):
        q = p-(E+fd*.11+o*.055)
        x, y, z = q@fd, q@sd, q@o
        t = np.clip(x/.36, 0, 1)
        w = .019*(1-t**3*.92)
        c = .016*t*t
        return smax(smax(np.maximum(y-c-w, c+w*lo-y)+m, np.abs(z)-.0030*np.clip(1.15-((y-c)/w)**2, .12, 1), .001), np.maximum(-x, x-.36), .002)
    lo, hi = np.minimum(E, E+fd*.5)-.09, np.maximum(E, E+fd*.5)+.09
    s.solid('weapon_blade', 'fore', [(lambda p: fb(p, lo=-.35), lo, hi, METAL, 900, .0024), (lambda p: fb(p, lo=-1.)+np.where(1, 0, 0) if False else np.maximum(fb(p), -(fb(p, lo=-.42))), lo, hi, GLOW, 500, .0022), (lambda p: box((p-(E+fd*.125+o*.046))@np.stack([sd, o, fd], 1), (0, 0, 0), (.013, .010, .030), .003), lo, hi, DARK, 300, .0028)], both=True)


# ---------------------------------------------------------------- BASALT: siege suit
class Grown:
    """A field lifted outwards and blended with extra volume."""

    def __init__(self, base, by, *more):
        self.v, self.base, self.by, self.more = base.v+0., base, by, more

    def __call__(self, p):
        d = self.base(p)-self.by
        for f, k in self.more:
            d = smin(d, f(p), k)
        return d


def basalt():
    s = Suit('basalt')
    hd = s.hd
    s.undersuit(.006)
    A, E, W = hd['arm_r'], hd['fore_r'], hd['hand_r']
    Hp, K, Fo = hd['thigh_r'], hd['shin_r'], hd['foot_r']
    z = lambda p: p[..., 2]
    C = Grown(s.chest, .012, (lambda p: box(sym(p), (0, .012, 1.372), (.135, .088, .085), .05), .05))
    T = Grown(s.trunk, .010)
    # ---- torso: one thick slab per side, reactor grille, rows of girders
    s.plate('chest_slab', 'chest', C, front, [(.034, 1.462), (.120, 1.476), (.176, 1.440), (.182, 1.352), (.150, 1.286), (.060, 1.262), (.034, 1.290)], PRI, .006, .032, bevel=.011, both=True, rim=DARK,
            steps=[([(.056, 1.446), (.116, 1.456), (.152, 1.428), (.155, 1.385), (.056, 1.385)], .0060), ([(.056, 1.350), (.150, 1.350), (.128, 1.300), (.064, 1.284)], -.0050)], cuts=[([(.030, 1.368), (.185, 1.368)], .0034)], slots=[([(.074, 1.336-.013*i), (.136-.007*i, 1.336-.013*i)], .0056) for i in range(3)], bolts=[(.070, 1.434, .006), (.138, 1.434, .006), (.070, 1.398, .006), (.140, 1.398, .006)], tris=3600)
    q = np.array([[0, .12, 1.36]], np.float32)
    for _ in range(40):
        q[0, 1] -= C(q)[0]*.8
    y = float(q[0, 1])
    s.solid('chest_core', 'chest', [
        (lambda p: smax(box(p, (0, y+.012, 1.366), (.030, .024, .074), .010), -box(p, (0, y+.036, 1.366), (.019, .016, .060), .005), .003), (-.05, y-.03, 1.27), (.05, y+.06, 1.46), DARK, 1500, .0026),
        (lambda p: box(p, (0, y+.021, 1.366), (.0185, .004, .0585), .002), (-.04, y, 1.29), (.04, y+.05, 1.44), CORE, 300, .0026),
        (lambda p: np.min([box(p, (0, y+.030, 1.366+.0195*i), (.020, .0045, .0036), .001, (18, 0, 0)) for i in (-2, -1, 0, 1, 2)], 0), (-.04, y, 1.29), (.04, y+.06, 1.44), METAL, 700, .0018)])
    for i, (h, w) in enumerate(((1.226, .098), (1.166, .094), (1.106, .100))):
        s.plate(f'belt_abs{i}', 'spine', T, fronts, [(-.05, h+.018), (w, h+.034), (w+.018, h+.010), (w+.008, h-.022), (.020, h-.034), (-.05, h-.034)], DARK if i % 2 else PRI, .004, .021, bevel=.009, rim=METAL if i == 1 else DARK, cuts=[([(.034, h+.05), (.034, h-.05)], .0030)], tris=1500)
    s.plate('chest_flank', 'chest', T, side, [(-.070, 1.310), (.030, 1.310), (.036, 1.205), (-.060, 1.200)], DARK, .004, .020, both=True, slots=[([(-.050, 1.290-.022*i), (.018, 1.290-.022*i)], .0065) for i in range(4)], tris=1300)
    ring = lambda p: p[..., 2]-1.512+.50*(p[..., 1]-.02)-.10*np.abs(p[..., 0])
    s.solid('chest_collar', 'chest', [
        (lambda p: smax(shell(s.torso(p), .030, .056, .006), np.abs(ring(p))-.034, .008), (-.18, -.17, 1.38), (.18, .20, 1.62), PRI, 3600, .0036),
        (lambda p: smax(shell(s.torso(p), .018, .050, .004), np.abs(ring(p)-.010)-.034, .005), (-.18, -.17, 1.38), (.18, .20, 1.62), DARK, 1800, .0036)])
    heavy_helmet(s)
    # ---- back: reactor hump with stacks
    by = -.135
    hump = lambda p: smin(box(sym(p), (0, by-.030, 1.392), (.090, .052, .092), .030), box(sym(p), (.112, by-.026, 1.372), (.034, .044, .078), .018), .016)
    s.plate('back_plate', 'chest', T, backs, [(-.05, 1.478), (.120, 1.462), (.160, 1.400), (.140, 1.300), (.080, 1.232), (-.05, 1.232)], DARK, .004, .024, bevel=.009, tris=2600)
    s.solid('back_pack', 'chest', [
        (lambda p: smax(smax(hump(p), -np.maximum(np.minimum(np.abs(z(p)-1.432), np.abs(np.abs(p[..., 0])-.080))-.0016, -hump(p)-.005), .001), -box(p, (0, by-.090, 1.372), (.050, .020, .036), .006), .003), (-.18, by-.12, 1.26), (.18, by+.05, 1.52), PRI, 5200, .0034),
        (lambda p: np.min([box(p, (0, by-.076, 1.396-.016*i), (.046, .006, .0040), .001, (-20, 0, 0)) for i in range(4)], 0), (-.07, by-.10, 1.32), (.07, by-.05, 1.42), METAL, 900, .0022),
        (lambda p: box(p, (0, by-.0715, 1.372), (.048, .002, .034), .001), (-.07, by-.09, 1.32), (.07, by-.05, 1.42), GLOW, 200, .0030)])
    s.solid('back_stack', 'chest', [
        (lambda p: smax(cone(p, (.086, by-.030, 1.46), (.106, by-.052, 1.560), .024, .021), -cone(p, (.100, by-.045, 1.53), (.112, by-.060, 1.60), .015, .017), .002), (.04, by-.11, 1.42), (.16, by+.03, 1.60), DARK, 1100, .0026),
        (lambda p: np.min([torus(p, (.086+.020*t, by-.030-.022*t, 1.46+.10*t), .0245-.002*t, .0030) for t in (.45, .70, .97)], 0), (.04, by-.11, 1.42), (.16, by+.03, 1.60), METAL, 900, .0020)], both=True)
    N0, N1 = V(.088, by-.034, 1.306), V(.096, by-.052, 1.222)
    s.solid('back_nozzle', 'chest', [
        (lambda p: smax(cone(p, N0, N1, .030, .037), -cone(p, N0+(N1-N0)*.5, N1+(N1-N0)*.5, .022, .037), .003), (.03, by-.13, 1.17), (.16, by+.03, 1.36), DARK, 1200, .0030),
        (lambda p: np.minimum(torus(p-N1+(N1-N0)*.06, (0, 0, 0), .0368, .0042), torus(p-N0-(N1-N0)*.4, (0, 0, 0), .0335, .0034)), (.03, by-.13, 1.17), (.16, by+.03, 1.36), METAL, 700, .0026),
        (lambda p: cone(p, N0+(N1-N0)*.56, N0+(N1-N0)*.68, .023, .025), (.04, by-.11, 1.20), (.15, by+.02, 1.34), GLOW, 200, .0030)], both=True)
    for i in range(5):
        h = 1.212-.044*i
        s.plate(f'back_spine{i}', 'chest' if i == 0 else 'spine', T, backs, [(-.05, h+.019), (.060, h+.019), (.080, h+.002), (.060, h-.017), (-.05, h-.017)], DARK if i % 2 else PRI, .003, .020, bevel=.008, tris=700)
    # ---- arms: block shoulders with a missile lid, piston forearms, fists
    out = Limb(A, E, (.72, 0, .70), .085)
    S = Grown(s.arm, .016, (lambda p: box(p, (.215, -.012, 1.462), (.050, .062, .036), .026, (0, 38, 0)), .03))
    s.plate('shoulder_cap', 'arm', S, out, [(-.080, -.050), (.080, -.050), (.100, -.010), (.092, .062), (.050, .092), (-.050, .092), (-.092, .062), (-.100, -.010)], PRI, .004, .032, bevel=.012, both=True, rim=DARK,
            steps=[([(-.052, -.032), (.052, -.032), (.062, .0), (.054, .048), (.030, .066), (-.030, .066), (-.054, .048), (-.062, .0)], .0075)], cuts=[([(.0, -.032), (.0, .066)], .0030), ([(-.058, .018), (.058, .018)], .0030)], bolts=[(-.034, -.008, .0065), (.034, -.008, .0065), (-.030, .042, .0065), (.030, .042, .0065)], glows=[([(-.066, .080), (-.040, .083)], .0036), ([(.066, .080), (.040, .083)], .0036)], h=.0027, tris=4200)
    U = Grown(s.upper, .010)
    s.plate('shoulder_lame', 'arm', U, out, [(-.090, .092), (.090, .092), (.084, .142), (.0, .160), (-.084, .142)], DARK, .003, .021, bevel=.008, both=True, cuts=[([(-.088, .118), (.088, .118)], .0030)], tris=1500)
    s.plate('arm_inner', 'arm', U, Limb(A, E, (-.2, 1, 0), .052), [(-.030, .120), (.030, .120), (.034, .215), (-.034, .215)], DARK, .002, .017, both=True, slots=[([(-.018, .140+.018*i), (.018, .140+.018*i)], .0062) for i in range(4)], tris=800)
    d = H.unit(W-E)
    L = float(np.linalg.norm(W-E))
    G = Grown(s.elbow, .012, (lambda p: cone(p, E+d*.075, E+d*(L-.045), .047, .054), .02))
    f = Limb(E, W, (.72, -.45, .53), .064)
    s.plate('arm_gauntlet', 'fore', G, f, [(-.110, .046), (.0, .026), (.110, .046), (.118, .090), (.112, L-.022), (.0, L-.004), (-.112, L-.022), (-.118, .090)], PRI, .002, .024, bevel=.010, both=True, rim=DARK,
            steps=[([(-.044, .062), (.044, .062), (.050, .110), (.040, L-.046), (-.040, L-.046), (-.050, .110)], .0085)], cuts=[([(-.12, .120), (-.050, .120)], .0032), ([(.12, .120), (.050, .120)], .0032)], slots=[([(-.024, .098+.017*i), (.024, .098+.017*i)], .0068) for i in range(5)], bolts=[(-.082, .072, .006), (.082, .072, .006), (-.080, L-.044, .006), (.080, L-.044, .006)], h=.0027, tris=4600)
    s.plate('arm_under', 'fore', G, Limb(E, W, (-.72, .45, -.53), .064), [(-.070, .054), (.070, .054), (.072, L-.030), (-.072, L-.030)], DARK, .0, .018, bevel=.008, both=True, cuts=[([(0, .05), (0, L-.03)], .0030)], tris=1300)
    s.plate('arm_elbow', 'fore', Grown(s.elbow, .008), Limb(E-d*.05, E+d*.05, (.15, -1, .1), .050), [(-.034, .008), (.034, .008), (.040, .050), (.030, .092), (-.030, .092), (-.040, .050)], METAL, .004, .026, both=True, rim=DARK, bolts=[(0, .05, .012)], tris=1100)
    X = np.cross(d, H.unit(np.array([.72, -.45, .53])))
    s.solid('arm_piston', 'fore', [(lambda p: np.min([cylinder(p, E+X*k_*.052-d*.030, E+X*k_*.060+d*.060, .0080, .002) for k_ in (-1, 1)], 0), E-.13, E+.13, METAL, 700, .0024), (lambda p: np.min([cylinder(p, E+X*k_*.056+d*.022, E+X*k_*.063+d*.085, .0125, .003) for k_ in (-1, 1)], 0), E-.14, E+.14, DARK, 700, .0026)], both=True)
    b_ = Limb(W, hd['fing_r'], (.80, .0, .60), .034)
    HH = Grown(s.hand, .003)
    s.plate('hand_back', 'hand', HH, b_, [(-.034, .008), (.034, .008), (.044, .046), (.040, .082), (-.040, .082), (-.044, .046)], PRI, .001, .0185, both=True, bevel=.006, steps=[([(-.020, .022), (.020, .022), (.024, .062), (-.024, .062)], .004)], bolts=[(0, .042, .006)], tris=1100)
    up = H.unit(np.array([.80, 0, .60]))
    s.solid('hand_knuckles', 'hand', [(lambda p: np.min([box((p-(hd[f'f{i}a_r']*.75+hd[f'f{i}b_r']*.25+up*.012).astype(np.float32))@np.stack([H.unit(np.cross(up, d)), up, H.unit(np.cross(H.unit(np.cross(up, d)), up))], 1).astype(np.float32), (0, 0, 0), (.0085, .0085, .0125), .004) for i in (1, 2, 3, 4)], 0), (.49, -.08, .87), (.62, .09, 1.0), METAL, 1000, .0020)], both=True)
    # ---- hips and legs
    s.solid('belt_ring', 'hips', [(lambda p: smax(smax(shell(T(p), .0, .020, .004), np.abs(z(p)-1.040-.08*p[..., 1])-.024, .007), -np.maximum(np.abs(np.abs(p[..., 0])-.070)-.0018, .012-T(p)), .001), (-.24, -.19, .97), (.24, .21, 1.12), PRI, 3600, .0034)])
    q = np.array([[0, .12, 1.046]], np.float32)
    for _ in range(40):
        q[0, 1] -= T(q)[0]*.8
    y = float(q[0, 1])
    s.solid('belt_clasp', 'hips', [(lambda p: box(sym(p), (0, y+.020, 1.046), (.040, .012, .024), .007), (-.06, y-.01, 1.00), (.06, y+.06, 1.10), METAL, 700, .0026), (lambda p: np.min([box(p, (x, y+.032, 1.046), (.0055, .0022, .013), .001) for x in (-.018, 0, .018)], 0), (-.04, y, 1.01), (.04, y+.06, 1.08), CORE, 300, .0018)])
    s.plate('belt_front', 'hips', T, fronts, [(-.05, 1.012), (.056, 1.012), (.060, .985), (.036, .905), (.024, .862), (-.05, .862)], DARK, .002, .024, bevel=.009, cuts=[([(-.05, .950), (.05, .950)], .0030)], bolts=[(.022, .984, .006)], tris=1300)
    s.plate('belt_tasset', 'hips', Grown(s.trunk, .018), side, [(-.092, 1.016), (.082, 1.020), (.100, .960), (.080, .860), (-.080, .850), (-.104, .950)], PRI, .0, .028, bevel=.010, both=True, rim=DARK, steps=[([(-.066, .996), (.058, 1.0), (.070, .958), (.058, .886), (-.058, .878), (-.076, .950)], .006)], cuts=[([(-.10, .940), (.10, .945)], .0032)], bolts=[(-.044, .978, .0065), (.040, .980, .0065)], slots=[([(-.030, .918-.014*i), (.030, .920-.014*i)], .0055) for i in range(2)], tris=2800)
    s.plate('belt_rear', 'hips', T, backs, [(-.05, 1.010), (.080, 1.014), (.100, .975), (.080, .912), (-.05, .925)], DARK, .002, .022, bevel=.008, tris=1500)
    TH = Grown(s.thigh, .012)
    t = Limb(Hp, K, (.45, .90, 0), .088)
    L = float(np.linalg.norm(K-Hp))
    s.plate('leg_cuisse', 'thigh', TH, t, [(-.080, .120), (.100, .110), (.118, .180), (.110, .335), (.070, .372), (-.058, .372), (-.088, .335), (-.094, .180)], PRI, .002, .028, bevel=.011, both=True, rim=DARK, steps=[([(-.050, .142), (.066, .136), (.078, .180), (.070, .310), (.044, .336), (-.034, .336), (-.056, .310), (-.062, .180)], .0075)], cuts=[([(-.10, .228), (.12, .228)], .0032)], bolts=[(-.036, .166, .0065), (.050, .162, .0065), (-.030, .306, .0065), (.044, .306, .0065)], h=.0027, tris=3800)
    s.plate('leg_ham', 'thigh', TH, Limb(Hp, K, (-.2, -1, 0), .080), [(-.070, .150), (.070, .150), (.066, .330), (-.066, .330)], DARK, .0, .017, bevel=.008, both=True, slots=[([(-.040, .180+.022*i), (.040, .180+.022*i)], .0068) for i in range(6)], tris=1500)
    u = H.unit(Fo-K)
    s.plate('leg_knee', 'shin', Grown(s.leg, .012), Limb(K-u*.07, K+u*.07, (.05, 1, 0), .068), [(-.050, .010), (.050, .010), (.062, .068), (.046, .134), (-.046, .134), (-.062, .068)], METAL, .006, .036, bevel=.011, both=True, rim=DARK, steps=[([(-.028, .034), (.028, .034), (.034, .068), (.026, .108), (-.026, .108), (-.034, .068)], .006)], tris=1700)
    SH = Grown(s.shin, .014, (lambda p: cone(p, (.108, -.018, .36), (.111, -.014, .17), .058, .066), .03))
    L = float(np.linalg.norm(Fo-K))
    s.plate('leg_greave', 'shin', SH, Limb(K, Fo, (.08, 1, 0), .075), [(-.090, .070), (.0, .052), (.090, .070), (.104, .130), (.110, L-.050), (.0, L-.026), (-.110, L-.050), (-.104, .130)], PRI, .0, .025, bevel=.010, both=True, rim=DARK, steps=[([(-.040, .088), (.040, .088), (.050, .150), (.042, L-.080), (-.042, L-.080), (-.050, .150)], .0085)], cuts=[([(-.12, .215), (-.050, .215)], .0032), ([(.12, .215), (.050, .215)], .0032)], glows=[([(-.020, .130), (-.020, .250)], .0036), ([(.020, .130), (.020, .250)], .0036)], bolts=[(-.075, .105, .006), (.075, .105, .006), (-.078, L-.082, .006), (.078, L-.082, .006)], h=.0027, tris=4200)
    s.plate('leg_calf', 'shin', SH, Limb(K, Fo, (.1, -1, 0), .075), [(-.080, .070), (.080, .070), (.082, .290), (.046, .350), (-.046, .350), (-.082, .290)], DARK, .0, .021, bevel=.009, both=True, slots=[([(-.036, .100+.021*i), (.036, .100+.021*i)], .0075) for i in range(8)], tris=2300)
    s.solid('boot_block', 'foot', [
        (lambda p: smax(smin(box(p, (.113, -.004, .062), (.064, .098, .056), .026), box(p, (.112, -.030, .124), (.066, .066, .032), .022), .016), -np.maximum(np.abs(z(p)-.092-.2*p[..., 1])-.0016, -1.), .001) if False else smin(box(p, (.113, -.004, .062), (.064, .098, .056), .026), box(p, (.112, -.030, .124), (.066, .066, .032), .022), .016), (.02, -.14, -.02), (.21, .13, .19), PRI, 2600, .0036),
        (lambda p: box(p, (.113, .000, .008), (.071, .106, .016), .006), (.02, -.14, -.03), (.21, .13, .05), DARK, 800, .0036),
        (lambda p: smax(box(p, (.113, .046, .100), (.050, .018, .040), .008, (-34, 0, 0)), -box(p, (.113, .075, .100), (.030, .010, .020), .003, (-34, 0, 0)), .002), (.04, -.02, .03), (.19, .14, .17), DARK, 700, .0030)], both=True)
    s.solid('boot_toe', 'toe', [(lambda p: box(p, (.116, .146, .044), (.060, .054, .036), .022), (.03, .07, -.02), (.21, .22, .11), PRI, 1100, .0032), (lambda p: box(p, (.116, .146, .008), (.066, .060, .015), .006), (.03, .07, -.03), (.21, .23, .05), DARK, 500, .0034)], both=True)
    # ---- siege hardware
    R = V(.172, by+.050, 1.600)
    s.solid('weapon_cannon', 'chest', [
        (lambda p: smin(box(p, R, (.036, .078, .032), .010), box(p, R+V(-.02, -.03, -.045), (.016, .024, .030), .006), .008), (.08, by-.10, 1.50), (.26, by+.22, 1.68), PRI, 1800, .0034),
        (lambda p: smax(np.min([cylinder(p, R+V(dx, .06, dz), R+V(dx, .180, dz), .0130, .002) for dx in (-.016, .016) for dz in (-.014, .014)], 0), -np.min([cylinder(p, R+V(dx, .15, dz), R+V(dx, .20, dz), .0085) for dx in (-.016, .016) for dz in (-.014, .014)], 0), .001), (.10, by+.05, 1.54), (.25, by+.26, 1.66), DARK, 1500, .0024),
        (lambda p: np.min([box(p, R+V(0, .082+.030*i, 0), (.034, .006, .031), .004) for i in range(3)], 0), (.10, by+.05, 1.54), (.25, by+.26, 1.66), METAL, 700, .0028),
        (lambda p: box(p, R+V(.0365, .0, .004), (.0018, .046, .006), .001), (.18, by-.02, 1.58), (.24, by+.13, 1.64), GLOW, 200, .0020)], both=True)
    return s


def heavy_helmet(s):
    """Low buried head: brow ridge, two slits, jaw block."""
    he = lambda p: smin(box(sym(p), (0, -.006, 1.655), (.080, .092, .076), .058), box(sym(p), (0, .044, 1.590), (.052, .050, .040), .026), .03)
    a, b = np.meshgrid(np.linspace(-np.pi, np.pi, 90), np.linspace(-1.5, 1.5, 60))
    d = np.stack([np.cos(b)*np.sin(a), np.cos(b)*np.cos(a), np.sin(b)], -1).reshape(-1, 3)
    t = np.full(len(d), .07)
    for _ in range(30):
        t -= he((V(0, 0, 1.64)+d*t[:, None]).astype(np.float32))*.8
    e = type('E', (), dict(v=V(0, 0, 1.64)+d*t[:, None], __call__=lambda _, p: he(p)))()
    floor = lambda p, f: smax(f, 1.546-p[..., 2], .004)
    s.solid('helmet_liner', 'head', [(lambda p: smax(shell(he(p), -.004, .006, .002), 1.548-p[..., 2], .003), (-.11, -.14, 1.52), (.11, .13, 1.76), DARK, 2200, .0038)])
    s.plate('helmet_shell', 'head', e, around, [(-.05, 1.694), (.060, 1.698), (.110, 1.700), (.138, 1.690), (.150, 1.640), (.160, 1.50), (.4, 1.50), (.4, 1.9), (-.05, 1.9)], PRI, .006, .019, bevel=.006, extra=floor, tris=4200, cuts=[([(.180, 1.52), (.180, 1.68), (.150, 1.74)], .0030)], slots=[([(.215, 1.640-.016*i), (.40, 1.640-.016*i)], .0065) for i in range(3)])
    s.plate('visor_glass', 'head', e, around, [(-.05, 1.684), (.112, 1.690), (.128, 1.680), (.118, 1.644), (.060, 1.636), (-.05, 1.634)], 'visor', .002, .008, bevel=.002, extra=floor, tris=900)
    s.plate('visor_brow', 'head', e, around, [(-.05, 1.700), (.060, 1.704), (.128, 1.708), (.146, 1.690), (.130, 1.676), (.060, 1.672), (-.05, 1.664)], PRI, .006, .031, bevel=.007, extra=floor, tris=1500)
    s.plate('visor_bar', 'head', e, around, [(-.05, 1.655), (.060, 1.660), (.120, 1.668), (.122, 1.656), (.060, 1.648), (-.05, 1.642)], DARK, .006, .016, bevel=.003, extra=floor, tris=700)
    s.plate('helmet_jaw', 'head', e, around, [(-.05, 1.632), (.050, 1.634), (.118, 1.644), (.142, 1.660), (.152, 1.600), (.150, 1.50), (-.05, 1.50)], PRI, .006, .024, bevel=.007, extra=floor, tris=2600, cuts=[([(.044, 1.65), (.040, 1.50)], .0030)], slots=[([(.0, 1.612-.013*i), (.026, 1.612-.013*i)], .0055) for i in range(4)], bolts=[(.106, 1.622, .006), (.106, 1.578, .006)])
    s.plate('helmet_crest', 'head', e, lambda p: (np.abs(p[..., 0]), -p[..., 1], 1.64-p[..., 2]), [(-.05, -.080), (.016, -.080), (.020, .0), (.016, .100), (-.05, .100)], DARK, .010, .026, bevel=.006, tris=900)
    s.solid('helmet_ear', 'head', [(lambda p: smax(cylinder(p, (.086, -.014, 1.626), (.114, -.014, 1.626), .030, .005), -cylinder(p, (.109, -.014, 1.626), (.13, -.014, 1.626), .019, .002), .001), (.07, -.06, 1.58), (.14, .03, 1.68), DARK, 800, .0026), (lambda p: cylinder(p, (.10, -.014, 1.626), (.1125, -.014, 1.626), .010, .002), (.08, -.04, 1.60), (.13, .01, 1.65), METAL, 300, .0020)], both=True)


# ---------------------------------------------------------------- output
VIEWS = [('a', (0, 0, .90), 4.6, 28, 4, (620, 1000), 62, 1), ('b', (0, .0, 1.42), 1.9, 24, 4, (900, 1000), 64, 0), ('c', (0, 0, .90), 4.6, 205, 6, (620, 1000), 62, 1)]


def show(s, tag, views=VIEWS):
    os.makedirs(SHOTS, exist_ok=True)
    for t, at, dist, yaw, pitch, size, lens, wing in views:
        fork = getattr(os, 'fork', None)                               # Windows has none: the pictures come one after the other
        if fork and fork():                                            # one copy of the process per picture
            continue
        hide = ('col_', 'chest__weapon', 'fore_r__weapon', 'fore_l__weapon')+(() if wing else ('chest__wing',))
        nx.preview('', target=at, dist=dist, yaw=yaw, pitch=pitch, size=size, lens=lens, samples=16, hide=hide, path=f'{SHOTS}{tag}_{t}.png')
        if fork:
            os._exit(0)
    for _ in views if hasattr(os, 'fork') else ():
        os.wait()


if __name__ == '__main__':
    kind = sys.argv[1]
    nx.reset()
    if '-lo' in sys.argv:
        Q = .22
    s = globals()[kind]()
    s.m.name = kind+('_lo' if Q < 1 else '')
    print('tris', s.m.name, s.m.tris(), len(s.m.nodes))
    if '-x' in sys.argv:
        s.m.export('heroes', ao_rays=24, ao_dist=.3, weights=s.weights, packed=True)
    if '-p' in sys.argv:
        show(s, kind)
