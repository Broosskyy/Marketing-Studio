extends RefCounted

# Fixed arena simulation. Every run starts equal; permanent rewards settle once.
const Hero = preload("res://core/hero_progress.gd")
const Skills = preload("res://core/skills.gd")
const Career = preload("res://core/eater_career.gd")
const Pass = preload("res://core/destroyer_pass.gd")
const ArenaLevels = preload("res://core/arena_levels.gd")
const Trophies = preload("res://core/trophies.gd")
const MAP = Vector2(1800, 1300)
const HARBOR_MAP = Vector2(2400,1700)
const FROST_MAP = Vector2(2200,1600)
const MAGMA_MAP = Vector2(2600,1800)
const NEON_MAP = Vector2(2400,1700)
# Region 5, Neon City: laser grids pulse on and off (the vent hazard), the Glitch Tyrant fires
# crossing laser beams. Picker index NEON_MODE; Endless cycles all six regions.
const NEON_REGION := 5
const REGION_COUNT := 6
var map_size := MAP
var cargo_destroyed := 0
var extracted := false
const LIMIT = 90.0
# Pacing: the boss arrives after the player has seen forms and upgrades.
const BOSS_TIME = 55.0
const BOSS_TIME_CONTRACT = 38.0
# Boss Hunt: all five bosses in a row, each arena opens straight into its boss.
const BOSS_HUNT_TIME = 6.0
# Boss toughness on top of the per-region base. Calibrated with tools/balance_bot.gd so a fight lasts
# long enough to show the phase patterns (docs/07_BALANCE.md); before this, bosses fell in ~3 s.
const BOSS_VITALITY := 5.0
var boss_hunt := false
# Dungeon: five floors that get harder; after each floor the player picks one of three relics.
var dungeon := false
var relics: Array[int] = []
var relic_offer: Array[int] = []
# Weekly boss: one huge boss per week (same for everyone, offline). Damage dealt unlocks three reward tiers once per week.
var weekly_boss := false
var weekly_week := 0
# Adventure: a small branching world map. Row r holds 1-3 nodes; from column c you may go to
# columns c-1..c+1 of the next row. Each node is an arena (region) plus a stop effect.
const ADVENTURE_ROWS := 4
const NODE_KINDS := ["fight","elite","rest","forge","treasure"]
var adventure := false
var adventure_map: Array = []
var adventure_row := 0
var adventure_col := 0
const SURVIVAL_LIMIT = 180.0
const SURVIVAL_BOSS_TIMES = [45.0,90.0,135.0]
# Defense (tower defense): hold the reactor core in the map centre for five waves. Kills pay parts,
# parts build and upgrade turrets on four pads around the core.
const DEFENSE_WAVES := 5
const DEFENSE_FIRST_WAVE := 3.0
const DEFENSE_WAVE_GAP := 24.0
const DEFENSE_LIMIT := 150.0
const DEFENSE_CORE_HP := 100.0
const DEFENSE_CORE_RADIUS := 46.0
const DEFENSE_PAD_RADIUS := 58.0
const DEFENSE_PAD_OFFSET := 170.0
const DEFENSE_BUILD_TIME := 0.9
const DEFENSE_COSTS := [5,8,12]
const DEFENSE_START_PARTS := 5
const DEFENSE_MAX_PROPS := 36
const DEFENSE_ENDLESS_LIMIT := 600.0
const DEFENSE_MAX_WAVE_UNITS := 40
const DEFENSE_CANNON := 0
const DEFENSE_TESLA := 1
var defense := false
var defense_endless := false
var defense_core := Vector2.ZERO
var defense_core_hp := DEFENSE_CORE_HP
var defense_wave := 0
var defense_queue: Array[int] = []
var defense_spawn_cd := 0.0
var defense_parts := 0
var defense_pads: Array[Dictionary] = []
var defense_focus := -1
var defense_leaks := 0
var defense_turret_shots := 0
var survival := false
var survival_wave := 1
var survival_bosses := 0
const MAX_ACTORS = 100
const PROP_RESERVE := 22
var rng := RandomNumberGenerator.new()
var pos := MAP * 0.5
var mass := 0
var hp := 100.0
var elapsed := 0.0
var score := 0
var destroyed := 0
# What this run smashed, by trophy; carried on through every arena of an expedition.
var tally := {}
var trophies_applied := false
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
var boss_phase := 1
var boss_pattern := 0
var boss_cycle := 0
# Final-phase attacks so far; every third one is a charge, so phase 3 opens with its signature attack.
var boss_final_attacks := 0
var boss_origin := Vector2.ZERO
var boss_health := 0.0
var boss_max_health := 850.0
var region := 0
var expedition := false
var expedition_pending := false
var expedition_clears := 0
var expedition_length := 3
var expedition_time := 0.0
var expedition_elites := 0
var expedition_stations := 0
var expedition_destroyed := 0
# Endless: sectors chain forever. Each sector cycles the six regions, the map grows,
# threats scale up and the player keeps growing past the normal size cap.
var endless := false
var endless_depth := 0
# Daily endless: same seed for everyone that day, no workshop bonuses, so scores compare fairly.
var endless_daily := false
var daily_day := 0
var pending_scale := 1.0
var threat := 1.0
# Arena stage (1..20) for a plain arena run; 0 = not a stage run (expeditions, modes).
var arena_stage := 0
var stage_hurt := 1.0
# Stage (1..10) of a challenge mode, its row in core/arena_levels.gd, and how much tougher enemies are.
var mode_stage := 0
var mode_row := -1
var level_threat := 1.0
var stage_spawn := 1.0
# Boss Hunt is the endgame gauntlet: each later boss is tougher (balance bot, docs/07_BALANCE.md).
const HUNT_THREAT := [1.0,1.3,1.6,1.9,2.2]
var loadout := 0
var loadout_applied := false
var expert := false
# Danger on top of Expert: 1 Hardcore (no revive, tougher enemies), 2 Nightmare (even tougher, faster bosses).
const DANGER_HEALTH := [1.0,1.25,1.6]
const DANGER_SPAWN := [1.0,0.85,0.72]
const DANGER_REWARD := [1.3,1.6,2.0]
# Incoming damage on Expert (index = danger); tuned with the balance bot (docs/07_BALANCE.md).
const DANGER_HURT := [1.15,1.25,1.4]
var danger := 0
# Hero abilities unlock at hero level ABILITY_LEVEL, one per kit:
# 0 Second Wind (once per run, heal 35 at low HP), 1 Quickstep (dash cooldown -30%),
# 2 Iron Hide (-15% damage taken), 3 Overclock (orbit/rocket damage +40%),
# 4 Blast Expert (explosive props +40% radius and damage), 5 Fast Pulse (pulse cooldown -25%),
# 6 Phase Shift (no damage for 0.6 s after a dash).
const ABILITY_LEVEL := 10
var ability := -1
# Endless mutators from sector 2 on: 0 Powder Keg, 1 Storm Cells, 2 Giants, 3 Frenzy.
const MUTATOR_COUNT := 4
# Only as the rule of an arena stage: 4 Elite Hunt, 5 Meteor Rain, 6 Turbo.
const ELITE_HUNT := 4
const METEOR_RAIN := 5
const TURBO := 6
var mutator := -1
# Second rule of a master stage.
var mutator_two := -1
var rain_cd := 0.0
var second_wind_used := false
var phase_left := 0.0
var repair_used := 0
var repair_pads: Array[Vector2] = []
var vent_centers: Array[Vector2] = []
var vent_clock := 0.0
var vent_damage_cd := 0.0
var beam_angle := 0.0
const VENT_RADIUS = 88.0
# Minimum gap between the spawn point and the edge of any vent.
const SPAWN_CLEARANCE := 120.0
const STATION_RADIUS = 68.0
const STATION_HOLD = 2.0
var stations: Array[Dictionary] = []
var station_focus := -1
var station_contested := false
var stations_captured := 0
var vent_shutdown := 0.0
var cargo_jam := 0.0
const ELITE_LIMIT = 2
var elite_spawned := 0
var elite_kills := 0
var elite_next := 28.0
# Wave-1 enemy types: 6 bomber, 7 swarm, 8 carrier (loot drone), 9 runner
const NEW_ENEMY_FROM := 18.0
const OVERLORD_HEALTH := 1.25

# Endless: every third sector (3, 6, 9 …) the Overlord takes the boss slot.
static func is_overlord_sector(is_endless: bool, depth: int) -> bool:
	return is_endless and depth%3==2
var carrier_spawned := false
var carriers_caught := 0
# Materials: what a prop is made of decides what happens when it breaks.
# Props hit by another prop's material effect are "chained"; a chain that keeps
# going pays a growing bonus. Chains never touch bosses, vaults or buildings' hp beyond the blast.
enum PropMaterial { PLAIN, EXPLOSIVE, ELECTRIC, HEAVY, FRAGILE }
const CHAIN_WINDOW := 1.2
# Blitz challenges: short random side goals during a run. Optional, never punish:
# expiring just starts a cooldown. Kinds: 0 smash objects, 1 chain x3, 2 defeat enemies, 3 take no damage.
const BLITZ_FIRST := 20.0
const BLITZ_GAP := 22.0
const BLITZ_TIME := [15.0,14.0,15.0,12.0]
const BLITZ_GOALS := [12,3,4,1]
var blitz_kind := -1
var blitz_left := 0.0
var blitz_next := BLITZ_FIRST
var blitz_base := 0
var blitz_last_hp := 100.0
var blitz_done := 0
var blitz_chain := 0
var chain_length := 0
var chain_time := 0.0
var best_chain := 0
var chains_triggered := 0
var overlord := false
const REGION_NAMES = ["Scrapyard","Reactor Complex","Cargo Harbor","Frost Foundry","Magma Forge","Neon City"]
var contract := 0
var contract_done := false
var vault_spawned := false
var vault_opened := false
var vault_until := 0.0
var dash_hits: Array[Dictionary] = []
var shots: Array[Dictionary] = []
var combo := 0
var combo_time := 0.0
var form := 0
var energy := 0
const OVERDRIVE_TIME := 6.0
var overdrive_left := 0.0
var overdrives_used := 0
var orbit_blades := false
var rocket_launcher := false
const FUSION_ARC = 1
const FUSION_SIEGE = 2
const FUSION_CYCLONE = 4
const FUSION_HALO = 8
const FUSION_THUNDER = 16
const FUSION_ORBITAL = 32
var fusions := 0
var pulse_evolved := false
var dash_evolved := false
var orbit_cd := 0.0
var rocket_cd := 0.0
var event_type := 0
var event_started := false
var event_left := 0.0
# Events 2 and 3 (no new art): Power Surge = +50% damage, Bounty = +120 score per enemy kill.
const EVENT_COUNT := 4
var event_surge := 0.0
var event_bounties := 0
var meteor_cd := 0.0
var meteors: Array[Dictionary] = []
const FORM_THRESHOLDS = [20,50,90]
const CONTRACT_GOALS = [3,20,8,3,3]
var choosing := false
var next_upgrade := 12
var offers: Array[int] = []
var running := false
var won := false
var boss_spawned := false
var settled := false
# One second chance per run (offered after an opt-in rewarded ad; declining loses nothing).
var revive_available := true
var revive_offer := false
# Permanent workshop levels bought with coins between runs.
const WORKSHOP_NAMES = ["Weapon core • +5% damage", "Servo motors • +3% speed", "Reactor core • +8 start energy", "Salvage scanner • +6% coins", "Armor plating • hits hurt 2.5% less"]
const WORKSHOP_NAMES_DE = ["Waffenkern • +5% Schaden", "Servomotoren • +3% Tempo", "Reaktorkern • +8 Startenergie", "Bergungsscanner • +6% Münzen", "Panzerung • Treffer tun 2,5% weniger weh"]
const WORKSHOP_MAX = 10
const WORKSHOP_LINES := 5
const WORKSHOP_GUARD := 0.025
var workshop_guard := 0.0
var coin_bonus := 0.0
# Equipment in World Eater: weapon adds damage, armor reduces damage taken, amulet adds coins.
const GEAR_DAMAGE_PER_POINT := 0.2
const GEAR_GUARD_CAP := 0.25
const GEAR_COIN_CAP := 0.60
var gear_applied := false
var gear_guard := 0.0
var workshop_applied := false
# Hero-level skills (core/skills.gd). Own random numbers, so arenas stay the same with or without them.
var skills: Array[int] = [0,0,0,0,0,0,0]
var skills_applied := false
var skill_rng := RandomNumberGenerator.new()
var aux_bonus := 0.0
var shield_cd := 0.0
var shield_left := 0.0
var drone_cd := 0.0
var meteor_skill_cd := 0.0
var skill_blasts: Array[Vector2] = []
var actors: Array[Dictionary] = []
var events: Array[Dictionary] = []
const UPGRADES = ["Plasma spread", "Chain lightning", "Heavy rounds", "Repair +40 HP", "Turbo engine", "Pulse recharge"]

func start(seed_value: int, region_id: int = 0) -> void:
	rng.seed = seed_value
	skill_rng.seed = seed_value+7919
	skills = [0,0,0,0,0,0,0]
	skills_applied = false
	aux_bonus = 0.0
	shield_cd = 0.0
	shield_left = 0.0
	drone_cd = 0.0
	meteor_skill_cd = 6.0
	skill_blasts.clear()
	region = clampi(region_id,0,REGION_COUNT-1)
	map_size = (NEON_MAP if region==5 else MAGMA_MAP if region==4 else FROST_MAP if region==3 else HARBOR_MAP if region==2 else MAP)*pending_scale
	cargo_destroyed = 0
	extracted = false
	survival = false
	survival_wave = 1
	survival_bosses = 0
	defense = false
	defense_endless = false
	defense_core_hp = DEFENSE_CORE_HP
	defense_wave = 0
	defense_queue.clear()
	defense_spawn_cd = 0.0
	defense_parts = 0
	defense_pads.clear()
	defense_focus = -1
	defense_leaks = 0
	defense_turret_shots = 0
	expedition = false
	boss_hunt = false
	dungeon = false
	relics = []
	relic_offer = []
	weekly_boss = false
	adventure = false
	expedition_pending = false
	expedition_clears = 0
	overdrives_used = 0
	expedition_length = 3
	expedition_time = 0.0
	expedition_elites = 0
	expedition_stations = 0
	expedition_destroyed = 0
	endless = false
	endless_daily = false
	endless_depth = 0
	threat = 1.0
	arena_stage = 0
	stage_hurt = 1.0
	stage_spawn = 1.0
	mode_stage = 0
	mode_row = -1
	level_threat = 1.0
	loadout = 0
	loadout_applied = false
	revive_available = true
	revive_offer = false
	coin_bonus = 0.0
	gear_applied = false
	gear_guard = 0.0
	workshop_guard = 0.0
	workshop_applied = false
	expert = false
	danger = 0
	ability = -1
	mutator = -1
	mutator_two = -1
	rain_cd = 0.0
	second_wind_used = false
	phase_left = 0.0
	repair_used = 0
	repair_pads.clear()
	vent_centers.clear()
	vent_clock = 0.0
	vent_damage_cd = 0.0
	station_focus = -1
	station_contested = false
	stations_captured = 0
	vent_shutdown = 0.0
	cargo_jam = 0.0
	elite_spawned = 0
	elite_kills = 0
	elite_next = 28.0
	carrier_spawned = false
	carriers_caught = 0
	chain_length = 0
	chain_time = 0.0
	best_chain = 0
	blitz_kind = -1
	blitz_left = 0.0
	blitz_next = BLITZ_FIRST
	blitz_done = 0
	chains_triggered = 0
	overlord = false
	stations.clear()
	var station_sites: Array[Vector2] = []
	match region:
		0: station_sites.assign([Vector2(420,650),Vector2(1380,650)])
		1: station_sites.assign([Vector2(550,360),Vector2(1250,940)])
		2: station_sites.assign([Vector2(850,420),Vector2(1550,1280)])
		3: station_sites.assign([Vector2(500,400),Vector2(1700,400),Vector2(1100,1320)])
		4: station_sites.assign([Vector2(420,420),Vector2(2180,420),Vector2(1300,1450)])
		5: station_sites.assign([Vector2(450,420),Vector2(1950,420),Vector2(1200,1350)])
	for site in station_sites:
		stations.append({"p":site,"progress":0.0,"used":false})
	beam_angle = 0.0
	pos = map_size * 0.5
	mass = 0
	hp = 100.0
	elapsed = 0.0
	score = 0
	destroyed = 0
	tally = {}
	trophies_applied = false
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
	boss_phase = 1
	boss_pattern = 0
	boss_cycle = 0
	boss_final_attacks = 0
	boss_origin = Vector2.ZERO
	boss_health = 0.0
	boss_max_health = 850.0
	contract = rng.randi_range(0,2) if region==0 else rng.randi_range(0,3) if region in [1,5] else 3 if region in [3,4] else 4
	contract_done = false
	vault_spawned = false
	vault_opened = false
	vault_until = 0.0
	dash_hits.clear()
	shots.clear()
	combo = 0
	combo_time = 0.0
	form = 0
	energy = 0
	overdrive_left = 0.0
	orbit_blades = false
	rocket_launcher = false
	fusions = 0
	pulse_evolved = false
	dash_evolved = false
	orbit_cd = 0.0
	rocket_cd = 0.0
	event_type = rng.randi_range(0,EVENT_COUNT-1)
	event_surge = 0.0
	event_bounties = 0
	event_started = false
	event_left = 0.0
	meteor_cd = 0.0
	meteors.clear()
	choosing = false
	next_upgrade = 12
	offers.clear()
	running = true
	won = false
	boss_spawned = false
	settled = false
	actors.clear()
	events.clear()
	# Props leave PROP_RESERVE actor slots free for landmarks, trucks, starter objects and enemies
	# (larger endless maps used to fill all 100 slots: no buildings, no enemy spawns). On scaled
	# endless maps props grow with the map instead of thinning out.
	var prop_count := mini(roundi((74 if region==5 else 76 if region==4 else 78 if region==3 else 72 if region==2 else 60)*pending_scale*pending_scale), MAX_ACTORS-PROP_RESERVE)
	for i in range(prop_count):
		var at := Vector2(rng.randf_range(70, map_size.x - 70), rng.randf_range(70, map_size.y - 70))
		if at.distance_to(pos) < 120:
			at.x = 100
		var size := rng.randf_range(13, 37)*pending_scale
		add_actor(at, size, size * 1.4, 0, i % 12)
	# Larger structures form landmarks, rather than a uniform scattering of icons.
	for i in range(9 if region==5 else 10 if region==4 else 9 if region==3 else 8 if region==2 else 6):
		var landmark := Vector2(280 + (i % 3) * 620, 250 + int(i / 3) * 800) if region==0 else Vector2(350+float(i%2)*1100,220+float(int(i/2))*430)
		if region==2:
			landmark = Vector2(300+float(i%4)*600,260+float(int(i/4))*1180)
		elif region==3:
			landmark = Vector2(350+float(i%3)*750,260+float(int(i/3))*540)
		elif region==4:
			landmark = Vector2(300+float(i%5)*500,230+float(int(i/5))*1340)
		elif region==5:
			landmark = Vector2(400+float(i%3)*800,300+float(int(i/3))*560)
		add_actor(landmark,58.0+float(i%3)*7.0,115.0+float(i%3)*35.0+(110.0 if region==5 else 100.0 if region==4 else 80.0 if region==3 else 55.0 if region==2 else 35.0 if region==1 else 0.0),3,i%3)
	if region==1:
		repair_pads.assign([Vector2(650,210),Vector2(1150,1090),Vector2(900,825)])
		vent_centers.assign([Vector2(900,300),Vector2(520,650),Vector2(1280,650),Vector2(900,1000)])
	if region==3:
		repair_pads.assign([Vector2(220,800),Vector2(1980,800),Vector2(1100,1450)])
		vent_centers.assign([Vector2(550,800),Vector2(1650,800),Vector2(1100,330),Vector2(1100,1250),Vector2(820,1060)])
	if region==4:
		repair_pads.assign([Vector2(240,900),Vector2(2360,900),Vector2(1300,1650)])
		vent_centers.assign([Vector2(650,520),Vector2(1300,520),Vector2(1950,520),Vector2(650,1250),Vector2(1300,1250),Vector2(1950,1250)])
	if region==5:
		repair_pads.assign([Vector2(240,850),Vector2(2160,850),Vector2(1200,1560)])
		vent_centers.assign([Vector2(800,600),Vector2(1600,600),Vector2(800,1150),Vector2(1600,1150),Vector2(1200,300)])
	if region==2:
		for i in range(4):
			add_actor(Vector2(400+float(i%2)*1400,580+float(int(i/2))*540),34.0,115.0,6,i%2)
	# Endless sectors use larger maps: hazards, pads and landmarks are laid out for scale 1, so
	# stretch them with the map. Then keep every vent clear of the spawn point.
	if pending_scale!=1.0:
		for i in range(vent_centers.size()):
			vent_centers[i] = vent_centers[i]*pending_scale
		for i in range(repair_pads.size()):
			repair_pads[i] = repair_pads[i]*pending_scale
		for a in actors:
			if int(a.kind) in [3,6]:
				a.p = Vector2(a.p)*pending_scale
	for i in range(vent_centers.size()):
		var offset: Vector2 = vent_centers[i]-pos
		if offset.length()<VENT_RADIUS+SPAWN_CLEARANCE:
			vent_centers[i] = pos+(offset.normalized() if offset.length()>1.0 else Vector2.RIGHT)*(VENT_RADIUS+SPAWN_CLEARANCE)
	# Starter objects nearby: immediate active destruction.
	for i in range(5):
		add_actor(pos + Vector2.from_angle(float(i) * TAU / 5.0) * 100, 14, 14, 0, i)

func apply_expert(profile: Dictionary) -> bool:
	if not running or elapsed>0.0 or expedition or expert or not Career.expert_unlocked(profile,region):
		return false
	expert = true
	return true

func apply_danger(level: int, profile: Dictionary) -> bool:
	if not expert or elapsed>0.0 or level<1 or level>2 or level>Career.danger_unlocked(profile,region):
		return false
	danger = level
	revive_available = false
	return true

func apply_loadout(id: int, profile: Dictionary) -> bool:
	if not running or elapsed>0.0 or loadout_applied or not Career.unlocked(profile,id):
		return false
	loadout = id
	loadout_applied = true
	# Hero level and stars; not in Daily Endless, where everyone plays the same conditions.
	if not endless_daily:
		if Career.kit_level(profile,id)>=ABILITY_LEVEL:
			ability = id
		var power := Career.hero_power(profile,id)
		damage += float(power.damage)
		speed += float(power.speed)
	match id:
		1:
			speed += 40.0
			damage -= 3.0
		2:
			damage += 10.0
			speed -= 35.0
		3:
			orbit_blades = true
			damage -= 5.0
		4:
			rocket_launcher = true
			speed -= 30.0
			damage -= 3.0
		5:
			pulse_evolved = true
			damage -= 4.0
		6:
			dash_evolved = true
			speed += 20.0
			damage -= 6.0
	return true

func start_survival(seed_value: int) -> void:
	start(seed_value,0)
	survival = true

func time_limit() -> float:
	return WEEKLY_BOSS_LIMIT if weekly_boss else SURVIVAL_LIMIT if survival else (DEFENSE_ENDLESS_LIMIT if defense_endless else DEFENSE_LIMIT) if defense else LIMIT

func start_defense(seed_value: int, endless_waves: bool = false) -> void:
	start(seed_value,0)
	defense = true
	defense_endless = endless_waves
	stations.clear()
	defense_core = map_size*0.5
	defense_core_hp = DEFENSE_CORE_HP
	defense_parts = DEFENSE_START_PARTS
	pos = defense_core+Vector2(0,110)
	# Two cannon pads (strong single shots) and two tesla pads (weaker arcs that hit up to 3).
	var corners := [Vector2(-1,-1),Vector2(1,-1),Vector2(-1,1),Vector2(1,1)]
	for i in range(corners.size()):
		defense_pads.append({"p":defense_core+corners[i]*DEFENSE_PAD_OFFSET,"level":0,"progress":0.0,"cd":0.0,"type":DEFENSE_TESLA if i in [1,2] else DEFENSE_CANNON})
	# Clear the base and thin out props so every wave fits in the actor budget.
	var props := 0
	for i in range(actors.size()-1,-1,-1):
		var a: Dictionary = actors[i]
		if int(a.kind)!=0:
			continue
		if Vector2(a.p).distance_to(defense_core)<DEFENSE_PAD_OFFSET*1.75:
			actors.remove_at(i)
			continue
		props += 1
		if props>DEFENSE_MAX_PROPS:
			actors.remove_at(i)
	# A few starter objects next to the player, outside the core.
	for i in range(4):
		add_actor(pos+Vector2(-90.0+60.0*float(i),70.0),14,14,0,i)

static func defense_wave_time(wave_index: int) -> float:
	return DEFENSE_FIRST_WAVE+float(wave_index)*DEFENSE_WAVE_GAP

# Enemy list of a wave (1-based): 0 grunt, 2 heavy, 7 swarmer, 4 brute.
static func defense_wave_units(wave: int) -> Array[int]:
	var units: Array[int] = []
	var count := mini(DEFENSE_MAX_WAVE_UNITS,8+4*wave)
	for i in range(count):
		if wave>=3 and i%5==4:
			units.append(7)
		elif wave>=2 and i%3==2:
			units.append(2)
		else:
			units.append(0)
	# Brutes every 5th wave (5 in wave 5, then 2 more each time: endless keeps escalating).
	if wave>=DEFENSE_WAVES and wave%DEFENSE_WAVES==0:
		for i in range(3+2*int(wave/DEFENSE_WAVES)):
			units.append(4)
	return units

func defense_waves_held() -> int:
	if won and not defense_endless:
		return DEFENSE_WAVES
	# A wave counts as held once the next one has started (or the run ended after the last one spawned).
	return maxi(0,defense_wave-1)

func defense_pad_cost(index: int) -> int:
	if index<0 or index>=defense_pads.size():
		return 0
	var level := int(defense_pads[index].level)
	return int(DEFENSE_COSTS[level]) if level<DEFENSE_COSTS.size() else 0

func defense_turret_range(level: int) -> float:
	return 230.0+30.0*float(level)

func defense_enemies_left() -> int:
	var left := defense_queue.size()
	for a in actors:
		if bool(a.get("td",false)) and float(a.hp)>0.0:
			left += 1
	return left

func _defense_spawn(subtype: int) -> void:
	var side := rng.randi_range(0,3)
	var at := Vector2(rng.randf_range(80,map_size.x-80),60) if side==0 else Vector2(rng.randf_range(80,map_size.x-80),map_size.y-60) if side==1 else Vector2(60,rng.randf_range(80,map_size.y-80)) if side==2 else Vector2(map_size.x-60,rng.randf_range(80,map_size.y-80))
	var scale := 1.0+0.32*float(maxi(0,defense_wave-1))
	if defense_endless and defense_wave>DEFENSE_WAVES:
		# Endless gets steeper past wave 5 so every run ends in a real last stand.
		scale *= pow(1.15,float(defense_wave-DEFENSE_WAVES))
	var health := (380.0 if subtype==4 else enemy_health(subtype)*scale)*level_threat
	var before := actors.size()
	add_actor(at,36.0 if subtype==4 else enemy_extent(subtype),health,1,subtype)
	if actors.size()>before:
		actors[-1].td = true

func _defense_tick(dt: float) -> void:
	if (defense_endless or defense_wave<DEFENSE_WAVES) and elapsed>=defense_wave_time(defense_wave):
		defense_wave += 1
		defense_queue.append_array(defense_wave_units(defense_wave))
		defense_spawn_cd = 0.0
		if defense_wave>1:
			hp = minf(100.0,hp+10.0)
		_event(defense_core,140.0,5,Vector2.ZERO,"defense_wave")
	defense_spawn_cd -= dt
	if not defense_queue.is_empty() and defense_spawn_cd<=0.0 and actors.size()<MAX_ACTORS-1:
		_defense_spawn(defense_queue.pop_front())
		defense_spawn_cd = 0.38
	# Pads: stand on one to build or upgrade its turret.
	defense_focus = -1
	for i in range(defense_pads.size()):
		var pad: Dictionary = defense_pads[i]
		var level := int(pad.level)
		if pos.distance_to(pad.p)<=DEFENSE_PAD_RADIUS and level<DEFENSE_COSTS.size():
			defense_focus = i
			var cost := int(DEFENSE_COSTS[level])
			if defense_parts>=cost:
				pad.progress = float(pad.progress)+dt
				if float(pad.progress)+0.00001>=DEFENSE_BUILD_TIME:
					defense_parts -= cost
					pad.level = level+1
					pad.progress = 0.0
					score += 150*(level+1)
					_event(pad.p,90.0,5,Vector2.ZERO,"turret_built")
			else:
				pad.progress = 0.0
		else:
			pad.progress = maxf(0.0,float(pad.progress)-dt*2.0)
	# Turrets fire at the closest invader in range.
	for pad in defense_pads:
		var level := int(pad.level)
		if level<=0:
			continue
		pad.cd = float(pad.cd)-dt
		if float(pad.cd)>0.0:
			continue
		var tesla := int(pad.get("type",DEFENSE_CANNON))==DEFENSE_TESLA
		var reach := defense_turret_range(level)-(40.0 if tesla else 0.0)
		var in_range: Array[Dictionary] = []
		for a in actors:
			if int(a.kind)==1 and float(a.hp)>0.0 and Vector2(pad.p).distance_to(a.p)<reach:
				in_range.append(a)
		if in_range.is_empty():
			continue
		var origin: Vector2 = pad.p
		in_range.sort_custom(func(x, y): return origin.distance_squared_to(x.p)<origin.distance_squared_to(y.p))
		var targets := in_range.slice(0,3 if tesla else 1)
		var hit := (8.0+9.0*float(level))*(0.55 if tesla else 1.0)
		var from := origin
		for target in targets:
			target.hp = float(target.hp)-hit
			_event(target.p,hit,7)
			if tesla:
				_event(target.p,30.0,4,from,"thunder")
				from = target.p
			else:
				_event(target.p,24.0,0,origin,"turret")
		defense_turret_shots += 1
		pad.cd = 0.62-0.08*float(level)
	if defense_core_hp<=0.0:
		won = false
		running = false
	elif not defense_endless and defense_wave>=DEFENSE_WAVES and defense_enemies_left()==0:
		won = hp>0.0
		running = false

func _defense_enemy_tick(a: Dictionary, dt: float) -> void:
	var subtype := int(a.art)
	a.attack = maxf(0.0,float(a.attack)-dt)
	var to_player: Vector2 = pos-Vector2(a.p)
	if to_player.length()<radius+float(a.r) and float(a.attack)<=0.0 and dash_time<=0:
		hp = maxf(0.0,hp-(13.0 if subtype in [2,4] else 5.0 if subtype==7 else 7.0))
		a.attack = 0.95
		_event(pos,radius*2.0,3)
	var to_core: Vector2 = defense_core-Vector2(a.p)
	if to_core.length()<DEFENSE_CORE_RADIUS+float(a.r)*0.6:
		defense_core_hp = maxf(0.0,defense_core_hp-(30.0 if subtype==4 else 14.0 if subtype==2 else 5.0 if subtype==7 else 8.0)*stage_hurt)
		defense_leaks += 1
		a.hp = 0.0
		a.breached = true
		return
	var pace := 160.0 if subtype==7 else 66.0 if subtype==2 else 50.0 if subtype==4 else 100.0
	a.p += to_core.normalized()*pace*dt

func _survival_tick() -> void:
	var wave := mini(6,1+int(elapsed/30.0))
	if wave>survival_wave:
		survival_wave=wave
		hp=minf(100.0,hp+12.0)
		# Replenish collectible objects without exceeding the actor budget.
		for i in range(6):
			var at := (pos+Vector2.from_angle(float(i)*TAU/6.0)*210.0).clamp(Vector2(50,50),map_size-Vector2(50,50))
			add_actor(at,16.0,20.0,0,i)
		_event(pos,120.0,5)
	if survival_bosses<3 and not boss_spawned and elapsed>=float(SURVIVAL_BOSS_TIMES[survival_bosses]) and actors.size()<MAX_ACTORS:
		_spawn_enemy(true)
		var boss: Dictionary = actors[-1]
		boss.hp=(850.0+250.0*survival_bosses)*BOSS_VITALITY*level_threat
		boss.max_hp=boss.hp
		boss_health=boss.hp
		boss_max_health=boss.hp
		boss_phase=1
		boss_cycle=0
		boss_final_attacks=0
		boss_pattern=0
		boss_attack_cd=2.0
		boss_warning=0.0
		boss_recover=0.0
		boss_spawned=true

static func build_adventure_map(seed_value: int) -> Array:
	var map_rng := RandomNumberGenerator.new()
	map_rng.seed = seed_value
	var rows: Array = [[{"region":0,"kind":"fight"}]]
	for r in range(1,ADVENTURE_ROWS):
		var row: Array = []
		var count := 3 if r<ADVENTURE_ROWS-1 else 2
		for c in range(count):
			var region_id := mini(4,r+map_rng.randi_range(0,1))
			var kind := "fight"
			var roll := map_rng.randf()
			if roll<0.25: kind = "elite"
			elif roll<0.45: kind = "rest"
			elif roll<0.65: kind = "forge"
			elif roll<0.80: kind = "treasure"
			row.append({"region":region_id,"kind":kind})
		# Every row offers at least one way to heal or power up.
		var helpful := false
		for node in row:
			helpful = helpful or node.kind in ["rest","forge"]
		if not helpful:
			row[map_rng.randi_range(0,row.size()-1)].kind = "rest"
		rows.append(row)
	return rows

func start_adventure(seed_value: int) -> void:
	start_expedition(seed_value,false)
	expedition_length = ADVENTURE_ROWS
	adventure = true
	adventure_map = build_adventure_map(seed_value)
	adventure_row = 0
	adventure_col = 0

# Columns of the next row the player can reach from the current node.
func adventure_options() -> Array[int]:
	var result: Array[int] = []
	if not adventure or adventure_row+1>=adventure_map.size():
		return result
	var next_row: Array = adventure_map[adventure_row+1]
	if (adventure_map[adventure_row] as Array).size()==1:
		for c in range(next_row.size()):
			result.append(c)
		return result
	var from := float(adventure_col)*float(next_row.size()-1)/maxf(1.0,float((adventure_map[adventure_row] as Array).size()-1))
	for c in range(next_row.size()):
		if absf(float(c)-from)<=1.01:
			result.append(c)
	return result

# Position in a multi-arena run: the map row in Adventure, otherwise the region.
func stage() -> int:
	return adventure_row if adventure else region

const DUNGEON_FLOORS := 5
const RELIC_COUNT := 8
const DUNGEON_THREAT_STEP := 0.18
# 0 vampire fang, 1 glass cannon, 2 treasure lens, 3 swift boots, 4 guardian plate, 5 overcharge, 6 giant belt, 7 phoenix feather
func start_dungeon(seed_value: int) -> void:
	start_expedition(seed_value,true)
	dungeon = true
	expedition_length = DUNGEON_FLOORS
	elite_next = 6.0

# Three different relics the player does not own yet (phoenix may repeat: it is a one-off heal).
func _roll_relics() -> void:
	var pool: Array[int] = []
	for id in range(RELIC_COUNT):
		if id==7 or not relics.has(id):
			pool.append(id)
	relic_offer = []
	while relic_offer.size()<3 and not pool.is_empty():
		relic_offer.append(pool.pop_at(rng.randi_range(0,pool.size()-1)))

func _apply_relic(id: int) -> void:
	if id!=7:
		relics.append(id)
	match id:
		1:
			damage *= 1.35
			hp = maxf(30.0,hp-20.0)
		2: coin_bonus += 0.20
		3: speed += 40.0
		4: gear_guard = minf(0.40,gear_guard+0.10)
		5:
			energy = 100
			damage += 8.0
		6:
			radius = minf(_radius_cap(),radius*1.12)
			hp = minf(100.0,hp+15.0)
		7: hp = 100.0

# Extra scrap and crystals the dungeon pays on top (Treasure Lens: +50 %).
func dungeon_loot() -> Dictionary:
	if not dungeon:
		return {"scrap":0,"crystals":0}
	var factor := (1.5 if relics.has(2) else 1.0)*mode_reward()
	var floors := expedition_clears
	return {"scrap":roundi(float(12*floors+(30 if won else 0))*factor),"crystals":roundi(float(2*floors+(4 if won else 0))*factor)}

const WEEKLY_BOSS_LIMIT := 120.0
# Tough enough that the last reward takes a well equipped hero (tools/career_bot.gd modes).
const WEEKLY_BOSS_HEALTH := 20.0
const WEEKLY_BOSS_TIERS := [0.2,0.5,1.0]
const WEEKLY_BOSS_REWARDS := [{"coins":4000,"scrap":15,"crystals":0,"cores":0,"chests":0},{"coins":8000,"scrap":30,"crystals":4,"cores":1,"chests":0},{"coins":12000,"scrap":50,"crystals":8,"cores":2,"chests":1}]
const WEEKLY_BOSS_BASE_COINS := 6000

static func weekly_boss_region(week: int) -> int:
	return posmod(week,5)

func start_weekly_boss(week: int) -> void:
	start(week*104729+17,weekly_boss_region(week))
	weekly_boss = true
	weekly_week = week

# Boss damage dealt this run (the full health once the boss is down).
func weekly_damage() -> float:
	if not weekly_boss or boss_max_health<=0.0 or not boss_spawned:
		return 0.0
	return boss_max_health if won else clampf(boss_max_health-boss_health,0.0,boss_max_health)

# What the shared world boss of the online edition counts: at most 50 000 for a full kill (server cap).
func world_boss_points() -> int:
	return roundi(weekly_damage()*5.0/WEEKLY_BOSS_HEALTH)

func weekly_fraction() -> float:
	return weekly_damage()/boss_max_health if boss_max_health>0.0 else 0.0

static func weekly_boss_clean(raw: Variant) -> Dictionary:
	var result := {"week":-1,"best":0,"tiers":0}
	if raw is Dictionary:
		for key in result.keys():
			var value: Variant = raw.get(key,result[key])
			if (value is int or value is float) and is_finite(float(value)):
				result[key] = int(value)
	result.tiers = int(result.tiers) & 7
	result.best = maxi(0,int(result.best))
	return result

func start_boss_hunt(seed_value: int) -> void:
	start_expedition(seed_value,true)
	boss_hunt = true

func start_expedition(seed_value: int, extended: bool = false) -> void:
	start(seed_value,0)
	expedition = true
	expedition_length = 5 if extended else 3

static func daily_seed(day: int) -> int:
	return day*7919+13

func start_endless(seed_value: int, daily_on: int = -1) -> void:
	start(daily_seed(daily_on) if daily_on>=0 else seed_value,0)
	expedition = true
	endless = true
	endless_daily = daily_on>=0
	daily_day = maxi(0,daily_on)
	endless_depth = 0
	expedition_length = 1000000

static func endless_scale(depth: int) -> float:
	return 1.0+0.12*float(mini(depth,12))

static func endless_threat(depth: int) -> float:
	return 1.0+0.55*float(depth)+0.09*float(depth*depth)

func advance_expedition(choice: int) -> bool:
	if not expedition or not expedition_pending or running or settled or hp<=0 or (stage()>=expedition_length-1 and not endless) or choice<0 or choice>2:
		return false
	# Carry the entire earned build to the next arena. Reset local threats and mission clocks.
	var carry := {"mass":mass,"hp":hp,"score":score,"weapon":weapon,"damage":damage,"speed":speed,"radius":radius,"form":form,"energy":energy,"orbit":orbit_blades,"rocket":rocket_launcher,"next_upgrade":next_upgrade,"time":expedition_time+elapsed,"clears":expedition_clears,"length":expedition_length,"elites":expedition_elites+elite_kills,"stations":expedition_stations+stations_captured,"destroyed":expedition_destroyed+destroyed,"kit":loadout,"kit_applied":loadout_applied,"fusions":fusions,"pulse_evolved":pulse_evolved,"dash_evolved":dash_evolved,"coin_bonus":coin_bonus,"gear_guard":gear_guard,"workshop_guard":workshop_guard,"ability":ability,"second_wind":second_wind_used,"danger":danger,"expert":expert,"skills":skills.duplicate(),"aux_bonus":aux_bonus,"tally":tally,"mode":[mode_stage,mode_row,level_threat,stage_hurt,stage_spawn]}
	var seed_value := rng.randi()
	var was_endless := endless
	var was_hunt := boss_hunt
	var was_adventure := adventure
	var was_dungeon := dungeon
	var dungeon_state := [relics.duplicate(),relic_offer.duplicate()]
	if was_dungeon and choice>=relic_offer.size():
		return false
	var node: Dictionary = {}
	if was_adventure:
		var options := adventure_options()
		if choice>=options.size():
			return false
		node = adventure_map[adventure_row+1][options[choice]]
		node["col"] = options[choice]
	var adventure_state := [adventure_map,adventure_row]
	var was_daily := endless_daily
	var depth := endless_depth+1
	var next_region := depth%REGION_COUNT if was_endless else int(node.region) if was_adventure else region+1
	pending_scale = endless_scale(depth) if was_endless else 1.0
	start(seed_value,next_region)
	pending_scale = 1.0
	expedition = true
	boss_hunt = was_hunt
	if was_dungeon:
		dungeon = true
		relics.assign(dungeon_state[0])
		relic_offer = []
	if was_adventure:
		adventure = true
		adventure_map = adventure_state[0]
		adventure_row = int(adventure_state[1])+1
		adventure_col = int(node.col)
	if was_hunt:
		threat = HUNT_THREAT[clampi(next_region,0,HUNT_THREAT.size()-1)]
	elif was_dungeon:
		threat = 1.0+DUNGEON_THREAT_STEP*float(next_region)
		elite_next = 6.0
	elif not was_adventure and not was_endless:
		threat = 1.0+0.1*float(next_region)
	if was_endless:
		endless = true
		endless_daily = was_daily
		endless_depth = depth
		threat = endless_threat(depth)
	expedition_clears = int(carry.clears)
	expedition_length = int(carry.length)
	expedition_time = float(carry.time)
	expedition_elites = int(carry.elites)
	expedition_stations = int(carry.stations)
	expedition_destroyed = int(carry.destroyed)
	tally = carry.tally
	loadout = int(carry.kit)
	loadout_applied = bool(carry.kit_applied)
	mass = int(carry.mass)
	hp = float(carry.hp)
	score = int(carry.score)
	weapon = int(carry.weapon)
	damage = float(carry.damage)
	speed = float(carry.speed)
	radius = float(carry.radius)
	form = int(carry.form)
	energy = int(carry.energy)
	orbit_blades = bool(carry.orbit)
	rocket_launcher = bool(carry.rocket)
	fusions = int(carry.fusions)
	pulse_evolved = bool(carry.pulse_evolved)
	dash_evolved = bool(carry.dash_evolved)
	next_upgrade = int(carry.next_upgrade)
	coin_bonus = float(carry.coin_bonus)
	gear_guard = float(carry.gear_guard)
	workshop_guard = float(carry.workshop_guard)
	mode_stage = int(carry.mode[0])
	mode_row = int(carry.mode[1])
	level_threat = float(carry.mode[2])
	stage_hurt = float(carry.mode[3])
	stage_spawn = float(carry.mode[4])
	gear_applied = true
	workshop_applied = true
	skills.assign(carry.skills)
	skills_applied = true
	aux_bonus = float(carry.aux_bonus)
	ability = int(carry.ability)
	second_wind_used = bool(carry.second_wind)
	if was_adventure:
		match String(node.kind):
			"fight":
				hp = minf(100.0,hp+15.0)
				speed += 20.0
			"elite":
				# Harder arena, bigger payout: elites come early and the stop pays up front.
				damage += 10.0
				score += 1200
				elite_next = 8.0
				threat = 1.25
			"rest": hp = minf(100.0,hp+50.0)
			"forge": damage += 16.0
			"treasure":
				score += 900
				energy = mini(100,energy+40)
				hp = minf(100.0,hp+10.0)
	elif was_dungeon:
		hp = minf(100.0,hp+20.0)
		_apply_relic(int(dungeon_state[1][choice]))
	else:
		match choice:
			0: hp = minf(100.0,hp+40.0)
			1: damage += 12.0
			2: speed += 38.0
	if endless:
		# Sector evolution: bigger frame, more power, so growth stays visible forever.
		damage *= 1.12
		radius = minf(_radius_cap(),radius*1.08)
		_apply_mutator(rng.randi_range(0,MUTATOR_COUNT-1))
	_event(pos,140.0,5)
	return true

func _rule(id: int) -> bool:
	return mutator==id or mutator_two==id

func _apply_mutator(id: int) -> void:
	mutator = id
	if id in [0,1]:
		# Re-type a share of the plain props so chain reactions dominate the sector.
		var target_art := 3 if id==0 else 8
		var turned := 0
		for a in actors:
			if int(a.kind)==0 and int(a.art)<10 and int(a.art)!=target_art and rng.randf()<0.4:
				a.art = target_art
				turned += 1
	_event(pos,90.0,5,Vector2.ZERO,"mutator")

func _radius_cap() -> float:
	return 110.0+18.0*float(endless_depth) if endless else 110.0

func extract_expedition() -> bool:
	if not expedition_pending or running or settled or hp<=0:
		return false
	expedition_pending = false
	extracted = true
	return true

# Base boss health per region. Endless uses one value for all regions so the sector order does not
# create spikes (Magma at depth 4 used to be 2.3x tougher than the sector after it).
const ENDLESS_BOSS_BASE := 1400.0
func boss_base() -> float:
	if endless:
		return ENDLESS_BOSS_BASE
	return 2300.0 if region==5 else 2000.0 if region==4 else 1750.0 if region==3 else 1450.0 if region==2 else 1000.0 if region==1 else 850.0

func add_actor(at: Vector2, extent: float, health: float, kind: int, art: int = 0) -> void:
	if actors.size() >= MAX_ACTORS or (kind != 2 and actors.size() >= MAX_ACTORS - 1):
		return
	var actual_health := health*(1.4*float(DANGER_HEALTH[danger]) if expert and kind in [1,2] else 1.0)
	if _rule(2) and kind==1:
		actual_health *= 1.6
		extent *= 1.25
	actors.append({"p":at, "v":Vector2.ZERO, "r":extent, "hp":actual_health, "max_hp":actual_health, "kind":kind, "art":art, "attack":0.0})

func _event(at: Vector2, extent: float, kind: int, origin: Vector2 = Vector2.ZERO, fx: String = "") -> void:
	if events.size() >= 48:
		events.pop_front()
	events.append({"p":at,"r":extent,"kind":kind,"from":origin,"fx":fx})

func _spawn_enemy(boss: bool = false) -> void:
	var at := pos + Vector2.from_angle(rng.randf_range(0, TAU)) * 430.0
	at = at.clamp(Vector2(50,50), map_size - Vector2(50,50))
	var subtype := 0 if elapsed<8.0 else rng.randi_range(0,2)
	if not boss and elapsed>=24.0 and (region in [3,4] or expert or survival) and rng.randf()<0.22:
		subtype = 3
	elif not boss and elapsed>=30.0 and (region>=2 or expert or survival) and rng.randf()<0.30:
		subtype = 4 if rng.randf()<0.5 else 5
	elif not boss and elapsed>=NEW_ENEMY_FROM and rng.randf()<0.30:
		subtype = [6,7,9][rng.randi_range(0,2)]
	var count := 3 if subtype==7 else 1
	for n in range(count):
		var spot := at+Vector2(n*26.0,(n%2)*22.0)
		add_actor(spot,52.0 if boss else enemy_extent(subtype),boss_base()*BOSS_VITALITY if boss else enemy_health(subtype)+elapsed*(0.3 if subtype==7 else 0.7),2 if boss else 1,subtype)
		if threat*level_threat>1.0 and not actors.is_empty():
			actors[actors.size()-1].hp = float(actors[actors.size()-1].hp)*threat*level_threat
			actors[actors.size()-1].max_hp = float(actors[actors.size()-1].hp)

static func enemy_extent(subtype: int) -> float:
	return [20.0,20.0,27.0,23.0,29.0,24.0,22.0,14.0,26.0,21.0][clampi(subtype,0,9)]

static func enemy_health(subtype: int) -> float:
	return [38.0,38.0,70.0,55.0,105.0,65.0,62.0,30.0,90.0,60.0][clampi(subtype,0,9)]

# One loot drone per run: it flees, and catching it before it leaves pays out.
func _carrier_tick() -> void:
	if carrier_spawned or boss_spawned or survival or elapsed<34.0 or actors.size()>=MAX_ACTORS-1:
		return
	carrier_spawned = true
	var at := (pos+Vector2.from_angle(rng.randf_range(0,TAU))*300.0).clamp(Vector2(80,80),map_size-Vector2(80,80))
	add_actor(at,enemy_extent(8),enemy_health(8)*maxf(1.0,threat*level_threat),1,8)
	actors[actors.size()-1].leave = elapsed+14.0
	_event(at,100,5,Vector2.ZERO,"carrier")

func _elite_spawn_tick() -> void:
	if elapsed<elite_next or elite_spawned>=(5 if _rule(ELITE_HUNT) else ELITE_LIMIT) or boss_spawned or actors.size()>=MAX_ACTORS-1:
		return
	if actors.any(func(a: Dictionary) -> bool: return bool(a.get("elite",false)) and float(a.hp)>0):
		return
	var at := (pos+Vector2.from_angle(rng.randf_range(0,TAU))*350.0).clamp(Vector2(70,70),map_size-Vector2(70,70))
	var subtype := (region+elite_spawned)%3
	var health := [165.0,145.0,220.0]
	add_actor(at,36.0 if subtype==2 else 29.0,float(health[subtype])*(threat if arena_stage>0 else level_threat),1,subtype)
	var unit: Dictionary = actors[-1]
	unit.elite = true
	unit.warning = 0.0
	unit.recovery = 0.0
	unit.aim = at
	unit.attack = 1.0
	elite_spawned += 1
	elite_next = elapsed+(9.0 if _rule(ELITE_HUNT) else 24.0)
	_event(at,120.0,5,Vector2.ZERO,"elite_spawn")

func _elite_tick(a: Dictionary,dt: float) -> void:
	var offset: Vector2 = pos-Vector2(a.p)
	var distance := offset.length()
	var subtype: int = a.art
	a.attack = maxf(0.0,float(a.attack)-dt)
	if float(a.recovery)>0.0:
		a.recovery = maxf(0.0,float(a.recovery)-dt)
		return
	if float(a.warning)>0.0:
		a.warning = maxf(0.0,float(a.warning)-dt)
		if float(a.warning)>0.0:
			return
		var origin: Vector2 = a.p
		var aim: Vector2 = a.aim
		match subtype:
			0:
				var end := (origin+(aim-origin).normalized()*minf(300.0,origin.distance_to(aim)+55.0)).clamp(Vector2(30,30),map_size-Vector2(30,30))
				if pos.distance_to(Geometry2D.get_closest_point_to_segment(pos,origin,end))<radius+24.0 and dash_time<=0:
					hp = maxf(0.0,hp-18.0)
					_event(pos,radius*2.0,3)
				a.p = end
				_event(end,75.0,4,origin,"dash")
			1:
				var angle := (aim-origin).angle()
				for i in range(5):
					if shots.size()>=40:
						break
					var direction := Vector2.from_angle(angle+float(i-2)*0.20)
					shots.append({"p":origin+direction*28.0,"v":direction*315.0,"life":1.8,"damage":12.0})
				_event(origin,60.0,5,Vector2.ZERO,"elite_volley")
			2:
				if pos.distance_to(origin)<120.0+radius*0.3 and dash_time<=0:
					hp = maxf(0.0,hp-22.0)
					_event(pos,radius*2.0,3)
				_event(origin,120.0,2)
		a.recovery = 1.15
		a.attack = 2.8
		return
	var reach := 310.0 if subtype==0 else 360.0 if subtype==1 else 140.0
	if distance<reach and float(a.attack)<=0.0:
		a.aim = pos
		a.warning = 0.85
		a.v = Vector2.ZERO
		return
	var pace := 145.0 if subtype==0 else 95.0 if subtype==1 else 80.0
	var move := 1.0
	if subtype==1:
		move = 1.0 if distance>270.0 else -1.0 if distance<190.0 else 0.0
	a.p += offset.normalized()*move*pace*dt

func _tally(id: String) -> void:
	if id!="":
		tally[id] = int(tally.get(id,0))+1

func _kill(index: int) -> void:
	var a: Dictionary = actors[index]
	actors.remove_at(index)
	if bool(a.get("breached",false)):
		# Reached the core: it hurts the base, pays nothing.
		_event(defense_core,90.0,2,defense_core,"core_hit")
		return
	if defense and bool(a.get("td",false)):
		defense_parts = mini(99,defense_parts+(4 if int(a.art)==4 else 2 if int(a.art)==2 else 1))
	if bool(a.get("escaped",false)) or bool(a.get("exploded",false)):
		# Left the map or blew itself up: gone, but no reward and no kill credit.
		_event(a.p,60,5,Vector2.ZERO,"carrier_escaped" if bool(a.get("escaped",false)) else "")
		return
	_event(a.p, float(a.r) * 2.0, 1)
	_tally(Trophies.key(a,region,overlord))
	combo = mini(30,combo+1)
	combo_time = 2.8
	score += combo*5
	energy = mini(100,energy+(18 if int(a.kind) in [2,3,4] else 10))
	if int(a.kind)==1 and int(a.art)==8:
		carriers_caught += 1
		score += 700
		mass += 6
		energy = mini(100,energy+25)
		hp = minf(100.0,hp+6.0)
		_event(a.p,140,5,Vector2.ZERO,"carrier_caught")
	if int(a.kind)==6:
		cargo_destroyed += 1
		destroyed += 1
		mass += 7
		score += 450
		energy = mini(100,energy+20)
		hp = minf(100.0,hp+10.0)
		_event(a.p,110,5)
	elif int(a.kind)==5:
		score += 150
		mass += 4
		hp = minf(100.0,hp+8.0)
		_event(a.p,70,5)
	elif int(a.kind)==4:
		vault_opened = true
		vault_until = 0.0
		score += 900
		mass += 8
		hp = minf(100.0,hp+25.0)
		_event(a.p,150,5)
	elif int(a.kind) == 3:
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
		if bool(a.get("chained",false)):
			_chain_link(a.p)
		_material_effect(a)
	else:
		kills += 1
		if int(a.kind)==1 and skills[Skills.BLAST]>0 and skill_blasts.size()<4 and skill_rng.randf()*100.0<Skills.value(Skills.BLAST,skills[Skills.BLAST]):
			skill_blasts.append(a.p)
		if relics.has(0):
			hp = minf(100.0,hp+3.0)
		mass += 3+(3 if _rule(2) and int(a.kind)==1 else 0)
		if event_type==3 and event_left>0.0 and int(a.kind)==1:
			score += 120
			event_bounties += 1
		score += 210 if _rule(3) and int(a.kind)==1 else 140 if int(a.kind)==1 else 2500
		if bool(a.get("elite",false)):
			elite_kills += 1
			mass += 5
			score += 650
			energy = mini(100,energy+25)
			hp = minf(100.0,hp+12.0)
			_event(a.p,110.0,5,Vector2.ZERO,"elite_defeated")
		if int(a.kind) == 2:
			boss_health = 0.0
			boss_warning = 0.0
			boss_recover = 0.0
			if survival:
				survival_bosses += 1
				boss_spawned=false
				hp=minf(100.0,hp+15.0)
				_event(pos,150.0,5)
				_grow()
				return
			if expedition:
				expedition_clears += 1
				expedition_pending = (endless or stage()<expedition_length-1) and hp>0
				if dungeon and expedition_pending:
					_roll_relics()
			won = not expedition or (stage()==expedition_length-1 and expedition_clears==expedition_length)
			running = false
	_grow()

static func prop_material(art: int) -> int:
	match art % 12:
		3, 6: return PropMaterial.EXPLOSIVE   # explosive crate / hazard barrel / fuel tank, oil barrel
		8: return PropMaterial.ELECTRIC       # batteries
		5, 7: return PropMaterial.HEAVY       # engines, dumpsters
		2: return PropMaterial.FRAGILE        # soda machines, plasma cells, bollards
	return PropMaterial.PLAIN

func _material_effect(a: Dictionary) -> void:
	match prop_material(int(a.art)):
		PropMaterial.EXPLOSIVE:
			# Explosives push and damage nearby actors and can set off further props.
			var reach := (140.0 if int(a.art)%12==3 else 105.0)*(1.4 if ability==4 else 1.0)
			for other in actors:
				var offset: Vector2 = other.p - a.p
				if int(other.kind)!=5 and offset.length() < reach:
					other.hp -= (30.0 if int(a.art)%12==3 else 22.0)*(1.4 if ability==4 else 1.0)
					other.v += offset.normalized() * 240
					if int(other.kind)==0:
						other["chained"] = true
			_event(a.p, reach+5.0, 2)
		PropMaterial.ELECTRIC:
			# Batteries arc into up to three nearby props or enemies.
			var targets: Array = []
			for other in actors:
				if int(other.kind) in [0,1] and Vector2(other.p).distance_to(a.p) < 230.0:
					targets.append(other)
			targets.sort_custom(func(x, y): return Vector2(x.p).distance_squared_to(a.p) < Vector2(y.p).distance_squared_to(a.p))
			for other in targets.slice(0,3):
				other.hp -= 26.0
				if int(other.kind)==0:
					other["chained"] = true
				_event(other.p,22.0,8,a.p)
		PropMaterial.HEAVY:
			mass += 2
			score += 40
		PropMaterial.FRAGILE:
			score += 15
			_event(a.p,60.0,1)

func blitz_progress() -> int:
	match blitz_kind:
		0: return destroyed-blitz_base
		1: return blitz_chain
		2: return kills-blitz_base
		3: return int(blitz_left<=0.0)
	return 0

func _blitz_tick(dt: float) -> void:
	if blitz_kind<0:
		if elapsed>=blitz_next and not boss_spawned and not survival and not boss_hunt:
			blitz_kind = rng.randi_range(0,3)
			blitz_left = float(BLITZ_TIME[blitz_kind])
			blitz_base = destroyed if blitz_kind==0 else kills if blitz_kind==2 else 0
			blitz_chain = 0
			blitz_last_hp = hp
			_event(pos,60.0,5,Vector2.ZERO,"blitz_start")
		return
	blitz_left -= dt
	if blitz_kind==3 and hp<blitz_last_hp-0.01:
		_end_blitz(false)
		return
	blitz_last_hp = hp
	var goal := int(BLITZ_GOALS[blitz_kind])
	if blitz_kind==1:
		goal = 3
	if (blitz_kind!=3 and blitz_progress()>=goal) or (blitz_kind==3 and blitz_left<=0.0):
		_end_blitz(true)
	elif blitz_left<=0.0:
		_end_blitz(false)

func _end_blitz(success: bool) -> void:
	if success:
		blitz_done += 1
		score += 400
		energy = mini(100,energy+20)
		hp = minf(100.0,hp+5.0)
	_event(pos,90.0 if success else 40.0,5,Vector2.ZERO,"blitz_won" if success else "blitz_lost")
	blitz_kind = -1
	blitz_left = 0.0
	blitz_next = elapsed+BLITZ_GAP

func _ability_guard(hp_before: float) -> void:
	if hp<hp_before:
		var loss := hp_before-hp
		if ability==6 and phase_left>0.0:
			hp = hp_before
			return
		hp = maxf(0.0,hp_before-loss*(1.0-gear_guard)*(1.0-workshop_guard)*(0.85 if ability==2 else 1.0)*(float(DANGER_HURT[danger]) if expert else 1.0)*stage_hurt)
	if skills[Skills.SHIELD]>0 and hp<hp_before:
		if shield_left>0.0:
			hp = hp_before
		elif shield_cd<=0.0:
			# The blocked hit also buys a short moment to get out of the fire.
			hp = hp_before
			shield_left = SHIELD_TIME
			shield_cd = Skills.value(Skills.SHIELD,skills[Skills.SHIELD])
			_event(pos,radius*2.2,5,Vector2.ZERO,"shield")
	if ability==0 and not second_wind_used and hp>0.0 and hp<25.0:
		second_wind_used = true
		hp = minf(100.0,hp+35.0)
		_event(pos,120.0,5,Vector2.ZERO,"second_wind")

func _chain_link(at: Vector2) -> void:
	chain_length = chain_length+1 if chain_time>0.0 else 2
	chain_time = CHAIN_WINDOW
	if chain_length==3:
		chains_triggered += 1
	best_chain = maxi(best_chain,chain_length)
	blitz_chain = maxi(blitz_chain,chain_length)
	score += 30*chain_length
	if chain_length>=3 and events.size()<38:
		_event(at,80.0,5,Vector2.ZERO,"chain")

func _grow() -> void:
	radius = maxf(radius if endless else 0.0,minf(_radius_cap(),25.0+sqrt(float(mass))*4.2))
	while form<FORM_THRESHOLDS.size() and mass>=int(FORM_THRESHOLDS[form]):
		form += 1
		damage += 8.0
		hp = minf(100.0,hp+15.0)
		_event(pos,radius*3.0,5)

func activate_overdrive() -> bool:
	if not running or choosing or energy<100 or overdrive_left>0.0:
		return false
	energy = 0
	overdrive_left = OVERDRIVE_TIME+(Skills.value(Skills.RAGE,skills[Skills.RAGE]) if skills[Skills.RAGE]>0 else 0.0)
	overdrives_used += 1
	dash_cd = 0.0
	pulse_cd = 0.0
	_event(pos,radius*3.0,5)
	return true

func has_fusion(flag: int) -> bool:
	return (fusions & flag)!=0

func fusion_count() -> int:
	var count := 0
	for flag in [FUSION_ARC,FUSION_SIEGE,FUSION_CYCLONE,FUSION_HALO,FUSION_THUNDER,FUSION_ORBITAL]:
		if has_fusion(flag):
			count += 1
	return count

func available_fusions() -> Array[int]:
	var result: Array[int] = []
	if (weapon & 3)==3 and not has_fusion(FUSION_ARC):
		result.append(8)
	if rocket_launcher and (weapon & 1)!=0 and not has_fusion(FUSION_SIEGE):
		result.append(9)
	if orbit_blades and (weapon & 2)!=0 and not has_fusion(FUSION_CYCLONE):
		result.append(10)
	if orbit_blades and (weapon & 1)!=0 and not has_fusion(FUSION_HALO):
		result.append(11)
	if rocket_launcher and (weapon & 2)!=0 and not has_fusion(FUSION_THUNDER):
		result.append(12)
	if orbit_blades and rocket_launcher and not has_fusion(FUSION_ORBITAL):
		result.append(13)
	return result

func _aux_weapons(dt: float) -> void:
	var aux := damage*(1.4 if ability==3 else 1.0)*(1.0+aux_bonus)
	orbit_cd -= dt
	rocket_cd -= dt
	if orbit_blades and orbit_cd<=0.0:
		var cyclone := has_fusion(FUSION_CYCLONE)
		var halo := has_fusion(FUSION_HALO)
		orbit_cd = 0.32 if cyclone else 0.45
		for a in actors:
			if int(a.kind)==5 or float(a.hp)<=0:
				continue
			var distance := pos.distance_to(a.p)
			var inner := radius+(105.0 if cyclone else 65.0)+float(a.r)*0.4
			if distance<inner:
				_damage_actor(a,aux*(0.90 if cyclone else 0.7))
				_event(a.p,40 if cyclone else 30,4,pos,"cyclone" if cyclone else "orbit")
			elif halo and distance<inner+75.0:
				_damage_actor(a,aux*0.55)
				_event(a.p,44,0,pos,"halo")
	if rocket_launcher and rocket_cd<=0.0:
		var siege := has_fusion(FUSION_SIEGE)
		rocket_cd = 1.8 if siege else 2.2
		var target := Vector2.ZERO
		var found := false
		var nearest := 450.0 if siege else 370.0
		for a in actors:
			if int(a.kind)==5 or float(a.hp)<=0:
				continue
			var distance := pos.distance_to(a.p)
			if distance<nearest:
				nearest = distance
				target = a.p
				found = true
		if found:
			var blast_radius := 155.0 if siege else 110.0
			_event(target,blast_radius,6,pos,"siege" if siege else "rocket")
			for a in actors:
				if int(a.kind)!=5 and float(a.hp)>0 and target.distance_to(a.p)<blast_radius:
					_damage_actor(a,aux*(1.9 if siege else 1.35)*(1.25 if siege and int(a.kind) in [2,3,6] else 1.0))
			if has_fusion(FUSION_ORBITAL):
				# Secondary shockwave centered on the hero. Excludes the primary blast.
				var wave_radius := radius+155.0
				_event(pos,wave_radius,2,Vector2.ZERO,"orbital")
				for a in actors:
					if int(a.kind)!=5 and float(a.hp)>0 and target.distance_to(a.p)>=blast_radius and pos.distance_to(a.p)<wave_radius:
						_damage_actor(a,aux*0.85)
			if has_fusion(FUSION_THUNDER):
				# Up to three additional targets outside the explosion, no double hits.
				var secondary: Array[int] = []
				for i in range(actors.size()):
					var a: Dictionary = actors[i]
					var distance := target.distance_to(a.p)
					if int(a.kind)!=5 and float(a.hp)>0 and distance>=blast_radius and distance<blast_radius+140.0:
						secondary.append(i)
				secondary.sort_custom(func(a: int,b: int) -> bool:
					return target.distance_squared_to(actors[a].p)<target.distance_squared_to(actors[b].p))
				for i in range(mini(3,secondary.size())):
					var a: Dictionary = actors[secondary[i]]
					_damage_actor(a,aux*0.85)
					_event(a.p,50,4,target,"thunder")

const SHIELD_TIME := 0.8
const SKILL_BLAST_RADIUS := 130.0
const SKILL_METEOR_RADIUS := 135.0

# Skills and talents of the hero, set once at the start of a run (never in the daily endless run).
func apply_skills(hero: Dictionary) -> bool:
	if not running or elapsed>0.0 or skills_applied or endless_daily:
		return false
	skills_applied = true
	skills = Skills.ranks(hero)
	damage *= 1.0+TALENT_DAMAGE*float(Hero.talent_rank(hero,0))
	aux_bonus = TALENT_AUX*float(Hero.talent_rank(hero,1))
	coin_bonus += TALENT_COINS*float(Hero.talent_rank(hero,2))
	return true

# What one talent rank does in World Eater: weapon damage, rockets/blades/drone, coins.
const TALENT_DAMAGE := 0.02
const TALENT_AUX := 0.04
const TALENT_COINS := 0.02

func shield_ready() -> bool:
	return skills[Skills.SHIELD]>0 and shield_cd<=0.0

func drone_position() -> Vector2:
	return pos+Vector2.from_angle(elapsed*1.9)*(radius+46.0)

func _skill_tick(dt: float) -> void:
	shield_cd = maxf(0.0,shield_cd-dt)
	shield_left = maxf(0.0,shield_left-dt)
	# Blasts are collected while enemies fall and go off one step later, so a chain can never loop
	# inside one step.
	if not skill_blasts.is_empty():
		var sites := skill_blasts.duplicate()
		skill_blasts.clear()
		for at: Vector2 in sites:
			_event(at,SKILL_BLAST_RADIUS,2,Vector2.ZERO,"skill_blast")
			for a in actors:
				if int(a.kind) in [0,1,2,3] and float(a.hp)>0.0 and at.distance_to(a.p)<SKILL_BLAST_RADIUS+float(a.r)*0.5:
					_damage_actor(a,damage*0.9)
	if skills[Skills.MAGNET]>0:
		var reach := radius+Skills.value(Skills.MAGNET,skills[Skills.MAGNET])
		for a in actors:
			if int(a.kind)==0 and radius>=float(a.r)*1.12 and pos.distance_to(a.p)<reach:
				a.p = Vector2(a.p).move_toward(pos,190.0*dt)
	if skills[Skills.DRONE]>0:
		drone_cd -= dt
		if drone_cd<=0.0:
			var from := drone_position()
			var target := _skill_target(from,420.0,false)
			drone_cd = 0.25
			if not target.is_empty():
				drone_cd = 1.0
				_damage_actor(target,damage*(1.0+aux_bonus)*Skills.value(Skills.DRONE,skills[Skills.DRONE])/100.0)
				_event(target.p,34.0,0,from,"drone")
	if skills[Skills.METEOR]>0:
		meteor_skill_cd -= dt
		if meteor_skill_cd<=0.0:
			var target := _skill_target(pos,560.0,true)
			meteor_skill_cd = 0.5
			if not target.is_empty():
				meteor_skill_cd = Skills.value(Skills.METEOR,skills[Skills.METEOR])
				var at: Vector2 = target.p
				_event(at,SKILL_METEOR_RADIUS,6,at,"meteor")
				for a in actors:
					if int(a.kind)!=5 and float(a.hp)>0.0 and at.distance_to(a.p)<SKILL_METEOR_RADIUS:
						_damage_actor(a,damage*2.4)

# Nearest enemy, or (strongest) the one with the most health in reach. Never crates or repair kits.
func _skill_target(from: Vector2, reach: float, strongest: bool) -> Dictionary:
	var best := {}
	var best_value := -INF
	for a in actors:
		if int(a.kind) not in [1,2,6] or float(a.hp)<=0.0:
			continue
		var distance := from.distance_to(a.p)
		if distance>reach:
			continue
		var rating := float(a.hp) if strongest else -distance
		if rating>best_value:
			best_value = rating
			best = a
	return best

func _world_event(dt: float) -> void:
	if not event_started and elapsed>=24.0 and elapsed<40.0:
		event_started = true
		event_left = 10.0
		meteor_cd = 0.0
		if event_type==1:
			for i in range(6):
				var at := (pos+Vector2.from_angle(float(i)*TAU/6.0)*240.0).clamp(Vector2(50,50),map_size-Vector2(50,50))
				add_actor(at,16.0,1.0,5,i)
		elif event_type==2:
			event_surge = damage*0.5
			damage += event_surge
			_event(pos,140.0,5,Vector2.ZERO,"surge")
	if event_left>0.0:
		event_left = maxf(0.0,event_left-dt)
		meteor_cd -= dt
		if event_type==0 and meteor_cd<=0.0 and meteors.size()<8:
			var at := (pos+Vector2.from_angle(rng.randf_range(0.0,TAU))*rng.randf_range(90.0,250.0)).clamp(Vector2(60,60),map_size-Vector2(60,60))
			meteors.append({"p":at,"left":1.1})
			meteor_cd = 0.85
		if event_left<=0.0 and event_surge>0.0:
			damage = maxf(1.0,damage-event_surge)
			event_surge = 0.0
		if event_left<=0.0 and event_type==1:
			for i in range(actors.size()-1,-1,-1):
				if int(actors[i].kind)==5:
					actors.remove_at(i)
	if _rule(METEOR_RAIN):
		rain_cd -= dt
		if rain_cd<=0.0 and elapsed>6.0 and meteors.size()<8:
			var target := (pos+Vector2.from_angle(rng.randf_range(0.0,TAU))*rng.randf_range(40.0,280.0)).clamp(Vector2(60,60),map_size-Vector2(60,60))
			meteors.append({"p":target,"left":1.2})
			rain_cd = 1.7
	for i in range(meteors.size()-1,-1,-1):
		var meteor: Dictionary = meteors[i]
		meteor.left -= dt
		if float(meteor.left)>0:
			continue
		var at: Vector2 = meteor.p
		for a in actors:
			if int(a.kind)!=5 and float(a.hp)>0 and at.distance_to(a.p)<125.0:
				_damage_actor(a,110.0)
		if pos.distance_to(at)<125.0+radius*0.25 and dash_time<=0:
			hp = maxf(0.0,hp-18.0)
		_event(at,130,6,at-Vector2(65,180),"meteor")
		meteors.remove_at(i)

func _attack() -> void:
	var candidates: Array[int] = []
	for i in range(actors.size()):
		var a: Dictionary = actors[i]
		if int(a.kind)!=5 and float(a.hp)>0 and pos.distance_to(a.p) < 220.0 + radius:
			candidates.append(i)
	if candidates.is_empty():
		return
	candidates.sort_custom(func(a: int,b: int) -> bool:
		var aa: Dictionary = actors[a]
		var bb: Dictionary = actors[b]
		return pos.distance_squared_to(aa.p) - (4500.0 if int(aa.kind) in [1,2] else 0.0) < pos.distance_squared_to(bb.p) - (4500.0 if int(bb.kind) in [1,2] else 0.0))
	var arc := has_fusion(FUSION_ARC)
	var count := mini(candidates.size(), 4 if arc else 3 if (weapon & 1)!=0 else 1)
	var origin := pos
	var arc_hit: Array[int] = []
	# Direct plasma targets are reserved first, so evolved arcs seek new targets.
	if arc:
		for i in range(count):
			arc_hit.append(candidates[i])
	for i in range(count):
		var target_index: int = candidates[i]
		var a: Dictionary = actors[target_index]
		if float(a.hp)<=0:
			continue
		_damage_actor(a,damage * (0.95 if arc else 0.75 if (weapon & 1)!=0 else 1.0))
		_event(a.p,42 if arc else 36,0,origin,"arc" if arc else "")
		if (weapon & 2)!=0:
			var visited: Array[int] = [target_index]
			for jump in range(3 if arc else 2):
				var nearest := -1
				var distance := pow(200.0 if arc else 155.0,2)
				for j in range(actors.size()):
					if visited.has(j) or (arc and arc_hit.has(j)) or int(actors[j].kind)==5 or float(actors[j].hp)<=0:
						continue
					var d := Vector2(actors[j].p).distance_squared_to(a.p)
					if d < distance:
						distance = d
						nearest = j
				if nearest < 0:
					break
				var other: Dictionary = actors[nearest]
				_damage_actor(other,damage*(0.85 if arc else 0.7))
				_event(other.p,46 if arc else 36,4,a.p,"arc" if arc else "")
				a = other
				visited.append(nearest)
				if arc:
					arc_hit.append(nearest)

func _damage_actor(a: Dictionary, amount: float) -> void:
	var mitigation := (0.45 if boss_warning>0 else 1.65 if boss_recover>0 else 1.0) if int(a.kind)==2 else 1.0
	if bool(a.get("elite",false)) and int(a.art)==2:
		mitigation = 1.5 if float(a.get("recovery",0.0))>0.0 else 0.65
	if int(a.kind)==1 and int(a.art)==4 and float(a.attack)<=0.0:
		mitigation *= 0.5
	var actual := amount*mitigation*(2.0 if overdrive_left>0.0 else 1.0)
	var critical := skills[Skills.CRIT]>0 and skill_rng.randf()*100.0<Skills.value(Skills.CRIT,skills[Skills.CRIT])
	if critical:
		actual *= 2.0
	a.hp -= actual
	if int(a.kind) in [1,2,3,4] and events.size()<38:
		events.append({"p":a.p,"r":actual,"kind":7,"from":Vector2.ZERO,"fx":"crit" if critical else ""})
	if int(a.kind) not in [3,4] and not bool(a.get("elite",false)):
		a.v += (Vector2(a.p)-pos).normalized()*100.0

func dash() -> bool:
	if not running or choosing or dash_cd > 0:
		return false
	dash_cd = (2.5 if dash_evolved else 3.5)*(0.7 if ability==1 else 1.0)
	if ability==6:
		phase_left = 0.6
	dash_time = 0.22
	dash_dir = last_dir
	dash_hits.clear()
	_event(pos,radius*1.6,4,pos-dash_dir*90.0,"dash")
	return true

func _move_player(dt: float, direction: Vector2) -> void:
	if direction.length_squared()>0.05:
		last_dir = direction.normalized()
	var movement := dash_dir*760.0 if dash_time>0 else direction.limit_length(1.0)*speed
	var target := (pos+movement*dt).clamp(Vector2(radius,radius),map_size-Vector2(radius,radius))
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
	if dash_time>0:
		for a in actors:
			if int(a.kind)==5 or float(a.hp)<=0 or dash_hits.has(a):
				continue
			if pos.distance_to(a.p)<radius+float(a.r)*0.85+24.0:
				dash_hits.append(a)
				_damage_actor(a,65.0+mass*0.4)
				_event(a.p,float(a.r)*2.0,2)

func contract_progress() -> int:
	match contract:
		0: return structures
		1: return destroyed
		2: return kills
		3: return repair_used
		_: return cargo_destroyed

func _contract_tick() -> void:
	if not contract_done and contract_progress()>=int(CONTRACT_GOALS[contract]):
		contract_done = true
		score += 600
		hp = minf(100.0,hp+20.0)
		pulse_cd = 0.0
		_event(pos,130,5)

func _vault_tick() -> void:
	if not vault_spawned and elapsed>=15.0 and actors.size()<MAX_ACTORS-1:
		var at := (pos+Vector2.from_angle(rng.randf_range(0,TAU))*330.0).clamp(Vector2(100,100),map_size-Vector2(100,100))
		add_actor(at,35.0,155.0,4)
		vault_spawned = true
		vault_until = elapsed+20.0
		_event(at,100,5)
	if vault_spawned and not vault_opened and vault_until>0 and elapsed>=vault_until:
		for i in range(actors.size()-1,-1,-1):
			if int(actors[i].kind)==4:
				actors.remove_at(i)
		vault_until = 0.0

func _enemy_tick(a: Dictionary,dt: float) -> void:
	if bool(a.get("elite",false)):
		_elite_tick(a,dt)
		return
	var offset: Vector2 = pos-Vector2(a.p)
	var distance := offset.length()
	var subtype: int = a.art
	a.attack = maxf(0.0,float(a.attack)-dt)
	if subtype==6:
		# Bomber: lights a fuse when close, then explodes; ram or outrun it.
		var fuse := float(a.get("fuse",0.0))
		if fuse>0.0:
			a.fuse = fuse-dt
			if float(a.fuse)<=0.0:
				_event(a.p,110.0,2,a.p,"bomber")
				if distance<110.0+radius*0.3 and dash_time<=0:
					hp = maxf(0.0,hp-30.0)
					_event(pos,radius*2.0,3)
				a.hp = 0.0
				a.exploded = true
			return
		a.p += offset.normalized()*120.0*dt
		if distance<radius+70.0:
			a.fuse = 0.85
		return
	if subtype==9:
		# Runner: pauses, then lunges in a straight line.
		var lunge := float(a.get("lunge",0.0))
		if lunge>0.0:
			a.lunge = lunge-dt
			a.p += Vector2(a.dir)*390.0*dt
			if distance<radius+float(a.r) and float(a.attack)<=0.0 and dash_time<=0:
				hp = maxf(0.0,hp-13.0)
				a.attack = 0.9
				_event(pos,radius*2.0,3)
			return
		if float(a.attack)<=0.0 and distance<520.0:
			a.dir = offset.normalized()
			a.lunge = 0.5
			a.attack = 1.3
		return
	if subtype==8:
		# Carrier flees and leaves after a while.
		a.p -= offset.normalized()*(70.0 if distance<420.0 else 20.0)*dt
		if elapsed>=float(a.get("leave",INF)):
			a.hp = 0.0
			a.escaped = true
		return
	if subtype==4:
		# Shield guard is exposed briefly after its melee attack.
		a.p += offset.normalized()*92.0*dt
		if distance<radius+float(a.r) and float(a.attack)<=0.0:
			if dash_time<=0:
				hp = maxf(0.0,hp-16.0)
				_event(pos,radius*2.0,3)
			a.attack = 1.6
		return
	if subtype==5:
		# Mortar unit marks a fixed target, allowing the player to leave the warning zone.
		var windup := float(a.get("windup",0.0))
		if windup>0.0:
			a.windup = maxf(0.0,windup-dt)
			if float(a.windup)<=0.0:
				var aim: Vector2 = a.aim
				_event(aim,75.0,2,aim,"mortar")
				if pos.distance_to(aim)<75.0+radius*0.25 and dash_time<=0:
					hp = maxf(0.0,hp-18.0)
					_event(pos,radius*2.0,3)
				a.attack = 3.0
			return
		var move := 1.0 if distance>380.0 else -1.0 if distance<250.0 else 0.0
		a.p += offset.normalized()*move*85.0*dt
		if distance<460.0 and float(a.attack)<=0.0:
			a.aim = pos
			a.windup = 0.9
		return
	if subtype==3:
		# Repair drones keep their distance and restore the most damaged nearby ally.
		var move := 1.0 if distance>310.0 else -1.0 if distance<210.0 else 0.0
		a.p += offset.normalized()*move*100.0*dt
		if float(a.attack)<=0.0:
			var target: Dictionary = {}
			var lowest := 1.0
			for ally in actors:
				if int(ally.kind)!=1 or int(ally.art)==3 or float(ally.hp)<=0.0 or Vector2(a.p).distance_to(ally.p)>200.0:
					continue
				var fraction := float(ally.hp)/maxf(1.0,float(ally.max_hp))
				if fraction<lowest:
					lowest = fraction
					target = ally
			if not target.is_empty():
				target.hp = minf(float(target.max_hp),float(target.hp)+18.0)
				_event(target.p,45.0,4,a.p,"repair_drone")
				a.attack = 2.4
		return
	if subtype==1:
		# Ranged units keep their distance and fire dodgeable projectiles.
		var move := 1.0 if distance>270.0 else -1.0 if distance<180.0 else 0.0
		a.p += offset.normalized()*move*110.0*dt
		if distance<360.0 and float(a.attack)<=0 and shots.size()<40:
			shots.append({"p":a.p,"v":offset.normalized()*285.0,"life":1.65})
			a.attack = 1.8
			_event(a.p,32,5)
	else:
		var pace := 205.0 if subtype==7 else 165.0 if subtype==0 else 78.0
		a.p += offset.normalized()*(pace+elapsed*0.4)*dt
		if distance<radius+float(a.r) and float(a.attack)<=0 and dash_time<=0:
			hp = maxf(0.0,hp-(14.0 if subtype==2 else 6.0 if subtype==7 else 7.0))
			a.attack = 0.95
			_event(pos,radius*2.0,3)

func _tick_shots(dt: float) -> void:
	for i in range(shots.size()-1,-1,-1):
		var shot: Dictionary = shots[i]
		var before: Vector2 = shot.p
		shot.p += Vector2(shot.v)*dt
		shot.life -= dt
		var closest := Geometry2D.get_closest_point_to_segment(pos,before,shot.p)
		if closest.distance_to(pos)<radius+6.0:
			if dash_time<=0:
				hp = maxf(0.0,hp-float(shot.get("damage",11.0)))
				_event(pos,radius*2.0,3)
			shots.remove_at(i)
		elif float(shot.life)<=0:
			shots.remove_at(i)

func _station_tick(dt: float) -> void:
	vent_shutdown = maxf(0.0,vent_shutdown-dt)
	cargo_jam = maxf(0.0,cargo_jam-dt)
	station_focus = -1
	station_contested = false
	if elapsed<6.0:
		return
	for i in range(stations.size()):
		var station: Dictionary = stations[i]
		if bool(station.used):
			continue
		var inside := pos.distance_to(station.p)<=STATION_RADIUS
		if not inside:
			station.progress = maxf(0.0,float(station.progress)-dt*0.75)
			continue
		station_focus = i
		for a in actors:
			if int(a.kind) in [1,2] and float(a.hp)>0.0 and Vector2(a.p).distance_to(station.p)<STATION_RADIUS+35.0:
				station_contested = true
				break
		if station_contested:
			continue
		station.progress = minf(STATION_HOLD,float(station.progress)+dt)
		if float(station.progress)+0.00001>=STATION_HOLD:
			station.used = true
			stations_captured += 1
			_tally("station")
			score += 250
			match region:
				0:
					damage += 6.0
					energy = mini(100,energy+20)
				1:
					vent_shutdown = 12.0
					energy = mini(100,energy+35)
				2:
					cargo_jam = 14.0
					hp = minf(100.0,hp+20.0)
				3:
					vent_shutdown = 15.0
					hp = minf(100.0,hp+15.0)
				4:
					vent_shutdown = 18.0
					energy = mini(100,energy+25)
				5:
					vent_shutdown = 16.0
					damage += 4.0
					energy = mini(100,energy+30)
			_event(station.p,100.0,5,Vector2.ZERO,"station")
			station_focus = -1

func _region_tick(dt: float) -> void:
	if region not in [1,3,4,5]:
		return
	vent_clock = fposmod(vent_clock+dt*(1.35 if region==5 else 1.4 if region==4 else 1.25 if region==3 else 1.0),5.0)
	vent_damage_cd = maxf(0.0,vent_damage_cd-dt)
	for i in range(repair_pads.size()-1,-1,-1):
		if pos.distance_to(repair_pads[i])<radius+24.0:
			_event(repair_pads[i],70.0,5)
			repair_pads.remove_at(i)
			repair_used += 1
			hp = minf(100.0,hp+25.0)
			energy = mini(100,energy+20)
			score += 150
	if vent_shutdown<=0.0 and vent_clock>=3.0 and vent_damage_cd<=0.0 and dash_time<=0.0:
		for at in vent_centers:
			if pos.distance_to(at)<VENT_RADIUS+radius*0.25:
				hp = maxf(0.0,hp-(13.0 if region==5 else 15.0 if region==4 else 12.0 if region==3 else 9.0))
				vent_damage_cd = 0.75
				_event(pos,radius*2.0,3)
				break

func _beam_hits(at: Vector2, origin: Vector2, angle: float, width: float = 25.0) -> bool:
	var relative := at-origin
	var forward := Vector2.from_angle(angle)
	return absf(relative.cross(forward))<width+radius*0.25 and absf(relative.dot(forward))<650.0

func frost_blast_sites() -> Array[Vector2]:
	var side := Vector2.from_angle(beam_angle).orthogonal()*145.0
	var sites: Array[Vector2] = [boss_aim,boss_aim+side,boss_aim-side]
	return sites

func magma_blast_sites() -> Array[Vector2]:
	var sites: Array[Vector2] = [boss_aim]
	for i in range(4):
		sites.append(boss_aim+Vector2.from_angle(beam_angle+float(i)*PI*0.5)*155.0)
	return sites

# Pattern 9 (Hardcore/Nightmare, phase 2+): summons two escorts. Pattern 10 (phase 3): telegraphed charge.
const BOSS_CHARGE_LENGTH := 300.0
const BOSS_CHARGE_WIDTH := 46.0

func boss_charge_end() -> Vector2:
	var direction := (boss_aim-boss_origin).normalized()
	if direction==Vector2.ZERO:
		direction = Vector2.RIGHT
	return (boss_origin+direction*BOSS_CHARGE_LENGTH).clamp(Vector2(60,60),map_size-Vector2(60,60))

func _charge_hits(at: Vector2) -> bool:
	var end := boss_charge_end()
	var segment := end-boss_origin
	var t := clampf((at-boss_origin).dot(segment)/maxf(1.0,segment.length_squared()),0.0,1.0)
	return at.distance_to(boss_origin+segment*t)<BOSS_CHARGE_WIDTH+radius*0.4

func _boss_tick(a: Dictionary, dt: float) -> void:
	boss_max_health = float(a.max_hp)
	boss_health = maxf(0.0,float(a.hp))
	var fraction := boss_health/maxf(1.0,boss_max_health)
	var next_phase := 3 if fraction<=0.30 else 2 if fraction<=0.65 else 1
	if next_phase>boss_phase:
		boss_phase = next_phase
		_event(a.p,160.0,5)
	if boss_warning>0:
		boss_warning = maxf(0.0,boss_warning-dt)
		if boss_warning<=0:
			if boss_pattern==10:
				var end := boss_charge_end()
				if _charge_hits(pos) and dash_time<=0:
					hp = maxf(0.0,hp-34.0)
					_event(pos,radius*2.0,3)
				_event(end,90.0,4,boss_origin,"dash")
				a.p = end
			if boss_pattern==9:
				for i in range(2):
					if actors.size()>=MAX_ACTORS:
						break
					var at := (boss_origin+Vector2.from_angle(beam_angle+PI*0.5+float(i)*PI)*120.0).clamp(Vector2(50,50),map_size-Vector2(50,50))
					add_actor(at,enemy_extent(0),enemy_health(0)*1.5,1,0)
				_event(boss_origin,130.0,5,Vector2.ZERO,"boss_summon")
			if boss_pattern==8:
				var hit := false
				for at in magma_blast_sites():
					if pos.distance_to(at)<72.0+radius*0.25:
						hit = true
					_event(at,72.0,2,Vector2.ZERO,"magma_blast")
				if hit and dash_time<=0:
					hp = maxf(0.0,hp-30.0)
					_event(pos,radius*2.0,3)
			if boss_pattern==7:
				var hit := false
				for at in frost_blast_sites():
					if pos.distance_to(at)<78.0+radius*0.25:
						hit = true
					_event(at,78.0,2,Vector2.ZERO,"frost_blast")
				if hit and dash_time<=0:
					hp = maxf(0.0,hp-26.0)
					_event(pos,radius*2.0,3)
			if boss_pattern in [5,6]:
				var distance := pos.distance_to(boss_origin)
				if distance>90.0-radius*0.25 and distance<270.0+radius*0.25 and dash_time<=0:
					hp = maxf(0.0,hp-30.0)
					_event(pos,radius*2.0,3)
				_event(boss_origin,270.0,9)
			if boss_pattern==3 or boss_pattern==4:
				var hit := _beam_hits(pos,boss_origin,beam_angle)
				if boss_pattern==4:
					hit = hit or _beam_hits(pos,boss_origin,beam_angle+PI*0.5)
				if hit and dash_time<=0:
					hp = maxf(0.0,hp-32.0)
					_event(pos,radius*2.0,3)
				var axis := Vector2.from_angle(beam_angle)*650.0
				_event(boss_origin+axis,45.0,8,boss_origin-axis)
				if boss_pattern==4:
					axis = axis.orthogonal()
					_event(boss_origin+axis,45.0,8,boss_origin-axis)
			if boss_pattern==0 or boss_pattern==2:
				var extent := 165.0 if boss_pattern==2 else 135.0
				if pos.distance_to(boss_aim)<extent+radius*0.4 and dash_time<=0:
					hp = maxf(0.0,hp-28.0)
					_event(pos,radius*2.0,3)
				_event(boss_aim,extent,2)
			if boss_pattern in [1,2,6]:
				var count := 12 if boss_pattern in [2,6] else 8
				var heading := (boss_aim-boss_origin).angle()
				for i in range(count):
					if shots.size()>=40:
						break
					var aim := Vector2.from_angle(heading+float(i)*TAU/float(count))
					shots.append({"p":boss_origin+aim*56.0,"v":aim*330.0,"life":2.1,"damage":14.0,"boss":true})
				_event(boss_origin,100.0,2)
			boss_recover = 1.65 if boss_pattern in [2,4,6,7,8,10] else 1.15
			boss_attack_cd = (2.5 if boss_phase==1 else 1.8)*(0.8 if expert else 1.0)*(0.8 if danger==2 else 1.0)
		return
	if boss_recover>0:
		boss_recover = maxf(0.0,boss_recover-dt)
		return
	boss_attack_cd = maxf(0.0,boss_attack_cd-dt)
	if boss_attack_cd<=0 and pos.distance_to(a.p)<350.0:
		boss_aim = pos
		boss_origin = a.p
		boss_pattern = (3 if boss_phase==1 else (3 if boss_cycle%2==0 else 1) if boss_phase==2 else 4) if region==1 else (0 if boss_phase==1 else (boss_cycle%2 if boss_phase==2 else 2))
		if region==2:
			boss_pattern = 5 if boss_phase==1 else (5 if boss_cycle%2==0 else 1) if boss_phase==2 else 6
		elif region==3:
			boss_pattern = 4 if boss_phase==1 else (7 if boss_cycle%2==0 else 3) if boss_phase==2 else (7 if boss_cycle%2==0 else 6)
		elif region==4:
			boss_pattern = 8 if boss_phase==1 else (8 if boss_cycle%2==0 else 4) if boss_phase==2 else (8 if boss_cycle%2==0 else 6)
		elif region==5:
			# Glitch Tyrant: crossing laser beams, bullet rings in between.
			boss_pattern = 3 if boss_phase==1 else (4 if boss_cycle%2==0 else 1) if boss_phase==2 else (4 if boss_cycle%2==0 else 6)
		if boss_phase==3:
			boss_final_attacks += 1
		if boss_phase==3 and boss_final_attacks%3==0:
			boss_pattern = 10
		elif boss_phase>=2 and danger>=1 and boss_cycle%4==3:
			boss_pattern = 9
		beam_angle = (boss_aim-boss_origin).angle()
		boss_cycle += 1
		boss_warning = 0.95
		return
	a.p += (pos-Vector2(a.p)).normalized()*(95.0+float(boss_phase-1)*15.0)*dt

func pulse() -> bool:
	if not running or choosing or pulse_cd > 0:
		return false
	pulse_cd = (5.0 if pulse_evolved else 7.0)*(0.75 if ability==5 else 1.0)
	var extent := (235.0 if pulse_evolved else 185.0)+radius
	for a in actors:
		var offset: Vector2 = a.p - pos
		if int(a.kind)!=5 and offset.length() < extent:
			_damage_actor(a,115.0 if pulse_evolved else 85.0)
			if int(a.kind) not in [3,4]:
				a.v += offset.normalized() * 390
	_event(pos,extent,2,Vector2.ZERO,"pulse")
	return true

func tick(delta: float, direction: Vector2) -> void:
	# Bounded substeps preserve movement, cooldowns and collisions on slower devices.
	var remaining := clampf(delta,0.0,0.25)
	while remaining>0.00001 and running and not choosing and not revive_offer:
		var step := minf(remaining,0.05)
		_step(step,direction)
		remaining -= step

func _step(dt: float, direction: Vector2) -> void:
	var hp_before := hp
	phase_left = maxf(0.0,phase_left-dt)
	elapsed += dt
	if elapsed >= time_limit():
		won = (survival and hp>0 and survival_bosses==3) or (defense and hp>0 and defense_core_hp>0.0)
		running = false
		return
	_move_player(dt,direction)
	_station_tick(dt)
	_region_tick(dt)
	dash_cd = maxf(0.0,dash_cd-dt)
	dash_time = maxf(0.0,dash_time-dt)
	pulse_cd = maxf(0.0,pulse_cd-dt)
	cooldown -= dt
	spawn_cd -= dt
	overdrive_left = maxf(0.0,overdrive_left-dt)
	_world_event(dt)
	_aux_weapons(dt)
	_skill_tick(dt)
	combo_time = maxf(0.0,combo_time-dt)
	if combo_time<=0:
		combo = 0
	_contract_tick()
	_blitz_tick(dt)
	_vault_tick()
	if survival:
		_survival_tick()
	elif defense:
		_defense_tick(dt)
		if not running:
			return
	elif (((boss_hunt or weekly_boss) and elapsed>=BOSS_HUNT_TIME) or elapsed>=BOSS_TIME or (contract_done and elapsed>=BOSS_TIME_CONTRACT)) and not boss_spawned and actors.size()<MAX_ACTORS:
		_spawn_enemy(true)
		boss_spawned = true
		boss_health = boss_base()*BOSS_VITALITY*(1.4*float(DANGER_HEALTH[danger]) if expert else 1.0)*threat*level_threat
		overlord = is_overlord_sector(endless, endless_depth)
		if overlord:
			boss_health *= OVERLORD_HEALTH
			for b in actors:
				if int(b.kind)==2:
					b.hp = float(b.hp)*OVERLORD_HEALTH
					b.max_hp = float(b.max_hp)*OVERLORD_HEALTH
		if weekly_boss:
			boss_health *= WEEKLY_BOSS_HEALTH
			for b in actors:
				if int(b.kind)==2:
					b.hp = float(b.hp)*WEEKLY_BOSS_HEALTH
					b.max_hp = float(b.max_hp)*WEEKLY_BOSS_HEALTH
		boss_max_health = boss_health
	if not defense:
		_elite_spawn_tick()
		_carrier_tick()
	if spawn_cd <= 0 and not defense:
		_spawn_enemy()
		spawn_cd = maxf(0.48,2.1-0.25*survival_wave) if survival else maxf(0.65, 2.4 - elapsed * 0.023)*(0.85*float(DANGER_SPAWN[danger]) if expert else 1.0)/(1.0+0.1*float(endless_depth) if endless else 1.0)*(0.7 if _rule(3) else 1.0)*stage_spawn
	if cooldown <= 0:
		_attack()
		cooldown = (0.38 if (weapon & 2)!=0 else 0.48)*(0.55 if overdrive_left>0 else 1.0)
	for a in actors:
		var offset: Vector2 = pos - a.p
		var distance := offset.length()
		var kind: int = a.kind
		if float(a.hp)<=0:
			continue
		if kind == 2:
			_boss_tick(a,dt)
		elif kind == 1 and defense and bool(a.get("td",false)):
			_defense_enemy_tick(a,dt)
		elif kind == 1:
			_enemy_tick(a,dt*1.25 if _rule(TURBO) else dt)
		elif kind==6:
			var direction_x := 1.0 if int(a.art)==0 else -1.0
			var truck_position: Vector2 = a.p
			truck_position.x += direction_x*(23.0 if cargo_jam>0.0 else 92.0)*dt
			if truck_position.x>map_size.x-65.0 or truck_position.x<65.0:
				truck_position.x = clampf(truck_position.x,65.0,map_size.x-65.0)
				a.art = 1-int(a.art)
			a.p = truck_position
		elif kind==5 and distance<radius+30.0:
			a.hp = 0.0
		elif kind == 0 and distance < radius + float(a.r) * 0.6 and radius >= float(a.r) * 1.12:
			a.hp = 0.0
		if kind in [3,4]:
			continue
		a.p = (Vector2(a.p) + Vector2(a.v) * dt).clamp(Vector2(25,25),map_size - Vector2(25,25))
		a.v = Vector2(a.v).move_toward(Vector2.ZERO, 330.0 * dt)
	chain_time = maxf(0.0,chain_time-dt)
	if chain_time<=0.0:
		chain_length = 0
	_tick_shots(dt)
	for i in range(actors.size()-1,-1,-1):
		if float(actors[i].hp) <= 0:
			_kill(i)
	_ability_guard(hp_before)
	if hp <= 0:
		if revive_available and not survival and not defense:
			revive_offer = true
			return
		won = false
		expedition_pending = false
		running = false
	if running and mass >= next_upgrade:
		choosing = true
		next_upgrade += 18
		offers.clear()
		var pool: Array[int] = [0,1,2,3,4,5,6,7]
		if not pulse_evolved:
			pool.append(14)
		if not dash_evolved:
			pool.append(15)
		if (weapon & 1)!=0:
			pool.erase(0)
		if (weapon & 2)!=0:
			pool.erase(1)
		if orbit_blades:
			pool.erase(6)
		if rocket_launcher:
			pool.erase(7)
		var evolutions := available_fusions()
		if not evolutions.is_empty():
			offers.append(evolutions[rng.randi_range(0,evolutions.size()-1)])
		while offers.size()<3:
			var pick := rng.randi_range(0,pool.size()-1)
			offers.append(pool[pick])
			pool.remove_at(pick)
		# Shuffle the three cards, including the guaranteed eligible fusion.
		for i in range(2,0,-1):
			var j := rng.randi_range(0,i)
			var value: int = offers[i]
			offers[i] = offers[j]
			offers[j] = value

func choose(index: int) -> bool:
	if not choosing or not running or index < 0 or index >= offers.size():
		return false
	var upgrade: int = offers[index]
	if upgrade in range(8,14) and not available_fusions().has(upgrade):
		return false
	match upgrade:
		0: weapon = weapon | 1
		1: weapon = weapon | 2
		2: damage += 12.0
		3: hp = minf(100.0,hp+40.0)
		4: speed += 38.0
		5: pulse_cd = 0.0
		6: orbit_blades = true
		7: rocket_launcher = true
		8: fusions |= FUSION_ARC
		9: fusions |= FUSION_SIEGE
		10: fusions |= FUSION_CYCLONE
		11: fusions |= FUSION_HALO
		12: fusions |= FUSION_THUNDER
		13: fusions |= FUSION_ORBITAL
		14:
			if pulse_evolved:
				return false
			pulse_evolved = true
			pulse_cd = minf(pulse_cd,5.0)
		15:
			if dash_evolved:
				return false
			dash_evolved = true
			dash_cd = minf(dash_cd,2.5)
		_: return false
	if upgrade in range(8,14):
		_event(pos,radius*3.0,5,Vector2.ZERO,"fusion")
	choosing = false
	return true

func revive() -> bool:
	if not revive_offer:
		return false
	revive_offer = false
	revive_available = false
	hp = 70.0
	energy = 100
	# Shove nearby enemies away and give a short dash of invulnerability-like breathing room.
	for a in actors:
		if int(a.kind)==1:
			var away: Vector2 = Vector2(a.p)-pos
			a.p = (pos+away.normalized()*maxf(away.length(),320.0)).clamp(Vector2(40,40),map_size-Vector2(40,40))
	_event(pos,220,2,Vector2.ZERO,"pulse")
	return true

func decline_revive() -> void:
	if not revive_offer:
		return
	revive_offer = false
	revive_available = false
	won = false
	expedition_pending = false
	running = false

static func workshop_cost(level: int) -> int:
	return roundi(1500.0*pow(1.6,level))

# Master core: opens when all lines are finished and then goes on for a long time. Every level gives
# more damage and less damage taken. Paid with coins and with boss cores, which only bosses drop.
const MASTER_MAX := 100
const MASTER_DAMAGE := 0.015
const MASTER_GUARD := 0.01

static func master_cost(level: int) -> Dictionary:
	return {"coins":50000+5000*level,"cores":4+int(level/10)}

static func master_open(levels: Array) -> bool:
	return levels.size()>=WORKSHOP_LINES and levels.all(func(level) -> bool: return int(level)>=WORKSHOP_MAX)

static func master_ready(data: Dictionary) -> bool:
	var level := int(data.get("eater_master",0))
	if level>=MASTER_MAX or not master_open(data.get("eater_workshop",[])):
		return false
	var cost := master_cost(level)
	return int(data.get("coins",0))>=int(cost.coins) and int((data.get("hero",{}) as Dictionary).get("cores",0))>=int(cost.cores)

static func master_buy(data: Dictionary) -> bool:
	if not master_ready(data):
		return false
	var level := int(data.get("eater_master",0))
	var cost := master_cost(level)
	data.coins = int(data.coins)-int(cost.coins)
	data.hero.cores = int(data.hero.cores)-int(cost.cores)
	data.eater_master = level+1
	return true

func apply_workshop(levels: Array, master: int = 0) -> void:
	if not running or elapsed>0.0 or workshop_applied or endless_daily:
		return
	workshop_applied = true
	var lv: Array[int] = []
	for i in range(WORKSHOP_LINES):
		lv.append(clampi(int(levels[i]) if i<levels.size() else 0,0,WORKSHOP_MAX))
	damage *= 1.0+0.05*float(lv[0])
	speed *= 1.0+0.03*float(lv[1])
	energy = mini(100,energy+8*lv[2])
	coin_bonus = 0.06*float(lv[3])
	workshop_guard = WORKSHOP_GUARD*float(lv[4])
	if master>0 and master_open(levels):
		var core := float(mini(master,MASTER_MAX))
		damage *= 1.0+MASTER_DAMAGE*core
		workshop_guard = 1.0-(1.0-workshop_guard)/(1.0+MASTER_GUARD*core)

# What the equipped gear does in World Eater, in percent of the base values (shown on the hero screen).
static func gear_effect(hero: Dictionary) -> Dictionary:
	var exact := gear_percent(hero)
	return {"damage":roundi(exact.damage),"guard":roundi(exact.guard),"coins":roundi(exact.coins)}

static func gear_percent(hero: Dictionary) -> Dictionary:
	var sets := Hero.set_bonuses(hero)
	var damage_points := (Hero.points(hero,0)+float(sets.damage))
	var guard_points := (Hero.points(hero,1)+float(sets.special))
	var coin_points := (Hero.points(hero,2)+float(sets.coins))
	return {"damage":100.0*GEAR_DAMAGE_PER_POINT*damage_points/18.0,"guard":100.0*_softened(guard_points,0.003,GEAR_GUARD_CAP),"coins":100.0*_softened(coin_points,0.01,GEAR_COIN_CAP)}

# Full value up to the mark, 40 percent of it after that: every paid upgrade does something. With a
# hard cap Mythic armor and the last socket levels had no effect at all.
static func _softened(points: float, each: float, mark: float) -> float:
	return minf(mark,points*each)+maxf(0.0,points*each-mark)*0.4

func apply_gear(hero: Dictionary) -> bool:
	if not running or elapsed>0.0 or gear_applied or endless_daily:
		return false
	gear_applied = true
	var sets := Hero.set_bonuses(hero)
	damage += GEAR_DAMAGE_PER_POINT*(Hero.points(hero,0)+float(sets.damage))
	gear_guard = _softened((Hero.points(hero,1)+float(sets.special)),0.003,GEAR_GUARD_CAP)
	coin_bonus += _softened((Hero.points(hero,2)+float(sets.coins)),0.01,GEAR_COIN_CAP)
	return true

# Trophies: a little damage for every level reached (core/trophies.gd). Daily Endless stays equal for all.
func apply_trophies(state: Variant) -> void:
	if not running or elapsed>0.0 or trophies_applied or endless_daily:
		return
	trophies_applied = true
	damage *= 1.0+Trophies.damage_bonus(state)

func cancel() -> void:
	expedition_pending = false
	running = false
	choosing = false
	settled = true

# A loss pays LOSS_COIN_BASE (below a region win), growing with the arenas cleared;
# only a win earns the full cap, so winning always pays more than losing.
const LOSS_COIN_BASE := 7500.0
func _reward_progress() -> float:
	return 1.0 if won or endless else float(expedition_clears)/float(maxi(1,expedition_length)) if expedition else 0.0

# Coins this run pays if it ends now (used by settle and by the extract preview).
func coin_payout() -> int:
	var extended := expedition and expedition_length==5 and not boss_hunt
	var coin_cap := roundi(lerpf(LOSS_COIN_BASE,50000.0 if extended else 30000.0 if expedition else 10000.0,_reward_progress()))
	var coins := mini(coin_cap,score+(8500 if extended and won else 4500 if expedition and won else 1500 if won else 0))
	if endless:
		coins = mini(10000+12000*expedition_clears,score+2500*expedition_clears)
	if expert:
		var factor := float(DANGER_REWARD[danger])
		coins = mini(roundi(10000*factor),roundi(coins*factor))
	return roundi(coins*(1.0+coin_bonus)*mode_reward())

func settle(data: Dictionary) -> Dictionary:
	if running or settled or expedition_pending:
		return {}
	settled = true
	var reward := _settle_run(data)
	if mode_stage>0:
		data.arena_levels = ArenaLevels.clean(data.get("arena_levels",{}))
		var left := defense_core_hp/DEFENSE_CORE_HP if defense else hp/100.0
		reward["stage"] = ArenaLevels.record(data.arena_levels,mode_row,mode_stage,ArenaLevels.stars_left(won,left))
		reward.stage["stage"] = mode_stage
	if data.get("trophies") is Dictionary:
		reward["trophies"] = Trophies.add(data,tally)
		var before := int(data.coins)
		data.coins = mini(1000000000000,before+int(reward.trophies.coins))
		reward.coins = int(reward.coins)+int(data.coins)-before
	return reward

func _settle_run(data: Dictionary) -> Dictionary:
	if survival:
		return _settle_survival(data)
	if defense:
		return _settle_defense(data)
	if weekly_boss:
		return _settle_weekly_boss(data)
	if not expert:
		data.eater_best = maxi(int(data.get("eater_best",0)),score)
	if won and not expert:
		data.eater_wins = mini(1000000000,int(data.get("eater_wins",0))+1)
	# Boss Hunt is shorter than the Grand Expedition, so it pays like a regular expedition.
	var extended := expedition and expedition_length==5 and not boss_hunt
	if dungeon:
		data.eater_dungeon_best = maxi(int(data.get("eater_dungeon_best",0)),score)
		data.eater_dungeon_floors = maxi(int(data.get("eater_dungeon_floors",0)),expedition_clears)
		if won:
			data.eater_dungeon_wins = mini(1000000000,int(data.get("eater_dungeon_wins",0))+1)
	if endless_daily:
		if int(data.get("eater_daily_day",0))!=daily_day:
			data.eater_daily_day = daily_day
			data.eater_daily_best = 0
			data.eater_daily_score = 0
		data.eater_daily_best = maxi(int(data.eater_daily_best),expedition_clears)
		data.eater_daily_score = maxi(int(data.eater_daily_score),score)
	if endless:
		data.eater_endless_best = maxi(int(data.get("eater_endless_best",0)),expedition_clears)
		data.eater_endless_score = maxi(int(data.get("eater_endless_score",0)),score)
	elif expedition and not dungeon:
		var best_key := "eater_hunt_best" if boss_hunt else "eater_grand_best" if extended else "eater_expedition_best"
		var wins_key := "eater_hunt_wins" if boss_hunt else "eater_grand_wins" if extended else "eater_expedition_wins"
		data[best_key] = maxi(int(data.get(best_key,0)),score)
		if won:
			data[wins_key] = mini(1000000000,int(data.get(wins_key,0))+1)
	var chest := won or (expedition and extracted) or (endless and expedition_clears>0)
	var progress := _reward_progress()
	var coins := coin_payout()
	var stage_result := {}
	if arena_stage>0 and not expedition and not endless:
		coins = roundi(float(coins)*ArenaLevels.reward_factor(arena_stage))
		data.arena_levels = ArenaLevels.clean(data.get("arena_levels",{}))
		stage_result = ArenaLevels.record(data.arena_levels,region,arena_stage,ArenaLevels.stars_for(won,contract_done,hp/100.0))
		stage_result["stage"] = arena_stage
	var xp_cap := roundi(lerpf(350.0,1500.0 if extended else 900.0 if expedition else 350.0,progress))
	var xp := mini(xp_cap,mass*3+(500 if extended and won else 300 if expedition and won else 100 if won else 0))
	xp = roundi(xp*mode_reward())
	if expert:
		var factor := float(DANGER_REWARD[danger])
		xp = mini(roundi(350*factor),roundi(xp*factor))
	var before_coins := int(data.coins)
	data.coins = mini(1000000000000,before_coins+coins)
	Hero.earn(data.hero,xp,chest)
	var bonus_chest := extended and won
	if bonus_chest:
		Hero.earn(data.hero,0,true)
	var crystals := (9 if extended else 5 if expedition else 3 if expert else 2) if won else expedition_clears if extended and extracted else 1 if expedition and extracted else 0
	var scrap := (40 if extended else 20 if expedition else 12 if expert else 8) if won else expedition_clears*5 if extended and extracted else 5 if expedition and extracted else 0
	var old_crystals := int(data.hero.crystals)
	var old_scrap := int(data.hero.scrap)
	crystals = roundi(crystals*mode_reward())
	scrap = roundi(scrap*mode_reward())
	var extra := dungeon_loot()
	Hero.add_crystals(data.hero,crystals+int(extra.crystals))
	Hero.add_scrap(data.hero,scrap+int(extra.scrap))
	var old_cores := int(data.hero.get("cores",0))
	Hero.add_cores(data.hero,boss_cores())
	var cores := int(data.hero.cores)-old_cores
	crystals = int(data.hero.crystals)-old_crystals
	scrap = int(data.hero.scrap)-old_scrap
	Pass.earn_run(data.destroyer_pass,mini(420 if extended else 260 if expedition else 100,mass+(160 if extended and won else 90 if expedition and won else 30 if won else 0)))
	data.eater_career = Career.clean(data.get("eater_career",{}))
	var unlocks := Career.record(data.eater_career,{"bosses":expedition_clears if expedition else int(won),"elites":expedition_elites+elite_kills,"stations":expedition_stations+stations_captured,"expeditions":int(expedition and won),"best_mass":mass,"kit":loadout,"won":won,"hero_xp":hero_xp(),"best_chain":best_chain,"blitz":blitz_done,"cores":boss_cores()})
	var mastery: Dictionary = {"coins":0,"medals":[]}
	if not expedition:
		mastery = Career.record_region(data.eater_career,region,{"won":won,"expert":expert,"danger":danger,"score":score,"elites":elite_kills,"stations":stations_captured})
	data.coins = mini(1000000000000,int(data.coins)+int(mastery.coins))
	return {"coins":int(data.coins)-before_coins,"xp":xp,"chest":chest,"bonus_chest":bonus_chest,"expedition":expedition,"clears":expedition_clears,"unlocks":unlocks,"medals":mastery.medals,"mastery_coins":mastery.coins,"crystals":crystals,"scrap":scrap,"cores":cores,"destroyed":expedition_destroyed+destroyed,"stage":stage_result}

# Stage runs: tougher enemies and boss (threat), set right after start().
# Stages of the challenge modes, set right after start_dungeon() and the others. Endless, the weekly
# boss and the duel have none: they are measured by score.
func apply_mode_stage(stage: int) -> void:
	if endless or weekly_boss or defense_endless:
		return
	var name := "survival" if survival else "defense" if defense else "adventure" if adventure else "dungeon" if dungeon else "hunt" if boss_hunt else "grand" if expedition and expedition_length==5 else ""
	if name=="":
		return
	mode_row = ArenaLevels.REGIONS+ArenaLevels.MODES.find(name)
	mode_stage = clampi(stage,1,ArenaLevels.MODE_STAGES)
	level_threat = ArenaLevels.mode_threat(mode_row,mode_stage)
	stage_hurt = ArenaLevels.mode_hurt(mode_row,mode_stage)
	stage_spawn = ArenaLevels.mode_spawn(mode_row,mode_stage)

func mode_reward() -> float:
	return ArenaLevels.mode_reward(mode_stage) if mode_stage>0 else 1.0

# Until the very first win hits hurt less, so nobody is stuck before the workshop opens up.
const FIRST_WIN_HURT := 0.65
func apply_stage(stage: int, before_first_win: bool = false) -> void:
	arena_stage = clampi(stage,1,ArenaLevels.LAST_STAGE)
	threat = ArenaLevels.threat(arena_stage)
	stage_hurt = ArenaLevels.hurt(arena_stage)*(FIRST_WIN_HURT if before_first_win else 1.0)
	stage_spawn = ArenaLevels.spawn_factor(arena_stage)
	var rules := ArenaLevels.twists(region,arena_stage)
	# The second rule first, so that the first one stays in "mutator".
	for i in range(rules.size()-1,-1,-1):
		_apply_mutator(rules[i])
	mutator_two = rules[1] if rules.size()>1 else -1
	if _rule(ELITE_HUNT):
		elite_next = 10.0
	if _rule(TURBO):
		speed *= 1.15

# Hero XP for the kit played: growth plus a bonus per boss.
func hero_xp() -> int:
	var bosses := survival_bosses if survival else expedition_clears if expedition else int(won)
	return mini(2000,mass+60*bosses)

# One boss core per boss defeated, more on harder settings.
func boss_cores() -> int:
	var bosses := survival_bosses if survival else expedition_clears if expedition else int(won)
	return roundi(bosses*((ArenaLevels.cores(arena_stage) if arena_stage>0 and not expedition else 1)+(1 if expert else 0)+danger)*mode_reward())

func _settle_weekly_boss(data: Dictionary) -> Dictionary:
	var state := weekly_boss_clean(data.get("weekly_boss",{}))
	if int(state.week)!=weekly_week:
		state = {"week":weekly_week,"best":0,"tiers":0}
	var dealt := roundi(weekly_damage())
	state.best = maxi(int(state.best),dealt)
	var fraction := weekly_fraction()
	var newly: Array[int] = []
	var before := int(data.coins)
	var old_crystals := int(data.hero.crystals)
	var old_scrap := int(data.hero.scrap)
	var old_cores := int(data.hero.get("cores",0))
	var chests := 0
	for t in range(WEEKLY_BOSS_TIERS.size()):
		if fraction>=float(WEEKLY_BOSS_TIERS[t])-0.0001 and (int(state.tiers)&(1<<t))==0:
			state.tiers = int(state.tiers)|(1<<t)
			newly.append(t)
			var grant: Dictionary = WEEKLY_BOSS_REWARDS[t]
			data.coins = mini(1000000000000,int(data.coins)+int(grant.coins))
			Hero.add_scrap(data.hero,int(grant.scrap))
			Hero.add_crystals(data.hero,int(grant.crystals))
			Hero.add_cores(data.hero,int(grant.cores))
			chests += int(grant.chests)
	data.weekly_boss = state
	var coins := roundi(float(mini(WEEKLY_BOSS_BASE_COINS,score))*(1.0+coin_bonus))
	data.coins = mini(1000000000000,int(data.coins)+coins)
	var xp := mini(500,mass*3+roundi(300.0*fraction))
	Hero.earn(data.hero,xp,chests>0)
	Pass.earn_run(data.destroyer_pass,mini(200,mass+roundi(100.0*fraction)))
	data.eater_career = Career.clean(data.get("eater_career",{}))
	var unlocks := Career.record(data.eater_career,{"bosses":int(won),"elites":elite_kills,"stations":stations_captured,"best_mass":mass,"kit":loadout,"won":won,"hero_xp":hero_xp(),"best_chain":best_chain,"blitz":blitz_done,"cores":0})
	return {"coins":int(data.coins)-before,"xp":xp,"chest":chests>0,"bonus_chest":false,"expedition":false,"clears":int(won),"unlocks":unlocks,"medals":[],"mastery_coins":0,"crystals":int(data.hero.crystals)-old_crystals,"scrap":int(data.hero.scrap)-old_scrap,"cores":int(data.hero.cores)-old_cores,"destroyed":destroyed,"weekly_tiers":newly,"weekly_damage":dealt,"weekly_percent":roundi(100.0*fraction)}

func _settle_defense(data: Dictionary) -> Dictionary:
	var held := defense_waves_held()
	data.defense_best = maxi(int(data.get("defense_best",0)),score)
	if defense_endless:
		data.defense_endless_best = clampi(maxi(int(data.get("defense_endless_best",0)),held),0,1000)
	else:
		data.defense_wave_best = clampi(maxi(int(data.get("defense_wave_best",0)),held),0,DEFENSE_WAVES)
		if won:
			data.defense_wins = mini(1000000000,int(data.get("defense_wins",0))+1)
	var before := int(data.coins)
	# Endless pays by waves held (full rewards from wave 10); a normal defense by waves out of 5.
	var progress := 1.0 if won else clampf(float(held)/(10.0 if defense_endless else float(DEFENSE_WAVES)),0.0,1.0)
	var coins := mini(roundi(lerpf(LOSS_COIN_BASE,30000.0,progress)),score+(8000 if won else 0))
	coins = roundi(coins*mode_reward())
	var xp := mini(roundi(lerpf(300.0,1000.0,progress)),mass*3+80*held+(250 if won else 0))
	xp = roundi(xp*mode_reward())
	data.coins = mini(1000000000000,before+coins)
	Hero.earn(data.hero,xp,won)
	var old_crystals := int(data.hero.crystals)
	var old_scrap := int(data.hero.scrap)
	Hero.add_crystals(data.hero,roundi((5 if won else held)*mode_reward()))
	Hero.add_scrap(data.hero,roundi((25 if won else 4*held)*mode_reward()))
	Pass.earn_run(data.destroyer_pass,mini(300,mass+40*held+(100 if won else 0)))
	data.eater_career = Career.clean(data.get("eater_career",{}))
	var unlocks := Career.record(data.eater_career,{"bosses":0,"elites":elite_kills,"stations":0,"best_mass":mass,"kit":loadout,"won":won,"hero_xp":hero_xp(),"best_chain":best_chain,"blitz":blitz_done,"cores":0})
	return {"coins":int(data.coins)-before,"xp":xp,"chest":won,"bonus_chest":false,"expedition":false,"clears":held,"unlocks":unlocks,"medals":[],"mastery_coins":0,"crystals":int(data.hero.crystals)-old_crystals,"scrap":int(data.hero.scrap)-old_scrap,"cores":0,"destroyed":destroyed}

func _settle_survival(data: Dictionary) -> Dictionary:
	data.survival_best = maxi(int(data.get("survival_best",0)),score)
	data.survival_boss_best = maxi(int(data.get("survival_boss_best",0)),survival_bosses)
	if won:
		data.survival_wins = mini(1000000000,int(data.get("survival_wins",0))+1)
	var before := int(data.coins)
	# Like expeditions: the cap grows with bosses beaten, only a full survival pays 40 000.
	var survival_progress := 1.0 if won else clampf(float(survival_bosses)/3.0,0.0,1.0)
	var coins := mini(roundi(lerpf(LOSS_COIN_BASE,40000.0,survival_progress)),score+(10000 if won else 0))
	coins = roundi(coins*mode_reward())
	var xp := mini(roundi(lerpf(350.0,1200.0,survival_progress)),mass*3+100*survival_bosses+(250 if won else 0))
	xp = roundi(xp*mode_reward())
	var crystals := roundi((6 if won else survival_bosses)*mode_reward())
	var scrap := roundi((30 if won else 5*survival_bosses)*mode_reward())
	data.coins=mini(1000000000000,before+coins)
	Hero.earn(data.hero,xp,won)
	if won:
		Hero.earn(data.hero,0,true)
	var old_crystals := int(data.hero.crystals)
	var old_scrap := int(data.hero.scrap)
	Hero.add_crystals(data.hero,crystals)
	Hero.add_scrap(data.hero,scrap)
	var old_cores := int(data.hero.get("cores",0))
	Hero.add_cores(data.hero,boss_cores())
	Pass.earn_run(data.destroyer_pass,mini(350,mass+50*survival_bosses+(100 if won else 0)))
	data.eater_career=Career.clean(data.get("eater_career",{}))
	var unlocks := Career.record(data.eater_career,{"bosses":survival_bosses,"elites":elite_kills,"stations":stations_captured,"best_mass":mass,"kit":loadout,"won":won,"hero_xp":hero_xp(),"best_chain":best_chain,"blitz":blitz_done,"cores":boss_cores()})
	return {"coins":int(data.coins)-before,"xp":xp,"chest":won,"bonus_chest":won,"expedition":false,"clears":survival_bosses,"unlocks":unlocks,"medals":[],"mastery_coins":0,"crystals":int(data.hero.crystals)-old_crystals,"scrap":int(data.hero.scrap)-old_scrap,"cores":int(data.hero.cores)-old_cores,"destroyed":destroyed}
