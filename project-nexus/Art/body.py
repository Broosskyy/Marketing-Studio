"""Juno Varr: skeleton, anatomy field, skin weights and posing."""
import numpy as np
from sdf import *

# name, parent, head position (model space, facing +Y, right side is +X). Bind rotations are identity.
_R = [('clav', 'chest', (.035, .005, 1.455)), ('arm', 'clav', (.168, -.012, 1.438)), ('fore', 'arm', (.336, -.022, 1.214)), ('hand', 'fore', (.486, .004, 1.014)), ('fing', 'hand', (.541, .018, .938)), ('thumb', 'hand', (.505, .036, .985)),
      ('thigh', 'hips', (.092, .0, .945)), ('shin', 'thigh', (.104, .012, .515)), ('foot', 'shin', (.110, -.022, .085)), ('toe', 'foot', (.118, .105, .028))]
BONES = [('hips', None, (0, 0, .985)), ('spine', 'hips', (0, -.012, 1.085)), ('chest', 'spine', (0, -.018, 1.235)), ('neck', 'chest', (0, -.022, 1.492)), ('head', 'neck', (0, -.004, 1.575))]
for _s, _x in (('r', 1), ('l', -1)):
    for _n, _p, _h in _R: BONES.append((f'{_n}_{_s}', _p if _p in ('chest', 'hips') else f'{_p}_{_s}', (_h[0]*_x, _h[1], _h[2])))
BONES += [('scarf1', 'chest', (.02, -.115, 1.44)), ('scarf2', 'scarf1', (.03, -.155, 1.27)), ('scarf3', 'scarf2', (.035, -.17, 1.09))]
INDEX = {b[0]: i for i, b in enumerate(BONES)}; HEAD = {b[0]: np.array(b[2], np.float32) for b in BONES}
A, E, W = HEAD['arm_r'], HEAD['fore_r'], HEAD['hand_r']; UD = (E-A)/np.linalg.norm(E-A); FD = (W-E)/np.linalg.norm(W-E)
T, K, F = HEAD['thigh_r'], HEAD['shin_r'], HEAD['foot_r']

def torso(p):
    """Trunk without limbs, p already mirrored to +X."""
    rib = ellipsoid(p, (0, -.008, 1.315), (.138, .100, .185)); belly = ellipsoid(p, (0, .000, 1.13), (.114, .082, .15)); pel = ellipsoid(p, (0, -.008, .985), (.138, .096, .105))
    d = union(.06, rib, belly, pel)
    d = smin(d, ellipsoid(p, (.062, .058, 1.345), (.070, .040, .060), (14, 0, -12)), .05)             # chest
    d = smin(d, ellipsoid(p, (.066, -.062, .945), (.076, .066, .085)), .045)                          # glute
    d = smin(d, cone(p, (.02, -.03, 1.50), (.15, -.018, 1.445), .040, .046), .045)                   # trapezius to shoulder
    d = smin(d, ellipsoid(p, (.098, -.045, 1.30), (.050, .060, .125), (0, 8, 0)), .045)               # latissimus
    d = smin(d, ellipsoid(p, (.098, .0, .955), (.066, .078, .095)), .05)
    return d
def deltoid(p): return ellipsoid(p, (.176, -.012, 1.422), (.054, .056, .070), (0, -25, 0))
def upperarm(p):
    d = cone(p, A, E, .046, .036); d = smin(d, ellipsoid(p, A+UD*.13+V(0, .014, 0), (.036, .036, .075), (0, -37, 0)), .03); return smin(d, ellipsoid(p, A+UD*.15+V(0, -.018, 0), (.032, .034, .08), (0, -37, 0)), .03)
def forearm(p): return smin(cone(p, E, W, .036, .0235), ellipsoid(p, E+FD*.075+V(0, -.002, 0), (.041, .039, .085), (0, -37, 0)), .03)
def thigh(p):
    d = cone(p, T+V(.004, 0, -.02), K, .082, .052); d = smin(d, ellipsoid(p, (.108, .018, .74), (.068, .066, .16)), .04); return smin(d, ellipsoid(p, (.096, -.028, .76), (.064, .060, .15)), .04)
def shin(p):
    d = cone(p, K, F, .050, .034); d = smin(d, ellipsoid(p, (.108, -.028, .385), (.052, .054, .125)), .035); return smin(d, ellipsoid(p, K+V(0, .024, .002), (.040, .034, .046)), .03)
def foot(p):
    d = cone(p, (.110, -.045, .045), (.116, .07, .034), .038, .034); d = smin(d, ellipsoid(p, (.118, .12, .026), (.046, .06, .026)), .03); d = smin(d, cone(p, F, (.110, -.02, .05), .036, .040), .03); return smax(d, -p[..., 2], .006)
def neck(p): return smin(cone(p, (0, -.030, 1.45), (0, -.008, 1.60), .060, .052), cone(p, (.045, .005, 1.475), (.050, -.035, 1.60), .016, .018), .03)

HX = np.cross(FD, V(0, 1, 0)); HX /= np.linalg.norm(HX)     # hand frame: along the forearm, back of the hand, across
def _h(a, b, c): return W+FD*a+V(0, 1, 0)*b+HX*c
def hand(p):
    """Relaxed hand: palm faces the body, thumb to the front (+Y)."""
    q = p-W; q = np.stack([q@FD, q[..., 1], q@HX], -1)
    d = box(q, (.048, .004, 0), (.046, .040, .0135), .013); d = smin(d, ellipsoid(q, (.030, .026, .006), (.034, .022, .018)), .015)
    for y, L, r in ((.031, .074, .0088), (.0105, .082, .0092), (-.0105, .076, .0088), (-.031, .060, .0078)):
        b = (.092, y, 0); m = (.092+L*.5, y*1.03, .006); e = (.092+L*.92, y*1.0, .022); d = smin(d, smin(cone(q, b, m, r*1.08, r), cone(q, m, e, r, r*.82), .004), .006)
    t = smin(cone(q, (.018, .030, .004), (.052, .060, .012), .0135, .0115), cone(q, (.052, .060, .012), (.086, .071, .016), .0112, .0088), .005); return smin(d, t, .010)

def limbs(p): return union(.03, smin(deltoid(p), upperarm(p), .035), forearm(p))
def legs(p): return union(.03, thigh(p), shin(p))
def body(p):
    """Whole figure without head and hands."""
    p = sym(p); d = smin(torso(p), legs(p), .045); d = smin(d, limbs(p), .035); return smin(d, neck(p), .03)

# ---------------------------------------------------------------- skin weights
def _segments():
    s = {}; kids = {}
    for n, p, h in BONES: kids.setdefault(p, []).append(n)
    tail = {'hips': (0, 0, 1.06), 'spine': (0, -.015, 1.21), 'chest': (0, -.02, 1.46), 'neck': (0, -.012, 1.565), 'head': (0, 0, 1.75), 'scarf3': (.04, -.18, .92)}
    for sd, x in (('r', 1), ('l', -1)):
        f = V(x, 1, 1); tail |= {f'clav_{sd}': A*f, f'arm_{sd}': E*f, f'fore_{sd}': W*f, f'hand_{sd}': (W+FD*.09)*f, f'fing_{sd}': (W+FD*.17)*f, f'thumb_{sd}': _h(.08, .07, .015)*f, f'thigh_{sd}': K*f, f'shin_{sd}': F*f, f'foot_{sd}': HEAD['toe_r']*f, f'toe_{sd}': V(.12, .17, .025)*f}
    return {n: (HEAD[n], np.array(tail.get(n, HEAD.get('scarf'+str(int(n[-1])+1) if n.startswith('scarf') and n != 'scarf3' else n)), np.float32)) for n, _, _ in BONES}
SEG = _segments(); RAD = {'hips': .12, 'spine': .11, 'chest': .13, 'neck': .055, 'head': .1, 'clav': .06, 'arm': .05, 'fore': .04, 'hand': .03, 'fing': .02, 'thumb': .014, 'thigh': .08, 'shin': .055, 'foot': .045, 'toe': .04}

def weights(v, bones=None, sharp=9.0):
    """Smooth proximity weights, four per vertex, side separated."""
    names = [n for n, _, _ in BONES if (bones is None and not n.startswith('scarf')) or (bones and n in bones)]
    D = []
    for n in names:
        a, b = SEG[n]; r = RAD.get(n.split('_')[0], .05); d = np.maximum(cone(v, a, b, 0, 0)/r, .02)
        if n.endswith('_r'): d = d+np.clip(-v[:, 0]*60, 0, 50)
        if n.endswith('_l'): d = d+np.clip(v[:, 0]*60, 0, 50)
        D.append(d)
    D = np.stack(D, 1)
    # joints: blend across the plane through the child joint so that elbows and knees bend tightly
    w = np.exp(-sharp*(D-D.min(1, keepdims=True))); order = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, order, 1); ww /= ww.sum(1, keepdims=True)
    ids = np.array([INDEX[n] for n in names])[order]
    if ids.shape[1] < 4: k = 4-ids.shape[1]; ids = np.pad(ids, ((0, 0), (0, k))); ww = np.pad(ww, ((0, 0), (0, k)))
    return ids, ww.astype(np.float32)
def rigid(v, bone): ids = np.zeros((len(v), 4), int); ids[:, 0] = INDEX[bone]; w = np.zeros((len(v), 4), np.float32); w[:, 0] = 1; return ids, w
