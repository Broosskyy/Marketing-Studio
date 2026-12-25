"""The armour of the Oath Knight as game models. The plates are the ones of the concept picture (Tools/concept/fig_a.py, A1), cut to the body the game animates.
  python armour.py [body] [sword] [shield]   writes Resources/Models/beings/oathknight.nxm (skinned to the hero skeleton, two levels of detail), oath_sword.nxm, oath_shield.nxm
Every part is a distance field: a fine surface is found block by block, thinned by clustering (own quadric per cluster, front and back of a thin plate never fall together),
put back onto the exact surface and shaded by rays. No Blender."""
from still import *
import json, struct, time, zlib
from kit import *
from scipy.spatial import cKDTree
QUICK = 'quick' in sys.argv       # a rough surface for looking, not for the game
OUT = os.environ.get('NEXUS_OUT') or os.path.join(TOOLS, '..', 'Unity/Assets/Nexus/Resources/Models/beings')       # NEXUS_OUT: another folder, for looking at a draft

# ---------------------------------------------------------------- distance field to triangles
def surface(n, h, B=24):
    from skimage.measure import marching_cubes
    lo = n.lo-h*1.5; hi = n.hi+h*1.5; dim = np.maximum(np.ceil((hi-lo)/(h*B)).astype(int), 1); g = np.stack(np.meshgrid(*[np.arange(k) for k in dim], indexing='ij'), -1).reshape(-1, 3); c = lo+(g+.5)*h*B; keep = []
    for s in range(0, len(c), 40000): keep.append(np.abs(n.ev(c[s:s+40000])) < h*B*.5*1.7321*1.35+.012)
    g = g[np.concatenate(keep)]; e = np.arange(B+1)*h; L = np.stack(np.meshgrid(e, e, e, indexing='ij'), -1).reshape(-1, 3); V_, F_, k = [], [], 0
    for b in g:
        d = n.ev(lo+b*h*B+L).reshape(B+1, B+1, B+1)
        if d.min() >= 0 or d.max() <= 0: continue
        v, f, *_ = marching_cubes(d.astype(np.float32), 0.0, gradient_direction='ascent'); V_.append(np.rint((v+b*B)*4096).astype(np.int64)); F_.append(f+k); k += len(v)
    if not V_: return np.zeros((0, 3)), np.zeros((0, 3), int)
    v = np.concatenate(V_); f = np.concatenate(F_); u, i = np.unique(v[:, 0]*(1 << 42)+v[:, 1]*(1 << 21)+v[:, 2], return_inverse=True); w = np.zeros((len(u), 3)); w[i.ravel()] = v; f = i.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; return lo+w/4096*h, f
def slope(n, p, e=.0006):
    T_ = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float); g = sum(t*n.ev(p+t*e)[:, None] for t in T_); return g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
def reduce(n, v, f, cell):
    """One point per cell and side. It sits where the planes of its triangles meet, so rims stay rims."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; fn = np.cross(b-a, c-a); ar = np.linalg.norm(fn, axis=1); fn /= np.maximum(ar[:, None], 1e-15); vn = slope(n, v); ax = np.abs(vn).argmax(1); side = ax*2+(vn[np.arange(len(v)), ax] > 0); q = np.floor((v-n.lo)/cell).astype(np.int64)+4
    _, k = np.unique(((q[:, 0] << 40)+(q[:, 1] << 20)+q[:, 2])*6+side, return_inverse=True); k = k.ravel(); m = k.max()+1; Q = np.zeros((m, 3, 3)); r = np.zeros((m, 3)); W = np.zeros(m); C_ = np.zeros((m, 3)); NN = ar[:, None, None]*fn[:, :, None]*fn[:, None, :]; d = (fn*a).sum(1)
    for j in range(3): np.add.at(Q, k[f[:, j]], NN); np.add.at(r, k[f[:, j]], (ar*d)[:, None]*fn); np.add.at(W, k[f[:, j]], ar); np.add.at(C_, k[f[:, j]], ar[:, None]*v[f[:, j]])
    C_ /= np.maximum(W, 1e-15)[:, None]; lone = W <= 0
    if lone.any(): first = np.zeros(m, int); first[k] = np.arange(len(v)); C_[lone] = v[first[lone]]
    e = .02*np.maximum(W, 1e-12); p = np.linalg.solve(Q+e[:, None, None]*np.eye(3), (r+e[:, None]*C_)[..., None])[..., 0]; far = np.linalg.norm(p-C_, axis=1) > cell; p[far] = C_[far]; t = k[f]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    t = np.unique(np.sort(t, 1)*0+np.take_along_axis(t, (np.argmin(t, 1)[:, None]+np.arange(3)) % 3, 1), axis=0)
    for _ in range(2): p = p-slope(n, p)*np.clip(n.ev(p), -.003, .003)[:, None]
    N_ = slope(n, p); g = np.cross(p[t[:, 1]]-p[t[:, 0]], p[t[:, 2]]-p[t[:, 0]]); back = (g*N_[t].sum(1)).sum(1) < 0; t[back] = t[back][:, ::-1]; ok = np.linalg.norm(g, axis=1) > 1e-10; u, i = np.unique(t[ok], return_inverse=True); return p[u], i.reshape(-1, 3), N_[u]
def rays(P, N, T, count=48, dist=.35):
    """Open sky seen from every point, 0..1."""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    sc = rs.EmbreeScene(); TriangleMesh(sc, T.astype(np.float32)); h = np.where(np.abs(N[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); U_ = np.cross(h, N); U_ /= np.linalg.norm(U_, axis=1, keepdims=True); W_ = np.cross(N, U_); i = np.arange(count)+.5; z = 1-i/count; r = np.sqrt(1-z*z); p = np.pi*(1+5**.5)*i; acc = np.zeros(len(P)); o = (P+N*.0025).astype(np.float32)
    for a, b, w in zip(r*np.cos(p), r*np.sin(p), z): t = np.asarray(sc.run(o, (U_*a+W_*b+N*w).astype(np.float32), query='DISTANCE')); acc += w*np.where(t < dist, 1-(t/dist)**.6, 0)
    return np.clip(1-acc/z.sum(), 0, 1)

# ---------------------------------------------------------------- what is worn
class Rack:
    """Takes the place of a concept figure: the same outfitting functions hang their parts here, with the bone they follow and how fine they have to be."""
    def __init__(s): s.parts = []; s.bone = 'skin'; s.cell = .0085; s.inner = False
    def add(s, n, mat, frame=None): s.parts.append((n, mat, s.bone, s.cell, s.inner)); return n
    def on(s, bone, cell=.0085, inner=False): s.bone, s.cell, s.inner = bone, cell, inner; return s

def onto(n, pts, d, far=.35, sink=.0015):
    """Points moved along d until they lie on the surface of n: gold and light are laid onto a plate, not beside it."""
    d = nrm(V(*d)); p = np.array(pts, float)-d*far; t = np.zeros(len(p)); go = np.ones(len(p), bool)
    for _ in range(90): e = n.ev(p+d*t[:, None]); go &= t < 2*far; t += np.where(go, np.clip(e, -.01, .02)*.8, 0)
    return p+d*(t+sink)[:, None]
def knot(k=1.):
    """The sign of the oath: three promises, three rings that hold each other."""
    return [[((.066*np.sin(a)+.098*np.sin(t))*k, (.015+.066*np.cos(a)+.098*np.cos(t))*k) for t in np.linspace(0, 2*np.pi, 34)] for a in (0, 2.0944, 4.18879)]
def spline_(p, n=6): from sd import spline; return [(x, z) for x, _, z in spline(np.array([(x, 0, z) for x, z in p], float), n)]
def slab(z0, z1, y=0): return box((0, y, (z0+z1)/2), (1, 1, (z1-z0)/2))

def body(P):
    """A champion seen from ten metres: wide shoulders in three rising shells, a crest, big hands and boots, broad gold edges, and one sign of light on the chest."""
    f = Rack(); k = P.height/1.75; up = lambda a, b: (lambda v: np.clip((v[:, 2]-a)/(b-a), 0, 1))
    f.on('skin', .024).add(P.wear(.010, U(0, r_torso(P, .84, 1.50), r_arm(P, 'r', 0, 1.55), r_arm(P, 'l', 0, 1.55)), None), 'mail'); trousers(f, P, 'leather', .10, .95)
    f.on('neck', .016).add(P.wear(.013, box((0, 0, 1.512), (.105, .3, .034)), None), 'mail')
    # Trunk. The plate follows the chest, only its lower rim gives way to the waist.
    waist = up(1.07, 1.20); trunk = lambda v: dict(chest=.35+.65*waist(v), spine=.65*(1-waist(v))); shell = cuirass(P, 1.075, 1.465, .036, ridge=.022); f.on(trunk, .0135).add(shell, 'steel')
    thick = cuirass(P, 1.071, 1.467, .0415, ridge=.022); f.on(trunk, .0095).add(I(.002, thick, slab(1.068, 1.096)), 'brass')
    # two broad gold bands run from the waist up over the breast to the shoulders and frame the sign
    for s in (1, -1): f.on(trunk, .0095).add(tube(onto(shell, [(s*(.030+.105*t**1.5), 0, 1.10+.32*t) for t in np.linspace(0, 1, 12)], (0, -1, 0)), [.0085, .012, .013, .010], smooth=4), 'brass'); f.add(tube(onto(shell, [(s*(.05+.10*t**1.2), 0, 1.12+.28*t) for t in np.linspace(0, 1, 10)], (0, 1, 0)), .010, smooth=4), 'brass')
    f.on('chest', .0062).add(U(.002, *[tube(onto(shell, [(x, 0, 1.300+z) for x, z in q], (0, -1, 0)), .0074) for q in knot(.55)]), 'brass'); f.on('chest', .0045).add(U(.001, *[tube(onto(shell, [(x, 0, 1.300+z) for x, z in q], (0, -1, 0))+V(0, -.0060, 0), .0031) for q in knot(.55)]), 'glow')
    # the same sign on her back, on a round boss between the two halves of the cape, and the clasps they hang from
    back = lambda q, d, w, z=1.340: tube(onto(shell, [(x, 0, z+y) for x, y in q], (0, 1, 0))+V(0, d, 0), w); circ = lambda r_, x=0, n=30: [(x+r_*np.sin(t), r_*np.cos(t)) for t in np.linspace(0, 2*np.pi, n)]
    f.on('chest', .0085).add(U(.003, back(circ(.080), .004, .0090), back(circ(.065), .002, .0042)), 'brass'); f.on('chest', .0058).add(U(.002, *[back(q, .003, .0058) for q in knot(.33)]), 'brass'); f.on('chest', .0042).add(U(.001, *[back(q, .0082, .0025) for q in knot(.33)]), 'glow')
    f.on('chest', .0095).add(Shell(ell((0, P.J['neck_01'][1]+.002, 1.500), (.122, .122, .075)), .0045) & slab(1.462, 1.530), 'steel'); f.add(Shell(ell((0, P.J['neck_01'][1]+.002, 1.500), (.122, .122, .075)), .0085) & slab(1.518, 1.533), 'brass')
    zf = lambda i: 1.060-.040*i
    for i in range(3):
        z = zf(i); _, cy, rx, ry = P.sect(max(z, .95)); at = {0: lambda v: dict(spine=.6, hips=.4)}.get(i, 'hips'); hoop = lambda t: Loft([(z-.05, 0, cy, rx+.052+.018*i, ry+.054+.014*i), (z+.03, 0, cy, rx+.032+.014*i, ry+.036+.012*i)]).shell(t); f.on(at, .0135, True).add(I(.002, hoop(.0036), box((0, 0, z-.012), (1, 1, .030))), 'dark' if i == 1 else 'steel'); f.on(at, .0095).add(I(.002, hoop(.0070), box((0, 0, z-.038), (1, 1, .0065))), 'brass')
    for s, q in ((1, 'r'), (-1, 'l')):
        # The hanging plates ride on the thigh as far as they lie on it. They end in a point.
        at = lambda v, q=q: {'hips': 1-.75*(1-up(.70, .96)(v)), 'thigh_'+q: .75*(1-up(.70, .96)(v))}; side = plane((0, -.03, .80), (0, -1, .3)); cut = ext([(-.5, 1.0), (.5, 1.0), (.5, .74), (s*.165, .640), (-.5, .74)], 1.0, R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)); half = box((s*.245, 0, .80), (.20, 1, .20)); tas = lambda t: Loft([(.62, s*.140, .012, .122, .134), (.95, s*.108, .010, .116, .132)]).shell(t)
        f.on(at, .0135, True).add(I(.003, tas(.0042), cut, half, side), 'red'); f.on(at, .0095).add(C(.001, I(.002, tas(.0080), cut, half, side), cut.at((0, 0, .019))), 'brass')
    f.on('hips', .011); belt(f, P, 'leather', 1.072/k, .017, .050, 'brass')
    for q, s in (('r', 1), ('l', -1)):
        a, b = P.jp['upperarm_'+q], P.jp['lowerarm_'+q]; d = nrm(b-a); out = V(s, 0, 0); at = lambda v, q=q, a=a, d=d: (lambda t: {'arm_'+q: .50+.45*t, 'clav_'+q: .50-.45*t})(np.clip(((v-a)@d-.02)/.09, 0, 1))
        # three shells, each larger and steeper than the one below: the shoulder rises outwards like a wing that is about to open
        for i, (r, lift, tilt, off) in enumerate(((.116, -.056, 58, .062), (.146, -.010, 40, .052), (.176, .034, 20, .034))):
            D = rot(y=s*tilt); c = a+out*off+V(0, -.004, lift); dome = lambda t: ell((0, 0, 0), (r, r*1.06, r*.74)).shell(t); low = -.012 if i < 2 else -.004; col = ('steel', 'dark', 'red' if q == 'l' else 'steel')[i]
            f.on(at, .0135, True).add(C(.002, dome(.0040), box((0, 0, -1+low), (1, 1, 1))).at(c, D), col); f.on(at, .0095).add(C(.002, dome(.0085), box((0, 0, -1+low), (1, 1, 1)), box((0, 0, 1+low+.017), (1, 1, 1))).at(c, D), 'brass')
            if i == 2:
                # the blade on top, and light in the groove under it
                f.on(at, .0095).add(U(.004, *[ext([(s*x*e, z*e+.012*(e < 1)) for x, z in ((-.095, .085), (-.020, .138), (.070, .178), (.190, .290), (.158, .160), (.166, .070), (.05, .06))], .0085, r=.002, R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)).at((0, y, 0)) for y, e in ((-.066, .80), (0, 1.), (.066, .80))]).at(c, D), 'brass'); m_ = C(.002, dome(.0040), box((0, 0, -1+low), (1, 1, 1))).at(c, D); f.on(at, .0075).add(tube([c+D@V(s*(.060+.0*t), r*1.06*np.sin(t)*.80, r*.74*np.sqrt(max(0, 1-(.060/r)**2-(np.sin(t)*.80)**2))+.002) for t in np.linspace(-1.0, 1.0, 11)], .0052), 'glow')
        c, R = P.limb('lowerarm_'+q); f.on(lambda v, q=q: {'fore_'+q: .65, 'arm_'+q: .35}, .0115).add(U(0, C(.003, ell((0, .008, 0), (.064, .064, .072)).shell(.0038), box((0, -1.0, 0), (1, 1, 1)))).at(c, R), 'steel'); f.add(ext([(-.055, -.03), (-.115, .045), (-.030, .050)], .0060, R=np.stack([V(0, -1, 0), V(0, 0, 1), V(-1, 0, 0)], 1)).at(c, R), 'brass')
        f.on('fore_'+q, .0125); n = len(f.parts); gauntlet(f, P, q, 'steel', 'leather', flare=.040, off=.020); L = np.linalg.norm(P.jp['hand_'+q]-P.jp['lowerarm_'+q])
        # glove and fingers bend with the hand
        for j in range(n, len(f.parts)): p = f.parts[j]; f.parts[j] = (p[0], p[1], 'fore_'+q if j-n in (1, 2) else 'hand_'+q if j-n == 3 else 'skin', .0095 if j-n > 2 else .0125, p[4])
        f.on('fore_'+q, .0095).add(U(0, torus((0, 0, L*.225), .0945*k, .0068), torus((0, 0, L*.62), .069*k, .0052)).at(c, R), 'brass')
        f.on('thigh_'+q, .0135); cuisse(f, P, q, 'steel'); f.on('shin_'+q, .0125); greave(f, P, q, 'steel', off=.026)
        # knee wing, a gold keel down the shin and a turned rim over the boot
        kc, KR = P.limb('calf_'+q); J, F_ = P.J['calf_'+q], P.J['foot_'+q]; f.on('shin_'+q, .0095).add(U(.003, ext([(.052, -.085), (.100, .0), (.132, .105), (.062, .080), (.050, .02)], .0140, R=np.stack([V(0, 1, 0), V(0, 0, -1), V(1, 0, 0)], 1))).at(kc, KR), 'brass'); g = P.wear(.031*k, box((J[0], 0, (J[2]+F_[2])/2), (.14, .5, .19)), None, th=.005*k); f.add(tube(onto(g, [(J[0]+(F_[0]-J[0])*t, 0, J[2]+(F_[2]-J[2])*t) for t in np.linspace(.24, .84, 9)], (0, -1, 0)), [.012, .009, .006], smooth=4), 'brass'); z = J[2]+(F_[2]-J[2])*.74; f.add(I(.002, P.wear(.034*k, box((J[0], 0, z), (.14, .5, .12)), None, th=.007*k), slab(z-.012, z+.012)), 'brass')
        T_, zt = P.J['thigh_'+q], P.J['calf_'+q][2]+.105; f.on('thigh_'+q, .0095).add(I(.002, P.wear(.027*k, box((s*.17, 0, zt), (.155, .5, .10)), None, th=.006*k), slab(zt-.010, zt+.010), plane((0, -.02, 0), (0, -1, 0))), 'brass')
    f.on('skin', .0125); boots(f, P, 'dark', .16, .018, sole='leather'); 
    for q in 'rl': b = P.jp['ball_'+q]; f.on('skin', .0095).add(C(.002, ell(b+V(0, .030, .026), (.057, .082, .050)).shell(.0038), slab(-1, b[2]+.012), box((b[0], b[1]-.96, 0), (1, 1, 1))), 'steel'); f.add(C(.002, ell(b+V(0, .030, .026), (.057, .082, .050)).shell(.0070), slab(-1, b[2]+.012), box((b[0], b[1]-.96, 0), (1, 1, 1)), box((b[0], b[1]+1.056, 0), (1, 1, 1))), 'brass')
    # the golden cord on the shield arm: one knot for every promise
    a, R = P.limb('upperarm_l', .74); f.on('arm_l', .0068).add(U(0, *[torus((0, 0, .013*i), .064-.001*i, .0062).at(a, R@rot(5*i-4, 4)) for i in range(3)]), 'cord'); k0 = a+R@V(.02, .064, .02); f.add(U(0, tube([k0, k0+V(-.012, .008, -.06), k0+V(-.008, .012, -.16), k0+V(-.016, .010, -.23)], .0055, smooth=6), *[ell(k0+V(-.010+.003*i, .010, -.052*i-.03), (.0115, .0115, .013)) for i in range(4)]), 'cord')
    for s in (1, -1): f.on('chest', .008).add(U(.003, cyl((s*.150, .062, 1.452), (s*.154, .084, 1.455), .031, r=.005), torus((s*.153, .082, 1.455), .026, .005, look((0, 1, .1)))), 'brass'); f.on('chest', .0065).add(ell((s*.153, .083, 1.455), (.014, .008, .014)), 'glow')
    helm(f, P); return f
def helm(f, P):
    """Open in front, so that she keeps her face. Cheek plates, a gold brow with a stone, a comb of blades and a plume that runs down the back."""
    h = P.head; lo, hi = h.lo, h.hi; c = V(0, (lo[1]+hi[1])/2, 0); top = P.height; HX = np.stack([V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)], 1); m_ = V(0, P.at('head', (0, .0, .10))[1], top-.108); o = ell((0, m_[1]-.004, m_[2]), (.101, .128, .131)); q = U(.05, o, ell((0, m_[1]-.026, m_[2]-.082), (.084, .090, .070)))
    face = ext([(-.060, top-.250), (-.043, top-.150), (-.072, top-.112), (-.066, top-.078), (0, top-.056), (.066, top-.078), (.072, top-.112), (.043, top-.150), (.060, top-.250), (.040, top-.40), (-.040, top-.40)], .30, R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1), c=(0, .32, 0)); neck = slab(-1, top-.262)
    f.on('head', .0105).add(C(.002, q.shell(.0042), face, neck), 'steel'); f.on('head', .0085).add(C(.001, I(0, C(.002, q.shell(.0078), face, neck), U(0, face.grow(.011), slab(top-.262, top-.247))), box((0, -.93, 0), (0, 0, 0))), 'brass')
    comb = lambda w, d: ext([(-.118, top-.175), (-.196, top-.020), (-.140, top+.092), (-.026, top+.142), (.092, top+.118), (.158, top+.004), (.118, top-.070), (.090, top-.030), (.02, top+.012), (-.060, top-.004), (-.100, top-.070)], w, R=HX, c=(0, m_[1]-.004+d, 0)); f.add(comb(.0062, 0), 'brass')
    for s in (1, -1): f.add(ext([(.052, top-.118), (.010, top-.050), (-.066, top+.046), (-.190, top+.128), (-.128, top+.006), (-.166, top-.004), (-.070, top-.088), (-.050, top-.130)], .0050, R=HX@rot(y=0)).at((s*.111, m_[1]-.004, 0), rot(z=s*16)), 'brass')
    f.on('head', .0065).add(ell((0, m_[1]+.124, top-.050), (.013, .008, .021)), 'glow')
    # the plume
    p0 = V(0, m_[1]-.050, top+.070); f.on('head', .0135).add(Disp(tube([p0, p0+V(0, -.085, .100), p0+V(0, -.200, .095), p0+V(0, -.300, -.005), p0+V(0, -.350, -.150), p0+V(0, -.345, -.330)], [.024, .044, .056, .054, .040, .008], .01, smooth=6), 'sin(p.x*260.+p.y*24.)*sin(p.z*30.+p.y*50.+p.x*90.)', .0085, .7), 'plume')
def turned(parts, R): return [(n.at((0, 0, 0), R), m_, b, c, i) for n, m_, b, c, i in parts]
def blade():
    """Grip along z like every blade of the game, edges to +-y, the hand holds it 2.6 cm below the guard. Wide enough to be seen from ten metres, with a river of light down the middle."""
    f = Rack().on(None, .0085); R = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1); L = 1.24; out = [(-.034, .0), (-.052, .06), (-.047, .20), (-.062, .92), (-.050, 1.06), (0, L), (.050, 1.06), (.062, .92), (.047, .20), (.052, .06), (.034, .0)]
    b = I(.0008, ext(out, .0085, bev=-.0060, r=.0004, R=R), slab(0, 2)); groove = Sym(I(.001, ext([(-.013, .09), (-.017, .88), (0, 1.02), (.017, .88), (.013, .09)], .02, R=R).at((0, 0, 0)), box((0, 1.0045, 0), (1, 1, 2)))); f.add(C(.001, b, ext([(-.013, .09), (-.017, .88), (0, 1.02), (.017, .88), (.013, .09)], .0035, R=R).at((0, .0085, 0)), ext([(-.013, .09), (-.017, .88), (0, 1.02), (.017, .88), (.013, .09)], .0035, R=R).at((0, -.0085, 0))), 'blade')
    f.on(None, .0080).add(ext([(-.0115, .10), (-.0150, .875), (0, 1.00), (.0150, .875), (.0115, .10)], .0062, R=R), 'glow')
    f.on(None, .0075).add(U(.006, *[ext([(s*x, z) for x, z in ((.0, -.020), (.060, -.018), (.120, .008), (.178, .070), (.128, .046), (.075, .034), (.040, .075), (.0, .050))], .0120, bev=0, r=.002, R=R) for s in (1, -1)]), 'guard'.replace('guard', 'brass')); f.add(U(.003, cyl((0, 0, -.215), (0, 0, -.018), .0150, .0165).disp('sin(p.z*420.+atan2(p.x,p.y)*1.)', .0011)), 'leather'); f.add(U(.004, ell((0, 0, -.236), (.030, .021, .028)), cone((0, 0, -.25), (0, 0, -.285), .012, .003)), 'brass')
    f.on(None, .0060).add(ell((0, 0, .018), (.021, .0185, .021)), 'glow'); return turned(f.parts, rot(x=-90)@rot(z=90))      # the file is z up, the game wants the blade along its z
def plate():
    """Face to +y (the game's +z after the turn), upright, the hand in the middle. A tall shield with a point, a gold frame, and the sign in light."""
    f = Rack().on(None, .021); rad = .52; R = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1); shape = lambda e: ext([(s*x*e+(0 if x == 0 else -s*(1-e)*.0), z*e) for s, l in ((1, ((0, .600), (.150, .545), (.335, .600), (.318, .250), (.280, -.160), (.165, -.480), (0, -.700))), (-1, ((.165, -.480), (.280, -.160), (.318, .250), (.335, .600), (.150, .545)))) for x, z in l], 1.0, r=.004, R=R)
    skin = lambda t: I(.002, cyl((0, -rad, -2), (0, -rad, 2), rad, r=.001).shell(t), plane((0, -rad*.55, 0), (0, -1, 0))); surf = lambda x, z, d=.009: V(x, np.sqrt(rad**2-x*x)-rad+d, z)
    f.add(I(.003, skin(.007), shape(.985)), 'red'); f.on(None, .0125).add(C(.001, I(.003, skin(.0135), shape(1.)), shape(.900)), 'steel'); f.on(None, .0095).add(C(.001, I(.002, skin(.0165), shape(.915)), shape(.878)), 'brass')
    # rays of gold from the middle to the corners, a round boss, and the sign on it
    for x, z in ((.255, .455), (-.255, .455), (.215, -.215), (-.215, -.215)): f.on(None, .0095).add(tube([surf(x*t, z*t+.06*(1-t), .006) for t in np.linspace(.62, 1., 6)], [.017, .009]), 'brass')
    f.on(None, .0095).add(U(.002, *[tube([surf(rr*np.sin(t), .06+rr*np.cos(t), .008) for t in np.linspace(0, 2*np.pi, 40)], w) for rr, w in ((.190, .0110), (.160, .0050))]), 'brass'); f.on(None, .0075).add(U(.003, *[tube([surf(x, z+.045, .010) for x, z in q], .0115) for q in knot(.80)]), 'brass'); f.on(None, .0050).add(U(.001, *[tube([surf(x, z+.045, .0195) for x, z in q], .0042) for q in knot(.80)]), 'glow')
    f.on(None, .0085).add(balls([surf(s*x, z, .015) for s in (1, -1) for x, z in ((.302, .50), (.296, .28), (.276, .02), (.240, -.24), (.110, -.555))], .0125), 'brass'); f.on(None, .011).add(tube([V(-.10, -.030, 0), V(-.05, -.062, 0), V(.05, -.062, 0), V(.10, -.030, 0)], .011, smooth=8), 'leather'); return [(n.at((0, .075, -.02)), m_, b, c, i) for n, m_, b, c, i in f.parts]

# ---------------------------------------------------------------- to a file
def weigh(P, spec, v, names, tree):
    w = np.zeros((len(v), len(names)))
    if spec == 'skin': d, i = tree.query(v, k=6); q = 1/np.maximum(d, 1e-4)**2; q /= q.sum(1, keepdims=True); w = (P.fit.w[P.used[i]]*q[..., None]).sum(1)
    else:
        for n, x in (spec(v) if callable(spec) else {spec: 1.}).items(): w[:, names.index(n)] = x
    i = np.argsort(-w, 1)[:, :4]; q = np.take_along_axis(w, i, 1); return i.astype(np.uint8), (q/q.sum(1, keepdims=True)).astype('<f4')
def write(name, parts, P=None, lods=((1.3, ''), (2.7, '_lod1')), pre='oath_', big=1):
    """big: how many times larger than a person, for the fineness of the surface and the reach of the shade."""
    if QUICK: lods = lods[:1]
    names = P.fit.names if P is not None else []; tree = None
    if hasattr(P, 'v'): P.used = np.unique(H.F[H.faces('body')]); tree = cKDTree(P.v[P.used])
    fine = []
    for n, mat, bone, cell, inner in parts:
        t = time.time(); v, f = surface(n, min((.0033 if cell < .02 else .0055)*(big*2 if big > 1 else 1), cell*.36) if not QUICK else min(cell*.5, .0048*big*2)); fine.append((v, f)); print(f'  {mat:8} {len(f):8d} fine {time.time()-t:5.1f} s', flush=True)
    buf = bytearray(); meshes, nodes = [], []
    for lod, (coarse, tag) in enumerate(lods):
        G = [reduce(n, v, f, cell*coarse) for (n, mat, bone, cell, inner), (v, f) in zip(parts, fine)]; T = np.concatenate([v[f] for v, f, _ in G]); groups = {}
        for j, ((n, mat, bone, cell, inner), (v, f, nn)) in enumerate(zip(parts, G)):
            ao = rays(v, nn, T, 48, .35*big); open_ = rays(v, nn, T, 32, .05*big) if not inner else np.ones(len(v)); f = f[~(open_[f] < .16).all(1)] if P is not None else f
            # wear: outside bends of the plate, found by comparing with the neighbours
            e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); r = np.zeros(len(v)); c = np.zeros(len(v)); d = v[e[:, 1]]-v[e[:, 0]]; L = np.linalg.norm(d, axis=1)+1e-9; b = -(nn[e[:, 0]]*d).sum(1)/L; np.add.at(r, e[:, 0], b); np.add.at(c, e[:, 0], 1); np.add.at(r, e[:, 1], (nn[e[:, 1]]*d).sum(1)/L); np.add.at(c, e[:, 1], 1); wear = np.clip((r/np.maximum(c, 1)-.10)*2.6, 0, 1)
            g = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); ax = np.abs(g).argmax(1); key = (f*3+ax[:, None]).ravel(); u, i = np.unique(key, return_inverse=True); vi, a = u//3, u % 3; p = v[vi]; uv = np.where((a == 0)[:, None], p[:, [1, 2]], np.where((a == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]]))
            col = np.zeros((len(u), 4), np.uint8); col[:, 0] = (.10+.90*ao[vi])*255; col[:, 1] = wear[vi]*255; col[:, 2] = (j*67) % 256; wi = weigh(P, bone, p, names, tree) if P is not None else None; groups.setdefault(mat, []).append((p, nn[vi], uv, col, wi, i.reshape(-1, 3)))
        sw = [0, 2, 1]; A = []; I_ = []; subs = []; k = 0; s = 0
        for mat, l in groups.items():
            s0 = s
            for p, nn, uv, col, wi, f in l: A.append((p, nn, uv, col, wi)); I_.append(f[:, ::-1]+k); k += len(p); s += f.size
            subs.append(dict(mat=pre+mat, first=int(s0), count=int(s-s0)))
        cat = lambda q: np.concatenate([x[q] for x in A]); off = len(buf); rd = lambda x, st: (np.round(x/st)*st).astype('<f4').tobytes(); buf += rd(cat(0)[:, sw], 1/16384)+rd(cat(1)[:, sw], 1/256)+rd(cat(2), 1/2048)+cat(3).tobytes()
        if P is not None: buf += np.concatenate([x[4][0] for x in A]).tobytes()+np.concatenate([x[4][1] for x in A]).tobytes()
        buf += np.concatenate(I_).astype('<u4').tobytes(); nm = 'body'+tag; meshes.append(dict(name=nm, verts=int(k), indices=int(s), offset=off, skinned=P is not None, subs=subs)); nodes.append(dict(name=nm, parent=-1, p=[0., 0., 0.], r=[0., 0., 0., 1.], mesh=lod, lod=lod, collider='none')); print(f'{name}{tag}: {s//3} triangles, {k} points', flush=True)
    bones = [dict(name=b[0], parent=names.index(b[1]) if b[1] else -1, p=[float(b[2][0]), float(b[2][2]), float(b[2][1])]) for b in P.fit.bones] if P is not None else []
    h = json.dumps(dict(version=1, name=name, nodes=nodes, meshes=meshes, bones=bones), separators=(',', ':')).encode(); z = zlib.compressobj(9, zlib.DEFLATED, -15); d = z.compress(np.frombuffer(bytes(buf), np.uint8).reshape(-1, 4).T.tobytes())+z.flush(); os.makedirs(OUT, exist_ok=True); open(f'{OUT}/{name}.nxm', 'wb').write(b'NXM2'+struct.pack('<III', len(h), len(buf), 0)+h+d); print(f'{name}.nxm {(len(h)+len(d))//1024} KiB', flush=True)

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != 'quick'] or ['sword', 'shield', 'body']; t = time.time()
    if 'sword' in a: write('oath_sword', blade())
    if 'shield' in a: write('oath_shield', plate())
    if 'body' in a: P = Still(); write('oathknight', body(P).parts, P)
    print(f'{time.time()-t:.0f} s')
