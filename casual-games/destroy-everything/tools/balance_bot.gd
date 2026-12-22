extends SceneTree
# Balance bot: plays World Eater headless with a simple heuristic and prints win rates per region and difficulty.
# Run: godot --headless --path . --script res://tools/balance_bot.gd   (append `-- --modes` for multi-arena modes)
const WE = preload("res://core/world_eater.gd")
var rng := RandomNumberGenerator.new()

func _bot_dir(run) -> Vector2:
	var p: Vector2 = run.pos
	if run.boss_warning>0.0:
		var away: Vector2 = p-run.boss_aim
		if run.boss_pattern in [3,4,10]:
			away = (p-run.boss_origin).orthogonal()
		if away.length()<1: away = Vector2.RIGHT
		return away.normalized()
	var best := Vector2.ZERO
	var best_d := 1e9
	var flee := Vector2.ZERO
	if run.vent_clock>2.3 and run.vent_shutdown<=0.0:
		for at in run.vent_centers:
			if p.distance_to(at)<run.VENT_RADIUS+run.radius*0.25+40.0:
				flee += (p-at).normalized()*3.0
	for a in run.actors:
		if float(a.hp)<=0: continue
		var d: float = p.distance_to(a.p)
		var k: int = a.kind
		if k==1 and d<90.0+run.radius:
			flee += (p-Vector2(a.p)).normalized()
		elif k==2:
			if d<170.0: flee += (p-Vector2(a.p)).normalized()*1.5
			elif d<best_d: best_d=d; best=Vector2(a.p)
		elif k==5 or (k==0 and run.radius>=float(a.r)*1.12) or k in [3,4]:
			if d<best_d: best_d=d; best=Vector2(a.p)
	for s in run.shots:
		var rel: Vector2 = p-Vector2(s.p)
		var vel: Vector2 = s.v
		# Sidestep shots heading at us (perpendicular to their flight), like a player would.
		if rel.length()<160.0 and vel.length()>1.0 and rel.dot(vel)>0.0:
			var side := vel.orthogonal().normalized()
			flee += (side if side.dot(rel)>=0.0 else -side)*1.5
	for a in run.actors:
		if int(a.kind)==1 and float(a.get("windup",0.0))>0.0:
			var aim: Vector2 = a.aim
			if p.distance_to(aim)<75.0+run.radius*0.25+30.0:
				flee += (p-aim).normalized()*3.0
	if flee.length()>0.1: return flee.normalized()
	if best_d<1e8: return (best-p).normalized()
	return (run.map_size*0.5-p).normalized()

func sim(seed: int, region: int, expert: bool, danger: int, skill: float) -> Dictionary:
	var run = WE.new()
	run.start(seed, region)
	if expert:
		run.expert = true
		run.danger = danger
		if danger>0: run.revive_available = false
	# BOT_GEAR=1 approximates a mid-game profile (hero lv 10, 2 stars, epic gear).
	if OS.get_environment("BOT_GEAR")!="":
		run.damage += 25.0
		run.speed += 15.0
		run.gear_guard = 0.12
	_bot_level(run)
	rng.seed = seed
	var t := 0.0
	var revived := 0
	while run.running and t<400.0:
		if run.revive_offer:
			revived += 1
			run.revive()
		if run.choosing:
			run.choose(rng.randi_range(0,run.offers.size()-1))
		var d := _bot_dir(run)
		if rng.randf()>skill: d = Vector2.from_angle(rng.randf()*TAU)
		if run.boss_warning>0 and run.boss_warning<0.3 and rng.randf()<skill: run.dash()
		if run.pulse_cd<=0: run.pulse()
		if run.energy>=100: run.activate_overdrive()
		run.tick(0.1, d)
		t += 0.1
	return {"won":run.won,"t":run.elapsed,"boss":run.boss_spawned,"bhp":run.boss_health/maxf(1.0,run.boss_max_health),"hp":run.hp,"rev":revived}

# BOT_LEVEL=20 plays with the skills of that hero level (core/skills.gd).
func _bot_level(run) -> void:
	if OS.get_environment("BOT_LEVEL")!="":
		run.apply_skills({"xp":50*int(pow(int(OS.get_environment("BOT_LEVEL"))-1,2)),"talents":[0,0,0]})

func play(run, skill: float) -> void:
	_bot_level(run)
	var t := 0.0
	while run.running and t<400.0:
		if run.revive_offer: run.revive()
		if run.choosing: run.choose(rng.randi_range(0,run.offers.size()-1))
		var d := _bot_dir(run)
		if rng.randf()>skill: d = Vector2.from_angle(rng.randf()*TAU)
		if run.boss_warning>0 and run.boss_warning<0.3 and rng.randf()<skill: run.dash()
		if run.pulse_cd<=0: run.pulse()
		if run.energy>=100: run.activate_overdrive()
		run.tick(0.1, d)
		t += 0.1

# Multi-arena modes: returns arenas cleared.
func chain(run, skill: float) -> int:
	var cleared := 0
	while true:
		play(run, skill)
		if not run.won and not run.expedition_pending:
			return cleared
		cleared += 1
		if OS.get_environment("BOT_DEBUG")!="": print("  arena ",run.stage()," region ",run.region," threat ",run.threat," bossmax ",int(run.boss_max_health)," t ",snappedf(run.elapsed,0.1)," hp ",int(run.hp)," dmg ",int(run.damage)," r ",int(run.radius))
		if not run.expedition_pending:
			return cleared
		var opts: Array = run.adventure_options() if run.adventure else [0]
		if not run.advance_expedition(int(opts[rng.randi_range(0,opts.size()-1)]) if run.adventure else rng.randi_range(0,2)):
			return cleared
		if cleared>30: return cleared
	return cleared

func regions() -> void:
	for cfg in [[false,0],[true,0],[true,1],[true,2]]:
		for skill in [0.7,0.95]:
			var line := "expert=%s danger=%d skill=%.2f |" % [cfg[0],cfg[1],skill]
			for region in range(6):
				var w := 0; var hpw := 0.0; var rv := 0
				var N := int(OS.get_environment("BOT_RUNS")) if OS.get_environment("BOT_RUNS")!="" else 24
				for s in range(N):
					var r := sim(1000+s*7, region, cfg[0], cfg[1], skill)
					if r.won: w+=1; hpw += r.hp
					rv += r.rev
				line += " R%d %d%% hp%.0f rev%d" % [region, 100*w/N, hpw/maxf(1,w), rv]
			print(line)

func _initialize():
	if "--modes" in OS.get_cmdline_user_args():
		modes()
	else:
		regions()
	quit()

func modes() -> void:
	var modes := ["survival","adventure","grand","hunt","endless"]
	for skill in [0.7,0.95]:
		var line := "skill %.2f |" % skill
		for m in modes:
			var N := int(OS.get_environment("BOT_RUNS")) if OS.get_environment("BOT_RUNS")!="" else 20
			var total := 0; var wins := 0; var hist := {}
			for s in range(N):
				rng.seed = 5000+s
				var run = WE.new()
				var c := 0
				match m:
					"survival":
						run.start_survival(5000+s*11); play(run,skill); c = run.survival_bosses
					"adventure":
						run.start_adventure(5000+s*11); c = chain(run,skill)
					"grand":
						run.start_expedition(5000+s*11,true); c = chain(run,skill)
					"hunt":
						run.start_boss_hunt(5000+s*11); c = chain(run,skill)
					"endless":
						run.start_endless(5000+s*11); c = chain(run,skill)
				total += c
				hist[c] = int(hist.get(c,0))+1
				if run.won and not run.expedition_pending: wins += 1
			var keys := hist.keys(); keys.sort()
			var hs := ""
			for k in keys: hs += "%d:%d " % [k,hist[k]]
			line += " %s avg %.1f wins %d [%s] |" % [m, float(total)/N, wins, hs.strip_edges()]
		print(line)
