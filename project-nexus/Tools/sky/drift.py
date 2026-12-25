"""Where petals and leaves lie in Meridian: around the trunks of blossom and ginkgo trees, a little further with the wind, and gathered along the kerbs near them.
Writes Resources/Data/meridian_drift.bytes for Runtime/World/Weather.cs: header, then one deflated block of N x N pairs (petals, leaves), rows from south to north.
Run: C:/Nexus/project-nexus/.pipeline/v313/Scripts/python.exe Tools/sky/drift.py [picture.png]"""
import sys,os,struct,zlib
import numpy as np
from scipy import ndimage
here=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(here,'ground.py'),encoding='utf8').read()
exec(src[:src.index('H=np.full')].replace("print(","(lambda *a:0)("))   # the reader of models and its frame
N=1024; step=SIZE/N; out=[]
def cell(p): return (p[2]-Z0)/step,(p[0]-X0)/step
curb=np.zeros((N*2,N*2),bool); s2=step/2
for i in lay['instances']:
    n=i['m'].split('/')[1]
    if not n.startswith(('street_','isle_','quay')) or not -700<i['p'][0]<700: continue
    for mat,t in model(i['m']):
        if mat!='curb': continue
        t=place(t,i); p=np.concatenate([t[:,0],t[:,1],t[:,2],(t[:,0]+t[:,1])/2,(t[:,1]+t[:,2])/2,(t[:,2]+t[:,0])/2]+[t[:,0]*(1-k)+t[:,1]*k for k in np.linspace(.1,.9,9)]+[t[:,1]*(1-k)+t[:,2]*k for k in np.linspace(.1,.9,9)]+[t[:,2]*(1-k)+t[:,0]*k for k in np.linspace(.1,.9,9)])
        z=((p[:,2]-Z0)/s2).astype(int); x=((p[:,0]-X0)/s2).astype(int); ok=(z>=0)&(z<N*2)&(x>=0)&(x<N*2); curb[z[ok],x[ok]]=True
edge=np.exp(-(ndimage.distance_transform_edt(~curb)*s2/.8)**2).reshape(N,2,N,2).mean((1,3)); print('kerb cells',curb.sum())
for kind,near,far in (('tree_blossom',2.4,6.5),('tree_ginkgo',2.0,5.0)):
    a=np.zeros((N,N),np.float32); c=0
    for i in lay['instances']:
        if not i['m'].endswith(kind): continue
        z,x=cell(i['p']); z+=.9/step; x+=1.8/step
        if 0<=z<N and 0<=x<N: a[int(z),int(x)]+=(i['s'] or 1); c+=1
    g=lambda s:ndimage.gaussian_filter(a,s/step)*2*np.pi*(s/step)**2   # 1 at the foot of a single tree
    close,wide=np.minimum(g(near),1.2),np.minimum(g(far),1.6); v=close*.55+wide*.13+wide*edge*.75; out.append((np.clip(v,0,1)*255).round().astype(np.uint8)); print(kind,c,'covered',(v>.05).mean())
b=np.stack(out,-1); z=zlib.compressobj(9,zlib.DEFLATED,-15); body=z.compress(b.tobytes())+z.flush(); f=R+'Data/meridian_drift.bytes'; open(f,'wb').write(b'NXD1'+struct.pack('<i3f',N,X0,Z0,SIZE)+body); print(os.path.getsize(f))
if len(sys.argv)>1:
    from PIL import Image
    Image.fromarray(np.stack([b[...,0],b[...,1],(edge*90).astype(np.uint8)],-1)[::-1]).save(sys.argv[1])
