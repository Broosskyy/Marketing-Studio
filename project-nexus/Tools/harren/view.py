"""Quick look at finished .nxm files without Unity: rays with embree, textures, sun with shadow. view.py out.png yaw pitch dist lod model[@x,y,z,yaw] ..."""
from plan import *
import json, struct, zlib
from PIL import Image
RES = os.path.join(ROOT, 'Unity/Assets/Nexus/Resources')
def load(name, lod=0):
    b = open(f'{RES}/Models/{name}.nxm', 'rb').read(); n, size, _ = struct.unpack('<III', b[4:16]); h = json.loads(b[16:16+n]); a = np.frombuffer(zlib.decompress(b[16+n:], -15), np.uint8).reshape(4, -1).T.reshape(-1).tobytes(); out = []
    for nd in h['nodes']:
        if nd['mesh'] < 0 or nd['name'].startswith('col_') != (lod < 0) or (lod >= 0 and nd['lod'] not in (-1, lod)): continue
        m = h['meshes'][nd['mesh']]; o, k = m['offset'], m['verts']; f = lambda c, s: np.frombuffer(a, '<f4', k*s, o+c*k).reshape(k, s); p, nr, uv = f(0, 3).astype(float), f(12, 3), f(24, 2); c = np.frombuffer(a, np.uint8, k*4, o+32*k).reshape(k, 4)/255.; I = np.frombuffer(a, '<u4', m['indices'], o+36*k).reshape(-1, 3)
        x, y, z, w = nd['r']; Q = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]); p = p @ Q.T+nd['p']; out += [(s['mat'], p, nr @ Q.T, uv, c, I[s['first']//3:(s['first']+s['count'])//3]) for s in m['subs']]
    return out
MAT = {m['name']: m for m in json.load(open(f'{RES}/Data/materials.json', encoding='utf8'))['materials']}; TEX = {}
def tex(n):
    if n not in TEX: TEX[n] = np.asarray(Image.open(f'{RES}/Textures/{n}_A.png').convert('RGBA').resize((512, 512), Image.LANCZOS))/255.
    return TEX[n]
def render(parts, cam, to, fov=50, size=(1200, 800), sun=(.45, .62, -.5), ss=2, sky=True):
    """parts: (material, p, n, uv, c, f) in world space."""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    names = sorted({q[0] for q in parts}); T_ = np.concatenate([q[1][q[5]] for q in parts]); N = np.concatenate([q[2][q[5]] for q in parts]); U = np.concatenate([q[3][q[5]] for q in parts]); C = np.concatenate([q[4][q[5]] for q in parts]); K = np.concatenate([np.full(len(q[5]), names.index(q[0])) for q in parts]); sc = rs.EmbreeScene(); TriangleMesh(sc, T_.astype(np.float32)); W, H = size[0]*ss, size[1]*ss; cam, to = np.array(cam, float), np.array(to, float); f = to-cam; f /= np.linalg.norm(f); r = np.cross((0, 1, 0), f); r /= np.linalg.norm(r); u = np.cross(f, r); t = math.tan(math.radians(fov)/2); X, Y_ = np.meshgrid((np.arange(W)+.5)/W*2-1, 1-(np.arange(H)+.5)/H*2); D = (f+X[..., None]*t*W/H*r+Y_[..., None]*t*u).reshape(-1, 3); D /= np.linalg.norm(D, axis=1, keepdims=True); D = D.astype(np.float32); O = np.tile(cam.astype(np.float32), (len(D), 1)); L = np.array(sun, float); L /= np.linalg.norm(L); img = np.array([.55, .70, .92])*(1-.3*np.clip(D[:, 1:2], 0, 1)); live = np.arange(len(D))
    for _ in range(12):       # cut out leaves let the ray through
        q = sc.run(O[live], D[live], output=1); hit = q['primID'] >= 0; live = live[hit]
        if not len(live): break
        i = q['primID'][hit]; a, b = q['u'][hit][:, None], q['v'][hit][:, None]; w = 1-a-b; lerp = lambda A: A[i, 0]*w+A[i, 1]*a+A[i, 2]*b; uv = lerp(U); c = lerp(C); n = lerp(N); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); P = O[live]+D[live]*q['tfar'][hit][:, None]; k = K[i]; col = np.zeros((len(i), 3)); al = np.ones(len(i)); g = np.cross(T_[i, 1]-T_[i, 0], T_[i, 2]-T_[i, 0]); front = (g*D[live]).sum(1) < 0; em = np.zeros((len(i), 3))
        for j, nm in enumerate(names):
            s = k == j; m = MAT.get(nm.split('>')[-1])
            if not s.any(): continue
            if m is None: col[s] = (1, 0, 1); continue
            base = np.array(m['color'][:3]); cut = m.get('cutout')
            if m.get('tex') and m['shader'] != 'ground': A = tex(m['tex']); z = (uv[s]/m['tile']) % 1; px = A[(511-(z[:, 1]*511.99).astype(int)) % 512, (z[:, 0]*511.99).astype(int) % 512]; col[s] = px[:, :3]*base; al[s] = px[:, 3] if cut else 1
            else: col[s] = base
            if m['shader'] == 'ground': col[s] = (.42, .5, .25)
            if not cut: front_ = s & ~front; col[front_] = (1, 0, 1)   # a face seen from behind is a hole in the game
            if m.get('glow'): em[s] = np.array(m['emission'])*1.0
        col = np.clip(col, 0, 1)**2.2; back = (n*D[live]).sum(1) > 0; n[back] *= -1; dif = np.clip(n @ L, 0, 1); solid = al > .4; sh = np.zeros(len(i)); o = (P+n*.02).astype(np.float32); ii = np.flatnonzero(solid & (dif > 0)); 
        if len(ii): sh[ii] = np.asarray(sc.run(o[ii], np.tile(L.astype(np.float32), (len(ii), 1)), query='OCCLUDED')) != 0 if False else (sc.run(o[ii], np.tile(L.astype(np.float32), (len(ii), 1)), query='INTERSECT') >= 0)
        lit = (dif*(1-sh))[:, None]*np.array([2.6, 2.35, 1.95])+(np.array([.55, .66, .85])*(.55+.45*n[:, 1:2])+.12)*c[:, :1]; e = (col*lit+em); img[live[solid]] = np.clip(e[solid]/(1+e[solid]*.35), 0, 1)**(1/2.2); live = live[~solid]; O[live] = P[~solid]+D[live]*.004
        if not len(live): break
    return Image.fromarray((np.clip(img, 0, 1).reshape(H, W, 3)*255).astype(np.uint8)).resize(size, Image.LANCZOS)
def placed(name, x=0, y=0, z=0, yaw=0, lod=0, s=1, paint=''):
    a = math.radians(yaw); Q = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); sw = dict(q.split('>') for q in paint.split(',') if '>' in q); return [(sw.get(m, m), p*s @ Q.T+[x, y, z], n @ Q.T, uv, c, f) for m, p, n, uv, c, f in load(name, lod)]
def plane(y=0, r=60): v = np.array([[-r, y, -r], [r, y, -r], [r, y, r], [-r, y, r]], float); return ('harren_ground', v, np.tile([0, 1., 0], (4, 1)), v[:, [0, 2]], np.ones((4, 4)), np.array([[0, 2, 1], [0, 3, 2]]))
if __name__ == '__main__':
    out, yaw, pitch, dist, lod = sys.argv[1], *map(float, sys.argv[2:6]); P = [plane()]
    for a in sys.argv[6:]: n, _, k = a.partition('@'); k = [float(q) for q in k.split(',')] if k else []; P += placed(n if '/' in n else 'harren/'+n, *(k+[0]*4)[:4], lod=int(lod))
    v = np.concatenate([p[1] for p in P[1:]]); c = (v.min(0)+v.max(0))/2; a, b = math.radians(yaw), math.radians(pitch); render(P, c+np.array([math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b)])*dist, c, 45).save(out)
