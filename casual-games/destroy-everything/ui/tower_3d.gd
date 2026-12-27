extends "res://ui/arena_3d.gd"
# The board of Tower Defense in 3D. Picture only: it reads the running round (core/tower_defense.gd) and
# never changes it. Uses the same land, models, particles and shapes as the arena of World Eater.
const Td := preload("res://core/tower_defense.gd")
const FOES := ["runner","shooter","guard","swarm"]
const SLOPE := 66.0
const VIEW := 22.0
const HEADS := 44.0

var board: Array = []
var foes := {}
var fitted := Vector2i.ZERO
var home := Vector3.ZERO
var gate_nodes: Array = []
var hearts: Dictionary
# Low camera: where it stands over the board, in units of the rules. Moved with the finger.
var stand := Vector2.ZERO
var stand_shown := Vector2.ZERO

func show_run(view, delta: float) -> void:
	run = view.run
	calm = view.reduced
	if view.fx_lite and not lite:
		lite = true
		_simple()
	chase = view.chase_view
	var wanted := "%s %d %d %s" % [chase,run.get_instance_id(),run.map_index,calm]
	if wanted!=key or view.round_new:
		view.round_new = false
		key = wanted
		_build(view.FLOORS)
	sun.shadow_enabled = not calm and not lite
	sky.glow_enabled = not calm and not lite
	sky.glow_intensity = 0.75 if chase else 0.5
	sky.glow_bloom = 0.04
	Kit.set_gloss(1.0 if chase and not lite else 0.0)
	delta = clampf(delta,0.0,0.05)
	clock += delta
	used = 0
	flash_light.light_energy = move_toward(flash_light.light_energy,0.0,delta*16.0)
	_camera(view,delta)
	_road_marks(view)
	_spots(view)
	_towers(view,delta)
	_foes(delta)
	_shells()
	_happenings(view)
	if chase: _air(delta)
	_move_bits(delta)
	quads.buffer = sheet
	quads.visible_instance_count = used

func _build(floors: Array) -> void:
	_clear()
	board.clear()
	foes.clear()
	gate_nodes.clear()
	var region: int = run.map_index
	for id in FOES+[BOSSES[region]]: Models.get_model(id)
	var area: Vector2 = Td.FIELD
	var paint = _land(floors,region,area)
	_scatter(paint,region,area,14)
	var gaps: Array = []
	var road: Color = [Color("#5a5447"),Color("#3b4660"),Color("#4d5a63"),Color("#6d86a3"),Color("#3a2a26"),Color("#2a2347")][region]
	var shine: Color = [Color("#b8a468"),Color("#4f9fd0"),Color("#e0aa63"),Color("#bff6ff"),Color("#ff6a2a"),Color("#2fd8ff")][region]
	for route in run.routes:
		gaps.append(at3(Vector2(route.points[0]).clamp(Vector2.ZERO,area)))
	# Layer by layer, with real gaps: coarse depth buffers must still tell them apart.
	lift = 0.05
	for layer in [[50.0,0.026,road.darkened(0.45)],[44.0,0.046,Color(shine,0.0 if region>=3 else 1.0)],[40.0,0.066,road]]:
		for route in run.routes:
			for i in range(route.points.size()-1):
				var box := Rect2(route.points[i],Vector2.ZERO).expand(route.points[i+1])
				paint.flat(_scaled(box.grow(layer[0])),layer[1],layer[2])
	_static(paint,false,false)
	var solid := Kit.new()
	_border(solid,region,area*U,gaps)
	_static(solid,true,true)
	for r in range(run.routes.size()):
		var way: Vector2 = run.direction_at(100.0,r)
		gate_nodes.append(_put("td_gate",run.point_at(100.0,r),42.0,stage,atan2(way.x,way.y)))
	hearts = _put("td_core",run.core_position(),Td.CORE_RADIUS*0.80,stage)
	var own := RandomNumberGenerator.new()
	own.seed = 77+region
	for prop in _free_places(own):
		_put(PROPS[region][own.randi()%12],prop,own.randf_range(20,28),stage,own.randf()*TAU)
	for tower in run.towers: board.append({"type":-1,"level":0,"base":null,"head":null,"kick":0.0,"grow":1.0,"cd":0.0})
	fitted = Vector2i.ZERO
	stand = run.core_position()+Vector2(0,-260 if not frame.has_area() else -190 if size.x<=size.y else -40)
	push(Vector2.ZERO)
	stand_shown = stand

func _scaled(box: Rect2) -> Rect2:
	return Rect2(box.position*U,box.size*U)

func _free_places(own: RandomNumberGenerator) -> Array:
	var found: Array = []
	for attempt in range(400):
		if found.size()>=14: break
		var at := Vector2(own.randf_range(28,Td.FIELD.x-28),own.randf_range(36,Td.FIELD.y-36))
		if at.distance_to(run.core_position())<120.0: continue
		if run.routes.any(func(route): return Td.distance_to_path(at,route.points)<84.0): continue
		if run.towers.any(func(tower): return at.distance_to(tower.p)<84.0): continue
		if found.any(func(other): return at.distance_to(other)<66.0): continue
		found.append(at)
	return found

# The whole board is always visible: the camera moves back until all corners fit.
func _camera(view, delta: float) -> void:
	if chase:
		_camera_low(view,delta)
		return
	_camera_above(view)

# Moves the low camera and keeps it over the board.
func push(way: Vector2) -> void:
	stand = (stand+way).clamp(Vector2(170,430),Vector2(Td.FIELD.x-170,Td.FIELD.y-(120 if not frame.has_area() else 20 if size.x<=size.y else -60)))

func _camera_low(view, delta: float) -> void:
	fitted = Vector2i.ZERO
	stand_shown = stand_shown.lerp(stand,1.0-exp(-delta*18.0)) if delta>0.0 else stand
	eye.keep_aspect = Camera3D.KEEP_HEIGHT
	var tall_picture := size.x<=size.y
	eye.fov = (66.0 if frame.has_area() else 58.0) if tall_picture else 46.0
	eye.near = 5.0
	eye.far = 140.0
	var back := 15.5 if tall_picture else 14.0
	eye.position = at3(stand_shown)+Vector3(0,10.5 if tall_picture else 8.0,back*0.8)
	eye.look_at(at3(stand_shown)+Vector3(0,0,-3.0))
	side = eye.global_basis.x
	up = eye.global_basis.y
	if not calm and view.shake>0.0:
		eye.position += (side*sin(view.clock*83.0)+up*cos(view.clock*71.0))*view.shake*U*0.4
	sun.directional_shadow_max_distance = 40.0
	sky.fog_depth_begin = 26.0
	sky.fog_depth_end = 80.0

func _camera_above(view) -> void:
	eye.fov = VIEW
	eye.keep_aspect = Camera3D.KEEP_HEIGHT
	eye.rotation_degrees = Vector3(-SLOPE,0,0)
	side = eye.global_basis.x
	up = eye.global_basis.y
	if fitted!=size:
		fitted = size
		var area: Vector2 = Td.FIELD*U
		var tall := tan(deg_to_rad(VIEW*0.5))
		var wide := tall*float(size.x)/maxf(1.0,float(size.y))
		var ahead := -eye.global_basis.z
		var corners: Array = []
		for x in [0.0,area.x]:
			corners.append(Vector3(x,1.6,0.0))
			corners.append(Vector3(x,0.0,area.y))
		var near := 5.0
		var far := 260.0
		for step in range(26):
			var back := (near+far)*0.5
			# In the middle between the lower and the upper edge of the board.
			var low := -40.0
			var high := 40.0
			for turn in range(22):
				var shift := (low+high)*0.5
				home = Vector3(area.x*0.5,0,area.y*0.5+shift)-ahead*back
				var top := -INF
				var bottom := INF
				for corner in corners:
					var y: float = (corner-home).dot(up)/maxf(0.1,(corner-home).dot(ahead))
					top = maxf(top,y)
					bottom = minf(bottom,y)
				if top+bottom>0.0: high = shift
				else: low = shift
			var fits := true
			for corner in corners:
				var depth: float = maxf(0.1,(corner-home).dot(ahead))
				if absf((corner-home).dot(side))/depth>wide*0.985 or absf((corner-home).dot(up))/depth>tall*0.985: fits = false
			if fits: far = back
			else: near = back
		span = far
	eye.position = home
	if not calm and view.shake>0.0:
		eye.position += (side*sin(view.clock*83.0)+up*cos(view.clock*71.0))*view.shake*U*0.7
	sun.directional_shadow_max_distance = span*1.6
	sky.fog_depth_begin = span*1.25
	sky.fog_depth_end = span*2.6
	# A narrow depth range: the thin layers of the road never fight for the front.
	eye.near = span*0.45
	eye.far = span*3.0

# The point of the board under a finger (field coordinates).
func ground(at: Vector2, field: Vector2, height: float = 0.0) -> Vector2:
	var whole := frame if frame.has_area() else Rect2(Vector2.ZERO,field)
	var pixel := (at-whole.position)/whole.size.max(Vector2.ONE)*Vector2(size)
	var from := eye.project_ray_origin(pixel)
	var way := eye.project_ray_normal(pixel)
	var hit := from+way*((height*U-from.y)/minf(way.y,-0.05))
	return Vector2(hit.x,hit.z)/U

func _road_marks(view) -> void:
	var glows: bool = run.map_index>=3
	var tone: Color = Color([Color.WHITE,Color.WHITE,Color.WHITE,Color("#bff6ff"),Color("#ff6a2a"),Color("#2fd8ff")][run.map_index],0.55 if glows else 0.30)
	var shift := 0.0 if calm else fmod(clock*55.0,110.0)
	for r in range(run.routes.size()):
		var far := shift
		while far<run.route_length(r)-40.0:
			var at: Vector2 = run.point_at(far,r)
			var way: Vector2 = run.direction_at(far,r)
			var across := way.orthogonal()
			lane(at-way*10.0+across*15.0,at+way*8.0,6.0,tone)
			lane(at-way*10.0-across*15.0,at+way*8.0,6.0,tone)
			far += 110.0
		if view.strike_armed:
			var beat := 0.5+0.5*sin(clock*8.0)
			for i in range(run.routes[r].points.size()-1): lane(run.routes[r].points[i],run.routes[r].points[i+1],100.0,Color(1.0,0.45,0.3,0.20+0.14*beat))
		# The rift in the gate flares while a wave pours out.
		var busy: bool = not run.queue.is_empty()
		var door: Vector2 = run.point_at(100.0,r)
		var pulse := 1.0 if calm else 0.85+0.15*sin(clock*(9.0 if busy else 3.0))
		disc(door,62.0,Color(1.0,0.3,0.5,0.7 if busy else 0.35),4.0,0.25)
		glow(at3(door,42.0),1.5*pulse,Color(1.0,0.30,0.50,0.95 if busy else 0.5))
		if busy and dice.randf()<0.4: _bit(5,at3(door,40.0),_any()*3.0,0.4,0.10,Color("#ff8aa8"))
	var core: Vector2 = run.core_position()
	if not calm:
		for part in hearts.spins: part[0].rotation.y += part[1]*get_process_delta_time()*0.6
	var share := float(run.lives)/float(Td.START_LIVES)
	var blue := Color("#5fd4ff") if share>0.5 else Color("#ffb34d") if share>0.25 else Color("#ff5e4d")
	disc(core,Td.CORE_RADIUS*1.7,Color(blue,0.5),2.0,0.16)
	arc(core,Td.CORE_RADIUS+16.0,-PI*0.5,share,blue,8.0,3.0)
	glow(at3(core,60.0),1.7+0.15*sin(clock*4.0),Color(blue,0.6))

func _spots(view) -> void:
	for i in range(run.towers.size()):
		var tower: Dictionary = run.towers[i]
		var at: Vector2 = tower.p
		if int(tower.type)>=0:
			if i==view.selected:
				var tone := Color(Models.TOWER_TONES[int(tower.type)])
				disc(at,run.tower_range(tower),tone,4.0,0.14)
			continue
		var chosen: bool = i==view.selected
		var edge := Color("#ffd24d") if chosen else Color("#e6bc69") if run.running and run.money>=Td.build_cost(Td.CANNON) else Color("#7d8fa8")
		disc(at,Td.SPOT_RADIUS,Color(0.04,0.07,0.11,0.75),0.0,1.0)
		disc(at,Td.SPOT_RADIUS,edge,5.0 if chosen else 3.5)
		lane(at-Vector2(14,0),at+Vector2(14,0),6.0,edge)
		lane(at-Vector2(0,14),at+Vector2(0,14),6.0,edge)
		if chosen: disc(at,Td.SPOT_RADIUS+9.0+3.0*sin(clock*6.0),Color(edge,0.7),3.0)

func _towers(view, delta: float) -> void:
	for i in range(run.towers.size()):
		var tower: Dictionary = run.towers[i]
		var shown: Dictionary = board[i]
		var type := int(tower.type)
		var level := int(tower.level)
		if shown.type!=type or shown.level!=level:
			for part in ["base","head"]:
				if shown[part]!=null: shown[part].root.queue_free()
				shown[part] = null
			shown.type = type
			shown.level = level
			shown.grow = 0.0 if not calm else 1.0
			if type>=0:
				shown.base = _put("tower_base_%d_%d" % [type,level],tower.p,HEADS*0.86)
				shown.head = _put("tower_head_%d_%d" % [type,level],tower.p,HEADS*0.86)
		if type<0: continue
		shown.grow = minf(1.0,shown.grow+delta*4.0)
		var pop: float = 1.0+0.35*sin(shown.grow*PI)*(1.0-shown.grow)
		for part in ["base","head"]: shown[part].root.scale = Vector3.ONE*HEADS*0.86*U*maxf(0.05,shown.grow)*pop
		var head: Dictionary = shown.head
		var aim := Vector2.from_angle(float(tower.aim))
		if type in [Td.CANNON,Td.LASER]: head.root.rotation.y = atan2(aim.x,aim.y)
		if type==Td.CANNON and float(tower.cd)>float(shown.cd)+0.01: shown.kick = 1.0
		shown.cd = float(tower.cd)
		shown.kick = move_toward(shown.kick,0.0,delta*6.0)
		for gun in head.guns: gun[0].position = gun[1]-Vector3(0,0,0.30*shown.kick)
		if not calm:
			for part in head.spins: part[0].rotation.y += part[1]*delta*(1.6 if type==Td.TESLA else 0.5)
		if level>=Td.MAX_LEVEL: disc(tower.p,46.0,Color(Models.TOWER_TONES[type],0.55 if calm else 0.45+0.25*sin(clock*4.0+i)),4.0)
		if type==Td.TESLA and not calm and dice.randf()<0.05*level: bolt(at3(tower.p,86.0),at3(tower.p,86.0)+_any()*0.9,0.04,Color("#8fb8ff"),0.9)
		if type==Td.LASER and int(tower.target)>=0:
			var goal: int = run._enemy_index(int(tower.target))
			if goal>=0:
				var heat := float(tower.heat)/2.0
				var end := at3(run.enemies[goal].p,20.0)
				beam(at3(Vector2(tower.p)+aim*46.0,37.0),end,0.12+0.10*heat,Color("#ff4f7a"),1.0)
				if dice.randf()<0.35: _bit(5,end,_any()*4.0,0.25,0.08+0.05*heat,Color("#ffb0c4"),0.0,6.0)

func _foes(delta: float) -> void:
	var here := {}
	for unit in run.enemies:
		var id := int(unit.id)
		here[id] = true
		var type := int(unit.type)
		var boss := type==Td.BOSS
		var r := float(Td.ENEMIES[type].size)*(1.05 if boss else 1.15)
		if not foes.has(id):
			var made := _put(BOSSES[run.map_index] if boss else FOES[type],unit.p,r)
			# Up to 60 machines walk at once: only the boss casts a real shadow, the others a round one.
			if not boss:
				for mesh in made.meshes: mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			foes[id] = {"made":made,"data":{"r":r,"p":unit.p,"kind":2 if boss else 1},"last":Vector2(unit.p),"step":dice.randf()*TAU,"age":0.0,"unit":unit}
		var entry: Dictionary = foes[id]
		entry.unit = unit
		entry.data.p = unit.p
		entry.age = minf(1.0,entry.age+delta*4.0)
		var root: Node3D = entry.made.root
		var moved: Vector2 = Vector2(unit.p)-entry.last
		entry.last = unit.p
		var way: Vector2 = run.direction_at(float(unit.d),int(unit.get("r",0)))
		root.position = at3(unit.p)
		root.scale = Vector3.ONE*r*U*maxf(0.05,entry.age)*(1.0+0.10*clampf(float(unit.hit)*8.0,0.0,1.0))
		root.rotation.y = lerp_angle(root.rotation.y,atan2(way.x,way.y),1.0-exp(-delta*10.0)) if entry.age<1.0 or delta>0.0 else atan2(way.x,way.y)
		entry.step += minf(moved.length()/maxf(6.0,r*0.42),0.8)
		_walk(entry.made,entry.step,1.0 if moved.length()>0.02 else 0.0,delta)
		var cold := float(unit.slow)>0.0
		_tint(entry.made,Color("#7fd4ff") if cold else Color.WHITE,0.0 if calm else clampf(float(unit.hit)*5.0,0.0,0.6),1.0)
		if not boss: disc(unit.p+Vector2(r*0.25,r*0.2),r*1.05,Color(0,0,0,0.38),0.0,1.0)
		if cold: disc(unit.p,r*1.15,Color("#bff6ff"),2.5,0.12)
		if boss: disc(unit.p,r*1.25,Color("#ff6a4a"),5.0,0.12)
	for id in foes.keys():
		if here.has(id): continue
		var entry: Dictionary = foes[id]
		foes.erase(id)
		if float(entry.unit.hp)<=0.0: _destroy(entry)
		else:
			entry.made.root.queue_free()
			explode(at3(run.core_position(),40.0),1.2,Color("#ff5e4d"),false)

func _shells() -> void:
	for shell in run.shells:
		var at: Vector2 = shell.p
		var left := at.distance_to(shell.last)
		var way := (Vector2(shell.last)-at).normalized()
		var tall := 14.0+minf(left*0.32,30.0)
		ray(at3(at-way*36.0,tall+6.0),at3(at,tall),0.40,Color("#ff9a3a"))
		glow(at3(at,tall),0.62,Color("#ffd98a"))
		shape(14,at3(at,tall),0.24,Color("#6a4a2a"))

func _happenings(view) -> void:
	for effect in view.fx:
		var t := float(effect.t)/float(effect.life)
		var fresh: bool = not effect.has("seen")
		effect.seen = true
		match str(effect.kind):
			"muzzle":
				var way := Vector2.from_angle(float(effect.a))
				glow(at3(Vector2(effect.p)+way*20.0,38.0),1.1*(1.0-t),Color("#ffd98a"))
				if fresh: _bit(4,at3(Vector2(effect.p)+way*24.0,40.0),Vector3(way.x,0.6,way.y)*1.6,0.5,0.35,Color(0.75,0.72,0.68,0.45),0.6)
			"boom":
				disc(effect.p,float(effect.r)*(0.5+0.6*t),Color(1.0,0.85,0.5,1.0-t),6.0,0.15)
				if fresh: explode(at3(effect.p,14.0),float(effect.r)*U*0.62,Color("#ff8a2e"))
			"tesla":
				var links: Array = effect.links
				for k in range(links.size()-1): bolt(at3(links[k],86.0 if k==0 else 22.0),at3(links[k+1],22.0),0.10,Color("#8fb8ff"),1.0-t)
			"frost":
				disc(effect.p,float(effect.r)*(0.3+0.7*t),Color(0.7,0.97,1.0,1.0-t),6.0,0.14)
				if fresh:
					for i in range(6): _bit(9,at3(effect.p,50.0),Vector3(cos(TAU*i/6.0),0.3,sin(TAU*i/6.0))*float(effect.r)*U*2.0,0.5,0.24,Color("#dff8ff"),0.0,2.0)
			"scorch": disc(effect.p,float(effect.r)*0.8,Color(0.03,0.02,0.02,0.6*(1.0-t)),0.0,1.0,1.0,1.15)
			"strike":
				var fall := 0.22
				var time := float(effect.t)
				var goal := at3(effect.p,8.0)
				if time<fall:
					var from := goal+Vector3(5.0,22.0,-7.0)
					var tip := from.lerp(goal,time/fall)
					ray(from.lerp(goal,maxf(0.0,time/fall-0.3)),tip,0.9,Color("#ffb347"))
					glow(tip,1.3,Color("#fff2c2"))
					disc(effect.p,float(effect.r)*(1.0-time/fall*0.3),Color(1.0,0.3,0.2,0.9),6.0,0.12)
				else:
					var k := (time-fall)/(float(effect.life)-fall)
					disc(effect.p,float(effect.r)*(0.6+1.0*k),Color(1.0,0.95,0.7,1.0-k),12.0*(1.0-k)+3.0,0.12)
					if not effect.has("landed"):
						effect.landed = true
						explode(goal,float(effect.r)*U*0.95,Color("#ff8a2e"))
						splinter(goal,1.6,16,[Color("#4a4038"),Color("#6a5a48"),Color("#2e2a28")])
						for i in range(6): later.append([0.05+0.06*i,goal+_any()*float(effect.r)*U*0.6,0.9])
			"build": disc(effect.p,34.0+44.0*t,Color(1.0,0.85,0.35,1.0-t),6.0)
			"upgrade":
				var tone := Color("#8ff0ff") if int(effect.v)<Td.MAX_LEVEL else Color("#e6bc69")
				disc(effect.p,30.0+60.0*t,Color(tone,1.0-t),7.0)
				_pillar(effect.p,46.0*(1.0-t),190.0,Color(tone,0.8*(1.0-t)))
				if fresh:
					for i in range(10): _bit(5,at3(Vector2(effect.p)+Vector2.from_angle(TAU*i/10.0)*34.0,6.0),Vector3(0,dice.randf_range(3,6),0),0.7,0.11,tone)
