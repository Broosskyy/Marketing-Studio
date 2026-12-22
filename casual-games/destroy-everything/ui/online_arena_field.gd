extends Control
signal sound(kind: String)
# Live arena: draws what the server sent (20 times a second there, about 6 here) with the art of the
# game: floor, mechs in their skins, enemies, beams, hits. Touch anywhere to steer (floating stick).
# It decides nothing: hits and movement are the server's; damage numbers come from the health it reports.
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const Look = preload("res://ui/cosmetic_art.gd")
const FLOOR = preload("res://art/arena_v060/scrapyard_floor.svg")
const WORLD := Vector2(960,600)
const RANGE := 125.0
const PULSE_RANGE := 170.0
const OWN := Color("#83e7c2")
const BLUE := Color("#81baff")
const ORANGE := Color("#ffb470")

var snapshot: Dictionary = {}
var display_positions: Dictionary = {}
var enemy_positions: Array[Vector2] = []
var facing: Dictionary = {}
var room_id := -1
var stick := Vector2.ZERO
var pointer := -2
var touch_origin := Vector2.ZERO
var camera := WORLD*0.5
var clock := 0.0
var effects: Array[Dictionary] = []
var calm := false   # reduced effects: no beams' flicker, no shake
var enemy_art: Array[Texture2D] = []
var mech_art: Dictionary = {}   # kept here: a texture nobody holds is gone before it is drawn
var stick_base: Texture2D
var stick_knob: Texture2D

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	custom_minimum_size = Vector2(0,220)
	for id in ["enemy_runner","enemy_swarm","enemy_bomber"]:
		enemy_art.append(AtlasSkin.art(id))
	stick_base = AtlasSkin.art("joystick_base")
	stick_knob = AtlasSkin.art("joystick_knob")

func update_state(value: Dictionary) -> void:
	if int(value.get("id",-1))!=room_id:
		display_positions.clear()
		facing.clear()
		effects.clear()
		enemy_positions.clear()
		room_id = int(value.get("id",-1))
		if room_id>=0 and value.get("status","")=="active":
			sound.emit("fight")
		release()
	elif not value.is_empty():
		_compare(value)
	snapshot = value
	for player in snapshot.get("players",[]):
		var id := int(player.id)
		var target := Vector2(float(player.x),float(player.y))
		if not display_positions.has(id) or (display_positions[id] as Vector2).distance_to(target)>150.0:
			display_positions[id] = target
	var enemies: Array = snapshot.get("enemies",[])
	if enemies.size()!=enemy_positions.size():
		enemy_positions.clear()
		for enemy in enemies:
			enemy_positions.append(Vector2(float(enemy.x),float(enemy.y)))
	queue_redraw()

func release() -> void:
	pointer = -2
	stick = Vector2.ZERO

func own_player() -> Dictionary:
	for player in snapshot.get("players",[]):
		if player.id==snapshot.get("you"):
			return player
	return {}

# Everybody this player can hit, as positions.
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

# The game fires by itself as soon as somebody is in range; the player steers and uses abilities.
func target_in_range() -> bool:
	var own := own_player()
	if own.is_empty() or int(own.hp)<=0:
		return false
	var at := Vector2(float(own.x),float(own.y))
	return _targets(own,snapshot).any(func(point): return at.distance_to(point)<=RANGE)

# Health that dropped since the last answer becomes a beam, a number and sparks.
func _compare(next: Dictionary) -> void:
	var before := {}
	for player in snapshot.get("players",[]):
		before[int(player.id)] = player
	for player in next.get("players",[]):
		var old: Dictionary = before.get(int(player.id),{})
		if old.is_empty():
			continue
		var at := Vector2(float(player.x),float(player.y))
		if float(player.get("pulse_cd",0))>float(old.get("pulse_cd",0))+1.0:
			effects.append({"kind":"pulse","p":at,"age":0.0,"life":0.45})
			sound.emit("pulse")
		var lost := int(old.hp)-int(player.hp)
		if lost>0:
			_hit(at,lost,int(player.hp)<=0,_attacker_of(at,player,next))
			if player.id==next.get("you"):
				sound.emit("hurt")
	if next.get("mode")=="coop":
		var old_enemies: Array = snapshot.get("enemies",[])
		var new_enemies: Array = next.get("enemies",[])
		if int(next.get("wave",0))==int(snapshot.get("wave",0)):
			# The server only removes defeated enemies and keeps the order.
			var index := 0
			for enemy in old_enemies:
				var at := Vector2(float(enemy.x),float(enemy.y))
				var follow: Dictionary = new_enemies[index] if index<new_enemies.size() else {}
				if not follow.is_empty() and Vector2(float(follow.x),float(follow.y)).distance_to(at)<70.0 and int(follow.hp)<=int(enemy.hp):
					if int(follow.hp)<int(enemy.hp):
						_hit(at,int(enemy.hp)-int(follow.hp),false,_nearest_player(at,next))
					index += 1
				else:
					_hit(at,int(enemy.hp),true,_nearest_player(at,next))

func _attacker_of(at: Vector2, victim: Dictionary, state: Dictionary) -> Dictionary:
	if state.get("mode")=="coop":
		return {}
	var best: Dictionary = {}
	var nearest := RANGE+40.0
	for other in state.get("players",[]):
		if other.id==victim.id or int(other.hp)<=0 or (state.get("mode")=="tdm" and int(other.get("team",0))==int(victim.get("team",0))):
			continue
		var distance := at.distance_to(Vector2(float(other.x),float(other.y)))
		if distance<nearest:
			nearest = distance
			best = other
	return best

func _nearest_player(at: Vector2, state: Dictionary) -> Dictionary:
	var best: Dictionary = {}
	var nearest := PULSE_RANGE+40.0
	for player in state.get("players",[]):
		var distance := at.distance_to(Vector2(float(player.x),float(player.y)))
		if int(player.hp)>0 and distance<nearest:
			nearest = distance
			best = player
	return best

func _hit(at: Vector2, amount: int, final: bool, from: Dictionary) -> void:
	if effects.size()>60:
		return
	if not from.is_empty():
		effects.append({"kind":"beam","p":at,"from":int(from.id),"look":String(from.get("look",{}).get("beam","")),"age":0.0,"life":0.22})
	sound.emit("explosive" if final else "hit")
	if not from.is_empty() and from.id==snapshot.get("you"):
		sound.emit("laser")
	effects.append({"kind":"number","p":at,"text":str(amount),"age":0.0,"life":0.7})
	effects.append({"kind":"boom" if final else "spark","p":at,"age":0.0,"life":0.5 if final else 0.25})

func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	clock += delta
	for effect in effects:
		effect.age += delta
	effects = effects.filter(func(effect): return effect.age<effect.life)
	var enemies: Array = snapshot.get("enemies",[])
	for i in range(mini(enemies.size(),enemy_positions.size())):
		enemy_positions[i] = enemy_positions[i].lerp(Vector2(float(enemies[i].x),float(enemies[i].y)),1.0-exp(-delta*9.0))
	if snapshot.get("status","")=="active":
		for player in snapshot.get("players",[]):
			var id := int(player.id)
			var target := Vector2(float(player.x),float(player.y))
			var previous: Vector2 = display_positions.get(id,target)
			if absf(target.x-previous.x)>2.0:
				facing[id] = target.x<previous.x
			display_positions[id] = previous.lerp(target,1.0-exp(-delta*15.0))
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
	return maxf(minf(size.x/WORLD.x,size.y/WORLD.y),minf(size.y/WORLD.y,1.35))

func _screen(point: Vector2) -> Vector2:
	return size*0.5+(point-camera)*_view_scale()

func _sprite(texture: Texture2D, at: Vector2, extent: float, flip: bool = false, tint: Color = Color.WHITE) -> void:
	if texture==null:
		return
	var shown := texture.get_size()*(extent/maxf(texture.get_width(),texture.get_height()))
	draw_set_transform(at,0.0,Vector2(-1.0 if flip else 1.0,1.0))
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

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color("#0f1c28"))
	if snapshot.is_empty() or size.x<60.0 or size.y<60.0:
		return
	var zoom := _view_scale()
	var own_at: Vector2 = display_positions.get(int(snapshot.get("you",-1)),WORLD*0.5)
	var half := size*0.5/zoom
	camera = Vector2(
		WORLD.x*0.5 if half.x*2.0>=WORLD.x else clampf(own_at.x,half.x,WORLD.x-half.x),
		WORLD.y*0.5 if half.y*2.0>=WORLD.y else clampf(own_at.y,half.y,WORLD.y-half.y))
	var ground := Rect2(_screen(Vector2.ZERO),WORLD*zoom)
	draw_texture_rect(FLOOR,ground,false,Color(0.72,0.78,0.86))
	draw_rect(ground,Color("#ffcf6b"),false,4.0)
	for i in range(enemy_positions.size()):
		var at := _screen(enemy_positions[i])
		_shadow(at,16*zoom)
		_sprite(enemy_art[i%enemy_art.size()],at,52*zoom,enemy_positions[i].x>own_at.x)
	for player in snapshot.get("players",[]):
		_draw_player(player,zoom)
	for effect in effects:
		_draw_effect(effect,zoom)
	_draw_pointers(zoom)
	if pointer!=-2:
		_sprite(stick_base,touch_origin,120,false,Color(1,1,1,0.72))
		_sprite(stick_knob,touch_origin+stick*44,44)

func _shadow(at: Vector2, radius: float) -> void:
	draw_set_transform(at+Vector2(0,radius*0.95),0.0,Vector2(1.0,0.38))
	draw_circle(Vector2.ZERO,radius,Color(0,0,0,0.35))
	draw_set_transform(Vector2.ZERO)

func _draw_player(player: Dictionary, zoom: float) -> void:
	if int(player.hp)<=0:
		return
	var id := int(player.id)
	var at := _screen(display_positions.get(id,Vector2(float(player.x),float(player.y))))
	var tint := _team_color(player)
	var look: Dictionary = player.get("look",{})
	_shadow(at,24*zoom)
	draw_arc(at+Vector2(0,20*zoom),24*zoom,0,TAU,32,tint,3.0,true)
	if player.id==snapshot.get("you"):
		draw_arc(at,RANGE*zoom,0,TAU,56,Color(tint,0.22),2.0,true)
	if look.get("aura","")!="":
		Look.draw_aura(self,String(look.aura),at,30*zoom,clock,calm)
	if float(player.get("dash_time",0))>0:
		draw_circle(at,34*zoom,Color(0.8,0.95,1.0,0.35))
	_sprite(_mech(String(look.get("mech",""))),at,74*zoom,facing.get(id,false))
	var wide := 60.0*zoom
	var bar := Rect2(at+Vector2(-wide*0.5,-50*zoom),Vector2(wide,8))
	draw_rect(bar.grow(2),Color("#0b1424"))
	draw_rect(Rect2(bar.position,Vector2(wide*clampf(float(player.hp)/100.0,0,1),8)),tint)
	var font := get_theme_default_font()
	var title := str(player.get("name",""))
	var text_at := bar.position+Vector2(wide*0.5-font.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x*0.5,-6)
	draw_string_outline(font,text_at,title,HORIZONTAL_ALIGNMENT_LEFT,-1,17,5,Color("#0b1424"))
	draw_string(font,text_at,title,HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color.WHITE)

func _draw_effect(effect: Dictionary, zoom: float) -> void:
	var at := _screen(effect.p)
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
		"spark":
			draw_circle(at,(10+16*part)*zoom,Color(1.0,0.85,0.4,0.7*(1.0-part)))
		"boom":
			_sprite(AtlasSkin.art("explosion_large"),at,(70+70*part)*zoom,false,Color(1,1,1,1.0-part*part))
		"number":
			var font := get_theme_default_font()
			var place := at+Vector2(8,-34*zoom-46*part)
			draw_string_outline(font,place,effect.text,HORIZONTAL_ALIGNMENT_LEFT,-1,26,7,Color(0.04,0.08,0.14,1.0-part*part))
			draw_string(font,place,effect.text,HORIZONTAL_ALIGNMENT_LEFT,-1,26,Color(1.0,0.89,0.45,1.0-part*part))

# Arrow at the edge for everybody who can be fought but is outside the picture.
func _draw_pointers(zoom: float) -> void:
	var own := own_player()
	if own.is_empty():
		return
	var inside := Rect2(Vector2.ZERO,size).grow(-22)
	for point in _targets(own,snapshot):
		var at := _screen(point)
		if inside.grow(20).has_point(at):
			continue
		var edge := at.clamp(inside.position,inside.end)
		var way := (at-size*0.5).normalized()
		var side := way.orthogonal()*11.0
		draw_colored_polygon(PackedVector2Array([edge+way*16.0,edge+side,edge-side]),ORANGE)
