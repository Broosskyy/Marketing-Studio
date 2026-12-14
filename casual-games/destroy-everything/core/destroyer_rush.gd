extends RefCounted

# Skill challenge, independent of idle damage, drones and paid advantages.
const DURATION = 45.0
const GOALS = [6, 4, 6]
const MOVE_TIME = [2.4, 2.0, 1.5]
const HERO = preload("res://core/hero_progress.gd")
const PASS = preload("res://core/destroyer_pass.gd")
var phase := 0
var completed := 0
var armor := 2
var remaining := DURATION
var move_left := 0.0
var target := -1
var hazard := -1
var streak := 0
var best_streak := 0
var score := 0
var serial := 0
var running := false
var won := false
var settled := false
var choosing := false
var shields := 0
var armor_breaker := false
var slow_targets := false
var bonus_score := false
var upgrades: Array[int] = []
var rng := RandomNumberGenerator.new()

func start(seed_value: int) -> void:
	rng.seed = seed_value
	phase = 0
	completed = 0
	armor = 2
	remaining = DURATION
	streak = 0
	best_streak = 0
	score = 0
	serial = 0
	target = -1
	hazard = -1
	running = true
	won = false
	settled = false
	choosing = false
	shields = 0
	armor_breaker = false
	slow_targets = false
	bonus_score = false
	upgrades.clear()
	_move()

func _move() -> void:
	var old := target
	target = rng.randi_range(0, 8)
	if target == old:
		target = (target + 1) % 9
	hazard = (target + rng.randi_range(1, 8)) % 9
	armor = 2
	move_left = MOVE_TIME[phase] + (0.8 if slow_targets else 0.0)
	serial += 1

func tick(delta: float) -> void:
	if not running or choosing:
		return
	var step := maxf(0, delta)
	remaining = maxf(0, remaining - step)
	if remaining <= 0:
		running = false
		return
	move_left -= step
	if move_left <= 0:
		streak = 0
		if phase == 2:
			remaining = maxf(0, remaining - 1.0)
			if remaining <= 0:
				running = false
				return
		_move()

func tap(slot: int) -> String:
	if not running or choosing:
		return ""
	if slot != target:
		streak = 0
		if slot == hazard and shields > 0:
			shields -= 1
			_move()
			return "shield"
		remaining = maxf(0, remaining - (2.0 if slot == hazard else 0.5))
		if remaining <= 0:
			running = false
		return "hazard" if slot == hazard else "miss"
	streak += 1
	best_streak = maxi(best_streak, streak)
	var points := 100 + mini(streak, 10) * 15 + phase * 25
	score += points + (int(points * 0.5) if bonus_score else 0)
	if phase == 1 and armor == 2 and not armor_breaker:
		armor = 1
		return "armor"
	armor = 2
	completed += 1
	if completed >= GOALS[phase]:
		if phase == 2:
			score += int(remaining * 20)
			won = true
			running = false
			return "win"
		phase += 1
		completed = 0
		choosing = true
		return "choice"
	_move()
	return "hit"

func choose(index: int) -> bool:
	if not running or not choosing or index < 0 or index > 2:
		return false
	upgrades.append((phase - 1) * 3 + index)
	if index == 0:
		remaining = minf(DURATION, remaining + 8.0)
	elif phase == 1:
		if index == 1:
			shields += 2
		else:
			armor_breaker = true
	else:
		if index == 1:
			slow_targets = true
		else:
			bonus_score = true
	choosing = false
	_move()
	return true

func cancel() -> void:
	choosing = false
	running = false
	won = false
	settled = true

func settle(data: Dictionary) -> Dictionary:
	if running or settled:
		return {}
	settled = true
	data.rush_best = maxi(int(data.get("rush_best", 0)), score)
	if not won:
		return {"coins":0, "xp":0, "chests":0, "pass_xp":0}
	var coins := 2000 + score
	data.rush_wins = mini(1000000000, int(data.get("rush_wins",0)) + 1)
	data.coins = mini(1000000000000, int(data.coins) + coins)
	HERO.earn(data.hero, 100, true)
	PASS.earn(data.destroyer_pass, 50)
	return {"coins":coins, "xp":100, "chests":1, "pass_xp":50}
