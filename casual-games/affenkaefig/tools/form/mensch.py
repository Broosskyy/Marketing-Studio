"""Mensch: Frau und Mann als Abstandsfeld, gleiche Knochenfolge wie godot/affe.gd. Aufruf: mensch.py <mann|frau> <ziel.bin> [px]"""
import sys, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from sdf import *
import affe as A
G = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('mann', 'frau') else 'mann'; FR = G == 'frau'
# Gelenke (Hoehe 2.15 = 1.76 m im Spiel)
SCH = (.180, 1.690, -.012) if FR else (.215, 1.700, -.012); u = V(.73, -.683, 0); u /= ln(u); q_ = V(-u[1], u[0], 0)
ELL = tuple(V(*SCH) + u * .345); HG = tuple(V(*SCH) + u * .655); HUE, KNI, KNO = (.115, 1.10, 0), (.125, .60, .02), (.13, .13, -.02)
def H(a, b, c): return tuple(V(*HG) + u * a + q_ * b + V(0, 0, c))
KY = 1.955  # Kopfmitte
def kopf(p, s):
    d = su(.05, ell(s, (0, KY + .045, -.018), (.118, .125, .145)), ell(s, (0, KY - .03, .035), (.094, .118, .098)))          # Schaedel, Gesicht
    kf = su(.045, kap(s, (0, KY - .148, .083), (.022 if FR else .038, KY - .142, .074), .023 if FR else .030), kap(s, (.040, KY - .125, .05), (.076 if FR else .086, KY - .065, -.01), .022 if FR else .030)); d = su(.05, d, kf)  # Kiefer
    d = su(.045, d, ell(s, (.058, KY - .035, .078), (.036, .034, .034)))                                                        # Wangen
    d = su(.03, d, kap(s, (.018, KY + .036, .116), (.07, KY + .034, .092), .014 if FR else .02))                                # Brauenbogen
    d = sm(.028, d, ell(s, (.046, KY + .004, .128), (.032, .019, .026)))                                                       # Augenhoehle
    nb = .0125 if FR else .0155; d = su(.022, d, kap(s, (0, KY + .02, .112), (0, KY - .042, .142), .011, nb)); d = su(.012, d, ell(s, (.0165, KY - .047, .128), (.0125, .0105, .014))); d = sm(.005, d, ell(s, (.0095, KY - .056, .137), (.0055, .004, .007)))
    lp = .0135 if FR else .0095; d = su(.012, d, kap(s, (0, KY - .082, .119), (.029, KY - .087, .102), lp, .004), kap(s, (0, KY - .098, .117), (.027, KY - .092, .102), lp * 1.15, .004))
    L = ln(s - V(.047, KY + .003, .090)); lo = np.maximum(L - .0355, -((s - V(.047, KY + .0165, .11)) @ V(-.12, .98, .12))); lu = np.maximum(L - .0340, (s - V(.047, KY - .012, .11)) @ V(.05, .99, .08)); d = su(.006, d, np.minimum(lo, lu))
    o = np.maximum(ell(s, (.122, KY - .01, -.018), (.016, .035, .024)), -ell(s, (.133, KY - .008, -.012), (.010, .022, .013))); d = su(.012, d, o)
    return su(.05, d, kap(s, (0, 1.70, -.03), (0, 1.86, -.012), .062 if FR else .080))
def auge(s): return kug(s, (.047, KY + .003, .090), .0318)
def brauen(s): return kap(s, (.020, KY + .037, .127), (.052, KY + .046, .113), .0062, .0062) if FR else np.minimum(kap(s, (.018, KY + .037, .137), (.05, KY + .046, .127), .0085, .0085), kap(s, (.05, KY + .046, .127), (.080, KY + .036, .098), .0085, .005))
def haar(p, s):
    st = .005 * np.sin(np.arctan2(p[..., 0], -p[..., 2] - .02) * 26 + p[..., 1] * 18 + 3 * rau(p * 9)); y = p[..., 1]; z = p[..., 2]
    if FR:
        kap_ = ell(p, (0, KY + .058, -.03), (.142, .142, .165)); stirn = KY + .128 - .9 * np.abs(p[..., 0] - .035) ** 1.25; k = np.maximum(kap_, -np.maximum(z - .035 - .35 * (y - KY - .02), -(stirn - y) * 0 + (y - stirn)) * 1.)
        k = np.maximum(kap_, np.minimum(stirn - y, z - .02 + .25 * (y - KY)) * .8); k = np.maximum(k, (KY - .10) - y)
        zopf = su(.05, kug(p, (0, KY + .12, -.185), .045), kap(p, (0, KY + .12, -.20), (.01, KY - .02, -.275), .052, .062), kap(p, (.01, KY - .02, -.275), (.03, KY - .25, -.245), .062, .045), kap(p, (.03, KY - .25, -.245), (.03, KY - .36, -.215), .045, .012))
        str_ = kap(s, (.112, KY + .06, .06), (.118, KY - .10, .055), .016, .007); return su(.02, k, zopf) + st * .4
    oben = su(.05, ell(p, (0, KY + .066, -.022), (.126, .128, .150)), ell(p, (.012, KY + .176, .060), (.088, .048, .080), ), ell(p, (-.01, KY + .172, -.03), (.092, .045, .10)))
    ansatz = KY + .122 - 6. * np.clip(s[..., 0] - .045, 0, 1) ** 1.6 + .012 * np.sin(p[..., 0] * 90); k = np.maximum(oben, np.minimum(ansatz - y, z - .022 + .2 * (y - KY)) * .8); return np.maximum(k, KY - .085 - y + .5 * np.clip(z, -.1, .05)) + st * .5
def bart(s): return np.maximum(kopf(s, s) - .006, np.maximum(s[..., 1] - (KY - .045 - .6 * np.clip(.07 - s[..., 0], 0, 1) * (s[..., 2] > 0)), -(s[..., 1] - KY + .185))) if not FR else 9 + 0 * s[..., 0]
def hand(s):
    R = np.stack([u, q_, V(0, 0, 1)], 1); d = su(.03, box(s, H(.085, 0, .002), (.042, .0165, .040), .015, R), kap(s, H(-.05, 0, 0), H(.05, 0, 0), .030, .028))
    for i, z in enumerate((.033, .011, -.011, -.031)):
        l = (0, .01, .004, -.014)[i]; a, b, c = H(.122, .002, z), H(.166 + l, -.006, z * 1.1), H(.200 + l, -.030, z * 1.1); d = su(.008, d, np.minimum(kap(s, a, b, .0118, .0108), kap(s, b, c, .0108, .0088)))
    return su(.016, d, np.minimum(kap(s, H(.045, -.004, .032), H(.09, -.014, .062), .0165, .014), kap(s, H(.09, -.014, .062), H(.128, -.026, .066), .014, .0105)))
def arm(s): return su(.03, kap(s, SCH, ELL, .052 if FR else .068, .041 if FR else .052), kap(s, ELL, tuple(V(*ELL) + u * .10), .041 if FR else .052, .041 if FR else .052), kap(s, tuple(V(*ELL) + u * .10), H(-.03, 0, 0), .041 if FR else .052, .029 if FR else .034))
def leib(p, s):
    if FR:
        b = su(.10, ell(s, (0, 1.56, -.01), (.165, .17, .105)), ell(s, (0, 1.36, .0), (.135, .16, .095)), ell(s, (0, 1.16, -.01), (.175, .13, .125)), kap(s, (.0, 1.72, -.03), SCH, .062, .054)); b = su(.05, b, ell(s, (.072, 1.525, .075), (.070, .070, .062)))
    else: b = su(.10, ell(s, (0, 1.58, -.01), (.205, .17, .125)), ell(s, (0, 1.36, .0), (.17, .20, .115)), ell(s, (0, 1.17, -.005), (.165, .12, .125)), kap(s, (.0, 1.745, -.035), SCH, .080, .070)); b = su(.06, b, ell(s, (.085, 1.60, .07), (.10, .075, .06)))
    return b
def oberteil(p, s):
    b = su(.08, leib(p, s), ell(s, (0, 1.12, -.018), (.182 if FR else .190, .22, .158))) - .015; hem = 1.13 if FR else 1.02; hals = tor(p, (0, 1.755, -.018), .078 if FR else .098, .016, rot('x', .38), s=(1.12, 1)); locker = .02 * stp(1.35, hem, p[..., 1]) * (.3 if FR else .7); b = np.maximum(b - locker, hem - p[..., 1]); b = np.maximum(b, -ell(s, (0, 1.80, .02), (.085 if FR else .105, .10, .13)))
    a = ELL if not FR else tuple(V(*SCH) + u * .17); ar = kap(s, SCH, tuple(V(*SCH) + u * (.15 if FR else .24)), .063 if FR else .084, .059 if FR else .080); ar = np.maximum(ar, ((s - V(*SCH)) @ u) - (.15 if FR else .24)); return su(.03, su(.05, b, ar), hals)
def hosen(p, s):
    w = 1. if not FR else .92; h = su(.07, ell(s, (0, 1.13, -.008), (.178 if FR else .172, .125, .135)), kap(s, (.105, 1.06, -.005), KNI, .112 * w, .078 * w)); h = su(.05, h, ell(s, (.075, 1.09, -.085), (.095, .10, .075)), kap(s, KNI, (.128, .17, -.02), .077 * w, .070 if not FR else .056)); h = np.maximum(h, p[..., 1] - 1.215)
    t = box(s, (.10, 1.09, -.158), (.052, .055, .006), .01, rot('x', .12)); return su(.008, h, t)
def guertel(p): return tor(p, (0, 1.198, -.005), .163 if FR else .158, .017, s=(1, .76 if FR else .77))
def schuh(s):
    o = su(.05, ell(s, (.13, .062, .085), (.058, .052, .105)), kap(s, (.13, .075, -.035), (.13, .16, -.028), .056, .060), ell(s, (.13, .095, .02), (.054, .062, .09))); o = np.maximum(o, .036 - s[..., 1]); return su(.01, o, box(s, (.13, .15, .035), (.032, .038, .008), .008, rot('x', -.55)))
def sohle(s):
    q = s - V(.131, .024, .04); w = .062 + .006 * stp(-.02, .10, q[..., 2]) - .010 * stp(0, -.12, q[..., 2]); k = np.stack([np.abs(q[..., 0]) - w * (1 - np.clip(np.abs(q[..., 2]) / .152, 0, 1) ** 3.2) ** (1 / 2.2), np.abs(q[..., 1]) - .023], -1) + .008; return ln(np.maximum(k, 0)) + np.minimum(k.max(-1), 0) - .008
def band(s):  # Festivalband am Handgelenk
    a = (s - V(*HG)) @ u + .02; r = ln((s - V(*HG)) - ((s - V(*HG)) @ u)[..., None] * u); return np.maximum(np.abs(a) - .012, np.abs(r - .036) - .005)
NAMEN = ['haut', 'haar', 'auge', 'braue', 'shirt', 'hose', 'sohle', 'schuh', 'guertel', 'band']
def felder(p, fein=False):
    s = spg(p); ff = A.falten(p) if fein else 0; y = p[..., 1]; M = [None] * 10
    M[0] = np.minimum(kopf(p, s), np.minimum(hand(s), arm(s))); M[1] = haar(p, s); M[2] = auge(s); M[3] = brauen(s)
    ae = np.exp(-(ln(s - V(*SCH) - u * .1) / .12) ** 2); M[4] = oberteil(p, s) + (ff * (.010 + .024 * np.exp(-((y - 1.25) / .10) ** 2) + .022 * ae) if fein else 0)
    kn = np.exp(-((y - .62) / .08) ** 2) + 1.6 * np.exp(-((y - .22) / .08) ** 2) + .8 * np.exp(-((y - 1.03) / .06) ** 2); M[5] = hosen(p, s) + (ff * (.007 + .022 * kn) if fein else 0)
    M[6] = sohle(s); M[7] = schuh(s); M[8] = guertel(p); M[9] = band(s) + (p[..., 0] < 0) * 1.; return np.stack(M, -1)
def grob(p): return felder(p).min(-1)
def fein(p):
    M = felder(p, True); m = M.argmin(-1); d = M.min(-1); s = spg(p); y = p[..., 1]; k = 0 * d
    k += (m == 1) * (-.006) * (fbm((p * V(1, .25, 1) if not FR else p * V(1, .3, 1)) * 70 + rau(p * 9)[..., None] * 2, 3) - .4); k += (m == 0) * .0012 * (fbm(p * 90, 2) - .5)
    k += (m == 0) * np.exp(-((y - (KY - .0905) - .10 * s[..., 0] * (1 if FR else .5)) / .0028) ** 2) * stp(.034, .024, s[..., 0]) * (p[..., 2] > .08) * .005
    k += (m == 4) * ((y < (1.145 if FR else 1.035)) * .002 * np.sign(np.sin(y * 900))); na = np.abs(s[..., 0] - .150 - .02 * (1.1 - y)) < .0035; k += (m == 5) * na * (-.002)
    k += (m == 7) * (-.004) * (np.abs(((p[..., 2] - .02) * 52 + 50) % 1 - .5) < .22) * (s[..., 0] > .105) * (s[..., 0] < .155) * (y > .08) * (p[..., 2] > .02); k += (m == 6) * .0015 * np.sign(np.sin(p[..., 2] * 260)) * (y < .02); return d + k
def gewichte(v):
    W = np.zeros((len(v), 11), F); x, y, z = v.T; li = x < 0; s = spg(v); a = (s - V(*SCH)) @ u; arm_ = stp(-.075, .065, a) * stp(-.045, .035, leib(v, s) - arm(s)); arm_ = np.where(s[:, 0] > SCH[0] + .16, 1, arm_); arm_ *= y > .9
    vor = stp(-.05, .05, (s - V(*ELL)) @ u); kopf_ = stp(1.75, 1.84, y + .15 * z) * (s[:, 0] < .2); kopf_ = np.where((z < -.13) & (y > 1.5) & (s[:, 0] < .12), 1, kopf_); br = stp(1.16, 1.36, y); bein = stp(1.17, 1.00, y) * stp(.0, .05, s[:, 0]); bein = np.where(y < .95, 1, bein); sch = stp(.66, .53, y); r = 1 - arm_; rk = r * (1 - kopf_)
    W[:, 2] = r * kopf_; W[:, 1] = rk * (1 - bein) * br; W[:, 0] = rk * (1 - bein) * (1 - br)
    for m, a_, b_, l_, k_ in ((li, 3, 4, 7, 8), (~li, 5, 6, 9, 10)): W[m, a_] = (arm_ * (1 - vor))[m]; W[m, b_] = (arm_ * vor)[m]; W[m, l_] = (rk * bein * (1 - sch))[m]; W[m, k_] = (rk * bein * sch)[m]
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); return i.astype(np.uint8), w / np.maximum(w.sum(1), 1e-6)[:, None]
C = A.C
# Haut, Haar, Augen, Shirt, Aermelbund, Hose, Sohle, Schuh, Band, Muster
LOOKS = {'mann': {'jonas': ('d9a383', '3a2416', '3f6a8a', '17171b', '17171b', '2c3a55', 'f2f0ea', 'f2f0ea', 'ffb80a', 'logo'), 'emre': ('b67a54', '120d0b', '3a2010', 'b0131b', 'b0131b', '1d1e22', 'f2f0ea', 'b0131b', 'ffb80a', 'logo'), 'malik': ('5e3a26', '0c0908', '24140c', 'f0ece4', 'f0ece4', '5a5a4a', 'ffffff', '1b1b20', 'c01a22', 'logo'),
    'finn': ('e6b596', 'c08a3c', '4a7a5a', '2f5a8a', '2f5a8a', '6a5a44', 'eeeae2', '7a4a2a', '18c0c8', 'streifen'), 'security': ('c48e6c', '1a1512', '3a2a1a', '14151a', '14151a', '16171c', '111111', '111111', 'ffe000', 'weste'), 'rave': ('c9926e', 'e8e4da', '2a6a5a', '2a1040', '2a1040', '121216', '18f0ff', '20202a', 'ff2a9a', 'batik')},
 'frau': {'lena': ('e4b094', '5a3218', '4a7a8a', 'c01a22', 'c01a22', '2a3a58', 'f2f0ea', 'f2f0ea', 'ffb80a', 'logo'), 'aylin': ('c48a64', '140e0c', '3a2412', 'f0ece4', 'f0ece4', '1b1b20', 'ffffff', 'c01a22', 'ffb80a', 'logo'), 'zoe': ('6a422c', '0e0a09', '2a180e', 'ffb80a', 'ffb80a', '3a4a6a', 'f2f0ea', '1b1b20', 'c01a22', 'logo'),
    'mia': ('ecbca2', 'd8a850', '5a8ab0', '17171b', '17171b', '8a9ab0', 'ffffff', '17171b', 'ff2a9a', 'logo'), 'nova': ('dba88c', 'e0308a', '3a7a6a', '14141c', '14141c', '202028', '18f0ff', '20202a', '18f0ff', 'neon'), 'ida': ('d6a080', 'a83a18', '4a7a4a', '3a5a3a', '3a5a3a', '6a5038', 'eeeae2', '6a4426', 'ffcf3a', 'batik')}}
DRUCK = {'jonas': ('TEA', 'MENDIG', 'TEST EVENT AREA'), 'emre': ('AFFEN', 'KÄFIG', '2026'), 'malik': ('RHEIN', 'AUDIO', 'KÖLN'), 'security': ('EVT', 'MEDIA', 'CREW'), 'lena': ('JUBI', 'LÄUM', 'AFFENKÄFIG 2027'), 'aylin': ('AFFEN', 'KÄFIG', '2025'), 'zoe': ('AFFEN', 'KÄFIG', '2024'), 'mia': ('RHEIN', 'AUDIO', 'LABEL')}
def schrift(p, L, b=.30):
    from PIL import Image, ImageDraw, ImageFont
    from fontTools.ttLib import TTFont; import io as _i
    t = TTFont(__file__.rsplit('/', 3)[0] + '/godot/schrift/bowlby.woff2'); t.flavor = None; B = _i.BytesIO(); t.save(B); W, Hh = 1200, 700; im = Image.new('L', (W, Hh)); d = ImageDraw.Draw(im)
    for hoch, y, tx in ((190, 150, DRUCK[L][0]), (190, 370, DRUCK[L][1]), (100, 580, DRUCK[L][2])):
        g = 40
        while True:
            B.seek(0); f = ImageFont.truetype(B, g + 8); k = d.textbbox((0, 0), tx, font=f)
            if k[2] - k[0] > 1080 or k[3] - k[1] > hoch: break
            g += 8
        B.seek(0); d.text((W / 2, y), tx, 255, ImageFont.truetype(B, g), 'mm')
    a = np.asarray(im, F) / 255; vorn = p[:, 2] > 0; k = np.where(vorn, .78, 1.); mi = np.where(vorn, 1.515 if FR else 1.54, 1.50); x = np.clip((np.where(vorn, 1, -1) * p[:, 0] / (b * k) + .5) * W, 0, W - 1).astype(int); y = np.clip((mi + b * k * .29 - p[:, 1]) / (b * k * .583) * Hh, 0, Hh - 1).astype(int); r = a[y, x]; return r * (np.abs(p[:, 0]) < b * k / 2) * (np.abs(p[:, 1] - mi) < b * k * .29)
def farben(L, p, M, nz):
    m = M.argmin(-1); hs = LOOKS[G][L]; ha, hr, au_, sh, bu, ho, so, sc, bd = map(C, hs[:9]); mu = hs[9]; s = spg(p); y = p[:, 1]; c = np.zeros((len(p), 3), F); r = np.full(len(p), .85, F); n = fbm(p * 7)[:, None]; fad = (.93 + .14 * fbm(p * 90))[:, None]
    def setz(i, f, ro): k = m == i; c[k] = (f * np.ones((len(p), 1)))[k]; r[k] = (ro * np.ones(len(p)))[k]
    g = lambda x, yy, z, w: np.exp(-(ln((s - V(x, KY + yy, z))) / w) ** 2)[:, None]
    h = ha * (.90 + .20 * n); rot_ = np.clip(g(.058, -.035, .10, .030) * .55 + g(0, -.045, .145, .022) * .6 + g(.125, -.01, -.02, .035) * .6, 0, 1); h = mix(h, h * V(1.10, .80, .76), rot_)
    mw = .030; mo = np.exp(-(((y - (KY - .090)) / .0125) ** 2)) * stp(mw + .004, mw - .008, s[:, 0]) * (p[:, 2] > .07); h = mix(h, ha * (V(.86, .42, .42) if FR else V(.88, .62, .58)), (mo * (.85 if FR else .6))[:, None]); sp = np.exp(-((y - (KY - .0905) - .10 * s[:, 0] * (1 if FR else .5)) / .0028) ** 2) * stp(.034, .026, s[:, 0]) * (p[:, 2] > .08); h = h * (1 - .7 * sp)[:, None]
    ll = np.abs(ln(s - V(.047, KY + .003, .090)) - .034) < .004; rand_ = np.exp(-((y - (KY + .0175)) / .0036) ** 2) * (np.abs(s[:, 0] - .046) < .032) * (p[:, 2] > .08); h = h * (1 - (.85 if FR else .55) * rand_)[:, None]; h = h * (1 - .10 * g(.046, .026, .11, .02)) * (1 - .10 * g(.046, -.02, .11, .02))
    if not FR and L != 'finn': st = stp(KY - .045, KY - .075, y + .25 * np.clip(s[:, 0] - .05, 0, 1) * 0 - .5 * np.clip(s[:, 0] - .055, 0, 1)) * stp(KY - .20, KY - .16, y) * (p[:, 2] > -.02) * (1 - np.exp(-((y - KY + .09) / .014) ** 2) * stp(.036, .024, s[:, 0])); h = mix(h, hr * .8 + ha * .12, (st * (.35 + .5 * fbm(p * 130, 2)) * (1. if L in ('emre', 'malik') else .45))[:, None])
    naeg = np.exp(-(((s - V(*HG)) @ u - .205) / .008) ** 2) * (((s - V(*HG)) @ q_) > -.02); h = mix(h, (bd if FR else ha * 1.15) * np.ones((len(p), 1)), (naeg * .7)[:, None] * (m == 0)[:, None]); setz(0, h, .52)
    str_ = fbm((p * V(1, .3, 1)) * 70 + rau(p * 9)[:, None] * 2, 3)[:, None]; setz(1, hr * (.50 + 1.0 * str_), .55); setz(3, hr * .75, .8)
    d = ln((s - V(.0465, KY + .003, 0))[:, :2]); a = np.where((d < .0155)[:, None], au_ * (1.5 - d[:, None] / .0155 * .8), V(.95, .93, .90)); a = np.where((d < .0072)[:, None], V(.01, .01, .01), a); a = np.where((ln(p[:, :2] - np.stack([np.sign(p[:, 0]) * .0465 - .006, 0 * y + KY + .009], -1)) < .0038)[:, None], V(1, 1, 1), a); a = a * (1 - .3 * stp(KY + .008, KY + .02, y))[:, None]; setz(2, a, .06)
    f = sh * np.ones((len(p), 1)); hell = sh.mean() > .45
    if mu == 'streifen': f = np.where((np.sin(y * 95) > .35)[:, None], V(.93, .91, .87), f)
    if mu == 'batik': w = np.arctan2(p[:, 0], y - 1.48) * 3 + ln((p - V(0, 1.48, 0))[:, :2]) * 38 + 3 * rau(p * 8); f = mix(sh * 1., bd * .9, (.5 + .5 * np.sin(w))[:, None] ** 1.5); f = mix(f, C('ff8a1a') * np.ones((len(p), 1)), (.5 + .5 * np.sin(w * .5 + 1))[:, None] ** 4)
    if mu == 'neon': l1 = np.abs((y * 11 + s[:, 0] * 4) % 1 - .5) < .05; f = np.where(l1[:, None], C('18f0ff'), np.where((np.abs(s[:, 0] - .10) < .005)[:, None], C('ff2a9a'), f))
    if mu == 'weste': k = (np.abs(y - 1.30) < .022) | (np.abs(y - 1.42) < .012) | (np.abs(s[:, 0] - .13) < .014) & (y > 1.3); f = np.where(k[:, None], C('ffe000'), f)
    if mu in ('logo', 'weste'): f = mix(f, C('17171b') if hell else C('f4ecdc') if L != 'jonas' else C('ffb80a'), schrift(p, L)[:, None])
    setz(4, f * fad * (.82 + .36 * n), .86); na = (np.abs(s[:, 0] - .150 - .02 * (1.1 - y)) < .0045)[:, None]; ab = (stp(.10, .03, np.abs(y - .62) * .6) * .5 + stp(.12, .04, np.abs(y - .92) * .7) * .5)[:, None] * (p[:, 2] > 0)[:, None]; jeans = ho * (.72 + .5 * n) * (.9 + .2 * fbm(p * V(150, 40, 150), 2))[:, None] * (1 + .45 * ab); jeans = np.where(na, C('c08a3a') * .8 if ho[2] > ho[0] * 1.2 else ho * .6, jeans); setz(5, jeans, .9)
    setz(6, so * (.8 + .25 * n), .6); lz = (np.abs(((p[:, 2] - .02) * 52 + 50) % 1 - .5) < .22) & (s[:, 0] > .105) & (s[:, 0] < .155) & (y > .08) & (p[:, 2] > .02); sw = np.abs(p[:, 2] * .6 + (y - .075)) < .010; setz(7, np.where(lz[:, None], C('f4f0e8') if sc.mean() < .8 else C('b0b0b0'), np.where((sw & (np.abs(s[:, 0] - .13) > .035))[:, None], bd, sc)) * (.85 + .25 * n), .5)
    sn = (s[:, 0] < .022) & (p[:, 2] > 0); setz(8, np.where(sn[:, None], C('d8c08a'), C('2a1a12')), np.where(sn, .18, .6)); setz(9, bd * fad, .7); return np.clip(c, 0, 1), r, m
def main(ziel, px=1024):
    v, t = netz(grob, (-1.02, -.01, -.36), (1.02, 2.24, .30), .0058); print('fein', len(v), len(t), flush=True); hd = np.abs(v[:, 0]) > ELL[0] + .17
    k = np.where((v[:, 1] > 1.80) & (v[:, 2] > .02), 1., np.where(hd, .72, np.where(v[:, 1] > 1.8, .5, .3))); LOD = blender(v, t, (15000, 3400, 640, 230), k * .85); aus = {}; kopf_ = dict(netze=[], looks={}, gelenke=dict(hips=[0, 1.10, 0], chest=[0, 1.32, 0], head=[0, 1.80, -.01], arm=list(map(float, SCH)), fore=list(map(float, ELL)), hand=list(map(float, HG)), leg=list(HUE), shin=list(KNI)))
    for j, (v, t) in enumerate(LOD):
        n = normalen(v, t, grob); W = (px, px // 2, px // 8, px // 16)[j]; v, t, n, uv, _ = entfalte(v, t, n, W, (5, 3, 2, 2)[j]); B = backe(grob, fein, v, t, n, uv, W, .12); M = felder(B['p']); i, w = gewichte(v); print('netz', j, len(v), len(t), 'px', B['da'].mean(), flush=True); a = f'n{j}'; kopf_['netze'].append(dict(punkte=len(v), dreiecke=len(t), px=W))
        for q, x in dict(v=v, n=n, uv=uv, t=t.astype(np.int32), k=i, w=w.astype(F)).items(): aus[a + q] = x
        L0 = next(iter(LOOKS[G])); _, r, _ = farben(L0, B['p'], M, B['g']); aus[a + 'rel'] = webp(bild(np.concatenate([B['tn'][:, :2] * .5 + .5, B['ao'][:, None], r[:, None]], -1), B['da']), 86)
        for L in LOOKS[G]: c, r, m = farben(L, B['p'], M, B['g']); aus[a + L] = webp(bild(c, B['da']), 84 if j == 0 else 78)
    schreibe(ziel, kopf_, aus); import os; print(ziel, os.path.getsize(ziel) / 1e6)
if __name__ == '__main__': main(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1024)
