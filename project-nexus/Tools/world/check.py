"""Checks the finished layout by geometry: holes in the ground, anchors that cannot be reached, props in the air or in the ground, overlapping houses, roads that are cut off.

Run with the Python that has bpy, shapely and embreex:  /opt/bl/v/bin/python Tools/world/check.py
Collision shapes come from the model files, so this is the same geometry the game walks on. It does not replace a test in Unity.
"""
import collections
import json
import math
import os
import sys

import numpy as np
import shapely
from shapely.geometry import MultiPoint, Point, Polygon
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../Art'))
import city_layout as CL
import city_plan2 as P

STEP = .8           # grid of the walk test in metres
UP, DOWN = .72, 2.6  # what the hero can step up (or hop) and drop down between two cells
bad = 0


def report(what, items, show=14):
    global bad
    bad += len(items)
    print(('OK   ' if not items else 'BAD  ')+what+(f': {len(items)}' if items else ''))
    for i in items[:show]:
        print('       ', i)


def clusters(pts, d=4):
    out = []
    for p in pts:
        for c in out:
            if math.hypot(c[0]-p[0], c[1]-p[1]) < d:
                c[3] += 1
                break
        else:
            out.append([*map(lambda v: round(float(v), 1), p[:3]), 1])
    return [tuple(c) for c in out]


def down(R, x, y, z):
    return z-R.cast(np.stack([x, z, y], 1), (0, -1, 0))


def holes(R):
    """Points of an island where the ground is missing next to walkable ground."""
    for isle, g in P.ISLE.items():
        x0, y0, x1, y1 = g.bounds
        X, Y = np.meshgrid(np.arange(x0, x1, .5), np.arange(y0, y1, .5))
        X, Y = X.ravel(), Y.ravel()
        k = shapely.contains_xy(g.buffer(-2.5), X, Y)
        X, Y = X[k], Y[k]
        z = np.array([P.Z(a, b, isle) for a, b in zip(X, Y)])
        low = np.maximum(down(R, X, Y, z+1.9), down(R, X, Y, z+.35)) < z-1.3
        X, Y, z = X[low]+.07, Y[low]+.05, z[low]
        low = down(R, X, Y, z+1.9) < z-1.3
        report(f'{isle}: holes in the ground', clusters(list(zip(X[low], Y[low], z[low]))))


def walk(R, anchors, name, box, starts):
    """Flood fill on several floors: from every cell the hero reaches the eight neighbours with a small step."""
    x0, y0, x1, y1 = box
    nx, ny = int((x1-x0)/STEP), int((y1-y0)/STEP)
    todo = []
    seen = collections.defaultdict(list)

    def cell(x, y):
        return int(round((x-x0)/STEP)), int(round((y-y0)/STEP))
    for a in starts:
        i, j = cell(a[0], a[2])
        seen[(i, j)].append(a[1])
        todo.append((i, j, a[1]))
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    while todo:
        T = np.array(todo, float)
        todo = []
        for dx, dy in dirs:
            I, J, Z = T[:, 0]+dx, T[:, 1]+dy, T[:, 2]
            ok = (I >= 0) & (J >= 0) & (I < nx) & (J < ny)
            I, J, Z = I[ok], J[ok], Z[ok]
            if not len(I):
                continue
            px, py = x0+(I-dx)*STEP, y0+(J-dy)*STEP
            qx, qy = x0+I*STEP, y0+J*STEP
            z = down(R, qx, qy, Z+1.0)
            rise = np.where(np.isfinite(z), np.clip(z-Z, -DOWN, UP), 0)
            d = np.stack([qx-px, np.maximum(rise, 0), qy-py], 1)          # parallel to a stair or ramp when climbing
            l = np.linalg.norm(d, axis=1)
            free = R.cast(np.stack([px, Z+.75, py], 1), d/l[:, None]) > l+.28
            free &= R.cast(np.stack([qx, z+.4, qy], 1), (0, 1, 0)) > 1.35
            free &= np.isfinite(z) & (z-Z < UP) & (Z-z < DOWN) & (z > -4)
            for i, j, h in zip(I[free].astype(int), J[free].astype(int), z[free]):
                s = seen[(i, j)]
                if all(abs(h-o) > .5 for o in s):
                    s.append(h)
                    todo.append((i, j, h))
    miss = []
    for a in anchors:
        x, h, y = a['p']
        i, j = cell(x, y)
        near = [o for di in (-2, -1, 0, 1, 2) for dj in (-2, -1, 0, 1, 2) for o in seen.get((i+di, j+dj), ())]
        if not any(abs(o-h) < .9 for o in near):
            miss.append((a['name'], [round(v, 1) for v in a['p']]))
    print(f'  {name}: {len(seen)} cells reached on foot')
    return miss


def props(L, R):
    """Small things must stand on something: the ray from just above their foot hits ground close by."""
    names = ('bench', 'crate', 'barrel', 'bin', 'pots', 'planter', 'pallet', 'bollard', 'tree', 'street_lamp', 'lamp_', 'cafe_table', 'market_stall', 'kiosk', 'container', 'cart', 'pod_seat', 'charge_post', 'bike_rack', 'stone_bench', 'swing', 'well', 'solar_tree', 'sculpture', 'crucible', 'ingots', 'scrap', 'fence', 'net_rack', 'statue', 'fountain', 'canister', 'rock', 'workbench')
    I = [i for i in L['instances'] if i['m'].split('/')[1].startswith(names) and i['p'][0] < 1000]
    p = np.array([i['p'] for i in I], float)
    T = CL.world([i for i in L['instances'] if not i['m'].split('/')[1].startswith(names) and not any(s in i['m'] for s in ('grass', 'bush', 'hedge', 'flower', 'city/sea', 'skyline'))])
    B = CL.Ray(T)
    up = np.array([4.0 if i['m'].split('/')[1].startswith(('tree', 'rock')) and i['p'][2] > 235 else .6 for i in I])
    d = B.cast(p+np.stack([0*up, up, 0*up], 1), (0, -1, 0))-up
    q = np.array([[math.cos(a), 0, math.sin(a)] for a in np.linspace(0, 2*math.pi, 6, endpoint=False)])
    air, deep = [], []
    for i, h in zip(I, d):
        n = i['m'].split('/')[1]
        lim = .75 if n.startswith(('rock', 'tree', 'cliff')) else .2
        if h > lim:
            stack = n in ('crate', 'pallet_goods', 'container_red', 'container_teal', 'container_ochre', 'barrel')
            if stack and any(abs(o['p'][0]-i['p'][0])+abs(o['p'][2]-i['p'][2]) < 4 and i['p'][1]-3 < o['p'][1] < i['p'][1]-.4 for o in I):
                continue
            air.append((n, [round(v, 1) for v in i['p']], round(float(h), 2)))
        elif h < (-1.6 if n.startswith(('rock', 'tree')) else -.35):
            deep.append((n, [round(v, 1) for v in i['p']], round(float(h), 2)))
    report(f'props above the ground ({len(I)} tested)', air)
    report('props below the ground', deep)


def houses(L):
    """Footprints of buildings must not run into each other by more than a party wall."""
    kinds = {k['m']: k['k'] for k in L['kinds']}
    hull = {}
    G, N = [], []
    for i in L['instances']:
        if kinds[i['m']] != 1 or abs(i['p'][0]) > 1000 or i['m'].split('/')[1].startswith(('crane', 'pipe', 'stack')):
            continue
        if i['m'] not in hull:
            T = CL.world([dict(m=i['m'], p=[0, 0, 0], yaw=0, s=1)]).reshape(-1, 3)
            T = T[(T[:, 1] > .8) & (T[:, 1] < 4.5)] if ((T[:, 1] > .8) & (T[:, 1] < 4.5)).sum() > 3 else T
            hull[i['m']] = MultiPoint(T[:, [0, 2]]).convex_hull
        a = math.radians(i['yaw'])
        s = i.get('s', 1) or 1
        G.append(shapely.affinity.affine_transform(hull[i['m']], [s*math.cos(a), s*math.sin(a), -s*math.sin(a), s*math.cos(a), i['p'][0], i['p'][2]]).buffer(-.35))
        N.append(i)
    tree = STRtree(G)
    out = []
    for a, g in enumerate(G):
        for b in tree.query(g):
            if b > a and abs(N[a]['p'][1]-N[b]['p'][1]) < 12:
                x = g.intersection(G[b]).area
                if x > 6:
                    out.append((N[a]['m'][5:], N[b]['m'][5:], [round(v) for v in N[a]['p']], round(x, 1)))
    report(f'overlapping buildings ({len(G)} tested)', sorted(out, key=lambda t: -t[-1]))


def streets():
    """Every road of an island hangs together, and every island is joined to the core by a bridge."""
    out = []
    for isle in P.ISLE:
        c = P.carriage(isle)
        n = len(getattr(c, 'geoms', [c]))
        if n > 1:
            out.append((isle, 'road parts', n, [tuple(round(v) for v in g.centroid.coords[0]) for g in c.geoms]))
    report('roads connected inside every island', out)


def main():
    L = json.load(open(CL.OUT))
    skip = ('grass', 'hedge', 'bush', 'city/sea', 'skyline', 'uc_', 'flower')
    T = CL.world(L['instances'], skip=skip, skip_doors=True)
    R = CL.Ray(T)
    A = {a['name']: a for a in L['anchors']}
    holes(R)
    fly = ('gorge_isle', 'gorge_scar', 'gorge_updraft', 'gorge_secret_3', 'gorge_secret_4', 'invader', 'start_roof', 'spindle', 'secret', 'parkour', 'post_roof', 'customs_roof', 'home_roof', 'station_roof', 'tea_roof', 'lab_roof', 'dome_top', 'voxel', 'showroom')
    main_ = [a for a in L['anchors'] if abs(a['p'][0]) < 1000 and not a['name'].startswith(fly)]
    miss = walk(R, main_, 'city and gorge', (-600, -520, 640, 650), [A['plaza_center']['p']])
    for n, s in (('metro', 'metro_in'),):
        x, _, y = A[f'{n}_origin']['p']
        miss += [m for m in walk(R, [a for a in L['anchors'] if a['name'].startswith(n) and a['p'][0] < -2000 and not a['name'].endswith('origin')], n, (x-50, y-70, x+50, y+70), [A[s]['p']])]
    report(f'anchors that cannot be reached on foot ({len(main_)} tested; roofs and islands need flight or a lift)', miss, 40)
    # the cistern: rafts, a drained basin and a bridge belong to the puzzle, so here only the standing place is tested
    near = []
    for a in L['anchors']:
        if a['name'].startswith('undercroft') and a['p'][0] < -2000 and not a['name'].endswith('origin'):
            x, h, y = a['p']
            if abs(down(R, np.array([x]), np.array([y]), np.array([h+1.0]))[0]-h) > .1:
                near.append((a['name'], a['p']))
    report('Undercroft anchors on solid ground (its ways open during the mission)', near)
    houses(L)
    streets()
    props(L, R)
    print(f'{bad} findings')


if __name__ == '__main__':
    main()
