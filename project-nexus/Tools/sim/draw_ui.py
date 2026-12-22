"""Draws the interface part of a simulation dump with PIL, to check layout and text overflow. Not a Unity screenshot.
Usage: draw_ui.py dump.json out.png [background.png]"""
import base64, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.abspath(__file__))+'/../../Unity/Assets/Nexus/Resources/UI/'
S = 1; W, H = 1920, 1080; fonts = {}; icons = np.asarray(Image.open(R+'icons.png').convert('RGBA')).astype(np.float32)/255; warn = []; items = np.asarray(Image.open(R+'items.png').convert('RGBA')).astype(np.float32)/255
def font(n, s):
    k = (n, s)
    if k not in fonts: fonts[k] = ImageFont.truetype(R+(n or 'Jost-Medium')+'.ttf', max(1, int(s)))
    return fonts[k]
def paste(cv, a, x, y, col, clip):
    """a: alpha array (or RGBA), top left corner x, y in image space"""
    h, w = a.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x+w), min(H, y+h)
    if clip: x0 = max(x0, int(clip[0])); x1 = min(x1, int(clip[2])); y0 = max(y0, int(H-clip[3])); y1 = min(y1, int(H-clip[1]))
    if x1 <= x0 or y1 <= y0: return
    p = a[y0-y:y1-y, x0-x:x1-x]; rgb = np.array(col[:3], np.float32)
    if p.ndim == 3: rgb = p[..., :3]*rgb; p = p[..., 3]
    p = np.clip(p*col[3], 0, 1)[..., None]; d = cv[y0:y1, x0:x1]; d[:] = d*(1-p)+np.clip(rgb, 0, 1)*p
def sprite(e, w, h):
    sp = e.get('sp')
    if not sp: return np.ones((h, w), np.float32)
    x, y, sw, sh = map(int, sp['r'])
    if sp['icon']: a = icons[icons.shape[0]-y-sh:icons.shape[0]-y, x:x+sw]
    elif (sp.get('atlas') or '').endswith('items'): a = items[items.shape[0]-y-sh:items.shape[0]-y, x:x+sw]
    elif sp['px']: q = np.frombuffer(base64.b64decode(sp['px']), np.uint8); n = int(len(q)**.5) if sw*sh != len(q) else sw; a = q.reshape(-1, n)[::-1].astype(np.float32)/255
    else: return np.ones((h, w), np.float32)
    if e['sl'] and sp['b'] > 0:
        b = int(sp['b']); bw = min(b, w//2, h//2)
        def ax(n, m):
            i = np.arange(n); return np.where(i < bw, i*b/max(bw, 1), np.where(i >= n-bw, m-(n-i)*b/max(bw, 1), m/2)).clip(0, m-1).astype(int)
        return a[ax(h, a.shape[0])][:, ax(w, a.shape[1])]
    im = Image.fromarray((a*255).astype(np.uint8)); ow, oh = w, h
    if e['asp']: k = min(w/sw, h/sh); ow, oh = max(1, int(sw*k)), max(1, int(sh*k))
    r = np.asarray(im.resize((ow, oh), Image.LANCZOS)).astype(np.float32)/255
    if (ow, oh) != (w, h): o = np.zeros((h, w)+r.shape[2:], np.float32); o[(h-oh)//2:(h-oh)//2+oh, (w-ow)//2:(w-ow)//2+ow] = r; r = o
    return r
def text(cv, e, x, y, w, h):
    s = re.sub(r'<[^>]+>', '', e['s'] or ''); f = font(e['fn'], e['fs']); asc, desc = f.getmetrics(); lh = (asc+desc); lines = []
    for ln in s.split('\n'):
        if not e['wrap']: lines.append(ln); continue
        cur = ''
        for word in ln.split(' '):
            t = (cur+' '+word) if cur else word
            if f.getlength(t) > w and cur: lines.append(cur); cur = word
            else: cur = t
        lines.append(cur)
    tw = max((f.getlength(l) for l in lines), default=0); th = lh*len(lines); a = e['al']; tag = s[:46].replace('\n', '/')
    if s.strip() and tw > w+3 and w > 0: warn.append(f'wider than its box by {tw-w:.0f}: "{tag}" ({w}x{h}, size {e["fs"]})')
    if s.strip() and th > h+lh*.45 and h > 0: warn.append(f'taller than its box by {th-h:.0f}: "{tag}" ({w}x{h}, size {e["fs"]})')
    if s.strip() and not e['clip'] and (x < -2 or y < -2 or x+w > W+2 or y+h > H+2): 
        l = x if a%3 == 0 else x+(w-tw)/2 if a%3 == 1 else x+w-tw
        if l < 0 or l+tw > W: warn.append(f'outside the screen: "{tag}"')
    miss = {c for c in s if not c.isspace() and c not in '​' and f.getmask(c).getbbox() is None}
    if miss: warn.append(f'missing glyph {miss} in "{tag}"')
    ty = y+[0, (h-th)/2, h-th][a//3]
    for l in lines:
        lw = f.getlength(l); lx = x+[0, (w-lw)/2, w-lw][a%3]
        if lw > 0:
            im = Image.new('L', (int(lw)+12, lh+8)); ImageDraw.Draw(im).text((4, 2), l, 255, f); m = np.asarray(im).astype(np.float32)/255
            if e['sh']: paste(cv, m, int(lx)-3, int(ty)-1, (0, 0, 0, .6*e['c'][3]), e['clip'])
            paste(cv, m, int(lx)-4, int(ty)-2, e['c'], e['clip'])
        ty += lh
def main(src, out, bg=None):
    d = json.load(open(src)); cv = np.asarray(Image.open(bg).convert('RGB').resize((W, H))).astype(np.float32)/255 if bg else np.linspace((.52, .62, .68), (.30, .34, .36), H, dtype=np.float32)[:, None, :].repeat(W, 1); cv = cv.copy()
    for e in d['ui']:
        w, h = int(round(e['w'])), int(round(e['h'])); x, y = int(round(e['x'])), int(round(H-e['y']-e['h']))
        if w <= 0 or h <= 0:
            if e['k'] != 't': continue
        if e['k'] == 't': text(cv, e, x, y, w, h); continue
        if w > 6000 or h > 6000: continue
        if e['k'] == 'r' and e['tex']:
            p = R+e['tex']+'.jpg'; a = np.asarray(Image.open(p).convert('RGBA').resize((w, h))).astype(np.float32)/255 if os.path.exists(p) else np.ones((h, w), np.float32)*.5
        else: a = sprite(e, w, h)
        if e['fill'] < 1: a = a.copy(); a[:, int(w*e['fill']):] = 0
        if abs(e['r']) > .5:
            im = Image.fromarray((a*255).astype(np.uint8)).rotate(e['r'], expand=True, resample=Image.BICUBIC); a = np.asarray(im).astype(np.float32)/255; x -= (a.shape[1]-w)//2; y -= (a.shape[0]-h)//2
        paste(cv, a, x, y, e['c'], e['clip'])
    Image.fromarray((cv.clip(0, 1)*255).astype(np.uint8)).save(out)
    for w in dict.fromkeys(warn): print('  ', w)
if __name__ == '__main__': main(*sys.argv[1:])
