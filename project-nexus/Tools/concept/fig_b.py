"""Family B: elements. Every body follows one property of its element, not a human shape in another colour."""
import numpy as np
from make import figure
import folk, coiff, drape, mats as m, sd
from sd import *
from kit import *

@figure('B1', 'Glutkern')
def b1():
    # one side has cooled into basalt columns, the other is still molten and drips
    f = Fig('B1', 2.15, az=26, man=((-1.42, -.55), -12), target=(-.10, .05, 1.06), frame=2.78, bloom=.045); f.dark = .22
    P_ = [((0, -.02, 1.30), (.46, .37, .44)), ((0, .05, .90), (.40, .35, .30)), ((.30, -.02, 1.52), (.26, .26, .22)), ((-.34, -.04, 1.56), (.30, .28, .26))]
    arm_r = tube([(.44, .0, 1.52), (.72, .10, 1.22), (.80, .34, .92), (.76, .52, .74)], [.20, .165, .19, .25], .06, smooth=4); arm_l = tube([(-.50, -.02, 1.52), (-.80, .06, 1.20), (-.78, .22, .84), (-.74, .30, .66)], [.21, .16, .175, .19], .06, smooth=4)
    leg_r = tube([(.20, .02, .84), (.32, .16, .46), (.32, .08, .16)], [.22, .18, .20], .06, smooth=4); leg_l = tube([(-.22, .0, .84), (-.38, -.02, .46), (-.42, -.10, .16)], [.22, .18, .20], .06, smooth=4)
    foot = U(.08, ell((.33, .16, .09), (.19, .27, .13)), ell((-.44, -.02, .09), (.20, .27, .13)))
    head = U(.07, ell((.03, .34, 1.60), (.155, .16, .15)), ell((.03, .44, 1.50), (.13, .10, .09)), ell((.03, .42, 1.67), (.15, .09, .045)))
    fist = U(.05, *[ell((.76+.10*(i-1.5), .66, .66-.02*abs(i-1.5)), (.062, .11, .085)) for i in range(4)], ell((.58, .58, .76), (.07, .12, .07)))
    f.extra = 'fn crust(p:vec3f)->f32{ let c=vor(p*5.6+.7*fbm(p*7.)); return sst(0.,.20,c.y-c.x)*(.45+.55*c.z)+.35*fbm(p*17.)-.75; }'; body = U(.14, *[ell(c, r) for c, r in P_], arm_r, arm_l, leg_r, leg_l, foot, head, fist)
    body = C(.06, body, ell((.06, .40, 1.14), (.15, .16, .21), rot(0, 14)), ell((-.045, .475, 1.605), (.036, .06, .017), rot(0, -16)), ell((.105, .475, 1.605), (.036, .06, .017), rot(0, 16)), ell((.03, .535, 1.475), (.085, .06, .020)))
    body = body.disp('crust(p)', .050)
    heat = 'let hot=clamp(1.15*sst(-.25,.55,p.x-.25*(p.z-1.1))*sst(1.95,.9,p.z)+1.3*sst(.55,.12,length(p-vec3f(.06,.36,1.14)))+1.2*sst(.24,.08,length(p-vec3f(.03,.44,1.56)))+.35*sst(.5,.05,p.z),0.,1.);'
    slag = Mat(heat+'let c=vor(p*5.6+.7*fbm(p*7.)); let f=fbm(q*11.); let g=n3(q*120.); let e=c.y-c.x; let w=mix(.02,.24,hot); let l=sst(w,w*.25,e+.10*(f-.5)); let ash=sst(.55,.9,n.z+.4*(f-.5))*(1.-hot); M.col=mix(vec3f(.022,.019,.018),vec3f(.075,.062,.055),f*g+.2); M.col=mix(M.col,vec3f(.24,.225,.21),ash*.6); M.rough=.78-.3*f; let y=l*sst(.04,.35,hot); M.emi=mix(vec3f(1.,.10,.012),vec3f(1.,.50,.10),sst(.35,.95,y*(.6+.7*fbm(p*9.))))*y*(.7+2.6*y); M.emi+=vec3f(.8,.07,.01)*hot*hot*.07*sst(.3,.8,f);', '.010*fbm(q*24.)+.003*n3(q*90.)', eps=.001)
    f.add(body, slag); core = Mat('let f=fbm(p*8.); let g=fbm(p*23.); let y=clamp(f*1.1+.5*(g-.5),0.,1.); M.col=vec3f(.02); M.rough=.6; M.emi=mix(vec3f(1.,.10,.012),vec3f(1.,.66,.22),sst(.3,.75,y))*(.8+2.6*y);', '.012*fbm(q*14.)'); f.add(U(.06, ell((.06, .28, 1.14), (.17, .10, .22)), ell((.03, .40, 1.57), (.13, .065, .10))), core)
    dr = []; rng = np.random.default_rng(4)
    for x, y, z, L, r in ((.70, .60, .60, .26, .030), (.80, .66, .58, .40, .034), (.88, .62, .60, .17, .024), (.74, .40, .76, .30, .024), (.82, .28, .82, .20, .020), (.62, .62, .66, .13, .02), (.06, .40, .96, .22, .026), (.12, .38, .95, .12, .018)): dr += [tube([(x, y, z+.05), (x+.004, y, z-L*.6), (x, y, z-L)], [r*1.3, r*.36, r*.62], smooth=4)]
    dr += [ball((x, y, z), r) for x, y, z, r in ((.80, .66, .07, .022), (.70, .60, .22, .016), (.06, .40, .60, .015))]; f.add(U(.03, *dr), core)
    pd = U(.05, *[ell((x, y, 0), (r, r*.8, .020)) for x, y, r in ((.80, .68, .16), (.68, .60, .10), (.92, .58, .07), (.08, .42, .08), (.72, .40, .07))]); f.add(I(0, pd, plane((0, 0, 0), (0, 0, -1))), core)
    bas = m.stone('#5a5752', '#24221f', 1.4, spots=.7, wear=.7); it = []; 
    for i in range(60):   # columns stand upright on the cold shoulder and the back like organ pipes
        gx, gy = i % 10, i//10; x = -.80+gx*.108; y = -.36+gy*.094+(.047 if gx % 2 else 0); e = ((x+.40)/.40)**2+((y+.08)/.32)**2
        if e > 1.0 or (x > -.06 and y > -.10): continue
        hgt = (1-e*.75)*.66*rng.uniform(.62, 1.12); it.append((V(x, y, 1.52-.10*e), rot(rng.uniform(-3, 3)+8*(y+.08)*-1, rng.uniform(-3, 3)+16*(x+.40), 0), hgt))
    for lo, hi, H_ in ((0, .28, .22), (.28, .45, .36), (.45, 9, .56)):
        s = [(p, R, 1.0) for p, R, h in it if lo <= h < hi]
        if s: f.add(Inst(hexa(.061, H_+.14), [(p-V(0, 0, .12), R, 1) for p, R, _ in s]), bas)
    f.add(Inst(hexa(.05, .20), [(V(-.80+.05*np.cos(a)*2, .10+.05*np.sin(a)*2, 1.02+.12*np.sin(a*3)), look((np.cos(a)*.9, np.sin(a)*.9, .75)), rng.uniform(.6, 1.0)) for a in np.arange(2.0, 5.2, .55)]), bas); return f

@figure('B2', 'Reifgestalt')
def b2():
    # skates on a path that freezes under the leading foot; rime needles all grow one way, away from the wind of its own speed
    P = folk.Person(dict(gender=.35, age=.55, muscle=.45, weight=.12), height=2.05, look=(0, 6), bones=dict(upperarm=(1.08, .82), lowerarm=(1.12, .8), hand=(1.2, .85), thigh=(1.05, .88), calf=(1.10, .84), neck_01=(1.2, .85), head=(.95, .9)), pose=dict(hips=(0, .06, -.23), turn=(0, 0, 10), spine=(34, 0, 0), chest=(14, 0, 10), neck=(-20, 0, 0), head=(-26, 0, -4),
        arm_r=dict(at=(.44, .66, 1.30), pole=(1, .2, -.6), dir=(-.2, .9, .2), palm=(-.5, 0, -1)), hand_r='open', arm_l=dict(at=(-.34, -.66, 1.42), pole=(-1, 0, 1), dir=(.1, -.9, .1), palm=(.7, .2, .6)), hand_l='open', leg_l=dict(at=(-.06, .26, .115), pole=(-.1, 1, 0), yaw=4), leg_r=dict(at=(.44, -.86, .38), pole=(.5, .6, -.3), yaw=-24, pitch=-52, toe=10)))
    f = Fig('B2', 1.75, az=58, man=(.86, .75, 14), target=(-.03, -.04, .92), frame=2.66); ic = m.ice('#4d93b4', 1.4); W = V(.02, -1, .16)
    body = U(.02, Plain(P.body), Plain(P.head), Plain(P.hand['r']), Plain(P.hand['l'])).disp('crk(p*9.,.3)*.8+.4*fbm(p*20.)-.7', .009); f.add(body, ic); eyes = [P.eyes[q][1] for q in 'rl']; f.add(U(0, *[ell(c+R@V(0, .012, 0), (.018, .010, .007), R) for c, R in eyes]), m.flat('#0c2a3c', .1, coat=1))
    X_, N_ = on_skin(P, 300, 3, lambda x, n: (n@nrm(W) > -.10) & (x[:, 2] > .30)); rng = np.random.default_rng(1); a, b, c = [], [], []
    for x, n in zip(X_, N_): d = nrm(nrm(W)*1.5+n*.55+rng.normal(size=3)*.12); s = rng.random(); k = np.clip((x[2]-.3)/1.3, .3, 1); (a if s < .55 else b if s < .85 else c).append((x-d*.015, look(d, n)@rot(z=rng.uniform(0, 360)), rng.uniform(.7, 1.3)*k))
    f.add(Inst(shard(.020, .15, .009), a), ic); f.add(Inst(shard(.026, .27, .012), b), ic); f.add(Inst(shard(.036, .42, .015), c[:34]), ic)
    cr = [(P.at('head', (.075*np.sin(t), -.035+.05*np.cos(t), .105)), look(nrm(V(np.sin(t)*.5, -1.0, .45+.3*np.cos(t)))), 1+.35*np.cos(t)) for t in np.linspace(-1.9, 1.9, 9)]; f.add(Inst(shard(.030, .30, .013), cr), ic)
    bl = V(P.jp['foot_l'][0], P.jp['foot_l'][1], 0); f.add(U(.006, ext([(-.20, .075), (-.23, .03), (.20, .012), (.29, .05), (.25, .085)], .005, bev=-.003, c=bl+V(0, .05, .0), R=np.stack([V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)], 1)), box(bl+V(0, .05, .085), (.028, .17, .012), .006)), ic)
    pts = [(-.10, 1.05, .11), (-.07, .55, .16), (-.06, .15, .20), (-.02, -.4, .22), (.10, -1.0, .24), (.30, -1.7, .24), (.55, -2.4, .22)]; f.add(I(.004, U(.12, *[ell((x, y, -.006), (w, .42, .030)) for x, y, w in pts]).disp('fbm(p*9.)-.5+.6*crk(p*6.,.2)', .012), plane((0, 0, 0), (0, 0, -1))), m.ice('#6db4cf', .8)); sp = []
    for i in range(46): y = rng.uniform(-1.6, 1.0); x0 = np.interp(y, [-1.7, -1.0, -.4, .15, 1.05], [.30, .10, -.02, -.06, -.10]); s = rng.choice([-1, 1]); sp.append((V(x0+s*rng.uniform(.17, .24), y, -.01), look(nrm(V(s*.7, -.6, rng.uniform(.5, 1.2)))), rng.uniform(.35, .9)))
    f.add(Inst(shard(.022, .16, .009), sp), ic); return f

@figure('B3', 'Blitzläufer')
def b3():
    # no body at all: arcs trace where a runner would be, jumping between two copper posts
    P = folk.Person(dict(gender=.5, age=.5, muscle=.55, weight=.3), height=1.82, pose=dict(hips=(0, .05, .10), turn=(0, 0, -14), spine=(20, 0, 8), chest=(8, 0, 12), neck=(-10, 0, 4), head=(-8, 0, 4), arm_r=dict(at=(.30, -.50, 1.18), pole=(.7, -1, .8), dir=(.1, -.5, -.8), palm=(-1, 0, 0)), arm_l=dict(at=(-.34, .78, 1.52), pole=(-.8, -.2, -.6), dir=(-.1, .95, .2), palm=(.2, 0, -1)), hand_l='splay', leg_r=dict(at=(.14, .62, .62), pole=(.1, 1, .5), yaw=-4, pitch=16), leg_l=dict(at=(-.22, -.88, .44), pole=(-.1, 1, .1), yaw=2, pitch=-58)))
    f = Fig('B3', 1.95, az=66, man=(.86, 1.0, 16), target=(.0, .02, .98), frame=2.75, bloom=.05); f.dark = .80; a = m.glow((.42, .66, 1.), 2.0, '#c0d8ff'); b = m.glow((.36, .40, 1.), 1.1, '#8090ff'); w = m.glow((.88, .93, 1.), 2.8); rng = np.random.default_rng(8); J = P.jp; cu = m.metal('#b8703f', .35, '#2f5a4c')
    def limb(a0, b0, r0, r1, n, sd_, near=None):
        A, B_ = V(*a0), V(*b0); d = nrm(B_-A); Q = look(d, (.3, .8, .2)); o = []
        for i in range(n):
            t = np.linspace(0, 1, 9); an = 2*np.pi*i/n+rng.uniform(-.4, .4)+np.cumsum(rng.normal(0, .33, 9)); r = (r0+(r1-r0)*t+.25*r0*np.sin(np.pi*t))*rng.uniform(.75, 1.05); o.append(A+(B_-A)*t[:, None]+(np.cos(an)*r)[:, None]*Q[:, 0]+(np.sin(an)*r)[:, None]*Q[:, 1]+rng.normal(size=(9, 3))*.006)
        return o
    def lines(P_, r, mat): f.add(segs([(q[i], q[i+1]) for q in P_ for i in range(len(q)-1)], r), mat)
    H_ = P.at('head', (0, .015, .035)); Rh = P.R['head']; loops = []
    for ax in range(5): t = np.linspace(0, 2*np.pi, 13); an = np.radians(ax*36); q = np.stack([np.sin(t)*np.cos(an)*.082, np.sin(t)*np.sin(an)*.105, np.cos(t)*.122], 1)*rng.uniform(.93, 1.06, (13, 1)); q[-1] = q[0]; loops.append(H_+q@Rh.T)
    lines(loops[:2], .0052, w); lines(loops[2:], .0030, a)
    for q in 'rl':
        for b0, b1, r0, r1 in (('upperarm', 'lowerarm', .055, .042), ('lowerarm', 'hand', .042, .028), ('thigh', 'calf', .092, .058), ('calf', 'foot', .058, .036)):
            L = limb(J[f'{b0}_{q}'], J[f'{b1}_{q}'], r0, r1, 6, 1); lines(L[:2], .0055, w); lines(L[2:4], .0040, a); lines(L[4:], .0026, b)
        e = [J[f'{n}_03_{q}'] for n in ('thumb', 'index', 'middle', 'ring', 'pinky')]; lines([arc(J['hand_'+q], x+nrm(x-J['hand_'+q])*.03, 20+i, 5, .05) for i, x in enumerate(e)], .0032, a); lines([arc(J['foot_'+q], J['ball_'+q]+nrm(J['ball_'+q]-J['foot_'+q])*.07, 30+i, 5, .06) for i in range(3)], .0042, w)
    hip, ch = P.at('pelvis', (0, 0, .0)), P.at('spine_03', (0, 0, .16)); Rc = P.R['spine_03']; T = []
    for i in range(12): t = 2*np.pi*i/12; a0 = P.at('pelvis', (.135*np.cos(t), .10*np.sin(t), -.02)); m0 = P.at('spine_02', (.115*np.cos(t), .095*np.sin(t), .0)); c0 = P.at('spine_03', (.165*np.cos(t), .12*np.sin(t), .10)); T.append(np.concatenate([arc(a0, m0, 40+i, 6, .06), arc(m0, c0, 60+i, 6, .06)[1:], arc(c0, P.at('neck_01', (.045*np.cos(t), .045*np.sin(t), .04)), 80+i, 5, .05)[1:]]))
    lines(T[::3], .0055, w); lines(T[1::3], .0040, a); lines(T[2::3], .0028, b); lines([arc(J['upperarm_r'], J['upperarm_l'], 5, 9, .05, Rc@V(0, .05, .04)), arc(J['thigh_r'], J['thigh_l'], 6, 7, .08)], .0050, w)
    for x, y, h in ((-.40, 1.30, 1.62), (-.10, -1.18, 1.05)): f.add(U(.006, cyl((x, y, 0), (x, y, h), .026, r=.004), ball((x, y, h+.02), .045), cyl((x, y, 0), (x, y, .03), .12, r=.006), torus((x, y, h-.10), .034, .009), torus((x, y, h-.16), .034, .009)), cu)
    tip = J['middle_03_l']; lines([arc(tip, (-.40, 1.30, 1.65), 90+i, 9, .09) for i in range(3)], .0050, w); lines([arc(tip, (-.40, 1.27, 1.5), 95+i, 9, .14) for i in range(2)], .0028, b); ft = J['ball_l']; lines([arc(ft, (-.10, -1.18, 1.08), 100+i, 11, .10) for i in range(3)], .0048, w); lines([arc(J['calf_l'], (-.10, -1.18, .95), 110+i, 11, .14) for i in range(2)], .0026, b); lines([arc(J['foot_l'], (-.20+.2*i, -.75+.1*i, .0), 120+i, 8, .13) for i in range(3)], .0026, b); return f

@figure('B4', 'Scholle')
def b4():
    # walks on its fists; the back is a real piece of meadow with an apple tree, the flanks show soil layers
    f = Fig('B4', 3.15, az=46, man=(-1.34, -1.1, 14), target=(-.02, -.02, 1.48), frame=4.15)
    legs = [U(.12, tube([(s*.62, .52, 1.62), (s*.92, .70, 1.10), (s*.84, .92, .56), (s*.80, .98, .28)], [.36, .27, .29, .33], .08, smooth=4), ell((s*.80, 1.04, .20), (.33, .36, .22))) for s in (1, -1)]+[tube([(s*.40, -.62, .92), (s*.56, -.52, .52), (s*.54, -.62, .16)], [.33, .27, .29], .08, smooth=4) for s in (1, -1)]
    torso = U(.24, ell((0, .22, 1.62), (.86, .66, .56), rot(14)), ell((0, -.42, 1.12), (.62, .60, .48)), ell((0, .80, 1.42), (.30, .34, .30)), *legs); head = U(.08, ell((0, 1.16, 1.36), (.25, .27, .24)), ell((0, 1.33, 1.24), (.20, .16, .13)), ell((0, 1.28, 1.48), (.24, .15, .075)))
    b = U(.12, torso, head); b = C(.02, b, ell((.095, 1.43, 1.395), (.044, .06, .034)), ell((-.095, 1.43, 1.395), (.044, .06, .034)), ell((0, 1.50, 1.205), (.15, .08, .016))); b = b.disp('crk(p*3.1,.42)*.9+.4*fbm(p*8.)-.8', .058, .5)
    st = 'let w=p.z+.10*fbm(p*2.6)+.03*fbm(p*11.); let k=fract(w*3.1); let id=floor(w*3.1); var c=vec3f(.17,.095,.048); if(fract(id*.37)<.33){c=vec3f(.30,.185,.095);}else if(fract(id*.37)<.55){c=vec3f(.115,.062,.036);}else if(fract(id*.37)>.8){c=vec3f(.33,.26,.18);} let g=fbm(q*30.); let h=n3(q*110.); c*=.55+.8*g; let pe=vor(q*17.); c=mix(c,vec3f(.30,.28,.25)*(.5+pe.z),sst(.34,.22,pe.x)*step(.62,pe.z)); c*=mix(1.,.45,sst(.05,-.4,gC)); let gr=sst(.40,.62,n.z+.35*(fbm(p*5.)-.5))*sst(1.15,1.6,p.z); M.col=mix(c,vec3f(.075,.115,.025)*(.5+1.1*n3(q*95.)),gr); M.rough=.95; M.sheen=gr*.6;'
    f.add(b, Mat(st, '.020*fbm(q*15.)+.010*sst(.36,.18,vor(q*17.).x)+.004*n3(q*80.)', eps=.0014)); f.add(U(0, *[ball((s*.095, 1.395, 1.395), .034) for s in (1, -1)]), m.flat('#1b120a', .08, coat=1))
    def top(x, y): p = np.array([[x, y, z] for z in np.linspace(2.5, .8, 340)]); d = torso.ev(p); i = np.argmax(d < 0); return p[i, 2] if d[i] < 0 else -9
    rng = np.random.default_rng(3); xy = []
    while len(xy) < 2300: x, y = rng.uniform(-.92, .92), rng.uniform(-.95, .78); z = top(x, y) if (x/.92)**2+((y+.08)/.86)**2 < 1 else -9; xy += [(x, y, z)] if z > 1.30 else []
    Z = {(round(x, 5), round(y, 5)): z for x, y, z in xy}; xy2 = [(x, y) for x, y, z in xy]; H_ = lambda x, y: Z[(round(x, 5), round(y, 5))]-.015; grass_on(f, H_, xy2[:1900], m.grass('#6f8f38', '#2c3f1b'), (.06, .15), h=.0062, r=.0042, lean=(0, -.2, 0)); 
    fl = [(V(x, y, H_(x, y)+.12), None, rng.uniform(.8, 1.3)) for x, y in xy2[1900:2010]]; f.add(Inst(U(.002, ell((0, 0, 0), (.013, .013, .006)), *[ell((np.cos(a)*.016, np.sin(a)*.016, .002), (.011, .011, .004)) for a in np.arange(5)*1.2566]), fl[:60]), m.flat('#f2ead2', .7)); f.add(Inst(ell((0, 0, 0), (.020, .020, .012)), fl[60:]), m.flat('#d9b02f', .7))
    z0 = top(-.22, -.20); tr = [(-.22, -.20, z0-.1), (-.20, -.20, z0+.20), (-.27, -.24, z0+.42), (-.22, -.30, z0+.62)]; br = [tube(tr, [.075, .055, .045, .030], .02, smooth=5)]+[tube([V(*a), V(*a)+V(*d)*.5+V(0, 0, .03), V(*a)+V(*d)], [.026, .018, .008], smooth=4) for a, d in (((-.27, -.24, z0+.42), (-.32, .08, .20)), ((-.24, -.27, z0+.52), (.32, .06, .20)), ((-.22, -.30, z0+.62), (.05, -.28, .20)), ((-.22, -.30, z0+.62), (-.12, .16, .28)), ((-.21, -.21, z0+.30), (.24, .20, .16)))]; f.add(U(.02, *br), m.bark('#6b5a48', moss='#6f8437'))
    lf = ext([(0, 0), (.020, .020), (.022, .045), (0, .075), (-.022, .045), (-.020, .020)], .0016, r=.0008); it = []
    for c, r in ((V(-.60, -.16, z0+.66), .20), (V(.10, -.20, z0+.74), .22), (V(-.17, -.58, z0+.84), .20), (V(-.33, -.12, z0+.94), .22), (V(.03, .0, z0+.48), .15), (V(-.22, -.30, z0+.80), .22)):
        for _ in range(62): d = nrm(rng.normal(size=3)); it.append((c+d*r*rng.uniform(.55, 1.), look(nrm(d+rng.normal(size=3)*.6), (0, 0, -1)), rng.uniform(.9, 1.5)))
    for k in range(0, len(it), 62): f.add(Inst(lf, it[k:k+62]), m.leaf('#5d7f34', '#8a9a3c', .3))
    f.add(balls([it[i][0]+V(0, 0, -.03) for i in range(5, 370, 33)], [.030]*12), m.flat('#b3311f', .3, coat=.5)); rt = [np.array([p, p+V(rng.normal()*.03, rng.normal()*.03, -.10), p+V(rng.normal()*.06, rng.normal()*.06, -.22), p+V(rng.normal()*.08, rng.normal()*.08, -.34)]) for p in [V(s*rng.uniform(.62, .84), rng.uniform(-.3, .45), rng.uniform(1.15, 1.4)) for s in (1, -1) for _ in range(9)]]
    for q in rt: f.add(tube(q, [.012, .009, .006, .003], smooth=4), m.wood('#7a6248'))
    for i, (x, y) in enumerate(((.52, .30), (.60, .02), (.60, -.28))): z = top(x, y); f.add(box((x, y, z+.12), (.022, .022, .19), .005, rot(3*i-4, 6-5*i)), m.wood('#8b7a66', '#4d4034')) if z > 0 else None
    return f

@figure('B5', 'Flutgestalt')
def b5():
    # a wave that stands up; leaves and a fish drift inside, nothing solid
    P = folk.Person(dict(gender=0, age=.5, muscle=.45, weight=.42), height=1.95, look=(0, 0), pose=dict(hips=(0, .10, .10), turn=(0, 0, 18), spine=(-4, 0, 6), chest=(-10, 0, 8), neck=(4, 0, 4), head=(6, 0, 6), arm_r=dict(at=(.52, .44, 1.76), pole=(1, -.4, -.6), dir=(.3, .6, .6), palm=(.1, .5, -.8)), hand_r='open', arm_l=dict(at=(-.62, -.30, 1.30), pole=(-.6, -1, .3), dir=(-.7, -.4, .1), palm=(.2, .2, -.9)), hand_l='open', leg_r=dict(at=(.14, .10, .24)), leg_l=dict(at=(-.12, -.06, .24))))
    f = Fig('B5', 2.08, az=32, man=(-.98, 1.0, 14), target=(-.06, -.05, 1.0), frame=2.78); up = I(.10, Plain(P.body), plane((0, 0, 1.02), (0, 0, -1))); hd, hr, hl = Plain(P.head), Plain(P.hand['r']), Plain(P.hand['l'])
    wave = Loft([(-.05, -.15, -.05, .92, .70, .03, .0), (.12, -.14, -.05, .80, .60, .045, .1), (.34, -.10, -.03, .56, .46, .050, .35), (.62, -.05, .02, .35, .32, .040, .7), (.90, -.01, .07, .235, .20, .022, 1.0), (1.12, .0, .09, .17, .13, .006, 1.2)], folds=7, seed=1.3)
    crest = [tube([(.45, -.30, .10), (.75, -.10, .42), (.86, .20, .66), (.74, .46, .72), (.56, .50, .62)], [.16, .13, .085, .05, .018], .03, smooth=5), tube([(-.55, .10, .08), (-.90, .10, .30), (-1.08, -.05, .46), (-1.16, -.24, .44)], [.17, .11, .06, .018], .03, smooth=5), tube([(.1, .40, .05), (.12, .66, .22), (.02, .84, .26), (-.10, .90, .18)], [.17, .10, .055, .018], .03, smooth=5)]
    hair = tube([P.at('head', (0, -.06, .06)), P.at('head', (-.02, -.20, .02)), P.at('head', (-.10, -.36, -.16)), P.at('head', (-.12, -.44, -.38)), P.at('head', (-.04, -.40, -.62))], [.085, .080, .065, .045, .012], .02, smooth=5); veil = tube([P.jp['lowerarm_l'], P.jp['lowerarm_l']+V(-.08, -.05, -.22), P.jp['lowerarm_l']+V(-.05, .02, -.46), V(-.36, -.02, .62)], [.055, .05, .06, .09], .03, smooth=5)
    ripple = '.5*sin(p.z*26.+5.*fbm(p*4.)+p.x*7.)+.5*fbm(p*11.)-.25'; f.add(I(.0, U(.07, up, hd, hr, hl, wave, *crest, hair, veil), plane((0, 0, 0), (0, 0, -1))).disp(ripple, .007), m.water((.80, .19, .12), amp=.0010))
    rng = np.random.default_rng(6); lf = [ext([(0, -.045), (.020, -.02), (.024, .01), (0, .05), (-.024, .01), (-.020, -.02)], .0010, r=.0006)]; it = []
    for x, y, z in ((.05, .0, .30), (-.20, .05, .22), (.24, -.05, .44), (-.10, .14, .55), (.04, .10, .78), (-.30, -.15, .12), (.42, .05, .16), (.0, .10, 1.06), (.03, .08, 1.28), (-.06, .06, 1.40), (.12, .28, .30), (-.02, -.1, .62), (-.44, .10, .20)): it.append((V(x, y, z), rot(*rng.uniform(0, 360, 3)), rng.uniform(1.0, 1.7)))
    f.add(Inst(lf[0], it[:7]), m.flat('#c0561d', .5)); f.add(Inst(lf[0], it[7:]), m.flat('#d49a2a', .5)); fs = U(.012, ell((0, 0, 0), (.020, .075, .032)), ext([(0, -.06), (.035, -.115), (.012, -.10), (-.035, -.118)], .003, R=np.stack([V(0, 0, 1), V(0, 1, 0), V(1, 0, 0)], 1))); f.add(fs.at((.13, .12, .50), rot(10, 0, -60)), m.metal('#c8713c', .25, wear=.2))
    f.add(balls([V(*q) for q in ((.62, .60, 1.94), (.70, .66, 1.84), (.55, .72, 2.02), (-.88, -.52, 1.36), (-.96, -.50, 1.24), (.50, .66, .52), (.44, .74, .40), (-1.24, -.34, .32), (-1.30, -.42, .20), (.70, .72, .72), (-.14, 1.0, .10), (.30, .95, .12))], [.026, .017, .013, .022, .014, .024, .015, .022, .014, .012, .018, .014]), m.water()); return f

@figure('B6', 'Segelwind')
def b6():
    # nobody is inside: hood, sleeves and skirt are held open by moving air alone
    P = folk.Person(dict(gender=.3, age=.5, muscle=.4, weight=.25), height=1.85, pose=dict(hips=(0, 0, .16), turn=(0, 0, 12), spine=(-8, 8, 10), chest=(-10, 6, 14), neck=(0, 8, 4), head=(-6, 8, 6), arm_r=dict(at=(.62, .14, 1.98), pole=(1, -.4, -.4), dir=(.4, .1, .9), palm=(-.5, .7, 0)), arm_l=dict(at=(-.66, .24, 1.30), pole=(-.6, -.6, -1), dir=(-.9, .3, .1), palm=(0, .2, -1)), leg_r=dict(at=(.12, -.10, .30), pitch=-50), leg_l=dict(at=(-.10, .10, .26), pitch=-50)))
    f = Fig('B6', 2.25, az=-18, man=(-.92, .95, 6), target=(-.22, 0, 1.12), frame=2.86); c1 = m.cloth('#eee6d6', '#d9cdb6', tl=.42, weave=700, sheen=.25, th=.010, pattern='let w=abs(fract(q.z*9.+.5*sin(q.x*9.+q.y*7.))-.5); M.col=mix(M.col,vec3f(.33,.52,.56),sst(.05,.03,w)*.55);'); c2 = m.cloth('#d98a3d', tl=.40, weave=700, th=.010); c3_ = m.cloth('#7fb0b5', tl=.42, weave=700, th=.010); W = V(-2.4, -1.4, 1.0)
    G = drape.cape(waist_ring(P, 1.00, .012, 64), .98, 3.6, n=44, m=96, closed=True, key='b6s', spread=.55, gather=1.5, wind=(-3.0, -1.6, 2.6), gust=1.6, steps=150, collide=[P.body], bake=False); f.add(drape.sheet(G, .0030, .0052, True), c1)
    f.add(P.wear(.012, r_torso(P, .97, 1.44), folds(60, 12), th=.0022, soft=.95), c1); f.add(shoulder_cape(P, .58, 2.4, key='b6', wide=1.02, back=0, n=30, m_=64, wind=(-2.6, -2.2, 2.0), gust=1.4, gather=1.5), c2)
    for q, t, L, c in (('r', .10, .92, c3_), ('l', .10, .86, c2)): f.add(wide_sleeve(P, q, t, L*1.5, .42, 1.05, n=34, m_=52, key='b6', wind=(-2.4, -1.6, .8), gust=1.4), c)
    # head cloth: a shell of air under a hood
    c, H_ = P.frame('head', (0, -.004, .025)); hood_ = C(.02, U(.05, ell((0, -.01, .0), (.112, .130, .150)), ell((0, -.075, -.09), (.115, .105, .13)), tube([(0, -.10, .08), (-.05, -.24, .10), (-.14, -.36, .04), (-.20, -.46, -.06)], [.075, .055, .035, .010], .03, smooth=4)).shell(.0028), ell((0, .125, -.02), (.076, .085, .105)), plane((0, 0, -.17), (0, 0, 1))).disp('sin(atan2(p.x,p.y+.02)*9.+p.z*16.+3.*fbm(p*9.))*sst(.05,-.12,p.y)', .005); f.add(hood_.at(c, H_), c3_, (c, H_))
    for k, (a, d, L, col) in enumerate(((P.at('pelvis', (-.12, -.10, .06)), (-1., -.5, .10), 1.0, c2), (P.at('pelvis', (-.10, .10, .08)), (-.9, .3, -.14), .85, c3_))): t = np.linspace(0, 1, 26)[:, None]; s = V(*a)+nrm(d)*L*t+V(0, 0, 1)*(np.sin(t*9+k*2)*.055*t)+V(.2, -1, 0)*(np.sin(t*7+k)*.06*t); f.add(drape.sheet(np.stack([s+V(.01*np.sin(j), .02*j, .032*j)*(1+t*.9) for j in (-1.5, -.5, .5, 1.5)], 1), .0026, .0045, k=3), col)
    rng = np.random.default_rng(2); lf = ext([(0, -.03), (.012, -.01), (.014, .008), (0, .034), (-.014, .008), (-.012, -.01)], .0010, r=.0006); f.add(Inst(lf, [(V(-.2+np.cos(a)*r, np.sin(a)*r*.8, .10+.055*i), rot(*rng.uniform(0, 360, 3)), rng.uniform(.9, 1.5)) for i, (a, r) in enumerate(zip(np.arange(16)*.9, np.linspace(.75, .35, 16)))]), m.flat('#8a6a35', .7)); return f

@figure('B7', 'Dornmutter')
def b7():
    # a knot of briars on walking roots; the face is made of blossoms, the arms are single long runners
    f = Fig('B7', 2.75, az=20, man=(-1.30, 1.0, 10), target=(-.16, .05, 1.36), frame=3.75); rng = np.random.default_rng(11); T = []; Rr = []; th = []
    def vine(p, r0, r1, thorns=1.0):
        q = spline(np.array(p, float), 6); n = 44; i = np.linspace(0, len(q)-1, n); q = np.stack([np.interp(i, np.arange(len(q)), q[:, c]) for c in range(3)], 1); r = np.linspace(r0, r1, n); T.append(q); Rr.append(r); L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
        for _ in range(int(L*13*thorns)): j = rng.integers(3, n-3); d = nrm(q[j+1]-q[j-1]); o = nrm(np.cross(d, rng.normal(size=3))); th.append((q[j]+o*r[j]*.7, look(nrm(o-d*.45)), .55+r[j]*16))
    for i in range(13):   # trunk: runners twisting around each other
        a0 = 2*np.pi*i/13; tw = 2.1*(1 if i % 3 else -1); p = []
        for z, r in ((.55, .30), (.95, .24), (1.35, .27), (1.75, .24), (2.05, .17), (2.38, .10+.06*(i % 3))): a = a0+tw*(z-.55)/1.8*1.6; p.append((np.sin(a)*r*(1+.08*np.sin(i*2.)), np.cos(a)*r*.85, z+.05*np.sin(i*1.7)))
        vine(p, rng.uniform(.040, .062), .016)
    for i in range(11):   # roots, some lifted for the next step
        a = 2*np.pi*i/11+.2; R_ = rng.uniform(.85, 1.25); up = .22 if i in (1, 4, 8) else 0; e = V(np.sin(a+.25)*R_, np.cos(a+.25)*R_*.85, .03+up); vine([(np.sin(a-.3)*.20, np.cos(a-.3)*.17, 1.0), (np.sin(a)*.32, np.cos(a)*.27, .72), (np.sin(a)*.52, np.cos(a)*.44, .52), (np.sin(a+.12)*R_*.8, np.cos(a+.12)*R_*.68, .20+up*1.2), e, e+V(np.sin(a+.8)*.16, np.cos(a+.8)*.14, .01 if not up else -.08)], .062, .010, .6)
    for s, P_ in ((1, [(.16, 0, 1.85), (.48, .06, 1.98), (.86, .22, 1.70), (1.02, .46, 1.22), (.90, .70, .92), (.70, .74, .98), (.72, .62, 1.12)]), (1, [(.18, .02, 1.78), (.50, .02, 1.80), (.80, .26, 1.56), (.92, .52, 1.16), (.98, .74, .86), (.86, .86, .70)]), (-1, [(-.16, 0, 1.85), (-.50, .02, 2.10), (-.88, .06, 2.32), (-1.16, .16, 2.18), (-1.22, .30, 1.92), (-1.08, .36, 1.80), (-1.00, .28, 1.92)]), (-1, [(-.18, 0, 1.80), (-.52, .04, 1.96), (-.92, .10, 2.10), (-1.24, .24, 2.36), (-1.40, .30, 2.62)])): vine(P_, .046, .007, 1.2)
    vb = drape.strands(np.array(T), np.array(Rr), h=.0085, k=4, pad=.012); f.add(vb.disp('.6*fbm(p*vec3f(40.,40.,22.))+.4*sin(p.z*60.+9.*fbm(p*9.))-.3', .006), m.bark('#5a4a34', '#1d150d', moss='#565c35')); tn = cone((0, 0, 0), (0, .006, .055), .0095, .0008)
    for k in range(0, len(th), 90): f.add(Inst(tn, th[k:k+90]), m.horn('#7a2a1e', '#d8b48a'))
    pet = lambda w, L, c=.4: C(.0, ell((0, L*.5, 0), (w, L*.56, .020)).shell(.0018), plane((0, 0, .004), (0, 0, 1))); fc = V(.0, .30, 1.96); FR = rot(-6, 0, 6); pk = m.leaf('#d9a3a8', '#f0d9d2', .4); wh = m.leaf('#efe4d4', '#e8cfc4', .4); rd = m.leaf('#7d1328', '#a8203a', .3)
    ring_ = lambda n, r, s, tilt, c, ph=0: [(c+FR@V(np.sin(a)*r, .0, np.cos(a)*r*1.18), FR@rot(y=np.degrees(a))@rot(90-tilt), s) for a in np.arange(n)*2*np.pi/n+ph]
    f.add(Inst(pet(.060, .15), ring_(15, .125, 1.65, 22, fc)), pk); f.add(Inst(pet(.055, .13), ring_(13, .098, 1.35, 44, fc+FR@V(0, .035, 0), .2)), wh); f.add(ell(fc+FR@V(0, .02, 0), (.128, .055, .155), FR).disp('fbm(p*22.)-.5', .012), wh)
    def rose(c, k, mat, tilt=(0, 0)): R0 = FR@rot(*tilt); f.add(Inst(pet(.030, .055), [(c+R0@(V(np.sin(a)*r, d, np.cos(a)*r)*k), R0@rot(y=np.degrees(a))@rot(90-t), k*s) for n_, r, d, t, s, ph in ((5, .020, 0., 22, 1.1, 0), (5, .013, .010, 48, .9, .6), (4, .006, .018, 74, .7, .2)) for a in np.arange(n_)*2*np.pi/n_+ph]), mat)
    for s in (1, -1): rose(fc+FR@V(s*.056, .066, .034), .92, rd, (0, 0, s*-8))
    f.add(Inst(pet(.030, .06), [(fc+FR@V(s*.014, .068, -.074), FR@rot(y=s*100)@rot(66), 1.05) for s in (1, -1)]+[(fc+FR@V(0, .070, -.076), FR@rot(y=180)@rot(70), .85)]), rd); f.add(Inst(pet(.02, .05), [(fc+FR@V(0, .064, .010), FR@rot(y=180)@rot(52), 1.05)]), wh)
    lf = C(0, ell((0, .045, 0), (.026, .050, .012)).shell(.0012), plane((0, 0, .002), (0, 0, 1))); it = []
    for q, r in zip(T, Rr):
        for _ in range(5): j = rng.integers(4, 40); o = nrm(rng.normal(size=3)+V(0, 0, .5)); it.append((q[j]+o*r[j], look(rng.normal(size=3), o), rng.uniform(.9, 1.7)))
    for k in range(0, len(it), 70): f.add(Inst(lf, it[k:k+70]), m.leaf('#46602c', '#7b8b3a', .25))
    for c, k, mt in ((T[24][30]+V(0, 0, .04), 1.0, pk), (T[27][43], 1.1, rd), (T[26][20]+V(0, .03, .05), .9, pk), (T[3][30]+V(.02, .06, 0), .9, rd), (T[9][14]+V(0, .08, 0), 1.0, pk), (T[6][8]+V(0, .07, 0), .8, rd)): rose(c, k, mt)
    return f

@figure('B8', 'Prisma')
def b8():
    # seven upright panes that stand like a cloaked figure; white light goes in, colours lie on the floor
    f = Fig('B8', 2.10, az=26, man=(-.90, 1.1, 10), target=(-.04, .16, 1.0), frame=2.66); g = None; gl = m.glass((3.2, 1.4, 1.0)); T_ = [(1., 9., 14.), (1., 4.5, 14.), (13., 1.5, 7.), (.8, 1.6, 13.), (12., 5., .8), (6., 10., 1.), (2., 13., 5.)]; ed = m.metal('#c9b27a', .25, wear=.3)
    def pane_(x, y, turn, w, h, z0=.10, slope=.10, t=.013): return ext([(-w, z0+.04), (-w+.05, z0), (w-.03, z0+.02), (w, z0+.10), (w, h-slope), (w-.07, h), (-w, h-slope*.45)], t, bev=-.007, r=.0015, c=(x, y, 0), R=rot(z=turn)@np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1))
    ps = [(0, -.16, 0, .20, 1.62, .06, .06), (.20, -.02, 52, .17, 1.52, .04, .22), (-.20, -.02, -52, .17, 1.52, .04, .22), (.36, .10, 72, .15, 1.18, .02, .26), (-.36, .10, -72, .15, 1.18, .02, .26), (.10, .16, 24, .10, 1.30, .16, .10), (-.10, .16, -24, .10, 1.24, .16, .10)]
    for i, (x, y, t, w, h, z, s) in enumerate(ps): f.add(pane_(x, y, t, w, h, z, s, t=.016), m.glass(T_[i], rough=.03))
    tri = ext([(0, .15), (.115, -.075), (-.115, -.075)], .105, bev=-.008, r=.002); f.add(tri.at((0, .02, 1.86), rot(90, 0, 0)@rot(0, 0, 0)), gl); f.add(torus((0, 0, 0), .185, .006).at((0, .02, 1.84), rot(90)), ed); f.add(U(.002, box((0, -.02, 1.60), (.20, .010, .008), .002), *[box((s*.27, .04, 1.36), (.010, .16, .008), .002, rot(z=-s*52)) for s in (1, -1)]), ed)
    for s, at, tl in ((1, (.62, .34, 1.12), 12), (-1, (-.60, .42, 1.30), -14)):
        c = V(*at); R = rot(-12, tl, s*-20); f.add(U(0, *[ext([(-.016, 0), (.016, 0), (.014, L), (0, L+.022), (-.014, L)], .007, bev=-.004, r=.001, c=c+R@V(x, 0, .05), R=R@np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)@rot(z=-a)) for x, L, a in ((-.052, .085, -10), (-.018, .11, -3), (.018, .105, 4), (.052, .080, 11))], ext([(-.065, -.07), (.045, -.08), (.07, .035), (-.07, .035)], .009, bev=-.005, r=.001, c=c, R=R@np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1))), gl)
    hx = lambda s: tuple(m.lin(s)); f.add(cone((-1.9, .55, 2.35), (0, .10, 1.88), .0045, .0045), m.glow((1, .98, .92), 3.)); f.kw['bloom'] = .05
    for i, c in enumerate(('#e0402c', '#f08a24', '#f2d23a', '#48b050', '#2f8fd8', '#3a4fc0', '#8040b0')): a = np.radians(-22+i*8.); d = V(np.sin(a+.55), np.cos(a+.55), 0); o = V(.02, .12, 1.84); e = o+d*(1.05+.02*i); e[2] = .0015; n = V(-d[1], d[0], 0); f.add(ext([(-.030, 0), (.030, 0), (.062, .62), (-.062, .62)], .0012, r=.0004, c=e*V(.62, .62, 1)+V(0, 0, .0005), R=np.stack([n, d, V(0, 0, 1)], 1)), m.glow(hx(c), .55)) 
    return f

@figure('B9', 'Tintenschatten')
def b9(rise=1.):
    # lies flat as a shadow and stands up like a wave for the blow; as thin as paper, holes instead of eyes
    f = Fig('B9', 2.05, az=20, man=(-1.02, 1.0, 10), target=(-.02, .05, 1.02), frame=2.72); from PIL import Image, ImageDraw, ImageFilter
    W, H = 420, 900; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); X = lambda x: W/2+x*260; Y = lambda y: H-y*265     # x, y in metres along the sheet: y 0 far on the floor, 1.35 where it rises
    def blob(p, w): [d.ellipse((X(x)-r*260, Y(y)-r*260, X(x)+r*260, Y(y)+r*260), fill=255) for (x0, y0), (x1, y1), r0, r1 in zip(p[:-1], p[1:], w[:-1], w[1:]) for t in np.linspace(0, 1, 46) for x, y, r in [(x0+(x1-x0)*t, y0+(y1-y0)*t, r0+(r1-r0)*t)]]
    blob([(.10, .0), (.14, .45), (.08, 1.0), (.0, 1.6)], [.035, .08, .12, .17]); blob([(-.32, .10), (-.22, .5), (-.12, 1.0), (.0, 1.6)], [.02, .07, .11, .17]); blob([(.0, 1.5), (.01, 2.0), (.0, 2.36)], [.17, .13, .20]); blob([(-.20, 2.42), (.20, 2.42)], [.085, .085]); blob([(.0, 2.45), (.02, 2.62)], [.07, .055]); blob([(.02, 2.74), (.03, 2.82)], [.105, .10]); blob([(-.23, 2.875), (.02, 2.905), (.30, 2.94)], [.012, .034, .010]); blob([(.03, 2.92), (.07, 3.10)], [.098, .062]); blob([(.07, 3.10), (.17, 3.14)], [.06, .022])
    blob([(.22, 2.42), (.44, 2.36), (.50, 2.72), (.44, 3.02)], [.075, .062, .055, .06]); blob([(-.22, 2.42), (-.42, 2.10), (-.56, 1.78)], [.075, .055, .045])
    for a, L in ((-34, .20), (-14, .27), (4, .28), (22, .24), (52, .15)): t = np.radians(a); blob([(.44, 3.03), (.44+np.sin(t)*L*.6, 3.03+np.cos(t)*L*.6), (.44+np.sin(t+.25)*L, 3.03+np.cos(t+.25)*L)], [.036, .018, .003])
    for a, L in ((150, .17), (172, .23), (192, .23), (212, .19), (246, .12)): t = np.radians(a); blob([(-.56, 1.78), (-.56+np.sin(t)*L*.6, 1.78+np.cos(t)*L*.6), (-.56+np.sin(t-.2)*L, 1.78+np.cos(t-.2)*L)], [.034, .016, .003])
    for x in (-.018, .072): d.ellipse((X(x)-7, Y(2.80)-4, X(x)+7, Y(2.80)+4), fill=0)
    from scipy.ndimage import distance_transform_edt as edt, map_coordinates as mc
    A = np.array(im) > 127; D = (edt(A)-edt(~A))/260.; n, k = 620, 300; ys = np.linspace(.0, 3.36, n); xs = np.linspace(-.78, .74, k); yy, xx = np.meshgrid(ys, xs, indexing='ij'); s = mc(D, [H-yy*265, W/2+xx*260], order=1, mode='nearest', cval=-1); s[(yy > 3.33)] = -.05
    ph = np.clip((ys-1.25)/.42, 0, 1); an = np.pi/2*(ph*ph*(3-2*ph)); an = np.where(ys > 2.3, an+np.clip((ys-2.3)/1.0, 0, 1)**1.4*.75, an); an = np.where((ys > 1.7) & (ys < 2.6), an-.14*np.sin((ys-1.7)/.9*np.pi), an); an = an*rise; dy, dz = np.cos(an), np.sin(an); st = np.gradient(ys); py = np.cumsum(dy*st)-1.62; pz = np.cumsum(dz*st)+.006; G = np.stack([xx+.05*np.sin(yy*2.2), py[:, None]+.05*np.sin(xx*3.+yy)*ph[:, None], pz[:, None]+np.zeros_like(xx)], -1)
    ink_ = Mat('let f=fbm(p*9.); let g=fbm(p*vec3f(30.,30.,7.)); M.col=vec3f(.006,.006,.011)+vec3f(.02,.014,.05)*sst(.55,.8,f)*sst(.02,.0,abs(a.x*0.)); M.rough=mix(.10,.55,sst(.35,.65,g)); M.f0=.05; M.coat=.35;', '.0022*fbm(p*vec3f(22.,22.,6.))'); th = np.clip(s/.0065, -3, 1); [f.add(drape.sheet(G[i:i+106], .0065, .0040, k=1, hem=0, thick=th[i:i+106], tex=False), ink_) for i in range(0, n-10, 103) if (th[i:i+106] > 0).any()]
    rng = np.random.default_rng(5); f.add(I(.01, U(.05, *[ell((x, y, .0), (r, r*q, .010)) for x, y, r, q in ((.05, -.20, .36, .55), (-.30, -.05, .18, .6), (.36, -.10, .16, .7), (.10, .10, .20, .5), (-.50, .06, .06, 1), (.56, .04, .05, 1), (.30, .20, .05, .9), (-.18, .22, .045, 1))]), plane((0, 0, 0), (0, 0, -1))), ink_); dr = []
    for x, z, L in ((-.60, 1.02, .16), (-.50, .95, .10), (.50, 1.30, .22), (.20, 1.12, .15), (-.16, 1.0, .20), (.47, 1.60, .10)): j = np.argmin(abs(pz-z)); y = py[j]; dr += [cone((x, y, z), (x, y, z-L), .010, .0025), ball((x, y, z-L-.006), .0085)]
    f.add(U(.01, *dr, *[ball((rng.uniform(-.7, .7), rng.uniform(-.1, .5), rng.uniform(.05, .6)), rng.uniform(.005, .013)) for _ in range(14)]), ink_); return f
