"""Family K: many that are one. A bridge of beetles, a string of unequal beads, a drifting colony, two weights and what lies between them."""
import numpy as np
from make import figure
import drape, forms, mats as m, sd
from forms import vol, splat, put, path, frame, scatter
from sd import *
from kit import *
FR3 = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)

@figure('K1', 'Käferbrücke')
def k1():
    # three hundred beetles that hold on to each other. Right now they are a bridge; it walks by growing in front and letting go behind
    f = Fig('K1', 1.95, az=20, man=(0, 0, 0), target=(0, 0, .95), frame=3.1); g = np.random.default_rng(21)
    ax = spline([(1.42, .05, .02), (1.36, .02, .42), (1.05, 0, 1.08), (.45, 0, 1.52), (-.25, .02, 1.55), (-.86, .05, 1.20), (-1.12, .10, .78), (-1.24, .16, .46)], 16); d = np.r_[0, np.cumsum(ln(np.diff(ax, axis=0)))]; Lx = d[-1]; P_ = lambda s: np.array([np.interp(s, d, ax[:, c]) for c in range(3)]); T_ = lambda s: nrm(P_(min(s+.02, Lx))-P_(max(s-.02, 0))); rad = lambda s: np.interp(s/Lx, [0, .10, .4, .62, .86, 1], [.27, .165, .125, .120, .115, .05])
    body = ell((0, 0, .30), (.36, .50, .25)); cut = U(0, box((0, -.1, .45), (.010, .5, .2)), box((0, .215, .45), (.5, .010, .25))); shell_ = C(.01, body, cut); head = ell((0, .53, .24), (.19, .15, .13)); eye_ = U(0, *[ball((s*.13, .60, .28), .055) for s in (1, -1)])
    def leg(s, y, q): return tube([(s*.22, y, .20), (s*.50, y+q*.14, .27), (s*.66, y+q*.30, .02)], [.040, .032, .018])
    legs = U(0, *[leg(s, y, q) for s in (1, -1) for y, q in ((.26, .9), (.0, .1), (-.24, -.9))]); an = U(0, *[tube([(s*.07, .64, .26), (s*.16, .80, .34), (s*.30, .90, .28)], [.022, .016, .020]) for s in (1, -1)]); its = []; pos = []
    def beetle(p, R, k): c = g.random(); its.append(put(shell_, p, R, k, (c, .0, .1, 0))); its.append(put(U(0, head, legs, an), p, R, k, (c, .0, .9, 0))); its.append(put(eye_, p, R, k, (c, .0, .5, 0)))
    s = .02; row = 0
    while s < Lx-.03:
        r = rad(s); c = P_(s); t = T_(s); u = nrm(np.cross(t, V(.0, 1, .05))); w = np.cross(t, u); n = max(3, int(round(2*np.pi*(r+.03)/.125)))
        for k in range(n):
            a = 2*np.pi*(k+.5*(row % 2)+g.normal(0, .10))/n; o = u*np.cos(a)+w*np.sin(a); fw = nrm(t*(1 if g.random() < .72 else -1)+np.cross(o, t)*g.normal(0, .55)); fw = nrm(fw-o*(fw@o)); q = c+o*r*g.uniform(.92, 1.03)+t*g.normal(0, .012)
            if q[2] < .02: continue
            pos.append(q); beetle(q, np.stack([np.cross(fw, o), fw, o], 1), g.uniform(.125, .165))
        s += .118; row += 1
    e = P_(Lx); t = T_(Lx)
    for k in range(5): beetle(e+t*(.05+.075*k)+V(g.normal(0, .02), g.normal(0, .02), 0), frame(t, V(-1, .2, .1)), .13-.006*k)       # the last ones reach for the other bank
    for k in range(20): a = g.uniform(0, 2*np.pi); beetle(V(1.40+g.normal(0, .28), .15+g.normal(0, .38), .002), rot(0, 0, np.degrees(a)), g.uniform(.12, .16))
    core = tube(np.stack([P_(x) for x in np.linspace(.0, Lx-.1, 30)]), np.array([rad(x)*.86 for x in np.linspace(0, Lx-.1, 30)])); its.append((core.lo, core.hi, core.ev, (.5, 0, .95, 0)))
    b = splat(its, .0060, ah=2, band=.03); f.add(b, Mat('let k=a.x; let sh=sst(.35,.2,a.z); let i=floor(k*6.); var c=vec3f(.012,.13,.155); c=mix(c,vec3f(.50,.27,.030),step(1.,i)); c=mix(c,vec3f(.36,.030,.022),step(2.,i)); c=mix(c,vec3f(.60,.52,.36),step(3.,i)); c=mix(c,vec3f(.030,.10,.045),step(4.,i)); c=mix(c,vec3f(.020,.030,.10),step(5.,i)); c*=.75+.55*fract(k*37.); let dk=vec3f(.022,.017,.014); M.col=mix(dk,c,sh); M.rough=mix(.42,.16,sh); M.coat=.85*sh+.2; M.f0=.05; M.metal=.35*sh;', None))
    w = m.wood('#6f5236', '#2a1c12', scale=1.2, rough=.8); f.add(box((1.42, .1, -.02), (.52, .62, .035), .01), w); return f

@figure('K2', 'Perlenschnur')
def k2(nb=13):
    # thirteen beads of thirteen worlds on one cord. Whoever gives it a bead gives it an ability
    f = Fig('K2', 1.95, az=14, man=(0, 0, 0), target=(0, 0, .95), frame=2.8); g = np.random.default_rng(4)
    R_ = [.085, .115, .150, .185, .215, .235, .225, .205, .180, .155, .130, .110, .085]; gap = .018; tot = sum(2*r for r in R_)+gap*12
    pts = [(-.10, -1.02, .10), (.42, -.88, .15), (.66, -.30, .20), (.36, .22, .235), (-.18, .34, .30), (-.46, .06, .62), (-.30, -.20, 1.06), (.12, -.14, 1.40), (.36, .18, 1.62), (.30, .52, 1.66)]; u_ = nb/13; low = np.array([(-.10, -1.02, .10), (.30, -.95, .12), (.62, -.55, .16), (.52, -.02, .20), (.10, .16, .22), (-.32, .06, .22), (-.66, .16, .20), (-.80, .52, .16), (-.52, .84, .13), (-.14, .90, .10)]); hi_ = np.array(pts); w_ = np.clip(u_*1.35-.35*np.arange(10)/9*(1-u_), 0, 1)[:, None]**1.5; pts = [tuple(x) for x in low+(hi_-low)*w_]; p, t, L = path(pts, 400); s = np.linspace(0, L, 400); at = lambda x: (np.array([np.interp(x, s, p[:, c]) for c in range(3)]), nrm(np.array([np.interp(x, s, t[:, c]) for c in range(3)]))); k = (L-.10)/tot; x = .05; M_ = []
    col = lambda c, r=.3, coat=.6, sss=0.: Mat(f'let f=fbm(q*12.); M.col={m.c3(c)}*(.8+.4*f); M.rough={F(r)}; M.coat={F(coat)}; M.sss={F(sss)}; M.ssc=vec3f(1.,.7,.5);')
    gl = Mat('let w=fbm(q*7.+.8*fbm(q*11.)); let b=sst(.44,.50,w)*sst(.62,.55,w); M.col=mix(vec3f(.012,.075,.20),vec3f(.045,.42,.55),fbm(q*5.+2.)); M.col=mix(M.col,vec3f(.90,.86,.74),b*.85); M.rough=.04; M.coat=1.; M.sss=.006; M.ssc=vec3f(.5,.9,1.);')
    cel = Mat('let c=vor(q*24.); let e=sst(.0,.07,c.y-c.x); M.col=mix(vec3f(.25,.33,.25),vec3f(.50,.62,.47),e)*(.9+.2*fbm(q*6.)); M.rough=.12; M.coat=1.; M.sss=.003; M.ssc=vec3f(.8,1.,.85);', '(.0005*sst(.0,.05,vor(q*24.).y-vor(q*24.).x))')
    fe = Mat('let f=fbm(q*30.); let s=abs(q.z); M.col=mix(vec3f(.62,.085,.040),vec3f(.80,.62,.30),sst(.030,.036,abs(s-.07)*-1.+.045)); M.col*=.7+.5*f; M.rough=.95; M.sheen=.9; M.f0=.02;', '(.0035*fbm(q*110.))')
    am = Mat('M.col=vec3f(1.); M.rough=.03; M.abso=vec3f(.9,3.6,13.);', '(.0006*fbm(q*30.))', ior=1.54, eps=.0010)
    st = Mat(m.stone('#77796f', '#43453f', scale=2.4).code+' let mo=sst(.45,.66,fbm(q*9.)+.35*clamp(n.z,0.,1.)); M.col=mix(M.col,vec3f(.12,.19,.035)*(.5+n3(q*120.)),mo);', '(.004*fbm(q*40.)+.003*sst(.45,.66,fbm(q*9.))*n3(q*160.))')
    ma = Mat('let v=fbm(q*4.+1.2*fbm(q*6.)); let l=sst(.02,.0,abs(v-.47)); M.col=mix(vec3f(.72,.70,.66),vec3f(.13,.13,.15),l*.8); M.col=mix(M.col,vec3f(.70,.45,.16),sst(.008,.0,abs(v-.52))); M.rough=.13; M.coat=.7; M.sss=.004; M.ssc=vec3f(1.,.95,.9);')
    wv = Mat('let a1=atan2(q.x,q.y)*14.; let z=q.z*95.; let w=sin(a1+3.1416*floor(z))*.5+.5; let r=abs(fract(z)-.5)*2.; M.col=mix(vec3f(.24,.14,.05),vec3f(.68,.50,.25),w*(1.-r*r))*(.8+.4*n3(q*60.)); M.rough=.75;', '(.007*(sin(atan2(q.x,q.y)*14.+3.1416*floor(q.z*95.))*.5+.5)*(1.-pow(abs(fract(q.z*95.)-.5)*2.,2.)))')
    pt = Mat('let a1=atan2(q.x,q.y); let z=q.z*22.; let zz=abs(fract(a1*2.546+.5*step(.5,fract(z*.5)))-.5)*2.; let b=step(abs(z),1.1); M.col=mix(vec3f(.60,.52,.40),vec3f(.055,.12,.26),step(fract(z)*.98,zz)*b); M.col=mix(M.col,vec3f(.50,.10,.045),step(1.1,abs(z))*step(abs(z),1.75)); M.rough=.45; M.coat=.25; M.col*=.85+.25*fbm(q*20.);')
    seq = [('ball', m.wood('#a9743e', '#5a3416', scale=2.4, coat=.6)), ('disc', m.bronze(.3)), ('ball', gl), ('barrel', cel), ('ball', fe), ('rock', st), ('ball', ma), ('weave', wv), ('ball', am), ('ribbed', m.iron(.42)), ('barrel', pt), ('ball', m.bone()), ('shell', m.gold(.22))]; hold = []; j = 0
    for (kind, mt), r in zip(seq, R_):
        r *= k; c, d = at(x+r); j += 1
        if j > nb: c = V(c[0]+(.32 if j % 2 else -.30), c[1]+.26, r*.99); d = nrm(V(g.normal(), g.normal(), g.normal(0, .5)))       # not threaded yet
        F_ = look(d, (0, .3, 1)); fr_ = (c, F_); hole = cyl((0, 0, -r*1.2), (0, 0, r*1.2), r*.14); lo = r*1.0
        if kind == 'ball': n = ball((0, 0, 0), r)
        elif kind == 'disc': n = U(.004, rev([(0, -r*.92), (r*.30, -r*.90), (r*.5, -r*.5), (r*1.05, -r*.14), (r*1.05, r*.14), (r*.5, r*.5), (r*.30, r*.90), (0, r*.92)], .003))
        elif kind == 'barrel': n = rev([(0, -r*.98), (r*.52, -r*.96), (r*.86, -r*.6), (r*.98, 0), (r*.86, r*.6), (r*.52, r*.96), (0, r*.98)], .006)
        elif kind == 'rock': n = ell((0, 0, 0), (r*1.02, r*.94, r)).disp(f'fbm(p*{F(1.6/r)})-.5', r*.22)
        elif kind == 'weave': n = ell((0, 0, 0), (r, r, r*.98))
        elif kind == 'ribbed': n = rev([(0, -r*.95), (r*.4, -r*.93), (r*.95, -r*.25), (r*.95, r*.25), (r*.4, r*.93), (0, r*.95)], .004).disp('sin(atan2(p.x,p.y)*9.)', r*.07)
        else: n = U(.0, *[torus((0, 0, z*r), r*np.sqrt(max(1-z*z, .05)), r*.055) for z in np.linspace(-.9, .9, 9)], *[tube([(r*np.sin(b)*np.cos(a), r*np.sin(b)*np.sin(a), r*np.cos(b)) for b in np.linspace(.35, 2.79, 9)], [r*.05, r*.05]) for a in np.linspace(0, 2*np.pi, 9)[:-1]], ball((0, 0, 0), r*.42))
        f.add((C(.006, n, hole) if kind not in ('shell',) else n).at(c, F_), mt, fr_)
        if kind == 'ball' and mt is am: f.add(ell(c+V(.01, .0, -.01), (r*.16, r*.30, r*.10), F_), m.flat('#1c1109', .5)); f.add(U(0, *[segs([(c+V(.01, .0, -.01), c+V(.01, 0, -.01)+F_@V(s*r*.36, y*r, -.06*r))], r*.018) for s in (1, -1) for y in (-.3, .0, .3)]), m.flat('#1c1109', .5))
        x += 2*r+gap*k
    q = np.linspace(0, L, 700); C_ = np.stack([np.interp(q, s, p[:, c]) for c in range(3)], 1); D_ = np.gradient(C_, axis=0); D_ /= ln(D_)[:, None]; U_ = np.cross(D_, V(.1, .2, 1)); U_ /= ln(U_)[:, None]; W_ = np.cross(D_, U_); f.add(drape.strands(np.array([C_+(np.cos(q*70+ph)[:, None]*U_+np.sin(q*70+ph)[:, None]*W_)*.0085 for ph in (0, 2.09, 4.19)]), .0095, .0095, h=.0048), m.cloth('#7d1420', '#4d0a14', weave=600, rough=.6, sheen=.7))
    e, d = at(L); f.add(U(.006, ball(e+d*.02, .034), torus(e+d*.012, .024, .010, look(d)), torus(e+d*.03, .018, .010, look(d+V(.4, .2, 0)))), m.cloth('#7d1420', '#4d0a14', weave=600)); ta = []
    for i in range(90): a = g.uniform(0, 2*np.pi); o = look(d)@V(np.cos(a), np.sin(a), 0); r = g.uniform(0, 1)**.5; q0 = e+d*.045; q3 = q0+d*.10+o*.055*r+V(0, 0, -.17-.03*g.random()); ta.append(np.stack([q0+(d*.12+o*.03*r)*u*1.0*(1-u*.35)+(q3-q0)*u*u*.9+V(0, 0, 0) for u in np.linspace(0, 1, 14)]))
    f.add(drape.strands(np.array(ta), .0026, .0018, h=.0032), m.cloth('#8f1a26', None, weave=600, sheen=.8)); a, d = at(0.); f.add(U(.006, ball(a, .032), torus(a, .022, .010, look(d))), m.cloth('#7d1420', '#4d0a14', weave=600)); return f

@figure('K3', 'Staatsqualle')
def k3():
    # a colony that shares one body: bells swim, fingers eat, threads feel, lamps answer. Nobody of them could live alone
    f = Fig('K3', 3.0, az=10, man=(0, 0, 0), target=(0, 0, 1.5), frame=3.9, exposure=1.03); g = np.random.default_rng(14); f.dark = .55
    h = np.linspace(0, 1, 240); a = h*2*np.pi*3.1+.4; rr = .10+.42*np.sin(np.clip(h*1.15, 0, 1)*np.pi*.78)**1.3; c = np.stack([np.cos(a)*rr+.10*np.sin(h*4), np.sin(a)*rr, 2.02-1.66*h], 1); up_ = np.stack([.05*np.sin(np.linspace(0, 3, 60))+c[0, 0], .0*np.linspace(0, 1, 60)+c[0, 1], np.linspace(2.92, 2.02, 60)], 1); stem = np.concatenate([up_, c[1:]]); f.add(drape.strands(stem[None], .017, .006, h=.0045), Mat('M.col=vec3f(.90,.40,.30); M.rough=.18; M.coat=.7; M.sss=.012; M.ssc=vec3f(1.,.45,.35); M.emi=vec3f(.9,.28,.16)*.14;'))
    jel = lambda c, e, k=1.: Mat(f'let nvv=1.-nv; M.col={m.c3(c)}; M.rough=.08; M.coat=1.; M.sss=.020; M.ssc=vec3f(1.,.8,.85); M.tl=.55; M.th=.010; M.f0=.04; M.emi={m.c3(e)}*(.10+{F(.55*k)}*nvv*nvv);')
    bell = C(.006, rev([(0, 0), (.055, .006), (.120, .045), (.158, .11), (.160, .18), (.125, .235), (.085, .245), (.070, .225), (.085, .19), (.090, .13), (.060, .07), (0, .052)], .005), ball((9, 9, 9), .1)); it = []
    for i in range(17): z = 2.88-i*.052; q = i*137.5; s = (.62+.42*np.sin(np.clip((i+2)/16, 0, 1)*np.pi*.8)); R = rot(z=q)@rot(x=-(74-i*.8)); p = np.array([np.interp(2.92-z, 2.92-up_[:, 2], up_[:, j]) for j in range(3)]); it.append((p+R@V(0, 0, .012), R, s*.98))
    f.add(Inst(bell, it), jel('#b9d3e4', '#4aa6d8', .9)); f.add(U(.03, ell((up_[0]+V(0, 0, .055)), (.052, .052, .095)), ball(up_[0]+V(0, 0, -.03), .024)), jel('#f0a98a', '#ff7a45', 1.)); br = []; po = []; te = []; la = []
    for i in range(6, 239, 4):
        d = nrm(c[min(i+1, 239)]-c[i-1]); o = nrm(V(np.cos(a[i]), np.sin(a[i]), 0)+V(0, 0, -.35)); o = nrm(o-d*(o@d)); R = np.stack([np.cross(o, d), d, o], 1); k = 1.15-.75*h[i]
        if i % 8 == 6: br.append((c[i]+o*.012, R@rot(22, 0, g.uniform(-14, 14)), k))
        else: po.append((c[i]+o*.008, R@rot(g.uniform(-20, 20), g.uniform(-18, 18), 0), k*g.uniform(.85, 1.15)))
        if i % 12 == 6:
            n = 60; L = g.uniform(.35, 1.0)*k; u = np.linspace(0, 1, n)[:, None]; z0 = c[i][2]; L = min(L, z0-.06); te.append(c[i]+o*.05*np.minimum(u*6, 1)+V(0, 0, -1)*u*L+np.cross(o, (0, 0, 1))*(np.sin(u*9+i)*.045*u)+o*(np.sin(u*7+i*2)*.05*u)); la += [te[-1][j] for j in range(10, n, 11)]
    leaf_ = I(.004, ell((0, 0, .085), (.055, .020, .092)), ell((0, .012, .085), (.075, .022, .110))); f.add(Inst(leaf_, br), jel('#cfe0ea', '#6fb7de', .7)); f.add(Inst(U(.012, tube([(0, 0, 0), (0, .006, .045), (0, .0, .095)], [.013, .020, .016], smooth=4), torus((0, 0, .098), .014, .005)), po), Mat('M.col=mix(vec3f(.80,.10,.045),vec3f(.95,.52,.16),sst(.04,.10,a.z)); M.rough=.15; M.coat=.8; M.sss=.010; M.ssc=vec3f(1.,.35,.2); M.emi=vec3f(1.,.22,.05)*.10;', None)); f.add(drape.strands(np.array(te), .0036, .0014, h=.0050, k=2), Mat('M.col=vec3f(.92,.70,.66); M.rough=.2; M.coat=.5; M.sss=.006; M.ssc=vec3f(1.,.6,.5); M.tl=.4; M.th=.003; M.emi=vec3f(.9,.45,.38)*.10;')); f.add(Inst(ball((0, 0, 0), .0095), [(p, None, g.uniform(.7, 1.3)) for p in la]), m.glow((.55, .95, 1.), 2.6)); return f

@figure('K4', 'Zwischenraum')
def k4():
    # not the two stones: the pull between them. Iron dust shows where it is
    f = Fig('K4', 1.95, az=6, man=(0, 0, 0), target=(0, 0, 1.0), frame=2.9); g = np.random.default_rng(3); A = V(-.40, 0, 1.28); B = V(.40, 0, .74); n = nrm(B-A)
    def field(x): a = x-A; b = x-B; return a/np.maximum(ln(a), .02)[:, None]**3-b/np.maximum(ln(b), .02)[:, None]**3
    th = []; u = nrm(np.cross(n, (0, 1, 0))); w = np.cross(n, u)
    for ct in np.linspace(-.93, .97, 15):
        st = np.sqrt(1-ct*ct); m_ = max(5, int(15*st+3))
        for k in range(m_): b = 2*np.pi*(k+g.uniform(-.12, .12))/m_; th.append(A+(n*ct+(u*np.cos(b)+w*np.sin(b))*st)*.155)
    x = np.array(th); act = np.ones(len(x), bool); path_ = [x.copy()]; ds = .016
    for _ in range(330): v = field(x); v /= np.maximum(ln(v), 1e-9)[:, None]; y = x+v*ds*.5; v = field(y); v /= np.maximum(ln(v), 1e-9)[:, None]; x = np.where(act[:, None], x+v*ds, x); act &= (ln(x-B) > .150) & (ln(x-(A+B)/2) < 1.32) & (x[:, 2] > .02); path_.append(x.copy())
    pt = np.array(path_).transpose(1, 0, 2); need = []
    for q in pt:
        L = np.r_[0, np.cumsum(ln(np.diff(q, axis=0)))]; e = L[-1]; s = g.uniform(0, .02)
        while s < e-.02: l = g.uniform(.040, .070); c = np.array([[np.interp(t, L, q[:, i]) for i in range(3)] for t in (s, min(s+l, e))]); c += g.normal(0, .0045, (1, 3)); far = ln(((c[0]+c[1])/2-(A+B)/2)[None])[0]; need += [np.linspace(c[0], c[1], 4)]*(1 if g.random() < 1.25-.55*far else 0); s += l*.80
    for c, sg in ((A, 1), (B, -1)):       # thick beards at the poles
        for _ in range(420): o = nrm(g.normal(size=3)); p = c+o*.150; v = nrm(field(p[None])[0])*sg; need.append(np.linspace(p-o*.01, p+nrm(o*.5+v*sg*.5 if sg > 0 else o)*g.uniform(.03, .075), 4))
    for _ in range(520): r = g.uniform(.1, 1.15)**.8; a = g.uniform(0, 2*np.pi); p = V(np.cos(a)*r*1.05, np.sin(a)*r*.7, .006); v = field(p[None])[0]; v[2] = 0; v = nrm(v)*.026; need.append(np.linspace(p-v, p+v, 4))
    f.add(drape.strands(np.array(need), np.array([.0034, .0052, .0050, .0030]), h=.0052, k=2), Mat('let f=n3(q*40.); M.col=mix(vec3f(.10,.10,.11),vec3f(.30,.29,.29),f); M.col=mix(M.col,vec3f(.26,.10,.04),sst(.62,.8,fbm(q*9.))*.7); M.metal=.75; M.rough=.42;', None))
    f.add(ell(A, (.150, .146, .140)).disp('sst(.5,.3,vor(p*13.).x)', .012), Mat('let c=vor(p*13.); M.col=mix(vec3f(.085,.080,.085),vec3f(.24,.17,.13),sst(.2,.5,c.x)); M.metal=.6; M.rough=.34; M.coat=.3;', '(.002*fbm(p*50.))')); f.add(rev([(0, -.155), (.10, -.150), (.142, -.10), (.150, 0), (.142, .10), (.10, .150), (0, .155)], .006).at(B, look(n)), Mat('let r=abs(q.z); M.col=mix(vec3f(.40,.035,.025),vec3f(.55,.54,.52),step(.045,r)*0.+sst(.0,.004,q.z)); M.metal=sst(.0,.004,q.z); M.rough=.24; M.coat=.6*(1.-M.metal);', None), (B, look(n))); return f
