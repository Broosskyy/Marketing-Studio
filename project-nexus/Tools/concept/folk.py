"""People: the project's own human base (Art/human.py, CC0 data) posed by targets and baked into distance volumes.

P = Person(traits, pose) gives nodes P.body, P.head, P.hand['r'], P.eyes ... and frames for things that hang on it.
Clothes are cut in the rest pose: P.wear(offset, cut) keeps every spot whose rest position lies inside the node `cut`."""
import hashlib, os, pickle, sys
import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, '..', '..', 'Art'))
import human as H
import sd
from sd import V, nrm, rot, axis_rot, Brick, N, F, v3
CACHE = os.path.join(HERE, '..', '..', '.pipeline', 'figs', 'cache'); os.makedirs(CACHE, exist_ok=True)

BONES = [('Root', None), ('pelvis', 'Root'), ('spine_01', 'pelvis'), ('spine_02', 'spine_01'), ('spine_03', 'spine_02'), ('neck_01', 'spine_03'), ('head', 'neck_01')]
for _s in 'rl':
    BONES += [(f'clavicle_{_s}', 'spine_03'), (f'upperarm_{_s}', f'clavicle_{_s}'), (f'lowerarm_{_s}', f'upperarm_{_s}'), (f'hand_{_s}', f'lowerarm_{_s}'), (f'thigh_{_s}', 'pelvis'), (f'calf_{_s}', f'thigh_{_s}'), (f'foot_{_s}', f'calf_{_s}'), (f'ball_{_s}', f'foot_{_s}')]
    for _f in ('thumb', 'index', 'middle', 'ring', 'pinky'): BONES += [(f'{_f}_01_{_s}', f'hand_{_s}'), (f'{_f}_02_{_s}', f'{_f}_01_{_s}'), (f'{_f}_03_{_s}', f'{_f}_02_{_s}')]
PARENT = dict(BONES); ORDER = [b for b, _ in BONES]; INDEX = {b: i for i, b in enumerate(ORDER)}
FINGER = ('thumb', 'index', 'middle', 'ring', 'pinky')
HANDS = {   # flexion of the three joints for thumb, index, middle, ring, little finger, spread in degrees
    'open': ((5, 5, 5), (4, 6, 4), (2, 5, 4), (4, 6, 4), (6, 8, 5), 7), 'relax': ((14, 12, 12), (18, 26, 14), (24, 32, 18), (30, 36, 20), (34, 38, 22), 3), 'splay': ((-12, 0, 5), (-4, 8, 6), (0, 8, 5), (0, 9, 5), (-2, 10, 6), 15),
    'grip': ((34, 30, 28), (62, 72, 42), (68, 76, 44), (72, 78, 46), (74, 78, 46), 0), 'fist': ((38, 44, 40), (80, 98, 60), (82, 100, 60), (84, 100, 60), (84, 98, 58), 0), 'point': ((34, 40, 30), (4, 6, 4), (76, 92, 55), (80, 96, 58), (82, 94, 56), 0),
    'pinch': ((30, 24, 18), (42, 48, 24), (40, 50, 26), (30, 42, 24), (24, 36, 22), 4), 'claw': ((8, 26, 30), (4, 42, 40), (4, 44, 42), (6, 44, 42), (8, 46, 42), 11), 'cup': ((16, 16, 14), (26, 30, 20), (28, 32, 22), (30, 34, 22), (32, 34, 22), 3), 'flat': ((8, 6, 4), (0, 2, 2), (0, 2, 2), (0, 2, 2), (0, 2, 2), 1)}

def _topo():
    f = H.faces('body'); return f
def subdivide(F_, count):
    """One Catmull-Clark step as a sparse matrix (new x old) and the new faces."""
    F_ = np.asarray(F_); used = np.unique(F_); slot = np.zeros(count, int); slot[used] = np.arange(len(used)); nf = len(F_); e = np.stack([F_, np.roll(F_, -1, 1)], -1).reshape(-1, 2); es = np.sort(e, 1); E, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(nf, 4); ne, nv = len(E), len(used)
    P = sp.csr_matrix((np.full(nf*4, .25), (np.repeat(np.arange(nf), 4), F_.ravel())), (nf, count)); fe = sp.csr_matrix((np.ones(nf*4), (inv.ravel(), np.repeat(np.arange(nf), 4))), (ne, nf)); ends = sp.csr_matrix((np.ones(ne*2), (np.repeat(np.arange(ne), 2), E.ravel())), (ne, count)); inner = cnt == 2
    D = sp.diags(np.where(inner, .25, .5))@ends+sp.diags(np.where(inner, .25, 0))@fe@P; vf = sp.csr_matrix((np.ones(nf*4), (slot[F_.ravel()], np.repeat(np.arange(nf), 4))), (nv, nf)); ve = sp.csr_matrix((np.ones(ne*2), (slot[E.ravel()], np.repeat(np.arange(ne), 2))), (nv, ne)); n = np.asarray(vf.sum(1)).ravel()
    border = np.asarray((ve@sp.diags((~inner).astype(float))).sum(1)).ravel() > 0; J = sp.csr_matrix((np.ones(nv), (np.arange(nv), used)), (nv, count)); mid = sp.diags(np.full(ne, .5))@ends; smooth = sp.diags(1/n**2)@vf@P+sp.diags(2/n**2)@ve@mid+sp.diags((n-3)/n)@J; be = ve@sp.diags((~inner).astype(float)); rim = sp.diags(np.full(nv, .5))@J+sp.diags(.25*np.ones(nv))@be@mid
    A = sp.diags((~border).astype(float))@smooth+sp.diags(border.astype(float))@rim; vi, ei, fi = slot[F_], inv+nv, np.arange(nf)+nv+ne; return sp.vstack([A, D, P]).tocsr(), np.concatenate([np.stack([vi[:, k], ei[:, k], fi, ei[:, (k+3) % 4]], 1) for k in range(4)])

_T = {}
def topology(part, levels):
    """Refined region of the base mesh: matrix from base vertices, faces."""
    if (part, levels) in _T: return _T[part, levels]
    f = H.F[H.faces('body')]; w = weights(); g = {'head': ['head', 'neck_01'], 'hand_r': [b for b in ORDER if b.endswith('_r') and b.split('_')[0] in FINGER+('hand',)], 'hand_l': [b for b in ORDER if b.endswith('_l') and b.split('_')[0] in FINGER+('hand',)]}
    def part_w(p): return w[:, [INDEX[b] for b in g[p]]].sum(1)
    if part in g: f = f[part_w(part)[f].min(1) > (.35 if part == 'head' else .12)]
    elif part == 'rest': f = f[(w[:, INDEX['head']][f].max(1) < .75) & (part_w('hand_r')[f].max(1) < .97) & (part_w('hand_l')[f].max(1) < .97)]
    M = sp.identity(len(H.BASE), format='csr')
    for _ in range(levels): m, f = subdivide(f, M.shape[0]); M = m@M
    _T[part, levels] = M, f; return M, f

_W = None
def weights():
    global _W
    if _W is None:
        w = np.zeros((len(H.BASE), len(ORDER)), np.float32); val = H.DATA['w_val']/65535.; col = np.array([INDEX[b] for b in H.W_BONES])[H.DATA['w_ids']]
        for k in range(val.shape[1]): np.add.at(w, (np.arange(len(w)), col[:, k]), val[:, k])
        s = w.sum(1); w[s < 1e-5, INDEX['pelvis']] = 1; _W = w/w.sum(1, keepdims=True)
    return _W

def masks():
    """Per base vertex: lips, nails (from the painted masks of the base), brow and cheek regions."""
    f, ft = H.F, H.FT; o = np.zeros((len(H.BASE), 4), np.float32); u = np.zeros((len(H.BASE), 2)); u[f.ravel()] = H.UV[ft.ravel()]; xy = lambda m: m[np.clip(((1-u[:, 1])*1023).astype(int), 0, 1023), np.clip((u[:, 0]*1023).astype(int), 0, 1023)]/255.
    o[:, 0] = xy(H.DATA['mask_lips']); o[:, 3] = xy(H.DATA['mask_fingernails']); c = np.linalg.norm(H.delta('cheek/l-cheek-volume-incr')+H.delta('cheek/r-cheek-volume-incr')+.6*H.delta('nose/nose-volume-incr'), axis=1); o[:, 2] = np.clip(c/max(np.percentile(c[c > 0], 90), 1e-6), 0, 1); return o

def normals(v, f):
    n = np.cross(v[f[:, 2]]-v[f[:, 0]], v[f[:, 3]]-v[f[:, 1]]); o = np.zeros_like(v)
    for k in range(4): np.add.at(o, f[:, k], n)
    return o/np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12)

def loops(f):
    """Open edges of a mesh as vertex loops."""
    e = np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2); q = np.sort(e, 1); _, inv, c = np.unique(q, axis=0, return_inverse=True, return_counts=True); b = e[c[inv.ravel()] == 1]; nx = {int(i): int(j) for i, j in b}; out = []
    while nx:
        i, z = nx.popitem(); L = [i]
        while z != L[0] and z in nx: L.append(z); z = nx.pop(z)
        out.append(L)
    return out
def caps(x, f, step):
    """Samples that close the cuts of a body part, so that inside and outside are defined."""
    P_, N_ = [], []
    for L in loops(f):
        r = x[L]; c = r.mean(0); n = np.cross(r-c, np.roll(r, -1, 0)-c).sum(0); n = nrm(n); n = n if n@(c-x[np.unique(f)].mean(0)) > 0 else -n
        for t in np.arange(0, 1, step/max(np.linalg.norm(r-c, axis=1).max(), 1e-6)): q = c+(r-c)*t; P_.append(q); N_.append(np.broadcast_to(n, q.shape))
    return (np.concatenate(P_), np.concatenate(N_)) if P_ else (np.zeros((0, 3)), np.zeros((0, 3)))

def volume(v, n, h, pad=.02, attr=None, attr_h=2, k=6):
    """Signed distances around surface samples v with outward normals n. attr: values per sample, baked with nearest samples at attr_h times the pitch."""
    from scipy.ndimage import label
    lo, hi = v.min(0)-pad, v.max(0)+pad; C = 4; m = (np.ceil((hi-lo)/h/C).astype(int))*C+1; T = cKDTree(v); gap = np.median(T.query(v[::17], 2)[0][:, 1])
    def dist(x):
        d, i = T.query(x, k, workers=4); n0 = n[i[:, 0]]; a = np.maximum((n[i]*n0[:, None]).sum(-1), 0)**2; w = a/(d*d+(gap*.5)**2); s = (((x[:, None]-v[i])*n[i]).sum(-1)*w).sum(1)/np.maximum(w.sum(1), 1e-12); q = np.clip((d[:, 0]-gap*1.2)/(gap*1.5), 0, 1); return s*(1-q)+np.sign(s)*d[:, 0]*q
    ax = [lo[i]+h*np.arange(0, m[i], C) for i in range(3)]; c = T.query(np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3), 1, workers=4)[0].reshape([len(a) for a in ax]).astype(np.float32)
    def up(a, axis, n_): x = np.arange(n_)/C; i = np.minimum(x.astype(int), a.shape[axis]-2); f = (x-i).reshape([-1 if j == axis else 1 for j in range(3)]); return np.take(a, i, axis)*(1-f)+np.take(a, i+1, axis)*f
    D = up(up(up(c, 0, m[0]), 1, m[1]), 2, m[2]).astype(np.float32); I_ = np.argwhere(D < h*C*1.0+gap); S = np.zeros(m, np.float32)
    for a in range(0, len(I_), 300000): j = I_[a:a+300000]; e = dist(lo+j*h); D[j[:, 0], j[:, 1], j[:, 2]] = np.abs(e); S[j[:, 0], j[:, 1], j[:, 2]] = np.sign(e)
    # sign: close to the surface from the normals, elsewhere one sign per connected region
    wall = (D < 1.6*h) & (S != 0); lab, cnt = label(~wall); vote = np.bincount(lab.ravel(), np.where((D < 3.5*h), S, 0).ravel(), cnt+1); sg = np.where(vote >= 0, 1, -1).astype(np.float32)
    for face in (lab[0], lab[-1], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): sg[np.unique(face)] = 1
    D *= np.where(wall, S, sg[lab]); A = None
    if attr is not None:
        q = [(x-1)//attr_h+1 for x in m]; g = np.stack(np.meshgrid(*[lo[i]+h*attr_h*np.arange(q[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); A = np.empty((len(g), attr.shape[1]), np.float32)
        for a in range(0, len(g), 400000): d, i = T.query(g[a:a+400000], 3, workers=4); w = 1/(d*d+1e-8); A[a:a+400000] = (attr[i]*w[..., None]).sum(1)/w.sum(1, keepdims=True)
        A = A.reshape(*q, -1).astype(np.float16)
    return D.astype(np.float16), lo, A

class Brick2(Brick):
    """Brick whose attribute grid has a coarser pitch than the distance grid."""
    def __init__(s, d, lo, h, attr=None, ah=2): super().__init__(d, lo, h, attr); s.ah = ah*h
    def w(s, c, p):
        i = c.brick(s); h = s.h/2
        if s.attr is not None: z = (np.array(s.attr.shape[:3])-1)*s.ah; c.out.append(f'gA=brka(t{i}a,{p},{v3(s.o-s.ah/2)},{v3(z+s.ah)});')
        return f'brk(t{i},{p},{v3(s.o-h)},{v3(s.sz+s.h)})'

class Wear(N):
    """Garment: the body swollen by `off`, kept where the rest position lies inside `cut`. folds: WGSL of r (rest position) in metres. th > 0: open shell of that thickness."""
    def __init__(s, P, off, cut, folds=None, th=0, k=.0, soft=0.0): s.P, s.off, s.cut, s.folds, s.th, s.k, s.soft = P, off, cut, folds, th, k, soft; s.lo, s.hi = P.box_of(cut, off+.02)
    def w(s, c, p):
        d = c.var('d'); r = c.var('r'); e = s.P.body.w(c, p); c.out.append(f'var {d}={e};var {r}=gA.xyz;gA=vec4f({r},0.);')
        if s.soft: c.out.append(f'{d}=min({d}-{F(s.off*.45)},mix({d},{s.P.loose.w(c, p)},{F(s.soft)})-{F(s.off)});')
        else: c.out.append(f'{d}-={F(s.off)};')
        if s.folds: c.out.append(f'if(abs({d})<.05){{let r={r};{d}-={s.folds};}}')
        if s.th: c.out.append(f'{d}=max({d},-({d}+{F(s.th)}));')
        q = s.cut.w(c, r); return f'smax({d},{q},{F(s.k)})' if s.k else f'max({d},{q})'
    def ev(s, x): b = s.P.body.ev(x); return np.minimum(b-s.off*.45, b*(1-s.soft)+s.P.loose.ev(x)*s.soft-s.off) if s.soft else b-s.off

def two_bone(S, T, a, b, pole):
    d = T-S; L = np.linalg.norm(d); L2 = np.clip(L, abs(a-b)+1e-3, (a+b)*.9995); u = d/max(L, 1e-9); T = S+u*L2; x = (a*a-b*b+L2*L2)/(2*L2); h = np.sqrt(max(a*a-x*x, 0)); p = V(pole); p = p-u*(p@u); p = nrm(p) if np.linalg.norm(p) > 1e-6 else nrm(np.cross(u, (1, 0, 0))); return S+u*x+p*h, T
def fr(d, n): d = nrm(d); n = V(n); n = nrm(n-d*(n@d)); return np.stack([d, n, np.cross(d, n)], 1)

class Person:
    """traits: for human.shape(). face: expression units and weights. size: overall height. bones: {bone: (length, thickness)} changes proportions of a bone and everything on it stays attached.
    pose: spine/neck/head: (pitch forward, roll to the right side, yaw to the left) in degrees; hips: shift (x, y, z) and turn; arm_r/arm_l, leg_r/leg_l: dict(at, pole, dir, palm) in world metres; hand_r: name of HANDS or tuple."""
    def __init__(s, traits=None, face=None, height=1.75, bones=None, pose=None, tone='light', res=1.0, name='', hands=True, look=(0, 0), details=None):
        key = hashlib.sha1(repr((traits, face, height, bones, sorted((pose or {}).items(), key=str), res, look, 'v10')).encode()).hexdigest()[:16]; s.tone = tone; s.res = res; s.traits = traits or {}; f = f'{CACHE}/p{key}.pkl'; s.pose = pose or {}; s.height = height; s.lookat = look
        if os.path.exists(f):
            try: d = pickle.load(open(f, 'rb')); s.__dict__.update(d); s._nodes(); return
            except Exception: pass
        v = H.shape(**(traits or {})); e = {}
        for k, x in (face or {}).items():
            for n in ([k] if 'face/'+k in H.TARGETS else [k+'Left', k+'Right']): v = v+H.conv(H.delta('face/'+n))*x
        k = height/np.ptp(v[np.unique(H.F[H.faces('body')])][:, 2]); v = v*k; v[:, 2] -= v[np.unique(H.F[H.faces('body')])][:, 2].min(); s.rest = v; s.J = {b: v[H.JOINTS[b]].mean(0) for b in ORDER if b in H.JOINTS}; s.J.setdefault('Root', V(0, 0, 0)); s._pose(bones or {}); s._bake()
        keep = ('rest', 'J', 'R', 'T', 'v', 'jp', 'raw', 'eye0', 'S', 'fing'); pickle.dump({k: s.__dict__[k] for k in keep}, open(f, 'wb'), protocol=4); s._nodes()

    def _pose(s, B):
        J = s.J; R = {}; O = {}; p = s.pose; S = {b: np.eye(3) for b in ORDER}; g = lambda b: rot(*[(-1, 1, 1)[i]*x for i, x in enumerate(p.get(b, (0, 0, 0)))])
        # proportions: scale about the joint along (length) and across (thickness) the bone direction
        CH = {'pelvis': 'spine_01', 'spine_01': 'spine_02', 'spine_02': 'spine_03', 'spine_03': 'neck_01', 'neck_01': 'head'}
        for q in 'rl': CH |= {f'clavicle_{q}': f'upperarm_{q}', f'upperarm_{q}': f'lowerarm_{q}', f'lowerarm_{q}': f'hand_{q}', f'hand_{q}': f'middle_01_{q}', f'thigh_{q}': f'calf_{q}', f'calf_{q}': f'foot_{q}', f'foot_{q}': f'ball_{q}'}
        for b, (l, t) in B.items():
            for q in ([b] if b in INDEX else [b+'_r', b+'_l']): d = nrm(J[CH[q]]-J[q]) if q in CH else V(0, 0, 1); S[q] = np.eye(3)*t+np.outer(d, d)*(l-t)
        for f_ in ('hand',):
            for q in 'rl':
                for x in FINGER:
                    for k in (1, 2, 3): S[f'{x}_0{k}_{q}'] = S[f'hand_{q}']
        s.S = S
        off = lambda b: S[PARENT[b]]@(J[b]-J[PARENT[b]])
        h = p.get('hips', (0, 0, 0)); R['Root'] = np.eye(3); O['Root'] = V(0, 0, 0); R['pelvis'] = g('turn'); leg0 = J['thigh_r'][2]; O['pelvis'] = J['pelvis']+V(*h)
        for b in ('spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'):
            P_ = PARENT[b]; O[b] = O[P_]+R[P_]@off(b); e = {'spine_01': 'spine', 'spine_02': 'spine', 'spine_03': 'chest', 'neck_01': 'neck', 'head': 'head'}[b]; a = V(p.get(e, (0, 0, 0)))*(.5 if e == 'spine' else 1); R[b] = R[P_]@rot(-a[0], a[1], a[2])
        s.fing = {}
        for q, sx in (('r', 1), ('l', -1)):
            c, u, l, h_ = (f'{n}_{q}' for n in ('clavicle', 'upperarm', 'lowerarm', 'hand')); O[c] = O['spine_03']+R['spine_03']@off(c); a = p.get('shrug_'+q, (0, 0)); R[c] = R['spine_03']@rot(0, -a[0]*sx, a[1]*sx); O[u] = O[c]+R[c]@off(u)
            A = p.get('arm_'+q); U0, L0 = S[u]@(J[l]-J[u]), S[l]@(J[h_]-J[l]); la, lb = np.linalg.norm(U0), np.linalg.norm(L0); Y = V(0, 1, 0)
            if A is None: A = dict(at=O[u]+V(sx*.13, .03, -(la+lb)*.97))
            at = V(A['at']); E, W_ = two_bone(O[u], at, la, lb, A.get('pole', (sx*.5, -1, -.3))); h0 = nrm(np.cross(U0, Y)); h1 = np.cross(E-O[u], W_-E); h1 = nrm(h1) if np.linalg.norm(h1) > 1e-7 else nrm(np.cross(E-O[u], Y)); R[u] = fr(E-O[u], h1)@fr(U0, h0).T; O[l] = E; R[l] = fr(W_-E, h1)@fr(L0, h0).T; O[h_] = O[l]+R[l]@off(h_)
            d0 = nrm(J[f'middle_01_{q}']-J[h_]); ac = nrm(J[f'index_01_{q}']-J[f'pinky_01_{q}']); pn = nrm(np.cross(d0, ac)); pn = pn if pn@V(-sx, 0, -.6) > 0 else -pn; d1 = A.get('dir'); f1 = nrm(W_-E)
            if d1 is None and A.get('palm') is None: R[h_] = R[l]
            else: d1 = f1 if d1 is None else nrm(d1); pp = A.get('palm'); pp = R[l]@pn if pp is None else V(pp); R[h_] = fr(d1, pp)@fr(d0, pn).T
            hp = p.get('hand_'+q, 'relax'); hp = HANDS[hp] if isinstance(hp, str) else hp
            for k, x in enumerate(FINGER):
                for i in (1, 2, 3):
                    b = f'{x}_0{i}_{q}'; P_ = PARENT[b]; O[b] = O[P_]+R[P_]@off(b); nx = f'{x}_0{i+1}_{q}'; fd = nrm(J[nx]-J[b]) if nx in J else nrm(J[b]-J[f'{x}_0{i-1}_{q}']); an = hp[k][i-1]
                    if x == 'thumb': ax = np.cross(fd, nrm(pn*.75-ac*.65)); Q = axis_rot(ax, an)
                    else:
                        ax = np.cross(fd, pn); Q = axis_rot(ax, an)
                        if i == 1: Q = Q@axis_rot(np.cross(fd, ac), hp[5]*(.9, .15, -.55, -1.25)[k-1])
                    R[b] = R[P_]@Q
            s.fing[q] = (d0, ac, pn)
            t, c_, f_, bl = (f'{n}_{q}' for n in ('thigh', 'calf', 'foot', 'ball')); O[t] = O['pelvis']+R['pelvis']@off(t); G = p.get('leg_'+q); T0, C0 = S[t]@(J[c_]-J[t]), S[c_]@(J[f_]-J[c_]); la, lb = np.linalg.norm(T0), np.linalg.norm(C0)
            if G is None: G = dict(at=(O[t][0]+sx*.02, O[t][1]+(J[f_]-J[t])[1], J[f_][2]))
            at = V(G['at']); K, A_ = two_bone(O[t], at, la, lb, G.get('pole', (sx*.15, 1, 0))); h0 = nrm(np.cross(T0, -Y)); h1 = np.cross(K-O[t], A_-K); h1 = nrm(h1) if np.linalg.norm(h1) > 1e-7 else h0; R[t] = fr(K-O[t], h1)@fr(T0, h0).T; O[c_] = K; R[c_] = fr(A_-K, h1)@fr(C0, h0).T; O[f_] = O[c_]+R[c_]@off(f_)
            yaw, pit = G.get('yaw', sx*-8), G.get('pitch', 0); R[f_] = rot(z=yaw)@rot(x=-pit)@rot(y=G.get('roll', 0)); O[bl] = O[f_]+R[f_]@off(bl); R[bl] = R[f_]@rot(x=G.get('toe', 0))
        w = weights(); v = np.zeros_like(s.rest); s.R, s.jp = R, O
        # forearm twist is spread along the bone
        for b in ORDER: A = R[b]@S[b]; v += w[:, INDEX[b], None]*((s.rest-J.get(b, V(0, 0, 0)))@A.T+O[b])
        for q in 'rl':
            l, h_ = f'lowerarm_{q}', f'hand_{q}'; d0 = nrm(J[h_]-J[l]); dl = nrm(R[l]@S[l]@(J[h_]-J[l])); Q = R[l].T@R[h_]; ax = d0; m = Q@s.fing[q][2]; r0 = s.fing[q][2]; a, b_ = r0-ax*(r0@ax), m-ax*(m@ax); tw = np.arctan2(np.cross(a, b_)@ax, a@b_); L = np.linalg.norm(J[h_]-J[l]); t = np.clip(((s.rest-J[l])@d0)/L, 0, 1); ww = w[:, INDEX[l]]; i = np.nonzero(ww > .001)[0]
            c_, s_ = np.cos(tw*t[i]**1.3), np.sin(tw*t[i]**1.3); x = (s.rest[i]-J[l])@(R[l]@S[l]).T; x2 = x*c_[:, None]+np.cross(dl, x)*s_[:, None]+dl*(x@dl)[:, None]*(1-c_[:, None]); v[i] += ww[i, None]*(x2-x)
        z = -v[np.unique(H.F[H.faces('body')])][:, 2].min() if s.pose.get('ground', True) else 0; v[:, 2] += z; s.jp = {b: o+V(0, 0, z) for b, o in O.items()}; s.T = {b: (s.jp[b], R[b]) for b in ORDER}; s.v = v

    def _bake(s):
        raw = {}; v = s.v; mk = masks(); k = s.height/1.75*s.res
        for part, lev, h in (('rest', 1, .0062*k), ('head', 2, .00175*k), ('hand_r', 2, .0018*k), ('hand_l', 2, .0018*k)):
            M, f = topology(part, lev); x = M@v; n = normals(x, f); at = np.concatenate([M@s.rest, np.zeros((len(x), 1))], 1) if part == 'rest' else M@mk; fc = x[f].mean(1); fn = nrm_rows(n[f].mean(1)); cp, cn = caps(x, f, h*.8); T_ = cKDTree(x); ca = at[T_.query(cp)[1]] if len(cp) else at[:0]; raw[part] = (*volume(np.concatenate([x, fc, cp]), np.concatenate([n, fn, cn]), h, pad=.055*k if part == 'rest' else .008*k, attr=np.concatenate([at, at[f].mean(1), ca]), attr_h=2), h)
        s.raw = raw; s.eye0 = {}
        for q in 'rl':
            i = np.unique(H.F[H.faces(f'helper-{q}-eye')]); c = v[i].mean(0); s.eye0[q] = (c, np.percentile(np.linalg.norm(v[i]-c, axis=1), 90)); lash = np.unique(H.F[H.faces(f'helper-{q}-eyelashes-1', f'helper-{q}-eyelashes-2')]); s.eye0['lash_'+q] = v[lash]

    def _nodes(s):
        mk = lambda p: Brick2(s.raw[p][0], s.raw[p][1], s.raw[p][3], s.raw[p][2]); s.body = mk('rest'); s.head = mk('head'); s.hand = {q: mk('hand_'+q) for q in 'rl'}; s.skel = {b: s.jp[b] for b in ORDER}
        s.eyes = {}
        for q in 'rl': c, r = s.eye0[q]; s.eyes[q] = (sd.ball(c, r*.985), (c, s.T['head'][1]@rot(x=s.lookat[1], z=s.lookat[0])), r/.0186)

    # ---- frames
    def at(s, bone, off=(0, 0, 0)):
        """World point for an offset from a joint, in the axes of the rest pose carried by the bone."""
        return s.jp[bone]+s.R[bone]@V(off)
    def frame(s, bone, off=(0, 0, 0)): return s.at(bone, off), s.R[bone]
    def put(s, node, bone, off=(0, 0, 0), R=None, k=1.0): return node.at(s.at(bone, off), s.R[bone] if R is None else s.R[bone]@R, k)
    def limb(s, bone, t=0.0):
        """Frame at fraction t of a limb bone: z along the bone, y towards the outside of the bend (elbow, front of the shin)."""
        q = bone[-1]; nx = {'upperarm': 'lowerarm', 'lowerarm': 'hand', 'thigh': 'calf', 'calf': 'foot', 'clavicle': 'upperarm'}[bone[:-2]]+'_'+q; a, b = s.jp[bone], s.jp[nx]; z = nrm(b-a); y = s.R[bone]@V(0, 1 if bone[:-2] in ('thigh', 'calf') else -1, 0); return a+(b-a)*t, sd.look(z, y)
    def seg(s, bone): q = bone[-2:]; nx = {'upperarm': 'lowerarm', 'lowerarm': 'hand', 'thigh': 'calf', 'calf': 'foot', 'clavicle': 'upperarm', 'foot': 'ball'}[bone[:-2]]+q; return s.jp[bone], s.jp[nx]
    def palm(s, q, depth=.030):
        """Centre of the closed hand and frame for a held rod: z points to the thumb side, y along the fingers' back."""
        d, a, p = s.fing[q]; R = s.R['hand_'+q]; c = (s.jp['index_01_'+q]+s.jp['pinky_01_'+q])/2; z = R@a; k = s.height/1.75; return c+R@p*depth*k+R@d*.012*k, sd.look(z, R@d)
    def box_of(s, cut, grow):
        """Box in the posed world for a region given in the rest pose."""
        i = np.unique(H.F[H.faces('body')]); r = s.rest[i]; m = ((r > cut.lo-.03) & (r < cut.hi+.03)).all(1)
        m &= cut.ev(r) < .03
        x = s.v[i][m] if m.any() else s.v[i]; return x.min(0)-grow, x.max(0)+grow
    def wear(s, off, cut, folds=None, th=0, k=.0, soft=0.0): return Wear(s, off, cut, folds, th, k, soft)
    @property
    def loose(s):
        """Smoothed body for clothes that do not follow every muscle."""
        if '_loose' not in s.__dict__:
            from scipy.ndimage import gaussian_filter
            s._loose = Brick(gaussian_filter(s.body.d.astype(np.float32), 3.6, mode='nearest')-.004*s.height/1.75, s.body.o, s.body.h)
        return s._loose
    def on(s, bone, node):
        """Rigid piece designed in the rest pose (rest coordinates), carried by a bone."""
        R = s.R[bone]; return node.at(s.jp[bone]-R@s.J[bone], R)
    def sect(s, z, half=.23, grow=0.0):
        """Ellipse (cx, cy, rx, ry) around the trunk of the rest pose at height z."""
        if '_sv' not in s.__dict__: i = np.unique(H.F[H.faces('body')]); s._sv = s.rest[i]
        r = s._sv; k = s.height/1.75; m = (np.abs(r[:, 2]-z) < .022*k) & (np.abs(r[:, 0]) < half*k); q = r[m]; w = np.abs(r[m][:, 0]).max(); y0, y1 = q[:, 1].min(), q[:, 1].max(); return 0., (y0+y1)/2, w+grow, (y1-y0)/2+grow
    def top(s): return s.at('head')[2]

    def dress(s, f, skin, iris='#5a6f5a', body=True, hands=True, head=True, lash='#1a120d', glow=None):
        """Bare figure into the picture: body, head, hands, eyes and lashes."""
        import mats as m
        if body: f.add(sd.Plain(s.body), skin)
        if head:
            f.add(s.head, skin)
            for q in 'rl': n, (c, R), k = s.eyes[q]; f.add(n, m.eye(iris, size=k, glowc=glow), (c, R)); L = s.eye0['lash_'+q]; z = ((L-c)@s.R['head'])[:, 2]; L = L[z > min(.001, np.median(z))]; f.add(sd.balls(L, .00019*s.height/1.75), m.flat(lash, .6))
        if hands:
            for q in 'rl': f.add(s.hand[q], skin)

def nrm_rows(a): return a/np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-12)

_M = {}
def grey_legs(turn=0):
    """Legs of the same person as a smooth maquette, for beings of hand size (only the lower leg is in the picture)."""
    o = []
    for s in (1, -1):
        c = lambda *p: [(x+s*.11, y, z) for x, y, z in p]
        leg = sd.tube(c((0, -.045, .06), (0, -.040, .13), (0, -.052, .24), (0, -.062, .34), (0, -.045, .46), (0, -.02, .54), (0, 0, .75), (0, .01, .98)), [.034, .036, .048, .058, .052, .056, .078, .092], .02, smooth=6); foot = sd.U(.03, sd.ell((s*.11, -.055, .036), (.036, .046, .040)), sd.tube(c((0, -.05, .055), (0, .03, .060), (0, .10, .040), (0, .155, .024)), [.030, .034, .034, .022], .02, smooth=5), sd.ell((s*.115, .10, .022), (.048, .075, .024)))
        toes = sd.U(.006, *[sd.ell((s*(.11+x), y, .017), (r, r*1.9, r*1.1)) for x, y, r in ((-.032, .185, .0145), (-.008, .190, .0105), (.012, .183, .0098), (.030, .172, .0092), (.045, .158, .0085))]); o.append(sd.U(.012, sd.U(.05, leg, foot), toes, sd.ell((s*.11-.036, -.045, .085), (.012, .016, .018)), sd.ell((s*.11+.036, -.052, .078), (.012, .016, .018))))
    return sd.U(0, *o).at((0, 0, 0), rot(z=turn))
def scale_man(at=(-.8, -.35), turn=0, height=1.8):
    """The grey person for scale, 1.8 m."""
    k = (at, turn)
    P = Person(dict(gender=1, age=.5, muscle=.55, weight=.45), height=height, pose=dict(arm_r=dict(at=(.30, .02, .82), dir=(.05, .1, -1), palm=(-1, 0, 0)), arm_l=dict(at=(-.30, .02, .82), dir=(-.05, .1, -1), palm=(1, 0, 0)), leg_r=dict(at=(.12, 0, .07)), leg_l=dict(at=(-.12, 0, .07))), res=1.5)
    n = sd.U(0, *(sd.Plain(x) for x in (P.body, P.head, P.hand['r'], P.hand['l'])), P.eyes['r'][0], P.eyes['l'][0]); return n.at((at[0], at[1], 0), rot(z=turn))
