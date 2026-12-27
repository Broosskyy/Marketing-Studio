"""Affe: modelliert als Abstandsfeld, passt auf die Knochen in godot/affe.gd. Aufruf: affe.py <schau.png|-> <ziel.bin> [px]"""
import sys, numpy as np, json; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from sdf import *
SCH, ELL, HG = (.43, 1.5, 0), (.8, 1.15, 0), (1.06, .905, 0)
HUE, KNI, KNO = (.2, .78, 0), (.265, .44, .05), (.275, .15, .0)
u = V(HG[0] - ELL[0], HG[1] - ELL[1], 0); u /= ln(u); q_ = V(-u[1], u[0], 0)  # Armrichtung, Handruecken
def H(a, b, c): return tuple(V(*HG) + u * a + q_ * b + V(0, 0, c))
NAMEN = ['fell', 'haut', 'auge', 'stoffA', 'stoffB', 'hose', 'sohle', 'schuh', 'gold', 'band']
def falten(p):  # Stoffwurf: gerichtetes Rauschen, stark an Ellbogen, Bund und Knie
    a = fbm(p * V(5, 15, 5) + rau(p * 4)[..., None] * 1.6, 3) - .5; return a
def kopf(p, s):
    c = su(.10, ell(s, (0, 1.90, -.03), (.235, .235, .25)), ell(s, (0, 2.03, -.05), (.12, .12, .18)), ell(s, (.13, 1.80, -.04), (.12, .13, .16)), kap(s, (0, 1.55, -.03), (0, 1.8, -.03), .15)); return c
def gesicht(p, s):
    brau = su(.05, kap(s, (0, 1.935, .185), (.10, 1.95, .175), .042, .045), kap(s, (.10, 1.95, .175), (.175, 1.905, .10), .045, .035))
    schn = su(.07, ell(s, (0, 1.735, .17), (.15, .10, .125)), ell(s, (0, 1.665, .135), (.125, .075, .115)), ell(s, (.075, 1.75, .19), (.075, .065, .08)))
    wange = ell(s, (.10, 1.80, .125), (.10, .085, .10)); nase = su(.03, kap(s, (0, 1.90, .19), (0, 1.825, .245), .028, .034), ell(s, (.036, 1.812, .262), (.036, .027, .032)))
    d = su(.055, brau, schn, wange, ell(s, (0, 1.87, .10), (.17, .10, .115))); d = su(.03, d, nase)
    d = sm(.022, d, ell(s, (.082, 1.872, .232), (.052, .034, .045)))
    d = sm(.012, d, ell(s, (.034, 1.808, .294), (.0155, .012, .02))); d = su(.03, d, kap(s, (0, 1.672, .250), (.062, 1.682, .228), .022, .014))
    L = ln(s - V(.082, 1.868, .158)); lid = np.maximum(L - .069, -((s - V(.082, 1.886, .19)) @ V(-.26, .96, .08))); lid2 = np.maximum(L - .066, ((s - V(.082, 1.838, .19)) @ V(0, .99, .1))); d = su(.01, d, np.minimum(lid, lid2))
    o = ell(s, (.262, 1.845, -.02), (.042, .085, .072)); o = sm(.02, o, ell(s, (.285, 1.845, .012), (.028, .055, .044))); return su(.02, d, o)
def hand(s):
    d = su(.05, box(s, H(.115, 0, 0), (.055, .03, .055), .03, np.stack([u, q_, V(0, 0, 1)], 1)), kap(s, H(-.04, 0, 0), H(.07, 0, 0), .058, .052))
    for i, z in enumerate((.055, .019, -.018, -.053)):
        l = (.0, .012, .008, -.012)[i]; a, b, c = H(.155, .004, z), H(.215 + l, -.004, z * 1.12), H(.252 + l, -.042, z * 1.12); d = su(.014, d, np.minimum(kap(s, a, b, .0235, .0215), kap(s, b, c, .0215, .018)))
    return su(.03, d, np.minimum(kap(s, H(.07, -.005, .05), H(.125, -.02, .098), .027, .024), kap(s, H(.125, -.02, .098), H(.175, -.035, .103), .024, .019)))
def rumpf(p, s, fein=False):
    b = su(.12, ell(s, (0, 1.36, .015), (.36, .25, .235)), ell(s, (0, 1.07, .045), (.315, .27, .245)), ell(s, (.16, 1.40, .09), (.18, .15, .15)), ell(s, (.33, 1.47, -.01), (.17, .15, .165)))
    b = su(.03, b, tor(p, (0, .865, .03), .275, .035, s=(1, .82)) - .004); return b
def aermel(s):
    a = su(.07, kap(s, (.36, 1.52, 0), (.45, 1.47, 0), .135, .138), kap(s, (.45, 1.47, 0), ELL, .137, .112), kap(s, ELL, H(-.055, 0, 0), .114, .092)); bund = kap(s, H(-.045, 0, 0), H(-.005, 0, 0), .078, .074); return su(.02, a, bund)
def kapuze(p, s):
    M = rot('x', .42); d = tor(p, (0, 1.625, -.035), .185, .062, M, s=(1.08, 1)); sack = ell(s, (0, 1.50, -.235), (.20, .165, .085)); return sm(.03, su(.07, d, sack), ell(s, (0, 1.70, -.15), (.13, .12, .06)))
def hosen(p, s):
    h = su(.08, ell(s, (0, .83, .015), (.285, .15, .22)), kap(s, HUE, KNI, .155, .128)); h = su(.05, h, kap(s, KNI, (.275, .17, .005), .13, .118))
    t = box(s, (.385, .56, .035), (.022, .085, .075), .018, rot('z', .19)); k = box(s, (.392, .625, .035), (.024, .022, .08), .012, rot('z', .19)); return su(.012, h, t, k)
def schuh(s):
    o = su(.06, ell(s, (.28, .10, .13), (.10, .075, .15)), kap(s, (.275, .12, -.02), (.275, .17, -.01), .098, .10), ell(s, (.278, .13, .06), (.085, .085, .13))); o = np.maximum(o, -(s[..., 1] - .055)); zun = box(s, (.277, .205, .085), (.05, .055, .012), .012, rot('x', -.55)); return su(.015, o, zun)
def sohle(s):
    q = s - V(.28, .035, .075); w = .098 + .012 * stp(-.02, .16, q[..., 2]) - .018 * stp(0, -.2, q[..., 2]); e = np.hypot(q[..., 0] / w, q[..., 2] / .21); r = (e ** 1 - 1) * .09; z = np.abs(q[..., 1]) - .033; h = 1.6; k = np.stack([np.abs(q[..., 0]) - w * (1 - np.clip(np.abs(q[..., 2]) / .222, 0, 1) ** 3.2) ** (1 / 2.2), z], -1) + .012; return ln(np.maximum(k, 0)) + np.minimum(k.max(-1), 0) - .012 + 0 * r * h
def kette(p, s):
    M = rot('x', .62); d = np.minimum(kap(s, (.078, 1.372, .298), (.115, 1.50, .235), .011), kap(s, (.115, 1.50, .235), (.13, 1.58, .13), .011)); a = kug(s, (0, 1.418, .262), .0); w = np.arctan2(p[..., 1] - 1.372, p[..., 0]); an = ln(np.stack([np.hypot(p[..., 0], p[..., 1] - 1.372) - .078, p[..., 2] - .300], -1)) - .027 * (1 - .55 * np.abs(np.clip((w + np.pi / 2) / 1.35, -1, 1))); an = np.maximum(an, p[..., 1] - 1.365); return np.minimum(d, an) + 0 * a
def felder(p, fein=False):
    s = spg(p); M = [None] * 10; ff = falten(p) if fein else 0
    M[0] = kopf(p, s); M[1] = np.minimum(gesicht(p, s), hand(s)); M[2] = kug(s, (.082, 1.868, .160), .056)
    ell_ = np.exp(-(ln(s - V(*ELL)) / .16) ** 2) + np.exp(-(ln(s - V(*HG) - V(-.09, .085, 0)) / .10) ** 2); bau = np.exp(-((p[..., 1] - .97) / .11) ** 2)
    st = ff * (.018 + .028 * bau) if fein else 0; sa = ff * (.016 + .05 * ell_) if fein else 0; kn = np.exp(-((p[..., 1] - .46) / .09) ** 2) + 1.5 * np.exp(-((p[..., 1] - .22) / .07) ** 2)
    M[3] = np.minimum(rumpf(p, s) + st, kapuze(p, s) + (ff * .02 if fein else 0)); M[4] = aermel(s) + sa; M[5] = hosen(p, s) + (ff * (.014 + .035 * kn) if fein else 0); M[6] = sohle(s); M[7] = schuh(s); M[8] = kette(p, s)
    tasche = box(p, (0, 1.03, .285), (.17, .085, .03), .02, rot('x', .06)); M[3] = su(.012, M[3], np.maximum(tasche, M[3] - .013)); ko = np.minimum(kap(s, (.10, 1.59, .145), (.125, 1.45, .262), .012), kap(s, (.125, 1.45, .262), (.13, 1.25, .272), .012)); M[9] = np.minimum(ko, kap(s, (.13, 1.26, .272), (.13, 1.215, .275), .017))
    for i in (3, 4, 5): M[i] = M[i] + .004
    return np.stack(M, -1)
def mund(s, w): return np.exp(-((s[..., 1] - 1.697 - .9 * s[..., 0] ** 2) / w) ** 2) * stp(.15, .11, s[..., 0]) * (s[..., 2] > .12)
def grob(p): return felder(p).min(-1)
def fein(p):
    M = felder(p, True); m = M.argmin(-1); d = M.min(-1); s = spg(p); k = 0 * d
    f = m == 0; k += f * (-.010 * (fbm(p * V(38, 9, 38) + rau(p * 9)[..., None] * 2.5, 3) - .35))
    h = m == 1; k += h * (.0035 * (fbm(p * 45, 3) - .5) + .004 * np.abs(np.sin(p[..., 1] * 95 + 5 * rau(p * 18))) * stp(.12, .2, p[..., 2]) * (np.exp(-((p[..., 1] - 1.985) / .03) ** 2)))
    k += h * mund(s, .010) * .011; y = p[..., 1]; bund = ((m == 3) & (y < .905)); w = np.arctan2(p[..., 0], p[..., 2] - .03); k += bund * .0035 * np.sin(w * 88)
    a = (s - V(*HG)) @ u; am = (m == 4); wa = np.arctan2(p[..., 2], (s - V(*HG)) @ q_); k += (am & (a > -.052)) * .003 * np.sin(wa * 34)
    k += (m == 3) * (np.abs(p[..., 0]) < .012) * (p[..., 2] > 0) * (y < 1.52) * (-.0025 * np.sign(np.sin(y * 420)))
    k += (m == 6) * .0025 * np.sign(np.sin(p[..., 2] * 190)) * (y < .03); k += (m == 7) * (-.006) * (np.abs(((p[..., 2] - .05) * 38 + 50) % 1 - .5) < .22) * (np.abs(s[..., 0] - .277) < .045) * (y > .12) * (p[..., 2] > .04)
    return d + k
def gewichte(v):
    """Knochengewichte aus Abstaenden zu den Achsen, weich an den Gelenken"""
    W = np.zeros((len(v), 11), F); x, y, z = v.T; li = x < 0; s = spg(v); a = (s - V(*SCH)) @ (V(*ELL) - V(*SCH)) / ln(V(*ELL) - V(*SCH)); arm = stp(-.13, .11, a) * stp(.20, .34, s[:, 0] + .35 * np.clip(y - 1.30, -.3, .3)); arm = np.where((y < 1.05) & (s[:, 0] < .5), 0, arm); arm = np.where(s[:, 0] > .62, 1, arm); vor = stp(-.09, .09, (s - V(*ELL)) @ u)
    kopf_ = stp(1.58, 1.72, y + .25 * z) * (s[:, 0] < .4); kopf_ = np.where((z < -.12) & (y < 1.72), kopf_ * stp(1.62, 1.72, y), kopf_); br = stp(.88, 1.16, y); bein = stp(.90, .72, y) * stp(.0, .09, s[:, 0]) * (s[:, 0] < .6); bein = np.where(y < .62, 1, bein) * (s[:, 0] < .6); sch = stp(.53, .35, y); r = 1 - arm; rk = r * (1 - kopf_)
    W[:, 2] = r * kopf_; W[:, 1] = rk * (1 - bein) * br; W[:, 0] = rk * (1 - bein) * (1 - br)
    for m, A, B, L, K in ((li, 3, 4, 7, 8), (~li, 5, 6, 9, 10)): W[m, A] = (arm * (1 - vor))[m]; W[m, B] = (arm * vor)[m]; W[m, L] = (rk * bein * (1 - sch))[m]; W[m, K] = (rk * bein * sch)[m]
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); return i.astype(np.uint8), w / w.sum(1)[:, None]
C = lambda h: (np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], F) / 255)
LOOKS = {  # Fell, Haut, Hoodie, Aermel, Hose, Sohle, Schuh, Kordel, Muster
    'classic': ('3a2318', 'a87858', 'b0131b', '17171b', '26282d', 'eeeae2', 'c01a22', 'ffb80a', ''), 'shades': ('241a18', '8a6048', '19191d', '19191d', '2c3444', 'f2f2f2', 'e8e4da', 'e8e4da', ''),
    'bucket': ('6a4424', 'c89468', 'ffb80a', 'f2ead8', '3a4a5c', 'ffffff', '2f7fd0', '1b1b20', ''), 'tactic': ('2a221c', '8c684e', '4a5238', '5b6244', '3a3f30', '1c1c1c', '2c2a26', '1c1c1c', 'tarn'),
    'circus': ('4a2a18', 'c08a62', 'c01a22', 'f2ead8', '2a1a4a', 'ffb80a', 'c01a22', 'ffb80a', 'streifen'), 'storm': ('30343c', '9a8a84', '203a6a', '7fc4ff', '1c222e', 'bfe4ff', '1c222e', '7fc4ff', ''),
    'white': ('d8d4cc', 'c89a88', 'f0ece4', '1b1b20', '8a8478', 'ffffff', 'f0ece4', 'c01a22', ''), 'block': ('4a3020', 'a07850', '3f7a34', '6a4426', '3a4aa0', '777777', '555555', 'e8e8e8', 'block'),
    'cyber': ('1c1824', '84606c', '14141c', '101018', '181820', '18f0ff', '20202a', 'ff2a9a', 'neon'), 'gold': ('8a5a10', 'd8a860', 'd8a010', '1b1b20', '1b1b20', 'ffe08a', 'd8a010', 'ffffff', ''), 'super': ('d89a10', 'e8b070', '5a1020', 'ffc23a', '1b1b20', 'ffc23a', '5a1020', 'ffc23a', '')}
def schrift(p):
    from PIL import Image, ImageDraw, ImageFont
    from fontTools.ttLib import TTFont; import io as _i
    t = TTFont(__file__.rsplit('/', 3)[0] + '/godot/schrift/bowlby.woff2'); t.flavor = None; b = _i.BytesIO(); t.save(b); W, Hh = 1200, 800; im = Image.new('L', (W, Hh)); d = ImageDraw.Draw(im)
    b.seek(0); f = ImageFont.truetype(b, 200); d.text((W / 2, 250), 'AFFEN', 255, f, 'mm'); b.seek(0); f = ImageFont.truetype(b, 172); d.text((W / 2, 440), 'KÄFIG', 255, f, 'mm'); b.seek(0); f = ImageFont.truetype(b, 62); d.text((W / 2, 585), 'KÖLN · MENDIG', 255, f, 'mm'); a = np.asarray(im, F) / 255
    x = np.clip((-p[:, 0] / .60 + .5) * W, 0, W - 1).astype(int); y = np.clip((1.345 - p[:, 1]) / .39 * Hh, 0, Hh - 1).astype(int); return a[y, x] * (p[:, 2] < 0) * (np.abs(p[:, 0]) < .3) * (p[:, 1] < 1.345) * (p[:, 1] > .955)
def farben(L, p, M, nz):
    m = M.argmin(-1); fe, ha, sa, sb, ho, so, sc, bd, mu = LOOKS[L]; s = spg(p); y = p[:, 1]; c = np.zeros((len(p), 3), F); r = np.full(len(p), .85, F); n = fbm(p * 7)[:, None]
    fe, ha, sa, sb, ho, so, sc, bd = map(C, (fe, ha, sa, sb, ho, so, sc, bd)); faden = (.93 + .14 * fbm(p * 60))[:, None]
    def setz(i, f, ro): k = m == i; c[k] = (f if f.ndim == 1 else f[k]) * np.ones((k.sum(), 1)); r[k] = ro if np.isscalar(ro) else ro[k]
    str_ = fbm(p * V(38, 9, 38) + rau(p * 9)[:, None] * 2.5, 3)[:, None]; setz(0, fe * (.55 + .95 * str_), .9)
    hh = ha * (.82 + .36 * n); hh = hh * (1 - .7 * mund(s, .006)[:, None]) * (1 - .15 * mund(s, .022)[:, None]); dk = np.exp(-(ln((s - V(.082, 1.868, .2)) * V(1, 1.3, .6)) / .055) ** 2)[:, None]; hh = hh * (1 - .28 * dk); hh = mix(hh, hh * V(1.12, .82, .78), np.exp(-(ln(s - V(0, 1.81, .26)) / .05) ** 2)[:, None] * .7)
    knoe = (s[:, 0] > .9)[:, None] * np.exp(-((((s - V(*HG)) @ u) - .165) / .02) ** 2)[:, None]; hh = hh * (1 - .25 * knoe); setz(1, hh, .5)
    d = ln((s - V(.079, 1.868, .160))[:, :2]); au = np.where((d < .0285)[:, None], V(.42, .20, .05) * (1.4 - d[:, None] / .0285 * .8), V(.93, .90, .85)); au = np.where((d < .0135)[:, None], V(.01, .01, .01), au); au = np.where((ln((p - V(0, 0, 0))[:, :2] - np.stack([np.sign(p[:, 0]) * .079 - .009, 0 * y + 1.879], -1)) < .006)[:, None], V(1, 1, 1), au); setz(2, au, .08)
    if mu == 'tarn':
        a = fbm(p * 6 + 3); b = fbm(p * 7 + 11); g = np.where((a > .55)[:, None], C('2c3022'), np.where((b > .54)[:, None], C('7a7350'), sa)); sa_ = g; sb_ = g; ho = np.where((a > .55)[:, None], C('25281d'), ho)
    elif mu == 'streifen': q = (np.sin(p[:, 0] * 48) > 0)[:, None]; sa_ = np.where(q, sa, C('f2ead8')); sb_ = np.where((np.sin((s @ u) * 48) > 0)[:, None], sa, C('f2ead8'))
    elif mu == 'block': q = _z = np.random.default_rng(1).random(4096)[(np.floor(p * 16).astype(int) @ np.array([7, 57, 131])) & 4095][:, None]; sa_ = sa * (.7 + .6 * q); sb_ = sb * (.7 + .6 * q); ho = ho * (.7 + .5 * q); fe = fe
    elif mu == 'neon': l1 = np.abs((p[:, 1] * 9) % 1 - .5) < .045; l2 = np.abs(p[:, 0] - .18) < .008; sa_ = np.where((l1 & (p[:, 0] > .02))[:, None], C('18f0ff'), np.where(l2[:, None], C('ff2a9a'), sa)); sb_ = np.where((np.abs(((s @ u) * 7) % 1 - .5) < .05)[:, None], C('ff2a9a'), sb)
    else: sa_, sb_ = sa, sb
    sa_ = sa_ * np.ones((len(p), 1)); t = schrift(p)[:, None]; hell = sa.mean() > .45; sa_ = mix(sa_, C('17171b') if hell else C('f4ecdc'), t); bb = ((y < .905) | (np.abs(p[:, 0]) < .012) & (p[:, 2] > 0))[:, None]; sa_ = np.where(bb, sb * .8 if np.abs(sb - sa).sum() > .1 else sa * .6, sa_)
    a = (s - V(*HG)) @ u; sb_ = sb_ * np.ones((len(p), 1)); sb_ = np.where((a > -.052)[:, None], sa * .8, sb_); w = np.abs((s - V(*SCH)) @ V(.7, -.69, 0) - .13); sb_ = np.where(((w < .012) | (np.abs(w - .03) < .008))[:, None], bd, sb_)
    setz(3, sa_ * faden * (.8 + .4 * n), .88); setz(4, sb_ * faden * (.8 + .4 * n), .8); naht = np.abs(s[:, 0] - .35 - .1 * (.6 - y)) < .004; hh = ho * faden * (.7 + .6 * n); hh = np.where((naht & (y > .2))[:, None], hh * 1.6, hh); setz(5, hh * (1 - .35 * stp(.35, .12, y))[:, None], .92)
    setz(6, so * (.75 + .3 * n) * np.where((np.abs(y - .045) < .005)[:, None], .55, 1), .6); lz = (np.abs(((p[:, 2] - .05) * 38 + 50) % 1 - .5) < .22) & (np.abs(s[:, 0] - .277) < .045) & (y > .12) & (p[:, 2] > .04); sw = np.abs((p[:, 2] - .02) * .6 + (y - .10)) < .016; setz(7, np.where(lz[:, None], C('f4f0e8'), np.where((sw & (np.abs(s[:, 0] - .277) > .06))[:, None], bd, sc)) * (.85 + .25 * n), .5); setz(8, C('ffc23a') * np.ones((len(p), 1)), .18); setz(9, bd * faden, .7)
    return np.clip(c, 0, 1), r, m
def main(schau, ziel, px=1024):
    v, t = netz(grob, (-1.45, -.02, -.42), (1.45, 2.2, .5), .0075); print('fein', len(v), len(t)); k = np.where((v[:, 1] > 1.6) & (v[:, 2] > .02), 1., np.where(np.abs(v[:, 0]) > .98, .85, .35)); LOD = blender(v, t, (15000, 3200, 640, 230), k * .8); aus = {}; kopf_ = dict(netze=[], looks={})
    for j, (v, t) in enumerate(LOD):
        n = normalen(v, t, grob); fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); fn /= np.maximum(ln(fn), 1e-12)[:, None]
        W = (px, px // 4, px // 8, px // 16)[j]; v, t, n, uv, _ = entfalte(v, t, n, W, (5, 3, 2, 2)[j]); B = backe(grob, fein, v, t, n, uv, W); M = felder(B['p']); i, w = gewichte(v); m = M.argmin(-1); vm = felder(v).argmin(-1); pelz = np.where((vm == 0) & (grad(grob, v)[:, 1] > -.8), np.clip((v[:, 1] - 1.66) / .06, 0, 1) * np.clip(.35 + felder(v)[:, 1] / .05, 0, 1), 0)
        print('netz', j, len(v), len(t), 'px', B['da'].mean()); a = f'n{j}'; kopf_['netze'].append(dict(punkte=len(v), dreiecke=len(t), px=W))
        for q, x in dict(v=v, n=n, uv=uv, t=t.astype(np.int32), k=i, w=w.astype(F), f=pelz.astype(F)).items(): aus[a + q] = x
        _, r, _ = farben('classic', B['p'], M, B['g']); aus[a + 'rel'] = webp(bild(np.concatenate([B['tn'][:, :2] * .5 + .5, B['ao'][:, None], r[:, None]], -1), B['da']), 88)
        for L in LOOKS: c, r, m = farben(L, B['p'], M, B['g']); aus[a + L] = webp(bild(c, B['da']), 86 if j == 0 else 78)
        if j == 0 and schau != '-': zeige(schau, v, t, n, uv, aus)
    schreibe(ziel, kopf_, aus); import os; print(ziel, os.path.getsize(ziel) / 1e6)
def zeige(pfad, v, t, n, uv, aus): pass
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1024)
