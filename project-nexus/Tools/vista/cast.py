"""Figures of the helper `figures` as models of a scene: figure('A1') reads .pipeline/cast/A1.npz (format: .pipeline/multiverse.md).
Every part becomes a material with one roughness, metal, glow and so on, the colour stays per vertex. `python cast.py` writes a test figure and checks the way in and out."""
from vista import *
_r = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/'); CAST = (_r.split('/wt/')[0]+'/project-nexus' if '/wt/' in _r else _r)+'/.pipeline/cast/'   # the main folder, also when called from a working copy
_seen = {}
def have(id): return os.path.exists(CAST+id+'.npz')
def arrived(): return sorted(f[:-4] for f in os.listdir(CAST) if f.endswith('.npz') and '.tmp' not in f) if os.path.isdir(CAST) else []
def _srgb(c): c = np.clip(np.asarray(c, float), 0, 1); return tuple(np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055))
def stuff(name, col, m, glow=5., flat=False):
    """One of our materials from the six numbers roughness, metal, emission, transmission, subsurface, coat."""
    rough, metal, em, tr, sss, coat = (float(x) for x in m); a = _srgb(col)
    if flat: return mat(name, 'flat', (0, 0, 0), e=a, power=1., bump=0, spec=0)      # the comparison picture: colour without light
    if em > 0: return mat(name, 'flat', a, e=a, power=glow*max(em, .3), light=True, bump=0)
    if tr > .9: return mat(name, 'ice', a, _srgb(1-.8*np.clip(col, 0, 1)), _srgb(.35+.65*np.clip(col, 0, 1)), k=(0, 3., .04, .25*rough), rough=max(rough, .03))
    if metal > .5: return mat(name, 'metal', a, _srgb(np.asarray(col)*.45), k=(.12, 0), rough=max(rough, .12), scale=6, bump=.4)
    return mat(name, 'skin' if sss > 0 else 'flat', a, a, k=(0,), rough=max(.08, rough*(1-.6*coat)), spec=1+coat*.6, trans=min(tr, .6), bump=.3)
def figure(id, folder=CAST, glow=5., flat=False, mirror=True, paint=None):
    """Model of a figure, feet on y = 0, facing +z. mirror: the files are right-handed, our scenes are left-handed. paint: function (name of the part, colours) -> colours."""
    key = (id, folder, glow, flat, paint and paint.__name__)
    if key not in _seen:
        z = np.load(folder+id+'.npz'); m = Model(); names = [str(n) for n in z['names']]; n = sum(1 for k in z.files if k[0] == 'v' and k[1:].isdigit())
        for i in range(n):
            v, f, nn, c, p = z[f'v{i}'].copy(), z[f'f{i}'], z[f'n{i}'].copy(), z[f'c{i}'], z[f'm{i}']
            if not len(f): continue
            if mirror: v[:, 0] *= -1; nn[:, 0] *= -1; f = f[:, ::-1]
            if paint: c = np.asarray(paint(names[i] if i < len(names) else '', c), np.float32)
            top = np.maximum(np.percentile(c, 99, axis=0), .004); q = np.ones((len(v), 4), np.float32); q[:, :3] = np.clip(c/top, 0, 1)
            m.add(stuff(f'cast_{id}_{i}{"_flat" if flat else ""}', top, p, glow, flat), Mesh(v, f, nn, None, q))
        m.height = float(z['height']) if 'height' in z.files else max(float(x.v[:, 1].max()) for _, x in m.parts); _seen[key] = m
    return _seen[key]
def write(id, model, look, folder=CAST):
    """The way back, for tests: a Model of ours as such a file. look: {material: (colour linear, six numbers)}."""
    o = {}; os.makedirs(folder, exist_ok=True); hi = 0
    for i, (n, x) in enumerate(model.parts): c, p = look[n]; v = x.v.copy(); nn = x.n.copy(); v[:, 0] *= -1; nn[:, 0] *= -1; o.update({f'v{i}': v.astype(np.float32), f'f{i}': x.f[:, ::-1].astype(np.int32), f'n{i}': nn.astype(np.float32), f'c{i}': np.asarray(c, np.float32)*x.c[:, :3], f'm{i}': np.array(p, np.float32)}); hi = max(hi, float(v[:, 1].max()))
    np.savez_compressed(folder+id+'.npz', names=np.array([n for n, _ in model.parts]), height=np.float32(hi), **o)
def check(id, folder=CAST):
    """Says what a file holds and whether it can be used."""
    z = np.load(folder+id+'.npz'); n = sum(1 for k in z.files if k[0] == 'v' and k[1:].isdigit()); V = [z[f'v{i}'] for i in range(n)]; F = [z[f'f{i}'] for i in range(n)]; bad = []
    for i in range(n):
        if len(F[i]) and F[i].max() >= len(V[i]): bad.append(f'part {i}: face points to a missing vertex')
        if not all(np.isfinite(z[f'{k}{i}']).all() for k in 'vnc'): bad.append(f'part {i}: not a number')
        if len(F[i]): a, b, c = (V[i][F[i][:, k]] for k in range(3)); g = np.cross(b-a, c-a); s = float((np.einsum('ij,ij->i', g, z[f'n{i}'][F[i][:, 0]]) > 0).mean()); s < .8 and bad.append(f'part {i}: only {s:.0%} of the faces look along their normals')
    lo = min(v[:, 1].min() for v in V if len(v)); hi = max(v[:, 1].max() for v in V if len(v)); print(id, n, 'parts', f'{sum(len(f) for f in F)/1e6:.2f} M triangles, from {lo:.2f} to {hi:.2f} m, looks like', {str(z["names"][i]): z[f'm{i}'].round(2).tolist() for i in range(min(n, 4))}, 'faults:', bad or 'none', flush=True); return not bad
if __name__ == '__main__':
    t = Model(('a', ball(.4, 3, (0, 1.4, 0))), ('b', ball(.5, 3, (.05, .5, 0), (.5, 1, .3))), ('c', ball(.07, 2, (.15, 1.5, .37)))); F_ = OUT+'/cast_test/'; look = dict(a=((.6, .1, .05), (.4, 0, 0, 0, .5, .3)), b=((.8, .6, .2), (.25, 1, 0, 0, 0, 0)), c=((.3, .8, 1), (.3, 0, 1, 0, 0, 0)))
    write('TEST', t, look, F_); assert check('TEST', F_); m = figure('TEST', F_); assert [len(x.f) for _, x in m.parts] == [len(x.f) for _, x in t.parts]; assert max(np.abs(a.v-b.v).max() for (_, a), (_, b) in zip(m.parts, t.parts)) < 1e-6, 'moved'; assert abs(m.height-1.8) < .01; print('test figure: written, read, same shape and side'); [check(i) for i in arrived()]
