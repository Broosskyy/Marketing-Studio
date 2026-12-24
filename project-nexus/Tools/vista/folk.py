"""People for the pictures: bodies of the game dressed for other worlds, plus creatures shaped from round forms (own marching cubes meshes)."""
from game import *
from land import *

def folk_mats():
    mat('cloak', 'cloth', 'ffffff', 'f0f0f0', k=(0, 520, 0), rough=.95, spec=.12, bump=1.2, trans=.06); mat('leather', 'flat', '6b4428', '4a2d1a', k=(1,), scale=9, rough=.6, spec=.7); mat('leatherdark', 'flat', '35241a', '231711', k=(1,), scale=9, rough=.55, spec=.7); mat('steelw', 'metal', 'b9bcc0', '6b6660', k=(.35, 0), rough=.32, scale=5); mat('gem', 'flat', 'bff4ff', e='7fe6ff', power=14, light=True, bump=0); mat('paper', 'flat', 'efe3c4', 'd8c79c', k=(1,), scale=14, rough=.9, spec=.2); mat('wax', 'flat', '9c1f1a', '7d1512', k=(1,), scale=20, rough=.35)
    mat('fur', 'flat', 'ffffff', 'cfcfcf', k=(1,), scale=40, bump=.25, rough=.9, spec=.25); mat('hairy', 'flat', 'ffffff', 'cfcfcf', k=(1,), scale=30, rough=.6, spec=.6); mat('horn', 'flat', 'cbb78f', '8d7752', k=(1,), scale=10, rough=.5); mat('eye', 'flat', '120c08', rough=.05, spec=2)
def cloakmesh(F, hem=.28, col=(.35, .22, .13), open_=62, flare=.3, sway=(0, 0, -.06), seed=0, folds=9, hood=False, top=1.47):
    """Cloak around the shoulders of a posed person."""
    m = Model(); C_ = F['chest']; H = F['head'][:3, 3]; base = C_[:3, 3]+C_[:3, :3] @ np.array([0, .215, -.03]); d = C_[:3, :3] @ np.array([0, 0, 1.]); yaw = math.atan2(d[0], d[2]); n, k = 74, 34; a = np.radians(np.linspace(open_, 360-open_, n))[None]; t = np.linspace(0, 1, k)[:, None]; L = base[1]-hem
    sh = smooth(0, .16, t); rx = .075+.185*sh+flare*.42*t**1.25; rz = .075+.075*sh+flare*.62*t**1.2; f = 1+(.03+.13*t**1.1)*np.sin(a*folds+seed+1.5*np.sin(a*2+seed))+.05*t*np.sin(a*folds*2.3+seed*2); y = -L*t-.03*np.cos(a)*(1-sh)+.012*np.sin(a*folds+seed)*t; drop = .075*sh*(1-t)*np.sin(a)**2; X = np.sin(a)*rx*f; Z = np.cos(a)*rz*f; q = (t**1.5); P = np.stack([X+sway[0]*q, y-drop+sway[1]*q, Z+sway[2]*q*3-.02], 2); c, s = math.cos(yaw), math.sin(yaw); W = np.stack([P[..., 0]*c+P[..., 2]*s, P[..., 1], -P[..., 0]*s+P[..., 2]*c], 2)+base; m.add('cloak', grid_mesh(W[..., 0], W[..., 1], W[..., 2]).tint(col)); m.add('brass', ball(.022, 2, tuple(base+np.array([s, -.02, c])*.11)))
    if hood:
        u = np.linspace(0, 1, 24)[:, None]; b = np.linspace(-1, 1, 41)[None]; R_ = F['head'][:3, :3]; th = np.pi*(.0+1.0*u); w = b*2.2; rad = .152+.012*np.sin(w*5+1); X = np.sin(w)*rad*np.sin(th*.93+.07)**.55; Z = -np.cos(w)*rad*1.12*np.sin(th*.93+.07)**.55-.01; Y = .085+np.cos(th)*.19-.012*np.abs(b); Z = Z+(.03*np.sin(th))*(np.abs(b)**6); G_ = np.stack([X, Y, Z], 2) @ R_.T+H+np.array([0, .035, 0]); m.add('cloak', grid_mesh(G_[..., 0], G_[..., 1], G_[..., 2]).tint(np.array(col)*.95))
    else: # hood lies on the back
        g = tube(np.stack([np.sin(q_ := np.linspace(-2.3, 2.3, 18))*.115, .02-.035*np.cos(q_)-.02, -np.cos(q_)*.105-.012], 1), .034+.03*np.exp(-(q_/1.1)**2), 9); m.add('cloak', g.at(M=T(base, math.degrees(yaw))).tint(np.array(col)*.92))
    return m
def skirt(F, hem=.12, col=(.3, .3, .5), r0=.155, flare=.2, folds=11, seed=0, top=.06):
    """Long robe or skirt from the waist, opened by the legs."""
    h = F['hips'][:3, 3]; fr, fl = F['foot_r'][:3, 3], F['foot_l'][:3, 3]; n, k = 90, 26; a = np.linspace(0, 2*pi, n)[None]; t = np.linspace(0, 1, k)[:, None]; c = h[None, None]*(1-t[..., None])+((fr+fl)/2)[None, None]*t[..., None]; e = (fr-fl)/2; L = h[1]+top-hem; r = r0+flare*t**1.15; f = 1+(.02+.09*t)*np.sin(a*folds+seed+np.sin(a*3)); st = np.abs(np.sin(a)*e[0]+np.cos(a)*e[2])*t*.85; X = c[..., 0]+np.sin(a)*(r*1.05*f+st); Z = c[..., 2]+np.cos(a)*(r*.85*f+st); return Model(('cloak', grid_mesh(X, np.broadcast_to(h[1]+top-L*t, X.shape), Z).tint(col)))
def hat(F, kind='wide', col=(.25, .18, .12)):
    M = np.eye(4); M[:3, :3] = F['head'][:3, :3]; M[:3, 3] = F['head'][:3, 3]; w = {'wide': [(.001, .34), (.06, .33), (.1, .29), (.112, .2), (.118, .175), (.2, .165), (.27, .185), (.275, .18), (.2, .155), (.118, .165)], 'wizard': [(.004, .74), (.03, .62), (.065, .45), (.105, .26), (.12, .17), (.22, .145), (.33, .165), (.335, .16), (.22, .135), (.118, .16)], 'cap': [(.001, .31), (.07, .3), (.125, .25), (.135, .19), (.12, .165)], 'straw': [(.001, .29), (.09, .26), (.2, .19), (.31, .13), (.32, .12), (.2, .18), (.1, .22)]}[kind]
    h = lathe(w, 40); v = h.v
    if kind == 'wizard': q = np.maximum(v[:, 1]-.3, 0); v[:, 2] -= q**1.4*.62; v[:, 0] += q**2*.35
    if kind in ('wide', 'wizard'): v[:, 1] += np.where(np.hypot(v[:, 0], v[:, 2]) > .13, .03*np.cos(np.arctan2(v[:, 0], v[:, 2])*2+.6), 0)
    return Model(('hay' if kind == 'straw' else 'cloak', h.smooth().tint((1, 1, 1) if kind == 'straw' else col)), ('leatherdark', lathe([(.121, .19), (.124, .215), (.118, .225)], 30)) if kind != 'cap' else ('cloak', lathe([(.137, .165), (.14, .185), (.137, .2)], 30).tint(np.array(col)*.6))).put(Model(), None) if False else _mv(Model(('hay' if kind == 'straw' else 'cloak', h.smooth().tint((1, 1, 1) if kind == 'straw' else col)), ('leatherdark', lathe([(.121, .19), (.124, .215), (.118, .225)], 30))), M)
def _mv(m, M): return Model().put(m, M)
def pack(F, roll=True, col=(.42, .3, .18)):
    M = np.eye(4); M[:3, :3] = F['chest'][:3, :3]; M[:3, 3] = F['chest'][:3, 3]; m = Model(('leather', box(.3, .36, .16, (0, -.14, -.21), .05)), ('leatherdark', box(.31, .13, .18, (0, .12, -.21), .04)), ('leather', box(.2, .15, .07, (0, -.1, -.32), .02))); [m.add('leatherdark', tube([(s*.1, .24, -.14), (s*.115, .27, -.02), (s*.12, .2, .12), (s*.125, .02, .135), (s*.13, -.12, .06), (s*.12, -.14, -.14)], .014, 5)) for s in (-1, 1)]; roll and m.add('cloak', tube([(-.24, .29, -.22), (.24, .29, -.22)], .065, 12).tint((.55, .5, .4))); return _mv(m, M)
def held(F, m, hand='r', rot=(0, 0, 0), off=(0, 0, 0)):
    """Puts a thing upright into a hand."""
    p = F['hand_'+hand][:3, 3]+F['hand_'+hand][:3, :3] @ np.array([(.03 if hand == 'r' else -.03), -.075, .015]); return _mv(m, T(p, rot[1], 1, rot[0], rot[2]) @ T(off))
def staff(h=1.75, gem=True, at=1.02): m = Model(('timber', tube(np.stack([.012*np.sin(np.arange(12)*1.7), np.linspace(-at, h-at, 12), .012*np.cos(np.arange(12)*1.3)], 1), .016, 7))); gem and (m.add('gem', ico(0).at(M=T((0, h-at+.09, 0), 0, (.035, .07, .035)))), [m.add('timber', tube([(0, h-at-.02, 0), (math.cos(a)*.06, h-at+.05, math.sin(a)*.06), (math.cos(a)*.03, h-at+.16, math.sin(a)*.03)], [.012, .009, .004], 5)) for a in (0, 2.1, 4.2)]); return m
def sword(L=.95): return Model(('steelw', plate([(-.026, 0), (.026, 0), (.02, L*.93), (0, L), (-.02, L*.93)], .008)), ('brass', box(.2, .03, .035, (0, -.03, 0), .008)), ('leatherdark', tube([(0, -.03, 0), (0, -.19, 0)], .015, 8)), ('brass', ball(.028, 2, (0, -.21, 0))))
def sidesword(F): M = np.eye(4); M[:3, :3] = F['hips'][:3, :3]; M[:3, 3] = F['hips'][:3, 3]; return _mv(Model(('leatherdark', box(.055, .85, .02, bev=.006))).put(sword(.05), T((0, .87, 0))), M @ T((-.2, .06, .1), 0, 1, 22, 0) @ T((0, -.86, 0)))
def shieldback(F, col=(.6, .15, .1), r=.33): M = np.eye(4); M[:3, :3] = F['chest'][:3, :3]; M[:3, 3] = F['chest'][:3, 3]; return _mv(Model(('plank', lathe([(.001, .05), (r*.6, .035), (r, 0), (r, -.02), (.001, .02)], 36).tint(np.array(col)*1.8)), ('iron', lathe([(r*1.02, -.015), (r*1.03, .012), (r*.96, .02)], 36)), ('iron', lathe([(.001, .1), (.05, .09), (.085, .05), (.09, .035)], 18))), M @ T((0, -.03, -.27), 0, 1, -90))
def bowback(F): M = np.eye(4); M[:3, :3] = F['chest'][:3, :3]; M[:3, 3] = F['chest'][:3, 3]; t = np.linspace(-1, 1, 17); return _mv(Model(('timber', tube(np.stack([0*t, t*.72, -.16*(1-t*t)*-1-.02], 1), .013*(1.2-.5*np.abs(t)), 6)), ('rope', tube([(0, -.72, -.02), (0, .72, -.02)], .003, 4)), ('leather', cyl(.05, .5, 12, .06, at=(.13, -.3, -.02))), ('straw', join([tube([(.13+math.cos(k)*.025, .1, -.02+math.sin(k)*.025), (.13+math.cos(k)*.035, .36, -.02+math.sin(k)*.035)], .005, 4) for k in range(7)]))), M @ T((0, 0, -.2), 0, 1, 0, 28))

def beard(F, col='#7a3f1c', L=.34, n=260, seed=0):
    """Full beard hanging from the chin."""
    rng = R(seed); a = rng.uniform(-1.25, 1.25, n); up = rng.random(n); p = np.stack([np.sin(a)*.068, .012+.05*np.abs(a)/1.25*up+.03*up, .035+np.cos(a)*.072*(1-.15*up)], 1); H_ = F['head']; w = p @ H_[:3, :3].T+H_[:3, 3]; o = np.stack([np.sin(a)*.35, 0*a, .28+.5*np.cos(a)], 1) @ H_[:3, :3].T; ln = L*rng.uniform(.55, 1.1, n)*(1-.35*np.abs(a)/1.25); m = Model(); u = np.linspace(0, 1, 6)[None, :, None]; q = w[:, None]+o[:, None]*(.09*np.sin(u*pi*.6))+np.array([0, -1, 0])*ln[:, None, None]*u; q[..., 0] -= (q[..., 0]-H_[0, 3])*.35*u[..., 0]; c = np.array([int(col[i:i+2], 16)/255 for i in (1, 3, 5)]); m.add('hairy', stems(q, np.linspace(.013, .004, 6)[None]*np.ones((n, 1)), 4).tint(c)); return m
LINEN = ('#cdbb98', '#a48f68', '#8b7550')
def dressed(kind='wanderer', pose='walk', t=.1, seed=0, col=None, bend=None, hood=None, tool=None):
    """Ready made people of the fantasy regions. Returns a Model facing +z, feet on y = 0."""
    rng = R(seed); body = ['base_m1', 'base_f1', 'base_m2', 'base_f2'][seed % 4]; hair = {'base_m1': 'swept', 'base_f1': 'pony', 'base_m2': 'crop', 'base_f2': 'bob'}[body]; hc = ['#5a3a22', '#2a1c14', '#8a5a30', '#b08a50', '#6b6660'][rng.integers(5)]
    hs = [nd['name'][5:] for nd, m, _ in nxm('heroes/'+body)[1] if nd['name'].startswith('hair_') and nd['lod'] == 0]; hair = hair if hair in hs else hs[0]; w = {'base_m1': 'mechanic', 'base_f1': 'officer', 'base_m2': 'tycoon' if kind in ('mage', 'knight', 'villager') else 'c_worker', 'base_f2': 'c_dress' if kind == 'villager' else 'c_coat'}[body]; P_ = {'wanderer': ('#6b5a3c', '#4a3a26', '#8b7550'), 'villager': [('#7d3b2a', '#c8b48a', '#4a2c1c'), ('#3f5a4a', '#c8b48a', '#2c3c30'), ('#38506b', '#d0c0a0', '#26384c'), ('#8a6a30', '#c8b48a', '#5a4420')][seed % 4], 'mage': ('#33406b', '#c8a860', '#222b48'), 'knight': ('#6b7078', '#8a2a22', '#43474e'), 'monk': ('#b8622a', '#8b3f1c', '#d89a4a'), 'smith': ('#5a4030', '#33241a', '#7a5a40'), 'miner': ('#5a5048', '#7a4a2a', '#3a342e')}.get(kind, LINEN); dk = ('#4a4034', '#33291f', '#5a4c3a'); bt = ('#4a2f1c', '#2c1c12', '#6b4428')
    rc = {w+'_top': P_, w+'_coat': P_, w+'_trousers': dk, w+'_skirt': P_, w+'_boots': bt, w+'_gloves': bt, body+'_hair': (hc, hc, hc)}; m, F = person(body, pose, t, bend, 0, [w], hair, rc, ('wear_'+w+'_gear',), bones=True); C_ = {'wanderer': (.36, .25, .14), 'mage': (.13, .18, .36), 'knight': (.42, .07, .05), 'monk': (.7, .3, .1), 'ranger': (.16, .24, .1), 'ice': (.5, .55, .6)}.get(kind) if col is None else col
    sw = (0, 0, -.05) if pose in ('walk', 'crouch_walk') else (0, 0, -.12) if pose in ('run', 'sprint') else (0, 0, 0)
    if kind in ('wanderer', 'mage', 'knight', 'ranger', 'ice', 'hero'): m.put(cloakmesh(F, .3, C_ or (.35, .22, .13), seed=seed, sway=sw, hood=bool(hood)))
    if kind in ('mage', 'monk') or (kind == 'villager' and seed % 2): m.put(skirt(F, .1 if kind != 'villager' else .22, C_ if kind != 'villager' and C_ else [(.35, .16, .1), (.2, .28, .4), (.45, .36, .2)][seed % 3], seed=seed))
    if kind == 'mage' and not hood: m.put(hat(F, 'wizard', C_)); 
    if tool == 'staff' or (kind == 'mage' and tool is None): m.put(held(F, staff(), 'r'))
    if kind == 'wanderer' and not hood: m.put(hat(F, 'wide', (.3, .2, .12)))
    if kind == 'wanderer': m.put(pack(F))
    if kind == 'ranger': m.put(bowback(F))
    if kind == 'knight': m.put(sidesword(F)).put(shieldback(F))
    if kind in ('smith', 'miner'): m.put(beard(F, hc, .34, seed=seed)); m.add('leather', cloth(*[tuple(F['chest'][:3, 3]+F['chest'][:3, :3] @ np.array(v)) for v in ((-.13, .08, .15), (.13, .08, .15), (.2, -.75, .17), (-.2, -.75, .17))], 0, 10, 1.5, .02))
    if kind == 'miner': m.put(hat(F, 'cap', (.35, .3, .28)))
    if tool == 'hammer': m.put(held(F, Model(('timber', tube([(0, -.25, 0), (0, .5, 0)], .018, 7)), ('steelw', box(.2, .11, .11, (0, .48, 0), .015))), 'r', (-35, 0, 0)))
    if tool == 'pick': m.put(held(F, Model(('timber', tube([(0, -.45, 0), (0, .55, 0)], .018, 7)), ('steelw', tube([(-.32, .44, 0), (-.15, .54, 0), (.15, .54, 0), (.32, .44, 0)], [.006, .022, .022, .006], 6))), 'r', (-30, 90, 0)))
    if tool == 'lantern': m.put(held(F, _mv(lantern(.8), T((0, -.02, 0))), 'l'))
    if kind == 'villager' and seed % 3 == 0: m.put(hat(F, 'straw' if seed % 2 == 0 else 'cap', (.4, .3, .2)))
    return m.done()

# ---------------------------------------------------------------- creatures from round forms
def blob(bones, k=.05, res=.03, noise=0., seed=0):
    """Skin around tapered bones [(a, b, ra, rb)], softly joined. Marching cubes."""
    from skimage.measure import marching_cubes; A = np.array([b[0] for b in bones], float); B = np.array([b[1] for b in bones], float); ra = np.array([b[2] for b in bones]); rb = np.array([b[3] for b in bones]); r = max(ra.max(), rb.max()); lo = np.minimum(A, B).min(0)-r-.1; hi = np.maximum(A, B).max(0)+r+.1; n = np.ceil((hi-lo)/res).astype(int)+1; G_ = np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*res for i in range(3)], indexing='ij'), 3).astype(np.float32); D = np.zeros(n, np.float32)
    for a, b, p, q in zip(A, B, ra, rb): d = b-a; t = np.clip(((G_-a) @ d)/max(d @ d, 1e-9), 0, 1); e = np.linalg.norm(G_-a-t[..., None]*d, axis=3)-(p+(q-p)*t); D += np.exp(-e/k)
    D = -k*np.log(np.maximum(D, 1e-30)); 
    if noise: D += noise*(nfbm(G_[..., 0]*9, G_[..., 1]*9, G_[..., 2]*9, 3, seed)-.5)
    v, f, _, _ = marching_cubes(D, 0); return Mesh(v*res+lo, f)
@cached
def quadruped(kind='horse', seed=0, res=.028, walk=.0):
    """Horse, deer, ram, wolf: standing or walking, facing +z."""
    K = dict(horse=(1.5, .3, 1.55, .27, .2, .62, .5), deer=(1.15, .2, 1.05, .2, .1, .5, .32), ram=(.85, .24, .95, .22, .13, .28, .26), wolf=(.78, .16, .95, .16, .12, .22, .3))[kind]; h, r, L, hr, nr, nl, hl = K; y = h*.92-r; s = h/1.5; a = [((0, y, -L*.42), (0, y+.02*s, L*.1), hr*1.02, r*.92), ((0, y+.02*s, L*.1), (0, y+.05*s, L*.4), r*.95, r*.85), ((0, y+.1*s, L*.42), (0, y+nl*.75+.08*s, L*.42+nl*.62), nr*1.35, nr*.8)]; hd = np.array([0, y+nl*.78+.1*s, L*.42+nl*.66]); tip = hd+np.array([0, -hl*.5, hl*.8]) if kind in ('horse', 'deer') else hd+np.array([0, -hl*.25, hl*.95]); a += [(hd, tip, nr*.78, nr*.42)]; [a.append((hd+[q*nr*.45, nr*.6, -.03], hd+[q*nr*.75, nr*1.5, -.05], .035*s+.005, .012)) for q in (-1, 1)]
    ph = [walk, -walk, -walk, walk]
    for i, (x, z) in enumerate(((r*.5, L*.36), (-r*.5, L*.36), (hr*.55, -L*.42), (-hr*.55, -L*.42))):
        u = ph[i]*h*.22; b = i > 1; k0 = np.array([x, y-r*.3, z]); k1 = np.array([x, y*.52, z+u*.6+(-.06*s if b else .02*s)]); k2 = np.array([x, h*.1, z+u+(-.02*s if b else 0)]); a += [(k0, k1, r*.42 if not b else r*.55, .062*s+.01), (k1, k2, .055*s+.01, .036*s+.008), (k2, k2+[0, -h*.1+.03, .05*s], .04*s+.008, .052*s+.01)]
    tail = [((0, y+.08*s, -L*.42-hr*.8), (0, y*.55, -L*.42-hr*1.3), .05*s, .07*s if kind == 'horse' else .04)] if kind != 'ram' else []; m = Model(('fur', blob(a+tail, .04*s+.012, res, .02, seed)))
    for q in (-1, 1): m.add('eye', ball(.018*s+.008, 2, tuple(hd*.72+tip*.28+[q*nr*.62, nr*.28, 0])))
    if kind == 'horse': c = R(seed); p = np.array([[0, y+.12*s+nl*.8*t+.16*s, L*.42+nl*.62*t-.12*s] for t in np.linspace(0, 1, 90)]); m.add('leatherdark', blades(c, p+c.normal(0, .02, (90, 3))-[0, .02, 0], np.full(90, .02), np.full(90, .02), 9))
    if kind == 'ram': [m.add('horn', tube(np.stack([q*(.06+.05*np.linspace(0, 1, 26)*2), hd[1]+.09+.12*np.sin(t_ := np.linspace(.6, 6.4, 26))*np.linspace(1, .55, 26), hd[2]-.09+.12*np.cos(t_)*np.linspace(1, .55, 26)], 1), np.linspace(.045, .01, 26), 8)) for q in (-1, 1)]
    if kind == 'deer': [m.add('horn', join([tube(np.stack([q*(.05+.28*t), hd[1]+.08+.62*t, hd[2]-.06-.12*np.sin(t*3)], 1), .02*(1-t*.7), 6)]+[tube([(q*(.05+.28*b), hd[1]+.08+.62*b, hd[2]-.06-.12*math.sin(b*3)), (q*(.05+.28*b+.02), hd[1]+.08+.62*b+.2, hd[2]+.1)], [.013, .004], 5) for b in (.25, .5, .75)])) for q in (-1, 1) for t in [np.linspace(0, 1, 14)]]
    return m.done()
def bird(span=1.3, flap=.3, seed=0, col=(.95, .95, .95)): t = np.linspace(-1, 1, 21)[:, None]; c = np.linspace(-.5, 1, 6)[None]; w = (1-np.abs(t)**1.7)*.16*span+.012; X = t*span/2+0*c; Z = -c*w-.09*span*np.abs(t)**1.6; Y = flap*span*(np.abs(t)**.8*.5-np.abs(t)**2*.32)+.03*span*(1-c*c)*(1-np.abs(t)); return Model(('fur', grid_mesh(X, Y, Z).tint(col)), ('fur', ball(1, 2, (0, 0, .02*span), (.055*span, .055*span, .19*span)).tint(col)), ('horn', ball(1, 1, (0, 0, .23*span), (.014*span, .014*span, .06*span)))).done()
@cached
def golem(seed=0, h=4.5, mt='rockgrey', moss=True):
    """Stone giant of stacked blocks."""
    s = h/4.5; m = Model(); b = lambda p, z, y=0, q=0: m.add(mt, rock(4, seed+len(m.parts)*3+1, np.array(z)*s*.5, .28, False, 12), T(np.array(p)*s, y)); b((0, 2.75, 0), (2., 1.7, 1.35)); b((0, 1.85, 0), (1.3, .8, 1.)); b((0, 3.85, .25), (.95, .85, .95)); b((0, 3.5, -.1), (1.5, .7, 1.1))
    for q in (-1, 1): b((q*1.3, 3.2, 0), (1.05, 1., 1.05)); b((q*1.55, 2.35, .1), (.72, 1.15, .75)); b((q*1.6, 1.35, .3), (.95, 1.35, .95)); b((q*1.6, .62, .42), (.85, .7, .85)); b((q*.55, 1.15, 0), (.85, 1.2, .9)); b((q*.62, .32, .1), (.95, .72, 1.25)); m.add('gem', ball(.075*s, 2, (q*.2*s, 3.92*s, .72*s)))
    return m.done()
