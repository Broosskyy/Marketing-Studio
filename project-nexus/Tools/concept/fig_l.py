"""Family L: sound, flame, memory, time, weather, gravity. Bodies made of a process."""
import numpy as np
from make import figure
import drape, forms, mats as m, sd
from forms import vol, splat, put, path, frame, scatter
from sd import *
from kit import *
FR3 = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)

@figure('L1', 'Klangfigur')
def l1():
    # a standing tone. It has no body; sand hangs where the air stays still and shows its shape. Another note, another shape
    from scipy.special import lpmv, spherical_jn
    f = Fig('L1', 2.0, az=24, man=(0, 0, 0), target=(0, 0, 1.0), frame=2.9); c = V(0, 0, 1.12); R = .92; kr = 11.7/R; Rt = rot(14, 10, 0)
    def fld(x):
        q = (x-c)@Rt; r = np.maximum(ln(q), 1e-4); ct = q[:, 2]/r; ph = np.arctan2(q[:, 0], q[:, 1]); return spherical_jn(5, kr*r)*lpmv(3, 5, ct)*np.cos(3*ph)/14., r
    def ev(x):
        v, r = fld(x); e = .012; g = np.stack([(fld(x+np.eye(3)[i]*e)[0]-fld(x-np.eye(3)[i]*e)[0])/(2*e) for i in range(3)], 1); gn = ln(g); d = np.abs(v)/np.sqrt(gn*gn+(np.abs(v)/.25)**2+1e-6); th = .015*np.clip((R+.02-r)/.30, .25, 1); d = np.sqrt(np.maximum(d-th, 0)**2+0)-np.maximum(th-d, 0); return np.maximum(d*.8, r-R)
    b = vol(ev, c-R-.02, c+R+.02, .0072, slack=2.4)
    f.add(b.disp('sst(.52,.36,fbm(p*7.+2.))*-1.+.35*(n3(p*46.)-.5)', .017), Mat('let f=fbm(q*9.); let g=n3(q*430.); let g2=n3(q*210.); M.col=mix(vec3f(.70,.53,.31),vec3f(.80,.69,.50),f); M.col=mix(M.col,vec3f(.34,.17,.10),step(.80,g)*.8); M.col*=.72+.5*g2; M.rough=.92; M.f0=.03; M.sheen=.3;', '(.0034*n3(q*300.)+.0020*n3(q*620.))')); g = np.random.default_rng(5); P_ = g.uniform(-R, R, (70000, 3))+c; v, r = fld(P_); keep = (np.abs(v) < .012) & (r < R*1.03) & (r > .2); P_ = P_[keep][:900]
    # below it the same tone, written on the floor
    x, y = np.meshgrid(np.linspace(-1.25, 1.25, 520), np.linspace(-1.25, 1.25, 520), indexing='ij'); ch = np.cos(3.3*x)*np.cos(5.9*y)-np.cos(5.9*x)*np.cos(3.3*y); rr = np.sqrt(x*x+y*y); gx, gy = np.gradient(ch, x[1, 0]-x[0, 0]); s = np.abs(ch)/np.sqrt(gx*gx+gy*gy+.35); hgt = .020*np.exp(-(s/.026)**2)*np.clip((1.22-rr)/.25, 0, 1)
    from scipy.ndimage import map_coordinates as mc
    fl = lambda q: (q[:, 2]-mc(hgt, [(q[:, 0]+1.25)/2.5*519, (q[:, 1]+1.25)/2.5*519], order=1, mode='nearest')+.0018)*.75; f.add(vol(fl, (-1.24, -1.24, -.012), (1.24, 1.24, .034), .0060, slack=2.), f.parts[0][1]); f.add(splat([put(ball((0, 0, 0), 1.), p, None, g.uniform(.0035, .0075)) for p in P_], .0052, band=.02), f.parts[0][1]); return f

@figure('L2', 'Docht')
def l2(st=4):
    # a flame as long as a finger. It lives in whatever has a wick, and every house changes what it can do
    f = Fig('L2', 1.25, az=16, unit=.2, man=(-.95, 1.9, 24), fixed=True, target=(.05, 0, .80), frame=2.80, exposure=.92, bloom=.10); f.dark = .72; g = np.random.default_rng(2)
    wax_ = m.wax('#d9c394'); X_ = V(.10, .05, 0)      # an old oil lamp made of a sardine tin and a cork
    tin = U(0, C(.004, box((0, 0, .15), (.40, .27, .15), .11), box((0, 0, .20), (.385, .255, .155), .10)), Shell(box((0, 0, .30), (.402, .272, .004), .11), .0))
    from sd import ext as ex
    def rr(w, h, r, n=8): return [(sx*(w-r)+r*np.cos(a), sy*(h-r)+r*np.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0+90, n))]
    tin = C(.003, ex(rr(.40, .27, .16), .14, r=.02, c=(0, 0, .14)), ex(rr(.385, .255, .15), .14, r=.018, c=(0, 0, .165))); rim = [tube([(*q, .28) for q in rr(.395, .265, .155)]+[(*rr(.395, .265, .155)[0], .28)], [.011, .011])]
    f.add(tin.at(X_), Mat(m.metal('#b9a77e', .28, '#4a3018', .7, dents=.002).code+' let b=sst(.045,.05,q.z)*sst(.235,.23,q.z); let st=sst(.50,.42,fbm(q*9.)); M.col=mix(M.col,vec3f(.06,.20,.30),b*st*.9); M.metal=mix(M.metal,.1,b*st*.9); let l=sst(.015,.010,abs(q.z-.14))*b*st; M.col=mix(M.col,vec3f(.80,.62,.25),l);', '(.004*fbm(q*7.))'), (X_, np.eye(3))); f.add(U(0, *rim).at(X_), m.metal('#c3b48a', .25)); f.add(ex(rr(.372, .242, .14), .003, c=(0, 0, .235)).at(X_), Mat('M.col=vec3f(.55,.33,.055); M.rough=.03; M.coat=1.; M.sss=.02; M.ssc=vec3f(1.,.7,.2);', '(.0016*sin(length(q.xy-vec2f(.02,.0))*70.)*exp(-length(q.xy)*5.))'), (X_, np.eye(3)))
    f.add(cyl(X_+V(0, 0, .22), X_+V(0, 0, .30), .098, .090, r=.012), Mat('let c=vor(q*26.); M.col=mix(vec3f(.30,.17,.08),vec3f(.58,.40,.23),c.x)*(.8+.3*n3(q*90.)); M.rough=.85;', '(.005*sst(.35,.15,vor(q*26.).x))')); wk = tube([X_+V(0, 0, .29), X_+V(.006, 0, .37), X_+V(.0, .01, .44)], [.020, .018, .015], smooth=4); f.add(wk, Mat('M.col=mix(vec3f(.55,.48,.38),vec3f(.012,.010,.009),sst(.33,.38,q.z)); M.rough=.9;', '(.002*sin(q.z*160.+atan2(q.x-.1,q.y)*3.))'))
    fb = X_+V(0, .01, .40); MA = V(-.62, .30, 0)+rot(0, 0, 64)@V(0, .30, .018); CA = V(.86+.045, .34, .28); fb, S_ = {1: (MA+V(0, 0, .0), .34), 2: (CA, .60), 3: (V(.52, .22, .78), .62), 4: (fb, .86)}[st]; fl_ = lambda s, t, l=0., h=1.: U(.10*s, ell(t+V(0, 0, .15*s), (.095*s, .088*s, .135*s)), tube([t+V(0, 0, .18*s), t+V(-.05*s-l*.3, 0, .36*s*h), t+V(.012*s-l, 0, .56*s*h), t+V(-.045*s-l*1.4, 0, .80*s*h)], [.080*s, .066*s, .036*s, .004], .03*s, smooth=6))
    fm = lambda t, s: Mat(f'let z=(p.z-{F(t[2])})/{F(s)}; let f=fbm(vec3f(p.xy*9.,p.z*5.)); var e=mix(vec3f(.10,.22,1.)*.8,vec3f(1.,.62,.22)*7.5,sst(.03,.20,z)); e=mix(e,vec3f(1.,.40,.075)*5.2,sst(.28,.74,z)); let core=sst(.35,.95,nv); e*=mix(.42,1.25,core); M.col=vec3f(.6,.3,.1); M.emi=e; M.rough=1.;'); f.add(fl_(S_, fb, .05 if st != 3 else -.16).disp('fbm(p*vec3f(9.,9.,5.))-.5', .020*S_), fm(fb, S_)); st == 4 and f.add(U(0, *[tube([fb+V(s*.075, .055, .15), fb+V(s*.16, .11, .19), fb+V(s*.19, .13, .28)], [.036, .020, .004], .01, smooth=5) for s in (1, -1)]), fm(fb, .9))
    # where it has been: a match, a stump of candle; and where it wants to go: a lantern without a wick
    ma = V(-.62, .30, 0); f.add(box((0, 0, 0), (.014, .30, .014), .003).at(ma+V(0, 0, .016), rot(0, 0, 64)), Mat('M.col=mix(vec3f(.62,.45,.26),vec3f(.015,.012,.010),sst(-.12,.04,q.y+.10*(fbm(q*30.)-.5))); M.rough=.8;', '(.002*n3(q*vec3f(90.,9.,90.)))'), (ma, rot(0, 0, 64))); f.add(ell(ma+rot(0, 0, 64)@V(0, .30, .018), (.026, .036, .026), rot(0, 0, 64)), m.flat('#0e0b0a', .9))
    ca = V(.86, .34, 0); f.add(U(.05, cyl(ca, ca+V(0, 0, .20), .13, .12, r=.02), ell(ca+V(.02, 0, .01), (.21, .19, .024)), tube([ca+V(-.115, .06, .19), ca+V(-.135, .07, .09), ca+V(-.15, .09, .03)], [.020, .026, .030], smooth=4)).disp('fbm(p*14.)-.5', .012), wax_); f.add(tube([ca+V(0, 0, .19), ca+V(.012, 0, .26), ca+V(.045, 0, .30)], [.011, .010, .008], smooth=4), m.flat('#0c0a09', .95)); sm = ca+V(.045, 0, .31)
    if st > 2: f.fog(f'let z=(p.z-{F(sm[2])}); let x=p.x-{F(sm[0])}-.05*sin(z*8.+1.)*sst(.0,.5,z)-.07*z; let y=p.y-{F(sm[1])}-.03*sin(z*6.); let r=length(vec2f(x,y)); let w=.012+.055*z; return vec4f(sst(w,w*.2,r)*sst(.0,.05,z)*sst(1.0,.25,z)*9.,.85,.87,.92);', 9., (sm[0]-.12, sm[1]-.12, sm[2]), (sm[0]+.26, sm[1]+.12, sm[2]+1.0))
    return f

@figure('L3', 'Abgerissenes Haus')
def l3():
    # the house is gone, its windows are still lit. They stand in the air where the walls used to be, and walk that way too
    f = Fig('L3', 2.05, az=33, unit=4, man=(-1.05, .30, 34), fixed=True, target=(-.10, 0, 1.12), frame=2.85, exposure=.96, bloom=.08); f.dark = .60; g = np.random.default_rng(13); FX, FY = .62, .56      # model 1:4
    pw = [m.paint(c, .55, '#7a5a3c', wear=.75, scale=2.5) for c in ('#d8d2c0', '#3f5f55', '#d8d2c0')]; pan = Mat('let f=fbm(q*7.); let g=n3(q*3.+4.); M.col=vec3f(.9,.7,.4); M.rough=.12; M.coat=1.; let cu=sst(.020,.028,abs(a.x)*0.+abs(q.x)); M.emi=vec3f(1.,.60,.24)*(1.5+2.6*f)*mix(.55,1.,sst(-.12,.14,q.z));'); dkp = Mat('M.col=vec3f(.03,.04,.05); M.rough=.05; M.coat=1.;'); cur = m.cloth('#c9b79a', '#a5543e', weave=1500, tl=.6, th=.003); W_ = []
    def window(c, face, w=.115, h=.165, lit=True, tilt=0, mat=0, cross=2, shutter=False, arch=False, sill=True, open_=0):
        R = rot(tilt*.6, tilt, 0)@rot(z=face); c = V(*c); X_ = lambda n: n.at(c, R); b = .013; fr = [box((s*w, 0, 0), (b, .020, h+b), .003) for s in (1, -1)]+[box((0, 0, s*h), (w+b, .020, b), .003) for s in (1, -1)]+[box((0, .004, 0), (.006, .010, h), .002)]+[box((0, .004, -h+2*h*k/(cross+1)), (w, .010, .005), .002) for k in range(1, cross+1)]
        if sill: fr += [box((0, .030, -h-b*1.4), (w+.030, .045, .009), .003), box((0, .012, h+b*1.7), (w+.022, .028, .011), .003)]
        f.add(X_(U(0, *fr)), pw[mat], (c, R)); f.add(X_(box((0, -.006, 0), (w, .003, h))), pan if lit else dkp, (c, R))
        if lit: x = np.linspace(-w*.98, -w*.30, 18); G_ = [np.stack([sg*(x+(z < 0)*0), -.018+.010*np.sin(x*260+k), 0*x+z], 1) for k, z in enumerate(np.linspace(h*.96, -h*.75, 9)) for sg in (1,)]; f.add(X_(drape.sheet(np.array(G_), .0022, .0045, k=2)), cur, (c, R)); f.add(X_(drape.sheet(np.array(G_)*V(-1, 1, 1), .0022, .0045, k=2)), cur, (c, R))
        if shutter:
            for s in (1, -1): a = rot(z=-s*(20+15*g.random())); q = c+R@V(s*(w+b), .018, 0); f.add(U(0, box((s*w*.5, 0, 0), (w*.5, .007, h), .002), *[box((s*w*.5, .008, z), (w*.42, .003, .006), .001) for z in np.linspace(-h*.85, h*.85, 13)]).at(q, R@a), pw[1], (q, R@a))
        W_.append(c)
    window((-.36, FY, .98), 0, shutter=True); window((.02, FY+.05, 1.02), 0, tilt=3); window((.38, FY, .97), 0, shutter=True, lit=False); window((-.33, FY+.02, .40), 0, h=.19, w=.14, tilt=-2); window((.0, FY-.02, 1.52), 0, w=.085, h=.115, cross=1, tilt=2)
    window((-FX-.10, .24, .99), -90 if False else 90, tilt=-3) if False else None
    window((FX+.12, .22, 1.00), -90, tilt=2); window((FX+.10, -.22, .97), -90, shutter=False, lit=False); window((FX+.14, -.02, .40), -90, h=.18, w=.13, tilt=-3); window((-.12, -FY, 1.05), 180); window((-FX-.05, -.10, 1.0), 90, lit=True); window((FX+.05, .02, 1.50), -90, w=.07, h=.075, cross=1)
    d = V(.28, FY+.02, .37); X_ = lambda n: n.at(d); f.add(X_(U(0, *[box((s*.135, 0, .0), (.016, .030, .27), .003) for s in (1, -1)], box((0, 0, .275), (.151, .030, .018), .003), box((0, .02, .315), (.185, .055, .010), .003))), pw[0], (d, np.eye(3))); f.add(X_(box((0, -.012, 0), (.120, .003, .255))), pan, (d, np.eye(3))); hr = rot(z=-52); q = d+V(.118, .02, 0); f.add(U(0, box((-.118, 0, 0), (.117, .010, .250), .002), *[box((-.118+x, .010, z), (.040, .004, hh), .002) for x in (-.052, .052) for z, hh in ((-.13, .085), (.10, .11))]).at(q, hr), m.paint('#8c2f22', .4, '#5d4330', wear=.6, scale=2.), (q, hr)); f.add(ball(q+hr@V(-.215, .020, -.01), .010), m.brass(.25))
    f.add(U(0, *[box((.28+.01*k, FY+.12+.085*k, .095-.034*k), (.19-.004*k, .048, .012), .003, rot(0, (-1)**k*2, k*3)) for k in range(3)]), m.stone('#a39c8e', '#6b655a', scale=3.))
    rf = m.paint('#8a3e2a', .7, '#5a2a1c', wear=.5, scale=3.); tl = []        # a few tiles still know the roof
    for s in (1, -1):
        for i in range(9):
            for j in range(4):
                if g.random() < .60-.10*j+(.25 if i < 2 else 0): y = -.60+i*.152; t = j/4+.05; x = s*(.05+t*.62); z = 1.92-t*.50; tl.append(ell((0, 0, 0), (.060, .072, .012), rot(0, s*39+g.normal(0, 5), g.normal(0, 5))).at((x, y, z)))
    f.add(U(0, *tl), rf); ch = V(-.30, -.24, 1.86); br = Boxes([(V(sx, sy, z)+ch, V(.036, .017, .0125) if abs(sy) > .04 else V(.017, .036, .0125), rot(0, 0, g.normal(0, 3)), .002) for k, z in enumerate(np.arange(-.10, .13, .0285)) for sx, sy in (((-.040+.02*(k % 2)), .062), (.040+.0*(k % 2), .062), (-.040, -.062), (.040-.02*(k % 2), -.062), (-.078, 0), (.078, 0)) if not (z < -.05 and g.random() < .5)]); f.add(br, Mat('let f=fbm(q*30.); M.col=mix(vec3f(.36,.12,.07),vec3f(.52,.24,.14),h11(a.w*91.))*(.7+.5*f); M.rough=.85;', '(.002*fbm(q*90.))')); f.add(rev(wall([(.040, .0), (.044, .055), (.036, .09)], .008), .002).at(ch+V(0, 0, .135)), m.bark('#a5583c', '#5a2a1c'))
    c = ch+V(0, 0, .23); f.fog(f'let z=p.z-{F(c[2])}; let x=p.x-{F(c[0])}+.10*sin(z*7.)*sst(.0,.3,z)+.35*z*z; let y=p.y-{F(c[1])}; let r=length(vec2f(x,y)); let w=.030+.16*z; return vec4f(sst(w,w*.15,r)*sst(.0,.04,z)*sst(.55,.12,z)*sst(.30,.62,fbm(p*vec3f(9.,9.,6.)))*16.,.82,.80,.80);', 16., (c[0]-.36, c[1]-.16, c[2]), (c[0]+.16, c[1]+.16, c[2]+.52)); lp = V(.50, FY+.06, .66); f.add(U(.001, ell(lp, (.020, .020, .026))), m.glow((1., .66, .30), 9.)); f.add(U(0, torus(lp+V(0, 0, .024), .020, .004), tube([lp+V(0, 0, .024), lp+V(0, -.01, .065), lp+V(0, -.06, .06)], [.004, .004], smooth=4)), m.iron(.5)); f.add(U(0, tube([(-.62, FY+.05, 1.32), (-.62, FY+.05, .72), (-.60, FY+.09, .66)], [.016, .016], smooth=0), box((-.62, FY+.05, 1.08), (.022, .022, .008), .002)), m.metal('#6f8a86', .5, '#2c3a30')); return f

def hare(ph, k=1.0):
    """One instant of a leap. ph 0 gathered on the ground .. .5 stretched in the air .. 1 landing. Looks along +y, centre of the body at the origin."""
    s = np.sin(ph*np.pi); st = s**1.2; ar = .06-.10*st; hip = V(0, -.26-.07*st, .02-.03*st); mid = V(0, -.02, .05+ar); sh = V(0, .22+.05*st, -.0+.02*st); hd = sh+V(0, .20, .16-.02*st); land = max(0, (ph-.62)/.38)
    o = [tube([hip, mid, sh], [.128, .118, .105], .06, smooth=5), tube([sh+V(0, .02, .03), hd], [.085, .062], .04, smooth=3), ell(hd+V(0, .055, .012), (.062, .098, .064), rot(-14)), ell(hip+V(0, -.13, .06), (.040, .048, .040))]
    for q in (1, -1):
        o.append(tube([hd+V(q*.026, -.005, .050), hd+V(q*.050, -.10-.06*st, .17-.05*st), hd+V(q*.062, -.22-.09*st, .235-.12*st)], [.022, .034, .010], .01, smooth=5)); g1 = (1-st)
        kn = hip+V(q*.085, .14*g1-.10*st+.10*land, -.13-.0*st); hk = kn+V(q*.0, -.16*g1-.20*st+.12*land, -.12+.08*st); to = hk+V(0, .17*g1-.22*st+.10*land, -.06+.02*st); o.append(tube([hip+V(q*.06, 0, .0), kn, hk, to], [.095, .062, .030, .028], .04, smooth=4))
        el = sh+V(q*.050, -.04*g1+.10*st, -.13+.03*st); pa = el+V(0, .05*g1+.20*st+.05*land, -.16+.11*st-.05*land); o.append(tube([sh+V(q*.045, .0, -.02), el, pa, pa+V(0, .045, -.012)], [.060, .036, .022, .022], .03, smooth=4))
    return U(.035, *o)
@figure('L4', 'Sprungbahn')
def l4():
    # it does not live in one moment but in three seconds at once. We see the whole leap, it thinks we are the slices
    f = Fig('L4', 1.75, az=-68, man=(0, 0, 0), target=(0, 0, .95), frame=4.0); n = 30; its = []; Lx = 2.7
    for i in range(n+1):
        u = i/n; y = -1.42+u*Lx; two = u*1.18; ph = np.clip((two-.06)/.92, 0, 1); z = .30+1.02*4*ph*(1-ph)*.98; dz = 1.02*4*(1-2*ph)*.42 if .02 < ph < .98 else 0; k = .72+.42*u; h = hare(ph); R = rot(np.degrees(np.arctan2(dz, 1.9))*.85); its.append(put(h, (0, y, z*1.0), R, k, (u, i/n, 0, 0)))
    b = splat(its, .0078, k=.012, ah=2, band=.045); f.add(b, Mat('let u=clamp((q.y+1.70)/3.35,0.,1.); let f=fbm(q*8.); let past=vec3f(.80,.77,.71); let mid=vec3f(.72,.46,.30); let now=vec3f(.42,.095,.040); var c=mix(past,mid,sst(.20,.68,u)); c=mix(c,now,sst(.62,.93,u)); let gr=sst(.0,-.30,gC); M.col=c*(.86+.25*f)*mix(1.,.55,gr*sst(.1,.7,u)); M.rough=mix(.55,.20,sst(.35,.9,u)); M.coat=sst(.45,.9,u)*.9; M.sss=.006; M.ssc=vec3f(1.,.85,.7); M.f0=.04;', '(.0004*fbm(q*60.))')); u = 1.; ph = 1.; hd = None
    e = its[-1]; k = 1.14; T = V(0, -1.42+Lx, .30); ph = np.clip((1.18-.06)/.92, 0, 1); hh = T+V(0, .22+.20, .16)*k; f.add(U(0, *[ball(hh+V(q*.058, .070, .030)*k, .0165*k) for q in (1, -1)]), m.flat('#0c0a09', .06, coat=1)); g = np.random.default_rng(3); du = [(V(g.normal(0, .10), -1.75-abs(g.normal(0, .22)), abs(g.normal(0, .06))+.01), None, g.uniform(.3, 1.)) for _ in range(46)]; f.add(Inst(ball((0, 0, 0), .014), du), m.flat('#cfc6b6', .8)); return f

@figure('L5', 'Wetter')
def l5():
    # sixty metres of cloud that has learned to stay with people. It walks on its rain
    f = Fig('L5', 3.0, az=20, unit=20, man=(.62, .30, 30), fixed=True, target=(0, 0, 1.50), frame=3.45); f.dark = .22; g = np.random.default_rng(31); bl = []
    def heap(c, r, n, spread, up=.6):
        for _ in range(n): d = nrm(g.normal(size=3)*V(1, 1, .8)+V(0, 0, up)); q = g.uniform(.25, .52)*r; bl.append((V(*c)+d*V(*spread)*r*g.uniform(.75, 1.05), q))
    bl += [(V(0, 0, 1.55), .42), (V(-.42, .05, 1.45), .32), (V(.42, 0, 1.48), .34), (V(.05, 0, 2.05), .38), (V(.02, 0, 2.45), .26), (V(-.75, .02, 1.36), .20), (V(.76, .05, 1.38), .20)]; heap((0, 0, 1.55), .46, 60, (1.35, .9, .8)); heap((-.55, 0, 1.45), .30, 34, (1.2, .9, .7)); heap((.55, 0, 1.48), .32, 34, (1.2, .9, .7)); heap((.04, 0, 2.05), .40, 56, (.95, .85, .95)); heap((.02, 0, 2.42), .26, 24, (1.1, .9, .7))
    an = [(V(.05+x*1.0, y, 2.66+.05*np.sin(x*4)), r) for x, y, r in ((.12+.95*q*np.cos(t), .52*q*np.sin(t), (.27-.17*q)*g.uniform(.8, 1.15)) for q, t in zip(np.sqrt(g.uniform(0, 1, 170)), g.uniform(0, 6.283, 170)))]; from scipy.spatial import cKDTree; B_ = np.array([(*c, r) for c, r in bl]); A_ = np.array([(*c, r) for c, r in an])
    def ev(x):
        o = np.full(len(x), 9.); 
        for S_, sq, k in ((B_, 1., .055), (A_, .42, .09)):
            y = x.copy(); y[:, 2] *= 1/sq; Q = S_.copy(); Q[:, 2] /= sq; T = cKDTree(Q[:, :3]); d, i = T.query(y, 12, workers=4); e = np.sort(d-Q[i, 3], 1); v = e[:, 0]
            for j in range(1, 5): h = np.maximum(k-np.abs(v-e[:, j]), 0)/k; v = np.minimum(v, e[:, j])-h*h*k*.25
            v = v*(sq if sq < 1 else 1); h = np.maximum(.10-np.abs(o-v), 0)/.10; o = np.minimum(o, v)-h*h*.025
        return np.maximum(o, (1.24+.03*np.sin(x[:, 0]*9)+.02*np.sin(x[:, 1]*13)-x[:, 2])*.9)
    b = vol(ev, (-1.32, -.78, 1.16), (1.36, .78, 2.90), .0095, slack=1.8); f.add(b.disp('1.7*(fbm(p*4.6)-.5)+.40*(fbm(p*10.)-.5)-.20*vor(p*8.).x+.10', .064), Mat('let f=fbm(q*6.); let lo=sst(1.62,1.20,q.z); M.col=mix(vec3f(.90,.90,.90),vec3f(.20,.225,.26),lo*.92); M.rough=1.; M.f0=.0; M.sss=.045; M.ssc=vec3f(1.,.98,.95); let gl=sst(.62,.80,fbm(q*3.1+5.))*sst(1.5,1.28,q.z)*sst(-.1,.4,q.x); M.emi=vec3f(1.,.74,.42)*gl*1.5;', '(.0035*fbm(q*24.))')); ra = []
    for _ in range(1500): x = g.normal(0, .42); y = g.normal(0, .26); 
    for _ in range(1300):
        x, y = g.uniform(-.92, .92), g.uniform(-.42, .42); dn = np.clip(.55+.45*np.sin(x*4.2+1.4)+.25*np.sin(x*9.), 0, 1)
        if g.random() > dn or (x/.95)**2+(y/.45)**2 > 1: continue
        z1 = g.uniform(.05, 1.25); l = g.uniform(.10, .34); z0 = max(z1-l, .004); sl = .16; ra.append(np.stack([V(x-sl*(1.25-z)+0, y, z) for z in (z1, (z1+z0)/2, z0)]))
    f.add(drape.strands(np.array(ra), .0032, .0024, h=.0062, k=1), Mat('M.col=vec3f(.62,.70,.76); M.rough=.12; M.coat=.8; M.tl=.6; M.th=.002; M.f0=.05;')); f.add(U(.02, *[ell((g.normal(-.12, .42), g.normal(0, .22), .0), (g.uniform(.05, .20), g.uniform(.04, .12), .0050)) for _ in range(22)]), Mat('M.col=vec3f(.20,.22,.23); M.rough=.03; M.coat=1.; M.f0=.06;'))
    ho = V(-.86, .42, 0); f.add(U(0, box(ho+V(0, 0, .055), (.10, .075, .055), .003)), m.flat('#d6cdbb', .8)); f.add(ext([(-.092, .11), (0, .185), (.092, .11)], .11, c=ho, R=np.stack([V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)], 1)), m.flat('#8a3b28', .8)); f.add(U(0, *[box(ho+V(x, .076, .055), (.014, .002, .018)) for x in (-.05, .05)]), m.glow((1., .62, .25), 3.)); tr = [(V(-.60, .52, 0), .17), (V(-.70, .30, 0), .13), (V(.95, .20, 0), .15), (V(.86, .44, 0), .11)]; f.add(U(0, *[cone(c, c+V(0, 0, s*.6), .010, .006) for c, s in tr]), m.wood('#5a4330')); f.add(U(0, *[U(.03, *[ball(c+V(g.normal(0, .22), g.normal(0, .22), .75+g.normal(0, .16))*s, s*.26) for _ in range(9)]) for c, s in tr]).disp('fbm(p*50.)-.5', .012), m.grass('#5d7a35')); return f

@figure('L6', 'Umlauf')
def l6(kk=1.):
    # five small moons keep a common middle. The being is the middle; one sees it only because the light bends there
    f = Fig('L6', 2.6, az=0, man=(0, 0, 0), target=(0, 0, 1.45), frame=3.7); f.dark = .45; g = np.random.default_rng(12); c0 = V(0, 0, 1.42); kk > .25 and f.add(ball(c0, .27*min(1, kk*1.05)), Mat('M.col=vec3f(1.); M.rough=.0; M.abso=vec3f(.12,.05,.02);', None, ior=1.22, eps=.0014)); Ro = rot(24, 0, 0)@rot(0, 13, 0)
    orb = [(.62, 205, 6, .105), (.86, 38, -7, .150), (1.10, 128, 4, .235), (1.34, 318, -5, .185), (1.56, 250, 9, .085)]; P_ = []; th = []
    for r, a, i, s in orb:
        Q = Ro@rot(i, i*.7, 0); p = lambda t: c0+Q@V(np.cos(t)*r, np.sin(t)*r, 0); e_ = np.clip(kk*1.9-.18*len(P_), 0, 1); e_ = e_*e_*(3-2*e_); q0 = V(*((-.02, .55), (.44, .40), (-1.0, .05), (.98, -.05), (-.46, .50))[len(P_)], s); P_.append((q0+(p(np.radians(a))-q0)*e_, s, Q)); q = np.radians(a)+np.linspace(.0, 2*np.pi, 2000)
        for k in range(260): w = g.uniform(0, 1)**1.8; t = np.radians(a)-(s/r+.06)-w*4.6*kk; o = p(t)+g.normal(0, .010+.012*w, 3); th.append((o, None, g.uniform(.35, 1.)*(1.15-.8*w)))
    kk >= .75 and f.add(splat([put(ball((0, 0, 0), .0085), t, None, k_) for t, _, k_ in th], .0072, band=.026), Mat('let f=n3(q*20.); M.col=mix(vec3f(.45,.38,.30),vec3f(.75,.72,.66),f); M.rough=.7; M.emi=vec3f(.9,.75,.55)*.10;'))
    a, s, Q = P_[0]; f.add(ball(a, s).disp('sst(.05,.0,vor(p*13.).y-vor(p*13.).x)*-1.', s*.05), m.lava('#1b1614', (1., .25, .04), k=6., scale=1.6))
    a, s, Q = P_[1]; f.add(ball(a, s), Mat('let k=fbm(q*9.+2.); let l=sst(.505,.525,k); let f=fbm(q*30.); M.col=mix(vec3f(.012,.085,.16),mix(vec3f(.13,.22,.06),vec3f(.40,.34,.18),f),l); M.rough=mix(.05,.8,l); M.coat=1.-l; let cl=sst(.55,.68,fbm(q*vec3f(11.,11.,22.)+9.)); M.col=mix(M.col,vec3f(.85),cl*.9); M.rough=mix(M.rough,1.,cl); M.coat*=1.-cl;', '(.006*sst(.505,.56,fbm(q*9.+2.)))'), (a, rot(12, 20, 30)))
    a, s, Q = P_[2]; cr = scatter(46, a-s*1.1, a+s*1.1, .055, 8, lambda p: abs(np.linalg.norm(p-a)-s) < .02); rr = g.uniform(.012, .060, len(cr)); T = [(a+nrm(p-a)*s, r) for p, r in zip(cr, rr)]
    def moon(x):
        d = ln(x-a)-s
        for p, r in T: q = ln(x-p)/r; d = d+np.where(q < 1.7, np.where(q < 1, .34*r*(1-q*q)-.10*r, -.10*r*np.clip((1.7-q)/.7, 0, 1)**2), 0)
        return d*.85
    f.add(vol(moon, a-s*1.12, a+s*1.12, .0042), Mat('let f=fbm(q*9.); let g=fbm(q*40.); M.col=mix(vec3f(.30,.29,.28),vec3f(.58,.56,.52),f)*(.75+.4*g); M.col=mix(M.col,vec3f(.16,.155,.16),sst(.52,.62,fbm(q*4.+3.))*.6); M.rough=.95;', '(.0022*fbm(q*70.))'))
    a, s, Q = P_[3]; f.add(ball(a, s), Mat('let z=q.z*26.+1.6*fbm(q*6.); let b=.5+.5*sin(z); let c=.5+.5*sin(z*2.3+1.); M.col=mix(vec3f(.62,.43,.26),vec3f(.80,.70,.54),b); M.col=mix(M.col,vec3f(.44,.20,.11),c*.45); M.rough=.55; M.sss=.006; M.ssc=vec3f(1.,.85,.7);'), (a, rot(18, -14, 0))); RR = rot(18, -14, 0)@rot(14, 0, 0); ri = [np.stack([np.cos(t)*r, np.sin(t)*r, 0*t], 1)@RR.T+a for r in (.255, .285, .300, .335, .350) for t in (np.linspace(0, 2*np.pi, 120),)]; f.add(drape.strands(np.array(ri), np.array([.0085, .0060, .0050, .0085, .0050])[:, None]*np.ones((1, 120)), h=.0045), m.flat('#b59a78', .7))
    a, s, Q = P_[4]; f.add(ball(a, s).disp('fbm(p*16.)-.5', .016), m.grass('#5f7d33')); tn = nrm(V(-.3, .5, 1)); f.add(tube([a+tn*s*.9, a+tn*(s+.05), a+tn*(s+.10)+V(.01, 0, 0)], [.010, .007, .005], smooth=4), m.wood('#5a4330')); f.add(U(.02, *[ball(a+tn*(s+.115)+g.normal(0, .020, 3), .026) for _ in range(8)]).disp('fbm(p*60.)-.5', .008), m.grass('#7d9a3a')); return f
