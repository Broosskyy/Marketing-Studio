"""V2 part of the layout: districts, places, anchors, paths. Called by city_layout.build()."""
import math

import numpy as np

import city_plan2 as P
from city_plan2 import C, G, Point


def local(place, lx, ly):
    """Local place coordinates to the plan."""
    x, y, yaw = P.PLACE[place][:3]
    q = math.radians(yaw)
    return x+lx*math.cos(q)+ly*math.sin(q), y-lx*math.sin(q)+ly*math.cos(q)


def base(place):
    """Floor level of a place: the pavement in front of it."""
    x, y, yaw, w, d, z = P.PLACE[place]
    fx, fy = local(place, 0, d/2+1)
    return P.Z(fx, fy)+G if z is None else z+G


UNDER = (-3000.0, 0.0)          # the Undercroft is a space of its own, far from the city
METRO = (-3000.0, 400.0)        # so is the metro passage
ENTRIES = dict(metro_station=(-331, -232, 180), metro_core=(-34, -46, 90), metro_tech=(389, 74, 90))    # pavilions: x, y, yaw
INDOOR = [('station_hall', x, y, z, (1, .84, .6), 16, 4) for x, y, z in ((-13, 3, 7), (0, 3, 9), (13, 3, 7), (0, -11, 8))]+[('customs_house', x, y, z, (1, .8, .55), 13, 4) for x, y, z in ((-10, 1, 3.6), (0, 3, 3.6), (0, -6, 3.6), (12, -6, 3.6), (-11, 0, 8.4), (3, 0, 8.4))]+[('customs_house', 11, 2, 3.4, (1, .8, .55), 11, 4)]+[
    ('tea_house', x, y, 2.8, (1, .72, .42), 10, 4) for x, y in ((-4, 1), (4, 1))]+[('tenement', -3.6, 0, 8.9, (1, .78, .5), 11, 4), ('tenement', 5, 1, 8.4, (1, .85, .6), 9, 3), ('tenement', 5, 1, 2.6, (1, .85, .6), 9, 3)]+[
    ('research_lab', x, y, z, (.8, .95, 1), 14, 4) for x, y, z in ((0, 0, 4.4), (-10, 3, 4), (10, 0, 4), (0, -8, 9))]+[('foundry', x, -4, 4, (1, .5, .2), 15, 6) for x in (-18, 0, 18)]+[('foundry', x, -12.6, 9.6, (1, .78, .5), 11, 4) for x in (-20, -10, 0, 10, 20)]+[('tech_dome', 0, 0, 11, (1, .8, .5), 26, 5)]


def extend(I, A, W, L, Zn, inst, anc, light, dens, smooth):
    import city_ground2 as GR
    import city_places2  # noqa: F401  (registers its places)
    from city_places import ANCH, PLACES, UC_LIGHTS, UC_PARTS
    # ground and bridges
    for isle in P.ISLE:
        for n, x, y in GR.chunk_list(isle):
            inst(n, x, y, 0)
    for k, b in P.BR2.items():
        for i in range(b['spans']):
            c = b['p0']+b['d']*(20*i+10)
            inst('bridge_side', c[0], c[1], 0, b['yaw'])
    # places
    for n, (x, y, yaw, w, d, z) in P.PLACE.items():
        if n not in PLACES:
            continue
        zb = base(n)
        inst(n, x, y, zb, yaw)
        for a, (lx, ly, lz, ay) in ANCH.get(n, {}).items():
            ax, ay_ = local(n, lx, ly)
            anc(a, ax, ay_, None, yaw+ay, zb+lz+1.7)
    inst('undercroft', *UNDER, 0)
    for a, (lx, ly, lz, ay) in ANCH['undercroft'].items():
        anc(a, UNDER[0]+lx, UNDER[1]+ly, None, ay, lz+1.7)
    A[[a['name'] for a in A].index('undercroft_origin')].update(p=[UNDER[0], 0, UNDER[1]], _free=1)
    for p, lx, ly, lz, c, rng, k in INDOOR:
        ax, ay_ = local(p, lx, ly)
        light(ax, ay_, base(p)+lz, c, rng, k)
    # movable parts of the Undercroft and its light
    for m, x, y, z, yaw in UC_PARTS+[('uc_water', 0, 0, -.55, 0)]:
        inst(m, UNDER[0]+x, UNDER[1]+y, z, yaw)
    for x, y, z, c, rng, k in UC_LIGHTS:
        light(UNDER[0]+x, UNDER[1]+y, z, c, rng, k)
    # metro: pavilions in three quarters lead into one passage
    inst('metro_passage', *METRO, 0)
    for a, (lx, ly, lz, ay) in ANCH['metro_passage'].items():
        anc(a, METRO[0]+lx, METRO[1]+ly, None, ay, lz+1.7)
    A[[a['name'] for a in A].index('metro_origin')].update(p=[METRO[0], 0, METRO[1]], _free=1)
    for y in (-21, -10, 0, 10, 21):
        light(METRO[0]+3, METRO[1]+y, 4.6, (1, .86, .62), 13, 4)
    for n, (x, y, yaw) in ENTRIES.items():
        z = (P.Z(x, y) if P.isle_of(x, y) else 0)+G
        inst('metro_entry', x, y, z, yaw)
        q = math.radians(yaw)
        anc(n, x+math.sin(q)*4.8, y+math.cos(q)*4.8, None, yaw+180, z+2)
        light(x, y, z+2.4, (1, .85, .6), 9, 4)
    # free standing anchors
    up = lambda x, y: P.Z(x, y)+G+3
    pt = lambda n, x, y, yaw=0: anc(n, x, y, None, yaw, up(x, y))
    pt('customs_gate', -150, -312.4, 180)
    pt('customs_yard', -150, -338, 180)
    pt('customs_exit', -208, -357, 270)
    pt('customs_worker_2', -186, -380, 45)
    pt('customs_worker_3', -110, -382, 315)
    for k, (x, y, a) in enumerate(((-158, -318, 0), (-142, -318, 0), (-184, -326, 20), (-116, -326, 340), (-172, -342, 0), (-128, -344, 0), (-150, -352, 0), (-190, -362, 60), (-110, -362, 300), (-164, -358, 0))):
        pt(f'customs_post_{k+1}', x, y, a)
    pt('rook_post', 13, -292, 300)
    pt('harbour_center', 123, -349, 0)
    pt('oldtown_center', -379, 112, 90)
    pt('works_center', 409, -285, 0)
    pt('tech_center', 405, 90, 180)
    pt('station_center', -345, -238.6, 0)
    pt('blocks_center', -310, 93, 0)
    for k, (x, y, a) in enumerate(((-322, 74, 60), (-298, 76, 300), (-322, 112, 120), (-298, 108, 240), (-310, 114, 180))):
        pt(f'blocks_civ_{k+1}', x, y, a)
    pt('blocks_safe', -289.5, 86, 270)
    W.append(('tram_2', 'tram', True, 3, [(p[0], p[1], P.RAIL_Z) for p in P.rail_loop()]))
    # chase: closed drivable route; the start is beside the Parcel Garage
    pts = [(x, y, (P.Z(x, y) if P.isle_of(x, y) else 0)+.03) for x, y in P.CHASE]
    W.append(('chase', 'road', True, 8, pts))
    k = min(range(len(pts)), key=lambda i: (pts[i][0]-150)**2+(pts[i][1]+52)**2)
    a, b = pts[k], pts[(k+1) % len(pts)]
    anc('chase_start', a[0], a[1], None, math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])), 3)
    zone = lambda n, c, s: Zn.append(dict(name=n, c=[c[0], c[2], c[1]], size=[s[0], s[2], s[1]]))
    for n, g in P.ISLE.items():
        x0, y0, x1, y1 = g.bounds
        zone(n, ((x0+x1)/2, (y0+y1)/2, 45), (x1-x0+20, y1-y0+20, 130))
    zone('undercroft', (UNDER[0], UNDER[1], 10), (90, 130, 60))
    zone('customs', (-152, -352, 12), (100, 84, 40))
    zone('metro', (*METRO, 3), (24, 64, 14))
    import city_gorge
    city_gorge.extend(I, A, W, L, Zn, inst, anc, light)
    import city_life
    city_life.yard(inst)
    city_life.dress(inst, local, base)
    city_life.traffic(W)
    city_life.boats(W)
    fill(I, A, light)
    I[:] = [i for i in I if not (-572 < i['p'][0] < -549 and abs(i['p'][2]-60) < 4.6 and not i['m'].startswith('city/isle'))]
    inst('west_bridge', -563, 60, 0)
    # trees that would stand inside a rock
    I[:] = [i for i in I if not (i['m'].startswith('city/tree') and any(math.hypot(i['p'][0]-x, i['p'][2]-y) < 1 for x, y in ((416.6, 387.6), (389.2, 244.2), (384.1, 243.4))))]
    I[:] = [i for i in I if not (i['m'].startswith(('city/tree', 'city/bush', 'city/boat', 'city/rowboat')) and 350 < i['p'][0] < 420 and 236 < i['p'][2] < 275 and i['p'][1] < city_gorge.Z(i['p'][0], i['p'][2])-.6)]


LAMPS = dict(street_lamp=(4.4, 13, 3), street_lamp_tall=(8.4, 18, 5), lamp_lane=(3.1, 10, 3), lamp_blade=(5.6, 13, 3))


def fill(I, A, light):
    """Houses, trees and props of all districts, plus the second rail line."""
    import city_fill as F
    import city_props2 as R
    spots = [(a['p'][0], a['p'][2]) for a in A]
    out, report = F.fill(spots)
    for isle in out.values():
        for m, x, y, z, yaw, s, v in isle.out:
            d = dict(m='city/'+m, p=[round(float(x), 3), round(float(z), 3), round(float(y), 3)], yaw=round(float(yaw) % 360, 2), s=round(float(s), 3))
            if v:
                d['v'] = v
            I.append(d)
            if m in LAMPS:
                h, r, i = LAMPS[m]
                light(x, y, z+h, r=r, i=i)
    pieces = {n: np.round(R.rail_point((a+b)/2)[0]) for n, a, b in R.rail_chunks()}
    pieces.update({n: np.round(np.mean([p[:2] for p in q], axis=0)) for n, q in P.rail_bulbs().items()})
    for n, c in pieces.items():
        I.append(dict(m='city/'+n, p=[float(c[0]), 0.0, float(c[1])], yaw=0.0, s=1.0))
    print('districts (houses, instances, built area, share):', report)
