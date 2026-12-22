"""Converts .nxm models to binary glTF, for Blender, Godot or any other engine. Needs numpy only.
  python Tools/nxm2glb.py <out folder> <model.nxm> [...] [--godot]
Nodes, sockets, detail levels, material names, skeleton with weights and face shapes are kept. The baked data stays in COLOR_0:
red shade, green edge wear, blue random number per part, alpha glow mask. It is data for a shader, not a paint colour.
--godot names collision nodes the way Godot's importer expects them (-colonly, -convcolonly)."""
import json, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nxm
LOOK = {m['name']: m for m in json.load(open(os.path.join(HERE, '../Unity/Assets/Nexus/Resources/Data/materials.json'), encoding='utf8'))['materials']}

class Out:
    def __init__(self): self.b = bytearray(); self.views = []; self.acc = []
    def add(self, a, kind, target=None, norm=False, span=False):
        a = np.ascontiguousarray(a); self.b += b'\0'*(-len(self.b) % 4); v = dict(buffer=0, byteOffset=len(self.b), byteLength=a.nbytes); self.b += a.tobytes()
        if target: v['target'] = target
        self.views.append(v); q = dict(bufferView=len(self.views)-1, componentType={'float32': 5126, 'uint32': 5125, 'uint8': 5121}[a.dtype.name], count=len(a), type=kind)
        if norm: q['normalized'] = True
        if span: q['min'] = [float(x) for x in a.min(0)]; q['max'] = [float(x) for x in a.max(0)]
        self.acc.append(q); return len(self.acc)-1

FLIP = np.array([-1, 1, 1], np.float32)                       # Unity is left-handed, glTF right-handed: mirror x and turn the faces
def linear(c): return [float(((x+.055)/1.055)**2.4 if x > .04045 else x/12.92) for x in c[:3]]
def convert(src, dst, godot=False):
    h, b, start = nxm.load(src); o = Out(); mats = {}; J = dict(asset=dict(version='2.0', generator='Nexus nxm2glb'), scene=0, materials=[], meshes=[], nodes=[]); bones = h.get('bones') or []; F = lambda n, at: np.frombuffer(b, '<f4', n, at)
    def material(n):
        if n not in mats:
            m = LOOK.get(n, {}); c = m.get('color', [.8, .8, .8]); a = float(m.get('alpha', 1)); e = m.get('emission', [0, 0, 0]); q = dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=linear(c)+[a], metallicFactor=float(m.get('metallic', 0)), roughnessFactor=1-float(m.get('smoothness', .5))))
            if a < 1: q['alphaMode'] = 'BLEND'
            if max(e) > 0: q['emissiveFactor'] = [min(1., float(x)) for x in e]
            q['extras'] = dict(texture=m.get('tex'), tile=m.get('tile')); mats[n] = len(J['materials']); J['materials'].append(q)
        return mats[n]
    for m in h['meshes']:
        n, at = m['verts'], start+m['offset']; p = F(n*3, at).reshape(-1, 3)*FLIP; nr = F(n*3, at+12*n).reshape(-1, 3)*FLIP; l = np.linalg.norm(nr, axis=1, keepdims=True); nr = np.where(l > 1e-6, nr/np.maximum(l, 1e-6), np.array([0, 1, 0], np.float32)).astype(np.float32); uv = F(n*2, at+24*n).reshape(-1, 2).copy(); uv[:, 1] = 1-uv[:, 1]
        A = dict(POSITION=o.add(p, 'VEC3', 34962, span=True), NORMAL=o.add(nr, 'VEC3', 34962), TEXCOORD_0=o.add(uv, 'VEC2', 34962), COLOR_0=o.add(np.frombuffer(b, np.uint8, n*4, at+32*n).reshape(-1, 4), 'VEC4', 34962, norm=True)); e = at+36*n
        if m.get('skinned'):
            w = F(n*4, e+4*n).reshape(-1, 4).copy(); s = w.sum(1, keepdims=True); w[s[:, 0] < 1e-6] = [1, 0, 0, 0]; w /= w.sum(1, keepdims=True); j = np.frombuffer(b, np.uint8, n*4, e).reshape(-1, 4).copy(); j[w == 0] = 0
            A['JOINTS_0'] = o.add(j, 'VEC4', 34962); A['WEIGHTS_0'] = o.add(w, 'VEC4', 34962); e += 20*n
        idx = np.frombuffer(b, '<u4', m['indices'], e).reshape(-1, 3)[:, ::-1]; T = []
        for s in m.get('shapes', []):
            at = start+s['offset']; k = s['count']; i = np.frombuffer(b, '<u4', k, at); dp = np.zeros((n, 3), np.float32); dn = dp.copy(); dp[i] = F(k*3, at+4*k).reshape(-1, 3)*FLIP; dn[i] = F(k*3, at+16*k).reshape(-1, 3)*FLIP; T.append(dict(POSITION=o.add(dp, 'VEC3', span=True), NORMAL=o.add(dn, 'VEC3')))
        prim = [dict(attributes=A, indices=o.add(idx[s['first']//3:(s['first']+s['count'])//3].ravel(), 'SCALAR', 34963), material=material(s['mat']), **({'targets': T} if T else {})) for s in m['subs']]
        J['meshes'].append(dict(name=m['name'], primitives=prim, **({'weights': [0]*len(T), 'extras': dict(targetNames=[s['name'] for s in m['shapes']])} if T else {})))
    for d in h['nodes']:
        n = d['name']; col = n.startswith('col_'); q = dict(name=n+('-convcolonly' if d['collider'] == 'convex' else '-colonly') if godot and col else n, translation=[-d['p'][0], d['p'][1], d['p'][2]], rotation=[d['r'][0], -d['r'][1], -d['r'][2], d['r'][3]], extras=dict(lod=d['lod'], collider=d['collider']))
        if d['mesh'] >= 0:
            q['mesh'] = d['mesh']
            if h['meshes'][d['mesh']].get('skinned') and bones: q['skin'] = 0
        J['nodes'].append(q)
    first = len(J['nodes'])
    for x in bones: q = bones[x['parent']]['p'] if x['parent'] >= 0 else (0, 0, 0); J['nodes'].append(dict(name=x['name'], translation=[-(x['p'][0]-q[0]), x['p'][1]-q[1], x['p'][2]-q[2]]))
    for k, x in [(k, x['parent']) for k, x in enumerate(h['nodes'])]+[(first+k, first+x['parent'] if x['parent'] >= 0 else -1) for k, x in enumerate(bones)]:
        if x >= 0: J['nodes'][x].setdefault('children', []).append(k)
    if bones:
        M = np.tile(np.eye(4, dtype=np.float32), (len(bones), 1, 1)); M[:, 3, :3] = -np.array([x['p'] for x in bones], np.float32)*FLIP       # column-major
        J['skins'] = [dict(joints=list(range(first, first+len(bones))), skeleton=first, inverseBindMatrices=o.add(M.reshape(-1, 16), 'MAT4'))]
    J['scenes'] = [dict(name=h['name'], nodes=[k for k, x in enumerate(h['nodes']) if x['parent'] < 0]+[first+k for k, x in enumerate(bones) if x['parent'] < 0])]
    o.b += b'\0'*(-len(o.b) % 4); J.update(buffers=[dict(byteLength=len(o.b))], bufferViews=o.views, accessors=o.acc); t = json.dumps(J, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4)
    with open(dst, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(o.b))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(o.b), b'BIN\0')+bytes(o.b))

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--godot']; os.makedirs(a[0], exist_ok=True)
    for f in a[1:]: d = os.path.join(a[0], os.path.splitext(os.path.basename(f))[0]+'.glb'); convert(f, d, '--godot' in sys.argv); print(d, os.path.getsize(d)//1024, 'KiB')
