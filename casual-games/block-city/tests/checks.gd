extends SceneTree
# All checks of the game:  godot --headless --path . --script res://tests/checks.gd
# Parts can run side by side:  … -- rules   or   … -- app
const Progress = preload("res://core/progress.gd")
const BuildInfo = preload("res://core/build_info.gd")
const Bank = preload("res://core/arcade_audio.gd")
var failures := 0

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var part := "all" if OS.get_cmdline_user_args().is_empty() else OS.get_cmdline_user_args()[0]
	if part!="app": _check_rules()
	if part!="rules":
		_check_files()
		_check_save()
		_check_progress()
		await _check_app()
	print("Checks complete: %d failures" % failures)
	quit(1 if failures>0 else 0)

func check(condition: bool, label: String) -> void:
	if condition:
		print("PASS: " + label)
	else:
		push_error("FAIL: " + label)
		failures += 1

# ---------- block city ----------
const City = preload("res://core/city_fight.gd")
const CityWorld = preload("res://core/block_world.gd")

func _city_steps(f, n: int) -> void:
	for i in n: f.tick(0.025)

# A match on an empty square: everybody else stands far away and does nothing.
func _city_alone(number: int):
	var f = City.new()
	f.start(number)
	for man in f.men.slice(1): man.alive = false
	f.men[1].alive = true
	f.men[1].bot = false          # nobody steers it: it stands still
	f.me.pos = Vector3(10,3,10)
	f.men[1].pos = Vector3(130,3,130)
	f.zone_time = -10000.0
	f.want.yaw = 0.0
	f.want.pitch = 0.0
	return f

func _check_rules() -> void:
	var plain := Progress.defaults()
	var W := CityWorld
	# --- the city itself
	for number in [1,2,3]:
		var w = CityWorld.new()
		w.build(number)
		var held := {}
		var stack: Array = []
		var solid := 0
		for i in w.cells.size():
			if w.cells[i]!=0 and i>=W.LAYER*2: solid += 1
			if i>=W.LAYER*2 and i<W.LAYER*3:
				held[i] = true
				stack.append(i)
		while not stack.is_empty():
			var here: int = stack.pop_back()
			for go in [1,-1,W.W,-W.W,W.LAYER,-W.LAYER]:
				var n: int = here+go
				if n>=W.LAYER*2 and n<w.cells.size() and w.cells[n]!=0 and not held.has(n):
					held[n] = true
					stack.append(n)
		var good: bool = held.size()==solid and w.chests.size()>=12 and w.parking.size()>=6
		for p in w.chests:
			if not w.room_for(p+Vector3(0,0.01,0),0.3,1.0) or not w.solid(floori(p.x),floori(p.y)-1,floori(p.z)):
				good = false
				print("chest ",p," ",w.kind(floori(p.x),floori(p.y),floori(p.z))," on ",w.kind(floori(p.x),floori(p.y)-1,floori(p.z)))
		for p in w.spawns: good = good and w.room_for(p+Vector3(0,0.01,0),0.3,1.78)
		check(good,"City %d: nothing hangs in the air, chests and starts are free (%d of %d held, %d chests)" % [number,held.size(),solid,w.chests.size()])
	var w = CityWorld.new()
	w.build(1)
	for y in range(3,9): w.change(10,y,10,W.BRICK)
	for x in range(11,15): w.change(x,8,10,W.BRICK)
	var hit: Dictionary = w.ray(Vector3(5.5,5.5,10.5),Vector3.RIGHT,20.0)
	check(hit.get("cell")==Vector3i(10,5,10) and hit.normal==Vector3i.LEFT and is_equal_approx(hit.far,4.5),"City: a line finds the first block and its side")
	check(w.strike(Vector3i(10,4,10),20.0)==0 and w.strike(Vector3i(10,4,10),500.0)==W.BRICK and w.strike(Vector3i(10,0,10),1e8)==0,"City: blocks break after enough damage, rock at the bottom never")
	var fallen: Array = w.collapse([Vector3i(10,4,10)])
	check(fallen.size()==8 and w.kind(12,8,10)==0 and w.kind(10,3,10)==W.BRICK,"City: what stands on nothing falls, the rest stays (%d)" % fallen.size())

	# --- walking, jumping, flying; the view belongs to the player
	var f = _city_alone(4)
	for z in range(4,16):
		for x in range(4,16):
			for y in range(3,20): f.world.put(x,y,z,0)
			f.world.put(x,2,z,W.ROAD)
	f.want.move = Vector2(0,1)
	var z0: float = f.me.pos.z
	_city_steps(f,20)
	check(f.me.pos.z<z0-1.5 and absf(f.me.pos.x-10.0)<0.01 and f.want.yaw==0.0 and f.want.pitch==0.0,"City: forward goes where you look, and walking never turns the view")
	f.me.pos = Vector3(10,3,10)
	f.me.vel = Vector3.ZERO
	for x in range(8,13): f.world.change(x,3,8,W.CONCRETE)
	_city_steps(f,30)
	check(f.me.pos.y>=3.99 or f.me.pos.z<7.5,"City: one block is a step")
	for x in range(6,15):
		for y in range(3,6): f.world.change(x,y,6,W.CONCRETE)
	f.me.pos = Vector3(10,3,7.6)
	f.me.vel = Vector3.ZERO
	_city_steps(f,40)
	check(f.me.pos.z>7.0 and f.me.pos.y<4.5,"City: a wall holds you")
	f.want.move = Vector2.ZERO
	f.me.pos = Vector3(10,3,12)
	f.me.energy = 100.0
	_city_steps(f,8)
	f.want.jump = true
	_city_steps(f,6)
	var jumped: bool = f.me.pos.y>3.5 and not f.me.flying
	f.want.jump = true
	f.want.up = true
	_city_steps(f,40)
	check(jumped and f.me.flying and f.me.pos.y>8.0 and f.me.energy<100.0,"City: jump, jump again and you fly, which costs energy (%.1f)" % f.me.pos.y)
	f.want.up = false
	f.me.energy = 0.1
	f.me.hp = 100.0
	_city_steps(f,80)
	check(not f.me.flying and f.me.on_ground and f.me.hp>60.0,"City: without energy you come down")
	f.me.energy = 0.0
	f.want.charge = true
	_city_steps(f,60)
	check(f.me.energy>40.0 and f.me.guard,"City: holding the shield charges energy")
	f.want.charge = false

	# --- guns
	f = _city_alone(4)
	for z in range(1,16):
		for x in range(4,16):
			for y in range(3,20): f.world.put(x,y,z,0)
	var foe = f.men[1]
	foe.pos = Vector3(10.5,3,4)
	f.me.pos = Vector3(10,3,13)
	_city_steps(f,2)
	f.want.aim = true
	var to: Vector3 = foe.pos+Vector3(0,1.62,0)-f.camera()
	f.want.yaw = atan2(-to.x,-to.z)
	f.want.pitch = atan2(to.y,Vector2(to.x,to.z).length())
	to = foe.pos+Vector3(0,1.62,0)-f.camera()
	f.want.yaw = atan2(-to.x,-to.z)
	f.want.pitch = atan2(to.y,Vector2(to.x,to.z).length())
	f.want.fire = true
	f.events.clear()
	_city_steps(f,1)
	var heads: Array = f.events.filter(func(e): return e.kind=="hit" and e.head and e.man==1)
	check(heads.size()==1 and f.me.loaded[2]==29 and heads[0].much>25.0 and f.want.pitch>atan2(to.y,Vector2(to.x,to.z).length()),"City: the shot hits what the cross hair shows, the head counts double, the gun kicks up")
	foe.hp = 1e6
	_city_steps(f,200)
	check(f.me.loaded[2]<30 and f.me.reload>0.0 or f.me.spare[2]<60,"City: an empty magazine is changed from the spare rounds")
	var all_rounds: int = f.me.loaded[2]+f.me.spare[2]
	_city_steps(f,1200)
	check(f.me.loaded[2]==0 and f.me.spare[2]==0 and all_rounds<90,"City: rounds run out")
	f.want.fire = false
	f.me.has[4] = true
	f.want.gun = 4
	f.want.pitch = 0.0
	f.want.yaw = PI*0.5
	for y in range(3,9):
		for z in range(8,19): f.world.change(2,y,z,W.BRICK)
	_city_steps(f,2)
	f.want.fire = true
	_city_steps(f,2)
	f.want.fire = false
	_city_steps(f,40)
	check(f.broken>8 and f.material>40,"City: a rocket tears a hole and leaves material (%d)" % f.broken)

	# --- fists, energy
	f = _city_alone(4)
	for z in range(1,24):
		for x in range(1,24):
			for y in range(3,20): f.world.put(x,y,z,0)
	foe = f.men[1]
	foe.pos = Vector3(10,3,8.4)
	foe.hp = 500.0
	f.want.gun = 0
	for y in range(3,7):
		for x in range(5,16): f.world.change(x,y,4,W.WOOD)
	f.want.fire = true
	_city_steps(f,28)
	f.want.fire = false
	_city_steps(f,40)
	check(f.best_combo>=3 and foe.hp<430.0 and foe.pos.z<6.5 and f.broken>0,"City: three blows in a row, the last one throws the enemy through the wall (combo %d, wall %d)" % [f.best_combo,f.broken])
	foe.pos = Vector3(10,3,8.4)
	foe.vel = Vector3.ZERO
	foe.guard = true
	var before: float = foe.hp
	f.harm(foe,40.0,0,false,foe.pos)
	check(is_equal_approx(before-foe.hp,10.0),"City: a block takes three quarters of the damage")
	foe.guard = false
	f.me.energy = 100.0
	before = foe.hp
	f.want.pitch = 0.0
	var began: bool = f.start_beam(f.me)
	check(began and not f.start_beam(f.me) and f.me.energy<60.0,"City: the beam costs energy and does not start twice")
	_city_steps(f,70)
	check(foe.hp<before-40.0 and f.me.beam==0.0,"City: the beam burns what stands in it (%d)" % int(before-foe.hp))
	f.me.energy = 100.0
	f.want.power = true
	_city_steps(f,2)
	var strong: bool = f.me.power>0.0
	_city_steps(f,ceili(City.POWER_TIME/0.025)+4)
	check(strong and f.me.power<=0.0 and f.me.energy<5.0,"City: the strong form lasts a while and empties the energy")

	# --- building
	f.material = 12
	f.me.pos = Vector3(10,3,16)
	f.want.yaw = 0.0
	_city_steps(f,4)
	var plan: Array = f.plan(City.WALL)
	var could: bool = f.can_build(City.WALL)
	f.want.build = City.WALL
	f.want.fire = true
	_city_steps(f,2)
	f.want.fire = false
	check(could and plan.size()==9 and f.material==3 and f.world.kind(plan[0].x,plan[0].y,plan[0].z)==W.BUILT,"City: a wall of nine blocks costs nine material")
	f.want.yaw = PI
	check(not f.can_build(City.RAMP),"City: without material nothing is built")
	f.material = 40
	f.want.build = City.RAMP
	f.want.fire = true
	_city_steps(f,10)
	f.want.fire = false
	f.want.build = -1
	f.want.move = Vector2(0,1)
	_city_steps(f,24)
	check(f.me.pos.y>4.9,"City: you walk up a ramp you built (%.1f)" % f.me.pos.y)
	f.want.move = Vector2.ZERO

	# --- cars
	f = _city_alone(4)
	for z in range(1,60):
		for x in range(1,20):
			for y in range(3,20): f.world.put(x,y,z,0)
			f.world.put(x,2,z,W.ROAD)
	f.cars = [City.Car.new()] as Array[City.Car]
	f.cars[0].pos = Vector3(10,3,40)
	f.me.pos = Vector3(12,3,40)
	for y in range(3,6):
		for x in range(7,14): f.world.change(x,y,14,W.WOOD)
	foe = f.men[1]
	foe.pos = Vector3(10,3,24)
	foe.hp = 500.0
	f.want.use = true
	f.want.move = Vector2(0,1)
	_city_steps(f,90)
	check(f.me.car==0 and f.cars[0].pos.z<24.0 and foe.hp<440.0,"City: you drive a car, and it runs an enemy over (%.0f, %d hp)" % [f.cars[0].pos.z,int(foe.hp)])
	_city_steps(f,50)
	check(f.broken>2,"City: a car at speed breaks through a wooden wall (%d)" % f.broken)
	f.want.move = Vector2.ZERO
	f.want.use = true
	_city_steps(f,3)
	check(f.me.car==-1 and f.cars[0].driver==-1 and f.world.room_for(f.me.pos,0.3,1.78),"City: you get out next to the car (%d, %s, %s)" % [f.me.car,f.me.pos,f.cars[0].pos])

	# --- zone, chests, the end, rewards
	f = _city_alone(4)
	f.me.hp = 50.0
	f.chests = [{"p":f.me.pos,"open":false}]
	_city_steps(f,2)
	check(f.chests[0].open and f.me.hp>90.0 and f.me.armor>0.0 and (f.me.has[1] or f.me.has[3] or f.me.has[4]),"City: a chest gives a gun, rounds, repair and armour, once")
	f.zone_at = Vector3(100,0,100)
	f.zone_r = 20.0
	f.me.armor = 100.0
	before = f.me.hp
	_city_steps(f,40)
	check(is_equal_approx(before-f.me.hp,1.0) and f.me.armor==100.0,"City: outside the zone you lose health, armour does not help")
	var state: Dictionary = Progress.defaults()
	check(f.settle(state).is_empty() and state.city.games==0,"City: no reward while the match runs")
	f.harm(f.men[1],1e6,0,false,f.men[1].pos)
	_city_steps(f,1)
	check(f.won and f.place==1 and not f.running and f.me.kills==1,"City: the last one standing wins")
	var got: Dictionary = f.settle(state)
	check(int(got.coins)>2500 and int(state.coins)==int(got.coins) and state.city.wins==1 and state.city.place==1 and f.settle(state).is_empty() and state.city.games==1,"City: the reward is paid once (%d)" % int(got.coins))
	f = _city_alone(4)
	for man in f.men.slice(1,5): man.alive = true
	f.harm(f.me,1e6,2,false,f.me.pos)
	_city_steps(f,1)
	check(not f.won and f.place==5 and f.men[2].kills==1,"City: who falls gets the place that is left (%d)" % f.place)
	check(City.clean({"wins":"x","kills":NAN,"place":-4,"games":7.0,"other":1})=={"games":7,"wins":0,"kills":0,"broken":0,"place":0,"level":1,"mode":0,"team_wins":0,"duel_wins":0} and City.clean(null).games==0,"City: a broken entry in the save becomes a clean one")
	# Whole matches run to their end, with computer fighters that move and hit each other.
	for number in [11,12]:
		f = City.new()
		f.start(number)
		f.me.pos = Vector3(3,3,3)
		var places: Array = f.men.map(func(m): return m.pos)
		_city_steps(f,240)
		var moved := 0
		for i in range(1,f.men.size()): moved += int(f.men[i].pos.distance_to(places[i])>2.0)
		while f.running and f.elapsed<330.0:
			f.events.clear()
			f.tick(0.05)
		check(moved>=9 and not f.running and f.elapsed<300.0,"City: match %d comes to an end (%d of 14 moved, %d s, place %d)" % [number,moved,int(f.elapsed),f.place])

	# Traffic: drives by itself on the road, can be taken, cars hit each other.
	f = City.new()
	f.start(42)
	for man in f.men:
		man.hp = 1e9
		man.pos = Vector3(3,3,3)
	var driving: Array = f.cars.filter(func(c): return c.auto)
	var starts: Array = driving.map(func(c): return c.pos)
	var way_long := 0.0
	var off_road := 0
	for i in 600:
		f.events.clear()
		f._drive(0.05)
		for k in driving.size():
			way_long += driving[k].pos.distance_to(starts[k])
			starts[k] = driving[k].pos
			if driving[k].auto and not f.world.kind(floori(driving[k].pos.x),2,floori(driving[k].pos.z)) in [1,2,3,4,5]: off_road += 1
	check(driving.size()>=5 and way_long>400.0 and off_road==0,"City: the traffic drives by itself and stays on the road (%d cars, %d m, %d steps beside it)" % [driving.size(),int(way_long),off_road])
	var taxi = driving[0]
	taxi.speed = 0.0
	f.me.pos = taxi.pos+Vector3(1.5,0,0)
	for c in f.cars:
		if c!=taxi: c.pos = Vector3(120,3,3)
	f._enter_or_leave()
	check(f.me.car==f.cars.find(taxi) and not taxi.auto and taxi.driver==0,"City: a car of the traffic can be taken")
	taxi.pos = Vector3(41,3,100)
	taxi.yaw = 0.0
	var hit_one = f.cars[0] if f.cars[0]!=taxi else f.cars[1]
	hit_one.auto = false
	hit_one.speed = 0.0
	hit_one.pos = Vector3(41,3,90)
	hit_one.yaw = 0.0
	f.want.move = Vector2(0,1)
	var hp_was: float = hit_one.hp
	for i in 60: f._drive(0.05)
	check(hit_one.hp<hp_was and hit_one.pos.z<89.0 and taxi.pos.z-hit_one.pos.z>3.4,"City: a car pushes the other one away and never drives through it (%.1f m apart)" % (taxi.pos.z-hit_one.pos.z))
	# A fair start: nobody next to you, and nobody attacks you in the first seconds.
	var closest := INF
	var least := INF
	for number in 8:
		f = City.new()
		f.start(number*11+27)
		for man in f.men.slice(1): closest = minf(closest,man.pos.distance_to(f.me.pos))
		while f.elapsed<5.5: f.tick(0.05)
		least = minf(least,f.me.hp)
	check(closest>18.0 and least>55.0,"City: a fair start (nearest %.0f m, at least %d health after 5 s)" % [closest,int(least)])
	# The other modes.
	f = City.new()
	f.mode = City.TEAM
	f.start(8)
	check(f.men.size()==10 and f.men.filter(func(m): return m.team==0).size()==5 and f.men[1].pos.distance_to(f.men[6].pos)>60.0,"City team: five against five, each at its own end")
	f.harm(f.men[1],50.0,0,false,Vector3.ZERO)
	f.harm(f.men[6],1e6,0,false,Vector3.ZERO)
	check(f.men[1].hp==100.0 and not f.men[6].alive and f.points==[1,0],"City team: friends take no damage, a knockout counts")
	f.men[6].pos = Vector3(70,3,70)
	for i in 65: f._mode_step(0.05)
	check(f.men[6].alive and f.men[6].hp==100.0 and f.men[6].pos.z<20.0,"City team: who is out returns at the own end")
	while f.running and f.elapsed<260.0:
		f.events.clear()
		f.tick(0.05)
	check(not f.running and f.points[0]+f.points[1]>10,"City team: a match ends (%s after %d s)" % [f.points,int(f.elapsed)])
	f = City.new()
	f.mode = City.DUEL
	f.start(8)
	check(f.men.size()==2 and f.me.hp==160.0 and f.men[1].pos.distance_to(f.me.pos)>12.0,"City duel: one opponent, both with the same health")
	f.harm(f.men[1],1e6,0,false,Vector3.ZERO)
	for i in 60: f.tick(0.05)
	check(f.points==[1,0] and f.duel_round==2 and f.men[1].alive and f.running,"City duel: the next round starts")
	f.harm(f.men[1],1e6,0,false,Vector3.ZERO)
	for i in 60: f.tick(0.05)
	var duel_state: Dictionary = plain.duplicate(true)
	var duel_wins := int(duel_state.city.duel_wins)
	check(not f.running and f.won and not f.settle(duel_state).is_empty() and int(duel_state.city.duel_wins)==duel_wins+1 and int(duel_state.city.wins)==int(plain.city.wins),"City duel: two rounds win, and only the duels count it")
	var lost := 0
	for number in 3:
		f = City.new()
		f.mode = City.DUEL
		f.start(number+3)
		while f.running and f.elapsed<200.0:
			f.events.clear()
			f.tick(0.05)
		lost += int(not f.running and not f.won)
	check(lost==3,"City duel: the opponent attacks, who stands still loses (%d of 3)" % lost)
	f = City.new()
	f.mode = City.FREE
	f.start(8)
	f.harm(f.me,1e6,-1,false,Vector3.ZERO)
	for i in 100: f.tick(0.05)
	check(f.men.size()==1 and f.running and f.me.alive and f.material==999 and f.me.has[4] and f.settle(plain.duplicate(true)).is_empty(),"City free building: no enemies, no end, no reward")
	# Levels and daytime.
	var hits: Array = []
	var pays: Array = []
	for step in 3:
		f = City.new()
		f.level = step
		f.start(5)
		f.harm(f.me,40.0,1,false,Vector3.ZERO)
		hits.append(100.0-f.me.hp)
		f.me.kills = 5
		f.place = 3
		pays.append(f.reward().coins)
	check(hits[0]<hits[1] and hits[1]<hits[2] and pays[0]<pays[1] and pays[1]<pays[2],"City: a harder level hits harder and pays more (%s, %s)" % [hits,pays])
	check(City.clean({"level":9}).level==2 and City.clean({}).level==1,"City: the level in the save stays between easy and hard")
	var seen_hours := {}
	for number in 40: seen_hours[City.hour_of(number)] = true
	check(seen_hours.size()==3,"City: day, evening and night all appear")


func _check_files() -> void:
	var presets := FileAccess.get_file_as_string("res://export_presets.cfg")
	check(presets.count('version/name="%s"' % BuildInfo.VERSION)==2 and presets.count("version/code=%d\n" % BuildInfo.CODE)==2,"The version is the same in the game and in both Android presets")
	check(presets.count('package/unique_name="com.broosskyy.blockcity"')==2 and not "destroy" in presets.to_lower(),"The app has its own package name, nothing of the other game")
	check(not "permissions/internet" in presets and presets.count("permissions/vibrate=true")==2,"The app asks for vibration only")
	check("keine Verbindungen zu Servern" in FileAccess.get_file_as_string("res://docs/store/DATENSCHUTZ.md"),"The privacy text says that nothing is sent")
	var missing: Array = []
	var count := 0
	for kind in Bank.TAKES:
		for take in int(Bank.TAKES[kind]):
			count += 1
			if not ResourceLoader.exists(Bank.path(kind,take)): missing.append(Bank.path(kind,take))
	check(missing.is_empty() and count==68,"All %d sounds are there %s" % [count,missing])
	# Every sound a script plays is in the bank.
	var asks := RegEx.create_from_string('sfx\\.play\\(([^\\n]*)')
	var word := RegEx.create_from_string('"([a-z_]+)"')
	var unknown: Array = []
	for hit in asks.search_all(FileAccess.get_file_as_string("res://ui/city_view.gd")):
		for one in word.search_all(hit.get_string(1).split(")\n")[0]):
			var kind := one.get_string(1)
			if not Bank.TAKES.has(kind): unknown.append(kind)
	check(unknown.is_empty(),"No script asks for a sound that does not exist %s" % [unknown])

func _check_save() -> void:
	var data := Progress.defaults()
	data.coins = 777
	data.xp = 1234
	data.look = "ember"
	data.looks = ["blue","ember"]
	data.city.wins = 3
	check(Progress.save_state(data) and Progress.load_state()==data,"The save comes back exactly as it was")
	data.coins = 800
	Progress.save_state(data)
	var file := FileAccess.open(Progress.PATH,FileAccess.WRITE)
	file.store_string("{ broken")
	file.close()
	check(Progress.load_state().coins==777,"A damaged save: the backup steps in")
	check(Progress.save_state(data) and Progress.load_state().coins==800 and int(Progress._read(Progress.BACKUP).coins)==777,"A damaged save never replaces the good backup")
	file = FileAccess.open(Progress.PATH,FileAccess.WRITE)
	file.store_string(JSON.stringify({"version":99,"coins":5}))
	file.close()
	check(Progress.load_state().coins==777 and FileAccess.get_file_as_string(Progress.FUTURE).contains("99"),"A save of a newer game is kept, not destroyed")
	var odd := Progress.clean({"version":1,"coins":-5,"xp":NAN,"look":"night","looks":["night","x",3],"language":"fr","music_volume":900,"tasks":{"day":4,"kills":99,"paid":["wins",1]},"city":[]})
	check(odd.coins==0 and odd.xp==0 and odd.look=="night" and odd.looks==["blue","night"] and odd.language in ["en","de"] and odd.music_volume==100 and odd.tasks.kills==10 and odd.tasks.paid==["wins"] and odd.city.games==0,"Odd values in a save become clean ones")
	check(Progress.clean({"look":"night"}).look=="blue","A look that is not owned is not worn")
	for path in [Progress.PATH,Progress.BACKUP,Progress.FUTURE]: DirAccess.remove_absolute(ProjectSettings.globalize_path(path))

func _check_progress() -> void:
	var rising := true
	for at in range(1,Progress.TOP_LEVEL): rising = rising and Progress.xp_for(at+1)>Progress.xp_for(at) and Progress.level(Progress.xp_for(at+1))==at+1 and Progress.level(Progress.xp_for(at+1)-1)==at
	check(rising and Progress.level(0)==1 and Progress.level(Progress.MOST)==Progress.TOP_LEVEL,"Levels rise step by step up to the last one")
	var data := Progress.defaults()
	check(not Progress.take_look(data,1) and data.look=="blue","A look without enough coins stays closed")
	data.coins = 6000
	check(not Progress.can_buy(data,2),"A look can need a level as well")
	check(Progress.take_look(data,1) and data.coins==3500 and data.look=="ember" and Progress.take_look(data,0) and data.look=="blue" and Progress.take_look(data,1) and data.coins==3500,"A look is paid once and can be changed freely")
	var f = City.new()
	f.start(5)
	for man in f.men.slice(1): f.harm(man,1e6,0,false,Vector3.ZERO)
	f.tick(0.05)
	data = Progress.defaults()
	var got := Progress.settle(data,f,100)
	check(not f.running and f.won and got.tasks.size()>=2 and "wins" in got.tasks and "kills" in got.tasks and got.level_up and data.xp==got.xp and data.coins==got.coins+got.level_pay,"A won match pays coins, XP, tasks of the day and the level (%s)" % [got])
	check(Progress.settle(data,f,100).is_empty() and data.city.games==1,"The same match pays only once")
	var again = City.new()
	again.start(6)
	for man in again.men.slice(1): again.harm(man,1e6,0,false,Vector3.ZERO)
	again.tick(0.05)
	check(not "wins" in Progress.settle(data,again,100).tasks,"A task pays once a day")
	Progress.new_day(data,99)
	var kept: bool = "wins" in data.tasks.paid
	Progress.new_day(data,101)
	check(kept and data.tasks.paid.is_empty() and data.tasks.wins==0,"New tasks come with a new day, not with a clock turned back")

func _check_app() -> void:
	var app = load("res://main.tscn").instantiate()
	root.add_child(app)
	await process_frame
	var v = app.view
	check(v.visible and v.page==v.Page.START and v.play_button.text in ["PLAY","SPIELEN"],"The game opens on its first page")
	var texts: Array = []
	for i in 4:
		v.mode_buttons[i].pressed.emit()
		texts.append(v.column.get_child(3).text)
	check(v.fight.mode==City.FREE and v.level_button.disabled and texts.size()==4 and texts[0]!=texts[1] and texts[1]!=texts[2] and texts[2]!=texts[3],"Four modes on the first page, each explained")
	v.mode_buttons[0].pressed.emit()
	v.level_button.pressed.emit()
	check(v.fight.level==2 and "1" in v.level_button.text,"The difficulty is chosen on the first page")
	v.play_button.pressed.emit()
	check(v.page==v.Page.HELP and not app.data.helped,"Before the very first match the controls are explained")
	v._show_page(v.Page.START)
	# Every page opens, has a way back, and the back key leaves it.
	for next in [v.Page.FIGURE,v.Page.PROGRESS,v.Page.SETTINGS,v.Page.NO_3D]:
		v._show_page(next)
		await process_frame
		var buttons: Array = v.column.find_children("*","Button",true,false)
		check(buttons.size()>=1 and v.sheet.visible and buttons[-1].text in ["BACK","ZURÜCK"],"Page %d has a way back" % next)
		v.back_step()
		check(v.page==v.Page.START,"The back key leaves page %d" % next)
	check(v.stage==null,"The stage of the figure is gone after its page")
	v._show_page(v.Page.ABOUT)
	var about = v.column.get_child(1)
	var full := true
	for i in about.picker.item_count:
		about.show_licence(i)
		full = full and about.licence.text.length()>100
	check(full and about.picker.item_count>5,"Every licence shows its text (%d)" % about.picker.item_count)
	v.back_step()
	check(v.page==v.Page.SETTINGS,"The back key goes from the licences to the settings")
	# Settings reach the save.
	var before: bool = app.data.effects
	for button in v.column.find_children("*","Button",true,false):
		if button.text.begins_with("EFFE"): button.pressed.emit(); break
	check(app.data.effects!=before and v.calm==before and Progress.load_state().effects!=before,"A setting is used at once and saved")
	app.data.effects = before
	v.calm = not before
	var speaks: bool = v.german
	for button in v.column.find_children("*","Button",true,false):
		if button.text.begins_with("LANG") or button.text.begins_with("SPRA"): button.pressed.emit(); break
	check(v.german!=speaks and v.column.get_child(0).text==("SETTINGS" if speaks else "EINSTELLUNGEN"),"The language changes at once")
	app.data.sound_volume = 0
	app._volume()
	check(AudioServer.is_bus_mute(AudioServer.get_bus_index("SFX")),"Volume zero is silent")
	app.data.sound_volume = 100
	app._volume()
	# A look is bought and worn in the match.
	app.data.coins = 2600
	v._show_page(v.Page.FIGURE)
	v.look_seen = 1
	v._show_page(v.Page.FIGURE)
	check(v.look_seen==1 and not v.look_button.disabled,"The next look is shown and can be bought")
	v.look_button.pressed.emit()
	check(app.data.look=="ember" and app.data.coins==100 and v.look_button.disabled,"The look is bought and worn")
	v._show_page(v.Page.LOADING)
	v._lay_out_again()
	check(v.page==v.Page.LOADING,"Turning the phone does not throw a starting match back")
	v.back_step()
	check(v.page==v.Page.START,"The back key stops the loading")
	app.data.helped = false
	v.play_button.pressed.emit()
	v.tested_seed = 4
	v.play_button.pressed.emit()
	var waited := 0
	while v.page!=v.Page.FIGHT and waited<900:
		waited += 1
		await process_frame
	check(app.data.helped and v.page==v.Page.FIGHT and v.picture.blocks.pieces.size()>80,"The city is built (%d pieces after %d frames)" % [v.picture.blocks.pieces.size(),waited])
	check(v.picture.own_paint==9 and v.picture.own_scarf==Color("#f2c14e"),"The figure wears the chosen look")
	v.touch = true
	var yaw: float = v.fight.want.yaw
	v._down(0,Vector2(90,v.size.y-150))
	v._drag(0,Vector2(90,v.size.y-230))
	v._down(1,Vector2(v.size.x*0.7,v.size.y*0.45))
	for i in 4: await process_frame
	check(v.stick.y<-0.9 and v.fight.want.move.y>0.9 and v.fight.want.yaw==yaw,"City: the left thumb walks and does not turn the view")
	v._drag(1,Vector2(v.size.x*0.7+40,v.size.y*0.45))
	check(v.fight.want.yaw<yaw and v.stick.y<-0.9,"City: the right thumb turns the view while the left one walks")
	yaw = v.fight.want.yaw
	v._up(1)
	var where: Vector2 = v.buttons().fire[0]
	v._down(1,where)
	v._drag(1,where+Vector2(-30,0))
	await process_frame
	check(v.fight.want.fire and v.fight.want.yaw>yaw-0.2 and v.fight.want.yaw!=yaw,"City: the thumb on the fire button aims at the same time")
	v._up(1)
	v._up(0)
	await process_frame
	check(not v.fight.want.fire and v.fight.want.move==Vector2.ZERO,"City: lifted fingers stop everything")
	# No button covers another one, and all are on the screen, however big it is.
	var old_size: Vector2 = v.size
	var clear := true
	for screen in [Vector2(640,1138),Vector2(640,1400),Vector2(1600,740),Vector2(1200,900)]:
		v.size = screen
		for state_now in 3:
			v.fight.me.flying = state_now==1
			v.fight.me.energy = 100.0
			v.fight.me.loaded[2] = 3
			v.build = 0 if state_now==2 else -1
			var list: Dictionary = v.buttons()
			for a in list:
				var spot: Vector2 = list[a][0]
				if not Rect2(Vector2.ZERO,screen).grow(-list[a][1]).has_point(spot): clear = false
				for b in list:
					if a<b and spot.distance_to(list[b][0])<list[a][1]+list[b][1]: clear = false
				for slot in v.slots():
					if slot.grow(list[a][1]).has_point(spot): clear = false
	v.size = old_size
	v.build = -1
	v.fight.me.flying = false
	check(clear,"City: the buttons never cover each other")
	v.act("build")
	v.act("slot1")
	var picked: bool = v.build==1
	v.act("build")
	check(picked and v.build==-1,"City: the build button changes the row to walls and ramps and back")
	v.back_step()
	check(v.page==v.Page.PAUSE and v.sheet.visible,"City: the back key pauses")
	var stands: float = v.fight.elapsed
	for i in 3: await process_frame
	check(v.fight.elapsed==stands,"City: nothing moves in the pause")
	v.resume()
	app.data.coins = 0
	for man in v.fight.men.slice(1): man.alive = false
	for i in 3: await process_frame
	check(v.page==v.Page.END and not v.reward_lines.is_empty() and app.data.coins>0 and app.data.city.wins>=1 and app.data.city.level==2 and Progress.load_state().coins==app.data.coins,"The end shows the reward, and it is saved")
	v.back_step()
	check(v.page==v.Page.START,"After the end the back key goes to the first page")
	v.start_match()
	waited = 0
	while v.page!=v.Page.FIGHT and waited<900:
		waited += 1
		await process_frame
	check(v.page==v.Page.FIGHT and v.fight.running and v.fight.men.size()==15,"A second match starts")
	v._notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	check(v.page==v.Page.PAUSE,"Leaving the app pauses the match")
	app.queue_free()
	await process_frame
