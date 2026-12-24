"""Figures as meshes for joint scenes: python cast.py <ids> [tri=900000]  ->  .pipeline/cast/<ID>.npz (format: .pipeline/multiverse.md).
The processor finds a closed surface per part, the graphics card then moves every point onto the exact surface (with all displacement)
and answers normal, colour and material from the same code that makes the pictures. Fog cannot be a mesh and is left out."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '2')      # memory is short: every thread of the matrix library keeps its own buffer
import pickle, re, sys, time
import numpy as np
import card, make, sd, studio
WORK = card.WORK; OUT = 'C:/Nexus/project-nexus/.pipeline/cast'

BAKE = """
fn partd(i:u32,p:vec3f)->f32{ gA=vec4f(0); switch(i){
%s
default:{return 1e3;} } }
fn partq(i:u32,p:vec3f)->vec3f{ switch(i){
%s
default:{return p;} } }
fn partm(i:u32)->u32{ switch(i){
%s
default:{return 0u;} } }
fn oct(n:vec3f)->vec2f{ let q=n.xy/(abs(n.x)+abs(n.y)+abs(n.z)); if(n.z>=0.){return q;} return (1.-abs(q.yx))*vec2f(select(-1.,1.,q.x>=0.),select(-1.,1.,q.y>=0.)); }
fn tet(i:i32)->vec3f{ return vec3f(f32(((i+3)>>1)&1)*2.-1.,f32((i>>1)&1)*2.-1.,f32(i&1)*2.-1.); }
@compute @workgroup_size(8,8) fn main(@builtin(global_invocation_id) gi:vec3u){
 if(gi.x>=U.tile.z||gi.y>=U.tile.w){return;} let px=vec2u(U.tile.x+gi.x,U.tile.y+gi.y); if(px.x>=U.res.x||px.y>=U.res.y){return;}
 let k=px.x+px.y*U.res.x; _=smp; let r=D[OFF+k]; if(r.w<0.){return;} let id=u32(r.w+.5); var p=r.xyz; let h=U.misc.w; var n=vec3f(0);
 for(var s=0;s<5;s++){ n=vec3f(0); for(var i=0;i<4;i++){ let e=tet(i); n+=e*partd(id,p+e*%s); } n=normalize(n+vec3f(1e-9,0.,0.)); let d=partd(id,p); p-=n*clamp(d,-LIM,LIM)*.95; }
 let d0=partd(id,p); let a=gA; let q=partq(id,p); gC=0.; for(var i=0;i<4;i++){ gC+=partd(id,p+tet(i)*h*.5774); } gC=clamp((gC-4.*d0)/h*1.6,-1.,1.);
 M=Mt(vec3f(.5),.6,0.,.04,vec3f(0),0.,vec3f(1),0.,0.,0.,0.,0.,vec3f(0),0.,n); mater(partm(id),p,q,a,n,n);
 let o=map(p); let hid=select(1.,-1.,min(o,d0+1.)<-HIDE); var c=M.col; let ab=M.abso; if(ab.x+ab.y+ab.z>0.){ c=exp(-ab*.08); } let e=max(M.emi.x,max(M.emi.y,M.emi.z)); if(e>.25){ c=M.emi/e; }
 acc[k]=vec4f(p,hid*max(M.rough,.02)); aov[k*2u]=vec4f(oct(n),c.r,c.g); aov[k*2u+1u]=vec4f(c.b,M.metal,e,M.coat); }
"""

def surface(n, h, B=24):
    """Closed triangle surface of a node: only the blocks that the surface passes are looked at closely."""
    from skimage.measure import marching_cubes
    lo = n.lo-h*1.5; hi = n.hi+h*1.5; dim = np.maximum(np.ceil((hi-lo)/(h*B)).astype(int), 1); g = np.stack(np.meshgrid(*[np.arange(k) for k in dim], indexing='ij'), -1).reshape(-1, 3); c = lo+(g+.5)*h*B; keep = []
    for s in range(0, len(c), 40000): keep.append(np.abs(n.ev(c[s:s+40000])) < h*B*.5*1.7321*1.35+.012)
    g = g[np.concatenate(keep)]; e = np.arange(B+1)*h; L = np.stack(np.meshgrid(e, e, e, indexing='ij'), -1).reshape(-1, 3); V_, F_, k = [], [], 0; grow = h*.30
    for b in g:
        o = lo+b*h*B; d = n.ev(o+L).reshape(B+1, B+1, B+1)-grow
        if d.min() >= 0 or d.max() <= 0: continue
        v, f, *_ = marching_cubes(d.astype(np.float32), 0.0, gradient_direction='ascent'); V_.append(np.rint(((v+b*B))*4096).astype(np.int64)); F_.append(f+k); k += len(v)
    if not V_: return None
    v = np.concatenate(V_); f = np.concatenate(F_); u, i = np.unique(v[:, 0]*(1 << 42)+v[:, 1]*(1 << 21)+v[:, 2], return_inverse=True); w = np.zeros((len(u), 3)); w[i] = v; f = i.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; return lo+w/4096*h, f

def sheet(n, step=.012):
    """Folded paper: the flat triangles themselves, cut finely enough for the print, front and back."""
    V_, F_, k = [], [], 0
    for t in n.tr:
        m = max(1, int(np.ceil(max(np.linalg.norm(t[i]-t[i-1]) for i in range(3))/step))); nn = np.cross(t[1]-t[0], t[2]-t[0]); nn /= max(np.linalg.norm(nn), 1e-9); ij = np.array([(i, j) for i in range(m+1) for j in range(m+1-i)]); at = {tuple(q): a for a, q in enumerate(ij)}; p = t[0]+(t[1]-t[0])*(ij[:, :1]/m)+(t[2]-t[0])*(ij[:, 1:]/m); f = np.array([(at[i, j], at[i+1, j], at[i, j+1]) for i in range(m) for j in range(m-i)]+[(at[i+1, j], at[i+1, j+1], at[i, j+1]) for i in range(m) for j in range(m-1-i)])
        V_ += [p+nn*n.t, p-nn*n.t]; F_ += [f+k, f[:, ::-1]+k+len(p)]; k += 2*len(p)
    return np.concatenate(V_), np.concatenate(F_)

def fine(n):
    """Smallest detail a node needs, in metres: thickness of cloth, strands and wires."""
    o = [9.]
    def go(x):
        if isinstance(x, sd.Brick): o.append(x.h*1.25)
        elif isinstance(x, sd.Shell): o.append(x.t*2.2)
        elif isinstance(x, sd.Rows): o.append(float(np.min(x.p[:, 3]))*1.6 if x.kind != 'balls' else float(np.median(x.p[:, 3]))*.8)
        if not any(isinstance(z, sd.N) for q in ('n', 'a') for z in (x.__dict__.get(q) if isinstance(x.__dict__.get(q), (list, tuple)) else [x.__dict__.get(q)])) and not isinstance(x, (sd.Brick, sd.Rows, sd.Halfcut)): o.append(float(np.min(x.hi-x.lo))/2.2)      # a thin plate
        for q in ('n', 'a'):
            y = x.__dict__.get(q)
            for z in (y if isinstance(y, (list, tuple)) else [y]): isinstance(z, sd.N) and go(z)
    go(n); return min(o)

def mesh(fig, budget, base):
    """All parts at a size that fits the budget. Returns list of (part number, v, f)."""
    o = []
    for i, (n, m, fr) in enumerate(fig.parts):
        core = n
        while isinstance(core, (sd.Disp, sd.Grow)): core = core.n
        if isinstance(core, sd.Tris): o.append((i, *sheet(core), .001)); continue
        size = float(np.linalg.norm(n.hi-n.lo)); h = np.clip(min(size/26, base), .0016, base); h = max(min(h, max(fine(n), base*.33)), base*.25); r = surface(n, h)
        if r is None: r = surface(n, h*.4); h *= .4
        if r is not None: o.append((i, *r, h))
    tri = np.array([len(f) for _, _, f, _ in o]); left = budget*1.25; cap = None      # hidden faces go later, so a little more is allowed here
    if tri.sum() > left:
        import fast_simplification as fs
        lo, hi = 1., float(tri.max())
        for _ in range(40): mid = (lo*hi)**.5; lo, hi = (mid, hi) if np.minimum(tri, mid).sum() < left else (lo, mid)
        for j, (i, v, f, h) in enumerate(o):
            if len(f) > lo: v, f = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=1-lo/len(f)); o[j] = (i, v, f, h)
    return o

def job(fig, P, hide=.0035):
    src, const, c, (blo, bhi) = sd.write(fig, None); mats = []
    for n, m, fr in fig.parts:
        if not any(m is x for x in mats): mats.append(m)
    mid = [next(k for k, x in enumerate(mats) if x is m)+1 for _, m, _ in fig.parts]; q = [('p' if fr is None else sd._rel(fr[0], fr[1]).replace('{p}', 'p')) for *_, fr in fig.parts]; R = range(len(mid)); cs = lambda t: '\n'.join(f'case {i}u:{{return {t(i)};}}' for i in R)
    code = studio.program(src, const); a = code.index('@compute'); b = code.index('fn bgc('); off = max(len(c.data), 1); lim = .02
    code = code[:a]+f'const OFF={off}u; const LIM={lim}; const HIDE={hide};\n'+BAKE % (cs(lambda i: f'part{i}(p)'), cs(lambda i: q[i]), cs(lambda i: f'{mid[i]}u'), '.0012')+code[b:]; n = sum(len(v) for _, v, *_ in P); W = 1024; H = int(np.ceil(n/W/8)*8); D = np.full((off+W*H, 4), -1., np.float32)
    if len(c.data): D[:len(c.data)] = np.array(c.data, np.float32)
    k = off
    for i, v, *_ in P: D[k:k+len(v), :3] = v; D[k:k+len(v), 3] = i; k += len(v)
    hh = fig.height; cam = studio.camera((0, 0, 1), 0, 0, hh, 1); u = studio.pack(cam, studio.lights((0, 0, 1), 0, 1), W, H, 1, blo, bhi, 0, max(hh, .6)/1.8); return dict(name=fig.id, kw={}, code=code, unif=u, data=D, tex=c.tex, W=W, H=H, spp=1), mats, mid

def turn(v): return np.stack([-v[:, 0], v[:, 2], v[:, 1]], 1)      # ours (z up, looks along +y) to theirs (y up, looks along +z); both right-handed
def finish(fig, P, raw, mats, mid, W, H):
    n = W*H; A = np.concatenate([raw['rgb'], raw['a'][..., None]], -1).reshape(n, 4); B = np.concatenate([raw['alb'], raw['hum'][..., None], raw['n'], raw['z'][..., None]], -1).reshape(n, 8); out = {}; names = []; j = 0; k = 0; tot = 0; big = float(fig.kw.get('unit', 1))      # metres that one metre of the model stands for
    for i, v, f, *_ in P:
        a, b = A[k:k+len(v)], B[k:k+len(v)]; k += len(v); m = mats[mid[i]-1]; p = a[:, :3]; e = np.abs(b[:, 0])+np.abs(b[:, 1]); N = np.stack([b[:, 0], b[:, 1], 1-e], 1); t = np.maximum(-N[:, 2], 0); N[:, 0] -= np.sign(N[:, 0]+1e-12)*t; N[:, 1] -= np.sign(N[:, 1]+1e-12)*t; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        ok = np.isfinite(p).all(1) & np.isfinite(b).all(1); hid = a[:, 3] < 0; f = f[ok[f].all(1) & ~hid[f].all(1)]
        if not len(f): continue
        g = np.cross(p[f[:, 1]]-p[f[:, 0]], p[f[:, 2]]-p[f[:, 0]]); flip = (g*N[f].mean(1)).sum(1) < 0; f = np.where(flip[:, None], f[:, ::-1], f); lit = (b[:, 6] > .25)[f].sum(1) >= 2; num = lambda key: float((re.findall(r'M\.'+key+r'=([\d.]+)', m.code) or [0])[-1] or 0)
        for part, tag in ((f[~lit], ''), (f[lit], ' glow')):
            if not len(part): continue
            u, q = np.unique(part, return_inverse=True); out[f'v{j}'] = (turn(p[u])*big).astype(np.float32); out[f'n{j}'] = turn(N[u]).astype(np.float32); out[f'f{j}'] = q.reshape(-1, 3).astype(np.int32); out[f'c{j}'] = np.clip(b[u][:, 2:5], 0, 1).astype(np.float32)
            out[f'm{j}'] = np.array([np.abs(a[u, 3]).mean(), np.clip(b[u, 5].mean(), 0, 1), b[u, 6].mean() if tag else 0., .92 if m.ior else num('tl'), min(num('sss')/.004, 1.) if num('sss') else 0., np.clip(b[u, 7].mean(), 0, 1)], np.float32); names.append(f'part{i}{tag}'); tot += len(part); j += 1
    lo = min(out[f'v{i}'][:, 1].min() for i in range(j)); hi = max(out[f'v{i}'][:, 1].max() for i in range(j)); out.update(names=np.array(names), height=np.float32(hi), count=np.int32(j), low=np.float32(lo)); return out, tot

def main(ids, budget=900000, base=.006, folder=None, **kw):
    os.makedirs(OUT, exist_ok=True); make.load(['all']); f = folder or card.folder('cast'); J = {}
    for k, i in enumerate(ids):
        t = time.time(); fig = make.REG[i][0](); fig.id = i; fig.parts = [p for p in fig.parts if p[1] is not make.GREY]; pk = f'{WORK}/cache/mesh_{i}_{budget}.pkl'; new = folder is None or not os.path.exists(pk); P = mesh(fig, budget, base*max(1., fig.height/1.8)**.8) if new else pickle.load(open(pk, 'rb')); new and pickle.dump(P, open(pk, 'wb')); q, mats, mid = job(fig, P); os.path.exists(f'{f}/{k:03d}.job.npy') or card.store(f, k, q); J[i] = (fig, P, mats, mid); print(i, 'surface', len(P), 'parts', sum(len(x[2]) for x in P), 'triangles', f'{time.time()-t:.0f} s', flush=True)
    def keep():
        for q, R in card.done(f):
            fig, P, mats, mid = J[q['name']]; o, tot = finish(fig, P, R, mats, mid, q['W'], q['H']); p = f'{OUT}/{fig.id}'; np.savez_compressed(p+'.tmp.npz', **o); os.replace(p+'.tmp.npz', p+'.npz'); print(fig.id, 'written', int(o['count']), 'parts', tot, 'triangles, height', round(float(o['height']), 2), 'lowest point', round(float(o['low']), 3), os.path.getsize(p+'.npz')//1024, 'kB', flush=True)
    keep(); card.run(f, keep)
if __name__ == '__main__':
    sys.modules['cast'] = sys.modules['__main__']; a = sys.argv[1:]; main([x for x in a if '=' not in x], **{k: v if k == 'folder' else float(v) if '.' in v else int(v) for k, v in (x.split('=') for x in a if '=' in x)})
