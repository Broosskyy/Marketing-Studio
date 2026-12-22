"""Blender previews of the V2 districts. Cameras in plan coordinates (x east, y north, z up).
Run: python city_preview2.py <folder> view ...
"""
import os
import sys

import city_plan2 as P
import city_preview as V

# name -> (camera, target, lens, exposure); a camera height below 6 counts from the ground
VIEWS = dict(
    oldtown_air=((-250, -90, 120), (-405, 100, 12), 32, 0),
    oldtown_lane=((-349, 38, 1.7), (-337, 90, 6), 22, .5),
    oldtown_square=((-296, 70, 1.8), (-318, 106, 5), 20, .3),
    oldtown_ring=((-512, 70, 1.8), (-500, 140, 6), 24, .3),
    station_air=((-250, -400, 120), (-400, -230, 6), 32, 0),
    station_square=((-306, -262, 1.9), (-352, -212, 7), 22, .3),
    station_street=((-490, -322, 1.8), (-500, -270, 6), 24, .3),
    harbour_air=((-170, -540, 95), (10, -360, 5), 30, 0),
    harbour_quay=((-88, -391, 1.9), (0, -386, 8), 22, .3),
    harbour_yard=((-152, -318, 2.0), (-150, -372, 5), 24, .3),
    works_air=((560, -430, 110), (420, -260, 6), 30, 0),
    works_street=((392, -196, 1.9), (376, -250, 7), 22, .3),
    tech_air=((575, -70, 120), (410, 90, 14), 32, 0),
    tech_plaza=((394, 62, 1.9), (408, 130, 9), 20, .3),
    tech_street=((300, 60, 1.9), (296, 110, 9), 22, .3),
    all_air=((-60, -900, 520), (0, -40, 0), 30, 0),
    all_top=((0, -60, 1500), (0, -30, 0), 42, 0),
)


def u(p):
    x, y, z = p
    if z < 6:
        z += (P.Z(x, y) if P.isle_of(x, y) else 0)+P.G
    return (x, z, y)


if __name__ == '__main__':
    out = sys.argv[1]
    for n in sys.argv[2:]:
        c, t, lens, ex = VIEWS[n]
        V.VIEWS[n] = (u(c), (t[0], t[2]+(P.Z(t[0], t[1]) if t[2] < 12 and P.isle_of(t[0], t[1]) else 0), t[1]), lens, ex)
        V.MAXD = 2600 if n.startswith('all') else 1000
        V.view(n, os.path.join(out, n+'.png'))
