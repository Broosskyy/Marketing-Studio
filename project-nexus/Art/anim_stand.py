"""Standing, jumping and flying of the body families. Everything here can stand for minutes on the screen, so the loops are long, the weight wanders from leg to leg with pauses,
and breathing, weight and gaze have different lengths. Conventions as in anim.py: hands in chest space, feet in model space, x right, y forward, z up."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from anim_gait import ankle

S = lambda t, ph=0: np.sin(2*np.pi*(t+ph))


def wander(T, *pts):
    """Smooth closed curve through (share of the loop, value): for weight and gaze, with pauses where two neighbours have the same value."""
    k, v = zip(*pts, (1, pts[0][1])); c = CubicSpline(np.array(k)*T, v, bc_type='periodic')
    return lambda t: float(c(t % T))


# T length of the loop, w half stance, fore how far the right foot stands behind, toe outward turn, low hip drop, shift way of the weight, turn of the body
# breath seconds, deep chest movement, lean, chest posture, hands (x, y, z), elbow direction, curl, gaze degrees
STAND = {
    # Juno: one hip out, looks around, never quite at rest
    'idle_light': dict(T=16, w=.115, fore=.07, toe=11, low=.014, shift=.036, turn=5, breath=3.6, deep=1.2, lean=1, chest=-2, hand=(.235, .03, -.30), elbow=(.45, -1, -.1), curl=32, gaze=15, roll=3.4),
    # HALCYON: feet close, chest open, hands light at the side
    'idle_grace': dict(T=18, w=.085, fore=.10, toe=9, low=.004, shift=.018, turn=8, breath=4.6, deep=1.5, lean=-1, chest=-5, hand=(.30, -.02, -.275), elbow=(.7, -1, .1), curl=14, gaze=9, roll=1.8),
    # BASALT: wide, the load hangs forward, every breath moves the whole trunk
    'idle_heavy': dict(T=20, w=.215, fore=.06, toe=20, low=.062, shift=.026, turn=3, breath=5.4, deep=2.4, lean=5, chest=3, hand=(.375, .09, -.235), elbow=(1, -.7, .1), curl=58, gaze=8, roll=1.5),
    'idle_fighter': dict(T=17, w=.165, fore=.10, toe=15, low=.040, shift=.026, turn=8, breath=4.0, deep=1.8, lean=3, chest=0, hand=(.31, .07, -.26), elbow=(.9, -1, 0), curl=52, gaze=10, roll=2),
    'idle_acrobat': dict(T=12, w=.13, fore=.14, toe=6, low=.085, shift=.045, turn=16, breath=2.8, deep=1.3, lean=9, chest=2, hand=(.29, .16, -.17), elbow=(.9, -1, .1), curl=20, gaze=18, roll=2.5),
    'idle_robot': dict(T=14, w=.14, fore=0, toe=3, low=.03, shift=0, turn=0, breath=7, deep=.25, lean=0, chest=0, hand=(.285, .06, -.265), elbow=(.6, -1, 0), curl=30, gaze=20, roll=0),
    'idle_mage': dict(T=18, w=.10, fore=.06, toe=12, low=.006, shift=.014, turn=3, breath=5, deep=1.2, lean=-1, chest=-2, hand=(.10, .235, -.165), elbow=(.9, -.8, -.4), curl=30, gaze=8, roll=1),
    'idle_knight': dict(T=20, w=.175, fore=.05, toe=18, low=.026, shift=.018, turn=2, breath=5, deep=1.7, lean=0, chest=-3, hand=(.325, .05, -.26), elbow=(.9, -.9, 0), curl=66, gaze=9, roll=1.2),
    'idle_golem': dict(T=22, w=.25, fore=.05, toe=24, low=.11, shift=.05, turn=4, breath=7.3, deep=3.2, lean=11, chest=8, hand=(.41, .16, -.25), elbow=(1, -.5, .2), curl=46, gaze=6, roll=3),
    'idle_mystic': dict(T=18, w=.07, fore=.05, toe=5, low=-.004, shift=.022, turn=6, breath=6, deep=2, lean=-3, chest=-6, hand=(.27, .10, -.23), elbow=(.8, -1, 0), curl=6, gaze=10, roll=1.5),
}


def stand(p):
    from types import SimpleNamespace as NS
    p = NS(**p); T = p.T; n = max(1, round(T/p.breath))
    # Weight: longer on the right leg, a short visit to the left one.
    side = wander(T, (.0, .9), (.10, 1), (.30, .85), (.38, .1), (.47, -.9), (.62, -1), (.70, -.75), (.80, .2), (.90, .85))
    gaze = wander(T, (.0, 0), (.12, .1), (.20, .9), (.31, 1), (.40, .1), (.55, -.2), (.63, -1), (.76, -.9), (.86, 0))
    x, y, z = p.hand; ex, ey, ez = p.elbow
    if p.shift == 0: gaze = wander(T, (.0, 0), (.20, 0), (.24, 1), (.45, 1), (.49, 0), (.62, 0), (.66, -1), (.88, -1), (.92, 0))      # machine: jumps between directions, then holds
    def f(t):
        s = side(t) if p.shift else 0; g = gaze(t); b = S(t*n/T); late = S(t*n/T, -.09); roll = -p.roll*s; r = p.fore
        return dict(hip=(p.shift*s, .005*S(t/T, .3), -p.low-.006*abs(s)+.0035*b), hipr=(p.lean*.4, roll, p.turn-2*s), spine=(p.lean*.3+.4*p.deep*b, -roll*.7, -p.turn*.4+s), chest=(p.chest-.7*p.deep*b, -roll*.5, -p.turn*.4+.8*s),
                    neck=(-p.lean*.3, roll*.15, g*p.gaze*.35), head=(-p.lean*.3-p.chest*.6-.3*b+1.5*abs(g), 1.2*g+roll*.2, -p.turn*.2+g*p.gaze*.65),
                    hr=(x+.006*s, y+.006*late, z+.004*p.deep*late), hl=(-x+.006*s, y+.015+.006*late, z+.004*p.deep*late), er=(ex, ey, ez), el=(-ex, ey, ez), clr=(0, 0, 0), cll=(0, 0, 0),
                    fr=(p.w, -.022-r*.6, .085), fl=(-p.w, -.022+r*.4, .085), pr=(0, 0, -p.toe-4), pl=(0, 0, p.toe), kr=(.10+p.toe*.012, 1, 0), kl=(-.10-p.toe*.010, 1, 0), cr=p.curl, cl=p.curl*.92)
    return f, T


# ---------------------------------------------------------------- in the air
# Every family has its own way: tuck how far the knees come up, w distance of the feet, arm height and how far they reach back, point stretched feet.
AIR = {
    '': dict(tuck=1, w=.12, arm=0, back=0, point=1, curl=14, lean=0, stir=1),
    '_light': dict(tuck=1.25, w=.10, arm=.02, back=.02, point=1, curl=20, lean=4, stir=1.1),
    '_grace': dict(tuck=.72, w=.075, arm=-.03, back=.16, point=1.35, curl=8, lean=3, stir=.7),
    '_heavy': dict(tuck=.62, w=.20, arm=-.07, back=-.05, point=.45, curl=66, lean=5, stir=.45),
}


def air(p):
    from types import SimpleNamespace as NS
    p = NS(**p); k = p.tuck; w = p.w; a = p.arm; b = p.back; q = p.point; T = 1.2; wide = .02 if w > .15 else 0; ground = .085
    def loop(d, amount=1):
        """A held pose with a little life: arms steer, legs give."""
        def f(t):
            s, c = S(t/T)*p.stir*amount, S(t/T, .25)*p.stir*amount; o = dict(cr=p.curl, cl=p.curl, er=(.6, -.8, -.6), el=(-.6, -.8, -.6), kr=(.10+wide*4, 1, 0), kl=(-.10-wide*4, 1, 0)); o.update({n: np.array(v, float) if isinstance(v, tuple) else v for n, v in d.items()})
            o['hr'] = o['hr']+np.array([0, .030*s, .025*c]); o['hl'] = o['hl']+np.array([0, -.030*s, .025*S(t/T, .6)*p.stir*amount]); o['fr'] = o['fr']+np.array([0, .018*c, .012*s]); o['fl'] = o['fl']+np.array([0, -.018*c, -.012*s]); return o
        return f
    up = dict(hipr=(6+p.lean, 0, 3), spine=(2, 0, -2), chest=(-7, 0, -3), head=(-6-p.lean, 0, 2), hr=(.34, .20-b*1.6, .02+a), hl=(-.34, .04-b, -.12+a), fr=(w, .20*k, ground+.36*k), fl=(-w, -.20, ground+.03), pr=(-24*q, 0, 0), pl=(-58*q, 0, 0))
    top = dict(hipr=(8+p.lean, 0, 0), spine=(4, 0, 0), chest=(-3, 0, 0), head=(-2, 0, 0), hr=(.42, .08-b, .0+a), hl=(-.42, .05-b, -.02+a), fr=(w, .17*k, ground+.42*k), fl=(-w, -.08, ground+.30*k), pr=(-20*q, 0, 0), pl=(-42*q, 0, 0))
    down = dict(hipr=(9+p.lean, 0, 0), spine=(3, 0, 0), chest=(-3, 0, 0), head=(9, 0, 0), hr=(.44, .06-b, .12+a), hl=(-.44, .02-b, .09+a), fr=(w+.03, .10, ground+.20*k), fl=(-w-.03, -.14, ground+.15*k), pr=(-22*q, 0, 0), pl=(-38*q, 0, 0))
    reach = dict(hip=(0, 0, -.02), hipr=(8+p.lean, 0, 0), spine=(5, 0, 0), chest=(-1, 0, 0), head=(12, 0, 0), hr=(.40, .15-b*.6, -.06+a), hl=(-.40, .12-b*.6, -.08+a), fr=(w+.02, .14, ground+.05), fl=(-w-.02, .0, ground+.03), pr=(-8*q, 0, 0), pl=(-16*q, 0, 0))
    leap = dict(hipr=(13+p.lean, 0, 7), spine=(3, 0, -6), chest=(-4, 0, -8), head=(-9-p.lean, 0, 7), hr=(.30, -.22-b, -.12+a), hl=(-.24, .36-b, -.04+a), er=(.6, -1, .2), fr=(w*.8, .42*max(k, .8), ground+.36*k), fl=(-w*.8, -.52, ground+.26), pr=(-6*q, 0, 0), pl=(-72*min(q, 1.1), 0, 0), tl=0)
    return dict(air_up=loop(up, .5), air_top=loop(top), air_down=loop(down, 1.2), air_reach=loop(reach, .4), air_leap=loop(leap, .5)), T


# ---------------------------------------------------------------- flight
def flight(A):
    mix, line = A.mix, A.body_line
    # HALCYON: one knee drawn up, long lines, hands trail behind
    def hover_g(t): b, s = S(t/3.5), S(t/7); return dict(hip=(.018*s, 0, .025*b), hipr=(-3+2*b, 1.5*s, 4*s), spine=(2, 0, -2*s), chest=(-7+1.4*b, 0, -2*s), head=(5, 0, 2*s), hr=(.37, -.05, -.20+.025*b), hl=(-.37, -.05, -.20+.025*b), er=(.7, -1, .1), el=(-.7, -1, .1), wr=(26, 0, -30), wl=(26, 0, 30), fr=(.07, -.05+.02*s, .10+.02*b), fl=(-.085, .10-.02*s, .40+.03*b), pr=(-58, 0, 0), pl=(-36, 0, 0), kl=(-.12, 1, .1), cr=6, cl=6)
    def fly_g(t): s = S(t/2); return mix(dict(hipr=(62, 0, 2.5*s), spine=(-6, 0, 0), chest=(-10, 0, 0), neck=(-18, 0, 0), head=(-26, 0, 0), hr=(.33, -.20, -.19+.012*s), hl=(-.33, -.20, -.19-.012*s), er=(.8, -.6, .5), el=(-.8, -.6, .5), wr=(16, 0, -26), wl=(16, 0, 26), cr=6, cl=6), line(62, -.01+.025*s, -.05-.025*s, 0, .10))
    def boost_g(t): s = S(t/.6); return mix(dict(hipr=(86, 0, 0), spine=(-5, 0, 0), chest=(-9, 0, 0), neck=(-26, 0, 0), head=(-34, 0, 0), hr=(.235, -.12+.005*s, -.31), hl=(-.235, -.12-.005*s, -.31), er=(.8, -.7, .5), el=(-.8, -.7, .5), cr=10, cl=10), line(86, .008*s, -.02-.008*s, 0, .02))
    # BASALT: stands on his engines, feet apart, fists closed; fast he puts one shoulder and a fist ahead
    def hover_h(t): b, s = S(t/4.5), S(t/9); return dict(hip=(.010*s, 0, .015*b), hipr=(5+b, 1*s, 0), spine=(4, 0, 0), chest=(2+b, 0, 1.5*s), head=(-4, 0, 0), hr=(.42, .10, -.16+.012*b), hl=(-.42, .10, -.16+.012*b), er=(1, -.5, .1), el=(-1, -.5, .1), fr=(.21, .06, .12+.01*b), fl=(-.21, -.10, .15+.01*b), pr=(-14, 0, -10), pl=(-22, 0, 10), kr=(.5, 1, 0), kl=(-.5, 1, 0), cr=74, cl=74)
    def fly_h(t): s = S(t/2.4); return mix(dict(hipr=(46, 0, 1.5*s), spine=(4, 0, 0), chest=(2, 0, 0), neck=(-20, 0, 0), head=(-26, 0, 0), hr=(.40, .06, -.20+.008*s), hl=(-.40, .06, -.20-.008*s), er=(1, -.6, .2), el=(-1, -.6, .2), cr=80, cl=80), wide(line(46, -.04+.015*s, -.12-.015*s, .02, .10), .10))
    def boost_h(t): s = S(t/.7); return mix(dict(hipr=(76, 0, 6), spine=(0, 0, 6), chest=(-4, 0, 10), neck=(-26, 0, -8), head=(-30, 0, -10), hr=(.17, .30, .30+.006*s), hl=(-.34, -.02, -.26), er=(1, -.2, -.3), el=(-1, -.6, .3), cr=95, cl=90), wide(line(76, .006*s, -.10-.006*s, 0, .10), .07))
    def wide(d, by): d['fr'] = (d['fr'][0]+by, *d['fr'][1:]); d['fl'] = (d['fl'][0]-by, *d['fl'][1:]); return d
    A.clip('hover_grace', 7, hover_g, True); A.clip('fly_grace', 2, fly_g, True); A.clip('fly_boost_grace', .6, boost_g, True)
    A.clip('hover_heavy', 9, hover_h, True); A.clip('fly_heavy', 2.4, fly_h, True); A.clip('fly_boost_heavy', .7, boost_h, True)
    # From the ground into the air: the push of the legs is already under way when the clip begins.
    for fam, hov, low, w in (('', A.hover, .26, .12), ('_grace', hover_g, .20, .09), ('_heavy', hover_h, .34, .20)):
        A.clip('takeoff'+fam, .75, A.keys([
            (0, dict(hip=(0, -.03, -low), hipr=(22, 0, 0), spine=(12, 0, 0), chest=(8, 0, 0), head=(-26, 0, 0), hr=(.30, -.22, -.20), hl=(-.30, -.22, -.20), fr=(w, .0, .085), fl=(-w, -.05, .085), pr=(-6, 0, -6), pl=(-10, 0, 6), cr=60, cl=60)),
            (.13, dict(hip=(0, .02, .03), hipr=(2, 0, 0), spine=(-3, 0, 0), chest=(-8, 0, 0), head=(-10, 0, 0), hr=(.30, -.02, -.31), hl=(-.30, -.02, -.31), fr=(w*.8, -.03, .16), fl=(-w*.8, -.06, .17), pr=(-66, 0, 0), pl=(-68, 0, 0), cr=20, cl=20)),
            (.34, dict(hr=(.32, -.05, -.29), hl=(-.32, -.05, -.29), fr=(w*.75, -.07, .13), fl=(-w*.75, -.10, .15))), (.75, hov(0))]))
    # Bodies that never touch the ground.
    def float_i(t): b, s = S(t/6), S(t/12); return dict(hip=(.02*s, .01*b, .03*b), hipr=(2+1.5*b, 2*s, 5*s), spine=(1, -s, -2*s), chest=(-5+1.5*b, -s, -2*s), head=(4-b, 0, 4*s), hr=(.33, .12, -.16+.03*b), hl=(-.33, .12, -.16+.03*S(t/6, -.08)), er=(.9, -.8, .1), el=(-.9, -.8, .1), wr=(-20, 0, -24), wl=(-20, 0, 24), fr=(.055, -.06, .11+.02*b), fl=(-.06, -.12, .17+.02*b), pr=(-62, 0, 0), pl=(-66, 0, 0), cr=4, cl=4)
    def float_m(t): b, s = S(t/4), S(t/8); return dict(hip=(.015*s, 0, .02*b), hipr=(16, 1.5*s, 3*s), spine=(2, 0, -s), chest=(-6+b, 0, -s), neck=(-6, 0, 0), head=(-8, 0, 0), hr=(.34, -.12, -.21+.02*b), hl=(-.34, -.12, -.21+.02*S(t/4, -.1)), er=(.8, -.8, .3), el=(-.8, -.8, .3), fr=(.055, -.30, .16+.02*b), fl=(-.06, -.40, .22+.02*S(t/4, .2)), pr=(-72, 0, 0), pl=(-78, 0, 0), cr=4, cl=4)
    A.clip('float_idle', 12, float_i, True); A.clip('float_move', 8, float_m, True)


# ---------------------------------------------------------------- short changes
def acts(A):
    """Dodging sideways and backwards, landing on both feet: one version per body, ending in its own way of standing."""
    def flip(d):
        o = {}
        for k, v in d.items():
            n = {'hr': 'hl', 'hl': 'hr', 'er': 'el', 'el': 'er', 'wr': 'wl', 'wl': 'wr', 'fr': 'fl', 'fl': 'fr', 'pr': 'pl', 'pl': 'pr', 'kr': 'kl', 'kl': 'kr', 'cr': 'cl', 'cl': 'cr', 'tr': 'tl', 'tl': 'tr'}.get(k, k)
            if k in ('hipr', 'spine', 'chest', 'neck', 'head', 'wr', 'wl', 'pr', 'pl'): v = (v[0], -v[1], -v[2])
            elif isinstance(v, tuple): v = (-v[0], v[1], v[2])
            o[n] = v
        return o
    def on(s, x, y, yaw=0, heel=0):
        """A foot on the ball with a raised heel: ankle up and ahead by the roll, toes flat. So the tip never goes into the ground."""
        a, u = ankle(-heel); return {'f'+s: (x, y+a, u), 'p'+s: (-heel, 0, yaw), 't'+s: heel}
    # To the right: the left leg pushes and stays behind, the trunk goes first, the eyes stay level.
    right = [(0, dict(hip=(-.02, 0, -.13), hipr=(8, 9, 0), spine=(6, 3, 0), hr=(.30, .04, -.22), hl=(-.32, .06, -.18))),
             (.08, dict(hip=(.05, 0, -.17), hipr=(9, 31, 12), spine=(5, 5, -3), chest=(2, -9, -7), neck=(-2, -8, 0), head=(-7, -14, -2), hr=(.33, .16, -.10), hl=(-.45, -.04, .02), er=(.8, -.7, -.3), el=(-.6, -.6, -.8), fr=(.19, .07, .25), fl=(-.56, -.10, .25), pr=(-12, 10, -8), pl=(-40, 24, 6), kr=(.25, 1, 0), kl=(-.1, 1, .1))),
             (.36, dict(hip=(.0, 0, -.12), hipr=(9, 7, 4), spine=(5, 0, 0), chest=(0, -2, -2), neck=(0, -1, 0), head=(-7, -3, -2), hr=(.32, .10, -.18), hl=(-.36, .05, -.16), fr=(.23, .02, .085), fl=(-.19, -.05, .12), pr=(0, 0, -6), pl=(-14, 0, 6)))]
    A.clip('dash_r', .36, A.keys(right)); A.clip('dash_l', .36, A.keys([(t, flip(d)) for t, d in right]))
    A.clip('dash_b', .36, A.keys([
        (0, dict(hip=(0, .02, -.14), hipr=(6, 0, 0), spine=(8, 0, 0), hr=(.28, .16, -.16), hl=(-.28, .16, -.16))),
        (.08, dict(hip=(0, -.05, -.15), hipr=(-20, 0, 8), spine=(9, 0, -3), chest=(9, 0, -4), neck=(4, 0, 0), head=(4, 0, -1), hr=(.31, .30, .0), hl=(-.33, .27, -.03), er=(.8, -.6, -.6), el=(-.8, -.6, -.6), fr=(.13, .44, .27), fl=(-.13, .20, .19), pr=(-24, 0, 0), pl=(-32, 0, 0))),
        (.36, dict(hip=(0, 0, -.13), hipr=(5, 0, 5), spine=(5, 0, -2), chest=(1, 0, -2), neck=(0, 0, 0), head=(-6, 0, 0), hr=(.31, .10, -.18), hl=(-.32, .08, -.18), fr=(.16, .12, .085), fl=(-.15, -.12, .10), pr=(4, 0, -6), pl=(-10, 0, 6)))]))
    end = {f: stand(STAND['idle_'+f])[0](0) for f in ('light', 'grace', 'heavy')}
    A.clip('land_light', .40, A.keys([
        (0, dict(hip=(0, 0, -.06), hipr=(8, 0, 0), hr=(.38, .14, -.06), hl=(-.38, .12, -.08), **on('r', .12, .08, -8), **on('l', -.12, -.06, 8, 8))),
        (.09, dict(hip=(.01, -.02, -.25), hipr=(24, 0, 4), spine=(12, 0, 0), chest=(4, 0, 0), head=(-26, 0, 0), hr=(.31, .20, -.20), hl=(-.34, .04, -.19), **on('r', .12, .08, -8, 3), **on('l', -.12, -.06, 8, 18))),
        (.20, dict(hip=(.01, 0, -.13), hipr=(14, 0, 4), head=(-14, 0, 0))), (.40, end['light'])]))
    A.clip('land_grace', .56, A.keys([
        (0, dict(hip=(0, 0, -.05), hipr=(5, 0, 0), hr=(.42, -.02, -.02), hl=(-.42, -.02, -.02), **on('r', .09, .16, -5), **on('l', -.10, -.16, 6, 26))),
        (.12, dict(hip=(0, .02, -.24), hipr=(10, 0, 8), spine=(4, 0, -2), chest=(-3, 0, -3), head=(-10, 0, -2), hr=(.44, -.08, -.09), hl=(-.44, -.10, -.07), er=(.8, -.8, .1), el=(-.8, -.8, .1), **on('r', .09, .18, -5), **on('l', -.10, -.24, 6, 40), cr=6, cl=6)),
        (.30, dict(hip=(0, .01, -.12))), (.56, end['grace'])]))
    A.clip('land_heavy', .82, A.keys([
        (0, dict(hip=(0, 0, -.07), hipr=(8, 0, 0), hr=(.42, .12, -.08), hl=(-.42, .12, -.08), er=(1, -.5, .2), el=(-1, -.5, .2), fr=(.23, .05, .085), fl=(-.23, -.05, .085), kr=(.5, 1, 0), kl=(-.5, 1, 0), pr=(0, 0, -20), pl=(0, 0, 20), cr=70, cl=70)),
        (.10, dict(hip=(0, -.05, -.40), hipr=(30, 0, 0), spine=(14, 0, 0), chest=(8, 0, 0), head=(-34, 0, 0), hr=(.40, .20, -.30), hl=(-.40, .20, -.30))),
        (.30, dict(hip=(0, -.05, -.36), hipr=(28, 0, 0), chest=(10, 0, 0), head=(-34, 0, 0))), (.82, end['heavy'])]))


# ---------------------------------------------------------------- rolls
BALLS = dict(head=((0, .02, .09), .115), neck=((0, -.02, .02), .09), chest=((0, -.05, .10), .125), spine=((0, -.04, .02), .115), hips=((0, -.05, -.03), .135), shin_r=((0, 0, 0), .055), shin_l=((0, 0, 0), .055), hand_r=((0, 0, 0), .035), hand_l=((0, 0, 0), .035))
def low(A, pose, feet=True):
    """Lowest point of the body: every important bone is a ball. Feet count with their soles."""
    R, P = A.solve(pose); z = [(P[b]+R[b]@np.array(o, float))[2]-r for b, (o, r) in BALLS.items()]
    for s in 'rl' if feet else '':
        f = 'foot_'+s
        for y in (-.05, .127, .19): z.append((P[f]+R[f]@np.array([0, y, -.085]))[2])
    return min(z)


def rolling(A, name, T, start, events=()):
    """Over hands, one shoulder and the back onto the feet. The angle of the trunk and how tightly it is tucked are drawn, the height of the hips comes from what touches the ground."""
    H = A.H; S = start
    #            k      0            .13          .28          .45          .62          .78          .90           1
    K = [0, .13, .28, .45, .62, .78, .90, 1]
    ang = PchipInterpolator(K, [S['lean'], 62, 128, 205, 282, 338, 378, 374]); tight = PchipInterpolator(K, [.0, .35, .85, 1, 1, .86, .42, .0])
    slant = PchipInterpolator(K, [0, 8, 20, 22, 12, 4, 0, 0]); hipy = PchipInterpolator(K, [0, .02, -.10, -.06, .10, .10, .0, .02]); high = PchipInterpolator(K, [S['hip'], -.36, -.4, -.5, -.6, -.55, -.34, -.10])
    air = PchipInterpolator(K, [0, 0, .5, 1, 1, .75, .05, 0])            # feet: 0 placed on the ground, 1 tucked to the body
    touch = PchipInterpolator(K, [0, .25, 1, 1, 1, 1, .3, 0])             # height: 0 drawn, 1 lying on the ground
    reach = PchipInterpolator(K, [0, 1, 1, .45, .0, .0, .1, 0])           # hands: 1 on the ground ahead, 0 at the shins
    def pose(k):
        a, w, h = float(ang(k)), float(tight(k)), float(air(k)); Rm = A.rot((-a, 0, 0)); hip = np.array([.03*np.sin(np.pi*k), float(hipy(k)), float(high(k))]); c = np.array(H['hips'])+hip
        def leg(x, y0, y1, up0, body):
            # First half the foot still stands where the roll began, second half where it ends.
            g = np.array([x, y0 if k < .4 else y1, .085]); p = (up0 if k < .4 else 0); gy, gz = ankle(p); g = g+(0, gy, gz-.085)
            return tuple(g*(1-h)+(c+Rm@np.array(body))*h), (p*(1-h)+(-a+(360 if k > .5 else 0)-22)*h, 0, 0)
        up = -10-46*min(1, k/.2); fr, pr = leg(.12, -.16, .20, up, (.11, .30*w, -.86+.40*w)); fl, pl = leg(-.12, -.02 if k < .4 else -.18, -.18, up, (-.12, .20*w, -.84+.36*w))
        if k > .4: fr = (.12, fr[1], fr[2]); fl = (-.12, fl[1], fl[2])
        r = float(reach(k)); e = 1-min(1, k/.13); x = max(0, (k-.8)/.2); shin = np.array([.21, .34, -.20])
        def hand(s): run = np.array([.27, (.20 if s < 0 else -.14), (-.12 if s < 0 else -.24)]); base = np.array(S['hr'] if s > 0 else S['hl'])*(s, 1, 1); down = np.array([.20, .34, -.02]); q = down*r+shin*(1-r); q = q*(1-e)+base*e; q = q*(1-x)+run*x; return (q[0]*s, q[1], q[2])
        lean = 32*w; curl = (.55*w)
        return dict(hip=tuple(hip), hipr=(a, float(slant(k)), 0), spine=(lean, 0, 0), chest=(lean*.8, 0, 0), neck=(22*w, 0, 0), head=(26*w-(1-w)*min(24, a if a < 180 else a-360)*.8, 0, 0), hr=hand(1), hl=hand(-1), er=(1, -.6+.5*r, .1), el=(-1, -.6+.5*r, .1),
                    wr=(-46*r, 0, 0), wl=(-46*r, 0, 0), fr=fr, fl=fl, pr=pr, pl=pl, kr=tuple((Rm@np.array([.28, 1, .25]))*h+np.array([.25, 1, 0])*(1-h)), kl=tuple((Rm@np.array([-.28, 1, .25]))*h+np.array([-.25, 1, 0])*(1-h)), cr=22+30*(1-r), cl=22+30*(1-r))
    # Lying on the ground: found once per picture and smoothed, so the body does not hop over its own corners.
    ks = np.linspace(0, 1, 41); fall = np.array([low(A, pose(k)) for k in ks]); soft = np.convolve(np.pad(fall, 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid'); drop = PchipInterpolator(ks, soft)
    def f(t):
        k = min(1, max(0, t/T)); p = pose(k); d = float(drop(k))*float(touch(k)); h = float(air(k)); up = lambda v, n: (v[0], v[1], v[2]-d*n)
        p['hip'] = up(p['hip'], 1); p['fr'] = up(p['fr'], h); p['fl'] = up(p['fl'], h); return p
    A.clip(name, T, f, False, events)


def defeat(A):
    """The knees give way, a moment upright on them, then the body falls forward and lies on its front with the head turned aside."""
    old = next(c for c in A.CLIPS if c['name'] == 'death'); old['name'] = 'death_v1'; down = np.array([0, .2, -1])
    f = A.keys([
        (0, dict(kr=(.2, 1, 0), kl=(-.2, 1, 0))),
        (.13, dict(hip=(0, -.07, -.09), hipr=(-9, 0, 9), spine=(-9, 0, 4), chest=(-8, 0, 6), head=(18, 0, -8), hr=(.30, .28, -.08), hl=(-.24, .26, -.14), er=(1, -.5, .1), el=(-1, -.5, .1), fr=(.12, .02, .085), fl=(-.13, -.22, .10), pl=(-14, 0, 6))),
        (.40, dict(hip=(.02, -.03, -.27), hipr=(16, 2, 6), spine=(15, 0, 2), chest=(12, 0, 2), head=(10, 0, 0), hr=(.06, .25, -.30), hl=(-.30, .08, -.30), pr=(-24, 0, 0), pl=(-46, 0, 0), fr=(.13, -.10, .135), fl=(-.14, -.28, .19))),
        (.55, dict(fr=(.13, -.26, .20), fl=(-.15, -.37, .15), pr=(-80, 0, 0), pl=(-115, 0, 0))),
        (.70, dict(hip=(.03, .02, -.46), hipr=(9, 4, 4), spine=(16, 2, 0), chest=(15, 2, 0), neck=(8, 0, 0), head=(20, 0, 0), hl=(-.27, .06, -.33), fr=(.13, -.38, .075), fl=(-.15, -.42, .075), pr=(-158, 0, 0), pl=(-160, 0, 0))),
        (.84, dict(hipr=(18, 6, 2), spine=(18, 3, 0))),
        (1.06, dict(hip=(.05, .20, -.66), hipr=(62, 9, 0), spine=(8, 2, 0), chest=(4, 0, 0), neck=(-6, 0, 10), head=(-12, 0, 26), hr=(.30, .26, .12), hl=(-.32, .20, -.12), er=(1, -.2, -.3), el=(-1, -.3, .1), fr=(.14, -.44, .07), fl=(-.20, -.44, .07), pr=(-162, 0, 0), pl=(-160, 0, 0), kr=(.2, .3, -1), kl=(-.8, .3, -.6))),
        (1.22, dict(hip=(.06, .27, -.80), hipr=(97, 5, 0), spine=(-2, 0, 0), chest=(-5, 0, 0), neck=(-6, 0, 24), head=(-6, 0, 38), hr=(.33, .07, .24), hl=(-.36, .05, -.34), wr=(0, 0, 0), fr=(.16, -.57, .06), fl=(-.27, -.40, .06), pr=(-166, 0, 0), pl=(-158, 0, 0), cr=30, cl=34)),
        (1.30, dict(hipr=(95, 5, 0), hip=(.06, .27, -.79))), (1.5, dict(hip=(.06, .27, -.80), hipr=(97, 5, 0)))])
    T = 1.5; ks = np.linspace(0, T, 46); fall = np.array([low(A, f(k), False) for k in ks]); w = np.clip((ks-.45)/.2, 0, 1); drop = PchipInterpolator(ks, np.convolve(np.pad(np.where(ks < .6, np.minimum(fall, 0), fall)*w, 1, mode='edge'), [.2, .6, .2], 'valid'))
    def g(t):
        p = f(t); d = float(drop(min(T, max(0, t)))); p['hip'] = (p['hip'][0], p['hip'][1], p['hip'][2]-d); return p
    A.clip('death', T, g, False, old['events'])


def skids(A):
    """Sliding: down on one hip, the lower leg folded underneath, the other stretched ahead, a hand trailing on the ground. The rough ground shakes the body a little."""
    old = next(c for c in A.CLIPS if c['name'] == 'slide'); old['name'] = 'slide_v1'
    T = .8; w = 2*np.pi/T
    def f(t):
        a, b, c = np.sin(w*t), np.sin(w*2*t+1), np.sin(w*5*t+.4)
        return dict(hip=(.02, -.10, -.76), hipr=(-34+1.2*b, -8, 12+1.5*a), spine=(8+1.5*b, -7, -6), chest=(12+1.5*c, -8, -8-1.5*a), neck=(4, 0, 0), head=(12-1.5*c, -8, -4), hr=(.30, .34+.02*a, -.02+.02*b), hl=(-.40, -.26+.02*a, -.60), er=(.8, -.6, .1), el=(-1, -.4, .5), wl=(40, 0, 0), fr=(.12, .74+.01*a, .11+.008*c), fl=(.03, .17, .135), pr=(30, 0, -6), pl=(-24, 0, -78), kr=(.15, .5, 1), kl=(-1, .8, .02), cr=24, cl=8)
    drop = min(low(A, f(k*T/16), False) for k in range(16))
    def g(t): p = f(t); p['hip'] = (p['hip'][0], p['hip'][1], p['hip'][2]-drop+.004); return p
    A.clip('slide', T, g, True, old['events'])


def reels(A):
    """Blows that make a person stagger. Named after the side they come from. The chest is hit first, the head whips after it, the hips are pulled along, one foot catches the weight."""
    by = {c['name']: c for c in A.CLIPS}
    for name, dx, dy in (('reel_front', 0, -1), ('reel_back', 0, 1), ('reel_right', -1, 0), ('reel_left', 1, 0)):
        old = by[name]; old['name'] = name+'_v1'
        P = lambda a, z=0, lean=0: (a*dy+lean, a*dx, z)                       # tips the trunk where the blow throws it
        tw = 9*(dx or .8); foot = {}; catch = {}
        if dy < 0: foot = dict(fr=(.16, -.30, .17), pr=(-26, 0, -14)); catch = dict(fr=(.18, -.44, .10), pr=(-14, 0, -20))
        elif dy > 0: foot = dict(fl=(-.13, .34, .17), pl=(8, 0, 6)); catch = dict(fl=(-.14, .46, .085), pl=(0, 0, 8))
        elif dx > 0: foot = dict(fr=(.34, -.02, .16), pr=(-12, 0, -12)); catch = dict(fr=(.46, -.02, .085), pr=(0, 0, -18))
        else: foot = dict(fl=(-.34, .02, .16), pl=(-12, 0, 12)); catch = dict(fl=(-.46, .02, .085), pl=(0, 0, 18))
        base = dict(hip=(0, 0, -.05), hipr=(4, 0, 0), spine=(3, 0, 0), chest=(2, 0, 0), head=(-5, 0, 0), hr=(.27, .12, -.23), hl=(-.27, .13, -.22), fr=(.13, -.08, .085), fl=(-.13, .08, .085), pr=(0, 0, -12), pl=(0, 0, 8), kr=(.25, 1, 0), kl=(-.25, 1, 0), cr=48, cl=48)
        A.clip(name, .60, A.keys([(0, base),
            (.05, dict(hip=(dx*.03, dy*.03, -.07), hipr=P(3, tw*.3, 4), spine=P(12, tw*.5), chest=P(17, tw), neck=P(-8), head=P(-13, -tw), hr=(.30-dx*.04, .14-dy*.16, -.12), hl=(-.30-dx*.04, .14-dy*.16, -.12), cr=20, cl=20)),
            (.14, dict(hip=(dx*.11, dy*.12, -.12), hipr=P(9, tw*.4, 6), spine=P(11, tw*.4, 2), chest=P(9, tw*.5, 2), neck=P(6), head=P(10, 0), hr=(.40-dx*.08, .12-dy*.20, .0), hl=(-.40-dx*.08, .12-dy*.20, .0), **foot)),
            (.27, dict(hip=(dx*.17, dy*.19, -.18), hipr=P(3, tw*.2, 12), spine=P(-1, 0, 8), chest=P(-3, 0, 6), neck=(0, 0, 0), head=P(-2, 0, -10), hr=(.34, .16, -.16), hl=(-.34, .16, -.16), cr=52, cl=52, **catch)),
            (.42, dict(hip=(dx*.12, dy*.12, -.11), hipr=(8, 0, 0), spine=(5, 0, 0), chest=(3, 0, 0), head=(-8, 0, 0))),
            (.60, base)]), False, old['events'])


def rolls(A):
    by = {c['name']: c for c in A.CLIPS}
    for n, T, start in (('roll', .62, dict(lean=14, hip=-.08, hr=(.26, .16, -.20), hl=(-.26, -.06, -.24))), ('land_roll', .66, dict(lean=30, hip=-.20, hr=(.24, .30, -.16), hl=(-.24, .30, -.18)))):
        old = by[n]; old['name'] = n+'_v1'; rolling(A, n, T, start, old['events'])


def add(A):
    first = len(A.CLIPS)
    for name, p in STAND.items(): f, T = stand(p); A.clip(name, T, f, True)
    for fam, p in AIR.items():
        poses, T = air(p)
        for n, f in poses.items(): A.clip(n+fam, T, f, True)
    flight(A)
    acts(A)
    skids(A)
    reels(A)
    rolls(A)
    defeat(A)
    # Slow loops need few pictures: the game goes from one to the next in a straight line anyway.
    for c in A.CLIPS[first:]:
        if c['loop']: c['rate'] = 10 if c['dur'] > 5 else 20 if c['dur'] > 1 else 30
