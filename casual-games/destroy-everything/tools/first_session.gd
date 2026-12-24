extends SceneTree
# Plays the first runs of a brand-new player and takes a picture of every step: start, tutorial, upgrade,
# boss, result, menu. For looking at, not a pass/fail test. Needs an empty user:// folder.
# LANG=de_DE.UTF-8 (language of the device) xvfb-run -a -s "-screen 0 390x844x24" godot --path . --rendering-driver opengl3 --resolution 390x844 --script res://tools/first_session.gd -- OUTDIR RUNS SKILL
# SKILL 0..1: how often the bot moves sensibly (0.7 is a beginner).
const Bot = preload("res://tools/balance_bot.gd")
var game
var v
var bot
var out := ""
var runs := 5
var skill := 0.7
var n := 0
var k := 0
var state := "menu0"
var wait := 0
var shots := {}
var clock := 0.0
var rng := RandomNumberGenerator.new()
var hold := Vector2.ZERO
func _initialize():
	var a := OS.get_cmdline_user_args(); out=a[0]; runs=int(a[1]); skill=float(a[2])
	bot = Bot.new(); rng.seed = 5
	game = load("res://main.tscn").instantiate(); root.add_child(game)
func shot(name: String) -> void:
	k += 1
	root.get_texture().get_image().save_png("%s/%02d_%s.png" % [out,k,name])
var run_no := 0
func _process(_d):
	n += 1
	if n==1: root.content_scale_factor = 1.2
	if n<25: return false
	if n==25:
		game.sound_enabled=false; v = game.eater_view; wait = 30; return false
	if wait>0:
		wait -= 1; return false
	match state:
		"menu0":
			shot("start visible=%s" % v.visible); state = "open"
		"open":
			if not v.visible: game._open_eater()
			wait = 30; state = "pre"
		"pre":
			shot("before_run%d" % (run_no+1)); v._start(); shots = {}; state = "play"
		"play":
			if v.choice_box.visible:
				if not shots.has("choice") and run_no<2:
					shots.choice = 1; wait = 25; state = "choice"; return false
				var c: Array = []
				for i in range(3):
					if v.choice_buttons[i].visible: c.append(i)
				v._choose(c[rng.randi_range(0,c.size()-1)]); return false
			if v.run.running:
				v.pointer = 0; v.touch_origin = Vector2(150,v.field.size.y-130)
				var d: Vector2 = bot._bot_dir(v.run)
				if rng.randf()>skill: d = Vector2.from_angle(rng.randf()*TAU)
				hold = hold.lerp(d,0.6); v.stick = hold
				if v.run.pulse_cd<=0 and rng.randf()<0.15: v._pulse()
				if v.run.energy>=100 and rng.randf()<0.15: v._overdrive()
				# Not past the end: the game stops its own steps there as well.
				for i in range(3):
					if v.run.running: v._process(0.033)
				var t: float = v.run.elapsed
				if run_no<3:
					for at in [1.0,5.0,12.0,25.0,45.0]:
						if t>=at and not shots.has(at):
							shots[at]=1; shot("run%d_%ds" % [run_no+1,int(at)])
				if v.run.boss_spawned and not shots.has("boss") and t>0:
					shots.boss = t
				if shots.has("boss") and not shots.has("bosspic") and t>shots.boss+4.0:
					shots.bosspic=1; shot("run%d_boss" % (run_no+1))
			elif v.run.settled:
				run_no += 1; clock += v.run.elapsed
				print("RUN %d won=%s region=%d t=%.0f boss=%s score=%d | total %.1f min | hero lv %d coins %d wins %d" % [run_no,v.run.won,v.run.region,v.run.elapsed,v.run.boss_spawned,v.run.score,clock/60.0,game.Hero.level(game.data.hero),int(game.data.coins),int(game.data.eater_wins)])
				wait = 60; state = "result"
			else: v._process(0.05)
		"choice":
			shot("run%d_choice" % (run_no+1)); state = "play"; v._choose(0)
		"result":
			shot("result%d" % run_no)
			if run_no>=runs: return true
			v._leave(); wait = 40; state = "menu"
		"menu":
			shot("menu_after%d" % run_no); state = "open"
	return false
