"""Sprinter: arcade power-up kart. Bullet nose with round eyes, balloon tyres, open brass-piped engine."""
import nx, sys
from vehicles_lib import *
from vehicles_kestrel import add_lod, show
A, C, B, D, T = 'car_paint_d', 'car_paint_c', 'brass', 'steel_dark', 'car_trim'
HF, HR, RF, RR, XF, XR = .64, -.58, .235, .315, .515, .555

def body():
    O = []
    S = Skin.blob([(-.42, .26, .13, 2.8, 0, .30), (-.20, .31, .175, 2.8, 0, .315), (.10, .32, .19, 2.7, 0, .325), (.42, .27, .19, 2.5, 0, .345), (.72, .215, .165, 2.3, 0, .35), (.90, .16, .125, 2.2, 0, .335)], 'y', 40, 4, round=(.04, .11))
    cock = rpoly([(-.215, .20), (-.12, .345), (.12, .345), (.215, .20), (.225, -.30), (-.225, -.30)], [.06, .08, .08, .06, .05, .05], 4); mouth = rpoly([(-.13, .315), (.13, .315), (.10, .262), (0, .245), (-.10, .262)], .02, 3)
    o = S.solid(mat=A); sol = dup(o); csg(o, prism(cock, 'z', .235, 3, 'leather_dark')); recess(o, sol, mouth, '+y', .05, T)
    groove(o, sol, [(-.9, .50), (.9, .50)], '+z', .005, .01, False)
    for s in (1, -1): groove(o, sol, curve([(1.1, .315), (.6, .335), (.2, .30), (-.5, .27)], 4), '+x' if s > 0 else '-x', .005, .01, False)
    normals_from(o, S.base); bpy.data.objects.remove(sol); O.append(o)
    # racing stripes and accent lines
    O.append(patch(S, csg(strip([(0, 1.2), (0, .37)], 'z', .12, .3, 3), prism([(-1, .2), (1, .2), (1, .9), (-1, .9)], 'y', .0, .96, '_cut'), 'INTERSECT'), C, .002, .006))
    for s in (1, -1): O.append(patch(S, strip([(s*.068, 1.2), (s*.068, .37)], 'z', .010, .33, 3), B, .0035, .008, 1)); O.append(inlay(S, curve([(.88, .375), (.6, .405), (.3, .40), (.0, .375), (-.42, .335)], 4), '+x' if s > 0 else '-x', .011, B, .003, .008))
    rim = [S.top(x, y)[0] for x, y in grow(cock, .008)]; O.append(nx.sweep(rim, ell(.014, .013, 6), 'leather', closed=True, smooth_angle=60))
    O.append(patch(S, strip(grow(mouth, .010), 'y', .012, 0, FAR, '_cut', True), B, .004, .02, 1))
    for i in range(-3, 4): p = S.front(i*.031, .285)[0]; O.append(nx.box((.007, .02, .07), p+Vector((0, -.022, .0)), B, .002, 1))
    # eyes: big lamps in teardrop pods
    for s in (1, -1):
        c = Vector((s*.172, .74, .455)); P = Skin.blob([(-.20, .022, .022, 2, 0, -.005), (-.12, .055, .055, 2, 0, 0), (-.03, .083, .083, 2, 0, 0), (.035, .088, .088, 2, 0, 0)], 'y', 20, 3); q = nx.join([ceramic(P, A, w=.004, d=.006), nx.mask(nx.lathe([(.088, -.012), (.094, -.006), (.094, .006), (.088, .012)], 24, B, 'y'), 1), lamp(.080, (0, .045, 0), depth=.045), nx.box((.150, .006, .010), (0, .050, 0), B, 0), nx.box((.010, .006, .150), (0, .050, 0), B, 0)], 'eye'); turn(q, (4, 0, -s*7)); shift(q, *c); O.append(q)
        O.append(nx.sweep([c+Vector((-s*.03, -.04, -.03)), c+Vector((-s*.05, -.05, -.12))], ell(.025, .035, 8), D, up=(0, 1, 0)))
        # side pods
        X = '+x' if s > 0 else '-x'; W = Skin.blob([(-.30, .085, .085, 2.6, 0, .255), (-.10, .115, .115, 2.6, 0, .265), (.16, .115, .115, 2.6, 0, .265), (.30, .085, .095, 2.5, 0, .26)], 'y', 24, 3, round=(.05, .04)); vent = rpoly([(-.18, .31), (.10, .31), (.16, .26), (.08, .215), (-.20, .215)], .02, 3)
        k = [ceramic(W, C, holes=[(vent, X, .025, T)], lines=[(grow(vent, .010), X, True)], lw=.009, line=B, w=.004, d=.008)]+[nx.box((.012, .010, .08), (W.side(-.15+.05*i, .262, s)[0].x-s*.010, -.15+.05*i, .262), B, .003, 1, rot=(-28, 0, 0)) for i in range(6)]
        O.append(shift(nx.join(k, 'pod'), s*.395)); 
        # nerf bar, mirror, tank strap
        O.append(nx.pipe(curve([(s*.30, .42, .20), (s*.50, .36, .19), (s*.56, .24, .19), (s*.56, -.16, .19), (s*.46, -.28, .20), (s*.28, -.34, .22)], 4), .014, B, 8))
        O += [nx.pipe([(s*.27, .27, .49), (s*.34, .29, .56), (s*.37, .29, .60)], .007, B, 6)]; m = nx.join([nx.lathe([(0, -.045), (.03, -.04), (.045, -.02), (.05, .0), (.046, .006), (.042, 0)], 16, A, 'y', smooth_angle=50), nx.lathe([(0, .0), (.043, .0)], 16, 'black_gloss', 'y')], 'mir'); turn(m, (0, 0, 180)); O.append(shift(m, s*.375, .29, .615))
        # suspension, mud guards
        for y, x, r in ((HF, XF, RF), (HR, XR, RR)):
            w = .11 if y > 0 else .15; O += [nx.cyl(.018, x-.1, 10, 'steel', 'x', (s*(x-.1)/2, y, r)), nx.sweep([(s*.18, y-.10, r-.04), (s*(x-w), y, r-.03), (s*.18, y+.10, r-.04)], [(-.010, -.008), (.010, -.008), (.010, .008), (-.010, .008)], D), nx.cyl(.06, .05, 14, D, 'x', (s*(x-w-.01), y, r), bev=.006)]
            O += [nx.pipe([(s*.20, y-.02, r+.16), (s*(x-w-.02), y-.02, r)], .013, B, 8), nx.pipe([(s*.20+s*(x-w-.22)*k/28+.026*math.cos(k*1.3), y-.02+.026*math.sin(k*1.3), r+.16-.16*k/28) for k in range(4, 25)], .005, 'armor_secondary', 5)]
        g = []
        for a in np.radians(np.linspace(28, 150, 13)): c0, s0 = math.cos(a), math.sin(a); r = RF+.045; g.append([(s*XF+dx, HF+c0*(r+dr), RF+s0*(r+dr)) for dx, dr in ((-.125, -.02), (-.120, .006), (-.06, .020), (0, .024), (.06, .020), (.120, .006), (.125, -.02), (.112, -.012), (.05, .010), (0, .013), (-.05, .010), (-.112, -.012))])
        O.append(loops(g, A, angle=50)); O.append(nx.mask(nx.pipe([(s*XF, HF+math.cos(a)*(RF+.071), RF+math.sin(a)*(RF+.071)) for a in np.radians(np.linspace(30, 148, 13))], .007, B, 6), 1)); O.append(nx.pipe([(s*.40, HF-.02, RF+.02), (s*.385, HF-.02, RF+.20), (s*.46, HF-.02, RF+.262)], .010, D, 6))
    # floor, bumpers, seat, pedals, hoop
    O += [nx.box((.60, 1.15, .025), (0, .06, .135), D, .008, 1), nx.box((.40, .60, .02), (0, -.62, .150), D, .006, 1)]
    f = curve([(-.36, .86, .22), (-.27, 1.00, .215), (0, 1.055, .21), (.27, 1.00, .215), (.36, .86, .22)], 4); O.append(nx.pipe(f, .020, B, 8)); O.append(nx.pipe([(x, y-.0, z+.075) for x, y, z in f[4:-4]], .013, B, 8)); O += [nx.pipe([(s*.17, 1.03, .215), (s*.16, 1.02, .29)], .011, B, 6) for s in (1, -1)]+[nx.pipe([(s*.18, 1.01, .215), (s*.17, .60, .20)], .014, D, 6) for s in (1, -1)]+[nx.lathe([(0, -.03), (.03, -.025), (.034, 0), (.03, .025), (0, .03)], 12, 'rubber', 'x', (s*.37, .85, .22), smooth_angle=60) for s in (1, -1)]
    q = seat('fabric_awning', C, w=.185); q.data.transform(Matrix.Translation((0, -.06, .315)) @ nx.Matrix.Diagonal((1, .95, .80, 1))); O.append(q)
    O.append(nx.pipe(curve([(-.24, -.34, .30), (-.235, -.36, .72), (-.14, -.37, .93), (0, -.375, .965), (.14, -.37, .93), (.235, -.36, .72), (.24, -.34, .30)], 4), .020, B, 8)); O.append(nx.pipe([(-.228, -.362, .76), (.228, -.362, .76)], .013, B, 8))
    G = []
    for t, h in ((-1, 0), (1, 0)): pass
    ws = [[(.235*math.sin(a), .33+.10*math.cos(a)-.04*k, .505+.13*k-.02*abs(math.sin(a))) for a in np.radians(np.linspace(-78, 78, 13))] for k in np.linspace(0, 1, 4)]; v = [p for r in ws for p in r]; O.append(nx.from_arrays('screen', v, [(i*13+j, i*13+j+1, (i+1)*13+j+1, (i+1)*13+j) for i in range(3) for j in range(12)], 'glass_clear')); G.append(O[-1]); O.append(nx.mask(nx.pipe(ws[-1], .007, B, 6), 1)); O.append(nx.pipe(ws[0], .009, B, 6))
    for x in (-.08, .08): O.append(nx.box((.05, .012, .07), (x, .56, .31), 'steel', .004, 1, rot=(-25, 0, 0)))
    O.append(nx.lathe([(.034, 0), (.042, .012), (.036, .016), (.03, .012), (0, .012)], 18, B, 'y', (0, .29, .475))); O[-1].data.transform(Matrix.Translation((0, .58, 0)) @ nx.euler((0, 0, 180)))
    see_through(G[0]); O.append(engine()); return nx.join([x for x in O if x], 'body')

def engine():
    """Air-cooled V-twin pair with velocity stacks, belt drive and swept pipes."""
    E = [nx.box((.30, .30, .20), (0, -.60, .33), D, .03, 2), nx.lathe([(0, -.19), (.085, -.19), (.10, -.17), (.10, -.13), (.085, -.12), (.085, .12), (.10, .13), (.10, .17), (.085, .19), (0, .19)], 20, 'steel', 'x', (0, -.60, .30), smooth_angle=30)]
    for sx in (1, -1):
        for y in (-.51, -.69):
            c = [nx.lathe([(.050, 0), (.050, .13), (0, .13)], 16, D)]+[nx.lathe([(.05, .018+.022*k), (.078, .020+.022*k), (.078, .028+.022*k), (.05, .030+.022*k)], 16, 'steel') for k in range(5)]+[nx.lathe([(.066, .125), (.070, .135), (.064, .165), (.03, .178), (0, .18)], 16, B, smooth_angle=40), nx.cyl(.012, .03, 6, 'steel', at=(0, 0, .185))]
            j = nx.join(c, 'cyl'); turn(j, (0, sx*28, 0)); E.append(shift(j, sx*.055, y, .38)); st = nx.lathe([(.020, 0), (.022, .07), (.030, .10), (.044, .118), (.047, .122), (.042, .122), (.026, .10), (.016, .06)], 16, B, smooth_angle=50); E.append(shift(turn(st, (0, sx*6, 0)), sx*.035, y, .50))
            p = [(sx*.155, y, .46), (sx*.225, y-.03, .43), (sx*.25, y-.09, .36), (sx*.245, -.86, .33+(.0 if y < -.6 else .055))]; p += [(sx*.235, -.97, .40+(.0 if y < -.6 else .06)), (sx*.225, -1.03, .56+(0 if y < -.6 else .05))]; P = curve(p, 5); n = len(P); E.append(nx.pipe(P, 1, B, 10, scale=[.022 if i < n-6 else .022+.0045*(i-n+6) for i in range(n)])); e = Vector(P[-1]); E.append(nx.lathe([(.046, 0), (.050, .006), (.040, .004), (.030, -.05), (0, -.05)], 12, B, at=e))
    E.append(nx.box((.10, .24, .035), (0, -.60, .515), D, .01, 1))
    # belt side
    for y, z, r in ((-.60, .30, .075), (-.52, .43, .040), (-.71, .42, .035)): E.append(nx.lathe([(0, .195), (r*.35, .20), (r*.4, .215), (r, .215), (r, .24), (r*.75, .245), (r*.5, .23), (r*.2, .235), (0, .24)], 18, B, 'x', (0, y, z), smooth_angle=30))
    E += [hose([(-.10, -.45, .34), (-.16, -.38, .42), (-.05, -.36, .50), (.04, -.44, .50)], .012), hose([(.12, -.75, .30), (.10, -.86, .34), (.02, -.80, .46)], .012, 'copper')]
    t = Skin.blob([(-.13, .055, .055, 2, 0, 0), (.13, .055, .055, 2, 0, 0)], 'x', 18, 2, round=(.035, .035)); k = ceramic(t, 'car_paint', lines=[([(-.07, .2), (-.07, -.2)], '+z'), ([(.07, .2), (.07, -.2)], '+z'), ([(-.07, .2), (-.07, -.2)], '-y'), ([(.07, .2), (.07, -.2)], '-y')], lw=.012, line=B); E.append(shift(k, 0, -.46, .63))
    # rear bumper with tail lamp and wing
    E.append(nx.pipe(curve([(-.30, -.86, .24), (-.20, -.93, .235), (.20, -.93, .235), (.30, -.86, .24)], 4), .017, B, 8)); E += [nx.pipe([(s*.16, -.60, .16), (s*.18, -.93, .235)], .013, D, 6) for s in (1, -1)]
    for s in (1, -1): E.append(shift(turn(lamp(.040, (0, 0, 0), glow='taillight'), (0, 0, 180)), s*.105, -.945, .305)); E.append(nx.pipe([(s*.17, -.42, .66), (s*.18, -.72, .80)], .010, B, 6))
    w = Skin.blob([(-.36, .10, .012, 2.6, -.0, 0), (0, .115, .020, 2.6, 0, .01), (.36, .10, .012, 2.6, 0, 0)], 'x', 18, 4, round=(.01, .01)); E.append(shift(turn(ceramic(w, A, lines=[([(-9, -.06), (9, -.06)], '+z')], lw=.010, line=B), (-10, 0, 0)), 0, -.76, .82))
    for s in (1, -1): E.append(nx.extrude(rpoly([(-.12, -.04), (.12, -.03), (.10, .05), (-.14, .09)], .02, 3), .012, C, .003, 'x', (s*.365, -.76, .82), seg=1))
    return nx.join(E, 'engine')

if __name__ == '__main__':
    nx.reset(); m = nx.Model('sprinter'); L = lambda *a, **k: add_lod(m, *a, **k); L(body(), 'body', None, (0, 0, 0), .22, .05)
    st = turn(steering_wheel(.12), (-32, 0, 0)); shift(st, 0, .215, .545); L(st, 'steering', 'body', (0, .215, .545), .35, 0, (-32, 0, 0))
    for k, y, r, w, x, sp in (('f', HF, RF, .215, XF, 6), ('r', HR, RR, .29, XR, 7)):
        for n, s in (('l', -1), ('r', 1)): q = wheel(r, w, s, rim=.56, style='star', spokes=sp, seg=30, face=C, tread=18, blocks=True); q.data.transform(Matrix.Translation((s*x, y, r))); L(q, f'wheel_{k}{n}', 'body', (s*x, y, r), .25, .03)
    m.add(nx.box((.95, 1.95, .34), (0, .02, .44), taper=(.6, .8), name='col_'), 'col_body', 'body', collider='convex')
    for n, at in dict(seat=(0, -.10, .36), exit_l=(-1.1, 0, 0), exhaust_l=(-.225, -1.03, .60), exhaust_r=(.225, -1.03, .60), light_l=(-.172, .80, .455), light_r=(.172, .80, .455), cam=(0, 0, .95)).items(): m.socket(n, at, 'body')
    print('tris', m.tris(0), 'lod1', m.tris(1)); print('; '.join(f"{n['name']} {count(n['ob'])}" for n in m.nodes if n['ob'] and 'lod1' not in n['name'] and 'col_' not in n['name']))
    if 'x' in sys.argv: m.export('vehicles', ao_dist=.35)
    show('sprinter', 'final' in sys.argv, ((38, 16), (150, 18)), (0, 0, .42), 4.1, (900, 600))
