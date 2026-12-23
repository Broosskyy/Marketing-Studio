extends "res://tools/layout_check.gd"
# Screenshots of every screen the way a phone shows them (canvas scale 1.2 = "auto" on phones),
# plus a list of visible texts that are too small to read comfortably.
# xvfb-run -a -s "-screen 0 390x844x24" godot --path . --rendering-driver opengl3 --resolution 390x844 --position 0,0 --script res://tools/ui_tour.gd -- OUTDIR [de|en] [screen,screen,...]
# Writes to the local user:// save of the machine it runs on.
const PHONE_SCALE := 1.2
const SMALL_DP := 10.5
var out_dir := ""
var tour_lang := "de"
var tour: Array = []
var index := 0
var phase := 0
var small: Dictionary = {}

func _initialize():
	var args := OS.get_cmdline_user_args()
	read_cutout(args)
	out_dir = args[0]
	if args.size()>1: tour_lang = args[1]
	tour = Array(args[2].split(",")) if args.size()>2 else SCREENS.duplicate()
	game = load("res://main.tscn").instantiate()
	root.add_child(game)

func _scan_small(screen: String) -> void:
	# Canvas pixels to dp: a 390 px wide window stands for a 390 dp wide phone.
	var dp := float(root.size.x)/root.get_visible_rect().size.x
	for node in game.find_children("*","Control",true,false):
		var c := node as Control
		if not c.is_visible_in_tree() or not (c is Label or c is Button) or str(c.get("text")).strip_edges()=="":
			continue
		var shown := float(c.get_theme_font_size("font_size"))*dp
		if shown<SMALL_DP:
			var key := "%s | %.1f dp | %s" % [screen,shown,str(c.get("text")).replace("\n"," / ").left(48)]
			small[key] = true

func _process(_d):
	n += 1
	if n<20:
		return false
	if n==20:
		game.sound_enabled = false
		game._change_language(1 if tour_lang=="de" else 0)
		return false
	if wait>0:
		wait -= 1
		return false
	if index>=tour.size():
		for key in small: print("SMALL ",key)
		print("TOUR %d screens, %d small texts" % [tour.size(),small.size()])
		return true
	if phase==0:
		_close_all()
		root.content_scale_factor = PHONE_SCALE
		wait = 4
	elif phase==1:
		_open(tour[index])
		wait = 45
	else:
		_scan_small(tour[index])
		root.get_texture().get_image().save_png("%s/%02d_%s.png" % [out_dir,index,tour[index]])
		index += 1
	phase = (phase+1)%3
	return false
