"""Bastion: heavy tank with layered sloped plates. Low-poly armour solids, bevelled, with brass pinstripes and a coil-assisted gun."""
import nx, sys
from vehicles_lib import *
from vehicles_kestrel import add_lod, show
P, T, B, D = 'tank_paint', 'car_trim', 'brass', 'steel_dark'
TX, TW = 1.42, .62            # track centre and width
RW, WY, WZ = .40, [2.10-.84*i for i in range(6)], .47
TP, BP = (0, -.30, 1.84), (0, 1.02, 2.30)

def solid(sec, mat=P, holes=(), grooves=(), bev=.018, seg=2, name='plate'):
    """Armour solid from polygon sections [(y, half outline [(x, z)...])], mirrored in x."""
    L = []
    for y, h in sec: r = [(x, z) for x, z in h]; L.append([(x, y, z) for x, z in r]+[(-x, y, z) for x, z in r[::-1] if x > 1e-6])
    o = loops(L, mat, angle=20, name=name); return armour(o, holes, grooves, bev, seg)

def armour(o, holes=(), grooves=(), bev=.018, seg=2):
    sol = dup(o)
    for poly, side, dep, *m in holes: recess(o, sol, poly, side, dep, m[0] if m else T)
    for path, side, *c in grooves: groove(o, sol, path, side, c[1] if len(c) > 1 else .016, .03, c[0] if c else False, T)
    bpy.data.objects.remove(sol); return nx.bevel(o, bev, seg, 25) if bev else nx.sharp(o, 20)

def slab(poly, axis, lo, hi, mat=P, bev=.018, seg=2, lean=None):
    """Plate from an outline. lean: matrix or euler applied about the outline centre."""
    o = prism(poly, axis, lo, hi, mat)
    if lean: c = np.array([v.co for v in o.data.vertices]).mean(0); turn(o, lean, c)
    return nx.bevel(o, bev, seg, 25)

def outward(n, m):
    return n if n.dot(m-Vector((0, -.3, 1.6))) > 0 else -n

def quadplate(c, t, mat=P, bev=.018, seg=2, inset=0):
    """Plate over a free polygon in space, thickness t along its normal."""
    c = [Vector(p) for p in c]; n = Vector((0, 0, 0))
    for i in range(len(c)): n += (c[i]-c[0]).cross(c[(i+1) % len(c)]-c[0])
    n.normalize(); m = sum(c, Vector())/len(c); n = outward(n, m); top = [p+n*t+(m-p)*inset for p in c]; return nx.bevel(loops([c, top], mat, angle=20), bev, seg, 25)

def on(c, u, v, h=0):
    """Point on a quad plate [a, b, c, d] with u along a-b, v along a-d."""
    a, b, d, e = [Vector(p) for p in c]; n = outward((b-a).cross(e-a).normalized(), (a+b+d+e)/4); return (a*(1-u)+b*u)*(1-v)+(e*(1-u)+d*u)*v+n*h

def pin(c, pts, r=.012, h=0, mat=B): return nx.mask(nx.pipe([on(c, u, v, h) for u, v in pts], r, mat, 6, up=(.1, .2, 1)), 1)

def track(s):
    """Closed belt around all wheels. U across, V along the belt in metres."""
    C = [(2.92, .88, .44), (2.10, WZ, RW+.02), (-2.10, WZ, RW+.02), (-2.95, .84, .42)]; pts = []   # front, bottom, rear circles, belt runs outside
    def tangent(a, b):
        (y0, z0, r0), (y1, z1, r1) = a, b; d = math.hypot(y1-y0, z1-z0); base = math.atan2(z1-z0, y1-y0); return base-math.pi/2+math.asin((r0-r1)/d)*-1 if False else base+math.pi/2+math.asin((r0-r1)/d)*1
    order = [C[0], C[3], C[2], C[1]]; A = []       # counter-clockwise in (y, z) seen from +x: front sprocket, over the top to the rear, along the ground
    for i in range(4):
        a, b = order[i], order[(i+1) % 4]; (y0, z0, r0), (y1, z1, r1) = a, b; d = math.hypot(y1-y0, z1-z0); base = math.atan2(z1-z0, y1-y0); A.append(base-math.acos(np.clip((r0-r1)/d, -1, 1)))
    for i in range(4):
        y, z, r = order[i]; a0, a1 = A[i-1], A[i]
        while a1 < a0-1e-6: a1 += 2*math.pi
        n = max(2, int((a1-a0)/.22)); pts += [(y+r*math.cos(a0+(a1-a0)*k/n), z+r*math.sin(a0+(a1-a0)*k/n)) for k in range(n+1)]
        (y1, z1, r1) = order[(i+1) % 4]; e = (y1+r1*math.cos(A[i]), z1+r1*math.sin(A[i])); b = pts[-1]; m = max(1, int(math.dist(b, e)/.42)); sag = -.035 if i == 0 else 0
        pts += [(b[0]+(e[0]-b[0])*k/m, b[1]+(e[1]-b[1])*k/m+sag*math.sin(3*math.pi*k/m)**2) for k in range(1, m)]
    p = np.array(pts); keep = [i for i in range(len(p)) if np.linalg.norm(p[i]-p[i-1]) > 1e-3]; p = p[keep]; n = len(p); q = grow(p, .055)
    if abs(area(q)) < abs(area(p)): q = grow(p, -.055)
    seg = np.linalg.norm(np.roll(q, -1, 0)-q, axis=1); V = np.concatenate([[0], np.cumsum(seg)]); Lm = V[-1]; V *= round(Lm/.4)*.4/Lm; h = TW/2; v, f, uv = [], [], []
    for a, b in zip(p, q): v += [(TX*s-h, *a), (TX*s-h+.02, *b), (TX*s+h-.02, *b), (TX*s+h, *a)]
    for i in range(n):
        j = (i+1) % n
        for k in range(4):
            l = (k+1) % 4; f.append((i*4+k, i*4+l, j*4+l, j*4+k)); U = [(0, .055), (.055, TW), (TW, TW+.055), (TW+.06, TW*2)][k]; uv.append([(U[0], V[i]), (U[1], V[i]), (U[1], V[i+1]), (U[0], V[i+1])])
    ob = nx.from_arrays('track', v, f, 'tire'); me = ob.data; lay = me.uv_layers.new(name='uv')
    bm = bmesh.new(); bm.from_mesh(me); u = bm.loops.layers.uv.active; bm.faces.ensure_lookup_table()
    for face, t in zip(bm.faces, uv):
        for lp, c in zip(face.loops, t): lp[u].uv = c
    if bm.calc_volume() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); ob['uv'] = 'keep'; return nx.sharp(ob, 40), p

def road_wheel(s, r=RW, teeth=0):
    w = nx.join([shift(wheel(r, .20, s, rim=.80, style='dish', spokes=8, seg=24, face=P, tread=0, line=True, tyre='rubber', hub=B), -s*.0+s*.17), nx.cyl(r*.97, .16, 24, 'rubber', 'x', (-s*.17, 0, 0)), nx.cyl(r*.3, .5, 14, D, 'x')], 'w')
    if teeth:
        t = nx.extrude(rpoly([(-.05, r*.86), (.05, r*.86), (.025, r*1.10), (-.025, r*1.10)], .01, 1), .05, D, 0, 'x'); w = nx.join([w, ring(t, teeth, 'x')], 'w')
    return w

def hull():
    H = []
    up = lambda x, z0, z1, xt: [(0, z0), (x, z0), (x, z1), (xt, 1.74), (0, 1.80)]
    core = [(-3.35, [(0, .95), (.98, .95), (.98, 1.25), (.90, 1.52), (0, 1.56)]), (-3.05, [(0, .62), (1.04, .62), (1.06, 1.30), (1.0, 1.66), (0, 1.70)]), (1.45, [(0, .55), (1.04, .55), (1.06, 1.32), (1.0, 1.78), (0, 1.84)]), (2.55, [(0, .58), (1.04, .58), (1.06, 1.22), (.92, 1.46), (0, 1.52)]), (3.42, [(0, .86), (1.0, .86), (1.0, 1.02), (.80, 1.10), (0, 1.13)])]
    H.append(solid(core, P, holes=[(rpoly([(-.62, 1.42), (.62, 1.42), (.72, 1.06), (-.72, 1.06)], .05, 2), '-y', .10), (rpoly([(-.82, -2.85), (.82, -2.85), (.82, -1.75), (-.82, -1.75)], .08, 2), '+z', .08)], grooves=[([(-1.0, 1.9), (1.0, 1.9)], '+z')], bev=.02))
    # front glacis: three overlapping plates
    G = [(-.98, 3.40, 1.18), (.98, 3.40, 1.18), (.90, 1.56, 1.90), (-.90, 1.56, 1.90)]; H.append(quadplate([(-.94, 3.30, 1.215), (.94, 3.30, 1.215), (.86, 2.52, 1.575), (-.86, 2.52, 1.575)], .085, inset=.02)); G1 = [(-.92, 3.32, 1.23), (.92, 3.32, 1.23), (.85, 2.54, 1.59), (-.85, 2.54, 1.59)]
    G2 = [(-.90, 2.62, 1.60), (.90, 2.62, 1.60), (.84, 1.62, 1.93), (-.84, 1.62, 1.93)]; H.append(quadplate(G2, .085, inset=.02)); H.append(quadplate([(-.97, 2.75, .60), (.97, 2.75, .60), (.98, 3.44, 1.10), (-.98, 3.44, 1.10)][::1], .08, inset=.02))
    for s in (1, -1):
        c = [on(G2, .5+s*u, v, .090) for u, v in ((0, .10), (.20, .45), (.20, .95))]; H.append(nx.mask(nx.pipe(c, .013, B, 6), 1)); c = [on(G1, .5+s*u, v, .095) for u, v in ((0, .12), (.30, .72), (.47, .72))]; H.append(nx.mask(nx.pipe(c, .013, B, 6), 1))
        for u in (.12, .30, .46):
            for v in (.12, .88): p = on(G2, .5+s*u, v, .082); H.append(turn(nx.cyl(.028, .03, 6, B, 'z', p), (-18, 0, 0), p))
        # headlight pods in armoured hoods
        c = Vector((s*.70, 3.06, 1.50)); H.append(solid([(2.86, [(0, 1.38), (.14, 1.38), (.16, 1.50), (.10, 1.64), (0, 1.66)]), (3.10, [(0, 1.36), (.15, 1.36), (.17, 1.50), (.11, 1.65), (0, 1.67)]), (3.20, [(0, 1.50), (.13, 1.50), (.15, 1.54), (.10, 1.66), (0, 1.68)])], P, bev=.012)); shift(H[-1], s*.68, 0, .02); H.append(lamp(.078, (s*.68, 3.225, 1.50)))
        H.append(nx.box((.22, .02, .035), (s*.42, 3.345, 1.345), 'sign_white', .006, 1, rot=(-24, 0, 0)))
        # tow eyes
        H.append(nx.lathe([(.075, -.03), (.12, -.03), (.12, .03), (.075, .03), (.075, -.03)], 18, D, 'x', (s*.55, 3.48, .98))); H.append(nx.box((.12, .14, .10), (s*.55, 3.38, .98), D, .015, 1))
        # fenders: long layered shoulder over the track
        F = [(-3.50, .06), (-3.15, .30), (-1.2, .36), (2.1, .36), (3.02, .30), (3.42, .10), (3.58, -.12)]; L = [[(s*1.04, y, 1.20+z-.06), (s*1.04, y, 1.24+z+.06), (s*1.42, y, 1.24+z+.02), (s*1.80, y, 1.13+z), (s*1.82, y, 1.03+z), (s*1.76, y, 1.03+z), (s*1.42, y, 1.14+z)] for y, z in F]
        H.append(nx.bevel(loops(L, P, angle=20), .015, 2, 25))
        H.append(nx.mask(nx.pipe([(s*1.63, y, 1.190+z) for y, z in F[:-1]], .013, B, 6), 1)); H.append(nx.mask(nx.pipe([(s*1.70, y, 1.166+z) for y, z in F[:-1]], .007, B, 6), 1))
        for k in range(6): H.append(nx.box((.30, .05, .03), (s*1.26, 2.55-.13*k, 1.605+(.0 if k > 3 else -.012*(4-k))), T if k % 2 else B, .008, 1, rot=(4, 0, 0)))
        # skirts: five overlapping plates with stepped inner layer
        ys = [3.02, 1.80, .60, -.60, -1.80, -2.95]
        for i in range(5):
            y1, y0 = ys[i], ys[i+1]; lo0, lo1 = (.60, .78) if i == 0 else (.78, .60) if i == 4 else (.58, .58); a = rpoly([(y0-.10, lo0+.02), (y1-.03, lo1), (y1+.05, lo1+.10), (y1+.02, 1.40 if i else 1.16), (y0-.06, 1.40 if i < 4 else 1.34)], 0)
            x = 1.80+.022*(i % 2); H.append(slab(a, 'x', *sorted((s*x, s*(x+.07))), P, .016, 2, (0, s*4, 0))); b = [(y0+.06, lo0+.16), (y1-.14, lo1+.16), (y1-.10, 1.27 if i else 1.12), (y0+.08, 1.27)]; H.append(slab(rpoly(b, .05, 2), 'x', *sorted((s*(x+.03), s*(x+.105))), 'armor_primary' if i in (0, 4) else P, .014, 2, (0, s*4, 0)))
            H.append(nx.mask(nx.pipe([(s*(x+.092), y, z) for y, z in ((y0+.02, lo0+.08), (y1-.10, lo1+.08))], .011, B, 6), 1))
            for y in (y0+.16, y1-.24): H.append(nx.cyl(.030, .03, 6, B, 'x', (s*(x+.108), y, 1.20 if i or y < 2.6 else 1.06)))
        # stowage, exhaust, tail lights
        H.append(armour(prism(rpoly([(-1.30, 1.60), (-1.30, 1.92), (-1.42, 2.0), (-2.40, 2.0), (-2.52, 1.92), (-2.52, 1.60)], 0), 'x', *sorted((s*1.12, s*1.70)), P), grooves=[([(-1.9, 3), (-1.9, 1)], '+x' if s > 0 else '-x'), ([(s*1.0, -1.9), (s*1.9, -1.9)], '+z')], bev=.02)); H += [nx.box((.05, .10, .06), (s*1.71, y, 1.86), B, .01, 1) for y in (-1.6, -2.2)]
        e = nx.join([nx.lathe([(.14, -.45), (.16, -.42), (.16, .30), (.13, .36), (0, .36)], 20, D, 'y', smooth_angle=30), nx.lathe([(.12, -.44), (.10, -.30), (0, -.26)], 20, 'iron_black', 'y'), nx.mask(nx.lathe([(.16, -.40), (.175, -.39), (.175, -.34), (.16, -.33)], 20, B, 'y'), 1), nx.lathe([(.16, .10), (.172, .11), (.172, .15), (.16, .16)], 20, B, 'y')]+[nx.box((.02, .06, .36), (.0, y, 0), D, .004, 1) for y in ()], 'exh'); H.append(shift(turn(e, (-14, 0, 0)), s*1.36, -2.95, 1.78))
        for k in range(3): H.append(nx.box((.20-.03*k, .03, .028), (s*.86, -3.37, 1.42-.055*k), 'taillight', .006, 1)); H.append(nx.box((.20-.03*k, .034, .008), (s*.86, -3.37, 1.397-.055*k), B, 0))
        H.append(nx.box((.30, .06, .20), (s*.85, -3.345, 1.37), T, .012, 1))
        H.append(hose([(s*.95, -2.9, 1.70), (s*1.12, -3.05, 1.80), (s*1.30, -2.75, 1.86)], .035))
    # rear louvres and reactor glow behind them, engine deck fins
    H.append(nx.box((1.20, .02, .26), (0, -3.235, 1.24), 'armor_core', 0)); 
    for k in range(7): H.append(nx.box((1.30, .07, .018), (0, -3.30, 1.09+.05*k), B if k in (0, 6) else D, .004, 1, rot=(-30, 0, 0)))
    for k in range(9): H.append(nx.box((1.52, .055, .04), (0, -2.75+.115*k, 1.70), B if k in (0, 8) else D, .008, 1, rot=(28, 0, 0)))
    # driver: periscope hood on the glacis
    H.append(solid([(1.62, [(0, 1.84), (.30, 1.84), (.30, 1.98), (.24, 2.04), (0, 2.04)]), (1.95, [(0, 1.80), (.34, 1.80), (.33, 1.90), (.27, 1.94), (0, 1.94)])], P, bev=.012)); H.append(nx.box((.40, .02, .05), (0, 1.915, 1.925), 'visor', .006, 1, rot=(-10, 0, 0)))
    # turret ring
    H.append(nx.lathe([(.90, 1.76), (1.02, 1.80), (1.02, 1.86), (.96, 1.90), (.86, 1.90)], 40, D, at=(0, TP[1], 0))); H.append(nx.mask(nx.lathe([(1.02, 1.815), (1.04, 1.825), (1.04, 1.845), (1.02, 1.855)], 40, B, at=(0, TP[1], 0)), 1))
    # tow cable along the left shoulder
    H.append(hose([(-1.20, 2.3, 1.63), (-1.30, 1.2, 1.655), (-1.22, 0, 1.655), (-1.30, -1.0, 1.655), (-1.18, -1.2, 1.65)], .022, D, 6))
    return nx.join(H, 'hull')

def turret():
    U = []; y0 = TP[1]
    half = lambda w, wt, z0, zm, z1, zt: [(0, z0), (w*.80, z0), (w, zm), (wt, z1), (0, zt)]
    sec = [(y0-1.75, half(.86, .62, 2.06, 2.18, 2.46, 2.50)), (y0-1.45, half(1.12, .82, 1.96, 2.16, 2.60, 2.65)), (y0-.2, half(1.34, .96, 1.90, 2.12, 2.68, 2.76)), (y0+.75, half(1.16, .80, 1.90, 2.12, 2.62, 2.70)), (y0+1.30, half(.60, .46, 1.98, 2.14, 2.50, 2.54))]
    hz = np.array(ell(.30, .30, 24))+(-.42, y0-.25)
    U.append(solid(sec, P, holes=[(rpoly([(-.24, 2.62), (.24, 2.62), (.24, 1.95), (-.24, 1.95)], .03, 2), '+y', .35), (hz, '+z', .55, 'leather_dark'), (rpoly([(-.55, 2.40), (.55, 2.40), (.62, 2.18), (-.62, 2.18)], .04, 2), '-y', .08)], grooves=[([(-1.4, y0+.42), (1.4, y0+.42)], '+z'), ([(-1.4, y0-1.0), (1.4, y0-1.0)], '+z')], bev=.02))
    for s in (1, -1):
        # spaced cheek armour, two layers
        c = [(s*.40, y0+1.52, 1.98), (s*1.30, y0+.42, 1.98), (s*1.02, y0+.34, 2.64), (s*.36, y0+1.28, 2.56)]; c = c if s > 0 else c[::-1]; H = quadplate(c, .10, inset=.03); U.append(H); c2 = [on(c, u, v, .10) for u, v in ((.10, .14), (.90, .14), (.90, .86), (.10, .86))]; U.append(quadplate(c2, .06, 'armor_primary', bev=.012, inset=.05)); g = lambda u: u if s > 0 else 1-u
        U.append(nx.mask(nx.pipe([on(c, u, v, .115) for u, v in ((.03, .06), (.97, .06), (.97, .94), (.03, .94), (.03, .06))] if s > 0 else [on(c, u, v, .115) for u, v in ((.97, .06), (.03, .06), (.03, .94), (.97, .94), (.97, .06))][::1], .012, B, 6), 1))
        for u in (.18, .82):
            for v in (.26, .74): U.append(place(nx.lathe([(.030, 0), (.030, .02), (.02, .032), (0, .034)], 6, B), on(c, u, v, .16))); U[-1].data.transform(Matrix()) 
        # side bin and flank plate
        q = [(s*1.36, y0+.28, 2.02), (s*1.37, y0-.62, 2.02), (s*1.05, y0-.60, 2.62), (s*1.05, y0+.26, 2.62)]; q = q if s > 0 else q[::-1]; U.append(quadplate(q, .07, inset=.03)); U.append(nx.mask(nx.pipe([on(q, u, .5, .078) for u in (.08, .92)], .011, B, 6), 1))
        U.append(armour(prism(rpoly([(y0-.72, 2.05), (y0-1.50, 2.12), (y0-1.50, 2.44), (y0-.72, 2.48)], 0), 'x', *sorted((s*.95, s*1.28)), P), grooves=[([(y0-1.1, 3), (y0-1.1, 1)], '+x' if s > 0 else '-x')], bev=.02))
        # smoke dischargers
        for k in range(3): d = nx.join([nx.lathe([(.045, -.10), (.055, -.09), (.055, .10), (.045, .11), (.04, .02), (0, .02)], 12, D, 'y'), nx.lathe([(.055, .05), (.062, .055), (.062, .075), (.055, .08)], 12, B, 'y')], 'smoke'); U.append(shift(turn(d, (24, 0, -s*(38+14*k))), s*(.94+.09*k), y0+.60-.12*k, 2.72-.02*k))
        U.append(nx.pipe([(s*.50, y0-1.30, 2.62), (s*.50, y0-1.30, 2.73), (s*.74, y0-1.0, 2.75), (s*.76, y0-1.0, 2.62)], .014, D, 6))
    # mantlet cheeks, cupola, optics, sensor dome, radiator
    U += [joint((0, BP[1], BP[2]), .24, .86, 'x', B, D, 28, 6), nx.lathe([(.29, 2.60), (.40, 2.68), (.41, 2.80), (.36, 2.835), (.30, 2.835), (.29, 2.60)], 28, P, at=(-.42, y0-.25, 0), smooth_angle=30), nx.mask(nx.lathe([(.405, 2.70), (.422, 2.715), (.422, 2.745), (.41, 2.76)], 28, B, at=(-.42, y0-.25, 0)), 1)]
    for a in range(0, 360, 60): t = math.radians(a+30); U.append(nx.box((.14, .05, .07), (-.42+.40*math.cos(t), y0-.25+.40*math.sin(t), 2.79), 'visor', .01, 1, rot=(0, 0, a+120)))
    U += [nx.box((.34, .40, .24), (.52, y0+.32, 2.80), P, .03, 2, taper=(.8, .8)), nx.box((.24, .02, .11), (.52, y0+.512, 2.82), 'visor', .006, 1), nx.mask(nx.box((.28, .016, .15), (.52, y0+.505, 2.82), B, .01, 1), 1)]
    U += [nx.lathe([(.22, 2.68), (.24, 2.72), (.22, 2.76), (.19, 2.78), (.18, 2.86), (.14, 2.95), (.07, 2.99), (0, 3.0)], 24, 'armor_primary', at=(.50, y0-.62, 0), smooth_angle=40), nx.mask(nx.lathe([(.235, 2.725), (.25, 2.735), (.25, 2.75), (.235, 2.76)], 24, B, at=(.50, y0-.62, 0)), 1), nx.lathe([(.182, 2.80), (.186, 2.81), (.186, 2.84), (.178, 2.85)], 24, 'gun_glow', at=(.50, y0-.62, 0))]
    for k in range(5): U.append(nx.box((1.10, .05, .02), (0, y0-1.735, 2.215+.045*k), D if k % 2 else B, .004, 1, rot=(-28, 0, 0)))
    q = seat('leather', D, w=.22); U.append(shift(q, -.42, y0-.25, 1.98))
    return nx.join(U, 'turret')

def barrel():
    x, y, z = BP; o = []
    m = [[(a, y+q, z+b) for a, b in rpoly([(-w, -h), (w, -h), (w*1.0, h*.35), (w*.72, h), (-w*.72, h), (-w, h*.35)], .03, 2)] for q, w, h in ((-.30, .20, .19), (.10, .22, .25), (.55, .205, .22), (.78, .14, .15))]; o.append(nx.bevel(loops(m, P, angle=20), .012, 2, 25))
    o.append(nx.lathe([(.145, .70), (.185, .74), (.185, .84), (.15, .88), (.135, 1.55), (.12, 1.60), (0, 1.60)], 26, D, 'y', (x, y, z), smooth_angle=30)); 
    for k in range(4): o.append(nx.mask(nx.lathe([(.14, .97+.16*k), (.172, .98+.16*k), (.172, 1.03+.16*k), (.14, 1.04+.16*k)], 24, B, 'y', (x, y, z), smooth_angle=30), 1)); o.append(nx.lathe([(.143, 1.055+.16*k), (.150, 1.06+.16*k), (.150, 1.105+.16*k), (.143, 1.11+.16*k)], 24, 'gun_glow', 'y', (x, y, z)))
    for a in (45, 135, 225, 315): t = math.radians(a); o.append(nx.pipe([(x+.195*math.cos(t), y+q, z+.195*math.sin(t)) for q in (.72, 1.62)], .018, 'copper', 8))
    o.append(nx.lathe([(.12, 1.58), (.215, 1.60), (.215, 1.68), (.13, 1.72)], 24, P, 'y', (x, y, z), smooth_angle=30)); o.append(nx.cyl(.045, .50, 12, D, 'y', (.30, y+.40, z+.04), bev=.01)); o.append(nx.cyl(.022, .45, 10, 'gun_metal', 'y', (.30, y+.85, z+.04)))
    t = [nx.lathe([(.075, 1.2), (.105, 1.62), (.098, 2.7), (.108, 2.72), (.108, 2.78), (.095, 2.80), (.090, 3.30), (.125, 3.34), (.135, 3.42), (.135, 3.78), (.12, 3.82), (.065, 3.82), (.060, 3.3), (0, 3.3)], 26, P, 'y', (x, y, z), smooth_angle=30)]
    for q in (1.90, 2.25, 2.60): t.append(nx.mask(nx.lathe([(.100, q-.02), (.114, q-.014), (.114, q+.014), (.100, q+.02)], 24, B, 'y', (x, y, z)), 1))
    for k in range(4):
        for a in (0, 90, 180, 270): v = math.radians(a+45); t.append(nx.box((.10, .035, .05), (x+.118*math.cos(v), y+3.46+.09*k, z+.118*math.sin(v)), T, .004, 1, rot=(0, -a+45, 0)))
    t.append(nx.mask(nx.lathe([(.118, 3.79), (.142, 3.795), (.142, 3.835), (.118, 3.845), (.066, 3.835)], 26, B, 'y', (x, y, z), smooth_angle=30), 1))
    return nx.join(o, 'barrel'), nx.join(t, 'barrel_tip')

def hatch():
    c = (-.42, TP[1]-.25, 0); return nx.join([nx.lathe([(0, 2.80), (.29, 2.80), (.34, 2.835), (.34, 2.86), (.27, 2.90), (.12, 2.93), (0, 2.935)], 28, P, at=c, smooth_angle=30), nx.mask(nx.lathe([(.20, 2.905), (.21, 2.93), (.235, 2.925), (.245, 2.90)], 28, B, at=c), 1), nx.pipe([(-.50, c[1]+.05, 2.91), (-.50, c[1]+.05, 2.97), (-.34, c[1]+.05, 2.97), (-.34, c[1]+.05, 2.91)], .012, D, 6), nx.box((.16, .10, .05), (-.42, c[1]-.36, 2.85), D, .01, 1), nx.cyl(.025, .22, 10, B, 'x', (-.42, c[1]-.40, 2.85))], 'hatch')

def antenna():
    a = (.80, TP[1]-1.25); return nx.join([nx.lathe([(0, 2.60), (.05, 2.60), (.055, 2.66), (.035, 2.70), (.03, 2.76), (.012, 2.80), (.008, 3.4), (.005, 4.0), (0, 4.0)], 8, D, at=(*a, 0)), nx.lathe([(.034, 2.70), (.044, 2.71), (.044, 2.74), (.034, 2.75)], 10, B, at=(*a, 0)), nx.lathe([(0, 3.985), (.018, 4.0), (0, 4.02)], 8, B, at=(*a, 0))], 'antenna')

def build():
    m = nx.Model('bastion'); L = lambda *a, **k: add_lod(m, *a, **k)
    L(hull(), 'hull', None, (0, 0, 0), .22, .10); L(turret(), 'turret', 'hull', TP, .22, .08); b, t = barrel(); L(b, 'barrel', 'turret', BP, .25, .05); L(t, 'barrel_tip', 'barrel', BP, .25, .10); L(hatch(), 'hatch', 'turret', (-.42, TP[1]-.65, 2.85), .3); L(antenna(), 'antenna', 'turret', (.80, TP[1]-1.25, 2.62), .5)
    for s, n in ((-1, 'l'), (1, 'r')):
        T_, path = track(s); m.add(T_, 'track_'+n, 'hull', (s*TX, 0, 0))
        for i, y in enumerate(WY): w = road_wheel(s); w.data.transform(Matrix.Translation((s*TX, y, WZ))); L(w, f'wheel_{n}{i}', 'hull', (s*TX, y, WZ), .22, .05)
        for k, y, z, r in (('sprocket', 2.92, .88, .43), ('idler', -2.95, .84, .41)): w = road_wheel(s, r, 14 if k == 'sprocket' else 0); w.data.transform(Matrix.Translation((s*TX, y, z))); L(w, f'{k}_{n}', 'hull', (s*TX, y, z), .22, .05)
    m.add(nx.box((3.7, 6.7, 1.15), (0, 0, 1.13), taper=(.92, .86), name='col_'), 'col_hull', 'hull', collider='convex'); m.add(nx.box((2.7, 3.0, .80), (0, TP[1]-.15, 2.30), taper=(.75, .85), name='col_'), 'col_turret', 'turret', collider='convex'); m.add(nx.box((.28, 3.2, .28), (0, BP[1]+2.2, BP[2]), name='col_'), 'col_barrel', 'barrel', collider='convex')
    for n, at, p in (('muzzle', (0, BP[1]+3.86, BP[2]), 'barrel_tip'), ('seat', (-.42, TP[1]-.25, 2.10), 'turret'), ('exit_l', (-2.5, -.3, 0), None), ('exhaust_l', (-1.36, -3.40, 1.89), 'hull'), ('exhaust_r', (1.36, -3.40, 1.89), 'hull'), ('cam', (0, TP[1], 3.1), 'turret'), ('light_l', (-.68, 3.2, 1.49), 'hull'), ('light_r', (.68, 3.2, 1.49), 'hull')): m.socket(n, at, p, (0, 0, 180) if 'exhaust' in n else (0, 0, 0))
    return m

if __name__ == '__main__':
    nx.reset(); m = build(); print('tris', m.tris(0), 'lod1', m.tris(1)); print('; '.join(f"{n['name']} {count(n['ob'])}" for n in m.nodes if n['ob'] and 'lod1' not in n['name'] and 'col_' not in n['name']))
    if 'x' in sys.argv: m.export('vehicles', ao_dist=1.0, ao_rays=24)
    show('bastion', 'final' in sys.argv, ((38, 14), (148, 18)), (0, .3, 1.35), 14, (900, 600))
