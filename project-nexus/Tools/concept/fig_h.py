"""Family H: shape and number. Bodies without front, head or hands."""
import numpy as np
from make import figure
import drape, forms, mats as m, sd
from forms import vol, splat, put, path, frame, scatter
from sd import *
from kit import *
FR3 = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)

def pebble(rng, s): return ell((0, 0, 0), s*V(1, rng.uniform(.65, .9), rng.uniform(.45, .7)), rot(*rng.uniform(0, 360, 3)))

@figure('H1', 'Lot')
def h1():
    # a plumb bob on a cord that hangs from nothing. Its own down is tilted: everything loose around it falls that way
    f = Fig('H1', 2.55, az=8, man=(.80, .75, 0), fixed=True, target=(.55, 0, 1.24), frame=3.05); R = rot(0, 24, 0); o = V(.42, 0, .13); up = R@V(0, 0, 1); rng = np.random.default_rng(5)
    prof = [(0, 0), (.012, .015), (.030, .075), (.060, .17), (.105, .30), (.150, .42), (.182, .53), (.190, .60), (.176, .665), (.150, .70), (.150, .712), (.166, .72), (.166, .775), (.150, .785), (.120, .80), (.070, .835), (.052, .87), (.060, .885), (.060, .905), (.036, .925), (0, .93)]
    f.add(rev(prof, .003).at(o, R), Mat(m.brass(.16, '#c8993f').code+' let z=q.z; let gr=sst(.004,.0,abs(fract(z*9.)-.5)/9.); let kn=sst(.715,.722,z)*sst(.78,.773,z); M.rough=mix(M.rough,.34,kn); M.col=mix(M.col,vec3f(.62,.62,.64),sst(.085,.075,z)); M.col*=1.-.5*gr*sst(.3,.32,z)*sst(.62,.60,z);', '(.0016*sst(.715,.722,q.z)*sst(.78,.773,q.z)*(sin(atan2(q.x,q.y)*46.+q.z*420.)*sin(atan2(q.x,q.y)*46.-q.z*420.)))'), (o, R))
    t = np.linspace(0, 1, 40)[:, None]; a = o+up*.93; b = o+up*2.42; cord = a+(b-a)*t; twist = lambda ph, r: cord+R@np.eye(3)[0]*(np.cos(t*150+ph)*r)+R@np.eye(3)[1]*(np.sin(t*150+ph)*r); f.add(drape.strands(np.array([np.stack([np.interp(np.linspace(0, 1, 260), t[:, 0], cord[:, c]) for c in range(3)], 1)+(np.outer(np.cos(np.linspace(0, 1, 260)*190+ph), R[:, 0])+np.outer(np.sin(np.linspace(0, 1, 260)*190+ph), R[:, 1]))*.0085 for ph in (0, 2.09, 4.19)]), .0085, .0085, h=.0032), m.cloth('#b02a1c', '#7a1810', weave=500, rough=.75))
    s = np.linspace(0, 1, 150); wind = b+np.outer(np.cos(s*2*np.pi*4.5), R[:, 0])*.052+np.outer(np.sin(s*2*np.pi*4.5), up)*.045+np.outer((s-.5)*.11, R[:, 1])+up*.02; f.add(tube(wind, .0105), m.cloth('#b02a1c', '#7a1810', weave=500, rough=.75))       # wound around a beam that is not there
    f.add(drape.strands(np.array([wind[-1]+np.outer(np.linspace(0, 1, 14), -up*rng.uniform(.10, .15)+rng.normal(0, .016, 3)) for _ in range(26)]), .0024, .0016, h=.0028), m.cloth('#c23a28', None, weave=500))
    gr = m.stone('#8a857c', '#55504a', scale=2.4, wear=.6); wr = m.stone('#c9c2b4', '#8d8577', scale=2.4); u, w = R[:, 0], R[:, 1]; pl = o+up*.015; st = []; st2 = []
    for k in range(58):      # pebbles lie on the slope that only the plumb bob knows
        r = rng.uniform(.16, .95)**.8*1.02; q = rng.uniform(0, 2*np.pi); s_ = rng.uniform(.012, .042)*(1.15-.4*r); p = pl+u*np.cos(q)*r+w*np.sin(q)*r+up*s_*.55
        if p[2] > s_*.6: (st if k % 3 else st2).append(pebble(rng, s_).at(p))
    f.add(U(0, *st), gr); f.add(U(0, *st2), wr)
    c = pl-u*.62+w*.20; X_ = lambda n: n.at(c, R); f.add(X_(U(.002, rev(wall([(.0, .004), (.030, .004), (.052, .022), (.062, .055), (.066, .082)], .0045), .0015), torus((.082, 0, .045), .021, .005, rot(90, 0, 0)))), m.porcelain('#e9e4da'), (c, R)); f.add(X_(cyl((0, 0, .02), (0, 0, .066), .050, .0585)), Mat('M.col=vec3f(.16,.055,.015); M.rough=.03; M.f0=.04; M.coat=1.;'))
    ap = pl-u*.36-w*.40+up*.048; f.add(C(.012, ell(ap, (.049, .049, .046), R), ball(ap+up*.055, .017)), Mat('let f=fbm(q*vec3f(30.,30.,8.)); M.col=mix(vec3f(.52,.035,.02),vec3f(.62,.42,.08),sst(.52,.8,f)); M.rough=.22; M.coat=.7;')); f.add(cone(ap+up*.036, ap+up*.066+u*.008, .0028, .002), m.wood('#4a3320'))
    f.add(U(0, *[pebble(rng, rng.uniform(.006, .016)).at(o+u*rng.uniform(-.7, .5)+w*rng.uniform(-.5, .5)+up*rng.uniform(.15, .75)) for _ in range(16)]), gr); return f

@figure('H2', 'Taumler')
def h2():
    # an oloid: hull of two circles that stand across each other, each through the centre of the other. It rolls over its whole skin
    from scipy.spatial import ConvexHull
    f = Fig('H2', 1.45, az=20, man=(0, 0, 0), target=(0, 0, .7), frame=2.6); r = .60; a = np.linspace(0, 2*np.pi, 260, endpoint=False); A = np.stack([np.cos(a)*r-r/2, np.sin(a)*r, 0*a], 1); B = np.stack([np.cos(a)*r+r/2, 0*a, np.sin(a)*r], 1); H = ConvexHull(np.concatenate([A, B])); E = np.unique(np.round(H.equations, 5), axis=0).astype(np.float32)
    ev = lambda x: np.concatenate([(x[i:i+20000].astype(np.float32)@E[:, :3].T+E[:, 3]).max(1) for i in range(0, len(x), 20000)])-.004; b = vol(ev, (-r*1.5-.03, -r-.03, -r-.03), (r*1.5+.03, r+.03, r+.03), .0065); R = rot(0, 0, 28)@rot(0, -24, 0)@rot(38, 0, 0); X_ = b.at((0, 0, 0), R); V_ = np.concatenate([A, B])@R.T; lift = -V_[:, 2].min()+.004; t = V(0, 0, lift)
    band = f'let da=length(vec2f(length(q.xy-vec2f({F(-r/2)},0.))-{F(r)},q.z)); let db=length(vec2f(length(q.xz-vec2f({F(r/2)},0.))-{F(r)},q.y)); let e=min(da,db);'
    f.add(b.at(t, R), Mat(band+' let s=(q.x*.55+q.y*.62+q.z*.56)*15.; let k=floor(s); let fr=fract(s); let w=n3(q*vec3f(7.,7.,7.)+k*3.1); let g=fbm(vec3f(dot(q,vec3f(.7,-.7,.1))*5.,dot(q,vec3f(.3,.2,-.9))*70.,k*2.7)); let dk=step(.5,fract(k*.5)); var c=mix(vec3f(.62,.40,.20),vec3f(.135,.055,.024),dk); c*=.62+.75*g; c=mix(c,vec3f(.30,.06,.03),step(.84,h11(k+3.))); c*=mix(.55,1.,sst(.0,.05,min(fr,1.-fr))); M.col=c; M.rough=.32; M.coat=.75; let br=sst(.0165,.0135,e); M.col=mix(M.col,vec3f(.83,.60,.25),br); M.metal=br; M.rough=mix(M.rough,.20,br); M.coat*=1.-br;', '(.0006*n3(q*vec3f(40.,40.,40.)))'), (t, R))
    tk = [];      # its track: the wavy line on which it rolls, pressed into fine sand
    for k in range(120): y = -.2-k*.030; tk.append(V(.10+.20*np.sin(k*.115+.5), y, .0025))
    g = np.array(tk); g = g@rot(z=28).T; f.add(drape.strands(g[None], .075, .055, h=.006).at((0, 0, 0), np.diag([1, 1, .10])), Mat('let f=fbm(q*30.); M.col=vec3f(.60,.52,.40)*(.8+.3*f); M.rough=.95;', '(.0012*n3(q*300.))')); return f

@figure('H3', 'Stabwerk')
def h3(k=1., roll=0.):
    # six beams that never touch, held apart by ropes alone. It walks by shortening one rope after the other until it tips over
    f = Fig('H3', 2.35, az=24, man=(0, 0, 0), target=(0, 0, 1.1), frame=3.4); L = 1.12; h = L/2; N_ = []; B = []
    for s in (1, -1): B += [(V(s*h, 0, -L), V(s*h, 0, L)), (V(0, -L, s*h), V(0, L, s*h)), (V(-L, s*h, 0), V(L, s*h, 0))]
    P_ = np.array([p for b in B for p in b]); R0 = np.linalg.svd(np.eye(3))[0]; n = nrm(V(1, 1, 1)); ax = np.cross(n, (0, 0, -1)); R = axis_rot(ax, np.degrees(np.arccos(n@V(0, 0, -1)))); R = rot(9, -7, 14)@R; R = rot(-roll, 0, 0)@R; Q = P_@R.T; lift = -Q[:, 2].min()+.045; Q[:, 2] += lift; Q0 = Q.copy()
    if k < 1:      # still a bundle of beams on the floor; the ropes pull them apart
        for i in range(6): a, b = Q[2*i], Q[2*i+1]; s = 1 if (b-a)[1] >= 0 else -1; d = nrm(nrm(b-a)*k**.8+V(.05*(i-2.5), s, 0)*(1-k)**1.2); c = (a+b)/2*k+V((i % 3-1)*.17, .10*(i % 2), .07+.13*(i//3))*(1-k); Q[2*i], Q[2*i+1] = c-d*L, c+d*L
        Q[:, 2] += max(0, .05-Q[:, 2].min())
    rng = np.random.default_rng(3); woods = [('#8a6a48', '#3c2a1a', '#d8d2c2'), ('#9b8f80', '#4c453c', '#b5402a'), ('#6e4a2e', '#2a1a10', '#d9a531'), ('#a58a63', '#54402a', '#2d6f86'), ('#7d7266', '#3a342c', '#d8d2c2'), ('#8f6238', '#3a2413', '#37604a')]
    ends = []
    for i in range(6):
        a, b = Q[2*i], Q[2*i+1]; d = nrm(b-a); u = nrm(np.cross(d, V(.3, .2, 1))); F_ = np.stack([u, np.cross(d, u), d], 1); c = (a+b)/2; l = np.linalg.norm(b-a)/2; w0, d0, pc = woods[i]; fr_ = (c, F_)
        f.add(box((0, 0, 0), (.044, .044, l-.05), .012).disp('fbm(p*vec3f(12.,12.,2.5))-.5+.6*sst(.32,.24,n3(p*vec3f(6.,6.,9.)+3.))*-1.', .008).at(c, F_), Mat(m.wood(w0, d0, scale=1.6, rough=.7).code+f' let z=abs(q.z); let pb=sst({F(l*.62)},{F(l*.62+.004)},z)*sst({F(l*.80)},{F(l*.80-.004)},z)*sst(.30,.42,fbm(q*22.)+.25*n3(q*90.)); M.col=mix(M.col,{m.c3(pc)},pb*.92); M.rough=mix(M.rough,.45,pb);', m.wood(w0, d0, scale=1.6).height), fr_)
        for q in (-1, 1): p = c+F_[:, 2]*q*(l-.055); ends.append(U(.002, cyl(p-d*.045, p+d*.045, .068, r=.006), torus(p+d*q*.062, .030, .009, np.stack([d, u, np.cross(d, u)], 1))))
    f.add(U(0, *ends), m.iron(.45)); cab = []
    for i in range(12):
        for j in range(i+1, 12):
            if i//2 != j//2 and abs(np.linalg.norm(P_[i]-P_[j])-L*np.sqrt(1.5)) < .02: cab.append((i, j))
    pa = []; T = np.linspace(0, 1, 110)
    for i, j in cab:
        a, b = Q[i], Q[j]; d = nrm(b-a); u = nrm(np.cross(d, V(.3, .5, 1))); w = np.cross(d, u); l = np.linalg.norm(b-a); a, b = a+d*.05, b-d*.05; l0 = np.linalg.norm(Q0[i]-Q0[j]); sag = .42*np.sqrt(max(l0*l0-l*l, 0)); mid = a+np.outer(T, b-a)-np.outer(4*T*(1-T)*sag, (0, 0, 1)); mid[:, 2] = np.maximum(mid[:, 2], .014)
        for ph in (0, 2.09, 4.19): pa.append(mid+(np.outer(np.cos(T*l*75+ph), u)+np.outer(np.sin(T*l*75+ph), w))*.0085)
    f.add(drape.strands(np.array(pa), .0088, .0088, h=.0055), m.cloth('#a8301f', '#701a12', weave=420, rough=.8)); m0 = Q.mean(0)+V(0, 0, -.03); m0[2] = max(m0[2], .16); f.add(ell(m0, (.20, .17, .16), rot(20, 10, 30)).disp('fbm(p*9.)-.5', .02), m.stone('#6f7a78', '#39423f', scale=1.6, wear=.8)); idx = np.argsort(-Q[:, 2])[:3].tolist()+np.argsort(Q[:, 2])[:3].tolist(); hc = []      # the heart hangs in the middle
    for i in idx: d = nrm(Q[i]-m0); hc.append(np.stack([m0+d*(.14+x*(np.linalg.norm(Q[i]-m0)-.19)) for x in np.linspace(0, 1, 60)]))
    f.add(drape.strands(np.array(hc), .0050, .0050, h=.0045), m.cloth('#d8cdb4', None, weave=420)); a = np.linspace(0, 2*np.pi, 60); f.add(drape.strands(np.array([m0+(rot(20, 10, 30)@np.stack([np.cos(a)*.206*np.cos(k), np.cos(a)*.176*np.sin(k), np.sin(a)*.166]) if k < 9 else rot(20, 10, 30)@np.stack([np.cos(a)*.206, np.sin(a)*.176, 0*a])).T for k in (.1, .9, 1.7, 2.5, 9)]), .0060, .0060, h=.0045), m.cloth('#d8cdb4', None, weave=420)); return f

@figure('H4', 'Endlosband')
def h4():
    # a belt of slats with half a turn in it: one side, one edge. It does not roll, it runs through itself
    f = Fig('H4', 2.2, az=40, man=(0, 0, 0), target=(0, 0, 1.05), frame=2.9); n = 104; PH = 2.9; t = np.linspace(0, 2*np.pi, n, endpoint=False); W = .30; pos = lambda t: np.stack([.10*np.sin(2*t), np.cos(t)*.83, np.sin(t)*.80+.10*np.cos(2*t)], -1); rad = lambda t: np.stack([0*t, np.cos(t), np.sin(t)], -1); c = pos(t); d = pos(t+1e-3)-pos(t-1e-3); d /= ln(d)[:, None]
    def wd(t, d): e = rad(t); e = e-d*(e*d).sum(-1, keepdims=True); e /= ln(e)[:, None]; s = np.cross(d, e); h = t/2+PH; return e*np.sin(h)[:, None]+s*np.cos(h)[:, None]
    w = wd(t, d); g = np.cross(w, d); pitch = np.linalg.norm(np.diff(c, axis=0), axis=1).mean(); low = (c[:, 2]-np.abs(w[:, 2])*W).min(); z0 = V(0, 0, -low+.012); rng = np.random.default_rng(2)
    f.add(Boxes([(c[i]+z0, V(W*rng.uniform(.985, 1.01), pitch*.40, .0105), np.stack([w[i], d[i], g[i]], 1), .005) for i in range(n)]), Mat('let k=a.w; let i=floor(k*104.); let g=fbm(vec3f(a.x*1.6,a.y*3.,i*3.7)*vec3f(1.,3.,1.)); let u=abs(fract(k+.06)-.5)*2.; var c=mix(vec3f(.045,.20,.25),vec3f(.62,.50,.28),sst(.10,.52,u)); c=mix(c,vec3f(.60,.13,.055),sst(.62,.98,u)); c*=.82+.36*h11(i); let wo=mix(vec3f(.36,.235,.125),vec3f(.17,.10,.05),g); let wear=sst(.50,.66,fbm(vec3f(a.x*7.,a.y*2.,i))+.30*sst(.80,1.,abs(a.x))+.22*sst(.6,1.,abs(a.y))); M.col=mix(c*(.75+.45*g),wo,wear); M.rough=.55+.2*wear; M.f0=.04; M.coat=.15*(1.-wear);', '(.0011*fbm(vec3f(a.x*1.6,a.y*9.,floor(a.w*104.)*3.7)*vec3f(1.,3.,1.)))'))
    T = np.linspace(0, 4*np.pi, 520); tt = T % (2*np.pi); C_ = pos(T); D_ = pos(T+1e-3)-pos(T-1e-3); D_ /= ln(D_)[:, None]
    e = rad(T); e = e-D_*(e*D_).sum(-1, keepdims=True); e /= ln(e)[:, None]; s = np.cross(D_, e); h = T/2+PH; ww = e*np.sin(h)[:, None]+s*np.cos(h)[:, None]; gg = np.cross(D_, ww)
    for o in (.215,): f.add(U(0, drape.strands((C_+ww*o+gg*.0165+z0)[None], .0085, .0085, h=.0045), drape.strands((C_+ww*o-gg*.0165+z0)[None], .0085, .0085, h=.0045)), m.metal('#a9a7a0', .35, '#3a2a20', .7))
    def on(i, side=1): return c[i]+z0+g[i]*side*.012, np.stack([w[i], d[i], g[i]*side], 1)*V(1, 1, 1) if side > 0 else np.stack([-w[i], d[i], -g[i]], 1)
    k = int(np.argmax(c[:, 2])); up = 1 if g[k][2] > 0 else -1; p, R = on(k, up); X_ = lambda q: q.at(p, R); f.add(X_(box((0, 0, .105), (.20, .135, .095), .022)), m.leather('#7a4322', scale=1.4), (p, R)); f.add(X_(U(0, *[box((x, 0, .105), (.014, .139, .099), .006) for x in (-.12, .12)], torus((0, .142, .13), .034, .008, rot(0, 90, 0)))), m.leather('#3a2114')); f.add(X_(U(0, *[box((x, .142, .125), (.018, .006, .013), .003) for x in (-.12, .12)], *[ball((x, y, z), .018) for x in (-.186, .186) for y in (-.12, .12) for z in (.024, .186)])), m.brass(.35))      # luggage travels with it, never upside down
    ln_ = lambda i, s: None; j = (k+17) % n; up2 = 1 if g[j][2] > 0 else -1; p, R = on(j, up2); f.add(U(.0, cyl((0, 0, .0), (0, 0, .15), .052, r=.01), cyl((0, 0, .15), (0, 0, .165), .026), torus((0, 0, .185), .022, .004, rot(90, 0, 0))).at(p, R), m.paint('#c9b27a', .4, wear=.6)); return f

@figure('H5', 'Querschnitt')
def h5():
    # forty slices of felt that remember a common outline: a wave with an eye in it. Each may be somewhere else
    f = Fig('H5', 2.35, az=12, man=(0, 0, 0), target=(0, 0, 1.15), frame=2.9); st = .0560; th = .0170; n = 40; rng = np.random.default_rng(12); z = (np.arange(n)+.5)*st+.01
    off = np.stack([.016*rng.normal(size=n), .016*rng.normal(size=n)], 1); off[8] += (-.30, .16); off[9] += (-.10, .05); off[19] += (.16, .20); off[27] += (-.14, -.10); off[28] += (-.26, .06); off[29] += (-.10, .02); lift = np.zeros(n); lift[38:] = .035; lift[39] = .09; ang = rng.normal(0, .02, n)
    def body(x):      # sitting mass, waist, leaning crown; a round passage goes right through
        a = lambda c, r, k=1.: (np.sqrt((((x-V(c))/V(r))**2).sum(1))-1)*min(r); s = lambda p, q, k: np.minimum(p, q)-np.maximum(k-np.abs(p-q), 0)**2/k*.25
        z = np.clip(x[:, 2]/2.25, 0, 1); cx = -.42+.10*z+1.05*z**2.4-.20*np.sin(z*np.pi); rx = .66-.56*z+.75*z*z*(1-z)*1.6+.05; ry = .56-.30*z; r = np.sqrt(((x[:, 0]-cx)/rx)**2+((x[:, 1]-.06*np.sin(z*5))/ry)**2); d = (r-1)*np.minimum(rx, ry)*.8; d = s(d, a((-.62, 0, .20), (.42, .46, .30)), .25); h = np.sqrt((x[:, 0]+.17)**2+(x[:, 2]-1.02)**2)-.215; return np.maximum(d, -h)
    def ev(x):
        k = np.clip(np.round((x[:, 2]-.01)/st-.5).astype(int), 0, n-1); best = np.full(len(x), 9.)
        for dk in (-1, 0, 1):
            j = np.clip(k+dk, 0, n-1); y = x.copy(); y[:, :2] -= off[j]; c, s = np.cos(ang[j]), np.sin(ang[j]); y[:, :2] = np.stack([y[:, 0]*c+y[:, 1]*s, -y[:, 0]*s+y[:, 1]*c], 1); y[:, 2] = z[j]; e = body(y); q = np.abs(x[:, 2]-z[j]-lift[j])-th; r = .009; best = np.minimum(best, np.minimum(np.maximum(e+r, q+r), 0)+np.sqrt(np.maximum(e+r, 0)**2+np.maximum(q+r, 0)**2)-r)
        return best
    b = vol(ev, (-1.36, -.80, -.005), (1.02, .86, 2.42), .0074, C=2, slack=2.2); f.add(b, Mat(f'let k=floor(p.z/{F(st)}); let u=k/39.; let f=fbm(q*vec3f(60.,60.,200.)); var c=mix(vec3f(.022,.085,.115),vec3f(.055,.33,.34),sst(.0,.34,u)); c=mix(c,vec3f(.78,.70,.52),sst(.34,.62,u)); c=mix(c,vec3f(.74,.20,.075),sst(.62,.98,u)); c*=.86+.28*h11(k+2.); M.col=c*(.70+.5*f); M.rough=.95; M.f0=.02; M.sheen=.8;', '(.0016*fbm(q*vec3f(150.,150.,260.)))')); return f

@figure('H6', 'Immerkleiner')
def h6():
    # every limb is the whole being once more, half as big. The smallest hands open watches, the largest open gates
    f = Fig('H6', 2.35, az=16, man=(0, 0, 0), target=(0, 0, 1.15), frame=3.0); q = .53; base = C(.012, U(.10, ell((0, 0, .30), (.215, .195, .30)), ell((0, 0, .02), (.12, .11, .13))), torus((0, .165, .345), .070, .030, FR3)); kids = [((.165, .02, .43), rot(8, 58, 0)), ((-.165, .02, .43), rot(8, -58, 0)), ((0, .03, .575), rot(-16, 0, 40))]
    root = [((.13, .03, .05), rot(-6, 144, 6)), ((-.13, .0, .05), rot(10, -144, -6)), ((0, -.13, .08), rot(134, 0, 0))]; lv = [[(V(0, 0, 0), rot(0, 64, 0), 1.0)]]      # it leans far over: no top, no bottom, it stands on whatever is smallest
    for l in range(5):
        nx = []
        for t, R, k in lv[-1]:
            for c, r in kids+(root if l == 0 else []): nx.append((t+R@(V(c)*k), R@r, k*(q if l or c[2] > .2 else .60)))
        lv.append(nx)
    lo = min(t[2]-k*.02 for l in lv for t, R, k in l); S = 1.52; z0 = V(0, 0, -min(X(base, t, R, k).lo[2] for l in lv for t, R, k in l)*S*.97); cols = [('#1d2f4d', '#0d1728'), ('#275a6d', '#123240'), ('#5b8a72', '#2c4a3a'), ('#d2a94e', '#8a6420'), ('#c9612c', '#7c2f12'), ('#e8dcc2', '#b39a74')]
    for l, it in enumerate(lv): a, b = cols[l]; f.add(Inst(base, [(t*S+z0, R, k*S) for t, R, k in it]), Mat(f'let f=fbm(a.xyz*9.); let g=fbm(a.xyz*30.); let rg=sst(-.35,.25,gC); M.col=mix({m.c3(b)},{m.c3(a)},clamp(rg*.8+.5*(f-.3),0.,1.)); let sp=sst(.70,.74,n3(a.xyz*46.)); M.col=mix(M.col,vec3f(.75,.70,.58),sp*.35); M.rough=.22+.2*g; M.coat=.85; M.f0=.05;', None))
    return f
