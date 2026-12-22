"""Where people walk, sit, sell and work, and where cars drive in the new districts. Called by city_layout.py.

Spot kinds: 0 bench, 1 vendor, 2 talking group, 3 dock and works hands, 4 customer, 5 cafe chair, 6 at the water.
"""
import math
import random

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient

import city_plan2 as P

G = .12


def polys(g):
    return list(getattr(g, 'geoms', [g]))


def resample(pts, step):
    l = LineString(pts)
    n = max(2, round(l.length/step))
    return [l.interpolate(i/n, True).coords[0] for i in range(n+1)]


def traffic(W):
    """Closed right-hand lanes along every connected road of a district."""
    k = 4
    for isle in P.ISLE:
        road = P._u([s['line'].buffer(s['w']/2, cap_style=2, join_style=1, quad_segs=8) for s in P.ST.values() if s['isle'] == isle and s['kind'] == 'road' and s['w'] > 7.2]).buffer(3, 8).buffer(-3, 8)
        g = road.buffer(-1.95-2.2, 8).buffer(2.2, 8)
        for p in polys(g):
            if p.is_empty:
                continue
            q = orient(p.simplify(.15), 1)
            for ring in [q.exterior, *q.interiors]:
                if ring.length < 170:
                    continue
                pts = resample(list(ring.coords), 9)[:-1]
                k += 1
                W.append((f'traffic_{k}', 'traffic', True, 3.2, [(x, y, P.Z(x, y, isle)+.03) for x, y in pts]))


def boats(W):
    """Closed courses on open water, clear of bridges and shores."""
    for k, pts in enumerate((((-420, -540), (-150, -528), (120, -528), (420, -560), (300, -640), (0, -650), (-320, -630)), ((-622, -230), (-618, -104), (-650, -92), (-684, -170), (-676, -260), (-640, -290)), ((602, -300), (604, -120), (604, 60), (650, 120), (668, -80), (650, -300)))):
        W.append((f'boat_{k+1}', 'boat', True, 3, [(x, y, -4.4) for x, y in P.spline(list(pts), True, 14)]))


def strolls():
    """Raw walking lines: pavements, lanes and rings around squares and parks."""
    out = []
    for isle in P.ISLE:
        ped = P._u([s['line'].buffer(s['w']/2+min(1.5, s['s']*.5), cap_style=2, join_style=1, quad_segs=8) for s in P.ST.values() if s['isle'] == isle and s['kind'] == 'road' and s['s'] > 1]).buffer(2, 8).buffer(-2, 8)
        for p in polys(ped):
            q = orient(p.simplify(.1), 1)
            for ring in [q.exterior, *q.interiors]:
                if ring.length > 90:
                    out.append((isle, True, resample(list(ring.coords), 4)[:-1]))
        for s in P.ST.values():
            if s['isle'] == isle and s['kind'] == 'lane' and s['line'].length > 30:
                out.append((isle, False, resample(list(s['line'].coords), 3)))
    for name, (poly, level, isle) in P.SQUARES.items():
        if name.endswith('_pad') or name in ('customs_yard', 'postpad'):
            continue
        g = Polygon(poly).buffer(-3.5)
        if not g.is_empty and g.geom_type == 'Polygon' and g.length > 40:
            out.append((isle, True, resample(list(orient(g, 1).exterior.coords), 3)[:-1]))
    for poly, isle in P.PARKS.values():
        g = Polygon(poly).buffer(-2)
        if not g.is_empty and g.geom_type == 'Polygon':
            out.append((isle, True, resample(list(g.exterior.coords), 3)[:-1]))
    return out


def clear_walks(R, k0=8):
    """Moves every walking line sideways out of the way of lamps, trees and walls. Cuts it where nothing is free. R casts rays into the scene."""
    out = []
    side = np.array([0, .5, -.5, 1.0, -1.0, 1.5, -1.5, 2.0, -2.0])
    A = np.linspace(0, 2*math.pi, 10, endpoint=False)
    ring = np.stack([np.cos(A), 0*A, np.sin(A)], 1)
    k = k0
    for isle, closed, pts in strolls():
        n = len(pts)
        good = []
        last = 0
        for i, (x, y) in enumerate(pts):
            a, b = pts[(i-1) % n if closed else max(i-1, 0)], pts[(i+1) % n if closed else min(i+1, n-1)]
            l = math.hypot(b[0]-a[0], b[1]-a[1]) or 1
            nx_, ny = -(b[1]-a[1])/l, (b[0]-a[0])/l
            z = P.Z(x, y, isle)+G
            best = None
            for o in sorted(side, key=lambda s: abs(s)*.4+abs(s-last)):
                q = (x+nx_*o, y+ny*o)
                d = float(R.cast((q[0], z+1.9, q[1]), (0, -1, 0))[0])
                g = z+1.9-d
                if not np.isfinite(d) or abs(g-z) > .75:
                    continue
                c = np.array([q[0], g+.95, q[1]])
                if R.cast(np.repeat(c[None], 10, 0), ring).min() < .42:
                    continue
                if good and good[-1] is not None:
                    p = good[-1]
                    v = c-np.array([p[0], p[2]+.95, p[1]])
                    ln = np.linalg.norm(v)
                    if abs(g-p[2]) > 1.9 or float(R.cast(c-v, v/ln)[0]) < ln:
                        continue
                    mid = np.array([c-v*f for f in (.2, .35, .5, .65, .8)])
                    if R.cast(np.repeat(mid, 10, 0), np.tile(ring, (5, 1))).min() < .44:
                        continue
                best = (q[0], q[1], g)
                last = o
                break
            good.append(best)
        runs, cur = [], []
        for p in good+[None]:
            if p is None:
                if len(cur) > 7:
                    runs.append(cur)
                cur = []
            else:
                cur.append(p)
        whole = closed and len(runs) == 1 and len(runs[0]) == n
        for r in runs:
            k += 1
            r = r if whole else r
            out.append((f'walk_{k}', 'walk', whole, .35, r))
    return out


def spots(I, W, R):
    """Places for people who do not walk, derived from what stands in the streets."""
    r = random.Random(41)
    out = []

    def add(kind, x, y, z, yaw):
        out.append(dict(k=kind, p=[round(x, 2), round(z, 2), round(y, 2)], yaw=round(yaw % 360)))

    def rel(i, lx, ly):
        a = math.radians(i['yaw'])
        s = i.get('s', 1) or 1
        return i['p'][0]+(lx*math.cos(a)+ly*math.sin(a))*s, i['p'][2]+(-lx*math.sin(a)+ly*math.cos(a))*s

    for i in I:
        m, z, yaw = i['m'].split('/')[1], i['p'][1], i['yaw']
        if abs(i['p'][0]) > 1000:
            continue
        if m in ('bench', 'stone_bench', 'pod_seat') and r.random() < .75:
            for lx in ((-.5, .5) if r.random() < .4 and m != 'pod_seat' else (r.choice((-.45, .1, .5)),) if m != 'pod_seat' else (0,)):
                add(0, *rel(i, lx, .1), z+{'bench': .02, 'stone_bench': .05, 'pod_seat': .1}[m], yaw)
        elif m == 'cafe_table':
            for a in (20, 145, 265):
                if r.random() < .6:
                    lx, ly = .72*math.cos(math.radians(a)), .72*math.sin(math.radians(a))
                    x, y = rel(i, lx, ly)
                    add(5, x, y, z+.02, math.degrees(math.atan2(i['p'][0]-x, i['p'][2]-y)))
        elif m in ('market_stall', 'fish_stall'):
            add(1, *rel(i, .2, -1.05), z, yaw)
            for lx in (-.7, .8):
                if r.random() < .6:
                    add(4, *rel(i, lx, 1.35), z, yaw+180)
        elif m == 'kiosk':
            add(4, *rel(i, 0, 2.6), z, yaw+180)
        elif m in ('pallet_goods', 'ingots', 'scrap_heap', 'net_rack', 'crane_small') and r.random() < .3:
            a = r.uniform(0, 360)
            q = 1.7 if m != 'scrap_heap' else 3.2
            add(3, i['p'][0]+q*math.sin(math.radians(a)), i['p'][2]+q*math.cos(math.radians(a)), z, a+180)
        elif m == 'bollard_quay' and r.random() < .16:
            add(6, *rel(i, 1.2, 0), z, yaw+r.choice((0, 180)))
    walks = [w for w in W if w[1] == 'walk']
    for w in walks:
        for _ in range(max(1, len(w[4])//22)):
            x, y, z = w[4][r.randrange(len(w[4]))]
            a = r.uniform(0, 360)
            z = 0 if z is None else z
            for s in (0, 180):
                b = math.radians(a+s)
                add(2, x+.6*math.sin(b), y+.6*math.cos(b), z, a+s+180)
    from city_layout2 import base, local
    pair = lambda x, y, a: [(2, x+.6*math.sin(math.radians(a)), y+.6*math.cos(math.radians(a)), a+180), (2, x-.6*math.sin(math.radians(a)), y-.6*math.cos(math.radians(a)), a)]
    inside = dict(
        station_hall=pair(-8, 4, 30)+pair(10, 2, 80)+pair(18, 9, 140)+pair(-20, 2, 0)+[(7, 4, 9, 180), (7, -3, 11, 200), (7, 14, -3, 90), (7, -12, -6, 0), (7, 24, 8, 270)],
        tea_house=pair(3.4, 1.4, 60)+[(1, -1, -4.6, 0), (7, 0, -2.0, 180), (7, 2.2, -2.1, 170), (7, -4.4, 2.2, 90)],
        research_lab=pair(6.6, 6.2, 40)+[(3, -7.6, 3, 90), (3, 7.8, -3, 270), (3, 0, -6.6, 0), (7, -6, -6, 30)],
        foundry=pair(2, 3, 20)+[(3, -10, 7, 180), (3, 11.4, 5, 90), (3, -17, 5, 0), (3, 17, 5.4, 0), (3, 5, -5, 180)],
        tech_dome=pair(6, 6, 0)+pair(-7, 3, 90)+[(7, 0, 12, 180), (7, 9, -4, 300), (7, -5, 11, 160)],
        post_office=pair(-8, 5, 90)+[(4, 0, 6, 180), (4, 2.4, 6.4, 180), (7, 9, 3, 270), (7, -15, 6, 20)])
    for place, people in inside.items():
        for kind, lx, ly, a in people:
            x, y = local(place, lx, ly)
            add(kind, x, y, base(place)+.1, P.PLACE[place][2]+a)
    # drop everything that stands in something or in the air
    good = []
    A = np.linspace(0, 2*math.pi, 8, endpoint=False)
    ring = np.stack([np.cos(A), 0*A, np.sin(A)], 1)
    for s in out:
        x, z, y = s['p']
        if s['k'] in (0, 5):
            good.append(s)
            continue
        d = float(R.cast((x, z+1.5, y), (0, -1, 0))[0])
        if not np.isfinite(d) or abs(d-1.5) > .6:
            continue
        s['p'][1] = round(z+1.5-d, 2)
        c = np.array([x, s['p'][1]+1.1, y])
        if R.cast(np.repeat(c[None], 8, 0), ring).min() < .3:
            continue
        good.append(s)
    return good


def yard(inst):
    """Goods and containers in the customs yard, cover for its guards."""
    def at(m, x, y, yaw=0):
        inst(m, x, y, P.Z(x, y, 'harbour')+G, yaw)
    cover = ('pallet_goods', 'barrel_stack', 'container_teal', 'container_ochre', 'pallet_goods', 'barrel_stack', 'pallet_goods', 'container_red', 'container_teal', 'barrel_stack')
    post = ((-158, -318, 0), (-142, -318, 0), (-184, -326, 20), (-116, -326, 340), (-172, -342, 0), (-128, -344, 0), (-150, -352, 0), (-190, -362, 60), (-110, -362, 300), (-164, -358, 0))
    for m, (x, y, a) in zip(cover, post):
        q = 2.6 if m.startswith('container') else 1.5
        b = math.radians(a)
        cx, cy = x+q*math.sin(b), y+q*math.cos(b)
        at(m, cx, cy, a)
        if m == 'pallet_goods':
            at('crate', cx+1.3*math.cos(b), cy-1.3*math.sin(b), a+12)
        if m == 'barrel_stack':
            at('barrel', cx-1.5*math.cos(b), cy+1.5*math.sin(b), 0)
    for m, x, y, a in (('container_red', -196, -334, 90), ('container_teal', -193.2, -334.4, 90), ('container_ochre', -196, -342, 88), ('container_teal', -106.5, -336, 90), ('container_red', -106.5, -344, 91), ('container_ochre', -109.4, -337, 90), ('container_red', -136, -330, 0), ('container_teal', -164, -331, 4), ('container_ochre', -118, -352, 20), ('container_red', -180, -351, 340), ('crane_small', -122, -336, 140), ('pallet_goods', -140, -338, 10), ('pallet_goods', -160, -338.6, 80), ('pallet_goods', -161.6, -339, 20), ('barrel_stack', -142, -346, 40), ('crate', -156, -346, 20), ('crate', -157, -345, 50), ('pallet_goods', -176, -332, 30), ('pallet_goods', -124.4, -358, 0), ('barrel_stack', -194, -354, 90), ('cart', -146, -324, 60), ('container_red', -190, -372, 0), ('container_teal', -190, -375, 2), ('container_ochre', -112, -372, 0), ('container_teal', -112, -375.2, 0), ('container_red', -198.6, -350, 90), ('container_ochre', -105.8, -354, 90), ('container_teal', -177, -324, 90), ('container_red', -123, -323, 88), ('container_ochre', -140, -331, 90), ('container_teal', -160.4, -325, 90), ('barrel_stack', -146, -333, 0), ('pallet_goods', -154, -334, 45), ('crate', -152.6, -333, 10), ('pallet_goods', -168, -350, 10), ('pallet_goods', -134, -351, 70), ('crate', -132.8, -350, 20), ('scrap_heap', -199, -382, 0), ('fish_stall', -106.5, -386, 270), ('barrel_stack', -118, -360, 30), ('pallet_goods', -183, -358, 0), ('lamp_blade', -170, -326, 0), ('lamp_blade', -130, -326, 0), ('lamp_blade', -176, -356, 0), ('lamp_blade', -124, -350, 0)):
        at(m, x, y, a)
    for m, x, y, a in (('container_ochre', -196, -334.2, 90), ('container_teal', -190, -373.4, 4), ('container_red', -112, -373.6, 356)):
        inst(m, x, y, P.Z(x, y, 'harbour')+G+2.62, a)


def dress(inst, local, base):
    """Goods, furniture and tools inside the public buildings. Only put down where the building leaves room."""
    import city_layout as CL
    G_ = 'pallet_goods'
    plan = dict(
        customs_house=(.1, [(G_, -16, 8.4, 0), ('barrel_stack', -16.2, 5.6, 90), (G_, -15.8, 2.6, 15), ('crate', -14.4, 2.2, 40), (G_, 4.6, 9.2, 0), (G_, 6.4, 9.2, 5), ('crate', 8.1, 9.3, 20), ('crate', -7.4, -9.4, 10), (G_, -5.4, -9.4, 0), (G_, -3.6, -9.3, 8), ('barrel_stack', -1.2, -9.6, 0), (G_, 1.6, -9.3, 80), ('crate', 3.2, -9.4, 30), ('crate', 4.6, -8.2, 5), (G_, 4.7, -4.6, 0), ('barrel_stack', 4.9, -2.4, 90), (G_, -3.4, .6, 20), ('crate', -2.2, .2, 50), (G_, 2.8, 3.4, 70), ('cart', .6, -5.4, 30), (G_, -7.2, 5.2, 90), ('crate', 16.3, -9.5, 0), (G_, 14.6, -9.6, 0), ('ingots', 8, -9.4, 0), ('ingots', 7, -7.2, 90), ('ingots', 7, -5.2, 90), ('barrel_stack', 16.6, -6.6, 90), ('planter_round', -9.6, 9.6, 0)]),
        foundry=(.1, [('ingots', x, y, a) for x, y, a in ((-22, 9, 0), (-19.4, 9.4, 90), (-16.4, 9, 0), (18, 9, 0), (21, 8.6, 90), (6, -2.6, 0), (-6.4, -2.4, 90), (12, 10.4, 0))]+[('crucible', -11, 5, 30), ('crucible', 13.6, 3.4, 200), (G_, 23, 4, 0), (G_, 23.4, 1.6, 10), ('barrel_stack', -24, 3, 90), ('scrap_heap', -22, -4, 0), ('scrap_heap', 21.6, -5, 90), ('cart', 3.4, 7.6, 60), ('crate', 9, 11, 10), ('crate', 7.6, 11.2, 60), (G_, -13, 11, 0)]),
        station_hall=(.1, [('cart', -14, 6, 80), (G_, -22, 11, 0), (G_, -20, 11.4, 20), ('planter_round', 9.5, 10, 0), ('planter_round', -9.5, 10, 0), ('market_stall', 21, 5, 270), ('bin', -6.4, 9.6, 0), ('bin', 6.4, 9.6, 0), ('vending_machine', 28.4, -1.5, 270)]),
        post_office=(.1, [(G_, -17, 9, 0), (G_, -15, 9.4, 10), ('cart', -12, 7, 40), ('cart', 11, 8, 300), ('crate', 14, 9, 20), ('planter_round', 6, 12, 0), ('planter_round', -6, 12, 0)]),
        research_lab=(.1, [('charge_post', 8.4, 6.4, 0), ('charge_post', -8.4, 6.4, 0), ('planter_round', 5.4, 9.4, 0), ('planter_round', -5.4, 9.4, 0), ('canister', -12.4, -1, 0), ('canister', -12.4, 0, 40), ('canister', 12.4, 1, 0)]))
    from city_places import ANCH
    dirs = np.array([(math.cos(a), 0, math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)])
    n = 0
    for place, (z, items) in plan.items():
        R = CL.Ray(CL.world([dict(m='city/'+place, p=[0, 0, 0], yaw=0, s=1)]))
        yaw = P.PLACE[place][2]
        for m, x, y, a in items:
            r = {G_: .85, 'barrel_stack': .9, 'crate': .6, 'scrap_heap': 2.4, 'crucible': 1.5, 'cart': 1.4, 'ingots': .9, 'market_stall': 1.9}.get(m, .6)
            o = np.array([x, z+.6, y])
            floor = float(R.cast(o, (0, -1, 0))[0])
            if abs(floor-.6) > .1 or R.cast(np.repeat(o[None], 12, 0), dirs).min() < r:
                continue
            if any(math.hypot(x-q[0], y-q[1]) < r+1.1 and abs(q[2]-z) < 2 for q in ANCH[place].values()):
                continue
            wx, wy = local(place, x, y)
            inst(m, wx, wy, base(place)+z, yaw+a)
            n += 1
    print('things inside buildings', n)


def roofs(I, R, inst):
    """Rooftop routes: planks across narrow streets wherever two roofs face each other at the same height, gardens and pigeon lofts on flat roofs."""
    r = random.Random(77)
    used = []
    n = [0, 0]

    def h(x, y, top):
        return top-float(R.cast((x, top, y), (0, -1, 0))[0])
    for isle, most in (('oldtown', 34), ('station', 12)):
        count = 0
        for s in P.ST.values():
            if s['isle'] != isle:
                continue
            l = s['line']
            for d in np.arange(6, l.length-6, 1.2):
                if count >= most:
                    break
                a, b = l.interpolate(d-1).coords[0], l.interpolate(d+1).coords[0]
                t = math.atan2(b[1]-a[1], b[0]-a[0])
                nx_, ny = -math.sin(t), math.cos(t)
                x, y = l.interpolate(d).coords[0]
                z = P.Z(x, y, isle)
                if any(math.hypot(x-u[0], y-u[1]) < 13 for u in used):
                    continue
                edge = []
                for sgn in (-1, 1):
                    for o in np.arange(1.2, 6.6, .3):
                        q = h(x+nx_*o*sgn, y+ny*o*sgn, z+40)
                        if q > z+5.5:
                            edge.append((o, h(x+nx_*(o+1.0)*sgn, y+ny*(o+1.0)*sgn, z+40), h(x+nx_*(o+1.7)*sgn, y+ny*(o+1.7)*sgn, z+40)))
                            break
                if len(edge) < 2 or abs(edge[0][1]-edge[1][1]) > .85 or max(edge[0][1], edge[1][1]) > z+26 or any(abs(e[1]-e[2]) > .95 for e in edge):
                    continue
                w = edge[0][0]+edge[1][0]
                size = next((k for k in (6, 9, 12) if w+2.0 <= k), None)
                if not size:
                    continue
                m = (edge[1][0]-edge[0][0])/2
                top = max(edge[0][1], edge[1][1])
                c = (x+nx_*m, y+ny*m)
                if max(h(c[0]+nx_*k, c[1]+ny*k, top+2.2) for k in (-1.2, 0, 1.2)) > top+.02:
                    continue
                inst(f'roof_plank_{size}', c[0], c[1], top+.06, 90-math.degrees(math.atan2(ny, nx_)))
                used.append((x, y))
                count += 1
        n[0] += count
    for i in list(I):
        m = i['m'].split('/')[1]
        if not m.startswith(('ot_', 'st_', 'hb_', 'house_', 'mid_')) or r.random() > .5:
            continue
        x, z, y = i['p']
        a = math.radians(i['yaw'])
        for lx, ly in ((0, 0), (0, -2), (1.5, 1), (-1.5, -1)):
            cx, cy = x+lx*math.cos(a)+ly*math.sin(a), y-lx*math.sin(a)+ly*math.cos(a)
            H = [h(cx+u*math.cos(a)+v*math.sin(a), cy-u*math.sin(a)+v*math.cos(a), z+60) for u in (-2.9, -1.4, 0, 1.4, 2.9) for v in (-2.4, 0, 2.3)]
            if min(H) > z+5 and max(H)-min(H) < .06:
                inst(r.choice(('roof_garden', 'pigeon_loft', 'roof_garden')), cx, cy, min(H), i['yaw'])
                n[1] += 1
                break
    print('roof planks and roof gardens', n)
