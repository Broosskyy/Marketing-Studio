"""Colossus: pilotable mech, 7 m. Ceramic bell torso, brass joints, heavy hydraulic arms."""
import nx, sys
from vehicles_lib import *
from vehicles_kestrel import add_lod, show
A, C, D, M, GL = 'armor_primary', 'armor_secondary', 'armor_dark', 'armor_metal', 'armor_glow'
HIP, KNEE, ANK = (.80, 0, 3.35), (.88, .16, 1.92), (.92, -.02, .50)
SH, EL, WR = (1.80, 0, 5.42), (2.14, -.06, 4.10), (2.14, .06, 2.52)

def torso():
    S = Skin.blob([(3.95, .66, .58, 2.5, 0, .02), (4.25, .98, .88, 2.5, 0, .08), (4.75, 1.30, 1.14, 2.5, 0, .14), (5.30, 1.45, 1.24, 2.5, 0, .14), (5.80, 1.33, 1.10, 2.4, 0, .06), (6.14, .98, .82, 2.3, 0, -.02)], n=44, per=3, round=(.06, .16))
    H = rpoly([(-.60, 5.92), (.60, 5.92), (.86, 5.52), (.74, 4.98), (.42, 4.72), (-.42, 4.72), (-.74, 4.98), (-.86, 5.52)], .12, 4)
    o = S.solid(mat=A); sol = dup(o)
    hatch = dup(o, 'hatch'); csg(hatch, shallow(prism(H, 'y', 0, FAR, D), sol, '+y', .10), 'INTERSECT')
    recess(o, sol, grow(H, .012), '+y', .13); inner = grow(H, -.09); csg(o, prism(inner, 'y', -.35, FAR, 'leather_dark'))
    for s in (1, -1):
        X = '+x' if s > 0 else '-x'; recess(o, sol, np.array(ell(.50, .50, 28))+(0, 5.42), X, .13, D)
        groove(o, sol, curve([(1.6, 4.62), (.6, 4.72), (0, 4.60), (-.6, 4.72), (-1.6, 4.62)], 3), X, .018, .035, False, D, .2)
        recess(o, sol, [(s*a, b) for a, b in rpoly([(.50, 4.60), (.80, 4.80), (.90, 4.66), (.62, 4.38), (.44, 4.34)], .05, 3)], '+y', .10, D)
        for k in range(3): recess(o, sol, rpoly([(-.62, 5.98-.10*k), (-.18, 6.02-.10*k), (-.18, 5.97-.10*k), (-.62, 5.93-.10*k)], .015, 2), X, .10, D, .3) if False else None
    groove(o, sol, [(-.42, 4.72), (-.30, 4.2), (-.30, 3.5)], '+y', .018, .035, False, D); groove(o, sol, [(.42, 4.72), (.30, 4.2), (.30, 3.5)], '+y', .018, .035, False, D)
    back = rpoly([(-.86, 5.80), (.86, 5.80), (.98, 5.2), (.62, 4.45), (-.62, 4.45), (-.98, 5.2)], .12, 4); recess(o, sol, back, '-y', .12, D)
    recess(o, sol, np.array(ell(.17, .17, 28))+(0, 4.42), '+y', .10, D)
    groove(o, sol, np.array(ell(.60, .56, 40))+(0, .06), '+z', .018, .035, True, D, 5.5)
    bpy.data.objects.remove(sol)
    for q in (o, hatch): normals_from(q, S.base)
    B = [o]; Hh = [hatch]
    # accent lines: frame of the hatch, chest wings running to the back, belly spine
    B.append(inlay(S, grow(H, .045), '+y', .028, M, .008, .02, True))
    for s in (1, -1):
        B.append(inlay(S, [(s*a, b) for a, b in curve([(.90, 5.52), (1.05, 5.60), (1.20, 5.86)], 3)], '+y', .03, M, .008, .02))
        B.append(inlay(S, [(s*a, b) for a, b in curve([(.78, 4.96), (.98, 4.84), (1.25, 4.90), (1.6, 4.9)], 3)], '+y', .03, M, .008, .02)); B.append(inlay(S, [(s*.36, 4.66), (s*.24, 4.2), (s*.24, 3.6)], '+y', .022, M, .008, .02))
        for k in range(5):
            a, b = s*(.545+.062*k), 4.47+.052*k; p0, p1 = S.front(a-s*.03, b-.10)[0], S.front(a+s*.02, b+.12)[0]; B.append(nx.sweep([p0+Vector((0, -.028, 0)), p1+Vector((0, -.028, 0))], [(-.012, -.04), (0, .035), (.012, -.04)], M, up=(0, 1, 0)))
        B.append(bolt_row(S, [(s*x, z) for x, z in ((1.02, 5.36), (1.0, 5.16), (.96, 4.98))], '+y', .032))
    c = S.front(0, 4.42)[0]; B.append(shift(nx.join([nx.lathe([(.19, -.03), (.21, .02), (.18, .05), (.15, .02), (.14, -.06)], 28, M, 'y'), nx.lathe([(.135, -.05), (.10, .0), (0, .015)], 24, 'armor_core', 'y'), ring(nx.box((.018, .02, .15), (0, .015, .07), D, .004, 1), 5, 'y')], 'core'), c.x, c.y-.02, c.z))
    # hatch: view slit, ribs, handles
    slit = rpoly([(-.50, 5.62), (0, 5.66), (.50, 5.62), (.56, 5.50), (.40, 5.42), (0, 5.45), (-.40, 5.42), (-.56, 5.50)], .04, 3)
    Hh += [panel(S, slit, '+y', 'visor', .006, .02), inlay(S, grow(slit, .016), '+y', .024, M, .012, .02, True)]
    for s in (1, -1):
        Hh.append(inlay(S, [(s*a, b) for a, b in curve([(.05, 5.36), (.24, 5.30), (.40, 5.10), (.40, 4.80)], 3)], '+y', .020, M, .006, .02)); Hh.append(bolt_row(S, [(s*.70, 5.60), (s*.62, 5.06), (s*.52, 5.82)], '+y', .024))
        p = [S.front(s*x, z)[0]+Vector((0, y, 0)) for x, z, y in ((.16, 4.84, 0), (.16, 4.86, .06), (.16, 5.02, .06), (.16, 5.04, 0))]; Hh.append(nx.pipe(p, .016, D, 6))
    Hh.append(inlay(S, [(0, 5.36), (0, 4.70)], '+y', .020, M, .006, .02)); Hh.append(inlay(S, [(0, 5.72), (0, 5.94)], '+y', .05, C, .006, .02, mask=0))
    # cockpit
    s_ = seat(C, D, w=.30); s_.data.transform(Matrix.Translation((0, .10, 5.02)) @ nx.Matrix.Diagonal((1.25, 1.25, 1.2, 1))); B.append(s_)
    B += [nx.extrude(rpoly([(.86, 4.76), (.95, 5.0), (.72, 5.20), (.60, 5.12), (.72, 4.76)], .03, 2), .90, D, .01, 'x'), nx.box((.44, .02, .16), (0, .655, 5.13), GL, .01, 1, rot=(35, 0, 0))]
    for s in (1, -1):
        B += [nx.box((.14, .62, .10), (s*.42, .34, 5.16), D, .02, 2), nx.pipe([(s*.42, .55, 5.20), (s*.42, .58, 5.30), (s*.40, .56, 5.38)], .022, 'rubber', 8), nx.cyl(.03, .05, 10, M, 'z', (s*.40, .56, 5.40), bev=.008), nx.box((.03, .20, .26), (s*.62, .55, 5.45), GL, .008, 1, rot=(0, 0, s*20))]
    # neck collar and shoulder drums
    B.append(nx.lathe([(.44, 6.16), (.60, 6.18), (.63, 6.24), (.58, 6.30), (.50, 6.27), (.46, 6.33), (.30, 6.33)], 36, M, at=(0, .06, 0))); 
    for s in (1, -1): B.append(joint((s*1.42, 0, 5.42), .46, .56, 'x', M, D, 32, 10))
    # rear: spine, radiator, thruster cowls, hoses
    yb = -.93
    for k in range(8): B.append(nx.box((.40, .05, .055), (0, yb-.12, 4.62+.135*k), M if k % 2 else D, .010, 1, rot=(18, 0, 0)))
    B.append(nx.extrude(rpoly([(yb+.10, 4.50), (yb-.10, 4.50), (yb-.20, 4.75), (yb-.20, 5.55), (yb-.06, 5.80), (yb+.12, 5.80)], .05, 3), .10, A, .015, 'x', (-.29, 0, 0))); B.append(nx.extrude(rpoly([(yb+.10, 4.50), (yb-.10, 4.50), (yb-.20, 4.75), (yb-.20, 5.55), (yb-.06, 5.80), (yb+.12, 5.80)], .05, 3), .10, A, .015, 'x', (.29, 0, 0)))
    for s in (1, -1):
        T = Skin.blob([(-.62, .20, .20, 2, 0, 0), (-.40, .29, .29, 2, 0, 0), (0, .34, .34, 2, 0, 0), (.35, .27, .27, 2, 0, 0)], n=28, per=3, round=(0, .16)); t = [ceramic(T, C, grooves=[(np.array([(x, -.18) for x in np.linspace(-2, 2, 24)]), '-y'), (np.array([(x, -.18) for x in np.linspace(-2, 2, 24)]), '+y')], w=.014, d=.02)]
        t += [nx.mask(nx.lathe([(.335, .02), (.352, .035), (.352, .075), (.33, .09)], 28, M), 1), nx.lathe([(.20, -.60), (.215, -.66), (.27, -.80), (.285, -.80), (.24, -.60), (.21, -.55)], 28, M), nx.lathe([(.265, -.79), (.17, -.62), (0, -.58)], 28, D), nx.mask(nx.lathe([(.10, -.60), (.135, -.66), (.17, -.66), (.18, -.615)], 24, GL), 1)]
        for k in range(8): t.append(nx.box((.012, .10, .13), (.24*math.cos(k*math.pi/4), .24*math.sin(k*math.pi/4), -.70), D, .003, 1, rot=(0, 0, k*45+90)))
        T = nx.join(t, 'thruster'); T.data.transform(Matrix.Translation((s*.62, -1.22, 5.12)) @ nx.euler((-24, s*8, 0))); B.append(T)
        B.append(hose([(s*.30, -1.08, 5.55), (s*.42, -1.25, 5.72), (s*.60, -1.10, 5.60)], .035)); B.append(hose([(s*.28, -.98, 4.55), (s*.45, -1.10, 4.40), (s*.72, -.80, 4.30), (s*.66, -.5, 4.15)], .04))
        B.append(nx.box((.24, .30, .20), (s*.62, -1.02, 5.05), D, .03, 2))
    return nx.join(B, 'torso'), nx.join(Hh, 'cockpit_hatch')

def head():
    S = Skin.blob([(6.30, .40, .42, 2.3, 0, .10), (6.44, .50, .54, 2.4, 0, .14), (6.60, .48, .52, 2.4, 0, .12)], n=22, per=3, round=(.02, .22))
    vis = rpoly([(-.44, 6.52), (0, 6.56), (.44, 6.52), (.46, 6.46), (.12, 6.42), (0, 6.38), (-.12, 6.42), (-.46, 6.46)], .015, 2)
    o = [ceramic(S, A, holes=[(vis, '+y', .06)], grooves=[(curve([(.62, 6.62), (.1, 6.66), (-.6, 6.55)], 3), '+x'), (curve([(.62, 6.62), (.1, 6.66), (-.6, 6.55)], 3), '-x')], w=.012, d=.02, lines=[(grow(vis, .014), '+y', True)], lw=.016)]
    o.append(nx.mask(panel(S, grow(vis, -.012), '+y', GL, -.03, .02), 1))
    o.append(patch(S, strip([(0, .75), (0, .2), (0, -.5)], 'z', [.05, .10, .05], 6.5, 9), C, .015, .03)); 
    for s in (1, -1):
        o.append(patch(S, strip([(s*.03, .75), (s*.057, .2), (s*.03, -.5)], 'z', .014, 6.5, 9), M, .022, .03, 1))
        e = nx.lathe([(.0, .10), (.05, .10), (.07, .07), (.12, .06), (.15, .03), (.15, -.06)], 24, M, 'x', smooth_angle=30); o.append(shift(turn(e, (0, 0, 0 if s > 0 else 180)), s*.50, .08, 6.50))
        o.append(nx.sweep([(s*.56, .06, 6.52), (s*.60, -.08, 6.72), (s*.62, -.26, 6.98)], [(-.05, 0), (0, .012), (.05, 0), (0, -.012)], M, up=(s, 0, 0), scale=[1, .8, .2]))
    o.append(nx.lathe([(.36, 6.20), (.36, 6.32), (.30, 6.33)], 28, D, at=(0, .10, 0)))
    return nx.join(o, 'head')

def pelvis():
    B = [nx.lathe([(.50, 3.60), (.60, 3.62), (.60, 3.72), (.54, 3.74), (.54, 3.78), (.58, 3.80), (.58, 3.84), (.53, 3.86), (.53, 3.90), (.57, 3.92), (.57, 3.97), (.4, 3.98)], 26, D), nx.mask(nx.lathe([(.60, 3.645), (.625, 3.655), (.625, 3.69), (.60, 3.70)], 26, M), 1)]
    S = Skin.blob([(-.50, .30, .20, 3, 0, 3.42), (-.25, .52, .27, 3, 0, 3.42), (.15, .56, .30, 3, 0, 3.42), (.45, .36, .26, 3, 0, 3.40)], 'y', 28, 2, round=(.06, .10))
    B.append(ceramic(S, A, grooves=[([(-.2, 4), (-.2, 3)], '+y'), ([(.2, 4), (.2, 3)], '+y'), ([(-.2, 4), (-.2, 3)], '-y'), ([(.2, 4), (.2, 3)], '-y')], lines=[([(0, 3.72), (0, 3.1)], '+y')]))
    B.append(nx.extrude(rpoly([(-.17, 3.52), (.17, 3.52), (.20, 3.30), (.10, 2.98), (-.10, 2.98), (-.20, 3.30)], .04, 3), .10, C, .02, 'y', (0, .60, 0))); B.append(nx.mask(nx.extrude(rpoly([(-.10, 3.44), (.10, 3.44), (.12, 3.30), (.05, 3.08), (-.05, 3.08), (-.12, 3.30)], .02, 2), .02, M, .005, 'y', (0, .655, 0)), 1))
    B.append(nx.cyl(.17, 1.30, 24, D, 'x', (0, 0, 3.35), bev=.02))
    for s in (1, -1): B.append(nx.lathe([(.20, s*.40), (.33, s*.42), (.36, s*.46), (.33, s*.50), (.2, s*.5)], 28, M, 'x', (0, 0, 3.35))); B.append(hose([(s*.30, -.42, 3.60), (s*.42, -.60, 3.50), (s*.36, -.48, 3.28)], .035))
    return nx.join(B, 'pelvis')

def leg(s):
    # thigh, modelled around x=0
    S = Skin.blob([(3.16, .30, .38, 2.6, .03*s, .03), (2.95, .385, .46, 2.6, .05*s, .08), (2.6, .37, .44, 2.6, .03*s, .12), (2.28, .29, .35, 2.6, 0, .12)][::-1], n=22, per=3, round=(.04, .10)); X = '+x' if s > 0 else '-x'
    win = rpoly([(-.12, 2.92), (.18, 2.94), (.22, 2.60), (.10, 2.44), (-.08, 2.48)], .05, 3)
    T = [ceramic(S, A, holes=[(win, X, .07)], grooves=[(curve([(-.5, 2.46), (.1, 2.38), (.6, 2.46)], 3), X), ([(.0, 3.4), (.0, 2.0)], '+y')], lines=[(grow(win, .035), X, True), ([(-.16, 3.4), (-.14, 2.75), (0, 2.42), (.14, 2.75), (.16, 3.4)], '+y')], lw=.024)]
    for k in range(4): T.append(nx.box((.03, .24-.02*k, .028), (S.side(.05, 2.86-.10*k, s)[0].x-s*.05, .05, 2.86-.10*k), M, .006, 1, rot=(0, s*20, 0)))
    T += [joint((0, 0, 3.35), .34, .62, 'x', M, D, 28, 8), nx.box((.30, .34, 1.15), (0, .10, 2.55), D, .04, 2), piston((s*.02, -.36, 3.05), (s*.0, -.20, 2.05), .060), piston((s*.36, -.05, 3.18), (s*.33, .10, 2.10), .045), hose([(-s*.30, -.20, 3.10), (-s*.42, -.22, 2.7), (-s*.30, -.02, 2.2)], .03)]
    thigh = shift(nx.join(T, 'thigh'), s*HIP[0]+s*.03)
    # shin
    S = Skin.blob([(1.72, .27, .33, 2.6, 0, .13), (1.45, .37, .45, 2.6, 0, .04), (1.05, .42, .50, 2.7, 0, -.02), (.70, .46, .54, 2.8, 0, -.02), (.56, .44, .52, 2.8, 0, -.02)][::-1], n=22, per=3, round=(0, .08))
    vent = rpoly([(-.20, 1.40), (.12, 1.44), (.20, 1.02), (.04, .80), (-.16, .84)], .05, 3)
    J = [ceramic(S, A, holes=[(vent, X, .08), (rpoly([(-.2, 1.5), (.2, 1.5), (.26, .9), (-.26, .9)], .05, 3), '-y', .10)], grooves=[([(-.9, .78), (.9, .78)], X), ([(-.9, .78), (.9, .78)], '+y'), ([(-.9, .78), (.9, .78)], '-x' if s > 0 else '+x')], lines=[(grow(vent, .035), X, True), ([(-.20, .56), (-.17, 1.1), (0, 1.42), (.17, 1.1), (.20, .56)], '+y')], lw=.024)]
    for k in range(5): z = 1.34-.10*k; J.append(nx.box((.03, .24, .026), (S.side(0, z, s)[0].x-s*.055, -.02, z), M, .006, 1, rot=(0, s*20, 0)))
    for x in (-.11, .11): J.append(piston((x, -.52, 1.42), (x, -.40, .55), .050))
    K = Skin.blob([(1.66, .22, .10, 3, 0, .50), (1.86, .28, .15, 3, 0, .48), (2.05, .20, .11, 3, 0, .44)], n=28, per=3, round=(.10, .12)); J.append(ceramic(K, C, lines=[([(0, 2.3), (0, 1.5)], '+y')], lw=.05)); J.append(bolt_row(K, [(-.17, 1.78), (.17, 1.78), (-.17, 1.98), (.17, 1.98)], '+y', .02))
    J += [joint((0, KNEE[1], KNEE[2]), .30, .66, 'x', M, D, 28, 8, 'armor_glow'), nx.box((.34, .36, .42), (0, .16, 1.76), D, .04, 2), nx.lathe([(.40, .60), (.36, .52), (.24, .46), (.24, .60)], 28, D)]
    shin = shift(nx.join(J, 'shin'), s*KNEE[0])
    # foot
    S = Skin.blob([(-.62, .30, .15, 3, 0, .20), (-.36, .41, .21, 3, 0, .25), (.05, .45, .25, 3, 0, .28), (.42, .49, .23, 3.2, 0, .27), (.86, .52, .17, 3.4, 0, .21)], 'y', 26, 3, round=(.10, .16))
    F = [ceramic(S, A, grooves=[([(-.9, .46), (.9, .46)], '+z'), ([(-.17, .46), (-.19, 1.4)], '+z'), ([(.17, .46), (.19, 1.4)], '+z'), ([(-.9, -.30), (.9, -.30)], '+z')], lines=[(curve([(-.48, .40), (-.24, .30), (0, .27), (.24, .30), (.48, .40)], 3), '+z')], lw=.03, w=.02)]
    F += [nx.extrude(rpoly([(-.36, -.72), (.36, -.72), (.50, -.1), (.57, .80), (.50, 1.02), (.22, 1.06), (.18, .60), (.14, 1.08), (-.14, 1.08), (-.18, .60), (-.22, 1.06), (-.50, 1.02), (-.57, .80), (-.50, -.1)], .05, 2), .09, 'rubber', .015, 'z', (0, 0, .045)), joint((0, -.02, ANK[2]), .19, .62, 'x', M, D, 24, 6), nx.box((.30, .34, .24), (0, -.02, .40), D, .03, 2)]
    for x in (-.35, 0, .35): F.append(nx.box((.30, .30, .20), (x, .98-abs(x)*.12, .19), C, .06, 3, taper=(.86, .62))); F.append(nx.box((.31, .05, .21), (x, .84-abs(x)*.12, .20), M, .015, 1))
    for x in (-.26, .26): F.append(piston((x*.9, .42, .42), (x*.8, .13, .70), .042))
    F.append(piston((0, -.46, .38), (0, -.30, .78), .05))
    foot = shift(nx.join(F, 'foot'), s*ANK[0]); return thigh, shin, foot

def arm(s):
    X, I = ('+x', '-x') if s > 0 else ('-x', '+x')
    P = Skin.blob([(5.10, .44, .66, 2.4, 0, 0), (5.35, .52, .74, 2.4, 0, 0), (5.65, .50, .72, 2.4, -.03*s, 0), (5.92, .36, .54, 2.3, -.07*s, 0)], n=22, per=3, round=(0, .16)); edge = [(-1.2, 5.24), (1.2, 5.24)]
    U = [shift(ceramic(P, A, holes=[(np.array(ell(.20, .20, 28))+(0, 5.52), X, .06)], grooves=[(edge, X), (curve([(-.5, 5.0), (-.38, 5.52), (0, 5.86), (.38, 5.52), (.5, 5.0)], 3), X)], lines=[(curve([(-.62, 5.10), (-.46, 5.56), (0, 5.95), (.46, 5.56), (.62, 5.10)], 3), X), ([(-2, 5.17), (2, 5.17)], X)], hollow=.07, w=.018), s*.20)]
    px = P.side(0, 5.52, s)[0].x+s*.20; U.append(shift(turn(nx.join([nx.lathe([(.19, -.05), (.20, .02), (.15, .035), (.13, .0), (0, .0)], 28, M, 'x'), nx.mask(nx.lathe([(.12, -.001), (.10, .02), (.06, .02), (.05, -.001)], 24, GL, 'x'), 1)], 'cap'), (0, 0, 0 if s > 0 else 180)), px-s*.03, 0, 5.52))
    U.append(shift(patch(P, strip([(-.10, 0), (.10, 0)], 'z', .40, 5.2, 9), C, .010, .03), s*.20))
    S = Skin.blob([(4.42, .23, .27, 2.8, 0, -.03), (4.75, .28, .33, 2.8, 0, 0), (5.10, .26, .30, 2.8, 0, 0)], n=22, per=3, round=(.05, .05))
    U += [shift(ceramic(S, A, grooves=[([(-.6, 4.66), (.6, 4.66)], X), ([(-.6, 4.66), (.6, 4.66)], '+y')], lines=[([(-.6, 4.60), (.6, 4.60)], X), ([(-.6, 4.60), (.6, 4.60)], '+y')], lw=.024), s*.24), nx.box((.26, .30, 1.2), (s*.24, -.02, 4.75), D, .04, 2), joint((-s*.02, 0, 5.42), .36, .40, 'x', M, D, 28, 0),
          piston((s*.24, .36, 5.10), (s*.27, .30, 4.02), .065), piston((s*.24, -.36, 5.10), (s*.27, -.38, 4.05), .065), hose([(s*.50, .14, 5.05), (s*.64, .20, 4.7), (s*.56, .12, 4.25)], .032)]
    up = shift(nx.join(U, 'upperarm'), s*SH[0])
    # forearm
    left = s < 0
    S = Skin.blob([(2.62, .40, .45, 2.9, 0, .06), (2.92, .51, .57, 2.9, 0, .06), (3.35, .56, .63, 2.8, 0, .04), (3.72, .49, .56, 2.7, 0, 0), (3.96, .36, .42, 2.6, 0, -.04)], n=22, per=3, round=(.03, .06))
    slot = rpoly([(-.24, 3.74), (.20, 3.74), (.30, 3.30), (.18, 2.98), (-.16, 2.98), (-.28, 3.36)], .06, 3)
    F = [ceramic(S, A, holes=[(slot, X, .10)], grooves=[([(-1, 3.86), (1, 3.86)], X), ([(-1, 3.86), (1, 3.86)], '+y'), ([(-1, 2.86), (1, 2.86)], X), ([(-1, 2.86), (1, 2.86)], '+y'), ([(-1, 2.86), (1, 2.86)], '-y')], lines=[(grow(slot, .045), X, True), (curve([(-.26, 2.90), (-.20, 3.4), (0, 3.80), (.20, 3.4), (.26, 2.90)], 3), '+y'), ([(-1, 2.80), (1, 2.80)], X), ([(-1, 2.80), (1, 2.80)], '+y'), ([(-1, 2.80), (1, 2.80)], '-y')], lw=.026, w=.018)]
    xs = S.side(0, 3.4, s)[0].x
    for y in (-.13, 0.02, .17): F.append(piston((xs-s*.045, y, 3.70), (xs-s*.045, y, 3.02), .048))
    F += [nx.box((.34, .36, .40), (0, -.05, 4.02), D, .04, 2), joint((0, EL[1], EL[2]), .30, .72, 'x', M, D, 28, 8, 'armor_glow'), nx.lathe([(.30, 2.70), (.33, 2.62), (.30, 2.56), (.2, 2.54)], 28, D, at=(0, .06, 0)), nx.mask(nx.lathe([(.325, 2.655), (.35, 2.64), (.35, 2.61), (.325, 2.60)], 28, M, at=(0, .06, 0)), 1), hose([(-s*.30, -.30, 3.95), (-s*.44, -.42, 3.6), (-s*.40, -.38, 3.0), (-s*.22, -.24, 2.70)], .035)]
    g = Skin.blob([(3.02, .26, .10, 3, 0, -.56), (3.40, .30, .16, 3, 0, -.59), (3.80, .22, .10, 3, 0, -.54)], n=24, per=3, round=(.08, .10)); F.append(ceramic(g, C, grooves=[([(-.5, 3.2), (.5, 3.2)], '-y'), ([(-.5, 3.6), (.5, 3.6)], '-y')])); F.append(bolt_row(g, [(0, 3.1), (0, 3.4), (0, 3.7)], '-y', .03))
    fore = shift(nx.join(F, 'forearm'), s*EL[0]); return up, fore

def finger(r, segs, w, mat=A):
    """Curled finger in the YZ plane: list of (y, z) knuckles."""
    o = []
    for i in range(len(segs)-1):
        a, b = Vector((0, *segs[i])), Vector((0, *segs[i+1])); d = b-a; L = d.length; q = nx.box((w, L*.86, r*1.7), (0, L*.52, r*.12), mat if i else mat, r*.35, 1, taper=(.86, .92)); q.data.transform(Matrix.Translation(a) @ frame(q, d, (0, d.z, -d.y))); o.append(q)
        o.append(nx.cyl(r*.80, w*1.10, 12, D if i else M, 'x', a)); o.append(nx.cyl(r*.42, w*1.20, 8, M, 'x', a))
    return nx.join(o, 'finger')

def fist():
    s = -1; o = [nx.box((.50, .56, .36), (0, .06, 2.33), D, .07, 3, taper=(.8, .8)), nx.cyl(.22, .16, 24, M, 'z', (0, .06, 2.50), bev=.02)]
    S = Skin.blob([(2.10, .10, .28, 3, -.27, .06), (2.32, .12, .33, 3, -.28, .06), (2.48, .08, .26, 3, -.25, .06)], n=24, per=3, round=(.06, .06)); o.append(ceramic(S, C, lines=[([(-.5, 2.30), (.6, 2.30)], '-x')], lw=.03))
    for i, y in enumerate((-.16, .06, .28)):   # knuckle row faces outward (-X), fingers curl towards the palm (+X)
        f = finger(.092, [(.0, 0), (-.04, -.26), (.22, -.40), (.36, -.24)], .195); f.data.transform(Matrix.Translation((-.20, y, 2.17)) @ Matrix.Rotation(-math.pi/2, 4, 'Z')); o.append(f)
    t = finger(.095, [(.10, 0), (.30, -.12), (.26, -.36)], .20); t.data.transform(Matrix.Translation((.14, .30, 2.36)) @ nx.euler((0, 0, -35))); o.append(t)
    h = nx.join(o, 'hand_l'); h.data.transform(Matrix.Translation((0, .06, 2.52)) @ nx.Matrix.Diagonal((1.22, 1.22, 1.22, 1)) @ Matrix.Translation((0, -.06, -2.52))); return shift(h, -WR[0])

def claw():
    """Right hand: two-finger manipulator folded beside the gatling."""
    o = [nx.box((.16, .34, .30), (.36, .06, 2.46), D, .04, 2)]
    for y in (-.10, .22): f = finger(.07, [(0, 0), (.10, -.28), (0, -.62)], .13); f.data.transform(Matrix.Translation((.42, y, 2.42)) @ Matrix.Rotation(-math.pi/2, 4, 'Z')); o.append(f)
    return shift(nx.join(o, 'hand_r'), WR[0]+.10)

def gatling():
    c = (0, .06, 0); G = [nx.lathe([(.18, 2.62), (.30, 2.58), (.32, 2.52), (.32, 2.36), (.29, 2.32), (.20, 2.30)], 32, D, at=c, smooth_angle=30), nx.mask(nx.lathe([(.32, 2.50), (.345, 2.485), (.345, 2.455), (.32, 2.44)], 32, M, at=c), 1)]
    for k in range(3): q = nx.sweep([(0, .30, 2.44), (0, .33, 2.2), (0, .31, 1.92)], [(-.07, -.02), (.07, -.02), (.05, .025), (-.05, .025)], A, up=(0, 1, 0), smooth_angle=30); q.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.radians(120*k+90), 4, 'Z')); G.append(q)
    G.append(nx.lathe([(.285, 1.98), (.33, 1.96), (.345, 1.92), (.33, 1.88), (.285, 1.86), (.275, 1.92), (.285, 1.98)], 36, M, at=c, smooth_angle=30))
    f = nx.join([nx.box((.24, .30, .40), (-.36, .02, 2.50), D, .04, 2), nx.lathe([(0, -.16), (.17, -.16), (.19, -.13), (.19, .13), (.17, .16), (0, .16)], 24, C, 'x', (-.44, .02, 2.70)), nx.mask(nx.lathe([(.19, -.05), (.202, -.04), (.202, .04), (.19, .05)], 24, M, 'x', (-.44, .02, 2.70)), 1)], 'feed'); G.append(f)
    B = [nx.lathe([(0, 2.34), (.26, 2.34), (.27, 2.30), (.27, 2.20), (.22, 2.16), (.09, 2.14), (.06, 1.4), (0, 1.4)], 28, 'gun_metal', at=c, smooth_angle=30)]
    for k in range(6):
        t = math.radians(60*k); p = (.17*math.cos(t), .06+.17*math.sin(t), 0); B.append(nx.lathe([(.040, 2.20), (.044, 2.0), (.044, 1.55), (.040, 1.50), (.052, 1.48), (.052, 1.34), (.045, 1.32), (.026, 1.32), (.024, 1.42), (0, 1.42)], 12, 'gun_metal', at=p, smooth_angle=30))
    for z in (2.0, 1.52): B.append(nx.lathe([(.05, z+.025), (.225, z+.025), (.235, z+.015), (.235, z-.015), (.225, z-.025), (.05, z-.025)], 30, M if z < 1.8 else D, at=c, smooth_angle=30))
    big = Matrix.Translation((WR[0], .06, 2.52)) @ nx.Matrix.Diagonal((1.3, 1.3, 1.12, 1)) @ Matrix.Translation((0, -.06, -2.52)); g, b = nx.join(G, 'gatling'), nx.join(B, 'barrels'); g.data.transform(big); b.data.transform(big); return g, b

def missile_pod(s):
    zc = 6.72; S = Skin.blob([(-.98, .28, .22, 3.4, 0, zc), (-.80, .38, .30, 3.6, 0, zc), (.10, .42, .33, 4, 0, zc), (.34, .41, .32, 4, 0, zc)], 'y', 28, 2, round=(.08, 0)); X = '+x' if s > 0 else '-x'
    face = rpoly([(-.35, zc-.26), (.35, zc-.26), (.35, zc+.26), (-.35, zc+.26)], .07, 3)
    o = [ceramic(S, A, holes=[(face, '+y', .16)], grooves=[([(.10, 9), (.10, 3)], X), ([(-.62, 9), (-.62, 3)], X), ([(-2, .10), (2, .10)], '+z'), ([(-2, -.62), (2, -.62)], '+z')], lines=[([(.17, 9), (.17, 3)], X), ([(-2, .17), (2, .17)], '+z'), (curve([(.02, zc+.02), (-.3, zc+.06), (-.56, zc-.05)], 3), X)], lw=.026)]
    for i in range(3):
        for j in range(2):
            c = (-.225+.225*i, 0, zc-.115+.23*j); o.append(nx.lathe([(.104, .16), (.104, .25), (.088, .25), (.086, .10), (0, .10)], 12, M, 'y', c)); o.append(nx.lathe([(.078, .10), (.074, .17), (.045, .22), (0, .235)], 10, C, 'y', c))
    o += [nx.box((.22, .40, .36), (0, -.28, zc-.42), D, .04, 2), joint((0, -.28, zc-.36), .15, .56, 'x', M, D, 20, 0), hose([(-s*.20, -.90, zc-.10), (-s*.34, -1.06, zc-.3), (-s*.30, -.86, zc-.66)], .035)]
    L = Skin.blob([(.345, .41, .32, 4, 0, zc), (.40, .40, .31, 4, 0, zc)], 'y', 40, 2, round=(0, .06)); l = [ceramic(L, C, lines=[(rpoly([(-.27, zc-.18), (.27, zc-.18), (.27, zc+.18), (-.27, zc+.18)], .06, 3), '+y', True)], lw=.02), nx.cyl(.028, .5, 12, M, 'x', (0, .36, zc+.33), bev=.005)]
    l.append(patch(L, strip([(0, zc-.18), (0, zc+.18)], 'y', .02, 0, FAR), M, .008, .02, 1))
    x = s*1.22; return shift(nx.join(o, 'pod'), x), shift(nx.join(l, 'lid'), x), (x, .36, zc+.33)

SHARED = {}
def build():
    m = nx.Model('colossus'); L = lambda *a, **k: add_lod(m, *a, **k)
    L(pelvis(), 'pelvis', None, (0, 0, 3.5), .22, .08); t, h = torso(); L(t, 'torso', 'pelvis', (0, 0, 3.8), .20, .08); L(head(), 'head', 'torso', (0, .10, 6.25), .22, .05); L(h, 'cockpit_hatch', 'torso', (0, 1.10, 5.95), .25, .06)
    for s, n in ((-1, 'l'), (1, 'r')):
        up, fo = arm(s); L(up, 'upperarm_'+n, 'torso', (s*SH[0], 0, SH[2]), .20, .08); L(fo, 'forearm_'+n, 'upperarm_'+n, (s*EL[0], EL[1], EL[2]), .20, .08)
        th, sh, fo = leg(s); L(th, 'thigh_'+n, 'pelvis', (s*HIP[0], 0, HIP[2]), .20, .08); L(sh, 'shin_'+n, 'thigh_'+n, (s*KNEE[0], KNEE[1], KNEE[2]), .20, .08); L(fo, 'foot_'+n, 'shin_'+n, (s*ANK[0], ANK[1], ANK[2]), .20, .08)
        p, l, hp = missile_pod(s); L(p, 'pod_'+n, 'torso', (s*1.22, -.28, 6.36), .20, .06); L(l, 'lid_'+n, 'pod_'+n, hp, .3, .05)
    L(fist(), 'hand_l', 'forearm_l', (-WR[0], WR[1], WR[2]), .22, .05); L(claw(), 'hand_r', 'forearm_r', (WR[0]+.46, WR[1], WR[2]), .25, .05); g, b = gatling(); L(g, 'gatling', 'forearm_r', (WR[0], WR[1], WR[2]), .22, .05); L(b, 'barrels', 'gatling', (WR[0], WR[1], 2.3), .22, .05, rot=(-90, 0, 0))
    col = lambda sz, at, n, p, tp=None: m.add(nx.box(sz, at, taper=tp, name='col_'), 'col_'+n, p, collider='convex')
    col((2.7, 2.3, 2.3), (0, .08, 5.1), 'torso', 'torso', (.8, .8)); col((1.3, 1.1, .7), (0, 0, 3.45), 'pelvis', 'pelvis')
    for s, n in ((-1, 'l'), (1, 'r')): col((.95, 1.15, 1.45), (s*2.08, .02, 3.35), 'forearm_'+n, 'forearm_'+n); col((.8, .95, 1.2), (s*.84, .10, 2.65), 'thigh_'+n, 'thigh_'+n); col((.92, 1.05, 1.2), (s*.88, 0, 1.15), 'shin_'+n, 'shin_'+n); col((.95, 1.6, .42), (s*.92, .17, .22), 'foot_'+n, 'foot_'+n); col((1.05, 1.4, 1.1), (s*2.0, 0, 5.5), 'upperarm_'+n, 'upperarm_'+n)
    for n, at, p, r in (('muzzle_r', (WR[0], .06, 1.17), 'barrels', (-90, 0, 0)), ('missile_l', (-1.22, .55, 6.72), 'pod_l', (0, 0, 0)), ('missile_r', (1.22, .55, 6.72), 'pod_r', (0, 0, 0)), ('seat', (0, .06, 5.06), 'torso', (0, 0, 0)), ('exit_l', (-2.4, 1.6, 0), None, (0, 0, 0)), ('cam', (0, 0, 6.3), 'torso', (0, 0, 0)),
                        ('thruster_l', (-.72, -1.55, 4.42), 'torso', (-114, 0, 0)), ('thruster_r', (.72, -1.55, 4.42), 'torso', (-114, 0, 0)), ('foot_l_ground', (-ANK[0], .1, 0), 'foot_l', (0, 0, 0)), ('foot_r_ground', (ANK[0], .1, 0), 'foot_r', (0, 0, 0)), ('fist_l', (-WR[0]-.1, .06, 1.9), 'hand_l', (0, 0, 0))): m.socket(n, at, p, r)
    return m

if __name__ == '__main__':
    nx.reset(); m = build(); m.nodes and print('tris', m.tris(0), 'lod1', m.tris(1)); print('; '.join(f"{n['name']} {count(n['ob'])}" for n in m.nodes if n['ob'] and 'lod1' not in n['name'] and 'col_' not in n['name']))
    if 'x' in sys.argv: m.export('vehicles', ao_dist=1.2, ao_rays=24)
    show('colossus', 'final' in sys.argv, ((32, 8), (150, 12), (12, 5, (0, .5, 5), 7), (172, 12, (0, 0, 5), 7)) if 'close' in sys.argv else ((32, 8), (150, 12)), (0, 0, 3.45), 15.5, (800, 900))
