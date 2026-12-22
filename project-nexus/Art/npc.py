"""Citizens of Meridian, light meshes on the hero skeleton."""
import sys, numpy as np, nx, juno as J
from sdf import *
import body as B
from body import W, E, K, FD, UD
def coat(p, hem, flare=.10, loose=.012):
    q = sym(p); b = smin(B.torso(q), B.limbs(q), .035); leg = cone(q, (.04, -.01, 1.0), (.065, -.01, .35), .145, .145+flare); d = smin(b-.018-loose, np.maximum(leg, q[..., 2]-1.0), .06)-.004*noise(p, 18, 2)-.004*np.sin(np.arctan2(q[..., 0], q[..., 1])*14)*np.clip(1.0-q[..., 2], 0, .4)*2
    d = smax(d, hem-q[..., 2]-3*np.clip(q[..., 0]-.26, 0, 1), .008); d = smax(d, np.where(q[..., 0] > .25, (q-W)@FD+.02, -1), .006); d = smax(d, -cone(q, (0, -.03, 1.44), (0, -.012, 1.62), .066, .08), .008); return smax(d, -np.maximum(q[..., 0]-(.004+.12*np.clip(q[..., 2]-1.40, 0, .1)), -q[..., 1]), .006)
def trousers(p): q = sym(p); d = smin(B.torso(q), B.legs(q), .045)-.013-.012*np.clip((.95-q[..., 2])/.5, 0, 1)-.004*noise(p, 20, 6); return smax(smax(d, q[..., 2]-1.075, .006), .262-q[..., 2], .006)
def build(kind):
    nx.reset(); m = nx.Model(kind); m.bones = B.BONES; w = {}
    def L(ob, bones): v = verts(ob); w[ob.name] = B.rigid(v, bones) if isinstance(bones, str) else B.weights(v, bones); m.add(ob, ob.name)
    male = kind in ('citizen_b', 'citizen_d'); sk = {'citizen_a': 'skin_light', 'citizen_b': 'skin_dark', 'citizen_c': 'skin', 'citizen_d': 'skin_light'}[kind]
    L(mesh('head', J.head, (-.1, -.12, 1.46), (.1, .13, 1.81), .003, 2600, sk), ('neck', 'head', 'chest')); L(mesh('eyes', lambda q: sphere(q, J.EYE, J.ER), (.01, .045, 1.645), (.05, .09, 1.69), .002, 160, 'eye_white', mirror_x=True), 'head')
    L(mesh('iris', lambda q: np.maximum(np.maximum(sphere(q, J.EYE, J.ER+.0009), length((q-V(*J.EYE))*V(1, 0, 1))-.0062), .066-q[..., 1]), (.018, .06, 1.655), (.045, .09, 1.682), .001, 120, 'iris', mirror_x=True), 'head')
    L(mesh('brows', lambda q: curve(q, [(.0125, .0875, 1.6945), (.028, .0850, 1.6995), (.047, .0690, 1.6945)], [.0021, .0028, .0011], .003), (.005, .05, 1.68), (.055, .1, 1.71), .0014, 120, 'hair', mirror_x=True), 'head')
    L(mesh('hands', lambda p: B.hand(p), (.42, -.09, .8), (.68, .13, 1.06), .0036, 700, sk, mirror_x=True), None)
    hairf = lambda k: (lambda p: smax(ellipsoid(p, (0, -.016, 1.708), (.090, .108, .103))-.004*noise(p, 60, 4)-.003*np.sin(np.arctan2(p[..., 0], p[..., 1])*30), -(p[..., 2]-(1.738-1.0*np.clip(.050-p[..., 1], 0, k)-.6*np.clip(np.abs(p[..., 0])-.05, 0, .03))), .008))
    if kind == 'citizen_a':
        L(mesh('hair', lambda p: smin(hairf(.13)(p), ellipsoid(p, (0, -.105, 1.755), (.042, .040, .040))-.003*np.sin(p[..., 2]*260), .01), (-.1, -.17, 1.55), (.1, .1, 1.83), .004, 1900, 'hair_auburn'), 'head'); L(mesh('coat', lambda p: coat(p, .62), (-.52, -.3, .55), (.52, .3, 1.54), .0065, 4200, 'cloth_teal'), None); L(mesh('sash', lambda p: np.maximum(shell(coat(p, .5), -.004, .014, .003), np.abs(p[..., 2]-1.11)-.030), (-.25, -.22, 1.05), (.25, .22, 1.17), .004, 1100, 'cloth_ochre'), ('hips', 'spine'))
    elif kind == 'citizen_b':
        L(mesh('hair', hairf(.05), (-.1, -.13, 1.6), (.1, .1, 1.83), .004, 1300, 'hair'), 'head'); L(mesh('coat', J.jacket, (-.56, -.2, .88), (.56, .2, 1.54), .0065, 4200, 'cloth_ochre'), None); L(mesh('shirt', J.shirt, (-.19, -.13, 1.0), (.19, .13, 1.53), .006, 1200, 'cloth_cream'), None)
        L(mesh('cap', lambda p: smin(smax(ellipsoid(p, (0, -.018, 1.750), (.096, .112, .058), (-6, 0, 0)), 1.735-p[..., 2]-.05*p[..., 1], .008), box(p, (0, .095, 1.745), (.060, .042, .005), .005, (-14, 0, 0)), .012), (-.12, -.15, 1.70), (.12, .16, 1.83), .004, 1100, 'cloth_dark'), 'head')
    elif kind == 'citizen_c':
        L(mesh('coat', lambda p: coat(p, .28, .05, .018), (-.55, -.32, .22), (.55, .32, 1.54), .0075, 4200, 'cloth_cream'), None)
        def hood(p): q = p-V(0, -.022, 1.70); d = ellipsoid(q, (0, 0, 0), (.108, .128, .130)); d = smin(d, cone(p, (0, -.03, 1.60), (0, -.02, 1.47), .100, .125), .03); d = shell(d, -.008, .004, .004); return smax(d, -ellipsoid(p, (0, .115, 1.675), (.072, .09, .105)), .008)
        L(mesh('hood', hood, (-.16, -.19, 1.42), (.16, .16, 1.86), .005, 2400, 'cloth_jacket'), ('neck', 'head', 'chest')); L(mesh('hair', hairf(.05), (-.1, -.13, 1.6), (.1, .1, 1.83), .005, 700, 'hair'), 'head'); L(mesh('sash', lambda p: np.maximum(shell(coat(p, .2, .05, .018), -.002, .012, .003), np.abs(p[..., 2]-1.08-.18*p[..., 0])-.022), (-.25, -.22, 1.0), (.25, .22, 1.17), .005, 700, 'leather'), ('hips', 'spine'))
    else:
        L(mesh('hair', lambda p: smin(hairf(.07)(p), smax(smax(J.head(p)-.006-.002*noise(p, 90, 3), p[..., 2]-1.632-.5*np.clip(np.abs(p[..., 0])-.03, 0, .06), .004), smax(.005-p[..., 1], 1.555-p[..., 2], .004), .004), .008), (-.1, -.13, 1.52), (.1, .12, 1.83), .0032, 2600, 'hair'), 'head'); L(mesh('shirt', lambda p: smax(smax(smin(B.torso(sym(p)), B.limbs(sym(p)), .035)-.016-.004*noise(p, 22, 5), 1.0-p[..., 2], .006), -cone(p, (0, -.03, 1.44), (0, -.012, 1.62), .062, .08), .006), (-.56, -.2, .88), (.56, .2, 1.54), .0065, 3800, 'cloth_cream'), None)
        L(mesh('apron', lambda p: smax(shell(smin(B.torso(sym(p)), cone(sym(p), (.04, .02, 1.0), (.06, .03, .55), .13, .15), .05), .020, .030, .004), inter3(-(p[..., 1]-.02), .60-p[..., 2], p[..., 2]-1.40+.4*np.abs(p[..., 0])), .006), (-.25, 0, .55), (.25, .25, 1.45), .006, 1900, 'leather'), None)
    if kind != 'citizen_c': L(mesh('trousers', trousers, (-.24, -.2, .24), (.24, .18, 1.10), .007, 2800, 'cloth_dark'), None)
    L(mesh('boots', J.boots, (.03, -.14, .0), (.21, .24, .37), .006, 900, 'leather_dark', mirror_x=True), None)
    m.export('heroes', ao_rays=16, ao_dist=.35, weights=w); return m
def inter3(*r): return np.max(r, 0)
if __name__ == '__main__':
    for i, k in enumerate(('citizen_a', 'citizen_b', 'citizen_c', 'citizen_d')):
        m = build(k); 
        if '-p' in sys.argv: nx.preview('', target=(0, 0, .92), dist=4.4, yaw=28, pitch=5, size=(420, 760), lens=62, path=f'/tmp/claude-0/s/301003052704/scratchpad/n{i}.png', samples=10)
