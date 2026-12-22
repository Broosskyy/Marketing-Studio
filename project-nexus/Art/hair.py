"""Hair from layered cards: guides are combed over the real head, strands gather into locks around them."""
import numpy as np
from scipy.spatial import cKDTree
import human as H
from skin import fbm, noise, smooth


class Head:
    """Distance queries against the head surface."""

    def __init__(self, fit):
        body = H.F[H.faces('body')]
        v = fit.v
        f = body[v[body][:, :, 2].min(1) > fit.head['neck'][2]-.05]
        c = v[f].mean(1)
        n = H.normals(v, body)
        # drop the inside of mouth, nose and eye sockets: their normals point back into the head
        mid = np.array([0, v[f][:, :, 1].mean()*0+fit.head['head'][1]+.01, fit.head['head'][2]+.075])
        self.mid = mid
        idx = np.unique(f)
        ok = ((v[idx]-mid)*n[idx]).sum(1) > 0
        idx = idx[ok]
        self.p = np.concatenate([v[idx], c[((c-mid)*n[f].mean(1)).sum(1) > 0]])
        self.n = np.concatenate([n[idx], (lambda q: q/np.linalg.norm(q, axis=1, keepdims=True))(n[f].mean(1)[((c-mid)*n[f].mean(1)).sum(1) > 0])])
        self.tree = cKDTree(self.p)
        self.faces, self.v = f, v
        self.eye = v[H.JOINTS_ALL['joint-r-eye']].mean(0)

    def query(self, q):
        d, i = self.tree.query(q, k=5)
        w = 1/np.maximum(d, 1e-4)**2
        w /= w.sum(1, keepdims=True)
        n = (self.n[i]*w[..., None]).sum(1)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        s = (((q[:, None]-self.p[i])*self.n[i]).sum(-1)*w).sum(1)
        return s, n

    def scalp(self, p, front=.060, temple=.030, nape=-.078, side=0.):
        """Positive inside the hairline (metres of margin)."""
        e = self.eye
        x, y, z = np.abs(p[:, 0]), p[:, 1]-self.mid[1], p[:, 2]-e[2]
        ang = np.degrees(np.arctan2(x, y))
        line = np.interp(ang, [0, 22, 40, 52, 63, 72, 84, 97, 110, 140, 180], [front, front-.004, front-.012, temple+.008, temple-.004, -.004, .012, .022, -.012, nape+.012, nape])+side
        return z-line


def roots(head, count, seed=1, **line):
    rng = np.random.default_rng(seed)
    f, v = head.faces, head.v
    t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    m = (a+b+c)/3
    n = np.cross(b-a, c-a)
    area = np.linalg.norm(n, axis=1)
    n /= np.maximum(area[:, None], 1e-12)
    ok = (head.scalp(m, **line) > -.002) & (((m-head.mid)*n).sum(1) > .02)
    pr = area*ok
    k = rng.choice(len(t), count*4, p=pr/pr.sum())
    r = np.sqrt(rng.random(count*4))
    s = rng.random(count*4)
    p = a[k]*(1-r)[:, None]+b[k]*(r*(1-s))[:, None]+c[k]*(r*s)[:, None]
    p = p[head.scalp(p, **line) > 0]
    # even out: keep points that are not too close to each other
    keep = []
    tree = cKDTree(p)
    dead = np.zeros(len(p), bool)
    rad = np.sqrt(area[ok].sum()*.5/count)*.72
    for i in range(len(p)):
        if dead[i]:
            continue
        keep.append(i)
        dead[tree.query_ball_point(p[i], rad)] = True
        if len(keep) >= count:
            break
    return p[keep]


def grow(head, p0, comb, length, steps=12, lift=.004, stiff=.80, gravity=.10, out=.6, layer=None, wave=0., seed=2, minimum=.0018):
    """Paths (n, steps+1, 3). comb(p, n, s) gives the wanted direction at the fraction s of the length."""
    rng = np.random.default_rng(seed)
    n = len(p0)
    P = np.zeros((n, steps+1, 3))
    P[:, 0] = p0
    _, nr = head.query(p0)
    P[:, 0] -= nr*.001
    layer = np.zeros(n) if layer is None else layer
    L = length if np.ndim(length) else np.full(n, float(length))
    d = nr*out+comb(p0, nr, 0.)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    ph = rng.random(n)*6.28
    for i in range(steps):
        s = (i+1)/steps
        c = comb(P[:, i], nr, s)
        d = d*stiff+c*(1-stiff)+np.array([0, 0, -1])*gravity*s
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        q = P[:, i]+d*(L/steps)[:, None]
        if np.ndim(wave) or wave:
            side = np.cross(d, nr)
            side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
            q += side*(np.cos(ph+s*wave_turns(L))*(L/steps)*wave*s)[:, None]
        dist, nr = head.query(q)
        want = minimum+(lift+layer)*np.minimum(1, s*2.2)
        push = np.maximum(want-dist, 0)
        near = dist < .05
        q += nr*(push*near)[:, None]
        e = q-P[:, i]
        e *= (L/steps/np.maximum(np.linalg.norm(e, axis=1), 1e-9))[:, None]
        P[:, i+1] = P[:, i]+e
        d = e/np.linalg.norm(e, axis=1, keepdims=True)
    return P


def wave_turns(L):
    return L*48


def gather(P, clumps, tight=.7, seed=3, twist=0.):
    """Pull strands towards the nearest guide strand, more at the tips."""
    rng = np.random.default_rng(seed)
    n, m = P.shape[:2]
    g = rng.permutation(n)[:clumps]
    j = max(1, m//3)
    key = np.concatenate([P[:, 0], P[:, j]], 1)
    _, i = cKDTree(key[g]).query(key)
    G = P[g][i]
    s = np.linspace(0, 1, m)[None, :, None]
    k = tight*s**1.1
    off = P[:, :1]-G[:, :1]
    return G*k+P*(1-k)+off*k*(1-s)*.9


def cards(P, head, width=.010, atlas=4, seed=4, tip=.25, curve=.22):
    """Ribbon mesh with three points across. Returns vertices, faces, uv per corner."""
    rng = np.random.default_rng(seed)
    n, m = P.shape[:2]
    T = np.gradient(P, axis=1)
    T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9)
    N = np.stack([head.query(P[:, j])[1] for j in range(m)], 1)
    N -= T*(N*T).sum(2, keepdims=True)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    roll = rng.normal(0, .30, n)[:, None, None]
    S = np.cross(T, N)
    S2 = S*np.cos(roll)+N*np.sin(roll)
    N2 = N*np.cos(roll)-S*np.sin(roll)
    s = np.linspace(0, 1, m)[None, :, None]
    w = (width if np.ndim(width) else np.full(n, width))[:, None, None]*(.72+.42*np.sin(np.pi*np.minimum(s*1.1+.15, 1)))*(1-(1-tip)*s**2.4)
    V = np.stack([P-S2*w*.5-N2*w*curve, P, P+S2*w*.5-N2*w*curve], 2)
    col = rng.integers(0, atlas, n)
    flip = rng.random(n) < .5
    F, U = [], []
    for i in range(n):
        for j in range(m-1):
            for k in range(2):
                a = (i*m+j)*3+k
                F.append((a, a+1, a+4, a+3))
                u0, u1 = (k*.5, k*.5+.5)
                if flip[i]:
                    u0, u1 = 1-u0, 1-u1
                v0, v1 = 1-j/(m-1), 1-(j+1)/(m-1)
                U.append(((u0+col[i], v0), (u1+col[i], v0), (u1+col[i], v1), (u0+col[i], v1)))
    U = np.array(U)
    U[..., 0] /= atlas
    return V.reshape(-1, 3), np.array(F), U


def texture(size=1024, atlas=4, seed=7):
    """Strand sheet. RGB = strand brightness, root to tip in v. Alpha = coverage."""
    rng = np.random.default_rng(seed)
    a = np.zeros((size, size), np.float32)
    c = np.zeros((size, size), np.float32)
    w = size//atlas
    y = np.arange(size)
    s = y/size                                  # 0 = root at the top row
    for k in range(atlas):
        for i in range(120):
            x0 = rng.uniform(.05, .95)
            r = abs(x0-.5)*2
            end = rng.uniform(.70, 1.0)*(1-.32*r**2)
            start = rng.uniform(0, .13)
            drift = rng.normal(0, .045)
            wob = rng.normal(0, .018)
            x = (x0+drift*s+wob*np.sin(s*rng.uniform(3, 8)+rng.uniform(0, 6))+(.5-x0)*.30*s**2)*w
            th = rng.uniform(.9, 2.3)*(1-.62*np.clip((s-end+.4)/.4, 0, 1))
            on = (s > start) & (s < end)
            br = rng.uniform(.62, 1.0)
            for o in range(-3, 4):
                xi = np.floor(x).astype(int)+o
                ok = on & (xi >= 2) & (xi < w-2)
                d = np.abs(xi+.5-x)
                cov = np.clip(th*.5+.6-d, 0, 1)*np.clip((end-s)*18, 0, 1)*np.clip((s-start)*22+.15, 0, 1)
                yy, xx = y[ok], xi[ok]+k*w
                cv = cov[ok]
                up = cv > a[yy, xx]*rng.uniform(.6, 1.1)
                c[yy[up], xx[up]] = br*(1-.22*np.clip(d[ok][up], 0, 1))
                a[yy, xx] = np.maximum(a[yy, xx], cv)
    from scipy import ndimage as ndi
    idx = ndi.distance_transform_edt(a < .04, return_distances=False, return_indices=True)
    c = c[idx[0], idx[1]]
    return c, a


# ---------------------------------------------------------------- styles
def _unit(v):
    return v/np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


def _tangent(v, n):
    return _unit(v-n*(v*n).sum(1, keepdims=True))


def style(head, kind, seed=1):
    """List of (paths, card width) layers for a hairstyle."""
    rng = np.random.default_rng(seed)
    mid, e = head.mid, head.eye
    out = []

    def rel(p):
        return p-mid
    if kind in ('bob', 'long'):
        # side part on her left, swept across the forehead, tips turn in at the jaw (bob) or fall behind the shoulders (long)
        part = -.022

        def comb(p, n, s):
            q = rel(p)
            side = np.where(p[:, 0] > part, 1., -1.)
            y = q[:, 1]
            fwd = smooth(.02, .075, y)
            front = smooth(-.045, .045, y)                 # behind the crown the hair falls straight back, without a parting
            around = np.clip((p[:, 0]-part)/.05, -1, 1)
            d = np.stack([side*(.95-.45*s)*front+.35*around*(1-front), (-.30*(1-fwd)-.62*fwd*smooth(.0, .5, s*np.ones(len(p)))+.10*fwd)*front-(1-front)*(1-s), np.full(len(p), -.55-1.2*s)], -1)
            return _tangent(d, n)*(1-.35*s)+np.array([0, 0, -1.])*.35*s
        base = dict(front=.063, temple=.034)
        for i, (cnt, lift, w) in enumerate(((340, .001, .0125), (340, .005, .0100), (210, .009, .0070))):
            p = roots(head, cnt, seed+i, **base)
            y = rel(p)[:, 1]
            z = p[:, 2]-e[2]
            goal = e[2]-(.078 if kind == 'bob' else .235)-.012*smooth(.0, -.08, y)
            L = np.clip((p[:, 2]-goal)*1.12+.022, .05, .60)*rng.uniform(.90, 1.04, len(p))
            L = np.where((y > .058) & (z > .05), L*(.80 if kind == 'bob' else .72), L)
            P = grow(head, p, comb, L, 14 if kind == 'bob' else 20, lift=lift+.005*smooth(.03, .10, z), stiff=.72, gravity=.16, out=.75, seed=seed+i, wave=.10)
            if kind == 'bob':
                k = np.linspace(0, 1, P.shape[1])[None, :, None]
                inward = -_unit(rel(P[:, -1])*np.array([1, 1, 0]))[:, None]
                P = P+inward*(.018*np.clip(k-.62, 0, 1)**1.5/.38**1.5)
            out.append((gather(P, 70 if i < 2 else 50, .62, seed+i), w))
    elif kind in ('crop', 'quiff', 'undercut'):
        def comb(p, n, s):
            q = rel(p)
            top = smooth(.045, .085, q[:, 2])
            fwd = np.stack([.35*np.sin(q[:, 0]*30+1), np.full(len(p), 1.0 if kind == 'crop' else -.55), np.full(len(p), .0 if kind == 'crop' else .95*(1-s))], -1)
            down = np.stack([q[:, 0]*0, np.full(len(p), -.35), np.full(len(p), -1.)], -1)
            return _tangent(fwd, n)*top[:, None]+_tangent(down, n)*(1-top)[:, None]+n*(.55*(1-s)*top)[:, None]
        for i, (cnt, lift, w) in enumerate(((1500, .001, .0046), (1300, .003, .0040), (520, .006, .0036))):
            p = roots(head, cnt, seed+i, front=.060, temple=.032)
            q = rel(p)
            top = smooth(.040, .085, q[:, 2])
            L = (.020 if kind == 'crop' else .010 if kind == 'undercut' else .014)*(1-top)+top*(.045 if kind == 'crop' else .082 if kind == 'undercut' else .070)*(.75+.35*smooth(-.08, .06, q[:, 1]))
            P = grow(head, p, comb, L*rng.uniform(.75, 1.12, len(p)), 5, lift=lift, stiff=.70, gravity=.05 if kind == 'crop' else .02, out=.9, seed=seed+i, wave=.25)
            out.append((gather(P, 340, .55, seed+i), w))
    elif kind == 'swept':
        # medium length, combed back, a few loose strands
        def comb(p, n, s):
            q = rel(p)
            d = np.stack([q[:, 0]*2.2, np.full(len(p), -1.), .75*(1-s)*smooth(.02, .08, q[:, 1])-.75*smooth(-.02, -.09, q[:, 1])-.15], -1)
            return _tangent(d, n)
        for i, (cnt, lift, w) in enumerate(((380, .003, .011), (380, .008, .009), (180, .013, .0065))):
            p = roots(head, cnt, seed+i, front=.064, temple=.036)
            q = rel(p)
            L = np.clip(.17*smooth(-.10, .08, q[:, 1])+.055, .05, .2)*rng.uniform(.85, 1.08, len(p))
            P = grow(head, p, comb, L, 12, lift=lift+.010*smooth(.03, .09, q[:, 1])*smooth(.05, .09, q[:, 2]), stiff=.74, gravity=.08, out=.9, seed=seed+i, wave=.12)
            out.append((gather(P, 70, .6, seed+i), w))
    elif kind in ('bun', 'pony'):
        tie = mid+np.array([0, -.098, .052 if kind == 'bun' else .040])

        def comb(p, n, s):
            return _tangent(tie-p, n)+_unit(tie-p)*.4
        for i, (cnt, lift, w) in enumerate(((420, .002, .011), (360, .005, .009))):
            p = roots(head, cnt, seed+i, front=.062, temple=.034, nape=-.070)
            L = np.linalg.norm(tie-p, axis=1)*1.12
            out.append((grow(head, p, comb, L, 10, lift=lift, stiff=.55, gravity=0, out=.35, seed=seed+i), w))
        if kind == 'pony':
            for i in range(2):
                c = 170
                a = rng.random(c)*6.28
                p = tie+np.stack([np.cos(a)*.013, -.008-0*a, np.sin(a)*.013], -1)
                s = np.linspace(0, 1, 15)[None, :, None]
                r = _unit(np.stack([np.cos(a), a*0-.4, np.sin(a)], -1))[:, None]
                L = rng.uniform(.27, .34, c)[:, None, None]
                P = p[:, None]+np.array([0, -1., .35])*(L*.34*np.sin(s*np.pi*.62))+np.array([0, 0, -1.])*(L*s**1.7*1.0)+r*.026*np.sin(np.minimum(s*1.6, 1)*np.pi*.75)+r*.004*np.sin(s*9+a[:, None, None])
                out.append((gather(P, 22, .7, seed+i), .012))
        else:
            for i in range(2):
                c = 130
                a = rng.random(c)*6.28
                b = rng.uniform(-1, 1, c)
                s = np.linspace(0, 1, 11)[None, :]
                t = a[:, None]+s*2.4
                R = .030*np.sqrt(1-.72*b[:, None]**2)+.002*i
                P = tie+np.array([0, -.020, .004])+np.stack([np.cos(t)*R, b[:, None]*.022+0*t, np.sin(t)*R], -1)
                out.append((P, .012))
    elif kind in ('curls', 'afro'):
        for i, (cnt, lift, w) in enumerate(((420, .006, .010), (420, .018, .009), (300, .030, .008))):
            p = roots(head, cnt, seed+i, front=.060, temple=.034)
            _, n = head.query(p)
            m = 13
            s = np.linspace(0, 1, m)[None, :, None]
            L = (.050 if kind == 'curls' else .040)*rng.uniform(.7, 1.15, len(p))[:, None, None]+lift
            side = _unit(np.cross(n, rng.normal(size=(len(p), 3))))
            oth = np.cross(n, side)
            turn = rng.uniform(1.6, 2.6, len(p))[:, None, None]*6.28*s*(1 if kind == 'afro' else .8)+rng.random((len(p), 1, 1))*6.28
            rr = (.0050 if kind == 'afro' else .0085)*np.minimum(s*3, 1)
            fall = np.array([0, 0, -1.])*(.030*s**2 if kind == 'curls' else .004*s**2)
            P = p[:, None]+n[:, None]*L*s*(1 if kind == 'afro' else .78)+side[:, None]*np.cos(turn)*rr+oth[:, None]*np.sin(turn)*rr+fall
            out.append((P, w))
    elif kind == 'buzz':
        pass
    return out


def build(fit, kind, seed=1, density=1.):
    """Hair of a head: vertices, faces, uv per corner (or None for a shaved head)."""
    head = Head(fit)
    V, F, U, k = [], [], [], 0
    for i, (P, w) in enumerate(style(head, kind, seed)):
        rng = np.random.default_rng(seed*7+i)
        w = w*rng.uniform(.75, 1.2, len(P))
        if density < 1:                                       # fewer, wider, shorter stepped ribbons for the far version
            k_ = rng.random(len(P)) < density
            P, w = P[k_][:, ::2 if density < .5 else 1], w[k_]/density**.55
        v, f, u = cards(P, head, w, seed=seed+i)
        V.append(v)
        F.append(f+k)
        U.append(u)
        k += len(v)
    if not V:
        return None
    return np.concatenate(V), np.concatenate(F), np.concatenate(U)
