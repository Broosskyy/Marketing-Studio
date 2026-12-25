"""Textures of Harrenmark and their entries at the end of materials.json. Same rules as Art/textures.py, whose tools it uses."""
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'Art'))
from textures import *
P = lambda s: 'harren_'+s
def ground(name, A, h, T, strength=1., hs=None):
    """Layer of the ground: height in the alpha of the colour, no mask file."""
    A = np.repeat(A[..., None], 3, 2) if A.ndim == 2 else A; A = A*(.8/A.mean()); lo, hi = np.percentile(h, [.5, 99.5]); H = np.clip((h-lo)/(hi-lo), 0, 1) if hs is None else np.clip(hs, 0, 1); Image.fromarray(np.dstack([to8(q(np.clip(A, 0, 1), 3/255)), to8(q(H, 6/255))])).save(f'{OUT}/{P(name)}_A.png', optimize=True); Image.fromarray(to8(q(normal(h, T, strength)*.5+.5, 2/255))).save(f'{OUT}/{P(name)}_N.png', optimize=True); print(name, [os.path.getsize(f'{OUT}/{P(name)}_{c}.png')//1024 for c in 'AN'], flush=True)

def meadow(n=1024, T=4.75):
    """Short grass seen from above: tufts of blades, small herbs, a little earth between."""
    r = np.random.default_rng(1); im = Image.new('RGB', (n, n), (92, 84, 62)); hi = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(hi); c = noise(n, 3, 14, 2); N = 30000
    for k in range(N):
        x, y = r.random(2)*n
        if c[int(y), int(x)] < -1.25+.4*r.random() and r.random() < .8: continue
        a = r.uniform(0, 2*np.pi); l = r.uniform(8, 21); z = k/N; g = 120+110*z*r.uniform(.8, 1.15); w = r.normal(0, 1); dry = r.random() < .05; herb = r.random() < .03
        col = (int(min(g*(1.12 if dry else .90+.05*w), 255)), int(min(g, 255)), int(g*(.72 if dry else .74-.06*w)))
        ex, ey = x+math.cos(a)*l, y+math.sin(a)*l; mx, my = (x+ex)/2+r.normal(0, 1.8), (y+ey)/2+r.normal(0, 1.8)
        for ox in ((0,) if 26 < x < n-26 else (-n, 0, n)):
            for oy in ((0,) if 26 < y < n-26 else (-n, 0, n)):
                if herb:
                    for q_ in range(5): b = a+q_*1.2566; e = 5+3*z; X, Y_ = x+ox+math.cos(b)*e, y+oy+math.sin(b)*e; d.ellipse([X-3.4, Y_-3.4, X+3.4, Y_+3.4], fill=tuple(int(v*.92) for v in col)); dh.ellipse([X-3.4, Y_-3.4, X+3.4, Y_+3.4], fill=int(60+180*z))
                else: d.line([(x+ox, y+oy), (mx+ox, my+oy), (ex+ox, ey+oy)], fill=col, width=2); dh.line([(x+ox, y+oy), (mx+ox, my+oy), (ex+ox, ey+oy)], fill=int(40+215*z), width=2)
    H = np.asarray(hi)/255.; ground('meadow', np.asarray(im)/255.*(1+.05*noise(n, 1, 5, 3))[..., None], G(H, .8)*.03+.006*c, T, .8, G(H, 1.2)*.75+.12*c+.15)
def path(n=1024, T=3.45):
    a = noise(n, 1, 7, 1); b = noise(n, 6, 120, 2, 1.); f = noise(n, 60, 330, 3, .3); s1, t1, z1 = stones(n, 500, 4, .017); s2, t2, z2 = stones(n, 9000, 5, .0042); on1 = (t1 > .66)*s1; on2 = (t2 > .55)*s2; h = .012*a+.005*b+.0014*f+.030*on1+.011*on2; st = np.maximum(sst(.05, .4, on1), sst(.1, .5, on2)); A = 1+.09*a+.07*b+.03*f; A = A*(1-st)+st*(1.12+.5*(np.where(on1 > 0, t1, t2)-.75)); A *= 1-.3*sst(0, .2, on1)*(1-sst(.2, .5, on1)); ground('path', tint(A, 1.2*a*(1-st)-1.5*st), h, T, .8)
def cobble(n=1024, T=2.78):
    """Hand sized field stones, worn round, sand and moss in the joints. Follows the material board."""
    w = np.stack([noise(n, 3, 20, 1), noise(n, 3, 20, 2)], -1)*.004; d, i, m = cells(n, 260, 3, jitter=.72, k=2, warp=w); r = np.random.default_rng(2); t = r.normal(0, 1, m)[i[..., 0]]; c = r.normal(0, 1, m)[i[..., 0]]; gx, gy = r.normal(0, 1, m)[i[..., 0]], r.normal(0, 1, m)[i[..., 0]]; e = d[..., 1]-d[..., 0]; dome = sst(.002, .024, e); top = np.sqrt(np.clip(dome, 0, 1)); f = noise(n, 40, 330, 5, .6); b = noise(n, 5, 50, 6)
    h = .026*top+.0022*b*dome+.0012*f+.004*t*dome; A = (1+.13*t+.05*b+.05*f)*(.34+.66*sst(.0, .012, e)); C3 = tint(A, 1.5*c*dome); j = (1-sst(.002, .010, e))[..., None]; C3 = C3*(1-j*.35)+j*.35*np.array([.42, .44, .28]); ground('cobble', C3, h, T, 1., top*.8+.1*t+.1)
def rockface(n=1024, T=9.1):
    """Layered limestone: beds, steps and cracks."""
    u, v = grid(n); w = noise(n, 1, 9, 1, 1.3); f = noise(n, 60, 330, 7, .4); b = noise(n, 3, 200, 5, 1.5); y = v*9+.35*w; k = np.floor(y); r = np.random.default_rng(3); bed = r.random(40)[(k % 9).astype(int)]; fr = y-k; step = sst(0, .10, fr)*(1-.55*sst(.55, 1., fr)); wp = np.stack([noise(n, 2, 24, 11), noise(n, 2, 24, 12)], -1)*.014; q_ = np.stack([u, v], -1); d, i, m = cells(n, 70, 3, k=2, warp=wp); cr = 1-sst(0, .008, d[..., 1]-d[..., 0]); o = r.normal(0, 1, m)[i[..., 0]]
    h = .16*step+.10*bed+.07*b+.05*o-.09*cr+.004*f; A = (.92+.16*bed+.07*b+.05*o+.05*f)*(1-.42*cr)*(.62+.38*sst(0, .14, fr)); lic = sst(1.0, 1.7, noise(n, 5, 70, 9)); C3 = tint(A, 1.2*o+1.5*(bed-.5)*2); C3 = C3*(1-.3*lic[..., None])+.3*lic[..., None]*np.array([1.05, 1.08, .86]); ground('rock', C3, h, T, .9)
def field(n=1024, T=4):
    """Rows of stubble and furrows along u."""
    u, v = grid(n); w = noise(n, 1, 8, 1); y = v*16+.10*w; fr = np.abs((y % 1)-.5)*2; ridge = sst(.15, .95, fr); st = noise(n, 6, 330, 2, .5, .10, 1.); cl = noise(n, 20, 160, 3, .7); s1, t1, z1 = stones(n, 9000, 5, .005); on = (t1 > .5)*s1*(1-ridge); h = .06*ridge+.006*st+.008*cl+.012*on; ground('field', tint((.80+.28*ridge)*(1+.09*st+.10*cl), .9*st), h, T, .8)

def tile(n=1024, T=1.8):
    """Beaver tails: flat clay tiles with round ends, every second row shifted."""
    cols, rows = 10, 12; u, v = grid(n); r = np.random.default_rng(1); best = np.full((n, n), -1.); I = np.zeros((n, n), int); E = np.zeros((n, n)); V_ = np.zeros((n, n)); wob = noise(n, 3, 30, 2)*.006
    for o in (1, 0):       # the row above lies over the row below
        y = v*rows+o; k = np.floor(y); f = y-k; kk = (k-o).astype(int) % rows; x = u*cols+.5*(kk % 2)+wob; c = np.floor(x); g = x-c; ex = np.abs(g-.5)*2; low = .30*(1-np.sqrt(np.clip(1-ex**2*.96, 0, 1)))+(o*1.0); s = f+o-low    # distance above the round end in rows
        # tile of row kk reaches from its lower end up under the next one
        on = (s > 0) if o == 0 else np.ones((n, n), bool); ident = (kk*cols+(c.astype(int) % cols)); z = 1-o; m = on & (z >= best); best = np.where(m, z, best); I = np.where(m, ident, I); E = np.where(m, np.minimum(s*.15, (1-ex)*.09), E); V_ = np.where(m, f+o, V_)
    # where the rounded end of the upper tile stops, the tile below shows through
    t = r.normal(0, 1, cols*rows)[I]; c2 = r.normal(0, 1, cols*rows)[I]; top = best > .5; f = noise(n, 30, 330, 5, .6); b = noise(n, 2, 14, 6); lip = sst(0, .006, E); h = .014*top+.010*(1-np.clip(V_, 0, 1.4)/1.4)+.0016*t+.0005*f; h = G(h, .8); A = (1+.13*t+.04*b+.045*f)*(.55+.45*lip)*np.where(top, 1, .78); C3 = tint(A, 1.8*c2); mo = sst(.9, 1.9, b+.35*f)[..., None]*.45; C3 = C3*(1-mo)+mo*A[..., None]*np.array([.62, .78, .42]); save(P('tile'), C3, h, T, 1., occl(h, T, .03, 45)*(.75+.25*lip), .05*t-.03)
def stone(n=1024, T=2.4):
    """Squared blocks of limestone in rough courses, wide joints."""
    d, i, m, lu, lv = bricks(n, T, 8, lambda r: r.uniform(.55, 1.6, 5), .014, 3); r = np.random.default_rng(1); w = noise(n, 6, 60, 12)*.0045; d = d+w; t = r.normal(0, 1, m)[i]; c = r.normal(0, 1, m)[i]; big = noise(n, 2, 14, 5); fine = noise(n, 30, 330, 6, .8); chip = noise(n, 5, 70, 8, 1.3); face = sst(-.004, .020, d); h = .020*face**.7+.0035*chip*face+.0016*fine+.004*t*face
    A = (1+.10*t+.045*big+.05*chip+.05*fine)*(.50+.50*sst(-.006, .008, d)); C3 = tint(A, 1.3*c+.7*big); mo = (sst(.8, 1.8, big+.5*chip)*.35)[..., None]; C3 = C3*(1-mo)+mo*A[..., None]*np.array([.70, .80, .52]); save(P('stone'), C3, h, T, 1., occl(h, T, .035, 30)*(.6+.4*face), .04*t+.03*(face-1))
def daub(n=1024, T=3):
    """Lime wash on clay: brushed, stained, with hairline cracks and a few bare spots."""
    a = noise(n, 1, 6, 1, 1.2); b = noise(n, 4, 60, 2, 1.2); f = noise(n, 60, 330, 3, .4); br = noise(n, 8, 200, 4, .8, .35, 1.4); run = noise(n, 2, 40, 5, .9, 1.6, .16); d, i, m = cells(n, 26, 6, k=2, warp=np.stack([noise(n, 2, 40, 7), noise(n, 2, 40, 8)], -1)*.012); cr = (1-sst(0, .0022, d[..., 1]-d[..., 0]))*sst(.1, .9, a); bare = sst(2.0, 2.2, a+.55*b); h = .006*a+.0032*b+.0010*br+.0006*f-.003*cr-.006*bare
    A = (1+.022*a+.025*b+.018*br-.035*np.maximum(run, 0)+.012*f)*(1-.28*cr); C3 = tint(A, .9*a-1.2*np.maximum(run, 0)); C3 = C3*(1-bare[..., None]*.45)+bare[..., None]*.45*np.array([.74, .60, .44]); save(P('daub'), C3, h, T, 1., 1-.3*cr-.15*bare, -.02*b)
def beam(n=1024, T=2):
    """Hewn oak, grain along u, long drying cracks, marks of the axe."""
    wob = noise(n, 1, 6, 1, 1.2, .5, 1.); fib = noise(n, 5, 330, 2, .55, .025, 1.); u, v = grid(n); g = np.sin(2*np.pi*(v*34+1.6*wob+.2*fib)); ck = sst(1.35, 2.0, noise(n, 5, 120, 3, .7, .035, 1.)); axe = noise(n, 5, 26, 4, .6, 1., .5); lon = noise(n, 1, 5, 9); h = .0034*axe+.0004*g+.0001*fib-.0022*ck; A = (1+.07*g+.04*fib+.07*axe+.07*lon)*(1-.30*ck); save(P('beam'), tint(A, 1.4*wob+.8*g), h, T, 1., 1-.5*ck, .03*g-.05*ck)
def thatch(n=1024, T=2):
    u, v = grid(n); w = noise(n, 1, 8, 1); y = v*4+.05*w+.03*noise(n, 10, 60, 7); k = np.floor(y); fr = y-k; s = noise(n, 40, 420, 2, .3, 1., .06); s2 = noise(n, 12, 90, 3, .6, 1., .10); low = sst(0, .10, fr); h = .05*(1-fr)*low+.006*s+.008*s2; A = (.96+.13*s+.10*s2-.10*fr)*(.45+.55*low); save(P('thatch'), tint(A, 1.2*s2+.8*w), h, T, .9, (.5+.5*low)*(1-.12*np.maximum(-s, 0)), -.03+0*s)
def fir(n=1024, S=2):
    """Bough of a spruce from above: a stem with twigs, needles on both sides. Cut out, base at the bottom centre."""
    N = n*S; r = np.random.default_rng(3); im = Image.new('RGB', (N, N), (104, 122, 84)); al = Image.new('L', (N, N), 0); d, a = ImageDraw.Draw(im), ImageDraw.Draw(al); L = []
    def twig(x, y, ang, l, w, dep):
        k = max(4, int(l/N*42)); p = [(x, y)]
        for s in range(k): ang += r.normal(0, .035); x += math.cos(ang)*l/k; y += math.sin(ang)*l/k; p.append((x, y))
        L.append((p, w, dep))
        if dep < 2:
            for s in range(1, k):
                t = s/k; ln = l*(.50 if dep == 0 else .42)*(1-t*.86)*r.uniform(.8, 1.12)
                if ln < N*.03: continue
                for q_ in (-1, 1): twig(*p[s], ang+q_*r.uniform(.82, 1.05), ln, w*.5, dep+1)
    twig(N/2, N*.985, -math.pi/2, N*.95, 13, 0)
    for p, w, dep in sorted(L, key=lambda e: e[2]):
        for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
            d.line([x0, y0, x1, y1], fill=(120, 96, 70), width=int(max(w, 3))); a.line([x0, y0, x1, y1], fill=255, width=int(max(w, 3))); s = math.hypot(x1-x0, y1-y0); an = math.atan2(y1-y0, x1-x0)
            for t in np.arange(0, s, 6.5):
                for q_ in (-1, 1):
                    b = an+q_*r.uniform(.55, .95); l = r.uniform(24, 40); X, Y_ = x0+math.cos(an)*t, y0+math.sin(an)*t; g = r.uniform(.72, 1.18); e = (X+math.cos(b)*l, Y_+math.sin(b)*l); d.line([X, Y_, *e], fill=(int(178*g), int(204*g), int(150*g)), width=6); a.line([X, Y_, *e], fill=255, width=6)
    im = im.resize((n, n), Image.LANCZOS); al = al.resize((n, n), Image.LANCZOS); A = np.asarray(im)/255.; H = A.mean(2); global OUT; save('leaf_harren_fir', A, G(H, 1)*.004, 1, 1., .75+.25*sst(.3, .8, H), 0*H, alpha=np.asarray(al)/255.)

def srgb(h): return [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
def entry(name, col, tex='', tile=1., smooth=.25, shader='surface', metallic=0, glow=0, em=None, cutout=False, wind=0, bump=1, wear=0, wearc=None, alpha=1): return dict(name=name, color=srgb(col), tex=tex, tile=tile, metallic=metallic, smoothness=smooth, bump=bump, coat=0, glow=glow, emission=srgb(em) if em else [0., 0., 0.], wearColor=srgb(wearc or col), wear=wear, shader=shader, alpha=alpha, cutout=cutout, wind=wind)
def materials():
    E = [entry('harren_ground', 'ffffff', 'harren', shader='ground'), entry('harren_water', '16383a', shader='water', smooth=.95),
         entry('harren_timber', '6a4a32', P('beam'), 2, .22, wear=.5, wearc='8a6a4a', bump=.7), entry('harren_timber_dark', '4c3526', P('beam'), 2, .22, bump=.7), entry('harren_timber_grey', '8f8474', P('beam'), 2, .18), entry('harren_plank', '8d6a48', 'wood', 1.5, .22), entry('harren_plank_grey', '93897a', 'wood', 1.5, .18), entry('harren_plank_dark', '5c412c', 'wood', 1.5, .25),
         entry('harren_plaster', 'f3e8d0', P('daub'), 3, .16), entry('harren_plaster_ochre', 'ecc98c', P('daub'), 3, .16), entry('harren_plaster_rose', 'e6b49a', P('daub'), 3, .16), entry('harren_plaster_grey', 'd9d2c0', P('daub'), 3, .16), entry('harren_plaster_green', 'cfd6b4', P('daub'), 3, .16), entry('harren_plaster_blue', 'bccbd2', P('daub'), 3, .16),
         entry('harren_stone', 'c2b49a', P('stone'), 2.4, .22), entry('harren_stone_big', 'c6baa2', P('stone'), 4.2, .22), entry('harren_stone_dark', '9a8f7e', P('stone'), 2.4, .22), entry('harren_trim', 'd8ccb2', 'limestone', 4, .24), entry('harren_flag', 'b3a78f', 'paving', 3, .3),
         entry('harren_tile', 'b25d3d', P('tile'), 1.8, .26), entry('harren_tile_old', 'a45f45', P('tile'), 1.8, .24), entry('harren_tile_brown', '94603f', P('tile'), 1.8, .24), entry('harren_slate', '6f7884', P('tile'), 1.8, .42), entry('harren_slate_blue', '5e6f8c', P('tile'), 2.4, .42), entry('harren_shingle', '93806a', 'slate', 1.6, .16), entry('harren_thatch', 'cfae6a', P('thatch'), 2, .10),
         entry('harren_window', '2a241c', shader='window', smooth=.95), entry('harren_lamp', '3a2612', glow=9, em='ffb45e'), entry('harren_fairy', '3a2a16', glow=12, em='ffc27a'), entry('harren_iron', '34312f', 'brushed', 1, .42, metallic=.85), entry('harren_brass', 'c89a48', 'brushed', 1, .66, metallic=1), entry('harren_rope', 'b09a6c', 'fabric', .3, .1),
         entry('harren_cloth', 'ece2cc', 'fabric', .8, .12), entry('harren_cloth_red', 'b5342a', 'fabric', .8, .12), entry('harren_cloth_blue', '2f5488', 'fabric', .8, .12), entry('harren_cloth_gold', 'd9a02e', 'fabric', .8, .12), entry('harren_cloth_green', '4d6d3a', 'fabric', .8, .12), entry('harren_sack', 'b99c6a', 'fabric', .5, .1),
         entry('harren_oak', '6c8436', 'leaf', 1, .06, 'foliage', cutout=True, wind=.6), entry('harren_oak_dark', '52752e', 'leaf', 1, .06, 'foliage', cutout=True, wind=.6), entry('harren_birch', '8c9c46', 'leaf', 1, .06, 'foliage', cutout=True, wind=.8), entry('harren_fir', '4a6a3e', 'leaf_harren_fir', 1, .22, 'foliage', cutout=True, wind=.35), entry('harren_ivy', '456a2c', 'leaf', .6, .065, 'foliage', cutout=True, wind=.1), entry('harren_crown', '4f6a2c', 'grass', 3, .1), entry('harren_crown_dark', '3b5526', 'grass', 3, .1), entry('harren_crown_fir', '33492c', 'grass', 3, .1), entry('harren_bark_white', 'd6d2c6', 'bark', 1.5, .25),
         entry('harren_crystal', '8a5cf0', smooth=.92, glow=1.5, em='6a2cff', wear=.8, wearc='e6d4ff'), entry('harren_crystal_blue', '4aa8f4', smooth=.92, glow=1.5, em='1478ff', wear=.8, wearc='d4f2ff'), entry('harren_crystal_gold', 'ffc060', smooth=.9, glow=2.4, em='ff8a1e', wear=.8, wearc='fff0c8'), entry('harren_gilt', 'd9a441', metallic=.95, smooth=.66, wear=.5, wearc='ffe2a0'), entry('harren_fall', '9ecbdb', shader='fall', glow=1.6, em='ff9a3c'), entry('harren_blossom', 'ffaad2', 'leaf', 1, .06, 'foliage', cutout=True, wind=.6), entry('harren_rock', 'a59c88', P('rock'), 5, .18), entry('harren_bark', '6e5a44', 'bark', 1.6, .14), entry('harren_earth', '5a4430', P('path'), 2, .1), entry('harren_cobble', 'c9bda8', P('cobble'), 2, .24), entry('harren_petal_red', 'd2342c', smooth=.2), entry('harren_petal_rose', 'ea8fa4', smooth=.2), entry('harren_petal_gold', 'f0b838', smooth=.2), entry('harren_hay', 'd2b468', P('thatch'), 1.2, .08), entry('harren_bread', 'c08a4a', 'dirt', .5, .25), entry('harren_apple', 'b8301e', smooth=.55), entry('harren_green', '7d9a3a', smooth=.45), entry('harren_seam', '3a3020', glow=8, em='ffd9a0')]
    f = os.path.join(ROOT, 'Unity/Assets/Nexus/Resources/Data/materials.json'); s = open(f, encoding='utf8').read(); k = s.find(',\n{\n"name": "harren_'); s = s[:k] if k >= 0 else s.rstrip()[:-1].rstrip()[:-1].rstrip(); s += ',\n'+',\n'.join('{\n'+json.dumps(e, indent=0)[2:] for e in E)+'\n]\n}'; json.loads(s); open(f, 'w', encoding='utf8', newline='\n').write(s); print(len(E), 'materials')
ALL = [meadow, path, cobble, rockface, field, tile, stone, daub, beam, thatch, fir]
def slim():
    """Smaller files: half size where nobody sees it (the five ground textures share one array and stay at 1024), and no bits that the compression of the graphics card throws away anyway. Can run again without loss."""
    import glob; T = os.path.join(ROOT, 'Unity/Assets/Nexus/Resources/Textures/'); a = b = 0
    for n in ('cobble', 'path', 'rock'):   # mask of the ground textures when a model wears them: no metal, shade from the light and dark of the colour, half gloss like the others
        g = np.asarray(Image.open(T+f'harren_{n}_A.png').convert('L').resize((256, 256), Image.BOX))/255.; g = np.clip(.5+(g-g.mean())*2.2, 0, 1); Image.fromarray((np.stack([0*g+1, np.clip(.62+.6*g, 0, 1), g, 0*g+.5], 2)*255).astype(np.uint8), 'RGBA').save(T+f'harren_{n}_M.png', optimize=True)
    for f in glob.glob(T+'harren_*_?.png')+glob.glob(T+'leaf_harren_fir_?.png'):
        n = os.path.basename(f)[:-4]; a += os.path.getsize(f)
        if n == 'harren_map_M': b += os.path.getsize(f); continue
        im = Image.open(f); im.load(); small = any(q in n for q in ('thatch', 'daub', 'beam_M', 'stone_M', 'tile_M', 'fir_M', 'fir_N'))
        if small and im.width > 512: im = im.resize((512, 512), Image.LANCZOS)
        q = np.asarray(im).copy(); k = 4 if n.endswith('_A') else 2 if n.endswith('_N') else 1; q[..., :3] = np.minimum((q[..., :3].astype(int)+k//2)//k*k, 255 if k == 1 else 256-k); Image.fromarray(q, im.mode).save(f, optimize=True); b += os.path.getsize(f)
    print('textures', a >> 20, '->', b >> 20, 'MiB')
if __name__ == '__main__':
    import textures; [f() for f in ALL if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]]; materials(); slim()
