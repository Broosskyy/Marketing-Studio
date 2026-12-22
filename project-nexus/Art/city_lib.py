"""Shared mesh builder for the Meridian city kit. A polygon soup with a transform stack, three detail levels from the same code, and automatic metre UVs."""
import math, os, random, sys
import numpy as np
import nx, bpy
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box as sbox
from shapely.ops import unary_union
from contextlib import contextmanager
PI = math.pi
def rad(a): return a*PI/180
def rect(w, d, x=0, y=0): return [(x-w/2, y-d/2), (x+w/2, y-d/2), (x+w/2, y+d/2), (x-w/2, y+d/2)]       # edges: 0 back(-y) 1 right 2 FRONT(+y) 3 left
def ngon(r, n, x=0, y=0, a0=0): return [(x+r*math.cos(a0+2*PI*i/n), y+r*math.sin(a0+2*PI*i/n)) for i in range(n)]
def chrect(w, d, c, x=0, y=0): a, b = w/2, d/2; return [(x+p, y+q) for p, q in ((-a+c, -b), (a-c, -b), (a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c))]
def rrect(w, d, r, n=5, x=0, y=0):
    o = []
    for cx, cy, a in ((w/2-r, -d/2+r, -90), (w/2-r, d/2-r, 0), (-w/2+r, d/2-r, 90), (-w/2+r, -d/2+r, 180)): o += [(x+cx+r*math.cos(rad(a+90*i/n)), y+cy+r*math.sin(rad(a+90*i/n))) for i in range(n+1)]
    return o
def offset(P, d, closed=True):
    """Mitred offset of a CCW polygon, positive is outward."""
    P = np.asarray(P, float); n = len(P); o = []
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]
        if not closed and i == 0: a = 2*b-c
        if not closed and i == n-1: c = 2*b-a
        t1 = (b-a)/max(np.hypot(*(b-a)), 1e-9); t2 = (c-b)/max(np.hypot(*(c-b)), 1e-9); n1 = np.array([t1[1], -t1[0]]); n2 = np.array([t2[1], -t2[0]]); k = n1+n2; o.append(b+k*(d/max(.25, 1+n1@n2)))
    return [tuple(p) for p in o]

# ---- trim sheet (see city_mats.py): small parts of a model share one material
TRIM = ['limestone', 'limestone_dark', 'concrete', 'concrete_dark', 'paving', 'paving_dark', 'wood', 'wood_light', 'leather', 'terracotta', 'fabric_awning', 'fabric_cream', 'fabric_teal', 'ceramic_white', 'ceramic_teal', 'patina', 'copper', 'brass', 'steel', 'steel_dark', 'iron_black', 'glass']
NX_TRIM = os.environ.get('NX_TRIM', '')       # older states of the trim sheet, needed to rebuild shipped models exactly: 'off' none, 'v1' without the rule for wide floors, 'v0' also without the one for tiled roofs
TRIM_ON = NX_TRIM != 'off'
def trim_keep(mb, most=2):
    """Plain materials that stay separate: the ones with the largest big faces. Everything else moves to the trim sheet."""
    V = np.concatenate(mb.P) if mb.P else np.zeros((0, 3)); a = {}; tot = 0; big = {}
    for f, m in zip(mb.F, mb.M):
        n = mb.mats[m]
        if n not in TRIM: continue
        p = V[list(f)]; ar = np.linalg.norm(sum(np.cross(p[i]-p[0], p[i+1]-p[0]) for i in range(1, len(p)-1)))/2; tot += ar
        if ar > 1.2: a[n] = a.get(n, 0)+ar
        if ar > 40: big[n] = big.get(n, 0)+ar      # a floor this wide would be stretched along its band
    k = [n for n, v in sorted(a.items(), key=lambda q: -q[1]) if v > max(40, .16*tot) or n == 'terracotta' and v > 60][:most]
    if NX_TRIM == 'v0': return set([n for n in k if n != 'terracotta' or a[n] > max(40, .16*tot)])
    if NX_TRIM == 'v1': return set(k)
    return set(k) | set(sorted(big, key=big.get)[-3:])
def trim_uv(p, n, band):
    """Fit a face into its band: the long side runs along the sheet, one texture scale in both directions."""
    ax = int((np.abs(n)+[1e-6, 2e-6, 0]).argmax()); q = p[:, [1, 2]] if ax == 0 else p[:, [0, 2]] if ax == 1 else p[:, [0, 1]]; e = np.ptp(q, axis=0)
    if e[1] > e[0]*1.02: q = q[:, ::-1]*[1, -1]
    h = 4/len(TRIM); lo = q[:, 1].min(); H = max(np.ptp(q[:, 1]), 1e-6); s = min(1, h*.86/H); off = (h-H*s)/2; k = min(1, max(s, .22)); return [(u*k, 4-h*(band+1)+off+(v-lo)*s) for u, v in q]

FOL = {'leaf', 'leaf_dark', 'leaf_gold', 'blossom', 'grassblade'}
class MB:
    def __init__(s, lod=0, seed=1): s.lod = lod; s.P = []; s.n = 0; s.F = []; s.M = []; s.U = []; s.mats = []; s.T = np.eye(4); s.r = random.Random(seed); s.c = None; s.sock = []; s.C = []; s.cen = None; s.far = False; s.keep = None; s.few = False
    # ---- transforms
    @contextmanager
    def at(s, p=(0, 0, 0), yaw=0, sc=1, M=None):
        o, oc = s.T, s.c.T if s.c else None; A = np.eye(4); a = rad(yaw); A[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]; A[:3, :3] *= sc; A[:3, 3] = p if len(p) == 3 else (*p, 0)
        if M is not None: A = np.asarray(M, float)
        s.T = o@A
        if s.c: s.c.T = oc@A
        try: yield s
        finally:
            s.T = o
            if s.c: s.c.T = oc
    def edge(s, p, q, z=0):
        """Wall frame: x runs along the edge (to the right seen from outside), -y is outward, z is up."""
        L = math.hypot(q[0]-p[0], q[1]-p[1]); t = ((q[0]-p[0])/L, (q[1]-p[1])/L); return s.at(M=[[t[0], -t[1], 0, p[0]], [t[1], t[0], 0, p[1]], [0, 0, 1, z], [0, 0, 0, 1]])
    def world(s, p): return tuple(s.T[:3, :3]@np.asarray(p, float)+s.T[:3, 3])
    # ---- raw
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def raw(s, V, F, mat, uv=None):
        V = np.asarray(V, float).reshape(-1, 3)
        if s.far and (np.ptp(V, axis=0).max() < 5 or (np.sort(np.ptp(V, axis=0))[1] < .7 and mat not in ('limestone', 'ceramic_white'))): return   # distant model: drop the small parts
        s.P.append(V@s.T[:3, :3].T+s.T[:3, 3]); k = s.mi(mat); b = s.n; s.n += len(V)
        ce = s.cen if mat in FOL else None
        for j, f in enumerate(F): s.F.append(tuple(b+int(i) for i in f)); s.M.append(k); s.C.append(ce); s.U.append(None if uv is None else [tuple(uv[i]) for i in f] if len(uv) == len(V) else uv[j])
    def poly(s, V, mat, uv=None): s.raw(V, [range(len(V))], mat, uv)
    def q(s, x0, x1, z0, z1, y, mat, uv=None): s.raw([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], mat, None if uv is None else [(uv[0], uv[2]), (uv[1], uv[2]), (uv[1], uv[3]), (uv[0], uv[3])])
    def box(s, x0, x1, y0, y1, z0, z1, mat, ch=0, skip='', col=False):
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0
        if col and s.c: s.c.box(x0, x1, y0, y1, z0, z1, 'c')
        if ch and s.lod == 0:
            c = min(ch, (x1-x0)*.45, (y1-y0)*.45, (z1-z0)*.45); V = []; I = {}
            for ix, x in enumerate((x0, x1)):
                for iy, y in enumerate((y0, y1)):
                    for iz, z in enumerate((z0, z1)):
                        sx, sy, sz = (c if i == 0 else -c for i in (ix, iy, iz)); I[ix, iy, iz] = len(V); V += [(x, y+sy, z+sz), (x+sx, y, z+sz), (x+sx, y+sy, z)]
            X = lambda a, b, c_: I[a, b, c_]; Y = lambda a, b, c_: I[a, b, c_]+1; Z = lambda a, b, c_: I[a, b, c_]+2; F = {}
            F['l'] = (X(0, 0, 0), X(0, 0, 1), X(0, 1, 1), X(0, 1, 0)); F['r'] = (X(1, 0, 0), X(1, 1, 0), X(1, 1, 1), X(1, 0, 1)); F['f'] = (Y(0, 0, 0), Y(1, 0, 0), Y(1, 0, 1), Y(0, 0, 1)); F['k'] = (Y(0, 1, 0), Y(0, 1, 1), Y(1, 1, 1), Y(1, 1, 0)); F['b'] = (Z(0, 0, 0), Z(0, 1, 0), Z(1, 1, 0), Z(1, 0, 0)); F['t'] = (Z(0, 0, 1), Z(1, 0, 1), Z(1, 1, 1), Z(0, 1, 1))
            fs = [f for k, f in F.items() if k not in skip]; cx = np.array([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]); E = []
            for a in (0, 1):
                for b in (0, 1):
                    E += [((a, b), (X(a, b, 0), Y(a, b, 0), Y(a, b, 1), X(a, b, 1)), ('b' if 0 else ''))]
                    E += [((a, b), (X(a, 0, b), Z(a, 0, b), Z(a, 1, b), X(a, 1, b)), 'b' if b == 0 else 't'), ((a, b), (Y(0, a, b), Z(0, a, b), Z(1, a, b), Y(1, a, b)), 'b' if b == 0 else 't')]
            for _, f, k in E:
                if not k or k not in skip: fs.append(f)
            for a in (0, 1):
                for b in (0, 1):
                    for d in (0, 1):
                        if ('b' if d == 0 else 't') not in skip: fs.append((X(a, b, d), Y(a, b, d), Z(a, b, d)))
            A = np.array(V); out = []
            for f in fs:
                p = A[list(f)]; n = np.cross(p[1]-p[0], p[2]-p[0]); out.append(f if n@(p.mean(0)-cx) > 0 else f[::-1])
            return s.raw(V, out, mat)
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F = dict(b=(3, 2, 1, 0), t=(4, 5, 6, 7), f=(0, 1, 5, 4), r=(1, 2, 6, 5), k=(2, 3, 7, 6), l=(3, 0, 4, 7)); s.raw(V, [f for k, f in F.items() if k not in skip], mat)
    def cbox(s, x, y, z, w, d, h, mat, ch=0, **k): s.box(x-w/2, x+w/2, y-d/2, y+d/2, z, z+h, mat, ch, **k)
    def prism(s, P, z0, z1, mat, top=True, bot=False, topmat=None, col=False, sides=True, P1=None):
        n = len(P); P1 = P1 or P
        if col and s.c: s.c.prism(P, z0, z1, 'c', bot=True)
        if sides: s.raw([(*p, z0) for p in P]+[(*p, z1) for p in P1], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], mat)
        if top: s.poly([(*p, z1) for p in P1], topmat or mat)
        if bot: s.poly([(*p, z0) for p in P[::-1]], mat)
    def band(s, P, prof, mat, closed=True):
        """Mitred sweep of (outward, z) profile around a CCW polygon or along an open polyline."""
        if s.far and len(prof) > 3: prof = [prof[0], max(prof, key=lambda q: q[0]), prof[-1]]
        n = len(P); rows = [offset(P, o, closed) for o, z in prof]; V = [(*p, z) for (o, z), R in zip(prof, rows) for p in R]; m = n if closed else n-1
        s.raw(V, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(m)], mat)
    def lathe(s, prof, n, mat, x=0, y=0, a0=0, arc=360, uv=None):
        if s.far: n = min(n, 8); prof = prof if len(prof) < 5 else prof[::2]+([prof[-1]] if len(prof) % 2 == 0 else [])
        full = arc >= 360; k = n if full else n+1; V = [(x+r*math.cos(rad(a0+arc*i/n)), y+r*math.sin(rad(a0+arc*i/n)), z) for r, z in prof for i in range(k)]
        F = []
        for j in range(len(prof)-1):
            for i in range(n):
                b = (i+1) % k; f = [j*k+i, j*k+b, (j+1)*k+b, (j+1)*k+i]
                if prof[j][0] < 1e-6: f = [f[0], f[2], f[3]]
                elif prof[j+1][0] < 1e-6: f = [f[0], f[1], f[2]]
                F.append(f)
        s.raw(V, F, mat)
    def cyl(s, x, y, z0, z1, r, mat, n=12, r1=None, top=True, bot=False, col=False):
        r1 = r if r1 is None else r1
        if col and s.c: s.c.prism(ngon(r, min(n, 8), x, y, PI/8), z0, z1, 'c')
        n = n if s.lod == 0 else max(5, n//2); s.lathe(([(0, z0)] if bot else [])+[(r, z0), (r1, z1)]+([(0, z1)] if top else []), n, mat, x, y)
    def tube(s, path, r, mat, n=6, closed=False, up=(0, 0, 1), radii=None, cap=True):
        P = np.asarray(path, float); m = len(P); up = np.asarray(up, float); V = []; n = n if s.lod == 0 else max(3, n//2+1)
        for i in range(m):
            a = P[i-1] if (closed or i) else P[0]; b = P[(i+1) % m] if (closed or i < m-1) else P[-1]; t = b-a; t = t/max(np.linalg.norm(t), 1e-9); sd = np.cross(t, up); l = np.linalg.norm(sd); sd = sd/l if l > 1e-4 else np.array([1., 0, 0]); u = np.cross(sd, t); R = r if radii is None else radii[i]
            for k in range(n): c = 2*PI*(k+.5)/n; V.append(P[i]+R*(math.cos(c)*sd+math.sin(c)*u))
        F = [(i*n+k, ((i+1) % m)*n+k, ((i+1) % m)*n+(k+1) % n, i*n+(k+1) % n) for i in range(m if closed else m-1) for k in range(n)]
        F = [f[::-1] for f in F]
        if cap and not closed: F += [tuple(range(n)), tuple(range((m-1)*n, m*n))[::-1]]
        s.raw(V, F, mat)
    def sheet(s, G, mat, uv=None, flip=False):
        """Grid of points G[i][j]; normal is di x dj."""
        a, b = len(G), len(G[0]); V = [p for r in G for p in r]; F = [(i*b+j, (i+1)*b+j, (i+1)*b+j+1, i*b+j+1) for i in range(a-1) for j in range(b-1)]; s.raw(V, [f[::-1] for f in F] if flip else F, mat, None if uv is None else [p for r in uv for p in r])
    def arcs(s, cx, cz, r0, r1, a0, a1, n, y0, y1, mat, front=True, inner=True, outer=True, back=False):
        """Arch ring in the xz plane (facade frame), y0 outer face, y1 inner."""
        A = [rad(a0+(a1-a0)*i/n) for i in range(n+1)]; g = lambda r, y: [(cx+r*math.cos(a), y, cz+r*math.sin(a)) for a in A]
        I0, O0, I1, O1 = g(r0, y0), g(r1, y0), g(r0, y1), g(r1, y1); f = a1 > a0
        if front: s.sheet([I0, O0], mat, flip=f)
        if back: s.sheet([I1, O1], mat, flip=not f)
        if inner: s.sheet([I0, I1], mat, flip=not f)
        if outer: s.sheet([O0, O1], mat, flip=f)
    def flat(s, g, z, mat, uv=None):
        """Triangulated shapely area, facing up."""
        if g.is_empty: return
        for p in (g.geoms if hasattr(g, 'geoms') else [g]):
            if p.geom_type != 'Polygon' or p.area < 1e-3: continue
            p = shapely.set_precision(p, .001)
            for w in (p.geoms if hasattr(p, 'geoms') else [p]):
                if w.geom_type != 'Polygon' or w.is_empty: continue
                T = shapely.constrained_delaunay_triangles(w); V = []; F = []
                for t in T.geoms:
                    c = list(t.exterior.coords)[:3]
                    if (c[1][0]-c[0][0])*(c[2][1]-c[0][1])-(c[1][1]-c[0][1])*(c[2][0]-c[0][0]) < 0: c = c[::-1]
                    F.append((len(V), len(V)+1, len(V)+2)); V += [(x[0], x[1], z(x[0], x[1]) if callable(z) else z) for x in c]
                if V: s.raw(V, F, mat)
    def merge(s, o):
        if not o.F: return
        P = np.concatenate(o.P); s.P.append(P@s.T[:3, :3].T+s.T[:3, 3]); mp = [s.mi(m) for m in o.mats]; b = s.n; s.n += len(P); s.F += [tuple(b+i for i in f) for f in o.F]; s.M += [mp[k] for k in o.M]; s.U += o.U; s.C += [None if c is None else s.world(c) for c in o.C]
    def ob(s, ob, mat=None):
        """Take over a Blender object made with the nx helpers."""
        me = ob.data; V = [tuple(v.co) for v in me.vertices]; nm = [m.name for m in me.materials] or [mat]
        for k, name in enumerate(nm):
            F = [tuple(p.vertices) for p in me.polygons if p.material_index == k]
            if F: s.raw(V, F, mat or name)
        bpy.data.objects.remove(ob)
    # ---- output
    def tris(s): return sum(len(f)-2 for f in s.F)
    def build(s, name, smooth=35):
        V = np.concatenate(s.P) if s.P else np.zeros((0, 3)); K = np.round(V, 4); U, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F, M, T, CC = [], [], [], []; mats = list(s.mats); band = {}
        if s.keep is not None and TRIM_ON:   # sheet materials collapse into one slot, plants and lights into one or two
            cnt = {}; [cnt.__setitem__(mats[m], cnt.get(mats[m], 0)+1) for m in s.M]; al = {'dirt': 'leather'} if 'leather' in TRIM else {}
            if s.few:
                for grp, most in ((('leaf', 'leaf_dark', 'leaf_gold', 'blossom'), 1), (('sign_coral', 'sign_teal', 'sign_white'), 1), (('lamp_warm', 'sign_amber'), 1)):
                    have = sorted((g for g in grp if g in cnt), key=lambda g: -cnt[g]); al.update({g: have[0] for g in have[most:]})
            for i, n in enumerate(mats):
                if n in al: mats[i] = al[n]
            pos = {}; same = [pos.setdefault(n, i) for i, n in enumerate(mats)]; s.M = [same[m] for m in s.M]
            go = [i for i, n in enumerate(mats) if n in TRIM and n not in s.keep]
            if len(go) > 1: mats.append('trim'); band = {i: TRIM.index(mats[i]) for i in go}
        for f, m, u, ce in zip(s.F, s.M, s.U, s.C):
            g = inv[list(f)]; keep = [i for i in range(len(g)) if g[i] != g[i-1]]
            if len(set(g[keep].tolist())) < 3: continue
            p = V[list(f)]
            if len(keep) != len(g): p = p[keep]
            if len(p) < 5 and np.abs(sum(np.cross(p[i]-p[0], p[i+1]-p[0]) for i in range(1, len(p)-1))).max() < 1e-6: continue   # no area, no normal
            if m in band:
                n = sum((np.cross(p[i]-p[0], p[i+1]-p[0]) for i in range(1, len(p)-1)), np.zeros(3)); F.append(g[keep].tolist()); M.append(len(mats)-1); T += trim_uv(p, n, band[m]); CC.append(ce); continue
            if u is None:
                n = np.zeros(3)
                for i in range(1, len(p)-1): n += np.cross(p[i]-p[0], p[i+1]-p[0])
                a = np.abs(n)+[1e-6, 2e-6, 0]; ax = int(a.argmax()); sg = 1 if n[ax] >= 0 else -1; u2 = [(q[1]*sg, q[2]) for q in p] if ax == 0 else [(-q[0]*sg, q[2]) for q in p] if ax == 1 else [(q[0]*sg, q[1]) for q in p]
            else: u2 = [u[i] for i in keep]
            F.append(g[keep].tolist()); M.append(m); T += u2; CC.append(ce)
        used = sorted(set(M)); M = [used.index(x) for x in M]; mats = [mats[i] for i in used]
        me = bpy.data.meshes.new(name); me.from_pydata(U.tolist(), [], F); me.polygons.foreach_set('material_index', M); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(T, np.float32).ravel()); me.update()
        me.shade_smooth()
        if smooth is not None: me.set_sharp_from_angle(angle=rad(smooth))
        if any(c is not None for c in CC):   # foliage gets soft normals that radiate from the centre of its clump
            nl = len(me.loops); no = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); k = 0
            for f, c in zip(F, CC):
                if c is not None: d = U[f]-np.asarray(c); d = d/np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)+[0, 0, .35]; no[k:k+len(f)] = d/np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
                k += len(f)
            me.normals_split_custom_set(no.tolist())
        o = nx._link(me, name); o['uv'] = 'keep'
        for m in mats: me.materials.append(nx.mat(m))
        return o

# ---------------------------------------------------------------- small architectural vocabulary (facade frame: -y is outward)
def rail(m, path, h=1.05, mat='iron_black', style='bar', closed=False, step=.28, top='brass', col=True):
    """Railing along a 3D polyline (walk height)."""
    P = [np.asarray(p, float) for p in path]; P = P+[P[0]] if closed else P
    if col and m.c:
        for a, b in zip(P, P[1:]): m.c.raw([a, b, b+[0, 0, h], a+[0, 0, h]], [(0, 1, 2, 3), (3, 2, 1, 0)], 'c')
    if m.lod > 1: return
    for a, b in zip(P, P[1:]):
        d = b-a; L = float(np.hypot(d[0], d[1]))
        if L < .05: continue
        M = np.eye(4); M[:3, 0] = d/L; M[:3, 1] = [-d[1]/L, d[0]/L, 0]; M[:3, 3] = a
        with m.at(M=M):
            m.box(0, L, -.035, .035, h-.05, h, top, skip='' if m.lod == 0 else 'bk')
            if m.lod == 1:
                m.box(0, L, -.015, .015, .1, .5 if style == 'bar' else h-.1, mat if style == 'bar' else 'glass_clear', skip='bt'); continue
            n = max(1, round(L/1.6))
            for i in range(n+1): m.box(L*i/n-.025, L*i/n+.025, -.025, .025, 0, h-.05, mat, skip='bt')
            if style == 'glass':
                for i in range(n): m.box(L*i/n+.06, L*(i+1)/n-.06, -.01, .01, .1, h-.12, 'glass_clear', skip='b')
            else:
                m.box(0, L, -.015, .015, .09, .12, mat); k = max(1, int(L/step))
                for i in range(k): x = L*(i+.5)/k; m.raw([(x-.012, -.01, .12), (x+.012, -.01, .12), (x, .012, .12), (x-.012, -.01, h-.05), (x+.012, -.01, h-.05), (x, .012, h-.05)], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], mat)
                if style == 'deco': m.box(0, L, -.012, .012, h-.22, h-.19, 'brass')
def card(m, p, w, h, yaw, tilt, mat, uv=(0, 0, 1, 1)):
    """Foliage card rooted at p, leaning outward by tilt degrees along yaw."""
    a, t = rad(yaw), rad(tilt); d = np.array([math.cos(a), math.sin(a), 0]); sd = np.array([-d[1], d[0], 0]); u = d*math.sin(t)+np.array([0, 0, math.cos(t)]); p = np.asarray(p, float)
    f = (0, 1, 2, 3)
    if m.cen is not None:   # the front side looks away from the clump centre
        if (m.T[:3, :3]@np.cross(sd, u))@(np.array(m.world(p+u*h/2))-np.array(m.cen)) < 0: f = (3, 2, 1, 0)
    m.raw([p-sd*w/2, p+sd*w/2, p+sd*w/2+u*h, p-sd*w/2+u*h], [f], mat, [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])])
def shrub(m, x, y, z, r, mat='leaf_dark', n=6):
    n = n if m.lod == 0 else 3 if m.lod == 1 else 0; a0 = m.r.uniform(0, 360); old = m.cen; m.cen = m.world((x, y, z-.1*r))
    for i in range(n): a = a0+360*i/n; card(m, (x+.12*r*math.cos(rad(a)), y+.12*r*math.sin(rad(a)), z-.12*r), r*1.7, r*m.r.uniform(1.25, 1.6), a, m.r.uniform(18, 50), mat)
    m.cen = old
def hang(m, x0, x1, y, z, l, mat='leaf_dark', w=1.1):
    """Plants trailing down a wall (facade frame), y is the plane."""
    if m.lod > 1: return
    n = max(1, round((x1-x0)/w)); n = n if m.lod == 0 else max(1, n//2); w = (x1-x0)/n
    for i in range(n):
        x = x0+(i+.5)*w; h = l*m.r.uniform(.55, 1); o = m.r.uniform(.04, .16); m.raw([(x+w*.65, y-o-.10, z+.2), (x-w*.65, y-o, z+.2), (x-w*.65, y-o-.05, z-h), (x+w*.65, y-o-.14, z-h)], [(0, 1, 2, 3)], mat, [(0, 0), (1, 0), (1, 1), (0, 1)])
def planter(m, x0, x1, y0, y1, z, h=.5, mat='limestone', leaf='leaf_dark', dense=1.0, size=.7, col=True):
    m.box(x0, x1, y0, y1, z, z+h, mat, .04, skip='bt', col=col); t = .08
    m.box(x0, x1, y0, y0+t, z+h-.01, z+h+.04, mat, skip='b'); m.box(x0, x1, y1-t, y1, z+h-.01, z+h+.04, mat, skip='b'); m.raw([(x0, y0, z+h-.05), (x1, y0, z+h-.05), (x1, y1, z+h-.05), (x0, y1, z+h-.05)], [(0, 1, 2, 3)], 'dirt')
    L = max(x1-x0, y1-y0); W = min(x1-x0, y1-y0); n = max(1, round(L/size*dense))
    for i in range(n):
        if m.lod and i % 2: continue
        t = (i+.5)/n; o = m.r.uniform(-.2, .2)*W; x, y = (x0+(x1-x0)*t, (y0+y1)/2+o) if x1-x0 > y1-y0 else ((x0+x1)/2+o, y0+(y1-y0)*t); shrub(m, x, y, z+h-.05, size*m.r.uniform(.75, 1.15), leaf if m.r.random() > .22 else m.r.choice(['leaf', 'blossom', 'leaf_gold']), 5)

def pane(m, x0, x1, z0, z1, y, W, H, mat='facade', zf=0, u0=0, v0=0): m.q(x0, x1, z0, z1, y, mat, (u0+x0/W, u0+x1/W, v0+(z0-zf)/H, v0+(z1-zf)/H))
def bars(m, x0, x1, z0, z1, y, f, mat, nx_=2, nz=(.68,), t=.05):
    """Window frame: rim, mullions and transoms with real depth, front at y, pane behind."""
    d = .07
    m.box(x0, x0+f, y, y+d, z0, z1, mat, skip='bktl'); m.box(x1-f, x1, y, y+d, z0, z1, mat, skip='bktr'); m.box(x0+f, x1-f, y, y+d, z1-f, z1, mat, skip='tklr'); m.box(x0+f, x1-f, y, y+d, z0, z0+f, mat, skip='bklr')
    for i in range(1, nx_): x = x0+(x1-x0)*i/nx_; m.box(x-t/2, x+t/2, y+.01, y+d, z0+f, z1-f, mat, skip='bkt')
    for v in nz: z = z0+(z1-z0)*v; m.box(x0+f, x1-f, y+.015, y+d, z-t/2, z+t/2, mat, skip='klr')
STY = dict(wall='plaster_white', trim='limestone', frame='wood', rail='iron_black', w=1.35, h=2.0, sill=.75, arch=False, rec=.24, nx=2, nz=(.7,), surround=True, shop='facade_shop')
def opening(m, X0, X1, Z0, Z1, x0, x1, z0, z1, y1, wall, arch=0, rec='limestone', seg=8):
    """Wall cell X0..X1 x Z0..Z1 with a hole x0..x1 x z0..z1 and reveals down to depth y1. arch: rise of the round head."""
    if x0 > X0: m.q(X0, x0, Z0, Z1, 0, wall)
    if x1 < X1: m.q(x1, X1, Z0, Z1, 0, wall)
    if z0 > Z0: m.q(x0, x1, Z0, z0, 0, wall)
    zs = z1-arch; m.raw([(x0, 0, z0), (x0, y1, z0), (x0, y1, zs), (x0, 0, zs)], [(0, 1, 2, 3)], rec); m.raw([(x1, y1, z0), (x1, 0, z0), (x1, 0, zs), (x1, y1, zs)], [(0, 1, 2, 3)], rec); m.raw([(x0, 0, z0), (x1, 0, z0), (x1, y1, z0), (x0, y1, z0)], [(0, 1, 2, 3)], rec)
    if not arch:
        if z1 < Z1: m.q(x0, x1, z1, Z1, 0, wall)
        m.raw([(x0, y1, z1), (x1, y1, z1), (x1, 0, z1), (x0, 0, z1)], [(0, 1, 2, 3)], rec); return
    c = (x0+x1)/2; w = (x1-x0)/2; A = [(c-w*math.cos(PI*i/seg), zs+arch*math.sin(PI*i/seg)) for i in range(seg+1)]
    for (a, za), (b, zb) in zip(A, A[1:]): m.raw([(a, 0, za), (b, 0, zb), (b, 0, Z1), (a, 0, Z1)], [(0, 1, 2, 3)], wall); m.raw([(a, y1, za), (b, y1, zb), (b, 0, zb), (a, 0, za)], [(0, 1, 2, 3)], rec)
def window(m, X0, X1, Z0, Z1, S, kind, zf, H, u0=0):
    """One bay of wall with a window. kind: w window, a arched, d french window, s shop, e entrance, b blank."""
    W = X1-X0; c = (X0+X1)/2
    if kind == 'b':   # blind bay: shallow niche with a sill so that party walls are not bare
        if m.lod or W < 2.2 or Z1-Z0 < 2.8: m.q(X0, X1, Z0, Z1, 0, S['wall']); return
        a, b, u, v = c-min(S['w'], W-.8)/2, c+min(S['w'], W-.8)/2, zf+S['sill'], min(zf+S['sill']+S['h'], Z1-.4); opening(m, X0, X1, Z0, Z1, a, b, u, v, .12, S['wall'], 0, S['trim']); m.q(a, b, u, v, .12, S['wall']); m.box(a-.15, b+.15, -.12, .05, u-.1, u+.005, S['trim'], skip='k'); return
    w = min(S['w'], W-.5); h = S['h']; z0 = zf+S['sill']; mat = 'facade'; y = S['rec']; arch = 0
    if kind == 'a': arch = w/2; h = min(h+.35, Z1-z0-.25)
    if kind == 'd': z0 = zf+.04; h = h+S['sill']-.1
    if kind == 's': w = W-.55; z0 = zf+.55; h = Z1-z0-1.05; mat = S['shop']
    if kind == 'e': w = min(1.7, W-.6); z0 = zf+.02; h = min(3.0, Z1-zf-.9); y = .5
    z1 = z0+h; x0, x1 = c-w/2, c+w/2; Hv = max(H, 3.2)
    if m.lod == 2: return
    if m.lod == 1: m.q(X0, X1, Z0, Z1, 0, S['wall']); pane(m, x0, x1, z0, z1, -.04, W, Hv, mat, zf, u0) if kind != 'e' else m.q(x0, x1, z0, z1, -.04, 'wood'); return
    opening(m, X0, X1, Z0, Z1, x0, x1, z0, z1, y, S['wall'], arch, S['trim'])
    if kind == 'e':
        m.q(x0, x1, z0+2.35, z1, y, 'facade', (u0+x0/W, u0+x1/W, .7, .9)); m.box(x0, x1, y-.08, y, z0+2.28, z0+2.4, S['frame'], skip='klr')
        for a, b in ((x0, c-.01), (c+.01, x1)):
            m.box(a, b, y-.06, y, z0, z0+2.28, S['frame'], skip='kb'); m.box(a+.12, b-.12, y-.075, y-.05, z0+.2, z0+.95, 'wood', skip='k'); m.box(a+.12, b-.12, y-.07, y-.05, z0+1.1, z0+2.1, 'glass', skip='k')
        for s_ in (-1, 1): m.box(c+s_*.1-.015, c+s_*.1+.015, y-.13, y-.06, z0+.9, z0+1.35, 'brass')
        m.box(x0-.35, x1+.35, -.7, 0, z1+.15, z1+.3, S['trim'], .03); m.box(x0-.2, x1+.2, -.35, .1, Z0, z0+.02, 'limestone_dark', skip='bk'); lamp(m, x1+.42, -.02, zf+2.2); return
    if arch:
        n = 8; zs = z1-arch; V = [(x0, y, z0), (x1, y, z0)]+[(c+w/2*math.cos(PI*i/n), y, zs+arch*math.sin(PI*i/n)) for i in range(n+1)]; m.raw(V, [range(len(V))], mat, [(u0+p[0]/W, (p[2]-zf)/Hv) for p in V]); m.arcs(c, zs, w/2-.07, w/2, 0, 180, n, y-.06, y, S['frame'], outer=False); bars(m, x0, x1, z0, zs+.03, y-.06, .07, S['frame'], S['nx'], S['nz'])
        if S['surround']: m.arcs(c, zs, w/2, w/2+.18, 0, 180, n, -.06, 0, S['trim'], inner=False); m.box(c-.11, c+.11, -.12, 0, z1-.05, z1+.3, S['trim'], skip='k')
    else:
        pane(m, x0, x1, z0, z1, y, W, Hv, mat, zf, u0); k = S['nx'] if kind != 's' else max(2, round(w/1.3)); bars(m, x0, x1, z0, z1, y-.06, .07, S['frame'], k, (S['nz'] if kind == 'w' else (.33, .78) if kind == 'd' else (.76,)))
        if S['surround'] and kind != 's':
            m.box(x0-.16, x0, -.05, 0, z0, z1, S['trim'], skip='kbtr'); m.box(x1, x1+.16, -.05, 0, z0, z1, S['trim'], skip='kbtl'); m.box(x0-.2, x1+.2, -.09, 0, z1, z1+.22, S['trim'], skip='k')
    if kind in 'wa': m.box(x0-.18, x1+.18, -.14, .05, z0-.1, z0+.005, S['trim'], skip='k')
    if kind == 's': m.box(x0, x1, -.05, 0, zf+.05, z0, S['frame'], skip='kb')
def lamp(m, x, y, z, s=1):
    if m.lod: return
    m.box(x-.05*s, x+.05*s, y-.04, y, z-.15*s, z+.2*s, 'brass', skip='k'); m.box(x-.02, x+.02, y-.22*s, y, z+.12*s, z+.15*s, 'brass'); m.lathe([(.0, z-.16*s), (.07*s, z-.12*s), (.085*s, z+.02), (.06*s, z+.1*s), (0, z+.12*s)], 6, 'lamp_warm', x, y-.22*s)
def balcony(m, x0, x1, z, d=1.15, S=STY, plants=True, style='deco'):
    m.box(x0, x1, -d, 0, z-.17, z, S['trim'], .03, skip='k', col=True)
    if m.lod == 0:
        for x in (x0+.25, x1-.25): m.raw([(x-.08, 0, z-.17), (x+.08, 0, z-.17), (x+.08, -d*.75, z-.17), (x-.08, -d*.75, z-.17), (x-.08, 0, z-.7), (x+.08, 0, z-.7)], [(0, 4, 3), (1, 2, 5), (4, 5, 2, 3)], S['trim'])
    rail(m, [(x0+.05, 0, z), (x0+.05, -d+.06, z), (x1-.05, -d+.06, z), (x1-.05, 0, z)], 1.0, S['rail'], style)
    if plants and m.lod < 2: planter(m, x0+.12, x1-.12, -d+.1, -d+.38, z, .35, 'terracotta', m.r.choice(['leaf', 'leaf_dark', 'blossom']), 1, .55, col=False)
def awning(m, x0, x1, z, d=1.5, drop=.55, mat='fabric_awning', mat2='fabric_cream'):
    n = max(2, round((x1-x0)/.45)); n = n if m.lod == 0 else 1
    if m.lod > 1: return
    for i in range(n):
        a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; k = mat if i % 2 == 0 else mat2; m.raw([(a, -.02, z), (b, -.02, z), (b, -d, z-drop), (a, -d, z-drop)], [(3, 2, 1, 0)], k); m.raw([(a, -.02, z-.03), (b, -.02, z-.03), (b, -d, z-drop-.03), (a, -d, z-drop-.03)], [(0, 1, 2, 3)], k)
        c = (a+b)/2; m.raw([(a, -d, z-drop), (b, -d, z-drop), (b, -d, z-drop-.2), (c, -d, z-drop-.3), (a, -d, z-drop-.2)], [(4, 3, 2, 1, 0)], k); m.raw([(a, -d, z-drop), (b, -d, z-drop), (b, -d, z-drop-.2), (c, -d, z-drop-.3), (a, -d, z-drop-.2)], [(0, 1, 2, 3, 4)], k)
    if m.lod == 0:
        for x in (x0+.05, x1-.05): m.tube([(x, -.02, z-1.1), (x, -d+.05, z-drop-.05)], .02, 'steel_dark', 4)
        m.raw([(x0, -.02, z), (x0, -d, z-drop), (x0, -.02, z-drop)], [(0, 1, 2), (2, 1, 0)], mat); m.raw([(x1, -.02, z), (x1, -d, z-drop), (x1, -.02, z-drop)], [(0, 1, 2), (2, 1, 0)], mat)
def signboard(m, x0, x1, z, h=.6, back='iron_black', glow='sign_amber', seed=None):
    """Abstract luminous glyph sign, no letters."""
    m.box(x0, x1, -.14, 0, z, z+h, back, .02, skip='k', col=False)
    if m.lod > 1: return
    m.box(x0+.08, x1-.08, -.16, -.14, z+.05, z+.075, glow, skip='k'); m.box(x0+.08, x1-.08, -.16, -.14, z+h-.075, z+h-.05, glow, skip='k'); n = max(2, int((x1-x0-.5)/(h*.8))); r = random.Random(seed or int(x0*100+z*7)); p = (x1-x0-.4)/n
    if m.lod: m.box(x0+.4, x1-.4, -.155, -.14, z+h*.35, z+h*.65, glow, skip='k'); return
    for i in range(n):
        cx = x0+.2+p*(i+.5); k = r.randrange(5); g = h*.24; cz = z+h/2
        if k == 0: m.arcs(cx, cz, g*.62, g, 0, 360, 12, -.165, -.14, glow)
        elif k == 1:
            for j in (-1, 0, 1): m.box(cx-g*.8, cx+g*.8, -.165, -.14, cz+j*g*.7-.02, cz+j*g*.7+.02, glow, skip='k')
        elif k == 2: m.arcs(cx, cz-g*.6, g*.8, g*1.15, 0, 180, 8, -.165, -.14, glow); m.box(cx-.025, cx+.025, -.165, -.14, cz-g, cz+g*.2, glow, skip='k')
        elif k == 3:
            for j in (-1, 1): m.raw([(cx-g, -.165, cz-j*g), (cx-g+.07, -.165, cz-j*g), (cx+g, -.165, cz+j*g), (cx+g-.07, -.165, cz+j*g)], [(0, 1, 2, 3) if j > 0 else (3, 2, 1, 0)], glow)
        else: m.box(cx-g*.3, cx+g*.3, -.165, -.14, cz-g, cz+g, glow, skip='k'); m.box(cx-g, cx-g*.6, -.165, -.14, cz-g, cz+g*.3, glow, skip='k')

def facade(m, p, q, z0, hs, S, bay=3.2, kinds=None, bandp=None, bal=None, pil=0, u0=0):
    """Whole wall between plan points p and q. hs: storey heights. kinds(floor, bay, n) -> kind letter. bal(floor, i, n) -> bool."""
    L = math.hypot(q[0]-p[0], q[1]-p[1]); n = max(1, round(L/bay)); w = L/n; S = {**STY, **S}
    with m.edge(p, q):
        z = z0; Zt = z0+sum(hs)
        if m.lod == 2:
            m.q(0, L, z0, Zt, 0, S['wall']); 
            if kinds and all(kinds(k, i, n) == 'b' for k in range(len(hs)) for i in range(n)): return
            for k, h in enumerate(hs): a = .35 if k else .1; m.q(.6, L-.6, z+S['sill'] if k or not kinds or kinds(0, 0, n) != 's' else z+.6, z+S['sill']+S['h'] if k else z+h-1, -.06, 'facade', (u0+.6/w, u0+L/w-.6/w, .25, .82)); z += h
            return
        for k, h in enumerate(hs):
            for i in range(n):
                kd = kinds(k, i, n) if kinds else 'w'; window(m, i*w, (i+1)*w, z, z+h, S, kd, z, h, u0)
                if bal and bal(k, i, n): balcony(m, i*w+.25, (i+1)*w-.25, z+.02, S=S)
            z += h
        if pil and m.lod == 0:
            for i in range(n+1): x = min(max(i*w, pil/2), L-pil/2); m.box(x-pil/2, x+pil/2, -.12, 0, z0+hs[0], Zt, S['trim'], skip='kbt')
STRING = lambda z, o=.12, h=.28: [(0, z), (o*.6, z+.02), (o, z+h*.35), (o, z+h*.8), (0, z+h)]
CORN = lambda z, o=.55, h=.8: [(0, z), (o*.2, z), (o*.2, z+h*.25), (o*.45, z+h*.32), (o*.6, z+h*.55), (o, z+h*.68), (o, z+h*.92), (o*.8, z+h), (-.25, z+h)]
def parapet(m, P, z, h=1.05, mat='limestone', cop='limestone', t=.28, col=True):
    m.band(P, [(0, z), (0, z+h), (-t, z+h), (-t, z)], mat)
    if m.lod < 2: m.band(P, [(.07, z+h-.02), (.07, z+h+.09), (-t-.07, z+h+.09), (-t-.07, z+h-.02)], cop)
    if col and m.c: m.c.band(P, [(0, z-.1), (0, z+h+.05), (-t, z+h+.05), (-t, z-.1)], 'c')
def dentils(m, P, z, o=.35, w=.2, h=.22, step=.55, mat='limestone'):
    if m.lod: return
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i+1) % n]; L = math.hypot(b[0]-a[0], b[1]-a[1]); k = max(1, int(L/step))
        with m.edge(a, b):
            for j in range(k): x = L*(j+.5)/k; m.box(x-w/2, x+w/2, -o, 0, z, z+h, mat, skip='kt')

# ---- roof furniture (plan frame, z = roof level)
def tank(m, x, y, z, r=1.3, h=2.6):
    for a in range(4): c, s_ = math.cos(PI/4+a*PI/2)*r*.7, math.sin(PI/4+a*PI/2)*r*.7; m.box(x+c-.07, x+c+.07, y+s_-.07, y+s_+.07, z, z+1.3, 'steel_dark', skip='bt')
    m.lathe([(0, z+1.3), (r, z+1.3), (r, z+1.3+h), (r*1.08, z+1.3+h), (r*.5, z+1.75+h), (.12, z+1.95+h), (0, z+2.0+h)], 18 if m.lod == 0 else 8, 'wood', x, y)
    if m.lod == 0:
        for t in (.25, .5, .75): m.lathe([(r, z+1.3+h*t-.04), (r+.03, z+1.3+h*t-.04), (r+.03, z+1.3+h*t+.04), (r, z+1.3+h*t+.04)], 18, 'brass', x, y)
        m.tube([(x+r*.8, y, z+1.4), (x+r*1.25, y, z+1.1), (x+r*1.25, y, z)], .06, 'copper', 6)
    if m.c: m.c.prism(ngon(r, 8, x, y), z, z+1.6+h, 'c')
def ac(m, x, y, z, w=1.6, d=1.0, h=1.1):
    m.cbox(x, y, z+.12, w, d, h, 'steel', .05, skip='b', col=True)
    if m.lod: return
    m.cbox(x, y, z, w*.9, d*.85, .14, 'concrete_dark', skip='bt'); m.lathe([(0, z+h+.13), (d*.3, z+h+.13), (d*.34, z+h+.2), (d*.40, z+h+.2), (d*.42, z+h+.12)], 14, 'steel_dark', x-w*.2, y)
    for i in range(5): m.box(x-w*.42, x+w*.42, y+d/2, y+d/2+.03, z+.3+i*h*.15, z+.34+i*h*.15, 'steel_dark', skip='k' if 0 else 'f')
def vent(m, x, y, z, h=1.2, r=.22): m.lathe([(r*1.3, z), (r*1.3, z+.1), (r, z+.14), (r, z+h), (r*1.7, z+h+.05), (r*1.5, z+h+.22), (0, z+h+.38)], 10 if m.lod == 0 else 5, 'patina', x, y)
def skylight(m, x, y, z, w=3.2, d=2.2):
    m.cbox(x, y, z, w, d, .45, 'limestone', .03, skip='bt', col=True); a, b = w/2-.1, d/2-.1; m.raw([(x-a, y-b, z+.45), (x+a, y-b, z+.45), (x+a, y+b, z+.45), (x-a, y+b, z+.45), (x-a, y, z+1.05), (x+a, y, z+1.05)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)], 'glass')
    if m.lod: return
    for i in range(5):
        t = x-a+2*a*i/4
        for s_ in (-1, 1): m.tube([(t, y+s_*b, z+.47), (t, y, z+1.07)], .035, 'patina', 4)
    m.tube([(x-a, y, z+1.07), (x+a, y, z+1.07)], .05, 'patina', 4)
def bulkhead(m, x, y, z, w=3, d=2.6, h=2.7, wall='plaster_white', yaw=0):
    with m.at((x, y, z), yaw):
        m.cbox(0, 0, 0, w, d, h, wall, .05, skip='b', col=True); m.cbox(0, 0, h, w+.3, d+.3, .16, 'limestone', .04, col=False)
        if m.lod < 2: m.box(-.5, .5, d/2, d/2+.05, 0, 2.1, 'patina', skip='f'); m.box(-.75, .75, d/2, d/2+.7, 2.25, 2.33, 'copper')
def antenna(m, x, y, z, h=6):
    m.tube([(x, y, z), (x, y, z+h*.6), (x, y, z+h)], .06, 'steel', 6, radii=[.09, .06, .02])
    if m.lod: return
    for t, l in ((.45, .9), (.6, .7), (.75, .5)): m.tube([(x-l, y, z+h*t), (x+l, y, z+h*t)], .02, 'brass', 4); m.tube([(x, y-l*.6, z+h*t+.1), (x, y+l*.6, z+h*t+.1)], .02, 'brass', 4)
    m.lathe([(0, z+h), (.07, z+h+.07), (0, z+h+.16)], 6, 'sign_coral', x, y)
def solar(m, x, y, z, w=3, d=1.6):
    m.raw([(x-w/2, y-d/2, z+.25), (x+w/2, y-d/2, z+.25), (x+w/2, y+d/2, z+1.0), (x-w/2, y+d/2, z+1.0)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'glass')
    if m.lod: return
    for i in range(4): t = x-w/2+w*i/3; m.tube([(t, y-d/2, z+.27), (t, y+d/2, z+1.02)], .03, 'brass', 4); m.box(t-.03, t+.03, y+d/2-.1, y+d/2-.04, z, z+1.0, 'steel_dark', skip='bt')

# ---------------------------------------------------------------- tower curtain wall
def curtain(m, P, z0, z1, fh=3.7, bay=3.6, rib='limestone', sp='limestone', ribw=.55, ribd=.35, spd=.12, sph=1.0, rec=.35, edges=None, sub=True, feature=None, fmat='brass', ribtop=0, u0=0, skipf=()):
    """Glazed storeys behind vertical ribs and horizontal spandrels. feature: every n-th floor gets a stronger metal band."""
    n = len(P); nf = max(1, round((z1-z0)/fh)); fh = (z1-z0)/nf; s0 = 0
    for e in range(n):
        a, b = P[e], P[(e+1) % n]; L = math.hypot(b[0]-a[0], b[1]-a[1])
        if edges is not None and e not in edges: s0 += L; continue
        k = max(1, round(L/bay)); w = L/k
        with m.edge(a, b):
            uo = u0+(round(s0/4) if L > 3 else s0/4); W = w if L > 3 else 4
            if m.lod == 2:
                m.q(0, L, z0, z1, 0, 'facade', (uo, uo+L/W, 0, nf)); 
                if L > 6: m.q(0, L*.1, z0, z1, -.2, rib); m.q(L*.9, L, z0, z1, -.2, rib); (L > 14 and m.q(L*.45, L*.55, z0, z1, -.2, rib))
                s0 += L; continue
            pane(m, 0, L, z0, z1, rec, W, fh, 'facade', z0, uo)
            for f in range(nf):
                if f in skipf: continue
                z = z0+f*fh; ft = feature and f % feature == feature-1; d = spd+(.18 if ft else 0); mt = fmat if ft else sp; h = sph*(.7 if ft else 1)
                m.box(0, L, -d, rec, z-(.0 if f == 0 else h*.35), z+h*.65, mt, skip='klr' if m.lod == 0 else 'klrb')
            m.q(0, L, z1-sph*.35, z1, -spd, sp)
            rs = range(k+1) if L > 3 else ([0] if e % 2 == 0 or L > 1.6 else [])
            for i in rs:
                x = i*w; x0, x1 = (x-ribw/2, x+ribw/2) if 0 < i < k else (0, ribw*.8) if i == 0 else (L-ribw*.8, L); D = ribd
                if L <= 3: x0, x1 = 0, ribw*.6
                m.box(x0, x1, -D, rec, z0, z1+ribtop, rib, skip='bk' if ribtop else 'bkt')
            if sub and m.lod == 0 and L > 3:
                for i in range(k): x = (i+.5)*w; m.box(x-.06, x+.06, .02, rec, z0, z1, 'brass' if sub == 'brass' else 'steel_dark', skip='bkt')
        s0 += L
def flatroof(m, P, z, mat='paving', inset=.0): m.poly([(*p, z) for p in (offset(P, -inset) if inset else P)], mat)

# ---------------------------------------------------------------- assembling models
REG = {}
def building(fn): REG[fn.__name__] = fn; return fn
def make(name, fn, folder='city', rays=20, dist=2.2, lods=3, extra=None, export=True, seed=None, keep=True, smooth=35):
    """Run a builder at every detail level and export. Returns (model, lod0 object)."""
    M = nx.Model(name); obs = []; sock = []; col = None
    for l in range(lods):
        m = MB(l, seed or nx.hash_name(name) % 9999); m.far = l == 2 and dist >= 2 and folder == 'city' and name in REG; m.c = MB(0) if l == 0 else None; fn(m)
        if l == 0: sock = m.sock; col = m.c; keep_ = trim_keep(m)
        m.few = name in REG; m.keep = keep_ if l < 2 else set(list(keep_)[:1])
        o = m.build(name if l == 0 else f'{name}_lod{l}', smooth); obs.append(o); M.add(o, name if l == 0 else f'{name}_lod{l}', lod=l if lods > 1 else -1)
    if col and col.F: M.add(col.build('col_'+name, None), 'col_'+name, collider='mesh')
    for n, p in sock: M.socket(n, p)
    if extra: extra(M)
    if export: M.export(folder, ao_rays=rays, ao_dist=dist)
    print('   lods', [sum(len(p.vertices)-2 for p in o.data.polygons) for o in obs], 'col', len(col.F) if col else 0, 'mats', len(obs[0].data.materials), flush=True)
    for o in obs[1:]: bpy.data.objects.remove(o)
    if col and col.F: bpy.data.objects.remove(M.nodes[[n['name'] for n in M.nodes].index('col_'+name)]['ob'])
    return M, obs[0]

_old = nx._nodes
def _nodes2(m):
    """Preview only: draw lit rooms behind the facade glass so that renders resemble the interior mapping shader."""
    _old(m)
    if m.name in ('facade', 'facade_shop'):
        nt = m.node_tree; L = nt.links.new; N = nt.nodes.new; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeVectorMath'); mp.operation = 'FLOOR'; L(tc.outputs['UV'], mp.inputs[0]); wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '2D'; L(mp.outputs[0], wn.inputs['Vector'])
        r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; e[0].color = (.02, .025, .03, 1); e[1].position = .70; e[1].color = (.10, .06, .03, 1)
        for p, c in ((.84, (.28, .16, .07, 1)), (.93, (.03, .08, .09, 1)), (.97, (.4, .28, .14, 1))): x = e.new(p); x.color = c
        L(wn.outputs['Value'], r.inputs[0]); L(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6 if m.name == 'facade' else 4
    if m.name == 'water': b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Base Color'].default_value = (.02, .09, .10, 1); b.inputs['Roughness'].default_value = .12
nx._nodes = _nodes2
