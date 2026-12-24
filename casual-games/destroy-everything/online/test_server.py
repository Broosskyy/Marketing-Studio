import os,tempfile,unittest
import testdb
from server import Game,APIError
class OnlineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.game=Game(testdb.target(self.tmp.name,"test.db"))
        self.now=2000000
        self.a=self.post("/register",{"name":"Alice","password":"correct-password"})["token"]
        self.b=self.post("/register",{"name":"Bobby","password":"another-password"})["token"]
    def tearDown(self): self.tmp.cleanup()
    def post(self,path,body,token=""): return self.game.dispatch("POST",path,body,token,self.now)
    def get(self,path,token=""): return self.game.dispatch("GET",path,token=token,now=self.now)
    def test_auth(self):
        with self.assertRaises(APIError): self.get("/me")
        with self.assertRaises(APIError): self.post("/login",{"name":"Alice","password":"wrong-password"})
        token=self.post("/login",{"name":"alice","password":"correct-password"})["token"]
        self.assertEqual(self.get("/me",token)["player"]["name"],"Alice")
        self.post("/logout",{},token)
        with self.assertRaises(APIError): self.get("/me",token)
        self.now+=86401
        with self.assertRaises(APIError): self.get("/me",self.a)
    def test_guilds(self):
        gid=self.post("/guild/create",{"name":"Forge Team"},self.a)["guild_id"]
        self.post("/guild/join",{"id":gid},self.b)
        self.assertEqual(self.get("/guilds",self.b)["guilds"][0]["members"],2)
        with self.assertRaises(APIError): self.post("/guild/create",{"name":"Other"},self.b)
        self.post("/guild/leave",{},self.a)
        self.assertEqual(self.get("/me",self.b)["guild"]["owner"],self.get("/me",self.b)["player"]["id"])
        self.post("/guild/leave",{},self.b)
        self.assertEqual(self.get("/guilds",self.b)["guilds"],[])
    def relogin(self):
        self.a=self.post("/login",{"name":"Alice","password":"correct-password"})["token"]
        self.b=self.post("/login",{"name":"Bobby","password":"another-password"})["token"]
    def test_world_boss(self):
        import server
        view=self.get("/worldboss",self.a)
        self.assertEqual((view["damage"],view["percent"],view["hits_left_today"]),(0,0,3))
        with self.assertRaises(APIError): self.get("/worldboss")
        for bad in (0,-5,server.WORLD_BOSS_HIT_CAP+1,"9000",1.5,True):
            with self.assertRaises(APIError): self.post("/worldboss/hit",{"damage":bad},self.a)
        gid=self.post("/guild/create",{"name":"Forge Team"},self.a)["guild_id"]
        view=self.post("/worldboss/hit",{"damage":40000},self.a)
        self.assertEqual((view["damage"],view["my_damage"],view["hits_left_today"]),(40000,40000,2))
        self.post("/worldboss/hit",{"damage":10000},self.b)
        view=self.get("/worldboss",self.b)
        self.assertEqual(view["damage"],50000)
        self.assertEqual(view["top_players"][0]["name"],"Alice")
        self.assertEqual((view["top_guilds"][0]["id"],view["top_guilds"][0]["damage"]),(gid,40000))
        self.post("/worldboss/hit",{"damage":1},self.a); self.post("/worldboss/hit",{"damage":1},self.a)
        with self.assertRaises(APIError): self.post("/worldboss/hit",{"damage":1},self.a)
        self.now+=86400
        self.relogin()
        self.assertEqual(self.get("/worldboss",self.a)["hits_left_today"],3)
    def test_world_boss_defeat_and_week_reset(self):
        import server
        old=server.WORLD_BOSS_HP
        server.WORLD_BOSS_HP=100000
        try:
            self.now=(self.now//(7*86400))*7*86400+4*86400
            self.relogin()
            self.post("/worldboss/hit",{"damage":50000},self.a)
            view=self.get("/worldboss",self.b)
            self.assertEqual(view["tiers"],[True,True,False])
            self.assertEqual(view["eligible_tiers"],[False,False,False])
            view=self.post("/worldboss/hit",{"damage":50000},self.b)
            self.assertTrue(view["defeated"])
            self.assertEqual(view["eligible_tiers"],[True,True,True])
            with self.assertRaises(APIError): self.post("/worldboss/hit",{"damage":5},self.a)
            self.now+=7*86400
            self.relogin()
            view=self.get("/worldboss",self.a)
            self.assertEqual((view["damage"],view["defeated"],view["my_hits"]),(0,False,0))
            self.assertNotEqual(view["week"],server.world_boss_week(self.now-7*86400))
        finally:
            server.WORLD_BOSS_HP=old
    def test_world_boss_damage_clamped_to_remaining(self):
        import server
        old=server.WORLD_BOSS_HP
        server.WORLD_BOSS_HP=30000
        try:
            self.post("/worldboss/hit",{"damage":20000},self.a)
            view=self.post("/worldboss/hit",{"damage":20000},self.b)
            self.assertEqual((view["damage"],view["percent"]),(30000,100))
        finally:
            server.WORLD_BOSS_HP=old
    def match(self):
        waiting=self.post("/match/find",{},self.a)["match"]
        self.assertEqual(waiting["status"],"waiting")
        active=self.post("/match/find",{},self.b)["match"]
        self.assertEqual(waiting["id"],active["id"])
        return active
    def test_match(self):
        m=self.match()
        aid=self.get("/me",self.a)["player"]["id"]
        auth={aid:self.a,self.get("/me",self.b)["player"]["id"]:self.b}
        self.assertEqual(self.post("/match/find",{},self.a)["match"]["id"],m["id"])
        wrong=self.b if auth[m["next"]]==self.a else self.a
        with self.assertRaises(APIError): self.post("/match/action",{"id":m["id"],"turn":m["turn"],"action":"attack"},wrong)
        for i in range(12):
            if m["status"]!="active": break
            actor=auth[m["next"]]
            request={"id":m["id"],"turn":m["turn"],"action":"attack","damage":999999}
            m=self.post("/match/action",request,actor)["match"]
            with self.assertRaises(APIError): self.post("/match/action",request,actor)
        self.assertEqual(m["status"],"done")
        leaders=self.get("/leaderboards")["players"]
        self.assertEqual(leaders[0]["wins"],1)
        self.assertEqual(sum(p["wins"] for p in leaders),1)
        self.assertEqual(sum(p["losses"] for p in leaders),1)
        self.assertEqual(leaders[0]["points"],3)
    def test_timeout(self):
        m=self.match()
        aid=self.get("/me",self.a)["player"]["id"]
        winner=self.b if m["next"]==aid else self.a
        with self.assertRaises(APIError): self.post("/match/timeout",{"id":m["id"]},winner)
        self.now+=90
        self.assertEqual(self.post("/match/timeout",{"id":m["id"]},winner)["match"]["status"],"done")
        self.assertEqual(self.get("/leaderboards")["players"][0]["wins"],1)
    def test_guard_charge_and_forfeit(self):
        m=self.match()
        aid=self.get("/me",self.a)["player"]["id"]
        first=self.a if m["next"]==aid else self.b
        second=self.b if first==self.a else self.a
        m=self.post("/match/action",{"id":m["id"],"turn":m["turn"],"action":"guard"},first)["match"]
        m=self.post("/match/action",{"id":m["id"],"turn":m["turn"],"action":"charge"},second)["match"]
        m=self.post("/match/action",{"id":m["id"],"turn":m["turn"],"action":"charge"},first)["match"]
        m=self.post("/match/action",{"id":m["id"],"turn":m["turn"],"action":"attack"},second)["match"]
        self.assertEqual(min(m["hp_a"],m["hp_b"]),87)
        self.assertEqual(self.post("/match/leave",{"id":m["id"]},first)["match"]["status"],"done")
    def test_queue_expiry(self):
        old=self.post("/match/find",{},self.a)["match"]
        self.now+=301
        new=self.post("/match/find",{},self.b)["match"]
        self.assertNotEqual(old["id"],new["id"])
        self.assertEqual(new["status"],"waiting")
    def test_season_rating(self):
        m=self.match()
        season=m["season"]
        aid=self.get("/me",self.a)["player"]["id"]
        self.post("/match/leave",{"id":m["id"]},self.b)
        ranked=self.get("/ranked")
        self.assertEqual(ranked["season"],season)
        self.assertEqual([(p["rating"],p["wins"]) for p in ranked["ranked"]],[(1016,1),(984,0)])
        self.assertEqual(self.get("/me",self.a)["rank"]["rating"],1016)
        self.now+=40*86400
        self.a=self.post("/login",{"name":"Alice","password":"correct-password"})["token"]
        self.b=self.post("/login",{"name":"Bobby","password":"another-password"})["token"]
        self.assertEqual(self.get("/ranked")["ranked"],[])
        self.assertEqual(self.get("/me",self.a)["rank"]["rating"],1000)
        self.assertEqual(self.get("/me",self.a)["player"]["wins"],1)
    def test_season_pinned_to_match(self):
        m=self.match()
        self.now+=40*86400
        self.a=self.post("/login",{"name":"Alice","password":"correct-password"})["token"]
        self.b=self.post("/login",{"name":"Bobby","password":"another-password"})["token"]
        self.post("/match/leave",{"id":m["id"]},self.b)
        self.assertEqual(self.get("/ranked")["ranked"],[])
        self.assertEqual(self.get("/me",self.a)["player"]["wins"],1)
    def test_guild_roles(self):
        c=self.post("/register",{"name":"Charlie","password":"third-password"})["token"]
        d=self.post("/register",{"name":"David","password":"fourth-password"})["token"]
        gid=self.post("/guild/create",{"name":"Guild Roles"},self.a)["guild_id"]
        self.post("/guild/join",{"id":gid},self.b)
        self.post("/guild/join",{"id":gid},c)
        bid=self.get("/me",self.b)["player"]["id"]
        cid=self.get("/me",c)["player"]["id"]
        did=self.get("/me",d)["player"]["id"]
        with self.assertRaises(APIError): self.post("/guild/promote",{"player":cid},self.b)
        self.post("/guild/promote",{"player":bid},self.a)
        self.assertEqual(self.get("/me",self.b)["guild"]["role"],"officer")
        with self.assertRaises(APIError): self.post("/guild/kick",{"player":did},self.b)
        with self.assertRaises(APIError): self.post("/guild/promote",{"player":cid},self.b)
        self.post("/guild/kick",{"player":cid},self.b)
        self.assertIsNone(self.get("/me",c)["guild"])
        self.assertEqual(len(self.get("/guild/roster",self.a)["roster"]),2)
        self.post("/guild/leave",{},self.a)
        self.assertEqual(self.get("/me",self.b)["guild"]["role"],"leader")
    def add_friend(self):
        aid=self.get("/me",self.a)["player"]["id"]
        bid=self.get("/me",self.b)["player"]["id"]
        self.post("/friends/request",{"player":bid},self.a)
        self.post("/friends/accept",{"player":aid},self.b)
        return aid,bid
    def test_friend_consent(self):
        aid=self.get("/me",self.a)["player"]["id"]
        bid=self.get("/me",self.b)["player"]["id"]
        self.assertEqual(self.post("/friends/search",{"name":"bobby"},self.a)["found"]["id"],bid)
        self.post("/friends/request",{"player":bid},self.a)
        self.assertEqual(self.get("/friends",self.b)["friends"][0]["state"],"incoming")
        with self.assertRaises(APIError): self.post("/friends/accept",{"player":bid},self.a)
        self.post("/friends/accept",{"player":aid},self.b)
        self.assertEqual(self.get("/friends",self.a)["friends"][0]["state"],"accepted")
        self.post("/friends/remove",{"player":bid},self.a)
        self.assertEqual(self.get("/friends",self.b)["friends"],[])
    def test_private_duel(self):
        aid,bid=self.add_friend()
        c=self.post("/register",{"name":"Charlie","password":"third-password"})["token"]
        lobby=self.post("/lobby/create",{},self.a)["lobby"]
        self.post("/lobby/invite",{"player":bid},self.a)
        with self.assertRaises(APIError): self.post("/lobby/join",{"id":lobby["id"]},c)
        self.assertEqual(len(self.get("/lobby/current",self.b)["invites"]),1)
        self.post("/lobby/join",{"id":lobby["id"]},self.b)
        with self.assertRaises(APIError): self.post("/lobby/start",{},self.a)
        self.post("/lobby/ready",{"ready":True},self.a)
        self.post("/lobby/ready",{"ready":True},self.b)
        with self.assertRaises(APIError): self.post("/lobby/start",{},self.b)
        m=self.post("/lobby/start",{},self.a)["match"]
        self.assertTrue(m["private"])
        self.assertIsNone(self.get("/lobby/current",self.b)["lobby"])
        self.assertEqual(self.get("/match/current",self.b)["match"]["id"],m["id"])
        self.post("/match/leave",{"id":m["id"]},self.b)
        self.assertEqual(self.get("/leaderboards")["players"],[])
        self.assertEqual(self.get("/ranked")["ranked"],[])
        self.assertEqual(self.get("/me",self.a)["player"]["wins"],0)
    def test_lobby_invite_expiry_and_host_transfer(self):
        aid,bid=self.add_friend()
        lobby=self.post("/lobby/create",{},self.a)["lobby"]
        self.post("/lobby/invite",{"player":bid},self.a)
        self.now+=301
        with self.assertRaises(APIError): self.post("/lobby/join",{"id":lobby["id"]},self.b)
        self.post("/lobby/invite",{"player":bid},self.a)
        self.post("/lobby/join",{"id":lobby["id"]},self.b)
        self.post("/lobby/ready",{"ready":True},self.b)
        self.post("/lobby/leave",{},self.a)
        current=self.get("/lobby/current",self.b)["lobby"]
        self.assertEqual(current["owner"],bid)
        self.assertEqual(current["members"][0]["ready"],0)
        self.now+=1800
        self.assertIsNone(self.get("/lobby/current",self.b)["lobby"])
        self.assertIsNotNone(self.post("/lobby/create",{},self.b)["lobby"])
    def test_lobby_no_ranked_overlap(self):
        aid,bid=self.add_friend()
        lobby=self.post("/lobby/create",{},self.a)["lobby"]
        self.post("/lobby/invite",{"player":bid},self.a)
        self.post("/lobby/join",{"id":lobby["id"]},self.b)
        self.post("/lobby/ready",{"ready":True},self.a)
        self.post("/lobby/ready",{"ready":True},self.b)
        self.post("/match/find",{},self.a)
        with self.assertRaises(APIError): self.post("/lobby/start",{},self.a)
    def test_lobby_invites_need_friendship(self):
        bid=self.get("/me",self.b)["player"]["id"]
        lobby=self.post("/lobby/create",{},self.a)["lobby"]
        with self.assertRaises(APIError): self.post("/lobby/invite",{"player":bid},self.a)
        self.add_friend()
        self.post("/lobby/invite",{"player":bid},self.a)
        self.post("/friends/remove",{"player":bid},self.a)
        with self.assertRaises(APIError): self.post("/lobby/join",{"id":lobby["id"]},self.b)
    def test_read_waits_for_a_writer(self):
        """A read that also has to note the visit used to fail when somebody else was writing."""
        import threading,time as clock
        self.now+=3600
        writer=self.game.connect()
        db=writer.__enter__()
        if getattr(db,"postgres",False):
            writer.__exit__(None,None,None)
            self.skipTest("SQLite only")
        db.execute("BEGIN IMMEDIATE")
        db.execute("UPDATE players SET wins=wins")
        got=[]
        reader=threading.Thread(target=lambda: got.append(self.get("/me",self.a)["player"]["name"]))
        reader.start()
        clock.sleep(0.3)
        writer.__exit__(None,None,None)
        reader.join(8)
        self.assertEqual(got,["Alice"])
    def test_live_arena_launch(self):
        aid,bid=self.add_friend()
        lobby=self.post("/lobby/create",{},self.a)["lobby"]
        self.post("/lobby/invite",{"player":bid},self.a)
        self.post("/lobby/join",{"id":lobby["id"]},self.b)
        self.post("/lobby/ready",{"ready":True},self.a)
        self.post("/lobby/ready",{"ready":True},self.b)
        room=self.post("/lobby/arena",{"mode":"coop"},self.a)["arena"]
        self.assertEqual(room["mode"],"coop")
        self.assertEqual(self.get("/arena/current",self.b)["arena"]["id"],room["id"])
        with self.assertRaises(APIError): self.post("/match/find",{},self.a)
        self.post("/arena/input",{"id":room["id"],"seq":1,"x":1,"y":0,"attack":True},self.a)
        for _ in range(62): self.game.arena.tick()     # three seconds of countdown first
        self.assertEqual(self.get("/arena/current",self.a)["arena"]["wave"],1)
        self.assertEqual(self.get("/ranked")["ranked"],[])
if __name__=="__main__": unittest.main()
