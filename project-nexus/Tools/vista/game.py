"""Real models of the game in concept pictures: people with their clothes and clips, creatures, vehicles, the whole city from layout.json."""
from vista import *
import json, zlib
RES = ROOT+'/Unity/Assets/Nexus/Resources/'; G = lambda n: 'g_'+n
_defs = None
def defs():
    global _defs
    if _defs is None:
        _defs = {m['name']: m for m in json.load(open(RES+'Data/materials.json', encoding='utf8'))['materials']}
        for f in sorted(os.listdir(RES+'Data/people')):
            if f.endswith('.json'): _defs.update({m['name']: m for m in json.load(open(RES+'Data/people/'+f, encoding='utf8'))['materials']})
    return _defs
def _img(path, size):
    from PIL import Image
    if not path or not os.path.exists(path): return None
    a = Image.open(path).convert('RGBA'); n = min(size, 2**int(math.log2(max(a.size)))); a = a.resize((n, n), Image.LANCZOS) if a.size != (n, n) else a; return np.asarray(a)[::-1].copy()
def _find(b): return next((RES+'Textures/'+b+e for e in ('.png', '.jpg') if os.path.exists(RES+'Textures/'+b+e)), None) if b else None
NIGHT = [0.]   # share of lit windows and lamps, set by a scene
def material(name, recolor=None, key=None):
    """Registers a game material under g_<name>. recolor: (A, B, C) as hex for cloth."""
    k = G(key or name)
    if k in MATS and not recolor: return k
    d = defs().get(name) or dict(shader='surface', color=[.6, .6, .6]); sh = d.get('shader', 'surface'); hx = lambda c: '#%02x%02x%02x' % tuple(int(round(min(max(v, 0), 1)*255)) for v in c[:3]); sm = d.get('smoothness', .4)
    if sh == 'glass': return mat(k, 'glass', 'ffffff', c='d8e8e4', rough=.03)
    if sh == 'window': return mat(k, 'window', hx(d['color']), rough=.05, e='ffd9a0', power=5*(NIGHT[0] > 0), k=(NIGHT[0], 1.7, 3.1), bump=0)
    if sh == 'water': return mat(k, 'water', '1d5a5e')
    if sh == 'foliage' and not d.get('cutout'): return mat(k, 'leaf', hx(d['color']), trans=.35, rough=.7, spec=.3)
    if sh in ('cloth', 'skin', 'hair', 'eye') and (d.get('texRegion') or d.get('tex', '').startswith('people/') or sh == 'eye'):
        t = d.get('tex'); C_ = recolor or [hx(d.get(c, [1, 1, 1])) for c in ('colorA', 'colorB', 'colorC')]
        if sh == 'cloth':
            R = _img(_find(d.get('texRegion')), 512); N = _img(_find(d.get('texNormal')), 1024); M = _img(_find(d.get('texMask')), 512); r = R[..., :3].astype(float)/255; c = np.ones(R.shape[:2]+(3,)); q = [np.array([int(h.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]) for h in C_]
            for i in range(3): c = c+(q[i]-c)*r[..., i:i+1]
            A = np.concatenate([(c*255).astype(np.uint8), np.full(R.shape[:2]+(1,), 255, np.uint8)], 2); tx = texture(k, A, N, M); return mat(k, 'game', 'ffffff', tex=tx, k=(0, 1, 0, .8), bump=1, spec=.6)
        if sh == 'skin': tx = texture(k, _img(_find(t+'_A'), 1024), _img(_find(t+'_N'), 1024), _img(_find(t+'_M'), 512)); return mat(k, 'game', 'ffffff', tex=tx, k=(0, 1, 0, .8), bump=.8, spec=.7)
        if sh == 'hair': tx = texture('hair_strands', _img(_find('people/hair_strands_A'), 1024)); a = recolor[0] if recolor else hx([min(1, v*.8) for v in d.get('colorB', [.4, .3, .2])]); return mat(k, 'game', a, tex=tx, k=(0, 1, 0, .9), scale=d.get('cutoff', .38), bump=0, spec=1.2, pad=2)
        tx = texture(k, _img(_find((t or '')+'_A'), 512)) if t else 9999; return mat(k, 'game', 'ffffff' if t else 'e9e4dc', tex=tx, k=(0, 1, 0, 1.8), bump=0)
    t = d.get('tex'); tx = texture('s_'+t, _img(_find(t+'_A'), 1024), _img(_find(t+'_N'), 1024), _img(_find(t+'_M'), 512)) if t else 9999; em = d.get('emission', [0, 0, 0]); gl = d.get('glow', 0)
    if sh == 'pixel': em, gl = d['color'], .8
    lamp = gl > .5 and ('lamp' in name or 'sign' in name); return mat(k, 'game', hx(d.get('color', [.6]*3)), hx(d.get('wearColor', d.get('color', [.6]*3))), tex=tx, metal=d.get('metallic', 0), k=(d.get('metallic', 0), d.get('tile', 1) or 1, d.get('wear', 0), sm*2), bump=d.get('bump', 1), e=hx(em), power=gl*(2.5 if NIGHT[0] > 0 else 1.2), scale=.5, pad=(2 if d.get('cutout') else 0), light=lamp and NIGHT[0] > 0, spec=1+d.get('coat', 0))

_files = {}
def nxm(path):
    """Header and node list: (node, mesh info, arrays)."""
    if path in _files: return _files[path]
    b = open(RES+'Models/'+path+'.nxm', 'rb').read()
    if b[:4] == b'NXM2': n, size, _ = struct.unpack('<III', b[4:16]); a = np.frombuffer(zlib.decompress(b[16+n:], -15), np.uint8).reshape(4, -1).T.tobytes(); h = json.loads(b[16:16+n]); d = a
    else: n, = struct.unpack('<I', b[4:8]); h = json.loads(b[8:8+n]); d = b[8+n:]
    out = []
    for nd in h['nodes']:
        if nd['mesh'] < 0: out.append((nd, None, None)); continue
        m = h['meshes'][nd['mesh']]; v = m['verts']; o = m['offset']; f = lambda c, t='<f4', s=4: np.frombuffer(d, t, v*c, o_[0]).reshape(v, c); o_ = [o]; P = f(3); o_[0] += v*12; N = f(3); o_[0] += v*12; U = f(2); o_[0] += v*8; C_ = f(4, 'u1'); o_[0] += v*4; J = W = None
        if m['skinned']: J = f(4, 'u1'); o_[0] += v*4; W = f(4); o_[0] += v*16
        I = np.frombuffer(d, '<u4', m['indices'], o_[0]).reshape(-1, 3); out.append((nd, m, (P, N, U, C_, J, W, I)))
    _files[path] = (h, out); return h, out
def _q(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def _parts(M, m, arr, P=None, N=None, recolor=None, drop=()):
    Po, No, U, C_, _, _, I = arr
    for s in m['subs']:
        if s['mat'] in drop: continue
        i = I[s['first']//3:(s['first']+s['count'])//3]; u, inv = np.unique(i, return_inverse=True); rc = next((v for q, v in (recolor or {}).items() if s['mat'].endswith(q)), None); k = material(s['mat'], rc, s['mat']+('_'+'_'.join(x.lstrip('#') for x in rc) if rc else '')); M.add(k, Mesh((Po if P is None else P)[u], inv.reshape(-1, 3), (No if N is None else N)[u], U[u], C_[u].astype(np.float32)/255))
def thing(path, lod=0, only=None, drop=()):
    """Any model without a skeleton pose. lod -1 parts always belong to it."""
    h, nodes = nxm(path); M = Model(); W = []; lods = {n['lod'] for n, m, _ in nodes if m and not n['name'].startswith('col_')}; best = max([l for l in lods if l <= lod] or [min(lods)] if lods else [0])
    for nd, m, arr in nodes:
        L = np.eye(4); L[:3, :3] = _q(nd['r']); L[:3, 3] = nd['p']; L = L if nd['parent'] < 0 else W[nd['parent']] @ L; W.append(L)
        if m is None or nd['name'].startswith('col_') or (nd['lod'] >= 0 and nd['lod'] != best) or (only and not only(nd['name'])): continue
        P, N = arr[0] @ L[:3, :3].T+L[:3, 3], arr[1] @ L[:3, :3].T; _parts(M, m, arr, P, N, drop=drop)
    return M.done()

# ---------------------------------------------------------------- people
_clips = None
def clip(name, t=0.):
    """Pose of a game clip at time t: rotations and hip offset."""
    global _clips
    if _clips is None: b = open(RES+'Anims/heroes.bytes', 'rb').read(); k, = struct.unpack('<i', b[4:8]); h = json.loads(b[8:8+k]); _clips = (h, np.frombuffer(b, '<f4', offset=8+k), {c['name']: c for c in h['clips']})
    h, d, c = _clips; c = c[name]; i = int(round(t*c['fps'])) % c['frames']; r = d[c['offset']+i*h['stride']:][:h['stride']]; return dict(root=r[:3].copy(), **{n: _q(r[3+4*j:7+4*j]) for j, n in enumerate(h['bones'])})
def euler(x=0, y=0, z=0): return T(yaw=y, pitch=x, roll=z)[:3, :3]
def person(who, pose='idle', t=0., bend=None, lod=0, wear=None, hair=None, recolor=None, drop=(), curl=None, bones=False):
    """Posed person. pose: clip name or pose dictionary, bend: {bone: extra rotation}. wear and hair pick from the editor bodies. Returns Model (facing +z), optionally bone transforms."""
    h, nodes = nxm('heroes/'+who); q = clip(pose, t) if isinstance(pose, str) else pose; B = h['bones']; R, X = [], []
    for i, b in enumerate(B):
        n = b['name']; r = q.get(n)
        if r is None: # fingers follow the curl of the hand
            s = n[-1]; f = q.get('fing_'+s) if n[0] in 'f' and n[1:2].isdigit() else q.get('thumb_'+s) if n.startswith('th') and n[2:3] in 'ab' else None; r = f if f is not None else np.eye(3)
        if bend and n in bend: r = r @ bend[n]
        if b['parent'] < 0: R.append(r); X.append(np.array(b['p'])+q['root'])
        else: p = b['parent']; R.append(R[p] @ r); X.append(X[p]+R[p] @ (np.array(b['p'])-np.array(B[p]['p'])))
    R, X = np.array(R), np.array(X); p0 = np.array([b['p'] for b in B]); M = Model(); lo = {n['name'] for n, m, _ in nodes if m and n['lod'] == lod}
    for nd, m, arr in nodes:
        n = nd['name']; base = n.replace('_lod1', '').replace('_lod2', '')
        if m is None or n.startswith('col_') or (nd['lod'] >= 0 and nd['lod'] != lod and not (nd['lod'] == 0 and base+f'_lod{lod}' not in lo)) or base in drop or (lod > 0 and base in ('lashes', 'teeth', 'tongue')): continue
        if base.startswith('hair_') and base != 'hair_'+(hair or '?'): continue
        if base.startswith('wear_') and not any(base.startswith('wear_'+w) for w in (wear or ['?'])): continue
        P, N, U, C_, J, W, I = arr
        if J is None: # plates of a suit follow the bone in their name
            ix = {b['name']: i for i, b in enumerate(B)}; b = ix.get(n.split('__')[0], ix.get('chest')); V = (P @ _q(nd['r']).T+nd['p']-p0[b]) @ R[b].T+X[b]; _parts(M, m, arr, V.astype(np.float32), (N @ _q(nd['r']).T @ R[b].T).astype(np.float32), recolor); continue
        w = W/np.maximum(W.sum(1, keepdims=True), 1e-6); RP = np.einsum('vkij,vkj->vki', R[J], P[:, None]-p0[J])+X[J]; V = (RP*w[..., None]).sum(1); Nn = (np.einsum('vkij,vj->vki', R[J], N)*w[..., None]).sum(1); _parts(M, m, arr, V.astype(np.float32), Nn.astype(np.float32), recolor)
    M.done()
    if not bones: return M
    F = {}
    for i, b in enumerate(B): F[b['name']] = np.eye(4); F[b['name']][:3, :3] = R[i]; F[b['name']][:3, 3] = X[i]
    return M, F

# ---------------------------------------------------------------- the city
def city(sc, centre, r0=70, r1=260, r2=900, night=0., far=True, skip=(), lights=60, extra=None):
    """Places everything of layout.json around a point, coarser with distance."""
    NIGHT[0] = night; L = json.load(open(RES+'Data/layout.json')); groups = {}; c = np.asarray(centre, float)
    for i in L['instances']:
        n = i['m']; p = np.array(i['p'], float)
        if n in skip or not os.path.exists(RES+'Models/'+n+'.nxm'): continue
        d = np.hypot(p[0]-c[0], p[2]-c[2]); big = n.startswith(('city/tower', 'city/isle', 'city/street', 'city/gorge', 'city/terrain', 'city/sea', 'city/tc_', 'city/skyline')); d = max(0, d-90) if big else d
        if d > r2 or (d > r1 and not big and not n.startswith(('city/hb', 'city/house', 'city/mid', 'city/st_', 'city/ot_', 'city/tenement', 'city/wh', 'city/tree'))): continue
        groups.setdefault((n, 0 if d < r0 else 1 if d < r1 else 2), []).append(T(p, i.get('yaw', 0), i.get('s', 1)))
    for (n, l), Ms in groups.items():
        m = thing(n, l)
        if m.parts: sc.place(m, np.array(Ms))
    if far:
        for f in L['far']:
            n = 'far/'+f['n']
            if os.path.exists(RES+'Models/'+n+'.nxm'): m = thing(n, 0); m.parts and sc.place(m, T(f.get('p', (0, 0, 0)))) if 'p' in f else None
    if night and lights:
        q = sorted(L['lights'], key=lambda x: np.hypot(x['p'][0]-c[0], x['p'][2]-c[2]))[:lights]; mat('g_lamp', 'flat', 'ffffff', e='ffc890', power=90*night, light=True); sc.place(Model(('g_lamp', ball(.11, 1))), np.array([T(x['p']) for x in q]))
    return L
def ground(points, near=60):
    """Height of the city floor at (x, z) points: highest upward triangle of the islands, streets and squares, None where there is none."""
    L = json.load(open(RES+'Data/layout.json')); pts = np.atleast_2d(np.asarray(points, float)); best = [None]*len(pts)
    for i in L['instances']:
        n = i['m']
        if not n.startswith(('city/isle', 'city/street', 'city/terrain', 'city/square', 'city/deck')): continue
        M = T(i['p'], i.get('yaw', 0), i.get('s', 1))
        for nd, m, arr in nxm(n)[1]:
            if m is None or nd['name'].startswith('col_') or nd['lod'] > 0: continue
            P = arr[0] @ M[:3, :3].T+M[:3, 3]; q = P[arr[6]]; lo, hi = q[:, :, [0, 2]].min(1), q[:, :, [0, 2]].max(1); c = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); c = c/np.maximum(np.linalg.norm(c, axis=1), 1e-9)[:, None]; up = np.abs(c[:, 1]) > .5
            for k, (x, z) in enumerate(pts):
                s = np.nonzero(up & (lo[:, 0] <= x) & (hi[:, 0] >= x) & (lo[:, 1] <= z) & (hi[:, 1] >= z))[0]
                for a, b, d in q[s]:
                    e = (b[2]-d[2])*(a[0]-d[0])+(d[0]-b[0])*(a[2]-d[2])
                    if abs(e) < 1e-9: continue
                    u = ((b[2]-d[2])*(x-d[0])+(d[0]-b[0])*(z-d[2]))/e; v = ((d[2]-a[2])*(x-d[0])+(a[0]-d[0])*(z-d[2]))/e
                    if u >= -1e-6 and v >= -1e-6 and u+v <= 1+1e-6: y = u*a[1]+v*b[1]+(1-u-v)*d[1]; best[k] = y if best[k] is None else max(best[k], y)
    return best
