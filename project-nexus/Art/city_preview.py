"""Assembles layout.json from the exported .nxm files (instances share meshes) and renders the review pictures.
Run: python city_preview.py [view ...]   views: aerial start_roof street plaza wild arcade garage harbour avenue canal"""
from city_lib import *
import json, time
import city_layout as CL
VIEWS = dict(  # camera and target in Unity coordinates, lens, exposure
    aerial=((-330, 250, -430), (10, 25, 10), 32, 0), start_roof=((1.5, 164.5, 130), (0, 95, -60), 20, 0), street=((-3, 2.2, -128), (6, 12, 60), 24, .3), plaza=((-46, 7, 2), (14, 22, 80), 22, .2), wild=((-10, 17, 292), (4, 8, 400), 24, .1), arcade=((-86, 3.6, 40), (-103, 2.4, 52), 18, 1.0), garage=((164, 3.2, -30), (178, 2, -50), 18, 1.0), harbour=((95, 26, -320), (0, 40, 0), 28, 0), canal=((-46, 3.5, -93), (40, 3, -84), 22, .2), roof2=((-40, 175, 185), (0, 160, 140), 24, .1), fall=((-46, 9.5, 414), (-41, 14, 450), 24, .3), market=((54, 4, -214), (74, 3, -232), 20, .8), show=((2000, 4.5, 13), (2000, 1.5, 0), 20, .8), race=((-146, 3, -20), (-156, 8, 80), 26, .2), gate=((8, 4, 205), (-2, 9, 300), 24, .2), top=((0, 640, -40), (0, 0, 0), 38, 0))
MAXD, SMALL = 1200, 170
def mesh(m, lod, v=None):
    sw_ = dict(p.split('>') for p in v.split(',')) if v else {}
    nodes, W, _ = CL.load(m); has = {d['lod'] for d in nodes if d['mesh'] >= 0}; lod = min(lod, max(has)) if max(has) >= 0 else -1; P, N, U, F, M, mats = [], [], [], [], [], []; b = 0
    for d, V, No, Uv, C, I, subs in W:
        if d['name'].startswith('col_') or d['lod'] not in (-1, lod): continue
        P.append(V); N.append(No); U.append(Uv); F.append(I+b); b += len(V)
        for s in subs:
            if s['mat'] not in mats: mats.append(s['mat'])
            M += [mats.index(s['mat'])]*(s['count']//3)
    if not P: return None
    P, N, U, F = map(np.concatenate, (P, N, U, F)); sw = [0, 2, 1]; me = bpy.data.meshes.new(m); me.vertices.add(len(P)); me.vertices.foreach_set('co', P[:, sw].astype(np.float32).ravel()); F = F[:, ::-1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set('material_index', np.array(M, np.int32)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', U[F.ravel()].ravel()); me.update(); me.shade_smooth(); me.normals_split_custom_set_from_vertices(N[:, sw].tolist())
    for x in mats: me.materials.append(nx.mat(sw_.get(x, x)))
    return me
def scene(cam, tgt, far=260):
    L = json.load(open(CL.OUT)); cam = np.array(cam, float); d0 = np.array(tgt, float)-cam; d0 /= np.linalg.norm(d0); cache = {}; n = 0
    for i in L['instances']:
        p = np.array(i['p'], float); v = p-cam; D = np.linalg.norm(v)
        if D > MAXD and 'sky' not in i['m'] and 'sea' not in i['m']: continue
        small = any(k in i['m'] for k in ('bench', 'bin', 'bollard', 'cafe', 'planter', 'grass', 'crate', 'canister', 'bush', 'flower', 'traffic', 'rock', 'parasol', 'pots', 'barrel', 'pallet', 'pod_', 'charge', 'bike', 'ingot', 'net_', 'wash', 'lantern', 'stone_b'))
        big = any(k in i['m'] for k in ('terrain', 'isle_', 'street_0', 'street_1', 'street_2', 'street_3', 'quay', 'sea', 'sky'))
        if D > 60 and v@d0 < -40 and not big: continue
        if small and D > SMALL: continue
        k = (i['m'], i.get('v'), 0 if D < (70 if small or 'tree' in i['m'] else 180) else 1 if D < 420 or 'tower' in i['m'] else 1)
        if k not in cache: cache[k] = mesh(k[0], k[2], k[1])
        if cache[k] is None: continue
        o = bpy.data.objects.new(i['m'], cache[k]); o['uv'] = 'keep'; bpy.context.scene.collection.objects.link(o); o.location = (p[0], p[2], p[1]); o.rotation_euler = (0, 0, -rad(i['yaw'])); s = i['s']; o.name = i['m'].split('/')[1]; o.scale = (s, s, s); n += 1
    ll = sorted(L['lights'], key=lambda l: np.linalg.norm(np.array(l['p'])-cam))[:26]
    for l in ll:
        if np.linalg.norm(np.array(l['p'])-cam) > 90: continue
        q = bpy.data.lights.new('l', 'POINT'); q.energy = l['intensity']*28; q.color = l['color']; q.shadow_soft_size = .25; o = bpy.data.objects.new('l', q); o.location = (l['p'][0], l['p'][2], l['p'][1]); bpy.context.scene.collection.objects.link(o)
    print(n, 'instances,', len(cache), 'meshes', flush=True)
def view(name, out=None, size=(900, 558), samples=16):
    t = time.time(); nx.reset(); c, g, lens, ex = VIEWS[name]; scene(c, g); C, T = np.array(c, float)[[0, 2, 1]], np.array(g, float)[[0, 2, 1]]; d = C-T; D = float(np.linalg.norm(d)); yaw = math.degrees(math.atan2(d[0], d[1])); pit = math.degrees(math.asin(d[2]/D))
    nx.preview('x', target=tuple(T), dist=D, yaw=yaw, pitch=pit, lens=lens, size=size, samples=samples, ground=False, sun=(((235-yaw) % 360), 32), exposure=ex, path=out or os.path.join(nx.PREVIEW, f'city_{name}.png')); print(name, round(time.time()-t), 's', flush=True)
if __name__ == '__main__':
    a = sys.argv[1:]; out = None
    if a and a[0] == 'to': out = a[1]; a = a[2:]
    for v in a or ['aerial', 'start_roof', 'street', 'plaza', 'wild', 'arcade']: view(v, out and os.path.join(out, v+'.png'))
