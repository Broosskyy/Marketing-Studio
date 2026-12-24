"""Weapons: how they are held, aimed, reloaded, looked over and swung. Same pose format as anim.py, which calls add() while it builds its list and finish() at the end."""
import numpy as np


def add(A):
    """Poses other files need are handed back to the anim module A."""
    clip, keys, mix, S, REST = A.clip, A.keys, A.mix, A.S, A.REST
    # ---------------------------------------------------------------- weapons and combat (upper body layers use these from the spine up)
    # The trunk stands bladed: left shoulder forward (negative turn), so that both arms reach the gun, and the head turns back to the target.
    # The hands are only a start, Grip places the weapon from the shoulder and the hands on the weapon.
    AIM = dict(hip=(0, -.01, -.05), hipr=(3, 0, -10), spine=(4, 0, -11), chest=(4, 0, -16), neck=(3, 2, 11), head=(1, 5, 18), hr=(.115, .265, .175), hl=(-.075, .47, .150), er=(.55, -.35, -1), el=(-.75, -.1, -1), wr=(4, 0, 0), wl=(0, -50, 14), cr=72, cl=48, fr=(.17, -.13, .085), fl=(-.13, .17, .085), pr=(0, 0, -30), pl=(0, 0, 4), kr=(.4, 1, 0), kl=(-.2, 1, 0), clr=(0, 0, 8), cll=(0, 0, 10))
    LOW = mix(AIM, dict(hr=(.17, .20, -.06), hl=(-.10, .30, -.02), spine=(2, 0, -7), chest=(1, 0, -11), neck=(1, 0, 7), head=(1, 0, 12)))
    def breathe(p, amp=1, T=3.2):
        def f(t): b = S(t/T)*amp; q = dict(p); q['chest'] = tuple(np.array(q.get('chest', (0, 0, 0)))+(1.0*b, 0, 0)); q['hr'] = tuple(np.array(q['hr'])+(0, 0, .003*b)); q['hl'] = tuple(np.array(q['hl'])+(0, 0, .003*b)); q['hip'] = tuple(np.array(q.get('hip', (0, 0, 0)))+(0, 0, .004*b)); return q
        return f
    clip('aim', 3.2, breathe(AIM), True); clip('ready', 3.2, breathe(LOW), True)
    PIS = mix(AIM, dict(hr=(.055, .455, .165), hl=(.0, .44, .145), er=(.6, -.3, -1), el=(-.7, -.2, -1), wl=(0, -30, 20), neck=(2, 0, 5), head=(2, 0, 7), hipr=(3, 0, -6), spine=(3, 0, -5), chest=(3, 0, -7))); clip('aim_pistol', 3.2, breathe(PIS), True)
    clip('reload', 1.5, keys([(0, AIM), (.18, mix(AIM, dict(hr=(.13, .25, .09), wr=(10, 22, 0), hl=(-.02, .33, .02), spine=(4, 0, -8), chest=(6, 0, -11), neck=(7, 2, 7), head=(12, 4, 4)))), (.42, dict(hl=(-.17, .05, -.26), cl=20, chest=(4, 0, -9))), (.62, dict(hl=(-.18, .03, -.28), cl=70)), (.86, dict(hl=(.0, .32, .01))), (.94, dict(hl=(.0, .32, .055), hr=(.13, .25, .105), chest=(7, 0, -12))), (1.14, dict(hl=(.07, .32, .14), cl=50, neck=(4, 2, 10), head=(5, 5, 12))), (1.24, dict(hl=(.07, .22, .14), wr=(4, 10, 0))), (1.5, AIM)]), events=((.36, 'mag_out'), (.94, 'mag_in'), (1.22, 'rack')))
    clip('inspect', 2.6, keys([(0, AIM), (.4, mix(AIM, dict(hr=(.10, .30, .08), wr=(0, -55, 18), hl=(-.05, .34, .02), neck=(6, 0, 9), head=(14, -4, 8)))), (1.2, dict(wr=(0, -70, 22), hl=(-.12, .30, .16), hr=(.08, .32, .10))), (1.7, dict(wr=(0, 48, -10), hr=(.10, .30, .12), hl=(-.10, .36, .06), head=(13, 6, 10))), (2.6, AIM)]))
    clip('fire_kick', .22, keys([(0, AIM), (.04, mix(AIM, dict(hr=(.118, .235, .19), hl=(-.075, .44, .165), chest=(1, 0, -17), clr=(0, 0, 0)))), (.22, AIM)]))
    GR = dict(hip=(0, 0, -.07), hipr=(4, 0, 28), spine=(4, 0, -4), chest=(2, 0, -8), head=(-2, 0, -14), hr=(.24, .22, .0), hl=(-.24, .22, -.04), er=(.8, -.8, -.6), el=(-.8, -.8, -.6), fr=(.17, -.18, .085), fl=(-.14, .20, .085), pr=(-6, 0, -34), pl=(0, 0, 0), kr=(.4, 1, 0), kl=(-.2, 1, 0), cr=88, cl=70)
    import anim_edge; anim_edge.add(A, GR, breathe)                                    # guards, strikes, blocks: told by the blade
    clip('throw', .62, keys([(0, GR), (.16, mix(GR, dict(hipr=(0, 0, -34), chest=(-4, 0, -34), head=(0, 0, 58), hr=(.40, -.24, .22), hl=(-.20, .40, .14)))), (.27, dict(hip=(0, .12, -.08), hipr=(8, 0, 30), chest=(10, 0, 32), head=(-4, 0, -50), hr=(.14, .58, .20), hl=(-.36, -.08, -.08), cr=6)), (.62, mix(GR, dict(cr=30)))]), events=((.25, 'release'),))
    A.AIM, A.LOW, A.PIS, A.GR, A.breathe = AIM, LOW, PIS, GR, breathe


def finish(A, CR):
    """CR is the crouched pose of anim_combat.py."""
    clip, keys, mix = A.clip, A.keys, A.mix
    AIM, GR = A.AIM, A.GR
    G = lambda **k: mix(GR, k)

    # ------------------------------------------------------------ melee
    hit = lambda *t: tuple(e for x in t for e in ((max(x-.08, .01), 'swing'), (x, 'hit')))
    clip('fin_bulwark', .86, keys([
        (0, GR), (.16, G(hip=(0, -.08, -.20), hipr=(20, 0, -30), chest=(10, 0, -22), head=(-14, 0, 46), hr=(.30, .06, -.02), hl=(-.20, .30, .02), fr=(.18, -.30, .085))),
        (.27, dict(hip=(0, .28, -.18), hipr=(22, 0, 26), spine=(6, 0, 10), chest=(0, 0, 20), head=(-18, 0, -48), hr=(.16, .50, .16), er=(1, .2, -.4), hl=(-.34, .02, -.12), fl=(-.14, .54, .085), fr=(.16, -.30, .13), pr=(-46, 0, -20))),
        (.46, dict(hr=(.18, .48, .18), hip=(0, .29, -.16))), (.86, GR),
    ]), events=hit(.25))
    clip('guard_kick', .58, keys([
        (0, GR), (.13, G(hip=(0, -.04, -.04), hipr=(-6, 0, 6), chest=(6, 0, 0), fr=(.12, .24, .62), pr=(-10, 0, 0), kr=(.2, 1, .8), hr=(.30, .08, .0), hl=(-.30, .20, .06))),
        (.22, dict(hip=(0, .10, .0), hipr=(-22, 0, 10), chest=(18, 0, 0), head=(4, 0, -10), fr=(.10, .84, .92), pr=(34, 0, 0), hr=(.40, -.10, -.08), hl=(-.36, .10, .02))),
        (.34, dict(fr=(.12, .36, .44), hipr=(-4, 0, 8), pr=(0, 0, 0))), (.58, GR),
    ]), events=hit(.21))
    clip('takedown', 1.30, keys([
        (0, mix(CR, dict(hr=(.24, .34, -.04), hl=(-.24, .34, -.04)))),
        (.16, dict(hip=(0, .10, -.10), hipr=(10, 0, 0), spine=(6, 0, 0), chest=(4, 0, 0), head=(-10, 0, 0), hl=(-.10, .46, .16), hr=(.14, .46, .20), cl=60, cr=60, fl=(-.14, .26, .085), fr=(.16, -.14, .085))),
        (.40, dict(hip=(0, .0, -.12), hipr=(-6, 0, -16), chest=(-4, 0, -16), hl=(.04, .34, .16), hr=(.20, .28, .18), er=(1, -.2, -.4))),
        (.74, dict(hip=(0, -.02, -.38), hipr=(22, 0, -10), spine=(18, 0, 0), chest=(14, 0, -6), head=(-10, 0, 0), hl=(-.06, .40, -.10), hr=(.18, .42, -.12), fl=(-.16, .26, .085), fr=(.18, -.24, .14), pr=(-50, 0, -20))),
        (1.0, dict(hl=(-.14, .40, -.34), hr=(.20, .40, -.34))), (1.30, mix(CR, {})),
    ]), events=((.20, 'grab'), (.72, 'down')))

    # ------------------------------------------------------------ guns
    clip('inspect_long', 3.4, keys([
        (0, AIM),
        (.38, mix(AIM, dict(chest=(3, 0, -9), neck=(5, 0, 8), hr=(.12, .30, .02), wr=(-10, -62, 16), hl=(-.10, .34, .02), wl=(0, -30, 0), cl=20, head=(16, -4, 6)))),
        (.95, dict(hr=(.10, .32, .07), wr=(-6, -78, 26), hl=(-.02, .42, .10), head=(15, -8, 4))),
        (1.25, dict(hl=(.10, .40, .16), cl=60)), (1.45, dict(hl=(.04, .28, .13), cl=70)), (1.60, dict(hl=(.10, .40, .16))),
        (2.05, dict(wr=(8, 54, -14), hr=(.10, .28, .10), hl=(-.14, .34, .08), cl=30, head=(14, 8, 8), chest=(3, 0, -7))),
        (2.65, dict(wr=(6, 60, -20), hr=(.09, .30, .13), head=(12, 9, 9))),
        (3.05, dict(wr=(4, -8, 0), hr=(.13, .24, .06), hl=(-.08, .40, .08), head=(5, 2, 13))), (3.4, AIM),
    ]), events=((1.42, 'check'), (1.60, 'check')))
    clip('inspect_pistol', 2.6, keys([
        (0, A.PIS),
        (.34, mix(A.PIS, dict(hr=(.10, .30, .08), wr=(-20, -60, 10), hl=(-.20, .16, -.20), cl=30, head=(16, -6, -6)))),
        (.90, dict(hr=(.08, .32, .14), wr=(-30, -84, 20))),
        (1.15, dict(hl=(.02, .30, .16), cl=60)), (1.30, dict(hl=(.02, .22, .15))), (1.42, dict(hl=(.0, .30, .16))),
        (1.80, dict(wr=(0, 70, -10), hr=(.10, .32, .12), hl=(-.20, .18, -.16), head=(12, 8, -4))), (2.6, A.PIS),
    ]), events=((1.28, 'check'), (1.42, 'check')))
    clip('fire_mode', .42, keys([(0, AIM), (.12, mix(AIM, dict(hl=(.04, .28, .12), cl=60, wr=(4, 14, 4), head=(12, 4, 14)))), (.20, dict(hl=(.05, .25, .125))), (.42, AIM)]), events=((.18, 'check'),))
