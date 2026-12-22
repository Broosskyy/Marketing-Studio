"""Project Nexus art pipeline: build meshes with Blender's Python module, export .nxm for Unity, render previews.

Conventions
  Blender space, metres, +Z up, models face +Y. Export converts to Unity (+Y up, facing +Z).
  A model is a tree of nodes. Nodes with a mesh object render, nodes without one are sockets.
  Vertex colour: R ambient occlusion, G convex edge wear, B random id per object, A mask (glow / shiny lines).
"""
import bpy, bmesh, json, math, os, struct, sys, tempfile, warnings
import numpy as np
from mathutils import Matrix, Quaternion, Vector

warnings.filterwarnings('ignore', category=DeprecationWarning)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'Unity/Assets/Nexus/Resources')
MATFILE = os.path.join(RES, 'Data/materials.json')
PREVIEW = os.path.join(ROOT, 'Docs/previews')
DRAFTS = os.path.join(os.environ.get('NEXUS_TMP') or os.path.join(tempfile.gettempdir(), 'nexus-drafts'), '')      # trial pictures, never part of the game
os.makedirs(DRAFTS, exist_ok=True)

# ---------------------------------------------------------------- scene and modelling helpers

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def _link(me, name):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def mat(name):
    """Material slot by library name. The look lives in materials.json."""
    m = bpy.data.materials.get(name)
    return m or bpy.data.materials.new(name)

def paint(ob, name):
    ob.data.materials.clear(); ob.data.materials.append(mat(name)); return ob

def from_arrays(name, verts, faces, material=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.update()
    if smooth: me.shade_smooth()
    ob = _link(me, name)
    if material: paint(ob, material)
    return ob

def apply(ob):
    """Bake all modifiers into the mesh."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    ob.modifiers.clear(); ob.data = me; return ob

def bevel(ob, width=.02, segments=2, angle=35, do_apply=True):
    m = ob.modifiers.new('bevel', 'BEVEL'); m.width = width; m.segments = segments; m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle); m.harden_normals = False; m.miter_outer = 'MITER_ARC'
    ob.data.shade_smooth()
    w = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60
    return apply(ob) if do_apply else ob

def box(size=(1, 1, 1), at=(0, 0, 0), material=None, bev=0, seg=2, rot=(0, 0, 0), name='box', taper=None):
    """Box centred on `at`. taper=(x,y) scales the top face. bev adds rounded edges."""
    x, y, z = (s / 2 for s in size); tx, ty = taper or (1, 1)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x*tx, -y*ty, z), (x*tx, -y*ty, z), (x*tx, y*ty, z), (-x*tx, y*ty, z)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = from_arrays(name, v, f, material, smooth=False)
    ob.data.transform(Matrix.Translation(at) @ euler(rot))
    return bevel(ob, bev, seg) if bev else ob

def euler(deg):
    from mathutils import Euler
    return Euler([math.radians(d) for d in deg]).to_matrix().to_4x4()

def move(ob, at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    ob.data.transform(Matrix.Translation(at) @ euler(rot) @ Matrix.Diagonal((*scale, 1)))
    if np.prod(scale) < 0: ob.data.flip_normals()
    return ob

def copy(ob, at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    n = _link(ob.data.copy(), ob.name); return move(n, at, rot, scale)

def lathe(profile, segments=32, material=None, axis='z', at=(0, 0, 0), name='lathe', arc=360, bev=0, smooth_angle=35):
    """Revolve [(radius, height), ...]. Points with radius 0 close the shape."""
    full = arc >= 360; n = segments if full else segments + 1
    v, f = [], []
    for r, h in profile:
        for i in range(n):
            a = math.radians(arc) * i / segments
            v.append((r * math.cos(a), r * math.sin(a), h))
    for j in range(len(profile) - 1):
        for i in range(segments):
            k = (i + 1) % n
            f.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i))
    ob = from_arrays(name, v, f, material)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()
    r = {'z': (0, 0, 0), 'x': (0, 90, 0), 'y': (-90, 0, 0)}[axis]
    ob.data.transform(Matrix.Translation(at) @ euler(r))
    if bev: return bevel(ob, bev, 2)
    return sharp(ob, smooth_angle)

def cyl(r=.5, h=1, segments=24, material=None, axis='z', at=(0, 0, 0), bev=0, r2=None, name='cyl'):
    """Capped cylinder / cone centred on `at`, with optional rounded rims."""
    r2 = r if r2 is None else r2; b = min(bev, h * .49, max(min(r, r2), 1e-4) * .9)
    if b > 0: p = [(0, -h/2), (r-b, -h/2), (r-b*.3, -h/2+b*.3), (r, -h/2+b), (r2, h/2-b), (r2-b*.3, h/2-b*.3), (r2-b, h/2), (0, h/2)]
    else: p = [(0, -h/2), (r, -h/2), (r2, h/2), (0, h/2)]
    return lathe(p, segments, material, axis, at, name, smooth_angle=50 if b else 35)

def sweep(path, profile, material=None, closed=False, cap=True, name='sweep', up=(0, 0, 1), scale=None, smooth_angle=40, closed_profile=True):
    """Sweep a 2D profile [(side, up)] along 3D points. scale: per-point factor or (side, up) pair."""
    P = [Vector(p) for p in path]; m, k = len(P), len(profile); v, f = [], []; up = Vector(up)
    for i, p in enumerate(P):
        a = P[(i-1) % m] if closed or i else P[0]; b = P[(i+1) % m] if closed or i < m-1 else P[-1]
        t = (b - a).normalized(); side = t.cross(up)
        side = side.normalized() if side.length > 1e-5 else Vector((1, 0, 0)); u = side.cross(t)
        s = scale[i] if scale is not None else 1; sx, sy = s if hasattr(s, '__len__') else (s, s)
        for x, y in profile: v.append(p + side * x * sx + u * y * sy)
    rows = m if closed else m - 1; cols = k if closed_profile else k - 1
    for i in range(rows):
        for j in range(cols):
            a, b = i*k+j, i*k+(j+1) % k; c, d = ((i+1) % m)*k+(j+1) % k, ((i+1) % m)*k+j
            f.append((a, b, c, d))
    if cap and not closed and closed_profile: f += [tuple(range(k))[::-1], tuple(range((m-1)*k, m*k))]
    ob = from_arrays(name, v, f, material)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    return sharp(ob, smooth_angle)

def circle(r, n=12, sy=1):
    return [(r*math.cos(2*math.pi*i/n), r*sy*math.sin(2*math.pi*i/n)) for i in range(n)]

def pipe(path, r, material=None, n=10, **k):
    return sweep(path, circle(r, n), material, **k)

def extrude(outline, depth, material=None, bev=0, axis='z', at=(0, 0, 0), holes=(), name='plate', seg=2):
    """Extrude a 2D polygon. axis z: outline in XY; y: outline in XZ (side/front panels); x: outline in YZ."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, -depth/2)) for x, y in outline]; bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces)); bmesh.ops.translate(bm, vec=(0, 0, depth), verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = _link(me, name)
    if material: paint(ob, material)
    R = {'z': Matrix(), 'y': Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), 'x': Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))}[axis]
    ob.data.transform(R)
    for h in holes:
        c = extrude(h, depth*3, material, axis=axis); cut(ob, c)
    ob.data.transform(Matrix.Translation(at))
    return bevel(ob, bev, seg) if bev else ob

def cut(ob, cutter, op='DIFFERENCE', keep=False):
    """Exact boolean, applied. The cutter is removed."""
    m = ob.modifiers.new('bool', 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = 'EXACT'
    apply(ob)
    if not keep: bpy.data.objects.remove(cutter)
    return ob

def sharp(ob, angle=35):
    ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=math.radians(angle)); return ob

def join(obs, name='joined'):
    """Join objects, keep materials and hard edges."""
    obs = [o for o in obs if o]
    if len(obs) == 1: obs[0].name = name; return obs[0]
    bpy.ops.object.select_all(action='DESELECT') if bpy.context.view_layer.objects.active else None
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.select_set(False)
    return o

def mirror(ob, axis=0):
    s = [1, 1, 1]; s[axis] = -1; return copy(ob, scale=s)

def decimate(ob, ratio):
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; return apply(ob)

def mask(ob, value):
    """Write the mask channel (vertex colour alpha) for a whole object, e.g. 1 for glowing or shiny lines."""
    me = ob.data; a = me.attributes.get('mask') or me.attributes.new('mask', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.full(len(me.vertices), value, np.float32)); return ob

# ---------------------------------------------------------------- mesh extraction

def _tris(ob):
    """Triangle soup with split normals: arrays per corner."""
    me = ob.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); nl, nv = len(me.loops), len(me.vertices)
    co = np.empty(nv*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv)
    no = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    tl = np.empty(nt*3, np.int32); me.loop_triangles.foreach_get('loops', tl)
    tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    tp = np.empty(nt, np.int32); me.loop_triangles.foreach_get('polygon_index', tp)
    if 'sdf_normal' in me.attributes:
        a = np.empty(nv*3, np.float32); me.attributes['sdf_normal'].data.foreach_get('vector', a); no = a.reshape(-1, 3)[lv]
    uv = None
    if ob.get('uv') == 'keep' and me.uv_layers.active:
        uv = np.empty(nl*2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[tl]
    paintmask = None
    if 'mask' in me.attributes:
        d = me.attributes['mask']; paintmask = np.empty(nv, np.float32); d.data.foreach_get('value', paintmask)
    names = [m.name if m else 'default' for m in me.materials] or ['default']
    return dict(co=co, lv=lv, P=co[lv[tl]], N=no[tl], V=lv[tl], mat=np.minimum(tm, len(names)-1), names=names, uv=uv, pm=paintmask, nv=nv, poly=tp)

def _box_uv(P):
    """Box projection in metres, one axis per triangle."""
    t = P.reshape(-1, 3, 3); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); ax = np.abs(n) + np.array([1e-6, 2e-6, 0]); a = ax.argmax(1)
    a = np.repeat(a, 3); uv = np.empty((len(P), 2), np.float32); s = np.repeat(np.sign(n[np.arange(len(n)), ax.argmax(1)]), 3); s[s == 0] = 1
    for k, (i, j, f) in enumerate(((1, 2, 1), (0, 2, -1), (0, 1, 1))):
        q = a == k; uv[q, 0] = P[q, i]*s[q]*f; uv[q, 1] = P[q, j]
    return uv

def _fib(n):
    i = np.arange(n)+.5; z = 1-i/n; r = np.sqrt(1-z*z); p = np.pi*(1+5**.5)*i
    return np.stack([r*np.cos(p), r*np.sin(p), z], 1)

def bake_ao(P, N, occP, rays=32, dist=1.5):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    sc = rs.EmbreeScene(); TriangleMesh(sc, occP.reshape(-1, 3, 3).astype(np.float32))
    N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
    h = np.where(np.abs(N[:, 2:3]) < .9, np.array([[0, 0, 1.]]), np.array([[1., 0, 0]])); T = np.cross(h, N); T /= np.linalg.norm(T, axis=1, keepdims=True); B = np.cross(N, T)
    dirs = _fib(rays); acc = np.zeros(len(P)); w = dirs[:, 2]
    o = (P + N*max(dist*2e-3, 5e-4)).astype(np.float32)
    for d, c in zip(dirs, w):
        D = (T*d[0]+B*d[1]+N*d[2]).astype(np.float32)
        r = sc.run(o, D, query='DISTANCE', dists=np.full(len(P), dist, np.float32)) if False else sc.run(o, D, query='DISTANCE')
        r = np.asarray(r); acc += c*np.where(r < dist, 1-(r/dist)**.7, 0)
    return np.clip(1-acc/w.sum(), 0, 1)

def _inner_shade(P, N, shade, occP, rays, dist):
    """Corners of a wide face often end inside a kerb or a wall and see no light, which turns the whole face black.
    Such faces are sampled again between their corners and their middle. P and N hold three corners for each triangle."""
    t = P.reshape(-1, 3, 3); s = shade.reshape(-1, 3); a = np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1)/2
    e = np.linalg.norm(t-np.roll(t, 1, 1), axis=2).max(1); q = np.flatnonzero((s.max(1) < 60/255) & (a > 2) & (2*a/np.maximum(e, 1e-9) > 1.2))
    if len(q):
        p = t[q]*.4+t[q].mean(1, keepdims=True)*.6; s[q] = bake_ao(p.reshape(-1, 3), N.reshape(-1, 3, 3)[q].reshape(-1, 3), occP, rays, dist).reshape(-1, 3)
    return s.ravel()

def _wear(d):
    """Convexity per vertex from the angle between vertex normals and neighbours."""
    P, V, nv = d['co'], d['V'].reshape(-1, 3), d['nv']; fn = np.cross(P[V[:, 1]]-P[V[:, 0]], P[V[:, 2]]-P[V[:, 0]]); vn = np.zeros((nv, 3))
    for k in range(3): np.add.at(vn, V[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); s = np.zeros(nv); c = np.zeros(nv)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        e = P[V[:, b]]-P[V[:, a]]; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
        np.add.at(s, V[:, a], -(e*vn[V[:, a]]).sum(1)); np.add.at(c, V[:, a], 1)
        np.add.at(s, V[:, b], (e*vn[V[:, b]]).sum(1)); np.add.at(c, V[:, b], 1)
    return np.clip(s/np.maximum(c, 1)*2.2, 0, 1)

# ---------------------------------------------------------------- model container and export

def _u(v): return [float(v[0]), float(v[2]), float(v[1])]
def _uq(q): return [-float(q[1]), -float(q[3]), -float(q[2]), float(q[0])]

class Model:
    """Tree of nodes. add() takes an object whose vertices are in MODEL space; pivot is the node origin in model space."""
    def __init__(self, name): self.name = name; self.nodes = []; self.bones = None
    def add(self, ob=None, node=None, parent=None, pivot=(0, 0, 0), rot=(0, 0, 0), lod=-1, collider='none', ao=True):
        """collider: none | mesh | convex | box. Nodes named col_* are invisible. lod: 0,1,2 for LODGroup members."""
        node = node or ob.name
        assert node not in [n['name'] for n in self.nodes], 'duplicate node '+node
        assert parent is None or parent in [n['name'] for n in self.nodes], 'missing parent '+str(parent)
        self.nodes.append(dict(name=node, ob=ob, parent=parent, pivot=Vector(pivot), rot=euler(rot).to_quaternion(), lod=lod, collider=collider, ao=ao)); return self
    def socket(self, node, at, parent=None, rot=(0, 0, 0)): return self.add(None, node, parent, at, rot)
    def tris(self, lod=None): return sum(len(_tris(n['ob'])['mat']) for n in self.nodes if n['ob'] and not n['name'].startswith('col_') and (lod is None or n['lod'] in (-1, lod)))
    def export(self, folder='', ao_rays=32, ao_dist=1.5, weights=None, morphs=None, packed=False):
        """Write Resources/Models/<folder>/<name>.nxm. weights: {node: (idx[nv,4], w[nv,4])} with self.bones=[(name,parent,(x,y,z))].
        morphs: {node: {name: (dp[nv,3], dn[nv,3])}}, stored sparse. packed: smaller file (NXM2), see _pack."""
        buf = bytearray(); meshes = []; nodes = []; index = {n['name']: i for i, n in enumerate(self.nodes)}
        data = {n['name']: _tris(n['ob']) for n in self.nodes if n['ob']}
        occ = {}
        for n in self.nodes:
            if n['ob'] and not n['name'].startswith('col_'): occ.setdefault(max(n['lod'], 0), []).append(data[n['name']]['P'])
        for ni, n in enumerate(self.nodes):
            M = Matrix.Translation(n['pivot']) @ n['rot'].to_matrix().to_4x4()
            par = self.nodes[index[n['parent']]] if n['parent'] else None
            L = (Matrix.Translation(par['pivot']) @ par['rot'].to_matrix().to_4x4()).inverted() @ M if par else M
            t, r, _ = L.decompose(); mi = -1
            if n['ob']:
                d = data[n['name']]; mi = len(meshes); P, N = d['P'], d['N']; vis = not n['name'].startswith('col_')
                uv = d['uv'] if d['uv'] is not None else _box_uv(P)
                C = np.full((len(P), 4), 255, np.uint8); rnd = (abs(hash_name(n['name']))+ni*37) % 256; C[:, 2] = rnd
                if vis:
                    o = np.concatenate(occ[max(n['lod'], 0)])
                    if ao_rays and n['ao']:
                        key = np.round(np.concatenate([P, N], 1), 3); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
                        shade = bake_ao(P[fi], N[fi], o, ao_rays, ao_dist)[inv.ravel()]
                        if not os.environ.get('NX_CORNER_SHADE'): shade = _inner_shade(P, N, shade, o, ao_rays, ao_dist)   # set it to get the files of version 0.2 back
                        C[:, 0] = (shade*255).astype(np.uint8)
                    C[:, 1] = (_wear(d)[d['V']]*255).astype(np.uint8)
                C[:, 3] = 255*np.clip(d['pm'][d['V']] if d['pm'] is not None else np.zeros(len(P)), 0, 1)
                Mi = np.array(M.inverted()); Pl = P @ Mi[:3, :3].T + Mi[:3, 3]; Nl = N @ Mi[:3, :3].T
                cols = [np.round(Pl, 5), np.round(Nl, 3), np.round(uv, 4), C.astype(np.float32)]
                w = weights and weights.get(n['name'])
                if w is not None: cols += [w[0][d['V']].astype(np.float32), w[1][d['V']].astype(np.float32)]
                mo = (morphs or {}).get(n['name'])
                if mo: cols.append(d['V'][:, None].astype(np.float32))
                A = np.concatenate(cols, 1).astype(np.float32)
                order = np.argsort(np.repeat(d['mat'], 3), kind='stable'); A = A[order]
                U, inv = np.unique(A, axis=0, return_inverse=True); inv = inv.ravel(); first = np.full(len(U), len(inv)); np.minimum.at(first, inv, np.arange(len(inv)))
                rank = np.argsort(np.argsort(first)); U = U[np.argsort(first)]; I = rank[inv].reshape(-1, 3)[:, ::-1]
                subs = []; cnt = np.bincount(d['mat'], minlength=len(d['names'])); s = 0
                for name, c in zip(d['names'], cnt):
                    if c: subs.append(dict(mat=name, first=int(s*3), count=int(c*3)))
                    s += c
                sw = [0, 2, 1]; off = len(buf)
                buf += U[:, 0:3][:, sw].astype('<f4').tobytes() + U[:, 3:6][:, sw].astype('<f4').tobytes() + U[:, 6:8].astype('<f4').tobytes() + U[:, 8:12].astype(np.uint8).tobytes()
                if w is not None: buf += U[:, 12:16].astype(np.uint8).tobytes() + U[:, 16:20].astype('<f4').tobytes()
                buf += I.astype('<u4').tobytes(); shapes = []
                for key, (dp, dn) in (mo or {}).items():
                    src = U[:, -1].astype(np.int64); a, b = np.round(dp[src], 5)[:, sw], np.round(dn[src], 3)[:, sw]; hit = np.flatnonzero((np.abs(a).max(1) > 1.5e-5) | (np.abs(b).max(1) > .004))
                    if len(hit): shapes.append(dict(name=key, count=len(hit), offset=len(buf))); buf += hit.astype('<u4').tobytes()+a[hit].astype('<f4').tobytes()+b[hit].astype('<f4').tobytes()
                meshes.append(dict(name=n['name'], verts=len(U), indices=int(I.size), offset=off, skinned=w is not None, subs=subs, **({'shapes': shapes} if shapes else {})))
            nodes.append(dict(name=n['name'], parent=index[n['parent']] if n['parent'] else -1, p=_u(t), r=_uq(r), mesh=mi, lod=n['lod'], collider=n['collider']))
        head = dict(version=1, name=self.name, nodes=nodes, meshes=meshes, bones=[dict(name=b[0], parent=[x[0] for x in self.bones].index(b[1]) if b[1] else -1, p=_u(b[2])) for b in self.bones] if self.bones else [])
        h = json.dumps(head, separators=(',', ':')).encode(); path = os.path.join(RES, 'Models', folder); os.makedirs(path, exist_ok=True); path = os.path.join(path, self.name+'.nxm')
        with open(path, 'wb') as f: f.write(b'NXM2'+struct.pack('<III', len(h), len(buf), 0)+h+_pack(bytes(buf)) if packed else b'NXM1'+struct.pack('<I', len(h))+h+bytes(buf))
        t = sum(m['indices'] for m in meshes)//3; print(f'{self.name}: {len(nodes)} nodes, {t} tris, {os.path.getsize(path)//1024} KiB'); return path

def _pack(b):
    """Body of an NXM2 file: byte planes of the 4 byte words, raw deflate. Undone in NxmImporter.Plain, Tools/nxm.py and the simulator."""
    import zlib
    c = zlib.compressobj(9, zlib.DEFLATED, -15); a = np.frombuffer(b, np.uint8).reshape(-1, 4).T.tobytes(); return c.compress(a)+c.flush()

def hash_name(s):
    h = 2166136261
    for c in s.encode(): h = ((h ^ c)*16777619) & 0xffffffff
    return h

# ---------------------------------------------------------------- previews

def _nodes(m):
    """Build an approximate Cycles version of the library material."""
    try: lib = {x['name']: x for x in json.load(open(MATFILE))['materials']}
    except FileNotFoundError: lib = {}
    d = dict(lib.get(m.name.split('|')[0], {})); d.update(color=list(m['tint']), **({'emission': list(m['tint'])} if d.get('glow') else {})) if 'tint' in m else None; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0])
    lin = lambda c: tuple((v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4) for v in c[:3])
    c = lin(d.get('color', [.7, .7, .7])); b.inputs['Metallic'].default_value = d.get('metallic', 0); b.inputs['Roughness'].default_value = 1-d.get('smoothness', .4)
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Coat Weight'].default_value = d.get('coat', 0); b.inputs['Coat Roughness'].default_value = .06
    e = d.get('emission', [0, 0, 0]); b.inputs['Emission Color'].default_value = (*lin(e), 1); b.inputs['Emission Strength'].default_value = d.get('glow', 0)
    if d.get('alpha', 1) < 1: b.inputs['Alpha'].default_value = d['alpha']
    t = d.get('tex'); f = os.path.join(RES, 'Textures', f'{t}_A.png') if t else ''
    if t and os.path.exists(f):
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); s = 1/d.get('tile', 1); mp.inputs['Scale'].default_value = (s, s, s); L(tc.outputs['UV'], mp.inputs[0])
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f, check_existing=True); L(mp.outputs[0], im.inputs[0])
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; mul.inputs[7].default_value = (*c, 1); L(im.outputs[0], mul.inputs[6]); L(mul.outputs[2], b.inputs['Base Color'])
        if d.get('cutout'): L(im.outputs[1], b.inputs['Alpha'])
        g = f.replace('_A.png', '_N.png')
        if os.path.exists(g):
            i2 = nt.nodes.new('ShaderNodeTexImage'); i2.image = bpy.data.images.load(g, check_existing=True); i2.image.colorspace_settings.name = 'Non-Color'; L(mp.outputs[0], i2.inputs[0])
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = d.get('bump', 1); L(i2.outputs[0], nm.inputs[1]); L(nm.outputs[0], b.inputs['Normal'])
        g = f.replace('_A.png', '_M.png')
        if os.path.exists(g):
            i3 = nt.nodes.new('ShaderNodeTexImage'); i3.image = bpy.data.images.load(g, check_existing=True); i3.image.colorspace_settings.name = 'Non-Color'; L(mp.outputs[0], i3.inputs[0])
            r = nt.nodes.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.inputs[1].default_value = -d.get('smoothness', .4)*2; r.inputs[2].default_value = 1; r.use_clamp = True; L(i3.outputs[1], r.inputs[0]); L(r.outputs[0], b.inputs['Roughness'])

def _preview_uv(ob):
    if ob.get('uv') == 'keep': return
    me = ob.data; me.calc_loop_triangles(); d = _tris(ob); tl = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('loops', tl)
    uv = np.zeros((len(me.loops), 2), np.float32); uv[tl] = _box_uv(d['P'])
    if not me.uv_layers: me.uv_layers.new()
    if me.uv_layers.active is None: me.uv_layers.active_index = 0
    me.uv_layers[0].data.foreach_set('uv', uv.ravel())

def preview(name, target=(0, 0, 1), dist=4, yaw=35, pitch=15, size=(900, 900), samples=24, lens=50, ground=True, sun=(45, 40), fog=False, path=None, hide=('col_',), exposure=0, bright=1.0):
    """Render the current scene to Docs/previews/<name>.png. yaw 0 looks at the model's front (+Y side), 90 at its right (+X)."""
    sc = bpy.context.scene; tmp = []
    for o in list(bpy.data.objects):
        if o.type == 'MESH': o.hide_render = any(o.name.startswith(h) for h in hide); _preview_uv(o)
    for m in bpy.data.materials: _nodes(m)
    if ground:
        me = bpy.data.meshes.new('_ground'); s = 4000; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); g = _link(me, '_ground'); gm = bpy.data.materials.new('_ground'); gm.use_nodes = True
        gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .15, .14, 1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .7; me.materials.append(gm); tmp.append(g)
    y, p = math.radians(yaw), math.radians(pitch); T = Vector(target); C = T + Vector((math.sin(y)*math.cos(p), math.cos(y)*math.cos(p), math.sin(p)))*dist
    cam = bpy.data.cameras.new('_cam'); cam.lens = lens; cam.clip_end = 5000; co = bpy.data.objects.new('_cam', cam); sc.collection.objects.link(co); co.location = C; co.rotation_euler = (T-C).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co; tmp.append(co)
    l = bpy.data.lights.new('_sun', 'SUN'); l.energy = 4*bright; l.angle = .02; l.color = (1, .86, .7); lo = bpy.data.objects.new('_sun', l); sc.collection.objects.link(lo); a, el = math.radians(yaw+sun[0]), math.radians(sun[1])
    lo.rotation_euler = Vector((math.sin(a)*math.cos(el), math.cos(a)*math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler(); tmp.append(lo)
    w = bpy.data.worlds.new('_w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground')
    gr = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], gr.inputs[0])
    gr.color_ramp.elements[0].color = (.55, .42, .3, 1); gr.color_ramp.elements[1].color = (.10, .22, .42, 1); gr.color_ramp.elements[1].position = .6; nt.links.new(gr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.1*bright
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.film_transparent = globals().get("TRANSPARENT", False)
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = exposure
    f = path or os.path.join(PREVIEW, name+'.png'); os.makedirs(os.path.dirname(f), exist_ok=True); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    for o in tmp: bpy.data.objects.remove(o)
    return f

if __name__ == '__main__':
    reset(); m = Model('_selftest'); m.add(box((1, 2, .5), (0, 0, .5), 'steel', .05), 'body', collider='box'); m.add(cyl(.2, 1, material='brass', axis='x', at=(0, 1, .5), bev=.02), 'axle', 'body', pivot=(0, 1, .5)); m.socket('muzzle', (0, 1.5, .5), 'axle')
    p = m.export(ao_rays=16); os.remove(p); preview('_selftest', path=DRAFTS+'self.png', target=(0, 0, .5))
