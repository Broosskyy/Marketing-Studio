# How long does one server step take with many arenas? Four players each, real sockets, 12 seconds.
# python3 dev/arena_load.py ARENAS   (no server needed)
import sys,os,time,threading,random,socket,base64,struct,json,resource
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arena import ArenaHub,MAPS
rooms=int(sys.argv[1]); hub=ArenaHub(); modes=["pvp","tdm","coop"]
import live
stop=threading.Event(); rnd=random.Random(1)
pid=1; members=[]; got={}
for i in range(rooms):
    group=[(pid+k,"Spieler%d"%(pid+k)) for k in range(4)]; pid+=4
    rid=hub.create(group,modes[i%3],{},"lobby",wait=0,scene=list(MAPS)[i//3%len(MAPS)]); members+=[(p,rid) for p,_ in group]
ends=[]
for p,rid in members:
    a,b=socket.socketpair(); link=live.Link(a); link.pid=p; hub.links[p]=link; ends.append((b,p)); got[p]=0
import selectors
sel=selectors.DefaultSelector()
for b,p in ends: b.setblocking(False); sel.register(b,selectors.EVENT_READ,p)
def drain():
    while not stop.is_set():
        for key,_ in sel.select(0.2):
            try: got[key.data]+=len(key.fileobj.recv(65536))
            except BlockingIOError: pass
threading.Thread(target=drain,daemon=True).start()
steps=[]; pushes=[]; seq=0
for t in range(240):
    began=time.perf_counter()
    for p,rid in members:
        if (t+p)%2==0:
            try: hub.steer(p,{"id":rid,"seq":t,"x":rnd.uniform(-1,1),"y":rnd.uniform(-1,1),"attack":True,"pulse":t%60==0,"dash":t%80==0})
            except Exception: pass
    hub.tick(); mid=time.perf_counter(); hub.push(); end=time.perf_counter()
    steps.append(end-began); pushes.append(end-mid)
    time.sleep(max(0,0.05-(end-began)))
stop.set(); steps.sort(); total=sum(got.values())
print("%d arenas, %d players: median %.1f ms, 99%% %.1f ms, worst %.1f ms (budget 50), send part %.1f ms, %.1f KB/s per player" % (rooms,len(members),steps[120]*1000,steps[237]*1000,steps[-1]*1000,sorted(pushes)[120]*1000,total/len(members)/12/1024))
