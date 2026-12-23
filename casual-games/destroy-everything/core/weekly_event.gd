extends RefCounted
# Event of the week: offline, rotates with the calendar week (same week numbers as the weekly
# missions). One goal per event, counted from real settled World Eater runs; the featured mode
# counts double once the player has it unlocked. Three reward tiers, nothing paid, nothing random.

const Hero = preload("res://core/hero_progress.gd")
const DestroyerPass = preload("res://core/destroyer_pass.gd")
const Unlocks = preload("res://core/unlocks.gd")
const ArenaLevels = preload("res://core/arena_levels.gd")

const MAX_COINS := 1000000000000
# id, goal (what is counted), target, featured World Eater mode index.
const EVENTS := [
	{"id":"scrap_festival", "stat":"destroyed", "target":600, "mode":0},
	{"id":"tower_week", "stat":"kills", "target":250, "mode":13},
	{"id":"boss_week", "stat":"bosses", "target":8, "mode":10},
	{"id":"elite_week", "stat":"elites", "target":12, "mode":11}]
const TIER_SHARE := [0.34, 0.67, 1.0]
const TIER_COINS := [4000, 8000, 15000]
const TIER_CRYSTALS := [3, 5, 10]
const TIER_SCRAP := [10, 20, 30]

static func defaults() -> Dictionary:
	return {"week":-1, "progress":0, "claimed":0}

static func week_for_day(day: int) -> int:
	return -1 if day < 0 else int((day + 3) / 7)

static func for_week(week: int) -> Dictionary:
	return EVENTS[posmod(week, EVENTS.size())]

static func current(day: int) -> Dictionary:
	return for_week(week_for_day(day))

static func days_left(day: int) -> int:
	# Weeks start on the day where (day+3) is a multiple of 7.
	return 7 - posmod(day + 3, 7)

static func tier_goal(event: Dictionary, tier: int) -> int:
	return maxi(1, ceili(float(event.target) * float(TIER_SHARE[clampi(tier, 0, 2)])))

static func clean(raw: Variant) -> Dictionary:
	var state := defaults()
	if not raw is Dictionary:
		return state
	var week: Variant = raw.get("week", -1)
	if not (week is int or week is float) or not is_finite(float(week)) or float(week) < 0.0 or float(week) > 100000000.0:
		return state
	state.week = int(week)
	var event := for_week(state.week)
	var progress: Variant = raw.get("progress", 0)
	if (progress is int or progress is float) and is_finite(float(progress)):
		state.progress = int(clampf(float(progress), 0.0, float(event.target)))
	var claimed: Variant = raw.get("claimed", 0)
	if (claimed is int or claimed is float) and is_finite(float(claimed)):
		var mask := int(clampf(float(claimed), 0.0, 7.0))
		# A tier can only be claimed once its goal is reached.
		for tier in range(3):
			if (mask & (1 << tier)) != 0 and int(state.progress) < tier_goal(event, tier):
				mask &= ~(1 << tier)
		state.claimed = mask
	return state

# Moves the state to this week. Returns false for a day before the stored week (clock set back).
static func sync(data: Dictionary, day: int) -> bool:
	var week := week_for_day(day)
	if week < 0:
		return false
	var state: Dictionary = data.get("event", defaults())
	if week < int(state.get("week", -1)):
		return false
	if week > int(state.get("week", -1)):
		data.event = defaults()
		data.event.week = week
	return true

# summary: {"mode":int, "destroyed":int, "kills":int, "bosses":int, "elites":int}
static func record(data: Dictionary, day: int, summary: Dictionary) -> int:
	if not sync(data, day):
		return 0
	var event := current(day)
	var amount := maxi(0, int(summary.get(String(event.stat), 0)))
	if amount > 0 and int(summary.get("mode", -1)) == int(event.mode) and Unlocks.mode_unlocked(data, int(event.mode)):
		amount *= 2
	var before := int(data.event.progress)
	data.event.progress = mini(int(event.target), before + amount)
	return int(data.event.progress) - before

static func tier_ready(data: Dictionary, day: int, tier: int) -> bool:
	if tier < 0 or tier > 2 or week_for_day(day) != int(data.get("event", {}).get("week", -1)):
		return false
	return (int(data.event.claimed) & (1 << tier)) == 0 and int(data.event.progress) >= tier_goal(current(day), tier)

static func ready_count(data: Dictionary, day: int) -> int:
	var count := 0
	for tier in range(3):
		count += int(tier_ready(data, day, tier))
	return count

static func tier_coins(data: Dictionary, tier: int) -> int:
	return ArenaLevels.grown(TIER_COINS[tier], data.get("arena_levels", {}))

static func claim(data: Dictionary, day: int, tier: int) -> Dictionary:
	if not tier_ready(data, day, tier):
		return {}
	data.event.claimed = int(data.event.claimed) | (1 << tier)
	var before := int(data.coins)
	data.coins = mini(MAX_COINS, before + tier_coins(data, tier))
	Hero.add_crystals(data.hero, int(TIER_CRYSTALS[tier]))
	Hero.add_scrap(data.hero, int(TIER_SCRAP[tier]))
	Hero.earn(data.hero, 0, tier == 2)
	DestroyerPass.earn(data.destroyer_pass, 60)
	return {"coins":int(data.coins) - before, "crystals":int(TIER_CRYSTALS[tier]), "scrap":int(TIER_SCRAP[tier]), "chests":1 if tier == 2 else 0, "pass_xp":60}
