# Store pictures of the Block City (1920x1080, sideways as on the phone). Run under a display:
# xvfb-run -a -s "-screen 0 2000x1200x24" godot --path . --rendering-driver opengl3 --fixed-fps 24 --resolution 960x540 --script res://tools/store_screenshots.gd -- en|de
# The fighters are placed for the picture; everything drawn is the game as it is.
extends SceneTree
const Progress = preload("res://core/progress.gd")
var lang := "en"
var v

func _init() -> void: go.call_deferred()

func shot(title: String) -> void:
	v.notice_left = 0.0
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://docs/store/screenshots/%s_%s.png" % [lang,title]))
	print("saved ",title," ",root.size)

func frames(count: int) -> void:
	for i in count: await process_frame

func city(mode: int, hour: int, world := 5) -> void:
	if v!=null: v.queue_free()
	root.size = Vector2i(960,540)
	seed(3)
	v = load("res://ui/city_view.gd").new()
	var data: Dictionary = Progress.defaults()
	data.language = lang
	data.helped = true
	data.city.mode = mode
	data.coins = 5400
	data.xp = 1400
	data.looks = ["blue","ember","forest"]
	v.data = data
	root.add_child(v)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.tested_seed = world
	v.open()
	v.touch = true
	v._measure()
	if hour<0: return
	v.start_match()
	v.fight.hour = hour
	v.picture.set_hour(hour)
	while v.page!=v.Page.FIGHT: await process_frame
	v.picture.detail_wait = 1e9
	root.size = Vector2i(1920,1080)
	await frames(3)
	v._measure()
	await frames(2)

func go() -> void:
	if OS.get_cmdline_user_args().size()>0: lang = OS.get_cmdline_user_args()[0]
	load("res://ui/look.gd").fonts()
	# 1: the street fight in the evening, 5 against 5.
	await city(1,1)
	var f = v.fight
	for c in f.cars:
		if c.auto:
			f.me.pos = c.pos-Vector3(-sin(c.yaw),0,-cos(c.yaw))*9
			f.want.yaw = c.yaw-0.25
			break
	for m in f.men.slice(1): m.pos = Vector3(3,3,3)
	var ahead: Vector3 = f.way_of(f.want.yaw,0)
	var side: Vector3 = f.right_of(f.want.yaw)
	var rivals: Array = f.men.filter(func(m) -> bool: return not f.friends(f.me,m))
	for i in 2:
		rivals[i].pos = f.me.pos+ahead*(4.5+i*2.2)+side*(-2.4-i*1.3)
		rivals[i].yaw = f.want.yaw+PI
		rivals[i].stun = 9
	f.me.hp = 82
	await frames(6)
	f.events.clear()
	f.boom(f.me.pos+ahead*14+side*2.5+Vector3(0,1,0),3.6,1.0,-1,4)
	f.me.hp = 82
	await frames(4)
	await shot("01_team")
	# 2: the duel by day, with the great beam.
	await city(2,0)
	f = v.fight
	var foe = f.men[1]
	ahead = f.way_of(f.want.yaw,0)
	side = f.right_of(f.want.yaw)
	foe.pos = f.me.pos+ahead*6.5+side*0.4
	foe.yaw = f.want.yaw+PI
	foe.stun = 9
	f.me.power = 5.0
	f.me.energy = 100
	await frames(4)
	f.start_beam(f.me)
	await frames(13)
	await shot("02_duel")
	# 3: high above the city, everybody against everybody.
	await city(0,0,21)
	f = v.fight
	f.me.pos = Vector3(70,19,74)
	f.me.flying = true
	f.want.yaw = 0.35
	f.want.pitch = -0.22
	ahead = f.way_of(0.35,-0.2)
	side = f.right_of(0.35)
	for i in range(1,8):
		var man = f.men[i]
		man.pos = f.me.pos+ahead*(12+i*4)+side*(i%3-1)*5
		man.pos.y = f.world.floor_below(man.pos+Vector3(0,3,0))
		man.yaw = 0.35+PI
		man.stun = 9
	await frames(5)
	f.events.clear()
	f.boom(f.me.pos+ahead*28+side*4,3.6,1.0,-1,4)
	f.me.hp = 100
	await frames(4)
	await shot("03_last_one")
	# 4: the figure and its colours.
	await city(0,-1)
	root.size = Vector2i(1920,1080)
	await frames(3)
	v._measure()
	v._show_page(v.Page.FIGURE)
	v.look_seen = 3
	v._show_page(v.Page.FIGURE)
	await frames(30)
	await shot("04_figure")
	# 5: the first page.
	v._show_page(v.Page.START)
	await frames(4)
	await shot("05_start")
	quit()
