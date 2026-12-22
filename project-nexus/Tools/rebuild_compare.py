"""Compares a rebuilt Resources folder with the shipped one: checksums, geometry, pictures, sounds, animations, data. Used by rebuild.py."""
import collections, concurrent.futures as cf, glob, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nxm

# ---- models
def meshes(f):
    h, b, s = nxm.load(f); out = []
    for m in h['meshes']:
        n, o = m['verts'], s+m['offset']; F = lambda c, at: np.frombuffer(b, '<f4', c, at)
        out.append(dict(m=m, p=F(n*3, o).reshape(-1, 3), n=F(n*3, o+12*n).reshape(-1, 3), uv=F(n*2, o+24*n).reshape(-1, 2), c=np.frombuffer(b, np.uint8, n*4, o+32*n).reshape(-1, 4), i=np.frombuffer(b, '<u4', m['indices'], o+36*n+(20*n if m.get('skinned') else 0))))
    return h, out
def area(q):
    t = q['p'][q['i'].reshape(-1, 3)].astype(np.float64); return float(np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1).sum()/2)
def model(a, b):
    ha, A = meshes(a); hb, B = meshes(b); tri = [sum(len(q['i']) for q in X)//3 for X in (A, B)]; ver = [sum(len(q['p']) for q in X) for X in (A, B)]
    mats = [sorted({s['mat'] for q in X for s in q['m']['subs']}) for X in (A, B)]; same = [n['name'] for n in ha['nodes']] == [n['name'] for n in hb['nodes']] and len(A) == len(B)
    r = dict(tris=tri, verts=ver, nodes_equal=same, materials_equal=mats[0] == mats[1]); ar = [sum(map(area, X)) for X in (A, B)]; r['area'] = abs(ar[0]-ar[1])/max(ar[1], 1e-9)
    if mats[0] != mats[1]: r['materials'] = [sorted(set(mats[0])-set(mats[1])), sorted(set(mats[1])-set(mats[0]))]
    if not same: r['nodes'] = [len(ha['nodes']), len(hb['nodes'])]; return 'different', r
    full = [(x, y) for x, y in zip(A, B) if len(x['p']) and len(y['p'])]
    r['bounds'] = float(max([max(np.abs(x['p'].min(0)-y['p'].min(0)).max(), np.abs(x['p'].max(0)-y['p'].max(0)).max()) for x, y in full] or [0]))
    if all(x['p'].shape == y['p'].shape and len(x['i']) == len(y['i']) for x, y in zip(A, B)):
        r['position'] = float(max([np.abs(x['p']-y['p']).max() for x, y in full] or [0])); r['normal'] = float(max([np.abs(x['n']-y['n']).max() for x, y in full] or [0]))
        r['shade'] = int(max([np.abs(x['c'][:, 0].astype(int)-y['c'][:, 0]).max() for x, y in full] or [0]))
        if r['position'] <= 1e-3 and r['materials_equal']: return 'same shape', r
    size = float(max([np.ptp(y['p'], axis=0).max() for _, y in full] or [1]))
    if not r['materials_equal'] or abs(tri[0]-tri[1]) > .02*tri[1] or r['area'] > .01: return 'different', r
    if r['bounds'] <= max(.002, .002*size): return 'equivalent', r
    if 'heroes' in b.replace('\\', '/').split('/'):                                  # cloth solver and distance fields: folds move a little, so measure the real distance between both surfaces
        from scipy.spatial import cKDTree as K
        d = np.concatenate([np.r_[K(x['p']).query(y['p'])[0], K(y['p']).query(x['p'])[0]] for x, y in full])*1000; r['distance_mm'] = dict(mean=float(d.mean()), p99=float(np.percentile(d, 99)), max=float(d.max()))
        if d.mean() <= 1 and np.percentile(d, 99) <= 10: return 'equivalent', r
    return 'different', r

# ---- everything else
def picture(a, b):
    from PIL import Image
    x, y = Image.open(a), Image.open(b)
    if x.size != y.size or x.mode != y.mode: return 'different', dict(size=[x.size, y.size], mode=[x.mode, y.mode])
    d = np.abs(np.asarray(x).astype(int)-np.asarray(y).astype(int)); r = dict(mean=float(d.mean()), max=int(d.max())); return 'same shape' if d.max() == 0 else 'equivalent' if d.mean() <= 1.5 else 'different', r
def pcm(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-'], capture_output=True, check=True).stdout, '<i2').astype(np.float64)
def sound(a, b):
    x, y = pcm(a), pcm(b)
    if abs(len(x)-len(y)) > 64: return 'different', dict(length=[len(x), len(y)])
    n = min(len(x), len(y)); x, y = x[:n], y[:n]; e = float(np.sqrt(((x-y)**2).mean())); l = float(np.sqrt((y**2).mean())); r = dict(error_db=round(20*np.log10(max(e, 1e-3)/max(l, 1e-3)), 1), level_db=round(20*np.log10(max(np.sqrt((x**2).mean()), 1e-3)/max(l, 1e-3)), 2))
    return 'same shape' if e == 0 else 'equivalent' if r['error_db'] < -20 else 'different', r
def clips(a, b):
    def load(f):
        q = open(f, 'rb').read(); n = int.from_bytes(q[4:8], 'little'); return json.loads(q[8:8+n]), np.frombuffer(q, '<f4', offset=8+n)
    (h, x), (g, y) = load(a), load(b)
    if h != g or x.shape != y.shape: return 'different', dict(clips=[len(h['clips']), len(g['clips'])], values=[len(x), len(y)])
    d = float(np.abs(x-y).max()); return 'same shape' if d <= 1e-3 else 'different', dict(max=d)
def data(a, b):
    x, y = json.load(open(a, encoding='utf8')), json.load(open(b, encoding='utf8')); w = [0.]; bad = []
    def walk(p, q, at):
        if isinstance(p, (int, float)) and isinstance(q, (int, float)): w[0] = max(w[0], abs(p-q))
        elif type(p) != type(q): bad.append(at)
        elif isinstance(p, dict): [walk(p[k], q[k], at+'.'+k) if k in p and k in q else bad.append(at+'.'+k) for k in {**p, **q}]
        elif isinstance(p, list): bad.append(f'{at} {len(p)}/{len(q)}') if len(p) != len(q) else [walk(i, j, at+'[]') for i, j in zip(p, q)]
        elif p != q: bad.append(at)
    walk(x, y, ''); r = dict(max=w[0], other=len(bad), where=bad[:6]); return 'same shape' if not bad and w[0] <= 1e-3 else 'equivalent' if not bad and w[0] <= .05 else 'different', r

def one(job):
    k, a, b = job
    if not os.path.exists(a): return k, 'missing', {}
    if open(a, 'rb').read() == open(b, 'rb').read(): return k, 'identical', {}
    try: return (k, *{'.nxm': model, '.png': picture, '.jpg': picture, '.ogg': sound, '.bytes': clips, '.json': data}.get(os.path.splitext(k)[1], lambda *_: ('different', {}))(a, b))
    except Exception as e: return k, 'different', dict(error=repr(e)[:200])

def report(new, old, path):
    skip = lambda k: k.endswith(('.meta', '.ttf')) or k.startswith(('Data/loc/', 'Shaders/', 'UI/OFL')) or k == 'Data/materials.json'       # written by hand
    keys = sorted(k for k in (os.path.relpath(f, old).replace('\\', '/') for f in glob.glob(old+'/**/*.*', recursive=True) if os.path.isfile(f)) if not skip(k))
    with cf.ThreadPoolExecutor(8) as p: res = {k: dict(state=s, **r) for k, s, r in p.map(one, [(k, os.path.join(new, k), os.path.join(old, k)) for k in keys])}
    extra = sorted(k for k in (os.path.relpath(f, new).replace('\\', '/') for f in glob.glob(new+'/**/*.*', recursive=True) if os.path.isfile(f)) if not skip(k) and k not in res)
    json.dump(dict(files=res, extra=extra), open(path, 'w'), indent=1); t = collections.defaultdict(collections.Counter); group = lambda k: '/'.join(k.split('/')[:2]) if k.startswith(('Models/', 'Textures/people')) else k.split('/')[0]
    for k, v in res.items(): t[group(k)][v['state']] += 1; t['all'][v['state']] += 1
    S = ['identical', 'same shape', 'equivalent', 'different', 'missing']; print(f'{"":20}'+''.join(f'{s:>12}' for s in S))
    for g, c in t.items(): print(f'{g:20}'+''.join(f'{c[s]:12}' for s in S))
    print('extra files:', extra[:20])
