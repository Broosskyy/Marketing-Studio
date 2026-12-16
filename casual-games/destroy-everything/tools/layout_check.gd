# Layout check: opens every screen in EN and DE at normal and large interface size and reports
# visible controls that stick out of their window (text that does not wrap, rows that are too wide).
# Run under a display (font metrics):
# xvfb-run -a -s "-screen 0 1280x1024x24" godot --path . --rendering-driver opengl3 --resolution 360x780 --script res://tools/layout_check.gd
# Writes to the local user:// save of the machine it runs on (language / interface size).
extends SceneTree

var game
var n := 0
var cases: Array = []
var case_i := 0
var screen_i := 0
var wait := 0
var problems := 0
const SCREENS := ["menu","eater","eater_run","eater_supply","eater_result","workshop","shop","hero","talents","pass","collection","records","settings","missions","weekly","daily_challenges","rewards","mastery","career","login","rush","rush_run","daily_rush","classic"]

func _initialize():
	for lang in ["en","de"]:
		for ui_size in [1,2]:
			cases.append([lang,ui_size])
	game = load("res://main.tscn").instantiate()
	root.add_child(game)

func _close_all():
	for w in game.find_children("*","AcceptDialog",true,false):
		w.hide()
	if game.eater_view.visible:
		game.eater_view.run.expedition_pending = false
		game.eater_view.run.settled = true
		game.eater_view.run.cancel()
		game.eater_view._hide_result_card()
		game.eater_view.hide()
	if game.rush_view.visible:
		game.rush_view._leave()
	if not game.menu_layer.visible:
		game._show_menu()

func _open(screen: String):
	match screen:
		"eater": game._open_eater()
		"eater_run":
			game._open_eater()
			game.eater_view._start()
		"eater_supply":
			game._open_eater()
			game.eater_view.region_picker.select(6)
			game.eater_view._start()
			var r = game.eater_view.run
			r.running = false
			r.expedition_pending = true
			r.expedition_clears = 2
			r.score = 90000
			game.eater_view._finish()
		"eater_result":
			game._open_eater()
			game.eater_view._start()
			var r = game.eater_view.run
			r.running = false
			r.won = true
			r.score = 123456
			game.eater_view._finish()
		"workshop": game._open_workshop()
		"shop": game._open_shop()
		"hero": game._open_hero()
		"talents": game._open_talents()
		"pass": game._open_pass()
		"collection": game._open_collection()
		"records": game._open_records()
		"settings": game._open_settings()
		"missions": game._open_daily()
		"weekly": game._open_weekly()
		"daily_challenges": game._open_daily_challenges()
		"rewards": game._open_reward_center()
		"mastery": game._open_mastery()
		"career": game._open_career()
		"login": game._open_login()
		"rush": game._open_rush()
		"rush_run":
			game._open_boss_rush()
			game.rush_view._start()
		"daily_rush": game._open_daily_rush()
		"classic": game._start_play()

func _inside_scroll(node: Node) -> bool:
	var p := node.get_parent()
	while p!=null:
		if p is ScrollContainer:
			return true
		p = p.get_parent()
	return false

func _scan(label: String):
	var reported := 0
	for node in game.find_children("*","Control",true,false):
		var c := node as Control
		if not c.is_visible_in_tree() or _inside_scroll(c) or c.size.x<=0:
			continue
		var bounds: Rect2 = c.get_viewport().get_visible_rect()
		var r := c.get_global_rect()
		if r.position.x < bounds.position.x-2.0 or r.end.x > bounds.end.x+2.0 or r.position.y < bounds.position.y-2.0 or r.end.y > bounds.end.y+2.0:
			var text: String = str(c.get("text")) if c.get("text")!=null else ""
			print("OVERFLOW %s %s %s x=[%.0f..%.0f] y=[%.0f..%.0f] bound=%s %s" % [label,c.get_class(),c.name,r.position.x,r.end.x,r.position.y,r.end.y,bounds.size,text.substr(0,60)])
			reported += 1
			problems += 1
			if reported>=6:
				return
	for w in game.find_children("*","AcceptDialog",true,false):
		if w.visible:
			var main_rect: Rect2 = root.get_visible_rect()
			if w.position.x < -2 or w.position.x+w.size.x > int(main_rect.size.x)+2:
				print("OVERFLOW %s dialog %s pos=%s size=%s screen=%s" % [label,w.title,w.position,w.size,main_rect.size])
				problems += 1

func _process(_d):
	n += 1
	if n<8:
		return false
	if n==8:
		# Self-test: a deliberately too-wide label must be reported, otherwise the window
		# metrics are not real (e.g. headless) and a clean result would mean nothing.
		var probe := Label.new()
		probe.text = "LAYOUT SELFTEST " + "W".repeat(200)
		game.add_child(probe)
		var before := problems
		_scan("selftest")
		var caught := problems>before
		problems = before
		probe.queue_free()
		print("LAYOUT selftest %s (viewport %s)" % ["ok" if caught else "FAILED",root.get_visible_rect().size])
		if not caught:
			problems += 1
		return false
	if wait>0:
		wait -= 1
		return false
	if case_i>=cases.size():
		print("LAYOUT problems: %d" % problems)
		quit()
		return false
	var lang: String = cases[case_i][0]
	var ui_size: int = cases[case_i][1]
	if screen_i==0:
		game.data.language = lang
		game._change_language(1 if lang=="de" else 0)
		game._change_ui_size(ui_size)
		_close_all()
		screen_i = 1
		wait = 6
		return false
	var idx := screen_i-1
	if idx>=SCREENS.size()*2:
		_close_all()
		case_i += 1
		screen_i = 0
		return false
	var screen: String = SCREENS[idx/2]
	if idx%2==0:
		_close_all()
		_open(screen)
		wait = 45 if screen=="eater_result" else 8
	else:
		_scan("%s/%s/%s" % [lang,"large" if ui_size==2 else "normal",screen])
	screen_i += 1
	return false
