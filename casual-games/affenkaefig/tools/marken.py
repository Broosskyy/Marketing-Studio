"""Werbemotive fuer Banner, Plakate und Fahnen. Eigene Schriftzuege, keine offiziellen Logos. Aufruf: marken.py <ziel.bin>
Atlas 2048x2560: 8 Banner 1024x256, 10 Plakate 409x512 in zwei Reihen, 4 Jahrgaenge 512x512. Dazu drohnen.bin: Punktbilder der Drohnenshow"""
import sys, io, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
W = __file__.rsplit('/', 2)[0] + '/godot/schrift/'
def ttf(n): t = TTFont(W + n); t.flavor = None; b = io.BytesIO(); t.save(b); return b.getvalue()
FETT = ttf('bowlby.woff2')
def f(g): return ImageFont.truetype(io.BytesIO(FETT), g)
def text(d, x, y, t, br, ho, c, an='mm', st=None):  # so gross wie moeglich
    g = 8
    while True:
        b = d.textbbox((0, 0), t, font=f(g + 4))
        if b[2] - b[0] > br or b[3] - b[1] > ho: break
        g += 4
    d.text((x, y), t, c, f(g), an, **({'stroke_width': max(2, g // 14), 'stroke_fill': st} if st else {}))
def verlauf(b, h, a, z):
    im = Image.new('RGB', (b, h)); p = im.load()
    for y in range(h):
        for x in range(b): t = (x / b * .5 + y / h * .5); p[x, y] = tuple(int(a[i] + (z[i] - a[i]) * t) for i in range(3))
    return im
def gitter(d, b, h, c, n, w=6):  # Kaefigstaebe
    for i in range(n + 1): x = i * b / n; d.line((x, 0, x, h), c, w)
def wellen(d, b, h, c, y0, amp, n=90, w=5):  # Pegel
    r = random.Random(b + n)
    for i in range(n): x = (i + .5) * b / n; a = amp * (.25 + .75 * abs(math.sin(i * .35) * math.cos(i * .11))) * (.6 + .4 * r.random()); d.line((x, y0 - a, x, y0 + a), c, w)
def karos(d, x0, y0, b, h, g, a, z):
    for i in range(int(b / g) + 1):
        for j in range(int(h / g) + 1): d.rectangle((x0 + i * g, y0 + j * g, min(x0 + b, x0 + i * g + g), min(y0 + h, y0 + j * g + g)), a if (i + j) % 2 else z)
def affe(d, x, y, r, fe, ha):  # schlichter eigener Affenkopf
    for s in (-1, 1): d.ellipse((x + s * r * .95 - r * .34, y - r * .36, x + s * r * .95 + r * .34, y + r * .32), fe); d.ellipse((x + s * r * .95 - r * .2, y - r * .22, x + s * r * .95 + r * .2, y + r * .18), ha)
    d.ellipse((x - r, y - r, x + r, y + r), fe); d.ellipse((x - r * .74, y - r * .42, x + r * .06, y + r * .42), ha); d.ellipse((x - r * .06, y - r * .42, x + r * .74, y + r * .42), ha); d.ellipse((x - r * .66, y - r * .02, x + r * .66, y + r * .86), ha)
    for s in (-1, 1): d.ellipse((x + s * r * .33 - r * .11, y - r * .2, x + s * r * .33 + r * .11, y + r * .06), '#141012'); d.ellipse((x + s * r * .1 - r * .05, y + r * .24, x + s * r * .1 + r * .05, y + r * .33), '#141012')
    d.arc((x - r * .4, y + r * .1, x + r * .4, y + r * .66), 20, 160, '#141012', max(3, int(r * .07))); d.arc((x - r * 1.12, y - r * 1.22, x + r * 1.12, y + r * 1.0), 180, 360, '#17171b', int(r * .16))
    for s in (-1, 1): d.rounded_rectangle((x + s * r * 1.12 - r * .2, y - r * .42, x + s * r * 1.12 + r * .2, y + r * .38), r * .12, '#c01a22')
R, G, S, H = (176, 19, 27), (255, 184, 10), (20, 20, 24), (246, 239, 228)
def banner(n):
    b, h = 1024, 256
    if n == 0: im = verlauf(b, h, (150, 12, 20), (70, 6, 12)); d = ImageDraw.Draw(im); gitter(d, b, h, (190, 40, 40), 26, 5); affe(d, 130, 132, 78, '#4a2c1c', '#c08a62'); text(d, 620, 104, 'AFFENKÄFIG', 740, 130, G, st=S); text(d, 620, 206, 'FESTIVAL · FLUGPLATZ MENDIG', 700, 44, H)
    if n == 1: im = verlauf(b, h, G, (255, 140, 0)); d = ImageDraw.Draw(im); text(d, 512, 104, '11.–12. JUNI', 900, 130, S); text(d, 512, 208, 'RAUS AUS DEM KÄFIG', 900, 48, R)
    if n == 2: im = verlauf(b, h, (10, 34, 60), (4, 12, 26)); d = ImageDraw.Draw(im); wellen(d, b, h, (22, 92, 138), 128, 110); text(d, 512, 110, 'RHEINAUDIO', 900, 140, H, st=(4, 12, 26)); text(d, 512, 212, 'LABEL · BOOKING · KÖLN', 760, 40, (70, 200, 255))
    if n == 3: im = verlauf(b, h, (60, 200, 255), (20, 90, 170)); d = ImageDraw.Draw(im); wellen(d, b, h, (120, 225, 255), 210, 60, 120, 4); text(d, 512, 128, 'RHEINAUDIO', 940, 170, (4, 14, 30))
    if n == 4: im = verlauf(b, h, (18, 18, 22), (40, 40, 48)); d = ImageDraw.Draw(im); [d.polygon([(x, 0), (x + 40, 0), (x + 190, 256), (x + 60, 256)], c) for x, c in ((60, (70, 26, 90)), (260, (24, 60, 100)), (560, (90, 40, 24)), (800, (24, 90, 70)))]; text(d, 512, 104, 'EVT MEDIA', 860, 140, H, st=S); text(d, 512, 208, 'TON · LICHT · BÜHNE · EFFEKTE', 860, 44, G)
    if n == 5: im = Image.new('RGB', (b, h), H); d = ImageDraw.Draw(im); d.rectangle((0, 0, 256, 256), S); text(d, 128, 128, 'EVT', 210, 120, G); text(d, 640, 128, 'EVT MEDIA', 700, 130, S)
    if n == 6: im = verlauf(b, h, (240, 240, 236), (205, 208, 212)); d = ImageDraw.Draw(im); karos(d, 0, 0, 160, 256, 32, S, H); karos(d, 864, 0, 160, 256, 32, S, H); text(d, 512, 104, 'TEA MENDIG', 660, 120, (200, 30, 30)); text(d, 512, 204, 'TEST EVENT AREA', 640, 50, S)
    if n == 7: im = verlauf(b, h, (24, 28, 34), (10, 12, 16)); d = ImageDraw.Draw(im); [d.polygon([(x, 0), (x + 70, 0), (x + 10, 256), (x - 60, 256)], (200, 30, 30)) for x in (60, 190, 860, 990)]; text(d, 525, 104, 'TEA MENDIG', 600, 120, H); text(d, 525, 204, 'VOLLGAS AUF DEM FLUGPLATZ', 580, 40, G)
    return im
def plakat(n):
    b, h = 409, 512; m = b / 2
    if n == 0: im = verlauf(b, h, (190, 24, 30), (50, 4, 10)); d = ImageDraw.Draw(im); [d.polygon([(m, 215), (m + 600 * math.cos(a), 215 + 600 * math.sin(a)), (m + 600 * math.cos(a + .13), 215 + 600 * math.sin(a + .13))], (214, 60, 30)) for a in [i * math.tau / 24 for i in range(24)]]; affe(d, m, 215, 106, '#4a2c1c', '#c08a62'); text(d, m, 52, 'AFFENKÄFIG', 370, 70, G, st=S); text(d, m, 392, 'FESTIVAL', 330, 74, H, st=S); text(d, m, 462, '11.–12. JUNI · MENDIG', 360, 34, G)
    if n == 1: im = Image.new('RGB', (b, h), S); d = ImageDraw.Draw(im); gitter(d, b, h, (60, 14, 18), 9, 9); [text(d, m, y, t, 380, 100, c) for y, t, c in ((90, 'LASS', H), (200, 'DEN', H), (310, 'AFFEN', G), (420, 'RAUS', (230, 40, 40)))]
    if n == 2: im = verlauf(b, h, (6, 24, 48), (20, 120, 180)); d = ImageDraw.Draw(im); [d.ellipse((m - r, 230 - r, m + r, 230 + r), (10, 14, 20) if i % 2 else (20, 26, 34)) for i, r in enumerate(range(168, 60, -7))]; d.ellipse((m - 58, 172, m + 58, 288), (70, 200, 255)); d.ellipse((m - 7, 223, m + 7, 237), S); text(d, m, 440, 'RHEINAUDIO', 380, 80, H); text(d, m, 488, 'LABEL & BOOKING', 300, 28, (70, 200, 255))
    if n == 3: im = verlauf(b, h, (70, 200, 255), (240, 250, 255)); d = ImageDraw.Draw(im); wellen(d, b, h, (10, 60, 110), 240, 150, 40, 6); text(d, m, 64, 'RHEINAUDIO', 380, 80, S); text(d, m, 456, 'SOUND VOM RHEIN', 370, 44, S)
    if n == 4: im = Image.new('RGB', (b, h), (10, 10, 14)); d = ImageDraw.Draw(im); [d.polygon([(x, 90), (x - 90 + k * 50, 360), (x - 30 + k * 50, 360)], c) for k, (x, c) in enumerate(((70, (120, 30, 160)), (160, (30, 110, 200)), (250, (220, 120, 20)), (340, (30, 170, 110))))]; d.rectangle((30, 74, 379, 92), (120, 120, 130)); d.rectangle((60, 360, 349, 376), (60, 60, 70)); text(d, m, 428, 'EVT MEDIA', 370, 80, H); text(d, m, 484, 'WIR MACHEN BÜHNE', 340, 30, G)
    if n == 5: im = verlauf(b, h, G, (255, 120, 0)); d = ImageDraw.Draw(im); [text(d, m, y, t, 370, 84, S) for y, t in ((86, 'TON'), (182, 'LICHT'), (278, 'BÜHNE'), (374, 'FEUER'))]; text(d, m, 468, 'EVT MEDIA', 300, 46, H, st=S)
    if n == 6: im = verlauf(b, h, (236, 236, 232), (190, 196, 204)); d = ImageDraw.Draw(im); d.polygon([(150, 380), (260, 380), (214, 120), (196, 120)], (60, 62, 68)); [d.rectangle((201 - i, 360 - i * 52, 208 + i, 380 - i * 52 + 6), H) for i in range(5)]; karos(d, 0, 0, b, 60, 30, S, H); text(d, m, 430, 'TEA MENDIG', 380, 70, (200, 30, 30)); text(d, m, 484, 'TEST EVENT AREA', 330, 30, S)
    if n == 7: im = Image.new('RGB', (b, h), (200, 30, 30)); d = ImageDraw.Draw(im); [d.polygon([(m - 150, y), (m, y - 80), (m + 150, y), (m + 150, y + 46), (m, y - 34), (m - 150, y + 46)], c) for y, c in ((140, (230, 70, 60)), (220, H), (300, (230, 70, 60)))]; text(d, m, 400, 'VOLLGAS', 370, 76, H); text(d, m, 470, 'TEA MENDIG', 300, 46, G)
    if n == 8: im = verlauf(b, h, (255, 200, 30), (255, 150, 0)); d = ImageDraw.Draw(im); d.arc((60, -60, 420, 330), 60, 175, (120, 60, 0), 74); d.arc((66, -60, 414, 324), 62, 173, (255, 236, 90), 58); text(d, m, 392, 'BANANEN-BAR', 380, 70, S); text(d, m, 462, 'NEBEN DER KÄFIG STAGE', 360, 34, R)
    if n == 9: im = Image.new('RGB', (b, h), (20, 20, 24)); d = ImageDraw.Draw(im); text(d, m, 44, 'PARTNER', 260, 40, G); [(d.rounded_rectangle((24, y, 385, y + 92), 14, bg), text(d, m, y + 46, t, 320, 60, c)) for y, t, bg, c in ((82, 'AFFENKÄFIG', R, G), (188, 'RHEINAUDIO', (10, 34, 60), (70, 200, 255)), (294, 'EVT MEDIA', H, S), (400, 'TEA MENDIG', (200, 30, 30), H))]
    return im
def jahr(n):
    b = h = 512; j, tag, wort, a, z, c = (('2024', '31. AUGUST – 1. SEPTEMBER', '6 STAGES · 90 ACTS', (20, 60, 40), (8, 24, 18), (120, 230, 140)), ('2025', '11.–13. JULI', 'DREI TAGE FREI', (16, 40, 90), (6, 12, 34), (90, 190, 255)), ('2026', '12.–14. JUNI', '14 JAHRE AFFENKÄFIG', (110, 20, 70), (34, 6, 26), (255, 110, 190)), ('2027', '11.–12. JUNI', 'JUBILÄUM', (180, 20, 24), (70, 4, 10), G))[n]
    im = verlauf(b, h, a, z); d = ImageDraw.Draw(im); m = 256
    if n == 3: [d.polygon([(m, 250), (m + 700 * math.cos(w), 250 + 700 * math.sin(w)), (m + 700 * math.cos(w + .12), 250 + 700 * math.sin(w + .12))], (220, 90, 20)) for w in [i * math.tau / 26 for i in range(26)]]
    gitter(d, b, h, tuple(min(255, int(q * 1.5)) for q in a), 12, 4); text(d, m, 62, 'AFFENKÄFIG', 470, 70, H, st=S); text(d, m, 236, j, 480, 210, c, st=S); text(d, m, 386, wort, 470, 78, H, st=S); text(d, m, 464, tag, 460, 44, c, st=S); return im
def punkte(bild, n, b=128):  # gleichmaessig verteilte Punkte in einem Schwarzweissbild
    import numpy as np
    a = np.argwhere(np.asarray(bild) > 128).astype(float); r = np.random.default_rng(2); w = [a[r.integers(len(a))]]; d = np.full(len(a), 1e9)
    for _ in range(n - 1): d = np.minimum(d, ((a - w[-1]) ** 2).sum(1)); w.append(a[d.argmax()])
    w = np.array(w); return np.stack([w[:, 1], w[:, 0]], 1)[np.lexsort((w[:, 0], w[:, 1]))]
def drohnen(pfad, N=400):
    import numpy as np
    aus = b''
    for q in (['AFFEN', 'KÄFIG'], 'affe', ['2024'], ['2025'], ['2026'], ['2027'], ['JUBI', 'LÄUM'], ['RHEIN', 'AUDIO'], ['EVT', 'MEDIA'], ['TEA', 'MENDIG'], 'banane'):
        im = Image.new('L', (256, 128)); d = ImageDraw.Draw(im)
        if q == 'affe':
            r = 40; x, y = 128, 66
            for s in (-1, 1): d.ellipse((x + s * 40 - 14, y - 14, x + s * 40 + 14, y + 14), outline=255, width=4); d.ellipse((x + s * 14 - 5, y - 13, x + s * 14 + 5, y - 3), 255)
            d.ellipse((x - r, y - r, x + r, y + r), outline=255, width=4); d.arc((x - 20, y - 4, x + 20, y + 24), 15, 165, 255, 4); d.arc((x - 48, y - 54, x + 48, y + 40), 190, 350, 255, 5)
        elif q == 'banane': d.arc((60, -40, 200, 108), 20, 170, 255, 22)
        else:
            for i, z in enumerate(q): text(d, 128, 64 if len(q) == 1 else 34 + i * 60, z, 236, 84 if len(q) == 1 else 50, 255)
        aus += punkte(im, N).astype('u1').tobytes()
    open(pfad, 'wb').write(aus); print('Drohnen', len(aus))
if __name__ == '__main__':
    A = Image.new('RGB', (2048, 2560), (20, 20, 24))
    for i in range(8): A.paste(banner(i), ((i % 2) * 1024, (i // 2) * 256))
    for i in range(10): A.paste(plakat(i), ((i % 5) * 409, 1024 + (i // 5) * 512))
    for i in range(4): A.paste(jahr(i), (i * 512, 2048))
    drohnen(sys.argv[1].replace('marken.bin', 'drohnen.bin')); b = io.BytesIO(); A.save(b, 'WEBP', quality=88, method=6); open(sys.argv[1], 'wb').write(b.getvalue()); print(len(b.getvalue()) / 1e3, 'kB'); len(sys.argv) > 2 and A.crop((0, 2048, 2048, 2560)).resize((1400, 350)).save(sys.argv[2])
