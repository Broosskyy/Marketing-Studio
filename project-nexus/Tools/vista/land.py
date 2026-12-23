"""Ground: height fields as meshes that are fine near the camera, scattering, water sheets, cliffs."""
from build import *

class Land:
    """h(x, z) gives the height, mask(x, z, y, slope) the vertex colours (grass, path, wet, extra)."""
    def __init__(s, h, mask=None): s.h = h; s.mask = mask
    def y(s, x, z): return s.h(np.asarray(x, float), np.asarray(z, float))
    def normal(s, x, z, e=.5): return norm(np.stack([s.y(x-e, z)-s.y(x+e, z), np.full(np.shape(x), 2*e), s.y(x, z-e)-s.y(x, z+e)], -1))
    def mesh(s, centre=(0, 0), R_=800, n=900, power=2.6, near=.06):
        """Square sheet whose cells grow with the distance from centre. Kept on disk, recognised by samples of the height and the mask."""
        import hashlib, os, pickle; q = np.random.default_rng(5).uniform(-1, 1, (2, 4000)); q = np.sign(q)*np.abs(q)**2*R_; yy = s.y(q[0]+centre[0], q[1]+centre[1]); mm = [] if s.mask is None else [np.broadcast_to(np.asarray(v, float), yy.shape) for v in s.mask(q[0]+centre[0], q[1]+centre[1], yy, 1-0*yy)]; key = hashlib.sha1(repr((centre, R_, n, power, near)).encode()+yy.astype(np.float32).tobytes()+b''.join(v.astype(np.float32).tobytes() for v in mm)).hexdigest()[:20]; fn = os.path.dirname(os.path.abspath(__file__))+f'/out/cache/land_{key}.pkl'
        if os.path.exists(fn): return pickle.load(open(fn, 'rb'))
        t = np.linspace(-1, 1, n); a = np.sign(t)*(near*np.abs(t)+(1-near)*np.abs(t)**power)*R_; X, Z = np.meshgrid(a+centre[0], a+centre[1]); Y = s.y(X, Z); gx = np.gradient(Y, axis=1)/np.gradient(X, axis=1); gz = np.gradient(Y, axis=0)/np.gradient(Z, axis=0); N = norm(np.stack([-gx, np.ones_like(Y), -gz], 2)); C = np.zeros(X.shape+(4,), np.float32); C[..., 0] = 1
        if s.mask is not None: C = np.stack([np.broadcast_to(np.asarray(q, float), X.shape) for q in s.mask(X, Z, Y, N[..., 1])], 2)
        m = grid_mesh(X, Y, Z, np.stack([X, Z], 2), np.clip(C, 0, 1)); m.n = N.reshape(-1, 3).astype(np.float32); os.makedirs(os.path.dirname(fn), exist_ok=True); pickle.dump(m, open(fn, 'wb'), 4); return m
    def scatter(s, rng, n, area, keep=None, scale=(.8, 1.2), lean=.0, sink=0., yaw=True, slope=None, mind=0):
        """n random places in area (x0, x1, z0, z1). keep(x, z, y) -> probability. Returns transforms."""
        x = rng.uniform(area[0], area[1], n); z = rng.uniform(area[2], area[3], n); y = s.y(x, z); k = np.ones(n, bool)
        if keep is not None: k &= rng.random(n) < keep(x, z, y)
        if slope is not None: k &= s.normal(x, z)[:, 1] > slope
        x, y, z = x[k], y[k], z[k]
        if mind: # drop neighbours that stand too close
            from scipy.spatial import cKDTree; P = np.stack([x, z], 1); pr = cKDTree(P).query_pairs(mind, output_type='ndarray') if len(P) else np.zeros((0, 2), int); bad = np.zeros(len(P), bool)
            for a, b in pr:
                if not bad[a]: bad[b] = True
            x, y, z = x[~bad], y[~bad], z[~bad]
        n = len(x); a = rng.random(n)*2*pi if yaw else np.zeros(n); q = rng.uniform(*scale, n); c, d = np.cos(a), np.sin(a); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; up = np.tile([0., 1, 0], (n, 1))
        if lean: up = norm(up*(1-lean)+s.normal(x, z)*lean)
        f = np.stack([d, np.zeros(n), c], 1); r = norm(np.cross(up, f)); f = np.cross(r, up); M[:, :3, 0] = r*q[:, None]; M[:, :3, 1] = up*q[:, None]; M[:, :3, 2] = f*q[:, None]; M[:, :3, 3] = np.stack([x, y-sink, z], 1); return M
    def on(s, x, z, yaw=0, sc=1, dy=0): return T((x, float(s.y(x, z))+dy, z), yaw, sc)
def norm(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def sheet(y=0., centre=(0, 0), R_=800, n=300, land=None, foam=0., power=2.2, box_=None):
    """Water level. With land: foam (alpha) where the ground is close under the surface."""
    if box_: X, Z = np.meshgrid(np.linspace(box_[0], box_[1], n), np.linspace(box_[2], box_[3], n))
    else: t = np.linspace(-1, 1, n); a = np.sign(t)*(.06*np.abs(t)+.94*np.abs(t)**power)*R_; X, Z = np.meshgrid(a+centre[0], a+centre[1])
    C = np.zeros(X.shape+(4,), np.float32); C[..., :3] = 1
    if land is not None and foam: d = y-land.y(X, Z); C[..., 3] = foam*smooth(1.6, .1, d)*smooth(-.8, 0., d)
    m = grid_mesh(X, np.full(X.shape, float(y)), Z, np.stack([X, Z], 2), C); m.n[:] = (0, 1, 0); return m
def segd(x, z, pts):
    """Distance to a polyline and position along it (0..n-1)."""
    best = np.full(np.shape(x), 1e9); at = np.zeros(np.shape(x))
    for k in range(len(pts)-1):
        a, b = np.array(pts[k], float), np.array(pts[k+1], float); d = b-a; t = np.clip(((x-a[0])*d[0]+(z-a[1])*d[1])/(d @ d), 0, 1); q = np.hypot(x-a[0]-d[0]*t, z-a[1]-d[1]*t); c = q < best; best = np.where(c, q, best); at = np.where(c, k+t, at)
    return best, at
def curve(pts, n=12):
    """Smooth line through points."""
    p = np.asarray(pts, float); q = np.concatenate([p[:1]*2-p[1:2], p, p[-1:]*2-p[-2:-1]]); out = []
    for k in range(1, len(q)-2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = q[k-1:k+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(out+[p[-1:]])
def cliffrock(k, seed, s, layers=.12, mt='rock'):
    """Big weathered block with ledges."""
    m = rock(k, seed, s, .3, False, 14); v = m.v; y = v[:, 1]; q = np.floor(y/(layers*s[1])+nfbm(v[:, 0]/s[0]*3, v[:, 2]/s[2]*3, 0, 2, seed)*1.5); f = 1+.08*(vnoise(q*3.1+seed, 0*q)-.5)*2; v[:, 0] *= f; v[:, 2] *= f; return Mesh(v, m.f)
def pillar(h, r, seed=0, seg=96, rows=150, taper=.35, waist=.2, top=1.1, rough=.5, flat=0.):
    """Rock column with ledges and cracks, e.g. over a sea of clouds."""
    t = np.linspace(0, 1, rows)[:, None]; a = np.linspace(0, 2*pi, seg+1)[None]; c, d = np.cos(a), np.sin(a); y = h*t; g = r*(1+taper*(1-t)**1.6-waist*np.sin(t*pi)**2+(top-1)*smooth(.8, 1, t)); n = nfbm(c*1.4+seed*5, d*1.4+0*y, y/r*.55, 5, seed)+.35*(nfbm(c*4+seed, d*4+0*y, y/r*.9, 4, seed+3)-.5); led = vnoise(y/r*1.7+n*1.5, 0*a+seed*3.3); led2 = np.round(led*5)/5; f = g*(1+rough*(n-.5)*1.5+.14*(led2-.5)); f = f*(1-.96*np.maximum(0, (t-.985)/.015)**2) if not flat else f
    X, Z = c*f, d*f; Y = y+0*a+(nfbm(c*2+seed, d*2, 0, 3, seed)-.5)*r*.35*t**6; return grid_mesh(X, Y, Z)
