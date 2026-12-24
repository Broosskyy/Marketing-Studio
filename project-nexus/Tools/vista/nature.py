"""Shared sets for the outdoor pictures: groups of plants in several versions, clouds, distant mountains."""
from folk import *

def place_mix(s, ids, Ms, tint=.12, seed=0, base=(1, 1, 1)):
    """Spreads transforms over several models, every one with a slightly different colour."""
    rng = R(seed); Ms = np.asarray(Ms); k = rng.integers(0, len(ids), len(Ms))
    for i, m in enumerate(ids):
        q = Ms[k == i]
        if len(q): s.place(m, q, np.array(base)*rng.uniform(1-tint, 1+tint, (len(q), 1))*rng.uniform(1-tint*.35, 1+tint*.35, (len(q), 3)))
def oaks(s, n=3, detail=1., h=(9, 13), seed=0, **k): return [s.model(broadleaf(seed+i, float(np.interp(i, [0, max(n-1, 1)], h)), .3, .24, .62, 1.3 if detail >= 1 else .9, .15 if detail >= 1 else .3, n1=17 if detail >= 1 else 12, n2=10 if detail >= 1 else 6, n3=8 if detail >= 1 else 4, detail=1.3 if detail >= 1 else .8, **k)) for i in range(n)]
def spruces(s, n=3, detail=1., h=(12, 20), seed=0, **k): return [s.model(conifer(seed+i, float(np.interp(i, [0, max(n-1, 1)], h)), .24, .2, n=150 if detail >= 1 else 70, dense=1.35 if detail >= 1 else .7, **k)) for i in range(n)]
def meadow(s, land, rng, cam, to, keep=None, r=34, n=2600, h=.3, mt='blade', colours=((1, 1, 1), (.98, .85, .3), (.62, .5, .9), (.95, .45, .4)), flower=.2, tint=(1, 1, 1), w=.006):
    """Grass and flowers in front of the camera: fine close by, coarser further out."""
    d = np.array([to[0]-cam[0], to[2]-cam[2]], float); d /= np.linalg.norm(d); g = [s.model(grass(k, 2., 1100, h*(1+.25*k), w, .7, mt)) for k in range(3)]; far = [s.model(grass(7+k, 3.4, 700, h*1.2, w*2.3, .7, mt)) for k in range(2)]; fl = [s.model(flowers(k, 2., 20, h*1.05, colours=(colours[k % len(colours)], colours[(k+1) % len(colours)]))) for k in range(3)]
    def ring(r0, r1, n):
        a = rng.uniform(-1.05, 1.05, n)+math.atan2(d[0], d[1]); q = np.sqrt(rng.uniform(r0**2, r1**2, n)); x, z = cam[0]+np.sin(a)*q, cam[2]+np.cos(a)*q; y = land.y(x, z); k = np.ones(n, bool) if keep is None else rng.random(n) < keep(x, z, y); return x[k], y[k], z[k]
    def tf(x, y, z, a=.8, b=1.25): m = np.stack([T((p, q, t), rng.random()*360, rng.uniform(a, b)) for p, q, t in zip(x, y-.03, z)]) if len(x) else np.zeros((0, 4, 4)); return m
    place_mix(s, g, tf(*ring(.3, r, n)), .1, 1, tint); place_mix(s, far, tf(*ring(r*.8, r*4, int(n*2.2))), .1, 2, tint); q = ring(.8, r*1.6, int(n*flower)); 
    if flower: place_mix(s, fl, tf(*q), .05, 3)
def massif(s, mt, zc, h, width, depth, seed=0, n=(420, 150), base=0, scale=1/900., power=1.3, xc=0, yaw=0, lift=None, snow=None):
    """Mountain range as an own mesh: ridge noise, falling off to all sides."""
    x = np.linspace(-width/2, width/2, n[0]); z = np.linspace(-depth/2, depth/2, n[1]); X, Z = np.meshgrid(x, z); q = nfbm(X*scale+seed*7.7, Z*scale, 0, 7, seed, .52, True); w = nfbm(X*scale*.45+seed*3, Z*scale*.45, 0, 3, seed+5); e = np.clip(1-np.abs(Z/(depth/2)), 0, 1)**.8*np.clip((1-np.abs(X/(width/2)))*4, 0, 1)**.7; Y = base-30+(h+30)*e*(q**power*.75+w*.45)*(1 if lift is None else lift(X/(width/2))); C = np.zeros(X.shape+(4,)); g = np.hypot(np.gradient(Y, x, axis=1), np.gradient(Y, z, axis=0)); sn = h*.5 if snow is None else snow; C[..., 0] = smooth(sn*.75, sn*.35, Y+(w-.5)*h*.3); C[..., 3] = smooth(sn*.8, sn*1.15, Y+(q-.5)*h*.25)*smooth(1.25, .75, g); return s.add(mt, grid_mesh(X, Y, Z, np.stack([X, Z], 2), C), T((xc, 0, zc), yaw))
def cumulus(cover=.45, lo=900, hi=2300, size=1700, dens=.004): return dict(c0=(lo, hi, cover, size), c0b=(dens, .12, 0, 1))
def birds(s, at, n=9, spread=18, span=1.1, col=(.15, .14, .14), seed=0, yaw=60): rng = R(seed); [s.place(bird(span, rng.uniform(-.1, .75), k, col), T(np.array(at)+rng.normal(0, 1, 3)*[spread, spread*.3, spread*.6], yaw+rng.normal(0, 14), rng.uniform(.85, 1.15), rng.normal(0, 6), rng.normal(0, 14))) for k in range(n)]
def woods(s, kinds=('leaf', 'leafdark'), h=(8, 12), n=5, seed=0): return [s.model(fartree(seed+k, float(np.interp(k, [0, n-1], h)), float(np.interp(k, [0, n-1], h))*.42, kinds[k % len(kinds)])) for k in range(n)]
def farfirs(s, green='needle', h=(11, 19), n=3, seed=0, snow=0): return [s.model(conifer(seed+k, float(np.interp(k, [0, max(n-1, 1)], h)), .22, .2, green, n=62, dense=.75, snow=snow)) for k in range(n)]
