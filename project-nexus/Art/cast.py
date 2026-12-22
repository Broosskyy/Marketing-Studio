"""Traits and looks of the characters. Everything here is our own mix; no real person is a model."""
import numpy as np

JUNO = dict(
    traits=dict(gender=0, age=.5, muscle=.62, weight=.42, race=(2, 1, .7), proportions=.85, breast=.3, details={
        'eyes/eye-scale-incr': .85, 'eyes/eye-height2-incr': .35, 'eyes/eye-corner2-up': .35, 'head/head-oval': .4, 'head/head-fat-decr': .55, 'head/head-invertedtriangular': .45, 'head/head-scale-horiz-decr': .15, 'nose/nose-scale-horiz-decr': .35, 'nose/nose-scale-vert-decr': .25,
        'nose/nose-point-up': .35, 'nose/nose-scale-depth-decr': .2, 'mouth/mouth-upperlip-volume-incr': .10, 'mouth/mouth-scale-horiz-incr': .1, 'chin/chin-width-decr': .35, 'chin/chin-prominent-incr': .15, 'cheek/cheek-bones-incr': .45, 'neck/neck-scale-horiz-decr': .2}),
    look=dict(skin=(.79, .575, .455), hair=(.47, .20, .115), iris=(.20, .40, .34), brow=(.34, .17, .11), brow_thick=.62, freckles=.9, blush=.55, lips=(.69, .39, .35), style='bob', seed=3, liner=.55))
TEO = dict(
    traits=dict(gender=1, age=.5, muscle=.55, weight=.38, race=(1, .3, 1.4), proportions=.8, details={'eyes/eye-scale-incr': .5, 'head/head-fat-decr': .4, 'nose/nose-scale-vert-decr': .15, 'chin/chin-width-incr': .15, 'cheek/cheek-bones-incr': .3}),
    look=dict(skin=(.80, .60, .46), hair=(.12, .10, .10), iris=(.26, .16, .09), brow=(.09, .07, .06), brow_thick=.8, brow_arch=.6, lips=(.68, .44, .39), style='quiff', seed=5, beard=.35, blush=.35, liner=.15, lash=.7, lip_strength=.5))
ROOK = dict(
    traits=dict(gender=0, age=.68, muscle=.70, weight=.50, race=(.3, 2, 0), proportions=.8, breast=.3, details={'eyes/eye-scale-incr': .45, 'head/head-square': .25, 'chin/chin-width-incr': .2, 'cheek/cheek-bones-incr': .5, 'mouth/mouth-lowerlip-volume-incr': .1}),
    look=dict(skin=(.42, .275, .205), hair=(.17, .15, .145), iris=(.20, .115, .06), brow=(.06, .045, .04), lips=(.44, .24, .22), style='bun', seed=7, old=.35, blush=.25, liner=.4, scar=((.030, .026), (.052, -.030))))
VANE = dict(
    traits=dict(gender=1, age=.80, muscle=.60, weight=.45, race=(2, 0, .2), proportions=.85, details={'eyes/eye-scale-incr': .25, 'head/head-rectangular': .3, 'head/head-fat-decr': .5, 'nose/nose-hump-incr': .4, 'nose/nose-scale-vert-incr': .15, 'chin/chin-prominent-incr': .4, 'chin/chin-width-incr': .25, 'cheek/cheek-bones-incr': .5}),
    look=dict(skin=(.80, .635, .55), hair=(.62, .60, .58), iris=(.36, .42, .46), brow=(.42, .39, .37), brow_arch=.8, lips=(.66, .46, .42), style='swept', seed=9, old=.8, beard=.45, blush=.3, liner=.1, lash=.6, tired=.6, lip_strength=.5))
ONDRA = dict(
    traits=dict(gender=0, age=.86, muscle=.5, weight=.68, race=(1.5, .4, .4), proportions=.5, breast=.5, details={'eyes/eye-scale-incr': .3, 'head/head-round': .4, 'nose/nose-scale-horiz-incr': .2, 'chin/chin-width-incr': .2}),
    look=dict(skin=(.74, .545, .44), hair=(.55, .52, .49), iris=(.24, .18, .11), brow=(.32, .27, .24), lips=(.62, .38, .35), style='curls', seed=11, old=.9, blush=.8, liner=.1, tired=.5))

# People of Meridian and the Syndicate. Faces of the troops are hidden, so they stay simple.
def person(gender, age, race, hair, style, seed, wear, skin, muscle=.5, weight=.45, prop=.6, details=None, **look):
    t = dict(gender=gender, age=age, muscle=muscle, weight=weight, race=race, proportions=prop, details=dict({'eyes/eye-scale-incr': .4}, **(details or {})))
    if gender < .5:
        t['breast'] = .35
    return dict(traits=t, wear=wear, look=dict(dict(skin=skin, hair=hair, iris=(.28, .20, .12), brow=tuple(h*.72 for h in hair), brow_thick=.8 if gender < .5 else 1., style=style, seed=seed, hair_density=.62, liner=.3 if gender < .5 else .1, lash=.9 if gender < .5 else .6, lips=tuple(np.clip(np.array(skin)*np.array([.90, .68, .72]), 0, 1))), **look))


JUNO.update(wear='courier')
TEO.update(wear='mechanic')
ROOK.update(wear='officer')
VANE.update(wear='tycoon')
ONDRA.update(wear='keeper')
ONDRA['look']['neckline'] = .10
CAST = dict(juno=JUNO, teo=TEO, rook=ROOK, vane=VANE, ondra=ONDRA)
CAST.update(
    citizen_a=person(0, .42, (0, 2, .3), (.10, .08, .08), 'pony', 21, 'c_jogger', (.46, .30, .22), .6, .4, .8),
    citizen_b=person(1, .62, (2, .4, .2), (.24, .16, .11), 'crop', 22, 'c_suit', (.77, .58, .47), .55, .55, .6, beard=.5),
    citizen_c=person(0, .52, (.3, .2, 2), (.13, .10, .10), 'long', 23, 'c_dress', (.82, .65, .53), .45, .42, .75, {'mouth/mouth-upperlip-volume-incr': .1}),
    citizen_d=person(1, .56, (.2, 2, .2), (.09, .075, .07), 'afro', 24, 'c_worker', (.38, .245, .18), .75, .5, .7, beard=.6),
    citizen_e=person(1, .92, (1.6, .2, .8), (.80, .78, .75), 'undercut', 25, 'c_elder', (.76, .575, .475), .35, .5, .35, old=.95, beard=.34, tired=.6),
    citizen_f=person(0, .44, (1.4, .8, .6), (.64, .20, .38), 'undercut', 26, 'c_punk', (.74, .55, .45), .55, .45, .7, liner=.9, piercing=1),
    citizen_g=person(0, .72, (1.2, 1., .3), (.40, .33, .29), 'bob', 27, 'c_coat', (.62, .435, .34), .45, .55, .55, old=.5),
    citizen_h=person(1, .40, (1, .4, 1.8), (.15, .12, .11), 'quiff', 28, 'c_street', (.79, .60, .47), .5, .35, .7),
    trooper_a=person(.9, .55, (1, 1, 1), (.15, .12, .10), 'buzz', 31, 'trooper', (.6, .44, .35), .72, .5, .85),
    trooper_b=person(1, .6, (1, 1, 1), (.15, .12, .10), 'buzz', 32, 'trooper', (.6, .44, .35), .95, .68, .6),
    trooper_c=person(.15, .5, (1, 1, 1), (.15, .12, .10), 'buzz', 33, 'trooper', (.6, .44, .35), .6, .4, .9),
    cindermail=dict(traits=dict(VANE['traits'], muscle=.95, weight=.6), look=dict(VANE['look'], style='buzz'), wear='postmaster'))
for k in 'abc':
    CAST['trooper_'+k]['wear_args'] = dict(kind=k)
    CAST['trooper_'+k]['masked'] = True
CAST['cindermail']['masked'] = True
for k in ('trooper_a', 'trooper_b', 'trooper_c', 'cindermail'):                # a balaclava, not skin, under the helmet
    CAST[k]['look'] = dict(CAST[k]['look'], skin=(.075, .072, .078), lips=(.075, .072, .078), blush=0, beard=0)
for k in ('citizen_b', 'citizen_c', 'citizen_h', 'citizen_d'):
    CAST[k]['look']['neckline'] = .10
for k, x in dict(teo=.36, ondra=.385, citizen_c=.215, citizen_d=.33, citizen_h=.24).items():     # skin of the arm starts inside the sleeve
    CAST[k]['look']['arms'] = x

# Bodies of the character editor. Painted in a light tone; the game tints skin, hair, eyes and cloth.
EDIT = dict(skin=(.84, .665, .565), hair=(.86, .84, .82), hair_root=(.20, .17, .15), iris=(.62, .60, .56), brow=(.26, .20, .165), lips=(.74, .47, .44), blush=.35, seed=3, scalp=.42)
BASES = dict(
    base_f1=dict(traits=dict(gender=0, age=.48, muscle=.55, weight=.42, race=(1, 1, 1), proportions=.8, breast=.35, details={'eyes/eye-scale-incr': .6, 'head/head-oval': .3, 'head/head-fat-decr': .3}),
                 look=dict(EDIT, brow_thick=.7, liner=.35), hair=('bob', 'long', 'pony', 'afro', 'undercut'), wear=('c_jogger', 'c_punk', 'officer')),
    base_f2=dict(traits=dict(gender=0, age=.66, muscle=.85, weight=.58, race=(1, 1, .6), proportions=.65, breast=.4, details={'eyes/eye-scale-incr': .4, 'head/head-square': .3, 'cheek/cheek-bones-incr': .3}),
                 look=dict(EDIT, brow_thick=.85, liner=.2, old=.3, arms=.215, neckline=.10), hair=('bun', 'curls', 'crop', 'bob'), wear=('c_worker', 'c_coat', 'c_dress')),
    base_m1=dict(traits=dict(gender=1, age=.48, muscle=.6, weight=.42, race=(1, 1, 1), proportions=.8, details={'eyes/eye-scale-incr': .45, 'head/head-fat-decr': .35}),
                 look=dict(EDIT, brow_thick=.95, liner=.05, lash=.6, arms=.24, neckline=.06), hair=('quiff', 'crop', 'swept', 'afro', 'undercut'), wear=('mechanic', 'c_street', 'c_punk')),
    base_m2=dict(traits=dict(gender=1, age=.70, muscle=.88, weight=.62, race=(1, 1, .7), proportions=.6, details={'eyes/eye-scale-incr': .3, 'head/head-square': .35, 'chin/chin-width-incr': .3}),
                 look=dict(EDIT, brow_thick=1.05, liner=.05, lash=.6, old=.35, beard=.55, arms=.33, neckline=.10), hair=('crop', 'swept', 'curls', 'long'), wear=('c_worker', 'c_suit', 'tycoon')))
