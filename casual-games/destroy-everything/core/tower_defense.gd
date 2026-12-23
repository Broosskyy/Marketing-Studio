extends RefCounted

# Classic path tower defense: enemies walk a fixed road to the core, the player builds towers on
# fixed build spots next to the road. Pure logic, no nodes; the view steps it with a fixed dt.
# Fair rules only: towers are bought with money earned in the round, nothing carries over except
# stars, the endless record and the normal end-of-round reward.
const HERO = preload("res://core/hero_progress.gd")
const PASS = preload("res://core/destroyer_pass.gd")

const FIELD := Vector2(720,1200)
const WAVES := 15
const START_MONEY := 160
const START_LIVES := 20
const BREAK_TIME := 14.0
const MAX_LEVEL := 3
const SELL_SHARE := 0.7
const CORE_RADIUS := 52.0
const SPOT_RADIUS := 38.0
# Airstrike: the player's own ability, tapped onto the board. Free, recharges over time.
const STRIKE_COOLDOWN := 30.0
const STRIKE_FIRST := 8.0
const STRIKE_RADIUS := 140.0
const STRIKE_DAMAGE := 150.0

enum {CANNON, TESLA, FROST, LASER}
enum {RUNNER, GRUNT, TANK, SWARM, BOSS}

# Per tower: cost per level, range, damage, fire interval. Level 2/3 multiply damage and add range.
const TOWERS := [
	{"name":"CANNON","cost":[50,70,120],"range":165.0,"damage":30.0,"rate":0.95,"splash":62.0},
	{"name":"TESLA","cost":[70,90,150],"range":150.0,"damage":14.0,"rate":0.55,"chain":3},
	{"name":"FROST","cost":[60,70,110],"range":150.0,"damage":5.0,"rate":0.6,"slow":0.45},
	{"name":"LASER","cost":[110,130,200],"range":225.0,"damage":34.0,"rate":0.0},
]
const LEVEL_DAMAGE := [1.0,1.75,3.0]
const LEVEL_RANGE := [0.0,18.0,36.0]

const ENEMIES := [
	{"hp":34.0,"speed":92.0,"armor":0.0,"bounty":4,"size":22.0,"lives":1},
	{"hp":78.0,"speed":60.0,"armor":0.0,"bounty":6,"size":27.0,"lives":1},
	{"hp":240.0,"speed":40.0,"armor":5.0,"bounty":15,"size":34.0,"lives":2},
	{"hp":20.0,"speed":112.0,"armor":0.0,"bounty":2,"size":17.0,"lives":1},
	{"hp":1100.0,"speed":30.0,"armor":4.0,"bounty":150,"size":54.0,"lives":5},
]

# Six maps in five worlds: road waypoints (enter off-screen, end at the core), an optional
# second road ("alt", ends at the same core) and the build spots beside the roads.
# "speed" and "armor" are the world's twist: ice makes enemies slide faster, magma hardens them.
const MAPS := [
	{"name":"Scrapyard","hp":1.0,
	"path":[Vector2(-50,150),Vector2(570,150),Vector2(570,430),Vector2(150,430),Vector2(150,720),Vector2(570,720),Vector2(570,990),Vector2(360,990),Vector2(360,1110)],
	"spots":[Vector2(300,290),Vector2(450,290),Vector2(670,300),Vector2(50,560),Vector2(300,575),Vector2(450,575),Vector2(670,580),Vector2(300,860),Vector2(450,860),Vector2(250,1060),Vector2(470,1080),Vector2(50,860)]},
	{"name":"Reactor","hp":1.3,
	"path":[Vector2(120,-50),Vector2(120,300),Vector2(600,300),Vector2(600,600),Vector2(120,600),Vector2(120,900),Vector2(600,900),Vector2(600,1110)],
	"spots":[Vector2(240,170),Vector2(400,170),Vector2(360,450),Vector2(220,450),Vector2(500,450),Vector2(240,750),Vector2(400,750),Vector2(560,750),Vector2(280,1040),Vector2(450,1040),Vector2(30,450),Vector2(690,450)]},
	{"name":"Harbor","hp":1.65,
	"path":[Vector2(360,-50),Vector2(360,230),Vector2(630,230),Vector2(630,640),Vector2(90,640),Vector2(90,1000),Vector2(380,1000),Vector2(380,1110)],
	"spots":[Vector2(240,140),Vector2(490,120),Vector2(500,360),Vector2(500,510),Vector2(240,510),Vector2(360,360),Vector2(220,780),Vector2(400,780),Vector2(560,800),Vector2(230,1090),Vector2(520,1080),Vector2(220,900)]},
	{"name":"Frost Foundry","hp":2.0,"speed":1.15,
	"path":[Vector2(670,-50),Vector2(670,200),Vector2(90,200),Vector2(90,480),Vector2(630,480),Vector2(630,760),Vector2(90,760),Vector2(90,1000),Vector2(360,1000),Vector2(360,1110)],
	"spots":[Vector2(200,340),Vector2(360,340),Vector2(520,340),Vector2(200,620),Vector2(360,620),Vector2(520,620),Vector2(220,880),Vector2(380,880),Vector2(540,880),Vector2(240,1090),Vector2(480,1090),Vector2(690,340)]},
	{"name":"Magma Forge","hp":2.4,"armor":3.0,
	"path":[Vector2(110,-50),Vector2(110,980),Vector2(300,980),Vector2(300,170),Vector2(490,170),Vector2(490,980),Vector2(640,980),Vector2(640,1110)],
	"spots":[Vector2(205,300),Vector2(205,520),Vector2(205,740),Vector2(395,300),Vector2(395,520),Vector2(395,740),Vector2(610,300),Vector2(610,520),Vector2(610,740),Vector2(205,1090),Vector2(395,1090),Vector2(395,60)]},
	{"name":"Neon City","hp":2.3,
	"path":[Vector2(-50,170),Vector2(250,170),Vector2(250,560),Vector2(360,560),Vector2(360,760),Vector2(120,760),Vector2(120,960),Vector2(360,960),Vector2(360,1110)],
	"alt":[Vector2(770,170),Vector2(470,170),Vector2(470,560),Vector2(360,560),Vector2(360,760),Vector2(120,760),Vector2(120,960),Vector2(360,960),Vector2(360,1110)],
	"spots":[Vector2(360,300),Vector2(360,440),Vector2(130,330),Vector2(590,330),Vector2(130,560),Vector2(590,560),Vector2(250,860),Vector2(480,700),Vector2(480,880),Vector2(220,1060),Vector2(500,1070),Vector2(30,860)]},
]

# All roads of a map (one or two), each a list of waypoints.
static func map_routes(map_id: int) -> Array:
	var map: Dictionary = MAPS[clampi(map_id,0,MAPS.size()-1)]
	var result: Array = [map.path]
	if map.has("alt"):
		result.append(map.alt)
	return result

var map_index := 0
var endless := false
var money := START_MONEY
var lives := START_LIVES
var wave := 0
var queue: Array = []
var spawn_cd := 0.0
var break_left := -1.0
var enemies: Array[Dictionary] = []
var towers: Array[Dictionary] = []
var shells: Array[Dictionary] = []
var events: Array[Dictionary] = []
var running := false
var won := false
var lost := false
var settled := false
var elapsed := 0.0
var kills := 0
var leaked := 0
var serial := 0
var path: Array[Vector2] = []
var lengths: Array[float] = []
var total_length := 0.0
var routes: Array = []
var strike_cd := STRIKE_FIRST
var strikes := 0

func start(map_id: int, endless_mode: bool = false) -> void:
	map_index = clampi(map_id,0,MAPS.size()-1)
	endless = endless_mode
	money = START_MONEY
	lives = START_LIVES
	wave = 0
	queue.clear()
	spawn_cd = 0.0
	break_left = -1.0
	enemies.clear()
	shells.clear()
	events.clear()
	towers.clear()
	for spot in MAPS[map_index].spots:
		towers.append({"p":spot,"type":-1,"level":0,"spent":0,"cd":0.0,"aim":-PI*0.5,"target":-1,"heat":0.0})
	running = true
	won = false
	lost = false
	settled = false
	elapsed = 0.0
	kills = 0
	leaked = 0
	serial = 0
	path.clear()
	lengths.clear()
	total_length = 0.0
	strike_cd = STRIKE_FIRST
	strikes = 0
	routes.clear()
	for points in map_routes(map_index):
		var route := {"points":[],"lengths":[],"total":0.0}
		for point in points:
			route.points.append(point)
		for i in range(points.size()-1):
			var length: float = Vector2(points[i]).distance_to(points[i+1])
			route.lengths.append(length)
			route.total = float(route.total)+length
		routes.append(route)
	# Route 0 stays available under the old names (drawing, tests, single-road maps).
	for point in routes[0].points:
		path.append(point)
	for length in routes[0].lengths:
		lengths.append(length)
	total_length = float(routes[0].total)

func core_position() -> Vector2:
	return path[path.size()-1]

func route_length(route: int = 0) -> float:
	return float(routes[clampi(route,0,routes.size()-1)].total)

func point_at(distance: float, route: int = 0) -> Vector2:
	var data: Dictionary = routes[clampi(route,0,routes.size()-1)]
	var points: Array = data.points
	var left := clampf(distance,0.0,float(data.total))
	for i in range(data.lengths.size()):
		var length: float = data.lengths[i]
		if left<=length:
			return Vector2(points[i]).lerp(points[i+1],left/maxf(length,0.001))
		left -= length
	return core_position()

func direction_at(distance: float, route: int = 0) -> Vector2:
	var data: Dictionary = routes[clampi(route,0,routes.size()-1)]
	var points: Array = data.points
	var left := clampf(distance,0.0,float(data.total))
	for i in range(data.lengths.size()):
		var length: float = data.lengths[i]
		if left<=length:
			return (Vector2(points[i+1])-Vector2(points[i])).normalized()
		left -= length
	return Vector2.DOWN

func map_speed() -> float:
	return float(MAPS[map_index].get("speed",1.0))

func map_armor() -> float:
	return float(MAPS[map_index].get("armor",0.0))

static func distance_to_path(point: Vector2, points: Array) -> float:
	var best := INF
	for i in range(points.size()-1):
		best = minf(best,point.distance_to(Geometry2D.get_closest_point_to_segment(point,points[i],points[i+1])))
	return best

func waves_total() -> int:
	return 0 if endless else WAVES

func waves_cleared() -> int:
	if won:
		return WAVES
	var active := not queue.is_empty() or not enemies.is_empty()
	return maxi(0,wave-(1 if active else 0))

static func hp_scale(wave_number: int, map_id: int) -> float:
	var base := pow(1.14,float(maxi(0,wave_number-1)))*float(MAPS[clampi(map_id,0,MAPS.size()-1)].hp)
	# Endless waves past the campaign keep climbing faster so a run always ends.
	if wave_number>WAVES:
		base *= pow(1.06,float(wave_number-WAVES))
	return base

static func wave_units(wave_number: int) -> Array:
	var units: Array = []
	var w := maxi(1,wave_number)
	for i in range(3+w):
		units.append(RUNNER if i%3!=2 or w<3 else GRUNT)
	for i in range(maxi(0,(w-1)/2)):
		units.append(GRUNT)
	if w>=4:
		for i in range(maxi(1,(w-2)/3)):
			units.append(TANK)
	if w%3==0:
		for i in range(6+w/2):
			units.append(SWARM)
	if w%5==0:
		units.append(BOSS)
	return units

func tower_cost(index: int) -> int:
	if index<0 or index>=towers.size():
		return -1
	var tower: Dictionary = towers[index]
	if int(tower.type)<0 or int(tower.level)>=MAX_LEVEL:
		return -1
	return int(TOWERS[int(tower.type)].cost[int(tower.level)])

static func build_cost(type: int) -> int:
	return int(TOWERS[clampi(type,0,TOWERS.size()-1)].cost[0])

func tower_range(tower: Dictionary) -> float:
	if int(tower.type)<0:
		return 0.0
	return float(TOWERS[int(tower.type)].range)+float(LEVEL_RANGE[clampi(int(tower.level)-1,0,MAX_LEVEL-1)])

func build(index: int, type: int) -> bool:
	if not running or index<0 or index>=towers.size() or type<0 or type>=TOWERS.size():
		return false
	var tower: Dictionary = towers[index]
	if int(tower.type)>=0:
		return false
	var cost := build_cost(type)
	if money<cost:
		return false
	money -= cost
	tower.type = type
	tower.level = 1
	tower.spent = cost
	tower.cd = 0.2
	_event("build",tower.p,type)
	return true

func upgrade(index: int) -> bool:
	if not running:
		return false
	var cost := tower_cost(index)
	if cost<0 or money<cost:
		return false
	var tower: Dictionary = towers[index]
	money -= cost
	tower.level = int(tower.level)+1
	tower.spent = int(tower.spent)+cost
	_event("upgrade",tower.p,int(tower.level))
	return true

func sell_value(index: int) -> int:
	if index<0 or index>=towers.size() or int(towers[index].type)<0:
		return 0
	return int(floor(float(towers[index].spent)*SELL_SHARE))

func sell(index: int) -> bool:
	if not running or sell_value(index)<=0:
		return false
	var tower: Dictionary = towers[index]
	money += sell_value(index)
	_event("sell",tower.p,int(tower.type))
	tower.type = -1
	tower.level = 0
	tower.spent = 0
	tower.target = -1
	tower.heat = 0.0
	return true

# Next wave: from the start, during the break, or early while the last units are still walking.
func can_call_wave() -> bool:
	return running and queue.is_empty() and (endless or wave<WAVES)

func call_wave() -> bool:
	if not can_call_wave():
		return false
	var bonus := 0
	if wave>0 and break_left>0.0:
		bonus = int(ceil(break_left*2.0))
	elif wave>0 and not enemies.is_empty():
		bonus = 10+wave
	money += bonus
	wave += 1
	queue = wave_units(wave)
	spawn_cd = 0.0
	break_left = -1.0
	_event("wave",core_position(),bonus)
	return true

func strike_ready() -> bool:
	return running and wave>0 and strike_cd<=0.0

# Drops the airstrike at a board point: heavy damage around it, scaled with the wave.
func strike(at: Vector2) -> bool:
	if not strike_ready():
		return false
	var power := STRIKE_DAMAGE*pow(hp_scale(wave,map_index),0.85)
	for i in range(enemies.size()-1,-1,-1):
		var reach := Vector2(enemies[i].p).distance_to(at)
		if reach<=STRIKE_RADIUS:
			# Full damage in the middle, half at the edge.
			_damage(i,power*(1.0-0.5*reach/STRIKE_RADIUS),CANNON)
	strike_cd = STRIKE_COOLDOWN
	strikes += 1
	_event("strike",at,int(STRIKE_RADIUS))
	return true

# Counts per enemy type of the next wave (for the preview strip).
func next_wave_counts() -> Dictionary:
	var counts := {}
	if not endless and wave>=WAVES:
		return counts
	for subtype in wave_units(wave+1):
		counts[subtype] = int(counts.get(subtype,0))+1
	return counts

func step(dt: float) -> void:
	if not running:
		return
	elapsed += dt
	if wave>0:
		strike_cd = maxf(0.0,strike_cd-dt)
	if break_left>0.0:
		break_left -= dt
		if break_left<=0.0:
			call_wave()
	spawn_cd -= dt
	if not queue.is_empty() and spawn_cd<=0.0:
		var subtype: int = queue.pop_front()
		_spawn(subtype)
		spawn_cd = 0.28 if subtype==SWARM else 1.6 if subtype==BOSS else 0.72
	_move_enemies(dt)
	_fire_towers(dt)
	_move_shells(dt)
	_check_end()

func _spawn(subtype: int) -> void:
	var stats: Dictionary = ENEMIES[subtype]
	var hp := float(stats.hp)*hp_scale(wave,map_index)
	serial += 1
	# Two-road maps alternate entrances; bosses always take the first road.
	var route := 0 if subtype==BOSS or routes.size()<2 else serial%routes.size()
	enemies.append({"id":serial,"type":subtype,"d":0.0,"r":route,"hp":hp,"max":hp,"slow":0.0,"hit":0.0,"p":point_at(0.0,route)})
	if subtype==BOSS:
		_event("boss",point_at(0.0,route),0)

func _move_enemies(dt: float) -> void:
	for i in range(enemies.size()-1,-1,-1):
		var unit: Dictionary = enemies[i]
		var stats: Dictionary = ENEMIES[int(unit.type)]
		var speed := float(stats.speed)*map_speed()*(0.55 if float(unit.slow)>0.0 else 1.0)
		unit.slow = maxf(0.0,float(unit.slow)-dt)
		unit.hit = maxf(0.0,float(unit.hit)-dt)
		unit.d = float(unit.d)+speed*dt
		var route := int(unit.get("r",0))
		unit.p = point_at(float(unit.d),route)
		if float(unit.d)>=route_length(route):
			lives = maxi(0,lives-int(stats.lives))
			leaked += 1
			_event("leak",core_position(),int(stats.lives))
			enemies.remove_at(i)

func _enemy_index(id: int) -> int:
	for i in range(enemies.size()):
		if int(enemies[i].id)==id:
			return i
	return -1

# The unit furthest along the road that is in range ("first" targeting, like most classics).
func _first_in_range(at: Vector2, reach: float, skip: Array = []) -> int:
	var best := -1
	var best_left := INF
	for i in range(enemies.size()):
		var unit: Dictionary = enemies[i]
		if int(unit.id) in skip:
			continue
		# "First" means closest to the core, measured along the unit's own road.
		var left := route_length(int(unit.get("r",0)))-float(unit.d)
		if Vector2(unit.p).distance_to(at)<=reach and left<best_left:
			best = i
			best_left = left
	return best

func _damage(index: int, amount: float, source: int) -> void:
	if index<0 or index>=enemies.size():
		return
	var unit: Dictionary = enemies[index]
	var stats: Dictionary = ENEMIES[int(unit.type)]
	# Armor blunts small hits; lasers and frost ignore half of it.
	var armor := (float(stats.armor)+map_armor())*(0.5 if source==LASER or source==FROST else 1.0)
	unit.hp = float(unit.hp)-maxf(amount*0.25,amount-armor)
	unit.hit = 0.12
	if float(unit.hp)<=0.0:
		money += int(stats.bounty)
		kills += 1
		_event("kill",unit.p,int(unit.type))
		enemies.remove_at(index)

func _fire_towers(dt: float) -> void:
	for tower in towers:
		var type := int(tower.type)
		if type<0:
			continue
		var data: Dictionary = TOWERS[type]
		var at: Vector2 = tower.p
		var reach := tower_range(tower)
		var power := float(data.damage)*float(LEVEL_DAMAGE[int(tower.level)-1])
		tower.cd = float(tower.cd)-dt
		if type==LASER:
			var target := _enemy_index(int(tower.target))
			if target<0 or Vector2(enemies[target].p).distance_to(at)>reach:
				target = _first_in_range(at,reach)
				tower.heat = 0.0
			if target<0:
				tower.target = -1
				continue
			tower.target = int(enemies[target].id)
			tower.aim = (Vector2(enemies[target].p)-at).angle()
			# The beam ramps up on one target: 1x to 3x over two seconds.
			tower.heat = minf(2.0,float(tower.heat)+dt)
			_damage(target,power*(1.0+float(tower.heat))*dt,LASER)
			continue
		if float(tower.cd)>0.0:
			continue
		var first := _first_in_range(at,reach)
		if first<0:
			continue
		tower.aim = (Vector2(enemies[first].p)-at).angle()
		tower.cd = float(data.rate)
		match type:
			CANNON:
				shells.append({"p":at+Vector2.from_angle(float(tower.aim))*26.0,"to":int(enemies[first].id),"last":enemies[first].p,"damage":power,"splash":float(data.splash)+6.0*float(int(tower.level)-1)})
				_event("cannon",at,int(tower.level))
			TESLA:
				var hit_ids: Array = []
				var from := at
				var links: Array = [at]
				for jump in range(int(data.chain)+int(tower.level)-1):
					var next := _first_in_range(from,reach if jump==0 else 120.0,hit_ids)
					if next<0:
						break
					hit_ids.append(int(enemies[next].id))
					from = enemies[next].p
					links.append(from)
				for id in hit_ids:
					_damage(_enemy_index(int(id)),power,TESLA)
				_event("tesla",at,0,links)
			FROST:
				for i in range(enemies.size()-1,-1,-1):
					if Vector2(enemies[i].p).distance_to(at)<=reach:
						enemies[i].slow = 1.2+0.3*float(int(tower.level)-1)
						_damage(i,power,FROST)
				_event("frost",at,int(reach))

func _move_shells(dt: float) -> void:
	for i in range(shells.size()-1,-1,-1):
		var shell: Dictionary = shells[i]
		var target := _enemy_index(int(shell.to))
		var goal: Vector2 = enemies[target].p if target>=0 else shell.last
		shell.last = goal
		var at: Vector2 = shell.p
		var step_len := 560.0*dt
		if at.distance_to(goal)<=step_len:
			for j in range(enemies.size()-1,-1,-1):
				if Vector2(enemies[j].p).distance_to(goal)<=float(shell.splash):
					_damage(j,float(shell.damage),CANNON)
			_event("boom",goal,int(shell.splash))
			shells.remove_at(i)
		else:
			shell.p = at+(goal-at).normalized()*step_len

func _check_end() -> void:
	if lives<=0:
		running = false
		lost = true
		_event("lost",core_position(),0)
		return
	if not queue.is_empty() or not enemies.is_empty():
		return
	if not endless and wave>=WAVES:
		running = false
		won = true
		_event("won",core_position(),stars())
		return
	if wave>0 and break_left<0.0:
		money += 20+4*wave
		break_left = BREAK_TIME
		_event("cleared",core_position(),20+4*wave)

func _event(kind: String, at: Vector2, value: int, extra: Array = []) -> void:
	events.append({"kind":kind,"p":at,"v":value,"links":extra})
	if events.size()>120:
		events.pop_front()

func take_events() -> Array[Dictionary]:
	var out := events.duplicate()
	events.clear()
	return out

# 3 stars: no more than 2 lives lost, 2 stars: at least half the lives left, 1 star: survived.
func stars() -> int:
	if not won:
		return 0
	return 3 if lives>=START_LIVES-2 else 2 if lives>=START_LIVES/2 else 1

static func defaults() -> Dictionary:
	var zeros: Array = []
	zeros.resize(MAPS.size())
	zeros.fill(0)
	return {"open":1,"stars":zeros.duplicate(),"endless":zeros.duplicate(),"wins":0}

static func clean(value: Variant) -> Dictionary:
	var result := defaults()
	if typeof(value)!=TYPE_DICTIONARY:
		return result
	var source: Dictionary = value
	result.open = clampi(int(source.get("open",1)),1,MAPS.size())
	result.wins = clampi(int(source.get("wins",0)),0,1000000000)
	for key in ["stars","endless"]:
		var list: Variant = source.get(key,[])
		if typeof(list)==TYPE_ARRAY:
			for i in range(mini(MAPS.size(),list.size())):
				var limit := 3 if key=="stars" else 100000
				result[key][i] = clampi(int(list[i]) if typeof(list[i]) in [TYPE_INT,TYPE_FLOAT] else 0,0,limit)
	return result

static func total_stars(state: Dictionary) -> int:
	var total := 0
	for value in state.get("stars",[]):
		total += int(value)
	return total

func settle(data: Dictionary) -> Dictionary:
	if running or settled:
		return {}
	settled = true
	var state := clean(data.get("tower_defense",{}))
	var result := {"coins":0,"xp":0,"pass_xp":0,"stars":0,"improved":false,"opened":-1,"endless_record":false}
	var cleared := waves_cleared()
	if endless:
		if wave>int(state.endless[map_index]):
			state.endless[map_index] = wave
			result.endless_record = true
		result.coins = 60*cleared*(1+map_index)
		result.xp = mini(300,10*cleared)
	elif won:
		var earned := stars()
		result.stars = earned
		var before := int(state.stars[map_index])
		if earned>before:
			state.stars[map_index] = earned
			result.improved = true
		state.wins = mini(1000000000,int(state.wins)+1)
		if map_index+1<MAPS.size() and int(state.open)<map_index+2:
			state.open = map_index+2
			result.opened = map_index+1
		# First-time stars pay a bonus once; replays still pay the base reward.
		result.coins = 2500+1500*map_index+800*maxi(0,earned-before)
		result.xp = 120
		result.pass_xp = 20
	else:
		result.coins = 50*cleared*(1+map_index)
		result.xp = 5*cleared
	data.tower_defense = state
	data.coins = mini(1000000000000,int(data.get("coins",0))+int(result.coins))
	if typeof(data.get("hero"))==TYPE_DICTIONARY and int(result.xp)>0:
		HERO.earn(data.hero,int(result.xp),won)
	if typeof(data.get("destroyer_pass"))==TYPE_DICTIONARY and int(result.pass_xp)>0:
		PASS.earn(data.destroyer_pass,int(result.pass_xp))
	return result
