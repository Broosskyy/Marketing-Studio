#!/usr/bin/env python3
"""Pictures and the list of looks for the server, the admin dashboard and the website.

    python3 tools/site_assets.py          # writes online/looks.json and online/site/img/
    python3 tools/site_assets.py --check  # fails when looks.json no longer matches the game

Everything comes from the game itself (core/cosmetics.gd, ui/localization.gd, art/, store screenshots)."""
import json, math, os, re, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,"online","site","img")

def looks():
    source=open(os.path.join(ROOT,"core","cosmetics.gd"),encoding="utf-8").read()
    words=open(os.path.join(ROOT,"ui","localization.gd"),encoding="utf-8").read()
    result={}
    for line in source.splitlines():
        m=re.match(r'\s*"(\w+)": \{"kind":"(\w+)","art":"(\w*)","name":"([^"]+)","how":"(\w+)"',line)
        if not m: continue
        key,kind,art,name,how=m.groups()
        german=re.search(r'"%s":\s*"([^"]*)"' % re.escape(name),words)
        color=re.search(r'"color":"(#\w+)"',line)
        result[key]={"kind":kind,"art":art,"en":name,"de":german.group(1) if german else name,"how":how}
        if color: result[key]["color"]=color.group(1)
    return result

def write_pictures(items):
    from PIL import Image,ImageDraw,ImageFilter
    os.makedirs(os.path.join(OUT,"looks"),exist_ok=True)
    os.makedirs(os.path.join(OUT,"shots"),exist_ok=True)
    os.makedirs(os.path.join(OUT,"scene"),exist_ok=True)
    def save(picture,name,size,quality=82):
        picture=picture.copy(); picture.thumbnail(size,Image.LANCZOS)
        picture.save(os.path.join(OUT,name),"WEBP",quality=quality,method=6)
    art=lambda *p: Image.open(os.path.join(ROOT,"art",*p)).convert("RGBA")
    for key,item in items.items():
        kind,look=item["kind"],item["art"]
        if kind=="mech":
            path=os.path.join(ROOT,"art","skins",look,"player_mk3.webp")
            picture=Image.open(path).convert("RGBA") if look and os.path.exists(path) else original_mech()
        elif kind=="blast":
            path=os.path.join(ROOT,"art","blasts",look+"_burst.webp")
            picture=Image.open(path).convert("RGBA") if look and os.path.exists(path) else art("world_eater","blast_02.webp")
        else:
            picture=Image.new("RGBA",(320,320))
            glow=Image.new("RGBA",(320,320)); d=ImageDraw.Draw(glow); e=ImageDraw.Draw(picture)
            color=item.get("color","#59e6ff")
            if kind=="beam":
                if look=="rainbow":
                    for i,c in enumerate(["#ff5d5d","#ffb03c","#fff06a","#64e37a","#59b9ff","#b47bff"]): e.line([(30+i*9-22,290+i*9-22),(290+i*9-22,30+i*9-22)],fill=c,width=9)
                else:
                    d.line([(30,290),(290,30)],fill=color,width=58); e.line([(30,290),(290,30)],fill=color,width=26); e.line([(30,290),(290,30)],fill="#ffffff",width=9)
            elif look:
                d.ellipse([50,50,270,270],outline=color,width=34); e.ellipse([58,58,262,262],outline=color,width=10)
                for i in range(6):
                    a=math.tau*i/6; x,y=160+102*math.cos(a),160+102*math.sin(a); e.ellipse([x-13,y-13,x+13,y+13],fill="#ffffff",outline=color,width=5)
            else:
                e.ellipse([70,70,250,250],outline="#6b7f97",width=8); e.line([(98,222),(222,98)],fill="#6b7f97",width=8)
            picture=Image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)),picture)
        save(picture,"looks/%s.webp" % key,(200,200))
    shots=os.path.join(ROOT,"docs","store","screenshots")
    for name in ("01_menu","02_scrapyard","03_magma_boss","04_frost","05_hero","06_skins"):
        for lang in ("de","en"):
            save(Image.open(os.path.join(shots,"%s_%s.png" % (lang,name))).convert("RGB"),"shots/%s_%s.webp" % (lang,name),(440,900),78)
    save(Image.open(os.path.join(ROOT,"art","menu_background.webp")).convert("RGB"),"background.webp",(1400,1400),72)
    save(Image.open(os.path.join(shots,"play_icon_512.png")).convert("RGBA"),"icon.webp",(256,256))
    icon=Image.open(os.path.join(shots,"play_icon_512.png")).convert("RGBA"); icon.thumbnail((64,64),Image.LANCZOS); icon.save(os.path.join(OUT,"favicon.png"))
    share=Image.open(os.path.join(shots,"play_feature_1024x500.png")).convert("RGB"); share.save(os.path.join(OUT,"share.jpg"),quality=84)
    # small scene on the start page: mech stages, things to smash, a boss, the explosion
    sys.path.insert(0,os.path.join(ROOT,"tools"))
    import skin_forge
    for key in ("player_mk1","player_mk2","player_mk3","player_mk4"): save(Image.open(skin_forge.source(key)).convert("RGBA"),"scene/%s.webp" % key,(420,420),84)
    for key in ("tire","hazard_barrel","crate","dumpster","soda","magma_titan"): save(Image.open(skin_forge.source(key)).convert("RGBA"),"scene/%s.webp" % key,(420,420) if key=="magma_titan" else (170,170),84)
    save(art("world_eater","blast_02.webp"),"scene/blast.webp",(260,260),84)

def original_mech():
    from PIL import Image
    sys.path.insert(0,os.path.join(ROOT,"tools"))
    import skin_forge
    return Image.open(skin_forge.source("player_mk3")).convert("RGBA")

if __name__=="__main__":
    items=looks()
    target=os.path.join(ROOT,"online","looks.json")
    text=json.dumps(items,ensure_ascii=False,indent=1)+"\n"
    if "--check" in sys.argv:
        same=os.path.exists(target) and open(target,encoding="utf-8").read()==text
        print("looks.json matches the game" if same else "looks.json is out of date: run python3 tools/site_assets.py")
        sys.exit(0 if same else 1)
    open(target,"w",encoding="utf-8").write(text)
    write_pictures(items)
    print(len(items),"looks written")
