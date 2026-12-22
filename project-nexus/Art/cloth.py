"""Clothes: cut from the body surface, draped with Blender's cloth solver, finished with hems and painted panels."""
import numpy as np
import os
import bpy
import human as H
import skin as S
from figure import subdivide, mesh


PREVIEW = os.environ.get('NEXUS_TMP', '/tmp/nexus-people')          # coloured pictures of the cloth for previews only
os.makedirs(PREVIEW, exist_ok=True)

def cut(fit, choose, refine=1):
    """Faces of the body for which choose(centres) is true, refined. Returns (vertices, faces, uv, weights, normals)."""
    body = H.faces('body')
    h, i, e = H.patch(body, fit)
    body = body[~(h | i | e)]
    c = fit.v[H.F[body]].mean(1)
    f = body[choose(c)]
    uv = H.UV[H.FT[f]]
    q = H.F[f]
    n = H.normals(fit.v, H.F[H.faces('body')])
    if refine:
        M, q, uv = subdivide(q, uv, len(fit.v))
        return M@fit.v, q, uv, M@fit.w, M@n
    used, inv = np.unique(q, return_inverse=True)
    return fit.v[used], inv.reshape(q.shape), uv, fit.w[used], n[used]


def relax(v, f, steps=10, keep=None, k=.5):
    """Laplacian smoothing, border vertices only slide along the border."""
    import scipy.sparse as sp
    e = np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2)
    es, cnt = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    n = len(v)

    def mat(es):
        a = sp.coo_matrix((np.ones(len(es)*2), (np.r_[es[:, 0], es[:, 1]], np.r_[es[:, 1], es[:, 0]])), (n, n)).tocsr()
        d = np.asarray(a.sum(1)).ravel()
        return sp.diags(1/np.maximum(d, 1))@a, d
    A, _ = mat(es)
    Bm, bd = mat(es[cnt == 1])
    rim = bd > 0
    for _ in range(30):                                   # straighten the cut edges first
        w = Bm@v
        v = np.where((rim & (bd == 2))[:, None], v*.5+w*.5, v)
    for _ in range(steps):
        w = np.where(rim[:, None], Bm@v, A@v)
        d = (w-v)*k
        if keep is not None:
            d *= (1-keep)[:, None]
        v = v+d
    return v


def rim_of(f, n):
    e = np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2)
    es, cnt = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    r = np.zeros(n, bool)
    r[es[cnt == 1].ravel()] = True
    return r


def soft(fit, steps=160):
    """Body with a calm chest: what a jacket sees instead of every detail of the skin."""
    f = H.F[H.faces('body')]
    z, y, x = fit.v[:, 2], fit.v[:, 1], np.abs(fit.v[:, 0])
    c = fit.head['chest'][2]
    k = S.smooth(c-.10, c-.03, z)*S.smooth(c+.215, c+.15, z)*S.smooth(-.02, .03, y)*S.smooth(.19, .15, x)
    v = relax(fit.v, f, steps, 1-k)
    # the finest mesh of the front: cloth would buckle there and stand out as a point
    e = np.linalg.norm(fit.v[f]-fit.v[np.roll(f, -1, 1)], axis=2)
    size = np.full(len(v), 1.)
    np.minimum.at(size, f.ravel(), e.ravel())
    size[(x < .03) | (x > .17) | (y < .05) | (np.abs(z-c) > .2)] = 1.
    poles = [int(np.argmin(np.where(fit.v[:, 0]*s > 0, size, 1.))) for s in (1, -1)]
    for i in poles:
        v = level(v, v[i])
    return v, v[poles]


def level(v, at, r0=.040, r1=.075):
    """Replace the surface around a point of the chest by a smooth sheet through its surroundings."""
    from scipy.interpolate import RBFInterpolator
    d = np.hypot(v[:, 0]-at[0], v[:, 2]-at[2])
    front = (v[:, 1] > at[1]-.055) & (v[:, 1] < at[1]+.05)
    ring = np.flatnonzero(front & (d > r0) & (d < r1))
    inner = np.flatnonzero(front & (d <= r0+.012))
    if len(ring) < 12 or not len(inner):
        return v
    ring = ring[::max(1, len(ring)//260)]
    y = RBFInterpolator(v[ring][:, [0, 2]], v[ring, 1], kernel='thin_plate_spline', smoothing=1e-5)(v[inner][:, [0, 2]])
    k = S.smooth(r0+.012, r0-.010, d[inner])
    v = v.copy()
    v[inner, 1] += (y-v[inner, 1])*k
    return v


def body_object(fit, name='_body', inflate=.0, v=None):
    f = H.F[H.faces('body')]
    src = fit.v if v is None else v
    n = H.normals(src, f)
    used, inv = np.unique(f, return_inverse=True)
    return mesh(name, (src+n*inflate)[used], inv.reshape(f.shape), None, None)


def drape(v, f, pin, body, frames=28, grow=.05, stiff=8., gravity=.6, thick=.003, bend=.5, seed=1):
    """Run the solver. pin 0..1 per vertex, grow = how much larger the cloth wants to be."""
    sc = bpy.context.scene
    ob = mesh('_cloth', v, f, None, None)
    g = ob.vertex_groups.new(name='pin')
    for i, w in enumerate(pin):
        if w > .01:
            g.add([i], float(w), 'REPLACE')
    m = ob.modifiers.new('cloth', 'CLOTH')
    c = m.settings
    c.quality = 6
    c.mass = .25
    c.tension_stiffness = c.compression_stiffness = stiff
    c.shear_stiffness = stiff*.4
    c.bending_stiffness = bend
    c.tension_damping = c.compression_damping = 8
    c.air_damping = 2
    c.vertex_group_mass = 'pin'
    c.pin_stiffness = 1
    c.shrink_min = -grow
    c.effector_weights.gravity = gravity
    m.collision_settings.use_collision = True
    m.collision_settings.distance_min = thick
    m.collision_settings.collision_quality = 3
    m.collision_settings.use_self_collision = False
    if not body.modifiers.get('hit'):
        body.modifiers.new('hit', 'COLLISION')
        body.collision.thickness_outer = .002
        body.collision.cloth_friction = 12
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for i in range(1, frames+1):
        sc.frame_set(i)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    out = np.zeros(len(me.vertices)*3)
    me.vertices.foreach_get('co', out)
    bpy.data.objects.remove(ob)
    return out.reshape(-1, 3)


def outside(v, fit, least, w=None):
    """Push cloth out of the body where it still cuts in."""
    from scipy.spatial import cKDTree
    f = H.F[H.faces('body')]
    n = H.normals(fit.v, f)
    used = np.unique(f)
    p = fit.v[used]
    c = fit.v[f].mean(1)
    P, N = np.concatenate([p, c]), np.concatenate([n[used], n[f].mean(1)])
    d, i = cKDTree(P).query(v, k=4)
    q = ((v[:, None]-P[i])*N[i]).sum(-1).mean(1)
    push = np.maximum(least-q, 0)*(d[:, 0] < .06)
    return v+N[i[:, 0]]*push[:, None]


def hem(v, f, uv, w, depth=.012, thick=.0035):
    """Fold the open edges inwards so that cloth has visible thickness."""
    n = H.normals(v, f)
    e = np.stack([f, np.roll(f, -1, 1)], -1)
    flat = e.reshape(-1, 2)
    key = np.sort(flat, 1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    open_ = (cnt[inv.ravel()] == 1).reshape(len(f), 4)
    rows, cols = np.nonzero(open_)
    ids = np.unique(e[rows, cols])
    slot = {int(a): k for k, a in enumerate(ids)}
    # direction into the cloth: average of the faces at the border
    c = v[f].mean(1)
    into = np.zeros_like(v)
    cntv = np.zeros(len(v))
    for r, k in zip(rows, cols):
        for a in e[r, k]:
            into[a] += c[r]-v[a]
            cntv[a] += 1
    into = into[ids]/np.maximum(cntv[ids], 1)[:, None]
    into -= n[ids]*(into*n[ids]).sum(1, keepdims=True)
    into /= np.maximum(np.linalg.norm(into, axis=1, keepdims=True), 1e-9)
    a = v[ids]-n[ids]*thick+into*.0006
    b = v[ids]-n[ids]*thick*1.2+into*depth
    base = len(v)
    F, U = [], []
    for r, k in zip(rows, cols):
        i, j = (int(q) for q in e[r, k])
        u0, u1 = uv[r, k], uv[r, (k+1) % 4]
        for o0, o1 in ((None, 0), (0, 1)):
            p0 = (i, j) if o0 is None else (base+slot[i], base+slot[j])
            p1 = (base+slot[i]+o1*len(ids), base+slot[j]+o1*len(ids))
            F.append((p0[1], p0[0], p1[0], p1[1]))
            U.append((u1, u0, u0, u1))
    return np.concatenate([v, a, b]), np.concatenate([f, F]), np.concatenate([uv, U]), np.concatenate([w, w[ids], w[ids]])


def fit_uv(uv, pad=.01):
    a, b = uv.reshape(-1, 2).min(0), uv.reshape(-1, 2).max(0)
    return (uv-a)/(b-a).max()*(1-2*pad)+pad


class Paint:
    """Texel positions of a garment for painting panels, seams and wear. Colours are masks: R, G, B pick the three cloth colours."""

    def __init__(self, v, f, uv, size=1024):
        self.size = size
        idx, bary, _ = S.raster(uv, f, size)
        self.on = idx >= 0
        t, b = idx[self.on], bary[self.on]
        T = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])[t]
        self.p = (v[T]*b[..., None]).sum(1)
        n = H.normals(v, f)
        self.n = (n[T]*b[..., None]).sum(1)
        TT = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])[t]
        self.uv = (TT*b[..., None]).sum(1)
        from scipy import ndimage as ndi
        self.fill = ndi.distance_transform_edt(~self.on, return_distances=False, return_indices=True)
        self.zone = np.zeros((len(self.p), 3), np.float32)
        self.zone[:, 0] = 1
        self.height = np.zeros(len(self.p), np.float32)
        self.shade = np.ones(len(self.p), np.float32)
        self.rough = np.full(len(self.p), .82, np.float32)
        self.metal = np.zeros(len(self.p), np.float32)
        self.fuzz = np.full(len(self.p), .5, np.float32)
        self.scale = np.linalg.norm(self.p.max(0)-self.p.min(0))/size

    image = S.Canvas.image

    def panel(self, d, colour, edge=.0011, rough=None, raised=.0009):
        """Fill where the signed distance d is negative, with a seam and stitches along its border."""
        k = S.smooth(.0006, -.0006, d)
        z = np.zeros(3)
        z[colour] = 1
        self.zone = self.zone*(1-k[:, None])+z*k[:, None]
        self.height += k*raised
        self.seam(d, edge)
        if rough is not None:
            self.rough = self.rough*(1-k)+rough*k

    def seam(self, d, width=.0011, stitch=True):
        g = np.exp(-(d/width)**2)
        self.height -= g*.0014
        self.shade *= 1-.45*g
        if stitch:
            for o in (.0042, -.0042):
                run = (self.p@np.array([.62, .55, .56]))
                k = np.exp(-((d-o)/.00055)**2)*(np.sin(run*1500) > -.35)
                self.height += k*.0005
                self.shade *= 1-.10*k

    def weave(self, kind='twill', depth=.00016, tile=520):
        u, v = self.uv[:, 0]*tile*self.size/1024, self.uv[:, 1]*tile*self.size/1024
        if kind == 'twill':
            h = np.sin((u+v)*2*np.pi*.5)*.6+np.sin((u-v)*2*np.pi*.25)*.25
        elif kind == 'knit':
            h = np.abs(np.sin(u*np.pi*.5))*1.3+.35*np.sin(v*2*np.pi*.45+np.abs(np.sin(u*np.pi*.5))*3)
        elif kind == 'leather':
            h = (S.fbm(self.p, 700, 3, 3)-.5)*5
        else:
            h = np.sin(u*2*np.pi*.5)*np.sin(v*2*np.pi*.5)
        self.height += h*depth
        self.shade *= 1+.05*np.clip(h, -1, 1)

    def wear(self, amount=.3, seed=0):
        d = S.fbm(self.p, 14, 50+seed, 5)
        self.shade *= 1-.22*amount*np.clip(d-.45, 0, 1)*2.5
        self.shade *= 1+.10*amount*(S.fbm(self.p, 120, 60+seed, 2)-.5)
        self.rough += .06*(d-.5)

    def save(self, path, strength=1.):
        S.save(path+'_R.png', self.image(self.zone), size=512)
        S.save(path+'_N.jpg', S.normal_map(self, self.height, strength), 94)
        S.save(path+'_M.png', np.concatenate([self.image(np.stack([self.metal, np.clip(self.shade, 0, 1), self.fuzz], -1)), self.image(np.clip(1-self.rough, 0, 1))[..., None]], -1), size=512)

    def flat(self, path, colours):
        """Coloured picture for previews and distant levels of detail."""
        c = (self.zone@np.array(colours, np.float32))*np.clip(self.shade, 0, 1.6)[:, None]
        S.save(os.path.join(PREVIEW, os.path.basename(path))+'_C.jpg', self.image(np.clip(c, 0, 1)))
