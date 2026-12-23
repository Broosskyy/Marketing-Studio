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
    # Whoever pressed "leave" is out for good: the arena may go on for the others, but it must not pull
    # this player back in or keep them from starting a new one. ("left" is also set after 20 s without
    # any input; those players may come back and see the result.)
    def _member(self,r,pid): return pid in r["players"] and not r["players"][pid]["quit"]
    def _active(self,pid):
        return next((r for r in self.rooms.values() if r["status"]=="active" and self._member(r,pid)),None)
    def active(self,pid):
        with self.lock: return self._active(pid) is not None
    def create(self,members,mode,looks=None):
        with self.lock:
            if mode not in ("pvp","coop","tdm") or (mode=="tdm" and len(members)!=4) or not 2<=len(members)<=4 or len({p[0] for p in members})!=len(members): raise ArenaError("Invalid arena roster")
            if len(self.rooms)>=64 or any(self._active(pid) for pid,_ in members): raise ArenaError("Arena unavailable or already active")
            rid=self.next_id
            self.next_id+=1
            players={}
            for i,(pid,name) in enumerate(members):
                angle=i*math.tau/len(members)
                team=i%2 if mode=="tdm" else 0
                x,y=(180 if team==0 else 780,200+200*(i//2)) if mode=="tdm" else (480+220*math.cos(angle),300+180*math.sin(angle))
                players[pid]={"id":pid,"name":name,"x":x,"y":y,"spawn_x":x,"spawn_y":y,"hp":100,"seq":-1,"dx":0,"dy":0,"attack":False,"pulse":False,"dash":False,"cd":0,"pulse_cd":0,"dash_cd":0,"dash_time":0,"idle":0,"input_age":0,"team":team,"kills":0,"deaths":0,"respawn":0,"left":False,"quit":False,"look":(looks or {}).get(pid,{})}
            self.rooms[rid]={"id":rid,"mode":mode,"status":"active","elapsed":0,"age":0,"wave":0,"players":players,"enemies":[],"winner":None,"success":False,"spawn":0,"kills":0,"team_scores":[0,0],"winner_team":None}
            return rid
    def _room(self,pid):
        return self._active(pid) or next((r for r in reversed(list(self.rooms.values())) if self._member(r,pid)),None)
    def snapshot(self,pid):
        with self.lock:
            r=self._room(pid)
            if not r: return {"arena":None}
            return {"arena":{"id":r["id"],"mode":r["mode"],"status":r["status"],"you":pid,"remaining":max(0,math.ceil(90-r["elapsed"])),"wave":r["wave"],"kills":r["kills"],"winner":r["winner"],"winner_team":r["winner_team"],"team_scores":list(r["team_scores"]),"success":r["success"],"players":[{k:p[k] for k in ("id","name","x","y","hp","seq","team","kills","deaths","respawn","pulse_cd","dash_cd","dash_time","look")} for p in r["players"].values()],"enemies":[dict(e) for e in r["enemies"]]}}
    def input(self,pid,body):
        with self.lock:
            r=self._room(pid)
            if not r or type(body.get("id")) is not int or body["id"]!=r["id"]: raise ArenaError("No active arena")
            if r["status"]!="active": return self.snapshot(pid)
            p=r["players"][pid]
            seq,x,y,attack=(body.get(k) for k in ("seq","x","y","attack"))
            if type(seq) is not int or not 0<=seq<=2**53-1 or type(attack) is not bool or any(type(v) not in (int,float) or not -1<=v<=1 for v in (x,y)): raise ArenaError("Invalid input")
            pulse,dash=body.get("pulse",False),body.get("dash",False)
            if type(pulse) is not bool or type(dash) is not bool: raise ArenaError("Invalid ability input")
            if p["left"] or seq<=p["seq"]: return self.snapshot(pid)
            length=max(1,math.hypot(x,y))
            p.update(seq=seq,dx=x/length,dy=y/length,attack=attack,pulse=pulse,dash=dash,idle=0,input_age=0)
            return self.snapshot(pid)
    def leave(self,pid):
        with self.lock:
            r=self._active(pid)
            if r:
                r["players"][pid].update(hp=0,left=True,quit=True,respawn=0)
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
                    if p["left"]: continue
                    p["idle"]+=DT
                    p["input_age"]+=DT
                    if p["idle"]>=20:
                        p.update(hp=0,left=True,respawn=0)
                        continue
                    if p["input_age"]>=0.6: p.update(dx=0,dy=0,attack=False,pulse=False,dash=False)
                    if p["hp"]<=0:
                        if r["mode"]=="tdm" and p["respawn"]>0:
                            p["respawn"]=max(0,p["respawn"]-DT)
                            if p["respawn"]<=0.000001:
                                p.update(hp=100,x=p["spawn_x"],y=p["spawn_y"],respawn=0,cd=0.5,pulse_cd=3,dash_cd=2,dash_time=0)
                        continue
                    for key in ("cd","pulse_cd","dash_cd","dash_time"):
                        p[key]=max(0,p[key]-DT)
                    if p["dash"] and p["dash_cd"]<=0 and math.hypot(p["dx"],p["dy"])>0:
                        p.update(dash_cd=3.0,dash_time=0.2)
                    speed=480 if p["dash_time"]>0 else 220
                    p["x"]=min(WIDTH-18,max(18,p["x"]+p["dx"]*speed*DT))
                    p["y"]=min(HEIGHT-18,max(18,p["y"]+p["dy"]*speed*DT))
                if r["mode"]=="coop" and r["wave"]<3 and not r["enemies"]:
                    r["wave"]+=1
                    for i in range(3+2*r["wave"]):
                        r["enemies"].append({"x":55 if i%2==0 else WIDTH-55,"y":55+(i*83)%(HEIGHT-110),"hp":30+15*r["wave"],"cd":0})
                hits=[]
                for p in ps:
                    if p["hp"]<=0: continue
                    targets=r["enemies"] if r["mode"]=="coop" else [q for q in ps if q is not p and (r["mode"]!="tdm" or q["team"]!=p["team"])]
                    if p["attack"] and p["cd"]<=0:
                        p["cd"]=0.45
                        near=[q for q in targets if q["hp"]>0 and math.hypot(q["x"]-p["x"],q["y"]-p["y"])<=125]
                        if near: hits.append((p,min(near,key=lambda q:math.hypot(q["x"]-p["x"],q["y"]-p["y"])),18))
                    if p["pulse"] and p["pulse_cd"]<=0:
                        p["pulse_cd"]=7.0
                        hits.extend((p,q,28) for q in targets if q["hp"]>0 and math.hypot(q["x"]-p["x"],q["y"]-p["y"])<=170)
                for attacker,q,d in hits:
                    if q["hp"]<=0: continue
                    q["hp"]=max(0,q["hp"]-d)
                    if q["hp"]==0:
                        attacker["kills"]+=1
                        if "id" in q:
                            q["deaths"]+=1
                            if r["mode"]=="tdm":
                                q["respawn"]=3.0
                                r["team_scores"][attacker["team"]]+=1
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
                elif r["mode"]=="tdm":
                    teams={p["team"] for p in ps if not p["left"]}
                    if len(teams)<2 or max(r["team_scores"])>=10 or r["elapsed"]>=90:
                        r["status"]="done"
                        scores=r["team_scores"]
                        if len(teams)==1: r["winner_team"]=next(iter(teams))
                        elif len(teams)==2 and scores[0]!=scores[1]: r["winner_team"]=int(scores[1]>scores[0])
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
