"""Pictures for inventory, shop and workbench, rendered from the game models. Writes Resources/UI/items.png (cells of 256 x 192) and items.txt.
Run with a Python that has bpy: python Art/ui/items.py [name ...]   names limit the run and write single files to $OUT instead"""
import math, os, sys
import numpy as np
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, A); sys.path.insert(0, A+'/../Tools/sim'); sys.path.insert(0, A+'/../Tools')
import bpy, nx, nxm, render_scene as rs
from mathutils import Vector
from PIL import Image
W, H, N = 256, 192, 8; UI = rs.RES+'UI/'
def hx(s): return [int(s[i:i+2], 16)/255 for i in (1, 3, 5)]
PAINT = dict(courier='F0E9DB D9482F 2B2D31 C99A4B 58F0D0 FF9A3C', midnight='1F2C4D E8E6E0 12141B C8CED6 7FB4FF D9ECFF', verdigris='4E8F7E 9C5B34 24302E B9703F C9FFD8 FFD27A', magma='2A2422 7A1E12 151212 8C5A3C FF6A1E FFC04A', opal='F5F1F4 E8B8C8 8E8798 F2D9B8 FFB0D8 FFE0F0', arcade='1C1330 FF2E88 0C0818 2ED8F0 2ED8F0 FFE03A')
ITEMS = [(w, 'weapons/'+w, dict(lark=62, lark_evo=62, longshore=52, arclight=56, gravel=66, triad=66, bulwark=28).get(w, 90), 10, None) for w in 'vesper lark lark_evo sirocco gravel longshore helix arclight triad tideblade twinfangs gavel bulwark'.split()]
ITEMS += [('halcyon', 'heroes/halcyon', 28, 6, None), ('basalt', 'heroes/basalt', 28, 6, None), ('motte', 'creatures/motte', 32, 24, None), ('motte_pixel', 'creatures/motte_pixel', 32, 24, None), ('car_coral', 'vehicles/kestrel', 38, 14, None), ('car_ink', 'vehicles/kestrel', 38, 14, 'car_paint_b'), ('car_rally', 'vehicles/kestrel_rally', 38, 14, None), ('car_galaxy', 'vehicles/kestrel', 38, 14, 'violet'), ('alloy', 'creatures/loot_alloy', 30, 25, None), ('prism', 'creatures/loot_prism', 30, 15, None), ('voxel', 'creatures/loot_voxel', 30, 25, None), ('maw_heart', 'creatures/loot_heart', 30, 15, None)]
ITEMS += [('paint_'+k, 'heroes/halcyon', 24, 4, k) for k in PAINT]
def load(model, look):
    h, b, s = nxm.load(rs.RES+'Models/'+model+'.nxm'); rs.files['Models/'+model+'.nxm'] = (h, b, s); pos = []; bone = {x['name']: np.array(x['p']) for x in h['bones']} if h.get('bones') else {}; pts = []; tint = {}
    if look in PAINT: tint = {'armor_'+k: hx('#'+c) for k, c in zip(('primary', 'secondary', 'dark', 'metal', 'glow', 'core'), PAINT[look].split())}
    if look == 'violet': tint = {'car_paint': hx('#2A1B5E')}
    for i, n in enumerate(h['nodes']):
        M = rs.trs(n['p'], n['r'], (1, 1, 1)); M = pos[n['parent']]@M if n['parent'] >= 0 else M; pos.append(M)
        if n['mesh'] < 0 or n['name'].startswith('col_') or n['lod'] > 0: continue
        if model.startswith('weapons') and n['name'] in (('barrel_std',) if model.split('/')[1] in ('lark_evo', 'arclight', 'longshore') and any(x['name'] == 'barrel_long' for x in h['nodes']) else ('barrel_long',)): continue
        _, m, P, uv, col, _, F = rs.data('Models/'+model+'.nxm', n['mesh']); names = []
        for q in m['subs']:
            k = q['mat']; k = 'car_paint_b' if look == 'car_paint_b' and k == 'car_paint' else k
            if k in tint:
                key = f'{k}|{look}'; z = bpy.data.materials.get(key) or bpy.data.materials.new(key); z['tint'] = tint[k]; k = key
            names.append(k)
        me = rs.build(P, F, uv, col, m['subs'], names); o = bpy.data.objects.new(n['name'], me); o['uv'] = 'keep'; bpy.context.scene.collection.objects.link(o); o.matrix_world = rs.Matrix((rs.SW@M@rs.SW).tolist()); pts.append((np.concatenate([P, np.ones((len(P), 1))], 1)@M.T)[:, [0, 2, 1]])
    return np.concatenate(pts)
def shot(name, model, yaw, pitch, look, out):
    nx.reset(); P = load(model, look)
    if name.startswith('paint_') or name in ('halcyon', 'basalt'): top = P[:, 2].max(); P = P[(P[:, 2] > top-(.62 if name[0] == 'p' else .95)) & (abs(P[:, 0]) < .42)]
    y, p = math.radians(yaw), math.radians(pitch); d = np.array([math.sin(y)*math.cos(p), math.cos(y)*math.cos(p), math.sin(p)]); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, d); X, Y = P@r, P@u; c = (P.min(0)+P.max(0))/2; cx, cy = (X.min()+X.max())/2, (Y.min()+Y.max())/2; c = c+r*(cx-c@r)+u*(cy-c@u); size = max((X.max()-X.min())/W*H, Y.max()-Y.min())*1.08; lens = 85; dist = size/(2*math.tan(math.atan(36*H/W/2/lens)))
    sc = bpy.context.scene; rs.nx.PREVIEW  # keeps the shared module loaded
    real = bpy.ops.render.render; k = bpy.data.lights.new('rim', 'AREA'); k.energy = 30*dist*dist; k.size = dist*.5; k.color = (.6, .8, 1); o = bpy.data.objects.new('rim', k); sc.collection.objects.link(o); q = Vector(c-d*dist*.6+np.array([0, 0, dist*.7])+r*dist*.5); o.location = q; o.rotation_euler = (Vector(c)-q).to_track_quat('-Z', 'Y').to_euler()
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; nx.TRANSPARENT = True
    nx.preview('x', target=tuple(c), dist=dist, yaw=yaw, pitch=pitch, size=(W*2, H*2), lens=lens, samples=24, ground=False, sun=(-38, 48), exposure=.55, path=out); print(name, flush=True)
if __name__ == '__main__':
    out = os.environ.get('OUT', '/tmp/nexus-items'); os.makedirs(out, exist_ok=True); want = sys.argv[1:]
    for i in ITEMS:
        if not want or i[0] in want: shot(*i, os.path.join(out, i[0]+'.png'))
    if not want or want == ['atlas']:
        s = Image.new('RGBA', (W*N, H*N if len(ITEMS) > 40 else 1024), (0, 0, 0, 0))
        for k, i in enumerate(ITEMS): s.paste(Image.open(os.path.join(out, i[0]+'.png')).convert('RGBA').resize((W, H), Image.LANCZOS), (k % N*W, k//N*H))
        s.save(UI+'items.png', optimize=True); open(UI+'items.txt', 'w').write('\n'.join(i[0] for i in ITEMS)); print(len(ITEMS), 'pictures')
