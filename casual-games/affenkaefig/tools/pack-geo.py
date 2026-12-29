#!/usr/bin/env python3
"""Gelaende, Baeume, Hauskoerper und Luftbilder fuer Godot: python3 tools/pack-geo.py (liest public/geo, schreibt godot/data)"""
import base64, glob, json, os, shutil, sys, zlib
import numpy as np
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); G, O = R + '/public/geo', R + '/godot/data'; os.makedirs(O + '/a', exist_ok=True)
J = lambda n: json.load(open(f'{G}/{n}.json')); un = lambda s: np.frombuffer(zlib.decompress(base64.b64decode(s)), np.uint8)
def save(n, b):  # vorhandene Dateien bleiben: spaetere Werkzeuge (Gleise, Plaetze) haben sie ergaenzt; mit 'neu' wird alles frisch gebaut
    if os.path.exists(f'{O}/{n}.bin') and 'neu' not in sys.argv: return
    open(f'{O}/{n}.bin', 'wb').write(b); print(n, len(b) // 1024, 'kB')
h = J('hoehe'); w, H = h['w'], h['h']; b = un(h['d']); v = (b[:w * H].astype(np.int32) | b[w * H:].astype(np.int32) << 8).reshape(H, w); d = (v >> 1) ^ -(v & 1); hi = np.cumsum(np.cumsum(d, 0), 1).astype('<i2').view(np.uint8).reshape(H, w, 2)[:, :, ::-1]; Image.fromarray(hi.copy(), 'LA').save(O + '/hoehe.png', optimize=True); os.replace(O + '/hoehe.png', O + '/hoehe.bin'); print('hoehe', os.path.getsize(O + '/hoehe.bin') // 1024, 'kB')
hq = np.cumsum(np.cumsum(d, 0), 1) / 10
def gh(x, z): fx, fz = (x - h['x']) / 4, (z - h['z']) / 4; i, j = int(fx), int(fz); u, q = fx - i, fz - j; a, b_, c, d_ = hq[j, i], hq[j, i + 1], hq[j + 1, i], hq[j + 1, i + 1]; return a + (b_ - a) * u + (c - a) * q if u + q < 1 else d_ + (c - d_) * (1 - u) + (b_ - d_) * (1 - q)
# Hauskoerper fuer Zusammenstoesse: Mitte, Hoehe, Boden, Grundriss
B = J('haus'); b = un(B['d']); o = 0; out = []
for _ in range(B['n']):
    cx, cz = np.frombuffer(b[o:o + 4].tobytes(), '<i2') / 4; t, nv, npo = b[o + 4], int(b[o + 8]), int(b[o + 9]); o += 10; V = np.frombuffer(b[o:o + nv * 6].tobytes(), '<i2').reshape(-1, 3) / 10; o += nv * 6; g = None
    for _ in range(npo):
        k, n = b[o] >> 6, int(b[o] & 63); o += 1
        if n == 63: n = int(b[o]); o += 1
        if k == 0 and g is None: g = b[o:o + n]
        o += n
    out += [cx, cz, V[:, 2].max() * .9, gh(cx, cz), len(g)] + [q for i in g for q in (V[i][0], V[i][1])]
save('haeuser', np.array(out, '<f4').tobytes())
T = J('baum'); b = un(T['d']); nc = 29 * 32; n = T['n']; cnt = np.frombuffer(b[:nc * 2].tobytes(), '<u2'); f = [b[nc * 2 + n * i:nc * 2 + n * (i + 1)] for i in range(5)]; ch = np.repeat(np.arange(nc), cnt); W = 512; rows = -(-n // W); tex = np.zeros((rows * W, 4), np.uint8); tex2 = tex.copy(); tex[:n] = np.stack([f[0], f[1], f[2], f[3]], 1); tex2[:n] = np.stack([ch // 32, ch % 32, f[4], ch * 0], 1)
save('baeume', cnt.astype('<u4').tobytes() + np.array([n, rows], '<u4').tobytes() + tex.tobytes() + tex2.tobytes())
shutil.copy(G + '/karte.webp', O + '/karte.bin'); K = J('kacheln')['k']
for f in glob.glob(O + '/a/*'): os.remove(f)
for k in K: shutil.copy(f'{G}/a/{k}.webp', f'{O}/a/{k}.bin')
# Maske: rot Wasser, blau Strasse
M = json.load(open(O + '/map.json')); S = 2048; X0, Z0, WW, HH = h['x'], h['z'], (w - 1) * 4, (H - 1) * 4; im = Image.new('RGB', (S * 2, S * 2)); dr = ImageDraw.Draw(im); sx, sz = S * 2 / WW, S * 2 / HH
def read(s, k):
    a = np.frombuffer(base64.b64decode(s), '<i2'); i = 0
    while i < len(a): hd = a[i:i + k]; c = int(a[i + k]); i += k + 1; yield hd, a[i:i + c * 2].reshape(-1, 2) / 4; i += c * 2
px = lambda p: [((x - X0) * sx, (z - Z0) * sz) for x, z in p]
for hd, p in read(M['areas'], 1):
    if hd[0] in (1, 2, 9): dr.polygon(px(p), fill={1: (255, 0, 0), 2: (0, 255, 0), 9: (0, 0, 255)}[int(hd[0])])
WI = [13, 8, 6.8, 6, 4.2, 3.2, 1.8, 32, 14]
for hd, p in sorted(read(M['roads'], 2), key=lambda q: -q[0][0]):
    t = int(hd[0]); dr.line(px(p), fill=(0, 0, 0) if t == 6 else (0, 0, 255), width=max(1, round((WI[t] + 2) * sx)), joint='curve')
im.resize((S, S), Image.LANCZOS).save(O + '/maske.png', optimize=True); os.remove(O + '/maske.png') if os.path.exists(O + '/maske.bin') and 'neu' not in sys.argv else os.replace(O + '/maske.png', O + '/maske.bin'); print('maske', os.path.getsize(O + '/maske.bin') // 1024, 'kB')

# Blattwerk: nahe Buescheltextur (Laub, Nadel) und Fernbild (Laub, Nadel, Busch)
import colorsys, math, random
random.seed(7); U = random.uniform; q = 3
def leaf(d, x, y, r, needle, l):
    a = U(0, 6.28); c = tuple(round(v * 255) for v in colorsys.hls_to_rgb((U(95, 125) if needle else U(72, 98)) / 360, max(.02, l / 100), U(8, 22) / 100)) + (255,); ca, sa = math.cos(a), math.sin(a)
    P = [(-1.6, -.13), (1.6, -.13), (1.6, .13), (-1.6, .13)] if needle else [(-1, 0), (-.5, -.33), (0, -.4), (.5, -.33), (1, 0), (.5, .33), (0, .4), (-.5, .33)]
    d.polygon([((x + (u * ca - v * sa) * r) * q, (y + (u * sa + v * ca) * r) * q) for u, v in P], fill=c)
def done(im, n):
    a = np.asarray(im.resize((im.width // q, im.height // q), Image.LANCZOS)).copy(); m = a[:, :, 3] > 60; a[~m, :3] = a[m, :3].mean(0); Image.fromarray(a).save(f'{O}/{n}.png', optimize=True); os.replace(f'{O}/{n}.png', f'{O}/{n}.bin'); print(n, os.path.getsize(f'{O}/{n}.bin') // 1024, 'kB')
im = Image.new('RGBA', (512 * q, 256 * q)); d = ImageDraw.Draw(im)
for s in range(2):
    for i in range(1150): a, r = U(0, 6.28), random.random() ** .6 * 112; leaf(d, 128 + s * 256 + math.cos(a) * r, 128 + math.sin(a) * r * (.75 if s else 1), 11 if s else U(4, 8), s, U(38, 88) - r * .12)
done(im, 'zweig'); im = Image.new('RGBA', (768 * q, 256 * q)); d = ImageDraw.Draw(im)
for s in range(3):
    X = 128 + s * 256; P = []; N = 1500 if s == 1 else 1700
    if s < 2: d.polygon([((X + u) * q, v * q) for u, v in [(-7, 256), (-4, 110), (4, 110), (7, 256)]], fill=(106, 90, 76, 255))
    for i in range(N):
        if s == 1: t = random.random() ** .6; y = 6 + t * 222; wd = 8 + t * 78 * (.72 + .28 * math.sin(t * 38)); x = U(-wd, wd)
        else: a, r = U(0, 6.28), math.sqrt(random.random()); lo = .84 + .16 * math.sin(a * 5 + s); x = math.cos(a) * r * 112 * lo; y = 168 + math.sin(a) * r * 84 if s == 2 else 104 + math.sin(a) * r * 100 * lo
        y = min(y, 252); leaf(d, X + x, y, 7 if s == 1 else U(5, 10), s == 1, 24 + i / N * 34 + (1 - y / 256) * 26 - x * .05 + U(-9, 9))
done(im, 'baumbild')
