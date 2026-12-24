"""Scenes, materials, rendering and development of the concept pictures. See README.md."""
import hashlib, sys, os, time, math, struct, importlib, argparse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from kit import *
import gpu
OUT = os.path.join(ROOT, 'Tools/vista/out')

# ---------------------------------------------------------------- materials
KIND = dict(flat=0, brick=1, rock=2, wood=3, plaster=4, tiles=5, ground=6, leaf=7, water=8, snow=9, cloth=10, cobble=11, facade=12, lava=13, game=14, mosaic=15, sign=16, glass=17, sand=18, ice=19, metal=20, skin=22, thatch=23, glow=24, window=25)
MATS = {}; ORDER = []
def rgb(c):
    if isinstance(c, str): c = [int(c.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c[:3]]
def mat(name, kind='flat', a='808080', b=None, c=None, rough=.8, metal=0, e=None, power=0, k=(0, 0, 0, 0), scale=1, bump=1, spec=1, trans=0, light=False, tex=9999, crough=.9, pad=0):
    """Colours as sRGB hex. e/power: glow. light: its triangles are sampled as lamps."""
    if name not in MATS: ORDER.append(name)
    A = rgb(a); B = rgb(b) if b else A; C_ = rgb(c) if c else A; E = rgb(e) if e else [0, 0, 0]; fl = (1 if kind in ('water', 'glass', 'ice') else 0) | (2 if kind == 'game' and pad & 2 else 0)
    MATS[name] = dict(pack=struct.pack('<20f4f4I', *A, rough, *B, metal, *C_, crough, *E, power, *(list(k)+[0]*4)[:4], scale, bump, spec, trans, KIND[kind], fl, tex, pad), light=light, em=np.array(E)*power, clear=fl); return name

TEX = {}; TEXN = []
def texture(name, colour=None, normal=None, mask=None):
    """Registers images (arrays h x w x 4, uint8, first row at the bottom, side a power of two) and returns their number."""
    if name not in TEX: TEX[name] = len(TEXN); TEXN.append((colour, normal, mask))
    return TEX[name]
def texture_store():
    n = len(TEXN); head = np.zeros(max(n*6, 16), '<u4'); at = len(head); out = [head]
    for k, t in enumerate(TEXN):
        for o, a in enumerate(t):
            if a is not None: head[k*6+o*2:k*6+o*2+2] = at, a.shape[0]; out.append(np.ascontiguousarray(a).view('<u4').reshape(-1)); at += a.shape[0]**2
    return np.concatenate(out)

class Model:
    """Meshes by material."""
    def __init__(s, *parts): s.parts = []; [s.add(m, x) for m, x in parts]
    def add(s, name, m, M=None):
        if m is not None and len(m.f): s.parts.append((name, m if M is None else m.at(M=M)))
        return s
    def put(s, o, M=None): [s.add(n, m, M) for n, m in o.parts]; return s
    def copies(s, o, Ms):
        for n, m in o.parts: s.parts.append((n, many(m, Ms)))
        return s
    def done(s):
        d = {}
        for n, m in s.parts: d.setdefault(n, []).append(m)
        s.parts = [(n, join(l)) for n, l in d.items()]; return s
    @property
    def tris(s): return sum(len(m.f) for _, m in s.parts)

PAR = [('camP', 3), ('tanH', 1), ('camR', 3), ('asp', 1), ('camU', 3), ('shift', 1), ('camF', 3), ('lens', 1), ('focus', 1), ('pix', 1), ('bounces', 1), ('clampV', 1), ('maxV', 1),
       ('sunD', 3), ('sunC', 3), ('sunR', 1), ('discR', 1), ('discC', 3), ('moon', 1), ('zen', 3), ('hor', 3), ('gnd', 3), ('glow', 3), ('anti', 3), ('skyK', 1), ('glowP', 1), ('glowH', 1), ('antiA', 1), ('starA', 1), ('milky', 3),
       ('aurA', 1), ('aurC', 3), ('aurD', 3), ('aurS', 1), ('aurO', 2), ('c0', 4), ('c0b', 4), ('c1', 4), ('c1b', 4), ('cloudC', 3), ('cAmbLo', 3), ('cAmbHi', 3), ('cshade', 1), ('cfade', 1), ('cfar', 1),
       ('fogD', 1), ('fogY', 1), ('fogH', 1), ('fogC', 3), ('fogG', 1), ('fogN', 1), ('fogS', 1), ('fogSun', 1), ('fogFar', 1), ('watOn', 1), ('watY', 1), ('watA', 3), ('watS', 3), ('waveA', 1), ('waveS', 1), ('waveD', 2), ('caus', 1), ('causS', 1), ('nLight', 1)]
SKY = dict(bounces=6, clampV=12, maxV=400, sunR=.006, discR=.0047, discC=(0, 0, 0), moon=0, zen=(.16, .34, .78), hor=(.62, .74, .9), gnd=(.25, .24, .2), glow=(.5, .36, .2), anti=(.5, .45, .55), skyK=3.2, glowP=6, glowH=4, antiA=.25, starA=0, milky=(.5, .3, .8), aurA=0, aurC=(.1, 1, .45), aurD=(.5, .15, .8), aurS=.6, aurO=(0, 0),
       c0=(0, 1, 0, 1), c0b=(0, 0, 0, 1), c1=(0, 1, 0, 1), c1b=(0, 0, 0, 1), cloudC=(1, 1, 1), cAmbLo=(.28, .33, .42), cAmbHi=(.62, .72, .9), cshade=0, cfade=1/16000, cfar=60000, fogD=0, fogY=0, fogH=60, fogC=(.97, .97, .97), fogG=.55, fogN=0, fogS=40, fogSun=1, fogFar=30000,
       watOn=0, watY=0, watA=(.25, .07, .05), watS=(.02, .09, .1), waveA=.05, waveS=2.5, waveD=(.8, .6), caus=0, causS=.6, nLight=0, sunC=(7.5, 6.6, 5.3))

def sun(az, el):
    """Direction towards the sun: azimuth from +z towards +x, elevation. Degrees."""
    a, e = math.radians(az), math.radians(el); return (math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))

class Scene:
    def __init__(s): s.models = []; s.inst = []; s.sky = dict(SKY); s.sky['sunD'] = sun(40, 40); s.post = {}; s.cam = None; s.rng = np.random.default_rng(1)
    def model(s, m): m.done(); s.models.append(m); return len(s.models)-1
    def place(s, m, M=None, tint=(1, 1, 1)):
        """m: Model or index from model(). M: one 4x4 or many. tint: colour factor, 1 = unchanged, up to 2."""
        if isinstance(m, Model): m = s.model(m)
        M = np.eye(4)[None] if M is None else np.asarray(M, float); M = M[None] if M.ndim == 2 else M
        if len(M): s.inst.append((m, M, np.minimum(np.broadcast_to(np.asarray(tint, np.float32), (len(M), 3))**2.2, 2))); 
        return m
    def add(s, name, mesh, M=None, tint=(1, 1, 1)): return s.place(Model((name, mesh)), M, tint)
    def look(s, p, to, fov=50, lens=0, focus=None, shift=0, roll=0):
        """fov: vertical degrees. shift moves the picture up (positive shows more sky) without tilting."""
        p, to = np.asarray(p, float), np.asarray(to, float); f = to-p; d = np.linalg.norm(f); f /= d; r = np.cross((0, 1, 0), f); r /= np.linalg.norm(r); u = np.cross(f, r); a = math.radians(roll); r, u = r*math.cos(a)+u*math.sin(a), u*math.cos(a)-r*math.sin(a); s.cam = dict(camP=p, camF=f, camR=r, camU=u, tanH=math.tan(math.radians(fov)/2), lens=lens, focus=focus or d, shift=shift); return s
    def light(s, **k): s.sky.update(k); return s

def oct16(n):
    n = np.nan_to_num(n, nan=0, posinf=0, neginf=0); n = n/np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9); x, y = n[:, 0], n[:, 1]; neg = n[:, 2] < 0; a = np.where(neg, (1-np.abs(y))*np.where(x >= 0, 1, -1), x); b = np.where(neg, (1-np.abs(x))*np.where(y >= 0, 1, -1), y); q = lambda v: np.round(np.clip(v, -1, 1)*32767).astype(np.int32).astype(np.uint32) & 0xffff
    return q(a) | (q(b) << 16)
def rgba8(c): q = np.round(np.clip(c, 0, 1)*255).astype(np.uint32); return q[:, 0] | q[:, 1] << 8 | q[:, 2] << 16 | q[:, 3] << 24

_code = None
def shader():
    global _code
    if _code is None:
        src = open(HERE+'/trace.hlsl', encoding='utf8').read(); t = {1: 'float', 2: 'float2', 3: 'float3', 4: 'float4'}; src = src.replace('/*PARAMS*/', 'struct Params { '+' '.join(f'{t[n]} {k};' for k, n in PAR)+' };')
        import hashlib; h = hashlib.sha1(src.encode()).hexdigest()[:16]; f = os.path.join(OUT, f'trace_{h}.spv'); os.makedirs(OUT, exist_ok=True)
        if not os.path.exists(f): room(2000, '(shader)', 1800); t0 = time.time(); c = gpu.compile(src); open(f, 'wb').write(c); print(f'shader {time.time()-t0:.1f} s')
        _code = open(f, 'rb').read()
    return _code

# ---------------------------------------------------------------- good neighbour: others test the game on the same card
def commit_free():
    """Memory Windows can still hand out, in MB."""
    import ctypes as C
    class M(C.Structure): _fields_ = [('n', C.c_uint32), ('load', C.c_uint32)]+[(k, C.c_uint64) for k in ('tp', 'ap', 'tf', 'af', 'tv', 'av', 'x')]
    m = M(); m.n = C.sizeof(M)
    try: C.windll.kernel32.GlobalMemoryStatusEx(C.byref(m)); return min(m.af, m.ap+m.af)/2**20
    except AttributeError: return 1e9
def peak():
    """Most memory this process ever asked for, in MB."""
    import ctypes as C
    class M(C.Structure): _fields_ = [('n', C.c_uint32), ('faults', C.c_uint32)]+[(k, C.c_size_t) for k in ('pw', 'w', 'qpp', 'qp', 'qpn', 'qn', 'pf', 'ppf')]
    m = M(); m.n = C.sizeof(M); f = C.windll.psapi.GetProcessMemoryInfo; f.argtypes = [C.c_void_p, C.c_void_p, C.c_uint32]; f(C.c_void_p(-1), C.byref(m), m.n); return m.ppf/2**20
class NoRoom(Exception): pass
def room(mb, what='', patience=60):
    """Waits for memory, but not for long: the job holds a slot of the queue meanwhile. make.py tries again later."""
    t = time.time(); told = False
    while commit_free() < mb:
        if not told: print(f'  waiting for {mb} MB of memory {what}, {commit_free():.0f} free', flush=True); told = True
        if time.time()-t > patience: raise NoRoom(what)
        time.sleep(3)

IN_SLOT = False   # make.py sets this when it runs inside the shared queue
TILE, LONG, GOAL = 128, .02, .008   # largest tile in pixels, card seconds after which tiles get smaller, card seconds of the tiles sent together
_gpu = None
def device():
    """Card with the finished pipeline. The driver compiles it once per shader and needs much memory for that, so this comes before any scene."""
    global _gpu
    if _gpu is None:
        if not IN_SLOT: raise SystemExit('Pictures are only rendered through the queue: use make.py')
        code = shader(); store = f'{OUT}/pipeline_{hashlib.sha1(code).hexdigest()[:12]}.bin'; room(1500, '(pipeline)'); t = time.time(); _gpu = gpu.Gpu(); _gpu.pl = _gpu.pipeline(code, 'a'+'b'*11, 40, store); print(f'  pipeline {time.time()-t:.1f} s, peak memory {peak():.0f} MB', flush=True)   # peak 606 MB when compiled anew
    return _gpu
def tiles(g, w, h, push, state=(32, 1)):
    """One pass over w x h in small tiles. Sends as many tiles together as the card finishes in about 8 ms, then waits for it. Returns tile size and number for the next pass."""
    size, n = state; todo = [(x, min(w, x+size), y, min(h, y+size)) for y in range(0, h, size) for x in range(0, w, size)]; load = 0; at = 0; worst = 0
    while at < len(todo):
        part = todo[at:at+n]; at += len(part); d = g.dispatch(g.pl, [(push(*t), (t[1]-t[0]+7)//8, (t[3]-t[2]+7)//8) for t in part]); each = d/len(part); worst = max(worst, each); load += d; n = int(min(max(1, GOAL/max(each, 1e-6)), n*2, 64))
        if load > .04: time.sleep(.002); load = 0
    if worst > LONG and size > 16: return size//2, 1
    if worst < LONG/6 and size < TILE: return size*2, max(1, n//4)
    return size, n

class Ready:
    """Scene on the card."""
    def __init__(s, sc):
        room(350+int(sum(m.tris for m in sc.models)*1.5e-4), '(scene)', 6); t0 = time.time(); g = s.g = device(); s.sc = sc; s.own = []; vs, is_, geo, starts, V0, I0 = [], [], [], [], 0, 0; mi = {n: k for k, n in enumerate(ORDER)}; blas = []; used = []
        for m in sc.models:
            starts.append(len(geo)); gl = []
            for name, x in m.parts:
                v = np.zeros(len(x.v), np.dtype([('p', '<f4', 3), ('n', '<u4'), ('uv', '<f4', 2), ('c', '<u4')])); v['p'] = x.v; v['n'] = oct16(x.n); v['uv'] = x.uv; v['c'] = rgba8(x.c); vs.append(v); is_.append(x.f.astype('<u4').reshape(-1)); M = MATS[name]; geo.append((V0, I0, mi[name], 1 if M['light'] else 0)); gl.append((V0, len(x.v), I0, len(x.f), M['clear'])); V0 += len(x.v); I0 += x.f.size
            used.append(gl)
        s.tris = I0//3; keep = lambda b: (s.own.append(b), b)[1]
        vb = keep(g.upload(np.concatenate(vs))); ib = keep(g.upload(np.concatenate(is_))); del vs, is_; va, ia = g.addr(vb), g.addr(ib); s.as_ = []
        for gl in used: a, h, b = g.blas(va, ia, 28, gl); blas.append(a); keep(b); s.as_.append(h)
        n = sum(len(M) for _, M, _ in sc.inst); it = np.zeros(n, np.dtype([('m', '<f4', (3, 4)), ('id', '<u4'), ('fl', '<u4'), ('as', '<u8')])); tint = np.zeros(n, '<u4'); at = 0; L = []
        for m, M, t in sc.inst:
            k = len(M); q = it[at:at+k]; q['m'] = M[:, :3, :4]; q['id'] = starts[m] | 0xff << 24; q['fl'] = 0; q['as'] = blas[m]; tint[at:at+k] = rgba8(np.concatenate([np.clip(t/2, 0, 1), np.ones((k, 1))], 1)); at += k
            for name, x in sc.models[m].parts:
                if MATS[name]['light']:
                    em = MATS[name]['em']; P = np.einsum('kij,nj->kni', M[:, :3, :3], x.v)+M[:, None, :3, 3]; a, b, c = (P[:, x.f[:, j]].reshape(-1, 3) for j in range(3)); w = np.repeat(t, len(x.f), 0)*np.tile(x.c[x.f[:, 0], :3]*(x.c[x.f[:, 0], 3:4] if MATS[name].get('mask') else 1), (k, 1)); L.append(np.concatenate([a, b-a, c-a, em*w], 1))
        tl = g.tlas(it); keep(tl[1]); s.tl = tl; s.as_.append(tl[0]); s.ninst = n
        lt = np.zeros(1, np.dtype([('p', '<f4', 3), ('e1', '<f4', 3), ('e2', '<f4', 3), ('em', '<f4', 3), ('area', '<f4'), ('prob', '<f4'), ('alias', '<u4'), ('pick', '<f4')])); nl = 0
        if L:
            A = np.concatenate(L).astype(np.float32); ar = .5*np.linalg.norm(np.cross(A[:, 3:6], A[:, 6:9]), axis=1); pw = ar*(A[:, 9:12] @ (.2126, .7152, .0722)); ok = pw > 1e-9; A, ar, pw = A[ok], ar[ok], pw[ok]
            if len(A) > 200000: o = np.argsort(-pw)[:200000]; A, ar, pw = A[o], ar[o], pw[o]
            nl = len(A)
            if nl:
                p = pw**.75; p = p/p.sum(); lt = np.zeros(nl, lt.dtype); lt['p'], lt['e1'], lt['e2'], lt['em'], lt['area'], lt['pick'] = A[:, :3], A[:, 3:6], A[:, 6:9], A[:, 9:12], ar, p; q = p*nl; al = np.arange(nl); pr = np.ones(nl); S_ = [i for i in range(nl) if q[i] < 1]; B_ = [i for i in range(nl) if q[i] >= 1]
                while S_ and B_:
                    i, j = S_.pop(), B_[-1]; pr[i] = q[i]; al[i] = j; q[j] -= 1-q[i]
                    if q[j] < 1: B_.pop(); S_.append(j)
                lt['prob'], lt['alias'] = pr, al
        s.nl = nl; s.fix = [vb, ib, keep(g.upload(np.array(geo, '<u4'))), None, keep(g.upload(tint)), keep(g.upload(lt)), keep(g.buffer(1024*512*16)), keep(g.upload(texture_store()))]
        print(f'  scene: {len(sc.models)} models, {s.tris/1e6:.2f} M triangles, {n} instances, {nl} lamp triangles, {g.used/1e6:.0f} MB on the card, {time.time()-t0:.1f} s', flush=True)

    def shoot(s, w, h, spp, seed=1, quiet=False, cam=None, **over):
        g = s.g; k = dict(s.sc.sky); k.update(cam or s.sc.cam); k.update(over); k['asp'] = w/h; k['pix'] = 2*k['tanH']/h; k['nLight'] = s.nl; k['sunD'] = np.asarray(k['sunD'])/np.linalg.norm(k['sunD'])
        q = b''.join(np.asarray(k[n], '<f4').reshape(-1).tobytes() for n, _ in PAR); assert len(q) == 4*sum(c for _, c in PAR), [n for n, c in PAR if np.size(k[n]) != c]
        pb = g.upload(np.frombuffer(q, np.uint8)); mb = g.upload(np.frombuffer(b''.join(MATS[n]['pack'] for n in ORDER), np.uint8)); zero = np.zeros(w*h*4, '<f4'); ab = g.upload(zero); xb = g.upload(np.zeros(w*h*8, '<f4')); f = s.fix; g.bind(g.pl, [s.tl, ab, xb, f[0], f[1], f[2], mb, f[4], f[5], f[6], f[7], pb]); t0 = time.time()
        print('  scene:', g.times()); size = (32, 1)
        for p in range(24): size = tiles(g, 1024, 512, lambda x0, x1, y0, y1: struct.pack('<10I', w, h, p, y0, y1, seed, 1, 1, x0, x1), size)
        size = (32, 1)
        for n in range(spp): size = tiles(g, w, h, lambda x0, x1, y0, y1: struct.pack('<10I', w, h, n, y0, y1, seed, 0, 1, x0, x1), size)
        r = g.download(ab, w*h*16).view('<f4').reshape(h, w, 4); a = g.download(xb, w*h*32).view('<f4').reshape(h, w, 8); [g.free(b) for b in (pb, mb, ab, xb)]
        if not quiet: print(f'  {w}x{h}, {spp} samples, {time.time()-t0:.1f} s, tiles of {size[0]}, up to {size[1]} together', flush=True); print('  picture:', g.times(), flush=True)
        c = np.maximum(a[..., 7:8], 1); return r[..., :3]/np.maximum(r[..., 3:], 1), np.concatenate([a[..., :3]/np.maximum(spp, 1), a[..., 4:7]/c, a[..., 3:4]/c], 2)
    def free(s):
        for a in s.as_: s.g.destroyAS(s.g.dev, a, None)
        for b in s.own: s.g.free(b)
        s.own = []

# ---------------------------------------------------------------- development: light to picture
def _blur(a, s):
    from scipy.ndimage import gaussian_filter1d as g; return g(g(a, s, axis=0, mode='nearest', truncate=3), s, axis=1, mode='nearest', truncate=3)
def film(x, con=1.0):
    """Filmic curve: strong middle, soft shoulder, bright colours drift to white instead of clipping."""
    x = np.maximum(x, 0); l = x @ np.array([.2126, .7152, .0722], np.float32); k = np.clip((l-.6)/9, 0, .55)[..., None]; x = x*(1-k)+l[..., None]*k; x = .94*x+.03*(x.sum(2, keepdims=True)-x)
    x = .18*(x/.18)**con*.72; y = (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.where(y <= .0031308, y*12.92, 1.055*np.maximum(y, 1e-9)**(1/2.4)-.055)
def brush(y, aux, amount=1):
    """Painted look for the comparison of visual languages: every point takes the calmest of eight neighbouring patches, so areas become strokes with firm borders; soft dark contours where depth or direction jumps; shadows ten per cent more coloured."""
    from scipy.ndimage import uniform_filter, median_filter, maximum_filter, minimum_filter; aux = np.pad(aux, ((12, 12), (12, 12), (0, 0)), 'edge'); y = np.pad(y.astype(np.float32), ((12, 12), (12, 12), (0, 0)), 'edge'); h, w = y.shape[:2]; y0 = y; u = lambda a, r: uniform_filter(a, r*2-1, mode='nearest')
    for r in (int(round(3.8*amount*h/1280)), int(round(2.4*amount*h/1280))):
        r = max(r, 2); m = np.stack([u(y[..., c], r) for c in range(3)], 2); g = y.mean(2); v = np.maximum(u(g*g, r)-u(g, r)**2, 0); s = np.zeros_like(y); W = np.zeros((h, w, 1), np.float32)
        for a in range(8): d = (int(round(math.sin(a*pi/4)*r)), int(round(math.cos(a*pi/4)*r))); q = 1/(1e-5+np.roll(v, d, (0, 1)))[..., None]**2.5; s += np.roll(m, d, (0, 1))*q; W += q
        y = s/W
    g0 = y0.mean(2); y = np.where(((g0-y.mean(2) > .1) & (g0-median_filter(g0, 2*max(2, round(h/200))+1) > .16))[..., None], y0*.85+y*.15, y)   # small lights stay
    q = 2*max(1, round(h/480))+1; n = np.stack([median_filter(np.nan_to_num(aux[..., c]), q) for c in (3, 4, 5)], 2); z = np.log(np.clip(median_filter(np.nan_to_num(aux[..., 6], nan=6e4, posinf=6e4), q), .1, 6e4)); e = sum(np.abs(np.roll(z, k, a)-z)*7+.32*((np.roll(n, k, a)-n)**2).sum(2) for a in (0, 1) for k in (-1, 1)); e[:3] = e[-3:] = 0; e[:, :3] = e[:, -3:] = 0; e = maximum_filter(np.clip(e-.35, 0, 1), 3); e = _blur((e[..., None]*np.ones(3)).astype(np.float32), .8*h/1080)[..., :1]
    l = (y @ np.array([.2126, .7152, .0722], np.float32))[..., None]; y = l+(y-l)*(1.05+.25*(1-l)**3); y = y+np.array([-.012, -.004, .03], np.float32)*(1-l)**4; e = np.clip(e, 0, 1)*.6; dark = np.stack([minimum_filter(y[..., c], 5) for c in range(3)], 2); g = y.mean(2); e = e*np.clip((maximum_filter(g, 5)-minimum_filter(g, 5)-.04)/.1, 0, 1)[..., None]; return np.clip(y*(1-e)+dark*.8*e, 0, 1)[12:-12, 12:-12]   # the contour takes the colour of the darker side
def develop(x, ev=0, auto=True, key=.18, bloom=.06, sat=1.12, con=1.0, lift=(0, 0, 0), gain=(1, 1, 1), vig=.22, sharp=.35, warm=0, glare=1.0, denoise=0, aux=None, gamma=1.0, paint=0, grain=0):
    x = np.maximum(np.nan_to_num(x.astype(np.float32)), 0); h, w = x.shape[:2]
    if denoise and aux is not None: x = clean(x, aux, denoise)
    if auto: l = np.log(np.maximum(x @ (.2126, .7152, .0722), 1e-5)); l = np.clip(l, np.percentile(l, 4), np.percentile(l, 96)); ev = ev+math.log2(key/math.exp(l.mean()))
    x = x*2.**ev
    if bloom: y = np.minimum(x, 60); s = h/1080; b = (_blur(y, 3*s)+_blur(y, 12*s)*.9+_blur(y, 42*s)*.7+_blur(y, 130*s)*.5)/3.1; x = x*(1-bloom)+b*bloom*glare
    X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); x = x*(1-vig*np.clip((X**2*.8+Y**2*.9)/1.7, 0, 1)**1.3)[..., None].astype(np.float32)
    y = film(x*np.asarray(gain, np.float32)*np.array([1+warm*.12, 1, 1-warm*.14], np.float32), con); l = (y @ np.array([.2126, .7152, .0722], np.float32))[..., None]; y = l+(y-l)*sat; y = y+np.asarray(lift, np.float32)*(1-y)**3; y = np.clip(y, 0, 1)**(1/gamma)
    if paint: y = brush(y, aux, paint)
    elif sharp: y = np.clip(y+(y-_blur(y, .9*h/1080))*sharp, 0, 1)
    if grain: g = _blur(np.random.default_rng(1).normal(0, 1, (h, w, 1)).astype(np.float32)*np.ones(3, np.float32), .6*h/1080); y = np.clip(y+g*grain*(.35+y.mean(2, keepdims=True)*(1-y.mean(2, keepdims=True))*2.6), 0, 1)
    return (y*255+np.random.default_rng(0).random(y.shape)*.9).clip(0, 255).astype(np.uint8), ev
def clean(x, aux, amount=1):
    """Own small noise filter: averages light, not surface colour, and stops at edges of depth and direction. amount 2 and more is for fog, where light does not depend on the surface."""
    from scipy.ndimage import median_filter; soft = .1*amount
    aux = np.nan_to_num(np.asarray(aux, np.float32), nan=0, posinf=6e4); alb = np.maximum(aux[..., :3], .02); n = aux[..., 3:6]; z = np.log(np.clip(aux[..., 6:7], .1, 6e4)); solid = ((n**2).sum(2) > .05); alb = np.where(solid[..., None] & (alb.max(2) < .9)[..., None], alb+soft, alb); L = x/alb; g = L.max(2); m = median_filter(g, 5, mode='nearest'); k = np.where(solid & (g > 1.8*m+1e-5), (1.8*m+1e-5)/np.maximum(g, 1e-9), 1)[..., None]; L = L*np.where((alb.max(2) > 1.)[..., None], 1, k); f0 = .5/max(float(np.median(L)), 1e-6)
    guide = lambda L, r: np.stack([median_filter(np.log1p(L[..., c]*f0), r, mode='nearest') for c in range(3)], 2); l = guide(L, 5 if amount <= 1 else 7); step = 1
    for it in range(4 if amount <= 1 else 5):
        s, W = np.zeros_like(L), np.zeros(L.shape[:2]+(1,), np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                q = lambda a: np.roll(a, (dy*step, dx*step), (0, 1)); wt = np.exp(-((q(n)-n)**2).sum(2, keepdims=True)*8/max(1,amount)-np.abs(q(z)-z)*20/step-((q(l)-l)**2).sum(2, keepdims=True)*(6/amount)*(1+it))*(.5 if dx else 1)*(.5 if dy else 1); s += q(L)*wt; W += wt
        L = s/W; l = guide(L, 3) if it < 1 else np.log1p(L*f0); step *= 2
    return L*alb
def save(img, path, q=91):
    from PIL import Image; os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray(img).save(path, quality=q, subsampling=0 if q > 92 else 1, optimize=True)

SHOTS = {}
def shot(name, w=2560, h=1440, spp=640, folder='welten', **post):
    """Registers a picture: the function returns its scene."""
    def d(f): SHOTS[name] = (f, w, h, spp, folder, post); return f
    return d
def picture(name, sc, w=1600, h=900, spp=128, keep=True, cam=None, **post):
    r = Ready(sc); x, aux = r.shoot(w, h, spp, cam=cam); r.free(); p = dict(sc.post); p.update(post); img, ev = develop(x, aux=aux, **p); os.makedirs(OUT, exist_ok=True); save(img, f'{OUT}/{name}.jpg')
    if keep: np.savez(f'{OUT}/{name}.npz', x=x.astype(np.float16), a=aux.astype(np.float16))
    l = img.astype(float) @ (.2126, .7152, .0722); print(f'  {name}: exposure {ev:+.2f}, brightness median {np.median(l):.0f}, 5 % {np.percentile(l, 5):.0f}, 95 % {np.percentile(l, 95):.0f}', flush=True); return x
