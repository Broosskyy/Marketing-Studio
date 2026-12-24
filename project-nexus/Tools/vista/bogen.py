"""Three contact sheets from the finished pictures: all universes, all openings, joint scenes in the visual languages side by side. Usage: python bogen.py"""
import os
from PIL import Image, ImageDraw, ImageFont
from inhalt import EINSTIEGE, WELTEN
from universen import UNIVERSEN, PAARE, SZENEN
DOCS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')+'/Docs/OverhaulV2/'; PAPER, INK, SOFT = '#f4f0e8', '#22262c', '#6b6f76'
def font(n, bold=False): return ImageFont.truetype(('segoeui.ttf', 'segoeuib.ttf')[bold], n)
def path(n): return next((p for p in (DOCS+f'{d}/{n}.jpg' for d in ('welten', 'einstiege')) if os.path.exists(p)), None)
def fit(text, f, w):
    while f.getlength(text) > w and len(text) > 4: text = text[:-2].rstrip(' ,.;:')+'…'
    return text
def wrap(text, f, w):
    a = text.split(); one = ''
    while a and f.getlength((one+' '+a[0]).strip()) <= w: one = (one+' '+a.pop(0)).strip()
    return [one, fit(' '.join(a), f, w)] if one and a else [fit(text, f, w)]
def cover(im, w, h): k = max(w/im.width, h/im.height); im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS); a, b = (im.width-w)//2, (im.height-h)//2; return im.crop((a, b, a+w, b+h))
def sheet(out, title, groups, w, ratio=.5, gap=18, quality=84):
    """groups: (heading, columns, [(picture, bold line, soft line)])"""
    W = max(c*(w+gap)+gap for _, c, _ in groups); H = 92; plan = []
    for head, c, items in groups:
        if head: plan.append(('head', head, gap, H)); H += 54
        cw = (W-gap)//c-gap; ch = round(cw*ratio)
        for k, it in enumerate(items): plan.append(('pic', it, gap+(k % c)*(cw+gap), H+(k//c)*(ch+66), cw, ch))
        H += -(-len(items)//c)*(ch+66)+10
    S = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(S); d.text((gap, 22), title, INK, font(38, True)); gone = []
    for p in plan:
        if p[0] == 'head': d.text((p[2], p[3]+4), p[1], INK, font(27, True)); continue
        _, (n, a, b), x, y, cw, ch = p; f = path(n)
        if f: S.paste(cover(Image.open(f).convert('RGB'), cw, ch), (x, y))
        else: gone.append(n); d.rectangle((x, y, x+cw, y+ch), '#d9d3c6')
        small = cw < 420; F = font(17 if small else 21, True); t = wrap(a, F, cw-4) if small else [fit(a, F, cw-4)]
        for k, l in enumerate(t): d.text((x+2, y+ch+3+21*k), l, INK, F)
        if small: b == 'echtes Spielbild' and (d.rectangle((x+6, y+6, x+20+F.getlength(b), y+34), '#22262c'), d.text((x+13, y+8), b, '#ffffff', F))
        else: d.text((x+2, y+ch+31), fit(b, font(18), cw-4), SOFT, font(18))
    while True:   # at most 800 KB, so that it opens quickly on a phone
        S.save(DOCS+out, quality=quality, optimize=True, progressive=True)
        if os.path.getsize(DOCS+out) <= 790*1024 or quality < 50: break
        quality -= 3
    print(out, S.size, os.path.getsize(DOCS+out)//1024, 'KB', 'missing: '+', '.join(gone) if gone else '')
if __name__ == '__main__':
    sheet('welten/bogen_universen.jpg', 'Entwürfe: alle Welten auf einen Blick', [('Zwölf weitere Universen', 3, [(u['id'], f"{u['nr']}. {u['name']}", u['art']) for u in UNIVERSEN]), ('Zwölf Regionen, Weitblick', 4, [(w['id']+'_weit', f"{w['nr']}. {w['name']}", w['welt']) for w in WELTEN]), ('Gemeinsame Szenen', 5, [(z['id'], z['name'], z['licht']) for z in SZENEN])], 400)
    sheet('einstiege/bogen_einstiege.jpg', 'Entwürfe: sechs Einstiege, je eine Bilderfolge (heutige Spielbilder tragen eine Aufschrift)', [(f"{k}. {e['name']}: {e['art']}", 6, [(f, f'{i}. {c}', dict(konzept='Entwurf', spiel='echtes Spielbild')[a]) for i, (f, a, c) in enumerate(e['bilder'], 1)]) for k, e in enumerate(EINSTIEGE, 1)], 380, .5625)
    N = {z['id']: z['name'] for z in SZENEN}
    sheet('welten/bogen_bildsprachen.jpg', 'Entwürfe: gleiche Kamera, gleiche Figuren, gleiches Licht: Bildsprachen im Vergleich', [('Links A Werkstück, rechts B Gemalt', 2, [x for z in [dict(a='s_markt', b='s_markt_b', name=N['s_markt'], licht='Nachmittag')]+PAARE for x in ((z['a'], z['name']+' · A Werkstück', z['licht']), (z['b'], z['name']+' · B Gemalt', z['licht']))]), ('Zusätzlich C Fotografisch', 2, [('s_markt_c', N['s_markt']+' · C Fotografisch', 'Nachmittag')])], 940)
