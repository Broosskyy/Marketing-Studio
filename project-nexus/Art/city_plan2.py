"""Plan of the V2 districts around the old core (plan coordinates, x east, y north, metres).

Five islands grow out of the core, joined by bridges: old town, station quarter, Saltgate harbour, the Works, the tech quarter.
The ground is a piecewise linear height field on a fixed grid, so street pieces cut from it never leave cracks.
"""
import math
import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

import city_plan as C

G, SEA = C.G, C.SEA
TOP = (-412, 112, 18.0)          # summit of the old town hill
CELL = 6.0                       # grid of the height field


def spline(points, closed=False, step=3.0):
    """Catmull-Rom curve through the points, resampled to about `step` metres."""
    P = [np.array(p, float) for p in points]
    n = len(P)
    if n == 2:
        return [tuple(P[0]), tuple(P[1])]
    at = (lambda i: P[i % n]) if closed else (lambda i: P[i] if 0 <= i < n else (2*P[0]-P[1] if i < 0 else 2*P[-1]-P[-2]))
    out = []
    for i in range(n if closed else n-1):
        a, b, c, d = at(i-1), at(i), at(i+1), at(i+2)
        k = max(1, int(np.linalg.norm(c-b)//step))
        for t in np.arange(k)/k:
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed:
        out.append(P[-1])
    return [tuple(p) for p in out]


def area(points):
    return Polygon(spline(points, True, 8)).buffer(0)


def obox(x, y, w, d, yaw=0):
    """Rectangle with its centre at (x, y), turned clockwise by yaw."""
    return affinity.translate(affinity.rotate(sbox(-w/2, -d/2, w/2, d/2), -yaw, origin=(0, 0)), x, y)


# ---------------------------------------------------------------- bridges: name -> (x, y, yaw, spans). yaw is the direction of travel.
BR2 = {}


def _bridge(name, x0, y0, yaw, spans=1):
    a = math.radians(yaw)
    d = np.array([math.sin(a), math.cos(a)])
    BR2[name] = dict(p0=np.array([x0, y0], float), d=d, yaw=yaw, spans=spans, p1=np.array([x0, y0], float)+d*20*spans)


_bridge('west', -246, -16, 270)
_bridge('south', 0, -246, 180)
_bridge('south2', 104, -246, 180)
_bridge('southwest', -231, -231, 225)
_bridge('southeast', 231, -231, 135)
_bridge('east', 246, -13, 90)
_bridge('oldtown_station', -386, -64, 180, 2)
_bridge('tech_works', 398, -66, 180, 2)
_bridge('harbour_station', -214, -297, 270, 2)
_bridge('harbour_works', 214, -312, 90, 2)
DECK_W = 24.0
DECKS = {k: obox(*((b['p0']+b['p1'])/2), DECK_W, 20*b['spans'], b['yaw']) for k, b in BR2.items()}


def _abut(k, end, l=9):
    """Solid ground behind one end of a bridge."""
    b = BR2[k]
    c = b['p1']+b['d']*l/2 if end else b['p0']-b['d']*l/2
    return obox(*c, DECK_W+1.2, l, b['yaw'])


def _far(k, end, l=60):
    """Water side of a bridge end: removed from the island so that the edge is straight."""
    b = BR2[k]
    c = b['p1']-b['d']*l/2 if end else b['p0']+b['d']*l/2
    return obox(*c, DECK_W+1.2, l, b['yaw'])


# ---------------------------------------------------------------- islands
ISLE = dict(
    oldtown=area([(-266, -58), (-265, 30), (-265, 120), (-268, 200), (-292, 238), (-340, 262), (-400, 268), (-460, 250), (-512, 208), (-542, 150), (-550, 90), (-538, 30), (-507, -22), (-455, -54), (-400, -66), (-330, -66)]),
    station=area([(-268, -118), (-267, -190), (-262, -262), (-256, -300), (-280, -352), (-330, -392), (-400, -404), (-470, -386), (-522, -332), (-542, -260), (-532, -190), (-492, -132), (-420, -106), (-340, -106)]),
    harbour=unary_union([sbox(-212, -404, 212, -266).buffer(-8).buffer(8), sbox(-196, -452, -172, -400), sbox(-60, -486, -28, -400), sbox(60, -486, 92, -400), sbox(178, -470, 212, -400)]),
    works=area([(268, -114), (268, -200), (264, -262), (256, -312), (262, -366), (300, -408), (360, -424), (430, -412), (500, -372), (540, -304), (546, -222), (530, -152), (480, -114), (400, -106), (330, -108)]),
    tech=area([(266, -56), (266, 60), (267, 150), (280, 214), (322, 246), (390, 256), (460, 238), (520, 196), (550, 130), (550, 50), (526, -16), (470, -54), (400, -66), (330, -64)]),
)
for _i, _e in (('oldtown', [('west', 1), ('oldtown_station', 0)]), ('station', [('southwest', 1), ('oldtown_station', 1), ('harbour_station', 1)]), ('harbour', [('south', 1), ('south2', 1), ('harbour_station', 0), ('harbour_works', 0)]), ('works', [('southeast', 1), ('tech_works', 1), ('harbour_works', 1)]), ('tech', [('east', 1), ('tech_works', 0)])):
    g = ISLE[_i]
    for _k, _s in _e:
        g = g.union(_abut(_k, _s)).difference(_far(_k, _s))
    g = max(C._parts(g), key=lambda q: q.area)
    ISLE[_i] = Polygon(g.exterior).simplify(.25)


def _shape(isle, add=(), cut=()):
    g = unary_union([ISLE[isle]]+list(add))
    for c in cut:
        g = g.difference(c)
    ISLE[isle] = Polygon(max(C._parts(g), key=lambda q: q.area).exterior).simplify(.25)


_shape('oldtown', [area([(-520, 40), (-566, 58), (-584, 92), (-560, 118), (-520, 124)]), area([(-470, 230), (-490, 262), (-458, 288), (-424, 262)])], [area([(-560, 176), (-522, 170), (-506, 196), (-520, 226), (-556, 236)]), area([(-480, -70), (-462, -44), (-440, -48), (-436, -70)])])
_shape('station', [area([(-520, -330), (-566, -352), (-552, -376), (-500, -366)])], [area([(-575, -300), (-530, -296), (-519, -266), (-528, -236), (-575, -228)]), area([(-330, -410), (-316, -372), (-296, -366), (-278, -390)])])
_shape('works', [sbox(500, -318, 572, -296), sbox(300, -446, 322, -396)], [sbox(392, -440, 420, -402), sbox(524, -262, 560, -236)])
_shape('tech', [area([(500, 190), (540, 214), (566, 196), (560, 170), (530, 150)])], [area([(400, 270), (412, 236), (440, 226), (462, 240), (470, 270)]), area([(570, 20), (536, 28), (532, 46), (570, 60)])])
LAND2 = unary_union(list(ISLE.values()))
OWNER = dict(west='oldtown', south='harbour', south2='harbour', southwest='station', southeast='works', east='tech', oldtown_station='oldtown', tech_works='tech', harbour_station='harbour', harbour_works='harbour')   # which island carries the bridge deck

# ---------------------------------------------------------------- places with a fixed position: name -> (x, y, yaw, width, depth, z)
PLACE = dict(
    customs_house=(-150, -374, 0, 36, 22, 0.0),
    post_office=(-415, 112, 90, 44, 40, 18.0),
    cistern_house=(-418, 24, 0, 13, 13, None),
    tea_house=(-310, 59, 0, 14, 13, 2.6),
    station_hall=(-345, -206, 180, 64, 30, 1.2),
    tenement=(-372, -306, 90, 16, 15, None),
    research_lab=(405, 40, 0, 30, 24, 5.6),
    tech_dome=(405, 142, 180, 44, 44, 5.6),
    foundry=(436, -268, 270, 56, 30, 1.0),
)
# ---------------------------------------------------------------- streets: name -> (points, width, sidewalk, kind, district)
ST = {}


def street(name, pts, w, s, kind='road', isle='', closed=False):
    P = spline(pts, closed)
    ST[name] = dict(line=LineString(P+P[:1] if closed else P), w=w, s=s, kind=kind, isle=isle, closed=closed)


# old town
street('hill_ring', [(-292, -18), (-350, -34), (-420, -24), (-482, 14), (-512, 84), (-492, 160), (-440, 212), (-366, 226), (-308, 200), (-287, 140), (-282, 60)], 7.4, 1.7, 'road', 'oldtown', True)
street('west_in', [(-246, -16), (-266, -16), (-280, -16.5), (-294, -19)], 9, 3, 'road', 'oldtown')
street('old_south', [(-386, -104), (-386, -64), (-386, -46), (-388, -32)], 9.4, 3.2, 'road', 'oldtown')
street('spiral', [(-352, -32), (-370, 0), (-352, 30), (-340, 60), (-337, 100), (-347, 140), (-372, 168), (-412, 178), (-448, 168), (-470, 140), (-477, 108), (-467, 76), (-440, 57), (-408, 54), (-382, 66), (-370, 90)], 4.6, 0, 'lane', 'oldtown')
street('lamp_stair', [(-288, 94), (-310, 94), (-326, 94), (-345, 99), (-368, 108)], 4.8, 0, 'lane', 'oldtown')
street('well_lane', [(-450, -8), (-444, 20), (-440, 57)], 3.6, 0, 'lane', 'oldtown')
street('cistern_lane', [(-444, 22), (-434, 34), (-418, 38), (-404, 36)], 3.6, 0, 'lane', 'oldtown')
street('west_stair', [(-511, 90), (-494, 100), (-477, 108)], 3.8, 0, 'lane', 'oldtown')
street('north_stair', [(-404, 221), (-410, 200), (-412, 178)], 3.8, 0, 'lane', 'oldtown')
street('rope_lane', [(-300, 180), (-322, 158), (-347, 140)], 3.4, 0, 'lane', 'oldtown')
street('bell_lane', [(-284, 24), (-306, 27), (-330, 27), (-352, 30)], 3.6, 0, 'lane', 'oldtown')
street('salt_lane', [(-493, 32), (-480, 52), (-467, 76)], 3.4, 0, 'lane', 'oldtown')
street('high_lane', [(-392, 176), (-388, 156), (-384, 134)], 3.4, 0, 'lane', 'oldtown')
# station quarter
street('station_road', [(-231, -231), (-245.14, -245.14), (-262, -258), (-298, -276), (-345, -282), (-400, -270), (-440, -232), (-446, -180), (-424, -140), (-392, -122), (-386, -104)], 9.4, 3.2, 'road', 'station')
street('harbour_link', [(-254, -297), (-276, -291), (-298, -276)], 10, 3.2, 'road', 'station')
street('crescent', [(-345, -282), (-348, -318), (-372, -354), (-424, -368), (-476, -338), (-500, -284), (-494, -222), (-470, -190), (-446, -180)], 7.4, 2.4, 'road', 'station')
street('garden_row', [(-400, -270), (-408, -300), (-430, -318), (-452, -306), (-462, -270), (-452, -240), (-440, -232)], 6, 2, 'road', 'station')
street('north_row', [(-424, -140), (-370, -146), (-320, -140), (-290, -160), (-284, -204), (-290, -240), (-298, -276)], 7.4, 2.4, 'road', 'station')
# harbour
street('harbour_road', [(-254, -297), (-234, -297), (-214, -297), (-160, -304), (-80, -299), (0, -302), (70, -308), (140, -304), (214, -312), (234, -312), (254, -312)], 10, 3.2, 'road', 'harbour')
street('harbour_ave', [(0, -246), (0, -266), (0, -302)], 10, 3.4, 'road', 'harbour')
street('harbour_two', [(104, -246), (104, -266), (106, -286), (104, -306)], 9, 3, 'road', 'harbour')
street('quay_lane', [(-86, -300), (-84, -340), (-80, -386), (-20, -390), (40, -388), (110, -390), (150, -376), (158, -340), (156, -305)], 6.4, 1.6, 'road', 'harbour')
# the Works
street('works_road', [(254, -312), (290, -316), (330, -306), (362, -276), (382, -232), (394, -180), (398, -140), (398, -106)], 10, 2.8, 'road', 'works')
street('works_in', [(231, -231), (245.14, -245.14), (268, -258), (310, -272), (350, -290)], 9.4, 2.8, 'road', 'works')
street('furnace_loop', [(382, -232), (430, -222), (482, -236), (506, -280), (490, -334), (440, -374), (380, -378), (336, -350), (330, -306)], 8, 2.2, 'road', 'works')
street('coal_lane', [(394, -180), (440, -172), (492, -186), (482, -236)], 7, 2, 'road', 'works')
# tech quarter
street('tech_road', [(246, -13), (266, -13), (300, -14), (350, -20), (398, -18)], 10, 3.2, 'road', 'tech')
street('tech_south', [(398, -106), (398, -66), (398, -44), (398, -18)], 10, 2.8, 'road', 'tech')
street('tech_ring', [(398, -18), (456, 4), (498, 60), (494, 130), (448, 184), (372, 200), (310, 168), (292, 100), (304, 34), (326, -17)], 8.6, 3, 'road', 'tech')

SQUARES = dict(   # open places: polygon, level, district
    weighhouse=(sbox(-325, 67, -295, 119).buffer(-3).buffer(3), 2.6, 'oldtown'),
    forecourt=(sbox(-394, 88, -364, 136).buffer(-5).buffer(5), 18.0, 'oldtown'),
    postpad=(sbox(-442, 84, -390, 140), 18.0, 'oldtown'),
    kettle=(Point(-360, 6).buffer(12), None, 'oldtown'),
    station_square=(Polygon([(-392, -260), (-300, -262), (-306, -224), (-384, -224)]), 1.2, 'station'),
    station_pad=(sbox(-392, -224, -298, -172), 1.2, 'station'),
    customs_yard=(sbox(-200, -390, -104, -314), 0.0, 'harbour'),
    fishmarket=(sbox(100, -372, 146, -326), 0.0, 'harbour'),
    foundry_yard=(sbox(398, -330, 420, -230).union(sbox(398, -330, 470, -300)), 1.0, 'works'),
    foundry_pad=(sbox(418, -300, 456, -236), 1.0, 'works'),
    tech_plaza=(Point(405, 90).buffer(28), 5.6, 'tech'),
    tech_pad=(sbox(380, 24, 430, 170), 5.6, 'tech'),
)
PARKS = dict(crescent_park=(Polygon([(-484, -300), (-468, -326), (-458, -300), (-470, -266), (-460, -238), (-480, -210), (-488, -250)]), 'station'), garden_oval=(Point(-430, -276).buffer(18), 'station'), tech_garden=(Polygon([(440, 40), (470, 50), (480, 100), (466, 140), (444, 130)]), 'tech'), mole_garden=(sbox(180, -462, 208, -420), 'harbour'), works_green=(Polygon([(300, -160), (340, -140), (372, -150), (366, -200), (330, -240), (296, -220)]), 'works'), cliff_garden=(Polygon([(-536, 60), (-530, 130), (-522, 130), (-526, 60)]), 'oldtown'))


def _u(l):
    return unary_union(l) if l else Polygon()


def carriage(isle):
    return _u([s['line'].buffer(s['w']/2, cap_style=2, join_style=1, quad_segs=8) for s in ST.values() if s['isle'] == isle and s['kind'] == 'road']).buffer(4, 8).buffer(-4, 8)


def kerbs(isle):
    return _u([s['line'].buffer(s['w']/2+s['s'], cap_style=2, join_style=1, quad_segs=8) for s in ST.values() if s['isle'] == isle and s['kind'] == 'road'])


def lanes(isle):
    return _u([s['line'].buffer(s['w']/2, cap_style=2, join_style=1, quad_segs=6) for s in ST.values() if s['isle'] == isle and s['kind'] == 'lane'])


def ground(isle):
    """Everything one can stand on: the island and the bridge decks it carries."""
    return unary_union([ISLE[isle]]+[DECKS[k] for k, v in OWNER.items() if v == isle])


def squares(isle):
    return _u([q[0] for q in SQUARES.values() if q[2] == isle])


# ---------------------------------------------------------------- heights
def ss(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def _noise(x, y, s, k):
    return np.sin(x/s+k)*np.cos(y/s*1.13-k*1.7)*.6+np.sin((x+y)/s*.71+k*2.3)*.4


def _hill(isle, x, y):
    """Smooth relief before streets and squares press their level into it."""
    P = shapely.points(x, y)
    coast = shapely.distance(ISLE[isle].exterior, P)
    if isle == 'oldtown':
        d = np.hypot(x-TOP[0], y-TOP[1])
        base = 1.4+1.1*_noise(x, y, 60, 1)+1.2*ss(-330, -500, x)
        return (base+(TOP[2]-1.4)*(1-ss(38, 106, d)))*ss(2, 34, coast)
    if isle == 'station':
        return (1.1+1.1*_noise(x, y, 48, 2)+3.2*ss(-420, -510, x))*ss(4, 34, coast)
    if isle == 'works':
        return (.9+.5*_noise(x, y, 52, 4))*ss(6, 34, coast)
    if isle == 'tech':
        return (1.2+.6*_noise(x, y, 55, 3)+4.6*ss(16, 78, coast))*ss(2, 34, coast)
    return np.zeros(len(x))


def _grid(isle):
    x0, y0, x1, y1 = ISLE[isle].buffer(CELL*9).bounds
    i0, j0, i1, j1 = math.floor(x0/CELL), math.floor(y0/CELL), math.ceil(x1/CELL), math.ceil(y1/CELL)
    gx, gy = np.meshgrid(np.arange(i0, i1+1)*CELL, np.arange(j0, j1+1)*CELL)
    x, y = gx.ravel().astype(float), gy.ravel().astype(float)
    P = shapely.points(x, y)
    H = _hill(isle, x, y)
    pads = [(q[0], q[1]) for q in SQUARES.values() if q[2] == isle]+[(obox(p[0], p[1], p[3], p[4], p[2]), p[5]) for p in PLACE.values() if ISLE[isle].contains(Point(p[0], p[1]))]
    pads = [(g, float(_hill(isle, np.array([g.centroid.x]), np.array([g.centroid.y]))[0]) if z is None else z) for g, z in pads]
    # streets: level across, gentle along
    W, S = np.zeros(len(x)), np.zeros(len(x))
    for st in ST.values():
        if st['isle'] != isle:
            continue
        l = st['line']
        n = max(8, int(l.length/3))
        c = np.array([l.interpolate(k/(n-1), True).coords[0] for k in range(n)])
        z = _hill(isle, c[:, 0], c[:, 1])
        cp = shapely.points(c)
        for g, v in pads:
            t = 1-ss(0, 8, shapely.distance(g, cp))
            z = z*(1-t)+v*t
        m = 13 if st['kind'] == 'road' else 5
        k = np.hanning(2*m+1)
        k /= k.sum()
        z = np.convolve(np.concatenate([z[-m-1:-1], z, z[1:m+1]]) if st['closed'] else np.pad(z, m, mode='edge'), k, 'valid')
        for b in DECKS.values():      # bridges end at street level
            t = 1-ss(1, 26, shapely.distance(b, cp))
            z = z*(1-t)
        d = shapely.distance(l, P)
        s = shapely.line_locate_point(l, P)/l.length*(n-1)
        zz = np.interp(s, range(n), z)
        r = st['w']/2+st['s']
        w = (1-ss(r+1, r+(13 if st['kind'] == 'road' else 8), d))*(1 if st['kind'] == 'road' else .7)
        w = w/np.maximum(d, 2)
        W += w
        S += w*zz
        far = 1-ss(r+1, r+(13 if st['kind'] == 'road' else 8), d)
        H = H*(1-far)+np.where(W > 0, S/np.maximum(W, 1e-9), H)*far
    for g, v in pads:
        t = 1-ss(.5, 13, shapely.distance(g, P))
        H = H*(1-t)+v*t
    for b in DECKS.values():
        t = 1-ss(3, 14, shapely.distance(b, P))
        H = H*(1-t)
    return i0, j0, H.reshape(gx.shape)


_G = {}


def grid(isle):
    if isle not in _G:
        _G[isle] = _grid(isle)
    return _G[isle]


def isle_of(x, y):
    p = Point(x, y)
    for k, g in ISLE.items():
        if g.distance(p) < .5:
            return k
    return None


def Z(x, y, isle=None):
    """Exact height of the street level surface (kerbs and pavements lie G above it)."""
    isle = isle or isle_of(x, y)
    if not isle:
        return 0.0
    i0, j0, H = grid(isle)
    u, v = x/CELL-i0, y/CELL-j0
    i, j = min(max(int(math.floor(u)), 0), H.shape[1]-2), min(max(int(math.floor(v)), 0), H.shape[0]-2)
    a, b = u-i, v-j
    z00, z10, z01, z11 = H[j, i], H[j, i+1], H[j+1, i], H[j+1, i+1]
    return float(z00+(z10-z00)*a+(z11-z10)*b if a >= b else z00+(z11-z01)*a+(z01-z00)*b)


# ---------------------------------------------------------------- elevated rail, second line
RAIL2 = spline([(-470, -186), (-440, -183), (-345, -183), (-312, -186), (-284, -206), (-262, -240), (-232, -268), (-190, -280), (-100, -281), (0, -280), (100, -281), (190, -284), (240, -290), (290, -290), (326, -268), (344, -226), (352, -170), (354, -90), (350, -20), (346, 40), (344, 104)], False, 4)
RAIL_Z = 11.0
RAIL2_LINE = LineString(RAIL2)


def rail_loop(parts=False):
    """Both directions of the second line as one closed curve with turning loops at the ends."""
    a = list(RAIL2_LINE.parallel_offset(3.4, 'left', join_style=1).coords)
    b = list(RAIL2_LINE.parallel_offset(3.4, 'right', join_style=1).coords)
    if Point(a[0]).distance(Point(RAIL2[0])) > 9:
        a = a[::-1]
    if Point(b[0]).distance(Point(RAIL2[0])) > 9:
        b = b[::-1]

    def bulb(p, q, r=11):
        """Balloon from p to q around the end of the line."""
        p, q = np.array(p), np.array(q)
        m = (p+q)/2
        s = (q-p)/np.linalg.norm(q-p)
        o = np.array([-s[1], s[0]])
        inside = np.array(RAIL2_LINE.interpolate(.5, True).coords[0])
        o = o if o@(m-inside) > 0 else -o
        c = m+o*18
        return [tuple(c+r*(-math.cos(t)*s+math.sin(t)*o)) for t in np.linspace(-.55, math.pi+.55, 14)]
    if parts:
        return dict(rail2_end_a=spline([b[0]]+bulb(b[0], a[0])+[a[0]], False, 3), rail2_end_b=spline([a[-1]]+bulb(a[-1], b[-1])+[b[-1]], False, 3))
    return spline(a+bulb(a[-1], b[-1])+b[::-1]+bulb(b[0], a[0]), True, 4)


def rail_bulbs():
    """Single track turning loops at both ends."""
    return rail_loop(True)


# ---------------------------------------------------------------- chase: closed road route through core, harbour, Works and tech quarter
def chase():
    lp = LineString(C.LOOP+C.LOOP[:1])
    s0, s1 = lp.project(Point(150, -20)), lp.project(Point(0, -200))
    a = [lp.interpolate(s).coords[0] for s in np.arange(s0+14, s1-13, 5)]
    h, w, t = ST['harbour_road']['line'], ST['works_road']['line'], ST['tech_road']['line']
    sub = lambda l, p, q, e=5: [l.interpolate(d).coords[0] for d in (np.arange(l.project(Point(p)), l.project(Point(q)), e) if l.project(Point(q)) > l.project(Point(p)) else np.arange(l.project(Point(p)), l.project(Point(q)), -e))]
    p = a+[(0, -214), (0, -230), (0, -246), (0, -266), (0, -288)]+sub(h, (14, -302), (214, -312))+[(234, -312)]+sub(w, (254, -312), (398, -106))+[(398, -86), (398, -66), (398, -48), (397, -32)]+sub(t, (384, -19), (266, -13))+[(256, -13), (246, -13), (224, -13), (200, -13.4), (176, -14.2), (164, -17)]
    return spline(p, True, 6)


CHASE = chase()
