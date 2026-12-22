"""Human bodies: anatomy from the CC0 MakeHuman data, own proportions and styling, fitted to the hero skeleton (body.py).

shape(...)  -> vertices of the whole base mesh (metres, facing +Y, right side +X) for a set of traits
Fit(...)    -> the same mesh posed and scaled bone by bone so that its joints sit exactly on the hero skeleton
"""
import json
import os
import numpy as np
import body as B

DATA = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'human_data', 'makehuman_cc0.npz'))
BASE = DATA['v'].astype(np.float64)
UV = DATA['vt']
F, FT, G = DATA['f'], DATA['ft'], DATA['g']
GROUPS = {n: i for i, n in enumerate(DATA['gnames'])}
JOINTS = json.loads(str(DATA['joints']))
JOINTS_ALL = {str(n): np.unique(F[G == i]) for n, i in GROUPS.items() if str(n).startswith('joint')}
W_BONES = [str(b) for b in DATA['w_bones']]
_ids, _off = DATA['t_ids'], DATA['t_off']
TARGETS = {n: (int(a), int(c)) for n, a, c in (str(r).split('|') for r in DATA['t_index'])}


def conv(v):
    """MakeHuman space (decimetres, y up, faces +z) to ours."""
    return np.stack([-v[..., 0], v[..., 2], v[..., 1]], -1)*.1


def delta(name):
    d = np.zeros_like(BASE)
    if name.startswith('macro/universal') and name not in TARGETS:      # the average body is the base mesh itself
        return d
    a, c = TARGETS[name]
    d[_ids[a:a+c]] = _off[a:a+c]/10000.
    return d


def faces(*groups, exclude=False):
    m = np.isin(G, [GROUPS[g] for g in groups])
    return np.nonzero(~m if exclude else m)[0]


def shape(gender=0., age=.5, muscle=.5, weight=.5, race=(1, 0, 0), proportions=.5, breast=.5, details=None, eyes=.07, head=.03):
    """gender 0 female, 1 male; age .5 young, 1 old; race = caucasian, african, asian parts."""
    v = BASE.copy()
    race = np.array(race, float)/sum(race)
    old = max(0, age-.5)*2
    ages = (('young', 1-old), ('old', old))
    sexes = (('female', 1-gender), ('male', gender))

    def steps(x, low, mid, high):
        return ((low, max(0, 1-2*x)), (mid, 1-abs(2*x-1)), (high, max(0, 2*x-1)))
    for s, ws in sexes:
        for a, wa in ages:
            for r, wr in zip(('caucasian', 'african', 'asian'), race):
                if ws*wa*wr > 1e-4:
                    v += delta(f'macro/{r}-{s}-{a}')*ws*wa*wr
            for m, wm in steps(muscle, 'minmuscle', 'averagemuscle', 'maxmuscle'):
                for w, ww in steps(weight, 'minweight', 'averageweight', 'maxweight'):
                    k = ws*wa*wm*ww
                    if k > 1e-4:
                        v += delta(f'macro/universal-{s}-{a}-{m}-{w}')*k
        p = abs(proportions-.5)*2*ws
        name = f'prop/{s}-young-averagemuscle-averageweight-'+('ideal' if proportions > .5 else 'uncommon')+'proportions'
        if p > 1e-3 and name in TARGETS:
            v += delta(name)*p
    if gender < .5 and breast != .5:
        n = 'breast/female-young-averagemuscle-averageweight-'+('maxcup' if breast > .5 else 'mincup')+'-averagefirmness'
        if n in TARGETS:
            v += delta(n)*abs(breast-.5)*2*(1-gender)
    for k, x in (details or {}).items():
        d, n = k.split('/')
        for q in ((f'{d}/{n}',) if f'{d}/{n}' in TARGETS else (f'{d}/l-{n}', f'{d}/r-{n}')):
            v += delta(q)*x
    v = conv(v)
    for n in ('joint-r-eye', 'joint-l-eye'):                # slightly larger eyes, blended into the face
        c = v[JOINTS_ALL[n]].mean(0)
        d = np.linalg.norm((v-c)*np.array([1, .8, 1.15]), axis=1)
        k = 1-np.clip((d-.017)/.020, 0, 1)
        v = v+(v-c)*(eyes*k*k*(3-2*k))[:, None]
    c = v[JOINTS['head']].mean(0)                            # and a slightly larger head
    k = np.clip((v[:, 2]-c[2]+.075)/.06, 0, 1)*(np.abs(v[:, 0]) < .13)
    return c+(v-c)*(1+head*k*k*(3-2*k))[:, None]


def joint(v, bone):
    return v[JOINTS[bone]].mean(0)


# our bone -> (MakeHuman joint that is its head, joint that gives its direction)
SIDE = {'clav': ('clavicle', 'upperarm'), 'arm': ('upperarm', 'lowerarm'), 'fore': ('lowerarm', 'hand'), 'hand': ('hand', 'middle_01'), 'thigh': ('thigh', 'calf'), 'shin': ('calf', 'foot'), 'foot': ('foot', 'ball'), 'toe': ('ball', None)}
WEIGHT_MAP = {'Root': 'hips', 'pelvis': 'hips', 'spine_01': 'spine', 'spine_02': 'spine', 'spine_03': 'chest', 'neck_01': 'neck', 'head': 'head', 'clavicle': 'clav', 'upperarm': 'arm', 'lowerarm': 'fore', 'hand': 'hand', 'thigh': 'thigh', 'calf': 'shin', 'foot': 'foot', 'ball': 'toe'}
FINGERS = (('index', 'f1'), ('middle', 'f2'), ('ring', 'f3'), ('pinky', 'f4'), ('thumb', 'th'))
NEW_BONES = [f'{f}{seg}_{s}' for s in 'rl' for _, f in FINGERS for seg in ('a', 'b')]


def unit(v):
    return v/max(np.linalg.norm(v), 1e-9)


def frame(d, n):
    d = unit(d)
    n = unit(n-d*(n@d))
    return np.stack([d, n, np.cross(d, n)], 1)


def base_weights(names):
    """Skin weights of the base mesh on our bones (vertices x bones)."""
    w = np.zeros((len(BASE), len(names)), np.float32)
    ids, val = DATA['w_ids'], DATA['w_val']/65535.
    col = []
    for b in W_BONES:
        root, side = (b[:-2], b[-1]) if b[-2:] in ('_l', '_r') else (b, '')
        n = WEIGHT_MAP.get(root)
        if n is None:
            f, seg = root.split('_')
            short = dict(FINGERS)[f]
            n = short+('a' if seg == '01' else 'b')
        col.append(names.index(n+('_'+side if side else '')))
    for k in range(ids.shape[1]):
        np.add.at(w, (np.arange(len(w)), np.array(col)[ids[:, k]]), val[:, k])
    s = w.sum(1, keepdims=True)
    lost = s[:, 0] < 1e-5
    w[lost, names.index('hips')] = 1
    return w/np.maximum(w.sum(1, keepdims=True), 1e-9)


class Fit:
    """Body whose joints match the hero skeleton. v: vertices, w: weights, bones: skeleton including finger bones."""

    def __init__(self, v, height=None):
        self.src = v
        H = {k: a.astype(np.float64) for k, a in B.HEAD.items()}
        names = [b[0] for b in B.BONES]+NEW_BONES
        J = {}
        for n, b in (('hips', 'pelvis'), ('spine', 'spine_01'), ('chest', 'spine_03'), ('neck', 'neck_01'), ('head', 'head')):
            J[n] = joint(v, b)
        for s in 'rl':
            for n, (h, _) in SIDE.items():
                J[f'{n}_{s}'] = joint(v, f'{h}_{s}')
        # trunk: per bone scale along z, cross section keeps the scale of the figure
        scale = (H['head'][2]-H['thigh_r'][2])/(J['head'][2]-J['thigh_r'][2])
        self.scale = scale
        T = {}

        def put(bone, R, S, at_src, at_dst):
            T[bone] = (R@S, at_dst-R@S@at_src)
        eye = np.eye(3)
        chain = ('hips', 'spine', 'chest', 'neck', 'head')
        for i, b in enumerate(chain):
            nxt = chain[i+1] if i+1 < len(chain) else None
            z = scale if nxt is None else (H[nxt][2]-H[b][2])/(J[nxt][2]-J[b][2])
            if b == 'hips':
                z = scale
            put(b, eye, np.diag([scale, scale, z]), J[b], H[b])
        for s, x in (('r', 1), ('l', -1)):
            for n, (h, t) in SIDE.items():
                b = f'{n}_{s}'
                if t is None:
                    put(b, eye, eye*scale, J[b], H[b])
                    continue
                a0 = J[b]
                a1 = joint(v, f'{t}_{s}')
                b0 = H[b]
                b1 = {'clav': H.get(f'arm_{s}'), 'arm': H.get(f'fore_{s}'), 'fore': H.get(f'hand_{s}'), 'hand': None, 'thigh': H.get(f'shin_{s}'), 'shin': H.get(f'foot_{s}'), 'foot': H.get(f'toe_{s}')}[n]
                if n == 'hand':
                    fd = B.FD*np.array([x, 1, 1])
                    k0 = joint(v, f'index_01_{s}')-joint(v, f'pinky_01_{s}')
                    R = frame(fd, np.array([0, 1., 0]))@frame(a1-a0, k0).T
                    put(b, R, eye*scale, a0, b0)
                    continue
                if n == 'foot':
                    ref = np.array([0, 0, 1.])
                    d0, d1 = a1-a0, b1-b0
                    d0 = np.array([d0[0], d0[1], 0])
                    d1 = np.array([d1[0], d1[1], 0])
                    put(b, frame(d1, ref)@frame(d0, ref).T, eye*scale, a0, b0)
                    continue
                ref = np.array([0, 1., 0]) if n != 'fore' else np.array([0, 1., 0])
                R = frame(b1-b0, ref)@frame(a1-a0, ref).T
                d = unit(a1-a0)
                k = np.linalg.norm(b1-b0)/np.linalg.norm(a1-a0)
                S = eye*scale+np.outer(d, d)*(k-scale)
                put(b, R, S, a0, b0)
        for s in 'rl':
            for _, f in FINGERS:
                for seg in 'ab':
                    T[f'{f}{seg}_{s}'] = T[f'hand_{s}']
        w = base_weights(names)
        M = np.zeros((len(names), 3, 4))
        for i, n in enumerate(names):
            A, t = T.get(n, T['hips'])
            M[i, :, :3], M[i, :, 3] = A, t
        mm = np.einsum('vb,bij->vij', w, M)
        self.v = np.einsum('vij,vj->vi', mm[:, :, :3], v)+mm[:, :, 3]
        self.w, self.names, self.mm = w, names, mm
        bones = list(B.BONES)
        for s in 'rl':
            A, t = T[f'hand_{s}']
            for mh, f in FINGERS:
                a, b = joint(v, f'{mh}_01_{s}'), joint(v, f'{mh}_02_{s}')
                bones.append((f'{f}a_{s}', f'hand_{s}', tuple(A@a+t)))
                bones.append((f'{f}b_{s}', f'{f}a_{s}', tuple(A@b+t)))
        self.bones = bones
        self.head = {b[0]: np.array(b[2]) for b in bones}

    def carry(self, d):
        """Apply the bone transforms to per-vertex offsets (for face shapes)."""
        return np.einsum('vij,vj->vi', self.mm[:, :, :3], d)

    def face(self, name):
        return self.carry(conv(delta('face/'+name)))


def normals(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    n = np.cross(b-a, c-a)
    if f.shape[1] == 4:
        n = np.cross(c-a, v[f[:, 3]]-b)
    out = np.zeros_like(v)
    for k in range(f.shape[1]):
        np.add.at(out, f[:, k], n)
    return out/np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def patch(f, fit):
    """Region of the base UV layout per face: 'head' faces are painted on their own texture."""
    u = UV[FT[f]].mean(1)
    head = (u[:, 0] > .635) & (u[:, 1] > .14) & (u[:, 1] < .83)
    inner = (u[:, 1] < .14) & (u[:, 0] > .75)
    ears = (u[:, 0] < .156) & (u[:, 1] > .53) & (u[:, 1] < .65)
    c = fit.v[F[f]].mean(1)
    up = (c[:, 2] > fit.head['neck'][2]-.04) & (np.abs(c[:, 0]) < .2)          # the forearm shares that corner of the layout
    return head & up, inner & up, ears & up
