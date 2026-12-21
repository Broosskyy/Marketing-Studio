extends Control

var hud
var hero
var move_id := -1
var look_id := -1
var move_start := Vector2.ZERO
var move_delta := Vector2.ZERO
var held := {}
var buttons := {}

func setup(interface):
	hud = interface
	hero = hud.hero
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func mode_changed():
	for id in held:
		var action: String = held[id]
		Input.action_release(action)
	held.clear()
	move_id = -1
	look_id = -1
	update_movement(Vector2.ZERO)
	visible = hud.mode == "play"

func _input(event):
	if hud.mode != "play":
		return
	if event is InputEventScreenTouch:
		var id: int = event.index
		if event.pressed:
			for action in buttons:
				if event.position.distance_to(buttons[action]) <= 37.0:
					if action in ["pause", "map", "bag"]:
						hud.open(action)
					else:
						held[id] = action
						Input.action_press(action)
					get_viewport().set_input_as_handled()
					return
			if event.position.x < size.x*.4 and move_id < 0:
				move_id = id
				move_start = event.position
			elif look_id < 0:
				look_id = id
		else:
			if id == move_id:
				move_id = -1
				update_movement(Vector2.ZERO)
			elif id == look_id:
				look_id = -1
			elif held.has(id):
				Input.action_release(held[id])
				held.erase(id)
		get_viewport().set_input_as_handled()
	elif event is InputEventScreenDrag:
		if event.index == move_id:
			update_movement((event.position - move_start).limit_length(74.0))
		elif event.index == look_id:
			hero.yaw -= event.relative.x*.006*hero.sensitivity
			hero.pitch = clampf(hero.pitch-event.relative.y*.006*hero.sensitivity,-1.23,.99)
		get_viewport().set_input_as_handled()

func update_movement(value: Vector2):
	move_delta = value
	for action in ["left","right","up","down","sprint"]:
		Input.action_release(action)
	if value.length() > 10:
		var axis = value/74.
		Input.action_press("left" if axis.x < 0 else "right",absf(axis.x))
		Input.action_press("up" if axis.y < 0 else "down",absf(axis.y))
		if value.length() > 69: Input.action_press("sprint")

func _process(_dt):
	if visible:
		queue_redraw()

func _draw():
	if not hud or hud.mode != "play": return
	buttons = {
		"pause":Vector2(size.x-54,160), "map":Vector2(size.x-54,244),
		"bag":Vector2(size.x-140,160), "weapon":Vector2(size.x-140,244),
		"fire":Vector2(size.x-68,size.y-207), "jump":Vector2(size.x-68,size.y-294),
		"use":Vector2(size.x-156,size.y-207), "throw":Vector2(size.x-244,size.y-207),
		"pulse":Vector2(size.x-156,size.y-294), "repair":Vector2(size.x-244,size.y-294),
		"dodge":Vector2(size.x-68,size.y-381), "focus":Vector2(size.x-156,size.y-381)
	}
	var titles = {"pause":"II","map":"Karte","bag":"Beute","weapon":"Waffe","fire":"Angriff",
		"jump":"Sprung","use":"Nutzen","throw":"Ablegen","pulse":"Impuls","repair":"Heilen",
		"dodge":"Rolle","focus":"Ziel"}
	for action in buttons:
		var p: Vector2 = buttons[action]
		draw_circle(p,37,Color("392c41be"))
		draw_arc(p,37,0,TAU,32,Color("f1d2a4c4"),1.5,true)
		draw_string(hud.TEXT,p+Vector2(-37,6),titles[action],HORIZONTAL_ALIGNMENT_CENTER,74,16,Color("fff2db"))
	var base = move_start if move_id >= 0 else Vector2(135,size.y-240)
	draw_circle(base,64,Color("392c416e"))
	draw_arc(base,64,0,TAU,32,Color("f1d2a4a8"),2,true)
	draw_circle(base+move_delta,26,Color("efd4aa94"))
