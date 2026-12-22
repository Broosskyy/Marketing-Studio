"""Heads of the V2 characters: refined surface, painted skin, eyes, lashes, teeth and hair as Blender objects."""
import os
import numpy as np
import scipy.sparse as sp
import bpy
import nx
import human as H
import skin as S
import hair as HR


def subdivide(faces, uv, count):
    """One Catmull-Clark step as a matrix. Returns (matrix new x old, faces, uv)."""
    F = np.asarray(faces)
    used = np.unique(F)
    slot = {int(a): i for i, a in enumerate(used)}
    nf = len(F)
    e = np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2)
    es = np.sort(e, 1)
    E, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True)
    inv = inv.reshape(nf, 4)
    ne, nv = len(E), len(used)
    P = sp.csr_matrix((np.full(nf*4, .25), (np.repeat(np.arange(nf), 4), F.ravel())), (nf, count))
    fe = sp.csr_matrix((np.ones(nf*4), (inv.ravel(), np.repeat(np.arange(nf), 4))), (ne, nf))
    ends = sp.csr_matrix((np.ones(ne*2), (np.repeat(np.arange(ne), 2), E.ravel())), (ne, count))
    inner = cnt == 2
    D = sp.diags(np.where(inner, .25, .5))@ends+sp.diags(np.where(inner, .25, 0))@fe@P
    # vertices
    vf = sp.csr_matrix((np.ones(nf*4), ([slot[int(a)] for a in F.ravel()], np.repeat(np.arange(nf), 4))), (nv, nf))
    ve = sp.csr_matrix((np.ones(ne*2), ([slot[int(a)] for a in E.ravel()], np.repeat(np.arange(ne), 2))), (nv, ne))
    n = np.asarray(vf.sum(1)).ravel()
    border = np.asarray((ve@sp.diags((~inner).astype(float))).sum(1)).ravel() > 0
    I = sp.csr_matrix((np.ones(nv), (np.arange(nv), used)), (nv, count))
    mid = sp.diags(np.full(ne, .5))@ends
    smooth = sp.diags(1/n**2)@vf@P+sp.diags(2/n**2)@ve@mid+sp.diags((n-3)/n)@I
    be = ve@sp.diags((~inner).astype(float))
    rim = sp.diags(np.full(nv, .5))@I+sp.diags(.25*np.ones(nv))@be@mid
    A = sp.diags((~border).astype(float))@smooth+sp.diags(border.astype(float))@rim
    M = sp.vstack([A, D, P]).tocsr()
    vi = np.vectorize(slot.get)(F)
    ei, fi = inv+nv, np.arange(nf)+nv+ne
    out, ou = [], []
    um = uv.mean(1)
    for k in range(4):
        p = (k+3) % 4
        out.append(np.stack([vi[:, k], ei[:, k], fi, ei[:, p]], 1))
        ou.append(np.stack([uv[:, k], (uv[:, k]+uv[:, (k+1) % 4])/2, um, (uv[:, k]+uv[:, p])/2], 1))
    return M, np.concatenate(out), np.concatenate(ou)


def mesh(name, v, f, uv, material):
    """Blender object from arrays with per-corner uv."""
    me = bpy.data.meshes.new(name)
    polys = [tuple(dict.fromkeys(int(i) for i in q)) for q in f]
    me.from_pydata([tuple(map(float, p)) for p in v], [], polys)
    layer = me.uv_layers.new(name='UVMap')
    if uv is not None:
        flat = np.concatenate([u[:len(q)] for u, q in zip(uv, polys)]).astype(np.float32)
        layer.data.foreach_set('uv', flat.ravel())
    me.polygons.foreach_set('use_smooth', [True]*len(polys))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if material is not None:
        me.materials.append(material)
    me.update()
    return ob


def img(path, color=True):
    i = bpy.data.images.load(path, check_existing=False)
    i.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    return i


def material(name, base=None, color=(1, 1, 1), normal=None, rough=.5, sss=0., metal=0., alpha=None, coat=0., tint=None, sheen=0.):
    """Preview material for Blender. The game uses its own shaders with the same textures."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Base Color'].default_value = (*[c**2.2 for c in color], 1)
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .03
    b.inputs['Sheen Weight'].default_value = sheen
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (.0052, .0019, .0010)
        b.inputs['Subsurface Scale'].default_value = 1
    if base:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = img(base)
        src = t.outputs[0]
        if tint is not None:
            mx = nt.nodes.new('ShaderNodeMix')
            mx.data_type = 'RGBA'
            mx.blend_type = 'MULTIPLY'
            mx.inputs[0].default_value = 1
            nt.links.new(src, mx.inputs[6])
            mx.inputs[7].default_value = (*[c**2.2 for c in tint], 1)
            src = mx.outputs[2]
        nt.links.new(src, b.inputs['Base Color'])
        if alpha:
            nt.links.new(t.outputs[1], b.inputs['Alpha'])
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = img(normal, False)
        n = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(t.outputs[0], n.inputs[1])
        nt.links.new(n.outputs[0], b.inputs['Normal'])
    return m


class Person:
    """Everything above the collar plus hands. Parts are (name, vertices, faces, uv, weights, material key)."""

    def __init__(self, traits, look, tex, refine=1, size=2048):
        self.look = look
        v = H.shape(**traits)
        self.fit = fit = H.Fit(v)
        self.tex = tex
        self.parts = []
        body = H.faces('body')
        z = fit.v[H.F[body]][:, :, 2]
        cut = fit.head['neck'][2]-.01
        # the head patch of the uv layout, wherever it is on the body
        is_head, inner, ears = H.patch(body, fit)
        self.head_faces = body[is_head | inner | ears]
        self.neck_z = cut
        self.skin_faces = body[~(is_head | inner | ears)]
        fh = self.head_faces
        uv = S.head_uv(H.UV[H.FT[fh]])
        uv[..., 0] *= .90                                             # the strip on the right holds the ears and the mouth cavity
        k = np.isin(fh, body[inner])
        uv[k] = (H.UV[H.FT[fh[k]]]-np.array([.755, .0]))*np.array([.35, .35])+np.array([.908, .02])
        k = np.isin(fh, body[ears])
        q = H.UV[H.FT[fh[k]]]
        uv[k] = (q-np.array([.0, .53]))*np.array([.56, .56])+np.array([.908, .90])
        self.head_uv = uv
        self._bake(size)
        self.head_part(refine)
        self.body_part()
        self.eyes()
        self.lashes()
        self.mouth()
        self.hair_part()

    def _bake(self, size):
        look, tex, fit = self.look, self.tex, self.fit
        c = S.Canvas(fit.v, self.head_faces, self.head_uv, size)
        col, h, r, th = S.head_skin(c, fit.v, look)
        # short stubble on the scalp so that no skin shows between the cards
        hd = HR.Head(fit)
        m = S.smooth(-.004, .010, hd.scalp(c.p, front=.060, temple=.032))*(c.p[:, 2] > fit.head['head'][2]-.02)*(((c.p-hd.mid)*c.n).sum(1) > .02)
        grain = S.noise(c.p, 800, 40)
        m = np.clip(m*1.5-grain*.6*(1-m), 0, 1)*look.get('scalp', .85)
        col = S.mix(col, np.array(look.get('hair_root', look['hair']), np.float32)*.55, m)
        ear = c.mask('ears')
        col = np.clip(col, 0, 1)
        S.save(tex+'_head_A.jpg', c.image(col))
        S.save(tex+'_head_N.jpg', S.normal_map(c, h), 94, 1024)
        self.rough = r
        S.save(tex+'_head_M.png', np.concatenate([c.image(np.stack([np.zeros(len(r)), np.ones(len(r)), 1-th], -1)), c.image(1-r)[..., None]], -1), size=512)
        S.save(tex+'_eye_A.jpg', S.eye_texture(512, look.get('iris', (.30, .42, .36)), seed=look.get('seed', 1)))

    def add(self, name, v, f, uv, w, mat):
        self.parts.append(dict(name=name, v=v, f=f, uv=uv, w=w, mat=mat, morphs={}))
        return self.parts[-1]

    def head_part(self, refine):
        fit = self.fit
        f, uv = H.F[self.head_faces], self.head_uv
        if refine:
            M, f2, uv2 = subdivide(f, uv, len(fit.v))
        else:
            used, inv = np.unique(f, return_inverse=True)
            M = sp.csr_matrix((np.ones(len(used)), (np.arange(len(used)), used)), (len(used), len(fit.v)))
            f2, uv2 = inv.reshape(f.shape), uv
        self.M = M
        part = self.add('head', M@fit.v, f2, uv2, M@fit.w, 'head')
        for name, parts in EXPRESSIONS.items():
            d = sum(fit.face(n)*k for n, k in parts.items())
            part['morphs'][name] = M@d
        return part

    def body_part(self):
        """Neck, arms and hands. Clothes hide the rest, so that is left out."""
        fit = self.fit
        f = self.skin_faces
        c = fit.v[H.F[f]].mean(1)
        hands = (np.abs(c[:, 0]) > self.look.get('arms', .40))
        low = self.look.get('neckline', .02)
        neck = (c[:, 2] > fit.head['neck'][2]-low) & (np.abs(c[:, 0]) < .075+low*1.0)
        k = f[hands | neck]
        uv = H.UV[H.FT[k]]
        can = S.Canvas(fit.v, k, uv, 1024)
        col, h, r, th = S.body_skin(can, fit.v, self.look)
        S.save(self.tex+'_body_A.jpg', can.image(col))
        S.save(self.tex+'_body_N.jpg', S.normal_map(can, h), 92, 512)
        S.save(self.tex+'_body_M.png', np.concatenate([can.image(np.stack([np.zeros(len(r)), np.ones(len(r)), 1-th], -1)), can.image(1-r)[..., None]], -1), size=256)
        used, inv = np.unique(H.F[k], return_inverse=True)
        pos = fit.v[used].copy()                                       # skin under the collar steps back behind the cloth
        nrm = H.normals(fit.v, H.F[H.faces('body')])[used]
        pos -= nrm*(.030*S.smooth(fit.head['neck'][2]-max(.035, low-.05), fit.head['neck'][2]-max(.035, low-.05)-.026, pos[:, 2])*(np.abs(pos[:, 0]) < .2))[:, None]
        pos -= nrm*(.022*S.smooth(.088, .108, np.abs(pos[:, 0]))*(np.abs(pos[:, 0]) < .2))[:, None]     # and on top of the shoulders
        self.add('body', pos, inv.reshape(-1, 4), uv, fit.w[used], 'body')

    def eyes(self):
        """Eyeballs with a cornea bulge, one texture for both, looking along +Y."""
        fit = self.fit
        n = fit.names.index('head')
        for s, g in (('r', 'helper-r-eye'), ('l', 'helper-l-eye')):
            p = fit.v[np.unique(H.F[H.faces(g)])]
            c = (p.min(0)+p.max(0))/2
            r = (p.max(0)-p.min(0))[[0, 2]].mean()/2
            rings, seg = 18, 28
            v, f, uv = [], [], []
            for i in range(rings+1):
                a = np.pi*.62*(i/rings)**1.0
                for j in range(seg):
                    t = 2*np.pi*j/seg
                    rr = r*np.sin(a)
                    y = r*np.cos(a)
                    q = np.sin(a)
                    y += r*.060*S.smooth(.42, .0, q)*(a < 1.5)
                    v.append(c+np.array([rr*np.cos(t), y, rr*np.sin(t)]))
            for i in range(rings):
                for j in range(seg):
                    a, b = i*seg+j, i*seg+(j+1) % seg
                    f.append((a, b, b+seg, a+seg))
            v = np.array(v)
            f = np.array(f)[:, ::-1]
            q = v[f]-c
            flat = np.stack([q[..., 0], q[..., 2]], -1)/r
            rad = np.linalg.norm(flat, axis=-1)
            back = q[..., 1] < 0
            flat = np.where(back[..., None], flat/np.maximum(rad, 1e-6)[..., None]*(2-rad)[..., None]*.98, flat)
            uv = np.clip(flat*.495+.5, 0, 1)
            w = np.zeros((len(v), len(fit.names)))
            w[:, n] = 1
            part = self.add('eye_'+s, v, f, uv, w, 'eye')
            part['pivot'] = c
            part['radius'] = r

    def lashes(self):
        """Single hairs along the lid edges, taken from the lash strips of the base mesh."""
        fit = self.fit
        n = fit.names.index('head')
        rng = np.random.default_rng(9)
        V, Fc, src, k = [], [], [], 0
        length = self.look.get('lash', 1.)
        for side in 'rl':
            for g, scale in ((1, 1.), (2, .55)):
                fs = H.F[H.faces(f'helper-{side}-eyelashes-{g}')]
                ids = np.unique(fs)
                p = fit.v[ids]
                eye = fit.v[H.JOINTS_ALL[f'joint-{side}-eye']].mean(0)
                d = np.linalg.norm(p-eye, axis=1)
                order = np.argsort(p[:, 0])
                x = p[order, 0]
                near = d < np.quantile(d, .42)
                far = d > np.quantile(d, .62)
                pn, pf = p[near], p[far]
                pn, pf = pn[np.argsort(pn[:, 0])], pf[np.argsort(pf[:, 0])]
                cnt = 64 if g == 1 else 26
                for t in np.linspace(.03, .97, cnt):
                    def at(q, t):
                        s = np.linspace(0, 1, len(q))
                        return np.array([np.interp(t, s, q[:, a]) for a in range(3)])
                    a = at(pn, t)
                    out = abs(t-.5)*2
                    b = at(pf, np.clip(t+rng.normal(0, .02), 0, 1))
                    dr = b-a
                    ln = np.linalg.norm(dr)
                    L = min(ln*1.15, .0125)*scale*length*rng.uniform(.75, 1.05)
                    dr /= max(ln, 1e-6)
                    up = np.array([0, 0, 1. if g == 1 else -1.])
                    side_v = np.cross(dr, up)
                    side_v /= max(np.linalg.norm(side_v), 1e-6)
                    wd = .00046
                    pts = [a, a+dr*L*.5+up*L*.10, a+dr*L*.9+up*L*.42]
                    base = len(V)
                    for q, ww in zip(pts, (1, .8, .06)):
                        V += [q-side_v*wd*ww, q+side_v*wd*ww]
                    Fc += [(base, base+1, base+3, base+2), (base+2, base+3, base+5, base+4)]
        V = np.array(V)
        w = np.zeros((len(V), len(fit.names)))
        w[:, n] = 1
        part = self.add('lashes', V, np.array(Fc), None, w, 'lash')
        self._follow(part)

    def _follow(self, part):
        """Let a loose part move with the nearest skin in every expression."""
        from scipy.spatial import cKDTree
        head = self.parts[0]
        _, i = cKDTree(head['v']).query(part['v'], k=3)
        for name, d in head['morphs'].items():
            m = d[i].mean(1)
            if np.abs(m).max() > 1e-5:
                part['morphs'][name] = m

    def mouth(self):
        fit = self.fit
        for name, groups, mat in (('teeth', ('helper-upper-teeth', 'helper-lower-teeth'), 'teeth'), ('tongue', ('helper-tongue',), 'tongue')):
            f = H.F[H.faces(*groups)]
            used, inv = np.unique(f, return_inverse=True)
            part = self.add(name, fit.v[used], inv.reshape(f.shape), None, np.eye(len(fit.names))[np.full(len(used), fit.names.index('head'))], mat)
            for e, parts in EXPRESSIONS.items():
                d = sum(fit.face(n)*k for n, k in parts.items())[used]
                if np.abs(d).max() > 1e-5:
                    part['morphs'][e] = d

    def hair_part(self):
        r = HR.build(self.fit, self.look.get('style', 'bob'), self.look.get('seed', 1), self.look.get('hair_density', 1.))
        if r is None:
            return
        v, f, uv = r
        w = np.zeros((len(v), len(self.fit.names)))
        w[:, self.fit.names.index('head')] = 1
        low = S.smooth(self.fit.head['neck'][2]+.03, self.fit.head['neck'][2]-.06, v[:, 2])*.7
        w[:, self.fit.names.index('head')] = 1-low
        w[:, self.fit.names.index('chest')] = low
        self.add('hair', v, f, uv, w, 'hair')

    def preview_materials(self):
        t = self.tex
        lk = self.look
        strands = os.path.join(os.path.dirname(t), 'hair_strands_A.png')
        if not os.path.exists(strands):
            c, a = HR.texture()
            S.save(strands, np.stack([c, c, c, a], -1))
        tint = np.array(lk['hair'])
        return dict(head=material('p_head', t+'_head_A.jpg', normal=t+'_head_N.jpg', rough=.47, sss=.55), body=material('p_body', t+'_body_A.jpg', normal=t+'_body_N.jpg', rough=.5, sss=.4), eye=material('p_eye', t+'_eye_A.jpg', rough=.12, coat=1.), lash=material('p_lash', color=(.05, .035, .03), rough=.6),
                    teeth=material('p_teeth', color=(.86, .82, .76), rough=.25), tongue=material('p_tongue', color=(.62, .28, .27), rough=.4), hair=material('p_hair', strands, alpha=True, rough=.52, tint=tint))

    def objects(self):
        m = self.preview_materials()
        return [mesh(p['name'], p['v'], p['f'], p['uv'], m[p['mat']]) for p in self.parts]


# Expressions of the game made of face units
def both(n, k=1.):
    return {n+'Left': k, n+'Right': k}


EXPRESSIONS = {
    'blink': both('eyeBlink'),
    'wide': {**both('eyeWide'), **both('browOuterUp', .5)},
    'squint': {**both('eyeSquint'), **both('cheekSquint', .7)},
    'brow_up': {'browInnerUp': .9, **both('browOuterUp', .8)},
    'brow_down': both('browDown'),
    'brow_sad': {'browInnerUp': 1.},
    'smile': {**both('mouthSmile'), **both('cheekSquint', .4), **both('mouthDimple', .3)},
    'smirk': {'mouthSmileRight': .9, 'cheekSquintRight': .4, 'mouthDimpleRight': .4},
    'frown': {**both('mouthFrown'), 'mouthShrugLower': .4},
    'sneer': {**both('noseSneer'), **both('mouthUpperUp', .6)},
    'open': {'jawOpen': .8},
    'ah': {'jawOpen': .45, **both('mouthLowerDown', .3)},
    'ee': {'jawOpen': .12, **both('mouthStretch', .6), **both('mouthUpperUp', .25), **both('mouthLowerDown', .3)},
    'oh': {'jawOpen': .32, 'mouthFunnel': .75},
    'oo': {'jawOpen': .10, 'mouthPucker': .85},
    'mm': {**both('mouthPress', .8), 'mouthRollLower': .3, 'mouthRollUpper': .3},
}


def studio(path, target, dist, yaw=25, pitch=3, lens=85, size=(700, 900), samples=24, backdrop=(.10, .115, .13), key=1., exposure=0.):
    """Portrait light for checks: key, fill, rim and a dark backdrop."""
    from mathutils import Vector
    import math
    sc = bpy.context.scene
    tmp = []
    T = Vector(target)

    def pos(y, p, d):
        y, p = math.radians(y), math.radians(p)
        return T+Vector((math.sin(y)*math.cos(p), math.cos(y)*math.cos(p), math.sin(p)))*d
    cam = bpy.data.cameras.new('_cam')
    cam.lens = lens
    co = bpy.data.objects.new('_cam', cam)
    sc.collection.objects.link(co)
    co.location = pos(yaw, pitch, dist)
    co.rotation_euler = (T-co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    tmp.append(co)
    k = dist/1.4
    for y, p, e, s, c in ((yaw+48, 34, 30, .7, (1, .93, .84)), (yaw-55, 8, 7, 1.6, (.80, .90, 1)), (yaw+165, 38, 46, .5, (1, .90, .78)), (yaw-150, 25, 26, .5, (.75, .88, 1))):
        l = bpy.data.lights.new('_l', 'AREA')
        l.energy = e*key*k*k
        l.size = s*k
        l.color = c
        o = bpy.data.objects.new('_l', l)
        sc.collection.objects.link(o)
        o.visible_camera = False
        o.location = pos(y, p, 1.7*k)
        o.rotation_euler = (o.location-T).to_track_quat('Z', 'Y').to_euler()
        tmp.append(o)
    w = bpy.data.worlds.new('_w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*backdrop, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .8
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 24
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = exposure
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in tmp:
        bpy.data.objects.remove(o)
