"""Gulls and pigeons: a body and two wings that the runtime flaps (Runtime/World/Wildlife.cs).   Run: python city_birds.py"""
from city_lib import *


def bird(name, L, body, wing, tip, beak, span, chord):
    nx.reset()
    M = nx.Model(name)
    m = MB(0)
    rings = [(-.52, .02, .0), (-.38, .07, .0), (-.12, .15, -.01), (.12, .15, .0), (.28, .1, .05), (.36, .085, .09), (.44, .07, .1), (.5, .02, .09)]
    G = [[(L*r*.85*math.cos(a), L*y, L*(z+r*math.sin(a))) for a in np.linspace(0, 2*PI, 9)] for y, r, z in rings]
    m.sheet(G, body)
    m.raw([(0, L*.49, L*.1), (L*.018, L*.48, L*.07), (-L*.018, L*.48, L*.07), (0, L*.6, L*.07)], [(0, 1, 3), (2, 0, 3), (1, 2, 3)], beak)
    m.raw([(-L*.05, -L*.45, L*.01), (L*.05, -L*.45, L*.01), (L*.12, -L*.72, L*.0), (-L*.12, -L*.72, L*.0)], [(0, 1, 2, 3), (3, 2, 1, 0)], wing)
    M.add(m.build('body', 60), 'body', ao=False)
    for s, n in ((1, 'wing_r'), (-1, 'wing_l')):
        m = MB(0)
        x0, x1, x2 = s*L*.08, s*span*.5, s*span
        P = [(x0, L*.2, L*.08), (x1, L*.24, L*.13), (x2, L*.02, L*.08), (x1, L*.24-chord, L*.12), (x0, L*.2-chord*1.15, L*.07)]
        m.raw(P, [(0, 1, 3, 4), (4, 3, 1, 0)], wing)
        m.raw(P, [(1, 2, 3), (3, 2, 1)], tip)
        M.add(m.build(n, None), n, pivot=(x0, 0, L*.08), ao=False)
    M.export('city', ao_rays=0)


if __name__ == '__main__':
    bird('gull', .46, 'plaster_white', 'limestone', 'steel_dark', 'sign_amber', .62, .17)
    bird('pigeon', .32, 'steel', 'concrete', 'steel_dark', 'terracotta', .34, .15)
