"""Skin, eye and hair textures, painted from positions on the real surface instead of flat pictures."""
import numpy as np
from scipy import ndimage as ndi
import human as H

_rng = np.random.default_rng(5)
_GRID = _rng.random((64, 64, 64)).astype(np.float32)


def noise(p, freq, seed=0):
    """Smooth value noise in 0..1 with features of 1/freq metres."""
    q = np.asarray(p)*freq+seed*17.31
    return ndi.map_coordinates(_GRID, q.reshape(-1, 3).T, order=1, mode='grid-wrap').reshape(q.shape[:-1])


def fbm(p, freq, seed=0, octaves=4):
    s, a, t = 0, 1., 0
    for i in range(octaves):
        s = s+a*noise(p, freq*2**i, seed+i*3.7)
        t += a
        a *= .55
    return s/t


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def mix(a, b, k):
    return a+(np.asarray(b, np.float32)-a)*np.asarray(k)[..., None]


def head_uv(uv):
    """Head patch of the base UVs spread over a full texture, with the face enlarged."""
    p = np.stack([(uv[..., 0]-.632)/.37, (uv[..., 1]-.143)/.68], -1)
    c = np.array([.66, .50])
    d = p-c
    ax = np.maximum(np.where(d[..., 0] > 0, 1-c[0], c[0]), 1e-6)
    ay = np.maximum(np.where(d[..., 1] > 0, 1-c[1], c[1]), 1e-6)

    def warp(t):
        s = np.sign(t)
        a = np.clip(np.abs(t), 0, 1)
        return s*(1-(1-a)**2.05)*.985
    out = np.stack([c[0]+warp(d[..., 0]/ax)*ax, c[1]+warp(d[..., 1]/ay)*ay], -1)
    return np.clip(out*.984+.008, 0, 1)


def raster(uv, faces, size):
    """For quads with uv per corner: (texel rows, cols, face index, triangle half, barycentric)."""
    tri = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])*size
    n = len(uv)
    idx = np.full((size, size), -1, np.int32)
    bary = np.zeros((size, size, 3), np.float32)
    for t, (a, b, c) in enumerate(tri):
        d = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d) < 1e-9:
            continue
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)-.5).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)+.5).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size-1), min(y1, size-1)
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5)
        l0 = ((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d
        l1 = ((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d
        l2 = 1-l0-l1
        m = (l0 >= -.02) & (l1 >= -.02) & (l2 >= -.02)
        if m.any():
            r, k = np.nonzero(m)
            idx[r+y0, k+x0] = t
            bary[r+y0, k+x0] = np.stack([l0[m], l1[m], l2[m]], -1)
    return idx, bary, n


class Canvas:
    """Texture space of a face set: positions, normals and original UVs per texel."""

    def __init__(self, v, faces, uv, size):
        self.size = size
        idx, bary, n = raster(uv, faces, size)
        self.on = idx >= 0
        t = idx[self.on]
        b = bary[self.on]
        f = H.F[faces]
        ft = H.FT[faces]
        T = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])[t]
        TT = np.concatenate([ft[:, [0, 1, 2]], ft[:, [0, 2, 3]]])[t]
        self.p = (v[T]*b[..., None]).sum(1)
        nr = H.normals(v, H.F[H.faces('body')])
        self.n = (nr[T]*b[..., None]).sum(1)
        self.n /= np.maximum(np.linalg.norm(self.n, axis=1, keepdims=True), 1e-9)
        self.uv = (H.UV[TT]*b[..., None]).sum(1)
        self.fill = ndi.distance_transform_edt(~self.on, return_distances=False, return_indices=True)

    def mask(self, name):
        m = H.DATA['mask_'+name].astype(np.float32)/255
        return ndi.map_coordinates(m, [(1-self.uv[:, 1])*1024-.5, self.uv[:, 0]*1024-.5], order=1, mode='nearest')

    def image(self, values):
        """Back to an image (top row first) with the borders filled."""
        values = np.asarray(values, np.float32)
        out = np.zeros((self.size, self.size)+values.shape[1:], np.float32)
        out[self.on] = values
        return out[self.fill[0], self.fill[1]][::-1]


def normal_map(canvas, height, strength=1.):
    """Tangent space normal map from a height in metres per texel."""
    h = canvas.image(height)[::-1]
    P = canvas.image(canvas.p)[::-1]
    du = np.linalg.norm(np.roll(P, -1, 1)-np.roll(P, 1, 1), axis=-1)
    dv = np.linalg.norm(np.roll(P, -1, 0)-np.roll(P, 1, 0), axis=-1)
    gu = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/np.maximum(du, 5e-5)
    gv = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/np.maximum(dv, 5e-5)
    n = np.stack([-gu*strength, -gv*strength, np.ones_like(gu)], -1)
    n[..., :2] = np.clip(n[..., :2], -1.2, 1.2)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (n*.5+.5)[::-1]


def marks(v):
    """Landmarks of the face, right side (+X)."""
    m = dict(eye=v[H.JOINTS_ALL['joint-r-eye']].mean(0))
    m['upper'] = v[H.JOINTS_ALL['joint-r-upperlid']].mean(0)
    m['lower'] = v[H.JOINTS_ALL['joint-r-lowerlid']].mean(0)
    m['mouth'] = v[H.JOINTS_ALL['joint-mouth']].mean(0)
    body = v[:13380]
    face = body[(np.abs(body[:, 0]) < .012) & (body[:, 2] > m['mouth'][2]) & (body[:, 2] < m['eye'][2])]
    m['nose'] = face[np.argmax(face[:, 1])]
    chin = body[(np.abs(body[:, 0]) < .01) & (body[:, 2] < m['mouth'][2]-.02) & (body[:, 2] > m['mouth'][2]-.07)]
    m['chin'] = chin[np.argmax(chin[:, 1])]
    return m


def brow_strokes(m, look, seed=3):
    """Hairs of one eyebrow in the front plane (x, z): start, end, width."""
    rng = np.random.default_rng(seed)
    e = m['eye']
    up, thick, arch = look.get('brow_up', .0185), look.get('brow_thick', 1.), look.get('brow_arch', 1.)
    out = []
    n = int(420*thick)
    for i in range(n):
        t = (i+.5)/n
        x = e[0]-.0165+.0385*t
        z = e[2]+up+arch*(.0055*np.sin(min(t*1.25, 1)*np.pi*.72)-.0065*max(0, t-.6)/.4)
        w = .0044*thick*(.62+.7*np.sin(min(t*1.3+.12, 1)*np.pi))*(1-.80*smooth(.30, 1.05, t))
        o = rng.uniform(-1, 1)
        a = np.radians(58-52*smooth(0, .38, t)-12*t)+o*-.34+rng.normal(0, .13)
        L = (.0048+.0030*rng.random())*(.8+.35*t)
        s = np.array([x+rng.normal(0, .0006), z+o*w])
        out.append((s, s+np.array([np.cos(a), np.sin(a)])*L, .00026+.00014*rng.random()))
    return out


def head_skin(canvas, v, look):
    """Colour (sRGB 0..1), height (m), roughness and thickness maps of a head."""
    p, n = canvas.p, canvas.n
    m = marks(v)
    base = np.array(look['skin'], np.float32)
    dark = 1-base.mean()
    c = np.repeat(base[None], len(p), 0)
    x = np.abs(p[:, 0])
    e = m['eye']
    front = smooth(-.01, .05, p[:, 1]-e[1]+.05)
    lum = fbm(p, 55, 1)-.5
    c = c*(1+.10*lum[:, None])
    red = np.array([1.03, .80, .76], np.float32)
    yellow = np.array([1.02, .99, .88], np.float32)
    k = np.clip(fbm(p, 90, 2)-.42, 0, 1)*1.2
    c = mix(c, c*red, k*.5)
    c = mix(c, c*yellow, np.clip(fbm(p, 28, 9)-.45, 0, 1)*.9)

    def spot(at, r, soft=1.):
        d = np.sqrt((((np.stack([x, p[:, 1], p[:, 2]], -1)-np.array(at))/np.array(r))**2).sum(1))
        return smooth(1, 1-soft, d)
    blush = look.get('blush', .5)
    c = mix(c, c*np.array([1.06, .74, .70]), spot((e[0]+.012, e[1]+.004, m['nose'][2]+.004), (.034, .05, .026))*.62*blush)
    c = mix(c, c*np.array([1.05, .76, .72]), spot((0, m['nose'][1], m['nose'][2]), (.017, .024, .016))*.55*blush)
    c = mix(c, c*np.array([1.05, .82, .80]), spot((0, m['chin'][1], m['chin'][2]), (.022, .03, .016))*.35*blush)
    ear = canvas.mask('ears')
    c = mix(c, c*np.array([1.05, .74, .70]), ear*.5)
    # shade around the eyes: slightly cooler and darker, warm crease above
    c = mix(c, c*np.array([.86, .77, .79]), spot((e[0]-.003, e[1]+.012, e[2]-.0135), (.019, .03, .0085))*look.get('tired', .34))
    c = mix(c, c*np.array([.88, .70, .66]), spot((e[0], e[1]+.012, e[2]+.0095), (.021, .03, .0088))*.26)
    # lips
    lips = canvas.mask('lips')
    lip = np.array(look.get('lips', base*np.array([.93, .60, .60])), np.float32)
    mz = m['mouth'][2]
    crease = np.exp(-((p[:, 2]-mz)/.0016)**2)*lips
    lc = lip*(1+.16*(fbm(p*np.array([1, 1, .18]), 520, 4)-.5))[:, None]
    lc = mix(lc, lc*.45, crease)
    c = mix(c, lc, smooth(.25, .8, lips)*look.get('lip_strength', .85))
    # inner lids and tear duct are pink
    lid = canvas.mask('eyelids')
    d_eye = np.linalg.norm(np.stack([x, p[:, 1], p[:, 2]], -1)-e, axis=1)
    c = mix(c, np.array([.72, .42, .38])*(.55+.6*base.mean()), smooth(.0142, .0128, d_eye)*.75*(d_eye < .03))
    # liner along the lid edge
    line = look.get('liner', .35)
    rim = smooth(.0158, .0143, d_eye)*(p[:, 2] > e[2]-.0010)
    c = mix(c, np.array([.10, .06, .05]), np.clip(rim*line, 0, 1))
    if look.get('shadow') is not None:
        c = mix(c, look['shadow'], spot((e[0]+.003, e[1]+.012, e[2]+.0085), (.022, .03, .0105))*.45*(d_eye > .0135))
    # freckles
    fr = look.get('freckles', 0)
    if fr > 0:
        cell = p*300
        q = np.floor(cell).astype(int)
        hsh = _GRID[q[:, 0] % 64, q[:, 1] % 64, q[:, 2] % 64]
        cen = np.stack([_GRID[(q[:, 0]+i*7) % 64, (q[:, 1]+i*13) % 64, (q[:, 2]+i*29) % 64] for i in (1, 2, 3)], -1)*.5+.25
        d = np.linalg.norm(cell-q-cen, axis=1)
        zone = np.maximum(spot((e[0]*.9, m['nose'][1]-.03, m['nose'][2]+.012), (.045, .07, .022)), spot((0, m['nose'][1], m['nose'][2]+.012), (.02, .03, .022)))
        c = mix(c, c*np.array([.80, .66, .58]), smooth(.36, .10, d)*(hsh > .50)*(.4+hsh)*zone*fr*front)
    # beard shadow and short beard
    beard = look.get('beard', 0)
    zone = smooth(m['nose'][2]-.004, m['nose'][2]-.014, p[:, 2])*smooth(m['chin'][2]-.055, m['chin'][2]-.035, p[:, 2]+(.02*smooth(.02, .06, x)))*(1-smooth(.25, .6, lips))
    side = smooth(e[2]-.004, e[2]-.020, p[:, 2])*smooth(.046, .060, x)*(p[:, 1] > e[1]-.095)*smooth(e[1]-.095, e[1]-.075, p[:, 1])
    zone = np.clip(np.maximum(zone*smooth(.0, .018, np.abs(p[:, 2]-mz)+x*.4+.004), side), 0, 1)*(1-ear)
    zone = zone*(1-spot((e[0]+.006, e[1]+.01, m['nose'][2]-.004), (.026, .05, .020)))
    grain = noise(p, 900, 7)
    hairc = np.array(look.get('brow', (.16, .10, .07)), np.float32)
    if beard > 0:
        c = mix(c, hairc*1.1, np.clip(zone*(beard*1.25-grain*.75), 0, 1)*.85)
    height = (fbm(p, 1500, 11, 2)-.5)*.00009+(fbm(p, 420, 12, 3)-.5)*.00014
    height = height*(1-lips)+lips*(fbm(p*np.array([1, 1, .15]), 620, 14, 2)-.5)*.0003
    # wrinkles of older people
    old = look.get('old', 0)
    if old > 0:
        height -= old*.0006*np.abs(np.sin((p[:, 2]+.004*np.sin(p[:, 0]*70))*420))**6*spot((0, e[1]+.02, e[2]+.052), (.05, .06, .026))
        crow = np.abs(np.sin(np.arctan2(p[:, 2]-e[2], x-e[0]-.014)*11))**6
        height -= old*.0006*crow*spot((e[0]+.030, e[1]-.004, e[2]), (.018, .03, .018))
        c = c*(1-.10*old*np.clip(fbm(p, 160, 21)-.45, 0, 1)[:, None]*2)
    rough = .50+.10*(fbm(p, 200, 15)-.5)-.10*spot((0, m['nose'][1]-.01, e[2]+.02), (.03, .06, .06))-.20*lips+.10*np.clip(zone*beard, 0, 1)
    # eyebrows, hair by hair
    near = (np.abs(p[:, 2]-e[2]-.022) < .022) & (x < e[0]+.032) & (p[:, 1] > e[1]-.012)
    q = np.stack([x[near], p[near, 2]], -1)
    a = np.zeros(len(q), np.float32)
    for s, t, w in brow_strokes(m, look):
        d = t-s
        u = np.clip(((q-s)@d)/(d@d), 0, 1)
        dist = np.linalg.norm(q-s-u[:, None]*d, axis=1)
        a = np.maximum(a, smooth(w*1.55*(1.05-.75*u), w*.35*(1.05-.75*u), dist)*(.92-.3*u))
    amount = np.zeros(len(p), np.float32)
    amount[near] = a
    from scipy.spatial import cKDTree
    mids = np.array([(a0+b0)/2 for a0, b0, _ in brow_strokes(m, look)])
    dd, _ = cKDTree(mids).query(q, k=6)
    soft = np.zeros(len(p), np.float32)
    soft[near] = smooth(.0042, .0010, dd.mean(1))*.34
    c = mix(c, hairc, np.clip(amount*look.get('brow_strength', .92)+soft, 0, 1))
    height += amount*.00025
    if look.get('scar'):
        s0, s1 = np.array(look['scar'][0]), np.array(look['scar'][1])
        q = np.stack([p[:, 0]-0, p[:, 2]-e[2]], -1)
        d = s1-s0
        u = np.clip(((q-s0)@d)/(d@d), 0, 1)
        dist = np.linalg.norm(q-s0-u[:, None]*d+(noise(p, 260, 31)[:, None]-.5)*.0014, axis=1)*np.where(p[:, 1] > e[1]-.02, 1, 99)
        k = smooth(.0019, .0005, dist)
        c = mix(c, base*np.array([1.06, .84, .82]), k*.8)
        height -= k*.0005
    inside = canvas.mask('inside_mouth')
    c = mix(c, np.array([.42, .14, .13]), inside)
    thick = np.clip(.35+ear*.65+.3*spot((0, m['nose'][1], m['nose'][2]), (.016, .02, .014)), 0, 1)
    return np.clip(c, 0, 1), height, np.clip(rough, .2, .9), thick


def body_skin(canvas, v, look):
    p = canvas.p
    base = np.array(look['skin'], np.float32)
    c = np.repeat(base[None], len(p), 0)*(1+.10*(fbm(p, 55, 1)-.5))[:, None]
    c = mix(c, c*np.array([1.03, .80, .76]), np.clip(fbm(p, 90, 2)-.42, 0, 1)*.6)
    c = mix(c, c*np.array([1.02, .99, .88]), np.clip(fbm(p, 28, 9)-.45, 0, 1)*.9)
    nail = canvas.mask('fingernails')
    c = mix(c, np.clip(base*np.array([1.05, .88, .86])+.04, 0, 1), smooth(.3, .7, nail))
    hand = smooth(.42, .47, np.abs(p[:, 0]))
    c = mix(c, c*np.array([1.03, .84, .80]), hand*np.clip(fbm(p, 60, 5)-.35, 0, 1)*.9)
    height = (fbm(p, 1100, 11, 2)-.5)*.00010+(fbm(p, 330, 12, 3)-.5)*.00018*(1+hand)
    rough = .55+.08*(fbm(p, 200, 15)-.5)-.28*nail
    return np.clip(c, 0, 1), height, rough, np.full(len(p), .3)


def eye_texture(size=512, iris=(.30, .42, .36), ring=(.10, .10, .10), seed=1):
    """Front view of an eyeball: iris in the middle. The iris radius is .30 of the half width."""
    y, x = np.mgrid[0:size, 0:size]
    x, y = (x+.5)/size*2-1, 1-(y+.5)/size*2
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    R = .365
    P = np.stack([np.cos(a)*3, np.sin(a)*3, r*2], -1)
    col = np.repeat(np.array([[.90, .875, .85]], np.float32), size*size, 0).reshape(size, size, 3)
    vein = np.clip(fbm(np.stack([x*4, y*4, x*0], -1), 1.2, seed, 5)-.52, 0, 1)*smooth(.55, 1.1, r)
    col = mix(col, (.72, .34, .30), np.clip(vein*3.2, 0, .6))
    col = mix(col, (.80, .66, .62), smooth(.75, 1.05, r)*.7)
    q = r/R
    fib = fbm(np.stack([np.cos(a)*9, np.sin(a)*9, q*.5], -1), 1.6, seed+2, 4)
    fine = noise(np.stack([np.cos(a)*22, np.sin(a)*22, q*.7], -1), 2.0, seed+5)
    base = np.array(iris, np.float32)
    ic = base*(.55+.95*fib+.35*(fine-.5))[..., None]
    ic = mix(ic, np.clip(base*np.array([1.9, 1.45, .95])+.06, 0, 1), smooth(.62, .36, q)*(.35+.6*fib))
    ic = mix(ic, np.array(ring)*.5, smooth(.80, 1.0, q)*.86)
    ic = ic*(.70+.55*smooth(.9, -.9, y/R))[..., None]                    # light collects at the lower edge
    pup = smooth(.40, .345, q)
    ic = mix(ic, (.012, .012, .014), pup)
    k = smooth(1.05, .955, q)
    col = mix(col, ic, k)
    shade = 1-.42*smooth(.05, .62, y+.10*np.abs(x))-.22*smooth(.45, .95, np.abs(x))          # shadow of the lid and the corners
    return np.clip(col*shade[..., None], 0, 1)


QUIET = False          # True while the far version of a figure is built: same textures, nothing to write


def save(path, rgb, quality=92, size=None):
    if QUIET:
        return
    from PIL import Image
    im = Image.fromarray((np.clip(rgb, 0, 1)*255+.5).astype(np.uint8))
    if size and im.width > size:
        im = im.resize((size, size), Image.LANCZOS)
    if path.endswith('.jpg'):
        im.save(path, quality=quality, subsampling=0)
    else:
        im.save(path, optimize=True)
