"""Strikes told by the blade. A key may say where the blade points (br, bl: right and left hand, model space) and where its edge looks (gr, gl);
the wrist and the elbow follow from that, within what a wrist can do. With two=(distance) the left hand holds the same shaft, that far along it from the right hand.
The hand in the game holds a handle the same way (Core/Body/Grips.cs, Runtime/Kit/Grip.cs Lies): the thumb looks along the handle, canted a little towards the fingers."""
import numpy as np

SWAP = [0, 2, 1]                                                                   # the game is Y up and Z forward, clips are Z up and Y forward
FD = np.array([.597, -.796, .103]); FD /= np.linalg.norm(FD); TH = np.array([0, 0, 1])-FD*FD[2]; TH /= np.linalg.norm(TH)
KNUCKLE, PALM = .088, .023                                                         # from the wrist to the middle of a handle in the fist, as in FitDef.cs
unit = lambda v: np.asarray(v, float)/max(np.linalg.norm(v), 1e-9)
flat = lambda v, n: v-n*(v@n)
angle = lambda a, b: np.degrees(np.arccos(np.clip(unit(a)@unit(b), -1, 1)))


def hand(side):
    m = np.array([side, 1, 1.]); f, t = FD*m, TH*m; p = np.cross(f, t)*side; return f[SWAP], t[SWAP], p[SWAP]


def grip(side, blade, edge, cant):
    """World rotation of a hand whose handle points along blade with the edge towards edge."""
    f, t, p = hand(side); b = unit(blade); e = unit(flat(np.asarray(edge, float), b)); c, s = np.cos(np.radians(cant)), np.sin(np.radians(cant)); F, T = b*s+e*c, b*c-e*s; P = -np.cross(F, T)*side
    return np.stack([F, T, P], 1)@np.stack([f, t, p], 1).T


def euler(m):
    b = np.arcsin(np.clip(-m[2, 0], -1, 1)); return np.degrees([np.arctan2(m[2, 1], m[2, 2]), b, np.arctan2(m[1, 0], m[0, 0])])


def strain(A, F, s, H):
    """How far the wrist is bent and how far the hand is turned against the forearm, in degrees."""
    fore = A.n_(A.H['hand_'+s]-A.H['fore_'+s]); W = F.T@H; f = hand(1 if s == 'r' else -1)[0]; bend = angle(F@fore, H@f); q = A.quat(W); q = q if q[0] >= 0 else -q; twist = 2*np.degrees(np.arctan2(q[1:]@fore, q[0])); return bend, (twist+180) % 360-180


def limb(A, P0, C, q, s):
    """Only the arm: rotation of the forearm and how far the hand stays short of its target."""
    X, E, W = A.H['arm_'+s], A.H['fore_'+s], A.H['hand_'+s]; R, P = {}, {'a': P0['arm_'+s]}; to = P0['chest']+C@np.array(q['h'+s], float); A._limb(R, P, 'a', 'b', 'c', X, E, W, np.linalg.norm(E-X), np.linalg.norm(W-E), to, C@np.array(q['e'+s], float), A.Y); return R['b'], np.linalg.norm(P['c']-to)


def middle(side, r): f, t, p = hand(side); return f*(KNUCKLE-.022)+p*(PALM+r)


def lead(A, q, cant=18, radius=.016, two=None, note=None):
    """Turns br, gr, bl, gl of a full pose into wr, er, wl, el (and hl for a shaft held with both hands)."""
    q = dict(q); br, gr, bl, gl = (q.pop(k, None) for k in ('br', 'gr', 'bl', 'gl'))
    for s, side, b, g in (('r', 1, br, gr), ('l', -1, bl, gl)):
        shaft = s == 'l' and two is not None and br is not None
        if b is None and not shaft: continue
        if shaft: R, P = A.solve(q); HR = R['hand_r']; b = unit(br); at = P['hand_r']+HR@middle(1, radius)+b*two; g = None
        R0, P0 = A.solve(q); C, c0 = R0['chest'], P0['chest']; pole = np.array(q['e'+s], float); best = None; b = unit(b); ref = unit(flat(np.array([0, 1, 0.]) if abs(b[1]) < .8 else np.array([0, 0, 1.]), b)) if g is None else unit(flat(np.asarray(g, float), b)); other = np.cross(b, ref)
        rolls = range(0, 360, 20) if g is None else range(-60, 61, 15)
        for w in range(-75, 76, 15):
            for roll in rolls:
                e = ref*np.cos(np.radians(roll))+other*np.sin(np.radians(roll)); H = grip(side, b, e, cant); t = dict(q)
                if shaft: t['h'+s] = tuple(C.T@(at-H@middle(-1, radius)-c0))
                to = A.n_(C.T@(c0+C@np.array(t['h'+s], float)-P0['arm_'+s])); t['e'+s] = tuple(A.axis(to, w)@pole)
                if shaft or roll == rolls[0]: F, miss = limb(A, P0, C, t, s)
                bend, twist = strain(A, F, s, H); cost = (max(0, bend-8)/26)**2+(twist/65)**2+(w/70)**2+(0 if g is None else (roll/45)**2)+(miss/.03)**2
                if best is None or cost < best[0]: best = cost, t, F.T@H, bend, twist, w, roll, miss
        cost, t, W, bend, twist, w, roll, miss = best; e = euler(W); old = np.array(q['w'+s], float); alt = np.array([e[0]+180, 180-e[1], e[2]+180]); e, alt = (v+360*np.round((old-v)/360) for v in (e, alt)); q = t; q['w'+s] = tuple(e if abs(e-old).sum() <= abs(alt-old).sum() else alt)
        if note is not None: note.append((s, round(bend), round(twist), w, roll, round(miss*1000)))
    return q


def strokes(A, ks, **k):
    """Like keys(), but every key that names a blade direction is solved first. What a key leaves out holds from the key before, directions too."""
    cur = dict(A.REST); out = []; said = {}; notes = []
    for t, p in ks:
        p = dict(p); said.update({x: p.pop(x) for x in ('br', 'gr', 'bl', 'gl') if x in p}); cur.update(p); n = []; full = lead(A, {**cur, **said}, note=n, **k); out.append((t, full)); cur.update({x: full[x] for x in ('wr', 'wl')}); notes.append((t, n))
    f = A.keys(out); f.notes = notes; return f


def add(A, GR, breathe):
    """All strikes. Each is baked twice: as told, and as heavy_<name> with both hands on the shaft (hammers now, great swords and axes later)."""
    clip, mix, REST = A.clip, A.mix, A.REST; yaw = lambda a, v: tuple(A.rot((0, 0, a))@np.array(v, float))
    def mid(a, b, k, **o):
        a, b = {**REST, **a}, {**REST, **b}; q = {x: (tuple(np.array(a[x], float)*(1-k)+np.array(b[x], float)*k) if np.ndim(a[x]) else a[x]*(1-k)+b[x]*k) for x in REST}; q.update(o); return q
    hits = lambda *t: tuple(e for x in t for e in ((max(x-.08, .01), 'swing'), (x, 'hit')))
    G = lambda **k: mix(GS, k)
    H = lambda **k: mix(HS, k)
    def strike(name, dur, ks, events=(), both=True, heavy=None):
        clip(name, dur, strokes(A, ks), events=events)
        if both: clip('heavy_'+name.replace('melee_', ''), dur, strokes(A, heavy or [(t, mix(HS, {}) if p is GS else p) for t, p in ks], cant=14, radius=.018, two=-.25), events=events)
    # on guard: blade up in front, edge to the enemy; the hammer stands over the right shoulder
    GS = mix(GR, dict(hr=(.20, .26, .0), br=(-.28, .50, .82), gr=(0, .85, -.5), bl=(.30, .55, .78), gl=(0, .85, -.5)))
    HS = mix(GR, dict(hipr=(4, 0, -14), spine=(4, 0, -6), chest=(3, 0, -10), head=(-3, 0, 28), hr=(.13, .27, .02), er=(.9, -.7, -.5), el=(-.9, -.5, -.6), br=(.34, .22, .91), gr=(-.2, .95, -.1)))
    clip('melee_ready', 2.8, breathe(lead(A, mix(REST, GS)), 1.4, 2.8), True); clip('heavy_ready', 2.8, breathe(lead(A, mix(REST, HS), 14, .018, -.25), 1.4, 2.8), True)
    # ---- one: from high right to low left
    def down(B, w, h, o):
        a = mix(mix(REST, B), dict(hipr=(2, 0, -22), spine=(0, 0, -14), chest=(-2, 0, -26), head=(0, 0, 40), hr=(.38, .02, .28), hl=(-.10, .34, .02), br=(.40, -.72, .56), gr=(.3, .55, .8))); a.update(w)
        b = mix(a, dict(hip=(0, .12, -.12), hipr=(8, 0, 30), spine=(8, 0, 14), chest=(8, 0, 24), head=(-6, 0, -42), hr=(.0, .52, .05), hl=(-.34, -.06, -.02), fl=(-.14, .36, .085), fr=(.16, -.26, .11), pr=(-24, 0, -30), br=(-.40, .90, -.12), gr=(-.85, -.4, -.35))); b.update(h)
        c = mix(b, dict(chest=(10, 0, 34), hr=(-.24, .36, -.12), br=(-.90, .10, -.44), gr=(-.1, -.95, -.2))); c.update(o); return a, mid(a, b, .55, hr=(.27, .40, .20), br=(.62, .76, .22), gr=(-.75, .5, -.4)), b, c
    a, m, b, c = down(GS, {}, {}, {}); strike('melee_1', .56, [(0, GS), (.10, a), (.155, m), (.20, b), (.34, c), (.56, GS)], ((.19, 'hit'), (.11, 'swing')))
    # ---- two: back up to the right
    def back(B, w, h, o):
        a = mix(mix(REST, B), dict(hipr=(6, 0, 40), chest=(6, 0, 30), head=(0, 0, -46), hr=(-.20, .34, -.10), hl=(-.30, .10, .0), br=(-.90, -.05, -.42), gr=(.0, .95, .2))); a.update(w)
        b = mix(a, dict(hip=(0, .14, -.10), hipr=(4, 0, -14), spine=(2, 0, -10), chest=(-4, -6, -22), head=(0, 0, 30), hr=(.36, .42, .20), hl=(-.18, .30, -.12), fr=(.15, .20, .085), fl=(-.14, .02, .085), pr=(0, 0, -10), br=(.52, .80, .28), gr=(.75, -.5, .45))); b.update(h)
        c = mix(b, dict(hr=(.44, .12, .32), chest=(-6, -6, -30), br=(.72, -.20, .66), gr=(.3, -.8, .3))); c.update(o); return a, mid(a, b, .5, hr=(.10, .52, .04), br=(-.42, .90, -.08), gr=(.9, .35, .3)), b, c
    a, m, b, c = back(GS, {}, {}, {}); strike('melee_2', .60, [(0, GS), (.10, a), (.155, m), (.21, b), (.36, c), (.60, GS)], ((.20, 'hit'), (.12, 'swing')))
    # ---- three: overhead, both arms
    def over(B, w, h):
        a = mix(mix(REST, B), dict(hip=(0, -.02, -.02), hipr=(-6, 0, 4), spine=(-10, 0, 0), chest=(-18, 0, 0), head=(14, 0, 0), hr=(.10, .06, .48), hl=(-.10, .04, .46), er=(1, .3, .3), el=(-1, .3, .3), br=(.12, -.76, .62), gr=(0, .6, .75), bl=(-.12, -.76, .62), gl=(0, .6, .75))); a.update(w)
        b = mix(a, dict(hip=(0, .16, -.34), hipr=(26, 0, 0), spine=(18, 0, 0), chest=(16, 0, 0), head=(-34, 0, 0), hr=(.07, .52, -.16), hl=(-.07, .50, -.16), fl=(-.16, .40, .085), fr=(.16, -.28, .12), pr=(-34, 0, 0), br=(-.04, .90, -.42), gr=(0, -.42, -.9), bl=(.04, .90, -.42), gl=(0, -.42, -.9))); b.update(h)
        return a, mid(a, b, .5, hr=(.10, .46, .30), hl=(-.10, .44, .28), br=(.04, .62, .78), gr=(0, .78, -.62), bl=(-.04, .62, .78), gl=(0, .78, -.62)), b
    a, m, b = over(GS, {}, {}); strike('melee_3', .84, [(0, GS), (.16, a), (.22, m), (.28, b), (.50, mix(b, dict(hip=(0, .15, -.32)))), (.84, GS)], ((.27, 'hit'), (.19, 'swing')))
    # ---- a full turn
    turn = lambda y, **k: dict(br=yaw(y, (.62, .78, .04)), gr=yaw(y, (-.78, .62, 0)), bl=yaw(y, (-.70, .10, .70)), **k)
    strike('melee_spin', .7, [(0, GS), (.12, G(hipr=(4, 0, -40), chest=(0, 0, -26), hr=(.38, .10, .08), hl=(-.30, .20, .0), br=yaw(-50, (.75, -.55, .3)), gr=yaw(-50, (.5, .8, 0)))),
        (.26, dict(hip=(0, .05, -.10), hipr=(6, 0, 140), chest=(0, 0, 10), head=(0, 0, 10), hr=(.40, .36, .04), hl=(-.46, .0, .0), fr=(-.13, -.10, .16), fl=(.13, .10, .085), pr=(0, 0, 140), pl=(0, 0, 140), kr=(-.6, -.8, 0), kl=(-.6, -.8, 0), **turn(150))),
        (.44, dict(hipr=(6, 0, 320), chest=(0, 0, 22), fr=(.16, -.16, .085), fl=(-.15, .20, .085), pr=(0, 0, 325), pl=(0, 0, 360), kr=(.4, 1, 0), kl=(-.2, 1, 0), hr=(.20, .48, .02), **turn(345))),
        (.7, G(hipr=(4, 0, 388), pr=(-6, 0, 326), pl=(0, 0, 360)))], ((.2, 'swing'), (.27, 'hit'), (.40, 'hit')), both=False)
    # ---- up, and the enemy with it
    a = G(hip=(0, -.02, -.26), hipr=(22, 0, -26), spine=(14, 0, -10), chest=(10, 8, -26), head=(-18, 0, 46), hr=(.36, .06, -.38), hl=(-.18, .30, -.16), br=(.30, -.72, -.62), gr=(.1, .65, -.75))
    b = mix(a, dict(hip=(0, .12, .02), hipr=(-8, 0, 14), spine=(-10, 0, 6), chest=(-18, -8, 14), head=(-4, 0, -22), hr=(.12, .46, .38), hl=(-.36, -.10, -.18), fl=(-.14, .26, .085), fr=(.14, -.16, .14), pr=(-46, 0, -20), br=(-.05, .62, .78), gr=(0, -.78, .62)))
    strike('launch_up', .66, [(0, GS), (.15, a), (.20, mid(a, b, .5, hr=(.24, .46, -.06), br=(.12, .88, -.45), gr=(0, .45, .88))), (.25, b), (.36, mix(b, dict(hip=(0, .12, .04), hr=(.02, .28, .50), chest=(-22, -8, 20), br=(-.15, -.30, .94), gr=(0, -.95, -.3)))), (.66, GS)], hits(.23))
    # ---- in the air
    fly = dict(hip=(0, 0, .0), fr=(.13, -.24, .34), fl=(-.13, .12, .40), pr=(-50, 0, 0), pl=(-24, 0, 0), kr=(.2, 1, 0), kl=(-.2, 1, .2)); AS = mix(GS, fly); AH = mix(HS, fly)
    def air(name, dur, ks, ev): strike(name, dur, ks, ev, heavy=[(t, AH if p is AS else p) for t, p in ks])
    a, m, b, c = down(AS, dict(hipr=(4, 0, -30), chest=(-6, 10, -24), head=(0, 0, 46)), dict(hip=(0, 0, 0), hipr=(10, 0, 28), chest=(10, -8, 26), head=(-8, 0, -44), fr=(.13, -.36, .30), fl=(-.13, .26, .36), pr=(-50, 0, 0)), {}); air('air_1', .44, [(0, AS), (.09, a), (.13, m), (.17, b), (.27, c), (.44, AS)], hits(.16))
    a, m, b, c = back(AS, dict(hipr=(8, 0, 34), chest=(8, 0, 30), head=(-6, 0, -48)), dict(hip=(0, 0, 0), hipr=(0, 0, -24), chest=(-8, -10, -26), head=(4, 0, 42), fr=(.13, .06, .38), fl=(-.13, -.32, .30), pr=(-50, 0, 0)), {}); air('air_2', .46, [(0, AS), (.09, a), (.135, m), (.18, b), (.28, c), (.46, AS)], hits(.17))
    a, m, b = over(AS, dict(hipr=(-20, 0, 0), spine=(-12, 0, 0), chest=(-20, 0, 0), head=(24, 0, 0), fr=(.13, -.40, .44), fl=(-.13, -.30, .42)), dict(hip=(0, 0, 0), hipr=(38, 0, 0), spine=(22, 0, 0), chest=(20, 0, 0), head=(-40, 0, 0), fr=(.13, -.30, .26), fl=(-.13, .16, .40), pr=(-50, 0, 0), br=(-.04, .72, -.70), gr=(0, -.7, -.72))); air('air_3', .62, [(0, AS), (.15, a), (.20, m), (.25, b), (.62, AS)], hits(.24))
    a = mix(REST, dict(hip=(0, 0, .05), hipr=(-18, 0, 0), spine=(-12, 0, 0), chest=(-20, 0, 0), head=(20, 0, 0), hr=(.08, .02, .50), hl=(-.08, .02, .50), er=(1, .2, .3), el=(-1, .2, .3), fr=(.13, -.36, .42), fl=(-.13, -.34, .40), pr=(-60, 0, 0), pl=(-60, 0, 0), cr=90, cl=90, br=(.1, -.8, .6), gr=(0, .6, .8), bl=(-.1, -.8, .6), gl=(0, .6, .8)))
    b = mix(a, dict(hipr=(36, 0, 0), spine=(20, 0, 0), chest=(16, 0, 0), head=(-34, 0, 0), hr=(.07, .52, -.10), hl=(-.07, .52, -.10), fr=(.13, .10, .34), fl=(-.13, -.10, .32), br=(0, .60, -.80), gr=(0, -.8, -.6), bl=(0, .60, -.80), gl=(0, -.8, -.6))); strike('air_slam', .9, [(0, REST), (.22, a), (.42, b), (.9, b)], ((.40, 'swing'),))
    # ---- finishers
    a = G(hip=(0, -.10, -.22), hipr=(16, 0, -44), spine=(8, 0, -18), chest=(6, 0, -30), head=(-10, 0, 76), hr=(.36, -.10, -.12), er=(1, -.6, .3), hl=(-.02, .36, .06), fr=(.20, -.34, .085), fl=(-.12, .24, .085), pr=(0, 0, -60), br=(.42, -.90, -.10), gr=(.9, .42, 0))
    b = mix(a, dict(hip=(0, .26, -.24), hipr=(12, 0, 34), spine=(8, 0, 16), chest=(4, 0, 30), head=(-10, 0, -70), hr=(-.04, .52, .10), hl=(-.40, -.14, .06), fr=(.18, -.36, .13), fl=(-.12, .56, .085), pr=(-44, 0, -30), kl=(-.2, 1, .1), br=(-.42, .90, .08), gr=(-.9, -.42, 0)))
    strike('fin_tide', .92, [(0, GS), (.20, a), (.262, mid(a, b, .5, hr=(.30, .40, .06), br=(.80, .60, .0), gr=(-.6, .8, 0))), (.32, b), (.56, mix(b, dict(hip=(0, .26, -.23), chest=(2, 0, 38), hr=(-.26, .38, .14), hl=(-.42, -.16, .08), br=(-.95, -.12, .22), gr=(.1, -.95, 0)))), (.92, GS)], hits(.29), both=False)
    a = G(hipr=(0, 0, 0), chest=(-10, 0, 0), head=(6, 0, 0), hr=(.42, .06, .28), hl=(-.42, .06, .28), br=(.62, -.30, .72), gr=(.3, .9, .1), bl=(-.62, -.30, .72), gl=(-.3, .9, .1))
    b = mix(a, dict(hip=(0, .14, -.16), hipr=(16, 0, 0), spine=(10, 0, 0), chest=(12, 0, 0), head=(-24, 0, 0), hr=(-.10, .46, -.08), hl=(.10, .44, .0), fl=(-.14, .34, .085), br=(-.70, .66, -.26), gr=(-.66, -.7, -.2), bl=(.70, .66, -.26), gl=(.66, -.7, -.2)))
    strike('fin_twin', .98, [(0, GS), (.14, a), (.195, mid(a, b, .5, hr=(.24, .46, .12), hl=(-.24, .46, .14), br=(.30, .92, .24), gr=(-.85, .3, -.3), bl=(-.30, .92, .24), gl=(.85, .3, -.3))), (.24, b),
        (.42, dict(hip=(0, .10, -.08), hipr=(8, 0, 180), hr=(.38, .30, .10), hl=(-.38, .30, .10), fr=(-.13, -.06, .12), fl=(.13, .10, .085), pr=(0, 0, 180), pl=(0, 0, 180), kr=(-.4, -1, 0), kl=(.2, -1, 0), br=yaw(180, (.75, .66, .10)), gr=yaw(180, (-.66, .75, 0)), bl=yaw(180, (-.75, .66, .10)), gl=yaw(180, (-.66, -.75, 0)))),
        (.58, dict(hip=(0, .16, -.14), hipr=(12, 0, 360), chest=(-14, 0, 0), head=(0, 0, 0), hr=(.46, .34, .16), hl=(-.46, .34, .16), fr=(.17, -.24, .11), fl=(-.14, .36, .085), pr=(-24, 0, 326), pl=(0, 0, 360), kr=(.4, 1, 0), kl=(-.2, 1, 0), br=(.80, .55, .22), gr=(.55, -.8, 0), bl=(-.80, .55, .22), gl=(-.55, -.8, 0))),
        (.98, G(hipr=(4, 0, 388), pr=(-6, 0, 326), pl=(0, 0, 360)))], hits(.22, .40, .56), both=False)
    a = H(hip=(0, -.10, .02), hipr=(-12, 0, -18), spine=(-14, 0, -6), chest=(-22, 0, -8), head=(26, 0, 24), hr=(.12, .04, .48), hl=(-.06, .02, .46), er=(1, .2, .4), el=(-.8, .4, .4), fl=(-.14, .20, .24), pl=(-10, 0, 0), br=(.16, -.72, .66), gr=(0, .66, .72))
    b = mix(a, dict(hip=(0, .20, -.44), hipr=(34, 0, 6), spine=(24, 0, 2), chest=(20, 0, 2), head=(-46, 0, -6), hr=(.08, .52, -.18), hl=(-.02, .48, -.22), fl=(-.18, .46, .085), fr=(.18, -.34, .15), pr=(-58, 0, -10), pl=(0, 0, 0), kr=(.4, 1, -.2), br=(-.04, .95, -.30), gr=(0, -.3, -.95)))
    clip('fin_gavel', 1.18, strokes(A, [(0, HS), (.26, a), (.36, mix(a, dict(hr=(.12, .02, .50), br=(.16, -.86, .48), gr=(0, .48, .86)))), (.415, mid(a, b, .5, hr=(.10, .44, .32), br=(.06, .55, .83), gr=(0, .83, -.55))), (.47, b), (.78, mix(b, dict(hip=(0, .20, -.42)))), (1.18, HS)], cant=14, radius=.018, two=-.25), events=hits(.46))
    # ---- guard, turn aside, thrust
    BL = mix(REST, G(hip=(0, -.05, -.12), hr=(.10, .36, .10), hl=(-.06, .34, -.02), er=(1, -.4, -.5), el=(-1, -.3, -.4), chest=(8, 0, -4), head=(4, 0, -14), br=(-.52, .22, .82), gr=(.1, .97, -.2), bl=(.42, .22, .88), gl=(0, .97, -.2)))
    for n, k in (('', {}), ('heavy_', dict(cant=14, radius=.018, two=-.25))):
        q = lead(A, BL, **k); clip(n+'block', 1.6, breathe(q, .6, 1.6), True); back_ = mix(q, dict(hip=(0, -.13, -.17), chest=(-4, 0, -10), head=(6, 0, 0), hr=tuple(np.array(q['hr'])+(0, -.10, .02)), hl=tuple(np.array(q['hl'])+(-.01, -.09, .02)))); clip(n+'block_hit', .30, A.keys([(0, q), (.06, back_), (.30, q)]))
    PA = G(hr=(.30, .40, .26), hl=(-.26, .24, .08), chest=(-6, 0, -20), hipr=(2, 0, 6), head=(0, 0, 8), br=(.22, .50, .84), gr=(.7, .6, -.3)); strike('parry', .4, [(0, GS), (.07, PA), (.4, GS)])
    strike('counter', .60, [(0, PA), (.10, G(hip=(0, -.06, -.16), hipr=(10, 0, -40), chest=(4, 0, -30), head=(-4, 0, 66), hr=(.34, -.02, .04), er=(1, -.6, .1), hl=(-.10, .40, .08), br=(-.10, .98, .12), gr=(0, .1, -1))),
        (.20, dict(hip=(0, .26, -.20), hipr=(14, 0, 30), spine=(6, 0, 12), chest=(4, 0, 24), head=(-10, 0, -60), hr=(.10, .56, .10), hl=(-.38, -.12, -.02), fl=(-.12, .54, .085), fr=(.18, -.30, .12), pr=(-40, 0, -30), br=(-.06, 1, .04), gr=(0, 0, -1))), (.32, dict(hr=(.10, .55, .10))), (.60, GS)], hits(.18))


def boss(A, BOSS, breathe):
    """The Postmaster's hammer strikes, told by the hammer. Same names, lengths and events as in anim_combat.py; only what the arms do is new."""
    mix, REST = A.mix, A.REST; k = dict(cant=14, radius=.018); both = dict(k, two=-.25); C = {c['name']: c for c in A.CLIPS}
    # at rest the hammer lies over the right shoulder, the other hand stays behind the back
    BS = mix(BOSS, dict(hr=(.17, .25, .02), er=(.7, -1, -.1), br=(.20, -.74, .64), gr=(.1, .65, .72))); B = lambda **o: mix(BS, o)
    C['boss_idle']['fn'] = breathe(lead(A, mix(REST, BS), **k), 1.6, 4.0)
    a = B(hip=(0, -.10, .02), hipr=(-14, 0, -20), spine=(-14, 0, -6), chest=(-24, 0, -10), head=(24, 0, 26), hr=(.12, .02, .50), hl=(-.04, .0, .48), er=(1, .2, .4), el=(-.8, .4, .4), fl=(-.14, .24, .28), pl=(-14, 0, 0), br=(.16, -.76, .62), gr=(0, .62, .76))
    b = mix(a, dict(hip=(0, .18, -.42), hipr=(34, 0, 8), spine=(24, 0, 0), chest=(20, 0, 4), head=(-44, 0, -10), hr=(.08, .52, -.18), hl=(-.02, .48, -.22), fl=(-.18, .44, .085), fr=(.18, -.34, .15), pr=(-58, 0, -10), pl=(0, 0, 0), br=(-.04, .94, -.33), gr=(0, -.33, -.94)))
    m = {**REST, **a}; m.update({x: tuple((np.array({**REST, **a}[x], float)+np.array({**REST, **b}[x], float))/2) for x in ('hip', 'hipr', 'spine', 'chest', 'neck', 'head', 'fl', 'fr', 'pr', 'pl')}); m.update(hr=(.10, .44, .32), br=(.05, .55, .83), gr=(0, .83, -.55))
    C['boss_stamp']['fn'] = strokes(A, [(0, BS), (.55, a), (.82, mix(a, dict(hip=(0, -.12, .04), hr=(.12, .0, .51), br=(.16, -.88, .45), gr=(0, .45, .88)))), (.872, m), (.92, b), (1.30, mix(b, dict(hip=(0, .18, -.40)))), (1.70, BS)], **both)
    a = B(hip=(.04, -.08, -.20), hipr=(12, 0, -50), spine=(6, 0, -16), chest=(6, 0, -30), head=(-8, 0, 78), hr=(.38, .06, .04), hl=(.02, .30, .02), er=(1, -.6, .1), fr=(.24, -.26, .085), pr=(0, 0, -64), br=(.50, -.85, .05), gr=(.85, .5, 0))
    b = mix(a, dict(hip=(0, .12, -.22), hipr=(12, 0, 40), spine=(6, 0, 14), chest=(6, 0, 28), head=(-10, 0, -66), hr=(.0, .52, .02), hl=(-.42, .02, .02), fl=(-.16, .36, .085), fr=(.20, -.30, .12), pr=(-36, 0, -30), br=(-.55, .83, -.05), gr=(-.83, -.55, 0)))
    m = {**REST, **a}; m.update({x: tuple((np.array({**REST, **a}[x], float)+np.array({**REST, **b}[x], float))/2) for x in ('hip', 'hipr', 'spine', 'chest', 'neck', 'head', 'fl', 'fr', 'pr', 'pl')}); m.update(hr=(.26, .42, .02), br=(.76, .65, .0), gr=(-.65, .76, 0))
    C['boss_sweep']['fn'] = strokes(A, [(0, BS), (.42, a), (.484, m), (.54, b), (.80, mix(b, dict(hr=(-.24, .36, .02), chest=(6, 0, 36), br=(-.95, -.25, .10), gr=(.25, -.95, 0)))), (1.25, BS)], **both)
    a = B(hip=(0, -.16, -.28), hipr=(24, 0, -34), spine=(10, 0, -10), chest=(6, 0, -26), head=(-26, 0, 64), hr=(.32, -.04, .02), er=(1, -.6, .2), hl=(-.08, .42, .10), fr=(.20, -.40, .085), pr=(0, 0, -50), br=(-.15, .97, .18), gr=(0, .18, -.98))
    b = mix(a, dict(hip=(0, .32, -.24), hipr=(28, 0, 26), spine=(8, 0, 10), chest=(2, 0, 24), head=(-28, 0, -54), hr=(.10, .54, .08), hl=(-.40, -.18, .0), fl=(-.13, .62, .085), fr=(.18, -.38, .14), pr=(-52, 0, -24), br=(-.05, .99, .10), gr=(0, .1, -.99)))
    C['boss_lunge']['fn'] = strokes(A, [(0, BS), (.38, a), (.48, b), (.72, b), (1.10, BS)], **both)
    C['boss_kneel']['fn'] = breathe(lead(A, mix(REST, dict(hip=(0, .0, -.48), hipr=(26, 0, 16), spine=(22, 0, 0), chest=(18, 0, 0), head=(8, 0, -8), hr=(.20, .38, -.22), hl=(-.20, .20, -.30), er=(1, -.6, 0), el=(-1, -.6, 0), cr=80, cl=40, fr=(.17, -.28, .14), fl=(-.15, .24, .085), pr=(-56, 0, -14), tr=44, kr=(.4, 1, 0), kl=(-.3, 1, .1), br=(.08, .10, .99), gr=(0, 1, -.1))), **k), 3, 2.0)
    for n in ('boss_cards', 'boss_call'):                                             # these throw and call with the free hand: only start and end change to the new rest
        f, d = C[n]['fn'], C[n]['dur']; r = {**REST, **lead(A, mix(REST, BS), **k)}; r.pop('br', None); r.pop('gr', None)
        def fn(t, f=f, d=d, r=r):
            w = min(1, min(t, d-t)/.30); w = w*w*(3-2*w); q = f(t); return {x: (np.array(r[x], float)*(1-w)+np.array(q[x], float)*w) if np.ndim(r[x]) else r[x]*(1-w)+q[x]*w for x in r}
        C[n]['fn'] = fn
