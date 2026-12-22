"""Draws the 3D part of a simulation dump with Blender Cycles, to check cameras, poses and composition. No particles, no game shaders: NOT a Unity screenshot.
Usage (python with bpy): render_scene.py dump.json out.png [width] [samples] [max distance]"""
import json, math, os, sys, time
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/../../Art'); sys.path.insert(0, H+'/..')
import bpy, nx, nxm
from mathutils import Matrix, Quaternion, Vector
RES = H+'/../../Unity/Assets/Nexus/Resources/'; SW = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float); files = {}; meshes = {}
def quat(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def trs(p, q, s): m = np.eye(4); m[:3, :3] = quat(q)*np.array(s); m[:3, 3] = p; return m
def data(f, i):
    if f not in files: files[f] = nxm.load(RES+f)
    h, b, s = files[f]; m = h['meshes'][i]; n = m['verts']; o = s+m['offset']; g = lambda k, c, t='<f4': np.frombuffer(b, t, n*c, o+k*n).reshape(-1, c); sk = m['skinned']
    return h, m, g(0, 3), g(24, 2), g(32, 4, np.uint8), (g(36, 4, np.uint8), g(40, 4)) if sk else None, np.frombuffer(b, '<u4', m['indices'], o+(56 if sk else 36)*n).reshape(-1, 3)
def build(P, F, uv, col, subs, mats):
    me = bpy.data.meshes.new('m'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P[:, [0, 2, 1]].astype(np.float32).ravel()); F = F[:, ::-1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); idx = np.zeros(len(F), np.int32)
    if subs:
        k = 0
        for j, s in enumerate(subs): c = s['count']//3; idx[k:k+c] = j; k += c
    me.polygons.foreach_set('material_index', idx)
    if uv is not None: l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv[F.ravel()].astype(np.float32).ravel())
    if col is not None: a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', (col/255).astype(np.float32).ravel())
    me.update(calc_edges=True); me.shade_smooth()
    for m in mats:
        b = nx.mat(m.split('|')[0]) if '|' not in m else bpy.data.materials.get(m) or bpy.data.materials.new(m); me.materials.append(b)
    return me
def main(src, out, width=960, samples=12, far=900):
    t = time.time(); d = json.load(open(src)); nx.reset(); cam = np.array(d['cam']['p']); fwd = quat(d['cam']['q'])@np.array([0, 0, 1.]); n = 0; skip = set()
    for e in d['items']:
        ms = e['mats']; sh = (ms[0] or {}).get('sh') if ms else None
        if sh in ('Fx', 'Water') or not ms or e['off'] or e['d'] > far: continue
        v = np.array(e['p'])-cam; dist = np.linalg.norm(v)
        if dist > 90 and v@fwd < -30 and e['d'] > 60: continue
        names = tuple((m or {}).get('n', 'x') for m in ms); lod = -1
        if e['f']:
            h = files.setdefault(e['f'], None) or files.__setitem__(e['f'], nxm.load(RES+e['f'])) or files[e['f']]; nd = next(x for x in h[0]['nodes'] if x['mesh'] == e['i']); lod = nd['lod']
            if lod >= 0:
                has = {x['lod'] for x in h[0]['nodes'] if x['mesh'] >= 0 and x['lod'] >= 0}; want = min(max(has), 0 if e['d'] < 70 else 1 if e['d'] < 350 else 2)
                if lod != want: continue
        for q in ms:
            if q and '|' in q['n'] and not bpy.data.materials.get(q['n']): bpy.data.materials.new(q['n'])['tint'] = q['c'][:3]
        M = trs(e['p'], e['q'], e['s'])
        if e['bones']:
            h, m, P, uv, col, (bi, bw), F = data(e['f'], e['i']); B = np.stack([trs(*b) for b in e['bones']]); bind = np.stack([np.linalg.inv(trs(b['p'], (0, 0, 0, 1), (1, 1, 1))) for b in h['bones']]); K = B@bind; w = bw/np.maximum(bw.sum(1, keepdims=True), 1e-6); Q = np.concatenate([P, np.ones((len(P), 1))], 1); R = np.zeros((len(P), 3))
            for j in range(4): R += w[:, j:j+1]*np.einsum('nij,nj->ni', K[bi[:, j]], Q)[:, :3]
            me = build(R, F, uv, col, m['subs'], names); M = np.eye(4)
        elif e['f']:
            k = (e['f'], e['i'], names)
            if k not in meshes: h, m, P, uv, col, _, F = data(e['f'], e['i']); meshes[k] = build(P, F, uv, col, m['subs'], names)
            me = meshes[k]
        elif e['v']: me = build(np.array(e['v']).reshape(-1, 3), np.array(e['t']).reshape(-1, 3), None, None, None, names)
        else: continue
        o = bpy.data.objects.new(e['n'].replace('col_', 'c_'), me); o['uv'] = 'keep' if e['f'] else ''; bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix((SW@M@SW).tolist()); n += 1
    for l in sorted(d.get('lights', []), key=lambda l: np.linalg.norm(np.array(l['p'])-cam))[:32]:
        q = bpy.data.lights.new('l', 'SPOT' if l['spot'] else 'POINT'); q.energy = l['i']*12.6*4; q.color = l['c'][:3]; q.shadow_soft_size = .15; o = bpy.data.objects.new('l', q); o.location = np.array(l['p'])[[0, 2, 1]]
        if l['spot']: q.spot_size = math.radians(l['spot']); o.rotation_euler = Vector(np.array(l['d'])[[0, 2, 1]]).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.collection.objects.link(o)
    w, hgt = width, width*9//16; c = cam[[0, 2, 1]]; f = fwd[[0, 2, 1]]; D = 10; tgt = c+f*D; b = -f; yaw = math.degrees(math.atan2(b[0], b[1])); pit = math.degrees(math.asin(max(-1, min(1, b[2])))); lens = 36/2/math.tan(math.radians(d['cam']['fov'])/2)/(16/9)
    s = -np.array(d['sun'])[[0, 2, 1]]; sy = math.degrees(math.atan2(s[0], s[1])); nx.preview('x', target=tuple(tgt), dist=D, yaw=yaw, pitch=pit, lens=lens, size=(w, hgt), samples=samples, ground=False, sun=(sy-yaw, max(8, math.degrees(math.asin(s[2]/np.linalg.norm(s))))), exposure=.2, path=out)
    print(os.path.basename(src), n, 'objects', round(time.time()-t), 's', flush=True)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], *(int(a) for a in sys.argv[3:]))
