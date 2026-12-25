"""Simple versions of all trees and houses of a cell of 128 m in one mesh, shown while the cell is not loaded. Run by layout.py."""
from nxo import *
import glob
from view import load
SMALL = {}
def simple(m):
    """Third level of a model with few triangles: list of (material, mesh)."""
    if m not in SMALL:
        P = [(mt, Mesh(p, f, n, uv, c)) for mt, p, n, uv, c, f in load(m, 2)]
        if 'tree_' in m:
            keep = []
            for mt, q in P:
                if mt in ('bark', 'harren_bark_white') and ('fir' in m or 'oak' in m): continue
                if mt == 'harren_crown_fir': a = q.f.reshape(-1, 12, 3)[[0, 2]].reshape(-1, 3); q = Mesh(q.v, a[::1], q.n, q.uv, q.c)
                if mt.startswith('harren_oak') or mt == 'harren_birch': k = len(q.f)//2; s = np.arange(0, k, 3); f = np.stack([s*2, s*2+1], 1).ravel(); q = Mesh(q.v, q.f[f], q.n, q.uv, q.c); ctr = q.v[q.f].reshape(-1, 6, 3).mean(1); i = q.f.reshape(-1, 6); v = q.v.copy(); [v.__setitem__(np.unique(a), c+(q.v[np.unique(a)]-c)*1.6) for a, c in zip(i, ctr)]; q = Mesh(v, q.f, q.n, q.uv, q.c)
                keep.append((mt, q))
            P = keep
        SMALL[m] = P
    return SMALL[m]
def blocks(I, KIND):
    out = []; cells = {}; [os.remove(f) for f in glob.glob(RES+'/Models/far/harren_*.nxm')]
    for i in I:
        if KIND.get(i['m']) == 1 and any(q in i['m'] for q in ('tree_', 'house_', 'farm_', 'church', 'tavern', 'guildhall', 'smithy', 'mill', 'station')): cells.setdefault((math.floor(i['p'][0]/128), math.floor(i['p'][2]/128)), []).append(i)
    n = 0
    for (a, b), L in sorted(cells.items()):
        by = {}; c = np.array([(a+.5)*128, 0, (b+.5)*128])
        for i in L:
            sw = dict(q.split('>') for q in i.get('v', '').split(',') if '>' in q); M_ = T(np.array(i['p'])-c, i['yaw'], i['s'])
            for mt, q in simple(i['m']): by.setdefault(sw.get(mt, mt), []).append(Mesh((q.v @ M_[:3, :3].T)+M_[:3, 3], q.f, q.n @ (M_[:3, :3].T/i['s']), q.uv, q.c))
        m = Model(); [m.add(k, join(v)) for k, v in by.items()]; name = f'harren_{a+20}_{b+20}'; import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): write(name, [m], (), rays=0, folder='far', keepc=True, coarse=32)
        n += sum(len(q.f) for _, q in m.parts); out.append(dict(n=name, t=0, x=a, z=b))
    print('far blocks', len(out), 'triangles', n); return out
