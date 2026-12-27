extends Control
signal sound(kind: String)
signal spread(whole: bool)      # the 3D picture fills the page now, or no longer does
# Live arena: draws what the server sent with the art of the game. Touch anywhere to steer (floating stick).
# It decides nothing: hits, movement and points are the server's. To feel direct anyway, the own mech moves
# at once with the same rules and is pulled to the server's position softly; everybody else is shown a tenth
# of a second late, so that there are always two known positions to move between.
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const Look = preload("res://ui/cosmetic_art.gd")
const WORLD := Vector2(960,600)
const RANGE := 125.0
const PULSE_RANGE := 170.0
const SPEED := 220.0
const DASH_SPEED := 480.0
const RADIUS := 18.0
const TICKS := 20.0
# The plan of the place (obstacles, pads, snow, belts, vents) comes from the server with every new arena, so both
# always agree. Here is only how it looks: floor, light on it, colour of the edge.
const FLOORS := {
	"scrapyard":[preload("res://art/arena_v060/scrapyard_floor.svg"),Color(1.02,1.06,1.1),Color("#ffcf6b")],
	"magma":[preload("res://art/arena_v062/magma_floor.svg"),Color(0.86,0.8,0.8),Color("#ff8a4c")],
	"frost":[preload("res://art/arena_v060/frost_floor.svg"),Color(0.66,0.72,0.8),Color("#9fe4ff")],
	"reactor":[preload("res://art/arena_v060/reactor_floor.svg"),Color(0.95,1.0,1.08),Color("#6fd0ff")],
}
const TILE := 240.0
const COVER_ART := ["fuel_tank","shipping_crate","hazard_barrel","engine","coolant","explosive","console","battery","plasma_battery","crate"]
const SIGN_TONES := [Color("#9fe4ff"),Color("#ff9aa0"),Color("#ffe39a"),Color("#9dffbf")]
const FOES := {"runner":["enemy_runner",58.0],"swarm":["enemy_swarm",46.0],"bomber":["enemy_bomber",62.0],"shooter":["shooter",64.0],"boss":["boss_overlord",148.0]}
const OWN := Color("#83e7c2")
const BLUE := Color("#81baff")
const ORANGE := Color("#ffb470")
const HURT := Color("#ff5d62")

var snapshot: Dictionary = {}
var display_positions: Dictionary = {}
var facing: Dictionary = {}
var room_id := -1
var stick := Vector2.ZERO
var pointer := -2
var touch_origin := Vector2.ZERO
var camera := WORLD*0.5
var clock := 0.0
var effects: Array[Dictionary] = []
var calm := false   # reduced effects: no beams' flicker, no shake
var words := {"go":"GO!","help":"HELP!","wave":"WAVE %d","boss":"BOSS!","signs":["HELLO!","HELP!","COME HERE!","WELL DONE!"],"places":{}}
var plan: Dictionary = {}       # plan of the place, see plan() in online/arena.py
var art: Dictionary = {}        # kept here: a texture nobody holds is gone before it is drawn
var mech_art: Dictionary = {}
# Where everybody was, by server step: "p3" -> [[step, place], …]
var tracks: Dictionary = {}
var play_step := 0.0
var newest := 0.0
var gap := 1.0
var quiet := 0.0
var last_event := -1
# Own mech, ahead of the server
var own_at := Vector2.ZERO
var own_fix := Vector2.ZERO
var steer := Vector2.ZERO
var history: Array[Dictionary] = []
var dash_left := 0.0
var dash_wait := 0.0
# The same fight in 3D, where the player switched it on (see ui/showroom_3d.gd for the switch).
const Live3D = preload("res://ui/live_3d.gd")
const Showroom = preload("res://ui/showroom_3d.gd")
var room: Live3D
var room_delta := 0.0
var backdrop: TextureRect       # behind the whole page (set by the page): the 3D fight fills the screen
var shade: GradientTexture2D

func fills_screen() -> bool:
	return backdrop!=null and backdrop.visible

# Every frame: does the picture lie behind the whole page or only in the field?
func _spread() -> void:
	if backdrop==null:
		return
	var whole := room!=null and is_visible_in_tree()
	if backdrop.visible!=whole:
		backdrop.visible = whole
		backdrop.texture = room.get_texture() if whole else null
		spread.emit(whole)
	elif whole and backdrop.texture==null:
		backdrop.texture = room.get_texture()
	if whole:
		backdrop.queue_redraw()
	if room!=null:
		room.frame = Rect2(get_global_transform().affine_inverse()*backdrop.global_position,backdrop.size) if whole else Rect2()

func show_behind(picture: TextureRect) -> void:
	backdrop = picture
	backdrop.draw.connect(_draw_backdrop)
	visibility_changed.connect(_spread)

func _draw_red(on: Control, area: Vector2, part: float) -> void:
	for i in range(3):
		on.draw_rect(Rect2(Vector2.ZERO,area).grow(-7.0*i),Color(HURT,(0.6-0.18*i)*(1.0-part)),false,8.0)

func _draw_backdrop() -> void:
	var area := backdrop.size
	# Dark at the top and at the bottom, so that words and numbers stay readable in every hall.
	if shade==null:
		var ramp := Gradient.new()
		ramp.offsets = PackedFloat32Array([0.0,1.0])
		ramp.colors = PackedColorArray([Color(0.02,0.04,0.08,0.78),Color(0.02,0.04,0.08,0.0)])
		shade = GradientTexture2D.new()
		shade.gradient = ramp
		shade.width = 4
		shade.height = 64
		shade.fill_to = Vector2(0,1)
	backdrop.draw_texture_rect(shade,Rect2(0,0,area.x,minf(130.0,area.y*0.22)),false)
	var deep := minf(190.0,area.y*0.30)
	backdrop.draw_texture_rect(shade,Rect2(0,area.y-deep,area.x,-deep),false)
	for effect in effects:
		if effect.kind=="red":
			_draw_red(backdrop,area,clampf(effect.age/effect.life,0.0,1.0))
var frame_average := 0.016

func _in_3d() -> bool:
	var wanted := Showroom.allowed and not snapshot.is_empty()
	if wanted and room==null:
		room = Live3D.new()
		add_child(room)
		room.picture_empty.connect(func() -> void:
			Showroom.refused = true
			Showroom.allowed = false
			queue_redraw())
	elif not wanted and room!=null:
		room.queue_free()
		room = null
	return room!=null

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	custom_minimum_size = Vector2(0,220)
	for id in ["joystick_base","joystick_knob","explosion_large","repair"]+COVER_ART:
		art[id] = AtlasSkin.art(id)
	art["frost_crystal"] = load("res://art/arena_v060/frost_crystal.svg")
	for kind in FOES:
		art[FOES[kind][0]] = AtlasSkin.art(FOES[kind][0])

# ---------- what the server says ----------
func update_state(value: Dictionary) -> void:
	var fresh := int(value.get("id",-1))!=room_id
	var step := float(value.get("tick",newest+3.0))
	if fresh:
		_forget()
		room_id = int(value.get("id",-1))
		if room_id>=0 and value.get("status","")=="active":
			sound.emit("fight")
		release()
	elif not value.is_empty() and step<newest:
		return   # an answer that was overtaken by a newer one
	var before := snapshot
	snapshot = value
	if value.get("place") is Dictionary:
		plan = value.place
	quiet = 0.0
	if value.is_empty():
		queue_redraw()
		return
	if fresh:
		play_step = step
	elif step>newest:
		gap = lerpf(gap,clampf(step-newest,1.0,10.0),0.2)
	newest = step
	var seen := {}
	for list in [["p","players"],["e","enemies"],["s","shots"]]:
		for thing in value.get(list[1],[]):
			var key: String = list[0]+str(int(thing.get("id",0)))
			seen[key] = true
			_note(key,step,Vector2(float(thing.x),float(thing.y)))
	for key in tracks.keys():
		if not seen.has(key):
			tracks.erase(key)
	for player in value.get("players",[]):
		var id := int(player.id)
		var place := Vector2(float(player.x),float(player.y))
		if not display_positions.has(id) or (display_positions[id] as Vector2).distance_to(place)>150.0:
			display_positions[id] = place
	_follow_own(before)
	_play_events(value.get("events",[]),fresh)
	queue_redraw()

# The fight is over: the verdict stands in the field until the result page comes.
func finish(verdict: String) -> void:
	effects = effects.filter(func(effect): return effect.kind!="banner")
	_effect({"kind":"banner","p":Vector2.ZERO,"text":verdict,"life":2.2})

func _forget() -> void:
	display_positions.clear()
	facing.clear()
	effects.clear()
	tracks.clear()
	history.clear()
	last_event = -1
	newest = 0.0
	gap = 1.0
	own_fix = Vector2.ZERO
	steer = Vector2.ZERO
	dash_left = 0.0
	dash_wait = 0.0

func _note(key: String, step: float, place: Vector2) -> void:
	if not tracks.has(key):
		tracks[key] = []
	var track: Array = tracks[key]
	if not track.is_empty():
		if track[-1][0]>=step:
			return
		if (track[-1][1] as Vector2).distance_to(place)>150.0:
			track.clear()   # came back somewhere else
	track.append([step,place])
	if track.size()>14:
		track.pop_front()

func _place(key: String, fallback: Vector2) -> Vector2:
	var track: Array = tracks.get(key,[])
	if track.is_empty():
		return fallback
	for i in range(track.size()-1,0,-1):
		if play_step>=track[i-1][0]:
			var part := clampf((play_step-track[i-1][0])/(track[i][0]-track[i-1][0]),0.0,1.0)
			return (track[i-1][1] as Vector2).lerp(track[i][1],part)
	return track[0][1]

func release() -> void:
	pointer = -2
	stick = Vector2.ZERO

func own_player() -> Dictionary:
	for player in snapshot.get("players",[]):
		if player.id==snapshot.get("you"):
			return player
	return {}

# ---------- own mech ----------
func push_out(at: Vector2, radius: float = RADIUS) -> Vector2:
	for cover in plan.get("cover",[]):
		var middle := Vector2(cover[0],cover[1])
		var reach: float = cover[2]+radius
		if at.distance_squared_to(middle)<reach*reach:
			at = middle+(at-middle).normalized()*reach if at!=middle else middle+Vector2(reach,0)
	return at.clamp(Vector2(radius,radius),WORLD-Vector2(radius,radius))

func _pace(at: Vector2) -> float:
	for spot in plan.get("snow",[]):
		if at.distance_squared_to(Vector2(spot[0],spot[1]))<float(spot[2])*float(spot[2]):
			return float(plan.get("pace",1.0))
	return 1.0

func _belt(at: Vector2) -> Vector2:
	for belt in plan.get("belts",[]):
		if Rect2(belt[0],belt[1],belt[2],belt[3]).has_point(at):
			return Vector2(belt[4],belt[5])
	return Vector2.ZERO

# One stretch of the way, with the rules of _move in online/arena.py.
func walk(at: Vector2, way: Vector2, dashing: bool, delta: float) -> Vector2:
	return push_out(at+(way*(DASH_SPEED if dashing else SPEED*_pace(at))+_belt(at))*delta)

# The page tells what it sent: from here on the own mech moves this way.
func steered(number: int, way: Vector2, dash: bool) -> void:
	steer = way.limit_length(1.0)
	if dash and dash_wait<=0.0 and steer.length()>0.0 and _can_move():
		dash_left = 0.2
		dash_wait = 3.0
	history.append({"seq":number,"move":Vector2.ZERO})
	if history.size()>40:
		history.pop_front()

func _can_move() -> bool:
	var own := own_player()
	return snapshot.get("status","")=="active" and not own.is_empty() and float(own.hp)>0.0 and float(snapshot.get("wait",0))<=0.0

# The server's place plus every step it did not know about yet.
func _follow_own(before: Dictionary) -> void:
	var own := own_player()
	if own.is_empty():
		return
	var known := int(own.get("seq",-1))
	while history.size()>1 and int(history[0].seq)<=known:
		history.pop_front()
	if not history.is_empty() and int(history[0].seq)<=known:
		history[0].move = Vector2.ZERO
	var place := Vector2(float(own.x),float(own.y))
	for entry in history:
		place = push_out(place+entry.move)
	var was_down := false
	for player in before.get("players",[]):
		if player.id==own.id and float(player.hp)<=0.0:
			was_down = true
	if before.is_empty() or was_down or own_at.distance_to(place)>120.0:
		own_at = place
		own_fix = Vector2.ZERO
		display_positions[int(own.id)] = place
	else:
		own_fix = place-own_at
	if float(own.get("dash_cd",0))>dash_wait+0.5:
		dash_wait = float(own.dash_cd)

func _move_own(delta: float) -> void:
	dash_left = maxf(0.0,dash_left-delta)
	dash_wait = maxf(0.0,dash_wait-delta)
	# Without any word from the server for half a second it would only be guessing.
	if _can_move() and not history.is_empty() and quiet<0.5:
		var before := own_at
		own_at = walk(own_at,steer,dash_left>0.0,delta)
		history[-1].move += own_at-before
	var part := own_fix*(1.0-exp(-delta*10.0))
	own_at += part
	own_fix -= part

# ---------- who can be hit ----------
func _targets(player: Dictionary, state: Dictionary) -> Array[Vector2]:
	var found: Array[Vector2] = []
	if state.get("mode")=="coop":
		for enemy in state.get("enemies",[]):
			found.append(Vector2(float(enemy.x),float(enemy.y)))
	else:
		for other in state.get("players",[]):
			if other.id!=player.id and int(other.hp)>0 and (state.get("mode")!="tdm" or int(other.get("team",0))!=int(player.get("team",0))):
				found.append(Vector2(float(other.x),float(other.y)))
	return found

# The game fires by itself as soon as somebody is near; the server checks distance and obstacles.
func target_in_range() -> bool:
	var own := own_player()
	if own.is_empty() or int(own.hp)<=0:
		return false
	var at := Vector2(float(own.x),float(own.y))
	return _targets(own,snapshot).any(func(point): return at.distance_to(point)<=RANGE+70.0)

# ---------- what happened ----------
func _play_events(events: Array, fresh: bool) -> void:
	for event in events:
		var number := int(event.n)
		if number<=last_event:
			continue
		last_event = number
		if not fresh:
			_show_event(event)

func _show_event(event: Dictionary) -> void:
	var you := int(snapshot.get("you",-1))
	var at := Vector2(float(event.get("x",0)),float(event.get("y",0)))
	var by := int(event.get("a",-1))
	match str(event.k):
		"shot","push":
			var victim: String = ("e" if snapshot.get("mode")=="coop" else "p")+str(int(event.v))
			if event.k=="shot":
				_effect({"kind":"beam","p":at,"key":victim,"from":by,"look":_look_of(by,"beam"),"life":0.22})
				if by==you:
					sound.emit("laser")
			_hit(at,victim,int(event.d),bool(event.z))
			if victim=="p"+str(you):
				_effect({"kind":"red","p":at,"life":0.35})
				sound.emit("hurt")
		"hurt":
			_hit(at,"p"+str(int(event.v)),int(event.d),bool(event.z))
			if int(event.v)==you:
				_effect({"kind":"red","p":at,"life":0.35})
				sound.emit("hurt")
		"boom":
			if event.get("fire",false):
				_effect({"kind":"fire","p":at,"size":float(event.get("size",60)),"life":0.8})
				# Vents go off all the time: only the ones nearby are heard.
				if at.distance_to(_player_at(you))<330.0:
					sound.emit("eruption")
			else:
				_effect({"kind":"boom","p":at,"size":float(event.get("size",80))*2.0,"life":0.45})
				sound.emit("explosive")
		"pulse":
			_effect({"kind":"pulse","p":_player_at(by),"key":"p"+str(by),"life":0.45})
			sound.emit("pulse")
		"dash":
			_effect({"kind":"trail","p":_player_at(by),"key":"p"+str(by),"life":0.3})
			sound.emit("dash")
		"back":
			_effect({"kind":"back","p":_player_at(by),"key":"p"+str(by),"life":0.6})
			if by==you:
				sound.emit("shield")
		"repair","power":
			_effect({"kind":"gain","p":at,"key":"p"+str(by),"tone":Color("#7dffb0") if event.k=="repair" else Color("#d79bff"),"life":0.7})
			if by==you:
				sound.emit(event.k if event.k=="repair" else "levelup")
		"sign":
			_show_sign(by,int(event.get("w",0)))
		"wave":
			var last: bool = int(event.w)>=int(snapshot.get("waves",5))
			_effect({"kind":"banner","p":at,"text":words.boss if last else words.wave % int(event.w),"life":1.6})
			sound.emit("boss_alarm" if last else "wave")

# One bubble per mech: a new sign takes the place of the one before.
func _show_sign(by: int, which: int) -> void:
	if which<0 or which>=words.signs.size():
		return
	effects = effects.filter(func(effect): return effect.kind!="sign" or effect.from!=by)
	_effect({"kind":"sign","p":_player_at(by),"key":"p"+str(by),"from":by,"text":words.signs[which],"tone":SIGN_TONES[which%SIGN_TONES.size()],"life":2.6})
	sound.emit("signal")

func _effect(effect: Dictionary) -> void:
	if effects.size()<70:
		effect["age"] = 0.0
		effects.append(effect)
		if room!=null:
			room.happen(effect,self)

func _hit(at: Vector2, key: String, amount: int, final: bool) -> void:
	sound.emit("explosive" if final else "hit")
	_effect({"kind":"number","p":at,"key":key,"text":str(amount),"life":0.7})
	_effect({"kind":"boom","p":at,"size":96.0,"life":0.5} if final else {"kind":"spark","p":at,"key":key,"life":0.25})

func _player_at(id: int) -> Vector2:
	return display_positions.get(id,WORLD*0.5)

func _look_of(id: int, part: String) -> String:
	for player in snapshot.get("players",[]):
		if int(player.id)==id:
			return String(player.get("look",{}).get(part,""))
	return ""

func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	clock += delta
	room_delta += delta
	_spread()
	frame_average = lerpf(frame_average,delta,0.05)
	quiet += delta
	for effect in effects:
		effect.age += delta
	effects = effects.filter(func(effect): return effect.age<effect.life)
	if snapshot.get("status","")=="active":
		# Runs a little behind the newest state and speeds up or slows down gently to stay there.
		var drift := newest-gap-1.0-play_step
		if absf(drift)>12.0:
			play_step += drift
		else:
			play_step += delta*TICKS*clampf(1.0+drift*0.15,0.4,1.6)
		_move_own(delta)
		for player in snapshot.get("players",[]):
			var id := int(player.id)
			var previous: Vector2 = display_positions.get(id,Vector2.ZERO)
			var place := own_at if player.id==snapshot.get("you") else _place("p"+str(id),Vector2(float(player.x),float(player.y)))
			if absf(place.x-previous.x)>delta*40.0:
				facing[id] = place.x<previous.x
			display_positions[id] = place
	queue_redraw()

# ---------- steering ----------
func _gui_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed and pointer==-2:
			pointer = event.index
			touch_origin = event.position
			stick = Vector2.ZERO
		elif not event.pressed and pointer==event.index:
			release()
		accept_event()
	elif event is InputEventScreenDrag and pointer==event.index:
		stick = ((event.position-touch_origin)/70.0).limit_length(1)
		accept_event()
	elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		if event.pressed and pointer==-2:
			pointer = -1
			touch_origin = event.position
			stick = Vector2.ZERO
		elif not event.pressed and pointer==-1:
			release()
		accept_event()
	elif event is InputEventMouseMotion and pointer==-1:
		stick = ((event.position-touch_origin)/70.0).limit_length(1)
		accept_event()

# ---------- drawing ----------
func _view_scale() -> float:
	# Fills the longer side, but never so close that there is too little to see; the camera follows.
	var tall := size.y/WORLD.y
	return maxf(minf(size.x/WORLD.x,tall),minf(minf(maxf(size.x/WORLD.x,tall),tall*1.5),1.35))

func _screen(point: Vector2, height: float = 24.0) -> Vector2:
	if room!=null:
		return room.spot(point,height,size)
	return size*0.5+(point-camera)*_view_scale()

func _sprite(texture: Texture2D, at: Vector2, extent: float, flip: bool = false, tint: Color = Color.WHITE, angle: float = 0.0) -> void:
	if texture==null:
		return
	var shown := texture.get_size()*(extent/maxf(texture.get_width(),texture.get_height()))
	draw_set_transform(at,angle,Vector2(-1.0 if flip else 1.0,1.0))
	draw_texture_rect(texture,Rect2(-shown*0.5,shown),false,tint)
	draw_set_transform(Vector2.ZERO)

func _mech(look: String) -> Texture2D:
	if not mech_art.has(look):
		mech_art[look] = Look.mech(look,"player_mk3")
	return mech_art[look]

func _team_color(player: Dictionary) -> Color:
	if player.id==snapshot.get("you"):
		return OWN
	match str(snapshot.get("mode","")):
		"coop": return BLUE
		"tdm": return BLUE if int(player.get("team",0))==0 else ORANGE
	return ORANGE

func _write(value: String, at: Vector2, points: int, ink: Color, edge: int = 6) -> void:
	var font := get_theme_default_font()
	var place := at-Vector2(font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,points).x*0.5,0)
	draw_string_outline(font,place,value,HORIZONTAL_ALIGNMENT_LEFT,-1,points,edge,Color(0.04,0.08,0.14,ink.a))
	draw_string(font,place,value,HORIZONTAL_ALIGNMENT_LEFT,-1,points,ink)

func _draw() -> void:
	var deep := _in_3d()
	if not deep or not fills_screen():
		draw_rect(Rect2(Vector2.ZERO,size),Color("#0f1c28"))
	if snapshot.is_empty() or size.x<60.0 or size.y<60.0:
		return
	if deep:
		room.show_field(self,room_delta)
		room_delta = 0.0
		_draw_over()
		_draw_front()
		return
	var zoom := _view_scale()
	var own_place: Vector2 = display_positions.get(int(snapshot.get("you",-1)),WORLD*0.5)
	var half := size*0.5/zoom
	camera = Vector2(
		WORLD.x*0.5 if half.x*2.0>=WORLD.x else clampf(own_place.x,half.x,WORLD.x-half.x),
		WORLD.y*0.5 if half.y*2.0>=WORLD.y else clampf(own_place.y,half.y,WORLD.y-half.y))
	_draw_ground(zoom)
	_draw_packs(zoom)
	for mark in snapshot.get("marks",[]):
		var part := clampf(1.0-float(mark.t)/1.1,0.0,1.0)
		var middle := _screen(Vector2(float(mark.x),float(mark.y)))
		draw_circle(middle,float(mark.r)*zoom,Color(HURT,0.16))
		draw_circle(middle,float(mark.r)*zoom*part,Color(HURT,0.28))
		draw_arc(middle,float(mark.r)*zoom,0,TAU,48,Color(HURT,0.9),3.0,true)
	for cover in plan.get("cover",[]):
		var spot := _screen(Vector2(cover[0],cover[1]))
		_shadow(spot+Vector2(0,cover[2]*zoom*0.3),cover[2]*zoom*1.05)
		_sprite(art.get(str(cover[3]) if cover.size()>3 else "",art.crate),spot,cover[2]*2.5*zoom)
	for player in snapshot.get("players",[]):
		if int(player.hp)<=0:
			_draw_down(player,zoom)
	for enemy in snapshot.get("enemies",[]):
		_draw_enemy(enemy,own_place,zoom)
	for player in snapshot.get("players",[]):
		if int(player.hp)>0:
			_draw_player(player,zoom)
	for shot in snapshot.get("shots",[]):
		var place := _screen(_place("s"+str(int(shot.get("id",0))),Vector2(float(shot.x),float(shot.y))))
		draw_circle(place,13*zoom,Color(1.0,0.45,0.25,0.35))
		draw_circle(place,7*zoom,Color("#ffd9a0"))
	for effect in effects:
		_draw_effect(effect,zoom)
	_draw_front()

# What always lies over the picture: arrows, boss bar, words, stick.
func _draw_front() -> void:
	_draw_pointers()
	_draw_boss_bar()
	var wait := float(snapshot.get("wait",0))
	if wait>0.0 and snapshot.get("status","")=="active":
		_write(str(ceili(wait)),size*0.5+Vector2(0,30),96,Color("#ffe39a"),16)
		_draw_place_name()
	elif newest>0.0 and snapshot.get("status","")=="active" and snapshot.has("wait") and newest<78.0:
		_write(words.go,size*0.5+Vector2(0,24),72,Color("#ffe39a"),14)
	if pointer!=-2:
		_sprite(art.joystick_base,touch_origin,120,false,Color(1,1,1,0.72))
		_sprite(art.joystick_knob,touch_origin+stick*44,44)

# Over the 3D picture: names, bars, numbers and signs stay flat and readable.
func _draw_over() -> void:
	for enemy in snapshot.get("enemies",[]):
		var most := maxf(1.0,float(enemy.get("max",enemy.get("hp",1))))
		if float(enemy.hp)<most and str(enemy.get("kind",""))!="boss":
			_bar(_screen(_place("e"+str(int(enemy.get("id",0))),Vector2(float(enemy.x),float(enemy.y))),76.0),46.0,float(enemy.hp)/most,HURT,6.0)
	for player in snapshot.get("players",[]):
		var id := int(player.id)
		var place: Vector2 = display_positions.get(id,Vector2(float(player.x),float(player.y)))
		if int(player.hp)>0:
			var bar := _bar(_screen(place,Live3D.HEADS+18.0),66.0,float(player.hp)/100.0,_team_color(player))
			_write(str(player.get("name","")),bar.position+Vector2(bar.size.x*0.5,-6),17,Color.WHITE,5)
		elif snapshot.get("mode")=="coop" and not player.get("left",false):
			_write(words.help,_screen(place,60.0),20,Color("#ffe39a"))
	for effect in effects:
		if effect.kind in ["banner","sign","number"] or (effect.kind=="red" and not fills_screen()):
			_draw_effect(effect,_view_scale())

func _shadow(at: Vector2, radius: float) -> void:
	draw_set_transform(at+Vector2(0,radius*0.95),0.0,Vector2(1.0,0.38))
	draw_circle(Vector2.ZERO,radius,Color(0,0,0,0.35))
	draw_set_transform(Vector2.ZERO)

func _draw_ground(zoom: float) -> void:
	var look: Array = FLOORS.get(str(plan.get("floor","")),FLOORS.scrapyard)
	var ground := Rect2(_screen(Vector2.ZERO),WORLD*zoom)
	# Tiles keep their shape and move with the camera; outside of the edge they are almost dark.
	draw_set_transform(ground.position,0.0,Vector2.ONE*(zoom*TILE/look[0].get_width()))
	var unit: float = look[0].get_width()/TILE
	var around := ceilf(maxf(size.x,size.y)/zoom/TILE)*TILE
	draw_texture_rect(look[0],Rect2(-Vector2.ONE*around*unit,(WORLD.snapped(Vector2.ONE*TILE)+Vector2.ONE*around*2.0)*unit),true,Color(look[1].r*0.3,look[1].g*0.3,look[1].b*0.34))
	draw_texture_rect(look[0],Rect2(Vector2.ZERO,WORLD*unit),true,look[1])
	draw_set_transform(Vector2.ZERO)
	for spot in plan.get("snow",[]):
		_draw_snow(_screen(Vector2(spot[0],spot[1])),float(spot[2])*zoom,zoom,float(spot[0])*0.1)
	for belt in plan.get("belts",[]):
		_draw_belt(Rect2(_screen(Vector2(belt[0],belt[1])),Vector2(belt[2],belt[3])*zoom),Vector2(belt[4],belt[5])*zoom,zoom)
	for vent in plan.get("vents",[]):
		_draw_vent(_screen(Vector2(vent[0],vent[1])),float(vent[2])*zoom,float(vent[0])*0.07+float(vent[1])*0.03)
	draw_rect(ground,look[2],false,4.0)

# An uneven outline around a circle; the same place always gives the same shape.
func _patch(at: Vector2, radius: float, seed_value: float, rough: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i in range(44):
		var angle := TAU*i/44.0
		points.append(at+Vector2.from_angle(angle)*radius*(1.0-rough+rough*0.6*sin(angle*5.0+seed_value)+rough*0.4*sin(angle*8.0+seed_value*2.3)))
	return points

func _draw_snow(at: Vector2, radius: float, zoom: float, seed_value: float) -> void:
	draw_colored_polygon(_patch(at+Vector2(0,radius*0.05),radius*1.03,seed_value,0.05),Color("#6f9cc4"))
	draw_colored_polygon(_patch(at,radius*1.02,seed_value,0.05),Color("#c4dcee"))
	draw_colored_polygon(_patch(at-Vector2(radius,radius)*0.04,radius*0.84,seed_value+1.7,0.08),Color("#dcebf7"))
	draw_colored_polygon(_patch(at-Vector2(radius,radius)*0.09,radius*0.55,seed_value+3.1,0.1),Color("#eef6fc"))
	for i in range(8):
		var spot := at+Vector2.from_angle(i*2.4+seed_value)*radius*(0.22+0.08*i)
		var glint := 0.6 if calm else 0.25+0.5*absf(sin(clock*1.7+i*1.9))
		for turn in range(3):
			var arm := Vector2.from_angle(PI*turn/3.0+i)*6.0*zoom
			draw_line(spot-arm,spot+arm,Color("#5c9fd6",glint),2.0*zoom,true)

func _draw_belt(area: Rect2, way: Vector2, zoom: float) -> void:
	draw_rect(area,Color("#131c2c"))
	var ahead := way.normalized()
	var side := ahead.orthogonal()
	var middle := area.get_center()
	var long := absf(area.size.dot(ahead))
	var wide := absf(area.size.dot(side))
	var gap_between := 56.0*zoom
	var shift := 0.0 if calm else fposmod(clock*way.length(),gap_between)
	var along := shift-long*0.5
	while along<long*0.5-22.0*zoom:
		var tip := middle+ahead*(along+20.0*zoom)
		if along>-long*0.5+4.0*zoom:
			for half in [-1.0,1.0]:
				draw_line(tip,tip-ahead*18.0*zoom+side*half*wide*0.3,Color("#ffd36b",0.62),7.0*zoom,true)
		along += gap_between
	for half in [-1.0,1.0]:
		var rim: Vector2 = middle+side*half*(wide*0.5-3.0*zoom)
		draw_line(rim-ahead*long*0.5,rim+ahead*long*0.5,Color("#7fa2c9"),6.0*zoom)

# Quiet between two eruptions: a scorched hollow with glowing cracks. The warning is drawn over it in red.
func _draw_vent(at: Vector2, radius: float, seed_value: float) -> void:
	var heat := 0.6 if calm else 0.55+0.2*sin(clock*2.0+seed_value)
	draw_colored_polygon(_patch(at,radius,seed_value,0.06),Color("#6b3a26"))
	draw_colored_polygon(_patch(at,radius*0.9,seed_value,0.07),Color("#21100d"))
	for i in range(6):
		var angle := TAU*i/6.0+seed_value
		var crack := PackedVector2Array([at])
		for step in range(1,4):
			crack.append(at+Vector2.from_angle(angle+0.32*sin(seed_value*3.0+i*2.1+step*1.9))*radius*0.27*step)
		draw_polyline(crack,Color("#ff5a1f",heat*0.55),radius*0.12,true)
		draw_polyline(crack,Color("#ffb04a",heat),radius*0.045,true)
	draw_colored_polygon(_patch(at,radius*0.24,seed_value+1.0,0.14),Color("#ff7a2a",heat))
	draw_colored_polygon(_patch(at,radius*0.13,seed_value+2.0,0.14),Color("#ffe0a0",heat))

# Before the start: where this is and what to look out for.
func _draw_place_name() -> void:
	var about: Array = words.places.get(str(plan.get("floor","")),[])
	if about.size()<2:
		return
	_write(about[0],Vector2(size.x*0.5,size.y*0.5-86),_fit(about[0],40),Color("#ffe39a"),12)
	_write(about[1],Vector2(size.x*0.5,size.y*0.5+82),_fit(about[1],22),Color.WHITE,8)

# As big as wanted, but never wider than the field.
func _fit(value: String, points: int) -> int:
	var wide := get_theme_default_font().get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,points).x
	return points if wide<=size.x-24.0 else maxi(17,floori(points*(size.x-24.0)/wide))

func _draw_packs(zoom: float) -> void:
	var ready: Array = snapshot.get("packs",[])
	var pads: Array = plan.get("packs",[])
	for i in range(mini(pads.size(),ready.size())):
		var spot := _screen(Vector2(pads[i][1],pads[i][2]))
		var tone := Color("#7dffb0") if pads[i][0]=="repair" else Color("#d79bff")
		var on: bool = ready[i]
		if on:
			draw_circle(spot,(34.0+(0.0 if calm else sin(clock*4.0)*3.0))*zoom,Color(tone,0.2))
		if pads[i][0]=="repair":
			_sprite(art.repair,spot,72*zoom,false,Color.WHITE if on else Color(0.45,0.5,0.58,0.8))
		elif on:
			_sprite(art.plasma_battery,spot,52*zoom)
		else:
			draw_arc(spot,20*zoom,0,TAU,28,Color(tone,0.35),3.0,true)

func _bar(middle: Vector2, wide: float, part: float, tone: Color, tall: float = 8.0) -> Rect2:
	var bar := Rect2(middle-Vector2(wide*0.5,0),Vector2(wide,tall))
	draw_rect(bar.grow(2),Color("#0b1424"))
	draw_rect(Rect2(bar.position,Vector2(wide*clampf(part,0,1),tall)),tone)
	return bar

func _draw_enemy(enemy: Dictionary, own_place: Vector2, zoom: float) -> void:
	var look: Array = FOES.get(str(enemy.get("kind","runner")),FOES.runner)
	var place := _place("e"+str(int(enemy.get("id",0))),Vector2(float(enemy.x),float(enemy.y)))
	var at := _screen(place)
	_shadow(at,look[1]*0.32*zoom)
	if str(enemy.get("kind",""))=="bomber" and not calm:
		draw_circle(at,(26+sin(clock*9.0)*4.0)*zoom,Color(HURT,0.22))
	_sprite(art[look[0]],at,look[1]*zoom,place.x>own_place.x)
	var most := maxf(1.0,float(enemy.get("max",enemy.get("hp",1))))
	if float(enemy.hp)<most and str(enemy.get("kind",""))!="boss":
		_bar(at-Vector2(0,look[1]*0.62*zoom),42*zoom,float(enemy.hp)/most,HURT,6.0)

func _draw_boss_bar() -> void:
	for enemy in snapshot.get("enemies",[]):
		if str(enemy.get("kind",""))=="boss":
			_bar(Vector2(size.x*0.5,14),minf(size.x-40.0,460.0),float(enemy.hp)/maxf(1.0,float(enemy.max)),HURT,16.0)

# Knocked out: in co-op the mech stays where it fell until somebody helps.
func _draw_down(player: Dictionary, zoom: float) -> void:
	if snapshot.get("mode")!="coop" or player.get("left",false):
		return
	var id := int(player.id)
	var at := _screen(display_positions.get(id,Vector2(float(player.x),float(player.y))))
	_sprite(_mech(String(player.get("look",{}).get("mech",""))),at,70*zoom,false,Color(0.42,0.46,0.55,0.9),1.35)
	draw_arc(at,64*zoom,0,TAU,48,Color(BLUE,0.35),2.0,true)
	if float(player.get("rescue",0))>0.0:
		draw_arc(at,40*zoom,-PI*0.5,-PI*0.5+TAU*float(player.rescue),40,Color("#7dffb0"),7.0*zoom,true)
	_write(words.help,at-Vector2(0,44*zoom),20,Color("#ffe39a"))

func _draw_player(player: Dictionary, zoom: float) -> void:
	var id := int(player.id)
	var at := _screen(display_positions.get(id,Vector2(float(player.x),float(player.y))))
	var tint := _team_color(player)
	var look: Dictionary = player.get("look",{})
	_shadow(at,24*zoom)
	draw_arc(at+Vector2(0,20*zoom),24*zoom,0,TAU,32,tint,3.0,true)
	if player.id==snapshot.get("you"):
		draw_arc(at,RANGE*zoom,0,TAU,56,Color(tint,0.22),2.0,true)
	if float(player.get("power",0))>0:
		draw_circle(at,36*zoom,Color(0.84,0.6,1.0,0.28))
	if look.get("aura","")!="":
		Look.draw_aura(self,String(look.aura),at,30*zoom,clock,calm)
	if float(player.get("dash_time",0))>0:
		draw_circle(at,34*zoom,Color(0.8,0.95,1.0,0.35))
	_sprite(_mech(String(look.get("mech",""))),at,74*zoom,facing.get(id,false),Color(1,1,1,0.45) if player.get("left",false) else Color.WHITE)
	if float(player.get("shield",0))>0:
		draw_circle(at,40*zoom,Color(0.5,0.9,1.0,0.18))
		draw_arc(at,40*zoom,0,TAU,40,Color(0.6,0.95,1.0,0.8),3.0,true)
	var bar := _bar(at-Vector2(0,50*zoom),60.0*zoom,float(player.hp)/100.0,tint)
	_write(str(player.get("name","")),bar.position+Vector2(bar.size.x*0.5,-6),17,Color.WHITE,5)

func _effect_at(effect: Dictionary) -> Vector2:
	var key := String(effect.get("key",""))
	if key.begins_with("p"):
		return display_positions.get(int(key.substr(1)),effect.p)
	return _place(key,effect.p) if key!="" else effect.p

func _draw_effect(effect: Dictionary, zoom: float) -> void:
	var at := _screen(_effect_at(effect))
	var part: float = effect.age/effect.life
	match effect.kind:
		"beam":
			var from := _screen(display_positions.get(effect.from,effect.p))
			var tone := Look.beam(effect.look,clock) if effect.look!="" else Color("#7cf6ff")
			for layer in [[12.0,0.25],[6.0,0.8]]:
				draw_line(from,at,Color(tone,layer[1]*(1.0-part)),layer[0]*zoom,true)
			draw_line(from,at,Color(1,1,1,1.0-part),2.5*zoom,true)
		"pulse":
			draw_arc(at,PULSE_RANGE*zoom*ease(part,0.4),0,TAU,56,Color(0.49,0.96,1.0,1.0-part),9.0*zoom*(1.0-part)+1.0,true)
		"trail":
			draw_circle(_screen(effect.p),(26+18*part)*zoom,Color(0.8,0.95,1.0,0.4*(1.0-part)))
			draw_line(_screen(effect.p),at,Color(0.8,0.95,1.0,0.5*(1.0-part)),16.0*zoom*(1.0-part)+1.0,true)
		"back":
			draw_arc(at,(70-40*part)*zoom,0,TAU,48,Color(0.6,0.95,1.0,1.0-part),6.0*zoom,true)
		"gain":
			draw_arc(at,(24+34*part)*zoom,0,TAU,48,Color(effect.tone,1.0-part),6.0*zoom*(1.0-part)+1.0,true)
		"spark":
			draw_circle(at,(10+16*part)*zoom,Color(1.0,0.85,0.4,0.7*(1.0-part)))
		"boom":
			_sprite(art.explosion_large,at,float(effect.get("size",96))*(0.75+0.6*part)*zoom,false,Color(1,1,1,1.0-part*part))
		"fire":
			_draw_fire(at,float(effect.size)*zoom,part)
		"red":
			_draw_red(self,size,part)
		"banner":
			_write(effect.text,Vector2(size.x*0.5,size.y*0.3),58,Color(1.0,0.89,0.6,minf(1.0,(1.0-part)*2.5)),14)
		"sign":
			_draw_sign(effect,at,zoom)
		"number":
			_write(effect.text,at+Vector2(8,-34*zoom-46*part),26,Color(1.0,0.89,0.45,1.0-part*part),7)

# A column out of the ground: glow, flames that rise and shrink, sparks.
func _draw_fire(at: Vector2, radius: float, part: float) -> void:
	var fade := 1.0-part
	draw_circle(at,radius*(0.8+0.25*part),Color("#ff7a2f",0.5*fade))
	for i in range(5 if calm else 11):
		var way := Vector2.from_angle(i*2.4)*radius*(0.15+0.07*(i%8))
		var rise := radius*(0.5+0.17*(i%5))*part*1.7
		var tone := Color("#ffe08a") if i%3==0 else Color("#ff9a3d") if i%3==1 else Color("#ff5a2a")
		draw_circle(at+way-Vector2(0,rise),radius*(0.36-0.02*(i%5))*fade,Color(tone,0.85*fade))
	draw_arc(at,radius*(0.6+0.5*ease(part,0.4)),0,TAU,44,Color("#ffd27a",fade),radius*0.12*fade+1.0,true)
	_sprite(art.explosion_large,at-Vector2(0,radius*0.55*part),radius*(1.7+0.7*part),false,Color(1,1,1,fade))

# A bubble over the mech; whoever is outside of the picture is heard at the edge.
func _draw_sign(effect: Dictionary, at: Vector2, zoom: float) -> void:
	var font := get_theme_default_font()
	var box := font.get_string_size(effect.text,HORIZONTAL_ALIGNMENT_LEFT,-1,22)+Vector2(22,8)
	var fade := minf(1.0,(effect.life-effect.age)*3.0)
	var middle := at-Vector2(0,74.0*zoom+30.0)
	var room := Rect2(box*0.5+Vector2(4,4),size-box-Vector2(8,8))
	var shown := middle.clamp(room.position,room.end)
	var plate := Rect2(shown-box*0.5,box)
	if shown.distance_to(middle)<30.0:
		draw_colored_polygon(PackedVector2Array([shown+Vector2(-9,box.y*0.5-1),shown+Vector2(9,box.y*0.5-1),shown+Vector2(0,box.y*0.5+12)]),Color(effect.tone,fade))
	draw_style_box(_bubble(effect.tone,fade),plate)
	draw_string(font,plate.position+Vector2(11,box.y*0.5+22*0.36),effect.text,HORIZONTAL_ALIGNMENT_LEFT,-1,22,Color("#0d1a2a",fade))

func _bubble(tone: Color, fade: float) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(tone,0.96*fade)
	style.set_corner_radius_all(12)
	return style

# Arrow at the edge for everybody who matters but is outside the picture: foes, and team mates who need help.
func _draw_pointers() -> void:
	var own := own_player()
	if own.is_empty():
		return
	for point in _targets(own,snapshot):
		_pointer(point,ORANGE)
	if snapshot.get("mode")=="coop":
		for player in snapshot.get("players",[]):
			if player.id!=own.id and int(player.hp)<=0 and not player.get("left",false):
				_pointer(Vector2(float(player.x),float(player.y)),Color("#7dffb0"))

func _pointer(point: Vector2, tone: Color) -> void:
	var inside := Rect2(Vector2.ZERO,size).grow(-22)
	var at := _screen(point)
	if inside.grow(20).has_point(at):
		return
	var edge := at.clamp(inside.position,inside.end)
	var way := (at-size*0.5).normalized()
	var side := way.orthogonal()*11.0
	draw_colored_polygon(PackedVector2Array([edge+way*16.0,edge+side,edge-side]),tone)
