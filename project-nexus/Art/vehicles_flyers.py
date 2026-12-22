"""Air traffic (pod, cargo barge, liner) and the hoverboard."""
import nx, sys
import vehicles_lib as V
from vehicles_lib import *
from vehicles_kestrel import add_lod, show
from vehicles_traffic import lamp, HOUSE, far
B, T, G, W, C, D = 'brass', 'car_trim', 'car_glass', 'armor_primary', 'armor_secondary', 'steel_dark'

def ring_lift(R, h, mat=W, n=28, blades=7, glow='gun_glow', stator=3, trim=B):
    """Ducted fan with vertical axis: (duct, spinning fan), both centred on the origin."""
    t = R*.16; o = [nx.lathe([(R-t*.7, -h*.42), (R-t*.2, -h*.5), (R+t*.45, -h*.30), (R+t*.62, h*.10), (R+t*.35, h*.42), (R-t*.15, h*.5), (R-t*.62, h*.36), (R-t*.75, 0), (R-t*.7, -h*.42)], n, mat, smooth_angle=50), nx.mask(nx.lathe([(R+t*.56, -h*.02), (R+t*.76, h*.02), (R+t*.76, h*.12), (R+t*.55, h*.17)], n, trim), 1), nx.lathe([(R-t*.72, -h*.40), (R-t*.45, -h*.52), (R-t*.15, -h*.52), (R, -h*.45)], n, glow)]
    s = nx.sweep([(0, 0, -h*.12), (R-t*.7, 0, -h*.12)], [(-R*.035, -h*.12), (R*.035, -h*.12), (R*.02, h*.12), (-R*.02, h*.12)], D); o.append(ring(s, stator, 'z', start=30)); o.append(nx.lathe([(0, -h*.42), (R*.10, -h*.36), (R*.17, -h*.1), (R*.17, h*.05), (0, h*.05)], 16, mat, smooth_angle=50))
    b = nx.sweep([(R*.10, 0, h*.22), (R*.45, 0, h*.22), (R-t*.86, 0, h*.22)], [(-R*.17, -h*.08), (0, h*.02), (R*.17, h*.12), (0, -h*.005)], 'car_trim', up=(0, 0, 1), scale=[.7, 1, .8]); f = nx.join([ring(b, blades, 'z'), nx.lathe([(0, h*.44), (R*.09, h*.40), (R*.17, h*.28), (R*.15, h*.07), (0, h*.07)], 16, trim, smooth_angle=50)], 'fan')
    return nx.join(o, 'duct'), f

def feather_fin(n, L, w, spread, th, mats=(W, C), rib=B, base=0):
    """Fan of overlapping blades in the YZ plane, root at the origin, pointing up and back."""
    o = []
    for i in range(n):
        a = math.radians(base+spread*i/(n-1)); l = L*(1-.13*i); p = curve([(0, 0), (w*.55, l*.35), (w*.42, l*.80), (0, l), (-w*.34, l*.72), (-w*.42, l*.30)], 4, closed=True)
        q = nx.extrude([(y, z) for y, z in p], th*(1-.12*i), mats[i % 2], th*.25, 'x', (0, 0, 0), seg=1); r = nx.mask(nx.sweep([(0, 0, l*.05), (0, 0, l*.5), (0, 0, l*.93)], ell(th*.75, w*.035, 6), rib, up=(0, 1, 0), scale=[1.2, 1, .4]), 1); q = nx.join([q, r], 'b'); turn(q, (a*57.2958, 0, 0)); o.append(shift(q, 0, 0, 0))
    return nx.join(o, 'fin')

def flyer_pod(m):
    HOUSE[0] = 'car_paint_b'
    S = Skin.blob([(-1.50, .28, .26, 2.2, 0, 1.22), (-1.05, .62, .52, 2.3, 0, 1.16), (-.35, .88, .74, 2.3, 0, 1.10), (.45, .90, .76, 2.3, 0, 1.06), (1.05, .74, .60, 2.2, 0, 1.00), (1.40, .52, .42, 2.1, 0, .95)], 'y', 34, 4, round=(.14, .26))
    can = rpoly([(1.75, 1.02), (1.25, 1.06), (.35, 1.10), (-.35, 1.18), (-.30, 1.52), (.20, 2.2), (1.75, 2.2)], [.02, .1, .1, .12, .3, .1, 0], 4)
    o = [S.solid(mat='car_paint_b')]; sol = dup(o[0]); door = rpoly([(.42, 1.04), (.40, .56), (-.42, .50), (-.50, 1.12)], .10, 3)
    for s in (1, -1): groove(o[0], sol, door, '+x' if s > 0 else '-x', .010, .015, True, T)
    recess(o[0], sol, rpoly([(-.32, .98), (.32, .98), (.24, .80), (-.24, .80)], .05, 3), '+y', .06); normals_from(o[0], S.base); bpy.data.objects.remove(sol)
    o.append(patch(S, prism(can, 'x', -3, 3, '_cut'), G, .004, .01)); o.append(nx.join([patch(S, strip(can, 'x', .035, *span('+x' if s > 0 else '-x', 0), '_cut', True), B, .012, .02, 1) for s in (1, -1)], 'rim'))
    o.append(patch(S, csg(strip([(0, 2.2), (0, -.05)], 'z', .035, 1.0, 4), prism([(-1, 1.02), (1, 1.02), (1, 3), (-1, 3)], 'y', -3, 3, '_cut'), 'INTERSECT'), B, .010, .02, 1)); o.append(patch(S, strip([(0, -.35), (0, -2)], 'z', [.16, .05], 1.2, 4), 'car_paint_c', .006, .01))
    for s in (1, -1):
        x_ = '+x' if s > 0 else '-x'; o.append(inlay(S, curve([(1.35, .92), (.6, .96), (-.3, 1.02), (-1.45, 1.22)], 4), x_, .022, B, .006, .012, near=.05)); o.append(patch(S, prism([(1.9, .72), (-1.9, .80), (-1.9, .2), (1.9, .2)], 'x', *span(x_, .02), '_cut'), 'car_paint_c', .003, .008))
        l = lamp(.085, (0, 0, 0)); turn(l, (0, 0, -s*16)); p = S.front(s*.40, .96)[0]; o.append(shift(l, s*.40, p.y, .96))
        o.append(nx.sweep([(s*.70, -.15, 1.10), (s*1.0, -.15, 1.16), (s*1.12, -.15, 1.18)], [(-.20, -.02), (-.05, -.07), (.16, -.03), (.20, .02), (.05, .07), (-.16, .04)], 'car_paint_b', scale=[1.3, 1, .9]))
        d, f = ring_lift(.46, .36, 'car_paint_c'); at = (s*1.52, -.15, 1.18); [turn(q, (0, s*6, 0)) for q in (d, f)]; shift(d, *at); shift(f, *at); o.append(d); add = f; m_f = ('fan_l' if s < 0 else 'fan_r', f, at, (0, s*6, 0)); FN.append(m_f)
        o.append(nx.pipe(curve([(s*.62, .95, .14), (s*.66, .70, .055), (s*.66, 0, .045), (s*.66, -.75, .055), (s*.62, -.95, .10)], 4), .035, B, 8))
        for y in (.45, -.50): o.append(nx.sweep([(s*.45, y, .62), (s*.60, y*1.15, .30), (s*.66, y*1.25, .06)], ell(.025, .055, 8), D, up=(0, 1, 0)))
        p = S.rear(s*.22, 1.20)[0]; o.append(shift(turn(lamp(.06, (0, 0, 0), glow='taillight'), (0, 0, 180-s*8)), p.x, p.y, p.z)); p = S.side(-.36, .90, s)[0]; o.append(nx.box((.03, .16, .03), p, B, .008, 1))
        f2 = feather_fin(3, .72, .30, 40, .035, ('car_paint_b', 'car_paint_c'), base=22); turn(f2, (0, s*24, 0)); o.append(shift(f2, s*.22, -1.10, 1.45))
    for i in range(-3, 4): p = S.front(i*.07, .89)[0]; o.append(nx.box((.014, .05, .15), p+Vector((0, -.03, 0)), B, .003, 1))
    j = nx.join([nx.lathe([(.18, -.10), (.22, 0), (.25, .22), (.21, .24), (.17, .05), (0, .04)], 24, B, 'y', smooth_angle=40), nx.lathe([(.07, .05), (.10, .10), (.15, .10), (.17, .06)], 20, 'gun_glow', 'y')], 'jet'); turn(j, (0, 0, 180)); o.append(shift(j, 0, -1.58, 1.20)); o.append(nx.lathe([(.30, .40), (.36, .33), (.46, .33), (.50, .40)], 28, 'gun_glow', at=(0, .1, 0)))
    o.append(nx.lathe([(.26, .42), (.28, .31), (.52, .31), (.56, .42)], 28, T, at=(0, .1, 0)))
    return o, dict(seat=(0, .25, .85), exit_l=(-1.7, .9, 0), exhaust_l=(0, -1.8, 1.2), light_l=(-.4, 1.5, .96), light_r=(.4, 1.5, .96)), (0, 0, 1.1), (1.9, 3.2, 1.6), .18

FN = []
def flyer_barge(m):
    HOUSE[0] = 'patina'
    ys = [-6.6, -6.0, -4, 0, 3.6, 5.4, 6.4]; H = [(1.7, .95, 1.75), (2.1, .55, 1.72), (2.35, .35, 1.70), (2.4, .30, 1.70), (2.3, .38, 1.76), (1.75, .75, 1.92), (.95, 1.25, 2.10)]
    lines = [([0]*7, [h[1] for h in H]), ([h[0]*.55 for h in H], [h[1]+.02 for h in H], .3), ([h[0]*.93 for h in H], [h[1]+.45*(h[2]-h[1]) for h in H], .2), ([h[0] for h in H], [h[2]-.18 for h in H], .6), ([h[0]*.98 for h in H], [h[2] for h in H], .95), ([0]*7, [h[2] for h in H])]
    S = Skin(ys, lines, np.linspace(-6.6, 6.4, 34), per=[2, 3, 3, 1, 2], tail=[(.96, .08), (.8, .16), (.4, .2)], nose=[(.92, .16), (.7, .34), (.35, .46)], smooth=.3)
    deck = [S.top(x, y) for x, y in ()]; o = [S.solid(mat='patina')]; sol = dup(o[0]); dk = rpoly([(-1.95, -3.2), (-2.0, 3.2), (-1.55, 4.8), (1.55, 4.8), (2.0, 3.2), (1.95, -3.2)], .25, 3); recess(o[0], sol, dk, '+z', .22, 'wood')
    for s in (1, -1):
        for y in (-4.2, -1.4, 1.4, 4.2): groove(o[0], sol, [(y, .1), (y, 1.60)], '+x' if s > 0 else '-x', .02, .03, False, T)
    normals_from(o[0], S.base); bpy.data.objects.remove(sol)
    for s in (1, -1):
        x_ = '+x' if s > 0 else '-x'; o += [inlay(S, [(-6.5, 1.50), (0, 1.47), (4.5, 1.55), (6.3, 1.72)], x_, .06, B, .012, .02), inlay(S, curve([(-6.4, 1.25), (-3, .95), (2, .92), (5.8, 1.35)], 4), x_, .10, 'armor_primary', .010, .02, mask=0), inlay(S, curve([(-6.4, 1.13), (-3, .83), (2, .80), (5.8, 1.23)], 4), x_, .035, B, .012, .02)]
        rail = [(s*2.12, y, 1.70) for y in np.linspace(-3.1, 3.2, 8)]+[(s*1.72, 4.75, 1.80)]; o.append(nx.pipe([(x, y, z+.72) for x, y, z in rail], .030, B, 6)); o.append(nx.pipe([(x, y, z+.38) for x, y, z in rail], .018, B, 5)); o += [nx.pipe([(x, y, z-.05), (x, y, z+.74)], .026, B, 6) for x, y, z in rail]
        for y, k in ((3.6, 'f'), (-3.9, 'r')):
            d, f = ring_lift(1.12, .72, 'armor_primary', 32, 9); at = (s*3.75, y, 1.35); shift(d, *at); shift(f, *at); o.append(d); FN.append((f'fan_{k}'+('l' if s < 0 else 'r'), f, at, (0, 0, 0)))
            for dy in (-.35, .35): o.append(nx.sweep([(s*1.95, y+dy*1.4, 1.20), (s*2.62, y+dy, 1.34)], ell(.10, .13, 8), D)); o.append(nx.mask(nx.lathe([(.145, -.05), (.165, -.03), (.165, .03), (.145, .05)], 10, B, 'x', (s*2.40, y+dy*1.12, 1.29)), 1))
        o.append(shift(turn(lamp(.16, (0, 0, 0)), (0, 0, -s*14)), s*.55, 6.72, 1.62)); o.append(nx.cyl(.10, .05, 14, 'taillight', 'y', (s*1.3, -6.78, 1.45), bev=.015)); o.append(nx.lathe([(.13, -.03), (.13, .04), (.10, .04), (.10, -.03)], 14, B, 'y', (s*1.3, -6.80, 1.45)))
        o.append(nx.pipe(curve([(s*.7, 4.6, .52), (s*.75, 3.0, .14), (s*.75, 0, .08), (s*.75, -3.0, .14), (s*.7, -4.6, .48)], 3), .07, D, 8))
        n = nx.join([nx.lathe([(.22, -.75), (.30, -.70), (.36, -.1), (.30, .55), (.16, .80), (0, .84)], 20, 'armor_secondary', 'y', smooth_angle=50), nx.mask(nx.lathe([(.35, -.15), (.375, -.12), (.375, -.04), (.35, -.01)], 20, B, 'y'), 1), nx.lathe([(.20, -.76), (.08, -.60), (0, -.58)], 20, 'gun_glow', 'y')], 'jet'); o.append(shift(n, s*1.15, -6.3, 2.05)); o.append(nx.box((.12, .6, .3), (s*1.15, -6.2, 1.80), D, .03, 1))
    # wheelhouse
    Cb = Skin.blob([(1.58, 1.25, .85, 4, 0, -4.75), (2.6, 1.22, .86, 4, 0, -4.72), (3.25, 1.10, .74, 4, 0, -4.70), (3.5, .95, .60, 3.6, 0, -4.70)], 'z', 32, 3, round=(0, .14)); o.append(ceramic(Cb, 'armor_primary', grooves=[([(-9, 2.42), (9, 2.42)], '+y'), ([(-9, 2.42), (9, 2.42)], '-y')], w=.02))
    for side, ws in (('+y', [(-.98, -.36), (-.30, .30), (.36, .98)]), ('-y', [(-.80, -.1), (.1, .80)]), ('+x', [(-5.35, -4.82), (-4.70, -4.15)]), ('-x', [(-5.35, -4.82), (-4.70, -4.15)])):
        for a, b in ws: p = rpoly([(a, 2.55), (b, 2.55), (b, 3.12), (a, 3.12)], .10, 3); o.append(panel(Cb, p, side, G, .006, .01, near=.2 if 'y' not in side else 0)) if 'x' in side else o.append(patch(Cb, prism(p, 'y', *((-4.7, 9) if side == '+y' else (-9, -4.7)), '_cut'), G, .006, .01)); o.append(patch(Cb, strip(grow(p, .015), 'y' if 'y' in side else 'x', .035, *((-4.7, 9) if side == '+y' else (-9, -4.7) if side == '-y' else span(side, .2)), '_cut', True), B, .015, .02, 1))
    o += [nx.bevel(nx.box((2.5, 1.9, .10), (0, -4.68, 3.60), 'armor_secondary', 0, taper=(.8, .8)), .03, 1), nx.pipe([(.6, -5.0, 3.6), (.6, -5.0, 5.0)], .025, B, 6), nx.lathe([(0, -.05), (.05, 0), (0, .05)], 8, 'sign_coral', at=(.6, -5.0, 5.03)), nx.cyl(.12, .18, 14, 'headlight', 'y', (0, -3.95, 3.72), bev=.02), nx.lathe([(.12, -.12), (.15, -.1), (.15, .1), (.12, .12)], 14, B, 'y', (0, -3.95, 3.72))]
    # cargo
    def crate(x, y, z, sx, sy, sz, mt): return [nx.bevel(nx.box((sx, sy, sz), (x, y, z+sz/2), mt, 0), .03, 1)]+[nx.box((sx+.04, .09, sz+.04), (x, y+q*sy, z+sz/2), B if mt != 'wood' else D, 0) for q in (-.36, .36)]+[nx.box((.09, sy*.8, .03), (x+q*sx, y, z+sz+.005), D, 0) for q in (-.35, .35)]
    zd = 1.50; o += crate(-.95, 2.6, zd, 1.6, 2.4, 1.35, 'armor_secondary')+crate(.95, 2.75, zd, 1.6, 2.1, 1.1, 'ceramic_teal')+crate(-.95, -.1, zd, 1.6, 2.3, 1.1, 'wood')+crate(-1.0, .2, zd+1.12, 1.3, 1.4, .8, 'wood_light')+crate(1.0, 2.7, zd+1.12, 1.2, 1.5, .75, 'wood')
    for y in (.75, -.15, -1.05): o += [nx.lathe([(0, -.72), (.34, -.70), (.38, -.60), (.38, .60), (.34, .70), (0, .72)], 18, 'copper', 'x', (.98, y, zd+.40), smooth_angle=40), nx.lathe([(.38, -.32), (.40, -.31), (.40, -.24), (.38, -.23)], 18, B, 'x', (.98, y, zd+.40)), nx.lathe([(.38, .23), (.40, .24), (.40, .31), (.38, .32)], 18, B, 'x', (.98, y, zd+.40))]
    for x, y in ((-1.4, -2.0), (-.75, -2.1), (-1.1, -2.7)): o.append(nx.lathe([(.0, 0), (.24, 0), (.30, .2), (.30, .5), (.24, .72), (0, .72)], 14, 'wood', at=(x, y, zd), smooth_angle=40)); o += [nx.lathe([(.285, z), (.315, z+.02), (.315, z+.07), (.285, z+.09)], 14, B, at=(x, y, zd)) for z in (.15, .48)]
    o.append(nx.mask(nx.pipe([(0, 6.5, 2.10), (0, 5.6, 2.02), (0, 4.9, 1.93)], .04, B, 6), 1)); f = feather_fin(4, 1.5, .55, 50, .07, ('armor_primary', 'patina'), base=18); o.append(shift(f, 0, -6.2, 1.9))
    return o, dict(cam=(0, -4.7, 3.9), exhaust_l=(-1.15, -7.1, 2.05), exhaust_r=(1.15, -7.1, 2.05), light_l=(-.55, 6.8, 1.6), light_r=(.55, 6.8, 1.6), deck=(0, 1, 2.0)), (0, 0, 1.6), (4.6, 13.2, 2.6), .2

def skyship(m):
    V.FAR = 90; zc = 15.0
    S = Skin.blob([(-27, .9, .9, 2, 0, zc+.8), (-21, 3.1, 3.0, 2, 0, zc+.4), (-11, 5.7, 5.4, 2, 0, zc), (1, 6.7, 6.3, 2, 0, zc), (12, 6.2, 5.9, 2, 0, zc), (21, 4.3, 4.1, 2, 0, zc), (26, 2.3, 2.2, 2, 0, zc)], 'y', 30, 3, round=(1.2, 2.6)); o = [S.solid(mat=W)]; sol = dup(o[0])
    for y in (-18, -10, -2, 6, 14, 20): 
        for d in ('+x', '-x'): groove(o[0], sol, [(y, 0), (y, 30)], d, .07, .08, False, T, .02)
    normals_from(o[0], S.base); bpy.data.objects.remove(sol)
    o += [patch(S, prism([(22.5, 0), (40, 0), (40, 30), (22.5, 30)], 'x', -20, 20, '_cut'), C, .02, .05), patch(S, strip([(22.4, 0), (22.4, 30)], 'x', .35, -20, 20), B, .07, .1, 1), patch(S, strip([(-19.0, 0), (-19.0, 30)], 'x', .30, -20, 20), B, .07, .1, 1), nx.lathe([(1.0, 28.0), (.75, 28.5), (.3, 28.9), (.14, 29.4), (.05, 31), (0, 31)], 18, B, 'y', (0, 0, zc), smooth_angle=50)]
    for s in (1, -1):
        d = '+x' if s > 0 else '-x'
        for dz, w, mt, k in ((2.9, .22, B, 1), (0, 1.1, C, 0), (.85, .16, B, 1), (-.85, .16, B, 1), (-3.0, .22, B, 1)): o.append(inlay(S, curve([(22.2, zc+dz*.45), (12, zc+dz*.92), (0, zc+dz), (-10, zc+dz*.85+.1), (-18.8, zc+dz*.40+.4)], 5), d, w, mt, .09, .12, mask=k, near=.02))
    o.append(patch(S, strip([(0, 22), (0, -19)], 'z', .5, zc, 40), B, .06, .1, 1))
    # liner hull below with three window bands
    ys = [-15, -12.5, -6, 2, 9, 13, 15.5]; wd = [1.0, 1.9, 2.55, 2.7, 2.5, 1.8, .9]; zb = [6.6, 5.2, 4.2, 3.9, 4.2, 5.2, 6.6]; K = 7
    ln = [([0]*K, zb), ([w*.45 for w in wd], [z+.12 for z in zb], .2), ([w*.86 for w in wd], [z+1.3-.35*(1-w/2.7) for w, z in zip(wd, zb)], .2), (wd, [7.6]*K, .3), ([w*.97 for w in wd], [9.2]*K, .3), ([w*.7 for w in wd], [10.2]*K, .4), ([0]*K, [10.4]*K)]
    H = Skin(ys, ln, np.linspace(-15, 15.5, 30), per=[1, 2, 3, 2, 1, 1], tail=[(.94, .3), (.75, .7), (.4, .95)], nose=[(.92, .5), (.7, 1.1), (.35, 1.45)], smooth=.8); o.append(H.solid(mat=W)); normals_from(o[-1], H.base)
    for s in (1, -1):
        d = '+x' if s > 0 else '-x'
        for z0, z1, a, b, n in ((8.15, 9.05, -13.2, 14.0, 17), (6.75, 7.55, -12.0, 12.6, 16)):
            e = np.linspace(a, b, n+1); o.append(nx.join([panel(H, rpoly([(p+.13, z0), (q-.13, z0), (q-.13, z1), (p+.13, z1)], .16, 2), d, G if i % 5 else 'lamp_warm', .02, .05, near=.1) for i, (p, q) in enumerate(zip(e, e[1:]))], 'w'))
        ps = np.linspace(-8.5, 9.5, 13); o.append(nx.join([panel(H, np.array(ell(.22, .22, 8))+(y, 5.75), d, 'lamp_warm' if i % 3 else G, .02, .05, near=.1) for i, y in enumerate(ps)], 'port'))
        for z, w, mt in ((7.85, .16, B), (6.50, .14, B), (9.3, .16, B), (5.15, .5, C)): o.append(inlay(H, [(15.4, z), (0, z), (-14.9, z)] if z > 6 else [(11.4, z+.5), (6, z), (0, z-.1), (-6, z), (-11, z+.5)], d, w, mt, .05, .08, mask=0 if mt == C else 1, near=.05))
        # promenade rail, pylons, cables
        r = [(s*(np.interp(y, ys, wd)*.97+.28), y, 7.95) for y in np.linspace(-11, 12, 12)]; o.append(nx.sweep(r, [(-.42, -.05), (.25, -.05), (.25, .05), (-.42, .05)], 'wood')); o.append(nx.pipe([(x+s*.2, y, 8.75) for x, y, z in r], .045, B, 5)); o += [nx.pipe([(x+s*.2, y, 8.0), (x+s*.2, y, 8.75)], .035, B, 4) for x, y, z in r]
        for y in (-9, -3.2, 3.2, 9): o.append(nx.sweep([(s*1.4, y, 9.8), (s*2.2, y, 10.9)], ell(.16, .5, 8), W, up=(0, 1, 0))); o.append(nx.pipe([(s*2.4, y+1.6, 9.3), (s*4.2, y+1.6, 11.0)], .05, B, 5))
        # nacelles
        for y, k in ((7.5, 'f'), (-7.5, 'r')):
            at = (s*8.6, y, 10.2); du, f = ring_lift(1.45, 1.1, C, 28, 9, stator=4); [turn(q, (-90, 0, 0)) for q in (du, f)]; shift(du, *at); shift(f, *at); o.append(du); FN.append((f'prop_{k}'+('l' if s < 0 else 'r'), f, at, (-90, 0, 0))); o.append(nx.sweep([(s*2.2, y, 9.3), (s*5, y, 10.0), (s*7.2, y, 10.2)], ell(.55, .13, 10), W, scale=[1.5, 1, .8])); o.append(nx.mask(nx.pipe([(s*2.5, y+.62, 9.42), (s*5, y+.52, 10.02), (s*7.1, y+.40, 10.2)], .05, B, 5), 1))
        # tail feathers
        f = feather_fin(5, 9.0, 3.2, 52, .28, ('patina', W), base=28); turn(f, (0, s*62, 0)); o.append(shift(f, s*1.3, -19.5, zc+1.0))
    f = feather_fin(5, 8.5, 3.0, 50, .28, ('patina', W), base=30); o.append(shift(f, 0, -19.5, zc+1.6)); f = feather_fin(3, 5.0, 2.2, 34, .25, ('patina', W), base=20); turn(f, (0, 180, 0)); o.append(shift(f, 0, -20.5, zc-1.4))
    o += [patch(H, prism([(13.4, 6.9), (22, 6.9), (22, 9.1), (13.4, 9.1)], 'x', -9, 9, '_cut'), G, .03, .06), nx.lathe([(.5, 3.95), (.6, 3.6), (1.1, 3.6), (1.2, 3.95)], 24, 'gun_glow', at=(0, 1, 0)), nx.lathe([(.4, 4.1), (.48, 3.5), (1.22, 3.5), (1.32, 4.1)], 24, B, at=(0, 1, 0)), nx.lathe([(0, -.3), (.22, 0), (0, .3)], 8, 'sign_coral', at=(0, -21.0, zc+4.4)), nx.lathe([(.5, 17.7), (.42, 17.9), (0, 18)], 16, 'headlight', 'y', (0, -.55, 6.4)), nx.lathe([(.5, 17.0), (.62, 17.75), (.5, 17.85), (.45, 17.6)], 16, B, 'y', (0, -.55, 6.4))]
    for ob in o: ob.data.transform(Matrix.Translation((0, 0, -3.5)))
    FN[:] = [(n, shift(f, 0, 0, -3.5), (a[0], a[1], a[2]-3.5), r) for n, f, a, r in FN]
    return o, dict(cam=(0, 13, 5.2), dock=(-3.6, 0, 4.5), light_l=(0, 17.5, 2.9)), (0, 0, 11.5), (11.5, 50, 11), 1.2

def hoverboard(m):
    z = .165; out = curve([(0, .82), (.13, .74), (.175, .45), (.150, 0), (.180, -.45), (.150, -.74), (.05, -.80), (0, -.70), (-.05, -.80), (-.150, -.74), (-.180, -.45), (-.150, 0), (-.175, .45), (-.13, .74)], 4, closed=True); kick = lambda P: np.array([(x, y, q+.085*max(0, abs(y)-.48)**1.5*4.2) for x, y, q in P]); L = []
    for f, dz in ((.80, -.016), (.95, -.012), (1.0, -.002), (1.0, .006), (.965, .014)): L.append(kick([(x*f, y*(1-(1-f)*.35), z+dz) for x, y in out]))
    inner = kick([(x*.86, y*.93, z+.0145) for x, y in out]); o = [loops(L+[inner], 'car_paint', cap=False, angle=30)]; n = len(out); top = lambda f, dz: kick([(x*f, y*(1-(1-f)*.5), z+dz) for x, y in out])
    def cap(P, mat, up):   # quad strip fill between the two long sides, bends with the kick
        P = np.array(P); k = len(P); f = [(i, i+1, k-1-i, k-i) if i else (0, 1, k-1) for i in range(k//2)]; f = [q if len(set(q)) == len(q) else tuple(dict.fromkeys(q)) for q in f]; ob = nx.from_arrays('cap', P, f, mat); bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update(); 
        if (sum(fc.normal.z for fc in bm.faces) > 0) != up: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free(); return ob
    o += [cap(top(.86, .0145), 'car_trim', True), cap(L[0], 'car_trim', False), loops([top(.80, .012), top(.80, .0175)], 'gun_grip', cap=False), cap(top(.80, .0175), 'gun_grip', True), nx.mask(nx.sweep(kick([(x*.835, y*.918, z+.0165) for x, y in out]), ell(.0045, .003, 6), B, closed=True), 1), nx.mask(nx.sweep(kick([(x*1.004, y*1.001, z+.002) for x, y in out]), ell(.0045, .0045, 6), B, closed=True), 1)]
    for y in (.0,): o += [nx.mask(nx.extrude([(0, .16), (.05, .02), (0, -.02), (-.05, .02)], .004, B, .001, 'z', (0, y, z+.0195), seg=1), 1)]
    for s in (1, -1): o.append(nx.mask(nx.pipe(kick([(s*.055, .60, z+.0195), (s*.075, .30, z+.0195), (s*.03, .06, z+.0195), (s*.06, -.25, z+.0195), (s*.09, -.60, z+.0195)]), .0028, B, 5), 1)); o.append(hose([(s*.045, .30, z-.03), (s*.06, .10, z-.045), (s*.06, -.10, z-.045), (s*.045, -.30, z-.03)], .009, 'copper'))
    o.append(nx.bevel(nx.box((.13, .44, .035), (0, 0, z-.032), D, 0, taper=(1.15, 1.1)), .008, 2)); o.append(nx.box((.05, .16, .01), (0, 0, z-.054), 'gun_glow', .003, 1))
    for k in range(5): o.append(nx.box((.15, .012, .012), (0, -.14+.07*k, z-.05), B, .002, 1)) if k != 2 else None
    b = [nx.join([q for q in o if q], 'body')]; P = []
    for y, nme in ((.47, 'thruster_f'), (-.47, 'thruster_r')):
        t = [nx.lathe([(.055, .0), (.082, .003), (.108, .022), (.118, .050), (.112, .080), (.090, .105), (.055, .118), (0, .12)], 28, 'armor_primary', smooth_angle=50), nx.mask(nx.lathe([(.1165, .042), (.123, .046), (.123, .056), (.1165, .060)], 28, B), 1), nx.lathe([(.056, .003), (.050, .022), (.024, .026), (0, .012)], 24, B, smooth_angle=30), nx.lathe([(.060, .0015), (.066, -.001), (.078, -.001), (.082, .0025)], 28, 'gun_glow')]+[nx.box((.004, .035, .03), (math.cos(a)*.108, math.sin(a)*.108, .078), T, .001, 1, rot=(0, 0, math.degrees(a)+90)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]+[nx.cyl(.022, .05, 12, B, at=(0, 0, .135), bev=.003)]
        q = shift(nx.join(t, nme), 0, y, 0); P.append((nme, q, (0, y, .14), (0, 0, 0)))
    FN.extend(P); return b, dict(stand=(0, 0, z+.019), foot_l=(-.02, .28, z+.019), foot_r=(.02, -.28, z+.019)), (0, 0, .10), (.36, 1.62, .18), .02

if __name__ == '__main__':
    for name, f, tgt, dist in (('flyer_pod', flyer_pod, (0, 0, 1.0), 7.5), ('flyer_barge', flyer_barge, (0, 0, 1.9), 25), ('skyship', skyship, (0, 0, 9.5), 100), ('hoverboard', hoverboard, (0, 0, .10), 2.8)):
        if len([a for a in sys.argv[1:] if a not in ('x', 'final')]) and name not in sys.argv: continue
        nx.reset(); FN.clear(); V.FAR = 14; m = nx.Model(name); o, sk, c, sz, small = f(m); add_lod(m, nx.join([q for q in o if q], 'body'), 'body', None, (0, 0, 0), .22, small)
        if name != 'hoverboard': far(m, m.nodes[0]['ob'], .06, small*4)
        for n, ob, at, r in FN: add_lod(m, ob, n, 'body', at, .4, 0, r)
        m.add(nx.box(sz, c, taper=(.85, .9), name='col_'), 'col_body', 'body', collider='convex')
        for n, at in sk.items(): m.socket(n, at, 'body')
        print(name, 'tris', m.tris(0), 'lod1', m.tris(1), [n['name'] for n in m.nodes if 'lod1' not in n['name']])
        if 'x' in sys.argv: m.export('vehicles', ao_dist={'skyship': 6, 'flyer_barge': 2, 'hoverboard': .12}.get(name, .8), ao_rays=24)
        fin = 'final' in sys.argv; show(name, fin, ((40, 12 if name != 'hoverboard' else 28),) if fin else ((40, 12 if name != 'hoverboard' else 28), (148, 10 if name != 'hoverboard' else -8 if False else 14)), tgt, dist, (900, 560))
