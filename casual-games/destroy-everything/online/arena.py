"""Bounded, authoritative 20 Hz prototype. No local score uploads or ranked rewards."""
import math
import threading
import time

WIDTH, HEIGHT = 960, 600
DT = 0.05
class ArenaError(Exception): pass
class ArenaHub:
    def __init__(self):
        self.lock=threading.RLock()
        self.rooms={}
        self.next_id=1
    def _active(self,pid):
        return next((r for r in self.rooms.values() if r["status"]=="active" and pid in r["players"]),None)
    def active(self,pid):
        with self.lock: return self._active(pid) is not None
    def create(self,members,mode):
        with self.lock:
            if mode not in ("pvp","coop") or not 2<=len(members)<=4 or len({p[0] for p in members})!=len(members): raise ArenaError("Invalid arena roster")
            if len(self.rooms)>=64 or any(self._active(pid) for pid,_ in members): raise ArenaError("Arena unavailable or already active")
            rid=self.next_id
            self.next_id+=1
            players={}
            for i,(pid,name) in enumerate(members):
                angle=i*math.tau/len(members)
                players[pid]={"id":pid,"name":name,"x":480+220*math.cos(angle),"y":300+180*math.sin(angle),"hp":100,"seq":-1,"dx":0,"dy":0,"attack":False,"cd":0,"idle":0,"input_age":0}
            self.rooms[rid]={"id":rid,"mode":mode,"status":"active","elapsed":0,"age":0,"wave":0,"players":players,"enemies":[],"winner":None,"success":False,"spawn":0,"kills":0}
            return rid
    def _room(self,pid):
        return self._active(pid) or next((r for r in reversed(list(self.rooms.values())) if pid in r["players"]),None)
    def snapshot(self,pid):
        with self.lock:
            r=self._room(pid)
            if not r: return {"arena":None}
            return {"arena":{"id":r["id"],"mode":r["mode"],"status":r["status"],"you":pid,"remaining":max(0,math.ceil(90-r["elapsed"])),"wave":r["wave"],"kills":r["kills"],"winner":r["winner"],"success":r["success"],"players":[{k:p[k] for k in ("id","name","x","y","hp","seq")} for p in r["players"].values()],"enemies":[dict(e) for e in r["enemies"]]}}
    def input(self,pid,body):
        with self.lock:
            r=self._active(pid)
            if not r or type(body.get("id")) is not int or body["id"]!=r["id"]: raise ArenaError("No active arena")
            p=r["players"][pid]
            seq,x,y,attack=(body.get(k) for k in ("seq","x","y","attack"))
            if type(seq) is not int or not 0<=seq<=2**53-1 or type(attack) is not bool or any(type(v) not in (int,float) or not -1<=v<=1 for v in (x,y)): raise ArenaError("Invalid input")
            if seq<=p["seq"]: return self.snapshot(pid)
            length=max(1,math.hypot(x,y))
            p.update(seq=seq,dx=x/length,dy=y/length,attack=attack,idle=0,input_age=0)
            return self.snapshot(pid)
    def leave(self,pid):
        with self.lock:
            r=self._active(pid)
            if r: r["players"][pid]["hp"]=0
            return self.snapshot(pid)
    def tick(self):
        with self.lock:
            for rid,r in list(self.rooms.items()):
                if r["status"]!="active":
                    r["age"]+=DT
                    if r["age"]>=120: del self.rooms[rid]
                    continue
                r["elapsed"]+=DT
                ps=list(r["players"].values())
                for p in ps:
                    if p["hp"]<=0: continue
                    p["idle"]+=DT
                    p["input_age"]+=DT
                    if p["idle"]>=20: p["hp"]=0; continue
                    if p["input_age"]>=0.6: p.update(dx=0,dy=0,attack=False)
                    p["x"]=min(WIDTH-18,max(18,p["x"]+p["dx"]*220*DT))
                    p["y"]=min(HEIGHT-18,max(18,p["y"]+p["dy"]*220*DT))
                    p["cd"]=max(0,p["cd"]-DT)
                if r["mode"]=="coop" and r["wave"]<3 and not r["enemies"]:
                    r["wave"]+=1
                    for i in range(3+2*r["wave"]):
                        r["enemies"].append({"x":55 if i%2==0 else WIDTH-55,"y":55+(i*83)%(HEIGHT-110),"hp":30+15*r["wave"],"cd":0})
                hits=[]
                for p in ps:
                    if p["hp"]<=0 or not p["attack"] or p["cd"]>0: continue
                    p["cd"]=0.45
                    targets=r["enemies"] if r["mode"]=="coop" else [q for q in ps if q is not p]
                    near=[q for q in targets if q["hp"]>0 and math.hypot(q["x"]-p["x"],q["y"]-p["y"])<=125]
                    if near: hits.append((min(near,key=lambda q:math.hypot(q["x"]-p["x"],q["y"]-p["y"])),18))
                for q,d in hits: q["hp"]=max(0,q["hp"]-d)
                if r["mode"]=="coop":
                    r["kills"]+=sum(e["hp"]<=0 for e in r["enemies"])
                    r["enemies"]=[e for e in r["enemies"] if e["hp"]>0]
                    for e in r["enemies"]:
                        living=[p for p in ps if p["hp"]>0]
                        if not living: break
                        p=min(living,key=lambda p:math.hypot(p["x"]-e["x"],p["y"]-e["y"]))
                        dx,dy=p["x"]-e["x"],p["y"]-e["y"]
                        d=math.hypot(dx,dy)
                        e["cd"]=max(0,e["cd"]-DT)
                        if d>26:
                            step=min(d-26,(65+15*r["wave"])*DT)
                            e["x"]+=dx/d*step
                            e["y"]+=dy/d*step
                        elif e["cd"]<=0:
                            p["hp"]=max(0,p["hp"]-7)
                            e["cd"]=0.9
                alive=[p for p in ps if p["hp"]>0]
                if r["mode"]=="pvp":
                    if len(alive)<=1 or r["elapsed"]>=90:
                        r["status"]="done"
                        if alive:
                            best=max(p["hp"] for p in alive)
                            leaders=[p for p in alive if p["hp"]==best]
                            if len(leaders)==1: r["winner"]=leaders[0]["id"]
                elif not alive or (r["wave"]==3 and not r["enemies"]) or r["elapsed"]>=90:
                    r["status"]="done"
                    r["success"]=bool(alive and r["wave"]==3 and not r["enemies"])
    def run(self,stop):
        deadline=time.monotonic()
        while not stop.is_set():
            deadline+=DT
            self.tick()
            # Do not simulate unbounded catch-up after a stall.
            if deadline<time.monotonic()-DT*3: deadline=time.monotonic()
            stop.wait(max(0,deadline-time.monotonic()))
