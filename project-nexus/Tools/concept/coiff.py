"""Hair, beards, brows: strands grown from the head surface and baked as volumes."""
import hashlib, os, pickle
import numpy as np
from sd import V, nrm, rot
import folk, drape
from folk import nrm_rows, CACHE

def _head(P):
    """Refined head surface in the posed world, normals and coordinates relative to the point between the eyes (x right, y forward, z up) in units of the real head size."""
    M, f = folk.topology('head', 1); x = M@P.v; n = folk.normals(x, f); r = M@P.rest; e = np.array([P.rest[np.unique(folk.H.F[folk.H.faces(f'helper-{q}-eye')])].mean(0) for q in 'rl']).mean(0); k = (P.rest[:, 2].max()-e[2])/.115; return x, n, (r-e)/k, k, f
def scalp(q, low=0.0, front=0.0):
    """Hairline: 1 inside. low moves the nape down, front lifts the forehead line."""
    y = np.interp(q[:, 1], [-.135, -.105, -.085, -.062, -.045, -.02, .03], [-.062-low, -.052-low, -.022, .030, .046, .062+front, .070+front]); return np.clip((q[:, 2]-y)/.006, 0, 1)*(q[:, 1] < .06)
def beard_area(q, up=0.0):
    z = np.interp(np.abs(q[:, 0]), [0, .018, .030, .052, .070], [-.048, -.050, -.052, -.034, -.004]); a = np.clip((z+up-q[:, 2])/.005, 0, 1)*np.clip((q[:, 1]+.062)/.01, 0, 1)*np.clip((q[:, 2]+.150)/.01, 0, 1); lip = (np.abs(q[:, 0]) < .026) & (q[:, 2] > -.083) & (q[:, 2] < -.058); return a*~lip

def grow(P, area, field, length, n=1800, r=.0024, tip=.0006, steps=16, curl=0.0, curl_f=60, grav=.25, lift=.004, layers=.012, seed=3, collide=(), h=.0017, clump=.6, key='', region=None, follow=.45, k=5, bake=True, stand=.25, stick=0.0):
    """field(x, q, t): wanted direction (world) for strand points x with root coordinates q at share t of the length. length: metres or function of q."""
    x, nn, q, s, f = _head(P); w = area(q); rng = np.random.default_rng(seed); tri = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); A = np.linalg.norm(np.cross(x[tri[:, 1]]-x[tri[:, 0]], x[tri[:, 2]]-x[tri[:, 0]]), axis=1)*w[tri].min(1); A = A if A.sum() > 0 else np.linalg.norm(x[tri].mean(1)-x[w.argmax()], axis=1) < .02; i = rng.choice(len(tri), n, p=A/A.sum()); a = rng.random((n, 2)); a = np.where(a.sum(1, keepdims=True) > 1, 1-a, a); b = np.c_[1-a.sum(1), a]
    X = (x[tri[i]]*b[..., None]).sum(1); N_ = nrm_rows((nn[tri[i]]*b[..., None]).sum(1)); Q = (q[tri[i]]*b[..., None]).sum(1); L = (length(Q) if callable(length) else np.full(n, length))*(1+rng.normal(size=n)*.09); L = np.maximum(L, .006); lay = lift+layers*rng.random(n)**1.5; out = [X-N_*.002]; d = nrm_rows(N_*stand+nrm_rows(field(X, Q, 0))*(1-stand)); p = X.copy(); ph = rng.random((n, 3))*6.28
    # neighbouring roots share their noise so that locks form
    from scipy.spatial import cKDTree
    c = X[rng.choice(n, max(8, n//14), replace=False)]; ci = cKDTree(c).query(X)[1]; cn = rng.normal(size=(len(c), 3)); st = L/steps
    def dist(z): e = P.head.ev(z); e = np.minimum(e, P.body.ev(z)); [e := np.minimum(e, o.ev(z)) for o in collide]; return e
    for j in range(steps):
        t = (j+1)/steps; g = field(p, Q, t); g = nrm_rows(g)+V(0, 0, -1)*grav*t+cn[ci]*.10*clump; g = nrm_rows(g); d = nrm_rows(d*(1-follow)+g*follow); off = curl*np.stack([np.sin(j*curl_f/steps+ph[:, 0]*(1-clump)+ci), np.cos(j*curl_f/steps+ph[:, 1]*(1-clump)+ci*1.7), np.sin(j*curl_f/steps*.7+ci*2.3)], 1); p = p+(nrm_rows(d+off))*st[:, None]
        e = dist(p); m = np.minimum(lay*min(1, t*3+.2), .05); i_ = np.nonzero(e < m)[0]
        if len(i_): z = p[i_]; ep = .0025; gr = np.stack([dist(z+V(*(ep*(np.arange(3) == a_))))-dist(z-V(*(ep*(np.arange(3) == a_)))) for a_ in range(3)], -1); gr = nrm_rows(gr); p[i_] = z+gr*(m[i_]-e[i_])[:, None]; d[i_] = nrm_rows(d[i_]-gr*np.minimum((d[i_]*gr).sum(-1, keepdims=True), 0))
        if stick:     # combed hair lies on the head instead of flying off along straight lines
            i_ = np.nonzero((e > m) & (e < .07))[0]
            if len(i_): z = p[i_]; ep = .0025; gr = nrm_rows(np.stack([P.head.ev(z+V(*(ep*(np.arange(3) == a_))))-P.head.ev(z-V(*(ep*(np.arange(3) == a_)))) for a_ in range(3)], -1)); p[i_] = z-gr*((e[i_]-m[i_])*stick)[:, None]; d[i_] = nrm_rows(d[i_]-gr*np.maximum((d[i_]*gr).sum(-1, keepdims=True), 0)*stick)
        out.append(p.copy())
    G = np.stack(out, 1); return drape.strands(G, r*s, tip*s, h=h, k=k) if bake else G

def comb(v): v = V(*v); return lambda x, q, t: np.broadcast_to(v, x.shape)
def tangent(P, v, up=0.0):
    """Lie along the skull in direction v (axes of the head)."""
    R = P.R['head']; c = P.at('head', (0, -.01, .09)); v = R@V(*v)
    def f(x, q, t): r = nrm_rows(x-c); g = v-r*(r@v)[:, None]; return g+r*up
    return f

def brows(P, n=150, size=1.0, thick=1.0, seed=5):
    """Short hairs along the brow ridge."""
    x, nn, q, s, f = _head(P); e = [P.rest[np.unique(folk.H.F[folk.H.faces(f'helper-{k}-eye')])].mean(0) for k in 'rl']; c = (e[0]+e[1])/2; rng = np.random.default_rng(seed); G = []; from scipy.spatial import cKDTree; T = cKDTree(q); ex = abs(e[0][0]-e[1][0])/2/s
    for sx in (1, -1):
        t = rng.random(n); wd = np.interp(t, [0, .15, .6, 1], [.5, 1, .8, .15])*.0034*thick; xx = np.interp(t, [0, 1], [ex-.0205*size, ex+.0235*size]); zz = np.interp(t, [0, .3, .65, 1], [.0185, .0218, .0232, .0165])+rng.uniform(-1, 1, n)*wd; tgt = np.stack([sx*xx, np.full(n, .02), zz], 1); cand = (nn@P.R['head'][:, 1] > .1)
        TT = cKDTree(q[cand][:, [0, 2]]); i = np.nonzero(cand)[0][TT.query(tgt[:, [0, 2]], 3)[1]]; wgt = 1/(np.linalg.norm(q[i][..., [0, 2]]-tgt[:, None][..., [0, 2]], axis=-1)+1e-4); wgt /= wgt.sum(1, keepdims=True); p = (x[i]*wgt[..., None]).sum(1); no = nrm_rows((nn[i]*wgt[..., None]).sum(1)); R = P.R['head']; d = nrm_rows((R@np.stack([sx*np.interp(t, [0, 1], [.35, 1]), np.zeros(n), np.interp(t, [0, .5, 1], [1, .35, -.35])]+rng.normal(size=(3, n))*.12)).T); L = .0065*s*size
        k = np.linspace(0, 1, 5)[None, :, None]; G.append(p[:, None]+no[:, None]*(.0004+.0012*np.sin(k*2.6))+d[:, None]*k*L)
    return drape.strands(np.concatenate(G), .00034*s*thick**.5, .00012*s, h=.0006*s, pad=.003, k=4)

def braid(pts, r, turns=9, n=3, taper=.45, h=.002):
    """Three-strand braid along a path."""
    from sd import spline
    p = spline(np.array(pts, float), 24); m = len(p); t = np.linspace(0, 1, m); d = nrm_rows(np.gradient(p, axis=0)); u = np.cross(d, (0, .3, 1.)); u = nrm_rows(np.where(np.linalg.norm(u, axis=1, keepdims=True) < 1e-3, V(1, 0, 0), u)); w = np.cross(d, u); R = r*(1-taper*t); G = []; ra = []
    for k in range(n):
        a = t*turns*2*np.pi/1.0+k*2*np.pi/n; c = p+u*(np.sin(a)*R*.62)[:, None]+w*(np.sin(2*a)*R*.30)[:, None]
        for j in range(9): b = j*2.4; q = .62*np.sqrt(j/9); G.append(c+u*(np.cos(b)*q*R*.5)[:, None]+w*(np.sin(b)*q*R*.5)[:, None]); ra.append(R*.24)
    return drape.strands(np.array(G), np.array(ra), h=h, k=5)

