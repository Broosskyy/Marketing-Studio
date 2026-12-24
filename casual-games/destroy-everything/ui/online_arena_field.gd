extends Control
signal sound(kind: String)
# Live arena: draws what the server sent with the art of the game. Touch anywhere to steer (floating stick).
# It decides nothing: hits, movement and points are the server's. To feel direct anyway, the own mech moves
# at once with the same rules and is pulled to the server's position softly; everybody else is shown a tenth
# of a second late, so that there are always two known positions to move between.
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const Look = preload("res://ui/cosmetic_art.gd")
const FLOOR = preload("res://art/arena_v060/scrapyard_floor.svg")
const WORLD := Vector2(960,600)
const RANGE := 125.0
const PULSE_RANGE := 170.0
const SPEED := 220.0
const DASH_SPEED := 480.0
const RADIUS := 18.0
const TICKS := 20.0
# The same obstacles and pads as in online/arena.py (a test compares them).
const COVER := [[400,300,38],[560,300,38],[270,170,30],[690,430,30],[270,430,30],[690,170,30]]
const PACKS := [["repair",480,80],["repair",480,520],["power",480,300]]
const COVER_ART := ["fuel_tank","fuel_tank","shipping_crate","shipping_crate","hazard_barrel","hazard_barrel"]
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
var words := {"go":"GO!","help":"HELP!","wave":"WAVE %d","boss":"BOSS!"}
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

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	custom_minimum_size = Vector2(0,220)
	for id in ["joystick_base","joystick_knob","explosion_large","repair","plasma_battery"]+COVER_ART:
		art[id] = AtlasSkin.art(id)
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
static func push_out(at: Vector2, radius: float = RADIUS) -> Vector2:
	for cover in COVER:
		var middle := Vector2(cover[0],cover[1])
		var reach: float = cover[2]+radius
		if at.distance_squared_to(middle)<reach*reach:
			at = middle+(at-middle).normalized()*reach if at!=middle else middle+Vector2(reach,0)
	return at.clamp(Vector2(radius,radius),WORLD-Vector2(radius,radius))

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
		own_at = push_out(own_at+steer*(DASH_SPEED if dash_left>0.0 else SPEED)*delta)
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
		"wave":
			var last: bool = int(event.w)>=int(snapshot.get("waves",5))
			_effect({"kind":"banner","p":at,"text":words.boss if last else words.wave % int(event.w),"life":1.6})
			sound.emit("boss_alarm" if last else "wave")

func _effect(effect: Dictionary) -> void:
	if effects.size()<70:
		effect["age"] = 0.0
		effects.append(effect)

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

func _screen(point: Vector2) -> Vector2:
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
	draw_rect(Rect2(Vector2.ZERO,size),Color("#0f1c28"))
	if snapshot.is_empty() or size.x<60.0 or size.y<60.0:
		return
	var zoom := _view_scale()
	var own_place: Vector2 = display_positions.get(int(snapshot.get("you",-1)),WORLD*0.5)
	var half := size*0.5/zoom
	camera = Vector2(
		WORLD.x*0.5 if half.x*2.0>=WORLD.x else clampf(own_place.x,half.x,WORLD.x-half.x),
		WORLD.y*0.5 if half.y*2.0>=WORLD.y else clampf(own_place.y,half.y,WORLD.y-half.y))
	var ground := Rect2(_screen(Vector2.ZERO),WORLD*zoom)
	draw_texture_rect(FLOOR,ground.grow(maxf(size.x,size.y)),false,Color(0.2,0.24,0.3))
	draw_texture_rect(FLOOR,ground,false,Color(0.72,0.78,0.86))
	draw_rect(ground,Color("#ffcf6b"),false,4.0)
	_draw_packs(zoom)
	for mark in snapshot.get("marks",[]):
		var part := clampf(1.0-float(mark.t)/1.1,0.0,1.0)
		var middle := _screen(Vector2(float(mark.x),float(mark.y)))
		draw_circle(middle,float(mark.r)*zoom,Color(HURT,0.16))
		draw_circle(middle,float(mark.r)*zoom*part,Color(HURT,0.28))
		draw_arc(middle,float(mark.r)*zoom,0,TAU,48,Color(HURT,0.9),3.0,true)
	for i in range(COVER.size()):
		var spot := _screen(Vector2(COVER[i][0],COVER[i][1]))
		_shadow(spot+Vector2(0,COVER[i][2]*zoom*0.3),COVER[i][2]*zoom*1.05)
		_sprite(art[COVER_ART[i]],spot,COVER[i][2]*2.5*zoom)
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
	_draw_pointers()
	_draw_boss_bar()
	var wait := float(snapshot.get("wait",0))
	if wait>0.0 and snapshot.get("status","")=="active":
		_write(str(ceili(wait)),size*0.5+Vector2(0,30),96,Color("#ffe39a"),16)
	elif newest>0.0 and snapshot.get("status","")=="active" and snapshot.has("wait") and newest<78.0:
		_write(words.go,size*0.5+Vector2(0,24),72,Color("#ffe39a"),14)
	if pointer!=-2:
		_sprite(art.joystick_base,touch_origin,120,false,Color(1,1,1,0.72))
		_sprite(art.joystick_knob,touch_origin+stick*44,44)

func _shadow(at: Vector2, radius: float) -> void:
	draw_set_transform(at+Vector2(0,radius*0.95),0.0,Vector2(1.0,0.38))
	draw_circle(Vector2.ZERO,radius,Color(0,0,0,0.35))
	draw_set_transform(Vector2.ZERO)

func _draw_packs(zoom: float) -> void:
	var ready: Array = snapshot.get("packs",[])
	for i in range(mini(PACKS.size(),ready.size())):
		var spot := _screen(Vector2(PACKS[i][1],PACKS[i][2]))
		var tone := Color("#7dffb0") if PACKS[i][0]=="repair" else Color("#d79bff")
		var on: bool = ready[i]
		if on:
			draw_circle(spot,(34.0+(0.0 if calm else sin(clock*4.0)*3.0))*zoom,Color(tone,0.2))
		if PACKS[i][0]=="repair":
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
		"red":
			for i in range(3):
				draw_rect(Rect2(Vector2.ZERO,size).grow(-7.0*i),Color(HURT,(0.6-0.18*i)*(1.0-part)),false,8.0)
		"banner":
			_write(effect.text,Vector2(size.x*0.5,size.y*0.3),58,Color(1.0,0.89,0.6,minf(1.0,(1.0-part)*2.5)),14)
		"number":
			_write(effect.text,at+Vector2(8,-34*zoom-46*part),26,Color(1.0,0.89,0.45,1.0-part*part),7)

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
