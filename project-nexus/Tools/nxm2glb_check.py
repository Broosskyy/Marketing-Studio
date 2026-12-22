"""Loads converted .glb files in Blender and compares them with the .nxm source: triangles, size, bones, face shapes. nxm2glb_check.py <folder> <model.nxm> [...]"""
import os, sys, bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nxm, nxm2glb
bad = 0
def empty(h, b, s):
    """Triangles without area or listed twice. Blender drops them on import, so they are not missing."""
    c = 0
    for m in h['meshes']:
        n = m['verts']; i = np.frombuffer(b, '<u4', m['indices'], s+m['offset']+36*n+(20*n if m.get('skinned') else 0)).reshape(-1, 3)
        for q in m['subs']: j = np.sort(i[q['first']//3:(q['first']+q['count'])//3], 1); d = (j[:, 0] == j[:, 1]) | (j[:, 1] == j[:, 2]); k = j[~d]; c += int(d.sum())+len(k)-len(np.unique(k, axis=0))
    return c
for f in sys.argv[2:]:
    n = os.path.splitext(os.path.basename(f))[0]; g = os.path.join(sys.argv[1], n+'.glb'); os.makedirs(sys.argv[1], exist_ok=True); nxm2glb.convert(f, g)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=g); h, b, s = nxm.load(f); bpy.context.view_layer.update(); obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] != 'Icosphere']
    tri = sum(len(o.data.polygons) for o in obs); want = sum(m['indices'] for m in h['meshes'])//3-empty(h, b, s); W = {}
    for i, d in enumerate(h['nodes']):
        import mathutils as mu
        M = mu.Matrix.Translation((-d['p'][0], d['p'][1], d['p'][2])) @ mu.Quaternion((d['r'][3], d['r'][0], -d['r'][1], -d['r'][2])).to_matrix().to_4x4(); W[i] = W[d['parent']] @ M if d['parent'] >= 0 else M
    P = [(np.frombuffer(b, '<f4', h['meshes'][d['mesh']]['verts']*3, s+h['meshes'][d['mesh']]['offset']).reshape(-1, 3)*nxm2glb.FLIP) @ np.array(W[i])[:3, :3].T+np.array(W[i])[:3, 3] for i, d in enumerate(h['nodes']) if d['mesh'] >= 0]; P = np.concatenate(P); P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    Q = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in obs]); off = max(np.abs(P.min(0)-Q.min(0)).max(), np.abs(P.max(0)-Q.max(0)).max())
    bones = sum(len(a.bones) for a in bpy.data.armatures); keys = max([len(o.data.shape_keys.key_blocks)-1 for o in obs if o.data.shape_keys] or [0]); shapes = max([len(m.get('shapes', [])) for m in h['meshes']] or [0])
    ok = tri == want and off < 1e-3 and bones == len(h.get('bones') or []) and keys == shapes; bad += not ok; print(f'{"ok  " if ok else "FAIL"} {n}: triangles {tri}/{want}, size off by {off*1000:.3f} mm, bones {bones}/{len(h.get("bones") or [])}, shapes {keys}/{shapes}, materials {len(bpy.data.materials)}')
sys.exit(bad > 0)
