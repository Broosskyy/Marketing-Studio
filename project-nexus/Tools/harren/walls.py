"""Walls with real openings, for buildings that can be entered, and small shared parts."""
from houses import *
def bx(m, mat, sx, sy, sz, at=(0, 0, 0), yaw=0, M=None, sides='nswetb', pitch=0, roll=0): block(m, mat, sx, sy, sz, (0, 0, 0), (np.eye(4) if M is None else M) @ T(at, yaw, 1, pitch, roll), sides)
def bcol(cols, name, size, at, M=None, yaw=0):
    M = np.eye(4) if M is None else M; p = (M @ np.r_[np.asarray(at, float), 1])[:3]; cols is not None and cols.append(box_col(name, size, p, yaw+math.degrees(math.atan2(M[0, 2], M[2, 2]))))
def wallm(m, mat, M, w, h, t=.5, holes=(), cols=None, y0=0., inner=None, cell=1.3, trim=TR, name='wall', back=True, glass=True, x0=None, frame=TI, ring=.16):
    """Wall in the plane z = 0 of M, outside towards +z, inside at -t. holes: (x, y, w, h, kind) with kind door, win, arch (round top, open), lancet (pointed window)."""
    lv = m.lv; a, b = -w/2, w/2; inner = inner or mat
    if cols is not None:
        ds = sorted([q for q in holes if q[4] in ('door', 'arch')], key=lambda q: q[0]); x = a
        for q in ds+[None]:
            e = b if q is None else q[0]-q[2]/2; e-x > .02 and bcol(cols, name, (e-x, h-y0, t), ((e+x)/2, (h+y0)/2, -t/2), M)
            if q is not None: x = q[0]+q[2]/2; top = q[1]+q[3]; h-top > .05 and bcol(cols, name, (q[2], h-top, t), (q[0], (h+top)/2, -t/2), M)
    if lv == 2:
        face(m, mat, M, a, y0, b, h)
        for q in holes: (pane(m, M, q[0], q[1], q[2], q[3], .04) if q[4] in ('win', 'lancet') else face(m, 'harren_plank_dark', M, q[0]-q[2]/2, q[1], q[0]+q[2]/2, q[1]+q[3]*.9, .04))
        return
    cut = lambda lo, hi, es: sorted({round(v, 4) for v in [lo, hi]+[e for e in es if lo < e < hi]}); X = cut(a, b, [q[0]+s*q[2]/2 for q in holes for s in (-1, 1)]); Y_ = cut(y0, h, [v for q in holes for v in (q[1], q[1]+q[3])])
    def fine(L, c): return [v for i in range(len(L)-1) for v in np.linspace(L[i], L[i+1], max(1, int(round((L[i+1]-L[i])/c)))+1)[:-1]]+[L[-1]]
    c = cell*(1 if lv == 0 else 2.2); X, Y_ = np.array(fine(X, c)), np.array(fine(Y_, c)); i, j = np.meshgrid(np.arange(len(X)-1), np.arange(len(Y_)-1)); cx, cy = (X[i]+X[i+1])/2, (Y_[j]+Y_[j+1])/2; solid = np.ones(cx.shape, bool)
    for q in holes: solid &= ~((np.abs(cx-q[0]) < q[2]/2) & (cy > q[1]) & (cy < q[1]+q[3]))
    k = (j*len(X)+i)[solid]; f = np.concatenate([np.stack([k, k+1, k+len(X)+1], 1), np.stack([k, k+len(X)+1, k+len(X)], 1)]); P, Q = np.meshgrid(X, Y_); v = np.stack([P.ravel(), Q.ravel(), 0*P.ravel()], 1); used = np.unique(f); mp = np.zeros(len(v), int); mp[used] = np.arange(len(used)); f = mp[f]; v = v[used]; o = m.rng.random(2)*3
    m.add(mat, Mesh(v, f, np.tile([0, 0, 1.], (len(v), 1)), v[:, :2]+o), M)
    if back: m.add(inner, Mesh(v-[0, 0, t], f, np.tile([0, 0, -1.], (len(v), 1)), v[:, :2]+o), M)
    for s in (-1, 1): m.add(mat, quad((s*w/2, y0, 0), (s*w/2, y0, -t), (s*w/2, h, -t), (s*w/2, h, 0), [[0, y0], [t, y0], [t, h], [0, h]]).flatn((s, 0, 0)), M)
    m.add(mat, quad((a, h, 0), (b, h, 0), (b, h, -t), (a, h, -t), [[a, 0], [b, 0], [b, t], [a, t]]).flatn((0, 1, 0)), M)
    for (x, y, ww, hh, kind) in holes:
        r = ww/2; arc = kind in ('arch', 'lancet', 'door') and kind != 'door'
        if arc:
            n = 7 if lv == 0 else 4; rise = r*(1.0 if kind == 'arch' else 1.45)
            if kind == 'arch': an = np.linspace(0, pi/2, n+1); px, py = np.cos(an)*r, np.sin(an)*r
            else: R_ = (r*r+rise*rise)/(2*r); an = np.linspace(0, math.atan2(rise, R_-r), n+1); px, py = r-R_+np.cos(an)*R_, np.sin(an)*R_
            top = y+hh-rise; pr = np.stack([px, top+py], 1); prof = np.concatenate([[(r, y)], pr, (pr*[-1, 1])[::-1][1:], [(-r, y)]])+[x, 0]
            for s in (1, -1):
                for z, nz, mt in ((0, 1, mat), (-t, -1, inner)):
                    V = [(x+s*r, y+hh, z)]+[(x+s*p, q, z) for p, q in pr]; m.add(mt, Mesh(V, [[0, k, k+1] for k in range(1, len(V)-1)], [(0, 0, nz)]*len(V), [(p[0], p[1]) for p in V]), M)
        else: prof = np.array([(r, y), (r, y+hh), (-r, y+hh), (-r, y)])+[x, 0]
        if kind in ('win', 'lancet'): prof = np.concatenate([prof, prof[:1]])
        for k in range(len(prof)-1):
            p, q = prof[k], prof[k+1]; d = q-p; L = np.linalg.norm(d)
            if L < 1e-6: continue
            n_ = np.array([-d[1], d[0], 0])/L; m.add(mat, quad((*p, 0), (*q, 0), (*q, -t), (*p, -t), [[0, 0], [L, 0], [L, t], [0, t]]).flatn(n_), M)
            if ring and trim:   # frame of cut stones around the opening
                e = -n_[:2]*ring; z = .06; A, B, C, D = (*p, z), (*q, z), (*(q+e), z), (*(p+e), z); m.add(trim, quad(A, B, C, D, [[0, 0], [L, 0], [L, ring], [0, ring]]).flatn((0, 0, 1)), M); lv == 0 and (m.add(trim, quad(D, C, (*(q+e), 0), (*(p+e), 0), [[0, 0], [L, 0], [L, z], [0, z]]).flatn(-n_), M), m.add(trim, quad(A, B, (*q, 0), (*p, 0), [[0, 0], [L, 0], [L, z], [0, z]]).flatn(n_), M))
        if kind in ('win', 'lancet'):
            if lv == 1 and glass: pane(m, M, x, y, ww, hh*(1 if kind == 'win' else .86), -.12)
            else: F = M @ T((0, 0, -t*.45)); nx, ny = max(2, round(ww/.42)), max(2, round(hh/.55)); [bar(m, frame, F, (x-r+ww*k/nx, y), (x-r+ww*k/nx, y+hh-(0 if kind == 'win' else abs(k/nx-.5)*2*r*1.1)), .05, .05, -.02, False) for k in range(1, nx)]; [bar(m, frame, F, (x-r, y+hh*k/ny), (x+r, y+hh*k/ny), .045, .05, -.02, False) for k in range(1, ny) if kind == 'win' or k/ny < .72]; [bar(m, frame, F @ T(yaw=180), (-x-r+ww*k/nx, y), (-x-r+ww*k/nx, y+hh-(0 if kind == 'win' else abs(k/nx-.5)*2*r*1.1)), .05, .05, -.02, False) for k in range(1, nx)]
def flatn(s, n): s.n = np.tile(np.asarray(n, float)/np.linalg.norm(n), (len(s.v), 1)); return s
Mesh.flatn = flatn
def floor(m, mat, w, d, y, at=(0, 0), M=None, cell=1.4, up=1):
    """Level surface, in cells so that corners get dark."""
    n = max(1, int(w/cell)), max(1, int(d/cell)); n = (1, 1) if m.lv == 2 else n; X, Z = np.meshgrid(np.linspace(-w/2, w/2, n[0]+1)+at[0], np.linspace(-d/2, d/2, n[1]+1)+at[1]); m.add(mat, up_grid(X, 0*X+y, Z, np.stack([X, Z], 2), up), M)
def leaf(m, M, w, h, open_=100, mat='harren_plank_dark', hinge=-1):
    """Door leaf that stands open, inside the wall."""
    F = M @ T((hinge*w/2, 0, -.30)) @ T(yaw=-hinge*open_) @ T((-hinge*w/2, 0, 0)); bx(m, mat, w, h, .07, M=F)
    if m.lv == 0: [bx(m, IR, w*.8, .06, .09, (0, h*q, 0), M=F) for q in (.2, .75)]
def lampion(m, M, s=1., lit='harren_lamp'):
    """Lantern, hangs from its origin."""
    if m.lv == 2: bx(m, lit, .2*s, .3*s, .2*s, (0, -.42*s, 0), M=M); return
    bx(m, lit, .15*s, .25*s, .15*s, (0, -.41*s, 0), M=M); m.add(IR, lathe([(.17*s, 0), (.13*s, .06*s), (.03*s, .15*s)], 4).at(0, -.15*s, 0, 45), M); bx(m, IR, .22*s, .03*s, .22*s, (0, -.45*s, 0), M=M); m.lv == 0 and [bx(m, IR, .018*s, .28*s, .018*s, (a*.09*s, -.43*s, b*.09*s), M=M) for a in (-1, 1) for b in (-1, 1)]
def barrel(m, M, r=.32, h=.9):
    s = (12, 8, 6)[m.lv]; m.add(PK, lathe([(r*.84, 0), (r*.97, h*.22), (r, h*.5), (r*.97, h*.78), (r*.84, h)], s), M); m.add('harren_plank_dark', lathe([(r*.80, h-.03), (.001, h-.03)], s), M)
    if m.lv == 0: [m.add(IR, lathe([(r*q+.012, h*y-.025), (r*q+.012, h*y+.025)], s), M) for y, q in ((.12, .92), (.30, .985), (.70, .985), (.88, .92))]
def crate(m, M, s=.55, fill=None):
    if fill is None or m.lv == 2: bx(m, PK, s, s*.7, s, M=M); return
    [bx(m, PK, s, s*.5, .03, (0, 0, q*s/2), M=M) for q in (-1, 1)]; [bx(m, PK, .03, s*.5, s, (q*s/2, 0, 0), M=M) for q in (-1, 1)]; heap(m, fill, M @ T((0, s*.36, 0)), s*.45, s*.45, .10, .055 if fill != 'harren_bread' else .075)
def heap(m, mat, M, a, b, h, r, n=None):
    """Fruit, loaves and other small round goods."""
    rng = m.rng
    if m.lv == 2: bx(m, mat, a*2, h, b*2, M=M); return
    n = n or int(a*b*4/(r*r*2.9)); n = n if m.lv == 0 else n//2; k = int(math.sqrt(n*a/b))+1; o = ico(1 if m.lv == 0 and r > .05 else 0); P = []
    for i in range(n): u, v = (i % k+.5)/k*2-1, (i//k+.5)/max(1, math.ceil(n/k))*2-1; P.append((u*(a-r)+rng.normal(0, r*.2), h*(1-u*u)*(1-v*v)+rng.uniform(0, r*.3), v*(b-r)+rng.normal(0, r*.2)))
    q = many(o, [T(p, rng.random()*360, np.array([1, .85, 1])*r*rng.uniform(.88, 1.12)*(1 if m.lv == 0 else 1.35)) for p in P]); q.c[:, 1] = 0; q.c[:, 2] = np.repeat(rng.random(len(P)), len(o.v)); m.add(mat, q, M)
def table(m, M, w=1.9, d=.8, h=.76, cols=None):
    bx(m, PK, w, .07, d, (0, h-.07, 0), M=M); m.lv < 2 and [bx(m, 'harren_timber_dark', .09, h-.07, .09, (a*(w/2-.15), 0, b*(d/2-.1)), M=M) for a in (-1, 1) for b in (-1, 1)]; bcol(cols, 'table', (w, h, d), (0, h/2, 0), M)
def bench(m, M, w=1.8, h=.45, back=False, cols=None):
    bx(m, PK, w, .06, .34, (0, h-.06, 0), M=M); m.lv < 2 and [bx(m, 'harren_timber_dark', .08, h-.06, .28, (a*(w/2-.2), 0, 0), M=M) for a in (-1, 1)]; back and (bx(m, PK, w, .28, .05, (0, h+.18, -.17), M=M), m.lv < 2 and [bx(m, 'harren_timber_dark', .07, h+.48, .06, (a*(w/2-.2), 0, -.2), M=M) for a in (-1, 1)]); bcol(cols, 'bench', (w, h, .34), (0, h/2, 0), M)
def stairs(m, mat, M, w, n, rise=.17, run=.30, cols=None, base=True):
    """Steps that climb along +z. The collider is a ramp."""
    for k in range(n): bx(m, mat, w, rise*(k+1) if base else rise, run, (0, 0 if base else rise*k, run*(k+.5)), M=M, sides='nswet' if base else 'nswetb')
    if cols is not None: H, L = n*rise, n*run; v = [(-w/2, 0, -.15), (w/2, 0, -.15), (w/2, H, L-run*.5), (-w/2, H, L-run*.5), (-w/2, H, L), (w/2, H, L), (-w/2, 0, L), (w/2, 0, L)]; q = Mesh(v, [[0, 1, 2], [0, 2, 3], [3, 2, 5], [3, 5, 4], [0, 7, 1], [0, 6, 7], [6, 4, 5], [6, 5, 7], [0, 3, 4], [0, 4, 6], [1, 5, 2], [1, 7, 5]]).flat(); q = q.at(M=M); cols.append(mesh_col('stairs', q, True))
def out(name, fn, rays=40, dist=2.6, floor=True, **k):
    """Builds a thing in three levels and writes it. fn(m, cols)."""
    L = []; C = []
    for lv in range(3): m = Lod(lv); m.rng = R(len(name)*31+lv); fn(m, C if lv == 0 else None, **k); L.append(m)
    write(name, L, C, rays=rays, dist=dist, floor=floor)
