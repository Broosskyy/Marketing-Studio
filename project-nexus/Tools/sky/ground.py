"""Where grass grows in and around Meridian, read from the triangles of the ground models that carry the materials grass and meadow.
Writes Resources/Data/meridian_ground.bytes for Runtime/World/Meadow.cs: a small header, then one deflated block with N x N heights (uint16) and M x M amounts (byte), rows from south to north.
Buildings and paving that lie on the lawn are cut out. Run: C:/Nexus/project-nexus/.pipeline/v313/Scripts/python.exe Tools/sky/ground.py [picture.png]"""
import json,struct,zlib,os,sys
import numpy as np
from scipy import ndimage
here=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(here,'../../Unity/Assets/Nexus/Resources/')
X0,Z0,SIZE=-620.,-520.,1280.; N,M=1024,2048; LOW,HIGH=-8.,132.
lay=json.load(open(R+'Data/layout.json',encoding='utf8')); kinds={k['m']:k['k'] for k in lay['kinds']}
def quat(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
cache={}
def model(name):
    """Triangles of the finest level: list of (material, n x 3 x 3)."""
    if name in cache: return cache[name]
    f=open(R+'Models/'+name+'.nxm','rb').read(); hl=struct.unpack('<i',f[4:8])[0]
    if f[3:4]==b'2': size=struct.unpack('<i',f[8:12])[0]; h=json.loads(f[16:16+hl]); d=zlib.decompress(f[16+hl:],-15); b=np.frombuffer(d,np.uint8)[:size].reshape(4,-1).T.tobytes()
    else: h=json.loads(f[8:8+hl]); b=f[8+hl:]
    world=[]; out=[]
    for n in h['nodes']:
        r=quat(n['r']); p=np.array(n['p']); up=n['parent']
        if up>=0: R0,p0=world[up]; r,p=R0@r,R0@p+p0
        world.append((r,p)); k=n.get('mesh',-1)
        if k is None or k<0 or n['name'].startswith('col_') or n.get('lod',-1)>0: continue
        m=h['meshes'][k]; v=np.frombuffer(b,np.float32,m['verts']*3,m['offset']).reshape(-1,3)@r.T+p; stride=m['verts']*(32+4)+(m['verts']*20 if m.get('skinned') else 0); ix=np.frombuffer(b,np.int32,m['indices'],m['offset']+stride)
        for s in m['subs']: out.append((s['mat'],v[ix[s['first']:s['first']+s['count']]].reshape(-1,3,3)))
    cache[name]=out; return out
def place(t,i):
    a=np.radians(i['yaw']); c,s=np.cos(a),np.sin(a); t=t*(i['s'] or 1); return np.stack([c*t[...,0]+s*t[...,2],t[...,1],-s*t[...,0]+c*t[...,2]],-1)+np.array(i['p'])
H=np.full((M,M),-1e9,np.float32); G=np.zeros((M,M),bool); step=SIZE/M
def draw(tris,kind):
    """Highest upward surface per cell. kind 1 grass, 0 other ground, 2 an obstacle that only cuts."""
    n=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]); l=np.linalg.norm(n,axis=1)+1e-9; keep=(np.abs(n[:,1])/l>.62) if kind<2 else np.ones(len(tris),bool)
    for a,b,c in tris[keep]:
        x=np.array([a[0],b[0],c[0]]); z=np.array([a[2],b[2],c[2]]); x0,x1=int(np.floor((x.min()-X0)/step)),int(np.ceil((x.max()-X0)/step)); z0,z1=int(np.floor((z.min()-Z0)/step)),int(np.ceil((z.max()-Z0)/step))
        x0,z0=max(x0,0),max(z0,0); x1,z1=min(x1,M-1),min(z1,M-1)
        if x1<x0 or z1<z0: continue
        px=X0+(np.arange(x0,x1+1)+.5)*step; pz=Z0+(np.arange(z0,z1+1)+.5)*step; PX,PZ=np.meshgrid(px,pz); det=(z[1]-z[2])*(x[0]-x[2])+(x[2]-x[1])*(z[0]-z[2])
        if abs(det)<1e-9: continue
        u=((z[1]-z[2])*(PX-x[2])+(x[2]-x[1])*(PZ-z[2]))/det; v=((z[2]-z[0])*(PX-x[2])+(x[0]-x[2])*(PZ-z[2]))/det; w=1-u-v; hit=(u>=-1e-4)&(v>=-1e-4)&(w>=-1e-4)
        if not hit.any(): continue
        y=u*a[1]+v*b[1]+w*c[1]; hs=H[z0:z1+1,x0:x1+1]; gs=G[z0:z1+1,x0:x1+1]
        if kind==2: cut=hit&(y>hs-.4)&(y<hs+1.1); gs[cut]=False
        else: top=hit&(y>hs+(.004 if kind==1 else -.004)); hs[top]=y[top]; gs[top]=kind==1
GROUND=('street_','isle_','gorge_0','gorge_1','gorge_2','terrain_wild','quay')
inst=[i for i in lay['instances'] if -700<i['p'][0]<700]; base=[i for i in inst if i['m'].split('/')[1].startswith(GROUND)]; print(len(base),'ground models')
for i in base:
    for mat,t in model(i['m']): draw(place(t,i),1 if mat in('grass','meadow') else 0)
print('grass cells',G.sum(),'of',(H>-1e8).sum()); lawn=G.copy()
SOFT=('tree','bush','grass','flower','hedge','ivy','lamp','rope','banner','wash','lantern','float','updraft','rail','sea','skyline','bridge','boat','rowboat','barge','awning','parasol','antenna')
for i in inst:
    n=i['m'].split('/')[1]
    if n.startswith(GROUND) or any(s in n for s in SOFT): continue
    p=i['p']; cx,cz=int((p[0]-X0)/step),int((p[2]-Z0)/step); r=40
    if not (0<=cx<M and 0<=cz<M) or not lawn[max(0,cz-r):cz+r,max(0,cx-r):cx+r].any(): continue
    for mat,t in model(i['m']):
        t=place(t,i); draw(t[(t[...,1].min(1)<p[1]+1.5)],2)
print('after cutting buildings',G.sum())
soft=ndimage.uniform_filter(G.astype(np.float32),3); amount=np.where(H>-1e8,soft,0); amount=np.where(soft>.62,np.clip((ndimage.uniform_filter(G.astype(np.float32),7)-.35)/.6,.25,1),0)
hh=H.copy(); known=hh>-1e8; idx=ndimage.distance_transform_edt(~known,return_distances=False,return_indices=True); hh=hh[tuple(idx)]
# Outside the city the blades hang over the edges of the paths by half a metre, the border of the ground model is a row of triangles.
wild=(Z0+(np.arange(M)+.5)*step>238)[:,None]; over=ndimage.uniform_filter(ndimage.binary_dilation(amount>.3,iterations=1).astype(np.float32),3); flat=np.abs(hh-ndimage.uniform_filter(hh,5))<.35; amount=np.where(wild&flat&(amount<=0),over*.26,amount)
grassy=np.where(G,H,np.nan).reshape(N,2,N,2); import warnings; warnings.simplefilter('ignore'); g2=np.nanmean(grassy,(1,3)); a2=hh.reshape(N,2,N,2).mean((1,3)); height=np.where(np.isnan(g2),np.nan,g2); idx=ndimage.distance_transform_edt(np.isnan(height),return_distances=True,return_indices=True); near=height[tuple(idx[1])]; height=np.where(idx[0]<3,near,a2)
u16=np.clip((height-LOW)/(HIGH-LOW)*65535,0,65535).round().astype('<u2'); u8=(amount*255).round().astype(np.uint8); print('height',height.min(),height.max(),'lawn m2',int((u8>0).sum()*step*step))
blob=zlib.compressobj(9,zlib.DEFLATED,-15); body=blob.compress(u16.tobytes()+u8.tobytes())+blob.flush(); f=os.environ.get('OUT') or R+'Data/meridian_ground.bytes'; open(f,'wb').write(b'NXG1'+struct.pack('<2i5f',N,M,X0,Z0,SIZE,LOW,HIGH)+body); print(os.path.getsize(f),'bytes')
if len(sys.argv)>1:
    from PIL import Image
    s=np.clip((height-LOW)/60,0,1); s=np.kron(s,np.ones((2,2))); p=np.stack([s*160+(u8>0)*0,s*160+u8*.45,s*160],-1).clip(0,255).astype(np.uint8); Image.fromarray(p[::-1]).resize((1400,1400)).save(sys.argv[1])
