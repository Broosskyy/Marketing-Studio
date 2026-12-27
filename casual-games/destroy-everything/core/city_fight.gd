extends RefCounted
# The rules of the block city: you against computer fighters, the last one standing wins. Guns, fists, energy,
# building, cars and a zone that closes. Knows no picture and no buttons: ui/city_view.gd fills "want" and draws.
const World = preload("res://core/block_world.gd")
const Hero = preload("res://core/hero_progress.gd")
const Pass = preload("res://core/destroyer_pass.gd")
const BOTS := 14
const HITS_YOU := [0.34,0.55,0.80]     # by level: how hard computer fighters hit you
const HARDER := [-0.12,0.0,0.15]
const PAYS := [0.6,1.0,1.5]
const TRAFFIC := 7
# Last one standing, five against five, one against one, building without enemies.
enum { LAST, TEAM, DUEL, FREE }
const TEAM_GOAL := 20
const TEAM_TIME := 240.0
const DUEL_ROUNDS := 2
const BACK_AFTER := 3.0
const PEACE := 6.0            # seconds at the start in which nobody attacks you, unless you do
const HEADINGS := [Vector3(0,0,-1),Vector3(1,0,0),Vector3(0,0,1),Vector3(-1,0,0)]
const TALL := 1.78
const HALF := 0.3
const EYES := 1.60
const PULL := 21.0           # gravity
const JUMP := 7.9
const WALK := 5.2
const RUN := 7.8
const FLY := 12.5
enum { FISTS, PISTOL, RIFLE, SHOTGUN, ROCKET, ENERGY }
# damage, seconds between shots, magazine, spread (hip), spread (aimed), kick, pellets, reach, reload, damage to blocks
const GUNS := [
	[24.0,0.30,0,0.0,0.0,0.0,1,2.3,0.0,60.0],
	[26.0,0.20,12,0.020,0.004,0.012,1,90.0,1.2,14.0],
	[19.0,0.095,30,0.034,0.009,0.010,1,120.0,1.8,12.0],
	[11.0,0.80,6,0.085,0.055,0.045,8,34.0,2.2,16.0],
	[95.0,1.10,1,0.010,0.002,0.050,1,140.0,2.0,0.0],
	[30.0,0.24,0,0.012,0.004,0.004,1,90.0,0.0,0.0]]
const SPARE := [0,60,150,30,6,0]         # most rounds you can carry
const BEAM_COST := 45.0
const BEAM_TIME := 1.5
const POWER_TIME := 14.0
# Build pieces: name, blocks
enum { WALL, RAMP, FLOOR, BLOCK }
# wait, closing time, radius afterwards, damage per second outside
const ZONES := [[35.0,30.0,52.0,1.0],[25.0,25.0,34.0,2.0],[20.0,22.0,20.0,4.0],[15.0,20.0,9.0,7.0],[10.0,20.0,2.0,12.0]]
const FIGHTER_NAMES := ["Volt","Rost","Nadel","Kobalt","Funke","Amboss","Wespe","Titan","Splitter","Radar","Komet","Zange","Orkan","Blitz"]

class Fighter:
	var id := 0
	var name := ""
	var bot := true
	var pos := Vector3.ZERO
	var vel := Vector3.ZERO
	var yaw := 0.0
	var pitch := 0.0
	var hp := 100.0
	var full := 100.0
	var team := -1               # -1: everybody for themselves
	var back := 0.0              # seconds until it returns
	var armor := 0.0
	var energy := 40.0
	var alive := true
	var on_ground := false
	var flying := false
	var gun := 2
	var has := [true,false,true,false,false,true]
	var loaded := [0,12,30,6,1,0]
	var spare := [0,0,60,0,0,0]
	var wait := 0.0              # until the next shot
	var reload := 0.0
	var bloom := 0.0             # spread that grows while firing
	var combo := 0
	var combo_left := 0.0
	var strike := 0.0            # animation of the last blow, 1..0
	var move_kind := 0           # 0 left punch, 1 right punch, 2 kick, 3 uppercut
	var guard := false
	var stun := 0.0
	var flung := 0.0             # thrown through the air: breaks what it hits
	var flung_by := -1
	var charging := false
	var beam := 0.0
	var beam_end := Vector3.ZERO
	var power := 0.0
	var climb := 0.0             # the body went up a step; the picture follows softly
	var car := -1
	var kills := 0
	var last_hit := -1
	var hurt_time := 9.0
	var speed_now := 0.0
	var shot_age := 9.0
	# Only computer fighters.
	var foe := -1
	var look_wait := 0.0
	var goal := Vector3.ZERO
	var turn_side := 1.0
	var dodge := 0.0
	var stuck := 0.0
	var skill := 0.5
	var burst := 0.0

class Car:
	var pos := Vector3.ZERO
	var yaw := 0.0
	var speed := 0.0
	var fall := 0.0
	var hp := 260.0
	var tone := 0
	var driver := -1
	var alive := true
	var steer := 0.0
	var tilt := 0.0
	# Traffic: drives by itself along the right lane until somebody takes it.
	var auto := false
	var node := Vector2i.ZERO    # crossing ahead
	var way := 0                 # 0 -z, 1 +x, 2 +z, 3 -x
	var turning := false
	var fear := 0.0
	var look := 0.0              # until it looks ahead again
	var blocked := false
	var held := 0.0              # how long something stands in the way
	var shove := Vector3.ZERO    # pushed by another car

# What the player wants in this moment. Set by the view, read by tick().
class Want:
	var move := Vector2.ZERO     # x right, y forward
	var yaw := 0.0
	var pitch := 0.0
	var fire := false
	var aim := false
	var jump := false            # pressed since the last step
	var up := false              # held
	var down := false
	var run := false
	var charge := false          # guard and charge
	var reload := false
	var use := false             # car
	var gun := -1
	var build := -1              # -1: not building
	var power := false
	var assist := 0.0            # touch screens: how far (radians) a shot is pulled to a target

var world := World.new()
var men: Array[Fighter] = []
var me: Fighter
var cars: Array[Car] = []
var rockets: Array = []          # {p, v, by, kind, age}
var chests: Array = []           # {p, open}
var events: Array = []
var want := Want.new()
var dice := RandomNumberGenerator.new()
var elapsed := 0.0
var running := false
var won := false
var place := 0
var settled := false
var material := 40
var broken := 0
var best_combo := 0
var score := 0
var mode := LAST
var points := [0,0]              # teams or duel: yours, theirs
var duel_round := 1
var break_left := 0.0            # between two rounds of a duel
var level := 1                   # 0 easy, 1 normal, 2 hard
var hour := 0                    # 0 day, 1 evening, 2 night
var ego := false                 # view through the eyes
var zone_at := Vector3.ZERO
var zone_from := Vector3.ZERO
var zone_to := Vector3.ZERO
var zone_r := 110.0
var zone_old := 110.0
var zone_step := 0
var zone_time := 0.0
var build_wait := 0.0
var fire_was := false
var gone: Array = []             # blocks broken in this step

func start(seed_number: int) -> void:
	dice.seed = seed_number
	world.build(seed_number)
	men.clear(); cars.clear(); rockets.clear(); chests.clear(); events.clear()
	want = Want.new()
	struck = false
	elapsed = 0.0; running = true; won = false; settled = false; place = 0
	material = 40; broken = 0; best_combo = 0; score = 0
	for p in world.chests: chests.append({"p":p,"open":false})
	for spot in world.parking:
		var car := Car.new()
		car.pos = spot[0]
		car.yaw = spot[1]
		car.tone = cars.size()%6
		cars.append(car)
	_start_traffic()
	hour = hour_of(seed_number)
	var spots := world.spawns.duplicate()
	for i in range(spots.size()-1,0,-1):
		var j := dice.randi_range(0,i)
		var keep: Vector3 = spots[i]
		spots[i] = spots[j]
		spots[j] = keep
	points = [0,0]; duel_round = 1; break_left = 0.0
	for i in 1+[BOTS,9,1,0][mode]:
		var man := Fighter.new()
		man.id = i
		man.bot = i>0
		man.name = "" if i==0 else FIGHTER_NAMES[(i-1)%FIGHTER_NAMES.size()]
		man.pos = spots[i%spots.size()]+Vector3(dice.randf_range(-2,2),0.01,dice.randf_range(-2,2))
		man.yaw = dice.randf()*TAU
		man.goal = man.pos
		if man.bot:
			man.skill = clampf(dice.randf_range(0.15,0.85)+HARDER[level],0.05,1.0)
			man.gun = [PISTOL,RIFLE,RIFLE,SHOTGUN,FISTS,ENERGY][dice.randi_range(0,5)]
			man.look_wait = dice.randf()*0.4
			man.turn_side = -1.0 if dice.randf()<0.5 else 1.0
		men.append(man)
	me = men[0]
	# Nobody else starts within sight of you.
	for man in men:
		if mode==LAST and man!=me and man.pos.distance_to(me.pos)<24.0:
			var free := spots.slice(BOTS+1).filter(func(p: Vector3) -> bool: return p.distance_to(me.pos)>=24.0 and not men.any(func(other: Fighter) -> bool: return other.pos.distance_to(p)<6.0))
			if not free.is_empty():
				man.pos = free[dice.randi_range(0,free.size()-1)]+Vector3(0,0.01,0)
				man.goal = man.pos
	# You look into the city.
	var middle := Vector3(World.W*0.5,0,World.D*0.5)
	me.yaw = atan2(-(middle.x-me.pos.x),-(middle.z-me.pos.z))
	want.yaw = me.yaw
	zone_step = 0; zone_time = 0.0; zone_r = 110.0; zone_old = 110.0
	zone_at = middle; zone_from = middle
	if mode==LAST: _next_zone()
	else: _set_up_mode()

func _set_up_mode() -> void:
	zone_step = ZONES.size()
	zone_r = 400.0
	match mode:
		TEAM:
			for man in men:
				man.team = 0 if man.id<5 else 1
				man.pos = _base(man)
				man.goal = Vector3.ZERO
		DUEL:
			zone_at = _crossing(Vector2i(dice.randi_range(1,3),dice.randi_range(1,3)))
			zone_r = 27.0
			men[1].skill = [0.45,0.72,0.95][level]
			for man in men:
				man.team = man.id
				man.full = 160.0
				man.has = [true,false,false,false,false,true]
			_place_duel()
		FREE:
			for gun in 6: me.has[gun] = true
	want.yaw = atan2(me.pos.x-zone_at.x,me.pos.z-zone_at.z)
	me.yaw = want.yaw

func _place_duel() -> void:
	for man in men:
		var side := 9.0 if man.id==0 else -9.0
		man.pos = Vector3(zone_at.x,0,zone_at.z+side)
		man.pos.y = world.floor_below(man.pos+Vector3(0,World.H-1,0))+0.01
		man.yaw = 0.0 if man.id==0 else PI
		man.gun = FISTS
		man.energy = 40.0
		_revive(man)
	want.yaw = 0.0
	want.pitch = 0.0

func _revive(man: Fighter) -> void:
	man.alive = true
	man.hp = man.full
	man.armor = 0.0
	man.vel = Vector3.ZERO
	man.stun = 0.0; man.flung = 0.0; man.beam = 0.0; man.power = 0.0; man.wait = 0.0; man.reload = 0.0
	man.flying = false; man.guard = false
	man.last_hit = -1
	man.foe = -1
	man.beam_end = Vector3.ZERO

# Each team returns at its own end of the city, away from the others.
func _base(man: Fighter) -> Vector3:
	var best := Vector3.ZERO
	var most := -1.0
	for i in 5:
		var spot := _crossing(Vector2i(i,4 if man.team==0 else 0))+Vector3(dice.randf_range(-2.5,2.5),0.01,dice.randf_range(-2.5,2.5))
		var near := 60.0+dice.randf()*25.0
		for other in men:
			if other==man or not other.alive: continue
			var far := other.pos.distance_to(spot)
			near = minf(near,far if other.team!=man.team else far*6.0)
		if near>most:
			most = near
			best = spot
	if not world.room_for(best,HALF,TALL): best.y = world.floor_below(best+Vector3(0,World.H-4,0))+0.01
	return best

func friends(a: Fighter, b: Fighter) -> bool:
	return a!=b and a.team>=0 and a.team==b.team

func _mode_step(delta: float) -> void:
	match mode:
		LAST:
			if me.alive and alive_count()==1: _end(true)
			elif not me.alive: _end(false)
		TEAM,FREE:
			for man in men:
				if man.alive: continue
				man.back -= delta
				if man.back>0.0: continue
				man.pos = _base(man) if mode==TEAM else _crossing(Vector2i(dice.randi_range(0,4),dice.randi_range(0,4)))+Vector3(0,0.05,0)
				_revive(man)
				man.loaded = [0,12,30,6,1,0]
				man.spare[RIFLE] = maxi(man.spare[RIFLE],60)
				events.append({"kind":"back","man":man.id})
			if mode==FREE:
				material = 999
				me.energy = maxf(me.energy,60.0)
				me.spare = SPARE.duplicate()
			elif points[0]>=TEAM_GOAL or points[1]>=TEAM_GOAL or elapsed>=TEAM_TIME: _end(points[0]>points[1])
		DUEL:
			if break_left>0.0:
				break_left -= delta
				if break_left<=0.0:
					if maxi(points[0],points[1])>=DUEL_ROUNDS: _end(points[0]>points[1])
					else:
						duel_round += 1
						_place_duel()
						events.append({"kind":"round"})
			elif not me.alive or not men[1].alive:
				points[0 if me.alive else 1] += 1
				break_left = 2.2

static func hour_of(seed_number: int) -> int:
	var luck := posmod(seed_number*7919+31,100)
	return 0 if luck<45 else 1 if luck<72 else 2

func alive_count() -> int:
	var n := 0
	for man in men: n += int(man.alive)
	return n

static func way_of(yaw: float, pitch: float) -> Vector3:
	return Vector3(-sin(yaw)*cos(pitch),sin(pitch),-cos(yaw)*cos(pitch))

static func right_of(yaw: float) -> Vector3:
	return Vector3(cos(yaw),0,-sin(yaw))

func eyes(man: Fighter) -> Vector3:
	return man.pos+Vector3(0,EYES,0)

# Where the player's camera stands: over the shoulder, never inside a wall; or in the eyes.
func camera() -> Vector3:
	var head := eyes(me)-Vector3(0,me.climb,0)
	var way := way_of(want.yaw,want.pitch)
	if me.car>=0:
		var from: Vector3 = cars[me.car].pos+Vector3(0,1.9,0)
		return _back_off(from,-way*6.2+Vector3(0,0.7,0))
	if ego: return head
	var close := want.aim and me.gun!=FISTS
	var side := _back_off(head,right_of(want.yaw)*(0.55 if close else 0.62)+Vector3(0,0.18,0))
	return _back_off(side,-way*(1.5 if close else 4.6 if me.flying else 3.7))

func _back_off(from: Vector3, by: Vector3) -> Vector3:
	var far := by.length()
	var way := by/maxf(far,0.001)
	var free_way := far
	for shift in [Vector3.ZERO,Vector3(0,0.22,0),Vector3(0,-0.22,0),right_of(want.yaw)*0.22,right_of(want.yaw)*-0.22]:
		var hit := world.ray(from+shift,way,far+0.25)
		if not hit.is_empty(): free_way = minf(free_way,maxf(0.0,float(hit.far)-0.25))
	return from+way*free_way

# ---------------------------------------------------------------- one step
func tick(delta: float) -> void:
	if not running: return
	delta = clampf(delta,0.0,0.05)
	elapsed += delta
	gone.clear()
	_zone(delta)
	_player(delta)
	for man in men:
		if man.bot and man.alive: _think(man,delta)
	for man in men:
		if man.alive: _body(man,delta)
	_drive(delta)
	_fly_rockets(delta)
	_fall_down()
	_open_chests()
	_mode_step(delta)

func _end(victory: bool) -> void:
	won = victory
	place = 1 if victory else alive_count()+1 if mode==LAST else 2
	running = false
	events.append({"kind":"end","won":victory})

func _next_zone() -> void:
	if zone_step>=ZONES.size(): return
	var r: float = ZONES[zone_step][2]
	var space := maxf(0.0,zone_r-r)*(0.45 if zone_step>0 else 0.35)
	var turn := dice.randf()*TAU
	zone_from = zone_at
	zone_to = zone_at+Vector3(cos(turn),0,sin(turn))*space*dice.randf()
	var keep := minf(r+12.0,World.W*0.5)
	zone_to.x = clampf(zone_to.x,keep,World.W-keep)
	zone_to.z = clampf(zone_to.z,keep,World.D-keep)
	zone_old = zone_r

func zone_closing() -> bool:
	return zone_step<ZONES.size() and zone_time>float(ZONES[zone_step][0])

# Seconds until the zone starts or stops closing.
func zone_left() -> float:
	if zone_step>=ZONES.size(): return 0.0
	var z: Array = ZONES[zone_step]
	return float(z[0])-zone_time if zone_time<z[0] else float(z[0])+float(z[1])-zone_time

func in_zone(p: Vector3) -> bool:
	return Vector2(p.x-zone_at.x,p.z-zone_at.z).length()<=zone_r

func _zone(delta: float) -> void:
	var before := zone_closing()
	zone_time += delta
	if zone_step<ZONES.size():
		var z: Array = ZONES[zone_step]
		if zone_closing():
			if not before: events.append({"kind":"zone"})
			var part := clampf((zone_time-float(z[0]))/float(z[1]),0.0,1.0)
			zone_at = zone_from.lerp(zone_to,part)
			zone_r = lerpf(zone_old,z[2],part)
			if part>=1.0:
				zone_step += 1
				zone_time = 0.0
				_next_zone()
	var pain: float = ZONES[mini(zone_step,ZONES.size()-1)][3]
	for man in men:
		if man.alive and not in_zone(man.pos): harm(man,pain*delta,-1,false,man.pos,true)

# ---------------------------------------------------------------- the player
func _player(delta: float) -> void:
	var man := me
	if not man.alive: return
	man.yaw = want.yaw
	man.pitch = want.pitch
	if want.use:
		want.use = false
		_enter_or_leave()
	if want.gun>=0:
		if man.has[want.gun] and want.gun!=man.gun:
			man.gun = want.gun
			man.reload = 0.0
			man.combo = 0
			events.append({"kind":"switch"})
		want.gun = -1
	if want.power:
		want.power = false
		if man.energy>=100.0 and man.power<=0.0:
			man.power = POWER_TIME
			events.append({"kind":"power","p":man.pos})
			_push_away(man,5.0,20.0)
	if man.car>=0:
		man.guard = false; man.charging = false
		want.jump = false
		return
	if want.jump:
		want.jump = false
		if man.on_ground:
			man.vel.y = JUMP
			man.on_ground = false
			events.append({"kind":"jump"})
		elif man.flying: man.flying = false
		elif man.energy>=8.0:
			# A second jump in the air: fly.
			man.flying = true
			man.vel.y = 3.0
			events.append({"kind":"fly"})
	man.charging = want.charge and man.stun<=0.0
	man.guard = man.charging
	if want.reload:
		want.reload = false
		_reload(man)
	build_wait -= delta
	if man.stun<=0.0 and want.build>=0:
		if want.fire and build_wait<=0.0 and _build(want.build): build_wait = 0.22
	elif man.stun<=0.0 and man.beam<=0.0:
		if want.fire and not man.guard: _use_gun(man,want.fire and not fire_was)
	fire_was = want.fire

func _wish(man: Fighter) -> Vector3:
	if man.stun>0.0: return Vector3.ZERO
	var ahead := Vector3(-sin(want.yaw),0,-cos(want.yaw))
	var wish := right_of(want.yaw)*want.move.x+ahead*want.move.y
	if wish.length()>1.0: wish = wish.normalized()
	return wish

func _reload(man: Fighter) -> void:
	var g: Array = GUNS[man.gun]
	if g[2]==0 or man.reload>0.0 or man.loaded[man.gun]>=g[2] or (man.spare[man.gun]<=0 and not man.bot): return
	man.reload = g[8]
	if not man.bot: events.append({"kind":"reload"})

# ---------------------------------------------------------------- shooting and hitting
func _use_gun(man: Fighter, fresh: bool) -> void:
	if man.wait>0.0 or man.reload>0.0: return
	if man.gun==FISTS:
		_blow(man)
		return
	var g: Array = GUNS[man.gun]
	if man.gun==ENERGY:
		if man.energy<6.0:
			if fresh and not man.bot: events.append({"kind":"empty"})
			return
		man.energy -= 6.0
	elif man.loaded[man.gun]<=0:
		if fresh and man.spare[man.gun]<=0 and not man.bot: events.append({"kind":"empty"})
		_reload(man)
		return
	else: man.loaded[man.gun] -= 1
	man.wait = g[1]
	man.shot_age = 0.0
	var aimed := want.aim if not man.bot else true
	var spread: float = (g[4] if aimed else g[3])*(1.0+man.bloom*2.2)+(0.012 if man.speed_now>1.0 and not aimed else 0.0)
	if man.bot: spread = lerpf(0.085,0.022,man.skill)
	man.bloom = minf(1.0,man.bloom+float(g[1])*1.6)
	var way := way_of(man.yaw,man.pitch)
	var from := muzzle(man)
	if not man.bot:
		# The shot goes where the cross hair points, seen from the camera.
		var seen := camera()
		var start: float = maxf(0.0,(eyes(man)-seen).dot(way)) if not ego else 0.0
		way = _pull(seen+way*start,way,want.assist)
		var aim_hit := _first(seen+way*start,way,g[7],man.id)
		way = ((aim_hit.at as Vector3)-from).normalized()
		if way.dot(way_of(man.yaw,man.pitch))<0.2: way = way_of(man.yaw,man.pitch)
		want.pitch = minf(1.45,want.pitch+float(g[5])*(0.6 if aimed else 1.0))
		want.yaw += dice.randf_range(-0.35,0.35)*float(g[5])
	events.append({"kind":"shot","gun":man.gun,"by":man.id,"p":from})
	for i in g[6]:
		var off := (Vector3(dice.randf_range(-1,1),dice.randf_range(-1,1),dice.randf_range(-1,1)))*spread
		var dir := (way+off).normalized()
		if man.gun in [ROCKET,ENERGY]:
			rockets.append({"p":from,"v":dir*(38.0 if man.gun==ROCKET else 46.0),"by":man.id,"kind":man.gun,"age":0.0})
			continue
		var hit := _first(from,dir,g[7],man.id)
		events.append({"kind":"line","from":from,"to":hit.at,"by":man.id})
		if hit.man>=0:
			var far: float = from.distance_to(hit.at)
			var much: float = g[0]*(2.0 if hit.head else 1.0)*clampf(1.25-far/float(g[7]),0.45,1.0)*(1.6 if man.power>0.0 else 1.0)
			harm(men[hit.man],much,man.id,hit.head,hit.at)
		elif hit.car>=0: _hurt_car(cars[hit.car],g[0]*0.8,man.id)
		elif hit.has("cell"): _chip(hit.cell,g[9],hit.at,man)

func muzzle(man: Fighter) -> Vector3:
	return eyes(man)+right_of(man.yaw)*0.24-Vector3(0,0.26,0)+way_of(man.yaw,man.pitch)*0.55

# Help for thumbs: if a visible fighter is close to the cross hair, the shot goes there.
func _pull(from: Vector3, way: Vector3, much: float) -> Vector3:
	if much<=0.0: return way
	var best := much
	var found := way
	for man in men:
		if not man.alive or man==me or friends(man,me): continue
		var to: Vector3 = man.pos+Vector3(0,1.15,0)-from
		var off := way.angle_to(to)
		if off<best+0.3/maxf(1.0,to.length()) and world.clear_line(from,from+to):
			best = off
			found = to.normalized()
	return found

# First thing on a line: a fighter, a car or a block. Always has "at", "man", "car", "head".
func _first(from: Vector3, way: Vector3, reach: float, not_me: int) -> Dictionary:
	var hit := {"at":from+way*reach,"man":-1,"car":-1,"head":false}
	var block := world.ray(from,way,reach)
	var far := reach
	if not block.is_empty():
		far = block.far
		hit.at = from+way*far
		hit["cell"] = block.cell
		hit["normal"] = block.normal
	for man in men:
		if not man.alive or man.id==not_me or man.car>=0: continue
		var rough := (man.pos+Vector3(0,0.9,0)-from).dot(way)
		if rough<-1.0 or rough>far+1.0: continue
		var head := _ball(from,way,man.pos+Vector3(0,1.62,0),0.20)
		var body := _box_hit(from,way,man.pos+Vector3(-0.34,0,-0.34),man.pos+Vector3(0.34,1.46,0.34))
		var near := minf(head,body)
		if near<far:
			far = near
			hit.at = from+way*far
			hit.man = man.id
			hit.head = head<=body
			hit.car = -1
	for i in cars.size():
		var car := cars[i]
		if not car.alive or (not_me>=0 and car.driver==not_me): continue
		var local_from := (from-car.pos).rotated(Vector3.UP,-car.yaw)
		var near := _box_hit(local_from,way.rotated(Vector3.UP,-car.yaw),Vector3(-0.95,0.2,-2.1),Vector3(0.95,1.45,2.1))
		if near<far:
			far = near
			hit.at = from+way*far
			hit.man = -1
			hit.car = i
	return hit

static func _ball(from: Vector3, way: Vector3, middle: Vector3, r: float) -> float:
	var to := middle-from
	var along := to.dot(way)
	var off := to.length_squared()-along*along
	return along-sqrt(r*r-off) if along>0.0 and off<r*r else INF

static func _box_hit(from: Vector3, way: Vector3, low: Vector3, high: Vector3) -> float:
	var near := 0.0
	var far := INF
	for i in 3:
		if absf(way[i])<0.000001:
			if from[i]<low[i] or from[i]>high[i]: return INF
			continue
		var a := (low[i]-from[i])/way[i]
		var b := (high[i]-from[i])/way[i]
		near = maxf(near,minf(a,b))
		far = minf(far,maxf(a,b))
	return near if near<=far else INF

# Damage to a block. The player gets the material.
func _chip(cell: Vector3i, damage: float, at: Vector3, by: Fighter) -> bool:
	var what := world.kind(cell.x,cell.y,cell.z)
	if what==World.AIR: return false
	var broke := world.strike(cell,damage*(2.0 if by!=null and by.power>0.0 else 1.0))
	events.append({"kind":"chip","p":at,"what":what})
	if broke==0: return false
	gone.append(cell)
	events.append({"kind":"break","cell":cell,"what":broke})
	if by==me:
		broken += 1
		score += 5
		material = mini(999,material+int(World.YIELD[broke]))
	if broke==World.BARREL: rockets.append({"p":Vector3(cell)+Vector3.ONE*0.5,"v":Vector3.ZERO,"by":by.id if by!=null else -1,"kind":-1,"age":dice.randf_range(-0.12,0.0)})
	return true

func harm(man: Fighter, much: float, by: int, head: bool, at: Vector3, zone: bool = false) -> void:
	if not man.alive or break_left>0.0: return
	if by>=0 and friends(man,men[by]): return
	if mode==FREE and man==me: much = 0.0
	# A duel takes longer.
	if mode==DUEL and by>=0: much *= 0.42 if man!=me else [1.5,1.25,1.1][level]
	if not zone and by>=0:
		if man.guard: much *= 0.25
		# Computer fighters hit you less hard than each other.
		much *= HITS_YOU[level] if man==me else (0.22 if mode==LAST else 0.40) if by!=me.id else 1.0
		if man.power>0.0: much *= 0.6
	if man.car>=0 and not zone: much *= 0.5
	if man.armor>0.0 and not zone:
		var held := minf(man.armor,much*0.6)
		man.armor -= held
		much -= held
	man.hp -= much
	man.hurt_time = 0.0
	if by==0 and man!=me: struck = true
	if by>=0:
		man.last_hit = by
		if man.bot and by!=man.id and men[by].alive and dice.randf()<0.7: man.foe = by
	if by==0 or man==me:
		events.append({"kind":"hit","man":man.id,"by":by,"much":much,"head":head,"p":at,"zone":zone,"guard":man.guard and not zone})
	if man.hp>0.0: return
	man.alive = false
	man.hp = 0.0
	man.back = BACK_AFTER
	if man.car>=0:
		cars[man.car].driver = -1
		man.car = -1
	var killer := by if by>=0 else man.last_hit if zone else -1
	if killer>=0 and killer!=man.id:
		men[killer].kills += 1
		if killer==0: score += 150
	if mode==TEAM: points[1-man.team] += 1
	events.append({"kind":"down","man":man.id,"by":killer,"head":head,"p":man.pos})
	if man.bot and mode!=DUEL: chests.append({"p":man.pos,"open":false,"drop":true})

# ---------------------------------------------------------------- fists: two punches, a kick that throws, an uppercut from a jump
func _blow(man: Fighter) -> void:
	man.wait = 0.30 if man.power<=0.0 else 0.20
	man.combo = man.combo+1 if man.combo_left>0.0 else 1
	man.combo_left = 0.75
	var upper := not man.on_ground and not man.flying and man.vel.y>0.5
	man.move_kind = 3 if upper else 2 if man.combo%3==0 else (man.combo+1)%2
	man.strike = 1.0
	events.append({"kind":"swing","by":man.id})
	var way := way_of(man.yaw,man.pitch)
	var strong := man.move_kind>=2
	var target: Fighter = null
	var near := 2.9
	for other in men:
		if other==man or not other.alive or other.car>=0 or friends(other,man): continue
		var to := other.pos-man.pos
		var far := to.length()
		if far<near and (far<0.7 or to.normalized().dot(Vector3(way.x,way.y*0.5,way.z).normalized())>0.45):
			near = far
			target = other
	if target!=null:
		var much := (24.0+minf(18.0,man.combo*2.0))*(1.5 if strong else 1.0)*(1.8 if man.power>0.0 else 1.0)
		if man.bot: much *= 0.8
		if man==me: best_combo = maxi(best_combo,man.combo)
		man.energy = minf(100.0,man.energy+7.0)
		var guarded := target.guard
		harm(target,much,man.id,false,target.pos+Vector3(0,1.2,0))
		if target.alive and not guarded:
			target.stun = 0.45 if strong else 0.28
			target.combo = 0
			target.flying = false
			if strong:
				# The last blow throws the enemy, through walls if need be.
				var flat := Vector3(way.x,0,way.z).normalized()
				target.vel = flat*(4.0 if upper else 17.0)+Vector3(0,10.0 if upper else 4.5,0)
				target.on_ground = false
				target.flung = 0.9
				target.flung_by = man.id
		events.append({"kind":"blow","p":target.pos+Vector3(0,1.2,0),"strong":strong,"guard":guarded})
		return
	var hit := world.ray(eyes(man)-Vector3(0,0.2,0),way,2.6)
	if not hit.is_empty(): _chip(hit.cell,60.0*(1.8 if strong else 1.0),Vector3(hit.cell)+Vector3.ONE*0.5+Vector3(hit.normal)*0.5,man)

func _push_away(man: Fighter, reach: float, much: float) -> void:
	for other in men:
		if other==man or not other.alive: continue
		var to := other.pos-man.pos
		if to.length()>reach or friends(other,man): continue
		harm(other,much,man.id,false,other.pos+Vector3(0,1,0))
		other.vel = Vector3(to.x,0,to.z).normalized()*12.0+Vector3(0,5,0)
		other.stun = 0.5

# The great beam: burns through everything in its way for a moment.
func start_beam(man: Fighter) -> bool:
	if man.energy<BEAM_COST or man.beam>0.0 or man.stun>0.0 or man.car>=0: return false
	man.energy -= BEAM_COST
	man.beam = BEAM_TIME
	events.append({"kind":"beam","by":man.id})
	return true

func beam_start(man: Fighter) -> Vector3:
	return eyes(man)+right_of(man.yaw)*0.30-Vector3(0,0.25,0)+way_of(man.yaw,man.pitch)*0.8

func _burn(man: Fighter, delta: float) -> void:
	man.beam = maxf(0.0,man.beam-delta)
	var from := beam_start(man)
	var way := way_of(man.yaw,man.pitch)
	if man==me and not ego:
		# It burns where the cross hair points.
		var seen := camera()
		var aim_hit := _first(seen+way*maxf(0.0,(eyes(man)-seen).dot(way)),way,60.0,man.id)
		var to: Vector3 = ((aim_hit.at as Vector3)-from).normalized()
		if to.dot(way)>0.5: way = to
	var reach := minf(60.0,(BEAM_TIME-man.beam)*75.0)
	var strong := 1.7 if man.power>0.0 else 1.0
	var length := reach
	var side := way.cross(Vector3.UP).normalized() if absf(way.y)<0.95 else Vector3.RIGHT
	var up := side.cross(way)
	for off in [Vector3.ZERO,side*0.8,side*-0.8,up*0.8,up*-0.8]:
		var hit := world.ray(from+off,way,reach)
		if hit.is_empty(): continue
		# Only the middle decides how far the beam gets.
		if off==Vector3.ZERO: length = hit.far
		_chip(hit.cell,1500.0*delta*strong,from+off+way*float(hit.far),man)
	man.beam_end = from+way*length
	for other in men:
		if other==man or not other.alive: continue
		var to := other.pos+Vector3(0,1,0)-from
		var along := to.dot(way)
		if along>0.0 and along<length+0.5 and (to-way*along).length()<1.35: harm(other,85.0*delta*strong,man.id,false,other.pos+Vector3(0,1.1,0))
	for car in cars:
		var to := car.pos+Vector3(0,0.8,0)-from
		var along := to.dot(way)
		if car.alive and car.driver!=man.id and along>0.0 and along<length+1.5 and (to-way*along).length()<2.0: _hurt_car(car,260.0*delta,man.id)

# ---------------------------------------------------------------- explosions
func boom(at: Vector3, r: float, much: float, by: int, kind: int) -> void:
	events.append({"kind":"boom","p":at,"r":r,"what":kind})
	var who: Fighter = men[by] if by>=0 else null
	for y in range(floori(at.y-r),ceili(at.y+r)+1):
		for z in range(floori(at.z-r),ceili(at.z+r)+1):
			for x in range(floori(at.x-r),ceili(at.x+r)+1):
				if y<1: continue
				var far := (Vector3(x,y,z)+Vector3.ONE*0.5-at).length()
				if far>r or world.kind(x,y,z)==World.AIR: continue
				_chip(Vector3i(x,y,z),320.0*(1.15-far/r)*(0.35 if y<World.GROUND else 1.0),Vector3(x,y,z)+Vector3.ONE*0.5,who)
	for man in men:
		if not man.alive: continue
		var to := man.pos+Vector3(0,0.9,0)-at
		var far := to.length()
		if far>r+1.6: continue
		harm(man,much*(1.0-far/(r+1.6)*0.8)*(0.6 if man.id==by else 1.0),by,false,man.pos+Vector3(0,1,0))
		man.vel += to.normalized()*9.0+Vector3(0,3.5,0)
		man.on_ground = false
	for car in cars:
		if car.alive and car.pos.distance_to(at)<r+2.0: _hurt_car(car,much*1.6,by)

func _fly_rockets(delta: float) -> void:
	for i in range(rockets.size()-1,-1,-1):
		var shot: Dictionary = rockets[i]
		shot.age += delta
		var done: bool = shot.age>4.0
		if shot.kind==-1:
			# A barrel that is about to go up.
			if shot.age>=0.10:
				rockets.remove_at(i)
				boom(shot.p,3.4,85.0,shot.by,-1)
			continue
		var way: Vector3 = shot.v*delta
		var hit := _first(shot.p,way.normalized(),way.length(),shot.by)
		if hit.man>=0 or hit.car>=0 or hit.has("cell"):
			shot.p = hit.at-way.normalized()*0.1
			done = true
		else: shot.p += way
		if done:
			rockets.remove_at(i)
			if shot.kind==ROCKET: boom(shot.p,3.6,95.0,shot.by,ROCKET)
			else: boom(shot.p,1.7 if shot.by<0 or men[shot.by].power<=0.0 else 2.6,30.0,shot.by,ENERGY)

# Everything that lost its hold comes down.
func _fall_down() -> void:
	if gone.is_empty(): return
	var fallen := world.collapse(gone)
	if fallen.is_empty(): return
	events.append({"kind":"fall","cells":fallen})
	broken += fallen.size()
	score += fallen.size()
	var columns := {}
	for part in fallen:
		var key := Vector2i(part[0].x,part[0].z)
		columns[key] = maxi(int(columns.get(key,0)),part[0].y)
		if part[1]==World.BARREL and rockets.size()<40: rockets.append({"p":Vector3(part[0])+Vector3.ONE*0.5,"v":Vector3.ZERO,"by":-1,"kind":-1,"age":dice.randf_range(-0.6,-0.2)})
	for man in men:
		var top: int = columns.get(Vector2i(floori(man.pos.x),floori(man.pos.z)),-1)
		if man.alive and top>man.pos.y+1.0: harm(man,minf(70.0,18.0+fallen.size()*0.25),me.id if man.bot else -1,false,man.pos+Vector3(0,1.6,0))

# ---------------------------------------------------------------- bodies
func _body(man: Fighter, delta: float) -> void:
	man.wait = maxf(0.0,man.wait-delta)
	man.combo_left = maxf(0.0,man.combo_left-delta)
	man.strike = maxf(0.0,man.strike-delta*3.6)
	man.stun = maxf(0.0,man.stun-delta)
	man.flung = maxf(0.0,man.flung-delta)
	man.hurt_time += delta
	man.shot_age += delta
	man.bloom = maxf(0.0,man.bloom-delta*1.7)
	man.climb = lerpf(man.climb,0.0,1.0-exp(-delta*14.0))
	if man.power>0.0:
		man.power -= delta
		man.energy = maxf(0.0,man.energy-delta*100.0/POWER_TIME) if man.power>0.0 else 0.0
	if man.reload>0.0:
		man.reload -= delta
		if man.reload<=0.0:
			var need: int = GUNS[man.gun][2]-man.loaded[man.gun]
			var take: int = need if man.bot else mini(need,man.spare[man.gun])
			man.loaded[man.gun] += take
			if not man.bot: man.spare[man.gun] -= take
	if man.car>=0:
		man.pos = cars[man.car].pos
		man.vel = Vector3.ZERO
		man.speed_now = 0.0
		return
	if man.charging and man.power<=0.0: man.energy = minf(100.0,man.energy+delta*(34.0 if man.on_ground else 22.0))
	elif man.power<=0.0 and not man.flying: man.energy = minf(100.0,man.energy+delta*3.0)
	if man.beam>0.0: _burn(man,delta)
	var wish := _wish(man) if not man.bot else man.goal
	var fast := RUN if (man==me and want.run and want.move.y>0.3 and not want.aim) else WALK
	if man.bot: fast = WALK*0.95
	if man==me and want.aim: fast = WALK*0.62
	if man.charging or man.beam>0.0: fast *= 0.25
	if man.power>0.0: fast *= 1.35
	if man.flying:
		man.energy -= delta*(5.0 if man.power<=0.0 else 0.0)
		if man.energy<=0.0: man.flying = false
		var lift := float(want.up)-float(want.down)
		# In the air you fly where you look.
		var goal := wish*FLY*(1.5 if want.run else 1.0)
		goal.y = lift*8.0+way_of(want.yaw,want.pitch).y*FLY*maxf(0.0,want.move.y)
		man.vel = man.vel.lerp(goal,1.0-exp(-delta*6.0))
	else:
		var grip := (16.0 if man.on_ground else 4.0) if man.stun<=0.0 and man.flung<=0.0 else (5.0 if man.on_ground else 0.4)
		var flat := Vector3(man.vel.x,0,man.vel.z).lerp(wish*fast,1.0-exp(-delta*grip))
		man.vel.x = flat.x
		man.vel.z = flat.z
		man.vel.y = maxf(-45.0,man.vel.y-PULL*delta)
	var falls := man.vel.y
	_slide(man,delta)
	man.speed_now = Vector2(man.vel.x,man.vel.z).length()
	if man.on_ground:
		if man.flying and want.down: man.flying = false
		if falls<-15.0 and not man.flying:
			harm(man,(absf(falls)-15.0)*5.0,-1,false,man.pos)
			if man==me: events.append({"kind":"land"})

func _slide(man: Fighter, delta: float) -> void:
	var step := man.vel*delta
	man.on_ground = false
	for axis in [0,2]:
		if absf(step[axis])<0.00001: continue
		var next := man.pos
		next[axis] += step[axis]
		if world.room_for(next,HALF,TALL):
			man.pos = next
			continue
		# One block is a step: walk up.
		if man.flung<=0.0 and man.vel.y<1.0 and not man.flying:
			var up := Vector3(next.x,floorf(man.pos.y+0.02)+1.0,next.z)
			if up.y-man.pos.y<=1.05 and world.room_for(up,HALF,TALL) and world.room_for(Vector3(man.pos.x,up.y,man.pos.z),HALF,TALL) and _stands(man):
				man.climb += up.y-man.pos.y
				man.pos = up
				man.vel.y = 0.0
				continue
		if man.flung>0.0 and absf(man.vel[axis])>7.0:
			_crash(man,next)
			if man.alive and world.room_for(next,HALF,TALL):
				man.pos = next
				man.vel[axis] *= 0.72
				continue
		man.vel[axis] = 0.0
	var fall := man.pos+Vector3(0,step.y,0)
	if world.room_for(fall,HALF,TALL): man.pos = fall
	else:
		if step.y<0.0:
			man.on_ground = true
			man.pos.y = ceilf(fall.y-0.0001) if world.room_for(Vector3(fall.x,ceilf(fall.y-0.0001),fall.z),HALF,TALL) else man.pos.y
		man.vel.y = 0.0

func _stands(man: Fighter) -> bool:
	return not world.room_for(man.pos-Vector3(0,0.08,0),HALF,TALL)

# Somebody is thrown against a wall.
func _crash(man: Fighter, into: Vector3) -> void:
	var by: Fighter = men[man.flung_by] if man.flung_by>=0 else null
	for y in range(floori(into.y+0.01),floori(into.y+TALL)+1):
		for z in range(floori(into.z-HALF),floori(into.z+HALF)+1):
			for x in range(floori(into.x-HALF),floori(into.x+HALF)+1):
				if world.kind(x,y,z)!=World.AIR and y>=World.GROUND: _chip(Vector3i(x,y,z),170.0,Vector3(x,y,z)+Vector3.ONE*0.5,by)
	harm(man,9.0,man.flung_by,false,man.pos+Vector3(0,1,0))
	events.append({"kind":"crash","p":man.pos+Vector3(0,1,0)})

# ---------------------------------------------------------------- building
# The blocks of a piece in front of the player.
func plan(piece: int) -> Array[Vector3i]:
	var list: Array[Vector3i] = []
	var way := way_of(want.yaw,want.pitch)
	var flat := Vector3(way.x,0,way.z).normalized()
	var ahead := Vector3i(int(signf(flat.x)),0,0) if absf(flat.x)>absf(flat.z) else Vector3i(0,0,int(signf(flat.z)))
	var side := Vector3i(ahead.z,0,ahead.x)
	var feet := Vector3i((me.pos+Vector3(0,0.05,0)).floor())
	if piece==BLOCK:
		var hit := world.ray(eyes(me),way,5.0)
		if not hit.is_empty() and hit.normal!=Vector3i.ZERO: list.append(hit.cell+hit.normal)
		return list
	# Looking up builds higher.
	var lift := clampi(roundi(want.pitch*3.0),0,3) if piece!=FLOOR else 0
	var base := feet+ahead*2+Vector3i(0,lift,0)
	match piece:
		WALL:
			for y in 3:
				for s in [-1,0,1]: list.append(base+side*s+Vector3i(0,y,0))
		RAMP:
			# Steps with something under them, so they stand by themselves.
			for i in 3:
				for s in [-1,0,1]:
					for y in i+1: list.append(feet+ahead*(1+i)+side*s+Vector3i(0,y,0))
		FLOOR:
			for i in 3:
				for s in [-1,0,1]: list.append(feet+ahead*(1+i)+side*s+Vector3i(0,-1,0))
	return list.filter(func(c): return world.kind(c.x,c.y,c.z)==World.AIR and c.x>=0 and c.z>=0 and c.x<World.W and c.z<World.D and c.y<World.H)

func price(list: Array[Vector3i]) -> int:
	return mini(9,list.size())

func can_build(piece: int) -> bool:
	var list := plan(piece)
	if list.is_empty() or material<price(list): return false
	for c in list:
		for go in [Vector3i.DOWN,Vector3i.LEFT,Vector3i.RIGHT,Vector3i.FORWARD,Vector3i.BACK]:
			var n: Vector3i = c+go
			if n.y<World.GROUND or (world.kind(n.x,n.y,n.z)!=World.AIR and not n in list): return true
	return false

func _build(piece: int) -> bool:
	if not can_build(piece): return false
	var set_any := false
	var list := plan(piece)
	for c in list:
		var blocked := false
		for man in men:
			if man.alive and absf(man.pos.x-c.x-0.5)<0.5+HALF and absf(man.pos.z-c.z-0.5)<0.5+HALF and man.pos.y<c.y+1 and man.pos.y+TALL>c.y: blocked = true
		if blocked: continue
		world.change(c.x,c.y,c.z,World.BUILT)
		set_any = true
	if set_any: material -= price(list)
	if set_any: events.append({"kind":"build","p":me.pos})
	return set_any

# ---------------------------------------------------------------- cars
func near_car() -> int:
	var best := -1
	var near := 3.4
	for i in cars.size():
		if cars[i].alive and cars[i].driver<0 and cars[i].pos.distance_to(me.pos)<near:
			near = cars[i].pos.distance_to(me.pos)
			best = i
	return best

func _enter_or_leave() -> void:
	if me.car>=0:
		var car := cars[me.car]
		for off in [Vector3(-1.6,0,0),Vector3(1.6,0,0),Vector3(0,0,2.9),Vector3(0,0,-2.9),Vector3(0,1.7,0)]:
			var spot: Vector3 = car.pos+(off as Vector3).rotated(Vector3.UP,car.yaw)+Vector3(0,0.05,0)
			if world.room_for(spot,HALF,TALL):
				me.pos = spot
				car.driver = -1
				me.car = -1
				events.append({"kind":"door"})
				return
		return
	var i := near_car()
	if i>=0:
		me.car = i
		me.flying = false
		me.beam = 0.0
		cars[i].driver = me.id
		cars[i].auto = false
		want.yaw = cars[i].yaw
		want.pitch = -0.12
		events.append({"kind":"door"})

func _hurt_car(car: Car, much: float, by: int) -> void:
	if not car.alive: return
	car.hp -= much
	if car.auto and much>1.0: car.fear = 7.0
	if car.hp>0.0: return
	car.alive = false
	car.auto = false
	if car.driver>=0:
		var man := men[car.driver]
		man.car = -1
		car.driver = -1
		man.pos = car.pos+Vector3(0,0.05,0)
		man.vel.y = 8.0
		harm(man,45.0,by,false,man.pos)
	boom(car.pos+Vector3(0,0.8,0),3.2,70.0,by,-1)

func _drive(delta: float) -> void:
	for car in cars:
		if not car.alive: continue
		var gas := 0.0
		var steer := 0.0
		if car.driver==0:
			gas = want.move.y
			steer = want.move.x
		elif car.auto:
			var told := _steer_traffic(car,delta)
			gas = told.x
			steer = told.y
		if car.shove.length()>0.2:
			var push := car.shove*delta
			var edge := car.pos+car.shove.normalized()*1.9+Vector3(0,0.6,0)
			if world.solid(floori(edge.x),floori(edge.y),floori(edge.z)): car.shove = Vector3.ZERO
			else: car.pos += push
			car.shove = car.shove.move_toward(Vector3.ZERO,delta*14.0)
		car.steer = lerpf(car.steer,steer,1.0-exp(-delta*8.0))
		if absf(gas)>0.05:
			var push := 15.0 if gas>0.0 else 20.0 if car.speed>0.0 else 9.0
			car.speed = clampf(car.speed+gas*push*delta,-8.0,29.0 if want.run else 23.0)
		else: car.speed = move_toward(car.speed,0.0,7.0*delta)
		if car.driver==0 and want.up: car.speed = move_toward(car.speed,0.0,34.0*delta)
		var turn := car.steer*clampf(absf(car.speed)/7.0,0.0,1.0)*signf(car.speed)*(1.9-0.03*absf(car.speed))*delta
		car.yaw -= turn
		if car.driver==0: want.yaw -= turn
		if absf(car.speed)<0.02 and car.fall==0.0 and car.pos.y-world.floor_below(car.pos+Vector3(0,0.1,0))<0.02: continue
		var ahead := Vector3(-sin(car.yaw),0,-cos(car.yaw))
		var move := ahead*car.speed*delta
		var nose := car.pos+ahead*2.0*signf(car.speed)
		var side := right_of(car.yaw)
		var stopped := false
		for off in [-0.8,0.0,0.8]:
			for y in [1,2]:
				var p := nose+move+side*float(off)
				var cell := Vector3i(floori(p.x),floori(car.pos.y+0.02)+y,floori(p.z))
				var low := Vector3i(cell.x,cell.y-1,cell.z)
				# One block with nothing on it is a ramp or a kerb.
				var target := cell if world.solid(cell.x,cell.y,cell.z) else low if y==1 and world.solid(low.x,low.y,low.z) and world.kind(low.x,low.y,low.z)==World.LEAVES else Vector3i(-9,-9,-9)
				if target.x==-9 or not world.solid(target.x,target.y,target.z): continue
				if absf(car.speed)>6.0 and target.x>0 and target.z>0 and target.x<World.W-1 and target.z<World.D-1:
					_chip(target,absf(car.speed)*13.0,Vector3(target)+Vector3.ONE*0.5,men[car.driver] if car.driver>=0 else null)
					if world.kind(target.x,target.y,target.z)==World.AIR:
						car.speed *= 0.86
						_hurt_car(car,absf(car.speed)*0.35,-1)
						continue
				stopped = true
		if absf(car.speed)>1.5 and _hit_car(car,nose+move,ahead): move = Vector3.ZERO
		if stopped:
			if absf(car.speed)>5.0:
				_hurt_car(car,absf(car.speed)*1.5,-1)
				events.append({"kind":"crash","p":nose+Vector3(0,0.8,0)})
			car.speed *= -0.22
			move = Vector3.ZERO
		if not car.alive: continue
		car.pos += move
		car.pos.x = clampf(car.pos.x,1.5,World.W-1.5)
		car.pos.z = clampf(car.pos.z,1.5,World.D-1.5)
		# Height: the highest ground under the wheels, at most one step up; otherwise it flies.
		var ground := 0.0
		for wheel in [ahead*1.4,ahead*-1.4]: ground = maxf(ground,world.floor_below(car.pos+wheel+Vector3(0,1.05,0)))
		if ground>=car.pos.y-0.02:
			var rise := ground-car.pos.y
			car.pos.y = minf(ground,car.pos.y+maxf(delta*11.0,0.02))
			car.fall = minf(8.0,rise*absf(car.speed)*0.45) if rise>0.3 else 0.0
		else:
			car.fall -= PULL*delta
			car.pos.y = maxf(ground,car.pos.y+car.fall*delta)
			if car.pos.y<=ground:
				if car.fall<-13.0: _hurt_car(car,absf(car.fall)*4.0,-1)
				car.fall = 0.0
		var lean := (world.floor_below(car.pos+ahead*1.5+Vector3(0,1.05,0))-world.floor_below(car.pos-ahead*1.5+Vector3(0,1.05,0)))/3.0
		car.tilt = lerpf(car.tilt,clampf(lean,-0.6,0.6) if car.fall==0.0 else clampf(car.fall*0.04,-0.4,0.4),1.0-exp(-delta*9.0))
		if absf(car.speed)>5.0:
			for man in men:
				if not man.alive or man.id==car.driver or man.car>=0 or man.flung>0.4: continue
				var local := (man.pos-car.pos).rotated(Vector3.UP,-car.yaw)
				if absf(local.x)<1.25 and absf(local.z)<2.5 and absf(local.y)<1.6:
					harm(man,absf(car.speed)*4.2,car.driver,false,man.pos+Vector3(0,1,0))
					man.vel = ahead*car.speed*0.9+Vector3(0,6.0,0)
					man.flung = 0.8
					man.flung_by = car.driver
					man.stun = 0.8
					events.append({"kind":"crash","p":man.pos+Vector3(0,1,0)})

# ---------------------------------------------------------------- things to find
# Two cars never share a place: the one that is hit is pushed away, both are damaged.
func _hit_car(car: Car, nose: Vector3, ahead: Vector3) -> bool:
	for other in cars:
		if other==car or absf(other.pos.y-car.pos.y)>1.4: continue
		var local := (nose-other.pos).rotated(Vector3.UP,-other.yaw)
		if absf(local.x)>1.6 or absf(local.z)>2.6: continue
		# Driving away from it is always possible.
		if (other.pos-car.pos).dot(ahead*car.speed)<=0.0: continue
		var hard := absf(car.speed)
		other.shove = ahead*car.speed*0.75
		if hard>5.0:
			_hurt_car(other,hard*3.0,car.driver)
			_hurt_car(car,hard*1.2,-1)
			events.append({"kind":"crash","p":nose+Vector3(0,0.8,0)})
		car.speed *= -0.15
		return true
	return false

func _crossing(node: Vector2i) -> Vector3:
	return Vector3(World.EDGE+node.x*(World.STREET+World.LOT)+4.0,World.GROUND,World.EDGE+node.y*(World.STREET+World.LOT)+4.0)

# Parked cars stand on one side of the road; the lane next to them runs close to the middle.
func _lane(way: int) -> Vector3:
	var h: Vector3 = HEADINGS[way]
	return Vector3(-h.z,0,h.x)*(2.2 if way<2 else 0.3)

func _free_way(from: Vector2i, way: int) -> bool:
	var h: Vector3 = HEADINGS[way]
	var to := from+Vector2i(int(h.x),int(h.z))
	if to.x<0 or to.y<0 or to.x>World.LOTS or to.y>World.LOTS: return false
	var at := _crossing(from)+_lane(way)
	var side := Vector3(-h.z,0,h.x)
	for step in range(5,27):
		for off in [-0.8,0.8]:
			var p := at+h*step+side*float(off)
			if world.solid(floori(p.x),World.GROUND,floori(p.z)) or not world.solid(floori(p.x),World.GROUND-1,floori(p.z)): return false
	return true

func _start_traffic() -> void:
	var tries := 0
	var made := 0
	while made<TRAFFIC and tries<80:
		tries += 1
		var from := Vector2i(dice.randi_range(0,World.LOTS),dice.randi_range(0,World.LOTS))
		var way := dice.randi_range(0,3)
		if not _free_way(from,way): continue
		var h: Vector3 = HEADINGS[way]
		var at := _crossing(from)+_lane(way)+h*15.0
		if cars.any(func(c: Car) -> bool: return c.pos.distance_to(at)<(12.0 if c.auto else 3.0) and (c.auto or absf((c.pos-at).dot(_lane(way).normalized()))<1.7)): continue
		var car := Car.new()
		car.pos = at
		car.yaw = -way*PI*0.5
		car.way = way
		car.node = from+Vector2i(int(h.x),int(h.z))
		car.tone = cars.size()%6
		car.auto = true
		car.speed = 6.0
		cars.append(car)
		made += 1

# Gas and steering of a car in the traffic.
func _steer_traffic(car: Car, delta: float) -> Vector2:
	car.fear = maxf(0.0,car.fear-delta)
	var h: Vector3 = HEADINGS[car.way]
	var middle := _crossing(car.node)
	var along := (middle-car.pos).dot(h)
	if not car.turning and along<5.6:
		# The next street: any free one, back only if there is no other.
		var list: Array[int] = []
		for i in 4:
			if i!=(car.way+2)%4 and _free_way(car.node,i): list.append(i)
		if list.is_empty():
			car.held += delta
			if car.held>6.0: car.auto = false
			return Vector2(-1.0 if car.speed>0.3 else 0.0,0)
		car.way = list[dice.randi_range(0,list.size()-1)]
		car.turning = true
		h = HEADINGS[car.way]
	var goal: Vector3
	if car.turning:
		goal = middle+_lane(car.way)+h*5.5
		if (car.pos-middle).dot(h)>3.6:
			car.turning = false
			car.node += Vector2i(int(h.x),int(h.z))
	else:
		var from := middle+_lane(car.way)
		goal = from+h*((car.pos-from).dot(h)+6.0)
	var to := (goal-car.pos).rotated(Vector3.UP,-car.yaw)
	var bend := atan2(to.x,-to.z)
	var steer := clampf(bend*1.9,-1.0,1.0)
	var pace := 5.0 if car.turning or absf(bend)>0.35 or along<10.0 else 9.0
	if car.fear>0.0: pace = 6.0 if pace<6.0 else 14.0
	# People, cars and rubble in the way.
	var ahead := Vector3(-sin(car.yaw),0,-cos(car.yaw))
	var room := 3.0+absf(car.speed)*0.75
	car.look -= delta
	var stop := car.blocked
	if car.look<=0.0:
		car.look = 0.12
		stop = _way_blocked(car,ahead,room)
		car.blocked = stop
	car.held = 0.0 if absf(car.speed)>1.0 else car.held+delta
	# Something that stays there: the car is given up, everybody may take it.
	if car.held>14.0: car.auto = false
	if stop: return Vector2(-1.0 if car.speed>0.3 else 0.0,steer)
	return Vector2(1.0 if car.speed<pace-0.4 else -0.3 if car.speed>pace+0.8 else 0.06,steer)

func _way_blocked(car: Car, ahead: Vector3, room: float) -> bool:
	if car.fear<=0.0:
		for man in men:
			if man.alive and man.car<0 and _in_front(car,man.pos,room+1.0,1.5):
				if man==me and car.held>1.2: events.append({"kind":"horn","p":car.pos})
				return true
	for other in cars:
		if other!=car and _in_front(car,other.pos,room+2.6,1.9) and not (other.auto and other.speed>1.0 and Vector3(-sin(other.yaw),0,-cos(other.yaw)).dot(ahead)<-0.7): return true
	for far in [3.0,4.0,5.0]:
		var p: Vector3 = car.pos+ahead*float(far)
		if world.solid(floori(p.x),floori(car.pos.y+0.1),floori(p.z)): return true
	return false

func _in_front(car: Car, p: Vector3, far: float, wide: float) -> bool:
	if absf(p.y-car.pos.y)>2.5: return false
	var local := (p-car.pos).rotated(Vector3.UP,-car.yaw)
	return local.z<-1.0 and local.z>-far and absf(local.x)<wide

func _open_chests() -> void:
	if not me.alive: return
	for chest in chests:
		if chest.open or me.pos.distance_to(chest.p)>1.5: continue
		chest.open = true
		var got: Array = []
		var small: bool = chest.get("drop",false)
		var guns := [SHOTGUN,ROCKET,PISTOL].filter(func(g): return not me.has[g])
		if not small and not guns.is_empty():
			var g: int = guns[dice.randi_range(0,guns.size()-1)]
			me.has[g] = true
			me.spare[g] = mini(SPARE[g],me.spare[g]+GUNS[g][2]*2)
			got.append(["gun",g])
		for g in [PISTOL,RIFLE,SHOTGUN,ROCKET]:
			if me.has[g]: me.spare[g] = mini(SPARE[g],me.spare[g]+GUNS[g][2]*(1 if small else 2))
		got.append(["ammo",0])
		if me.hp<95.0:
			me.hp = minf(me.full,me.hp+(20.0 if small else 45.0))
			got.append(["heal",0])
		if not small:
			me.armor = minf(100.0,me.armor+50.0)
			got.append(["armor",0])
			material = mini(999,material+20)
		me.energy = minf(100.0,me.energy+25.0)
		if not small: score += 50
		events.append({"kind":"found","got":got,"p":chest.p})

# ---------------------------------------------------------------- computer fighters. "goal" is the way they want to walk.
func _think(man: Fighter, delta: float) -> void:
	man.look_wait -= delta
	man.dodge -= delta
	man.burst -= delta
	if man.look_wait<=0.0:
		man.look_wait = dice.randf_range(0.25,0.45)
		_look_around(man)
	man.guard = false
	var wish := Vector3.ZERO
	if mode==DUEL: _duel_mind(man,delta)
	var foe: Fighter = men[man.foe] if man.foe>=0 else null
	if foe!=null and foe.alive:
		var to := foe.pos-man.pos
		var far := to.length()
		var aim := foe.pos+Vector3(0,1.1,0)-eyes(man)
		# While the beam burns it turns slowly: you can step out of the way.
		var slow := 1.0-exp(-delta*(1.1 if man.beam>0.0 else lerpf(3.0,8.0,man.skill)))
		man.yaw = lerp_angle(man.yaw,atan2(-aim.x,-aim.z),slow)
		man.pitch = lerpf(man.pitch,atan2(aim.y,Vector2(aim.x,aim.z).length()),slow)
		var flat := Vector3(to.x,0,to.z).normalized()
		var side := Vector3(-flat.z,0,flat.x)*man.turn_side
		if man.gun==FISTS:
			wish = flat if far>1.7 else side*0.3
			if far<2.2 and man.wait<=0.0 and man.stun<=0.0:
				if man.burst<-0.35:
					_blow(man)
					if man.combo%3==0: man.burst = lerpf(1.4,0.5,man.skill)
				elif foe.strike>0.7 and man.skill>0.5: man.guard = true
			if far>12.0 and man.on_ground and dice.randf()<delta*0.4: man.vel.y = JUMP
		else:
			var best := 9.0 if man.gun==SHOTGUN else 17.0
			wish = side*0.8+flat*clampf((far-best)*0.25,-0.8,0.9)
			var sees: bool = man.dodge<=0.0 or far<40.0
			if sees and man.burst<=0.0 and man.stun<=0.0 and way_of(man.yaw,man.pitch).dot(aim.normalized())>0.985:
				if man.loaded[man.gun]<=0 and man.gun!=ENERGY: _reload(man)
				_use_gun(man,true)
				if man.gun==ENERGY: man.energy = maxf(man.energy,20.0)
				if dice.randf()<0.16: man.burst = dice.randf_range(0.4,1.1)*lerpf(1.6,0.7,man.skill)
		if dice.randf()<delta*0.5: man.turn_side *= -1.0
		if man.on_ground and man.stun<=0.0 and dice.randf()<delta*0.22*man.skill: man.vel.y = JUMP
	else:
		var to := man.beam_end-man.pos       # the place it walks to; computer fighters have no beam
		to.y = 0.0
		if man.beam_end==Vector3.ZERO or to.length()<3.0 or not in_zone(man.beam_end):
			man.beam_end = _somewhere(man)
			to = man.beam_end-man.pos
			to.y = 0.0
		wish = to.normalized()
		man.yaw = lerp_angle(man.yaw,atan2(-wish.x,-wish.z),1.0-exp(-delta*5.0))
		man.pitch = lerpf(man.pitch,0.0,delta*4.0)
	if not in_zone(man.pos+(man.pos-zone_at).normalized()*3.0):
		var home := zone_at-man.pos
		wish = (wish*0.3+Vector3(home.x,0,home.z).normalized()).normalized()
	man.goal = _around(man,wish,delta)

# The opponent of a duel changes between fists and energy, guards and uses the great beam.
func _duel_mind(man: Fighter, delta: float) -> void:
	man.foe = me.id if me.alive else -1
	if not me.alive: return
	man.energy = minf(100.0,man.energy+delta*lerpf(3.0,9.0,man.skill))
	var far := me.pos.distance_to(man.pos)
	# After a blow it covers itself for a moment, so nobody is beaten without an answer.
	if man.hurt_time<0.55 and man.last_hit==me.id and man.on_ground and far<4.0:
		if man.dodge<=0.0:
			man.dodge = lerpf(1.6,0.8,man.skill)
			man.burst = 0.35 if dice.randf()<0.35+man.skill*0.5 else -1.0
		man.guard = man.burst>0.0
	if man.beam<=0.0: man.gun = ENERGY if far>8.5 or me.pos.y-man.pos.y>2.5 else FISTS
	if far>5.0 and man.energy>=BEAM_COST and man.on_ground and dice.randf()<delta*lerpf(0.4,1.4,man.skill) and world.clear_line(eyes(man),me.pos+Vector3(0,1.2,0)):
		man.wait = BEAM_TIME
		start_beam(man)

func _somewhere(man: Fighter) -> Vector3:
	if mode==TEAM:
		# Towards the others, not to a random corner.
		var list := men.filter(func(other: Fighter) -> bool: return other.alive and other.team!=man.team)
		if not list.is_empty(): return list[dice.randi_range(0,list.size()-1)].pos
	var best := zone_at
	for i in 6:
		var c: Vector3 = world.crossings[dice.randi_range(0,world.crossings.size()-1)]
		if in_zone(c) and (c-man.pos).length()>8.0: return c+Vector3(dice.randf_range(-3,3),0,dice.randf_range(-3,3))
	return best+Vector3(dice.randf_range(-1,1),0,dice.randf_range(-1,1))*minf(zone_r*0.5,20.0)

# Walks round corners; whoever is stuck for long breaks through.
func _around(man: Fighter, wish: Vector3, delta: float) -> Vector3:
	if wish.length()<0.1: return wish
	var goal := wish
	if not _open_way(man,wish.normalized()):
		for turn in [0.6,1.2,1.9]:
			var a := wish.rotated(Vector3.UP,turn*man.turn_side)
			if _open_way(man,a.normalized()):
				goal = a
				break
	man.stuck = man.stuck+delta if man.speed_now<0.8 and man.stun<=0.0 and wish.length()>0.4 else maxf(0.0,man.stuck-delta*2.0)
	if man.stuck>1.2:
		man.stuck = 0.0
		man.turn_side *= -1.0
		var ahead := world.ray(man.pos+Vector3(0,1.1,0),wish.normalized(),1.8)
		if not ahead.is_empty():
			for y in [0,1]:
				var c: Vector3i = ahead.cell
				c.y = floori(man.pos.y+0.05)+y
				if world.kind(c.x,c.y,c.z)!=World.AIR: _chip(c,250.0,Vector3(c)+Vector3.ONE*0.5,man)
			man.strike = 1.0
	return goal

func _open_way(man: Fighter, way: Vector3) -> bool:
	var p := man.pos+way*0.9
	return world.room_for(p+Vector3(0,0.02,0),HALF,TALL) or world.room_for(Vector3(p.x,floorf(man.pos.y+0.02)+1.0,p.z),HALF,TALL)

var struck := false
func _peace() -> bool:
	return elapsed<PEACE and not struck

func _look_around(man: Fighter) -> void:
	var best := -1
	var near := lerpf(26.0,48.0,man.skill)
	if man.foe>=0 and not men[man.foe].alive: man.foe = -1
	for other in men:
		if other==man or not other.alive or friends(other,man) or (other==me and mode==LAST and _peace()): continue
		var to := other.pos-man.pos
		var far := to.length()
		if other.id==man.foe: far *= 0.6
		if other.shot_age<1.0: far *= 0.8
		if far>near: continue
		var ahead := way_of(man.yaw,0.0).dot(to.normalized())
		if ahead<0.1 and far>9.0 and other.id!=man.last_hit and other.id!=man.foe: continue
		if not world.clear_line(eyes(man),other.pos+Vector3(0,1.3,0)): continue
		near = far
		best = other.id
	if best>=0: man.foe = best
	elif man.foe>=0 and dice.randf()<0.25: man.foe = -1

# ---------------------------------------------------------------- the end
func reward() -> Dictionary:
	if mode!=LAST:
		var pay := mini(6000,me.kills*110+broken/2+(1500 if won else 450)) if mode==TEAM else int(points[0])*250+(700 if won else 150)
		return {"coins":roundi(pay*PAYS[level]),"xp":roundi((mini(260,me.kills*12)+(80 if won else 30))*PAYS[level]),"chest":false,"pass_xp":mini(40,me.kills*2+(12 if won else 4))}
	var coins := mini(6000,me.kills*180+broken+best_combo*15+(2500 if won else maxi(0,(BOTS+2-place))*45))
	coins = roundi(coins*PAYS[level])
	return {"coins":coins,"xp":mini(500,roundi((me.kills*22+(150 if won else maxi(0,BOTS+2-place)*5))*PAYS[level])),"chest":won,"pass_xp":mini(60,me.kills*4+(20 if won else 0))}

func settle(data: Dictionary) -> Dictionary:
	if running or settled or place<=0 or mode==FREE: return {}
	settled = true
	var got := reward()
	data.city = clean(data.get("city",{}))
	data.city.level = level
	data.city.mode = mode
	data.city.games = mini(1000000000,int(data.city.games)+1)
	var field: String = ["wins","team_wins","duel_wins"][mode]
	data.city[field] = mini(1000000000,int(data.city[field])+int(won))
	if mode==LAST: data.city.kills = maxi(int(data.city.kills),me.kills)
	data.city.broken = maxi(int(data.city.broken),broken)
	if mode==LAST: data.city.place = place if int(data.city.place)==0 else mini(int(data.city.place),place)
	data.coins = mini(1000000000000,int(data.coins)+int(got.coins))
	Hero.earn(data.hero,got.xp,got.chest)
	Pass.earn(data.destroyer_pass,got.pass_xp)
	return got

static func clean(value: Variant) -> Dictionary:
	var kept := {"games":0,"wins":0,"kills":0,"broken":0,"place":0,"level":1,"mode":0,"team_wins":0,"duel_wins":0}
	if value is Dictionary:
		for key in kept:
			var raw: Variant = value.get(key,kept[key])
			if (raw is int or raw is float) and is_finite(float(raw)): kept[key] = clampi(int(raw),0,1000000000)
	kept.level = mini(kept.level,2)
	kept.mode = mini(kept.mode,3)
	return kept
