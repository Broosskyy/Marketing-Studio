# Records real gameplay for the Instagram reels, picture by picture (Godot movie mode, never real time):
#   xvfb-run -a -s "-screen 0 1080x1920x24" godot --path . --rendering-driver opengl3 --resolution 1080x1920 \
#     --fixed-fps 30 --write-movie out.avi --script res://tools/reels/record.gd -- region=0 seed=7 from=20 secs=8 clean=1
# "clean" shows the arena alone over the whole picture, otherwise the game looks as on a phone.
# The run follows the normal rules: a bot steers, picks upgrades and uses the three abilities.
# three=1 plays in the 3D arena.
# scout=1 plays without pictures (with --headless) and prints when what happens, to find good moments.
extends SceneTree
const Bot = preload("res://tools/balance_bot.gd")
var opt := {"scene":"run","region":"0","stage":"0","seed":"1","from":"0","secs":"6","clean":"0","zoom":"1.0","zoom2":"","level":"1",
	"kit":"0","mech":"mech_original","aura":"aura_original","blast":"blast_original","beam":"beam_original","lang":"de","scout":"0",
	"gear":"-1","pick":"0.8","after":"0","words":"0","speed":"2","reach":"0.14","middle":"0.52","pull":"0.9","gap":"110","dark":"0.17","wide":"2600","side":"0.2","three":"0","snap":"0","out":"","slowkill":"0","shape":"tall","part":"0.24","banner":"1"}
var had_foe := false
var fell := -1
var game
var view
var bot
var pick_dice := RandomNumberGenerator.new()
var n := 0
var shown := 0
var heading := Vector2.ZERO
var pick_wait := 0.0
var step := 1.0/30.0
var began := false
var place := Vector2.ZERO
var boss_share := 0.0
var td_wait := 1.0
var turning := 0.0
var td_plan := []

# scout=2 with --headless plays exactly what would be recorded and rates it: how long the boss fight
# is, how often mech and boss are in the picture together and away from the edge of the map.
var revived := 0
var fight := 0
var good := 0
var fight_from := 0
func _score(run) -> void:
	for a in run.actors:
		if int(a.kind)==2 and float(a.hp)>0.0:
			if fight==0: fight_from = shown
			fight += 1
			var spot: Vector2 = run.pos/run.map_size
			if run.pos.distance_to(a.p)<430.0 and spot.y>0.16 and spot.y<0.84 and spot.x>0.08 and spot.x<0.92: good += 1

# Runs after the game in every picture: words of the game would lie under the words of the reel.
class Quiet extends Node:
	var view
	var recorder
	func _process(_delta: float) -> void:
		view.callout_left = 0.0
		view.intro_left = 0.0
		# Upgrades are picked in the same picture, so the arena never goes dark for the choice.
		if view.run.choosing and not view.run.revive_offer and recorder.num("pick")<=0.0:
			view._choose(recorder._pick(view.run))
			view.field.modulate = Color.WHITE

func num(key: String) -> float:
	return float(opt[key])

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=",true,1)
		if pair.size()==2: opt[pair[0]] = pair[1]
	# Movie mode records in the size of the project settings (override.cfg: 1080x1920): the game
	# itself keeps its own size and is scaled up, as on a phone.
	root.content_scale_size = Vector2i(640,900) if opt.shape=="tall" else Vector2i(1600,900)
	bot = Bot.new()
	game = load("res://main.tscn").instantiate()
	root.add_child(game)

func _close_dialogs() -> void:
	for w in game.find_children("*","AcceptDialog",true,false):
		if w.visible: w.hide()

# The phone app has no window button.
func _hide_window_buttons() -> void:
	for button in game.find_children("*","Button",true,false):
		if button.pressed.is_connected(game._toggle_fullscreen) or button.tooltip_text=="Fullscreen / window":
			button.hide()

const TD_ORDER := [0,3,1,2,0,3,1,2]
# Tower defense from the wave in "from" on: up to there the towers are bought with earned money only.
func _begin_defense() -> void:
	game.eater_view.hide()
	game._open_tower_defense()
	view = game.td_view
	view.map_pick = int(num("region"))
	view._begin(false)
	var run = view.run
	for i in range(60000):
		if not run.running or run.wave>=int(num("from")): break
		for spot in range(run.towers.size()):
			if int(run.towers[spot].type)<0 and run.build(spot,TD_ORDER[spot%TD_ORDER.size()]): break
		for spot in range(run.towers.size()):
			if int(run.towers[spot].type)>=0 and run.money>200: run.upgrade(spot)
		if run.can_call_wave() and run.enemies.is_empty(): run.call_wave()
		run.step(0.05)
	run.take_events()
	view.speed = int(num("speed"))
	view.speed_button.text = "%dx" % view.speed

func _defense_step(delta: float) -> bool:
	var run = view.run
	td_wait -= delta
	if num("banner")<1.0: view.banner_time = 0.0
	if run.running and td_wait<=0.0:
		if not td_plan.is_empty():
			var act: Array = td_plan.pop_front()
			match String(act[0]):
				"build": view._build(int(act[1]))
				"upgrade": view._upgrade()
				"strike": view.drop_strike(act[1])
				"close": view.selected = -1
			td_wait = 0.35
		else:
			var empty := -1
			for spot in range(run.towers.size()):
				if int(run.towers[spot].type)<0:
					empty = spot
					break
			var crowd := Vector2.ZERO
			var count := 0
			for foe in run.enemies:
				var at: Vector2 = foe.p if foe.has("p") else run.point_at(foe.d,int(foe.get("route",0)))
				if at.y>60.0:
					crowd += at
					count += 1
			if run.strike_ready() and count>=5:
				view._toggle_strike()
				td_plan = [["strike",run.enemies[0].p if run.enemies[0].has("p") else crowd/float(count)]]
				td_wait = 0.4
			elif empty>=0 and run.money>=run.build_cost(TD_ORDER[empty%TD_ORDER.size()]):
				view.tap_world(run.towers[empty].p)
				td_plan = [["build",TD_ORDER[empty%TD_ORDER.size()]],["close"]]
				td_wait = 0.4
			elif run.wave==0 or (run.can_call_wave() and run.enemies.size()<4 and empty<0):
				view._call_wave()
				td_wait = 0.5
			elif run.can_call_wave() and run.break_left>0.0:
				view._call_wave()
				td_wait = 0.5
			else:
				for spot in range(run.towers.size()):
					var cost: int = run.tower_cost(spot) if int(run.towers[spot].type)>=0 else -1
					if cost>0 and run.money>=cost:
						view.tap_world(run.towers[spot].p)
						td_plan = [["upgrade"],["close"]]
						td_wait = 0.4
						break
	if not run.running and num("after")>0.0:
		pick_wait += delta
		if pick_wait>=num("after"): shown = 1000000
	if shown>=int(num("secs")/step):
		print("REEL pictures ",shown," wave ",run.wave," lives ",run.lives," won ",run.won)
		quit()
		return true
	return false

func _dress() -> void:
	var data: Dictionary = game.data
	data.music = false
	if game.music!=null: game.music.set_enabled(false)
	data.hero.xp = 50*int(pow(num("level")-1.0,2))
	if num("gear")>=0:
		for slot in range(3):
			data.hero.owned[slot] = 1<<int(num("gear"))
			data.hero.gear[slot] = int(num("gear"))
	for key in ["mech","aura","blast","beam"]:
		data.cosmetics[key] = opt[key]
	data.eater_wins = maxi(3,int(data.get("eater_wins",0)))
	data.eater_best = maxi(60000,int(data.get("eater_best",0)))

func _begin_run() -> void:
	if num("three")>0: game._open_arena_3d()
	else: game._open_eater()
	view = game.eater_view
	for i in range(view.region_picker.item_count):
		view.region_picker.set_item_disabled(i,false)
	view.region_picker.select(int(num("region")))
	view.stage_pick = int(num("stage"))
	view._start()
	var run = view.run
	var region: int = run.region
	# The same map in every recording.
	match int(num("region")):
		10: run.start_boss_hunt(int(num("seed")))
		11: run.start_dungeon(int(num("seed")))
		12: run.start_weekly_boss(int(num("seed")))
		_:
			run.start(int(num("seed")),region)
			run.apply_stage(int(num("stage")),false)
	run.apply_loadout(int(num("kit")),view.career)
	run.apply_workshop(view.workshop_levels,int(view.progress.get("eater_master",0)))
	run.apply_gear(game.data.hero)
	run.apply_skills(game.data.hero)
	view.coaching = false
	view.set_looks(opt.mech,opt.blast,opt.beam,opt.aura,false)
	pick_dice.seed = int(num("seed"))
	bot.rng.seed = int(num("seed"))
	heading = Vector2.ZERO
	if num("clean")>0 and num("words")<1.0:
		var quiet := Quiet.new()
		quiet.view = view
		quiet.recorder = self
		quiet.process_priority = 1000
		root.add_child(quiet)

# A boss fight as a player does it: circle the boss closely, keep to the middle of the map, step out of
# marked areas and shots.
func _duel(run, boss: Dictionary, careful: Vector2) -> Vector2:
	var apart: Vector2 = run.pos-Vector2(boss.p)
	var away := apart.normalized() if apart.length()>1.0 else Vector2.RIGHT
	var middle: Vector2 = (run.map_size*0.5-run.pos)/(run.map_size*0.5)
	var round_way := away.orthogonal()
	if round_way.dot(middle)<0.0: round_way = -round_way
	var gap: float = num("gap")+run.radius
	var want := round_way*0.5+away*clampf((gap-apart.length())/70.0,-1.3,1.0)+middle*num("pull")
	if run.boss_warning>0.0: want = careful*1.6+middle*0.5
	else:
		for shot in run.shots:
			var rel: Vector2 = run.pos-Vector2(shot.p)
			var way: Vector2 = shot.v
			if rel.length()<150.0 and rel.dot(way)>0.0:
				var side := way.orthogonal().normalized()
				want += (side if side.dot(rel)>=0.0 else -side)*1.2
	return want.normalized()

# Steers like a hand on a phone: no jitter, abilities as soon as they help.
func _pilot(run, dt: float) -> void:
	var want: Vector2 = bot._bot_dir(run)
	for a in run.actors:
		if int(a.kind)==2 and float(a.hp)>0.0:
			want = _duel(run,a,want)
			break
	heading = heading.lerp(want,minf(1.0,dt*9.0))
	var near := 0
	for a in run.actors:
		if int(a.kind) in [1,2] and run.pos.distance_to(a.p)<230.0+run.radius: near += 1
	if run.boss_warning>0.0 and run.boss_warning<0.35 and run.dash_cd<=0.0: run.dash()
	elif run.dash_cd<=0.0 and run.elapsed>4.0 and near==0 and heading.length()>0.9 and run.boss_warning<=0.0: run.dash()
	if run.pulse_cd<=0.0 and near>=2: run.pulse()
	if run.energy>=100 and (near>=2 or run.boss_spawned): run.activate_overdrive()

func _pick(run) -> int:
	return pick_dice.randi_range(0,run.offers.size()-1)

func _simulate(until: float, report: bool) -> void:
	var run = view.run
	var form := -1
	while run.running and run.elapsed<until:
		if run.revive_offer:
			if report: print("%6.1f REVIVE" % run.elapsed)
			run.revive()
		if run.choosing: run.choose(_pick(run))
		_pilot(run,step)
		run.tick(step,heading)
		if report:
			if run.form!=form:
				form = run.form
				print("%6.1f FORM %d radius %.0f" % [run.elapsed,form+1,run.radius])
			for e in run.events:
				var fx := String(e.get("fx",""))
				if fx in ["elite_defeated","chain","boss_summon","carrier_caught","second_wind","surge","blitz_won"] or int(e.kind)==9:
					print("%6.1f %s kind %d combo %d" % [run.elapsed,fx,int(e.kind),run.combo])
			if run.boss_spawned and int(run.elapsed/step)%60==0:
				print("%6.1f boss %.0f%% phase %d pattern %d hp %.0f" % [run.elapsed,100.0*run.boss_health/maxf(1.0,run.boss_max_health),run.boss_phase,run.boss_pattern,run.hp])
		run.events.clear()
	if report: print("%6.1f END won %s hp %.0f score %d destroyed %d" % [run.elapsed,run.won,run.hp,run.score,run.destroyed])

# scout=3 with --headless: the seconds of a run in which most is blown up (weight of all blasts within 2.5 s).
func _busy() -> void:
	var run = view.run
	var blasts := []
	while run.running and run.elapsed<num("secs"):
		if run.revive_offer: run.revive()
		if run.choosing: run.choose(_pick(run))
		_pilot(run,step)
		run.tick(step,heading)
		for e in run.events:
			if e.has("p") and Vector2(e.p).distance_to(run.pos)<260.0: blasts.append([run.elapsed,minf(90.0,float(e.get("r",0.0)))])
		run.events.clear()
	var best := []
	for i in range(int(run.elapsed*2.0)):
		var sum := 0.0
		for b in blasts:
			if b[0]>=i*0.5 and b[0]<i*0.5+2.5: sum += b[1]
		best.append([sum,i*0.5])
	best.sort_custom(func(a,b): return a[0]>b[0])
	var told := []
	for b in best:
		if told.size()<4 and told.all(func(t): return absf(t[1]-b[1])>=3.0): told.append(b)
	print("BUSY region ",opt.region," seed ",opt.seed," stage ",opt.stage," ",told," end ",run.elapsed)

# The arena alone over the whole picture. The field is larger than the picture, so the readouts at its
# upper edge lie outside, and it is moved like a camera: the mech stays near the middle even at the edge
# of a map, and a boss that is close enough is kept in the picture together with it.
func _frame_view() -> void:
	if num("clean")<1.0: return
	var field: Control = view.field
	var run = view.run
	var screen: Vector2 = root.get_visible_rect().size
	var part := clampf(float(shown)/maxf(1.0,num("secs")/step),0.0,1.0)
	var closeness := num("zoom") if String(opt.zoom2)=="" else lerpf(num("zoom"),num("zoom2"),smoothstep(0.0,1.0,part))
	# From 832 on the arena is always drawn at 1.3 of its size, however large the field is.
	var scale := closeness/1.3
	var hidden := 230.0
	field.top_level = true
	field.z_index = 50
	field.size = Vector2(num("wide"),screen.y/scale+(hidden+500.0)*2.0)
	field.scale = Vector2.ONE*scale
	var mech: Vector2 = (view.camera+run.pos*view.zoom)*scale
	var middle: Vector2 = field.size*scale*0.5
	var off := mech-middle
	var reach := Vector2(0.18,num("reach"))*screen
	var look := mech-Vector2(reach.x*tanh(off.x/reach.x),reach.y*tanh(off.y/reach.y))
	for a in run.actors:
		if int(a.kind)==2 and float(a.hp)>0.0:
			var apart: Vector2 = (Vector2(a.p)-run.pos)*view.zoom*scale
			var both := apart*0.5
			both.x = clampf(both.x,-screen.x*num("part"),screen.x*num("part"))
			both.y = clampf(both.y,-screen.y*0.22,screen.y*0.22)
			boss_share = move_toward(boss_share,1.0 if apart.length()<screen.y*0.75 else 0.0,0.05)
			look = look.lerp(mech+both,boss_share)
	var target := screen*Vector2(0.5,num("middle"))-look
	# Not much more than the map: only a strip of the dark surround may show.
	var from_map: Vector2 = view.camera*scale
	var to_map: Vector2 = (view.camera+run.map_size*view.zoom)*scale
	var strip := Vector2(num("side"),num("dark"))*screen
	var low := screen-strip-to_map
	var high := strip-from_map
	target.x = clampf(target.x,low.x,high.x) if low.x<=high.x else (low.x+high.x)*0.5
	target.y = clampf(target.y,low.y,high.y) if low.y<=high.y else (low.y+high.y)*0.5
	target.x = clampf(target.x,screen.x-field.size.x*scale,0.0)
	target.y = clampf(target.y,screen.y-field.size.y*scale,-hidden*scale)
	place = target if shown<2 else place.lerp(target,0.18)
	field.global_position = place

# Prints when a boss comes and falls. slowkill=1: slow motion right after the white flash. snap=N: every N pictures one goes to out=.
func _look_for_the_end() -> void:
	if num("three")>0: return
	var alive: bool = false
	for a in view.run.actors:
		if int(a.kind)==2 and float(a.hp)>0.0: alive = true
	if alive and not had_foe: print("REEL boss there at ",shown*step)
	if had_foe and not alive and fell<0:
		fell = shown
		print("REEL boss down at ",shown*step)
	had_foe = had_foe or alive
	if num("slowkill")>0.0: Engine.time_scale = 0.35 if fell>=0 and view.boss_burst<0.62 and shown-fell<70 else 1.0
	if num("snap")>0 and shown%int(num("snap"))==0: root.get_texture().get_image().save_png("%s_%04d.png" % [opt.out,shown])

func _process(delta: float) -> bool:
	n += 1
	if n==4 and game.has_method("_change_language"):
		game._change_language(1 if opt.lang=="de" else 0)
	if n<10: return false
	if n==10:
		_close_dialogs()
		_hide_window_buttons()
		_dress()
		if opt.scene=="td":
			_begin_defense()
			return false
		_begin_run()
		if num("scout")==3:
			_busy()
			quit()
			return true
		if num("scout")==1:
			_simulate(400.0,true)
			quit()
			return true
		_simulate(num("from"),false)
		view.visuals.clear()
		view.run.next_upgrade = view.run.next_upgrade
		return false
	if n<14:
		if opt.scene=="run": _frame_view()
		return false
	if not began:
		began = true
		print("REEL first picture ",Engine.get_frames_drawn())
	shown += 1
	if opt.scene=="td": return _defense_step(delta)
	var run = view.run
	view.frame_average = 0.016
	view.fx_lite = false
	if num("scout")>1: _score(run)
	if run.revive_offer:
		revived += 1
		pick_wait += delta
		if pick_wait>num("pick")+0.6:
			pick_wait = 0.0
			view._choose(0)
	elif run.choosing:
		pick_wait += delta
		if pick_wait>num("pick"):
			pick_wait = 0.0
			view._choose(_pick(run))
	elif run.running:
		_pilot(run,delta)
		view.pointer = 0
		view.touch_origin = Vector2(-900,-900) if num("clean")>0 else Vector2(view.field.size.x*0.24,view.field.size.y-110.0)
		view.stick = heading
		if num("three")>0:
			# In 3D the right thumb turns the view slowly towards the way, or towards a boss.
			var toward := heading
			for a in run.actors:
				if int(a.kind)==2 and float(a.hp)>0.0: toward = Vector2(a.p)-run.pos
			var off := wrapf(toward.angle()+PI*0.5-view.look_angle,-PI,PI) if toward.length()>0.3 else 0.0
			turning = lerpf(turning,clampf(off*1.6,-1.7,1.7) if absf(off)>0.25 else 0.0,0.12)
			view.look_angle = wrapf(view.look_angle+turning*delta,-PI,PI)
			view.stick = heading.rotated(-view.look_angle)
	elif num("after")>0.0:
		# The run is over: the outro and the result card belong to it.
		pick_wait += delta
		if pick_wait>=num("after"):
			print("REEL played ",shown)
			shown = 1000000
	_frame_view()
	_look_for_the_end()
	if shown>=int(num("secs")/step):
		print("REEL pictures ",shown," time ",run.elapsed," hp ",run.hp," form ",run.form+1)
		print("SCORE fight %.1fs from %.1fs, well framed %d%%, revived %d, won %s, hp %.0f" % [fight/30.0,fight_from/30.0,100.0*good/maxf(1.0,fight),revived,run.won,run.hp])
		quit()
		return true
	return false
