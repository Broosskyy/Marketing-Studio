"""Creatures for Project Nexus. Run: creatures.py [names...] [--nop]. Metres, face +Y, origin on the ground."""
import nx, sys, math, random
import numpy as np
from voxkit import *
from kit import Build, sheet, Matrix, Vector

# ================================================================ MAWGRID
C = .35
def mawgrid(air=False):
    """The labyrinth eater. Broad black terraces carry the raised maze; lime is reserved for the weak points."""
    b = Build('mawgrid_air' if air else 'mawgrid', 'creatures', 1); b.node('body'); H = 1.6 if air else 0; ZM = 4.55
    zone = lambda p: MA if p[1] > .4+1.2*math.sin(p[2]*.9) else CY
    hot = (lambda p: CO if (int(p[1]*1.3)+int(p[2])) % 5 == 0 else zone(p)) if air else zone
    # ---- trunk: humped shoulders, waist, haunches in 1.05 m terraces; flat belly
    hull = lambda q: np.maximum(union(ell(q, (0, 1.2, 5.9), (4.3, 4.9, 4.0), 3.6), ell(q, (0, -4.2, 5.4), (3.6, 4.2, 3.0), 3.6)), 2.7-q.Z)
    v = Vox(C, (-6, -10, 1.3), (6, 7, 11.5)); F = hull(Q(v, 4)); S0 = F < 0; v.fill(S0, BK); b.add('body', hide(v, v.Z > 2.9, 11, 4, BK, hot, .06, .8, .3))
    # dark spine ridge between the pylons, hip sockets
    b.add('body', v.out(.07))
    s = Vox(C, (-3, -7, 1.2), (3, 5, 3.4)); [s.box((-4, y, 6), (4, y+1, 8), OR) or s.box((-5, y-1, 6), (5, y, 8), VI) for y in range(-18, 12, 4)]; b.add('body', s.out(.1))
    # ---- neck: stepped collar round the throat, horns
    b.node('neck', (0, 4.2, 5.2)); neckf = lambda q: np.maximum(ell(q, (0, 5.2, 5.0), (3.7, 3.4, 3.6), 3.6), q.Y-6.9); v = Vox(C, (-7, 2.0, .8), (7, 9.5, 9.5)); X, Y, Z = v.X, v.Y, v.Z; N = neckf(Q(v, 4)); N0 = N < 0; v.fill(N0, BK)
    b.add('neck', hide(v, (Z > 2.2) & (Y < 6.6) & (Y > 3), 23, 4, BK, MA, .06, .8, .3)); rad = np.maximum(np.maximum(np.abs(X), np.abs(Z-ZM)), (np.abs(X)+np.abs(Z-ZM))/1.5)
    v.fill((Y > 6.6) & (Y < 7.35) & (rad < 3.5) & (rad > 2.1), BK); v.fill((Y > 7.0) & (Y < 7.7) & (rad < 3.1) & (rad > 2.1), VI); v.carve((Y > 5.9) & (rad < 2.1)); v.fill((Y > 5.5) & (Y < 5.95) & (rad < 2.1), OR)
    cx, cz = np.floor(X/C).astype(int), np.floor((Z-ZM)/C+.5).astype(int); v.fill((Y > 7.3) & (Y < 7.7) & (rad > 2.75) & ((cx+100) % 3 == 1) & ((cz+100) % 3 != 1), MA, 'old'); v.fill((Y > 5.9) & (Y < 6.7) & (rad < 2.5) & ((cx+cz+100) % 3 == 0), OR, 'old')
    [v.box((q*10-(2 if q < 0 else 0), 15, 4+k*5), (q*10+(2 if q > 0 else 0), 19, 7+k*5), VI, 'new') for q in (1, -1) for k in range(3)]; b.add('neck', v.out(.07))
    for sx in (1, -1):
        v = Vox(C, (-8, .5, 5), (8, 13.5, 14)); P = [(sx*2.6, 6.0, 7.0), (sx*4.2, 4.6, 9.3), (sx*5.6, 5.6, 11.0), (sx*6.0, 8.0, 11.2), (sx*5.5, 10.2, 10.1), (sx*4.7, 11.9, 9.9)]
        if sx < 0: P = P[:4]+[(sx*5.9, 9.0, 10.9)]     # broken left horn: asymmetry
        D = path(v, P, [1.2, 1.0, .82, .62, .42, .2] if sx > 0 else [1.2, 1.0, .85, .72, .6], 4, 34); v.fill(D < 0, BK); u = np.floor((v.Y+v.Z*.9)/C) % 7
        v.fill((D < .1) & (u == 3) & (v.Z > 7.6), CY if sx > 0 else MA)
        if sx > 0: v.fill((D < .1) & (v.Y > 10.9), WH)
        else: v.fill((D < .1) & (v.Y > 8.35), OR); v.fill((D < -.35) & (v.Y > 8.35), YE)
        b.add('neck', v.out(.08))
    # ---- lure: caged lantern on a crooked stalk
    b.node('lure', (-1.6, 5.4, 7.6), 'neck'); c = .25; v = Vox(c, (-5, 4, 6.5), (1, 13, 13.5)); D = path(v, [(-1.6, 5.2, 7.4), (-2.2, 5.0, 10.2), (-2.3, 7.2, 12.3), (-2.3, 9.8, 12.4), (-2.3, 11.2, 11.6)], [.5, .32, .24, .2, .18], 5); v.fill(D < 0, VI); v.fill((D < 0) & (np.floor(v.Y/c) % 4 == 0), CY)
    o = np.array([-9, 45, 41]); B = lambda lo, hi, m: v.box(o+lo, o+hi, m); B((-2, -2, 3), (2, 2, 5), BK); B((-1, -1, 5), (1, 1, 6), VI); B((-1, -1, -2), (1, 1, 3), CY); B((-1, -1, 0), (1, 1, 1), WH); B((-2, -2, -4), (2, 2, -3), BK); B((-1, -1, -6), (1, 1, -4), VI); [B((i, j, -3), (i+1, j+1, 3), BK) for i in (-2, 1) for j in (-2, 1)]
    b.add('lure', v.out(.1)); b.sock('beam', tuple(o*c), 'lure')
    # ---- four petal jaws; closed at rest they form a square ram beak
    for n, ax in (('jaw_top', (0, 1)), ('jaw_bottom', (0, -1)), ('jaw_r', (1, 0)), ('jaw_l', (-1, 0))):
        v = Vox(C, (-4.2, 6.6, .3), (4.2, 14.2, 9.2)); x, y, z = v.X, v.Y, v.Z-ZM; f = x*ax[0]+z*ax[1]; g = x*ax[1]+z*ax[0]; top, bot = n == 'jaw_top', n == 'jaw_bottom'; end = 12.95+(.7 if top else -.7 if bot else 0)
        yb = np.floor((y-7.35)/C/3); u = np.clip((yb+.5)*3*C/5.6, 0, 1.1); R = np.round((2.95+(.35 if top else 0)-1.6*u**1.6)/C)*C; ag = np.abs(g); core = (y > 7.35) & (y < end)
        out_ = (f < R) & (ag < f+.02) & (ag < R-.02) & core; th = np.where(y > end-1.1, 9, .72); seg = out_ & (f > R-th) & (f > .1); v.fill(seg, BK)
        ln = hide(v, (y > 7.7) & (y < end-1.0) & (ag > .4) & (f > R-.2), 31+len(n)+ax[0], 3, BK, lambda p: MA if p[1] < 11 else CY, .1, .75, .28, 1, 0, [(0, ax[0])] if ax[0] else [(2, ax[1])])
        b.node(n, (ax[0]*2.6, 7.3, ZM+ax[1]*2.6), 'neck'); b.add(n, ln) if ln else None
        k = np.floor((y-7.35)/C).astype(int); ridge = (ag < .36) & (f > R-.1) & (f < R+(1.1 if top else .72)-.35*(k % 3)) & (y > 7.4) & (y < end-.3); v.fill(ridge, VI)
        inn = (f < R-th+.36) & seg & (y < end-1.1); v.fill(inn, VI, 'old'); v.fill(inn & (y < 9.1), OR, 'old'); v.fill(inn & (y > 9.1) & (k % 3 != 0), BK, 'old'); v.fill(inn & (y > 9.1) & (k % 3 == 0) & (ag < f-.6), MA, 'old')
        # interlocking teeth along both seams, hooked fang at the tip
        ph = 0 if ax[0] else 2; gg = f-ag; tooth = (y > 8.0) & (y < end-.8) & (k % 3 == ph//2) & (gg < .02) & (gg > -.75) & (np.maximum(f, ag) < R+.02) & (np.maximum(f, ag) > R-.75) & (np.maximum(f, ag) < R-.3) & (f > 0); v.fill(tooth, WH, 'new')
        tip = (y > end-.72) & (y < end+.7) & (f > -.05) & (f < R+.35) & (ag < .72-.35*(y > end-.2)) & (f > (y-end)*.8); v.fill(tip, WH); v.fill((y > end-1.1) & (y < end-.7) & (f > 0) & (f < R+.35) & (ag < 1.05), VI); v.carve(v.Z < .3); b.add(n, v.out(.07))
        hg = Vox(.25, (-4.4, 6, 0), (4.4, 8.6, 9.4)); hx, hyy, hz_ = hg.X, hg.Y, hg.Z-ZM; hf, hh = hx*ax[0]+hz_*ax[1], hx*ax[1]+hz_*ax[0]; D = np.sqrt((hf-2.95)**2+(hyy-7.3)**2); hg.fill((D < .72) & (np.abs(hh) < 1.25), VI); hg.fill((D < .72) & (np.abs(np.abs(hh)-.75) < .25), BK); hg.fill((D < .4) & (np.abs(hh) < 1.5), CY); b.add(n, hg.out(.1))
    # ---- core: nested star
    b.node('core', (0, 7.0, ZM), 'neck'); v = Vox(.25, (-2, 5.4, 2.6), (2, 9, 6.6)); x, y, z = np.abs(v.X), np.abs(v.Y-7.0), np.abs(v.Z-ZM); m1 = x+y+z; mx = np.maximum.reduce([x, y, z])
    v.fill(m1 < 1.75, YE); v.fill((x+z < 2.2) & (y < .13) & (np.minimum(x, z) < .3), OR); v.fill((m1 < 1.75) & (mx < .85), CO); b.add('core', nx.mask(v.out(0), 1)); b.sock('maw', (0, 9.4, ZM), 'neck')
    # ---- six mismatched eyes
    for i, (p, w, h, m) in enumerate((((4.0, 5.6, 6.6), 4, 3, CY), ((4.25, 4.0, 5.2), 2, 2, MA), ((-3.75, 6.1, 7.1), 3, 2, MA), ((-4.0, 5.2, 5.4), 5, 4, CY), ((-3.0, 5.4, 8.4), 2, 1, LI), ((4.0, 6.1, 4.6), 2, 1, LI))):
        n = f'eye_{i+1}'; c = .25; b.node(n, p, 'neck'); s = 1 if p[0] > 0 else -1; o = [round(p[0]/c), round(p[1]/c), round(p[2]/c)]; v = Vox(c, (-6, 2, 2), (6, 9, 10)); B = lambda d0, d1, a0, a1, z0, z1, mm: v.box((o[0]+s*d0, o[1]+a0, o[2]+z0), (o[0]+s*d1, o[1]+a1, o[2]+z1), mm)
        B(-6, 1, -w-1, w+1, -h-1, h+1, BK); B(-3, 2, -w, w, -h, h, VI); B(1, 2, -w+1, w-1, -h+1, h-1, WH) if w > 2 else B(1, 2, -w, w, -h, h, WH); B(1, 3, 0, max(1, w-2), -h+1 if h > 1 else -h, max(1, h-1), m); B(2, 3, 1, 2, 0, max(1, h-2), BK) if w > 2 else None; B(-3, 3, -w-1, w+1, h, h+1, BK); B(1, 3, -w-2, -w, h-1, h+1, BK); b.add(n, v.out(.1))
    # ---- maze generator pylons (weak points): leaning stepped obelisks, floating crystal with ring
    for i, (x0, y0, zb, n) in enumerate(((1.75, 2.1, 9.8, 10), (-1.75, -.35, 9.8, 7), (1.75, -3.5, 8.4, 9), (-1.4, -5.95, 8.4, 5))):
        c = .35; nm = f'back_node_{i+1}'; sg = 1 if x0 > 0 else -1; ix, iy, iz = round(x0/c), round(y0/c), round(zb/c); b.node(nm, (ix*c, iy*c, iz*c)); v = Vox(c, (-7, -10, 4), (7, 7, 16)); q = Vox(.175, (-7, -10, 4), (7, 7, 16)); m = LI
        off = lambda k: (sg*(k//4), -(k//5))
        for k in range(-4, n):
            dx, dy = off(max(k, 0)); w = 4 if k < 0 else 3 if k < 2 else 2; v.box((ix+dx-w, iy+dy-w, iz+k), (ix+dx+w, iy+dy+w, iz+k+1), VI if k == 1 or k == n-1 else BK)
            if k > 1 and k % 3 == 0 and k < n-1: v.box((ix+dx-3, iy+dy-3, iz+k), (ix+dx+3, iy+dy+3, iz+k+1), BK); [v.box((ix+dx+sx*3-(sx > 0), iy+dy+sy*3-(sy > 0), iz+k-1), (ix+dx+sx*3+(sx < 0), iy+dy+sy*3+(sy < 0), iz+k+2), VI) for sx in (1, -1) for sy in (1, -1)]
            if k > 1 and k % 3 == 2: v.box((ix+dx-2, iy+dy-2, iz+k), (ix+dx+2, iy+dy+2, iz+k+1), m)
        dx, dy = off(n-1); gx, gy, gz = (ix+dx)*2, (iy+dy)*2, (iz+n)*2+1
        for e, z0, z1, mm in ((1, 0, 1, m), (2, 1, 9, m), (1, 2, 8, WH), (1, 9, 11, m)): q.box((gx-e, gy-e, gz+z0), (gx+e, gy+e, gz+z1), mm)
        for r in (5,): q.box((gx-r, gy-r, gz+4), (gx+r, gy+r, gz+5), CY if i % 2 else MA); q.box((gx-r+1, gy-r+1, gz+4), (gx+r-1, gy+r-1, gz+5), None); q.box((gx-2, gy-2, gz+4), (gx+2, gy+2, gz+5), WH); [q.box((gx+sx*r-(sx > 0)*2, gy+sy*r-(sy > 0)*2, gz+3), (gx+sx*r+(sx < 0)*2, gy+sy*r+(sy < 0)*2, gz+6), BK) for sx in (1, -1) for sy in (1, -1)]
        b.add(nm, v.out(.09), nx.mask(q.out(0), 1))
    # ---- armour plates: violet slabs that wrap the terraces, black emblem, orange corner studs
    if not air:
        def plate(n, fn, lo, hi, cy, cz, hy, hz_, side, par, trim):
            v = Vox(C, lo, hi); s0 = fn(Q(v, 4)) < 0; d1 = grow(v, s0, 1); d3 = grow(v, d1, 2); d4 = grow(v, d3, 1); sel = v.X*side > .6; a, z = np.abs(v.Y-cy)/hy, np.abs(v.Z-cz)/hz_; w = np.maximum(np.maximum(a, z), (a+z)/1.5)
            v.fill(d3 & ~d1 & sel & (w < 1), VI); rim_ = d4 & ~d3 & sel & (w < 1) & (w > .80); v.fill(rim_, BK); v.fill(rim_ & (a > .35) & (z > .35), OR)
            kY, kZ = np.floor((v.Y-cy)/C+.5), np.floor((v.Z-cz)/C+.5); em = d4 & ~d3 & sel & (w < .62); v.fill(em & (((np.abs(kY)+np.abs(kZ)) % 4) == 0), trim); v.fill(em & (np.abs(kY) <= 1) & (np.abs(kZ) <= 1), BK); v.fill(em & (kY == 0) & (kZ == 0), WH)
            ox = np.nonzero(v.a); b.node(n, (float(v.X[ox].mean()), cy, cz), par); b.add(n, v.out(.12))
        for i, (cy, cz, hy, hh, side, tr) in enumerate(((3.0, 8.0, 1.3, 1.5, 1, MA), (3.0, 8.0, 1.3, 1.5, -1, MA), (-1.2, 5.4, 1.3, 1.5, 1, CY), (-1.2, 5.4, 1.3, 1.5, -1, CY), (-5.4, 6.6, 1.4, 1.4, 1, CY), (-5.4, 6.6, 1.4, 1.4, -1, CY))): plate(f'plate_{i+1}', hull, (-7, -11, 1), (7, 8, 12), cy, cz, hy, hh, side, 'body', tr)
        for i, side in ((7, 1), (8, -1)): plate(f'plate_{i}', neckf, (-6, 1, 0), (6, 9, 10), 5.2, 3.2, 1.3, 1.1, side, 'neck', MA)
    # ---- legs: splayed, stacked blocks, spurred knees, block claws
    J = {'fl': ((-3.6, 3.2, 4.2), (-6.4, 4.9, 5.3), (-8.3, 7.0, 0)), 'ml': ((-3.8, -1.2, 4.0), (-6.8, -1.7, 4.7), (-9.1, -2.2, 0)), 'rl': ((-3.1, -5.4, 4.2), (-5.7, -7.5, 5.0), (-7.4, -9.8, 0))}
    if air: J = {'fl': ((-3.2, 3.4, 4.9), (-5.6, 4.9, 3.3), (-4.8, 7.8, .6)), 'ml': ((-3.4, -.6, 4.6), (-5.6, -2.3, 3.0), (-4.6, -5.0, .4)), 'rl': ((-2.6, -4.6, 4.5), (-4.4, -6.8, 3.2), (-3.4, -9.6, 1.2))}
    for k, (hp, kn, ft) in J.items():
        for sd in (-1, 1):
            f = lambda p: (p[0]*-sd, p[1], p[2]); h_, k_, f_ = f(hp), f(kn), f(ft); n = f'leg_{k[0]}{"l" if sd < 0 else "r"}'; big = k == 'fl'; col = MA if big else CY
            lo = np.minimum(np.minimum(h_, k_), f_)-2.6; hi = np.maximum(np.maximum(h_, k_), f_)+2.6; lo[2] = 0 if not air else lo[2]
            b.node(n, h_); v = Vox(C, lo, hi); bl = limb(v, h_, k_, 3.2 if big else 2.8, 2.2, BK); ln = hide(v, v.Z > -99, 41+len(k)+(sd > 0), 3, BK, col, .3, raised=0, dirs=[(2, 1), (1, 1), (1, -1)]); b.add(n, ln) if ln else None
            p, h, u = bl[1]; v.box(p-h-(1, 0, 0), p+h+(1, 0, 0), VI, 'new'); v.box(p-h-(0, 1, 1), p+h+(0, 1, 0), VI, 'new'); b.add(n, v.out(.07))
            s = 'shin_'+n[4:]; b.node(s, k_, n); v = Vox(C, lo, hi); d = np.subtract(f_, k_); an = np.add(k_, d*.86); bl = limb(v, k_, an, 2.9 if big else 2.4, 1.6, BK); K = np.round(np.array(k_)/C).astype(int); e = 3; B = lambda a, c_, m, on=None: v.box(K+a, K+c_, m, on)
            B((-e, -e, -e+1), (e, e, e-1), BK); B((-e-1, -2, -2), (e+1, 2, 2), VI); B((-e-1, -1, -1), (e+1, 1, 1), col); [B((-1, -1, e-1+j), (1, 1, e+j), VI if j < 2 else WH) for j in range(4)]; B((-2, -2, e-1), (2, 2, e), VI)
            out_ = np.sign(d[0]) if abs(d[0]) > .3 else 1   # shin guard on the outside and front
            for j, (p, h, u) in enumerate(bl[1:-1]): 
                g = h+(1, 1, 0); v.box((p[0]-1, p[1]-h[1]-1, p[2]-h[2]), (p[0]+1, p[1]+h[1]+1, p[2]+h[2]), BK, 'new')
                q = p[0]+int(out_)*h[0]; v.box((min(q, q+int(out_)), p[1]-2, p[2]-h[2]), (max(q, q+int(out_)), p[1]+2, p[2]+h[2]), VI, 'new'); q += int(out_); v.box((min(q, q+int(out_)), p[1]-1, p[2]-h[2]), (max(q, q+int(out_)), p[1], p[2]+h[2]), col)
            Fc = np.round(np.array(f_)/C).astype(int); G = lambda a, c_, m: v.box(Fc+a, Fc+c_, m); e = 4 if big else 3
            G((-e, -e, 0), (e, e, 2), BK); G((-e+1, -e+1, 2), (e-1, e-1, 3), VI)
            for j in (-e, -1, e-2): G((j, e, 0), (j+2, e+2, 1), WH); G((j, e, 1), (j+2, e+1, 2), WH)
            G((-1, -e-2, 0), (1, -e, 1), WH); v.carve((v.Z < 0) & (not air)); b.add(s, v.out(.08))
    # ---- tail: three links, forked stinger
    T = [(0, -7.9, 5.4), (0, -9.7, 6.0), (.35, -11.1, 7.4), (.35, -11.4, 9.6)]; Rr = [4, 3.2, 2.4, 1.6]; par = 'body'
    for i in range(3):
        n = f'tail_{i+1}'; b.node(n, T[i], par); par = n; v = Vox(C, (-4, -14, 2), (4, -5, 13)); bl = limb(v, T[i], T[i+1], Rr[i], Rr[i+1], BK); ln = hide(v, v.Z > 3.4, 61+i, 3, BK, [CY, CY, MA][i], .2, raised=0); b.add(n, ln) if ln else None; p, h, u = bl[0]; v.box(p-h-(1, 0, 0), p+h+(1, 0, 0), VI, 'new')
        [v.box(p+(-1, -h[1]-(2 if i < 2 else 0), -1), p+(1, -h[1], 1), WH, 'new') for p, h, u in bl[:-1]]
        if i == 2:
            c = np.round(np.array(T[3])/C).astype(int); B = lambda a, d, m: v.box(c+a, c+d, m); B((-4, -2, -1), (4, 2, 1), BK); B((-5, -1, 0), (5, 1, 1), VI)
            for s, L in ((1, 8), (-1, 5)): B((min(s*3, s*5), -1, 1), (max(s*3, s*5), 1, L-2), BK); B((min(s*3, s*5), -1, L-3), (max(s*3, s*5), 1, L-1), MA); B((min(s*3, s*4), 0, L-1), (max(s*3, s*4), 2, L+1), WH); B((min(s*3, s*5), 1, 1), (max(s*3, s*5), 2, 3), VI)
            B((-1, -1, 1), (1, 1, 3), OR)
        b.add(n, v.out(.08))
    b.sock('back', (0, -1.0, 9.0))
    if air:   # ---- unfolded cube wings: two joints a side, stepped spars, glowing membrane tiles
        for s, sd in ((1, 'r'), (-1, 'l')):
            Pw = [(2.8, 1.9, 8.4), (9.45, 3.5, 13.3), (18.2, .4, 11.2)]; par = 'body'
            for i in range(2):
                n = f'wing_{sd}{i+1}'; a, e = Pw[i], Pw[i+1]; b.node(n, (s*a[0], a[1], a[2]), par); par = n; v = Vox(C, (1.5, -10, 2), (20.5, 8, 17)); X, Y, Z = v.X, v.Y, v.Z
                bl = limb(v, a, e, 2-.5*i, 1.5-.6*i, BK, 4); I0 = np.floor(X/C); u = (I0+.5)*C; t = (u-a[0])/(e[0]-a[0]); sx = 7; ph = I0 % sx; ub = (np.floor(I0/3)*3+1.5)*C; tb = np.clip((ub-a[0])/(e[0]-a[0]), 0, 1); ly, lz = np.round((a[1]+tb*(e[1]-a[1]))/C)*C, np.round((a[2]+tb*(e[2]-a[2]))/C)*C
                back = np.floor((ly-Y)/C+.5); ch = (24-5*tb if i == 0 else 19*(1-tb)**.75+2); ch = np.round(ch-4.5*np.abs(ph/(sx-1)-.5)*-2-4.5); dz = np.floor(back/2); zz = lz-dz*C; on = (t > 0) & (t <= 1.0) & (back >= 0) & (back < ch); mem = on & (np.abs(Z-zz+C*.5-.01) <= C)
                v.fill(mem, VI, 'new'); rib = on & (ph == 0) & (np.abs(Z-zz-.01) < C*1.5); v.fill(rib, BK); v.fill(mem & (back >= ch-1), MA); v.fill(on & (ph == 0) & (back >= ch-2) & (np.abs(Z-zz) < C*1.5), WH)
                gx, gy = np.floor(X/C).astype(int), np.floor(Y/C).astype(int); W = maze(20, 20, 3, 77+i, .3); base = mem & (v.a == v.id(VI)); lines = base & W[gx % 60, gy % 60]; ax_ = np.full(v.a.shape, 2); o = [v.caps(lines, ax_, np.full(v.a.shape, q), lambda p: CY if p[1] < .5 else MA, .55, .22, .25, [(2, q)]) for q in (1, -1)]
                v.carve(base & ~W[gx % 60, gy % 60] & (((gx//3)*7+(gy//3)*5) % 5 == 0))
                for p, h, uu in bl[::2]: v.box((p[0]-1, p[1]-h[1]-1, p[2]-h[2]-1), (p[0]+1, p[1]+h[1]+1, p[2]+h[2]+1), CY, 'new')
                E_ = np.round(np.array(e)/C).astype(int); B = lambda q, r, m: v.box(E_+q, E_+r, m); [B((-1, 1+j, j), (1, 3+j, j+1), WH if j > 2 else BK) for j in range(5 if i == 0 else 2)]
                if i: B((0, -2, -1), (3, 1, 1), WH); B((3, -3, -1), (5, -1, 0), WH)
                for ob in o+[v.out(0)]:
                    if ob: b.add(n, nx.move(ob, scale=(-1, 1, 1)) if s < 0 else ob)
    if H:
        for n in b.p: [nx.move(o, (0, 0, H)) for o in b.p[n]]
        for n, (p, q, r) in list(b.info.items()): b.info[n] = ((p[0], p[1], p[2]+H), q, r)
    return b.done(ao=1.9, rays=24, scale=.84), dict(c=(0, .4, 5.4), d=50 if not air else 66, yaw=52 if not air else 28, pitch=10 if not air else 2, open=True)

from creatures_px import PX
from creatures_mech import MECH
from creatures_beast import BEAST
ALL = {'mawgrid': mawgrid, 'mawgrid_air': lambda: mawgrid(True), **PX, **MECH, **BEAST}
OPEN = {'jaw_top': (34, 0, 0), 'jaw_bottom': (-30, 0, 0), 'jaw_r': (0, 0, -34), 'jaw_l': (0, 0, 34)}

def turn(b, P):
    """Preview helper: rotate nodes about their pivots (children follow)."""
    for n in b.order:
        M = Matrix(); q = n
        while q:
            if q in P: pv = Matrix.Translation(Vector(b.info[q][0])*b.u); M = pv @ nx.euler(P[q]) @ pv.inverted() @ M
            q = b.info[q][1]
        if n in b.ob: b.ob[n].matrix_world = M

def show(name, v, b):
    c, d = [q*b.scale for q in v['c']], v['d']*b.scale; kw = dict(target=c, pre='creature_', lens=60, samples=16, bg=None, ground=v.get('ground', True), sun=(-40, 38))
    if not kw['ground']: kw['bg'] = (.045, .06, .075)
    V = [dict(yaw=v.get('yaw', 35), pitch=v.get('pitch', 10), dist=d, size=(900, 560)), dict(yaw=v.get('yaw2', 100), pitch=v.get('pitch2', 6), dist=d, size=(900, 420))]
    if v.get('open') and '--one' in sys.argv: turn(b, OPEN); sheet(name, V[:1], **kw); return
    if v.get('open'):
        turn(b, OPEN); f = sheet(name, V[:1], **kw); g = sheet(name+'_t', [dict(V[0], yaw=2, pitch=4, size=(450, 360)), dict(V[1], size=(450, 360)), dict(V[1], yaw=-38, pitch=32, size=(450, 360)), dict(V[1], yaw=205, pitch=18, size=(450, 360))], cols=2, **kw); turn(b, {}); g2 = sheet(name+'_u', [dict(V[0], yaw=-60, pitch=7, size=(900, 480), dist=d*.85)], **kw)
        from PIL import Image; import os
        I = [Image.open(q) for q in (f, g, g2)]; o = Image.new('RGB', (900, sum(i.height for i in I))); y = 0
        for i in I: o.paste(i, (0, y)); y += i.height
        o.resize((720, int(o.height*.8))).save(f); os.remove(g); os.remove(g2)
    else:
        if v.get('pose'): turn(b, v['pose'])
        sheet(name, V, **kw)

if __name__ == '__main__':
    pic = '--nop' not in sys.argv; N = [q for q in sys.argv[1:] if not q.startswith('-')] or list(ALL)
    for n in N:
        nx.reset(); b, v = ALL[n]()
        if pic: show(n, v, b)
