"""Ground of the V2 districts: streets, lanes with steps, squares, parks and quay walls, cut from one height field.

Every piece is split along the triangles of the height grid in city_plan2, so neighbouring pieces meet exactly.
Run: python city_ground2.py [district ...]
"""
import sys

from city_lib import *
import city_plan2 as P
from city_plan2 import C, CELL, G, SEA

CHUNK = 114.0
LOOK = dict(      # materials per district: rest, pavement, lane, square, joint lines, quay wall, coping
    oldtown=('paving_dark', 'paving', 'cobble', 'paving', 'limestone_dark', 'limestone_dark', 'limestone_dark'),
    station=('paving', 'paving', 'cobble', 'paving', 'limestone', 'limestone', 'limestone_dark'),
    harbour=('concrete', 'paving', 'cobble', 'paving_dark', 'curb', 'limestone', 'limestone_dark'),
    works=('concrete', 'concrete', 'cobble', 'concrete', 'steel_dark', 'concrete', 'curb'),
    tech=('paving', 'paving', 'cobble', 'limestone', 'ceramic_teal', 'concrete', 'curb'),
)


def paint(isle, road):
    """Lane dashes, edge lines and crossings of a district as one polygon set."""
    out, keep = [], []
    S = [s for s in P.ST.values() if s['isle'] == isle and s['kind'] == 'road']
    for i, a in enumerate(S):
        for b in S[:i]:
            q = a['line'].intersection(b['line'].buffer(.5))
            if not q.is_empty:
                keep.append(q.centroid.buffer(max(a['w'], b['w'])/2+9))
    for s in S:
        l = s['line']
        d = 0
        while d < l.length-2:
            out.append(shapely.ops.substring(l, d, d+2.6).buffer(.07, cap_style=2))
            d += 7
        if s['w'] > 9:
            out += [l.parallel_offset(s['w']/2-.5, k, join_style=1).buffer(.06, cap_style=2) for k in ('left', 'right')]
    lines = unary_union(out).difference(unary_union(keep)) if keep else unary_union(out)
    cross = []
    for k in keep:
        for s in S:
            q = s['line'].intersection(k.boundary)
            for p in (q.geoms if hasattr(q, 'geoms') else [q]):
                if p.geom_type != 'Point':
                    continue
                e = s['line'].project(p)
                a, b = s['line'].interpolate(max(0, e-.1)), s['line'].interpolate(min(s['line'].length, e+.1))
                t = np.array([b.x-a.x, b.y-a.y])
                t = t/max(np.linalg.norm(t), 1e-6)
                n = np.array([-t[1], t[0]])
                m = int((s['w']-.8)/1.0)
                for j in range(m):
                    c = np.array([p.x, p.y])+n*(j-(m-1)/2)
                    cross.append(Polygon([tuple(c+t*u*1.4+n*v*.26) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    return unary_union([lines]+cross).intersection(road)


def layers(isle, pits=()):
    """Partition of the walkable surface: material -> polygon, for street level and for pavement level."""
    rest, walkm, lanem, sqm, joint, _, _ = LOOK[isle]
    fix = lambda g: shapely.set_precision(g, .001)      # snapped coordinates keep the overlay robust
    surf = fix(P.ground(isle))
    road = fix(P.carriage(isle)).intersection(surf)
    mark = fix(paint(isle, road))
    top = surf.difference(road)
    kerb = road.buffer(.3, 8).difference(road).intersection(top)
    beds = unary_union([g[0] for g in P.PARKS.values() if g[1] == isle]+[Polygon()]).buffer(0)
    beds = fix(beds).intersection(top).difference(fix(P.kerbs(isle).buffer(.6)))
    edge = beds.buffer(.3, join_style=2).difference(beds).intersection(top).difference(kerb)
    pit = unary_union([sbox(x-.6, y-.6, x+.6, y+.6) for x, y in pits]+[Polygon()]).intersection(top).difference(unary_union([kerb, beds, edge]))
    ring = pit.buffer(.12, join_style=2).difference(pit).intersection(top).difference(unary_union([kerb, beds, edge]))
    used = unary_union([kerb, beds, edge, pit, ring])
    sq = P.squares(isle).intersection(top).difference(used)
    x0, y0, x1, y1 = surf.bounds
    lines = unary_union([sbox(x, y0, x+.18, y1) for x in np.arange(x0, x1, 7)]+[sbox(x0, y, x1, y+.18) for y in np.arange(y0, y1, 7)]).intersection(sq)
    border = sq.difference(sq.buffer(-.7, join_style=2))
    lines = unary_union([lines, border])
    used = unary_union([used, sq])
    lane = P.lanes(isle).intersection(top).difference(used)
    walk = P.kerbs(isle).intersection(top).difference(unary_union([used, lane]))
    band = road.buffer(1.5, 8).difference(road.buffer(1.3, 8)).intersection(walk)
    other = top.difference(unary_union([used, lane, walk]))
    coast = other.intersection(surf.boundary.buffer(4.2)).difference(surf.boundary.buffer(3.9)) if isle in ('harbour', 'works') else Polygon()
    green = Polygon()
    if isle in ('station', 'tech', 'oldtown'):      # the outer rim is planted, not paved
        green = other.intersection(P.ISLE[isle].boundary.buffer(9)).difference(P.ISLE[isle].boundary.buffer(2.4))
        green = unary_union([q for q in C._parts(green) if q.area > 60]+[Polygon()])
    low = {'asphalt': road.difference(mark), 'roadpaint': mark}
    hi = {}

    def put(m, g):
        hi[m] = unary_union([hi[m], g]) if m in hi else g
    put('curb', kerb)
    put('grass', beds.union(green))
    put('dirt', pit)
    put('iron_black', ring)
    put(joint, unary_union([lines, band, edge, coast]))
    put(sqm, sq.difference(lines))
    put(lanem, lane)
    put(walkm, walk.difference(band))
    put(rest, other.difference(unary_union([coast, green])))
    return low, hi, road


_T = {}


def cells(isle):
    """Triangles of the height grid that touch the district: (tree, triangles)."""
    if isle not in _T:
        i0, j0, H = P.grid(isle)
        g = P.ground(isle).buffer(.5)
        shapely.prepare(g)
        T = []
        for j in range(H.shape[0]-1):
            for i in range(H.shape[1]-1):
                x, y = (i+i0)*CELL, (j+j0)*CELL
                T += [Polygon([(x, y), (x+CELL, y), (x+CELL, y+CELL)]), Polygon([(x, y), (x+CELL, y+CELL), (x, y+CELL)])]
        T = np.array(T)
        T = T[shapely.intersects(g, T)]
        _T[isle] = (shapely.STRtree(T), T)
    return _T[isle]


def drape(m, isle, g, mat, up):
    """Triangulate an area on the height field."""
    if g.is_empty:
        return
    z = lambda x, y: P.Z(x, y, isle)+up
    if isle == 'harbour':
        m.flat(g, up, mat)
        return
    tree, T = cells(isle)
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.geom_type != 'Polygon' or p.area < 1e-3:
            continue
        k = tree.query(p, predicate='intersects')
        whole = shapely.contains_properly(p, T[k])
        for t in T[k[whole]]:
            m.raw([(x, y, z(x, y)) for x, y in list(t.exterior.coords)[:3]], [(0, 1, 2)], mat)
        for q in shapely.intersection(p, T[k[~whole]]):
            for w in C._parts(q):
                if w.area < 1e-4:
                    continue
                c = shapely.geometry.polygon.orient(w, 1)
                if len(c.interiors) == 0 and abs(c.convex_hull.area-c.area) < 1e-4:
                    v = list(c.exterior.coords)[:-1]
                    m.raw([(x, y, z(x, y)) for x, y in v], [tuple(range(len(v)))], mat)
                else:
                    m.flat(c, lambda x, y: z(x, y), mat)


def segments(isle, line):
    """Line split at the height grid, as point pairs."""
    out = []
    for l in (line.geoms if hasattr(line, 'geoms') else [line]):
        if l.geom_type != 'LineString' or l.is_empty:
            continue
        c = list(l.coords)
        for a, b in zip(c, c[1:]):
            if isle == 'harbour':
                out.append((a, b))
                continue
            a, b = np.array(a), np.array(b)
            ts = {0., 1.}
            d = b-a
            for k, v in ((0, d[0]), (1, d[1]), (2, d[0]-d[1])):
                s, e = (a[k], b[k]) if k < 2 else (a[0]-a[1], b[0]-b[1])
                if abs(v) > 1e-9:
                    lo, hi = sorted((s, e))
                    ts |= {(q*CELL-s)/v for q in range(math.ceil(lo/CELL), math.floor(hi/CELL)+1) if 1e-6 < (q*CELL-s)/v < 1-1e-6}
            ts = sorted(ts)
            out += [(tuple(a+d*u), tuple(a+d*v)) for u, v in zip(ts, ts[1:])]
    return out


def steps(m, isle, bx):
    """Visible steps on steep lanes. They lie on the sloped ground, which stays the collider."""
    for s in P.ST.values():
        if s['isle'] != isle or s['kind'] != 'lane':
            continue
        l = s['line']
        n = int(l.length/.45)
        w = s['w']/2-.25
        for i in range(n):
            a, b = l.interpolate(i/n, True), l.interpolate((i+1)/n, True)
            if not bx.contains(a):
                continue
            za, zb = P.Z(a.x, a.y, isle)+G, P.Z(b.x, b.y, isle)+G
            if abs(zb-za)/(l.length/n) < .15 or P.squares(isle).contains(a):
                continue
            t = np.array([b.x-a.x, b.y-a.y])
            t /= np.linalg.norm(t)
            if zb < za:
                t, a, b, za, zb = -t, b, a, zb, za
            nn = np.array([-t[1], t[0]])
            p = [(a.x+nn[0]*w*k, a.y+nn[1]*w*k) for k in (-1, 1)]
            q = [(b.x+nn[0]*w*k+t[0]*.03, b.y+nn[1]*w*k+t[1]*.03) for k in (-1, 1)]
            lo = min(P.Z(*p[0], isle), P.Z(*p[1], isle), za-G)+G-.12
            zt = zb+.015
            m.raw([(*p[0], lo), (*p[1], lo), (*p[1], zt), (*p[0], zt), (*q[1], zt), (*q[0], zt), (*q[0], lo), (*q[1], lo)],
                  [(0, 3, 2, 1), (3, 5, 4, 2), (0, 6, 5, 3), (1, 2, 4, 7)], 'limestone_dark')


def shore(m, isle, bx):
    """Quay wall with coping. Open at bridges, piers of the harbour keep a low edge only."""
    _, _, _, _, _, wall, cop = LOOK[isle]
    ring = shapely.geometry.polygon.orient(P.ISLE[isle], 1).exterior
    deck = unary_union(list(P.DECKS.values()))
    gap = unary_union([deck.buffer(.2)]+[sbox(*b) for b in QUAY_GAPS.get(isle, ())])
    for a, b in segments(isle, ring):
        mid = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
        if not bx.contains(mid):
            continue
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        if L < 1e-3:
            continue
        o = np.array([(b[1]-a[1])/L, -(b[0]-a[0])/L])
        za, zb = P.Z(*a, isle)+G, P.Z(*b, isle)+G
        prof = [(1.0, -9.5), (.45, SEA+.5), (.12, -1.1)]
        rows = [[(*(np.array(p)+o*d), z) for p in (a, b)] for d, z in prof]+[[(*a, za), (*b, zb)]]
        for r0, r1 in zip(rows, rows[1:]):
            m.raw([r0[0], r0[1], r1[1], r1[0]], [(0, 1, 2, 3)], wall)
        if deck.distance(mid) < .3 or gap.contains(mid):
            continue
        h = .5
        Pf = [(.10, -.02), (.10, h-.06), (.04, h), (-.40, h), (-.46, h-.06), (-.46, -.02)]
        rows = [[(*(np.array(a)+o*d), za+z), (*(np.array(b)+o*d), zb+z)] for d, z in Pf]
        for r0, r1 in zip(rows, rows[1:]):
            m.raw([r0[0], r0[1], r1[1], r1[0]], [(0, 1, 2, 3)], cop)
        for e in (0, 1):
            m.raw([r[e] for r in rows], [tuple(range(6))[::1 if e == 0 else -1]], cop)


QUAY_GAPS = dict(harbour=[(-198, -454, -170, -404.5), (-62, -488, -26, -404.5), (58, -488, 94, -404.5), (-214, -370, -206, -345)], works=[(298, -448, 324, -424), (520, -320, 574, -294)])


def build(isle, pits=()):
    """Export the chunks of a district. Returns [(model, x, y)] with the chunk origins."""
    low, hi, road = layers(isle, pits)
    surf = P.ground(isle)
    tot = sum(g.area for g in low.values())+sum(g.area for g in hi.values())
    print(isle, 'area check', round(tot), round(surf.area))
    x0, y0, x1, y1 = surf.bounds
    out = []
    for i in range(int((x1-x0)//CHUNK)+1):
        for j in range(int((y1-y0)//CHUNK)+1):
            X, Y = x0+i*CHUNK, y0+j*CHUNK
            bx = sbox(X, Y, X+CHUNK, Y+CHUNK)
            if surf.intersection(bx).area < 1:
                continue
            nx.reset()
            m = MB(0)
            cx, cy = round(X+CHUNK/2), round(Y+CHUNK/2)
            with m.at((-cx, -cy, 0)):
                for k, g in low.items():
                    drape(m, isle, g.intersection(bx), k, 0)
                for k, g in hi.items():
                    drape(m, isle, g.intersection(bx), k, G)
                for a, b in segments(isle, road.boundary.intersection(bx)):
                    L = math.hypot(b[0]-a[0], b[1]-a[1])
                    if L < 1e-4:
                        continue
                    n = (-(b[1]-a[1])/L*.05, (b[0]-a[0])/L*.05)
                    mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
                    if not surf.contains(Point(mid[0]-n[0], mid[1]-n[1])) or not surf.contains(Point(mid[0]+n[0], mid[1]+n[1])):
                        continue
                    if not road.contains(Point(mid[0]+n[0], mid[1]+n[1])):
                        a, b = b, a
                    za, zb = P.Z(*a, isle), P.Z(*b, isle)
                    m.raw([(*a, za), (*b, zb), (*b, zb+G), (*a, za+G)], [(0, 1, 2, 3)], 'curb')
                shore(m, isle, bx)
                deco = MB(0)
                deco.T = m.T
                steps(deco, isle, bx)
            n = f'isle_{isle}_{i}{j}'
            M = nx.Model(n)
            M.add(m.build(n, 20), n, collider='mesh', ao=False)
            if deco.F:
                M.add(deco.build(n+'_steps', 20), n+'_steps', ao=False)
            M.export('city', ao_rays=0)
            out.append((n, cx, cy))
    return out


def chunk_list(isle):
    """Names and origins without building (must match build)."""
    surf = P.ground(isle)
    x0, y0, x1, y1 = surf.bounds
    out = []
    for i in range(int((x1-x0)//CHUNK)+1):
        for j in range(int((y1-y0)//CHUNK)+1):
            X, Y = x0+i*CHUNK, y0+j*CHUNK
            if surf.intersection(sbox(X, Y, X+CHUNK, Y+CHUNK)).area >= 1:
                out.append((f'isle_{isle}_{i}{j}', round(X+CHUNK/2), round(Y+CHUNK/2)))
    return out


if __name__ == '__main__':
    import json
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'city_pits.json')
    pits = json.load(open(f)) if os.path.exists(f) else {}
    for d in sys.argv[1:] or list(P.ISLE):
        build(d, pits.get(d, ()))
