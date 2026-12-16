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
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
func _shot(name: String) -> void:
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(out+"%s_%s.png" % [lang,name]))
	print("saved ",name," ",img.get_size())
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
		if game.eater_view.visible: _drive()
		if step==3:
			var r = game.eater_view.run
			r.hp = maxf(r.hp, 70.0)
			if wait<380 and r.boss_warning>0.35 and r.boss_warning<0.7:
				wait = 0
		return false
	match step:
		0:
			_close_dialogs(); wait = 6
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
			wait = 400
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
			game._open_hero()
			wait = 10
		6:
			_shot("05_hero")
			quit()
	step += 1
	return false
