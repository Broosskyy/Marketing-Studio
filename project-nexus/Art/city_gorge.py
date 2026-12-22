"""Sunder Gorge, the wild region north-east of the city: a river canyon, hanging bridges, waterfalls and the Fold scar with floating islands.

Plan coordinates like the rest. The canyon opens to the sea behind the tech quarter; a land tongue joins the quarter's north shore.
Run: python city_gorge.py [part ...]     parts: terrain bridges isles scar falls props
"""
import math
import random

import city_plan2 as P2
from city_lib import *
from city_nature import SEA, clip, fbm, rockshape, ss, vnoise

BOX = (284, 262, 628, 646)
RIVER = P2.spline([(436, 250), (438, 292), (462, 330), (470, 376), (440, 424), (428, 470), (446, 516), (474, 548)], False, 6)
SIDE = P2.spline([(462, 330), (500, 346), (536, 340)], False, 6)          # blind side canyon with the grotto
HEAD = (478, 552)                                                        # basin below the great fall
UPPER = P2.spline([(480, 572), (500, 600), (494, 650)], False, 6)         # river on the plateau
# paths: list of (x, y, z). The terrain is pressed to these heights.
TRAIL = [(388, 252, .1), (380, 270, .6), (366, 288, 2.6), (346, 300, 6.2), (326, 320, 10.5), (330, 346, 15), (352, 356, 19), (376, 366, 22.5), (404, 384, 24.6)]
EAST = [(497, 402, 26.0), (520, 420, 27.5), (524, 452, 29.5), (506, 480, 31), (478, 488, 31.5)]
WEST = [(396, 470, 30.5), (372, 478, 31), (356, 508, 33.5), (372, 540, 35), (404, 560, 36), (436, 566, 36.5)]
NORTH = [(506, 556, 37), (530, 552, 38), (548, 574, 40), (552, 600, 42)]
SHORE = [(388, 262, .4), (404, 274, -1.0), (417, 284, -2.6), (419, 300, -3.0), (438, 334, -3.0), (448, 372, -3.0), (420, 418, -3.0), (408, 470, -3.0), (424, 522, -3.0), (452, 552, -2.6), (460, 559, -2.5), (466, 561, -2.4)]
HOLD = [(300, 430, 27.0), (318, 424, 27.0), (352, 420, 25.0), (384, 400, 24.8), (404, 384, 24.6)]       # from the bridge to Tamarind Heights
PATHS = [TRAIL, EAST, WEST, NORTH, SHORE, HOLD]
BRIDGES = dict(rope_a=((404, 384, 24.6), (497, 402, 26.0)), rope_b=((478, 488, 31.5), (396, 470, 30.5)), rope_c=((436, 566, 36.5), (506, 556, 37.0)), rope_d=((252, 446, None), (300, 430, 27.0)))
CAMP = (552, 604)
# floating islands: x, y, z of the grass, model size class, yaw
ISLES = [(548, 566, 47, 'b', 20), (566, 540, 54, 'a', 80), (560, 506, 61, 'b', 200), (538, 480, 68, 'a', 310), (508, 462, 76, 'c', 40), (470, 452, 84, 'a', 120), (438, 470, 92, 'b', 260), (432, 504, 101, 'a', 10), (456, 530, 110, 'b', 170), (492, 516, 119, 'd', 0), (408, 436, 74, 'a', 200), (378, 452, 66, 'b', 100), (596, 480, 58, 'a', 0), (520, 410, 88, 'a', 60)]
SIZE = dict(a=(5.5, 7), b=(8, 11), c=(11, 14), d=(17, 24))               # radius, depth


def dist(P, L):
    """Distance to a polyline and the interpolated z of the closest point."""
    d = np.full(len(P), 1e9)
    z = np.zeros(len(P))
    for a, b in zip(L, L[1:]):
        A, B = np.array(a[:2], float), np.array(b[:2], float)
        u = np.clip(((P-A)@(B-A))/((B-A)@(B-A)), 0, 1)
        q = np.hypot(*(P-A-u[:, None]*(B-A)).T)
        k = q < d
        d[k] = q[k]
        if len(a) > 2:
            z[k] = (a[2]+(b[2]-a[2])*u)[k]
    return d, z


def height(x, y):
    x, y = np.asarray(x, float).ravel(), np.asarray(y, float).ravel()
    P = np.stack([x, y], 1)
    n1, n2 = fbm(P/58, 4, 31), fbm(P/15, 3, 12)
    top = 23+15*ss(330, 600, y)+7*n1+1.4*n2+10*ss(560, 616, x)*ss(300, 420, y)
    top += 9*ss(.18, .32, n1)+7*ss(.5, .62, n1)                          # mesas
    r = np.minimum(dist(P, RIVER)[0], dist(P, SIDE)[0]+4)
    r = np.minimum(r, np.hypot(x-HEAD[0], y-HEAD[1])-9)
    r = r+3.2*n2*ss(6, 14, r)
    wall = ss(17, 26, r)*.62+ss(29, 37, r)*.38                           # two steps in the canyon wall
    bed = np.where(r < 11, SEA-3.2, np.where(r < 12.5, SEA-3.2+(r-11)/1.5*1.7, -3.0+.25*n2))
    h = bed+(top-bed)*wall
    up, _ = dist(P, UPPER)
    k = (1-ss(4, 10, up))*ss(560, 572, y)
    h = h*(1-k)+(34.2-.0*y)*k
    # coast: falls away outside the outline, gentle in the south-west where the tongue lies
    e = np.minimum(np.minimum(x-BOX[0], BOX[2]-x), np.minimum(y-BOX[1]-6, BOX[3]-y))+16*n1
    sw = 1-ss(0, 60, np.hypot(x-388, y-262))
    h = h*(1-sw*.0)
    c = ss(-4, 20, e)
    h = h*c+(SEA-6)*(1-c)
    for L, w in ((TRAIL, 2.6), (EAST, 2.4), (WEST, 2.4), (NORTH, 2.4), (HOLD, 2.6), (SHORE, 2.4)):
        d, z = dist(P, L)
        k = 1-ss(w, w+(5 if L is SHORE else 8), d)
        h = h*(1-k)+z*k
    for (cx, cy), rr, z in ((CAMP, 13, 42.0), ((536, 340), 9, -3.0)):
        k = 1-ss(rr*.8, rr*1.4, np.hypot(x-cx, y-cy))
        h = h*(1-k)+z*k
    # the tech quarter keeps its own shore
    k = np.array([0.0 if P2.ISLE['tech'].contains(Point(a, b)) else 1.0 for a, b in P]) if len(P) < 50 else shapely.contains_xy(P2.ISLE['tech'].buffer(-1.5), x, y)*-1.0+1
    return h*k+(-1.2)*(1-k)


def Z(x, y):
    return float(height([x], [y])[0])


def chunk(i, j, n=3):
    x0, y0, x1, y1 = BOX
    x0, y0, x1, y1 = x0-20, y0-22, x1+16, y1+16
    w, d = (x1-x0)/n, (y1-y0)/n
    return x0+i*w, y0+j*d, w, d


def terrain():
    for i in range(3):
        for j in range(3):
            x0, y0, w, d = chunk(i, j)
            ox, oy = round(x0+w/2), round(y0+d/2)
            nx.reset()
            M = nx.Model(f'gorge_{i}{j}')
            for lod, step in enumerate((2.1, 8.4)):
                X, Y = np.linspace(x0, x0+w, round(w/step)+1), np.linspace(y0, y0+d, round(d/step)+1)
                gx, gy = np.meshgrid(X, Y)
                a = gx.ravel()
                b = gy.ravel()
                H = height(a, b)
                E = 1.0
                sl = np.hypot((height(a+E, b)-height(a-E, b))/2/E, (height(a, b+E)-height(a, b-E))/2/E)
                P = np.stack([a, b], 1)
                jit = vnoise(P/4, 5)
                pd = np.min([dist(P, L)[0] for L in PATHS], axis=0)
                f_path = np.maximum(1.8+.7*jit-pd, 8+1.5*jit-np.hypot(a-CAMP[0], b-CAMP[1]))
                f_rock = sl-1.05-.2*jit
                f_sand = np.where(H < -1.4+.4*jit, 1.0, -1.0)+0*jit
                f_moss = sl-.6-.2*jit
                if lod:                       # skirt hides the seam to a finer neighbour
                    rim = (np.abs(a-x0) < .01) | (np.abs(a-x0-w) < .01) | (np.abs(b-y0) < .01) | (np.abs(b-y0-d) < .01)
                    H = H-np.where(rim, 1.2, .25)
                A = np.stack([a-ox, b-oy, H, f_rock, f_sand, f_path, f_moss], 1)
                nxx, ny = len(X), len(Y)
                I = np.arange(nxx*ny).reshape(ny, nxx)
                q = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
                T = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)])
                T = T[H[T].max(1) > SEA-5.5]
                if not len(T):
                    continue
                A3 = A[T]
                (_, rock), rest = clip(A3[:, :, :2], A3, 3)
                (_, sand), rest = clip(*rest, 4)
                (_, path), rest = clip(*rest, 5)
                (_, moss), rest = clip(*rest, 6)
                m = MB(0)
                m.lod = lod
                for mat, at in (('rock', rock), ('sand', sand), ('dirt', path), ('rock_moss', moss), ('meadow', rest[1])):
                    V = at[:, :, :3]
                    if len(V):
                        ar = np.linalg.norm(np.cross(V[:, 1]-V[:, 0], V[:, 2]-V[:, 0]), axis=1)
                        V = V[ar > 1e-3]
                        m.raw(V.reshape(-1, 3), np.arange(len(V)*3).reshape(-1, 3), mat, None if mat in ('rock', 'rock_moss') else V.reshape(-1, 3)[:, :2].tolist())
                n = f'gorge_{i}{j}' if lod == 0 else f'gorge_{i}{j}_lod1'
                M.add(m.build(n, 75), n, lod=lod, collider='mesh' if lod == 0 else 'none')
            M.export('city', ao_rays=12, ao_dist=9)


def rope_bridge(name, a, b):
    """Plank bridge on ropes from a to b with a real sag; origin in the middle at z=0."""
    a, b = np.array(a, float), np.array(b, float)
    c = np.round((a[:2]+b[:2])/2)
    L = np.linalg.norm(b[:2]-a[:2])
    d = (b[:2]-a[:2])/L
    n = np.array([-d[1], d[0]])
    sag = L*.045

    def pt(t, s, up):
        p = a[:2]+d*L*t-c+n*s
        return (p[0], p[1], a[2]+(b[2]-a[2])*t-sag*4*t*(1-t)+up)

    def f(m):
        k = max(8, round(L/(.42 if m.lod == 0 else 1.6 if m.lod == 1 else 6)))
        r = m.r
        for i in range(k):
            t0, t1 = i/k, (i+(.86 if m.lod == 0 else 1))/k
            w = 1.05+(r.uniform(-.08, .08) if m.lod == 0 else 0)
            if m.lod == 0 and r.random() < .02:
                continue
            q = [pt(t0, -w, .02), pt(t0, w, .02), pt(t1, w, .02), pt(t1, -w, .02)]
            u = [(x, y, z-.07) for x, y, z in q]
            m.raw(q+u, [(1, 0, 3, 2), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)][:4], 'wood')
            m.raw(q, [(0, 1, 2, 3)[::-1]], 'wood')
        j = 24 if m.lod == 0 else 10
        for s in (-1, 1):
            m.tube([pt(i/j, s*1.0, -.05) for i in range(j+1)], .05, 'leather', 5)
            for h in (1.05, .55):
                m.tube([pt(i/j, s*1.15, h) for i in range(j+1)], .03, 'fabric_cream', 4)
            if m.lod == 0:
                for i in range(1, round(L/2)):
                    m.tube([pt(i*2/L, s*1.0, 0), pt(i*2/L, s*1.15, 1.05)], .015, 'fabric_cream', 3)
        for t, e in ((0, -1), (1, 1)):
            for s in (-1, 1):
                x, y, z = pt(t, s*1.35, 0)
                x, y = x+d[0]*e*.5, y+d[1]*e*.5
                m.lathe([(.24, z-2.5), (.2, z+2.6), (.26, z+2.7), (0, z+2.8)], 8, 'bark', x, y)
                if m.c:
                    m.c.cyl(x, y, z-2, z+2.6, .22, 'c', 5)
            p, q = pt(t, -1.35, 2.3), pt(t, 1.35, 2.3)
            m.tube([p, q], .1, 'bark', 6)
            m.lathe([(0, z+1.7), (.14, z+1.8), (.1, z+2.05), (0, z+2.1)], 6, 'lamp_warm', *pt(t, 0, 0)[:2])
        if m.c:
            for i in range(12):
                q = [pt(i/12, -1.1, .02), pt(i/12, 1.1, .02), pt((i+1)/12, 1.1, .02), pt((i+1)/12, -1.1, .02)]
                m.c.raw(q, [(0, 1, 2, 3), (3, 2, 1, 0)], 'c')
                for s in (-1.15, 1.15):
                    q = [pt(i/12, s, 0), pt((i+1)/12, s, 0), pt((i+1)/12, s, 1.05), pt(i/12, s, 1.05)]
                    m.c.raw(q, [(0, 1, 2, 3), (3, 2, 1, 0)], 'c')
            for t0, t1 in ((-.6/L*1.5, 0), (1, 1+.9/L)):      # lip onto the rock
                q = [pt(t0, -1.1, -.02), pt(t0, 1.1, -.02), pt(t1, 1.1, .02), pt(t1, -1.1, .02)]
                m.c.raw(q, [(0, 1, 2, 3), (3, 2, 1, 0)], 'c')
    REG[name] = f
    nx.reset()
    make(name, f, dist=1.5, lods=3)
    return c


def island(m, R, D, seed, scar=False):
    """Floating island: grass on top at z=0, torn rock below with roots and Fold light in the cracks."""
    k = 40 if m.lod == 0 else 20 if m.lod == 1 else 10
    rn = np.random.default_rng(seed)
    ph = rn.uniform(0, 6.28, 4)
    out = lambda a: R*(1+.13*math.sin(2*a+ph[0])+.09*math.sin(3*a+ph[1])+.05*math.sin(7*a+ph[2]))
    A = [2*PI*i/k for i in range(k)]
    rings = [(.0, .55), (.5, .3), (.86, .05), (1.0, -.25)]
    G = [[(out(a)*t*math.cos(a), out(a)*t*math.sin(a), (z-.55)*.8+(.22*math.sin(3*a+ph[3])*t*(1-t)*2 if t < .9 else 0)) for a in A+A[:1]] for t, z in rings]
    m.sheet(G, 'meadow', [[(p[0], p[1]) for p in r] for r in G], flip=False)
    prof = [(1.0, -.25), (1.03, -.9), (.9, -.16*D), (.72, -.34*D), (.5, -.55*D), (.26, -.8*D), (.05, -D)]
    B = []
    for j, (t, z) in enumerate(prof):
        r = []
        for i, a in enumerate(A):
            f = 1+(.16*float(vnoise([[a*2.2+seed, z*.35]], 7)[0]) if 0 < j < 6 else 0)
            r.append((out(a)*t*f*math.cos(a), out(a)*t*f*math.sin(a), z+(-.55)*.8*(j == 0)+(0 if j in (0,) else .06*D*float(vnoise([[a*3+seed, j*1.7]], 9)[0]))))
        B.append(r+r[:1])
    B[0] = G[-1]
    m.sheet(B[:2], 'dirt', flip=True)
    m.sheet(B[1:], 'rock', flip=True)
    if m.c:
        m.c.sheet([r[::2]+([r[-1]] if len(r) % 2 == 0 else []) for r in G], 'c')
        m.c.sheet([r[::2]+([r[-1]] if len(r) % 2 == 0 else []) for r in B[::2]], 'c', flip=True)
    if m.lod < 2:
        for i in range(int(R*1.6)):
            a = rn.uniform(0, 6.28)
            q = out(a)*rn.uniform(.96, 1.02)
            m.tube([(q*math.cos(a), q*math.sin(a), -.6), (q*1.04*math.cos(a+.05), q*1.04*math.sin(a+.05), -1.6), (q*.98*math.cos(a+.1), q*.98*math.sin(a+.1), -rn.uniform(2.4, 5))], .06, 'bark', 4, radii=[.09, .06, .02])
        for i in range(4 if not scar else 9):           # crystals of the Fold in the broken underside
            a = rn.uniform(0, 6.28)
            q = R*rn.uniform(.3, .6)
            z = -D*rn.uniform(.4, .62)
            s = rn.uniform(.6, 1.3)
            c = np.array([q*math.cos(a), q*math.sin(a), z])
            o = np.array([math.cos(a)*.6, math.sin(a)*.6, -1.0])
            u = np.array([-math.sin(a), math.cos(a), 0])
            v = np.cross(o, u)
            v /= np.linalg.norm(v)
            V = [c+u*s*.35*math.cos(t)+v*s*.35*math.sin(t) for t in np.linspace(0, 2*PI, 6)[:-1]]+[c+o*s*2.4]
            m.raw(V, [(i_, (i_+1) % 5, 5) for i_ in range(5)]+[((i_+1) % 5, i_, 5) for i_ in range(5)], 'fold_energy')


def isles():
    for n, (R, D) in SIZE.items():
        nx.reset()
        REG['float_'+n] = f = (lambda R, D, n: lambda m: island(m, R, D, ord(n), n == 'd'))(R, D, n)
        make('float_'+n, f, dist=4, lods=3, smooth=50)


def scar():
    """The Fold scar: a broken gate of dark stone 34 m high with a slit of light, on the highest island. Seen from the whole city."""
    def f(m):
        n = 26 if m.lod == 0 else 16
        r = m.r
        for s in (-1, 1):
            top = .86 if s > 0 else .72
            P = []
            for i in range(n+1):
                t = i/n*top
                a = PI/2*(1-s)+s*0
                x = s*(11.5-9.2*t**2.2)
                P.append((x, 1.2*math.sin(t*5+s), 34*t))
            R_ = [2.9-2.1*(i/n)+.35*math.sin(i*1.9) for i in range(n+1)]
            m.tube(P, 1, 'foldstone', 9 if m.lod == 0 else 6, radii=R_)
            for i in range(3, n-1, 4):
                if m.lod < 2:
                    x, y, z = P[i]
                    q = R_[i]*1.02
                    m.raw([(x-s*q*.7, y-q*.75, z-1.1), (x-s*q*.95, y-q*.35, z+.1), (x-s*q*.7, y-q*.75, z+1.2), (x-s*q*.45, y-q*.93, z)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'fold_energy')
                    m.raw([(x-s*q*.7, y+q*.75, z-1.1), (x-s*q*.95, y+q*.35, z+.1), (x-s*q*.7, y+q*.75, z+1.2), (x-s*q*.45, y+q*.93, z)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'fold_energy')
        # the slit: two nested blades of light
        for w, o in ((1.5, 0), (.7, .5)):
            Zs = [4, 9, 15, 22, 28, 33]
            Ws = [0, .7, 1, .8, .5, 0]
            G = [[(-w*q+o*math.sin(z), 0, z), (w*q+o*math.sin(z), 0, z)] for z, q in zip(Zs, Ws)]
            m.sheet(G, 'fold_energy')
            m.sheet(G, 'fold_energy', flip=True)
        for i in range(14 if m.lod < 2 else 5):           # splinters that hang around it
            a, q, z = r.uniform(0, 2*PI), r.uniform(6, 15), r.uniform(6, 36)
            with m.at((q*math.cos(a), q*math.sin(a)*.6, z), r.uniform(0, 360)):
                s = r.uniform(.5, 1.6)
                m.raw([(-s*.5, 0, 0), (s*.4, -s*.3, .1), (.1, s*.5, 0), (0, 0, s*1.7), (.1, 0, -s*1.2)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)], 'foldstone' if i % 3 else 'fold_energy')
        m.prism(ngon(13, 18), -.6, .02, 'limestone_dark')
        for i in range(9):
            a = 2*PI*i/9+.2
            m.lod < 2 and m.raw([(q*math.cos(a+e), q*math.sin(a+e), .05) for q, e in ((5, -.05), (12, -.02), (12, .02), (5, .05))], [(0, 1, 2, 3)], 'fold_energy')
        if m.c:
            m.c.prism(ngon(13, 12), -.6, .02, 'c')
            for s in (-1, 1):
                for i in range(5):
                    t = i/6
                    x = s*(11.5-9.2*t**2.2)
                    m.c.cyl(x, 0, 34*t, 34*(t+1/6), 2.4-1.6*t, 'c', 6)
    REG['fold_scar'] = f
    nx.reset()
    make('fold_scar', f, dist=4, lods=3)


def ribbon_fall(m, top, bottom, w, lean, seed, strands):
    """Water that falls from top=(x, y, z) to z=bottom; lean is the push outwards (dx, dy)."""
    r = random.Random(seed)
    H = top[2]-bottom
    n = 9

    def path(o, push):
        P = [(top[0]-lean[0]*3, top[1]-lean[1]*3, top[2]+.15)]
        for i in range(n+1):
            t = i/n
            P.append((top[0]+lean[0]*push*math.sqrt(t)*2.2, top[1]+lean[1]*push*math.sqrt(t)*2.2, top[2]-H*t))
        return P
    side = np.array([-lean[1], lean[0], 0.0])

    def rib(o, ww, push, mat):
        P = path(o, push)
        ln = 0
        G, U = [], []
        for i, p in enumerate(P):
            q = np.array(p)+side*(o*(1+.12*i/n)+.12*math.sin(i*1.7+o*3))
            ln += np.linalg.norm(np.array(P[i])-np.array(P[i-1])) if i else 0
            G.append([tuple(q-side*ww/2), tuple(q+side*ww/2)])
            U.append([(o-ww/2, -ln), (o+ww/2, -ln)])
        m.sheet(G, mat, U)
        m.sheet(G, mat, U, flip=True)
    rib(0, w, 1, 'water')
    for i in range(strands):
        rib(r.uniform(-w*.48, w*.48), r.uniform(.12, .55), r.uniform(1.05, 1.35), r.choice(['roadpaint', 'roadpaint', 'glass_clear']))
    for i in range(strands):
        a, q = r.uniform(0, 2*PI), r.uniform(.25, .9)
        m.lathe([(q, bottom+.02), (q*.8, bottom+q*.25), (0, bottom+q*.38)], 6, 'roadpaint' if i % 3 else 'glass_clear', top[0]+lean[0]*2.6+w*.55*math.cos(a), top[1]+lean[1]*2.6+w*.5*math.sin(a))


FALLS = [((478, 571.5, 34.4), 9.0, (-.1, -1), 1), ((489, 367, 23.0), 3.2, (-1, -.1), 2), ((401, 447, 27.0), 2.6, (.98, .2), 3)]


def falls():
    """The three falls of the canyon and the river on the plateau. Node `waterfall` like in Tamarind Heights."""
    nx.reset()
    M = nx.Model('gorge_falls')
    m = MB(0)
    for (x, y, z), w, l, s in FALLS:
        q = np.array(l)/np.hypot(*l)
        ribbon_fall(m, (x-470, y-480, z), SEA, w, q, s, 34 if w > 5 else 14)
    M.add(m.build('waterfall', 60), 'waterfall', ao=False)
    m = MB(0)
    G = []
    U = [(478, 566)]+UPPER
    for i, p in enumerate(U):
        a, b = np.array(U[max(i-1, 0)]), np.array(U[min(i+1, len(U)-1)])
        d = (b-a)/np.linalg.norm(b-a)
        G.append([(p[0]-470-d[1]*t, p[1]-480+d[0]*t, 34.9) for t in (-6, -2, 2, 6)])
    m.sheet(G, 'water', flip=True)
    m.sheet(G, 'water')
    M.add(m.build('upper_water', 60), 'upper_water', ao=False)
    M.export('city', ao_rays=0)


def props():
    """Wayfinding and secrets: cairn, shrine, sky dock bell, prayer-free ribbon poles."""
    @building
    def cairn(m):
        r = m.r
        z = -.2
        for i in range(6):
            s = .62-.085*i
            m.lathe([(0, z), (s*.8, z+.03), (s, z+.15), (s*.75, z+.29), (0, z+.32)], 8, 'rock', r.uniform(-.05, .05), r.uniform(-.05, .05))
            z += .27
        m.tube([(0, 0, z), (0, 0, z+1.5)], .03, 'wood', 5)
        m.raw([(0, 0, z+1.45), (0, 0, z+1.0), (.8, .1, z+1.2)], [(0, 1, 2), (2, 1, 0)], 'fabric_awning')
        if m.c:
            m.c.cyl(0, 0, -.2, 1.4, .5, 'c', 6)

    @building
    def gorge_shrine(m):
        """Parcel shrine of the first couriers: a stone table under a split roof, letter boxes in the wall."""
        m.box(-3, 3, -2.4, 2.4, -1, .15, 'limestone_dark', .05, col=True)
        m.box(-2.6, 2.6, -2.2, -1.8, .15, 3.4, 'limestone', .04, col=True)
        for i in range(8):
            for j in range(4):
                x, z = -2.1+i*.6, .8+j*.6
                m.box(x-.22, x+.22, -1.8, -1.74, z-.2, z+.2, 'brass' if (i*3+j) % 7 else 'fold_energy')
        for s in (-1, 1):
            m.lathe([(.22, .15), (.16, .4), (.14, 3.0), (.24, 3.2)], 9, 'limestone', s*2.5, 1.9)
            m.raw([(s*.15, -2.7, 4.6), (s*3.4, -2.7, 3.3), (s*3.4, 2.6, 3.3), (s*.15, 2.6, 4.6)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'patina')
            if m.c:
                m.c.cyl(s*2.5, 1.9, .1, 3.2, .16, 'c', 5)
        m.box(-.9, .9, -.6, .5, .15, .95, 'limestone', .05, col=True)
        m.box(-.35, .35, -.3, .2, .95, 1.3, 'leather', .03)
        m.lathe([(0, 2.6), (.16, 2.75), (.1, 3.0), (0, 3.1)], 8, 'lamp_warm', 0, 0)
        m.tube([(0, 0, 3.1), (0, 0, 4.4)], .01, 'iron_black', 3)

    @building
    def gorge_shard(m):
        """Hidden collectible: three splinters of the Fold that never quite touch. Origin in the middle."""
        for x, y, z, s in ((0, 0, 0, 1), (.17, .06, -.12, .55), (-.13, .12, .16, .42)):
            m.lathe([(0, z-.42*s), (.15*s, z-.06*s), (.12*s, z+.12*s), (0, z+.5*s)], 5, 'fold_energy', x, y)

    @building
    def updraft(m):
        """Ring of vanes that marks a lift of warm air."""
        for i in range(8):
            a = 2*PI*i/8
            with m.at((2.6*math.cos(a), 2.6*math.sin(a), 0), math.degrees(a)):
                m.box(-.1, .1, -.1, .1, -.6, 1.6+.6*(i % 2), 'limestone_dark')
                m.raw([(0, 0, 1.7), (.9, .2, 2.4), (.9, .3, 1.8), (0, 0, 1.3)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'fabric_teal' if i % 2 else 'fabric_awning')
        m.lathe([(2.2, .05), (1.9, .05)], 24, 'sign_teal')
        m.lathe([(1.2, .05), (1.0, .05)], 20, 'sign_teal')
    for n in ('cairn', 'gorge_shrine', 'updraft', 'gorge_shard'):
        nx.reset()
        make(n, REG[n], dist=1.5, lods=2)


def bridge_ends():
    """Rope bridges with all heights known; the west end of rope_d stands on Tamarind Heights."""
    import city_nature as N
    out = {}
    for n, (a, b) in BRIDGES.items():
        za = a[2] if a[2] is not None else float(N.height([a[0]], [a[1]])[0])
        out[n] = ((a[0], a[1], za+.12), (b[0], b[1], b[2]+.12))
    return out


def bridges():
    for n, (a, b) in bridge_ends().items():
        rope_bridge(n, a, b)


def extend(I, A, W, L, Zn, inst, anc, light):
    """Instances, anchors, paths and zone of the gorge."""
    import city_nature as N
    r = random.Random(23)
    for i in range(3):
        for j in range(3):
            x0, y0, w, d = chunk(i, j)
            inst(f'gorge_{i}{j}', round(x0+w/2), round(y0+d/2), 0)
    inst('gorge_falls', 470, 480, 0)
    for n, (a, b) in bridge_ends().items():
        c = np.round((np.array(a[:2])+np.array(b[:2]))/2)
        inst(n, float(c[0]), float(c[1]), 0)
    keep = [LineString([p[:2] for p in q]) for q in PATHS]
    river = unary_union([LineString(RIVER), LineString(SIDE), LineString(UPPER)])
    used = [(CAMP[0], CAMP[1], 10), (536, 340, 8)]+[(p[0], p[1], 5) for e in BRIDGES.values() for p in e]

    def scatter(models, n, box, rad_, slope, s, sink=.06, low=1.0, high=200):
        k = t = 0
        while k < n and t < n*50:
            t += 1
            x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3])
            h = Z(x, y)
            sl = max(abs(Z(x+1.2, y)-h), abs(Z(x, y+1.2)-h))/1.2
            q = Point(x, y)
            if not low <= h <= high or not slope[0] <= sl <= slope[1] or any(p.distance(q) < rad_+1.6 for p in keep) or river.distance(q) < rad_+3 or any((x-a)**2+(y-b)**2 < (rad_+c)**2 for a, b, c in used):
                continue
            inst(r.choice(models), x, y, h-sink, r.uniform(0, 360), r.uniform(*s))
            used.append((x, y, rad_))
            k += 1
    full = (292, 272, 622, 640)
    scatter(['cliff_a', 'cliff_b', 'cliff_b'], 34, full, 6, (1.2, 6), (.7, 1.25), 4.5, 6)
    scatter(['tree_plane', 'tree_cypress', 'tree_cypress', 'tree_ginkgo', 'tree_blossom'], 190, full, 2.6, (0, .45), (.75, 1.35), .06, 5)
    scatter(['rock_a', 'rock_b', 'rock_c', 'rock_d'], 90, full, 2.2, (0, .9), (.7, 1.9), .3, -2)
    scatter(['bush'], 120, full, 1.3, (0, .7), (.8, 1.5), .06, 4)
    scatter(['grass_patch'], 260, full, 1.0, (0, .5), (.8, 1.35), .04, 5)
    # floating islands with their own growth
    for k, (x, y, z, c, yaw) in enumerate(ISLES):
        inst('float_'+c, x, y, z, yaw)
        R = SIZE[c][0]
        anc(f'gorge_isle_{k+1}', x, y, None, yaw, z+3)
        for m, n in (('tree_blossom' if k % 2 else 'tree_cypress', {'a': 1, 'b': 2, 'c': 4, 'd': 6}[c]), ('bush', {'a': 1, 'b': 3, 'c': 5, 'd': 8}[c]), ('grass_patch', {'a': 2, 'b': 4, 'c': 7, 'd': 12}[c]), ('rock_a', {'a': 1, 'b': 1, 'c': 3, 'd': 4}[c])):
            for _ in range(n):
                a, q = r.uniform(0, 2*PI), R*r.uniform(.42, .72)
                if c == 'd':
                    q = R*r.uniform(.72, .8)
                inst(m, x+q*math.cos(a), y+q*math.sin(a), z-.28, r.uniform(0, 360), r.uniform(.6, .95))
    sx, sy, sz = ISLES[9][:3]
    inst('fold_scar', sx, sy, sz+.1, 25)
    light(sx, sy, sz+9, (.62, .5, 1), 40, 9)
    light(sx, sy, sz+24, (.62, .5, 1), 46, 8)
    inst('camp', *CAMP, 42.0, 160)
    light(CAMP[0], CAMP[1], 44, (1, .62, .32), 13, 5)
    inst('gorge_shrine', 536, 341, -2.95, 270)
    light(535, 341, .4, (.8, .7, 1), 12, 5)
    for n, (a, b) in bridge_ends().items():
        for p in (a, b):
            light(p[0], p[1], p[2]+2, (1, .75, .42), 9, 3)
    for x, y, a in ((394, 268, 0), (326, 330, 30), (380, 376, 0), (524, 440, 0), (360, 506, 0), (534, 560, 0), (420, 404, 0)):
        inst('cairn', x, y, Z(x, y), a)
    up = [(470, 392, -2.9), (446, 372, -2.9), (512, 470, None), (372, 520, None)]
    for k, (x, y, z) in enumerate(up):
        z = Z(x, y) if z is None else max(Z(x, y), -3)
        if river.distance(Point(x, y)) < 12.5:
            x, y = 451, 377
            z = Z(x, y)
        if not any(i['m'] == 'city/updraft' and abs(i['p'][0]-x) < 5 and abs(i['p'][2]-y) < 5 for i in I):
            inst('updraft', x, y, z+.02, 0)
        anc(f'gorge_updraft_{k+1}', x, y, None, 0, z+3)
    pt = lambda n, x, y, yaw, z=None: anc(n, x, y, None, yaw, (Z(x, y) if z is None else z)+2.5)
    pt('gorge_start', 380, 270, 330)
    pt('gorge_center', 404-6, 384-4, 60)
    pt('gorge_camp', CAMP[0]-1, CAMP[1]-7, 180)
    pt('gorge_falls', 452, 552, 60)
    pt('gorge_shrine', 531.5, 341, 90, -2.9)
    pt('gorge_lookout', 356, 508, 90)
    pt('gorge_scar', sx+4, sy-9, 0, sz)
    for k, (n, (a, b)) in enumerate(bridge_ends().items()):
        m = [(a[i]+b[i])/2 for i in range(3)]
        ln = math.hypot(b[0]-a[0], b[1]-a[1])
        anc(f'gorge_bridge_{k+1}', m[0], m[1], None, math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])), m[2]-ln*.045+2)
    secrets = [(533.6, 343.6, -2.9), (465, 560.6, None), (ISLES[11][0]+2, ISLES[11][1]-2, ISLES[11][2]), (sx-9, sy+6, sz), (612, 610, None)]
    for k, (x, y, z) in enumerate(secrets):
        anc(f'gorge_secret_{k+1}', x, y, None, 0, (max(Z(x, y), SEA-3) if z is None else z)+2.5)
    W.append(('fly_gorge', 'flyer', True, 8, [(405, 300, 60), (520, 330, 78), (600, 430, 96), (590, 560, 104), (480, 620, 96), (350, 560, 84), (325, 430, 72)]))
    Zn.append(dict(name='gorge', c=[456, 65, 452], size=[360, 170, 400]))


if __name__ == '__main__':
    from shapely.ops import unary_union
    a = sys.argv[1:]
    for n in a or ['terrain', 'bridges', 'isles', 'scar', 'falls', 'props']:
        globals()[n]()
else:
    from shapely.ops import unary_union
