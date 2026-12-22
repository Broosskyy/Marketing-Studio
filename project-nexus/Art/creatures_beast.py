"""Two enemy families of the combat area: the Syndicate's brass hound (furnace machine, millimetres) and the fold wraith (cubes)."""
from kit import *
from creatures_mech import IB, SD, CU, BR, CR, EM, LD, sph, grill
from voxkit import *
import numpy as np, math


def _side(s, *obs):
    """Build on the right side, mirror for the left."""
    return [o if s > 0 else nx.move(o, scale=(-1, 1, 1)) for o in obs]


def _bone(a, b, ra, rb, m, belly=1.0, seg=14, sq=1.0):
    """Tapered limb between two points with a muscle bulge, as a closed sweep."""
    a, b = np.array(a, float), np.array(b, float)
    P = [a+(b-a)*t for t in np.linspace(0, 1, 9)]
    k = [(ra+(rb-ra)*t)*(1+(belly-1)*math.sin(math.pi*min(1, t*1.5))) for t in np.linspace(0, 1, 9)]
    k[0] *= .72
    k[-1] *= .78
    c = [(math.cos(2*math.pi*i/seg)*S, math.sin(2*math.pi*i/seg)*S*sq) for i in range(seg)]
    return fin(nx.sweep([p*S for p in P], c, m, scale=k, up=(0, 1, 0)), 40)


def brass_hound():
    """Coursing hound, 1.05 m at the shoulder. Furnace in the ribs, lantern eyes, plated spine, sprung legs."""
    b = Build('brass_hound', 'creatures')
    b.node('body', (0, -40, 760))
    a = lambda *o: b.add('body', *o)
    # trunk: deep chest, narrow waist, round croup
    a(loft([(-452, 40, 44, 772, 2.2, SD), (-446, 74, 80, 770, 2.3, CU), (-430, 104, 108, 766, 2.4, CU), (-420, 104, 108, 766, 2.4), (-330, 126, 132, 764, 2.4), (-230, 112, 112, 772, 2.3),
            (-150, 84, 84, 786, 2.2, SD), (-60, 72, 76, 790, 2.2, SD), (-20, 80, 88, 786, 2.2), (30, 112, 134, 762, 2.4), (170, 138, 186, 734, 2.5), (290, 138, 184, 738, 2.5), (372, 110, 140, 764, 2.4, CU),
            (384, 104, 132, 768, 2.4, CU), (396, 84, 104, 782, 2.3, SD), (420, 64, 80, 792, 2.2, SD)], IB, 28))
    # waist bellows
    a(*[torus(80-abs(y+95)*.06, 8, SD if i % 2 else CU, (0, y, 788), 'y', 22, 6) for i, y in enumerate(range(-150, -30, 22))])
    # furnace ribs: a glowing plate behind five curved bars on each flank
    for s in (1, -1):
        g = [line(slab([(70, 650, 30), (250, 632, 40), (300, 740, 40), (240, 838, 40), (80, 830, 30)], [(0, 0), (2, 6)], EM, at=133))]
        g += [frame([(66+i*46, 610, 20), (58+i*46, 700, 40), (66+i*46, 800, 40), (92+i*46, 872, 0)], 17, 12, BR if i % 2 == 0 else CU, c=3, x=141-abs(i-2)*2) for i in range(5)]
        g += [screw((139, y, z), 8, BR, 0, 6) for y, z in ((40, 660), (40, 820), (318, 690), (318, 800))]
        # shoulder and haunch shields, stepped like a deco fan
        g += [slab([(180, 700, 40), (300, 690, 60), (350, 800, 60), (290, 900, 50), (200, 890, 40)], [(0, 0), (5, 10), (13, 10), (15, 6)], IB, at=140+0)]
        g += [slab([(-400, 660, 50), (-280, 640, 70), (-210, 740, 70), (-250, 860, 60), (-380, 860, 50)], [(0, 0), (5, 10), (14, 10), (16, 5)], IB, at=116)]
        g += [line(slab([(-372+i*34, 700, 3), (-358+i*34, 700, 3), (-344+i*34, 820, 3), (-358+i*34, 820, 3)], [(0, 0), (1, 3)], GA_, at=132)) for i, GA_ in enumerate((BR, CR, BR))]
        a(*_side(s, *g))
    # spine: overlapping plates that rise over the shoulders
    for i in range(9):
        y = -400+i*92
        z = 878+36*math.sin(max(0, (i-3))/5*math.pi*.62)-(20 if i in (3, 4) else 0)-(6 if i < 2 else 0)
        w = (46, 54, 50, 38, 38, 52, 60, 56, 44)[i]
        p = slab([(-w, 0, 8), (w, 0, 8), (w*.72, 26, 12), (0, 44+(8 if i > 4 else 0), 14), (-w*.72, 26, 12)], rim(42, 9), BR if i % 2 else IB, 'y', at=0)
        a(nx.move(p, (0, (y+10)*S, (z-24)*S), (9, 0, 0)))
    a(hose([(60, -380, 850, 0), (74, -200, 850, 60), (66, -60, 846, 50), (84, 60, 880, 0)], 9, LD, 8), hose([(-60, -380, 850, 0), (-74, -200, 850, 60), (-66, -60, 846, 50), (-84, 60, 880, 0)], 9, LD, 8))
    # twin exhausts beside the croup
    for s in (1, -1):
        q = lathe([(0, 0), (20, 0), (20, 70), (27, 74), (27, 88), (20, 92), (24, 130), (30, 138), (24, 142), (16, 120)], SD, seg=14, mats=[None, None, CU, CU, CU, None, CU, EM, EM])
        nx.move(q, (s*58*S, -372*S, 842*S), (118, 0, 0))
        a(q)
    b.sock('exhaust', (0, -520, 900))
    # the weak spot: a regulator in the chest
    b.node('core', (0, 404, 770), 'body')
    b.add('core', torus(62, 11, BR, (0, 408, 742), 'y', 28, 8), *[nx.move(nx.box((10*S, 14*S, 46*S), (0, 0, 78*S), BR, .002), (0, 408*S, 742*S), (0, k*60, 0)) for k in range(6)], line(lathe([(56, 404), (50, 416), (22, 430), (0, 432)], EM, (0, 0, 742), 'y', 24)), torus(28, 5, SD, (0, 430, 742), 'y', 20, 6))

    # neck and head
    b.node('neck', (0, 380, 850), 'body')
    n = lambda *o: b.add('neck', *o)
    for i in range(6):
        t = i/5
        c = (0, 380+t*150, 850+t*150)
        q = lathe([(0, -17), (76-26*t, -17), (86-26*t, -10), (86-26*t, 8), (74-26*t, 15), (0, 15)], IB if i % 2 == 0 else CU, seg=20, ax='z')
        n(nx.move(q, [v*S for v in c], (-46, 0, 0)))
    n(rod(44, -20, 200, SD, seg=16, ax='z'))
    nx.move(b.p['neck'][-1], (0, 372*S, 842*S), (-46, 0, 0))
    for i in range(5):   # mane of fins, longest in the middle
        y, z, l = 356+i*34, 922+i*33, (44, 62, 70, 60, 40)[i]
        f = slab([(-6, 0, 3), (34, 6, 6), (-l*.5, l, 3), (-l*.8, l*.9, 4)], rim(5, 2), BR if i % 2 == 0 else IB, at=0)
        n(nx.move(f, (0, y*S, z*S), (14, 0, 0)))
    b.node('head', (0, 540, 1006), 'neck')
    h = lambda *o: b.add('head', *o)
    h(loft([(470, 40, 40, 1016, 2.4, SD), (478, 66, 62, 1016, 2.5, CU), (494, 72, 68, 1016, 2.5, CU), (500, 72, 68, 1016, 2.5), (580, 70, 66, 1018, 2.6), (640, 54, 48, 1010, 2.6, CU), (652, 52, 44, 1008, 2.6, CU),
            (660, 48, 40, 1006, 2.6), (790, 34, 27, 996, 2.7), (838, 30, 24, 992, 2.6, CU), (850, 24, 18, 992, 2.4, SD), (856, 12, 10, 992, 2.2, SD)], IB, 24))
    h(slab([(-20, 0, 6), (20, 0, 6), (13, 22, 6), (-13, 22, 6)], rim(170, 8), BR, 'y', at=0))
    nx.move(b.p['head'][-1], (0, 672*S, 1050*S), (-9.5, 0, 0))
    for s in (1, -1):
        o = [lathe([(0, 0), (30, 0), (34, 6), (34, 22), (28, 28), (22, 24)], BR, seg=20, ax='x'), line(lathe([(24, 20), (18, 30), (0, 34)], CR, seg=18, ax='x'))]
        for q in o:
            nx.move(q, (46*S, 608*S, 1030*S), (0, 0, 24))
        # swept ears
        ear = slab([(0, 0, 6), (52, 6, 14), (-30, 150, 6), (-62, 170, 3), (-30, 60, 20)], rim(6, 2.5), BR, at=0)
        nx.move(ear, (52*S, 508*S, 1060*S), (0, 14, 0))
        inner = line(slab([(6, 14, 4), (34, 18, 6), (-26, 116, 4), (-40, 122, 3)], rim(2, .5), CR, at=0))
        nx.move(inner, (59*S, 508*S, 1062*S), (0, 14, 0))
        teeth = [horn([(26-i*1.4, 690+i*36, 980), (27-i*1.4, 692+i*36, 958), (24-i*1.4, 700+i*36, 944)], 7, 'steel', .8, 6) for i in range(4)]
        h(*_side(s, *o, ear, inner, *teeth))
    b.node('jaw', (0, 600, 968), 'head')
    j = lambda *o: b.add('jaw', *o)
    j(loft([(580, 34, 22, 962, 2.4, CU), (592, 46, 28, 958, 2.5, CU), (600, 46, 28, 958, 2.5), (700, 32, 17, 952, 2.6), (800, 25, 14, 952, 2.6, CU), (816, 16, 9, 954, 2.4, SD)], IB, 18))
    for s in (1, -1):
        j(*_side(s, *[horn([(22-i*1.4, 706+i*34, 958), (23-i*1.4, 708+i*34, 976), (20-i*1.4, 714+i*34, 990)], 6, 'steel', .8, 6) for i in range(3)], lathe([(0, 40), (22, 40), (26, 46), (22, 56), (0, 56)], CU, (0, 604, 968), 'x', 14)))
    j(line(slab([(-14, 640, 6), (14, 640, 6), (10, 760, 6), (-10, 760, 6)], rim(3, 1), EM, 'z', at=968)))
    b.sock('mouth', (0, 830, 980), 'head')

    # segmented tail with a blade
    for i in range(3):
        nme = f'tail_{i+1}'
        y0, z0 = -446-i*130, 800+i*34
        b.node(nme, (0, y0, z0), f'tail_{i}' if i else 'body')
        r = 26-i*6
        parts = [_bone((0, y0, z0), (0, y0-126, z0+34), r, r-5, SD, 1.0, 10)]
        parts += [nx.move(torus(r+4, 5, BR if k % 2 else CU, (0, 0, 0), 'y', 16, 6), (0, (y0-24-k*34)*S, (z0+6+k*9)*S), (-15, 0, 0)) for k in range(3)]
        b.add(nme, *parts)
    b.add('tail_3', slab([(-836, 902, 6), (-900, 940, 20), (-1010, 1010, 3), (-930, 900, 20), (-850, 880, 8)], rim(7, 4), BR), line(slab([(-868, 910, 4), (-960, 966, 3), (-900, 906, 6)], rim(8.4, 1), CR)))

    # legs: thigh_ and shin_ with sprung struts, paws with claws
    for s, sd in ((-1, 'l'), (1, 'r')):
        # front
        hip, knee, ankle = (150, 262, 770), (170, 214, 440), (170, 262, 110)
        t, m = 'thigh_f'+sd, 'shin_f'+sd
        b.node(t, (s*hip[0], hip[1], hip[2]), 'body')
        b.add(t, *_side(s, _bone(hip, knee, 62, 34, IB, 1.18, 16, 1.25), lathe([(0, -26), (46, -26), (56, -18), (56, 24), (46, 34), (26, 34), (22, 40), (0, 40)], BR, hip, 'x', 20, [None, CU, CU, CU, None, BR, None]),
                        rod(9, 520, 700, CU, (176, 286, 0), 'z', 10, 3), rod(14, 560, 640, SD, (176, 286, 0), 'z', 12, 3)))
        b.node(m, (s*knee[0], knee[1], knee[2]), t)
        b.add(m, *_side(s, lathe([(0, -34), (34, -34), (42, -28), (42, 28), (34, 34), (0, 34)], CU, knee, 'x', 18), screw((206, knee[1], knee[2]), 17, BR, 0, 6), _bone(knee, (170, 258, 62), 34, 24, IB, 1.12, 14, 1.2), torus(30, 7, CU, (170, 256, 100), 'z', 16, 6),
                        torus(27, 6, BR, (170, 234, 300), 'z', 16, 6), torus(24, 6, BR, (170, 246, 220), 'z', 16, 6), *_paw(170, 262)))
        # rear, with the hock behind
        hip, knee, hock, ankle = (136, -330, 780), (170, -214, 480), (170, -430, 290), (170, -396, 90)
        t, m = 'thigh_r'+sd, 'shin_r'+sd
        b.node(t, (s*hip[0], hip[1], hip[2]), 'body')
        b.add(t, *_side(s, _bone(hip, knee, 88, 40, IB, 1.16, 18, 1.35), lathe([(0, -26), (58, -26), (68, -18), (68, 24), (56, 34), (32, 34), (28, 40), (0, 40)], BR, hip, 'x', 22, [None, CU, CU, CU, None, BR, None]),
                        slab([(-336, 640, 30), (-250, 560, 30), (-206, 610, 30), (-262, 730, 40)], [(0, 0), (4, 8), (12, 8), (14, 4)], CU, at=170)))
        b.node(m, (s*knee[0], knee[1], knee[2]), t)
        b.add(m, *_side(s, lathe([(0, -36), (36, -36), (44, -30), (44, 30), (36, 36), (0, 36)], CU, knee, 'x', 18), screw((208, knee[1], knee[2]), 18, BR, 0, 6), _bone(knee, hock, 38, 27, IB, 1.1, 14, 1.2),
                        lathe([(0, -26), (28, -26), (34, -20), (34, 20), (28, 26), (0, 26)], CU, hock, 'x', 16), _bone(hock, (170, -394, 60), 27, 23, IB, 1.0, 12, 1.2), torus(29, 7, CU, (170, -398, 104), 'z', 16, 6), torus(29, 6, BR, (170, -412, 190), 'z', 16, 6), *_paw(170, -390)))
    return b.done(ao=.35), dict(c=(0, .1, .68), d=4.3, yaw=38, pitch=12, yaw2=100, pitch2=5, pose={'jaw': (-14, 0, 0)})


def _paw(x, y):
    """Foot with rubber sole and three hooked claws, toes forward."""
    o = [slab([(y-66, 0, 6), (y+74, 0, 8), (y+88, 26, 10), (y+40, 74, 22), (y-20, 96, 24), (y-70, 60, 18)], rim(44, 9, 12, CU, 4, 3), IB, at=x), slab([(y-68, 0), (y+76, 0), (y+76, 12, 3), (y-68, 12, 3)], rim(48, 3), 'rubber', at=x)]
    return o+[horn([(x+dx, y+70, 34), (x+dx*1.15, y+108, 34), (x+dx*1.2, y+128, 6)], 12, 'steel', .8, 7) for dx in (-28, 0, 28)]


def fold_wraith():
    """Floating judge of the Fold, 2.7 m: a body cut into slices with nothing between them, one caught light, a mask, sleeves that end in blades."""
    c = .06
    b = Build('fold_wraith', 'creatures', 1)
    b.node('body', (0, 0, 1.4))
    V = lambda: Vox(c, (-2, -1.6, 0), (2, 1.6, 3.6))
    v = V()
    B = v.box
    # slices: height, half width, back, front, shift, colour. The gaps stay open.
    S_ = ((13, 2, -2, 1, 1, BK), (15, 3, -3, 1, 0, BK), (18, 3, -3, 2, -1, VI), (20, 4, -3, 2, 0, BK), (23, 4, -4, 3, 1, BK), (26, 5, -4, 3, 0, BK), (29, 6, -4, 3, 0, BK), (32, 7, -4, 3, 0, BK))
    for z, w, d0, d1, sx, m in S_:
        B((-w+sx, d0, z), (w+sx, d1, z+(1 if m == VI else 2)), m)
        if w > 3:   # bright cut edge on alternating sides
            k = 1 if (z//3) % 2 else -1
            B((min(k*w, k*(w-1))+sx, d0, z+1), (max(k*w, k*(w-1))+sx, d1, z+2), MA if k > 0 else CY)
            B((-w+1+sx, d1-1, z), (-1+sx, d1, z+2), VI)
            B((1+sx, d1-1, z), (w-1+sx, d1, z+2), VI)
    B((-9, -4, 34), (9, 2, 36), BK)
    B((-10, -3, 36), (-4, 2, 37), VI)
    B((4, -3, 36), (10, 2, 37), VI)
    for k in (-1, 1):   # collar horns
        for i in range(5):
            x = k*(6+i)
            B((min(x, x+k), -5-i//2, 37+i*2), (max(x, x+k), -3-i//2, 40+i*2), (VI, VI, MA, CY, WH)[i])
    for i in range(6):  # spine
        B((-1, -6+(i % 2), 16+i*3), (1, -4, 18+i*3), CY if i % 2 else MA)
    b.add('body', v.out(.07), *studs(v))
    # the light that holds the slices together
    b.node('core', (0, 0, 1.7), 'body')
    v = V()
    B = v.box
    B((-1, -1, 14), (1, 1, 34), MA)
    B((-1, 3, 26), (1, 4, 32), WH)
    B((-2, 3, 27), (2, 4, 31), MA)
    b.add('core', v.out(.05))
    # hood and mask
    b.node('head', (0, 0, 2.24), 'body')
    v = V()
    B = v.box
    B((-3, -3, 37), (3, 1, 39), BK)
    B((-5, -5, 39), (5, 1, 47), BK)
    B((-4, -7, 41), (4, 2, 49), BK)
    B((-3, -9, 45), (3, 0, 51), BK)
    B((-2, -11, 48), (2, -4, 53), VI)
    B((-1, -14, 50), (1, -9, 54), MA)
    B((-6, -4, 40), (-5, 2, 48), VI)
    B((5, -4, 40), (6, 2, 48), VI)
    B((-5, 1, 47), (5, 3, 49), VI)
    v.art(['.wwwwww.', 'wwwwwwww', 'wwwwwwww', 'wkkwwkkw', 'wkmwwmkw', 'wwwwwwww', '.wwwwww.', '.wwkkww.', '..wkkw..', '..wwww..', '...ww...'], (-4, 1, 36), 'xz', {'w': WH, 'k': BK, 'm': MA}, 1)
    B((-1, 2, 41), (1, 3, 45), WH)
    B((-1, 2, 45), (0, 3, 47), MA)
    b.add('head', v.out(.07), *studs(v))
    # hanging sleeves, sliced as well, then long blades of light
    for s, sd in ((-1, 'l'), (1, 'r')):
        n = 'arm_'+sd
        b.node(n, (s*.62, 0, 2.08), 'body')
        v = V()
        L = lambda a, e, m: v.box((s*a[0], a[1], a[2]), (s*e[0], e[1], e[2]), m)
        for i, (z, x0, x1, y0, y1) in enumerate(((32, 9, 13, -2, 2), (29, 10, 13, -2, 2), (26, 10, 14, -2, 3), (23, 10, 15, -3, 4), (20, 11, 16, -3, 5))):
            L((x0, y0, z), (x1, y1, z+2), BK)
            L((x1-1, y0, z), (x1, y1, z+1), VI if i % 2 else MA)
        L((11, 0, 19), (13, 2, 34), VI)
        b.add(n, v.out(.07), *studs(v))
        m = 'blade_'+sd
        b.node(m, (s*.76, .06, 1.2), n)
        v = V()
        for i in range(8):
            w = 3 if i < 2 else 2 if i < 6 else 1
            L((12, i, 18-i*2), (12+w, i+2, 21-i*2), WH if i in (0, 7) else CY)
            if i % 2:
                L((11, i, 19-i*2), (12, i+1, 21-i*2), MA)
        b.add(m, v.out(.08))
    # rags of space under the body
    for i, (x, y, l) in enumerate(((-2, -1, 7), (1, -2, 9), (-1, 0, 11), (2, 0, 6))):
        n = f'rag_{i+1}'
        b.node(n, (x*c, y*c, 13*c), 'body')
        v = V()
        for k in range(0, l, 2):
            w = 2 if k < l//2 else 1
            v.box((x+(k//4 % 2), y, 11-k), (x+w+(k//4 % 2), y+w, 12-k if w == 1 else 13-k), (BK, VI, MA)[min(2, k*3//l)])
        b.add(n, v.out(.05))
    # halo of broken cubes, turns on its own
    b.node('halo', (0, -.46, 2.56), 'body')
    for i in range(16):
        if i in (3, 4, 11):
            continue
        t = math.radians(i*22.5)
        k = .075 if i % 4 == 0 else .045
        q = nx.box((k*2, k*1.2, k*2), (0, 0, 0), (MA, CY, VI, VI)[i % 4], .008)
        b.add('halo', nx.move(q, (math.sin(t)*.72, -.46, 2.56+math.cos(t)*.72), (0, math.degrees(t)+(14 if i % 2 else 0), 0)))
    b.sock('muzzle', (0, .4, 1.74), 'body')
    return b.done(ao=.35, scale=.9), dict(c=(0, 0, 1.75), d=8.2, yaw=28, pitch=6, yaw2=140, pitch2=10, ground=True)


BEAST = dict(brass_hound=brass_hound, fold_wraith=fold_wraith)
