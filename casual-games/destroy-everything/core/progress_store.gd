extends RefCounted

const Login = preload("res://core/login_calendar.gd")
const EaterRun = preload("res://core/world_eater.gd")
const Hero = preload("res://core/hero_progress.gd")
const Career = preload("res://core/eater_career.gd")
const DestroyerPass = preload("res://core/destroyer_pass.gd")
const Trophies = preload("res://core/trophies.gd")
const Cosmetics = preload("res://core/cosmetics.gd")
const WeeklyEvent = preload("res://core/weekly_event.gd")
const ArenaLevels = preload("res://core/arena_levels.gd")
const TowerDefense = preload("res://core/tower_defense.gd")
const City = preload("res://core/city_fight.gd")

# Per-title storage; no accounts or network. A backup survives a failed write.
const PATH = "user://progress.json"
const BACKUP = "user://progress.backup.json"
const TEMP = "user://progress.tmp"
const CORRUPT = "user://progress.corrupt.json"
const MAX_COINS = 1000000000000
# Save format. Bump only together with a step in migrate(); never drop old data.
const SAVE_VERSION = 1
const FUTURE = "user://progress.future.json"

static func defaults() -> Dictionary:
	return {"version": SAVE_VERSION, "coins": 0, "classic_coins": 0, "power": 1, "auto": 0, "stage": 1,
		"broken": 0, "look_speed": 1, "best_combo": 0, "rush_best": 0, "rush_wins": 0, "daily_rush_day":-1, "daily_rush_claimed":false, "daily_rush_best":0, "daily_rush_lifetime_best":0, "daily_rush_wins":0, "boss_rush_best": 0, "boss_rush_wins": 0, "eater_best": 0, "eater_wins": 0, "eater_workshop": [0,0,0,0,0], "eater_endless_best": 0, "eater_endless_score": 0, "eater_daily_day": 0, "eater_daily_best": 0, "eater_daily_score": 0, "eater_expedition_best": 0, "eater_expedition_wins": 0, "eater_grand_best":0, "eater_grand_wins":0, "eater_hunt_best":0, "eater_hunt_wins":0, "eater_dungeon_best":0, "eater_dungeon_wins":0, "eater_dungeon_floors":0, "survival_best":0,"survival_wins":0,"survival_boss_best":0,"defense_best":0,"defense_wins":0,"defense_wave_best":0,"defense_endless_best":0,"effects": true, "sound": true, "music": true, "vibration": true, "ui_size": 0, "music_volume": 80, "sound_volume": 100,
		"prestige": 0, "last_seen": 0, "board_state": {}, "drone_paused": false, "language": "en", "collection": {}, "daily_day": -1, "daily_counts": [0, 0, 0], "daily_claimed": [false, false, false], "weekly": weekly_defaults(), "online": {"pending":[],"done":[]}, "hero": Hero.defaults(), "destroyer_pass": DestroyerPass.defaults(), "eater_career": Career.defaults(), "career_claimed":0, "login": Login.defaults(), "tips_seen":0, "weekly_boss": {"week":-1,"best":0,"tiers":0}, "event": {"week":-1,"progress":0,"claimed":0}, "top_runs": [], "unlocks_seen": [], "arena_levels": ArenaLevels.defaults(), "eater_master": 0, "tower_defense": TowerDefense.defaults(), "city": City.clean({}), "cosmetics": Cosmetics.defaults(), "trophies": {}}

static func _read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	# JSON.new().parse() reports a damaged file through its return value instead of an engine error.
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK:
		return {}
	var parsed: Variant = json.data
	if not parsed is Dictionary:
		return {}
	var version: Variant = parsed.get("version", 0)
	if not (version is int or version is float) or int(version) < 1:
		return {}
	if int(version) > SAVE_VERSION:
		# Written by a newer build: keep an untouched copy so a downgrade can never destroy it.
		if not FileAccess.file_exists(FUTURE):
			DirAccess.copy_absolute(ProjectSettings.globalize_path(path), ProjectSettings.globalize_path(FUTURE))
		return {}
	parsed = migrate(parsed)
	var data = defaults()
	for key in ["coins", "power", "auto", "stage", "broken", "best_combo", "prestige", "last_seen", "rush_best", "rush_wins", "daily_rush_best", "daily_rush_lifetime_best", "daily_rush_wins", "boss_rush_best", "boss_rush_wins", "eater_best", "eater_wins", "eater_expedition_best", "eater_expedition_wins", "eater_grand_best", "eater_grand_wins", "eater_hunt_best", "eater_hunt_wins", "eater_dungeon_best", "eater_dungeon_wins", "eater_dungeon_floors", "eater_endless_best", "eater_endless_score", "eater_daily_day", "eater_daily_best", "eater_daily_score","survival_best","survival_wins","survival_boss_best","defense_best","defense_wins","defense_wave_best","defense_endless_best"]:
		var value: Variant = parsed.get(key, data[key])
		if value is int or value is float:
			if is_finite(float(value)):
				data[key] = int(clampf(float(value), 0.0, float(MAX_COINS)))
	data.survival_boss_best=clampi(int(data.survival_boss_best),0,3)
	data.defense_wave_best=clampi(int(data.defense_wave_best),0,EaterRun.DEFENSE_WAVES)
	data.defense_endless_best=clampi(int(data.defense_endless_best),0,1000)
	# Classic has its own wallet (idle loop with exponential numbers). Saves from before the split
	# start it with a copy of their coins, so nobody loses Classic progress or meta coins.
	var classic_value: Variant = parsed.get("classic_coins", parsed.get("coins", 0))
	data.classic_coins = int(clampf(float(classic_value), 0.0, float(MAX_COINS))) if (classic_value is int or classic_value is float) and is_finite(float(classic_value)) else 0
	var workshop: Variant = parsed.get("eater_workshop", [])
	data.eater_workshop = [0,0,0,0,0]
	if workshop is Array:
		for i in range(mini(5,workshop.size())):
			if workshop[i] is int or workshop[i] is float:
				data.eater_workshop[i] = clampi(int(workshop[i]),0,10)
	var master: Variant = parsed.get("eater_master", 0)
	data.eater_master = clampi(int(master),0,EaterRun.MASTER_MAX) if (master is int or master is float) and is_finite(float(master)) else 0
	data.power = clampi(data.power, 1, 200)
	data.auto = clampi(data.auto, 0, 100)
	data.stage = clampi(data.stage, 1, 1000)
	data.prestige = clampi(data.prestige, 0, 100)
	data.effects = parsed.get("effects", true) == true
	# How fast the view turns in the 3D arena: 0 slow, 1 normal, 2 fast. Old saves do not have it.
	var look_speed: Variant = parsed.get("look_speed", 1)
	data.look_speed = clampi(int(look_speed), 0, 2) if (look_speed is int or look_speed is float) and is_finite(float(look_speed)) else 1
	data.sound = parsed.get("sound", true) == true
	data.vibration = parsed.get("vibration", true) == true
	for volume_key in ["music_volume","sound_volume"]:
		var volume = parsed.get(volume_key, data[volume_key])
		data[volume_key] = clampi(int(volume), 0, 100) if volume is float or volume is int else int(data[volume_key])
	var ui_size = parsed.get("ui_size", 0)
	data.ui_size = clampi(int(ui_size), 0, 2) if ui_size is float or ui_size is int else 0
	data.music = parsed.get("music", true) == true
	data.language = "de" if parsed.get("language", "en") == "de" else "en"
	var collection: Variant = parsed.get("collection", {})
	if collection is Dictionary:
		for key in collection:
			var id := String(key)
			var count: Variant = collection[key]
			if id.is_valid_int() and int(id) >= 0 and int(id) < 46 and (count is int or count is float) and is_finite(float(count)):
				data.collection[id] = int(clampf(float(count), 0.0, float(MAX_COINS)))
	var day: Variant = parsed.get("daily_day", -1)
	if (day is int or day is float) and is_finite(float(day)):
		data.daily_day = int(clampf(float(day), -1.0, 100000000.0))
	var counts: Variant = parsed.get("daily_counts", [])
	var claimed: Variant = parsed.get("daily_claimed", [])
	if counts is Array and counts.size() == 3:
		for i in range(3):
			if (counts[i] is int or counts[i] is float) and is_finite(float(counts[i])):
				data.daily_counts[i] = clampi(int(clampf(float(counts[i]),0.0,1000000.0)), 0, Daily.goal(int(data.daily_day), i))
	if claimed is Array and claimed.size() == 3:
		for i in range(3):
			data.daily_claimed[i] = claimed[i] == true and daily_done(data, i)
	var rush_day: Variant = parsed.get("daily_rush_day",-1)
	if (rush_day is int or rush_day is float) and is_finite(float(rush_day)):
		data.daily_rush_day = int(clampf(float(rush_day),-1.0,100000000.0))
	data.daily_rush_claimed = data.daily_rush_day>=0 and parsed.get("daily_rush_claimed",false)==true
	data.drone_paused = parsed.get("drone_paused", false) == true
	data.board_state = clean_board(parsed.get("board_state", {}), int(data.stage))
	data.weekly = clean_weekly(parsed.get("weekly", {}))
	data.eater_career = Career.clean(parsed.get("eater_career",{}))
	data.hero = Hero.clean(parsed.get("hero", {}))
	data.destroyer_pass = DestroyerPass.clean(parsed.get("destroyer_pass", {}))
	data.career_claimed = clean_career_claimed(parsed.get("career_claimed",0))
	data.login = Login.clean(parsed.get("login",{}))
	data.weekly_boss = EaterRun.weekly_boss_clean(parsed.get("weekly_boss",{}))
	data.event = WeeklyEvent.clean(parsed.get("event",{}))
	data.top_runs = clean_top_runs(parsed.get("top_runs",[]))
	data.arena_levels = ArenaLevels.clean(parsed.get("arena_levels",{}))
	data.tower_defense = TowerDefense.clean(parsed.get("tower_defense",{}))
	data.city = City.clean(parsed.get("city",{}))
	data.cosmetics = Cosmetics.clean(parsed.get("cosmetics"),data)
	data.trophies = Trophies.clean(parsed.get("trophies"),data.eater_career)
	data.online = clean_online(parsed.get("online"))
	if parsed.has("unlocks_seen"):
		data.unlocks_seen = clean_unlocks_seen(parsed.get("unlocks_seen",[]))
	else:
		# Saves from before the NEW marker: areas already open count as seen, so an update shows no NEW wall.
		var Unlocks = load("res://core/unlocks.gd")
		var seen: Array = []
		for feature in SEEN_FEATURES:
			if Unlocks.feature_unlocked(data,feature):
				seen.append(feature)
		data.unlocks_seen = seen
	var tips: Variant = parsed.get("tips_seen",0)
	data.tips_seen = int(clampf(float(tips),0.0,1023.0)) if (tips is int or tips is float) and is_finite(float(tips)) else 0
	return data

# A save written by a newer build than this one.
static func is_newer(raw: Dictionary) -> bool:
	var version: Variant = raw.get("version",0)
	return (version is int or version is float) and int(version)>SAVE_VERSION

# Upgrades an older save one version at a time. Each step only adds or renames
# fields; unknown keys are kept so nothing written by the player is lost.
static func migrate(raw: Dictionary, target: int = SAVE_VERSION, steps: Dictionary = {}) -> Dictionary:
	var result := raw.duplicate(true)
	var from := int(result.get("version", 1))
	while from < target:
		if steps.has(from):
			result = (steps[from] as Callable).call(result)
		elif not MIGRATIONS.has(from):
			# Missing step: refuse (load_state then falls back to the backup) instead of guessing.
			return {}
		else:
			result = load("res://core/progress_store.gd").call(MIGRATIONS[from], result)
		from += 1
		result["version"] = from
	return result

# version -> static function name that upgrades to version+1, e.g. {1: "_migrate_1_to_2"}
const MIGRATIONS := {}

# Keep the initial campaign and the seasonal workshop intact. Endgame rotates
# through the five permanent worlds, starting with the original cosmic map.
static func world_for_stage(stage: int) -> int:
	if stage <= 30:
		return clampi(int((stage - 1) / 5), 0, 5)
	if stage<=80:
		return legacy_endgame_world(stage)
	return [6,7,4,0,1,2,3][int((stage-81)/5)%7]

static func legacy_endgame_world(stage: int) -> int:
	return (4 + int((stage-31)/5))%5

static func circuit_length(stage: int) -> int:
	return 35 if stage>80 else 25

static func circuit_step(stage: int) -> int:
	return 1+(stage-81)%35 if stage>80 else 1+(stage-31)%25

static func circuit_number(stage: int) -> int:
	return 0 if stage<=30 else 3+int((stage-81)/35) if stage>80 else 1+int((stage-31)/25)

static func circuit_reward(stage: int) -> Dictionary:
	if stage<=30 or circuit_step(stage)!=circuit_length(stage):
		return {}
	var circuit := circuit_number(stage)
	return {"coins":5000 * circuit, "crystals":3 * circuit, "scrap":10 * circuit, "chests":1}

static func clean_board(raw: Variant, stage: int) -> Dictionary:
	if not raw is Dictionary or raw.get("stage", -1) != stage:
		return {}
	var cells: Variant = raw.get("hp", [])
	if not cells is Array or cells.size() != 20:
		return {}
	var health: Array[int] = []
	var living := 0
	for value in cells:
		if not (value is int or value is float) or not is_finite(float(value)) or float(value) != floor(float(value)) or value < 0 or value > 2000:
			return {}
		health.append(int(value))
		if value > 0:
			living += 1
	if living == 0:
		return {}
	var charge: Variant = raw.get("charge", 0)
	if not (charge is int or charge is float) or not is_finite(float(charge)):
		charge = 0
	var expected := world_for_stage(stage)
	# Old saves after stage 30 always used world 4. Finish that board first.
	var world: Variant = raw.get("world", 4 if stage > 30 else expected)
	if not (world is int or world is float) or not is_finite(float(world)) or float(world) != floor(float(world)):
		return {}
	if int(world) != expected and not (stage>30 and int(world) in [4,legacy_endgame_world(stage)]):
		return {}
	return {"stage":stage, "hp":health, "charge":clampi(int(charge),0,12), "world":int(world)}

static func load_state() -> Dictionary:
	var data = _read(PATH)
	if data.is_empty():
		data = _read(BACKUP)
	if data.is_empty():
		# New player: start in the phone's language. Saved games keep the language chosen in Settings.
		data = defaults()
		data.language = device_language()
	return data

# "de" on German-language devices, otherwise "en" (the two languages of the game).
static func device_language(locale: String = OS.get_locale_language()) -> String:
	return "de" if locale.to_lower().begins_with("de") else "en"

static func save_state(data: Dictionary) -> bool:
	var file = FileAccess.open(TEMP, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(data))
	file.flush()
	var error = file.get_error()
	file.close()
	if error != OK:
		return false
	var target = ProjectSettings.globalize_path(PATH)
	var backup = ProjectSettings.globalize_path(BACKUP)
	var temp = ProjectSettings.globalize_path(TEMP)
	if FileAccess.file_exists(PATH):
		if not _read(PATH).is_empty():
			if DirAccess.copy_absolute(target, backup) != OK:
				return false
		elif not FileAccess.file_exists(CORRUPT):
			# Unreadable save: keep the damaged file once instead of overwriting it, so it
			# can still be inspected or rescued by hand.
			DirAccess.copy_absolute(target, ProjectSettings.globalize_path(CORRUPT))
	return DirAccess.rename_absolute(temp, target) == OK

# Pure calculation: at most 8 hours, no credit for clock rollback or old saves.
static func offline_reward(data: Dictionary, now: int) -> int:
	var previous := int(data.get("last_seen", 0))
	if previous <= 0 or now <= previous or int(data.get("auto", 0)) <= 0 or data.get("drone_paused", false) == true:
		return 0
	var seconds := mini(28800, now - previous)
	return mini(MAX_COINS, int(seconds / 10) * int(data.auto) * int(data.stage) * (1 + int(data.get("prestige", 0))))

# Quote up to the requested number of affordable upgrades without changing the save.
# A request of zero means buy the maximum affordable amount.
static func upgrade_quote(data: Dictionary, drone: bool, requested: int) -> Dictionary:
	var level := int(data.auto if drone else data.power)
	var cap := 100 if drone else 200
	var budget := maxi(0, int(data.classic_coins))
	var limit := cap - level if requested == 0 else mini(cap - level, maxi(0, requested))
	var count := 0
	var cost := 0
	for i in range(limit):
		var step := level + i + (1 if drone else 0)
		var price := (100 if drone else 25) * step * step
		if price > budget - cost:
			break
		cost += price
		count += 1
	return {"count":count, "cost":cost}

static func buy_upgrades(data: Dictionary, drone: bool, requested: int) -> Dictionary:
	var quote := upgrade_quote(data, drone, requested)
	if int(quote.count) > 0:
		data.classic_coins -= int(quote.cost)
		var key := "auto" if drone else "power"
		data[key] = int(data[key]) + int(quote.count)
	return quote

static func prestige_requirement(data: Dictionary) -> int:
	return 25 + int(data.get("prestige", 0)) * 5

static func prestige_reset(data: Dictionary) -> bool:
	if int(data.get("prestige", 0)) >= 100 or int(data.stage) < prestige_requirement(data):
		return false
	data.prestige = int(data.get("prestige", 0)) + 1
	data.stage = 1
	data.power = 1
	data.auto = 0
	data.classic_coins = 0
	data.board_state = {}
	return true

const Daily = preload("res://core/daily_missions.gd")

static func daily_done(data: Dictionary, id: int) -> bool:
	return int(data.daily_counts[id]) >= Daily.goal(int(data.daily_day), id)

# What a mission pays right now, as shown on its card.
static func daily_reward(data: Dictionary, id: int) -> Dictionary:
	var reward := {"coins":ArenaLevels.grown(Daily.COINS[id], data.get("arena_levels", {}))}
	if Daily.CRYSTALS[id] > 0:
		reward["crystals"] = Daily.CRYSTALS[id]
	if Daily.SCRAP[id] > 0:
		reward["scrap"] = Daily.SCRAP[id]
	return reward

static func weekly_coins(data: Dictionary, id: int) -> int:
	return ArenaLevels.grown(WEEKLY_COINS[id], data.get("arena_levels", {}))

static func weekly_bonus_coins(data: Dictionary) -> int:
	return ArenaLevels.grown(10000, data.get("arena_levels", {}))

static func daily_sync(data: Dictionary, day: int) -> bool:
	if day <= int(data.daily_day):
		return false
	data.daily_day = day
	data.daily_counts = [0, 0, 0]
	data.daily_claimed = [false, false, false]
	return true

static func daily_record(data: Dictionary, id: int, day: int) -> void:
	if id < 0 or id >= 3 or day < int(data.daily_day):
		return
	daily_sync(data, day)
	Daily.add(data.daily_counts, int(data.daily_day), {["smash","stages","specials"][id]:1})
	weekly_record(data, id, day)

static func daily_claim(data: Dictionary, id: int, day: int) -> int:
	if id < 0 or id >= 3 or day < int(data.daily_day):
		return 0
	daily_sync(data, day)
	if data.daily_claimed[id] or not daily_done(data, id):
		return 0
	data.daily_claimed[id] = true
	var before := int(data.coins)
	var reward := daily_reward(data, id)
	data.coins = mini(MAX_COINS, before + int(reward.coins))
	Hero.add_crystals(data.hero, int(reward.get("crystals", 0)))
	Hero.add_scrap(data.hero, int(reward.get("scrap", 0)))
	return int(data.coins) - before

# Monday 00:00 UTC. Unix epoch day zero was Thursday.
const WEEKLY_GOALS = [250, 15, 20, 3, 5, 2]
const WEEKLY_COINS = [2500, 4000, 3000, 5000, 7500, 6000]
const WEEKLY_CRYSTALS = [1, 2, 1, 3, 4, 3]

static func weekly_defaults() -> Dictionary:
	return {"week":-1, "counts":[0,0,0,0,0,0], "claimed":[false,false,false,false,false,false], "bonus_claimed":false}

static func clean_weekly(raw: Variant) -> Dictionary:
	var state := weekly_defaults()
	if not raw is Dictionary:
		return state
	var week: Variant = raw.get("week", -1)
	if not (week is int or week is float) or not is_finite(float(week)) or week < 0 or week > 100000000 or float(week) != floor(float(week)):
		return state
	state.week = int(week)
	var counts: Variant = raw.get("counts", [])
	var claimed: Variant = raw.get("claimed", [])
	if counts is Array and counts.size() in [4,WEEKLY_GOALS.size()]:
		for i in range(counts.size()):
			var value: Variant = counts[i]
			if (value is int or value is float) and is_finite(float(value)):
				state.counts[i] = int(clampf(float(value), 0.0, float(WEEKLY_GOALS[i])))
	if claimed is Array and claimed.size() in [4,WEEKLY_GOALS.size()]:
		for i in range(claimed.size()):
			state.claimed[i] = claimed[i] == true and int(state.counts[i]) >= WEEKLY_GOALS[i]
	state.bonus_claimed = raw.get("bonus_claimed",false)==true and not state.claimed.has(false)
	return state

# Personal leaderboard: the player's own 10 best World Eater runs (mode, score, day). Real runs only.
const TOP_RUNS := 10
static func clean_top_runs(raw: Variant) -> Array:
	var runs: Array = []
	if not raw is Array:
		return runs
	for entry in raw:
		if not entry is Dictionary:
			continue
		var values := []
		for key in ["mode","score","day"]:
			var v: Variant = entry.get(key,null)
			values.append(int(v) if (v is int or v is float) and is_finite(float(v)) else -1)
		if values[0]<0 or (values[0]>14 and values[0]!=16) or values[1]<=0 or values[2]<0:
			continue
		runs.append({"mode":values[0],"score":mini(values[1],1000000000),"day":values[2]})
	runs.sort_custom(func(a, b): return int(a.score)>int(b.score))
	return runs.slice(0,TOP_RUNS)

static func record_top_run(data: Dictionary, mode: int, score: int, day: int) -> int:
	if score<=0 or mode<0 or (mode>14 and mode!=16):
		return -1
	var runs: Array = clean_top_runs(data.get("top_runs",[]))
	runs.append({"mode":mode,"score":score,"day":maxi(0,day)})
	runs.sort_custom(func(a, b): return int(a.score)>int(b.score))
	runs = runs.slice(0,TOP_RUNS)
	data.top_runs = runs
	for i in range(runs.size()):
		if int(runs[i].score)==score and int(runs[i].mode)==mode:
			return i
	return -1

static func week_for_day(day: int) -> int:
	return -1 if day < 0 else int((day + 3) / 7)

static func weekly_sync(data: Dictionary, day: int) -> bool:
	var week := week_for_day(day)
	if week <= int(data.weekly.week):
		return false
	data.weekly = weekly_defaults()
	data.weekly.week = week
	return true

static func weekly_record(data: Dictionary, id: int, day: int, amount: int = 1) -> void:
	if id < 0 or id >= WEEKLY_GOALS.size() or day < 0 or week_for_day(day) < int(data.weekly.week):
		return
	weekly_sync(data, day)
	data.weekly.counts[id] = mini(WEEKLY_GOALS[id], int(data.weekly.counts[id]) + clampi(amount,0,WEEKLY_GOALS[id]))

static func weekly_claim(data: Dictionary, id: int, day: int) -> Dictionary:
	if id < 0 or id >= WEEKLY_GOALS.size() or day < 0 or week_for_day(day) < int(data.weekly.week):
		return {}
	weekly_sync(data, day)
	if data.weekly.claimed[id] or int(data.weekly.counts[id]) < WEEKLY_GOALS[id]:
		return {}
	data.weekly.claimed[id] = true
	var before := int(data.coins)
	data.coins = mini(MAX_COINS, before + weekly_coins(data, id))
	Hero.add_crystals(data.hero, WEEKLY_CRYSTALS[id])
	Hero.earn(data.hero, 100, true)
	DestroyerPass.earn(data.destroyer_pass, 100)
	return {"coins":int(data.coins) - before, "crystals":WEEKLY_CRYSTALS[id], "xp":100, "chests":1, "pass_xp":100}

# A settled World Eater run contributes its real destruction total, once.
# Cleared arenas count as stages and Overdrives as special attacks, so every daily and
# weekly mission can be finished in the core mode.
static func record_eater_missions(data: Dictionary, day: int, destroyed: int, won: bool, stages: int = 0, specials: int = 0, more: Dictionary = {}) -> void:
	if day<0 or day<int(data.daily_day) or week_for_day(day)<int(data.weekly.week):
		return
	daily_sync(data,day)
	var amounts := more.duplicate()
	amounts.merge({"smash":destroyed,"stages":stages,"specials":specials},true)
	Daily.add(data.daily_counts,int(data.daily_day),amounts)
	weekly_record(data,0,day,destroyed)
	if stages>0:
		weekly_record(data,1,day,stages)
	if specials>0:
		weekly_record(data,2,day,specials)
	if won:
		weekly_record(data,4,day)

static func weekly_bonus_ready(data: Dictionary) -> bool:
	return not data.weekly.bonus_claimed and not data.weekly.claimed.has(false)

static func weekly_bonus_claim(data: Dictionary,day: int) -> bool:
	if day<0 or week_for_day(day)<int(data.weekly.week):
		return false
	weekly_sync(data,day)
	if not weekly_bonus_ready(data):
		return false
	data.weekly.bonus_claimed = true
	data.coins = mini(MAX_COINS,int(data.coins)+weekly_bonus_coins(data))
	Hero.add_scrap(data.hero,40)
	Hero.add_crystals(data.hero,5)
	Hero.earn(data.hero,250,true)
	DestroyerPass.earn(data.destroyer_pass,150)
	return true

# Permanent achievements use existing lifetime statistics; no daily reset.
# Pass XP of a career goal and of a kit medal (times bronze 1, silver 2, gold 3).
const CAREER_PASS_XP := 25
const MASTERY_PASS_XP := 30
const CAREER_GOALS = [1000,10000,100,5,10,10,10,25,3,10,20,3,20,36,46,5,15,30,7,3,7,3,5,20, 4,6,8, 5,25,100, 1,5,20, 1,1,5, 10,20,10, 1,3,7, 25,100,500, 10,50,150, 1,15,60]
const CAREER_COINS = [2500,10000,5000,10000,5000,7500,7500,5000,15000,10000,25000,25000,5000,15000,30000,10000,30000,60000,15000,25000,50000,15000,40000,100000, 5000,15000,40000, 5000,20000,60000, 10000,25000,75000, 15000,30000,80000, 10000,40000,25000, 15000,40000,100000, 10000,30000,80000, 15000,40000,120000, 25000,80000,250000]
const CAREER_CRYSTALS = [1,3,2,3,2,3,3,2,5,4,8,5,2,5,10,3,7,12,4,6,12,4,8,15, 2,4,8, 2,5,12, 3,6,12, 4,8,15, 3,8,5, 4,8,15, 3,6,12, 4,8,20, 5,15,40]
const CAREER_SCRAP = [10,30,15,30,15,20,20,15,40,30,60,50,20,40,80,20,50,100,30,50,100,30,75,150, 15,40,100, 15,50,120, 20,60,150, 30,80,200, 20,80,50, 30,80,200, 20,60,150, 40,100,300, 50,150,400]

static func clean_career_claimed(raw: Variant) -> int:
	if not (raw is int or raw is float) or not is_finite(float(raw)):
		return 0
	return int(clampf(float(raw),0.0,float((1<<CAREER_GOALS.size())-1)))

static func career_values(data: Dictionary) -> Array[int]:
	var medals := 0
	for region in data.eater_career.regions:
		medals += Career.medal_count(region)
	var mythic := 0
	for owned in data.hero.owned:
		mythic += int((int(owned)&16)!=0)
	var collected := 0
	for id in range(46):
		collected += int(int(data.collection.get(str(id),0))>0)
	var hardcore := 0
	var nightmare := 0
	for region in data.eater_career.regions:
		hardcore += int(region.get("hardcore_wins",0))
		nightmare += int(region.get("nightmare_wins",0))
	var best_level := 0
	var stars := 0
	var five_star := 0
	for kit in range(Career.KIT_COUNT):
		best_level = maxi(best_level,Career.kit_level(data.eater_career,kit))
		stars += Career.kit_stars(data.eater_career,kit)
		five_star += int(Career.kit_stars(data.eater_career,kit)>=Career.MAX_STARS)
	var sockets := 0
	for slot in range(3):
		sockets += Hero.socket_level(data.hero,slot)
	var values: Array[int] = [int(data.broken),int(data.broken),int(data.hero.best_stage),int(data.prestige),int(data.rush_wins),int(data.boss_rush_wins),int(data.eater_career.bosses),int(data.eater_career.stations),int(data.eater_expedition_wins)+int(data.eater_grand_wins),medals,medals,mythic,collected,collected,collected,int(data.daily_rush_wins),int(data.daily_rush_wins),int(data.daily_rush_wins),Career.kit_count(data.eater_career,"kit_runs"),Career.kit_count(data.eater_career,"kit_wins"),Career.kit_count(data.eater_career,"kit_wins"),int(data.survival_boss_best),int(data.survival_wins),int(data.survival_wins)]
	var chain := int(data.eater_career.get("best_chain",0))
	var blitz := int(data.eater_career.get("blitz",0))
	var hunts := int(data.get("eater_hunt_wins",0))
	var masters := ArenaLevels.masters_won(data.get("arena_levels",{}))
	var cores := int(data.eater_career.get("cores_total",0))
	values.append_array([chain,chain,chain, blitz,blitz,blitz, hunts,hunts,hunts, hardcore,nightmare,nightmare, best_level,best_level,stars, five_star,five_star,five_star, cores,cores,cores, sockets,sockets,sockets, masters,masters,masters])
	return values

static func career_claimed(data: Dictionary,id: int) -> bool:
	return id>=0 and id<CAREER_GOALS.size() and (int(data.get("career_claimed",0))&(1<<id))!=0

static func career_available(data: Dictionary) -> int:
	var values := career_values(data)
	var count := 0
	for id in range(CAREER_GOALS.size()):
		if not career_claimed(data,id) and values[id]>=CAREER_GOALS[id]:
			count += 1
	return count

static func claim_career(data: Dictionary,id: int) -> bool:
	if id<0 or id>=CAREER_GOALS.size() or career_claimed(data,id):
		return false
	if career_values(data)[id]<CAREER_GOALS[id]:
		return false
	data.career_claimed = int(data.get("career_claimed",0)) | (1<<id)
	data.coins = mini(MAX_COINS,int(data.coins)+CAREER_COINS[id])
	Hero.add_crystals(data.hero,CAREER_CRYSTALS[id])
	Hero.add_scrap(data.hero,CAREER_SCRAP[id])
	Hero.earn(data.hero,150,true)
	DestroyerPass.earn(data.destroyer_pass,CAREER_PASS_XP)
	return true

# Shared reward center. Use the same claim routines as the individual panels.
static func daily_available(data: Dictionary,day: int) -> int:
	if int(data.daily_day)!=day:
		return 0
	var count := 0
	for i in range(Daily.COUNT):
		count += int(not data.daily_claimed[i] and daily_done(data,i))
	return count

static func weekly_available(data: Dictionary,day: int) -> int:
	if int(data.weekly.week)!=week_for_day(day):
		return 0
	var count := 0
	var complete := true
	for i in range(WEEKLY_GOALS.size()):
		count += int(not data.weekly.claimed[i] and int(data.weekly.counts[i])>=WEEKLY_GOALS[i])
		complete = complete and int(data.weekly.counts[i])>=WEEKLY_GOALS[i]
	return count+int(complete and not data.weekly.bonus_claimed)

static func claim_kit_mastery(data: Dictionary,kit: int,tier: int) -> bool:
	if not Career.mastery_claim(data.eater_career,kit,tier):
		return false
	data.coins = mini(MAX_COINS,int(data.coins)+Career.MASTERY_COINS[tier])
	Hero.add_crystals(data.hero,Career.MASTERY_CRYSTALS[tier])
	Hero.add_scrap(data.hero,Career.MASTERY_SCRAP[tier])
	Hero.earn(data.hero,100*(tier+1),true)
	DestroyerPass.earn(data.destroyer_pass,MASTERY_PASS_XP*(tier+1))
	return true

static func reward_counts(data: Dictionary,day: int) -> Array[int]:
	return [daily_available(data,day),weekly_available(data,day),career_available(data),DestroyerPass.claimable_count(data.destroyer_pass),Career.mastery_available(data.eater_career)]

static func claim_all_rewards(data: Dictionary,day: int) -> Dictionary:
	var before := {"coins":int(data.coins),"crystals":int(data.hero.crystals),"scrap":int(data.hero.scrap),"chests":int(data.hero.chests),"xp":int(data.hero.xp)}
	var count := 0
	if day==int(data.daily_day):
		for id in range(Daily.COUNT):
			if not data.daily_claimed[id] and daily_done(data,id):
				daily_claim(data,id,day)
				DestroyerPass.earn(data.destroyer_pass,40)
				count += 1
	if week_for_day(day)==int(data.weekly.week):
		for id in range(WEEKLY_GOALS.size()):
			if not weekly_claim(data,id,day).is_empty():
				count += 1
		if weekly_bonus_claim(data,day):
			count += 1
	for id in range(CAREER_GOALS.size()):
		count += int(claim_career(data,id))
	for kit in range(Career.KIT_COUNT):
		for tier in range(Career.MASTERY_GOALS.size()):
			count += int(claim_kit_mastery(data,kit,tier))
	count += int(DestroyerPass.claim_all(data).count)
	return {"count":count,"coins":int(data.coins)-int(before.coins),"crystals":int(data.hero.crystals)-int(before.crystals),"scrap":int(data.hero.scrap)-int(before.scrap),"chests":int(data.hero.chests)-int(before.chests),"xp":int(data.hero.xp)-int(before.xp)}


# Gifts from the online inbox: "pending" was asked for but not yet added, "done" was added to this save.
# Both are saved together with the coins, so a lost answer or a crash neither loses nor doubles a gift.
const GIFT_MEMORY := 300
static func clean_online(raw: Variant) -> Dictionary:
	var result := {"pending":[],"done":[]}
	if raw is Dictionary:
		for key in result:
			var ids: Variant = raw.get(key,[])
			if ids is Array:
				for id in ids:
					if (id is int or id is float) and is_finite(float(id)) and float(id)>=1.0 and float(id)<9007199254740992.0 and int(id) not in result[key]:
						result[key].append(int(id))
			result[key] = result[key].slice(-GIFT_MEMORY if key=="done" else -20)
	return result

# Adds the content of a gift exactly once. False when this save already has it.
static func add_gift(data: Dictionary, id: int, reward: Dictionary) -> bool:
	data.online.pending.erase(id)
	if id in data.online.done:
		return false
	data.online.done.append(id)
	data.online.done = data.online.done.slice(-GIFT_MEMORY)
	# The limits are the server's limits for one gift (online/store.py).
	data.coins = mini(MAX_COINS,int(data.coins)+clampi(int(reward.get("coins",0)),0,100000))
	Hero.add_crystals(data.hero,clampi(int(reward.get("crystals",0)),0,500))
	Hero.add_scrap(data.hero,clampi(int(reward.get("scrap",0)),0,1000))
	return true

# Menu features the player has already opened once (for the gold "NEW" marker).
const SEEN_FEATURES := ["hero","shop","collection","pass","records","minigames"]
static func clean_unlocks_seen(value: Variant) -> Array:
	var seen: Array = []
	if value is Array:
		for entry in value:
			if entry is String and entry in SEEN_FEATURES and not entry in seen:
				seen.append(entry)
	return seen
