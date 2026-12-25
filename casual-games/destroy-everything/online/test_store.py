import json,tempfile,unittest
import testdb
import admin_api,community,services,store
from server import Game,APIError,respond,SITE_FILES

DEVICE="device-0001"
PACKAGE={"id":"starter_pack","title_de":"Starterpaket","title_en":"Starter pack","pay":"eur","price":299,"items":["mech_neon","blast_neon"],"active":True}

class Base(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.game=Game(testdb.target(self.tmp.name,"test.db"),test_payments=True)
        self.now=1_800_000_000
        self.a,self.b,self.c=[self.post("/register",{"name":n,"password":"correct-password"})["token"] for n in ("Alice","Bobby","Carla")]
        with self.game.connect() as db:
            admin_api.create_admin(db,"owner1","owner-password-123","owner",self.now)
            admin_api.create_admin(db,"helper","helper-password-123","support",self.now)
        self.owner=self.post("/admin/api/login",{"name":"owner1","password":"owner-password-123"})["token"]
        self.helper=self.post("/admin/api/login",{"name":"helper","password":"helper-password-123"})["token"]
        self.admin("config",{"changes":{"shop_enabled":True}})
    def tearDown(self): self.tmp.cleanup()
    def post(self,path,body,token=""): return self.game.dispatch("POST",path,body,token,self.now)
    def get(self,path,token="",**query): return self.game.dispatch("GET",path,token=token,now=self.now,query={k:[str(v)] for k,v in query.items()})
    def admin(self,path,body=None,token=None,**query):
        token=token or self.owner
        return self.post("/admin/api/"+path,body,token) if body is not None else self.get("/admin/api/"+path,token,**query)
    def code(self,status,fn,*args,**named):
        with self.assertRaises(APIError) as ctx: fn(*args,**named)
        self.assertEqual(ctx.exception.status,status,ctx.exception.message)
        return ctx.exception
    def pid(self,token): return self.get("/me",token)["player"]["id"]
    def claim_all(self,token):
        return [self.post("/inbox/claim",{"id":g["id"],"device":DEVICE},token)["reward"] for g in self.get("/inbox",token)["gifts"]]

class LookTests(Base):
    def test_others_see_the_worn_look_and_only_owned_ones_count(self):
        a,b=self.a,self.b
        self.assertEqual(self.post("/look",{"mech":"mech_toxic","aura":"","beam":"beam_toxic"},a)["look"],{"mech":"mech_toxic","beam":"beam_toxic"})
        self.assertEqual(self.post("/look",{"mech":"mech_original"},a)["look"],{})
        self.code(400,self.post,"/look",{"mech":"aura_ice"},a)
        self.code(400,self.post,"/look",{"mech":["x"]},a)
        self.code(403,self.post,"/look",{"mech":"mech_neon"},a)
        order=self.post("/shop/order",{"product":"skin_neon"},a)["order"]
        self.post("/shop/test/complete",{"order":order},a)
        self.post("/look",{"mech":"mech_neon"},a)
        self.post("/scores",{"board":"score_week","value":900},a)
        seen=self.get("/scores",b,board="score_week")["scores"][0]
        self.assertEqual((seen["name"],seen["look"]),("Alice",{"mech":"mech_neon"}))
        self.post("/match/find",{},a)
        match=self.post("/match/find",{},b)["match"]
        self.assertEqual((match["look_a"],match["look_b"]),({"mech":"mech_neon"},{}))
        self.admin("order/refund",{"id":order})
        self.assertEqual(self.get("/scores",b,board="score_week")["scores"][0]["look"],{})
        self.code(403,self.post,"/look",{"mech":"mech_neon"},a)

class ShopTests(Base):
    def test_catalogue_is_editable(self):
        self.assertEqual(len(self.admin("products")["products"]),len(store.STARTER))
        self.admin("product/save",dict(PACKAGE,create=True))
        shop={p["id"]:p for p in self.get("/shop",self.a)["products"]}
        self.assertEqual((shop["starter_pack"]["price"],shop["starter_pack"]["items"],shop["starter_pack"]["left"]),(299,["mech_neon","blast_neon"],1))
        self.code(409,self.admin,"product/save",dict(PACKAGE,create=True))
        order=self.post("/shop/order",{"product":"starter_pack","price":299},self.a)
        # price and contents change afterwards: the order keeps what the buyer saw
        self.admin("product/save",dict(PACKAGE,price=399,items=["mech_magma"]))
        self.code(409,self.post,"/shop/order",{"product":"starter_pack","price":299},self.b)
        self.assertEqual(self.post("/shop/test/complete",{"order":order["order"]},self.a)["owned"],["blast_neon","mech_neon"])
        self.code(409,self.admin,"product/delete",{"id":"starter_pack"})           # already sold
        self.admin("product/save",dict(PACKAGE,active=False))
        self.assertNotIn("starter_pack",[p["id"] for p in self.get("/shop",self.b)["products"]])
        self.code(400,self.post,"/shop/order",{"product":"starter_pack"},self.b)
        self.admin("product/delete",{"id":"skin_chrome"})
        self.assertNotIn("skin_chrome",[p["id"] for p in self.admin("products")["products"]])
        entries=[e["action"] for e in self.admin("audit")["entries"]]
        self.assertTrue({"product_create","product_change","product_delete"}<=set(entries))
        # a restart does not bring deleted products back
        again=Game(self.game.path,test_payments=True) if not str(self.game.path).startswith("postgres") else self.game
        with again.connect() as db: self.assertIsNone(store.product(db,"skin_chrome"))

    def test_money_only_buys_looks(self):
        for change in ({"coins":1},{"crystals":5},{"scrap":1},{"price":0},{"price":1.99},{"items":["sword_9"]},{"items":[]},{"items":["mech_neon","mech_neon"]},{"id":"Bad ID"},{"title_de":""},{"badge":"sale"},{"pay":"lootbox"},{"starts":20,"ends":10}):
            self.code(400,self.admin,"product/save",dict(PACKAGE,**change))
        self.code(403,self.admin,"product/save",PACKAGE,self.helper)
        self.code(403,self.admin,"product/delete",{"id":"skin_neon"},self.helper)

    def test_time_window_and_game_currency(self):
        self.admin("product/save",dict(PACKAGE,id="weekend_box",pay="coins",price=5000,items=["aura_ember"],crystals=5,per_player=2,starts=self.now+3600,ends=self.now+7200))
        self.assertNotIn("weekend_box",[p["id"] for p in self.get("/shop",self.a)["products"]])
        self.now+=3600
        self.code(400,self.post,"/shop/order",{"product":"weekend_box"},self.a)      # not a real-money product
        for left in (1,0):
            answer=self.post("/shop/claim",{"product":"weekend_box","price":5000},self.a)
            self.assertEqual((answer["pay"],answer["price"]),("coins",5000))
            self.assertEqual([p["left"] for p in self.get("/shop",self.a)["products"] if p["id"]=="weekend_box"],[left])
        self.code(409,self.post,"/shop/claim",{"product":"weekend_box"},self.a)
        self.assertEqual(self.claim_all(self.a),[{"items":["aura_ember"],"coins":0,"crystals":5,"scrap":0}]*2)
        self.assertIn("aura_ember",self.get("/shop",self.a)["owned"])
        self.code(409,self.admin,"order/refund",{"id":self.get("/account",self.a)["orders"][0]["id"]})
        self.now+=3600
        self.code(400,self.post,"/shop/claim",{"product":"weekend_box"},self.b)
        self.code(400,self.post,"/shop/claim",{"product":"skin_neon"},self.b)        # money products need an order

    def again(self,seconds):
        """Time goes by; long pauses end the sessions, so everybody signs in again."""
        self.now+=seconds
        self.a=self.post("/login",{"name":"Alice","password":"correct-password"})["token"]
        self.owner=self.post("/admin/api/login",{"name":"owner1","password":"owner-password-123"})["token"]

    def shop(self,token=None): return {p["id"]:p for p in self.get("/shop",token or self.a)["products"]}

    def test_sets_say_what_the_parts_cost(self):
        shop=self.shop()
        price=lambda pid: sum(shop[i]["price"] for i in shop[pid]["separately"])
        self.assertEqual(sorted(shop["set_neon"]["separately"]),["fx_neon","glow_neon","skin_neon"])
        self.assertEqual(price("set_neon"),597)
        # the cheapest other way counts: three sets, not nine single parts
        self.assertEqual(sorted(shop["collector_pack"]["separately"]),["set_chrome","set_magma","set_neon"])
        for pid in ("set_solar","supporter_pack","pass_premium_s1","skin_neon"): self.assertEqual(shop[pid]["separately"],[],pid)
        # one part is no longer sold: nothing to compare with
        self.admin("product/delete",{"id":"glow_neon"})
        self.assertEqual(self.shop()["set_neon"]["separately"],[])
        # no set may cost more than its parts
        self.admin("product/save",dict(self.admin_product("set_magma"),price=699))
        self.assertEqual(self.shop()["set_magma"]["separately"],[])

    def admin_product(self,pid): return next(p for p in self.admin("products")["products"] if p["id"]==pid)

    def test_price_promotion(self):
        base=self.admin_product("set_neon"); day=86400
        for bad in ({"promo_price":399},{"promo_price":20},{"promo_ends":self.now+32*day},{"promo_ends":self.now+60}):
            self.code(400,self.admin,"product/save",dict(base,**dict({"promo_price":299,"promo_starts":self.now,"promo_ends":self.now+7*day},**bad)))
        # The shop opened only now: cheaper, but no old price to cross out.
        self.admin("product/save",dict(base,promo_price=299,promo_starts=self.now,promo_ends=self.now+7*day))
        offer=self.shop()["set_neon"]
        self.assertEqual((offer["price"],offer["promo"],offer["was"],offer["promo_ends"]),(299,True,0,self.now+7*day))
        self.code(409,self.post,"/shop/order",{"product":"set_neon","price":399},self.a)
        order=self.post("/shop/order",{"product":"set_neon","price":299},self.a)
        self.assertEqual(order["price_cents"],299)
        self.again(7*day)
        offer=self.shop()["set_neon"]
        self.assertEqual((offer["price"],offer["promo"]),(399,False))
        # Too soon after the last promotion: 299 was the lowest price of the 30 days before.
        self.admin("product/save",dict(base,promo_price=349,promo_starts=self.now+10*day,promo_ends=self.now+12*day))
        self.again(11*day)
        self.assertEqual(self.shop()["set_neon"]["was"],0)
        # making it longer keeps its answer
        self.admin("product/save",dict(self.admin_product("set_neon"),promo_ends=self.now+3*day))
        self.again(3*day)
        # A steady price for 30 days may be crossed out.
        self.admin("product/save",dict(base,promo_price=299,promo_starts=self.now+31*day,promo_ends=self.now+33*day))
        self.again(32*day)
        self.assertEqual((self.shop()["set_neon"]["price"],self.shop()["set_neon"]["was"]),(299,399))
        # Raising the price first and lowering it again shows no saving.
        self.admin("product/save",dict(self.admin_product("skin_neon"),price=499))
        self.admin("product/save",dict(self.admin_product("skin_neon"),promo_price=199,promo_starts=self.now,promo_ends=self.now+day))
        self.assertEqual((self.shop()["skin_neon"]["price"],self.shop()["skin_neon"]["was"]),(199,0))
        self.assertEqual(self.get("/config")["spotlight"][0]["why"],"promo")

    def test_event_offers_follow_the_event(self):
        event={"title_de":"Winter","title_en":"Winter","starts":self.now+3600,"ends":self.now+3*86400,"coin_bonus":0,"theme":"winter"}
        self.assertNotIn("event_winter",self.shop())
        self.code(400,self.admin,"event/save",dict(event,theme="easter"))
        self.code(400,self.admin,"product/save",dict(PACKAGE,theme="easter"))
        number=self.admin("event/save",event)["id"]
        self.assertNotIn("event_winter",self.shop()); self.assertTrue(self.admin_product("event_winter")["theme_planned"])
        self.again(3600)
        shop=self.shop()
        self.assertEqual((shop["event_winter"]["ends"],shop["gift_winter"]["pay"]),(event["ends"],"free")); self.assertNotIn("event_summer",shop)
        self.assertEqual([x["why"] for x in self.get("/config")["spotlight"]],["gift","event","new"])
        self.assertEqual([p["ends"] for p in self.get("/site")["products"] if p["id"]=="event_winter"],[event["ends"]])
        self.post("/shop/claim",{"product":"gift_winter","price":0},self.a)
        self.code(409,self.post,"/shop/claim",{"product":"gift_winter","price":0},self.a)
        self.claim_all(self.a)
        self.assertEqual(self.get("/shop",self.a)["owned"],["beam_winter"])
        self.admin("config",{"changes":{"spotlight":False}}); self.assertEqual(self.get("/config")["spotlight"],[])
        self.admin("config",{"changes":{"spotlight":True}})
        self.admin("event/save",dict(event,id=number,active=False))
        self.assertNotIn("event_winter",self.shop())
        self.code(400,self.post,"/shop/order",{"product":"event_winter"},self.a)
        self.admin("event/save",dict(event,id=number)); self.again(event["ends"]-self.now)
        self.assertNotIn("event_winter",self.shop())
        # what was collected stays
        self.assertEqual(self.get("/shop",self.a)["owned"],["beam_winter"])

    def test_older_database_gets_the_new_offers_once(self):
        with self.game.connect() as db:
            db.execute("DELETE FROM products WHERE id NOT IN (%s)" % ",".join("?"*len(store.FIRST)),store.FIRST)
            db.execute("DELETE FROM products WHERE id='skin_magma'"); db.execute("UPDATE products SET price=149 WHERE id='skin_neon'")
            db.execute("DELETE FROM config WHERE key='catalogue_sets'")
            store.migrate(db,self.now); store.migrate(db,self.now)
            there={p["id"]:p for p in store.products(db)}
            self.assertEqual(set(there),{p[0] for p in store.STARTER}-{"skin_magma"})
            self.assertEqual(there["skin_neon"]["price"],149)
            db.execute("DELETE FROM products WHERE id='set_solar'"); store.migrate(db,self.now)
            self.assertIsNone(store.product(db,"set_solar"))

    def test_refund_keeps_looks_from_other_sources(self):
        self.admin("gift/send",{"player":self.pid(self.a),"title_de":"Danke","title_en":"Thanks","items":["beam_rainbow"]})
        self.claim_all(self.a)
        order=self.post("/shop/order",{"product":"supporter_pack"},self.a)["order"]
        self.post("/shop/test/complete",{"order":order},self.a)
        self.admin("order/refund",{"id":order})
        self.assertEqual(self.get("/shop",self.a)["owned"],["beam_rainbow"])

    def test_old_item_names_are_moved(self):
        pid=self.pid(self.a)
        with self.game.connect() as db:
            db.execute("INSERT INTO entitlements(player,item,source,granted) VALUES(?,?,?,?)",(pid,"skin_neon","order:o_old",1))
            store.migrate(db,self.now)
        self.assertEqual(self.get("/shop",self.a)["owned"],["mech_neon"])

class VoucherTests(Base):
    def test_single_code(self):
        self.code(403,self.admin,"voucher/create",{"code":"BETA2026","title":"Beta","coins":500},self.helper)
        self.assertEqual(self.admin("voucher/create",{"code":"beta 2026","title":"Danke fürs Testen","coins":500,"items":["mech_magma"],"max_uses":2})["codes"],["BETA-2026"])
        self.code(409,self.admin,"voucher/create",{"code":"BETA-2026","title":"Beta","coins":1})
        self.assertEqual(self.post("/voucher/redeem",{"code":" beta-2026 "},self.a)["reward"]["coins"],500)
        self.code(409,self.post,"/voucher/redeem",{"code":"BETA-2026"},self.a)
        self.assertEqual(self.claim_all(self.a),[{"items":["mech_magma"],"coins":500,"crystals":0,"scrap":0}])
        self.assertIn("mech_magma",self.get("/me",self.a)["owned"])
        self.post("/voucher/redeem",{"code":"BETA-2026"},self.b)
        self.code(410,self.post,"/voucher/redeem",{"code":"BETA-2026"},self.c)
        entry=self.admin("vouchers")["vouchers"][0]
        self.assertEqual((entry["uses"],entry["max_uses"],entry["created_by"]),(2,2,"owner1"))
        self.assertEqual({u["name"] for u in self.admin("voucher/uses",code="BETA-2026")["uses"]},{"Alice","Bobby"})
    def test_batch_expiry_and_switch_off(self):
        codes=self.admin("voucher/create",{"code":"XMAS","title":"Weihnachten","crystals":10,"count":25,"expires":self.now+100})["codes"]
        self.assertEqual((len(set(codes)),all(c.startswith("XMAS-") for c in codes)),(25,True))
        self.post("/voucher/redeem",{"code":codes[0]},self.a)
        self.code(410,self.post,"/voucher/redeem",{"code":codes[0]},self.b)
        batch=self.admin("vouchers")["vouchers"][0]["batch"]
        self.assertEqual(self.admin("voucher/active",{"batch":batch,"active":False})["count"],25)
        self.code(404,self.post,"/voucher/redeem",{"code":codes[1]},self.b)
        self.admin("voucher/active",{"code":codes[1],"active":True})
        self.now+=101
        self.code(410,self.post,"/voucher/redeem",{"code":codes[1]},self.b)
        for bad in ({"title":"Leer"},{"title":"Zu viel","coins":10**9},{"title":"Alt","coins":1,"expires":5},{"title":"X","coins":1,"code":"??"},{"title":"X","coins":1,"count":501}):
            self.code(400,self.admin,"voucher/create",bad)
    def test_guessing_is_limited(self):
        for _ in range(8): self.code(404,self.post,"/voucher/redeem",{"code":"WRONG-CODE"},self.a)
        self.code(429,self.post,"/voucher/redeem",{"code":"WRONG-CODE"},self.a)
        self.code(404,self.post,"/voucher/redeem",{"code":"WRONG-CODE"},self.b)

class InboxTests(Base):
    def test_gift_once_and_repeatable_on_the_same_device(self):
        gift=self.admin("gift/send",{"everyone":True,"title_de":"Hallo","title_en":"Hello","coins":100,"text_de":"Viel Spaß"})["gift"]
        self.assertEqual(self.get("/me",self.a)["inbox"],1)
        first=self.post("/inbox/claim",{"id":gift,"device":DEVICE},self.a)
        self.assertEqual((first["reward"]["coins"],first["again"]),(100,False))
        self.assertTrue(self.post("/inbox/claim",{"id":gift,"device":DEVICE},self.a)["again"])
        self.code(409,self.post,"/inbox/claim",{"id":gift,"device":"device-0002"},self.a)
        self.assertEqual(self.get("/inbox",self.a)["gifts"],[])
        self.assertEqual(len(self.get("/inbox",self.b)["gifts"]),1)
        private=self.admin("gift/send",{"player":self.pid(self.b),"title_de":"Nur du","title_en":"Only you"})["gift"]
        self.code(404,self.post,"/inbox/claim",{"id":private,"device":DEVICE},self.a)
        self.admin("gift/stop",{"id":gift})
        self.assertEqual([g["id"] for g in self.get("/inbox",self.b)["gifts"]],[private])
        self.code(410,self.post,"/inbox/claim",{"id":gift,"device":DEVICE},self.b)
        self.assertEqual({g["id"]:g["claims"] for g in self.admin("gifts")["gifts"]},{gift:1,private:0})
        for bad in ({"title_de":"X","title_en":"X"},{"everyone":True,"title_de":"","title_en":"X"},{"everyone":True,"title_de":"X","title_en":"X","crystals":-5}):
            self.code(400,self.admin,"gift/send",bad)
        self.code(403,self.admin,"gift/send",{"everyone":True,"title_de":"X","title_en":"X"},self.helper)

class CommunityTests(Base):
    def test_support_conversation(self):
        ticket=self.post("/support/new",{"topic":"bug","subject":"Spiel hängt","text":"Nach dem Boss bleibt das Bild stehen."},self.a)["ticket"]
        self.code(404,self.post,"/support/reply",{"id":ticket,"text":"fremd"},self.b)
        self.assertEqual(self.admin("tickets",None,self.helper)["tickets"][0]["name"],"Alice")
        self.now+=60
        self.admin("ticket/reply",{"id":ticket,"text":"Danke, wir schauen nach."},self.helper)
        mine=self.get("/support",self.a)["tickets"][0]
        self.assertEqual((mine["status"],mine["unread"],[m["author"] for m in mine["messages"]]),("answered",True,["player","support"]))
        self.assertNotIn("admin_name",mine["messages"][1])                      # staff names stay internal
        self.assertEqual(self.get("/account",self.a)["answers"],1)
        self.post("/support/seen",{"id":ticket},self.a)
        self.assertEqual(self.get("/account",self.a)["answers"],0)
        self.post("/support/reply",{"id":ticket,"text":"Super!"},self.a)
        self.assertEqual(self.admin("tickets",status="open")["counts"],{"open":1})
        self.admin("ticket/status",{"id":ticket,"status":"closed"},self.helper)
        self.assertEqual(self.get("/support",self.a)["tickets"][0]["status"],"closed")
        for _ in range(8): self.post("/support/reply",{"id":ticket,"text":"noch da?"},self.a)
        self.code(429,self.post,"/support/reply",{"id":ticket,"text":"noch da?"},self.a)
        self.code(400,self.post,"/support/new",{"topic":"x","subject":"abc","text":"defghij"},self.b)
    def test_block_and_report(self):
        alice,bob=self.pid(self.a),self.pid(self.b)
        self.post("/friends/request",{"player":bob},self.a); self.post("/friends/accept",{"player":alice},self.b)
        self.post("/block",{"player":alice},self.b)
        self.assertEqual(self.get("/friends",self.a)["friends"],[])
        self.code(403,self.post,"/friends/request",{"player":bob},self.a)
        self.assertEqual(self.get("/blocks",self.b)["blocked"][0]["name"],"Alice")
        # blocked players are never matched against each other
        self.post("/match/find",{},self.a)
        self.assertEqual(self.post("/match/find",{},self.b)["match"]["status"],"waiting")
        self.post("/unblock",{"player":alice},self.b)
        self.post("/friends/request",{"player":bob},self.a)
        self.post("/report",{"kind":"player","target":bob,"reason":"name","text":"Anstößig"},self.a)
        self.post("/report",{"kind":"player","target":bob,"reason":"name"},self.a)        # counted once
        report=self.admin("reports",None,self.helper)["reports"]
        self.assertEqual((len(report),report[0]["copy"],report[0]["reporter_name"]),(1,"Bobby","Alice"))
        self.admin("report/handle",{"id":report[0]["id"],"action":"done"},self.helper)
        self.assertEqual(self.admin("reports")["reports"],[])
        self.code(400,self.post,"/report",{"kind":"player","target":bob,"reason":"why"},self.a)
    def test_guild_life(self):
        gid=self.post("/guild/create",{"name":"Abrissbirnen"},self.a)["guild_id"]
        self.post("/guild/settings",{"about":"Wir reißen alles ab","approval":True},self.a)
        found=self.post("/guild/find",{"name":"abriss"},self.b)["guilds"][0]
        self.assertEqual((found["about"],found["approval"],found["members"]),("Wir reißen alles ab",True,1))
        self.assertTrue(self.post("/guild/join",{"id":gid},self.b)["asked"])
        self.assertEqual(self.get("/guild/home",self.b)["asked"]["name"],"Abrissbirnen")
        bob=self.pid(self.b)
        self.code(404,self.post,"/guild/accept",{"player":bob},self.b)
        self.assertEqual(self.get("/guild/home",self.a)["requests"][0]["id"],bob)
        self.post("/guild/accept",{"player":bob},self.a)
        self.post("/guild/post",{"text":"Heute 20 Uhr Weltboss!"},self.b)
        for bad in ("schau auf www.betrug.de","https://x.y","", "x"*201): self.code(400,self.post,"/guild/post",{"text":bad},self.b)
        home=self.get("/guild/home",self.a)
        self.assertEqual((home["posts"][0]["text"],home["roster"][1]["name"]),("Heute 20 Uhr Weltboss!","Bobby"))
        self.post("/report",{"kind":"post","target":home["posts"][0]["id"],"reason":"spam"},self.a)
        self.admin("report/handle",{"id":self.admin("reports")["reports"][0]["id"],"action":"remove_post"},self.helper)
        self.assertEqual(self.get("/guild/home",self.a)["posts"],[])
        self.code(403,self.post,"/guild/settings",{"about":"x","approval":False},self.b)
        # weekly guild goal: only for members who fought, once per tier
        self.code(403,self.post,"/guild/week/claim",{"tier":0},self.a)
        self.post("/worldboss/hit",{"damage":50000},self.a); self.post("/worldboss/hit",{"damage":15000},self.a)
        self.assertEqual(self.get("/guild/home",self.a)["week"]["ready"],[True,False,False])
        self.post("/guild/week/claim",{"tier":0},self.a)
        self.code(409,self.post,"/guild/week/claim",{"tier":0},self.a)
        self.code(409,self.post,"/guild/week/claim",{"tier":1},self.a)
        self.assertEqual(self.claim_all(self.a)[0]["coins"],1000)
        self.admin("guild/disband",{"id":gid})
        self.assertIsNone(self.get("/guild/home",self.b)["guild"])
    def test_world_boss_rewards(self):
        import server
        old=server.WORLD_BOSS_HP; server.WORLD_BOSS_HP=100_000
        try:
            self.code(409,self.post,"/worldboss/claim",{"tier":0},self.a)
            self.post("/worldboss/hit",{"damage":50000},self.a)
            self.post("/worldboss/claim",{"tier":0},self.a); self.post("/worldboss/claim",{"tier":1},self.a)
            self.code(409,self.post,"/worldboss/claim",{"tier":1},self.a)
            self.code(409,self.post,"/worldboss/claim",{"tier":2},self.a)
            self.code(409,self.post,"/worldboss/claim",{"tier":0},self.b)          # did not take part
            self.assertEqual(sum(r["crystals"] for r in self.claim_all(self.a)),6)
        finally: server.WORLD_BOSS_HP=old
    def test_score_boards(self):
        self.assertEqual(self.post("/scores",{"board":"endless_day","value":12},self.a),{"board":"endless_day","best":12,"rank":1})
        self.assertEqual(self.post("/scores",{"board":"endless_day","value":9},self.a)["best"],12)
        self.assertEqual(self.post("/scores",{"board":"endless_day","value":15},self.b)["rank"],1)
        self.assertEqual([s["name"] for s in self.get("/scores",self.a,board="endless_day")["scores"]],["Bobby","Alice"])
        self.assertEqual([s["name"] for s in self.get("/scores",self.a,board="endless_day",friends=1)["scores"]],["Alice"])
        for bad in ({"board":"endless_day","value":10**6},{"board":"x","value":1},{"board":"endless_day","value":True}): self.code(400,self.post,"/scores",bad,self.a)
        self.assertEqual(self.get("/site")["tops"]["endless_day"][0]["name"],"Bobby")
        self.admin("score/delete",{"player":self.pid(self.b),"board":"endless_day"})
        self.now+=10
        self.assertEqual(len(self.admin("scores",board="endless_day")["scores"]),1)
        self.now+=86400
        self.a=self.post("/login",{"name":"Alice","password":"correct-password"})["token"]
        self.assertEqual(self.get("/scores",self.a,board="endless_day")["scores"],[])       # a new day, a new board
    def test_live_events(self):
        event={"title_de":"Münzwochenende","title_en":"Coin weekend","starts":self.now-10,"ends":self.now+86400,"coin_bonus":50}
        eid=self.admin("event/save",event)["id"]
        self.assertEqual((self.get("/config")["events"][0]["coin_bonus"],self.get("/config")["events"][0]["running"]),(50,True))
        self.admin("event/save",dict(event,id=eid,active=False))
        self.assertEqual(self.get("/config")["events"],[])
        self.code(400,self.admin,"event/save",dict(event,coin_bonus=500)); self.code(400,self.admin,"event/save",dict(event,ends=self.now))
        self.admin("event/delete",{"id":eid})
        self.code(403,self.admin,"event/save",event,self.helper)

class AccountTests(Base):
    def test_recovery_code(self):
        made=self.post("/register",{"name":"Dora","password":"first-password"})
        self.assertRegex(made["recovery_code"],r"^([A-Z2-9]{4}-){5}[A-Z2-9]{4}$")
        self.code(401,self.post,"/recover",{"name":"Dora","code":"AAAA-AAAA-AAAA","new":"second-password"})
        back=self.post("/recover",{"name":"Dora","code":made["recovery_code"].lower(),"new":"second-password"})
        self.code(401,self.get,"/me",made["token"])                              # other sessions end
        self.assertNotEqual(back["recovery_code"],made["recovery_code"])
        self.code(401,self.post,"/recover",{"name":"Dora","code":made["recovery_code"],"new":"third-password1"})   # used up
        self.post("/login",{"name":"Dora","password":"second-password"})
        for _ in range(4): self.code(401,self.post,"/recover",{"name":"Dora","code":"AAAA-AAAA-AAAA","new":"second-password"})
        self.code(429,self.post,"/recover",{"name":"Dora","code":back["recovery_code"],"new":"second-password"})
        self.code(401,self.post,"/account/recovery",{"password":"wrong"},self.a)
        self.assertIn("recovery_code",self.post("/account/recovery",{"password":"correct-password"},self.a))
    def test_app_code_sign_in(self):
        start=self.post("/auth/device/start",{})
        self.assertRegex(start["code"],r"^[A-Z2-9]{4}-[A-Z2-9]{4}$")
        self.assertEqual(self.post("/auth/device/poll",{"secret":start["secret"]}),{"pending":True})
        self.code(404,self.post,"/auth/device/approve",{"code":"AAAA-AAAA"},self.a)
        self.post("/auth/device/approve",{"code":start["code"].lower().replace("-"," ")},self.a)
        self.code(404,self.post,"/auth/device/approve",{"code":start["code"]},self.b)      # nobody else can take it over
        token=self.post("/auth/device/poll",{"secret":start["secret"]})
        self.assertEqual(self.get("/me",token["token"])["player"]["name"],"Alice")
        self.assertEqual(token["expires"],self.now+30*86400)
        self.code(410,self.post,"/auth/device/poll",{"secret":start["secret"]})
        late=self.post("/auth/device/start",{}); self.now+=601
        self.code(410,self.post,"/auth/device/poll",{"secret":late["secret"]})
        self.code(404,self.post,"/auth/device/approve",{"code":late["code"]},self.a)
    def test_reserved_names_and_register_limit(self):
        for name in ("Admin_Max","SupportTeam","system1","deleted_5"): self.code(409,self.post,"/register",{"name":name,"password":"correct-password"})
        self.code(409,self.post,"/guild/create",{"name":"Admin Team"},self.a)
        for i in range(20): self.game.dispatch("POST","/register",{"name":"Mass%d" % i,"password":"correct-password"},"",self.now,client="203.0.113.9")
        self.code(429,self.game.dispatch,"POST","/register",{"name":"Mass99","password":"correct-password"},"",self.now,client="203.0.113.9")
        self.game.dispatch("POST","/register",{"name":"Mass99","password":"correct-password"},"",self.now,client="203.0.113.10")
        with self.game.connect() as db: self.assertFalse([r[0] for r in db.execute("SELECT key FROM login_failures") if "203.0" in r[0]])
    def test_deletion_removes_everything_written(self):
        alice=self.pid(self.a)
        self.post("/support/new",{"topic":"idea","subject":"Neuer Boss","text":"Ein Riesenkrake!"},self.a)
        self.post("/scores",{"board":"score_week","value":5000},self.a)
        self.post("/block",{"player":self.pid(self.b)},self.a)
        self.admin("gift/send",{"player":alice,"title_de":"Hallo","title_en":"Hello","coins":5}); self.claim_all(self.a)
        gid=self.post("/guild/create",{"name":"Solo"},self.a)["guild_id"]; self.post("/guild/post",{"text":"Hallo?"},self.a)
        export=self.get("/account/export",self.a)["community"]
        self.assertEqual((export["tickets"][0]["text"],export["scores"][0]["value"],export["guild_posts"][0]["text"]),("Ein Riesenkrake!",5000,"Hallo?"))
        self.post("/account/delete",{"password":"correct-password"},self.a)
        with self.game.connect() as db:
            for table,column in (("tickets","player"),("scores","player"),("blocks","player"),("gifts","player"),("gift_claims","player"),("guild_posts","player")):
                self.assertEqual(db.execute("SELECT COUNT(*) FROM %s WHERE %s=?" % (table,column),(alice,)).fetchone()[0],0,table)
    def test_checklist(self):
        steps={s["key"]:s["ok"] for s in self.admin("overview")["checklist"]}
        self.assertFalse(steps["imprint"] or steps["privacy"] or steps["totp"] or steps["no_test_payments"] or steps["play_billing"])
        self.admin("config",{"changes":{"legal_imprint":"Muster GmbH, Musterstraße 1, 12345 Musterstadt","support_email":"hilfe@example.com","url_play":"https://play.google.com/store/apps/details?id=x"}})
        steps={s["key"]:s["ok"] for s in self.admin("overview")["checklist"]}
        self.assertTrue(steps["imprint"] and steps["support_email"] and steps["android"])
        self.code(400,self.admin,"config",{"changes":{"support_email":"kein-at"}})

class SiteTests(Base):
    def fetch(self,method,path,headers=None,body=b""):
        headers=dict({"Host":"spiel.example","Content-Length":str(len(body))},**(headers or {}))
        return respond(self.game,method,path,headers.get,lambda n: body,"203.0.113.5",set(),False)
    def test_site_is_served_safely(self):
        for path in ("/","/konto","/impressum","/datenschutz","/regeln","/site.css","/site.js","/img/icon.webp"):
            status,headers,data=self.fetch("GET",path)
            self.assertEqual((status,len(data)>200),(200,True),path)
        self.assertIn("default-src 'none'",dict(self.fetch("GET","/")[1])["Content-Security-Policy"])
        for path in ("/server.py","/../server.py","/img/../../server.py","/looks.json","/index.html","/%2e%2e/server.py"):
            self.assertIn(self.fetch("GET",path)[0],(401,404),path)
        self.assertEqual(self.fetch("GET","/admin")[0],404)                       # dashboard stays local
        body=json.dumps({"name":"Emil","password":"correct-password"}).encode()
        self.assertEqual(self.fetch("POST","/register",{"Origin":"https://spiel.example"},body)[0],200)
        self.assertEqual(self.fetch("POST","/login",{"Origin":"https://fremd.example"},body)[0],403)

if __name__=="__main__": unittest.main()
