"""Anomaly foot soldiers and pixel variants (voxels). Coordinates of box() are cube indices."""
from voxkit import *
from kit import Build
import numpy as np, math

def px_skitter():
    """Swarm biter: more mouth than animal. 1.2 m long, 0.8 m tall."""
    c = .1; b = Build('px_skitter', 'creatures', 1); b.node('body')
    v = Vox(c, (-.8, -1, 0), (.8, 1, 1.3)); B = v.box
    B((-3, -5, 3), (3, 4, 6), BK); B((-4, -4, 4), (4, 3, 6), BK); B((-3, -4, 6), (3, 2, 7), MA); B((-4, -3, 5), (4, 1, 6), MA); B((-2, -3, 7), (2, 0, 8), MA)          # carapace steps
    B((-1, -5, 6), (1, 2, 9), BK); B((-1, -4, 8), (1, -3, 9), YE); B((-1, -1, 8), (1, 0, 9), YE); [B((-5, y, 5), (5, y+1, 6), BK) for y in (-2, 0)]; B((-3, -3, 6), (3, -2, 7), VI)
    B((-2, -7, 4), (2, -5, 6), BK); B((-1, -8, 5), (1, -6, 6), VI); B((-1, -9, 6), (1, -8, 8), OR)                                                              # stub tail
    B((-4, 3, 6), (4, 6, 8), BK); B((-4, 5, 6), (4, 7, 7), VI); [B((x, 6, 5), (x+1, 7, 6), WH) for x in (-4, -2, 1, 3)]; B((-3, 3, 4), (3, 4, 6), OR); B((-2, 4, 8), (3, 5, 9), VI)   # snout and upper teeth
    B((-5, 4, 7), (-1, 6, 10), BK); B((-4, 5, 8), (-1, 7, 10), WH); B((-3, 6, 8), (-1, 8, 9), CY); B((-3, 7, 8), (-2, 8, 9), BK)                                  # one big eye ...
    B((2, 5, 8), (4, 7, 9), LI); B((3, 6, 8), (4, 7, 9), BK); B((3, 3, 8), (4, 4, 11), VI); B((3, 2, 10), (4, 3, 12), OR)                                          # ... one small, one horn
    b.add('body', v.out(.1), *studs(v)); b.node('jaw', (0, .3, .4)); v = Vox(c, (-.8, 0, 0), (.8, 1.1, 1)); B = v.box
    B((-4, 3, 2), (4, 8, 4), BK); B((-5, 3, 3), (-4, 6, 5), VI); B((4, 3, 3), (5, 6, 5), VI); B((-3, 3, 3), (3, 7, 4), OR); B((-4, 7, 2), (4, 9, 3), VI); [B((x, 7, 4), (x+1, 8, 5+(x % 4 == 0)), WH) for x in (-4, -2, 1, 3)]; [B((s, 5, 4), (s+1, 6, 5), WH) for s in (-4, 3)]
    b.add('jaw', v.out(.1), *studs(v))
    for i, (sd, y) in enumerate(((-1, 2), (1, 2), (-1, -1), (1, -1), (-1, -4), (1, -4))):
        n = f'leg_{i+1}'; b.node(n, (sd*.4, y*c+.05, .5)); v = Vox(c, (-1.4, -1.2, 0), (1.4, 1, 1)); k = {2: 2, -1: 0, -4: -2}[y]
        def L(a, e, m): v.box((sd*a[0], y+a[1], a[2]), (sd*e[0], y+e[1], e[2]), m)
        L((3, 0, 4), (6, 1, 5), VI); L((5, k//2, 5), (7, k//2+1, 8), BK); L((6, k//2, 7), (8, k//2+1, 8), CY if i % 3 else LI); L((7, k, 3), (9, k+1, 7), BK); L((8, k, 0), (10, k+1, 4), VI); L((9, k, 0), (11, k+1, 1), OR); L((8, k//2, 4), (9, k+1, 6), VI)
        b.add(n, v.out(.1), *studs(v))
    b.sock('mouth', (0, .7, .5)); return b.done(ao=.35, scale=.8), dict(c=(0, 0, .5), d=4.6, yaw=32, pitch=12, yaw2=120, pose={'jaw': (-22, 0, 0)})

def px_lancer():
    """Ranged walker, 2.3 m: stilt legs, hooded wedge head, lance cannon for a right arm."""
    c = .1; b = Build('px_lancer', 'creatures', 1); b.node('pelvis', (0, 0, 1.0)); V = lambda: Vox(c, (-1.6, -1.4, 0), (1.6, 2.2, 2.8))
    v = V(); B = v.box; B((-3, -2, 9), (3, 2, 11), BK); B((-2, -3, 10), (2, 3, 12), VI); B((-4, -1, 9), (4, 1, 11), VI); B((-1, 2, 9), (1, 3, 12), CY); B((-1, -4, 8), (1, -2, 11), BK); B((-1, -5, 6), (1, -4, 9), OR); b.add('pelvis', v.out(.1), *studs(v))
    b.node('torso', (0, 0, 1.2), 'pelvis'); v = V(); B = v.box
    B((-2, -2, 12), (2, 2, 14), BK); B((-4, -3, 14), (4, 3, 18), BK); B((-5, -2, 16), (5, 2, 19), BK); B((-4, 3, 15), (4, 4, 18), CY); B((-3, 3, 13), (3, 4, 15), VI); B((-1, 3, 13), (1, 5, 19), BK); B((-1, 4, 15), (1, 6, 17), WH); B((-1, 5, 15), (1, 6, 16), OR)
    B((-6, -3, 18), (-3, 3, 20), VI); B((3, -3, 18), (6, 3, 20), VI); B((-6, -2, 20), (-4, 2, 21), CY); B((4, -2, 20), (7, 2, 21), CY); B((-3, -5, 13), (3, -3, 19), VI); B((-2, -6, 14), (2, -5, 21), BK); [B((-2, -7, z), (2, -6, z+1), LI) for z in (14, 16, 18)]; B((1, -6, 21), (2, -5, 24), OR)
    b.add('torso', v.out(.1), *studs(v)); b.node('head', (0, 0, 1.95), 'torso'); v = V(); B = v.box
    B((-2, -2, 19), (2, 2, 21), VI); B((-3, -3, 21), (3, 3, 24), BK); B((-2, 2, 21), (2, 5, 23), BK); B((-3, -4, 24), (3, 4, 25), CY); B((-2, -5, 25), (2, 3, 26), CY); B((-1, -7, 25), (1, -3, 27), CY); B((-1, -8, 26), (1, -6, 27), WH); B((-4, -3, 21), (-3, 2, 25), VI); B((3, -3, 21), (4, 2, 25), VI)
    B((-1, 5, 20), (1, 6, 24), WH); B((-1, 5, 21), (1, 6, 23), MA); B((2, 3, 22), (3, 4, 23), LI); B((-3, 3, 21), (-2, 4, 22), LI); b.add('head', v.out(.1), *studs(v))
    b.node('arm_l', (-.6, 0, 1.85), 'torso'); v = V(); B = v.box   # hooked shield arm
    B((-8, -1, 17), (-5, 2, 20), BK); B((-9, -2, 18), (-7, 2, 21), VI); B((-8, 0, 12), (-6, 2, 17), BK); B((-9, 0, 10), (-6, 4, 13), VI); B((-8, 3, 9), (-6, 7, 12), BK); B((-10, 4, 6), (-9, 8, 16), CY); B((-10, 5, 8), (-8, 7, 14), BK); B((-10, 7, 5), (-9, 9, 9), CY); B((-8, 7, 9), (-7, 9, 10), WH); B((-8, 7, 11), (-7, 9, 12), WH)
    b.add('arm_l', v.out(.1), *studs(v)); b.node('arm_r', (.6, 0, 1.85), 'torso'); v = V(); B = v.box   # lance
    B((5, -2, 16), (9, 2, 20), BK); B((6, -3, 17), (10, 1, 21), VI); B((6, -6, 13), (10, 4, 17), BK); B((5, -5, 14), (11, 2, 16), VI); B((6, 4, 13), (10, 6, 17), CY); B((7, 6, 14), (9, 17, 16), BK); B((6, 8, 13), (10, 9, 17), VI); B((6, 11, 13), (10, 12, 17), VI); B((6, 14, 13), (10, 15, 17), CY)
    B((7, 6, 13), (9, 14, 14), MA); B((7, 6, 16), (9, 14, 17), MA); B((7, 17, 14), (9, 20, 16), WH); B((7, 20, 14), (8, 22, 15), WH); B((6, 16, 14), (10, 17, 16), OR); B((7, -8, 14), (9, -5, 16), OR); B((10, -3, 14), (11, 1, 15), LI); b.add('arm_r', v.out(.1), *studs(v)); b.sock('muzzle', (.8, 2.2, 1.5), 'arm_r')
    for s, sd in ((-1, 'l'), (1, 'r')):
        n, m = 'leg_'+sd, 'shin_'+sd; b.node(n, (s*.4, 0, 1.0), 'pelvis'); v = V(); L = lambda a, e, q: v.box((s*a[0], a[1], a[2]), (s*e[0], e[1], e[2]), q)
        L((3, -2, 8), (6, 2, 12), BK); L((4, -1, 9), (7, 1, 11), CY if s > 0 else MA); L((3, 1, 6), (5, 4, 10), BK); L((3, 2, 6), (6, 5, 9), VI); b.add(n, v.out(.1), *studs(v)); b.node(m, (s*.45, .35, .65), n); v = V(); L = lambda a, e, q: v.box((s*a[0], a[1], a[2]), (s*e[0], e[1], e[2]), q)
        L((3, 2, 5), (6, 5, 8), BK); L((4, 5, 5), (5, 6, 9), CY); L((3, 0, 3), (5, 4, 6), BK); L((3, -1, 1), (5, 2, 4), VI); L((3, -3, 0), (6, 3, 1), BK); L((3, 3, 0), (4, 5, 1), WH); L((5, 3, 0), (6, 5, 1), WH); L((3, -2, 1), (6, 1, 2), CY); b.add(m, v.out(.1), *studs(v))
    return b.done(ao=.5, scale=.85), dict(c=(0, .3, 1.3), d=7.6, yaw=38, pitch=8, yaw2=115)

def px_kite():
    """Formation flyer, origin at the body centre, 2.9 m span: a folded-paper ray with a sting."""
    c = .1; b = Build('px_kite', 'creatures', 1); b.node('body'); V = lambda: Vox(c, (-1.8, -2.4, -1), (1.8, 1.6, 1)); v = V(); B = v.box
    for y in range(-8, 10): w = 4 if y < 2 else 4-(y-1)//2; B((-w, y, -1), (w, y+1, 1), BK) if w > 0 else None
    for y in range(-6, 7): w = 3 if y < 1 else 3-(y)//2; B((-w, y, 1), (w, y+1, 2), YE) if w > 0 else None
    B((-1, -7, 2), (1, 3, 3), OR); B((-1, -5, 3), (1, -1, 4), BK); B((-1, -4, 4), (1, -2, 5), OR); B((-2, -8, -2), (2, 3, -1), VI); B((-1, 7, -1), (1, 11, 0), WH); B((-1, 9, 0), (1, 10, 1), BK)
    B((-4, 2, 1), (-1, 5, 3), BK); B((-4, 3, 1), (-1, 6, 3), WH); B((-3, 4, 1), (-1, 7, 2), MA); B((2, 3, 1), (3, 5, 2), CY); B((3, 1, 1), (4, 3, 2), CY); [B((x, -9, -1), (x+1, -8, 1), OR) for x in (-3, 2)]
    B((-2, 0, -4), (2, 4, -2), BK); B((-1, 3, -4), (1, 9, -2), VI); B((-1, 8, -4), (1, 10, -2), CY); b.add('body', v.out(.1), *studs(v)); b.sock('muzzle', (0, 1.0, -.3))
    for s, sd in ((-1, 'l'), (1, 'r')):
        n = 'wing_'+sd; b.node(n, (s*.4, 0, 0)); v = V(); L = lambda a, e, q: v.box((s*a[0], a[1], a[2]), (s*e[0], e[1], e[2]), q)
        for x0, x1, r, f, z in ((4, 7, -6, 5, 0), (7, 10, -7, 4, 1), (10, 13, -6, 2, 2), (13, 15, -4, 0, 2)):   # four broad stepped panels
            L((x0, r, z), (x1, f, z+1), BK); L((x0, r+2, z+1), (x1, f-2, z+2), YE); L((x0, r+1, z+1), (x1, r+3, z+2), OR); L((x0, r-1, z), (x1-1, r, z+1), MA); L((x0, f-1, z+1), (x1-1, f+1, z+2), VI)
        L((7, -3, 3), (10, 1, 4), BK); L((8, -2, 3), (10, 0, 4), MA); L((8, -2, 4), (9, -1, 5), WH)
        L((14, -3, 1), (16, 2, 3), BK); L((15, 1, 2), (16, 5, 3), WH); L((15, -2, 3), (16, 0, 4), CY); L((4, 1, -1), (7, 3, 0), VI); L((5, 3, -1), (6, 7, 0), CY); b.add(n, v.out(.1), *studs(v))
    b.node('tail', (0, -.8, 0)); v = V(); B = v.box; [B((-1, -10-3*i, i//2-1), (1, -8-3*i, i//2+1), BK if i % 2 else VI) or B((-1, -11-3*i, i//2), (1, -10-3*i, i//2+1), YE) for i in range(4)]; B((-3, -21, 1), (-1, -18, 2), OR); B((1, -21, 1), (3, -18, 2), OR); B((-1, -21, 1), (1, -19, 2), MA); B((-3, -23, 1), (-2, -21, 2), WH); B((2, -24, 1), (3, -21, 2), WH); b.add('tail', v.out(.1), *studs(v))
    return b.done(ao=.4, scale=.85), dict(c=(0, -.4, .1), d=8, yaw=36, pitch=28, yaw2=150, ground=False)

def px_brute():
    """Tank, 3.6 m: a walking gatehouse with fists and a labyrinth shield."""
    c = .16; b = Build('px_brute', 'creatures', 1); b.node('torso', (0, 0, 1.44)); V = lambda: Vox(c, (-3.2, -1.8, 0), (3.2, 2.6, 4.2)); v = V(); B = v.box
    B((-4, -3, 7), (4, 3, 10), BK); B((-5, -4, 10), (5, 4, 14), BK); B((-7, -4, 13), (7, 4, 18), BK); B((-8, -3, 16), (8, 3, 20), VI); B((-6, -5, 14), (6, 4, 21), BK); B((-4, 4, 11), (4, 5, 17), VI)
    v.art(['a..aa..a', 'aa.aa.aa', '.aabbaa.', '..abba..', '.aabbaa.', 'aa.aa.aa'], (-4, 5, 11), 'xz', {'a': LI, 'b': WH});
    B((-7, -3, 20), (-3, 3, 22), LI); B((3, -3, 20), (8, 3, 22), LI); B((-6, -2, 22), (-4, 2, 23), VI); B((4, -2, 22), (7, 2, 24), VI); B((5, -1, 24), (6, 1, 26), OR); [B((-5+i*3, -7, 14+i % 2), (-3+i*3, -4, 22+(i % 2)*2), VI) or B((-5+i*3, -7, 22+(i % 2)*2), (-3+i*3, -5, 23+(i % 2)*2), OR) for i in range(4)]
    [B((x, 4, 8), (x+1, 5, 10), OR) for x in (-3, -1, 0, 2)]; b.add('torso', v.out(.09), *studs(v))
    b.node('head', (0, .5, 2.9), 'torso'); v = V(); B = v.box; B((-3, 2, 16), (3, 7, 20), BK); B((-4, 3, 19), (4, 7, 21), VI); B((-3, 7, 16), (3, 8, 18), VI); [B((x, 7, 18), (x+1, 8, 19), WH) for x in (-3, -1, 1)]; B((-3, 7, 19), (-1, 8, 20), MA); B((1, 7, 19), (3, 8, 20), MA); B((2, 7, 19), (3, 9, 20), WH); B((-4, 7, 20), (4, 8, 21), BK); B((-1, 3, 21), (1, 6, 23), LI); b.add('head', v.out(.09), *studs(v))
    for s, sd in ((-1, 'l'), (1, 'r')):
        n = 'arm_'+sd; b.node(n, (s*1.3, 0, 2.9), 'torso'); v = V(); L = lambda a, e, q: v.box((s*a[0], a[1], a[2]), (s*e[0], e[1], e[2]), q)
        L((8, -3, 16), (12, 3, 21), BK); L((9, -4, 19), (13, 4, 22), VI); L((10, -2, 22), (12, 2, 23), LI); L((9, -2, 11), (12, 3, 16), BK); L((8, 0, 10), (13, 1, 15), VI); L((8, -3, 4), (14, 5, 10), BK); L((8, -4, 6), (14, -3, 9), VI); L((7, 0, 5), (15, 4, 9), VI); L((8, 5, 4), (14, 6, 9), LI if s > 0 else MA)
        [L((8+i*2, 5, 4), (9+i*2, 7, 9), BK) for i in range(3)]; [L((9+i*2, 6, 7), (10+i*2, 7, 8), WH) for i in range(3)]; L((10, -5, 11), (11, -2, 14), OR); L((9, -2, 3), (13, 4, 4), VI); b.add(n, v.out(.09), *studs(v))
        n = 'leg_'+sd; b.node(n, (s*.5, 0, 1.44), 'torso'); v = V(); L = lambda a, e, q: v.box((s*a[0], a[1], a[2]), (s*e[0], e[1], e[2]), q); L((1, -3, 4), (6, 3, 9), BK); L((2, 3, 5), (5, 4, 8), VI); L((3, 4, 6), (4, 5, 7), LI); L((1, -3, 2), (6, 3, 4), VI); L((1, -4, 0), (7, 4, 2), BK); [L((q, 4, 0), (q+1, 6, 1), WH) for q in (1, 3, 5)]; L((6, -1, 4), (7, 1, 7), OR); b.add(n, v.out(.09), *studs(v))
    b.sock('fist_r', (1.75, 1.0, 1.0), 'arm_r'); b.sock('fist_l', (-1.75, 1.0, 1.0), 'arm_l')
    b.node('shield', (-1.75, 1.2, 1.1), 'arm_l'); v = V(); art = ['..vvvvvvvv..', '.vkkkkkkkkv.', 'vkmmmmkmmmkv', 'vkmkkkkkkmkv', 'vkmkmmmmkmkv', 'vkkkmkkmkmkv', 'vkmkmkwmkkkv', 'vkmkmkwmkmkv', 'vkmkmkkkkmkv', 'vkmkmmmmmmkv', 'vkmkkkkkkkkv', 'vkmmmmmkmmkv', '.vkkkkkkkkv.', '..vvvvvvvv..']
    v.art(art, (-17, 8, 0), 'xz', {'v': VI, 'k': BK, 'm': BK, 'w': WH}, 1); v.art(art, (-17, 9, 0), 'xz', {'v': VI, 'm': MA, 'w': WH}, 1); [v.box(p, np.add(p, (2, 1, 2)), OR) for p in ((-17, 10, 6), (-7, 10, 6), (-12, 10, 0), (-12, 10, 12))]; v.box((-13, 6, 5), (-9, 8, 9), BK); b.add('shield', v.out(.09), *studs(v))
    return b.done(ao=.8, scale=.875), dict(c=(0, .2, 1.8), d=11.5, yaw=32, pitch=8, yaw2=125)

def motte_pixel():
    """Pixel skin of the companion, same nodes and pivots as motte."""
    c = .02; b = Build('motte_pixel', 'creatures', 1); b.node('body'); V = lambda: Vox(c, (-.3, -.3, -.12), (.3, .24, .22)); v = V(); B = v.box
    B((-2, -2, -2), (2, 2, 2), OR); B((-1, -3, -2), (1, 2, 3), YE); B((-3, 0, -2), (3, 2, 2), WH); B((-2, 0, -3), (2, 3, 3), WH); B((-1, -1, 2), (1, 1, 3), MA); [B((s*2-(s < 0), y, -4), (s*2+(s > 0), y+1, -2), BK) for s in (-1, 1) for y in (-2, 0, 2)]; b.add('body', v.out(.1), *studs(v)); b.sock('cargo', (0, 0, -.09))
    b.node('head', (0, .056, .012)); v = V(); B = v.box; B((-3, 3, -2), (3, 6, 3), YE); B((-2, 3, -3), (2, 7, 4), YE); B((-4, 4, -1), (-1, 7, 3), BK); B((1, 4, -1), (4, 7, 3), BK); B((-3, 7, 1), (-2, 8, 2), WH); B((2, 7, 1), (3, 8, 2), WH); B((-3, 6, 0), (-1, 7, 1), CY); B((2, 6, 0), (4, 7, 1), CY); B((-1, 6, -2), (0, 8, -1), OR); B((-4, 5, -2), (-3, 6, -1), MA); B((3, 5, -2), (4, 6, -1), MA); b.add('head', v.out(.1), *studs(v))
    for s, sd in ((-1, 'l'), (1, 'r')):
        n = 'antenna_'+sd; b.node(n, (s*.018, .09, .05), 'head'); v = V(); [v.box((s*(1+i), 5+i, 4+min(i, 3)), (s*(2+i), 7+i, 5+min(i, 3)), OR if i < 4 else CY) for i in range(5)]; [v.box((s*(2+i), 4+i, 4+min(i, 3)), (s*(3+i), 5+i, 5+min(i, 3)), YE) for i in range(1, 4)]; b.add(n, v.out(.1), *studs(v))
        for w, pv, art, at, z in (('1', (.034, .016, .022), ['......kkkk.', '....kkoook.', '..kkooyyyok', '.kooyycmyok', 'kooyyymmyok', 'kkooyyyyok.', '..kkoooook.', '....kkkkk..'], (2, -2), 1), ('2', (.030, -.014, .012), ['.kkkkk...', 'kmmmmmkk.', 'kmmwwmmmk', '.kmmwcwmk', '..kmmwmmk', '...kmmmk.', '....kmk..', '....kk...'], (1, -9), 0)):
            n = f'wing_{sd}{w}'; b.node(n, (s*pv[0], pv[1], pv[2])); v = V(); P = dict(k=BK, o=OR, y=YE, c=CY, m=MA, w=WH)
            for j, r in enumerate(art):
                for i, ch in enumerate(r):
                    if ch != '.': x = at[0]+i; y = at[1]+len(art)-1-j; zz = z+i//4; v.box((s*x, y, zz), (s*(x+1), y+1, zz+1), P[ch])
            b.add(n, v.out(.1), *studs(v))
    b.node('tail', (0, -.045, 0)); v = V(); B = v.box
    for i, (w, m) in enumerate(((3, OR), (3, BK), (2, YE), (2, BK), (1, CY), (1, CO))): B((-w, -4-i*2+(0 if i < 5 else 1), -w+(1 if i < 3 else 0)), (w, -2-i*2, w), m)
    b.add('tail', v.out(.1), *studs(v)); b.sock('glow', (0, -.26, 0), 'tail'); return b.done(ao=.06), dict(c=(0, -.01, .02), d=1.35, yaw=30, pitch=26, yaw2=160, pitch2=40, ground=False)

PX = {f.__name__: f for f in (px_skitter, px_lancer, px_kite, px_brute, motte_pixel)}
