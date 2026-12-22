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
    harbour_quay=((-60, -376, 2.1), (60, -410, 9), 22, .3),
    customs_yard=((-150, -309, 2.6), (-152, -374, 5), 20, .3),
    oldtown_roofs=((-443, 47, 27.5), (-396, 58, 21.5), 22, .2),
    skyline=((-250, -70, 70), (-700, 60, 30), 28, 0),
    harbour_yard=((-152, -318, 2.0), (-150, -372, 5), 24, .3),
    works_air=((560, -430, 110), (420, -260, 6), 30, 0),
    works_street=((392, -196, 1.9), (376, -250, 7), 22, .3),
    tech_air=((575, -70, 120), (410, 90, 14), 32, 0),
    tech_plaza=((394, 62, 1.9), (408, 130, 9), 20, .3),
    tech_street=((300, 60, 1.9), (296, 110, 9), 22, .3),
    customs_hall=((-12, 0, 1.8), (6, 4, 1.6), 16, 1.0, 'customs_house'),
    customs_office=((-8.5, -1.6, 6.8), (-13, -9, 6), 16, 1.0, 'customs_house'),
    station_hall=((-14, 11, 1.9), (4, -8, 6), 16, .6, 'station_hall'),
    station_platform=((30, -16.3, 11.0), (0, -17.5, 10.6), 20, .3, 'station_hall'),
    tea_room=((5.6, 4.8, 1.75), (-3, -4, 1.2), 16, 1.0, 'tea_house'),
    home=((-.2, 5.6, 8.4), (-6, -5, 7.4), 16, 1.0, 'tenement'),
    lab=((-9, 9, 1.8), (2, -2, 3), 16, .7, 'research_lab'),
    foundry=((-20, 11, 1.9), (6, -8, 4), 18, .8, 'foundry'),
    dome=((0, 17, 1.9), (0, -3, 7), 16, .8, 'tech_dome'),
    post=((0, 62, 3), (0, 10, 12), 24, .2, 'post_office'),
    post_roof=((-19, -17, 22.4), (6, 8, 20), 20, .2, 'post_office'),
    undercroft=((-7, -45, 3.0), (3, 20, 5), 18, 1.4, None),
    engine=((-9, 17.5, 3), (0, 27, 6), 20, 1.2, None),
    metro=((3, -24, 1.8), (-2, 10, 2), 18, 1.0, None),
    gorge_air=((250, 230, 150), (470, 500, 40), 26, 0),
    gorge_rim=((357, 508, 35.8), (478, 508, 74), 20, .1),
    gorge_floor=((462, 352, 1.4), (446, 480, 24), 18, .5),
    gorge_isles=((540, 474, 71), (470, 520, 92), 20, 0),
    gorge_far=((150, -60, 60), (470, 500, 90), 40, 0),
    all_air=((-60, -900, 520), (0, -40, 0), 30, 0),
    all_top=((0, -60, 1500), (0, -30, 0), 42, 0),
)


def u(p):
    x, y, z = p
    if z < 6 and P.isle_of(x, y):
        z += (P.Z(x, y) if P.isle_of(x, y) else 0)+P.G
    return (x, z, y)


if __name__ == '__main__':
    out = sys.argv[1]
    for n in sys.argv[2:]:
        c, t, lens, ex, *place = VIEWS[n]
        if place:                      # cameras inside a place use its local coordinates
            import city_layout2 as L2
            o = L2.METRO if n == 'metro' else L2.UNDER
            f = (lambda p: (*L2.local(place[0], p[0], p[1]), p[2]+L2.base(place[0]))) if place[0] else (lambda p: (o[0]+p[0], o[1]+p[1], p[2]))
            c, t = f(c), f(t)
            V.MAXD = 400
            V.VIEWS[n] = ((c[0], c[2], c[1]), (t[0], t[2], t[1]), lens, ex)
            V.view(n, os.path.join(out, n+'.png'), samples=20)
            continue
        V.VIEWS[n] = (u(c), (t[0], t[2]+(P.Z(t[0], t[1]) if t[2] < 12 and P.isle_of(t[0], t[1]) else 0), t[1]), lens, ex)
        V.MAXD = 2600 if n.startswith('all') else 1000
        V.view(n, os.path.join(out, n+'.png'))
