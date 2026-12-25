"""The body of a hero (heroes/base_f2, a strong woman) as distance volumes in the pose its skeleton is bound in, so that armour can be cut to her: same data, same traits, same fit as Art/cast.py.
Coordinates are those of Tools/concept (metres, z up, looks along +y, right hand at +x). The game has (x, z, y)."""
import os, sys, types
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); sys.path[:0] = [os.path.join(TOOLS, 'concept'), TOOLS]
# Art/sdf.py asks for a mesh reducer when it is loaded. Nothing here uses it (reduce() in armour.py does that work), and not every PC lets it run.
sys.modules.setdefault('fast_simplification', types.ModuleType('fast_simplification'))
import numpy as np
import folk, human as H
from sd import V, nrm
TRAITS = dict(gender=0, age=.66, muscle=.85, weight=.58, race=(1, 1, .6), proportions=.65, breast=.4, details={'eyes/eye-scale-incr': .4, 'head/head-square': .3, 'cheek/cheek-bones-incr': .3})

class Still(folk.Person):
    """The fitted body counts as the rest pose, so everything that is cut in the rest pose is already where the game wants it."""
    def __init__(s, traits=TRAITS, res=1.0):
        import pickle; f = folk.CACHE+'/still_f2.pkl'; s.tone = 'light'; s.res = res; s.pose = {}; s.lookat = (0, 0); s.traits = traits
        fit = H.Fit(H.shape(**traits)); s.fit = fit; v = fit.v; s.height = float(np.ptp(v[np.unique(H.F[H.faces('body')])][:, 2])); s.rest = s.v = v; I = np.eye(3)
        s.J = {b: v[H.JOINTS[b]].mean(0) for b in folk.ORDER if b in H.JOINTS}; s.J.setdefault('Root', V(0, 0, 0)); s.jp = dict(s.J); s.R = {b: I for b in folk.ORDER}; s.S = {b: I for b in folk.ORDER}; s.T = {b: (s.jp.get(b, V(0, 0, 0)), I) for b in folk.ORDER}; s.fing = {}
        for q, sx in (('r', 1), ('l', -1)): d = nrm(s.J[f'middle_01_{q}']-s.J[f'hand_{q}']); a = nrm(s.J[f'index_01_{q}']-s.J[f'pinky_01_{q}']); p = nrm(np.cross(d, a)); s.fing[q] = (d, a, p if p@V(-sx, 0, -.6) > 0 else -p)
        if os.path.exists(f): s.raw, s.eye0 = pickle.load(open(f, 'rb'))
        else: s._bake(); pickle.dump((s.raw, s.eye0), open(f, 'wb'), protocol=4)
        s._nodes()
