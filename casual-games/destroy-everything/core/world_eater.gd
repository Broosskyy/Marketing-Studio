extends RefCounted

# Fixed arena simulation. Every run starts equal; permanent rewards settle once.
const Hero = preload("res://core/hero_progress.gd")
const Pass = preload("res://core/destroyer_pass.gd")
const MAP = Vector2(1800, 1300)
const LIMIT = 90.0
const MAX_ACTORS = 100
var rng := RandomNumberGenerator.new()
var pos := MAP * 0.5
var mass := 0
var hp := 100.0
var elapsed := 0.0
var score := 0
var destroyed := 0
var kills := 0
var weapon := 0
var damage := 18.0
var speed := 225.0
var radius := 25.0
var cooldown := 0.0
var pulse_cd := 0.0
var spawn_cd := 1.0
var dash_cd := 0.0
var dash_time := 0.0
var dash_dir := Vector2.RIGHT
var last_dir := Vector2.RIGHT
var structures := 0
var boss_warning := 0.0
var boss_recover := 0.0
var boss_attack_cd := 0.0
var boss_aim := Vector2.ZERO
var choosing := false
var next_upgrade := 12
var offers: Array[int] = []
var running := false
var won := false
var boss_spawned := false
var settled := false
var actors: Array[Dictionary] = []
var events: Array[Dictionary] = []
const UPGRADES = ["Plasma spread", "Chain lightning", "Heavy rounds", "Repair +40 HP", "Turbo engine", "Pulse recharge"]

func start(seed_value: int) -> void:
	rng.seed = seed_value
	pos = MAP * 0.5
	mass = 0
	hp = 100.0
	elapsed = 0.0
	score = 0
	destroyed = 0
	kills = 0
	weapon = 0
	damage = 18.0
	speed = 225.0
	radius = 25.0
	cooldown = 0.0
	pulse_cd = 0.0
	spawn_cd = 1.0
	dash_cd = 0.0
	dash_time = 0.0
	dash_dir = Vector2.RIGHT
	last_dir = Vector2.RIGHT
	structures = 0
	boss_warning = 0.0
	boss_recover = 0.0
	boss_attack_cd = 2.0
	boss_aim = Vector2.ZERO
	choosing = false
	next_upgrade = 12
	offers.clear()
	running = true
	won = false
	boss_spawned = false
	settled = false
	actors.clear()
	events.clear()
	for i in range(60):
		var at := Vector2(rng.randf_range(70, MAP.x - 70), rng.randf_range(70, MAP.y - 70))
		if at.distance_to(pos) < 120:
			at.x = 100
		var size := rng.randf_range(13, 37)
		add_actor(at, size, size * 1.4, 0, i % 12)
	# Larger structures form landmarks, rather than a uniform scattering of icons.
	for i in range(6):
		var landmark := Vector2(280 + (i % 3) * 620, 250 + int(i / 3) * 800)
		add_actor(landmark, 58.0 + float(i % 3) * 7.0, 115.0 + float(i % 3) * 35.0, 3, i % 3)
	# Starter objects nearby: immediate active destruction.
	for i in range(5):
		add_actor(pos + Vector2.from_angle(float(i) * TAU / 5.0) * 100, 14, 14, 0, i)

func add_actor(at: Vector2, extent: float, health: float, kind: int, art: int = 0) -> void:
	if actors.size() >= MAX_ACTORS or (kind != 2 and actors.size() >= MAX_ACTORS - 1):
		return
	actors.append({"p":at, "v":Vector2.ZERO, "r":extent, "hp":health, "max_hp":health, "kind":kind, "art":art, "attack":0.0})

func _event(at: Vector2, extent: float, kind: int, origin: Vector2 = Vector2.ZERO) -> void:
	if events.size() >= 48:
		events.pop_front()
	events.append({"p":at,"r":extent,"kind":kind,"from":origin})

func _spawn_enemy(boss: bool = false) -> void:
	var at := pos + Vector2.from_angle(rng.randf_range(0, TAU)) * 430.0
	at = at.clamp(Vector2(50,50), MAP - Vector2(50,50))
	add_actor(at, 52.0 if boss else 22.0, 850.0 if boss else 45.0 + elapsed * 0.7, 2 if boss else 1, rng.randi_range(0,3))

func _kill(index: int) -> void:
	var a: Dictionary = actors[index]
	actors.remove_at(index)
	_event(a.p, float(a.r) * 2.0, 1)
	if int(a.kind) == 3:
		structures += 1
		destroyed += 1
		mass += 5
		score += 250
		_event(a.p,float(a.r)*2.8,2)
		# Break the building into four physical-moving, collectible chunks.
		for k in range(4):
			var direction := Vector2.from_angle(float(k)*TAU/4.0+0.6)
			var previous_count := actors.size()
			add_actor(Vector2(a.p)+direction*float(a.r)*0.45,17.0,12.0,0,10+k%2)
			if actors.size()>previous_count:
				actors[-1].v = direction*250.0
	elif int(a.kind) == 0:
		destroyed += 1
		mass += 1 if float(a.r) < 23 else 3
		score += 20 + int(a.r)
		# Explosive barrels push and damage nearby actors.
		if int(a.art) == 3:
			for other in actors:
				var offset: Vector2 = other.p - a.p
				if offset.length() < 140:
					other.hp -= 30.0
					other.v += offset.normalized() * 240
			_event(a.p, 145, 2)
	else:
		kills += 1
		mass += 3
		score += 140 if int(a.kind) == 1 else 2500
		if int(a.kind) == 2:
			won = true
			running = false
	radius = minf(75.0, 25.0 + sqrt(float(mass)) * 3.2)

func _attack() -> void:
	var candidates: Array[int] = []
	for i in range(actors.size()):
		var a: Dictionary = actors[i]
		if pos.distance_to(a.p) < 220.0 + radius:
			candidates.append(i)
	if candidates.is_empty():
		return
	candidates.sort_custom(func(a: int,b: int) -> bool:
		var aa: Dictionary = actors[a]
		var bb: Dictionary = actors[b]
		return pos.distance_squared_to(aa.p) - (4500.0 if int(aa.kind) in [1,2] else 0.0) < pos.distance_squared_to(bb.p) - (4500.0 if int(bb.kind) in [1,2] else 0.0))
	var count := mini(candidates.size(), 3 if weapon == 1 else 1)
	var origin := pos
	for i in range(count):
		var a: Dictionary = actors[candidates[i]]
		_damage_actor(a,damage * (0.75 if weapon == 1 else 1.0))
		_event(a.p,36,0,origin)
		if weapon == 2:
			var previous: int = candidates[i]
			for jump in range(2):
				var nearest := -1
				var distance := 155.0 * 155.0
				for j in range(actors.size()):
					if j == previous or j == candidates[i] or float(actors[j].hp) <= 0:
						continue
					var d := Vector2(actors[j].p).distance_squared_to(a.p)
					if d < distance:
						distance = d
						nearest = j
				if nearest < 0:
					break
				var other: Dictionary = actors[nearest]
				_damage_actor(other,damage * 0.7)
				_event(other.p,36,4,a.p)
				a = other
				previous = nearest

func _damage_actor(a: Dictionary, amount: float) -> void:
	var mitigation := 0.45 if int(a.kind)==2 and boss_warning>0 else 1.0
	a.hp -= amount*mitigation
	if int(a.kind)!=3:
		a.v += (Vector2(a.p)-pos).normalized()*100.0

func dash() -> bool:
	if not running or choosing or dash_cd > 0:
		return false
	dash_cd = 3.5
	dash_time = 0.22
	dash_dir = last_dir
	_event(pos,radius*1.6,4,pos-dash_dir*90.0)
	return true

func _move_player(dt: float, direction: Vector2) -> void:
	if direction.length_squared()>0.05:
		last_dir = direction.normalized()
	var movement := dash_dir*760.0 if dash_time>0 else direction.limit_length(1.0)*speed
	var target := (pos+movement*dt).clamp(Vector2(radius,radius),MAP-Vector2(radius,radius))
	# Walls are solid until demolished. Sliding axes avoid sticky corner collisions.
	for a in actors:
		if int(a.kind)!=3 or float(a.hp)<=0:
			continue
		var distance := radius+float(a.r)*0.72
		var center: Vector2 = a.p
		if target.distance_to(center)<distance and target.distance_to(center)<pos.distance_to(center):
			var slide := Vector2(target.x,pos.y)
			if slide.distance_to(center)>=distance:
				target = slide
			else:
				slide = Vector2(pos.x,target.y)
				target = slide if slide.distance_to(center)>=distance else pos
	pos = target

func _boss_tick(a: Dictionary, dt: float) -> void:
	if boss_warning>0:
		boss_warning = maxf(0.0,boss_warning-dt)
		if boss_warning<=0:
			if pos.distance_to(boss_aim)<135.0+radius*0.4 and dash_time<=0:
				hp = maxf(0.0,hp-28.0)
				_event(pos,radius*2.0,3)
			_event(boss_aim,135.0,2)
			boss_recover = 1.15
			boss_attack_cd = 2.5
		return
	if boss_recover>0:
		boss_recover = maxf(0.0,boss_recover-dt)
		return
	boss_attack_cd = maxf(0.0,boss_attack_cd-dt)
	if boss_attack_cd<=0 and pos.distance_to(a.p)<350.0:
		boss_aim = pos
		boss_warning = 0.95
		return
	a.p += (pos-Vector2(a.p)).normalized()*95.0*dt

func pulse() -> bool:
	if not running or choosing or pulse_cd > 0:
		return false
	pulse_cd = 7.0
	for a in actors:
		var offset: Vector2 = a.p - pos
		if offset.length() < 185 + radius:
			_damage_actor(a,85.0)
			if int(a.kind)!=3:
				a.v += offset.normalized() * 390
	_event(pos, 185 + radius, 2)
	return true

func tick(delta: float, direction: Vector2) -> void:
	if not running or choosing:
		return
	var dt := clampf(delta, 0.0, 0.05)
	elapsed += dt
	if elapsed >= LIMIT:
		running = false
		return
	_move_player(dt,direction)
	dash_cd = maxf(0.0,dash_cd-dt)
	dash_time = maxf(0.0,dash_time-dt)
	pulse_cd = maxf(0.0,pulse_cd-dt)
	cooldown -= dt
	spawn_cd -= dt
	if elapsed >= 45.0 and not boss_spawned and actors.size() < MAX_ACTORS:
		_spawn_enemy(true)
		boss_spawned = true
	if spawn_cd <= 0:
		_spawn_enemy()
		spawn_cd = maxf(0.65, 2.4 - elapsed * 0.023)
	if cooldown <= 0:
		_attack()
		cooldown = 0.38 if weapon == 2 else 0.48
	for a in actors:
		var offset: Vector2 = pos - a.p
		var distance := offset.length()
		var kind: int = a.kind
		if float(a.hp)<=0:
			continue
		if kind == 2:
			_boss_tick(a,dt)
		elif kind == 1:
			a.p += offset.normalized() * (110.0 + elapsed * 0.4) * dt
			a.attack = maxf(0.0,float(a.attack)-dt)
			if distance < radius + float(a.r) and float(a.attack) <= 0 and dash_time<=0:
				hp = maxf(0.0, hp - (22.0 if kind == 2 else 8.0))
				a.attack = 0.95
				_event(pos, radius * 2.0, 3)
		elif kind == 0 and distance < radius + float(a.r) * 0.6 and radius >= float(a.r) * 1.12:
			a.hp = 0.0
		if kind == 3:
			continue
		a.p = (Vector2(a.p) + Vector2(a.v) * dt).clamp(Vector2(25,25),MAP - Vector2(25,25))
		a.v = Vector2(a.v).move_toward(Vector2.ZERO, 330.0 * dt)
	for i in range(actors.size()-1,-1,-1):
		if float(actors[i].hp) <= 0:
			_kill(i)
	if hp <= 0:
		won = false
		running = false
	if running and mass >= next_upgrade:
		choosing = true
		next_upgrade += 18
		offers.clear()
		var pool: Array[int] = [0,1,2,3,4,5]
		if weapon>0:
			pool.erase(weapon-1)
		for i in range(3):
			var pick := rng.randi_range(0,pool.size()-1)
			offers.append(pool[pick])
			pool.remove_at(pick)

func choose(index: int) -> bool:
	if not choosing or not running or index < 0 or index >= offers.size():
		return false
	match offers[index]:
		0: weapon = 1
		1: weapon = 2
		2: damage += 12.0
		3: hp = minf(100.0,hp+40.0)
		4: speed += 38.0
		5: pulse_cd = 0.0
	choosing = false
	return true

func cancel() -> void:
	running = false
	choosing = false
	settled = true

func settle(data: Dictionary) -> Dictionary:
	if running or settled:
		return {}
	settled = true
	data.eater_best = maxi(int(data.get("eater_best",0)),score)
	if won:
		data.eater_wins = mini(1000000000,int(data.get("eater_wins",0))+1)
	var coins := mini(10000, score + (1500 if won else 0))
	var xp := mini(350, mass * 3 + (100 if won else 0))
	data.coins = mini(1000000000000,int(data.coins)+coins)
	Hero.earn(data.hero,xp,won)
	Pass.earn(data.destroyer_pass,mini(100,mass + (30 if won else 0)))
	return {"coins":coins,"xp":xp,"chest":won}
