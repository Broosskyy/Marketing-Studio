"""Houses of the V2 districts. One parametric builder, many different looks: plan, storeys, roof shape, ground floor use, bays, balconies.

Fronts look towards +y, the origin lies on the ground in the middle of the plan. Foundations reach 4 m down so that houses can stand on slopes.
Run: python city_quarter.py [name ...] | prev <out.png> name ...
"""
from city_lib import *
from city_houses import chimney, dormer, mansard

CAT = {}          # name -> dict(w, d, h, set)


def reg(name, group, w, d, **o):
    o.update(w=w, d=d)
    CAT[name] = dict(w=w, d=d, group=group, o=o)

    def f(m):
        house(m, **o)
    f.__name__ = name
    REG[name] = f


def roof_gable(m, W, D, z, h, along, mat, over=.45, wall='plaster_white', step=False):
    end = -.1 if step else over*.4          # overhang at the gable ends
    """Pitched roof. along='x': eaves to the street, along='y': gable to the street."""
    if along == 'x':
        a, b = W/2, D/2
        T = lambda x, y, zz: (x, y, zz)
    else:
        a, b = D/2, W/2
        T = lambda x, y, zz: (-y, x, zz)
    e = over
    dz = h*e/b
    sl = math.hypot(b+e, h+dz)
    for s in (-1, 1):
        V = [T(-a-end, s*(b+e), z-dz), T(a+end, s*(b+e), z-dz), T(a+end, 0, z+h), T(-a-end, 0, z+h)]
        uv = [(0, 0), (2*a+2*end, 0), (2*a+2*end, sl), (0, sl)]
        V, uv = (V, uv) if s < 0 else (V[::-1], uv[::-1])
        m.raw(V, [(0, 1, 2, 3)], mat, uv)
        U = [(p[0], p[1], p[2]-.16) for p in V[::-1]]
        m.raw(U, [(0, 1, 2, 3)], 'wood')
        k = [T(-a-end, s*(b+e), z-dz), T(a+end, s*(b+e), z-dz)]
        m.raw([k[0], k[1], (*k[1][:2], k[1][2]-.16), (*k[0][:2], k[0][2]-.16)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'wood')
        if m.lod == 0:
            p = [T(-a-end, s*(b+e+.07), z-dz-.02), T(a+end, s*(b+e+.07), z-dz-.02)]
            m.tube(p, .07, 'copper', 5)
        if m.c:
            m.c.raw(V, [(0, 1, 2, 3)], 'c')
    for s in (-1, 1):
        tri = [T(s*a, -b, z-.02), T(s*a, b, z-.02), T(s*a, 0, z+h-.1)]
        m.raw(tri if s > 0 else tri[::-1], [(0, 1, 2)], wall)
        q = [T(s*(a+end), -b-e, z-dz), T(s*(a+end), 0, z+h), T(s*(a+end), b+e, z-dz)]
        r = [(p[0], p[1], p[2]-.22) for p in q]
        m.raw(q+r, [(0, 1, 4, 3), (3, 4, 1, 0), (1, 2, 5, 4), (4, 5, 2, 1)], 'wood')
        if m.c:
            m.c.raw(tri, [(0, 1, 2), (2, 1, 0)], 'c')
        if m.lod < 2 and h > 2.2:
            with m.edge(T(s*a, -s*1.0 if along == 'x' else -s*1.0, 0)[:2], T(s*a, s*1.0, 0)[:2]):
                pane(m, .55, 1.45, z+.5, z+1.5, -.05, 3, 3)
                m.box(.45, 1.55, -.1, 0, z+.4, z+.5, 'limestone', skip='k')
    m.tube([T(-a-end, 0, z+h+.03), T(a+end, 0, z+h+.03)], .11, mat, 5)


def oriel(m, x, z0, z1, w=2.0, d=.9, trim='wood', roof='slate'):
    """Box bay on the front (facade frame)."""
    m.box(x-w/2, x+w/2, -d, 0, z0-.18, z0, trim, skip='k')
    m.raw([(x-w/2, 0, z0-.9), (x+w/2, 0, z0-.9), (x+w/2, -d, z0-.18), (x-w/2, -d, z0-.18), (x-w/2, 0, z0-.18), (x+w/2, 0, z0-.18)], [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2)], trim)
    for a, b, s in (((x-w/2, -d), (x+w/2, -d), 1), ((x+w/2, -d), (x+w/2, 0), 1), ((x-w/2, 0), (x-w/2, -d), 1)):
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        with m.edge(a, b):
            m.q(0, L, z0, z0+.8, 0, trim)
            m.q(0, L, z1-.25, z1, 0, trim)
            pane(m, 0, L, z0+.8, z1-.25, .03, 2.2, 3.3, 'facade', z0, x)
            if m.lod == 0:
                n = max(1, round(L/.65))
                for i in range(n+1):
                    m.box(L*i/n-.035, L*i/n+.035, -.03, .03, z0+.8, z1-.25, trim, skip='kbt')
    m.raw([(x-w/2-.12, -d-.12, z1), (x+w/2+.12, -d-.12, z1), (x+w/2+.12, 0, z1+.75), (x-w/2-.12, 0, z1+.75)], [(0, 1, 2, 3)], roof)
    m.raw([(x-w/2-.12, -d-.12, z1), (x-w/2-.12, 0, z1+.75), (x-w/2-.12, 0, z1)], [(0, 1, 2)], roof)
    m.raw([(x+w/2+.12, -d-.12, z1), (x+w/2+.12, 0, z1), (x+w/2+.12, 0, z1+.75)], [(0, 1, 2)], roof)
    if m.c:
        m.c.box(x-w/2, x+w/2, -d, 0, z0-.2, z1+.2, 'c')


def shutters(m, L, n, z, h, w, sill, mat):
    """Pairs of wooden shutters beside every window of a floor (facade frame)."""
    if m.lod:
        return
    for i in range(n):
        c = L*(i+.5)/n
        for s in (-1, 1):
            if m.r.random() < .12:
                continue
            x = c+s*(w/2+.04)
            m.box(*sorted((x, x+s*.46)), -.07, -.02, z+sill, z+sill+h, mat, skip='k')
            m.box(*sorted((x+s*.06, x+s*.40)), -.09, -.07, z+sill+.12, z+sill+h*.48, mat, skip='k')


def house(m, w, d, hs, wall='plaster_white', trim='limestone', frame='wood', rail_='iron_black', roof='gable_x', roofmat='terracotta', rh=2.8, bay=2.6, ground='shop', shop='fabric_awning', sign='sign_amber', bal='some', dorm=0, chim=1, ori=None, jetty=0, arcade=0, shut=None, side='w', corn=True, vines=0, top='std', arch=False, winw=1.05, winh=1.75, quoin=False, stepg=False, band=True, pole=False, back=None, wall2=None):
    """The parametric house. ground: shop | home | gate | cafe | store."""
    W, D = w, d
    P = rect(W, D)
    Zt = sum(hs)
    S = dict(wall=wall, trim=trim, frame=frame, rail=rail_, w=winw, h=winh, sill=.8, shop='facade_shop')
    r = m.r
    nb = max(1, round(W/bay))
    door = r.randrange(nb) if ground != 'gate' else nb//2
    rnd = {(k, i): r.random() for k in range(9) for i in range(20)}

    def front(k, i, n):
        if k == 0:
            if i == door:
                return 'e'
            return 's' if ground in ('shop', 'cafe') else 'b' if ground == 'store' else 'w'
        if bal != 'none' and rnd[k, i] < (.55 if bal == 'many' else .28):
            return 'd'
        return 'a' if arch and k == len(hs)-1 else 'w'
    m.prism(P, -4, 0, 'limestone_dark', top=False)
    y0 = D/2
    P2 = P
    if arcade:
        A = rect(W, D-arcade, 0, -arcade/2)
        with m.edge((W/2, D/2-arcade), (-W/2, D/2-arcade)):
            pass
        facade(m, A[2], A[3], 0, hs[:1], S, bay, front)
        _arcade(m, W, D/2-arcade, D/2, hs[0], nb, wall, trim)
        for e in (0, 1, 3):
            facade(m, A[e], A[(e+1) % 4], 0, hs[:1], S, 3.4, lambda k, i, n: 'w' if (i+e) % 2 else 'b')
        zf = hs[0]
        up = hs[1:]
    else:
        zf, up = 0, hs
    if jetty and not arcade:
        facade(m, P[2], P[3], 0, hs[:1], S, bay, front)
        P2 = [P[0], P[1], (W/2, D/2+jetty), (-W/2, D/2+jetty)]
        m.box(-W/2, W/2, D/2, D/2+jetty, hs[0]-.22, hs[0], 'wood', skip='kt')
        if m.lod == 0:
            for i in range(nb*2+1):
                x = -W/2+.1+(W-.2)*i/(nb*2)
                m.box(x-.08, x+.08, D/2, D/2+jetty+.12, hs[0]-.42, hs[0]-.2, 'wood', skip='k')
        zf, up = hs[0], hs[1:]
        y0 = D/2+jetty
    o = len(hs)-len(up)
    kk = (lambda k, i, n: front(k+o, i, n))
    fb = lambda k, i, n: bal != 'none' and kk(k, i, n) == 'd' and not (ori is not None and i == ori)
    S2 = {**S, 'wall': wall2 or wall}
    facade(m, P2[2], P2[3], zf, up, S2, bay, kk, bal=fb)
    sides = [0, 1, 3]
    for e in sides:
        a, b = P2[e], P2[(e+1) % 4]
        z = zf
        u = up
        if zf and not arcade:
            facade(m, P[e], P[(e+1) % 4], 0, hs[:1], S, 3.4, lambda k, i, n: 'w' if (i+e) % 2 else 'b')
        facade(m, a, b, z, u, S2, 3.2 if e == 0 else 3.6, (lambda k, i, n: 'w') if e == 0 else (lambda k, i, n: 'w' if side == 'w' and (i+k+e) % 2 == 0 else 'b'), u0=e*7)
    m.band(P, [(.09, 0), (.09, .55), (0, .7)], 'limestone_dark')
    if band and not jetty:
        m.band(P, STRING(hs[0]-.3, .1, .22), trim)
    if ori is not None:
        with m.edge(P2[2], P2[3]):
            oriel(m, W*(ori+.5)/nb, hs[0]+.35, hs[0]+.35+sum(hs[1:3])-.7, 1.9, .85, frame if frame != 'iron_black' else 'wood', 'patina' if roofmat != 'slate' else 'slate')
    if shut:
        with m.edge(P2[2], P2[3]):
            z = zf
            for k, h in enumerate(up):
                if k+o:
                    shutters(m, W, nb, z, winh, winw, .8, shut)
                z += h
    if quoin and m.lod == 0:
        for s in (-1, 1):
            z = 0
            while z < Zt-.6:
                a = .5 if int(z/.45) % 2 else .34
                m.box(*sorted((s*W/2, s*(W/2-a))), D/2, D/2+.05, z, z+.4, trim, skip='k')
                z += .45
    # ground floor dressing
    if m.lod < 2 and not arcade:
        with m.edge(P[2], P[3]):
            b = W/nb
            if ground in ('shop', 'cafe'):
                i = 0
                while i < nb:
                    if i == door:
                        i += 1
                        continue
                    j = i
                    while j+1 < nb and j+1 != door:
                        j += 1
                    zz = hs[0]-.55
                    if ground == 'cafe' or r.random() < .75:
                        awning(m, i*b+.15, (j+1)*b-.15, zz, 1.45, .5, shop, 'fabric_cream' if shop != 'fabric_cream' else 'fabric_teal')
                    if r.random() < .8:
                        signboard(m, i*b+.25, (j+1)*b-.25, zz+.02, .42, 'wood' if frame == 'wood' else 'iron_black', sign, r.randrange(99))
                    i = j+1
            if r.random() < .7 and m.lod == 0:    # hanging sign
                x = (door+1)*b
                m.box(x-.03, x+.03, -1.0, 0, 2.95, 3.0, 'iron_black')
                m.box(x-.03, x+.03, -.95, -.35, 2.3, 2.85, r.choice(['wood', 'patina', 'copper', 'ceramic_teal']), .02)
                m.arcs(0, 0, 0, 0, 0, 0, 1, 0, 0, trim) if 0 else None
    if m.lod == 0:
        k = door
        x = W/2-(k+.5)*W/nb
        yf = D/2-arcade
        if not arcade:
            m.box(x-1, x+1, yf, yf+.55, -.5, .0, 'limestone_dark', .02, skip='b')
            m.box(x-.85, x+.85, yf, yf+.28, 0, .1, 'limestone_dark', .02, skip='b')
    # roof
    if corn:
        m.band(P2, CORN(Zt-.32, .38, .5), trim)
    z = Zt+(.18 if corn else 0)
    DD = D+(jetty if not arcade else 0)
    cy = (jetty/2 if not arcade else 0)
    with m.at((0, cy, 0)):
        _roof(m, W, DD, z, roof, roofmat, rh, wall2 or wall, trim, dorm, chim, top, stepg)
    if vines:
        with m.edge(P2[2], P2[3]):
            for k in range(vines):
                x = r.uniform(0, W-2)
                hang(m, x, x+r.uniform(1.4, 2.6), -.05, r.uniform(hs[0]+1.5, Zt-.5), r.uniform(1.6, 3.6), r.choice(['leaf', 'leaf_dark']))
    if pole and m.lod == 0:
        with m.edge(P2[2], P2[3]):
            zz = Zt-.6
            m.box(W/2-.08, W/2+.08, -1.5, 0, zz, zz+.18, 'wood')
            m.tube([(W/2, -1.35, zz), (W/2, -1.35, zz-2.2)], .02, 'iron_black', 4)
            m.lathe([(0, zz-2.4), (.1, zz-2.3), (0, zz-2.15)], 6, 'iron_black', W/2, -1.35)
    if m.c:
        if arcade:
            m.c.prism(rect(W, D-arcade, 0, -arcade/2), -4, hs[0], 'c')
            m.c.prism(P, hs[0]-.3, Zt, 'c', bot=True)
        elif jetty:
            m.c.prism(P, -4, hs[0], 'c')
            m.c.prism(P2, hs[0]-.2, Zt, 'c', bot=True)
        else:
            m.c.prism(P, -4, Zt, 'c')


def _arcade(m, W, y0, y1, h, nb, wall, trim):
    """Open arcade under the upper floors; one can walk through."""
    n = max(2, nb)
    b = W/n
    m.raw([(-W/2, y0, .02), (W/2, y0, .02), (W/2, y1, .02), (-W/2, y1, .02)], [(0, 1, 2, 3)], 'paving_dark')
    m.raw([(-W/2, y0, h-.3), (-W/2, y1, h-.3), (W/2, y1, h-.3), (W/2, y0, h-.3)], [(0, 1, 2, 3)], 'wood')
    pw = .36
    for (p, q, k, L) in (((W/2, y1), (-W/2, y1), n, W), ((-W/2, y1), (-W/2, y0), 1, y1-y0), ((W/2, y0), (W/2, y1), 1, y1-y0)):
        with m.edge(p, q):
            bb = L/k
            for i in range(k):
                x0, x1 = i*bb, (i+1)*bb
                if m.lod == 2:
                    m.q(x0, x1, h-.9, h, 0, wall)
                    m.q(x0, x0+pw, 0, h, 0, wall)
                    continue
                a, c = x0+pw, x1-pw
                rise = min((c-a)/2, h-2.6)
                opening(m, x0, x1, 0, h, a, c, 0, 2.3+rise, .55, wall, rise, trim, 8 if m.lod == 0 else 4)
                if m.lod == 0:
                    for x in (x0, x1-pw):
                        m.box(x-.03, x+pw+.03, -.05, .5, 2.2, 2.34, trim, skip='')
                if m.c:
                    m.c.box(x0, a, 0, .55, 0, h, 'c')
                    m.c.box(c, x1, 0, .55, 0, h, 'c')
        # inner faces
    if m.lod == 0:
        for i in range(n):
            lamp(m, -W/2+(i+.5)*b, y0+.05, 2.9) if 0 else None


def _roof(m, W, D, z, kind, mat, h, wall, trim, dorm, chim, top, stepg):
    r = m.r
    if kind == 'gable_x':
        roof_gable(m, W, D, z, h, 'x', mat, wall=wall)
        for i in range(dorm):
            x = W*((i+.5)/dorm-.5)
            dormer(m, x, D/2-.75, z+.35, 1.3, 1.45, 1.7, trim, 'slate' if mat == 'slate' else 'patina')
        for i in range(chim):
            chimney(m, W*(.32 if i % 2 else -.32), r.uniform(-.8, .8)-.4, z+h-.4, 1.2)
    elif kind == 'gable_y':
        roof_gable(m, W, D, z, h, 'y', mat, wall=wall, step=stepg)
        if stepg:
            for s in (1, -1):
                n = 4
                for i in range(n):
                    a = W/2*(1-i/n)+.12
                    y0, y1 = sorted((s*(D/2-.18), s*(D/2+.22)))
                    m.box(-a, a, y0, y1, z+h*i/n-.1, z+h*(i+1)/n+.35, wall, skip='b' if i else '')
                    m.box(-a-.06, a+.06, y0-.06, y1+.06, z+h*(i+1)/n+.35, z+h*(i+1)/n+.47, trim)
        for i in range(chim):
            chimney(m, W*(.22 if i % 2 else -.22), -D*.2+i*D*.3, z+h*.55, 1.6)
    elif kind == 'mansard':
        ins = min(1.4, W*.16)
        Q = mansard(m, rect(W+.3, D+.3), z, h, ins, mat, 'paving')
        for i in range(dorm):
            dormer(m, W*((i+.5)/dorm-.5)*.9, D/2-.3, z+.15, 1.3, 1.5, 1.4, trim, 'patina')
        zt = z+h
        rail(m, [(*p, zt) for p in offset(Q, -.1)], .9, closed=True)
        chimney(m, -W*.25, -D*.2, zt, 1.4)
        vent(m, W*.2, -D*.1, zt)
    elif kind == 'hip':
        a, b = W/2+.4, D/2+.4
        k = max(.3, a-b)
        ridge = [(-k, 0), (k, 0)] if W >= D else [(0, -max(.3, b-a)), (0, max(.3, b-a))]
        lo = [(-a, -b), (a, -b), (a, b), (-a, b)]
        R = [(*ridge[0], z+h), (*ridge[1], z+h)]
        V = [(*p, z-.1) for p in lo]+R
        F = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)] if W >= D else [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]
        for f in F:
            p = np.array([V[i] for i in f])
            e = p[1]-p[0]
            e = e/np.linalg.norm(e)
            n = np.cross(p[1]-p[0], p[2]-p[0])
            n = n/np.linalg.norm(n)
            u = np.cross(n, e)
            m.raw(p, [tuple(range(len(f)))], mat, [(float((q-p[0])@e), float((q-p[0])@u)) for q in p])
            if m.c:
                m.c.raw(p, [tuple(range(len(f)))], 'c')
        m.prism(offset(lo, -.0), z-.3, z-.1, 'wood', top=False, bot=True)
        for i in range(chim):
            chimney(m, W*(.18 if i % 2 else -.2), -.6, z+h*.6, 1.6)
        for i in range(dorm):
            dormer(m, W*((i+.5)/dorm-.5)*.7, D/2-.7, z+.2, 1.3, 1.4, 1.6, trim, 'patina')
    elif kind == 'shed':
        a, b = W/2+.2, D/2+.2
        m.raw([(-a, b, z), (a, b, z), (a, -b, z+h), (-a, -b, z+h)], [(3, 2, 1, 0)][::1], mat, [(0, 0), (W, 0), (W, D), (0, D)]) if 0 else m.raw([(a, b, z), (-a, b, z), (-a, -b, z+h), (a, -b, z+h)], [(0, 1, 2, 3)], mat, [(0, 0), (W, 0), (W, D), (0, D)])
        for s in (-1, 1):
            V = [(s*W/2, D/2, z), (s*W/2, -D/2, z), (s*W/2, -D/2, z+h)]
            m.raw(V, [(0, 2, 1) if s < 0 else (0, 1, 2)][::1], wall)
            m.raw(V[::-1], [(0, 2, 1) if s < 0 else (0, 1, 2)], wall)
        m.raw([(-W/2, -D/2, z), (W/2, -D/2, z), (W/2, -D/2, z+h), (-W/2, -D/2, z+h)], [(0, 1, 2, 3)], wall)
        if m.c:
            m.c.raw([(a, b, z), (-a, b, z), (-a, -b, z+h), (a, -b, z+h)], [(0, 1, 2, 3)], 'c')
    else:
        P = rect(W, D)
        parapet(m, P, z, .95, wall, trim)
        flatroof(m, P, z+.02, 'paving' if top != 'wood' else 'wood')
        kinds = dict(std=('ac', 'vent', 'tank', 'bulk'), green=('garden', 'bulk', 'plant'), tech=('solar', 'ac', 'antenna', 'bulk'), wash=('wash', 'bulk', 'tank', 'pots'), wood=('pergola', 'pots', 'bulk'))[top]
        spots = [(-W*.27, -D*.24), (W*.25, -D*.26), (-W*.24, D*.2), (W*.24, D*.18)]
        r.shuffle(spots)
        for k, (x, y) in zip(kinds, spots):
            if k == 'ac':
                ac(m, x, y, z)
            elif k == 'vent':
                vent(m, x, y, z)
                vent(m, x+.8, y+.3, z, .8, .16)
            elif k == 'tank':
                tank(m, x, y, z, min(1.1, W*.12), 1.9)
            elif k == 'bulk':
                bulkhead(m, x, y, z, min(2.6, W*.32), 2.2, 2.4, wall)
            elif k == 'solar':
                solar(m, x, y, z, min(3, W*.4), 1.5)
            elif k == 'antenna':
                antenna(m, x, y, z, 4.5)
            elif k in ('garden', 'plant'):
                planter(m, x-W*.17, x+W*.17, y-.45, y+.45, z, .5, 'terracotta', 'leaf')
            elif k == 'pots' and m.lod < 2:
                for j in range(4):
                    a, b = x+r.uniform(-1, 1), y+r.uniform(-1, 1)
                    m.lathe([(.16, z), (.24, z+.42), (.2, z+.42)], 7, 'terracotta', a, b)
                    shrub(m, a, b, z+.4, .45, 'leaf', 4)
            elif k == 'wash' and m.lod < 2:
                for a in (-1, 1):
                    m.tube([(x+a*W*.2, y, z), (x+a*W*.2, y, z+1.9)], .035, 'iron_black', 4)
                washing(m, (x-W*.2, y, z+1.85), (x+W*.2, y, z+1.85), .15)
            elif k == 'pergola' and m.lod < 2:
                a, b = min(1.8, W*.2), 1.5
                for i in (-1, 1):
                    for j in (-1, 1):
                        m.box(x+i*a-.06, x+i*a+.06, y+j*b-.06, y+j*b+.06, z, z+2.3, 'wood', skip='b')
                for i in range(7):
                    q = x-a+2*a*i/6
                    m.box(q-.04, q+.04, y-b-.2, y+b+.2, z+2.3, z+2.4, 'wood')
                for i in range(6):
                    card(m, (x+r.uniform(-a, a), y+r.uniform(-b, b), z+2.4), 1.2, 1.2, r.uniform(0, 360), 84, 'leaf')


def washing(m, a, b, sag=.35, full=.8):
    """Clothes line between two points."""
    a, b = np.array(a, float), np.array(b, float)
    n = 8
    L = np.linalg.norm(b-a)
    P = [a+(b-a)*i/n-[0, 0, sag*4*(i/n)*(1-i/n)] for i in range(n+1)]
    m.tube(P, .012, 'fabric_cream', 3, cap=False)
    t = (b-a)/L
    u = .35
    r = m.r
    while u < L-.8:
        w = r.uniform(.4, .95)
        if r.random() < full:
            h = r.uniform(.45, 1.0)
            k = r.choice(['fabric_cream', 'fabric_cream', 'fabric_teal', 'fabric_awning', 'cloth_ochre'])
            q = lambda s: a+t*s-[0, 0, sag*4*(s/L)*(1-s/L)]
            p0, p1 = q(u), q(min(u+w, L))
            o = np.array([-t[1], t[0], 0])*r.uniform(-.08, .08)
            m.raw([p0, p1, p1-[0, 0, h]+o, p0-[0, 0, h*r.uniform(.9, 1.05)]+o], [(0, 1, 2, 3), (3, 2, 1, 0)], k)
        u += w+r.uniform(.1, .5)


# ---------------------------------------------------------------- old town: narrow, tall, plastered, every house different
reg('ot_01', 'oldtown', 6.4, 9.5, hs=[3.5, 2.9, 2.8], wall='plaster_sand', roof='gable_y', rh=3.4, bay=2.1, ground='shop', shut='patina', bal='some', chim=1)
reg('ot_02', 'oldtown', 8.2, 10, hs=[3.6, 3.0, 2.9, 2.7], wall='plaster_coral', roof='gable_x', rh=2.6, bay=2.05, ground='cafe', shop='fabric_teal', ori=1, bal='some', dorm=2, chim=2, vines=1)
reg('ot_03', 'oldtown', 7.0, 9, hs=[3.3, 2.9, 2.7], wall='plaster_white', wall2='plaster_sage', roof='gable_y', rh=3.2, bay=2.3, ground='home', jetty=.7, shut='wood_light', bal='none', corn=False, pole=True)
reg('ot_04', 'oldtown', 9.6, 10.5, hs=[3.9, 3.1, 3.0], wall='plaster_ochre', roof='gable_x', rh=2.9, bay=2.4, arcade=2.6, ground='shop', sign='sign_coral', shut='patina', dorm=1, chim=1)
reg('ot_05', 'oldtown', 5.6, 9, hs=[3.4, 2.8, 2.8, 2.6], wall='plaster_sky', roof='gable_y', rh=2.8, bay=1.87, ground='home', bal='some', stepg=True, chim=0, winw=.95)
reg('ot_06', 'oldtown', 10.4, 9.6, hs=[3.7, 3.0], wall='limestone', trim='limestone_dark', roof='hip', rh=3.0, bay=2.6, ground='shop', shop='fabric_cream', sign='sign_teal', dorm=2, chim=1, quoin=True, arch=True)
reg('ot_07', 'oldtown', 7.6, 10, hs=[3.5, 2.9, 2.9], wall='plaster_rose', roof='flat', bay=2.5, ground='home', bal='many', top='wash', shut='wood', vines=2)
reg('ot_08', 'oldtown', 6.8, 8.6, hs=[3.4, 2.8], wall='plaster_sage', roof='gable_x', rh=2.5, bay=2.2, ground='shop', shut='wood', dorm=1, chim=1, vines=1)
reg('ot_09', 'oldtown', 8.8, 10.2, hs=[3.6, 3.0, 2.9, 2.8], wall='brick_pale', trim='limestone', roof='mansard', roofmat='slate', rh=2.3, bay=2.2, ground='cafe', sign='sign_amber', bal='some', dorm=3, chim=0)
reg('ot_10', 'oldtown', 7.2, 9.4, hs=[3.2, 2.8, 2.7], wall='brick', wall2='plaster_sand', roof='gable_y', rh=3.6, bay=2.4, ground='store', jetty=.55, bal='none', corn=False, chim=1, shut='ceramic_teal')
reg('ot_11', 'oldtown', 11.2, 10, hs=[4.0, 3.1, 3.0], wall='plaster_white', roof='gable_x', rh=2.8, bay=2.24, arcade=2.8, ground='cafe', shop='fabric_teal', dorm=3, chim=2, bal='some')
reg('ot_12', 'oldtown', 6.0, 8, hs=[3.2, 2.7], wall='plaster_plum', roof='gable_y', rh=3.0, bay=2.0, ground='home', shut='fabric_cream', bal='none', vines=1)
reg('ot_13', 'oldtown', 7.8, 9.8, hs=[3.5, 3.0, 2.9, 2.8, 2.6], wall='plaster_sand', roof='flat', bay=1.95, ground='shop', sign='sign_coral', bal='many', top='green', winw=.95)
reg('ot_14', 'oldtown', 9.0, 8.8, hs=[3.4, 2.9], wall='limestone_dark', trim='limestone', roof='gable_x', roofmat='slate', rh=3.1, bay=2.25, ground='home', dorm=2, chim=2, shut='patina', arch=True)

# ---------------------------------------------------------------- station quarter: brick rows, tenements with balconies, corner shops
reg('st_01', 'station', 12.6, 12, hs=[4.0, 3.2, 3.2, 3.2, 3.0], wall='brick', trim='limestone', frame='wood_light', roof='flat', bay=2.52, ground='shop', bal='many', top='wash', winw=1.2)
reg('st_02', 'station', 9.0, 11.5, hs=[3.8, 3.2, 3.1, 3.0], wall='brick_pale', roof='mansard', roofmat='slate', rh=2.4, bay=2.25, ground='home', ori=2, dorm=3, bal='none', quoin=True)
reg('st_03', 'station', 15.0, 12.5, hs=[4.2, 3.2, 3.2, 3.2, 3.2, 3.0], wall='plaster_sand', roof='flat', bay=2.5, ground='shop', shop='fabric_teal', sign='sign_teal', bal='many', top='green', winw=1.25)
reg('st_04', 'station', 6.6, 11, hs=[3.6, 3.1, 3.0], wall='brick', trim='limestone', roof='gable_x', roofmat='slate', rh=2.6, bay=2.2, ground='home', ori=0, dorm=1, chim=2, bal='none')
reg('st_05', 'station', 6.6, 11, hs=[3.6, 3.1, 3.0], wall='brick_pale', trim='limestone', roof='gable_y', roofmat='slate', rh=3.2, bay=2.2, ground='home', chim=1, bal='some', arch=True)
reg('st_06', 'station', 13.4, 12, hs=[4.1, 3.2, 3.2, 3.0], wall='plaster_sage', roof='hip', roofmat='slate', rh=3.0, bay=2.7, ground='cafe', sign='sign_coral', bal='some', dorm=3, chim=2, vines=2, winw=1.2)
reg('st_07', 'station', 17.0, 13, hs=[4.4, 3.2, 3.2, 3.2, 3.2, 3.2, 3.0], wall='plaster_white', wall2='plaster_coral', roof='flat', bay=2.83, arcade=3.0, ground='shop', bal='many', top='std', winw=1.4)
reg('st_08', 'station', 10.4, 12, hs=[3.9, 3.2, 3.2, 3.2], wall='plaster_sky', roof='flat', bay=2.6, ground='shop', shop='fabric_cream', bal='some', top='wood', winw=1.2, shut='wood_light')

# ---------------------------------------------------------------- harbour: chandlers and shops with weathered plaster
reg('hb_01', 'harbour', 9.0, 11, hs=[3.9, 3.0, 2.9], wall='plaster_sky', roof='gable_y', roofmat='corrugated_teal', rh=3.2, bay=2.25, ground='shop', shop='fabric_teal', sign='sign_white', bal='some', pole=True, chim=0)
reg('hb_02', 'harbour', 12.0, 11, hs=[4.0, 3.1], wall='brick_soot', trim='limestone_dark', roof='gable_x', roofmat='slate', rh=2.8, bay=2.4, ground='cafe', shop='fabric_awning', sign='sign_amber', dorm=2, chim=2, bal='none')
reg('hb_03', 'harbour', 7.4, 11.5, hs=[3.8, 2.9, 2.9, 2.8], wall='plaster_coral', roof='gable_y', rh=3.4, bay=2.47, ground='store', pole=True, stepg=True, chim=0, bal='some', shut='wood')
reg('hb_04', 'harbour', 10.6, 10, hs=[3.8, 3.0], wall='plaster_white', roof='flat', bay=2.65, ground='shop', shop='fabric_teal', sign='sign_coral', top='wash', bal='many', shut='ceramic_teal')


def lineup(names, out, gap=1.2, yaw=18, pitch=9, size=(900, 420), samples=12, keep=True, zoom=1.0, lens=50):
    nx.reset()
    x = 0
    Z = 0
    for n in names:
        m = MB(0, nx.hash_name(n) % 9999)
        m.c = MB(0)
        m.few = True
        REG[n](m)
        m.keep = trim_keep(m) if keep else None
        o = m.build(n)
        P = np.concatenate(m.P)
        a, b = P[:, 0].min(), P[:, 0].max()
        o.location.x = x-a
        x += b-a+gap
        Z = max(Z, P[:, 2].max())
        print(n, m.tris(), len(o.data.materials), P.min(0).round(1), P.max(0).round(1), flush=True)
    nx.preview('x', target=(x/2, 0, Z*.45), dist=max(x, Z*1.7)*1.3/zoom, yaw=yaw, pitch=pitch, size=size, samples=samples, path=out, lens=lens)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'prev':
        lineup(a[2:], a[1])
    else:
        for n in a or CAT:
            nx.reset()
            make(n, REG[n])
