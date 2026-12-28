"""Cuts the recorded gameplay into Instagram reels: beat cuts, slammed text, end card, own music.
Pictures 1080x1920 at 30 per second. Everything important stays between y=270 and y=1330 (outside of
Instagram's own buttons and texts)."""
import os, subprocess, sys, wave, math, json
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
R = Path(os.environ.get("REEL_WORK", "/tmp/destroy-reels"))  # recordings, art layers and finished videos
SRC = R / "src"
LANG = os.environ.get("REEL_LANG", "de")
OUT = R / "out" if LANG == "de" else R / "out" / LANG
def L(de, en): return de if LANG == "de" else en
FILM = lambda name: name.startswith("f_")   # film camera: no words in the picture, one recording for all languages, a wide one of its own
FLAT = lambda name: name.startswith("d_")   # 2D arena, close: tall and wide recorded, with words of the game
def raw(name, kind):
    if FLAT(name): return R / f"raw/{'w_' if WIDE else ''}{name}{'' if LANG == 'de' else '_' + LANG}.{kind}"
    if FILM(name): return R / f"raw/{'w_' if WIDE else ''}{name}.{kind}"
    return R / f"raw/{name if LANG == 'de' else name + '_' + LANG}.{kind}"  # recordings show words of the game
WIDE = os.environ.get("REEL_SHAPE", "tall") == "wide"  # 1920x1080 for YouTube and the store, from the same tall recordings
W, H = (1920, 1080) if WIDE else (1080, 1920)
PW, PH = 1080, 1920  # size of the recordings
FPS, SR = 30, 48000
sys.path.insert(0, str(SRC / "tools"))
import music_gen as mg
LILITA, NUNITO = str(SRC / "ui/fonts/LilitaOne-Regular.ttf"), str(SRC / "ui/fonts/Nunito.ttf")
GOLD = ((255, 246, 196), (255, 211, 74), (255, 154, 31), (228, 73, 26))
WHITE = ((255, 255, 255), (255, 255, 255), (226, 238, 255), (190, 212, 240))
RED = ((255, 220, 190), (255, 120, 80), (240, 50, 40), (170, 16, 24))
BLUE = ((235, 252, 255), (130, 226, 255), (60, 160, 255), (40, 96, 230))
GREEN = ((236, 255, 226), (150, 246, 150), (60, 208, 112), (24, 150, 84))
PURPLE = ((250, 236, 255), (222, 168, 255), (168, 92, 255), (110, 44, 214))

# ---------------------------------------------------------------- pictures
def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight: f.set_variation_by_axes([weight])
    return f

def word(text, size, fill=GOLD, tilt=-3.0, max_width=960, edge=None, face=LILITA, shadow=True):
    """One line of big text as BGRA float sprite (premultiplied): dark outline, colour gradient, hard shadow."""
    while True:
        f = font(face, size, 900 if face == NUNITO else None)
        box = f.getbbox(text)
        if box[2] - box[0] <= max_width: break
        size -= 4
    edge = edge if edge is not None else max(6, size // 9)
    pad = edge * 2 + 26
    w, h = box[2] - box[0] + pad * 2, box[3] - box[1] + pad * 2
    at = (pad - box[0], pad - box[1])
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    if shadow: d.text((at[0], at[1] + max(5, size // 16)), text, font=f, fill=(16, 8, 6, 255), stroke_width=edge, stroke_fill=(16, 8, 6, 255))
    d.text(at, text, font=f, fill=(20, 10, 4, 255), stroke_width=edge, stroke_fill=(20, 10, 4, 255))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text(at, text, font=f, fill=255)
    top, bottom = pad, h - pad
    k = np.clip((np.arange(h) - top) / max(1, bottom - top), 0, 1)
    stops = np.array([0, .36, .68, 1.0])
    ramp = np.stack([np.interp(k, stops, [c[i] for c in fill]) for i in range(3)], 1)
    grad = Image.fromarray(np.repeat(ramp[:, None, :], w, 1).astype(np.uint8), "RGB")
    out.paste(grad, (0, 0), mask)
    if shadow:
        soft = Image.new("RGBA", (w, h), (0, 0, 0, 0)); soft.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * .55)))
        out = Image.alpha_composite(soft, out)
    if tilt: out = out.rotate(-tilt, expand=True, resample=Image.BICUBIC)
    return sprite(out)

def sprite(im):
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    al = a[..., 3:] / 255.0
    return np.concatenate([a[..., 2::-1] * al, al], 2)

def button(text, sub=None, size=64, colour=((92, 222, 128), (44, 178, 92))):
    f = font(LILITA, size); box = f.getbbox(text)
    w, h = box[2] - box[0] + 110, size + 74
    im = Image.new("RGBA", (w + 20, h + 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 16, w + 10, h + 20), 34, fill=(16, 60, 36, 255))
    d.rounded_rectangle((10, 6, w + 10, h + 6), 34, fill=colour[1] + (255,))
    d.rounded_rectangle((16, 11, w + 4, h // 2 + 8), 28, fill=colour[0] + (255,))
    d.rounded_rectangle((16, h // 3, w + 4, h // 2 + 14), 6, fill=colour[1] + (255,))
    d.text((10 + 55 - box[0], 6 + h / 2 - (box[1] + box[3]) / 2), text, font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(14, 62, 34, 255))
    return sprite(im)

def put(frame, spr, cx, cy, scale=1.0, alpha=1.0, angle=0.0):
    """Draws a sprite with its middle at cx, cy."""
    if alpha <= 0.004 or scale <= 0.01: return
    h, w = spr.shape[:2]
    if abs(scale - 1) > 1e-3 or abs(angle) > 1e-3:
        m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
        c, s = abs(m[0, 0]), abs(m[0, 1]); nw, nh = int(h * s + w * c) + 2, int(h * c + w * s) + 2
        m[0, 2] += nw / 2 - w / 2; m[1, 2] += nh / 2 - h / 2
        spr = cv2.warpAffine(spr, m, (nw, nh), flags=cv2.INTER_LINEAR if scale >= .6 else cv2.INTER_AREA)
        h, w = nh, nw
    x, y = int(round(cx - w / 2)), int(round(cy - h / 2))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    part = spr[y0 - y:y1 - y, x0 - x:x1 - x]
    if alpha < 1: part = part * alpha
    zone = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = np.clip(zone * (1 - part[..., 3:]) + part[..., :3], 0, 255).astype(np.uint8)

def slam(age, left, n=6):
    """Scale and opacity of a text: falls onto the picture, springs, leaves quickly. Ages in frames."""
    if age < 0 or left <= 0: return 0, 0
    if age < n:
        k = age / n; s = 1.9 - 1.0 * (1 - (1 - k) ** 2); a = min(1, .35 + k)
    elif age < n + 7:
        k = (age - n) / 7; s = .9 + .1 * k + .05 * math.sin(k * math.pi)
    else: s = 1.0 + .0007 * min(60, age - n - 7)
    a = 1.0 if age >= 2 else .5 + .25 * age
    if left < 4: a *= left / 4; s *= 1 + .05 * (4 - left)
    return s, a

class Text:
    def __init__(self, start, end, text, y=430, size=150, fill=GOLD, tilt=-3.0, x=W // 2, hit=True, **kw):
        self.a, self.b, self.y, self.x, self.hit = start, end, y, x, hit
        self.spr = word(text, size, fill, tilt, **kw)
    def draw(self, frame, n):
        if self.a <= n < self.b:
            s, al = slam(n - self.a, self.b - n)
            put(frame, self.spr, self.x, self.y, s, al)

class Plate:
    """A quiet line on a dark plate (numbers, names), no slam."""
    def __init__(self, start, end, text, y, size=54, fill=WHITE, x=W // 2, back=(12, 20, 34, 225), edge=(255, 196, 84, 255)):
        self.a, self.b, self.y, self.x = start, end, y, x; self.hit = False
        f = font(LILITA, size); b = f.getbbox(text); w, h = b[2] - b[0] + 72, size + 44
        im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w + 3, h + 3), 24, fill=back, outline=edge, width=5)
        d.text((4 + w / 2 - (b[0] + b[2]) / 2, 4 + h / 2 - (b[1] + b[3]) / 2), text, font=f, fill=fill[0] + (255,))
        self.spr = sprite(im)
    def draw(self, frame, n):
        if self.a <= n < self.b:
            k = min(1, (n - self.a + 1) / 5, (self.b - n) / 4)
            put(frame, self.spr, self.x, self.y + 26 * (1 - k), 1, k)

SIDE = (W - PW) // 2
FADE = np.clip(np.minimum(np.arange(PW), np.arange(PW)[::-1]) / 70.0, 0, 1).astype(np.float32)[None, :, None] ** .8
def widen(f, top=420):
    """The middle of a tall picture, with its own blurred colours at both sides."""
    small = cv2.GaussianBlur(cv2.resize(f[top:top + H], (96, 54), interpolation=cv2.INTER_AREA), (0, 0), 5)
    out = (cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR) * .62).astype(np.uint8)
    zone = out[:, SIDE:SIDE + PW].astype(np.float32); part = f[top:top + H].astype(np.float32)
    out[:, SIDE:SIDE + PW] = (zone + (part - zone) * FADE).astype(np.uint8)
    return out

class Clip:
    """Reads a recording picture by picture."""
    def __init__(self, name, start, speed=1, top=420):
        self.film = FILM(name) or FLAT(name); self.size = (H, W) if self.film else (PH, PW)
        self.top = top; self.speed = speed; self.want = 0.0; self.read = 0
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.4f}", "-i", str(raw(name, "mp4")), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=PW * PH * 3)
        self.last = None
    def next(self):
        while self.read <= int(self.want):
            data = self.p.stdout.read(PW * PH * 3); self.read += 1
            if len(data) == PW * PH * 3: self.last = np.frombuffer(data, np.uint8).reshape(*self.size, 3)
        self.want += self.speed
        return widen(self.last, self.top) if WIDE and not self.film else self.last.copy()
    def close(self):
        self.p.stdout.close(); self.p.kill(); self.p.wait()

ART = {}
def art(name):
    if name not in ART:
        im = Image.open(R / f"art/{name}.png")
        ART[name] = sprite(im if name == "front" else im.crop(im.getbbox()))
    return ART[name]

class StillCard:
    """A finished picture that breathes with the beat."""
    def __init__(self, beat, picture): self.beat, self.im = beat, cv2.imread(str(picture)) if not isinstance(picture, np.ndarray) else picture
    def draw(self, n, total):
        z = 1.0 + .0006 * n + .02 * math.exp(-((n % self.beat) / self.beat) * 4) + .25 * max(0, 1 - n / 6) ** 2
        m = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]])
        return cv2.warpAffine(self.im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0

class EndCard:
    """Logo, mech and call to action. All movement follows the beat."""
    def __init__(self, beat, cta=L("JETZT KOSTENLOS SPIELEN", "PLAY FREE NOW"), line=L("Im Browser. Ohne Installation.", "In your browser. No install."), line2="LINK IN BIO"):
        self.beat = beat
        self.bg = cv2.imread(str(R / "art/bg.png"))
        if WIDE:
            k = W / self.bg.shape[1]; big = cv2.resize(self.bg, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); self.bg = big[1050:1050 + H]
        self.cta = button(cta, size=66)
        self.l1 = word(line, 50, WHITE, 0, face=NUNITO, edge=6)
        self.l2 = word(line2, 92, GOLD, 0)
        rng = np.random.default_rng(5)
        self.sparks = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(90, 330), rng.uniform(3, 11), rng.uniform(0, 6.28)) for _ in range(70)]
        yy, xx = np.mgrid[-24:25, -24:25]; d = np.hypot(xx, yy) / 24
        g = np.clip(1 - d, 0, 1)[..., None] ** 2
        self.glow = np.concatenate([g * np.array([[[60, 150, 255]]]), g * 0], 2).astype(np.float32)
    def draw(self, n, total):
        t = n / FPS; pulse = math.exp(-((n % self.beat) / self.beat) * 4)
        z = 1.06 + .012 * t + .012 * pulse
        m = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .47 * (1 - z)]])
        f = cv2.warpAffine(self.bg, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        for x, y, v, r, ph in self.sparks:
            sy = (y - v * t) % (H + 60) - 30; sx = x + 26 * math.sin(ph + t * 1.7)
            put(f, self.glow, sx, sy, r / 9, .75 + .25 * math.sin(ph + t * 9))
        if WIDE:
            up = (1 - min(1, n / 9)) ** 3; b = self.beat; left = total - n + 9
            put(f, art("robot"), 1410, 585 + 600 * up, .98 + .018 * pulse)
            s, a = slam(n - round(b), left, 7); put(f, art("logo"), 560, 330, s * .92, a)
            s, a = slam(n - round(2 * b), left); put(f, self.cta, 560, 700, s * (1 + .035 * pulse), a)
            s, a = slam(n - round(3 * b), left); put(f, self.l1, 560, 830, s, a)
            return f, round(b)
        rob = art("robot")
        k = min(1, n / 9); up = (1 - k) ** 3
        put(f, rob, W / 2, 858 + 760 * up, .97 + .018 * pulse, 1)
        put(f, art("front"), W / 2, H / 2, 1, 1)
        b = self.beat
        s, a = slam(n - round(b), total - n + 9, 7); put(f, art("logo"), W / 2, 440, s * .97, a)
        # The button and the lines keep clear of Instagram's texts at the lower edge.
        s, a = slam(n - round(2 * b), total - n + 9); put(f, self.cta, W / 2, 1236, s * (1 + .035 * pulse), a)
        s, a = slam(n - round(3 * b), total - n + 9); put(f, self.l1, W / 2, 1352, s, a)
        s, a = slam(n - round(4 * b), total - n + 9); put(f, self.l2, W / 2, 1452, s * (1 + .03 * pulse), a)
        return f, round(b)

class LiveEnd:
    """End card over a running scene: logo, button, link. Short, the last picture stays readable."""
    def __init__(self, beat, clip, start, cta=L("JETZT KOSTENLOS SPIELEN", "PLAY FREE NOW"), line=L("Im Browser. Ohne Installation.", "In your browser. No install."), line2="LINK IN BIO"):
        self.beat, self.clip, self.start, self.p = beat, clip, start, None
        self.cta = button(cta, size=70); self.l1 = word(line, 54, WHITE, 0, face=NUNITO, edge=6); self.l2 = word(line2, 100, GOLD, 0)
        yy = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
        self.shade = (.86 - .40 * np.clip(np.abs(yy - .5) * 2, 0, 1) ** 1.5)[..., None]
    def draw(self, n, total):
        self.p = self.p or Clip(self.clip, self.start)
        f = self.p.next(); f = vivid(f) if FLAT(self.clip) else f; f = (cv2.LUT(f, GRADE) * self.shade).astype(np.uint8)
        b = self.beat; pulse = math.exp(-((n % b) / b) * 4); left = total - n + 9
        y = (330, 700, 830, 940) if WIDE else (560, 1150, 1290, 1420)
        s, a = slam(n - 1, left, 7); put(f, art("logo"), W / 2, y[0], s * (1.0 if WIDE else 1.12), a)
        s, a = slam(n - round(b), left); put(f, self.cta, W / 2, y[1], s * (1 + .04 * pulse), a)
        s, a = slam(n - round(2 * b), left); put(f, self.l1, W / 2, y[2], s, a)
        if not WIDE: s, a = slam(n - round(3 * b), left); put(f, self.l2, W / 2, y[3], s * (1 + .03 * pulse), a)
        return f, round(b)

class Phones:
    """Three recordings with all displays side by side (wide pictures only)."""
    def __init__(self, names, start): self.names, self.start, self.p = names, start, None
    def draw(self, n, total):
        self.p = self.p or [Clip(x, self.start) for x in self.names]
        f = np.full((H, W, 3), (34, 18, 12), np.uint8)
        for i, c in enumerate(self.p):
            while c.read <= int(c.want):
                data = c.p.stdout.read(PW * PH * 3); c.read += 1
                if len(data) == PW * PH * 3: c.last = np.frombuffer(data, np.uint8).reshape(PH, PW, 3)
            c.want += 1
            k = max(0, 1 - (n - i * 3) / 7) ** 3; h = 1000; w = round(h * 9 / 16); x = 960 + (i - 1) * (w + 42) - w // 2; y = 40 + round(k * H)
            if y < H: im = cv2.resize(c.last, (w, h), interpolation=cv2.INTER_AREA); f[y:min(H, y + h), x:x + w] = im[:H - y]
        return f, 0

_vy, _vx = np.mgrid[0:H, 0:W].astype(np.float32)
_v = np.clip(1.10 - .62 * (np.hypot((_vx - W / 2) / (W * .72), (_vy - H * .48) / (H * .62))) ** 2.6, .30, 1.10)[..., None].astype(np.float32)
_LIFT = np.clip(((np.arange(256) / 255.0) ** .80) * 1.10 * 255, 0, 255).astype(np.uint8)
def vivid(f):
    """2D arena: lighter ground, stronger colours, darker corners, so that the middle glows."""
    f = cv2.LUT(f, _LIFT).astype(np.float32); grey = f.mean(2, keepdims=True)
    return np.clip((grey + (f - grey) * 1.42) * _v, 0, 255).astype(np.uint8)

def rays(colour, cx, cy, turn, low=.16):
    """Sunburst in one colour, drawn small and scaled up."""
    k = 4; yy, xx = np.mgrid[0:H // k, 0:W // k].astype(np.float32); dx, dy = xx - cx / k, yy - cy / k
    d = np.hypot(dx, dy) / (max(W, H) / k); a = np.arctan2(dy, dx) + turn
    m = (.55 + .45 * np.clip(np.sin(a * 11) * 4, -1, 1) * np.clip(d * 5, 0, 1)) * np.clip(1.15 - d * 1.35, low, 1.15)
    return cv2.resize(np.clip(m[..., None] * np.array(colour[::-1], np.float32), 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)

GAME = {}
def game_art(path, size, glow=(255, 255, 255), flip=False):
    """Picture of the game (or of art/), large, with a dark edge and a glow."""
    key = (path, size, glow, flip)
    if key not in GAME:
        im = Image.open(R / path if path.startswith("art/tyrant") else SRC / path).convert("RGBA"); im = im.crop(im.getbbox()); k = size / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        im = im.filter(ImageFilter.UnsharpMask(3, 60, 2)); pad = 90; big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.paste(im, (pad, pad))
        a = big.getchannel("A"); out = Image.new("RGBA", big.size, glow + (0,)); out.putalpha(a.filter(ImageFilter.GaussianBlur(34)).point(lambda v: int(v * .8)))
        edge = Image.new("RGBA", big.size, (10, 8, 14, 0)); edge.putalpha(a.filter(ImageFilter.MaxFilter(9)))
        GAME[key] = sprite(Image.alpha_composite(Image.alpha_composite(out, edge), big))
    return GAME[key]

class Versus:
    """The mech against a boss: two halves slide together, VS falls on the beat."""
    def __init__(self, beat, boss, colour, mech="art/wave01/player/player_mk4.webp", mine=(255, 170, 40)):
        self.beat = beat; big = 900 if not WIDE else 820
        self.a, self.b = game_art(mech, round(big * .86), mine), game_art(boss, big, colour, True); self.colour, self.mine = colour, mine; self.vs = word("VS", 330 if not WIDE else 300, WHITE, -6)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = (yy - H * .5) + (xx - W / 2) * .28 if not WIDE else (xx - W / 2) + (yy - H / 2) * .28
        self.mask = np.clip(d / 6 + .5, 0, 1)[..., None]; self.line = np.clip(1 - np.abs(d) / 9, 0, 1)[..., None]
    def draw(self, n, total):
        k = (1 - min(1, n / 6)) ** 3; t = n * .010; hit = max(0, 1 - abs(n - 6) / 5)
        pa, pb = ((W * .28 - 900 * k, H * .56), (W * .73 + 900 * k, H * .47)) if WIDE else ((W * .47 - 1100 * k, H * .745), (W * .53 + 1100 * k, H * .262))
        low, high = rays(tuple(int(v * .75) for v in self.mine), *pa, t), rays(tuple(int(v * .75) for v in self.colour), *pb, -t)
        one, two = (high, low) if not WIDE else (low, high)
        f = (one * (1 - self.mask) + two * self.mask); f = (f * (1 - self.line) + 255 * self.line).astype(np.uint8)
        sway = math.sin(n * .22) * 8; z = 1 + .0035 * n + .05 * hit
        put(f, self.b, pb[0] + 26 * hit, pb[1] + sway, z); put(f, self.a, pa[0] - 26 * hit, pa[1] - sway, z)
        s, a = slam(n - 6, total - n + 9); put(f, self.vs, W / 2, H / 2, s, a)
        return f, 0

class Show:
    """Pictures of the game one after another, always in the same place. items: (path, colour, size), each for "each" pictures."""
    def __init__(self, items, each, y=.5): self.items, self.each, self.y = items, each, y
    def draw(self, n, total):
        i = min(len(self.items) - 1, int(n / self.each)) if len(self.items) * self.each >= total - 1 else int(n / self.each) % len(self.items)
        path, colour, size = self.items[i]; age = n - int(n / self.each) * self.each
        f = rays(tuple(int(v * .62) for v in colour), W / 2, H * self.y, n * .012)
        put(f, game_art(path, size, colour), W / 2, H * self.y, 1 + .16 * math.exp(-age / 2.2)); return f, 0

# ---------------------------------------------------------------- sound
def load(path):
    data = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(data, np.float32).reshape(-1, 2).copy()

def music(track, sections, seed=None, tail=2.5):
    """A piece of its own for each reel, from the game's music generator, with an end instead of a loop."""
    spec = dict(mg.TRACKS[track]); spec["sections"] = sections; spec["bars"] = len(sections)
    if seed: spec["seed"] = seed
    old = mg.wrap
    def keep(sig, total):
        n = total + int(mg.RATE * tail); out = np.zeros(n); out[:min(n, len(sig))] = sig[:n]
        fade = int(mg.RATE * tail); out[-fade:] *= np.linspace(1, 0, fade) ** 1.5
        return out
    mg.wrap = keep
    try: s = mg.render(spec)
    finally: mg.wrap = old
    n = int(len(s) * SR / mg.RATE); x = np.arange(n) * mg.RATE / SR
    return np.stack([np.interp(x, np.arange(len(s)), s[:, c]) for c in (0, 1)], 1).astype(np.float32)

class Reel:
    def __init__(self, name, track="battle", sections=("drop",), music_gain=.62, seed=None):
        self.name = name; self.bpm = mg.TRACKS[track]["bpm"]; self.beat = FPS * 60 / self.bpm
        self.track, self.sections, self.music_gain, self.seed = track, list(sections), music_gain, seed
        self.cuts, self.texts, self.sounds, self.dips = [], [], [], []
        self.n = 0
    def at(self, beats): return round(beats * self.beat)
    def shot(self, clip, start, until, punch=.10, flash=.55, gain=1.0, shake=0.0, grade=True, speed=1, top=420, focus=None):
        """Until: beat at which this shot ends."""
        end = self.at(until) if until < 500 else until - 1000
        self.cuts.append(dict(clip=clip, start=start, a=self.n, b=end, punch=punch, flash=flash, gain=gain, shake=shake, grade=grade, speed=speed, top=top, focus=focus)); self.n = end
    def frames(self, clip, start, count, **kw):
        self.cuts.append(dict(clip=clip, start=start, a=self.n, b=self.n + count, punch=kw.get("punch", .0), flash=kw.get("flash", .0), gain=kw.get("gain", 1.0), shake=0.0, grade=kw.get("grade", False), speed=kw.get("speed", 1))); self.n += count
    def end(self, beats, **kw):
        n = round(beats * self.beat); self.cuts.append(dict(clip=None, a=self.n, b=self.n + n, card=EndCard(self.beat, **kw), gain=0, flash=.9, punch=0, shake=0, grade=False))
        self.sound("boom", self.n + round(self.beat), .9); self.n += n
    def card(self, picture, until):
        end = self.at(until); self.cuts.append(dict(clip=None, a=self.n, b=end, card=StillCard(self.beat, picture), gain=0, flash=.9, punch=0, shake=0, grade=False)); self.sound("boom", self.n, .8); self.n = end
    def live_end(self, beats, clip, start, **kw):
        n = round(beats * self.beat); self.cuts.append(dict(clip=None, a=self.n, b=self.n + n, card=LiveEnd(self.beat, clip, start, **kw), gain=0, flash=.9, punch=0, shake=0, grade=False))
        self.sound("boom", self.n, .95); self.n += n
    def play(self, card, until, flash=.5):
        end = self.at(until); self.cuts.append(dict(clip=None, a=self.n, b=end, card=card, gain=0, flash=flash, punch=0, shake=0, grade=False)); self.n = end
    def phones(self, names, start, until):
        end = self.at(until); self.cuts.append(dict(clip=None, a=self.n, b=end, card=Phones(names, start), gain=0, flash=.5, punch=0, shake=0, grade=False)); self.n = end
    def text(self, a, b, text, **kw): self.texts.append(Text(self.at(a), self.at(b), text, **kw))
    def textf(self, a, b, text, **kw): self.texts.append(Text(a, b, text, **kw))
    def plate(self, a, b, text, y, **kw): self.texts.append(Plate(self.at(a), self.at(b), text, y, **kw))
    def sound(self, name, frame, gain=1.0): self.sounds.append((name, frame, gain))

    def picture(self, only=None):
        out = OUT / f"{self.name}.video.mp4"
        enc = None if only is not None else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-threads", "2", "-crf", "18", "-maxrate", "16M", "-bufsize", "24M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", "60",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(out)], stdin=subprocess.PIPE)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        top = np.clip(1 - np.abs(yy - (200 if WIDE else 330)) / 430, 0, 1) ** 1.3
        stills = {}
        for c in self.cuts:
            want = [n for n in (only or []) if c["a"] <= n < c["b"]]
            if only is not None and not want: continue
            clip = Clip(c["clip"], c["start"], c["speed"], c.get("top", 420)) if c["clip"] else None
            for n in range(c["a"], c["b"]):
                age = n - c["a"]
                if clip:
                    f = clip.next()
                    if only is not None and n not in want: continue
                    if c.get("focus"):      # nearer to a place in the picture: x, y (parts of the picture), how much
                        fx, fy, fz = c["focus"]; w, h = W / fz, H / fz; x = min(max(fx * W - w / 2, 0), W - w); y = min(max(fy * H - h / 2, 0), H - h)
                        f = cv2.warpAffine(f, np.float32([[fz, 0, -x * fz], [0, fz, -y * fz]]), (W, H), flags=cv2.INTER_CUBIC)
                    if FLAT(c["clip"]) or c["clip"].startswith("td_"): f = vivid(f)
                    if c["grade"]:
                        z = 1 + c["punch"] * math.exp(-age / 4.5) + .0009 * age
                        dx = dy = 0.0
                        if c["shake"]:
                            k = c["shake"] * math.exp(-age / 6); dx, dy = k * math.sin(age * 2.4), k * math.cos(age * 3.1)
                        if z > 1.001 or dx or dy:
                            m = np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]])
                            f = cv2.warpAffine(f, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                        f = cv2.LUT(f, GRADE)
                else:
                    if only is not None and n not in want: continue
                    f, _ = c["card"].draw(age, c["b"] - c["a"])
                live = [t for t in self.texts if t.a <= n < t.b]
                if live and clip and any(t.y < H * .4 and t.hit for t in live):
                    k = min(1, min(min(n - t.a + 1, t.b - n) for t in live if t.hit) / 5) * .5
                    f = (f * (1 - k * top[..., None])).astype(np.uint8)
                for t in live: t.draw(f, n)
                if c["flash"] and age < 4 and n > 0:
                    f = cv2.addWeighted(f, 1 - c["flash"] * (1 - age / 4), np.full_like(f, 255), c["flash"] * (1 - age / 4), 0)
                if only is not None: stills[n] = f
                else: enc.stdin.write(f.tobytes())
            if clip: clip.close()
        if only is not None: return stills
        enc.stdin.close(); assert enc.wait() == 0
        return out

    def audio(self):
        total = int(self.n / FPS * SR); mix = np.zeros((total + SR, 2), np.float32)
        cache = {}
        for c in self.cuts:
            if not c["clip"] or not c["gain"]: continue
            if c["clip"] not in cache: cache[c["clip"]] = load(raw(c["clip"], "wav"))
            a = int(c["a"] / FPS * SR); n = int((c["b"] - c["a"]) / FPS * SR); s = int(c["start"] * SR)
            if c["speed"] != 1:
                fast = cache[c["clip"]][s:s + int(n * c["speed"])]
                got = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"atempo={min(2, c['speed'])},atempo={max(1, c['speed'] / 2)}", "-f", "f32le", "-"], input=fast.tobytes(), stdout=subprocess.PIPE, check=True).stdout
                part = np.frombuffer(got, np.float32).reshape(-1, 2)[:n].copy() * c["gain"]
            else: part = cache[c["clip"]][s:s + n].copy() * c["gain"]
            if len(part) < 64: continue
            e = min(480, len(part) // 2); part[:e] *= np.linspace(0, 1, e)[:, None]; part[-e:] *= np.linspace(1, 0, e)[:, None]
            mix[a:a + len(part)] += part
        for name, frame, gain in self.sounds:
            s = load(SFX[name]) if isinstance(SFX[name], Path) else SFX[name]
            a = int(frame / FPS * SR); s = s[:len(mix) - a]; mix[a:a + len(s)] += s * gain
        m = music(self.track, self.sections, self.seed)[:total] * self.music_gain
        # The music makes room for loud hits.
        level = np.abs(mix[:len(m)]).max(1); win = SR // 50
        env = np.maximum.reduceat(level, np.arange(0, len(level), win)); hold = 0; duck = []
        for v in env: hold = max(v, hold * .86); duck.append(1 - .32 * min(1, hold))
        m *= np.interp(np.arange(len(m)), np.arange(len(duck)) * win, duck)[:, None]
        mix[:len(m)] += m; mix = mix[:total]
        g = int(.06 * SR); mix[:g] *= np.linspace(0, 1, g)[:, None] ** 2      # a hit in the very first picture would click
        f = min(total, int(.35 * SR)); mix[-f:] *= np.linspace(1, 0, f)[:, None]
        sound = OUT / f"{self.name}.f32"; (np.tanh(mix * .8)).astype(np.float32).tofile(sound)
        probe = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(sound), "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"], stderr=subprocess.PIPE, text=True).stderr
        j = json.loads(probe[probe.rindex("{"):])
        return sound, "loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true".format(**j) + ",alimiter=limit=0.78:level=false,aresample=48000"

    def render(self, sound_only=False):
        """Sound only: keeps the pictures of the finished file."""
        v = OUT / f"{self.name}.video.mp4"
        if sound_only: (OUT / f"{self.name}.mp4").rename(v)
        else: self.picture()
        sound, norm = self.audio(); out = OUT / f"{self.name}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(v), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(sound), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", norm, "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
            "-metadata", "title=Destroy Everything", str(out)], check=True)
        v.unlink(); sound.unlink()
        print(self.name, f"{self.n / FPS:.1f}s", f"{out.stat().st_size / 1e6:.1f} MB", flush=True)

# A little more contrast and light than the game itself, as phones show reels rather dark.
_x = np.arange(256) / 255.0
GRADE = np.clip((_x ** .92 + .045 * np.sin((_x - .5) * 2 * np.pi)) * 255, 0, 255).astype(np.uint8)
SFX = {}
def _boom():
    n = int(SR * 1.8); t = np.arange(n) / SR; rng = np.random.default_rng(3)
    low = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 14)) / SR) * np.exp(-t * 3.2)
    noise = np.convolve(rng.uniform(-1, 1, n), np.ones(24) / 24, "same") * np.exp(-t * 5) * 1.6
    s = np.tanh((low + noise) * 1.5) * .8; return np.stack([s, s], 1).astype(np.float32)
SFX["boom"] = _boom()
