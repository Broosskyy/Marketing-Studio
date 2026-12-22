"""Seamless procedural PBR texture sets for Project Nexus.
  <tex>_A.png albedo (near neutral, mean about .8, leaf carries alpha), <tex>_N.png normal (green up), <tex>_M.png metal, occlusion, height, smoothness (128 neutral).
Run: python textures.py [name ...]. Every function works in physical metres so that features match the `tile` size in materials.json."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from scipy.spatial import cKDTree
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Unity/Assets/Nexus/Resources/Textures')
G = lambda a, s: nd.gaussian_filter(a, s, mode='wrap')
sst = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))

def grid(n): v, u = np.mgrid[0:n, 0:n]; return (u+.5)/n, 1-(v+.5)/n   # u right, v up
def noise(n, lo, hi, seed, beta=1.0, ax=1., ay=1.):
    """Band limited periodic noise, frequencies lo..hi cycles per tile, 1/f^beta, mean 0, std 1. ax, ay stretch."""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((n, n))); fy, fx = np.meshgrid(np.fft.fftfreq(n)*n, np.fft.fftfreq(n)*n, indexing='ij')
    k = np.sqrt((fx*ax)**2+(fy*ay)**2); k[0, 0] = 1e9; w = k**-beta*sst(lo*.6, lo, k)*(1-sst(hi, hi*1.5, k)); w[0, 0] = 0
    a = np.fft.ifft2(f*w).real; return (a-a.mean())/max(a.std(), 1e-9)
def cells(n, count, seed, jitter=1., k=3, warp=None):
    """Periodic Worley: distances (in tile units) to the k nearest points and the id of the nearest."""
    r = np.random.default_rng(seed); m = max(1, int(round(math.sqrt(count)))); g = (np.stack(np.meshgrid(np.arange(m), np.arange(m)), -1).reshape(-1, 2)+.5)/m
    p = (g+(r.random(g.shape)-.5)*jitter/m) % 1; u, v = grid(n); q = np.stack([u, v], -1)
    if warp is not None: q = q+warp
    d, i = cKDTree(p, boxsize=1).query((q % 1).reshape(-1, 2), k=k, workers=-1); return d.reshape(n, n, k), i.reshape(n, n, k), len(p)
def normal(h, tile, strength=1.):
    """h in metres, tile in metres."""
    px = tile/h.shape[0]; dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*px); dv = (np.roll(h, 1, 0)-np.roll(h, -1, 0))/(2*px)
    N = np.stack([-dx*strength, -dv*strength, np.ones_like(h)], -1); return N/np.linalg.norm(N, axis=-1, keepdims=True)
def occl(h, tile, scale, amount): return np.clip(1-np.maximum(G(h, scale/tile*h.shape[0])-h, 0)*amount, 0, 1)
def to8(a): return np.clip(a*255+.5, 0, 255).astype(np.uint8)
def q(a, s): return (np.round(a/s)*s)
def save(name, A, h, tile, strength=1., ao=None, smooth=None, metal=1., alpha=None, N=None, hs=None):
    """A: (n,n) or (n,n,3) multiplier around 1, stored with mean near .8."""
    A = np.repeat(A[..., None], 3, 2) if A.ndim == 2 else A; A = A*(.8/A.mean()) if alpha is None else A
    N = normal(h, tile, strength) if N is None else N; a8 = to8(A)
    if alpha is not None: a8 = np.dstack([a8, to8(alpha)])
    Image.fromarray(a8).save(f'{OUT}/{name}_A.png', optimize=True); n = h.shape[0]; one = np.ones((n, n))
    Image.fromarray(to8(N*.5+.5)).save(f'{OUT}/{name}_N.png', optimize=True)
    lo, hi = np.percentile(h, [.2, 99.8]); H = np.clip((h-lo)/max(hi-lo, 1e-9), 0, 1) if hs is None else hs
    s = 128/255+(smooth if smooth is not None else 0)*one
    M = np.dstack([to8(one*metal), to8(q((ao if ao is not None else 1)*one, 3/255)), to8(q(H, 4/255)), to8(q(s, 3/255))]); Image.fromarray(M).save(f'{OUT}/{name}_M.png', optimize=True)
    print(name, a8.shape, [os.path.getsize(f'{OUT}/{name}_{c}.png')//1024 for c in 'ANM'], 'mean', round(float(a8[..., :3].mean()/255), 3), flush=True)

def tint(a, warm):  # small hue drift: warm in [-1,1] fields
    return np.stack([a*(1+.010*warm), a, a*(1-.018*warm)], -1)

def bricks(n, tile, rows, lens, joint, seed, offset=None):
    """Courses with random lengths. Returns distance to joint (m), id field, local u."""
    r = np.random.default_rng(seed); u, v = grid(n); x = u*tile; y = v*tile; H = tile/rows; ri = np.floor(y/H).astype(int) % rows; dy = np.minimum(y % H, H-(y % H))
    d = np.zeros((n, n)); ident = np.zeros((n, n), int); lu = np.zeros((n, n)); base = 0
    for k in range(rows):
        c = lens(r) if callable(lens) else np.full(int(round(tile/lens)), 1.); c = np.asarray(c, float); c = c/c.sum()*tile; e = np.concatenate([[0], np.cumsum(c)]); o = (r.random()*tile if offset is None else offset(k)) 
        m = ri == k; xx = (x[m]-o) % tile; i = np.clip(np.searchsorted(e, xx, 'right')-1, 0, len(c)-1); l = xx-e[i]; d[m] = np.minimum(l, c[i]-l); ident[m] = base+i; lu[m] = l; base += len(c)
    return np.minimum(d, dy)-joint/2, ident, base, lu, y % H

def limestone(n=1024, T=4):
    d, i, m, lu, lv = bricks(n, T, 8, lambda r: r.uniform(.75, 1.4, 4), .008, 3); r = np.random.default_rng(1); t = r.normal(0, 1, m)[i]; w = r.normal(0, 1, m)[i]
    big = noise(n, 1, 12, 5); fine = noise(n, 30, 300, 6, .8); bed = noise(n, 3, 90, 7, .9, .25, 1.6); dd, _, _ = cells(n, 9000, 8, k=1); pit = (1-sst(.0010, .0026, dd[..., 0]))*sst(.5, 1.4, noise(n, 4, 40, 9)+.3*bed)
    face = sst(-.004, .010, d+.0012*fine); h = .010*face+.0010*bed+.0006*fine-.004*pit*face
    A = (.98+.030*t+.028*big+.022*bed+.018*fine)*(.72+.28*sst(-.004, .006, d))*(1-.22*pit*face); save('limestone', tint(A, .5*w+.5*big), h, T, 1.0, occl(h, T, .02, 60)*(.6+.4*face), .10*(face-1)+.02*fine+.03*t)
def plaster(n=1024, T=3):
    a = noise(n, 2, 14, 1); w = np.stack([noise(n, 2, 8, 2), noise(n, 2, 8, 3)], -1)*.012; d, _, _ = cells(n, 420, 4, k=2, warp=w); tr = G(np.clip(d[..., 1]-d[..., 0], 0, .02)/.02, 5); f = noise(n, 60, 330, 5, .5); fl = noise(n, 8, 60, 6, 1.2)
    h = .0012*tr+.0009*fl+.00045*f; A = 1+.03*a+.018*fl+.010*f+.03*(tr-.6); save('plaster', tint(A, .5*a), h, T, 1.2, occl(h, T, .02, 90), .02*fl)
def rooftile(n=1024, T=2):
    u, v = grid(n); R, C = 8, 10; x = u*C; y = v*R; ci = np.floor(x).astype(int) % C; r = np.random.default_rng(2); st = r.uniform(-.05, .05, C)
    y = y+st[ci]; ri = np.floor(y).astype(int) % R; fx = x % 1; fy = y % 1; idr = r.normal(0, 1, (R, C))[ri, ci]; idw = r.normal(0, 1, (R, C))[ri, ci]
    prof = np.where(fx < .62, np.sin(np.pi*np.clip(fx/.62, 0, 1))**.8, -.35*np.sin(np.pi*np.clip((fx-.62)/.38, 0, 1))); lift = (1-fy); h = .032*prof+.020*lift+.002*idr
    edge = sst(0, .06, fy); f = noise(n, 20, 250, 3, .8); b = noise(n, 1, 9, 4); lich = sst(1.2, 1.9, noise(n, 6, 60, 9)); h = G(h, 1.2)+.0006*f
    A = (1+.075*idr+.04*b+.03*f+.05*lift)*(.62+.38*edge)*(.72+.28*sst(-.35, .25, prof)); C3 = tint(A, idw); C3 = C3*(1-lich[..., None]*.35)+lich[..., None]*.35*np.array([.95, 1.0, .85]); save('rooftile', C3, h, T, .85, (.45+.55*edge)*(.55+.45*sst(-.35, .3, prof)), .03*f-.08*lich)
def tile(n=1024, T=1.2):
    d, i, m, lu, lv = bricks(n, T, 12, .3, .004, 5, offset=lambda k: .15*(k % 2)); r = np.random.default_rng(3); t = r.normal(0, 1, m)[i]; tx = r.normal(0, 1, m)[i]; ty = r.normal(0, 1, m)[i]
    face = sst(-.001, .0045, d); wav = noise(n, 2, 14, 4); cr = noise(n, 60, 300, 6, .3); h = .0030*face**.6+tx*.0016*(lu-.15)+ty*.003*(lv-.05)+.00022*wav+.00001*cr
    pool = 1-sst(.001, .012, d); A = (1+.035*t+.012*wav-.05*pool*face)*(.66+.34*sst(-.0015, .001, d)); save('tile', tint(A, .3*t), h, T, 1., .45+.55*face, -.33*(1-sst(-.001, .001, d))+.01*wav)
def concrete(n=1024, T=4):
    u, v = grid(n); x = u*T; y = v*T; g = np.minimum(np.abs((x % 2)-1), 1); d = np.minimum(np.minimum(x % 2, 2-x % 2), np.minimum(y % 2, 2-y % 2)); jo = 1-sst(.003, .008, d)
    hx = np.abs((x % 2)-1); hy = np.abs((y % 1)-.5); hd = np.hypot(hx-.6, hy); hole = 1-sst(.010, .014, hd); ring = 1-sst(.022, .03, hd)
    a = noise(n, 1, 10, 1); b = noise(n, 6, 80, 2, .9); f = noise(n, 90, 330, 3, .3); st = noise(n, 2, 60, 4, 1, 1.4, .12); dd, _, _ = cells(n, 3000, 7, k=1); bug = (1-sst(.0006, .0018, dd[..., 0]))*sst(.6, 1.2, noise(n, 3, 20, 8))
    h = -.006*jo-.012*hole+.0008*b+.00035*f-.003*bug; A = (1+.05*a+.035*b+.018*f+.03*st)*(1-.35*jo)*(1-.55*hole)*(1-.08*ring)*(1-.3*bug); save('concrete', tint(A, .4*a), h, T, 1.1, (1-.5*jo)*(1-.7*hole)*(1-.4*bug), .03*b)
def asphalt(n=1024, T=4):
    d, i, m = cells(n, 90000, 1, k=2); r = np.random.default_rng(2); t = r.random(m)[i[..., 0]]; s = np.clip(1-d[..., 0]/.0024, 0, 1)*(t > .35); a = noise(n, 1, 8, 3); b = noise(n, 8, 90, 4)
    w = np.stack([noise(n, 3, 30, 5), noise(n, 3, 30, 6)], -1)*.006; c, _, _ = cells(n, 9, 7, k=2, warp=w); cr = (1-sst(.0004, .0022, c[..., 1]-c[..., 0]))*sst(-.1, .7, noise(n, 1, 5, 11))
    h = .0030*s**.6+.0008*b-.006*cr; A = (.92+.20*(t-.5)*(s > 0)+.10*s+.05*a+.035*b)*(1-.45*cr); save('asphalt', tint(A, .3*a), G(h, .6), T, .8, .8+.2*s-.4*cr, .04*a+.05*(s-.4)-.03*b, )
def paving(n=1024, T=3):
    """Segmental fan setts: scallops of concentric rings, 3 fans per 3 m, half offset rows."""
    u, v = grid(n); x = u*T; y = v*T; W, H, ring = 1.0, .5, .1; own = np.full((n, n), -1); best = np.full((n, n), -1e9); D = np.full((n, n), 9.); idn = np.zeros((n, n), int); r = np.random.default_rng(4)
    rad = np.zeros((n, n)); second = np.full((n, n), 9.)
    for j in range(-2, 9):
        for k in range(-1, 5):
            cx = k*W+(j % 2)*W/2; cy = j*H; R = np.hypot(x-cx, y-cy); inside = R < W/2
            pr = -j  # a lower row overlaps the row above
            m = inside & (pr > best); best[m] = pr
            own[m] = (j % 6)*10+(k % 3); rad[m] = R[m]
            ang = np.arctan2(y-cy, x-cx); q0 = np.floor(R/ring).astype(int); nseg = np.maximum(np.round(np.pi*(q0+.5)*ring/.105), 1); a = ang/np.pi*nseg+.37*q0; ai = np.floor(a); dr = np.minimum(R % ring, ring-R % ring); da = np.minimum(a-ai, 1-a+ai)*np.pi*R/nseg
            D[m] = np.minimum(dr, da)[m]; idn[m] = (((j % 6)*3+(k % 3))*997+q0*61+ai.astype(int)*7)[m] % 4096
    e = np.zeros((n, n), bool)
    for ax in (0, 1): e |= own != np.roll(own, 1, ax)
    de = nd.distance_transform_edt(~np.tile(e, (3, 3)))[n:2*n, n:2*n]*T/n; D = np.minimum(D, de); t = r.normal(0, 1, 4096)[idn]; w = r.normal(0, 1, 4096)[idn]; tx = r.normal(0, 1, 4096)[idn]
    f = noise(n, 40, 330, 5, .7); b = noise(n, 1, 9, 6); face = sst(.002, .014, D+.0012*f); h = .012*face**.7+.0015*t*face+.0010*f; A = (1+.085*t+.04*b+.035*f)*(.55+.45*sst(.001, .007, D)); moss = (1-face)*sst(.2, 1.3, b)
    C3 = tint(A, w); C3 = C3*(1-.22*moss[..., None]*np.array([1.2, .7, 1.4])); save('paving', C3, h, T, .9, .4+.6*face, .09*(face-.8)+.03*t)
def brushed(n=512, T=1):
    a = noise(n, 8, 256, 1, .35, .035, 1.); b = noise(n, 1, 8, 2); c = noise(n, 20, 256, 3, .2, .012, 1); f = .6*a+.4*c; save('brushed', 1+.05*f+.02*b, .00009*f, T, 1.2, None, .035*f+.05*b)
def patina(n=1024, T=3):
    a = noise(n, 2, 24, 1, 1.1); dr = noise(n, 6, 120, 2, .9, 1., .10); f = noise(n, 30, 256, 3, .6); b = noise(n, 1, 6, 4); cu = sst(.75, 1.7, .8*a+.5*dr); lt = sst(.3, 1.6, dr-.4*a)
    base = np.array([1., 1., 1.])*(1+.05*b+.045*dr+.02*f)[..., None]; C3 = base*(1-lt[..., None]*.30)+lt[..., None]*.30*np.array([1.18, 1.16, 1.15]); C3 = C3*(1-cu[..., None])+cu[..., None]*np.array([1.12, .60, .42])*(1+.05*f[..., None])
    h = .0010*(1-cu)+.0003*f+.0004*a; save('patina', C3, h, T, 1., 1-.15*cu, .16*cu+.03*f-.04*lt, metal=.35+.65*cu)
def scratches(n, count, seed, length=(20, 160), width=1):
    r = np.random.default_rng(seed); im = Image.new('L', (n, n)); d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = r.random(2)*n; a = r.normal(.35, .9); l = r.uniform(*length); v = int(r.uniform(40, 220)); bend = r.normal(0, .15); p = [(x+math.cos(a+bend*t)*l*t, y+math.sin(a+bend*t)*l*t) for t in np.linspace(0, 1, 6)]
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): d.line([(px+ox, py+oy) for px, py in p], fill=v, width=width)
    return np.asarray(im)/255.
def paint(n=1024, T=.8):
    o = noise(n, 70, 170, 1, .3); b = noise(n, 1, 7, 2); s = G(scratches(n, 90, 3), .5); d, _, _ = cells(n, 120, 5, k=1); chip = (1-sst(.0008, .0016, d[..., 0]+.0004*noise(n, 40, 200, 6)))*(b > .5); h = .000012*o-.00005*s-.00008*chip
    save('paint', 1+.012*b+.05*s-.14*chip, h, T, 1., None, .015*b-.14*s-.16*chip, metal=1-.0*s)
def flake(n=512, T=.3):
    d, i, m = cells(n, 42000, 1, k=1); r = np.random.default_rng(1); t = r.random(m)[i[..., 0]]; a = r.normal(0, .11, m)[i[..., 0]]; b = r.normal(0, .11, m)[i[..., 0]]; on = t > .45; o = noise(n, 6, 24, 4, .3)
    N = np.stack([a*on+.004*o, b*on, np.ones_like(a)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); save('flake', 1+.10*(t-.5)*on+.05*(t > .97), o*.00001, T, N=N, smooth=.02*(t-.5)*on, metal=.75+.25*on)
def wood(n=1024, T=2):
    d, i, m, lu, lv = bricks(n, T, 10, lambda r: r.uniform(.8, 1.3, 2), .004, 7); r = np.random.default_rng(5); t = r.normal(0, 1, m)[i]; w = r.normal(0, 1, m)[i]; u, v = grid(n)
    wob = noise(n, 1, 7, 1, 1.2, .5, 1.); fib = noise(n, 6, 330, 2, .55, .03, 1.); g = np.sin(2*np.pi*(v*95+t*9+1.5*wob+.12*fib)); pore = sst(1.2, 2.2, noise(n, 10, 330, 3, .2, .05, 1.)); r2 = cells(n, 9, 9, k=1)[0][..., 0]; knot = 1-sst(.004, .016, r2); g2 = np.sin(2*np.pi*r2*170)
    g = g*(1-knot)+g2*knot; face = sst(-.001, .006, d); h = .0035*face+.00025*g+.00025*fib-.0008*pore; A = (1+.06*t+.05*g+.045*fib-.16*pore-.30*knot)*(.45+.55*sst(-.002, .002, d)); save('wood', tint(A, .9*w-.4*g), h, T, .9, .45+.55*face, .04*g-.05*pore+.03*t)
def fabric(n=1024, T=.8):
    u, v = grid(n); K = 192; x = u*K; y = v*K; ck = ((np.floor(x)+np.floor(y)) % 2); fx = x % 1; fy = y % 1; wp = np.sin(np.pi*fx); wf = np.sin(np.pi*fy); r = np.random.default_rng(3); tx = r.normal(0, 1, K)[np.floor(x).astype(int) % K]; ty = r.normal(0, 1, K)[np.floor(y).astype(int) % K]
    up = np.where(ck > 0, wp*(.45+.55*wf), wf*(.45+.55*wp)); t = np.where(ck > 0, tx, ty); f = noise(n, 60, 500, 4, .3); b = noise(n, 1, 6, 5); fold = noise(n, 1, 4, 6, 1.5); h = .0009*up+.0010*fold
    save('fabric', (.86+.2*up)*(1+.035*t+.02*b+.02*f), h, T, .55, .6+.4*up, .03*(up-.5))
def weave(n=512, T=.12):
    u, v = grid(n); K = 16; x = u*K; y = v*K; i = np.floor(x).astype(int); j = np.floor(y).astype(int); warp = ((i+j) % 4) < 2; fx = x % 1; fy = y % 1
    prof = np.where(warp, np.sin(np.pi*fx), np.sin(np.pi*fy)); pos = np.where(warp, ((y+x-fx) % 4)/2, ((x+y-fy-2) % 4)/2); along = np.sin(np.pi*np.clip(pos % 2, 0, 1)); fib = np.where(warp, np.sin(2*np.pi*x*9), np.sin(2*np.pi*y*9)); h = .0006*(prof**.5)*(.6+.4*along)
    save('weave', .72+.30*prof**.5*(.7+.3*along)+.05*fib+.10*warp, h+.00001*fib, T, .7, .5+.5*prof**.5, np.where(warp, .05, -.03)-.12*(1-prof**.5))
def leather(n=1024, T=.3):
    w = np.stack([noise(n, 6, 40, 1), noise(n, 6, 40, 2)], -1)*.0022; d, i, m = cells(n, 11000, 3, k=2, warp=w); e = sst(0, .0035, d[..., 1]-d[..., 0]); r = np.random.default_rng(1); t = r.normal(0, 1, m)[i[..., 0]]; b = noise(n, 1, 8, 4); cre = 1-sst(0, .22, np.abs(noise(n, 2, 16, 5, 1.3, .5, 1))); cre = cre*sst(.2, 1., noise(n, 1, 5, 6)); f = noise(n, 80, 330, 7, .2)
    h = .00028*e+.00004*t-.00016*cre+.00001*f; save('leather', (1+.02*t+.05*b)*(.80+.20*e)*(1-.10*cre)+.01*f, h, T, .8, .65+.35*e, .06*(e-.7)+.03*b)
def skin(n=1024, T=.25):
    w = np.stack([noise(n, 6, 60, 1), noise(n, 6, 60, 2)], -1)*.0012; d, i, m = cells(n, 32000, 3, k=2, warp=w); e = sst(0, .0022, d[..., 1]-d[..., 0]); p = 1-sst(.0003, .0014, cells(n, 9000, 8, k=1)[0][..., 0]); b = noise(n, 1, 9, 4); c = noise(n, 5, 40, 5)
    h = .000035*e-.00005*p+.00001*c; A = 1+.012*b+.012*c-.04*p-.02*(1-e); C3 = np.stack([A*(1+.003*c), A*(1-.006*b-.004*c), A*(1-.005*b-.005*c)], -1); save('skin', C3, h, T, .9, .9+.1*e-.12*p, .02*b-.06*p)
def hair(n=512, T=.2):
    w = noise(n, 1, 5, 1, 1.5, 1, 1.); a = noise(n, 14, 256, 2, .35, 1., .02); b = noise(n, 5, 30, 3, .6, 1., .05); u, v = grid(n); f = .7*a+.5*b; h = .00035*f+.0002*w; save('hair', np.clip(.95+.16*f, .35, 1.5), h, T, .7, np.clip(.85+.2*f, .3, 1), .05*a)
def grass(n=1024, T=4):
    r = np.random.default_rng(1); H = np.zeros((n, n), np.float32); A = np.full((n, n, 3), .52, np.float32); im = Image.new('RGB', (n, n), (150, 142, 118)); hi = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(hi); c = noise(n, 2, 16, 2)
    N = 34000
    for k in range(N):
        x, y = r.random(2)*n; a = r.uniform(0, 2*np.pi); l = r.uniform(7, 20); z = k/N; g = np.clip(165+55*z*r.uniform(.8, 1.15)+10*c[int(y), int(x)], 60, 255); w = r.normal(0, 1); dry = r.random() < .06
        col = (int(min(g*(1.10 if dry else .97+.03*w), 255)), int(min(g*1.0, 255)), int(g*(.78 if dry else .86-.05*w))); ex, ey = x+math.cos(a)*l, y+math.sin(a)*l; mx, my = (x+ex)/2+r.normal(0, 1.5), (y+ey)/2+r.normal(0, 1.5)
        for ox in ((0,) if 24 < x < n-24 else (-n, 0, n)):
            for oy in ((0,) if 24 < y < n-24 else (-n, 0, n)): d.line([(x+ox, y+oy), (mx+ox, my+oy), (ex+ox, ey+oy)], fill=col, width=2); dh.line([(x+ox, y+oy), (mx+ox, my+oy), (ex+ox, ey+oy)], fill=int(40+215*z), width=2)
    H = np.asarray(hi)/255.; h = G(H, .7)*.02+.004*c; save('grass', np.asarray(im)/255.*(1+.05*noise(n, 1, 6, 3))[..., None], h, T, .35, .5+.5*sst(.05, .6, H), .04*(H-.5))
def stones(n, count, seed, size, warp=.3):
    d, i, m = cells(n, count, seed, k=2, warp=np.stack([noise(n, 6, 40, seed+1), noise(n, 6, 40, seed+2)], -1)*size*warp); r = np.random.default_rng(seed); t = r.random(m)[i[..., 0]]; s = size*(.35+.9*r.random(m)[i[..., 0]]); return np.sqrt(np.clip(1-(d[..., 0]/s)**2, 0, 1)), t, s
def dirt(n=1024, T=4):
    a = noise(n, 1, 9, 1); b = noise(n, 6, 120, 2, 1.); f = noise(n, 60, 330, 3, .3); s1, t1, z1 = stones(n, 1400, 4, .010); s2, t2, z2 = stones(n, 14000, 5, .0032); on1 = (t1 > .72)*s1; on2 = (t2 > .5)*s2; h = .010*a*.5+.004*b+.0012*f+.028*on1+.010*on2
    A = 1+.06*a+.06*b+.03*f; st = np.maximum(sst(.05, .4, on1), sst(.1, .5, on2)); A = A*(1-st)+st*(1.0+.35*(np.where(on1 > 0, t1, t2)-.7)); A *= 1-.2*sst(.0, .25, on1)*(1-sst(.25, .5, on1)); save('dirt', tint(A, .7*a*(1-st)-.5*st), h, T, .7, occl(h, T, .05, 35), .05*st)
def rock(n=1024, T=6):
    w = np.stack([noise(n, 2, 24, 1), noise(n, 2, 24, 2)], -1)*.016; d, i, m = cells(n, 60, 3, k=2, warp=w); r = np.random.default_rng(1); gx = r.normal(0, 1, m)[i[..., 0]]; gy = r.normal(0, 1, m)[i[..., 0]]; o = r.normal(0, 1, m)[i[..., 0]]; cr = 1-sst(.0, .010, d[..., 1]-d[..., 0])
    st = noise(n, 3, 60, 4, 1.4, .25, 1.4); b = noise(n, 3, 300, 5, 1.6); rid = -np.abs(noise(n, 3, 24, 6, 1.6)); f = noise(n, 80, 330, 7, .3); u, v = grid(n); D = d[..., 0]
    h = .030*st+.05*b+.05*rid+.03*o-.05*cr+.0015*f; h = h+.0*D; lic = sst(1.1, 1.7, noise(n, 5, 80, 9)); A = (1+.055*o+.06*st+.05*b+.03*f)*(1-.38*cr); C3 = tint(A, .6*o+.4*st); C3 = C3*(1-.25*lic[..., None])+.25*lic[..., None]*np.array([1.12, 1.15, 1.0]); save('rock', C3, h, T, .75, occl(h, T, .10, 5)*(1-.4*cr), .04*st-.05*lic)
def bark(n=1024, T=1.5):
    w = np.stack([noise(n, 2, 16, 1), noise(n, 2, 16, 2)], -1)*.008; u, v = grid(n); r = np.random.default_rng(4); m = 17; g = []
    for a in range(m):
        for b in range(4): g.append(((a+.5+r.normal(0, .22))/m, ((b+.5*(a % 2)+r.normal(0, .2))/4) % 1))
    g = np.array(g); g[:, 0] %= 1; q0 = (np.stack([u, v], -1)+w) % 1; P = np.concatenate([g+[ox, oy] for ox in (-1, 0, 1) for oy in (-1, 0, 1)]); ids = np.tile(np.arange(len(g)), 9); s = np.array([1, .22]); d, i = cKDTree(P*s).query((q0*s).reshape(-1, 2), k=2, workers=-1); d = d.reshape(n, n, 2); i = ids[i.reshape(n, n, 2)[..., 0]]
    e = sst(.0, .026, d[..., 1]-d[..., 0]); t = r.normal(0, 1, len(g))[i]; f = noise(n, 6, 330, 5, .8, 1., .2); b = noise(n, 2, 30, 6); h = .011*e**.6+.0018*f+.0015*t; A = (1.02+.06*t+.06*f+.04*b)*(.62+.38*e); mo = sst(.8, 1.8, b)*.4
    C3 = tint(A, .5*t); C3 = C3*(1-mo[..., None]*np.array([.12, 0, .22])); save('bark', C3, h, T, .8, .35+.65*e, -.02*f)
def rubbertread(n=512, T=.4):
    u, v = grid(n); K = 8; y = v*K; a = np.abs(u-.5)*2; c = (y+a*1.6) % 1; block = sst(.10, .16, c)*(1-sst(.92, .98, c)); gro = np.ones((n, n))
    for x0 in (.18, .5, .82): gro *= sst(.016, .026, np.abs(u-x0))
    gro *= sst(.004, .012, np.minimum(u, 1-u)); sipe = 1-.35*(1-sst(.03, .06, np.abs((c-.53))))*(np.sin(u*2*np.pi*24)*.0+1); h0 = block*gro; f = noise(n, 60, 250, 1, .3); h = .006*h0*sipe+.0001*f; save('rubbertread', (.80+.25*h0)*(1+.02*f), h, T, .8, .5+.5*h0, .05*h0)

def leaf(n=1024, T=1, S=2):
    """Cutout card: a twig fans out from the bottom centre and carries leaves in depth order. Alpha in the albedo."""
    N = n*S; r = np.random.default_rng(8); im = Image.new('RGB', (N, N), (150, 150, 140)); al = Image.new('L', (N, N), 0); nm = Image.new('RGB', (N, N), (128, 128, 255)); oc = Image.new('L', (N, N), 150); di, da, dn, do = (ImageDraw.Draw(x) for x in (im, al, nm, oc))
    twigs = []; 
    def twig(x, y, a, l, w, depth):
        p = [(x, y)]; k = 9
        for s in range(k): a += r.normal(0, .06)-.02*math.sin(a-math.pi/2); x += math.cos(a)*l/k; y += math.sin(a)*l/k; p.append((x, y))
        twigs.append((p, w)); 
        if depth: 
            for s in range(2, k+1): 
                sd = 1 if s % 2 else -1; twig(*p[s], a+sd*r.uniform(.55, 1.0), l*r.uniform(.42, .6)*(1.1-.05*s), w*.55, depth-1)
        else: leaves.extend([(*p[s], a+(1 if s % 2 else -1)*r.uniform(.4, 1.1), r.uniform(.10, .15)) for s in range(1, k+1, 1) for _ in (0, 1)]); leaves.append((*p[-1], a, .14))
    leaves = []; twig(.5, .02, math.pi/2, .62, 10, 1); twig(.5, .05, math.pi/2+.72, .52, 7, 1); twig(.5, .05, math.pi/2-.72, .52, 7, 1); twig(.5, .10, math.pi/2+.36, .60, 7, 1); twig(.5, .10, math.pi/2-.36, .60, 7, 1); twig(.5, .05, math.pi/2+1.2, .36, 6, 1); twig(.5, .05, math.pi/2-1.2, .36, 6, 1)
    P = lambda x, y: (x*N, (1-y)*N)
    for p, w in twigs:
        for d, c in ((di, (118, 98, 74)), (da, 255), (dn, (128, 128, 255)), (do, 150)): d.line([P(*a) for a in p], fill=c, width=max(int(w*S/2), 3))
    r.shuffle(leaves); L = leaves+[]
    for k, (x, y, a, l) in enumerate(L):
        z = k/len(L); ca, sa = math.cos(a), math.sin(a); l *= r.uniform(.8, 1.15); wd = l*r.uniform(.24, .32); ts = np.linspace(0, 1, 14); prof = np.sin(np.pi*ts**.8)**.9*wd; g = (140+90*z)*r.uniform(.9, 1.08); warm = r.normal(0, 1); bx = x*1.; tilt = r.normal(0, .2, 2); cu = r.uniform(-.25, .25)
        if not (.03 < x+ca*l < .97 and .03 < y+sa*l < .98 and .03 < x < .97): continue
        sp = [(x+ca*l*t-sa*cu*l*t*t, y+sa*l*t+ca*cu*l*t*t) for t in ts]
        for side, sh in ((1, 1.0), (-1, .88)):
            edge = [(px-sa*q0*side, py+ca*q0*side) for (px, py), q0 in zip(sp, prof)]; poly = [P(*s) for s in sp]+[P(*s) for s in edge[::-1]]; c = tuple(int(np.clip(v, 0, 255)) for v in (g*sh*(1+.03*warm), g*sh*1.02, g*sh*(.86-.03*warm))); di.polygon(poly, fill=c); da.polygon(poly, fill=255); do.polygon(poly, fill=int(110+145*z))
            nx_, ny = -sa*side*.45+tilt[0], ca*side*.45+tilt[1]; q1 = math.sqrt(nx_*nx_+ny*ny+1); dn.polygon(poly, fill=(int(127.5+127.5*nx_/q1), int(127.5+127.5*ny/q1), int(127.5+127.5/q1)))
        di.line([P(*s) for s in sp], fill=tuple(int(min(v*1.12, 255)) for v in c), width=S+1)
        for t in range(2, 12, 2):
            for side in (1, -1): px, py = sp[t]; q0 = prof[min(t+1, 13)]*.85; ex, ey = sp[min(t+1, 13)]; di.line([P(px, py), P(ex-sa*q0*side, ey+ca*q0*side)], fill=tuple(int(v*.93) for v in c), width=S)
    f = lambda i: np.asarray(i.resize((n, n), Image.LANCZOS))/255.; A = np.asarray(im)/255.; a = np.asarray(al) > 127
    ix = nd.distance_transform_edt(~a, return_distances=False, return_indices=True); bleed = lambda I: f(Image.fromarray(np.asarray(I)[ix[0], ix[1]])); A = bleed(im); Nn = bleed(nm)*2-1; Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True); O = bleed(oc); alp = f(al); m = alp > .5; A = A*(.8/A[m].mean()); h = O*.01
    save('leaf', np.clip(A, 0, 1), h, T, alpha=np.clip(alp*1.1, 0, 1), N=Nn, ao=O, smooth=.03*(O-.7), hs=O)

ALL = [limestone, plaster, rooftile, tile, concrete, asphalt, paving, brushed, patina, paint, flake, wood, fabric, weave, leather, skin, hair, grass, dirt, rock, bark, rubbertread, leaf]
def sheet(path, names):
    """Contact sheet, each set lit from the upper left, tiled 2x2 to check seams."""
    ims = []
    for t in names:
        A, N, M = (np.asarray(Image.open(f'{OUT}/{t}_{c}.png').resize((256, 256), Image.LANCZOS)).astype(float)/255 for c in 'ANM'); L = np.array([-.5, .5, .7]); L /= np.linalg.norm(L); s = np.clip(((N*2-1)*L).sum(-1), 0, 1)
        c = A[..., :3]*(s*1.15*M[..., 1]+.15)[..., None]; c = c*A[..., 3:]+.15*(1-A[..., 3:]) if A.shape[2] == 4 else c; ims.append(np.tile(c, (2, 2, 1))[:340, :340])
    while len(ims) % 6: ims.append(np.zeros((340, 340, 3)))
    Image.fromarray(to8(np.vstack([np.hstack(ims[i:i+6]) for i in range(0, len(ims), 6)]))).save(path)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); w = [a for a in sys.argv[1:] if not a.startswith('--')]
    for f in ALL:
        if not w or f.__name__ in w: f()
    if '--sheet' in sys.argv: sheet(sys.argv[sys.argv.index('--sheet')+1] if len(sys.argv) > sys.argv.index('--sheet')+1 else os.path.join(OUT, '../../../../../Docs/previews/city_textures.png'), w or [f.__name__ for f in ALL])
