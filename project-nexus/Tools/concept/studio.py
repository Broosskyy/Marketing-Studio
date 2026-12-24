"""Studio: camera, lights, picture finishing. One light setting for all figures so that they can be compared."""
import os, struct
import numpy as np
from PIL import Image
import sd
HERE = os.path.dirname(os.path.abspath(__file__))
TRACE = open(os.path.join(HERE, 'trace.wgsl'), encoding='utf8').read()

def program(src, const, depth=4, itmax=700, clamp=14.0):
    t = TRACE
    for k, v in src.items(): t = t.replace('//@@'+k+'\n', (v or '')+'\n')
    head = f"const GLASS={const['GLASS']}; const HUMAN={const['HUMAN']}; const STEP={const['STEP']}; const DEPTH={depth}; const ITMAX={itmax}; const CLAMP={sd.F(clamp)};\n"; return head+t

def camera(target, az, el, frame, aspect, fov=13.0):
    """frame: metres seen vertically at the target. az 0 looks at the front (+Y side), positive turns towards the figure's right (+X)."""
    a, e = np.radians([az, el]); d = np.array([np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), np.sin(e)]); tan = np.tan(np.radians(fov/2)); dist = frame/2/tan; eye = np.array(target, float)+d*dist
    f = -d; r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); return eye, r, u, f, tan*aspect, tan, dist

def lights(target, az, S, key=1.0, rim=1.0, fill=1.0, warm=1.0):
    a = np.radians(az); to = np.array([np.sin(a), np.cos(a), 0]); r = np.array([-np.cos(a), np.sin(a), 0]); up = np.array([0, 0, 1.]); T = np.array(target, float); out = []
    # position (camera right, towards camera, up), half width, half height, colour, strength, share of samples
    for (x, y, z), w, h, c, k, p in (((-2.1, 2.5, 2.5), .85, 1.05, (1, .945, .87), 25*key, .60), ((2.4, -1.9, 1.7), .35, 1.5, (.86, .93, 1.), 23*rim, .25), ((2.9, 2.1, .7), 1.1, 1.2, (.90, .95, 1.), 2.6*fill, .15)):
        P = T+(r*x+to*y+up*z)*S; n = T-P; n /= np.linalg.norm(n); u = np.cross(up, n); u /= np.linalg.norm(u); v = np.cross(n, u); out += [(*P, p), (*(u*w*S), 0), (*(v*h*S), 0), (*c, k)]
    return out

def pack(cam, L, W, H, per, lo, hi, dark=0.0, S=1.0, center=(0, 0), pix=None):
    eye, r, u, f, tx, ty, dist = cam; g = 1-dark; bg0 = np.array([.52, .525, .535])*(g*.93+.05); bg1 = np.array([.66, .655, .65])*(g*.93+.05); fl = np.array([.47, .458, .445])*(g*.9+.06)
    b = struct.pack('<16f', *eye, 0, *r, tx, *u, ty, *f, 0)+struct.pack('<4I', W, H, 0, per)+struct.pack('<4I', 0, 0, 0, 0)
    rows = [(*lo, 0), (*hi, 0), (*bg0, 0), (*bg1, 0), (*fl, 2.1*S), (center[0], center[1], 2*ty/H*.55, .006*max(S, .25)**.7), (*(np.array([.165, .163, .162])*(g*.75+.25)), 0), (*(np.array([.43, .44, .46])*(g*.75+.25)), 0)]+list(L); return b+b''.join(struct.pack('<4f', *map(float, q)) for q in rows)

def blur(a, s):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(gaussian_filter1d(a, s, axis=0, mode='nearest'), s, axis=1, mode='nearest')

def denoise(R, passes=3, k=.55):
    """Edge-stopping a-trous filter on light divided by surface colour, guided by normals, colour and depth."""
    from scipy.ndimage import median_filter
    R = dict(R); c = R['rgb'].astype(np.float32); l = c.mean(-1); md = median_filter(l, 3); hot = l > md*1.45+.05; c = c.copy(); m3 = np.stack([median_filter(c[..., i], 3) for i in range(3)], -1); c[hot] = m3[hot]; R['rgb'] = c  # single bright pixels
    alb = np.maximum(R['alb'], .02).astype(np.float32); x = np.log1p(np.maximum(R['rgb'], 0)/alb).astype(np.float32); n = R['n'].astype(np.float32); a = R['alb'].astype(np.float32); z = R['z'].astype(np.float32)[..., None]; w1 = (.0625, .25, .375, .25, .0625)
    lum = x.mean(-1, keepdims=True); m = blur(lum, 1.5); var = np.maximum(blur((lum-m)**2, 2.0), 1e-6)
    for q in range(passes):
        st = 2**q; S = np.zeros_like(x); W = np.zeros_like(lum)
        for i in range(-2, 3):
            for j in range(-2, 3):
                r = lambda t: np.roll(np.roll(t, i*st, 0), j*st, 1)
                y = r(x); w = w1[i+2]*w1[j+2]*np.exp(-((n-r(n))**2).sum(-1, keepdims=True)*18-((a-r(a))**2).sum(-1, keepdims=True)*160-np.abs(z-r(z))*22/st-((y.mean(-1, keepdims=True)-x.mean(-1, keepdims=True))**2)/(var*(k*9)/(q+1)+1e-5)); S += y*w; W += w
        x = S/np.maximum(W, 1e-9)
    return np.expm1(x)*alb

def tone(x, exposure=1.0, sat=1.0):
    """Soft shoulder, slight contrast, sRGB."""
    x = np.maximum(x*exposure, 0); l = (x*(.2126, .7152, .0722)).sum(-1, keepdims=True); w = 3.6; c = x*(1+x/w**2)/(1+x)*1.62; lc = l*(1+l/w**2)/(1+l)*1.62; d = x/np.maximum(l, 1e-6)*lc; y = np.clip(.55*c+.45*d, 0, None); g = (y*(.2126, .7152, .0722)).sum(-1, keepdims=True); y = np.clip(g+(y-g)*sat, 0, 1); s = np.where(y < .0031308, y*12.92, 1.055*y**(1/2.4)-.055); return np.clip(s+.10*(s-.5)*(1-(2*s-1)**2), 0, 1)

def finish(R, exposure=1.0, bloom=.05, dn=True):
    x = denoise(R) if dn else R['rgb'].copy(); H = x.shape[0]; b = blur(np.minimum(np.maximum(R['rgb']-.95, 0), 12), H/260)*.6+blur(np.minimum(np.maximum(R['rgb']-.95, 0), 12), H/70)*.4; return tone(x+b*bloom*6, exposure)

def shot(fig, name=None, W=900, H=1200, az=22, el=4, frame=None, target=None, spp=96, human=None, dark=None, key=1.0, rim=1.0, fill=1.0, depth=None, S=None):
    """One picture as a job for card.submit()."""
    lo, hi = fig.box(skip=human); hh = fig.height; frame = frame or fig.kw.get('frame') or hh*1.22; target = np.array(target if target is not None else fig.kw.get('target') or ((lo[0]+hi[0])/2*.6, (lo[1]+hi[1])/2*.6, hh*.5)); S = S or max(hh, .6)/1.8
    if fig.__dict__.get('_prog') is None or fig.__dict__.get('_nparts') != len(fig.parts): fig._prog = sd.write(fig, human); fig._nparts = len(fig.parts)
    src, const, c, (blo, bhi) = fig._prog; clear = const['GLASS'] == 'true' or fig.sigm > 0
    code = program(src, const, depth or (5 if clear else 4), itmax=1100 if clear else 800); cam = camera(target, az, el, frame, W/H)
    return dict(name=name or fig.name, kw={**{k: v for k, v in fig.kw.items() if k in ('exposure', 'bloom')}, 'frame': float(frame), 'target': [float(x) for x in target], 'az': float(az)}, code=code, unif=pack(cam, lights((0, 0, hh*.52), az, S, key, rim, fill), W, H, 1, blo, bhi, fig.dark if dark is None else dark, S), data=c.data, tex=c.tex, W=W, H=H, spp=spp)

def develop(job, R, exposure=1.0, dn=True, bloom=None): kw = job['kw']; return finish(R, exposure*kw.get('exposure', 1.0), kw.get('bloom', .05) if bloom is None else bloom, dn)

def save(img, path, q=90): os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True); im = Image.fromarray((np.clip(img, 0, 1)*255+.5).astype(np.uint8)); im.save(path, quality=q, subsampling=0) if path.endswith('.jpg') else im.save(path); return im
