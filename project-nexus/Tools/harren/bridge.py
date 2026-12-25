"""The stone bridge over the Harr with five arches. Its middle is the origin, the deck runs along z."""
from walls import *
SP, PI_ = 8.6, 2.0; DECK = lambda z: BEND+(BTOP-BEND)*(1-(np.clip(np.abs(z)/BHALF, 0, 1))**2); W = 6.6; SPR = -.1
CZ = [(k-2)*(SP+PI_) for k in range(5)]
def bridge(m, cols):
    lv = m.lv; sm = (14, 8, 4)[lv]; Z, U = [], []; crown = lambda c: DECK(c)-1.05
    def under(z):
        for c in CZ:
            if abs(z-c) < SP/2-1e-9: return SPR+(crown(c)-SPR)*math.sqrt(1-((z-c)/(SP/2))**2)
        return -3.4
    zs = [-BHALF-3.]
    for c in CZ: zs += list(c-np.cos(np.linspace(0, pi, sm+1))*SP/2)
    zs += [BHALF+3.]; zs = np.array(zs); lo = lambda z, c: SPR+(crown(c)-SPR)*math.sqrt(max(0, 1-((z-c)/(SP/2))**2))
    for s in (-1, 1):   # side walls in two rows, piers between the arches
        x = s*W/2
        def panel(z0, z1, a0, a1):
            r = 3 if lv < 2 else 1; q = np.linspace(0, 1, r+1)[:, None]; Zm = np.stack([np.full(r+1, z0), np.full(r+1, z1)], 1); d0, d1 = DECK(z0)+.1, DECK(z1)+.1; Ym = np.concatenate([a0+(d0-a0)*q, a1+(d1-a1)*q], 1); g = grid_mesh(np.full(Zm.shape, float(x)), Ym, Zm, np.stack([Zm*s, Ym], 2)); m.add('harren_stone_big', g.flatn((s, 0, 0)))
        for c in CZ:
            a = c-np.cos(np.linspace(0, pi, sm+1))*SP/2
            for z0, z1 in zip(a[:-1], a[1:]): panel(z0, z1, lo(z0, c), lo(z1, c))
        ed = [-BHALF-3.]+[e for c in CZ for e in (c-SP/2, c+SP/2)]+[BHALF+3.]
        for z0, z1 in zip(ed[::2], ed[1::2]): panel(z0, z1, -3.4, -3.4)
        for c in CZ:   # ring of cut stones
            n = 23 if lv == 0 else 12; an = np.linspace(0, pi, n+1); f = lambda a, g: (c-math.cos(a)*(SP/2+g), SPR+math.sin(a)*(crown(c)-SPR+g))
            for k in range(n):
                g = .62 if k == n//2 else .46+.05*(k % 2); e = .012 if lv == 0 else 0; p = [f(an[k]+e, 0), f(an[k+1]-e, 0), f(an[k+1]-e, g), f(an[k]+e, g)]; X = x+s*.09; m.add('harren_trim', quad(*[(X, y, z) for z, y in p], [[0, 0], [.6, 0], [.6, .5], [0, .5]]).flatn((s, 0, 0)))
                if lv < 2:
                    for i, j in ((2, 3), (0, 1), (1, 2), (3, 0)):
                        if lv == 1 and i != 2: continue
                        a_, b_ = p[i], p[j]; nn = np.array([0, b_[0]-a_[0], a_[1]-b_[1]]); nn = nn/np.linalg.norm(nn); mid = np.array([0, (a_[1]+b_[1])/2, (a_[0]+b_[0])/2])-np.array([0, sum(q[1] for q in p)/4, sum(q[0] for q in p)/4]); nn = nn*np.sign(nn @ mid); m.add('harren_trim', quad((x, a_[1], a_[0]), (x, b_[1], b_[0]), (X, b_[1], b_[0]), (X, a_[1], a_[0]), [[0, 0], [.6, 0], [.6, .1], [0, .1]]).flatn(nn))
        z = np.linspace(-BHALF-3, BHALF+3, (41, 21, 9)[lv])   # string course, parapet, coping
        for y0, y1, x0, x1, mt in ((-.12, .10, .0, .16, 'harren_trim'), (.0, .95, -.42, -.02, 'harren_stone'), (.95, 1.10, -.50, .06, 'harren_trim')):
            y = DECK(z)+.02; a, b = s*(W/2+x0), s*(W/2+x1); P = lambda xx, dy: np.stack([np.full(len(z), xx), y+dy, z], 1); m.add(mt, strip(P(b, y0), P(b, y1), (s, 0, 0))); m.add(mt, strip(P(a, y0), P(a, y1), (-s, 0, 0))); m.add(mt, strip(P(a, y1), P(b, y1), (0, 1, 0))); lv == 0 and m.add(mt, strip(P(a, y0), P(b, y0), (0, -1, 0)))
        for e in (-1, 1): bx(m, 'harren_stone', .8, 1.75, .8, (s*(W/2-.2), BEND-.25, e*(BHALF+3)), sides='nswet'); bx(m, 'harren_trim', 1., .18, 1., (s*(W/2-.2), BEND+1.5, e*(BHALF+3))); m.add('harren_trim', ball(.30, 2 if lv == 0 else 1, (s*(W/2-.2), BEND+1.92, e*(BHALF+3))))
        for k in range(4):   # piers with cutwaters, a small bay in the parapet and a lamp above
            z0 = CZ[k]+(SP+PI_)/2; h = 1.9; w = PI_/2+.12; V = [(s*W/2, -3.4, z0-w), (s*(W/2+1.5), -3.4, z0), (s*W/2, -3.4, z0+w)]; V += [(a, h, c) for a, b, c in V]; ap = (s*(W/2+.05), h+1.25, z0)
            for i, j in ((0, 1), (1, 2)): a, b, c, d = V[i], V[j], V[j+3], V[i+3]; n = np.array([s*w, 0, (-1.5 if i == 0 else 1.5)]); L = math.hypot(1.5, w); m.add('harren_stone_big', quad(a, b, c, d, [[0, 0], [L, 0], [L, h+3.4], [0, h+3.4]]).flatn(n)); m.add('harren_trim', Mesh([d, c, ap], [[0, 1, 2]], [n/np.linalg.norm(n)*.8+[0, .6, 0]]*3, [(0, 0), (L, 0), (L/2, 1.6)]))
            y = float(DECK(z0)); bx(m, 'harren_stone', .62, 1.5, .62, (s*(W/2-.18), y, z0)); bx(m, 'harren_trim', .78, .14, .78, (s*(W/2-.18), y+1.5, z0))
            if k in (0, 3) or lv == 0: m.add(IR, tube([(s*(W/2-.18), y+1.6, z0), (s*(W/2-.18), y+2.75, z0)], .04, 6 if lv == 0 else 4)); lampion(m, T((s*(W/2-.18), y+3.15, z0)), 1.25)
    for c in CZ:   # vaults
        a = c-np.cos(np.linspace(0, pi, sm+1))*SP/2; y = np.array([lo(q, c) for q in a]); xs = np.linspace(-W/2, W/2, 5 if lv == 0 else 2); X, Zm = np.meshgrid(xs, a); Ym = np.tile(y[:, None], (1, len(xs))); g = grid_mesh(X, Ym, Zm, np.stack([X, np.tile(np.concatenate([[0], np.cumsum(np.hypot(np.diff(a), np.diff(y)))])[:, None], (1, len(xs)))], 2)); n = np.stack([0*X, -(Ym-SPR)/(crown(c)-SPR), -(Zm-c)/(SP/2)], 2).reshape(-1, 3); g.n = n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); m.add('harren_stone_big', g)
        for s in (-1, 1): bx(m, 'harren_stone_big', W, SPR+3.4, .02, (0, -3.4, c+s*(SP/2+.012)), sides='s' if s < 0 else 'n')
    z = np.linspace(-BHALF-3, BHALF+3, (61, 25, 9)[lv]); xs = np.linspace(-W/2+.4, W/2-.4, 9 if lv == 0 else 3 if lv == 1 else 2); X, Zm = np.meshgrid(xs, z); Ym = DECK(Zm)+.05*(1-(X/(W/2-.4))**2)+(nfbm(X*1.7, Zm*1.7, 0, 2, 4)-.5)*.05*(lv == 0); g = grid_mesh(X, Ym, Zm, np.stack([X, Zm], 2)); g.n = np.abs(g.n)*[0, 1, 0]+g.n*[1, 0, 1]*np.sign(g.n[:, 1:2]); m.add('harren_cobble', g)
    if cols is None: return
    z = np.linspace(-BHALF-3, BHALF+3, 31); y = DECK(z); e = []
    for x in (-W/2, W/2): e.append(np.stack([np.full(31, x), y, z], 1))
    a, b = e; d = [0, -.75, 0]; q = Model(('x', strip(a, b, (0, 1, 0))), ('x', strip(a+d, b+d, (0, -1, 0))), ('x', strip(a+d, a, (-1, 0, 0))), ('x', strip(b+d, b, (1, 0, 0)))); cols.append(mesh_col('stonedeck', join([p[1] for p in q.parts])))
    for s in (-1, 1):
        h = [0, 1.08, 0]; i = np.array([s*(W/2-.46), 0, 0])-[s*W/2, 0, 0]; o = b if s > 0 else a; cols.append(mesh_col('parapet', join([strip(o+i, o+i+h, (-s, 0, 0)), strip(o, o+h, (s, 0, 0)), strip(o+i+h, o+h, (0, 1, 0))])))
        for k in range(4): z0 = CZ[k]+(SP+PI_)/2; bcol(cols, 'post', (.66, 1.65, .66), (s*(W/2-.18), DECK(z0)+.82, z0))
    for k in range(4): z0 = CZ[k]+(SP+PI_)/2; bcol(cols, 'pier', (W+1.2, 5.6, PI_), (0, -.6, z0))
    for s in (-1, 1): bcol(cols, 'abut', (W, 6.2, 4.0), (0, -.1, s*(BHALF+1.4)))
if __name__ == '__main__': out('bridge', bridge, rays=48, dist=3.5, floor=-3.0)
