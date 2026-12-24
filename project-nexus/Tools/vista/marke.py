"""Writes the word 'Entwurf' into the corner of every concept picture, once. Real pictures of the game stay as they are. Usage: py -3.14 marke.py
A picture that has its mark carries the JPEG comment 'Entwurf', pruefen.py looks for it. Contact sheets say it in their title."""
import glob, os
from PIL import Image, ImageDraw, ImageFont
from inhalt import EINSTIEGE
DOCS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')+'/Docs/OverhaulV2/'; WORD = 'Entwurf'
GAME = {f for e in EINSTIEGE for f, a, _ in e['bilder'] if a == 'spiel'}
def concepts(): return [p.replace('\\', '/') for d in ('welten', 'einstiege') for p in sorted(glob.glob(DOCS+d+'/*.jpg')) if not os.path.basename(p).startswith('bogen_') and os.path.basename(p)[:-4] not in GAME]
def marked(p):
    with Image.open(p) as im: return im.info.get('comment', b'') == WORD.encode()
def stamp(p):
    im = Image.open(p).convert('RGB'); s = max(15, round(im.width/80)); f = ImageFont.truetype('segoeuib.ttf', s); w, m = f.getlength(WORD), round(s*.7); x, y = im.width-m-w-s, im.height-m-round(s*1.6)
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((x, y, im.width-m, im.height-m), s*.3, (20, 23, 28, 165)); d.text((x+s*.5, y+s*.8), WORD, (255, 255, 255, 235), f, anchor='lm')
    Image.alpha_composite(im.convert('RGBA'), o).convert('RGB').save(p, quality=88, optimize=True, progressive=True, comment=WORD.encode())
if __name__ == '__main__':
    ps = [p for p in concepts() if not marked(p)]; [stamp(p) for p in ps]; print(len(ps), 'marked,', len(concepts()), 'concept pictures')
