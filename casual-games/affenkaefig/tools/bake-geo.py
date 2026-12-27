#!/usr/bin/env python3
"""Baut Mendig aus amtlichen offenen Daten: python3 tools/bake-geo.py <Ordner mit lod/ dgm/ dom/ dop/> [hoehe|haus|baum|bild]
Quelle: (c) GeoBasis-DE / LVermGeoRP, dl-de/by-2-0, www.lvermgeo.rlp.de (Daten bearbeitet). Braucht numpy, rasterio, pyproj, scipy, Pillow.
Schreibt public/geo/. Spielkoordinaten wie tools/bake-map.py: x Osten, z Sueden, Meter, Hoehe 0 = Festivalplatz."""
import base64, glob, json, math, os, re, sys, zlib
import numpy as np, rasterio
from rasterio.windows import Window
from pyproj import Transformer
from PIL import Image
LAT0, LON0 = 50.3632, 7.3110
KX, KZ = 111320 * math.cos(math.radians(LAT0)), 111230
X0, X1, Z0, Z1, CH, GS = -5376, 2048, -6912, 1280, 256, 4
SRC = sys.argv[1]; WHAT = sys.argv[2] if len(sys.argv) > 2 else 'alles'
OUT = os.path.join(os.path.dirname(__file__), '../public/geo'); os.makedirs(OUT + '/a', exist_ok=True)
to_utm, to_ll = Transformer.from_crs(4326, 25832, always_xy=True), Transformer.from_crs(25832, 4326, always_xy=True)
def utm(x, z): return to_utm.transform(LON0 + np.asarray(x) / KX, LAT0 - np.asarray(z) / KZ)
def game(e, n): lo, la = to_ll.transform(e, n); return (np.asarray(lo) - LON0) * KX, -(np.asarray(la) - LAT0) * KZ
E0, E1, N0, N1 = 374000, 382000, 5578000, 5588000
def mosaic(kind):
    a = np.full((N1 - N0, E1 - E0), np.nan, np.float32)
    for f in glob.glob(f'{SRC}/{kind}/*.tif'):
        with rasterio.open(f) as d: t = d.transform; r, c = int(N1 - t.f), int(t.c - E0); b = d.read(1).astype(np.float32); b[b < -900] = np.nan; a[r:r + 1000, c:c + 1000] = b
    print(kind, 'Luecken', int(np.isnan(a).sum())); return np.nan_to_num(a, nan=float(np.nanmedian(a)))
def sample(a, e, n):
    c, r = np.clip(np.asarray(e) - E0 - .5, 0, a.shape[1] - 1.01), np.clip(N1 - np.asarray(n) - .5, 0, a.shape[0] - 1.01); i, j = c.astype(int), r.astype(int); u, v = c - i, r - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v
pack = lambda b: base64.b64encode(zlib.compress(b, 9)).decode()
def write(name, o): p = f'{OUT}/{name}.json'; json.dump(o, open(p, 'w'), separators=(',', ':')); print(name, os.path.getsize(p) // 1024, 'kB')

dgm = mosaic('dgm'); BASE = float(sample(dgm, *utm(0, 20))); print('Basis', BASE)
gx, gz = np.arange(X0, X1 + 1, GS), np.arange(Z0, Z1 + 1, GS); GX, GZ = np.meshgrid(gx, gz)
def grid():
    from scipy.ndimage import uniform_filter
    h = sample(uniform_filter(dgm, 3), *utm(GX, GZ)) - BASE; d = np.hypot(GX, (GZ - 14) * .85); k = np.clip((d - 88) / 60, 0, 1); k = k * k * (3 - 2 * k); return h * k  # Festivalplatz eben
H = grid()
def hq(x, z): # dieselbe Dreiecksteilung wie im Spiel
    fx, fz = np.clip((np.asarray(x) - X0) / GS, 0, len(gx) - 1.001), np.clip((np.asarray(z) - Z0) / GS, 0, len(gz) - 1.001); i, j = fx.astype(int), fz.astype(int); u, v = fx - i, fz - j; a, b, c, d = H[j, i], H[j, i + 1], H[j + 1, i], H[j + 1, i + 1]
    return np.where(u + v < 1, a + (b - a) * u + (c - a) * v, d + (c - d) * (1 - u) + (b - d) * (1 - v))
if WHAT in ('alles', 'hoehe'):
    q = np.round(H * 10).astype(np.int32); print('Hoehen', H.min(), H.max(), 'Stadt', hq([-2187, -2500, -2052], [-1012, -934, -1579]))
    p = q.copy(); p[:, 1:] -= q[:, :-1]; p[1:, 0] -= q[:-1, 0]; r = p.copy(); r[1:, 1:] -= p[:-1, 1:]; z = ((r << 1) ^ (r >> 31)).astype(np.uint16); b = z.reshape(-1)
    write('hoehe', dict(w=len(gx), h=len(gz), x=X0, z=Z0, s=GS, d=pack((b & 255).astype(np.uint8).tobytes() + (b >> 8).astype(np.uint8).tobytes())))

class Photo:
    def __init__(s): s.d = {}; [s.d.__setitem__((int(re.search(r'_32_(\d+)_(\d+)_2', f)[1]), int(re.search(r'_32_(\d+)_(\d+)_2', f)[2])), rasterio.open(f)) for f in glob.glob(f'{SRC}/dop/*.jp2')]
    def read(s, e0, n0, e1, n1, px): # Ausschnitt in px Meter je Pixel, auch ueber Kachelgrenzen
        W, Hh = round((e1 - e0) / px), round((n1 - n0) / px); o = np.zeros((Hh, W, 3), np.uint8)
        for (a, b), d in s.d.items():
            x0, x1, y0, y1 = max(e0, a * 1000), min(e1, a * 1000 + 2000), max(n0, b * 1000), min(n1, b * 1000 + 2000)
            if x1 <= x0 or y1 <= y0: continue
            c0, c1, r0, r1 = round((x0 - e0) / px), round((x1 - e0) / px), round((n1 - y1) / px), round((n1 - y0) / px)
            if c1 <= c0 or r1 <= r0: continue
            o[r0:r1, c0:c1] = np.moveaxis(d.read([1, 2, 3], window=Window((x0 - a * 1000) / .2, (b * 1000 + 2000 - y1) / .2, (x1 - x0) / .2, (y1 - y0) / .2), out_shape=(3, r1 - r0, c1 - c0), resampling=rasterio.enums.Resampling.average), 0, 2)
        return o
def warp(ph, x0, z0, x1, z1, n, px): # Spielrechteck -> Bild n*n
    e, m = utm([x0, x1, x1, x0], [z0, z0, z1, z1]); pad = 4 * px; a, b, c, d = math.floor(min(e) - pad), math.floor(min(m) - pad), math.ceil(max(e) + pad), math.ceil(max(m) + pad); im = Image.fromarray(ph.read(a, b, c, d, px))
    P = [((e[i] - a) / px, (d - m[i]) / px) for i in range(4)]; return im.transform((n[0], n[1]), Image.QUAD, (*P[0], *P[3], *P[2], *P[1]), Image.BICUBIC)

def buildings():
    out = []; num = lambda s: np.array(s.split(), float).reshape(-1, 3)
    for f in sorted(glob.glob(f'{SRC}/lod/*.gml')):
        for blk in open(f).read().split('<bldg:Building ')[1:]:
            fn = re.search(r'<bldg:function>\w*?_(\d+)<', blk); parts = []
            for kind, body in re.findall(r'<bldg:(Roof|Wall|Ground)Surface .*?>(.*?)</bldg:\1Surface>', blk, re.S):
                for pl in re.findall(r'<gml:exterior>.*?<gml:posList[^>]*>(.*?)</gml:posList>', body, re.S): parts.append((kind, num(pl)[:-1]))
            if parts: out.append((int(fn[1]) if fn else 1000, parts))
    return out
if WHAT in ('alles', 'haus'):
    ph = Photo(); B = buildings(); print('Gebaeude roh', len(B)); buf = bytearray(); n = 0; hts = []; cache = {}
    ov = {}
    for fn, parts in B:
        allp = np.concatenate([p for _, p in parts]); x, z = game(allp[:, 0], allp[:, 1]); cx, cz = (x.min() + x.max()) / 2, (z.min() + z.max()) / 2
        if not (X0 + 60 < cx < X1 - 60 and Z0 + 60 < cz < Z1 - 60) or math.hypot(cx, cz) < 70: continue
        gr = [p for k, p in parts if k == 'Ground']
        if not gr: continue
        g = max(gr, key=len); fx, fz = game(g[:, 0], g[:, 1]); ar = abs(np.dot(fx, np.roll(fz, 1)) - np.dot(fz, np.roll(fx, 1))) / 2
        if ar < 9: continue
        base = float(hq(cx, cz)); lo = min(float(allp[:, 2].min()) - BASE, base); top = float(allp[:, 2].max()) - BASE - base
        if top < 1.7: continue
        # Dachfarbe aus dem Luftbild
        key = (int(cx // 256), int(cz // 256))
        if key not in ov: ov[key] = np.asarray(warp(ph, key[0] * 256, key[1] * 256, key[0] * 256 + 256, key[1] * 256 + 256, (256, 256), .8))
        im = ov[key]; ix, iz = int(cx - key[0] * 256), int(cz - key[1] * 256); r = max(1, int(math.sqrt(ar) / 4)); c = np.median(im[max(0, iz - r):iz + r + 1, max(0, ix - r):ix + r + 1].reshape(-1, 3), axis=0)
        t = 2 if fn in (3040, 3041, 3042, 3043, 3044, 3046, 3047, 3048) else 3 if fn in (2463, 2461, 2513, 2523) or ar < 30 else 1 if 2000 <= fn < 3000 or ar > 900 else 0
        V, idx, P = [], {}, []
        def vid(q): k = tuple(q); (k in idx) or (idx.__setitem__(k, len(V)), V.append(k)); return idx[k]
        polys = []
        for k, p in parts:
            if k == 'Ground' and p is not g: continue
            px, pz = game(p[:, 0], p[:, 1]); ids = [vid((round((a - cx) * 10), round((c_ - cz) * 10), round((h - BASE - base) * 10))) for a, c_, h in zip(px, pz, p[:, 2])]; ids = [q for i, q in enumerate(ids) if q != ids[i - 1]]
            if len(ids) > 2: polys.append(({'Ground': 0, 'Wall': 1, 'Roof': 2}[k], ids))
        if len(V) > 255 or len(polys) > 255 or not any(k == 0 for k, _ in polys): continue
        buf += np.array([round(cx * 4), round(cz * 4)], '<i2').tobytes() + bytes([t, int(c[0]), int(c[1]), int(c[2]), len(V), len(polys)]); buf += np.array(V, '<i2').tobytes()
        for k, ids in polys: buf += bytes([k * 64 + min(63, len(ids))]) + (bytes([len(ids)]) if len(ids) >= 63 else b'') + bytes(ids)
        n += 1; hts.append(top)
    print('Gebaeude', n, 'Hoehe Median', np.median(hts), 'max', max(hts)); write('haus', dict(n=n, d=pack(bytes(buf))))

if WHAT in ('alles', 'baum'):
    from scipy.ndimage import maximum_filter, gaussian_filter, binary_dilation
    from rasterio.features import rasterize
    dom = mosaic('dom'); ch = dom - dgm; ph = Photo(); shapes = [([(e, n_) for e, n_, _ in p] + [tuple(p[0][:2])]) for _, ps in buildings() for k, p in ps if k == 'Ground' and len(p) > 2]
    mask = rasterize([dict(type='Polygon', coordinates=[s]) for s in shapes], out_shape=dgm.shape, transform=rasterio.transform.from_origin(E0, N1, 1, 1)).astype(bool); mask = binary_dilation(mask, iterations=1); ch[mask] = 0
    rgb = ph.read(E0, N0, E1, N1, 1.0).astype(np.float32); sm = np.stack([gaussian_filter(rgb[..., i], 1.2) for i in range(3)], -1); green = 2 * sm[..., 1] - sm[..., 0] - sm[..., 2]; lum = sm.mean(-1); veg = (green > 6)
    s = gaussian_filter(ch, .7); tall = (s > 3.2) & (s < 45) & veg & (s == maximum_filter(s, 7)); bush = (s > .8) & (s <= 3.2) & veg & (green > 12) & (s == maximum_filter(s, 5)); rows = []
    for m, typ in ((tall, 0), (bush, 1)):
        r, c = np.nonzero(m); e, n_ = E0 + c + .5, N1 - r - .5; x, z = game(e, n_); ok = (x > X0) & (x < X1) & (z > Z0) & (z < Z1) & (np.hypot(x, z - 14) > 118); r, c, x, z = r[ok], c[ok], x[ok], z[ok]
        if typ: # Buesche nur in Siedlungen
            near = maximum_filter(mask[::8, ::8].astype(np.uint8), 7).astype(bool); ok = near[np.minimum(r // 8, near.shape[0] - 1), np.minimum(c // 8, near.shape[1] - 1)]; r, c, x, z = r[ok], c[ok], x[ok], z[ok]
        col = sm[r, c]; con = (col[:, 1] < 78) & (col[:, 2] > col[:, 0] * .82)
        rows.append(np.stack([x, z, s[r, c], col[:, 0], col[:, 1], col[:, 2], np.where(typ, 2, con.astype(int))], 1))
    T = np.concatenate(rows); print('Baeume', len(rows[0]), 'Nadel', int(rows[0][:, 6].sum()), 'Buesche', len(rows[1]))
    ci, cj = ((T[:, 0] - X0) // CH).astype(int), ((T[:, 1] - Z0) // CH).astype(int); o = np.lexsort((T[:, 0], cj, ci)); T, ci, cj = T[o], ci[o], cj[o]; nc = (X1 - X0) // CH, (Z1 - Z0) // CH; cnt = np.zeros(nc, np.uint16); np.add.at(cnt, (ci, cj), 1)
    lx, lz = (T[:, 0] - X0 - ci * CH).astype(np.uint8), (T[:, 1] - Z0 - cj * CH).astype(np.uint8); g = np.clip(T[:, 4], 0, 255); hue = np.clip((T[:, 3] - T[:, 5]) / 4 + 8, 0, 15).astype(np.uint8); shade = np.clip(g / 12, 0, 15).astype(np.uint8)
    write('baum', dict(n=len(T), d=pack(cnt.astype('<u2').tobytes() + lx.tobytes() + lz.tobytes() + (np.clip(T[:, 2] * 5, 1, 255)).astype(np.uint8).tobytes() + (hue * 16 + shade).astype(np.uint8).tobytes() + T[:, 6].astype(np.uint8).tobytes())))

if WHAT in ('alles', 'bild'):
    from concurrent.futures import ProcessPoolExecutor
    dens = {}
    for f in glob.glob(f'{SRC}/lod/*.gml'):
        for m in re.finditer(r'<gml:lowerCorner>|<bldg:lod2TerrainIntersection>.*?<gml:posList[^>]*>(\S+) (\S+)', open(f).read(), re.S):
            if m[1]: x, z = game(float(m[1]), float(m[2])); k = (int(x // CH), int(z // CH)); dens[k] = dens.get(k, 0) + 1
    ph = Photo(); full = warp(ph, X0, Z0, X1, Z1, (3712, 4096), 2.0); full.save(f'{OUT}/karte.webp', quality=72, method=6); print('karte', os.path.getsize(f'{OUT}/karte.webp') // 1024, 'kB')
    fine = []
    def one(k):
        i, j = k; x, z = i * CH, j * CH; big = k in FINE; im = warp(Photo() if False else PH, x, z, x + CH, z + CH, (1024, 1024) if big else (512, 512), .25 if big else .5); p = f'{OUT}/a/{i}_{j}.webp'; im.save(p, quality=62 if big else 58, method=5); return os.path.getsize(p)
    town = lambda k: (k[0] * CH > -3700 and k[0] * CH < 800 and k[1] * CH > -2300) or (k[0] * CH < -3900 and -4800 < k[1] * CH < -4000)
    FINE = {k for k, v in dens.items() if v >= 6 and town(k)} | {(i, j) for i in range(-2, 2) for j in range(-1, 1)}; PH = ph
    ks = sorted(FINE | {(i, j) for i in range(-15, 5) for j in range(-10, 3)} | {(i, j) for i in range(-21, -8) for j in range(-24, -10)}); ks = [(i, j) for i, j in ks if X0 <= i * CH < X1 and Z0 <= j * CH < Z1]
    import multiprocessing as mp
    size = 0
    for f in glob.glob(OUT + '/a/*'): os.remove(f)
    from concurrent.futures import ThreadPoolExecutor
    for k in ks: size += one(k)
    print('Kacheln', len(ks), 'fein', len(FINE), size // 1024, 'kB'); write('kacheln', dict(k=[f'{i}_{j}' for i, j in ks]))
