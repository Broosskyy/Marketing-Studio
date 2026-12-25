"""Height and wonder: floating islands, stepping stones in the air, the great ring gate, crystals, the falls of the castle rock."""
from walls import *
CR, CB, CG = 'crystal_glow', 'crystal_glow_blue', 'crystal_glow_gold'
GO, S_ = 'harren_gilt', 'harren_stone_big'
def shard(l, r, seed=0, n=6):
    """One crystal, standing: six sides, the tip a little off the middle."""
    g = R(seed); a = np.arange(n)*2*pi/n+g.random()*2; q = 1+g.normal(0, .10, n); lo = np.stack([np.cos(a)*r*.80*q, 0*a-.1*l, np.sin(a)*r*.80*q], 1); up = np.stack([np.cos(a)*r*q, l*(.72+.07*np.cos(a+seed)), np.sin(a)*r*q], 1); t = np.array([[r*.25, l, r*.1]]); V_ = np.concatenate([lo, up, t]); f = []
    for i in range(n): j = (i+1) % n; f += [[i, n+i, n+j], [i, n+j, j], [n+i, 2*n, n+j]]
    m = Mesh(V_, f); c = np.ones((len(V_), 4), np.float32); c[:, 0] = np.r_[np.full(n, .45), np.ones(n+1)]; c[:, 1] = np.r_[np.zeros(n), np.full(n, .12), .7]; m.c = c; m = m.flat(); m.uv = np.stack([m.v[:, 0]+m.v[:, 2], m.v[:, 1]], 1).astype(np.float32); return m
def cluster(m, cols, seed, n, l, mat=CR, small=None):
    g = R(seed); k = n if m.lv == 0 else max(3, int(n*.6)) if m.lv == 1 else 3
    for i in range(k): a = i*2.4+g.random(); d = 0 if i == 0 else (.25+.5*g.random())*l*.55; le = l*(1 if i == 0 else g.uniform(.32, .75)); m.add((small or mat) if i % 3 == 2 else mat, shard(le, le*.17+.02, seed*10+i, 6 if m.lv < 2 else 4), T((math.cos(a)*d, -.05, math.sin(a)*d), -math.degrees(a)+90, 1, (0 if i == 0 else g.uniform(16, 42))+g.normal(0, 4)))
    m.lv < 2 and [m.add('harren_rock', Mesh(ico(1).v*[l*.16, l*.09, l*.13], ico(1).f), T((math.cos(q)*l*.42, 0, math.sin(q)*l*.42), q*57)) for q in (g.random(5)*6.28)]; l > .9 and bcol(cols, 'crystal', (l*.42, l*.8, l*.42), (0, l*.38, 0))
SHAPE = {4: (1.22, .84, .05), 6: (1.45, .70, .06), 7: (.9, 1.1, .16), 8: (1.0, 1.0, .22)}   # by seed: length, width, lobes of the outline; the islands 1..3 stay round, things stand on them
def isle_top(seed, R_, x, z):
    """Height of the grass on an island and the distance of its rim in this direction."""
    a = np.arctan2(z, x); rim = R_*(.86+.42*(nfbm(np.cos(a)*1.1+seed*3.1, np.sin(a)*1.1+seed, 0, 3, 40+seed)-.5)*2*.8); ex, ez, lo = SHAPE.get(seed, (1, 1, 0)); rim = rim/np.hypot(np.cos(a)/ex, np.sin(a)/ez)*(1+lo*np.cos(3*a+seed)); q = np.hypot(x, z)/rim; return R_*.10*(nfbm(np.asarray(x)/R_*1.3+seed, np.asarray(z)/R_*1.3, 0, 3, 50+seed)-.5)*2*np.clip(1.25-q, 0, 1)+R_*.035*np.clip(1-q, 0, 1)-.10*R_*np.clip((q-.90)/.10, 0, 1)**2, rim
def isle(name, seed, R_, H, falls=(), glow=CR, pr=.72, split=1.1, lean=.18, dry=.35):
    """Grass above, torn rock below that runs out in several points, crystals in the cracks, water over the edge."""
    L = []; C = []
    for lv in range(3):
        m = Lod(lv); m.rng = R(seed*7+lv); n = (72, 36, 16)[lv]; ra = (12, 7, 3)[lv]; rb = (16, 9, 4)[lv]; n, ra, rb = (n, ra, rb) if R_ > 5 else ((30, 18, 10)[lv], (4, 3, 2)[lv], (9, 6, 3)[lv]); n, ra, rb = ((116, 50, 20)[lv], (18, 9, 4)[lv], (24, 11, 5)[lv]) if R_ > 30 else (n, ra, rb); fw = .27*R_; a = np.linspace(0, 2*pi, n+1); cs, sn = np.cos(a), np.sin(a)
        def fin(X, Yy, Z, nrm, wood):
            c = np.ones(X.shape+(4,), np.float32); c[..., 0] = wood[0]; c[..., 1] = wood[1]; c[..., 2] = dry; c[..., 3] = 0; i = np.arange(X.shape[0]-1)[:, None]*X.shape[1]+np.arange(X.shape[1]-1); w = X.shape[1]; f = np.concatenate([np.stack([i, i+1, i+w+1], 2).reshape(-1, 3), np.stack([i, i+w+1, i+w], 2).reshape(-1, 3)]); v = np.stack([X, Yy, Z], 2).reshape(-1, 3); me = Mesh(v, f, None, np.full((len(v), 2), -1.)); N = me.n.reshape(X.shape+(3,)); N[:, 0] = N[:, -1] = (N[:, 0]+N[:, -1])/2; N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); sg = np.sign((N*nrm).sum()) or 1; N = N*sg; f = f if sg > 0 else f[:, ::-1]; me = Mesh(v, f, N.reshape(-1, 3), np.full((len(v), 2), -1.), c.reshape(-1, 4)); p, q_, r_ = (v[f[:, k_]] for k_ in range(3)); bad = (np.cross(q_-p, r_-p)*me.n[f].sum(1)).sum(1) <= 0; x = Mesh(me.v, f[bad], me.n, me.uv, me.c); me.f = f[~bad]; return join([me, x.flat()]) if bad.any() else me
        _, rim = isle_top(seed, R_, cs, sn); q = np.linspace(0, 1, ra+1)[:, None]**.8; X, Z = q*rim*cs, q*rim*sn; Yt, _ = isle_top(seed, R_, X, Z)
        for fa in falls: d = np.abs((a-fa+pi) % (2*pi)-pi)*rim; Yt = Yt-np.where(q > .35, 1, 0)*np.clip(fw/2+.7-d[None], 0, 1)*.45
        top = fin(X, Yt, Z, np.array([0, 1., 0]), (np.ones(X.shape), np.zeros(X.shape)))
        t = np.linspace(0, 1, rb+1)[:, None]; g1 = nfbm(cs*2.2+seed, sn*2.2, 0, 3, 60+seed); deep = H*(.45+split*np.clip((g1-.32)*2.0, 0, 1)); k = (1-t**1.15)**pr*(1+.10*np.sin(t*21+g1*9)*(1-t)*np.clip(t*7, 0, 1)*(lv < 2)); nz = nfbm(cs*3.3+t*2.1, sn*3.3+seed, t*3., 3, 70+seed)-.5; rr = rim*k*(1+.42*nz*np.sin(np.pi*np.clip(t*1.1, 0, 1))); Xb, Zb = rr*cs, rr*sn; off = (lean*R_*t**2, -.66*lean*R_*t**2); Yb = Yt[-1]-deep*t**1.05; Yb[-1] = (Yt[-1]-deep).mean(); Xb = Xb+off[0]; Zb = Zb+off[1]; bot = fin(Xb, Yb, Zb, np.stack([cs*np.ones(Xb.shape), 0*Xb, sn*np.ones(Xb.shape)], 2), (np.clip(.95-.5*t, .4, 1)*np.ones(Xb.shape), np.zeros(Xb.shape)))
        m.add('harren_ground', top); m.add('harren_ground', bot)
        g = R(seed+90)
        for i in range((9, 6, 3)[lv]): j = g.integers(0, n); u = int(rb*g.uniform(.25, .8)); p = np.array([Xb[u, j], Yb[u, j], Zb[u, j]]); l = R_*g.uniform(.10, .26); m.add((glow, CB)[i % 3 == 2], shard(l, l*.17, seed+i, 6 if lv < 2 else 4), T(tuple(p*[.96, 1, .96]), -math.degrees(a[j])+90, 1, 130+g.normal(0, 18)))
        for s, fa in enumerate(falls): j = int(np.argmin(np.abs((a-fa+pi) % (2*pi)-pi))); M = T((X[-1, j]*.985, Yt[-1, j]+.30, Z[-1, j]*.985), 90-math.degrees(fa)); fall(m, M, fw, 1.2, R_*2.3, end=.15, seed=s, foam=.75); mist(m, M @ T((0, -R_*2.15, 1.6)), fw*1.1, fw*2.6, .38, 3); mist(m, M @ T((0, -R_*1.5, 1.4)), fw*.7, fw*1.9, .28, 2); m.add('harren_water', grid_mesh(*(lambda A, B: (A, 0*A+Yt[-1, j]+.32, B))(*np.meshgrid(np.array([-.5, .5])*fw, np.linspace(-R_*.42, .05, 5))), None), T((X[-1, j]*.985, 0, Z[-1, j]*.985), 90-math.degrees(fa)))
        L.append(m)
        if lv == 0: C = [mesh_col('isle', join([Mesh(q_.v, q_.f, q_.n) for q_ in (top, bot)]))]
    write(name, L, C, rays=0, keepc=True, base='terrain')
def fall(m, M, w, out_, h, end=1., seed=0, foam=.5):
    """Sheet of water that leaves an edge towards +z of M and falls h metres. end: opacity at the bottom, 0 blows away."""
    n = (18, 9, 4)[m.lv]; t = np.linspace(0, 1, n+1); y = -h*t**1.6; z = out_*t**.8
    for k in range((3, 2, 1)[m.lv]):
        x = np.linspace(-1, 1, (7, 4, 2)[m.lv]); X, Tt = np.meshgrid(x, t); Yy = np.interp(Tt, t, y); W = w/2*(1+.25*Tt)*(1-.22*k); Z = np.interp(Tt, t, z)+k*.28+.12*np.cos(X*3); g = grid_mesh(X*W, Yy, Z, np.stack([X*W+k*3, -Yy], 2)); c = np.ones((len(g.v), 4), np.float32); c[:, 0] = np.clip(foam+.5*Tt.ravel(), 0, 1); c[:, 1] = 0; c[:, 2] = (seed*.31+k*.37) % 1; e = np.clip((1-np.abs(X.ravel()))*4+(.25 if m.lv == 2 else .0), 0, 1); c[:, 3] = e*(1-(1-end)*Tt.ravel()**.8)*(1 if k == 0 else .7); g.c = c; g.n = np.tile([0, .2, 1.], (len(g.v), 1)).astype(np.float32); g.n /= np.linalg.norm(g.n, axis=1, keepdims=True); m.add('harren_fall', g, M)
def mist(m, M, r, h, a=.6, n=5):
    for k in range(n if m.lv < 2 else 2): q = grid_mesh(*(lambda X, Y_: (X*r, Y_*h-h*.18, 0*X))(*np.meshgrid([-1., 0, 1.], [0., .5, 1.])), np.stack(np.meshgrid([0, .5, 1.], [0, .5, 1.]), 2)); q.c = np.tile(np.array([1, .5, .3*k % 1, a], np.float32), (len(q.v), 1)); q.n = np.tile([0, 1., 0], (len(q.v), 1)).astype(np.float32); m.add('harren_fall', q, M @ T((0, 0, (k-2)*.3), k*180/n))
# ---------------------------------------------------------------- ring gate
def arc(r0, r1, z0, z1, a0, a1, n, sides='oifb', ends=True):
    """Piece of a ring round the z axis, flat faces, uv in metres. o outside, i inside, f front (+z), b back."""
    a = np.linspace(a0, a1, n+1); P = lambda r, z: np.stack([np.sin(a)*r, np.cos(a)*r, np.full(n+1, z)], 1); nr = np.stack([np.sin(a), np.cos(a), 0*a], 1); out_ = []
    def sheet(A, B, N, ua, vb): v = np.concatenate([A, B]); i = np.arange(n); f = np.concatenate([np.stack([i, i+1, i+n+2], 1), np.stack([i, i+n+2, i+n+1], 1)]); out_.append(Mesh(v, f, np.concatenate([N, N]), np.concatenate([np.stack([ua, 0*ua], 1), np.stack([ua, 0*ua+vb], 1)])))
    'o' in sides and sheet(P(r1, z0), P(r1, z1), nr, a*r1, z1-z0); 'i' in sides and sheet(P(r0, z0), P(r0, z1), -nr, a*r0, z1-z0); 'f' in sides and sheet(P(r0, z1), P(r1, z1), 0*nr+[0, 0, 1], a*r1, r1-r0); 'b' in sides and sheet(P(r0, z0), P(r1, z0), 0*nr-[0, 0, 1], a*r1, r1-r0)
    for e, s in ((0, -1), (-1, 1)) if ends else (): c = np.array([math.cos(a[e]), -math.sin(a[e]), 0])*s; v = np.array([P(r0, z0)[e], P(r1, z0)[e], P(r1, z1)[e], P(r0, z1)[e]]); out_.append(Mesh(v, [[0, 1, 2], [0, 2, 3]], np.tile(c, (4, 1)), [[0, 0], [r1-r0, 0], [r1-r0, z1-z0], [0, z1-z0]]))
    return join(out_)
def ring_gate(m, cols):
    """The old ring over the post station, 30 m high, older than the kingdom. Broken at two places, the pieces still hang in the air. Origin on the ground below its middle, front +z."""
    lv = m.lv; C = T((0, 11.4, 0)); K = 24; d = 2*pi/K; n = (4, 2, 1)[lv]; g = R(4); broken = {4: 1.7, 5: 3.1, 17: 1.4}
    for k in range(K):
        a0, a1 = k*d+.012, (k+1)*d-.012; o = broken.get(k, 0); mid = (a0+a1)/2; M = C @ T((math.sin(mid)*o, math.cos(mid)*o, (.5 if o else 0)), 0, 1, 0, 0) @ (T((0, 0, 0), 0, 1, 6*(o > 0), 5*(o > 0)))
        dd = .10 if k % 2 else 0; m.add(S_, arc(12.6, 14.9+dd, -1.15-dd, 1.15+dd, a0, a1, n), M); m.add('harren_trim', arc(12.3, 12.62, -.8, .8, a0+.01, a1-.01, n), M)
        if lv < 2:
            for z0, z1 in ((1.15, 1.34), (-1.34, -1.15)): m.add(GO, arc(14.35, 14.62, z0-dd*(z0 < 0)+dd*(z0 > 0)-.02, z1+dd*(z1 > 0)-dd*(z1 < 0), a0, a1, n, 'oif' if z0 > 0 else 'oib', False), M); m.add(GO, arc(12.75, 12.9, z0-.02, z1, a0, a1, n, 'oif' if z0 > 0 else 'oib', False), M)
        for z0, z1, s in ((1.10+dd, 1.22+dd, 'oif'), (-1.22-dd, -1.10-dd, 'oib')): m.add(CG if k % 3 else CB, arc(13.45, 13.78, z0, z1, a0+.06, a1-.06, n, s), M)
        m.add(CG, arc(12.2, 12.32, -.22, .22, a0, a1, n, 'ifb', False), M)
        if k % 2 == 0: m.add(S_, arc(14.9, 16.1 if k % 4 else 17.0, -.75, .75, mid-.075, mid+.075, 1), M); lv < 2 and m.add(GO, arc(16.1 if k % 4 else 17.0, 16.25 if k % 4 else 17.2, -.8, .8, mid-.08, mid+.08, 1), M); k % 4 == 0 and m.add(CB, shard(1.5, .3, k), M @ T((math.sin(mid)*17.3, math.cos(mid)*17.3, 0), 0, 1, 0, -math.degrees(mid)))
        if cols is not None: r_ = 13.7+o; q = (C @ np.r_[math.sin(mid)*r_, math.cos(mid)*r_, 0, 1])[:3]; v = arc(12.3, 15., -1.25, 1.25, a0, a1, 1); q[1] > -1.5 and cols.append(mesh_col('ring', v.at(M=M), True))
    for k, (a, w) in enumerate(((.62, .30), (1.35, .16), (4.35, .34), (5.2, .14), (2.35, .18))): m.add(S_, arc(18.6+k*.3, 19.7+k*.3, -.6, .6, a, a+w, n), C); m.add(GO, arc(18.4+k*.3, 18.62+k*.3, -.64, .64, a, a+w, n, 'oifb', False), C); m.add(CG, arc(19.0+k*.3, 19.2+k*.3, .55, .66, a+.03, a+w-.03, n, 'oif'), C)
    v = grid_mesh(*(lambda A, B: (np.sin(A)*B*12.3, np.cos(A)*B*12.3, 0*A))(*np.meshgrid(np.linspace(0, 2*pi, (49, 25, 13)[lv]), np.linspace(.02, 1, (6, 4, 3)[lv]))), None); v.uv = (v.v[:, :2]/12.3).astype(np.float32); v.n = np.tile([0, 0, 1.], (len(v.v), 1)).astype(np.float32); v.v = v.v[:]; v.c = np.tile(np.array([1, 1, .5, .8], np.float32), (len(v.v), 1)); keep = v.v[:, 1] > -11.6; v.f = v.f[keep[v.f].all(1)]; m.add('harren_fall', v, C)
    for y, w, dp in ((-.55, 17.5, 9.), (-.30, 15.5, 7.4)): bx(m, ST, w, .42, dp, (0, y, 0)); bcol(cols, 'step', (w, .42, dp), (0, y+.21, 0))
    floor(m, 'harren_flag', 15.3, 7.2, .125)
    for s in (-1, 1):   # the two feet
        bx(m, S_, 4.4, 3.4, 4.6, (s*9.4, -.6, 0)); bx(m, 'harren_trim', 4.8, .4, 5., (s*9.4, 2.8, 0)); bx(m, S_, 3.0, 2.6, 3.6, (s*10.4, 3.2, 0)); bx(m, 'harren_trim', 3.4, .35, 4.0, (s*10.4, 5.8, 0)); bcol(cols, 'foot', (4.6, 3.9, 4.8), (s*9.4, 1.2, 0)); bcol(cols, 'foot', (3.2, 3.2, 3.8), (s*10.4, 4.6, 0)); lv < 2 and [bx(m, GO, .5, 1.7, .08, (s*9.4, .5, q*2.32)) for q in (-1, 1)]; [m.add(CG, shard(1.1, .2, 5+s), T((s*9.4, .8, q*2.42)))for q in (-1, 1)]
    if lv < 2: g = R(9); [m.add('harren_rock', Mesh(ico(1).v*g.uniform(.5, 1.2, 3), ico(1).f), T((x, -.2, z), k*50)) for k, (x, z) in enumerate(((-13.4, 2.6), (13.2, -2.4), (-12.6, -3.0), (12.9, 3.0)))]; [m.add('harren_ivy', tuft(m, 'l', np.stack([g.normal(s*10.6, .9, 40), g.uniform(0, 5, 40), np.full(40, 2.35)], 1), .5)) for s in (-1, 1)] if lv == 0 else None
def ruin_arch(m, cols):
    """What is left of a small temple: two arches on columns, one fallen."""
    n = (16, 10, 6)[m.lv]
    for k, x in enumerate((-2.4, 0, 2.4)): m.add('harren_trim', lathe([(.55, -.4), (.55, .2), (.40, .35), (.34, .45), (.31, 3.1), (.50, 3.4), (.52, 3.6), (.01, 3.6)], n), T((x, 0, 0))); bcol(cols, 'column', (.7, 3.8, .7), (x, 1.7, 0))
    for x in (-1.2, 1.2): m.add(S_, arc(.95, 1.5, -.4, .4, -pi/2, pi/2 if x < 0 else .5, (10, 6, 4)[m.lv]), T((x, 3.6, 0)))
    m.add('harren_trim', lathe([(.36, 0), (.33, 2.2), (.01, 2.2)], n).at(M=T((0, 0, 0), 30, 1, 90)), T((1.0, .25, 1.9))); bcol(cols, 'column', (.7, .7, 2.2), (1.5, .3, 2.8), None, 30); bx(m, S_, 1.0, .5, .8, (-1.6, -.05, 1.7), 25); bcol(cols, 'stone', (1., .5, .8), (-1.6, .2, 1.7), None, 25)
# ---------------------------------------------------------------- falls of the castle rock
def falls(m, cols):
    """Water of the rock in local metres: +z leads away from the castle, y is the height of the country. Outlet, upper stream, fall, pool, fall, basin."""
    Y(0, 0); F = FALLS; lv = m.lv; seg = (24, 14, 8)[lv]
    def pool(cz, y, rx, rz): q = lathe([(1, 0), (.55, 0), (.001, 0)], seg); q.v = q.v*[rx, 1, rz]+[0, y, cz]; q.v = q.v.astype(np.float32); q.n = np.tile([0, 1., 0], (len(q.v), 1)).astype(np.float32); m.add('harren_water', q)
    X, Z = np.meshgrid(np.array([-1., 0, 1.]), np.linspace(29.6, F['lip'], 7)); X = X*(3.2+3.0*smooth(34, 45, Z)); m.add('harren_water', up_grid(X, 0*X+F['y0'], Z, np.stack([X, Z], 2)))
    pool(F['ledge'], F['y1'], 10.9, 5.7); pool(F['basin'], F['y2'], 13.8, 10.5)
    fall(m, T((0, F['y0']+.04, F['lip']-.2)), 11.0, 1.6, F['y0']-F['y1']+.3, seed=1, foam=.45); fall(m, T((7.4, F['y0']-3.5, F['lip']+.9), 6), 1.8, .7, F['y0']-F['y1']-3.2, seed=2, end=.7); fall(m, T((-7.2, F['y0']-6, F['lip']+.9), -8), 1.5, .6, F['y0']-F['y1']-5.7, seed=5, end=.7)
    fall(m, T((0, F['y1']+.04, F['lip2']-.2)), 14.5, 1.5, F['y1']-F['y2']+.3, seed=3, foam=.45); fall(m, T((9.4, F['y1']-.3, F['lip2']+.3), 8), 2.0, .7, F['y1']-F['y2'], seed=4, end=.8)
    mist(m, T((0, F['y1'], F['lip']+3.2)), 10, 9, .75); mist(m, T((0, F['y2'], F['lip2']+3.6)), 15, 13, .9); mist(m, T((0, F['y2'], F['basin']+4)), 16, 6, .45, 3)
    E = T((0, F['y0']-.9, 30.3)); wallm(m, S_, E, 6.4, 5.2, 1.2, [(0, 0, 3.4, 3.2, 'arch')], None, ring=.4); face(m, 'harren_iron', E @ T((0, 0, -1.1)), -1.8, 0, 1.8, 3.4)
    lv < 2 and [bx(m, 'harren_iron', .09, 3.2, .09, (x, 0, -.5), M=E) for x in np.linspace(-1.4, 1.4, 6)]; bcol(cols, 'outlet', (6.4, 6, 1.4), (0, F['y0']+1.6, 29.7))
    # the brook down to the river
    b = BROOK; s = np.arange(0, b['line'].L+.1, (2.5, 4, 8)[lv]); P = np.array([b['line'].at(q) for q in s]); D = np.array([b['line'].dir(q) for q in s]); N = np.stack([D[:, 1], -D[:, 0]], 1); o = np.array([-2.4, 0, 2.4]); A = P[:, None]+N[:, None]*o[None, :, None]; Q = (A-CH) @ rot(FALLYAW); y = np.repeat(np.interp(s, b['line'].s, b['y'])[:, None], 3, 1); m.add('harren_water', up_grid(Q[..., 0], y, Q[..., 1], np.stack([Q[..., 0], Q[..., 1]], 2)))
ISLES = [('isle_a', 1, 13., 8.5, (.5,), CG, .42, .9, .06), ('isle_b', 2, 16., 21., (3.9, 1.2), CR), ('isle_c', 3, 14.5, 27., (5.0,), CB, 1.25, .5, .34), ('isle_d', 4, 40., 40., (4.62, 3.3), CR, .60, 1.2, .10), ('isle_e', 6, 21., 13., (4.9,), CB, .50, 1.5, -.12), ('isle_f', 7, 8.5, 24., (4.2,), CR, 1.0, .35, -.30), ('isle_g', 8, 24., 24., (4.5, 2.2), CG, .85, 1.6, .02),
         ('skystone_a', 11, 2.1, 3.0, (), CG), ('skystone_b', 12, 2.4, 3.8, (), CB), ('skystone_c', 13, 1.9, 2.6, (), CR)]
if __name__ == '__main__':
    a = sys.argv[1:]; w = lambda n: not a or any(n.startswith(q) for q in a)
    for q in ISLES: w(q[0]) and isle(*q)
    for n, s, k, l, c, c2 in (('crystal_a', 1, 9, 2.4, CR, CB), ('crystal_b', 2, 7, 1.3, CB, CR), ('crystal_c', 3, 6, .75, CR, None), ('crystal_d', 4, 8, 1.7, CG, CR)): w(n) and out(n, lambda m, cols: cluster(m, cols, s, k, l, c, c2), rays=24, dist=1.2)
    for n, f in dict(ring_gate=ring_gate, ruin_arch=ruin_arch).items(): w(n) and out(n, f, rays=32, dist=3)
    if w('falls'): out('falls', falls, rays=0, dist=2, floor=False)
