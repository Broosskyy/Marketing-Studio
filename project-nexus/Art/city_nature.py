"""Trees, plants, rocks, cliffs, the wild terrain, sea and far skyline."""
from city_lib import *
from city_props import P_, prop, sheet
SEA = -4.5
def vnoise(p, seed=0):
    """Value noise in [-1,1] for (n,d) points."""
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p-i; f = f*f*(3-2*f); d = p.shape[1]; out = 0
    for c in range(2**d):
        o = np.array([(c >> k) & 1 for k in range(d)]); q = i+o; h = np.full(len(p), seed*7919+11, np.int64)
        for k in range(d): h = ((h ^ (q[:, k]*[374761393, 668265263, 2147483647][k])) * 1274126177) & 0xffffffff; h ^= h >> 13
        out = out+(h % 65536/32767.5-1)*np.prod(np.where(o, f, 1-f), axis=1)
    return out
def fbm(p, o=4, seed=0): p = np.asarray(p, float); return sum(vnoise(p*2**k, seed+k)*.5**k for k in range(o))

def tree(m, H, r0, crown, leaf, spread, depth=3, first=.35, kids=(7, 4, 3), card_s=1.5, cards=2, cone=0, droop=0, bark='bark', extra=None):
    """Recursive branches, leaf cards on the outer twigs."""
    r = m.r; tips = []; L = m.lod; C = m.world((0, 0, H*(first+1)/2))
    def branch(p, d, l, rad_, lev):
        k = 6 if lev == 0 else 4 if lev == 1 else 3; P = [np.array(p)]; d = np.array(d, float)
        for i in range(k):
            d = d+np.array([r.gauss(0, .09), r.gauss(0, .09), (.05 if lev == 0 else .10-droop)]); d /= np.linalg.norm(d); P.append(P[-1]+d*l/k)
        if L == 0 and lev < 3 or L == 1 and lev < 2 or L == 2 and lev == 0: m.tube(P, rad_, bark, [9, 6, 4, 3][lev] if L == 0 else 4, radii=[rad_*(1-.72*i/k)*(1.5 if lev == 0 and i == 0 else 1) for i in range(k+1)], cap=False)
        if lev == depth-1: tips.append((P[-1], d, lev)); tips.append((P[k//2+1], d, lev)); return
        n = kids[lev]; a0 = r.uniform(0, 6.28)
        for j in range(n):
            t = first+(1-first)*(j+.4)/n if lev == 0 else .35+.65*(j+.6)/n; f = t*k; i = min(int(f), k-1); q = P[i]+(P[i+1]-P[i])*(f-i); a = a0+j*2.4; ax = P[i+1]-P[i]; ax /= np.linalg.norm(ax); s1 = np.cross(ax, [0.3, .2, 1] if abs(ax[2]) < .9 else [1, 0, 0]); s1 /= np.linalg.norm(s1); s2 = np.cross(ax, s1); sp = spread*(1 if lev == 0 else .85); e = ax*math.cos(sp)+(s1*math.cos(a)+s2*math.sin(a))*math.sin(sp)
            ll = crown*(1-cone*(t-first)/(1-first))*r.uniform(.8, 1.1) if lev == 0 else l*r.uniform(.5, .68); branch(q, e, ll, rad_*(.5 if lev == 0 else .6)*(1-.35*t), lev+1)
        tips.append((P[-1], d, lev))
    branch((0, 0, -.2), (r.gauss(0, .03), r.gauss(0, .03), 1), H*.92, r0, 0)
    m.cen = C; step = {0: 1, 1: 3, 2: 9}[L]; big = {0: 1, 1: 1.55, 2: 2.5}[L]
    for i, (p, d, lev) in enumerate(tips[::step]):
        for c in range(cards if L == 0 else 1 if L == 2 else 2):
            s = card_s*big*r.uniform(.8, 1.2); out = p-np.array([0, 0, H*(first+1)/2]); a = math.degrees(math.atan2(out[1], out[0]))+r.uniform(-70, 70); card(m, p-np.array([0, 0, s*.35]), s, s, a, r.uniform(15, 80), leaf if r.random() > .06 else 'leaf_gold' if leaf == 'leaf' else leaf)
    m.cen = None
    if m.c: m.c.prism(ngon(r0*1.2, 6), 0, H*first*1.1, 'c')
@prop(3, 2)
def tree_plane(m): tree(m, 11, .30, 4.4, 'leaf', 1.05, first=.32, kids=(11, 6), card_s=1.45, cards=6)
@prop(3, 2)
def tree_blossom(m): tree(m, 6.5, .2, 3.4, 'blossom', 1.1, first=.28, kids=(10, 6), card_s=1.0, cards=6, droop=.03)
@prop(3, 2)
def tree_ginkgo(m): tree(m, 9.5, .2, 3.2, 'leaf_gold', .95, first=.25, kids=(16, 5), card_s=1.0, cards=5, cone=.72)
@prop(3, 2)
def tree_cypress(m): tree(m, 12, .19, 1.15, 'leaf_dark', .42, first=.06, kids=(26, 3), card_s=1.05, cards=3, cone=.72)
@prop(2, 2)
def bush(m): [shrub(m, x, y, 0, s, l, 9) for x, y, s, l in ((0, 0, 1.3, 'leaf_dark'), (.7, .3, .9, 'leaf'), (-.6, .45, .95, 'leaf_dark'), (.1, -.7, .8, 'leaf'))]
@prop(3, 1)
def ivy(m):
    """Hanging garden panel 4 m wide, 5 m long, hangs from z=0 against a wall at y=0, outward +y."""
    with m.at((0, 0, 0), 180):
        m.box(-2, 2, -.5, 0, -.35, .1, 'limestone', .03); r = m.r; k = {0: 1, 1: 2, 2: 4}[m.lod]
        for i in range(0, 34, k): x = r.uniform(-1.8, 1.8); z = -r.random()**1.4*4.2+.2; s = r.uniform(.9, 1.4)*(1+.25*(k-1)); o = r.uniform(.05, .3); m.raw([(x+s/2, -o-.1, z), (x-s/2, -o-.1, z), (x-s/2, -o-.02, z-s), (x+s/2, -o-.02, z-s)], [(0, 1, 2, 3)], 'leaf_dark' if i % 3 else 'leaf', [(0, 0), (1, 0), (1, 1), (0, 1)])
        [shrub(m, -1.6+i*.8, -.25, .05, .7, ['leaf', 'blossom', 'leaf_dark'][i % 3], 5) for i in range(5)]
def blade(m, x, y, h, a, lean, w=.03, mat='grassblade'):
    c, s = math.cos(a), math.sin(a); f = lambda t: (x+c*lean*t*t, y+s*lean*t*t, h*t*(1-.25*t*lean/h)); q = lambda t, e, ww: (f(t)[0]-s*e*ww, f(t)[1]+c*e*ww, f(t)[2]); V = [q(0, -1, w), q(0, 1, w), q(.5, -1, w*.8), q(.5, 1, w*.8), f(1)]; m.raw(V, [(0, 1, 3, 2), (2, 3, 4)], mat, [(0, 0), (1, 0), (0, .5), (1, .5), (.5, 1)])
@prop(2, .5)
def grass_tuft(m): m.cen = (0, 0, -1.2); [blade(m, m.r.gauss(0, .10), m.r.gauss(0, .10), m.r.uniform(.3, .62), m.r.uniform(0, 6.28), m.r.uniform(.08, .3)) for i in range(26 if m.lod == 0 else 9)]
@prop(3, .5)
def grass_patch(m):
    """3 m patch of tall meadow grass with a few flower heads."""
    m.cen = (0, 0, -4); k = {0: 170, 1: 55, 2: 18}[m.lod]; w = {0: .022, 1: .045, 2: .1}[m.lod]
    for i in range(k): a = m.r.uniform(0, 6.28); d = 1.5*math.sqrt(m.r.random()); blade(m, d*math.cos(a), d*math.sin(a), m.r.uniform(.25, .7)*(1.1-.3*d), m.r.uniform(0, 6.28), m.r.uniform(.08, .32), w)
    if m.lod == 0: 
        for i in range(7): x, y = m.r.uniform(-1.1, 1.1), m.r.uniform(-1.1, 1.1); h = m.r.uniform(.45, .75); blade(m, x, y, h, 0, .01, .008); c = ['fabric_cream', 'fabric_awning', 'plaster_ochre'][i % 3]; m.lathe([(0, h-.02), (.05, h), (.03, h+.02), (0, h+.025)], 6, c, x, y)

def rockshape(m, size, seed, mat, sub=4, planes=16, rough=.10, flat=.0, mat2=None, strata=0):
    """Angular boulder: intersection of random half spaces plus noise."""
    import bmesh
    sub = max(1, sub-m.lod); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); rn = np.random.default_rng(seed); n = rn.normal(size=(planes, 3)); n /= np.linalg.norm(n, axis=1, keepdims=True); d = rn.uniform(.62, 1.0, planes)
    n = np.vstack([n, [0, 0, 1]]); d = np.append(d, .6); q = (V@n.T)/d; r = 1/np.maximum((np.maximum(q, 0)**14).sum(1)**(1/14), .3); P = V*r[:, None]; S = np.array(size); P = P*S; s = max(S)
    P = P*(1+rough*fbm(P/s*3+seed, 3, seed)[:, None])
    if strata: P[:, :2] *= (1+strata*np.sin(P[:, 2]*2.6+1.5*vnoise(P/s*2, 3))*.5)[:, None]
    lo = P[:, 2].min(); P[:, 2] = np.maximum(P[:, 2], -S[2]*.55); P[:, 2] += S[2]*.45; m.raw(P, F, mat)
    if mat2:   # moss on upward faces
        k = m.mi(mat2); T = P[np.array(F)]; fn = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); up = fn[:, 2]/np.maximum(np.linalg.norm(fn, axis=1), 1e-9)
        for i in range(len(F)):
            if up[i] > .72: s_ = len(m.M)-len(F)+i; m.M[s_] = k
    if m.c: c = MB(0); c.lod = 2; rockshape(c, size, seed, 'c', sub=4, planes=planes, rough=rough, strata=strata); m.c.merge(c)
@prop(3, 1)
def rock_a(m): rockshape(m, (1.1, .9, .8), 3, 'rock', mat2='rock_moss')
@prop(3, 1)
def rock_b(m): rockshape(m, (2.2, 1.6, 1.7), 8, 'rock', mat2='rock_moss')
@prop(3, 1)
def rock_c(m): rockshape(m, (1.6, 1.3, 3.0), 15, 'rock', strata=.10)
@prop(3, 1)
def rock_d(m): rockshape(m, (3.6, 2.6, 1.3), 21, 'rock', mat2='rock_moss')
@prop(3, 2)
def cliff_a(m): rockshape(m, (9, 5, 9), 33, 'rock', sub=5, planes=30, rough=.13, mat2='rock_moss', strata=.12)
@prop(3, 2)
def cliff_b(m): rockshape(m, (6, 5, 13), 41, 'rock', sub=5, planes=26, rough=.12, mat2='rock_moss', strata=.14)
@prop(3, 2)
def cliff_arch(m):
    """Natural arch, 9 m opening."""
    n, k = {0: (28, 14), 1: (14, 8), 2: (7, 5)}[m.lod]; V = []
    for i in range(n+1):
        a = PI*i/n; c = np.array([7.2*math.cos(a), 0, 8.5*math.sin(a)-1]); d = np.array([math.cos(a), 0, math.sin(a)])
        for j in range(k): b = 2*PI*j/k; R = 2.3+.9*abs(math.cos(a)); V.append(c+d*math.cos(b)*R+np.array([0, 1, 0])*math.sin(b)*R*1.15)
    V = np.array(V); V += (fbm(V/3.2, 4, 5)*1.1)[:, None]*np.stack([np.cos(V[:, 2]), np.sin(V[:, 0]), .4*np.ones(len(V))], 1)*.7; F = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n) for j in range(k)]; m.raw(V, [f[::-1] for f in F], 'rock'); m.c and m.c.raw(V, [f[::-1] for f in F], 'c')
@prop(3, 2)
def ruin_ring(m):
    """Ancient ring half sunk in the ground: 19 m broken stone torus with inlaid glyph light, plinth stones and fallen segments. Faces +y."""
    N = 26; R = 9.5; cz = 7.6; r = m.r; gone = {5, 6, 7, 15}
    def seg(a0, a1, M=None, glow=True):
        n = 3 if m.lod == 0 else 1
        with m.at(M=M if M is not None else np.eye(4)):
            pr = [(R-1.3, -1.0), (R-1.1, -1.25), (R-.2, -1.25), (R, -.95), (R+.15, -.6), (R+.15, .6), (R, .95), (R-.2, 1.25), (R-1.1, 1.25), (R-1.3, 1.0)]; A = [a0+(a1-a0)*i/n for i in range(n+1)]
            G = [[(q*math.cos(a), y, cz+q*math.sin(a)) for q, y in pr+pr[:1]] for a in A]; m.sheet(G, 'limestone_dark', flip=False); m.poly(G[0][:-1], 'limestone_dark'); m.poly(G[-1][:-1][::-1], 'limestone_dark')
            if glow and m.lod < 2:
                am = (a0+a1)/2
                for y in (-1.26, 1.26): q = lambda rr, a: (rr*math.cos(a), y, cz+rr*math.sin(a)); f = (0, 1, 2, 3) if y < 0 else (3, 2, 1, 0); d = (a1-a0)*.3; m.raw([q(R-.85, am-d), q(R-.45, am-d), q(R-.45, am+d), q(R-.85, am+d)], [f[::-1] if 1 else f], 'gun_glow' if r.random() < .35 else 'patina')
    for i in range(N):
        if i in gone: continue
        j = r.uniform(-.012, .012); seg(2*PI*(i+.02)/N+j, 2*PI*(i+.98)/N+j)
    for k, (x, y, ya, t) in enumerate(((11, 5, 40, 80), (14, -3, 120, 95), (-9, 7, 200, 88))):   # fallen pieces
        a = 2*PI*8/N; c = np.array([(R-.6)*math.cos(a), 0, cz+(R-.6)*math.sin(a)]); from mathutils import Matrix, Euler; M = Matrix.Translation((x, y, .7))@Euler((rad(t), 0, rad(ya))).to_matrix().to_4x4()@Matrix.Translation(tuple(-c)); seg(a-PI/N, a+PI/N, np.array(M), False)
    for i in range(9):   # standing stones in an arc
        a = PI*(.1+.8*i/8); h = r.uniform(1.6, 4.6)*(1 if i % 3 else .5)
        with m.at((15.5*math.cos(a), 15.5*math.sin(a), -.4), math.degrees(a)+r.uniform(-8, 8)): m.prism(chrect(1.0, 1.7, .2), 0, h, 'limestone_dark', P1=chrect(.8, 1.4, .2, r.uniform(-.1, .15), 0), col=True); m.lod == 0 and m.box(-.56, -.5, -.3, .3, h*.35, h*.45, 'gun_glow' if i % 2 else 'patina')
    for i in range(5): m.prism(ngon(12.5-i*1.4, 40 if m.lod == 0 else 14), -1.2+i*.0, .0+i*.12, 'limestone_dark' if i % 2 else 'limestone')
    m.lod < 2 and [shrub(m, x, y, .3, s, 'leaf_dark', 6) for x, y, s in ((8.5, 1.6, 1.2), (-8.7, -1.5, 1.4), (3, 9, 1), (-12, 3, 1.2))]
    if m.lod < 2:
        with m.at((0, 1.3, cz), 180): hang(m, -5, -1, 0, 8.2, 3.6); hang(m, 5.4, 7.6, 0, 4.0, 3)
    if m.c:
        c = MB(0); m.c.prism(ngon(12, 14), -1, .25, 'c')
        for i in range(N):
            if i in gone: continue
            a, b = 2*PI*i/N, 2*PI*(i+1)/N; m.c.raw([(q*math.cos(t), y, cz+q*math.sin(t)) for t in (a, b) for q in (R-1.3, R+.1) for y in (-1.2, 1.2)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 'c')
@prop(3, 1)
def camp(m):
    """Explorer camp: two canvas tents, fire, crates, signal mast. 14 x 10 m."""
    for x, y, a, c in ((-4, -2, 20, 'fabric_cream'), (4, -2.5, -25, 'fabric_teal')):
        with m.at((x, y, 0), a):
            w, l, h = 1.9, 2.2, 2.4
            for s in (-1, 1): V = [(s*w, -l, .12), (s*w, l, .12), (s*w*.55, l, 1.6), (0, l, h), (0, -l, h), (s*w*.55, -l, 1.6)]; [m.raw([(q[0]*k, q[1], q[2]-(.02 if k < 1 else 0)) for q in V], [(0, 1, 2, 5), (5, 2, 3, 4)] if (s > 0) == (k == 1) else [(3, 2, 1, 0)[::1] and (5, 2, 1, 0), (4, 3, 2, 5)], c) for k in (1, .985)]
            for ff in (0, 1): V = [(-w, -l, .12), (w, -l, .12), (w*.55, -l, 1.6), (0, -l, h), (-w*.55, -l, 1.6)]; m.raw(V, [range(5) if ff == 0 else range(4, -1, -1)], c)
            m.tube([(0, -l-.3, h), (0, l+.5, h)], .04, 'wood', 6); [m.tube([(s*.5*0+s*w*.6, l+.3, 0), (0, l+.3, h+.15)], .035, 'wood', 5) for s in (-1, 1)]; m.box(-1.2, .2, -1.6, .8, .02, .25, 'leather', .06); [m.tube([(s*w, y_, .12), (s*(w+1), y_*1.2, 0)], .012, 'fabric_cream', 3) for s in (-1, 1) for y_ in (-l, l)]
            if m.c: m.c.raw([(-w, -l, 0), (w, -l, 0), (w, l, 0), (-w, l, 0), (0, -l, h), (0, l, h)], [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5)], 'c')
    for i in range(9): a = 2*PI*i/9; m.lod < 2 and m.ob(nx.move(nx.lathe([(0, -.14), (.16, -.08), (.18, .05), (0, .13)], 6, 'rock'), (.75*math.cos(a), 2+.75*math.sin(a), .1), (10*i, 20, 50*i)))
    for i in range(5): a = 2*PI*i/5; m.tube([(.45*math.cos(a), 2+.45*math.sin(a), .05), (.05*math.cos(a), 2+.05*math.sin(a), .5)], .06, 'bark', 6)
    m.lathe([(0, .1), (.22, .15), (.12, .45), (0, .75)], 7, 'gun_hot', 0, 2)
    for a in (30, 150, 270):
        with m.at((2.1*math.cos(rad(a)), 2+2.1*math.sin(rad(a)), 0), a+90): m.ob(nx.cyl(.22, 1.7, 10 if m.lod == 0 else 6, 'bark', 'x', (0, 0, .22), .03)); m.c and m.c.box(-.85, .85, -.2, .2, 0, .42, 'c')
    m.box(-6.5, -5.4, 1.2, 2.3, 0, 1, 'wood_light', .04, col=True); m.box(-6.3, -5.5, 2.5, 3.2, 0, .7, 'wood', .04, col=True); m.box(5.8, 7, .8, 1.6, 0, .75, 'patina', .06, col=True); m.box(5.9, 6.9, .95, 1.45, .75, 1.2, 'hologram')
    m.tube([(6.4, -5, 0), (6.4, -5, 6.5)], .06, 'brass', 8); [m.tube([(6.4, -5, 5.6), (6.4+2.2*math.cos(a), -5+2.2*math.sin(a), 0)], .012, 'steel', 3) for a in (0, 2.1, 4.2)]; m.lathe([(0, 6.4), (.12, 6.55), (0, 6.75)], 8, 'sign_coral', 6.4, -5); [m.raw([(6.4, -5, 6.2), (6.4, -5, 5.5), (7.7, -4.9, 5.85)], [f], 'fabric_awning') for f in ((0, 1, 2), (2, 1, 0))]
    [pendant_(m, x, y) for x, y in ((-2, 0), (2.4, -.4))]
def pendant_(m, x, y): m.tube([(x, y, 0), (x, y, 1.7), (x+.3, y, 1.85)], .025, 'iron_black', 5); m.lathe([(.05, 1.8), (.1, 1.75), (.1, 1.5), (.05, 1.45)], 8, 'lamp_warm', x+.3, y)

# ---------------------------------------------------------------- terrain (world plan coordinates, y north, origin of the model is world 0,0)
STREAM = [(-42, 437), (-52, 420), (-64, 392), (-88, 362), (-112, 336), (-150, 312), (-205, 296), (-300, 285)]; WAT = [5.2, 4.9, 3.8, 2.2, .6, -1.6, -3.9, SEA]
PATH = [(0, 236), (4, 262), (-6, 290), (-14, 312), (4, 334), (26, 356), (40, 376), (46, 392)]; PATH2 = [(-14, 312), (-34, 345), (-44, 380), (-32, 412), (-31, 428)]
CAMP, RING, FALL = (-16, 322), (46, 402), (-42, 449)
def _dist(P, L):
    d = np.full(len(P), 1e9); t = np.zeros(len(P))
    for i, (a, b) in enumerate(zip(L, L[1:])):
        a, b = np.array(a, float), np.array(b, float); u = np.clip(((P-a)@(b-a))/((b-a)@(b-a)), 0, 1); q = np.hypot(*(P-a-u[:, None]*(b-a)).T); k = q < d; d[k] = q[k]; t[k] = i+u[k]
    return d, t
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def height(x, y):
    x, y = np.asarray(x, float).ravel(), np.asarray(y, float).ravel(); P = np.stack([x, y], 1); n1 = fbm(P/46, 4, 3); n2 = fbm(P/13, 3, 9); wx = x+9*n1
    floor = 7.5*ss(262, 410, y)+1.5*n1+.45*n2
    side = np.abs(wx-8)-(98-14*np.sin((y-250)/42)); ter = 13*ss(0, 9, side)+12*ss(15, 23, side)+10*ss(30, 42, side)+4*n1*ss(0, 20, side); back = y+8*fbm(P/30, 3, 21)-452+.0006*(x+42)**2*-1; ter = np.maximum(ter, 0)+0; bk = 16*ss(0, 7, back)+15*ss(9, 16, back)+26*ss(30, 95, back)
    h = floor+np.maximum(ter, bk)+.25*np.minimum(ter, bk); h = h+6*ss(30, 120, side)*n1+3*n2*ss(4, 30, np.maximum(side, back))
    for (cx, cy), r, z in ((CAMP, 13, 2.6), (RING, 23, 7.2)): k = 1-ss(r*.75, r*1.35, np.hypot(x-cx, y-cy)); h = h*(1-k)+z*k
    d, t = _dist(P, STREAM); w = np.interp(t, range(len(WAT)), WAT); wid = 3.2+.8*np.sin(t*5)+9*(1-ss(0, .35, t))+3*ss(5, 7, t); k = 1-ss(wid*.5, wid*1.9, d); h = h*(1-k)+(w-1.3)*k; k2 = 1-ss(wid*1.6, wid*3.5, d); h = np.where(k2 > 0, h*(1-k2)+np.minimum(h, w+1.0+.10*d)*k2, h)
    a = np.hypot((x-FALL[0])/6.5, (y-FALL[1]-2)/9.5); k = 1-ss(.75, 1.0, a); h = h*(1-k)+6.0*k   # alcove behind the fall
    coast = np.maximum(np.abs(x)-262, y-600)+14*n1; h = h*(1-ss(-26, 26, coast))+(SEA-5)*ss(-26, 26, coast)
    edge = ss(243, 262, y); h = h*edge+(.12)*(1-edge)
    out = ss(248, 252, np.abs(x)); h = np.where(y < 262, h*(1-out)+(SEA-4)*out*(1-edge)+h*out*edge, h); return h
def _axis(core0, core1, a, b, fine, coarse):
    v = list(np.arange(core0, core1+.01, fine)); s = fine; x = core1
    while x < b: s = min(s*1.18, coarse); x += s; v.append(min(x, b))
    s = fine; x = core0
    while x > a: s = min(s*1.18, coarse); x -= s; v.insert(0, max(x, a))
    return np.unique(np.round(v, 3))
def clip(T, A, k):
    """Split triangles (n,3,2) with attributes (n,3,m) by attribute k > 0. Returns (inside, outside)."""
    s = A[:, :, k] > 0; c = s.sum(1); res = []
    for want in (True, False):
        S = s == want; cc = S.sum(1); t = [T[cc == 3]]; a = [A[cc == 3]]
        for n_in in (1, 2):
            i = np.where(cc == n_in)[0]
            if not len(i): continue
            lone = np.where(S[i] if n_in == 1 else ~S[i])[1]; o = np.stack([lone, (lone+1) % 3, (lone+2) % 3], 1); t_ = np.take_along_axis(T[i], o[:, :, None], 1); a_ = np.take_along_axis(A[i], o[:, :, None], 1); f = a_[:, :, k]
            w1 = (f[:, 0]/(f[:, 0]-f[:, 1]))[:, None]; w2 = (f[:, 0]/(f[:, 0]-f[:, 2]))[:, None]; L = lambda X, w, j: X[:, 0]*(1-w)+X[:, j]*w; p1, p2, q1, q2 = L(t_, w1, 1), L(t_, w2, 2), L(a_, w1, 1), L(a_, w2, 2)
            if n_in == 1: t.append(np.stack([t_[:, 0], p1, p2], 1)); a.append(np.stack([a_[:, 0], q1, q2], 1))
            else: t += [np.stack([p1, t_[:, 1], t_[:, 2]], 1), np.stack([p1, t_[:, 2], p2], 1)]; a += [np.stack([q1, a_[:, 1], a_[:, 2]], 1), np.stack([q1, a_[:, 2], q2], 1)]
        res.append((np.concatenate(t), np.concatenate(a)))
    return res
def terrain():
    X = _axis(-128, 128, -330, 330, 2.2, 13); Y = _axis(243, 470, 243, 640, 2.2, 13); nx_, ny = len(X), len(Y); gx, gy = np.meshgrid(X, Y); H = height(gx, gy).reshape(ny, nx_); dy, dx = np.gradient(H, Y, X); sl = np.hypot(dx, dy); P = np.stack([gx.ravel(), gy.ravel()], 1); jit = vnoise(P/4, 5)
    pd = np.minimum(_dist(P, PATH)[0], _dist(P, PATH2)[0]); st, _ = _dist(P, STREAM); f_rock = sl.ravel()-.95-.18*jit; f_moss = sl.ravel()-.55-.2*jit; f_path = np.maximum(1.9+.7*jit-pd, np.maximum(5.5+jit-np.hypot(P[:, 0]-CAMP[0], P[:, 1]-CAMP[1]-1), 5.0+1.2*jit-st)); f_path = np.maximum(f_path, 13+1.5*jit-np.hypot(P[:, 0]-RING[0], P[:, 1]-RING[1])); f_sand = 1.2+.5*jit-H.ravel(); f_sand = np.where((np.abs(P[:, 0]) < 236) & (P[:, 1] < 560), -1, f_sand)
    A = np.stack([P[:, 0], P[:, 1], H.ravel(), f_sand, f_rock, f_path, f_moss], 1); I = np.arange(nx_*ny).reshape(ny, nx_); a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel(); alt = (np.arange(len(a)) % 2 == 0)[:, None]; T = np.concatenate([np.where(alt, np.stack([a, b, c], 1), np.stack([a, b, d], 1)), np.where(alt, np.stack([a, c, d], 1), np.stack([b, c, d], 1))]); T = T[H.ravel()[T].min(1) < 1e9]
    A3 = A[T]; pos = A3[:, :, :2]; M = nx.Model('terrain_wild'); parts = {}
    (t, at), rest = clip(pos, A3, 3); parts['sand'] = at; (t, at), rest = clip(*rest, 4); parts['rock'] = at; (t, at), rest = clip(*rest, 5); parts['dirt'] = at; (t, at), rest = clip(*rest, 6); parts['rock_moss'] = at; parts['meadow'] = rest[1]
    for name, cond in (('terrain_wild', lambda c: c[:, 0] < 0), ('terrain_wild_east', lambda c: c[:, 0] >= 0)):
        m = MB(0)
        for mat, at in parts.items():
            V = at[:, :, :3]; e1, e2 = V[:, 1]-V[:, 0], V[:, 2]-V[:, 0]; ar = np.abs(e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]); V = V[(ar > 1e-3) & cond(V.mean(1))]
            if len(V): m.raw(V.reshape(-1, 3), np.arange(len(V)*3).reshape(-1, 3), mat, None if mat in ('rock', 'rock_moss') else V.reshape(-1, 3)[:, :2].tolist())
        M.add(m.build(name, None), name, collider='mesh')
    m = MB(0); S = STREAM; pts = []   # water ribbon, pool and fall
    for i in range(len(S)-1):
        for k in range(6): u = k/6; pts.append((S[i][0]*(1-u)+S[i+1][0]*u, S[i][1]*(1-u)+S[i+1][1]*u, WAT[i]*(1-u)+WAT[i+1]*u, i+u))
    G = []; UV = []; L = 0
    for i, p in enumerate(pts):
        a, b = pts[max(i-1, 0)], pts[min(i+1, len(pts)-1)]; d = np.array([b[0]-a[0], b[1]-a[1]]); d /= np.linalg.norm(d); w = 7.0+3*(p[3] > 5); n = (-d[1], d[0]); L += math.hypot(p[0]-pts[i-1][0], p[1]-pts[i-1][1]) if i else 0; G.append([(p[0]+n[0]*w*t, p[1]+n[1]*w*t, p[2]) for t in (1, .33, -.33, -1)]); UV.append([(t*w, L) for t in (1, .33, -.33, -1)])
    m.sheet(G, 'water', UV, flip=False); m.flat(Point(-42, 440).buffer(14, 8), 5.2, 'water')
    M.add(m.build('wild_water', 60), 'wild_water'); m = MB(0, 77); x0 = FALL[0]; r = m.r   # the fall: a dark body with pale strands and foam, separate node `waterfall`, V runs along the flow in metres
    path = [(480, 40.4), (475, 36.4), (472, 32.4), (469, 27.0), (466, 23.0), (458, 22.5), (450, 22.3), (445.6, 21.9), (443.9, 20.4), (443.0, 16), (442.4, 10), (442.0, 4.9)]; ln = np.concatenate([[0], np.cumsum([math.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(path, path[1:])])])
    def ribbon(x, w, out, mat, i0=0, i1=len(path), wob=.0):
        G, UV = [], []
        for i in range(i0, i1):
            y, z = path[i]; f = max(0, i-7)/4; xx = x0+x*(1+.10*f)+wob*math.sin(i*1.7+x*3); e = .35 if i in (i0, i1-1) and mat != 'water' else 1; G.append([(xx+w*e*t, y-out*(1 if i > 6 else .15), z+out*(0 if i > 7 else 1)) for t in (-.5, 0, .5)]); UV.append([(xx+w*t, -ln[i]) for t in (-.5, 0, .5)])
        m.sheet(G, mat, UV, flip=True)
    ribbon(0, 8.4, 0, 'water')
    for k in range(46): i0 = r.choice([0, 0, 2, 4, 6, 7, 7, 8]); ribbon(r.uniform(-4, 4), r.uniform(.12, .62), r.uniform(.05, .45), r.choice(['glass_clear', 'roadpaint', 'roadpaint', 'water']), i0, r.choice([10, 11, 12, 12, 12]) if i0 > 3 else 12, .10)
    for k in range(60): a, d = r.uniform(0, 2*PI), abs(r.gauss(0, 1)); q = r.uniform(.2, .75); m.lathe([(q, 5.17), (q*.8, 5.2+q*.22), (0, 5.2+q*.34)], 7, 'roadpaint' if k % 3 else 'glass_clear', x0+4.6*math.cos(a)*min(1, .55+.5*d), 441.4+1.6*math.sin(a)*min(1.4, .5+.6*d))
    M.add(m.build('waterfall', 60), 'waterfall'); return M
def fall_top(): return float(height([FALL[0]], [FALL[1]+17])[0])
def skyline():
    m = MB(0, 5); r = m.r
    for i in range(150):   # towers on the far shores, east, west and south across the water, gap at the harbour mouth
        a = r.uniform(-215, 35) if i < 118 else r.uniform(35, 145); R = r.uniform(760, 1300) if i < 118 else r.uniform(1050, 1450); 
        if abs(a+90) < 9: continue
        x, y = R*math.cos(rad(a)), R*math.sin(rad(a)); w = r.uniform(22, 46); h = r.uniform(40, 130)*(1.9 if r.random() < .16 else 1); mt = r.choice(['limestone', 'limestone', 'plaster_white', 'concrete', 'patina'])
        with m.at((x, y, 0), a+r.uniform(-20, 20)):
            z = -8; k = r.choice([1, 2, 3])
            for j in range(k):
                z1 = -8+(h+8)*[(1,), (.62, 1), (.45, .78, 1)][k-1][j]; q = w*(1-.24*j); P = chrect(q, q, q*r.choice([.02, .15, .28])); 
                for e in range(8): p0, p1 = P[e], P[(e+1) % 8]; l = math.hypot(p1[0]-p0[0], p1[1]-p0[1]); m.raw([(*p0, z), (*p1, z), (*p1, z1), (*p0, z1)], [(0, 1, 2, 3)], mt) if l < 6 or e % 2 else m.raw([(*p0, z), (*p1, z), (*p1, z1), (*p0, z1)], [(0, 1, 2, 3)], 'facade', [(0, z/4), (l/4, z/4), (l/4, z1/4), (0, z1/4)])
                m.poly([(*p, z1) for p in P], mt); z = z1
            if r.random() < .5: m.lathe([(w*.18, z), (w*.12, z+h*.10), (0, z+h*.28)], 6, 'patina')
    for a0, a1, hh, R0, R1 in ((-230, 50, 26, 720, 1500), (25, 155, 95, 820, 1500)):
        n = 60; ks = [0, .06, .2, .45, .75, 1]; G = []
        for i in range(n+1):
            a = a0+(a1-a0)*i/n; f = math.sin(PI*i/n)**.35; q = [(rad(a)*4+3, k*3) for k in ks]; nz = fbm(np.array(q), 3, 7); g = 1 if not (abs(a+90) < 12 and hh < 50) else 0; G.append([((R0+(R1-R0)*k+40*nz[0])*math.cos(rad(a)), (R0+(R1-R0)*k+40*nz[0])*math.sin(rad(a)), -9+(8+hh*(k**.8)*(1+.7*nz[j]))*f*(0 if j == 0 else 1)*g) for j, k in enumerate(ks)])
        m.sheet(G, 'rock_moss', flip=True)
    return m
def sea():
    m = MB(0); R = [0, 60, 130, 200, 260, 330, 420, 540, 700, 900, 1200, 1600, 2200]; n = 48; m.lathe([(r, SEA) for r in R][::-1], n, 'water'); return m
def export_big():
    nx.reset(); terrain().export('city', ao_rays=20, ao_dist=9); nx.reset(); M = nx.Model('skyline_far'); M.add(skyline().build('skyline_far', None), 'skyline_far', ao=False); M.export('city', ao_rays=0); nx.reset(); M = nx.Model('sea'); M.add(sea().build('sea', None), 'sea', ao=False); M.export('city', ao_rays=0)
NAT = ['tree_plane', 'tree_blossom', 'tree_ginkgo', 'tree_cypress', 'bush', 'ivy', 'grass_tuft', 'grass_patch', 'rock_a', 'rock_b', 'rock_c', 'rock_d', 'cliff_a', 'cliff_b', 'cliff_arch', 'ruin_ring', 'camp']
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'prev': sheet(a[2:] or NAT, a[1], cols=6)
    elif a and a[0] == 'terrain':
        nx.reset(); terrain(); nx.preview('x', target=(0, 370, 8), dist=330, yaw=200, pitch=38, samples=10, size=(1100, 700), path=a[1], ground=False)
    elif a and a[0] == 'big': export_big()
    else:
        for n in a or NAT: nx.reset(); f, l, d, x = P_[n]; make(n, f, lods=l, dist=d, extra=x, rays=20, smooth=60 if n[:4] in ('rock', 'clif') else 35)
        if not a: export_big()
