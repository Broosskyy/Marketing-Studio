"""Counts what the city costs. Estimates from the model files and the layout, not a measurement in Unity.

python3 stats.py [resources folder] [another resources folder]     e.g. new version, then old version for comparison
Per district: instances, unique models, triangles of the finest level, materials per building.
Per viewpoint: triangles and draw calls inside the view after level of detail and streaming (quality High, field of view 68).
"""
import collections
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import nxm

SCREEN = (.30, .085, .006)      # NxmImporter.cs
REACH = {1: 320, 2: 260, 3: 110, 4: 560}     # Streamer.cs, quality High
CELL = {1: 128.0, 2: 96.0, 3: 48.0, 4: 300.0}
FOV, ASPECT = 68, 16/9
# plan position (east, north), height above ground, looking direction in degrees
VIEWS = {
    'plaza, street': (0, 20, 1.7, 0), 'plaza, 60 m up': (0, -40, 60, 0), 'avenue south': (0, -60, 1.7, 180), 'spindle deck': (0, 118, 163, 180),
    'old town square': (-379, 112, 19.8, 90), 'old town lane': (-330, 70, 5, 230), 'station square': (-345, -250, 3, 0), 'customs yard': (-150, -318, 2, 180),
    'works street': (330, -220, 3, 120), 'observatory': (405, 60, 8, 0), 'gorge rim': (376, 366, 25, 60), '120 m over the canal': (0, -90, 120, 270)
}


class Set:
    def __init__(self, res):
        self.res = res
        self.L = json.load(open(f'{res}/Data/layout.json'))
        self.cache = {}

    def model(self, name):
        """Levels [(triangles, draws)], radius, centre, materials of the finest level."""
        if name in self.cache:
            return self.cache[name]
        h, b, s = nxm.load(f'{self.res}/Models/{name}.nxm')
        lv = [[0, 0], [0, 0], [0, 0]]
        base, mats = [0, 0], set()
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for n in h['nodes']:
            if n['mesh'] < 0 or n['name'].startswith('col_'):
                continue
            m = h['meshes'][n['mesh']]
            t, d = m['indices']//3, len(m['subs'])
            k = int(n['name'][-1]) if n['name'][:-1].endswith('_lod') else None
            if k is None:
                p = np.frombuffer(b, np.float32, m['verts']*3, s+m['offset']).reshape(-1, 3)+np.array(n['p'])
                lo, hi = np.minimum(lo, p.min(0)), np.maximum(hi, p.max(0))
                mats |= {q['mat'] for q in m['subs']}
                base[0] += t
                base[1] += d
            else:
                lv[k][0] += t
                lv[k][1] += d
        lv[0] = base
        levels = [x for x in lv if x[0]]
        self.cache[name] = r = (levels, float(np.linalg.norm(hi-lo)/2), (lo+hi)/2, mats, float((hi-lo).max()))
        return r

    def place(self, i):
        lv, rad, c, mats, size = self.model(i['m'])
        a, s = math.radians(i['yaw']), i.get('s', 1) or 1
        x, z = c[0]*s, c[2]*s
        return np.array([i['p'][0]+x*math.cos(a)+z*math.sin(a), i['p'][1]+c[1]*s, i['p'][2]-x*math.sin(a)+z*math.cos(a)]), rad*s, size*s

    def district(self, p):
        for z in self.L['zones']:
            if z['name'] in ('oldtown', 'station', 'works', 'tech', 'gorge', 'undercroft', 'metro', 'wild') or z['name'] == 'harbour' and z['size'][2] > 100:
                if all(abs(p[k]-z['c'][k]) < z['size'][k]/2+(40 if k == 1 else 0) for k in range(3)):
                    return z['name']
        return 'core' if abs(p[0]) < 1000 else 'other'

    def table(self):
        T = collections.defaultdict(lambda: [0, 0, set(), []])
        for i in self.L['instances']:
            lv, rad, c, mats, size = self.model(i['m'])
            t = T[self.district(i['p'])]
            t[0] += 1
            t[1] += lv[0][0]
            t[2].add(i['m'])
            if size > 9 and lv[0][0] > 400 and not i['m'].startswith(('city/tree', 'city/isle', 'city/street', 'city/gorge')):
                t[3].append(len(mats))
        return T

    def items(self):
        """Everything with its position, bounding radius and streaming tier."""
        kinds = {k['m']: k['k'] for k in self.L.get('kinds', [])}
        out = []
        for i in self.L['instances']:
            c, r, size = self.place(i)
            k = 4 if i.get('t') else kinds.get(i['m'], 0)
            out.append((i['m'], c, r, size, k, i['p']))
        return out

    def view(self, items, x, y, h, yaw):
        eye = np.array([x, h, y], float)
        f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))])
        tanv = math.tan(math.radians(FOV/2))
        half = math.atan(math.hypot(tanv*ASPECT, tanv))
        tris = draws = count = 0
        pairs = set()

        def add(name, c, r, size):
            nonlocal tris, draws, count
            v = c-eye
            d = np.linalg.norm(v)
            if d > r and math.acos(max(-1, min(1, float(v@f)/d))) > half+math.asin(min(1, r/d)):
                return
            lv = self.model(name)[0]
            q = size/(2*max(d, .5)*tanv)
            if len(lv) > 1:
                k = next((j for j in range(len(lv)) if q > (SCREEN[j] if j < len(lv)-1 else SCREEN[2])), None)
                if k is None:
                    return
            else:
                k = 0
            tris += lv[k][0]
            draws += lv[k][1]
            count += 1
            for j in range(lv[k][1]):
                pairs.add((name, k, j))

        def loaded(k, p):
            s = CELL[k]
            e = [max(0, abs(eye[a]-(math.floor(p[a]/s)+.5)*s)-s/2) for a in (0, 2)]
            return math.hypot(*e) < REACH[k]
        for name, c, r, size, k, p in items:
            if abs(p[0]) > 1000 or k and not loaded(k, p):
                continue
            add(name, c, r, size)
        for b in self.L.get('far', []):
            s = CELL[4 if b['t'] else 1]
            p = [(b['x']+.5)*s, 0, (b['z']+.5)*s]
            if not loaded(4 if b['t'] else 1, p):
                lv, rad, c, mats, size = self.model('far/'+b['n'])
                add('far/'+b['n'], np.array(p)+c, rad, size)
        return tris, draws, len(pairs), count


def main():
    folders = sys.argv[1:] or [os.path.join(HERE, '../../Unity/Assets/Nexus/Resources')]
    for f in folders:
        S = Set(f)
        print(f'\n{f}: {len(S.L["instances"])} instances')
        print(f'{"district":12}{"instances":>10}{"models":>8}{"triangles":>12}{"materials per building (min median max)":>42}')
        for n, (c, t, m, k) in sorted(S.table().items(), key=lambda x: -x[1][0]):
            k = sorted(k) or [0]
            print(f'{n:12}{c:10}{len(m):8}{t:12,}{f"{k[0]} {k[len(k)//2]} {k[-1]}":>42}')
        items = S.items()
        print(f'{"viewpoint":24}{"triangles":>12}{"draws":>8}{"mesh+material pairs":>21}{"objects":>9}')
        for n, v in VIEWS.items():
            t, d, p, c = S.view(items, *v)
            print(f'{n:24}{t:12,}{d:8}{p:21}{c:9}')


if __name__ == '__main__':
    main()
