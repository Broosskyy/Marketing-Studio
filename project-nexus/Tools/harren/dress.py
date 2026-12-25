"""Everything small in Harrenmark: market, streets, castle yard, farms, camps, moor, forest floor. Called by layout.py."""
from plan import *
import bridge
def all_(L):
    rng = np.random.default_rng(8); I = L.inst; light = L.light; WARM = (1, .66, .34)
    def at(n, o, yaw, x, z, a=0, s=1, k=2, v=None, y=None, dy=0): q = put(o, yaw, x, z); I(n, q[0], q[1], yaw+a, s, y, v, k, dy); return q
    def glow(q, y, r=10, p=2.4, c=WARM): light(q[0], y, q[1], r, p, c)
    mk = lambda n, x, z, a=0, s=1, k=2, v=None, y=None, dy=0: at(n, MO, MYAW, x, z, a, s, k, v, y, dy)
    AW = [None, 'harren_cloth_red>harren_cloth_blue', 'harren_cloth_red>harren_cloth_gold', 'harren_cloth_red>harren_cloth_green']
    # ---- market
    for x, z, a, t, c in ((-6.3, 7.6, 78, 0, 0), (-6.6, 12.2, 92, 2, 1), (-6.2, 19.0, 104, 1, 2), (6.6, 6.8, 282, 3, 3), (6.9, 11.4, 268, 0, 2), (6.5, 16.4, 262, 1, 0), (5.6, 24.6, 236, 2, 3), (-6.4, 25.6, 112, 3, 1)): q = mk(f'stall_{t}', x, z, a, 1, 2, AW[c]); L.SPOTS.append(dict(k=1, p=[round(float(v), 2) for v in (put(q, MYAW+a, 0, -.75)[0], L.Y(*q), put(q, MYAW+a, 0, -.75)[1])], yaw=round((MYAW+a) % 360, 1))); glow(q, L.Y(*q)+2.0, 6, 1.8)
    q = M(1.2, 17.4); I('well', q[0], q[1], MYAW+20, 1, None, None, 1); q = M(-1.0, 25.); I('planter', q[0], q[1], 0, 1, None, None, 1); I('tree_linden', q[0], q[1], 40, .82, None, None, 1, .35)
    for x, z, a in ((-4.2, 3.6, 0), (4.4, 9.2, 180), (-4.2, 15.6, 0), (4.3, 20.6, 180), (-3.4, 30., 0), (4.6, -2.4, 180)): q = mk('lamppost', x, z, a); q = put(MO, MYAW, x+(.5 if a == 0 else -.5), z); glow(q, L.Y(*q)+2.6, 13, 3.0)
    base = L.Y(*M(0, 12))
    for (x0, y0, z0), (x1, y1, z1), n in (((-8.2, 6.4, 3.5), (8.3, 6.6, 5.6), 17), ((8.3, 6.4, 8.6), (-8.2, 6.5, 11.6), 17), ((-8.2, 6.3, 16.4), (8.3, 6.5, 15.2), 17), ((8.3, 6.5, 21.2), (-8.4, 6.3, 23.4), 17), ((-8.0, 6.3, 29), (8.0, 6.4, 27), 17)):
        a, b = M(x0, z0), M(x1, z1); d = b-a; l = np.hypot(*d); I(f'string_{n}', a[0], a[1], math.degrees(math.atan2(-d[1], d[0])), l/n, base+y0-.4, None, 2); [glow(a+d*t, base+5.0, 9, 1.5) for t in (.25, .75)]
    for n, x, z, a in (('cart_0', -5.9, 3.4, 20), ('goods', 6.0, 3.2, -14), ('sacks', 6.9, 9.0, 40), ('bench', 1.6, 24.4, 90), ('bench', -1.0, 27.9, 0), ('goods', -7.0, 22.3, 80), ('sacks', -7.0, 9.9, 12), ('cart_1', 7.3, 20.6, 170), ('bench', 3.8, 17.6, 270)): mk(n, x, z, a)
    for (x, z, a) in ((1.6, 24.4, 90), (3.8, 17.6, 270)): q = M(x, z); L.SPOTS.append(dict(k=0, p=[round(float(q[0]), 2), round(L.Y(*q)+.02, 2), round(float(q[1]), 2)], yaw=round((MYAW+a) % 360, 1)))
    for x, z, a in ((-2.4, 9.6, 60), (2.6, 13.6, 200), (-1.8, 20.4, 120)):
        for s in (-.55, .55): q = put(M(x, z), MYAW+a, 0, s); L.SPOTS.append(dict(k=2, p=[round(float(q[0]), 2), round(L.Y(*q), 2), round(float(q[1]), 2)], yaw=round((MYAW+a+(180 if s > 0 else 0)) % 360, 1)))
    x, z, yaw, w, d = L.BIG['tavern']; T_ = lambda a, b: put((x, z), yaw, a, b)
    for lx in (-3.6, 3.7): q = T_(lx, d/2+1.7); I('tables', q[0], q[1], yaw+90*(0), 1, None, None, 2)
    ty = L.Y(*T_(0, d/2+.5))+.1; [glow(T_(a, .8), ty+2.2, 7.5, 2.4) for a in (-2.4, 2.4)]; glow(T_(w/2-1.4, .9), ty+.9, 5, 2.6, (1, .5, .2))
    x, z, yaw, w, d = L.BIG['church']; C_ = lambda a, b: put((x, z), yaw, a, b); cy = L.Y(*C_(0, d/2+.5))+.1; [glow(C_(0, b), cy+4.4, 9, 2.6) for b in (-4.5, 0, 4.5)]; glow(C_(0, -9), cy+2.6, 6, 2.2); glow(C_(0, 14.6), cy+3.2, 8, 2.)
    for a, b, t in ((7.8, 6, 'tree_linden'), (-8.4, -3, 'tree_oak_b'), (7.6, -8, 'tree_birch_a')): q = C_(a, b); I(t, q[0], q[1], a*40, .8, None, None, 1, -.1)
    for k in range(9): q = C_(-7.2-1.5*(k % 2), -11+k*2.0); I('rock_c', q[0], q[1], yaw+4*k, .5, None, None, 3, -.05)
    x, z, yaw, w, d = L.BIG['smithy']; q = put((x, z), yaw, 4.9, -2.4); sy = L.Y(*put((x, z), yaw, 0, d/2+.5))+.1; glow(q, sy+1.6, 8, 3.4, (1, .46, .16)); q = put((x, z), yaw, 3.2, 3.2); glow(q, sy+2.5, 7, 1.8); at('cart_1', (x, z), yaw, 8., 2.2, 15); at('woodpile', (x, z), yaw, 4.6, -5.2, 180)
    # ---- houses: lamps, banners, barrels, wood, gardens
    occ = list(L.PLACED)
    from shapely.geometry import Point
    from shapely.ops import unary_union
    town = unary_union([p.buffer(.05) for p in occ]); street = unary_union(list(L.STREET.values()))
    for k, (n, x, y, z, yaw, w, d, ww, dd) in enumerate(L.HOUSES):
        if n in L.BIG: continue
        P = lambda a, b: put((x, z), yaw, a, b); fr = d/2+.02; r = rng.random(6); kd = int(n[-2:]); fl = L.houses.TYPES[kd]['floors']
        if r[0] < .5: s = 1 if r[1] < .5 else -1; q = P(s*(w/2-.42), fr); I('bracket', q[0], q[1], yaw, 1, y+2.35, None, 2); q = P(s*(w/2-.42), fr+.7); glow(q, y+2.1, 9, 2.0)
        if r[2] < .30 and fl > 1: j = L.houses.TYPES[kd].get('jet', .35); s = -1 if r[1] < .5 else 1; q = P(s*(w/2-.1), d/2+j+.02); I('banner_wall', q[0], q[1], yaw, .8, y+2.6*1.08+2.35, AW[int(rng.integers(4))], 2)
        for t in range(3):   # things along the front and the sides
            th = ('goods', 'sacks', 'bench', 'woodpile', 'rock_c', 'goods')[int(rng.integers(6))]; side = rng.random()
            if side < .5: a, b, tr = (rng.choice([-1, 1])*(w/2-1.0), d/2+.62, 0)
            else: a, b, tr = (rng.choice([-1, 1])*(ww/2+.65), rng.uniform(-d/4, d/4), 90)
            if th == 'rock_c': th = 'sacks'
            q = P(a, b); c = Point(*q).buffer(.75)
            if c.intersects(street) or c.intersects(unary_union([o for o in occ if o.distance(Point(*q)) < 3 and not o.contains(Point(x, z))] or [Point(9e5, 9e5)])): continue
            I(th, q[0], q[1], yaw+tr, 1, None, None, 3); occ.append(c)
        for a, b in ((-1.8, -dd/2-2.2), (1.8, -dd/2-2.2)):
            q = P(a, b); c = Point(*q).buffer(1.8)
            if c.intersects(street) or any(c.intersects(o) for o in occ) or RIVER.near(np.array([q[0]]), np.array([q[1]]))[0][0] < 26: continue
            occ.append(c)
            if rng.random() < .55: I('garden', q[0], q[1], yaw, 1, None, None, 3); [I('wattle', *(P(a+u, b+v)), yaw+t, 1, None, None, 3, -.05) for u, v, t in ((-1, -1.35, 0), (1, -1.35, 0), (-1.95, -.3, 90), (1.95, -.3, 90))]
            else: I(rng.choice(['tree_apple', 'tree_birch_b', 'tree_linden']), q[0], q[1], k*50, rng.uniform(.6, .85), None, None, 1, -.1)
    # laundry over narrow lanes between neighbours
    # ---- bridge
    for s in (-1, 1):
        for k in range(4): zz = bridge.CZ[k]+(bridge.SP+bridge.PI_)/2; q = BRIDGE+rot(BYAW) @ np.array([s*(bridge.W/2-.18), zz]); light(q[0], float(bridge.DECK(zz))+2.8, q[1], 13, 2.6, WARM)
    # ---- castle
    cs = lambda n, x, z, a=0, k=2, v=None, s=1, dy=0: at(n, CH, CASTLE_YAW, x, z, a, s, k, v, CASTLE_Y+dy)
    for n, x, z, a in (('castle_wall', 0, 0, 0), ('castle_tower', -9, 2, 130), ('castle_hall', 17.2, 11.1, 238.5), ('castle_knights', -10.6, 18.5, 152.3), ('castle_stable', -20.6, -10.4, 119), ('castle_keep', 8.1, 31.6, 12.8)): cs(n, x, z, a, 0)
    cs('well', 2, 6, 10, 1); cs('tree_linden', 6.5, 17.5, 0, 1, None, .75, -.1)
    for n, x, z, a in (('target', 24, -4, 250), ('target', 23, -7, 250), ('cart_0', -14, -13.5, 70), ('goods', -3.5, -16, 200), ('goods', 8, 10.5, 60), ('sacks', 22, 1, 30), ('woodpile', -21.5, 8.5, 100), ('bench', 1.5, 13, 0), ('haystack', -23.5, .5, 0), ('lamppost', -1.5, -10, 0), ('lamppost', 9.5, -6, 180), ('lamppost', 5, 3, 90), ('lamppost', -5, 11, 200), ('garden', -1, 21, 0)): cs(n, x, z, a)
    for x, z in ((-1, -10), (9, -6), (5, 2.5), (-5.2, 11)): glow(put(CH, CASTLE_YAW, x, z), CASTLE_Y+2.6, 14, 3.0)
    for s in (-1, 1): glow(put(CH, CASTLE_YAW, 5+s*2.3, -31), CASTLE_Y+3.6, 12, 2.8)
    H = put(CH, CASTLE_YAW, 17.2, 11.1); [glow(put(H, CASTLE_YAW+238.5, a, .4), CASTLE_Y+2.9, 9, 2.6) for a in (-4.6, 0, 4.6)]; glow(put(H, CASTLE_YAW+238.5, -7.6, -1), CASTLE_Y+1.2, 6, 2.6, (1, .5, .2)); tw = put(CH, CASTLE_YAW, -9, 2); [glow(tw, CASTLE_Y+y, 7, 2.0) for y in (3, 8, 13, 18, 23)]; glow(tw, CASTLE_Y+30.4, 11, 2.6)
    # ---- stones of the oaths
    I('oathstone', 17, -9, 250, 1, None, None, 1); b = L.BIG['church']; q = put((b[0], b[1]), b[2], -12.5, -1.); I('oathstone', q[0], q[1], 0, 1, None, None, 1); q = put(CH, CASTLE_YAW, 17, -9); I('oathstone', q[0], q[1], 300, 1, CASTLE_Y, None, 1)
    # ---- post station on the hill
    I('station', 14.2, -24, 270, 1, None, None, 1); sy = L.Y(10, -24)+.1; glow((13.4, -24.4), sy+2.3, 7, 2.4); glow((9.3, -22.4), sy+2.4, 9, 2.2); glow((14.4, -20.6), sy+.9, 5, 2.4, (1, .5, .2))
    for n, x, z, a, k in (('signpost', 3.4, -13, 20, 2), ('cart_1', 7.4, -33.5, 60, 2), ('woodpile', 14.5, -30.6, 180, 2), ('goods', 9.2, -28.2, 260, 2), ('gatepost', -4.2, -13.5, 0, 2), ('gatepost', 3.9, -10.5, 0, 2), ('rock_b', -15, -20, 40, 1), ('rock_a', -13, -33, 100, 1), ('bench', -9, -11.5, 200, 2), ('lamppost', 4.6, -20, 180, 2), ('rocks', -11, -26, 0, 3)): I(n, x, z, a, 1, None, None, k, -.05)
    glow((4.1, -20), sy+2.6, 13, 3); I('tree_oak_a', -14.5, -12, 60, 1.15, None, None, 1, -.2)
    for x0, z0, x1, z1 in ((-8, -6.5, -26, -14), (22, -36, 16, -46), (-26, -14, -27, -34)):
        n = int(math.hypot(x1-x0, z1-z0)/2.4); a = math.degrees(math.atan2(-(z1-z0), x1-x0)); [I('fence', x0+(x1-x0)*(j+.5)/n, z0+(z1-z0)*(j+.5)/n, a, 1, None, None, 3) for j in range(n)]
    # ---- fences beside the roads through the fields, on one side or the other
    for name, off, a, b in (('road_hill', 3.3, 120, 215), ('road_hill', -3.1, 200, 285), ('road_fields', 3.0, 20, 120), ('road_ferry', -2.9, 20, 110), ('road_castle', 4.6, 10, 60), ('road_far', 3.4, 20, 150), ('road_forest', 3.0, 5, 50)):
        l = ROADS[name]['line']; s = a
        while s < min(b, l.L-3):
            p, t = l.at(s), l.dir(s); n = np.array([t[1], -t[0]]); q = p+n*off
            if (s % 37) > 6: I('fence', q[0], q[1], math.degrees(math.atan2(-t[1], t[0])), 1, None, None, 3)
            s += 2.4
    # ---- farms and windmills
    for cx, cz, a in ((-128, 178, 40), (212, 230, 170)):
        P = lambda x, z: put((cx, cz), a, x, z)
        for n, x, z, t, k, s in (('farm_0', -7.5, -4, 0, 1, 1), ('farm_1', 6.5, -5.5, 0, 1, 1), ('haystack', 0, -9, 0, 2, 1), ('haystack', 3.2, -11, 0, 2, .85), ('cart_0', 1.5, 1.5, 200, 2, 1), ('woodpile', 13.4, -5, 90, 3, 1), ('garden', -7, 8, 0, 3, 1), ('garden', -3.5, 8, 0, 3, 1), ('well', 6, 5, 0, 2, .9), ('tree_apple', 11, 4, 0, 1, 1.1), ('tree_apple', 13, 9, 90, 1, 1), ('tree_oak_c', -14, 4, 20, 1, .9), ('goods', 6.5, -.9, 0, 3, 1)): q = P(x, z); I(n, q[0], q[1], a+t, s, None, None, k, -.04)
        for j in range(7): q = P(-9+2.4*j, 11); I('fence', q[0], q[1], a, 1, None, None, 3)
        q = P(0, 1); light(q[0], L.Y(*q)+2.6, q[1], 9, 1.6, WARM)
    for x, z, a in ((-250, 330, 150), (300, 470, 200), (-62, 128, 200)): I('windmill', x, z, a, 1.1, None, None, 1, -.1)
    for k in range(400):   # sheaves and hay on the bare fields
        x, z = rng.uniform(-300, 330), rng.uniform(50, 330); c, e = crop(np.array([x]), np.array([z]))
        if c[0] == 2 and e[0] > 4: I('sheaves' if k % 5 else 'haystack', x, z, k*31, rng.uniform(.8, 1.05), None, None, 2, -.03)
    for x, z in ((104, 118), (-70, 210), (150, 172)): I('scarecrow', x, z, 30+x, 1.05, None, None, 2)
    # ---- mill
    q = lambda x, z: put(MILL, MILLYAW, x, z); I('mill', MILL[0], MILL[1], MILLYAW, 1, None, None, 1); my = L.Y(*MILL)+.1; glow(q(-.9, .4), my+2.3, 7, 2.4); glow(q(0, 5.4), my+2.6, 9, 2)
    for n, x, z, a in (('cart_1', 6.8, 3.5, 30), ('sacks', 2.9, 5.6, 0), ('sacks', -3.4, 5.5, 60), ('goods', -6.2, 1, 90), ('lamppost', 3.8, 9.2, 180), ('bench', -2.7, 5.3, 0), ('woodpile', 7.0, -1.5, 90)): p = q(x, z); I(n, p[0], p[1], MILLYAW+a, 1, None, None, 2)
    # ---- ferry
    s = RIVER.near(FERRY[:1], FERRY[1:])[1][0]; d = RIVER.at(s)-FERRY; a = math.degrees(math.atan2(d[0], d[1])); p = put(FERRY, a, 0, 2.2); I('jetty', p[0], p[1], a, 1, .55, None, 1); p = put(FERRY, a, 0, 12.4); I('raft', p[0], p[1], a, 1, .06, None, 1); p = put(FERRY, a, 3.4, 8.6); I('rowboat', p[0], p[1], a+80, 1, -.12, None, 2); p = put(FERRY, a, -6, -8.5); I('farm_2', p[0], p[1], a+90, 1, None, None, 1, .05); p = put(FERRY, a, 2.6, -2); I('signpost', p[0], p[1], a, 1, None, None, 2); p = put(FERRY, a, -1.15, 8.8); light(p[0], 2.0, p[1], 10, 2.2, WARM)
    for off, side in ((-22, 1), (26, -1), (40, 1)): s0 = RIVER.near(BRIDGE[:1], BRIDGE[1:])[1][0]; p, t = RIVER.at(s0+off), RIVER.dir(s0+off); q = p+np.array([t[1], -t[0]])*15*side; I('rowboat', q[0], q[1], math.degrees(math.atan2(t[0], t[1]))+12, 1, -.12, None, 2)
    # ---- moor
    pts = curve([(212, 95), (232, 91), (250, 99), (268, 86), (284, 68), (296, 56)], 4.); y0 = None
    for k in range(len(pts)-1):
        p, q = pts[k], pts[k+1]; c = (p+q)/2; g = max(L.Y(*p), L.Y(*q), L.Y(*c))+.10; y = max(.62, g) if y0 is None else max(.62, g, y0-.25); y0 = y; I('boardwalk', c[0], c[1], math.degrees(math.atan2(q[0]-p[0], q[1]-p[1])), 1, y, None, 2)
        if k % 3 == 1: t = (q-p)/np.hypot(*(q-p)); n = np.array([t[1], -t[0]])*(1.15 if k % 2 else -1.15); w = c+n; I('marsh_lamp', w[0], w[1], math.degrees(math.atan2(-n[0], -n[1]))-90, 1, None, None, 2); light(w[0], L.Y(*w)+2.0, w[1], 11, 2.4, (.72, 1, .62))
    for k in range(60):
        a, r = rng.random()*6.28, rng.uniform(12, 76); x, z = MOOR[0]+math.cos(a)*r, MOOR[1]+math.sin(a)*r
        if np.min(np.hypot(pts[:, 0]-x, pts[:, 1]-z)) > 3 and L.Y(x, z) > .15: I(rng.choice(['tree_birch_b', 'stump', 'log', 'rock_a', 'bush_b', 'rocks'], p=[.34, .14, .14, .1, .18, .1]), x, z, k*47, rng.uniform(.6, .95), None, None, 2, -.1)
    # ---- camps, ruin, glade
    for x, z, a in CAMPS:
        P = lambda u, v: put((x, z), a, u, v); q = P(0, 4); I('campfire', q[0], q[1], a, 1, None, None, 2); glow(q, L.Y(*q)+1.0, 11, 3.2, (1, .5, .2))
        for n, u, v, t in (('tent', -5, 1.5, 60), ('tent', 4.6, .4, -40), ('goods', 0, -2.4, 10), ('woodpile', 6.6, 5.5, 80), ('cart_1', -6.4, 7.0, 130)): q = P(u, v); I(n, q[0], q[1], a+t, 1, None, None, 2)
    I('ruin', RUIN[0], RUIN[1], 180, 1, None, None, 0, .05); [I(n, RUIN[0]+x, RUIN[1]+z, t, s, None, None, 1, -.2) for n, x, z, t, s in (('gatepost', -6.5, -19, 0, 1), ('gatepost', -.5, -19.5, 0, 1), ('rock_b', 16, 9, 30, 1), ('rock_a', -15, -9, 60, 1), ('rock_a', 9, -15, 160, .8), ('tree_oak_c', -16, 8, 40, 1), ('tree_birch_a', 17, -6, 0, 1))]; light(RUIN[0], L.Y(*RUIN)+1.6, RUIN[1], 12, 1.8, (.5, 1, .85))
    I('tree_hollow', -140, 520, 90, 1.05, None, None, 1, -.1); [I('rock_c', GLADE[0]+math.sin(a)*8.5, GLADE[1]+math.cos(a)*8.5, a*57, 1.25, None, None, 2, -.1) for a in np.arange(9)*.698]; I('stump', GLADE[0]+2.6, GLADE[1]+1.5, 0, 1.6, None, None, 2)
    # ---- height and wonder: ring gate, isles, falls, crystals, blossom
    I('ring_gate', 0, -40, 0, 1, None, None, 0); gy = L.Y(0, -40); [light(x, gy+y, -38, 16, 2.4, (1, .62, .28)) for x, y in ((-9, 4), (9, 4), (0, 22))]
    I('falls', CH[0], CH[1], FALLYAW, 1, 0., None, 0); q = put(CH, FALLYAW, 0, 66); light(q[0], FALLS['y2']+3, q[1], 16, 1.4, (.55, .8, 1))
    import wonder; spec = {k[0]: k for k in wonder.ISLES}; L.TOPS = {}
    def isle(n, x, y, z, yaw, s, things=()):
        I(n, x, z, yaw, s, y, None, 0); seed, r = spec[n][1], spec[n][2]
        for m, a, b, t, sc, k in things: h = float(wonder.isle_top(seed, r, np.array([a]), np.array([b]))[0][0]); q = put((x, z), yaw, a*s, b*s); I(m, q[0], q[1], yaw+t, sc, y+h*s-.06, None, k)
        return y+float(wonder.isle_top(seed, r, np.array([0.]), np.array([0.]))[0][0])*s
    BL, BM = 'tree_blossom_a', 'tree_blossom_b'
    L.TOPS['isle_1'] = (-64, isle('isle_a', -64, 57.5, 74, 0, 1, ((BL, -5.5, 4, 0, 1, 1), (BM, 5.5, -5.5, 80, 1, 1), ('ruin_arch', 1.5, 6.5, 10, 1, 1), ('crystal_d', 6.5, 3.5, 0, 1, 1), ('rock_b', -7, -4, 30, .8, 1), ('fern_bush', 3, 3, 0, 1, 2), ('fern_bush', -3, 7, 90, 1.1, 2), ('bush_rose', -2, -7, 0, 1, 2))), 74, 150)
    L.TOPS['isle_2'] = (222, isle('isle_b', 222, 96, 286, 60, 1, (('tree_oak_a', -7, 3, 0, .9, 1), (BL, 7, 6, 50, 1.1, 1), ('ruin_arch', 0, 8, -20, 1.25, 1), ('crystal_a', 7.5, -5, 0, 1, 1), ('crystal_b', -8, -5, 40, 1.2, 1), ('rock_a', -3, -9, 0, .8, 1), ('rocks', 3, -7, 0, 1, 2), ('bush_rose', 4, 2, 0, 1, 2), ('fern_bush', -4, 8, 0, 1, 2))), 286, 20)
    L.TOPS['isle_3'] = (58, isle('isle_c', 58, 82, 196, 200, 1, ((BL, -6, -3, 0, 1.15, 1), (BM, 4, 7, 90, 1.1, 1), ('ruin_arch', 5, -4, 60, 1.1, 1), ('crystal_b', -4, 7, 0, 1.3, 1), ('shrine', 0, 5, 180, 1, 1), ('rock_c', 7, 3, 0, 1, 2), ('fern_bush', -7, 3, 0, 1, 2), ('bush_rose', 2, -8, 0, 1, 2))), 196, 340)
    arches = [('ruin_arch', x, -19+d, t, 3.4, 1) for x, d, t in ((-26, 3, 7), (-10, 0, 3), (6, 0, 183), (22, 2.5, -8))]
    isle('isle_d', -62, 104, 292, 0, 1, (*arches, ('castle_keep', 13, 6, 25, .8, 1), ('tree_oak_a', -24, 6, 0, 1.5, 1), ('tree_oak_c', -32, 0, 40, 1.3, 1), (BL, -14, 9, 0, 1.6, 1), (BM, 30, 2, 0, 1.6, 1), ('tree_fir_a', 26, 14, 0, 1.2, 1), ('tree_fir_b', 32, 10, 0, 1.1, 1), ('tree_oak_b', -4, 18, 0, 1.4, 1), ('crystal_a', -18, -25, 0, 2, 1), ('crystal_b', -21, -23, 0, 2, 1), ('rock_a', 2, -26, 0, 2, 1), ('rock_b', 28, -13, 0, 2, 1)))
    isle('isle_g', 372, 150, 470, 200, 1.25, (('tree_fir_a', -8, 6, 0, 1.1, 1), ('tree_fir_a', 9, 9, 40, 1.2, 1), ('tree_fir_b', 2, -10, 0, 1.3, 1), (BL, -12, -6, 0, 1.4, 1), ('ruin_arch', 4, 0, 40, 2.6, 1), ('crystal_a', 12, -9, 0, 2, 1)))
    isle('isle_e', 34, 176, 580, 0, 1.6, (('tree_oak_a', -14, 3, 0, 1.2, 1), (BL, 13, -4, 0, 1.4, 1), ('tree_fir_a', -19, -2, 0, 1, 1), ('tree_fir_b', 4, 4, 0, 1.1, 1), ('shrine', 0, -5, 180, 2.2, 1)))
    isle('isle_g', -300, 156, 560, 70, .9, (('tree_fir_a', -7, 5, 0, 1.2, 1), ('tree_fir_b', 8, -6, 0, 1.2, 1), ('tree_oak_c', 2, 6, 40, 1, 1)))
    isle('isle_f', -172, 96, 150, 140, 1, ((BL, 0, 1, 0, 1, 1), ('crystal_b', 0, -5, 0, 1.4, 1)))
    isle('isle_f', 118, 146, 420, 20, 1.3, (('tree_fir_a', 0, 0, 0, .9, 1), ('crystal_b', 3, -4, 0, 1.4, 1)))
    isle('isle_e', 330, 104, 200, 80, .7, (('tree_oak_b', -8, 2, 0, 1, 1), (BM, 9, -2, 0, 1.2, 1), ('crystal_d', 0, -4, 0, 1.2, 1)))
    # steps in the air from the brow of the hill to the first isle
    p0, p1 = np.array([-22., 5.]), np.array([-56.5, 62.5]); g0 = L.Y(*p0)+.35; n = 14
    for k in range(n): t = (k+.35)/n; q = p0+(p1-p0)*t+np.array([.85, .52])*(1.5*math.sin(k*1.9)); I(('skystone_a', 'skystone_b', 'skystone_c')[k % 3], q[0], q[1], k*77, 1, g0+(57.2-g0)*min(1, t*1.03), None, 1)
    for k, (a, b) in enumerate(((232, 250), (205, 256), (240, 322), (84, 176), (34, 214), (80, 214), (-128, 300), (-176, 352), (190, 262))): I(('skystone_b', 'skystone_a', 'skystone_c')[k % 3], a, b, k*50, rng.uniform(1, 2.1), (90, 84, 104, 76, 88, 80, 112, 124, 78)[k], None, 1)
    # crystals and rocks along the ways, blossom near the town, on the hill and at the falls
    def beside(name, step, lo, hi, what, off=(1.6, 5.5), sc=(.8, 1.3), k=2, dy=-.08, pr=1.):
        l = ROADS[name]['line']; w = ROADS[name]['w']; s = lo*l.L
        while s < hi*l.L:
            s += step*rng.uniform(.6, 1.4); p, t = l.at(min(s, l.L-1)), l.dir(min(s, l.L-1)); q = p+np.array([t[1], -t[0]])*rng.choice([-1, 1])*(w+rng.uniform(*off))
            if not ('blossom' in what[0] and q[1] > -4 and math.hypot(q[0]+2, q[1]-8) < 48) and not ('blossom' in what[0] and (town_d(*q) < 67 or any(abs(i['p'][0]-q[0]) < 3 and abs(i['p'][2]-q[1]) < 3 and i['m'].split('/')[-1] not in ('water', 'rim') for i in L.I))) and rng.random() < pr and roads_d(q[:1], q[1:])[0] > .9 and L.Y(*q) > .4 and not town.buffer(1.2).contains(Point(*q)): I(rng.choice(what), q[0], q[1], rng.uniform(0, 360), rng.uniform(*sc), None, None, k, dy)
    for r in ('road_hill', 'road_forest', 'road_deep', 'road_far', 'road_fields', 'road_ferry', 'road_castle', 'road_ruin'): beside(r, 11, .03, .99, ['rock_a', 'rock_b', 'rock_c', 'rocks', 'rock_c', 'fern_bush'], (1.8, 6), (.6, 1.2))
    for r, st in (('road_town', 16), ('road_hill', 34), ('road_castle', 22), ('road_mill', 20)): beside(r, st, .02, .8, [BL, BM], (2.6, 5.5), (.85, 1.2), 1, -.15)
    for x, z, t, m, s in ((-15.5, 3.5, 0, BL, 1.05), (17.5, -7.5, 200, BM, 1.1), (-19, -31, 100, BL, 1), (19, -42, 60, BM, 1.1), (-17.4, -40, 30, 'crystal_a', .9), (17.2, -37.6, 200, 'crystal_a', .8), (7.6, 4.6, 40, 'rock_c', 1), (-9.5, 5.4, 120, 'rock_b', .7)): I(m, x, z, t, s, None, None, 1, -.12)
    for u, r_, m, s in ((13, 72, BL, 1.1), (-13.5, 74, BM, 1.1), (14, 82, 'crystal_a', 1), (-11, 80, 'crystal_b', 1.2), (9.8, 55, BM, .8), (-9.6, 53.5, 'crystal_d', 1), (6, 81, 'rock_a', .8), (-7.5, 83, 'rock_c', 1), (16, 97, BL, 1.05), (-17, 101, BM, 1.1), (15, 120, BM, 1), (-16, 131, BL, 1)): q = put(CH, FALLYAW, u, r_); I(m, q[0], q[1], u*40, s, None, None, 1, -.2)
    for s in np.arange(4, BROOK['line'].L-14, 3.1): p, t = BROOK['line'].at(s), BROOK['line'].dir(s); q = p+np.array([t[1], -t[0]])*rng.choice([-1, 1])*rng.uniform(2.1, 3.4); I(rng.choice(['rock_c', 'rocks', 'fern_bush']), q[0], q[1], s*71, rng.uniform(.5, .95), None, None, 3, -.12)
    p, t = BROOK['line'].at(33), BROOK['line'].dir(33); [I('boardwalk', *(p+np.array([t[1], -t[0]])*o), math.degrees(math.atan2(t[1], -t[0])), 1, float(np.interp(33, BROOK['line'].s, BROOK['y']))+.75, None, 2) for o in (-2., 0., 2.)]
    # Crystals stand in groups where the earth is open: foot of the rock, moor, edge of the forest, ruin and glade. One big one, smaller ones leaning around it, rubble between.
    def seam(x, z, a, s=1., gold=False):
        for m, u, v, t in ((('crystal_d' if gold else 'crystal_a'), 0, 0, 0), ('crystal_b', 1.9, .5, 1.05), ('crystal_c', -1.5, .9, 1.2), ('crystal_b', -.9, -1.8, .8), ('crystal_c', .9, 2.2, .9), ('crystal_c', 2.6, -1.1, .8), ('rock_c', -2.4, -.7, .8), ('rocks', 1.2, -2.0, 1.)): q = put((x, z), a, u*s, v*s); roads_d(q[:1], q[1:])[0] > .6 and I(m, q[0], q[1], a+u*90, (t or 1.25)*s, None, None, 1 if m[0] == 'c' else 2, -.14)
        light(x, L.Y(x, z)+1.6, z, 10, 1.7, (1, .66, .3) if gold else (.62, .45, 1))
    for x, z, s, g_ in ((MOOR[0]-30, MOOR[1]+34, 1.1, 0), (MOOR[0]+20, MOOR[1]-40, 1.2, 0), (MOOR[0]+44, MOOR[1]+16, .9, 0), (RUIN[0]+13, RUIN[1]-9, 1, 0), (RUIN[0]-12, RUIN[1]+4, .8, 1), (GLADE[0]+10, GLADE[1]+5, 1, 0), (GLADE[0]-9, GLADE[1]-8, .8, 0), (-146, 512, .9, 1)): seam(x, z, x*7, s, g_)
    for a in (150, 214, 232, 268, 305): r_ = next((r_ for r_ in range(66, 96, 3) if L.Y(*put(CH, a, 0, r_)) < 17 and roads_d(*[np.array([v]) for v in put(CH, a, 0, r_)])[0] > 3 and town_d(*put(CH, a, 0, r_)) > 78), None); r_ and seam(*put(CH, a, 0, r_), a, 1.15, a == 268)
    n = 9000; x, z = rng.uniform(-300, 380, n), rng.uniform(60, 700, n); w = wood(x, z); r = roads_d(x, z); c, _ = crop(x, z); got = []
    for i in np.flatnonzero((w > .12) & (w < .45) & (c == 0) & (r > 4) & (r < 16)):
        if len(got) < 9 and all(math.hypot(x[i]-u, z[i]-v) > 90 for u, v in got) and L.Y(x[i], z[i]) > 2: got.append((x[i], z[i])); seam(x[i], z[i], i, rng.uniform(.8, 1.05), len(got) % 4 == 0)
    # ---- roads: signposts and shrines
    for n, x, z, a in (('signpost', -37.5, 160.5, 10), ('signpost', *(BB+BDIR*13+np.array([6.5, -1])), 40), ('signpost', 101.5, 446, 60), ('signpost', 246, 556, 0), ('signpost', -43, 349, 80), ('signpost', 216, 101, 0), ('shrine', -46.5, 118, 90), ('shrine', 132.5, 476, 250), ('shrine', -88, 478, 100), ('shrine', 26, 176, 200), ('gatepost', *(put((70, 398), 0, -4.4, 2)), 0), ('gatepost', *(put((70, 398), 0, 4.4, -2)), 0)): I(n, x, z, a, 1, None, None, 2)
    # ---- forest floor, foot of the rock, banks
    n = 26000; x, z = rng.uniform(-430, 440, n), rng.uniform(40, 860, n); w = wood(x, z); r = roads_d(x, z); p = w*np.exp(-np.maximum(r, 0)/38)*.40; ok = (r > .8) & (rng.random(n) < p); ys = height(x, z)
    for i in np.flatnonzero(ok): I(rng.choice(['fern_bush', 'mushrooms', 'rock_c', 'rocks', 'stump', 'log', 'bush_b'], p=[.55, .08, .09, .07, .05, .05, .11]), x[i], z[i], i*37, rng.uniform(.75, 1.25), ys[i]-.04, None, 3)
    a = rng.random(260)*6.28; r = rng.uniform(56, 88, 260); X, Z = CH[0]+np.cos(a)*r, CH[1]+np.sin(a)*r; f = np.minimum(roads_d(X, Z)-2.4, town_d(X, Z)-66); f = np.where(np.hypot(height(X+1, Z)-height(X-1, Z), height(X, Z+1)-height(X, Z-1))/2 > .75, -1, f);   # none on the bare cliff
    [I(rng.choice(['rock_a', 'rock_b', 'rock_c', 'rocks'], p=[.3, .3, .2, .2]), X[i], Z[i], i*71, rng.uniform(.7, 1.6), None, None, 2, -.35) for i in np.flatnonzero(f > 0)]
    s = rng.uniform(300, RIVER.L-300, 420); sd = rng.choice([-1, 1], 420)
    for i in range(420):
        p, t = RIVER.at(s[i]), RIVER.dir(s[i]); q = p+np.array([t[1], -t[0]])*sd[i]*rng.uniform(15.5, 20)
        if abs(q[0]) < 450 and np.hypot(*(q-BRIDGE)) > 9 and np.hypot(*(q-MILL)) > 11 and np.hypot(*(q-FERRY)) > 8: I(rng.choice(['rocks', 'rock_c', 'rock_a']), q[0], q[1], i*53, rng.uniform(.6, 1.2), None, None, 3, -.15)
