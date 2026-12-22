"""Draws the city map for the interface from layout.json and the real models (top view, z-buffered). Run: python3 map.py"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../Tools')); import nxm
RES = os.path.join(H, '../../Unity/Assets/Nexus/Resources'); N = 2048; C = (20.0, 75.0); R = 620.0   # world centre (x, z) and half size
SKIP = {'glass_clear', 'c', 'lamp_warm', 'roadpaint', 'iron_black'}
COL = {'brick_pale': (170, 146, 122), 'brick_soot': (92, 82, 78), 'brick': (146, 88, 70), 'plaster_sand': (188, 168, 132), 'plaster_sage': (142, 152, 126), 'plaster_sky': (134, 152, 164), 'plaster_plum': (136, 104, 120), 'plaster_coral': (190, 128, 104), 'slate': (84, 92, 100), 'corrugated_red': (150, 82, 66), 'corrugated_teal': (78, 124, 118), 'corrugated_ochre': (170, 134, 78), 'corrugated': (128, 132, 132), 'cobble': (122, 112, 98), 'trim': (150, 140, 124), 'seabed': (30, 58, 66), 'foldstone': (74, 66, 96), 'fold_energy': (170, 140, 255), 'water': (24, 52, 66), 'asphalt': (58, 63, 70), 'curb': (120, 116, 106), 'paving': (112, 107, 97), 'paving_dark': (96, 92, 85), 'grass': (76, 98, 66), 'meadow': (84, 102, 64), 'dirt': (110, 92, 70), 'sand': (150, 132, 98), 'rock': (106, 102, 96), 'rock_moss': (88, 98, 74), 'leaf': (70, 108, 68), 'leaf_dark': (56, 88, 60), 'leaf_gold': (176, 140, 60), 'blossom': (196, 132, 142), 'terracotta': (176, 96, 66), 'patina': (92, 140, 126), 'facade': (138, 138, 140), 'steel': (128, 132, 138), 'steel_dark': (84, 88, 96), 'brass': (190, 150, 82)}
zb = np.full((N, N), -1e9, np.float32); im = np.zeros((N, N, 3), np.float32); im[:] = (18, 40, 52)
def mesh(name):
    h, b, s = nxm.load(f'{RES}/Models/{name}.nxm'); ns = [n for n in h['nodes'] if n['mesh'] >= 0 and not n['name'].startswith('col_')]; l2 = [n for n in ns if n['name'].endswith('_lod2')]; base = [n for n in ns if '_lod' not in n['name']]; out = []
    small = {n['name'][:-5] for n in l2}; pick = l2+[n for n in base if n['name'] not in small]
    for n in pick:
        m = h['meshes'][n['mesh']]; end = h['meshes'][n['mesh']+1]['offset'] if n['mesh']+1 < len(h['meshes']) else len(b)-s; p = np.frombuffer(b, np.float32, m['verts']*3, s+m['offset']).reshape(-1, 3)+np.array(n['p'], np.float32); i = np.frombuffer(b, np.int32, m['indices'], s+end-m['indices']*4)
        for q in m['subs']:
            if q['mat'] not in SKIP: out.append((q['mat'], p[i[q['first']:q['first']+q['count']]].reshape(-1, 3, 3)))
    return out
def draw(tri, col):
    x = (tri[:, :, 0]-C[0]+R)*N/(2*R); y = (R-(tri[:, :, 2]-C[1]))*N/(2*R); h = tri[:, :, 1]; e1 = tri[:, 1]-tri[:, 0]; e2 = tri[:, 2]-tri[:, 0]; n = np.cross(e1, e2); l = np.linalg.norm(n, axis=1)+1e-9; n /= l[:, None]; lit = .62+.5*np.clip(n@np.array([-.45, .75, .48]), 0, 1); area = (x[:, 1]-x[:, 0])*(y[:, 2]-y[:, 0])-(x[:, 2]-x[:, 0])*(y[:, 1]-y[:, 0])
    for k in np.nonzero(np.abs(area) > .05)[0]:
        x0, x1 = int(max(0, x[k].min())), int(min(N-1, math.ceil(x[k].max()))); y0, y1 = int(max(0, y[k].min())), int(min(N-1, math.ceil(y[k].max())))
        if x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); a, b, c = zip(x[k], y[k]); A = area[k]
        u = ((b[0]-X)*(c[1]-Y)-(c[0]-X)*(b[1]-Y))/A; v = ((c[0]-X)*(a[1]-Y)-(a[0]-X)*(c[1]-Y))/A; w = 1-u-v; z = u*h[k, 0]+v*h[k, 1]+w*h[k, 2]; zz = zb[y0:y1+1, x0:x1+1]; ok = (u >= -1e-3) & (v >= -1e-3) & (w >= -1e-3) & (z > zz); zz[ok] = z[ok]; im[y0:y1+1, x0:x1+1][ok] = np.array(col)*lit[k]
L = json.load(open(f'{RES}/Data/layout.json')); cache = {}; IGN = ('bush', 'crate', 'barrel', 'pallet', 'canister', 'pots', 'pod_seat', 'charge', 'bike', 'stone_bench', 'ingots', 'wash', 'lantern_line', 'lamp_', 'planter', 'parasol', 'swing', 'cart', 'fence', 'net_rack', 'uc_', 'undercroft', 'fold_engine', 'metro_passage', 'well', 'rock_a', 'rock_b', 'gorge_falls', 'grass', 'ivy', 'bench', 'bin', 'bollard', 'cafe', 'arcade_cab', 'street_lamp', 'traffic_light', 'skyline', 'showroom', 'banner', 'holo', 'vending', 'flower')
for o in L['instances']:
    k = o['m'].split('/')[1]
    if k.startswith(IGN) or abs(o['p'][0]) > 1000: continue
    swap = dict(q.split('>') for q in o['v'].split(',')) if o.get('v') else {}
    if k not in cache: cache[k] = mesh(o['m'])
    a = math.radians(o['yaw']); c, s = math.cos(a), math.sin(a); M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float32); f = o.get('s', 1) or 1
    for mat, t in cache[k]:
        mat = swap.get(mat, mat); col = COL.get(mat) or next((v for q, v in COL.items() if mat.startswith(q)), (150, 142, 128)); draw((t*f)@M.T+np.array(o['p'], np.float32), col)
# height shadows: march towards the light in image space
sh = np.zeros((N, N), np.float32)
for s in range(3, 90, 3): d = s*.7; q = np.roll(zb, (int(d), int(d*.9)), (0, 1)); sh = np.maximum(sh, np.clip((q-zb-s*.42)*.35, 0, 1)*(1-s/110))
im *= (1-.52*sh)[:, :, None]; g = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); px = lambda x, z: ((x-C[0]+R)*N/(2*R), (R-(z-C[1]))*N/(2*R))
ov = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); rp = [p for p in L['paths'] if p['name'] == 'race_loop'][0]; pts = rp['pts']; pts = [pts[i:i+3] for i in range(0, len(pts), 3)] if not isinstance(pts[0], (list, tuple)) else pts; d.line([px(p[0], p[2]) for p in pts+pts[:1]], fill=(255, 178, 84, 150), width=5, joint='curve'); g = g.convert('RGBA'); g.alpha_composite(ov); g = g.convert('RGB'); g.save(f'{RES}/UI/map.jpg', quality=88); print(g.size, os.path.getsize(f'{RES}/UI/map.jpg')//1024, 'KiB')
