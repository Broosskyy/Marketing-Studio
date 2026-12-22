"""Juno Varr, sky courier: head, hair, clothes. Exports the skinned civilian model."""
import sys, numpy as np, nx
from sdf import *
import body as B
from body import W, E, A, FD, UD, K, F, T, HEAD

EYE = (.0318, .0660, 1.668); ER = .0152
def head_base(p):
    q = sym(p)
    d = ellipsoid(q, (0, -.012, 1.705), (.0755, .094, .092))                                   # cranium
    d = smin(d, ellipsoid(q, (0, .022, 1.652), (.059, .066, .074)), .03)                        # face mass
    d = smin(d, cone(q, (.041, .002, 1.634), (.007, .070, 1.586), .018, .0145), .030)            # jaw line
    d = smin(d, ellipsoid(q, (0, .077, 1.584), (.013, .012, .012)), .016)                       # chin
    d = smin(d, ellipsoid(q, (.044, .054, 1.646), (.020, .018, .014), (0, 0, -30)), .018)       # cheekbone
    d = smin(d, ellipsoid(q, (.025, .0745, 1.690), (.024, .010, .007), (0, 4, -12)), .014)       # brow
    d = smax(d, -ellipsoid(q, (.0320, .090, 1.669), (.0225, .020, .0145), (0, 4, -18)), .012)   # eye socket
    d = smin(d, cone(q, (0, .0775, 1.682), (0, .0945, 1.6440), .0052, .0060), .010)             # nose bridge
    d = smin(d, ellipsoid(q, (0, .0962, 1.6415), (.0074, .0074, .0062)), .006); d = smin(d, ellipsoid(q, (.0086, .0885, 1.6390), (.0050, .0070, .0048)), .005)
    d = smax(d, -ellipsoid(q, (.0050, .0925, 1.6335), (.0030, .0045, .0034), (20, 0, 20)), .002)
    d = smin(d, ellipsoid(q, (0, .083, 1.6085), (.022, .012, .016)), .012)                      # muzzle
    d = smin(d, ellipsoid(q, (.0045, .0935, 1.6148), (.0150, .0050, .0034), (0, 9, -22)), .0035)  # upper lip
    d = smin(d, ellipsoid(q, (0, .0930, 1.6055), (.0128, .0056, .0042)), .0035)                  # lower lip
    d = smax(d, -ellipsoid(q, (0, .1015, 1.6103), (.0205, .0085, .0011), (0, 4, 0)), .0022)      # mouth line
    e = ellipsoid(q, (.0755, -.008, 1.655), (.0085, .019, .030), (-12, 0, 22)); e = smax(e, -ellipsoid(q, (.0815, -.003, 1.658), (.0055, .011, .020), (-12, 0, 22)), .004); d = smin(d, e, .006)
    return d
def lids(q):
    """Eyelids: a shell around the eyeball with an almond opening."""
    s = sphere(q, EYE, ER+.0026); x, z = q[..., 0]-EYE[0], q[..., 2]-EYE[2]; c = z-.10*x
    op = np.maximum(c-(.0067-27*(x+.002)**2), -(c+(.0062-22*(x-.001)**2))); return smax(shell(sphere(q, EYE, ER), -.0005, .0026), -np.maximum(op, .03-(q[..., 1]+.0)), .0012)
def head(p):
    q = sym(p); d = head_base(p); d = smax(d, -np.maximum(sphere(q, EYE, ER+.0004), .055-q[..., 1]), .002)
    d = smin(d, lids(q), .0035); return smin(d, smin(cone(q, (0, -.030, 1.45), (0, -.010, 1.60), .048, .045), cone(q, (.036, .004, 1.475), (.046, -.030, 1.60), .013, .015), .025), .022)

def fold(p, c, r, f, amp, axis=(0, 0, 1), seed=1):
    """Cloth compression folds around a joint."""
    d = p-V(*c); w = np.exp(-(d*d).sum(-1)/(r*r)); a = V(*axis); return amp*w*np.sin(d@a*f+2.2*noise(p, 14, seed))
def jacket(p):
    q = sym(p); b = smin(B.torso(q), B.limbs(q), .035); sl = np.clip((q[..., 0]-.17)/.1, 0, 1)
    d = b-.020-.006*sl
    d = smin(d, box(q, (.0, .0, 1.24), (.125, .088, .10), .06), .05)                              # boxy hem
    d = d-.0035*noise(p, 24, 3)-fold(q, E-UD*.02, .09, 150, .005, UD)-fold(q, E+FD*.05, .07, 170, .004, FD, 4)-fold(q, (.13, .0, 1.36), .08, 120, .004, (.7, 0, .7), 5)
    hem = 1.155-.02*np.clip(q[..., 1]*8, -1, 1); d = smax(d, hem-q[..., 2]-3*np.clip(q[..., 0]-.2, 0, 1), .008)
    cuff = (q-W)@FD+.055; d = smax(d, np.where(q[..., 0] > .25, cuff, -1), .006)
    open_ = .012+.30*np.clip(q[..., 2]-1.33, 0, .2)+.10*np.clip(1.25-q[..., 2], 0, .2); d = smax(d, -np.maximum(q[..., 0]-open_, -q[..., 1]), .006)
    d = smax(d, -(b-.008), .004)                                                                   # hollow
    return smax(d, -cone(q, (0, -.03, 1.44), (0, -.012, 1.62), .072, .082), .008)
def collar(p):
    q = sym(p); z = q[..., 2]; r = np.sqrt((q[..., 0]/1.0)**2+((q[..., 1]+.022)/1.02)**2); R = .076+.22*(z-1.46)**1.0+.012*np.clip(q[..., 1]*10, -1, 1)
    d = np.abs(r-R)-.0065; d = smax(d, np.maximum(1.452-.04*np.clip(q[..., 1]*8, -1, 1)-z, z-(1.545-.35*np.clip(q[..., 1]+.02, 0, 1))), .006); return smax(d, -np.maximum(q[..., 0]-(.02+.5*np.clip(z-1.45, 0, .1)), -q[..., 1]), .004)-.003
def shirt(p):
    q = sym(p); d = smin(B.torso(q), B.neck(q), .02)-.006-.002*noise(p, 30, 8); return smax(smax(d, q[..., 2]-1.505, .004), 1.02-q[..., 2], .004)
def trousers(p):
    q = sym(p); d = smin(B.torso(q), B.legs(q), .045); t = np.clip((.95-q[..., 2])/.5, 0, 1)
    d = d-.012-.012*t-.004*noise(p, 20, 6)-fold(q, K+V(0, -.03, .02), .10, 120, .006)-fold(q, (.09, .05, .90), .09, 95, .005, (.5, 0, .85), 9)-fold(q, (.11, 0, .30), .10, 110, .007, (0, .3, 1), 10)
    d = smax(d, q[..., 2]-1.075, .006); d = smax(d, .262-q[..., 2], .006); return smax(d, -(smin(B.torso(q), B.legs(q), .045)-.004), .003)
def boots(q):
    d = B.shin(q)-.017; d = smin(d, B.foot(q)-.013, .03); d = smin(d, cone(q, (.110, -.052, .04), (.117, .085, .036), .046, .044), .02); d = smax(d, q[..., 2]-.335-.10*q[..., 1], .008); d = smax(d, .022-q[..., 2], .004)
    for z in (.300, .235, .17): d = smin(d, smax(np.abs(q[..., 2]-z-.15*q[..., 1])-.011, B.shin(q)-.024, .004), .003)
    return d
def soles(q):
    o = np.minimum(cone(q*V(1, 1, 0), (.110, -.055, 0), (.110, -.04, 0), .049, .049), cone(q*V(1, 1, 0), (.110, -.04, 0), (.118, .125, 0), .045, .052)); d = np.maximum(o, np.abs(q[..., 2]-.017)-.017); g = np.abs(((q[..., 1]+.5) % .026)-.013)-.004
    d = np.maximum(d, -np.maximum(g, q[..., 2]-.009)); heel = np.maximum(np.maximum(o, np.abs(q[..., 1]+.0-.012)-.018), q[..., 2]-.012); return smax(d, -heel, .003)-.0015
def glove(q):
    d = B.hand(q)-.0035; c = np.maximum(np.maximum(cone(q, W-FD*.075, W+FD*.02, .040, .031), (W-FD*.07-q)@FD), (q-W-FD*.02)@FD); d = smin(d, c, .01)
    k = (q-W)-HX3(q)*0; f = np.stack([(q-W)@FD, q[..., 1], (q-W)@B.HX], -1)
    return smin(d, box(f, (.070, .0, -.017), (.018, .036, .006), .005), .004)
def HX3(q): return 0
def pad(q, c, r, rot=(0, 0, 0)): return c

def pieces():
    """(object, bones or bone) list for the civilian outfit."""
    out = []; L = lambda *a: out.append(a); lo = lambda *a: a
    h = mesh('head', head, (-.1, -.12, 1.46), (.1, .13, 1.81), .0021, 15000, 'skin'); L(h, ('neck', 'head', 'chest'))
    eye = mesh('eyes', lambda q: sphere(q, EYE, ER), (.01, .045, 1.645), (.05, .09, 1.69), .0012, 900, 'eye_white', mirror_x=True); L(eye, 'head')
    def ir(q): c = V(*EYE)+V(-.0015, ER*.985, -.0006); return np.maximum(sphere(q, EYE, ER+.0007), length((q-c)*V(1, 0, 1))-.0066)
    L(mesh('iris', lambda q: np.maximum(ir(q), .066-q[..., 1]), (.018, .06, 1.655), (.045, .09, 1.682), .0007, 700, 'iris', mirror_x=True), 'head')
    L(mesh('pupil', lambda q: np.maximum(np.maximum(sphere(q, EYE, ER+.0011), length((q-V(*EYE)-V(-.0015, 0, -.0006))*V(1, 0, 1))-.0030), .066-q[..., 1]), (.02, .06, 1.655), (.043, .09, 1.682), .0006, 400, 'black_gloss', mirror_x=True), 'head')
    L(mesh('lips', lambda q: np.maximum(head_base(q)-.0005, np.minimum(ellipsoid(sym(q), (.0045, .0935, 1.6148), (.0152, .0075, .0036), (0, 9, -22)), ellipsoid(sym(q), (0, .0930, 1.6055), (.0132, .0078, .0044)))-.0002), (-.03, .07, 1.59), (.03, .11, 1.63), .0009, 1400, 'lips'), 'head')
    # brows and lashes
    L(mesh('brows', lambda q: curve(q, [(.0125, .0875, 1.6945), (.028, .0850, 1.6995), (.047, .0690, 1.6945)], [.0021, .0026, .0011], .003), (.005, .06, 1.68), (.055, .1, 1.70), .0009, 700, 'hair_auburn', mirror_x=True), 'head')
    L(mesh('lashes', lambda q: curve(q, [(.0205, .0825, 1.6715), (.0250, .0850, 1.6745), (.0325, .0856, 1.6764), (.0412, .0812, 1.6742), (.0490, .0735, 1.6712)], [.0007, .0013, .0015, .0015, .0007], .001), (.01, .06, 1.66), (.055, .1, 1.685), .0006, 700, 'black_gloss', mirror_x=True), 'head')
    out.append((hair(), 'head'))
    # goggles pushed up on the forehead
    gc = (.034, .0845, 1.742); rot = (-32, 0, -16)
    L(mesh('goggle_frame', lambda q: smin(np.maximum(torus(q, gc, .0215, .0062, 1, 1, rot), -1), box(q, (0, .097, 1.742), (.012, .005, .005), .003), .006), (-.01, .03, 1.70), (.075, .13, 1.79), .0016, 2600, 'brass', mirror_x=True), 'head')
    L(mesh('goggle_lens', lambda q: ellipsoid(q, gc, (.021, .008, .021), rot), (.005, .04, 1.71), (.07, .125, 1.78), .0016, 700, 'visor', mirror_x=True), 'head')
    L(mesh('goggle_strap', lambda q: np.maximum(np.maximum(shell(ellipsoid(q, (0, -.012, 1.705), (.0755, .094, .092)), .019, .0305), np.abs((q-V(0, 0, 1.737))@V(0, .08, 1))-.0105), q[..., 1]-.066), (-.11, -.13, 1.70), (.11, .08, 1.78), .0025, 2200, 'leather_dark'), 'head')
    # clothes
    L(mesh('shirt', shirt, (-.19, -.13, 1.0), (.19, .13, 1.53), .005, 5000, 'cloth_dark'), None)
    L(mesh('jacket', jacket, (-.5, -.17, 1.09), (.5, .17, 1.54), .0042, 18000, 'cloth_jacket'), None)
    L(mesh('collar', collar, (-.13, -.13, 1.42), (.13, .1, 1.57), .0032, 4200, 'cloth_cream'), ('chest', 'neck'))
    q = lambda f: f
    L(mesh('cuffs', lambda p: smax(shell(B.forearm(p), .008, .029, .004), np.abs((p-W)@FD+.070)-.018, .005), (.40, -.06, .98), (.52, .08, 1.13), .003, 1400, 'cloth_cream', mirror_x=True), ('fore_r', 'fore_l'))
    L(mesh('shoulder', lambda p: smax(shell(smin(B.deltoid(p), B.upperarm(p), .035), .024, .035, .005), length((p-V(.215, -.012, 1.425))*V(1, .82, .9))-.066, .006), (.12, -.10, 1.33), (.30, .08, 1.52), .0025, 2600, 'leather', mirror_x=True), ('arm_r', 'arm_l', 'clav_r', 'clav_l'))
    L(mesh('trousers', trousers, (-.22, -.18, .24), (.22, .16, 1.10), .005, 12000, 'cloth_dark'), None)
    L(mesh('boots', boots, (.03, -.14, .0), (.21, .24, .37), .0038, 5000, 'leather', mirror_x=True), None)
    L(mesh('soles', soles, (.03, -.14, -.01), (.21, .22, .05), .0032, 2600, 'rubber', mirror_x=True), ('foot_r', 'foot_l', 'toe_r', 'toe_l'))
    L(mesh('kneepads', lambda p: smax(shell(smin(B.shin(p), B.thigh(p), .03), .022, .040, .005), length((p-K-V(0, .06, .0))*V(1, .7, .72))-.056, .008), (.03, -.02, .42), (.19, .14, .62), .003, 2600, 'leather', mirror_x=True), ('shin_r', 'shin_l'))
    L(mesh('gloves', glove, (.39, -.08, .8), (.67, .12, 1.11), .0025, 5000, 'leather_dark', mirror_x=True), None)
    # belt, pouches, harness
    bz = lambda p: smin(B.torso(sym(p)), B.legs(sym(p)), .045)
    L(mesh('belt', lambda p: smax(shell(bz(p), .012, .029, .004), np.abs(p[..., 2]-1.045-.05*p[..., 1])-.022, .004), (-.2, -.17, 1.0), (.2, .17, 1.1), .0035, 3000, 'leather'), ('hips', 'spine'))
    L(mesh('buckle', lambda p: np.maximum(box(p, (0, .115, 1.05), (.030, .007, .024), .006), -box(p, (0, .115, 1.05), (.017, .02, .012), .004)), (-.05, .09, 1.01), (.05, .14, 1.09), .0025, 1200, 'brass'), 'hips')
    def pouch(p): return np.minimum(smin(box(p, (.165, .030, 1.015), (.022, .036, .044), .010, (0, 0, -18)), box(p, (.170, .030, 1.045), (.024, .038, .018), .009, (0, 0, -18)), .003), box(p, (.125, -.105, 1.01), (.040, .022, .040), .010, (0, 0, 35)))
    L(mesh('pouches', pouch, (.06, -.17, .94), (.22, .1, 1.09), .003, 2200, 'leather', mirror_x=True), 'hips')
    def strap(p):
        q = sym(p); b = smin(B.torso(q), B.limbs(q), .035); return smax(shell(b, .022, .034, .004), np.abs(q[..., 0]-.082-.10*(q[..., 2]-1.3))-.0155, .004)
    L(mesh('straps', lambda p: smax(strap(p), 1.17-p[..., 2], .003), (-.16, -.16, 1.15), (.16, .16, 1.53), .0026, 6000, 'leather_dark'), ('chest', 'spine'))
    # HALCYON pack: folded exosuit on the back
    def pack(p): d = box(p, (0, -.165, 1.335), (.088, .042, .118), .032); d = smin(d, box(p, (0, -.178, 1.29), (.058, .044, .10), .03), .02); g = np.minimum(np.abs(p[..., 2]-1.385), np.abs(np.abs(p[..., 0])-.047)+np.where(p[..., 2] < 1.385, 0, 1)); return smax(d, .0022-g, .002)
    L(mesh('pack', pack, (-.11, -.25, 1.18), (.11, -.1, 1.48), .0032, 9000, 'armor_primary'), 'chest')
    L(mesh('pack_trim', lambda p: np.minimum(np.maximum(box(p, (0, -.168, 1.232), (.076, .046, .016), .008), -1), np.minimum(cylinder(sym(p), (.092, -.168, 1.26), (.092, -.168, 1.41), .013, .004), torus(p, (0, -.222, 1.325), .029, .005, 1))), (-.12, -.25, 1.2), (.12, -.1, 1.44), .0028, 5000, 'armor_metal'), 'chest')
    L(mesh('pack_core', lambda p: ellipsoid(p, (0, -.217, 1.325), (.025, .012, .025)), (-.04, -.24, 1.29), (.04, -.19, 1.36), .0025, 700, 'armor_core'), 'chest')
    L(mesh('pack_light', lambda p: box(sym(p), (.066, -.205, 1.34), (.0035, .006, .045), .002), (.05, -.23, 1.28), (.08, -.18, 1.40), .002, 500, 'armor_glow', mirror_x=True), 'chest')
    # scarf
    def scarf(p):
        q = p-V(0, -.018, 1.497); a = np.arctan2(q[..., 0], q[..., 1]); r = np.sqrt(q[..., 0]**2+(q[..., 1]*.94)**2); z = q[..., 2]
        d = None
        for zz, rr, th, ph in ((-.012, .083, .023, 0), (.014, .078, .021, 1.7), (.034, .071, .015, 3.9)):
            e = np.sqrt((r-rr-.005*np.sin(3*a+ph))**2+(z-zz-.010*np.cos(a+ph*.3)+.014*np.clip(q[..., 1]*12, 0, 1))**2)-th; d = e if d is None else smin(d, e, .010)
        return d-.0022*np.sin(a*26+z*60)*(.6+.4*np.sin(a*5))
    L(mesh('scarf', scarf, (-.14, -.15, 1.43), (.14, .12, 1.58), .0032, 9000, 'cloth_teal'), ('chest', 'neck'))
    def tail(p, dx, w, L_): t = np.clip((1.49-p[..., 2])/L_, 0, 1); c = V(0, 0, 0); x = p[..., 0]-dx-.02*t; y = p[..., 1]+.115+.075*np.minimum(t*2.2, 1)+.012*np.sin(x*70+t*4)+.010*t*np.sin(t*9); return np.maximum(np.maximum(np.abs(x)-w*(1+.35*t), np.abs(y)*.8-.0042), np.maximum(p[..., 2]-1.49, 1.49-L_-p[..., 2]+.012*np.sin(x*260)))-.0018
    L(mesh('scarf_tail', lambda p: np.minimum(tail(p, .035, .030, .50), tail(p, -.030, .026, .36)), (-.10, -.24, .96), (.13, -.08, 1.51), .0032, 6000, 'cloth_teal'), ('scarf1', 'scarf2', 'scarf3'))
    return out

def hair():
    """Windswept bob from overlapping tapered locks over a cap."""
    rng = np.random.default_rng(7)
    def cap(p):
        q = sym(p); d = ellipsoid(p, (0, -.014, 1.708), (.0815, .099, .097)); hl = q[..., 2]-(1.742-.9*np.clip(.055-q[..., 1], 0, .06)-.35*np.clip(.0-q[..., 1], 0, .2)-1.2*np.clip(q[..., 0]-.05, 0, .03)); return smax(d, -hl, .008)-.0018*np.sin(np.arctan2(p[..., 0], p[..., 1]+.02)*46+6*p[..., 2]*12)
    parts = [mesh('haircap', cap, (-.1, -.13, 1.60), (.1, .1, 1.82), .0026, 7000, 'hair_auburn')]
    def lock(pts, w, th, twist=0):
        n = 14; P = np.array(pts, float); s = np.linspace(0, 1, n); k = len(P)-1
        from scipy.interpolate import CubicSpline
        C = CubicSpline(np.linspace(0, 1, k+1), P)(s); prof = [(1*np.cos(a), np.sin(a)*(1 if np.sin(a) > 0 else .55)) for a in np.linspace(0, 2*np.pi, 11)[:-1]]
        sc = [(w*(.55+.6*np.sin(np.pi*min(t*1.15+.12, 1)))*(1-t**4*.96), th*(1-t**3*.9)) for t in s]; c0 = np.array([0, -.012, 1.69]); v, f = [], []
        for i in range(n):
            tan = C[min(i+1, n-1)]-C[max(i-1, 0)]; tan /= np.linalg.norm(tan); out = C[i]-c0; out -= tan*(out@tan); out /= np.linalg.norm(out); side = np.cross(tan, out); a = twist*s[i]; o2 = out*np.cos(a)+side*np.sin(a); s2 = side*np.cos(a)-out*np.sin(a)
            for x, y in prof: v.append(C[i]+s2*x*sc[i][0]+o2*y*sc[i][1])
        m = len(prof)
        for i in range(n-1):
            for j in range(m): f.append((i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j))
        return nx.from_arrays('lock', v, f, 'hair_auburn')
    root = np.array([-.018, .012, 1.803])
    for a in np.linspace(-172, 172, 30):
        for lay in range(2):
            r = np.radians(a+rng.uniform(-5, 5)); front = np.cos(r); d = np.array([np.sin(r), np.cos(r)]); swept = -.02*np.clip(front, 0, 1)
            if front > .78 and abs(a) < 38: L = .050+.012*rng.random()                     # fringe, above the goggles
            else: L = (.150 if front < .2 else .128)+.02*rng.random()-.018*lay
            R = np.array([.086, .104])+.004*lay+rng.uniform(-.003, .003); st = root+np.array([d[0]*.018, d[1]*.018, -.002]); mid = np.array([d[0]*R[0]*.93, -.014+d[1]*R[1]*.92, 1.762+.004*lay]); lo = np.array([d[0]*R[0]*1.07, -.014+d[1]*R[1]*1.05, 1.762-L*.55]); end = np.array([d[0]*R[0]*(1.0+.18*rng.random())+swept, -.020+d[1]*R[1]*1.0, 1.762-L]); 
            if front > .78 and abs(a) < 38: mid[2] = 1.782; lo[2] = 1.772; end = np.array([d[0]*.09+.02, .070+.008*rng.random(), 1.758]); lo[1] = .062; mid[1] = .040
            parts.append(lock([st, mid, lo, end], .0145+.004*rng.random(), .0062, rng.uniform(-.35, .35)))
    for a, dx in ((-1, -.082), (1, .082)): parts.append(lock([(dx*.35, .045, 1.795), (dx*.93, .052, 1.74), (dx*1.02, .048, 1.68), (dx*.93, .058, 1.612)], .010, .005, .4*a))
    return nx.join(parts, 'hair')

def build(preview=True, export=True):
    nx.reset(); ps = pieces(); m = nx.Model('juno'); m.bones = B.BONES; w = {}
    for ob, bones in ps:
        v = verts(ob); w[ob.name] = B.rigid(v, bones) if isinstance(bones, str) else B.weights(v, bones); m.add(ob, ob.name)
    if export: m.export('heroes', ao_rays=24, ao_dist=.35, weights=w)
    return m, w
if __name__ == '__main__':
    m, w = build(export='-x' in sys.argv); print('tris', m.tris(), {n['name']: len(n['ob'].data.polygons) for n in m.nodes if len(n['ob'].data.polygons) > 6000}); S = '/tmp/claude-0/s/301003052704/scratchpad/'
    nx.preview('', target=(0, .02, 1.63), dist=1.0, yaw=22, pitch=3, size=(800, 800), lens=80, path=S+'j1.png', samples=16)
    nx.preview('', target=(0, 0, .92), dist=4.6, yaw=28, pitch=5, size=(560, 1000), lens=62, path=S+'j2.png', samples=12)
    nx.preview('', target=(0, 0, .92), dist=4.6, yaw=205, pitch=8, size=(560, 1000), lens=62, path=S+'j3.png', samples=12)
