#!/usr/bin/env python3
"""Einzelheiten aus der Laserscan-Punktwolke: Gartenmauern, Hecken, Dachgauben, Schornsteine und die beim Ueberflug geparkten Autos.
Aufruf: python3 tools/pack-laser.py <Ordner mit las/ dgm/ lod/>  -> daten/laser.json     Braucht laspy[lazrs], numpy, scipy, scikit-image, rasterio, pyproj.
Quelle: (c) GeoBasis-DE / LVermGeoRP, dl-de/by-2-0, www.lvermgeo.rlp.de (Daten bearbeitet)"""
import glob, json, math, os, re, sys
import multiprocessing as mp, numpy as np, laspy, rasterio
from rasterio.features import rasterize
from pyproj import Transformer
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from skimage.measure import regionprops
from skimage.transform import probabilistic_hough_line
KX, KZ, S, R = 111320 * math.cos(math.radians(50.3632)), 111230, .25, 4000 # Raster 0,25 m
ll = Transformer.from_crs(25832, 4326, always_xy=True); SRC = sys.argv[1]
def spiel(e, n): lo, la = ll.transform(e, n); return (np.asarray(lo) - 7.3110) * KX, -(np.asarray(la) - 50.3632) * KZ
def basis(): # Hoehe des Festivalplatzes wie in bake-geo.py
    e, n = Transformer.from_crs(4326, 25832, always_xy=True).transform(7.3110, 50.3632 - 20 / KZ)
    with rasterio.open(glob.glob(f'{SRC}/dgm/dgm1_32_{int(e // 1000)}_{int(n // 1000)}_*.tif')[0]) as d: return float(next(d.sample([(e, n)]))[0])
def daecher(e0, n0): # Dachhoehe und Umrisse aus LoD2
    dach = np.full((R, R), np.nan, np.float32); grund = np.zeros((R, R), bool); T = rasterio.transform.from_origin(e0, n0 + 1000, S, S)
    for f in glob.glob(f'{SRC}/lod/*.gml'):
        a, b = map(int, re.search(r'_32_(\d+)_(\d+)_', f).groups())
        if not (a * 1000 - 100 < e0 + 1000 and a * 1000 + 2100 > e0 and b * 1000 - 100 < n0 + 1000 and b * 1000 + 2100 > n0): continue
        for kind, body in re.findall(r'<bldg:(Roof|Ground)Surface .*?>(.*?)</bldg:\1Surface>', open(f).read(), re.S):
            for pl in re.findall(r'<gml:exterior>.*?<gml:posList[^>]*>(.*?)</gml:posList>', body, re.S):
                p = np.array(pl.split(), float).reshape(-1, 3); x0, x1, y0, y1 = p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()
                if x1 < e0 or x0 > e0 + 1000 or y1 < n0 or y0 > n0 + 1000 or len(p) < 4: continue
                c0, c1, r0, r1 = max(0, int((x0 - e0) / S)), min(R, int((x1 - e0) / S) + 1), max(0, int((n0 + 1000 - y1) / S)), min(R, int((n0 + 1000 - y0) / S) + 1)
                if c1 <= c0 or r1 <= r0: continue
                m = rasterize([dict(type='Polygon', coordinates=[[tuple(q[:2]) for q in p]])], out_shape=(r1 - r0, c1 - c0), transform=T * T.translation(c0, r0)).astype(bool)
                if kind == 'Ground': grund[r0:r1, c0:c1] |= m; continue
                o = p.mean(0); A = np.c_[p[:, 0] - o[0], p[:, 1] - o[1], np.ones(len(p))]; k = np.linalg.lstsq(A, p[:, 2] - o[2], rcond=None)[0]
                C, Q = np.meshgrid(e0 + (np.arange(c0, c1) + .5) * S - o[0], n0 + 1000 - (np.arange(r0, r1) + .5) * S - o[1]); z = k[0] * C + k[1] * Q + k[2] + o[2]; t = dach[r0:r1, c0:c1]; t[m] = np.fmax(t[m], z[m])
    return dach, grund
def kachel(f):
    a, b = map(int, re.search(r'(\d+)_(\d+)\.laz', f).groups()); e0, n0 = a * 1000, b * 1000; l = laspy.read(f); X, Y, Z = np.asarray(l.x), np.asarray(l.y), np.asarray(l.z, np.float32); c = np.asarray(l.classification); mehr = np.asarray(l.number_of_returns) > 1
    with rasterio.open(glob.glob(f'{SRC}/dgm/dgm1_32_{a}_{b}_*.tif')[0]) as d: g = nd.zoom(np.pad(d.read(1).astype(np.float32), 1, mode='edge'), 4, order=1, grid_mode=True, mode='grid-constant')[4:-4, 4:-4]
    i = np.clip(((n0 + 1000 - Y) / S).astype(int), 0, R - 1) * R + np.clip(((X - e0) / S).astype(int), 0, R - 1); o = c == 20
    top = np.full(R * R, -99, np.float32); np.maximum.at(top, i[o], Z[o]); top = top.reshape(R, R); h = top - g; h[top < 0] = 0
    n_ = np.bincount(i[o], minlength=R * R).reshape(R, R); v_ = np.bincount(i[o & mehr], minlength=R * R).reshape(R, R); boden = np.bincount(i[~o], minlength=R * R).reshape(R, R) > 0
    dach, grund = daecher(e0, n0); haus = nd.binary_dilation(grund, iterations=3); W, G, A = [], [], []
    ort = lambda r, q: spiel(e0 + (np.asarray(q) + .5) * S, n0 + 1000 - (np.asarray(r) + .5) * S)
    # --- parkende Autos: Klumpen von Autogroesse, oben glatt ---
    m = (h > .45) & (h < 2.3) & ~haus; voll = nd.binary_closing(m, iterations=2) & ~haus; lab, _ = nd.label(nd.binary_opening(voll, iterations=2)); auto = np.zeros_like(m)
    for p in regionprops(lab):
        if not 60 < p.area < 210: continue
        L_, B_ = p.axis_major_length * S, p.axis_minor_length * S; s = p.slice; d = (lab[s] == p.label) & (n_[s] > 0)
        if not (3.4 < L_ < 6 and 1.35 < B_ < 2.5 and p.solidity > .86 and d.sum() > 25): continue
        hh = np.percentile(h[s][d], 90)
        if not 1.2 < hh < 2.2 or v_[s][d].sum() / n_[s][d].sum() > .3: continue
        x, z = ort(*p.centroid); w = p.orientation; A.append([round(float(x), 1), round(float(z), 1), round(w % math.pi, 2), round(float(hh), 1)]); auto[s] |= lab[s] == p.label
    # --- Mauern und Hecken: schmale lange Ruecken ---
    m &= ~nd.binary_dilation(auto, iterations=3); hoch = nd.maximum_filter(h, 7) > 3.2; m &= ~hoch; m = nd.binary_closing(m, iterations=2) & ~haus; dist = nd.distance_transform_edt(m) * S; breit = nd.maximum_filter(dist, 7); m &= breit < 1.15
    lab, k = nd.label(m, np.ones((3, 3))); gr = np.bincount(lab.ravel()); m &= gr[lab] > 40; sk = skeletonize(m); rest = m.copy()
    for r0 in range(0, R, 500):
        for c0 in range(0, R, 500):
            teil = sk[r0:r0 + 500, c0:c0 + 500]
            if teil.sum() < 14: continue
            for (x0, y0), (x1, y1) in sorted(probabilistic_hough_line(teil, threshold=10, line_length=14, line_gap=5, rng=1), key=lambda s: -math.dist(*s)):
                n = int(math.dist((x0, y0), (x1, y1))) + 1; q = np.linspace(x0, x1, n) + c0; r = np.linspace(y0, y1, n) + r0; ri, qi = r.round().astype(int), q.round().astype(int)
                if rest[ri, qi].mean() < .8: continue
                dx, dy = (x1 - x0) / n, (y1 - y0) / n; hs, nn, vv = [], 0, 0; bb = 2 * float(np.median(dist[ri, qi]))
                for t in range(-4, 5):
                    a_, b_ = np.clip((r + dx * t).round().astype(int), 0, R - 1), np.clip((q - dy * t).round().astype(int), 0, R - 1); hs.append(h[a_, b_]); nn += n_[a_, b_].sum(); vv += v_[a_, b_].sum(); rest[a_, b_] = False
                hm = float(np.median(np.max(hs, 0))); streu = float(np.std(np.max(hs, 0)))
                if not .5 < hm < 2.6 or n * S < 3.5: continue
                art = 0 if vv / max(1, nn) > .16 or bb > .95 or streu > .28 else 1
                (xa, xb), (za, zb) = ort([r[0], r[-1]], [q[0], q[-1]]); W.append([round(float(v), 1) for v in (xa, za, xb, zb)] + [round(hm, 1), round(min(1.6, max(.3, bb)), 1), art])
    # --- Dachaufbauten: was ueber die LoD2-Dachflaeche ragt ---
    ub = np.where(np.isnan(dach) | (top < 0), 0, top - np.nan_to_num(dach)); ub[ub > 4] = 0; d = nd.binary_closing(ub > .45, iterations=1); d &= nd.binary_erosion(~np.isnan(dach), iterations=1); lab, k = nd.label(d)
    gx, gy = nd.gaussian_filter(np.nan_to_num(dach), 2, order=(0, 1)), nd.gaussian_filter(np.nan_to_num(dach), 2, order=(1, 0))
    for p in regionprops(lab, intensity_image=ub):
        s = p.slice; q = (lab[s] == p.label) & (n_[s] > 0); fl = p.area * S * S
        if q.sum() < 3 or v_[s][q].sum() / max(1, n_[s][q].sum()) > .7: continue
        x, z = ort(*p.centroid); t = float(np.percentile(top[s][q], 85)) - BASE; ho = float(np.percentile(ub[s][q], 85))
        if .15 < fl < 1.9 and .5 < ho < 3 and p.axis_major_length * S < 2.2: G.append([0, round(float(x), 1), round(float(z), 1), round(t, 1), round(ho, 1)])
        elif 2.2 < fl < 26 and p.solidity > .72 and .5 < ho < 2.8:
            r, c_ = map(int, p.centroid); ax, ay = float(gx[r, c_]), float(gy[r, c_]); nei = math.hypot(ax, ay)
            if nei < .04: continue
            w = math.atan2(-ax, -ay) # bergab: Osten = +x, Bildzeile nach unten = Sueden = +z
            rr, cc = np.nonzero(q); l_ = ((cc - cc.mean()) * math.cos(w) - (rr - rr.mean()) * math.sin(w)) * S; t_ = ((cc - cc.mean()) * math.sin(w) + (rr - rr.mean()) * math.cos(w)) * S; br, ti = float(np.ptp(l_)) + S, float(np.ptp(t_)) + S
            if br < 1 or ti < .8 or br > 9: continue
            G.append([1, round(float(x), 1), round(float(z), 1), round(t, 1), round(ho, 1), round(w, 2), round(br, 1), round(ti, 1)])
    print(os.path.basename(f), 'Mauern/Hecken', len(W), 'davon Hecke', sum(w[6] == 0 for w in W), 'Schornsteine', sum(g[0] == 0 for g in G), 'Gauben', sum(g[0] == 1 for g in G), 'Autos', len(A), flush=True); return W, G, A
BASE = basis()
if __name__ == '__main__':
    F = sorted(glob.glob(f'{SRC}/las/*.laz')); print('Basis', round(BASE, 2), len(F), 'Kacheln')
    with mp.get_context('fork').Pool(3) as p: E = p.map(kachel, F, 1)
    o = dict(kacheln=[list(map(int, re.search(r'(\d+)_(\d+)\.laz', f).groups())) for f in F], waende=sum((e[0] for e in E), []), dach=sum((e[1] for e in E), []), autos=sum((e[2] for e in E), [])); p = os.path.join(os.path.dirname(__file__), '../daten/laser.json') if len(sys.argv) < 3 else sys.argv[2]
    json.dump(o, open(p, 'w'), separators=(',', ':')); print({k: len(v) for k, v in o.items()}, os.path.getsize(p) // 1000, 'kB')
