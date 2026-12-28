# Records real matches for teasers and trailers, picture by picture (Godot movie mode, never real time). See film.sh.
#   scene=tower|street|duel|beam|car|build|fly|last|looks  seed=5  hour=0|1|2  secs=6  clean=1  lang=de|en
# A computer "player" steers with the same inputs as a thumb. For short scenes the fighters begin close to each other;
# from then on everything follows the rules of the game.
extends SceneTree
const Progress = preload("res://core/progress.gd")
var opt := {"scene":"street","seed":"5","hour":"1","secs":"6","from":"0","clean":"1","lang":"en","look":"blue","mode":"1","size":"","near":"1","rockets":"0","power":"0"}
var view
var f
var t := 0.0
var shown := 0
var last := -9.0
var turn := Vector2.ZERO         # speed of the thumb that looks around, smoothed
var start_at := Vector3.ZERO
var plan := 0

func num(key: String) -> float: return float(opt[key])
func _init() -> void: go.call_deferred()

func go() -> void:
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=",true,1)
		if pair.size()==2: opt[pair[0]] = pair[1]
	seed(int(num("seed")))
	load("res://ui/look.gd").fonts()
	for title in ["Music","SFX"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count-1,title)
	var limiter := AudioEffectHardLimiter.new()
	limiter.ceiling_db = -1.0
	AudioServer.add_bus_effect(AudioServer.get_bus_index("SFX"),limiter)
	if opt.scene=="looks":
		await looks()
		return
	view = load("res://ui/city_view.gd").new()
	var data: Dictionary = Progress.defaults()
	data.language = opt.lang
	data.helped = true
	data.looks = ["blue",opt.look]
	data.look = opt.look
	data.city.mode = {"duel":2,"beam":2,"last":0}.get(opt.scene,int(num("mode")))
	view.data = data
	root.add_child(view)
	view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	view.tested_seed = int(num("seed"))
	view.upright_scale = Vector2i(640,900)     # override.cfg changes the project setting
	view.open()
	view.touch = true
	view._measure()
	view.start_match()
	f = view.fight
	f.hour = int(num("hour"))
	view.picture.set_hour(f.hour)
	while view.page!=view.Page.FIGHT: await process_frame
	view.touch = false if num("clean")>0 else true
	view.marks.modulate.a = 0.0 if num("clean")>0 else 1.0
	view.picture.detail_wait = 1e9
	stage()
	# Up to "from" nothing is drawn, that goes much faster.
	view.picture.render_target_update_mode = SubViewport.UPDATE_DISABLED if num("from")>0 else SubViewport.UPDATE_ALWAYS
	process_frame.connect(each)

# Where the scene begins.
func stage() -> void:
	var me = f.me
	var rivals: Array = f.men.filter(func(m) -> bool: return m!=me and not f.friends(me,m))
	var own: Array = f.men.filter(func(m) -> bool: return m!=me and f.friends(me,m))
	match opt.scene:
		"street","last":
			if num("near")>0:
				var way: Vector3 = f.way_of(f.want.yaw,0)
				if opt.scene=="street":
					var middle: Vector3 = f._crossing(Vector2i(2,2))
					me.pos = middle+Vector3(0,0.05,14)
					f.want.yaw = 0.0
					way = Vector3(0,0,-1)
					for i in own.size(): put(own[i],me.pos+Vector3(-3.0+i*2.0,0,-3.0-i))
					for i in rivals.size(): put(rivals[i],middle+Vector3(-3.5+i*1.8,0,-10.0-i*2.0))
			f.struck = true
			if num("rockets")>0:
				me.has[4] = true
				me.loaded[4] = 1
				me.spare[4] = 60
				me.gun = 4
		"duel":
			f.men[1].skill = 0.1
			f.men[1].pos = me.pos+f.way_of(f.want.yaw,0)*4.0
			me.energy = 100
			f.want.power = num("power")>0
		"tower":
			me.pos = Vector3(70,15,74)
			me.flying = true
			f.want.yaw = 0.35
			me.has[4] = true
			me.loaded[4] = 1
			me.spare[4] = 60
			me.gun = 4
			for m in rivals: put(m,Vector3(20+m.id*6,30,20))
		"fly":
			me.pos = Vector3(72,17,132)
			me.flying = true
			me.energy = 100
			f.want.yaw = 0.0
		"car":
			for car in f.cars:
				if car.auto:
					put(me,car.pos+Vector3(1.8,0.1,0))
					car.auto = false
					car.driver = -1
					car.speed = 0.0
					f._enter_or_leave()
					break
		"build":
			f.material = 400
			var middle: Vector3 = f._crossing(Vector2i(2,2))
			me.pos = middle+Vector3(0,0.05,12)
			f.want.yaw = 0.0
			for i in rivals.size(): put(rivals[i],middle+Vector3(-4.0+i*2.0,0,-12.0-i))
			f.struck = true
		"beam":
			var foe = f.men[1]
			foe.pos = me.pos+f.way_of(f.want.yaw,0)*9.0
			foe.stun = 1.4
			me.energy = 100
			me.power = 0.0
	start_at = me.pos

func put(man, at: Vector3) -> void:
	man.pos = at
	man.pos.y = f.world.floor_below(at+Vector3(0,1.5,0))+0.02
	man.goal = man.pos
	man.vel = Vector3.ZERO

func aim_at(p: Vector3, strong := 1.0) -> float:
	var to: Vector3 = p-f.camera()
	var dy := wrapf(atan2(-to.x,-to.z)-f.want.yaw,-PI,PI)
	var dp: float = atan2(to.y,Vector2(to.x,to.z).length())-f.want.pitch
	steer(Vector2(clampf(dy*4.0,-2.6,2.6),clampf(dp*4.0,-1.6,1.6))*strong)
	return absf(dy)

func steer(speed: Vector2) -> void:
	turn = turn.lerp(speed,0.22)
	f.want.yaw = wrapf(f.want.yaw+turn.x/30.0,-PI,PI)
	f.want.pitch = clampf(f.want.pitch+turn.y/30.0,-1.2,1.2)

func nearest(far := 60.0):
	var foe = null
	for m in f.men.slice(1):
		var d: float = m.pos.distance_to(f.me.pos)
		if m.alive and not f.friends(m,f.me) and d<far and f.world.clear_line(f.eyes(f.me),m.pos+Vector3(0,1.2,0)):
			far = d
			foe = m
	return foe

func each() -> void:
	t += 1.0/30.0
	if view.page!=view.Page.FIGHT and t>num("from") or t>num("from")+num("secs"):
		print("FILM done ",t," kills ",f.me.kills," broken ",f.broken," page ",view.page)
		quit()
		return
	if t>num("from"):
		if shown==0:
			view.picture.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			print("FILM first picture ",Engine.get_frames_drawn()+1)
		shown += 1
	view.notice_left = minf(view.notice_left,3.0 if num("clean")<1 else 0.0)
	view.keys["fire"] = false
	view.keys[KEY_Q] = false
	match opt.scene:
		"tower": tower()
		"fly": fly()
		"car": drive()
		"build": build()
		_: fight()

func fight() -> void:
	var me = f.me
	var duel: bool = f.mode==f.DUEL
	var foe = nearest()
	if foe==null:
		var goal: Vector3 = f.zone_at
		if f.mode!=f.LAST:
			for m in f.men.slice(1):
				if m.alive and not f.friends(m,me): goal = m.pos
		steer(Vector2(clampf(wrapf(atan2(-(goal.x-me.pos.x),-(goal.z-me.pos.z))-f.want.yaw,-PI,PI)*2.0,-1.6,1.6),(-0.04-f.want.pitch)*2.0))
		view.stick = Vector2(0,-1)
		if me.speed_now<1.0 and t-last>1.0:
			last = t
			view.act("jump")
		return
	var near: float = foe.pos.distance_to(me.pos)
	var off := aim_at(foe.pos+Vector3(0,1.1,0))
	if duel: f.want.pitch = clampf(f.want.pitch,-0.16,0.25)
	view.stick = Vector2(sin(t*1.7)*0.7,-1.0 if near>(2.0 if duel else 12.0) else 0.0)
	if not duel and num("rockets")<1:
		if near<4.0: f.want.gun = 0
		elif me.gun==0: f.want.gun = 2
	view.keys["fire"] = off<0.10 and (me.gun!=0 or near<3.2)
	if t-last>(3.2 if opt.scene=="beam" else 4.5):
		last = t
		if opt.scene=="beam" or (near>5.0 and me.energy>70): view.act("beam")
		elif me.energy>=100.0: view.act("power")

# Rockets and the great beam into one house.
func tower() -> void:
	var spots := [Vector3(60,11,58),Vector3(63,6,58),Vector3(57,14,58),Vector3(61,9,58)]
	var off := aim_at(spots[int(t/1.5)%4],0.8)
	view.stick = Vector2(0.30*sin(t*0.8),0.10)
	view.keys[KEY_SPACE] = f.me.pos.y<15.0
	f.me.energy = maxf(f.me.energy,60.0)
	if off<0.25 and f.me.wait<=0.0 and f.me.beam<=0.0: view.keys["fire"] = true
	if t>1.9 and plan==0 and f.me.beam<=0.0:
		plan = 1
		view.act("beam")

func fly() -> void:
	view.stick = Vector2(sin(t*0.9)*0.25,-1)
	f.me.energy = maxf(f.me.energy,60.0)
	view.keys[KEY_SPACE] = f.me.pos.y<15.0
	steer(Vector2(sin(t*1.1)*0.28,(-0.16-f.want.pitch)*2.0))
	if t>2.2 and plan==0:
		plan = 1
		view.act("beam")

func drive() -> void:
	view.stick = Vector2(clampf(sin(t*1.3)*0.25,-1,1) if t>1.5 else 0.0,-1)

func build() -> void:
	# Three walls and a ramp, then the fight goes on from up there.
	var steps := [[0.3,0,0.55],[0.9,0,0.0],[1.5,0,-0.55],[2.2,1,0.0]]
	if plan<steps.size():
		var one: Array = steps[plan]
		view.build = one[1]
		steer(Vector2((float(one[2])-f.want.yaw)*6.0,(-0.05-f.want.pitch)*4.0))
		view.stick = Vector2.ZERO
		if t>float(one[0])+0.25:
			view.keys["fire"] = true
			if t>float(one[0])+0.45: plan += 1
		return
	view.build = -1
	fight()
	if t<4.2: view.stick = Vector2(0,-1)

func looks() -> void:
	var stage_view = load("res://ui/figure_stage.gd").new()
	root.add_child(stage_view)
	var shown_at := TextureRect.new()
	shown_at.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(shown_at)
	shown_at.texture = stage_view.get_texture()
	var area := Vector2(root.get_visible_rect().size)
	stage_view.size = Vector2i(root.size)
	shown_at.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stage_view.eye.position = Vector3(0,1.02 if area.x>area.y else 1.28,-4.1 if area.x>area.y else -5.4)
	stage_view.eye.rotation = Vector3(0,PI,0)
	for i in 3: await process_frame
	print("FILM first picture ",Engine.get_frames_drawn()+1)
	var each_one := int(num("secs")*30.0/Progress.LOOKS.size())
	for one in Progress.LOOKS.size():
		stage_view.dress(8+one,Color(Progress.LOOKS[one].scarf))
		for i in each_one: await process_frame
	print("FILM done")
	quit()
