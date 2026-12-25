"""Draws the table of the test part "grips" as a picture: weapons and bodies down, motions across, every cell green, amber or red with the value that decides.
  py -3 Tools/grip_matrix.py Unity/Shots/grips/grips.csv out.png ["Title"]
Amber: at most a quarter over the limit. Grey: the weapon is meant to ride on the body in this motion."""
import csv, sys
from PIL import Image, ImageDraw, ImageFont

COLS = [('weapon turned in the hand deg', 8, 'Schräg', '°'), ('right palm mm', 15, 'Hand r.', ''), ('left palm mm', 20, 'Hand l.', ''), ('butt to pocket mm', 25, 'Schaft', ''), ('right wrist deg', 35, 'Gelenk r.', '°'),
        ('left wrist deg', 35, 'Gelenk l.', '°'), ('muzzle off target deg', 1, 'Lauf', '°'), ('deepest in the body mm', 10, 'Tiefe', ''),
        ('hand off its arm mm', 1, 'Arm', ''), ('wrist wrung deg', 60, 'Drehung', '°')]
NAMES = dict(ready='bereit', walk='gehen', run='laufen', sprint='sprinten', crouch='ducken', jump='springen', dodge='ausweichen', aim='zielen', aim_up='hoch', aim_down='tief', aim_side='seitwärts', shot='Schuss',
             reload_10='Laden 10', reload_20='Laden 20', reload_35='Laden 35', reload_50='Laden 50', reload_60='Laden 60', reload_78='Laden 78', hover='schweben', hover_aim='schw. zielen', fly='fliegen', look_a='ansehen 1', look_b='ansehen 2', change='verwandeln')


def font(size, bold=False):
    for f in (('segoeuib.ttf', 'arialbd.ttf') if bold else ('segoeui.ttf', 'arial.ttf')):
        try: return ImageFont.truetype('C:/Windows/Fonts/'+f, size)
        except OSError: pass
    return ImageFont.load_default()


def worst(r):
    """The value nearest to or furthest over its limit: (share of the limit, label)."""
    best = (0, '')
    for key, most, label, unit in COLS:
        v = r.get(key, '')
        if key == 'muzzle off target deg' and r['pose'] == 'shot': continue
        try: v = float(v)
        except ValueError: continue
        if v/most > best[0]: best = (v/most, f'{label} {v:.1f}{unit}' if most < 5 else f'{label} {v:.0f}{unit}')
    return best


def main(src, out, title='Waffen, Körper, Bewegungen'):
    rows = list(csv.DictReader(open(src, encoding='utf-8-sig'), delimiter=';')); motions = list(dict.fromkeys(r['pose'] for r in rows)); lines = list(dict.fromkeys((r['weapon'], r['body']) for r in rows)); lines.sort(key=lambda l: (list(dict.fromkeys(r['weapon'] for r in rows)).index(l[0]),))
    cell = {(r['weapon'], r['body'], r['pose']): r for r in rows}; W, H, L, T = 92, 34, 190, 96
    im = Image.new('RGB', (L+W*len(motions)+16, T+H*len(lines)+56), '#f7f6f3'); d = ImageDraw.Draw(im); d.text((14, 12), title, font=font(24, True), fill='#1d2430')
    good = bad = 0
    for x, m in enumerate(motions): d.text((L+x*W+W/2, T-14), NAMES.get(m, m), font=font(13, True), fill='#394150', anchor='mm')
    for y, (w, b) in enumerate(lines):
        yy = T+y*H; d.text((14, yy+H/2), w.replace('_', ' '), font=font(14, True), fill='#1d2430', anchor='lm'); d.text((L-10, yy+H/2), b, font=font(13), fill='#5b6472', anchor='rm')
        for x, m in enumerate(motions):
            r = cell.get((w, b, m)); box = (L+x*W+1, yy+1, L+x*W+W-2, yy+H-2)
            if not r: continue
            k, text = worst(r); ok = r['verdict'] == 'ok'; good += ok; bad += not ok
            if r['weapon turned in the hand deg'] == 'carried': fill, ink, text = ('#dfe3e8', '#4a5361', 'am Körper') if ok else ('#d1495b', '#ffffff', 'fehlt')
            elif ok: fill, ink = '#cfe8d5', '#1f5132'
            elif k <= 1.25: fill, ink = '#f5dfa6', '#694a00'
            else: fill, ink = '#d1495b', '#ffffff'
            d.rectangle(box, fill=fill); d.text((L+x*W+W/2, yy+H/2), text, font=font(12), fill=ink, anchor='mm')
    d.text((14, im.height-32), f'{good} von {good+bad} Feldern im Ziel. Jedes Feld nennt den Wert, der seiner Grenze am nächsten kommt: Schräg 8°, Hand r. 15 mm, Hand l. 20 mm, Schaft 25 mm, Gelenk 35°, Lauf 1°, Tiefe im Körper 10 mm, Hand vom Arm 1 mm, Drehung im Gelenk 60°.', font=font(14), fill='#394150')
    im.save(out); print(good, 'of', good+bad, 'in the target,', out)


main(*sys.argv[1:])
