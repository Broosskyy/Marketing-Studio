"""Cloth: position based simulation on a grid (numpy), then baked as a thin volume. Capes, skirts, robes, coats, sleeves, scarves, flags."""
import hashlib, os, pickle
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from sd import V, nrm, Brick
from folk import CACHE, Brick2, nrm_rows

def ln(a): return np.sqrt((a*a).sum(-1))

def simulate(X, pin, rest_u, rest_v, closed=False, collide=(), steps=180, iters=11, dt=1/50, wind=(0, 0, 0), gust=0.0, stiff=.12, friction=.35, seed=1, floor=True, gap=.007, move=None, damp=.985, key=None):
    """X: start grid (rows top to bottom, columns, 3). pin: 0..1 per vertex (1 fixed). rest_u, rest_v: distance to the next column / next row (arrays or numbers).
    collide: nodes with .ev(). move: (grid target, first steps share) carries pinned points from X to the target, which lets folds form."""
    if key is not None:
        f = f'{CACHE}/c{hashlib.sha1(repr((key, X.shape, X.tobytes(), np.asarray(pin).tobytes(), np.asarray(rest_u).tobytes(), np.asarray(rest_v).tobytes(), closed, steps, iters, wind, gust, stiff, friction, seed, gap, damp, "v4")).encode()).hexdigest()[:16]}.npy'
        if os.path.exists(f): return np.load(f)
    n, m = X.shape[:2]; x = X.reshape(-1, 3).astype(np.float32).copy(); rng = np.random.default_rng(seed); x += (rng.normal(size=x.shape)*.0015*(1-pin.reshape(-1, 1))).astype(np.float32); y = x.copy(); w = (1-np.clip(pin.reshape(-1), 0, 1)).astype(np.float32); Wg = w.reshape(n, m); ru = np.broadcast_to(np.asarray(rest_u, np.float32), (n, m)); rv = np.broadcast_to(np.asarray(rest_v, np.float32), (n, m)); C = []; sl = slice
    def add(A, B, L, k):
        L = np.broadcast_to(L, (n, m))[A]
        if L.size: wa, wb = Wg[A], Wg[B]; q = k/np.maximum(wa+wb, 1e-9); C.append((A, B, np.maximum(L, 1e-6), (q*wa)[..., None], (q*wb)[..., None]))
    dg = np.sqrt(ru**2+rv**2)
    for c in (0, 1):                                      # slices instead of index lists: each group touches a vertex once
        e = n-(n-c) % 2; add((sl(c, e-1, 2), sl(None)), (sl(c+1, e, 2), sl(None)), rv, 1.); r = m-(m-c) % 2; add((sl(None), sl(c, r-1, 2)), (sl(None), sl(c+1, r, 2)), ru, 1.)
        add((sl(c, e-1, 2), sl(0, m-1)), (sl(c+1, e, 2), sl(1, m)), dg, .35); add((sl(c, e-1, 2), sl(1, m)), (sl(c+1, e, 2), sl(0, m-1)), dg, .35)
    for c in range(4): k_ = (n-2-c+3)//4; add((sl(c, c+4*k_, 4), sl(None)), (sl(c+2, c+2+4*k_, 4), sl(None)), rv*2, stiff); k_ = (m-2-c+3)//4; add((sl(None), sl(c, c+4*k_, 4)), (sl(None), sl(c+2, c+2+4*k_, 4)), ru*2, stiff)
    if closed:
        add((sl(None), m-1), (sl(None), 0), ru, 1.); add((sl(None), m-1), (sl(None), 1), ru*2, stiff); add((sl(None), m-2), (sl(None), 0), ru*2, stiff)
        for c in (0, 1): e = n-(n-c) % 2; add((sl(c, e-1, 2), m-1), (sl(c+1, e, 2), 0), dg, .35); add((sl(c, e-1, 2), 0), (sl(c+1, e, 2), m-1), dg, .35)
    g = V(0, 0, -9.81); wd = V(*wind); T0 = x.copy(); p0 = pin.reshape(-1) > .999
    def dist(q):
        d = np.full(len(q), 1e9)
        for c in collide: d = np.minimum(d, c.ev(q.astype(np.float32)))
        return d
    for s in range(steps):
        v = (x-y)*damp; y = x.copy(); a = np.broadcast_to(g, x.shape).copy()
        if wd.any() or gust:
            G = x.reshape(n, m, 3); du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); N_ = nrm_rows(np.cross(du, dv).reshape(-1, 3)); ww = wd*(1+gust*np.sin(x[:, 2:3]*4+s*.11+x[:, 0:1]*5)); rel = ww-v/dt; a += N_*((rel*N_).sum(-1, keepdims=True))*1.6
        x = (x+(v+a*dt*dt)*w[:, None]).astype(np.float32)
        if move is not None: k = min(1, (s+1)/(steps*move[1])); k = k*k*(3-2*k); x[p0] = (T0*(1-k)+move[0].reshape(-1, 3)*k)[p0]
        for it in range(iters):
            XG = x.reshape(n, m, 3)
            for A, B, L, wa, wb in C: d = XG[B]-XG[A]; l = np.sqrt(np.einsum('...i,...i', d, d))+1e-9; d *= (1-L/l)[..., None]; XG[A] += d*wa; XG[B] -= d*wb
            if collide and (it % 5 == 4 or it == iters-1):
                d = dist(x); i = np.nonzero((d < gap) & (w > 0))[0]
                if len(i):
                    e = .002; q = x[i]; gr = np.stack([dist(q+V(*(e*(np.arange(3) == c))))-dist(q-V(*(e*(np.arange(3) == c)))) for c in range(3)], -1); gr = nrm_rows(gr); x[i] += gr*(gap-d[i])[:, None]*w[i, None]
                    if it == iters-1: y[i] += (x[i]-y[i]-gr*((x[i]-y[i])*gr).sum(-1, keepdims=True))*friction
            if floor: z = x[:, 2] < gap*.6; x[z, 2] = gap*.6; y[z] += (x[z]-y[z])*.5 if it == iters-1 else 0
    x = x.reshape(n, m, 3)
    if key is not None: np.save(f, x)
    return x

def refine(G, k, closed=False):
    """Smooth finer grid (cubic)."""
    n, m = G.shape[:2]; i = np.linspace(0, n-1, (n-1)*k+1); j = np.arange(m*k)/k if closed else np.linspace(0, m-1, (m-1)*k+1); I, J = np.meshgrid(i, j, indexing='ij')
    if closed: P = np.concatenate([G[:, -6:], G, G[:, :6]], 1); J2 = J+6
    else: P, J2 = G, J
    return np.stack([map_coordinates(P[..., c], [I, J2], order=3, mode='nearest') for c in range(G.shape[2])], -1)

def sheet(G, th=.004, h=.005, closed=False, k=4, hem=.6, tex=True, thick=None):
    """Grid to volume. The material gets a = (u across 0..1, v from top to hem 0..1, side -1..1, 0). thick: factor per grid vertex."""
    n, m = G.shape[:2]; R = refine(G, k, closed); nn, mm = R.shape[:2]
    du = (np.roll(R, -1, 1)-np.roll(R, 1, 1)) if closed else np.gradient(R, axis=1); dv = np.gradient(R, axis=0); N_ = nrm_rows(np.cross(du, dv).reshape(-1, 3)); x = R.reshape(-1, 3); u, v = np.meshgrid(np.linspace(0, 1, mm), np.linspace(0, 1, nn)); u, v = u.reshape(-1), v.reshape(-1); T = cKDTree(x); gp = np.median(T.query(x[::13], 2)[0][:, 1])*1.1
    L = ln(np.diff(R, axis=0)).sum(0).mean(); edge = np.clip(1-(1-v)*L/.018, 0, 1);
    if not closed: Wd = ln(np.diff(R, axis=1)).sum(1).mean(); edge = np.maximum(edge, np.clip(1-np.minimum(u, 1-u)*Wd/.018, 0, 1))
    t = th*(1+hem*(edge > .2));
    if thick is not None: t = t*refine(thick[..., None], k, closed)[..., 0].reshape(-1)
    lo, hi = x.min(0)-.022, x.max(0)+.022; C = 4; s = (np.ceil((hi-lo)/h/C).astype(int))*C+1
    def dist(q):
        d, i = T.query(q, 1, workers=4); r = q-x[i]; dn = (r*N_[i]).sum(-1); dt = np.sqrt(np.maximum(d*d-dn*dn, 0)); return np.sqrt(dn*dn+np.maximum(dt-gp*.75, 0)**2)-t[i], dn, i
    ax = [lo[i]+h*np.arange(0, s[i], C) for i in range(3)]; cg = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); c = dist(cg)[0].reshape([len(a) for a in ax]).astype(np.float32)
    def up(a, axis, n_): q = np.arange(n_)/C; i = np.minimum(q.astype(int), a.shape[axis]-2); f = (q-i).astype(np.float32).reshape([-1 if j == axis else 1 for j in range(3)]); return np.take(a, i, axis)*(1-f)+np.take(a, i+1, axis)*f
    D = up(up(up(c, 0, s[0]), 1, s[1]), 2, s[2]); I_ = np.argwhere(D < h*C*1.25)
    for a in range(0, len(I_), 300000): j = I_[a:a+300000]; D[j[:, 0], j[:, 1], j[:, 2]] = dist(lo+j*h)[0]
    A = None
    if tex:
        q = [(y-1)//2+1 for y in s]; g = np.stack(np.meshgrid(*[lo[i]+h*2*np.arange(q[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); _, dn, i = dist(g); A = np.stack([u[i], v[i], np.clip(dn/th, -1, 1), np.zeros(len(i))], 1).reshape(*q, 4).astype(np.float16)
    return Brick2(D.astype(np.float16), lo, h, A)

def cape(top, length, hem_w, n=42, m=52, collide=(), away=(0, -1, 0), spread=.25, gather=1.25, key='cape', th=.0045, h=.0055, wind=(0, 0, 0), steps=180, closed=False, stiff=.12, ret=False, pins=None, side=.0, bake=True, **kw):
    """Cape, coat skirt or robe. top: points along the upper edge (left to right); the cloth falls from there. hem_w: width of the lower edge (circumference if closed)."""
    top = np.array(top, float); s = np.r_[0, np.cumsum(ln(np.diff(np.concatenate([top, top[:1]]) if closed else top, axis=0)))]; Lt = s[-1]; q = np.linspace(0, Lt, m, endpoint=not closed); src = np.concatenate([top, top[:1]]) if closed else top; T = np.stack([np.interp(q, s, src[:, c]) for c in range(3)], 1); t = np.linspace(0, 1, n)[:, None]; cen = T.mean(0)
    out = T-cen; out[:, 2] = 0; out = nrm_rows(out)*(1-side)+V(*away)*(.35 if not closed else 0); out = nrm_rows(out); X = T[None]+out[None]*(spread*np.minimum(t*1.6, 1)**.8)[..., None]+V(0, 0, -1)*(t[..., None]*length*.93)
    d = m if closed else m-1; ru = (Lt*gather*(1-t)+hem_w*t)/d*np.ones((1, m)); rv = np.full((n, m), length/(n-1)); pin = np.zeros((n, m)); pin[0] = 1 if pins is None else pins
    G = simulate(X, pin, ru, rv, closed, collide, steps=steps, wind=wind, stiff=stiff, key=(key, length, hem_w), **kw)
    if not bake: return G
    b = sheet(G, th, h, closed); return (b, G) if ret else b

def ring(c, rx, ry, n=48, z=0.0, R=None, a0=0, a1=360):
    """Points of an ellipse (closed when a0..a1 is a full turn), starting at the front."""
    a = np.radians(np.linspace(a0, a1, n, endpoint=(a1-a0) % 360 != 0)); p = np.stack([np.sin(a)*rx, np.cos(a)*ry, np.full(n, z)], 1); return V(c)+(p if R is None else p@np.asarray(R).T)

def strands(paths, r0, r1=None, h=.002, pad=.006, k=4, tex=None):
    """Volume from many tapered strands. paths: (count, points, 3); r0 root radius, r1 tip radius (or per-point array)."""
    p = np.asarray(paths, float); c, n = p.shape[:2]; r = np.broadcast_to(np.linspace(r0, r0*.25 if r1 is None else r1, n) if np.ndim(r0) == 0 else r0, (c, n)); sp_ = ln(np.diff(p, axis=1)).max(); q = max(1, int(np.ceil(sp_/max(np.min(r[:, 0])*.9, h*.8)))); t = np.linspace(0, n-1, (n-1)*q+1); i = np.minimum(t.astype(int), n-2); f = t-i; x = (p[:, i]*(1-f)[None, :, None]+p[:, i+1]*f[None, :, None]).reshape(-1, 3); rr = (r[:, i]*(1-f)+r[:, i+1]*f).reshape(-1); T = cKDTree(x); lo, hi = x.min(0)-rr.max()-pad, x.max(0)+rr.max()+pad; C = 4; s = (np.ceil((hi-lo)/h/C).astype(int))*C+1
    def dist(g, kk): d, j = T.query(g, kk, workers=4); e = d-rr[j]; return e if kk == 1 else e.min(1)
    ax = [lo[a]+h*np.arange(0, s[a], C) for a in range(3)]; cg = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); c_ = dist(cg, 1).reshape([len(a) for a in ax]).astype(np.float32)
    def up(a, axis, n_): q = np.arange(n_)/C; i = np.minimum(q.astype(int), a.shape[axis]-2); f = (q-i).astype(np.float32).reshape([-1 if j == axis else 1 for j in range(3)]); return np.take(a, i, axis)*(1-f)+np.take(a, i+1, axis)*f
    D = up(up(up(c_, 0, s[0]), 1, s[1]), 2, s[2]); I_ = np.argwhere(D < h*C*1.0+.001)
    for a in range(0, len(I_), 300000): j = I_[a:a+300000]; D[j[:, 0], j[:, 1], j[:, 2]] = dist(lo+j*h, k)
    return Brick(D.astype(np.float16), lo, h)
