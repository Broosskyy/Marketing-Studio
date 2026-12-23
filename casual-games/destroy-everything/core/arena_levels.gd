extends RefCounted
# Arena stages: every arena (region 0..4) has stages 1..MAX_STAGE. A win opens the next stage.
# Each stage keeps its best star count (0..3):
#   1 star  = boss defeated
#   2 stars = boss defeated and the arena contract done
#   3 stars = both, and at least half HP left at the end
# Higher stages: enemies and the boss last longer, hit harder and come faster, and the stage pays more.
# From stage 3 on every stage has a rule of its own (twist). Stored in the save as
# "arena_levels": {"0": {"open": n, "stars": [..]}, ...}; cleaned on every load.

const MAX_STAGE := 20
const REGIONS := 6
# Enemy health, damage taken, spawn rate. Tuned with tools/career_bot.gd (docs/07_BALANCE.md).
# Values of the last stage; the way there rises fast at first and flattens towards the end.
const THREAT_TOP := 4.0
const HURT_TOP := 2.15
const SPAWN_TOP := 1.4
const TWIST_FROM := 3
const TWISTS := 7
const REWARD_STEP := 0.12

static func defaults() -> Dictionary:
	var levels := {}
	for region in range(REGIONS):
		levels[str(region)] = {"open": 1, "stars": []}
	return levels

static func clean(value: Variant) -> Dictionary:
	var levels := defaults()
	if not value is Dictionary:
		return levels
	for region in range(REGIONS):
		var entry: Variant = (value as Dictionary).get(str(region), {})
		if not entry is Dictionary:
			continue
		var open_raw: Variant = (entry as Dictionary).get("open", 1)
		var open := clampi(int(open_raw), 1, MAX_STAGE) if (open_raw is int or open_raw is float) and is_finite(float(open_raw)) else 1
		var stars: Array = []
		var raw_stars: Variant = (entry as Dictionary).get("stars", [])
		if raw_stars is Array:
			for i in range(mini((raw_stars as Array).size(), MAX_STAGE)):
				var star: Variant = raw_stars[i]
				stars.append(clampi(int(star), 0, 3) if (star is int or star is float) and is_finite(float(star)) else 0)
		# Saves from the time when an arena ended at stage 10: a finished last stage opens the next one.
		while open < MAX_STAGE and stars.size() >= open and int(stars[open - 1]) > 0:
			open += 1
		levels[str(region)] = {"open": open, "stars": stars}
	return levels

# 0 at stage 1, 1 at the last stage.
static func _way(stage: int) -> float:
	return float(clampi(stage, 1, MAX_STAGE) - 1) / float(MAX_STAGE - 1)

# Boss cores for a won stage: the higher, the more, so pushing on beats repeating stage 1.
static func cores(stage: int) -> int:
	return 1 + int(clampi(stage, 1, MAX_STAGE) / 6)

static func threat(stage: int) -> float:
	return 1.0 + (THREAT_TOP - 1.0) * pow(_way(stage), 0.9)

# Damage the player takes, as a factor.
static func hurt(stage: int) -> float:
	return 1.0 + (HURT_TOP - 1.0) * pow(_way(stage), 0.75)

# Time between two enemies, as a factor (smaller = more enemies).
static func spawn_factor(stage: int) -> float:
	return 1.0 / (1.0 + (SPAWN_TOP - 1.0) * _way(stage))

# Rule of a stage: -1 = none, otherwise a mutator of core/world_eater.gd. Fixed per arena and stage,
# so a lost stage can be planned for, and neighbouring stages never play the same.
static func twist(region: int, stage: int) -> int:
	return -1 if stage < TWIST_FROM else (region * 3 + stage - TWIST_FROM) % TWISTS

# Combat power (core/power.gd) with which a careful player wins this stage about three times out of four.
# Measured with tools/career_bot.gd; shown before the start, nothing is locked by it.
const POWER := [100,250,700,1100,1500,1800,2050,2300,2500,2700,2850,2950,3050,3150,3250,3350,3450,3550,3650,3750]
static func recommended(stage: int) -> int:
	return int(POWER[clampi(stage, 1, MAX_STAGE) - 1])

static func reward_factor(stage: int) -> float:
	return 1.0 + REWARD_STEP * float(clampi(stage, 1, MAX_STAGE) - 1)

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
	var key := str(clampi(region, 0, REGIONS - 1))
	var entry: Dictionary = levels.get(key, {"open": 1, "stars": []})
	stage = clampi(stage, 1, MAX_STAGE)
	var list: Array = entry.get("stars", [])
	while list.size() < stage:
		list.append(0)
	var improved := earned > int(list[stage - 1])
	list[stage - 1] = maxi(int(list[stage - 1]), earned)
	var opened := 0
	if earned > 0 and stage == int(entry.get("open", 1)) and stage < MAX_STAGE:
		entry.open = stage + 1
		opened = stage + 1
	entry.stars = list
	levels[key] = entry
	return {"stars": earned, "improved": improved, "opened": opened}
