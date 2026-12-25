"""Starts the whole server package on this machine and tries everything a person would do with it.

  python3 host/check.py            needs Docker, uses its own project, folder and ports; takes about two minutes

A real certificate is the one thing it cannot try: Caddy signs the address "localhost" itself here."""
import base64,http.client,json,os,re,shutil,signal,socket,ssl,struct,subprocess,sys,tempfile,threading,time

HERE=os.path.dirname(os.path.abspath(__file__))
PROJECT="destroy-check"
HTTP,HTTPS,INNER=8480,8443,8481
failed=[]
began=time.time()

def check(ok,what,more=""):
    print("%s %3d s: %s%s" % ("PASS" if ok else "FAIL",time.time()-began,what," ("+str(more)[-900:]+")" if more!="" and not (ok and len(str(more))>60) else ""),flush=True)
    if not ok: failed.append(what)
    return ok

def run(*command,cwd=None,ok=True,say=""):
    done=subprocess.run(command,cwd=cwd,input=say,capture_output=True,text=True,env=dict(os.environ,DE_PROJECT=PROJECT,GIT_CONFIG_COUNT="2",GIT_CONFIG_KEY_0="user.name",GIT_CONFIG_VALUE_0="check",GIT_CONFIG_KEY_1="user.email",GIT_CONFIG_VALUE_1="check@localhost"))
    if ok and done.returncode: raise SystemExit("%s\n%s%s" % (" ".join(command),done.stdout[-3000:],done.stderr[-3000:]))
    return done

folder=tempfile.mkdtemp(prefix="destroy-check-")
origin,home=os.path.join(folder,"origin"),os.path.join(folder,"server","online","host")

def tool(*words,ok=True,say=""): return run("./server.sh",*words,cwd=home,ok=ok,say=say)
def dc(*words,ok=True): return run("docker","compose","--env-file",".env","-f","compose.yml",*words,cwd=home,ok=ok)

def outside():
    """An address of this machine that is not the local one, so that we count as a visitor."""
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
        s.connect(("192.0.2.1",9))
        return s.getsockname()[0]

def wire(context,address):
    return context.wrap_socket(socket.create_connection((address,HTTPS),timeout=30),server_hostname="localhost")

class Site:
    def __init__(self,context,address): self.context,self.address=context,address
    def ask(self,method,path,body=None,token="",**headers):
        line=http.client.HTTPSConnection("localhost",HTTPS,timeout=40,context=self.context)
        line.sock=wire(self.context,self.address)
        if token: headers["Authorization"]="Bearer "+token
        line.request(method,path,None if body is None else json.dumps(body),headers)
        answer=line.getresponse()
        data=answer.read()
        line.close()
        self.headers=dict(answer.getheaders())
        return answer.status,json.loads(data) if data[:1]==b"{" else data
    def register(self,name): return self.ask("POST","/register",{"name":name,"password":"correct-password"})[1]["token"]

class Live:
    """A player in the live arena who only looks on."""
    def __init__(self,site,token):
        self.sock=wire(site.context,site.address)
        self.stream=self.sock.makefile("rb")
        self.sock.sendall(("GET /arena/live HTTP/1.1\r\nHost: localhost:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: %s\r\n\r\n" % (HTTPS,base64.b64encode(os.urandom(16)).decode())).encode())
        self.status=int(self.stream.readline().split()[1])
        while self.stream.readline().strip(): pass
        self.send({"token":token})
    def send(self,value):
        data,mask=json.dumps(value).encode(),os.urandom(4)
        self.sock.sendall(bytes([0x81])+(bytes([0x80|len(data)]) if len(data)<126 else bytes([0xfe])+struct.pack("!H",len(data)))+mask+bytes(b^mask[i&3] for i,b in enumerate(data)))
    def states(self,seconds):
        end=time.time()+seconds
        while time.time()<end:
            head=self.stream.read(2)
            if len(head)<2 or head[0]&15==8: return
            length=head[1]&127
            if length==126: length=struct.unpack("!H",self.stream.read(2))[0]
            message=json.loads(self.stream.read(length))
            if message.get("arena"): yield message["arena"]

def backups(): return sorted(f for f in os.listdir(os.path.join(home,"backups")) if f.endswith(".dump"))
def started(service="server"): return run("docker","inspect","-f","{{.State.StartedAt}} {{.Image}}",dc("ps","-q",service).stdout.strip()).stdout.split()

def change(path,old,new,message):
    path=os.path.join(origin,"online",path)
    with open(path) as f: text=f.read()
    assert text.count(old)==1,(path,old)
    with open(path,"w") as f: f.write(text.replace(old,new))
    run("git","commit","-qam",message,cwd=origin)

def fight(site,token,name):
    """Starts a fight that ends by itself (nobody defends the player) and watches it to the end."""
    live=Live(site,token)
    site.ask("POST","/arena/solo",{},token)
    seen={"last":None,"count":0}
    def look():
        try:
            for state in live.states(280):
                seen.update(last=state["status"],count=seen["count"]+1)
                if state["status"]=="done":
                    seen["at"]=time.time()
                    return
        except OSError: pass
    watcher=threading.Thread(target=look,daemon=True)
    watcher.start()
    return watcher,seen

def main():
    source=os.path.dirname(HERE)
    files=run("git","ls-files","-co","--exclude-standard",".",cwd=source).stdout.split("\n")
    for name in filter(None,files):
        os.makedirs(os.path.dirname(os.path.join(origin,"online",name)),exist_ok=True)
        shutil.copy2(os.path.join(source,name),os.path.join(origin,"online",name))
    run("git","init","-q","-b","main",cwd=origin)
    run("git","add","-A",cwd=origin)
    run("git","commit","-qm","first",cwd=origin)
    run("git","clone","-q",origin,os.path.join(folder,"server"))

    # ---------- setting up ----------
    check("Noch nicht eingerichtet" in tool("start",ok=False).stderr,"start before setup explains itself")
    check(tool("einrichten","https://falsch/","https://spiel.example",ok=False).returncode==1,"a wrong address is refused")
    tool("einrichten","localhost","https://spiel.example")
    env=os.path.join(home,".env")
    check(os.stat(env).st_mode&0o077==0 and len(re.search(r"DE_DB_PASSWORD=(\w+)",open(env).read()).group(1))==48,"settings file is private and has a random password")
    check(tool("einrichten","localhost","-",ok=False).returncode==1,"a second setup does not overwrite the password")
    with open(env,"a") as f: f.write("DE_TLS=tls internal\nDE_HTTP_PORT=%d\nDE_HTTPS_PORT=%d\nDE_PORT=%d\n" % (HTTP,HTTPS,INNER))
    print(tool("start").stdout.strip(),flush=True)
    root=""
    for _ in range(40):
        root=dc("exec","-T","web","cat","/data/caddy/pki/authorities/local/root.crt",ok=False).stdout
        if "BEGIN" in root: break
        time.sleep(0.5)
    context=ssl.create_default_context(cadata=root)
    site=Site(context,outside())
    for _ in range(40):
        try:
            if site.ask("GET","/health")[0]==200: break
        except OSError: time.sleep(0.5)

    # ---------- what visitors get ----------
    check(site.ask("GET","/health")==(200,{"status":"ok","protocol":4}),"answers over TLS")
    check("max-age" in site.headers.get("Strict-Transport-Security","") and "Server" not in site.headers,"security headers",site.headers)
    plain=http.client.HTTPConnection(site.address,HTTP,timeout=10)
    plain.request("GET","/",headers={"Host":"localhost"})
    answer=plain.getresponse()
    check(answer.status==308 and answer.getheader("Location","").startswith("https://"),"plain http leads to https",answer.status)
    check(b"<html" in site.ask("GET","/")[1][:400] and b"<html" in site.ask("GET","/admin")[1][:400],"website and dashboard are there")
    check(site.ask("GET","/config",Origin="https://spiel.example")[0]==200 and site.headers.get("Access-Control-Allow-Origin")=="https://spiel.example","the game's website may use the server")
    check(site.ask("GET","/config",Origin="https://evil.example")[0]==403,"other websites may not")
    check(site.ask("POST","/register",{"name":"x"*2000000})[0]==413,"huge requests are refused")
    for port,name in ((INNER,"the game server"),(5432,"the database")):
        try:
            socket.create_connection((site.address,port),timeout=2).close()
            check(False,"%s cannot be reached from outside" % name)
        except OSError: check(True,"%s cannot be reached from outside" % name)
    inspected=json.loads(run("docker","inspect",dc("ps","-q","server").stdout.strip()).stdout)[0]
    check(inspected["Config"]["User"]=="10001:10001" and inspected["HostConfig"]["ReadonlyRootfs"],"the game server runs without rights")

    # ---------- players ----------
    alice,bobby=site.register("Alice"),site.register("Bobby")
    live=Live(site,alice)
    check(live.status==101 and site.ask("POST","/arena/solo",{},alice)[0]==200,"live arena starts")
    arrived=[s["tick"] for s in live.states(4)]
    check(60<=len(arrived)<=90,"about 20 states a second come through",len(arrived)/4)
    live.sock.close()
    site.ask("POST","/arena/leave",{},alice)
    # Whatever a visitor claims about their address: these all count for one and the same.
    states=[site.ask("POST","/login",{"name":"x"},**{"X-Forwarded-For":"127.0.0.1, 198.51.100.%d" % i,"X-Real-Ip":"127.0.0.1"})[0] for i in range(40)]
    check(states[0]==400 and states.count(429)>=5,"password attempts are limited, also with a made-up address",states.count(429))

    # ---------- dashboard ----------
    made=run("docker","compose","--env-file",".env","-f","compose.yml","exec","-T","-e","DESTROY_ADMIN_PASSWORD=a-long-admin-password","server","python3","server.py","--create-admin","chef",cwd=home).stdout
    inside=Site(context,"127.0.0.1")       # from the machine itself: the limit above does not count here
    status,answer=inside.ask("POST","/admin/api/login",{"name":"chef","password":"a-long-admin-password"})
    check("created" in made and status==200,"admin account works",answer if status!=200 else "")
    boss=answer.get("token","")
    check(inside.ask("GET","/admin/api/overview",token=boss)[0]==403,"nothing without the second factor")
    secret=inside.ask("POST","/admin/api/totp/setup",{},boss)[1].get("secret","")
    sys.path.insert(0,source)
    import admin_api
    check(inside.ask("POST","/admin/api/totp/enable",{"code":admin_api.totp(secret,int(time.time())//30)},boss)[0]==200,"second factor can be set up")
    def ready():
        overview=inside.ask("GET","/admin/api/overview",token=boss)[1]
        return {s["key"]:s["ok"] for s in overview["checklist"]}
    for _ in range(40):
        if backups(): break
        time.sleep(0.5)
    steps=ready()
    check(all(steps[k] for k in ("database","backup","live","no_test_payments","totp")),"the start list sees database, backup, live arenas and second factor",steps)

    # ---------- backup and restore ----------
    check(len(backups())==1,"the first backup is made without asking",backups())
    saved=tool("sichern").stdout.strip()
    check(saved in backups() and all(os.stat(os.path.join(home,"backups",f)).st_mode&0o077==0 for f in backups()),"backup on request, readable for nobody else",saved)
    old=os.path.join(home,"backups","destroy-20200101-000000.dump")
    shutil.copy(os.path.join(home,"backups",saved),old)
    os.utime(old,(1577836800,1577836800))
    tool("sichern")
    check(not os.path.exists(old) and saved in backups(),"backups older than two weeks go")
    check(site.ask("POST","/account/delete",{"password":"correct-password"},alice)[0]==200,"Alice deletes her account")
    later=inside.register("Carla")
    with open(os.path.join(home,"backups","kaputt.dump"),"wb") as f: f.write(open(os.path.join(home,"backups",saved),"rb").read()[:3000])
    broken=tool("zurueckspielen","kaputt.dump","--ja",ok=False)
    check(broken.returncode==1 and "Nichts geändert" in broken.stderr and site.ask("GET","/me",token=later)[0]==200,"a broken backup changes nothing",broken.stderr[-300:] if broken.returncode!=1 else "")
    check("Abgebrochen" in tool("zurueckspielen",saved,ok=False,say="nein\n").stderr,"restoring asks first")
    back=tool("zurueckspielen",saved,"--ja",ok=False)
    check(back.returncode==0,"a backup can be put back",back.stderr[-600:] if back.returncode else "")
    check(site.ask("GET","/me",token=bobby)[0]==200 and site.ask("GET","/me",token=later)[0]==401,"the state is the one of the backup")
    check(inside.ask("POST","/login",{"name":"Alice","password":"correct-password"})[0]==401,"Alice's account stays deleted")

    # ---------- accidents ----------
    before=started()
    pid=run("docker","inspect","-f","{{.State.Pid}}",dc("ps","-q","server").stdout.strip()).stdout.strip()
    os.kill(int(pid),signal.SIGKILL)
    check(site.ask("GET","/me",token=bobby)[0]==200 and started()!=before,"after a crash the server comes back by itself, requests wait")
    dc("restart","-t","20","db")
    for _ in range(30):
        if site.ask("GET","/me",token=bobby)[0]==200: break
        time.sleep(0.5)
    check(site.ask("GET","/me",token=bobby)[0]==200,"a restart of the database is survived")

    # ---------- updates ----------
    check("Schon auf dem neuesten Stand" in tool("update").stdout,"update without anything new does nothing")
    change("server.py",'{"status":"ok","protocol":4}','{"status":"ok","protocol":4,"build":"next"}',"next")
    watcher,seen=fight(site,bobby,"Bobby")
    time.sleep(1.5)
    new=tool("update",ok=False)
    updated=time.time()
    check(new.returncode==0 and site.ask("GET","/health")[1].get("build")=="next","update brings the new version",(new.stdout+new.stderr)[-600:] if new.returncode else "")
    watcher.join(5)
    check(seen["last"]=="done" and seen["at"]<updated,"the running fight was fought to its end first",seen)
    change("server.py","AT_ONCE=48","AT_ONCE=1/0","broken on purpose")
    was=run("git","rev-parse","HEAD",cwd=home).stdout
    bad=tool("update",ok=False)
    check(bad.returncode==1 and "läuft wieder" in bad.stderr,"a broken version is taken back",(bad.stdout+bad.stderr)[-600:] if "läuft wieder" not in bad.stderr else "")
    check(site.ask("GET","/health")[1].get("build")=="next" and site.ask("GET","/me",token=bobby)[0]==200 and run("git","rev-parse","HEAD",cwd=home).stdout==was,"and the old one goes on with all data")

    # ---------- the whole machine off and on ----------
    tool("stop")
    try: gone=site.ask("GET","/health")[0]
    except OSError: gone=0
    check(gone==0,"stop stops everything",gone)
    tool("start")
    for _ in range(40):
        try:
            if site.ask("GET","/me",token=bobby)[0]==200: break
        except OSError: time.sleep(0.5)
    check(site.ask("GET","/me",token=bobby)[0]==200,"everything is still there after stop and start")
    shown=tool("status").stdout
    check("Server: antwortet" in shown and ".dump" in shown,"status",shown if "antwortet" not in shown else "")

try: main()
finally:
    if failed or sys.exc_info()[0]: print(dc("logs","--tail","40",ok=False).stdout[-6000:] if os.path.exists(os.path.join(home,".env")) else "")
    if os.path.exists(os.path.join(home,".env")): dc("down","-v","--remove-orphans","-t","1",ok=False)
    for tag in ("current","before"): run("docker","image","rm","-f","%s-server:%s" % (PROJECT,tag),ok=False)
    shutil.rmtree(folder,ignore_errors=True)
print("Server package: %d failures (%d s)" % (len(failed),time.time()-began))
sys.exit(1 if failed else 0)
