"""Street traffic: sedan, van, taxi, bus. One closed shell per vehicle, opaque glass, wheels merged."""
import nx, sys
from vehicles_lib import *
from vehicles_kestrel import add_lod, show
B, T, G = 'brass', 'car_trim', 'car_glass'

def lamp(r, at, axis='y', s=1, glow='headlight', **k):
    """Light street version: housing barrel, bezel, reflector, core. Stands proud of the body."""
    o = nx.join([nx.lathe([(r*.80, -r*1.6), (r*1.08, -r*.2), (r*1.10, r*.42)], 14, HOUSE[0], 'y', smooth_angle=50), nx.lathe([(r*1.10, r*.40), (r*1.16, r*.52), (r*.98, r*.62), (r*.88, r*.48)], 14, B, 'y', smooth_angle=50), nx.lathe([(r*.88, r*.50), (r*.55, r*.05), (0, 0)], 14, 'rim', 'y'), nx.lathe([(r*.62, r*.18), (r*.55, r*.40), (0, r*.50)], 12, glow, 'y', smooth_angle=60)], 'lamp')
    if s < 0: turn(o, (0, 0, 180))
    return shift(o, *at)
HOUSE = ['car_paint_b']

def half(w, zf, zt, crown=.04, waist=.62, tuck=.90, edge=.80):
    """Lower body half section as key points."""
    zs = zf+(zt-zf)*.16; zm = zf+(zt-zf)*waist; return [(0, zf), (w*.80, zf), (w*.94, zs), (w, zm), (w*tuck, zt-(zt-zf)*.07), (w*edge*.6, zt+crown*.6), (0, zt+crown)]

def skin(ys, W, ZF, ZT, n, hubs=(), flare=.035, crown=.04, per=(1, 1, 2, 3, 2, 1), ends=(.10, .14), bend=(.12, .10), waist=.62, tuck=.90, smooth=.10, top=None):
    secs = [half(w, zf, zt, crown, waist, tuck) if not top else top(w, zf, zt) for w, zf, zt in zip(W, ZF, ZT)]; K = len(secs[0]); lines = [([s[k][0] for s in secs], [s[k][1] for s in secs], {1: .7, 2: .4, 3: .5}.get(k, 0)) for k in range(K)]; dome = lambda h: [(math.cos(a), h*math.sin(a)) for a in np.radians([14, 32, 52, 72])]
    def shape(P):
        y0 = P[:, 1].copy(); x = np.abs(P[:, 0]); w = max(W); b = np.clip((y0-(ys[-1]-.7))/.7, 0, 1.3)**2; P[:, 1] -= b*bend[1]*(x/w)**2*1.4; b = np.clip(((ys[0]+.7)-y0)/.7, 0, 1.3)**2; P[:, 1] += b*bend[0]*(x/w)**2*1.4
        for hy, r in hubs: d = np.hypot(y0-hy, P[:, 2]-r); P[:, 0] += np.sign(P[:, 0])*flare*np.exp(-((d-r-.05)/.09)**2)*np.clip((x-.6*w)/(.25*w), 0, 1)
        return P
    return Skin(ys, lines, np.linspace(ys[0], ys[-1], n), per=list(per)[:K-1], tail=dome(ends[0]), nose=dome(ends[1]), smooth=smooth, deform=shape)

def cabin(ys, W, ZB, ZT, n, lean=.80, smooth=.10, per=(1, 3, 2, 2)):
    lines = [(0, [b-.25 for b in ZB]), (W, [b-.25 for b in ZB], .8), (W, ZB), ([w*(1-(1-lean)*.75) for w in W], [b+(t-b)*.62 for b, t in zip(ZB, ZT)]), ([w*lean*.80 for w in W], [t-.035 for t in ZT]), (0, ZT)]
    return Skin(ys, lines, np.linspace(ys[0], ys[-1], n), per=[1, 1, 2, 3, 2], tail=[(.8, .02), (.3, .04)], nose=[(.8, .02), (.3, .04)], smooth=smooth)

def arches(S, hubs, x, w, mat, over=.028, lo=.12, angle=(-12, 192)):
    o = []
    for hy, r in hubs:
        for s in (1, -1):
            L = []
            for a in np.radians(np.linspace(*angle, 12)):
                y, z = hy+math.cos(a)*(r+over+.01), r+math.sin(a)*(r+over+.01); p, n = S.side(y, z, s)
                if p is None: continue
                e = Vector((0, math.cos(a), math.sin(a))); ex = Vector((s, 0, 0)); L.append([p+e*q+ex*b for q, b in ((.018, -.012), (.012, .008), (-.012, .008), (-.016, -.05), (.006, -.05))])
            o.append(loops(L, mat, angle=40))
    return nx.join(o, 'arches')

def wheels(hubs, x, w, face='rim', style='dish', sp=8, rim=.66, seg=18):
    o = []
    for hy, r in hubs:
        R, h = r*rim, w/2; L = lambda p, m, n=seg, a=30: nx.lathe(p, n, m, 'x', smooth_angle=a)
        for s in (1, -1):
            q = [L([(R, -h*.85), (r*.93, -h), (r, -h*.75), (r, h*.75), (r*.93, h), (R*1.02, h*.92)], 'tire'), L([(R*1.03, h*.9), (R*1.05, h*1.04), (R*.97, h*1.0), (R*.88, h*.62)], 'rim'), L([(R*.88, h*.62), (R*.70, h*.42), (R*.36, h*.50), (R*.30, h*.80), (0, h*.86)], face), nx.mask(L([(R*.24, h*.80), (R*.20, h*1.0), (0, h*1.04)], B, 10), 1)]+[nx.cyl(R*.085, h*.06, 5, T, 'x', (h*.52, math.cos(a)*R*.62, math.sin(a)*R*.62)) for a in np.linspace(0, 2*math.pi, sp, endpoint=False)]
            q = nx.join(q, 'w')
            if s < 0: turn(q, (0, 0, 180))
            o.append(shift(q, s*x, hy, r))
    return nx.join(o, 'wheels')

def shell(S, C, hubs, x, w, mat, over=.028, holes=(), grooves=(), gap=.008):
    o = S.solid(mat=mat); 
    if C: csg(o, C.solid(mat=mat), 'UNION')
    sol = dup(o)
    for hy, r in hubs:
        for s in (1, -1): csg(o, nx.cyl(r+over, w*2.4, 28, T, 'x', (s*x, hy, r)))
    for poly, side, dep, *m in holes: recess(o, sol, poly, side, dep, m[0] if m else T)
    for path, side, *c in grooves: groove(o, sol, path, side, gap, .012, c[0] if c else False, T)
    normals_from(o, [S.base]+([C.base] if C else [])); bpy.data.objects.remove(sol); return o

def windows(C, polys, side, near=0, frame=T, fw=.022, lift=.002):
    o = []
    for p in polys: o.append(panel(C, p, side, G, lift, .004, near=near)); o.append(patch(C, strip(grow(p, fw*.3), AX[side][0], fw, *span(side, near), '_cut', True), frame, lift+.004, .008))
    return nx.join(o, 'win')

def both(f): return [f(1), f(-1)]
def X(s): return '+x' if s > 0 else '-x'
def ms(p, s): return [(s*a, b) for a, b in p]

def bumper(S, side, z, w, r=.022, mat=B, over=.03, n=11):
    pts = []; f = S.front if side == '+y' else S.rear; d = 1 if side == '+y' else -1
    for x in np.linspace(-w, w, n):
        p, nn = f(x, z)
        if p is not None: pts.append(Vector((x, p.y+d*over, z)))
    return nx.sweep(pts, ell(r*.7, r, 8), mat, up=(0, 0, 1), smooth_angle=60)

def sedan(m, taxi=False):
    mat = 'car_paint_d' if taxi else 'car_paint_b'; HOUSE[0] = mat; hubs = [(1.32, .33), (-1.30, .33)]; h = .10 if taxi else 0
    S = skin([-2.02, -1.6, -1.0, -.2, .6, 1.2, 1.7, 2.0], [.72, .85, .90, .92, .91, .89, .83, .70], [.30, .24, .20, .19, .19, .20, .23, .30], [.82, .92, .955, .945, .95, .94, .87, .74], 26, hubs)
    C = cabin([-1.78, -1.40, -.95, -.35, .15, .52, .90], [.52, .68, .76, .79, .78, .74, .62], [.86, .90, .92, .92, .92, .91, .87], [.93, 1.17+h, 1.40+h, 1.475+h, 1.44+h, 1.23+h*.8, .92], 17, .80 if not taxi else .86)
    dl = rpoly([(.52, .965), (.18, 1.30+h), (-.30, 1.385+h), (-.90, 1.33+h), (-1.30, 1.05), (-1.20, .965)], [.04, .12, .2, .15, .06, .04], 3); cut_ = [(-.36, 0), (-.36, 3), (-.42, 3), (-.42, 0)]
    grilles = [(rpoly([(-.30, .66), (.30, .66), (.24, .40), (-.24, .40)], .05, 3), '+y', .05)]
    grooves = []
    for s in (1, -1): grooves += [(rpoly([(.66, .90), (.74, .62), (.66, .28), (-.36, .28), (-.38, .92)], .06, 3), X(s), True), ([(-.38, .28), (-.92, .28), (-1.00, .62), (-1.12, .93)], X(s))]
    grooves += [([(-.62, .86), (-.60, 1.6), (-.35, 1.95), (.35, 1.95), (.60, 1.6), (.62, .86)], '+z'), ([(-.55, -1.72), (-.55, -1.95), (.55, -1.95), (.55, -1.72)], '+z')]
    o = [shell(S, C, hubs, .84, .20, mat, holes=grilles, grooves=grooves), arches(S, hubs, .84, .2, mat), wheels(hubs, .795, .20, 'car_paint_c' if not taxi else 'rim')]
    for s in (1, -1):
        w = panel(C, dl, X(s), G, .002, .004, near=.2); o += [w, patch(C, strip(grow(dl, .006), 'x', .018, *span(X(s), .2), '_cut', True), B, .005, .008, 1), patch(C, strip([(-.40, .9), (-.40, 1.37+h)], 'x', .05, *span(X(s), .2)), T, .004, .01)]
        o.append(inlay(S, curve([(1.75, .70), (.9, .735), (0, .745), (-1.0, .755), (-1.85, .73)], 3), X(s), .018, B, .004, .008, near=.3)); o.append(patch(S, strip([(.95, .235), (-.93, .235)], 'x', .05, *span(X(s), .3)), T, .008, .02))
        l = lamp(.085, (0, 0, 0)); turn(l, (0, 0, -s*12)); p = S.front(s*.56, .60)[0]; o.append(shift(l, s*.56, p.y-.02, .60)); o.append(nx.cyl(.045, .03, 14, 'sign_amber', 'y', (s*.66, S.front(s*.66, .45)[0].y, .45), bev=.008))
        for k in range(2): p = S.rear(s*.60, .70-.10*k)[0]; o.append(shift(turn(lamp(.045, (0, 0, 0), glow='taillight'), (0, 0, 180-s*14)), p.x, p.y+.015, p.z))
        for y in (-.22, -.80): q = S.side(y, .815, s)[0]; o.append(nx.sweep([q+Vector((0, -.07, 0)), q+Vector((s*.02, -.05, 0)), q+Vector((s*.02, .05, 0)), q+Vector((0, .07, 0))], ell(.010, .007, 6), B))
        q = Vector((s*.80, .50, .96)); o += [nx.pipe([q+Vector((-s*.06, 0, -.03)), q+Vector((s*.06, 0, .03))], .010, B, 6), shift(pod([(.05, .02, .012), (.02, .068, .040), (-.03, .072, .044), (-.035, .062, .036)], mat, 'y', 14, 2.6), *(q+Vector((s*.11, 0, .06))))]
    for i in range(-5, 6): x = i*.045; p = S.front(x, .52)[0]; o.append(nx.box((.012, .04, .235-.01*abs(i)), p+Vector((0, -.018, .01)), B, 0))
    ws = rpoly([(-.60, .72), (-.50, .40), (0, .30), (.50, .40), (.60, .72), (0, .83)], [.06, .06, .3, .06, .06, .4], 4); ws = [(x, y+.05-.12*(1-(x/.6)**2)*0) for x, y in ws]; bk = rpoly([(-.52, -1.10), (0, -1.05), (.52, -1.10), (.44, -1.52), (0, -1.60), (-.44, -1.52)], [.06, .3, .06, .08, .3, .08], 4)
    ws = rpoly([(-.62, .74), (-.52, .36), (0, .28), (.52, .36), (.62, .74), (0, .84)], [.05, .06, .3, .06, .05, .4], 4); o.append(windows(C, [ws, bk], '+z', .5, B))
    for x0 in (-.40, .05): p = [C.top(x0+.36*t, .74-.02*t)[0]+Vector((0, .02, .012)) for t in np.linspace(0, 1, 4)]; o.append(nx.pipe(p, .006, T, 5))
    o += [bumper(S, '+y', .36, .64), bumper(S, '-y', .40, .64), bumper(S, '+y', .415, .5, .012), nx.box((1.3, 3.4, .04), (0, 0, .19), T, 0)]; o.append(patch(S, strip([(0, 2.3), (0, .8)], 'z', .025, .5, 3), B, .006, .01, 1))
    o.append(nx.box((.34, .012, .10), (0, S.rear(0, .58)[0].y-.004, .58), 'plaster_white', .01, 1))
    if taxi:
        z = 1.575; q = nx.bevel(nx.box((.62, .20, .13), (0, -.30, z+.075), 'sign_amber', 0, taper=(.9, .7)), .03, 2); o += [q, nx.box((.70, .25, .04), (0, -.30, z+.005), B, .012, 1)]
        for s in (1, -1): o.append(patch(S, strip([(1.0, .60), (-1.0, .60)], 'x', .10, *span(X(s), .3)), 'car_paint_c', .003, .008)); [o.append(patch(S, strip([(y-.03, .555), (y+.03, .645)], 'x', .035, *span(X(s), .3)), T, .005, .006)) for y in np.linspace(-.75, .75, 9)]
    return finish(m, o, (0, 0, .72), (1.7, 4.2, .95), (-.35, .10), hubs)

def far(m, ob, ratio=.07, small=.3):
    l = dup(ob, 'q'); drop_small(l, small); l2 = lod(l, ratio, 'body_lod2', False); bpy.data.objects.remove(l); l2.hide_render = True; m.add(l2, 'body_lod2', 'body', lod=2)

def finish(m, o, c, size, seat_, hubs, ratio=.24, ao=.7, small=.07):
    ob = nx.join([q for q in o if q], 'body'); add_lod(m, ob, 'body', None, (0, 0, 0), ratio, small); far(m, ob); m.add(nx.box(size, c, taper=(.88, .85), name='col_'), 'col_body', 'body', collider='convex'); y = size[1]/2
    for n, at in dict(light_l=(-size[0]*.33, y, .62), light_r=(size[0]*.33, y, .62), exhaust_l=(-.4, -y, .3)).items(): m.socket(n, at, 'body')
    return m

def van(m):
    mat, m2 = 'car_paint_c', 'car_paint_b'; HOUSE[0] = mat; hubs = [(1.52, .35), (-1.42, .35)]
    top = lambda w, zf, zt: [(0, zf), (w*.82, zf), (w*.95, zf+.12), (w, zf+.27*(zt-zf)), (w*.985, zf+.47*(zt-zf)), (w*.93, zf+.74*(zt-zf)), (w*.72, zt-.05), (0, zt)]
    S = skin([-2.42, -2.1, -1.2, 0, .9, 1.4, 1.85, 2.2, 2.42], [.86, .93, .96, .97, .96, .95, .92, .86, .78], [.30, .24, .21, .20, .20, .20, .22, .26, .32], [2.02, 2.14, 2.20, 2.22, 2.20, 2.10, 1.80, 1.36, 1.06], 28, hubs, .03, top=top, per=(1, 1, 2, 2, 3, 3, 2), ends=(.07, .16), bend=(.05, .16), smooth=.14)
    side = rpoly([(1.72, 1.12), (1.42, 1.72), (.62, 1.78), (.62, 1.12)], [.08, .16, .08, .06], 3); q1 = rpoly([(1.98, 1.08), (1.82, 1.34), (1.80, 1.08)], .03, 2)
    gr = []
    for s in (1, -1): gr += [(rpoly([(1.86, 1.05), (1.45, 1.84), (.52, 1.90), (.52, .34), (1.02, .34), (1.10, .62), (1.40, .82), (1.86, .80)], .06, 2), X(s), True), (rpoly([(.42, 1.92), (-.92, 1.92), (-.92, .34), (.42, .34)], .06, 2), X(s), True)]
    gr += [([(0, .5), (0, 2.1)], '-y'), (rpoly([(-.72, .5), (-.72, 1.95), (.72, 1.95), (.72, .5)], .08, 2), '-y', True), ([(-.66, .99), (-.35, .955), (.35, .955), (.66, .99)], '+y')]
    o = [shell(S, None, hubs, .88, .21, mat, holes=[(rpoly([(-.36, .74), (.36, .74), (.28, .46), (-.28, .46)], .06, 3), '+y', .05)], grooves=gr), arches(S, hubs, .88, .21, m2), wheels(hubs, .84, .21, 'car_paint_c')]
    ws = rpoly([(-.78, 1.16), (-.60, 1.80), (0, 1.86), (.60, 1.80), (.78, 1.16), (0, 1.10)], [.08, .12, .4, .12, .08, .4], 4); o.append(windows(S, [ws], '+y', .4, B, .025)); o.append(windows(S, [rpoly([(s*.12, 1.30), (s*.60, 1.30), (s*.56, 1.80), (s*.12, 1.80)], .07, 3) for s in (1, -1)], '-y', .4, B, .02))
    for s in (1, -1):
        o.append(windows(S, [side, q1], X(s), .3, B, .02)); o.append(patch(S, prism(rpoly([(2.6, .88), (-2.7, .88), (-2.7, .235), (2.6, .235)], 0), 'x', *span(X(s), .3), '_cut'), m2, .003, .006)) if False else None
        o.append(inlay(S, curve([(2.2, .90), (1.4, .97), (.3, .985), (-1.2, .985), (-2.3, .96)], 3), X(s), .022, B, .005, .008, near=.3)); o.append(inlay(S, [(.30, 1.20), (-2.2, 1.20)], X(s), .05, m2, .003, .006, mask=0, near=.3)); o.append(inlay(S, [(.30, 1.27), (-2.2, 1.27)], X(s), .018, m2, .003, .006, mask=0, near=.3)); o.append(patch(S, strip([(1.13, .25), (-1.03, .25)], 'x', .07, *span(X(s), .3)), T, .008, .02))
        r = [S.side(y, 1.60, s)[0]+Vector((s*.012, 0, 0)) for y in (.40, -2.05)]; o.append(nx.pipe(r, .012, T, 6)); 
        l = lamp(.095, (0, 0, 0)); turn(l, (0, 0, -s*14)); p = S.front(s*.58, .72)[0]; o.append(shift(l, s*.58, p.y-.03, .72)); o.append(nx.cyl(.04, .03, 12, 'sign_amber', 'y', (s*.68, S.front(s*.68, .52)[0].y, .52), bev=.008))
        for k in range(3): p = S.rear(s*.80, 1.0-.12*k)[0]; o.append(shift(turn(lamp(.045, (0, 0, 0), glow='taillight'), (0, 0, 180-s*20)), p.x, p.y+.02, p.z))
        for y in (.72, -.72): p = S.side(y, .98+.08, s)[0]; o.append(nx.box((.025, .16, .03), p, B, .008, 1))
        q = Vector((s*.95, 1.62, 1.22)); o += [nx.pipe([q+Vector((-s*.05, 0, -.10)), q+Vector((s*.08, .02, -.06)), q+Vector((s*.08, .02, .10))], .010, T, 6), shift(pod([(.05, .03, .06), (.0, .062, .11), (-.03, .062, .11), (-.034, .052, .10)], m2, 'y', 14, 3), *(q+Vector((s*.10, .02, .02))))]
        o.append(nx.pipe([S.top(s*.62, y)[0]+Vector((0, 0, .05)) for y in np.linspace(-1.9, .8, 7)], .016, B, 6))
    for y in np.linspace(-1.7, .6, 5): o.append(nx.pipe([S.top(x, y)[0]+Vector((0, 0, .045)) for x in np.linspace(-.62, .62, 5)], .012, B, 6))
    for i in range(5): z = .505+.048*i; o.append(nx.sweep([S.front(x, z)[0]+Vector((0, -.02, 0)) for x in np.linspace(-.27-.016*i, .27+.016*i, 5)], [(-.02, -.006), (.012, 0), (-.02, .006)], B))
    o += [nx.box((.8, .34, .16), (0, .45, 2.27), mat, .05, 2, taper=(.9, .7)), nx.bevel(nx.box((.9, .55, .30), (.0, -.9, 2.32), 'wood', 0), .02, 1), nx.box((.92, .05, .32), (0, -.78, 2.32), 'leather', .008, 1), nx.box((.92, .05, .32), (0, -1.04, 2.32), 'leather', .008, 1), bumper(S, '+y', .36, .76, .03), bumper(S, '-y', .40, .80, .03), nx.box((1.5, 4.2, .05), (0, 0, .20), T, 0), nx.box((.36, .012, .11), (0, S.rear(0, .62)[0].y-.004, .62), 'plaster_white', .01, 1)]
    return finish(m, o, (0, 0, 1.18), (1.9, 4.9, 1.9), (0, 0), hubs)

def bus(m):
    mat, m2 = 'car_paint_c', 'car_paint_b'; HOUSE[0] = mat; hubs = [(3.25, .48), (-2.75, .48)]; Lh = 5.1
    top = lambda w, zf, zt: [(0, zf), (w*.86, zf), (w*.96, zf+.14), (w, .95), (w, 1.55), (w*.965, zt-.60), (w*.80, zt-.12), (0, zt)]
    S = skin([-Lh, -4.7, -3.6, 0, 3.2, 4.2, 4.75, Lh], [1.10, 1.19, 1.24, 1.25, 1.25, 1.23, 1.16, 1.04], [.42, .34, .30, .28, .28, .30, .34, .42], [2.72, 2.96, 3.08, 3.10, 3.10, 3.06, 2.92, 2.66], 26, hubs, .0, top=top, per=(1, 1, 2, 2, 3, 3, 2), ends=(.24, .26), bend=(.22, .30), smooth=.2)
    gr = [([(-1.6, 2.98), (1.6, 2.98)], '+x'), ([(-1.6, 2.98), (1.6, 2.98)], '-x')]
    doors = [(3.98, 4.72), (-.55, .55)]; gr = [(rpoly([(a, .42), (a, 2.52), (b, 2.52), (b, .42)], .08, 2), '+x', True) for a, b in doors]+[([((a+b)/2, .42), ((a+b)/2, 2.52)], '+x') for a, b in doors]
    o = [shell(S, None, hubs, 1.12, .30, mat, holes=[(rpoly([(-.55, 1.02), (.55, 1.02), (.42, .62), (-.42, .62)], .08, 3), '+y', .07)], grooves=gr, over=.05, gap=.014), arches(S, hubs, 1.12, .3, m2, .05), wheels(hubs, 1.07, .30, m2, seg=20)]
    ws = rpoly([(-1.0, 1.35), (-.92, 2.38), (0, 2.48), (.92, 2.38), (1.0, 1.35), (0, 1.28)], [.12, .2, .5, .2, .12, .5], 4); o.append(windows(S, [ws], '+y', 1, B, .04)); o.append(windows(S, [rpoly([(-.80, 1.55), (-.74, 2.35), (.74, 2.35), (.80, 1.55)], .2, 4)], '-y', 1, B, .04)); o.append(patch(S, strip([(0, 1.2), (0, 2.6)], 'y', .035, 1, FAR), B, .008, .01, 1))
    o.append(panel(S, rpoly([(-.62, 2.56), (-.56, 2.76), (.56, 2.76), (.62, 2.56)], .05, 3), '+y', 'sign_amber', .012, .02, near=1))
    for s in (1, -1):
        ys = [(4.62, 3.92)] if s < 0 else []; w = np.linspace(3.75, -4.55, 8)
        for i in range(7):
            a, b = w[i]-.05, w[i+1]+.05
            if s > 0 and a > -.7 and b < .7:
                if a > .72: ys.append((a, .72))
                if b < -.72: ys.append((-.72, b))
                continue
            ys.append((a, b))
        o.append(windows(S, [rpoly([(b, 1.38), (b, 2.30), (a, 2.30), (a, 1.38)], [.10, .18, .18, .10], 2) for a, b in ys if a-b > .25], X(s), .5, T, .03))
        if s > 0: o.append(windows(S, [rpoly([(b, .72), (b, 2.36), (a, 2.36), (a, .72)], .10, 2) for q in doors for a, b in ((q[1]-.05, sum(q)/2+.04), (sum(q)/2-.04, q[0]+.05))], '+x', .5, B, .02)); 
        for z, h, mt, k in ((1.20, .030, B, 1), (2.50, .026, B, 1), (1.11, .06, m2, 0)): o.append(inlay(S, [(4.75, z), (3.0, z), (0, z), (-3, z), (-4.95, z)], X(s), h, mt, .008, .012, mask=k, near=.6))
        o.append(patch(S, prism([(2.62, .36), (-2.12, .36), (-2.12, .90), (2.62, .90)], 'x', *span(X(s), .6), '_cut'), m2, .006, .010)); 
        for y in np.linspace(-1.6, 2.1, 5): o.append(patch(S, strip([(y, .38), (y, .88)], 'x', .014, *span(X(s), .6)), T, .008, .01))
        for x, r in ((.78, .12), (.52, .085)): l = lamp(r, (0, 0, 0)); turn(l, (0, 0, -s*16)); p = S.front(s*x, .82)[0]; o.append(shift(l, s*x, p.y-.03, .82))
        for k in range(3): p = S.rear(s*.86, 1.20-.17*k)[0]; o.append(shift(turn(lamp(.065, (0, 0, 0), glow='taillight'), (0, 0, 180-s*20)), p.x, p.y+.02, p.z))
        q = S.side(4.70, 2.35, s)[0]; o += [nx.pipe([q, q+Vector((s*.18, .22, -.02)), q+Vector((s*.22, .30, -.18))], .018, T, 6), shift(pod([(.05, .05, .10), (0, .09, .17), (-.03, .09, .17), (-.034, .08, .155)], m2, 'y', 14, 3), *(q+Vector((s*.22, .30, -.32))))]
    for i in range(6): z = .67+.06*i; o.append(nx.sweep([S.front(x, z)[0]+Vector((0, -.03, 0)) for x in np.linspace(-.40-.02*i, .40+.02*i, 5)], [(-.03, -.010), (.018, 0), (-.03, .010)], B))
    P = Skin.blob([(-1.5, .55, .10, 3, 0, 3.12), (0, .62, .15, 3, 0, 3.12), (1.3, .52, .10, 3, 0, 3.12)], 'y', 22, 3, round=(.18, .25)); o.append(ceramic(P, m2, grooves=[([(-2, -.6), (2, -.6)], '+z'), ([(-2, .5), (2, .5)], '+z')], lines=[([(0, -2), (0, 2)], '+z')], lw=.03, line=B, w=.014, d=.02))
    for y in (-3.4, 2.5): o.append(nx.bevel(nx.box((.9, .9, .12), (0, y, 3.12), T, 0, taper=(.85, .85)), .03, 1))
    o += [bumper(S, '+y', .46, .95, .045, over=.03), bumper(S, '-y', .50, .95, .045, over=.03), nx.box((1.9, 9.2, .06), (0, 0, .29), T, 0), nx.box((1.05, .05, .42), (0, S.rear(0, .92)[0].y+.012, .92), T, .02, 1)]
    for k in range(5): o.append(nx.box((.95, .03, .03), (0, S.rear(0, .9)[0].y-.02, .77+.07*k), B if k in (0, 4) else 'steel_dark', .006, 1))
    ob = finish(m, o, (0, 0, 1.68), (2.45, 10.6, 2.75), (0, 0), hubs, small=.14); return ob

if __name__ == '__main__':
    for name, f, tgt, dist in (('traffic_sedan', sedan, (0, 0, .62), 7.6), ('traffic_taxi', lambda m: sedan(m, True), (0, 0, .68), 7.8), ('traffic_van', van, (0, 0, 1.0), 9), ('traffic_bus', bus, (0, 0, 1.35), 17)):
        if [a for a in sys.argv[1:] if a.startswith('traffic')] and name not in sys.argv: continue
        nx.reset(); m = f(nx.Model(name)); print(name, 'tris', m.tris(0), 'lod1', m.tris(1), 'lod2', m.tris(2))
        if 'x' in sys.argv: m.export('vehicles', ao_dist=.7, ao_rays=24)
        show(name, 'final' in sys.argv, ((40, 13),) if 'final' in sys.argv else ((40, 13), (148, 16)), tgt, dist, (900, 560))
