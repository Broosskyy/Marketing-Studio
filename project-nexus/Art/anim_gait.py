"""Steps of every body family: walk, run, sprint and sneak in four directions, standing, and what the body does in the air.

One function draws a whole step cycle from numbers (`KIND`), a family changes the numbers (`FAMILY`). The path of the foot is written into the clip as well
(`foot`), so the game can stretch the same step to any speed, direction and leg length while the foot stays where it was put down. Units: metres, degrees,
seconds. Phase 0 is the moment the right foot lands. x right, y forward, z up, angles as in anim.py."""
import numpy as np
from types import SimpleNamespace as NS
from scipy.interpolate import PchipInterpolator

ANKLE, BALL, BALL_UP, HEEL = .085, .127, .028, -.050     # ankle height, toe joint ahead of the ankle and above the ground, heel behind the ankle
ST, SW = 17, 25                                          # samples of the foot path on the ground and in the air
DIR = dict(f=(0, 1), b=(0, -1), r=(1, 0), l=(-1, 0))


def clear(k, pitch):
    """Height a swinging foot needs so that the tip of the toes stays above the ground (the same rule as Clear in RigFeet.cs)."""
    a = np.radians(max(0, -pitch)*(1-min(1, max(0, 1-k*4, k*4-3))))
    return .066*np.sin(a)-BALL_UP*(1-np.cos(a))+.018*min(1, 14*k, 7*(1-k))


def curve(*pts):
    k, v = zip(*pts)
    return PchipInterpolator(k, v)


def ankle(pitch):
    """Where the ankle is, seen from the flat footprint: the foot rolls over the heel (toes up) or over the ball (heel up). Returns along, up."""
    a = np.radians(abs(pitch)); c, s = np.cos(a), np.sin(a)
    if pitch < 0: return BALL-BALL*c+(ANKLE-BALL_UP)*s, BALL_UP+BALL*s+(ANKLE-BALL_UP)*c
    return HEEL-HEEL*c-ANKLE*s, ANKLE*c-HEEL*s


# ---------------------------------------------------------------- numbers of a step
# v speed the clip is drawn for, cad steps per minute, duty share of the cycle a foot is on the ground, lead share of the way on the ground that lies ahead of the hip
# w half distance of the feet, toe outward turn, low hip drop, bob, sway (to the standing leg), dip (free side of the pelvis sinks), hip and rib turn, lean, nod
# arm: am mean and aa swing of the upper arm, be mean and ba swing of the elbow, ga away from the body, io forearm inwards, curl of the fingers
# foot: strike, off (leaving the ground), kick (furthest heel up), lift height in the air, out sideways bow, knee outward
KIND = dict(
    walk=dict(v=1.4, cad=113, duty=.62, lead=.38, w=.078, toe=6, low=.030, bob=.017, sway=.022, dip=4, hip=4.5, rib=6.5, lean=3, nod=.8, am=-5, aa=19, be=24, ba=11, ga=8, io=14, curl=34, strike=17, off=-57, kick=-64, lift=.028, out=.012, knee=.10),
    run=dict(v=5.2, cad=178, duty=.275, lead=.35, w=.050, toe=5, low=.078, bob=.034, sway=.010, dip=3.5, hip=8, rib=14, lean=10, nod=1.6, am=-17, aa=35, be=86, ba=13, ga=13, io=24, curl=62, strike=5, off=-66, kick=-102, lift=.26, out=.02, knee=.06),
    sprint=dict(v=8.6, cad=214, duty=.225, lead=.36, w=.040, toe=3, low=.088, bob=.028, sway=.006, dip=3, hip=10, rib=17, lean=17, nod=1.5, am=-10, aa=54, be=90, ba=20, ga=13, io=20, curl=70, strike=-4, off=-70, kick=-112, lift=.40, out=.02, knee=.04),
    crouch=dict(v=2.4, cad=168, duty=.48, lead=.44, w=.110, toe=12, low=.250, bob=.012, sway=.022, dip=2, hip=7, rib=7, lean=30, nod=1, am=10, aa=16, be=72, ba=6, ga=20, io=30, curl=46, strike=4, off=-46, kick=-58, lift=.085, out=.03, knee=.30),
)
# How the numbers change when the step goes backwards or sideways.
BACK = dict(walk=dict(v=1.2, lead=.46, lean=0, hip=3, rib=4, aa=11, strike=-24, off=8, kick=-20, lift=.05, low=.040),
            run=dict(v=3.6, cad=172, duty=.34, lead=.46, low=.100, lean=4, hip=5, rib=8, aa=16, am=-4, be=72, strike=-30, off=4, kick=-42, lift=.13, bob=.022),
            crouch=dict(v=2.0, lead=.50, strike=-22, off=4, kick=-30, lift=.07, lean=24))
SIDE = dict(walk=dict(v=1.2, cad=122, lead=.50, w=.120, hip=0, rib=1.5, aa=5, am=2, ga=15, be=34, strike=-6, off=-34, kick=-38, lift=.045, low=.045, sway=.0, dip=2.5, knee=.2),
            run=dict(v=3.4, cad=186, duty=.36, lead=.50, w=.130, hip=0, rib=3, aa=9, am=0, ga=24, be=76, lean=7, strike=-14, off=-44, kick=-50, lift=.11, low=.105, bob=.024, sway=.0, dip=3, knee=.25),
            crouch=dict(v=2.0, lead=.50, w=.150, hip=0, rib=2, strike=-8, off=-34, kick=-40, lift=.07, lean=24))

# A family multiplies (a number) or replaces (a tuple with one entry) values. `all` counts for every kind of step.
FAMILY = {
    '': {},
    # Juno: on the balls of the feet, quick arms close to the body, a little bounce
    '_light': dict(all=dict(bob=1.18, aa=1.12, rib=1.1, toe=.6, w=.9, sway=.8), walk=dict(strike=.75, off=1.04, cad=(118,), lean=(2.5,), be=1.2, io=1.2), run=dict(cad=(184,), duty=.94, strike=(-3,), kick=1.04, lift=1.12, lean=(9,), be=1.06, ga=.8), sprint=dict(cad=(220,), lift=1.06, lean=(15,), aa=1.05), crouch=dict(low=.92, aa=1.2)),
    # HALCYON: long, springy, upright, arms swept slightly back as if about to lift off
    '_grace': dict(all=dict(bob=1.3, sway=.5, dip=.8, hip=1.15, w=.7, toe=.4, rib=.8), walk=dict(v=(1.6,), cad=(108,), strike=.7, off=1.08, lean=(0,), am=(-9,), aa=.85, ga=1.35, be=.85, lift=1.3), run=dict(v=(6.6,), cad=(176,), duty=.88, lead=(.33,), lean=(8,), am=(-26,), aa=.86, ga=1.3, be=.82, kick=1.02, lift=1.1, strike=(-8,), curl=.6), sprint=dict(v=(12.5,), cad=(212,), duty=.8, lean=(22,), am=(-34,), aa=.62, ga=1.5, be=.72, strike=(-12,), curl=.6, lift=1.0), crouch=dict(low=.95)),
    # BASALT: wide, over the heel, the trunk swings against the legs, arms carried away from the plates
    '_heavy': dict(all=dict(w=1.75, toe=2.4, sway=2.3, dip=1.35, hip=1.5, rib=1.5, ga=2.2, curl=1.5, knee=2.2, bob=1.2, out=2), walk=dict(cad=(92,), duty=1.05, low=1.7, strike=1.15, off=.72, kick=.72, lean=(5,), aa=.95, be=1.7, io=1.8, nod=2.4), run=dict(v=(5.6,), cad=(148,), duty=1.06, low=1.35, strike=(12,), off=.86, kick=.74, lift=.72, lean=(13,), aa=.95, ga=2.0, be=.98, io=1.3, nod=2.4), sprint=dict(v=(10.4,), cad=(178,), low=1.35, strike=(6,), kick=.8, lift=.72, lean=(23,), aa=.78, ga=1.9, nod=2.4), crouch=dict(low=.9, w=1.2, ga=1.2, sway=1.4)),
    # big people without machines: shoulders lead, feet apart
    '_fighter': dict(all=dict(w=1.35, toe=1.6, sway=1.5, rib=1.35, ga=1.7, curl=1.4, knee=1.4), walk=dict(cad=(106,), be=1.3, lean=(4,), io=1.5), run=dict(cad=(168,), kick=.88, lift=.85, lean=(12,), ga=1.4)),
    # low and loose, hardly any heel
    '_acrobat': dict(all=dict(bob=1.1, toe=.5, w=.7, hip=1.3, aa=1.1), walk=dict(low=1.7, strike=(-4,), off=1.05, lift=1.6, ga=1.6, be=1.4, lean=(5,)), run=dict(cad=(190,), low=1.15, strike=(-14,), lift=1.2, kick=1.06, lean=(13,), ga=1.35), sprint=dict(cad=(226,), lean=(24,), ga=1.4), crouch=dict(low=1.1, lean=(36,))),
    # speed first: the trunk far ahead, arms trail behind
    '_swift': dict(all=dict(w=.6, toe=.2, sway=.4, bob=.7), walk=dict(cad=(126,), lean=(7,), strike=.5), run=dict(cad=(204,), duty=.9, lean=(20,), strike=(-14,), lift=1.1), sprint=dict(v=(14.0,), cad=(262,), duty=.78, lean=(36,), am=(-58,), aa=.18, be=.3, ga=1.7, io=(0,), curl=.3, lift=.95, strike=(-16,), rib=.4)),
    # machine: level pelvis, stiff trunk, flat feet, short arms
    '_robot': dict(all=dict(sway=.5, dip=0, hip=.25, rib=.2, nod=0, bob=.6, toe=.2, w=1.25, out=0), walk=dict(cad=(100,), low=1.5, strike=(3,), off=(-16,), kick=(-14,), lift=2.6, aa=.75, am=(0,), be=(68,), ba=0, io=0, ga=1.3, lean=(0,)), run=dict(cad=(170,), low=1.15, strike=(0,), off=(-34,), kick=(-46,), lift=.62, aa=.62, am=(0,), be=(92,), ba=0, io=0, lean=(7,)), sprint=dict(off=(-44,), kick=(-62,), lift=.6, aa=.6, ba=0, io=0), crouch=dict(lean=(18,))),
    # robes and staffs: quiet shoulders, hands in front, a gliding step
    '_mage': dict(all=dict(bob=.55, sway=.7, rib=.5, aa=.45, toe=1.2, w=.9), walk=dict(cad=(100,), lean=(-1,), be=(64,), am=(8,), io=(38,), ga=1.3, lift=.8, strike=.7), run=dict(cad=(172,), lean=(6,), be=.8, kick=.8, lift=.75)),
    # plate armour: over the heel, upright, the left arm ready for the shield
    '_knight': dict(all=dict(w=1.3, toe=1.7, sway=1.4, hip=1.2, bob=1.05, ga=1.5, curl=1.6), walk=dict(cad=(102,), low=1.2, strike=1.1, off=.85, lean=(1,), be=1.7, aa=.85, nod=1.5), run=dict(cad=(162,), low=1.15, strike=(12,), off=.9, kick=.8, lift=.78, lean=(9,), nod=1.6)),
    # stone: the load wanders from side to side, arms hang and follow late
    '_golem': dict(all=dict(w=2.3, toe=3, sway=4.2, dip=(-7,), hip=2.2, rib=1.6, ga=2.6, knee=3, out=4, late=(.10,)), walk=dict(cad=(74,), duty=1.08, low=2.2, strike=(4,), off=.45, kick=.4, lift=3.2, lean=(9,), aa=.9, be=.9, nod=3.5), run=dict(cad=(128,), low=1.5, strike=(8,), off=.7, kick=.55, lift=.6, lean=(18,), aa=.8, be=.45, ga=2, nod=3), crouch=dict(low=.8)),
    # not quite of this world: slow arms, long pauses in the air
    '_mystic': dict(all=dict(bob=.8, hip=1.4, sway=1.1, rib=.6, late=(.06,), ga=1.6, w=.6, toe=.2), walk=dict(cad=(94,), strike=(-10,), off=1.1, lift=2.2, lean=(-2,), am=(-10,), aa=.7, be=.7, curl=.3), run=dict(cad=(162,), strike=(-14,), lift=1.05, lean=(12,), am=(-32,), aa=.6, be=.45, ga=1.8, curl=.3)),
}


def numbers(kind, d, fam):
    p = dict(KIND[kind], late=0)
    if d == 'b': p.update(BACK[kind])
    if d in 'lr': p.update(SIDE[kind])
    f = FAMILY[fam]
    for part in (f.get('all', {}), f.get(kind, {})):
        for k, v in part.items():
            if not isinstance(v, tuple): p[k] *= v
            elif d == 'f' or k in ('late', 'dip'): p[k] = v[0]
            elif k == 'cad': p[k] *= v[0]/KIND[kind][k]
    # Wide arms of a heavy body on top of the wide arms of a sidestep would end level with the shoulders.
    if p['ga'] > 24: p['ga'] = 24+(p['ga']-24)*.25
    return NS(**p)


def path(kind, d, p):
    """Curves of a foot: pitch on the ground, then pitch, height and sideways bow in the air."""
    if d == 'b':
        on = curve((0, p.strike), (.22, -3), (.36, 0), (.82, 0), (1, p.off))
        air = curve((0, p.off), (.25, p.kick*.5), (.5, p.kick), (.8, p.kick*.8), (1, p.strike))
    elif d in 'lr':
        on = curve((0, p.strike), (.18, 0), (.60, 0), (1, p.off))
        air = curve((0, p.off), (.18, p.kick), (.5, p.kick*.55), (.8, -4), (1, p.strike))
    elif kind == 'walk':
        on = curve((0, p.strike), (.11, 0), (.52, 0), (.78, p.off*.26), (1, p.off))
        air = curve((0, p.off), (.12, p.kick), (.40, p.kick*.50), (.62, min(p.strike*.1, 0)-2), (.82, p.strike*.7), (1, p.strike))
    else:
        on = curve((0, p.strike), (.13, 0), (.42, 0), (.74, p.off*.42), (1, p.off))
        air = curve((0, p.off), (.27, p.kick), (.50, p.kick*.62), (.72, p.kick*.17), (.88, min(p.strike, 0)*.4), (1, p.strike))
    if kind == 'walk' or d != 'f': up = curve((0, 0), (.14, p.lift*.35), (.42, p.lift), (.62, p.lift*.95), (.84, p.lift*.62), (1, 0))
    else: up = curve((0, 0), (.14, p.lift*.36), (.34, p.lift), (.50, p.lift*.88), (.70, p.lift*.50), (.88, p.lift*.16), (1, 0))
    return NS(on=on, air=air, up=up, out=lambda k: p.out*np.sin(np.pi*k)**2)


def arm(H, al, be, ga, io):
    """Upper arm swung forward by al and away from the body by ga, elbow bent by be, forearm turned inwards by io. Returns hand and elbow direction in chest space for the right side."""
    al, be, ga, io = np.radians([al, be, ga, io]); u = np.array([np.sin(ga), np.sin(al)*np.cos(ga), -np.cos(al)*np.cos(ga)])
    w = np.array([-np.sin(io), np.cos(io)*np.cos(al), np.cos(io)*np.sin(al)]); w -= u*(w@u); w /= np.linalg.norm(w)
    s = H['arm_r']-H['chest']; l1 = np.linalg.norm(H['fore_r']-H['arm_r']); l2 = np.linalg.norm(H['hand_r']-H['fore_r'])
    return s+u*l1+(u*np.cos(be)+w*np.sin(be))*l2, u*.35-w


def cycle(A, kind, d, p):
    """Pose at a phase 0..1 of a steady step at the speed the clip is drawn for."""
    T = 120/p.cad; way = np.array(DIR[d], float); F = path(kind, d, p); travel = p.v*T*p.duty; side = np.array([way[1], -way[0]])
    run = p.duty < .5; mid = p.duty*.5 if run else .30; H = A.H
    def foot(ph, x):
        ph %= 1; base = np.array([x*p.w, 0.])
        if ph < p.duty: k = ph/p.duty; at = base+way*travel*(p.lead-k); pit = float(F.on(k)); z = 0; toe = max(0, -pit)
        else:
            k = (ph-p.duty)/(1-p.duty); s = k*k*(3-2*k); at = base+way*(travel*(p.lead-1)+p.v*T*(s-(1-p.duty)*k)); pit = float(F.air(k)); z = float(F.up(k)); toe = max(0, -pit)*min(1, max(0, 1-k*4, k*4-3)); z = max(z, clear(k, pit))
            at = at+np.array([x*float(F.out(k)), 0])
        a, u = ankle(pit); yaw = np.radians(-x*p.toe); at = at+np.array([-np.sin(yaw), np.cos(yaw)])*a
        return (at[0], at[1]-.022, z+u), (pit, 0, -x*p.toe), toe
    def f(t):
        ph = t/T % 1; c, s = np.cos(2*np.pi*ph), np.sin(2*np.pi*ph); late = 2*np.pi*(ph-p.late); ca = np.cos(late)
        up = np.cos(4*np.pi*(ph-mid))*(-1 if run else 1); r, pr, tr = foot(ph, 1); l, pl, tl = foot(ph+.5, -1)
        lean = p.lean+p.nod*np.cos(4*np.pi*(ph-.06)); roll = -p.dip*np.sin(2*np.pi*(ph+(.08 if run else .11)))
        tilt = 0 if d in 'fb' else (3 if kind == 'walk' else 6)*way[0]                               # sideways: the trunk leans into the way
        # The arm on the side of the forward leg swings back.
        def limb(q): al = p.am-p.aa*q; e = p.be+p.ba*(-q if p.am > -30 else 0); return arm(H, al, e, p.ga+4*max(0, q), p.io*(1-.5*max(0, q)))
        hr, er = limb(ca); hl, el = limb(-ca); m = np.array([-1, 1, 1])
        return dict(hip=(p.sway*s, -.006*lean/10, -p.low+p.bob*up), hipr=(lean*.32, roll+tilt*.3, p.hip*c), spine=(lean*.36, -roll*.55+tilt*.4, -(p.hip*.55+p.rib*.42)*c), chest=(lean*.32, -roll*.40+tilt*.3, -(p.hip*.45+p.rib*.58)*c),
                    neck=(-lean*.34, -tilt*.4, p.rib*.45*c), head=(-lean*.50, -tilt*.5, p.rib*.55*c), hr=tuple(hr), hl=tuple(hl*m), er=tuple(er), el=tuple(el*m),
                    fr=r, fl=l, pr=pr, pl=pl, tr=tr, tl=tl, kr=(p.knee, 1, 0), kl=(-p.knee, 1, 0), cr=p.curl, cl=p.curl, wr=(0, 0, 0), wl=(0, 0, 0))
    track = [round(float(x), 4) for x in [*F.on(np.linspace(0, 1, ST)), *F.air(np.linspace(0, 1, SW)), *F.up(np.linspace(0, 1, SW)), *F.out(np.linspace(0, 1, SW))]]
    return f, T, dict(foot=track, duty=p.duty, lead=p.lead, wide=p.w, toe=p.toe, steady=round(p.low, 4))


NAMES = dict(walk='go_walk', run='go_run', sprint='go_sprint', crouch='go_crouch')


def add(A):
    for fam in FAMILY:
        for kind in KIND:
            for d in ('f',) if kind == 'sprint' else 'fblr':
                p = numbers(kind, d, fam); f, T, extra = cycle(A, kind, d, p); soft = kind == 'crouch'
                A.clip(f'{NAMES[kind]}_{d}{fam}', T, f, True, ((.02, 'soft_r' if soft else 'step_r'), (T*.5+.02, 'soft_l' if soft else 'step_l')), p.v); A.CLIPS[-1].update(extra)


# Clips whose feet stand on the ground: the game keeps the soles where they are and lets the figure step when a foot would have to slide.
PLANT = ('idle', 'guard', 'wary', 'aim', 'ready', 'reload', 'inspect', 'fire_kick', 'melee_', 'fin_', 'block', 'counter', 'launch_up', 'takedown', 'cast', 'volley', 'deploy', 'burst', 'point', 'shield_', 'reel_', 'hit', 'talk', 'wave', 'salute', 'boss_', 'cover', 'crouch',
         'stab', 'swap', 'draw', 'holster', 'suit_on', 'overdrive', 'land')
FREE = ('crouch_walk', 'land_roll', 'melee_spin', 'aim_air', 'boss_fall')
SAME = {'walk': 'go_walk_f', 'run': 'go_run_f', 'sprint': 'go_sprint_f', 'run_back': 'go_run_b', 'crouch_walk': 'go_crouch_f'}


def finish(A):
    """The plain names show the new steps, the steps of 0.2.4 stay as <name>_v1 for comparisons. Marks the clips that stand."""
    by = {c['name']: c for c in A.CLIPS}
    for old, new in SAME.items():
        c = by[old]; A.CLIPS.append(dict(by[new], name=old)); c['name'] = old+'_v1'
    for c in A.CLIPS:
        n = c['name']
        if n.startswith(PLANT) and not n.startswith(FREE): c['plant'] = True
