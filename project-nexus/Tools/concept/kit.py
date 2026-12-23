"""Outfitting kit: clothes, armour, weapons and props in the shape language. Every function adds parts to a figure f and returns the main node."""
import numpy as np
from sd import *
import sd, mats as m, folk, drape, coiff

# ---------------------------------------------------------------- regions of the rest pose
def r_box(P, z0, z1, x=.30):
    """Trunk and legs between two heights (metres of the rest pose)."""
    return box((0, 0, (z0+z1)/2), (x*P.height/1.75, .5, (z1-z0)/2))
def r_torso(P, z0, z1): k = P.height/1.75; return box((0, 0, (z0+z1)/2), (P.J['upperarm_r'][0]+.012*k, .5, (z1-z0)/2))
def r_arm(P, q, t0=0.0, t1=2.0, r=.10):
    """Arm by joint fractions: 0 shoulder, 1 elbow, 2 wrist."""
    k = P.height/1.75; J = [P.J[b+'_'+q] for b in ('upperarm', 'lowerarm', 'hand')]; n = []
    for i in (0, 1):
        a, b = max(t0-i, 0), min(t1-i, 1)
        if b > a: d = J[i+1]-J[i]; e = nrm(d)*.03*k; A, B = J[i]+d*a, J[i]+d*b; n.append(cyl(A-(e if t0 < i else 0), B+(e if t1 > i+1 else 0), r*k*(1.0 if i == 0 else .8), r=.0005)); t0 or i or n.append(ball(J[0], r*k*1.15))   # shoulder cap
    return U(0, *n)
def r_leg(P, q, z0, z1): k = P.height/1.75; s = 1 if q == 'r' else -1; return box((s*.16*k, 0, (z0+z1)/2), (.155*k, .5, (z1-z0)/2))
def z_(P, s): return P.height/1.75*s

FOLD = '(.0045*sin(r.z*{a}+3.*fbm(r*9.)+r.x*14.)*fbm(r*11.+2.)+.004*(fbm(r*{b})-.5))'
def folds(a=70, b=16): return FOLD.format(a=F(a), b=F(b))

# ---------------------------------------------------------------- clothes
def shirt(f, P, mat, z0=.92, z1=1.47, t=2.0, off=.010, th=0, fold=None, t0=0, soft=.85):
    k = P.height/1.75; n = [r_torso(P, z0*k, z1*k)]+[r_arm(P, q, t0, t, .11) for q in 'rl'] if t else [r_torso(P, z0*k, z1*k)]; return f.add(P.wear(off*k, U(0, *n), fold or folds(80, 15), soft=soft), mat)
def trousers(f, P, mat, z0=.06, z1=1.0, off=.014, loose=0.0, fold=None, soft=.7):
    """loose widens the legs towards the hem."""
    k = P.height/1.75; e = fold or folds(60, 14)
    if loose: e = f'({e}+{F(loose)}*sst({F(.80*k)},{F(.25*k)},r.z)*(1.+.35*sin(atan2(r.y-.03,abs(r.x)-{F(.16*k)})*5.+r.z*9.)))'
    e = f'min({e},{F(max(.004, .045-off*k))})'      # the body volume ends 5.5 cm outside the skin: wider legs would be cut open there
    return f.add(P.wear(off*k, r_box(P, z0*k, z1*k), e, soft=soft), mat)
def boots(f, P, mat, h=.32, off=.012, sole=None, cuff=0.0, toe=1.0, heel=.012, flare=.0, shoe=False, qs='rl'):
    """Boot with real sole; h: height of the shaft."""
    k = P.height/1.75; sole = sole or m.leather('#2a1d14')
    for q in qs:
        R = P.R['foot_'+q]; a, b = P.jp['foot_'+q], P.jp['ball_'+q]; B = P.R['ball_'+q]; g = lambda x, y, z: a+R@(V(x, y, z)*k); hz = -(P.J['foot_'+q][2])/k
        up = [cone(g(0, -.012, -.005), g(0, -.018, hz+.045), .046*k, .043*k), cone(g(0, -.02, hz+.040), g(0, .10, hz+.040), .041*k, .043*k), ell(b+B@V(0, .022*k, .024*k), (.049*k, .066*k*toe, .034*k), B)]
        shaft = P.wear(off*k, r_leg(P, q, .055*k, h*k), (folds(95, 20) if not flare else f'({folds(95,20)}+{F(flare)}*sst({F(h*.55*k)},{F(h*k)},r.z))')); n = U(.035*k, *up, shaft) if not shoe else U(.03*k, *up); lo = min(g(0, 0, hz)[2], b[2]-.02)
        f.add(C(0, n, box(a+R@V(0, .06*k, hz*k-.10+.008*k), (.2, .4, .10), 0, R)), mat)
        so = U(.02*k, cone(g(0, -.030, hz+.004), g(0, .05, hz+.004), .038*k, .038*k), ell(b+B@V(0, .015*k, .004*k), (.050*k, .078*k*toe, .02*k), B)); f.add(I(.003, so.grow(.004*k), box(a+R@V(0, .06*k, (hz+.007)*k), (.2, .4, .011*k), 0, R)), sole)
        if heel: f.add(I(.002, cyl(g(0, -.030, hz-.012), g(0, -.030, hz+.010), .040*k), box(g(0, -.045, hz), (.05*k, .038*k, .05*k), 0, R)), sole)
        if cuff: f.add(P.wear((off+.007)*k, r_leg(P, q, (h-cuff)*k, (h+.012)*k), f'(.004*sin(r.z*260.)*0.+{F(flare)})', th=.006), mat)
def glove(f, P, q, mat, off=.0028, cuff=.45, cuff_off=.010, flare=.0):
    k = P.height/1.75; f.add(Plain(P.hand[q]).grow(off*k), mat)
    if cuff: f.add(P.wear(cuff_off*k, r_arm(P, q, 2-cuff, 2.06), f'({folds(120,24)}+{F(flare)}*sst({F(1.)},{F(0.)},(r.z-{F(P.J["hand_"+q][2])})/.0001)*0.)'), mat)
def sleeve(f, P, q, mat, t0=1.0, t1=2.0, off=.012, fold=None, th=0): return f.add(P.wear(off*P.height/1.75, r_arm(P, q, t0, t1, .12), fold or folds(110, 20), th=th, soft=.7), mat)
def belt(f, P, mat, z=.99, w=.022, off=.020, buckle=None, tilt=0, extra=0.0):
    """Ring around the trunk, designed in the rest pose of the pelvis."""
    k = P.height/1.75; _, cy, rx, ry = P.sect(z*k); n = Shell(Loft([(z*k-w*k*1.02, 0, cy, rx+(off+extra)*k, ry+off*k), (z*k, 0, cy, rx+off*k, ry+off*k), (z*k+w*k*1.02, 0, cy, rx+(off-extra)*k, ry+off*k)]), .003*k); n = I(.002, n, box((0, 0, z*k), (1, 1, w*k), 0, rot(y=tilt))); b = 'pelvis' if z < 1.03 else 'spine_01'; r = f.add(P.on(b, n), mat, P.frame(b))
    if buckle: y = cy+ry+off*k; f.add(P.on(b, C(0, box((0, y+.003*k, z*k), (.026*k, .005*k, (w+.007)*k), .004*k), box((0, y, z*k), (.016*k, .02, (w-.004)*k), .002)) | cone((0, y+.007*k, z*k), (.020*k, y+.007*k, z*k), .003*k)), buckle)
    return r
def pouch(f, P, mat, a, z=.95, size=1.0, bone='pelvis', off=.045, flap=None):
    """Belt bag at angle a (degrees, 0 front, 90 right)."""
    k = P.height/1.75; _, cy, rx, ry = P.sect(z*k); t = np.radians(a); c = V(np.sin(t)*(rx+off*k), cy+np.cos(t)*(ry+off*k), z*k); n = nrm((np.sin(t)/rx, np.cos(t)/ry, 0)); R = np.stack([np.cross(n, (0, 0, 1)), n, V(0, 0, 1)], 1); s = size*k
    f.add(P.on(bone, box(c, (.040*s, .022*s, .048*s), .014*s, R)), mat); f.add(P.on(bone, I(.002, box(c+V(0, 0, .010*s), (.043*s, .026*s, .044*s), .014*s, R), box(c+V(0, 0, .035*s)+n*.004, (.06*s, .04*s, .030*s), 0, R)) | ball(c+n*.028*s+V(0, 0, .006*s), .006*s)), flap or mat); return c

def coat_top(P, n=48, z=None, off=.02, front=20, back=0):
    """Points around the neck and shoulders for capes and coats, in the world, front opening half angle `front`."""
    k = P.height/1.75; a = np.radians(np.linspace(front, 360-front, n)); z = (z or 1.44)*k; _, cy, rx, ry = P.sect(z, .13); r = np.stack([np.sin(a)*(.10*k+off), cy+np.cos(a)*(.085*k+off), z+0*a], 1); R = P.R['spine_03']; return P.jp['spine_03']+(r-P.J['spine_03'])@R.T
def waist_ring(P, z=.98, off=.022, n=48, bone='pelvis'):
    k = P.height/1.75; _, cy, rx, ry = P.sect(z*k); a = np.radians(np.linspace(0, 360, n, endpoint=False)); r = np.stack([np.sin(a)*(rx+off*k), cy+np.cos(a)*(ry+off*k), z*k+0*a], 1); return P.jp[bone]+(r-P.J[bone])@P.R[bone].T
def skirt(P, z=.98, length=.6, hem=2.4, off=.022, gather=1.35, m_=80, n=36, collide=(), key='skirt', bone='pelvis', **kw): return drape.cape(waist_ring(P, z, off, 64, bone), length, hem, n=n, m=m_, closed=True, collide=[P.body, *collide], gather=gather, spread=.10, key=key, **kw)
def shoulder_cape(P, length=1.1, hem=1.9, collide=(), wide=1.0, key='cape', back=.0, n=42, m_=56, drop=.0, gather=1.3, **kw):
    """Cloak hanging from both shoulders."""
    k = P.height/1.75; R = P.R['spine_03']; J = P.J['spine_03']; sx = P.J['upperarm_r'][0]*wide; q = np.array([(sx, .035*k, 1.425*k-drop), (sx*.98, -.01*k, 1.45*k-drop), (sx*.72, -.055*k, 1.485*k-drop), (sx*.35, -.075*k, 1.50*k-drop), (0, -.08*k, 1.502*k-drop)]); q[:, 1] -= back; q = np.concatenate([q, (q*V(-1, 1, 1))[-2::-1]]); return drape.cape(P.jp['spine_03']+(q-J)@R.T, length*k, hem*k, n=n, m=m_, collide=[P.body, P.head, *collide], gather=gather, key=key, spread=.12, **kw)
def hood(f, P, mat, open_=1.0, peak=.05, lining=None, back=.03, wide=1.0, low=0.0):
    """Hood around the head: shell with a face opening, runs into a collar."""
    k = P.height/1.75; J = P.J['head']; c = J+V(0, .012, .085)*k; o = ell(c+V(0, -.012*k, .012*k), (.112*k*wide, .140*k, .150*k)); o = U(.06*k, o, cone(c+V(0, -.06, .06)*k, c+V(0, -.10-back, .10+peak)*k, .07*k, .022*k), cone(c+V(0, -.028, -.06)*k, c+V(0, -.016, -.17-low)*k, .108*k*wide, .134*k*wide)); s = Shell(o, .0045*k); cut = ell(c+V(0, .135, -.022)*k, (.080*k*open_*wide, .125*k, .122*k*open_)); n = C(.010*k, s, cut, box(c+V(0, 0, -.42)*k, (.4, .4, .2*k))); rim = I(.003, o.grow(.004*k).shell(.007*k), cut.shell(.010*k)); n = U(.01, n, rim).disp(f'(fbm(p*22.)-.5)+.6*sin(p.y*{F(70/k)}+4.*fbm(p*9.))*fbm(p*14.)', .006*k); w = P.on('head', n); f.add(w, mat, P.frame('head')); return w

# ---------------------------------------------------------------- armour, designed in the rest pose
def cuirass(P, z0=1.0, z1=1.42, off=.030, ridge=.016, belly=.0, neck=.105, arm=.078):
    """Breast and back plate as one hollow body with a front ridge and openings for neck and arms."""
    k = P.height/1.75; rows = []
    for z in np.linspace(z0, z1, 6): _, cy, rx, ry = P.sect(min(z, 1.36)*k, .20); t = (z-z0)/(z1-z0); rx = min(rx, P.J['upperarm_r'][0]*1.02); rows.append((z*k, 0, cy, rx*(1-.12*t**3)+off*k, ry*(1-.10*t**4)+(off+belly*np.sin(t*np.pi))*k))
    o = Loft(rows); y = max(q[2]+q[4] for q in rows); fr_ = cone((0, y-.055*k, (z0+.03)*k), (0, y-.050*k, (z1-.10)*k), .048*k+ridge*k, .048*k+ridge*k); o = I(.03*k, U(.03*k, o, fr_), box((0, 0, (z0+z1)/2*k), (1, 1, (z1-z0)/2*k), 0)); sx = P.J['upperarm_r']
    n = C(.006*k, o, o.grow(-.006*k), Sym(ell(sx+V(.045, .0, -.012)*k, (.075*k, arm*1.25*k, arm*1.28*k))), ell((0, P.J['neck_01'][1]+.012*k, z1*k+.03*k), (neck*k, neck*1.05*k, .085*k))); return n
def lames(P, bone, n=4, w=.034, r=.085, step=.030, t0=0.0, flat=.9, spread=5, turn=0, front=(0, -1, 0), th=.0032, arc=1.15):
    """Overlapping curved plates along a limb, in the frame of limb()."""
    k = P.height/1.75; o = []
    for i in range(n): z = t0+i*step; rr = (r+.002*i)*k; s = cyl((0, 0, (z-w*.6)*k), (0, 0, (z+w*.6)*k), rr*1.04, rr*.98, r=.002).shell(th*k); o.append(I(.002, s, plane((0, -rr*(arc-1), 0), (0, -1, 0))))
    c, R = P.limb(bone); return U(0, *o).at(c, R@rot(z=turn))
def pauldron(P, q, r=.105, h=.080, n=3, up=.75, step=.034, th=.0036, lr=.078, rim=.0055, lift=.0):
    """Shoulder: dome with a rolled rim, lames running down the outside of the upper arm."""
    k = P.height/1.75; s = 1 if q == 'r' else -1; ch = P.R['spine_03']; a, R = P.limb('upperarm_'+q); z = R[:, 2]; ax = nrm(ch@V(s*(1-up), 0, up)-z*.25); D = look(ax, ch@V(0, 1, 0)); c = a+ch@V(-s*.008, 0, .004+lift)*k
    dome = C(.003*k, ell((0, 0, 0), (r*k, r*1.02*k, h*k)).shell(th*k), box((0, 0, -1+.004*k), (1, 1, 1))); o = [dome.at(c, D), torus((0, 0, .006*k), (r*1.0)*k, rim*k).at(c, D)]
    out = ch@V(s, 0, .35); y = nrm(out-z*(out@z)); L = look(z, y)
    for i in range(n): t = (.040+i*step)*k; rr = (lr+.012-.004*i)*k; o.append(U(0, I(.002, cyl((0, 0, t-.028*k), (0, 0, t+.020*k), rr*1.0, rr*1.07, r=.002).shell(th*k), plane((0, -rr*.15, 0), (0, -1, 0))), I(.002, torus((0, 0, t+.020*k), rr*1.07, rim*.7*k), plane((0, -rr*.15, 0), (0, -1, 0)))).at(a, L))
    return U(0, *o)
def greave(f, P, q, mat, knee=None, t0=.10, t1=.98, off=.018, rim=None):
    """Shin plate with knee cop."""
    k = P.height/1.75; J = P.J; a, b = J['calf_'+q], J['foot_'+q]; z = lambda t: a[2]+(b[2]-a[2])*t; f.add(P.wear(off*k, box((a[0], 0, (z(t0)+z(t1))/2), (.12*k, .5, (z(t0)-z(t1))/2)), f'.010*sst(.05,.0,abs(r.x-{F(a[0])}-(r.z-{F(a[2])})*{F((b[0]-a[0])/(b[2]-a[2]))}))*step(0.,r.y-.02)', th=.005*k), mat); c, R = P.limb('calf_'+q)
    dome = C(.003*k, ell((0, .012*k, -.005*k), (.066*k, .070*k, .078*k)).shell(.0036*k), box((0, -1.0-.008*k, 0), (1, 1, 1))); wing = ell((0, .0, 0), (.088*k, .040*k, .034*k)).shell(.0032*k); f.add(U(0, dome, C(.002, wing, box((0, -1.0-.012*k, 0), (1, 1, 1)))).at(c, R), knee or mat, (c, R))
def cuisse(f, P, q, mat, t0=.18, t1=.93, off=.020):
    k = P.height/1.75; J = P.J; a, b = J['thigh_'+q], J['calf_'+q]; z = lambda t: a[2]+(b[2]-a[2])*t; s = 1 if q == 'r' else -1; f.add(P.wear(off*k, I(0, box((s*.17*k, 0, (z(t0)+z(t1))/2), (.155*k, .5, (z(t0)-z(t1))/2)), plane((0, -.02*k, 0), (0, -1, 0))), None, th=.005*k), mat)
def gauntlet(f, P, q, mat, under=None, flare=.02, off=.014):
    """Forearm plate with flared cuff, knuckle plates over a glove."""
    k = P.height/1.75; under = under or m.leather('#33261c'); f.add(Plain(P.hand[q]).grow(.0030*k), under); c, R = P.limb('lowerarm_'+q, .0); L = np.linalg.norm(P.jp['hand_'+q]-P.jp['lowerarm_'+q]); n = cyl((0, 0, L*.22), (0, 0, L*1.02), (.055+flare)*k, .037*k, r=.004); f.add(C(.002, n.shell(.0032*k), box((0, 0, L*.22-1), (1, 1, 1.004)), box((0, 0, L*1.02+1), (1, 1, 1.004))).at(c, R), mat, (c, R)); f.add(torus((0, 0, L*.225), (.055+flare)*k, .0045*k).at(c, R), mat)
    d, a, p = P.fing[q]; H_ = P.R['hand_'+q]; w = P.jp['hand_'+q]; kn = (P.jp['index_01_'+q]+P.jp['pinky_01_'+q])/2; Rb = np.stack([H_@a, H_@-p, H_@d], 1); Rb[:, 0] *= np.sign(np.linalg.det(Rb)); mid = (w+kn)/2; f.add(I(.003, ell(mid-Rb[:, 1]*.004*k, (.048*k, .030*k, .058*k), Rb).shell(.0028*k), plane(mid+Rb[:, 1]*.008*k, -Rb[:, 1])), mat, (mid, Rb))
    for x in folk.FINGER[1:]:
        for i in (1, 2): a_, b_ = P.jp[f'{x}_0{i}_{q}'], P.jp[f'{x}_0{i+1}_{q}']; f.add(cone(a_+Rb[:, 1]*.0*k, b_, .0125*k, .0112*k), mat)
def rivets(P, bone, pts, r=.004): return P.on(bone, balls(pts, r))

# ---------------------------------------------------------------- weapons, local axis z along the grip, blade up
def sword(L=.95, w=.026, grip=.17, guard=.11, mats=None, tip=.12, fuller=True, gs=1.0):
    """Returns list of (node, key)."""
    b = ext([(-w, 0), (-w*.94, L-tip), (0, L), (w*.94, L-tip), (w, 0)], .0042, bev=.0, r=.0006, c=(0, 0, 0), R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)); edge = Disp(b, '0.', .0); blade = I(.0008, ext([(-w, 0), (-w*.94, L-tip), (0, L), (w*.94, L-tip), (w, 0)], .0050, bev=-.0035, r=.0004, R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)), box((0, 0, L/2), (1, 1, 1))); 
    if fuller: blade = C(.002, blade, Sym(cone((0, .0075, .02), (0, .0075, L*.62), .0062, .004)), Sym(cone((0, -.0075, .02), (0, -.0075, L*.62), .0062, .004)))
    g = U(.012, cone((-guard, 0, -.006), (0, 0, -.004), .0085, .0115), cone((guard, 0, -.006), (0, 0, -.004), .0085, .0115), ball((guard, 0, -.006), .012), ball((-guard, 0, -.006), .012)); return [(blade, 'blade'), (g, 'guard'), (U(.004, cyl((0, 0, -grip), (0, 0, -.008), .0135, .0145).disp('sin(p.z*420.+atan2(p.x,p.y)*1.)', .0011)), 'grip'), (ell((0, 0, -grip-.016), (.024, .016, .022)), 'guard')]
def held(f, parts, mats, c, R, k=1.0, toward=None):
    """Add a list of (node, key) at a world frame."""
    if toward is not None and R[:, 2]@V(*toward) < 0: R = R@rot(180)          # the hand gives the axis, toward says which end is up
    for n, key in parts: q = n.at(c, R, k); f.add(q, mats[key], (c, R))
def curved_shield(w, h, r, th=.012, top=0.0, point=0.0, corner=.05):
    """Shield plate bent around a vertical axis; local x across, z up, y outwards. Node plus function for things on its face."""
    s = cyl((0, -r, -2), (0, -r, 2), r, r=.001).shell(th/2); pts = [(-w, h-top), (-w*.55, h-top*.25), (0, h), (w*.55, h-top*.25), (w, h-top), (w, -h+point), (w*.55, -h+point*.35), (0, -h), (-w*.55, -h+point*.35), (-w, -h+point)]; e = ext(pts, 1.0, r=corner*.3, R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)); return I(.003, s, e, plane((0, -r*.6, 0), (0, -1, 0))), e, r

def wide_sleeve(P, q, t0=.85, length=.36, c0=.34, c1=.95, n=26, m_=48, key='sl', collide=(), h=.005, **kw):
    """Hanging sleeve: tube that starts around the elbow and falls from the forearm."""
    k = P.height/1.75; a, b, c = (P.jp[x+'_'+q] for x in ('upperarm', 'lowerarm', 'hand')); path = lambda t: a+(b-a)*t if t < 1 else b+(c-b)*(t-1); L1 = np.linalg.norm(b-a); L2 = np.linalg.norm(c-b); rows = []
    for i in range(n):
        t = i/(n-1); s = t0+t*length*k/((L1+L2)/2); p = path(min(s, 1.92))+nrm(c-b)*max(0, s-1.92)*L2; d = nrm(path(min(s+.05, 2))-path(min(s, 1.95))); R = look(d, (0, 0, 1)); r = (c0+(c1-c0)*t)*k/2/np.pi; an = np.linspace(0, 2*np.pi, m_, endpoint=False); rows.append(p-V(0, 0, 1)*(r-.045*k)*t*.8+(np.cos(an)[:, None]*R[:, 0]+np.sin(an)[:, None]*R[:, 1])*max(r, .045*k))
    X_ = np.array(rows); ru = np.array([(c0+(c1-c0)*i/(n-1))*k/m_ for i in range(n)])[:, None]*np.ones((1, m_)); pin = np.zeros((n, m_)); pin[0] = 1; G = drape.simulate(X_, pin, ru, np.full((n, m_), length*k/(n-1)*1.03), True, [P.body, Plain(P.hand[q]), *collide], steps=130, key=(key, q, t0, length, c0, c1), **kw); return drape.sheet(G, .0042, h, True)

# ---------------------------------------------------------------- four-legged bodies
def beast(spine, legs, neck=None, k=.10):
    """spine: rows (x, y, z, r) from rump to chest, legs: list of rows (x, y, z, r) from hip to paw. Smooth muscle body."""
    n = [tube([q[:3] for q in spine], [q[3] for q in spine], k*.6, smooth=4)]
    for l in legs: n.append(Rows('tube', np.array(l, float), k*.35))
    if neck is not None: n.append(tube([q[:3] for q in neck], [q[3] for q in neck], k*.5, smooth=4))
    return U(k, *n)
def paw(c, yaw=0, s=1.0, toes=4, claw=.03):
    """Foot with toes and claws, returns (paw, claws)."""
    R = rot(z=yaw); t = []; cl = []
    for i in range(toes): a = (i-(toes-1)/2)/max(toes-1, 1)*1.15; p = V(np.sin(a)*.045, .050+np.cos(a)*.018, .020)*s; t.append(ell(V(c)+R@p, V(.020, .034, .021)*s, R@rot(z=-np.degrees(a)*.5))); q = V(c)+R@(p+V(np.sin(a)*.012, .030, .004)*s); cl.append(tube([q, q+R@V(np.sin(a)*.4, .8, .02)*claw*s, q+R@V(np.sin(a)*.6, 1.25, -.45)*claw*s], [.008*s, .006*s, .0012*s], smooth=3))
    return U(.014*s, ell(V(c)+R@V(0, .008, .026)*s, V(.052, .055, .032)*s, R), *t), U(0, *cl)

# ---------------------------------------------------------------- props
def rag(n, m, amount=.35, seed=2, start=.55, holes=.0):
    """Thickness map for torn cloth: negative values cut the sheet away near the hem."""
    from scipy.ndimage import gaussian_filter, zoom
    r = np.random.default_rng(seed); a = gaussian_filter(r.random((n, m)), (.8, 1.1), mode='wrap'); a = (a-a.min())/(a.max()-a.min()); c = gaussian_filter(r.random(m), 1.0, mode='wrap'); c = (c-c.min())/(c.max()-c.min()); v = np.linspace(0, 1, n)[:, None]; edge = 1-amount*(.25+.75*c)[None]*(1-start)*2; t = np.where(v > edge+.10*(a-.5), -4., 1.); t = np.where((a > 1-holes) & (v > .4), -4., t) if holes else t; return t
def lantern(s=1.0, kind=0):
    """List of (node, key): frame, pane, cap. Hangs from the origin, z down."""
    k = s; b = -.10*k; o = [(torus((0, 0, -.012*k), .016*k, .0028*k, rot(90)), 'frame'), (cone((0, 0, -.028*k), (0, 0, -.05*k), .004*k), 'frame')]
    if kind == 0:   # four panes with posts
        o += [(cyl((0, 0, -.092*k), (0, 0, -.05*k), .058*k, .012*k, .003*k), 'frame'), (box((0, 0, -.168*k), (.043*k, .043*k, .006*k), .002*k), 'frame'), (box((0, 0, -.094*k), (.043*k, .043*k, .005*k), .002*k), 'frame'), (U(0, *[cone((x*.038*k, y*.038*k, -.094*k), (x*.038*k, y*.038*k, -.168*k), .0036*k) for x in (1, -1) for y in (1, -1)]), 'frame'), (box((0, 0, -.131*k), (.034*k, .034*k, .034*k), .004*k), 'pane')]
    elif kind == 1:  # round glass
        o += [(cyl((0, 0, -.075*k), (0, 0, -.05*k), .034*k, .014*k, .003*k), 'frame'), (ell((0, 0, -.125*k), (.052*k, .052*k, .056*k)), 'pane'), (cyl((0, 0, -.188*k), (0, 0, -.172*k), .032*k, .036*k, .003*k), 'frame'), (torus((0, 0, -.125*k), .0535*k, .0028*k), 'frame'), (torus((0, 0, -.125*k), .0555*k, .0024*k, rot(90)), 'frame'), (torus((0, 0, -.125*k), .0555*k, .0024*k, rot(0, 90)), 'frame')]
    else:            # tall tin with slits
        o += [(C(0, cyl((0, 0, -.20*k), (0, 0, -.075*k), .034*k, r=.003*k).shell(.0022*k), *[box((np.cos(t)*.034*k, np.sin(t)*.034*k, -.135*k), (.009*k, .009*k, .042*k), .003*k, rot(z=np.degrees(t))) for t in np.arange(6)*np.pi/3]), 'frame'), (cyl((0, 0, -.076*k), (0, 0, -.045*k), .040*k, .008*k, .003*k), 'frame'), (cyl((0, 0, -.205*k), (0, 0, -.192*k), .037*k, r=.003*k), 'frame'), (cyl((0, 0, -.19*k), (0, 0, -.08*k), .026*k, r=.006*k), 'pane')]
    return o
def pane(col=(1., .56, .20), k=5.0): return Mat(f'let h=n3(q*40.+7.); M.col=vec3f(.9,.7,.4); M.rough=.2; M.coat=.8; M.emi=vec3f({F(col[0])},{F(col[1])},{F(col[2])})*{F(k)}*(.55+.6*h)*mix(.45,1.,nv*nv);')
def ground_fog(f, r=.9, h=.40, dens=6.0, col=(.9, .92, .95), c=(0, 0)):
    f.fog(f'let r=length(p.xy-vec2f({F(c[0])},{F(c[1])})); let d=sst({F(h)},0.,p.z+.12*(fbm(p*4.)-.5))*sst({F(r)},{F(r*.35)},r)*sst(.38,.66,fbm(p*vec3f(3.2,3.2,5.)+2.)); return vec4f(d*{F(dens)},{F(col[0])},{F(col[1])},{F(col[2])});', dens, (c[0]-r, c[1]-r, 0), (c[0]+r, c[1]+r, h*1.3))
def wolf_head(s=1.0, muzzle=1.0, ears=1.0, wide=1.0):
    """Canine head, nose along +y, origin at the skull. (fur, nose, eyes, inner ear)"""
    e = lambda q: U(.012*s, cone(V(q*.052*wide, -.022, .070)*s, V(q*.072*wide, -.030, .070+.085*ears)*s, .034*s, .006*s), cone(V(q*.036*wide, -.030, .070)*s, V(q*.070*wide, -.034, .070+.082*ears)*s, .022*s, .006*s))
    fur = U(.045*s, ell((0, -.01*s, .02*s), V(.082*wide, .098, .078)*s), cone(V(0, .06, .0)*s, V(0, .06+.135*muzzle, -.020)*s, .052*s*wide, .031*s), cone(V(0, .05, .035)*s, V(0, .05+.125*muzzle, .005)*s, .032*s, .020*s), cone(V(0, .03, -.045)*s, V(0, .055+.11*muzzle, -.050)*s, .036*s, .020*s), Sym(ell(V(.055*wide, .01, -.02)*s, V(.045, .06, .05)*s)), Sym(ell(V(.034*wide, .052, .038)*s, V(.022, .03, .014)*s)))
    fur = C(.010*s, U(.014*s, fur, e(1), e(-1)), *[ell(V(q*.058*wide, .008, .112+.02*ears)*s, V(.017, .018, .042*ears)*s, rot(0, 14*q)) for q in (1, -1)], Sym(ell(V(.041*wide, .078, .026)*s, V(.014, .016, .009)*s))); nose = U(.004*s, ell(V(0, .070+.135*muzzle, -.002)*s, V(.019, .014, .013)*s)); eyes = [ball(V(q*.038*wide, .066, .024)*s, .0135*s) for q in (1, -1)]; return fur, nose, eyes

# ---------------------------------------------------------------- growth on bodies, elements
def on_skin(P, n, seed=1, keep=None, part='body'):
    """Random points on the posed body: (points, normals). keep(points, normals) -> mask."""
    F_ = folk.H.F[folk.H.faces(part)]; v = P.v; no = folk.normals(v, F_); t = np.concatenate([F_[:, [0, 1, 2]], F_[:, [0, 2, 3]]]) if F_.shape[1] == 4 else F_; a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; ar = np.linalg.norm(np.cross(b-a, c-a), axis=1); r = np.random.default_rng(seed); i = r.choice(len(t), n*4, p=ar/ar.sum()); u, w = r.random((2, n*4, 1)); f = u+w > 1; u, w = np.where(f, 1-u, u), np.where(f, 1-w, w); x = a[i]+(b[i]-a[i])*u+(c[i]-a[i])*w; q = no[t[i]].mean(1); q /= np.linalg.norm(q, axis=1, keepdims=True)
    if keep is not None: m = keep(x, q); x, q = x[m], q[m]
    return x[:n], q[:n]
def hexa(r=.07, h=.2): return ext([(r*np.cos(np.radians(60*i)), r*np.sin(np.radians(60*i))) for i in range(6)], h/2, bev=-.004, r=.003, c=(0, 0, h/2))
def shard(w=.05, L=1.0, t=.012): return I(.0, ext([(-w*.8, 0), (-w, L*.35), (-w*.15, L), (w*.6, L*.55), (w*.9, 0)], t, bev=-t*.9, r=.0005, R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)), box((0, 0, L/2), (w*2, t*1.2, L)))
def grass_on(f, height, xy, mat, L=(.05, .12), h=.0042, seed=2, r=.0028, lean=(0, 0, 0), thin=.0008):
    """Blades: height(x, y) -> z of the ground, xy: points."""
    g = np.random.default_rng(seed); p = np.array([(x, y, height(x, y)) for x, y in xy]); n = len(p); ll = g.uniform(*L, n)[:, None]; d = np.c_[g.normal(0, .28, (n, 2)), np.ones(n)]+V(*lean); b = np.c_[g.normal(0, .55, (n, 2)), np.full(n, -.2)]; t = np.linspace(0, 1, 6); P_ = np.stack([p+d*ll*s+b*ll*s*s*.7 for s in t], 1); f.add(drape.strands(P_, r, thin, h=h, k=3), mat)
def arc(a, b, seed=0, n=9, jag=.10, bow=(0, 0, 0)):
    """Jagged lightning path from a to b."""
    g = np.random.default_rng(seed); a, b = V(*a), V(*b); L = np.linalg.norm(b-a); t = np.linspace(0, 1, n); w = np.sin(np.pi*t)**.5; o = g.normal(size=(n, 3))*L*jag*w[:, None]; return a+(b-a)*t[:, None]+o+np.array(bow, float)*np.sin(np.pi*t)[:, None]

# ---------------------------------------------------------------- modern wardrobe
def coat(f, P, mat, length=.62, hem=1.9, off=.024, slot=.03, key='coat', t=1.86, z=1.0, z1=1.485, collar=.07, lining=None, a=(7, 58), wrinkle=(55, 12), pocket=False, arms='rl', **kw):
    """Open coat or jacket: soft upper part with a front slit, simulated skirt (length 0: ends at the waist), stand-up collar."""
    k = P.height/1.75; up = [r_torso(P, (.96 if length else .90)*k, z1*k)]+[r_arm(P, q, 0, t, .13) for q in arms]; n = P.wear(off*k, U(0, *up), folds(*wrinkle), soft=.9); n = C(.004, n, P.on('spine_03', ext([(-.004-slot*.4, .85*k), (.004+slot*.4, .85*k), (slot, 1.25*k), (slot*2.3, 1.55*k), (-slot*2.3, 1.55*k), (-slot, 1.25*k)], .16, c=(0, .20, 0), R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)))) if slot else n; f.add(n, mat)
    if length: f.add(drape.cape(waist_ring(P, z, off+.010, 64)[a[0]:a[1]], length*k, hem*k, n=int(14+length*30), m=68, collide=[P.loose.grow(.024)], key=key+'L', gather=1.12, spread=.06, stiff=.4, **kw), mat)
    if collar: y = P.J['neck_01'][1]; f.add(P.on('spine_03', C(.003, Loft([(1.405*k, 0, y-.012, .118*k, .100*k), (1.445*k, 0, y-.012, .098*k, .090*k), ((1.445+collar)*k, 0, y-.020, .104*k, .098*k)]).shell(.0042), ext([(0, 1.36*k), (.12, 1.62*k), (-.12, 1.62*k)], .2, c=(0, .20, 0), R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1)))), lining or mat)
def ribbon(pts, w, up=(0, 0, 1), th=.0036, h=.0045, wave=.0, waves=3., n=44, taper=1.0, twist=0, seed=0):
    """Strip of cloth along a path. wave: flutter in metres, growing towards the free end."""
    s = spline(np.array(pts, float), 12); i = np.linspace(0, len(s)-1, n); s = np.stack([np.interp(i, np.arange(len(s)), s[:, c]) for c in range(3)], 1); t = np.linspace(0, 1, n)[:, None]; d = np.gradient(s, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); u = V(*up)-d*(d@V(*up))[:, None]; u /= np.linalg.norm(u, axis=1, keepdims=True); o = np.cross(d, u); a = np.radians(twist)*t; e = u*np.cos(a)+o*np.sin(a); g = np.cross(d, e)
    s = s+g*(np.sin(t*2*np.pi*waves+seed)*wave*t**.7)+e*(np.sin(t*2*np.pi*waves*.6+seed*2)*wave*.5*t); W = w*(1+(taper-1)*t); return drape.sheet(np.stack([s+e*W*x+g*(np.sin(x*6+t*9+seed)*W*.10) for x in np.linspace(-.5, .5, 7)], 1), th, h, k=3)
def slices(node, axis, step, r, lo=None, hi=None, h=.012, minlen=.05, keep=None, jitter=0, seed=0):
    """Contour lines of a body as thin wires: list of (n, 3) paths."""
    from skimage.measure import find_contours
    lo = V(node.lo if lo is None else lo); hi = V(node.hi if hi is None else hi); o = [i for i in range(3) if i != axis]; g = np.random.default_rng(seed); out = []
    for z in np.arange(lo[axis]+step*.5, hi[axis], step):
        a = np.arange(lo[o[0]]-.02, hi[o[0]]+.02, h); b = np.arange(lo[o[1]]-.02, hi[o[1]]+.02, h); x = np.zeros((len(a), len(b), 3)); x[..., o[0]] = a[:, None]; x[..., o[1]] = b[None]; x[..., axis] = z; d = node.ev(x.reshape(-1, 3)).reshape(len(a), len(b))
        for c in find_contours(d, 0):
            p = np.zeros((len(c), 3)); p[:, o[0]] = lo[o[0]]-.02+c[:, 0]*h; p[:, o[1]] = lo[o[1]]-.02+c[:, 1]*h; p[:, axis] = z+g.normal(0, jitter); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
            if L < minlen: continue
            n = max(6, int(L/.022)); i = np.linspace(0, len(p)-1, n); p = np.stack([np.interp(i, np.arange(len(p)), p[:, q]) for q in range(3)], 1)
            if keep is None: out.append(p)
            else:
                m = keep(p); j = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); out += [p[s:e] for s, e in zip(j[::2], j[1::2]) if e-s > 2]
    return out
def wires(f, paths, r, mat, h=None, size=.55):
    """Paths into volumes, grouped by place."""
    h = h or max(r*.9, .0016); cells = {}
    for p in paths: cells.setdefault(tuple(np.floor(p.mean(0)/size).astype(int)), []).append(p)
    for q in cells.values(): n = 40; f.add(drape.strands(np.array([np.stack([np.interp(np.linspace(0, len(p)-1, n), np.arange(len(p)), p[:, c]) for c in range(3)], 1) for p in q]), r, r, h=h, k=2, pad=.004), mat)
def shoes(f, P, mat, sole, h=.10): boots(f, P, mat, h, .010, sole, shoe=True, heel=.006)
def person_nodes(P): return U(0, Plain(P.body), Plain(P.head), Plain(P.hand['r']), Plain(P.hand['l']))

# ---------------------------------------------------------------- mechanics
def piston(a, b, r=.03, t=.55):
    """Hydraulic cylinder: (sleeve, polished rod)."""
    a, b = V(*a), V(*b); m = a+(b-a)*t; d = nrm(b-a); return U(.002, cyl(a, m, r, r=.004), cyl(m-d*.02, m+d*.012, r*1.16, r=.003), ball(a, r*1.15)), U(.0, cone(a+(b-a)*.3, b, r*.52), ball(b, r*.95))
def hinge(c, ax, r=.05, w=.06): ax = nrm(ax); return U(.002, cyl(V(*c)-ax*w, V(*c)+ax*w, r, r=.006), cyl(V(*c)-ax*(w+.012), V(*c)+ax*(w+.012), r*.55, r=.004))
def link_chain(pts, s=.03, r=.006):
    """Chain links along a path as instances."""
    q = spline(np.array(pts, float), 12); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(2, int(L[-1]/(s*1.5))); t = np.linspace(0, L[-1], n); p = np.stack([np.interp(t, L, q[:, c]) for c in range(3)], 1); d = np.gradient(p, axis=0); one = tube([(np.cos(a)*s*.55, 0, np.sin(a)*s) for a in np.linspace(0, 2*np.pi, 13)], r); return Inst(one, [(p[i], look(d[i], (.3, .5, .8))@rot(z=90*(i % 2)), 1) for i in range(n)])

def shrink(f, g, k, t=(0, 0, 0), R=None):
    """All parts of figure g into f, scaled by k (for very small and very large people)."""
    R = np.eye(3) if R is None else R
    for n, mt, fr_ in g.parts: c, Q = (V(0, 0, 0), np.eye(3)) if fr_ is None else fr_; f.add(n.at(t, R, k), mt, (V(t)+R@V(c)*k, R@Q))
def course(rng, w, d, z, h, t=.16, L=.34, skip=None, jit=.012, off=0.0, r=.022, c=(0, 0), R=None):
    """One layer of wall stones around a rectangle w x d (half sizes). skip(x, y) leaves a gap."""
    o = []
    for (ax, ay, bx, by, a) in ((-w, d, w, d, 0), (w, d, w, -d, -90), (w, -d, -w, -d, 180), (-w, -d, -w, d, 90)):
        A, B = V(ax, ay, 0), V(bx, by, 0); n = max(1, round(np.linalg.norm(B-A)/L)); u = (B-A)/n; cuts = np.linspace(0, 1, n+1); cuts[1:-1] += rng.uniform(-.18, .18, n-1)/n+off/n*.5
        for i in range(n):
            m = A+(B-A)*(cuts[i]+cuts[i+1])/2; l = np.linalg.norm(B-A)*(cuts[i+1]-cuts[i])/2
            if skip and skip(m[0], m[1]): continue
            o.append((V(m[0]+c[0]+rng.normal(0, jit), m[1]+c[1]+rng.normal(0, jit), z+rng.normal(0, jit*.3)), V(l-.006, t*rng.uniform(.9, 1.15), h/2-.006), rot(rng.normal(0, 1.2), rng.normal(0, 1.2), a+rng.normal(0, 1.5)), r))
    return o
def grey_part(P=None): return folk.scale_man()
