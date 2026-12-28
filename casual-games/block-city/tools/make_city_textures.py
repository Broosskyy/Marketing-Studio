#!/usr/bin/env python3
"""Draws the surfaces of the block city (art/city/blocks_color.png and blocks_relief.png).

Everything is computed here, nothing is copied from a photo or another game. Every tile is SIZE pixels wide,
repeats without a seam and lies in a grid of COLUMNS. colour: RGB; relief: normal x, normal y, roughness.
The order of the tiles is the order of TILES in ui/city_blocks.gd.
"""
import os
import numpy as np
from PIL import Image

SIZE, COLUMNS = 256, 5
rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(float)


def noise(power=1.0, low=1, high=128, seed=None, stretch=(1, 1)):
    """Seamless noise between 0 and 1: random waves, the long ones strong."""
    r = np.random.default_rng(seed if seed is not None else int(rng.integers(1 << 30)))
    fy = np.fft.fftfreq(SIZE)[:, None] * SIZE * stretch[0]
    fx = np.fft.fftfreq(SIZE)[None, :] * SIZE * stretch[1]
    f = np.hypot(fx, fy)
    amp = np.where((f >= low) & (f <= high), 1 / np.maximum(f, 1) ** power, 0)
    n = np.fft.ifft2(np.fft.fft2(r.normal(size=(SIZE, SIZE))) * amp).real
    n = (n - n.mean()) / (n.std() + 1e-9)
    return np.clip(0.5 + n * 0.2, 0, 1)


def mix(a, b, t):
    return np.asarray(a, float) * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]


def flat(tone):
    return np.ones((SIZE, SIZE, 3)) * np.array(tone, float)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cracks(seed, much=0.02):
    return 1 - smooth(0.0, much, np.abs(noise(1.6, 2, 60, seed) - 0.5))


def asphalt(seed=1):
    grain = noise(0.1, 20, 128, seed)
    large = noise(1.5, 1, 12, seed + 1)
    c = flat((92, 93, 96)) * (0.78 + 0.45 * grain + 0.25 * (large - 0.5))[..., None]
    stones = noise(0.0, 40, 128, seed + 2) > 0.80
    c[stones] = c[stones] * 1.35
    crack = cracks(seed + 3, 0.006)
    return c * (1 - 0.45 * crack)[..., None], grain * 0.5 - crack * 0.6, 0.86 - 0.12 * large


def paint(base, mask, seed, tone=(186, 185, 176)):
    c, h, r = base
    worn = smooth(0.30, 0.52, noise(1.0, 2, 80, seed))
    m = mask * worn * 0.9
    return mix(c, np.array(tone) * 1.0, m), h + m * 0.05, r * (1 - 0.25 * m)


def bricks(tone, dark, rows, cols, seed, mortar=(150, 144, 134)):
    h_, w_ = SIZE / rows, SIZE / cols
    row = np.floor(yy / h_)
    x = xx + (row % 2) * w_ / 2
    col = np.floor(x / w_) % cols
    dx = np.minimum(x % w_, w_ - x % w_)
    dy = np.minimum(yy % h_, h_ - yy % h_)
    rough = noise(0.7, 6, 128, seed) * 2.2
    body = smooth(1.2, 4.2, np.minimum(dx, dy) - rough + 1)
    lot = np.random.default_rng(seed).random((rows, cols))[row.astype(int), col.astype(int)]
    grain = noise(0.4, 10, 128, seed + 1)
    large = noise(1.6, 1, 8, seed + 2)
    c = mix(tone, dark, lot) * (0.78 + 0.40 * grain)[..., None]
    c = mix(np.array(mortar) * 1.0, np.zeros(3), np.zeros((SIZE, SIZE))) * (0.75 + 0.4 * grain)[..., None] * (1 - body)[..., None] + c * body[..., None]
    c *= (0.86 + 0.28 * large)[..., None]
    return c, body * 1.6 + grain * 0.35 + lot * 0.25 * body, 0.92 - 0.10 * body


def concrete(seed=20, tone=(128, 128, 124), panel=True):
    grain = noise(0.3, 12, 128, seed)
    large = noise(1.5, 1, 16, seed + 1)
    streak = noise(1.0, 1, 60, seed + 2, (6, 1))
    c = flat(tone) * (0.74 + 0.22 * grain + 0.26 * large + 0.10 * streak)[..., None]
    h = grain * 0.35
    if panel:
        edge = np.minimum(np.minimum(xx, SIZE - xx), np.minimum(yy, SIZE - yy))
        seam = 1 - smooth(1.0, 3.5, edge)
        c *= (1 - 0.45 * seam)[..., None]
        h = h - seam * 1.4
        for x in (32, 224):
            for y in (32, 224):
                d = np.hypot(xx - x, yy - y)
                hole = 1 - smooth(4.0, 6.0, d)
                c *= (1 - 0.5 * hole)[..., None]
                h = h - hole
    pores = noise(0.0, 50, 128, seed + 4) > 0.88
    c[pores] *= 0.72
    return c, h, 0.85 - 0.1 * large


def plaster(tone, seed):
    grain = noise(0.5, 14, 128, seed)
    large = noise(1.6, 1, 10, seed + 1)
    dirt = smooth(0.55, 0.85, noise(1.2, 1, 40, seed + 2, (4, 1)))
    c = flat(tone) * (0.86 + 0.14 * grain + 0.14 * large)[..., None]
    c = mix(c, np.array((96, 84, 68)) * 1.0, dirt * 0.28)
    crack = cracks(seed + 3, 0.004)
    return c * (1 - 0.30 * crack)[..., None], grain * 0.7 - crack * 0.5, 0.93 - 0.05 * large


def window(lit, seed):
    """A pane in a frame, with a faint reflection of clouds; lit: a room behind it."""
    sky = noise(1.7, 1, 14, seed)
    up = 1 - yy / SIZE
    if lit:
        c = mix((236, 178, 96), (255, 224, 160), up) * (0.72 + 0.35 * sky)[..., None]
        shelf = ((yy > 168) & (np.sin(xx / 9.0) > 0.1)) * 0.45
        c = c * (1 - shelf)[..., None]
    else:
        c = mix((26, 38, 50), (120, 152, 176), np.clip(up * 0.7 + (sky - 0.45) * 0.9, 0, 1))
    edge = np.minimum(np.minimum(xx, SIZE - 1 - xx), np.minimum(yy, SIZE - 1 - yy))
    bar = np.minimum(np.abs(xx - SIZE / 2), np.abs(yy - SIZE * 0.36))
    frame = np.maximum(1 - smooth(15, 18, edge), 1 - smooth(5, 7, bar))
    grain = noise(0.5, 14, 128, seed + 1)
    wood = flat((58, 60, 64)) * (0.8 + 0.4 * grain)[..., None]
    c = c * (1 - frame)[..., None] + wood * frame[..., None]
    return c, frame * 3.0, 0.07 + 0.5 * frame


def planks(tone, count, seed, turn=False):
    x, y = (yy, xx) if turn else (xx, yy)
    w = SIZE / count
    n = np.floor(y / w)
    d = np.minimum(y % w, w - y % w)
    lot = np.random.default_rng(seed).random(count)[n.astype(int)]
    grain = noise(0.8, 2, 128, seed + 1, (1, 9) if not turn else (9, 1))
    ring = 0.5 + 0.5 * np.sin((y + 22 * noise(1.6, 1, 8, seed + 2)) * 0.55 + lot * 30)
    c = flat(tone) * (0.60 + 0.34 * grain + 0.16 * ring + 0.24 * lot)[..., None]
    gap = 1 - smooth(1.0, 3.0, d)
    c *= (1 - 0.72 * gap)[..., None]
    h = grain * 0.6 - gap * 1.8
    for at in (14, SIZE - 14):
        nail = 1 - smooth(2.0, 3.2, np.hypot(x - at, (y % w) - w / 2))
        c *= (1 - 0.5 * nail)[..., None]
        h = h + nail * 0.6
    return c, h, 0.80 - 0.1 * ring


def metal(tone, seed, ribs=0, rust=0.25):
    grain = noise(0.6, 4, 128, seed, (1, 5))
    c = flat(tone) * (0.84 + 0.26 * grain)[..., None]
    h = grain * 0.15
    if ribs:
        wave = 0.5 + 0.5 * np.cos(xx / SIZE * 2 * np.pi * ribs)
        h = h + smooth(0.2, 0.8, wave) * 2.6
        c *= (0.74 + 0.30 * smooth(0.1, 0.9, wave))[..., None]
    else:
        edge = np.minimum(np.minimum(xx, SIZE - xx), np.minimum(yy, SIZE - yy))
        seam = 1 - smooth(1.5, 4.0, edge)
        c *= (1 - 0.55 * seam)[..., None]
        h = h - seam * 1.6
        for x in (18, 128, 238):
            for y in (18, 238):
                b = 1 - smooth(4.0, 6.5, np.hypot(xx - x, yy - y))
                h = h + b * 1.2
                c *= (1 + 0.12 * b)[..., None]
    spot = smooth(0.62, 0.80, noise(1.2, 2, 90, seed + 3)) * rust * 3
    spot = np.clip(spot, 0, 1)
    c = mix(c, np.array((112, 58, 28)) * 1.0, spot * 0.85)
    return c, h, 0.36 + 0.5 * spot + 0.1 * grain


def grass(seed=60):
    blades = noise(0.2, 18, 128, seed, (1, 1))
    large = noise(1.5, 1, 14, seed + 1)
    c = mix((58, 84, 30), (112, 134, 54), blades) * (0.72 + 0.5 * large)[..., None]
    dry = smooth(0.60, 0.80, noise(1.3, 1, 40, seed + 2))
    c = mix(c, np.array((138, 124, 72)) * 1.0, dry * 0.45)
    return c, blades * 1.4, np.full((SIZE, SIZE), 0.95)


def earth(seed=66, tone=(104, 78, 54)):
    grain = noise(0.5, 6, 128, seed)
    c = flat(tone) * (0.60 + 0.75 * grain)[..., None]
    stones = smooth(0.70, 0.78, noise(0.9, 10, 60, seed + 1))
    c = mix(c, np.array((136, 128, 116)) * 1.0, stones * 0.6)
    return c, grain * 1.2 + stones, np.full((SIZE, SIZE), 0.96)


def grass_side():
    c, h, r = earth(70)
    top = grass(60)
    line = 46 + 34 * noise(0.6, 4, 90, 71)[0][None, :]
    t = 1 - smooth(-3, 3, yy - line)
    return top[0] * t[..., None] + c * (1 - t)[..., None], h * (1 - t) + top[1] * t, r


def slabs(tone, n, seed, gloss=0.86):
    w = SIZE / n
    dx, dy = np.minimum(xx % w, w - xx % w), np.minimum(yy % w, w - yy % w)
    seam = 1 - smooth(1.0, 3.2, np.minimum(dx, dy))
    lot = np.random.default_rng(seed).random((n, n))[(yy // w).astype(int), (xx // w).astype(int)]
    grain = noise(0.3, 14, 128, seed + 1)
    large = noise(1.5, 1, 14, seed + 2)
    c = flat(tone) * (0.70 + 0.22 * grain + 0.14 * lot + 0.22 * large)[..., None] * (1 - 0.55 * seam)[..., None]
    return c, grain * 0.3 - seam * 1.5 + lot * 0.2, gloss - 0.08 * lot


def gravel(seed=80):
    stones = noise(0.3, 14, 64, seed)
    c = flat((120, 116, 108)) * (0.42 + 1.05 * stones)[..., None]
    return c, stones * 3.0, np.full((SIZE, SIZE), 0.95)


def bark(seed=84):
    r = noise(0.7, 3, 90, seed, (1, 1))
    groove = noise(0.9, 2, 80, seed + 1, (6, 1))
    c = flat((92, 72, 54)) * (0.40 + 0.95 * groove + 0.2 * r)[..., None]
    return c, groove * 3.2, np.full((SIZE, SIZE), 0.95)


def leaves(seed=88):
    a = noise(0.35, 10, 70, seed)
    b = noise(0.35, 10, 70, seed + 1)
    c = mix((24, 48, 16), (92, 128, 44), smooth(0.25, 0.85, a)) * (0.62 + 0.65 * b)[..., None]
    return c, a * 2.6 + b, np.full((SIZE, SIZE), 0.88)


def crate(seed=92):
    c, h, r = planks((150, 112, 66), 6, seed)
    edge = np.minimum(np.minimum(xx, SIZE - 1 - xx), np.minimum(yy, SIZE - 1 - yy))
    beam = np.maximum(1 - smooth(26, 29, edge), 1 - smooth(12, 15, np.abs(xx - yy) / 1.414))
    fc, fh, _ = planks((176, 134, 82), 1, seed + 7)
    rim = np.clip(1 - np.abs(edge - 27) / 4, 0, 1)
    c = c * (1 - beam)[..., None] * 0.86 + fc * beam[..., None]
    return c * (1 - 0.4 * rim)[..., None], h * (1 - beam) + (fh + 3.0) * beam, r


def barrel(seed=96):
    c, h, r = metal((172, 34, 24), seed, 0, 0.12)
    band = np.zeros((SIZE, SIZE))
    for y in (22, 86, 170, 234):
        band = np.maximum(band, 1 - smooth(4, 9, np.abs(yy - y)))
    mark = (np.abs(yy - 128) < 26) & (((xx + yy) // 26) % 2 == 0)
    c = np.where(mark[..., None], np.array((226, 178, 34.0)) * (0.8 + 0.25 * noise(0.8, 2, 60, 97))[..., None], c)
    return c * (1 + 0.16 * band)[..., None], h + band * 2.4, r


def neon(seed=110):
    """Dark panel with bright tubes. The colour comes in the shader, the tubes are the smooth part."""
    c = flat((26, 27, 32)) * (0.8 + 0.3 * noise(1.0, 2, 60, seed))[..., None]
    d = np.abs(((np.abs(xx - 128) * 0.8 + yy) % 128) - 64)
    tube = 1 - smooth(19, 25, d)
    tube *= (np.abs(xx - 128) < 100)
    rim = 1 - smooth(7, 11, np.abs(np.abs(xx - 128) - 114))
    lit = np.maximum(tube, rim)
    c = mix(c, flat((245, 245, 245)), lit)
    return c, lit * 3.0, np.where(lit > 0.5, 0.1, 0.7)


def vent(seed=114):
    """Air unit: a fan behind a round grille."""
    c, h, r = metal((150, 156, 160), seed, 0, 0.2)
    dist = np.hypot(xx - 128, yy - 128)
    angle = np.arctan2(yy - 128, xx - 128)
    hole = 1 - smooth(92, 97, dist)
    blade = 0.5 + 0.5 * np.sin(angle * 5 + dist * 0.03)
    c = mix(c, flat((34, 36, 40)) * (0.5 + 1.3 * blade)[..., None], hole)
    ring = (1 - smooth(2, 4, np.abs((dist % 22) - 11))) * hole
    hub = 1 - smooth(16, 19, dist)
    c = mix(c, flat((120, 126, 130)), np.maximum(ring, hub))
    return c, h - hole * 6 + np.maximum(ring, hub) * 5, np.where(hole > 0.5, 0.55, r)


def rock(seed=100):
    a = noise(1.1, 2, 90, seed)
    c = flat((86, 84, 84)) * (0.45 + 1.0 * a)[..., None]
    return c, a * 4.0, np.full((SIZE, SIZE), 0.93)


road = asphalt()
half = SIZE // 2
dash = ((np.abs(xx - half) < 13) & (yy > 40) & (yy < 216)).astype(float)
dash_x = ((np.abs(yy - half) < 13) & (xx > 40) & (xx < 216)).astype(float)
zebra = ((xx % 128) < 66).astype(float)
zebra_x = ((yy % 128) < 66).astype(float)
TILES = [
    road, paint(road, dash, 5), paint(road, dash_x, 6), paint(road, zebra, 7), paint(road, zebra_x, 8),
    slabs((138, 134, 127), 2, 30), grass(), grass_side(), earth(), bricks((150, 66, 48), (112, 46, 36), 12, 4, 10),
    bricks((112, 100, 90), (78, 72, 70), 12, 4, 14, (120, 116, 110)), concrete(), plaster((186, 168, 134), 40), plaster((134, 144, 148), 46),
    window(False, 50), window(True, 54), metal((116, 126, 136), 56), metal((64, 104, 136), 58, 8, 0.3),
    planks((168, 126, 78), 4, 61), slabs((160, 154, 142), 4, 34, 0.42), gravel(), bark(), leaves(), crate(), barrel(),
]
SAND = earth(104, (186, 162, 118))
TILES += [SAND, rock(), planks((196, 160, 104), 2, 63), neon(), vent()]
if __name__ == "__main__":
    rows = -(-len(TILES) // COLUMNS)
    color = np.zeros((rows * SIZE, COLUMNS * SIZE, 3), np.uint8)
    relief = np.zeros_like(color)
    for i, (c, h, r) in enumerate(TILES):
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.9
        gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.9
        length = np.sqrt(gx * gx + gy * gy + 1)
        y, x = i // COLUMNS * SIZE, i % COLUMNS * SIZE
        color[y:y + SIZE, x:x + SIZE] = np.clip(c, 0, 255)
        relief[y:y + SIZE, x:x + SIZE] = np.clip(np.dstack([-gx / length * 0.5 + 0.5, -gy / length * 0.5 + 0.5, np.broadcast_to(r, (SIZE, SIZE))]) * 255, 0, 255)
    folder = os.path.join(os.path.dirname(__file__), "..", "art", "city")
    os.makedirs(folder, exist_ok=True)
    Image.fromarray(color).save(os.path.join(folder, "blocks_color.webp"), quality=88, method=6)
    Image.fromarray(relief).save(os.path.join(folder, "blocks_relief.webp"), quality=90, method=6)
    print(len(TILES), "tiles", color.shape)
