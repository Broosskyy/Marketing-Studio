# Records scenes of the 3D arena with a film camera, without any displays. Same runs and same pilot as record.gd.
# More options: cam=orbit|over|boss|duel, a= d= h= k= m= fov= (each a number or from:to), slow= (speed of time),
# slowkill=1 (slow motion when the boss falls), shape=tall|wide, snap=N (every N pictures a small png into out=, no film).
extends "res://tools/reels/record.gd"
const FilmArena = preload("res://tools/reels/film_arena.gd")
var arena
var sheet: TextureRect
var had_boss := false
var fallen := -1

func _initialize() -> void:
	opt.merge({"cam":"orbit","slow":"1","slowkill":"0","shape":"tall","snap":"0","out":"","pictures":"","pick":"0"},true)
	super()
	opt.three = "1"
	opt.clean = "1"
	if opt.shape=="wide": root.content_scale_size = Vector2i(1600,900)

func _begin_run() -> void:
	super()
	var old = view.arena_3d
	arena = FilmArena.new()
	arena.shot = opt
	arena.picture = Vector2i(900,1600) if opt.shape=="tall" else Vector2i(1600,900)
	if num("snap")>0: arena.picture = arena.picture/4
	view.arena_3d = arena
	view.add_child(arena)
	old.queue_free()
	var cover := CanvasLayer.new()
	cover.layer = 120
	sheet = TextureRect.new()
	sheet.texture = arena.get_texture()
	sheet.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sheet.stretch_mode = TextureRect.STRETCH_SCALE
	sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	cover.add_child(sheet)
	root.add_child(cover)

func _frame_view() -> void:
	if arena==null: return
	arena.part = clampf(float(shown)*step/maxf(0.1,num("secs")),0.0,1.0)
	var alive: bool = false
	for a in view.run.actors:
		if int(a.kind)==2 and float(a.hp)>0.0: alive = true
	if had_boss and not alive and fallen<0:
		fallen = shown
		print("REEL boss down at ",shown*step)
	if alive and not had_boss: print("REEL boss there at ",shown*step)
	had_boss = had_boss or alive
	Engine.time_scale = num("slow") if num("slowkill")<=0.0 else (0.3 if fallen>=0 and shown-fallen<75 else 1.0)
	if num("snap")>0 and shown>0 and shown%int(num("snap"))==0:
		arena.get_texture().get_image().save_png("%s_%04d.png" % [opt.out,shown])
	# The pictures come straight from the camera; the window of the game may stay small.
	if String(opt.pictures)!="" and began: arena.get_texture().get_image().save_jpg("%s/%05d.jpg" % [opt.pictures,shown],0.95)
