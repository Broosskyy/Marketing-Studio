"""Ground of Harrenmark: tiles with three levels, distant rim with mountains, water, the map texture for the ground shader and the grid for the grass."""
from nxo import *
from scipy.ndimage import gaussian_filter
from PIL import Image
X0, Z0, SIZE, TILE = -640., -200., 1280., 128.
SQUARE = [(-8.6, -4), (8.6, -4), (9.2, 12), (9.0, 27), (4, 33), (-8.4, 33), (-9.2, 12)]   # market, in its own axes
def poly_d(x, z, P):
    """Signed distance to a polygon, negative inside."""
    P = np.asarray(P, float); d = np.full(np.shape(x), 1e9); ins = np.zeros(np.shape(x), bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b-a; t = np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/(e @ e), 0, 1); d = np.minimum(d, np.hypot(x-a[0]-e[0]*t, z-a[1]-e[1]*t)); c = (a[1] > z) != (b[1] > z); ins ^= c & (x < (b[0]-a[0])*(z-a[1])/np.where(b[1] == a[1], 1e-9, b[1]-a[1])+a[0])
    return np.where(ins, -d, d)
def cobble_d(x, z):
    b = roads_d(x, z, [n for n, r in ROADS.items() if r['kind'] == 'cobble']); b = np.minimum(b, poly_d(x, z, [M(*p) for p in SQUARE])); g = put(CH, CASTLE_YAW, 5, -24); b = np.minimum(b, np.hypot(x-CH[0], z-CH[1])-24); s = ROADS['road_castle']['line']; b = np.minimum(b, np.where(np.hypot(x-g[0], z-g[1]) < 26, s.near(x, z)[0]-2.6, 99)); return b
def path_d(x, z):
    b = roads_d(x, z, [n for n, r in ROADS.items() if r['kind'] == 'dirt']); w = (nfbm(x/7, z/7, 0, 3, 51)-.5)*1.6; b = np.minimum(b, np.hypot(x, z+27)-9)
    for c in CAMPS: b = np.minimum(b, np.hypot(x-c[0], z-c[1])-5.5)
    return np.minimum(b+w*.7, np.minimum(np.hypot(x-GLADE[0], z-GLADE[1])-3+w, np.hypot(x-MILL[0], z-MILL[1])-9+w*2))
def yards(x, z):
    """Trodden earth between the houses, 0..1."""
    return smooth(72, 56, town_d(x, z)+16*(nfbm(x/12, z/12, 0, 3, 61)-.5))*(.25+.75*smooth(.36, .50, nfbm(x/9, z/9, 0, 3, 62)))
def map_texture(n=1024):
    x, z = np.meshgrid(X0+(np.arange(n)+.5)/n*SIZE, Z0+(np.arange(n)+.5)/n*SIZE); e = lambda d, r=4.: np.clip(.5-d/(2*r), 0, 1); c, lim = crop(x, z); w = np.where(c == 1, -lim, 9); k = np.where((c == 2), -lim, 9); w = gaussian_filter(np.clip(w, -9, 9), .7); k = gaussian_filter(np.clip(k, -9, 9), .7)
    A = np.stack([np.maximum(e(path_d(x, z)), yards(x, z)*.62), e(cobble_d(x, z)), e(w), e(k)], 2); Image.fromarray(np.round(A[::-1]*255).astype(np.uint8)).save(RES+'/Textures/harren_map_M.png', optimize=True); print('map texture')
def grass_bytes(n=1024):
    a = np.arange(n)/(n-1); x, z = np.meshgrid(X0+a*SIZE, Z0+a*SIZE); y = height(x, z); d = RIVER.near(x, z)[0]; c, lim = crop(x, z); k = np.zeros(x.shape, np.uint8); m = np.ones(x.shape); path = np.minimum(path_d(x, z), cobble_d(x, z)); town = town_d(x, z); f = nfbm(x/26, z/26, 0, 3, 71)
    k[f > .585] = 2; k[(c == 3)] = 2; k[c == 1] = 1; m = np.where(c == 1, smooth(0, .8, lim), m); m = np.where(c == 3, .85, m); k[c == 2] = 255; reed = (y > -.55) & (y < .75) & ((d < 24) | (np.hypot(x-MOOR[0], z-MOOR[1]) < 84)) & (nfbm(x/11, z/11, 0, 2, 72) > .47); k[reed] = 3
    gz, gx = np.gradient(y, SIZE/(n-1)); s = np.hypot(gx, gz); m = m*smooth(1.1, .75, s)*smooth(0, 1.2, path); m = np.where(k == 3, .9, m); m = m*np.where(k == 1, 1, 1-.75*wood(x, z)); m = m*(1-.93*smooth(66, 56, town)); k[(y < .12) & (k != 3)] = 255; k[m < .04] = 255; m = np.where((k == 0) | (k == 2), m*(.55+.45*smooth(.3, .6, nfbm(x/17, z/17, 0, 3, 73))), m)
    k[np.hypot(x-CH[0], z-CH[1]) < 33] = 255; m[k == 255] = 0; o = RES+'/Data/harren_ground.bytes'; open(o, 'wb').write(y.astype('<f4').tobytes()+k.tobytes()+np.round(np.clip(m, 0, 1)*255).astype(np.uint8).tobytes()); print('grass grid', {i: round(float((k == i).mean()), 3) for i in (0, 1, 2, 3, 255)}); return y

def surface(x, z, e=1.):
    y = height(x, z); n = np.stack([height(x-e, z)-height(x+e, z), np.full(x.shape, 2*e), height(x, z-e)-height(x, z+e)], -1); return y, n/np.linalg.norm(n, axis=-1, keepdims=True)
def colours(x, z, y):
    """R shade, G forest floor, B dryness, A spare. The hollows of the land are a little darker."""
    c = np.ones(x.shape+(4,), np.float32); c[..., 1] = np.clip(wood(x, z), 0, 1); c[..., 2] = np.clip(.5+1.6*(nfbm(x/70, z/70, 0, 3, 81)-.5), 0, 1); c[..., 3] = 0; return c
def grid(x, z, y, n, c, ox, oz, uvof=None):
    a, b = x.shape; i = np.arange(a-1)[:, None]*b+np.arange(b-1); f = np.concatenate([np.stack([i, i+b, i+b+1], 2).reshape(-1, 3), np.stack([i, i+b+1, i+1], 2).reshape(-1, 3)]); return Mesh(np.stack([x-ox, y, z-oz], 2).reshape(-1, 3), f, n.reshape(-1, 3), np.stack([(x-X0)/SIZE, (z-Z0)/SIZE], 2).reshape(-1, 2), c.reshape(-1, 4))
def skirt(x, z, y, n, c, ox, oz, drop):
    """Rim of a tile that hangs down and hides the gap to a neighbour of another level."""
    out = []
    for s in ((slice(0, 1), slice(None)), (slice(-1, None), slice(None)), (slice(None), slice(0, 1)), (slice(None), slice(-1, None))):
        q = [v[s].reshape(-1, *v.shape[2:]) for v in (x, z, y, n, c)]; X, Z, Y_, N, C = [np.stack([v, v], 0) for v in q]; Y_ = Y_-np.array([[0.], [drop]]); m = grid(X, Z, Y_, N, C, ox, oz); m.f = np.concatenate([m.f, m.f[:, ::-1]]); out.append(m)
    return join(out)
def tiles(only=None):
    r = []; N = int(SIZE/TILE)
    for i in range(N):
        for k in range(N):
            ox, oz = X0+TILE*(i+.5), Z0+TILE*(k+.5); name = f'land_{i}_{k}'; r.append((name, ox, oz))
            if only is not None and name not in only: continue
            inside = abs(ox) < 390 and -130 < oz < 900; fine = abs(ox-125) < 140 and 240 < oz < 500; step = 1 if fine else 2 if inside else 4; g = np.linspace(-TILE/2, TILE/2, int(TILE/step)+1); x, z = np.meshgrid(ox+g, oz+g); y, n = surface(x, z); c = colours(x, z, y); L = []
            q = height(x+0, z)  # shade: hollows against the smooth land around them
            pad = np.linspace(-TILE/2-16, TILE/2+16, 81); px, pz = np.meshgrid(ox+pad, oz+pad); s = gaussian_filter(height(px, pz), 4)[(slice(10, 71),)*2]; from scipy.ndimage import zoom; s = zoom(s, (len(g)/61,)*2, order=1); c[..., 0] = np.clip(1-np.maximum(s-q, 0)*.16, .45, 1)
            for j, st in enumerate((1, 4 if step == 2 else 8 if step == 1 else 2, 16 if step == 2 else 32 if step == 1 else 8)):
                a = (slice(None, None, st),)*2; L.append(Model(('harren_ground', join([grid(x[a], z[a], y[a], n[a], c[a], ox, oz), skirt(x[a], z[a], y[a], n[a], c[a], ox, oz, (.8, 2.5, 6)[j])]))))
            write(name, L, rays=0, keepc=True, collide0=True, base='terrain')
    return r
def far_height(x, z):
    """Land outside the grid: goes on, then the mountains."""
    y = height(x, z); d = np.hypot(x, z-440); a = np.arctan2(x, z-440); q = nfbm(x/620+7.7, z/620, 0, 7, 3, .52, True); w = nfbm(x/1500+3, z/1500, 0, 3, 8); peak = .55+.75*np.exp(-((a+.16)/.20)**2)+.35*np.exp(-((a-1.1)/.3)**2)+.25*np.exp(-((a+1.5)/.35)**2); lift = smooth(900, 1900, d)*(1-.5*smooth(2100, 2500, d)); r = 1-np.abs(2*nfbm(x/260+3.1, z/260, 0, 5, 9, .5)-1); return y+((560*q**1.6+150*w)*peak*1.15+(r-.72)*230*(.35+.65*peak))*lift
def rim():
    """One closed ring around the grid, cells grow outwards. Ends behind the view."""
    n = 384; t = np.linspace(-1, 1, n//4+1)[:-1]; o = np.ones_like(t); S = np.concatenate([np.stack([t, -o], 1), np.stack([o, t], 1), np.stack([-t, o], 1), np.stack([-o, -t], 1)]); S = np.concatenate([S, S[:1]]); P = []
    for k in range(56): e = (k/55)**1.35; ci = S/np.linalg.norm(S, axis=1, keepdims=True); r = 640+e*1800; P.append(np.where(e < .001, S*640, (S*(1-smooth(0, .35, e))[..., None]+ci*1.12*smooth(0, .35, e)[..., None])*r))
    P = np.array(P); x, z = P[..., 0], P[..., 1]+Z0+SIZE/2; y = far_height(x, z); y[0] -= .35; dx = 6; nn = np.stack([far_height(x-dx, z)-far_height(x+dx, z), np.full(x.shape, 2.*dx), far_height(x, z-dx)-far_height(x, z+dx)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); c = colours(x, z, y); c[..., 1] = np.where(np.hypot(x, z-440) < 1500, c[..., 1], 0); c[..., 3] = smooth(900, 1200, np.hypot(x, z-440)); m = grid(x, z, y, nn, c, 0, 0); write('rim', [Model(('harren_ground', m))], rays=0, keepc=True, base='terrain')
def water():
    L = RIVER; s = np.arange(0, L.L, 7.); P = np.array([L.at(a) for a in s]); D = np.array([L.dir(a) for a in s]); N = np.stack([-D[:, 1], D[:, 0]], 1); o = np.array([-34, -20, -10, 0, 10, 20, 34.]); x = P[:, :1]+N[:, :1]*o; z = P[:, 1:]+N[:, 1:]*o; c = np.ones(x.shape+(4,)); n = np.zeros(x.shape+(3,)); n[..., 1] = 1; k = np.hypot(x, z-440).min(1) < 1300; m = grid(x[k], z[k], 0*x[k], n[k], c[k], 0, 0); q = np.linspace(-88, 88, 23); a, b = np.meshgrid(MOOR[0]+q, MOOR[1]+q); n = np.zeros(a.shape+(3,)); n[..., 1] = 1; p = grid(a, b, 0*a, n, np.ones(a.shape+(4,)), 0, 0); f = np.hypot(p.v[:, 0]-MOOR[0], p.v[:, 2]-MOOR[1]) < 90; p.f = p.f[f[p.f].all(1)]
    # The strip is the river, the disc is the moor. They do not overlap: the river lies 60 m off.
    dr = RIVER.near(p.v[:, 0], p.v[:, 2])[0]; p.f = p.f[(dr > 36)[p.f].all(1)]; write('water', [Model(('harren_water', join([m, p])))], rays=0, keepc=True)
if __name__ == '__main__':
    import time; t = time.time(); some = [q for q in sys.argv[1:] if q.startswith('land_')]   # names of tiles: only these
    if some: tiles(some); sys.exit()
    map_texture(); rim()
    if 'quick' not in sys.argv: grass_bytes(); water(); tiles()
    print('ground', round(time.time()-t), 's')
