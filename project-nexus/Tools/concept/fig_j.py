"""Family J: other flesh. Mould, slug, thicket, two liquids, metal that grows, and a snail that carries the land."""
import numpy as np
from make import figure
import drape, forms, mats as m, sd
from forms import vol, splat, put, path, frame, scatter
from sd import *
from kit import *
FR3 = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)

@figure('J1', 'Gelbes Netz')
def j1():
    # one single cell, metres wide: veins that grow where food is and die where none is. It has climbed up into the air as a fan
    from scipy.spatial import cKDTree
    f = Fig('J1', 1.95, az=16, el=12, man=(0, 0, 0), target=(0, .2, .85), frame=2.9); g = np.random.default_rng(7)
    pts = []       # attractors on a sheet (u to the side, v along the growth); space colonisation gives the veins
    def inside(u, v): return v < 2.55+.22*np.sin(u*3.1+1)+.12*np.sin(u*8) and abs(u) < .20+.62*np.sin(np.clip(v/2.6, 0, 1)*np.pi*.62)**1.1 and (u-.28)**2+(v-1.62)**2 > .040 and (u+.38)**2+(v-1.25)**2 > .022
    while len(pts) < 1500:
        u, v = g.uniform(-1, 1), g.uniform(-.05, 2.9)
        if inside(u, v): pts.append((u, v))
    at = np.array(pts); nd = [np.array([.0, -.12])]; par = [-1]; alive = np.ones(len(at), bool); step = .034
    for _ in range(260):
        T = cKDTree(np.array(nd)); d, i = T.query(at[alive]); s = {}
        for a, k, q in zip(at[alive], i, d):
            if q < .5: s.setdefault(k, []).append((a-nd[k])/max(q, 1e-6))
        new = 0
        for k, v in s.items():
            e = np.mean(v, 0)+g.normal(0, .12, 2); e /= max(np.linalg.norm(e), 1e-9); p = nd[k]+e*step
            if min(np.linalg.norm(p-nd[j]) for j in ([par[k], k] if par[k] >= 0 else [k])) > step*.5: nd.append(p); par.append(k); new += 1
        d, _i = cKDTree(np.array(nd)).query(at); alive = d > .040
        if not new or not alive.any(): break
    nd = np.array(nd); w = np.zeros(len(nd)); ch = np.bincount([p for p in par if p >= 0], minlength=len(nd)); w[ch == 0] = 1
    for k in range(len(nd)-1, 0, -1): w[par[k]] += w[k]
    rad = .0042*w**.40; rad = np.minimum(rad, .046)
    def lift(q):       # the sheet lies on the ground behind, rises and leans forward like a wave
        u, v = q[..., 0], q[..., 1]; a = np.clip((v-.35)/2.2, 0, 1); y = -1.05+np.minimum(v, .55)*1.1+.45*np.sin(a*np.pi*.95)+.16*np.cos(u*2.6)*a; zz = np.maximum(0, v-.42)*.86*(1-.10*a)+.018; return np.stack([u*1.28*(1+.12*a), y+u*u*.30*a, zz], -1)
    X_ = lift(nd); seg = [(k, par[k]) for k in range(1, len(nd))]; root = np.zeros(len(nd), int); bl = np.arange(len(nd)); near = {(min(a, b), max(a, b)) for a, b in seg}; pairs = cKDTree(nd).query_pairs(.080); g2 = lambda a, b: any(x == b or (par[x] == b if par[x] >= 0 else False) for x in (par[a], par[par[a]] if par[a] >= 0 else -1)) or any(x == a for x in (par[b], par[par[b]] if par[b] >= 0 else -1)); lk = [(a, b) for a, b in pairs if (a, b) not in near and not g2(a, b) and g.random() < .34]; P0 = np.concatenate([X_[[a for a, b in seg]], X_[[a for a, b in lk]]]); P1 = np.concatenate([X_[[b for a, b in seg]], X_[[b for a, b in lk]]]); r0 = np.r_[rad[[a for a, b in seg]], np.full(len(lk), .0042)]; r1 = np.r_[rad[[b for a, b in seg]], np.full(len(lk), .0042)]
    t = np.linspace(0, 1, 7); c = (P0[:, None]*(1-t)[None, :, None]+P1[:, None]*t[None, :, None]).reshape(-1, 3); r = (r0[:, None]*(1-t)+r1[:, None]*t).reshape(-1); T = cKDTree(c); lo, hi = c.min(0)-.06, c.max(0)+.06
    # skin between the finest veins at the growing rim
    U_, V_ = np.meshgrid(np.linspace(-1, 1, 260), np.linspace(.2, 2.75, 330)); q = np.stack([U_.ravel(), V_.ravel()], 1); tb = 2.55+.22*np.sin(q[:, 0]*3.1+1)+.12*np.sin(q[:, 0]*8); ab = .20+.62*np.maximum(np.sin(np.clip(q[:, 1]/2.6, 0, 1)*np.pi*.62), 0)**1.1; ho = cKDTree(np.random.default_rng(3).uniform((-1, .2), (1, 2.8), (900, 2))).query(q)[0]; dd = np.minimum(tb+.03+.025*np.sin(q[:, 0]*46)-q[:, 1], (ab+.02-np.abs(q[:, 0]))*1.3); keep = (dd > 0) & (dd < .25) & (ho > .020+.045*np.clip(dd/.25, 0, 1)) & (q[:, 1] > .5); sk = lift(q[keep]); S = cKDTree(sk)
    def ev(x):
        d, i = T.query(x, 6, workers=4); e = (d-r[i]); k = .014; o = e[:, 0]
        for j in range(1, 6): h_ = np.maximum(k-np.abs(o-e[:, j]), 0)/k; o = np.minimum(o, e[:, j])-h_*h_*k*.18
        s = S.query(x, 1, workers=4)[0]-.0068; h_ = np.maximum(.012-np.abs(o-s), 0)/.012; return np.minimum(o, s)-h_*h_*.003
    b = vol(ev, lo, hi, .0062, attr=lambda x: (lambda d, i: np.stack([r[i]*20, np.exp(-d*30), 0*d, 0*d], 1))(*T.query(x, 1, workers=4)), ah=3)
    f.add(b, Mat('let th=clamp(a.x,0.,1.); let f=fbm(q*22.); let g=fbm(q*90.); M.col=mix(vec3f(.92,.72,.10),vec3f(.86,.44,.018),sst(.05,.55,th)); M.col=mix(M.col,vec3f(.95,.86,.42),sst(.62,.8,g)*.5); M.col*=.80+.35*f; M.rough=.26; M.coat=.65; M.f0=.04; M.sss=.010; M.ssc=vec3f(1.,.55,.06); M.tl=.30; M.th=.008;', '(.0016*fbm(q*70.))'))
    s = m.wood('#6d5b46', '#2c2118', scale=1.5, rough=.75); fl = [(V(-.72, .52, .02), 8), (V(.55, .62, .02), -20), (V(.12, .74, .02), 35)]; f.add(U(0, *[ell(V(*c), (.020, .011, .008), rot(0, 0, a)) for c, a in [(V(g.normal(.0, .5), g.uniform(.1, .9), .007), g.uniform(0, 180)) for _ in range(34)]]), m.flat('#cdb488', .7)); return f        # oat flakes: what it is looking for

def arcs(a, b): g = np.random.default_rng(3); return U(0, *[tube([a+(b-a)*t+g.normal(0, .045, 3)*np.sin(t/.36*np.pi) for t in np.linspace(0, .36, 8)], [.0035, .0025]) for _ in range(5)])
@figure('J2', 'Nesseldieb')
def j2(ke=1.):
    # a sea slug on land. The coloured fingers on its back carry weapons it has eaten from others
    f = Fig('J2', 1.05, az=62, man=(0, 0, 0), target=(0, .1, .5), frame=2.5); g = np.random.default_rng(4); sp_ = spline([(0, -1.18, .035), (.02, -.85, .10), (.04, -.45, .19), (.0, -.02, .24), (-.03, .36, .27), (-.02, .66, .42), (.0, .84, .60)], 10); rr = np.interp(np.linspace(0, 1, len(sp_)), [0, .12, .35, .6, .78, .92, 1], [.012, .055, .125, .165, .150, .135, .115]); core = tube(sp_, rr, .10)
    foot = lambda x: np.interp(x[:, 1], sp_[:, 1], sp_[:, 0]); wid = lambda y: np.interp(y, [-1.24, -.9, -.4, .1, .42, .60], [.015, .13, .27, .30, .22, .03])
    def ev(x):
        d = core.ev(x); y = x[:, 1]; rf = .030*np.sin(y*26+np.sign(x[:, 0])*1.1)+.016*np.sin(y*61+1.); dx = np.abs(x[:, 0]-foot(x)); w = np.maximum(wid(y), .002); u = np.clip(dx/w, 0, 1.4); zf = .020+u**3*rf*.9+u*u*.018; e = np.maximum(np.abs(x[:, 2]-zf)-(.017-.010*np.clip(u, 0, 1)), dx-w*(1+.05*np.sin(y*43))); e = np.maximum(e, np.maximum(-1.24-y, y-.62))*.7; k = .12; h = np.maximum(k-np.abs(d-e), 0)/k; d = np.minimum(d, e)-h*h*k*.25; hd = np.sqrt((((x-V(0, .86, .62))/V(1.05, 1., .85))**2).sum(1))-.135; k = .07; h = np.maximum(k-np.abs(d-hd), 0)/k; return np.minimum(d, hd)-h*h*k*.25
    b = vol(ev, (-.42, -1.30, -.02), (.42, 1.06, .80), .0062); line = 'let c=abs(q.x); let mid=sst(.030,.018,abs(q.x-.02*sin(q.y*2.)))*sst(-1.1,-.9,q.y);'
    f.add(b, Mat(line+' let f=fbm(q*9.); let g=fbm(q*44.); let up=sst(.02,.10,p.z); M.col=mix(vec3f(.80,.74,.80),vec3f(.60,.50,.66),f*.9); let sp=vor(q*vec3f(26.,18.,26.)); M.col=mix(M.col,vec3f(.42,.16,.44),sst(.30,.20,sp.x)*step(.45,sp.z)*.75); let rim=sst(.060,.020,p.z)*sst(.10,.2,abs(q.x)); M.col=mix(M.col,vec3f(.90,.42,.06),rim*.9); M.rough=.24+.1*g; M.coat=.75; M.sss=.016; M.ssc=vec3f(1.,.55,.62); M.f0=.04;', '(.0022*fbm(q*60.)+.0014*fbm(q*140.))'))
    idx = np.arange(len(sp_)); it = []; P_ = []
    for row, (y0, n) in enumerate([(y, 11) for y in np.linspace(-.92, .50, 17)]):
        i = np.interp(y0, sp_[:, 1], idx); c = np.array([np.interp(i, idx, sp_[:, q]) for q in range(3)]); r = np.interp(i, idx, rr); dy = np.interp(i, idx, np.gradient(sp_[:, 2])/np.maximum(np.gradient(sp_[:, 1]), 1e-3)); tn = nrm(V(0, 1, dy)); up = nrm(np.cross(V(1, 0, 0), tn)); amt = np.sin(np.clip((y0+1.05)/1.65, 0, 1)*np.pi)**.6
        for k in range(n):
            a = np.radians(-86+172*k/(n-1)+g.normal(0, 4)); 
            if abs(np.degrees(a)) < 11: continue
            o = V(np.sin(a), 0, 0)+up*np.cos(a); p = c+o*r*.93+tn*g.normal(0, .020); L = (.34+.66*np.clip((ke-(.55-y0)/1.6*.62)/.38, 0, 1))*(.13+.19*amt)*(1.12-.35*abs(a)/1.5)*g.uniform(.82, 1.15); w = np.sin(y0*7.+k*.5)*.22; d = nrm(o+tn*(-.42+w)+V(0, 0, .16)+g.normal(0, .07, 3)); R = np.stack([nrm(np.cross(d, tn)), np.cross(d, nrm(np.cross(d, tn))), d], 1); R[:, 0] = np.cross(R[:, 1], d); it.append((p, R, L))
    cer = tube([(0, 0, -.04), (0, .015, .22), (0, .02, .50), (0, -.01, .78), (0, -.06, 1.0)], [.055, .080, .098, .074, .020], .03, smooth=4)
    f.add(Inst(cer, it), Mat('let z=a.z; let f=fbm(vec3f(a.xy*20.,a.z*9.)+a.w*50.); var c=mix(vec3f(.30,.10,.34),vec3f(.030,.085,.42),sst(.05,.32,z)); c=mix(c,vec3f(.025,.30,.52),sst(.35,.62,z)); c=mix(c,vec3f(.93,.36,.035),sst(.70,.745,z)); c=mix(c,vec3f(.95,.90,.78),sst(.86,.90,z)); c=mix(vec3f(.74,.66,.72),c,sst(-.04,.10,p.y-LIM)); M.col=c*(.72+.5*f); M.rough=.20; M.coat=.8; M.sss=.010; M.ssc=vec3f(.7,.6,1.); M.f0=.04;', None))
    f.parts[-1] = (f.parts[-1][0], Mat(f.parts[-1][1].code.replace('LIM', F(.62-2.0*ke)), None), None)
    if ke < .5:      # the weapon of someone else, about to be eaten
        a, b = V(-.10, 1.22, .02+.30*(1-2*ke)), V(.55, 1.75, .60); f.add(cone(b, a+(b-a)*.30, .016, .014), m.wood('#7a5534')); f.add(cone(a+(b-a)*.30, a, .030, .002), m.glow((.25, .60, 1.), 5.)); f.add(arcs(a, b), m.glow((.35, .65, 1.), 6.))
    rh = tube([(0, 0, -.02), (0, .02, .10), (0, .015, .20), (0, -.01, .30)], [.026, .024, .021, .006], .02, smooth=5).disp('sst(.05,.09,p.z)*sin(p.z*190.)', .0055); hm = Mat('M.col=mix(vec3f(.62,.50,.66),vec3f(.92,.40,.05),sst(.04,.12,q.z)); M.col=mix(M.col,vec3f(.96,.92,.82),sst(.235,.27,q.z)); M.rough=.25; M.coat=.6; M.sss=.006; M.ssc=vec3f(1.,.6,.5);')
    for s in (1, -1): t, R = V(s*.060, .86, .705), rot(12, s*16, 0); f.add(rh.at(t, R), hm, (t, R)); 
    tn_ = Mat('M.col=mix(vec3f(.70,.62,.72),vec3f(.95,.86,.80),sst(.0,1.,length(q)*3.5)); M.rough=.22; M.coat=.7; M.sss=.010; M.ssc=vec3f(1.,.6,.6);'); f.add(U(.02, *[tube([(s*.07, .92, .57), (s*.15, 1.04, .555), (s*.235, 1.10, .62), (s*.30, 1.06, .72)], [.030, .024, .017, .006], smooth=6) for s in (1, -1)]), tn_, (V(0, .9, .57), np.eye(3))); f.add(drape.sheet(np.stack([np.stack([.03*np.sin(np.linspace(-3.6, -1.25, 40)*5)+x, np.linspace(-3.6, -1.25, 40), 0*np.linspace(0, 1, 40)+.0025], 1) for x in np.linspace(-.20, .20, 9)], 1), .003, .006, k=2), Mat('M.col=vec3f(.62,.615,.61); M.rough=.05; M.coat=1.; M.f0=.05;', '(.0008*fbm(q*30.))')); return f

@figure('J3', 'Steppenläufer')
def j3():
    # a thicket the wind rolls along. What it meets stays hanging in it, and in the middle someone is breeding
    f = Fig('J3', 1.75, az=18, man=(0, 0, 0), target=(0, 0, .85), frame=2.4); g = np.random.default_rng(11); R0 = .80; c = V(0, 0, R0+.02); base = V(.05, -.10, -.12); P_ = []; r = []
    def grow(p, d, L, n, r0, lv, spin):
        q = [p]; 
        for i in range(n):
            o = q[-1]; rad = np.linalg.norm(o); out = o/max(rad, 1e-6); t = nrm(np.cross(spin, out)); k = np.clip((rad/R0-.55)/.42, 0, 1); d = nrm(d+g.normal(0, .16, 3)+(t*1.1-out*.9)*k*.42); q.append(o+d*L/n)
        q = np.array(q); i = np.linspace(0, n, 25); P_.append(np.stack([np.interp(i, np.arange(n+1), q[:, a]) for a in range(3)], 1)); r.append(np.linspace(r0, r0*.42, 25))
        if lv:
            for _ in range(3 if lv > 1 else 3): j = g.integers(int(n*.25), n); dd = nrm(q[j]-q[j-1]+g.normal(0, .55, 3)); grow(q[j], dd, L*g.uniform(.45, .72), max(8, int(n*.7)), r0*.55, lv-1, spin)
    for k in range(34): d = nrm(g.normal(size=3)); grow(base+d*.06, d, g.uniform(1.0, 1.5), 22, .0135, 2, nrm(d+g.normal(0, .7, 3)))
    b = drape.strands(np.array(P_), np.array(r), h=.0052, k=2); X_ = lambda n: n.at(c); f.add(X_(b), Mat('let f=fbm(q*8.); let g=n3(q*120.); let rad=length(q); M.col=mix(vec3f(.36,.10,.045),vec3f(.62,.47,.27),sst(.18,.62,rad+.25*(f-.5))); M.col=mix(M.col,vec3f(.70,.62,.44),sst(.68,.82,rad)*.6); M.col*=.65+.6*g; M.rough=.75; M.f0=.03; M.tl=.10; M.th=.003;', None), (c, np.eye(3)))
    nb = V(.03, .10, -.10); nest = [nb+np.stack([np.cos(t+k)*(.150+.022*np.sin(3*t+k*2)), np.sin(t+k)*(.150+.022*np.cos(2*t+k)), -.035+.030*np.sin(t*2+k*1.7)+.008*k*.5], 1) for k, t in ((k, np.linspace(0, 6.1, 40)) for k in range(12))]; f.add(X_(drape.strands(np.array(nest), .0075, .006, h=.0042)), m.flat('#8a6a3c', .85)); f.add(X_(U(0, *[ell(nb+V(a, b_, .012), (.040, .040, .053), rot(70, 0, w)) for a, b_, w in ((-.045, .02, 30), (.050, .03, -40), (.0, -.045, 90))])), Mat('let s=vor(q*60.); M.col=mix(vec3f(.42,.58,.60),vec3f(.13,.10,.08),sst(.34,.22,s.x)*step(.55,s.z)); M.rough=.35; M.coat=.3; M.sss=.003; M.ssc=vec3f(1.,.9,.8);'))
    hang = lambda d, k: nrm(V(*d))*R0*k; w1 = hang((-.55, .62, .35), .92); f.add(X_(ribbon([w1, w1+V(-.12, .06, .02), w1+V(-.26, .02, .10), w1+V(-.36, .08, .05), w1+V(-.52, .0, .16)], .055, (0, .3, 1), wave=.02, twist=170, seed=3)), m.cloth('#2c5f8f', None, weave=700, tl=.25)); w2 = hang((.50, .72, .10), .90); f.add(X_(box((0, 0, 0), (.090, .0022, .060)).at(w2, rot(12, 28, -24))), Mat('let f=fbm(q*20.); M.col=vec3f(.80,.74,.60)*(.8+.3*f); M.rough=.8; M.tl=.2;')); f.add(X_(ell((0, .0035, .0), (.013, .004, .013)).at(w2, rot(12, 28, -24))), m.wax('#8f1f1a'))
    w3 = hang((-.12, .86, -.42), .95); f.add(X_(U(.001, torus((0, 0, .075), .026, .0055, rot(90, 0, 0)), cyl((0, 0, -.065), (0, 0, .050), .0055), box((.014, 0, -.052), (.014, .003, .011)), box((.012, 0, -.028), (.011, .003, .006))).at(w3, rot(20, -35, 10))), m.brass(.3)); w4 = hang((.30, .55, .72), .97); fe = [w4+V(0, 0, 0)+V(.02, .02, 1)*t*.0 for t in (0,)]; q = V(.55, .25, .80); q = nrm(q); f.add(X_(I(0, ell((0, 0, .13), (.030, .0022, .14)), box((0, 0, .13), (.04, .01, .14))).at(w4, look(q, (0, 1, 0)))), Mat('let s=sst(.10,.0,abs(fract((q.z*8.+abs(q.x)*14.))-.5)); M.col=mix(vec3f(.10,.09,.085),vec3f(.80,.78,.74),step(.13,abs(q.x)*2.+fract(q.z*7.)*.12)*.0+sst(-.02,.02,q.z-.15)); M.col*=.85+.3*s; M.rough=.6; M.sheen=.5;'), (w4, look(q, (0, 1, 0)))); f.add(U(0, *[ell((g.normal(-.0, .25), -1.0-g.uniform(0, 1.2), .006), (.030, .0045, .004), rot(0, 0, g.uniform(0, 180))) for _ in range(26)]), m.flat('#a5814d', .8)); return f

@figure('J4', 'Zwietropf')
def j4():
    # two liquids in one skin that can not mix and have to agree on every step
    f = Fig('J4', 1.55, az=12, man=(0, 0, 0), target=(0, 0, .75), frame=2.3); g = np.random.default_rng(8)
    sk = U(.34, ell((0, -.06, .36), (.60, .52, .37)), ell((.06, .06, .82), (.38, .35, .42)), ball((.17, .16, 1.20), .20)); arm = tube([(-.36, .10, .58), (-.62, .24, .66), (-.80, .32, .58)], [.17, .115, .105], .06, smooth=5); sk = U(.18, sk, arm); f.add(sk.disp('sin(p.x*7.+1.)*sin(p.y*6.)*sin(p.z*8.+2.)', .010), Mat('M.col=vec3f(1.); M.rough=.015; M.abso=vec3f(.35,.16,.24);', '(.0010*fbm(p*7.))', ior=1.30, eps=.0014))
    am = U(.20, ell((-.17, .0, .34), (.27, .26, .22)), ell((-.02, .06, .74), (.20, .19, .21)), ball((-.44, .13, .61), .080), tube([(-.02, .06, .74), (-.10, .16, .96), (.05, .22, 1.10), (.19, .10, 1.17), (.14, -.02, 1.24)], [.15, .105, .072, .050, .022], .04, smooth=6), tube([(-.17, 0, .40), (-.03, .05, .62), (.0, .05, .78)], [.12, .08, .12], smooth=4), tube([(-.25, .02, .45), (-.44, .13, .60), (-.66, .25, .645)], [.10, .055, .045], smooth=4)); bl = U(.16, ell((.27, -.06, .30), (.25, .27, .20)), ell((.22, .02, .66), (.13, .14, .20)), tube([(.26, -.02, .36), (.24, .02, .55), (.24, -.02, .74), (.16, -.10, .94), (.02, -.04, 1.06)], [.11, .080, .090, .062, .022], smooth=5), ell((-.05, -.24, .20), (.24, .14, .10)))
    dr = [ball(p, r) for p, r in zip(scatter(26, (-.5, -.4, .12), (.5, .4, 1.25), .085, 5, lambda p: sk.ev(p[None])[0] < -.055 and am.ev(p[None])[0] > .035 and bl.ev(p[None])[0] > .035), g.uniform(.010, .034, 26))]
    A = Mat('let f=fbm(p*6.); M.col=mix(vec3f(.93,.30,.020),vec3f(.98,.55,.07),f); M.rough=.10; M.coat=.6; M.sss=.020; M.ssc=vec3f(1.,.45,.08);'); B = Mat('let f=fbm(p*6.); M.col=mix(vec3f(.010,.10,.20),vec3f(.02,.30,.38),f); M.rough=.10; M.coat=.6; M.sss=.014; M.ssc=vec3f(.2,.8,1.);'); f.add(C(.012, am, bl.grow(.012)), A); f.add(bl, B); f.add(U(0, *dr[::2]), A); f.add(U(0, *dr[1::2]), B)
    pud = [((.10, -.95, .0), .13), ((-.08, -1.25, .0), .085), ((.05, -1.50, 0), .05), ((.62, .22, 0), .07), ((-.75, .02, 0), .06)]; f.add(U(.04, *[ell(c, (r, r*.85, r*.24)) for c, r in pud]), Mat('M.col=vec3f(1.); M.rough=.015; M.abso=vec3f(.35,.16,.24);', None, ior=1.30, eps=.0014)); f.add(U(0, *[ell(V(*c)+V(.01, 0, r*.05), (r*.45, r*.38, r*.10)) for c, r in pud[::2]]), A); f.add(U(0, *[ell(V(*c)+V(.01, 0, r*.05), (r*.45, r*.38, r*.10)) for c, r in pud[1::2]]), B); return f

@figure('J5', 'Wismut')
def j5():
    # metal that orders itself: every surface is a staircase. What it touches falls into step
    f = Fig('J5', 2.35, az=30, man=(0, 0, 0), target=(0, 0, 1.15), frame=2.9); g = np.random.default_rng(6); its = []
    def hopper(t, R, a, s, seed):      # nested frames on six faces, each turn a little lower; one corner runs ahead like a spiral
        q = np.random.default_rng(seed); t = V(t); a = V(a); n = max(3, int(min(a)*.86/s)); its.append(put(box((0, 0, 0), a*.44, .002), t, R, 1, (0, .1, q.random(), 0)))
        for ax in range(3):
            u, v = [i for i in range(3) if i != ax]
            for sg in (1, -1):
                for k in range(n):
                    dep = a[ax]*(1-.070*k)-(k*s*.50); hu, hv = a[u]-k*s, a[v]-k*s
                    if min(hu, hv) < s*.8 or dep < a[ax]*.42: break
                    w = s*.46; 
                    for side in range(4):
                        c = np.zeros(3); h = np.zeros(3); c[ax] = sg*(dep*.5+a[ax]*.25); h[ax] = dep*.5-a[ax]*.25+w*(.25 if (side+k) % 4 else .55)
                        if side < 2: c[u] = (1 if side else -1)*(hu-w); h[u] = w; h[v] = hv
                        else: c[v] = (1 if side == 3 else -1)*(hv-w); h[v] = w; h[u] = hu
                        its.append(put(box(c, h, .0022), t, R, 1, (dep/a[ax], k/n, q.random(), side*.25)))
    for c, r, a, s in (((-.18, -.05, .66), (18, 38, 14), (.42, .40, .44), .066), ((-.62, .02, 1.20), (-10, 24, 34), (.29, .27, .31), .050), ((-.93, .10, 1.64), (16, -12, 20), (.19, .19, .21), .038), ((-1.13, .16, 1.96), (4, 30, 44), (.125, .12, .13), .028), ((-1.25, .20, 2.18), (20, 8, 12), (.075, .075, .08), .020), ((.46, .06, .44), (-14, 16, 40), (.27, .26, .29), .048), ((.84, .14, .24), (6, -26, 12), (.18, .17, .19), .036), ((1.10, .24, .11), (0, 0, 32), (.105, .10, .11), .024), ((-.42, .34, .20), (0, 0, 20), (.21, .19, .20), .040), ((.12, .46, .13), (0, 0, -22), (.15, .16, .13), .030), ((-.66, -.18, .24), (0, 0, 40), (.22, .20, .24), .042), ((.16, .20, 1.16), (30, 12, 52), (.15, .14, .16), .030)): hopper(c, rot(*r), a, s, int(1000*abs(c[0])))
    b = splat(its, .0056, k=0, ah=3, band=.028); f.add(b, Mat('let h=a.y*1.25+fbm(p*2.4)*1.5+a.w*.10; let ph=6.2831853*h; let ir=vec3f(.60,.52,.44)+vec3f(.27,.22,.27)*cos(vec3f(ph,ph+1.9,ph+3.9)); let f=fbm(q*30.); M.col=mix(ir,vec3f(.64,.60,.56),.18+sst(.50,.80,f)*.45)*mix(.45,1.12,sst(-.35,.30,gC)); M.col=clamp(M.col,vec3f(.03),vec3f(.92)); M.metal=.72; M.rough=.27+.18*f;', '(.0009*step(.5,fract(q.z*46.))*0.+.0004*fbm(q*120.))'))
    fl = [];
    for _ in range(46): r = g.uniform(.35, 1.05); w = g.uniform(0, 2*np.pi); s = g.uniform(.010, .034); fl.append((V(np.cos(w)*r, np.sin(w)*r, s*.5), V(s, s, s*.5)*V(1, g.uniform(.5, 1), 1), rot(0, 0, 18), .001))      # the ground around it begins to fall into squares
    f.add(Boxes(fl), Mat('let ph=6.2831853*(a.w*3.1+.2); M.col=vec3f(.58,.52,.45)+vec3f(.24,.20,.25)*cos(vec3f(ph,ph+1.9,ph+3.9)); M.metal=.72; M.rough=.3;')); return f

@figure('J6', 'Landschnecke')
def j6():
    # a hand high. Its house is the land it has crossed, rolled up; whoever reads the shell knows the way
    f = Fig('J6', 1.62, az=76, unit=.2, man=(-1.02, 1.9, -96), fixed=True, target=(0, .08, .98), frame=3.15); g = np.random.default_rng(3); n = 420; t = np.linspace(0, 1, n); tw = 2.75*2*np.pi; a = t*tw; k = np.log(9.0)/tw; Rm = .60; rad = Rm*np.exp(-k*(tw-a)); 
    def curve(a): r = Rm*np.exp(-k*(tw-a)); w = r*.60; return r, w      # one wind of the shell: distance from the axis, half width
    c0 = V(.0, -.10, .86); ex = lambda x: x-c0       # shell axis along x (across the walk)
    def coil(x):
        q = ex(x); y, z, s = q[:, 1], q[:, 2], q[:, 0]; ang = np.arctan2(z, -y)+np.radians(150); rr = np.sqrt(y*y+z*z); best = np.full(len(x), 9.); A_ = np.zeros(len(x)); S_ = np.zeros(len(x)); W_ = np.ones(len(x))
        for w in range(-1, 4):
            aa = tw-((-ang) % (2*np.pi))-w*2*np.pi; ok = (aa > 0) & (aa <= tw+.0); aa = np.clip(aa, .02, tw); r = Rm*np.exp(-k*(tw-aa)); hw = r*.62; hr = r*.46; mid = r*.72; off = (tw-aa)/tw*.10; d = np.sqrt(((rr-mid)/hr)**2+((np.abs(s)-off*0)/(hw+.02))**2); e = (d-1)*np.minimum(hr, hw); e = np.where(ok, e, np.maximum(e, 0)+.03+np.abs(rr*0)); b = e < best; best = np.where(b, e, best); A_ = np.where(b, aa/tw, A_); S_ = np.where(b, s/(hw+.02), S_); W_ = np.where(b, hr, W_)
        return best, A_, S_, W_
    def land(A_, S_): return .5+.5*np.sin(A_*97+3*np.sin(S_*2.2))*np.cos(S_*3.1+A_*31)
    def riv(A_, S_): return np.abs(S_-.42*np.sin(A_*38+1.2)-.10*np.sin(A_*91))
    def ev(x): d, A_, S_, W_ = coil(x); hl = land(A_, S_); rv = np.clip(1-riv(A_, S_)/.10, 0, 1); return d-W_*(.13*np.clip(hl-.45, 0, 1)-.075*rv)
    b = vol(ev, (-.50, -.92, .12), (.50, .78, 1.62), .0072, slack=2., attr=lambda x: (lambda q: np.stack([q[1]*4, q[2], land(q[1], q[2]), riv(q[1], q[2])], 1))(coil(x)), ah=2); f.shell_ = (b, coil)
    lm = Mat('let A=a.x*.25; let S=a.y; let hl=a.z; let rv=a.w; let u=vec2f(A*42.,S*3.4); let cell=vor(vec3f(u*1.35,.5)); let f=fbm(q*26.); let g=n3(q*170.); let row=.5+.5*sin((u.x*cos(cell.z*6.)+u.y*sin(cell.z*6.))*34.); var c=mix(vec3f(.17,.30,.075),vec3f(.36,.42,.11),f); c=mix(c,vec3f(.62,.45,.13)*(.72+.45*row),step(.60,cell.z)); c=mix(c,vec3f(.26,.145,.065)*(.6+.6*row),step(.84,cell.z)); c=mix(c,vec3f(.075,.15,.045),sst(.055,.02,cell.y-cell.x)*.9); c=mix(c,vec3f(.10,.19,.055)*(.6+.8*g),sst(.62,.80,hl)); c=mix(c,vec3f(.45,.41,.36)*(.7+.5*g),sst(.90,.985,hl)); c=mix(c,vec3f(.55,.48,.33),sst(.17,.13,rv)); c=mix(c,vec3f(.045,.17,.24),sst(.095,.075,rv)); M.col=c; M.rough=mix(.85,.07,sst(.095,.075,rv)); M.coat=sst(.095,.075,rv); M.f0=.04;', '(.0035*fbm(q*50.)+.0022*n3(q*150.))'); f.add(b, lm); f.add(ell(c0, (.115, .085, .085)).disp('fbm(p*30.)', .012), Mat('M.col=mix(vec3f(.30,.24,.18),vec3f(.20,.28,.09),fbm(q*22.)); M.rough=.8;'))
    # trees along the ridges, a village at the mouth
    from scipy.interpolate import RegularGridInterpolator as RI
    def ground(A_, S_):       # point of the surface above shell coordinates
        aa = A_*tw; r = Rm*np.exp(-k*(tw-aa)); hw, hr, mid = r*.62+.02, r*.46, r*.72; an = aa-np.radians(150)-(tw % (2*np.pi)); th = an; o = V(0, -np.cos(th), np.sin(th)); s = S_*hw; e = np.sqrt(max(0, 1-S_**2)); p = c0+o*(mid+hr*e)+V(s, 0, 0); nn = nrm(o*e/hr+V(S_/hw, 0, 0)); 
        for _ in range(4): p = p-nn*b.ev(p[None])[0]
        return p, nn, r
    tr = []; ho = []
    for A_ in np.linspace(.72, .995, 210):
        S_ = g.uniform(-.85, .85)
        if land(np.array([A_]), np.array([S_]))[0] > .60 and riv(np.array([A_]), np.array([S_]))[0] > .2: p, nn, r = ground(A_, S_); s = r*.058*g.uniform(.7, 1.2); tr.append((p, look(nrm(nn+V(0, 0, .25)), (0, 1, .1)), s))
    cone_ = rev([(0, 0), (.16, 0), (.16, .25), (.52, .28), (.30, .75), (.38, .78), (.18, 1.2), (.24, 1.24), (0, 1.85)], .03); f.add(Inst(cone_, tr), Mat('let f=n3(a.xyz*9.); M.col=mix(vec3f(.020,.060,.022),vec3f(.085,.15,.045),f)*(.8+.5*h11(a.w*77.)); M.col=mix(M.col,vec3f(.12,.07,.04),step(a.z,.25)); M.rough=.85;'))
    for A_, S_, s in ((.965, -.32, 1.), (.975, .06, .8), (.952, -.10, .75), (.984, -.22, .7)): p, nn, r = ground(A_, S_); R = look(nn, (.3, 1, .2)); ho.append((p, R, r*.085*s))
    f.add(Inst(box((0, 0, .35), (.45, .6, .38), .02), ho), m.flat('#d9cdb4', .8)); f.add(Inst(ext([(-.58, .70), (0, 1.25), (.58, .70)], .68, R=FR3), ho), m.flat('#8c3b24', .8))
    # the animal
    sp_ = spline([(0, -1.02, .035), (0, -.70, .075), (0, -.25, .13), (0, .20, .16), (0, .58, .17), (0, .86, .27), (0, 1.02, .46)], 8); body = tube(sp_, np.interp(np.linspace(0, 1, len(sp_)), [0, .2, .5, .75, .9, 1], [.012, .07, .15, .165, .135, .105]), .09); ft = lambda x: np.interp(x[:, 1], [-1.06, -.6, 0, .55, .80, .92], [.01, .13, .23, .25, .18, .04])
    def ev2(x):
        d = body.ev(x); w = ft(x)*(1+.05*np.sin(x[:, 1]*33)); e = np.maximum(np.abs(x[:, 2]-.028)-.026, np.abs(x[:, 0])-w); e = np.maximum(e, np.maximum(-1.06-x[:, 1], x[:, 1]-.92))*.7
        for q, r, k in ((e, 0, .12), (np.sqrt((((x-V(0, .02, .34))/V(.24, .36, .26))**2).sum(1))-1, .24, .10)): q = q*(r or 1); h = np.maximum(k-np.abs(d-q), 0)/k; d = np.minimum(d, q)-h*h*k*.25
        return d
    sm = Mat('let c=vor(q*vec3f(40.,25.,40.)); let f=fbm(q*10.); let g=sst(.0,.35,c.y-c.x); M.col=mix(vec3f(.27,.185,.115),vec3f(.50,.38,.25),g*.6+.5*f); M.col=mix(M.col,vec3f(.60,.50,.36),sst(.10,.02,p.z)*.6); M.rough=.26; M.coat=.7; M.sss=.012; M.ssc=vec3f(1.,.65,.4);', '(.0052*sst(.0,.45,vor(q*vec3f(40.,25.,40.)).y-vor(q*vec3f(40.,25.,40.)).x)+.0015*fbm(q*70.))'); f.add(vol(ev2, (-.34, -1.10, -.01), (.34, 1.18, .66), .0062), sm)
    ey = []; 
    for s in (1, -1): f.add(U(.03, tube([(s*.050, 1.02, .52), (s*.085, 1.09, .68), (s*.13, 1.11, .84), (s*.155, 1.17, .95)], [.040, .024, .019, .021], .02, smooth=5), tube([(s*.050, 1.08, .42), (s*.085, 1.18, .37), (s*.10, 1.23, .32)], [.028, .017, .014], .02, smooth=4)), sm); ey.append(ball((s*.158, 1.178, .962), .030))
    f.add(U(0, *ey), m.flat('#0d0a08', .08, coat=1)); yy = np.linspace(-4.2, -.8, 60); f.add(drape.sheet(np.stack([np.stack([.10*np.sin(yy*2.2)*np.clip(-yy-1, 0, 1)+x, yy, 0*yy+.004], 1) for x in np.linspace(-.17, .17, 9)], 1), .004, .010, k=2), Mat('let r=abs(q.x-.10*sin(q.y*2.2)*clamp(-q.y-1.,0.,1.)); M.col=vec3f(.60,.595,.585); M.col=mix(M.col,vec3f(.17,.30,.075),sst(.62,.7,fbm(q*vec3f(9.,7.,1.)+3.))); M.col=mix(M.col,vec3f(.05,.17,.24),sst(.020,.010,r)); M.rough=.07; M.coat=1.; M.f0=.05;')); return f
