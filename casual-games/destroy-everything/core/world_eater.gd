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
	# Starter objects nearby: immediate active destruction.
	for i in range(5):
		add_actor(pos + Vector2.from_angle(float(i) * TAU / 5.0) * 100, 14, 14, 0, i)

func add_actor(at: Vector2, extent: float, health: float, kind: int, art: int = 0) -> void:
	if actors.size() >= MAX_ACTORS:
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
	if int(a.kind) == 0:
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
		return pos.distance_squared_to(aa.p) - (4500.0 if int(aa.kind) > 0 else 0.0) < pos.distance_squared_to(bb.p) - (4500.0 if int(bb.kind) > 0 else 0.0))
	var count := mini(candidates.size(), 3 if weapon == 1 else 2 if weapon == 2 else 1)
	for i in range(count):
		var a: Dictionary = actors[candidates[i]]
		a.hp -= damage * (0.75 if weapon == 1 else 1.0)
		var offset: Vector2 = a.p - pos
		a.v += offset.normalized() * 100.0
		_event(a.p, 36, 0, pos)

func pulse() -> bool:
	if not running or choosing or pulse_cd > 0:
		return false
	pulse_cd = 7.0
	for a in actors:
		var offset: Vector2 = a.p - pos
		if offset.length() < 185 + radius:
			a.hp -= 85.0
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
	pos = (pos + direction.limit_length(1.0) * speed * dt).clamp(Vector2(radius,radius),MAP - Vector2(radius,radius))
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
		if kind > 0:
			a.p += offset.normalized() * (80.0 if kind == 2 else 110.0 + elapsed * 0.4) * dt
			a.attack = maxf(0.0,float(a.attack)-dt)
			if distance < radius + float(a.r) and float(a.attack) <= 0:
				hp = maxf(0.0, hp - (22.0 if kind == 2 else 8.0))
				a.attack = 0.95
				_event(pos, radius * 2.0, 3)
		elif distance < radius + float(a.r) * 0.6 and radius >= float(a.r) * 1.12:
			a.hp = 0.0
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
