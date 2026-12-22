"""Traits and looks of the characters. Everything here is our own mix; no real person is a model."""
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
CAST = dict(juno=JUNO, teo=TEO, rook=ROOK, vane=VANE, ondra=ONDRA)
