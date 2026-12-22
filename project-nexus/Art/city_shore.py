"""Far shores around the city: hills, low suburbs with trees, tower clusters. Replaces the old bare skyline (model skyline_far).

Run: python city_shore.py
"""
import math

from city_lib import *
from city_nature import SEA, fbm

ROOF = ['terracotta', 'terracotta', 'slate', 'patina', 'corrugated_red']
WALL = ['plaster_white', 'plaster_sand', 'plaster_coral', 'plaster_sky', 'brick', 'brick_pale', 'plaster_ochre']


def near(a):
    """Radius of the waterline for a direction in degrees; the gorge pushes the shore out in the north-east."""
    a = (a+180) % 360-180
    r = 735+38*math.sin(rad(a*3+20))+22*math.sin(rad(a*7))
    k = max(0, 1-abs(a-46)/44)
    return r+300*min(1, k*1.7)


def land(a, q):
    """Height of the far land; q metres behind the waterline."""
    a = (a+180) % 360-180
    hill = 95 if 25 < a < 155 else 34+16*math.sin(rad(a*2.3))
    t = min(1, max(0, q/620))
    n = float(fbm([[a*.09+3, q/170]], 3, 7)[0])
    if q < 0:
        return SEA-7
    return -1.5+3.2*min(1, q/26)+hill*(max(0, q-110)/510 if q < 620 else 1)**1.25*(1+.55*n)+4*n*t


def mouth(a):
    """Open sea towards the south, where the ships come in."""
    return abs((a+90+180) % 360-180) < 10


def shore():
    m = MB(0, 5)
    r = m.r
    at = lambda a, q, z: ((near(a)+q)*math.cos(rad(a)), (near(a)+q)*math.sin(rad(a)), z)
    n = 150
    qs = [-6, 0, 26, 70, 130, 210, 310, 430, 560, 700]
    for i in range(n):
        a, b = 360*i/n-180, 360*(i+1)/n-180
        if mouth((a+b)/2):
            continue
        for q0, q1 in zip(qs, qs[1:]):
            V = [at(a, q0, land(a, q0)), at(a, q1, land(a, q1)), at(b, q1, land(b, q1)), at(b, q0, land(b, q0))]
            m.raw(V, [(0, 1, 2, 3)], 'sand' if q1 <= 0 else 'meadow' if q0 < 100 else 'rock_moss')
    # low houses in loose rows along the water and up the first slopes
    k = 0
    while k < 760:
        a, q = r.uniform(-180, 180), abs(r.gauss(0, 1))*95+16
        if mouth(a) or mouth(a+1.5) or mouth(a-1.5) or q > 330:
            continue
        x, y, z = at(a, q, land(a, q))
        w, d, h = r.uniform(9, 20), r.uniform(9, 13), r.choice([5, 6, 8, 11, 14])
        wall, roof = r.choice(WALL), r.choice(ROOF)
        k += 1
        with m.at((x, y, z), a+90+r.choice((0, 0, 90))+r.uniform(-9, 9)):
            P = rect(w, d)
            for e in range(4):
                p, s = P[e], P[(e+1) % 4]
                l = math.hypot(s[0]-p[0], s[1]-p[1])
                m.raw([(*p, -5), (*s, -5), (*s, 1.2), (*p, 1.2)], [(0, 1, 2, 3)], wall)
                m.raw([(*p, 1.2), (*s, 1.2), (*s, h), (*p, h)], [(0, 1, 2, 3)], 'facade' if e % 2 == 0 and r.random() < .5 else wall, [(0, 0), (l/2.6, 0), (l/2.6, h/3), (0, h/3)])
            g = d*.36
            V = [(-w/2-.4, -d/2-.5, h-.2), (w/2+.4, -d/2-.5, h-.2), (w/2+.4, d/2+.5, h-.2), (-w/2-.4, d/2+.5, h-.2), (-w/2-.4, 0, h+g), (w/2+.4, 0, h+g)]
            m.raw(V, [(0, 1, 5, 4), (2, 3, 4, 5)], roof)
            m.raw(V, [(1, 2, 5), (3, 0, 4)], wall)
    # trees as low cones and blobs
    k = 0
    while k < 900:
        a, q = r.uniform(-180, 180), abs(r.gauss(0, 1))*170+10
        if mouth(a) or q > 600:
            continue
        x, y, z = at(a, q, land(a, q))
        s = r.uniform(4, 9)
        k += 1
        with m.at((x, y, z), r.uniform(0, 90)):
            if r.random() < .4:
                m.lathe([(s*.42, -.5), (s*.36, s*.8), (0, s*2.4)], 5, 'leaf_dark')
            else:
                m.lathe([(s*.2, .2), (s*.75, s*.55), (s*.7, s*1.0), (0, s*1.45)], 6, r.choice(['leaf_dark', 'leaf_dark', 'leaf']))
    # tower clusters behind the suburbs
    for a0, count, base in ((-205, 9, 90), (-168, 13, 130), (-128, 9, 100), (-52, 10, 105), (-14, 14, 125), (18, 7, 80), (108, 6, 70), (150, 8, 85)):
        for _ in range(count):
            a, q = a0+r.gauss(0, 6), r.uniform(150, 430)
            if mouth(a):
                continue
            x, y, z = at(a, q, land(a, q))
            w = r.uniform(17, 30)
            h = base*r.uniform(.45, 1.25)
            mt = r.choice(['limestone', 'plaster_white', 'ceramic_white', 'patina', 'brick_pale'])
            with m.at((x, y, z), a+r.uniform(-25, 25)):
                z0, j, k = -8, 0, r.choice([2, 3])
                for t in ((.62, 1), (.45, .78, 1))[k-2]:
                    z1, w1 = h*t, w*(1-.22*j)
                    P = chrect(w1, w1, w1*r.choice([.1, .2, .29]))
                    for e in range(8):
                        p, s = P[e], P[(e+1) % 8]
                        l = math.hypot(s[0]-p[0], s[1]-p[1])
                        q4 = [(*p, z0), (*s, z0), (*s, z1), (*p, z1)]
                        if l < 5 or e % 2:
                            m.raw(q4, [(0, 1, 2, 3)], mt)
                        else:
                            u = .16
                            A, B = np.array(p), np.array(s)
                            c, d = A+(B-A)*u, B-(B-A)*u
                            m.raw([(*p, z0), (*c, z0), (*c, z1), (*p, z1)], [(0, 1, 2, 3)], mt)
                            m.raw([(*d, z0), (*s, z0), (*s, z1), (*d, z1)], [(0, 1, 2, 3)], mt)
                            m.raw([(*c, z0), (*d, z0), (*d, z1), (*c, z1)], [(0, 1, 2, 3)], 'facade', [(0, z0/3.3), (l*.68/3, z0/3.3), (l*.68/3, z1/3.3), (0, z1/3.3)])
                    m.poly([(*p, z1) for p in P], mt)
                    z0, j = z1, j+1
                if r.random() < .5:
                    m.lathe([(w*.2, z0), (w*.13, z0+h*.08), (0, z0+h*.24)], 6, 'patina')
    return m


def west_bridge(m, x0, x1, z0):
    """Road bridge from the old town to the mainland. Origin at its city end, runs towards -x; the far end is closed by a gate."""
    L = x0-x1
    n = round(L/24)
    w = L/n
    deck = lambda x: z0+6.5*math.sin(PI*min(1, max(0, x/L)))**.8
    for i in range(n*2):
        a, b = i*w/2, (i+1)*w/2
        V = [(-a, -3.6, deck(a)), (-b, -3.6, deck(b)), (-b, 3.6, deck(b)), (-a, 3.6, deck(a))]
        m.raw(V, [(0, 3, 2, 1), (0, 1, 2, 3)], 'asphalt')
        U = [(x, y, z-1.3) for x, y, z in V]
        m.raw(V+U, [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7)], 'limestone')
        for s_ in (-1, 1):
            q = [(-a, s_*3.4, deck(a)), (-b, s_*3.4, deck(b)), (-b, s_*3.4, deck(b)+1.05), (-a, s_*3.4, deck(a)+1.05)]
            m.raw(q, [(0, 1, 2, 3), (3, 2, 1, 0)], 'limestone' if m.lod else 'limestone_dark')
        if m.c:
            m.c.raw(V, [(0, 3, 2, 1), (0, 1, 2, 3)], 'c')
            for s_ in (-1, 1):
                q = [(-a, s_*3.4, deck(a)), (-b, s_*3.4, deck(b)), (-b, s_*3.4, deck(b)+1.3), (-a, s_*3.4, deck(a)+1.3)]
                m.c.raw(q, [(0, 1, 2, 3), (3, 2, 1, 0)], 'c')
    for i in range(1, n):
        x = -i*w
        m.box(x-1.6, x+1.6, -3, 3, SEA-6, deck(-x)-1.2, 'limestone_dark')
    for y in (-3.3, 3.3):
        m.box(-L+6, -L+7.6, y-.8, y+.8, z0-1, z0+7, 'limestone', col=True)
    m.box(-L+6.2, -L+7.4, -3, 3, z0-.5, z0+4.2, 'patina', col=True)
    m.box(-L+6, -L+7.6, -4.2, 4.2, z0+6, z0+7.4, 'limestone', col=True)


if __name__ == '__main__':
    x0 = -563
    nx.reset()
    REG['west_bridge'] = lambda m: west_bridge(m, x0, -near(math.degrees(math.atan2(60, -745)))-14, .16)
    make('west_bridge', REG['west_bridge'], dist=3, lods=2)
    nx.reset()
    M = nx.Model('skyline_far')
    m = shore()
    M.add(m.build('skyline_far', None), 'skyline_far', ao=False)
    M.export('city', ao_rays=0)
