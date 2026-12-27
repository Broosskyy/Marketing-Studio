extends "res://ui/arena_3d.gd"
# The live arena in 3D. Picture only: ui/online_arena_field.gd says where everybody is, the server decides.
# The camera always looks the same way, so steering stays the same and nobody in a duel sees more than the other.
const Showroom := preload("res://ui/showroom_3d.gd")
const HALL := Vector2(960,600)
const PLACES := {"scrapyard":0,"reactor":1,"frost":3,"magma":4}
const COVERS := {"fuel_tank":"tank","shipping_crate":"cargo","hazard_barrel":"hazard","engine":"engine","coolant":"coolant","explosive":"explosive","console":"console","battery":"battery","plasma_battery":"plasma","crate":"crate","frost_crystal":"ice"}
const FOE_MODELS := {"runner":["runner",22.0],"swarm":["swarm",17.0],"bomber":["bomber",23.0],"shooter":["shooter",24.0],"boss":["overlord",52.0]}
const BODY := 25.0
const HEADS := 78.0     # where names and bars float, in units of the rules

var mechs := {}
var foes := {}
var packs: Array = []

func _skills(_view, _r: float) -> void:
	pass

# Something short happened: thrown once, the rest is drawn from the list of the field.
func happen(effect: Dictionary, field) -> void:
	if key=="": return
	var at: Vector2 = field._effect_at(effect)
	match String(effect.kind):
		"boom":
			var r := float(effect.get("size",96))*U*0.22
			explode(at3(at,20.0),r,Color("#ff9a3a"))
			splinter(at3(at,20.0),r*0.6,8,[Color("#8a93a3"),Color("#4d5563"),Color("#ffb648")])
		"fire":
			var r := float(effect.size)*U
			explode(at3(at,14.0),r*0.7,Color("#ff6a1e"))
			_bit(18,at3(at),Vector3.ZERO,0.7,r*0.9,Color("#ff8a2e"))
			for i in range(4 if calm or lite else 14): _bit(3,at3(at)+_any()*r*0.4,Vector3(0,dice.randf_range(3.0,8.0),0),dice.randf_range(0.4,0.8),r*0.5,Color("#ff7a2a"),-0.3)
		"spark":
			for i in range(5): _bit(5,at3(at,26.0),_any()*5.0,0.3,0.10,Color("#ffd98a"),0.0,8.0)
		"pulse": _bit(16,at3(at,2.0),Vector3.ZERO,0.35,0.6,Color("#7df6ff",0.6),5.0)
		"back": _bit(18,at3(at),Vector3.ZERO,0.6,1.2,Color("#9af2ff"))
		"gain":
			for i in range(10): _bit(5,at3(at+Vector2.from_angle(i*TAU/10.0)*26.0),Vector3(0,3.5,0),0.6,0.12,effect.tone)

func show_field(field, delta: float) -> void:
	act(field,delta)
	render_target_update_mode = SubViewport.UPDATE_ONCE
	look_once()
	if not frame.has_area():
		field.draw_texture_rect(get_texture(),Rect2(Vector2.ZERO,field.size),false)

func act(field, delta: float) -> void:
	calm = field.calm
	chase = true
	delta = clampf(delta,0.0,0.05)
	var pixels: Vector2 = (frame.size if frame.has_area() else field.size)*field.get_viewport_transform().get_scale().x*(minf(detail,0.62) if lite else detail)
	pixels *= minf(1.0,1500.0/maxf(1.0,maxf(pixels.x,pixels.y)))
	var whole := Vector2i(pixels.max(Vector2(8,8)))
	if size!=whole: size = whole
	ease_off(field.frame_average,delta)
	if detail<=0.6 and field.frame_average>0.030 and not lite:
		lite = true
		_simple()
	var region: int = PLACES.get(str(field.plan.get("floor","")),0)
	var wanted := "%d %s %d %s" % [region,calm,int(field.room_id),field.plan.get("floor","")]
	if key!=wanted:
		key = wanted
		_raise(field.plan,region)
	run = _wearer(-1).view
	Kit.set_gloss(0.0 if lite else 1.0)
	sun.shadow_enabled = not calm and not lite
	sky.glow_enabled = not calm and not lite
	sky.glow_intensity = 0.7
	sky.glow_bloom = 0.05
	clock += delta
	used = 0
	flash_light.light_energy = move_toward(flash_light.light_energy,0.0,delta*16.0)
	_follow(field,delta)
	_floor(field)
	_crowd(field,delta)
	_attackers(field,delta)
	_effects(field)
	_air(delta)
	_move_bits(delta)
	quads.buffer = sheet
	quads.visible_instance_count = used

func _raise(plan: Dictionary, region: int) -> void:
	_clear()
	mechs.clear()
	foes.clear()
	packs.clear()
	lift = 0.13
	var land = _land(Showroom.WORLD_FLOORS,region,HALL)
	# Flat layers with real gaps between them, or coarse depth buffers mix them up.
	for snow in plan.get("snow",[]):
		var at := at3(Vector2(snow[0],snow[1]))
		land.tube(at,at+Vector3(0,0.05,0),float(snow[2])*U,float(snow[2])*U*0.97,Color("#7f9db8"),26)
		land.tube(at,at+Vector3(0,0.10,0),float(snow[2])*U*0.8,float(snow[2])*U*0.72,Color("#9db9d0"),22)
	for belt in plan.get("belts",[]):
		var box := Rect2(Vector2(belt[0],belt[1])*U,Vector2(belt[2],belt[3])*U)
		land.flat(box.grow(0.12),0.04,Color("#7fa2c9"))
		land.flat(box,0.08,Color("#131c2c"))
	for vent in plan.get("vents",[]):
		var at := at3(Vector2(vent[0],vent[1]))
		land.tube(at,at+Vector3(0,0.06,0),float(vent[2])*U,float(vent[2])*U*0.94,Color("#6b3a26"),22)
		land.tube(at,at+Vector3(0,0.11,0),float(vent[2])*U*0.86,float(vent[2])*U*0.80,Color("#21100d"),20)
	for pack in plan.get("packs",[]):
		var at := at3(Vector2(pack[1],pack[2]))
		land.tube(at,at+Vector3(0,0.12,0),0.95,0.85,Color("#2a3446"),20)
	_static(land,false,false)
	var solid := Kit.new()
	_border(solid,region,HALL*U)
	_static(solid,false,true)
	for cover in plan.get("cover",[]):
		var place := Vector2(cover[0],cover[1])
		var model: String = COVERS.get(str(cover[3]) if cover.size()>3 else "","crate")
		_put(model,place,float(cover[2])*1.12,stage,fposmod(place.x*0.37+place.y*0.71,1.4)-0.7)
	for pack in plan.get("packs",[]):
		var kit := Kit.new()
		if pack[0]=="repair":
			kit.box(Vector3.ZERO,Vector3(0.95,0.30,0.30),Color("#4dff9a"),Vector3.ZERO,0.05)
			kit.box(Vector3.ZERO,Vector3(0.30,0.95,0.31),Color("#4dff9a"),Vector3.ZERO,0.05)
		else:
			kit.crystal(Vector3(0,-0.6,0),Vector3(0,0.65,0),0.34,Color("#c77aff"),6)
		var node := MeshInstance3D.new()
		node.mesh = kit.mesh()
		node.material_override = Kit.material(not calm)
		node.position = at3(Vector2(pack[1],pack[2]))+Vector3(0,1.0,0)
		stage.add_child(node)
		packs.append(node)

func _follow(field, delta: float) -> void:
	var tall_picture := size.x<=size.y
	eye.keep_aspect = Camera3D.KEEP_WIDTH if tall_picture else Camera3D.KEEP_HEIGHT
	eye.fov = 48.0 if tall_picture else 44.0
	eye.near = 1.4
	eye.far = 140.0
	var own: Vector2 = field.display_positions.get(int(field.snapshot.get("you",-1)),HALL*0.5)
	# Near the edge the camera stays back a little: there is more to see on the other side.
	# With the picture on the whole screen, buttons cover its lower edge and the town has the upper one.
	var wide := frame.has_area()
	var goal := at3(own.lerp(HALL*0.5,0.10).clamp(Vector2(210,(320 if tall_picture else 225) if wide else 250),HALL-Vector2(210,120 if wide and not tall_picture else 190)),20.0)
	focus = focus.lerp(goal,1.0-exp(-delta*12.0)) if focus_set and delta>0.0 else goal
	focus_set = true
	# On the whole screen words and buttons lie over the edges: a little further away.
	var far := (16.5 if tall_picture else 20.0) if frame.has_area() else 15.5 if tall_picture else 16.5
	var steep := deg_to_rad(53.0)
	eye.position = focus+Vector3(0,sin(steep),cos(steep))*far
	eye.look_at(focus+Vector3(0,0,-0.1 if tall_picture else 0.9))
	ahead = Vector2.UP
	side = eye.global_basis.x
	up = eye.global_basis.y
	sun.directional_shadow_max_distance = far*2.2
	sky.fog_depth_begin = 24.0
	sky.fog_depth_end = 90.0

func _floor(field) -> void:
	for belt in field.plan.get("belts",[]):
		var way := Vector2(belt[4],belt[5])
		var on := way.normalized()
		var box := Rect2(belt[0],belt[1],belt[2],belt[3])
		var long := absf(box.size.dot(on))
		var wide := absf(box.size.dot(on.orthogonal()))*0.3
		var along := (0.0 if calm else fposmod(clock*way.length(),56.0))-long*0.5
		while along<long*0.5-22.0:
			var tip := box.get_center()+on*(along+20.0)
			for half in [-1.0,1.0]: lane(tip,tip-on*18.0+on.orthogonal()*half*wide,7.0,Color("#ffd36b",0.7))
			along += 56.0
	for vent in field.plan.get("vents",[]):
		var at := Vector2(vent[0],vent[1])
		var heat := 0.7 if calm else 0.6+0.25*sin(clock*2.0+at.x)
		disc(at,float(vent[2])*0.55,Color(1.0,0.36,0.10,heat),5.0,0.5,1.0,6.0)
		glow(at3(at,14.0),float(vent[2])*U*0.9,Color(1.0,0.42,0.12,heat*0.6))
	var ready: Array = field.snapshot.get("packs",[])
	var pads: Array = field.plan.get("packs",[])
	for i in range(mini(packs.size(),ready.size())):
		var tone := Color("#7dffb0") if pads[i][0]=="repair" else Color("#d79bff")
		packs[i].visible = bool(ready[i])
		packs[i].rotation.y = clock*1.6
		packs[i].position.y = 1.0+(0.0 if calm else 0.12*sin(clock*2.6+i))
		disc(Vector2(pads[i][1],pads[i][2]),30.0,Color(tone,0.9 if ready[i] else 0.3),4.0,0.14 if ready[i] else 0.0,1.0,7.0)
		if ready[i]: glow(packs[i].position,1.2,Color(tone,0.45))
	for mark in field.snapshot.get("marks",[]):
		var part := clampf(1.0-float(mark.t)/1.1,0.0,1.0)
		var at := Vector2(float(mark.x),float(mark.y))
		disc(at,float(mark.r),Color(1.0,0.36,0.38,0.95),5.0,0.20,1.0,8.0)
		disc(at,float(mark.r)*part,Color(1.0,0.36,0.38,0.9),3.0,0.30,1.0,9.0)

func _wearer(id: int) -> Dictionary:
	if not mechs.has(id):
		var wears := Showroom.Wearer.new()
		wears.map_size = HALL
		wears.radius = BODY
		mechs[id] = {"view":wears,"player":{},"aim":Vector2.ZERO,"left":0.0}
	return mechs[id]

func _crowd(field, delta: float) -> void:
	var you := int(field.snapshot.get("you",-1))
	var there := {}
	var list: Array = field.snapshot.get("players",[]).duplicate()
	# Yourself last: the light of the jets follows the last one.
	list.sort_custom(func(a,b): return int(a.id)!=you and int(b.id)==you)
	for one in list:
		var id := int(one.id)
		there[id] = true
		var own := _wearer(id)
		var wears = own.view
		var look: Dictionary = one.get("look",{})
		var down := float(one.hp)<=0.0
		var place: Vector2 = field.display_positions.get(id,Vector2(float(one.x),float(one.y)))
		wears.region = PLACES.get(str(field.plan.get("floor","")),0)
		wears.look_mech = _known(look,"mech")
		wears.look_beam = _known(look,"beam")
		wears.look_blast = _known(look,"blast")
		wears.look_aura = "aura_original" if down else _known(look,"aura")
		wears.elapsed = clock
		wears.overdrive_left = float(one.get("power",0)) if not down else 0.0
		wears.dash_time = float(one.get("dash_time",0)) if not down else 0.0
		if id==you and not down: wears.dash_time = maxf(wears.dash_time,field.dash_left)
		if place.distance_to(wears.pos)>0.5: wears.dash_dir = (place-wears.pos).normalized()
		wears.damage_flash = move_toward(wears.damage_flash,0.0,delta*4.0)
		# Came back somewhere else: no walk through the hall.
		if not own.player.is_empty() and place.distance_to(own.player.last)>120.0: own.player.last = place
		wears.pos = place
		run = wears
		player = own.player
		aim_at = own.aim
		aim_left = own.left
		ring_tone = field._team_color(one)
		_player(wears,delta)
		var made: Dictionary = player.made
		var lies: bool = down and field.snapshot.get("mode")=="coop" and not one.get("left",false)
		made.root.visible = not down or lies
		made.root.rotation.z = 1.4 if lies else 0.0
		if lies: made.root.position.y = BODY*U*0.5
		if lies:
			_tint(made,Color(0.42,0.46,0.55),0.0,0.0)
			disc(place,64.0,Color(field.BLUE,0.6),2.0,0.06,1.0,3.0)
			if float(one.get("rescue",0))>0.0: arc(place,46.0,-PI*0.5,float(one.rescue),Color("#7dffb0"),9.0,4.0)
		elif not down:
			if one.get("left",false): _tint(made,Color(0.5,0.55,0.62),0.0,0.2)
			if id==you: disc(place,field.RANGE,Color(ring_tone,0.45),2.0,0.0,1.0,2.5)
			if float(one.get("shield",0))>0.0:
				disc(place,42.0,Color(0.6,0.95,1.0,0.95),4.0,0.18,1.0,4.0)
				glow(at3(place,30.0),1.9,Color(0.5,0.9,1.0,0.45))
			var rush: float = wears.dash_time
			if id!=you: wears.dash_time = 0.0
			_jets(wears)
			wears.dash_time = rush
		own.player = player
		own.aim = aim_at
		own.left = aim_left
	for id in mechs.keys():
		if id>=0 and not there.has(id):
			if not mechs[id].player.is_empty(): mechs[id].player.made.root.queue_free()
			mechs.erase(id)
	run = _wearer(-1).view
	run.region = PLACES.get(str(field.plan.get("floor","")),0)

func _known(look: Dictionary, part: String) -> String:
	var id := String(look.get(part,""))
	return id if id!="" else part+"_original"

func _attackers(field, delta: float) -> void:
	var there := {}
	var own: Vector2 = field.display_positions.get(int(field.snapshot.get("you",-1)),HALL*0.5)
	for enemy in field.snapshot.get("enemies",[]):
		var id := int(enemy.get("id",0))
		there[id] = true
		var what: Array = FOE_MODELS.get(str(enemy.get("kind","runner")),FOE_MODELS.runner)
		var at: Vector2 = field._place("e"+str(id),Vector2(float(enemy.x),float(enemy.y)))
		if not foes.has(id):
			foes[id] = {"made":_put(what[0],at,what[1]),"last":at,"step":dice.randf()*TAU,"much":0.0,"hp":float(enemy.hp),"hit":0.0,"at":at}
			_bit(16,at3(at,2.0),Vector3.ZERO,0.35,0.4,Color("#ff8a5a",0.7),1.6)
		var entry: Dictionary = foes[id]
		var moved: Vector2 = at-entry.last
		entry.last = at
		entry.at = at
		if float(enemy.hp)<entry.hp: entry.hit = 1.0
		entry.hp = float(enemy.hp)
		entry.hit = move_toward(entry.hit,0.0,delta*6.0)
		entry.much = move_toward(entry.much,1.0 if moved.length()>0.15 else 0.0,delta*6.0)
		entry.step += minf(moved.length()/maxf(8.0,what[1]*0.42),0.8)
		var root: Node3D = entry.made.root
		var way := moved if moved.length()>0.15 else own-at
		root.position = at3(at)
		root.rotation.y = lerp_angle(root.rotation.y,atan2(way.x,way.y),1.0-exp(-delta*9.0))
		_walk(entry.made,entry.step,entry.much,delta)
		_tint(entry.made,Color.WHITE,entry.hit*0.7 if not calm else 0.0,1.0)
		disc(at,what[1]*1.1,Color(1.0,0.36,0.38,0.7),2.5,0.10)
		if enemy.get("kind","")=="bomber": glow(at3(at,22.0),1.3+(0.0 if calm else 0.3*sin(clock*9.0)),Color(1.0,0.3,0.25,0.6))
	for id in foes.keys():
		if there.has(id): continue
		splinter(at3(foes[id].at,20.0),0.7,8,_tones(foes[id].made.id))
		foes[id].made.root.queue_free()
		foes.erase(id)
	for shot in field.snapshot.get("shots",[]):
		var at: Vector2 = field._place("s"+str(int(shot.get("id",0))),Vector2(float(shot.x),float(shot.y)))
		glow(at3(at,26.0),0.75,Color(1.0,0.45,0.25,0.9))
		glow(at3(at,26.0),0.34,Color("#ffe6c0"))
		disc(at,11.0,Color(1.0,0.45,0.25,0.5),2.0,0.2)

func _effects(field) -> void:
	for effect in field.effects:
		var part: float = effect.age/effect.life
		var at: Vector2 = field._effect_at(effect)
		match String(effect.kind):
			"beam":
				var shooter: Dictionary = mechs.get(int(effect.from),{})
				var tone := Look.beam(effect.look if effect.look!="" else "beam_original",clock)
				var from := at3(field.display_positions.get(effect.from,effect.p),34.0)
				if not shooter.is_empty() and not shooter.player.is_empty():
					shooter.aim = at
					shooter.left = 0.35
					var guns: Array = shooter.player.made.guns
					if not guns.is_empty(): from = guns[0][0].to_global(Vector3(0.02,-0.46,1.25))
				ray(from,at3(at,26.0),0.70,Color(tone,0.5*(1.0-part)))
				ray(from,at3(at,26.0),0.26,Color(tone,1.0-part),0.4)
				ray(from,at3(at,26.0),0.09,Color(1,1,1,1.0-part),0.3)
				glow(from,0.55*(1.0-part),tone)
				glow(at3(at,26.0),0.8*(1.0-part),tone)
			"pulse": disc(at,field.PULSE_RANGE*ease(part,0.4),Color(0.49,0.96,1.0,0.9*(1.0-part)),6.0*(1.0-part)+1.0,0.08*(1.0-part),1.0,5.0)
			"trail": lane(effect.p,at,22.0*(1.0-part)+1.0,Color(0.8,0.95,1.0,0.6*(1.0-part)),0.6)
			"back": disc(at,70.0-40.0*part,Color(0.6,0.95,1.0,1.0-part),6.0,0.0,1.0,5.0)
			"gain": disc(at,24.0+34.0*part,Color(effect.tone,1.0-part),5.0,0.0,1.0,5.0)
