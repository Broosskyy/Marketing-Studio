"""Kleine Formen-Bibliothek: Abstandsfelder -> Netz -> UV -> gebackene Texturen."""
import numpy as np, json, io
F = np.float32
def V(*a): return np.array(a, F)
def ln(v): return np.sqrt((v * v).sum(-1))
def mix(a, b, t): return a + (b - a) * t
def stp(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def su(k, *d):  # weiche Vereinigung
    r = d[0]
    for x in d[1:]:
        h = np.clip(k - np.abs(r - x), 0, None) / k; r = np.minimum(r, x) - h * h * k * .25
    return r
def sm(k, a, b): return -su(k, -a, b)  # b weich aus a schneiden
def si(k, a, b): return -su(k, -a, -b)
def kug(p, c, r): return ln(p - V(*c)) - r
def ell(p, c, r): q = p - V(*c); r = V(*r); a = ln(q / r); b = ln(q / (r * r)); return a * (a - 1) / np.maximum(b, 1e-4)
def kap(p, a, b, ra, rb=None):
    a, b = V(*a), V(*b); rb = ra if rb is None else rb; d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return ln(p - a - t[..., None] * d) - mix(ra, rb, t)
def box(p, c, h, r=0., R=None):
    q = p - V(*c); q = q @ R if R is not None else q; q = np.abs(q) - V(*h) + r; return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def tor(p, c, R, r, M=None, s=(1, 1)):  # Ring in xz
    q = p - V(*c); q = q @ M if M is not None else q; return np.hypot(np.hypot(q[..., 0] / s[0], q[..., 2] / s[1]) * min(s) - R * min(s), q[..., 1]) - r
def rot(ax, a):
    c, s = np.cos(a), np.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], F)
def spg(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
_t = np.random.default_rng(3).random((32, 32, 32)).astype(F)
def rau(p):  # Wertrauschen 0..1
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                w = (f[..., 0] if x else 1 - f[..., 0]) * (f[..., 1] if y else 1 - f[..., 1]) * (f[..., 2] if z else 1 - f[..., 2]); r = r + w * _t[(i[..., 0] + x) & 31, (i[..., 1] + y) & 31, (i[..., 2] + z) & 31]
    return r.astype(F)
def fbm(p, n=4): return sum(rau(p * 2. ** i) * .5 ** (i + 1) for i in range(n)) / (1 - .5 ** n)
def stueck(f, p, n=400000): return np.concatenate([f(p[i:i + n]) for i in range(0, len(p), n)])
def grad(f, p, e=.002):
    g = np.stack([stueck(f, p + V(*d)) - stueck(f, p - V(*d)) for d in ((e, 0, 0), (0, e, 0), (0, 0, e))], -1); return g / np.maximum(ln(g), 1e-9)[..., None]
def netz(f, lo, hi, h):
    from skimage.measure import marching_cubes
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3).astype(F); D = stueck(f, P).reshape(n); v, t, _, _ = marching_cubes(D, 0); return (v * h + lo).astype(F), t[:, ::-1].astype(np.int64)
def blender(v, t, ziele, dichte=None):
    """Netz vereinfachen; dichte = Gewicht je Punkt (hoeher bleibt feiner)."""
    import bpy
    aus = []
    for n in ziele:
        bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new('m'); m.from_pydata(v.tolist(), [], t.tolist()); o = bpy.data.objects.new('o', m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, n / len(t)); d.use_collapse_triangulate = True
        if dichte is not None:
            g = o.vertex_groups.new(name='g'); q = np.round(np.clip(dichte, 0, 1) * 20) / 20
            for w in np.unique(q): g.add(np.nonzero(q == w)[0].tolist(), float(w), 'REPLACE')
            d.vertex_group = 'g'; d.vertex_group_factor = 1.; d.invert_vertex_group = True
        bpy.ops.object.modifier_apply(modifier='d'); m = o.data; m.calc_loop_triangles(); a = np.zeros(len(m.vertices) * 3, F); m.vertices.foreach_get('co', a); b = np.zeros(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', b); aus.append((a.reshape(-1, 3), b.reshape(-1, 3).astype(np.int64)))
    return aus
def entfalte(v, t, n, px, rand=4):
    import xatlas
    a = xatlas.Atlas(); a.add_mesh(v, t.astype(np.uint32), n); c = xatlas.ChartOptions(); c.max_cost = 4.; q = xatlas.PackOptions(); q.resolution = px; q.padding = rand; q.bruteForce = False; a.generate(c, q); m, i, uv = a[0]; return v[m], i.astype(np.int64), n[m], uv.astype(F), m
def raster(uv, t, W):
    """je Pixel: Dreieck und baryzentrische Lage"""
    tri = np.full((W, W), -1, np.int32); bar = np.zeros((W, W, 3), F); P = uv * W - .5
    for k in range(len(t)):
        a, b, c = P[t[k]]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - .5).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + .5).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, W - 1)
        if x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; s = 1 - u - w; e = .75 / max(np.sqrt(abs(d)), .7); m = (u > -e) & (w > -e) & (s > -e)
        old = tri[Y, X]; innen = (u >= 0) & (w >= 0) & (s >= 0); m &= (old < 0) | innen; tri[Y[m], X[m]] = k; bar[Y[m], X[m]] = np.stack([s, u, w], -1)[m]
    return tri, bar
def fuell(bild, da):
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(~da, return_distances=False, return_indices=True); return bild[i[0], i[1]]
def normalen(v, t, f=None):
    if f is not None: return grad(f, v, .006).astype(F)
    q = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = np.zeros_like(v)
    for i in range(3): np.add.at(n, t[:, i], q)
    return n / np.maximum(ln(n), 1e-9)[:, None]
def backe(f, fein, v, t, n, uv, W, ao_weite=.16):
    """Lage, Normale (Tangentenraum wie im Shader aus Ableitungen), Verschattung. fein = Feld mit Detail"""
    tri, bar = raster(uv, t, W); da = tri >= 0; T = t[tri[da]]; b = bar[da][..., None]; p = (v[T] * b).sum(1); N = (n[T] * b).sum(1); N /= ln(N)[:, None]
    for _ in range(4): d = stueck(f, p); p = p - N * np.clip(d, -.02, .02)[:, None]
    g = grad(fein, p, .0016); g0 = grad(f, p, .003); schlecht = (g0 * N).sum(-1) < .1; g[schlecht] = N[schlecht]
    e1, e2 = v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]; u1, u2 = uv[T[:, 1]] - uv[T[:, 0]], uv[T[:, 2]] - uv[T[:, 0]]; q = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; q = np.where(np.abs(q) < 1e-12, 1e-12, q); tx = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / q[:, None]; bx = (e2 * u1[:, :1] - e1 * u2[:, :1]) / q[:, None]
    tx -= N * (tx * N).sum(-1)[:, None]; tx /= np.maximum(ln(tx), 1e-9)[:, None]; hand = np.sign((np.cross(N, tx) * bx).sum(-1)); bt = np.cross(N, tx) * hand[:, None]; tn = np.stack([(g * tx).sum(-1), (g * bt).sum(-1), np.maximum((g * N).sum(-1), .05)], -1); tn /= ln(tn)[:, None]
    ao = 0
    for i, s in enumerate((.012, .035, .08, ao_weite)): ao = ao + np.clip(1 - stueck(f, p + g0 * s) / s, 0, 1) * (.34, .3, .26, .3)[i]
    return dict(da=da, p=p, n=g0, g=g, tn=tn, ao=np.clip(1 - ao, 0, 1))
def bild(werte, da):
    a = np.zeros(da.shape + (werte.shape[-1],), F); a[da] = werte; return (np.clip(fuell(a, da), 0, 1) * 255 + .5).astype(np.uint8)
def webp(a, q=85):
    from PIL import Image; b = io.BytesIO(); Image.fromarray(a).save(b, 'WEBP', quality=q, method=6, **({'exact': True} if a.shape[-1] == 4 else {})); return b.getvalue()
def schreibe(pfad, kopf, teile):
    """Datei: Laenge, JSON-Kopf, Rohdaten. teile = {name: bytes|array}"""
    pos = 0; kopf['teile'] = {}; roh = b''
    for k, w in teile.items(): w = w if isinstance(w, bytes) else w.tobytes(); w += b'\0' * (-len(w) % 4); kopf['teile'][k] = [pos, len(w)]; pos += len(w); roh += w
    j = json.dumps(kopf).encode(); j += b' ' * (-len(j) % 4); open(pfad, 'wb').write(len(j).to_bytes(4, 'little') + j + roh)
