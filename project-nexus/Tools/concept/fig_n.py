"""Family N: drawn and inflated. Cartoon bodies of our own, without borrowed faces."""
import numpy as np
from make import figure
import drape, forms, mats as m, sd
from forms import vol, splat, put, path, frame, scatter, glyphs
from sd import *
from kit import *
FR3 = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)

@figure('N1', 'Krakel')
def n1():
    # one line of wax crayon that never left the paper until it did. Its free end is still drawing
    f = Fig('N1', 1.42, az=4, man=(0, 0, 0), target=(0, 0, .75), frame=2.3); g = np.random.default_rng(17); P_ = [(.36, .05, .035), (.24, .12, .030), (.13, .04, .035), (.19, -.05, .05), (.26, .02, .20), (.20, .03, .38)]
    a0 = 0.
    for i in range(150):      # the tangle: a fist that goes round and round
        t = i/150; a = i*.62; w = 1+.16*np.sin(i*.37)+.10*np.sin(i*.91+1); r = .43*w; tilt = .9*np.sin(t*9.2)+.35*np.sin(t*23); p = V(np.cos(a)*r, np.sin(a)*r*.62*np.sin(tilt)*.9, np.sin(a)*r*.86*np.cos(tilt*.6)); P_.append(tuple(V(.0, .0, .80)+p+g.normal(0, .012, 3)))
    P_ += [(-.20, .02, .40), (-.27, .0, .20), (-.20, -.04, .05), (-.13, .06, .034), (-.25, .13, .030), (-.38, .05, .035), (-.30, -.02, .06), (-.24, .02, .24), (-.30, .05, .50), (-.42, .12, .74), (-.60, .20, .86), (-.74, .26, 1.02)]
    line, _, L = path(P_, 5200); wr = lambda n, s, k=60: np.stack([np.interp(np.arange(n), np.linspace(0, n, k), g.normal(0, s, k)) for _ in range(3)], 1); r = .0165*(1+.16*np.interp(np.arange(5200), np.linspace(0, 5200, 900), g.normal(0, 1, 900))); f.add(drape.strands((line+wr(5200, .004, 1500))[None], np.clip(r, .010, .022), h=.0046, k=3), Mat('let f=fbm(q*26.); let g=n3(q*150.); M.col=mix(vec3f(.62,.060,.030),vec3f(.86,.16,.055),f); M.col=mix(M.col,vec3f(.92,.45,.32),sst(.66,.82,g)*.55); M.rough=.62; M.coat=.10; M.sss=.003; M.ssc=vec3f(1.,.4,.3);', '(.0024*n3(q*150.)+.0012*n3(q*330.))'))
    # right arm: a loose loop on the hip
    ar, _, _ = path([(.34, .10, .86), (.60, .16, .92), (.70, .18, .72), (.56, .20, .60), (.40, .20, .62), (.36, .16, .74)], 400); f.add(drape.strands((ar+wr(400, .004, 120))[None], .0165, .0155, h=.0046, k=3), f.parts[0][1]); bl = Mat('let g=n3(q*150.); M.col=mix(vec3f(.018,.020,.050),vec3f(.10,.11,.20),sst(.6,.85,g)); M.rough=.6;', '(.0022*n3(q*150.))')
    for s, q, R0 in ((1, .0, .062), (-1, .8, .078)):       # two eyes, scribbled round and round
        t = np.linspace(0, 1, 420); a = t*2*np.pi*5.4+q; rr = R0*(1-.80*t); c = V(s*.125, .40, .90+.02*s); sp_ = c+np.stack([np.cos(a)*rr, .010*np.sin(a*2)+.022*t, np.sin(a)*rr*1.12], 1); f.add(drape.strands(sp_[None], .0088, .0088, h=.0036), bl)
    mo, _, _ = path([(.17, .43, .70), (.09, .455, .665), (.0, .46, .672), (-.07, .455, .655), (-.17, .43, .69), (-.19, .42, .725)], 160); f.add(drape.strands((mo+wr(160, .002, 60))[None], .0095, .0080, h=.0036), bl)
    # what it is drawing: a door in the air, not yet closed
    c = V(-.98, .30, 0); dr, _, _ = path([(-.74, .26, 1.02), (-.735, .27, 1.20), (-.80, .28, 1.33), (-.96, .30, 1.385), (-1.12, .32, 1.32), (-1.185, .33, 1.18), (-1.19, .335, .80), (-1.185, .34, .40), (-1.19, .33, .03), (-1.0, .30, .025), (-.79, .28, .030), (-.76, .27, .035), (-.755, .27, .30), (-.75, .27, .52), (-.752, .268, .60)], 1100); yb = Mat('let g=n3(q*150.); let f=fbm(q*22.); M.col=mix(vec3f(.045,.16,.42),vec3f(.12,.34,.66),f); M.col=mix(M.col,vec3f(.55,.70,.85),sst(.66,.84,g)*.5); M.rough=.62; M.coat=.1;', '(.0022*n3(q*150.))'); f.add(drape.strands((dr+wr(1100, .004, 330))[None], .0150, .0150, h=.0046, k=3), yb); kn, _, _ = path([(-.86, .29, .66), (-.88, .30, .70), (-.92, .30, .68), (-.90, .30, .64), (-.86, .29, .655), (-.87, .295, .69), (-.905, .30, .685)], 120); f.add(drape.strands(kn[None], .0120, .0100, h=.0040), Mat('M.col=vec3f(.86,.58,.05); M.rough=.6;', '(.0022*n3(q*150.))')); return f

@figure('N2', 'Götterspeise')
def n2():
    # a god made of jelly. Every blow runs through it once and comes back
    f = Fig('N2', 1.62, az=10, man=(0, 0, 0), target=(0, 0, .8), frame=2.35); g = np.random.default_rng(9); th = np.radians
    prof = [(.19, .0), (.55, .0), (.64, .035), (.665, .11), (.60, .20), (.565, .30), (.58, .40), (.535, .52), (.44, .60), (.415, .68), (.42, .76), (.385, .86), (.30, .93), (.20, .955), (.165, .92), (.155, .5), (.17, .2)]
    q_ = np.array(prof); base = rev(prof, .018)
    def bend(x): z = np.clip(x[:, 2], 0, 1.3); y = x.copy(); y[:, 0] -= .20*z**1.6+.035*np.sin(z*7.5); y[:, 1] -= .06*np.sin(z*5.); s = 1+.045*np.sin(z*9.+1.); y[:, :2] /= s[:, None]; y[:, 2] = x[:, 2]*.93; return y
    def ev(x): y = bend(x); a = np.arctan2(y[:, 0], y[:, 1]); r = ln(y[:, :2]); fl = np.abs(np.cos(a*6+.35*y[:, 2]))**.75; k = np.clip((r-.17)/.25, 0, 1); return (base.ev(y)+(1-fl)*.060*k*np.clip(1.2-y[:, 2]*.3, 0, 1))*.85
    b = vol(ev, (-.80, -.80, -.01), (1.05, .80, .97), .0065, slack=2.); f.add(b, Mat('M.col=vec3f(1.); M.rough=.03; M.abso=vec3f(.30,4.6,3.1);', '(.0010*fbm(p*9.))', ior=1.34, eps=.0014)); at = lambda x, y, z: V(x+.20*z**1.6+.035*np.sin(z*7.5), y+.06*np.sin(z*5.), z/.93)
    # what it has swallowed: keys to doors that no longer exist
    f.add(U(0, *[ell(at(*c), (.045, .040, .042), rot(*g.uniform(0, 90, 3))) for c in ((-.36, .26, .18), (.40, .22, .30), (.10, .46, .12))]), Mat('M.col=vec3f(.34,.010,.018); M.rough=.12; M.coat=1.; M.sss=.004; M.ssc=vec3f(1.,.2,.2);')); key = U(.001, torus((0, 0, .082), .032, .0085, rot(90, 0, 0)), cyl((0, 0, -.095), (0, 0, .050), .0085), box((.022, 0, -.078), (.022, .005, .014)), box((.018, 0, -.044), (.016, .005, .008))); f.add(key.at(at(-.12, .34, .36), rot(18, -48, 10), 1.35), m.brass(.22)); f.add(U(.001, rev([(0, -.006), (.075, -.006), (.082, 0), (.075, .006), (0, .006)], .001)).at(at(.27, .36, .10), rot(64, 20, 0)), m.gold(.2)); f.add(U(.002, box((0, 0, .10), (.013, .0035, .11), .003), U(0, *[box((x, 0, .245), (.0035, .003, .045), .002) for x in (-.017, -.006, .006, .017)]), box((0, 0, .205), (.021, .003, .010), .002)).at(at(.16, .28, .42), rot(10, 38, 0), 1.1), m.metal('#c3c6c9', .15))
    # cream: its mood, whipped up or flat
    t = np.linspace(0, 1, 900); a = t*2*np.pi*4.3; top = V(.232, .0, .985); rr = .205*(1-t)**.85+.010; p = top+np.stack([np.cos(a)*rr, np.sin(a)*rr, .30*t**1.1], 1)+V(.07, 0, 0)*t[:, None]**2; rs = .070*(1-t)**.75+.012; cr = drape.strands(p[::3][None], rs[::3], h=.0055, k=3)
    f.add(cr.disp('sin(atan2(p.x-.24,p.y)*17.+p.z*30.)', .006), Mat('M.col=vec3f(.86,.80,.70); M.rough=.42; M.sss=.012; M.ssc=vec3f(1.,.9,.75); M.coat=.15;', '(.0010*fbm(q*50.))')); ch = top+V(.085, .0, .335); f.add(C(.012, ball(ch, .058), ball(ch+V(0, 0, .072), .024)), Mat('M.col=vec3f(.42,.010,.015); M.rough=.09; M.coat=1.; M.sss=.004; M.ssc=vec3f(1.,.15,.1);')); f.add(tube([ch+V(0, 0, .045), ch+V(.02, 0, .12), ch+V(.075, .01, .19)], [.0042, .0036, .0052], smooth=6), m.flat('#4a5a1e', .5))
    f.add(rev([(0, -.0), (.60, -.0), (.70, .004), (.86, .035), (.885, .052), (.86, .050), (.69, .018), (.58, .014), (0, .014)], .003).at((0, 0, .0)), m.porcelain('#e8e6df')); f.parts = [(n.at((0, 0, .016)), mt, None) if i < len(f.parts)-1 else (n, mt, fr) for i, (n, mt, fr) in enumerate(f.parts)]; return f

@figure('N3', 'Sprechblase')
def n3(k=1., words=4):
    # what it says stands in the room afterwards. Loud words are walls, small ones are steps
    f = Fig('N3', 1.95, az=14, man=(0, 0, 0), target=(0, 0, .95), frame=2.9); 
    def ev(x):
        c = V(0, 0, 1.36); u = (x-c)/V(.70, .30, .46); r = (np.abs(u[:, 0])**2.6+np.abs(u[:, 2])**2.6+np.abs(u[:, 1])**2.6)**(1/2.6); d = (r-1)*.30; t = np.clip((1.05-x[:, 2])/1.02, 0, 1); cx = .20-.46*t**1.5+.10*np.sin(t*5.5); cy = .06*np.sin(t*4); w = .235*(1-t)**1.15+.030; e = (np.sqrt(((x[:, 0]-cx)/1.)**2+((x[:, 1]-cy)/.62)**2)-w)*.62; e = np.maximum(e, np.maximum(.03-x[:, 2], x[:, 2]-1.25)); ft = np.sqrt((((x-V(-.215, .02, .032))/V(.125, .105, .036))**2).sum(1)); ft = (ft-1)*.036; k = .16; h = np.maximum(k-np.abs(d-e), 0)/k; d = np.minimum(d, e)-h*h*k*.25; k = .03; h = np.maximum(k-np.abs(d-ft), 0)/k; return np.minimum(d, ft)-h*h*k*.25
    b = vol(ev, (-.74, -.34, -.01), (.74, .34, 1.86), .0062); f.add(b, Mat('let f=fbm(q*8.); let e=sst(.50,.30,abs(n.y))*sst(.10,.075,abs(q.y)); M.col=mix(vec3f(.88,.86,.81)*(.95+.08*f),vec3f(.018,.018,.022),e); M.rough=.30; M.coat=.6; M.f0=.04; M.sss=.004; M.ssc=vec3f(1.,.95,.9);', None))
    bk = Mat('M.col=vec3f(.018,.018,.022); M.rough=.34; M.coat=.5;'); f.add(U(0, *[ell((x, .285, 1.36+z), (.072, .055, .072)) for x, z in ((.27, .0), (.0, .022), (-.27, .0))[:max(1, int(round(k*3)))]]), bk)
    if k < 1: f.parts = [(n.at((0, 0, 0), None, .25+.75*k), mt, fr) for n, mt, fr in f.parts]        # three dots: it is thinking
    red = m.paint('#c23b22', .42, wear=.35); w1 = glyphs('HALT', .56, .20, h=.0062, r=.016); X1 = w1.at((.12, .98, 0), rot(z=-9)); words > 2 and f.add(X1, red, (V(.12, .98, 0), rot(z=-9))); w2 = glyphs('ach', .17, .10, h=.0040, r=.010); words > 0 and f.add(w2.at((-.80, .52, 0), rot(z=14)), m.paint('#2f6f86', .45, wear=.4)); w3 = glyphs('so', .13, .09, h=.0040, r=.010); words > 1 and f.add(w3.at((-.80, .53, .172), rot(z=6)), m.paint('#d9a23a', .45, wear=.4)); w4 = glyphs('?', .30, .09, h=.0045, r=.012); words > 3 and f.add(w4.at((.80, .55, 0), rot(z=-22)@rot(y=6)), m.paint('#e6e0d2', .5, wear=.3)); return f

def sausage(a, b, r, k=9.0, bow=(0, 0, 0)):
    """One bubble of a long balloon, tied off at both ends."""
    a, b = V(a), V(b); L = np.linalg.norm(b-a); t = np.linspace(0, 1, 26); c = a+(b-a)*t[:, None]+V(*bow)*(4*t*(1-t))[:, None]; e = np.minimum(t, 1-t)*L; rr = r*np.sqrt(np.clip(1-(1-np.clip(e/(r*.95), 0, 1))**2.2, 0, 1)); return tube(c, np.maximum(rr, .010))
@figure('N4', 'Luftikus')
def n4():
    # nine bubbles of air with knots between them. It twists itself into what is needed and is always a little too light
    f = Fig('N4', 2.15, az=32, man=(0, 0, 0), target=(0, 0, 1.0), frame=2.7); lat = lambda c, d: Mat(f'let nvv=1.-nv; M.col=mix({m.c3(c)},{m.c3(d)},nvv*nvv*.8); M.rough=.10; M.coat=1.; M.f0=.05; M.sss=.012; M.ssc=vec3f(1.,.7,.6); M.tl=.30; M.th=.006;'); co = lat('#e2553d', '#a82a1f'); ye = lat('#eab03a', '#b8741a'); pe = lat('#1f7f8c', '#0f4c58'); hip = V(0, -.12, .98)
    f.add(U(0, sausage(hip, (0, .18, 1.10), .135), sausage(hip, (0, -.36, 1.02), .105), sausage((0, -.36, 1.02), (0, -.56, 1.20), .070, bow=(0, -.03, -.02)), sausage((0, -.56, 1.20), (0, -.50, 1.42), .050, bow=(0, -.05, 0))), co); f.add(U(0, sausage((0, .18, 1.10), (0, .30, 1.44), .088, bow=(0, .06, 0)), sausage((0, .30, 1.44), (0, .22, 1.74), .072, bow=(0, .05, 0))), ye); hd = V(0, .22, 1.74); f.add(U(0, sausage(hd, (0, .50, 1.80), .098), ball(hd+V(0, -.005, .015), .060)), co); nz = V(0, .50, 1.80); f.add(U(.006, sausage(nz, (0, .68, 1.75), .034), cone((0, .68, 1.75), (0, .705, 1.742), .010, .016), torus((0, .712, 1.740), .012, .005, look((0, 1, -.3)))), pe)
    for s, k in ((1, 1), (-1, -1)):
        h = hip+V(s*.035, 0, -.02); kn = V(s*.17, .06+.24*k, .60); fo = V(s*.15, -.02+.26*k, .10+(.16 if k < 0 else 0)); f.add(sausage(h, kn, .072, bow=(s*.04, .02, 0)), ye); f.add(sausage(kn, fo, .058, bow=(s*.02, -.03, 0)), pe); f.add(sausage(fo, fo+V(s*.02, .24, -.035+(.05 if k < 0 else 0)), .050), co)
    sh = V(0, .16, 1.12); el = V(.32, .16, 1.28); ha = V(.46, .22, 1.56); f.add(sausage(sh, el, .056, bow=(0, 0, -.04)), pe); f.add(sausage(el, ha, .048), ye); R = rot(-6, 16, 0); X_ = lambda n: n.at(ha, R); f.add(X_(sausage((0, 0, -.10), (0, 0, .30), .030)), co); a = np.linspace(0, 2*np.pi, 7)       # an umbrella of six loops
    f.add(U(0, *[X_(sausage((.0, .0, .34), (np.sin(q)*.40, np.cos(q)*.40, .22), .042, bow=(0, 0, .10))) for q in a[:-1]]), ye); f.add(U(0, *[X_(sausage((np.sin(q)*.40, np.cos(q)*.40, .22), (np.sin(p)*.40, np.cos(p)*.40, .22), .034, bow=((np.sin(q)+np.sin(p))*.035, (np.cos(q)+np.cos(p))*.035, 0))) for q, p in zip(a[:-1], a[1:])]), pe); f.add(X_(ball((0, 0, .37), .036)), co)
    e2 = V(-.26, .02, 1.16); h2 = V(-.42, .16, 1.38); f.add(sausage(sh, e2, .056, bow=(0, -.02, -.05)), pe); f.add(sausage(e2, h2, .048), ye); f.add(U(0, *[sausage(h2, h2+V(-.06*np.cos(q)-.03, .03*np.sin(q*2), .10+.02*np.sin(q)), .026) for q in (-.9, .3, 1.5)]), co); return f
