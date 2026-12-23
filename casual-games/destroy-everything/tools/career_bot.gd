extends SceneTree
# Career bot: plays a whole save headless, run after run, and spends the loot like a player would
# (rewards, chests, gear, workshop, talents, next stage). Prints how strength and win rate develop,
# so too easy, too slow or empty stretches show up. Starts from a new save and never writes to disk.
# Run: godot --headless --path . --script res://tools/career_bot.gd -- RUNS SKILL SEED RUNS_PER_DAY
# KEEP=file writes the state at the end as JSON, FROM=file goes on from there (long careers in parts).
const Store = preload("res://core/progress_store.gd")
const Hero = preload("res://core/hero_progress.gd")
const WE = preload("res://core/world_eater.gd")
const Levels = preload("res://core/arena_levels.gd")
const Unlocks = preload("res://core/unlocks.gd")
const Power = preload("res://core/power.gd")
const Trophies = preload("res://core/trophies.gd")
const Pass = preload("res://core/destroyer_pass.gd")
const Login = preload("res://core/login_calendar.gd")
const Career = preload("res://core/eater_career.gd")
const Event = preload("res://core/weekly_event.gd")
const Bot = preload("res://tools/balance_bot.gd")
# Region -> index in the mode picker (for the unlock rules).
const REGION_MODE := [0,1,2,4,5,16]
const FIRST_DAY := 20800
var bot
var data: Dictionary
var rng := RandomNumberGenerator.new()
var marks := {}
var lost_in := {}

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var runs := int(a[0]) if a.size()>0 else 100
	var skill := float(a[1]) if a.size()>1 else 0.8
	rng.seed = int(a[2]) if a.size()>2 else 1
	var per_day := int(a[3]) if a.size()>3 else 8
	bot = Bot.new()
	bot.rng.seed = rng.seed
	data = Store.load_state()
	if int(data.eater_wins)>0 or int(data.hero.xp)>0:
		print("CAREER needs an empty user:// folder")
		quit(1)
		return
	if OS.get_environment("FROM")!="":
		_from(OS.get_environment("FROM"))
	if a.size()>4 and a[4]=="masters":
		_masters(skill)
		quit()
		return
	if a.size()>4 and a[4]=="modes":
		_modes(runs,skill,per_day)
		quit()
		return
	if a.size()>4 and a[4]=="matrix":
		_matrix(runs,skill,per_day)
		quit()
		return
	print("CAREER skill %.2f seed %d, %d runs a day" % [skill,int(rng.seed),per_day])
	print(" runs | won | time up | hp left | boss s | min | hero power     workshop | stages stars | coins scrap cryst cores | gear")
	var block := {"n":0,"won":0,"hp":0.0,"boss":0.0,"t":0.0,"late":0}
	var minutes := 0.0
	var first := maxi(FIRST_DAY,int(data.daily_day)+1)
	for i in range(runs):
		var day := first+int(i/per_day)
		Store.daily_sync(data,day)
		Store.weekly_sync(data,day)
		Login.claim(data,day)
		var pick := _pick()
		var run := _prepare(rng.randi(),pick[0],pick[1])
		var fight := _play(run,skill)
		run.settle(data)
		var key := "%d/%d" % pick
		losses = 0 if run.won or losses>=3 else losses+1
		lost_in[key] = 0 if run.won else int(lost_in.get(key,0))+1
		Store.record_eater_missions(data,day,run.destroyed,run.won,1 if run.won else 0,run.overdrives_used,{"enemies":run.kills,"chain":run.best_chain,"elites":run.elite_kills,"vaults":int(run.vault_opened),"stars":Levels.stars_left(run.won,run.hp/100.0)})
		Event.record(data,day,{"mode":REGION_MODE[pick[0]],"destroyed":run.destroyed,"kills":run.elite_kills,"bosses":int(run.won),"elites":run.elite_kills})
		_spend(day)
		minutes += (run.elapsed+20.0)/60.0
		block.n += 1
		block.won += int(run.won)
		block.hp += run.hp if run.won else 0.0
		block.boss += fight
		block.t += run.elapsed
		block.late += int(not run.won and run.hp>0)
		_marks(i+1,minutes)
		if block.n==10 or i==runs-1:
			print("     trophies %d" % Trophies.levels(data.trophies))
			_line(i+1,block,minutes)
			block = {"n":0,"won":0,"hp":0.0,"boss":0.0,"t":0.0,"late":0}
	print("MILESTONES (run, minutes played incl. menus):")
	for name in marks:
		print("  %-28s run %3d  %4d min" % [name,marks[name][0],marks[name][1]])
	print("TROPHIES %d/%d levels, +%.1f %% damage: %s" % [Trophies.levels(data.trophies),Trophies.max_levels(),100.0*Trophies.damage_bonus(data.trophies),", ".join(Trophies.ENTRIES.keys().map(func(id: String) -> String: return "%s %d (%d)" % [id,Trophies.count(data.trophies,id),Trophies.level(data.trophies,id)]))])
	if OS.get_environment("KEEP")!="":
		FileAccess.open(OS.get_environment("KEEP"),FileAccess.WRITE).store_string(JSON.stringify(data))
	quit()

# The state of an earlier part, cleaned like a save file.
func _from(path: String) -> void:
	DirAccess.copy_absolute(path,ProjectSettings.globalize_path(Store.PATH))
	data = Store.load_state()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Store.PATH))

# Win rate of the master stages by level of the master core. CORES=0,25 and STAGES=20,30 pick the cells.
func _masters(skill: float) -> void:
	var cores := [0,10,25,50,100] if OS.get_environment("CORES")=="" else Array(OS.get_environment("CORES").split(",")).map(func(s: String) -> int: return int(s))
	var stages := [20,21,25,30,35,40,50,60] if OS.get_environment("STAGES")=="" else Array(OS.get_environment("STAGES").split(",")).map(func(s: String) -> int: return int(s))
	for core in cores:
		data.eater_master = core
		var line := "CORE %3d power %5d |" % [core,Power.total(data)]
		for stage in stages:
			var won := 0
			for n in range(18):
				var trial := _prepare(rng.randi(),n%Levels.REGIONS,stage)
				_play(trial,skill)
				won += int(trial.won)
			line += "  %d: %3d%%" % [stage,roundi(100.0*won/18.0)]
		print(line)

# Plays one run like a person: looks every 0.3 s, acts on what was there one look ago, and with
# (1 - skill) does not notice a danger and just drives to the next target. Returns the boss fight time.
const LOOK := 3
func _play(run, skill: float) -> float:
	var step := 0
	var boss_at := -1.0
	var seen := Vector2.ZERO
	var hold := Vector2.ZERO
	var careful := true
	while run.running and step<4000:
		if run.revive_offer: run.decline_revive()
		if run.choosing: run.choose(rng.randi_range(0,run.offers.size()-1))
		if step%LOOK==0:
			hold = seen
			careful = rng.randf()<skill
			seen = bot._bot_dir(run) if careful else _greedy(run)
			if careful and run.boss_warning>0 and run.boss_warning<0.35: run.dash()
			if run.pulse_cd<=0 and rng.randf()<0.3+0.5*skill: run.pulse()
			if run.energy>=100 and rng.randf()<0.3+0.5*skill: run.activate_overdrive()
		run.tick(0.1,hold)
		step += 1
		if boss_at<0.0 and run.boss_spawned: boss_at = run.elapsed
	return run.elapsed-boss_at if boss_at>=0.0 else 0.0

func _greedy(run) -> Vector2:
	var best := Vector2.ZERO
	var near := 1e9
	for a in run.actors:
		var kind := int(a.kind)
		if float(a.hp)<=0.0 or (kind==0 and run.radius<float(a.r)*1.12):
			continue
		var d: float = run.pos.distance_to(a.p)
		if d<near:
			near = d
			best = Vector2(a.p)-run.pos
	return best.normalized()

# Like a player: go on in the same arena while it works, try a lost stage a second time, then move to the
# arena with the lowest open stage. With everything won: the stage with the fewest stars.
# After three losses in a row: one easier stage that is already won, for coins and boss cores.
var here := 0
var losses := 0
func _pick() -> Array:
	if losses>=3:
		var easy := []
		var most := 0
		for region in range(Levels.REGIONS):
			for stage in range(1,Levels.open_stage(data.arena_levels,region)+1):
				var asked := Levels.recommended(stage,region)
				if Levels.stars(data.arena_levels,region,stage)>0 and asked>most and asked<=0.9*Power.total(data):
					most = asked
					easy = [region,stage]
		if not easy.is_empty():
			return easy
	var best := []
	var best_value := 1e9
	for region in range(Levels.REGIONS):
		if not Unlocks.mode_unlocked(data,REGION_MODE[region]):
			continue
		for stage in range(1,Levels.open_stage(data.arena_levels,region)+1):
			var stars := Levels.stars(data.arena_levels,region,stage)
			var lost := int(lost_in.get("%d/%d" % [region,stage],0))
			var value := float(stage)+float(region)*0.1
			if stars==0:
				value += 15.0*floorf(lost/2.0) - (100.0 if region==here and lost<2 else 0.0)
			else:
				value += 200.0+30.0*stars
			if value<best_value:
				best_value = value
				best = [region,stage]
	here = best[0]
	return best

# Win rate by combat power and stage: the numbers behind "recommended power".
func _matrix(runs: int, skill: float, per_day: int) -> void:
	var stages := [1,3,5,8,11,14,17,20] if OS.get_environment("STAGES")=="" else Array(OS.get_environment("STAGES").split_floats(",")).map(func(s: float) -> int: return int(s))
	print("MATRIX skill %.2f: win rate by power and stage (16 runs each)" % skill)
	print("POW run power | "+" ".join(stages.map(func(s: int) -> String: return "%4d" % s)))
	for i in range(runs+1):
		if i in [0,4,10,20,40,70,110,160]:
			var line := "POW %3d %5d |" % [i,Power.total(data)]
			for stage in stages:
				var won := 0
				for n in range(16):
					var trial := _prepare(rng.randi(),n%Levels.REGIONS,stage)
					_play(trial,skill)
					won += int(trial.won)
				line += " %3d%%" % roundi(100.0*won/16.0)
			print(line)
		var pick := _pick()
		var run := _prepare(rng.randi(),pick[0],pick[1])
		_play(run,skill)
		run.settle(data)
		lost_in["%d/%d" % pick] = 0 if run.won else 2
		_spend(FIRST_DAY+int(i/per_day))

# How the other modes go at the same combat power: won share, and how far a run gets on average.
func _modes(runs: int, skill: float, per_day: int) -> void:
	var names := ["adventure","dungeon","grand","hunt","survival","defense","weekly","endless","expert","hardcore","nightmare"]
	if OS.get_environment("MODES")!="":
		names = Array(OS.get_environment("MODES").split(","))
	var levels := [1] if OS.get_environment("STAGES")=="" else Array(OS.get_environment("STAGES").split_floats(",")).map(func(s: float) -> int: return int(s))
	print("MODES skill %.2f (won, average progress; 12 runs each)" % skill)
	for i in range(runs+1):
		if i in [2,20,60,130]:
			for mode_try in range(names.size()*levels.size()):
				var mode: String = names[int(mode_try/levels.size())]
				var level: int = levels[mode_try%levels.size()]
				var won := 0
				var far := 0.0
				var hp_left := 0.0
				var length := 0.0
				for n in range(12):
					var trial := WE.new()
					var seed_value := rng.randi()
					match mode:
						"adventure": trial.start_adventure(seed_value)
						"dungeon": trial.start_dungeon(seed_value)
						"grand": trial.start_expedition(seed_value,true)
						"hunt": trial.start_boss_hunt(seed_value)
						"survival": trial.start_survival(seed_value)
						"defense": trial.start_defense(seed_value)
						"weekly": trial.start_weekly_boss(3000+n)
						"endless": trial.start_endless(seed_value)
						_:
							trial.start(seed_value,n%Levels.REGIONS)
							trial.apply_stage(1)
							trial.expert = true
							trial.danger = ["expert","hardcore","nightmare"].find(mode)
					trial.apply_mode_stage(level)
					if trial.mode_stage>0 and OS.get_environment("TUNE")!="":
						_tune(trial,level)
						trial.level_threat = trial.threat
						trial.threat = 1.0
					trial.apply_loadout(0,data.eater_career)
					trial.apply_workshop(data.eater_workshop,int(data.eater_master))
					trial.apply_gear(data.hero)
					trial.apply_skills(data.hero)
					trial.apply_trophies(data.trophies)
					_play(trial,skill)
					while trial.expedition_pending and trial.expedition_clears<25:
						var ways: Array = trial.adventure_options() if trial.adventure else [0,1,2]
						if not trial.advance_expedition(int(ways[rng.randi_range(0,ways.size()-1)]) if not trial.adventure else rng.randi_range(0,ways.size()-1)):
							break
						_play(trial,skill)
					won += int(trial.won and not trial.expedition_pending)
					hp_left += trial.hp/12.0
					length += (trial.expedition_time+trial.elapsed)/12.0
					far += (trial.weekly_fraction() if trial.weekly_boss else float(trial.survival_bosses) if trial.survival else float(trial.defense_waves_held()) if trial.defense else float(trial.expedition_clears) if trial.expedition else float(trial.won))/12.0
				print("MODE %5d %-10s stage %2d won %3d%%  progress %5.1f  hp %3.0f  %4.0f s" % [Power.total(data),mode,level,roundi(100.0*won/12.0),far,hp_left,length])
		var pick := _pick()
		var run := _prepare(rng.randi(),pick[0],pick[1])
		_play(run,skill)
		run.settle(data)
		lost_in["%d/%d" % pick] = 0 if run.won else 2
		_spend(FIRST_DAY+int(i/per_day))

func _prepare(seed_value: int, region: int, stage: int) -> WE:
	var run := WE.new()
	run.start(seed_value,region)
	run.apply_stage(stage,int(data.eater_wins)==0)
	_tune(run,stage)
	run.apply_loadout(0,data.eater_career)
	run.apply_workshop(data.eater_workshop,int(data.eater_master))
	run.apply_gear(data.hero)
	run.apply_skills(data.hero)
	run.apply_trophies(data.trophies)
	return run

# Try other difficulty curves without touching the game: TUNE=hurt,health,spawn per stage.
func _tune(run, stage: int) -> void:
	var tune := OS.get_environment("TUNE")
	if tune=="":
		return
	var step := tune.split_floats(",")
	run.stage_hurt = 1.0+step[0]*float(stage-1)
	run.threat = 1.0+step[1]*float(stage-1)
	run.stage_spawn = 1.0/(1.0+step[2]*float(stage-1))

func _spend(day: int) -> void:
	Store.claim_all_rewards(data,day)
	while int(data.hero.chests)>0:
		var got := Hero.open_chest(data.hero,rng.randi_range(0,99),rng.randi_range(0,2))
		data.coins += int(got.coins)
	for slot in range(3):
		for tier in range(1,5):
			Hero.forge(data,slot,tier)
	Power.wear_best(data.hero)
	# Crystals beyond what the forge takes become scrap.
	while int(data.hero.crystals)>=60 and Hero.exchange_scrap(data.hero): pass
	# Cheapest useful purchase first until nothing is affordable any more.
	for n in range(200):
		if int(data.coins)>=120000: Hero.buy_materials(data,2)
		var cheapest := 1e18
		var what := []
		for id in range(WE.WORKSHOP_LINES):
			if int(data.eater_workshop[id])<WE.WORKSHOP_MAX and WE.workshop_cost(int(data.eater_workshop[id]))<cheapest:
				cheapest = WE.workshop_cost(int(data.eater_workshop[id]))
				what = ["workshop",id]
		for slot in range(3):
			var tier := int(data.hero.gear[slot])
			if tier<0: continue
			var cost := Hero.upgrade_cost(data.hero,slot,tier)
			if not cost.is_empty() and int(data.hero.scrap)>=int(cost.scrap) and int(cost.coins)<cheapest:
				cheapest = int(cost.coins)
				what = ["gear",slot,tier]
			var socket := Hero.socket_cost(data.hero,slot)
			if not socket.is_empty() and int(data.hero.scrap)>=int(socket.scrap) and int(data.hero.cores)>=int(socket.cores) and int(socket.coins)<cheapest:
				cheapest = int(socket.coins)
				what = ["socket",slot]
		if what.is_empty() or int(data.coins)<int(cheapest):
			break
		match what[0]:
			"workshop":
				data.coins -= int(cheapest)
				data.eater_workshop[what[1]] = int(data.eater_workshop[what[1]])+1
			"gear": Hero.upgrade(data,what[1],what[2])
			"socket": Hero.socket_up(data,what[1])
	while WE.master_buy(data): pass
	for branch in [0,1,2]:
		while Hero.spend_talent(data.hero,branch): pass

func _open_stages() -> int:
	var total := 0
	for region in range(Levels.REGIONS):
		for stage in range(1,Levels.MAX_STAGE+1):
			total += int(Levels.stars(data.arena_levels,region,stage)>0)
	return total

func _stars() -> int:
	var total := 0
	for region in range(Levels.REGIONS):
		total += Levels.total_stars(data.arena_levels,region)
	return total

func _mark(name: String, done: bool, run: int, minutes: float) -> void:
	if done and not marks.has(name):
		marks[name] = [run,roundi(minutes)]

func _marks(run: int, minutes: float) -> void:
	var shop := 0
	for level in data.eater_workshop: shop += int(level)
	_mark("all arenas open",range(6).all(func(r: int) -> bool: return Unlocks.mode_unlocked(data,REGION_MODE[r])),run,minutes)
	for at in [10,20,30,40]:
		_mark("hero level %d" % at,Hero.level(data.hero)>=at,run,minutes)
	_mark("workshop half (25/50)",shop>=25,run,minutes)
	_mark("workshop full (50/50)",shop>=50,run,minutes)
	_mark("all gear legendary or better",range(3).all(func(s: int) -> bool: return int(data.hero.gear[s])>=3),run,minutes)
	_mark("first mythic",range(3).any(func(s: int) -> bool: return int(data.hero.gear[s])>=4),run,minutes)
	_mark("pass complete",int(data.destroyer_pass.xp)>=3000,run,minutes)
	for at in [1,2,4]:
		_mark("pass round %d" % at,Pass.rounds(data.destroyer_pass)>=at,run,minutes)
	_mark("30 stages won",_open_stages()>=30,run,minutes)
	_mark("60 stages won",_open_stages()>=60,run,minutes)
	_mark("90 stages won",_open_stages()>=90,run,minutes)
	_mark("all 120 stages won",_open_stages()>=120,run,minutes)
	for at in [10,30,60,120]:
		_mark("%d master stages won" % at,Levels.masters_won(data.arena_levels)>=at,run,minutes)
	for at in [10,25,50,100]:
		_mark("master core %d" % at,int(data.eater_master)>=at,run,minutes)
	_mark("all 360 stars",_stars()>=360,run,minutes)

func _line(run: int, block: Dictionary, minutes: float) -> void:
	var gear := ""
	for slot in range(3):
		var tier := int(data.hero.gear[slot])
		gear += "- " if tier<0 else "%s%d+%d " % [Hero.RARITY[tier].left(1),Hero.rank(data.hero,slot,tier),Hero.socket_level(data.hero,slot)]
	print("%5d | %3d%% | %7d | %7.0f | %6.1f | %3d | %4d %5d %12s | %6d %5d | %7d %5d %5d %4d | %s" % [run,roundi(100.0*block.won/block.n),block.late,block.hp/maxf(1.0,block.won),block.boss/block.n,roundi(minutes),Hero.level(data.hero),Power.total(data),"/".join(data.eater_workshop.map(func(l) -> String: return str(int(l)))) if int(data.eater_master)==0 else "core %d" % int(data.eater_master),_open_stages()+Levels.masters_won(data.arena_levels),_stars(),int(data.coins),int(data.hero.scrap),int(data.hero.crystals),int(data.hero.cores),gear])
