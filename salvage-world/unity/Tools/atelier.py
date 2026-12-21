"""Kranichbucht mesh workshop. Metres, Y up, hero looks along +Z.
A continuous ring profile controls silhouette and shading, with separate cuffs,
plates, locks of hair and embroidery. Each named part has a local joint origin.
"""
from pathlib import Path
from math import *
from random import Random
import struct
import numpy as np

rng=Random(401)
rand=rng.uniform
out=Path(__file__).resolve().parents[1]/'Assets/Resources/Art'
out.mkdir(parents=True,exist_ok=True)
meshes={}
V=[]; F=[]
ink='23203a'; hair='3c2540'; copper='ba4a37'; ruby='ec5433'; gold='ffb538'
light='ffecab'; ivory='fff0cf'; skin='c16a4a'; cheek='ef9763'; teal='087775'; sea='1cb6a5'
navy='21324d'; boot='4d2c37'; leather='883f32'; cyan='56ffe0'; brass='d78432'
def shade(col,s):
    return [min(255,round(int(col[i:i+2],16)*s)) for i in [0,2,4]]
def save(name):
    verts=np.array([v[:3] for v in V])
    faces=np.array(F)
    assert np.isfinite(verts).all() and faces.max()<len(V) and faces.min()>=0 and len(V)<65535
    tri=verts[faces]
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    assert np.linalg.norm(normals,axis=1).min()>1e-10,name
    with (out/(name+'.bytes')).open('wb') as file:
        file.write(struct.pack('<ii',len(V),len(F)*3))
        for v in V: file.write(struct.pack('<3f4B',*v))
        file.write(faces.astype('<u2').tobytes())
    meshes[name]=(verts,faces,np.array([v[3:6] for v in V])/255)
    V.clear(); F.clear()

def profile(rows,col,n=14,x=0,z=0,rough=0):
    # y, horizontal radius, depth radius, forward displacement, lateral displacement
    off=len(V)
    for j,row in enumerate(rows):
        y,a,b,d,e=(*row,0,0)[:5]
        for i in range(n):
            t=tau*i/n
            r=1+rand(-rough,rough) if rough else 1
            color=shade(col,(.79+.27*j/(len(rows)-1))*(1+.04*cos(3*t)))
            V.append((x+e+a*cos(t)*r,y,z+d+b*sin(t)*r,*color,255))
            if j:
                p=off+j*n+i; q=off+j*n+(i+1)%n
                F.extend([(p-n,p,q),(p-n,q,q-n)])
    a=off; b=len(V)-n
    for i in range(1,n-1): F.extend([(a,a+i,a+i+1),(b,b+i+1,b+i)])
def oval(p,r,c,n=12,h=7,rough=0):
    x,y,z=p; w,v,d=r
    profile([(y+v*sin(t),w*cos(t),d*cos(t)) for t in np.linspace(-1.51,1.51,h)],c,n,x,z,rough)
def beam(p,q,r,c,end=None,n=9):
    a=np.array(p); b=np.array(q); d=b-a; d=d/np.linalg.norm(d)
    u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); u/=np.linalg.norm(u)
    w=np.cross(u,d); start=len(V)
    profile([(0,r,r),(1,end or r,end or r)],c,n)
    for i in range(start,len(V)):
        x,y,z,*rgb=V[i]; V[i]=(*((b if y else a)+u*x+w*z),*rgb)
def box(p,d,c,roll=0):
    start=len(V); x,y,z=p
    for a,b,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
        u=a*d[0]/2; v=b*d[1]/2
        V.append((x+u*cos(roll)-v*sin(roll),y+u*sin(roll)+v*cos(roll),z+k*d[2]/2,*shade(c,.91+b*.09),255))
    for i,j,k,l in [(0,3,2,1),(4,5,6,7),(1,2,6,5),(0,4,7,3),(3,7,6,2),(0,1,5,4)]:
        F.extend([(start+i,start+j,start+k),(start+i,start+k,start+l)])
def band(y,a,b,c,h=.034):
    profile([(y,a*.96,b*.96),(y+h*.3,a,b),(y+h,a,b)],c,18)

# Nela, crane pilot. Root at hips, pivots in metres.
profile([(-.09,.135,.108),(.02,.191,.136),(.15,.128,.097),(.29,.156,.118),(.39,.202,.148,.019),(.46,.22,.115),(.52,.112,.085)],teal,24)
band(-.004,.187,.142,boot,.077);band(.065,.174,.133,gold,.013)
box((0,.037,.141),(.085,.062,.021),brass); box((0,.038,.157),(.04,.04,.012),cyan,pi/4)
beam((.15,.473,.104),(.061,.34,.163),.026,leather)
beam((.061,.34,.163),(-.132,.069,.10),.026,leather)
for s in [-1,1]:
    box((s*.178,.03,.01),(.078,.12,.126),leather,s*.09)
    box((s*.179,.054,.072),(.076,.064,.022),brass)
    beam((s*.16,.42,-.084),(s*.14,.16,-.134),.023,boot)
# Sailcloth pack, compass dial and rolled chart
box((0,.29,-.149),(.295,.35,.15),boot)
box((0,.29,-.207),(.277,.312,.107),leather)
box((0,.367,-.264),(.293,.143,.037),copper)
for s in [-1,1]:
    box((s*.092,.282,-.286),(.025,.19,.014),boot)
    box((s*.092,.27,-.296),(.032,.025,.012),gold)
for z,r,c in [(-.29,.076,gold),(-.298,.062,navy),(-.302,.049,teal)]:
    beam((0,.365,z+.016),(0,.365,z),r,c,n=24)
box((0,.365,-.31),(.018,.09,.01),light,-.57)
beam((-.191,.178,-.273),(.191,.178,-.273),.049,ivory,n=16)
for s in [-1,1]: beam((s*.098,.178,-.273),(s*.13,.178,-.273),.054,brass)
profile([(.435,.176,.142),(.474,.218,.173),(.526,.195,.162),(.568,.133,.119)],ruby,24)
band(.498,.208,.173,gold,.014)
save('Jacket')
profile([(-.045,.067,.067),(.072,.075,.069)],skin)
profile([(.026,.046,.069,.064),(.057,.082,.104,.038),(.108,.113,.119,.022),(.182,.125,.129,.013),(.244,.114,.111),(.286,.082,.087),(.302,.034,.04)],cheek,28)
for s in [-1,1]:
    oval((s*.116,.113,.008),(.023,.043,.028),skin)
    oval((s*.123,.078,.024),(.014,.023,.014),gold)
    oval((s*.049,.139,.135),(.034,.021,.009),ivory)
    oval((s*.046,.14,.143),(.014,.018,.006),teal)
    oval((s*.045,.14,.149),(.008,.013,.003),ink)
    oval((s*.042,.146,.152),(.004,.004,.002),ivory,7)
    beam((s*.019,.17,.142),(s*.082,.182,.119),.008,hair,.005)
    for k in range(3): oval((s*(.062+k*.009),.112+.005*(k%2),.124-.006*k),(.0023,)*3,leather,6,4)
oval((0,.106,.145),(.015,.014,.015),skin)
beam((-.022,.078,.142),(.022,.078,.142),.004,leather)
oval((0,.221,-.036),(.153,.138,.167),hair,24,12)
for i in range(13):
    t=i*tau/13
    x=.122*cos(t); z=-.012+.137*sin(t)
    y=.04+.135*max(0,sin(t))+.015*cos(i*4)
    profile([(y,.006,.007,.02,.023),((y+.293)/2,.055,.048),(.297,.042,.049,-z*.32,-x*.32),(.344,.026,.027,-z*.8,-x*.85)],hair if i%3 else '693241',12,x,z)
oval((.015,.337,-.144),(.118,.115,.12),hair,18,11)
beam((0,.28,-.091),(0,.306,-.122),.096,gold,n=18)
# Pilot goggles
for s in [-1,1]:
    for z,r,c in [(.15,.068,boot),(.161,.059,gold),(.17,.048,teal)]:
        beam((s*.07,.246,z-.057),(s*.07,.246,z),r,c,n=20)
    beam((s*.07-.027,.241,.172),(s*.07,.27,.172),.005,cyan)
box((0,.246,.15),(.057,.021,.027),brass)
save('Head')
profile([(-.423,.065,.069),(-.339,.079,.086),(-.148,.104,.107),(-.032,.104,.11),(.048,.067,.067)],navy,18)
band(-.256,.098,.107,boot,.046);band(-.245,.1,.11,brass,.012)
save('Thigh')
profile([(-.423,.062,.078),(-.295,.07,.084),(-.145,.086,.096),(-.07,.077,.081),(.024,.068,.074)],boot,16)
oval((0,-.013,.044),(.073,.092,.057),brass)
band(-.151,.095,.102,leather,.05);band(-.318,.078,.091,gold,.02)
profile([(-.48,.085,.157,.059),(-.445,.091,.16,.059),(-.404,.086,.151,.059),(-.375,.071,.092,.018),(-.346,.062,.074)],leather,20)
profile([(-.496,.084,.156,.059),(-.461,.091,.166,.059)],ink,18)
save('Boot')
profile([(-.303,.046,.048),(-.21,.061,.071),(-.128,.087,.089),(-.056,.095,.093),(.011,.085,.083),(.049,.05,.05)],teal,18)
band(-.19,.084,.088,gold,.032);band(-.225,.079,.084,ivory,.036)
save('Sleeve')
profile([(-.25,.04,.045),(-.175,.057,.058),(-.063,.068,.066),(.023,.056,.055)],cheek)
band(-.23,.061,.064,boot,.13);band(-.14,.067,.07,brass,.029)
oval((0,-.267,.012),(.053,.081,.06),boot)
for i in range(4): oval((0,-.23-i*.023,.049),(.048,.014,.026),leather,9,5)
save('Glove')
beam((0,-.17,0),(0,.146,0),.026,boot)
box((0,.079,.078),(.092,.113,.329),navy)
beam((0,.083,.16),(0,.083,.48),.046,brass)
for z in [.26,.29,.45,.48]: beam((0,.083,z),(0,.083,z+.017),.053,teal)
box((0,.149,.081),(.052,.031,.129),cyan)
save('Carbine')
beam((0,-.217,0),(0,.368,0),.023,leather)
for s in [-1,1]:
    beam((0,.31,0),(0,.34,s*.14),.058,brass,.044)
    beam((0,.34,s*.14),(0,.27,s*.24),.046,sea,.009)
save('Hook')

for ranged in [0,1]:
    oval((0,0,0),(.47,.37,.45),navy,18,10)
    oval((0,.123,0),(.494,.28,.451),copper if ranged else brass,18)
    for z,r,c in [(.437,.265,brass),(.453,.219,ink),(.472,.134,ruby),(.482,.073,light)]:
        beam((0,0,z-.16),(0,0,z),r,c,n=20)
    for s in [-1,1]:
        beam((s*.33,0,0),(s*.61,.18,0),.098,boot)
        if ranged:
            for i in range(16):
                a=tau*i/16; b=tau*(i+1)/16
                beam((s*.66+.31*cos(a),.18,.31*sin(a)),(s*.66+.31*cos(b),.18,.31*sin(b)),.036,brass)
            beam((s*.66,0,0),(s*.66,.32,0),.109,ruby,.077)
        else:
            for d in [-1,1]:
                beam((s*.42,0,d*.16),(s*.68,-.16,d*.28),.099,leather)
                beam((s*.68,-.16,d*.28),(s*.77,-.59,d*.35),.11,brass,.026)
    save('Wasp' if ranged else 'Crab')
for name,a,h in [('Token',.21,.35),('Heart',.39,.74),('Trade',.43,1.53)]:
    profile([(0,a*.84,a*.84),(.09*h,a,a),(.77*h,a,a),(.85*h,a*.83,a*.83),(h,a*.73,a*.73)],navy,12)
    for t in [.04,.18,.72,.81]:band(t*h,a*1.04,a*1.04,gold if name=='Heart' else brass,h*.052)
    for i in range(6):
        x,z=a*cos(i*pi/3),a*sin(i*pi/3)
        beam((x,h*.22,z),(x,h*.68,z),a*.09,cyan)
    oval((0,h,0),(a*.69,h*.17,a*.69),cyan,16)
    save(name)
for i in range(6):box(((i%3-1)*.34,.46,(i//3-.5)*.49),(.33,.9,.48),rng.choice([leather,'ab5530','9c4a27']))
for s in [-1,1]:
    box((s*.38,.48,0),(.081,1.008,1.068),navy)
    box((0,.46,s*.514),(.95,.098,.052),brass,.74*s)
save('Crate')

# Curved eaves, overlapping courses, oversailing beams and sleeping lofts.
timber='643644'; oak='a25533'; sand='ffdc94'
for idx,(name,shingles,plaster) in enumerate([
    ('Chandlery',['246880','238495','319398','266b88'],ivory),
    ('Inn',['bd4033','e15633','e36932','a83632'],sand),
    ('Forge',['32365e','444773','565781','37486f'],'e9b179')]):
    h=3.45+idx*.33
    box((0,.015,0),(6,.13,5),oak)
    box((0,h/2,2.38),(6,h,.24),plaster)
    box((0,h-.5,-2.38),(2,1,.24),plaster)
    for s in [-1,1]:
        box((s*2,h/2,-2.38),(2,h,.24),plaster)
        box((s*2.88,h/2,0),(.24,h,5),plaster)
        for z in [-2.5,0,2.5]:
            box((s*2.93,h/2,z),(.235,h+.1,.232),timber)
            box((s*2.93,.32,z),(.35,.64,.34),'655467')
        for x in [1,2.85]:
            box((s*x,h/2,-2.49),(.18,h,.23),timber)
        for y in [.24,h-.21]:
            box((s*2,y,-2.5),(2,.195,.18),timber)
            box((s*2.99,y,0),(.17,.18,5),timber)
        box((s*1.95,1.58,-2.526),(1.2,1.29,.125),timber)
        box((s*1.95,1.58,-2.601),(.985,1.06,.044),gold)
        for j in [-1,0,1]:
            box((s*1.95+.49*j,1.58,-2.63),(.045,1.1,.09),oak)
            box((s*1.95,1.58+.49*j,-2.63),(1.02,.051,.07),oak)
        box((s*1.95,.896,-2.71),(1.43,.154,.456),oak)
        for i in range(10):
            oval((s*1.95+rand(-.58,.58),1+rand(0,.15),-2.79),(.116,.127,.109),rng.choice([ruby,gold,teal]),7,4)
        beam((s*2.91,h-1,-2.57),(s*2.11,h-.22,-2.57),.085,timber)
        # taper the gable infill
        for j in range(18):
            u=(j+.5)/18
            a=2.82*(1-u)**1.39
            box((s*3*u,h+a/2,0),(.169,a+.1,4.95),plaster)
        for j in range(8):
            u=(j+.5)/8
            y=h+2.86*(1-u)**1.41
            angle=-s*atan(2.86*1.41/3.62*(1-u)**.41)
            for k in range(10):
                z=(k-4.5)*.636+(.072 if j%2 else 0)
                box((s*u*3.62,y,z),(.76,.19,.63),rng.choice(shingles),angle)
            for z in [-3.23,3.23]:
                box((s*u*3.62,y-.06,z),(.79,.33,.23),timber,angle)
                box((s*u*3.62,y+.066,z*1.033),(.79,.062,.047),brass,angle)
        for z in [-2.55,2.55]:
            box((0,h,z),(6.09,.257,.26),timber)
        box((0,h+.89,0),(.18,1.84,5.21),timber)
    beam((0,h+2.94,-3.39),(0,h+2.94,3.39),.21,brass)
    beam((0,h+1.12,-2.51),(0,h+1.12,-2.75),.646,timber,n=24)
    beam((0,h+1.12,-2.74),(0,h+1.12,-2.8),.491,gold,n=24)
    for a in [-.79,.79]: box((0,h+1.12,-2.845),(1.08,.085,.09),timber,a)
    if idx!=1:
        for i in range(8):
            box((1.83,h+.89+i*.31,1.02),(.72,.3,.75),['815461','a55e55'][i%2])
        box((1.83,h+3.2,1.02),(.96,.3,.92),timber)
    if idx!=2:
        for k in range(9): box(((k-4)*.36,h-.68,-3.08),(.355,.14,1.28),ivory if k%2 else shingles[1])
    else:
        beam((0,2.6,-2.65),(0,2.6,-3.87),.072,timber)
        box((0,2.21,-3.69),(.64,.64,.086),brass,pi/4)
    for s in [-1,1]:
        box((s*1.55,.59,1.81),(1.92,.1,.79),oak)
        for k in [-1,1]:box((s*1.55+k*.79,.303,1.81),(.13,.6,.54),timber)
        oval((s*1.23,.84,1.8),(.18,.22,.18),sea)
    save(name)
# Wind driven pump
profile([(0,2.66,2.66),(1,2.38,2.38),(7.7,1.76,1.76),(8,2,2)],ivory,24)
for y,r in [(.48,2.67),(2.8,2.36),(6.82,2.02),(7.55,2.16)]:
    band(y,r,r,timber,.26)
profile([(7.9,2.56,2.56),(8.2,2.44,2.44),(9.1,1.18,1.18),(10,.56,.56),(11,.06,.06)],teal,24)
for i in range(10):
    t=tau*i/10
    beam((2.44*cos(t),.4,2.44*sin(t)),(1.86*cos(t),7.8,1.86*sin(t)),.1,oak)
oval((0,11,0),(.21,.32,.21),gold)
save('Mill')
for i in range(4):
    a=pi*.5*i
    box((2.48*cos(a),2.48*sin(a),0),(5,.14,.172),timber,a)
    for j in range(8):
        r=1.5+j*.43
        box((r*cos(a)-.51*sin(a),r*sin(a)+.51*cos(a),.04),(.43,1.03,.076),ivory if j<6 else ruby,a)
beam((0,0,-.32),(0,0,.98),.425,brass,n=16)
save('Sails')
for season in range(2):
    colors=[['146853','208852','56ab4e','94bf42'],['a13945','d54834','f27731','ffb540']][season]
    for lod in range(2):
        profile([(-.3,.59,.56),(.51,.32,.36),(1.52,.252,.237,.09,-.17),(2.71,.19,.205,.15,.19),(4.59,.08,.08)],timber,10,rough=.14)
        for i in range(7):
            a=i*2.4; x=1.41*cos(a); z=1.41*sin(a); y=3.21+i*.353
            beam((0,1.7+i*.41,0),(x,y,z),.164,timber,.056,7)
            oval((x,y,z),(1.82,1.071,1.65),colors[1+i//3],8 if lod else 13,5 if lod else 8,.19)
            if not lod:
                for k in range(7):
                    t=tau*k/7
                    oval((x+1.31*cos(t),y+rand(-.47,.72),z+1.21*sin(t)),(.756,.531,.699),rng.choice(colors[1:]),8,5,.24)
        save(['Lime','Maple'][season]+str(lod))
for i in range(4):
    x=rand(-1,1)
    oval((x,.21,rand(-.59,.59)),(.94,rand(.43,1.21),.89),rng.choice(['58617a','8689a2','766f88']),9,6,.22)
save('Rocks')
for i in range(34):
    x=rand(-1.35,1.35); z=rand(-1.35,1.35); h=rand(.18,.53)
    beam((x,-.09,z),(x+.19,h,z+.09),.052,rng.choice(['85be45','4ba750','b2ce47']),.006,4)
    if i%4==0:
        oval((x+.19,h,z+.09),(.084,.064,.086),rng.choice([light,ivory,'bd78fe',gold]),6,4)
save('Meadow')
for i in range(16):
    x=i*.49-3.68; y=4.2-.84*cos(x*.407)
    beam((x-.26,4.2-.84*cos((x-.26)*.407),0),(x+.26,4.2-.84*cos((x+.26)*.407),0),.021,boot)
    profile([(y-.64,.012,.02),(y,.225,.037)],[sea,ruby,gold,ivory][i%4],6,x)
for x in [-4,4]:
    beam((x,-.23,0),(x,4.62,0),.133,timber,.092)
    oval((x,4.64,0),(.14,.213,.14),gold)
save('Flags')
print(len(meshes),'meshes,',sum(len(f) for v,f,c in meshes.values()),'triangles')
