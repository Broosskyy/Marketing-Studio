"""Streaming data: sorts every model of the layout into a tier and builds simple far versions of each block of buildings.

Tiers: 0 always loaded, 1 building block, 2 trees, lamps and other middle-sized things, 3 small props.
Writes `kinds` and `far` into layout.json and models far/block_* and far/tall_*.   Run after city_layout.py: python city_far.py
"""
import collections
import glob
import json
import math
import os
import sys

import numpy as np
from shapely.geometry import MultiPoint

import nx
from city_lib import MB

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../Tools'))
import nxm

RES = os.path.join(HERE, '../Unity/Assets/Nexus/Resources')
LAYOUT = f'{RES}/Data/layout.json'
BLOCK = 128.0
TALL = 300.0
ALWAYS = ('sea', 'uc_', 'fold_engine', 'skyline', 'terrain', 'quay', 'gorge_', 'tower_spindle', 'rail', 'street_0', 'street_1', 'street_2', 'street_3', 'isle_', 'rope_', 'float_', 'fold_scar', 'bridge_', 'showroom', 'garage_workshop', 'arcade_hall', 'market_hall', 'ruin_ring', 'camp', 'arcade_cabinet', 'portal_gate', 'vending_machine', 'holo_terminal', 'fountain', 'workbench', 'shop_counter', 'cliff_', 'sky_dock', 'west_bridge', 'lane_arch', 'uc_water', 'metro_entry')
MIDDLE = ('tree_', 'street_lamp', 'lamp_', 'boat_sail', 'container', 'solar_tree', 'billboard', 'statue', 'lantern_line', 'crane_small', 'pipe_bridge', 'tram_stop', 'boat_fish', 'cairn', 'gorge_shrine', 'updraft', 'rock_d', 'antenna')
WALLS = {'brick': 'brick', 'brick_pale': 'brick_pale', 'brick_soot': 'brick_soot', 'plaster_white': 'plaster_white', 'plaster_ochre': 'plaster_ochre', 'plaster_sand': 'plaster_sand', 'plaster_coral': 'plaster_coral', 'plaster_sky': 'plaster_sky', 'plaster_sage': 'plaster_sage', 'plaster_plum': 'plaster_plum', 'limestone': 'limestone', 'limestone_dark': 'limestone', 'ceramic_white': 'plaster_white', 'corrugated': 'corrugated', 'corrugated_red': 'corrugated_red', 'corrugated_teal': 'patina', 'corrugated_ochre': 'plaster_ochre', 'facade': 'facade', 'facade_shop': 'facade', 'glass_dark': 'facade', 'plaster_teal': 'patina', 'plaster_red': 'plaster_coral'}
ROOFS = {'terracotta': 'terracotta', 'slate': 'slate', 'patina': 'patina', 'corrugated': 'corrugated', 'corrugated_red': 'corrugated_red', 'corrugated_teal': 'patina', 'meadow': 'meadow', 'grass': 'meadow'}


def triangles(model, level):
    """[(material, triangles)] of one detail level in Unity axes (x, up, z)."""
    h, b, s = nxm.load(f'{RES}/Models/{model}.nxm')
    nodes = [n for n in h['nodes'] if n['mesh'] >= 0 and not n['name'].startswith('col_')]
    pick = [n for n in nodes if n['name'].endswith(f'_lod{level}')] if level else []
    names = {n['name'][:-5] for n in pick}
    pick += [n for n in nodes if '_lod' not in n['name'] and n['name'] not in names]
    out = []
    for n in pick:
        m = h['meshes'][n['mesh']]
        p = np.frombuffer(b, np.float32, m['verts']*3, s+m['offset']).reshape(-1, 3)+np.array(n['p'], np.float32)
        end = h['meshes'][n['mesh']+1]['offset'] if n['mesh']+1 < len(h['meshes']) else len(b)-s
        i = np.frombuffer(b, np.int32, m['indices'], s+end-m['indices']*4)
        for q in m['subs']:
            out.append((q['mat'], p[i[q['first']:q['first']+q['count']]].reshape(-1, 3, 3)))
    return out


def massing(model):
    """Stepped prism that has the outline of a building: [(outline, z0, z1)], wall and roof material."""
    T = triangles(model, 2)
    P = np.concatenate([t.reshape(-1, 3) for _, t in T])
    top = np.percentile(P[:, 1], 99.6)
    wall, roof = collections.Counter(), collections.Counter()
    for mat, t in T:
        n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
        l = np.linalg.norm(n, axis=1)
        up = n[:, 1] > .35*l
        w = WALLS.get(mat)
        if w:
            wall[w] += l[~up].sum()
        r = ROOFS.get(mat)
        if r:
            roof[r] += l[up].sum()
    wall = wall.most_common(1)[0][0] if wall else 'limestone'
    roof = roof.most_common(1)[0][0] if roof else 'slate'
    steps, last = [], None
    for f in (0, .35, .6, .8, .93):
        q = P[P[:, 1] >= f*top]
        if len(q) < 4:
            break
        hull = MultiPoint(q[:, [0, 2]]).convex_hull
        if hull.area < 3:
            break
        tol = .4
        while len(hull.simplify(tol).exterior.coords) > 9:
            tol *= 1.5
        hull = hull.simplify(tol)
        if last is None or hull.area < last.area*.84:
            steps.append([list(hull.exterior.coords)[:-1], f*top])
            last = hull
    return [(a, z, steps[k+1][1] if k+1 < len(steps) else top) for k, (a, z) in enumerate(steps)], wall, roof, top


def tier(name, size):
    if name.startswith(ALWAYS):
        return 0
    if name.startswith(MIDDLE):
        return 2
    return 1 if max(size) > 8.5 and size[1] > 6 and not name.startswith(('wash', 'ivy', 'gazebo', 'camp')) or name in ('metro_passage', 'undercroft') else 3


def main():
    L = json.load(open(LAYOUT))
    kinds = {}
    for m in sorted({i['m'] for i in L['instances']}):
        P = np.concatenate([t.reshape(-1, 3) for _, t in triangles(m, 0)])
        kinds[m] = tier(m.split('/')[1], P.max(0)-P.min(0))
    mass, blocks = {}, collections.defaultdict(list)
    for i in L['instances']:
        if kinds[i['m']] != 1 or abs(i['p'][0]) > 1000:
            continue
        k = i['m']
        if k not in mass:
            mass[k] = massing(k)
        tall = mass[k][3] > 42
        size = TALL if tall else BLOCK
        blocks[('tall' if tall else 'block', math.floor(i['p'][0]/size), math.floor(i['p'][2]/size))].append(i)
        if tall:
            i['t'] = 1
        else:
            i.pop('t', None)
    os.makedirs(f'{RES}/Models/far', exist_ok=True)
    for f in glob.glob(f'{RES}/Models/far/*.nxm'):
        os.remove(f)
    far, total = [], 0
    for (kind, a, b), items in sorted(blocks.items()):
        size = TALL if kind == 'tall' else BLOCK
        cx, cz = (a+.5)*size, (b+.5)*size
        m = MB(0)
        for i in items:
            steps, wall, roof, top = mass[i['m']]
            swap = dict(s.split('>') for s in i['v'].split(',')) if i.get('v') else {}
            wall = WALLS.get(swap.get(wall, wall), wall)
            c, s = math.cos(math.radians(i['yaw'])), math.sin(math.radians(i['yaw']))
            f = i.get('s', 1) or 1
            for hull, z0, z1 in steps:
                Q = [((x*c+z*s)*f+i['p'][0]-cx, (-x*s+z*c)*f+i['p'][2]-cz) for x, z in hull]
                if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(Q, Q[1:]+Q[:1])) < 0:
                    Q = Q[::-1]
                y0, y1 = i['p'][1]+z0*f-(2 if z0 == 0 else 0), i['p'][1]+z1*f-.3
                for p, q in zip(Q, Q[1:]+Q[:1]):
                    l = math.hypot(q[0]-p[0], q[1]-p[1])
                    uv = [(0, y0/3.3), (l/3, y0/3.3), (l/3, y1/3.3), (0, y1/3.3)] if wall == 'facade' else None
                    m.raw([(*p, y0), (*q, y0), (*q, y1), (*p, y1)], [(0, 1, 2, 3)], wall, uv)
                m.poly([(*p, y1) for p in Q], roof)
        n = f'{kind}_{a}_{b}'.replace('-', 'm')
        nx.reset()
        M = nx.Model(n)
        M.add(m.build(n, None), n, ao=False)
        M.export('far', ao_rays=0)
        total += sum(len(x[2] if isinstance(x, tuple) and len(x) > 2 else ()) for x in ()) or len(m.F)
        far.append(dict(n=n, t=int(kind == 'tall'), x=a, z=b))
    L['kinds'] = [dict(m=m, k=k) for m, k in kinds.items()]
    L['far'] = far
    json.dump(L, open(LAYOUT, 'w'), separators=(',', ':'))
    print('tiers', collections.Counter(kinds[i['m']] for i in L['instances']), 'blocks', len(far), 'faces', total)


if __name__ == '__main__':
    main()
