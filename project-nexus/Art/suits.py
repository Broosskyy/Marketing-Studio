"""Exosuits built from plates fitted to the body field. Node names: <bone>__<slot>_<piece>. Slots: helmet, visor, chest, shoulder, arm, hand, belt, leg, boot, back, wing, weapon."""
import sys, numpy as np, nx
from sdf import *
import body as B
from body import W, E, A, FD, UD, K, F, T

P_, S_, D_, M_, G_, C_ = 'armor_primary', 'armor_secondary', 'armor_dark', 'armor_metal', 'armor_glow', 'armor_core'
Q = 1.0
def part(node, f, lo, hi, h, tris, mt):
    try: return mesh('part', f, lo, hi, h if Q > .5 else h*1.35, max(int(tris*.62*Q), 60), mt)
    except AssertionError: print('Error EMPTY', node, mt)
class Suit:
    def __init__(s, name): s.name = name; s.m = nx.Model(name); s.m.bones = B.BONES; s.w = {}; s.obs = []
    def add(s, ob, bone, node, side=0):
        """side 1: ob is the right part, a mirrored left part is added too."""
        if side:
            l = nx.mirror(ob); s._put(ob, bone+'_r' if bone+'_r' in B.INDEX else bone, node+'_r'); s._put(l, bone+'_l' if bone+'_l' in B.INDEX else bone, node+'_l')
        else: s._put(ob, bone, node)
    def _put(s, ob, bone, node): n = bone+'__'+node; ob.name = n; s.m.add(ob, n, pivot=B.HEAD[bone])
    def plate(s, node, bone, base, region, lo, hi, inner=.010, outer=.026, mat=P_, trim=M_, line=None, inset=.016, groove=None, side=0, h=.0032, tris=1600, k=.008, detail=None, soft=.005):
        """A shell of the body field cut by region, with raised trim on the rim, an engraved line and optional extra cuts."""
        f0 = lambda p: smax(shell(base(p), inner, outer, soft), region(p), k)
        def f(p):
            d = f0(p); R = region(p)
            if line: d = smax(d, -np.maximum(np.abs(R+inset)-.0026, outer-.005-base(p)), .0015)
            if groove: d = smax(d, -np.maximum(np.abs(groove(p))-.0016, outer-.004-base(p)), .0015)
            if detail: d = detail(p, d)
            return d
        o = [part(node, f, lo, hi, h, tris, mat)]
        if trim: t = part(node, lambda p: smax(shell(base(p), outer-.007, outer+.0032, .002), np.abs(region(p)+.0045)-.0045, .002), lo, hi, min(h, .0028), int(tris*.8), trim); o.append(t)
        if line: g = part(node, lambda p: np.maximum(shell(base(p), outer-.006, outer-.0026, .001), np.abs(region(p)+inset)-.0017), lo, hi, .0018, int(tris*.5), line); g and nx.mask(g, 1); o.append(g)
        ob = nx.join(o); s.add(ob, bone, node, side); return ob
    def solid(s, node, bone, parts, side=0):
        """parts: (field, lo, hi, material, tris[, h])"""
        o = []
        for q in parts:
            f, lo, hi, mt, tr = q[:5]; x = part(node, f, lo, hi, q[5] if len(q) > 5 else .003, tr, mt)
            if x and mt in (G_, C_): nx.mask(x, 1)
            o.append(x)
        s.add(nx.join(o), bone, node, side)

torso = lambda p: smin(B.torso(sym(p)), B.deltoid(sym(p)), .05)
trunk = lambda p: smin(B.torso(sym(p)), B.legs(sym(p)), .045)
upper = lambda p: smin(B.deltoid(p), B.upperarm(p), .035)
def AX(p, o, d): return (p-o)@d
def inter(*r):
    d = r[0]
    for x in r[1:]: d = smax(d, x, .014)
    return d

def undersuit(s):
    def f(p):
        q = sym(p); d = B.body(p)-.004
        a = np.abs(((q[..., 2]*1.0) % .016)-.008)-.0015; ab = np.maximum(np.abs(q[..., 2]-1.13)-.075, np.abs(q[..., 0])-.10); d = d+.0022*np.clip(-a/.0015, 0, 1)*np.clip(-ab/.01, 0, 1)
        return d
    o = mesh('undersuit', f, (-.52, -.2, .06), (.52, .2, 1.60), .0045, int(20000*Q), 'undersuit'); h = mesh('hands', lambda p: B.hand(p)-.004, (.42, -.09, .8), (.68, .13, 1.06), .0024, int(3600*Q), 'undersuit', mirror_x=True); b = mesh('feet', lambda p: B.foot(p)-.006, (.03, -.14, -.01), (.2, .22, .16), .004, int(1200*Q), 'undersuit', mirror_x=True)
    for x in (o, h, b): s.w[x.name] = B.weights(verts(x)); s.m.add(x, x.name)

def helmet(s, fin=1.0, brow=0.0, heavy=0.0):
    he = lambda p: smin(ellipsoid(sym(p), (0, -.010, 1.702), (.0775+.012*heavy, .102, .098)), smin(ellipsoid(sym(p), (0, .018, 1.640), (.058+.016*heavy, .080, .072)), cone(sym(p), (.030, .040, 1.60), (.0, .078, 1.585), .026+.012*heavy, .017), .03), .035)
    # visor opening: a swept wing shape
    vz = lambda p: np.abs(p[..., 2]-(1.664+(.30-.45*heavy)*sym(p)[..., 0]))-(.0165-.05*np.clip(sym(p)[..., 0]-.03, 0, .1)+.004*heavy)
    vis = lambda p: smax(vz(p), .024-p[..., 1], .006)
    split = lambda p: p[..., 1]-(.012+.35*(p[..., 2]-1.66))          # face half in front of the split
    crest = lambda p: smax(shell(he(p), .012, .022+.030*np.clip((.05-p[..., 1])/.14, 0, 1)*(1-heavy*.6), .003), np.maximum(np.abs(p[..., 0])-(.0085+.010*heavy), 1.705-p[..., 2]+.5*np.clip(p[..., 1], 0, 1)), .004)
    ear = lambda p: cylinder(sym(p), (.070, -.012, 1.675), (.0925, -.012, 1.675), .029, .006)
    s.plate('helmet_shell', 'head', he, lambda p: inter(split(p)+.0015, 1.555-p[..., 2]), (-.13, -.15, 1.53), (.13, .13, 1.84), .008, .022, P_, None, None, groove=lambda p: np.minimum(np.abs(sym(p)[..., 0]-.036-.10*np.clip(p[..., 2]-1.70, 0, 1)), 1), h=.0026, tris=5200, k=.004)
    s.plate('helmet_face', 'head', he, lambda p: inter(-split(p)+.0015, -vis(p)-.0, 1.566+.3*np.clip(.05-p[..., 1], 0, .1)-p[..., 2]), (-.12, -.02, 1.54), (.12, .14, 1.84), .008, .023, P_, None, None, groove=lambda p: np.minimum(np.abs(sym(p)[..., 0]-.020-.45*np.clip(1.64-p[..., 2], 0, 1))+np.where(p[..., 2] > 1.645, 1, 0), 1), h=.0024, tris=5600, k=.004)
    s.solid('visor_glass', 'head', [(lambda p: smax(shell(he(p), .006, .0165, .002), vis(p)-.004, .003), (-.1, .0, 1.62), (.1, .12, 1.72), 'visor', 1800, .0024),
        (lambda p: smax(shell(he(p), .014, .0255, .002), np.abs(vis(p)-.0005)-.0030, .002), (-.11, .0, 1.61), (.11, .13, 1.73), M_, 2600, .0021)])
    s.solid('helmet_crest', 'head', [(lambda p: crest(p), (-.03, -.20, 1.62), (.03, .13, 1.88), S_, 2200, .0026), (lambda p: np.minimum(ear(p), 1), (-.12, -.06, 1.62), (.12, .04, 1.73), D_, 2200, .0026), (lambda p: torus(sym(p), (.0925, -.012, 1.675), .018, .0035, 0), (-.12, -.05, 1.64), (.12, .03, 1.71), M_, 1600, .0022), (lambda p: cylinder(sym(p), (.091, -.012, 1.675), (.0955, -.012, 1.675), .010, .001), (-.12, -.05, 1.64), (.12, .03, 1.71), G_, 700, .0022),
        (lambda p: smax(shell(he(p), .018, .0275, .002), np.abs(p[..., 2]-1.592)-.007, .002), (-.13, -.15, 1.56), (.13, .13, 1.62), D_, 2200, .0026)])
    if fin > .5: s.solid('helmet_fins', 'head', [(lambda p: box(p, (.0985, -.064, 1.718), (.0042, .060, .013), .003, (-24, 0, 7)), (.08, -.15, 1.67), (.14, .02, 1.80), P_, 700, .0024), (lambda p: box(p, (.0985, -.066, 1.7035), (.0030, .052, .0020), .001, (-24, 0, 7)), (.08, -.15, 1.66), (.14, .02, 1.79), G_, 400, .0018)], 1)

def halcyon():
    s = Suit('halcyon'); undersuit(s); helmet(s)
    x = lambda p: np.abs(p[..., 0]); y = lambda p: p[..., 1]; z = lambda p: p[..., 2]
    core = (0, .118, 1.355)
    # chest: two swept breast shells around the core, upper yoke, ribs, segmented abdomen
    s.plate('chest_breast', 'chest', torso, lambda p: inter(.008-x(p)-0*z(p), -(y(p)-.012), 1.232+.55*np.clip(.10-x(p), 0, .1)*0+.40*x(p)*.6-z(p), z(p)-(1.468-.30*np.clip(.09-x(p), 0, .1)), x(p)-.150, .046-length(p[..., [0, 2]]-V(0, 1.355))), (-.2, -.02, 1.18), (.2, .19, 1.52), .012, .036, P_, M_, G_, .017, tris=5600, h=.003)
    s.plate('chest_yoke', 'chest', torso, lambda p: inter(-(y(p)+.10), 1.462-.2*x(p)-z(p), x(p)-.135, .072-length((p-V(0, -.018, 1.49))*V(1, 1, .4)), z(p)-1.53), (-.18, -.12, 1.42), (.18, .12, 1.55), .012, .034, S_, M_, None, tris=3000)
    s.plate('chest_ribs', 'chest', torso, lambda p: inter(-(x(p)-.082), np.abs(y(p)-.005)-.062, z(p)-1.292, 1.175-z(p), np.abs(((z(p)+.45*y(p)) % .034)-.017)-.0125), (-.2, -.1, 1.15), (.2, .11, 1.32), .006, .020, D_, None, None, tris=3600, h=.0028, k=.004)
    for i, (a, b, w) in enumerate(((1.236, 1.182, .088), (1.176, 1.124, .078), (1.118, 1.066, .072))):
        s.plate(f'belt_abs{i}', 'spine', trunk, lambda p, a=a, b=b, w=w: inter(-(y(p)-.02), x(p)-w, z(p)-a-.25*x(p), b+.25*x(p)-z(p)), (-.13, 0, 1.03), (.13, .16, 1.28), .008, .022+.002*i, P_ if i != 1 else S_, None, None, groove=lambda p: x(p), tris=900, h=.003)
    s.solid('chest_core', 'chest', [(lambda p: np.maximum(cylinder(p, (0, .07, 1.355), (0, .137, 1.355), .043, .008), -cylinder(p, (0, .125, 1.355), (0, .16, 1.355), .029, .003)), (-.06, .05, 1.29), (.06, .15, 1.42), D_, 2200), (lambda p: torus(p, (0, .137, 1.355), .036, .0052, 1), (-.06, .1, 1.29), (.06, .16, 1.42), M_, 1600, .0022), (lambda p: ellipsoid(p, (0, .126, 1.355), (.027, .012, .027)), (-.05, .1, 1.31), (.05, .15, 1.40), C_, 800, .0024),
        (lambda p: np.maximum(np.min([box(p, (0, .139, 1.355), (.030, .0035, .0028), .0015, (0, r, 0)) for r in (0, 60, 120)], 0), .010-length((p-V(0, .139, 1.355))[..., [0, 2]])), (-.05, .12, 1.31), (.05, .15, 1.40), M_, 900, .0018)])
    # back
    s.plate('back_plate', 'chest', torso, lambda p: inter(y(p)+.03, x(p)-.128-.12*(z(p)-1.3), z(p)-1.468, 1.215+.35*x(p)-z(p)), (-.2, -.2, 1.17), (.2, 0, 1.5), .012, .032, P_, M_, G_, .02, tris=3600)
    for i in range(4): s.solid(f'back_spine{i}', 'spine' if i > 1 else 'chest', [(lambda p, i=i: smin(box(p, (0, -.118-.006*(i == 0)+.012*(i == 2)+.012*(i == 3), 1.262-.052*i), (.024-.002*i, .018, .020), .007), box(p, (0, -.134+.012*(i > 1), 1.262-.052*i), (.010, .016, .013), .005), .006), (-.05, -.18, 1.05), (.05, -.06, 1.31), D_ if i % 2 else M_, 500)])
    def pack(p): q = sym(p); return smin(box(q, (.0, -.168, 1.375), (.050, .034, .085), .024), box(q, (.072, -.172, 1.37), (.030, .036, .075), .022, (0, 6, 14)), .012)
    s.solid('back_pack', 'chest', [(lambda p: smax(pack(p), .0016-np.abs(p[..., 2]-1.405), .002), (-.13, -.24, 1.27), (.13, -.1, 1.48), P_, 4200), (lambda p: np.maximum(box(sym(p), (.028, -.2055, 1.345), (.0030, .004, .045), .0015), -1), (-.05, -.22, 1.28), (.05, -.19, 1.41), G_, 500, .002)])
    noz = lambda p, r, t: np.maximum(cylinder(p, (.074, -.178, 1.305), (.084, -.200, 1.225), r, .004), -cylinder(p, (.0785, -.188, 1.268), (.088, -.209, 1.19), r-t, .002))
    s.solid('back_nozzle', 'chest', [(lambda p: noz(p, .032, .007), (.02, -.26, 1.18), (.14, -.12, 1.34), D_, 1800), (lambda p: smax(shell(cylinder(p, (.074, -.178, 1.305), (.084, -.200, 1.225), .032), -.001, .005, .002), np.abs((p-V(.083, -.198, 1.236))@V(.125, -.27, -.95))-.007, .002), (.02, -.26, 1.18), (.14, -.12, 1.34), M_, 1300), (lambda p: cylinder(p, (.080, -.1915, 1.258), (.081, -.194, 1.250), .023, .001), (.02, -.26, 1.18), (.14, -.12, 1.34), G_, 400)], 1)
    # shoulders: three lamellae
    sh = lambda p: smin(ellipsoid(p, (.188, -.012, 1.442), (.068, .072, .070), (0, -25, 0)), upper(p)-.004, .03)
    s.plate('shoulder_cap', 'arm', sh, lambda p: inter(-AX(p, V(.168, 0, 1.445), V(.55, 0, .84))+.0, AX(p, V(.245, 0, 1.420), V(.80, 0, -.60))), (.10, -.12, 1.36), (.32, .10, 1.56), .012, .030, P_, M_, G_, .016, side=1, tris=2600)
    s.plate('shoulder_lame1', 'arm', sh, lambda p: inter(-AX(p, V(.232, 0, 1.425), V(.80, 0, -.60)), AX(p, V(.262, 0, 1.392), V(.70, 0, -.714)), -AX(p, V(.20, 0, 1.36), V(.8, 0, .6))), (.12, -.12, 1.30), (.34, .10, 1.52), .008, .024, S_, None, None, side=1, tris=1400)
    s.plate('shoulder_lame2', 'arm', upper, lambda p: inter(-AX(p, A+UD*.085, UD), AX(p, A+UD*.150, UD), -(p-(A+UD*.1))@V(.8, 0, .6)-.028), (.16, -.12, 1.24), (.36, .10, 1.42), .008, .022, D_, None, G_, .012, side=1, tris=1400)
    # gauntlets
    s.plate('arm_elbow', 'fore', lambda p: smin(B.forearm(p), B.upperarm(p), .03), lambda p: inter(length(p-E)-.066, (p-E)@V(-.25, 1, 0)+.004), (.25, -.12, 1.12), (.43, .06, 1.31), .006, .022, M_, None, None, side=1, tris=900)
    ga = lambda p: B.forearm(p)-.010*np.clip(AX(p, E, FD)/.25, 0, 1)
    s.plate('arm_gauntlet', 'fore', ga, lambda p: inter(-AX(p, E+FD*.055, FD), AX(p, W-FD*.018, FD)), (.33, -.10, .98), (.54, .10, 1.22), .008, .027, P_, M_, None, groove=lambda p: (p-E)@B.HX-.0, side=1, tris=3000)
    s.solid('arm_module', 'fore', [(lambda p: smin(box((p-(E+FD*.145)) @ np.stack([B.HX, V(0, 1, 0), FD], 1).astype(np.float32), (.052, 0, 0), (.013, .021, .066), .008), box((p-(E+FD*.10)) @ np.stack([B.HX, V(0, 1, 0), FD], 1).astype(np.float32), (.060, 0, 0), (.010, .013, .030), .006), .006), (.33, -.08, .98), (.56, .08, 1.26), S_, 1500), (lambda p: box((p-(E+FD*.165)) @ np.stack([B.HX, V(0, 1, 0), FD], 1).astype(np.float32), (.0655, 0, 0), (.0022, .004, .034), .001), (.33, -.08, .98), (.56, .08, 1.26), G_, 400, .002),
        (lambda p: np.maximum(cylinder(p, E+FD*.205+B.HX*.052, E+FD*.232+B.HX*.052, .0125, .002), -cylinder(p, E+FD*.215+B.HX*.052, E+FD*.25+B.HX*.052, .0075)), (.36, -.06, .96), (.58, .06, 1.16), M_, 700, .0024)], 1)
    hq = lambda p: np.stack([(p-W)@FD, p[..., 1], (p-W)@B.HX], -1)
    s.solid('hand_back', 'hand', [(lambda p: smax(box(hq(p), (.052, .003, .017), (.036, .034, .0065), .005), .0012-np.abs(np.abs(hq(p)[..., 1])-.012), .001), (.44, -.08, .85), (.62, .1, 1.06), P_, 900, .0024), (lambda p: np.min([box(hq(p), (.094, yy, .0125), (.008, .0085, .0055), .003) for yy in (.031, .0105, -.0105, -.031)], 0), (.44, -.08, .85), (.64, .1, 1.06), M_, 900, .0022)], 1)
    # hips and legs
    s.plate('belt_ring', 'hips', trunk, lambda p: np.abs(z(p)-1.040-.10*y(p))-.017, (-.22, -.2, .98), (.22, .2, 1.1), .010, .027, D_, M_, None, tris=3600)
    s.solid('belt_clasp', 'hips', [(lambda p: smin(box(p, (0, .116, 1.045), (.030, .014, .024), .010), box(p, (0, .120, 1.045), (.052, .008, .011), .006), .006), (-.08, .08, 1.0), (.08, .15, 1.09), M_, 900), (lambda p: box(p, (0, .131, 1.045), (.014, .003, .0055), .002), (-.03, .11, 1.02), (.03, .15, 1.07), C_, 300, .0022)])
    s.plate('belt_codpiece', 'hips', trunk, lambda p: inter(-(y(p)-.02), x(p)-.058+.42*np.clip(1.01-z(p), 0, 1), z(p)-1.012, .885-z(p)), (-.1, 0, .85), (.1, .17, 1.04), .008, .024, P_, None, None, groove=lambda p: x(p)-.018, tris=1100)
    s.plate('belt_tasset', 'hips', lambda p: trunk(p), lambda p: inter(-(p[..., 0]-.072-.10*np.abs(p[..., 1])), z(p)-1.018, .868+.6*np.abs(p[..., 1]+.0)-z(p), np.abs(p[..., 1])-.092), (.05, -.14, .84), (.25, .14, 1.05), .014, .029, P_, M_, None, groove=lambda p: z(p)-.955, side=1, tris=2200)
    th = lambda p: B.thigh(p)
    s.plate('leg_cuisse', 'thigh', th, lambda p: inter(z(p)-(.880-1.1*np.clip(.115-p[..., 0], 0, .1)), .640+.5*np.abs(p[..., 0]-.115)-z(p), -(p[..., 1]+.004+.75*(p[..., 0]-.10)), .062-p[..., 0]), (.0, -.12, .56), (.22, .16, .93), .008, .023, P_, M_, None, groove=lambda p: z(p)-.70-.4*(p[..., 0]-.1), side=1, tris=2600)
    s.plate('leg_ham', 'thigh', th, lambda p: inter(z(p)-.82, .62-z(p), (p[..., 1]+.030+.75*(p[..., 0]-.10)), .07-p[..., 0]), (.0, -.14, .56), (.22, .06, .84), .008, .021, D_, None, None, groove=lambda p: np.abs(((z(p)) % .05)-.025), side=1, tris=1400)
    kn = lambda p: smin(B.shin(p), B.thigh(p), .03)
    s.plate('leg_knee', 'shin', kn, lambda p: inter(length((p-K-V(.0, .07, .004))*V(1, .6, .78))-.060, -(p[..., 1]-.02)), (.02, .0, .42), (.19, .16, .61), .016, .040, S_, M_, None, side=1, tris=1700)
    gr = lambda p: B.shin(p)-.008*np.clip((.36-p[..., 2])/.25, 0, 1)
    s.plate('leg_greave', 'shin', gr, lambda p: inter(z(p)-(.452+.0*p[..., 1]), .125-z(p), -(p[..., 1]+.020)), (.02, -.08, .09), (.2, .14, .48), .007, .025, P_, M_, G_, .019, side=1, tris=2800)
    s.plate('leg_calf', 'shin', gr, lambda p: inter(z(p)-.440, .150-z(p), (p[..., 1]+.026)), (.02, -.14, .12), (.2, .02, .47), .008, .028, S_, None, None, groove=lambda p: p[..., 0]-.108, side=1, tris=1700)
    s.solid('leg_vent', 'shin', [(lambda p: np.maximum(cylinder(p, (.108, -.100, .345), (.109, -.118, .245), .021, .006), -cylinder(p, (.109, -.113, .275), (.110, -.125, .21), .014)), (.07, -.17, .2), (.15, -.05, .39), D_, 1000), (lambda p: cylinder(p, (.1087, -.111, .286), (.1087, -.1115, .281), .0145), (.07, -.17, .2), (.15, -.05, .39), G_, 300)], 1)
    ft = lambda p: smin(B.foot(p), B.shin(p), .02)
    s.plate('boot_upper', 'foot', ft, lambda p: inter(z(p)-.150-.35*np.clip(-p[..., 1], 0, .1), .012-z(p), p[..., 1]-.075), (.03, -.15, -.02), (.2, .14, .22), .008, .024, P_, M_, None, groove=lambda p: z(p)-.052, side=1, tris=2600)
    s.plate('boot_toe', 'toe', lambda p: B.foot(p), lambda p: inter(-(p[..., 1]-.080), .008-z(p)), (.04, .05, -.02), (.2, .24, .1), .005, .017, P_, None, None, groove=lambda p: p[..., 1]-.125, side=1, tris=1000)
    s.solid('boot_sole', 'foot', [(lambda p: np.maximum(np.minimum(cone(p*V(1, 1, 0), (.110, -.06, 0), (.110, -.04, 0), .050, .050), cone(p*V(1, 1, 0), (.110, -.04, 0), (.116, .06, 0), .046, .050)), np.maximum(np.abs(z(p)-.004)-.012, p[..., 1]-.078)), (.03, -.14, -.02), (.2, .12, .03), D_, 700), (lambda p: np.maximum(cylinder(p, (.111, -.02, -.012), (.111, -.02, .004), .020, .002), -1), (.07, -.06, -.02), (.15, .03, .02), G_, 300)], 1)
    # wings: three ceramic feathers per side, folded pose is applied by the game
    for i in range(3):
        L = (.78, .66, .50)[i]; a = np.radians((38, 12, -14)[i]); d = V(np.cos(a), -.30, np.sin(a)); d /= np.linalg.norm(d); n = np.cross(d, V(0, 1, 0)); n /= np.linalg.norm(n); u = np.cross(n, d); O = V(.085, -.195, 1.40-.035*i); R = np.stack([d, n, u], 1).astype(np.float32)
        def bl(p, L=L, O=O, R=R): q = (p-O)@R; t = np.clip(q[..., 0]/L, 0, 1); w = .046*(1-t**2.2*.86)*(.45+.55*np.clip(t*5, 0, 1)); return smax(smax(np.abs(q[..., 1]+.030*t*t)-w, np.abs(q[..., 2])-.0075*(1-.6*t), .004), np.maximum(-q[..., 0], q[..., 0]-L), .004)*.85
        def ed(p, L=L, O=O, R=R): q = (p-O)@R; t = np.clip(q[..., 0]/L, 0, 1); w = .046*(1-t**2.2*.86)*(.45+.55*np.clip(t*5, 0, 1)); return np.maximum(np.maximum(np.abs(np.abs(q[..., 1]+.030*t*t+.0)-w*(.70))-.0017, np.abs(q[..., 2])-.0095*(1-.55*t)), np.maximum(.09-q[..., 0], q[..., 0]-L*.93))
        e = O+d*L; lo, hi = np.minimum(O, e)-.09, np.maximum(O, e)+.09
        o = [part('wing', bl, lo, hi, .0036, 2600, (P_, S_, P_)[i]), nx.mask(part('edge', ed, lo, hi, .0024, 1000, G_), 1), part('joint', lambda p, O=O: cylinder(p, O-V(0, .018, 0), O+V(0, .018, 0), .021, .005), O-.04, O+.04, .003, 900, M_)]
        ob = nx.join(o)
        lft = nx.mirror(ob); s.m.add(ob, f'chest__wing_{i}_r', pivot=O); s.m.add(lft, f'chest__wing_{i}_l', pivot=O*V(-1, 1, 1))
    # overdrive hardware: shoulder cannons and forearm blades
    R0 = V(.115, -.150, 1.545)
    can = lambda p: smin(box(p, R0+V(0, .02, 0), (.026, .070, .024), .010), cylinder(p, R0+V(0, .05, 0), R0+V(0, .205, 0), .015, .003), .008)
    s.solid('weapon_cannon', 'chest', [(lambda p: np.maximum(can(p), -cylinder(p, R0+V(0, .17, 0), R0+V(0, .24, 0), .009)), (.06, -.25, 1.49), (.17, .09, 1.60), P_, 1900), (lambda p: np.min([torus(p, R0+V(0, yy, 0), .0155, .0038, 1) for yy in (.095, .125, .155)], 0), (.08, -.08, 1.51), (.15, .03, 1.58), M_, 1300, .0024), (lambda p: cylinder(p, R0+V(0, .172, 0), R0+V(0, .180, 0), .0085), (.09, .0, 1.52), (.14, .05, 1.57), G_, 200, .002), (lambda p: cone(p, (.095, -.170, 1.44), R0+V(0, -.02, -.01), .013, .013), (.06, -.22, 1.4), (.15, -.1, 1.56), D_, 500)], 1)
    Z = np.stack([B.HX, V(0, 1, 0), FD], 1).astype(np.float32)
    def fb(p): q = (p-(E+FD*.10))@Z; t = np.clip(q[..., 2]/.34, 0, 1); return smax(smax(np.abs(q[..., 0]-.070)-.0032*(1-.5*t), np.abs(q[..., 1]-.006+.030*t*t)-.022*(1-t**3*.95), .002), np.abs(q[..., 2]-.17)-.17, .003)
    s.solid('weapon_blade', 'fore', [(fb, (.36, -.08, .78), (.70, .08, 1.22), M_, 1000, .0026), (lambda p: np.maximum(fb(p)-.0014, np.abs(((p-(E+FD*.10))@Z)[..., 1]+.012+.018*np.clip(((p-(E+FD*.10))@Z)[..., 2]/.34, 0, 1))-.004), (.36, -.08, .78), (.70, .08, 1.22), G_, 700, .0022)], 1)
    return s

def basalt():
    """Heavy siege suit: slab plates, buried head, reactor hump, hydraulic arms."""
    s = Suit('basalt'); undersuit(s); helmet(s, fin=0, heavy=1)
    x = lambda p: np.abs(p[..., 0]); z = lambda p: p[..., 2]
    big = lambda p: smin(torso(p), box(sym(p), (0, .010, 1.36), (.165, .105, .115), .06), .05)
    s.plate('chest_slab', 'chest', big, lambda p: inter(-(p[..., 1]-.0), 1.215+.25*x(p)-z(p), z(p)-1.478+.25*np.clip(.1-x(p), 0, .1), x(p)-.185, .062-np.maximum(x(p)*.88, np.abs(z(p)-1.332))), (-.24, -.02, 1.17), (.24, .24, 1.53), .012, .044, D_, M_, None, groove=lambda p: np.minimum(np.abs(z(p)-1.43), np.abs(x(p)-.125)), tris=5200, soft=.009)
    s.solid('chest_core', 'chest', [(lambda p: np.min([box(p, (0, .138, zz), (.052-.006*i, .010, .0062), .004) for i, zz in enumerate((1.365, 1.342, 1.319, 1.296))], 0), (-.08, .1, 1.27), (.08, .17, 1.39), C_, 1200, .0024), (lambda p: np.maximum(box(p, (0, .128, 1.332), (.068, .024, .056), .012), -box(p, (0, .16, 1.332), (.055, .03, .044), .006)), (-.09, .08, 1.26), (.09, .17, 1.41), M_, 2200)])
    s.plate('chest_collar', 'chest', torso, lambda p: inter(1.455-.15*x(p)-z(p), .088-length((p-V(0, -.018, 1.5))*V(1, 1, .1)), z(p)-1.575+.4*p[..., 1], x(p)-.16), (-.2, -.17, 1.41), (.2, .16, 1.63), .02, .060, P_, M_, None, tris=3600, soft=.008)
    for i, (a, b) in enumerate(((1.215, 1.150), (1.142, 1.078))): s.plate(f'belt_abs{i}', 'spine', trunk, lambda p, a=a, b=b: inter(z(p)-a, b-z(p), -(p[..., 1]+.055)), (-.2, -.1, 1.04), (.2, .17, 1.25), .008, .030, P_ if i else D_, None, None, groove=lambda p: x(p)-.045, tris=2200)
    def hump(p): q = sym(p); return smin(box(q, (0, -.175, 1.39), (.115, .062, .115), .045), box(q, (.105, -.185, 1.36), (.036, .046, .095), .025), .02)
    s.solid('back_pack', 'chest', [(lambda p: smax(hump(p), .0022-np.minimum(np.abs(p[..., 2]-1.42), np.abs(np.abs(p[..., 0])-.062)), .003), (-.17, -.29, 1.22), (.17, -.07, 1.54), P_, 5200, .0036), (lambda p: np.min([box(p, (0, -.236, 1.36-.026*i), (.042, .008, .007), .003) for i in range(4)], 0), (-.06, -.26, 1.25), (.06, -.21, 1.39), C_, 1000), (lambda p: np.min([cylinder(sym(p), (.108, -.22, 1.43), (.122, -.25, 1.56+.0*i), .019, .005) for i in range(1)], 0), (-.16, -.28, 1.4), (.16, -.19, 1.59), M_, 1400)])
    s.solid('back_nozzle', 'chest', [(lambda p: np.maximum(cylinder(p, (.082, -.19, 1.27), (.088, -.21, 1.19), .040, .006), -cylinder(p, (.085, -.20, 1.23), (.092, -.22, 1.14), .030)), (.03, -.27, 1.15), (.15, -.13, 1.31), D_, 1800), (lambda p: cylinder(p, (.0845, -.198, 1.235), (.085, -.2, 1.225), .030), (.03, -.27, 1.15), (.15, -.13, 1.31), G_, 300)], 1)
    sh = lambda p: smin(ellipsoid(p, (.215, -.012, 1.465), (.088, .090, .080), (0, -18, 0)), upper(p)-.004, .03)
    s.plate('shoulder_cap', 'arm', sh, lambda p: inter(-AX(p, V(.165, 0, 1.44), V(.7, 0, .714)), AX(p, V(.262, 0, 1.392), V(.55, 0, -.83))), (.10, -.15, 1.34), (.37, .13, 1.62), .010, .044, P_, M_, None, groove=lambda p: np.abs(AX(p, V(.215, 0, 1.46), V(.8, 0, -.6)))-.018, side=1, tris=4200, soft=.010, h=.0036)
    s.plate('shoulder_lame', 'arm', upper, lambda p: inter(-AX(p, A+UD*.075, UD), AX(p, A+UD*.185, UD)), (.14, -.12, 1.20), (.38, .10, 1.44), .008, .030, D_, M_, None, side=1, tris=2200)
    ga = lambda p: smin(B.forearm(p), cone(p, E+FD*.07, E+FD*.21, .050, .056), .02)
    s.plate('arm_gauntlet', 'fore', ga, lambda p: inter(-AX(p, E+FD*.035, FD), AX(p, W+FD*.004, FD)), (.30, -.13, .96), (.58, .13, 1.25), .006, .030, P_, M_, None, groove=lambda p: np.abs(AX(p, E+FD*.13, FD))-.034, side=1, tris=4200, soft=.009)
    s.solid('arm_piston', 'fore', [(lambda p: np.min([cylinder(p, E+FD*.02+B.HX*.03+V(0, yy, 0), E+FD*.23+B.HX*.082+V(0, yy, 0), .010, .003) for yy in (-.034, .034)], 0), (.30, -.08, .95), (.62, .08, 1.26), M_, 1600)], 1)
    hq = lambda p: np.stack([(p-W)@FD, p[..., 1], (p-W)@B.HX], -1)
    s.solid('hand_back', 'hand', [(lambda p: np.min([box(hq(p), (.050, .003, .020), (.044, .043, .013), .008), box(hq(p), (.098, .0, .016), (.012, .044, .012), .006)], 0), (.42, -.1, .83), (.65, .12, 1.08), D_, 1500)], 1)
    s.plate('belt_ring', 'hips', trunk, lambda p: np.abs(z(p)-1.030)-.030, (-.23, -.21, .96), (.23, .21, 1.1), .010, .038, P_, M_, None, groove=lambda p: np.abs(x(p)-.07), tris=4200, soft=.008)
    s.plate('belt_tasset', 'hips', trunk, lambda p: inter(-(p[..., 0]-.055-.10*np.abs(p[..., 1])), z(p)-1.0, .800+.5*np.abs(p[..., 1])-z(p), np.abs(p[..., 1])-.115), (.03, -.17, .77), (.28, .17, 1.03), .022, .046, D_, M_, None, groove=lambda p: z(p)-.91, side=1, tris=2800, soft=.008)
    th = lambda p: B.thigh(p); s.plate('leg_cuisse', 'thigh', th, lambda p: inter(z(p)-.86, .585-z(p), .045-p[..., 0]), (.0, -.15, .55), (.25, .17, .9), .008, .034, P_, M_, None, groove=lambda p: np.abs(z(p)-.72)-.03, side=1, tris=3600, soft=.008)
    kn = lambda p: smin(B.shin(p), B.thigh(p), .03); s.plate('leg_knee', 'shin', kn, lambda p: inter(box(p, K+V(.003, .07, 0), (.050, .10, .058), .015), -(p[..., 1]-.02)), (.02, .0, .41), (.2, .19, .62), .014, .056, M_, D_, None, side=1, tris=2000, soft=.008)
    gr = lambda p: smin(B.shin(p), cone(p, (.109, -.012, .38), (.111, -.012, .15), .052, .062), .03); s.plate('leg_greave', 'shin', gr, lambda p: inter(z(p)-.455, .085-z(p)), (.0, -.15, .05), (.24, .14, .49), .006, .032, P_, M_, None, groove=lambda p: np.minimum(np.abs(np.abs(p[..., 0]-.11)-.032), np.abs(z(p)-.38)), side=1, tris=5200, soft=.009)
    s.solid('leg_vent', 'shin', [(lambda p: np.min([box(p, (.110, -.104, .33-.03*i), (.030, .010, .008), .003) for i in range(4)], 0), (.05, -.13, .2), (.17, -.07, .36), G_, 1000)], 1)
    s.solid('boot_block', 'foot', [(lambda p: smin(box(p, (.113, .0, .052), (.068, .105, .052), .028), box(p, (.113, -.03, .10), (.060, .066, .035), .025), .02), (.02, -.13, -.02), (.22, .13, .17), P_, 2600, .0036), (lambda p: box(p, (.113, .008, .008), (.074, .122, .016), .006), (.02, -.14, -.03), (.22, .15, .04), D_, 700, .0036)], 1)
    s.solid('boot_toe', 'toe', [(lambda p: box(p, (.115, .145, .040), (.064, .058, .038), .022), (.02, .06, -.02), (.21, .23, .1), D_, 1300, .0034)], 1)
    R0 = V(.150, -.150, 1.62); can = lambda p: smin(box(p, R0, (.042, .085, .036), .012), np.min([cylinder(p, R0+V(dx, .05, dz), R0+V(dx, .24, dz), .014, .003) for dx in (-.018, .018) for dz in (-.014, .014)], 0), .006)
    s.solid('weapon_cannon', 'chest', [(can, (.08, -.26, 1.56), (.22, .12, 1.68), D_, 3200), (lambda p: np.min([cylinder(p, R0+V(dx, .236, dz), R0+V(dx, .243, dz), .0095) for dx in (-.018, .018) for dz in (-.014, .014)], 0), (.1, .06, 1.58), (.2, .11, 1.66), C_, 500, .0022)], 1)
    return s

def show(s, tag, views):
    for ob in list(nx.bpy.data.objects):
        if any(k in ob.name for k in ('weapon_', )): ob.hide_render = True
    for i, (tg, d, yw, pt, sz, ln) in enumerate(views): nx.preview('', target=tg, dist=d, yaw=yw, pitch=pt, size=sz, lens=ln, samples=14, hide=('col_', 'chest__weapon', 'fore_r__weapon', 'fore_l__weapon'), path=f'/tmp/claude-0/s/301003052704/scratchpad/{tag}{i+1}.png')
VIEWS = [((0, .0, 1.42), 1.9, 28, 6, (1000, 1000), 62), ((0, 0, .95), 4.7, 30, 5, (560, 1000), 60), ((0, 0, .95), 4.7, 210, 8, (560, 1000), 60)]
if __name__ == '__main__':
    kind = sys.argv[1]; nx.reset()
    if '-lo' in sys.argv: Q = .22
    s = globals()[kind](); s.m.name = kind+('_lo' if Q < 1 else ''); print('tris', kind, s.m.tris(), len(s.m.nodes))
    if '-x' in sys.argv: s.m.export('heroes', ao_rays=24, ao_dist=.3, weights=s.w)
    if '-p' in sys.argv: show(s, kind, VIEWS)
