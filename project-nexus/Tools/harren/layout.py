"""Puts everything on the ground and writes Resources/Data/harren.json, in the schema of layout.json, local metres."""
from nxo import *
import json, houses
from ground import poly_d, SQUARE, cobble_d, path_d, tiles
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity
I, ANCH, PATHS, LIGHTS, SPOTS, ZONES, KIND, FAR = [], [], [], [], [], [], {}, []
def inst(m, x, z, yaw=0, s=1, y=None, v=None, k=None, dy=0):
    y = Y(x, z)+dy if y is None else y; e = dict(m='harren/'+m, p=[round(float(x), 3), round(float(y), 3), round(float(z), 3)], yaw=round(float(yaw) % 360, 2), s=round(float(s), 3)); v and e.update(v=v); I.append(e); k is not None and KIND.setdefault('harren/'+m, k); return y
def anchor(n, x, z, yaw=0, y=None): ANCH.append(dict(name=n, p=[round(float(x), 2), round(float(Y(x, z) if y is None else y), 2), round(float(z), 2)], yaw=round(float(yaw) % 360, 1)))
def light(x, y, z, rng=11, power=2.6, col=(1, .70, .38)): LIGHTS.append(dict(p=[round(float(q), 2) for q in (x, y, z)], color=list(col), range=rng, intensity=power))
def rect(x, z, yaw, w, d, grow=0): c = rot(yaw); return Polygon([np.array([x, z])+c @ np.array([a*(w/2+grow), b*(d/2+grow)]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def look(x, z, tx, tz): return math.degrees(math.atan2(tx-x, tz-z))
PLAST = [None, 'ochre', None, 'rose', 'grey', 'ochre', 'green', None, 'blue']
def paint(rng, k):
    v = []; p = PLAST[int(rng.integers(len(PLAST)))]; p and v.append('harren_plaster>harren_plaster_'+p); r = rng.random(); r < .22 and v.append('harren_tile>harren_tile_old'); .22 <= r < .40 and v.append('harren_tile>harren_tile_brown'); .40 <= r < .56 and v.append('harren_tile>harren_slate'); rng.random() < .35 and v.append('harren_timber>harren_timber_dark'); rng.random() < .2 and v.append('harren_stone>harren_stone_dark'); return ','.join(v) or None
def size(k): t = houses.TYPES[k]; j = t.get('jet', .35); f = t['floors']; return t['w'], t['d'], t['w']+(f-1)*j if f > 1 else t['w'], t['d']+2*j*(f-1) if f > 1 else t['d']

PLACED = []; HOUSES = []
def put_house(k, x, z, yaw, rng, v=0, name=None):
    w, d, ww, dd = size(k) if name is None else v; a = math.radians(yaw); fx, fz = x+math.sin(a)*d/2, z+math.cos(a)*d/2; y = Y(fx+math.sin(a)*.5, fz+math.cos(a)*.5)+.10; PLACED.append(rect(x, z, yaw, ww, dd)); HOUSES.append((name or f'house_{k:02d}', x, y, z, yaw, w, d, ww, dd)); inst(name or f'house_{k:02d}', x, z, yaw, 1, y, paint(rng, k) if name is None else None, 1); return y
STREET = {}; BIG = {}; TOPS = {}
def town():
    rng = np.random.default_rng(12); sq = Polygon([tuple(M(*p)) for p in SQUARE]); cor = [sq.buffer(.5)]
    for n in WALKS+('road_castle', 'road_mill', 'road_forest'): r = ROADS[n]; STREET[n] = LineString(r['line'].P).buffer(r['w']+.35); cor.append(STREET[n])
    cor = unary_union(cor)
    # the large buildings first: name, place in the axes of the market, yaw, footprint
    for n, x, z, yaw, w, d in (('tavern', -13.6, 14.2, 90, 11.4, 9.4), ('guildhall', .2, 41.2, 180, 11.5, 9.0)): q = M(x, z); BIG[n] = (q[0], q[1], yaw+MYAW, w, d)
    BIG['church'] = (1., 353., 96., 11., 27.); q = ROADS['road_town']['line']; p, t = q.at(28.5), q.dir(28.5); n_ = np.array([t[1], -t[0]]); q = p+n_*8.6; BIG['smithy'] = (q[0], q[1], math.degrees(math.atan2(-n_[0], -n_[1])), 11., 9.)
    for n, (x, z, yaw, w, d) in BIG.items(): put_house(0, x, z, yaw, rng, (w, d, w+.6, d+.6), n)
    for k, x, z, yaw in ((7, -12.9, 2.6, 90), (3, -13.0, 23.6, 88), (4, 13.4, 10.8, 269), (1, 13.2, 19.8, 271), (12, 13.6, 28.2, 268), (5, 10.4, 38.8, 196)): q = M(x, z); put_house(k, q[0], q[1], yaw+MYAW, rng)
    PLACED.append(Point(*put(BIG['church'][:2], BIG['church'][2], -12.5, -1.)).buffer(2.6)); last = []; tries = [k for k in range(len(houses.TYPES)) if k != 20]
    def fits(p, grow=.12):
        if p.intersects(cor) or any(p.intersects(o) for o in PLACED): return False
        c = np.array(p.exterior.coords); return town_d(c[:, 0], c[:, 1]).max() < 73 and RIVER.near(c[:, 0], c[:, 1])[0].min() > 27 and np.ptp(height(c[:, 0], c[:, 1])) < 1.7
    for n in ('road_town', 'street_west', 'street_church', 'street_east', 'street_north', 'street_ring', 'road_forest', 'road_mill', 'road_castle'):
        L = ROADS[n]['line']; w0 = ROADS[n]['w']
        for side in (1, -1):
            s = 2.
            while s < min(L.L-2, 90):
                order = [tries[i] for i in rng.permutation(len(tries))]; order = [k for k in order if k not in last]+last; done = False
                for k in order[:14]:
                    w, d, ww, dd = size(k); q = s+ww/2; p, t = L.at(q), L.dir(q); nn = np.array([t[1], -t[0]])*side; c = p+nn*(w0+.75+dd/2+rng.uniform(0, .5)); yaw = math.degrees(math.atan2(-nn[0], -nn[1]))+rng.normal(0, 1.6)
                    if q > L.L or not fits(rect(c[0], c[1], yaw, ww, dd, .12)): continue
                    put_house(k, c[0], c[1], yaw, rng); last = (last+[k])[-7:]; s += ww+rng.choice([.35, .5, .8, 2.4], p=[.35, .3, .2, .15]); done = True; break
                if not done: s += 1.5
    print('houses in town', len(HOUSES))
def anchors():
    q = ROADS['road_hill']['line']; anchor('gate', 0, -40, 0, Y(0, -40)+.13); [anchor(n, x, z, a, y) for n, (x, y, z, a) in TOPS.items()]; anchor('post_station', 9.5, -24, 270); anchor('mill', *(MILL-rot(MILLYAW) @ np.array([0, -7.])), MILLYAW); anchor('bridge_a', *BA, BYAW); anchor('bridge_b', *BB, BYAW+180); anchor('bridge_mid', *BRIDGE, BYAW, BTOP); q = M(0, 9); anchor('market', *q, MYAW); q = M(1.2, 17.4); anchor('well', *q, MYAW)
    for n in ('smithy', 'tavern', 'church'):
        x, z, yaw, w, d = BIG[n]; q = put((x, z), yaw, 0, d/2+2.2); anchor(n, *q, yaw+180)
    g = put(CH, CASTLE_YAW, 5, -27.5); anchor('castle_gate', *g, CASTLE_YAW); q = put(CH, CASTLE_YAW, 4, -11); anchor('castle_yard', *q, CASTLE_YAW, CASTLE_Y); q = put(put(CH, CASTLE_YAW, -9, 2), CASTLE_YAW+130, 2, 0); anchor('tower_top', *q, 237, CASTLE_Y+27.32)
    anchor('oath_stone_1', 17, -9, 250); q = put((BIG['church'][0], BIG['church'][1]), BIG['church'][2], -12.5, -1.); anchor('oath_stone_2', *q, 0); anchor('oath_stone_3', *put(CH, CASTLE_YAW, 17, -9), 0, CASTLE_Y); anchor('forest_glade', *GLADE, 160); anchor('moor', 214, 94, 100); anchor('academy_ruin', RUIN[0]-2, RUIN[1]-15, 0)
    for k, (x, z, a) in enumerate(CAMPS): anchor(f'camp_{k+1}', x, z, a)
    # secrets: under the bridge, behind the church, island in the moor, hollow tree, back of the castle rock, cellar of the academy
    b = BRIDGE-BDIR*20.5+np.array([BDIR[1], -BDIR[0]])*1.; anchor('secret_1', *b, BYAW); x, z, yaw, w, d = BIG['church']; anchor('secret_2', *put((x, z), yaw, -3, -d/2-2.4), yaw); anchor('secret_3', MOOR[0]+34, MOOR[1]-22, 300, Y(MOOR[0]+34, MOOR[1]-22)+.68); anchor('secret_4', -140, 520, 90); anchor('secret_5', *put(CH, FALLYAW, 21, 75), FALLYAW); anchor('secret_6', RUIN[0]+9, RUIN[1]+11, 200); anchor('field', *FIELD, 330); anchor('line_field', *LINE, math.degrees(math.atan2(CH[0]-LINE[0], CH[1]-LINE[1]))); anchor('ferry', *FERRY, 50)
    for n, r in ROADS.items():
        L = r['line']; s = np.linspace(0, L.L, max(2, int(L.L/5)+1)); P = np.array([L.at(a) for a in s]); y = height(P[:, 0], P[:, 1]); p = np.stack([P[:, 0], y, P[:, 1]], 1); PATHS.append(dict(name=n if n.startswith('road_') else 'road_'+n, kind='road', closed=False, width=2*r['w'], pts=[round(float(v), 2) for v in p.ravel()]))
    z = np.linspace(-BHALF, BHALF, 13); p = np.stack([BRIDGE[0]+BDIR[0]*z, BEND+(BTOP-BEND)*(1-(z/BHALF)**2), BRIDGE[1]+BDIR[1]*z], 1); PATHS.append(dict(name='road_bridge', kind='road', closed=False, width=5, pts=[round(float(v), 2) for v in p.ravel()])); walks()
def walks():
    """Closed rounds for the people of the town, beside the middle of the streets."""
    def line(name, a, b, off=1.1): L = ROADS[name]['line']; a, b = (a*L.L, b*L.L); s = np.linspace(a, b, max(2, int(abs(b-a)/4)+1)); g = np.sign(b-a); return [L.at(q)+np.array([L.dir(q)[1], -L.dir(q)[0]])*off*g for q in s]
    m = lambda P: [M(*p) for p in P]; W = {'walk_market': m([(-4.6, 1), (-5, 9), (-4.8, 18), (-4.4, 27), (0, 30), (3.4, 28), (2.9, 22), (2.9, 18.5), (3.1, 9), (4.4, 1), (0, -1.5)]), 'walk_square': m([(-2.2, 4), (-2.6, 11), (-2.2, 14.5), (3.6, 14.4), (4, 21), (-2, 27), (2.5, 28), (4.2, 20), (3, 8)]),
        'walk_west': line('street_west', .0, 1)+line('street_ring', .42, .02)+line('road_town', .52, .9), 'walk_church': line('street_church', 0, 1)+line('street_ring', .78, .44)+line('street_west', .72, .32), 'walk_north': line('street_north', .15, .8)+line('street_ring', 1, .8)+line('street_church', .95, .05)+line('street_west', .25, 0)+m([(-2, 6), (-4, 14)])}
    for n, P in W.items(): P = np.array(P); y = height(P[:, 0], P[:, 1]); p = np.stack([P[:, 0], y, P[:, 1]], 1); PATHS.append(dict(name=n, kind='walk', closed=True, width=1.4, pts=[round(float(v), 2) for v in p.ravel()]))
TOWER_TOP = 28.0
CELL = 128
def nature():
    rng = np.random.default_rng(3); n = 60000; x = rng.uniform(-470, 470, n); z = rng.uniform(-190, 960, n); w = wood(x, z); d = RIVER.near(x, z)[0]; f = nfbm(x/150, z/150, 0, 3, 77); c, lim = crop(x, z); free = np.minimum.reduce([roads_d(x, z)-2.6, d-20, town_d(x, z)-78, np.hypot(x-MOOR[0], z-MOOR[1])-60, BROOK['line'].near(x, z)[0]-4.5, np.hypot(x-put(CH, FALLYAW, 0, 62)[0], z-put(CH, FALLYAW, 0, 62)[1])-22]+[np.hypot(x-s[0], z-s[1])-s[2]-2 for s in SITES]); far = np.maximum(np.maximum(np.abs(x)-400, z-880), -100-z); p = w*np.where(far > 0, .55, 1.)
    hill = (z < 70) & (np.hypot((x+4)/1.1, (z+4)/1.2) < 58); lone = (c == 0) & (free > 2) & (~hill | (z < -52)) & (rng.random(n) < .020); bank = (d > 20) & (d < 34) & (free > 0) & (rng.random(n) < .16) & (np.hypot(x-BRIDGE[0], z-BRIDGE[1]) > 26) & (nfbm(x/40, z/40, 0, 2, 78) > .47); hedge = (c == 0) & (crop(x+4, z+4)[0]+crop(x-4, z-4)[0] > 0) & (free > 1) & (rng.random(n) < .30) & (nfbm(x/60, z/60, 0, 2, 79) > .45); cl = (np.hypot(x-CH[0], z-CH[1]) > 44) & (np.hypot(x-CH[0], z-CH[1]) < 90) & (free > 1) & (rng.random(n) < .05) & (x > 120)
    k = np.where(rng.random(n) < p, 1, np.where(lone, 2, np.where(bank, 3, np.where(hedge, 4, np.where(cl, 5, 0))))); k[(free < 0)] = 0; y = height(x, z); k[y < .5] = 0; o = np.flatnonzero(k); o = o[np.argsort(k[o] != 2, kind='stable')]; from scipy.spatial import cKDTree; keep = []; g = {}
    for i in o:
        r = {1: 4.6, 2: 11, 3: 5.5, 4: 3.2, 5: 5.}[k[i]]*(1.25 if far[i] > 0 else 1); a, b = int(x[i]//12), int(z[i]//12)
        if any((x[i]-x[j])**2+(z[i]-z[j])**2 < r*r for u in (-1, 0, 1) for v in (-1, 0, 1) for j in g.get((a+u, b+v), ())): continue
        g.setdefault((a, b), []).append(i); keep.append(i)
    cnt = {}; gr = lambda i: np.hypot(height(np.array([x[i]+1.]), np.array([z[i]]))[0]-height(np.array([x[i]-1.]), np.array([z[i]]))[0], height(np.array([x[i]]), np.array([z[i]+1.]))[0]-height(np.array([x[i]]), np.array([z[i]-1.]))[0])/2
    X = x[keep]; Zz = z[keep]; sl = np.hypot(height(X+1, Zz)-height(X-1, Zz), height(X, Zz+1)-height(X, Zz-1))/2
    for i, s_ in zip(keep, sl):
        if s_ > .95: continue
        fir = f[i] > .53
        if k[i] in (1, 5): m = rng.choice(['tree_fir_a', 'tree_fir_b', 'tree_fir_c'], p=[.45, .35, .2]) if fir or k[i] == 5 else rng.choice(['tree_oak_a', 'tree_oak_b', 'tree_oak_c', 'tree_birch_a'], p=[.3, .3, .25, .15])
        elif k[i] == 2: m = rng.choice(['tree_oak_a', 'tree_oak_c', 'tree_linden', 'tree_birch_a', 'tree_apple'])
        elif k[i] == 3: m = rng.choice(['tree_birch_a', 'tree_birch_b', 'tree_oak_b', 'bush_a', 'bush_b'])
        else: m = rng.choice(['bush_a', 'bush_b', 'bush_rose', 'tree_apple', 'tree_birch_b'], p=[.34, .28, .1, .14, .14])
        inst(m, x[i], z[i], rng.uniform(0, 360), rng.uniform(.78, 1.22), y[i]-.12-.25*s_, None, 1 if m.startswith('tree') else 2); cnt[m] = cnt.get(m, 0)+1
    print('plants', sum(cnt.values()), cnt)
def write_json():
    global I; miss = sorted({i['m'] for i in I if not os.path.exists(f"{RES}/Models/{i['m']}.nxm")}); print('missing models, left out', miss) if miss else None; I = [i for i in I if i['m'] not in miss]
    small = [i for i in I if 'hollow' not in i['m'] and i['p'][1] < 50 and any(q in i['m'] for q in ('tree_', 'fence', 'rock', 'stump', 'log', 'gatepost', 'wattle', 'goods', 'sacks', 'woodpile', 'crystal'))]; P = np.array([[i['p'][0], i['p'][2]] for i in small]); d = np.minimum(roads_d(P[:, 0], P[:, 1]), 99); r_ = np.array([.2 if 'tree' in i['m'] or 'post' in i['m'] else 1.0 if 'fence' in i['m'] else .5 for i in small]); a = np.array([[q['p'][0], q['p'][2]] for q in ANCH]); da = np.sqrt(((P[:, None]-a[None])**2).sum(2)).min(1); rm = {id(i) for i in I if 0 < i['p'][1] < 50 and math.hypot(i['p'][0]-LINE[0], i['p'][2]-LINE[1]) < 38 and any(q in i['m'] for q in ('tree_', 'bush', 'fence', 'rock', 'stump', 'log', 'crystal'))} | {id(i) for i, b in zip(small, (d < r_) | ((da < 2.2) & np.array(['castle' not in i['m'] and i['p'][1] < 41 for i in small]))) if b}; print('out of the way', len(rm)); I = [i for i in I if id(i) not in rm]
    out = dict(instances=I, anchors=ANCH, paths=PATHS, lights=LIGHTS, spots=SPOTS, zones=ZONES, kinds=[dict(m=m, k=k) for m, k in sorted(KIND.items())], far=FAR); f = RES+'/Data/harren.json'; open(f, 'w', newline='\n').write(json.dumps(out, separators=(',', ':'))); print('harren.json', len(I), 'things', len(ANCH), 'anchors', os.path.getsize(f)//1024, 'KiB')
def zones():
    z = lambda n, x, y, zz, a, b, c: ZONES.append(dict(name=n, c=[x, y, zz], size=[a, b, c])); z('harren_market', *[MC[0], 14, MC[1]], 34, 30, 40); z('harren_town', TOWN[0], 20, TOWN[1], 150, 50, 146); z('harren_castle', CH[0], 65, CH[1], 74, 60, 74); z('harren_bridge', BRIDGE[0], 5, BRIDGE[1], 34, 18, 60); z('harren_mill', MILL[0], 8, MILL[1], 34, 24, 34); z('harren_moor', MOOR[0], 6, MOOR[1], 170, 26, 170); z('harren_station', 0, 48, -24, 60, 30, 60); z('harren_ruin', RUIN[0], 20, RUIN[1], 64, 40, 64); z('harren_wood', -110, 30, 590, 250, 80, 400); z('harren', 0, 60, 390, 780, 260, 1000)
if __name__ == '__main__':
    import time; t = time.time()
    for n, ox, oz in tiles(only=()): inst(n, ox, oz, 0, 1, 0., None, 0)
    inst('rim', 0, 0, 0, 1, 0., None, 0); inst('water', 0, 0, 0, 1, 0., None, 0); inst('bridge', *BRIDGE, BYAW, 1, 0., None, 0); town()
    import dress, far; dress.all_(sys.modules['__main__']); anchors(); zones(); nature(); FAR.extend(far.blocks(I, KIND)); write_json(); print(round(time.time()-t), 's')
