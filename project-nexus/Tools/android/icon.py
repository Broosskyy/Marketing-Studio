"""Draws the app icon from the project's own symbol sheet: two layers for Android and one flat picture. Usage: py -3 Tools/android/icon.py
Android cuts the layers itself: only the middle 66 of 108 parts are always visible, so the symbol stays inside them."""
import math, os
from PIL import Image, ImageChops, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); U = H+'/../../Unity/Assets/Nexus/'; OUT = U+'Icons/'; N = 432; S = 4; B = N*S
AMBER = (255, 176, 74); CREAM = (244, 235, 219); TEAL = (92, 240, 209)

def symbol(name, size):
    names = [l.strip() for l in open(U+'Resources/UI/icons.txt', encoding='utf8') if l.strip()]; sheet = Image.open(U+'Resources/UI/icons.png').convert('RGBA'); c = sheet.width//8; i = names.index(name)
    a = sheet.crop((i%8*c, i//8*c, i%8*c+c, i//8*c+c)).getchannel('A'); return a.crop(a.getbbox()).resize((size, round(size*a.crop(a.getbbox()).height/a.crop(a.getbbox()).width)), Image.LANCZOS)

def glow(mask, colour, radius, strength):
    g = mask.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: min(255, int(v*strength))); l = Image.new('RGBA', mask.size, colour+(0,)); l.putalpha(g); return l

def back():
    im = Image.new('RGB', (B//4, B//4)); px = im.load(); n = im.width
    for y in range(n):
        for x in range(n):
            u, v = x/n-.5, y/n-.5; d = math.hypot(u*1.05, v+.12); warm = max(0, 1-math.hypot(u, v-.42)*1.9)**2; k = max(0, 1-d*1.35)
            px[x, y] = tuple(min(255, int(a)) for a in (9+22*k+120*warm, 14+40*k+62*warm, 24+62*k+18*warm))
    return im.resize((B, B), Image.BICUBIC).convert('RGBA')

def fore():
    im = Image.new('RGBA', (B, B)); c = B/2; ring = Image.new('L', (B, B)); d = ImageDraw.Draw(ring); r = B*.255; w = int(B*.020)
    d.arc((c-r, c-r, c+r, c+r), 128, 412, fill=255, width=w)
    for a in (128, 412): d.ellipse((c+(r-w/2)*math.cos(math.radians(a))-w/2, c+(r-w/2)*math.sin(math.radians(a))-w/2, c+(r-w/2)*math.cos(math.radians(a))+w/2, c+(r-w/2)*math.sin(math.radians(a))+w/2), fill=255)
    im.alpha_composite(glow(ring, AMBER, B*.022, 1.1)); solid = Image.new('RGBA', (B, B), AMBER+(0,)); solid.putalpha(ring); im.alpha_composite(solid)
    m = symbol('wing', int(B*.33)); half = Image.new('L', (B, B)); half.paste(m, (int(c-m.width/2), int(c-m.height/2-B*.012)))
    im.alpha_composite(glow(half, TEAL, B*.016, .9)); s = Image.new('RGBA', (B, B), CREAM+(0,)); s.putalpha(half); im.alpha_composite(s); return im

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); b, f = back(), fore(); both = b.copy(); both.alpha_composite(f)
    b.resize((N, N), Image.LANCZOS).convert('RGB').save(OUT+'android_back.png'); f.resize((N, N), Image.LANCZOS).save(OUT+'android_fore.png')
    cut = int(B*21/108); flat = both.crop((cut, cut, B-cut, B-cut)).resize((512, 512), Image.LANCZOS); mask = Image.new('L', (2048, 2048)); ImageDraw.Draw(mask).rounded_rectangle((0, 0, 2047, 2047), 440, fill=255); flat.putalpha(ImageChops.multiply(flat.getchannel('A'), mask.resize((512, 512), Image.LANCZOS))); flat.save(OUT+'icon.png'); print('icons written to', os.path.normpath(OUT))
