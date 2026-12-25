"""Tiling 3D noise for the clouds (Shaders/Clouds.shader). Writes Resources/Data/clouds.bytes: 64 x 64 x 64, two bytes each: R billowing shape, G fine cauliflower edges.
Run: C:/Nexus/project-nexus/.pipeline/v313/Scripts/python.exe Tools/sky/clouds.py"""
import os
import numpy as np
from scipy.spatial import cKDTree
N=64; rng=np.random.default_rng(11); here=os.path.dirname(os.path.abspath(__file__))
g=(np.stack(np.meshgrid(*[np.arange(N)]*3,indexing='ij'),-1)+.5)/N          # z, y, x
def worley(cells):
    """1 at the feature points, 0 far away. One jittered point per cell, repeated around the cube so that it tiles."""
    c=np.stack(np.meshgrid(*[np.arange(cells)]*3,indexing='ij'),-1).reshape(-1,3); p=(c+rng.random((len(c),3)))/cells
    near=np.concatenate([p+np.array([x,y,z]) for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1)]); near=near[((near>-1.6/cells)&(near<1+1.6/cells)).all(1)]
    d,_=cKDTree(near).query(g.reshape(-1,3)); return np.clip(1-d.reshape(N,N,N)*cells,0,1)
def value(cells):
    a=rng.random((cells,)*3); p=g*cells; i=np.floor(p).astype(int); f=p-i; f=f*f*f*(f*(f*6-15)+10); r=0
    for x in(0,1):
        for y in(0,1):
            for z in(0,1):
                w=np.prod(np.where(np.array([x,y,z]),f,1-f),-1); r=r+w*a[(i[...,0]+x)%cells,(i[...,1]+y)%cells,(i[...,2]+z)%cells]
    return r
norm=lambda a:(a-np.percentile(a,.5))/(np.percentile(a,99.5)-np.percentile(a,.5))
billow=norm(value(4)*.5+value(8)*.3+value(16)*.2); puffs=norm(worley(4)*.6+worley(8)*.28+worley(16)*.12); shape=norm(puffs*.62+billow*.38)
fine=norm(worley(8)*.55+worley(16)*.30+worley(28)*.15)
out=np.stack([shape,fine],-1); out=(np.clip(out,0,1)*255).round().astype(np.uint8); assert out.shape==(N,N,N,2)
f=os.path.join(here,'../../Unity/Assets/Nexus/Resources/Data/clouds.bytes') if not os.environ.get('OUT') else os.environ['OUT']; out.tofile(f); print(os.path.getsize(f),'bytes, mean',out.reshape(-1,2).mean(0),'std',out.reshape(-1,2).std(0))
