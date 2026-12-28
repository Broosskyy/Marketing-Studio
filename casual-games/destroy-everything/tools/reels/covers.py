"""Cover pictures (1080x1920). All of it stays inside the middle square, because the profile grid crops the picture."""
from kit import *
A = SRC / "art/wave01"
def art_im(path, size, flip=False, glow=(255, 190, 90)):
    im = Image.open(path).convert("RGBA"); im = im.crop(im.getbbox())
    k = size / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    pad = 60; big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.paste(im, (pad, pad))
    a = big.getchannel("A"); halo = Image.new("RGBA", big.size, glow + (0,)); halo.putalpha(a.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .75)))
    return sprite(Image.alpha_composite(halo, big))
def ground(tint=None, power=.0):
    f = cv2.imread(str(R / "art/bg.png")).copy()
    # The burning city sits higher here, behind the middle square.
    if tint: f = cv2.addWeighted(f, 1 - power, np.full_like(f, tint[::-1]), power, 0)
    return f
def still(name, at):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(at), "-i", str(raw(name, "mp4")), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE).stdout
    return np.frombuffer(p, np.uint8).reshape(H, W, 3).copy()
def dim(f, k=.55, blur=9):
    f = cv2.GaussianBlur(f, (0, 0), blur); return (f * k).astype(np.uint8)
def cover(n): return OUT / f"{n}_{L('titelbild', 'cover')}.png"
def save(n, f):
    cv2.imwrite(str(cover(n)), f)
def logo(f, y=1395, k=.50): put(f, art("logo"), W / 2, y, k)
def rays(f, cx, cy, colour, power=.5):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot(xx - cx, yy - cy); an = np.arctan2(yy - cy, xx - cx)
    m = (np.clip(np.sin(an * 14), 0, 1) * .5 + .5) * np.clip(1 - d / 1100, 0, 1) ** 1.4 * power
    return np.clip(f * (1 - m[..., None] * .4) + np.array(colour[::-1], np.float32) * m[..., None], 0, 255).astype(np.uint8)

def c1():
    f = rays(ground(), 700, 980, (255, 150, 40), .7)
    put(f, art_im(A / "player/player_mk4.webp", 760), 700, 990)
    put(f, art_im(A / "player/player_mk1.webp", 210, glow=(90, 220, 255)), 190, 1255)
    put(f, word(L("KLEIN WIRD", "TINY TO"), 128, WHITE, -4), 540, 500); put(f, word(L("RIESIG!", "GIANT!"), 214, GOLD, -4), 540, 668)
    logo(f, 1420, .46); save(1, f)
def c2():
    f = rays(ground((120, 16, 10), .55), 540, 960, (255, 70, 20), .9)
    put(f, art_im(A / "bosses/boss_magma_titan.webp", 860, glow=(255, 90, 20)), 540, 1060)
    put(f, word(L("SCHAFFST", "CAN YOU"), 176, WHITE, -4), 540, 485); put(f, word(L("DU IHN?", "BEAT IT?"), 190, GOLD, -4), 540, 640)
    logo(f, 1420, .46); save(2, f)
def c3():
    f = rays(ground(), 540, 930, (255, 160, 60), .8)
    put(f, art_im(A / "bosses/boss_magma_titan.webp", 480, glow=(255, 90, 20)), 190, 900); put(f, art_im(A / "bosses/boss_frost_warden.webp", 480, True, (120, 220, 255)), 890, 900)
    put(f, art("robot"), 540, 1010, .98)
    put(f, art("logo"), 540, 610, .92); put(f, word(L("DER TRAILER", "THE TRAILER"), 128, WHITE, 0), 540, 1420); save(3, f)
def c4():
    f = rays(dim(still("full", 6.2), .6, 5), 540, 1010, (70, 170, 255), .7)
    for k, (x, y, s) in enumerate(((150, 1200, 170), (330, 1130, 260), (590, 1060, 420), (860, 940, 600))): put(f, art_im(A / f"player/player_mk{k + 1}.webp", s, glow=(90, 220, 255) if k < 3 else (255, 190, 90)), x, y)
    put(f, word(L("EIN GANZER", "ONE FULL"), 150, WHITE, -4), 540, 500); put(f, word(L("LAUF", "RUN"), 230, GOLD, -4), 440, 672)
    logo(f, 1420, .46); save(4, f)
def skin(name, size, glow):
    p = SRC / f"art/skins/{name}/player_mk4.webp"
    return art_im(p if p.exists() else A / "player/player_mk4.webp", size, glow=glow)
SKINS = [("original", "1", (255, 190, 90)), ("frost", "2", (130, 220, 255)), ("shadow", "3", (190, 90, 255)), ("gold", "4", (255, 220, 90)), ("emerald", "5", (70, 240, 150))]
def c5(plain=False):
    f = rays(ground((40, 20, 90), .45), 540, 1000, (170, 90, 255), .8)
    spots = [(200, 860, 340), (880, 860, 340), (270, 1190, 380), (810, 1190, 380), (540, 1010, 470)]
    for (n, num, g), (x, y, s) in zip([SKINS[i] for i in (0, 1, 2, 4, 3)], spots):
        put(f, skin(n, s, g), x, y); put(f, word(num, 110, WHITE, 0), x - s * .36, y + s * .34)
    put(f, word(L("WELCHER SKIN", "WHICH SKIN"), 140, WHITE, -4), 540, 500); put(f, word(L("BIST DU?", "ARE YOU?"), 180, GOLD, -4), 540, 655)
    if plain:
        put(f, art("logo"), 540, 270, .5); return f
    logo(f, 1450, .40); save(5, f)
def c6():
    f = rays(ground((90, 20, 20), .4), 540, 900, (255, 110, 40), .8)
    put(f, art_im(A / "bosses/boss_colossus.webp", 520, glow=(255, 150, 60)), 215, 880); put(f, art_im(A / "bosses/boss_frost_warden.webp", 520, True, (120, 220, 255)), 865, 880); put(f, art_im(A / "bosses/boss_sentinel.webp", 520, glow=(120, 160, 255)), 540, 900)
    put(f, art_im(A / "player/player_mk4.webp", 400), 540, 1225)
    put(f, word(L("3 BOSSE", "3 BOSSES"), L(200, 180), RED, -4), L(400, 540), 480); put(f, word("1 MECH", 150, GOLD, -4), 560, 620)
    logo(f, 1450, .40); save(6, f)
def c7():
    f = dim(still("td2", 5.0), .75, 2); f = rays(f, 540, 960, (255, 120, 40), .45)
    put(f, word("TOWER", 250, GOLD, -4), 540, 560); put(f, word("DEFENSE", 210, GOLD, -4), 540, 760)
    put(f, word(L("STECKT AUCH DRIN", "IS IN HERE TOO"), 100, WHITE, -4), 540, 925)
    put(f, art("robot"), 540, 1230, .62); logo(f, 1510, .40); save(7, f)
def c8():
    f = dim(still("a3", 6.4), .85, 1.2)
    put(f, word(L("JETZT IN", "NOW IN"), 150, WHITE, -4), 540, 500); put(f, word("3D", 330, GOLD, -4), 540, 730)
    logo(f, 1440, .42); save(8, f)
if __name__ == "__main__":
    for c in ((c1, c2, c3, c4, c5, c6, c7, c8) if len(sys.argv) < 2 else [globals()["c" + x] for x in sys.argv[1:]]): c()
    o = Image.new("RGB", (8 * 282, 500))
    for i in range(8):
        if (cover(i + 1)).exists(): o.paste(Image.open(cover(i + 1)).resize((280, 498), Image.LANCZOS), (i * 282, 0))
    o.save(R / "p.png")
