"""Strassenmoebel von Poly Haven (CC0, vorher mit hol.py geholt) fuers Spiel packen: python3 moebel.py <Ordner mit mod/> <ziel, godot/data/moebel>"""
import sys, os, json, struct, io
import numpy as np
from PIL import Image
# Name im Spiel: Modell, Teile (Anfang des Knotennamens), hoechstens so viele Dreiecke, Bildbreite
L = {'bank': ('modular_street_seating', ['crossbar', 'legs_', 'suspended_support_01', 'back_support', 'arm_rest', 'seat', '!seat_bench'], 512), 'tonne': ('metal_trash_can', ['metal_trash_can', '!rust'], 1024), 'kasten': ('utility_box_02', [''], 1024), 'kasten2': ('utility_box_01', [''], 1024), 'kuebel': ('planter_box_02', [''], 1024), 'kuebel2': ('planter_box_01', [''], 1024), 'tisch': ('outdoor_table_chair_set_01', [''], 1024), 'plane': ('covered_car', [''], 1024), 'betonwand': ('concrete_road_barrier', [''], 1024), 'sack': ('trashbag', [''], 512), 'kiste': ('wooden_crate_01', [''], 512),
     'klima': ('exterior_aircon_unit', ['exterior_aircon_unit', '!rust'], 512), 'fels1': ('rock_moss_set_01', ['rock_moss_set_01_rock04'], 1024), 'fels2': ('rock_moss_set_01', ['rock_moss_set_01_rock06'], 1024)}
Z = {5126: ('f4', 4), 5123: ('u2', 2), 5125: ('u4', 4), 5121: ('u1', 1)}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def dreh(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def lies(d, a, teile):
    g = json.load(open(f'{d}/{a}.gltf')); B = [open(f"{d}/{b['uri']}", 'rb').read() for b in g['buffers']]
    def acc(i): q = g['accessors'][i]; v = g['bufferViews'][q['bufferView']]; t, n = Z[q['componentType']]; k = K[q['type']]; o = v.get('byteOffset', 0) + q.get('byteOffset', 0); s = v.get('byteStride') or n * k; r = np.ndarray((q['count'], k), '<' + t, B[v['buffer']], o, (s, n)); return r.copy()
    V = []; nicht = [t[1:] for t in teile if t[0:1] == '!']; ja = [t for t in teile if t[0:1] != '!']
    for n in g['nodes']:
        if 'mesh' not in n or not any(n['name'].startswith(t) for t in ja) or any(t in n['name'] for t in nicht): continue
        R = dreh(n.get('rotation', [0, 0, 0, 1])); S = np.array(n.get('scale', [1, 1, 1])); T = np.array(n.get('translation', [0., 0, 0])) + np.array([{'legs_single': .2, 'arm_rest_01': .2, 'legs_double': -.2, 'arm_rest_02': -.2}.get(n['name'], 0), 0, 0])  # Stadtbank zusammenschieben
        for p in g['meshes'][n['mesh']]['primitives']: q = p['attributes']; V.append((acc(q['POSITION']) * S @ R.T + T, acc(q['NORMAL']) @ R.T, acc(q['TEXCOORD_0']), acc(p['indices']).ravel().astype(np.int64), p['material']))
    return g, V
def weniger(P, N, U, T, n):  # mit Blender vereinfachen, Normalen vom Vorbild
    import bpy; from scipy.spatial import cKDTree
    m = bpy.data.meshes.new('m'); ge, ix = np.unique(np.round(P, 6), axis=0, return_inverse=True); ix = ix.ravel(); t = ix[T].reshape(-1, 3); gut = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); m.from_pydata(ge.tolist(), [], t[gut].tolist()); u = m.uv_layers.new(); ecken = T.reshape(-1, 3)[gut].ravel(); assert len(m.loops) == len(ecken); u.data.foreach_set('uv', U[ecken].astype('f4').ravel())
    o = bpy.data.objects.new('o', m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = n * 3 / len(T); bpy.ops.object.modifier_apply(modifier='d'); m = o.data; m.calc_loop_triangles(); k = len(m.loop_triangles) * 3; L_ = np.zeros(k, int); m.loop_triangles.foreach_get('loops', L_); vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); co = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', co); uv = np.zeros(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', uv)
    X = np.c_[co.reshape(-1, 3)[vi[L_]], uv.reshape(-1, 2)[L_]]; e = X[:, :3].reshape(-1, 3, 3); fn = np.repeat(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), 3, 0); fn /= np.maximum(1e-12, np.linalg.norm(fn, axis=1))[:, None]; i = cKDTree(P).query(X[:, :3], k=8)[1]; w = ((N[i] * fn[:, None]).sum(-1).clip(0) ** 4)[..., None]; nn = (N[i] * w).sum(1); l = np.linalg.norm(nn, axis=1)[:, None]; nn = np.where(l > .01, nn / np.maximum(l, 1e-6), fn)
    Y, iy = np.unique(np.round(np.c_[X, nn], 4), axis=0, return_inverse=True); return Y[:, :3], Y[:, 5:], Y[:, 3:5], iy.ravel()
def main(quelle, ziel):
    os.makedirs(ziel, exist_ok=True)
    for name, (a, teile, px) in L.items():
        d = f'{quelle}/mod/{a}'; g, V = lies(d, a, teile); M = sorted({v[4] for v in V}); m = len(M); tex = {'f': Image.new('RGB', (px * m, px)), 'n': Image.new('RGB', (px * m, px))}
        for j, i in enumerate(M):
            q = g['materials'][i]; w = lambda t: Image.open(f"{d}/{g['images'][g['textures'][t['index']]['source']]['uri']}").convert('RGB').resize((px, px), Image.LANCZOS); pb = q['pbrMetallicRoughness']; rn = np.asarray(w(q['normalTexture'])); arm = np.asarray(w(pb['metallicRoughnessTexture'])).astype(float); f = np.asarray(w(pb['baseColorTexture'])).astype(float)
            ao = arm[..., 0:1] if 'arm' in g['images'][g['textures'][pb['metallicRoughnessTexture']['index']]['source']]['uri'] else 255.; f = f * (.45 + .55 * ao / 255); f = f * .2 + f.mean(-1, keepdims=True) * np.array([.80, .82, .78]) if name.startswith('kasten') else f; tex['f'].paste(Image.fromarray(f.clip(0, 255).astype(np.uint8)), (j * px, 0)); tex['n'].paste(Image.fromarray(np.dstack([rn[..., :2], arm[..., 1].astype(np.uint8)])), (j * px, 0))
        P, N, U, T = [], [], [], []; o = 0
        for p, n, u, t, i in V: u = u.copy(); aus = (u.min() < -.01) or (u.max() > 1.01); u = u - np.floor(u) if aus and m > 1 else u; u[:, 0] = (u[:, 0] + M.index(i)) / m; P.append(p); N.append(n); U.append(u); T.append(t + o); o += len(p)
        P, N, U, T = map(np.concatenate, (P, N, U, T))
        if len(T) > 36000: P, N, U, T = weniger(P, N, U, T, 9000)
        mi, ma = P.min(0), P.max(0); P = P - np.array([(mi[0] + ma[0]) / 2, mi[1], (mi[2] + ma[2]) / 2]); T = T.reshape(-1, 3)[:, ::-1].ravel()
        B = b''
        for k in 'fn': b = io.BytesIO(); tex[k].save(b, 'WEBP', quality=84 if k == 'f' else 80); B += struct.pack('<I', len(b.getvalue())) + b.getvalue()
        open(f'{ziel}/{name}.bin', 'wb').write(struct.pack('<2I', len(P), len(T)) + P.astype('<f4').tobytes() + N.astype('<f4').tobytes() + U.astype('<f4').tobytes() + T.astype('<i4').tobytes() + B); print(name, len(T) // 3, 'Dreiecke', m, 'Material', np.round(ma - mi, 2), os.path.getsize(f'{ziel}/{name}.bin') // 1024, 'kB')
main(*sys.argv[1:3])
