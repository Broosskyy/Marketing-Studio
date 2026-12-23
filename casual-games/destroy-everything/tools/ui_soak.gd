extends SceneTree
# UI soak test: a bot plays every World Eater mode through the real view (start, upgrade cards,
# revive, route choices, result card) and checks the save stays valid. Headless:
# godot --headless --path . --script res://tools/ui_soak.gd [-- rounds]
const Bot = preload("res://tools/balance_bot.gd")
var game
var bot
var n := 0
var modes := [0,1,2,4,5,3,6,7,8,9,10,11,12,13,14,15]
var mode_i := 0
var round := 0
var rounds := 1
var state := "idle"
var frames := 0
var problems: Array[String] = []
var log_lines: Array[String] = []
var rng := RandomNumberGenerator.new()
var extra_i := 0
var coins_before := 0
var scrap_before := 0
var extra_modes := ["rush","boss_rush","daily_rush"]
# What the game keeps in memory after each round: it must not grow from round to round.
var kept: Array = []

func _initialize():
	var args := OS.get_cmdline_user_args()
	if args.size()>0: rounds = int(args[0])
	bot = Bot.new()
	rng.seed = 77
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	game.sound_enabled = false
	game.data = game.Store.defaults()
	game.data.coins = 50000

func _close_dialogs():
	for w in game.find_children("*","AcceptDialog",true,false):
		if w.visible: w.hide()

func _process(_d):
	n += 1
	if n<5: return false
	var v = game.eater_view
	match state:
		"idle":
			if mode_i>=modes.size():
				mode_i = 0
				round += 1
				_measure()
				if round>=rounds:
					state = "rush"; extra_i = 0; return false
			_close_dialogs()
			game._open_eater()
			v.region_picker.select(modes[mode_i])
			v._start()
			frames = 0
			coins_before = int(game.data.coins)
			scrap_before = int(game.data.hero.scrap)
			state = "play"
		"play":
			frames += 1
			if v.choice_box.visible:
				var visible_choices: Array = []
				for i in range(3):
					if v.choice_buttons[i].visible: visible_choices.append(i)
				if visible_choices.is_empty():
					problems.append("mode %d: choice box without buttons" % modes[mode_i])
					state = "next"; return false
				v._choose(visible_choices[rng.randi_range(0,visible_choices.size()-1)])
				return false
			if v.run.running:
				v.pointer = 0
				v.stick = bot._bot_dir(v.run)
				if v.run.pulse_cd<=0: v.run.pulse()
				if v.run.energy>=100: v.run.activate_overdrive()
				for k in range(6): v._process(0.05)
			elif v.run.expedition_pending:
				pass
			elif v.run.settled:
				state = "next"
			else:
				v._process(0.1)
			if frames>6000:
				problems.append("mode %d: run did not end" % modes[mode_i])
				state = "next"
		"rush":
			if extra_i>=extra_modes.size():
				state = "classic"; frames = 0; return false
			_close_dialogs()
			match extra_modes[extra_i]:
				"rush": game._open_rush()
				"boss_rush": game._open_boss_rush()
				"daily_rush": game._open_daily_rush()
			game.rush_view._start()
			frames = 0
			state = "rush_play"
		"rush_play":
			var rv = game.rush_view
			frames += 1
			if rv.run.choosing:
				rv._choose(rng.randi_range(0,2))
			elif rv.run.running:
				if rng.randf()<0.8 and rv.run.target>=0:
					rv._tap(rv.run.target)
				rv._process(0.1)
			else:
				log_lines.append("%-10s won %-5s score %d" % [extra_modes[extra_i], str(rv.run.won), rv.run.score])
				extra_i += 1
				state = "rush"
			if frames>4000:
				problems.append(extra_modes[extra_i]+": did not end")
				extra_i += 1
				state = "rush"
		"classic":
			if frames==0:
				_close_dialogs()
				if is_instance_valid(game.rush_view): game.rush_view.hide()
				game._start_play()
			frames += 1
			for k in range(5):
				game._hit(rng.randi_range(0,game.hp.size()-1), false)
			if frames%20==0 and game.has_method("_process"):
				game._process(0.1)
			if frames>=400:
				log_lines.append("classic    stage %d coins %d" % [int(game.data.stage), int(game.data.coins)])
				_report(); quit()
		"next":
			var r = v.run
			log_lines.append("mode %2d won %-5s score %7d arenas %d t %.0f coins +%d scrap +%d" % [modes[mode_i], str(r.won), r.score, r.expedition_clears if r.expedition else 0, r.elapsed, int(game.data.coins)-coins_before, int(game.data.hero.scrap)-scrap_before])
			if r.weekly_boss:
				log_lines[-1] += " weekly %d%%" % roundi(100.0*r.weekly_fraction())
			var f := FileAccess.open("user://soak_check.json",FileAccess.WRITE)
			f.store_string(JSON.stringify(game.data))
			f.close()
			var cleaned: Dictionary = game.Store._read("user://soak_check.json")
			DirAccess.remove_absolute(ProjectSettings.globalize_path("user://soak_check.json"))
			for key in ["eater_best","eater_wins"]:
				if int(game.data[key])<0: problems.append("negative "+key)
			if cleaned.is_empty() or int(cleaned.coins)!=int(game.data.coins) or int(cleaned.eater_wins)!=int(game.data.eater_wins):
				problems.append("save does not round-trip after mode %d" % modes[mode_i])
			mode_i += 1
			state = "idle"
	return false

func _measure() -> void:
	kept.append([int(Performance.get_monitor(Performance.OBJECT_COUNT)),int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)),int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),Performance.get_monitor(Performance.MEMORY_STATIC)/1048576.0])
	log_lines.append("round %d keeps %d objects, %d nodes, %d resources, %d orphans, %.1f MB" % ([round]+kept[-1]))

func _report():
	# The first round fills caches; from the second on the game must stay the same size.
	if kept.size()>=3:
		var first: Array = kept[1]
		var last: Array = kept[-1]
		if last[0]>first[0]*1.05+50 or last[1]>first[1]+20 or last[4]>first[4]*1.05+2.0:
			problems.append("memory grows from round to round: %s -> %s" % [str(first),str(last)])
	for l in log_lines: print(l)
	print("SOAK problems: ", problems.size())
	for p in problems: print("  ", p)
