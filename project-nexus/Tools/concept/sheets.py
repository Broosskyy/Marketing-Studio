"""Everything the owner sees, made from the finished pictures: python sheets.py [bilder familien umrisse aehnlich groessen piloten streifen tabelle seite]   (no argument: all)
Source: .pipeline/figs/final_*.png and .npz (outline, scale). Target: Docs/OverhaulV2/figuren."""
import html, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import re
import card, katalog as K, neu as N
W_ = card.WORK; OUT = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../Docs/OverhaulV2/figuren'); os.makedirs(OUT, exist_ok=True)
BG = (226, 225, 222); INK = (28, 28, 30); SOFT = (96, 95, 92); IDS = [i for i in K.K]; NEU = [*N.K]; ALL = N.IDS
UNIT = {}      # metres that one metre of the model stands for, read from the sources: giants and tiny ones
for q in 'jlm':
    for part in re.split(r"@figure\('", open(f'{os.path.dirname(os.path.abspath(__file__))}/fig_{q}.py', encoding='utf8').read())[1:]: u = re.search(r'unit=([\d.]+)', part); UNIT[part[:2]] = float(u[1]) if u else 1.
def font(s, b=False): return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'), s)
def slug(i): t = f'{i}_{N.name(i)}'.lower(); return i+t[len(i):].translate(str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss', ' ': '-'}))
def src(i, tag=''): p = f'{W_}/final_{i}{tag}.png'; return p if os.path.exists(p) else f'{W_}/proof_{i}{tag}.png'
def clean(im, lim=9):
    """Single light dots are leftover noise of the light calculation: a point brighter than almost everything around it takes the middle colour of its neighbours. Glints, stars and lamps are larger and stay."""
    from scipy.ndimage import median_filter, rank_filter
    a = np.asarray(im.convert('RGB')).astype(np.float32); l = a@np.float32([.3, .59, .11]); ring = np.ones((5, 5), bool); ring[1:4, 1:4] = False; m = (l > rank_filter(l, -3, size=3)+lim) & (l > rank_filter(l, -3, footprint=ring)+lim); med = np.stack([median_filter(a[..., k], size=5) for k in range(3)], -1)
    return Image.fromarray(np.where(m[..., None], med, a).round().astype(np.uint8))
PICS = {}
def pic(i, tag=''):
    p = src(i, tag); k = (p, os.path.getmtime(p))
    if k not in PICS: PICS[k] = clean(Image.open(p))
    return PICS[k].copy()
def mask(i):
    """Outline of the figure alone and metres per pixel."""
    p = next(q for q in (f'{W_}/final_{i}.npz', f'{W_}/quick_{i}.npz', f'{W_}/proof_{i}.npz') if os.path.exists(q)); z = np.load(p); a = z['a']/255.; return a, float(z['frame'])/a.shape[0]*UNIT.get(i, 1.)
def save(im, name, q=84): im.save(f'{OUT}/{name}', quality=q, optimize=True, **({'progressive': True} if name.endswith('jpg') else {})); print(name, im.size, os.path.getsize(f'{OUT}/{name}')//1024, 'kB', flush=True)
def wrap(d, t, f, w):
    o = ['']
    for x in t.split():
        if d.textlength((o[-1]+' '+x).strip(), font=f) > w: o.append(x)
        else: o[-1] = (o[-1]+' '+x).strip()
    return o
def fam(i): return N.FAMS[i[0]]

def bilder():
    for i in ALL:
        if not os.path.exists(src(i)): print('no picture', i); continue
        a = pic(i); w, h = a.size; k = w/1200; b = Image.new('RGB', (w, h+int(96*k)), (244, 243, 240)); b.paste(a, (0, 0)); d = ImageDraw.Draw(b); d.rectangle((0, h, w, h+int(5*k)), fill=fam(i)[1]); f1, f2 = font(int(44*k), True), font(int(27*k)); d.text((36*k, h+22*k), f'{i}  {N.name(i)}', INK, f1); t = f'{fam(i)[0]}   ·   graue Person: 1,80 m'; d.text((w-36*k-d.textlength(t, font=f2), h+36*k), t, SOFT, f2); save(b, slug(i)+'.jpg', 83)

def familien():
    for q, (name, col) in N.FAMS.items():
        ids = [i for i in ALL if i[0] == q and os.path.exists(src(i))]; n = 5 if len(ids) in (9, 10) else 4 if len(ids) in (7, 8) else 3; cw, ch, th, top, g = 470, 588, 128, 120, 18; rows = (len(ids)+n-1)//n; S = Image.new('RGB', (n*(cw+g)+g, top+rows*(ch+th+g)+g), (244, 243, 240)); d = ImageDraw.Draw(S); d.rectangle((0, 0, 14, S.height), fill=col); d.text((g+14, 26), f'{q}  {name}', INK, font(52, True)); t = 'Konzeptbilder zur Auswahl, nichts davon ist gebaut'; d.text((S.width-g-d.textlength(t, font=font(24)), 52), t, SOFT, font(24))
        for k, i in enumerate(ids):
            x, y = g+k % n*(cw+g), top+k//n*(ch+th+g); S.paste(pic(i).resize((cw, ch), Image.LANCZOS), (x, y)); d.text((x+4, y+ch+6), f'{i}  {N.name(i)}', INK, font(29, True))
            for j, l in enumerate(wrap(d, N.line(i), font(23), cw-8)[:3]): d.text((x+4, y+ch+46+28*j), l, SOFT, font(23))
        save(S, f'familie_{q}.jpg', 84)

def crop(i):
    a, s = mask(i); m = a > .35; from scipy.ndimage import label
    lab, c = label(m); n = np.bincount(lab.ravel()); keep = np.isin(lab, [j for j in range(1, c+1) if n[j] > max(12, .0004*m.sum())]); a = a*keep; ys, xs = np.nonzero(keep); return a[ys.min():ys.max()+1, xs.min():xs.max()+1], s
def umrisse():
    PX = 118; g = 40; rows = []; man = Image.open(f'{W_}/man_mask.png') if os.path.exists(f'{W_}/man_mask.png') else None
    def sil(i, col=(18, 18, 20)): a, s = crop(i); w, h = max(1, round(a.shape[1]*s*PX)), max(1, round(a.shape[0]*s*PX)); return Image.fromarray((np.clip(a*1.15, 0, 1)*255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    big = sil('E8'); W = 3020; Y = 130; S = Image.new('RGB', (W+big.width+120, 5000), (238, 237, 234)); d = ImageDraw.Draw(S); d.text((40, 26), 'Alle 56 Umrisse im gleichen Maßstab', INK, font(56, True))
    for q in K.FAM:
        ims = [(i, sil(i)) for i in IDS if i[0] == q and i != 'E8']; lines = [[]]; x = 40
        for i, m in ims:
            w = max(m.width, 150)
            if x+w > W and lines[-1]: lines.append([]); x = 40
            lines[-1].append((i, m, w)); x += w+g
        for L in lines:
            h = max(m.height for _, m, _ in L); x = 40; free = (W-40-sum(w for *_, w in L)-40)/max(1, len(L)); sp = min(free, 90); base = Y+h
            for i, m, w in L: S.paste((18, 18, 20), (int(x+(w-m.width)/2), base-m.height), m); t = f'{i} {K.K[i][0]}'; d.text((x+(w-d.textlength(t, font=font(21)))/2, base+10), t, SOFT, font(21)); x += w+sp
            d.line((40, base+2, W-20, base+2), fill=(190, 188, 184), width=2); Y = base+62
    H = Y+20; x = W+40; base = H-80; S.paste((18, 18, 20), (x, base-big.height), big); d.text((x, base+10), 'E8 Wandernder Leuchtturm', SOFT, font(21)); m18 = int(1.8*PX)
    for k in range(0, 10): y = base-int(k*PX); d.line((x-24, y, x-10, y), fill=(120, 118, 114), width=2); d.text((x-52, y-14), str(k), SOFT, font(19)) if k % 3 == 0 else None
    d.text((x-60, base-int(9.6*PX)-24), 'Meter', SOFT, font(21)); save(S.crop((0, 0, S.width, H)), 'umrisse_alle.png')
def norm(i, n_=112):
    N = n_; a, s = crop(i); k = N/max(a.shape); im = Image.fromarray((a*255).astype(np.uint8)).resize((max(1, round(a.shape[1]*k)), max(1, round(a.shape[0]*k))), Image.BOX); b = np.zeros((N+40, N*2)); q = np.asarray(im)/255.; cx = int((q.sum(0)*np.arange(q.shape[1])).sum()/q.sum()); x0 = np.clip(N-cx, 0, N*2-q.shape[1]); b[N+20-q.shape[0]:N+20, x0:x0+q.shape[1]] = q; return b > .5
def aehnlich():
    """Overlap of two outlines brought to the same size (1 = the same). Best of both mirror positions and small shifts."""
    have = [i for i in ALL if any(os.path.exists(f'{W_}/{t}_{i}.npz') for t in ('final', 'quick', 'proof'))]; M = {i: norm(i) for i in have}; o = {}
    def iou(a, b): return max((a & c).sum()/max(1, (a | c).sum()) for m in (b, b[:, ::-1]) for dx in range(-12, 13, 4) for c in [np.roll(m, dx, 1)])
    for i in have: o[i] = sorted(((round(float(iou(M[i], M[j])), 2), j) for j in have if j != i), reverse=True)[:3]
    json.dump(o, open(f'{W_}/aehnlich.json', 'w')); print(sorted(((v[0][0], i, v[0][1]) for i, v in o.items()), reverse=True)[:16]); return o
def aehn(): p = f'{W_}/aehnlich.json'; return json.load(open(p)) if os.path.exists(p) else aehnlich()

def groessen():
    """Cut-outs of all sizes on one ground line, with a scale in metres."""
    pick = ['E9', 'E3', 'E10', 'E4', 'E7', 'F6', 'A5', 'C3', 'A1', 'G1', 'D6', 'C2', 'A2', 'B1', 'E5', 'D3', 'B4', 'E1', 'E8']; PX = 190; g = 34; o = []
    for i in pick:
        a, s = mask(i); p = np.asarray(pic(i)); ys, xs = np.nonzero(a > .35); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; h = max(crop(i)[0].shape[0]*s, .05); k = s*PX; sz = (max(1, round((x1-x0)*k)), max(1, round((y1-y0)*k))); o.append((i, Image.fromarray(p[y0:y1, x0:x1]).resize(sz, Image.LANCZOS), Image.fromarray((np.clip(a[y0:y1, x0:x1]*1.1, 0, 1)*255).astype(np.uint8)).resize(sz, Image.LANCZOS), h))
    W = sum(max(x[1].width, 120)+g for x in o)+160; H = int(11.4*PX)+150; S = Image.new('RGB', (W, H), (238, 237, 234)); d = ImageDraw.Draw(S); base = H-100
    for k in range(0, 12): y = base-k*PX; d.line((90, y, W, y), fill=(214, 212, 208) if k else (150, 148, 144), width=2); d.text((26, y-20), f'{k} m', SOFT, font(28))
    x = 120; d.text((120, 40), 'Größenvergleich, von Fingerhut (40 cm) bis Leuchtturm (mit Blitzableiter gut 10 m)', INK, font(64, True)); y = base-int(1.8*PX); d.line((90, y, W, y), fill=(196, 92, 60), width=2); d.text((120, y-40), 'Mensch 1,80 m', (170, 76, 48), font(27))
    for i, im, m, h in o: w = max(im.width, 120); S.paste(im, (int(x+(w-im.width)/2), base-im.height), m); t = f'{i}'; d.text((x+(w-d.textlength(t, font=font(30, True)))/2, base+10), t, INK, font(30, True)); t = f'{h:.1f} m'.replace('.', ','); d.text((x+(w-d.textlength(t, font=font(24)))/2, base+48), t, SOFT, font(24)); x += w+g
    save(S.resize((int(W*.8), int(H*.8)), Image.LANCZOS), 'groessenvergleich.jpg', 82)

def neue():
    """The new outlines, every one brought to the same size: here the shape counts, the size stands beside it."""
    n = 8; c = 330; g = 26; top = 120; ids = [i for i in NEU if os.path.exists(src(i))]; rows = -(-len(ids)//n); S = Image.new('RGB', (n*(c+g)+g, top+rows*(c+92)+10), (238, 237, 234)); d = ImageDraw.Draw(S); d.text((g, 26), f'Die {len(ids)} neuen Umrisse, alle auf gleiche Größe gebracht', INK, font(50, True))
    for k, i in enumerate(ids):
        a, s = crop(i); z = c/max(a.shape); m = Image.fromarray((np.clip(a*1.15, 0, 1)*255).astype(np.uint8)).resize((max(1, round(a.shape[1]*z)), max(1, round(a.shape[0]*z))), Image.LANCZOS); x, y = g+k % n*(c+g), top+k//n*(c+92); S.paste((18, 18, 20), (x+(c-m.width)//2, y+c-m.height), m); t = f'{i} {N.name(i)}'; d.text((x+(c-d.textlength(t, font=font(25, True)))/2, y+c+8), t, INK, font(25, True)); t = f'{N.K[i][1]:g} m'.replace('.', ','); d.text((x+(c-d.textlength(t, font=font(22)))/2, y+c+40), t, SOFT, font(22))
    save(S, 'umrisse_neu.png')
def tafel():
    """0.25 m to 60 m on three linked scales: the frame in one scale is the whole picture of the scale before."""
    T = [('Bis 1,2 m', 1.2, .2, ['L2', 'J6', 'E9']), ('Bis 5 m', 5., 1, ['H6', 'N3', 'J3', 'A1', 'J2', 'L6', 'K2', 'E1', 'L4']), ('Bis 62 m', 62., 10, ['M1', 'L5', 'M3', 'M2', 'L3'])]; H = 760; W = 4100; top = 130; lab = 96; S = Image.new('RGB', (W, top+len(T)*(H+lab+70)), (238, 237, 234)); d = ImageDraw.Draw(S); d.text((50, 26), 'Von 25 Zentimetern bis 60 Metern: drei Maßstäbe, jedes Mal derselbe Mensch', INK, font(56, True))
    for r, (t, top_m, step, ids) in enumerate(T):
        y0 = top+r*(H+lab+70); base = y0+H; px = H/top_m
        for k in range(int(top_m/step)+1): y = base-k*step*px; d.line((130, y, W-40, y), fill=(150, 148, 144) if not k else (218, 216, 212), width=2); d.text((40, y-18), f'{k*step:g} m'.replace('.', ','), SOFT, font(26))
        o = []
        for i in ids:
            if not os.path.exists(src(i)): print('no picture', i); continue
            a, s = mask(i); p = np.asarray(pic(i)); m = a > .35; ys, xs = np.nonzero(m); y1, y2, x1, x2 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; k = s*px*a.shape[0]/p.shape[0]; q = p.shape[0]/a.shape[0]; b = [int(v*q) for v in (x1, y1, x2, y2)]; sz = (max(1, round((x2-x1)*s*px)), max(1, round((y2-y1)*s*px))); o.append((i, Image.fromarray(p).crop(b).resize(sz, Image.LANCZOS), Image.fromarray((np.clip(a[y1:y2, x1:x2]*1.1, 0, 1)*255).astype(np.uint8)).resize(sz, Image.LANCZOS)))
        mh = max(2, round(1.8*px)); mi = person(px)[1]; mh = mi.height; vis = mi if mh <= H else mi.crop((0, mh-H, mi.width, mh)); need = sum(max(x[1].width, 150) for x in o)+vis.width; free = max(14, (W-200-need)/(len(o)+1)); x = 150+free*.3; S.paste((128, 127, 124), (int(x), base-vis.height), vis); tx = 'Mensch 1,80 m'+(' (nur die Beine)' if mh > H else ''); d.text((x, base+10), tx, (120, 118, 114), font(25, True)); x += max(vis.width, d.textlength(tx, font=font(25, True)))+free*.8
        for i, im, m in o: w = max(im.width, 150); S.paste(im, (int(x+(w-im.width)/2), base-im.height), m); s1 = f'{i} {N.name(i)}'; d.text((x+(w-d.textlength(s1, font=font(25, True)))/2, base+10), s1, INK, font(25, True)); x += w+free*.8
        d.text((W-60-d.textlength(t, font=font(34, True)), y0+8), t, INK, font(34, True))
    save(S, 'groessentafel.jpg', 84)

def widen(a, P):
    """The picture with more background around it (left, top, right, bottom): the smoothed edge goes on."""
    from scipy.ndimage import gaussian_filter1d as g
    e = lambda q: g(q.astype(float).mean(0), 14, axis=0, mode='nearest'); a = a.astype(float); L, T, R, B = P
    a = np.concatenate([np.repeat(e(a[:, :5].transpose(1, 0, 2))[:, None], L, 1), a, np.repeat(e(a[:, -5:].transpose(1, 0, 2))[:, None], R, 1)], 1); a = np.concatenate([np.repeat(e(a[:5])[None], T, 0), a, np.repeat(e(a[-5:])[None], B, 0)], 0); return a.clip(0, 255).astype(np.uint8)
def samescale(im, z, F, ground):
    """The picture cut or widened to F metres of height, the figure standing on the given ground line (part of the height)."""
    w, h = im.size; r = F/float(z['frame']); B = z['a'] > 90; k = w/B.shape[1]; b = np.nonzero(B.sum(0) > .06*B.shape[0])[0]*k; cx = (B.sum(0)*np.arange(B.shape[1])).sum()/B.sum()*k
    if abs(r-1) < .02: return im
    x0 = cx-r*w/2 if r < 1 else (w-r*w)/2; y0 = np.nonzero(B.any(1))[0].max()/B.shape[0]*h-ground*r*h
    if r < 1: x0 = min(max(x0, b.max()+.03*r*w-r*w), b.min()-.03*r*w); x0 = min(max(x0, 0), w-r*w); y0 = min(max(y0, 0), h-r*h)      # a thin trail may be cut, the body not
    P = [max(0, int(np.ceil(q)))+1 for q in (-x0, -y0, x0+r*w-w, y0+r*h-h)]; return Image.fromarray(widen(np.asarray(im), P)).resize((w, h), Image.LANCZOS, box=(x0+P[0], y0+P[1], x0+P[0]+r*w, y0+P[1]+r*h))
def threeviews(i, A):
    """Main picture, side and back in one scale: that of the main picture, or the wider one of the views when a body would not fit."""
    Z = [np.load(f'{W_}/final_{i}.npz')]+[np.load(p[:-3]+'npz') for p in A]; fr = [float(z['frame']) for z in Z]; F = fr[0]
    for z, f in zip(Z[1:], fr[1:]): b = np.nonzero((z['a'] > 90).sum(0) > .01*z['a'].shape[0])[0] if i != 'J2' else np.nonzero((z['a'] > 90).sum(0) > .06*z['a'].shape[0])[0]; F = max(F, min(f, f*(np.ptp(b)/z['a'].shape[1]+.05)))      # J2 draws a trail of slime
    ims = [clean(Image.open(p)) for p in A]; w, h = ims[0].size; ims.insert(0, pic(i).resize((w, h), Image.LANCZOS)); ground = np.nonzero((Z[0]['a'] > 90).any(1))[0].max()/Z[0]['a'].shape[0]; print(i, 'metres high', [round(f, 2) for f in fr], '->', round(F, 2)); return [samescale(m, z, F, ground) for m, z in zip(ims, Z)]
def piloten():
    """Every pilot on one sheet: the main picture, then from the side and from behind."""
    for i in N.P:
        A = [p for p in (f'{W_}/pilot_{i}_{k}.png' for k in range(2)) if os.path.exists(p)]
        if len(A) < 2: print(i, 'no views'); continue
        ims = threeviews(i, A); w, h = ims[0].size; S = Image.new('RGB', (w*len(ims)+10*(len(ims)-1), h+86), (244, 243, 240)); d = ImageDraw.Draw(S); [S.paste(m, (k*(w+10), 0)) for k, m in enumerate(ims)]; d.rectangle((0, h, S.width, h+5), fill=fam(i)[1]); d.text((28, h+18), f'{i}  {N.name(i)}', INK, font(40, True)); t = 'Hauptbild, dann von der Seite und von hinten, gleicher Maßstab'; d.text((S.width-28-d.textlength(t, font=font(26)), h+32), t, SOFT, font(26)); save(S, f'pilot_{i}_ansichten.jpg', 83)
def streifen():
    import make, strip
    for i in N.P:
        T = strip.titles(i); A = [(f'{W_}/final_strip_{i}_{k}.png', t) for k, t in enumerate(T)]; A = [(p if os.path.exists(p) else p.replace('final_', 'proof_'), t) for p, t in A]
        if not all(os.path.exists(p) for p, _ in A): print(i, 'strip not complete'); continue
        ims = [clean(Image.open(p)) for p, _ in A]; w = 620; h = round(ims[0].height*w/ims[0].width); ims = [m.resize((w, h), Image.LANCZOS) for m in ims]; g = 8; S = Image.new('RGB', ((w+g)*len(ims)-g, h+182), (244, 243, 240)); d = ImageDraw.Draw(S); d.text((20, 16), f'{i}  {strip.S[i][1]}', INK, font(38, True)); d.rectangle((0, 0, 8, 76), fill=fam(i)[1])
        for k, (m, (_, t)) in enumerate(zip(ims, A)):
            x = k*(w+g); S.paste(m, (x, 80)); d.ellipse((x+14, 80+h+14, x+54, 80+h+54), fill=fam(i)[1]); d.text((x+34-d.textlength(str(k+1), font=font(26, True))/2, 80+h+17), str(k+1), (255, 255, 255), font(26, True)); [d.text((x+66, 80+h+12+32*j), l, INK, font(25)) for j, l in enumerate(wrap(d, t, font(25), w-76)[:3])]
        save(S, f'pilot_{i}_verwandlung.jpg', 83)

KONTAKT = [('Neue Wesen, Teil 1', ['H', 'J', 'K'], 6), ('Neue Wesen, Teil 2', ['L', 'MP', 'N'], 6), ('Die ersten 56, Teil 1', ['A', 'B', 'C'], 10), ('Die ersten 56, Teil 2', ['D', 'E', 'F', 'G'], 10)]
def kontakt():
    """All 88 on four sheets, one row per family: to judge at a glance."""
    W = 3000
    for z, (t, rows, n) in enumerate(KONTAKT):
        g = 14; cw = (W-g)//n-g; ch = cw*5//4; fs = 34 if n == 6 else 27; hd = 74; lab = fs+26; S = Image.new('RGB', (W, 112+len(rows)*(hd+ch+lab)+16), (244, 243, 240)); d = ImageDraw.Draw(S); d.text((g+4, 22), f'Übersicht {z+1} von 4: {t}', INK, font(54, True)); u = 'graue Person: 1,80 m   ·   * empfohlener Pilot'; d.text((W-g-d.textlength(u, font=font(30)), 42), u, SOFT, font(30)); y = 112
        for r in rows:
            x = g
            for q in r:
                ids = [i for i in ALL if i[0] == q]; w = len(ids)*(cw+g)-g; d.rectangle((x, y+8, x+w, y+13), fill=N.FAMS[q][1]); d.text((x+2, y+20), f'{q}  {N.FAMS[q][0]}', N.FAMS[q][1], font(36, True))
                for i in ids:
                    S.paste(pic(i).resize((cw, ch), Image.LANCZOS), (x, y+hd)); s = f'{i} {N.name(i)}'+(' *' if i in N.P else ''); f = fs
                    while d.textlength(s, font=font(f, True)) > cw-4: f -= 1
                    d.text((x+2, y+hd+ch+4), s, INK, font(f, True)); x += cw+g
            y += hd+ch+lab
        save(S, f'uebersicht_{z+1}.jpg', 84)
CUTS = {}
def cutout(i):
    """The figure alone: (picture, mask, width in metres, height in metres), made once."""
    if i not in CUTS:
        a, s = mask(i); p = pic(i); from scipy.ndimage import label
        lab, c = label(a > .35); n = np.bincount(lab.ravel()); ok = n > max(12, .0004*(a > .35).sum()); ok[0] = False; keep = ok[lab]; ys, xs = np.nonzero(keep); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; q = p.height/a.shape[0]
        CUTS[i] = p.crop([int(v*q) for v in (x0, y0, x1, y1)]), Image.fromarray((np.clip((a*keep)[y0:y1, x0:x1]*1.1, 0, 1)*255).astype(np.uint8)), (x1-x0)*s, (y1-y0)*s
    return CUTS[i]
def cut(i, px): im, m, w, h = cutout(i); sz = (max(1, round(w*px)), max(1, round(h*px))); return im.resize(sz, Image.LANCZOS), m.resize(sz, Image.LANCZOS)
def person(px, col=(128, 127, 124)):
    """The grey person of 1.8 m as (picture, mask), smooth at every size."""
    from scipy.ndimage import gaussian_filter
    a = np.load(f'{W_}/man.npz')['a'].astype(float); a /= a.max(); ys, xs = np.nonzero(a > .35); a = np.pad(a[ys.min():ys.max()+1, xs.min():xs.max()+1], 6); h = max(2, 1.8*px); k = h/(a.shape[0]-12); im = Image.fromarray((gaussian_filter(a, 1.1)*255).astype(np.uint8)).resize((max(1, round(a.shape[1]*k)), max(1, round(a.shape[0]*k))), Image.BICUBIC); e = round(6*k)
    m = np.asarray(im).astype(float)/255.; m = m[e:m.shape[0]-e, e:m.shape[1]-e] if e else m; g = min(max(k*.8, 1.05), 4.); m = Image.fromarray((np.clip((m-.5)*g+.5, 0, 1)*255).astype(np.uint8)); return Image.new('RGB', m.size, col), m
def pilotmass():
    """All pilots at one and the same scale beside a person. One of them is sixty metres long, so the others are shown once more enlarged."""
    W = 3000; big = 'M1'; rest = [i for i in N.P if i != big]; rest = sorted(rest, key=lambda i: cutout(i)[3]); g = 46
    wid = lambda px: .75*px+sum(max(cutout(i)[2]*px, 170) for i in rest)+g*(len(rest)+2); px = 100.
    while wid(px*1.03) < W-150: px *= 1.03
    H2 = int(max(cutout(i)[3] for i in rest)*px)+70; pb = 40.; cb = cut(big, pb); k = min((W*.70)/cb[0].width, 900/cb[0].height); pb *= k; cb = cut(big, pb); H1 = cb[0].height+40; S = Image.new('RGB', (W, 130+H2+130+90+H1+130), (238, 237, 234)); d = ImageDraw.Draw(S)
    d.text((50, 24), 'Die acht empfohlenen Piloten im gleichen Maßstab', INK, font(56, True))
    def ruler(base, h, p, step):
        for m in range(0, int(h/p/step)+1): y = base-m*step*p; d.line((110, y, W-30, y), fill=(150, 148, 144) if not m else (218, 216, 212), width=2); d.text((22, y-18), f'{m*step} m', SOFT, font(27))
    def put(x, base, im, m, t): w = max(im.width, 170 if t else 1); S.paste(im, (int(x+(w-im.width)/2), base-im.height), m); [d.text((x+(w-d.textlength(s, font=font(f, b)))/2, base+10+q), s, c, font(f, b)) for q, (s, f, b, c) in zip((0, 38), t)]; return x+w
    base = 130+H2; ruler(base, H2, px, 1); x = put(130, base, *person(px), [('Mensch', 29, True, INK), ('1,80 m', 25, False, SOFT)])+g
    for i in rest: im, m = cut(i, px); x = put(x, base, im, m, [(f'{i} {N.name(i)}', 29, True, INK), (f'{im.height/px:.1f} m hoch'.replace('.', ',') if im.height/px >= 1 else f'{round(im.height/px*20)*5} cm hoch', 25, False, SOFT)])+g
    y = base+130; d.text((50, y), f'Alle acht zusammen: Neben {big} {N.name(big)} verschwinden die sieben anderen fast (hier {px/pb:.0f}-mal kleiner als oben)', INK, font(36, True)); base = y+90+H1; ruler(base, H1, pb, 10); x = put(140, base, *person(pb), []); x0 = 130
    for i in rest: im, m = cut(i, pb); x = put(x+16, base, im, m, [])
    d.text((x0, base+10), 'Mensch und die sieben von oben', INK, font(27, True)); put(max(x+90, W-60-cb[0].width), base, *cb, [(f'{big} {N.name(big)}', 29, True, INK), (f'{cb[0].height/pb:.0f} m hoch, 60 m lang', 25, False, SOFT)]); save(S, 'piloten_massstab.jpg', 86)

NAH = {}      # judged by eye: pairs that stay close although the outline differs (or the other way round), filled in katalog.py
def antworten(i): return K.UMRISS.get(i, 'J')+K.K[i][8]
def urteil(i): n = antworten(i).count('J'); return n, ('trägt' if n >= 5 else 'zurück in die Überarbeitung')
def nah(i): v, j = aehn()[i][0]; return j, v
def tabelle():
    o = ['# Prüftabelle der 56 Konzepte', '', 'Erzeugt aus `Tools/concept/katalog.py`. Sechs Prüffragen aus dem Katalog, mindestens fünf Ja sind nötig. **Diese Antworten sind mein Urteil am Bild und am Text, keine Messung im Spiel:** Gang und Spielweise gibt es noch nicht.', '', 'Spalte „nächster Umriss“: Alle Umrisse auf gleiche Größe gebracht, übereinandergelegt und gespiegelt verglichen. 1,00 wäre deckungsgleich. Aufrecht stehende Menschen liegen naturgemäß bei 0,6 bis 0,7.', '', 'Aufwandsklassen: '+' · '.join(f'**{k}** {v}' for k, v in K.EFF.items()), '']
    o += ['Das Urteil über diese 56 (behalten, ändern, zusammenlegen, ruhen) und die neuen Wesen stehen im [Katalog](../CHARACTER_DIVERSITY_CATALOG.md).', '']
    for q, (n, _) in K.FAM.items():
        o += [f'## {q}. {n}', '', '| Nr. | Name | Skelett | Umriss | Gang | Spiel | Vorgang | Material | ohne Zacken | Ja | Verwandlung | kann nicht | Aufwand | nächster Umriss |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for i in [i for i in IDS if i[0] == q]: x = K.K[i]; a = antworten(i); j, v = nah(i); o.append(f'| {i} | {x[0]} | {x[1]} | '+' | '.join('ja' if c == 'J' else '**nein**' for c in a)+f' | {a.count("J")} | {x[5]} | {x[6]} | {x[7]} | {j} ({v:.2f})'.replace('.', ',')+' |' if False else f'| {i} | {x[0]} | {x[1]} | '+' | '.join('ja' if c == 'J' else '**nein**' for c in a)+f' | {a.count("J")} | {x[5]} | {x[6]} | {x[7]} | {j} '+f'({v:.2f})'.replace('.', ',')+' |')
        o += ['', 'Geändert gegenüber dem Katalog:', '']+[f'- **{i}** {K.K[i][9]}' for i in IDS if i[0] == q and K.K[i][9]]+['']
    bad = [i for i in IDS if urteil(i)[0] < 5]; o += ['## Ergebnis', '', f'{56-len(bad)} von 56 Konzepten haben mindestens fünf Ja. **Zurück in die Überarbeitung:** '+', '.join(f'{i} {K.K[i][0]} ({urteil(i)[0]})' for i in bad)+'.', '']+K.FAZIT; open(OUT+'/PRUEFTABELLE.md', 'w', encoding='utf8', newline='\n').write('\n'.join(o)); print('table', len(bad), bad)

def seite():
    import seite as s; s.write(OUT, sys.modules[__name__])
if __name__ == '__main__':
    sys.modules['sheets'] = sys.modules['__main__']
    for x in sys.argv[1:] or ['bilder', 'familien', 'umrisse', 'neue', 'aehnlich', 'groessen', 'tafel', 'kontakt', 'pilotmass', 'piloten', 'streifen', 'tabelle', 'seite']: globals()[x]()
