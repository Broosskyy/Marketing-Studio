"""Places the figure and the grey person in the picture (used by make.place). Figures with kw['fixed'] keep the values of their script."""
import numpy as np
def solve(a, frame, target, az, el=4., man_h=1.8, asp=.8):
    """a: mask of the figure alone. Returns frame, target and the place of the grey person (right in the picture, behind, turn)."""
    H, W = a.shape; s = frame/H; r = np.array([-np.cos(np.radians(az)), np.sin(np.radians(az))]); ys, xs = np.nonzero(a > .5); n = max(3, len(xs)//400)
    col = np.bincount(xs, minlength=W); row = np.bincount(ys, minlength=H); X = np.flatnonzero(col >= 2); Y = np.flatnonzero(row >= 2); x0, x1 = (X[0]-W/2)*s, (X[-1]+1-W/2)*s; top, bot = (H/2-Y[0])*s, (H/2-Y[-1]-1)*s   # metres around the target
    zc = target[2]; w = .30; best = None; low = (H/2-np.flatnonzero(row >= 2)[-1])*s
    band = a[max(0, int(H/2-(man_h-zc)/s)):max(1, int(H/2-(.55-zc)/s))]      # where the person would stand, without the shins
    hd = a[max(0, int(H/2-(man_h-zc)/s)):max(1, int(H/2-(1.40-zc)/s))]; hf = lambda q, i0, i1: q[:, max(i0, 0):max(min(i1, W), 0)].mean() if q[:, max(i0, 0):max(min(i1, W), 0)].size else 0.
    for side in (-1, 1):
        for d in np.arange(.30, 3.2, .05):
            m = side*d; i0, i1 = int((m-w)/s+W/2), int((m+w)/s+W/2); b = band[:, max(i0, 0):max(min(i1, W), 0)]; cover = b.mean() if b.size else 0.; lo, hi = min(x0, m-w), max(x1, m+w); cost = (hi-lo)+1.6*cover+.08*(side > 0)
            if cover < .42 and hf(hd, int((m-.16)/s+W/2), int((m+.16)/s+W/2)) < .12 and (best is None or cost < best[0]): best = (cost, m, lo, hi)
    _, m, lo, hi = best; t1 = max(top, man_h-zc); b1 = min(bot, -zc); need = max((t1-b1)/.86, (hi-lo)/asp/.93); cx = (lo+hi)/2; T = np.array(target, float); T[:2] += r*cx; T[2] = zc+(t1+b1)/2+need*.012; return round(float(need), 3), [round(float(q), 3) for q in T], [round(float(m-cx), 3), .85, 10.]
