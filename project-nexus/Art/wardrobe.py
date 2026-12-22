"""Garments and gear of the V2 characters, cut to any body from human.py."""
import numpy as np
from scipy.spatial import cKDTree
import nx
import human as H
import skin as S
import cloth as C
from cloth import Paint, cut, relax, drape, outside, hem, rim_of, fit_uv


class Surface:
    """Nearest point queries on a set of meshes, used to lay straps and patches on top of clothes."""

    def __init__(self, *parts):
        P, N, W = [], [], []
        for v, f, w in parts:
            n = H.normals(v, f)
            use = np.unique(f)
            P += [v[use], v[f].mean(1)]
            fn = n[f].mean(1)
            N += [n[use], fn/np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)]
            W += [w[use], w[f].mean(1)]
        self.p, self.n, self.w = np.concatenate(P), np.concatenate(N), np.concatenate(W)
        self.tree = cKDTree(self.p)

    def lay(self, q, k=6):
        """Project points onto the surface: (points, normals)."""
        d, i = self.tree.query(q, k=k)
        w = 1/np.maximum(d, 1e-4)
        w /= w.sum(1, keepdims=True)
        n = (self.n[i]*w[..., None]).sum(1)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        off = (((q[:, None]-self.p[i])*self.n[i]).sum(-1)*w).sum(1)
        return q-n*off[:, None], n

    def weights(self, q):
        d, i = self.tree.query(q, k=4)
        w = 1/np.maximum(d, 1e-4)**2
        w /= w.sum(1, keepdims=True)
        return (self.w[i]*w[..., None]).sum(1)


class Outfit:
    """Collects the parts of a dressed figure: garments (own texture) and gear (tiled materials)."""

    def __init__(self, fit, tex, prefix, quality=1):
        self.fit, self.tex, self.prefix, self.q = fit, tex, prefix, quality
        self.parts, self.materials = [], []
        self.collider = None
        self.calm, self.poles = C.soft(fit)
        self.calm_fit = type('F', (), dict(v=self.calm, w=fit.w, head=fit.head))()

    def body(self):
        if self.collider is None:
            self.collider = C.body_object(self.fit, v=self.calm)
        return self.collider

    def done(self):
        import bpy
        if self.collider is not None:
            bpy.data.objects.remove(self.collider)
            self.collider = None

    def garment(self, name, choose, ease, paint, colours, grow=.05, pin=.035, frames=22, size=1024, least=.004, gravity=.35, relaxed=6, depth=.012, fuzz=.5, weave=None, solver=True):
        v, f, uv, w, n = cut(self.calm_fit, choose, self.q)
        e = ease(v)
        a = relax(v, f, relaxed)+n*e[:, None]
        rim = rim_of(f, len(v))
        if solver:
            d, _ = cKDTree(v[rim]).query(v)
            hold = np.clip(1-d/pin, 0, 1)
            hd = self.fit.head
            q = v-np.array([0, 0, hd['chest'][2]+.02])          # the front of the chest hangs smooth instead of catching on the body
            hold = np.maximum(hold, .75*S.smooth(.11, .06, np.abs(q[:, 2]))*S.smooth(.03, .06, v[:, 1])*S.smooth(.17, .13, np.abs(v[:, 0]))*(np.abs(v[:, 0]) < .2))
            a = drape(a, f, hold, self.body(), frames=frames, grow=grow, gravity=gravity)
            if not np.isfinite(a).all():
                raise RuntimeError(f'cloth solver failed for {name}')
            a = relax(a, f, 1)
            for q in self.poles:
                k = S.smooth(.055, .025, np.linalg.norm(v-q, axis=1))
                if k.max() > .5:
                    a = relax(a, f, 220, 1-k)
        a = outside(a, self.calm_fit, least)
        uv = fit_uv(uv)
        p = Paint(v, f, uv, size)          # painted in the bind shape, so that panels stay straight
        p.fuzz[:] = fuzz
        paint(p)
        key = f'{self.prefix}_{name}'
        p.save(self.tex+key)
        p.flat(self.tex+key, colours)
        out = hem(a, f, uv, w, depth)
        self.parts.append(dict(name=name, v=out[0], f=out[1], uv=out[2], w=out[3], mat=key, morphs={}))
        self.materials.append(dict(name=key, shader='cloth', texNormal=f'people/{key}_N', texMask=f'people/{key}_M', texRegion=f'people/{key}_R', colorA=list(colours[0]), colorB=list(colours[1]), colorC=list(colours[2]), smoothness=1, bump=1, param=[.30*fuzz*2, .5, .35, 14]))
        return self.parts[-1]

    def gear(self, name, ob, bone=None, surface=None):
        """Hard part from a Blender object. Follows one bone, or the surface it lies on."""
        import bpy
        self.parts.append(dict(name=name, ob=ob, bone=bone, surface=surface))
        return ob

    def surface(self, *names):
        return Surface(*[(p['v'], p['f'], p['w']) for p in self.parts if p['name'] in names])

    def strap(self, name, path, width, thick, material, surface, gap=.001, closed=False, n=40, rivets=None):
        """Band that follows the surface under it."""
        from scipy.interpolate import CubicSpline
        P = np.array(path, float)
        if closed:
            P = np.concatenate([P, P[:1]])
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        q = CubicSpline(t, P, bc_type='periodic' if closed else 'not-a-knot')(np.linspace(0, t[-1], n, endpoint=not closed))
        for _ in range(3):
            q, nr = surface.lay(q)
            q = q*.6+(np.roll(q, 1, 0)+np.roll(q, -1, 0))*.2 if closed else np.concatenate([q[:1], q[1:-1]*.6+(q[2:]+q[:-2])*.2, q[-1:]])
        q, nr = surface.lay(q)
        for _ in range(3):
            m = nr.copy()
            m[1:-1] = nr[1:-1]*.5+(nr[2:]+nr[:-2])*.25
            if closed:
                m = nr*.5+(np.roll(nr, 1, 0)+np.roll(nr, -1, 0))*.25
            nr = m/np.linalg.norm(m, axis=1, keepdims=True)
        tan = np.roll(q, -1, 0)-np.roll(q, 1, 0) if closed else np.gradient(q, axis=0)
        tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9)
        side = np.cross(tan, nr)
        b = thick*.3
        prof = [(-.5*width, 0), (-.5*width, thick-b), (-.5*width+b, thick), (.5*width-b, thick), (.5*width, thick-b), (.5*width, 0)]
        V, F = [], []
        m = len(prof)
        for i in range(len(q)):
            base = [q[i]+side[i]*x for x, _ in prof]
            low, _ = surface.lay(np.array(base))
            for (x, h), g in zip(prof, low):
                V.append(g+nr[i]*(h+gap))
        cnt = len(q)
        for i in range(cnt if closed else cnt-1):
            for j in range(m):
                a, c = i*m+j, i*m+(j+1) % m
                k = ((i+1) % cnt)*m
                F.append((a, c, k+(j+1) % m, k+j))
        if not closed:
            F += [tuple(range(m))[::-1], tuple((cnt-1)*m+j for j in range(m))]
        ob = nx.from_arrays(name, [tuple(p) for p in V], F, material)
        nx.sharp(ob, 45)
        self.gear(name, ob, surface=surface)
        return q, nr


def arm_param(p, head):
    """0 at the shoulder, 1 at the elbow, 2 at the wrist, for both arms."""
    x = np.abs(p[:, 0])
    q = np.stack([x, p[:, 1], p[:, 2]], -1)
    A, E, W = head['arm_r'], head['fore_r'], head['hand_r']
    a = ((q-A)@(E-A))/((E-A)@(E-A))
    b = ((q-E)@(W-E))/((W-E)@(W-E))
    return np.where(b > 0, 1+b, np.minimum(a, 1))


def on_arm(p, head):
    a = arm_param(p, head)
    x = np.abs(p[:, 0])
    A = head['arm_r']
    return (x > A[0]+.012) & (a > .02) & (p[:, 2] > head['hand_r'][2]-.25)


def level(a, v, f, z, near):
    """Bring a cut edge to one height."""
    r = rim_of(f, len(v)) & (np.abs(v[:, 2]-z) < near)
    a[r, 2] = z
    e = a[r]
    c = np.sign(e[:, 0])
    for s in (1, -1):                                                  # and to a smooth outline
        k = np.flatnonzero(r)[c == s]
        if len(k) < 6:
            continue
        m = a[k][:, :2].mean(0)
        d = a[k][:, :2]-m
        t, h = np.arctan2(d[:, 1], d[:, 0]), np.linalg.norm(d, axis=1)
        o = np.argsort(t)
        x = h[o]
        for _ in range(12):
            x = x*.5+(np.roll(x, 1)+np.roll(x, -1))*.25
        h[o] = np.maximum(x, h[o]*.97)
        a[k, :2] = m+np.stack([np.cos(t), np.sin(t)], -1)*h[:, None]


def shoe(fit, s, grow=.0055, stations=22, ring=24):
    """Upper of a shoe as a loft through slices of the real foot. Returns vertices and quads."""
    hd = fit.head
    ids = np.unique(H.F[H.faces('body')])
    p = fit.v[ids]
    p = p[(p[:, 0]*s > .02) & (p[:, 2] < .135)]
    heel, toe = p[:, 1].min(), p[:, 1].max()
    axis = hd['toe_r'][:2]-hd['foot_r'][:2]
    axis = axis/np.linalg.norm(axis)*np.array([s, 1])
    org = hd['foot_r'][:2]*np.array([s, 1])
    side = np.array([axis[1], -axis[0]])
    t = (p[:, :2]-org)@axis
    u = (p[:, :2]-org)@side
    lo, hi = t.min(), t.max()
    T = np.linspace(0, 1, stations)
    T = lo-.004+(hi-lo+.012)*(.5-.5*np.cos(T*np.pi))*.6+(hi-lo+.012)*T*.4
    rows = []
    for a in T:
        m = np.abs(t-a) < .011
        if m.sum() < 6:
            m = np.argsort(np.abs(t-a))[:14]
        rows.append([u[m].min(), u[m].max(), min(p[m, 2].max(), .125), p[m, 2].min()])
    R = np.array(rows)
    for _ in range(3):
        R[1:-1] = R[1:-1]*.5+(R[2:]+R[:-2])*.25
    k = np.clip((T-lo)/(hi-lo), 0, 1)
    round_ = np.sqrt(np.clip(1-(np.maximum(0, k-.80)/.225)**2, .03, 1))*np.sqrt(np.clip(1-(np.maximum(0, .12-k)/.135)**2, .03, 1))
    V = []
    for i, a in enumerate(T):
        c, h = (R[i, 0]+R[i, 1])/2, (R[i, 1]-R[i, 0])/2+grow
        top = R[i, 2]+grow+.004*S.smooth(.5, .9, k[i])
        h = h*round_[i]
        top = .016+(top-.016)*(.35+.65*round_[i])
        for j in range(ring):
            b = np.pi*(j/(ring-1))
            x, z = np.cos(b), np.sin(b)
            e = .74
            x, z = np.sign(x)*abs(x)**e, abs(z)**(e+.10)
            q = org+axis*a+side*(c+h*x*(1-.05*z))
            V.append((q[0], q[1], .010+(top-.010)*z))
    F = []
    for i in range(stations-1):
        for j in range(ring-1):
            q = (i*ring+j, i*ring+j+1, (i+1)*ring+j+1, (i+1)*ring+j)
            F.append(q)
    for i, flip in ((0, 0), (stations-1, 1)):                          # close heel and toe
        for j in range(ring//2-1):
            q = (i*ring+j, i*ring+ring-1-j, i*ring+ring-2-j, i*ring+j+1)
            F.append(q if flip else q[::-1])
    V = np.array(V)
    F = np.array(F)
    n = H.normals(V, F)
    if (n[:, 2]).mean() < 0:
        F = F[:, ::-1]
    return V, F, k


def boots(o, top=.30, sole='rubber', calf=.006, paint=None, colours=None, thick=.026):
    """Boots: shaft from the calf, shoe lofted over the foot, own sole with heel."""
    fit = o.fit
    hd = fit.head
    ank = .100

    def pick(c):
        return (c[:, 2] < top) & (c[:, 2] > ank-.035) & (np.abs(c[:, 0]) < .30) & (c[:, 1] < hd['foot_r'][1]+.075)
    v, f, uv, w, n = cut(fit, pick, o.q)
    a = relax(v, f, 6)+n*(.0045+calf*S.smooth(.10, .18, v[:, 2]))[:, None]
    folds = .0024*np.sin(v[:, 2]*210+3*np.sin(v[:, 1]*40))*S.smooth(.07, .10, v[:, 2])*S.smooth(.22, .15, v[:, 2])
    a = outside(a+n*folds[:, None], fit, .003)
    level(a, v, f, top, .035)
    uv = fit_uv(uv)*np.array([1, .52])
    vs, fs, us, ws, bs = [a], [f], [uv], [w], [v]
    k = len(a)
    for s in (1, -1):
        q, g, along = shoe(fit, s)
        st, rg = len(along), len(q)//len(along)
        gu = np.stack([np.repeat(np.linspace(.02, .98, st), rg), np.tile(np.linspace(0, 1, rg), st)], -1)
        gu = gu*np.array([.47, .40])+np.array([.01 if s > 0 else .51, .56])
        ww = np.zeros((len(q), len(fit.names)))
        sd = 'r' if s > 0 else 'l'
        m = S.smooth(hd['toe_r'][1]-.025, hd['toe_r'][1]+.02, q[:, 1])
        ww[:, fit.names.index('foot_'+sd)] = 1-m
        ww[:, fit.names.index('toe_'+sd)] = m
        vs.append(q); fs.append(g+k); us.append(gu[g]); ws.append(ww); bs.append(q)
        k += len(q)
    a, f, uv, w, bind = np.concatenate(vs), np.concatenate(fs), np.concatenate(us), np.concatenate(ws), np.concatenate(bs)
    key = f'{o.prefix}_boots'
    p = Paint(bind, f, uv, 1024)
    p.fuzz[:] = .05
    p.rough[:] = .52
    if paint:
        paint(p)
    p.save(o.tex+key)
    colours = colours or ((.30, .19, .12), (.14, .12, .12), (.55, .42, .25))
    p.flat(o.tex+key, colours)
    out = hem(a, f, uv, w, .014, .005)
    o.parts.append(dict(name='boots', v=out[0], f=out[1], uv=out[2], w=out[3], mat=key, morphs={}))
    o.materials.append(dict(name=key, shader='cloth', texNormal=f'people/{key}_N', texMask=f'people/{key}_M', texRegion=f'people/{key}_R', colorA=list(colours[0]), colorB=list(colours[1]), colorC=list(colours[2]), smoothness=1, bump=1, param=[.05, .5, .1, 14]))
    from shapely.geometry import MultiPoint
    for s, q, ww in ((1, vs[1], ws[1]), (-1, vs[2], ws[2])):
        h = MultiPoint(q[q[:, 2] < .05][:, :2]).convex_hull.buffer(.0035).simplify(.0010)
        pts = np.array(h.exterior.coords)[:-1]
        ob = nx.extrude([tuple(c) for c in pts], thick, sole, bev=.0035, name=f'sole_{"r" if s > 0 else "l"}', seg=2)
        co = np.array([c.co[:] for c in ob.data.vertices])
        co[:, 2] -= co[:, 2].min()
        t = co[:, 1]
        arch = S.smooth(hd['foot_r'][1]-.002, hd['foot_r'][1]+.04, t)*S.smooth(hd['toe_r'][1]-.01, hd['toe_r'][1]-.06, t)
        co[:, 2] += np.where(co[:, 2] < thick*.5, arch*.009, 0)+.012*S.smooth(hd['toe_r'][1]+.02, hd['toe_r'][1]+.10, t)
        ob.data.vertices.foreach_set('co', co.astype(np.float32).ravel())
        ob.data.update()
        o.gear(ob.name, ob, surface=Surface((q, vs and fs[1]-len(vs[0]) if s > 0 else fs[2]-len(vs[0])-len(vs[1]), ww)))


def gloves(o, fingers=False, colours=((.16, .13, .12), (.55, .42, .25), (.30, .19, .12)), cuff=.05):
    fit = o.fit
    hd = fit.head
    idx = [i for i, n in enumerate(fit.names) if n[0] in 'ft' and n[-1] in 'rl' and n[:2] in ('f1', 'f2', 'f3', 'f4', 'th')]
    fw = fit.w[:, idx].sum(1)
    body = H.F[H.faces('body')]
    cw = {}

    def pick(c):
        a = arm_param(c, hd)
        t = cKDTree(fit.v[body].mean(1))
        _, i = t.query(c)
        fc = fw[body[i]].mean(1)
        return (np.abs(c[:, 0]) > .3) & (a > 2-cuff/.25) & (True if fingers else (fc < .78))
    v, f, uv, w, n = cut(fit, pick, 0)
    a = v+n*(.0016+.003*S.smooth(1.97, 1.86, arm_param(v, hd)))[:, None]
    uv = fit_uv(uv)
    p = Paint(v, f, uv, 1024)
    p.rough[:] = .55
    p.fuzz[:] = .05
    q = np.stack([np.abs(p.p[:, 0]), p.p[:, 1], p.p[:, 2]], -1)-hd['hand_r']
    import body as B
    along, across, back = q@B.FD, q[:, 1], q@B.HX
    p.panel(np.maximum(np.abs(along-.045)-.024, np.maximum(np.abs(across)-.030, back)), 2, rough=.45)
    p.panel(np.abs(along+.012)-.010, 1, rough=.4)
    p.weave('leather', .00012)
    p.wear(.6, 4)
    key = f'{o.prefix}_gloves'
    p.save(o.tex+key)
    p.flat(o.tex+key, colours)
    out = hem(a, f, uv, w, .004, .0016)
    o.parts.append(dict(name='gloves', v=out[0], f=out[1], uv=out[2], w=out[3], mat=key, morphs={}))
    o.materials.append(dict(name=key, shader='cloth', texNormal=f'people/{key}_N', texMask=f'people/{key}_M', texRegion=f'people/{key}_R', colorA=list(colours[0]), colorB=list(colours[1]), colorC=list(colours[2]), smoothness=1, bump=1, param=[.05, .5, .1, 14]))


# ---------------------------------------------------------------- the courier outfit
def courier(o, colours=((.80, .27, .17), (.90, .86, .77), (.17, .20, .24))):
    """Juno: cropped flight jacket, technical trousers, boots, harness and the folded exosuit pack."""
    fit, hd = o.fit, o.fit.head
    waist = hd['spine'][2]-.015
    neck = hd['neck'][2]

    def jacket(c):
        a = arm_param(c, hd)
        arm = on_arm(c, hd)
        x = np.abs(c[:, 0])
        torso = (c[:, 2] > waist) & (c[:, 2] < neck+.034-.35*(c[:, 1]-hd['neck'][1])) & (x < .30)
        return np.where(arm, a < 1.86, torso)

    def ease(v):
        a = arm_param(v, hd)*on_arm(v, hd)
        return .012+.009*S.smooth(.15, .6, a)+.006*S.smooth(1.0, 1.5, a)-.008*S.smooth(1.65, 1.84, a)+.010*S.smooth(waist+.16, waist+.05, v[:, 2])*(a <= 0)-.006*S.smooth(neck-.02, neck+.02, v[:, 2])*(a <= 0)

    def paint(p):
        q = p.p
        x, y, z = q[:, 0], q[:, 1], q[:, 2]
        ax = np.abs(x)
        a = np.where(on_arm(q, hd), arm_param(q, hd), 0)
        p.weave('twill', .00013)
        chest = hd['chest'][2]
        # cream yoke over shoulders and chest with a slanted lower edge
        yoke = np.maximum(-(z-(chest+.125+.35*(ax-.06)*np.where(y > 0, 1, .4))), a-.34)
        p.panel(yoke, 1)
        # dark side panels and inner sleeves for movement
        side = np.maximum(np.abs(y+.004)-.030-.05*np.clip(chest+.02-z, 0, .1), np.maximum(z-(chest+.085), .095-ax))
        p.panel(np.where(a > 0, 1, side), 2)
        p.panel(np.where((a > .92) & (a < 1.36), np.abs(a-1.14)*.24-.045, 1), 2)
        # sleeve stripes
        for c0, w0, k in ((.52, .016, 1), (.62, .006, 1)):
            p.panel(np.where(a > .1, np.abs(a-c0)*.28-w0, 1), k)
        # ribbed waistband and cuffs
        rib = (z < waist+.045) & (a <= 0)
        cuff = a > 1.68
        zone = np.zeros(3)
        zone[2] = 1
        k = (rib | cuff).astype(np.float32)
        p.zone = p.zone*(1-k[:, None])+zone*k[:, None]
        t = np.where(cuff, np.arctan2(y-hd['hand_r'][1], ax-hd['hand_r'][0]-.0)*.034*2.2, np.arctan2(x, y)*.12)
        p.height += k*.0011*np.sin(t*900)
        p.shade *= 1-.22*k*(np.sin(t*900) < -.3)
        p.seam(np.where(a <= 0, z-(waist+.045), 1), stitch=False)
        p.seam(np.where(a > 0, (a-1.68)*.25, 1), stitch=False)
        p.seam(np.where((a <= 0) & (ax < .10), z-(neck-.004)+.35*(y-hd['neck'][1]), 1))
        # front zip, slightly off centre, with metal teeth
        zx = x-.030-.10*np.clip(z-chest-.06, 0, .2)
        front = np.where((y > 0) & (a <= 0), np.abs(zx), 1)
        k = S.smooth(.0065, .0052, front)
        p.zone = p.zone*(1-k[:, None])+zone*k[:, None]
        teeth = S.smooth(.0030, .0022, front)
        p.metal = np.maximum(p.metal, teeth*.9)
        p.rough = p.rough*(1-teeth)+.32*teeth
        p.height += teeth*(.0008+.0008*(np.sin(z*2100) > 0))
        p.seam(np.where((y > 0) & (a <= 0), np.abs(np.abs(zx)-.013), 1), .0009)
        # chest pocket and shoulder seams
        pk = np.maximum(np.abs(x+.078)-.034, np.abs(z-(chest+.075)-.25*(x+.078))-.0035)
        p.panel(np.where((y > .02) & (a <= 0), pk, 1), 2)
        p.seam(np.where(a > 0, (a-.06)*.28, 1))
        # courier mark on the left arm: ring with a wing
        m = q-np.array([-(hd['arm_r'][0]*.68+hd['fore_r'][0]*.32), hd['arm_r'][1], hd['arm_r'][2]*.68+hd['fore_r'][2]*.32])
        out = np.where(x < 0, 0, 1)
        p.seam(np.where((x < 0) & (a > 0), np.hypot(m[:, 1], m[:, 2])-.022, 1), .0016, stitch=False)
        p.wear(.5, 2)
    o.garment('jacket', jacket, ease, paint, colours, grow=.075, pin=.03, gravity=.35, size=2048 if o.q else 1024, frames=22, relaxed=10)

    top = hd['spine'][2]-.012
    ankle = .250

    def pants(c):
        return (c[:, 2] < top) & (c[:, 2] > ankle) & (np.abs(c[:, 0]) < .27) & ~((np.abs(c[:, 0]) > .215) & (c[:, 2] > hd['thigh_r'][2]-.25))

    def pants_ease(v):
        z = v[:, 2]
        return .006+.012*S.smooth(1.0, .75, z)-.013*S.smooth(.37, .31, z)

    def pants_paint(p):
        q = p.p
        ax, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
        kz = hd['shin_r'][2]
        p.weave('twill', .00015)
        # articulated knee
        kn = np.maximum(np.abs(z-kz)-.075, np.abs(ax-hd['shin_r'][0])-.046-.1*(kz-z)*0)
        p.panel(np.where(y > hd['shin_r'][1]-.005, kn, 1), 2, rough=.6, raised=.0018)
        for d in (-.035, 0, .035):
            p.seam(np.where((y > hd['shin_r'][1]) & (kn < -.004), z-kz-d, 1), .0016, stitch=False)
        # outer stripe
        out = np.abs(y+.012)-.011
        p.panel(np.where((ax > hd['thigh_r'][0]+.02) & (kn > .004), np.maximum(out, np.abs(z-.66)-.20), 1), 1)
        # thigh pocket
        pc = np.maximum(np.abs(z-(hd['thigh_r'][2]-.20))-.07, np.abs(y-.035)-.045)
        p.panel(np.where((ax > hd['thigh_r'][0]+.015) & (y > -.004), pc, 1), 0, raised=.0016)
        p.seam(np.where((ax > hd['thigh_r'][0]+.015) & (pc < -.003), z-(hd['thigh_r'][2]-.155), 1))
        # hip pockets, fly and inner seams
        p.seam(np.where(y > .02, (z-(top-.055))+.8*(ax-.11), 1)*np.where(ax > .06, 1, 9))
        p.seam(np.where((y > 0) & (z > hd['thigh_r'][2]-.05), q[:, 0], 1))
        p.seam(np.where((y < 0) & (z > hd['thigh_r'][2]-.07), q[:, 0], 1))
        p.wear(.7, 3)
    o.garment('trousers', pants, pants_ease, pants_paint, ((.20, .235, .28), (.80, .27, .17), (.12, .13, .15)), grow=.03, pin=.03, gravity=.25, frames=20, relaxed=24, size=1024)

    def boot_paint(p):
        q = p.p
        ax, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
        p.weave('leather', .00014)
        p.panel(np.where(y > hd['toe_r'][1]-.012, z-.075-.5*(y-hd['toe_r'][1]), 1)*np.where(z < .1, 1, 9), 1, rough=.42)
        p.panel(np.where(y < hd['foot_r'][1]-.012, np.abs(z-.06)-.045, 1), 1, rough=.42)
        for h in (.135, .185, .235):
            p.panel(np.abs(z-h-.10*(y-hd['foot_r'][1]))-.0085, 1, rough=.45, raised=.0022)
        p.panel(.292-z, 2, rough=.5)
        p.seam(np.where(z > .10, y-hd['foot_r'][1]+.002, 1))
        p.wear(1., 5)
    boots(o, .315, calf=.019, paint=boot_paint, colours=((.40, .235, .14), (.20, .135, .10), (.80, .74, .62)))
    gloves(o)

    skin = o.surface('jacket', 'trousers')
    hips = hd['hips'][2]
    ring = [(.155*np.sin(t), .115*np.cos(t)-.008, hips+.048-.012*np.cos(t)) for t in np.linspace(0, 2*np.pi, 13)[:-1]]
    o.strap('belt', ring, .034, .0042, 'leather', skin, closed=True, n=56)
    b = nx.box((.046, .010, .034), (0, 0, 0), 'brass', .003)
    nx.cut(b, nx.box((.026, .03, .016), (0, 0, 0)))
    p0, n0 = skin.lay(np.array([[.0, .13, hips+.038]]))
    o.gear('buckle', nx.move(b, tuple(p0[0]+n0[0]*.006)), 'hips')
    for s in (1, -1):
        pth = [(s*.078, .11, hips+.055), (s*.088, .115, hd['chest'][2]), (s*.092, .10, hd['chest'][2]+.13), (s*.085, .035, neck+.005), (s*.082, -.05, neck-.01), (s*.078, -.10, hd['chest'][2]+.10), (s*.070, -.10, hd['chest'][2]-.04)]
        o.strap('strap_'+('r' if s > 0 else 'l'), pth, .022, .0034, 'leather_dark', skin, n=46)
        q, n = skin.lay(np.array([(s*.092, .11, hd['chest'][2]+.075)]))
        bk = nx.box((.030, .007, .022), (0, 0, 0), 'brass', .002)
        o.gear('clip_'+('r' if s > 0 else 'l'), nx.move(bk, tuple(q[0]+n[0]*.006)), 'chest')
        # belt pouches on the hips
        q, n = skin.lay(np.array([(s*.165, -.035, hips+.006)]))
        a = np.degrees(np.arctan2(n[0][0], n[0][1]))
        g = nx.box((.062, .034, .075), (0, .014, 0), 'leather', .009, seg=3)
        lid = nx.box((.066, .038, .030), (0, .0155, .026), 'leather_dark', .008, seg=3)
        st = nx.box((.013, .006, .034), (0, .035, .012), 'brass', .002)
        for x in (g, lid, st):
            nx.move(x, tuple(q[0]+n[0]*.004), (0, 0, -a))
        o.gear('pouch_'+('r' if s > 0 else 'l'), nx.join([g, lid, st], 'pouch'), 'hips')
    pack(o, skin)
    scarf(o, skin)


def pack(o, skin):
    """HALCYON folded: a slim shell with two wing roots, a ring core and brass latches."""
    hd = o.fit.head
    q, n = skin.lay(np.array([(0, -.2, hd['chest'][2]+.075)]))
    y, z = q[0][1]-.004, q[0][2]
    P = []
    spine = nx.extrude([(-.040, -.115), (.040, -.115), (.056, -.04), (.052, .075), (.030, .105), (-.030, .105), (-.052, .075), (-.056, -.04)], .050, 'armor_dark', .006, axis='y', at=(0, y-.028, z), seg=3)
    P.append(spine)
    for s in (1, -1):
        w = nx.extrude([(0, .100), (.030, .092), (.056, .040), (.060, -.030), (.040, -.110), (.018, -.150), (.006, -.120), (.002, 0)], .030, 'armor_primary', .006, axis='y', at=(0, 0, 0), seg=3)
        if s < 0:
            nx.move(w, scale=(-1, 1, 1))
        nx.move(w, (s*.030, y-.050, z+.004), (-7, 0, s*-16))
        f = nx.extrude([(0, .070), (.018, .064), (.036, .015), (.034, -.040), (.016, -.100), (.004, -.080)], .012, 'armor_secondary', .003, axis='y', at=(0, 0, 0))
        if s < 0:
            nx.move(f, scale=(-1, 1, 1))
        nx.move(f, (s*.042, y-.068, z+.002), (-7, 0, s*-16))
        g = nx.box((.0035, .006, .070), (s*.0265, y-.0665, z+.002), 'armor_glow', .0015)
        c = nx.cyl(.0085, .030, 16, 'brass', 'x', (s*.034, y-.045, z+.103), .002)
        P += [w, f, g, c]
    ring = nx.lathe([(.0165, -.004), (.0225, -.004), (.0245, 0), (.0225, .005), (.0175, .005)], 32, 'brass', 'y', (0, y-.058, z+.035))
    core = nx.lathe([(0, .006), (.010, .0045), (.0165, 0), (.0165, -.003), (0, -.003)], 28, 'armor_core', 'y', (0, y-.058, z+.035))
    nx.move(core, (0, 0, 0))
    P += [ring, core]
    for h in (-.052, -.072, -.092):
        P.append(nx.box((.030, .006, .007), (0, y-.056, z+h), 'armor_metal', .002))
    o.gear('pack', nx.join(P, 'pack'), 'chest')


def scarf(o, skin):
    """Teal scarf: soft wrapped rings around the neck and two tails that hang on the cloth bones."""
    fit, hd = o.fit, o.fit.head
    neck = hd['neck']
    body = Surface((fit.v, H.F[H.faces('body')], fit.w))
    V, F, U = [], [], []
    rng = np.random.default_rng(4)
    seg, m = 96, 20
    cloud = np.concatenate([body.p, skin.p])
    cloud = cloud[(cloud[:, 2] > neck[2]-.12) & (cloud[:, 2] < neck[2]+.06) & (np.abs(cloud[:, 0]) < .18)]
    low = cloud[:, 2]
    k = low < neck[2]+.004
    flat, low = cKDTree(cloud[k][:, :2]), low[k]
    rings = ((-.030, .016, .017, 0.), (-.006, .0135, .013, 1.9), (-.046, .013, .014, 3.7))
    for r, (dz, th, gap, ph) in enumerate(rings):
        a = np.linspace(0, 2*np.pi, seg, endpoint=False)
        ctr = np.array([0, neck[1]+.010])
        way = np.stack([np.sin(a), np.cos(a)], -1)
        z0 = neck[2]+dz+.026-.030*np.cos(a)+.005*np.cos(a+ph)
        rel, rh = cloud[:, :2]-ctr, np.linalg.norm(cloud[:, :2]-ctr, axis=1)
        R = np.zeros(seg)
        for i in range(seg):                              # distance of the neck in this direction
            near = (np.abs(cloud[:, 2]-z0[i]) < .014) & (rel@way[i] > .93*rh) & (rh < .105)
            R[i] = rh[near].max() if near.any() else .062
        for _ in range(8):
            R = R*.4+(np.roll(R, 1)+np.roll(R, -1))*.3
        R = np.clip(R, .055, .092)+gap*(1+.10*np.sin(a*2+ph))
        c = np.concatenate([ctr+way*R[:, None], z0[:, None]], 1)
        d, i = flat.query(c[:, :2], k=10)                 # rest on the shoulders
        c[:, 2] = np.maximum(c[:, 2], np.where(d < .02, low[i], -9).max(1)+th*.75)
        for _ in range(6):
            c = c*.5+(np.roll(c, 1, 0)+np.roll(c, -1, 0))*.25
        t = np.roll(c, -1, 0)-np.roll(c, 1, 0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        up = np.array([0, 0, 1.])
        s = np.cross(t, up)
        s /= np.linalg.norm(s, axis=1, keepdims=True)
        up = np.cross(s, t)
        base = len(V)
        for i in range(seg):
            for j in range(m):
                b = 2*np.pi*j/m
                k = th*(1+.13*np.sin(b*5+a[i]*2+ph)+.09*np.sin(b*9-a[i]*3+ph*2)+.05*np.sin(a[i]*7+b*2)+.10*np.sin(a[i]*2+ph))
                V.append(c[i]+s[i]*np.cos(b)*k*.82+up[i]*np.sin(b)*k*1.25)
        for i in range(seg):
            for j in range(m):
                F.append((base+i*m+j, base+i*m+(j+1) % m, base+((i+1) % seg)*m+(j+1) % m, base+((i+1) % seg)*m+j))
    # tails
    for x0, L, wd, ph in ((.030, .46, .052, 0.), (-.022, .33, .046, 1.4)):
        nl, nw = 30, 9
        base = len(V)
        for i in range(nl):
            t = i/(nl-1)
            y = -.118-.050*min(t*2.6, 1)-.018*np.sin(t*5+ph)
            z = neck[2]-.005-L*t
            for sd in (0, 1):
                for j in range(nw):
                    u = j/(nw-1)*2-1
                    w = wd*(.55+.45*min(t*3, 1))*(1+.18*t)*.5
                    fold = .0075*np.sin(u*6.5+t*3+ph)*(1-.3*t)
                    V.append(np.array([x0+.02*t+u*w, y+fold-(.0028 if sd else 0), z-.006*np.cos(u*3)*t]))
        for i in range(nl-1):
            for sd in (0, 1):
                for j in range(nw-1):
                    a = base+(i*2+sd)*nw+j
                    b = a+2*nw
                    F.append((a, b, b+1, a+1) if sd == 0 else (a, a+1, b+1, b))
            for j, flip in ((0, 1), (nw-1, 0)):
                a, b = base+(i*2)*nw+j, base+(i*2+1)*nw+j
                q = (a, b, b+2*nw, a+2*nw)
                F.append(q if flip else q[::-1])
        a = base+(nl-1)*2*nw
        F += [(a+j, a+nw+j, a+nw+j+1, a+j+1) for j in range(nw-1)]
    ob = nx.from_arrays('scarf', [tuple(p) for p in V], F, 'scarf_cloth')
    o.gear('scarf', ob, bone=('chest', 'neck', 'scarf1', 'scarf2', 'scarf3'))


# ---------------------------------------------------------------- general cuts for everybody else
def top(o, colours, name='top', length=.0, sleeve=1.86, collar=.034, ease=.012, grow=.06, open_neck=0., paint=(), size=1024, fuzz=.5, weave='twill', gravity=.35, loose=0.):
    """Upper garment. sleeve in arm units (0 shoulder, 1 elbow, 2 wrist), length: metres below the waist.
    paint: names out of zip, buttons, yoke, stripe, rib, pocket, side, lapel, seams, patch, band, plackard."""
    fit, hd = o.fit, o.fit.head
    waist, neck, chest = hd['spine'][2]-.015-length, hd['neck'][2], hd['chest'][2]

    def pick(c):
        a = arm_param(c, hd)
        x = np.abs(c[:, 0])
        lim = neck+collar-.35*(c[:, 1]-hd['neck'][1])
        if open_neck:
            lim = lim-open_neck*np.maximum(0, 1-x/.075)*(c[:, 1] > hd['neck'][1])
        return np.where(on_arm(c, hd), a < sleeve, (c[:, 2] > waist) & (c[:, 2] < lim) & (x < .30))

    def eas(v):
        a = arm_param(v, hd)*on_arm(v, hd)
        e = ease+loose*S.smooth(.1, .6, a)+loose*S.smooth(neck-.1, waist, v[:, 2])*(a <= 0)
        if 'rib' in paint:
            e = e-(ease*.6+loose*.8)*S.smooth(sleeve-.22, sleeve-.04, a)+.006*S.smooth(waist+.16, waist+.05, v[:, 2])*(a <= 0)
        return e-ease*.5*S.smooth(neck-.02, neck+.02, v[:, 2])*(a <= 0)

    def draw(p):
        q = p.p
        x, y, z = q[:, 0], q[:, 1], q[:, 2]
        ax = np.abs(x)
        arm = on_arm(q, hd)
        a = np.where(arm, arm_param(q, hd), 0)
        body = a <= 0
        front = body & (y > hd['chest'][1])
        p.weave(weave, .00016 if weave != 'knit' else .00026)

        def ribs(k, t):
            zone = np.array([0, 0, 1.])
            k = k.astype(np.float32)
            p.zone = p.zone*(1-k[:, None])+zone*k[:, None]
            p.height += k*.0010*np.sin(t)
            p.shade *= 1-.2*k*(np.sin(t) < -.3)
        if 'yoke' in paint:
            p.panel(np.maximum(-(z-(chest+.13+.25*ax)), a-.30), 1)
        if 'band' in paint:
            p.panel(np.where(body, np.abs(z-(chest+.01))-.040, np.abs(a-.62)*.28-.026), 1)
        if 'side' in paint:
            p.panel(np.where(a > 0, 1, np.maximum(np.abs(y+.004)-.035, .095-ax)), 2)
        if 'stripe' in paint:
            p.panel(np.where(arm & (a > .05), np.abs(y-hd['arm_r'][1])-.011, 1)*np.where(q[:, 2] > hd['arm_r'][2]-10, 1, 1), 1)
        if 'patch' in paint:
            p.panel(np.where((a > .86) & (a < 1.22), np.maximum(np.abs(a-1.04)*.25-.045, y-hd['fore_r'][1]+.0), 1), 2)
        if 'rib' in paint:
            t = np.where(arm, np.arctan2(y-hd['hand_r'][1], ax-hd['hand_r'][0])*.075, np.arctan2(x, y)*.12)
            ribs((z < waist+.040) & body | (a > sleeve-.16) | body & (np.hypot(x, y-hd['neck'][1]) < .082) & (z > neck-.004-.35*(y-hd['neck'][1])), t*900)
            p.seam(np.where(body, z-(waist+.04), 1), stitch=False)
        mid = np.where(front, np.abs(x), 1)
        if 'zip' in paint:
            k = S.smooth(.0065, .0052, mid)
            p.zone = p.zone*(1-k[:, None])+np.array([0, 0, 1.])*k[:, None]
            teeth = S.smooth(.0030, .0022, mid)
            p.metal = np.maximum(p.metal, teeth*.9)
            p.rough = p.rough*(1-teeth)+.32*teeth
            p.height += teeth*(.0008+.0008*(np.sin(z*2100) > 0))
            p.seam(np.where(front, np.abs(mid-.013), 1), .0009)
        if 'buttons' in paint or 'double' in paint:
            off = .045 if 'double' in paint else .0
            p.seam(np.where(front, x-(-.018 if not off else -.07), 1), .0014)
            for h in np.arange(waist+.05, neck-.035, .075 if off else .062):
                for s in ((1, -1) if off else (1,)):
                    d = np.where(front, np.hypot(x-s*off, z-h), 1)
                    k = S.smooth(.0085, .0070, d)
                    p.metal = np.maximum(p.metal, k*(.95 if off else 0))
                    p.rough = p.rough*(1-k)+.33*k
                    p.height += k*.0022-S.smooth(.0030, .0018, d)*.0012
                    p.zone = p.zone*(1-k[:, None])+np.array([0, 1. if off else 0, 0 if off else 1.])*k[:, None]
        if 'pocket' in paint:
            for s in (1, -1):
                d = np.where(front, np.maximum(np.abs(x-s*.082)-.040, np.abs(z-(chest+.045))-.046), 1)
                p.panel(d, 0, raised=.0016)
                p.seam(np.where(d < -.002, z-(chest+.066)-.18*np.abs(x-s*.082), 1))
        if 'pouch' in paint:
            d = np.where(front, np.maximum(ax-.095+.35*np.maximum(z-(waist+.09), 0), np.abs(z-(waist+.105))-.060), 1)
            p.panel(d, 0, raised=.0022)
        if 'lapel' in paint:
            d = np.where(front, np.maximum(ax-(.018+.50*np.maximum(z-chest, 0)), chest-.02-z), 1)
            p.panel(d, 1, raised=.0018)
        if 'cuff' in paint:
            p.panel(np.where(arm, (sleeve-.20-a)*.25, 1), 1, raised=.0018)
            p.panel(np.where(arm, np.abs(a-(sleeve-.27))*.25-.004, 1), 1)
        if 'rank' in paint:
            for h in (.17, .24, .31):
                p.panel(np.where(arm, np.abs(a-h-.6*np.abs(y-hd['arm_r'][1]))*.28-.0045, 1), 1)
        p.seam(np.where(arm, (a-.06)*.28, 1))
        p.seam(np.where(body & (np.abs(y+.004) < .03) & (ax > .1), y+.004, 1))
        if 'rib' not in paint:
            p.seam(np.where(body, z-(waist+.014), 1), .0009)
            p.seam(np.where(arm, (a-(sleeve-.07))*.25, 1), .0009)
        p.wear(.5, 2)
    return o.garment(name, pick, eas, draw, colours, grow=grow, pin=.03, gravity=gravity, frames=20, size=size, relaxed=8, fuzz=fuzz)


def pants(o, colours, name='trousers', ankle=.12, ease=.014, width=.0, paint=(), size=1024, weave='twill', high=.0, fuzz=.4, grow=.035):
    """Trousers. ankle: height of the hem, width: extra room at the hem. paint: cargo, stripe, knee, crease, patches, cuff."""
    fit, hd = o.fit, o.fit.head
    zt = hd['spine'][2]-.012+high

    def pick(c):
        x = np.abs(c[:, 0])
        return (c[:, 2] < zt) & (c[:, 2] > ankle) & (x < .27) & ~((x > .215) & (c[:, 2] > hd['thigh_r'][2]-.25))

    def eas(v):
        z = v[:, 2]
        return .005+ease*S.smooth(zt-.05, .72, z)+width*S.smooth(.62, ankle, z)

    def draw(p):
        q = p.p
        ax, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
        kz = hd['shin_r'][2]
        lx = hd['thigh_r'][0]+(hd['shin_r'][0]-hd['thigh_r'][0])*np.clip((hd['thigh_r'][2]-z)/(hd['thigh_r'][2]-kz), 0, 1.8)
        out = ax > lx+.02
        p.weave(weave, .00016)
        if 'knee' in paint:
            kn = np.where(y > hd['shin_r'][1]-.005, np.maximum(np.abs(z-kz)-.075, np.abs(ax-lx)-.050), 1)
            p.panel(kn, 2, rough=.6, raised=.0018)
        if 'stripe' in paint:
            p.panel(np.where(out, np.abs(y+.012)-.010, 1), 1)
        if 'cargo' in paint:
            pc = np.where(out & (y > -.05), np.maximum(np.abs(z-(hd['thigh_r'][2]-.24))-.075, np.abs(y-.010)-.050), 1)
            p.panel(pc, 0, raised=.0028)
            p.panel(np.where(pc < .004, np.abs(z-(hd['thigh_r'][2]-.180))-.018, 1), 0, raised=.0024)
        if 'crease' in paint:
            p.height += .0010*S.smooth(.006, .0, np.where(y > 0, np.abs(ax-lx), 1))
        if 'patches' in paint:
            p.panel(np.where(y > 0, np.maximum(np.abs(z-kz-.05)-.05, np.abs(ax-lx-.01)-.04), 1), 1, rough=.8)
        if 'cuff' in paint:
            p.panel(np.where(z < ankle+.045, z-ankle-.045, 1), 0, raised=.003)
        p.seam(np.where(y > .02, (z-(zt-.055))+.8*(ax-.11), 1)*np.where(ax > .06, 1, 9))
        p.seam(np.where((y > 0) & (z > hd['thigh_r'][2]-.05), q[:, 0], 1))
        p.seam(np.where((y < 0) & (z > hd['thigh_r'][2]-.07), q[:, 0], 1))
        p.seam(np.where(z > zt-.06, z-(zt-.038), 1))
        p.wear(.7, 3)
    return o.garment(name, pick, eas, draw, colours, grow=grow, pin=.03, gravity=.3, frames=20, relaxed=12, size=size, fuzz=fuzz, weave=weave)


def skirt(o, colours, name='skirt', top_z=None, hem_z=.55, flare=.05, gap=0., span=2*np.pi, centre=np.pi, paint=None, size=1024, ease=.012, folds=.010, waves=9, on=('top', 'trousers'), fuzz=.5, weave='twill', solver=False):
    """Hanging cloth around the hips: coat tails, aprons, skirts. span/centre: covered angle, 0 = front."""
    fit, hd = o.fit, o.fit.head
    z0 = top_z if top_z is not None else hd['spine'][2]
    names = [n for n in on if any(p['name'] == n for p in o.parts)]
    sf = o.surface(*names) if names else Surface((fit.v, H.F[H.faces('body')], fit.w))
    seg, rows = (72, 22) if o.q else (36, 11)
    closed = span > 6.2 and gap <= 0
    ang = centre+np.linspace(-.5, .5, seg+1)*(span-gap)
    way = np.stack([np.sin(ang), np.cos(ang)], -1)
    ctr = np.array([0, hd['hips'][1]-.005])
    Z = np.linspace(z0, hem_z, rows)
    cl = sf.p[(np.abs(sf.p[:, 0]) < .27) & (sf.p[:, 2] < z0+.05)]
    arms = arm_param(cl, hd)*on_arm(cl, hd) > 0
    cl = cl[~arms]
    rel = cl[:, :2]-ctr
    R = np.zeros((rows, seg+1))
    for i, z in enumerate(Z):
        m = np.abs(cl[:, 2]-z) < (.022 if i else .008)
        R[i] = (rel[m]@way.T).max(0) if m.any() else R[i-1]          # support function: cloth spans from leg to leg
    for i in range(1, rows):
        R[i] = np.maximum(R[i], R[i-1]*.985)
    for _ in range(4):
        R[1:-1] = R[1:-1]*.5+(R[2:]+R[:-2])*.25
    t = np.linspace(0, 1, rows)[:, None]
    wave = np.sin(ang*waves)+.4*np.sin(ang*(waves*1.7)+1.3)
    room = np.clip((z0-Z)/.12, 0, 1)[:, None]
    R = R+.004+ease*room+flare*t**1.3+folds*t**.8*wave[None]
    V = np.concatenate([(ctr+way[None]*R[..., None]), np.repeat(Z[:, None, None], seg+1, 1)+.006*wave[None, :, None]*t[..., None]*0], -1).reshape(-1, 3)
    F, U = [], []
    n = seg+1
    for i in range(rows-1):
        for j in range(seg):
            F.append((i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1))
            U.append([(j/seg, 1-i/(rows-1)), (j/seg, 1-(i+1)/(rows-1)), ((j+1)/seg, 1-(i+1)/(rows-1)), ((j+1)/seg, 1-i/(rows-1))])
    F, U = np.array(F), np.array(U)*.98+.01
    if closed:                                                          # weld the seam at the back
        k = np.arange(len(V))
        k[seg::n] = k[0::n]
        F = k[F]
    nr = H.normals(V, F)
    if ((nr[:, :2])*(V[:, :2]-ctr)).sum(1).mean() < 0:
        F, U = F[:, ::-1], U[:, ::-1]
    w = np.zeros((len(V), len(fit.names)))
    s = S.smooth(-.10, .10, V[:, 0])
    d = np.clip((z0-V[:, 2])/max(z0-hem_z, .01), 0, 1)
    leg = .62*S.smooth(.05, .8, d)
    w[:, fit.names.index('hips')] = 1-leg
    w[:, fit.names.index('thigh_r')] = leg*s
    w[:, fit.names.index('thigh_l')] = leg*(1-s)
    up = S.smooth(hd['spine'][2]-.04, hd['spine'][2]+.06, V[:, 2])
    w *= (1-up)[:, None]
    w[:, fit.names.index('spine')] += up
    p = Paint(V, F, U, size)
    p.fuzz[:] = fuzz
    p.weave(weave, .00016)
    if paint:
        paint(p, z0, hem_z)
    e = np.minimum(np.abs(p.uv[:, 1]-.99)*(z0-hem_z), np.abs(p.uv[:, 1]-.01)*(z0-hem_z))
    p.seam(e-.012, .0011)
    p.wear(.6, 5)
    key = f'{o.prefix}_{name}'
    p.save(o.tex+key)
    p.flat(o.tex+key, colours)
    out = hem(V, F, U, w, .010)
    o.parts.append(dict(name=name, v=out[0], f=out[1], uv=out[2], w=out[3], mat=key, morphs={}))
    o.materials.append(dict(name=key, shader='cloth', texNormal=f'people/{key}_N', texMask=f'people/{key}_M', texRegion=f'people/{key}_R', colorA=list(colours[0]), colorB=list(colours[1]), colorC=list(colours[2]), smoothness=1, bump=1, twoSided=True, param=[.30*fuzz*2, .5, .35, 14]))
    return o.parts[-1]


def shell(o, name, at, size, surface, material='armor_dark', thick=.012, lift=.003, up=(0, 0, 1), corner=4., shape=None, bone=None, bulge=0., n=14, edge=.45, trim=None, normal=None):
    """Plate that follows the body under it. size: width, height. corner: 2 round .. 8 square. shape(u, v) -> (u, v) bends the outline."""
    q, nr = surface.lay(np.array([at], float))
    nr = nr[0] if normal is None else H.unit(np.array(normal, float))
    u = H.unit(np.cross(np.array(up, float), nr))
    if (np.abs(np.cross(np.array(up, float), nr))).max() < 1e-3:
        u = np.array([1., 0, 0])
    v = np.cross(nr, u)
    m = n if o.q else max(6, n//2)
    g = np.linspace(-1, 1, m+1)
    a, b = np.meshgrid(g, g, indexing='xy')
    a, b = a.ravel(), b.ravel()
    k = np.maximum(np.abs(a), np.abs(b))/np.maximum((np.abs(a)**corner+np.abs(b)**corner)**(1/corner), 1e-9)
    a, b = a*k, b*k
    if shape:
        a, b = shape(a, b)
    p = q[0]+np.outer(a*size[0]/2, u)+np.outer(b*size[1]/2, v)
    base, bn = surface.lay(p+nr*.04, 10)
    base = p+nr*(((base-p)@nr)[:, None])                               # keep the outline, take only the depth
    d = (base-p)@nr
    grid = d.reshape(m+1, m+1)
    for _ in range(5):
        e = np.pad(grid, 1, mode='edge')
        grid = grid*.4+.15*(e[:-2, 1:-1]+e[2:, 1:-1]+e[1:-1, :-2]+e[1:-1, 2:])
    d = np.maximum(grid.ravel(), d-.002)
    rim = np.maximum(np.abs(np.linspace(-1, 1, m+1)[None].repeat(m+1, 0)), np.abs(np.linspace(-1, 1, m+1)[:, None].repeat(m+1, 1))).ravel()
    dome = bulge*(1-rim**2)
    lower = p+np.outer(d+lift-.004, nr)
    upper = p+np.outer(d+lift+thick*np.where(rim > .999, edge, 1)+dome, nr)
    V = np.concatenate([upper, lower])
    F = []
    c = m+1
    for i in range(m):
        for j in range(m):
            F.append((i*c+j, i*c+j+1, (i+1)*c+j+1, (i+1)*c+j))
    ring = [(0, j) for j in range(m)]+[(i, m) for i in range(m)]+[(m, j) for j in range(m, 0, -1)]+[(i, 0) for i in range(m, 0, -1)]
    ids = [i*c+j for i, j in ring]
    for x, y in zip(ids, ids[1:]+ids[:1]):
        F.append((y, x, x+c*c, y+c*c))
    ob = nx.from_arrays(name, [tuple(x) for x in V], F, material)
    nx.sharp(ob, 38)
    parts = [ob]
    if trim:                                                           # raised line inside the rim
        inner = shell_line(upper, nr, ring, c, trim)
        parts.append(inner)
    ob = nx.join(parts, name) if len(parts) > 1 else ob
    o.gear(name, ob, bone=bone, surface=surface)
    return ob


def shell_line(upper, nr, ring, c, trim):
    material, inset, width = trim
    pts = np.array([upper[i*c+j] for i, j in ring])
    mid = pts.mean(0)
    grid = upper.reshape(c, c, 3)
    # take the second row of the grid so that the line stays on the plate
    m = c-1
    k = max(1, int(round(m*inset)))
    r = [(k, j) for j in range(k, m-k)]+[(i, m-k) for i in range(k, m-k)]+[(m-k, j) for j in range(m-k, k, -1)]+[(i, k) for i in range(m-k, k, -1)]
    path = [tuple(grid[i, j]+nr*width*.2) for i, j in r]
    return nx.pipe(path, width, material, 6, closed=True)


def helmet(o, name, colour='armor_dark', visor='visor', style='grunt', glow='armor_glow'):
    """Closed helmet from the shape of the head: shell, visor band, chin, ear caps."""
    fit, hd = o.fit, o.fit.head
    h = hd['head']
    body = Surface((fit.v, H.F[H.faces('body')], fit.w))
    head = body.p[(body.p[:, 2] > h[2]-.062) & (np.abs(body.p[:, 0]) < .12)]
    lo, hi = head.min(0), head.max(0)
    c = (lo+hi)/2
    r = (hi-lo)/2+np.array([.014, .020, .020])
    P = []

    def dome(k, z0, z1, mat, seg=40, rows=18, a0=0., a1=2*np.pi, exp=2.3, thick=.0, face=0.):
        V, F = [], []
        for i in range(rows+1):
            f = z0+(z1-z0)*i/rows
            s = max(0., 1-abs(f)**exp)**(1/exp)
            for j in range(seg+1):
                t = a0+(a1-a0)*j/seg
                x, y = np.sin(t), np.cos(t)
                sq = (abs(x)**2.4+abs(y)**2.4)**(-1/2.4)
                jaw = 1-face*max(0., -f)*(.35+.65*max(0., y))
                V.append((c[0]+x*sq*s*r[0]*k*jaw, c[1]+y*sq*s*r[1]*k, c[2]+f*r[2]*k))
        w = seg+1
        for i in range(rows):
            for j in range(seg):
                F.append((i*w+j+1, i*w+j, (i+1)*w+j, (i+1)*w+j+1))
        ob = nx.from_arrays('dome', V, F, mat)
        return ob
    P.append(dome(1.03, -.92, 1., colour, face=.18))
    if style == 'grunt':
        P.append(dome(1.055, -.10, .30, visor, 30, 6, -1.15, 1.15))
        P.append(dome(1.075, .30, .40, colour, 34, 3, -1.45, 1.45))
        P.append(dome(1.066, .06, .10, glow, 26, 2, -.95, .95))
    elif style == 'heavy':
        P.append(dome(1.06, .02, .16, visor, 30, 4, -1.0, 1.0))
        P.append(dome(1.12, .18, .62, colour, 36, 6, -1.7, 1.7))
        P.append(dome(1.14, -.80, -.06, colour, 30, 8, -.75, .75, face=.2))
        P.append(dome(1.072, .07, .11, glow, 26, 2, -.8, .8))
    elif style == 'scout':
        P.append(dome(1.05, -.30, .55, visor, 34, 12, -1.25, 1.25))
        for s in (1, -1):
            P.append(nx.cyl(.016, .020, 20, 'gun_metal', 'y', (c[0]+s*.035, c[1]+r[1]*1.06, c[2]+.018), .003))
            P.append(nx.cyl(.0115, .004, 20, glow, 'y', (c[0]+s*.035, c[1]+r[1]*1.06+.011, c[2]+.018), .001))
    elif style == 'post':
        P.append(dome(1.12, -.86, .16, colour, 36, 10, -1.2, 1.2, face=.25))
        P.append(dome(1.135, .02, .085, visor, 30, 3, -.72, .72))
        P.append(dome(1.142, .040, .064, glow, 26, 2, -.62, .62))
        P.append(dome(1.10, .26, 1., colour, 36, 8, -2.2, 2.2))
        for x in (-.030, -.015, 0, .015, .030):
            P.append(nx.box((.006, .010, .040), (c[0]+x, c[1]+r[1]*1.11, c[2]-r[2]*.52), 'gun_metal', .002))
    for s in (1, -1):
        P.append(nx.cyl(.030, .022, 28, 'gun_metal', 'x', (c[0]+s*(r[0]*1.05), c[1]-.004, c[2]-.012), .004))
        P.append(nx.cyl(.015, .030, 20, glow if style != 'heavy' else 'brass', 'x', (c[0]+s*(r[0]*1.05), c[1]-.004, c[2]-.012), .002))
    if style in ('grunt', 'heavy'):
        P.append(nx.cyl(.020, .040, 22, 'gun_metal', 'y', (c[0], c[1]+r[1]*1.02, c[2]-r[2]*.62), .004))
    ob = nx.join(P, name)
    o.gear(name, ob, 'head')
    return c, r


def pads(o, on, main, trim=('brass', .12, .0014), parts=('chest', 'back', 'shoulder', 'arm', 'fore', 'thigh', 'knee', 'shin'), k=1., thick=.012, second=None):
    """A set of armour plates laid onto the clothes."""
    hd = o.fit.head
    sf = o.surface(*on)
    second = second or main
    ch = hd['chest'][2]
    taper = lambda a, b: (a*(1-.20*np.maximum(0, -b)), b)
    cut_ = lambda f=.16, g=0.: (lambda a, b: (a*(1-f*np.maximum(0, -b)-g*np.maximum(0, b)), b))
    if 'chest' in parts:
        for s in (1, -1):
            shell(o, f'chest_{s}', (s*.068, .14, ch+.085), (.142*k, .185*k), sf, main, thick, .004, corner=7, shape=lambda a, b, s=s: (a*(1-.16*np.maximum(0, -b)), b+.16*a*s*(b < 0)+.05*a*s), bulge=.003, trim=trim, bone='chest')
        for i, (h, w) in enumerate(((-.030, .205), (-.083, .185), (-.134, .180))):
            shell(o, f'belly_{i}', (0, .14, ch+h*k), (w*k, .048*k), sf, second if i % 2 else main, thick*.8, .003, corner=8, shape=lambda a, b: (a, b-.35*(1-np.abs(a))), bone='spine' if i else 'chest', n=12)
    if 'back' in parts:
        shell(o, 'back_top', (0, -.14, ch+.095), (.270*k, .215*k), sf, main, thick, .004, corner=7, shape=cut_(.22), trim=trim, bone='chest')
        for i, h in enumerate((-.045, -.095, -.140)):
            shell(o, f'back_{i}', (0, -.14, ch+h*k), (.125*k, .044*k), sf, second, thick*.8, .003, corner=7, bone='spine' if i else 'chest', n=10)
        for s in (1, -1):
            shell(o, f'tasset_{s}', (s*.17, .02, hd['hips'][2]-.055), (.135*k, .150*k), sf, main, thick, .006, corner=7, shape=cut_(.2), trim=trim, bone='hips', normal=(s*.93, .30, .1), n=12)
    for s, d in ((1, 'r'), (-1, 'l')):
        A, E, W_ = [hd[f'{n}_{d}'] for n in ('arm', 'fore', 'hand')]
        T, K, Fo = [hd[f'{n}_{d}'] for n in ('thigh', 'shin', 'foot')]
        if 'shoulder' in parts:
            dirn = H.unit(E-A)
            shell(o, 'shoulder_'+d, A+dirn*.030+np.array([s*.05, 0, .06]), (.165*k, .150*k), sf, main, thick*1.1, .008, up=-dirn, corner=5, shape=cut_(.12), bulge=.006, trim=trim, bone='arm_'+d, normal=(s*.72, 0, .70))
            shell(o, 'shoulder2_'+d, A+dirn*.105+np.array([s*.05, 0, .03]), (.128*k, .070*k), sf, second, thick, .005, up=-dirn, corner=7, bone='arm_'+d, normal=(s*.80, 0, .60), n=12)
            shell(o, 'shoulder3_'+d, A+dirn*.160+np.array([s*.05, 0, .0]), (.115*k, .055*k), sf, main, thick, .004, up=-dirn, corner=7, bone='arm_'+d, normal=(s*.82, 0, .57), n=12)
        if 'fore' in parts:
            dirn = H.unit(W_-E)
            shell(o, 'fore_'+d, E+dirn*.130+np.array([s*.04, -.02, .02]), (.106*k, .185*k), sf, main, thick, .004, up=-dirn, corner=7, shape=cut_(.22), trim=trim, bone='fore_'+d, normal=(s*.72, -.45, .53))
            shell(o, 'elbow_'+d, E+np.array([s*.01, -.05, 0]), (.075*k, .085*k), sf, second, thick, .005, up=-dirn, corner=3.2, bulge=.005, bone='fore_'+d, normal=(s*.35, -.93, .1), n=12)
        if 'thigh' in parts:
            shell(o, 'thigh_'+d, T+(K-T)*.46+np.array([s*.05, .08, 0]), (.158*k, .240*k), sf, main, thick, .005, corner=7, shape=cut_(.20), trim=trim, bone='thigh_'+d, normal=(s*.45, .89, 0))
        if 'knee' in parts:
            shell(o, 'knee_'+d, K+np.array([0, .08, .010]), (.112*k, .105*k), sf, second, thick*1.1, .006, corner=4, bulge=.008, shape=lambda a, b: (a*(1-.2*np.abs(b)), b), bone='shin_'+d, normal=(0, 1, .05), n=12)
        if 'shin' in parts:
            shell(o, 'shin_'+d, K+(Fo-K)*.47+np.array([0, .08, 0]), (.112*k, .270*k), sf, main, thick, .006, corner=7, shape=cut_(.22), trim=trim, bone='shin_'+d, normal=(0, 1, 0))


# ---------------------------------------------------------------- outfits
def leather_boot(o, mask=(1,), bands=(.150,), toe=True):
    hd = o.fit.head

    def paint(p):
        q = p.p
        y, z = q[:, 1], q[:, 2]
        p.weave('leather', .00014)
        if toe:
            p.panel(np.where(z < .1, z-.075-.5*(y-hd['toe_r'][1]), 1)*np.where(y > hd['toe_r'][1]-.012, 1, 9), 1, rough=.42)
        for h in bands:
            p.panel(np.abs(z-h-.10*(y-hd['foot_r'][1]))-.0085, 1, rough=.45, raised=.0022)
        p.seam(np.where(z > .10, y-hd['foot_r'][1]+.002, 1))
        p.wear(1., 5)
    return paint


def sneaker(o):
    hd = o.fit.head

    def paint(p):
        q = p.p
        y, z = q[:, 1], q[:, 2]
        p.weave('knit', .0002)
        p.panel(np.where(z < .1, z-.050-.35*(y-hd['toe_r'][1]), 1)*np.where(y > hd['toe_r'][1]+.02, 1, 9), 1, rough=.6)
        p.panel(np.where(y < hd['foot_r'][1]-.02, np.abs(z-.07)-.040, 1), 1, rough=.6)
        p.panel(np.abs((y-hd['foot_r'][1]-.04)-.6*(z-.05))-.007, 2)
        for i in range(5):                                             # laces
            p.panel(np.where((z > .055) & (y > hd['foot_r'][1]+.02), np.abs(y-hd['foot_r'][1]-.035-.016*i)-.0028, 1), 1, raised=.0018)
        p.wear(.5, 5)
    return paint


def belt(o, on, material='leather', width=.034, buckle='brass', drop=0., name='belt'):
    hd = o.fit.head
    h = hd['hips'][2]+.048-drop
    ring = [(.16*np.sin(t), .125*np.cos(t)-.008, h-.012*np.cos(t)) for t in np.linspace(0, 2*np.pi, 13)[:-1]]
    sf = o.surface(*on)
    o.strap(name, ring, width, .0042, material, sf, closed=True, n=56 if o.q else 28)
    if buckle:
        b = nx.box((width+.012, .010, width), (0, 0, 0), buckle, .003)
        nx.cut(b, nx.box((width-.008, .03, width-.018), (0, 0, 0)))
        q, n = sf.lay(np.array([[.0, .16, h-.012]]))
        o.gear(name+'_buckle', nx.move(b, tuple(q[0]+n[0]*.006)), 'hips')
    return sf


def pouch(o, sf, at, size=(.062, .034, .075), material='leather', lid='leather_dark', bone='hips', name='pouch', metal='brass'):
    q, n = sf.lay(np.array([at], float))
    a = np.degrees(np.arctan2(n[0][0], n[0][1]))
    w, d, h = size
    P = [nx.box((w, d, h), (0, d*.42, 0), material, .008, seg=2), nx.box((w+.004, d+.004, h*.40), (0, d*.46, h*.35), lid, .007, seg=2), nx.box((w*.20, .006, h*.45), (0, d*1.02, h*.16), metal, .002)]
    for x in P:
        nx.move(x, tuple(q[0]+n[0]*.004), (0, 0, -a))
    o.gear(name, nx.join(P, name), bone)


def mechanic(o):
    """Teo: washed mustard hoodie under a work vest, cargo trousers, trainers, headphones."""
    hd = o.fit.head
    c = ((.74, .53, .20), (.26, .30, .33), (.62, .43, .15))
    top(o, c, sleeve=1.42, collar=.030, ease=.016, grow=.07, paint=('rib', 'pouch', 'seams'), fuzz=.8, weave='knit', loose=.006, length=.03)
    pants(o, ((.30, .32, .25), (.74, .53, .20), (.17, .18, .16)), ankle=.105, ease=.018, width=.010, paint=('cargo', 'knee'))
    boots(o, .150, sole='rubber', paint=sneaker(o), colours=((.82, .80, .75), (.26, .30, .33), (.74, .53, .20)), calf=.002, thick=.030)
    sf = belt(o, ('top', 'trousers'), 'leather_dark', buckle='gun_metal')
    pouch(o, sf, (.17, .02, hd['hips'][2]+.01), (.075, .040, .10), 'cloth_dark', 'leather_dark')
    hood(o, 'cloth_ochre')
    cans(o)


def hood(o, material, drop=.0):
    """Hood lying on the shoulders."""
    hd = o.fit.head
    n = hd['neck']
    V, F = [], []
    seg, rows = (40, 12) if o.q else (20, 7)
    for i in range(rows+1):
        t = i/rows
        for j in range(seg+1):
            a = np.pi*(.14+1.72*j/seg)                                # open at the front
            b = -np.cos(a)
            rx, ry = .068+.030*np.sin(np.pi*t)+.020*t, .070+.040*np.sin(np.pi*t)*max(b, 0)+.012*t
            x, y = np.sin(a)*rx, np.cos(a)*ry
            z = .038-.105*t*(.45+.75*max(b, 0))+.026*np.sin(np.pi*t)*(.4+.8*max(b, 0))-.05*max(-b, 0)
            f = 1+.05*np.sin(a*9+t*4)*t
            V.append((n[0]+x*f, n[1]+.004+y*f-.050*np.sin(np.pi*t*.9)*max(b, 0)**2, n[2]+z-drop))
    w = seg+1
    for i in range(rows):
        for j in range(seg):
            F.append((i*w+j, (i+1)*w+j, (i+1)*w+j+1, i*w+j+1))
    V = np.array(V)
    F = np.array(F)
    nr = H.normals(V, F)
    if (nr[:, :2]*(V[:, :2]-n[:2])).sum(1).mean() < 0:
        F = F[:, ::-1]
        nr = -nr
    k = len(V)
    V2 = np.concatenate([V, V-nr*.006])
    rim = rim_of(F, k)
    e = np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2)
    key = {}
    for a, b in e:
        key[tuple(sorted((a, b)))] = key.get(tuple(sorted((a, b))), 0)+1
    side = [(b, a, a+k, b+k) for a, b in e if key[tuple(sorted((a, b)))] == 1]
    ob = nx.from_arrays('hood', [tuple(p) for p in V2], [tuple(f) for f in F]+[tuple(f[::-1]+k) for f in F]+side, material)
    o.gear('hood', ob, bone=('chest', 'neck'))


def cans(o, colour='gun_accent'):
    """Headphones resting around the neck."""
    n = o.fit.head['neck']
    P = []
    path = [(.074*np.sin(a), n[1]+.006+.074*np.cos(a), n[2]+.020-.022*np.cos(a)) for a in np.linspace(.75, 2*np.pi-.75, 22)]
    P.append(nx.pipe(path, .0055, 'gun_dark', 8))
    for s in (1, -1):
        at = (s*.052, n[1]+.066, n[2]-.012)
        for r, d, m, y in ((.027, .020, 'gun_dark', 0), (.021, .024, colour, .002), (.026, .010, 'leather_dark', -.012)):
            c = nx.cyl(r, d, 24, m, 'y', (0, y, 0), .003)
            P.append(nx.move(c, at, (18, 0, -s*24)))
    o.gear('cans', nx.join(P, 'cans'), bone=('chest', 'neck'))


def officer(o):
    """Captain Rook, city watch: fitted midnight coat with cream piping, high collar, tall boots."""
    hd = o.fit.head
    c = ((.115, .165, .235), (.86, .80, .68), (.07, .085, .11))
    top(o, c, sleeve=1.90, collar=.044, ease=.011, grow=.035, paint=('double', 'yoke_off', 'cuff', 'rank', 'pocket_off'), fuzz=.45)
    pants(o, ((.80, .755, .66), (.115, .165, .235), (.30, .28, .25)), ankle=.30, ease=.007, paint=('stripe',), grow=.02)

    def tails(p, z0, z1):
        e = np.minimum(p.uv[:, 0]-.01, .99-p.uv[:, 0])*.9
        p.panel(e-.012, 1)
        p.panel((p.uv[:, 1]-.035)*(z0-z1), 1)
    skirt(o, c, 'coat', top_z=hd['spine'][2]+.005, hem_z=.60, flare=.050, gap=.55, paint=tails, folds=.012, waves=7, on=('top', 'trousers'), ease=.016)
    boots(o, .40, calf=.010, paint=leather_boot(o, bands=(.36,)), colours=((.12, .085, .065), (.05, .045, .045), (.86, .80, .68)))
    gloves(o, True, ((.10, .085, .08), (.86, .80, .68), (.115, .165, .235)))
    sf = belt(o, ('top',), 'leather_dark', .040, 'brass', drop=-.055)
    ch = hd['chest'][2]
    o.strap('sash', [(-.095, .02, hd['neck'][2]-.02), (-.075, .11, ch+.12), (0, .14, ch+.02), (.085, .13, ch-.10), (.14, .05, ch-.165)], .030, .0036, 'leather', sf, n=44)
    q, n = sf.lay(np.array([(.078, .16, ch+.105)]))
    star = nx.extrude([(.016*np.sin(a)*(1 if i % 2 else .45), .016*np.cos(a)*(1 if i % 2 else .45)) for i, a in enumerate(np.linspace(0, 2*np.pi, 13)[:-1])], .005, 'brass', .001, axis='y')
    o.gear('badge', nx.move(star, tuple(q[0]+n[0]*.004)), 'chest')
    for s in (1, -1):
        shell(o, f'epaulette_{s}', hd['arm_r']*np.array([s, 1, 1])+np.array([-s*.026, .0, .06]), (.046, .095), sf, 'brass', .004, -.002, up=(-s, 0, .3), corner=5, bone='clav_r' if s > 0 else 'clav_l', normal=(s*.25, 0, 1), n=8)


def tycoon(o):
    """Aurel Vane: long ash coat with a satin lapel over a black roll neck, brass wax seal, leather gloves."""
    hd = o.fit.head
    c = ((.205, .195, .205), (.46, .115, .085), (.085, .08, .085))
    top(o, c, sleeve=1.90, collar=.050, ease=.013, grow=.035, paint=('lapel', 'buttons', 'cuff'), fuzz=.7, loose=.002)
    pants(o, ((.10, .10, .11), (.46, .115, .085), (.07, .07, .08)), ankle=.10, ease=.013, width=.006, paint=('crease',))

    def tails(p, z0, z1):
        e = np.minimum(p.uv[:, 0]-.01, .99-p.uv[:, 0])*.9
        p.panel(e-.020, 1)
    skirt(o, c, 'coat', top_z=hd['spine'][2]+.005, hem_z=.36, flare=.075, gap=.55, paint=tails, folds=.010, waves=7, on=('top', 'trousers'), ease=.018, fuzz=.7)
    boots(o, .16, calf=.002, paint=leather_boot(o, bands=(), toe=True), colours=((.07, .055, .05), (.04, .035, .035), (.46, .115, .085)), thick=.022)
    gloves(o, True, ((.09, .07, .065), (.46, .115, .085), (.10, .10, .11)))
    sf = o.surface('top')
    ch = hd['chest'][2]
    q, n = sf.lay(np.array([(-.085, .16, ch+.115)]))
    seal = nx.lathe([(0, .006), (.012, .0055), (.016, .004), (.0185, .0015), (.018, 0), (0, 0)], 26, 'synd_trim', 'y')
    o.gear('seal', nx.move(nx.join([seal, nx.box((.014, .004, .009), (0, .0065, 0), 'brass', .001)], 'seal'), tuple(q[0]+n[0]*.002)), 'chest')


def keeper(o):
    """Dispatcher Ondra: chunky cardigan, long apron with pockets, soft trousers, headset."""
    hd = o.fit.head
    top(o, ((.47, .235, .205), (.80, .69, .48), (.36, .17, .15)), sleeve=1.55, collar=.022, open_neck=.05, ease=.017, grow=.05, paint=('rib', 'buttons'), fuzz=1., weave='knit', loose=.005, length=.06)
    pants(o, ((.27, .29, .33), (.5, .3, .2), (.2, .2, .2)), ankle=.12, ease=.016, width=.012)

    def apron(p, z0, z1):
        h = z0-z1
        u, v = p.uv[:, 0], (p.uv[:, 1]-.01)*h
        d = np.maximum(np.abs(u-.5)*.55-.13, np.abs(v-h*.66)-.07)
        p.panel(d, 1, raised=.0018)
        p.seam(np.where(d < 0, np.abs(u-.5), 1))
    skirt(o, ((.23, .36, .33), (.27, .41, .38), (.8, .69, .48)), 'apron', top_z=hd['spine'][2]+.02, hem_z=.50, span=3.4, centre=0, gap=.0001, flare=.03, folds=.006, paint=apron, on=('top', 'trousers'), ease=.006)
    sf = o.surface('top', 'apron')
    boots(o, .150, calf=.002, paint=leather_boot(o, bands=()), colours=((.33, .21, .14), (.22, .14, .10), (.8, .7, .5)), thick=.030)
    pouch(o, sf, (.175, .0, hd['hips'][2]+.03), (.05, .03, .11), 'leather', 'leather_dark')


# citizens: eight cuts that mix the parts
def c_jogger(o):
    top(o, ((.28, .52, .58), (.93, .90, .84), (.20, .24, .30)), sleeve=1.86, collar=.032, paint=('zip', 'band', 'rib'), ease=.013)
    pants(o, ((.17, .19, .24), (.28, .52, .58), (.1, .1, .1)), ankle=.14, ease=.006, paint=('stripe',), grow=.02)
    boots(o, .14, paint=sneaker(o), colours=((.90, .88, .84), (.90, .42, .30), (.28, .52, .58)), calf=.002, thick=.030)


def c_suit(o):
    hd = o.fit.head
    c = ((.33, .36, .40), (.27, .295, .33), (.90, .88, .84))
    top(o, c, sleeve=1.90, collar=.020, open_neck=.05, paint=('lapel', 'buttons'), ease=.013, length=.12, grow=.03)
    pants(o, ((.33, .36, .40), (.3, .3, .3), (.2, .2, .2)), ankle=.10, ease=.013, width=.006, paint=('crease',))
    boots(o, .14, paint=leather_boot(o, bands=()), colours=((.24, .145, .09), (.17, .10, .07), (.1, .1, .1)), calf=.002, thick=.022)


def c_dress(o):
    hd = o.fit.head
    c = ((.78, .56, .22), (.93, .89, .80), (.60, .28, .20))
    top(o, c, sleeve=.62, collar=.0, open_neck=.055, paint=('seams',), ease=.008, grow=.02)

    def rows(p, z0, z1):
        p.panel(np.abs((p.uv[:, 1]-.10)*(z0-z1))-.010, 1)
        p.panel(np.abs((p.uv[:, 1]-.16)*(z0-z1))-.004, 2)
    skirt(o, c, 'skirt', top_z=hd['spine'][2]+.004, hem_z=.43, flare=.10, folds=.020, waves=11, paint=rows, on=('top',), ease=.010)
    leggings(o, ((.20, .19, .22), (.2, .2, .2), (.2, .2, .2)))
    boots(o, .19, paint=leather_boot(o), colours=((.40, .22, .14), (.28, .16, .11), (.8, .7, .5)), calf=.004, thick=.030)
    belt(o, ('top', 'skirt'), 'leather', .024, 'brass', drop=-.075)


def leggings(o, c):
    pants(o, c, ankle=.11, ease=.0, grow=.0, paint=())


def c_worker(o):
    hd = o.fit.head
    top(o, ((.86, .84, .78), (.5, .5, .5), (.7, .7, .66)), sleeve=1.30, collar=.018, paint=('buttons', 'cuff_off', 'pocket'), ease=.015, loose=.003, length=.02)
    pants(o, ((.23, .33, .43), (.17, .25, .33), (.2, .2, .2)), ankle=.105, ease=.016, width=.010, paint=('patches', 'cuff'))
    boots(o, .19, paint=leather_boot(o, bands=(.16,)), colours=((.55, .36, .18), (.36, .23, .13), (.8, .7, .5)), calf=.006, thick=.032)
    sf = belt(o, ('top', 'trousers'), 'leather', .030, 'gun_metal')
    ch = hd['chest'][2]
    for s in (1, -1):
        o.strap(f'brace_{s}', [(s*.075, .12, hd['hips'][2]+.07), (s*.080, .14, ch), (s*.085, .10, ch+.13), (s*.080, .02, hd['neck'][2]), (s*.066, -.09, ch+.11), (s*.045, -.12, ch-.02), (s*.040, -.13, hd['hips'][2]+.08)], .024, .0028, 'cloth_dark', sf, n=46 if o.q else 24)


def c_elder(o):
    top(o, ((.41, .47, .37), (.70, .60, .42), (.33, .38, .30)), sleeve=1.88, collar=.030, paint=('rib', 'patch', 'buttons'), ease=.017, weave='knit', fuzz=1., loose=.003, length=.03)
    pants(o, ((.48, .41, .32), (.4, .3, .2), (.3, .3, .2)), ankle=.10, ease=.018, width=.012, paint=('crease',))
    boots(o, .14, paint=leather_boot(o, bands=()), colours=((.30, .19, .13), (.2, .13, .1), (.1, .1, .1)), calf=.002)


def c_punk(o):
    hd = o.fit.head
    top(o, ((.12, .12, .14), (.80, .27, .42), (.20, .20, .23)), sleeve=1.88, collar=.040, paint=('zip', 'stripe', 'side'), ease=.012, weave='leather', fuzz=.08, grow=.05)
    pants(o, ((.46, .20, .27), (.12, .12, .14), (.12, .12, .14)), ankle=.20, ease=.006, paint=('knee',), grow=.02)
    boots(o, .285, paint=leather_boot(o, bands=(.14, .18, .22, .26)), colours=((.09, .085, .09), (.16, .15, .16), (.8, .27, .42)), calf=.012, thick=.036)
    belt(o, ('top', 'trousers'), 'leather_dark', .034, 'gun_metal')


def c_coat(o):
    hd = o.fit.head
    c = ((.62, .44, .30), (.50, .35, .24), (.20, .16, .13))
    top(o, c, sleeve=1.88, collar=.046, paint=('double', 'lapel'), ease=.017, fuzz=.8, grow=.04, loose=.003)
    pants(o, ((.16, .17, .20), (.2, .2, .2), (.2, .2, .2)), ankle=.12, ease=.010)
    skirt(o, c, 'coat', top_z=hd['spine'][2]+.005, hem_z=.50, flare=.05, gap=.35, folds=.008, waves=7, on=('top', 'trousers'), ease=.020, fuzz=.8)
    boots(o, .24, paint=leather_boot(o), colours=((.10, .085, .08), (.07, .06, .06), (.6, .5, .3)), calf=.008)
    belt(o, ('top', 'coat'), 'leather_dark', .030, 'brass', drop=-.070)


def c_street(o):
    top(o, ((.90, .87, .80), (.24, .42, .62), (.24, .42, .62)), sleeve=.80, collar=.010, paint=('band', 'seams'), ease=.017, loose=.006, length=.06, grow=.05)
    pants(o, ((.24, .42, .62), (.18, .32, .48), (.2, .2, .2)), ankle=.40, ease=.020, width=.014, paint=('cargo',))
    boots(o, .15, paint=sneaker(o), colours=((.18, .19, .22), (.90, .87, .80), (.94, .55, .20)), calf=.002, thick=.032)
    sf = o.surface('top')
    hd = o.fit.head
    ch = hd['chest'][2]
    o.strap('sling', [(.09, .02, hd['neck'][2]-.02), (.07, .12, ch+.12), (0, .15, ch+.02), (-.085, .14, ch-.10), (-.15, .04, ch-.17), (-.10, -.10, ch-.08), (0, -.13, ch+.03), (.08, -.09, ch+.13)], .032, .003, 'cloth_dark', sf, closed=True, n=60 if o.q else 32)
    pouch(o, sf, (-.02, -.16, ch-.02), (.19, .060, .13), 'cloth_teal', 'cloth_dark', 'chest', 'bag')


# ---------------------------------------------------------------- Syndicate
SYND = ((.215, .205, .215), (.33, .075, .065), (.125, .12, .13))


def undersuit(o, c, high=.3):
    top(o, c, sleeve=1.90, collar=.046, ease=.007, grow=.03, paint=('side', 'seams', 'band_off'), weave='twill', fuzz=.25)
    pants(o, c, ankle=.22, ease=.010, paint=('knee', 'cargo'), grow=.03, fuzz=.25)
    boots(o, high, calf=.012, paint=leather_boot(o, bands=(.14, .20, .26)), colours=((.10, .095, .10), (.16, .15, .155), c[1]), thick=.034)
    gloves(o, True, ((.10, .095, .10), c[1], (.2, .19, .2)))


def trooper(o, kind='a'):
    """Syndicate troops. a: rifle line, b: breacher with heavy plates, c: marksman with sensor mask and shoulder cloth."""
    hd = o.fit.head
    undersuit(o, SYND)
    on = ('top', 'trousers', 'boots')
    red = ('synd_trim', .12, .0016)
    if kind == 'a':
        pads(o, on, 'synd_plate', red, k=1.10, thick=.011, second='synd_dark')
        helmet(o, 'helmet', 'synd_plate', style='grunt', glow='synd_glow')
    elif kind == 'b':
        pads(o, on, 'synd_plate', ('synd_trim', .12, .0024), k=1.24, thick=.020, second='synd_dark')
        helmet(o, 'helmet', 'synd_plate', style='heavy', glow='synd_glow')
        sf = o.surface(*on)
        ch = hd['chest'][2]
        ring = [(.105*np.sin(a), hd['neck'][1]+.012+.110*np.cos(a), hd['neck'][2]+.018-.030*np.cos(a)) for a in np.linspace(0, 2*np.pi, 29)]
        o.gear('gorget', nx.pipe(ring, .017, 'synd_plate', 10), 'chest')
    else:
        pads(o, on, 'synd_plate', red, parts=('chest', 'back', 'fore', 'knee', 'shin'), second='synd_dark', k=.94)
        helmet(o, 'helmet', 'synd_plate', style='scout', glow='synd_glow')
        skirt(o, SYND[::-1], 'cape', top_z=hd['spine'][2]+.02, hem_z=.62, flare=.05, gap=.0001, span=2.5, centre=np.pi, folds=.010, waves=8, on=('trousers',), ease=.02)
    sf = belt(o, ('top', 'trousers'), 'leather_dark', .046, 'gun_metal')
    for i, (x, y) in enumerate(((.15, .06), (-.15, .06), (.16, -.05), (-.16, -.05))):
        pouch(o, sf, (x, y, hd['hips'][2]+.030), (.050, .030, .070), 'cloth_dark', 'leather_dark', name=f'pouch{i}', metal='gun_metal')
    # power pack
    ch = hd['chest'][2]
    P = [nx.box((.20, .070, .22), (0, -.185, ch+.02), 'synd_plate', .014, seg=3)]
    for s in (1, -1):
        P.append(nx.cyl(.030, .200, 22, 'gun_metal', 'z', (s*.060, -.215, ch+.02), .008))
        P.append(nx.cyl(.0315, .016, 22, 'synd_glow', 'z', (s*.060, -.215, ch+.06), .002))
    o.gear('pack', nx.join(P, 'pack'), 'chest')


def postmaster(o):
    """CINDERMAIL, the suit of Aurel Vane: furnace plates, brass letter slots, wax red seals, tails like singed paper."""
    hd = o.fit.head
    c = ((.13, .12, .125), (.40, .085, .06), (.075, .07, .075))
    undersuit(o, c, .33)
    on = ('top', 'trousers', 'boots')
    pads(o, on, 'mail_plate', ('brass', .12, .0026), k=1.26, thick=.022, second='mail_dark')
    helmet(o, 'helmet', 'mail_plate', style='post', glow='mail_glow')
    ch = hd['chest'][2]
    sf = o.surface(*on)
    # collar like an opened envelope
    for s in (1, -1):
        pts = [(0, 0), (.120, .030), (.170, .125), (.085, .105), (.012, .060)]
        w = nx.extrude([(s*x, z) for x, z in (pts if s > 0 else pts[::-1])], .014, 'mail_plate', .004, axis='y', seg=2)
        nx.move(w, (s*.045, hd['neck'][1]-.040, hd['neck'][2]-.050), (16, 0, s*-8))
        o.gear(f'collar_{s}', w, 'chest')
        e = nx.pipe([(s*(.045+x), hd['neck'][1]-.030+z*.27, hd['neck'][2]-.050+z) for x, z in pts[1:4]], .0045, 'brass', 8)
        o.gear(f'collar_edge_{s}', e, 'chest')
    # letter slot furnace in the chest
    q, n = sf.lay(np.array([(0, .16, ch+.055)]))
    b = q[0]+np.array([0, .040, 0])
    P = [nx.box((.085, .022, .062), tuple(b), 'mail_dark', .006, seg=2), nx.box((.070, .010, .010), tuple(b+np.array([0, .012, .012])), 'mail_glow', .002), nx.box((.070, .010, .010), tuple(b+np.array([0, .012, -.010])), 'mail_glow', .002), nx.box((.092, .012, .006), tuple(b+np.array([0, .012, .029])), 'brass', .002), nx.box((.092, .012, .006), tuple(b+np.array([0, .012, -.029])), 'brass', .002)]
    o.gear('furnace', nx.join(P, 'furnace'), 'chest')
    # pack: boiler with two chimneys and a satchel of burning letters
    P = [nx.cyl(.095, .26, 36, 'mail_plate', 'z', (0, -.235, ch+.02), .020)]
    for h in (-.085, .02, .125):
        P.append(nx.lathe([(.094, -.008), (.101, -.005), (.101, .005), (.094, .008)], 36, 'brass', 'z', (0, -.235, ch+h)))
    for s in (1, -1):
        P.append(nx.pipe([(s*.055, -.235, ch+.13), (s*.085, -.245, ch+.23), (s*.130, -.255, ch+.33), (s*.140, -.258, ch+.41)], .024, 'mail_dark', 16))
        P.append(nx.lathe([(.024, -.012), (.032, -.008), (.034, .014), (.026, .016), (.024, .0)], 24, 'brass', 'z', (s*.140, -.258, ch+.415)))
        P.append(nx.cyl(.022, .006, 20, 'mail_glow', 'z', (s*.140, -.258, ch+.410), .001))
    P.append(nx.box((.10, .012, .026), (0, -.334, ch-.02), 'mail_glow', .004))
    o.gear('boiler', nx.join(P, 'boiler'), 'chest')

    def edge(p, z0, z1):
        h = (p.uv[:, 1]-.01)*(z0-z1)
        burn = S.noise(p.p, 26, 3)*.09+S.noise(p.p, 90, 4)*.03
        p.panel(h-.03-burn, 1)
        p.shade *= .35+.65*S.smooth(.0, .16, h+burn*.3)
    for i, (cen, sp, hem_z) in enumerate(((np.pi, 1.5, .28), (1.75, .8, .42), (-1.75, .8, .42))):
        skirt(o, ((.80, .74, .62), (.40, .085, .06), (.1, .1, .1)), f'tail{i}', top_z=hd['spine'][2]-.01, hem_z=hem_z, span=sp, centre=cen, gap=.0001, flare=.09, folds=.012, waves=6, paint=edge, on=('trousers',), ease=.034)
    belt(o, ('top', 'trousers'), 'leather_dark', .050, 'brass')
    q, n = sf.lay(np.array([(.0, .16, hd['hips'][2]+.035)]))
    seal = nx.lathe([(0, .014), (.024, .013), (.032, .010), (.037, .004), (.036, 0), (0, 0)], 34, 'gun_hot', 'y')
    o.gear('seal', nx.move(seal, tuple(q[0]+np.array([0, .010, 0]))), 'hips')
