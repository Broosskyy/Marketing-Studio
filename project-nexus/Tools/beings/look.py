"""A quick look at a model without the game: python look.py out.png <name of a file in Models/beings> [lod] . Rays, one lamp, colours by material."""
from still import *
import nxm
from PIL import Image
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
COL = dict(steel='#b4b8bd', dark='#6f7378', red='#8a2420', brass='#c09a50', cream='#e6dcc4', leather='#4a3424', mail='#7d8186', cord='#d0a23a', hair='#7a5434', blade='#cdd2d8', glow='#ffd060', plume='#7a1512', crust='#4a4540', magma='#ff7a20', column='#8c8478', eye='#fff0b0')
def view(P_, N_, C_, F_, A_, yaw, w, h, mid, size):
    y = np.radians(yaw); d = -np.array([np.sin(y), 0, np.cos(y)]); r = np.array([-np.cos(y), 0, np.sin(y)]); u = np.array([0, 1., 0]); X, Y = np.meshgrid((np.arange(w)+.5)/w-.5, .5-(np.arange(h)+.5)/h); o = mid+(X[..., None]*r*w/h+Y[..., None]*u)*size-d*(size+3); o = o.reshape(-1, 3).astype(np.float32); sc = rs.EmbreeScene(); TriangleMesh(sc, P_[F_].astype(np.float32)); q = sc.run(o, np.tile(d, (len(o), 1)).astype(np.float32), output=1); t = q['primID']; hit = t >= 0; im = np.full((len(o), 3), .30); f = F_[t[hit]]; b1, b2 = q['u'][hit], q['v'][hit]; b = np.stack([1-b1-b2, b1, b2], 1); n = (N_[f]*b[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); a = (A_[f]*b).sum(1); L = nrm(np.array([.4, .8, .5])@np.stack([r, u, -d])); hv = nrm(L-d); s = np.clip(n@L, 0, 1); im[hit] = C_[t[hit]]*((.25+.35*(n[:, 1]*.5+.5))*a+.85*s)[:, None]+(np.clip(n@hv, 0, 1)**40*.5)[:, None]; return np.clip(im, 0, 1).reshape(h, w, 3)
def load(name, lod=0):
    h, b, s = nxm.load(name if name.endswith('.nxm') else TOOLS+f'/../Unity/Assets/Nexus/Resources/Models/beings/{name}.nxm'); m = h['meshes'][lod]; n = m['verts']; o = s+m['offset']; g = lambda k, c, t=np.float32: np.frombuffer(b, t, n*c, k).reshape(-1, c); P_ = g(o, 3); N_ = g(o+n*12, 3); K = g(o+n*32, 4, np.uint8); e = o+n*36+(n*20 if m.get('skinned') else 0); F_ = np.frombuffer(b, np.uint32, m['indices'], e).reshape(-1, 3).astype(int); C_ = np.zeros((len(F_), 3))
    for x in m['subs']: c = COL.get(x['mat'].split('_')[-1], '#ff00ff'); C_[x['first']//3:(x['first']+x['count'])//3] = [(int(c[i:i+2], 16)/255)**1.6 for i in (1, 3, 5)]
    return P_, N_, C_, F_, K[:, 0]/255.
if __name__ == '__main__':
    M = load(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0); lo, hi = M[0].min(0), M[0].max(0); size = max(hi[1]-lo[1], (hi[2]-lo[2]), (hi[0]-lo[0]))*1.06; Image.fromarray((np.concatenate([view(*M, y, 760, 900, (lo+hi)/2, size) for y in (0, 40, 90, 180)], 1)**(1/2.2)*255).astype(np.uint8)).save(sys.argv[1])
