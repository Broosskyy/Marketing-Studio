# Writes tests/arena_places.json: every place of the live arena as the server sends it, and walks across it as the
# server moves a mech. The game's own prediction is tested against these walks (tests/gameplay_checks.gd).
# python3 dev/arena_places.py          (after every change of MAPS or of the movement in arena.py; test_arena.py checks it)
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.dirname(HERE))
import arena
FILE=os.path.join(HERE,"..","..","tests","arena_places.json")
WALKS=((110,110,1,0.35),(110,490,1,-0.35),(480,560,0,-1),(850,300,-1,0),(300,90,0,0),(660,510,0.5,0.1))
def walk(name,x,y,dx,dy):
    hub=arena.ArenaHub(clock=lambda:0)
    rid=hub.create([(1,"A"),(2,"B")],"pvp",wait=0,scene=name)
    room=hub.rooms[rid]
    me,other=room["players"][1],room["players"][2]
    me.update(x=x,y=y)
    room["place"]=dict(room["place"],vents=())     # only the way matters here
    way=[]
    for step in range(60):
        other.update(x=930,y=570,idle=0)
        hub._steer(1,{"id":rid,"seq":step+1,"x":dx,"y":dy,"attack":False})
        hub.tick()
        way.append([round(me["x"],3),round(me["y"],3)])
    return {"from":[x,y],"steer":[dx,dy],"at":way[9::10]}
def content():
    return json.dumps({name:{"place":arena.plan(name),"walks":[walk(name,*w) for w in WALKS]} for name in arena.MAPS},separators=(",",":")).replace('},"','},\n"')+"\n"
if __name__=="__main__":
    with open(FILE,"w") as f: f.write(content())
