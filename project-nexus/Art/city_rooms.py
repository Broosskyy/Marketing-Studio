"""Building blocks for places one can enter: walls with real thickness and openings, floors with holes, stairs, doors, room dressing."""
from city_lib import *


def wall(m, p, q, z0, z1, holes=(), t=.3, out='plaster_white', inn=None, cap=False):
    """Wall from p to q (outside on the right hand side seen from p to q is -y, as in m.edge). holes: (x0, x1, z0, z1) along the wall."""
    inn = inn or out
    L = math.hypot(q[0]-p[0], q[1]-p[1])
    xs = sorted({0, L, *[min(max(h[0], 0), L) for h in holes], *[min(max(h[1], 0), L) for h in holes]})
    zs = sorted({z0, z1, *[min(max(h[2], z0), z1) for h in holes], *[min(max(h[3], z0), z1) for h in holes]})
    solid = lambda x, z: 0 < x < L and z0 < z < z1 and not any(h[0] < x < h[1] and h[2] < z < h[3] for h in holes)
    with m.edge(p, q):
        # merge cells into tall strips
        for x0, x1 in zip(xs, xs[1:]):
            run = None
            for a, b in list(zip(zs, zs[1:]))+[(None, None)]:
                ok = a is not None and solid((x0+x1)/2, (a+b)/2)
                if ok:
                    run = (run[0], b) if run else (a, b)
                if not ok and run:
                    m.q(x0, x1, run[0], run[1], 0, out)
                    m.raw([(x1, t, run[0]), (x0, t, run[0]), (x0, t, run[1]), (x1, t, run[1])], [(0, 1, 2, 3)], inn)
                    if m.c:
                        m.c.box(x0, x1, 0, t, run[0], run[1], 'c')
                    run = None
        for h in holes:
            a, b, c, d = max(h[0], 0), min(h[1], L), max(h[2], z0), min(h[3], z1)
            m.raw([(a, 0, c), (a, t, c), (a, t, d), (a, 0, d)], [(0, 1, 2, 3)], inn)
            m.raw([(b, t, c), (b, 0, c), (b, 0, d), (b, t, d)], [(0, 1, 2, 3)], inn)
            m.raw([(a, t, d), (b, t, d), (b, 0, d), (a, 0, d)], [(0, 1, 2, 3)], inn)
            if c > z0+.01:
                m.raw([(a, 0, c), (b, 0, c), (b, t, c), (a, t, c)], [(0, 1, 2, 3)], inn)
        if cap:
            m.raw([(0, 0, z1), (L, 0, z1), (L, t, z1), (0, t, z1)], [(0, 1, 2, 3)], out)


def glaze(m, p, q, holes, t=.3, frame='wood', nx_=2, nz=(.6,), mat='glass_clear', depth=None):
    """Window frames with panes set into wall openings, with a collider so that rooms stay closed."""
    with m.edge(p, q):
        for x0, x1, z0, z1 in holes:
            y = t*.5 if depth is None else depth
            m.raw([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3), (3, 2, 1, 0)], mat)
            if m.c:
                m.c.box(x0, x1, y-.04, y+.04, z0, z1, 'c')
            if m.lod < 2:
                bars(m, x0, x1, z0, z1, y-.05, .07, frame, nx_, nz)


def slab(m, g, z, t, top, under, col=True):
    """Floor from a shapely area with thickness t, top at z. Holes stay open."""
    g = g if hasattr(g, 'geom_type') else Polygon(g)
    m.flat(g, z, top)
    c = MB(m.lod)
    c.flat(g, 0, under)
    for V in c.P:
        pass
    for f in c.F:
        V = np.concatenate(c.P)[list(f)]
        m.raw([(v[0], v[1], z-t) for v in V[::-1]], [tuple(range(len(V)))], under)
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        for ring in [shapely.geometry.polygon.orient(p, 1).exterior, *shapely.geometry.polygon.orient(p, 1).interiors]:
            k = list(ring.coords)
            for a, b in zip(k, k[1:]):
                m.raw([(*a, z-t), (*b, z-t), (*b, z), (*a, z)], [(0, 1, 2, 3)], under)
                if col and m.c:
                    m.c.raw([(*a, z-t), (*b, z-t), (*b, z), (*a, z)], [(0, 1, 2, 3)], 'c')
    if col and m.c:
        m.c.flat(g, z, 'c')
        for f in c.F:
            V = np.concatenate(c.P)[list(f)]
            m.c.raw([(v[0], v[1], z-t) for v in V[::-1]], [tuple(range(len(V)))], 'c')


def stair(m, x, y, z0, z1, run, width, yaw=0, mat='limestone', side='limestone_dark', solid=True, handrail='brass'):
    """Straight flight starting at (x, y) and climbing along +y (turned by yaw, counter clockwise). Ramp collider."""
    h = z1-z0
    n = max(2, round(h/.175))
    w = width/2
    with m.at((x, y, z0), yaw):
        if m.lod < 2:
            for i in range(n):
                a, b, z = run*i/n, run*(i+1)/n, h*(i+1)/n
                m.raw([(-w, a, z-h/n), (w, a, z-h/n), (w, a, z), (-w, a, z), (w, b, z), (-w, b, z)], [(0, 1, 2, 3), (3, 2, 4, 5)], mat)
                if solid:
                    m.raw([(-w, a, 0), (-w, a, z), (-w, b, z), (-w, b, 0)], [(0, 1, 2, 3)], side)
                    m.raw([(w, b, 0), (w, b, z), (w, a, z), (w, a, 0)], [(0, 1, 2, 3)], side)
        else:
            m.raw([(-w, 0, 0), (w, 0, 0), (w, run, h), (-w, run, h)], [(0, 1, 2, 3)], mat)
        if not solid:
            m.raw([(-w, 0, -.05), (-w, run, h-.3), (w, run, h-.3), (w, 0, -.05)], [(0, 1, 2, 3)], side)
            for s in (-1, 1):
                V = [(s*w, 0, -.05), (s*w, run, h-.3), (s*w, run, h), (s*w, 0, .2)]
                m.raw(V, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], side)
        if solid:
            m.raw([(w, run, 0), (-w, run, 0), (-w, run, h), (w, run, h)], [(0, 1, 2, 3)], side)
        if m.c:
            m.c.raw([(-w, -.05, 0), (w, -.05, 0), (w, run, h), (-w, run, h), (w, run, 0 if solid else h-.3), (-w, run, 0 if solid else h-.3)], [(0, 1, 2, 3), (1, 4, 2), (0, 3, 5), (4, 5, 3, 2)]+([] if solid else [(0, 5, 4, 1)]), 'c')
        if handrail:
            for s in (-1, 1):
                rail(m, [(s*(w-.06), 0, 0), (s*(w-.06), run, h)], 1.0, handrail, style='bar', step=.5)


def leaf(M, name, at, w, h, mat='wood', yaw=0, panel='wood_light', knob='brass', t=.07, hinge=1, glass=False):
    """Door leaf as its own node, pivot on the hinge. Closed, it covers w metres to the +x side (hinge=1) or -x side (hinge=-1)."""
    m = MB(0)
    a = rad(yaw)
    s = hinge
    m.box(0, s*w, -t/2, t/2, .02, h, mat, .01)
    for z0, z1 in ((.18, .95), (1.1, h-.18)):
        for y in (-1, 1):
            m.box(s*.14, s*(w-.14), y*t/2, y*(t/2+.012), z0, z1, 'glass' if glass and z0 > 1 else panel)
    for y in (-1, 1):
        m.box(s*(w-.13), s*(w-.10), y*t/2, y*(t/2+.07), .95, 1.25, knob)
    o = m.build(name, 35)
    o.data.transform(nx.Matrix.Translation(at) @ nx.euler((0, 0, yaw)))
    M.add(o, name, pivot=at, collider='convex', ao=False)


def table(m, x, y, z, w=1.4, d=.8, h=.76, mat='wood', legs='wood', yaw=0, col=True):
    with m.at((x, y, z), yaw):
        m.box(-w/2, w/2, -d/2, d/2, h-.06, h, mat, .012, col=False)
        for a in (-1, 1):
            for b in (-1, 1):
                m.box(a*(w/2-.07)-.03, a*(w/2-.07)+.03, b*(d/2-.07)-.03, b*(d/2-.07)+.03, 0, h-.06, legs, skip='bt')
        if col and m.c:
            m.c.box(-w/2, w/2, -d/2, d/2, 0, h, 'c')


def chair(m, x, y, z, yaw=0, mat='wood', seat='leather'):
    if m.lod > 1:
        return
    with m.at((x, y, z), yaw):
        m.box(-.21, .21, -.21, .21, .42, .47, seat, .015)
        m.box(-.21, .21, .18, .22, .55, .92, mat, .012)
        for a in (-1, 1):
            m.box(a*.19-.02, a*.19+.02, -.2, -.16, 0, .42, mat, skip='bt')
            m.box(a*.19-.02, a*.19+.02, .17, .21, 0, .92, mat, skip='b')


def shelf(m, x, y, z, w=1.6, h=2.1, d=.35, yaw=0, mat='wood', fill=('fabric_teal', 'leather', 'terracotta', 'brass', 'fabric_cream', 'patina')):
    with m.at((x, y, z), yaw):
        for a in (-1, 1):
            m.box(a*w/2-.03, a*w/2+.03, -d/2, d/2, 0, h, mat)
        m.box(-w/2, w/2, d/2-.02, d/2, 0, h, mat)
        n = max(2, round(h/.42))
        for i in range(n+1):
            zz = h*i/n
            m.box(-w/2, w/2, -d/2, d/2, max(0, zz-.03), zz, mat)
            if i < n and m.lod == 0:
                u = -w/2+.08
                while u < w/2-.12:
                    k = m.r.uniform(.05, .22)
                    if m.r.random() < .8:
                        m.box(u, min(u+k, w/2-.05), -d*.32, d*.3, zz, zz+h/n*m.r.uniform(.35, .8), m.r.choice(fill), skip='b')
                    u += k+.015
        if m.c:
            m.c.box(-w/2, w/2, -d/2, d/2, 0, h, 'c')


def pendant(m, x, y, z, drop=1.2, r=.22, mat='lamp_warm', shade='brass'):
    if m.lod > 1:
        return
    m.tube([(x, y, z), (x, y, z-drop)], .012, 'iron_black', 3)
    m.lathe([(.03, z-drop+.18), (r, z-drop), (r*.93, z-drop), (.03, z-drop+.14)], 10, shade, x, y)
    m.lathe([(0, z-drop-.07), (.07, z-drop-.02), (.05, z-drop+.06), (0, z-drop+.08)], 8, mat, x, y)
