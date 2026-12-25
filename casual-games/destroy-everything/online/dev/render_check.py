"""Plays Render on this machine: builds what render.yaml says and runs it the way Render does.

  python3 dev/render_check.py          needs Docker; about a minute

As on Render: the same small sizes (half a processor and 512 MB for the server, a tenth and 256 MB for the
database), a front that appends its own addresses, tests of the host without a visitor, and an update where the
new copy starts while the old one still runs. Not covered: Render itself, its certificate, its real front."""
import base64,http.client,json,os,re,socket,struct,subprocess,sys,threading,time

try: import yaml
except ImportError: sys.exit("python3 -m pip install pyyaml")
HERE=os.path.dirname(os.path.abspath(__file__))
TOP=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=HERE,capture_output=True,text=True,check=True).stdout.strip()
NAME="destroy-render-check"
FIGHTS=10               # arenas at once, four players each
WAIT=float(os.getenv("CHECK_OVERLAP","6"))      # seconds both copies run (Render: 60)
failed=[]; began=time.time()

def check(ok,what,more=""):
    print("%s %3d s: %s%s" % ("PASS" if ok else "FAIL",time.time()-began,what," (%s)" % str(more)[-700:] if more!="" else ""),flush=True)
    if not ok: failed.append(what)
    return ok
def docker(*words,ok=True):
    done=subprocess.run(("docker",)+words,capture_output=True,text=True)
    if ok and done.returncode: raise SystemExit("docker %s\n%s%s" % (" ".join(words),done.stdout[-2000:],done.stderr[-3000:]))
    return done.stdout.strip()

plan=yaml.safe_load(open(os.path.join(HERE,"..","render.yaml")))
web,base=plan["services"][0],plan["databases"][0]
size=lambda text: re.fullmatch(r"([\d.]+)c-(\d+)mb",text).groups()

class Front:
    """Render's front: one address for everybody; which copy answers is decided per connection."""
    def __init__(self):
        self.copy=None
        self.door=socket.create_server(("127.0.0.1",0),backlog=200)
        self.port=self.door.getsockname()[1]
        threading.Thread(target=self.run,daemon=True).start()
    def run(self):
        while True:
            line,_=self.door.accept()
            threading.Thread(target=self.carry,args=(line,self.copy),daemon=True).start()
    def carry(self,line,copy):
        try:
            head=b""
            while b"\r\n\r\n" not in head:
                part=line.recv(4096)
                if not part: return
                head+=part
            head,rest=head.split(b"\r\n\r\n",1)
            rows=head.decode().split("\r\n")
            visitor=next((r.split(": ",1)[1] for r in rows if r.startswith("X-Test-Visitor: ")),"203.0.113.7")
            claimed=next((r.split(": ",1)[1] for r in rows if r.lower().startswith("x-forwarded-for: ")),"")
            rows=[r for r in rows if not r.lower().startswith(("cf-connecting-ip:","x-forwarded-for:","x-test-visitor:"))]
            rows+=["CF-Connecting-IP: "+visitor,"X-Forwarded-For: "+", ".join(filter(None,(claimed,visitor,"172.68.1.1","10.201.1.1")))]
            other=socket.create_connection(copy,timeout=10)
            other.settimeout(None)
            other.sendall("\r\n".join(rows).encode()+b"\r\n\r\n"+rest)
            def pump(a,b):
                try:
                    while (data:=a.recv(65536)): b.sendall(data)
                    b.shutdown(socket.SHUT_WR)
                except OSError: pass
            back=threading.Thread(target=pump,args=(other,line),daemon=True)
            back.start(); pump(line,other); back.join(); other.close()
        except OSError: pass
        finally: line.close()
front=Front()

def ask(method,path,body=None,token="",copy=None,**headers):
    line=http.client.HTTPConnection(*(copy or ("127.0.0.1",front.port)),timeout=30)
    if token: headers["Authorization"]="Bearer "+token
    line.request(method,path,None if body is None else json.dumps(body),{k.replace("_","-"):v for k,v in headers.items()})
    answer=line.getresponse(); data=answer.read(); line.close()
    return answer.status,json.loads(data) if data[:1]==b"{" else data

class Player:
    def __init__(self,number):
        self.states=0; self.arena=None; self.closed=None; self.seq=0
        self.at="198.51.%d.%d" % (100+number//200,number%200+1)
        self.token=ask("POST","/register",{"name":"Spieler_%d" % number,"password":"correct-password"},X_Test_Visitor=self.at)[1]["token"]
        self.join()
    def join(self):
        self.closed=None; self.line=socket.create_connection(("127.0.0.1",front.port),timeout=60)
        self.stream=self.line.makefile("rb")
        self.line.sendall(("GET /arena/live HTTP/1.1\r\nHost: x\r\nX-Test-Visitor: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: %s\r\n\r\n" % (self.at,base64.b64encode(os.urandom(16)).decode())).encode())
        self.status=int(self.stream.readline().split()[1])
        while self.stream.readline().strip(): pass
        self.send({"token":self.token})
        self.reader=threading.Thread(target=self.read,args=(self.stream,),daemon=True); self.reader.start()
    def send(self,value):
        data,mask=json.dumps(value).encode(),os.urandom(4)
        self.line.sendall(bytes([0x81])+(bytes([0x80|len(data)]) if len(data)<126 else bytes([0xfe])+struct.pack("!H",len(data)))+mask+bytes(b^mask[i&3] for i,b in enumerate(data)))
    def steer(self):
        if not self.arena or self.arena["status"]!="active": return
        self.seq+=1
        try: self.send({"id":self.arena["id"],"seq":self.seq,"x":0.3 if self.seq//20%2 else -0.3,"y":0,"attack":False})
        except OSError: pass
    def read(self,stream):
        try:
            while True:
                head=stream.read(2)
                if len(head)<2: break
                length=head[1]&127
                if length==126: length=struct.unpack("!H",stream.read(2))[0]
                data=stream.read(length)
                if head[0]&15==8:
                    self.closed=struct.unpack("!H",data[:2])[0]; return
                message=json.loads(data)
                if "arena" in message:
                    self.arena=message["arena"]; self.states+=1
        except (OSError,ValueError): pass
        if self.closed is None: self.closed=0

def start(name):
    """A new copy; it gets visitors once /health answers, as on Render."""
    values={}
    for e in web["envVars"]:
        if "value" in e: values[e["key"]]=str(e["value"])
        elif "fromDatabase" in e: values[e["key"]]="postgresql://%s:check-only@%s-db:5432/%s" % (base["user"],NAME,base["databaseName"])
    cores,memory=size(web["plan"])
    docker("run","-d","--name",name,"--network",NAME,"--cpus",cores,"--memory",memory+"m","--memory-swap",memory+"m","-p","127.0.0.1::"+values["PORT"],*[x for k,v in values.items() for x in ("-e",k+"="+v)],NAME)
    copy=("127.0.0.1",int(docker("port",name,values["PORT"]).split(":")[-1])); asked=time.time()
    while time.time()-asked<60:
        try:
            if ask("GET",web["healthCheckPath"],copy=copy)[0]==200: return copy,time.time()-asked
        except OSError: pass
        time.sleep(0.25)
    raise SystemExit("does not answer\n"+docker("logs",name))
def used(name): return docker("stats","--no-stream","--format","{{.CPUPerc}} {{.MemUsage}}",name)

def main():
    clean()
    check(web["autoDeployTrigger"]=="off" and web["numInstances"]==1,"nothing goes live by itself, one copy")
    check(web["region"]==base["region"]=="frankfurt" and base["ipAllowList"]==[],"Frankfurt, database closed to the internet")
    secrets=[e["key"] for e in web["envVars"] if e.get("sync") is False]
    check(secrets==["GOOGLE_CLIENT_ID","GOOGLE_PLAY_SERVICE_ACCOUNT"],"secrets are only asked for, never written down",secrets)
    docker("network","create",NAME)
    cores,memory=size(base["plan"])
    docker("run","-d","--name",NAME+"-db","--network",NAME,"--cpus",cores,"--memory",memory+"m","--memory-swap",memory+"m","-e","POSTGRES_USER="+base["user"],"-e","POSTGRES_DB="+base["databaseName"],"-e","POSTGRES_PASSWORD=check-only","postgres:%s-alpine" % base["postgresMajorVersion"])
    args=[x for a in ("PIP_INDEX_URL",) if os.getenv(a) for x in ("--build-arg",a+"="+os.environ[a])]
    docker("build","-q","-t",NAME,"-f",os.path.join(TOP,web["dockerfilePath"]),*args,*os.getenv("CHECK_BUILD_ARGS","").split(),os.path.join(TOP,web["dockerContext"]))
    for _ in range(120):
        if subprocess.run(["docker","exec",NAME+"-db","psql","-qh","127.0.0.1","-U",base["user"],"-c","select 1",base["databaseName"]],capture_output=True).returncode==0: break
        time.sleep(0.5)
    old,took=start(NAME+"-1")
    front.copy=old
    check(took<40,"built and started with Render's sizes","%.0f s" % took)
    check(ask("GET","/admin")[0]==200 and ask("GET","/")[0]==200,"website and dashboard are there")

    # Visitors are told apart, whatever they claim.
    claim={"X_Forwarded_For":"127.0.0.1","CF_Connecting_IP":"127.0.0.1"}
    states=[ask("POST","/login",{"name":"x"},X_Test_Visitor="203.0.113.50",**claim)[0] for _ in range(40)]
    check(states.count(429)>=5 and ask("POST","/login",{"name":"x"},X_Test_Visitor="203.0.113.51")[0]==400,"password limit counts per visitor, also with a made-up address",states.count(429))

    # A full evening on half a processor.
    players=[Player(i) for i in range(FIGHTS*4)]
    check(all(p.status==101 for p in players),"%d players connected" % len(players),used(NAME+"-1"))
    memory=used(NAME+"-1").split()[1]
    check(memory.endswith("MiB") and float(memory[:-3])<160,"signing in leaves no memory behind",memory)
    going=[True]
    def drive():
        while going[0]:
            for p in list(players): p.steer()
            time.sleep(0.05)
    threading.Thread(target=drive,daemon=True).start()
    for p in players: ask("POST","/arena/search",{"mode":"pvp"},p.token,X_Test_Visitor=p.at)
    until=time.time()+25
    while time.time()<until and not all(p.arena and p.arena["wait"]==0 for p in players): time.sleep(0.2)
    check(all(p.arena for p in players),"all found an arena",len({p.arena["id"] for p in players if p.arena}))
    before=[p.states for p in players]; now=time.time(); load=used(NAME+"-1"); time.sleep(8)
    rate=sorted((p.states-b)/(time.time()-now) for p,b in zip(players,before))
    check(rate[0]>=17,"everybody gets about 20 states a second","slowest %.1f, middle %.1f; server %s; database %s" % (rate[0],rate[len(rate)//2],load,used(NAME+"-db")))
    slow=sorted((lambda t: (ask("GET","/me",None,players[i%len(players)].token,X_Test_Visitor=players[i%len(players)].at),time.time()-t)[1])(time.time()) for i in range(20))
    check(slow[-2]<1.5,"normal requests stay quick meanwhile","middle %.0f ms, slow %.0f ms" % (slow[10]*1000,slow[-2]*1000))

    # An update in the middle of it.
    looker=Player(900); players.append(looker); time.sleep(0.5)
    room=players[0].arena["id"]
    fighters=[p for p in players if p.arena and p.arena["id"]==room]
    for p in players[:-1]:
        if p not in fighters: ask("POST","/arena/leave",{},p.token,X_Test_Visitor=p.at)
    new,took=start(NAME+"-2")
    time.sleep(2.5)
    check(looker.closed is None,"the new copy alone changes nothing")
    front.copy=new; switched=time.time()
    ask("GET","/me",None,looker.token,X_Test_Visitor=looker.at)
    while looker.closed is None and time.time()-switched<8: time.sleep(0.1)
    check(looker.closed==1012,"idle players are sent to the new copy","%s after %.1f s" % (looker.closed,time.time()-switched))
    looker.join(); time.sleep(1)
    check(looker.closed is None and ask("POST","/arena/solo",{},looker.token,X_Test_Visitor=looker.at)[0]==200,"and can play there at once")
    before=[p.states for p in fighters]; time.sleep(max(1,WAIT-(time.time()-switched)))
    gone=[None]
    def stop():      # Render: SIGTERM, then the set number of seconds
        docker("stop","-t",str(web["maxShutdownDelaySeconds"]),NAME+"-1"); gone[0]=time.time()
    stopping=threading.Thread(target=stop); stopping.start(); time.sleep(3)
    check(gone[0] is None and all(p.closed is None and p.states>b and p.arena["id"]==room for p,b in zip(fighters,before)),"running fights go on in the old copy, also after the signal to stop",[(p.closed,p.arena["status"]) for p in fighters])
    # Everybody but one gives up: the fight ends at once and the result still arrives.
    for p in fighters[1:]: ask("POST","/arena/leave",{},p.token,copy=old,CF_Connecting_IP=p.at)
    stopping.join(120)
    check(gone[0] is not None and fighters[0].arena["status"]=="done","the last fight ends, its result arrives, the old copy stops",fighters[0].arena["status"])
    check(docker("inspect","-f","{{.State.ExitCode}}",NAME+"-1")=="0" and "newer copy" in docker("logs",NAME+"-1"),"it ended in good order")
    check(ask("GET","/me",None,fighters[0].token)[0]==200 and docker("inspect","-f","{{.State.OOMKilled}}",NAME+"-2")=="false","the new copy has all accounts",used(NAME+"-2"))
    going[0]=False

def clean():
    for name in ("-1","-2","-db"): docker("rm","-fv",NAME+name,ok=False)
    docker("network","rm",NAME,ok=False)
try: main()
finally:
    if failed or sys.exc_info()[0]:
        for name in ("-1","-2","-db"): print(name,docker("inspect","-f","{{.State.Status}} exit {{.State.ExitCode}} out of memory: {{.State.OOMKilled}}",NAME+name,ok=False),subprocess.run(["docker","logs","--tail","60",NAME+name],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout)
    clean(); docker("image","rm","-f",NAME,ok=False)
print("Render check: %d failures (%d s)" % (len(failed),time.time()-began))
sys.stdout.flush()
os._exit(1 if failed else 0)
