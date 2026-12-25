# Balance of the co-op arena: bots of four skills play it, result per crew size.
# python3 dev/arena_bots.py [RUNS] [MAP]   (no server needed; without MAP: scrapyard)
import os,sys,math,random,statistics
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import arena
from arena import ArenaHub,distance,push_out
def play(job):
    crew,skill,seed,scene=job; rnd=random.Random(seed); h=ArenaHub(clock=lambda:0)
    rid=h.create([(i+1,"B%d"%i) for i in range(crew)],"coop",source="solo" if crew==1 else "search",wait=0,scene=scene); r=h.rooms[rid]
    plan={i+1:(0,0) for i in range(crew)}; seq=0; every={"weak":10,"casual":11,"fair":6,"good":3}[skill]
    while r["status"]=="active":
        seq+=1
        for pid,p in r["players"].items():
            if p["hp"]<=0: h._steer(pid,dict(id=rid,seq=seq,x=0,y=0,attack=False)); continue
            if (seq+pid)%every==0:
                fx=fy=0.0
                foes=sorted(r["enemies"],key=lambda e:distance(e,p))
                for e in foes[:5]:
                    d=max(1,distance(e,p)); reach={"boss":125,"bomber":120}.get(e["kind"],85)
                    if d<reach: w=(reach-d)/reach*2; fx+=(p["x"]-e["x"])/d*w; fy+=(p["y"]-e["y"])/d*w
                if foes:
                    e=foes[0]; d=max(1,distance(e,p))
                    if d>110: fx+=(e["x"]-p["x"])/d*0.7; fy+=(e["y"]-p["y"])/d*0.7
                    fx+=-(p["y"]-e["y"])/d*0.5; fy+=(p["x"]-e["x"])/d*0.5
                if skill!="weak":
                    for m in r["marks"]:
                        d=max(1,math.hypot(p["x"]-m["x"],p["y"]-m["y"]))
                        if d<m["r"]+20: fx+=(p["x"]-m["x"])/d*3+rnd.uniform(-.5,.5); fy+=(p["y"]-m["y"])/d*3+rnd.uniform(-.5,.5)
                    down=[q for q in r["players"].values() if q["hp"]<=0]
                    goal=None
                    if p["hp"]<55:
                        ready=[k for k in r["packs"] if k["kind"]=="repair" and k["cd"]<=0]
                        if ready: goal=min(ready,key=lambda k:distance(k,p)); w=1.6
                    if goal is None and down: goal=down[0]; w=1.0
                    if goal:
                        d=distance(goal,p)
                        if d>35: fx+=(goal["x"]-p["x"])/d*w; fy+=(goal["y"]-p["y"])/d*w
                mx=(480-p["x"])/480; my=(300-p["y"])/300
                fx+=mx**3*1.5; fy+=my**3*1.5
                a={'weak':.8,'casual':.8,'fair':.5,'good':.25}[skill]; fx+=rnd.uniform(-a,a); fy+=rnd.uniform(-a,a)
                n=math.hypot(fx,fy); plan[pid]=(fx/n,fy/n) if n>0.15 else (0,0)
            x,y=plan[pid]
            near=sum(distance(e,p)<160 for e in r["enemies"])
            close=min((distance(e,p) for e in r["enemies"]),default=999)
            use=skill!="weak"
            h._steer(pid,dict(id=rid,seq=seq,x=x,y=y,attack=True,pulse=use and (near>=3 or any(e["kind"]=="boss" for e in r["enemies"]) and near>=1),dash=use and close<45 and p["hp"]<60))
        h.tick()
    return crew,skill,r["success"],r["wave"],r["elapsed"]
if __name__=="__main__":
    n=int(sys.argv[1]) if len(sys.argv)>1 else 40
    scene=sys.argv[2] if len(sys.argv)>2 else "scrapyard"
    jobs=[(c,s,k,scene) for c in (1,2,3,4) for s in ("weak","casual","fair","good") for k in range(n)]
    with ProcessPoolExecutor(4) as pool: out=list(pool.map(play,jobs,chunksize=5))
    for c in (1,2,3,4):
        for s in ("weak","casual","fair","good"):
            rows=[o for o in out if o[:2]==(c,s)]
            print("%d player(s) %-6s wins %3d%%  mean wave %.1f  mean time %3d s" % (c,s,100*sum(o[2] for o in rows)/len(rows),statistics.mean(o[3] for o in rows),statistics.mean(o[4] for o in rows)))
