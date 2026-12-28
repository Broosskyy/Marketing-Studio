# Schneidet Teaser (hochkant) und Trailer (quer): python3 tools/film_schnitt.py trailer|teaser <bilder> <ton.wav> <ziel.mp4> [bild=<n,n,...>:<ziel.jpg>]
import sys, subprocess, io, math, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
art, ordner, ton, ziel = sys.argv[1:5]; probe = sys.argv[5] if len(sys.argv) > 5 else ''; FPS = 30; B = 60 / 132; ordner = Path(ordner); W, H = (1920, 1080) if art == 'trailer' else (1080, 1920); hk = H > W
from fontTools.ttLib import TTFont
f = TTFont(Path(__file__).resolve().parent.parent / 'godot/schrift/bowlby.woff2'); f.flavor = None; roh = io.BytesIO(); f.save(roh)
def schrift(g): return ImageFont.truetype(io.BytesIO(roh.getvalue()), g)
KLEIN = next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if Path(p).exists())
GELB, ROT, WEISS = (255, 184, 10), (225, 38, 44), (246, 239, 228)
# Bild, Laenge in Schlaegen, Beginn im Bildmaterial, Text (gross, klein)
PLAN = {'trailer': [('stadt', 8, 0, ('MENDIG', 'nachgebaut aus echten Geodaten')), ('see', 4, 0, None), ('gasse', 4, 0, ('13.535 GEBÄUDE', '')), ('affe', 8, 0, ('DU BIST DER AFFE', '')), ('platz', 7, 0, ('11. + 12. JUNI 2027', 'Flugplatz Mendig')), ('', 1, 0, None),
    ('buehne', 4, 0, ('AFFENKÄFIG', 'Festival')), ('jubel', 4, 0, None), ('tor', 4, 0, ('HANGAR 5', 'Musik die mich antreibt')), ('hangar', 4, 3, None), ('strasse', 4, 0, ('FAHREN', '')), ('monster', 4, 0, ('PLÄTTEN', '')), ('bike', 4, 0, None), ('kart', 4, 0, ('DRÄNGELN', '')),
    ('jet', 4, 0, ('FLIEGEN', '')), ('tanz', 4, 0, ('FEIERN', '')), ('royale', 4, 0, ('LANDEN', '')), ('feuer', 4, 0, None), ('kampf', 6, 0, ('KÄMPFEN', '')), ('gold', 6, 0, ('AUSRASTEN', '')), ('strahl', 4, 0, None), ('koloss', 4, 0, None), ('keller', 4, 0, None),
    ('vulkan', 8, 0, ('DANN ERWACHT', 'der Vulkan')), ('magmor', 8, 0, ('MAGMOR', '60 Meter Lava')), ('mech', 8, 0, None), ('finale', 12, 0, None), ('schluss', 12, 0, None)],
  'teaser': [('affe', 4, 1, ('DU WOLLTEST', 'nur feiern')), ('vulkan', 4, 1, ('MENDIG', 'hat andere Pläne')), ('magmor', 5, 2, None), ('', 1, 0, None), ('buehne', 2, 2, None), ('hangar', 2, 5, None), ('strasse', 2, 0, None), ('monster', 2, 2, None), ('kampf', 3, 3, None), ('gold', 3, 2, None), ('jet', 2, 1, None), ('koloss', 2, 1, None), ('mech', 4, 3, None), ('augen', 4, 0, None), ('schluss', 8, 0, None)]}[art]
HART = {'trailer': range(32, 104, 4), 'teaser': range(14, 40, 2)}[art]; letzt = None
def breite(d, t, s, ab): return sum(d.textlength(c, font=s) + ab for c in t) - ab
def zeile(d, t, y, s, farbe, ab=0, rand=0):
    x = (W - breite(d, t, s, ab)) / 2
    for c in t: d.text((x, y), c, font=s, fill=farbe, stroke_width=rand, stroke_fill=(20, 8, 14, farbe[3] if len(farbe) > 3 else 255)); x += d.textlength(c, font=s) + ab
def passend(t, ziel_, gr):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    while breite(d, t, schrift(gr), 0) > ziel_: gr -= 4
    return gr
cache = {}
def titel(im, txt, u, dauer, tempo):  # knallt kurz zu gross herein und steht dann
    gross, klein = txt; t = u * dauer; dauer = min(dauer, 1.15 if tempo and not hk else 3.0); aus = min(1, (dauer - t) / .18); ein = min(1, t / .1); a = max(0, min(ein, aus))
    if a <= 0: return im
    if txt not in cache:
        g = passend(gross, W * (.86 if hk else .8), 190 if hk else 170 if len(gross) < 12 else 130); s = schrift(g); l = Image.new('RGBA', (W, int(g * 2.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(l); zeile(d, gross, g * .3, s, WEISS + (255,) if not tempo else GELB + (255,), 0, max(4, g // 22))
        if klein: k = ImageFont.truetype(KLEIN, int(max(62 if hk else 44, g * .3))); zeile(d, klein, g * 1.6, k, WEISS + (255,), 3, 4)
        sch = l.getchannel('A').filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .7)); o = Image.new('RGBA', l.size, (0, 0, 0, 0)); o.putalpha(sch); cache[txt] = Image.alpha_composite(o, l)
    l = cache[txt]; z = 1 + .35 * max(0, 1 - t / .13) ** 2 + .03 * t if tempo else 1 + .035 * t; q = l.resize((int(l.width * z), int(l.height * z)), Image.BICUBIC); q.putalpha(q.getchannel('A').point(lambda v: int(v * a))); y = int(H * (.68 if hk else .76 if klein else .83) - q.height / 2 + l.height * .1); im = im.convert('RGBA'); im.alpha_composite(q.crop((x0 := max(0, (q.width - W) // 2), 0, min(q.width, x0 + W), q.height)), (0, max(0, y))); return im.convert('RGB')
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .34 * np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2 - .12, 0, 1))[..., None].astype(np.float32)
def farbe(a, schlag, heiss):  # leichte Kontrastkurve, Vignette
    a = a.astype(np.float32) / 255; a = 1 - (1 - a) ** heiss if heiss != 1 else a; a = a + (a * a * (3 - 2 * a) - a) * .32; a = a * VIG; return a
def schluss(u, dauer):
    global letzt
    if 'karte' not in cache:
        h = letzt.filter(ImageFilter.GaussianBlur(26)); h = ImageEnhance.Brightness(h).enhance(.34); cache['karte'] = h
        l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l); m = H * (.36 if hk else .27); g1 = passend('AFFENKÄFIG', W * (.9 if hk else .72), 260); zeile(d, 'AFFENKÄFIG', m, schrift(g1), GELB + (255,), 0, 8); g2 = passend('MENDIG', W * (.6 if hk else .36), 170); zeile(d, 'MENDIG', m + g1 * 1.15, schrift(g2), WEISS + (255,), int(g2 * .12), 6); cache['logo'] = (l, m + g1 * .9)
        l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l); y = m + g1 * 1.15 + g2 * 1.55; g3 = 62 if hk else 54; w = breite(d, 'DAS SPIEL', schrift(g3), 6) + 90; d.rounded_rectangle([(W - w) / 2, y, (W + w) / 2, y + g3 * 1.75], 22, fill=ROT + (255,)); zeile(d, 'DAS SPIEL', y + g3 * .22, schrift(g3), WEISS + (255,), 6); k = ImageFont.truetype(KLEIN, 42 if hk else 38); zeile(d, 'Browser  ·  Android  ·  PC', y + g3 * 2.5, k, WEISS + (255,), 1)
        zeile(d, 'Festival: 11. + 12. Juni 2027, Flugplatz Mendig', y + g3 * 2.5 + 64, ImageFont.truetype(KLEIN, 32 if hk else 28), GELB + (255,), 0); q = ImageFont.truetype(KLEIN, 19 if hk else 17); cz = ['Alle Bilder stammen aus dem Spiel. Geodaten: © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0,', 'www.lvermgeo.rlp.de (Daten bearbeitet). Kartendaten: © OpenStreetMap-Mitwirkende, ODbL.']
        for i, c in enumerate(cz): zeile(d, c, H - (170 if hk else 74) + i * 27, q, (246, 239, 228, 190), 0)
        cache['rest'] = l
    t = u * dauer; z = 1.06 + .02 * t; h = cache['karte']; h = h.resize((int(W * z), int(H * z)), Image.BILINEAR).crop((int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H)).convert('RGBA'); l, my = cache['logo']; z = 1 + .5 * max(0, 1 - t / .16) ** 2 + .008 * t
    q = l.resize((int(W * z), int(H * z)), Image.BICUBIC); ox = int((q.width - W) / 2); oy = int(my * (z - 1)); h.alpha_composite(q.crop((ox, oy, ox + W, oy + H))); a = max(0, min(1, (t - .85) / .35))
    if a > 0: r = cache['rest'].copy(); r.putalpha(r.getchannel('A').point(lambda v: int(v * a))); h.alpha_composite(r)
    return h.convert('RGB')
ges = sum(p[1] for p in PLAN); N = round(ges * B * FPS); start = []; b = 0
for p in PLAN: start.append(b); b += p[1]
def bild(n):
    global letzt
    s = n / FPS / B; j = max(i for i in range(len(PLAN)) if round(start[i] * B * FPS) <= n); name, l, von, txt = PLAN[j]; a0 = round(start[j] * B * FPS); u = (n - a0) / max(1, round(l * B * FPS)); dauer = l * B; heiss = start[j] in HART or (start[j] >= min(HART) and start[j] < max(HART))
    if not name: return Image.new('RGB', (W, H), (4, 2, 4))
    if name == 'schluss':
        if letzt is None: letzt = roh_bild(PLAN[j - 1], round(PLAN[j - 1][1] * B * FPS) - 1)
        im = schluss(u, dauer); a = np.asarray(im).astype(np.float32) / 255
    else:
        im = roh_bild(PLAN[j], n - a0); letzt = im if j == len(PLAN) - 2 else letzt; k = max(0, 1 - (s % 1) / .35) ** 2 if heiss else 0; z = 1 + .016 * k + (.05 * max(0, 1 - (n - a0) / 5) ** 2 if heiss else 0)
        if z > 1.001: im = im.resize((int(W * z), int(H * z)), Image.BILINEAR); im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
        a = farbe(np.asarray(im), s, HELL.get(name, 1))
    blitz = max(0, 1 - (n - a0) / 4) * (.55 if heiss else 0) if name != 'schluss' else max(0, 1 - (n - a0) / 7); a = a + (1 - a) * blitz * np.array([1, .93, .82], np.float32)
    if n < 20 and art == 'trailer': a = a * (n / 20)
    if n > N - 16: a = a * max(0, (N - n) / 16)
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    if txt: im = titel(im, txt, u, dauer, heiss)
    if art == 'trailer' and name not in ('schluss',) and s < 32 or 104 <= s < 128 and art == 'trailer': d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 66], fill=(0, 0, 0)); d.rectangle([0, H - 66, W, H], fill=(0, 0, 0))
    return im
def roh_bild(p, i):
    n = round(p[2] * B * FPS) + i; f = ordner / f'{p[0]}_{n:04d}.jpg'
    if not f.exists():
        l = sorted(ordner.glob(p[0] + '_*.jpg'))
        if not l: return Image.new('RGB', (W, H), (60, 20, 60))
        f = min(l, key=lambda q: abs(int(q.stem[-4:]) - n)); FEHLT.add(p[0])
    return Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS)
FEHLT = set(); HELL = {'magmor': 1.6}  # Aufhellung je Einstellung
if probe.startswith('bild='):
    l, z = probe[5:].split(':'); L = [round(float(x) * B * FPS) for x in l.split(',')]; k = 5 if not hk else 8; w = 384 if not hk else 236; h = w * H // W; o = Image.new('RGB', (k * (w + 4), math.ceil(len(L) / k) * (h + 4)))
    for i, n in enumerate(L): o.paste(bild(n).resize((w, h), Image.LANCZOS), (i % k * (w + 4), i // k * (h + 4)))
    o.save(z, quality=90); print('ersetzt:', FEHLT); sys.exit()
teil = [int(x) for x in probe[5:].split('/')] if probe.startswith('teil=') else [0, 1]; von, bis = N * teil[0] // teil[1], N * (teil[0] + 1) // teil[1]
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', ziel], stdin=subprocess.PIPE)
for n in range(von, bis): ff.stdin.write(bild(n).tobytes())
ff.stdin.close(); ff.wait(); print(ziel, bis - von, 'Bilder', 'ersetzt:', FEHLT)
