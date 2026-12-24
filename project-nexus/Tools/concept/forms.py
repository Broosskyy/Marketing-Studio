"""Volumes for bodies that are not people: any distance function, many small solids at once, letters, paths. All on the processor, result: sd.Brick."""
import os
import numpy as np
from scipy.spatial import cKDTree
from sd import Brick, V, ln, nrm, spline
def _up(a, axis, n, C): x = np.arange(n)/C; i = np.minimum(x.astype(int), a.shape[axis]-2); f = (x-i).reshape([-1 if j == axis else 1 for j in range(3)]).astype(np.float32); return np.take(a, i, axis)*(1-f)+np.take(a, i+1, axis)*f
def _grid(lo, m, h, C=1): return np.stack(np.meshgrid(*[lo[i]+h*np.arange(0, m[i], C) for i in range(3)], indexing='ij'), -1)
def _run(fn, x, n=200000): return np.concatenate([np.asarray(fn(x[a:a+n]), np.float32) for a in range(0, len(x), n)])

def vol(fn, lo, hi, h, C=4, slack=1.5, attr=None, ah=2):
    """fn(x) -> distances for points (n, 3), roughly true near the surface. attr(x) -> (n, 4) for the material (gA)."""
    lo, hi = V(lo), V(hi); m = np.ceil((hi-lo)/h/C).astype(int)*C+1; c = _run(fn, _grid(lo, m, h, C).reshape(-1, 3)).reshape([(k-1)//C+1 for k in m]); D = _up(_up(_up(c, 0, m[0], C), 1, m[1], C), 2, m[2], C); I = np.argwhere(np.abs(D) < h*C*slack+.002)
    for a in range(0, len(I), 300000): j = I[a:a+300000]; D[j[:, 0], j[:, 1], j[:, 2]] = _run(fn, lo+j*h)
    return Brick(D.astype(np.float16), lo, h, None if attr is None else _attr(attr, lo, m, h, ah))
def _attr(fn, lo, m, h, ah): q = [(x-1)//ah+1 for x in m]; g = _grid(lo, [(k-1)*ah+1 for k in q], h, ah).reshape(-1, 3); return np.concatenate([np.asarray(fn(g[a:a+200000]), np.float16) for a in range(0, len(g), 200000)]).reshape(*q, 4)

def splat(items, h, pad=.02, k=0, ah=2, band=.03):
    """Union of many small solids: items = (lo, hi, fn, (a, b, c, d) or fn(x) -> (n, 4) or None). Far distances come from a distance transform."""
    from scipy.ndimage import distance_transform_edt as edt
    lo = np.min([i[0] for i in items], 0)-pad; hi = np.max([i[1] for i in items], 0)+pad; C = 4; m = np.ceil((hi-lo)/h/C).astype(int)*C+1; D = np.full(m, band, np.float32); with_a = any(i[3] is not None for i in items); A = np.zeros((*[(x-1)//ah+1 for x in m], 4), np.float16) if with_a else None; B = np.full(A.shape[:3], band*3, np.float32) if with_a else None
    for a, b, fn, at in items:
        i0 = np.maximum(np.floor((V(a)-lo-band)/h).astype(int), 0); i1 = np.minimum(np.ceil((V(b)-lo+band)/h).astype(int)+1, m); g = np.stack(np.meshgrid(*[lo[q]+h*np.arange(i0[q], i1[q]) for q in range(3)], indexing='ij'), -1); s = tuple(slice(p, q) for p, q in zip(i0, i1)); e = np.asarray(fn(g.reshape(-1, 3)), np.float32).reshape(g.shape[:3])
        if k: d = D[s]; t = np.maximum(k-np.abs(d-e), 0)/k; D[s] = np.minimum(d, e)-t*t*k*.25
        else: D[s] = np.minimum(D[s], e)
        if with_a:
            j0 = -(-i0//ah); j1 = (i1-1)//ah+1; w = tuple(slice(p, q) for p, q in zip(j0, j1)); f = e[tuple(slice(p*ah-o, None, ah) for p, o in zip(j0, i0))]; f = f[tuple(slice(0, q-p) for p, q in zip(j0, j1))]; near = f < B[w]; B[w][near] = f[near]
            if callable(at): v = np.asarray(at(g[tuple(slice(p*ah-o, None, ah) for p, o in zip(j0, i0))][tuple(slice(0, q-p) for p, q in zip(j0, j1))].reshape(-1, 3))).reshape(*f.shape, 4); A[w][near] = v[near]
            else: A[w][near] = at if at is not None else 0
    c = np.minimum.reduceat(np.minimum.reduceat(np.minimum.reduceat(D, np.arange(0, m[0], C), 0), np.arange(0, m[1], C), 1), np.arange(0, m[2], C), 2) >= band*.98; e = (edt(c)*C*h).astype(np.float32); far = np.maximum(_up(_up(_up(e, 0, m[0], C), 1, m[1], C), 2, m[2], C)-C*h*1.9, band*.95); D = np.where(D >= band*.95, far, D); return Brick(D.astype(np.float16), lo, h, A)
def put(node, t=(0, 0, 0), R=None, k=1.0, at=None): x = node.at(t, R, k); return (x.lo, x.hi, x.ev, at)

def glyphs(text, size, depth, font='seguibl.ttf', h=.006, r=.012, gap=0.0):
    """Solid letters: x to the right seen from the front (+y side), z up, standing on z = 0. Returns a Brick centred on x."""
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import distance_transform_edt as edt, zoom
    f = ImageFont.truetype('C:/Windows/Fonts/'+font, 400); b = f.getbbox(text, stroke_width=0); W, H = b[2]-b[0]+80, b[3]-b[1]+80; i = Image.new('L', (W, H)); ImageDraw.Draw(i).text((40-b[0], 40-b[1]), text, font=f, fill=255); a = np.asarray(i) > 127; px = size/(b[3]-b[1]); d = (edt(~a)-edt(a)).astype(np.float32)*px
    def ev(x): u = -x[:, 0]/px+W/2; w = H-40-x[:, 2]/px; from scipy.ndimage import map_coordinates as mc; e = mc(d, [w, u], order=1, mode='nearest')+r; z = np.abs(x[:, 1])-depth/2+r; return np.minimum(np.maximum(e, z), 0)+np.sqrt(np.maximum(e, 0)**2+np.maximum(z, 0)**2)-r
    w = (W-80)/2*px+.02; return vol(ev, (-w, -depth/2-.02, -.02), (w, depth/2+.02, size+.02), h)

def path(pts, n, closed=False):
    """Even points on a smooth path: positions, directions, length."""
    s = spline(np.array(pts, float), 24); d = np.r_[0, np.cumsum(ln(np.diff(s, axis=0)))]; t = np.linspace(0, d[-1], n, endpoint=not closed); p = np.stack([np.interp(t, d, s[:, c]) for c in range(3)], 1); g = np.gradient(p, axis=0); return p, g/np.maximum(ln(g)[:, None], 1e-9), d[-1]
def frame(d, up=(0, 0, 1)): d = nrm(d); s = np.cross(d, up); s = nrm(s) if np.linalg.norm(s) > 1e-3 else V(1, 0, 0); return np.stack([s, d, np.cross(s, d)], 1)      # local y along d, z near up
def scatter(n, lo, hi, gap, seed=0, keep=None):
    """Random places with a minimum distance."""
    g = np.random.default_rng(seed); o = []
    for _ in range(n*40):
        p = g.uniform(lo, hi)
        if (keep is None or keep(p)) and all(np.linalg.norm(p-q) > gap for q in o): o.append(p)
        if len(o) == n: break
    return np.array(o)
