"""Writes Resources/Data/layout.json (Unity space) and verifies it by ray casts against the assembled colliders."""
import json, math, os, struct, sys, random
import numpy as np
import city_plan as C
from city_plan import G, SEA, PC, LOOP, ROAD, BRIDGES, CANAL, TAKEN, Point, LineString, sbox, unary_union
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = os.path.join(ROOT, 'Unity/Assets/Nexus/Resources'); OUT = os.path.join(RES, 'Data/layout.json')
_c = {}
def load(m):
    """Read a .nxm: (nodes, [(node, V, N, UV, C, I, subs)]) in Unity model space (rotations are ignored, the city kit has none)."""
    if m in _c: return _c[m]
    b = open(os.path.join(RES, 'Models', m+'.nxm'), 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8+n]); o0 = 8+n; W = []; P = []
    for d in h['nodes']:
        p = np.array(d['p'], float)+(P[d['parent']] if d['parent'] >= 0 else 0); P.append(p)
        if d['mesh'] >= 0:
            q = h['meshes'][d['mesh']]; n_ = q['verts']; o = o0+q['offset']; f = lambda k, c: np.frombuffer(b, '<f4', n_*c, o+k*n_).reshape(-1, c); I = np.frombuffer(b, '<u4', q['indices'], o+36*n_).reshape(-1, 3); W.append((d, f(0, 3)+p, f(12, 3), f(24, 2), np.frombuffer(b, np.uint8, n_*4, o+32*n_).reshape(-1, 4), I, q['subs']))
    _c[m] = (h['nodes'], W, P); return _c[m]
def xform(i):
    a = math.radians(i.get('yaw', 0)); s = i.get('s', 1); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])*s, np.array(i['p'], float)
def world(I, vis=False, skip=(), skip_doors=False):
    T = []
    for i in I:
        if any(k in i['m'] for k in skip): continue
        for d, V, _, _, _, F, _ in load(i['m'])[1]:
            if d['name'].startswith('door_') and skip_doors: continue
            if d['name'].startswith('col_') or d['collider'] != 'none': R, p = xform(i); T.append((V@R.T+p)[F])
    return np.concatenate(T).astype(np.float32)
class Ray:
    def __init__(s, T): from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; s.s = rs.EmbreeScene(); s.m = TriangleMesh(s.s, T)
    def cast(s, o, d): o = np.atleast_2d(np.asarray(o, np.float32)); d = np.broadcast_to(np.asarray(d, np.float32), o.shape).copy(); r = np.asarray(s.s.run(o, d, query='DISTANCE')); return np.where(r > 1e6, np.inf, r)
def dens(P, step=6, closed=False):
    P = [np.array(p, float) for p in P]; o = []; P = P+P[:1] if closed else P
    for a, b in zip(P, P[1:]): n = max(1, int(np.linalg.norm(b-a)//step)); o += [a+(b-a)*k/n for k in range(n)]
    return o if closed else o+[P[-1]]
def smooth(P, n=8):   # closed Catmull-Rom
    P = np.array(P, float); k = len(P); o = []
    for i in range(k):
        a, b, c, d = P[i-1], P[i], P[(i+1) % k], P[(i+2) % k]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o
def build():
    from city_streets import CH
    import city_nature as N
    I = []; A = []; L = []; Z = []; W = []; rng = random.Random(7)
    inst = lambda m, x, y, z, yaw=0, s=1: I.append(dict(m='city/'+m, p=[round(x, 3), round(z, 3), round(y, 3)], yaw=round(yaw % 360, 2), s=round(s, 3)))   # plan coordinates in, Unity out
    anc = lambda n, x, y, z=None, yaw=0, hi=None: A.append(dict(name=n, p=[round(x, 3), z, round(y, 3)], yaw=yaw % 360, _hi=hi))
    light = lambda x, y, z, c=(1, .78, .5), r=12, i=3: L.append(dict(p=[round(x, 2), round(z, 2), round(y, 2)], color=list(c), range=r, intensity=i))
    for n, x, y in CH: inst(n, x, y, 0)
    for n in ('quay', 'terrain_wild', 'skyline_far', 'sea'): inst(n, 0, 0, 0)
    inst('bridge_avenue', 0, -88, 0); inst('bridge_side', -150, -88, 0); inst('bridge_side', 150, -88, 0)
    for n, x, y, a in C.B: inst(n, x, y, G, a)
    F, _ = C.furnish()
    for m, x, y, z, a, s in F: inst(m, x, y, z, a, s)
    lamps = [f for f in F if f[0] in ('street_lamp', 'street_lamp_tall')]; lamps.sort(key=lambda f: math.hypot(f[1], f[2]-20))
    for m, x, y, z, a, s in lamps[:150]:
        if m == 'street_lamp': light(x, y, 4.4, r=13)
        else: q = math.radians(a); light(x+math.sin(q)*2.2, y+math.cos(q)*2.2, 8.4, r=18, i=5)
    # monorail: straight 20 m pieces and four 30 m curves, rail top z=11
    zr = 11.0; X, Y0, Y1 = 230, -88, 232
    for i in range(20): inst('rail_track', -190+i*20, Y0, zr, 90); inst('rail_track', -190+i*20, Y1, zr, 90)
    for i in range(13): inst('rail_track', -X, Y0+40+i*20, zr, 0); inst('rail_track', X, Y0+40+i*20, zr, 0)
    inst('rail_curve', -X, Y1-30, zr, 0); inst('rail_curve', X-30, Y1, zr, 90); inst('rail_curve', X, Y0+30, zr, 180); inst('rail_curve', -X+30, Y0, zr, 270)
    for x in (-198, -174, -126, -92, -58, -24, 24, 58, 92, 126, 174, 198): inst('rail_pylon', x, Y0, 1, 90)
    for x in range(-200, 201, 40): inst('rail_pylon', x+(0 if abs(x) > 5 else 20 if 0 else 0), Y1, 1, 90) if abs(x) > 5 else None
    for y in [-46, -27, 1]+list(range(22, 210, 34)): inst('rail_pylon', -X, y, 1, 0); inst('rail_pylon', X, y, 1, 0)
    for sx, sy in ((-1, 0), (1, 0), (-1, 1), (1, 1)): cx, cy = sx*(X-30), (Y1-30 if sy else Y0+30); d = 30*math.sqrt(.5); inst('rail_pylon', cx+sx*d, cy+(d if sy else -d), 1, 45*(1 if sx*(1 if sy else -1) < 0 else -1)) if sy else None
    arc = lambda cx, cy, a0: [(cx+30*math.sin(math.radians(a0+9*k)), cy+30*math.cos(math.radians(a0+9*k))) for k in range(11)]
    tram = arc(-X+30, Y1-30, 270)+arc(X-30, Y1-30, 0)+arc(X-30, Y0+30, 90)+arc(-X+30, Y0+30, 180); W.append(('tram_1', 'tram', True, 3, [(x, y, zr) for x, y in tram]))
    inst('tram_stop', 0, 238.6, G, 180) if 0 else None
    # roofs: billboards, masts, spindle deck garden
    for x, y, z, a in ((31, -164.4+8.5, 0, 0),): pass
    by = {}; [by.setdefault(n, []).append((x, y, a)) for n, x, y, a in C.B]
    def on(n, k, lx, ly, m, z, yaw=0, s=1):
        x, y, a = by[n][k]; q = math.radians(a); wx, wy = x+lx*math.cos(q)+ly*math.sin(q), y-lx*math.sin(q)+ly*math.cos(q)
        if m: inst(m, wx, wy, z, a+yaw, s)
        return wx, wy
    zat = 5.4+6*7.6+1+G; [on('mid_atelier', k, 1, 7.2, 'billboard', zat) for k in range(1, len(by['mid_atelier']), 2)]; [on('mid_corner', k, -9, -10, 'antenna_mast', 5+3.6*7+.7+G) for k in range(0, len(by['mid_corner']), 2)]
    sx, sy, sa = by['tower_spindle'][0]; dk = 160.0
    for k, i in enumerate(I):
        if i['m'] == 'city/tower_spindle': i['p'][1] = 0.0   # the deck must be at exactly 160
    for lx, ly, m, s in ((-15, 6, 'tree_blossom', .8), (-18, -3, 'tree_cypress', .5), (-13.8, -6.5, 'tree_ginkgo', .6), (-18.6, 9.5, 'tree_ginkgo', .55), (15, -5, 'tree_blossom', .8), (18, 4, 'tree_cypress', .5), (14.5, 9.8, 'tree_ginkgo', .6), (18.8, -7, 'tree_ginkgo', .5)): on('tower_spindle', 0, lx, ly, m, dk+.4, rng.uniform(0, 360), s)
    for lx, ly, a in ((-23.4, 0, 90), (23.4, 0, -90), (-17, 16.2, 135), (17, 16.2, -135), (9, -21.5, 0), (-9, -21.8, 0)): on('tower_spindle', 0, lx, ly, 'bench', dk, a)
    for a in (60, 120, 150, 210, 240, 300, 330, 30): lx, ly = 24.3*math.cos(math.radians(a)), 24.3*math.sin(math.radians(a)); x, y = on('tower_spindle', 0, lx, ly, 'bollard', dk, 0, 1); light(x, y, dk+1.2, r=9)
    on('tower_spindle', 0, 6.5, 20, 'holo_terminal', dk, 200); on('tower_spindle', 0, 13, -17, 'cafe_table', dk); on('tower_spindle', 0, 13.8, -16.3, 'parasol', dk); on('tower_spindle', 0, 8.6, -18.6, 'cafe_table', dk, 40)
    for s_ in (-1, 1): x, y = on('tower_spindle', 0, s_*3.6, 26, None, 0); light(x, y, dk+1.5, (.4, 1, .9), 8, 2)
    x, y = on('tower_spindle', 0, 0, 35, None, 0); anc('start_roof', x, y, None, 180, 162)
    # interiors
    gx, gy, ga = by['garage_workshop'][0]; g = lambda lx, ly: on('garage_workshop', 0, lx, ly, None, 0); gz = G+.04
    on('garage_workshop', 0, -8.6, -5.0, 'workbench', gz, 0); on('garage_workshop', 0, 6.2, -8.6, 'shop_counter', gz, 0) if 0 else None
    for n, lx, ly, a in (('garage_inside', 5, 0, 0), ('garage_door', 6.5, 12.5, 0), ('workbench', -8.6, -3.6, 180), ('car_spawn', 6.5, 1, 0), ('kart_spawn', -7, 19.0, 90), ('tank_spawn', -17, 19.0, 90), ('mech_spawn', 14, 13.8, 0)): x, y = g(lx, ly); anc(n, x, y, None, ga+a, 2.3)
    for lx in (-11, -4, 3, 10):
        for ly in (-1, 5): x, y = g(lx, ly); light(x, y, 5.0, (1, .84, .62), 11, 4)
    a_ = lambda lx, ly: on('arcade_hall', 0, lx, ly, None, 0); ax, ay, aa = by['arcade_hall'][0]; az = G+.05; cabs = []
    for s_ in (-1, 1):
        for k in range(6): cabs.append((s_*7.6+s_*-0 if 0 else s_*8.6, -3+k*1.7, 90 if s_ < 0 else -90)); cabs.append((s_*9.6, -3+k*1.7, -90 if s_ < 0 else 90))
    slots = {2: 1, 6: 2, 14: 3}   # these three places stay empty, the game puts live cabinets there
    for k, (lx, ly, a) in enumerate(cabs):
        if k in slots: x, y = a_(lx, ly); anc(f'arcade_cab_{slots[k]}', x, y, None, aa+a, 2)
        else: on('arcade_hall', 0, lx, ly, 'arcade_cabinet', az, a)
    [on('arcade_hall', 0, -13.0+0*k, 3.0+k*1.0, 'arcade_cabinet', az, 90) for k in range(6)]; [on('arcade_hall', 0, 13.0, 4.5+k*1.0, 'arcade_cabinet', az, -90) for k in range(5)]; on('arcade_hall', 0, 5.0, 9.6, 'vending_machine', az, 180); on('arcade_hall', 0, -5.0, 9.6, 'vending_machine', az, 180)
    x, y = a_(0, 13.5); anc('arcade_door', x, y, None, aa+180, 2)
    for lx in (-10.2, 10.2):
        for ly in (-5, 1, 7): x, y = a_(lx, ly); light(x, y, 5.4, (1, .62, .42) if ly == 1 else (.45, .95, .9), 10, 4)
    x, y = a_(0, 4.5); light(x, y, 6.5, (1, .8, .55), 13, 4); x, y = a_(0, 13); light(x, y, 4.4, (1, .7, .4), 10, 5)
    m_ = lambda lx, ly: on('market_hall', 0, lx, ly, None, 0); mz = G+.05; on('market_hall', 0, 4, -8.6, 'shop_counter', mz, 0); x, y = m_(4, -5.8); anc('shop_counter', x, y, None, 180, 2)
    for lx in (-16, -8, 8, 16, 0): x, y = m_(lx, 0); light(x, y, 6, (1, .82, .58), 14, 4)
    [on('market_hall', 0, lx, ly, m, mz, a) for lx, ly, m, a in ((-3.8, 4.5, 'cafe_table', 0), (3.6, 5, 'cafe_table', 50), (-19.8, 0.1, 'bench', 90) if 0 else (0.2, 7.5, 'cafe_table', 90), (-21.5, 3, 'planter_round', 0), (21.5, 3, 'planter_round', 0), (21.5, -3, 'planter_round', 0), (-21.5, -3, 'planter_round', 0))]
    # portals and showroom
    inst('portal_gate', -30, 72, G, 150); inst('portal_gate', 30, 72, G, 210); q = math.radians(150); anc('voxel_portal', -30+math.sin(q)*4, 72+math.cos(q)*4, None, 330, 2); q = math.radians(210); anc('showroom_portal', 30+math.sin(q)*4, 72+math.cos(q)*4, None, 30, 2)
    light(-30, 70, 4, (.4, 1, .9), 14, 5); light(30, 70, 4, (.4, 1, .9), 14, 5)
    inst('showroom_stage', 2000, 0, 0); anc('showroom_origin', 2000, 9.5, None, 180, 2); [light(2000+9*math.cos(a), 9*math.sin(a), 5.5, (1, .9, .76), 14, 5) for a in [i*math.pi/4 for i in range(8)]]; light(2000, 0, 8, (1, .95, .88), 16, 8)
    A.append(dict(name='voxel_origin', p=[-2000, 0, 0], yaw=0, _free=1))
    # play anchors
    anc('plaza_center', *PC, None, 180, 3); anc('boss_spawn', 0, 62, None, 180, 3)
    for k, (x, y) in enumerate(((0, 40), (0, -4), (0, -42), (0, -88), (0, -128), (0, -186))): anc(f'boss_node_{k+1}', x, y, None, 180, 3)
    anc('npc_mission', 9, 88, None, 200, 3); anc('race_start', -150, 14, None, 0, 3); anc('pet_spawn', 14, 80, None, 200, 3); anc('wild_start', 0, 247, None, 0, 6)
    x, y = on('mid_terrace', 0, 0, 0, None, 0); pt = [b for b in C.B if b[0] == 'mid_corner' and abs(b[1]-33) < 3][0]; anc('parkour_start', pt[1]-8, pt[2]-11.0, None, 180, 60)
    A.append(dict(name='parkour_dir', p=[60, 42, -88], yaw=90, _free=1))
    anc('wild_camp', N.CAMP[0], N.CAMP[1]-5, None, 0, 12); anc('ruin_ring', *N.RING, None, 200, 9.5)
    sec = [on('mid_atelier', 0, 6, 6.2, None, 0)+(80,), (6, -79.3, -1.6), (N.FALL[0], N.FALL[1]+2.5, 9), on('tower_lantern', 0, 0, 13.6, None, 0)+(50,), on('tower_gate', 0, 0, 0, None, 0)+(43,), on('market_hall', 0, 20, 0, None, 0)+(30,)]
    for k, (x, y, h) in enumerate(sec): anc(f'secret_{k+1}', x, y, None, 0, h)
    cr = [(-52, 10), (52, 14), (-52, 82), (52, 80), (-12, -31), (13, -60), (-13, -108), (12.5, -150), (-34, -106), (72, -103), (-100, -75), (112, -74.6), (28, -205+-10), (-26, -214), (100, -240.5), (-160, 8), (163, -58), (-222, 100), (222, 62), (-20, 214)]
    for k, (x, y) in enumerate(cr): anc(f'crate_{k+1}', x, y, None, rng.uniform(0, 90), 3)
    # invaders sit on facades and roofs around the plaza and the avenue
    zg = on('tower_gate', 0, 0, 0, None, 0)
    inv = [(on('tower_arbor', 0, 0, 6.5, None, 0), 130), (on('tower_lantern', 0, 0, 13.4, None, 0), 60), (on('mid_corner', 1, -8, 6, None, 0), 60), (on('tower_ziggurat', 0, 15.6, 12, None, 0), 90), (on('mid_terrace', 1, -4, -6.4, None, 0), 60), (on('arcade_hall', 0, 10, 5, None, 0), 25)]
    for k, ((x, y), h) in enumerate(inv): anc(f'invader_{k+1}', x, y, None, 0, h)
    # wild scatter
    H = lambda x, y: float(N.height([x], [y])[0]); inst('ruin_ring', *N.RING, 7.2, 200); inst('camp', N.CAMP[0], N.CAMP[1], 2.62, 180)
    P1, P2 = LineString(N.PATH), LineString(N.PATH2); St = LineString([(a, b) for a, b in N.STREAM]); clear = lambda P, r: P.distance(P1) > r and P.distance(P2) > r and P.distance(St) > r+7 and P.distance(Point(N.RING)) > 19+r and P.distance(Point(N.CAMP)) > 11+r
    r = random.Random(11); us = []
    def scat(ms, n, box, rad_, slope, s, sink=.05, wall=False):
        k = t = 0
        while k < n and t < n*60:
            t += 1; x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3]); h = H(x, y); sl = max(abs(H(x+1, y)-h), abs(H(x, y+1)-h)); 
            if h < .6 or not slope[0] <= sl <= slope[1] or not clear(Point(x, y), rad_) or any((x-a)**2+(y-b)**2 < (rad_+c)**2 for a, b, c in us): continue
            m = ms[r.randrange(len(ms))]; inst(m, x, y, h-sink, r.uniform(0, 360), r.uniform(*s)); us.append((x, y, rad_)); k += 1
    core = (-108, 254, 118, 452); scat(['cliff_a', 'cliff_b'], 9, (-115, 270, 125, 460), 7, (.55, 2.2), (.7, 1.1), 2.5); inst('cliff_arch', 78, 352, H(78, 352)-.6, 60, 1.15); us.append((78, 352, 10)); scat(['tree_plane', 'tree_blossom', 'tree_plane', 'tree_ginkgo'], 70, core, 2.4, (0, .35), (.75, 1.15)); scat(['tree_cypress', 'tree_plane', 'tree_plane', 'tree_ginkgo'], 150, (-240, 262, 240, 560), 3, (0, .5), (.8, 1.3))
    scat(['rock_a', 'rock_b', 'rock_c', 'rock_d'], 46, core, 1.8, (0, .6), (.7, 1.5), .25); scat(['bush'], 46, core, 1.2, (0, .5), (.8, 1.3)); scat(['grass_patch'], 330, core, .9, (0, .5), (.8, 1.35), .04); scat(['grass_tuft'], 160, core, .4, (0, .6), (.9, 1.5), .02)
    fx, fy = N.FALL; ft = N.fall_top()
    for x, y, z, m, a, s in ((fx-8.4, fy+1, 4.6, 'cliff_b', 20, .98), (fx+8.6, fy+1.0, 4.6, 'cliff_b', 200, .98), (fx, fy+2.6, 11.7, 'cliff_a', 0, 1.05), (fx, fy+12, 10.2, 'cliff_a', 180, 1.15), (fx-9, fy-9.5, 4.2, 'rock_d', 40, 1), (fx+9.5, fy-10, 4.4, 'rock_b', 80, 1.1), (fx+4.8, fy-13, 4.0, 'rock_a', 10, 1.2)): inst(m, x, y, z, a, s)
    light(N.CAMP[0], N.CAMP[1]+2, 3.8, (1, .55, .25), 12, 5); light(N.RING[0], N.RING[1], 11, (.4, 1, .9), 18, 4); light(fx, fy+2, 8.5, (.4, 1, .9), 9, 4)
    # ---- paths
    lp = [(x, y, .03) for x, y in LOOP]; W.append(('race_loop', 'race', True, 14, [(p[0], p[1], .03) for p in dens(LOOP, 14, True)]))
    def lane(rect, off, r_=7):
        x0, y0, x1, y1 = rect; return C.fillet([(x0+off, y0+off), (x0+off, y1-off), (x1-off, y1-off), (x1-off, y0+off)], r_, 5)   # clockwise, right-hand traffic keeps the block on its right
    g = C.Polygon(LOOP).buffer(-3.6, 12); T = [list(C.shapely.geometry.polygon.orient(g, -1).exterior.coords)[:-1], lane((-75, -20, 75, 110), 2.4), lane((75, 110, 150, 196), 0, 10), lane((0, -200, 75, -140), 0, 7)]
    T[2] = [p for p in C.fillet([(77.2, 112.4), (77.2, 192.4), (146.4, 192.4), (146.4, 112.4)], [7, 7, 34.4, 7], 6)]; T[3] = C.fillet([(4, -196.4), (4, -142), (72.7, -142), (72.7, -196.4)], 7, 5)
    for k, t in enumerate(T): W.append((f'traffic_{k+1}', 'traffic', True, 3.2, [(p[0], p[1], .03) for p in dens(t, 15, True)]))
    wk = [[(-54, -9.5), (54, -9.5), (54, 88), (-54, 88)], [(-81.3, -12.9), (-81.3, 102.8), (-136, 102.8) if 0 else (-81.3, 60)], ]
    wk = [([(-53.5, -9.6), (53.5, -9.6), (53.5, 86.5), (-53.5, 86.5)], True), ([(-20, -24), (-12.6, -34), (-12.6, -76), (-12.6, -100), (-12.6, -134)], False), ([(12.6, -34), (12.6, -76), (12.6, -100), (12.6, -134)], False), ([(20, -77.2+2.4), (60, -74.2), (100, -74.2), (135, -74.2)], False), ([(-20, -101.6), (-60, -101.6), (-100, -101.6), (-135, -101.6)], False), ([(-200, -240.5), (-90, -240.5), (-20, -242.0), (30, -242), (200, -242.0)], False), ([(240.2, -60), (240.2, 40), (240.2, 140), (240.2, 215)], False), ([(-34, 116.8), (-34, 121.6), (34, 121.6), (34, 116.8)], True)]
    for k, (p, c) in enumerate(wk): W.append((f'walk_{k+1}', 'walk', c, 1.6, [(q[0], q[1], None) for q in dens(p, 10, c)]))
    fly = [[(0, 60, 95), (60, 15, 88), (62, -60, 80), (20, -120, 72), (-60, -110, 78), (-150, -90, 90), (-150, 0, 104), (-70, 40, 100)], [(150, 60, 112), (152, 175, 120), (60, 205, 126), (-60, 205, 120), (-152, 190, 112), (-150, 122, 102), (-62, 108, 92), (62, 108, 100)], [(155, -60, 72), (232, -90, 64), (236, -215, 70), (120, -262, 80), (0, -240, 86), (-130, -262, 90), (-232, -230, 96), (-232, -90, 100), (-140, -80, 96), (0, -88, 84)]]
    for k, p in enumerate(fly): W.append((f'fly_{k+1}', 'flyer', True, 8, [tuple(q) for q in smooth(p, 6)]))
    for n, c, s in (('plaza', (0, 45, 10), (136, 116, 20)), ('avenue', (0, -110, 8), (34, 180, 16)), ('spindle_deck', (0, 150, 166), (54, 78, 12)), ('garage', (gx, gy, 4), (21, 31, 8)), ('arcade', (ax, ay, 5), (23, 29, 10)), ('market', (66, -226, 6), (49, 25, 12)), ('quay', (0, -228, 8), (430, 36, 16)), ('canal', (0, -88, 0), (500, 20, 10)), ('city', (0, 0, 110), (500, 500, 240)), ('wild', (0, 350, 25), (270, 215, 60)), ('camp', (*N.CAMP, 5), (28, 26, 8)), ('ruin_ring', (*N.RING, 14), (46, 46, 20)), ('waterfall', (fx, fy-4, 12), (26, 26, 24)), ('showroom', (2000, 0, 6), (34, 34, 14)), ('voxel', (-2000, 0, 32), (128, 128, 64))): Z.append(dict(name=n, c=[c[0], c[2], c[1]], size=[s[0], s[2], s[1]]))
    import city_layout2; city_layout2.extend(I, A, W, L, Z, inst, anc, light, dens, smooth)
    return I, A, W, L, Z
SPOTS = []
def seat(I):
    """Puts trees and rocks of the wild regions onto the exported terrain, whose cells are coarser than the height function."""
    G_ = Ray(world([i for i in I if i['m'].split('/')[1].startswith(('terrain', 'gorge_')) and 'falls' not in i['m'] and 'shrine' not in i['m']])); n = 0
    for i in I:
        m = i['m'].split('/')[1]
        if not m.startswith(('tree_', 'rock_', 'bush', 'grass_', 'cairn')) or i['p'][2] < 235 or abs(i['p'][0]) > 700: continue
        x, y, z = i['p']; d = float(G_.cast((x, y+6, z), (0, -1, 0))[0])-2; s = i.get('s', 1) or 1; sink = .12 if m.startswith('tree') else .25*s if m.startswith('rock') else .06
        if np.isfinite(d) and .05 < abs(4-d) < 5.9 and abs(4-d-sink) > .12: i['p'][1] = round(y+4-d-sink, 3); n += 1
    print('seated on the terrain:', n)
def verify(I, A, W):
    bad = 0; nofol = ('grass', 'hedge', 'bush', 'city/sea', 'skyline', 'uc_'); T = world(I, skip=nofol); R = Ray(T); print('collider triangles', len(T))
    for a in A:
        if a.pop('_free', 0): a.pop('_hi', 0); continue
        hi = a.pop('_hi') or 3; o = np.array([a['p'][0], hi, a['p'][2]]); d = float(R.cast(o, (0, -1, 0))[0])
        if not np.isfinite(d) or d > hi+4 and hi < 20: print('  ! no ground under', a['name'], a['p'], d); bad += 1; a['p'][1] = 0; continue
        a['p'][1] = round(hi-d, 3); q = np.array([a['p'][0], a['p'][1]+1.0, a['p'][2]]); D = np.array([(math.cos(t), 0, math.sin(t)) for t in np.linspace(0, 2*math.pi, 12, endpoint=False)]); near = R.cast(np.repeat(q[None], 12, 0), D).min(); up = float(R.cast(q, (0, 1, 0))[0])
        if near < (.35 if 'crate' not in a['name'] else .3) or up < .9: print('  ! tight', a['name'], a['p'], 'side', round(float(near), 2), 'up', round(up, 2)); bad += 1
    import city_life; W += city_life.clear_walks(R); SPOTS.extend(city_life.spots(I, W, R)); print(len(SPOTS), 'spots')
    city_life.roofs(I, R, lambda m, x, y, z, yaw: I.append(dict(m='city/'+m, p=[round(float(x), 3), round(float(z), 3), round(float(y), 3)], yaw=round(yaw % 360, 2), s=1)))
    out = []
    for n, kind, closed, width, P in W:
        Q = []
        for p in P:
            y = p[2]
            if y is None: d = float(R.cast((p[0], 2.5, p[1]), (0, -1, 0))[0]); y = 2.5-d if np.isfinite(d) else 0; width != .35 and (y > .9 or y < -.5) and print('  ! walk height', n, p, round(y, 2)); bad += width != .35 and (y > .9 or y < -.5)
            Q.append((p[0], y, p[1]))
        S = np.array(dens(Q, 1.5, closed)); nx_ = np.roll(S, -1, 0) if closed else np.vstack([S[1:], S[-1:]+(S[-1]-S[-2])]); t = nx_-S; ln = np.linalg.norm(t, axis=1); t = t/np.maximum(ln, 1e-6)[:, None]; sd = np.stack([t[:, 2], 0*ln, -t[:, 0]], 1); sd /= np.maximum(np.linalg.norm(sd, axis=1), 1e-6)[:, None]
        w = {'road': 4.2, 'race': 6.6, 'traffic': 1.3, 'walk': .35, 'flyer': 5, 'boat': 4, 'tram': 1.6}[kind]; lift = {'road': .8, 'race': .8, 'traffic': .8, 'walk': 1.0, 'flyer': 0, 'boat': 1.5, 'tram': 1.5}[kind]; o = S+[0, lift, 0]; hit = np.zeros(len(S), bool)
        for D in ((t,) if kind != 'x' else ()): hit |= R.cast(o, D) < np.maximum(ln, .1)
        for s in (-1, 1): hit |= R.cast(o, sd*s) < w
        if kind == 'flyer': hit |= (R.cast(o, (0, -1, 0)) < 5) | (R.cast(o, (0, 1, 0)) < 5)
        if hit.sum() > (1 if width == .35 else 0): print('  ! path', n, 'blocked at', [tuple(np.round(p, 1)) for p in S[hit][:4]], int(hit.sum())); bad += 1
        length = ln[:-1].sum()+(ln[-1] if closed else 0); print(f'  {n}: {length:.0f} m, {len(Q)} pts'); out.append(dict(name=n, kind=kind, closed=closed, width=width, pts=[round(float(v), 3) for p in Q for v in p]))
    return out, bad, R
if __name__ == '__main__':
    I, A, W, L, Z = build(); seat(I); miss = sorted({i['m'] for i in I if not os.path.exists(os.path.join(RES, 'Models', i['m']+'.nxm'))})
    if miss: print('missing models', miss); I2 = [i for i in I if i['m'] not in miss]
    else: I2 = I
    P, bad, _ = verify(I2, A, W); ground = sum(1 for _ in ()); json.dump(dict(instances=I, anchors=A, paths=P, lights=L, zones=Z, spots=SPOTS), open(OUT, 'w'), separators=(',', ':')); print(len(I), 'instances', len(A), 'anchors', len(P), 'paths', len(L), 'lights;', bad, 'problems;', os.path.getsize(OUT)//1024, 'KiB')
