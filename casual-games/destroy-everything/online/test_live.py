"""The live connection over a real socket: a small WebSocket client talks to the real server."""
import base64,contextlib,hashlib,io,json,os,socket,struct,tempfile,threading,time,unittest
import testdb
import arena,community,live
from server import Game,APIError
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer

class Client:
    def __init__(self,port,token=None,origin=None,key=None,version="13",forwarded=None,by="X-Forwarded-For"):
        self.sock=socket.create_connection(("127.0.0.1",port),timeout=5)
        self.key=key or base64.b64encode(os.urandom(16)).decode()
        lines=["GET /arena/live HTTP/1.1","Host: 127.0.0.1:%d" % port,"Upgrade: websocket","Connection: Upgrade","Sec-WebSocket-Key: "+self.key,"Sec-WebSocket-Version: "+version]
        if origin: lines.append("Origin: "+origin)
        if forwarded: lines.append(by+": "+forwarded)
        self.sock.sendall(("\r\n".join(lines)+"\r\n\r\n").encode())
        self.stream=self.sock.makefile("rb")
        self.status=int(self.stream.readline().split()[1])
        self.headers={}
        while True:
            line=self.stream.readline().decode().strip()
            if not line: break
            name,value=line.split(": ",1)
            self.headers[name.lower()]=value
        if token: self.send({"token":token})
    def raw(self,data,opcode=1,masked=True,fin=0x80):
        mask=os.urandom(4)
        size=bytes([len(data)|(0x80 if masked else 0)]) if len(data)<126 else bytes([126|(0x80 if masked else 0)])+struct.pack("!H",len(data))
        self.sock.sendall(bytes([fin|opcode])+size+(mask+bytes(b^mask[i&3] for i,b in enumerate(data)) if masked else data))
    def send(self,value): self.raw(json.dumps(value).encode())
    def frame(self):
        head=self.stream.read(2)
        if len(head)<2: return 8,b""
        length=head[1]&127
        if length==126: length=struct.unpack("!H",self.stream.read(2))[0]
        return head[0]&15,self.stream.read(length)
    def read(self,key=None):
        """Next JSON message (that has this key)."""
        while True:
            opcode,data=self.frame()
            if opcode==8: return {"closed":struct.unpack("!H",data[:2])[0] if data else 0}
            if opcode==1:
                message=json.loads(data)
                if key is None or key in message: return message
    def close(self):
        self.stream.close()
        self.sock.close()

class LiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.game=Game(testdb.target(self.tmp.name,"live.db"))
        game=self.game
        class Handler(BaseHTTPRequestHandler):
            protocol_version="HTTP/1.0"
            def log_message(self,*args): pass
            def do_GET(self):
                if live.wants_live(self): live.serve(self,game,{"https://spiel.example"})
                else: self.send_error(404)
        class Web(ThreadingHTTPServer): daemon_threads=True
        self.web=Web(("127.0.0.1",0),Handler)
        self.port=self.web.server_address[1]
        self.stop=threading.Event()
        self.settled=[]
        def settle(result):
            self.settled.append(result)
            game.settle_arena(result)
        self.clock=threading.Thread(target=self.game.arena.run,args=(self.stop,settle),daemon=True)
        threading.Thread(target=self.web.serve_forever,args=(0.05,),daemon=True).start()
        self.clock.start()
        self.a,self.b=(self.post("/register",{"name":name,"password":"correct-password"})["token"] for name in ("Alice","Bobby"))
        self.aid,self.bid=(self.get("/me",t)["player"]["id"] for t in (self.a,self.b))
        self.clients=[]
    def tearDown(self):
        for client in self.clients: client.close()
        self.stop.set()
        self.clock.join(3)
        self.web.shutdown()
        self.web.server_close()
        self.tmp.cleanup()
    def post(self,path,body,token=""): return self.game.dispatch("POST",path,body,token)
    def get(self,path,token=""): return self.game.dispatch("GET",path,token=token)
    def connect(self,token=None,**more):
        client=Client(self.port,token,**more)
        self.clients.append(client)
        return client
    def until(self,test,seconds=4):
        end=time.time()+seconds
        while time.time()<end:
            if test(): return True
            time.sleep(0.02)
        return False
    def test_handshake(self):
        client=self.connect(self.a)
        self.assertEqual(client.status,101)
        self.assertEqual(client.headers["sec-websocket-accept"],base64.b64encode(hashlib.sha1(client.key.encode()+live.GUID).digest()).decode())
        self.assertEqual(client.read(),{"you":self.aid})
        self.assertEqual(client.read(),{"arena":None})
        client.send({"ping":7})
        self.assertEqual(client.read(),{"pong":7})
        client.raw(b"hi",9)
        self.assertEqual(client.frame(),(10,b"hi"))
        self.assertEqual(self.connect(key="short").status,400)
        self.assertEqual(self.connect(version="8").status,400)
        self.assertEqual(self.connect(origin="https://evil.example").status,403)
        self.assertEqual(self.connect(self.b,origin="https://spiel.example").status,101)
    def test_wrong_or_missing_token(self):
        self.assertEqual(self.connect("nonsense").read(),{"closed":4401})
        client=self.connect()
        client.send({"ping":1})
        self.assertEqual(client.read(),{"closed":4401})
        client=self.connect()
        client.raw(b"not json")
        self.assertEqual(client.read(),{"closed":1008})
        self.assertEqual(self.game.arena.links,{})
    def test_banned_player_stays_out(self):
        with self.game.connect() as db: db.execute("UPDATE players SET banned=1 WHERE id=?",(self.aid,))
        self.assertEqual(self.connect(self.a).read(),{"closed":4401})
    def test_broken_frames_end_the_connection(self):
        for attack in (lambda c: c.raw(b"{}",masked=False),lambda c: c.raw(b"x"*600),lambda c: c.raw(b"{}",2),lambda c: c.raw(b"{}",fin=0),lambda c: c.raw(b"[1]"),lambda c: c.raw(b"["*500)):
            client=self.connect(self.a)
            client.read("you")
            attack(client)
            self.assertEqual(client.read("closed"),{"closed":1008})
        client=self.connect(self.a)
        client.read("you")
        for i in range(live.MESSAGES_PER_SECOND*2+5):
            try: client.send({"ping":i})
            except OSError: break
        self.assertEqual(client.read("closed"),{"closed":4008})
        self.assertTrue(self.until(lambda: not self.game.arena.links))
    def fight(self,mode="pvp",source="search"):
        return self.game.arena.create([(self.aid,"Alice"),(self.bid,"Bobby")],mode,{self.aid:{"mech":"mech_neon"}},source,wait=0)
    def test_names_come_with_the_first_state(self):
        # Connected and waiting before the arena begins, as after a search.
        one=self.connect(self.a)
        self.assertEqual(one.read("arena"),{"arena":None})
        time.sleep(0.12)
        for mode in ("pvp","coop"):
            room=self.fight(mode)
            first=one.read("arena")["arena"]
            while not first or first["id"]!=room: first=one.read("arena")["arena"]
            self.assertEqual((first["players"][0]["name"],first["players"][0]["look"]),("Alice",{"mech":"mech_neon"}))
            self.game.arena.leave(self.aid)
            self.game.arena.leave(self.bid)
    def test_two_players_live(self):
        one,two=self.connect(self.a),self.connect(self.b)
        one.read("you")
        two.read("you")
        room=self.fight()
        first=one.read("arena")
        while not first["arena"]: first=one.read("arena")
        # Names and looks come with the first state and then once a second.
        self.assertEqual(first["arena"]["players"][0]["name"],"Alice")
        self.assertEqual(first["arena"]["players"][0]["look"],{"mech":"mech_neon"})
        slim=one.read("arena")["arena"]
        self.assertNotIn("name",slim["players"][0])
        start=slim["players"][0]["x"]
        began=time.time()
        ticks=[]
        for seq in range(20):
            one.send({"id":room,"seq":seq,"x":1,"y":0,"attack":False})
            ticks.append(one.read("arena")["arena"])
        self.assertGreater(ticks[-1]["players"][0]["x"],start+100)
        self.assertGreater(ticks[-1]["players"][0]["seq"],15)
        self.assertTrue(0.8<time.time()-began<2.5)        # twenty states a second
        while True:
            seen=two.read("arena")["arena"]
            if seen and seen["players"][0]["x"]>start+100: break
        # Nonsense for the arena is ignored, the line stays up.
        one.send({"id":room,"seq":99,"x":7,"y":0,"attack":False})
        one.send({"ping":1})
        self.assertEqual(one.read("pong"),{"pong":1})
    def test_newest_device_counts_and_reconnect(self):
        room=self.fight()
        one=self.connect(self.a)
        one.read("arena")
        again=self.connect(self.a)
        self.assertEqual(one.read("closed"),{"closed":4000})
        self.assertEqual(again.read("arena")["arena"]["id"],room)
        again.close()
        self.clients.remove(again)
        self.assertTrue(self.until(lambda: self.aid not in self.game.arena.links))
        self.assertTrue(self.game.arena.active(self.aid))
        back=self.connect(self.a)
        self.assertEqual(back.read("arena")["arena"]["players"][0]["name"],"Alice")
    def test_slow_line_does_not_stop_the_others(self):
        self.fight()
        slow,fast=self.connect(self.a),self.connect(self.b)
        slow.sock.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,2048)
        fast.read("you")
        self.assertTrue(self.until(lambda: self.aid in self.game.arena.links))
        link=self.game.arena.links[self.aid]
        with link.lock: link.pending=b"\x81\x7e"+struct.pack("!H",60000)+b" "*60000
        first=fast.read("arena")["arena"]["tick"]
        began=time.time()
        while fast.read("arena")["arena"]["tick"]<first+20: pass
        self.assertLess(time.time()-began,1.6)
    def test_busy_database_does_not_hold_up_the_arenas(self):
        hub,stop,stored=arena.ArenaHub(),threading.Event(),[]
        def settle(result):
            time.sleep(0.5)
            stored.append(result)
            if result==1: raise RuntimeError("lost")
        hub.create([(1,"Ann"),(2,"Ben")],"pvp",wait=0)
        hub.finished=[1,2]
        clock=threading.Thread(target=hub.run,args=(stop,settle),daemon=True)
        with contextlib.redirect_stderr(io.StringIO()):
            clock.start()
            time.sleep(0.45)
            self.assertEqual(stored,[])
            self.assertGreaterEqual(next(iter(hub.rooms.values()))["tick"],6)
            stop.set()
            clock.join(5)
        self.assertEqual(stored,[1,2])     # also when the server is stopped, and one error does not lose the next
    def test_only_so_many_open_connections(self):
        kept=live.MAX_OPEN
        live.MAX_OPEN=2
        try:
            first,second=self.connect(),self.connect()
            self.assertEqual((first.status,second.status,self.connect(self.a).status),(101,101,503))
            first.close()
            self.clients.remove(first)
            self.assertTrue(self.until(lambda: sum(live._open.values())<2))
            self.assertEqual(self.connect(self.a).status,101)
        finally: live.MAX_OPEN=kept
    def test_result_reaches_everybody_and_the_database(self):
        room=self.fight()
        one=self.connect(self.a)
        one.read("arena")
        hub=self.game.arena
        with hub.lock:
            r=hub.rooms[room]
            r["elapsed"]=60
            r["players"][self.aid].update(kills=8,damage=800)
            r["players"][self.bid].update(kills=1,damage=100)
        while True:
            state=one.read("arena")["arena"]
            if state["status"]=="done": break
        self.assertEqual([(x["name"],x["points"]) for x in state["result"]],[("Alice",10),("Bobby",6)])
        self.assertTrue(self.until(lambda: len(self.settled)==1))
        self.assertTrue(self.until(lambda: self.game.dispatch("GET","/scores",token=self.a,query={"board":["arena_week"]})["scores"]!=[]))
        board=self.game.dispatch("GET","/scores",token=self.a,query={"board":["arena_week"]})["scores"]
        self.assertEqual([(x["name"],x["value"]) for x in board],[("Alice",10),("Bobby",6)])
        gifts=self.get("/inbox",self.a)["gifts"]
        self.assertEqual((len(gifts),gifts[0]["coins"],gifts[0]["title_de"]),(1,800,"Live-Arena 1/3"))
        # Three a day, then only points.
        result=dict(self.settled[0])
        now=int(time.time())
        for _ in range(4): self.game.settle_arena(result,now)
        self.assertEqual(len(self.get("/inbox",self.a)["gifts"]),3)
        with self.assertRaises(APIError): self.post("/scores",{"board":"arena_week","value":5},self.a)
    def test_search_solo_and_codes(self):
        with self.assertRaises(APIError): self.post("/arena/search",{"mode":"chess"},self.a)
        self.assertEqual(self.post("/arena/search",{"mode":"coop"},self.a)["search"]["mode"],"coop")
        self.assertEqual(self.get("/arena/search",self.b)["searching"]["coop"],1)
        with self.assertRaises(APIError): self.post("/lobby/create",{},self.a)
        with self.assertRaises(APIError): self.post("/match/find",{},self.a)
        self.assertIsNone(self.post("/arena/search/stop",{},self.a)["search"])
        code=self.post("/lobby/create",{},self.a)["lobby"]["code"]
        self.assertRegex(code,"^[A-Z2-9]{5}$")
        with self.assertRaises(APIError): self.post("/arena/search",{"mode":"coop"},self.a)
        with self.assertRaises(APIError): self.post("/lobby/code",{"code":"AAAAA"},self.b)
        self.assertEqual(len(self.post("/lobby/code",{"code":" "+code.lower()[:2]+"-"+code.lower()[2:]},self.b)["lobby"]["members"]),2)
        for token in (self.a,self.b): self.post("/lobby/ready",{"ready":True},token)
        with self.assertRaises(APIError) as error: self.post("/lobby/arena",{"mode":"pvp","map":"nowhere"},self.a)
        self.assertEqual(error.exception.status,409)
        opened=self.post("/lobby/arena",{"mode":"pvp","map":"frost"},self.a)["arena"]
        self.assertEqual((opened["source"],opened["map"],opened["place"]["floor"]),("lobby","frost","frost"))
        # The lobby is still there for the next round.
        view=self.get("/lobby/current",self.b)
        self.assertEqual((view["arena_active"],len(view["lobby"]["members"]),view["lobby"]["members"][0]["ready"]),(True,2,0))
        for token in (self.a,self.b):
            self.post("/arena/leave",{},token)
            self.post("/lobby/leave",{},token)
        alone=self.post("/arena/solo",{},self.a)["arena"]
        self.assertEqual(alone["mode"],"coop")
        self.assertNotEqual(alone["map"],"frost")        # never the same place twice in a row
    def test_codes_cannot_be_guessed_and_blocks_count(self):
        code=self.post("/lobby/create",{},self.a)["lobby"]["code"]
        self.post("/block",{"player":self.bid},self.a)
        with self.assertRaises(APIError) as error: self.post("/lobby/code",{"code":code},self.b)
        self.assertEqual(error.exception.status,404)
        for _ in range(9):
            with self.assertRaises(APIError): self.post("/lobby/code",{"code":"ZZZZZ"},self.b)
        with self.assertRaises(APIError) as error: self.post("/lobby/code",{"code":"ZZZZZ"},self.b)
        self.assertEqual(error.exception.status,429)
if __name__=="__main__": unittest.main()
