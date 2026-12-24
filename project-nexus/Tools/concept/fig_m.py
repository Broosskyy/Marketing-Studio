"""Family M: giants. Beings one crosses, breathes with, or lives in. Models at a small scale (unit), the grey person shrinks with them."""
import numpy as np
from make import figure
import drape, forms, mats as m, sd
from forms import vol, splat, put, path, frame, scatter
from sd import *
from kit import *
FR3 = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)

@figure('M1', 'Viadukt')
def m1(k_=1.):
    # it carries others across, that is all it wants. Seven piers that walk one after the other, sixty metres from end to end
    from scipy.spatial import cKDTree
    f = Fig('M1', 1.40, az=52, el=8, unit=20, man=(.72, -1.30, 40), fixed=True, target=(-.19, .29, .62), frame=3.35); n = 900; q = spline([(-.52, -1.45, 0), (-.30, -.90, 0), (.02, -.35, 0), (.10, .25, 0), (-.08, .80, 0), (-.34, 1.38, 0)], 60); q[:, 0] = -.18+(q[:, 0]+.18)*k_; p, t, L = path([tuple(x) for x in q[::12]], n); T = cKDTree(p[:, :2]); s_ = np.linspace(0, L, n); nm = np.stack([-t[:, 1], t[:, 0]], 1); H = .86; dk = lambda s: H+.10*np.sin(np.clip(s/L, 0, 1)*np.pi)+k_*.20*np.clip((s-L*.80)/(L*.20), 0, 1)**1.6-k_*.10*np.clip((L*.16-s)/(L*.16), 0, 1)**1.5
    k = 7; ps = np.linspace(.05, .95, k)*L; swing = V(.055, -.075, .06, -.05, .085, -.10, .30)*k_; foot = V(0, .03, 0, .055, 0, .035, .34)*k_; sp = ps[1]-ps[0]
    def coords(x): d, i = T.query(x[:, :2]); e = x[:, :2]-p[i, :2]; side = (e*nm[i]).sum(1); al = (e*t[i, :2]).sum(1); s = s_[i]+np.where((i == 0) | (i == n-1), al, 0); return s, side, x[:, 2]
    sm = lambda a, b, k: np.minimum(a, b)-np.maximum(k-np.abs(a-b), 0)**2/k*.25
    def ev(x):
        s, w, z = coords(x); top = dk(s); d = np.maximum(np.maximum(z-top, top-.115-z), np.maximum(np.abs(w)-.110, np.maximum(-s, s-L))); par = np.maximum(np.maximum(z-top-.045, top-.02-z), np.maximum(np.abs(np.abs(w)-.100)-.010, np.maximum(-s, s-L))); d = np.minimum(d, par); cor = np.maximum(np.abs(z-top+.020)-.010, np.maximum(np.abs(w)-.122, np.maximum(-s, s-L))); d = np.minimum(d, cor)
        for a, sw, ft in zip(ps, swing, foot):       # a pier: leaning shaft with a knee, a broad base, arches spring from its head
            tt = dk(a)-.10; u = np.clip((tt-z)/(tt-ft), 0, 1.02); cx = a+sw*u+.35*sw*np.sin(u*np.pi); hw = .052+.028*u**2+.022*np.exp(-((u-.52)/.05)**2); hd = .092+.030*u**2+.016*np.exp(-((u-.52)/.05)**2); e = np.maximum(np.abs(s-cx)-hw, np.abs(w)-hd); r = .012; e = np.maximum(e, np.maximum(ft-z, z-tt-.03)); ba = np.maximum(np.maximum(np.abs(s-cx-.012)-.098, np.abs(w)-.138), np.maximum(ft-z, z-ft-.052)); d = sm(d, np.minimum(e, ba)*.85, .020)
        for a, b in zip(ps[:-1], ps[1:]):       # spandrels
            c = (a+b)/2; tt = dk(s)-.10; R = (b-a)/2-.045; zc = tt-R*.98; fill = np.maximum(np.maximum(np.abs(s-c)-(b-a)/2, np.abs(w)-.092), np.maximum(z-tt-.02, zc-z)); hole = R-np.sqrt((s-c)**2+(z-zc)**2); d = np.minimum(d, np.maximum(fill, hole)*.9)
        return d
    lo = np.r_[p[:, :2].min(0)-.42, -.01]; hi = np.r_[p[:, :2].max(0)+.42, 1.42]; lo[1] -= .05; hi[1] += .12; b = vol(ev, lo, hi, .0068, slack=2.2, attr=lambda x: (lambda q: np.stack([q[0]*4, q[1]*4, q[2]*4-4*dk(q[0]), 0*q[0]], 1))(coords(x)), ah=2)
    f.add(b, Mat('let s=a.x*.25; let w=a.y*.25; let zt=a.z*.25; let side=step(.5,abs(n.z)); let u=mix(s+w,s,side); let v=mix(p.z,w,side); let row=floor(v/.026); let bx=fract(u/.056+.5*step(.5,fract(row*.5))+.21*h11(row)); let by=fract(v/.026); let id=h11(row*7.1+floor(u/.056+.5*step(.5,fract(row*.5))+.21*h11(row))*3.3); let j=min(min(bx,1.-bx)*.056,min(by,1.-by)*.026); let f=fbm(q*5.); let g=fbm(q*30.); M.col=mix(vec3f(.42,.34,.25),vec3f(.60,.52,.40),id)*(.62+.6*f)*(.85+.25*g); M.col*=mix(.45,1.,sst(.0004,.0030,j)); let we=sst(.50,.72,fbm(vec3f(q.xy*7.,q.z*1.6))); M.col=mix(M.col,vec3f(.13,.115,.095),we*.75); let mo=sst(.35,.75,n.z)*sst(.35,.62,fbm(q*11.)); let onb=step(-.004,zt)*step(abs(w),.092)*0.+sst(.6,.9,n.z)*step(abs(zt),.006)*step(abs(w),.090); M.col=mix(M.col,vec3f(.17,.23,.065)*(.5+n3(q*90.)),max(mo*.8,onb*(1.-sst(.032,.026,abs(w))))); M.col=mix(M.col,vec3f(.46,.38,.27)*(.7+.5*g),onb*sst(.032,.026,abs(w))); M.rough=.92;', '(.0035*sst(.0,.0035,min(min(fract((a.x*.25+a.y*.25)/.056+.5*step(.5,fract(floor(p.z/.026)*.5))+.21*h11(floor(p.z/.026))),1.-fract((a.x*.25+a.y*.25)/.056+.5*step(.5,fract(floor(p.z/.026)*.5))+.21*h11(floor(p.z/.026))))*.056,min(fract(p.z/.026),1.-fract(p.z/.026))*.026))+.0030*fbm(q*40.))'))
    g = np.random.default_rng(6); at = lambda s, w: (V(*(np.array([np.interp(s, s_, p[:, i]) for i in range(2)])+np.array([np.interp(s, s_, nm[:, i]) for i in range(2)])*w), dk(s)), nrm(np.array([np.interp(s, s_, t[:, i]) for i in range(3)]))); wa = []; wh = []; hd = []      # a caravan on its back
    for s in (.95, 1.16, 1.34): c, d = at(s, .0); F_ = np.stack([V(d[1], -d[0], 0), d, V(0, 0, 1)], 1); wa.append(box((0, 0, .030), (.022, .046, .012), .003).at(c, F_)); hd.append(I(.0, ell((0, 0, .038), (.026, .050, .044)), box((0, 0, .075), (.05, .06, .036))).at(c, F_)); wh += [torus((x, y, .014), .012, .0028, rot(0, 90, 0)).at(c, F_) for x in (-.024, .024) for y in (-.028, .028)]
    f.add(U(0, *wa, *wh), m.wood('#7a5534')); f.add(U(0, *hd), m.cloth('#c9b48c', '#a5543e', weave=900)); lp = [at(s, w)[0] for s in np.linspace(.16, L-.05, 9) for w in (.100, -.100)]; f.add(U(0, *[cone(c+V(0, 0, .04), c+V(0, 0, .098), .0035, .003) for c in lp]), m.iron(.5)); f.add(U(0, *[ball(c+V(0, 0, .104), .0095) for c in lp]), m.glow((1., .68, .32), 5.)); tr = []
    for _ in range(12): c, _d = at(g.uniform(.3, L*.75), g.choice([-1, 1])*g.uniform(.050, .085)); tr.append((c, g.uniform(.05, .12)))
    f.add(U(0, *[U(.012, *[ball(c+V(g.normal(0, .16), g.normal(0, .16), .62+g.normal(0, .16))*s, s*.22) for _ in range(6)], cone(c, c+V(0, 0, s*.5), s*.06, s*.04)) for c, s in tr]).disp('fbm(p*70.)-.5', .008), m.grass('#5d7a35')); return f

@figure('M2', 'Großer Atem')
def m2():
    # a breathing thing as big as a barn. It draws in smoke, gives back weather, and moves on the difference
    f = Fig('M2', 2.45, az=38, unit=5, man=(1.18, -.35, 10), fixed=True, target=(.0, .06, 1.08), frame=3.5); ax = spline([(0, -1.22, .40), (0, -.80, .50), (0, -.25, .60), (.0, .28, .66), (.0, .66, .90), (.0, .86, 1.30), (0, 1.06, 1.68)], 24); d_ = np.r_[0, np.cumsum(ln(np.diff(ax, axis=0)))]; L = d_[-1]; rad = lambda s: np.interp(s/L, [0, .04, .10, .22, .40, .54, .62, .70, .78, .86, .92, .96, 1.], [.03, .34, .50, .56, .56, .50, .34, .20, .16, .20, .30, .44, .64])
    from scipy.spatial import cKDTree
    s_ = np.linspace(0, L, 700); P_ = np.stack([np.interp(s_, d_, ax[:, i]) for i in range(3)], 1); T_ = np.gradient(P_, axis=0); T_ /= ln(T_)[:, None]; T = cKDTree(P_); N1 = np.cross(T_, V(1, 0, 0)); N1 /= ln(N1)[:, None]
    def co(x): d, i = T.query(x); q = x-P_[i]; al = (q*T_[i]).sum(1); ds = L/699; s = s_[i]+np.where((i == 0) | (i == 699), al, np.clip(al, -ds, ds)); r = ln(q-al[:, None]*T_[i]); an = np.arctan2(q[:, 0], (q*N1[i]).sum(1)); return s, r, an, i
    pl = lambda s: np.abs(((s*9.5+.10*np.sin(s*5)) % 1)*2-1)      # pleats
    def ev(x):
        s, r, an, i = co(x); R0 = rad(s); deep = np.interp(s/L, [0, .04, .10, .58, .66, .72, 1], [0, .3, 1, 1, .45, .0, 0]); bo = np.clip((s/L-.66)/.10, 0, 1); hx = 1/np.maximum(np.abs(np.cos(((an+np.pi/6) % (np.pi/3))-np.pi/6)), .5); lob = (1-bo)*(.93*hx)*(1+.16*np.abs(np.sin(an)))+bo*(1+.045*np.clip((s/L-.86)/.14, 0, 1)*np.cos(an*8)); R1 = R0*lob*(1-.26*deep*(1-pl(s))); sag = np.clip((.10-x[:, 2])/.3, 0, 1); d = (r-R1)*.60; mouth = np.maximum(R0*.86-r, 0); th = .020; inn = r-(R1-th*1.6); d = np.maximum(d, np.where(s > L*.80, -inn*.7, -9)); d = np.maximum(d, (s-L)*.9); d = np.maximum(d, -(s+.0)-.02); fl = .012-x[:, 2]; return np.maximum(d, fl)
    b = vol(ev, (-.80, -1.45, -.004), (.80, 1.66, 2.50), .0100, slack=4.2, attr=lambda x: (lambda q: np.stack([q[0], pl(q[0]), q[2]/np.pi, q[1]/np.maximum(rad(q[0]), .05)], 1))(co(x)), ah=2)
    f.add(b, Mat(f'let k=a.y; let f=fbm(q*7.); let g=fbm(q*38.); var c=mix(vec3f(.62,.38,.095),vec3f(.030,.085,.12),sst(.38,.52,k)); c=mix(c,vec3f(.66,.60,.47),sst(.86,.91,k)); let we=.62+.6*f; let lip=sst({F(L*.655)},{F(L*.665)},a.x); let br=sst({F(L*.70)},{F(L*.695)},a.x)*lip; let ins=step(a.w,.93)*sst({F(L*.80)},{F(L*.84)},a.x); let pet=sst(.06,.12,abs(fract(a.z*4.+.5)-.5)); var h=mix(vec3f(.45,.29,.085),vec3f(.030,.105,.14),pet); let dp=sst({F(L*.80)},{F(L*1.0)},a.x); h=mix(h,mix(vec3f(.52,.11,.030),vec3f(.80,.72,.56),dp)*mix(.75,1.,pet),ins); c=mix(c,h,lip); c=mix(c,vec3f(.68,.46,.15),br); M.col=c*mix(we,.85+.2*f,lip)*(.85+.3*g); M.metal=br; M.rough=mix(.78,.28,lip); M.coat=.5*lip; M.sheen=.3*(1.-lip);', '(.0030*fbm(q*vec3f(26.,26.,26.))+.0016*fbm(q*110.))'))
    v3s = []; g = np.random.default_rng(8)      # three small valves on the back whistle when it breathes out
    for s, a, h in ((.55, .32, .24), (.86, -.28, .30), (1.20, .26, .20)): i = int(s/L*699); o = nrm(N1[i]*np.cos(a)*(1 if N1[i][2] > 0 else -1)+V(1, 0, 0)*np.sin(a)); r = rad(s)*.90; c = P_[i]+o*r; v3s.append(C(.006, U(.05, tube([c-o*.04, c+o*h*.5, c+o*h], [.085, .050, .046], smooth=4), torus(c+o*h, .048, .018, look(o))), cyl(c+o*h*.6, c+o*(h+.1), .034)))
    f.add(U(0, *v3s), m.brass(.3)); toe = []
    for s in (1, -1):
        for y in np.linspace(-1.0, .42, 7): toe.append(U(.02, ell((s*(.44+.05*np.sin(y*9)), y, .050), (.150, .072, .055), rot(0, 0, s*g.normal(0, 8))), ell((s*.34, y, .13), (.09, .06, .12))))
    f.add(U(.03, *toe).disp('fbm(p*20.)-.5', .012), Mat('let f=fbm(q*14.); M.col=mix(vec3f(.085,.050,.032),vec3f(.24,.145,.085),f); M.rough=.6;', '(.004*fbm(q*50.))')); mo = P_[-1]; di = T_[-1]; e = mo+di*.10; f.fog(f'let q=p-vec3f({F(e[0])},{F(e[1])},{F(e[2])}); let z=dot(q,vec3f({F(di[0])},{F(di[1])},{F(di[2])})); let r=length(q-z*vec3f({F(di[0])},{F(di[1])},{F(di[2])})+vec3f(0.,0.,-.35*z*z)); let w=.16+.42*z; return vec4f(sst(w,w*.3,r)*sst(-.12,.10,z)*sst(.80,.15,z)*sst(.36,.66,fbm(p*vec3f(4.5,4.5,4.5)+1.))*9.,.90,.92,.95);', 9., (-.70, .90, 1.55), (.70, 2.2, 3.0)); return f

@figure('M3', 'Karawanserei')
def m3():
    # a town of cloth that gets up in the morning. Fourteen poles are its legs, under its skin there is always room
    f = Fig('M3', 2.05, az=30, unit=10, man=(-1.02, -1.0, 60), fixed=True, target=(0, 0, .92), frame=3.45, exposure=1.0); g = np.random.default_rng(4); pk = [((0, 0), 1.62, .82), ((.62, .34), 1.12, .52), ((-.66, .20), 1.20, .55), ((.40, -.62), 1.00, .50), ((-.36, -.62), .95, .50), ((.05, .74), .92, .46)]; C_ = np.array([(*c, h, r) for c, h, r in pk])
    def hgt(x, y):       # cloth: hangs from the peaks, sags between, lifted hem in front
        o = np.full(x.shape, -9.); ids = np.zeros(x.shape)
        for k, (cx, cy, h, r) in enumerate(C_):
            rr = np.sqrt((x-cx)**2+(y-cy)**2); a = np.arctan2(x-cx, y-cy); u = rr/r; n = 10 if k == 0 else 8; sc = np.abs(np.cos(a*n/2+k)); z = .30+(h-.30)*np.exp(-u*2.15)*1.02-.045*np.clip(u, 0, 1.6)*(1-sc)-.055*np.clip(u-.75, 0, 1); b = z > o; o = np.where(b, z, o); ids = np.where(b, k, ids)
        return o, ids
    rim = lambda x, y: np.min([np.sqrt((x-cx)**2+(y-cy)**2)-r*(1.06+.035*np.cos(np.arctan2(x-cx, y-cy)*(10 if k == 0 else 8)+2*k)) for k, (cx, cy, h, r) in enumerate(C_)], 0)
    def ev(x):
        z, _ = hgt(x[:, 0], x[:, 1]); e = .012; gx = (hgt(x[:, 0]+e, x[:, 1])[0]-hgt(x[:, 0]-e, x[:, 1])[0])/(2*e); gy = (hgt(x[:, 0], x[:, 1]+e)[0]-hgt(x[:, 0], x[:, 1]-e)[0])/(2*e); sl = np.sqrt(1+gx*gx+gy*gy); d = np.abs(x[:, 2]-z)/sl-.0085; r = rim(x[:, 0], x[:, 1]); d = np.maximum(d, r*.9); val = np.maximum(np.maximum(np.abs(r+.012)-.006, x[:, 2]-z), z-.085+.030*np.abs(np.sin(np.arctan2(x[:, 0], x[:, 1])*34))-x[:, 2]); return np.minimum(d, val*.8)*.85
    b = vol(ev, (-1.32, -1.24, .10), (1.24, 1.28, 1.72), .0072, slack=2.6, attr=lambda x: np.stack([hgt(x[:, 0], x[:, 1])[1], 0*x[:, 0], rim(x[:, 0], x[:, 1]), 0*x[:, 0]], 1), ah=2); cs = ','.join(f'vec4f({F(cx)},{F(cy)},{F(h)},{F(r)})' for cx, cy, h, r in C_)
    f.add(b, Mat(f'var C=array<vec4f,6>({cs}); let k=i32(floor(a.x+.5)); let c=C[k]; let an=atan2(p.x-c.x,p.y-c.y); let seg=select(8.,10.,k==0); let w=an*seg/3.14159265+f32(k); let i=floor(w); let fr=fract(w); let f=fbm(q*9.); let rr=length(p.xy-c.xy)/c.w; var A=vec3f(.74,.62,.42); var B=vec3f(.55,.115,.065); if(k==1){{B=vec3f(.055,.20,.25);}} if(k==2){{B=vec3f(.66,.36,.055);}} if(k==3){{B=vec3f(.33,.075,.13);}} if(k==4){{B=vec3f(.13,.22,.10);}} if(k==5){{A=vec3f(.62,.30,.08);B=vec3f(.20,.055,.05);}} var o=mix(A,B,step(.5,fract(i*.5))); let pa=step(.86,h33(vec3f(i,floor(rr*5.),f32(k))).x); o=mix(o,vec3f(.40,.36,.28),pa*.8); o=mix(o,vec3f(.80,.62,.28),sst(.030,.022,abs(a.z+.055))*.9); o*=mix(.6,1.,sst(.0,.05,min(fr,1.-fr)*rr)); M.col=o*(.70+.5*f); M.rough=.9; M.sheen=.35; M.tl=.45; M.th=.004; M.f0=.03;', '(.0050*fbm(vec3f(p.xy*22.,p.z*10.))+.0016*fbm(q*120.))')); pole = []; ft = []; rope = []; fl = []; cl = []
    for k, (cx, cy, h, r) in enumerate(C_):
        top = V(cx, cy, h*1.0+.02); pole.append(cone(top+V(0, 0, -.55), top+V(0, 0, .13), .014, .010)); ft.append(ball(top+V(0, 0, .14), .020)); d = V(.8, .25, .05); L = .26 if k == 0 else .17; x = np.linspace(0, 1, 12)
        G_ = np.stack([np.stack([top[0]+x*L*.8, top[1]+.25*L*x+.02*np.sin(x*8+k), top[2]+.115+s*.050*(1-x)+.018*np.sin(x*7+k)*x], 1) for s in np.linspace(-1, 1, 5)]); fl.append((G_, k))
    an = np.linspace(0, 2*np.pi, 17)[:-1]+.12
    for j, a in enumerate(an):      # legs: poles in pairs, some in the middle of a step
        rr = np.linspace(.3, 2, 300); x, y = np.sin(a)*rr, np.cos(a)*rr; i = np.nonzero(rim(x, y) < -.03)[0][-1]; q = V(x[i], y[i], hgt(np.array([x[i]]), np.array([y[i]]))[0][0]); o = V(np.sin(a), np.cos(a), 0); st = (j % 3) == 1; kn = q+o*.075+V(0, .07*(1 if st else -.3), -.115); fo = q+o*(.05)+V(0, .15 if st else -.03, -q[2]+(.050 if st else .012)); pole += [cone(q+V(0, 0, .06), kn, .0135, .013), cone(kn, fo, .013, .010)]; ft += [ell(fo, (.034, .044, .014))]; cl.append(torus(kn, .015, .007, look(fo-kn)))
        rope.append(np.linspace(q+V(0, 0, .01), kn+(fo-kn)*.55, 6))
    f.add(U(0, *pole), m.wood('#8a6238', '#3d2615', scale=1.8)); f.add(U(0, *ft), m.leather('#4a2d1a')); f.add(U(0, *cl), m.brass(.35)); f.add(drape.strands(np.array(rope), .0042, .0042, h=.005), m.flat('#cbb88e', .8))
    for G_, k in fl: f.add(drape.sheet(G_, .003, .0045, k=2), m.cloth(['#b5301c', '#e0c070', '#1f5f6b', '#d9a531', '#b5301c', '#e8dcc2'][k], None, weave=600, tl=.3))
    f.add(U(0, *[ball(V(x, y, z), .020) for x, y, z in ((.0, .35, .42), (-.35, .30, .38), (.38, .40, .38), (.65, .05, .36), (-.70, -.10, .36), (-.12, .92, .30), (.30, -.25, .5), (-.3, -.2, .5))]), m.glow((1., .62, .25), 16.)); it = []      # stalls and people under the skin
    for _ in range(26): a = g.uniform(0, 2*np.pi); r = g.uniform(.1, .85); c = V(np.sin(a)*r, np.cos(a)*r, 0); s = g.uniform(.022, .05); it.append((c+V(0, 0, s*.8+.012), V(s, s*g.uniform(.6, 1.3), s*.8), rot(0, 0, g.uniform(0, 90)), .004))
    f.add(Boxes(it), Mat('let h=h11(a.w*91.); M.col=mix(mix(vec3f(.42,.24,.12),vec3f(.12,.26,.28),step(.4,h)),vec3f(.62,.42,.16),step(.7,h)); M.rough=.8;')); f.add(ell((0, 0, .0), (1.25, 1.22, .010)), m.cloth('#8a5a3a', '#5a2f22', weave=300, pattern='')); return f
