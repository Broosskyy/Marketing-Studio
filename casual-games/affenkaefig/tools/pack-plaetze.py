#!/usr/bin/env python3
"""Flugplatzflaechen, Hangars und befestigte Flaechen: python3 tools/pack-plaetze.py <osm.json>. Schreibt data/platz.bin, data/hallen.json und den Gruenkanal von data/maske.bin"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt as edt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); O = R + '/godot/data'
E = json.load(open(sys.argv[1]))['elements']; nd = {x['id']: (x['lat'], x['lon']) for x in E if x['type'] == 'node' and 'lat' in x}
def g(q): return (q[1] - 7.3110) * 111320 * math.cos(math.radians(50.3632)), -(q[0] - 50.3632) * 111320
def pkt(x): return [g(q) for q in ([(q['lat'], q['lon']) for q in x.get('geometry', []) if q] or [nd[i] for i in x.get('nodes', []) if i in nd])]
W = [(x.get('tags', {}), pkt(x)) for x in E if x['type'] == 'way']; W = [w for w in W if len(w[1]) > 1]
# Haeuser
B = []; a = np.fromfile(O + '/haeuser.bin', '<f4'); o = 0
while o < len(a): c = a[o:o + 5]; n = int(c[4]); B.append((c, a[o + 5:o + 5 + 2 * n].reshape(-1, 2) + c[:2])); o += 5 + 2 * n
# 1) Flugplatz: Befestigung, gelbe Leitlinie, Betonanteil; 1 m je Pixel
X0, Z0, w, h, U = -720, -700, 1856, 1344, 2; bel = Image.new('L', (w * U, h * U)); bet = bel.copy(); lin = bel.copy(); D1, D2, D3 = map(ImageDraw.Draw, (bel, bet, lin)); P = lambda p: [((x - X0) * U, (z - Z0) * U) for x, z in p]
def strich(d, p, b, f=255):
    q = P(p); d.line(q, fill=f, width=int(b * U), joint='curve')
    for x, z in (q[0], q[-1]): r = b * U / 2; d.ellipse((x - r, z - r, x + r, z + r), fill=f)
for t, p in W:
    k = t.get('aeroway')
    if k == 'runway' and t.get('surface') == 'asphalt': D1.line(P(p), fill=255, width=36 * U)
    if k == 'taxiway': strich(D1, p, 15); strich(D2, p, 15); strich(D3, p, .3 if U < 3 else .3)
    if k in ('apron', 'helipad'): D1.polygon(P(p), fill=255); D2.polygon(P(p), fill=255)
hal = []
for t, p in W:
    if t.get('aeroway') != 'hangar': continue
    q = np.array(p[:-1]); best = None
    for i in range(len(p) - 1):
        d = np.subtract(p[i + 1], p[i]); L = np.hypot(*d)
        if L < 8: continue
        d = d / L; e = np.array([-d[1], d[0]]); u, v = q @ d, q @ e; A = np.ptp(u) * np.ptp(v)
        if best is None or A < best[0] - 1: best = (A, d, e, (u.min() + u.max()) / 2, (v.min() + v.max()) / 2, np.ptp(u) / 2, np.ptp(v) / 2)
    _, d, e, cu, cv, hu, hv = best; c = d * cu + e * cv; hx = [b for b in B if np.hypot(*(b[0][:2] - c)) < 25 and b[0][2] > 4]; hoch = max((float(b[0][2]) / .9 for b in hx), default=8.)
    belag = np.array([(x, z) for t2, p2 in W if t2.get('aeroway') in ('taxiway', 'apron') for i in range(len(p2) - 1) for x, z in np.linspace(p2[i], p2[i + 1], 12)]); wahl = []
    for n, hn, hs, ax in ((d, hu, hv, e), (-d, hu, hv, e), (e, hv, hu, d), (-e, hv, hu, d)): m = c + n * hn; wahl.append((np.hypot(*(belag - m - n * 6).T).min() - hs * .35, n, hn, hs))
    _, n, hn, hs = min(wahl, key=lambda q: q[0]); hal.append(dict(c=[round(float(q), 2) for q in c], n=[round(float(q), 5) for q in n], tief=round(float(hn), 2), breit=round(float(hs), 2), hoch=round(hoch, 1))); ax = np.array([-n[1], n[0]]); m = c + n * hn
    vor = [m - ax * hs * 1.05, m + ax * hs * 1.05, m + ax * hs * 1.05 + n * 34, m - ax * hs * 1.05 + n * 34]; D1.polygon(P(vor), fill=255); D2.polygon(P(vor), fill=255)
def feld(im, r): m = np.asarray(im) > 127; s = (edt(m) - edt(~m)) / U; return np.clip(s / r * .5 + .5, 0, 1)[::U, ::U]
ln = np.clip(1 - edt(np.asarray(lin) < 128) / U / 4, 0, 1)[::U, ::U]; im = np.stack([feld(bel, 4), ln, feld(bet, 4)], -1); Image.fromarray((im * 255).astype(np.uint8)).save(O + '/platz.webp', lossless=True, method=6); os.replace(O + '/platz.webp', O + '/platz.bin')
json.dump(dict(rahmen=[X0, Z0, w, h], hallen=hal), open(O + '/hallen.json', 'w')); print(len(hal), 'Hangars', os.path.getsize(O + '/platz.bin') // 1024, 'kB'); [print(q) for q in hal]
# 2) Befestigt im ganzen Gebiet: Hoefe, Parkplaetze, Zufahrten
M = np.asarray(Image.open(O + '/maske.bin').convert('RGB')).copy(); S = 2048; sx, sz = S / 7424, S / 8192; Q = lambda p: [((x + 5376) * sx * 2, (z + 6912) * sz * 2) for x, z in p]; im = Image.new('L', (S * 2, S * 2)); D = ImageDraw.Draw(im)
for c, p in B: D.polygon(Q(p), fill=255)
im = im.filter(ImageFilter.MaxFilter(9)); D = ImageDraw.Draw(im)
for t, p in W:
    if t.get('amenity') == 'parking' or t.get('aeroway') in ('apron', 'helipad') or t.get('highway') == 'pedestrian' and p[0] == p[-1]: D.polygon(Q(p), fill=255)
    if t.get('highway') in ('service', 'residential', 'living_street'): D.line(Q(p), fill=255, width=6)
M[:, :, 1] = np.asarray(im.filter(ImageFilter.GaussianBlur(2)).resize((S, S), Image.BOX)); Image.fromarray(M).save(O + '/maske.png', optimize=True); os.replace(O + '/maske.png', O + '/maske.bin'); print('maske', os.path.getsize(O + '/maske.bin') // 1024, 'kB')
json.dump([[round(v, 1) for q in p for v in q] for t, p in W if t.get('amenity') == 'parking' and len(p) > 3], open(O + '/parken.json', 'w'), separators=(',', ':'))
