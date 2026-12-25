"""Writes game models (.nxm, see Art/nx.py) from numpy meshes. No Blender. Axes are those of Unity already, so nothing is swapped.
A model has up to three levels of detail (vista Models: meshes by material) and invisible colliders. The vertex colour is made here: R ambient occlusion by rays, G edge wear, B a random number per part, A mask."""
import json, os, struct, zlib
from plan import *
from kit import *
from vista import Model
RES = os.path.join(ROOT, 'Unity/Assets/Nexus/Resources'); OUTM = os.path.join(RES, 'Models/harren'); STAT = {}
sys.path.insert(0, HERE)

def fixed(m):
    """Triangles wound so that the front is where the normals point. Empty ones go."""
    a, b, c = (m.v[m.f[:, k]] for k in range(3)); n = np.cross(b-a, c-a); keep = np.linalg.norm(n, axis=1) > 1e-9; back = (n*(m.n[m.f].sum(1))).sum(1) < 0; f = m.f.copy(); f[back] = f[back][:, ::-1]; return Mesh(m.v, f[keep], m.n, m.uv, m.c)
def shade(P, N, occ, rays=32, dist=2.5):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    sc = rs.EmbreeScene(); TriangleMesh(sc, occ.astype(np.float32)); N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); h = np.where(np.abs(N[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); U = np.cross(h, N); U /= np.linalg.norm(U, axis=1, keepdims=True); B = np.cross(N, U)
    i = np.arange(rays)+.5; z = 1-i/rays; r = np.sqrt(1-z*z); p = pi*(1+5**.5)*i; acc = np.zeros(len(P)); o = (P+N*max(dist*3e-3, 6e-3)).astype(np.float32)
    for a, b, w in zip(r*np.cos(p), r*np.sin(p), z): t = np.asarray(sc.run(o, (U*a+B*b+N*w).astype(np.float32), query='DISTANCE')); acc += w*np.where(t < dist, 1-(t/dist)**.7, 0)
    return np.clip(1-acc/z.sum(), 0, 1)
def q32(a, step): return (np.round(np.asarray(a, np.float64)/step)*step).astype('<f4')   # few bits in the mantissa, packs well

def box_col(name, size, at, yaw=0, pitch=0):
    """Box collider: size, centre, turned. Stairs as a ramp: pitch in degrees, positive falls towards +z."""
    x, y, z = np.asarray(size, float)/2; v = np.array([[a*x, b*y, c*z] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]); f = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    a, b = math.radians(yaw)/2, math.radians(pitch)/2; q = [math.cos(a)*math.sin(b), math.sin(a)*math.cos(b), -math.sin(a)*math.sin(b), math.cos(a)*math.cos(b)]; return dict(name='col_'+name, mesh=Mesh(v, f), kind='box', p=[float(k) for k in at], r=q)
def mesh_col(name, m, convex=False): return dict(name='col_'+name, mesh=fixed(m), kind='convex' if convex else 'mesh', p=[0, 0, 0], r=[0, 0, 0, 1])
def moved(cols, M, tag=''):
    """Colliders of a part that is built into something larger."""
    out = []; yaw = math.degrees(math.atan2(M[0, 2], M[2, 2])); a = math.radians(yaw)/2; Q = np.array([0, math.sin(a), 0, math.cos(a)]); s = np.linalg.norm(M[:3, 0])
    for c in cols:
        p = M[:3, :3] @ np.array(c['p'])+M[:3, 3]; x2, y2, z2, w2 = c['r']; x1, y1, z1, w1 = Q; r = [w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2]; m = c['mesh']; out.append(dict(name=c['name']+tag, mesh=Mesh(m.v*s, m.f, m.n) if s != 1 else m, kind=c['kind'], p=[float(k) for k in p], r=[float(k) for k in r]))
    return out

def write(name, lods, cols=(), rays=40, dist=2.5, floor=True, folder='harren', occ=None, keepc=False, sockets=(), collide0=False, base='lod', coarse=1):
    """lods: list of vista Models (1 to 3). keepc: vertex colours are finished already. collide0: the first level is its own collider (ground)."""
    buf = bytearray(); meshes = []; nodes = []; tri = []
    def put(nm, m, subs, rgba):
        off = len(buf); u = np.concatenate([q32(m.v, coarse/1024), q32(m.n, min(coarse, 8)/128), q32(m.uv, min(coarse, 16)/512)], 1); K = np.concatenate([u.view('<u4').reshape(len(u), -1), rgba.view('<u4').reshape(-1, 1)], 1); K, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); rank = np.argsort(np.argsort(first)); o = np.argsort(first); K = K[o]; I = rank[inv][m.f]
        buf.extend(K[:, :3].tobytes()+K[:, 3:6].tobytes()+K[:, 6:8].tobytes()+K[:, 8].tobytes()+I.astype('<u4').tobytes()); meshes.append(dict(name=nm, verts=len(K), indices=int(I.size), offset=off, skinned=False, subs=subs)); return len(meshes)-1
    for k, mo in enumerate(lods):
        if mo is None: continue
        ms = {}; rng = np.random.default_rng(len(name)*7+k)
        for n, m in mo.parts:
            m = fixed(m)
            if not len(m.f): continue
            if not keepc and n != 'harren_fall': c = np.zeros((len(m.v), 4), np.float32); c[:, 2] = m.c[:, 2] if getattr(m, 'c', None) is not None and (m.c[:, 2] != 1).any() else rng.random(); c[:, 3] = 0; c[:, 1] = np.where(m.c[:, 1] == 1, 0, m.c[:, 1]); m = Mesh(m.v, m.f, m.n, m.uv, c)
            ms.setdefault(n, []).append(m)
        names = sorted(ms); js = [join(ms[n]) for n in names]; J = join(js); subs = []; s = 0
        for n, j in zip(names, js): subs.append(dict(mat=n, first=int(s*3), count=int(len(j.f)*3))); s += len(j.f)
        C = J.c.copy()
        if not keepc and rays:
            O = J.v[J.f] if occ is None else np.concatenate([J.v[J.f], occ])
            if floor: a, b = J.v.min(0)-6, J.v.max(0)+6; g = 0 if floor is True else floor; O = np.concatenate([O, np.array([[[a[0], g, a[2]], [a[0], g, b[2]], [b[0], g, b[2]]], [[a[0], g, a[2]], [b[0], g, b[2]], [b[0], g, a[2]]]])])
            key = np.concatenate([np.round(J.v, 2), np.round(J.n, 1)], 1); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); C[:, 0] = shade(J.v[fi].astype(float), J.n[fi].astype(float), O, rays if k == 0 else max(rays//2, 12), dist)[inv.ravel()]
            C[:, 0] = .12+.88*C[:, 0]
        elif not keepc: C[:, 0] = 1
        own = np.concatenate([np.full(len(j.v), n == 'harren_fall') for n, j in zip(names, js)]); C[own] = J.c[own]
        rgba = np.round(np.clip(C, 0, 1)*255).astype(np.uint8).copy(); i = put(base+'%d' % k, J, subs, rgba); lod = k if len(lods) > 1 else -1; nodes.append(dict(name=base+'%d' % k, parent=-1, p=[0, 0, 0], r=[0, 0, 0, 1], mesh=i, lod=lod, collider='mesh' if collide0 and k == 0 else 'none')); tri.append(len(J.f))
    seen = {}
    for c in cols:
        n = c['name']; seen[n] = seen.get(n, 0)+1; n = n if seen[n] == 1 else f'{n}_{seen[n]}'; m = c['mesh']; i = put(n, m, [dict(mat='default', first=0, count=int(m.f.size))], np.full((len(m.v), 4), 255, np.uint8)); nodes.append(dict(name=n, parent=-1, p=c['p'], r=c['r'], mesh=i, lod=-1, collider=c['kind']))
    for n, p, yaw in sockets: nodes.append(dict(name=n, parent=-1, p=[float(k) for k in p], r=[0, math.sin(math.radians(yaw)/2), 0, math.cos(math.radians(yaw)/2)], mesh=-1, lod=-1, collider='none'))
    h = json.dumps(dict(version=1, name=name, nodes=nodes, meshes=meshes, bones=[]), separators=(',', ':')).encode(); z = zlib.compressobj(9, zlib.DEFLATED, -15); body = z.compress(np.frombuffer(bytes(buf), np.uint8).reshape(-1, 4).T.tobytes())+z.flush()
    f = os.path.join(os.path.dirname(OUTM), folder); os.makedirs(f, exist_ok=True); f = f'{f}/{name}.nxm'; data = b'NXM2'+struct.pack('<III', len(h), len(buf), 0)+h+body
    if not os.path.exists(f) or open(f, 'rb').read() != data: open(f, 'wb').write(data)
    STAT[name] = (tri, len(data)//1024); print(f'{name}: {tri} tris, {len(cols)} col, {len(data)//1024} KiB', flush=True)
