"""Matters and beings of the universes beyond the twelve regions. Everything is own form; what they share is real matter: edges are worn, surfaces have a grain, light treats all alike."""
from post import *
from scipy.spatial import ConvexHull
def kin_mats():
    basics(); town_mats(); folk_mats(); post_mats()
    mat('chalk', 'plaster', 'ffffff', 'efe8dc', 'd8cdbc', k=(.35, .12), scale=1.2, bump=.7, rough=.78, spec=.45); mat('lacquer', 'flat', 'ffffff', 'f4f0ec', k=(.5,), scale=3, rough=.2, spec=1.1, bump=.15); mat('felt', 'cloth', 'ffffff', 'f0ece4', k=(0, 900, 0), rough=.98, spec=.08, bump=1.4); mat('porcelain', 'flat', 'f6f4ef', 'e9e6df', k=(.6,), scale=2.2, rough=.16, spec=1.15, bump=.1)
    mat('oakblock', 'wood', 'c08a50', '94632f', '8a7a50', k=(.5, 0, .05), bump=.9, rough=.7, spec=.5); mat('walnut', 'wood', '6b4730', '4a2f1f', '5a4a38', k=(.5, 0, .05), bump=.9, rough=.65, spec=.5); mat('maple', 'wood', 'e6cda0', 'cfae78', 'b8a070', k=(.5, 0, .05), bump=.8, rough=.72, spec=.45); mat('glaze', 'flat', 'ffffff', 'dcdcd8', k=(1,), scale=1.6, rough=.22, spec=1.1, bump=.35); mat('blockglass', 'ice', '7fc4d8', '4a1c10', 'eefaff', k=(0, .35, .03, .02), rough=.05)
    mat('pearl', 'flat', 'ecd9cf', 'c6b2d0', k=(1,), scale=.7, rough=.3, spec=1.3, bump=.5); mat('membrane', 'flat', 'f0a878', 'd87a5c', k=(1,), scale=.5, rough=.5, spec=.7, trans=.62, bump=.6); mat('membranecool', 'flat', '9fc8d8', '7a90c0', k=(1,), scale=.7, rough=.45, spec=.7, trans=.6, bump=.4); mat('honey', 'ice', 'e09030', '103880', 'fff0c0', k=(0, .9, .02, .04), rough=.08)
    mat('bronzeold', 'metal', '9a7448', '4f8070', k=(.85, 0), rough=.48, scale=.6, bump=1.3); mat('copper', 'metal', 'c27a4a', '5a8a78', k=(.35, 0), rough=.36, scale=1.4, bump=.8); mat('brasskin', 'metal', 'd0a654', '7a6230', k=(.3, 0), rough=.28, scale=3); mat('darkiron', 'metal', '4a4c50', '5a3e2c', k=(.45, 0), rough=.5, scale=2, bump=1); mat('goldline', 'metal', 'e0b050', '9a7430', k=(.1, 0), rough=.24, scale=4)
    mat('glowwarm', 'flat', 'ffffff', e='ffae58', power=9, light=True, bump=0); mat('glowcool', 'flat', 'ffffff', e='8fd8ff', power=8, light=True, bump=0); mat('glowmint', 'flat', 'ffffff', e='90ffc8', power=6, light=True, bump=0); mat('glowrose', 'flat', 'ffffff', e='ff7aa0', power=6, light=True, bump=0); mat('dark_', 'flat', '060607', rough=.7, spec=.4); mat('starskin', 'flat', '0a1030', '1a1440', k=(1,), scale=.2, rough=.12, spec=1.4, bump=0)
    for n, c in (('glassrose', 'f0506a'), ('glassblue', '3f7fe0'), ('glassgold', 'f0b030'), ('glassmint', '50c8a0')): mat(n, 'glass', 'ffffff', c=c, rough=.03)

# ---------------------------------------------------------------- shapes
def cham(P, b=.03, uvs=1.):
    """Convex body around points with cut edges, so that light finds them."""
    P = np.asarray(P, float); H = ConvexHull(P); k = np.round(H.equations, 4); G_ = {}; [G_.setdefault(tuple(e), set()).update(q) for e, q in zip(k, H.simplices)]; Q = []
    for e, q in G_.items(): V = P[list(q)]; c = V.mean(0); d = c-V; L = np.linalg.norm(d, axis=1, keepdims=True); Q.append(V+d/np.maximum(L, 1e-9)*np.minimum(b*1.35, L*.45))
    Q = np.concatenate(Q) if b > 0 else P; H = ConvexHull(Q); f = H.simplices.copy(); a, b_, c = (Q[f[:, i]] for i in range(3)); n = np.cross(b_-a, c-a); s = (n*H.equations[:, :3]).sum(1) < 0; f[s] = f[s][:, ::-1]; v = Q[f].reshape(-1, 3); n = np.repeat(H.equations[:, :3], 3, 0); ax = np.abs(n).argmax(1); uv = np.where((ax == 0)[:, None], v[:, [2, 1]], np.where((ax == 1)[:, None], v[:, [0, 2]], v[:, [0, 1]])); return Mesh(v, np.arange(len(v)).reshape(-1, 3), n, uv*uvs)
PHI = (1+5**.5)/2
def solid(kind, r=1.):
    """Corner points of the regular bodies, radius r."""
    c = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    p = dict(tetra=[(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], cube=c, octa=[(q if i == 0 else 0, q if i == 1 else 0, q if i == 2 else 0) for i in range(3) for q in (-1, 1)], icosa=[t for a in (-1, 1) for b in (-PHI, PHI) for t in ((0, a, b), (a, b, 0), (b, 0, a))], dodeca=c+[t for a in (-1/PHI, 1/PHI) for b in (-PHI, PHI) for t in ((0, a, b), (a, b, 0), (b, 0, a))])[kind]
    p = np.array(p, float); return p/np.linalg.norm(p, axis=1).max()*r
def turn_(d): from kit import frame as f; return f((0, 0, 0), d)[:3, :3]
def prism(n, r, h, r2=None, turn=0): a = np.arange(n)*2*pi/n+math.radians(turn); r2 = r if r2 is None else r2; return np.concatenate([np.stack([np.cos(a)*r, 0*a, np.sin(a)*r], 1), np.stack([np.cos(a)*r2, 0*a+h, np.sin(a)*r2], 1)])
def ring(R_, r, seg=48, k=10, arc=360): a = np.radians(np.linspace(0, arc, seg)); return tube(np.stack([np.cos(a)*R_, np.sin(a)*R_, 0*a], 1), r, k, caps=arc < 360)
def gear(r=1., teeth=16, t=.3, depth=.18, spokes=6, hub=.2, rim=.72):
    """Wheel in the xy plane, axle along z: rim with teeth, spokes, hub."""
    o = []; w = 2*pi/teeth
    for k in range(teeth): a = k*w; o += [(math.cos(a+q*w)*s, math.sin(a+q*w)*s) for q, s in ((-.27, r*(1-depth)), (-.16, r), (.16, r), (.27, r*(1-depth)))]
    n = len(o); P = np.array(o); I_ = P/np.linalg.norm(P, axis=1, keepdims=True)*r*rim; v = []; f = []
    for z in (-t/2, t/2): v += [np.c_[P, np.full(n, z)], np.c_[I_, np.full(n, z)]]
    v = np.concatenate(v); i = np.arange(n); j = (i+1) % n; q = lambda a, b, c, d: np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); f = np.concatenate([q(i, j, j+n, i+n), q(2*n+i, 3*n+i, 3*n+j, 2*n+j), q(i, 2*n+i, 2*n+j, j), q(n+i, n+j, 3*n+j, 3*n+i)]); m = [Mesh(v, f).flat()]
    m += [cyl(r*hub, t*1.35, 24).at(M=T((0, 0, -t*.67), 0, 1, 90)) if False else lathe([(.001, t*.75), (r*hub*.8, t*.75), (r*hub, t*.6), (r*hub, -t*.6), (r*hub*.8, -t*.75), (.001, -t*.75)], 26).at(M=T((0, 0, 0), 0, 1, 90))]; [m.append(beam((math.cos(a)*r*hub*.8, math.sin(a)*r*hub*.8, 0), (math.cos(a)*r*(rim+.03), math.sin(a)*r*(rim+.03), 0), r*.12, t*.55, .02*r, (0, 0, 1))) for a in np.arange(spokes)*2*pi/max(spokes, 1)]; return join(m)
def brick(w, h, d, at=(0, 0, 0), b=.03): return box(w, h, d, at, b, seedoff=int(abs(at[0]*7+at[1]*13+at[2]*5)) % 97)

# ---------------------------------------------------------------- beings
def kanter(kind=0, h=2.2, cols=((.93, .45, .3), (.16, .36, .42), (.95, .88, .74))):
    """Geometric being: bodies that keep each other in the air. No face; the eye is the one part that glows."""
    s = h/2.2; m = Model(); A, B, C_ = cols; e = .022
    if kind == 0: # tall one: double pyramid as trunk, two wedges as shoulders, ring as head
        m.add('chalk', cham(np.concatenate([prism(6, .1, .02), prism(6, .34, .02)+[0, .72, 0], prism(6, .2, .02)+[0, 1.05, 0]]), e).at(0, .42, 0).tint(A)); m.add('goldline', cham(prism(6, .345, .035), .008).at(0, 1.13, 0)); m.add('chalk', cham(prism(3, .16, .34, .02), e).at(0, .3, 0, 0, (1, -.8, 1)).tint(B)); m.parts[-1] = ('chalk', cham(prism(3, .02, .3, .17), e).at(0, .02, 0).tint(B))
        [m.add('chalk', cham(prism(4, .17, .3, .05, 45), e).at(M=T((q*.47, 1.32, 0), 0, 1, 0, -q*24)).tint(B)) for q in (-1, 1)]; [m.add('chalk', cham(prism(5, .04, .42, .085), e*.7).at(M=T((q*.58, .74, .1), 0, 1, -16, q*6)).tint(C_)) for q in (-1, 1)]; [m.add('goldline', cham(solid('octa', .075), .008).at(q*.62, .62, .16)) for q in (-1, 1)]; m.add('chalk', ring(.2, .055, 9, 4).flat().at(0, 1.84, 0).tint(C_)); m.add('glowwarm', ball(.062, 2, (0, 1.84, 0)))
    if kind == 1: # broad one: cube on its corner between plates
        m.add('chalk', cham(solid('cube', .52) @ turn_((1, 1, 1)), e).at(0, .98, 0).tint(B)); [m.add('chalk', cham(prism(4, .3, .07, .3, 45), .015).at(M=T((q*.62, .95, 0), 0, 1, 0, 90)).tint(A)) for q in (-1, 1)]; [m.add('goldline', cham(solid('tetra', .13), .01).at(M=T((q*.36, .16, .12), 20*q)).tint((1, 1, 1))) for q in (-1, 1)]; [m.add('chalk', cham(prism(3, .16, .2, .07), .015).at(q*.36, 0, 0).tint(C_)) for q in (-1, 1)]; m.add('chalk', cham(prism(8, .2, .12), .015).at(0, 1.64, 0).tint(C_)); m.add('glowwarm', box(.2, .035, .02, (0, 1.69, .185)))
    if kind == 2: # small, quick: twelve pentagons on a drop
        m.add('chalk', cham(solid('dodeca', .3), .018).at(0, .62, 0).tint(A)); m.add('chalk', cham(prism(5, .02, .3, .15), .015).at(0, 0, 0).tint(B)); m.add('goldline', cham(prism(5, .16, .02), .005).at(0, .31, 0)); [m.add('chalk', cham(prism(3, .09, .34, .02), .01).at(M=T((q*.36, .7, -.02), 0, 1, 10, -q*52)).tint(C_)) for q in (-1, 1)]; m.add('glowwarm', ball(.045, 2, (0, .68, .27)))
    return Model().put(m, T((0, 0, 0), 0, s)).done()
def setzling(seed=0, h=1.7, wave=False):
    """Block being: laid, not grown. Woods and glazed stone, brass dowels, a gap at every joint, because every part can be taken off."""
    rng = R(seed); m = Model(); W = ['oakblock', 'walnut', 'maple']; G_ = [(.18, .42, .46), (.78, .36, .2), (.88, .7, .3), (.86, .84, .78), (.35, .48, .3)]; g = lambda: G_[int(rng.integers(5))]; a, b, c = W[seed % 3], W[(seed+1) % 3], W[(seed+2) % 3]; add = lambda mt, w, hh, d, at, M=None, col=None: m.add(mt, brick(w, hh, d, (0, 0, 0), .018).tint(col or (1, 1, 1)), (T(at) if M is None else M)); col = g()
    for q in (-1, 1): add(a, .2, .16, .3, (q*.15, 0, .03)); add('glaze', .15, .24, .16, (q*.15, .175, 0), None, col); add(b, .18, .2, .19, (q*.15, .43, 0))
    add(a, .52, .17, .3, (0, .645, 0)); add('glaze', .44, .13, .27, (0, .83, 0), None, col); add(c, .6, .3, .34, (0, .975, 0)); add(a, .3, .06, .24, (0, 1.29, 0)); add(b, .4, .27, .34, (0, 1.365, 0)); add('glaze', .44, .06, .38, (0, 1.65, 0), None, col); add(a, .2, .1, .2, (-.06, 1.72, -.03))
    m.add('dark_', box(.26, .05, .02, (0, 1.48, .166))); [m.add('glowwarm', box(.035, .035, .02, (q*.075, 1.4875, .172))) for q in (-1, 1)]; [m.add('goldline', lathe([(.001, .008), (.022, .006), (.026, 0)], 14).at(M=T((x, y, .171), 0, 1, 90))) for x, y in ((-.24, 1.21), (.24, 1.21), (-.24, 1.03), (.24, 1.03))]
    for q in (-1, 1):
        up = wave and q == 1; A = T((q*.4, 1.2, 0), 0, 1, -18 if not up else -150, q*7); m.add(b, brick(.17, .3, .18, (0, -.3, 0), .018), A); m.add('glaze', brick(.13, .06, .14, (0, -.375, 0), .012).tint(col), A); B = A @ T((0, -.38, 0), 0, 1, -28); m.add(a, brick(.15, .26, .16, (0, -.27, 0), .018), B); m.add(c, brick(.19, .13, .2, (0, -.415, 0), .018), B)
    return Model().put(m, T((0, 0, 0), 0, h/1.82)).done()
STRIPES = (((.93, .36, .28), (.98, .93, .84)), ((.1, .22, .42), (.96, .74, .26)), ((.42, .76, .66), (.98, .93, .84)), ((.95, .72, .24), (.93, .36, .28)))
def bands(r, cols, n=7, seg=48, mt='lacquer'):
    """Ball with painted bands."""
    m = Model(); e = np.linspace(-pi/2, pi/2, n+1)
    for k in range(n): t = np.linspace(e[k], e[k+1], 9); m.add(mt, lathe([(max(math.cos(x), .0005)*r, math.sin(x)*r) for x in t[::-1]], seg).tint(cols[k % len(cols)]))
    return m
def kuller(seed=0, h=1.1, lean=0.):
    """Rolling being: three balls that never let go of each other. The lowest rolls, the others keep their balance; two felt ears show the mood."""
    c = STRIPES[seed % 4]; r = h/2.95; m = Model(); up = T((0, 0, 0), 0, 1, lean); Y = [r, r*2.55, r*3.62-.0]; rr = [r, r*.66, r*.46]; tilt = [(35, 20), (8, -14), (0, 6)]
    for k in range(3): m.put(bands(rr[k], c if k != 1 else c[::-1], (7, 5, 3)[k]), T((0, Y[k], 0), 0, 1, lean*(1+k*.6)) @ T((0, 0, 0), 0, 1, *tilt[k]) if k < 2 else T((0, Y[k], 0)))
    H = Y[2]; m.add('goldline', ring(r*.5, r*.05, 40, 8).at(M=T((0, Y[1]-r*.62, 0), 0, 1, 90))); m.add('goldline', ring(r*.36, r*.04, 36, 8).at(M=T((0, Y[2]-r*.36, 0), 0, 1, 90))); [m.add('dark_', ball(1, 2, (0, 0, 0)).at(M=T((q*r*.17, H+r*.06, r*.405), 0, (r*.07, r*.13, r*.05)))) for q in (-1, 1)]
    [m.add('felt', tube([(q*r*.2, H+r*.38, 0), (q*r*.34, H+r*.72, -r*.05), (q*r*.62, H+r*.86, -r*.12)], [r*.1, r*.09, r*.05], 10).tint(c[0])) for q in (-1, 1)]; [m.add('goldline', ball(r*.1, 2, (q*r*.64, H+r*.86, -r*.12))) for q in (-1, 1)]; return m.done()
def zehrer(seed=0, L=1.5):
    """Being from inside the great sleeper: soft, pearly, lives on what is worn out. Frills breathe for it."""
    rng = R(seed); t = np.linspace(0, 1, 9); P = np.stack([.1*np.sin(t*6+seed), .3+.16*np.sin(t*pi)+.34*t**3, (t-.45)*L*1.0], 1); r = .19*np.sin(np.clip(t*.86+.1, 0, 1)*pi)**.7*L/1.5+.03; b = [(P[i], P[i+1], r[i], r[i+1]) for i in range(8)]; m = Model(('pearl', blob(b, .05, .026, .02, seed)))
    for q in (-1, 1):
        u = np.linspace(.04, .93, 70)[:, None]; w = np.linspace(0, 1, 9)[None]; C_ = np.stack([np.interp(u[:, 0], t, P[:, i]) for i in range(3)], 1); rr = np.interp(u[:, 0], t, r); amp = .34*np.sin(u*pi)**.6*L/1.5; X = C_[:, :1]+q*(rr[:, None]*.85+amp*w); Y = C_[:, 1:2]-.02-.16*w**1.5+.075*w*np.sin(u*58+q+seed); Z = C_[:, 2:3]+.03*w*np.sin(u*41+1); m.add('membrane' if seed % 2 else 'membranecool', grid_mesh(X, Y, Z))
    h = P[-1]; [m.add('pearl', tube([h+[q*.05, .06, .02], h+[q*.12, .26, .05], h+[q*.2, .36, .16]], [.016, .011, .008], 7)) for q in (-1, 1)]; [m.add('glowmint', ball(.03, 2, tuple(h+[q*.2, .37, .17]))) for q in (-1, 1)]; [m.add('glowmint', ball(.013, 1, tuple(P[k]+[q*r[k]*.75, r[k]*.72, 0]))) for k in range(1, 8) for q in (-1, 1)]; return m.done()
def glocke(seed=0, h=2.4, lit=True):
    """Lamp keeper from Thalm: a clear bell that hangs in water or in damp air, ribbons, and inside the lamp it lives by."""
    rng = R(seed); s = h/2.4; a = np.linspace(0, 2*pi, 61)[None]; t = np.linspace(0, 1, 22)[:, None]; th = t*1.75; rad = .46*np.sin(th)**.85*(1+.045*t**3*np.cos(a*10)); m = Model(('membranecool', grid_mesh(rad*np.cos(a), 1.95+.4*np.cos(th)+0*a, rad*np.sin(a)))); m.add('brasskin', ring(.1, .014, 28, 7).at(M=T((0, 1.9, 0), 0, 1, 90))); lit and m.add('glowwarm', ball(.085, 2, (0, 1.88, 0))); m.add('brasskin', tube([(0, 2.33, 0), (0, 1.95, 0)], .012, 6)); [m.add('pearl', tube([(math.cos(q)*.1, 1.9, math.sin(q)*.1), (math.cos(q)*.13, 1.7, math.sin(q)*.13), (math.cos(q)*.05, 1.5, math.sin(q)*.05)], [.02, .03, .012], 8)) for q in np.arange(5)*1.2566]
    for k in range(13):
        q = k*2*pi/13+rng.uniform(-.1, .1); L = rng.uniform(1.1, 1.75); u = np.linspace(0, 1, 26)[:, None]; w = np.linspace(-1, 1, 3)[None]; r0 = .43 if k % 2 else .2; wob = .07*np.sin(u*9+k*2+seed); wd = (.012 if k % 2 else .035)*(1-u*.7); c, sn = math.cos(q), math.sin(q); X = (r0*(1-.35*u)+wob)*c-w*wd*sn; Z = (r0*(1-.35*u)+wob)*sn+w*wd*c+.12*u**2; m.add('membrane' if k % 2 == 0 else 'membranecool', grid_mesh(X, 1.8-L*u+0*w, Z))
    return Model().put(m, T((0, 0, 0), 0, s)).done()
def aufzieher(seed=0, h=2.7):
    """Being of the great clockwork: three stilts, a cage of wheels instead of a chest, a key in the back that somebody else has to turn."""
    s = h/2.7; m = Model(); rng = R(seed)
    for k, a in enumerate((90, 210, 330)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); m.add('darkiron', tube([(c*.14, 1.35, q*.14), (c*.36, .78, q*.36)], [.026, .02], 9)); m.add('brasskin', ball(.045, 2, (c*.36, .78, q*.36))); m.add('darkiron', tube([(c*.36, .78, q*.36), (c*.3, .05, q*.3)], [.02, .012], 9)); m.add('brasskin', lathe([(.001, .05), (.03, .045), (.06, .012), (.06, 0)], 16).at(c*.3, 0, q*.3))
    m.add('copper', lathe([(.02, 1.26), (.16, 1.3), (.2, 1.36), (.19, 1.4)][::-1], 28)); m.add('copper', lathe([(.12, 2.12), (.19, 2.06), (.215, 2.0), (.2, 1.97)], 28)); [m.add('brasskin', tube([(math.cos(a)*.195, 1.38, math.sin(a)*.195), (math.cos(a)*.26, 1.68, math.sin(a)*.26), (math.cos(a)*.205, 1.99, math.sin(a)*.205)], .009, 6)) for a in np.arange(8)*pi/4+.2]
    for r, x, y, z, a, n in ((.17, .02, 1.63, .02, 15, 18), (.1, -.09, 1.82, .06, 15, 12), (.11, .1, 1.83, -.05, 100, 12), (.08, .08, 1.48, .08, 60, 10)): m.add('brasskin', gear(r, n, .03, .16, 5).at(M=T((x, y, z), a)))
    m.add('glowwarm', ball(.035, 2, (0, 1.66, 0))); m.add('porcelain', ball(1, 3, (0, 0, 0)).at(M=T((0, 2.35, .01), 0, (.125, .165, .125)))); [m.add('dark_', ball(1, 2, (0, 0, 0)).at(M=T((q*.045, 2.38, .115), 0, (.018, .03, .02)))) for q in (-1, 1)]; m.add('copper', lathe([(.001, 2.62), (.03, 2.58), (.05, 2.53), (.15, 2.48), (.155, 2.46), (.12, 2.46)], 26)); m.add('darkiron', tube([(0, 2.1, 0), (0, 2.22, 0)], .03, 8))
    K = T((0, 1.68, -.2)); m.add('brasskin', tube([(0, 0, 0), (0, 0, -.24)], .018, 8), K); [m.add('brasskin', ring(.085, .02, 24, 8).at(M=T((q*.085, 0, -.3), 90, 1)), K @ T((0, 0, 0), 0)) for q in (-1, 1)]
    for q in (-1, 1): e = np.array([q*.44, 1.62, .1]); hd = np.array([q*.4, 1.3, .36]); m.add('darkiron', tube([(q*.2, 1.98, 0), e], [.022, .017], 8)); m.add('brasskin', ball(.034, 2, tuple(e))); m.add('darkiron', tube([e, hd], [.017, .012], 8)); [m.add('brasskin', tube([hd, hd+[d*.03, -.05, .07], hd+[d*.02, -.11, .08]], [.009, .008, .004], 6)) for d in (-1, 0, 1)]
    return Model().put(m, T((0, 0, 0), 0, s)).done()
def hallwesen(seed=0, h=1.9):
    """Being of sound: rings of thin porcelain, wide where it is loud. It leans towards whoever speaks."""
    rng = R(seed); m = Model(); n = 34; t = np.linspace(0, 1, n); w = .1+.26*np.abs(np.sin(t*pi*2.2+.5))*(1-t*.35)*np.sin(np.clip(t*1.1+.06, 0, 1)*pi)**.4
    for k in range(n): y = t[k]*h*.9+.03; x = .1*math.sin(t[k]*4+seed)*t[k]; m.add('porcelain' if k % 9 != 4 else 'goldline', lathe([(w[k]*.55, .004), (w[k]*.97, .013), (w[k], .006), (w[k]*.97, -.002), (w[k]*.55, .0)], 40).at(x, y, .06*math.cos(t[k]*5+seed)*t[k]))
    m.add('glowcool', ball(.05, 2, (.1*math.sin(3.4+seed)*.85, h*.79, .02))); return m.done()
def makler(pose='talk', t=.4, seed=0):
    """Broker from the borrowed land: sold his own colour long ago. A coat of drawers, jars with properties at the belt."""
    m, F = person('base_m2', pose, t, None, 0, ['tycoon'], None, {}, (), bones=True); m.parts = [('chalk' if n != 'eye' else n, Mesh(x.v, x.f, x.n, None, np.tile(np.array([.62, .62, .65, 1.], np.float32), (len(x.v), 1)))) for n, x in m.parts]; m.put(cloakmesh(F, .22, (.62, .62, .66), open_=40, flare=.36, seed=seed)); m.put(hat(F, 'wide', (.5, .5, .54))); C_ = F['hips']; [(m.add('glassmint' if k % 3 == 0 else 'glassrose' if k % 3 == 1 else 'glassgold', lathe([(.03, .1), (.034, .085), (.034, 0), (.001, 0)], 14).at(M=C_ @ T((math.sin(a)*.2, -.08, math.cos(a)*.17)))), m.add(('glowmint', 'glowrose', 'glowwarm')[k % 3], ball(.018, 1, (0, .045, 0)).at(M=C_ @ T((math.sin(a)*.2, -.08, math.cos(a)*.17))))) for k, a in enumerate(np.linspace(-1.3, 1.3, 6))]; return m.done()
