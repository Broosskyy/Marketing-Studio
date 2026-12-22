"""Armour of the Cinder Syndicate, drawn with the plate tool of exosuit.py and laid over the clothes of a person.

The sign of the Syndicate is a sealed envelope: two flaps that meet in a V on the chest and on the face.
Called by wardrobe.trooper and wardrobe.postmaster. Sizes are written for Juno's body and scaled to the wearer.
"""
import numpy as np
import exosuit as X
import nx
import human as H
from cast import CAST
from sdf import V, box, cone, cylinder, ellipsoid, length, shell, smax, smin, sym, torus

IN, OUT = .012, .024                                                   # the clothes need the first centimetre
_head = {}


def head_box(fit):
    h = fit.head['head']
    v = fit.v[np.unique(H.F[H.faces('body')])]
    v = v[(v[:, 2] > h[2]-.040) & (np.abs(v[:, 0]) < .12)]
    lo, hi = v.min(0), v.max(0)
    return (lo+hi)/2, hi-lo


class Plates:
    def __init__(self, o, main, second, dark, trim, glow, metal='gun_metal', thick=0.):
        X.Q = 1. if o.q else .22
        self.o, self.s = o, X.Suit('plates', fit=o.fit)
        self.s.glow, self.s.metal, self.s.dark = glow, metal, dark
        self.main, self.second, self.dark, self.trim, self.glow, self.metal, self.t = main, second, dark, trim, glow, metal, thick
        t = self.s.torso.v
        near = np.abs(t[:, 2]-1.36) < .02
        self.kx = float(np.clip(np.abs(t[near, 0]).max()/.158, .92, 1.25))
        if 'juno' not in _head:
            _head['juno'] = head_box(H.Fit(H.shape(**CAST['juno']['traits'])))
        self.c0, self.r0 = _head['juno']
        self.c, self.r = head_box(o.fit)

    def add(self, name, bone, parts, both=False, helmet=False):
        parts = [p for p in parts if p]
        if not parts:
            return
        ob = nx.join(parts, name) if len(parts) > 1 else parts[0]
        if helmet:
            v = nx.verts(ob) if hasattr(nx, 'verts') else np.array([q.co[:] for q in ob.data.vertices])
            v = (v-self.c0)*(self.r/self.r0*.5+.5*(self.r/self.r0).mean())+self.c
            ob.data.vertices.foreach_set('co', v.astype(np.float32).ravel())
        pair = both and bone+'_r' in self.s.hd
        self.o.gear(name+('_r' if both else ''), ob, bone+('_r' if pair else ''))
        if both:
            self.o.gear(name+'_l', nx.mirror(ob), bone+('_l' if pair else ''))

    def plate(self, name, bone, base, frame, outline, mat=None, up=0., wide=True, both=False, helmet=False, inner=None, outer=None, **kw):
        k = self.kx if wide and frame in (X.front, X.fronts, X.back, X.backs) else 1.
        w = lambda pts: [(a*k, b) for a, b in pts]
        for key in ('steps', 'cuts', 'glows', 'slots'):
            if key in kw:
                kw[key] = [(w(q[0]),)+tuple(q[1:]) for q in kw[key]]
        if 'bolts' in kw:
            kw['bolts'] = [(a*k, b, c) for a, b, c in kw['bolts']]
        if 'ridge' in kw:
            kw['ridge'] = (w(kw['ridge'][0]),)+tuple(kw['ridge'][1:])
        i = IN if inner is None else inner
        u = (OUT if outer is None else outer)+up+(self.t if inner is None else 0)
        self.add(name, bone, self.s.plate(name, bone, base, frame, w(outline), mat or self.main, i, u, both=both, keep=True, **kw), both, helmet)

    def solid(self, name, bone, items, both=False, helmet=False):
        self.add(name, bone, self.s.solid(name, bone, items, keep=True), both, helmet)

    # ---- body
    def chest(self):
        s, C = self.s, self.s.chest
        self.plate('chest', 'chest', C, X.fronts, [(-.05, 1.446), (.030, 1.462), (.070, 1.480), (.128, 1.462), (.160, 1.410), (.158, 1.345), (.136, 1.286), (.090, 1.250), (-.05, 1.240)], rim=self.trim, bevel=.008, tris=5200, h=.0026,
                   steps=[([(-.05, 1.446), (.066, 1.478), (.132, 1.462), (.152, 1.420), (.060, 1.368), (-.05, 1.322)], .0060)],         # the closed flap
                   cuts=[([(.156, 1.405), (.060, 1.352), (.0, 1.310)], .0026), ([(.0, 1.300), (.052, 1.262)], .0018)], bolts=[(.126, 1.316, .0052), (.092, 1.278, .0052)])
        self.plate('flank', 'chest', s.torso, X.side, [(-.062, 1.318), (.030, 1.322), (.046, 1.270), (.030, 1.205), (-.040, 1.205), (-.066, 1.260)], self.dark, -.004, both=True, slots=[([(-.040, 1.286-.024*i), (.020, 1.294-.024*i)], .006) for i in range(3)], tris=1100)
        for i, (z, w) in enumerate(((1.204, .088), (1.156, .092), (1.108, .096))):
            self.plate(f'belly_{i}', 'spine', s.trunk, X.fronts, [(-.05, z+.012), (w*.8, z+.028), (w, z+.010), (w*.92, z-.016), (.030, z-.028), (-.05, z-.034)], self.second if i % 2 else self.main, -.003, cuts=[([(.040, z+.02), (.036, z-.03)], .0016)], tris=1100)

    def back(self):
        s = self.s
        self.plate('back', 'chest', s.torso, X.backs, [(-.05, 1.474), (.050, 1.470), (.116, 1.444), (.146, 1.388), (.126, 1.312), (.080, 1.250), (-.05, 1.232)], rim=self.trim, bevel=.008, tris=3200, h=.0028, cuts=[([(.140, 1.40), (.060, 1.350), (.0, 1.310)], .0024)])
        for i in range(4):
            z = 1.206-.040*i
            self.plate(f'lumbar_{i}', 'spine', s.trunk, X.backs, [(-.05, z+.016), (.030, z+.016), (.062-.006*i, z+.006), (.050-.006*i, z-.014), (-.05, z-.018)], self.dark if i % 2 else self.second, -.002-.001*i, tris=420)

    def hips(self):
        self.plate('tasset', 'hips', self.s.trunk, X.side, [(-.066, 1.022), (.050, 1.030), (.074, .985), (.060, .925), (.018, .872), (-.030, .880), (-.074, .950)], up=.004, both=True, rim=self.trim, steps=[([(-.046, 1.004), (.036, 1.010), (.052, .980), (.040, .934), (.012, .900), (-.020, .906), (-.052, .955)], .0034)], bolts=[(.0, .996, .005)], tris=1900)
        self.plate('groin', 'hips', self.s.trunk, X.fronts, [(-.05, 1.018), (.040, 1.022), (.050, 1.000), (.026, .940), (.012, .905), (-.05, .905)], self.dark, -.002, cuts=[([(.046, 1.0), (.0, .965)], .0018)], tris=800)

    def shoulders(self, big=0.):
        s, hd = self.s, self.s.hd
        A, E = hd['arm_r'], hd['fore_r']
        f = X.Limb(A, E, (.80, 0, .60), .062)
        self.plate('shoulder', 'arm', s.arm, f, [(-.062, -.046), (.0, -.070), (.062, -.046), (.090, .018), (.072, .072), (.0, .100), (-.072, .072), (-.090, .018)], up=.005+big, both=True, rim=self.trim, bevel=.008,
                   steps=[([(-.040, -.020), (.0, -.036), (.040, -.020), (.052, .022), (.040, .050), (.0, .066), (-.040, .050), (-.052, .022)], .0045+big*.4)], bolts=[(-.052, .056, .005), (.052, .056, .005)], tris=2800, h=.0026)
        self.plate('shoulder2', 'arm', s.arm, f, [(-.066, .084), (.0, .108), (.066, .084), (.062, .116), (.0, .138), (-.062, .116)], self.second, both=True, tris=700)
        self.plate('shoulder3', 'arm', s.upper, f, [(-.058, .126), (.0, .146), (.058, .126), (.054, .160), (.0, .182), (-.054, .160)], both=True, up=-.004, tris=700)

    def fores(self):
        s, hd = self.s, self.s.hd
        A, E, W = hd['arm_r'], hd['fore_r'], hd['hand_r']
        L = float(np.linalg.norm(W-E))
        self.plate('elbow', 'fore', s.elbow, X.Limb(E-H.unit(E-A)*.05, E+H.unit(E-A)*.05, (.15, -1, .1), .042), [(-.026, .018), (.0, .006), (.026, .018), (.032, .050), (.022, .084), (.0, .094), (-.022, .084), (-.032, .050)], self.second, both=True, bolts=[(0, .05, .008)], tris=800)
        self.plate('fore', 'fore', s.fore, X.Limb(E, W, (.72, -.45, .53), .040), [(-.042, .056), (.0, .038), (.042, .056), (.060, .110), (.048, L-.040), (.028, L-.022), (-.028, L-.022), (-.048, L-.040), (-.060, .110)], both=True, rim=self.trim,
                   steps=[([(-.022, .078), (.022, .078), (.028, .120), (.016, L-.050), (-.016, L-.050), (-.028, .120)], .0050)], slots=[([(-.012, .120+.014*i), (.012, .120+.014*i)], .005) for i in range(3)], tris=2300)

    def legs(self, thighs=True):
        s, hd = self.s, self.s.hd
        T, K, Fo = hd['thigh_r'], hd['shin_r'], hd['foot_r']
        if thighs:
            self.plate('thigh', 'thigh', s.thigh, X.Limb(T, K, (.42, .90, 0), .072), [(-.060, .110), (.010, .090), (.078, .108), (.092, .180), (.076, .300), (.036, .345), (-.030, .345), (-.068, .300), (-.080, .180)], up=.002, both=True, rim=self.trim,
                       steps=[([(-.060, .118), (.010, .100), (.076, .118), (.084, .180), (.004, .236), (-.072, .180)], .0045)], cuts=[([(-.078, .186), (.004, .246), (.088, .186)], .0022)], bolts=[(-.030, .312, .005), (.036, .312, .005)], tris=2600)
        self.plate('knee', 'shin', s.leg, X.Limb(K-H.unit(Fo-K)*.06, K+H.unit(Fo-K)*.06, (.05, 1, 0), .058), [(-.036, .008), (.0, -.006), (.036, .008), (.048, .050), (.032, .100), (.0, .118), (-.032, .100), (-.048, .050)], self.second, up=.006, both=True, steps=[([(-.020, .024), (.0, .014), (.020, .024), (.026, .050), (.018, .080), (.0, .092), (-.018, .080), (-.026, .050)], .004)], tris=1100)
        self.plate('shin', 'shin', s.shin, X.Limb(K, Fo, (.08, 1, 0), .050), [(-.036, .068), (.0, .052), (.036, .068), (.052, .120), (.046, .230), (.030, .300), (.0, .314), (-.030, .300), (-.046, .230), (-.052, .120)], up=.001, both=True, rim=self.trim, ridge=([(0, .06), (0, .30)], .022, .0050), cuts=[([(-.05, .150), (.0, .176), (.05, .150)], .0020)], tris=2300)

    # ---- helmets, drawn on Juno's head and then fitted
    def helmet(self, style):
        he = lambda p: smin(smax(ellipsoid(sym(p), (0, -.010, 1.654), (.090, .108, .090)), np.abs(p[..., 0])-.0835, .022), smin(ellipsoid(sym(p), (0, .016, 1.612), (.066, .080, .062)), cone(sym(p), (.018, .052, 1.590), (.0, .070, 1.572), .036, .026), .03), .03)
        a, b = np.meshgrid(np.linspace(-np.pi, np.pi, 90), np.linspace(-1.5, 1.5, 60))
        d = np.stack([np.cos(b)*np.sin(a), np.cos(b)*np.cos(a), np.sin(b)], -1).reshape(-1, 3)
        t = np.full(len(d), .07)
        for _ in range(30):
            t -= he((V(0, 0, 1.64)+d*t[:, None]).astype(np.float32))*.8
        e = type('E', (), dict(v=V(0, 0, 1.64)+d*t[:, None], __call__=lambda _, p: he(p)))()
        floor = lambda p: 1.556-.12*np.clip(p[..., 1]-.02, 0, .1)-p[..., 2]
        cap = lambda p, f: smax(f, floor(p), .003)
        A = X.around

        def P(name, outline, mat, inner, outer, frame=A, **kw):
            self.plate(name, 'head', e, frame, outline, mat, inner=inner, outer=outer, helmet=True, wide=False, **dict(dict(extra=cap, bevel=.004), **kw))
        crown = lambda p: (np.abs(p[..., 0]), -p[..., 1], 1.64-p[..., 2])
        self.solid('helmet', 'head', [(lambda p: smax(shell(he(p), -.004, .006, .002), floor(p), .003), (-.11, -.14, 1.52), (.11, .13, 1.77), self.dark, 2400, .0036)], helmet=True)
        if style in ('grunt', 'scout'):
            brow = [(-.05, 1.688), (.050, 1.690), (.110, 1.700), (.134, 1.698)] if style == 'grunt' else [(-.05, 1.712), (.060, 1.712), (.112, 1.706), (.140, 1.690)]
            P('hel_shell', brow+[(.150, 1.650), (.158, 1.600), (.170, 1.50), (.4, 1.50), (.4, 1.9), (-.05, 1.9)], self.main, .005, .016, tris=3800, h=.0027, cuts=[([(.176, 1.54), (.182, 1.640), (.150, 1.710), (.128, 1.765)], .0018)], slots=[([(.215, 1.640-.013*i), (.262, 1.640-.013*i)], .005) for i in range(3)])
            P('hel_ridge', [(-.05, -.082), (.010, -.082), (.014, -.030), (.012, .085), (-.05, .100)], self.second, .010, .021, crown, tris=700)
        if style == 'grunt':
            P('hel_visor', [(-.05, 1.686), (.050, 1.688), (.110, 1.698), (.128, 1.692), (.124, 1.664), (.060, 1.650), (-.05, 1.646)], 'visor', .003, .0100, tris=900)
            P('hel_brow', [(-.05, 1.700), (.050, 1.703), (.112, 1.714), (.140, 1.708), (.134, 1.696), (.110, 1.694), (.050, 1.684), (-.05, 1.682)], self.dark, .008, .024, tris=1000)
            P('hel_eyes', [(.016, 1.673), (.052, 1.677), (.054, 1.669), (.016, 1.664)], self.glow, .009, .0118, bevel=.001, tris=300, h=.0015)
            P('hel_jaw', [(-.05, 1.650), (.058, 1.654), (.128, 1.668), (.142, 1.656), (.150, 1.600), (.150, 1.50), (-.05, 1.50)], self.main, .006, .018, tris=2300, cuts=[([(.140, 1.650), (.050, 1.604), (.0, 1.575)], .0020)], bolts=[(.112, 1.600, .005)])
            self.breather()
        elif style == 'heavy':
            P('hel_shell', [(-.05, 1.694), (.060, 1.698), (.110, 1.700), (.138, 1.690), (.150, 1.640), (.160, 1.50), (.4, 1.50), (.4, 1.9), (-.05, 1.9)], self.main, .006, .022, bevel=.006, tris=3400, h=.0028, cuts=[([(.180, 1.52), (.180, 1.68), (.150, 1.74)], .0030)], bolts=[(.20, 1.60, .006), (.20, 1.70, .006)])
            P('hel_brow', [(-.05, 1.704), (.060, 1.708), (.128, 1.712), (.150, 1.690), (.130, 1.678), (.060, 1.676), (-.05, 1.670)], self.main, .006, .036, bevel=.007, tris=1300)
            P('hel_eyes', [(-.05, 1.670), (.060, 1.673), (.100, 1.676), (.098, 1.668), (.060, 1.664), (-.05, 1.661)], self.glow, .006, .0125, bevel=.001, tris=400, h=.0016)
            P('hel_jaw', [(-.05, 1.656), (.060, 1.658), (.118, 1.662), (.144, 1.672), (.154, 1.600), (.152, 1.50), (-.05, 1.50)], self.main, .006, .028, bevel=.007, tris=2400, cuts=[([(.146, 1.655), (.050, 1.606), (.0, 1.575)], .0028)], slots=[([(.040+.013*i, 1.585), (.040+.013*i, 1.560)], .0055) for i in range(4)], bolts=[(.118, 1.606, .006)])
        elif style == 'scout':
            P('hel_mask', [(-.05, 1.708), (.060, 1.708), (.112, 1.702), (.138, 1.684), (.146, 1.640), (.140, 1.50), (-.05, 1.50)], self.dark, .004, .015, bevel=.006, tris=2600, cuts=[([(.142, 1.640), (.050, 1.604), (.0, 1.575)], .0020)], slots=[([(.090, 1.575-.012*i), (.120, 1.580-.012*i)], .0046) for i in range(3)])
            self.lenses(he)
        elif style == 'post':
            P('hel_shell', [(-.05, 1.704), (.050, 1.704), (.112, 1.712), (.140, 1.700), (.150, 1.650), (.156, 1.600), (.166, 1.50), (.4, 1.50), (.4, 1.9), (-.05, 1.9)], self.main, .006, .020, bevel=.005, tris=4200, h=.0026, rim=self.trim, cuts=[([(.180, 1.54), (.182, 1.660), (.150, 1.722), (.125, 1.770)], .0020)], slots=[([(.212, 1.650-.015*i), (.270, 1.650-.015*i)], .006) for i in range(4)])
            # the face is a letter box: brass frame, burning slot, below it the envelope
            P('hel_slot', [(-.05, 1.694), (.064, 1.696), (.100, 1.690), (.100, 1.664), (.064, 1.658), (-.05, 1.656)], self.trim, .006, .026, bevel=.004, tris=1500, holes=[[(-.05, 1.683), (.062, 1.684), (.084, 1.680), (.084, 1.674), (.062, 1.669), (-.05, 1.667)]])
            P('hel_eyes', [(-.05, 1.686), (.086, 1.686), (.086, 1.666), (-.05, 1.664)], self.glow, .004, .0110, bevel=.001, tris=500, h=.0018)
            P('hel_jaw', [(-.05, 1.654), (.066, 1.656), (.104, 1.664), (.138, 1.690), (.148, 1.650), (.152, 1.600), (.150, 1.50), (-.05, 1.50)], self.main, .006, .022, bevel=.005, tris=2800, rim=self.trim, steps=[([(-.05, 1.654), (.066, 1.656), (.104, 1.664), (.140, 1.690), (.146, 1.655), (.056, 1.606), (-.05, 1.560)], .0050)], cuts=[([(.146, 1.648), (.056, 1.598), (.0, 1.572)], .0024)])
            P('hel_ridge', [(-.05, -.088), (.014, -.088), (.020, -.020), (.014, .100), (-.05, .110)], self.trim, .012, .026, crown, tris=900, cuts=[([(-.05, -.02), (.02, -.02)], .0024), ([(-.05, .03), (.02, .03)], .0024)])
        self.solid('hel_ear', 'head', [
            (lambda p: smax(cylinder(sym(p), (.080, -.014, 1.640), (.1035, -.014, 1.640), .026, .004), -cylinder(sym(p), (.0985, -.014, 1.640), (.12, -.014, 1.640), .017, .001), .001), (-.13, -.06, 1.60), (.13, .03, 1.68), self.dark if style != 'post' else self.trim, 1300, .0024),
            (lambda p: cylinder(sym(p), (.09, -.014, 1.640), (.1015, -.014, 1.640), .0085, .001), (-.13, -.05, 1.61), (.13, .02, 1.67), self.glow, 400, .0020)], helmet=True)

    def breather(self):
        c0, c1 = (.030, .098, 1.578), (.052, .122, 1.566)
        self.solid('hel_breather', 'head', [
            (lambda p: smin(box(sym(p), (0, .098, 1.585), (.024, .016, .017), .008), smax(cone(sym(p), c0, c1, .020, .0215), -cone(sym(p), (.046, .1155, 1.5693), (.07, .142, 1.555), .0155, .0155), .002), .006), (-.10, .05, 1.52), (.10, .16, 1.63), self.dark, 1700, .0024),
            (lambda p: np.maximum(cone(sym(p), (.043, .112, 1.571), (.0495, .119, 1.5675), .0150, .0150), np.abs(((p[..., 2]) % .007)-.0035)-.0018), (-.10, .08, 1.53), (.10, .15, 1.61), self.metal, 500, .0020)], helmet=True)

    def lenses(self, he):
        """Three lenses of different size, the big one on the aiming eye."""
        parts = []
        for x, z, r in ((.034, 1.672, .0195), (-.026, 1.680, .0125), (-.034, 1.650, .0090)):
            y = .12
            for _ in range(40):
                y -= float(he(np.array([[x, y, z]], np.float32))[0])*.8
            y += .006
            ring = lambda p, x=x, y=y, z=z, r=r: smax(cylinder(p, (x, y-.004, z), (x, y+.020, z), r, .003), -cylinder(p, (x, y+.013, z), (x, y+.05, z), r*.78, .001), .001)
            glass = lambda p, x=x, y=y, z=z, r=r: smax(ellipsoid(p, (x, y+.008, z), (r*.8, .009, r*.8)), cylinder(p, (x, y, z), (x, y+.03, z), r*.76, .001), .001)
            lo, hi = (x-r-.006, y-.012, z-r-.006), (x+r+.006, y+.030, z+r+.006)
            parts += [(ring, lo, hi, self.metal, 600, .0016), (glass, lo, hi, self.glow, 260, .0016)]
        self.solid('hel_lenses', 'head', parts, helmet=True)

    def seal(self):
        """Wax seal where the flaps meet, with a warm core."""
        C = self.s.chest
        y = .24
        for _ in range(60):
            y -= float(C(np.array([[0, y, 1.312]], np.float32))[0])*.8
        c = lambda a: (0, y+a, 1.312)
        th = lambda p: np.arctan2(p[..., 2]-1.312, p[..., 0])
        self.solid('seal_chest', 'chest', [
            (lambda p: smax(cylinder(p, c(.020), c(.0385+self.t), .0275, .005)-.0014*np.sin(th(p)*5+.6)-.0010*np.sin(th(p)*9), -cylinder(p, c(.0345+self.t), c(.08), .0165, .001), .002), (-.05, y, 1.26), (.05, y+.07, 1.36), self.trim, 1400, .0020),
            (lambda p: np.minimum(torus(p-V(*c(.0350+self.t)), (0, 0, 0), .0125, .0016, 1), np.minimum(box(p, c(.0345+self.t), (.0075, .0022, .0012), .0004, (0, 32, 0)), box(p, c(.0345+self.t), (.0075, .0022, .0012), .0004, (0, -32, 0)))), (-.03, y+.02, 1.28), (.03, y+.07, 1.345), self.glow, 500, .0013)])


def trooper(o, kind):
    heavy = kind == 'b'
    p = Plates(o, 'synd_plate', 'synd_dark', 'synd_dark', 'synd_trim', 'synd_glow', thick=.006 if heavy else 0.)
    p.chest()
    p.seal()
    p.back()
    p.fores()
    p.legs(kind != 'c')
    if kind != 'c':
        p.shoulders(.006 if heavy else 0.)
        p.hips()
    p.helmet({'a': 'grunt', 'b': 'heavy', 'c': 'scout'}[kind])


def cindermail(o):
    p = Plates(o, 'mail_plate', 'mail_dark', 'mail_dark', 'brass', 'mail_glow', 'brass', thick=.008)
    p.chest()
    p.back()
    p.hips()
    p.shoulders(.010)
    p.fores()
    p.legs()
    p.helmet('post')
