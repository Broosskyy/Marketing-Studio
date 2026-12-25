"""Live arenas for one to four players. The server moves everybody 20 times a second and decides every hit;
players only send where they steer and which ability they press. Everything here lives in memory. The result
of a fight is handed to the game once (take_finished), which stores points and rewards.

Modes: pvp (everyone against everyone), tdm (2 against 2), coop (together against five waves and a boss)."""
import json
import math
import queue
import random
import threading
import time
import traceback

WIDTH, HEIGHT = 960, 600
DT = 0.05
SPEED, DASH_SPEED, RADIUS = 220, 480, 18
RANGE, PULSE_RANGE = 125, 170
START_WAIT = 3.0
LIMIT = {"pvp":90,"tdm":90,"coop":240}
KNOCKOUTS = {"pvp":8,"tdm":10}
WAVES = 5
MAX_ROOMS = 64
# Round obstacles (x, y, radius). They stop movement, beams and enemy shots.
COVER = ((400,300,38),(560,300,38),(270,170,30),(690,430,30),(270,430,30),(690,170,30))
PACKS = (("repair",480,80,14.0),("repair",480,520,14.0),("power",480,300,20.0))
# The places to fight at. The game gets the plan from here when an arena begins, so a new one needs no update of the
# app: it only has to know the floor and the art names (ui/online_arena_field.gd). Everything is the same seen from
# the left and from the right, because teams start there. Starting points must stay free (checked by a test).
#   snow   circles where players walk slower (a dash does not care), foes half as much
#   belts  x, y, width, height, push to the right, push down (per second)
#   vents  circles that erupt in turn, in pairs: a warning, then damage for everybody, foes included
MAPS = {
    "scrapyard":{"cover":COVER,"art":("fuel_tank","fuel_tank","shipping_crate","shipping_crate","hazard_barrel","hazard_barrel"),"packs":PACKS},
    "magma":{"cover":((480,300,50),(250,300,32),(710,300,32),(480,108,28),(480,492,28)),"art":("engine","coolant","coolant","explosive","explosive"),
        "packs":(("repair",300,120,14.0),("repair",660,480,14.0),("power",300,480,40.0),("power",660,120,40.0)),
        "vents":((365,200,62),(595,400,62),(365,400,62),(595,200,62),(150,300,62),(810,300,62))},
    "frost":{"cover":((320,200,36),(640,400,36),(640,200,36),(320,400,36),(480,300,30),(160,300,26),(800,300,26)),"art":("frost_crystal",)*4+("coolant","frost_crystal","frost_crystal"),
        "packs":(("repair",480,90,16.0),("repair",480,510,16.0),("power",220,110,40.0),("power",740,490,40.0)),
        "snow":((480,110,100),(480,490,100),(235,300,72),(725,300,72))},
    "reactor":{"cover":((380,185,32),(580,415,32),(580,185,32),(380,415,32),(200,300,28),(760,300,28)),"art":("console","console","battery","battery","plasma_battery","plasma_battery"),
        "packs":(("repair",480,90,14.0),("repair",480,510,14.0),("power",480,300,20.0)),
        "belts":((200,55,560,70,110,0),(200,475,560,70,-110,0))},
}
SNOW_PACE = 0.6
VENT_EVERY, VENT_WARNING, VENT_DAMAGE, VENT_HEAT = 3.2, 1.1, 20, 40
SIGNS = 4               # quick signs instead of a chat: fixed words, so nobody has to moderate them
SIGN_PAUSE = 40         # steps between two signs of one player
CORNERS = ((110,110),(850,490),(850,110),(110,490))
TOGETHER = ((480,400),(480,200),(340,300),(620,300))
# kind: life, speed, damage, radius
FOES = {"runner":(44,100,8,16),"swarm":(20,140,5,12),"bomber":(36,92,24,17),"shooter":(50,62,10,18),"boss":(900,50,16,44)}
# What comes per wave for two players; the numbers grow and shrink with the crew. Not all at once: see _waves.
WAVE_FOES = ({"runner":9},{"runner":7,"swarm":9},{"runner":8,"bomber":6},{"shooter":7,"swarm":9,"bomber":4},{"boss":1,"runner":6,"bomber":3})
CREW = (0.55,1.0,1.6,2.35)      # one, two, three, four players: helping each other counts for more than a pair of hands
SEARCH_GONE = 12.0      # nobody asked for this long: the player closed the game
SEARCH_WAIT = 8.0       # two found each other: wait this long for a third and fourth
FULL_LOAD = 0.75        # one step takes this much of its time: no new arenas until it is less
RESTARTING = "The server restarts in a moment, please try again in a few minutes"

class ArenaError(Exception): pass

def push_out(x,y,radius,cover_list=COVER):
    """Keeps a body inside the field and outside the obstacles. Returns x, y and the obstacle that was touched."""
    hit=None
    for cover in cover_list:
        dx,dy=x-cover[0],y-cover[1]
        reach=cover[2]+radius
        if abs(dx)<reach and abs(dy)<reach:
            d=math.hypot(dx,dy)
            if d<reach:
                if d<0.001: dx,dy,d=1.0,0.0,1.0
                x,y,hit=cover[0]+dx/d*reach,cover[1]+dy/d*reach,cover
    return min(WIDTH-radius,max(radius,x)),min(HEIGHT-radius,max(radius,y)),hit

def covered(ax,ay,bx,by,cover_list=COVER):
    """True if an obstacle lies between two points."""
    dx,dy=bx-ax,by-ay
    length=dx*dx+dy*dy
    if length<1: return False
    for cx,cy,r in cover_list:
        t=max(0.0,min(1.0,((cx-ax)*dx+(cy-ay)*dy)/length))
        if math.hypot(ax+t*dx-cx,ay+t*dy-cy)<r-6: return True
    return False

def distance(a,b): return math.hypot(a["x"]-b["x"],a["y"]-b["y"])

def pace(place,x,y):
    return SNOW_PACE if any((x-sx)**2+(y-sy)**2<r*r for sx,sy,r in place.get("snow",())) else 1.0
def push(place,x,y):
    """How far a belt carries whoever stands there, per second."""
    return next(((dx,dy) for bx,by,w,h,dx,dy in place.get("belts",()) if bx<=x<bx+w and by<=y<by+h),(0,0))
def plan(name):
    """The place as the game needs it to draw and to move the own mech."""
    place=MAPS[name]
    return {"floor":name,"cover":[[*c,art] for c,art in zip(place["cover"],place["art"])],"packs":[p[:3] for p in place["packs"]],
        "snow":place.get("snow",()),"belts":place.get("belts",()),"vents":place.get("vents",()),"pace":SNOW_PACE}

class ArenaHub:
    def __init__(self,clock=time.monotonic):
        self.lock=threading.RLock()
        self.clock=clock
        self.rooms={}
        self.next_id=int(time.time())     # goes on rising after a restart: the game ignores arenas older than the one it closed
        self.queue={}
        self.finished=[]
        self.links={}
        self.closing=False      # the server is about to stop: running fights go on, new ones do not start
        self.busy=0.0           # seconds one step takes on average
        self.beat=None          # when the clock last went round
        self.played={}          # who fought where last, for a change of scene

    # ---------- who is where ----------
    # Whoever pressed "leave" is out for good: the arena may go on for the others, but it must not pull
    # this player back in or keep them from starting a new one. ("left" is also set after 20 s without
    # any input; those players may come back and see the result.)
    def _member(self,r,pid): return pid in r["players"] and not r["players"][pid]["quit"]
    def _active(self,pid):
        return next((r for r in self.rooms.values() if r["status"]=="active" and self._member(r,pid)),None)
    def _room(self,pid):
        return self._active(pid) or next((r for r in reversed(list(self.rooms.values())) if self._member(r,pid)),None)
    def active(self,pid):
        with self.lock: return self._active(pid) is not None
    def searching(self,pid):
        with self.lock: return pid in self.queue
    def numbers(self):
        """For the dashboard: how much is going on right now."""
        with self.lock:
            rooms=[r for r in self.rooms.values() if r["status"]=="active"]
            return {"arenas":len(rooms),"players":sum(not p["left"] for r in rooms for p in r["players"].values()),"searching":len(self.queue),"connections":len(self.links),"step_ms":round(self.busy*1000,1),"full_ms":round(DT*1000*FULL_LOAD,1)}
    def running(self):
        with self.lock: return sum(r["status"]=="active" for r in self.rooms.values())
    def silent(self):
        """Seconds since the clock last went round (0 if it was never started)."""
        return 0 if self.beat is None else self.clock()-self.beat
    def close(self):
        """No new arenas from now on. Whoever is searching sees that the search has ended."""
        with self.lock:
            self.closing=True
            self.queue.clear()
    def send_over(self):
        """Another copy of the server has taken over: whoever is not fighting here connects again and lands there.
        A result that has not got through yet still does."""
        with self.lock:
            idle=[]
            for link in self.links.values():
                r=self._room(link.pid)
                if not r or (r["status"]!="active" and r["age"]>=2 and link.told==r["id"]): idle.append(link)
        for link in idle: link.close(1012,"Server moved")
        return len(idle)

    # ---------- start ----------
    def scene(self,pids,wish=None):
        """The place that was asked for, or one that nobody of them had last time."""
        if wish:
            if not isinstance(wish,str) or wish not in MAPS: raise ArenaError("Unknown arena")
            return wish
        with self.lock:
            seen={self.played.get(pid) for pid in pids}
            return random.choice([name for name in MAPS if name not in seen] or list(MAPS))
    def create(self,members,mode,looks=None,source="lobby",wait=START_WAIT,scene="scrapyard"):
        """source: "lobby" (friends), "search" (strangers, counts for the week ranking) or "solo" (co-op alone)."""
        with self.lock:
            least=1 if source=="solo" else 2
            if mode not in LIMIT or (mode=="tdm" and len(members)!=4) or (source=="solo" and mode!="coop") or not least<=len(members)<=4 or len({p[0] for p in members})!=len(members): raise ArenaError("Invalid arena roster")
            if self.closing: raise ArenaError(RESTARTING)
            if self.busy>DT*FULL_LOAD or sum(r["status"]=="active" for r in self.rooms.values())>=MAX_ROOMS or any(self._active(pid) for pid,_ in members): raise ArenaError("Arena unavailable or already active")
            rid=self.next_id
            self.next_id+=1
            players={}
            for i,(pid,name) in enumerate(members):
                team=i%2 if mode=="tdm" else 0
                x,y=(110 if team==0 else 850,200+200*(i//2)) if mode=="tdm" else TOGETHER[i] if mode=="coop" else CORNERS[i]
                players[pid]={"id":pid,"name":name,"x":x,"y":y,"spawn_x":x,"spawn_y":y,"hp":100,"seq":-1,"dx":0,"dy":0,"attack":False,"pulse":False,"dash":False,
                    "tapped":set(),"line":[],"got":-1,"slack":9,"cd":0,"pulse_cd":0,"dash_cd":0,"dash_time":0,"shield":0,"power":0,"idle":0,"input_age":0,"team":team,"kills":0,"deaths":0,
                    "damage":0,"rescues":0,"rescue":0,"respawn":0,"left":False,"quit":False,"signed":-SIGN_PAUSE,"look":(looks or {}).get(pid,{})}
                self.queue.pop(pid,None)
                self._forget(pid)
            if len(self.played)>5000: self.played.clear()
            self.played.update({pid:scene for pid,_ in members})
            place=MAPS[scene]
            self.rooms[rid]={"id":rid,"mode":mode,"map":scene,"place":place,"vent":VENT_EVERY,"vent_turn":0,"source":source,"status":"active","tick":0,"wait":wait,"elapsed":0,"age":0,"wave":0,"pause":0,"reserve":[],"arrive":0,"players":players,
                "enemies":[],"shots":[],"marks":[],"packs":[{"kind":k,"x":x,"y":y,"every":every,"cd":0} for k,x,y,every in place["packs"]],"events":[],"next_event":1,"next_foe":1,
                "winner":None,"success":False,"kills":0,"team_scores":[0,0],"winner_team":None,"result":[]}
            return rid

    # ---------- search for others ----------
    def search(self,pid,name,mode,look,blocks):
        with self.lock:
            if mode not in LIMIT: raise ArenaError("Invalid arena mode")
            if self.closing: raise ArenaError(RESTARTING)
            if self._active(pid): raise ArenaError("Already in an arena")
            now=self.clock()
            old=self.queue.get(pid)
            self.queue[pid]={"id":pid,"name":name,"mode":mode,"look":look,"blocks":set(blocks),"since":old["since"] if old and old["mode"]==mode else now,"seen":now}
            return self.search_view(pid)
    def stop_search(self,pid):
        with self.lock:
            self.queue.pop(pid,None)
            return self.search_view(pid)
    def search_view(self,pid):
        """Own search and how many others are searching. Asking keeps the search alive."""
        with self.lock:
            now=self.clock()
            own=self.queue.get(pid)
            if own: own["seen"]=now
            others={mode:sum(e["mode"]==mode and e["id"]!=pid for e in self.queue.values()) for mode in LIMIT}
            return {"searching":others,"search":{"mode":own["mode"],"seconds":int(now-own["since"]),"need":4 if own["mode"]=="tdm" else 2} if own else None}
    def match_up(self):
        with self.lock:
            now=self.clock()
            for pid in [p for p,e in self.queue.items() if now-e["seen"]>SEARCH_GONE]: del self.queue[pid]
            for mode in LIMIT:
                waiting=sorted((e for e in self.queue.values() if e["mode"]==mode),key=lambda e:e["since"])
                while len(waiting)>=2:
                    group=[waiting.pop(0)]
                    for other in list(waiting):
                        if len(group)<4 and all(other["id"] not in g["blocks"] and g["id"] not in other["blocks"] for g in group):
                            group.append(other)
                    # The clock for "start without a fourth player" runs from the moment the second one came.
                    if len(group)==4 or (mode!="tdm" and len(group)>=2 and now-group[1]["since"]>=SEARCH_WAIT):
                        try: self.create([(g["id"],g["name"]) for g in group],mode,{g["id"]:g["look"] for g in group},"search",scene=self.scene([g["id"] for g in group]))
                        except ArenaError: return
                        waiting=[e for e in waiting if e not in group]

    # ---------- what a player sees and sends ----------
    def _state(self,r,full,recent,place=True):
        players=[]
        for p in r["players"].values():
            shown={k:p[k] for k in ("id","hp","seq","team","kills","deaths","left")}
            for k in ("x","y"): shown[k]=round(p[k],1)
            for k in ("respawn","pulse_cd","dash_cd","dash_time","shield","power","rescue"):
                # The live connection leaves out what is zero: that is most of it, most of the time.
                if full or p[k]>0: shown[k]=round(p[k],2)
            if full: shown.update(name=p["name"],look=p["look"])
            players.append(shown)
        state={"id":r["id"],"mode":r["mode"],"map":r["map"],"source":r["source"],"status":r["status"],"tick":r["tick"],"wait":round(r["wait"],2),"remaining":max(0,math.ceil(LIMIT[r["mode"]]-r["elapsed"])),
            "wave":r["wave"],"waves":WAVES,"kills":r["kills"],"goal":KNOCKOUTS.get(r["mode"],0),"winner":r["winner"],"winner_team":r["winner_team"],"team_scores":list(r["team_scores"]),"success":r["success"],"players":players,
            "enemies":[{"id":e["id"],"kind":e["kind"],"x":round(e["x"],1),"y":round(e["y"],1),"hp":e["hp"],"max":e["max"]} for e in r["enemies"]],
            "shots":[{"id":s["id"],"x":round(s["x"],1),"y":round(s["y"],1)} for s in r["shots"]],
            "marks":[dict({"x":round(m["x"]),"y":round(m["y"]),"r":m["r"],"t":round(m["t"],2)},**({"vent":True} if m.get("vent") else {})) for m in r["marks"]],
            "packs":[pack["cd"]<=0 for pack in r["packs"]],"events":[e for e in r["events"] if e["t"]>r["tick"]-recent]}
        if place: state["place"]=plan(r["map"])
        if r["status"]=="done": state["result"]=r["result"]
        return state
    def snapshot(self,pid):
        with self.lock:
            r=self._room(pid)
            if not r: return {"arena":None}
            return {"arena":dict(self._state(r,True,30),you=pid)}
    def input(self,pid,body):
        with self.lock:
            self._steer(pid,body)
            return self.snapshot(pid)
    def steer(self,pid,body):
        with self.lock: self._steer(pid,body)
    def _steer(self,pid,body):
        r=self._room(pid)
        if not r or type(body.get("id")) is not int or body["id"]!=r["id"]: raise ArenaError("No active arena")
        if r["status"]!="active": return
        p=r["players"][pid]
        seq,x,y,attack=(body.get(k) for k in ("seq","x","y","attack"))
        if type(seq) is not int or not 0<=seq<=2**53-1 or type(attack) is not bool or any(type(v) not in (int,float) or not -1<=v<=1 for v in (x,y)): raise ArenaError("Invalid input")
        pulse,dash=body.get("pulse",False),body.get("dash",False)
        if type(pulse) is not bool or type(dash) is not bool: raise ArenaError("Invalid ability input")
        sign=body.get("sign")
        if sign is not None and (type(sign) is not int or not 0<=sign<SIGNS): raise ArenaError("Invalid sign")
        if p["left"] or seq<=p["got"]: return
        if sign is not None and r["tick"]-p["signed"]>=SIGN_PAUSE:
            p["signed"]=r["tick"]
            self._event(r,"sign",a=pid,w=sign)
        length=max(1,math.hypot(x,y))
        # On a mobile line two messages often arrive together and then none. They wait in line, one per step, so that
        # everybody moves exactly the way their own game already showed it.
        p["line"].append({"seq":seq,"dx":x/length,"dy":y/length,"attack":attack,"pulse":pulse,"dash":dash})
        p.update(got=seq,idle=0,input_age=0)
        while len(p["line"])>4: self._take(p)
    def _take(self,p):
        step=p["line"].pop(0)
        # A short press must not get lost when a step is skipped.
        for key in ("pulse","dash"):
            if step[key]: p["tapped"].add(key)
        p.update(step)
    def _forget(self,pid):
        """Finished arenas of a player are over for good once something new starts or the player left."""
        for r in self.rooms.values():
            if pid in r["players"] and r["status"]!="active": r["players"][pid]["quit"]=True
    def leave(self,pid):
        with self.lock:
            r=self._active(pid)
            if r: r["players"][pid].update(quit=True,hp=0,left=True,respawn=0)
            self._forget(pid)
            return self.snapshot(pid)
    def take_finished(self):
        with self.lock:
            done,self.finished=self.finished,[]
            return done

    # ---------- one step ----------
    def tick(self,keep_going=False):
        """keep_going: an arena with an error is closed, the others go on (used by the running server)."""
        with self.lock:
            for rid,r in list(self.rooms.items()):
                try: self._step(rid,r)
                except Exception:
                    if not keep_going: raise
                    traceback.print_exc()
                    del self.rooms[rid]
    def _step(self,rid,r):
        if r["status"]!="active":
            r["age"]+=DT
            if r["age"]>=120: del self.rooms[rid]
            return
        r["tick"]+=1
        if r["events"] and r["events"][0]["t"]<r["tick"]-40: r["events"]=[e for e in r["events"] if e["t"]>=r["tick"]-40]
        if r["wait"]>0:
            r["wait"]=max(0,round(r["wait"]-DT,3))
            if all(p["left"] for p in r["players"].values()): self._end(r)
            return
        r["elapsed"]+=DT
        self._move(r)
        self._use_packs(r)
        self._marks(r)
        if r["mode"]=="coop": self._waves(r)
        self._fight(r)
        if r["mode"]=="coop":
            self._foes(r)
            self._rescue(r)
        self._judge(r)
    def _event(self,r,kind,**more):
        r["events"].append(dict(more,n=r["next_event"],t=r["tick"],k=kind))
        r["next_event"]+=1
    def _move(self,r):
        for p in r["players"].values():
            if p["left"]: continue
            p["idle"]+=DT
            p["input_age"]+=DT
            if p["idle"]>=20:
                p.update(hp=0,left=True,respawn=0)
                continue
            waiting=len(p["line"])
            if waiting: self._take(p)
            p["slack"]=min(p["slack"],max(0,waiting-1))
            if r["tick"]%40==0:
                # Steps that waited for two seconds without being needed only make the controls slower.
                if p["slack"]>0 and p["line"]: self._take(p)
                p["slack"]=9
            if not waiting and p["input_age"]>=0.6:
                p.update(dx=0,dy=0,attack=False,pulse=False,dash=False)
            if p["hp"]<=0:
                p["tapped"].clear()
                if p["respawn"]>0:
                    p["respawn"]=max(0,p["respawn"]-DT)
                    if p["respawn"]<=0.000001: self._return(r,p)
                continue
            for key in ("cd","pulse_cd","dash_cd","dash_time","shield","power"): p[key]=max(0,p[key]-DT)
            if (p["dash"] or "dash" in p["tapped"]) and p["dash_cd"]<=0 and math.hypot(p["dx"],p["dy"])>0:
                p.update(dash_cd=3.0,dash_time=0.2)
                self._event(r,"dash",a=p["id"])
            p["tapped"].discard("dash")
            speed=DASH_SPEED if p["dash_time"]>0 else SPEED*pace(r["place"],p["x"],p["y"])
            bx,by=push(r["place"],p["x"],p["y"])
            p["x"],p["y"],_=push_out(p["x"]+(p["dx"]*speed+bx)*DT,p["y"]+(p["dy"]*speed+by)*DT,RADIUS,r["place"]["cover"])
    def _return(self,r,p):
        x,y=p["spawn_x"],p["spawn_y"]
        if r["mode"]=="pvp":
            # The corner that is furthest away from everybody who is fighting.
            foes=[q for q in r["players"].values() if q is not p and q["hp"]>0]
            if foes: x,y=max(CORNERS,key=lambda c:min(math.hypot(c[0]-q["x"],c[1]-q["y"]) for q in foes))
        p.update(hp=100,x=x,y=y,respawn=0,cd=0.5,pulse_cd=3,dash_cd=2,dash_time=0,shield=1.5,power=0)
        self._event(r,"back",a=p["id"])
    def _use_packs(self,r):
        for i,pack in enumerate(r["packs"]):
            pack["cd"]=max(0,pack["cd"]-DT)
            if pack["cd"]>0: continue
            for p in r["players"].values():
                if p["hp"]<=0 or distance(p,pack)>40 or (pack["kind"]=="repair" and p["hp"]>=100): continue
                if pack["kind"]=="repair": p["hp"]=min(100,p["hp"]+35)
                else: p["power"]=6.0
                pack["cd"]=pack["every"]
                self._event(r,pack["kind"],a=p["id"],x=pack["x"],y=pack["y"])
                break
    def _targets(self,r,p):
        if r["mode"]=="coop": return [e for e in r["enemies"] if e["hp"]>0]
        return [q for q in r["players"].values() if q is not p and q["hp"]>0 and q["shield"]<=0 and (r["mode"]!="tdm" or q["team"]!=p["team"])]
    def _fight(self,r):
        hits=[]
        for p in r["players"].values():
            if p["hp"]<=0: continue
            strength=(1.5 if p["power"]>0 else 1.0)*(1+0.12*max(0,r["wave"]-1))
            if p["attack"] and p["cd"]<=0:
                near=[q for q in self._targets(r,p) if distance(p,q)<=RANGE+(q["radius"] if "radius" in q else 0) and not covered(p["x"],p["y"],q["x"],q["y"],r["place"]["cover"])]
                if near:
                    p["cd"]=0.45
                    hits.append((p,min(near,key=lambda q:distance(p,q)),round(18*strength),"shot"))
            if (p["pulse"] or "pulse" in p["tapped"]) and p["pulse_cd"]<=0:
                p["pulse_cd"]=7.0
                self._event(r,"pulse",a=p["id"])
                hits.extend((p,q,round(28*strength),"push") for q in self._targets(r,p) if distance(p,q)<=PULSE_RANGE+(q["radius"] if "radius" in q else 0))
            p["tapped"].discard("pulse")
        # Everybody shoots at the same moment: two players can knock each other out.
        for attacker,q,damage,kind in hits:
            if q["hp"]<=0: continue
            damage=min(damage,q["hp"])
            q["hp"]-=damage
            attacker["damage"]+=damage
            self._event(r,kind,a=attacker["id"],v=q["id"],x=round(q["x"]),y=round(q["y"]),d=damage,z=q["hp"]==0)
            if q["hp"]==0:
                attacker["kills"]+=1
                if "name" in q:
                    q.update(deaths=q["deaths"]+1,respawn=3.0)
                    if r["mode"]=="tdm": r["team_scores"][attacker["team"]]+=1
        if r["mode"]=="coop":
            r["kills"]+=sum(e["hp"]<=0 for e in r["enemies"])
            r["enemies"]=[e for e in r["enemies"] if e["hp"]>0]

    # ---------- co-op ----------
    def _spawn(self,r,kind,count):
        life,_speed,_damage,radius=FOES[kind]
        fighters=[p for p in r["players"].values() if p["hp"]>0]
        crew=sum(not p["left"] for p in r["players"].values())
        places=[(40,60),(920,540),(40,540),(920,60),(480,30),(480,570),(30,300),(930,300)]
        free=[c for c in places if all(math.hypot(c[0]-p["x"],c[1]-p["y"])>170 for p in fighters)] or places
        for i in range(count):
            hp=round(life*(0.35+1.35*CREW[max(1,crew)-1]) if kind=="boss" else life*(1+0.12*(r["wave"]-1)))
            x,y=free[(i+r["next_foe"])%len(free)]
            r["enemies"].append({"id":r["next_foe"],"kind":kind,"x":x+(i%3)*9,"y":y+(i%2)*9,"hp":hp,"max":hp,"radius":radius,"cd":1.0 if kind in ("shooter","boss") else 0,"call":6.0})
            r["next_foe"]+=1
    def _waves(self,r):
        # The rest of the wave keeps arriving as long as there is room on the field.
        r["arrive"]=max(0,r["arrive"]-DT)
        crew=max(1,sum(not p["left"] for p in r["players"].values()))
        if r["reserve"] and r["arrive"]<=0 and len(r["enemies"])<3+2*crew:
            self._spawn(r,r["reserve"].pop(0),1)
            r["arrive"]=1.3/crew**0.5
        if r["enemies"] or r["reserve"]: return
        if r["wave"]>0 and r["pause"]<=0 and r["wave"]<WAVES:
            # Wave done: everybody who is still in gets up again.
            r["pause"]=2.5
            r["shots"],r["marks"]=[],[]
            for p in r["players"].values():
                if p["left"]: continue
                if p["hp"]<=0:
                    p.update(hp=50,rescue=0,shield=1.5,dash_time=0)
                    self._event(r,"back",a=p["id"])
                else: p["hp"]=min(100,p["hp"]+20)
        if r["pause"]>0:
            r["pause"]-=DT
            if r["pause"]>0: return
            r["pause"]=0
        if r["wave"]>=WAVES: return
        r["wave"]+=1
        # Evenly mixed: a kind with nine foes comes nine times while one with three comes three times.
        coming=[]
        for kind,count in WAVE_FOES[r["wave"]-1].items():
            total=1 if kind=="boss" else max(1,round(count*CREW[crew-1]))
            coming+=[(-1 if kind=="boss" else (i+0.5)/total,kind) for i in range(total)]
        r["reserve"]=[kind for _,kind in sorted(coming)]
        for kind in r["reserve"][:2+crew]: self._spawn(r,kind,1)
        r["reserve"]=r["reserve"][2+crew:]
        r["arrive"]=1.5
        self._event(r,"wave",w=r["wave"])
    def _hurt(self,r,p,damage):
        if p["hp"]<=0 or p["shield"]>0: return
        damage=min(damage,p["hp"])
        p["hp"]-=damage
        self._event(r,"hurt",v=p["id"],x=round(p["x"]),y=round(p["y"]),d=damage,z=p["hp"]==0)
        if p["hp"]==0: p.update(deaths=p["deaths"]+1,rescue=0,respawn=0 if r["mode"]=="coop" else 3.0)
    def _marks(self,r):
        """Circles on the ground that go off after a moment: attacks of the boss and the vents of the magma forge."""
        vents=r["place"].get("vents")
        if vents:
            r["vent"]-=DT
            if r["vent"]<=0:
                r["vent"]=VENT_EVERY
                for x,y,radius in vents[r["vent_turn"]:r["vent_turn"]+2]: r["marks"].append({"x":x,"y":y,"r":radius,"t":VENT_WARNING,"vent":True})
                r["vent_turn"]=(r["vent_turn"]+2)%len(vents)
        for m in r["marks"]:
            m["t"]-=DT
            if m["t"]>0: continue
            self._event(r,"boom",x=round(m["x"]),y=round(m["y"]),size=m["r"],**({"fire":True} if m.get("vent") else {}))
            for q in r["players"].values():
                if q["hp"]>0 and math.hypot(q["x"]-m["x"],q["y"]-m["y"])<=m["r"]: self._hurt(r,q,VENT_DAMAGE if m.get("vent") else 24)
            if m.get("vent"):
                # Luring foes over a vent pays off. Whoever falls is counted and cleared away in _fight.
                for e in r["enemies"]:
                    if math.hypot(e["x"]-m["x"],e["y"]-m["y"])<=m["r"]+e["radius"]: e["hp"]=max(0,e["hp"]-VENT_HEAT)
        r["marks"]=[m for m in r["marks"] if m["t"]>0]
    def _foes(self,r):
        alive=[p for p in r["players"].values() if p["hp"]>0]
        place,cover=r["place"],r["place"]["cover"]
        for i,e in enumerate(r["enemies"]):
            if not alive: break
            _life,speed,damage,radius=FOES[e["kind"]]
            p=min(alive,key=lambda q:distance(q,e))
            dx,dy=p["x"]-e["x"],p["y"]-e["y"]
            d=max(0.001,math.hypot(dx,dy))
            e["cd"]=max(0,e["cd"]-DT)
            way=1.0
            if e["kind"]=="shooter":
                sees=not covered(e["x"],e["y"],p["x"],p["y"],cover)
                way=1.0 if d>260 or not sees else -0.7 if d<170 else 0.0
                if sees and d<330 and e["cd"]<=0:
                    e["cd"]=2.0
                    r["shots"].append({"id":r["next_foe"],"x":e["x"],"y":e["y"],"dx":dx/d,"dy":dy/d,"life":2.2})
                    r["next_foe"]+=1
            elif d<=radius+RADIUS+6:
                way=0.0
                if e["kind"]=="bomber":
                    e["hp"]=0
                    self._event(r,"boom",x=round(e["x"]),y=round(e["y"]),size=80)
                    for q in alive:
                        if distance(q,e)<=80: self._hurt(r,q,damage)
                elif e["cd"]<=0:
                    e["cd"]=0.9
                    self._hurt(r,p,damage)
            bx,by=push(place,e["x"],e["y"])
            if way or bx or by:
                speed*=(1+pace(place,e["x"],e["y"]))/2     # snow slows foes only half as much
                x,y,wall=push_out(e["x"]+(dx/d*speed*way+bx)*DT,e["y"]+(dy/d*speed*way+by)*DT,radius,cover)
                if wall:
                    # Slide around the obstacle instead of pushing against it.
                    nx,ny=(x-wall[0])/(wall[2]+radius),(y-wall[1])/(wall[2]+radius)
                    side=dx*-ny+dy*nx
                    turn=1 if side>0.05*d or (abs(side)<=0.05*d and e["id"]%2) else -1
                    x,y,_=push_out(x-ny*turn*speed*DT,y+nx*turn*speed*DT,radius,cover)
                e["x"],e["y"]=x,y
            # Not all on one spot.
            for other in r["enemies"][i+1:i+5]:
                gap=(radius+FOES[other["kind"]][3])*0.8
                ox,oy=other["x"]-e["x"],other["y"]-e["y"]
                if abs(ox)<gap and abs(oy)<gap:
                    apart=max(0.5,math.hypot(ox,oy))
                    if apart<gap:
                        other["x"],other["y"],_=push_out(other["x"]+ox/apart*2+0.3,other["y"]+oy/apart*2,FOES[other["kind"]][3],cover)
            if e["kind"]=="boss":
                e["call"]-=DT
                if e["cd"]<=0.001 and all(m.get("vent") for m in r["marks"]) and int(r["elapsed"]/3.5)!=int((r["elapsed"]-DT)/3.5):
                    for q in alive: r["marks"].append({"x":q["x"],"y":q["y"],"r":78,"t":1.1})
                if e["call"]<=0:
                    e["call"]=9.0
                    if len(r["enemies"])<8: self._spawn(r,"swarm",2)
        r["enemies"]=[e for e in r["enemies"] if e["hp"]>0]
        for s in r["shots"]:
            s["life"]-=DT
            x,y=s["x"]+s["dx"]*260*DT,s["y"]+s["dy"]*260*DT
            if covered(s["x"],s["y"],x,y,cover) or not (0<x<WIDTH and 0<y<HEIGHT): s["life"]=0
            s["x"],s["y"]=x,y
            struck=next((q for q in alive if q["hp"]>0 and distance(q,s)<=RADIUS+7),None)
            if struck and s["life"]>0:
                s["life"]=0
                self._hurt(r,struck,FOES["shooter"][2])
        r["shots"]=[s for s in r["shots"] if s["life"]>0]
    def _rescue(self,r):
        """Standing next to a fallen team mate for two and a half seconds gets them back up."""
        for p in r["players"].values():
            if p["hp"]>0 or p["left"]: continue
            helpers=[q for q in r["players"].values() if q["hp"]>0 and distance(p,q)<=64]
            p["rescue"]=min(1,p["rescue"]+DT/2.5*len(helpers)) if helpers else max(0,p["rescue"]-DT/2.5)
            if p["rescue"]>=0.999:
                p.update(hp=45,rescue=0,shield=1.5,dash_time=0)
                for q in helpers: q["rescues"]+=1
                self._event(r,"back",a=p["id"])

    # ---------- end ----------
    def _judge(self,r):
        ps=list(r["players"].values())
        here=[p for p in ps if not p["left"]]
        over=r["elapsed"]>=LIMIT[r["mode"]]
        if r["mode"]=="pvp":
            if len(here)<2 or over or max(p["kills"] for p in ps)>=KNOCKOUTS["pvp"]:
                if len(here)==1: r["winner"]=here[0]["id"]
                elif here:
                    best=max((p["kills"],-p["deaths"]) for p in here)
                    leaders=[p for p in here if (p["kills"],-p["deaths"])==best]
                    if len(leaders)==1: r["winner"]=leaders[0]["id"]
                self._end(r)
        elif r["mode"]=="tdm":
            teams={p["team"] for p in here}
            scores=r["team_scores"]
            if len(teams)<2 or max(scores)>=KNOCKOUTS["tdm"] or over:
                if len(teams)==1: r["winner_team"]=next(iter(teams))
                elif len(teams)==2 and scores[0]!=scores[1]: r["winner_team"]=int(scores[1]>scores[0])
                self._end(r)
        else:
            won=r["wave"]==WAVES and not r["enemies"] and any(p["hp"]>0 for p in ps)
            if won or over or not any(p["hp"]>0 for p in ps):
                r["success"]=won
                self._end(r)
    def _end(self,r):
        r["status"]="done"
        order=sorted(r["players"].values(),key=lambda p:(p["left"],p["id"]!=r["winner"],-p["kills"],p["deaths"],-p["damage"])) if r["mode"]!="coop" else sorted(r["players"].values(),key=lambda p:(p["left"],-p["damage"]))
        if r["mode"]=="tdm": order.sort(key=lambda p:(p["left"],p["team"]!=r["winner_team"]))
        for place,p in enumerate(order,1):
            took_part=not p["left"] and (p["damage"]>0 or p["rescues"]>0)
            if r["mode"]=="pvp": points=10 if p["id"]==r["winner"] else (8,6,4,3)[place-1]
            elif r["mode"]=="tdm": points=10 if p["team"]==r["winner_team"] else 4
            else: points=10 if r["success"] else max(0,r["wave"]-1)
            r["result"].append({"id":p["id"],"name":p["name"],"team":p["team"],"kills":p["kills"],"deaths":p["deaths"],"damage":p["damage"],"rescues":p["rescues"],"left":p["left"],"points":points if took_part and r["source"]=="search" else 0,"took_part":took_part})
        self.finished.append({"id":r["id"],"mode":r["mode"],"source":r["source"],"seconds":r["elapsed"],"wave":r["wave"],"success":r["success"],"players":[dict(row) for row in r["result"]]})

    # ---------- live connections (online/live.py) ----------
    def push(self):
        """Sends every connected player the state of their arena. Names and looks only at first and once a second."""
        with self.lock:
            links=list(self.links.values())
            made={}
            for link in links:
                r=self._room(link.pid)
                new=bool(r) and link.named!=r["id"]     # this player does not know the place yet
                key=(r["id"],new or r["tick"]%20==0 or r["status"]=="done",new) if r else None
                # A finished arena does not change any more: once is enough, but it has to get through.
                news=0 if r and r["status"]!="done" else r["id"] if r else None
                if news!=0 and link.told==news: continue
                if key not in made: made[key]=json.dumps({"arena":self._state(r,key[1],8,new) if r else None},separators=(",",":")).encode()
                if not link.offer(made[key]): continue
                link.told=news
                if key and key[1]: link.named=r["id"]
    def run(self,stop,settle=None):
        """The clock of all arenas. Results are stored beside it: a busy database must not hold up a fight."""
        results=queue.Queue()
        def store():
            while True:
                result=results.get()
                if result is None: return
                try: settle(result)
                except Exception: traceback.print_exc()     # one lost result must not lose the others
        storing=threading.Thread(target=store,daemon=True)
        if settle: storing.start()
        deadline=self.clock()
        turn=0
        while not stop.is_set():
            deadline+=DT
            turn+=1
            began=self.beat=self.clock()
            self.tick(True)
            # An error in here must not stop the clock of all arenas for good.
            for work in (self.push,)+((self.match_up,) if turn%10==0 else ()):
                try: work()
                except Exception: traceback.print_exc()
            self.busy+=(self.clock()-began-self.busy)*0.05
            if settle:
                for result in self.take_finished(): results.put(result)
            # Do not simulate unbounded catch-up after a stall.
            if deadline<self.clock()-DT*3: deadline=self.clock()
            stop.wait(max(0,deadline-self.clock()))
        if settle:
            results.put(None)
            storing.join(10)
