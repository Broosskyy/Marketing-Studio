"""Forest people: giant trees, houses around trunks, curved roofs, hanging paths."""
from nature import *

def forest_mats():
    mat('giantbark', 'wood', '7d7263', '4c4338', '5c7038', k=(.55, .03, .62), bump=2.6, rough=.95, spec=.25); mat('whitebark', 'wood', 'cfc6b4', '948a78', '8a9466', k=(.7, .02, .25), bump=1.8, rough=.9, spec=.3); mat('elfleaf', 'leaf', '6f9a36', '4a7a2a', 'a7b545', k=(.1,), trans=.5, rough=.5, spec=.5); mat('goldleaf', 'leaf', 'e0b445', 'c98d2c', 'f0d684', k=(.2,), trans=.5, rough=.5, spec=.5)
    mat('pale', 'wood', 'd8c6a2', 'b59d74', '9aa070', k=(.3, .004, .12), bump=.6, rough=.6, spec=.5); mat('leafroof', 'tiles', '4f7d63', '34594c', '86a060', k=(.34, .3, .35, 1), bump=1.6, rough=.5, spec=.8); mat('goldroof', 'tiles', 'b08a45', '80632f', '6d8050', k=(.34, .3, .35, 1), bump=1.5, rough=.42, spec=.9); mat('lampgreen', 'flat', 'ffffff', e='ffb860', power=24, light=True, bump=0); mat('elfpane', 'flat', '40301c', e='ffb45a', power=2.2, light=True, rough=.2, bump=0); mat('moss', 'ground', '53702c', '5a4a34', '7f8076', k=(.55, 1, .05), scale=.35, bump=1.4, rough=.98, spec=.15); mat('mossrock', 'rock', '83827a', '5b5a54', '4d6a26', k=(.4, .5, .5, 1.6), scale=.7, bump=1.3); mat('firefly', 'flat', 'ffffff', e='e8ff8a', power=60, light=True, bump=0)
def foliage(m, rng, c, n, leaf, green, lump=(.62, .66, .6), up=0.):
    """Lumps (x, y, z, r) covered with leaf cards. Dark core, light rim."""
    c = np.asarray(c, float); w = c[:, 3]**2; w = np.maximum((w/w.sum()*n).astype(int), 8); P, N_ = [], []
    for (x, y, z, r), k in zip(c, w):
        sub = [(rng.normal(0, .5, 3)*[r, r*.55, r], r*rng.uniform(.42, .72)) for _ in range(5)]
        for o, q in sub:
            b = ico(2); f = 1+.8*(nfbm(b.v[:, 0]*1.7+x+o[0], b.v[:, 1]*1.7+y, b.v[:, 2]*1.7+z, 3, 5)-.5); m.add(green, Mesh(b.v*f[:, None]*[q*.62, q*.42, q*.62]+[x, y, z]+o, b.f).tint(np.array(lump)*.62)); kk = k//5+1; d = rng.normal(size=(kk, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); P.append(d*[q, q*.7, q]*rng.uniform(.55, 1.25, (kk, 1))**.7+[x, y, z]+o); N_.append(d)
    P, N_ = np.concatenate(P), np.concatenate(N_); a = np.cross(N_, rng.normal(size=N_.shape)); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(N_, a)+N_*.6*rng.normal(0, 1, (len(N_), 1)); s = leaf*rng.uniform(.55, 1.25, (len(P), 1)); v = np.stack([P-a*s*.5, P-b*s*.3, P+a*s*.5, P+b*s*.3], 1).reshape(-1, 3); i = np.arange(len(P))[:, None]*4; lo, hi = P[:, 1].min(), P[:, 1].max(); lt = .68+.42*(P[:, 1]-lo)/(hi-lo+1e-6); C = np.ones((len(v), 4)); C[:, :3] = np.repeat(lt*rng.uniform(.8, 1.15, len(P)), 4)[:, None]; C[:, 3] = np.repeat(rng.random(len(P)), 4)
    m.add(green, Mesh(v, np.concatenate([i+[0, 1, 2], i+[0, 2, 3]]), np.repeat(N_, 4, 0), None, C)); return m
@cached
def giant(seed=0, h=60, r=3., bark='giantbark', green='elfleaf', leaf=.55, n=78000, limbs=15, t0=.42, spread=.36, roots=9, up=.5, seg=128, lump=3.4):
    """Tree as large as a tower: root flares, ribbed trunk, limbs, crown of lumps."""
    rng = R(seed); m = Model(); t = np.concatenate([np.linspace(0, .12, 34, endpoint=False), np.linspace(.12, 1, 60)])[:, None]; a = np.linspace(0, 2*pi, seg+1)[None]; H_ = h*.82; y = t*H_; bx = lambda y: np.sin(y/h*2.6+seed)*r*.55-math.sin(seed)*r*.55; bz = lambda y: np.cos(y/h*2.1+seed*2)*r*.5-math.cos(seed*2)*r*.5
    wv = a+.35*np.sin(y/r*.35+seed)*.6; rib = np.abs(np.sin(wv*roots/2+seed+.6*np.sin(a*2+seed)))**1.4; q = nfbm(np.cos(a)*2+seed, np.sin(a)*2, y/r*.35, 4, seed); f = r*((1-t)**.8*.72+.2)*(1+.09*(rib-.5)+.3*(q-.5))+r*1.9*np.exp(-y/(r*.85))*(.2+1.05*rib**1.6)*(.7+.6*q); m.add(bark, grid_mesh(np.cos(a)*f+bx(y), np.broadcast_to(y-.4, f.shape), np.sin(a)*f+bz(y), np.stack([y+0*a, a*r+0*y], 2)))
    yy = np.linspace(0, H_, 14); P = np.stack([bx(yy), yy, bz(yy)], 1)[None]; Q = (r*((1-yy/H_)**.8*.72+.2))[None]; A, RA, _ = children(rng, P, Q, limbs, t0, .99, 66, spread, lambda t: 1.15-.55*((t-t0)/(1-t0))**1.5, 9, up, .13, .5, .1); B, RB, _ = children(rng, A, RA, 6, .35, 1, 44, .42, lambda t: 1.2-.5*t, 5, .25, .16, .55, .04); m.add(bark, stems(A, RA*1.25, 10)); m.add(bark, stems(B, RB, 5))
    tips = np.concatenate([B[:, -1], A[:, -1], [[bx(H_), H_*1.04, bz(H_)]]]); foliage(m, rng, np.concatenate([tips, rng.uniform(.7, 1.25, (len(tips), 1))*lump], 1), n, leaf, green); return m.done()

def petals(prof, seg=64, k=8, amt=.12, droop=.25, mt='leafroof'):
    """Roof turned from a profile whose rim swings into k points."""
    l = lathe(prof, seg); v = l.v; r = np.hypot(v[:, 0], v[:, 2]); q = (r/r.max())**4; a = np.arctan2(v[:, 2], v[:, 0]); w = np.cos(a*k); v[:, 0] *= 1+amt*q*w; v[:, 2] *= 1+amt*q*w; v[:, 1] += droop*q*w; return Model((mt, l.smooth()))
def elfroof(r, h, k=8, mt='leafroof', finial=True):
    m = petals([(.02, h), (r*.07, h*.82), (r*.2, h*.6), (r*.44, h*.36), (r*.78, h*.14), (r*1.12, 0), (r*1.34, h*.03)], 72, k, .08, h*.07, mt); m.add('pale', petals([(r*1.32, h*.02), (r*1.1, -.05), (r*.7, h*.08), (.05, h*.3)], 72, k, .08, h*.07).parts[0][1]); finial and m.add('brass', lathe([(.001, h+1.3), (.03, h+.7), (.12, h+.45), (.03, h+.3), (.07, h-.05)], 10)); return m
def rail(r, a0=0, a1=360, y=0, h=1.05, mt='pale'):
    a = np.radians(np.linspace(a0, a1, max(8, int((a1-a0)*r/18)))); p = lambda q, dy, rr=r: np.stack([np.cos(q)*rr, 0*q+y+dy, np.sin(q)*rr], 1); m = Model((mt, tube(p(a, h), .045, 6)), (mt, tube(p(a, .12), .03, 5))); n = max(3, int(math.radians(a1-a0)*r/.55)); b = np.radians(np.linspace(a0, a1, n)); u = np.linspace(0, 1, 7)
    for i, q in enumerate(b[:-1]): d = (b[1]-b[0]); m.add(mt, tube(p(q+d*np.sin(u*pi)*.5, .12+u*(h-.12)), .018, 4)); m.add(mt, tube(p(q+d-d*np.sin(u*pi)*.5, .12+u*(h-.12)), .018, 4)); i % 4 == 0 and m.add(mt, tube([p(np.array([q]), 0)[0], p(np.array([q]), h+.22)[0]], [.05, .035], 6))
    return m
@cached
def treehouse(rt=2.4, ro=6.2, floors=1, seed=0, gate=(80, 110), wall=True, top='leafroof', lamps=6):
    """House ring around a trunk of radius rt: deck, wall with pointed windows, swinging roof."""
    m = Model(('pale', lathe([(rt*.8, 0), (ro, 0), (ro+.12, -.12), (ro, -.3), (rt*1.7, -.75), (rt*.9, -2.6)], 64))); rng = R(seed); m.put(rail(ro-.12, gate[1]-360, gate[0]))
    for k in range(12): a = k/12*2*pi; u = np.linspace(0, 1, 9); q = rt*.95+(ro-.4-rt*.95)*u**.7; y = -4.2+(3.95)*u**1.9; m.add('pale', tube(np.stack([np.cos(a)*q, y, np.sin(a)*q], 1), np.linspace(.2, .1, 9), 6))
    y = 0; rw = rt+(ro-rt)*.52
    for f in range(floors):
        hh = 3.1; n = int(2*pi*rw/1.9); rf = rw*(1-.12*f)
        for k in range(n):
            a = 360*k/n; G = T((0, y, 0), a) @ T((0, 0, rf)); w = 2*pi*rf/n+.06; op = abs((90-a+180) % 360-180) < 14 if f == 0 else False; m.add('pale', archway(w, hh, w*.31, .14, True, 12, .75), G); m.add('pale', tube([(-w/2, 0, .06), (-w/2, hh, .06)], .07, 6), G)
            if not op: m.add('elfpane' if rng.random() < .55 else 'pane', box(w*.66, hh*.8, .02, (0, .1, -.06)), G); m.add('pale', box(w*.8, .7, .1, (0, 0, .02), .02), G); [m.add('pale', beam((q*w*.2, .7, .02), (0, hh*.86, .02), .03, .03), G) for q in (-1, 1)]
        m.put(petals([(rt*.7, hh+2.5), (rf*.62, hh+1.5), (rf*.9, hh+.45), (rf*1.28, -.15+hh), (ro*1.02-f, hh-.1)], 96, 12, .05, .16, top), T((0, y, 0))); m.add('pale', petals([(ro*1.01-f, hh-.12), (rf*1.2, hh-.2), (rf, hh)], 96, 12, .05, .16).parts[0][1], T((0, y, 0))); y += hh+1.4
    for k in range(lamps): a = 2*pi*(k+.5)/lamps; m.put(teardrop(), T((math.cos(a)*(ro*.97), 2.85, math.sin(a)*(ro*.97))))
    return m.done()
def teardrop(s=1., drop=.35): m = Model(('lampgreen', lathe([(.001, 0), (.045, -.07), (.07, -.16), (.045, -.24), (.001, -.27)], 10)), ('pale', lathe([(.02, .02), (.09, -.05), (.05, -.02)], 8)), ('rope', tube([(0, 0, 0), (0, drop, 0)], .008, 4))); [m.add('pale', tube([(0, -.0, 0), (math.cos(a)*.1, -.12, math.sin(a)*.1), (0, -.31, 0)], .008, 4)) for a in np.linspace(0, 2*pi, 5)[:-1]]; return Model().put(m, T((0, -drop, 0), 0, s))
def spiral(r0, r1, y0, y1, turns=1.5, a0=0, mt='pale'):
    """Stairs winding around a trunk, with a rail."""
    n = int((y1-y0)/.2); m = Model(); a = a0+turns*2*pi*np.linspace(0, 1, n); y = np.linspace(y0, y1, n); w = r1-r0; m.add(mt, many(box(w, .07, (r0+r1)/2*turns*2*pi/n*1.25, ((r0+r1)/2, 0, 0), .01), [T((0, q, 0), -math.degrees(b)) for q, b in zip(y, a)])); c = lambda r, dy: np.stack([np.cos(a)*r, y+dy, np.sin(a)*r], 1); m.add(mt, tube(c(r1-.04, 1.05), .04, 6)); m.add(mt, tube(c(r1-.04, .0), .06, 5)); m.add(mt, join([tube([p, p+[0, 1.05, 0]], .02, 4) for p in c(r1-.04, 0)[::3]])); return m.done()
@cached
def pavilion(r=2.6, h=3.2, k=8, top='leafroof', roof=3.4, lamp=True):
    m = Model(('pale', lathe([(.01, .18), (r*1.25, .18), (r*1.3, 0)], 48)), ('pale', lathe([(.01, .36), (r*1.1, .36), (r*1.1, .18)], 48))); u = np.linspace(0, 1, 9)
    for i in range(k): a = 2*pi*i/k; b = a+2*pi/k; p = lambda q, rr, y: (math.cos(q)*rr, y, math.sin(q)*rr); m.add('pale', tube([p(a, r*(1+.05*math.sin(x*pi)), .36+x*(h-.36)) for x in u], .075-.03*np.sin(u*pi), 8)); [m.add('pale', tube([p(a+(b-a)*(x*.5 if s > 0 else 1-x*.5), r, h*.72+h*.3*math.sin(x*pi/2)) for x in u], .035, 5)) for s in (1, -1)]
    m.put(elfroof(r*1.12, roof, k, top), T((0, h, 0))); lamp and m.put(teardrop(1.6, .6), T((0, h+.4, 0))); return m.done()
