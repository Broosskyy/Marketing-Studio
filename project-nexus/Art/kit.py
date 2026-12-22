"""Hard-surface kit for weapons and machines. Dimensions are millimetres, side outlines are (y, z) pairs."""
import nx, bpy, bmesh, math, os, tempfile
import numpy as np
from mathutils import Matrix, Vector
S = .001
TMP = tempfile.mkdtemp()

# ---------------------------------------------------------------- 2D outlines
def _offset(p, d):
    """Inset a polygon by d (mitred). p: (n,2) counter-clockwise."""
    a = np.roll(p, 1, 0); b = np.roll(p, -1, 0)
    def nrm(e): e = e/np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); return np.stack([-e[:, 1], e[:, 0]], 1)
    n1, n2 = nrm(p-a), nrm(b-p); k = 1+(n1*n2).sum(1, keepdims=True)
    return p + (n1+n2)/np.maximum(k, .25)*d

def ring(pts, inset=0, seg=4):
    """Fillet corners. pts: (a, b[, radius]). Insets keep the vertex count, so loops can be bridged."""
    p = np.array([q[:2] for q in pts], float); r = np.array([q[2] if len(q) > 2 else 0 for q in pts], float)
    area = (p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]).sum()
    if area < 0: p, r = p[::-1], r[::-1]
    q = _offset(p, inset) if inset else p; out = []; n = len(q)
    for i in range(n):
        if r[i] <= 0: out.append(q[i]); continue
        a, b = q[i-1]-q[i], q[(i+1) % n]-q[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); a, b = a/la, b/lb
        c = np.clip((a*b).sum(), -1, 1); half = math.acos(c)/2
        e1, e2 = p[i]-p[i-1], p[(i+1) % n]-p[i]; convex = e1[0]*e2[1]-e1[1]*e2[0] > 0
        rr = max(r[i]-inset, r[i]*.12) if convex else max(r[i]+inset, .05)
        t = min(rr/max(math.tan(half), 1e-3), la*.485, lb*.485); A, B = q[i]+a*t, q[i]+b*t
        turn = math.pi-2*half; ctr = q[i]+(a+b)/max(np.linalg.norm(a+b), 1e-9)*(t/max(math.cos(half), 1e-3))
        if turn < .05: out += [A+(B-A)*k/seg for k in range(seg+1)]; continue
        va, vb = A-ctr, B-ctr; 
        for k in range(seg+1):
            u = k/seg; out.append(ctr+(va*math.sin((1-u)*turn)+vb*math.sin(u*turn))/math.sin(turn) if abs(math.sin(turn)) > .02 else (1-u)**2*A+2*u*(1-u)*q[i]+u*u*B)
    return np.array(out)

# ---------------------------------------------------------------- finishing
def fin(ob, angle=50, recalc=True):
    if recalc:
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if any(e.is_boundary for e in bm.edges):   # open shell: the outermost face decides which way is out
            f = max(bm.faces, key=lambda f: max(v.co.x for v in f.verts)*1e3+abs(f.normal.x)+f.calc_center_median().x*1e3)
            if f.normal.x < -1e-3: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()
    nx.sharp(ob, angle); w = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60
    return nx.apply(ob)

def loops(L, m, mats=None, caps=(True, True), closed=False, angle=50, name='loft', capm=None):
    """Bridge vertex loops (list of (n,3) arrays, mm). mats: material name per band or None for m."""
    n = len(L[0]); v = np.concatenate(L)*S; f = []; mi = []; names = [m]; R = len(L)
    for i in range(R if closed else R-1):
        q = (mats[i] if mats and i < len(mats) else None) or m
        if q not in names: names.append(q)
        for j in range(n): f.append((i*n+j, i*n+(j+1) % n, ((i+1) % R)*n+(j+1) % n, ((i+1) % R)*n+j)); mi.append(names.index(q))
    if not closed:
        c0, c1 = capm if isinstance(capm, tuple) else (capm, capm)
        for q in (c0, c1):
            if q and q not in names: names.append(q)
        if caps[0]: f.append(tuple(range(n))[::-1]); mi.append(names.index(c0 or m))
        if caps[1]: f.append(tuple(range((R-1)*n, R*n))); mi.append(names.index(c1 or m))
    ob = nx.from_arrays(name, v, f); [ob.data.materials.append(nx.mat(q)) for q in names]; ob.data.polygons.foreach_set('material_index', mi)
    return fin(ob, angle)

def _place(q, x, ax):
    """2D loop + depth to 3D. ax x: (y,z) side profile; z: (x,y) plan; y: (x,z) front."""
    k = np.full(len(q), x); return np.stack({'x': (k, q[:, 0], q[:, 1]), 'z': (q[:, 0], q[:, 1], k), 'y': (q[:, 0], k, q[:, 1])}[ax], 1)

def slab(pts, prof, m, ax='x', at=0, seg=3, angle=50):
    """Symmetric plate around depth 0. prof: [(inset, half depth[, material of the following band])], outermost rim first."""
    if not hasattr(prof, '__len__'): prof = rim(prof)
    L = [_place(ring(pts, p[0], seg), at-p[1], ax) for p in prof[::-1]]+[_place(ring(pts, p[0], seg), at+p[1], ax) for p in prof]
    b = [p[2] if len(p) > 2 else None for p in prof]; mats = b[:-1][::-1]+[None]+b
    return loops(L, m, mats, angle=angle, capm=b[-1])

def crown(w, k=1, g=True):
    """Family signature: stepped ceramic rim with one shadow seam."""
    p = [(0, w-5.5*k), (1*k, w-2.2*k), (3.2*k, w)]
    return p+([(7.5*k, w), (7.8*k, w-.8), (8.9*k, w-.8), (9.2*k, w)] if g else [])

def rim(w, c=1.5, groove=None, gm=None, gw=1.2, gd=.8):
    """Chamfered rim for half depth w, optional seam groove at the given inset."""
    p = [(0, w-c), (c, w)]
    if groove: p += [(groove, w, gm), (groove+.3, w-gd, gm), (groove+.3+gw, w-gd, gm), (groove+.6+gw, w)]
    return p

def plate(pts, x0, x1, m, c=1.5, groove=None, gm=None, side=0, ax='x', seg=3, holes=(), prof=None, gw=1.2, gd=.8, angle=50):
    """Side plate between depth x0 and x1, mirrored to both sides (side 0) or one side only (+1 / -1)."""
    pr = [(0, x0), (0, x1-c), (c, x1)]
    if groove: pr += [(groove, x1, gm), (groove+.3, x1-gd, gm), (groove+.3+gw, x1-gd, gm), (groove+.6+gw, x1)]
    if prof: pr = [(0, x0)]+list(prof)
    ob = loops([_place(ring(pts, p[0], seg), p[1], ax) for p in pr], m, [p[2] if len(p) > 2 else None for p in pr][:-1], angle=angle)
    for h in holes: nx.cut(ob, slab(h, [(0, abs(x1)+40)], m, ax, seg=3)); fin(ob, angle, False)
    if side == 1: return ob
    M = [-1 if a == ax else 1 for a in 'xyz']; o2 = nx.copy(ob, scale=M)
    if side == -1: bpy.data.objects.remove(ob); return o2
    return nx.join([ob, o2])

def hole(ob, *outs, ax='x', d=200, at=0, m=None, angle=50):
    """Punch outlines through an object."""
    for h in outs: nx.cut(ob, slab(h, [(0, d)], m or ob.data.materials[0].name, ax, at=at, seg=3))
    return fin(ob, angle, False)

def sup(hx, hz, n=2.6, seg=20, cx=0, cz=0):
    a = np.arange(seg)*2*math.pi/seg+math.pi/seg; c, s = np.cos(a), np.sin(a)
    return np.stack([cx+hx*np.sign(c)*abs(c)**(2/n), cz+hz*np.sign(s)*abs(s)**(2/n)], 1)

def loft(secs, m, seg=20, ax='y', angle=50, caps=(True, True)):
    """secs: (pos, hx, hz, centre z (or y)[, exponent][, material of following band][, centre x])."""
    L, M = [], []
    for s in secs:
        n = s[4] if len(s) > 4 and s[4] else 2.6; L.append(_place(sup(s[1], s[2], n, seg, s[6] if len(s) > 6 else 0, s[3]), s[0], ax)); M.append(s[5] if len(s) > 5 else None)
    return loops(L, m, M, caps, angle=angle, capm=(M[0], M[-1] or (M[-2] if len(M) > 1 else None)))

def ribs(y0, n, step, w, r, g, base):
    """Section list helper: n raised deco ribs of width w. base(y) -> (hx, hz, cz, exp)."""
    o = []
    for i in range(n):
        y = y0+i*step; b = base(y)
        for dy, e in ((0, 0), (.6, r), (w-.6, r), (w, 0)): o.append((y+dy, b[0]+e, b[1]+e, b[2], b[3], g if dy < w else None))
    return o

def lathe(prof, m, at=(0, 0, 0), ax='y', seg=20, mats=None, angle=40):
    """prof: [(radius, height)] in mm."""
    L = [_place(np.stack([np.cos(t)*r, np.sin(t)*r], 1), h, {'y': 'y', 'x': 'x', 'z': 'z'}[ax]) for r, h in ((max(r, .01), h) for r, h in prof) for t in [np.arange(seg)*2*math.pi/seg]]
    ob = loops(L, m, mats, (prof[0][0] < .02 or False, prof[-1][0] < .02 or False), angle=angle); return nx.move(ob, [a*S for a in at])

def tube(r, R, y0, y1, m, at=(0, 0, 0), ax='y', seg=20, c=.8, inner=None):
    """Chamfered collar. With `inner` it is a real pipe whose bore uses that material, otherwise only the outside skin."""
    p = [(r, y0), (R-c, y0), (R, y0+c), (R, y1-c), (R-c, y1), (r+c, y1)]+([(r, y1-c), (r, y0)] if inner else [(r, y1-c)])
    return lathe(p, m, at, ax, seg, [None]*5+[inner or m]*2)

def rod(r, y0, y1, m, at=(0, 0, 0), ax='y', seg=16, c=.8):
    return lathe([(.0, y0), (r-c, y0), (r, y0+c), (r, y1-c), (r-c, y1), (0, y1)], m, at, ax, seg)

def torus(R, r, m, at=(0, 0, 0), ax='y', seg=24, n=8, sq=1):
    a = np.arange(n)*2*math.pi/n+math.pi/n; L = [_place(np.stack([np.cos(t)*(R+r*math.cos(b)), np.sin(t)*(R+r*math.cos(b))], 1), r*sq*math.sin(b), ax) for b in a for t in [np.arange(seg)*2*math.pi/seg]]
    ob = loops(L, m, closed=True, angle=60); return nx.move(ob, [q*S for q in at])

def screw(at, r=3, m='gun_metal', side=0, h=1.2, ax='x', seg=6):
    """Socket-head screw on the plate surface at |x|; mirrored unless side is set."""
    p = [(r, -.6), (r*.86, h), (r*.5, h), (r*.44, h*.15), (0, h*.15)]; o = []
    for s in ((1, -1) if not side else (side,)):
        q = lathe([(a, b) for a, b in p], m, (0, 0, 0), ax, seg, angle=35)
        if s < 0: q = nx.move(q, scale=[-1 if a == ax else 1 for a in 'xyz'])
        c = list(at); i = 'xyz'.index(ax); c[i] = s*abs(c[i]); o.append(nx.move(q, [v*S for v in c]))
    return nx.join(o)

def frame(path, w, t, m, closed=False, up=(1, 0, 0), c=.8, seg=3, x=0, scale=None):
    """Sweep a chamfered bar (w along up, t in plane) along a filleted (y, z) path."""
    q = ring(path, 0, seg) if closed else openpath(path, seg)
    a, b = t/2, w/2; pr = [(-a+c, -b), (a-c, -b), (a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c)]
    ob = nx.sweep([(x*S, y*S, z*S) for y, z in q], [(i*S, j*S) for i, j in pr], m, closed, up=up, scale=scale); return fin(ob, 50)

def openpath(p, seg=4):
    """Fillet an open 2D/3D polyline with (.., radius) as last value."""
    P = [np.array(q[:-1], float) for q in p]; r = [q[-1] for q in p]; o = [P[0]]
    for i in range(1, len(P)-1):
        a, b = P[i-1]-P[i], P[i+1]-P[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); t = min(r[i], la*.49, lb*.49)
        if t <= 0: o.append(P[i]); continue
        A, B = P[i]+a/la*t, P[i]+b/lb*t; o += [(1-u)**2*A+2*u*(1-u)*P[i]+u*u*B for u in np.linspace(0, 1, seg+1)]
    return o+[P[-1]]

def hose(p, r, m, n=8, seg=5):
    return nx.pipe([q*S for q in openpath(p, seg)], r*S, m, n)

def rail(y0, y1, z, m='gun_dark', w=10, pitch=10, h=5, ax='x'):
    """Accessory rail with bevelled teeth on top of height z."""
    o = [(y0, z-3), (y0, z+h*.4)]; y = y0+2
    while y+pitch*.6 < y1-1: o += [(y, z+h*.45), (y+.8, z+h), (y+pitch*.55, z+h), (y+pitch*.55+.8, z+h*.45)]; y += pitch
    o += [(y1, z+h*.4), (y1, z-3)]
    return slab(o, [(0, w-1.6), (0.01, w)], m, ax)

def grip(m='gun_grip', top=(6, 48), bot=(-24, -62), hx=13.5, hy=22, base='brass', back='gun_body', fingers=3):
    """Raked pistol grip with finger swells, back strap and base cap."""
    L = []; N = 10; top, bot = np.array(top, float), np.array(bot, float)
    for i in range(N):
        u = i/(N-1); c = top+(bot-top)*u; sw = math.cos(u*fingers*2*math.pi)*1.6*(1-abs(2*u-1)**4); bulge = 1+.10*math.sin(math.pi*u)
        q = sup(hx*bulge, 1, 2.5, 16); y = q[:, 1]*hy*(1-.10*u); y = np.where(y > 0, y+sw, y)+c[0]-3*math.sin(math.pi*u)
        L.append(np.stack([q[:, 0], y, np.full(16, c[1])+(-y+c[0])*.25*(-1)], 1))
    o = [loops(L, m)]
    d = (bot-top)/np.linalg.norm(bot-top); sl = -d[0]/d[1]
    if back:
        L = []
        for i in range(8):
            u = .04+i/7*.80; c = top+(bot-top)*u; b = c[0]-hy*(1-.10*u)-3*math.sin(math.pi*u); hw = 7.5*math.sin(math.pi*(.12+.76*i/7))**.5
            z = c[1]+(b-c[0])*.25; L.append(np.array([(hw, b+6, z+1), (hw*.8, b-.2, z), (hw*.3, b-2.0, z), (-hw*.3, b-2.0, z), (-hw*.8, b-.2, z), (-hw, b+6, z+1)]))
        o.append(loops(L, back))
    if base:
        c = bot; b = slab([(-hy*.95, -5, 4), (hy*.95, -5, 4), (hy*.98, 5, 2), (-hy*.98, 5, 2)], rim(hx+1.2, 2), base); b = nx.move(b, (0, (c[0]+.5)*S, (c[1]-1)*S), (14, 0, 0)); o.append(b)
    u = .5; c = top+(bot-top)*u
    o.append(screw((hx*1.08, c[0], c[1]), 4.2, 'brass'))
    return nx.join(o)

def trigger(y=50, z=44, m='gun_accent', l=24):
    return slab([(y-5, z+4), (y+5, z+4), (y+4, z-6, 6), (y+7, z-l, 2), (y+3, z-l-1, 1.5), (y-3, z-8, 8)], rim(3.4, 1), m)

def porthole(at, r, side=0, glow='gun_glow', trim='brass', x=20, cage=True):
    """Signature glowing cell window: brass bezel, recessed glass-like glow disc with a dark cage. Returns (trim, glow)."""
    y, z = at; T, G = [], []
    for s in ((1, -1) if not side else (side,)):
        b = lathe([(r+4.2, -3), (r+4.2, 1.2), (r+3, 2.4), (r+.8, 2.4), (r, 1.4), (r, -4)], trim, ax='x', seg=20)
        g = lathe([(r+.3, -.2), (r*.8, .5), (r*.45, .9), (0, 1)], glow, ax='x', seg=16); c = []
        if cage:
            for a in (0, 60, 120): c.append(nx.move(nx.box((1.6*S, 2*r*S, 1.6*S), (1.6*S, 0, 0), 'gun_dark'), rot=(a, 0, 0)))
            c.append(lathe([(r*.3, .5), (r*.3, 2.4), (r*.2, 3.2), (0, 3.2)], trim, ax='x', seg=8))
        q = [nx.join([b]+c), g]
        for o in q: nx.move(o, (s*x*S, y*S, z*S), scale=(s, 1, 1))
        T.append(q[0]); G.append(q[1])
    return nx.join(T), nx.join(G)

def louvres(y0, z0, n, step, l, h, x, m='gun_dark', lean=30, th=2):
    """Slanted fins on both side faces."""
    o = [nx.box((th*2*S, l*S, h*S), (0, (y0+i*step)*S, z0*S), m, .5*S, 1, (0, 0, 0)) for i in range(n)]
    for i, q in enumerate(o):
        c = Matrix.Translation((0, (y0+i*step)*S, z0*S)); q.data.transform(c @ nx.euler((-lean, 0, 0)) @ c.inverted()); q.data.transform(Matrix.Translation((x*S, 0, 0)))
    a = nx.join(o); return nx.join([a, nx.copy(a, scale=(-1, 1, 1))])

def line(ob): return nx.mask(ob, 1)

def shift(ob, dy=0, dz=0, dx=0, rot=(0, 0, 0), about=(0, 0, 0), scale=(1, 1, 1)):
    c = Matrix.Translation([a*S for a in about]); ob.data.transform(c @ nx.euler(rot) @ Matrix.Diagonal((*scale, 1)) @ c.inverted()); 
    if np.prod(scale) < 0: ob.data.flip_normals()
    ob.data.transform(Matrix.Translation((dx*S, dy*S, dz*S))); return ob

# ---------------------------------------------------------------- node builder and contact sheets
class Build:
    """Collect parts per node, then join, export and preview. Pivots and sockets in mm (scale=1 for metres)."""
    def __init__(self, name, folder, unit=S): self.name, self.folder, self.u = name, folder, unit; self.p = {}; self.info = {}; self.order = []
    def node(self, n, pivot=(0, 0, 0), parent=None, rot=(0, 0, 0)): self.info[n] = (pivot, (parent or self.order_root(n)) if n != self.order_root(n) else None, rot); self.order.append(n) if n not in self.order else 0; self.p.setdefault(n, []); return self
    def order_root(self, n): return self.order[0] if self.order else n
    def add(self, n, *obs):
        if n not in self.info: self.node(n)
        for o in obs: self.p[n] += list(o) if isinstance(o, (tuple, list)) else [o]
        return self
    def sock(self, n, at, parent=None, rot=(0, 0, 0)): return self.node(n, at, parent or self.order[0], rot)
    def done(self, ao=.12, rays=32, scale=1):
        m = nx.Model(self.name); self.ob = {}; self.scale = scale; self.u *= scale
        if scale != 1: [q.data.transform(Matrix.Scale(scale, 4)) for o in self.p.values() for q in o]
        for n in self.order:
            pv, par, rot = self.info[n]; ob = nx.join(self.p[n], n) if self.p[n] else None
            if ob: ob.name = n; self.ob[n] = ob
            m.add(ob, n, par, [a*self.u for a in pv], rot)
        self.m = m; m.export(self.folder, rays, ao); print('   ', {n: len(nx._tris(o)['mat']) for n, o in self.ob.items()}); return self

def backdrop(v, k, col):
    """Camera-only backdrop card so that pale shells read clearly."""
    q = {**k, **v}; y, p = math.radians(q.get('yaw', 35)), math.radians(q.get('pitch', 15)); d = Vector((math.sin(y)*math.cos(p), math.cos(y)*math.cos(p), math.sin(p))); T = Vector(q.get('target', (0, 0, 0)))
    ob = nx.from_arrays('_bg', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)]); L = q.get('dist', 4)*6
    ob.data.transform(Matrix.Translation(T-d*L*.6) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(L*3, 4)); ob['uv'] = 'keep'
    for a in ('diffuse', 'glossy', 'transmission', 'shadow', 'volume_scatter'): setattr(ob, 'visible_'+a, False)
    m = bpy.data.materials.new('_bg'); nx_nodes = nx._nodes
    def nodes(mm):
        nx_nodes(mm)
        if os.environ.get('NXBF') and not mm.name.startswith(('_', 'glass_clear', 'hologram')):   # debug: back faces in pure green
            nt = mm.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); mx = nt.nodes.new('ShaderNodeMixShader'); g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 1, 0, 1); e.inputs[1].default_value = 5
            nt.links.new(g.outputs['Backfacing'], mx.inputs[0]); nt.links.new(nt.nodes['Principled BSDF'].outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
        if mm.name.startswith('_bg'):
            b = mm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = 1
    if nx_nodes.__name__ != 'nodes': nx._nodes = nodes
    ob.data.materials.append(m); return ob

def sheet(name, views, hide=(), cols=1, samples=16, pre='weapon_', bg=(.045, .06, .075), **k):
    """Render several views and tile them into Docs/previews/<pre><name>.png."""
    from PIL import Image
    ims = []
    for i, v in enumerate(views):
        f = os.path.join(TMP, f'{name}_{i}.png'); q = backdrop(v, k, bg) if bg and not k.get('ground', True) else None
        nx.preview(name, path=f, samples=samples, hide=('col_', *hide), **{**k, **v}); ims.append(Image.open(f).convert('RGB'))
        if q: bpy.data.objects.remove(q)
    rows = [ims[i:i+cols] for i in range(0, len(ims), cols)]; W = max(sum(i.width for i in r) for r in rows); H = sum(max(i.height for i in r) for r in rows)
    out = Image.new('RGB', (W, H)); y = 0
    for r in rows:
        x = 0
        for i in r: out.paste(i, (x, y)); x += i.width
        y += max(i.height for i in r)
    out.thumbnail((900, 1000)); f = os.path.join(nx.PREVIEW, pre+name+'.png'); os.makedirs(nx.PREVIEW, exist_ok=True); out.save(f); return f

def horn(path, r, m, sq=.6, seg=10, up=(1, 0, 0), taper=lambda u: 1-u, n=12, tip=.06, smooth=True):
    """Tapered curved spike. path: 3D control points (Catmull-Rom), r: base radius, sq: thickness ratio along `up`."""
    P = curve(path, n); s = [max(tip, taper(i/(len(P)-1))) for i in range(len(P))]
    return fin(nx.sweep([p*S for p in P], [(a*S, b*S) for a, b in sup(r, r*sq, 2.4, seg)], m, up=up, scale=s), 60)

def curve(P, n=12):
    P = [np.array(p, float) for p in P]; Q = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o = []; k = len(P)-1
    for t in np.linspace(0, k, n):
        i = min(int(t), k-1); u = t-i; a, b, c, d = Q[i:i+4]
        o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return o

def patch(fn, us, vs, m, thick=None, angle=60):
    """Grid surface fn(u, v) -> (x, y, z) mm, optionally solidified."""
    v = [np.array(fn(u, w))*S for u in us for w in vs]; k = len(vs); f = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(len(us)-1) for j in range(k-1)]
    ob = nx.from_arrays('patch', v, f, m)
    if thick: q = ob.modifiers.new('s', 'SOLIDIFY'); q.thickness = thick*S; q.offset = 0; nx.apply(ob)
    return fin(ob, angle)

def blade(path, fw, sect, m, n=24, angle=40, t0=0, t1=1):
    """Loft along a planar (y, z) curve. fw(u) -> width; sect(u) -> [(x, s)] with s in widths along the left normal (towards the edge)."""
    P = np.array(curve([(0, *p) for p in path], 400))[:, 1:]; k = np.linspace(t0*399, t1*399, n).round().astype(int); L = []
    for i in k:
        a, b = P[max(i-1, 0)], P[min(i+1, 399)]; t = (b-a)/max(np.linalg.norm(b-a), 1e-9); nn = np.array([-t[1], t[0]]); u = i/399; w = fw(u)
        L.append(np.array([(x, *(P[i]+nn*w*q)) for x, q in sect(u)]))
    return loops(L, m, angle=angle)
