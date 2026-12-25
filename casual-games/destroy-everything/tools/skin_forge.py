#!/usr/bin/env python3
"""Builds the cosmetic skins and explosion sets from the game's own mech art.

    python3 tools/skin_forge.py            # everything into art/skins and art/blasts
    python3 tools/skin_forge.py --sheet x.png   # contact sheet for looking at the result

Each mech picture is split into armour, metal and glowing parts; every skin gives the three its own
colours, a pattern on the armour and (some) a glow around the outline. The shapes stay untouched,
so a skin never changes how big or readable a mech is. No text in the pictures.
Needs Pillow and numpy. The result is deterministic."""
import argparse, functools, json, os, zlib
os.environ.setdefault("OMP_NUM_THREADS","1")  # one thread per process: the skins run side by side
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE = 320
QUALITY = 86
# key in the game -> how to find the painted armour: "yellow", "red", "orange", "purple", "white"
MECHS = {"player_mk1":"yellow","player_mk2":"yellow","player_mk3":"yellow","player_mk4":"yellow",
    "kit_scout":"white","kit_bulwark":"yellow","kit_engineer":"orange","kit_demolisher":"red","kit_reactor":"white","kit_phantom":"purple"}

# a, b: armour colours dark -> light (b is the pattern's second colour); metal: dark -> light;
# glow: visor, reactor and weapon lights; aura: soft glow around the outline.
SKINS = {
    "frost":  {"a":["#12385c","#4a9fd4","#c4ecff","#ffffff"],"b":["#3b7fae","#a9e2fb","#f2fcff","#ffffff"],"metal":["#1b2a3d","#5b7690","#c9dcea"],"glow":"#8ff4ff","pattern":"shards","depth":1.3},
    "nova":   {"a":["#2a0f4f","#8a35d8","#ff7be5","#ffe3ff"],"b":["#4b1a86","#d34bff","#ffc2f3","#ffffff"],"metal":["#1c1533","#4f447a","#a89ed0"],"glow":"#ffe36b","pattern":"stars"},
    "gold":   {"a":["#5a3206","#c98512","#ffdf6e","#fffbe0"],"b":["#8a5208","#f3b52c","#fff0a8","#ffffff"],"metal":["#3a2a12","#8d6c34","#e6cf92"],"glow":"#fff6c8","pattern":"polish","depth":1.25},
    "rust":   {"a":["#3b2015","#8a4a28","#c98050","#e8b98c"],"b":["#22383a","#4d7472","#8db3a8","#c9ddd0"],"metal":["#241f1d","#5e534c","#a59688"],"glow":"#ffb347","pattern":"patches"},
    "jungle": {"a":["#1c2c14","#4b6b2c","#87a350","#c4d592"],"b":["#2b2013","#6b5230","#a88a58","#d6c094"],"metal":["#1a1e18","#4a5146","#98a08e"],"glow":"#b8ff5a","pattern":"camo"},
    "toxic":  {"a":["#10180f","#2c3a2b","#56694f","#9fb394"],"b":["#2c7a12","#6fe02a","#c9ff6a","#f4ffd0"],"metal":["#14170f","#3d4636","#808c74"],"glow":"#a8ff2e","pattern":"cracks","aura":"#7dff2a"},
    "shadow": {"a":["#08090d","#1c2029","#3f4757","#7f8aa0"],"b":["#12141a","#2a303c","#56607a","#97a3bd"],"metal":["#0b0c10","#23262e","#555c6b"],"glow":"#ff2b3d","pattern":"plates","aura":"#ff2b3d"},
    "chrome": {"a":["#1d2733","#8fa3b8","#f4f9ff","#ffffff"],"b":["#3a4a5c","#c3d2e0","#ffffff","#ffffff"],"metal":["#10161f","#46566a","#b3c4d6"],"glow":"#5fd8ff","pattern":"polish","depth":1.35},
    "neon":   {"a":["#070716","#15143a","#2b2a63","#5a58a0"],"b":["#ff2bd6","#ff2bd6","#ff8bea","#ffffff"],"metal":["#090a16","#1f2242","#4b5188"],"glow":"#2bf5ff","pattern":"edges","aura":"#ff2bd6","aura_power":0.95},
    "magma":  {"a":["#0d0706","#24110d","#43201a","#7a4434"],"b":["#d42a05","#ff7a14","#ffd34a","#fffbd0"],"metal":["#0f0908","#33211b","#6f5145"],"glow":"#ffc02e","pattern":"cracks","aura":"#ff5a14","aura_power":0.85},
    "founder":{"a":["#0c0d12","#23262f","#4a4f5e","#8d95a8"],"b":["#6e4208","#dc9a1e","#ffe27a","#fffbe2"],"metal":["#17130c","#5d4a24","#c9a95e"],"glow":"#ffd45a","pattern":"stripes","aura":"#ffc23c"},
    "void":   {"a":["#07051a","#1d1250","#4a2ea6","#a48bff"],"b":["#0b3a5e","#1f9fd0","#8cf0ff","#ffffff"],"metal":["#090714","#211c40","#544c86"],"glow":"#c58bff","pattern":"galaxy","aura":"#7a4bff"},
    "royal":  {"a":["#3d4664","#b9c3dd","#f6f8ff","#ffffff"],"b":["#7a4a08","#e0a326","#ffe79a","#fffdf0"],"metal":["#14204a","#2f4fa8","#8db0ff"],"glow":"#5b9bff","pattern":"trim","depth":1.2,"aura":"#ffd76a"},
    "master": {"a":["#3a0610","#a3142a","#f04a48","#ffc9b0"],"b":["#7a4a08","#e8a526","#ffe58a","#fffdf0"],"metal":["#1a1216","#4e4048","#b9a6a6"],"glow":"#6dffce","pattern":"trim","depth":1.25,"aura":"#ffb347"},
    "crystal":{"a":["#0b2f45","#1597a6","#86f3e4","#ffffff"],"b":["#53209a","#b45cff","#f0c6ff","#ffffff"],"metal":["#15203a","#46618f","#b9cdf0"],"glow":"#ff8ef2","pattern":"shards","depth":1.15,"aura":"#7ff0ff","aura_power":0.7},
    "emerald":{"a":["#02291a","#08794a","#35d68b","#d2ffe6"],"b":["#6e4a08","#e0a92a","#ffe894","#fffdf0"],"metal":["#10120f","#3a3f38","#9fa89a"],"glow":"#fff08a","pattern":"trim","depth":1.3,"aura":"#2fe08c"},
    "solar":  {"a":["#4a0f02","#d8480c","#ffb02e","#fff6cf"],"b":["#6b0f1c","#ff5a2a","#ffe28a","#ffffff"],"metal":["#1b0f1e","#4d3350","#b39ab0"],"glow":"#fffbe0","pattern":"trim","aura":"#ff9a2e","aura_power":0.75},
    "winter": {"a":["#5c0b18","#c4202f","#ff6a5c","#ffe0d6"],"b":["#8fa9c4","#e6f1fb","#ffffff","#ffffff"],"metal":["#12301f","#2f7a4c","#a6e0b4"],"glow":"#ffe9a0","pattern":"stripes"},
    "halloween":{"a":["#5a1c02","#d9630a","#ffa733","#ffe6a8"],"b":["#120a1e","#2c1648","#5b2f8f","#9a6bd1"],"metal":["#0f0b16","#352945","#8674a0"],"glow":"#a6ff3d","pattern":"stripes","aura":"#7a35c9","aura_power":0.6},
    "summer": {"a":["#07424f","#0fa6ad","#5fe9d4","#eafff6"],"b":["#a3264d","#ff6f61","#ffc56b","#fff2cf"],"metal":["#1d2a3a","#5a7890","#d9e8ef"],"glow":"#fff27a","pattern":"stars"},
    "blossom":{"a":["#6b2447","#e07aa8","#ffc9de","#ffffff"],"b":["#8c3a5e","#ffa8c9","#ffeaf3","#ffffff"],"metal":["#2b2030","#6e5670","#cdb6c8"],"glow":"#9dffcf","pattern":"shards","depth":0.95},
}
# Explosions: fire colours dark -> hot, smoke colours dark -> light.
BLASTS = {
    "plasma":   {"fire":["#04235e","#1177ff","#5fe0ff","#ffffff"],"smoke":["#101c33","#3b5a86","#9dbfe6"]},
    "frost":    {"fire":["#2b6f9e","#7fd0f5","#d8f6ff","#ffffff"],"smoke":["#4a6a80","#a9c6d8","#eef9ff"]},
    "fireworks":{"fire":["#a80f4e","#ff3d7f","#ffd84a","#ffffff"],"smoke":["#2b1c3d","#5a4480","#a893cf"]},
    "neon":     {"fire":["#5c0a7a","#ff2bd6","#ff9bf0","#ffffff"],"smoke":["#0b1c3a","#1577a0","#4df3ff"]},
    "void":     {"fire":["#1c0b52","#6a2bff","#c49bff","#ffffff"],"smoke":["#07061a","#221a52","#5b4aa8"]},
    "royal":    {"fire":["#8a4d00","#ffb21f","#fff09a","#ffffff"],"smoke":["#5e5a6e","#b9b6c9","#ffffff"]},
    "crystal":  {"fire":["#5a1fa8","#c46bff","#9ff8ea","#ffffff"],"smoke":["#0d2b40","#2f8fa6","#c0fff4"]},
    "emerald":  {"fire":["#04502f","#17c777","#ffe98a","#ffffff"],"smoke":["#0c1f17","#3a6b52","#a9d8bf"]},
    "magma":    {"fire":["#5e0a02","#f03c0a","#ffb52e","#fffbd8"],"smoke":["#120a09","#3a1c15","#8a4a38"]},
    "chrome":   {"fire":["#3b5570","#9fb8cf","#eaf4ff","#ffffff"],"smoke":["#141c26","#4b5e72","#b9cbdc"]},
    "solar":    {"fire":["#8a1c00","#ff7a14","#ffe66b","#ffffff"],"smoke":["#3a1020","#8a3348","#ffb38a"]},
    "winter":   {"fire":["#9c1026","#f0414e","#ffd9d0","#ffffff"],"smoke":["#1c5236","#5fae7c","#eaffef"]},
    "halloween":{"fire":["#6b1e00","#ff7a12","#ffd06b","#ffffff"],"smoke":["#170a2b","#4a1f80","#9ae04a"]},
    "summer":   {"fire":["#0a6b78","#19c9c0","#fff08a","#ffffff"],"smoke":["#8c2a50","#ff7f6b","#ffd9a0"]},
    "blossom":  {"fire":["#b03a72","#ff8fbd","#ffe0ec","#ffffff"],"smoke":["#3c5a44","#8fc79a","#f0fff2"]},
}

def rgb(text): return np.array([int(text[i:i+2],16) for i in (1,3,5)],float)/255.0

def ramp(colors, t):
    """Colour for every t in 0..1 along the given stops."""
    stops = np.stack([rgb(c) for c in colors]); x = np.linspace(0,1,len(stops))
    return np.stack([np.interp(t,x,stops[:,k]) for k in range(3)],-1)

def hsv(px):
    hi = px.max(-1); lo = px.min(-1); d = hi-lo; safe = np.where(d==0,1,d)
    r,g,b = px[...,0],px[...,1],px[...,2]
    h = np.where(hi==r,((g-b)/safe)%6,np.where(hi==g,(b-r)/safe+2,(r-g)/safe+4))*60
    return h, np.where(hi==0,0,d/np.where(hi==0,1,hi)), hi

def smooth(x, lo, hi):
    t = np.clip((x-lo)/(hi-lo),0,1); return t*t*(3-2*t)

def noise(seed, cells, n=SIZE):
    rng = np.random.default_rng(seed)
    small = Image.fromarray((rng.random((cells,cells))*255).astype("uint8"))
    return np.asarray(small.resize((n,n),Image.BICUBIC),float)/255.0

def voronoi(seed, points, n=SIZE):
    """Distance to the nearest cell border (0 = on the border) and a random value per cell."""
    rng = np.random.default_rng(seed); p = rng.random((points,2))*n; tone = rng.random(points)
    y,x = np.mgrid[0:n,0:n].astype("float32"); first = np.full((n,n),1e9,"float32"); second = first.copy(); cell = np.zeros((n,n),int)
    for i,(a,b) in enumerate(p.astype("float32")):
        d = np.hypot(x-a,y-b); closer = d<first
        second = np.where(closer,first,np.minimum(second,d)); first = np.where(closer,d,first); cell[closer] = i
    return second-first, tone[cell]

def blur(mask, radius):
    return np.asarray(Image.fromarray((np.clip(mask,0,1)*255).astype("uint8")).filter(ImageFilter.GaussianBlur(radius)),float)/255.0

def pattern(kind, armour, ink, seed):
    """Second-colour amount (0..1) and extra light (-1..1) for the armour."""
    y,x = np.mgrid[0:SIZE,0:SIZE]/float(SIZE); extra = np.zeros((SIZE,SIZE))
    if kind=="camo":
        n = noise(seed,11)*0.65+noise(seed+1,22)*0.35
        return smooth(n,0.49,0.53), np.where(noise(seed+2,13)>0.62,-0.16,0.0)
    if kind=="patches":
        n = noise(seed,9)*0.5+noise(seed+1,26)*0.3+noise(seed+2,60)*0.2
        return smooth(n,0.52,0.58), (noise(seed+3,70)-0.5)*0.22
    if kind=="shards":
        edge,tone = voronoi(seed,110); return np.maximum(smooth(3.0-edge,0,2.5)*0.9,(tone>0.62)*0.75), (tone-0.5)*0.22
    if kind=="cracks":
        edge,_ = voronoi(seed,75); wide = 2.2+3.2*noise(seed+1,12)
        return smooth(wide-edge,0,1.6), extra
    if kind=="stars":
        rng = np.random.default_rng(seed); sky = np.zeros((SIZE,SIZE))
        for px,py in (rng.random((150,2))*SIZE).astype(int): sky[max(0,py-1):py+1,max(0,px-1):px+1] = 1
        return np.clip(smooth(y+noise(seed,7)*0.35,0.45,0.95),0,1), blur(sky,0.6)*1.5
    if kind=="galaxy":
        n = noise(seed,6)*0.6+noise(seed+1,15)*0.4; rng = np.random.default_rng(seed); sky = np.zeros((SIZE,SIZE))
        for px,py in (rng.random((190,2))*SIZE).astype(int): sky[py:py+2,px:px+2] = 1
        return smooth(n,0.52,0.72)*0.8, blur(sky,0.5)*1.5
    if kind=="polish":
        return smooth(np.sin((x*0.8+y)*34)+noise(seed,8)-0.5,0.55,0.95), 0.13*np.sin((x*0.6+y)*21)
    if kind=="stripes":
        return smooth(np.abs(((x+y*0.8)*7.0)%1.0-0.5),0.30,0.33), extra
    if kind=="plates":
        edge,tone = voronoi(seed,45); return (tone>0.5)*1.0, -smooth(1.6-edge,0,1.2)*0.35
    if kind in ("edges","trim"):
        # a bright line along the border of every armour plate
        plate = Image.fromarray(((armour>0.5)&(ink>0.5)).astype("uint8")*255).filter(ImageFilter.MedianFilter(3))
        inner = np.asarray(plate.filter(ImageFilter.MinFilter(7 if kind=="edges" else 9)),float)/255.0
        rim = blur(np.asarray(plate,float)/255.0*(1-inner),0.5)
        return np.clip(rim*1.15,0,1), extra
    raise ValueError(kind)

def load(path, size=SIZE):
    im = Image.open(path).convert("RGBA").resize((size,size),Image.LANCZOS)
    a = np.asarray(im,float)/255.0; return a[...,:3], a[...,3]

def split(px, paint):
    """Soft masks for glowing parts and painted armour; the rest is metal."""
    h,s,v = hsv(px)
    cyan = ((h>165)&(h<205)&(s>0.38)&(v>0.55))*1.0
    hot = blur((((h<33)&(s>0.6)&(v>0.72))|((h<36)&(s>0.8)&(v>0.95)))*1.0,0.8)
    white = paint=="white"
    if paint=="yellow":
        armour = ((h>26)&(h<62)&(s>0.42))*1.0; near = smooth(blur(hot,3.0),0.12,0.32)*((h<62)&(v>0.72)); glow = np.maximum(cyan,np.maximum(smooth(hot,0.35,0.6),near))
    elif paint=="orange":
        armour = (((h>14)&(h<44)&(s>0.45))|((s<0.16)&(v>0.72)))*1.0; glow = cyan
    elif paint=="red":
        armour = (((h<14)|(h>345))&(s>0.42))*1.0; glow = ((h>14)&(h<62)&(s>0.55)&(v>0.75))*1.0
    elif paint=="purple":
        armour = ((h>255)&(h<315)&(s>0.18))*1.0; glow = ((h>285)&(h<330)&(s>0.45)&(v>0.82))*1.0
    else:
        armour = (((s<0.24)&(v>0.47))|((h>205)&(h<240)&(s>0.35)&(v>0.35)))*1.0; glow = cyan
    glow = blur(glow,0.7); armour = blur(armour,0.6)*(1-glow)
    return armour, glow, (0.92 if white else 1.0)

def forge(key, skin):
    px,alpha = load(source(key)); armour,glow,top = split(px,MECHS[key]); look = SKINS[skin]
    light = np.clip((px@np.array([0.30,0.55,0.15])*0.55+px.max(-1)*0.45)/top,0,1)
    seed = zlib.crc32((key+skin).encode())%100000
    # Armour uses its own full light range, so dark paint (phantom) works as well as bright paint.
    inside = light[(armour>0.6)&(alpha>0.6)]; lo,hi = np.percentile(inside,[4,99.5]) if inside.size else (0,1)
    even = np.clip((light-lo)/max(0.05,hi-lo),0,1)
    # Half linear, half ranked: bright paint keeps its shading instead of turning into one flat white.
    ranked = np.searchsorted(np.sort(inside),light)/max(1,inside.size)
    t = np.clip(even*0.45+ranked*0.55,0,1)**look.get("depth",1.0)
    ink = smooth(light,0.06,0.24); second,extra = pattern(look["pattern"],armour,ink,seed)
    t2 = np.clip(t*0.92+0.04+extra,0,1); second = np.clip(second,0,1)[...,None]
    paint = ramp(look["a"],t2)*(1-second)+ramp(look["b"],np.clip(t2*0.75+0.25,0,1))*second
    metal = ramp(look["metal"],smooth(light,0.05,0.92))
    lamp = rgb(look["glow"]); shine = smooth(light,0.45,1.0)[...,None]
    lit = lamp*(1-shine*0.65)+shine*0.65
    out = metal*(1-armour[...,None])+paint*armour[...,None]
    out = out*(1-glow[...,None])+lit*glow[...,None]
    # Keep the black outlines of the drawing.
    ink = ink[...,None]; out = out*ink+px*0.6*(1-ink)
    # Lights shine on the parts around them.
    out = np.clip(out+blur(glow,6)[...,None]*lamp*0.42,0,1)
    if look.get("aura"):
        halo = np.clip(blur(alpha,7)*1.1,0,1)*look.get("aura_power",0.6)*(1-alpha)
        edge = min(SIZE//12,24); y,x = np.mgrid[0:SIZE,0:SIZE]
        halo *= smooth(np.minimum(np.minimum(x,y),SIZE-1-np.maximum(x,y)),0,edge)
        total = alpha+halo; mix = (alpha/np.where(total==0,1,total))[...,None]
        out = out*mix+rgb(look["aura"])*(1-mix); alpha = total
    return image(out,alpha)

def image(px, alpha):
    return Image.fromarray((np.clip(np.dstack([px,alpha]),0,1)*255+0.5).astype("uint8"),"RGBA")

def recolour_blast(path, look, size):
    px,alpha = load(path,size); h,s,v = hsv(px); heat = blur((((h<62)|(h>340))&(s>0.38))*smooth(v,0.25,0.6),0.7)[...,None]
    fire = ramp(look["fire"],smooth(px@np.array([0.35,0.5,0.15]),0.08,0.95)); smoke = ramp(look["smoke"],smooth(v,0.1,0.8))
    return image(fire*heat+smoke*(1-heat),alpha)

@functools.lru_cache(1)
def entries():
    with open(os.path.join(ROOT,"art/asset_manifest.gd"),encoding="utf-8") as f:
        return json.loads(next(line[2:] for line in f if line.startswith("# {")))

def source(key): return os.path.join(ROOT,entries()[key]["path"].replace("res://",""))

def save(im, *parts):
    path = os.path.join(ROOT,"art",*parts); os.makedirs(os.path.dirname(path),exist_ok=True)
    im.save(path,"WEBP",quality=QUALITY,method=4); return os.path.getsize(path)

def build_skin(skin): return sum(save(forge(key,skin),"skins",skin,key+".webp") for key in MECHS)

def build_blast(name):
    # 12 frames in one 4x3 picture, plus one big burst for rockets and kills.
    strip = Image.new("RGBA",(4*160,3*160))
    for i in range(12):
        frame = recolour_blast(os.path.join(ROOT,"art/world_eater/blast_%02d.webp" % i),BLASTS[name],160)
        strip.paste(frame,((i%4)*160,(i//4)*160))
    return save(strip,"blasts",name+"_frames.webp")+save(recolour_blast(source("explosion_large"),BLASTS[name],256),"blasts",name+"_burst.webp")

def sheet(path):
    tile = 150; page = Image.new("RGB",(tile*len(MECHS),tile*(len(SKINS)+1)),(52,62,82))
    for col,key in enumerate(MECHS):
        rows = [Image.open(source(key)).convert("RGBA")]+[Image.open(os.path.join(ROOT,"art/skins",s,key+".webp")).convert("RGBA") for s in SKINS]
        for row,im in enumerate(rows):
            im = im.resize((tile,tile),Image.LANCZOS); page.paste(im,(col*tile,row*tile),im)
    page.save(path)

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--sheet"); parser.add_argument("--only"); args = parser.parse_args()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as pool:
        total = sum(pool.map(build_skin,[s for s in SKINS if not args.only or s in args.only.split(",")]))+sum(pool.map(build_blast,[b for b in BLASTS if not args.only or b in args.only.split(",")]))
    print("written: %.2f MB" % (total/1e6))
    if args.sheet: sheet(args.sheet)
