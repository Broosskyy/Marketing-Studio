import json,os,tempfile,threading,unittest,urllib.request,urllib.error
import testdb
import admin_api,services,server
from server import Game,APIError

SAVE={"version":1,"coins":120,"eater_best":5000,"language":"de","hero":{"xp":40}}

class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.game=Game(testdb.target(self.tmp.name,"test.db"),test_payments=True)
        self.now=1_800_000_000
        self.a=self.post("/register",{"name":"Alice","password":"correct-password"})["token"]
        self.b=self.post("/register",{"name":"Bobby","password":"another-password"})["token"]
        with self.game.connect() as db:
            admin_api.create_admin(db,"owner1","owner-password-123","owner",self.now)
            admin_api.create_admin(db,"helper","helper-password-123","support",self.now)
        self.owner=self.post("/admin/api/login",{"name":"owner1","password":"owner-password-123"})["token"]
    def tearDown(self): self.tmp.cleanup()
    def post(self,path,body,token=""): return self.game.dispatch("POST",path,body,token,self.now)
    def get(self,path,token="",query=None): return self.game.dispatch("GET",path,token=token,now=self.now,query=query)
    def code(self,fn,*args):
        with self.assertRaises(APIError) as ctx: fn(*args)
        return ctx.exception.status
    def admin(self,path,body=None,token=None,query=None):
        token=token or self.owner
        return self.post(path,body or {},token) if body is not None else self.get(path,token,query)
    def pid(self,token): return self.get("/me",token)["player"]["id"]

    def test_cloud_save_revisions_and_conflicts(self):
        self.assertEqual(self.get("/save",self.a),{"rev":0,"data":None})
        first=self.post("/save",{"data":SAVE,"base_rev":0,"device":"phone"},self.a)
        self.assertEqual(first["rev"],1)
        self.assertEqual(self.get("/save",self.a)["data"]["coins"],120)
        # another device still thinks the cloud is empty: refused, nothing overwritten
        self.assertEqual(self.code(self.post,"/save",{"data":dict(SAVE,coins=1),"base_rev":0},self.a),409)
        try: self.post("/save",{"data":SAVE,"base_rev":0},self.a)
        except APIError as e: self.assertEqual(e.extra["rev"],1)
        self.assertEqual(self.get("/save",self.a)["data"]["coins"],120)
        self.assertEqual(self.post("/save",{"data":dict(SAVE,coins=1),"base_rev":0,"force":True},self.a)["rev"],2)
        for bad in ({"data":[],"base_rev":2},{"data":{"coins":1},"base_rev":2},{"data":SAVE,"base_rev":-1},{"data":SAVE,"base_rev":"2"}):
            self.assertEqual(self.code(self.post,"/save",bad,self.a),400)
        self.assertEqual(self.code(self.post,"/save",{"data":dict(SAVE,blob="x"*services.SAVE_LIMIT),"base_rev":2},self.a),413)
        for i in range(12): self.post("/save",{"data":dict(SAVE,coins=i),"base_rev":2+i},self.a)
        history=self.get("/save/history",self.a)["saves"]
        self.assertEqual((len(history),history[0]["rev"],history[-1]["rev"]),(services.SAVE_KEEP,14,5))
        self.assertEqual(self.get("/save",self.b)["rev"],0)  # saves are private per player

    def test_shop_test_payments_and_refund(self):
        self.assertFalse(self.get("/shop",self.a)["enabled"])
        self.assertEqual(self.code(self.post,"/shop/order",{"product":"skin_neon"},self.a),403)
        self.admin("/admin/api/config",{"changes":{"shop_enabled":True}})
        order=self.post("/shop/order",{"product":"supporter_pack"},self.a)
        self.assertEqual((order["provider"],order["price_cents"]),("test",399))
        self.assertEqual(self.get("/shop",self.a)["owned"],[])
        paid=self.post("/shop/test/complete",{"order":order["order"]},self.a)
        self.assertEqual(paid["owned"],["aura_crown","beam_rainbow","mech_founder","supporter"])
        self.assertEqual(self.post("/shop/test/complete",{"order":order["order"]},self.a)["owned"],["aura_crown","beam_rainbow","mech_founder","supporter"])
        self.assertEqual(self.code(self.post,"/shop/test/complete",{"order":order["order"]},self.b),404)
        self.assertEqual(self.code(self.post,"/shop/order",{"product":"supporter_pack"},self.a),409)
        self.assertEqual(self.code(self.post,"/shop/order",{"product":"coins_9999"},self.a),400)
        self.assertEqual(self.code(self.post,"/shop/google/verify",{},self.a),501)
        self.admin("/admin/api/order/refund",{"id":order["order"]})
        self.assertEqual(self.get("/shop",self.a)["owned"],[])
        self.assertEqual(self.code(self.admin,"/admin/api/order/refund",{"id":order["order"]}),409)
        overview=self.admin("/admin/api/overview")
        self.assertEqual((overview["orders_paid"],overview["orders_refunded"],overview["revenue_real_cents"]),(0,1,0))
        self.assertEqual((overview["live"]["arenas"],overview["live"]["searching"]),(0,0))
        self.post("/arena/solo",{},self.a)
        live=self.admin("/admin/api/overview")["live"]
        self.assertEqual((live["arenas"],live["players"]),(1,1))

    def test_no_test_payments_without_flag(self):
        game=Game(testdb.target(self.tmp.name,"live.db"))
        token=game.dispatch("POST","/register",{"name":"Carla","password":"correct-password"},"",self.now)["token"]
        with game.connect() as db: services.set_config(db,{"shop_enabled":True})
        # Google Play is not configured either: no order is accepted at all.
        for path,body,status in (("/shop/order",{"product":"skin_neon"},501),("/shop/test/complete",{"order":"o_1"},403),("/shop/google/verify",{"order":"o_1"},501)):
            with self.assertRaises(APIError) as ctx: game.dispatch("POST",path,body,token,self.now)
            self.assertEqual(ctx.exception.status,status)

    def test_ad_rewards_capped_and_idempotent(self):
        body={"placement":"revive","event":"evt_0123456789abcdef"}
        self.assertEqual(self.code(self.post,"/ads/reward",body,self.a),403)
        self.admin("/admin/api/config",{"changes":{"ads_enabled":True,"ad_cap_revive":2}})
        self.assertEqual(self.post("/ads/reward",body,self.a)["left_today"],1)
        self.assertTrue(self.post("/ads/reward",body,self.a)["duplicate"])
        self.assertEqual(self.code(self.post,"/ads/reward",body,self.b),409)
        self.post("/ads/reward",{"placement":"revive","event":"evt_second_0000000"},self.a)
        self.assertEqual(self.code(self.post,"/ads/reward",{"placement":"revive","event":"evt_third_00000000"},self.a),429)
        for bad in ({"placement":"chest","event":"evt_0123456789abcdeX"},{"placement":"revive","event":"short"}):
            self.assertEqual(self.code(self.post,"/ads/reward",bad,self.a),400)
        self.now+=86400
        self.a=self.post("/login",{"name":"Alice","password":"correct-password"})["token"]
        self.post("/ads/reward",{"placement":"revive","event":"evt_next_day_00000"},self.a)

    def test_account_password_export_and_delete(self):
        second=self.post("/login",{"name":"Alice","password":"correct-password"})["token"]
        self.assertEqual(self.code(self.post,"/account/password",{"old":"wrong-password","new":"new-password-1"},self.a),401)
        self.post("/account/password",{"old":"correct-password","new":"new-password-1"},self.a)
        self.assertEqual(self.code(self.get,"/me",second),401)       # other sessions are signed out
        self.get("/me",self.a)
        self.post("/save",{"data":SAVE,"base_rev":0},self.a)
        gid=self.post("/guild/create",{"name":"Forge Team"},self.a)["guild_id"]
        self.post("/guild/join",{"id":gid},self.b)
        export=self.get("/account/export",self.a)
        self.assertEqual((export["player"]["name"],export["latest_save"]["coins"],export["guild"][0]["id"]),("Alice",120,gid))
        self.assertEqual(self.code(self.post,"/account/delete",{"password":"correct-password"},self.a),401)
        self.post("/account/delete",{"password":"new-password-1"},self.a)
        self.assertEqual(self.code(self.get,"/me",self.a),401)
        self.assertEqual(self.code(self.post,"/login",{"name":"Alice","password":"new-password-1"}),401)
        bob=self.pid(self.b)
        self.assertEqual(self.get("/me",self.b)["guild"]["owner"],bob)      # guild handed over
        with self.game.connect() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM saves").fetchone()[0],0)
        self.post("/register",{"name":"Alice","password":"correct-password"})  # the name is free again

    def test_ban_blocks_everything_and_hides_rankings(self):
        alice=self.pid(self.a)
        self.post("/worldboss/hit",{"damage":1000},self.a)
        self.assertEqual(self.code(self.admin,"/admin/api/player/ban",{"id":alice,"reason":"x"}),400)
        self.admin("/admin/api/player/ban",{"id":alice,"reason":"Cheating in world boss"})
        self.assertEqual(self.code(self.get,"/me",self.a),401)                   # sessions removed
        self.assertEqual(self.code(self.post,"/login",{"name":"Alice","password":"correct-password"}),403)
        self.assertEqual(self.code(self.post,"/login",{"name":"Alice","password":"wrong-password"}),401)
        self.assertEqual(self.get("/worldboss",self.b)["top_players"],[])
        self.admin("/admin/api/player/unban",{"id":alice})
        self.post("/login",{"name":"Alice","password":"correct-password"})

    def test_maintenance_config_and_version(self):
        self.assertEqual(self.get("/version.json"),{"latest_code":0,"min_code":0,"latest_version":"","urls":{}})
        self.admin("/admin/api/config",{"changes":{"maintenance":True,"news_de":"Wartung bis 18 Uhr","latest_code":11,"latest_version":"1.0.0-beta.2","url_android":"https://play.google.com/store/apps/details?id=com.broosskyy.destroyeverything"}})
        self.assertEqual(self.get("/config")["news"]["de"],"Wartung bis 18 Uhr")
        self.assertEqual(self.get("/version.json")["urls"]["android"][:8],"https://")
        self.assertEqual(self.code(self.get,"/me",self.a),503)
        self.assertEqual(self.code(self.post,"/login",{"name":"Alice","password":"correct-password"}),503)
        self.get("/admin/api/overview",self.owner)                                  # admins still work
        for bad in ({"maintenance":"yes"},{"latest_code":-1},{"url_web":"http://insecure.example"},{"unknown":1},{"news_en":"x"*501}):
            self.assertEqual(self.code(self.admin,"/admin/api/config",{"changes":bad}),400)
        audit=self.admin("/admin/api/audit")["entries"]
        self.assertEqual(audit[0]["action"],"config")
        self.assertIn("maintenance",audit[0]["detail"])

    def test_admin_login_lockout_and_roles(self):
        for _ in range(admin_api.LOCK_FAILS):
            self.assertEqual(self.code(self.post,"/admin/api/login",{"name":"helper","password":"wrong-password-0"}),401)
        self.assertEqual(self.code(self.post,"/admin/api/login",{"name":"helper","password":"helper-password-123"}),429)
        self.now+=admin_api.LOCK_SECONDS+1
        self.owner=self.post("/admin/api/login",{"name":"owner1","password":"owner-password-123"})["token"]
        support=self.post("/admin/api/login",{"name":"helper","password":"helper-password-123"})["token"]
        self.assertEqual(self.code(self.get,"/admin/api/overview",self.a),401)       # player tokens are not admin tokens
        alice=self.pid(self.a)
        self.admin("/admin/api/player/logout",{"id":alice},support)                  # support may sign players out
        self.assertEqual(self.code(self.admin,"/admin/api/player/grant",{"id":alice,"item":"mech_neon"},support),403)
        self.assertEqual(self.code(self.admin,"/admin/api/config",{"changes":{"ads_enabled":True}},support),403)
        self.assertEqual(self.code(self.admin,"/admin/api/admins",None,support),403)
        self.admin("/admin/api/admins/create",{"name":"mod2","password":"mod-password-1234","role":"support"})
        helper_id=[x for x in self.admin("/admin/api/admins")["admins"] if x["name"]=="helper"][0]["id"]
        self.admin("/admin/api/admins/disable",{"id":helper_id})
        self.assertEqual(self.code(self.get,"/admin/api/me",support),401)
        own_id=self.get("/admin/api/me",self.owner)["admin"]["id"]
        self.assertEqual(self.code(self.admin,"/admin/api/admins/disable",{"id":own_id}),409)

    def test_player_login_lockout_is_stored(self):
        for _ in range(admin_api.PLAYER_LOCK_FAILS):
            self.assertEqual(self.code(self.post,"/login",{"name":"Alice","password":"wrong-password-0"}),401)
        self.assertEqual(self.code(self.post,"/login",{"name":"Alice","password":"correct-password"}),429)
        # stored in the database, so a second server instance sees the same lock
        other=Game(self.game.path,test_payments=True)
        self.assertEqual(self.code(other.dispatch,"POST","/login",{"name":"alice","password":"correct-password"},"",self.now),429)
        self.now+=admin_api.PLAYER_LOCK_SECONDS+1
        self.assertTrue(self.post("/login",{"name":"Alice","password":"correct-password"})["token"])
        self.assertEqual(self.get("/me",self.a)["player"]["name"],"Alice")           # old session untouched

    def test_admin_two_factor(self):
        self.assertEqual(admin_api.totp("GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ",59//30),"287082")   # RFC 6238 test vector
        setup=self.admin("/admin/api/totp/setup",{})
        self.assertTrue(setup["uri"].startswith("otpauth://totp/"))
        self.assertEqual(self.code(self.admin,"/admin/api/totp/enable",{"code":"000000"}),400)
        self.admin("/admin/api/totp/enable",{"code":admin_api.totp(setup["secret"],self.now//30)})
        self.assertTrue(self.get("/admin/api/me",self.owner)["admin"]["totp"])
        login={"name":"owner1","password":"owner-password-123"}
        with self.assertRaises(APIError) as ctx: self.post("/admin/api/login",login)
        self.assertEqual((ctx.exception.status,ctx.exception.extra),(401,{"code_required":True}))
        self.now+=60
        code=admin_api.totp(setup["secret"],self.now//30)
        self.assertTrue(self.post("/admin/api/login",dict(login,code=code))["token"])
        self.assertEqual(self.code(self.post,"/admin/api/login",dict(login,code=code)),401)   # a code works once
        self.assertEqual(self.code(self.admin,"/admin/api/totp/disable",{"password":"wrong-password-0"}),401)
        helper_id=[x for x in self.admin("/admin/api/admins")["admins"] if x["name"]=="helper"][0]["id"]
        self.assertEqual(self.code(self.admin,"/admin/api/admins/reset_totp",{"id":helper_id},self.post("/admin/api/login",{"name":"helper","password":"helper-password-123"})["token"]),403)
        self.admin("/admin/api/totp/disable",{"password":"owner-password-123"})
        self.assertTrue(self.post("/admin/api/login",login)["token"])
        # a server can demand 2FA: then admins without it may only set it up
        support=self.post("/admin/api/login",{"name":"helper","password":"helper-password-123"})["token"]
        os.environ["DESTROY_REQUIRE_TOTP"]="1"
        try:
            self.assertEqual(self.code(self.get,"/admin/api/overview",support),403)
            self.assertTrue(self.get("/admin/api/me",support)["totp_required"])
            secret=self.admin("/admin/api/totp/setup",{},support)["secret"]
            self.admin("/admin/api/totp/enable",{"code":admin_api.totp(secret,self.now//30)},support)
            self.assertIsInstance(self.get("/admin/api/overview",support),dict)
            self.assertEqual(self.code(self.admin,"/admin/api/totp/disable",{"password":"helper-password-123"},support),409)
        finally:
            del os.environ["DESTROY_REQUIRE_TOTP"]

    def test_wsgi_entry(self):
        import io
        app=server.wsgi_app(self.game,{"https://game.example"},True)
        def call(method,path,body=None,headers=None):
            data=b"" if body is None else json.dumps(body).encode()
            environ={"REQUEST_METHOD":method,"PATH_INFO":path,"QUERY_STRING":"","REMOTE_ADDR":"203.0.113.9",
                "CONTENT_LENGTH":str(len(data)),"wsgi.input":io.BytesIO(data),"HTTP_HOST":"api.example"}
            environ.update(headers or {})
            seen={}
            def start(status,headers): seen["status"]=status; seen["headers"]=dict(headers)
            out=b"".join(app(environ,start))
            return int(seen["status"][:3]),seen["headers"],out
        status,headers,out=call("GET","/health")
        self.assertEqual((status,json.loads(out)["status"]),(200,"ok"))
        status,headers,out=call("POST","/login",{"name":"Alice","password":"correct-password"},{"HTTP_ORIGIN":"https://game.example"})
        self.assertEqual((status,headers["Access-Control-Allow-Origin"]),(200,"https://game.example"))
        self.assertEqual(call("GET","/me",None,{"HTTP_ORIGIN":"https://evil.example"})[0],403)
        self.assertEqual(call("OPTIONS","/login",None,{"HTTP_ORIGIN":"https://game.example"})[0],204)
        status,headers,out=call("GET","/admin")
        self.assertEqual(status,200)
        self.assertEqual(headers["X-Frame-Options"],"DENY")
        self.assertEqual(call("GET","/me")[0],401)
        hidden=server.wsgi_app(self.game,set(),False)                                 # admin not remote: hidden
        environ={"REQUEST_METHOD":"GET","PATH_INFO":"/admin","QUERY_STRING":"","REMOTE_ADDR":"203.0.113.9","wsgi.input":io.BytesIO(b"")}
        seen=[]
        hidden(environ,lambda status,headers: seen.append(status))
        self.assertTrue(seen[0].startswith("404"))

    def test_admin_player_tools(self):
        alice=self.pid(self.a)
        self.post("/save",{"data":SAVE,"base_rev":0},self.a)
        self.post("/save",{"data":dict(SAVE,coins=7),"base_rev":1},self.a)
        found=self.admin("/admin/api/players",None,query={"q":["ali"]})
        self.assertEqual((found["total"],found["players"][0]["name"],found["players"][0]["save_rev"]),(1,"Alice",2))
        self.assertEqual(self.admin("/admin/api/players",None,query={"q":["%"]})["total"],0)    # LIKE wildcards are escaped
        detail=self.admin("/admin/api/player",None,query={"id":[str(alice)]})
        self.assertEqual((detail["save_summary"]["coins"],len(detail["saves"]),detail["active_days_30"]),(7,2,1))
        detail=self.admin("/admin/api/player/restore_save",{"id":alice,"rev":1})
        self.assertEqual((detail["saves"][0]["rev"],detail["save_summary"]["coins"]),(3,120))
        self.admin("/admin/api/player/grant",{"id":alice,"item":"mech_magma"})
        self.assertEqual(self.get("/shop",self.a)["owned"],["mech_magma"])
        self.assertEqual(self.code(self.admin,"/admin/api/player/grant",{"id":alice,"item":"coins"}),400)
        self.admin("/admin/api/player/revoke",{"id":alice,"item":"mech_magma"})
        self.assertEqual(self.get("/shop",self.a)["owned"],[])
        temp=self.admin("/admin/api/player/reset_password",{"id":alice})["temporary_password"]
        self.assertEqual(self.code(self.get,"/me",self.a),401)
        self.a=self.post("/login",{"name":"Alice","password":temp})["token"]
        self.admin("/admin/api/player/rename",{"id":alice,"name":"Alice_2"})
        self.assertEqual(self.code(self.admin,"/admin/api/player/rename",{"id":alice,"name":"Bobby"}),409)
        export=self.admin("/admin/api/player/export",None,query={"id":[str(alice)]})
        self.assertEqual(export["player"]["name"],"Alice_2")
        self.assertEqual(self.code(self.admin,"/admin/api/player/delete",{"id":alice,"confirm":"Alice"}),400)
        self.admin("/admin/api/player/delete",{"id":alice,"confirm":"Alice_2"})
        actions=[e["action"] for e in self.admin("/admin/api/audit")["entries"]]
        for action in ("restore_save","grant","revoke","reset_password","rename","export","delete"):
            self.assertIn(action,actions)
        overview=self.admin("/admin/api/overview")
        self.assertEqual((overview["players"],overview["deleted"],overview["new_today"],len(overview["series_new"])),(1,1,2,14))

    def test_admin_statistics(self):
        day=86400; a,b=self.pid(self.a),self.pid(self.b); today=self.now//day
        with self.game.connect() as db:
            db.execute("DELETE FROM activity")
            db.execute("UPDATE players SET created=?",(self.now-8*day,))
            for pid,ago in ((a,8),(b,8),(a,7),(b,7),(a,1),(a,0)): db.execute("INSERT INTO activity(day,player) VALUES(?,?)",(today-ago,pid))
            def order(name,provider,status,ago,cents=399,refunded=None):
                db.execute("INSERT INTO orders(id,player,product,price_cents,currency,provider,status,created,completed,refunded,provider_ref) VALUES(?,?,?,?,?,?,?,?,?,?,?)",(name,a,"supporter_pack",cents,"EUR",provider,status,self.now-ago*day,self.now-ago*day,refunded,"GPA."+name))
            order("o1","google","paid",0); order("o2","google","paid",2,199); order("o3","google","paid",9,100)
            order("o4","google","refunded",3,500,self.now); order("o5","test","paid",0); order("o6","google_test","paid",0)
        s=self.admin("/admin/api/stats",query={"days":["7"]})
        self.assertEqual((s["now"]["income_cents"],s["now"]["orders"],s["now"]["buyers"],s["now"]["refunded"]),(598,2,1,1))
        self.assertEqual((s["before"]["income_cents"],s["before"]["new"],s["now"]["new"]),(100,2,0))
        self.assertEqual((s["now"]["active"],len(s["series_income"]),s["series_income"][-1]["value"],s["series_income"][-3]["value"]),(1,7,399,199))
        self.assertEqual([(r["day"],r["players"],r["returned"]) for r in s["returning"]],[(1,2,2),(7,2,1),(30,0,0)])
        self.assertEqual([(p["id"],p["count"],p["total"]) for p in s["products"]],[("supporter_pack",2,598)])
        self.assertEqual(self.code(self.admin,"/admin/api/stats",None,None,{"days":["8"]}),400)
        # the books: real money only, no names, and it is noted who took them
        import time
        month=time.strftime("%Y-%m",time.gmtime(self.now))
        books=self.admin("/admin/api/orders/export",{"month":month})
        self.assertEqual({o["id"] for o in books["orders"]},{"o1","o2","o3","o4"})
        self.assertNotIn("Alice",str(books))
        self.assertEqual(self.admin("/admin/api/orders/export",{"month":"2027-12"})["orders"],[])
        for bad in ("2027","x",None,5): self.assertEqual(self.code(self.admin,"/admin/api/orders/export",{"month":bad}),400)
        self.assertIn("orders_export",str(self.admin("/admin/api/audit")))
        state=self.admin("/admin/api/system")
        self.assertEqual((state["rows"]["players"],state["rows"]["orders"]),(2,6))
        self.assertGreater(state["database_bytes"],0)
        helper=self.post("/admin/api/login",{"name":"helper","password":"helper-password-123"})["token"]
        for path in ("stats","system"): self.assertEqual(self.code(self.admin,"/admin/api/"+path,None,helper),403)
        self.assertEqual(self.code(self.admin,"/admin/api/orders/export",{"month":month},helper),403)

    def test_admin_guild_and_world_boss_moderation(self):
        gid=self.post("/guild/create",{"name":"Bad Name"},self.a)["guild_id"]
        self.post("/worldboss/hit",{"damage":2000},self.a)
        self.admin("/admin/api/guild/rename",{"id":gid,"name":"Guild 1"})
        self.assertEqual(self.get("/me",self.a)["guild"]["name"],"Guild 1")
        self.admin("/admin/api/player/clear_world_boss",{"id":self.pid(self.a)})
        self.assertEqual(self.get("/worldboss",self.a)["damage"],0)
        self.admin("/admin/api/guild/disband",{"id":gid})
        self.assertIsNone(self.get("/me",self.a)["guild"])
        self.assertEqual(self.admin("/admin/api/guilds")["guilds"],[])

class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import socket
        cls.tmp=tempfile.TemporaryDirectory()
        sock=socket.socket(); sock.bind(("127.0.0.1",0)); cls.port=sock.getsockname()[1]; sock.close()
        cls.thread=threading.Thread(target=server.serve,args=(testdb.target(cls.tmp.name,"http.db"),"127.0.0.1",cls.port,set(),True),daemon=True)
        cls.thread.start()
        import time
        for _ in range(50):
            try: urllib.request.urlopen("http://127.0.0.1:%d/health" % cls.port,timeout=1); break
            except OSError: time.sleep(0.1)
    def call(self,path,body=None,token=""):
        req=urllib.request.Request("http://127.0.0.1:%d%s" % (self.port,path),data=None if body is None else json.dumps(body).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+token})
        try:
            with urllib.request.urlopen(req,timeout=5) as r: return r.status,dict(r.headers),r.read()
        except urllib.error.HTTPError as e: return e.code,dict(e.headers),e.read()
    def test_dashboard_files_have_strict_headers(self):
        for path in ("/admin","/admin/app.js","/admin/style.css"):
            status,headers,data=self.call(path)
            self.assertEqual(status,200)
            self.assertIn("script-src 'self'",headers["Content-Security-Policy"])
            self.assertEqual(headers["X-Frame-Options"],"DENY")
        self.assertNotIn(b"<script>",self.call("/admin")[2])          # no inline script
    def test_conflict_details_and_save_size(self):
        token=json.loads(self.call("/register",{"name":"Httpuser","password":"correct-password"})[2])["token"]
        self.assertEqual(self.call("/save",{"data":SAVE,"base_rev":0},token)[0],200)
        status,_,data=self.call("/save",{"data":SAVE,"base_rev":0},token)
        self.assertEqual((status,json.loads(data)["rev"]),(409,1))
        big=dict(SAVE,blob="x"*20000)                                # bigger than other requests may be
        self.assertEqual(self.call("/save",{"data":big,"base_rev":1},token)[0],200)
        self.assertEqual(self.call("/guild/create",{"name":"x"*20000},token)[0],413)
    def test_local_client_check(self):
        self.assertTrue(server.local_client("127.0.0.1"))
        self.assertFalse(server.local_client("192.168.1.20"))

if __name__=="__main__": unittest.main()
