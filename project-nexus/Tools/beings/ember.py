"""The ember giant: broken basalt plates over a molten core, organ pipes of hexagonal columns on the shoulders, fists like boulders. Four metres.
  python ember.py [quick]   writes Resources/Models/beings/ember.nxm, two levels of detail, on the joints of people in the proportions of a giant, so the heavy clips of the game move it.
Plates are made from points on the smooth body: every point owns the rock around it, cuts it flat and lifts it a little; where two of them meet a crack opens down to the core. No Blender."""
from armour import *
from sd import N as Node

def joints():
    """Same names, same directions between the joints as people, other lengths: clips store turns only."""
    j = {'hips': (None, (0, 0, 1.72)), 'spine': ('hips', (0, -.03, 1.95)), 'chest': ('spine', (0, -.04, 2.32)), 'neck': ('chest', (0, .14, 2.98)), 'head': ('neck', (0, .26, 3.08))}
    for q, s in (('r', 1), ('l', -1)):
        a = V(.90, -.02, 2.90); f = a+nrm(V(.168, -.010, -.224))*.86; h = f+nrm(V(.150, .026, -.200))*.98; m = lambda v: tuple(V(v)*V(s, 1, 1))
        j.update({f'clav_{q}': ('chest', m((.18, 0, 2.94))), f'arm_{q}': (f'clav_{q}', m(a)), f'fore_{q}': (f'arm_{q}', m(f)), f'hand_{q}': (f'fore_{q}', m(h)), f'fing_{q}': (f'hand_{q}', m(h+V(.20, .05, -.28))), f'thumb_{q}': (f'hand_{q}', m(h+V(.07, .20, -.12))),
                  f'thigh_{q}': ('hips', m((.44, 0, 1.62))), f'shin_{q}': (f'thigh_{q}', m((.46, .02, .92))), f'foot_{q}': (f'shin_{q}', m((.47, -.03, .25))), f'toe_{q}': (f'foot_{q}', m((.49, .33, .08)))})
    return j
J = joints()
class Frame:
    """What the writer of armour.py wants to know about a body."""
    class fit: names = list(J); bones = [(n, p, V(*c)) for n, (p, c) in J.items()]; w = None
at = lambda n: V(*J[n][1])
def hot(p):
    """0 cold, 1 where it burns: the middle of the chest, both forearms and fists, the mouth."""
    q = np.abs(p*V(1, 0, 0)).sum(-1); g = lambda c, r: np.exp(-(((np.stack([q, p[..., 1], p[..., 2]], -1)-V(*c))/V(*r))**2).sum(-1)); return np.clip(.10+1.0*g((0, .55, 2.52), (.62, .6, .55))+.62*g(at('hand_r')+V(.12, 0, -.2), (.6, .6, .62))+.35*g((.46, .1, .1), (.5, .6, .35))+.25*g((0, -.5, 2.7), (.8, .5, .7)), 0, 1)

class Rock(Node):
    def __init__(s, n, gap=.42, seed=1, depth=.17, lift=.07, wide=1.):
        s.n, s.depth, s.wide = n, depth, wide; s.lo, s.hi = n.lo-.14, n.hi+.14; r = np.random.default_rng(seed); v, f = surface(n, .05); pts = v[r.permutation(len(v))]; keep = []
        for p in pts:       # points at least gap apart, each one somewhere else on the skin
            if not keep or (((V(keep)-p)**2).sum(1) > (gap*r.uniform(.72, 1.25))**2).all(): keep.append(p)
        s.c = np.array(keep); k = slope(n, s.c); s.g = np.array([nrm(a+r.normal(0, .17, 3)) for a in k]); s.lift = r.uniform(-.35, 1., len(s.c))*lift; s.t = cKDTree(s.c)
    def ev(s, x):
        x = np.asarray(x, float); w = x+.035*np.sin(x[..., [1, 2, 0]]*9+V(1, 4, 2))+.018*np.sin(x[..., [2, 0, 1]]*21); d, i = s.t.query(w.reshape(-1, 3), k=2); y = x.reshape(-1, 3); a, b = i[:, 0], i[:, 1]; o = s.n.ev(y)
        flat_ = ((y-s.c[a])*s.g[a]).sum(1)-s.lift[a]; rock = np.maximum(o-.10, flat_*.92); mid = (d[:, 1]**2-d[:, 0]**2)/(2*np.maximum(np.linalg.norm(s.c[a]-s.c[b], axis=1), 1e-6)); h = hot(y); crack = mid-s.wide*(.012+.052*h)*(1+.5*np.sin(y[:, 0]*17+y[:, 2]*13))
        rock = np.maximum(rock, o-.055-mid*.75); cut = np.maximum(crack, -(o+s.depth)); return np.maximum(rock, -cut).reshape(x.shape[:-1])
def hexa(c, r, h, tilt, turn): p = [(r*np.cos(a), r*np.sin(a)) for a in np.arange(6)*np.pi/3+turn]; return ext([(x, y) for x, y in p], h/2, r=.006).at(V(*c), look(tilt))

def body():
    parts = []; core = []
    def rock(bone, n, gap, seed, cell=.047, **k): parts.append((Rock(n, gap, seed, **k), 'crust', bone, cell, False)); core.append((n.grow(-.070), 'magma', bone, .085, True))
    rock('chest', U(.16, ell((0, -.06, 2.60), (.92, .60, .56)), Sym(ell((.56, -.04, 2.84), (.46, .46, .36))), ell((0, -.32, 2.92), (.66, .42, .40))), .44, 3)
    rock('spine', ell((0, .0, 2.08), (.60, .47, .38)), .34, 4); rock('hips', U(.10, ell((0, 0, 1.70), (.60, .44, .30)), Sym(ell((.36, 0, 1.60), (.30, .34, .26)))), .34, 5)
    head = U(.06, ell((0, .42, 3.20), (.32, .33, .31)), ell((0, .60, 3.02), (.27, .22, .15)), ell((0, .68, 3.365), (.33, .15, .085))); eyes = Sym(ell((.145, .78, 3.235), (.115, .17, .048), rot(0, -16))); mouth = ell((0, .84, 3.05), (.17, .13, .034)); parts.append((C(.01, Rock(head, .22, 8, depth=.10, lift=.035, wide=.5), eyes, mouth), 'crust', 'head', .034, False)); core.append((head.grow(-.045), 'magma', 'head', .05, True))
    parts.append((U(.004, Sym(ell((.145, .70, 3.235), (.098, .045, .036), rot(0, -16)))), 'eye', 'head', .022, True))
    for q, s in (('r', 1), ('l', -1)):
        m = V(s, 1, 1); a, f, h = at('arm_'+q), at('fore_'+q), at('hand_'+q); d = nrm(h-f); u = nrm(f-a)
        rock('arm_'+q, U(.10, ell(a+V(s*.10, 0, .02), (.47, .47, .43)), cone(a, f-u*.06, .30, .25)), .38, 11+s, cell=.045); rock('fore_'+q, U(.08, cone(f+d*.02, h-d*.10, .29, .43), ell(f, (.31, .31, .31))), .36, 21+s, cell=.045)
        fist = U(.05, ell(h+d*.26, (.41, .43, .38), look(d)), *[ell(h+d*.50+V(s*(.02*i-.03), .30-.20*i, .02*abs(i-1.5)), (.17, .125, .17)) for i in range(4)], ell(h+d*.22+V(-s*.10, .42, -.02), (.15, .20, .15))); rock('hand_'+q, fist, .30, 31+s, cell=.042)
        t, k, o = at('thigh_'+q), at('shin_'+q), at('foot_'+q); rock('thigh_'+q, cone(t-V(0, 0, .02), k+V(0, 0, .10), .36, .29), .34, 41+s); rock('shin_'+q, U(.07, cone(k, o+V(0, 0, .08), .29, .36), ell(k+V(0, .10, .02), (.25, .24, .24))), .33, 51+s)
        foot = I(.02, U(.08, ell(o+V(0, .12, -.08), (.37, .50, .24)), *[ell(o+V(s*(.21*i-.20), .54-.05*abs(i-1), -.14), (.145, .20, .13)) for i in range(3)]), box((0, 0, .5), (3, 3, .5))); rock('foot_'+q, foot, .32, 61+s)
        # organ pipes: tall on the outside of the left shoulder, shorter on the right, a ridge down the back
        r = np.random.default_rng(70+s); big = 1.25 if s < 0 else .78; col = []; ember = []
        for i in range(30):
            gx, gy = i % 6, i//6; x = (gx-2.5)*.165+(.08 if gy % 2 else 0); y = (gy-2)*.145-.10; e = (x/.52)**2+((y+.10)/.40)**2
            if e > 1: continue
            L = big*(1-e*.72)*r.uniform(.46, .86)+.10; b = a+V(s*(.10+x), y, .30-.16*e); w = nrm(V(s*(.34+.55*x), -.42+.5*y, 1.)); col.append(hexa(b+w*(L*.5-.12), .092, L+.24, w, .3)); ember.append(hexa(b+w*(L+.002), .060, .030, w, .3))
        parts.append((U(0, *col), 'column', 'arm_'+q, .036, False)); parts.append((U(0, *ember), 'magma', 'arm_'+q, .04, True))
    r = np.random.default_rng(9); ridge = []
    for i in range(18): t = (i//3)/5; s = i % 3-1; b = V(s*.165+.03*r.normal(), -.60-.14*np.sin(t*2.4)+.06*abs(s), 3.10-.95*t+.07*(s != 0)); w = nrm(V(s*.34, -1, .80-.35*t)); L = r.uniform(.30, .44)*(1.35-.35*abs(s))*(1-.5*t); ridge.append(hexa(b+w*L*.4, .080, L+.2, w, r.random()))
    parts.append((U(0, *ridge), 'column', 'chest', .036, False)); return parts+core

def chunk():
    """A loose piece for throwing, about a metre."""
    n = U(.10, ell((0, 0, 0), (.46, .40, .37)), ell((.20, .06, .12), (.30, .28, .27)), ell((-.18, -.10, -.08), (.32, .30, .26))); global hot; was, hot = hot, lambda p: np.full(p.shape[:-1], .62); r = [(Rock(n, .34, 5), 'crust', None, .06, False), (n.grow(-.07), 'magma', None, .09, True)]; return r, was

if __name__ == '__main__':
    t = time.time(); a = [x for x in sys.argv[1:] if x != 'quick'] or ['body', 'rock']
    if 'body' in a: write('ember', body(), Frame(), lods=((1.9, ''), (3.8, '_lod1')), pre='ember_', big=2.3)
    if 'rock' in a: write('ember_rock', chunk()[0], None, lods=((1., ''),), pre='ember_', big=2.3)
    print(f'{time.time()-t:.0f} s')
