import json,unittest
import arena
from arena import ArenaHub, ArenaError, COVER, LIMIT, MAPS, WAVES, START_WAIT, covered, push_out
STILL={"x":0,"y":0,"attack":False}
class ArenaTests(unittest.TestCase):
    def setUp(self):
        self.now=0.0
        self.h=ArenaHub(clock=lambda: self.now)
        self.rid=self.start([(1,"Alice"),(2,"Bob")],"pvp")
        self.seq=0
    def start(self,members,mode,source="lobby"): return self.h.create(members,mode,source=source,wait=0)
    def send(self,pid,rid,**more):
        self.seq+=1
        return self.h.input(pid,dict(STILL,id=rid,seq=self.seq,**more))
    def ticks(self,count):
        for _ in range(count): self.h.tick()
    def test_countdown(self):
        rid=self.h.create([(3,"Cara"),(4,"Dan")],"pvp")
        p=self.h.rooms[rid]["players"][3]
        x=p["x"]
        for _ in range(int(START_WAIT/0.05)-1):
            self.h.input(3,{"id":rid,"seq":self.seq+1,"x":1,"y":0,"attack":False})
            self.seq+=1
            self.h.tick()
        self.assertEqual((p["x"],self.h.snapshot(3)["arena"]["remaining"]),(x,90))
        self.ticks(2)
        self.assertGreater(p["x"],x)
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
        self.ticks(20)
        stopped=p["x"]
        self.h.tick()
        self.assertEqual(stopped,p["x"])
        with self.assertRaises(ArenaError): self.h.input(3,{"id":self.rid,"seq":1,"x":1,"y":0,"attack":False})
        for bad in ({"x":9},{"x":"1"},{"x":True},{"y":float("nan")},{"attack":1},{"pulse":42},{"dash":"yes"}):
            with self.assertRaises(ArenaError): self.h.input(1,dict({"id":self.rid,"seq":2,"x":0,"y":0,"attack":False},**bad))
    def test_cover_stops_bodies_and_beams(self):
        cx,cy,r=COVER[0]
        x,y,hit=push_out(cx+5,cy,18)
        self.assertEqual((round(x),y,hit),(cx+r+18,cy,COVER[0]))
        self.assertTrue(covered(cx-80,cy,cx+80,cy))
        self.assertFalse(covered(cx-80,cy+80,cx+80,cy+80))
        a,b=self.h.rooms[self.rid]["players"].values()
        a.update(x=cx-r-19,y=cy)
        b.update(x=cx+r+19,y=cy)
        self.send(1,self.rid,attack=True)
        self.h.tick()
        self.assertEqual((b["hp"],a["cd"]),(100,0))
        # The shock wave goes around it.
        self.send(1,self.rid,pulse=True)
        self.h.tick()
        self.assertEqual(b["hp"],72)
    def test_pvp_knockout_return_and_winner(self):
        r=self.h.rooms[self.rid]
        a,b=r["players"].values()
        b.update(x=a["x"]+50,y=a["y"],hp=18)
        self.send(1,self.rid,attack=True)
        self.h.tick()
        self.assertEqual((b["hp"],b["deaths"],a["kills"],r["status"]),(0,1,1,"active"))
        shot=[e for e in self.h.snapshot(2)["arena"]["events"] if e["k"]=="shot"][0]
        self.assertEqual((shot["a"],shot["v"],shot["d"],shot["z"]),(1,2,18,True))
        for _ in range(61):
            self.send(1,self.rid)
            self.send(2,self.rid)
            self.h.tick()
        self.assertEqual(b["hp"],100)
        self.assertGreater(b["shield"],0)
        self.assertGreater(abs(a["x"]-b["x"])+abs(a["y"]-b["y"]),700)
        a["kills"]=8
        self.h.tick()
        self.assertEqual((r["status"],r["winner"]),("done",1))
        result=self.h.snapshot(2)["arena"]["result"]
        self.assertEqual([row["id"] for row in result],[1,2])
        self.assertEqual(result[0]["points"],0)     # friends: no points for the ranking
        done=self.h.take_finished()
        self.assertEqual((len(done),done[0]["mode"],self.h.take_finished()),(1,"pvp",[]))
    def test_both_can_fall_at_once(self):
        a,b=self.h.rooms[self.rid]["players"].values()
        a["hp"]=b["hp"]=18
        b.update(x=a["x"]+50,y=a["y"])
        self.send(1,self.rid,attack=True)
        self.send(2,self.rid,attack=True)
        self.h.tick()
        self.assertEqual((a["hp"],b["hp"],a["kills"],b["kills"]),(0,0,1,1))
    def test_packs(self):
        r=self.h.rooms[self.rid]
        a,b=r["players"].values()
        a.update(x=480,y=80,hp=40)
        self.h.tick()
        self.assertEqual(a["hp"],75)
        self.assertEqual(self.h.snapshot(1)["arena"]["packs"],[False,True,True])
        a.update(x=480,y=300)
        self.h.tick()
        b.update(x=480,y=225)
        self.send(1,self.rid,attack=True)
        self.h.tick()
        self.assertEqual(b["hp"],100-27)
    def test_coop_waves_boss_and_no_friendly_fire(self):
        rid=self.start([(3,"Cara"),(4,"Dan"),(5,"Eve"),(6,"Finn")],"coop")
        r=self.h.rooms[rid]
        self.h.tick()
        self.assertEqual((r["wave"],len(r["enemies"]),len(r["reserve"])),(1,6,15))
        r["players"][4].update(hp=0)
        for wave in range(1,WAVES+1):
            self.assertEqual(r["wave"],wave)
            self.assertEqual(any(e["kind"]=="boss" for e in r["enemies"]),wave==WAVES)
            r["enemies"].clear()
            r["reserve"].clear()
            for _ in range(60):
                for pid in (3,4,5,6): self.send(pid,rid,attack=True,pulse=True)
                self.h.tick()
                if r["wave"]!=wave or r["status"]=="done": break
        self.assertTrue(r["success"])
        self.assertGreaterEqual(r["players"][4]["hp"],50)
        self.assertTrue(all(p["hp"]>0 and p["kills"]==0 for p in r["players"].values()))
    def test_coop_wave_keeps_coming(self):
        rid=self.start([(3,"Cara"),(4,"Dan")],"coop")
        r=self.h.rooms[rid]
        self.h.tick()
        first=len(r["enemies"])
        self.assertEqual((first,len(r["reserve"])),(4,5))
        for _ in range(110):
            for pid in (3,4): self.send(pid,rid)
            for p in r["players"].values(): p["hp"]=100
            self.h.tick()
        self.assertEqual((r["wave"],len(r["enemies"])),(1,7))      # never more than the field can take
        r["enemies"].clear()
        self.h.tick()
        self.assertEqual((r["wave"],r["pause"]),(1,0))
    def test_coop_rescue(self):
        rid=self.start([(3,"Cara"),(4,"Dan")],"coop")
        r=self.h.rooms[rid]
        self.h.tick()
        for e in r["enemies"]: e.update(x=20,y=20,kind="shooter",cd=999)
        a,b=r["players"].values()
        b.update(hp=0)
        a.update(x=b["x"]+40,y=b["y"])
        for _ in range(49):
            self.send(3,rid)
            self.h.tick()
        self.assertEqual(b["hp"],0)
        self.ticks(2)
        self.assertEqual((b["hp"],a["rescues"]),(45,1))
        a["hp"]=b["hp"]=0
        self.h.tick()
        self.assertEqual((r["status"],r["success"]),("done",False))
    def test_foes(self):
        rid=self.start([(3,"Cara"),(4,"Dan")],"coop")
        r=self.h.rooms[rid]
        self.h.tick()
        a,b=r["players"].values()
        r["enemies"].clear()
        r["reserve"].clear()
        self.h._spawn(r,"bomber",1)
        bomber=r["enemies"][0]
        bomber.update(x=a["x"]+30,y=a["y"])
        self.h.tick()
        self.assertEqual((a["hp"],r["enemies"]),(76,[]))
        r.update(pause=99)
        self.h._spawn(r,"shooter",1)
        a.update(x=420,y=500)
        r["enemies"][0].update(x=620,y=500,cd=0)
        self.h.tick()
        self.assertEqual(len(r["shots"]),1)
        for _ in range(40):
            self.send(3,rid)
            self.h.tick()
            if a["hp"]<76: break
        self.assertEqual(a["hp"],66)
        # A foe behind an obstacle finds its way around it.
        r["enemies"].clear()
        self.h._spawn(r,"runner",1)
        cx,cy,size=COVER[1]
        a.update(x=cx+90,y=cy)
        b.update(x=930,y=570)
        foe=r["enemies"][0]
        foe.update(x=cx-size-17,y=cy)
        for _ in range(80):
            self.send(3,rid)
            self.h.tick()
        self.assertGreater(foe["x"],cx+20)
    def test_solo_coop(self):
        with self.assertRaises(ArenaError): self.start([(9,"Ina")],"coop")
        with self.assertRaises(ArenaError): self.start([(9,"Ina")],"pvp","solo")
        rid=self.start([(9,"Ina")],"coop","solo")
        self.h.tick()
        self.assertEqual(self.h.rooms[rid]["wave"],1)
    def test_timeout_and_capacity(self):
        with self.assertRaises(ArenaError): self.start([(1,"Alice"),(3,"Cara")],"coop")
        self.ticks(401)
        self.assertEqual(self.h.rooms[self.rid]["status"],"done")
        self.assertIsNone(self.h.rooms[self.rid]["winner"])
        self.ticks(2401)
        self.assertNotIn(self.rid,self.h.rooms)
        for i in range(64): self.start([(100+i*2,"A"),(101+i*2,"B")],"pvp")
        with self.assertRaises(ArenaError): self.start([(1,"Alice"),(3,"Cara")],"coop")
    def test_everybody_gone_during_countdown(self):
        rid=self.h.create([(3,"Cara"),(4,"Dan")],"coop")
        self.h.leave(3)
        self.h.leave(4)
        self.h.tick()
        self.assertEqual(self.h.rooms[rid]["status"],"done")
    def test_tdm_team_respawn_score(self):
        rid=self.start([(3,"Cara"),(4,"Dan"),(5,"Eve"),(6,"Finn")],"tdm")
        r=self.h.rooms[rid]
        p,q,ally,_=r["players"].values()
        p.update(x=200,y=300)
        ally.update(x=210,y=300)
        q.update(x=240,y=300,hp=18)
        self.h.input(3,{"id":rid,"seq":1,"x":0,"y":0,"attack":True})
        self.h.tick()
        self.assertEqual((ally["hp"],q["hp"]),(100,0))
        self.assertEqual((r["team_scores"],q["deaths"],p["kills"]),([1,0],1,1))
        self.ticks(61)
        self.assertEqual((q["hp"],q["x"],q["y"]),(100,q["spawn_x"],q["spawn_y"]))
        r["team_scores"]=[10,1]
        self.h.tick()
        self.assertEqual((r["winner_team"],r["status"]),(0,"done"))
        self.assertEqual(self.h.input(3,{"id":rid})["arena"]["status"],"done")
    def test_abilities(self):
        r=self.h.rooms[self.rid]
        p,q=r["players"].values()
        q.update(x=p["x"]+150,y=p["y"])
        # A short press between two steps still counts, even if a newer message says "not pressed".
        self.h.input(1,{"id":self.rid,"seq":1,"x":0,"y":0,"attack":False,"pulse":True})
        self.h.input(1,{"id":self.rid,"seq":2,"x":0,"y":0,"attack":False,"pulse":False})
        self.h.tick()
        self.assertEqual((q["hp"],p["pulse_cd"]),(72,7))
        self.h.tick()
        self.assertEqual(q["hp"],72)
        x=p["x"]
        self.h.input(1,{"id":self.rid,"seq":3,"x":1,"y":0,"attack":False,"dash":True})
        self.h.tick()
        self.assertAlmostEqual(p["x"],x+24)
        self.assertEqual(p["dash_cd"],3)
    def test_slow_line_still_gets_names_and_the_result(self):
        class Line:
            pid,named,told,busy=1,0,-1,False
            def __init__(self): self.got=[]
            def offer(self,data):
                if self.busy: return False
                self.got.append(json.loads(data)["arena"])
                return True
        line=self.h.links[1]=Line()
        def step(busy):
            line.busy=busy
            line.got.clear()
            self.h.tick()
            self.h.push()
            return line.got[0] if line.got else None
        self.assertIsNone(step(True))
        self.assertIn("name",step(False)["players"][0])       # the first state that gets through has the names
        self.assertNotIn("name",step(False)["players"][0])
        self.h.rooms[self.rid]["elapsed"]=LIMIT["pvp"]
        self.assertIsNone(step(True))
        self.assertEqual(self.h.rooms[self.rid]["status"],"done")
        self.assertIn("result",step(False))                   # a result that was left out comes later
        self.assertIsNone(step(False))                        # and only once
    def test_one_broken_arena_does_not_stop_the_others(self):
        import contextlib,io
        rid=self.start([(3,"Cara"),(4,"Dan")],"pvp")
        self.h.rooms[self.rid]["packs"]=None
        with self.assertRaises(TypeError): self.h.tick()
        with contextlib.redirect_stderr(io.StringIO()) as told: self.h.tick(True)
        self.assertIn("TypeError",told.getvalue())
        self.assertEqual(list(self.h.rooms),[rid])
        self.assertEqual(self.h.rooms[rid]["tick"],1)
    def test_uneven_line_moves_evenly(self):
        """Messages that arrive in pairs move the mech exactly like messages that arrive one by one."""
        p=self.h.rooms[self.rid]["players"][1]
        x=p["x"]
        for step in range(0,20,2):
            for seq in (step,step+1): self.h.input(1,{"id":self.rid,"seq":seq,"x":1 if seq%4<2 else 0,"y":0,"attack":False})
            self.ticks(2)
        self.assertAlmostEqual(p["x"],x+10*11)
        self.assertEqual((p["seq"],p["line"]),(19,[]))
        # A pile after a gap is cut short, but a press inside it still counts.
        for seq in range(20,40): self.h.input(1,{"id":self.rid,"seq":seq,"x":1,"y":0,"attack":False,"pulse":seq==22})
        self.assertEqual(len(p["line"]),4)
        self.h.tick()
        self.assertGreater(p["pulse_cd"],0)
        # What always waits is worked off.
        for seq in range(40,140):
            self.h.input(1,{"id":self.rid,"seq":seq,"x":0,"y":0,"attack":False})
            self.h.tick()
        self.assertLessEqual(len(p["line"]),1)
    def test_tdm_leave_no_respawn(self):
        rid=self.start([(3,"Cara"),(4,"Dan"),(5,"Eve"),(6,"Finn")],"tdm")
        self.h.leave(4)
        self.h.leave(6)
        self.h.tick()
        self.assertEqual((self.h.rooms[rid]["winner_team"],self.h.rooms[rid]["status"]),(0,"done"))
    def test_leaving_is_final(self):
        rid=self.start([(3,"Cara"),(4,"Dan"),(5,"Eve")],"coop")
        self.assertIsNone(self.h.leave(3)["arena"])
        self.h.tick()
        self.assertEqual(self.h.rooms[rid]["status"],"active")
        self.assertIsNone(self.h.snapshot(3)["arena"])
        self.assertFalse(self.h.active(3))
        with self.assertRaises(ArenaError): self.h.input(3,{"id":rid,"seq":9,"x":0,"y":0,"attack":False})
        self.assertEqual(self.h.snapshot(4)["arena"]["id"],rid)
        new=self.start([(3,"Cara"),(7,"Gail")],"pvp")
        self.assertEqual(self.h.snapshot(3)["arena"]["id"],new)
        # Leaving the new one must not bring back the result of an older one.
        self.h.leave(7)
        self.h.tick()
        self.assertEqual(self.h.snapshot(3)["arena"]["status"],"done")
        third=self.start([(3,"Cara"),(8,"Hank")],"pvp")
        self.assertGreater(third,new)
        self.assertIsNone(self.h.leave(3)["arena"])
    def test_idle_player_still_sees_the_result(self):
        rid=self.start([(3,"Cara"),(4,"Dan")],"coop")
        self.h.rooms[rid]["players"][3].update(hp=0,left=True)
        self.assertEqual(self.h.snapshot(3)["arena"]["id"],rid)
    def test_tdm_requires_four(self):
        with self.assertRaises(ArenaError): self.start([(7,"Gail"),(8,"Hank")],"tdm")

    # ---------- search ----------
    def look(self,pid,mode="pvp",blocks=()): return self.h.search(pid,"P%d" % pid,mode,{},blocks)
    def test_search_two_wait_then_start(self):
        self.assertEqual(self.look(10)["search"]["need"],2)
        self.h.match_up()
        self.assertFalse(self.h.active(10))
        self.now=5
        self.assertEqual(self.look(11)["searching"]["pvp"],1)
        self.now=9
        self.h.search_view(10)
        self.h.match_up()
        self.assertFalse(self.h.active(10))
        self.now=13.1
        self.h.match_up()
        self.assertTrue(self.h.active(10) and self.h.active(11))
        self.assertEqual(self.h.snapshot(10)["arena"]["source"],"search")
        self.assertIsNone(self.h.search_view(10)["search"])
        with self.assertRaises(ArenaError): self.look(10)
    def test_search_four_start_at_once_and_blocks(self):
        for pid,blocks in ((10,(12,)),(11,()),(12,()),(13,()),(14,())): self.look(pid,blocks=blocks)
        self.h.match_up()
        self.assertEqual({p["id"] for p in self.h.snapshot(10)["arena"]["players"]},{10,11,13,14})
        self.assertTrue(self.h.searching(12))
    def test_search_team_needs_four(self):
        for pid in (10,11,12): self.look(pid,"tdm")
        self.now=11
        for pid in (10,11,12): self.h.search_view(pid)
        self.h.match_up()
        self.assertFalse(self.h.active(10))
        self.look(13,"tdm")
        self.h.match_up()
        self.assertTrue(self.h.active(10))
    def test_search_forgets_who_is_gone(self):
        self.look(10)
        self.now=13
        self.look(11)
        self.h.match_up()
        self.assertFalse(self.h.searching(10))
        self.h.stop_search(11)
        self.assertEqual(self.h.queue,{})
    def test_points_only_among_strangers(self):
        rid=self.start([(3,"Cara"),(4,"Dan"),(5,"Eve")],"pvp","search")
        r=self.h.rooms[rid]
        for pid,kills in ((3,2),(4,8),(5,0)): r["players"][pid].update(kills=kills,damage=kills*100)
        self.h.tick()
        self.assertEqual([(row["id"],row["points"]) for row in r["result"]],[(4,10),(3,6),(5,0)])
    # ---------- places ----------
    def test_places_are_fair(self):
        """Turned by half a circle every place looks the same, and nobody starts inside something."""
        turned=lambda rows: sorted((960-r[0],600-r[1],*r[2:]) for r in rows)
        for name,place in MAPS.items():
            with self.subTest(name):
                self.assertEqual(turned(place["cover"]),sorted(place["cover"]))
                self.assertEqual(len(place["art"]),len(place["cover"]))
                self.assertEqual(sorted((k,960-x,600-y,e) for k,x,y,e in place["packs"]),sorted(place["packs"]))
                for key in ("snow","vents"): self.assertEqual(turned(place.get(key,())),sorted(place.get(key,())))
                self.assertEqual(sorted((960-x-w,600-y-h,w,h,-dx,-dy) for x,y,w,h,dx,dy in place.get("belts",())),sorted(place.get("belts",())))
                vents=place.get("vents",())
                self.assertEqual(len(vents)%2,0)
                for a,b in zip(vents[::2],vents[1::2]): self.assertEqual((960-a[0],600-a[1],a[2]),b)
                starts=[*arena.CORNERS,*arena.TOGETHER,(110,200),(110,400),(850,200),(850,400)]
                for x,y in starts+[p[1:3] for p in place["packs"]]: self.assertEqual(push_out(x,y,18,place["cover"])[:2],(x,y))
                for x,y in starts:
                    self.assertTrue(all((x-v[0])**2+(y-v[1])**2>v[2]**2 for v in vents))
    def test_every_place_can_be_crossed(self):
        """From the first corner everybody reaches every corner and every pad, also the widest foe (the boss)."""
        for name,place in MAPS.items():
            for radius,goals in ((18,[*arena.CORNERS,*(p[1:3] for p in place["packs"])]),(arena.FOES["boss"][3],arena.CORNERS)):
                free={(x,y) for x in range(20,960,10) for y in range(20,600,10) if push_out(x,y,radius,place["cover"])[:2]==(x,y)}
                seen,todo={(110,110)},[(110,110)]
                while todo:
                    x,y=todo.pop()
                    for spot in ((x+10,y),(x-10,y),(x,y+10),(x,y-10)):
                        if spot in free and spot not in seen: seen.add(spot); todo.append(spot)
                self.assertTrue(all((x,y) in seen for x,y in goals),(name,radius))
    def test_scene_changes(self):
        last=None
        for _ in range(12):
            name=self.h.scene([1,2])
            self.assertNotEqual(name,last)
            self.h.rooms.clear()
            self.h.create([(1,"Alice"),(2,"Bob")],"pvp",wait=0,scene=name)
            last=name
        self.assertEqual(self.h.scene([1],"magma"),"magma")
        for bad in ("nowhere",5,["magma"],{"a":1}):
            with self.assertRaises(ArenaError): self.h.scene([1],bad)
    def there(self,name,mode="pvp",crew=2):
        rid=self.h.create([(20+i,"P%d"%i) for i in range(crew)],mode,wait=0,scene=name)
        return rid,self.h.rooms[rid]
    def test_snow_slows_and_dash_does_not_care(self):
        rid,r=self.there("frost")
        p=r["players"][20]
        p.update(x=480,y=110)
        self.h.input(20,{"id":rid,"seq":1,"x":1,"y":0,"attack":False})
        self.h.tick()
        self.assertAlmostEqual(p["x"],480+11*arena.SNOW_PACE)
        self.h.input(20,{"id":rid,"seq":2,"x":1,"y":0,"attack":False,"dash":True})
        self.h.tick()
        self.assertAlmostEqual(p["x"],480+11*arena.SNOW_PACE+24)
    def test_belt_carries(self):
        rid,r=self.there("reactor")
        p,q=r["players"][20],r["players"][21]
        p.update(x=480,y=90); q.update(x=480,y=510)
        self.h.tick()
        self.assertAlmostEqual(p["x"],485.5)
        self.assertAlmostEqual(q["x"],474.5)
        self.assertEqual((p["y"],q["y"]),(90,510))
    def test_vents_warn_then_hurt_everybody(self):
        rid,r=self.there("magma")
        p,q=r["players"][20],r["players"][21]
        x,y,size=MAPS["magma"]["vents"][0]
        p.update(x=x,y=y)
        q.update(x=x+size+5,y=y)
        while not r["marks"]: self.h.tick()
        self.assertEqual((p["hp"],len(r["marks"])),(100,2))
        warned=0
        while r["marks"]:
            self.assertEqual(p["hp"],100)
            p["idle"]=q["idle"]=0
            self.h.tick()
            warned+=1
        self.assertGreaterEqual(warned*0.05,arena.VENT_WARNING-0.051)
        self.assertEqual((p["hp"],q["hp"]),(100-arena.VENT_DAMAGE,100))
        # Whoever falls to a vent comes back like after any other knock-out, and nobody gets a point for it.
        p["hp"]=5
        for _ in range(500):
            p["idle"]=q["idle"]=0
            if p["hp"]>0: p.update(x=x,y=y)
            self.h.tick()
            if p["deaths"]: break
        self.assertEqual((p["hp"],p["deaths"],q["kills"]),(0,1,0))
        for _ in range(62):
            p["idle"]=q["idle"]=0
            self.h.tick()
        self.assertEqual(p["hp"],100)
    def test_vents_hit_foes(self):
        rid,r=self.there("magma","coop")
        self.h.tick()
        foe=r["enemies"][0]
        x,y,size=MAPS["magma"]["vents"][0]
        r["enemies"]=[foe]
        foe.update(x=x,y=y,hp=arena.VENT_HEAT,cd=99)
        r["marks"]=[{"x":x,"y":y,"r":size,"t":0.04,"vent":True}]
        self.h.tick()
        self.assertEqual((r["kills"],foe in r["enemies"]),(1,False))
    def test_signs(self):
        self.send(1,self.rid,sign=2)
        shown=lambda: [e for e in self.h.snapshot(2)["arena"]["events"] if e["k"]=="sign"]
        self.assertEqual([(e["a"],e["w"]) for e in shown()],[(1,2)])
        self.send(1,self.rid,sign=0)            # too soon: the steering still counts, the sign does not
        self.assertEqual(len(shown()),1)
        self.ticks(arena.SIGN_PAUSE)
        self.send(1,self.rid,sign=0)
        self.assertEqual([e["w"] for e in shown()],[0])
        for bad in (-1,arena.SIGNS,True,"1",1.0):
            with self.assertRaises(ArenaError): self.send(1,self.rid,sign=bad)
    def test_places_file_is_current(self):
        """The game is tested against this file: python3 dev/arena_places.py writes it anew."""
        import os,sys
        sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"dev"))
        import arena_places
        with open(arena_places.FILE) as f: self.assertEqual(f.read(),arena_places.content())
if __name__=="__main__": unittest.main()
