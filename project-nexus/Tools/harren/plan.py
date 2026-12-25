"""The map of Harrenmark: ground height, roads, town plan, places. Local metres as in Tools/vista/scenes/harrenmark.py: x right, y up, z forward, water level y = 0.
Everything else (terrain tiles, map texture, grass, layout) asks this file, so there is only one truth about where things are."""
import os, sys, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'Tools/vista'))
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from kit import nfbm, vnoise, smooth, T, pi
from functools import lru_cache

def curve(pts, step=1.):
    """Smooth line through points with even spacing."""
    p = np.asarray(pts, float); q = np.concatenate([p[:1]*2-p[1:2], p, p[-1:]*2-p[-2:-1]]); out = []
    for k in range(1, len(q)-2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = q[k-1:k+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    P = np.concatenate(out+[p[-1:]]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(2, int(round(s[-1]/step))+1); u = np.linspace(0, s[-1], n); return np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)
class Line:
    """Dense polyline with a fast distance."""
    def __init__(s, pts, step=1.): s.P = curve(pts, step); s.tree = cKDTree(s.P); s.s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(s.P, axis=0).T))]); s.L = s.s[-1]
    def near(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); d, i = s.tree.query(np.stack([x.ravel(), z.ravel()], 1), workers=-1); a = s.P[np.maximum(i-1, 0)]; b = s.P[np.minimum(i+1, len(s.P)-1)]; t = b-a; t = t/np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        q = np.stack([x.ravel(), z.ravel()], 1)-s.P[i]; al = (q*t).sum(1); inner = (i > 0) & (i < len(s.P)-1); dd = np.where(inner, np.abs(q[:, 0]*t[:, 1]-q[:, 1]*t[:, 0]), d); return dd.reshape(x.shape), (s.s[i]+np.clip(al, -1, 1)).reshape(x.shape)
    def at(s, d): d = np.clip(d, 0, s.L); return np.array([np.interp(d, s.s, s.P[:, 0]), np.interp(d, s.s, s.P[:, 1])])
    def dir(s, d): d = np.clip(d, 0, s.L); a, b = s.at(d-1), s.at(d+1); t = b-a; return t/np.linalg.norm(t)

RIVER = Line([(-900, 1010), (-620, 760), (-330, 520), (-190, 360), (-60, 262), (60, 214), (190, 206), (330, 150), (470, 20), (640, -160), (800, -400)], 2)
CH = np.array([165., 372.]); CASTLE_Y = 42.; CASTLE_YAW = 205.
rot = lambda yaw: (lambda a: np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]))(math.radians(yaw))   # (x, z) of a model turned by yaw
def put(o, yaw, x, z): return np.asarray(o, float)+rot(yaw) @ np.array([x, z], float)

# ---------------------------------------------------------------- the crossing
_s = RIVER.near(np.array([-2.]), np.array([236.]))[1][0]; BRIDGE = RIVER.at(_s); _t = RIVER.dir(_s); BDIR = np.array([-_t[1], _t[0]]); BDIR = BDIR*np.sign(BDIR[1]); BYAW = math.degrees(math.atan2(BDIR[0], BDIR[1])); BHALF = 27.; BEND = 3.7; BTOP = 5.7
BA, BB = BRIDGE-BDIR*BHALF, BRIDGE+BDIR*BHALF
# ---------------------------------------------------------------- town: the market square has its own axis that points at the castle
MYAW = 57.; MC = np.array([46., 326.]); MO = MC-rot(MYAW) @ np.array([0, 15.])
M = lambda x, z: put(MO, MYAW, x, z)
TOWN = np.array([32., 333.])
def town_d(x, z): return np.hypot((x-TOWN[0])/1.04, (z-TOWN[1])/.98)
def town_y(x, z): return 6.3+(z-300)*.030+(x-40)*.012

ROADS = {}   # name -> dict(line, half width, kind, y)
def road(name, pts, w, kind='dirt', pin0=None, pin1=None, grade=.17, soft=7.): ROADS[name] = dict(line=Line(pts), w=w, kind=kind, pin0=pin0, pin1=pin1, grade=grade, soft=soft)
road('road_hill', [(-2, -30), (0, -14), (3, 4), (20, 20), (42, 32), (54, 50), (38, 68), (8, 75), (-24, 86), (-42, 106), (-42, 132), (-32, 164), tuple(BA-BDIR*14), tuple(BA)], 1.7, pin0=40.2, pin1=BEND, grade=.2, soft=15.)
road('road_town', [tuple(BB), tuple(BB+BDIR*12), (22, 288), tuple(M(-1, -9)), tuple(M(0, 4))], 2.5, 'cobble', pin0=BEND, soft=6)
road('street_north', [tuple(M(-3, 22)), tuple(M(-9, 33)), (62, 372), (70, 398)], 2.2, 'cobble')
road('street_west', [tuple(M(-3, 0)), (12, 322), (-14, 330), (-40, 346)], 2.1, 'cobble')
road('street_ring', [(20, 284), (-8, 296), (-26, 318), (-26, 344), (-10, 368), (18, 384), (46, 386), (66, 384)], 1.9, 'cobble')
road('street_church', [(12, 322), (20, 348), (22, 384)], 1.8, 'cobble')
road('street_east', [tuple(M(3, 0)), (56, 298), (72, 308), (80, 324)], 1.8, 'cobble')
road('road_castle', [(70, 398), (82, 420), (108, 444), (146, 458), (188, 452), (222, 430), (238, 398), (232, 366), (212, 362), (210, 384), (196, 404), tuple(put(CH, CASTLE_YAW, 5, -42)), tuple(put(CH, CASTLE_YAW, 5, -29))], 2.4, pin1=CASTLE_Y, grade=.24, soft=5.5)
road('road_far', [(108, 444), (128, 480), (180, 520), (250, 552), (330, 610), (400, 700), (440, 840)], 1.8)
road('road_mill', [tuple(BB+BDIR*10), (44, 264), (70, 246), (84, 239)], 1.5, pin0=None)
road('road_forest', [(-40, 346), (-66, 380), (-84, 440), (-80, 510), (-96, 570), (-98, 612)], 1.4)
road('road_deep', [(-98, 612), (-80, 660), (-50, 700), (-10, 720), (60, 700), (110, 640), (128, 560), (128, 480)], 1.2)
road('road_fields', [tuple(BA-BDIR*14), (30, 172), (84, 146), (140, 122), (190, 104), (212, 96)], 1.5)
road('road_ferry', [(-32, 164), (-70, 170), (-116, 200), (-150, 252), (-160, 292)], 1.3)
road('road_ruin', [(250, 552), (268, 590), (272, 628)], 1.3)
WALKS = ('road_town', 'street_north', 'street_west', 'street_ring', 'street_church', 'street_east')

# ---------------------------------------------------------------- places: flattened ground (x, z, inner radius, outer radius, height or None)
FERRY = (lambda s: RIVER.at(s)+(lambda t: np.array([t[1], -t[0]])*np.sign(-t[0]*1.))(RIVER.dir(s))*18.5)(RIVER.near(np.array([-150.]), np.array([325.]))[1][0])
MILL = (lambda s: (RIVER.at(s), RIVER.dir(s)))(RIVER.near(np.array([92.]), np.array([210.]))[1][0]); _n = np.array([-MILL[1][1], MILL[1][0]]); _n = _n*np.sign(_n[1]); MILL = MILL[0]+_n*22.; MILLYAW = math.degrees(math.atan2(_n[0], _n[1]))   # wheel side towards the river
MOOR = np.array([262., 78.]); RUIN = np.array([276., 646.]); GLADE = np.array([-98., 622.]); FIELD = np.array([112., 104.]); LINE = np.array([-82., 388.])   # LINE: open field for the battle, free of trees within 38 m, castle above the roofs of the town
SITES = [(0, -26, 24, 38, 40.2), (CH[0], CH[1], 33, 41, CASTLE_Y), (GLADE[0], GLADE[1], 15, 28, None), (RUIN[0], RUIN[1], 24, 40, None), (MILL[0], MILL[1], 9, 17, 2.6), (-214, 196, 11, 20, None), (-30, 772, 12, 22, None), (330, 330, 12, 22, None), (-128, 178, 17, 28, None), (212, 230, 14, 25, None), (-140, 520, 6, 12, None), (300, 470, 8, 16, None), (-250, 330, 9, 16, None)]
CAMPS = [(-214, 196, 40), (-30, 772, 200), (330, 330, 250)]

FALLYAW = 189.; FALLS = dict(y0=41.75, lip=47.6, ledge=54.2, y1=23.0, lip2=60.0, basin=69.5, y2=7.4)   # water of the castle rock: heights of the levels, distance of the edges from the middle of the castle
BROOK = dict(line=Line([put(CH, FALLYAW, 0, 77), put(CH, FALLYAW, 3, 90), put(CH, FALLYAW, -5, 108), put(CH, FALLYAW, 4, 126), put(CH, FALLYAW, 1, 143), put(CH, FALLYAW, 3, 158)]), y=None)
def _falls(x, z, y):
    """Gorge of the falls in the south face of the rock: stream on top, cliff, ledge with a pool, cliff, basin, and the bed of the brook."""
    q = np.stack([x-CH[0], z-CH[1]], -1) @ rot(FALLYAW); u, r = q[..., 0], q[..., 1]; near = (np.abs(u) < 40) & (r > 25) & (r < 100); F = FALLS
    if near.any():
        n1 = nfbm(x/7, z/7, 0, 4, 91)-.5; n2 = nfbm(x/2.6, z/2.6, 0, 3, 92)-.5; a = np.abs(u)+7*n1; rr = r+2.6*n1*smooth(1.5, 6, np.abs(u))+1.0*n2*smooth(2, 4, np.abs(u)); t = np.interp(rr, [30, F['lip'], F['lip']+1.9, F['ledge']+3.5, F['lip2'], F['lip2']+1.9, 84, 90], [CASTLE_Y, 41.9, F['y1']+.3, F['y1']+.2, F['y1']+.5, F['y2']+.7, F['y2']+.9, F['y2']+.9])+1.6*n2*smooth(3, 6, np.abs(u))
        w = smooth(21, 14, a)*smooth(32, 37, r)*smooth(88, 79, r)*near; y = y*(1-w)+t*w; y = np.where(near & (r > 28) & (r < F['lip']+.8), np.minimum(y, F['y0']-.35+np.maximum(np.abs(u)-2.0-3.4*smooth(34, 45, r)+n2, 0)*.8), y)
        for c, y0, a, b in ((F['ledge'], F['y1'], 9.9, 5.2), (F['basin'], F['y2'], 12.0, 8.8)): e = np.hypot(u/a, (r-c)/b)+.25*n1; y = np.where(near, np.minimum(y, y0-1.1+np.clip(e-.55, 0, 1.2)*2.6+np.maximum(e-1.1, 0)*60), y); y = np.where(near & (np.abs(e-1.08) < .14) & ~((np.abs(u) < 4) & (r > c)), np.maximum(y, y0+.12), y)
    if BROOK['y'] is not None:
        l = BROOK['line']; d, s = l.near(x, z); S = np.interp(s, l.s, BROOK['y']); n2 = nfbm(x/3, z/3, 0, 2, 93)-.5; k = smooth(9, 3.4, d); y = np.where(d < 9, y*(1-k)+k*np.where(S > .25, np.maximum(np.minimum(y, S+.5+(d-2)*.2), S+.12), np.minimum(y, S+.5+(d-2)*.2)), y); y = np.where(d < 9, np.minimum(y, S-.55+np.maximum(d-1.2+n2, 0)*.62), y)
    return y
def falls_ground(x, z, y):
    """Only the points near the falls and the brook are worked on, the rest of the country stays as it is."""
    k = (x > 95) & (x < 205) & (z > 195) & (z < 352)
    if not k.any(): return y
    y = np.array(y, float); y[k] = _falls(x[k], z[k], y[k]); return y
def natural(x, z):
    """Rolling land with the river, the hill of the post station and the castle rock, before anybody built here."""
    x, z = np.asarray(x, float), np.asarray(z, float); r = np.hypot(x, z); d = RIVER.near(x, z)[0]
    y = 5.2+13*(nfbm(x/260+3, z/260, 0, 4, 3)-.5)+34*smooth(700, 1900, np.hypot(x, z-300))*nfbm(x/700+1, z/700, 0, 4, 9)
    y = y+26*smooth(140, 460, -x)*smooth(60, 420, z+x*.2)*nfbm(x/240, z/240, 0, 3, 8)+22*smooth(430, 760, z)*nfbm(x/210+9, z/210, 0, 3, 18)+14*smooth(230, 420, x)*smooth(200, 420, z)*nfbm(x/180, z/180, 0, 3, 28)
    y = np.maximum(y, 1.1+.35*(y-1.1)); y = y+36.5*np.exp(-((x+6)/78)**2-(np.where(z > -4, z+4, 0)/50)**2)+1.3*(nfbm(x/24, z/24, 0, 3, 5)-.5)*smooth(6, 30, r)
    q = np.hypot(x-MOOR[0], z-MOOR[1])*(1+.35*(nfbm(x/50, z/50, 0, 2, 31)-.5)); mo = smooth(84, 56, q); y = y*(1-mo)+mo*(.35+2.4*(nfbm(x/13, z/13, 0, 3, 33)-.52))
    t = smooth(78, 58, town_d(x, z)); y = y*(1-t)+t*(town_y(x, z)+.25*(nfbm(x/14, z/14, 0, 2, 41)-.5))
    # The rock of the castle: buttresses and gullies running down, a few broken ledges, scree at the foot.
    c = np.hypot(x-CH[0], (z-CH[1])*1.03); an = np.arctan2(x-CH[0], z-CH[1]); near = c < 110; rib = np.abs(nfbm(np.cos(an)*4.2+x/60, np.sin(an)*4.2+z/60, 0, 3, 2)-.5)*2; cg = c+15*(rib-.45)*smooth(40, 58, c)+7*(nfbm(x/19, z/19, 0, 3, 6)-.5)*smooth(40, 52, c); k = .80*smooth(74, 44, cg)+.20*smooth(94, 60, cg)
    q = k*4.2+nfbm(x/30, z/30, 0, 3, 7)*2.6; led = (np.floor(q)+smooth(.45, .95, q % 1)-nfbm(x/30, z/30, 0, 3, 7)*2.6)/4.2; k = np.where(k < 1, np.clip(k+(led-k)*.55*smooth(.05, .3, k)*smooth(1, .85, k), 0, 1), 1); y = y+(CASTLE_Y-y)*k+(5.*(nfbm(x/9, z/9, 0, 4, 4)-.5)+2.2*(nfbm(x/3.2, z/3.2, 0, 2, 14)-.5))*smooth(92, 74, c)*smooth(42, 52, c)
    return y+(np.minimum(y, -2.8+np.maximum(d-10, 0)*.42*(1+.35*(nfbm(x/18, z/18, 0, 2, 1)-.5)))-y)*smooth(95, 30, d)
def _profile(r):
    L = r['line']; g = r['grade']; y = natural(L.P[:, 0], L.P[:, 1])
    for cx, cz, a, b, h in SITES: k = smooth(b, a, np.hypot(L.P[:, 0]-cx, L.P[:, 1]-cz)); y = y+((site_y(cx, cz) if h is None else h)-y)*k
    if r['pin0'] is not None: y[0] = r['pin0']
    if r['pin1'] is not None: y[-1] = r['pin1']
    D = np.abs(L.s[:, None]-L.s[None]); lo = (y[None]-g*D).max(1); hi = (y[None]+g*D).min(1); y = (lo+hi)/2; f = gaussian_filter1d(y, 7, mode='nearest')
    for e, p in ((0, r['pin0']), (-1, r['pin1'])):
        if p is not None: f = f+(p-f[e])*np.exp(-(np.abs(L.s-L.s[e])/9)**2)
    for e, p in ((0, r['pin0']), (-1, r['pin1'])):
        if p is not None: q = np.maximum(np.abs(L.s-L.s[e])-1, 0)*(g+.03); f = np.clip(f, p-q, p+q)
    return f
@lru_cache(None)
def site_y(cx, cz): a = np.linspace(0, 2*pi, 24); return float(natural(cx+np.cos(a)*9, cz+np.sin(a)*9).mean())
_ready = False
def _init():
    """Heights along the roads. A road that starts on another one takes over its height."""
    global _ready
    if _ready: return
    _ready = True; done = []; p = BROOK['line'].P; g = height_(p[:, 0], p[:, 1]); y = np.minimum.accumulate(np.minimum(g-.5, FALLS['y2'])); y = np.maximum(gaussian_filter1d(y, 5, mode='nearest'), .02); y = np.minimum(np.minimum.accumulate(y), FALLS['y2']-.02); BROOK['y'] = y
    for n, r in ROADS.items():
        for e in ('pin0', 'pin1'):
            p = r['line'].P[0 if e == 'pin0' else -1]
            for m in done:
                q = ROADS[m]; d, s = q['line'].near(p[:1], p[1:])
                if r[e] is None and d[0] < 3: r[e] = float(np.interp(s[0], q['line'].s, q['y']))
        r['y'] = _profile(r); done.append(n)
def height_(x, z):
    y = natural(x, z)
    for cx, cz, a, b, h in SITES: d = np.hypot(x-cx, z-cz); k = smooth(b, a, d); y = y+((site_y(cx, cz) if h is None else h)-y)*k
    return y
def height(x, z):
    """Final ground."""
    _init(); x, z = np.asarray(x, float), np.asarray(z, float); y = natural(x, z)
    for cx, cz, a, b, h in SITES: d = np.hypot(x-cx, z-cz); k = smooth(b, a, d); y = y+((site_y(cx, cz) if h is None else h)-y)*k
    W = np.zeros(x.shape); V = np.zeros(x.shape); K = np.zeros(x.shape)
    for r in ROADS.values():
        d, s = r['line'].near(x, z); k = smooth(r['w']+r['soft'], r['w']+.5, d); h = np.interp(s, r['line'].s, r['y']); w = k**2+1e-9; V += w*h; W += w; K = np.maximum(K, k)
    y = y*(1-K)+K*V/np.maximum(W, 1e-9); y = falls_ground(x, z, y); l = np.stack([x-MILL[0], z-MILL[1]], -1) @ rot(MILLYAW); race = smooth(-4.6, -5.4, l[..., 1])*smooth(-15, -12, l[..., 1])*smooth(7.5, 5., np.abs(l[..., 0])); y = y+(np.minimum(y, -1.5)-y)*race; b = under_bridge(x, z); return np.where(b > 0, np.minimum(y, y*(1-b)+b*(-2.8+np.maximum(RIVER.near(x, z)[0]-10, 0)*.42)), y)
def under_bridge(x, z):
    """Close to the crossing the road runs on the bridge, the ground below keeps the bed of the river."""
    q = (np.stack([x, z], -1)-BRIDGE); a = np.abs(q @ BDIR); return smooth(BHALF-1.5, BHALF-5, a)*(np.abs(q @ np.array([BDIR[1], -BDIR[0]])) < 40)
def Y(x, z): return float(height(np.array([float(x)]), np.array([float(z)]))[0])

# ---------------------------------------------------------------- fields and woods
def fieldid(x, z):
    a = .5; u, v = x*math.cos(a)+z*math.sin(a), -x*math.sin(a)+z*math.cos(a); w = 74.; q = np.floor(u/w); s = (v+13*np.sin(q*5))/118; return q*7+np.floor(s)*13, np.minimum(.5-np.abs((u/w) % 1-.5), (.5-np.abs(s % 1-.5))*118/74)*74   # number of the field, metres to its edge
def roads_d(x, z, names=None):
    b = np.full(np.shape(x), 1e9)
    for n, r in ROADS.items():
        if names is None or n in names: b = np.minimum(b, r['line'].near(x, z)[0]-r['w'])
    return b
def crop(x, z):
    """0 none, 1 wheat, 2 dark earth, 3 clover. Second value: metres to the edge of the field."""
    i, e = fieldid(x, z); k = np.array([1, 2, 3, 1, 1, 3, 2, 1, 0, 1])[(vnoise(i*1.7+.5, i*.31)*997).astype(int) % 10]; d = RIVER.near(x, z)[0]
    lim = np.minimum.reduce([e-1.3, town_d(x, z)-88, np.hypot(x-CH[0], z-CH[1])-112, d-34, np.hypot(x-MOOR[0], z-MOOR[1])-92, roads_d(x, z)-1.6, BROOK['line'].near(x, z)[0]-6, np.hypot(x-put(CH, FALLYAW, 0, 70)[0], z-put(CH, FALLYAW, 0, 70)[1])-24]+[np.hypot(x-c[0], z-c[1])-c[3] for c in SITES]); lim = np.minimum(lim, np.where(z < 60, (np.hypot(x+6, (z+4)*1.3)-118), 99)); lim = np.minimum(lim, (430-z)); ok = nfbm(x/420+5, z/420, 0, 2, 6) > .36; return np.where((lim > 0) & ok, k, 0), lim
def wood(x, z):
    """Density of the forest 0..1: Whisper Wood in the north-west, groves elsewhere."""
    f = nfbm(x/120+2, z/120, 0, 4, 12); w = smooth(-.09, .09, f-.60+.42*smooth(10, -70, x-.12*(z-430))*smooth(425, 500, z)-.30*smooth(120, 60, np.hypot(x-60, z-330)-60)+.5*smooth(380, 520, np.hypot(x, (z-370)*.85))+.35*smooth(-40, -90, z))
    keep = np.minimum.reduce([town_d(x, z)-80, np.hypot(x-CH[0], z-CH[1])-92, RIVER.near(x, z)[0]-24, np.hypot(x-MOOR[0], z-MOOR[1])-86, roads_d(x, z)-2.4, BROOK['line'].near(x, z)[0]-5]+[np.hypot(x-c[0], z-c[1])-c[2]-3 for c in SITES]); hill = np.where((z < 80) & (z > -60), np.hypot((x+4)/1.1, (z+4)/1.2)-62, 99); c, e = crop(x, z); return w*smooth(0, 5, np.minimum(keep, hill))*(c == 0)*smooth(120, 60, 0*x)
