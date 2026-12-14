extends Control

signal closed
signal round_ended
const Rules = preload("res://core/world_eater.gd")
const Art = preload("res://ui/arcade_art.gd")
var run := Rules.new()
var props: Array[Texture2D] = []
var enemy_art: Texture2D
var boss_art: Texture2D
var player_art: Texture2D
var impact_art: Texture2D
var ground_art: Texture2D
var reduced := false
var field: Control
var status: Label
var stats: Label
var feedback: Label
var health: ProgressBar
var pulse_button: Button
var start_button: Button
var choice_box: VBoxContainer
var choice_buttons: Array[Button] = []
var pointer := -2
var touch_origin := Vector2.ZERO
var touch_point := Vector2.ZERO
var stick := Vector2.ZERO
var visuals: Array[Dictionary] = []
var best := 0
var wins := 0
var result_sent := false
var zoom := 1.0
var camera := Vector2.ZERO
var german := false

func say(en: String, de: String) -> String:
	return de if german else en

func _ready() -> void:
	var bg := ColorRect.new()
	bg.color = Color("#101d2c")
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var margin := MarginContainer.new()
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for edge in ["left","right","top","bottom"]:
		margin.add_theme_constant_override("margin_" + edge,12)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation",7)
	margin.add_child(col)
	var header := HBoxContainer.new()
	col.add_child(header)
	var title := _label("WORLD EATER",27)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.add_theme_color_override("font_color",Color("#ffe09b"))
	header.add_child(title)
	var back := _button("MENU",Color("#7192b5"))
	header.add_child(back)
	back.pressed.connect(_leave)
	status = _label("",19)
	col.add_child(status)
	stats = _label("",17)
	col.add_child(stats)
	health = ProgressBar.new()
	health.max_value = 100
	health.show_percentage = false
	health.custom_minimum_size.y = 14
	health.add_theme_stylebox_override("background",Art.panel(Color("#542b36"),Color("#7e4c59"),5))
	health.add_theme_stylebox_override("fill",Art.panel(Color("#63d6a0"),Color("#a8f3c1"),5))
	col.add_child(health)
	field = Control.new()
	field.size_flags_vertical = Control.SIZE_EXPAND_FILL
	field.custom_minimum_size = Vector2(280,300)
	field.clip_contents = true
	field.mouse_filter = Control.MOUSE_FILTER_STOP
	col.add_child(field)
	field.draw.connect(_draw_field)
	field.gui_input.connect(_field_input)
	field.resized.connect(field.queue_redraw)
	choice_box = VBoxContainer.new()
	choice_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(choice_box)
	choice_box.add_child(_label("UPGRADE",26))
	for i in range(3):
		var b := _button("",Color("#bf98f0"))
		b.size_flags_vertical = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size.y = 62
		b.pressed.connect(_choose.bind(i))
		choice_box.add_child(b)
		choice_buttons.append(b)
	choice_box.hide()
	feedback = _label("",16)
	col.add_child(feedback)
	pulse_button = _button("PULSE",Color("#6ccce9"))
	pulse_button.custom_minimum_size.y = 60
	pulse_button.pressed.connect(_pulse)
	col.add_child(pulse_button)
	start_button = _button("START",Color("#7ad59f"))
	start_button.custom_minimum_size.y = 58
	start_button.pressed.connect(_start)
	col.add_child(start_button)
	set_process(false)

func _label(value: String, extent: int) -> Label:
	var label := Label.new()
	label.text = value
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",extent)
	return label

func _button(value: String, color: Color) -> Button:
	var button := Button.new()
	button.text = value
	button.custom_minimum_size = Vector2(84,42)
	button.add_theme_font_size_override("font_size",18)
	Art.action(button,color)
	return button

func enter(record: int, victories: int, low_effects: bool, locale: String) -> void:
	best = record
	wins = victories
	reduced = low_effects
	german = locale == "de"
	run.cancel()
	run.start(123)
	run.running = false
	visuals.clear()
	_reset_input()
	show()
	field.show()
	choice_box.hide()
	start_button.show()
	start_button.text = say("START RUN","RUN STARTEN")
	pulse_button.hide()
	status.text = say("90 seconds • defeat the arena boss","90 Sekunden • besiege den Arena-Boss")
	stats.text = say("BEST %d • WINS %d","REKORD %d • SIEGE %d") % [best,wins]
	feedback.text = say("Drag to move / WASD. Eat small objects, auto-fire at larger targets, dodge enemies and use Pulse.","Ziehen / WASD: bewegen. Kleine Objekte verschlingen, größere automatisch beschießen, Gegnern ausweichen und Impuls nutzen.")
	health.value = 100
	field.queue_redraw()
	set_process(false)

func _start() -> void:
	run.start(int(Time.get_ticks_usec()))
	result_sent = false
	visuals.clear()
	_reset_input()
	start_button.hide()
	pulse_button.show()
	feedback.text = say("Move! Grow! Survive!","Bewegen! Wachsen! Überleben!")
	set_process(true)
	_refresh()

func _reset_input() -> void:
	pointer = -2
	stick = Vector2.ZERO

func _field_input(event: InputEvent) -> void:
	if not run.running or run.choosing:
		return
	if event is InputEventScreenTouch:
		if event.pressed and pointer == -2:
			pointer = event.index
			touch_origin = event.position
			touch_point = touch_origin
		elif not event.pressed and pointer == event.index:
			_reset_input()
	elif event is InputEventScreenDrag and pointer == event.index:
		touch_point = event.position
		stick = ((touch_point-touch_origin)/70.0).limit_length(1)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed and pointer == -2:
			pointer = -1
			touch_origin = event.position
			touch_point = touch_origin
		elif not event.pressed and pointer == -1:
			_reset_input()
	elif event is InputEventMouseMotion and pointer == -1:
		touch_point = event.position
		stick = ((touch_point-touch_origin)/70.0).limit_length(1)
	field.accept_event()

func _process(delta: float) -> void:
	var direction := stick
	if pointer == -1 and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_reset_input()
		direction = Vector2.ZERO
	if pointer == -2:
		direction = Vector2(float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)),float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
	run.tick(delta,direction)
	for e in run.events:
		if not reduced or int(e.kind) == 0:
			if visuals.size() >= 40:
				visuals.pop_front()
			var copy: Dictionary = e.duplicate()
			copy.life = 0.32
			visuals.append(copy)
	run.events.clear()
	for i in range(visuals.size()-1,-1,-1):
		visuals[i].life -= delta
		if float(visuals[i].life) <= 0:
			visuals.remove_at(i)
	_refresh()
	field.queue_redraw()
	if run.choosing:
		_show_choices()
	elif not run.running:
		_finish()

func _pulse() -> void:
	run.pulse()
	_refresh()

func _refresh() -> void:
	status.text = say("%ds • MASS %d • SCORE %d","%ds • MASSE %d • PUNKTE %d") % [ceili(Rules.LIMIT-run.elapsed),run.mass,run.score]
	stats.text = say("HP %d • %d destroyed • %s","LP %d • %d zerstört • %s") % [ceili(run.hp),run.destroyed,say("BOSS ACTIVE","BOSS AKTIV") if run.boss_spawned else say("GROW & SURVIVE","WACHSEN & ÜBERLEBEN")]
	health.value = run.hp
	pulse_button.disabled = not run.running or run.choosing or run.pulse_cd > 0
	pulse_button.text = say("PULSE • READY","IMPULS • BEREIT") if run.pulse_cd <= 0 else say("PULSE • %.1fs","IMPULS • %.1fs") % run.pulse_cd

func _show_choices() -> void:
	_reset_input()
	field.hide()
	choice_box.show()
	pulse_button.hide()
	set_process(false)
	var german_names := ["Plasma-Fächer • 3 Ziele","Kettenblitz • 2 Ziele","Schwere Munition • +12 Schaden","Reparatur • +40 LP","Turbo • +Tempo","Impuls sofort laden"]
	var english_names := ["Plasma spread • 3 targets","Chain lightning • 2 targets","Heavy rounds • +12 damage","Repair • +40 HP","Turbo • faster movement","Recharge pulse now"]
	for i in range(3):
		choice_buttons[i].text = german_names[run.offers[i]] if german else english_names[run.offers[i]]
	feedback.text = say("Choose one upgrade. Time paused.","Wähle ein Upgrade. Zeit pausiert.")

func _choose(index: int) -> void:
	if not run.choose(index):
		return
	choice_box.hide()
	field.show()
	pulse_button.show()
	feedback.text = say("Upgrade equipped!","Upgrade aktiv!")
	set_process(true)

func _finish() -> void:
	set_process(false)
	_reset_input()
	pulse_button.hide()
	start_button.show()
	start_button.text = say("PLAY AGAIN","NOCH EINMAL")
	status.text = say("BOSS DEFEATED!","BOSS BESIEGT!") if run.won else say("RUN OVER","RUN BEENDET")
	if not result_sent:
		result_sent = true
		round_ended.emit()

func report(text: String, record: int, victories: int) -> void:
	best = record
	wins = victories
	feedback.text = text
	stats.text = say("BEST %d • WINS %d","REKORD %d • SIEGE %d") % [best,wins]

func _leave() -> void:
	run.cancel()
	set_process(false)
	_reset_input()
	hide()
	closed.emit()

func _sprite(texture: Texture2D, at: Vector2, extent: float, tint: Color = Color.WHITE) -> void:
	if texture != null:
		field.draw_texture_rect(texture,Rect2(at-Vector2.ONE*extent*0.5,Vector2.ONE*extent),false,tint)

func _draw_field() -> void:
	zoom = clampf(minf(field.size.x,field.size.y)/640.0,0.42,1.3)
	camera = field.size*0.5-run.pos*zoom
	field.draw_rect(Rect2(Vector2.ZERO,field.size),Color("#142d36"))
	field.draw_set_transform(camera,0,Vector2.ONE*zoom)
	field.draw_rect(Rect2(Vector2.ZERO,Rules.MAP),Color("#27474b"))
	if ground_art != null:
		field.draw_texture_rect(ground_art,Rect2(Vector2.ZERO,Rules.MAP),false,Color(0.8,0.9,0.9,0.45))
	for x in range(0,int(Rules.MAP.x),120):
		field.draw_line(Vector2(x,0),Vector2(x,Rules.MAP.y),Color(0.7,0.9,0.8,0.10),2)
	for y in range(0,int(Rules.MAP.y),120):
		field.draw_line(Vector2(0,y),Vector2(Rules.MAP.x,y),Color(0.7,0.9,0.8,0.10),2)
	field.draw_rect(Rect2(Vector2.ZERO,Rules.MAP),Color("#e9b86c"),false,5)
	for a in run.actors:
		var at: Vector2 = a.p
		var r: float = a.r
		var kind: int = a.kind
		if not Rect2(-Vector2.ONE*100,field.size+Vector2.ONE*200).has_point(at*zoom+camera):
			continue
		field.draw_circle(at+Vector2(0,r*0.28),r*1.05,Color(0,0,0,0.28))
		var tex: Texture2D = boss_art if kind == 2 else enemy_art if kind == 1 else props[int(a.art)%props.size()] if not props.is_empty() else null
		_sprite(tex,at,r*2.7)
		if kind > 0 or float(a.hp)<float(a.max_hp):
			field.draw_rect(Rect2(at+Vector2(-r,-r-12),Vector2(r*2,5)),Color("#342331"))
			field.draw_rect(Rect2(at+Vector2(-r,-r-12),Vector2(r*2*clampf(float(a.hp)/float(a.max_hp),0,1),5)),Color("#f18b76") if kind>0 else Color("#81dfb4"))
		if kind == 0 and run.radius >= r*1.12:
			field.draw_arc(at,r*1.15,0,TAU,20,Color(0.45,0.95,0.72,0.5),1.5,true)
	field.draw_circle(run.pos,run.radius*1.3,Color(0.12,0.92,0.8,0.13))
	field.draw_arc(run.pos,run.radius*1.12,0,TAU,40,Color("#82e9ca"),2.5,true)
	_sprite(player_art,run.pos,run.radius*2.8)
	for e in visuals:
		var alpha := clampf(float(e.life)/0.32,0,1)
		var at: Vector2 = e.p
		var extent: float = e.r
		if int(e.kind)==0:
			field.draw_line(e.from,at,Color(0.45,0.9,1,alpha),4,true)
		elif int(e.kind)==2:
			field.draw_arc(at,extent*(1.15-alpha*0.7),0,TAU,48,Color(0.5,0.95,1,alpha),5,true)
		else:
			_sprite(impact_art,at,extent*2.0,Color(1,0.8,0.6,alpha))
	field.draw_set_transform(Vector2.ZERO,0,Vector2.ONE)
	if pointer != -2:
		field.draw_circle(touch_origin,56,Color(0.6,0.85,1,0.16))
		field.draw_circle(touch_origin+stick*44,20,Color(0.65,0.9,1,0.65))
