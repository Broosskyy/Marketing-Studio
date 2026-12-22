"""Fills the V2 districts: rows of houses along every street and lane, courtyards, trees, lamps and props.

Deterministic. fill(anchors) returns the instances of all districts and writes the tree pits for city_ground2.
Run: python city_fill.py <out.png>   draws the plan.
"""
import json
import math
import os
import random

import numpy as np
import shapely
from shapely.prepared import prep

import city_plan as C
import city_plan2 as P
from city_plan2 import G, LineString, Point, Polygon, obox, sbox, unary_union
from city_quarter import CAT
import city_works  # noqa: F401  (registers its buildings)

HERE = os.path.dirname(os.path.abspath(__file__))
PLASTER = ['plaster_white', 'plaster_sand', 'plaster_coral', 'plaster_sage', 'plaster_sky', 'plaster_rose', 'plaster_ochre']
BRICK = ['brick', 'brick_pale', 'brick_soot']
SHEET = ['corrugated_teal', 'corrugated_red', 'corrugated_ochre', 'corrugated']
# district -> list of (weight, building)
MIX = dict(
    oldtown=[(3 if CAT[n]['w'] < 9 else 2, n) for n in CAT if n.startswith('ot_')],
    station=[(3, 'st_01'), (3, 'st_02'), (2, 'st_03'), (4, 'st_04'), (4, 'st_05'), (3, 'st_06'), (1, 'st_07'), (3, 'st_08'), (1, 'ot_09'), (1, 'ot_13')],
    harbour=[(3, 'wh_brick'), (3, 'wh_wide'), (3, 'wh_tall'), (2, 'shed_metal'), (3, 'hb_01'), (3, 'hb_02'), (3, 'hb_03'), (3, 'hb_04')],
    works=[(3, 'saw_factory'), (2, 'gas_holder'), (2, 'silo_row'), (2, 'pump_house'), (3, 'tank_farm'), (3, 'wh_brick'), (2, 'wh_wide'), (1, 'wh_tall'), (2, 'shed_metal'), (1, 'stack_tower'), (2, 'hb_02')],
    tech=[(3, 'tc_terrace'), (2, 'tc_spire'), (2, 'tc_drum'), (4, 'tc_wave'), (3, 'tc_green')],
)
WARE = {'wh_brick', 'wh_wide', 'wh_tall', 'shed_metal', 'saw_factory', 'gas_holder', 'silo_row', 'tank_farm', 'stack_tower'}
YARD = sbox(-4, -380, 66, -344)          # open container yard of the harbour
ONCE = {'tc_drum': 5, 'tc_spire': 6, 'stack_tower': 3, 'gas_holder': 3, 'silo_row': 4, 'st_07': 3, 'pump_house': 3}


class Isle:
    """Bookkeeping of one district while it fills up."""

    def __init__(s, name, anchors, extra):
        s.name = name
        s.r = random.Random(sum(map(ord, name))*7)
        g = P.ISLE[name]
        s.land = g.buffer(-2.6)
        s.kerb = P.kerbs(name)
        s.lane = P.lanes(name)
        s.square = P.squares(name)
        s.park = unary_union([q[0] for q in P.PARKS.values() if q[1] == name]+[Polygon()]).buffer(0)
        s.places = unary_union([obox(x, y, w+1.6, d+1.6, a) for x, y, a, w, d, z in P.PLACE.values()]+[Polygon()])
        s.rail = unary_union([P.RAIL2_LINE.buffer(6.4)]+[LineString([p[:2] for p in q]).buffer(3.2) for q in P.rail_bulbs().values()])
        s.spots = unary_union([Point(x, y).buffer(3.2) for x, y in anchors]+list(extra)+[Polygon()])
        s.decks = unary_union(list(P.DECKS.values())).buffer(6)
        s.fixed = unary_union([s.kerb.buffer(.04), s.lane.buffer(.25), s.square, s.park, s.places, s.rail, s.spots, s.decks])
        s.house = []           # (polygon, name, x, y, yaw)
        s.tree = None
        s.used = []            # polygons of props
        s.out = []             # (model, x, y, z, yaw, scale, paint)
        s.count = {}

    def z(s, x, y):
        return P.Z(x, y, s.name)+G

    def add(s, m, x, y, yaw=0, k=1.0, z=None, v=None, dz=0.0):
        s.out.append((m, x, y, (s.z(x, y) if z is None else z)+dz, yaw, k, v))

    def free(s, g, houses=True):
        if not s.land.contains(g) or s.fixed.intersects(g):
            return False
        return not (houses and any(h[0].intersects(g) for h in s.house))

    def clear(s, g):
        """Free of everything including other props (streets are allowed to be checked by the caller)."""
        return not any(h[0].intersects(g) for h in s.house) and not any(u.intersects(g) for u in s.used)


def paint(r, name):
    """Colour variant of a house: the wall slot is exchanged for another one of the same family."""
    o = CAT[name]['o']
    if not o:
        if name == 'shed_metal' and r.random() < .7:
            return 'corrugated_teal>'+r.choice(SHEET)
        if name == 'tank_farm' and r.random() < .5:
            return 'corrugated_ochre>'+r.choice(SHEET)
        if name in ('saw_factory', 'wh_brick') and r.random() < .5:
            return 'brick>'+r.choice(BRICK)
        return None
    w = o.get('wall2') or o.get('wall', 'plaster_white')
    fam = PLASTER if w.startswith('plaster') else BRICK if w.startswith('brick') else None
    if not fam or r.random() < .3:
        return None
    n = r.choice(fam)
    return None if n == w else f'{w}>{n}'


def rows(I, st, side, start=2.0):
    """Terraced houses along one side of a street."""
    line = st['line']
    off = st['w']/2+st['s']+(.12 if st['kind'] == 'road' else .3)
    L = line.length
    r = I.r
    pos = start+r.uniform(0, 3)
    last = None

    def at(s):
        p = line.interpolate(s)
        a, b = line.interpolate(max(0, s-.8)), line.interpolate(min(L, s+.8))
        d = np.array([b.x-a.x, b.y-a.y])
        d /= max(np.linalg.norm(d), 1e-6)
        n = np.array([-d[1], d[0]])*side
        return np.array([p.x, p.y])+n*off, n
    while pos < L-3:
        done = False
        pool = list(MIX[I.name])
        for _ in range(9):
            tot = sum(w for w, n in pool)
            if not tot:
                break
            q = r.random()*tot
            for w, n in pool:
                q -= w
                if q <= 0:
                    break
            pool = [p for p in pool if p[1] != n]
            if n == last or I.count.get(n, 0) >= ONCE.get(n, 999):
                continue
            if any(h[1] == n and math.hypot(h[2]-at(pos)[0][0], h[3]-at(pos)[0][1]) < 26 for h in I.house) and r.random() < .85:
                continue
            w, d = CAT[n]['w'], CAT[n]['d']
            if pos+w > L-1:
                continue
            a, na = at(pos)
            b, nb = at(pos+w)
            t = b-a
            c = np.linalg.norm(t)
            if c < w*.8:
                continue
            t /= c
            nrm = np.array([-t[1], t[0]])*side
            yaw = math.degrees(math.atan2(-nrm[0], -nrm[1]))
            for back in (0, .5, 1.0, 1.7, 2.6):
                m = (a+b)/2+nrm*(d/2+back)
                g = obox(m[0], m[1], w-.02, d, yaw)
                if I.free(g):
                    zz = [P.Z(*((a+b)/2+nrm*(back-.4)+t*q), I.name) for q in (-w*.42, -w*.2, 0, w*.2, w*.42)]
                    zb = [P.Z(x, y, I.name) for x, y in g.exterior.coords[:4]]
                    if max(zz)-min(zz) > 1.9 or max(zb)-max(zz) > 2.6 or max(zz)-min(zb) > 5.5:
                        continue
                    base = max(zz)*.75+np.mean(zz)*.25+G+.02
                    I.house.append((g, n, m[0], m[1], yaw))
                    I.add(n, m[0], m[1], yaw, 1, base, paint(r, n))
                    I.count[n] = I.count.get(n, 0)+1
                    pos += w+(r.uniform(0, .15) if r.random() < (.8 if I.name in ('oldtown', 'station') else .3) else r.uniform(2.2, 5.5))
                    last = n
                    done = True
                    break
            if done:
                break
        if not done:
            pos += 2.0


def infill(I, n):
    """Back buildings inside the blocks and out towards the coast, with alleys between them."""
    r = I.r
    small = dict(oldtown=['ot_01', 'ot_03', 'ot_05', 'ot_08', 'ot_12', 'ot_07', 'ot_14', 'ot_10'], station=['st_04', 'st_05', 'st_08', 'st_02', 'ot_07', 'st_06'], harbour=['hb_02', 'hb_04', 'wh_brick', 'shed_metal'], works=['tank_farm', 'pump_house', 'shed_metal', 'gas_holder', 'wh_brick', 'stack_tower', 'silo_row'], tech=['tc_green', 'tc_wave', 'tc_drum', 'tc_spire', 'tc_terrace'])[I.name]
    gap = dict(oldtown=1.5, station=3.2, harbour=3, works=3.4, tech=7)[I.name]
    x0, y0, x1, y1 = I.land.bounds
    k = 0
    for _ in range(n*70):
        if k >= n:
            break
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        near = min(I.house, key=lambda h: (h[2]-x)**2+(h[3]-y)**2)
        if math.hypot(near[2]-x, near[3]-y) > 34:
            continue
        b = r.choice(small)
        if I.count.get(b, 0) >= ONCE.get(b, 999)+(2 if I.name == 'works' else 0):
            continue
        yaw = near[4]+r.choice((0, 0, 180, 90))+r.uniform(-7, 7)
        g = obox(x, y, CAT[b]['w'], CAT[b]['d'], yaw)
        if not I.free(g.buffer(1.2), False) or any(h[0].distance(g) < gap for h in I.house) or any(u.intersects(g) for u in I.used):
            continue
        q = math.radians(yaw)
        f = [P.Z(x+math.sin(q)*CAT[b]['d']/2+math.cos(q)*t, y+math.cos(q)*CAT[b]['d']/2-math.sin(q)*t, I.name) for t in (-2, 0, 2)]
        zb = [P.Z(a, c, I.name) for a, c in g.exterior.coords[:4]]
        if max(zb)-max(f) > 1.8 or max(f)-min(zb) > 3.4:
            continue
        I.house.append((g, b, x, y, yaw))
        I.add(b, x, y, yaw, 1, max(f)+G+.02, paint(r, b))
        I.count[b] = I.count.get(b, 0)+1
        k += 1


def across(I, s, line, w):
    """House walls left and right of a lane at arc length s: (distance left, distance right, mid point, yaw) or None."""
    p, q = line.interpolate(s), line.interpolate(min(s+.6, line.length))
    d = np.array([q.x-p.x, q.y-p.y])
    if np.linalg.norm(d) < 1e-6:
        return None
    d /= np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    D = []
    for k in (1, -1):
        ray = LineString([(p.x, p.y), (p.x+n[0]*k*9, p.y+n[1]*k*9)])
        hit = [Point(p.x, p.y).distance(h[0].intersection(ray)) for h in I.house if h[0].intersects(ray)]
        if not hit:
            return None
        D.append(min(hit))
    m = np.array([p.x, p.y])+n*(D[0]-D[1])/2
    return D[0]+D[1], m, math.degrees(math.atan2(-n[1], n[0])), (p.x, p.y)


def lanes(I):
    r = I.r
    for nm, st in P.ST.items():
        if st['isle'] != I.name:
            continue
        line, L = st['line'], st['line'].length
        if st['kind'] == 'lane':
            s, side = 5, 1
            while s < L-3:
                p, q = line.interpolate(s), line.interpolate(s+.5)
                d = np.array([q.x-p.x, q.y-p.y])
                d /= np.linalg.norm(d)
                n = np.array([-d[1], d[0]])*side
                x, y = p.x+n[0]*(st['w']/2-.2), p.y+n[1]*(st['w']/2-.2)
                g = Point(x, y).buffer(.4)
                if I.clear(g) and not I.kerb.intersects(g):
                    I.add('lamp_lane', x, y, 0)
                    I.used.append(g)
                side = -side
                s += 15
            s = 9
            while s < L-6:
                c = across(I, s, line, st['w'])
                if c and 4.6 < c[0] < 10:
                    zz = I.z(*c[3])
                    k = r.random()
                    if k < .16 and 5.0 < c[0] < 7.6 and st['w'] < 4.7:
                        I.add('lane_arch', c[1][0], c[1][1], c[2], max(.95, (c[0]+.5)/8), zz)
                        s += 26
                    elif k < .8:
                        for j in range(r.randrange(1, 3)):
                            c2 = across(I, min(s+j*1.6, L-1), line, st['w'])
                            if c2 and 4.6 < c2[0] < 10:
                                I.add('wash_line', c2[1][0], c2[1][1], c2[2], c2[0]/8, zz+r.choice((5.2, 6.4, 8.1)))
                        s += r.uniform(8, 15)
                    else:
                        I.add('lantern_line', c[1][0], c[1][1], c[2], c[0]/12, zz+4.6)
                        s += 10
                else:
                    s += 3
        elif I.name in ('oldtown', 'station') and nm not in ('west_in', 'old_south', 'harbour_link'):
            s = 14
            while s < L-8:
                c = across(I, s, line, st['w'])
                if c and 9 < c[0] < 18:
                    I.add('lantern_line', c[1][0], c[1][1], c[2], c[0]/12, I.z(*c[3])+7.2)
                s += r.uniform(24, 46)


def kerbside(I, pits):
    """Lamps, trees and street furniture on the pavements."""
    r = I.r
    lamp = dict(oldtown='street_lamp', station='street_lamp', harbour='street_lamp_tall', works='street_lamp_tall', tech='lamp_blade')[I.name]
    trees = dict(oldtown=['tree_plane', 'tree_cypress', 'tree_ginkgo'], station=['tree_plane', 'tree_ginkgo', 'tree_plane'], harbour=['tree_plane'], works=['tree_plane', 'tree_ginkgo'], tech=['tree_blossom', 'tree_ginkgo', 'tree_blossom'])[I.name]
    small = dict(oldtown=['pots', 'barrel', 'bin', 'stone_bench', 'cafe_table', 'cafe_table'], station=['bench', 'bin', 'bike_rack', 'planter_round', 'vending_machine', 'cafe_table'], harbour=['barrel', 'pallet_goods', 'bin', 'crate', 'barrel_stack'], works=['pallet_goods', 'canister', 'bin', 'crate', 'ingots'], tech=['pod_seat', 'charge_post', 'planter_long', 'bike_rack', 'bench'])[I.name]
    road = P.carriage(I.name)
    other = unary_union([road]+[P.CHASE and LineString(P.CHASE).buffer(4.3)])
    for nm, st in P.ST.items():
        if st['isle'] != I.name or st['kind'] != 'road':
            continue
        line, L = st['line'], st['line'].length
        for side in (1, -1):
            s = 6+(11 if side < 0 else 0)
            k = 0
            while s < L-4:
                p, q = line.interpolate(s), line.interpolate(s+.5)
                d = np.array([q.x-p.x, q.y-p.y])
                d /= max(np.linalg.norm(d), 1e-6)
                n = np.array([-d[1], d[0]])*side
                yaw = math.degrees(math.atan2(-n[0], -n[1]))
                k += 1
                if k % 3 == 1:
                    m, o, e = lamp, st['w']/2+.55, .35
                elif k % 3 == 2 and st['s'] >= 2.6:
                    m, o, e = r.choice(trees), st['w']/2+1.3, .75
                else:
                    m, o, e = r.choice(small), st['w']/2+st['s']-.55, .6
                    if r.random() < .3 or st['s'] < 1.6:
                        s += 7.4
                        continue
                    yaw += 0 if m not in ('bike_rack',) else 0
                x, y = p.x+n[0]*o, p.y+n[1]*o
                g = Point(x, y).buffer(e)
                if not other.intersects(g) and I.clear(g) and P.ground(I.name).contains(g.buffer(.5)) and not I.lane.intersects(g) and not I.places.intersects(g) and not I.spots.intersects(g) and not (m.startswith('tree') and I.rail.intersects(g.buffer(2))):
                    if m.startswith('tree'):
                        pits.setdefault(I.name, []).append((round(x, 2), round(y, 2)))
                        I.add(m, x, y, r.uniform(0, 360), r.uniform(.72, 1.0), dz=-.04)
                    else:
                        I.add(m, x, y, yaw, 1)
                    I.used.append(g)
                s += 7.4


def scatter(I, area, items, gap, n, edge=.4, rot=None, houses=True):
    """Poisson scatter of (weight, model, radius, scale range) inside a polygon."""
    if area.is_empty:
        return 0
    r = I.r
    pa = prep(area)
    x0, y0, x1, y1 = area.bounds
    k = 0
    pts = []
    tot = sum(i[0] for i in items)
    for _ in range(n*14):
        if k >= n:
            break
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        q = r.random()*tot
        for w, m, rad, sc in items:
            q -= w
            if q <= 0:
                break
        g = Point(x, y).buffer(rad)
        if not pa.contains(g) or any((x-a)**2+(y-b)**2 < (rad+c+gap)**2 for a, b, c in pts) or not I.clear(g.buffer(edge)):
            continue
        yaw = r.uniform(0, 360) if rot is None else rot+r.choice((0, 90, 180, 270))*(m not in ('container_teal', 'container_red', 'container_ochre'))+r.uniform(-3, 3)
        I.add(m, x, y, yaw, r.uniform(*sc), dz=-.03)
        pts.append((x, y, rad))
        I.used.append(g)
        k += 1
    return k


ONE = (1, 1)
YARDS = dict(
    oldtown=[(5, 'tree_plane', 1.4, (.6, .95)), (4, 'tree_cypress', .9, (.7, 1.1)), (3, 'tree_ginkgo', 1.2, (.6, .9)), (5, 'bush', .9, (.8, 1.3)), (4, 'pots', .9, ONE), (2, 'stone_bench', 1.1, ONE), (2, 'barrel_stack', 1.2, ONE), (2, 'barrel', .5, ONE), (3, 'flower_bed', 2.1, ONE), (1, 'well', 1.6, ONE), (3, 'cafe_table', 1.1, ONE)],
    station=[(6, 'tree_plane', 1.5, (.7, 1.05)), (4, 'tree_ginkgo', 1.2, (.7, 1)), (4, 'bush', .9, (.8, 1.4)), (4, 'flower_bed', 2.1, ONE), (3, 'bench', 1.1, ONE), (2, 'hedge', 2.1, ONE), (2, 'pots', .9, ONE), (1, 'swing', 2.2, ONE), (2, 'bike_rack', 1.1, ONE)],
    harbour=[(5, 'container_teal', 3.4, ONE), (5, 'container_red', 3.4, ONE), (4, 'container_ochre', 3.4, ONE), (5, 'pallet_goods', .9, ONE), (4, 'barrel_stack', 1.2, ONE), (4, 'crate', .8, ONE), (3, 'net_rack', 2.4, ONE), (2, 'canister', .6, ONE)],
    works=[(4, 'scrap_heap', 2.5, (.8, 1.3)), (4, 'pipe_run', 3.2, ONE), (4, 'ingots', 1.2, ONE), (3, 'container_red', 3.4, ONE), (3, 'container_ochre', 3.4, ONE), (4, 'pallet_goods', .9, ONE), (3, 'canister', .6, ONE), (2, 'crucible', 1.9, ONE), (2, 'tree_plane', 1.4, (.6, .9))],
    tech=[(5, 'tree_blossom', 1.4, (.7, 1)), (4, 'tree_ginkgo', 1.2, (.7, 1)), (4, 'solar_tree', 3.3, ONE), (3, 'pod_seat', 1.3, ONE), (4, 'planter_long', 1.8, ONE), (3, 'planter_round', 1.0, ONE), (1, 'sculpture_ring', 2.4, ONE), (4, 'bush', .9, (.8, 1.2)), (2, 'charge_post', .6, ONE)],
)


def rim(I):
    """Trees and bushes on the green edge of the quiet districts."""
    if I.name not in ('oldtown', 'station', 'tech'):
        return
    g = P.ISLE[I.name].buffer(-3.2).difference(P.ISLE[I.name].buffer(-8.6)).difference(unary_union([I.fixed]+[h[0] for h in I.house]))
    t = dict(oldtown=['tree_cypress', 'tree_plane'], station=['tree_plane', 'tree_ginkgo'], tech=['tree_blossom', 'tree_ginkgo'])[I.name]
    scatter(I, g, [(4, t[0], 1.0, (.7, 1.1)), (3, t[1], 1.2, (.6, 1.0)), (5, 'bush', .8, (.8, 1.5)), (2, 'bench' if I.name != 'oldtown' else 'stone_bench', 1.0, ONE), (2, 'rock_a', .9, (.4, .8))], 2.6, int(g.area/34))


def park(I):
    for n, (g, isle) in P.PARKS.items():
        if isle != I.name:
            continue
        g = g.buffer(0).difference(I.kerb.buffer(.8)).difference(I.lane).difference(I.spots).difference(I.places).difference(I.rail)
        if g.is_empty:
            continue
        c = g.representative_point() if not g.contains(g.centroid) else g.centroid
        hero = dict(crescent_park='gazebo', garden_oval='fountain', tech_garden='sculpture_ring', mole_garden='statue', works_green='gazebo', cliff_garden='stone_bench')[n]
        q = Point(c.x, c.y).buffer(5 if hero in ('gazebo', 'fountain') else 2.6)
        if g.contains(q):
            I.add(hero, c.x, c.y, 0)
            I.used.append(q)
        t = 'tree_blossom' if I.name == 'tech' else 'tree_plane'
        scatter(I, g, [(5, t, 1.4, (.8, 1.2)), (3, 'tree_ginkgo', 1.2, (.8, 1.1)), (4, 'bush', .9, (.8, 1.5)), (4, 'flower_bed', 2.1, ONE), (3, 'bench', 1.1, ONE), (3, 'grass_tuft', .4, (.8, 1.2))], 1.6, int(g.area/38)+3)


def shoreline(I, sea):
    """Moored boats, mooring posts and small cranes along the quays."""
    if I.name not in ('harbour', 'station', 'oldtown', 'works'):
        return
    r = I.r
    ring = P.ISLE[I.name].exterior
    s = 0
    boats = dict(harbour=[('boat_fish', 13, 2.5, 5), ('boat_sail', 11, 2.2, 4), ('barge', 27, 3.9, 2), ('rowboat', 5.5, 1.3, 4)], works=[('barge', 27, 3.9, 4), ('rowboat', 6, 1.3, 2)], station=[('boat_sail', 12, 2.2, 3), ('rowboat', 5.5, 1.3, 5), ('boat_fish', 13, 2.5, 2)], oldtown=[('rowboat', 5.5, 1.3, 5), ('boat_sail', 12, 2.2, 3)])[I.name]
    busy = [d.buffer(9) for d in P.DECKS.values()]+[I.rail]
    every = P.LAND2.union(sbox(-246, -246, 246, 243))
    while s < ring.length:
        m, l, w, _ = r.choices(boats, [b[3] for b in boats])[0]
        a, b = ring.interpolate(s), ring.interpolate(min(s+l, ring.length))
        t = np.array([b.x-a.x, b.y-a.y])
        c = np.linalg.norm(t)
        s += l+r.uniform(1, 6)+(r.uniform(8, 60) if I.name != 'harbour' and r.random() < .75 else r.uniform(0, 14) if r.random() < .4 else 0)
        if c < l*.93:
            continue
        t /= c
        n = np.array([t[1], -t[0]])
        mid = np.array([(a.x+b.x)/2, (a.y+b.y)/2])
        if every.contains(Point(*(mid+n*2))):
            n = -n
        x, y = mid+n*(w+.35)
        g = obox(x, y, w*2, l, math.degrees(math.atan2(t[0], t[1])))
        if every.intersects(g) or any(q.intersects(g) for q in busy):
            continue
        I.add(m, x, y, math.degrees(math.atan2(t[0], t[1]))+(180 if r.random() < .5 else 0), 1, sea)
        for k in (-.42, .42):
            p = mid+t*l*k-n*.9
            if I.name == 'harbour' and I.clear(Point(*p).buffer(.3)):
                I.add('bollard_quay', p[0], p[1], 0)


def harbour_extras(I):
    """Fixed composition of the working harbour: portal cranes, container stacks, mole light."""
    for x, y in ((-46, -389.4), (12, -389), (70, -388.9)):
        I.add('crane_quay', x, y, 180)
    r = I.r
    kinds = ['container_teal', 'container_red', 'container_ochre']
    for i in range(9):
        for j in range(5):
            x, y = 2+i*7.2, -376+j*7
            if i in (3, 6) or r.random() < .12:
                continue
            for lv in range(r.choice((1, 1, 2, 2, 3))):
                I.add(r.choice(kinds), x, y+r.uniform(-.1, .1), r.uniform(-1.4, 1.4), 1, I.z(x, y)+lv*2.62)
            I.used.append(obox(x, y, 6.4, 2.8, 0))
    I.add('lighthouse', -44, -479, 0)
    I.add('shed_metal', 194, -441, 0, .72)
    for x, y, m, a in ((-184, -444, 'crane_small', 180), (-184, -424, 'net_rack', 90), (-178, -414, 'barrel_stack', 0), (-190, -434, 'net_rack', 80), (-52, -430, 'crane_small', 270), (-36, -444, 'pallet_goods', 10), (-52, -452, 'net_rack', 0), (-36, -420, 'barrel_stack', 90), (76, -478, 'crane_small', 180), (70, -440, 'container_red', 90), (84, -450, 'container_teal', 90), (70, -424, 'pallet_goods', 0), (84, -430, 'barrel_stack', 0), (-44, -462, 'bench', 90), (76, -460, 'net_rack', 10)):
        I.add(m, x, y, a)
    # fish market on its square
    for i in range(5):
        for j in range(2):
            I.add('fish_stall' if (i+j) % 3 else 'market_stall', 107+i*8, -340-j*17, 0 if j else 180)
    for i in range(8):
        I.add('lantern_line', 123, -334-i*4.6, 0, 1.6, 4.2+G)
    # life below the viaduct
    for x in range(-170, 185, 26):
        g = obox(x, -281, 4, 3)
        if not I.kerb.intersects(g) and not I.spots.intersects(g) and I.land.contains(g):
            I.add(('market_stall', 'kiosk', 'cart', 'barrel_stack')[(x//26) % 4], x, -281, 180)
            I.used.append(g)


def works_extras(I):
    for nm, f in (('works_road', .72), ('furnace_loop', .18), ('furnace_loop', .62), ('coal_lane', .5)):
        l = P.ST[nm]['line']
        s = l.length*f
        p, q = l.interpolate(s), l.interpolate(s+1)
        k = (P.ST[nm]['w']/2+P.ST[nm]['s']+.4)/6.7
        g = obox(p.x, p.y, 20*k, 3, math.degrees(math.atan2(q.x-p.x, q.y-p.y)))
        if I.clear(g):
            I.add('pipe_bridge', p.x, p.y, math.degrees(math.atan2(q.x-p.x, q.y-p.y)), k)
            I.used.append(g)
    for x, y, m, a in ((402, -240, 'ingots', 0), (402, -252, 'crucible', 90), (402, -292, 'ingots', 90), (404, -322, 'scrap_heap', 0), (440, -316, 'crucible', 0), (456, -322, 'ingots', 40), (464, -306, 'pallet_goods', 0), (428, -324, 'pipe_run', 0)):
        g = Point(x, y).buffer(1.6)
        if not I.spots.intersects(g):
            I.add(m, x, y, a)
            I.used.append(g)


def square_extras(I):
    """Hand placed groups on the squares."""
    put = lambda m, x, y, a=0, k=1.0: (I.add(m, x, y, a, k), I.used.append(Point(x, y).buffer(.9))) if not I.spots.buffer(-2.2).intersects(Point(x, y).buffer(.8)) else None
    if I.name == 'oldtown':
        for x, y, m, a in ((-318, 80, 'cart', 80), (-318, 88, 'market_stall', 90), (-302, 100, 'market_stall', 270), (-303, 90, 'cart', 200), (-310, 104, 'well', 0), (-316, 71, 'cafe_table', 0), (-312, 70, 'cafe_table', 40), (-307, 70.5, 'cafe_table', 80), (-303, 71, 'cafe_table', 10), (-314.5, 70.6, 'parasol', 0), (-305.5, 70.6, 'parasol', 0), (-321, 98, 'barrel_stack', 0), (-299, 113, 'pots', 0), (-321, 115, 'pots', 0), (-299, 82, 'stone_bench', 90), (-321, 108, 'stone_bench', 90)):
            put(m, x, y, a)
        for i in range(5):
            I.add('lantern_line', -310, 74+i*9.5, 0, 2.3, 2.6+G+5.0)
        for x, y, m, a in ((-360, 6, 'fountain', 0), (-352, 13, 'cafe_table', 0), (-354, 15.5, 'cafe_table', 60), (-369, 12, 'cart', 40), (-367, -1, 'stone_bench', 45), (-353, -1, 'stone_bench', 315)):
            put(m, x, y, a, .72 if m == 'fountain' else 1)
        for x, y, m, a in ((-372, 96, 'stone_bench', 90), (-372, 128, 'stone_bench', 90), (-384, 132, 'pots', 0), (-384, 92, 'pots', 0), (-368, 104, 'tree_cypress', 0), (-368, 120, 'tree_cypress', 0), (-376, 134, 'cart', 200), (-386, 100, 'street_lamp', 0), (-386, 124, 'street_lamp', 0)):
            put(m, x, y, a)
    if I.name == 'station':
        for x, y, m, a in ((-345, -248, 'fountain', 0), (-370, -236, 'tram_stop', 0), (-320, -236, 'kiosk', 180), (-382, -252, 'cart', 60), (-312, -254, 'cart', 300), (-362, -256, 'bench', 0), (-328, -256, 'bench', 0), (-372, -254, 'planter_round', 0), (-318, -254, 'planter_round', 0), (-352, -230, 'street_lamp_tall', 0), (-338, -230, 'street_lamp_tall', 0), (-386, -240, 'bike_rack', 90), (-306, -240, 'bike_rack', 90), (-356, -243, 'planter_long', 90), (-334, -243, 'planter_long', 90)):
            put(m, x, y, a)
    if I.name == 'tech':
        for k in range(8):
            a = 2*math.pi*(k+.5)/8
            put(('solar_tree', 'pod_seat')[k % 2], 405+20*math.sin(a), 90+20*math.cos(a), math.degrees(a)+180)
        for k in range(12):
            a = 2*math.pi*k/12
            if k % 3:
                put('lamp_blade', 405+26*math.sin(a), 90+26*math.cos(a), math.degrees(a)+180)
        for x, y, m, a in ((388, 58, 'planter_long', 90), (422, 58, 'planter_long', 90), (388, 66, 'tree_blossom', 0), (422, 66, 'tree_blossom', 0), (388, 116, 'tree_blossom', 0), (422, 116, 'tree_blossom', 0), (384, 90, 'planter_round', 0), (426, 90, 'planter_round', 0)):
            put(m, x, y, a, .9 if m.startswith('tree') else 1)


def fill(anchors, sea=C.SEA):
    out, pits, report = {}, {}, {}
    ext = [LineString(P.CHASE).buffer(4.6), YARD]
    for n in P.ISLE:
        I = Isle(n, [a for a in anchors if P.ISLE[n].buffer(12).contains(Point(*a))], ext)
        if n == 'harbour':
            harbour_extras(I)
        if n == 'works':
            works_extras(I)
        square_extras(I)
        order = sorted((k for k, s in P.ST.items() if s['isle'] == n), key=lambda k: (P.ST[k]['kind'] != 'lane') if n == 'oldtown' else -P.ST[k]['line'].length)
        for k in order:
            for side in (1, -1):
                rows(I, P.ST[k], side)
        infill(I, dict(oldtown=130, station=70, harbour=14, works=22, tech=12)[n])
        lanes(I)
        kerbside(I, pits)
        park(I)
        rim(I)
        rest = I.land.difference(unary_union([I.fixed]+[h[0].buffer(.5) for h in I.house]))
        scatter(I, rest, YARDS[n], .9, int(rest.area/(46 if n in ('oldtown', 'station', 'tech') else 60)))
        shoreline(I, sea)
        out[n] = I
        ha = sum(h[0].area for h in I.house)
        report[n] = (len(I.house), len(I.out), round(ha), round(ha/P.ISLE[n].area, 2))
    json.dump(pits, open(os.path.join(HERE, 'city_pits.json'), 'w'), separators=(',', ':'))
    return out, report


def draw(out, path, scale=1.0):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (int(1240*scale), int(840*scale)), (60, 90, 110))
    d = ImageDraw.Draw(im)
    X = lambda x, y: ((x+620)*scale, (330-y)*scale)

    def poly(g, c):
        for q in C._parts(g) if not g.is_empty else []:
            d.polygon([X(*p) for p in q.exterior.coords], fill=c)
            for h in q.interiors:
                d.polygon([X(*p) for p in h.coords], fill=(190, 180, 160))
    for n, I in out.items():
        poly(P.ground(n), (190, 180, 160))
        poly(I.kerb, (150, 145, 140))
        poly(P.carriage(n), (90, 90, 95))
        poly(I.square, (215, 205, 180))
        poly(I.lane, (170, 150, 125))
        poly(I.park, (130, 160, 100))
        poly(I.places, (200, 60, 60))
        for h in I.house:
            poly(h[0], dict(oldtown=(196, 120, 80), station=(150, 80, 70), harbour=(80, 110, 120), works=(110, 90, 80), tech=(220, 225, 225))[n])
        for m, x, y, z, a, k, v in I.out:
            a, b = X(x, y)
            r = 2.2*scale if 'tree' in m else 1.1*scale
            if m not in CAT:
                d.ellipse([a-r, b-r, a+r, b+r], fill=(70, 120, 60) if 'tree' in m or m == 'bush' else (40, 40, 60))
    d.line([X(*p) for p in P.RAIL2], fill=(40, 160, 150), width=3)
    im.save(path)


if __name__ == '__main__':
    import sys
    L = json.load(open(os.path.join(os.path.dirname(HERE), 'Unity/Assets/Nexus/Resources/Data/layout.json')))
    o, rep = fill([(a['p'][0], a['p'][2]) for a in L['anchors']])
    print(rep, sum(r[1] for r in rep.values()))
    draw(o, sys.argv[1], 1.0)
