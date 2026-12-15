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
if __name__=="__main__": unittest.main()
