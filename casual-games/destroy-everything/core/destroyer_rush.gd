extends RefCounted

# Skill challenge, independent of idle damage, drones and paid advantages.
const DURATION = 45.0
const GOALS = [6, 4, 6]
const MOVE_TIME = [2.4, 2.0, 1.5]
const BOSS_DURATION = 60.0
const BOSS_GOALS = [4,5,6]
const BOSS_MOVE_TIME = [2.2,1.8,1.4]
const DAILY_DURATION = 55.0
const DAILY_GOALS = [8,6,8]
const DAILY_MOVE_TIME = [2.1,1.8,1.35]
var daily_day := -1
var boss_mode := false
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

func duration() -> float:
	return DAILY_DURATION if daily_day>=0 else BOSS_DURATION if boss_mode else DURATION

func goal() -> int:
	return int(DAILY_GOALS[phase] if daily_day>=0 else BOSS_GOALS[phase] if boss_mode else GOALS[phase])

func armored() -> bool:
	return phase == 1 or boss_mode

func start(seed_value: int, bosses: bool = false, challenge_day: int = -1) -> void:
	daily_day = challenge_day
	boss_mode = bosses and daily_day<0
	rng.seed = daily_day*7919+2026071 if daily_day>=0 else seed_value
	phase = 0
	completed = 0
	armor = 2
	remaining = duration()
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
	move_left = float(DAILY_MOVE_TIME[phase] if daily_day>=0 else BOSS_MOVE_TIME[phase] if boss_mode else MOVE_TIME[phase]) + (0.8 if slow_targets else 0.0)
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
		if phase == 2 or boss_mode:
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
	if armored() and armor == 2 and not armor_breaker:
		armor = 1
		return "armor"
	armor = 2
	completed += 1
	if completed >= goal():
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
		remaining = minf(duration(), remaining + 8.0)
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

func settle(data: Dictionary, today: int = -1) -> Dictionary:
	if running or settled:
		return {}
	settled = true
	if daily_day>=0:
		return _settle_daily(data,today)
	var best_key := "boss_rush_best" if boss_mode else "rush_best"
	var wins_key := "boss_rush_wins" if boss_mode else "rush_wins"
	data[best_key] = maxi(int(data.get(best_key, 0)), score)
	if not won:
		return {"coins":0, "xp":0, "chests":0, "pass_xp":0}
	var coins := (4000 if boss_mode else 2000) + score
	data[wins_key] = mini(1000000000, int(data.get(wins_key,0)) + 1)
	data.coins = mini(1000000000000, int(data.coins) + coins)
	var xp := 200 if boss_mode else 100
	var pass_xp := 100 if boss_mode else 50
	HERO.earn(data.hero, xp, true)
	PASS.earn(data.destroyer_pass, pass_xp)
	if boss_mode:
		HERO.earn(data.hero, 0, true)
		HERO.add_crystals(data.hero, 2)
		HERO.add_scrap(data.hero, 10)
	return {"coins":coins, "xp":xp, "chests":2 if boss_mode else 1, "pass_xp":pass_xp}

# Local daily competition: deterministic targets, rewards once per UTC day.
func _settle_daily(data: Dictionary,today: int) -> Dictionary:
	var result := {"coins":0,"xp":0,"chests":0,"pass_xp":0,"crystals":0,"scrap":0}
	if today!=daily_day or today<int(data.get("daily_rush_day",-1)):
		return result
	if today>int(data.get("daily_rush_day",-1)):
		data.daily_rush_day=today
		data.daily_rush_claimed=false
		data.daily_rush_best=0
	data.daily_rush_best=maxi(int(data.daily_rush_best),score)
	data.daily_rush_lifetime_best=maxi(int(data.daily_rush_lifetime_best),score)
	if not won or data.daily_rush_claimed:
		return result
	data.daily_rush_claimed=true
	data.daily_rush_wins=mini(1000000000,int(data.daily_rush_wins)+1)
	result={"coins":6000+score,"xp":250,"chests":2,"pass_xp":150,"crystals":3,"scrap":15}
	data.coins=mini(1000000000000,int(data.coins)+int(result.coins))
	HERO.earn(data.hero,250,true)
	HERO.earn(data.hero,0,true)
	HERO.add_crystals(data.hero,3)
	HERO.add_scrap(data.hero,15)
	PASS.earn(data.destroyer_pass,150)
	return result
