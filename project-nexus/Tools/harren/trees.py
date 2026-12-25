"""Trees and bushes: trunk and boughs as tubes, foliage as cards with the leaf texture. The third level is a closed lump, so a far wood costs little."""
from houses import *
from plants import stems, children
def wind_cards(rng, P, D, size, centre, w=1., soft=.7, rise=.25):
    """Cards of leaves that start at P and grow along D. Normals point away from the middle of the crown, which gives soft light."""
    N = len(P); D = D/np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); r = np.cross(D, rng.normal(size=(N, 3))); r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9); z = (size*rng.uniform(.75, 1.25, N))[:, None]; h = r*z*w*.5; Q = P-D*z*.18; v = np.stack([Q-h, Q+h, Q+h+D*z, Q-h+D*z], 1); o = (P+D*z*.5)-centre; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9); g = np.cross(r, D); g *= np.sign((g*o).sum(1, keepdims=True)+1e-9); n = o*soft+g*(1-soft)+[0, rise, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); i = np.arange(N)[:, None]*4; return Mesh(v.reshape(-1, 3), np.concatenate([i+[0, 1, 2], i+[0, 2, 3]]), np.repeat(n, 4, 0), np.tile([[0, 0], [1, 0], [1, 1], [0, 1.]], (N, 1)))
def crown_shade(m, c, r):
    """Foliage deep inside the crown is darker."""
    q = np.linalg.norm((m.v-c)/r, axis=1); m.c = np.ones((len(m.v), 4), np.float32); m.c[:, 0] = np.clip(.30+.75*smooth(.25, 1.05, q)*(.75+.25*np.clip((m.v[:, 1]-c[1])/r[1]*.5+.5, 0, 1)), 0, 1); m.c[:, 1] = 0; m.c[:, 3] = 0; k = max(1, len(m.v)//4); m.c[:, 2] = np.repeat(np.random.default_rng(3).random(k), 4)[:len(m.v)] if len(m.v) % 4 == 0 else .5; return m
def lump(seed, c, r, k=2, rough=.45):
    m = ico(k); v = m.v.astype(float); f = 1+rough*(nfbm(v[:, 0]*1.9+seed*3, v[:, 1]*1.9, v[:, 2]*1.9, 2, seed)-.5)*2; v = v*f[:, None]; v[:, 1] = np.where(v[:, 1] < -.55, -.55+(v[:, 1]+.55)*.3, v[:, 1]); o = Mesh(v*r+c, m.f); o.uv = np.stack([o.v[:, 0]+o.v[:, 2], o.v[:, 1]], 1).astype(np.float32); return o
def broad(name, seed, h, spread=.5, bare=.26, green='harren_oak', bark='bark', r=.30, cards=900, size=1.15, tall=.8, dense2=.34, n1=11, n2=6, lean=.05):
    rng = R(seed); k = 7; y = np.linspace(0, 1, k); a = rng.random()*6.28; w = np.cumsum(rng.normal(0, .05, (k, 2)), 0)*h*.10; T0 = np.stack([w[:, 0]+math.cos(a)*lean*h*y**1.5, y*h*.82-.25, w[:, 1]+math.sin(a)*lean*h*y**1.5], 1)[None]; T0[0, 0, [0, 2]] = 0; R0 = (r*((1-y)**.75*.88+.12)*(1+.75*np.exp(-y*20)))[None]
    A, RA, LA = children(rng, T0, R0, n1, bare, .97, 60, spread, lambda t: .45+.75*np.sin(np.clip((t-bare)/(1-bare), 0, 1)**.7*pi*.86+.25), 6, .32, .13, .55, .03, Lbase=np.array([h*.82])); B, RB, LB = children(rng, A, RA, n2, .3, 1, 46, .5, lambda t: 1.15-.6*t, 4, .2, .16, .55, .012)
    tips = np.concatenate([B[:, 1:].reshape(-1, 3), A[:, 3:].reshape(-1, 3), T0[0, -2:]]); c = np.array([T0[0, -1, 0]*.7, h*(.5+bare*.42), T0[0, -1, 2]*.7]); ext = np.maximum(np.percentile(np.abs(tips-c), 96, axis=0), 1)+size*.4; L = []; col = [box_col('trunk', (r*1.7, h*.5, r*1.7), (T0[0, 1, 0]*.4, h*.25-.2, T0[0, 1, 2]*.4))]
    for lv, (n, sz, sg) in enumerate(((int(cards*1.45), size*.84, (9, 5, 3)), (int(cards*dense2), size*1.6, (5, 3, 0)))):
        m = Model((bark, stems(T0, R0, sg[0])), (bark, stems(A if lv == 0 else A[:, ::2], RA if lv == 0 else RA[:, ::2], sg[1]))); sg[2] and m.add(bark, stems(B, RB, 3)); i = rng.integers(0, len(tips), n); P = tips[i]+rng.normal(0, size*.28, (n, 3)); D = P-c+rng.normal(0, .5, (n, 3))*np.linalg.norm(ext)*.35; m.add(green, crown_shade(wind_cards(rng, P, D, sz, c), c, ext)); L.append(m)
    f = Model((bark, stems(T0[:, ::2], R0[:, ::2], 4))); n = 74; i = rng.permutation(len(tips))[:n] if len(tips) >= n else rng.integers(0, len(tips), n); P = c+(tips[i]-c)*.86; D = P-c+rng.normal(0, .8, (n, 3)); f.add(green, crown_shade(wind_cards(rng, P, D, size*2.7, c), c, ext))
    L.append(f); fin(name, L, col); return ext
def fin(name, L, col):
    """Trees keep their own shade in the crown; the wood gets a plain one."""
    for m in L:
        for i, (n, x) in enumerate(m.parts):
            if n in ('bark', 'harren_bark_white'): x.c = np.ones((len(x.v), 4), np.float32); x.c[:, 0] = np.clip(.45+.12*x.v[:, 1], .45, .9); x.c[:, 1:] = (0, .5, 0)
    write(name, L, col, rays=0, keepc=True)
def spruce(name, seed, h, spread=.21, green='harren_fir', rows=17, per=7, r=.2):
    """Whorls of boughs that hang a little. Close by every bough is three narrow cards, so nothing looks like one big leaf."""
    rng = R(seed); T0 = np.array([[[0, -.3, 0], [.05, h*.4, .03], [0, h*.98, 0]]]); R0 = np.array([[r*1.3, r*.75, .03]]); L = []
    for lv, (ro, pe, w) in enumerate(((int(rows*1.15), per, .52), (int(rows*.95), 6, .80))):
        P, D, S = [], [], []
        for k in range(ro):
            u = k/(ro-1); t = .07+.90*(1-(1-u)**1.5); ln = h*spread*(1-t)**.8+.38; n_ = max(4, int(round(pe*(1-t*.45))))
            for q in range(n_):
                a = q/n_*6.283+k*2.4+rng.normal(0, .22); d = -.42-.35*t**2+rng.normal(0, .10)+(.20 if q % 2 else 0); b = np.array([0, h*t+rng.normal(0, .06), 0]); v = np.array([math.cos(a), d, math.sin(a)]); l = ln*rng.uniform(.80, 1.16); P.append(b); D.append(v); S.append(l)
                if lv == 0 and ln > 1.1:
                    for s_ in (-1, 1): a2 = a+s_*rng.uniform(.50, .72); P.append(b+v*l*.26); D.append(np.array([math.cos(a2), d-.10, math.sin(a2)])); S.append(l*rng.uniform(.56, .68))
        P, D, S = np.array(P), np.array(D), np.array(S); D /= np.linalg.norm(D, axis=1, keepdims=True); up = np.array([0, 1., 0]); rt = np.cross(up, D); rt /= np.linalg.norm(rt, axis=1, keepdims=True); ro_ = rng.normal(0, .28, len(P))[:, None]; rt = rt*np.cos(ro_)+np.cross(D, rt)*np.sin(ro_); n = np.cross(D, rt); n *= np.sign(n[:, 1:2]); s = S[:, None]; W = rt*s*w*.5; mid = P+D*s*.55+n*s*.05; e = P+D*s*1.03-up*s*.17; v = np.stack([P-W, P+W, mid+W-n*s*.13, mid-W-n*s*.13, e+W*.8, e-W*.8, mid], 1); uv = np.array([[0, 0], [1, 0], [1, .52], [0, .52], [1, 1], [0, 1], [.5, .52]]); f = np.array([[0, 1, 6], [1, 2, 6], [0, 6, 3], [3, 6, 5], [6, 4, 5], [6, 2, 4]]) if lv < 2 else np.array([[0, 1, 4], [0, 4, 5]]); i = np.arange(len(P))[:, None, None]*7
        o = D*[1, 0, 1]; nn = np.repeat((n*.45+o*.65+up*.15)[:, None], 7, 1); nn[:, [0, 3, 5]] -= rt[:, None]*.3; nn[:, [1, 2, 4]] += rt[:, None]*.3; nn /= np.linalg.norm(nn, axis=2, keepdims=True); c = np.zeros((len(P), 7, 4)); c[..., 0] = np.array([.30, .30, .70, .70, 1, 1, .62]); c[..., 2] = rng.random((len(P), 1)); L.append(Model(('bark', stems(T0, R0, (7, 4, 3)[lv])), (green, Mesh(v.reshape(-1, 3), (f[None]+i).reshape(-1, 3), nn.reshape(-1, 3), np.tile(uv, (len(P), 1)), c.reshape(-1, 4)))))
    f = Model(('bark', stems(T0, R0*1.2, 3)))
    for k in range(4):
        y0 = h*(.05+.215*k); rr = h*spread*(1.10-.25*k); a = np.arange(12)*pi/6+k*.8; q_ = np.where(np.arange(12) % 2, .72, 1.05)*rr; V = np.stack([np.cos(a)*q_, y0-np.where(np.arange(12) % 2, -.05, .05)*h*.4, np.sin(a)*q_], 1); V = np.concatenate([V, [[0, y0+h*(.36 if k < 3 else .30), 0]]]); n = np.stack([np.cos(a)*.88, 0*a+.42, np.sin(a)*.88], 1); q = Mesh(V, [[i, 12, (i+1) % 12] for i in range(12)], np.concatenate([n, [[0, 1, 0]]]), np.stack([V[:, 0]+V[:, 2], V[:, 1]], 1)); q.c = np.ones((13, 4), np.float32); q.c[:, 0] = np.r_[np.where(np.arange(12) % 2, .42, .85), .75]; q.c[:, 1:] = (0, .5, 0); f.add('harren_crown_fir', q)
    L.append(f)
    fin(name, L, [box_col('trunk', (r*2, h*.4, r*2), (0, h*.2-.2, 0))])
def cone(r, h, y, seg=7, turn=0):
    a = np.linspace(0, 2*pi, seg, endpoint=False)+turn; v = np.concatenate([np.stack([np.cos(a)*r, np.full(seg, y), np.sin(a)*r], 1), [[0, y+h, 0]]]); f = [[i, seg, (i+1) % seg] for i in range(seg)]; n = np.concatenate([np.stack([np.cos(a)*.85, np.full(seg, .5), np.sin(a)*.85], 1), [[0, 1, 0]]]); return Mesh(v, f, n/np.linalg.norm(n, axis=1, keepdims=True), np.stack([v[:, 0]+v[:, 2], v[:, 1]], 1))
def bush(name, seed, r=1., h=1.1, green='harren_oak', cards=70, size=.75, flower=None):
    rng = R(seed); c = np.array([0, h*.35, 0]); L = []
    for lv, (n, sz) in enumerate(((cards, size), (int(cards*.35), size*1.6))):
        a = rng.random(n)*6.28; e = np.arcsin(rng.uniform(-.1, 1, n)); q = rng.uniform(.35, .8, n); P = np.stack([np.cos(a)*np.cos(e)*r*q, h*.25+np.sin(e)*h*.6*q, np.sin(a)*np.cos(e)*r*q], 1); m = Model((green, crown_shade(wind_cards(rng, P, P-c+[0, .25, 0], sz, c), c, np.array([r, h*.8, r])*1.1)))
        if flower: k = 60 if lv == 0 else 18; a = rng.random(k)*6.28; e = np.arcsin(rng.uniform(.1, 1, k)); p = np.stack([np.cos(a)*np.cos(e)*r*1.0, h*.3+np.sin(e)*h*.85, np.sin(a)*np.cos(e)*r*1.0], 1); o = ico(0); o = many(o, [T(x, 0, .05*rng.uniform(.8, 1.4)*(1 if lv == 0 else 1.7)) for x in p]); o.c[:] = (1, 0, .5, 0); m.add(flower, o)
        L.append(m)
    b = lump(seed, c, np.array([r, h*.75, r])*.95, 1); b.c[:, 0] = .5+.5*smooth(0, h, b.v[:, 1]); b.c[:, 1] = 0; b.c[:, 2] = .5; b.c[:, 3] = 0; L.append(Model(('harren_crown', b))); fin(name, L, [])
def all_():
    broad('tree_oak_a', 3, 12.5, .56, .24, r=.42, cards=1000, size=1.35); broad('tree_oak_b', 11, 10.5, .60, .22, green='harren_oak_dark', r=.38, cards=900, size=1.3); broad('tree_oak_c', 21, 14., .50, .30, r=.40, cards=1000, size=1.4); broad('tree_linden', 8, 11.5, .46, .27, green='harren_birch', r=.36, cards=1300, size=1.05, n1=13); broad('tree_birch_a', 31, 10.5, .30, .30, green='harren_birch', bark='harren_bark_white', r=.16, cards=520, size=.95); broad('tree_birch_b', 33, 8.5, .33, .28, green='harren_birch', bark='harren_bark_white', r=.13, cards=430, size=.9); broad('tree_blossom_a', 61, 8.6, .66, .24, green='harren_blossom', r=.34, cards=1750, size=.70, tall=.7, lean=.12); broad('tree_blossom_b', 67, 6.6, .70, .26, green='harren_blossom', r=.26, cards=1350, size=.62, tall=.7, lean=.16); broad('tree_apple', 41, 5.2, .62, .26, green='harren_oak', r=.17, cards=330, size=.85)
    spruce('tree_fir_a', 1, 17., .20, rows=21, per=9, r=.24); spruce('tree_fir_b', 2, 13., .22, rows=17); spruce('tree_fir_c', 3, 8.5, .25, rows=13, r=.14)
    bush('bush_a', 1, 1.2, 1.3); bush('bush_b', 2, .9, 1.0, 'harren_oak_dark', 60); bush('bush_rose', 3, .8, 1.0, 'harren_oak_dark', 55, .55, 'harren_petal_rose')
if __name__ == '__main__': all_()
