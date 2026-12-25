"""The permanently running server behind a TLS front: who is asking, how often, and what happens when it stops."""
import http.client,json,os,socket,tempfile,threading,time,unittest
from unittest import mock
from email.message import Message
import testdb
import admin_api,arena,gate,live,server
import db as dbx
from server import Game,forget_again
from test_live import Client

def headers(*pairs):
    m=Message()
    for name,value in pairs: m[name]=value
    return m

class VisitorTests(unittest.TestCase):
    def test_only_the_last_entry_counts(self):
        ask=lambda *pairs: gate.visitor("127.0.0.1",headers(*pairs),True)
        self.assertEqual(ask(("X-Forwarded-For","127.0.0.1, 203.0.113.7")),"203.0.113.7")
        # Some fronts add a second line instead of extending the first one.
        self.assertEqual(ask(("X-Forwarded-For","127.0.0.1"),("X-Forwarded-For","203.0.113.7")),"203.0.113.7")
        self.assertEqual(ask(("X-Forwarded-For","nonsense")),"unknown")
        self.assertEqual(ask(("X-Forwarded-For","2001:db8::1")),"2001:db8::1")
        self.assertEqual(ask(),"127.0.0.1")        # the health check from the same machine
    def test_render(self):
        ask=lambda *pairs: gate.visitor("10.1.2.3",headers(*pairs),gate.RENDER)
        self.assertEqual(ask(("X-Forwarded-For","127.0.0.1, 203.0.113.7, 10.9.9.9"),("CF-Connecting-IP","203.0.113.7")),"203.0.113.7")
        self.assertEqual(ask(("CF-Connecting-IP","2001:db8::1")),"2001:db8::1")
        self.assertEqual(ask(("CF-Connecting-IP","::ffff:203.0.113.7")),"203.0.113.7")
        # Never this machine, and never somebody the visitor chose.
        for bad in ("127.0.0.1","::1","::ffff:127.0.0.1","0.0.0.0","nonsense",""): self.assertEqual(ask(("CF-Connecting-IP",bad)),"unknown")
        self.assertEqual(ask(("CF-Connecting-IP","203.0.113.7"),("CF-Connecting-IP","203.0.113.8")),"unknown")
        self.assertEqual(ask(("X-Forwarded-For","203.0.113.7")),"unknown")
        self.assertEqual(gate.visitor("127.0.0.1",headers(),gate.RENDER),"unknown")
    def test_unannounced_front_is_never_local(self):
        for name in gate.FRONT_HEADERS: self.assertEqual(gate.visitor("127.0.0.1",headers((name,"127.0.0.1")),False),"unknown")
        self.assertEqual(gate.visitor("127.0.0.1",headers(),False),"127.0.0.1")
        self.assertEqual(gate.visitor("203.0.113.7",headers(("X-Forwarded-For","127.0.0.1")),False),"203.0.113.7")
    def test_group(self):
        self.assertEqual(gate.group("2001:db8:1:2:3::4"),gate.group("2001:db8:1:2:ffff::9"))
        self.assertNotEqual(gate.group("2001:db8:1:2::4"),gate.group("2001:db8:1:3::4"))
        self.assertEqual(gate.group("::ffff:203.0.113.7"),"203.0.113.7")
        self.assertNotEqual(gate.group("203.0.113.7"),gate.group("203.0.113.8"))
        self.assertEqual(gate.group("unknown"),"unknown")
    def test_limits(self):
        now=[0.0]
        g=gate.Gate(lambda: now[0])
        self.assertEqual([g.wait("203.0.113.7","/login") for _ in range(30)],[0]*30)
        self.assertGreater(g.wait("203.0.113.7","/login"),0)
        self.assertEqual(g.wait("203.0.113.7","/me"),0)
        self.assertEqual(g.wait("203.0.113.8","/login"),0)
        self.assertEqual(g.wait("127.0.0.1","/login"),0)
        now[0]=2.5
        self.assertEqual(g.wait("203.0.113.7","/login"),0)
        self.assertGreater(sum(g.wait("203.0.113.9","/me")>0 for _ in range(500)),90)
        now[0]=20
        self.assertEqual(g.wait("203.0.113.9","/me"),0)
        for i in range(20001): g.wait("10.%d.%d.%d" % (i>>16,i>>8&255,i&255),"/me")
        now[0]=300
        g.wait("203.0.113.7","/me")
        self.assertLess(len(g.seen),5)      # nothing piles up

class ServerTests(unittest.TestCase):
    """The real serve(), with real connections."""
    proxy=True
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=testdb.target(self.tmp.name,"test.db")
        up=threading.Event()
        def ready(web,close_down):
            self.port,self.close_down=web.server_address[1],close_down
            up.set()
        self.thread=threading.Thread(target=server.serve,args=(self.path,"127.0.0.1",0,set()),kwargs={"behind_proxy":self.proxy,"ready":ready},daemon=True)
        self.thread.start()
        self.assertTrue(up.wait(10))
    def tearDown(self):
        self.close_down()
        self.close_down()
        self.thread.join(10)
        self.tmp.cleanup()
    def ask(self,method,path,body=None,visitor="203.0.113.7",token="",**more):
        line=http.client.HTTPConnection("127.0.0.1",self.port,timeout=10)
        head={"Authorization":"Bearer "+token} if token else {}
        if visitor: head["X-Forwarded-For"]=visitor
        line.request(method,path,json.dumps(body) if body is not None else None,dict(head,**more))
        answer=line.getresponse()
        data=answer.read()
        line.close()
        return answer.status,json.loads(data) if data[:1]==b"{" else data
    def register(self,name,visitor="203.0.113.7"): return self.ask("POST","/register",{"name":name,"password":"correct-password"},visitor)
    def test_dashboard_stays_closed_for_visitors(self):
        self.assertEqual(self.ask("GET","/admin")[0],404)
        self.assertEqual(self.ask("GET","/admin",None,"127.0.0.1, 203.0.113.7")[0],404)
        self.assertEqual(self.ask("GET","/admin",visitor="")[0],200)
    def test_health(self):
        self.assertEqual(self.ask("GET","/health"),(200,{"status":"ok","protocol":4}))
    def test_registrations_are_counted_per_visitor(self):
        with Game(self.path).connect() as db:
            key="reg:%d:%s" % (server.day_of(int(time.time())),server.hashlib.sha256(("%d|203.0.113.7" % server.day_of(int(time.time()))).encode()).hexdigest()[:32])
            for _ in range(19): admin_api.record_failure(db,key,int(time.time()),20,86400)
        self.assertEqual(self.register("Alice")[0],200)
        self.assertEqual(self.register("Bobby")[0],429)
        self.assertEqual(self.register("Bobby","203.0.113.8")[0],200)
    def test_too_many_passwords(self):
        states=[self.ask("POST","/login",{"name":"x"},"203.0.113.20")[0] for _ in range(34)]
        self.assertEqual(states[0],400)
        self.assertEqual(states[-1],429)
        self.assertEqual(self.ask("POST","/login",{"name":"x"},"203.0.113.21")[0],400)
    def test_connections_per_visitor(self):
        kept,live.MAX_PER_ADDRESS=live.MAX_PER_ADDRESS,2
        try:
            token=self.register("Alice")[1]["token"]
            line=[Client(self.port,token,forwarded="203.0.113.7") for _ in range(2)]
            for c in line: self.assertEqual(c.status,101)
            self.assertEqual(Client(self.port,token,forwarded="203.0.113.7").status,503)
            other=Client(self.port,token,forwarded="203.0.113.9")
            self.assertEqual(other.status,101)
            for c in line+[other]: c.close()
        finally: live.MAX_PER_ADDRESS=kept
    def test_broken_request_does_not_end_anything(self):
        with socket.create_connection(("127.0.0.1",self.port)) as line: line.sendall(b"POST /login HTTP/1.1\r\nContent-Length: 50\r\n\r\n{")
        self.assertEqual(self.ask("GET","/health")[0],200)
    def test_stopping_lets_fights_end(self):
        token=self.register("Alice")[1]["token"]
        other=self.register("Bobby")[1]["token"]
        self.assertEqual(self.ask("POST","/arena/search",{"mode":"pvp"},token=other)[0],200)
        client=Client(self.port,token,forwarded="203.0.113.7")
        client.read("you")
        room=self.ask("POST","/arena/solo",{},token=token)[1]["arena"]["id"]
        self.close_down()
        time.sleep(0.6)
        self.assertTrue(self.thread.is_alive())
        self.assertEqual(client.read("arena")["arena"]["status"],"active")
        status,answer=self.ask("POST","/arena/search",{"mode":"pvp"},token=other)
        self.assertEqual((status,answer["error"]),(409,arena.RESTARTING))
        self.assertIsNone(self.ask("GET","/arena/search",token=other)[1]["search"])
        self.assertEqual(self.ask("POST","/arena/leave",{},token=token)[0],200)
        self.thread.join(5)
        self.assertFalse(self.thread.is_alive())
        client.close()
    def test_second_signal_stops_at_once(self):
        token=self.register("Alice")[1]["token"]
        self.ask("POST","/arena/solo",{},token=token)
        self.close_down()
        self.close_down()
        self.thread.join(5)
        self.assertFalse(self.thread.is_alive())

class PlainServerTests(ServerTests):
    """Somebody put a front before the server and forgot to say so: closed rather than open."""
    proxy=False
    test_registrations_are_counted_per_visitor=test_too_many_passwords=test_connections_per_visitor=None
    test_broken_request_does_not_end_anything=test_stopping_lets_fights_end=test_second_signal_stops_at_once=None

class HandoverTests(unittest.TestCase):
    """Render starts the new copy while the old one still runs, both on the same database."""
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=testdb.target(self.tmp.name,"test.db")
        self.copies=[]
        patch=mock.patch.dict(os.environ,{"DESTROY_BEHIND_PROXY":"render"})
        patch.start(); self.addCleanup(patch.stop)
    def tearDown(self):
        for copy in self.copies: copy["close"](); copy["close"]()
        for copy in self.copies: copy["thread"].join(10)
        self.tmp.cleanup()
    def start(self):
        up,copy=threading.Event(),{}
        def ready(web,close_down):
            copy.update(port=web.server_address[1],close=close_down)
            up.set()
        copy["thread"]=threading.Thread(target=server.serve,args=(self.path,"127.0.0.1",0,set()),kwargs={"behind_proxy":gate.RENDER,"ready":ready,"handover":True},daemon=True)
        copy["thread"].start()
        self.assertTrue(up.wait(10))
        self.copies.append(copy)
        return copy["port"]
    def ask(self,port,method,path,body=None,token="",visitor="203.0.113.7"):
        line=http.client.HTTPConnection("127.0.0.1",port,timeout=10)
        head={"Authorization":"Bearer "+token} if token else {}
        if visitor: head["CF-Connecting-IP"]=visitor
        line.request(method,path,json.dumps(body) if body is not None else None,head)
        answer=line.getresponse()
        data=answer.read()
        line.close()
        return answer.status,json.loads(data) if data[:1]==b"{" else data
    def link(self,port,token): return Client(port,token,forwarded="203.0.113.7",by="CF-Connecting-IP")
    def test_the_new_copy_takes_over(self):
        old=self.start()
        one,two=(self.ask(old,"POST","/register",{"name":n,"password":"correct-password"})[1]["token"] for n in ("Alice","Bobby"))
        fighting,looking=self.link(old,one),self.link(old,two)
        looking.read("you")
        room=self.ask(old,"POST","/arena/solo",{},one)[1]["arena"]["id"]
        self.assertEqual(self.ask(old,"POST","/arena/search",{"mode":"pvp"},two)[0],200)
        new=self.start()
        # The host's own tests do not count as visitors.
        for _ in range(3): self.assertEqual(self.ask(new,"GET","/health",visitor="")[0],200)
        self.assertEqual(self.ask(new,"HEAD","/",visitor="")[0],200)
        time.sleep(2.6)
        self.assertIsNotNone(self.ask(old,"GET","/arena/search",token=two)[1]["search"])
        # The first real one does.
        self.assertEqual(self.ask(new,"GET","/me",token=two)[0],200)
        self.assertEqual(looking.read("closed"),{"closed":1012})
        self.assertEqual(self.ask(old,"POST","/arena/search",{"mode":"pvp"},two)[1]["error"],arena.RESTARTING)
        self.assertEqual(self.ask(new,"POST","/arena/search",{"mode":"pvp"},two)[0],200)
        again=self.link(new,two)
        again.read("you")
        for _ in range(60): state=fighting.read("arena")["arena"]
        self.assertEqual((state["id"],state["status"]),(room,"active"))
        # The old copy stays relieved, whoever still reaches it; the new one keeps everybody.
        self.ask(old,"GET","/me",token=one)
        time.sleep(2.6)
        self.assertIsNotNone(self.ask(new,"GET","/arena/search",token=two)[1]["search"])
        # Its last fight ends, the result arrives, then the player is sent over too.
        self.ask(old,"POST","/arena/leave",{},one)
        while True:
            message=fighting.read()
            if "closed" in message: break
        self.assertEqual(message["closed"],1012)
        for client in (fighting,looking,again): client.close()
    def test_start_list_tells_when_visitors_look_alike(self):
        port=self.start()
        game=Game(self.path)
        steps=lambda: self.steps(game)
        self.assertNotIn("backup",steps())
        self.assertTrue(steps()["visitors"])
        game.nameless=1
        self.assertFalse(steps()["visitors"])
        self.assertEqual(self.ask(port,"GET","/admin",visitor="")[0],404)
    def steps(self,game):
        with game.connect() as db: return {s["key"]:s["ok"] for s in admin_api.checklist(game,db,int(time.time()))}

class ClockTests(unittest.TestCase):
    def test_load_and_errors(self):
        from arena import ArenaHub,ArenaError,DT
        hub=ArenaHub()
        def broken(): raise RuntimeError("on purpose")
        hub.push=broken
        stop=threading.Event()
        import contextlib,io
        with contextlib.redirect_stderr(io.StringIO()):
            clock=threading.Thread(target=hub.run,args=(stop,))
            clock.start()
            time.sleep(0.3)
            self.assertTrue(clock.is_alive())
            stop.set()
            clock.join(2)
        self.assertLess(hub.silent(),2)
        hub.busy=DT
        with self.assertRaises(ArenaError): hub.create([(1,"Alice")],"coop",source="solo")
        hub.busy=0
        hub.create([(1,"Alice")],"coop",source="solo")
        hub.close()
        with self.assertRaises(ArenaError): hub.create([(2,"Bobby")],"coop",source="solo")

class KeptConnectionTests(unittest.TestCase):
    @unittest.skipUnless(os.getenv("DESTROY_TEST_DATABASE_URL"),"Postgres only")
    def test_a_connection_the_database_ended_is_replaced(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(dbx,"KEEP",2):
            game=Game(testdb.target(folder,"kept.db"))
            number=lambda: self.within(game,"SELECT pg_backend_pid()")
            first=number()
            self.assertEqual(number(),first)                                    # used again
            with self.assertRaises(ZeroDivisionError), game.connect() as db:    # an error in between leaves nothing open
                db.execute("INSERT INTO serving(id,copy,since) VALUES(1,'x',1)"); 1/0
            self.assertEqual(self.within(game,"SELECT COUNT(*) FROM serving"),0)
            import psycopg
            with psycopg.connect(os.environ["DESTROY_TEST_DATABASE_URL"],autocommit=True) as other: other.execute("SELECT pg_terminate_backend(%s)",(first,))
            time.sleep(0.2)
            self.assertNotEqual(number(),first)
    def within(self,game,sql):
        with game.connect() as db: return db.execute(sql).fetchone()[0]

class RestoreTests(unittest.TestCase):
    def test_deleted_accounts_stay_deleted(self):
        with tempfile.TemporaryDirectory() as folder:
            old,new=(Game(os.path.join(folder,name)) for name in ("old.db","new.db"))
            for game in (old,new):
                for i,name in enumerate(("Alice","Bobby","Carla")): game.dispatch("POST","/register",{"name":name,"password":"correct-password"},now=1000+i)
            def name(game,pid):
                with game.connect() as db: return db.execute("SELECT name FROM players WHERE id=?",(pid,)).fetchone()[0]
            with old.connect() as db: server.services.anonymize(db,2,2000)
            # Same number, but somebody else: created after the backup.
            with old.connect() as db:
                server.services.anonymize(db,3,2000)
                db.execute("UPDATE players SET created=5000 WHERE id=3")
            self.assertEqual(forget_again(new,old.path),1)
            self.assertEqual([name(new,i) for i in (1,2,3)],["Alice","deleted_2","Carla"])
            self.assertEqual(forget_again(new,old.path),0)
    def test_backup_age(self):
        with tempfile.TemporaryDirectory() as folder:
            os.environ["DESTROY_BACKUP_DIR"]=folder
            try:
                self.assertEqual(admin_api.backup_age(time.time()),float("inf"))
                open(os.path.join(folder,"empty.dump"),"w").close()
                self.assertEqual(admin_api.backup_age(time.time()),float("inf"))
                with open(os.path.join(folder,"a.dump"),"w") as f: f.write("x")
                self.assertLess(admin_api.backup_age(time.time()),10)
            finally: del os.environ["DESTROY_BACKUP_DIR"]

if __name__=="__main__": unittest.main()
