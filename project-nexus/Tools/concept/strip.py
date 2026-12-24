"""Transformation strips of the pilots: four to six stages, every pilot with its own process. python strip.py proof|final <ids>
A stage is an ordinary figure (Fig); the first one is always the same kind of person: the courier in plain clothes."""
import json, os, subprocess, sys, time
import numpy as np
import make, sd, folk, kit, coiff, drape, mats as m, card, studio
from sd import *
from kit import *
GREY = make.GREY
STAND = dict(hips=(0, 0, -.02), turn=(0, 0, 6), spine=(2, 0, 2), chest=(0, 0, 2), neck=(4, 0, 0), head=(0, 0, 2), arm_r=dict(at=(.30, .06, .84), pole=(1, -.6, 0), dir=(-.05, .2, -1), palm=(-1, .1, 0)), hand_r='relax', arm_l=dict(at=(-.29, .10, .86), pole=(-1, -.6, 0), dir=(.05, .25, -1), palm=(1, .1, 0)), hand_l='relax', leg_r=dict(at=(.13, .05, .08), yaw=-14), leg_l=dict(at=(-.12, -.05, .08), yaw=10))
def pose(**k): return {**STAND, **k}

def courier(f, P=None, po=None, cut=lambda n: n, head=True, bag=True, height=1.74, look=(0, 0)):
    """Plain clothes of the courier on a person. cut wraps every part (for bodies that are already dissolving)."""
    P = P or folk.Person(dict(gender=.45, age=.45, muscle=.45, weight=.35, race=(.4, .25, .35)), height=height, look=look, pose=po or STAND); g = Fig('x'); ja = m.cloth('#7d8578', '#727a6d', weave=900, scale=1.1); tr = m.cloth('#4a4d54', scale=1.1); lea = m.leather('#7a5535')
    if head: P.dress(g, m.skin('tan'), iris='#4a3524', body=False); hr = m.strands('#2f221a', .4); g.add(coiff.brows(P), hr); g.add(coiff.grow(P, coiff.scalp, coiff.tangent(P, (.2, -1, .1), .1), .055, n=2000, r=.0020, layers=.008, stand=.3, stick=.6, grav=.1), hr)
    trousers(g, P, tr, .10, 1.0, .016, .014); shirt(g, P, ja, .90, 1.49, 1.92, .017, fold=folds(50, 14), soft=.95); g.add(P.wear(.024, U(0, box((0, 0, 1.485*P.height/1.75), (.10, .3, .022))), None, soft=.9), ja); g.add(P.wear(.0215, box((0, .2, 1.2), (.006, .2, .34)), None, soft=.95), m.metal('#a9a59a', .4)); boots(g, P, lea, .13, .012, shoe=True, sole=m.rubber('#cfc8b8'))
    if bag:   # the bag is the one thing the courier keeps in every shape
        q = P.at('pelvis', (-.225, .03, -.02)); R = P.R['pelvis']; g.add(U(.006, box(q, (.050, .125, .100), .02, R), box(q+R@V(-.006, 0, .045), (.056, .130, .060), .015, R)), m.leather('#8a5a30'), (q, R)); g.add(P.on('spine_03', tube([V(.120, .02, 1.475), V(.04, .150, 1.36), V(-.10, .165, 1.16), V(-.205, .08, .99)], .013, smooth=7)), lea); g.add(P.on('spine_03', tube([V(.120, .02, 1.475), V(.05, -.12, 1.34), V(-.10, -.14, 1.14), V(-.20, -.02, .99)], .013, smooth=7)), lea)
    for n, mt, fr in g.parts: f.add(cut(n), mt, fr)
    f.P = P; return P
def new(w, h=1.8): f = Fig('strip', h, **{k: w[k] for k in ('az', 'target', 'frame')}); return f
def only(f, keep):
    """The same figure with some of its parts."""
    f.parts = [p for i, p in enumerate(f.parts) if keep(i, p)]; f._prog = None; return f
def add_man(f, w): f.kw.update(az=w['az'], target=w['target']); return f
def side(*n):
    s = set()
    for x in n: s |= set(range(x[0], x[1]+1)) if isinstance(x, tuple) else {x}
    return lambda i, p: i in s
def noise_cut(expr): return lambda n: C(.0, n, Halfcut(expr))
def outline(P, y=0.0, t=.004):
    """Person as a flat cut-out: silhouette seen from the front."""
    from skimage.measure import find_contours
    n = person_nodes(P); h = .012; a = np.arange(n.lo[0]-.04, n.hi[0]+.04, h); b = np.arange(-.03, n.hi[2]+.04, h); D = np.full((len(a), len(b)), 9.)
    for yy in np.arange(n.lo[1], n.hi[1], .018): x = np.stack(np.meshgrid(a, [yy], b, indexing='ij'), -1)[:, 0].reshape(-1, 3); D = np.minimum(D, n.ev(x).reshape(D.shape))
    c = max(find_contours(D, .012), key=len); c = c[::max(1, len(c)//150)][:-1]; p = np.stack([a[0]+c[:, 0]*h, b[0]+c[:, 1]*h], 1); s = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); return ext(p if s > 0 else p[::-1], t, r=.001, c=(0, y, 0), R=np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1))

S = {}
def strip(id, titel, **w):
    def d(fn): S[id] = (fn, titel, w); return fn
    return d
def fig(id, **k): f = make.REG[id][0](**k); f.id = id; return f

@strip('A1', 'Eid: Jedes Wort schließt ein Teil der Rüstung', az=26, target=(.02, 0, .95), frame=2.20)
def s_a1(w):
    def plain():      # an oath keeps the person: the same body, face and hair as in the armour, in the courier's clothes
        f = new(w); P = folk.Person(dict(gender=.12, age=.56, muscle=.72, weight=.55), height=1.80, look=(0, 0), pose=pose(arm_r=dict(at=(.06, .26, 1.30), pole=(1, -.5, -.4), dir=(-.9, .1, .3), palm=(0, -1, 0)), hand_r='flat', head=(-6, 0, 0))); courier(f, P, head=False); P.dress(f, m.skin('light', age=.35), iris='#6d7f86', body=False); hr = m.strands('#6b4a2c'); f.add(coiff.brows(P, thick=1.1), m.strands('#4c331f'))
        f.add(coiff.grow(P, coiff.scalp, coiff.tangent(P, (0, -1, -.05)), .13, n=2600, layers=.004, grav=.0, r=.0017, stand=.05, stick=1.), hr); f.add(coiff.braid([P.at('head', (np.sin(t)*.086, .006-np.cos(t)*.105, .118+.02*np.cos(t))) for t in np.linspace(-2.6, 2.6, 26)], .015, 11, taper=.1), hr); return f
    yield 'Die Hand aufs Herz', plain
    head = side((0, 7))
    def mail():      # hands and shoes are part of the armour, so this stage brings plain ones
        f = only(fig('A1'), side((0, 10), 18, 19, (37, 42), (60, 63))); f.add(Plain(f.P.hand['r']), m.skin('light', age=.35)); boots(f, f.P, m.leather('#5a3f2a'), .20, .012); return f
    yield '„Ich halte die Tür.“ Kettenhemd', mail
    for t, k in (('Riemen ziehen an, Platten schließen', side((0, 42), (44, 63))), ('Email füllt sich, der Mantel fällt', side((0, 63), (72, 74))), ('Schild und Schwert zuletzt', side((0, 99)))): yield t, (lambda k=k: only(fig('A1'), k))
def courier_fig(w, po=None, **k): f = new(w); courier(f, po=po, **k); return f

@strip('A8', 'Entzünden: Licht für Licht wird sie sichtbar', az=30, target=(.10, .10, 1.02), frame=2.40, light=True)
def s_a8(w):
    def st(lit, dark, key, keep=None):
        f = fig('A8', lit=lit); f.dark = dark; f.kw['light'] = key; return only(f, keep) if keep else f
    def a():
        f = new(w); P = courier(f, po=pose(arm_r=dict(at=(.30, .40, 1.34), pole=(1, -.6, -.4), dir=(-.1, 1, .2), palm=(-.6, 0, -.8)), hand_r='grip')); p = P.palm('r')[0]
        for n, k in lantern(1.3, 0): f.add(n.at(p-V(0, 0, .03)), m.flat('#4a4438', .15, coat=.8) if k == 'pane' else m.brass(.35), (p, np.eye(3)))
        f.dark = .86; f.kw['light'] = .22; return f
    yield 'Eine Laterne, noch dunkel', a
    yield 'Das erste Licht findet den Stab', lambda: st(2, .86, .16)
    yield 'Fünf Helfer sind da', lambda: st(5, .80, .24)
    yield 'Alle neun: Sie kann losgehen', lambda: st(9, .55, .60)

@strip('B5', 'Auflösung: Der Körper wird zu Wasser und steht als Welle auf', az=32, target=(-.06, -.05, 1.0), frame=2.70)
def s_b5(w):
    wt = m.water((.80, .19, .12), amp=.0010); rip = '.5*sin(p.z*26.+5.*fbm(p*4.)+p.x*7.)+.5*fbm(p*11.)-.25'; G0 = plane((0, 0, 0), (0, 0, -1)); pud = lambda r, h: [ell((x*r, y*r, 0), (a*r, b*r, h)) for x, y, a, b in ((0, 0, .62, .48), (.45, .10, .34, .26), (-.42, -.12, .36, .24), (.05, .38, .30, .24), (-.18, -.36, .26, .2), (.72, .30, .10, .07), (-.80, .16, .09, .07))]
    def two():
        f = new(w); P = courier(f, po=pose(hips=(0, 0, -.16), arm_r=dict(at=(.46, .20, .92), pole=(1, -.6, 0), dir=(.4, .3, -.6), palm=(0, 0, -1)), hand_r='splay', head=(14, 0, 4)), cut=noise_cut('p.z-.66-.16*(fbm(p*5.)-.5)-.05*sin(p.x*21.)')); f.add(I(0, U(.07, Plain(P.body) & plane((0, 0, .72), (0, 0, 1)), Loft([(-.05, 0, 0, .50, .42, .03, 0), (.10, 0, 0, .36, .30, .04, .2), (.34, 0, .02, .23, .19, .03, .5), (.66, 0, .03, .17, .14, .01, .8)], folds=7, seed=1.3), *pud(.7, .05)), G0).disp(rip, .007), wt); return f
    def three():
        f = new(w); f.add(I(0, U(.05, *pud(1.05, .055), ell((.02, .02, .03), (.13, .11, .12)), tube([(.02, .02, .10), (.03, .03, .26), (.0, .02, .38)], [.06, .022, .030], .02, smooth=4)), G0).disp(rip, .005), wt); f.add(balls([(.02, .02, .52), (.10, .05, .44), (-.09, .0, .34), (.30, .20, .22), (-.36, -.10, .18), (.2, -.2, .3)], [.030, .016, .014, .012, .016, .010]), m.water()); q = V(-.42, .46, .06); f.add(U(.006, box(q, (.115, .085, .045), .02, rot(4, 8, 30))), m.leather('#8a5a30')); lf = ext([(0, -.045), (.020, -.02), (.024, .01), (0, .05), (-.024, .01), (-.020, -.02)], .0014, r=.0006); f.add(Inst(lf, [(V(.3, .25, .062), rot(4, 3, 40), 1.4), (V(-.3, -.05, .064), rot(-4, 3, 140), 1.5), (V(.1, -.3, .055), rot(4, 6, 240), 1.3)]), m.flat('#c0561d', .5)); return f
    def four():
        f = new(w); f.add(I(0, U(.07, Loft([(-.05, -.10, -.05, .86, .64, .03, .0), (.12, -.10, -.05, .70, .52, .045, .1), (.40, -.06, -.03, .42, .36, .045, .4), (.80, .02, .02, .27, .24, .03, .8), (1.10, .08, .10, .17, .16, .015, 1.2)], folds=7, seed=1.3), tube([(.08, .10, 1.05), (.12, .22, 1.30), (.05, .46, 1.40), (-.02, .62, 1.28), (-.02, .64, 1.14)], [.17, .15, .11, .06, .015], .03, smooth=5), tube([(.45, -.30, .10), (.70, -.10, .34), (.76, .16, .50), (.62, .38, .52)], [.15, .11, .06, .015], .03, smooth=5)), G0).disp(rip, .009), wt); f.add(balls([(.02, .86, 1.1), (-.1, .80, 1.24), (.12, .78, 1.34), (.7, .5, .6)], [.022, .015, .012, .016]), m.water()); return f
    yield 'Noch fester Boden', lambda: courier_fig(w)
    yield 'Die Beine geben nach und fließen', two
    yield 'Nur eine Pfütze, die Tasche bleibt', three
    yield 'Etwas richtet sich auf', four
    yield 'Die Welle steht', lambda: fig('B5')

@strip('B9', 'Umriss: Der eigene Schatten steht auf', az=20, target=(-.02, .15, .95), frame=2.70)
def s_b9(w):
    ink = m.flat('#07070b', .35)
    def one():
        f = new(w); P = courier(f); f.add(flat(P, .0025), ink); return f
    def two():
        f = new(w); P = courier(f, po=pose(hips=(0, 0, -.06), head=(20, 0, 0))); f.add(flat(P, .012), ink); f.add(balls([(x, y, .012) for x, y in ((.3, .5), (-.35, .8), (.42, .9), (-.2, 1.5))], [.02, .016, .012, .02]), ink); return f
    yield 'Die Sonne steht tief', one
    yield 'Der Schatten wird dick und löst sich', two
    yield 'Er hebt den Kopf', lambda: fig('B9', rise=.45)
    yield 'Er steht, die Person ist fort', lambda: fig('B9')
def flat(P, t=.003):
    """Shadow lying in front of the person: silhouette turned down to the floor and stretched."""
    n = outline(P, t=t); q = X(n, (0, .03, t*.9), rot(-90)); return I(0, q, box((0, 1.5, 0), (2, 2.2, .1)))

@strip('C3', 'Platz nehmen: Sie setzt sich, und alles Lose hebt sich', az=30, target=(-.04, .10, 1.24), frame=2.95)
def s_c3(w):
    for t, k in (('Sie gießt Tee ein', 0.), ('Der Stuhl fehlt, das macht nichts', .38), ('Die Dinge werden leicht', .70), ('Sie sitzt, fünf Dinge warten', 1.)): yield t, (lambda k=k: fig('C3', t=k))

@strip('D6', 'Anlegen: Stück für Stück in die Tiefe', az=24, target=(-.04, .04, 1.0), frame=2.42)
def s_d6(w):
    def sub(f0, f1): return lambda: only(fig('D6'), lambda i, p: f0(p, (V(p[0].lo)+V(p[0].hi))/2, i))
    yield 'In Straßenkleidung', lambda: courier_fig(w)
    for t, k in (('Der Anzug aus Segeltuch', 1), ('Bleischuhe und Brustplatte', 2), ('Helm auf, Schläuche dran', 3), ('Fenster zu, die Luftblase steht', 4)): yield t, (lambda k=k: dive(k))
def dive(k):
    f = fig('D6'); a, b, c, d, e, g, h = f.marks   # suit | shoes | helmet | glass | head | breast plate, belt, weights, tanks | hoses, lantern | bubble
    keep = {1: lambda i: i < a or d <= i < e, 2: lambda i: i < b or d <= i < g, 3: lambda i: not c <= i < d and i < h}.get(k); return only(f, lambda i, p: keep(i)) if keep else f

@strip('E1', 'Schichtung: Steine rollen heran und stapeln sich', az=24, target=(.0, .10, 1.62), frame=4.05)
def s_e1(w):
    def st(top):
        f = fig('E1', top=top); courier(f, po=pose(arm_r=dict(at=(.42, .20, 1.10), pole=(1, -.6, 0), dir=(.4, .6, .2), palm=(0, 0, 1)), arm_l=dict(at=(-.42, .20, 1.10), pole=(-1, -.6, 0), dir=(-.4, .6, .2), palm=(0, 0, 1)), hand_r='open', hand_l='open', head=(-10, 0, 0))); return f
    yield 'Ein Pfiff, die Mauer hört zu', lambda: st(.0)
    yield 'Die Füße stehen', lambda: st(.85)
    yield 'Die Mauer wächst um ihn herum', lambda: st(1.62)
    yield 'Schultern und Arme', lambda: st(2.66)
    yield 'Im Bauch geht das Licht an', lambda: fig('E1')

@strip('E7', 'Maskierung: Hinter der Maske ist nur noch Rauch', az=62, target=(.0, -.22, .92), frame=2.45)
def s_e7(w):
    def mask(f, P, on):
        fur_, nose, eyes = wolf_head(.92, .95, 1.5, .92); R = P.R['head'] if on else P.R['spine_03']@rot(-18); c = P.at('head', (0, .045, .020)) if on else P.palm('r')[0]+V(-.02, .06, .08); sh = I(.003, fur_.shell(.005), plane((0, .022, 0), (0, -1, 0))); f.add(sh.at(c, R), Mat(m.porcelain('#efe6d6').code+'let e=length((vec2f(abs(q.x)-.040,q.z-.026))/vec2f(.017,.009)); M.col=mix(M.col,vec3f(.03),step(e,1.)); M.col=mix(M.col,vec3f(.62,.09,.05),sst(.004,.002,abs(abs(q.x)-.062-.2*q.z))*step(q.z,.03)+step(.105,q.z)+step(length(q.xz-vec2f(0.,.062)),.012)); M.col=mix(M.col,vec3f(.03),step(.192,q.y));'), (c, R))
    smoke = lambda f, x, k: f.fog(f'let d=length((p-{v3(x)})*vec3f(1.1,.8,.75)); let n=sst(.42,.68,fbm(p*vec3f(5.,5.,3.6)+vec3f(0.,0.,1.5*fbm(p*3.)))); return vec4f(sst({F(k)},{F(k*.3)},d)*n*13.,.62,.67,.78);', 13., tuple(V(*x)-k*1.35)[:2]+(0,), tuple(V(*x)+k*1.35))
    def one(): f = new(w); P = courier(f, po=pose(hips=(0, 0, -.03), arm_r=dict(at=(.10, .34, 1.30), pole=(1, -.5, -.6), dir=(-.4, .7, .4), palm=(-.5, .3, .8)), hand_r='cup', head=(14, 0, 0))); mask(f, P, False); return f
    def two(): f = new(w); P = courier(f, po=pose(hips=(0, -.10, -.34), spine=(34, 0, 0), chest=(12, 0, 0), neck=(-12, 0, 0), head=(-22, 0, 0), arm_r=dict(at=(.26, .50, .62), pole=(1, -.5, .2), dir=(0, .5, -.9), palm=(0, 0, -1)), arm_l=dict(at=(-.24, .44, .66), pole=(-1, -.5, .2), dir=(0, .5, -.9), palm=(0, 0, -1)), leg_r=dict(at=(.16, .16, .08), yaw=-10), leg_l=dict(at=(-.15, -.40, .16), yaw=8, pitch=-40, toe=24)), cut=noise_cut('.9*(p.y+.10)+.55*(p.z-.55)+.75*(fbm(p*5.)-.5)')); mask(f, P, True); smoke(f, (0, -.30, .55), .62); return f
    def three(): f = fig('E7'); f.parts = [(C(.0, n, Halfcut('p.y+.22+.95*(fbm(p*4.5)-.5)')) if i < 6 else n, mt, fr) for i, (n, mt, fr) in enumerate(f.parts)]; f._prog = None; return f
    yield 'Die Maske aus der Tasche', one
    yield 'Vornüber, die Beine sind schon Rauch', two
    yield 'Vorn ein Fuchs, hinten noch Nebel', three
    yield 'Fünf Schweife, eine Laterne', lambda: fig('E7')

@strip('F2', 'Anseilen: keine Verwandlung, sondern Vorbereitung', az=-34, target=(.02, .0, 1.02), frame=2.66)
def s_f2(w):
    yield 'Der Haken wird angeschnallt', lambda: rope(1)
    yield 'Jacke zu, Gurt fest', lambda: rope(2)
    yield 'Das halbe Haus auf dem Rücken', lambda: rope(3)
    yield 'Seil geworfen, der Fels hält', lambda: rope(4)
def rope(k):
    f = fig('F2'); sh, ja, bo, be, ho, ro, st = f.marks; n = len(f.parts)   # head, shirt | jacket | trousers, boots | belt | hook | pack, coil, irons | thrown rope | boulder
    keep = {1: lambda i: i < sh or ja <= i < bo or be <= i < ho or i >= st, 2: lambda i: i < ho or i >= st, 3: lambda i: i < ro or i >= st}.get(k); return only(f, lambda i, p: keep(i)) if keep else f

@strip('G1', 'Faltung: Die Person wird flach und faltet sich neu', az=24, target=(-.04, .08, 1.02), frame=2.50)
def s_g1(w):
    import fig_g
    def two(): f = new(w); P = folk.Person(dict(gender=.45, age=.45, muscle=.45, weight=.35), height=1.74, pose=pose(arm_r=dict(at=(.52, .02, 1.12), pole=(1, -.6, 0), dir=(.5, .1, -.6), palm=(0, 1, 0)), arm_l=dict(at=(-.52, .02, 1.12), pole=(-1, -.6, 0), dir=(-.5, .1, -.6), palm=(0, 1, 0)), hand_r='open', hand_l='open')); f.add(outline(P, t=.0022), paper_map(), (V(0, 0, 0), rot(0))); return f
    yield 'Die Kurierin faltet den Plan auf', lambda: map_open(w)
    yield 'Sie wird so flach wie er', two
    yield 'Das Blatt knickt', lambda: fig('G1', t=.12)
    yield 'Die Falten richten sich auf', lambda: fig('G1', t=.55)
    yield 'Eine neue Person aus einem Blatt', lambda: fig('G1')
def paper_map(): import fig_g; q = fig_g.MAP(); return Mat(q.code.replace('step(0.,a.x)', '1.'), q.height, eps=q.eps)
def map_open(w):
    import fig_g
    f = new(w); P = courier(f, po=pose(arm_r=dict(at=(.24, .40, 1.22), pole=(1, -.5, -.6), dir=(-.1, .9, .3), palm=(-.6, 0, .6)), arm_l=dict(at=(-.24, .40, 1.22), pole=(-1, -.5, -.6), dir=(.1, .9, .3), palm=(.6, 0, .6)), hand_r='pinch', hand_l='pinch', head=(16, 0, 0))); T = []; c = V(0, .52, 1.30); R = rot(-28); n = 6
    for i in range(n):
        for j in range(3): x0, x1 = -.42+.14*i, -.28+.14*i; z0, z1 = -.27+.18*j, -.09+.18*j; y = lambda k: .022*(-1)**k; a, b, d, e = V(x0, y(i), z0), V(x1, y(i+1), z0), V(x1, y(i+1), z1), V(x0, y(i), z1); T += [tuple(c+R@q for q in t) for t in ((a, b, d), (a, d, e))]
    f.add(Tris(T), fig_g.MAP(1.6)); return f

@strip('G4', 'Schwarm: Die Person zerstiebt und einigt sich neu', az=16, target=(.14, .06, 1.36), frame=3.35)
def s_g4(w):
    def two():
        import fig_g
        f = new(w); P = courier(f, po=pose(arm_r=dict(at=(.60, .24, 1.62), pole=(1, -.4, -.4), dir=(.5, .4, .6), palm=(0, 1, 0)), hand_r='open', head=(-6, 0, -20)), cut=noise_cut('.06-.62*p.x-.42*(p.z-1.2)-.55*(fbm(p*5.)-.5)')); fold, fly, upw, mt = fig_g.pigeon(); rng = np.random.default_rng(5); X_, N_ = on_skin(P, 900, 4); K = [(x, n) for x, n in zip(X_, N_) if .62*x[0]+.42*(x[2]-1.2) > -.03]; o = []
        for x, n in K:
            if not o or min(np.linalg.norm(x-q) for q in o) > .13: o.append(x)
        L = [(x+V(rng.uniform(0, .5), rng.normal(0, .12), rng.uniform(0, .5))*rng.random(), look(nrm(V(-.2, 0, 1)+rng.normal(0, .3, 3)), nrm(V(.8, .2, .45)+rng.normal(0, .4, 3))), rng.uniform(.9, 1.1)) for x in o]+[(V(rng.uniform(.3, 1.1), rng.normal(.1, .25), rng.uniform(1.3, 2.5)), look(nrm(V(-.2, 0, 1)+rng.normal(0, .3, 3)), nrm(V(.8, .2, .5)+rng.normal(0, .4, 3))), 1.) for _ in range(16)]; f.add(Inst(fly, L[::2]), mt); f.add(Inst(upw, L[1::2]), mt); return f
    yield 'Eine Taube sitzt auf der Hand', lambda: first_bird(w)
    yield 'Die Schulter fliegt davon', two
    yield 'Zweihundert Meinungen', lambda: fig('G4', agree=.25)
    yield 'Sie einigen sich wieder', lambda: fig('G4', agree=.80)
    yield 'Eine Person, solange keiner klatscht', lambda: fig('G4')
def first_bird(w):
    import fig_g
    f = new(w); P = courier(f, po=pose(arm_r=dict(at=(.52, .30, 1.34), pole=(1, -.6, -.5), dir=(.5, .7, .1), palm=(-.2, 0, 1)), hand_r='flat', head=(4, 0, -22)), look=(20, 0)); fold, fly, upw, mt = fig_g.pigeon(); f.add(Inst(fold, [(P.palm('r')[0]+V(0, 0, .075), rot(z=-150), 1.05), (V(-.45, .55, .09), rot(z=30), 1.), (V(.75, .45, .09), rot(z=110), 1.)]), mt); return f

# ---------------------------------------------------------------- running
@strip('H3', 'Verspannen: Ein Haufen Balken zieht sich an seinen Seilen hoch', az=24, target=(0, 0, 1.12), frame=3.45, flat=.80)
def s_h3(w):
    for t, k in (('Sechs Balken und lose Seile', dict(k=.0)), ('Die Seile straffen sich', dict(k=.34)), ('Der Stein hebt ab', dict(k=.70)), ('Es steht, kein Balken berührt den anderen', dict()), ('Ein Seil wird kürzer: Es kippt und geht', dict(roll=34.))): yield t, (lambda k=k: fig('H3', **k))

@strip('J2', 'Aufnehmen: Was es frisst, wächst ihm auf dem Rücken', az=62, target=(0, .30, .52), frame=3.75, flat=.42)
def s_j2(w):
    for t, k in (('Ein fremder Blitzspeer', .0), ('Der erste Bissen', .30), ('Die Farbe wandert nach hinten', .62), ('Hundertsechzig geladene Finger', 1.)): yield t, (lambda k=k: fig('J2', ke=k))

@strip('K2', 'Auffädeln: Mit jeder Perle kann sie mehr', az=14, target=(-.02, 0, .92), frame=3.3, flat=.68)
def s_k2(w):
    for t, k in (('Vier Perlen auf der Schnur', 4), ('Sieben: Sie hebt den Kopf', 7), ('Zehn: Sie steht', 10), ('Dreizehn Perlen, dreizehn Welten', 13)): yield t, (lambda k=k: fig('K2', nb=k))

@strip('L2', 'Umziehen: Ein neuer Träger ist ein neuer Körper', az=16, target=(.06, 0, .78), frame=2.95, flat=.68)
def s_l2(w):
    for t, k in (('Streichholz: drei Sekunden Leben', 1), ('Kerze: ruhig und lange', 2), ('Der Sprung durch den Rauch', 3), ('Öllampe: hell und beweglich', 4)): yield t, (lambda k=k: fig('L2', st=k))

@strip('L6', 'Einfangen: Fünf Kugeln finden eine Mitte', az=0, target=(0, 0, 1.28), frame=4.0, flat=.76)
def s_l6(w):
    for t, k in (('Fünf Steine am Boden', .0), ('Der erste wird leicht', .26), ('Etwas in der Mitte hält sie', .66), ('Fünf Bahnen, ein Wesen', 1.)): yield t, (lambda k=k: fig('L6', kk=k))

@strip('N3', 'Aussprechen: Aus einem Gedanken wird ein lautes Wort', az=14, target=(-.12, .1, .98), frame=3.70, flat=.70)
def s_n3(w):
    for t, k in (('Ein Punkt', dict(k=.05, words=0)), ('Es denkt nach', dict(k=.45, words=0)), ('Kleine Worte zuerst', dict(k=.80, words=2)), ('HALT. Das Wort bleibt stehen', dict(k=1., words=4))): yield t, (lambda k=k: fig('N3', **k))

@strip('M1', 'Aufstehen: Eine alte Brücke geht los', az=52, target=(-.10, .24, .62), frame=3.95, flat=.44)
def s_m1(w):
    for t, k in (('Eine Brücke wie jede andere', .0), ('Die Pfeiler lösen sich', .34), ('Der vorderste hebt den Fuß', .68), ('Sie geht, mit allem, was auf ihr fährt', 1.)): yield t, (lambda k=k: fig('M1', k_=k))

def shots(id, cmd, only_=''):
    fn, title, w = S[id]; W, H, n = dict(proof=(400, 500, 48), final=(624, 780, 56))[cmd]; fl = w.get('flat', 1.); H = round(H*fl/2)*2      # flat: lower picture for low beings
    for k, (t, make_) in enumerate(fn(w)):
        if only_ and str(k) not in only_: continue
        f = make_(); f.kw.pop('man', None); l = f.kw.pop('light', 1.); f.kw['bloom'] = min(f.kw.get('bloom', .05), .05); yield k, t, studio.shot(f, f'strip_{id}_{k}', W, H, spp=n, human=GREY, az=w['az'], el=4, frame=w['frame']*fl, target=w['target'], S=1.0, key=l, rim=l, fill=l)
def worker(folder, cmd, ids, order):
    import traceback
    make.load(['all'])
    for q in ids:      # A1 = the whole strip, A1:1 = one stage of it
        i, _, st = q.partition(':')
        try:
            for k, t, j in shots(i, cmd, st): card.store(folder, order.index(q)*8+k, j); print(i, k, 'built', flush=True)
        except Exception: print(i, 'FAILED', '\n'.join(l for l in traceback.format_exc().split('\n') if '^^^' not in l)[-900:], flush=True)
def titles(id): return [t for t, _ in S[id][0](S[id][2])]
if __name__ == '__main__':
    sys.modules['strip'] = sys.modules['__main__']; a = sys.argv[1:]
    if a[0] == 'worker': worker(a[1], a[2], a[4:], a[3].split(','))
    else:
        cmd, ids = a[0], (a[1:] or list(S)); f = card.folder('strip'); n = min(int(os.environ.get('NBUILD', 1)), len(ids)); t = time.time(); env = {**os.environ, 'OMP_NUM_THREADS': '2', 'OPENBLAS_NUM_THREADS': '1'}; P = [subprocess.Popen([sys.executable, '-B', __file__, 'worker', f, cmd, ','.join(ids), *ids[k::n]], creationflags=0x4000, env=env) for k in range(n)]; [p.wait() for p in P]; card.run(f)
        for j, R in card.fetch(f): studio.save(studio.develop(j, R), f'{card.WORK}/{cmd}_{j["name"]}.png')
        import shutil; shutil.rmtree(f, ignore_errors=True); print('ready', f'{time.time()-t:.0f} s', flush=True)
