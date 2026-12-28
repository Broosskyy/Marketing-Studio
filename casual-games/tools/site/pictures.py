"""Makes the pictures of both websites from the pictures of the games: python3 tools/site/pictures.py (needs Pillow)"""
import os
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DE=os.path.join(ROOT,"destroy-everything/art/"); OUT=os.path.join(ROOT,"site/")
SPRITES={"wave01/props/prop_":"battery bollard buoy console coolant crate dumpster engine explosive fuel_tank hazard_barrel plasma_battery shipping_crate tires toolbox vending",
 "wave01/buildings/building_":"container_blue container_red crusher shack warehouse workshop","wave01/enemies/enemy_":"bomber mortar runner scout shield_guard swarm",
 "wave01/bosses/boss_":"colossus frost_warden leviathan magma_titan sentinel overlord","world_eater/":"truck heavy"}
FLOORS={"scrapyard":"arena_v060","reactor":"arena_v060","harbor":"arena_v060","frost":"arena_v060","magma":"arena_v062","neon":"arena_v070"}

def main():
    folder=OUT+"destroy-everything/img/"
    for start,names in SPRITES.items():
        for name in names.split():
            picture=Image.open(DE+start+name+".webp").convert("RGBA"); picture=picture.crop(picture.getbbox())
            side=460 if name=="overlord" else 240; picture.thumbnail((side,side),Image.LANCZOS); picture.save(folder+name+".webp",quality=80,method=6)
    run=Image.new("RGBA",(8*260,260))
    for i in range(8): run.paste(Image.open(DE+"world_eater/run_%02d.webp" % i).convert("RGBA").resize((260,260),Image.LANCZOS),(i*260,0))
    run.save(folder+"run.webp",quality=82,method=6)
    for name,where in FLOORS.items(): open(folder+"floor_%s.svg" % name,"w").write(open(DE+where+"/%s_floor.svg" % name).read())
    blocks=Image.open(os.path.join(ROOT,"block-city/art/city/blocks_color.webp")).convert("RGB")
    blocks.resize((640,768),Image.LANCZOS).save(OUT+"block-city/img/blocks.webp",quality=82,method=6)
    blocks.crop((0,0,256,256)).save(OUT+"block-city/img/road.webp",quality=70,method=6)

if __name__=="__main__": main()
