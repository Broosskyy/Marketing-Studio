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
        self.calm, _ = C.soft(fit)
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
            a = drape(a, f, hold, self.body(), frames=frames, grow=grow, gravity=gravity)
            if not np.isfinite(a).all():
                raise RuntimeError(f'cloth solver failed for {name}')
            a = relax(a, f, 1)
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
    v, f, uv, w, n = cut(fit, pick, 1)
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
