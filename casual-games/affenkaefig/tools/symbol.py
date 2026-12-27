"""App-Symbol: eigener Affenkopf hinter Kaefigstaeben. Aufruf: python3 tools/symbol.py (schreibt godot/symbol/*.png)"""
import re, os
Q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marken.py')).read()
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marken.py'); exec(Q[:Q.index('def plakat(n)')])  # nur die Zeichenhelfer
Z = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'godot', 'symbol'); os.makedirs(Z, exist_ok=True); N = 1296
def hinten():
    im = verlauf(N // 4, N // 4, (222, 32, 38), (66, 6, 14)).resize((N, N), Image.BICUBIC); d = ImageDraw.Draw(im, 'RGBA')
    for k in range(24): a = k * math.pi / 12; d.polygon([(N / 2, N / 2)] + [(N / 2 + N * math.cos(a + s), N / 2 + N * math.sin(a + s)) for s in (0, math.pi / 24)], (255, 184, 10, 46))
    return im
def vorn(r):
    im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); affe(d, N / 2, N * .5, r, '#5a3420', '#d09a70')
    for s in (-1, 0, 1): x = N / 2 + s * r * .62; d.rounded_rectangle((x - r * .055, N * .5 - r * 1.36, x + r * .055, N * .5 + r * 1.36), r * .05, (255, 184, 10, 255))
    for y in (-1.36, 1.24): d.rounded_rectangle((N / 2 - r * .95, N * .5 + r * y, N / 2 + r * .95, N * .5 + r * (y + .12)), r * .05, (255, 184, 10, 255))
    affe_maske = Image.new('L', (N, N)); m = ImageDraw.Draw(affe_maske); m.rectangle((N / 2 - r * .8, N * .5 - r * .3, N / 2 + r * .8, N * .5 + r * .8), 255)
    kopf = Image.new('RGBA', (N, N)); affe(ImageDraw.Draw(kopf), N / 2, N * .5, r, '#5a3420', '#d09a70'); im.paste(kopf, (0, 0), Image.composite(affe_maske, Image.new('L', (N, N)), kopf.getchannel('A')))  # Gesicht drueckt sich durch die Staebe
    return im
h, v = hinten(), vorn(N * .2)
h.resize((432, 432), Image.LANCZOS).save(Z + '/hinten.png'); v.resize((432, 432), Image.LANCZOS).save(Z + '/vorn.png')
g = h.convert('RGBA'); g.alpha_composite(vorn(N * .29)); m = Image.new('L', (N, N)); ImageDraw.Draw(m).rounded_rectangle((0, 0, N - 1, N - 1), N * .2, 255); g.putalpha(m); g.resize((512, 512), Image.LANCZOS).save(Z + '/icon.png')
