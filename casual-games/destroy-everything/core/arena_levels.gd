extends RefCounted
# Arena stages: every arena (region 0..5) has stages 1..MAX_STAGE, the challenge modes 1..MODE_STAGES.
# After its last stage an arena goes on with master stages (21 = master 1): two rules at once, tougher every time.
# A win opens the next stage.
# Each stage keeps its best star count (0..3):
#   1 star  = boss defeated
#   2 stars = boss defeated and the arena contract done
#   3 stars = both, and at least half HP left at the end
# Higher stages: enemies and the boss last longer, hit harder and come faster, and the stage pays more.
# From stage 3 on every stage has a rule of its own (twist). Stored in the save as
# "arena_levels": {"0": {"open": n, "stars": [..]}, ...}; cleaned on every load.

const MAX_STAGE := 20
const LAST_STAGE := 120
const REGIONS := 6
# The challenge modes have stages too. They follow the arenas in the same table: row 6 = MODES[0] and so on.
const MODES := ["adventure","grand","hunt","dungeon","survival","defense"]
const ROWS := 12
const MODE_STAGES := 10
# Last stage of each mode: enemy health, damage taken, spawn rate (tools/career_bot.gd, docs/07_BALANCE.md).
const MODE_THREAT := [3.7,3.3,3.5,3.5,3.4,4.6]
const MODE_HURT := [1.95,1.75,1.8,1.8,1.85,2.4]
const MODE_SPAWN := [1.3,1.2,1.0,1.3,1.3,1.0]
const MODE_POWER := [100,900,1400,1800,2200,2550,2900,3200,3500,3750]
# Enemy health, damage taken, spawn rate. Tuned with tools/career_bot.gd (docs/07_BALANCE.md).
# Values of the last stage; the way there rises fast at first and flattens towards the end.
const THREAT_TOP := 4.0
const HURT_TOP := 2.15
const SPAWN_TOP := 1.4
const TWIST_FROM := 3
const TWISTS := 7
const REWARD_STEP := 0.12
# Added per master stage, as a share of stage 20 (tools/career_bot.gd, docs/07_BALANCE.md).
const MASTER_THREAT := 0.04
const MASTER_HURT := 0.02
const MASTER_POWER := 50
const MASTER_REWARD := 0.06

static func defaults() -> Dictionary:
	var levels := {}
	for region in range(ROWS):
		levels[str(region)] = {"open": 1, "stars": []}
	return levels

static func clean(value: Variant) -> Dictionary:
	var levels := defaults()
	if not value is Dictionary:
		return levels
	for region in range(ROWS):
		var entry: Variant = (value as Dictionary).get(str(region), {})
		if not entry is Dictionary:
			continue
		var open_raw: Variant = (entry as Dictionary).get("open", 1)
		var open := clampi(int(open_raw), 1, last(region)) if (open_raw is int or open_raw is float) and is_finite(float(open_raw)) else 1
		var stars: Array = []
		var raw_stars: Variant = (entry as Dictionary).get("stars", [])
		if raw_stars is Array:
			for i in range(mini((raw_stars as Array).size(), last(region))):
				var star: Variant = raw_stars[i]
				stars.append(clampi(int(star), 0, 3) if (star is int or star is float) and is_finite(float(star)) else 0)
		# Saves from the time when an arena ended at stage 10: a finished last stage opens the next one.
		while open < last(region) and stars.size() >= open and int(stars[open - 1]) > 0:
			open += 1
		# Master stages open one by one: each needs a won stage before it.
		while region < REGIONS and open > MAX_STAGE and (stars.size() < open - 1 or int(stars[open - 2]) == 0):
			open -= 1
		levels[str(region)] = {"open": open, "stars": stars}
	return levels

# 0 at stage 1, 1 at the last stage.
static func _way(stage: int) -> float:
	return float(clampi(stage, 1, MAX_STAGE) - 1) / float(MAX_STAGE - 1)

# Boss cores for a won stage: the higher, the more, so pushing on beats repeating stage 1.
static func cores(stage: int) -> int:
	return 1 + int(clampi(stage, 1, MAX_STAGE) / 6) + int(master(stage) / 4)

static func last(row: int) -> int:
	return MODE_STAGES if row >= REGIONS else LAST_STAGE

# Number of a master stage: 0 up to stage 20, 1 for stage 21 and so on.
static func master(stage: int) -> int:
	return clampi(stage, 1, LAST_STAGE) - MAX_STAGE if stage > MAX_STAGE else 0

# Master stages won in all arenas together.
static func masters_won(levels: Dictionary) -> int:
	var total := 0
	for region in range(REGIONS):
		var list: Array = (levels.get(str(region), {}) as Dictionary).get("stars", [])
		for i in range(MAX_STAGE, list.size()):
			total += int(int(list[i]) > 0)
	return total

# Challenge modes: factors for a row and stage, 1.0 at stage 1.
static func _mode_factor(tops: Array, row: int, stage: int, bend: float) -> float:
	return 1.0 + (float(tops[row - REGIONS]) - 1.0) * pow(float(clampi(stage, 1, MODE_STAGES) - 1) / float(MODE_STAGES - 1), bend)

static func mode_threat(row: int, stage: int) -> float:
	return _mode_factor(MODE_THREAT, row, stage, 1.0)

static func mode_hurt(row: int, stage: int) -> float:
	return _mode_factor(MODE_HURT, row, stage, 0.8)

static func mode_spawn(row: int, stage: int) -> float:
	return 1.0 / _mode_factor(MODE_SPAWN, row, stage, 1.0)

# Coins, XP, scrap, crystals and boss cores of a challenge mode.
static func mode_reward(stage: int) -> float:
	return 1.0 + 0.15 * float(clampi(stage, 1, MODE_STAGES) - 1)

# Challenge modes: won = 1 star, with a third left 2, with two thirds left 3 (health, or the core).
static func stars_left(won: bool, left: float) -> int:
	return 0 if not won else 3 if left >= 0.66 else 2 if left >= 0.33 else 1

static func threat(stage: int) -> float:
	return (1.0 + (THREAT_TOP - 1.0) * pow(_way(stage), 0.9)) * (1.0 + MASTER_THREAT * float(master(stage)))

# Damage the player takes, as a factor.
static func hurt(stage: int) -> float:
	return (1.0 + (HURT_TOP - 1.0) * pow(_way(stage), 0.75)) * (1.0 + MASTER_HURT * float(master(stage)))

# Time between two enemies, as a factor (smaller = more enemies).
static func spawn_factor(stage: int) -> float:
	return 1.0 / (1.0 + (SPAWN_TOP - 1.0) * _way(stage))

# Rule of a stage: -1 = none, otherwise a mutator of core/world_eater.gd. Fixed per arena and stage,
# so a lost stage can be planned for, and neighbouring stages never play the same.
static func twist(region: int, stage: int) -> int:
	return -1 if stage < TWIST_FROM or region >= REGIONS else (region * 3 + stage - TWIST_FROM) % TWISTS

# All rules of a stage: none, one, or two different ones on a master stage.
static func twists(region: int, stage: int) -> Array[int]:
	var first := twist(region, stage)
	var rules: Array[int] = []
	if first >= 0:
		rules.append(first)
		if master(stage) > 0:
			rules.append((first + 1 + (region + stage * 5) % (TWISTS - 1)) % TWISTS)
	return rules

# Combat power (core/power.gd) with which a careful player wins this stage about three times out of four.
# Measured with tools/career_bot.gd; shown before the start, nothing is locked by it.
const POWER := [100,250,700,1100,1500,1800,2050,2300,2500,2700,2850,2950,3050,3150,3250,3350,3450,3550,3650,3750]
static func recommended(stage: int, row: int = 0) -> int:
	return int(MODE_POWER[clampi(stage, 1, MODE_STAGES) - 1]) if row >= REGIONS else int(POWER[clampi(stage, 1, MAX_STAGE) - 1]) + MASTER_POWER * master(stage)

# How much rewards outside a run are worth to this player: like a win on the best stage won so far.
# Fixed amounts were half a win on day one and a fiftieth of one a few weeks later.
static func growth(levels: Variant) -> float:
	var best := 1
	if levels is Dictionary:
		for region in range(REGIONS):
			var entry: Variant = levels.get(str(region), {})
			if entry is Dictionary and entry.get("stars", []) is Array:
				var stars: Array = entry.stars if entry.has("stars") else []
				for i in range(stars.size()-1, best-1, -1):
					if int(stars[i]) > 0:
						best = i + 1
						break
	return reward_factor(best)

static func grown(coins: int, levels: Variant) -> int:
	# Round numbers read better: whole hundreds.
	return roundi(float(coins) * growth(levels) / 100.0) * 100

static func reward_factor(stage: int) -> float:
	return 1.0 + REWARD_STEP * float(clampi(stage, 1, MAX_STAGE) - 1) + MASTER_REWARD * float(master(stage))

static func stars_for(won: bool, contract_done: bool, hp_fraction: float) -> int:
	if not won:
		return 0
	if not contract_done:
		return 1
	return 3 if hp_fraction >= 0.5 else 2

static func open_stage(levels: Dictionary, region: int) -> int:
	return int((levels.get(str(region), {}) as Dictionary).get("open", 1))

static func stars(levels: Dictionary, region: int, stage: int) -> int:
	var list: Array = (levels.get(str(region), {}) as Dictionary).get("stars", [])
	return int(list[stage - 1]) if stage >= 1 and stage <= list.size() else 0

static func total_stars(levels: Dictionary, region: int) -> int:
	var total := 0
	for star in (levels.get(str(region), {}) as Dictionary).get("stars", []):
		total += int(star)
	return total

# Records a finished stage. Returns {"stars": earned, "improved": bool, "opened": next stage or 0}.
static func record(levels: Dictionary, region: int, stage: int, earned: int) -> Dictionary:
	var key := str(clampi(region, 0, ROWS - 1))
	var entry: Dictionary = levels.get(key, {"open": 1, "stars": []})
	stage = clampi(stage, 1, last(region))
	var list: Array = entry.get("stars", [])
	while list.size() < stage:
		list.append(0)
	var improved := earned > int(list[stage - 1])
	list[stage - 1] = maxi(int(list[stage - 1]), earned)
	var opened := 0
	if earned > 0 and stage == int(entry.get("open", 1)) and stage < last(region):
		entry.open = stage + 1
		opened = stage + 1
	entry.stars = list
	levels[key] = entry
	return {"stars": earned, "improved": improved, "opened": opened}
