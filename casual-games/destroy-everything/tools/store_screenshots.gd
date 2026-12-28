# Store screenshots from real game states (1080x1920). Run under a display:
# xvfb-run -a -s "-screen 0 1200x2000x24" godot --path . --rendering-driver opengl3 --resolution 1080x1920 --script res://tools/store_screenshots.gd -- en|de
# Note: plays real runs and therefore writes to the local user:// save of the machine it runs on.
extends SceneTree
# Captures store screenshots from real game states. Language from user arg (en/de).
const Bot = preload("res://tools/balance_bot.gd")
var game
var bot
var n := 0
var step := 0
var wait := 0
var lang := "en"
var out := "res://docs/store/screenshots/"
func _initialize():
	var args := OS.get_cmdline_user_args()
	if args.size()>0: lang = args[0]
	bot = Bot.new()
	_played_save()
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
# The pictures show somebody who has played for a few days: a fresh save opens the first run instead of the menu.
func _played_save() -> void:
	var store = load("res://core/progress_store.gd")
	var data: Dictionary = store.defaults()
	data.language = lang
	data.coins = 3200
	data.eater_wins = 9
	data.eater_best = 47327
	data.eater_career.runs = 14
	data.eater_career.bosses = 9
	for i in data.eater_career.regions.size():
		data.eater_career.regions[i].runs = 2
		data.eater_career.regions[i].wins = 1
	data.hero.xp = 3275
	data.hero.chests = 14
	data.hero.scrap = 168
	data.hero.crystals = 39
	data.destroyer_pass.xp = 1400
	store.save_state(data)
func _shot(name: String) -> void:
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(out+"%s_%s.png" % [lang,name]))
	print("saved ",name," ",img.get_size())
# Opens the chests the save has earned and wears the best find of each slot, as a player would.
func _equip_chests() -> void:
	var hero: Dictionary = game.data.hero
	var dice := RandomNumberGenerator.new()
	dice.seed = 4
	while int(hero.chests)>0:
		if game.Hero.open_chest(hero,dice.randi_range(0,99),dice.randi_range(0,2)).is_empty():
			break
	for slot in range(3):
		for tier in range(4,-1,-1):
			if game.Hero.equip(hero,slot,tier):
				break
# Plays tower defense by its own rules (earned money only) until a wave is in full swing.
func _play_defense(until_wave: int) -> void:
	var run = game.td_view.run
	var kinds := [0,3,1,2,3,0,1,2]
	for i in range(20000):
		if not run.running or (run.wave>=until_wave and run.enemies.size()>=7):
			break
		for spot in range(run.towers.size()):
			if int(run.towers[spot].type)<0 and run.build(spot,kinds[spot%kinds.size()]):
				break
		for spot in range(run.towers.size()):
			if int(run.towers[spot].type)>=0 and run.money>200:
				run.upgrade(spot)
		if run.can_call_wave() and run.enemies.is_empty():
			run.call_wave()
		run.step(0.05)
	run.take_events()
	print("tower defense: wave ",run.wave," enemies ",run.enemies.size()," lives ",run.lives)
# The phone app has no window button (it always fills the screen).
func _hide_window_buttons() -> void:
	for button in game.find_children("*","Button",true,false):
		if button.pressed.is_connected(game._toggle_fullscreen) or button.tooltip_text=="Fullscreen / window":
			button.hide()
func _close_dialogs():
	for w in game.find_children("*","AcceptDialog",true,false):
		if w.visible: w.hide()
func _ff(seconds: float) -> void:
	var run = game.eater_view.run
	var t := 0.0
	while run.running and t<seconds:
		if run.revive_offer: run.revive()
		if run.choosing: run.choose(0)
		if run.pulse_cd<=0 and t>3: run.pulse()
		run.tick(0.05,bot._bot_dir(run))
		t += 0.05
	while run.choosing: run.choose(0)
	run.next_upgrade = 1000000
func _drive():
	var v = game.eater_view
	if v.run.running and not v.run.choosing:
		v.pointer = 0
		v.touch_origin = Vector2(v.field.size.x*0.24,v.field.size.y-110.0)
		v.stick = bot._bot_dir(v.run)
	elif v.run.choosing:
		v.run.choose(0)
func _start_region(index: int, seed: int):
	_close_dialogs()
	game._open_eater()
	game.eater_view.region_picker.select(index)
	game.eater_view._start()
	seed = seed
func _process(_d):
	n += 1
	if n==4:
		game.data.language = lang
		if game.has_method("_change_language"): game._change_language(1 if lang=="de" else 0)
	if n<10: return false
	if wait>0:
		wait -= 1
		if game.eater_view.visible and step!=3: _drive()
		if step==3:
			game.eater_view.pointer = -1
			game.eater_view.stick = Vector2.ZERO
			if game.eater_view.run.choosing: game.eater_view.run.choose(0)
		if step==3:
			var r = game.eater_view.run
			r.hp = maxf(r.hp, 70.0)
			# The picture is about the boss: both stand in the middle of the arena until it winds up.
			for a in r.actors:
				if int(a.kind)==2:
					a.hp = maxf(a.hp,a.max_hp*0.6)
					r.boss_health = a.hp
					if wait>570:
						r.pos = r.map_size*0.5+Vector2(-40,90)
					a.p = r.pos+Vector2(70,-170)
			if wait<540 and r.boss_warning>0.25 and r.boss_warning<0.8:
				wait = 0
		return false
	match step:
		0:
			_close_dialogs(); _hide_window_buttons(); wait = 6
		1:
			_shot("01_menu")
			_start_region(0, 1)
			_ff(26.0)
			wait = 40
		2:
			_shot("02_scrapyard")
			game.eater_view.run.cancel()
			_start_region(5, 2)
			game.eater_view.run.damage += 60
			_ff(57.0)
			wait = 600
		3:
			_shot("03_magma_boss")
			game.eater_view.run.cancel()
			_start_region(4, 3)
			_ff(30.0)
			wait = 40
		4:
			_shot("04_frost")
			game.eater_view.run.cancel()
			game.eater_view.hide()
			game._show_menu()
			_close_dialogs()
			wait = 10
		5:
			_close_dialogs()
			_equip_chests()
			game._open_hero()
			wait = 10
		6:
			_shot("05_hero")
			_close_dialogs()
			# Only looks that can be earned by playing belong into a store picture.
			game._open_wardrobe()
			for look in ["blast_plasma","aura_storm","mech_gold"]:
				game._try_look(look)
			game.style_stage.clock = 0.0
			wait = 26
		7:
			_shot("06_skins")
			_close_dialogs()
			game._open_tower_defense()
			game.td_view.map_pick = 4
			game.td_view._begin(false)
			_play_defense(8)
			wait = 50
		8:
			_shot("07_tower_defense")
			game.td_view._leave()
			_close_dialogs()
			game._open_eater()
			game.eater_view.region_picker.select(3)
			game.eater_view._start()
			_ff(20.0)
			var map = game.eater_view.run
			map.running = false
			map.expedition_pending = true
			map.expedition_clears = 1
			game.eater_view._finish()
			wait = 30
		9:
			_shot("08_adventure")
			quit()
	step += 1
	return false
