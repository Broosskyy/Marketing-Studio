"""Animation clips for the hero skeleton. A pose is a set of targets (hands, feet, hips, spine), solved with two-bone IK and baked at 30 fps to heroes.nxa."""
import sys, json, struct, os, numpy as np
import body as B
from body import BONES, HEAD, INDEX
from scipy.interpolate import PchipInterpolator, CubicSpline
FPS = 30; X, Y, Z = np.eye(3)
def n_(v): return v/max(np.linalg.norm(v), 1e-9)
def rot(e):
    a, b, c = np.radians(e); Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Rz@Ry@Rx
def trunk(e): return rot((-e[0], e[1], e[2]))   # trunk angles: positive pitch leans forward and looks down
def frame(d, n): d = n_(d); n = n_(n-d*(d@n)); return np.stack([d, n, np.cross(d, n)], 1)
H = {k: v.astype(float) for k, v in HEAD.items()}
# Default pose: relaxed standing. Hands are in chest space (offset from the chest bone), feet in model space (ankle position).
REST = dict(hip=(0, 0, 0), hipr=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0),
            hr=(.245, .03, -.31), hl=(-.245, .03, -.31), er=(.35, -1, -.1), el=(-.35, -1, -.1), wr=(0, 0, 0), wl=(0, 0, 0), fr=(.110, -.022, .085), fl=(-.110, -.022, .085), pr=(0, 0, 0), pl=(0, 0, 0), kr=(.12, 1, 0), kl=(-.12, 1, 0), tr=0, tl=0, cr=25, cl=25, clr=(0, 0, 0), cll=(0, 0, 0))
def solve(q):
    """Return world rotations and hip position for a pose dictionary."""
    p = dict(REST); p.update(q); R = {}; P = {}; g = lambda k: np.array(p[k], float)
    P['hips'] = H['hips']+g('hip'); R['hips'] = trunk(p['hipr']); prev = 'hips'
    for b in ('spine', 'chest', 'neck', 'head'): P[b] = P[prev]+R[prev]@(H[b]-H[prev]); R[b] = R[prev]@trunk(p[b]); prev = b
    for s, x in (('r', 1), ('l', -1)):
        M = np.array([x, 1, 1.]); c = 'clav_'+s; P[c] = P['chest']+R['chest']@(H[c]-H['chest']); R[c] = R['chest']@rot(p['cl'+s]); a = 'arm_'+s; P[a] = P[c]+R[c]@(H[a]-H[c])
        A, E, W = H[a], H['fore_'+s], H['hand_'+s]; l1, l2 = np.linalg.norm(E-A), np.linalg.norm(W-E); tgt = P['chest']+R['chest']@g('h'+s); pole = R['chest']@g('e'+s)
        _limb(R, P, a, 'fore_'+s, 'hand_'+s, A, E, W, l1, l2, tgt, pole, Y)
        R['hand_'+s] = R['fore_'+s]@rot(p['w'+s]); ax = n_(np.cross(B.FD*M, Y))*x; k = p['c'+s]; P['fing_'+s] = P['hand_'+s]+R['hand_'+s]@(H['fing_'+s]-W); R['fing_'+s] = R['hand_'+s]@axis(np.cross(ax*x, B.FD*M)*x, k) ; P['thumb_'+s] = P['hand_'+s]+R['hand_'+s]@(H['thumb_'+s]-W); R['thumb_'+s] = R['hand_'+s]@axis(B.FD*M, -k*.35*x)
        t = 'thigh_'+s; P[t] = P['hips']+R['hips']@(H[t]-H['hips']); A, E, W = H[t], H['shin_'+s], H['foot_'+s]; l1, l2 = np.linalg.norm(E-A), np.linalg.norm(W-E); _limb(R, P, t, 'shin_'+s, 'foot_'+s, A, E, W, l1, l2, g('f'+s), g('k'+s), -Y)
        R['foot_'+s] = rot(p['p'+s]); P['toe_'+s] = P['foot_'+s]+R['foot_'+s]@(H['toe_'+s]-W); R['toe_'+s] = R['foot_'+s]@rot((p['t'+s], 0, 0))
    for b in ('scarf1', 'scarf2', 'scarf3'): par = {'scarf1': 'chest', 'scarf2': 'scarf1', 'scarf3': 'scarf2'}[b]; R[b] = R[par]; P[b] = P[par]+R[par]@(H[b]-H[par])
    return R, P
def axis(a, deg):
    a = n_(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def _limb(R, P, a, b, c, A, E, W, l1, l2, tgt, pole, bend):
    """bend: direction in which the joint opens in the bind pose (forearm swings to +Y, shin to -Y)."""
    v = tgt-P[a]; d = np.clip(np.linalg.norm(v), abs(l1-l2)+.02, (l1+l2)*.9995); u = n_(v); pl = n_(pole-u*(pole@u)); k = (l1*l1+d*d-l2*l2)/(2*l1*d); k = np.clip(k, -1, 1); e = P[a]+u*l1*k+pl*l1*np.sqrt(1-k*k); w = P[a]+u*d
    d1, d2 = n_(e-P[a]), n_(w-e); n1 = np.cross(d1, d2); n1 = n_(np.cross(d1, -pl)) if np.linalg.norm(n1) < .05 else n_(n1); d10, d20 = n_(E-A), n_(W-E); n0 = np.cross(d10, bend)
    R[a] = frame(d1, n1)@frame(d10, n0).T; R[b] = frame(d2, n1)@frame(d20, n0).T; P[b] = e; P[c] = w
def quat(m):
    t = np.trace(m)
    if t > 0: s = np.sqrt(t+1)*2; q = [.25*s, (m[2, 1]-m[1, 2])/s, (m[0, 2]-m[2, 0])/s, (m[1, 0]-m[0, 1])/s]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i+1) % 3, (i+2) % 3; s = np.sqrt(max(1+m[i, i]-m[j, j]-m[k, k], 1e-9))*2; q = [0]*4; q[0] = (m[k, j]-m[j, k])/s; q[i+1] = .25*s; q[j+1] = (m[j, i]+m[i, j])/s; q[k+1] = (m[k, i]+m[i, k])/s
    return np.array(q)
CLIPS = []
def clip(name, dur, fn, loop=False, events=(), speed=0): CLIPS.append(dict(name=name, dur=dur, fn=fn, loop=loop, events=events, speed=speed))
def keys(ks, loop=False):
    """[(t, pose)] with monotone splines per channel. A pose only lists what changes; missing channels hold the previous key."""
    cur = {k: np.atleast_1d(np.array(v, float)) for k, v in REST.items()}; T = [k[0] for k in ks]; tr = {k: [] for k in REST}
    for _, p in ks:
        for k, v in p.items(): cur[k] = np.atleast_1d(np.array(v, float))
        for k in REST: tr[k].append(cur[k])
    if loop: tr = {k: v[:-1]+[v[0]] for k, v in tr.items()}
    C = {k: (CubicSpline(T, np.array(v), bc_type='periodic') if loop else PchipInterpolator(T, np.array(v))) if len(T) > 1 else (lambda t, v=v: v[0]) for k, v in tr.items()}
    return lambda t: {k: (c(np.clip(t, T[0], T[-1])) if len(c(T[0])) > 1 else float(c(np.clip(t, T[0], T[-1]))[0])) for k, c in C.items()}
def mix(a, b): d = dict(a); d.update(b); return d
S = lambda t, k=1, ph=0: np.sin(2*np.pi*(t*k+ph))

# ---------------------------------------------------------------- locomotion
def idle(t): b = S(t/4); s = S(t/8); return dict(hip=(.012*s, 0, -.012+.004*b), hipr=(0, 1.2*s, 2), spine=(1+.8*b, -.8*s, -1), chest=(-1+1.1*b, -.5*s, -2), head=(-1-.6*b, .3*s, 3+5*S(t/8, 1, .1)), hr=(.25, .035+.006*b, -.29+.006*b), hl=(-.25, .02+.006*b, -.295+.006*b), fr=(.135, -.05, .085), fl=(-.125, .01, .085), pr=(0, 0, -14), pl=(0, 0, 8), kr=(.3, 1, 0), kl=(-.2, 1, 0), cr=30, cl=26)
def heroic(t): b = S(t/3.2); s = S(t/6.4); return dict(hip=(.0+.01*s, 0, -.03+.005*b), hipr=(2, 0, 10), spine=(1, 0, -4), chest=(-3+1.3*b, 0, -6), head=(0, 0, 2+4*s), hr=(.30, .02, -.27+.008*b), hl=(-.30, .06, -.26+.008*b), er=(.9, -1, .1), el=(-.9, -1, .1), fr=(.19, -.09, .085), fl=(-.18, .07, .085), pr=(0, 0, -22), pl=(0, 0, 14), kr=(.45, 1, 0), kl=(-.35, 1, 0), cr=70, cl=70)
def gait(ph, stride, lift, crouch, bob, lean, arm, twist, elbow, stance=.6, width=.085, armup=0.0):
    """ph 0..1, right foot strikes at 0."""
    def foot(p, x):
        p %= 1
        if p < stance: k = p/stance; y = stride*(.5-k); z = .085; pit = 18*max(0, 1-k*7)*(-1 if stride > 0 else 1)*-1; heel = max(0, (k-.62)/.38); return np.array([x, y-.02+heel*.03, z+heel*heel*.085]), (pit-heel*46), heel*34
        k = (p-stance)/(1-stance); e = k*k*(3-2*k); y = stride*(-.5+e)+.05*np.sin(np.pi*k); z = .085+.085*(1-k)**3+lift*np.sin(np.pi*min(k*1.12, 1))**1.0; return np.array([x, y-.02, z]), -46*(1-k)**1.5-26*np.sin(np.pi*k)+18*k**3, 10*(1-k)
    r, a, ta = foot(ph, width); l, b, tb = foot(ph+.5, -width); sw = np.cos(2*np.pi*ph); up = np.cos(4*np.pi*(ph-.13)); s2 = np.sin(2*np.pi*ph)
    return dict(hip=(.016*s2*(1 if stance > .5 else .5), .0, -crouch-bob*up), hipr=(lean*.35, 3*s2*(stance), twist*.7*sw), spine=(lean*.35, -2*s2*stance, -twist*.5*sw), chest=(lean*.3, -1.5*s2*stance, -twist*1.1*sw), neck=(-lean*.3, 0, twist*.3*sw), head=(-lean*.5, 0, twist*.55*sw),
        hr=(.235-.05*elbow-.05*max(0, -sw)*elbow, .04-arm*sw+.12*elbow, -.30+.17*elbow+armup+.10*elbow*max(0, -sw)-.03*elbow*max(0, sw)), hl=(-.235+.05*elbow+.05*max(0, sw)*elbow, .04+arm*sw+.12*elbow, -.30+.17*elbow+armup+.10*elbow*max(0, sw)-.03*elbow*max(0, -sw)),
        er=(.35, -1, -.15), el=(-.35, -1, -.15), fr=r, fl=l, pr=(a, 0, -4), pl=(b, 0, 4), tr=ta, tl=tb, kr=(.06, 1, 0), kl=(-.06, 1, 0), cr=30+40*elbow, cl=30+40*elbow)
clip('idle', 8, idle, True); clip('idle_hero', 6.4, heroic, True)
clip('walk', 1.0, lambda t: gait(t, .74, .07, .025, .018, 3, .16, 7, .10, .60), True, ((.02, 'step_r'), (.52, 'step_l')), 1.45)
clip('run', .66, lambda t: gait(t/.66, 1.30, .20, .055, .035, 13, .26, 13, .85, .40), True, ((.02, 'step_r'), (.35, 'step_l')), 5.6)
clip('sprint', .54, lambda t: gait(t/.54, 1.86, .30, .085, .045, 24, .34, 17, 1.0, .32, .06, .03), True, ((.02, 'step_r'), (.29, 'step_l')), 9.6)
clip('run_back', .70, lambda t: gait(1-t/.70, 1.0, .12, .07, .025, -4, .10, 8, .75, .48), True, ((.02, 'step_r'), (.37, 'step_l')), 3.6)
clip('jump', .5, keys([(0, dict(hip=(0, 0, -.20), hipr=(14, 0, 0), spine=(12, 0, 0), chest=(8, 0, 0), head=(-16, 0, 0), hr=(.26, -.22, -.26), hl=(-.26, -.22, -.26))), (.12, dict(hip=(0, .03, .05), hipr=(4, 0, 0), spine=(-3, 0, 0), chest=(-8, 0, 0), head=(-6, 0, 0), hr=(.30, .22, .04), hl=(-.30, .16, .0), fr=(.11, -.10, .10), fl=(-.11, -.08, .11), pr=(-52, 0, 0), pl=(-46, 0, 0))), (.5, dict(hip=(0, .02, .02), hipr=(8, 0, 0), spine=(3, 0, 0), chest=(-2, 0, 0), hr=(.34, .16, -.05), hl=(-.34, .10, -.08), fr=(.11, .16, .38), fl=(-.10, -.20, .22), pr=(-20, 0, 0), pl=(-50, 0, 0)))]))
clip('fall', 1.2, lambda t: dict(hip=(0, 0, .0), hipr=(10+2*S(t/1.2), 2*S(t/.6), 0), spine=(4, 0, 0), chest=(-6, 0, 3*S(t/1.2)), head=(4, 0, 0), hr=(.42, .02+.05*S(t/.6), .02+.04*S(t/.6, 1, .2)), hl=(-.42, .04-.05*S(t/.6), .03+.04*S(t/.6, 1, .5)), er=(.3, -.6, -1), el=(-.3, -.6, -1), fr=(.14, .10+.03*S(t/1.2), .30), fl=(-.14, -.20, .24+.03*S(t/1.2)), pr=(-28, 0, 0), pl=(-48, 0, 0), cr=8, cl=8), True)
clip('land', .42, keys([(0, dict(hip=(0, 0, -.06), hipr=(6, 0, 0), hr=(.40, .05, -.04), hl=(-.40, .05, -.04), fr=(.14, .02, .085), fl=(-.14, -.06, .085))), (.10, dict(hip=(0, -.03, -.27), hipr=(20, 0, 0), spine=(14, 0, 0), chest=(8, 0, 0), head=(-26, 0, 0), hr=(.34, .12, -.22), hl=(-.34, .10, -.24))), (.42, REST)]))
clip('land_hero', 1.25, keys([(0, dict(hip=(0, .02, -.20), hipr=(18, 0, 0), hr=(.30, .20, .10), hl=(-.40, -.10, .06), fr=(.15, .16, .085), fl=(-.14, -.26, .12), pl=(-30, 0, 0))), (.09, dict(hip=(0, .05, -.50), hipr=(34, 0, 12), spine=(20, 0, 8), chest=(14, 4, 10), head=(-14, 0, -8), hr=(.10, .50, -.40), hl=(-.44, -.28, .02), er=(1, -.3, .2), el=(-.4, -.6, -.6), wr=(20, 0, 0), fr=(.17, .22, .085), fl=(-.15, -.34, .15), pl=(-62, 0, 10), tl=50, cr=90, cl=40, kl=(-.35, 1, -.3))), (.62, dict(hip=(0, .05, -.49), head=(-38, 0, -10), hl=(-.45, -.24, .04))), (1.25, mix(REST, heroic(0)))]), events=((.09, 'slam'),))
clip('slide', .8, lambda t: dict(hip=(0, -.14, -.60), hipr=(-34, 0, -8), spine=(6, 0, 4), chest=(16, 0, 8), head=(12, 0, 2), hr=(.38, -.20, -.32+.01*S(t/.4)), hl=(-.26, .26, -.04), er=(.6, -1, .3), fr=(.09, .62, .10), fl=(-.13, .14, .10), pr=(26, 0, 0), pl=(-20, 0, 10), kr=(.1, .5, 1), kl=(-.35, .8, 1), cr=10), True)
clip('dash', .36, keys([(0, dict(hip=(0, 0, -.10), hipr=(20, 0, 0), spine=(10, 0, 0), hr=(.24, -.10, -.18), hl=(-.24, .20, -.10))), (.08, dict(hip=(0, .06, -.16), hipr=(44, 0, 8), spine=(10, 0, 0), chest=(4, 0, 0), head=(-42, 0, -6), hr=(.28, -.34, -.16), hl=(-.28, -.30, -.18), fr=(.10, -.52, .30), fl=(-.10, -.12, .26), pr=(-70, 0, 0), pl=(-54, 0, 0))), (.36, dict(hip=(0, .04, -.10), hipr=(26, 0, 0), head=(-26, 0, 0), hr=(.26, -.20, -.20), hl=(-.26, -.10, -.18), fr=(.10, -.32, .16), fl=(-.10, .18, .10), pr=(-40, 0, 0), pl=(0, 0, 0)))]))
clip('roll', .62, lambda t: (lambda k, a: dict(hip=(0, .0, -.40*np.sin(np.pi*min(k*1.05, 1))**.6), hipr=(a, 0, 0), spine=(28*np.sin(np.pi*k), 0, 0), chest=(24*np.sin(np.pi*k), 0, 0), head=(26*np.sin(np.pi*k), 0, 0), hr=(.16, .28, -.14), hl=(-.16, .28, -.14), fr=tuple(H['hips']+(0, 0, -.40*np.sin(np.pi*k)**.6)+rot((-a, 0, 0))@np.array([.11, .22*np.sin(np.pi*k), -.90+.42*np.sin(np.pi*k)])), fl=tuple(H['hips']+(0, 0, -.40*np.sin(np.pi*k)**.6)+rot((-a, 0, 0))@np.array([-.11, .16*np.sin(np.pi*k), -.90+.44*np.sin(np.pi*k)])), pr=(-a, 0, 0), pl=(-a, 0, 0), kr=tuple(rot((-a, 0, 0))@Y), kl=tuple(rot((-a, 0, 0))@Y), cr=60, cl=60))(t/.62, 360*(t/.62)**1.0))
clip('wallrun', .5, lambda t: mix(gait(t/.5, 1.4, .24, .10, .03, 16, .26, 12, .8, .4), dict()), True, ((.02, 'step_r'), (.27, 'step_l')))
def climb(t): s = S(t/.9); c = np.cos(2*np.pi*t/.9); return dict(hip=(.02*s, -.02, -.10), hipr=(6, 3*s, 4*s), spine=(-4, 0, 0), chest=(-6, 0, -4*s), head=(-24, 0, 0), hr=(.20, .30, .30+.17*s), hl=(-.20, .30, .30-.17*s), er=(1, -.2, -.6), el=(-1, -.2, -.6), fr=(.15, .20, .36-.14*s), fl=(-.15, .20, .36+.14*s), pr=(20, 0, 0), pl=(20, 0, 0), kr=(.8, 1, .3), kl=(-.8, 1, .3), cr=55, cl=55)
clip('climb', .9, climb, True)
# ---------------------------------------------------------------- flight
def hover(t): b = S(t/3); s = S(t/6); return dict(hip=(.015*s, 0, .02*b), hipr=(-4+2*b, 1.5*s, 0), spine=(3, 0, 0), chest=(-4+b, 0, 2*s), head=(3, 0, 0), hr=(.36, .02, -.21+.02*b), hl=(-.36, .02, -.21+.02*b), er=(.6, -1, -.1), el=(-.6, -1, -.1), wr=(18, 0, -26), wl=(18, 0, 26), fr=(.10, .04+.02*s, .13+.02*b), fl=(-.12, -.16, .24+.02*b), pr=(-34, 0, 0), pl=(-50, 0, 0), cr=14, cl=14)
clip('hover', 6, hover, True)
def body_line(pitch, yr, yl, zr=0, zl=0):
    """Legs trailing behind a pitched torso, in model space."""
    R = rot((-pitch, 0, 0)); h = H['hips']; return dict(fr=tuple(h+R@np.array([.075, yr, -.90+zr])), fl=tuple(h+R@np.array([-.075, yl, -.90+zl])), pr=(-pitch-48, 0, 0), pl=(-pitch-52, 0, 0), kr=tuple(R@np.array([.1, 1, 0])), kl=tuple(R@np.array([-.1, 1, 0])))
def fly(t): s = S(t/1.6); return mix(dict(hipr=(58, 0, 2*s), spine=(-4, 0, 0), chest=(-6, 0, 0), neck=(-18, 0, 0), head=(-26, 0, 0), hr=(.30, -.10, -.24+.01*s), hl=(-.30, -.10, -.24-.01*s), er=(.8, -.8, .4), el=(-.8, -.8, .4), wr=(10, 0, -20), wl=(10, 0, 20), cr=16, cl=16), body_line(58, -.02+.03*s, -.10-.03*s, 0, .07))
def boost(t): s = S(t/.5); return mix(dict(hipr=(84, 0, 0), spine=(-3, 0, 0), chest=(-7, 0, 0), neck=(-26, 0, 0), head=(-34, 0, 0), hr=(.21, -.06+.006*s, -.33), hl=(-.21, -.06-.006*s, -.33), er=(.8, -.8, .4), el=(-.8, -.8, .4), cr=75, cl=75), body_line(84, .01*s, -.04-.01*s, 0, .03))
# hips pitch forward is a negative X rotation of the up axis towards +Y
clip('fly', 1.6, fly, True); clip('fly_boost', .5, boost, True)
clip('fly_brake', .7, keys([(0, fly(0)), (.18, dict(hip=(0, 0, 0), hipr=(-26, 0, 0), spine=(4, 0, 0), chest=(4, 0, 0), neck=(6, 0, 0), head=(12, 0, 0), hr=(.40, .26, -.02), hl=(-.40, .26, -.02), er=(.5, -.6, -1), el=(-.5, -.6, -1), wr=(-50, 0, 0), wl=(-50, 0, 0), fr=(.13, .46, .30), fl=(-.12, .30, .22), pr=(18, 0, 0), pl=(4, 0, 0), kr=(.1, 1, .4), kl=(-.1, 1, .4), cr=0, cl=0)), (.7, hover(0))]))
clip('dive', .8, lambda t: mix(dict(hipr=(128, 0, 0), spine=(-2, 0, 0), chest=(-4, 0, 0), neck=(-10, 0, 0), head=(-16, 0, 0), hr=(.20, -.05, -.33+.004*S(t/.4)), hl=(-.20, -.05, -.33), er=(.8, -.8, .4), el=(-.8, -.8, .4), cr=70, cl=70), body_line(128, .0, -.02, 0, .02)), True)
# ---------------------------------------------------------------- weapons and combat (upper body layers use these from the spine up)
AIM = dict(hip=(0, -.01, -.05), hipr=(3, 0, 24), spine=(3, 0, -4), chest=(2, 0, -6), neck=(0, 0, -6), head=(3, 7, -7), hr=(.115, .265, .175), hl=(-.075, .47, .150), er=(.55, -.35, -1), el=(-.75, -.1, -1), wr=(4, 0, 0), wl=(0, -50, 14), cr=72, cl=48, fr=(.17, -.13, .085), fl=(-.13, .17, .085), pr=(0, 0, -30), pl=(0, 0, 4), kr=(.4, 1, 0), kl=(-.2, 1, 0), clr=(0, 0, 8), cll=(0, 0, 10))
LOW = mix(AIM, dict(hr=(.17, .20, -.06), hl=(-.10, .30, -.02), chest=(2, 0, -2), head=(1, 0, -3)))
def breathe(p, amp=1, T=3.2):
    def f(t): b = S(t/T)*amp; q = dict(p); q['chest'] = tuple(np.array(q.get('chest', (0, 0, 0)))+(1.0*b, 0, 0)); q['hr'] = tuple(np.array(q['hr'])+(0, 0, .003*b)); q['hl'] = tuple(np.array(q['hl'])+(0, 0, .003*b)); q['hip'] = tuple(np.array(q.get('hip', (0, 0, 0)))+(0, 0, .004*b)); return q
    return f
clip('aim', 3.2, breathe(AIM), True); clip('ready', 3.2, breathe(LOW), True)
PIS = mix(AIM, dict(hr=(.055, .455, .165), hl=(.0, .44, .145), er=(.6, -.3, -1), el=(-.7, -.2, -1), wl=(0, -30, 20), head=(2, 2, -8), hipr=(3, 0, 12), chest=(2, 0, -2))); clip('aim_pistol', 3.2, breathe(PIS), True)
clip('reload', 1.5, keys([(0, AIM), (.18, mix(AIM, dict(hr=(.13, .25, .09), wr=(10, 22, 0), hl=(-.02, .33, .02), head=(14, 0, -8)))), (.42, dict(hl=(-.17, .05, -.26), cl=20)), (.62, dict(hl=(-.18, .03, -.28), cl=70)), (.86, dict(hl=(.0, .32, .01))), (.94, dict(hl=(.0, .32, .055), hr=(.13, .25, .105))), (1.14, dict(hl=(.07, .32, .14), cl=50)), (1.24, dict(hl=(.07, .22, .14), wr=(4, 10, 0))), (1.5, AIM)]), events=((.36, 'mag_out'), (.94, 'mag_in'), (1.22, 'rack')))
clip('inspect', 2.6, keys([(0, AIM), (.4, mix(AIM, dict(hr=(.10, .30, .08), wr=(0, -55, 18), hl=(-.05, .34, .02), head=(16, -6, -4)))), (1.2, dict(wr=(0, -70, 22), hl=(-.12, .30, .16), hr=(.08, .32, .10))), (1.7, dict(wr=(0, 48, -10), hr=(.10, .30, .12), hl=(-.10, .36, .06), head=(14, 6, -6))), (2.6, AIM)]))
clip('fire_kick', .22, keys([(0, AIM), (.04, mix(AIM, dict(hr=(.118, .235, .19), hl=(-.075, .44, .165), chest=(-2, 0, -8), clr=(0, 0, 0)))), (.22, AIM)]))
GR = dict(hip=(0, 0, -.07), hipr=(4, 0, 28), spine=(4, 0, -4), chest=(2, 0, -8), head=(-2, 0, -14), hr=(.24, .22, .0), hl=(-.24, .22, -.04), er=(.8, -.8, -.6), el=(-.8, -.8, -.6), fr=(.17, -.18, .085), fl=(-.14, .20, .085), pr=(-6, 0, -34), pl=(0, 0, 0), kr=(.4, 1, 0), kl=(-.2, 1, 0), cr=88, cl=70)
clip('melee_ready', 2.8, breathe(GR, 1.4, 2.8), True)
def sw(a, b, c, dur, hit, hs, **k): return clip(a, dur, keys([(0, GR), *b, (dur, mix(GR, c))]), events=((hit, 'hit'), (max(hit-.08, .01), 'swing')))
sw('melee_1', [(.10, mix(GR, dict(hipr=(2, 0, -22), spine=(0, 0, -14), chest=(-2, 0, -26), head=(0, 0, 40), hr=(.42, -.10, .26), wr=(-30, 0, -20), hl=(-.10, .34, .02)))), (.20, dict(hip=(0, .12, -.12), hipr=(8, 0, 34), spine=(8, 0, 16), chest=(8, 0, 30), head=(-6, 0, -50), hr=(-.10, .50, .04), wr=(20, 0, 30), hl=(-.34, -.06, -.02), fl=(-.14, .36, .085), fr=(.16, -.26, .11), pr=(-24, 0, -30))), (.34, dict(chest=(10, 0, 38), hr=(-.26, .34, -.10)))], {}, .56, .19, 0)
sw('melee_2', [(.10, mix(GR, dict(hipr=(6, 0, 40), chest=(6, 0, 34), head=(0, 0, -48), hr=(-.28, .26, -.10), wr=(20, 0, 40), hl=(-.30, .10, .0)))), (.21, dict(hip=(0, .14, -.10), hipr=(4, 0, -18), spine=(2, 0, -14), chest=(-4, -6, -30), head=(0, 0, 36), hr=(.50, .26, .24), wr=(-20, 0, -30), hl=(-.18, .30, -.12), fr=(.15, .20, .085), fl=(-.14, .02, .085), pr=(0, 0, -10))), (.36, dict(hr=(.46, .02, .32), chest=(-6, -6, -36)))], {}, .60, .20, 0)
sw('melee_3', [(.16, mix(GR, dict(hip=(0, -.02, -.02), hipr=(-6, 0, 10), spine=(-10, 0, 0), chest=(-20, 0, 0), head=(14, 0, 0), hr=(.12, -.10, .50), hl=(-.06, -.08, .50), er=(1, .3, .3), el=(-1, .3, .3), wr=(-40, 0, 0), wl=(-40, 0, 0)))), (.28, dict(hip=(0, .16, -.34), hipr=(26, 0, 0), spine=(18, 0, 0), chest=(16, 0, 0), head=(-34, 0, 0), hr=(.06, .52, -.22), hl=(-.05, .50, -.20), wr=(26, 0, 0), wl=(26, 0, 0), fl=(-.16, .40, .085), fr=(.16, -.28, .12), pr=(-34, 0, 0))), (.50, dict(hip=(0, .15, -.32)))], {}, .84, .27, 0)
clip('melee_spin', .7, keys([(0, GR), (.12, mix(GR, dict(hipr=(4, 0, -40), chest=(0, 0, -26), hr=(.44, -.06, .10), hl=(-.30, .20, .0)))), (.26, dict(hip=(0, .05, -.10), hipr=(6, 0, 140), chest=(0, 0, 10), head=(0, 0, 10), hr=(.48, .22, .06), hl=(-.46, .0, .0), fr=(-.13, -.10, .16), fl=(.13, .10, .085), pr=(0, 0, 140), pl=(0, 0, 140), kr=(-.6, -.8, 0), kl=(-.6, -.8, 0))), (.44, dict(hipr=(6, 0, 320), chest=(0, 0, 22), fr=(.16, -.16, .085), fl=(-.15, .20, .085), pr=(0, 0, 325), pl=(0, 0, 360), kr=(.4, 1, 0), kl=(-.2, 1, 0), hr=(.20, .46, .02))), (.7, mix(GR, dict(hipr=(4, 0, 388), pr=(-6, 0, 326), pl=(0, 0, 360))))]), events=((.2, 'swing'), (.27, 'hit'), (.40, 'hit')))
clip('air_slam', .9, keys([(0, mix(REST, dict(hipr=(0, 0, 0)))), (.22, dict(hip=(0, 0, .05), hipr=(-18, 0, 0), spine=(-12, 0, 0), chest=(-20, 0, 0), head=(20, 0, 0), hr=(.08, -.12, .52), hl=(-.08, -.12, .52), er=(1, .2, .3), el=(-1, .2, .3), fr=(.13, -.36, .42), fl=(-.13, -.34, .40), pr=(-60, 0, 0), pl=(-60, 0, 0), cr=90, cl=90)), (.42, dict(hipr=(36, 0, 0), spine=(20, 0, 0), chest=(16, 0, 0), head=(-34, 0, 0), hr=(.07, .50, -.16), hl=(-.07, .50, -.16), fr=(.13, .10, .34), fl=(-.13, -.10, .32))), (.9, dict())]), events=((.40, 'swing'),))
clip('block', 1.6, breathe(mix(GR, dict(hip=(0, -.05, -.12), hr=(.12, .34, .16), hl=(-.04, .36, .06), er=(1, -.2, -.6), el=(-1, -.2, -.4), wr=(0, 0, 40), chest=(8, 0, -4), head=(4, 0, -14))), .6, 1.6), True)
clip('parry', .4, keys([(0, GR), (.07, mix(GR, dict(hr=(.34, .36, .28), hl=(-.26, .24, .08), chest=(-6, 0, -24), hipr=(2, 0, 6), head=(0, 0, 8)))), (.4, GR)]))
clip('throw', .62, keys([(0, GR), (.16, mix(GR, dict(hipr=(0, 0, -34), chest=(-4, 0, -34), head=(0, 0, 58), hr=(.40, -.24, .22), hl=(-.20, .40, .14)))), (.27, dict(hip=(0, .12, -.08), hipr=(8, 0, 30), chest=(10, 0, 32), head=(-4, 0, -50), hr=(.14, .58, .20), hl=(-.36, -.08, -.08), cr=6)), (.62, mix(GR, dict(cr=30)))]), events=((.25, 'release'),))
clip('cast', 1.2, lambda t: dict(hip=(0, -.04, -.12), hipr=(6, 0, 0), spine=(4, 0, 0), chest=(2+.8*S(t/.12), 0, 0), head=(-4, 0, 0), hr=(.085, .50+.004*S(t/.07), .10), hl=(-.085, .50, .10), er=(1, -.2, -.5), el=(-1, -.2, -.5), wr=(-72, 0, 0), wl=(-72, 0, 0), cr=6, cl=6, fr=(.18, -.20, .085), fl=(-.18, .10, .085), pr=(-8, 0, -24), pl=(0, 0, 14), kr=(.5, 1, 0), kl=(-.4, 1, 0)), True)
clip('cast_one', .5, keys([(0, REST), (.10, dict(hipr=(4, 0, -16), chest=(2, 0, -16), head=(0, 0, 26), hl=(-.12, .54, .18), el=(-1, -.2, -.6), wl=(-70, 0, 0), cl=4, hr=(.28, -.08, -.18))), (.30, dict(hl=(-.12, .50, .20))), (.5, REST)]), events=((.10, 'release'),))
def charge(t): k = min(t/1.6, 1); q = 1.4*S(t/.09)*k; return dict(hip=(0, 0, .10*k), hipr=(-6*k, 0, 0), spine=(-8*k, 0, 0), chest=(-18*k+q*.4, 0, 0), neck=(-6*k, 0, 0), head=(-16*k+10*(1-k), 0, q*.4), hr=(.30+.12*k, .06-.10*k, -.24+.10*k), hl=(-.30-.12*k, .06-.10*k, -.24+.10*k), er=(.6, -1, .1), el=(-.6, -1, .1), wr=(-10, 0, -30*k), wl=(-10, 0, 30*k), cr=60-50*k, cl=60-50*k, fr=(.13, -.04, .085+.13*k), fl=(-.13, -.12, .085+.18*k), pr=(-38*k, 0, 0), pl=(-46*k, 0, 0))
clip('ultimate_charge', 2.4, charge)
clip('ultimate_release', 1.4, keys([(0, charge(2.4)), (.14, dict(hip=(0, 0, .16), chest=(10, 0, 0), spine=(8, 0, 0), head=(-16, 0, 0), hr=(.12, .36, .12), hl=(-.12, .36, .12), cr=95, cl=95)), (.26, dict(hip=(0, 0, .20), hipr=(-10, 0, 0), spine=(-10, 0, 0), chest=(-26, 0, 0), head=(-20, 0, 0), hr=(.52, .06, .18), hl=(-.52, .06, .18), wr=(0, 0, -40), wl=(0, 0, 40), cr=0, cl=0)), (.95, dict(hip=(0, 0, .16), hr=(.50, .04, .14), hl=(-.50, .04, .14))), (1.4, hover(0))]), events=((.24, 'release'),))
# ---------------------------------------------------------------- transformations
clip('suit_on', 3.2, keys([(0, REST), (.25, dict(hip=(0, 0, -.05), chest=(6, 0, 0), head=(16, 0, 0), hr=(.05, .26, .11), hl=(-.20, .16, -.12), er=(1, -.2, -.4), el=(-1, -.4, -.2), cr=20)), (.50, dict(hr=(.03, .165, .115), chest=(3, 0, 0))), (.78, dict(hip=(0, 0, -.03), hipr=(-2, 0, 0), spine=(-6, 0, 0), chest=(-14, 0, 0), head=(-10, 0, 0), hr=(.44, .06, -.02), hl=(-.44, .06, -.02), er=(.5, -1, -.6), el=(-.5, -1, -.6), wr=(0, -50, 0), wl=(0, 50, 0), cr=6, cl=6, fr=(.17, -.05, .085), fl=(-.17, .02, .085), pr=(0, 0, -16), pl=(0, 0, 14))), (1.35, dict(chest=(-10, 0, 0), hr=(.40, .20, .03), hl=(-.40, .18, .02), wr=(0, 40, 0), wl=(0, -40, 0), head=(14, 0, 14))), (1.85, dict(chest=(-6, 0, 0), hr=(.34, .16, -.16), hl=(-.34, .16, -.16), wr=(0, 0, 0), wl=(0, 0, 0), cr=88, cl=88, head=(6, 0, -8))), (2.30, dict(head=(12, 0, 0), chest=(4, 0, 0), hip=(0, 0, -.07))), (2.62, dict(head=(-10, 0, 0), chest=(-8, 0, 0), spine=(-3, 0, 0), hip=(0, 0, -.02), hr=(.33, .0, -.24), hl=(-.33, .0, -.24))), (3.2, heroic(0))]), events=((.5, 'core'), (2.36, 'helmet'), (2.62, 'ignite')))
clip('overdrive', 2.2, keys([(0, heroic(0)), (.35, dict(hip=(0, -.02, -.30), hipr=(20, 0, 0), spine=(16, 0, 0), chest=(16, 0, 0), head=(-10, 0, 0), hr=(.14, .26, -.10), hl=(-.14, .26, -.10), er=(1, -.4, 0), el=(-1, -.4, 0), cr=95, cl=95, fr=(.20, -.08, .085), fl=(-.20, .06, .085))), (.95, dict(hip=(0, -.02, -.31), chest=(18, 0, 0))), (1.15, dict(hip=(0, 0, -.06), hipr=(-4, 0, 0), spine=(-8, 0, 0), chest=(-20, 0, 0), head=(-14, 0, 0), hr=(.50, -.06, -.02), hl=(-.50, -.06, -.02), er=(.4, -1, -.4), el=(-.4, -1, -.4))), (1.6, dict(hr=(.48, -.04, -.04), hl=(-.48, -.04, -.04))), (2.2, heroic(0))]), events=((1.1, 'ignite'),))
def asc(t):
    k = np.clip(t/1.2, 0, 1); k = k*k*(3-2*k); e = np.clip((t-1.9)/.25, 0, 1); q = 1.2*S(t/.08)*k*(1-e); return dict(hip=(0, 0, .22*k+.04*S(t/2)), hipr=(-10*k+6*e, 0, 0), spine=(18*k*(1-e)-10*e, 0, 0), chest=(26*k*(1-e)-20*e+q, 0, 0), head=(34*k*(1-e)-16*e, 0, q), hr=(.24-.10*k*(1-e)+.26*e, .03+.22*k*(1-e), -.31+.18*k*(1-e)+.30*e), hl=(-.24+.10*k*(1-e)-.26*e, .03+.22*k*(1-e), -.31+.18*k*(1-e)+.30*e), er=(.8, -.8, -.4), el=(-.8, -.8, -.4), cr=90*(1-e), cl=90*(1-e), fr=(.11, -.02+.24*k*(1-e)-.10*e, .085+.42*k*(1-e)+.22*e), fl=(-.11, -.02+.18*k*(1-e)-.18*e, .085+.36*k*(1-e)+.26*e), pr=(-40*k, 0, 0), pl=(-48*k, 0, 0))
clip('ascend', 3.0, asc, events=((1.95, 'ignite'),))
clip('ascend_idle', 4, lambda t: mix(hover(t*1.5), dict(chest=(-10+1.5*S(t/2), 0, 0), hr=(.42, .06, -.10+.02*S(t/4)), hl=(-.42, .06, -.10+.02*S(t/4)), wr=(-30, 0, -40), wl=(-30, 0, 40), fr=(.08, .02, .12+.02*S(t/4)), fl=(-.10, .14, .42+.02*S(t/4)), kl=(-.3, 1, .2))), True)
# ---------------------------------------------------------------- reactions, seats, people
clip('hit', .34, keys([(0, REST), (.06, dict(hip=(0, -.05, -.05), spine=(-8, 0, 10), chest=(-14, 0, 14), head=(16, 0, -10), hr=(.34, .16, -.12), hl=(-.34, .10, -.16))), (.34, REST)]))
clip('death', 1.5, keys([(0, REST), (.16, dict(hip=(0, -.08, -.08), chest=(-20, 0, 12), head=(-18, 0, 0), hr=(.42, .10, .02), hl=(-.42, .10, .0))), (.55, dict(hip=(0, -.05, -.46), hipr=(4, 0, 10), spine=(14, 0, 0), chest=(20, 0, 0), head=(26, 0, 0), hr=(.28, .14, -.34), hl=(-.28, .14, -.34), fr=(.14, -.34, .12), fl=(-.14, -.38, .12), pr=(-70, 0, 0), pl=(-70, 0, 0))), (1.0, dict(hip=(0, .30, -.84), hipr=(-82, 0, 14), spine=(-4, 0, 0), chest=(-4, 0, 4), head=(6, 0, 50), hr=(.36, .10, .22), hl=(-.30, .06, -.24), fr=(.20, -.56, .09), fl=(-.10, -.60, .09), pr=(-80, 0, 0), pl=(-80, 0, 0), kr=(.5, 0, -1), kl=(-.3, 0, -1))), (1.5, dict(hip=(0, .32, -.87)))]))
clip('drive', 2, lambda t: dict(hip=(0, 0, -.55), hipr=(-16, 0, 0), spine=(4, 0, 0), chest=(4+.4*S(t/2), 0, 0), head=(6, 0, 0), hr=(.17, .42, .0), hl=(-.17, .42, .0), er=(.7, -.2, -1), el=(-.7, -.2, -1), cr=80, cl=80, fr=(.12, .72, .30), fl=(-.12, .70, .30), pr=(26, 0, 0), pl=(26, 0, 0), kr=(.2, .4, 1), kl=(-.2, .4, 1)), True)
clip('board', 2, lambda t: dict(hip=(.02*S(t/2), 0, -.20+.01*S(t/1)), hipr=(8, 0, -62), spine=(8, 0, 10), chest=(6, 0, 16), head=(-10, 0, 34), hr=(.44, -.10, -.02+.03*S(t/2)), hl=(-.44, .06, .02-.03*S(t/2)), er=(.3, -.6, -1), el=(-.3, -.6, -1), fr=(.05, -.30, .085), fl=(-.05, .32, .085), pr=(0, 0, -70), pl=(0, 0, -58), kr=(1, .5, 0), kl=(1, .5, 0), cr=20, cl=20), True)
clip('talk', 4, lambda t: mix(idle(t*2), dict(hr=(.17+.03*S(t/2), .30+.03*S(t/1.33), -.06+.05*S(t/1.33)), er=(.8, -.8, -.6), wr=(0, 60+14*S(t/1), 0), head=(2*S(t/1.33), 2*S(t/4), 6*S(t/4)), hl=(-.20, .16, -.20+.02*S(t/2)), el=(-.8, -1, -.2), cr=12)), True)
clip('wave', 1.8, lambda t: (lambda k: mix(idle(t), dict(hr=(.25+(.09+.06*S(t/.45))*k, .03+.10*k, -.31+.72*k), er=(.8, -.4, -1), wr=(0, 0, -14*S(t/.45)*k), cr=25-20*k, head=(-4*k, -4*k, -6*k))))(np.clip(min(t/.3, (1.8-t)/.35), 0, 1)))
clip('salute', 1.6, keys([(0, REST), (.28, dict(hr=(.155, .115, .405), er=(1, -.1, -.2), wr=(14, 0, 24), cr=4, chest=(-6, 0, 0), head=(-4, 0, 0))), (1.15, dict()), (1.6, REST)]))
clip('cheer', 1.6, lambda t: (lambda j: dict(hip=(0, 0, -.06+.10*j), chest=(-10, 0, 0), head=(-14, 0, 0), hr=(.26, .06, .46+.05*j), hl=(-.26, .06, .44+.05*j), er=(1, -.2, -.4), el=(-1, -.2, -.4), cr=90, cl=90, fr=(.13, -.03, .085+.09*max(j, 0)), fl=(-.13, -.02, .085+.09*max(j, 0)), pr=(-30*max(j, 0), 0, 0), pl=(-30*max(j, 0), 0, 0)))(S(t/.8)), True)
clip('dance', 1.9, lambda t: (lambda s, c: dict(hip=(.05*s, 0, -.07+.03*c), hipr=(4, 6*s, 14*s), spine=(0, -6*s, -8*s), chest=(2, -5*s, -12*s), head=(3*c, 4*s, 10*s), hr=(.26+.05*s, .24+.05*c, .02+.10*s), hl=(-.26+.05*s, .24-.05*c, .02-.10*s), er=(1, -.5, -.6), el=(-1, -.5, -.6), cr=60, cl=60, fr=(.16, -.03, .085+.05*max(s, 0)), fl=(-.16, -.0, .085+.05*max(-s, 0)), pr=(-20*max(s, 0), 0, -18), pl=(-20*max(-s, 0), 0, 18), kr=(.5, 1, 0), kl=(-.5, 1, 0)))(S(t/.95), S(t/.475)), True)
clip('sit', 4, lambda t: dict(hip=(0, -.10, -.50), hipr=(-4, 0, 0), spine=(4, 0, 0), chest=(4+S(t/4), 0, 0), head=(-2, 0, 8*S(t/4)), hr=(.16, .30, -.36), hl=(-.16, .30, -.36), fr=(.13, .40, .085), fl=(-.13, .36, .085), kr=(.15, 1, .4), kl=(-.15, 1, .4)), True)

def bake():
    names = [b[0] for b in BONES]; par = {b[0]: b[1] for b in BONES}; out = []; data = []; off = 0
    for c in CLIPS:
        n = max(int(round(c['dur']*FPS)), 1)+1; fr = []; prev = None
        for i in range(n):
            t = c['dur']*i/(n-1); R, P = solve(c['fn'](t % c['dur'] if c['loop'] else t)); row = list(P['hips']-H['hips']); qs = []
            for b in names: q = quat(R[par[b]].T@R[b] if par[b] else R[b]); qs.append(q)
            qs = np.array(qs)
            if prev is not None: qs *= np.where((qs*prev).sum(1, keepdims=True) < 0, -1, 1)
            prev = qs; u = np.stack([-qs[:, 1], -qs[:, 3], -qs[:, 2], qs[:, 0]], 1); fr.append(np.concatenate([[row[0], row[2], row[1]], u.ravel()]))
        a = np.array(fr, np.float32); assert np.isfinite(a).all(), c['name']; data.append(a); out.append(dict(name=c['name'], frames=n, fps=(n-1)/c['dur'], loop=c['loop'], speed=c['speed'], offset=off, events=[dict(t=float(e[0]), name=e[1]) for e in c['events']])); off += a.size
    h = json.dumps(dict(version=1, bones=names, stride=3+4*len(names), clips=out), separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Unity/Assets/Nexus/Resources/Anims'); os.makedirs(p, exist_ok=True); p += '/heroes.bytes'
    with open(p, 'wb') as f: f.write(b'NXA1'+struct.pack('<I', len(h))+h); [f.write(a.astype('<f4').tobytes()) for a in data]
    print(len(CLIPS), 'clips', off*4//1024, 'KiB')

def sheet(names, path, model='halcyon', n=5, yaw=40, hide=()):
    """Contact sheet: every row a clip, columns are moments."""
    import nx, suits; nx.reset(); suits.Q = .10; s = getattr(suits, model)(); src = [(o['ob'], s.w.get(o['name']), o['name']) for o in s.m.nodes if o['ob'] and 'weapon_' not in o['name'] and not any(h in o['name'] for h in hide)]
    bpy = nx.bpy; clips = {c['name']: c for c in CLIPS}; made = []
    for r, nm in enumerate(names):
        c = clips[nm]
        for k in range(n):
            R, P = solve(c['fn'](c['dur']*k/(n if c['loop'] else n-1)))
            for ob, w, name in src:
                me = ob.data.copy(); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float)
                if w is None: b = name.split('__')[0]; o = (v-H[b])@R[b].T+P[b]
                else:
                    o = np.zeros_like(v)
                    for j in range(4):
                        for b in np.unique(w[0][:, j]): m = (w[0][:, j] == b); bn = BONES[b][0]; o[m] += w[1][m, j:j+1]*((v[m]-H[bn])@R[bn].T+P[bn])
                o = o@rot((0, 0, -yaw)).T*1.0+np.array([k*1.15, 0, -r*2.15]); me.vertices.foreach_set('co', o.astype(np.float32).ravel())
                if 'sdf_normal' in me.attributes: me.attributes.remove(me.attributes['sdf_normal'])
                x = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(x); me.update(); me.normals_split_custom_set([(0, 0, 0)]*len(me.loops)); me.shade_smooth()
    for ob, _, _ in src: bpy.data.objects.remove(ob)
    W_, H_ = n*1.15, len(names)*2.15; cx, cz = (n-1)*1.15/2, 1.0-(len(names)-1)*2.15/2; f = 5
    nx.preview('', target=(cx, 0, cz), dist=max(W_, H_)*3, yaw=0, pitch=0, size=(int(130*W_), int(130*H_)), lens=36*2.95, samples=6, ground=False, path=path)
import anim_combat; anim_combat.add(sys.modules[__name__])
if __name__ == '__main__':
    bake()
    if len(sys.argv) > 1: sheet(sys.argv[2].split(','), sys.argv[1], n=int(sys.argv[3]) if len(sys.argv) > 3 else 5)
