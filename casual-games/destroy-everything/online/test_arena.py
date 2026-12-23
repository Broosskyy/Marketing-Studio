import unittest
from arena import ArenaHub, ArenaError
class ArenaTests(unittest.TestCase):
    def setUp(self):
        self.h=ArenaHub()
        self.rid=self.h.create([(1,"Alice"),(2,"Bob")],"pvp")
    def test_motion_and_stale_inputs(self):
        p=self.h.rooms[self.rid]["players"][1]
        x=p["x"]
        self.h.input(1,{"id":self.rid,"seq":1,"x":1,"y":0,"attack":False,"hp":999})
        self.h.tick()
        self.assertAlmostEqual(p["x"],x+11)
        self.assertEqual(p["hp"],100)
        self.h.input(1,{"id":self.rid,"seq":0,"x":-1,"y":0,"attack":True})
        self.h.tick()
        self.assertAlmostEqual(p["x"],x+22)
        for _ in range(20): self.h.tick()
        stopped=p["x"]
        self.h.tick()
        self.assertEqual(stopped,p["x"])
        with self.assertRaises(ArenaError): self.h.input(3,{"id":self.rid,"seq":1,"x":1,"y":0,"attack":False})
        with self.assertRaises(ArenaError): self.h.input(1,{"id":self.rid,"seq":2,"x":9,"y":0,"attack":False})
    def test_pvp_damage_and_end(self):
        r=self.h.rooms[self.rid]
        a,b=r["players"].values()
        b["x"],b["y"]=a["x"]+50,a["y"]
        b["hp"]=18
        self.h.input(1,{"id":self.rid,"seq":1,"x":0,"y":0,"attack":True})
        self.h.tick()
        self.assertEqual(b["hp"],0)
        self.assertEqual(r["winner"],1)
        self.assertEqual(r["status"],"done")
    def test_coop_waves_and_no_friendly_fire(self):
        rid=self.h.create([(3,"Cara"),(4,"Dan"),(5,"Eve"),(6,"Finn")],"coop")
        r=self.h.rooms[rid]
        self.h.tick()
        self.assertEqual(r["wave"],1)
        self.assertEqual(len(r["enemies"]),5)
        for wave in range(1,4):
            self.assertEqual(r["wave"],wave)
            for e in r["enemies"]: e["hp"]=0
            self.h.tick()
            if wave<3: self.h.tick()
        self.assertTrue(r["success"])
        self.assertEqual(r["kills"],21)
        self.assertTrue(all(p["hp"]==100 for p in r["players"].values()))
    def test_timeout_and_capacity(self):
        with self.assertRaises(ArenaError): self.h.create([(1,"Alice"),(3,"Cara")],"coop")
        for _ in range(401): self.h.tick()
        self.assertEqual(self.h.rooms[self.rid]["status"],"done")
        self.assertIsNone(self.h.rooms[self.rid]["winner"])
        for _ in range(2401): self.h.tick()
        self.assertNotIn(self.rid,self.h.rooms)
    def test_tdm_team_respawn_score(self):
        rid=self.h.create([(3,"Cara"),(4,"Dan"),(5,"Eve"),(6,"Finn")],"tdm")
        r=self.h.rooms[rid]
        p,q,ally,_=r["players"].values()
        p["x"],p["y"]=480,300
        ally["x"],ally["y"]=490,300
        q["x"],q["y"]=520,300
        q["hp"]=18
        self.h.input(3,{"id":rid,"seq":1,"x":0,"y":0,"attack":True})
        self.h.tick()
        self.assertEqual(ally["hp"],100)
        self.assertEqual(q["hp"],0)
        self.assertEqual(r["team_scores"],[1,0])
        self.assertEqual(q["deaths"],1)
        self.assertEqual(p["kills"],1)
        for _ in range(61): self.h.tick()
        self.assertEqual(q["hp"],100)
        self.assertEqual((q["x"],q["y"]),(q["spawn_x"],q["spawn_y"]))
        r["team_scores"]=[10,1]
        self.h.tick()
        self.assertEqual(r["winner_team"],0)
        self.assertEqual(r["status"],"done")
        self.assertEqual(self.h.input(3,{"id":rid})["arena"]["status"],"done")
    def test_abilities(self):
        r=self.h.rooms[self.rid]
        p,q=r["players"].values()
        q["x"],q["y"]=p["x"]+150,p["y"]
        self.h.input(1,{"id":self.rid,"seq":1,"x":0,"y":0,"attack":False,"pulse":True})
        self.h.tick()
        self.assertEqual(q["hp"],72)
        self.assertEqual(p["pulse_cd"],7)
        self.h.tick()
        self.assertEqual(q["hp"],72)
        x=p["x"]
        self.h.input(1,{"id":self.rid,"seq":2,"x":-1,"y":0,"attack":False,"dash":True})
        self.h.tick()
        self.assertAlmostEqual(p["x"],x-24)
        self.assertEqual(p["dash_cd"],3)
        with self.assertRaises(ArenaError): self.h.input(1,{"id":self.rid,"seq":3,"x":0,"y":0,"attack":False,"pulse":42})
    def test_tdm_leave_no_respawn(self):
        rid=self.h.create([(3,"Cara"),(4,"Dan"),(5,"Eve"),(6,"Finn")],"tdm")
        self.h.leave(4)
        self.h.leave(6)
        self.h.tick()
        self.assertEqual(self.h.rooms[rid]["winner_team"],0)
        self.assertEqual(self.h.rooms[rid]["status"],"done")
    def test_leaving_is_final(self):
        rid=self.h.create([(3,"Cara"),(4,"Dan")],"coop")
        self.assertIsNone(self.h.leave(3)["arena"])
        self.h.tick()
        self.assertEqual(self.h.rooms[rid]["status"],"active")
        self.assertIsNone(self.h.snapshot(3)["arena"])
        self.assertFalse(self.h.active(3))
        with self.assertRaises(ArenaError): self.h.input(3,{"id":rid,"seq":9,"x":0,"y":0,"attack":False})
        self.assertEqual(self.h.snapshot(4)["arena"]["id"],rid)
        new=self.h.create([(3,"Cara"),(5,"Eve")],"pvp")
        self.assertEqual(self.h.snapshot(3)["arena"]["id"],new)
    def test_idle_player_still_sees_the_result(self):
        rid=self.h.create([(3,"Cara"),(4,"Dan")],"coop")
        self.h.rooms[rid]["players"][3].update(hp=0,left=True)
        self.assertEqual(self.h.snapshot(3)["arena"]["id"],rid)
    def test_tdm_requires_four(self):
        with self.assertRaises(ArenaError): self.h.create([(7,"Gail"),(8,"Hank")],"tdm")
if __name__=="__main__": unittest.main()
