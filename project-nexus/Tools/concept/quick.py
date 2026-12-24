"""Clay preview on the processor (no graphics card, no queue): checks pose, proportions, overlaps and outline of a figure in seconds."""
import numpy as np
from studio import camera
def dist(parts, x, need=True):
    d = np.full(len(x), 9., np.float32); m = np.zeros(len(x), np.int16)
    for i, (n, mat, f) in enumerate(parts):
        c, h = (n.lo+n.hi)/2, (n.hi-n.lo)/2+.002; q = np.abs(x-c)-h; b = np.sqrt((np.maximum(q, 0)**2).sum(1)); far = (b < d) & (b > .03); d[far] = b[far]; j = np.nonzero(b <= np.minimum(d, .03))[0]
        if len(j): e = n.ev(x[j]).astype(np.float32); k = e < d[j]; d[j[k]] = e[k]; m[j[k]] = i
    return d, m
def quick(fig, W=280, H=350, az=22, el=4, frame=None, target=None, steps=70, tint=True, mask=False):
    parts = fig.parts; lo, hi = fig.box(); hh = fig.height; frame = frame or fig.kw.get('frame') or hh*1.22; target = np.array(target if target is not None else fig.kw.get('target') or ((lo[0]+hi[0])/2*.6, (lo[1]+hi[1])/2*.6, hh*.5)); eye, r, u, f, tx, ty, D = camera(target, az, el, frame, W/H)
    X, Y = np.meshgrid((np.arange(W)+.5)/W*2-1, 1-(np.arange(H)+.5)/H*2); rd = f+X[..., None]*r*tx+Y[..., None]*u*ty; rd = (rd/np.linalg.norm(rd, axis=-1, keepdims=True)).reshape(-1, 3); inv = 1/rd; a, b = (lo-eye)*inv, (hi-eye)*inv; t0 = np.minimum(a, b).max(1); t1 = np.maximum(a, b).min(1); tg = np.where(rd[:, 2] < 0, -eye[2]/rd[:, 2], 1e9); t1 = np.minimum(t1, tg); act = np.nonzero(t1 > t0)[0]; t = t0.copy(); hit = np.full(len(rd), -1); eps = frame/H*.35
    for _ in range(steps):
        if not len(act): break
        d, m = dist(parts, eye+rd[act]*t[act, None]); k = d < eps; hit[act[k]] = m[k]; t[act] += np.maximum(d*.9, eps*.5); act = act[~k & (t[act] < t1[act])]
    h = np.nonzero(hit >= 0)[0]
    if mask: return (hit >= 0).reshape(H, W)
    img = np.full((len(rd), 3), .82); g = (tg < 1e8) & (hit < 0); img[g] = .74
    if len(h):
        x = eye+rd[h]*(t[h]-eps)[:, None]; e = eps*.9; n = np.stack([dist(parts, x+np.eye(3)[c]*e)[0]-dist(parts, x-np.eye(3)[c]*e)[0] for c in range(3)], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        L = -r*.55+u*.62-f*.55; L /= np.linalg.norm(L); R2 = r*.8+u*.2+f*.6; ao = np.clip(dist(parts, x+n*.02)[0]/.02, 0, 1); c = .22+.62*np.clip(n@L, 0, 1)+.25*np.clip(n@R2, 0, 1)+.10*np.clip(n[:, 2], 0, 1); rng = np.random.default_rng(4); mats = []; ids = []
        for q in parts:
            if not any(q[1] is y for y in mats): mats.append(q[1])
            ids.append([i for i, y in enumerate(mats) if y is q[1]][0])
        pal = .62+.38*rng.random((len(mats)+1, 3)); img[h] = (c*(.35+.65*ao))[:, None]*(pal[np.array(ids)[hit[h]]] if tint else .8)*1.15
    return np.clip(img, 0, 1).reshape(H, W, 3)**.9
