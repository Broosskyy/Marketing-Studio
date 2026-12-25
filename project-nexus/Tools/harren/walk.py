"""Checks without the game: walks every path of harren.json and some routes into buildings over the real colliders. A step may be .45 m, a slope 45 degrees, a person is .7 m wide and 1.8 m tall."""
from plan import *
import json
from view import load, RES
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
class Solid:
    def __init__(s):
        s.d = json.load(open(RES+'/Data/harren.json')); cache = {}; V = []; W = []; s.names = []
        for i in s.d['instances']:
            m = i['m']
            if m not in cache: cache[m] = [(p, f) for mt, p, n, uv, c, f in load(m, 0 if '/land_' in m else -1)] if '/rim' not in m and '/water' not in m else []
            a = math.radians(i['yaw']); Q = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])*i['s']
            for p, f in cache[m]: t = (p @ Q.T+i['p'])[f]; V.append(t); W.append(np.full(len(t), len(s.names)))
            s.names.append(m)
        s.T = np.concatenate(V).astype(np.float32); s.W = np.concatenate(W); s.sc = rs.EmbreeScene(); TriangleMesh(s.sc, s.T)
    def ray(s, o, d, far=1e9):
        o = np.atleast_2d(np.asarray(o, np.float32)); d = np.broadcast_to(np.asarray(d, np.float32), o.shape).copy(); r = s.sc.run(o, d, output=1); t = np.where(r['primID'] >= 0, r['tfar'], np.inf); return t, r['primID']
    def floor(s, p, up=.5): t, i = s.ray(p+np.array([0, up, 0]), (0, -1, 0)); return p[..., 1]+up-t, i
    def walk(s, P, tag, y=None, r=.33):
        """P: points x, z. Returns the places where a person would stop or fall."""
        P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); q = np.arange(0, L[-1], .25); X = np.stack([np.interp(q, L, P[:, 0]), np.interp(q, L, P[:, 1])], 1); y = height(X[:1, 0], X[:1, 1])[0]+1.2 if y is None else y; y, _ = s.floor(np.array([[X[0, 0], y, X[0, 1]]]), .6); y = float(y[0]); bad = []; a = np.arange(8)*pi/4; ring = np.stack([np.cos(a), 0*a, np.sin(a)], 1)
        for k in range(1, len(X)):
            f, i = s.floor(np.array([[X[k, 0], y, X[k, 1]]]), .5); n = float(f[0])
            if not np.isfinite(n) or n < y-1.0: bad.append((round(q[k], 1), X[k].round(1).tolist(), 'falls', round(y-n, 1) if np.isfinite(n) else 'out')); y = n if np.isfinite(n) else y; continue
            for h in (.6, 1.1, 1.7):
                t, j = s.ray(np.array([[X[k-1, 0], n+h, X[k-1, 1]]]), np.array([[X[k, 0]-X[k-1, 0], 0, X[k, 1]-X[k-1, 1]]])/max(np.hypot(*(X[k]-X[k-1])), 1e-6))
                if t[0] < .25+r: bad.append((round(q[k], 1), X[k].round(1).tolist(), 'blocked by', s.names[s.W[j[0]]].split('/')[1], h)); break
            y = n
        out = []; [out.append(b) for b in bad if not out or b[0]-out[-1][0] > 2]; print(f'{tag}: {L[-1]:.0f} m,', 'free' if not out else out[:6], f'end y {y:.1f}'); return out
if __name__ == '__main__':
    s = Solid(); print(len(s.T), 'triangles of colliders')
    for p in s.d['paths']: q = np.array(p['pts']).reshape(-1, 3); s.walk(q[:, [0, 2]], p['name'], q[0, 1]+.6)
    g = np.stack(np.meshgrid(np.arange(-440, 440, 2.), np.arange(-150, 940, 2.)), -1).reshape(-1, 2); t, _ = s.ray(np.stack([g[:, 0], np.full(len(g), 200.), g[:, 1]], 1), (0, -1, 0)); print('holes in the ground', int((~np.isfinite(t)).sum()), 'of', len(g))
    A = {a['name']: a for a in s.d['anchors']}
    for n, a in A.items():
        P = np.array([a['p']]); f, i = s.floor(P, 1.0); t, j = s.ray(P+[0, 1.0+0, 0], (0, 1, 0)); a_ = np.arange(12)*pi/6; tt, jj = s.ray(np.repeat(P+[0, 1.0, 0], 12, 0), np.stack([np.cos(a_), 0*a_, np.sin(a_)], 1)); print(f"{n}: ground {f[0]-a['p'][1]:+.2f}, closest wall {tt.min():.1f} m ({s.names[s.W[jj[tt.argmin()]]].split('/')[1] if np.isfinite(tt.min()) else '-'})")
    I = {i['m'].split('/')[1]: i for i in s.d['instances']}
    def inside(n, pts, y=None): i = I[n]; s.walk([put((i['p'][0], i['p'][2]), i['yaw'], *p) for p in pts], 'into '+n, i['p'][1]+(.5 if y is None else y))
    inside('church', [(0, 17), (0, 0), (0, -7)]); inside('tavern', [(1.0, 7.5), (.95, 4.6), (.95, 2.6), (-1.2, -.8)]); inside('mill', [(1.05, 8), (1.05, 4.4), (1.05, 2)]); inside('station', [(.9, 7), (.9, 3.7), (.6, 1)]); inside('castle_hall', [(1, 8), (1, 4.8), (0, 0)]); inside('guildhall', [(0, 8), (0, 4), (0, 1.8)]); inside('smithy', [(3.3, 6), (3.3, 2), (2, .5)])
    a = np.linspace(0, 2*pi*8, 400); w = I['castle_tower']; t0 = .35; inside('castle_tower', [(0, 7.5), (0, 4), (0, 2.4)]); rr = 2.2; s.walk([put((w['p'][0], w['p'][2]), w['yaw'], math.sin(t0-q)*rr, math.cos(t0-q)*rr) for q in a], 'up the tower', w['p'][1]+.4)
