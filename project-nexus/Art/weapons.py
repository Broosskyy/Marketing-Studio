"""Weapon family for Project Nexus. Run: weapons.py [names...] [--nop]. Dimensions in mm, (y, z) side outlines, origin at the grip."""
import nx, sys, json, os, math
import numpy as np
from kit import *
B, D, M, A, G, GL, BR = 'gun_body', 'gun_dark', 'gun_metal', 'gun_accent', 'gun_grip', 'gun_glow', 'brass'

def guard(y0=20, y1=92, z0=44, z1=12, m=D):
    return frame([(y0-6, z0-14, 0), (y0+4, z1, 9), (y1-14, z1-1, 10), (y1-2, z1+14, 8), (y1, z0+4, 0)], 9, 3.4, m, c=.9)

def irons(y0, y1, z, base, m=D, base1=None):
    """Rear aperture ring and hooded front post on short stalks."""
    o = []
    for y, r, base in ((y0, 5.2, base), (y1, 6.5, base1 or base)):
        o.append(torus(r, 1.5, m, (0, y, z), 'y', 16, 6)); o.append(slab([(y-7, base-1), (y+7, base-1), (y+3, z-r), (y-3, z-r)], rim(3.2, .8), m)); o.append(screw((3.2, y, base+3), 1.8, BR))
    o.append(slab([(y1-1.2, z-7), (y1+1.2, z-7), (y1+.8, z), (y1-.8, z)], rim(.8, .2), M)); o.append(line(nx.move(nx.box((1.6*S, 2.6*S, 1.8*S), (0, 0, 0), GL), (0, y1*S, z*S))))
    return o

def reflex(y, z0, zc, w=17, h=14, l=34):
    """Compact reflex sight: clamp, open hood with a real window, lens and reticle."""
    o = [slab([(y-24, z0), (y+24, z0), (y+22, z0+7, 2), (y+26, zc-h, 2), (y-22, zc-h, 2), (y-22, z0+7, 2)], rim(13, 1.5), D)]
    pr = [(-l/2, 0), (-l/2, 2.4), (l/2-4, 2.4), (l/2, 1.4), (l/2, 0)]
    L = []
    for dy, t in pr: L.append((dy, t))
    q = [(-w, zc-h, 6), (w, zc-h, 6), (w, zc+h, 9), (-w, zc+h, 9)]; lp = []
    for dy, t in ((-l/2+1, 0), (-l/2, .8), (-l/2, 2.6), (-l/2+1.4, 3.6), (l/2-6, 3.6), (l/2-5, 4.4), (l/2-1, 4.4), (l/2, 3.4), (l/2, .8), (l/2-1, 0)):
        e = ring(q, -t, 4); lp.append(np.stack([e[:, 0], np.full(len(e), y+dy-(e[:, 1]-zc)*.12), e[:, 1]], 1))
    o.append(loops(lp, B, [None, None, None, None, BR, BR, BR, None, None, D], closed=True))
    e = [(-w, zc-h, 6), (w, zc-h, 6), (w, zc+h, 9), (-w, zc+h, 9)]
    o.append(slab(e, [(0, .8)], 'glass_clear', 'y', at=y+4))
    o.append(line(torus(3.2, .35, GL, (0, y+2.6, zc), 'y', 16, 4))); o.append(line(nx.move(nx.box((1*S, .6*S, 1*S), (0, 0, 0), GL), (0, (y+2.6)*S, zc*S))))
    o.append(screw((13, y-14, z0+3.5), 2.8, BR)); o.append(screw((13, y+14, z0+3.5), 2.8, BR)); o.append(rod(4, 0, 4, BR, (w+3, y-4, zc-2), 'x', 10))
    return o

def brake(y, z, r=11, l=52, ports=3, x=0):
    """Muzzle device: brass collar, slotted dark body, inner bore."""
    b = tube(5.2, r, y, y+l, D, (x, 0, z), seg=16, c=1.4, inner='rubber')
    for i in range(ports):
        c = y+16+i*11; hole(b, [(c-3, z-3.4, 1.4), (c+2, z-3.4, 1.4), (c+4, z+4.4, 1.4), (c-1, z+4.4, 1.4)], d=60)
    o = [b, tube(r-2, r+2, y-1, y+7, BR, (x, 0, z), c=1), tube(r-3, r+.8, y+l-5, y+l-1.6, BR, (x, 0, z), c=.7)]
    return o

def barrel(y0, y1, z, r=8, fl=True, x=0, m=M):
    p = [(r+2.5, y0), (r+2.5, y0+10), (r, y0+15), (r, y1-14), (r+1.5, y1-11), (r+1.5, y1-3), (r-.5, y1)]
    o = [lathe(p, m, (x, 0, z), seg=18)]
    if fl:
        for a in range(0, 360, 60):
            q = nx.box((2.4*S, (y1-y0-50)*S, 2*S), (0, (y0+y1)/2*S, (r-.1)*S), D); o.append(nx.move(nx.move(q, rot=(0, a, 0)), (x*S, 0, z*S)))
    return o

def cell_mag(y0, y1, ztop, zbot, rake=14, w=11, curve=1):
    """Box magazine with glowing charge window, brass feed lips and coral floor plate."""
    h = ztop-zbot; r = rake; ym = lambda z, k=0: k+r*((ztop-z)/h)**1.5*curve
    n = 7; zs = np.linspace(ztop, zbot, n); front = [(y1+ym(z), z) for z in zs]; back = [(y0+ym(z), z) for z in zs[::-1]]
    o = [slab(back+front, rim(w, 1.6, 5, None, 1, .8), B)]
    zs = np.linspace(ztop-h*.42, zbot+h*.16, 5); c = (y0+y1)/2; ww = (y1-y0)*.17
    win = [(c-ww+ym(z), z, 2) for z in zs[::-1]]+[(c+ww+ym(z), z, 2) for z in zs]
    o.append(slab(win, [(0, w+.7), (.6, w+1.1), (2.4, w+1.1), (2.6, w+.2)], BR)); g = line(slab([(a+(1.4 if i > 4 else -1.4)*-1, b) for i, (a, b, _) in enumerate(win)][:], [(0, w+.5)], GL)); o.append(g)
    for i in (1, 2, 3): z = zs[i]; o.append(nx.move(nx.box(((2*w+3.2)*S, (2*ww+1)*S, 2*S), (0, 0, 0), D), (0, (c+ym(z))*S, z*S)))
    d = ym(zbot); o.append(slab([(y0+d-3, zbot-7, 3), (y1+d+5, zbot-9, 4), (y1+d+3, zbot+2, 1), (y0+d-2, zbot+2, 1)], rim(w+2, 1.5), A))
    o.append(slab([(y0+1, ztop-2), (y1-1, ztop-2), (y1-2, ztop+7, 2), (y0+3, ztop+5, 2)], rim(w-3, 1), BR))
    return o

def lark(evo=False):
    n = 'lark_evo' if evo else 'lark'; b = Build(n, 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Z = 100
    # receiver: dark core, stepped ceramic shells, seams
    a(slab([(-84, 60, 10), (-40, 48, 14), (-14, 40, 6), (88, 40), (92, 26, 3), (156, 24, 4), (166, 40, 6), (196, 58, 6), (196, 126, 4), (150, 136, 6), (-52, 136, 10), (-90, 112, 12)], rim(15, 2), D))
    top = [(-86, 84, 5), (-30, 80, 16), (40, 80, 8), (54, 68, 10), (176, 62, 10), (190, 76, 8), (190, 124, 8), (164, 133, 10), (-48, 133, 12), (-90, 112, 14)]
    port = [(58, 98, 4), (136, 98, 4), (136, 120, 4), (58, 120, 4)]
    a(plate(top, 12, 21.5, B, 2.6, 7, None, 1, holes=[port], gw=1), plate(top, 12, 21.5, B, 2.6, 7, None, -1, gw=1))
    a(plate([(-80, 78, 4), (-26, 74, 14), (36, 74, 6), (50, 62, 8), (86, 60, 3), (84, 46, 5), (-10, 46, 8), (-38, 56, 14), (-80, 66, 5)], 12, 17.6, D, 1.4))
    a(line(plate([(62, 74, 2), (168, 68, 3), (178, 78, 3), (170, 84, 3), (62, 86, 2)], 18, 23, A, 1.2)))
    for i in range(3): a(plate([(152+i*8, 92, 1.5), (156+i*8, 92, 1.5), (156+i*8, 122-i*3, 1.5), (152+i*8, 122-i*3, 1.5)], 18, 23, BR, .8))
    # bolt channel frame on the right
    a(frame([(56, 96, 3), (138, 96, 3), (138, 122, 3), (56, 122, 3)], 3, 2.6, BR, True, x=21, c=.6), slab([(58, 98), (136, 98), (136, 120), (58, 120)], [(0, 1)], 'rubber', at=15))
    for y, z in ((-66, 100), (44, 90), (182, 116), (30, 126)): a(screw((21.5, y, z), 3.2, BR))
    for y, z in ((76, 53), (-18, 60), (-66, 70)): a(screw((17.6, y, z), 2.6, M))
    a(guard(), grip())
    a(slab([(90, 60), (90, 22, 3), (160, 18, 4), (168, 40, 5), (164, 60)], [(0, 14), (0, 16), (2, 18), (6, 18), (6.4, 17), (8, 17), (8.4, 18)], D))
    # core window at the rear of the receiver
    t, g = porthole((-36, 106), 14.5, x=21.6); a(t)
    b.node('core', (0, -36, 106)); b.add('core', line(g), rod(6, -20, 20, GL, (0, -36, 106), 'x', 12))
    # handguard, lofted, with slanted heat slots, inner shroud and deco ribs
    hb = lambda y: (23-(y-190)*.018, 27-(y-190)*.022, 98, 3.4)
    s = [(188, 21, 25, 98, 3.4, D), (191, 24.5, 28.5, 98, 3.4, BR), (197, 24.5, 28.5, 98, 3.4, BR), (199, 21.5, 25.5, 98, 3.4, D), (202, 21.5, 25.5, 98, 3.4), (204, 23, 27, 98, 3.4)]
    s += [(y, *hb(y)) for y in (250, 330, 398)]+[(400, *[q-(1.4 if i < 2 else 0) for i, q in enumerate(hb(400))], D), (403, *[q-(1.4 if i < 2 else 0) for i, q in enumerate(hb(403))])]
    s += ribs(405, 3, 9, 6, 1.8, BR, lambda y: hb(405)); s += [(434, *hb(405)), (456, 17.5, 20, 99, 3), (460, 15, 17, 99.5, 2.6)]
    h = loft(s, B, 24)
    slot = lambda y, z0, z1, l: [(y, z0, 3), (y+l, z0, 3), (y+l+12, z1, 3), (y+12, z1, 3)]
    hole(h, *[slot(214+i*44, 88, 110, 26) for i in range(4)]); a(h)
    a(slab([(204, 86), (396, 88), (396, 112), (204, 112)], rim(11, 1), D), line(slab([(210, 96.5), (392, 96.5), (392, 101.5), (210, 101.5)], [(0, 12)], GL)))
    a(line(plate([(206, 77, 2), (380, 81, 2), (388, 85, 2), (206, 82, 2)], 17, 24.2, A, .8)))
    a(slab([(236, 74, 2), (380, 78, 2), (372, 68, 4), (346, 66, 6), (330, 56, 5), (318, 56, 4), (312, 64, 8), (244, 62, 6)], rim(12, 2.5, 4, None), D), screw((12, 258, 68), 2.6, BR), screw((12, 356, 72), 2.6, BR))
    # crest: one swept ceramic spine from the receiver to the front sight, short rail for optics
    w = 13 if evo else 10
    a(slab([(-58, 128), (400, 112), (438, 118, 6), (436, 126, 4), (330, 134, 30), (206, 142, 8), (196, 136, 3), (10, 136, 3), (0, 146, 4), (-34, 146, 14), (-62, 134, 8)], [(0, 5.5), (2, 8.5), (3.5, 9.5)], B))
    a(rail(12, 194, 139, D, w)); a(line(plate([(214, 132, 2), (330, 127, 20), (420, 119, 1), (330, 122, 20), (214, 127, 2)], 8, 10.4, A, .6)))
    for i in range(4): a(slab([(-46+i*7, 139), (-42.5+i*7, 139), (-42.5+i*7, 149+i*.5, 1), (-46+i*7, 148+i*.5, 1)], rim(8+i*.7, .7), BR))
    a(irons(-22, 392, 166, 144, base1=126))
    # stock: bridge, skeleton frame, cheek, butt
    a(lathe([(0, -92), (15, -92), (17, -96), (17, -104), (14, -106), (14, -112), (17, -114), (17, -122), (13.5, -126), (13.5, -210), (0, -212)], BR, (0, 0, 104), seg=20, mats=[None]*3+[D]*3+[None]*2+[D]*3))
    a(frame([(-138, 104, 0), (-152, 60, 34), (-250, 34, 30), (-296, 14, 0)], 20, 13, B, c=3.4), frame([(-142, 90, 0), (-168, 76, 16), (-250, 50, 20), (-290, 36, 0)], 11, 5, D, c=1.4))
    a(slab([(-132, 86, 8), (-128, 120, 12), (-150, 129, 14), (-230, 134, 60), (-302, 146, 5), (-302, 100, 4), (-262, 88, 26), (-190, 84, 14)], [(0, 12), (1, 15.5), (3.4, 18), (8, 18), (8.3, 17.2), (9.6, 17.2), (9.9, 18)], B))
    a(plate([(-288, 134, 2), (-228, 125, 40), (-150, 121, 3), (-160, 114, 2), (-228, 117, 40), (-290, 125, 2)], 15, 19.2, A, .8)); line(b.p['body'][-1])
    for i in range(3): a(plate([(-196-i*9, 94, 1.5), (-192-i*9, 94, 1.5), (-192-i*9, 109+i*1.5, 1.5), (-196-i*9, 109+i*1.5, 1.5)], 15, 19, BR, .7))
    a(slab([(-308, 6, 8), (-292, 8, 4), (-294, 148, 4), (-306, 151, 6), (-312, 80, 40)], rim(17, 3), D), slab([(-320, 8, 10), (-307, 4, 4), (-305, 151, 4), (-318, 146, 10), (-325, 78, 50)], rim(16, 3), 'rubber'))
    for i in range(7): a(slab([(-324+abs(i-3)*.8, 28+i*16), (-316, 28+i*16), (-316, 34+i*16), (-324+abs(i-3)*.8, 34+i*16)], [(0, 16.4)], 'rubber'))
    for y, z in ((-150, 100), (-280, 104)): a(screw((18, y, z), 3.2, BR))
    a(hose([(16, -80, 70, 0), (24, -110, 66, 20), (20, -150, 84, 20), (12, -170, 96, 0)], 2.6, 'rubber'))
    # moving parts
    b.node('trigger', (0, 52, 46)); b.add('trigger', trigger(52, 44))
    b.node('mag', (0, 124, 34)); b.add('mag', cell_mag(98, 152, 40, -78, 26))
    b.node('bolt', (0, 122, 109)); b.add('bolt', slab([(94, 100, 1), (134, 100, 1), (134, 118, 1), (94, 118, 1)], rim(3, .8), M, at=17.5), *[slab([(98+i*5, 101), (100+i*5, 101), (100+i*5, 117), (98+i*5, 117)], rim(3.7, .4), D, at=17.5) for i in range(4)],
        rod(4, 17, 36, BR, (0, 126, 109), 'x', 12), lathe([(0, 33), (5, 33), (6.5, 35), (6.5, 41), (5, 43), (0, 43)], A, (0, 126, 109), 'x', 12))
    b.node('optic', (0, 74, 144)); b.add('optic', *reflex(74, 144, 166))
    b.node('barrel_std', (0, 456, 100)); b.add('barrel_std', *barrel(440, 556, 100, 7.5), *brake(552, 100, 11, 54))
    b.node('barrel_long', (0, 456, 100)); b.add('barrel_long', *barrel(440, 690, 100, 8.5), *brake(686, 100, 13, 74, 5), tube(8, 13, 560, 580, BR, (0, 0, 100)))
    b.sock('muzzle', (0, 608, 100)); b.sock('muzzle_long', (0, 762, 100)); b.sock('eject', (22, 100, 109)); b.sock('hand_l', (0, 290, 72)); b.sock('sight', (0, -28, 166))
    if evo: lark_evo(b)
    return b.done(), dict(c=(0, .15, .06), d=1.55, hide=('barrel_long',))

def tideblade():
    """Sword, blade along +Y, cutting side +Z. A ceramic spine carries a floating plasma edge on brass prongs."""
    b = Build('tideblade', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Y0, Y1 = 96, 960
    zc = lambda y: 58*((y-Y0)/900)**2-16*math.sin(math.pi*min(1.1, (y-Y0)/900)); U = lambda y: (y-Y0)/(Y1-Y0)
    W = lambda u: 1.12-.42*u+.10*math.sin(math.pi*u); T = lambda u: max(0, (u-.80)/.20)
    ys = np.concatenate([np.linspace(Y0, 760, 16), np.linspace(790, Y1, 9)])
    def spine(y):
        u = U(y); w, t, z = W(u), T(u), zc(y); bot = z-(27*w)*(1-t**1.7)-1; top = z+.5*t*8; x = 6.4*w*(1-.78*t); h = top-bot
        q = [(0, 0), (.45, .10), (1, .42), (1, .78), (.72, 1), (-.72, 1), (-1, .78), (-1, .42), (-.45, .10)]
        return np.array([(x*i, y, bot+h*j) for i, j in q])
    a(loops([spine(y) for y in ys], B, angle=24))
    def strip(f0, f1, x0, m, y0, y1, k=22, e0=30, e1=70):
        L = []
        for y in np.linspace(y0, y1, k):
            u = U(y); w = W(u); e = max(.02, min(1, (y-y0)/e0, (y1-y)/e1)**.6); z = zc(y)-27*w; c, h = (f0+f1)/2*27*w, (f1-f0)/2*27*w*e; x = x0*w
            L.append(np.array([(x, y, z+c-h), (x, y, z+c+h), (-x, y, z+c+h), (-x, y, z+c-h)]))
        return loops(L, m, angle=30)
    a(strip(.44, .80, 6.9, D, 118, 770), line(strip(.60, .655, 7.4, GL, 150, 740)), strip(.86, .93, 6.5, BR, 104, 800, e0=10))
    # brass prongs that hold the edge, slanted, growing out of the spine
    for i in range(9):
        y = 128+i*78; u = U(y); w = W(u); z = zc(y)
        a(shift(slab([(-7, -20*w, 2), (3, -20*w, 2), (12, 9*w, 1.5), (5, 9*w, 1.5)], [(0, 6.6*w), (1, 7.6*w)], BR), y, z), screw((7.6*w, y-2, z-15*w), 1.6, M))
    a(line(slab([(Y0-2, -24, 2), (Y0+30, -22, 8), (Y0+44, -30, 1), (Y0+10, -34, 6), (Y0-2, -34, 2)], rim(7.6, 1.2), A)))
    # plasma edge: wide at the shoulder, wraps round the tip
    def edge(y, g=0):
        u = U(y); w, t, z = W(u), T(min(u, 1.05)), zc(y); r = min(1, max(0, (y-Y0-8)/46))**.6; lo = z+5.5*w*(1-t)+(1-r)*20; hi = z+5.5*w+(21*w*(1-.35*t)*(1-max(0, (u-.97)/.12)**1.4))+(1-r)*3; x = (3*w)*(1-.4*t)*(.35+.65*r)+g*1.4; lo -= g*2; hi += g*3; h = hi-lo
        if u > .97: lo += (u-.97)/.12*12; h = max(hi-lo, .6)
        return np.array([(x*.35, y, lo), (x, y, lo+h*.25), (x*.55, y, lo+h*.62), (0, y, lo+h), (-x*.55, y, lo+h*.62), (-x, y, lo+h*.25), (-x*.35, y, lo)])
    ye = np.concatenate([[Y0+8, Y0+14, Y0+24, Y0+40], np.linspace(Y0+60, 800, 15), np.linspace(830, 1040, 10)])
    b.node('blade_glow', (0, Y0, 0)); b.add('blade_glow', line(loops([edge(y) for y in ye], GL, angle=60)), line(loops([edge(y, 1) for y in ye[1:]], 'hologram', angle=60)))
    # crescent guard: forward horn over the edge, long knuckle sweep on the spine side
    a(horn([(0, 62, 10), (0, 74, 40), (0, 104, 62), (0, 150, 70)], 15, B, .72, 12, n=14), horn([(0, 60, -10), (0, 52, -40), (0, 20, -66), (0, -34, -74)], 15, B, .72, 12, n=14))
    a(line(horn([(0, 73, 18), (0, 86, 44), (0, 112, 62), (0, 144, 69)], 4.6, A, 4.7, 8, n=12, taper=lambda u: 1-u**1.5)), line(horn([(0, 47, -18), (0, 40, -44), (0, 14, -64), (0, -26, -72)], 4.6, A, 4.7, 8, n=12, taper=lambda u: 1-u**1.5)))
    a(slab([(38, -20, 8), (72, -26, 12), (108, -28, 5), (112, 6, 4), (76, 24, 12), (38, 20, 8)], [(0, 8), (2, 12), (4, 14), (6.5, 14), (6.8, 13), (8, 13), (8.3, 14)], D))
    a(slab([(94, -31, 5), (120, -26, 6), (126, -14, 4), (118, 2, 4), (94, 9, 5)], [(0, 7), (2, 9.6), (4.5, 9.6), (4.8, 8.8), (6, 8.8), (6.3, 9.6)], BR))
    t, g = porthole((66, -1), 11, x=14); a(t); b.node('core', (0, 66, -1)); b.add('core', line(g))
    for y, z in ((45, -13), (45, 13), (88, -17), (88, 11)): a(screw((14, y, z), 2.2, BR))
    # handle: segmented grip, brass ferrules, tapered counterweight
    s = [(-92, 11, 14, 0, 2.4)]
    for i in range(12): y = -88+i*10.2; q = 1+.10*math.sin(math.pi*(i+.5)/12); s += [(y, 11.4*q, 14.6*q, 0, 2.4), (y+1.6, 12.8*q, 16.6*q, 0, 2.4), (y+8.2, 12.8*q, 16.6*q, 0, 2.4), (y+9.6, 11.4*q, 14.6*q, 0, 2.4)]
    a(loft(s, G, 14))
    for y in (33, -98): a(loft([(y, 12, 16, 0, 2.4), (y+1, 15, 19, 0, 2.4), (y+4, 15, 19, 0, 2.4), (y+5, 13.4, 17.4, 0, 2.4), (y+6, 15, 19, 0, 2.4), (y+9, 15, 19, 0, 2.4), (y+10, 12, 16, 0, 2.4)], BR, 18))
    a(slab([(-96, -15, 4), (-96, 15, 4), (-122, 19, 14), (-152, 0, 5), (-128, -17, 14)], [(0, 5), (2.5, 10.5), (4.5, 13), (6.5, 13), (6.8, 12), (8, 12), (8.3, 13)], B), line(plate([(-105, -7, 3), (-105, 7, 3), (-123, 9, 7), (-139, 0, 3), (-125, -8, 7)], 11, 14, A, .8)), screw((14, -118, 0), 3.4, BR))
    b.sock('muzzle', (0, 1040, 62)); b.sock('hand_l', (0, -62, 0)); b.sock('trail_a', (0, 120, 20)); b.sock('trail_b', (0, 1035, 62))
    return b.done(), dict(c=(0, .44, .0), d=2.0)

def lark_evo(b):
    """Evolution overlay: twin cells on the neck, stand-off wing rails, brass filigree, crest fin, crown."""
    a = lambda *o: b.add('body', *o)
    wing = [(176, 92, 5), (214, 72, 10), (420, 84, 8), (462, 98, 2), (420, 110, 6), (214, 122, 10)]
    w = plate(wing, 30, 36, B, 2, 5, BR); w = hole(w, [(226, 84, 5), (300, 86, 3), (312, 108, 3), (226, 111, 5)], [(326, 88, 3), (402, 91, 3), (410, 104, 3), (338, 107, 3)]); a(w)
    a(line(plate([(188, 95, 2), (452, 96, 1), (452, 100, 1), (188, 101, 2)], 35, 37.4, GL, .5)))
    for y in (208, 318, 414): a(slab([(y-5, 90, 2), (y+5, 90, 2), (y+5, 106, 2), (y-5, 106, 2)], rim(35.5, .6), BR)); a(screw((37.4, y, 91), 2.6, M))
    for s in (1, -1):   # filigree scrolls along receiver and stock
        for P in ([(23, -66, 124), (23, -20, 129), (23, 20, 124), (23, 40, 128)], [(18.6, -170, 100), (18.6, -210, 106), (18.6, -250, 100), (18.6, -286, 112)], [(24, 60, 90), (24, 110, 93), (24, 150, 88)]):
            a(line(horn([(s*x, y, z) for x, y, z in P], 2.2, BR, .8, 6, n=14, taper=lambda u: .35+.65*math.sin(math.pi*u))))
        a(tube(9, 13, -196, -190, BR, (s*20, 0, 78)), tube(9, 13, -122, -116, BR, (s*20, 0, 78)), rod(6, -200, -112, D, (s*20, 0, 78), seg=10)); a(hose([(s*20, -114, 78, 0), (s*22, -96, 78, 12), (s*16, -80, 72, 0)], 4, 'copper'))
        b.add('core', line(rod(10.5, -190, -122, GL, (s*20, 0, 78), seg=14, c=2)))
        for i in range(3): a(torus(11.6, 1.2, BR, (s*20, -174+i*18, 78), 'y', 14, 6))
    a(slab([(214, 134, 2), (350, 128, 30), (330, 146, 20), (250, 160, 12), (206, 164, 2), (212, 148, 14)], [(0, 1.5), (3, 3.2), (6, 3.2), (6.3, 2.6), (8, 2.6)], BR))
    for x in range(0, 360, 60): b.add('barrel_std', nx.move(horn([(0, 552, 12), (0, 580, 17), (0, 616, 14)], 4.5, BR, .7, 6, n=8), (0, 0, 100*S), (0, x, 0)))

def vesper():
    b = Build('vesper', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Z = 74
    a(grip(top=(4, 42), bot=(-20, -58), hx=13, hy=21, base=None), guard(22, 80, 44, 10))
    a(slab([(-40, 44, 8), (-26, 34, 6), (84, 34, 6), (96, 42, 4), (152, 44, 6), (160, 54, 4), (160, 66, 2), (-42, 66, 3), (-48, 58, 4)], crown(14, .7), D))
    a(plate([(-26, 38, 5), (14, 38, 3), (22, 46, 3), (22, 56, 3), (-34, 56, 5)], 10, 16, B, 1.6))
    a(line(plate([(88, 47, 2), (150, 48, 3), (155, 55, 2), (92, 55, 2)], 10, 15.4, A, .8)))
    for y, z in ((-20, 47), (30, 50), (78, 50)): a(screw((14 if y > 0 else 16, y, z), 2.4, BR))
    # under-slung plasma cell in a brass cradle
    b.node('core', (0, 112, 34)); b.add('core', line(rod(8.5, 92, 142, GL, (0, 0, 33), seg=16, c=2)))
    a(tube(7, 12, 84, 94, BR, (0, 0, 33)), tube(7, 12, 140, 150, BR, (0, 0, 33)), lathe([(0, 148), (8, 148), (5, 158), (0, 159)], D, (0, 0, 33)))
    for q in (-1, 1): a(slab([(92, 27, 1), (142, 27, 1), (142, 31, 1), (92, 31, 1)], rim(1.2, .4), BR, at=q*9))
    for y in (109, 125): a(torus(9.6, 1.3, BR, (0, y, 33), 'y', 16, 6))
    # slide: swept ceramic shell
    b.node('slide', (0, 0, Z)); c = lambda *o: b.add('slide', *o)
    sl = slab([(-54, 66, 4), (-46, 63, 2), (164, 63, 3), (172, 74, 8), (156, 92, 16), (40, 99, 40), (-40, 100, 10), (-58, 90, 8)], crown(15.5, 1), B)
    sl = hole(sl, [(28, 76, 3), (74, 76, 3), (80, 108, 1), (28, 108, 1)], d=60); c(sl)
    c(slab([(24, 72), (84, 72), (84, 94), (24, 96)], [(0, 9), (1, 10)], M)); c(frame([(26, 74, 2), (76, 74, 2), (83, 97, 2), (26, 98, 2)], 1.6, 2, BR, True, x=15.6, c=.4), frame([(26, 74, 2), (76, 74, 2), (83, 97, 2), (26, 98, 2)], 1.6, 2, BR, True, x=-15.6, c=.4))
    for i in range(5): c(plate([(-44+i*8, 69, 1), (-41+i*8, 69, 1), (-36+i*8, 92, 1), (-39+i*8, 92, 1)], 12, 17, D, .7))
    for i in range(3): c(plate([(92+i*8, 72, 1), (95+i*8, 72, 1), (99+i*8, 90-i*1.5, 1), (96+i*8, 90-i*1.5, 1)], 12, 17, BR, .7))
    c(line(plate([(122, 72, 1), (164, 72, 2), (158, 79, 3), (125, 80, 1)], 12, 16.8, A, .7)))
    c(irons(-44, 150, 111, 98, base1=90)); c(rod(6, -62, -52, BR, (0, 0, 82), seg=12))
    b.node('trigger', (0, 46, 42)); b.add('trigger', trigger(46, 42, l=22))
    b.node('mag', (0, -20, -58)); b.add('mag', nx.move(slab([(-26, -7, 4), (24, -7, 6), (22, 4, 1), (-22, 4, 1)], rim(16, 2, 3), A), (0, -21*S, -64*S), (13, 0, 0)), slab([(-34, -56), (-8, -56), (12, 30), (-12, 30)], [(0, 8)], BR))
    b.node('barrel_std', (0, 160, Z)); b.add('barrel_std', *[tube(5, 9, 60, 176, M, (0, 0, Z), inner='rubber')], tube(6, 11.5, 170, 184, BR, (0, 0, Z), inner='rubber'))
    b.node('barrel_long', (0, 160, Z)); b.add('barrel_long', tube(5, 9, 60, 236, M, (0, 0, Z), inner='rubber'), brake(192, Z, 11.5, 50, 3))
    b.node('optic', (0, -6, 100), 'slide'); b.add('optic', *reflex(-4, 99, 119, 13, 11, 24))
    b.sock('muzzle', (0, 186, Z)); b.sock('muzzle_long', (0, 246, Z)); b.sock('eject', (12, 52, 92)); b.sock('hand_l', (0, 24, -8)); b.sock('sight', (0, -44, 111))
    return b.done(), dict(c=(0, .06, .035), d=.72, hide=('barrel_long',))

def sirocco():
    b = Build('sirocco', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Z = 86
    a(grip(top=(4, 46), bot=(-20, -60)), guard(20, 84, 46, 11))
    # tear-drop hull with a wind-turbine cooling shroud
    hull = [(-104, 13, 16, 88, 2.6, D), (-102, 17, 21, 88, 3, BR), (-95, 17, 21, 88, 3, BR), (-93, 15, 19, 88, 3, D), (-90, 18, 23, 88, 3), (-50, 22.5, 31, 87, 3), (0, 24, 35, 86, 3.2), (70, 24.5, 35, 86, 3.2), (130, 23, 31, 86, 3), (160, 21, 27, 86, 2.8, D), (163, 19, 25, 86, 2.8, D), (166, 21.4, 27, 86, 2.6, BR), (173, 21.4, 27, 86, 2.5, BR), (175, 18, 20, 86, 2.2, D)]
    h = loft(hull, B, 24); h = hole(h, [(40, 84, 4), (112, 84, 4), (112, 106, 4), (40, 106, 4)], d=60); a(h)
    a(slab([(36, 78), (116, 78), (116, 110), (36, 110)], rim(17, 1), D)); a(frame([(38, 82, 4), (114, 82, 4), (114, 108, 4), (38, 108, 4)], 3, 2.6, BR, True, x=24, c=.6), frame([(38, 82, 4), (114, 82, 4), (114, 108, 4), (38, 108, 4)], 3, 2.6, BR, True, x=-24, c=.6))
    for i in range(4): a(slab([(46+i*11, 88, 1), (52+i*11, 88, 1), (54+i*11, 103, 1), (48+i*11, 103, 1)], rim(1.4, .4), BR, at=-18))
    a(slab([(-66, 62, 6), (-40, 44, 12), (82, 44, 3), (88, 28, 4), (130, 28, 5), (142, 46, 8), (150, 66, 4), (-60, 70, 4)], crown(16.5, .8), D))
    a(line(plate([(-56, 72, 4), (34, 66, 6), (150, 70, 2), (150, 75, 2), (34, 73, 6), (-52, 79, 3)], 16, 25, A, 1)))
    for y in (-30, 28, 132): a(screw((25 if y > 0 else 23.4, y, 70), 2.6, BR))
    t, g = porthole((-22, 94), 13, x=23.6); a(t); b.node('core', (0, -22, 94)); b.add('core', line(g))
    # turbine: twin brass rims with pitched vanes, lit inner tube
    a(tube(12, 24, 178, 186, BR, (0, 0, Z), seg=24, c=2, inner=D), tube(12, 20, 262, 270, BR, (0, 0, Z), seg=24, c=2, inner=D), rod(10, 170, 268, D, (0, 0, Z)), *[line(rod(11, 196+i*17, 204+i*17, GL, (0, 0, Z), seg=14)) for i in range(4)])
    for i in range(9):
        L = []
        for u in np.linspace(0, 1, 6):
            an = 2*math.pi*(i/9+u*.16); r = 23-4*u; y = 184+u*80; c, s = math.cos(an), math.sin(an); L.append(np.array([((r-q)*c-t*s, y, Z+(r-q)*s+t*c) for q, t in ((0, -3), (0, 3), (8, 2), (8, -2))]))
        a(loops(L, BR if i % 3 == 0 else B, angle=40))
    # angled fore-grip and folding wire stock
    a(slab([(148, 60, 3), (178, 60, 6), (190, 44, 14), (196, -6, 6), (176, -10, 5), (166, 34, 16), (146, 48, 8)], crown(12.5, .8), D)); a(slab([(174, -13, 3), (198, -9, 4), (197, -2, 1), (175, -6, 1)], rim(13.5, 1.5), BR))
    a(frame([(-96, 100, 0), (-190, 108, 24), (-262, 104, 12), (-268, 40, 14), (-230, 48, 26), (-98, 74, 0)], 9, 7, M, c=2, seg=5)); a(slab([(-276, 34, 8), (-262, 30, 4), (-258, 112, 4), (-272, 116, 8), (-280, 76, 40)], rim(15, 3), 'rubber'), line(slab([(-180, 96, 4), (-120, 92, 4), (-120, 106, 4), (-180, 112, 4)], crown(7, .7), A)))
    a(rail(-60, 128, 119, D, 9), slab([(-64, 112), (132, 110), (130, 120, 2), (-62, 120, 3)], rim(8, 1), D), irons(-46, 118, 142, 123))
    b.node('trigger', (0, 46, 46)); b.add('trigger', trigger(46, 46))
    b.node('mag', (0, 109, 36)); b.add('mag', cell_mag(92, 126, 40, -92, -10, 10))
    b.node('bolt', (0, 96, 96)); b.add('bolt', slab([(70, 88, 1), (108, 88, 1), (108, 103, 1), (70, 103, 1)], rim(3, .8), M, at=19), *[slab([(74+i*5, 89), (76+i*5, 89), (76+i*5, 102), (74+i*5, 102)], rim(3.6, .4), D, at=19) for i in range(3)], rod(3.6, 20, 34, BR, (0, 100, 96), 'x', 10), lathe([(0, 32), (6, 32), (6, 39), (0, 40)], A, (0, 100, 96), 'x', 10))
    b.node('optic', (0, 40, 124)); b.add('optic', *reflex(40, 123, 143, 14, 12, 28))
    b.node('barrel_std', (0, 268, Z)); b.add('barrel_std', *brake(266, Z, 10.5, 40, 2))
    b.node('barrel_long', (0, 268, Z)); b.add('barrel_long', tube(9, 17, 268, 420, B, (0, 0, Z), seg=20, c=3, inner='rubber'), *[torus(17, 1.6, BR, (0, 290+i*10, Z), 'y', 20, 6) for i in range(3)], tube(8, 19, 414, 424, BR, (0, 0, Z), inner='rubber'))
    b.sock('muzzle', (0, 310, Z)); b.sock('muzzle_long', (0, 428, Z)); b.sock('eject', (20, 76, 96)); b.sock('hand_l', (0, 180, 24)); b.sock('sight', (0, -46, 142))
    return b.done(), dict(c=(0, .03, .04), d=1.05, hide=('barrel_long',))

def gravel():
    b = Build('gravel', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Z = 112
    a(grip(top=(6, 46), bot=(-26, -62), hx=14.5, hy=23), guard(20, 92, 44, 8))
    a(slab([(-92, 66, 14), (-40, 44, 14), (92, 40, 4), (104, 58, 8), (212, 58, 8), (212, 140, 6), (60, 146, 8), (-40, 146, 26), (-100, 116, 10)], rim(20, 3), D))
    a(plate([(-88, 74, 10), (-34, 62, 16), (90, 62, 6), (108, 78, 8), (204, 78, 6), (204, 134, 8), (60, 140, 10), (-36, 140, 24), (-92, 112, 10)], 16, 28, B, 3, 8, BR, gw=1.6, holes=[[(26, 98, 5), (104, 98, 5), (104, 128, 5), (26, 128, 5)]]))
    a(frame([(24, 96, 4), (106, 96, 4), (106, 130, 4), (24, 130, 4)], 3, 3, BR, True, x=27.6, c=.6), frame([(24, 96, 4), (106, 96, 4), (106, 130, 4), (24, 130, 4)], 3, 3, BR, True, x=-27.6, c=.6))
    for y, z in ((-74, 100), (120, 90), (192, 90), (192, 122), (-40, 74), (80, 72)): a(screw((28, y, z), 4, BR, h=1.8))
    a(line(plate([(116, 98, 2), (180, 98, 2), (186, 104, 3), (180, 110, 2), (116, 110, 2)], 24, 29.8, A, 1.2)))
    t, g = porthole((-34, 106), 17, x=28.2); a(t); b.node('core', (0, -34, 106)); b.add('core', line(g))
    # twin barrels: heavy bore above, feed tube below, brass clamps, vented rib
    a(rod(13, 200, 512, D, (0, 0, 66), seg=18, c=3), lathe([(0, 500), (15, 500), (16, 503), (16, 520), (11, 528), (0, 528)], BR, (0, 0, 66), seg=16))
    for y in (222, 486): a(slab([(-19, 60, 8), (0, 48, 8), (19, 60, 8), (21, 112, 14), (12, 136, 6), (-12, 136, 6), (-21, 112, 14)], rim(9, 1.6, 4), BR if y > 300 else D, 'y', at=y)); a(screw((19.8, y, 88), 3.4, M))
    a(slab([(204, 132), (560, 132), (560, 138, 2), (204, 142, 2)], rim(6, 1), D), rail(40, 200, 144, D, 10)); a(irons(-6, 548, 164, 144, base1=134))
    for i in range(12): a(nx.box((8*S, 9*S, 9*S), (0, (246+i*20)*S, 130*S), D))
    b.node('pump', (0, 330, 66)); w = lambda y: 24-2.5*((y-330)/80)**2
    s = [(244, 17, 18, 68, 3, D), (246, 20, 21, 68, 3.2, BR), (254, 20, 21, 68, 3.2, BR), (256, 18, 19, 68, 3.2, D)]
    for i in range(7): y = 260+i*21; s += [(y, w(y), w(y)+1, 67, 3.4), (y+15, w(y+15), w(y+15)+1, 67, 3.4), (y+16.4, w(y)-3, w(y)-2, 67, 3.4, D), (y+19.6, w(y)-3, w(y)-2, 67, 3.4)]
    s += [(408, 20, 21, 68, 3.2, BR), (416, 20, 21, 68, 3.2, BR), (418, 16, 17, 68, 3)]
    p = loft(s, B, 20); b.add('pump', p, line(plate([(262, 80, 2), (400, 80, 2), (400, 84, 2), (262, 84, 2)], 14, 25, A, 1)))
    # shell drum (mag): six brass-headed cartridges in a dark carrier
    b.node('mag', (0, 148, 36)); c = lambda *o: b.add('mag', *o)
    c(lathe([(0, 116), (31, 116), (34, 119), (34, 126), (30, 128), (30, 166), (34, 168), (34, 177), (31, 180), (0, 180)], D, (0, 0, 36), seg=24, mats=[None]*2+[BR]+[None]*3+[BR]+[None]*3))
    for i in range(6):
        t = math.radians(i*60+30); x, z = 21.5*math.cos(t), 36+21.5*math.sin(t); c(lathe([(0, 111), (8, 111), (9.4, 113), (9.4, 117)], BR, (x, 0, z), seg=12), rod(8.4, 124, 184, A, (x, 0, z), seg=12, c=2)); 
        x, z = 30*math.cos(t), 36+30*math.sin(t); c(line(nx.move(nx.box((3*S, 30*S, 9*S), (0, 0, 0), GL), (x*S, 147*S, z*S), (0, -math.degrees(t), 0))))
    # shoulder stock: ceramic with leather cheek wrap
    a(lathe([(0, -102), (17, -102), (20, -106), (20, -118), (16, -120), (16, -132), (0, -134)], BR, (0, 0, 98), seg=20))
    a(slab([(-126, 66, 10), (-122, 120, 12), (-160, 128, 16), (-330, 128, 6), (-336, -2, 8), (-306, -6, 12), (-262, 40, 40), (-190, 62, 20)], crown(20, 1.3), B)); a(slab([(-350, -8, 10), (-332, -6, 4), (-327, 131, 4), (-346, 132, 12), (-356, 70, 60)], rim(20, 4), 'rubber'))
    a(slab([(-200, 72, 4), (-176, 68, 6), (-170, 131, 5), (-290, 131, 5), (-292, 66, 4), (-250, 50, 20)], [(0, 21), (2, 22.4), (5, 22.4), (5.4, 21.8), (6.4, 21.8), (6.8, 22.4)], 'leather'))
    for i in range(3): a(plate([(-314+i*8, 60+i*2, 1.5), (-310+i*8, 60+i*2, 1.5), (-310+i*8, 112, 1.5), (-314+i*8, 112, 1.5)], 16, 21.4, BR, .8))
    b.node('trigger', (0, 52, 44)); b.add('trigger', trigger(52, 44, l=26))
    b.node('bolt', (0, 92, 113)); b.add('bolt', slab([(34, 101, 2), (100, 101, 2), (100, 125, 2), (34, 125, 2)], rim(23.6, 1), M), *[slab([(42+i*7, 103), (45+i*7, 103), (45+i*7, 123), (42+i*7, 123)], rim(24.4, .5), D) for i in range(4)])
    b.node('optic', (0, 110, 148)); b.add('optic', *reflex(110, 148, 170, 18, 14, 36))
    for n, l in (('barrel_std', 590), ('barrel_long', 740)):
        b.node(n, (0, 212, Z)); b.add(n, tube(13, 18, 204, l, M, (0, 0, Z), seg=22, c=1.5, inner='rubber'), tube(13, 24, l-34, l+6, B, (0, 0, Z), seg=22, c=4, inner='rubber'), torus(23.4, 2, BR, (0, l-27, Z), 'y', 22, 6), torus(23.4, 2, BR, (0, l-2, Z), 'y', 22, 6)); 
        if l > 700: b.add(n, *[torus(18.4, 2, BR, (0, 610+i*12, Z), 'y', 22, 6) for i in range(4)])
    b.sock('muzzle', (0, 598, Z)); b.sock('muzzle_long', (0, 748, Z)); b.sock('eject', (28, 66, 113)); b.sock('hand_l', (0, 330, 50), 'pump'); b.sock('sight', (0, -6, 164))
    return b.done(), dict(c=(0, .12, .06), d=1.55, hide=('barrel_long',))

def scope(y0, y1, z, base, R=17, F=27, ys=()):
    """Hollow telescopic sight; you can look through it."""
    L = y1-y0; p = [(12, y0+2), (17, y0), (20, y0+3), (20, y0+34), (R, y0+44), (R, y1-90), (F, y1-60), (F, y1-3), (F-2, y1), (F-4, y1), (F-4, y1-58), (R-3, y1-92), (R-3, y0+44), (12, y0+30), (12, y0+2)]
    o = [lathe(p, B, (0, 0, z), seg=24, mats=['rubber', 'rubber', 'rubber', D, D, B, B, BR, BR, 'rubber', 'rubber', 'rubber', 'rubber', 'rubber'])]
    o += [lathe([(F-3.5, y1-9), (F*.5, y1-6), (0, y1-5)], 'glass', (0, 0, z), seg=20), lathe([(0, y0+8), (8, y0+9), (12.5, y0+11)], 'glass_clear', (0, 0, z), seg=16), line(torus(F-2.6, 1, GL, (0, y1-3, z), 'y', 24, 6))]
    m = (y0+44+y1-90)/2; o += [rod(10, 0, 27, D, (0, m, z), 'z', 14), lathe([(0, 24), (11.5, 24), (12.5, 26), (12.5, 34), (10, 37), (0, 37)], BR, (0, m, z), 'z', 16), rod(9, 0, 25, D, (0, m, z), 'x', 14), lathe([(0, 22), (10, 22), (11, 24), (11, 31), (0, 32)], A, (0, m, z), 'x', 14)]
    for y in ys: o += [tube(R-1, R+5, y-8, y+8, D, (0, 0, z), seg=20, c=1.4), slab([(y-10, base), (y+10, base), (y+7, z-R), (y-7, z-R)], rim(9, 1), D), screw((9, y, base+6), 3, BR), torus(R+5, 1, BR, (0, y, z), 'y', 20, 6)]
    return o

def longshore():
    b = Build('longshore', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Z = 96
    a(grip(top=(4, 44), bot=(-22, -64), back=B), guard(20, 86, 44, 10))
    a(slab([(-70, 50, 12), (-20, 42, 10), (90, 42, 4), (96, 26, 4), (150, 24, 5), (160, 50, 10), (290, 60, 8), (300, 118, 5), (-40, 122, 10), (-84, 96, 12)], rim(14, 2), D))
    # single flowing ceramic flank from cheek to fore-end, like a hull
    f = [(-80, 74, 10), (-20, 66, 20), (120, 58, 24), (300, 66, 30), (560, 84, 10), (586, 96, 2), (560, 106, 8), (300, 112, 20), (170, 117, 10), (-36, 118, 14), (-84, 96, 12)]
    a(plate(f, 9, 20, B, 3, 7, None, 1, holes=[[(44, 88, 4), (140, 88, 4), (146, 106, 4), (44, 106, 4)]]), plate(f, 9, 20, B, 3, 7, None, -1))
    for i in range(5): q = [(300+i*42, 84, 4), (326+i*42, 85, 4), (334+i*42, 97, 4), (308+i*42, 98, 4)]; a(plate(q, 12, 20.7, D, .8), line(plate([(308+i*42, 89, 1), (322+i*42, 89.5, 1), (325+i*42, 93, 1), (311+i*42, 93, 1)], 15, 21.4, GL, .4)))
    a(line(plate([(-60, 80, 3), (0, 73, 20), (120, 65, 30), (290, 72, 30), (290, 76, 30), (120, 71, 30), (0, 80, 20), (-56, 86, 3)], 16, 21.6, A, .8)))
    a(frame([(42, 86, 4), (142, 86, 4), (148, 108, 4), (42, 108, 4)], 3, 2.6, BR, True, x=20, c=.6), slab([(40, 84), (150, 84), (150, 110), (40, 110)], [(0, 13.5)], 'rubber'))
    for y, z in ((-64, 94), (20, 82), (170, 80), (270, 84), (170, 108), (540, 95)): a(screw((20, y, z), 3, BR))
    t, g = porthole((-28, 98), 13, x=20.2); a(t); b.node('core', (0, -28, 98)); b.add('core', line(g))
    # thumb-hole stock
    st = slab([(-66, 60, 8), (-70, 110, 8), (-120, 118, 20), (-200, 138, 24), (-318, 140, 6), (-324, 0, 8), (-296, -4, 10), (-250, 26, 40), (-150, 34, 40)], crown(17, 1.1), B, seg=5)
    st = hole(st, [(-106, 62, 16), (-104, 88, 14), (-190, 98, 16), (-262, 96, 14), (-262, 60, 20), (-190, 54, 24)]); a(st); a(frame([(-106, 62, 16), (-104, 88, 14), (-190, 98, 16), (-262, 96, 14), (-262, 60, 20), (-190, 54, 24)], 35.5, 2.4, BR, True, c=.6))
    a(slab([(-196, 134, 10), (-304, 136, 4), (-304, 154, 8), (-214, 152, 14)], rim(13, 3), 'leather'), rod(4, 120, 140, BR, (0, -230, 0), 'z', 10), rod(4, 120, 140, BR, (0, -286, 0), 'z', 10))
    a(slab([(-340, -6, 10), (-321, -4, 4), (-316, 143, 4), (-336, 144, 12), (-345, 70, 60)], rim(17, 4), 'rubber')); [a(line(plate([(-312, 20+i*9, 1.5), (-280, 24+i*9, 1.5), (-280, 28+i*9, 1.5), (-312, 24+i*9, 1.5)], 14, 18, BR, .7))) for i in range(3)]
    # folded bipod under the fore-end
    for s in (1, -1): a(rod(4.6, 330, 520, D, (s*13, 0, 66), seg=10), rod(3.4, 505, 548, M, (s*13, 0, 66), seg=10), lathe([(0, 544), (6, 544), (7, 548), (7, 556), (0, 558)], 'rubber', (s*13, 0, 66), seg=10), tube(4, 6.4, 370, 378, BR, (s*13, 0, 66), seg=10))
    a(slab([(312, 58, 5), (344, 60, 5), (346, 78, 2), (310, 76, 2)], rim(18, 2), D), screw((18, 328, 67), 4, BR))
    a(rail(-20, 280, 119, D, 10))
    b.node('trigger', (0, 48, 44)); b.add('trigger', trigger(48, 44, BR))
    b.node('mag', (0, 122, 36)); b.add('mag', cell_mag(100, 146, 42, -28, 8, 11))
    b.node('bolt', (0, 126, 98)); b.add('bolt', rod(9.5, 46, 138, M, (8, 0, 97), seg=16, c=1.6), *[torus(9.6, 1, D, (8, 62+i*8, 97), 'y', 16, 6) for i in range(4)], hose([(12, 118, 97, 0), (34, 116, 92, 10), (46, 106, 66, 0)], 4, M), lathe([(0, -9), (6, -8), (9, -2), (9, 3), (6, 8), (0, 9)], A, (47, 105, 62), 'z', 14))
    b.node('optic', (0, 120, 124)); b.add('optic', *scope(-30, 270, 160, 124, ys=(44, 146)))
    for n, l in (('barrel_std', 860), ('barrel_long', 1010)):
        b.node(n, (0, 560, Z)); b.add(n, *barrel(520, l, Z, 9), tube(8, 14, 586, 604, BR, (0, 0, Z)), *[torus(10.6, 1.8, BR, (0, l-60+i*9, Z), 'y', 18, 6) for i in range(3)])
        k = tube(6, 15, l-4, l+76, D, (0, 0, Z), seg=8, c=2, inner='rubber'); k = hole(k, *[[(l+14+i*20, Z-7, 2), (l+22+i*20, Z-7, 2), (l+28+i*20, Z+7, 2), (l+20+i*20, Z+7, 2)] for i in range(3)]); b.add(n, k, tube(7, 17, l+70, l+78, BR, (0, 0, Z), seg=8, inner='rubber'))
    b.sock('muzzle', (0, 940, Z)); b.sock('muzzle_long', (0, 1090, Z)); b.sock('eject', (20, 90, 98)); b.sock('hand_l', (0, 230, 58)); b.sock('sight', (0, -30, 160))
    return b.done(), dict(c=(0, .30, .06), d=2.25, hide=('barrel_long',))

def helix():
    b = Build('helix', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Z = 122
    a(grip(top=(4, 44), bot=(-24, -64), hx=14.5, hy=23), guard(20, 90, 44, 8))
    # rear hull
    s = [(-210, 26, 26, Z, 2.2, D), (-206, 34, 34, Z, 2.2, BR), (-196, 34, 34, Z, 2.2, BR), (-193, 30, 30, Z, 2.2, D), (-186, 38, 39, Z, 2.4), (-120, 45, 48, Z, 2.6), (-20, 47, 51, Z, 2.7), (90, 45, 48, Z, 2.6), (128, 41, 42, Z, 2.4, D), (131, 37, 38, Z, 2.3, D), (135, 43, 43, Z, 2.2, BR), (146, 43, 43, Z, 2, BR), (150, 34, 34, Z, 2)]
    h = loft(s, B, 28); h = hole(h, [(-150, 118, 10), (-60, 112, 10), (-60, 146, 10), (-150, 142, 10)]); a(h); a(loft([(-158, 33, 34, Z), (-50, 33, 34, Z)], D, 16))
    for i in range(6): a(slab([(-142+i*13, 116, 1), (-138+i*13, 116, 1), (-132+i*13, 144, 1), (-136+i*13, 144, 1)], rim(41, .8), BR))
    a(slab([(-96, 84, 14), (-40, 50, 18), (-14, 42, 6), (88, 42, 4), (96, 34, 6), (150, 44, 8), (150, 92, 6), (-90, 94, 6)], crown(19, 1), D))
    a(line(plate([(-30, 98, 6), (60, 92, 10), (120, 100, 3), (120, 106, 3), (60, 100, 10), (-28, 105, 4)], 30, 47.4, A, 1.2)))
    t, g = porthole((34, 126), 21, x=47.4); a(t); b.node('core', (0, 34, 126)); b.add('core', line(g))
    for y, z in ((-10, 146), (84, 146), (84, 112), (-168, 122)): a(screw((45.5 if y > -100 else 40, y, z), 3.4, BR))
    for y, z in ((-60, 72), (4, 58), (120, 58)): a(screw((19, y, z), 3, BR))
    # accelerator cage: glowing column, three struts, helical coils that spin
    a(line(rod(11, 146, 452, GL, (0, 0, Z), seg=16)), lathe([(16, 146), (22, 146), (22, 156), (14, 168), (11, 168)], BR, (0, 0, Z)), lathe([(11, 432), (15, 432), (24, 446), (24, 456), (16, 456)], BR, (0, 0, Z)))
    for an in (90, 210, 330): 
        t = math.radians(an); x, z = 40*math.cos(t), Z+40*math.sin(t); a(rod(5, 140, 462, D, (x, 0, z), seg=10)); a(tube(4, 7.5, 292, 306, BR, (x, 0, z), seg=10))
    a(slab([(-26, 160, 8), (26, 160, 8), (22, 176, 8), (-22, 176, 8)], rim(150, 4), B, 'y', at=300)); a(line(slab([(-6, 176, 1), (6, 176, 1), (6, 178.4, 1), (-6, 178.4, 1)], [(0, 130)], A, 'y', at=300)))
    for i, (y, d) in enumerate(((172, 1), (262, -1), (352, 1))):
        n = f'coil_{i+1}'; b.node(n, (0, y+38, Z)); c = lambda *o: b.add(n, *o)
        for ph in (0, 180):
            P = [(27*math.cos(q), y+8+60*(q/(2.6*math.pi)), Z+27*math.sin(q)) for q in np.linspace(0, 2.6*math.pi, 26)]; k = nx.move(nx.pipe([tuple(v*S for v in p) for p in P], 4.2*S, 'copper' if ph else BR, 7), (0, 0, 0)); k.data.transform(Matrix.Translation((0, 0, Z*S)) @ nx.euler((0, ph, 0)) @ Matrix.Translation((0, 0, -Z*S))); c(k)
        for yy in (y+3, y+73): c(tube(20, 33, yy-4, yy+4, D, (0, 0, Z), seg=24, c=1.6)); c(torus(32.4, 1.6, BR, (0, yy, Z), 'y', 24, 6))
        for q in range(4): t = math.radians(q*90+45); c(line(nx.move(nx.box((5*S, 4*S, 9*S), (0, 0, 0), GL), (32*math.cos(t)*S, (y+73)*S, (Z+32*math.sin(t))*S), (0, -math.degrees(t), 0))))
    # carry handle, shoulder pad, feed hose
    a(frame([(-150, 164, 0), (-140, 200, 18), (30, 206, 18), (60, 168, 0)], 15, 9, D, c=2.4, seg=4), slab([(-120, 198, 4), (20, 203, 4), (18, 212, 4), (-118, 207, 4)], rim(9.5, 2), 'leather'))
    a(slab([(-236, 40, 12), (-216, 40, 6), (-208, 100, 10), (-206, 160, 8), (-226, 166, 10), (-240, 100, 60)], rim(24, 5), 'rubber')); a(hose([(26, -186, 92, 0), (44, -160, 66, 24), (30, -96, 62, 20), (16, -76, 78, 0)], 6, 'copper'), hose([(-26, -186, 92, 0), (-44, -160, 66, 24), (-30, -96, 62, 20), (-16, -76, 78, 0)], 6, 'copper'))
    b.node('trigger', (0, 50, 44)); b.add('trigger', trigger(50, 44))
    b.node('mag', (0, 122, 40)); b.add('mag', rod(17, 104, 146, D, (0, 0, 14), seg=18, c=3), line(tube(12, 18.4, 114, 136, GL, (0, 0, 14), seg=18)), *[tube(12, 21, y, y+6, BR, (0, 0, 14), seg=18, c=1.4) for y in (102, 110, 134, 142)], slab([(110, 24), (140, 24), (138, 46), (112, 46)], rim(11, 1.5), D), slab([(108, -8, 3), (142, -8, 3), (138, 0), (112, 0)], rim(9, 1.5), A))
    b.node('bolt', (0, -20, 176)); b.add('bolt', slab([(-46, 166, 3), (10, 166, 3), (4, 182, 4), (-40, 182, 4)], rim(14, 2), BR), slab([(-38, 176), (0, 176), (-2, 186, 2), (-36, 186, 2)], rim(9, 1.5), A))
    b.node('optic', (0, 200, 178)); b.add('optic', *reflex(196, 177, 200, 18, 14, 36)); b.sock('sight', (0, 90, 200))
    # petal emitters
    for n, y0, l in (('barrel_std', 452, 70), ('barrel_long', 452, 170)):
        b.node(n, (0, y0, Z)); b.add(n, lathe([(18, y0), (46, y0), (48, y0+3), (48, y0+12), (44, y0+16), (36, y0+l*.6), (33, y0+l*.6+6), (22, y0+l*.6+6), (17, y0+10), (18, y0)], B, (0, 0, Z), seg=28, mats=[D, BR, BR, BR, None, D, D, 'gun_hot', 'gun_hot'])); e = y0+l*.6
        for i in range(6):
            q = horn([(0, y0+l*.3, 40), (0, e, 41), (0, e+34, 46), (0, e+62, 38)], 13, B, 1.25, 8, up=(1, 0, 0), n=9, taper=lambda u: 1-u**2.2); k = line(horn([(0, y0+l*.5, 45), (0, e+10, 51), (0, e+36, 54), (0, e+56, 45)], 3, A, 1.6, 6, n=8, taper=lambda u: 1-u**2)); [w.data.transform(Matrix.Translation((0, 0, Z*S)) @ nx.euler((0, i*60, 0))) for w in (q, k)]; b.add(n, q, k)
        if l > 100: b.add(n, *[torus(44-i*2.6, 2.6, BR, (0, y0+30+i*18, Z), 'y', 28, 6) for i in range(4)])
    b.sock('muzzle', (0, 560, Z)); b.sock('muzzle_long', (0, 620, Z)); b.sock('eject', (0, -210, Z)); b.sock('hand_l', (0, 224, 80))
    a(slab([(196, 44, 5), (216, 40, 5), (228, 60, 5), (232, 92, 4), (208, 92, 4)], rim(12, 2.5), G), slab([(176, 86, 4), (260, 86, 4), (250, 96, 2), (186, 96, 2)], rim(14, 2), D))
    return b.done(), dict(c=(0, .16, .08), d=1.55, hide=('barrel_long',))

def arclight():
    b = Build('arclight', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Z = 110
    a(grip(top=(4, 44), bot=(-24, -64), hx=14.5, hy=23), guard(20, 90, 44, 8))
    a(slab([(-150, 70, 14), (-60, 44, 20), (92, 42, 4), (104, 50, 6), (250, 56, 10), (268, 90, 6), (268, 134, 6), (240, 158, 10), (-90, 164, 24), (-160, 130, 16)], rim(20, 3), D))
    a(plate([(-146, 78, 10), (-50, 62, 24), (110, 62, 10), (236, 70, 12), (250, 92, 8), (170, 92, 10), (150, 120, 14), (30, 120, 14), (10, 150, 12), (-86, 156, 20), (-152, 126, 12)], 16, 31, B, 3.4, 8, BR, gw=1.4))
    a(line(plate([(-120, 86, 4), (-40, 72, 20), (100, 72, 4), (100, 78, 4), (-38, 80, 20), (-116, 94, 4)], 26, 33, A, 1)))
    t, g = porthole((-74, 122), 19, x=31.4); a(t); b.node('core', (0, -74, 122)); b.add('core', line(g))
    for y, z in ((-134, 104), (-24, 140), (-24, 90), (130, 80), (222, 82)): a(screw((31, y, z), 4, BR, h=1.8))
    # capacitor bank: four canisters leaning in cradles
    for i in range(4):
        y = 60+i*50; n = f'cap_{i+1}'; b.node(n, (0, y, 138)); q = [lathe([(0, 116), (13, 116), (15, 119), (15, 126), (13, 128), (13, 154), (15, 156), (15, 164), (11, 169), (6, 169), (6, 174), (0, 175)], D, (s*24, y, 0), 'z', 12, mats=[BR]*4+['copper']+[BR]*4+[D]*3) for s in (1, -1)]
        q += [line(tube(12, 14.2, 134+k*8, 138+k*8, GL, (s*24, y, 0), 'z', 12)) for s in (1, -1) for k in (0, 1)]; b.add(n, *q, slab([(y-6, 168), (y+6, 168), (y+4, 173, 1), (y-4, 173, 1)], rim(22, 1), BR))
    a(slab([(36, 112, 6), (236, 112, 6), (232, 124, 4), (40, 124, 4)], rim(42, 3), D)); a(slab([(34, 176, 3), (236, 176, 3), (232, 184, 4), (40, 184, 4)], rim(12, 2), D)); a(slab([(22, 150), (40, 150), (44, 186, 4), (26, 180, 4)], rim(12, 2), D), slab([(232, 130), (252, 130), (246, 186, 4), (228, 186, 4)], rim(12, 2), D))
    a(rail(50, 226, 184, D, 10))
    # rails: two long tapering spars with copper bus faces and stand-off clamps
    def spar(y0, y1, up):
        s = 1 if up else -1; T = [(y0, s*13), (y1-6, s*11), (y1+20, s*13, 4), (y1-6, s*24, 14), (y0+330, s*33, 60), (y0+314, s*42, 6), (y0+150, s*48, 20), (y0+136, s*58, 6), (y0+30, s*62, 14), (y0, s*50, 4)]; T = [(q[0], Z+q[1], *(q[2:] or (1,))) for q in T]
        C = [(y0+4, Z+s*9.5), (y1-10, Z+s*9), (y1-6, Z+s*13), (y0+4, Z+s*15)]
        l = [(y0+60, Z+s*30, 2), (y1-90, Z+s*21, 20), (y1-60, Z+s*24, 1), (y0+200, Z+s*33, 40), (y0+60, Z+s*37, 2)]
        return [*[slab([(y0+150+i*13, Z+s*36), (y0+155+i*13, Z+s*36), (y0+158+i*13, Z+s*(53-i), 1), (y0+153+i*13, Z+s*(53-i), 1)], rim(12, 1), BR) for i in range(4)], slab(T, crown(17, .9), B), slab(C, rim(9, 1.4), 'copper'), line(plate(l, 14, 18.6, A, .8)), line(slab([(y0+10, Z+s*8.8), (y1-16, Z+s*8.4), (y1-16, Z+s*10), (y0+10, Z+s*10)], [(0, 3)], GL))]
    b.node('rail_top', (0, 260, Z+20)); b.add('rail_top', *spar(258, 860, True)); b.node('rail_bottom', (0, 260, Z-20)); b.add('rail_bottom', *spar(258, 860, False))
    for y, h in ((300, 66), (470, 53), (640, 38)):
        f = [(-22, Z-h, 7), (22, Z-h, 7), (24, Z, 8), (22, Z+h, 7), (-22, Z+h, 7), (-24, Z, 8)]; k = slab(f, rim(9, 2, 4), D, 'y', at=y); k = nx.cut(k, slab([(-19.5, Z-h+4), (19.5, Z-h+4), (19.5, Z+h-4), (-19.5, Z+h-4)], [(0, 40)], D, 'y', at=y)); a(fin(k, 50, False)); a(screw((23.4, y, Z), 4, BR), screw((22.2, y, Z+h-12), 2.4, M), screw((22.2, y, Z-h+12), 2.4, M))
    # sockets for modification: muzzle clamps
    for n, y in (('barrel_std', 846), ('barrel_long', 846)):
        b.node(n, (0, y, Z)); f = [(-22, Z-36, 8), (22, Z-36, 8), (27, Z, 8), (22, Z+36, 8), (-22, Z+36, 8), (-27, Z, 8)]; Ls = [y-16] if n == 'barrel_std' else [y-16, y+60, y+130]
        for q in Ls: k = slab(f, rim(10, 2.4), BR, 'y', at=q); a_ = slab([(-18, Z-31, 5), (18, Z-31, 5), (18, Z+31, 5), (-18, Z+31, 5)], [(0, 40)], 'rubber', 'y', at=q); b.add(n, fin(nx.cut(k, a_), 50, False))
        if len(Ls) > 1: b.add(n, *[slab([(y-10, Z+s*12, 2), (y+150, Z+s*11, 2), (y+168, Z+s*22, 4), (y+130, Z+s*32, 8), (y-10, Z+s*32, 3)], crown(13, .7), B) for s in (1, -1)], *[slab([(y, Z+s*8.5), (y+140, Z+s*8.5), (y+140, Z+s*13), (y, Z+s*13)], rim(7, 1), 'copper') for s in (1, -1)])
    # stock
    a(lathe([(0, -160), (22, -160), (24, -164), (24, -176), (18, -178), (18, -194), (0, -196)], BR, (0, 0, 106), seg=20)); a(slab([(-184, 70, 10), (-180, 138, 14), (-300, 146, 8), (-306, 10, 10), (-280, 6, 10), (-250, 56, 30)], crown(20, 1.2), B)); a(slab([(-322, 2, 10), (-302, 4, 4), (-296, 150, 4), (-318, 150, 12), (-328, 76, 60)], rim(20, 4), 'rubber'))
    a(hose([(20, -186, 76, 0), (34, -160, 52, 20), (24, -90, 50, 20), (14, -60, 58, 0)], 5, 'copper'), hose([(-20, -186, 76, 0), (-34, -160, 52, 20), (-24, -90, 50, 20), (-14, -60, 58, 0)], 5, 'copper'))
    b.node('trigger', (0, 50, 44)); b.add('trigger', trigger(50, 44)); b.node('mag', (0, 160, 46)); b.add('mag', cell_mag(126, 196, 54, -26, 10, 14, 1))
    b.node('bolt', (0, -20, 160)); b.add('bolt', slab([(-60, 156, 3), (0, 156, 3), (-6, 172, 4), (-54, 170, 4)], rim(12, 2), BR), *[slab([(-50+i*10, 166), (-46+i*10, 166), (-46+i*10, 175, 1), (-50+i*10, 175, 1)], rim(12.6, .6), D) for i in range(4)])
    b.node('optic', (0, 130, 190)); b.add('optic', *scope(40, 260, 216, 188, 14, 21, (110, 176))); b.sock('sight', (0, 40, 216))
    b.sock('muzzle', (0, 876, Z)); b.sock('muzzle_long', (0, 1016, Z)); b.sock('eject', (30, -20, 164)); b.sock('hand_l', (0, 300, 62))
    return b.done(), dict(c=(0, .24, .06), d=2.15, hide=('barrel_long',))

TRIAD_POSES = {   # Blender mm offsets and degrees, converted to Unity below
    'rifle': {},
    'precision': {'rail_l': ((0, 200, 0), (0, 12, 0)), 'rail_r': ((0, 200, 0), (0, -12, 0)), 'stock': ((0, -64, 6), (0, 0, 0)), 'shroud': ((0, 150, 4), (0, 0, 0)), 'core': ((0, -30, 0), (0, 0, 0))},
    'cannon': {'rail_l': ((-16, 70, 0), (0, 0, 13)), 'rail_r': ((16, 70, 0), (0, 0, -13)), 'stock': ((0, 74, -16), (-6, 0, 0)), 'shroud': ((0, -96, 40), (24, 0, 0)), 'core': ((0, 250, 0), (0, 0, 0))}}
TRIAD_MUZZLE = {'rifle': 420, 'precision': 650, 'cannon': 440}

def unity_euler(deg):
    q = nx._uq(nx.euler(deg).to_quaternion()); x, y, z, w = q
    m12, m02, m22, m10, m11 = 2*(y*z-x*w), 2*(x*z+y*w), 1-2*(x*x+y*y), 2*(x*y+z*w), 1-2*(x*x+z*z)
    return [round(math.degrees(a), 3) for a in (math.asin(max(-1, min(1, -m12))), math.atan2(m02, m22), math.atan2(m10, m11))]

def triad():
    b = Build('triad', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); Z = 108
    a(grip(top=(4, 46), bot=(-24, -64), hx=14, hy=22.5), guard(20, 90, 46, 9))
    a(slab([(-104, 78, 14), (-50, 50, 16), (92, 46, 4), (98, 32, 4), (152, 32, 5), (166, 60, 10), (166, 136, 5), (120, 146, 8), (-70, 146, 14), (-110, 122, 12)], rim(15, 2.4), D))
    # tri-lobed receiver: three ceramic petals around an open cell bay
    a(plate([(-100, 84, 10), (-46, 62, 20), (60, 60, 14), (40, 84, 12), (10, 90, 16), (-4, 140, 5), (-68, 142, 12), (-104, 120, 10)], 11, 22, B, 3, 7, BR, gw=1.3), plate([(66, 60, 10), (150, 62, 8), (160, 78, 5), (160, 130, 5), (118, 141, 8), (92, 140, 5), (98, 106, 16), (74, 84, 16)], 11, 22, B, 3, 7, BR, gw=1.3))
    a(line(plate([(-84, 94, 4), (-30, 76, 14), (34, 73, 3), (30, 79, 4), (-28, 84, 14), (-82, 102, 4)], 18, 23.6, A, .9)), line(plate([(112, 72, 2), (148, 74, 3), (152, 82, 2), (112, 80, 2)], 18, 23.6, A, .9)))
    for y, z in ((-84, 112), (-20, 130), (146, 122), (148, 92), (106, 132)): a(screw((22, y, z), 3, BR))
    a(tube(22, 30, 162, 172, BR, (0, 0, Z), seg=24, c=2)); a(rod(24, 160, 188, D, (0, 0, Z), seg=20, c=3)); a(torus(26, 2, BR, (0, 184, Z), 'y', 20, 6))
    for s in (1, -1):   # slide tracks for the rails
        a(slab([(100, Z-7, 2), (186, Z-7, 2), (186, Z+7, 2), (100, Z+7, 2)], rim(5, 1), M, at=s*24)); a(rod(3, 104, 190, BR, (s*30, 0, Z), seg=8))
    a(rail(-60, 96, 145, D, 10)); a(slab([(150, 48, 4), (232, 60, 6), (240, 76, 4), (150, 78, 3)], rim(11, 2), D), slab([(178, 56, 4), (196, 56, 4), (206, 26, 6), (188, 22, 6)], rim(10, 3), G))
    # exposed core: capsule that travels along the bore
    b.node('core', (0, 48, Z)); c = lambda *o: b.add('core', *o); c(line(loft([(8, 6, 6, Z, 2), (14, 14, 14, Z, 2), (26, 20, 20, Z, 2), (48, 22, 22, Z, 2), (70, 20, 20, Z, 2), (82, 14, 14, Z, 2), (88, 6, 6, Z, 2)], GL, 18, angle=80)))
    for an in range(0, 360, 60): c(nx.move(nx.move(frame([(6, 8, 0), (12, 18, 8), (30, 24.5, 14), (66, 24.5, 14), (84, 18, 8), (90, 8, 0)], 3, 2.4, BR, c=.5), rot=(0, an, 0)), (0, 0, Z*S)))
    c(torus(24.4, 1.8, BR, (0, 48, Z), 'y', 24, 6), lathe([(0, 2), (9, 2), (9, 8), (0, 9)], D, (0, 0, Z), seg=12), lathe([(0, 87), (9, 88), (9, 94), (0, 94)], D, (0, 0, Z), seg=12))
    # rails
    for s, n in ((-1, 'rail_l'), (1, 'rail_r')):
        X = s*37; b.node(n, (X, 150, Z)); r = lambda *o: b.add(n, *o)
        r(slab([(112, Z-15, 6), (150, Z-22, 12), (360, Z-17, 40), (438, Z-6, 6), (446, Z+4, 5), (400, Z+15, 20), (330, Z+18, 20), (316, Z+24, 5), (150, Z+24, 12), (112, Z+14, 6)], [(0, 1), (1.4, 4), (4, 6.5), (8, 6.5), (8.3, 5.8), (9.4, 5.8), (9.7, 6.5)], B, at=X))
        r(slab([(180, Z-9, 2), (400, Z-6, 10), (416, Z+1, 2), (396, Z+6, 10), (180, Z+8, 2)], [(0, 7), (.8, 8)], 'copper', at=X), line(slab([(190, Z-2.4, 1), (398, Z-1.6, 1), (398, Z+2, 1), (190, Z+2.4, 1)], [(0, 8.7)], GL, at=X)))
        r(line(slab([(130, Z+14, 2), (306, Z+16, 2), (312, Z+20, 2), (134, Z+20, 2)], [(0, 7.4), (.5, 8)], A, at=X))); 
        for i in range(3): r(slab([(126+i*9, Z-14, 1), (130+i*9, Z-14, 1), (130+i*9, Z+9, 1), (126+i*9, Z+9, 1)], rim(8, .7), BR, at=X))
        r(screw((abs(X)+6.5, 162, Z+1), 3, BR, s), screw((abs(X)+6.5, 430, Z+1), 2.4, BR, s))
    # shroud: vented half shell over the bore
    b.node('shroud', (0, 176, Z+22)); L = []
    for y, r0 in ((190, 31), (191.5, 33), (204, 33), (205, 31.4), (207, 31.4), (208, 33), (330, 29), (372, 25), (376, 23)):
        o = [(r0*math.cos(t), y, Z+r0*math.sin(t)*1.06) for t in np.linspace(math.radians(8), math.radians(172), 15)]; i = [(x*.80, y, Z+(z-Z)*.80) for x, _, z in o[::-1]]; L.append(np.array(o+i))
    h = loops(L, B, [None, BR, None, D, None]); h = hole(h, *[[(224+i*34, Z+10, 3), (242+i*34, Z+10, 3), (252+i*34, Z+26, 3), (234+i*34, Z+26, 3)] for i in range(4)]); b.add('shroud', h)
    b.add('shroud', line(slab([(214, Z+30, 2), (368, Z+24, 2), (366, Z+30, 6), (300, Z+44, 30), (214, Z+42, 5)], [(0, 1), (1.4, 3), (3, 3.6)], A)), *[slab([(186+i*8, Z+30, 1), (190+i*8, Z+30, 1), (190+i*8, Z+41, 1), (186+i*8, Z+41, 1)], rim(6, .7), BR) for i in range(3)])
    # stock
    b.node('stock', (0, -100, Z)); c = lambda *o: b.add('stock', *o)
    c(rod(13, -190, -60, D, (0, 0, Z-2), seg=18), *[torus(13.4, 1.8, BR, (0, -118-i*9, Z-2), 'y', 18, 6) for i in range(3)])
    st = slab([(-148, 82, 10), (-146, 128, 12), (-240, 142, 30), (-316, 146, 6), (-318, 14, 8), (-290, 12, 10), (-240, 62, 30)], crown(18, 1.1), B); st = hole(st, [(-196, 84, 8), (-192, 100, 8), (-286, 106, 6), (-292, 56, 10), (-262, 60, 14)]); c(st)
    c(line(plate([(-300, 132, 2), (-236, 128, 20), (-162, 118, 2), (-170, 112, 2), (-236, 121, 20), (-300, 124, 2)], 14, 19.4, A, .8)), slab([(-336, 8, 10), (-315, 10, 4), (-312, 149, 4), (-332, 146, 12), (-341, 76, 60)], rim(18, 4), 'rubber'), screw((18, -166, 98), 3.4, BR))
    b.node('trigger', (0, 52, 46)); b.add('trigger', trigger(52, 46)); b.node('mag', (0, 122, 40)); b.add('mag', cell_mag(102, 146, 48, -44, 14, 11))
    b.node('bolt', (0, 40, 146)); b.add('bolt', slab([(100, 142, 2), (140, 140, 2), (134, 153, 3), (104, 154, 3)], rim(11, 1.6), BR), slab([(112, 150), (126, 150), (124, 158, 2), (114, 158, 2)], rim(15, 1.6), A))
    b.node('optic', (0, 20, 150)); b.add('optic', *reflex(20, 149, 171)); b.sock('sight', (0, -60, 171))
    b.node('barrel_std', (0, 188, Z)); b.add('barrel_std', tube(9, 17, 186, 386, M, (0, 0, Z), seg=20, c=2, inner='gun_hot'), *[torus(17.4, 1.8, BR, (0, 382-i*8, Z), 'y', 20, 6) for i in range(2)], line(rod(5, 190, 380, GL, (0, 0, Z), seg=8)))
    b.node('barrel_long', (0, 188, Z)); b.add('barrel_long', tube(9, 17, 186, 520, M, (0, 0, Z), seg=20, c=2, inner='gun_hot'), *[torus(17.4, 1.8, BR, (0, 516-i*8, Z), 'y', 20, 6) for i in range(4)], line(rod(5, 190, 510, GL, (0, 0, Z), seg=8)))
    for k, y in TRIAD_MUZZLE.items(): b.sock('muzzle' if k == 'rifle' else 'muzzle_'+k, (0, y, Z))
    b.sock('eject', (22, 90, 124)); b.sock('hand_l', (0, 192, 40)); b.done()
    forms = []
    for k, P in TRIAD_POSES.items():
        F = {'name': k, 'muzzle': [0, round(Z*S, 4), TRIAD_MUZZLE[k]*S], 'nodes': []}
        for n in ('rail_l', 'rail_r', 'stock', 'shroud', 'core'):
            p, e = P.get(n, ((0, 0, 0), (0, 0, 0))); F['nodes'].append({'n': n, 'p': [round(v, 4) for v in nx._u([q*S for q in p])], 'e': unity_euler(e)})
        forms.append(F)
    json.dump({'space': 'p = metres added to the rest localPosition, e = localEulerAngles (rest rotation is identity)', 'forms': forms}, open(os.path.join(nx.RES, 'Data/triad.json'), 'w'), indent=1)
    return b, dict(c=(0, .12, .07), d=1.75, hide=('barrel_long',), poses=TRIAD_POSES)

def pose(b, P):
    for n, (p, e) in P.items(): pv = Vector(b.info[n][0])*S; b.ob[n].matrix_world = Matrix.Translation(Vector(p)*S+pv) @ nx.euler(e) @ Matrix.Translation(-pv)

def twinfangs():
    """One curved fang, used in both hands. Concave plasma edge towards +Z, ring pommel."""
    b = Build('twinfangs', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o)
    path = [(58, -4), (130, -22), (220, -18), (300, 22), (352, 92)]; fw = lambda u: 30*(1-u**2.4)**.8*(1+.25*math.sin(math.pi*min(1, u*1.6)))+.4
    T = lambda u: 1-.75*u
    a(blade(path, fw, lambda u: [(x*7*T(u), s) for x, s in ((0, -1), (.45, -.9), (1, -.5), (1, -.05), (.7, .15), (-.7, .15), (-1, -.05), (-1, -.5), (-.45, -.9))], B, 24, 26))
    st = lambda s0, s1, x0, m, t0, t1: blade(path, fw, lambda u: (lambda e: [(x0*T(u), (s0+s1)/2-(s1-s0)/2*e), (x0*T(u), (s0+s1)/2+(s1-s0)/2*e), (-x0*T(u), (s0+s1)/2+(s1-s0)/2*e), (-x0*T(u), (s0+s1)/2-(s1-s0)/2*e)])(max(.03, min(1, (u-t0)/.06, (t1-u)/.25))), m, 20, 30, t0, t1)
    a(st(-.52, -.08, 7.6, D, .06, .84), line(st(-.34, -.24, 8.2, GL, .12, .78)), st(.0, .10, 7.7, BR, .02, .9))
    # saw-back fins on the convex spine
    P = np.array(curve([(0, *p) for p in path], 400))[:, 1:]
    for i in range(4):
        k = 70+i*56; t = P[k+1]-P[k]; an = math.degrees(math.atan2(t[1], t[0])); q = slab([(-13, 6, 2), (13, 6, 2), (2, -9-1.5*(3-i), 2), (-16, -11-1.5*(3-i), 1)], [(0, 1), (2, 3.4), (4, 3.8)], BR); w = fw(k/399)
        a(shift(q, P[k][0]+t[1]/np.linalg.norm(t)*w*.8, P[k][1]-t[0]/np.linalg.norm(t)*w*.8, rot=(an, 0, 0)))
    e = lambda g: (lambda u: [(x*(3.2+g)*T(u)*min(1, u/.08+.2), s) for x, s in ((.4, .30-g*.03), (1, .46), (.5, .78+g*.05), (0, 1.02+g*.12), (-.5, .78+g*.05), (-1, .46), (-.4, .30-g*.03))])
    b.node('blade_glow', (0, 58, 0)); b.add('blade_glow', line(blade(path, fw, e(0), GL, 26, 60, .05)), line(blade(path, fw, e(1), 'hologram', 22, 60, .08)))
    for i in range(3): 
        k = 60+i*80; w = fw(k/399); t = P[k+1]-P[k]; an = math.degrees(math.atan2(t[1], t[0])); a(shift(slab([(-4, -8, 1), (4, -8, 1), (7, .5*w, 1), (1, .5*w, 1)], [(0, 6), (.8, 7)], BR), P[k][0], P[k][1], rot=(an, 0, 0)))
    a(slab([(36, -20, 8), (74, -30, 8), (92, -14, 6), (84, 18, 8), (60, 28, 8), (36, 20, 8)], [(0, 7), (2, 11), (4, 13), (6.5, 13), (6.8, 12), (8, 12), (8.3, 13)], D)); t, g = porthole((60, -1), 10, x=13); a(t); b.node('core', (0, 60, -1)); b.add('core', line(g))
    a(horn([(0, 56, 12), (0, 74, 36), (0, 110, 44)], 11, B, .8, 10, n=10)); a(line(horn([(0, 66, 18), (0, 82, 36), (0, 106, 43)], 3.6, A, 4.4, 8, n=9)))
    # knuckle bow
    a(frame([(52, -16, 0), (40, -52, 20), (-30, -58, 24), (-64, -20, 0)], 11, 6, B, c=2, seg=5), line(frame([(40, -48.5, 0), (32, -57.5, 14), (-24, -62, 14), (-44, -50, 0)], 5, 2, A, c=.5, seg=4)))
    s = [(-66, 10.5, 13.5, 0, 2.4)]
    for i in range(10): y = -64+i*9.7; q = 1+.10*math.sin(math.pi*(i+.5)/10); s += [(y, 11*q, 14*q, 0, 2.4), (y+1.4, 12.4*q, 16*q, 0, 2.4), (y+7.6, 12.4*q, 16*q, 0, 2.4), (y+9, 11*q, 14*q, 0, 2.4)]
    a(loft(s, G, 14)); a(loft([(-72, 12, 15, 0, 2.4), (-71, 14, 18, 0, 2.4), (-66, 14, 18, 0, 2.4), (-65, 12, 15, 0, 2.4)], BR, 18), torus(19, 5, B, (0, -92, 0), 'x', 24, 8), torus(19, 2, BR, (5, -92, 0), 'x', 24, 6), torus(19, 2, BR, (-5, -92, 0), 'x', 24, 6))
    b.sock('muzzle', (0, 350, 100)); b.sock('trail_a', (0, 90, 14)); b.sock('trail_b', (0, 350, 96)); b.sock('hand_l', (0, 0, 0))
    return b.done(), dict(c=(0, .13, .015), d=.98)

def gavel():
    """Rocket hammer: haft along +Y, strikes towards +Z, thrusters fire towards -Z."""
    b = Build('gavel', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o); H = 800
    a(rod(13, -300, 700, D, seg=16)); s = []
    for i in range(20): y = -160+i*17; s += [(y, 15, 16.5, 0, 2.4), (y+2, 17, 18.5, 0, 2.4), (y+13, 17, 18.5, 0, 2.4), (y+15, 15, 16.5, 0, 2.4)]
    a(loft(s, 'leather_dark', 14))
    for y in (-176, 184, 420): a(loft([(y-8, 14, 14, 0, 2.2), (y-7, 19, 20, 0, 2.2), (y-2, 19, 20, 0, 2.2), (y-1, 17, 18, 0, 2.2), (y+1, 17, 18, 0, 2.2), (y+2, 19, 20, 0, 2.2), (y+7, 19, 20, 0, 2.2), (y+8, 14, 14, 0, 2.2)], BR, 16))
    a(loft([(200, 15, 15, 0, 2.6), (204, 18, 22, 0, 3), (300, 17, 20, 0, 3), (400, 18, 22, 0, 3), (406, 15, 15, 0, 2.6)], B, 18), line(plate([(220, -4, 2), (384, -4, 2), (392, 0, 1), (384, 4, 2), (220, 4, 2), (212, 0, 1)], 12, 20, A, .8)))
    a(slab([(-188, -20, 4), (-188, 20, 4), (-236, 28, 16), (-300, 12, 8), (-312, 0, 4), (-300, -12, 8), (-236, -28, 16)], [(0, 7), (3, 15), (5, 18), (9, 18), (9.4, 17), (11, 17), (11.4, 18)], B)); t, g = porthole((-240, 0), 11, x=18); a(t); b.node('core', (0, -240, 0)); b.add('core', line(g))
    # collar below the head with braces and hoses
    a(loft([(560, 14, 14, 0, 2.4), (566, 22, 26, 0, 3), (640, 26, 34, 0, 3.4), (690, 34, 46, 0, 3.6), (694, 30, 40, 0, 3.4)], D, 20), loft([(628, 26, 33, 0, 3.4), (630, 29, 37, 0, 3.4), (640, 30, 38.5, 0, 3.4), (642, 27, 35, 0, 3.4)], BR, 20))
    for x in (1, -1): a(hose([(x*14, 440, -10, 0), (x*30, 480, -34, 20), (x*30, 600, -52, 40), (x*24, 690, -70, 0)], 5.5, 'copper'), hose([(x*14, 440, 10, 0), (x*28, 480, 26, 20), (x*30, 620, 40, 30), (x*26, 690, 56, 0)], 4, 'rubber'))
    # head
    b.node('head', (0, 690, 0)); h = lambda *o: b.add('head', *o); q = lambda z, x, y, m=None, e=3.6: (z, x, y, H, e, m)
    h(loft([q(-120, 52, 74, D), q(-112, 62, 86), q(-40, 70, 98), q(60, 72, 104), q(96, 66, 96, D), q(98, 60, 88, D), q(112, 60, 88, D), q(114, 80, 116, BR), q(128, 86, 122, BR), q(130, 80, 116, D), q(136, 80, 116, D), q(138, 86, 122, BR), q(146, 86, 122, BR), q(148, 82, 118, B), q(178, 80, 116, B), q(188, 68, 100, D), q(189, 62, 94, D), q(192, 62, 94, BR), q(202, 58, 88, BR), q(206, 48, 78, D), q(202, 44, 72, GL), q(202, 30, 50, GL), q(212, 26, 44, BR), q(224, 18, 34, BR), q(226, 12, 26, BR)], B, 28, 'z'))
    h(plate([(H-88, -90, 8), (H-88, 84, 8), (H+88, 84, 8), (H+88, -60, 20), (H+50, -100, 10), (H-60, -100, 10)], 50, 78, B, 4, 10, BR, gw=1.8)); h(line(plate([(H-74, 40, 3), (H-74, 72, 4), (H+74, 72, 4), (H+74, 40, 3), (H+40, 56, 10), (H-40, 56, 10)], 60, 80.4, A, 1.4)))
    for s in (1, -1):
        t = lathe([(33, -4), (33, 3), (30, 6), (25, 6), (23, 3), (23, -4)], BR, ax='x', seg=24); g = lathe([(23.5, 0), (18, 2), (9, 3), (0, 3)], GL, ax='x', seg=20); c = [nx.move(nx.box((3*S, 48*S, 3*S), (4.5*S, 0, 0), D), rot=(r, 0, 0)) for r in (0, 45, 90, 135)]+[lathe([(7, 2), (7, 7), (4, 9), (0, 9)], BR, ax='x', seg=10)]
        for o in [t, g]+c: nx.move(o, (s*78*S, H*S, -14*S), scale=(s, 1, 1))
        h(t, *c, line(g))
    for y, z in ((-76, 24), (76, 24), (-74, -70), (66, -66)): h(screw((78, H+y, z), 5, BR, h=2))
    for i in range(5): h(slab([(H-40+i*18, 86), (H-34+i*18, 86), (H-34+i*18, 97, 1), (H-40+i*18, 97, 1)], rim(72, 1), D))
    for s in (1, -1): h(*[slab([(H-86+i*24, 146), (H-78+i*24, 146), (H-78+i*24, 178, 2), (H-86+i*24, 178, 2)], rim(3, 1), BR, at=s*81) for i in range(8)])
    # three rocket bells with vanes
    for i, (y, r) in enumerate(((-54, 26), (0, 32), (54, 26))):
        h(lathe([(r*.6, -112), (r*.62, -124), (r*.8, -128), (r*.8, -134), (r*.66, -138), (r*.8, -156), (r, -186), (r*1.02, -192), (r*.94, -192), (r*.72, -160), (r*.5, -146), (0, -144)], D, (0, H+y, 0), 'z', 20, mats=[None, BR, BR, None, None, 'copper', BR, BR, 'gun_hot', 'gun_hot', 'gun_hot'])); b.sock(f'thrust_{i+1}', (0, H+y, -192), 'head', (180, 0, 0))
    for s in (1, -1): h(slab([(H+s*78, 78, 6), (H+s*104, 66, 6), (H+s*146, -110, 14), (H+s*150, -196, 3), (H+s*104, -128, 14), (H+s*70, -90, 6)], [(0, 3), (2, 8), (4, 10), (8, 10), (8.3, 9.2), (9.6, 9.2), (9.9, 10)], B), line(slab([(H+s*100, 40, 2), (H+s*136, -108, 6), (H+s*140, -152, 1), (H+s*128, -108, 6), (H+s*92, 34, 2)], [(0, 10), (.6, 11)], A)))
    b.sock('muzzle', (0, H, 226), 'head'); b.sock('hand_l', (0, 300, 0)); b.sock('trail_a', (0, H-90, 150), 'head'); b.sock('trail_b', (0, H+100, 150), 'head')
    return b.done(ao=.2), dict(c=(0, .33, 0), d=2.9, yaw=58)

def bulwark():
    """Shield: front faces +Y, held at the origin, plate 75 mm in front. Ring node spins about Y."""
    b = Build('bulwark', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o)
    hexa = lambda R, r=40, rot=0: [(R*math.cos(math.radians(60*i+rot)), R*math.sin(math.radians(60*i+rot)), r) for i in range(6)]
    def tier(R, r, y0, y1, m, c=3, prof=None): return slab(hexa(R, r), prof or rim((y1-y0)/2, c), m, 'y', at=(y0+y1)/2, seg=5)
    a(tier(408, 46, 62, 76, D, 4), tier(250, 80, 74, 88, D, 3), slab(hexa(421, 50), [(0, 4), (2, 6), (9, 6), (11, 4)], BR, 'y', at=70, seg=5))
    P = []
    for i in range(6):
        o = []; w = [(-128, 222, 12), (128, 222, 12), (204, 354, 26), (186, 374, 16), (-186, 374, 16), (-204, 354, 26)]
        q = slab(w, [(0, 3), (2, 8), (6, 11), (15, 11), (15.5, 9.8), (18, 9.8), (18.5, 11)], B, 'y', seg=2)
        k = [q, line(slab([(-104, 262, 4), (104, 262, 4), (112, 276, 4), (-112, 276, 4)], [(0, 11), (1, 12.6)], A, 'y')), line(slab([(-70, 318, 3), (70, 318, 3), (62, 330, 3), (-62, 330, 3)], [(0, 11.4)], GL, 'y')), slab([(-80, 312, 5), (80, 312, 5), (70, 336, 5), (-70, 336, 5)], [(0, 9), (1, 11.6), (3.5, 11.6), (4, 10.6)], BR, 'y', seg=2)]
        k += [lathe([(6, 8), (5.4, 13), (3, 13), (2.6, 11.4), (0, 11.4)], BR, (x, 0, z), 'y', 6) for x, z in ((-122, 240), (122, 240), (-178, 352), (178, 352))]
        for v in k: v.data.transform(nx.euler((0, 60*i, 0)) @ Matrix.Translation((0, 84*S, 268*S)) @ nx.euler((0, 0, 0)) @ nx.euler((-7, 0, 0)) @ Matrix.Translation((0, 0, -296*S)))
        a(*k)
    # central boss: stepped deco sunburst and core
    a(tier(196, 50, 86, 100, B, 4, [(0, 1), (2, 5), (6, 7), (14, 7), (14.5, 6), (17, 6), (17.5, 7)]))
    for i in range(24): a(nx.move(nx.move(slab([(-4, 100, 1), (4, 100, 1), (6, 166, 2), (-6, 166, 2)], [(0, 4), (1, 6)], BR if i % 2 else D, 'y'), (0, 101*S, 0)), rot=(0, i*15, 0)))
    a(lathe([(98, 98), (98, 112), (94, 117), (84, 118), (80, 114), (80, 104)], BR, seg=36)); b.node('core', (0, 104, 0)); b.add('core', line(lathe([(81, 108), (60, 117), (30, 122), (0, 123)], GL, seg=32)))
    for i in range(6): a(nx.move(frame([(106, 84, 0), (124, 60, 14), (130, 0, 0)], 9, 6, B, c=1.6), rot=(0, i*60, 0)))
    a(lathe([(24, 122), (24, 131), (19, 135), (8, 135), (8, 132), (0, 132)], BR, seg=20))
    # spinning rim
    b.node('ring', (0, 72, 0)); r = lambda *o: b.add('ring', *o)
    r(lathe([(410, 58), (432, 56), (446, 64), (450, 72), (446, 80), (432, 88), (410, 86), (406, 72), (410, 58)], B, seg=48, mats=[D, BR, GL, GL, BR, D, D, D])); nx.mask(b.p['ring'][-1], 1)
    for i in range(12):
        q = slab([(-26, 414, 3), (26, 414, 3), (22, 442, 6), (-22, 442, 6)], [(0, 14), (2, 18), (4, 19)], B if i % 2 else A, 'y', at=72); r(nx.move(q, rot=(0, i*30, 0)))
        if i % 2: r(nx.move(lathe([(6, 88), (5, 93), (0, 93)], BR, (0, 0, 428), seg=8), rot=(0, i*30, 0)))
    # back: grip, forearm cradle
    a(frame([(66, -58, 0), (0, -58, 22), (0, 58, 22), (66, 58, 0)], 20, 16, D, c=3, seg=5), rod(15, -44, 44, G, ax='z', seg=14)); a(*[torus(15, 2.4, BR, (0, 0, z), 'z', 16, 6) for z in (-46, 46)])
    a(tube(40, 48, 100, 150, 'leather', (0, 4, 0), 'z', 24, inner='leather_dark'), tube(41, 50, 118, 126, BR, (0, 4, 0), 'z', 24), slab([(-46, 90, 6), (46, 90, 6), (46, 166, 6), (-46, 166, 6)], rim(8, 2), D, 'y', at=58))
    for i in range(6): a(nx.move(slab([(-10, 120), (10, 120), (6, 396), (-6, 396)], rim(8, 2), D, 'y', at=58), rot=(0, i*60+30, 0)))
    b.sock('muzzle', (0, 136, 0)); b.sock('hand_l', (0, 4, 125))
    return b.done(ao=.2), dict(c=(0, .07, 0), d=2.5, yaw=38, pitch=16, y0=0)

def grenade():
    b = Build('grenade', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o)
    a(lathe([(0, -48), (17, -48), (20, -46), (20, -42), (18, -41), (24, -38), (31, -30), (36, -18), (37.6, -9.6), (36.6, -8.4), (31, -8.4), (31, 8.4), (36.6, 8.4), (37.6, 9.6), (36, 18), (31, 30), (24, 38), (19, 41), (22, 42), (22, 49), (20, 51), (14, 51), (14, 60), (11, 62), (0, 62)], B, ax='z', seg=28, mats=[BR]*4+[None]*5+[D]*3+[None]*5+[BR]*4+[D]*4))
    b.node('core', (0, 0, 0)); b.add('core', line(lathe([(31, -5.6), (33.6, -3.4), (33.6, 3.4), (31, 5.6)], GL, ax='z', seg=28)))
    for i in range(6): a(nx.move(frame([(0+37.4*math.cos(q), 38*math.sin(q), 1) for q in np.linspace(-1.05, 1.05, 11)], 6, 4.4, BR if i % 2 else D, c=.8), rot=(0, 0, i*60)))
    a(line(slab([(-6, 50, 2), (-6, 62, 4), (22, 60, 6), (43, 26, 8), (45, -16, 1), (41, -16, 1), (39, 22, 8), (20, 52, 6)], rim(5, 1), A)), torus(12, 1.5, M, (0, -26, 58), 'x', 18, 6), rod(2.4, -18, 10, M, (0, 0, 54), seg=8))
    b.sock('muzzle', (0, 0, 0)); return b.done(ao=.05), dict(c=(0, 0, .008), d=.52, pitch=24)

def missile():
    b = Build('missile', 'weapons'); b.node('body'); a = lambda *o: b.add('body', *o)
    a(lathe([(0, 330), (10, 324), (24, 296), (36, 256), (41, 222), (41, 214), (38.5, 213), (38.5, 209), (41, 208), (43, 160), (43, 40), (40.6, 39), (40.6, 33), (43, 32), (44, -60), (43, -150), (46, -152), (46, -172), (42, -176), (36, -196), (30, -200), (27, -208), (36, -244), (38, -250), (34, -250), (24, -214), (0, -208)], B, seg=24, mats=[A, A, A, A, BR, D, D, D, None, None, D, D, D, None, None, BR, BR, BR, D, D, D, 'copper', BR, D, 'gun_hot', 'gun_hot'])); nx.mask(b.p['body'][-1], 0)
    a(line(lathe([(39.4, 12), (45, 14), (45, 26), (39.4, 28)], GL, seg=24, at=(0, 60, 0))), *[torus(43.4, 1.6, BR, (0, y, 0), 'y', 24, 6) for y in (130, 142, 154)])
    for i in range(4):
        f = slab([(-60, 40, 3), (-96, 104, 14), (-170, 118, 8), (-190, 112, 3), (-166, 40, 3)], [(0, .8), (3, 3), (9, 3.6), (9.3, 3), (11, 3), (11.3, 3.6)], B); g = line(slab([(-108, 100, 3), (-164, 112, 5), (-178, 106, 2), (-120, 92, 4)], [(0, 4.2)], A)); c = slab([(196, 34, 3), (170, 72, 8), (148, 76, 3), (150, 36, 3)], [(0, .8), (2, 2.6), (5, 3)], BR)
        a(*[nx.move(q, rot=(0, i*90+45, 0)) for q in (f, g, c)]); a(nx.move(plate([(-40, -9, 3), (100, -7, 3), (100, 7, 3), (-40, 9, 3)], 36, 44.6, D, 1), rot=(0, i*90, 0)) if i < 2 else screw((44, -120, 0), 3, BR))
    b.sock('exhaust', (0, -250, 0), rot=(180, 0, 0)); b.sock('muzzle', (0, 330, 0)); return b.done(), dict(c=(0, .03, 0), d=1.35)

def drone_turret():
    """Deployable sentry, origin on the ground, 0.95 m tall."""
    b = Build('drone_turret', 'weapons'); b.node('base'); a = lambda *o: b.add('base', *o)
    a(loft([(150, 40, 40, 0, 2.4, D), (156, 74, 74, 0, 2.6), (200, 92, 92, 0, 2.8), (240, 88, 88, 0, 2.8, D), (243, 80, 80, 0, 2.6, D), (250, 80, 80, 0, 2.6, BR), (262, 84, 84, 0, 2.4, BR), (266, 60, 60, 0, 2.2, D), (330, 40, 40, 0, 2.2, D), (400, 36, 36, 0, 2.2, D), (404, 52, 52, 0, 2.1, BR), (418, 52, 52, 0, 2.1, BR), (420, 30, 30, 0, 2, D)], B, 28, 'z'))
    a(line(lathe([(92.6, 208), (94, 212), (94, 220), (92.6, 224)], GL, ax='z', seg=28)), *[torus(41-i*1.2, 3, BR, (0, 0, 340+i*14), 'z', 20, 6) for i in range(4)])
    for i in range(3):
        q = [slab([(70, 186, 10), (110, 236, 16), (250, 150, 30), (330, 30, 8), (300, 20, 8), (226, 104, 30), (110, 160, 14)], [(0, 14), (3, 21), (6, 24), (13, 24), (13.4, 22.6), (16, 22.6), (16.4, 24)], B), slab([(90, 170, 10), (230, 90, 30), (306, 16, 6), (290, 10, 6), (210, 66, 20), (100, 140, 10)], rim(13, 3), D),
             slab([(280, 0, 5), (370, 0, 8), (360, 22, 10), (318, 44, 10), (284, 30, 8)], rim(38, 6, 8, BR), D), rod(11, -30, 30, BR, (0, 112, 196), 'x', 14), rod(9, -30, 30, BR, (0, 312, 34), 'x', 12), line(slab([(130, 210, 3), (236, 146, 20), (290, 66, 3), (276, 66, 3), (228, 134, 20), (128, 198, 3)], [(0, 24), (1, 25.6)], A))]
        a(*[nx.move(o, rot=(0, 0, i*120+60)) for o in q])
    b.node('head', (0, 0, 420), 'base'); h = lambda *o: b.add('head', *o); Z = 540
    h(slab([(-60, 424, 10), (60, 424, 10), (70, 500, 10), (-70, 500, 10)], rim(30, 5), D)); h(loft([(-190, 40, 34, Z, 2.4, BR), (-184, 52, 46, Z, 2.6, BR), (-176, 52, 46, Z, 2.6, D), (-172, 60, 54, Z, 2.7), (-90, 84, 72, Z+4, 2.8), (10, 88, 76, Z+4, 2.8), (90, 78, 66, Z, 2.8), (126, 62, 52, Z, 2.7, D), (128, 56, 46, Z, 2.6, D)], B, 28))
    h(slab([(-120, Z+52, 8), (100, Z+44, 20), (120, Z+56, 4), (20, Z+100, 40), (-150, Z+142, 6), (-164, Z+136, 6)], [(0, 3), (3, 8), (6, 10)], A), *[slab([(-120+i*22, Z+70), (-112+i*22, Z+70), (-120+i*22, Z+134-i*11, 2), (-128+i*22, Z+134-i*11, 2)], rim(14, 1), BR) for i in range(4)]); line(b.p['head'][-5])
    # single big eye
    h(lathe([(46, 118), (46, 142), (42, 148), (34, 148), (31, 140), (31, 126)], BR, (0, 0, Z+6), seg=28)); h(line(lathe([(31.5, 136), (22, 141), (10, 143), (0, 143)], GL, (0, 0, Z+6), seg=24)), lathe([(10, 141), (10, 146), (0, 147)], D, (0, 0, Z+6), seg=14))
    for y, z in ((-60, Z+40), (-60, Z-34), (50, Z+36), (50, Z-30)): h(screw((78, y, z), 5, BR, h=6))
    h(rod(24, -116, 116, D, (0, -10, Z-10), 'x', 20, 3), *[lathe([(30, 100), (30, 112), (24, 118), (10, 118), (8, 114), (0, 114)], BR, (0, -10, Z-10), 'x', 18), nx.copy(lathe([(30, 100), (30, 112), (24, 118), (10, 118), (8, 114), (0, 114)], BR, (0, -10, Z-10), 'x', 18), scale=(-1, 1, 1))])
    b.node('barrel', (0, -10, Z-10), 'head')
    for s in (1, -1):
        c = lambda *o: b.add('barrel', *o); X = s*132; c(loft([(-90, 14, 20, Z-10, 2.6, BR), (-84, 22, 30, Z-10, 2.8), (70, 24, 32, Z-10, 2.8, D), (72, 19, 27, Z-10, 2.6, D), (80, 19, 27, Z-10, 2.6, BR), (90, 21, 29, Z-10, 2.4, BR), (92, 14, 16, Z-10, 2.2, D)], B, 20)); nx.move(b.p['barrel'][-1], (X*S, 0, 0))
        c(tube(7, 12, 88, 260, M, (X, 0, Z-10), seg=14, c=1.4, inner='rubber'), tube(7, 16, 236, 268, D, (X, 0, Z-10), seg=14, c=2, inner='rubber'), torus(15.4, 2.4, BR, (X, 236, Z-10), 'y', 14, 6), *[line(torus(12.6, 1.8, GL, (X, 120+i*22, Z-10), 'y', 14, 6)) for i in range(4)]); c(line(slab([(-60, Z-16, 2), (50, Z-16, 2), (50, Z-6, 2), (-60, Z-6, 2)], [(0, 24), (1, 25.4)], A, at=X)))
    b.sock('muzzle', (132, 268, Z-10), 'barrel'); b.sock('muzzle_l', (-132, 268, Z-10), 'barrel')
    return b.done(ao=.3), dict(c=(0, 0, .36), d=2.9, yaw=28, pitch=12, front=True)

ALL = {f.__name__: f for f in (lark, tideblade, vesper, sirocco, gravel, longshore, helix, arclight, triad, twinfangs, gavel, bulwark, grenade, missile, drone_turret)}; ALL['lark_evo'] = lambda: lark(True)

def show(name, v, b):
    c, d = v['c'], v['d']; w = 900; yaw, pitch = v.get('yaw', 52), v.get('pitch', 20); kw = dict(hide=v.get('hide', ()), target=c, ground=False, lens=60, sun=(-25, 48))
    if 'poses' in v:
        ims = []
        for k, P in v['poses'].items(): pose(b, {n: ((0, 0, 0), (0, 0, 0)) for n in v['poses']['cannon']}); pose(b, P); ims.append(sheet(f'{name}_{k}', [dict(yaw=90, pitch=4, dist=d*.86, size=(450, 330)), dict(yaw=48, pitch=22, dist=d*.74, size=(450, 330))], cols=2, **kw))
        from PIL import Image
        I = [Image.open(f) for f in ims]; o = Image.new('RGB', (900, 330*len(I))); [o.paste(i, (0, 330*k)) for k, i in enumerate(I)]; o.save(ims[0].replace(f'_{list(v["poses"])[0]}', '')); [os.remove(f) for f in ims]; return
    first = dict(yaw=205 if v.get('front') else 90, pitch=8 if v.get('front') else 4, dist=d, size=(w, 400))
    if name == 'bulwark': first = dict(yaw=215, pitch=14, dist=d*1.75, size=(w, 400))
    sheet(name, [first, dict(yaw=yaw, pitch=pitch, dist=d*.86, size=(w, 560))], **kw)

if __name__ == '__main__':
    pic = '--nop' not in sys.argv; N = [q for q in sys.argv[1:] if not q.startswith('-')] or list(ALL)
    for n in N:
        nx.reset(); b, v = ALL[n]()
        if pic: show(n, v, b)
