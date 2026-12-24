"""Materials. Colours are written as sRGB hex, the renderer works in linear light."""
import numpy as np
from sd import Mat, F, v3

def lin(h):
    """'#rrggbb' or 0..1 triple to linear."""
    c = np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)]) if isinstance(h, str) else np.array(h, float); return np.where(c < .04045, c/12.92, ((c+.055)/1.055)**2.4)
def c3(h, k=1.0): return v3(lin(h)*k)
def _mix(a, b, t): return f'mix({c3(a)},{c3(b)},{t})'

# ---- metal
def metal(col='#b9bcc0', rough=.3, dirt='#2a2622', wear=.6, brushed=0, dents=.0004, scale=1.0, extra=''):
    s = F(scale)
    return Mat(f'let s=q*{s}; let f=fbm(s*11.); let g=fbm(s*47.+3.); M.metal=1.; M.col={c3(col)}*(.72+.42*f); M.rough=clamp({F(rough)}+.22*(f-.5)+.12*(g-.5),.06,1.);'
               f'let e=sst(.12,.5,gC+.25*(g-.5))*{F(wear)}; M.col=mix(M.col,{c3(col)}*1.25+.04,e); M.rough=mix(M.rough,.2,e*.7); let dd=sst(.02,-.35,gC+.3*(f-.45)); M.col=mix(M.col,{c3(dirt)},dd*.8); M.metal=1.-dd*.75; M.rough=mix(M.rough,.8,dd);'
               + ('M.rough+=.12*(n3(s*vec3f(9.,9.,420.))-.5);' if brushed else '')+extra, f'({F(dents)}*(fbm(q*{F(16*scale)})+.35*n3(q*{F(70*scale)})))')
def iron(rough=.5, col='#6d6e72'): return metal(col, rough, '#3a2a20', .7, dents=.0007)
def brass(rough=.3, col='#c49a4a', dirt='#2c3a30'): return metal(col, rough, dirt, .8, dents=.0004)
def bronze(rough=.38, col='#8f5f38', dirt='#35594d'): return metal(col, rough, dirt, .9, dents=.0006)
def gold(rough=.25): return metal('#d9a441', rough, '#4a2f12', .7, dents=.0002)
def mail(col='#8d9096', pitch=230):
    """Chain mail: rows of rings as height and darkness."""
    r = f'(sin(q.x*{F(pitch)}+3.1416*floor(q.z*{F(pitch/3.1416)}))*.5+.5)*abs(sin(q.z*{F(pitch)}))'
    r2 = f'(sin((q.x+q.y*.8)*{F(pitch)}+3.1416*floor(q.z*{F(pitch/3.1416)}))*.5+.5)*abs(sin(q.z*{F(pitch)}))'
    return Mat(f'let r={r2}; let f=fbm(q*9.); M.metal=.9; M.col={c3(col)}*(.12+1.05*r)*(.8+.4*f); M.rough=.42;', f'.0026*{r2}', eps=.0012)
def paint(col, rough=.45, under='#77787a', wear=.5, scale=1.0, col2=None, coat=0, dirt='#2b2620', extra=''):
    """Painted metal or enamel, chipped on edges."""
    s = F(scale); base = c3(col) if col2 is None else _mix(col, col2, 'sst(.4,.6,fbm(q*3.+9.))')
    return Mat(f'let s=q*{s}; let f=fbm(s*12.); let g=fbm(s*60.); M.col={base}*(.86+.28*f); M.rough={F(rough)}+.15*(g-.5); M.coat={F(coat)}; {extra} let e=sst(.18,.34,gC+.5*(g-.5)+.3*(f-.5)); let w=e*{F(min(1, wear*1.5))}; M.col=mix(M.col,{c3(under)},w); M.metal=w; M.coat*=1.-w; let dd=sst(.0,-.4,gC+.35*(f-.5)); M.col=mix(M.col,{c3(dirt)},dd*.6);', f'(.00025*fbm(q*{F(30*scale)}))')
def flat(col, rough=.6, f0=.04, coat=0, metalness=0, sheen=0): return Mat(f'M.col={c3(col)}; M.rough={F(rough)}; M.f0={F(f0)}; M.coat={F(coat)}; M.metal={F(metalness)}; M.sheen={F(sheen)};')
def clay(col='#8d8d8d'): return Mat(f'M.col={c3(col)}; M.rough=.75; M.f0=.03;', eps=.002)

# ---- soft goods
def leather(col='#5a3a24', rough=.5, wear=.6, scale=1.0, dark='#1c120b'):
    s = F(scale); return Mat(f'let s=q*{s}; let f=fbm(s*9.); let g=fbm(s*38.+5.); M.col=mix({c3(col)}*.62,{c3(col)}*1.12,f); let e=sst(.08,.5,gC+.4*(g-.5))*{F(wear)}; M.col=mix(M.col,{c3(col)}*1.9+.03,e*.6); let dd=sst(.05,-.4,gC); M.col=mix(M.col,{c3(dark)},dd*.8); M.rough={F(rough)}+.22*(g-.5)-.08*e; M.f0=.045;', f'(.0011*fbm(q*{F(24*scale)})+.00035*vor(q*{F(260*scale)}).x)')
def cloth(col='#7a6a58', col2=None, weave=900, rough=.9, sheen=.35, scale=1.0, wrinkle=.0, pattern='', dirt=0.0, tl=0.0, th=.006):
    """Woven stuff. pattern: extra WGSL that may change M.col using a (volume attributes), p, q."""
    c = f'let f=fbm(q*{F(7*scale)}); let g=n3(q*{F(55*scale)}); M.col={c3(col)}*(.80+.34*f+.10*(g-.5));'
    if col2: c += f'M.col=mix(M.col,{c3(col2)},sst(.45,.7,f));'
    c += f'M.rough={F(rough)}; M.f0=.02; M.sheen={F(sheen)}; M.col*=mix(1.,.72,sst(.0,-.45,gC)); M.col*=1.+.22*sst(.1,.6,gC); {pattern}'
    if dirt: c += f'M.col=mix(M.col,vec3f(.07,.05,.035),{F(dirt)}*sst(.55,.0,p.z*1.6+.35*(f-.5)));'
    if tl: c += f'M.tl={F(tl)}; M.th={F(th)};'
    return Mat(c, f'(.00022*(sin(q.x*{F(weave)})*sin(q.z*{F(weave)}*.97)+sin(q.y*{F(weave)}))+{F(.0012+wrinkle*.01)}*fbm(q*{F(19*scale)}))', eps=.0012)
def pinstripe(P, col='#25262c', line='#8a867c', amt=.75, k=1., mult=1., w=(.075, .030), **kw):
    """Suit cloth: the stripes run along the nearest limb (angle around its bone), as a tailor would cut it."""
    J = P.jp; S = [(J['pelvis'], J['neck_01'], .15*k, 44)]+[(J[a+'_'+s], J[b+'_'+s], r*k, n) for s in 'rl' for a, b, r, n in (('thigh', 'calf', .080, 22), ('calf', 'foot', .060, 22), ('upperarm', 'lowerarm', .055, 16), ('lowerarm', 'hand', .045, 16))]; c = 'var bd=9.; var bl=0.;'
    for a, b, r, n in S: d = np.asarray(b, float)-np.asarray(a, float); L = np.linalg.norm(d); d = d/L; u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); o_ = np.cross(d, u); c += f'{{let e=p-{v3(a)}; let h=clamp(dot(e,{v3(d)}),0.,{F(L)}); let o=e-{v3(d)}*h; let s=length(o)/{F(r)}; if(s<bd){{bd=s; bl=sst({F(w[0])},{F(w[1])},abs(fract(atan2(dot(e,{v3(u)}),dot(e,{v3(o_)}))*{F(round(n*mult)/6.2831853)})-.5));}}}}'
    return cloth(col, **{**dict(weave=1500, rough=.8), **kw}, pattern=c+f'M.col=mix(M.col,{c3(line)},bl*{F(amt)});')
def knit(col='#8a8272', pitch=90, sheen=.5): return Mat(f'let f=fbm(q*9.); M.col={c3(col)}*(.75+.5*f)*(.75+.25*(sin(q.z*{F(pitch*2)})*.5+.5)); M.rough=.95; M.f0=.02; M.sheen={F(sheen)};', f'(.0016*abs(sin(q.z*{F(pitch)}+.9*abs(sin((q.x+q.y)*{F(pitch*1.2)})))))', eps=.0012)
def _d(comb): return v3(np.array(comb, float)/np.linalg.norm(comb))
def fur(col='#6b5a48', col2='#2e241b', comb=(0, 0, -1), scale=1.0, tip=None, sheen=.6, extra=''):
    """Strands by stretched noise along the comb direction, use with fur_d() as displacement."""
    d = _d(comb); t = c3(tip) if tip else f'{c3(col)}*1.5'
    return Mat(f'let k=q-{d}*dot(q,{d})*.86; let g=n3(k*{F(210*scale)}); let f=fbm(q*{F(8*scale)}); let h=n3(k*{F(70*scale)}+4.); M.col=mix({c3(col2)},{c3(col)},sst(.2,.75,.5*g+.5*h+.25*gC)); M.col=mix(M.col,{t},sst(.05,.5,gC)*.5*g); M.col*=.7+.6*f; M.rough=.62; M.f0=.035; M.sheen={F(sheen)};{extra}', f'(.0026*n3((q-{d}*dot(q,{d})*.9)*{F(260*scale)})+.004*n3((q-{d}*dot(q,{d})*.82)*{F(85*scale)}))', eps=.0008)
def fur_d(comb=(0, 0, -1), scale=1.0):
    """Displacement expression: tufts lying along the comb direction."""
    d = _d(comb); return f'(n3((p-{d}*dot(p,{d})*.72)*{F(62*scale)}+.6*n3(p*{F(20*scale)}))*1.1+n3((p-{d}*dot(p,{d})*.8)*{F(140*scale)})*.5-.7)'

# ---- organic
SKIN = {'fair': '#d9a88c', 'light': '#cf9a78', 'olive': '#b98560', 'tan': '#9c6b4b', 'brown': '#6f4836', 'dark': '#4a3026'}
def skin(tone='light', rough=.48, flush=.2, age=0.0, extra=''):
    """a: lips, brows and lashes, blush, nails from the head and hand volumes (zero elsewhere)."""
    b = SKIN.get(tone, tone); return Mat(f'let f=fbm(p*22.); let g=n3(p*170.); M.col={c3(b)}*(.90+.16*f+.05*(g-.5)); M.col=mix(M.col,M.col*vec3f(1.10,.72,.66),clamp(a.z*{F(flush*1.6)}+.10*f,0.,1.)); M.col=mix(M.col,{c3(b)}*vec3f(.80,.42,.40),clamp(a.x,0.,1.)*.85); M.col=mix(M.col,{c3(b)}*1.18+.03,clamp(a.w,0.,1.)*.5); M.rough={F(rough)}+.12*(g-.5)-.10*a.x-.12*a.w; M.f0=.032; M.sss=.0042; M.ssc=vec3f(1.,.42,.26); M.col*=1.-{F(.15+.3*age)}*sst(.0,-.5,gC);{extra}', f'(.00016*n3(p*620.)+{F(.0002+.0007*age)}*fbm(p*90.))', eps=.0011)
def hair(col='#3a2416', comb=(0, 0, 1), scale=1.0, shine=.35):
    d = _d(comb); return Mat(f'let k=q-{d}*dot(q,{d})*.9; let g=n3(k*{F(320*scale)}); let h=n3(k*{F(90*scale)}+2.); M.col={c3(col)}*(.55+.55*g+.5*h); M.col*=mix(1.,.45,sst(.1,-.5,gC)); M.rough={F(.55-.35*shine)}+.2*g; M.f0=.05; M.sheen=.15;', f'(.0011*n3((q-{d}*dot(q,{d})*.92)*{F(380*scale)})+.0014*n3((q-{d}*dot(q,{d})*.88)*{F(110*scale)}))', eps=.0007)
def strands(col='#3a2416', shine=.4, var=.5):
    """Hair made of real strands (hair.py volumes): colour varies per strand through noise at strand scale."""
    return Mat(f'let g=n3(q*vec3f(260.,260.,40.)); let f=fbm(q*14.); M.col={c3(col)}*(1.-{F(var*.5)}+{F(var)}*g)*(.75+.5*f); M.col*=mix(1.,.35,sst(.1,-.4,gC)); M.rough={F(.52-.3*shine)}; M.f0=.05; M.sheen=.1;', eps=.0009)
def eye(iris='#5a7a8a', white='#ddd5cb', size=1.0, glowc=None):
    """q local to the eyeball, looking along +y, radius about 12 mm times size."""
    k = F(1/size); return Mat(f'let e=q*{k}; let r=length(e.xz); let l=step(0.,e.y); let an=atan2(e.x,e.z); M.col={c3(white)}*(1.-.35*sst(.005,.012,r)); let ir={c3(iris)}*(.55+.9*n3(vec3f(an*9.,r*300.,1.))); M.col=mix(M.col,ir,sst(.0064,.0057,r)*l); M.col=mix(M.col,vec3f(.010),sst(.0028,.0023,r)*l); M.col*=1.-.6*sst(.0009,.0,abs(r-.0062))*l; M.rough=.2; M.coat=1.; M.f0=.04;'+(f'M.emi=vec3f({F(glowc[0])},{F(glowc[1])},{F(glowc[2])})*sst(.0064,.0057,r)*l;' if glowc else ''), eps=.0004)
def bone(col='#d8caa8', dark='#6b5236'): return Mat(f'let f=fbm(q*12.); let g=fbm(q*60.); M.col=mix({c3(col)},{c3(dark)},clamp(.55*sst(.45,.8,f)+sst(.05,-.4,gC),0.,1.)); M.rough=.55+.2*g; M.sss=.002; M.ssc=vec3f(1.,.8,.6);', '(.0008*fbm(q*45.))')
def horn(col='#3a2f28', tip='#b8a888', ring=160): return Mat(f'let f=fbm(q*30.); M.col=mix({c3(col)},{c3(tip)},sst(.2,1.,a.y))*(.7+.6*f); M.rough=.42; M.coat=.2;', f'(.0014*n3(q*vec3f(20.,20.,{F(ring)})))')
def wood(col='#7a5534', dark='#3a2415', ax=2, scale=1.0, rough=.55, coat=0):
    """Grain along the local axis."""
    st = ['vec3f(.12,1.,1.)', 'vec3f(1.,.12,1.)', 'vec3f(1.,1.,.10)'][ax]; return Mat(f'let k=q*{st}*{F(scale)}; let w=fbm(k*16.); let r=sin((w*9.+n3(k*7.)*6.)*3.); let g=n3(k*330.); M.col=mix({c3(dark)},{c3(col)},clamp(.55+.32*r+.35*(g-.5),0.,1.)); M.col=mix(M.col,{c3(dark)}*.5,sst(.0,-.45,gC)*.8); M.col=mix(M.col,{c3(col)}*1.35,sst(.12,.5,gC)*.6); M.rough={F(rough)}+.15*g; M.coat={F(coat)};', f'(.0007*n3(q*{st}*{F(210*scale)})+.0012*fbm(q*{st}*{F(30*scale)}))')
def bark(col='#5b4836', dark='#1f1710', moss=None, scale=1.0): return Mat(f'let f=fbm(q*{F(10*scale)}); let g=fbm(q*vec3f(70.,70.,16.)*{F(scale)}); M.col=mix({c3(dark)},{c3(col)},sst(.25,.7,g+.45*gC)); M.col*=.75+.5*f; M.rough=.88;'+(f'let mo=sst(.5,.64,fbm(p*6.)+.35*n.z-.12); M.col=mix(M.col,{c3(moss)}*(.6+.8*n3(q*180.)),mo*.9); M.sheen=mo*.5;' if moss else ''), f'(.006*fbm(q*vec3f(55.,55.,11.)*{F(scale)})+.0012*n3(q*{F(240*scale)}))')
def leaf(col='#5d7a35', col2='#8c9a3a', tl=.35): return Mat(f'let f=fbm(q*14.); M.col=mix({c3(col)},{c3(col2)},f)*(.8+.4*n3(q*60.)); M.rough=.5; M.tl={F(tl)}; M.th=.004; M.f0=.04;', '(.0006*n3(q*90.))')
def scales(col='#7a5a30', col2='#3a2a18', size=60, belly=None, dirv='q'):
    """Overlapping scales from cell noise."""
    return Mat(f'let c=vor({dirv}*{F(size)}); let f=fbm(q*6.); M.col=mix({c3(col2)},{c3(col)},clamp(sst(.0,.35,c.y-c.x)*.8+.4*(c.z-.5),0.,1.))*(.75+.5*f); M.rough=.42; M.f0=.05; M.coat=.15;'+(f'M.col=mix(M.col,{c3(belly)}*(.75+.4*f),sst(.2,.7,-n.z));' if belly else ''), f'(.0030*sst(.0,.4,vor({dirv}*{F(size)}).y-vor({dirv}*{F(size)}).x))', eps=.001)

# ---- mineral
def stone(col='#8b857b', dark='#4a463f', scale=1.0, moss=None, rough=.86, spots=.5, wear=.5, extra=''):
    s = F(scale); return Mat(f'let s=q*{s}; let f=fbm(s*5.); let g=fbm(s*31.); let h=n3(s*190.); M.col=mix({c3(dark)},{c3(col)},clamp(.25+.75*f+.55*(g-.5),0.,1.)); M.col*=1.-{F(spots*.35)}*step(.80,h); M.col=mix(M.col,{c3(col)}*1.3,sst(.12,.55,gC+.3*(g-.5))*{F(wear)}); M.col=mix(M.col,{c3(dark)}*.45,sst(-.02,-.45,gC)*.85); M.rough={F(rough)};{extra}'+(f'let mo=sst(.52,.62,fbm(p*{F(5*scale)}+3.)+.32*n.z-.10); M.col=mix(M.col,{c3(moss)}*(.55+.9*n3(q*{F(150*scale)})),mo); M.sheen=mo*.6;' if moss else ''), f'(.0035*fbm(q*{F(26*scale)})+.0011*fbm(q*{F(120*scale)}))')
def porcelain(col='#efe9df', crack=0): return Mat(f'let f=fbm(q*6.); M.col={c3(col)}*(.96+.06*f); M.rough=.30; M.coat=.9; M.f0=.04; M.sss=.003; M.ssc=vec3f(1.,.9,.8);'+(f'let c=vor(q*{F(crack)}); let l=sst(.03,.0,c.y-c.x); M.col=mix(M.col,vec3f(.16,.11,.08),l*.8);' if crack else ''), eps=.0008)
def ice(deep='#5aa0b8', scale=1.0):
    """Milky ice: white frost on edges, blue inside through scattering."""
    return Mat(f'let f=fbm(q*{F(9*scale)}); let c=vor(q*{F(11*scale)}); let l=sst(.05,.0,c.y-c.x); M.col=mix({c3(deep)},vec3f(.82,.90,.93),clamp(.35+.5*f+.7*sst(.0,.4,gC)+.35*l,0.,1.)); M.rough=mix(.12,.6,sst(.45,.7,f)); M.f0=.03; M.coat=.6; M.sss=.02; M.ssc=vec3f(.35,.8,1.);', f'(.0012*fbm(q*{F(40*scale)}))')
def water(tint=(.55, .16, .10), rough=.02, amp=.0): return Mat(f'M.col=vec3f(1.); M.rough={F(rough)}; M.abso=vec3f({F(tint[0])},{F(tint[1])},{F(tint[2])});', f'({F(.0006+amp)}*fbm(p*18.))', ior=1.33, eps=.0014)
def glass(tint=(.4, .2, .3), rough=.02, ior=1.5): return Mat(f'M.col=vec3f(1.); M.rough={F(rough)}; M.abso=vec3f({F(tint[0])},{F(tint[1])},{F(tint[2])});', None, ior=ior, eps=.0008)
def lava(crust='#1b1614', hot=(1.0, .23, .03), k=7.0, scale=1.0, seam=.0):
    """Dark slag, glowing in grooves (curvature) and in noise cracks."""
    cr = f'vor(q*{F(9*scale)}+.6*fbm(q*{F(14*scale)}))'
    return Mat(f'let s=q*{F(scale)}; let f=fbm(s*7.); let c={cr}; let l=sst(.10,.0,(c.y-c.x)+.22*(f-.42)); let gr=sst(-.05,-.5,gC+{F(seam)}); let h=clamp(l*.9+gr,0.,1.); M.col={c3(crust)}*(.6+1.*f); M.rough=.8-.25*f; let y=h*h*(.35+.9*n3(s*21.)); M.emi=mix(vec3f({F(hot[0])},{F(hot[1])},{F(hot[2])}),vec3f(1.,.62,.18),y)*y*{F(k)};', f'(.004*fbm(q*{F(28*scale)}))')
def glow(col=(1, .6, .25), k=4.0, base='#ffffff'): return Mat(f'M.col={c3(base)}; M.emi=vec3f({F(col[0])},{F(col[1])},{F(col[2])})*{F(k)};')
def paper(col='#efe6d2', ink='', rough=.8, tl=.35, th=.004, bend=.0005): return Mat(f'let f=fbm(q*18.); let g=n3(q*400.); M.col={c3(col)}*(.93+.08*f+.04*(g-.5)); M.rough={F(rough)}; M.f0=.03; M.tl={F(tl)}; M.th={F(th)}; M.col=mix(M.col,M.col*vec3f(.80,.68,.50),sst(.1,.6,gC)*.35); {ink}', f'(.00012*n3(q*500.)+{F(bend)}*fbm(q*9.))')
def wax(col='#e8dcb8'): return Mat(f'M.col={c3(col)}; M.rough=.4; M.sss=.008; M.ssc=vec3f(1.,.6,.3); M.coat=.2;', '(.0008*fbm(q*30.))')
def soil(col='#4a3524', dark='#1e140c'): return Mat(f'let f=fbm(q*16.); let g=n3(q*140.); M.col=mix({c3(dark)},{c3(col)},f*.8+.4*(g-.3)); M.rough=.95;', '(.006*fbm(q*36.)+.0018*n3(q*160.))')
def grass(col='#5f7d33', dark='#27351a'): return Mat(f'let f=n3(q*vec3f(190.,190.,20.)); M.col=mix({c3(dark)},{c3(col)},f)*(.7+.6*fbm(q*9.)); M.rough=.7; M.sheen=.5; M.tl=.15; M.th=.004;', '(.004*n3(q*vec3f(170.,170.,18.)))')
def rubber(col='#1d1d1f', rough=.6): return flat(col, rough, .04)
def ink(col='#07070a', rough=.35): return Mat(f'M.col={c3(col)}; M.rough={F(rough)}; M.f0=.03;', '(.001*fbm(q*20.))')
