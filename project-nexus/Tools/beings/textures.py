"""Surfaces of the playable beings: every bead and planet is painted on its own sphere, so there is no seam and no pole that shows.
u runs around the axis, v from one end of the axis to the other. Patterns follow Tools/concept (fig_k.k2, fig_l.l6), from which the concept pictures were made.
  python textures.py [name ...]      writes Resources/Textures/being_<name>_A/_N/_M.png
A albedo (sRGB), N normal along u and v, M metal, occlusion, height, half the smoothness factor (see NxEvaluate in Nexus.hlsl)."""
import sys, os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Unity/Assets/Nexus/Resources/Textures/')
W, H = 1024, 512
u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
a, b = u * 2 * np.pi, v * np.pi
P = np.stack([np.cos(a) * np.sin(b), np.cos(b), np.sin(a) * np.sin(b)], -1)      # unit sphere, y is the axis
Y = P[..., 1]


def hsh(i, k=0):
    n = (i[..., 0].astype(np.int64) * 374761393 + i[..., 1].astype(np.int64) * 668265263 + i[..., 2].astype(np.int64) * 2147483647 + k * 974711) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffff) / 0xffffff


def noise(p, k=0):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                w = (f[..., 0] if x else 1 - f[..., 0]) * (f[..., 1] if y else 1 - f[..., 1]) * (f[..., 2] if z else 1 - f[..., 2])
                r = r + w * hsh(i + np.array([x, y, z]), k)
    return r


def fbm(p, o=5, k=0):
    r, g, s = 0, .5, 0
    for j in range(o): r = r + g * noise(p * 2.03 ** j + 7.1 * j, k + j); s += g; g *= .5
    return r / s


def vor(p, k=0):
    """distance to the nearest and second nearest point, and a number for the cell"""
    i = np.floor(p).astype(np.int64); f = p - i; d1 = np.full(p.shape[:-1], 9.); d2 = d1.copy(); n = d1 * 0
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = i + np.array([x, y, z]); h = np.stack([hsh(c, k + 1), hsh(c, k + 2), hsh(c, k + 3)], -1)
                d = np.sqrt(((np.array([x, y, z]) + h - f) ** 2).sum(-1)); near = d < d1
                d2 = np.where(near, d1, np.minimum(d2, d)); n = np.where(near, h[..., 0], n); d1 = np.where(near, d, d1)
    return d1, d2, n


def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def C(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def mix(a, b, t): t = np.asarray(t)[..., None]; return a * (1 - t) + b * t
def full(c): return np.ones((H, W, 3)) * (C(c) if isinstance(c, str) else c)


def save(name, col, height=None, metal=0., occ=1., smooth=.5, bump=1.):
    """height in units of the radius"""
    os.makedirs(OUT, exist_ok=True); one = np.ones((H, W)); f = f'{OUT}being_{name}_'
    Image.fromarray((np.clip(col, 0, 1) * 255 + .5).astype(np.uint8)).save(f + 'A.png', optimize=True)
    h = one * 0 if height is None else height
    if height is not None:
        du = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * W / 2 / (2 * np.pi * np.maximum(np.sin(b), .06)); dv = np.gradient(h, axis=0) * H / np.pi
        n = np.stack([-du * bump, -dv * bump, one], -1); n /= np.sqrt((n ** 2).sum(-1))[..., None]
        Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(f + 'N.png', optimize=True)
    g = h - h.min(); g = g / max(g.max(), 1e-6)
    m = np.stack([one * metal, one * occ, g, np.clip(one * smooth, 0, 1)], -1); Image.fromarray((m * 255 + .5).astype(np.uint8), 'RGBA').resize((W // 2, H // 2), Image.BOX).save(f + 'M.png', optimize=True)
    print(name, flush=True)


ALL = {}
def tex(f): ALL[f.__name__] = f; return f


@tex
def wood():
    q = P * np.array([1, .30, 1]); ring = noise(q * 3.1) * 5 + noise(P * 14) * .35; g = np.abs((ring * 2.2) % 1 - .5) * 2; f = fbm(P * np.array([26, 5, 26]))
    save('wood', mix(C('#5a3416'), C('#b27d45'), .25 + .75 * sst(.1, .9, g) * (.6 + .5 * f)) * (.8 + .35 * f)[..., None], g * .004 + f * .006, 0, 1, .42 + .16 * f)


@tex
def bronze():
    f = fbm(P * 7); s = fbm(P * np.array([4, 90, 4])); d = sst(.52, .68, fbm(P * 5, k=9)); col = mix(C('#a56b3c') * np.ones(3), C('#c98a52'), f); col = mix(col, C('#4a7a68'), d * .75)
    save('bronze', col * (.85 + .3 * s)[..., None], s * .004 - d * .004, 1 - d * .8, 1 - .3 * d, .55 + .1 * s - .28 * d)


@tex
def glass():   # blue ball with a cream swirl that lies deep in it
    w = fbm(P * 2.1 + 1.1 * np.stack([fbm(P * 2.6, k=3), fbm(P * 2.6, k=4), fbm(P * 2.6, k=5)], -1)); band = sst(.46, .51, w) * sst(.60, .55, w); thin = sst(.012, .0, np.abs(w - .43))
    col = mix(C('#0f4a78'), C('#2ba3c4'), fbm(P * 1.8 + 2)); save('glass', mix(col, C('#efe8d2'), np.clip(band * .92 + thin * .5, 0, 1)), None, 0, 1, .5)


@tex
def celadon():
    d1, d2, n = vor(P * 4.6); e = d2 - d1; d3, d4, _ = vor(P * 9.5, 7); fine = sst(.05, .0, d4 - d3) * .35; line = sst(.055, .012, e); f = fbm(P * 3)
    col = mix(C('#a9c7ae'), C('#c3d8c0'), f) * (.94 + .1 * n)[..., None]; col = mix(col, C('#6b5b45'), np.clip(line * .85 + fine, 0, .9)); save('celadon', col, -line * .006 - fine * .003, 0, 1, .5 - .12 * line)


@tex
def felt():
    s = np.abs(Y); st = sst(.045, .035, np.abs(s - .33)); f = fbm(P * 13, 6); hair = noise(P * np.array([120, 60, 120])) * .5 + noise(P * 190) * .5
    col = mix(C('#c23a22'), C('#e8d9ad'), st) * (.72 + .30 * f + .22 * hair)[..., None]; save('felt', col, f * .030 + hair * .012 + st * .012, 0, .75 + .25 * f, .5)


@tex
def moss():
    f = fbm(P * 3.4); m = sst(.44, .56, f + .10 * Y); g = fbm(P * 26); t = noise(P * 95); d1, d2, _ = vor(P * 34)
    rock = mix(C('#54534e'), C('#8d8a80'), fbm(P * 9)) * (.75 + .5 * g)[..., None]; green = mix(C('#2f4a14'), C('#7ba235'), np.clip(g * .9 + .5 * (1 - d1) - .25, 0, 1)) * (.62 + .6 * t)[..., None]
    save('moss', mix(rock, green, m), g * .035 + m * (.05 + .05 * (1 - d1)) + (1 - m) * fbm(P * 9) * .05, 0, .62 + .38 * g, .32 * (1 - m) + .22 * m)


@tex
def marble():
    q = P * 1.7 + 1.3 * np.stack([fbm(P * 2.2, k=2), fbm(P * 2.2, k=3), fbm(P * 2.2, k=4)], -1); w = fbm(q); vein = sst(.020, .0, np.abs(w - .5)); soft = sst(.09, .0, np.abs(w - .5)); w2 = fbm(q * 2.3 + 5); v2 = sst(.012, .0, np.abs(w2 - .5)) * .6; au = sst(.010, .003, np.abs(w - .535)) * sst(.4, .6, fbm(P * 3, k=8))
    col = mix(C('#ece7dd'), C('#b9b6b4'), soft * .6); col = mix(col, C('#4a4a52'), np.clip(vein * .8 + v2 * .6, 0, 1)); col = mix(col, C('#c8923a'), au); save('marble', col, None, au * .9, 1, .5)


@tex
def rope():   # a cord laid around the ball, turn after turn, itself twisted from three strands
    turns = 15; z = v * turns; r = np.abs(z % 1 - .5) * 2; tw = np.sin(a * 26 + np.floor(z) * 1.7 + (z % 1) * 5.0) * .5 + .5; body = np.sqrt(np.clip(1 - r ** 2, 0, 1)); f = fbm(P * np.array([40, 90, 40])); dirt = fbm(P * 2.5)
    col = mix(C('#4a2f14'), C('#d3a65c'), np.clip(body * (.35 + .65 * tw), 0, 1)) * (.72 + .4 * f)[..., None] * (.82 + .3 * dirt)[..., None]; save('rope', col, body * .055 + tw * body * .022 + f * .006, 0, .35 + .65 * body, .30)


@tex
def iron():
    f = fbm(P * 5); s = fbm(P * np.array([60, 7, 60])); d = sst(.55, .72, fbm(P * 8, k=6)); col = mix(C('#7f858c'), C('#a9aeb4'), s); col = mix(col, C('#6d4a34'), d * .55); save('iron', col * (.8 + .3 * f)[..., None], s * .006 + d * .004, 1 - .6 * d, 1, .5 - .2 * d + .08 * s)


@tex
def painted():   # porcelain barrel: two rows of blue triangles between red bands
    n = 14; rows = 2; lo, hi = .36, .64; z = (v - lo) / (hi - lo) * rows; inn = (v > lo) & (v < hi); k = np.floor(z); fu = (u * n + .5 * (k % 2)) % 1; tri = (np.abs(fu - .5) * 2 < (z % 1) * .92 + .03) & inn; wob = (fbm(P * 20) - .5) * .008
    band = (np.abs(v + wob - lo + .025) < .022) | (np.abs(v + wob - hi - .025) < .022); thin = np.abs(np.abs(v + wob - .5) - .265) < .004; f = fbm(P * 6); brush = fbm(np.stack([u * 0 + v * 60, a * 3, v * 0], -1))
    col = full('#e9e0cc') * (.93 + .1 * f)[..., None]; col = mix(col, C('#27509a') * np.ones(3), tri * (.86 + .14 * brush)); col = mix(col, C('#c2492c'), band * (.88 + .12 * brush)); col = mix(col, C('#c2492c'), thin * .8); d1, d2, _ = vor(P * 7, 3); cr = sst(.02, .0, d2 - d1) * .25
    save('painted', mix(col, C('#6b5b45'), cr), (tri | band) * .003 - cr * .003, 0, 1, .5)


@tex
def bone():
    f = fbm(P * 4); g = fbm(P * 24); d1, d2, _ = vor(P * np.array([16, 9, 16])); pore = sst(.16, .08, d1) * sst(.45, .6, fbm(P * 3, k=5)); col = mix(C('#e2d6b4'), C('#b39a6c'), sst(.45, .8, f)) * (.9 + .2 * g)[..., None]; save('bone', mix(col, C('#5a4428'), pore * .8), -pore * .02 + g * .006, 0, 1 - .4 * pore, .46 - .1 * pore)


# ---- planets
@tex
def moon():
    h = fbm(P * 3) * .06 + fbm(P * 11) * .02; g = np.random.default_rng(3); ray = P[..., 0] * 0
    for i in range(170):
        c = g.normal(size=3); c /= np.linalg.norm(c); r = .035 + .30 * g.random() ** 5; d = np.arccos(np.clip(P @ c, -1, 1)) / r
        h = h + r * (-.26 * sst(1, .35, d) + .13 * np.exp(-((d - 1.05) / .20) ** 2)); ray = ray + sst(2.2, .9, d) * (.18 if i % 9 == 0 else .03)
    sea = sst(.50, .60, fbm(P * 1.6, k=5)); col = mix(C('#a5a29c'), C('#63636a'), sea * .75) * (.72 + .42 * fbm(P * 15))[..., None]; save('moon', col * (1 + ray)[..., None], h, 0, 1, .28)


@tex
def earth():
    e = fbm(P * 2.1 + .5, 7); land = sst(.505, .525, e); high = sst(.55, .70, e); col = mix(mix(C('#0f3a63'), C('#1f6d95'), sst(.40, .51, e)), mix(mix(C('#5d7f36'), C('#94944c'), sst(.4, .6, fbm(P * 5, k=6))), C('#8a7350'), high), land); ice = sst(.95, 1.0, np.abs(Y) + .10 * fbm(P * 6)); col = mix(col, C('#eef3f5'), ice)
    q = P * np.array([2.4, 5.2, 2.4]) + 1.2 * np.stack([fbm(P * 3, k=7), fbm(P * 3, k=8), fbm(P * 3, k=9)], -1); cl = sst(.52, .70, fbm(q, 6, 11)); save('earth', mix(col, C('#f6f7f5'), cl * .94), land * .012 + high * .03 + cl * .030, 0, 1, np.where(land > .5, .30, .62) * (1 - cl) + .25 * cl)


@tex
def ringed():
    w = Y + .05 * fbm(P * np.array([3, 6, 3])) + .018 * fbm(P * np.array([9, 24, 9])); s = fbm(np.stack([w * 8, w * 0, w * 0], -1), 6); t = noise(np.stack([w * 26, w * 0 + 3, w * 0], -1)); col = mix(C('#a5764c'), C('#ecd9b6'), np.clip(s * 1.25 - .1, 0, 1)); col = mix(col, C('#c98f62'), sst(.55, .8, t) * .5)
    c = np.array([.75, -.35, .56]); c /= np.linalg.norm(c); d = np.sqrt(((P - c) * np.array([1, 2, 1]) * [1, 1, 1] @ np.ones(3) * 0 + ((P - c) ** 2 * np.array([1, 4, 1])).sum(-1))); col = mix(col, C('#b2573a'), sst(.24, .18, d) * .8); save('ringed', col, None, 0, 1, .42)


@tex
def lava():
    d1, d2, n = vor(P * 3.1 + .5 * fbm(P * 4)[..., None]); e = d2 - d1; f = fbm(P * 12); save('lava', mix(C('#7a2a0c'), C('#1d1614'), sst(.03, .14, e)) * (.7 + .6 * f)[..., None], sst(.02, .2, e) * .07 + f * .02, 0, 1, .3)

# ---- flat things: the cloth of the knight and her mail. Row 0 is the upper edge.
def flat(name, col, h, metal, occ, smooth, step, wrap=True):
    """h in the same unit as step, the width of one pixel."""
    f = f'{OUT}being_{name}_'; one = np.ones(h.shape); Image.fromarray((np.clip(col, 0, 1) * 255 + .5).astype(np.uint8)).save(f + 'A.png', optimize=True)
    dx, dy = ((np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2) if wrap else (np.gradient(h, axis=1), np.gradient(h, axis=0)); n = np.stack([-dx / step, dy / step, one], -1); n /= np.sqrt((n ** 2).sum(-1))[..., None]; Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(f + 'N.png', optimize=True)
    g = (h - h.min()) / max(np.ptp(h), 1e-9); m = np.stack([one * metal, one * occ, g, np.clip(one * smooth, 0, 1)], -1); Image.fromarray((m * 255 + .5).astype(np.uint8), 'RGBA').resize((h.shape[1] // 2, h.shape[0] // 2), Image.BOX).save(f + 'M.png', optimize=True); print(name, flush=True)


def grid(w, h): x, y = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); return x, y


@tex
def mail():
    """rings of 8 mm, each through four others; one tile is 16 rings"""
    n = 512; x, y = grid(n, n); k = 16; h = np.zeros((n, n)) - 1; rnd = np.random.default_rng(4).random((k, k * 2))
    for r in range(k * 2):
        for c in (-1, 0, 1):
            u = x * k - (.5 if r % 2 else 0); i = np.floor(u) + c; v = y * k * 2 - r - .5; v = (v + k) % (2 * k) - k; dx = u - i - .5; dy = v / 2
            d = np.abs(np.sqrt(dx ** 2 + (dy * 1.12) ** 2) - .42); lean = (.16 if r % 2 else -.16) * dx / .42; z = np.where(d < .115, np.sqrt(np.maximum(.115 ** 2 - d ** 2, 0)) + lean, -1); h = np.maximum(h, z)
    e = np.clip((h + .16) / .30, 0, 1); hole = h < -.5; h = np.where(hole, -.22, h); col = mix(C('#4b4f57'), C('#c3c9d1'), e) * np.where(hole, .22, 1.)[..., None]; flat('mail', col, h, .95, np.where(hole, .25, .55 + .45 * e), np.where(hole, .1, .62), 16 / n)


def cloth(name, w, h, wide, main, edge, line, border, seed):
    """wide: metres across. A woven sheet with a broad border at the sides and the hem, a gold line, and small knots sewn into the border."""
    x, y = grid(w, h); tall = wide * h / w; X, Y_ = x * wide, y * tall; q = np.stack([X * 9, Y_ * 9, X * 0 + seed], -1); f = fbm(q, 5); d = np.minimum(np.minimum(X, wide - X), tall - Y_); t = 420; weave = np.maximum(np.sin(X * np.pi * t) * np.sign(np.sin(Y_ * np.pi * t * .5)), 0) * .5 + np.maximum(np.sin(Y_ * np.pi * t) * -np.sign(np.sin(X * np.pi * t * .5)), 0) * .5
    b = sst(.0012, -.0012, d - border); col = mix(C(main) * 1., C(edge) * 1., b) * (.93 + .12 * f)[..., None]; low = sst(.80, 1., y); col = col * (1 - .22 * low * fbm(q * 2.4, 4, 5))[..., None]; g = np.zeros((h, w))
    for at, r in ((border, .0065), (border * .16, .0045)): g = np.maximum(g, np.sqrt(np.maximum(1 - ((d - at) / r) ** 2, 0)))
    # knots along the border: loops of cord, one after the other
    along = np.where(tall - Y_ < np.minimum(X, wide - X), X, Y_); m = border * .58; c = border * .62; u = (along / c) % 1 - .5; v = (d - m) / c; a = np.abs(np.sqrt(u ** 2 + (v * 1.1) ** 2) - .27); cross = np.minimum(np.abs(u - v * .8), np.abs(u + v * .8)); cross = np.where(np.abs(v) < .46, cross, 9); s_ = np.minimum(a, cross) * c; g = np.maximum(g, np.sqrt(np.maximum(1 - (s_ / .0038) ** 2, 0)) * (d < border * .97)); g = g * (.78 + .22 * np.sin((X + Y_) * 1500)); on = sst(.05, .30, g); col = mix(col, C(line) * (.62 + .5 * g)[..., None], on)
    flat(name, col, weave * .00035 + f * .0012 + g * .0032, on * .75, 1 - .25 * on * (1 - g), .20 + .42 * on, wide / w, False)


@tex
def cape(): cloth('cape', 1024, 1024, 1.10, '#f0e8d8', '#8e161a', '#f0b23c', .105, 2)
@tex
def tabard(): cloth('tabard', 256, 768, .23, '#8e161a', '#5e0d12', '#f0b23c', .036, 5)


if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
