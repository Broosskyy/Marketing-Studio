"""The three falls of Sunder Gorge and the river above them. The water leaves the rock at its edge, flies as far as its speed carries it, runs down the rock wherever it touches and ends in the sea with foam and mist.
Uses the material harren_fall (shader Nexus/Fall) and the mist of Tools/harren/wonder.py. Writes Resources/Models/city/gorge_falls.nxm, replacing the ribbons of Art/city_gorge.py that hung in the air or vanished in the cliff.
Run: C:/Nexus/project-nexus/.pipeline/v313/Scripts/python.exe Tools/sky/gorge_falls.py"""
import os,sys
import numpy as np
from scipy import ndimage
here=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(here,'ground.py'),encoding='utf8').read(); exec(src[:src.index('H=np.full')])   # reader of models and of the layout
sys.path[:0]=[os.path.join(here,'../harren'),os.path.join(here,'../vista')]; argv,sys.argv=sys.argv,sys.argv[:1]
from wonder import mist,T,Mesh,grid_mesh,Lod,write
SEA=-4.5; BASE=np.array([470.,0,480]); g=9.81; STEP=.125
tris=np.concatenate([place(t,i) for i in lay['instances'] if i['m'].split('/')[1].startswith('gorge_') and i['m']!='city/gorge_falls' for mat,t in model(i['m']) if 'water' not in mat])
class Rock:
    """Height of the rock around a point, highest surface per cell of 12 cm."""
    def __init__(s,x,z,r=46):
        s.x,s.z=x-r,z-r; s.n=int(2*r/STEP); s.h=np.full((s.n,s.n),-20.,np.float32); lo,hi=tris.min(1),tris.max(1); k=(hi[:,0]>s.x)&(lo[:,0]<x+r)&(hi[:,2]>s.z)&(lo[:,2]<z+r)
        for a,b,c in tris[k]:
            X=np.array([a[0],b[0],c[0]]); Z=np.array([a[2],b[2],c[2]]); x0,x1=max(int((X.min()-s.x)/STEP),0),min(int((X.max()-s.x)/STEP)+1,s.n-1); z0,z1=max(int((Z.min()-s.z)/STEP),0),min(int((Z.max()-s.z)/STEP)+1,s.n-1)
            if x1<x0 or z1<z0: continue
            P,Q=np.meshgrid(s.x+(np.arange(x0,x1+1)+.5)*STEP,s.z+(np.arange(z0,z1+1)+.5)*STEP); d=(Z[1]-Z[2])*(X[0]-X[2])+(X[2]-X[1])*(Z[0]-Z[2])
            if abs(d)<1e-9: continue
            u=((Z[1]-Z[2])*(P-X[2])+(X[2]-X[1])*(Q-Z[2]))/d; v=((Z[2]-Z[0])*(P-X[2])+(X[0]-X[2])*(Q-Z[2]))/d; w=1-u-v; y=u*a[1]+v*b[1]+w*c[1]; h=s.h[z0:z1+1,x0:x1+1]; m=(u>=-1e-4)&(v>=-1e-4)&(w>=-1e-4)&(y>h); h[m]=y[m]
    def __call__(s,x,z): return ndimage.map_coordinates(s.h,[(np.asarray(z)-s.z)/STEP-.5,(np.asarray(x)-s.x)/STEP-.5],order=1,mode='nearest')
def sheet(m,rock,x,z,l,o0,o1,d0,top,v0,seed,foam,lift=.22,fade=0.,narrow=0.):
    """One sheet of water. l: direction it falls, o0..o1: its width across, d0: where it leaves the edge, top: height there or None for the rock itself. Returns where it meets the sea, per column."""
    q=np.array(l)/np.hypot(*l); side=np.array([-q[1],q[0]]); rows,cols=((56,17),(26,9),(11,4))[m.lv]; O=np.linspace(o0,o1,max(cols,2)); d=np.arange(d0,d0+42,.1); A=[]; F=[]; end=[]
    fine=np.linspace(o0,o1,25); G=np.array([rock(x+q[0]*d+side[0]*o,z+q[1]*d+side[1]*o) for o in fine]); G=ndimage.gaussian_filter(G,(1.6,2.5))
    for o in O:
        gr=np.array([np.interp(o,fine,G[:,k]) for k in range(len(d))])+lift; y=np.empty(len(d)); y[0]=gr[0] if top is None else max(top,gr[0]); vy=0.; vx=v0; hit=np.zeros(len(d))
        for k in range(1,len(d)):
            dt=.1/vx; vy+=g*dt; y[k]=y[k-1]-vy*dt
            if y[k]<gr[k]: vy=float(np.clip((y[k-1]-gr[k])/dt,0,vy)); y[k]=gr[k]; hit[k]=1; vx=max(vx*.985,1.6)
        k=np.argmax(y<=SEA) if (y<=SEA).any() else len(d)-1; y=y[:k+1]; y[-1]=max(y[-1],SEA) if y[-1]>SEA else SEA; e=d[:k+1]; s=np.r_[0,np.cumsum(np.hypot(np.diff(e),np.diff(y)))]; t=np.linspace(0,s[-1],rows)
        A.append(np.stack([np.interp(t,s,e),np.interp(t,s,y),t],1)); F.append(np.interp(t,s,ndimage.gaussian_filter1d(hit[:k+1],4))); end.append(e[-1])
    A=np.array(A).transpose(1,0,2); F=np.array(F).T
    if len(O)>4: A=ndimage.gaussian_filter1d(A,1.0,axis=1,mode='nearest')
    c=(o0+o1)/2; way=A[...,2]/A[-1:,:,2]; W=c+(O[None]-c)*(1+way*(.18-narrow)); X=x+q[0]*A[...,0]+side[0]*W; Z=z+q[1]*A[...,0]+side[1]*W; u=np.abs(np.linspace(-1,1,len(O)))[None]
    for k in range((2,2,1)[m.lv]):
        out_=k*.30; C=np.ones(X.shape+(4,)); C[...,0]=np.clip(foam+.35*way+.35*F-.15*k,0,1); C[...,1]=0; C[...,2]=(seed*.31+k*.37)%1; C[...,3]=np.clip((1-u)*(4 if m.lv<2 else 9)+(.12 if m.lv<2 else .6),0,1)*(1-.45*k)*np.clip(way*30+(1 if fade==0 else 0),0,1)
        M_=grid_mesh(X+q[0]*out_-BASE[0],A[...,1]+k*.08,Z+q[1]*out_-BASE[2],np.stack([W+k*3,A[...,2]],2),C); M_.n=M_.n*np.sign((M_.n@np.array([q[0],.4,q[1]]))[:,None]+1e-9); m.add('harren_fall',M_)
    e=float(np.median(end)); p=np.array([x+q[0]*e+side[0]*c,z+q[1]*e+side[1]*c]); return p-BASE[[0,2]],q,o1-o0
def foam(m,p,q,w,r,seed):
    """Rings of foam that run outwards on the sea from the foot of a fall."""
    n=(28,16,8)[m.lv]; a=np.linspace(-np.pi,np.pi,n+1); rr=np.linspace(0,1,(6,4,3)[m.lv]); A,B=np.meshgrid(a,rr); yaw=np.arctan2(q[0],q[1]); sx=np.sin(A)*(w*.42+B*r*.75); sz=np.cos(A)*(.5+B*r); X=p[0]+np.cos(yaw)*sx+np.sin(yaw)*sz; Z=p[1]-np.sin(yaw)*sx+np.cos(yaw)*sz
    C=np.ones(X.shape+(4,)); C[...,0]=1-.7*B; C[...,1]=0; C[...,2]=(seed*.23)%1; C[...,3]=(1-B)**1.3*.95; M_=grid_mesh(X,0*X+SEA+.06,Z,np.stack([A*(w*.4+1),B*r],2),C); M_.n=np.tile([0,1.,0],(len(M_.v),1)).astype(np.float32); m.add('harren_fall',M_)
rocks=[Rock(478,571.5),Rock(489,367),Rock(401,447)]
def river(m):
    """The river on the plateau, from bank to bank, up to the edge of the great fall."""
    U=np.array([(477.9,572.9),(480,577),(486,585),(493,593),(498,600),(499,612),(497,625),(495,638),(494,650)],float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(U,axis=0).T))]; t=np.linspace(0,s[-1],(30,16,8)[m.lv]); P=np.stack([np.interp(t,s,U[:,k]) for k in(0,1)],1); P=ndimage.gaussian_filter1d(P,1.2,axis=0,mode='nearest'); D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); N_=np.stack([-D[:,1],D[:,0]],1)
    X=[]; Z=[]
    for k,(p,n) in enumerate(zip(P,N_)):
        row=[]
        for sgn in(-1,1):
            r=np.arange(0,6.2,.25); h=rocks[0](p[0]+n[0]*r*sgn,p[1]+n[1]*r*sgn); inside=(p[1]+n[1]*r*sgn)<615; bad=(h<33.3)&inside; row.append(sgn*(r[np.argmax(bad)]-.2 if bad.any() else 6.))
        o=np.linspace(row[0],row[1],5); X.append(p[0]+n[0]*o); Z.append(p[1]+n[1]*o)
    X,Z=np.array(X),np.array(Z); M_=grid_mesh(X-BASE[0],0*X+34.88,Z-BASE[2],np.stack([X,Z],2)); M_.n=np.tile([0,1.,0],(len(M_.v),1)).astype(np.float32)
    f=M_.v[M_.f]; up=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])[:,1]>0; M_.f[~up]=M_.f[~up][:,[0,2,1]]; m.add('water',M_)
L=[]
for lv in range(3):
    m=Lod(lv)
    p,q,w=sheet(m,rocks[0],478,571.5,(-.1,-1),-2.6,6.6,-1.6,34.9,2.9,1,.45); foam(m,p,q,w,9,1); yaw=np.degrees(np.arctan2(q[0],q[1])); mist(m,T((p[0]+q[0]*1.5,SEA,p[1]+q[1]*1.5),yaw),9.5,12,.85); mist(m,T((p[0]+q[0]*4,SEA,p[1]+q[1]*4),yaw),12,5,.45,3)
    p2,q,w=sheet(m,rocks[1],489,367,(-1,-.1),-2.2,.6,-13,None,1.8,2,.35,fade=1); foam(m,p2,q,w,3.5,2); mist(m,T((p2[0]-q[0]*6.5,-3.2,p2[1]-q[1]*6.5),np.degrees(np.arctan2(q[0],q[1]))),2.6,3.4,.5,3)
    p3,q,w=sheet(m,rocks[2],401,447,(.98,.2),-1.7,1.7,-13.5,None,2.0,3,.40,fade=1); foam(m,p3,q,w,4,3); y3=np.degrees(np.arctan2(q[0],q[1])); mist(m,T((401-BASE[0]-q[0]*1.0,16,447-BASE[2]-q[1]*1.0),y3),3.2,4.5,.5,3); mist(m,T((401-BASE[0]+q[0]*10.5,-2.9,447-BASE[2]+q[1]*10.5),y3),3.6,5,.55,3)
    river(m); L.append(m)
    if lv==0: print('feet',(p+BASE[[0,2]]).round(1),(p2+BASE[[0,2]]).round(1),(p3+BASE[[0,2]]).round(1))
write('gorge_falls',L,rays=0,keepc=True,folder=os.environ.get('OUTDIR','city'),base='falls')
