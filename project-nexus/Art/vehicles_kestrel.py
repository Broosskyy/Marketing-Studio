"""Kestrel: long-nosed grand tourer. Body from key-line lofts, everything else projected on or cut out of it."""
import nx, sys, os, math, time
import numpy as np
from vehicles_lib import *

EXTRA = None; FLARE = .020; LIP = None; LIFT = 0   # hooks for the rally version
HF, HR = 1.42, -1.30          # wheel stations
RF, RR = .345, .362           # tyre radii
YS = [-2.2, -1.9, -1.55, -1.30, -.9, -.4, .2, .75, 1.1, 1.42, 1.75, 2.05]
LINES = [  # x, z, crease: floor centre to hood centre
    (0, [.37, .28, .17, .15, .14, .14, .14, .14, .15, .15, .16, .20]),
    ([.56, .68, .74, .76, .76, .76, .76, .76, .74, .72, .66, .50], [.37, .28, .17, .15, .14, .14, .14, .14, .15, .15, .16, .20], .6),
    ([.69, .80, .88, .90, .86, .83, .83, .85, .88, .885, .84, .69], [.425, .34, .24, .22, .185, .18, .18, .19, .20, .21, .21, .245], .5),
    ([.765, .885, .955, .965, .90, .862, .858, .885, .93, .94, .895, .75], [.515, .46, .42, .40, .36, .34, .34, .35, .37, .38, .375, .37]),
    ([.785, .912, .985, .992, .945, .902, .892, .915, .955, .965, .92, .775], [.625, .61, .60, .595, .565, .545, .535, .54, .555, .555, .53, .475], .55),
    ([.735, .852, .922, .937, .905, .865, .85, .862, .897, .905, .855, .70], [.725, .757, .78, .782, .735, .695, .69, .708, .738, .733, .675, .565]),
    ([.61, .705, .762, .778, .78, .768, .75, .735, .737, .732, .685, .54], [.785, .838, .882, .89, .828, .782, .778, .802, .83, .815, .738, .605]),
    ([.46, .50, .53, .54, .56, .58, .575, .545, .51, .475, .43, .34], [.795, .838, .862, .858, .815, .787, .785, .79, .782, .752, .692, .59]),
    ([.25, .27, .28, .28, .30, .32, .32, .30, .27, .235, .20, .15], [.803, .843, .862, .857, .825, .805, .812, .826, .82, .785, .717, .605], .35),
    (0, [.808, .848, .866, .862, .825, .805, .82, .838, .834, .800, .733, .617])]

def shape(P):
    """Plan curvature at both ends, leaning nose, flared arches."""
    y0 = P[:, 1].copy(); x = np.abs(P[:, 0]); z = P[:, 2]
    a = np.clip((y0-1.55)/.7, 0, 1); a = a*a*(3-2*a); P[:, 1] -= a*.30*(x/.8)**2.2; P[:, 1] += a*.16*(z-.46)
    b = np.clip((-1.8-y0)/.4, 0, 1); b = b*b*(3-2*b); P[:, 1] += b*(.13*(x/.86)**2.4+.10*(z-.6))
    for hy, r, h in ((HF, RF, .362), (HR, RR, .378)):
        d = np.hypot(y0-hy, z-h); f = np.exp(-((d-r-.05)/.055)**2)*np.clip((x-.70)/.15, 0, 1)*(z > .15); P[:, 0] += np.sign(P[:, 0])*FLARE*f
    return P

CB = -.15                     # cabin set back

GY = [-1.93, -1.72, -1.36, -.9, -.44, -.05, .27, .57, .83]
GREEN = [
    (0, .55), ([.18, .34, .50, .62, .69, .70, .69, .62, .50], .55, .8), ([.20, .38, .545, .67, .735, .745, .73, .66, .53], [.80, .81, .81, .80, .78, .775, .78, .79, .78]),
    ([.17, .335, .495, .615, .678, .685, .655, .56, .42], [.835, .872, .932, .975, .99, .975, .92, .845, .79]),
    ([.13, .255, .385, .49, .545, .54, .49, .39, .27], [.850, .915, 1.030, 1.128, 1.158, 1.128, 1.03, .895, .80], .15),
    ([.07, .14, .21, .28, .315, .315, .28, .22, .15], [.858, .937, 1.068, 1.178, 1.212, 1.18, 1.073, .92, .808]),
    (0, [.862, .944, 1.079, 1.19, 1.224, 1.192, 1.085, .928, .812])]

WIND = rpoly([(-.575, .45), (-.44, .05), (0, .015), (.44, .05), (.575, .45), (.30, .695), (0, .735), (-.30, .695)], [.05, .05, .4, .05, .05, .2, .3, .2], 6)
BACK = rpoly([(-.40, -.82), (0, -.79), (.40, -.82), (.315, -1.25), (.15, -1.66), (0, -1.70), (-.15, -1.66), (-.315, -1.25)], [.05, .3, .05, .3, .06, .1, .06, .3], 5)
DLO = np.array(curve([(.41, .845), (.25, .955), (.05, 1.045), (-.20, 1.098), (-.50, 1.105), (-.85, 1.068), (-1.17, .990), (-1.40, .915)], 5).tolist()+[(-1.41, .897), (-1.15, .888), (-.75, .868), (-.35, .853), (.05, .842), (.35, .832)])
PIL = [(-.60, .80), (-.70, 1.2)]
DOOR = rpoly([(.395, .850), (.50, .72), (.525, .56), (.45, .27), (.30, .215), (-.52, .215), (-.68, .30), (-.755, .52), (-.735, .72), (-.655, .884), (-.35, .865), (.05, .854), (.33, .846)], [.01, .10, .12, .16, .10, .12, .12, .15, .12, .012, 0, 0, 0], 6)
HOOD = rpoly([(.505, .60), (.52, .95), (.50, 1.38), (.41, 1.78), (.22, 1.985), (0, 2.03), (-.22, 1.985), (-.41, 1.78), (-.50, 1.38), (-.52, .95), (-.505, .60), (-.30, .765), (0, .80), (.30, .765)], [.03, .2, .3, .25, .2, .3, .2, .25, .3, .2, .03, .3, .3, .3], 5)
MASK = [(0, .425), (.085, .505), (.24, .535), (.48, .548), (.70, .575), (.735, .555), (.70, .475), (.56, .405), (.34, .345), (0, .325)]
MASK = rpoly(MASK+flip(MASK[1:-1])[::-1], [.02, .05, .2, .2, .03, .03, .06, .15, .15, .3]+[.15, .15, .06, .03, .03, .2, .2, .05], 4)
VENT = rpoly([(.93, .60), (.80, .63), (.72, .44), (.76, .345), (.90, .33)], [.03, .04, .05, .04, .03], 4)
SPOIL = rpoly([(-.60, -2.03), (0, -2.05), (.60, -2.03), (.70, -2.5), (-.70, -2.5)], [.05, .5, .05, 0, 0], 5)
TAIL = rpoly([(-.76, .705), (-.55, .722), (0, .728), (.55, .722), (.76, .705), (.75, .615), (.55, .575), (.24, .625), (-.24, .625), (-.55, .575), (-.75, .615)], [.02, .2, .5, .2, .02, .05, .1, .1, .1, .1, .05], 4)
DIFF = rpoly([(-.62, .20), (-.57, .425), (-.30, .49), (.30, .49), (.57, .425), (.62, .20)], [0, .05, .08, .08, .05, 0], 4)
SKIN = 'car_paint'; BLOCKS = False

def skins():
    ends = [(.985, .022), (.94, .05), (.84, .066), (.55, .078), (.2, .082)]
    noses = [(math.cos(a), .20*math.sin(a)) for a in np.radians([10, 21, 33, 46, 60, 73, 83])]
    S = Skin(YS, LINES, np.linspace(-2.2, 2.05, 54), per=[1, 1, 3, 3, 4, 4, 4, 3, 3], tail=ends, nose=noses, deform=shape)
    G = Skin(GY, GREEN, np.linspace(GY[0], GY[-1], 33), per=[1, 1, 3, 4, 3, 3], tail=[(.8, .02), (.3, .03)], nose=[(.8, .02), (.3, .03)], smooth=.08)
    return S, G

def shell(S, G):
    """Cut body. Returns body, doors, spoiler lid and the uncut solid."""
    outer = csg(S.solid(mat=SKIN), G.solid(mat=SKIN), 'UNION'); solid = dup(outer, '_solid'); X = lambda s: '+x' if s > 0 else '-x'
    tub = prism(rpoly([(.51, .20), (.66, .60), (.50, .80), (-1.12, .80), (-1.17, .5), (-1.0, .20)], .06, 4), 'x', -.70, .70, 'leather')
    csg(tub, G.solid('gi', 'fabric_cream', -.032), 'UNION'); dup(tub, '_cavity'); csg(outer, tub)
    for s in (1, -1): csg(outer, shallow(prism(DLO, 'x', *span(X(s), .3), 'car_trim'), solid, X(s), .16))
    for p in (WIND, BACK): csg(outer, shallow(prism(p, 'z', .5, 3, 'car_trim'), solid, '+z', .10))
    for hy, r, h in ((HF, RF, .362), (HR, RR, .378)):
        for s in (1, -1): csg(outer, nx.cyl(r+.032, .56 if LIP else .70, 64, 'car_trim', 'x', (s*(.93 if LIP else .85), hy, h), bev=.03))
    doors = []
    for s in (-1, 1):
        d = dup(outer, 'door'); csg(d, prism(DOOR, 'x', *span(X(s), .3), 'car_trim'), 'INTERSECT'); doors.append(d)
        csg(outer, prism(grow(DOOR, .0055), 'x', *span(X(s), .3), 'car_trim'))
    sp = shallow(prism(SPOIL, 'z', .752, 3, 'car_trim'), solid, '+z', .024); csg(sp, dup(solid), 'INTERSECT')
    sp_ = dup(outer, 'spoiler'); csg(sp_, shallow(prism(SPOIL, 'z', .752, 3, 'car_trim'), solid, '+z', .024), 'INTERSECT'); bpy.data.objects.remove(sp)
    csg(outer, shallow(prism(grow(SPOIL, .005), 'z', .747, 3, 'car_trim'), solid, '+z', .030))
    recess(outer, solid, MASK, '+y', .095); recess(outer, solid, TAIL, '-y', .055); recess(outer, solid, DIFF, '-y', .16)
    for s in (1, -1):
        recess(outer, solid, VENT, X(s), .06, near=.3)
        recess(outer, solid, [(s*a, b) for a, b in rpoly([(.29, 1.05), (.40, 1.04), (.36, 1.42), (.27, 1.42)], .03, 4)], '+z', .025)
    groove(outer, solid, HOOD, '+z', .006, .014); groove(outer, solid, np.array(ell(.062, .062, 24))+(.70, -1.62), '+z', .004, .006)
    groove(outer, solid, [(.80, .20), (.80, .50), (.86, .72)], '-y', .005, .01, closed=False)
    groove(outer, solid, [(-.80, .20), (-.80, .50), (-.86, .72)], '-y', .005, .01, closed=False)
    for o in [outer, sp_]+doors: normals_from(o, [S.base, G.base])
    return outer, doors, sp_, solid

def follow(S, pts, side, off=0):
    """3D points on the skin over a projected path."""
    f = {'+x': lambda a, b: S.side(a, b, 1), '-x': lambda a, b: S.side(a, b, -1), '+z': S.top, '+y': S.front, '-y': S.rear}[side]; o = []
    for a, b in pts:
        p, n = f(a, b)
        if p is not None: o.append(p+n*off)
    return o

def build(S, G):
    P = {}; body, doors, spoiler, solid = shell(S, G); B = [body]; bpy.data.objects.remove(solid); X = lambda s: '+x' if s > 0 else '-x'; two = (1, -1)
    # ---- front: the hooded mask with brass ribs and twin projectors
    for i in range(-8, 9):
        x = i*.046; zt = np.interp(abs(x), [0, .085, .24, .48], [.425, .505, .535, .548]); zb = np.interp(abs(x), [0, .34, .56], [.325, .345, .405]); pts = [S.front(x, z)[0] for z in np.linspace(zb-.004, zt-.022, 4)]
        B.append(nx.sweep([p+Vector((0, -.030, 0)) for p in pts], [(-.0045, -.05), (-.0045, .004), (0, .010), (.0045, .004), (.0045, -.05)], 'brass', up=(0, 1, 0), smooth_angle=20))
    for z0, z1 in ((.385, .40),):
        B.append(nx.sweep([S.front(x, z0+.05*abs(x))[0]+Vector((0, -.045, 0)) for x in np.linspace(-.40, .40, 17)], ell(.005, .006, 6), 'steel_dark'))
    for s in two:
        for x, z, r in ((.475, .462, .044), (.60, .497, .040)):
            p = S.front(s*x, z)[0]; l = lamp(r, (0, 0, 0)); turn(l, (0, 0, -s*(16 if x < .5 else 30))); T = Matrix.Translation(p+Vector((-s*.012, -.030, 0))); l.data.transform(T); B.append(l); q = nx.lathe([(r*.93, r*.02), (r*.80, r*.30), (r*.48, r*.50), (0, r*.58)], 20, 'glass_clear', 'y'); turn(q, (0, 0, -s*(16 if x < .5 else 30))); q.data.transform(T); P.setdefault('glass', []).append(q)
        path = [(s*a, b) for a, b in curve([(.10, .490), (.24, .5185), (.48, .5315), (.70, .556)], 6)]
        B.append(patch(S, strip(path, 'y', .010, 0, FAR), 'headlight', -.012, .012, name='drl'))
        B.append(inlay(S, [(s*a, b) for a, b in curve([(0, .422), (.085, .502), (.24, .532), (.48, .545), (.70, .572)], 6)], '+y', .005, 'brass', .001, .02))
        B.append(patch(S, strip([(s*.405, .54), (s*.418, .366)], 'y', .008, 0, FAR), 'brass', -.004, .06, 1, 'post'))
    # beak: brass spine from the mask over the bonnet to the windscreen
    B.append(patch(S, strip([(0, 2.6), (0, 1.9), (0, 1.3), (0, .80)], 'z', [.030, .024, .013, .008], .45, 3), 'brass', .003, .01, 1, 'spine'))
    # chin splitter
    zs = np.linspace(-.70, .70, 25); chin = [S.hit((x, 9, .262+.03*abs(x)), (0, -1, 0))[0] for x in zs]; B.append(nx.sweep([p+Vector((0, .004, -.030)) for p in chin], [(.055, -.007), (-.030, -.012), (-.040, -.006), (-.030, .004), (.055, .010)], 'car_trim', smooth_angle=20))
    B.append(nx.mask(nx.sweep([p+Vector((0, .006, -.012)) for p in chin], ell(.004, .003, 6), 'brass'), 1))
    # ---- sides
    for s in two:
        lip = lambda hy, h, r, a0, a1: [(hy+math.cos(a)*r, h+math.sin(a)*r) for a in np.radians(np.linspace(a0, a1, 25))]
        for hy, h, r, a0, a1 in ((HF, .362, RF+.038, -14, 194), (HR, .378, RR+.038, -22, 200)):
            q = [p for p in follow(S, lip(hy, h, r, a0, a1), X(s), 0)]; c = Vector((0, hy, h)); L = []
            for p in q: e = Vector((0, p.y-hy, p.z-h)).normalized(); ex = Vector((s, 0, 0)); L.append([p+e*a+ex*b for a, b in (((.010, -.010), (.008, .002), (.001, .0055), (-.010, .0035), (-.013, -.004), (-.013, -.05), (.004, -.05)) if not LIP else ((.060, -.012), (.054, .012), (.030, .030), (-.004, .034), (-.016, .022), (-.016, -.05), (.030, -.05)))])
            B.append(loops(L, LIP or SKIN, angle=50))
            if LIP: B += [nx.cyl(.009, .012, 6, 'brass', 'x', sum((Vector(q) for q in L[i][1:3]), Vector())/2) for i in range(2, len(L), 4)]
        B.append(inlay(S, curve([(.72, .655), (.35, .640), (-.2, .640), (-.62, .665), (-.98, .735), (-1.35, .800), (-1.8, .790), (-2.16, .752)], 6), X(s), np.linspace(.013, .006, 43), 'brass', near=.4))
        sill = [(1.02, .235), (.80, .215), (-.75, .215), (-.90, .24)]; pts = follow(S, curve(sill, 6), X(s)); B.append(nx.sweep([p+Vector((s*.004, 0, -.005)) for p in pts], [(-.022, -.03), (.02, -.026), (.034, -.016), (.030, -.006), (-.022, .012)] if s > 0 else [(.022, -.03), (-.02, -.026), (-.034, -.016), (-.030, -.006), (.022, .012)], 'car_trim', smooth_angle=20))
        B.append(nx.mask(nx.sweep([p+Vector((s*.0365, 0, -.0155)) for p in pts], ell(.0035, .0035, 6), 'brass'), 1))
        for k in range(4):   # gill blades
            y0 = .895-.040*k; path = [S.side(y, z, s)[0]+Vector((-s*.012, 0, 0)) for y, z in curve([(y0, .60-.006*k), (y0-.035, .48), (y0-.012, .355)], 4)]; B.append(nx.sweep(path, [(-.013, -.018), (.006, .004), (.010, .003), (.012, -.018)], 'brass' if k == 0 else 'steel_dark', up=(s, 0, 0), smooth_angle=25))
        w = np.array(DLO); B.append(patch(G, strip(grow(w, .004), 'x', .009, *span(X(s), .2), '_cut', True), 'brass', .0015, .008, 1, 'dlo'))
        B.append(patch(G, strip(PIL, 'x', .034, *span(X(s), .2)), 'black_gloss', -.002, .03, name='pillar'))
        P['glass'].append(patch(G, csg(prism(DLO, 'x', *span(X(s), .2), '_cut'), prism([(-3, .5), (-.655, .5), (-.655, 3), (-3, 3)], 'x', -2, 2, '_cut'), 'INTERSECT'), 'glass_clear', -.006, name='quarter'))
        # hood vents
        for k in range(6):
            y0 = 1.10+.055*k; B.append(nx.box((.092-.004*k, .034, .004), S.top(s*(.343-.006*k), y0)[0]+Vector((0, 0, -.009)), 'car_trim' if k % 2 else 'brass', .001, 1, rot=(24, s*6, 0)))
        B.append(nx.pipe([S.top(s*x, y)[0]+Vector((0, 0, z)) for x, y, z in ((.10, .775, .0), (.13, .752, .012), (.30, .66, .012), (.50, .50, .011))], .005, 'car_trim', 6)) if False else None
        # wing mirror
        m = [(s*.745, .345, .80), (s*.80, .35, .845), (s*.865, .335, .872)]
        arm = nx.sweep(m, [(-.012, -.002), (0, -.005), (.011, 0), (0, .005)], 'car_trim', up=(0, 0, 1))
        sh = pod([(.055, .012, .008), (.045, .050, .030), (.020, .078, .046), (-.02, .088, .052), (-.045, .086, .051), (-.047, .076, .042), (-.036, .072, .038)], SKIN, 'y', 20, 2.6, 40); ln = nx.mask(pod([(.0, .0885, .0145, 0, 0), (-.022, .0905, .0145)], 'brass', 'y', 20, 2.6), 1); gl = nx.cyl(1, .004, 20, 'black_gloss', 'y'); gl.data.transform(nx.Matrix.Diagonal((.071, 1, .037, 1)) @ Matrix.Translation((0, 0, 0))); gl.data.transform(Matrix.Translation((0, -.037, 0)))
        mir = nx.join([sh, ln, gl], 'mirror'); mir.data.transform(Matrix.Translation((s*.905, .335, .892)) @ nx.euler((4, 0, s*8)))
        P[f'mir{s}'] = [arm, mir]
    # wipers and cowl
    cowl = [S.top(x, .60+.09*math.cos(x*2.6))[0]+Vector((0, 0, .001)) for x in np.linspace(-.42, .42, 15)]
    for x0, x1 in ((-.36, .04), (.06, .44)):
        a = G.top(x0, .60)[0] if G.top(x0, .60)[0] else Vector((x0, .6, .85)); pts = [G.top(x0+(x1-x0)*t, .615-.10*t*(1-t)*0-.03*t)[0] for t in np.linspace(0, 1, 7)]
        pts = [p+Vector((0, .012, .012)) for p in pts if p]; B.append(nx.pipe(pts, .0045, 'car_trim', 5)); B.append(nx.sweep([p+Vector((0, -.006, -.007)) for p in pts], [(-.003, -.006), (.003, -.006), (.001, .006)], 'rubber'))
        B.append(nx.cyl(.013, .02, 12, 'brass', 'z', pts[0], bev=.004))
    # ---- tail: feather lamps, wing emblem, diffuser, exhausts
    for s in two:
        for k in range(3):
            c = curve([(.27+.03*k, .706-.031*k), (.46, .704-.034*k), (.62, .698-.031*k), (.735-.006*k, .688-.022*k)], 4); B.append(patch(S, strip([(s*a, b) for a, b in c], 'y', np.interp(np.linspace(0, 1, len(c)), [0, .4, 1], [.004, .015, .010]), -FAR, 0), 'taillight', -.016, .03, name='tl'))
            B.append(patch(S, strip([(s*a, b-.0135) for a, b in c], 'y', .004, -FAR, 0), 'brass', -.012, .035, 1, name='tlb'))
        p = [nx.Vector((s*x, -2.215, .372)) for x in (.36, .47)]
        for q in p:
            e = nx.lathe([(.036, .06), (.044, .0), (.043, -.012), (.036, -.014), (.032, -.004), (.030, .10), (0, .10)], 24, 'brass', 'y', smooth_angle=30); e.data.transform(Matrix.Translation(q)); B.append(e); i = nx.lathe([(.031, .03), (.022, .05), (0, .055)], 16, 'iron_black', 'y'); i.data.transform(Matrix.Translation(q)); B.append(i)
    B.append(patch(S, strip([(-.25, .678), (.25, .678)], 'y', .006, -FAR, 0), 'taillight', -.018, .02))
    wing = [(0, 0)]; e0 = S.rear(0, .565)[0]
    for s in two:
        for k in range(4): B.append(nx.sweep([e0+Vector((s*(.012+.004*k), .028, .010-.012*k)), e0+Vector((s*(.06), .028, .016-.013*k)), e0+Vector((s*(.13-.02*k), .030, .022-.012*k))], [(-.004, -.006), (0, .004), (.004, -.006)], 'brass', up=(0, -1, 0), scale=[.7, 1.2, .3]))
    B.append(nx.cyl(.017, .014, 20, 'brass', 'y', e0+Vector((0, .026, .0)), bev=.005))
    for x in (-.24, -.12, 0, .12, .24, -.54, .54):
        B.append(nx.extrude([(-2.02, .22), (-2.255, .31), (-2.225, .455), (-2.02, .47)], .007, 'car_trim', .002, 'x', (x, 0, 0), seg=1))
    B.append(nx.mask(nx.sweep([S.rear(x, z)[0]+Vector((0, -.002, 0)) for x, z in curve([(-.60, .32), (-.562, .432), (-.30, .497), (.30, .497), (.562, .432), (.60, .32)], 5)], ell(.004, .004, 6), 'brass'), 1))
    B.append(nx.box((.05, .02, .018), (0, -2.215, .44), 'taillight', .004, 1))
    # fuel cap
    p, n = S.top(.70, -1.62); f = nx.join([nx.mask(nx.lathe([(.050, .001), (.055, .005), (.059, .001)], 24, 'brass'), 1), nx.cyl(.012, .012, 12, 'brass', bev=.004)], 'fuel'); f.data.transform(Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()); B.append(f)
    # ---- glazing
    P['glass'] += [panel(G, w, '+z', 'glass_clear', -.006, near=.5) for w in (grow(WIND, .004), grow(BACK, .004))]
    for w in (WIND, BACK): B.append(patch(G, strip(grow(w, -.008), 'z', .024, .5, 3, '_cut', True), 'black_gloss', -.0045))
    B.append(patch(G, strip([(0, .04), (0, -.4), (0, -1.0), (0, -1.9)], 'z', [.012, .022, .026, .010], .7, 3), 'brass', .003, .012, 1, 'spine2'))
    for y in (-1.02, -1.20, -1.38):   # louvre slats over the rear glass
        B.append(nx.sweep([G.top(x, y)[0]+Vector((0, 0, .008)) for x in np.linspace(-1, 1, 9)*np.interp(-y, [.82, 1.25, 1.66], [.375, .29, .13])], [(-.022, -.006), (-.020, -.001), (.020, .004), (.022, .001)], 'car_trim', smooth_angle=20))
    # ---- underbody
    B += [nx.box((1.38, 2.0, .02), (0, .04, .135), 'car_trim', .006, 1), nx.box((.26, 3.4, .03), (0, 0, .128), 'steel_dark', .01, 1), nx.mask(nx.box((.02, 3.0, .008), (0, 0, .110), 'gun_glow', .003, 1), 1)]
    for s in two:
        for y in np.linspace(-.8, .85, 7): B.append(nx.box((.42, .03, .012), (s*.40, y, .121), 'steel_dark', .003, 1, rot=(0, 0, s*18)))
        B.append(nx.pipe([(s*.18, .9, .15), (s*.20, 0, .125), (s*.22, -1.0, .135), (s*.40, -1.7, .24), (s*.415, -2.1, .33)], .028, 'copper', 8))
        for hy, h in ((HF, RF), (HR, RR)):
            B += [nx.cyl(.022, .62, 10, 'steel', 'x', (s*.40, hy, h)), nx.sweep([(s*.36, hy-.16, .22), (s*.70, hy-.01, h-.10), (s*.36, hy+.16, .22)], [(-.014, -.012), (.014, -.012), (.014, .012), (-.014, .012)], 'steel_dark'), nx.pipe([(s*.50, hy-.09, .24), (s*.46, hy-.07, .62)], .022, 'brass', 10)]
            c = [(s*.46-s*.04*k/40+.040*math.cos(k*.9), hy-.07-.02*k/40+.040*math.sin(k*.9), .36+.24*k/40) for k in range(41)]; B.append(nx.pipe(c, .006, 'armor_secondary', 5))
    interior(P)
    # ---- doors
    for s, d in zip((-1, 1), doors):
        D = [d]+P.pop(f'mir{s}'); w = csg(prism(DLO, 'x', *span(X(s), .2), '_cut'), prism([(-.615, .5), (3, .5), (3, 3), (-.655, 3)], 'x', -2, 2, '_cut'), 'INTERSECT'); P[f'dglass{s}'] = patch(G, w, 'glass_clear', -.006, name='dg')
        h = [(-.60, .735), (-.44, .728)]; pts = follow(S, curve(h, 5), X(s), .010); D.append(nx.sweep([pts[0]-Vector((s*.012, 0, 0))]+pts+[pts[-1]-Vector((s*.012, 0, 0))], ell(.009, .005, 8), 'brass', up=(0, 0, 1)))
        D += [nx.box((.05, .62, .05), (s*.675, -.10, .56), 'leather', .02, 2), nx.box((.022, .74, .16), (s*.695, -.08, .68), 'leather', .010, 2), nx.pipe([(s*.655, -.26, .62), (s*.64, -.22, .64), (s*.64, -.02, .645), (s*.655, .02, .625)], .008, 'brass', 8), nx.lathe([(.0, .004), (.055, .004), (.062, .010), (.070, 0)], 24, 'brass', 'x', (s*.69, .28, .40))]
        D.append(nx.mask(nx.sweep([(s*.683, .40, .755), (s*.683, -.55, .765)], ell(.004, .004, 6), 'brass'), 1)); P['door_l' if s < 0 else 'door_r'] = nx.join(D, 'door_l' if s < 0 else 'door_r')
    # ---- spoiler
    sp = [spoiler, patch(S, csg(strip([(-.61, -2.075), (0, -2.095), (.61, -2.075)], 'z', .007, .5, 3), prism(SPOIL, 'z', .4, 3.5, '_cut'), 'INTERSECT'), 'brass', .002, .006, 1)]
    sp += [nx.box((.022, .05, .16), (s*.34, -2.14, .725), 'brass', .005, 1) for s in two]; P['spoiler'] = nx.join(sp, 'spoiler')
    for s in two: B.append(nx.box((.034, .064, .10), (s*.34, -2.14, .69), 'car_trim', .004, 1))
    if EXTRA: EXTRA(B, S, G)
    if 'c' in sys.argv: print('; '.join(f'{b.name} {count(b)}' for b in B if b))
    P['body'] = nx.join([b for b in B if b], 'body'); return P

def interior(P):
    """Cabin: seats, fascia, dials, console, wheel."""
    I = []; two = (1, -1)
    I.append(nx.extrude(rpoly([(.60, .80), (.50, .845), (.34, .835), (.235, .795), (.225, .745), (.27, .70), (.26, .60), (.33, .50), (.52, .48)], [.02, .03, .05, .03, .02, .03, .04, .04, .02], 4), 1.38, 'leather', 0, 'x')); nx.sharp(I[-1], 40)
    I.append(nx.extrude(rpoly([(.245, .735), (.262, .705), (.255, .63), (.30, .62), (.30, .74)], .006, 2), 1.36, 'wood', 0, 'x')); nx.sharp(I[-1], 40)
    for z in (.742, .622): I.append(nx.mask(nx.pipe([(-.68, .240+(.012 if z < .7 else 0), z), (.68, .240+(.012 if z < .7 else 0), z)], .005, 'brass', 6), 1))
    for x, r in ((-.455, .040), (-.36, .052), (-.265, .040), (-.05, .030), (.035, .030)):
        z = .765 if x < -.2 else .682; d = nx.lathe([(r*1.12, -.05), (r*1.15, 0), (r*1.02, .010), (r*.98, 0), (r*.96, -.012), (0, -.012)], 24, 'brass', 'y'); f = nx.lathe([(0, -.008), (r*.94, -.008)], 24, 'black_gloss', 'y'); t = nx.lathe([(r*.60, -.0065), (r*.80, -.0065)], 24, 'sign_teal', 'y', arc=250); n = nx.box((.003, .003, r*.7), (0, -.006, r*.3), 'sign_coral')
        g = nx.join([d, f, t, n], 'dial'); turn(g, (0, 0, 180)); turn(g, (10, 0, 0)); g.data.transform(Matrix.Translation((x, .232 if z < .7 else .250, z))); I.append(g)
    I.append(nx.extrude(rpoly([(.45, .83), (.24, .83), (.225, .81), (.25, .72), (.45, .72)], .03, 4), .32, 'leather_dark', .012, 'x', (-.36, .02, 0)))
    I[-1].data.transform(Matrix.Translation((0, .055, .012)))
    # console with gear lever
    I.append(nx.extrude(rpoly([(.40, .20), (.40, .62), (.26, .62), (.10, .455), (-.50, .42), (-.62, .47), (-.80, .47), (-.80, .20)], [0, .02, .05, .08, .06, .04, .02, 0], 4), .19, 'leather', .015, 'x'))
    I += [nx.box((.13, .40, .012), (0, -.16, .443), 'wood', .004, 1, rot=(3, 0, 0)), nx.lathe([(.034, 0), (.030, .02), (.012, .05), (.008, .10), (.010, .12), (.021, .135), (.021, .155), (0, .165)], 16, 'brass', 'z', (0, -.08, .45)), nx.lathe([(.03, 0), (.034, .006), (.028, .01), (0, .012)], 20, 'brass', 'z', (0, -.27, .443))]
    for x in (-.05, 0, .05): I.append(nx.cyl(.008, .024, 8, 'brass', 'y', (x, .245, .60)))
    for s in two:
        q = seat('fabric_cream', 'leather'); q.data.transform(Matrix.Translation((s*.36, -.33, .335)) @ nx.euler((3, 0, 0))); I.append(q)
        I.append(nx.lathe([(0, 0), (.030, .0), (.034, .012), (.030, .016), (0, .014)], 16, 'brass', 'y', (s*.60, .225, .69)))
        I.append(nx.pipe([(s*.56, -.75, .80), (s*.575, -.74, .60), (s*.57, -.55, .30)], .012, 'fabric_cream', 6))
    I += [nx.box((1.36, .30, .02), (0, -1.02, .795), 'leather', .008, 1), nx.box((1.38, 1.5, .012), (0, -.28, .206), 'fabric_cream', .004, 1), nx.box((.52, .20, .13), (-.32, -1.02, .865), 'leather', .025, 2)]
    I += [nx.box((.03, .206, .136), (x, -1.02, .865), 'brass', .004, 1) for x in (-.48, -.16)]
    for x in (-.44, -.36, -.28): I.append(nx.box((.05, .012, .075), (x, .44, .30), 'steel', .004, 1, rot=(-30, 0, 0)))
    m = pod([(.02, .03, .008), (.012, .085, .026), (0, .088, .028), (-.003, .082, .024)], 'black_gloss', 'y', 16, 3); m.data.transform(Matrix.Translation((0, .02, 1.085)) @ nx.euler((-8, 0, 0))); I += [m, nx.pipe([(0, .03, 1.085), (0, .02, 1.13)], .006, 'brass', 6)]
    cav = bpy.data.objects['_cavity']
    for i in (0, 1): csg(I[i], cav, 'INTERSECT', keep=True); nx.sharp(I[i], 40)
    bpy.data.objects.remove(cav); P['interior'] = nx.join(I, 'interior')
    st = steering_wheel(); P['steering'] = turn(st, (-20, 0, 0)); P['steering'].data.transform(Matrix.Translation(STEER))
STEER = (-.36, .055, .700)

def hover_pod(s):
    """Folded ring turbine. Modelled around the origin, ring axis = X, jet side faces the car centre."""
    o = [nx.lathe([(.150, -.055), (.210, -.060), (.238, 0), (.200, .056), (.150, .050), (.150, -.055)], 28, 'armor_primary', 'x', smooth_angle=30), nx.mask(nx.lathe([(.2365, -.012), (.243, -.006), (.243, .006), (.2365, .012)], 28, 'brass', 'x'), 1),
         nx.lathe([(.153, -.050), (.160, -.0625), (.197, -.0625), (.204, -.055)], 28, 'gun_glow', 'x'), nx.lathe([(0, -.052), (.030, -.050), (.050, -.030), (.052, .03), (.03, .05), (0, .052)], 16, 'brass', 'x', smooth_angle=30)]
    b = nx.sweep([(0, 0, .045), (0, 0, .10), (0, 0, .148)], [(-.030, -.004), (0, .002), (.030, .004), (0, -.004)], 'steel', up=(1, .7, 0)); o.append(ring(b, 9, 'x'))
    o += [nx.sweep([(0, 0, .225), (0, 0, .265)], [(-.045, -.03), (.045, -.03), (.045, .03), (-.045, .03)], 'steel_dark', up=(1, 0, 0)), nx.cyl(.020, .12, 14, 'brass', 'y', (0, 0, .262), bev=.004)]
    ob = nx.join(o, 'hover')
    if s < 0: ob.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
    return ob

def assemble(name, P, wheels, extra=()):
    if LIFT: [ob.data.transform(Matrix.Translation((0, 0, LIFT))) for v in P.values() for ob in (v if isinstance(v, list) else [v])]
    up = lambda x, y, z: (x, y, z+LIFT)
    P['interior'] = slim(P['interior'], .7)
    m = nx.Model(name); A = lambda ob, node, parent='body', pivot=(0, 0, 0), ratio=.3, small=0, rot=(0, 0, 0), normals=False: add_lod(m, ob, node, parent, pivot, ratio, small, rot, normals)
    A(P['body'], 'body', None, ratio=.20, small=.10, normals=True)
    A(P['interior'], 'interior', ratio=.16, small=.08); [see_through(g) for g in P['glass']]; m.add(nx.join(P['glass'], 'glass'), 'glass', 'body')
    for k, s in (('door_l', -1), ('door_r', 1)):
        A(P[k], k, pivot=up(s*.86, .46, .52), ratio=.22, small=.06, normals=True); m.add(see_through(P[f'dglass{s}']), k+'_glass', k, up(s*.86, .46, .52))
    A(P['spoiler'], 'spoiler', pivot=up(0, -2.14, .80), ratio=.35)
    A(P['steering'], 'steering', pivot=up(*STEER), ratio=.35, rot=(-20, 0, 0))
    for (k, hy, r, w, x) in wheels:
        for t, s in (('l', -1), ('r', 1)):
            n = f'{k}{t}'; at = (s*x, hy, r); W = wheel(r, w, s, spokes=11, blocks=BLOCKS); W.data.transform(Matrix.Translation(at)); A(W, 'wheel_'+n, pivot=at, ratio=.24, small=.05)
            C = caliper(r, w, s, angle=35 if k == 'f' else -35+180 if False else 20); C.data.transform(Matrix.Translation(at)); A(C, 'caliper_'+n, pivot=at, ratio=.4)
            H = hover_pod(s); H.data.transform(Matrix.Translation((s*.600, hy, r+.015))); A(H, 'hover_'+n, pivot=(s*.600, hy, r+.277), ratio=.25)
    for e in extra: A(*e)
    m.add(nx.box((1.80, 4.36, .50), up(0, -.02, .53), taper=(.92, .94), name='col_a'), 'col_body', 'body', collider='convex'); m.add(nx.box((1.36, 2.2, .44), up(0, -.50, 1.0), taper=(.70, .52), name='col_b'), 'col_cabin', 'body', collider='convex')
    for n, at in dict(seat=(-.36, -.36, .40), exit_l=(-1.55, -.15, 0), exhaust_l=(-.415, -2.24, .372), exhaust_r=(.415, -2.24, .372), light_l=(-.54, 2.02, .48), light_r=(.54, 2.02, .48), cam=(0, 0, 1.05), roof=(0, -.45, 1.23)).items(): m.socket(n, up(*at) if n != 'exit_l' else at, 'body', (0, 0, 180) if n.startswith('exhaust') else (0, 0, 0))
    return m

def add_lod(m, ob, node, parent=None, pivot=(0, 0, 0), ratio=.3, small=0, rot=(0, 0, 0), normals=False):
    """Add a part plus its reduced version as a child node <node>_lod1."""
    ob.name = node; m.add(ob, node, parent, pivot, rot, lod=0); l = dup(ob, node+'_lod1')
    if small: drop_small(l, small)
    l2 = lod(l, ratio, node+'_lod1', normals); bpy.data.objects.remove(l); l2.hide_render = True; m.add(l2, node+'_lod1', node, pivot, rot, lod=1); return ob

WHEELS = (('f', HF, RF, .230, .828), ('r', HR, RR, .285, .835))

def show(name, final=False, views=((38, 13), (150, 15)), target=(0, 0, .52), dist=7.2, size=(900, 540), hide=('col_', '_ref'), samples=None, lens=50):
    P = os.environ.get('NEXUS_TMP', '/tmp/nexus_drafts')+'/'; h = tuple(hide)+tuple(o.name for o in bpy.data.objects if '_lod1' in o.name or '_lod2' in o.name)
    for i, (y, p, *o) in enumerate(views):
        t = o[0] if o else target; d = o[1] if len(o) > 1 else dist
        nx.preview(f'vehicle_{name}'+('' if i == 0 else '_rear' if i == 1 else f'_{i}'), target=t, dist=d, yaw=y, pitch=p, size=size, samples=samples or (24 if final else 12), hide=h, lens=lens, path=None if final else P+f'{name}{i}.png')

if __name__ == '__main__':
    nx.reset(); S, G = skins(); P = build(S, G); m = assemble('kestrel', P, WHEELS); print('tris', m.tris(0), 'lod1', m.tris(1))
    L = []
    for n in m.nodes:
        if n['ob']: L.append(f"{n['name']} {count(n['ob'])}")
    print('; '.join(L))
    if 'open' in sys.argv: [setattr(n['ob'], 'name', '_ref'+n['name']) for n in m.nodes if n['ob'] and 'glass' in n['name']]
    if 'x' in sys.argv: m.export('vehicles', ao_dist=.6)
    show('kestrel', 'final' in sys.argv, ((38, 13), (150, 15), (8, 8, (0, 1.6, .5), 3.4), (62, 30, (-.0, -.1, .8), 3.2), (70, 12, (.5, 1.2, .5), 2.6)) if 'close' in sys.argv else ((38, 13), (150, 15)))
