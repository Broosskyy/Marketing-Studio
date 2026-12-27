extends Control

# Classic path tower defense screen: map choice, the board (road, build spots, towers, enemies,
# effects), a context bar for building/upgrading/selling, and the result card with stars.
signal closed
signal round_ended
signal view_3d_changed(on: bool)
signal view_chase_changed(on: bool)

const SafeArea = preload("res://core/safe_area.gd")
const Rules = preload("res://core/tower_defense.gd")
const Art = preload("res://ui/arcade_art.gd")
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const Sfx = preload("res://core/sfx_player.gd")
const StarRow = preload("res://ui/star_row.gd")
const FLOORS = [preload("res://art/arena_v060/scrapyard_floor.svg"),preload("res://art/arena_v060/reactor_floor.svg"),preload("res://art/arena_v060/harbor_floor.svg"),preload("res://art/arena_v060/frost_floor.svg"),preload("res://art/arena_v062/magma_floor.svg"),preload("res://art/arena_v070/neon_floor.svg")]
const ROAD_COLORS = [Color("#5a5447"),Color("#3b4660"),Color("#4d5a63"),Color("#7d93ad"),Color("#3a2a26"),Color("#2a2347")]
# Road edge glow per world (ice shimmer, lava, neon); transparent = plain road.
const ROAD_GLOW = [Color(0,0,0,0),Color(0,0,0,0),Color(0,0,0,0),Color("#bff6ff"),Color("#ff6a2a"),Color("#2fd8ff")]
const TOWER_COLORS = [Color("#ff9d3c"),Color("#7fb4ff"),Color("#8ff0ff"),Color("#ff4f7a")]
const ENEMY_ART = ["enemy_runner","shooter","shield_guard","enemy_swarm"]
const BOSS_ART = ["colossus","sentinel","leviathan","frost_warden","magma_titan","glitch_tyrant"]
# Neon City shares its boss with the World Eater arena; that one is a bundled vector drawing.
const GLITCH_TYRANT = preload("res://art/arena_v070/glitch_tyrant.svg")
# Tower art: a base plate per type and a head that turns towards the target (tesla and frost spin).
const TOWER_BASES = [preload("res://art/td_v080/base_cannon.svg"),preload("res://art/td_v080/base_tesla.svg"),preload("res://art/td_v080/base_frost.svg"),preload("res://art/td_v080/base_laser.svg")]
const TOWER_HEADS = [preload("res://art/td_v080/head_cannon.svg"),preload("res://art/td_v080/head_tesla.svg"),preload("res://art/td_v080/head_frost.svg"),preload("res://art/td_v080/head_laser.svg")]
const CANNON_MK3 = preload("res://art/td_v080/head_cannon_mk3.svg")
const GATE_FRAME = preload("res://art/td_v080/gate_frame.svg")
const GATE_CORE = preload("res://art/td_v080/gate_core.svg")
const PROPS = [["crate","tire","barrel","dumpster","scrap"],["console","coolant","plasma_battery","hazard_barrel","cables"],["buoy","shipping_crate","bollard","fuel_tank","container_blue"],["coolant","containment","pillar","fuel_tank","container_blue"],["hazard_barrel","crusher","engine","explosive","container_red"],["console","plasma_battery","beam_emitter","container_red","cables"]]
# Floor tint per world (the SVG floors are shared with World Eater).
const FLOOR_TINT = [Color(0.78,0.82,0.88),Color(0.78,0.82,0.88),Color(0.78,0.82,0.88),Color(0.85,0.9,0.98),Color(0.8,0.72,0.7),Color(0.9,0.9,1.0)]
# The same round drawn in 3D (ui/tower_3d.gd). Only the picture changes, never the rules.
const Tower3D = preload("res://ui/tower_3d.gd")
const FX_LITE := 0.030
const STEP := 1.0/60.0
const PREVIEW_MAX := 420.0
const LOW_LIVES := 5

var run := Rules.new()
var german := false
var reduced := false
var sound_on := true:
	set(on):
		sound_on = on
		if sfx!=null:
			sfx.enabled = on
var haptics := true
var state: Dictionary = Rules.defaults()
var map_pick := 0
var selected := -1
var speed := 1
var pause_layer: Control
var pause_title: Label
var pause_note: Label
var resume_button: Button
var quit_button: Button
var acc := 0.0
var fx: Array[Dictionary] = []
var shake := 0.0
var flash := 0.0
var banner := ""
var banner_time := 0.0
var banner_color := Color.WHITE
var announced := false
var sfx: Node
var props: Array[Dictionary] = []
var view_scale := 1.0
var view_origin := Vector2.ZERO
var clock := 0.0
var place_retries := 0
var view_3d := false
var tower_3d: Tower3D
var tower_3d_delta := 0.0
var view_3d_button: Button
var chase_view := false
var wide_picture: TextureRect
var shade: GradientTexture2D
var press_at := Vector2.INF
var dragged := false
var round_new := false
var fx_lite := false
var frame_average := 0.016
var low_warned := false
var hud_danger := false
var coin_tween: Tween
var board_xform := Transform2D.IDENTITY

var title_label: Label
var hud_label: Label
var field: Control
var info_label: Label
var build_grid: GridContainer
var build_buttons: Array[Button] = []
var tower_row: HBoxContainer
var upgrade_button: Button
var sell_button: Button
var wave_button: Button
var strike_button: Button
var strike_armed := false
var strike_look := ""
var speed_button: Button
var start_panel: PanelContainer
# The menu's burning city, dimmed, behind the start panel (hidden while a round runs).
var start_art: TextureRect
var map_buttons: Array[Button] = []
var map_stars: Array = []
var map_preview: Control
var map_trait: Label
var endless_toggle: CheckButton
var start_button: Button
var start_hint: Label
var result_panel: PanelContainer
var result_title: Label
var result_stars
var result_text: Label
var next_button: Button
var retry_button: Button
var endless_button: Button
var menu_button: Button
var play_column: VBoxContainer

func say(en: String, de: String) -> String:
	return de if german else en

func _ready() -> void:
	sfx = Sfx.new()
	sfx.enabled = sound_on
	add_child(sfx)
	var bg := ColorRect.new()
	bg.color = Color("#0d1826")
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.add_to_group(SafeArea.BEHIND)
	start_art = TextureRect.new()
	start_art.texture = load("res://art/menu_background.webp")
	start_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	start_art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	start_art.modulate = Color(0.6,0.62,0.72)
	start_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(start_art)
	start_art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	start_art.add_to_group(SafeArea.BEHIND)
	# Low camera: the board fills the whole screen, the displays lie on top of it.
	wide_picture = TextureRect.new()
	wide_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wide_picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wide_picture.draw.connect(_draw_wide)
	wide_picture.hide()
	add_child(wide_picture)
	wide_picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	wide_picture.add_to_group(SafeArea.BEHIND)
	var margin := MarginContainer.new()
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left","right","top","bottom"]:
		margin.add_theme_constant_override("margin_"+side,8)
	play_column = VBoxContainer.new()
	play_column.add_theme_constant_override("separation",6)
	margin.add_child(play_column)
	var header := HBoxContainer.new()
	play_column.add_child(header)
	title_label = _label("TOWER DEFENSE",22)
	title_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	title_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_label.add_theme_color_override("font_color",Color("#ffe39a"))
	header.add_child(title_label)
	speed_button = _button("1x",Color("#34506e"))
	speed_button.custom_minimum_size = Vector2(64,44)
	speed_button.pressed.connect(_toggle_speed)
	header.add_child(speed_button)
	var back := _button("BACK",Color("#34506e"))
	back.name = "Back"
	back.autowrap_mode = TextServer.AUTOWRAP_OFF
	back.custom_minimum_size = Vector2(104,44)
	back.pressed.connect(back_step)
	header.add_child(back)
	hud_label = _label("",17)
	hud_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	play_column.add_child(hud_label)
	field = Control.new()
	field.size_flags_vertical = Control.SIZE_EXPAND_FILL
	field.custom_minimum_size = Vector2(0,200)
	field.clip_contents = true
	field.mouse_filter = Control.MOUSE_FILTER_STOP
	field.draw.connect(_draw_field)
	field.gui_input.connect(_field_input)
	play_column.add_child(field)
	info_label = _label("",15)
	info_label.custom_minimum_size.y = 22
	play_column.add_child(info_label)
	build_grid = GridContainer.new()
	build_grid.columns = 4
	build_grid.add_theme_constant_override("h_separation",6)
	play_column.add_child(build_grid)
	for type in range(Rules.TOWERS.size()):
		var tower_button := _button("",TOWER_COLORS[type].darkened(0.35))
		tower_button.custom_minimum_size = Vector2(0,58)
		tower_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tower_button.add_theme_font_size_override("font_size",17)
		tower_button.clip_text = true
		tower_button.icon = tower_icon(type,30)
		tower_button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		tower_button.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		tower_button.custom_minimum_size.y = 84
		tower_button.pressed.connect(_build.bind(type))
		build_grid.add_child(tower_button)
		build_buttons.append(tower_button)
	tower_row = HBoxContainer.new()
	tower_row.add_theme_constant_override("separation",6)
	play_column.add_child(tower_row)
	upgrade_button = _button("",Color("#3fd174"))
	upgrade_button.custom_minimum_size.y = 58
	upgrade_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	upgrade_button.pressed.connect(_upgrade)
	tower_row.add_child(upgrade_button)
	sell_button = _button("",Color("#34506e"))
	sell_button.custom_minimum_size = Vector2(120,58)
	sell_button.pressed.connect(_sell)
	tower_row.add_child(sell_button)
	var bottom_row := HBoxContainer.new()
	bottom_row.add_theme_constant_override("separation",6)
	play_column.add_child(bottom_row)
	strike_button = _button("",Color("#34506e"))
	strike_button.custom_minimum_size = Vector2(132,58)
	strike_button.add_theme_font_size_override("font_size",17)
	strike_button.pressed.connect(_toggle_strike)
	bottom_row.add_child(strike_button)
	wave_button = _button("",Color("#3fd174"))
	wave_button.custom_minimum_size.y = 58
	wave_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	wave_button.add_theme_font_size_override("font_size",18)
	wave_button.pressed.connect(_call_wave)
	bottom_row.add_child(wave_button)
	_build_start_panel()
	_build_result_panel()
	_build_pause_layer()
	set_process(false)

func _build_start_panel() -> void:
	start_panel = PanelContainer.new()
	start_panel.add_theme_stylebox_override("panel",Art.panel(Color("#13243a"),Color("#3a5578"),20,2))
	add_child(start_panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",10)
	start_panel.add_child(column)
	var heading := _label("TOWER DEFENSE",28)
	heading.add_theme_color_override("font_color",Color("#ffe39a"))
	column.add_child(heading)
	start_hint = _label("",15)
	start_hint.add_theme_color_override("font_color",Color("#b9cbe0"))
	column.add_child(start_hint)
	map_preview = Control.new()
	map_preview.custom_minimum_size = Vector2(0,150)
	map_preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	map_preview.draw.connect(_draw_preview)
	column.add_child(map_preview)
	map_trait = _label("",15)
	map_trait.add_theme_color_override("font_color",Color("#ffd98a"))
	column.add_child(map_trait)
	# Two columns of map cards: name button on top, stars below.
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation",8)
	grid.add_theme_constant_override("v_separation",6)
	column.add_child(grid)
	for i in range(Rules.MAPS.size()):
		var cell := VBoxContainer.new()
		cell.add_theme_constant_override("separation",2)
		cell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		grid.add_child(cell)
		var map_button := _button("",Color("#34506e"))
		map_button.custom_minimum_size = Vector2(0,48)
		map_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		map_button.add_theme_font_size_override("font_size",17)
		map_button.toggle_mode = true
		map_button.pressed.connect(_pick_map.bind(i))
		cell.add_child(map_button)
		map_buttons.append(map_button)
		var stars = StarRow.new(16)
		stars.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		cell.add_child(stars)
		map_stars.append(stars)
	endless_toggle = CheckButton.new()
	endless_toggle.add_theme_font_size_override("font_size",17)
	endless_toggle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var switches := HBoxContainer.new()
	column.add_child(switches)
	switches.add_child(endless_toggle)
	view_3d_button = _button("3D",Color("#34506e"))
	view_3d_button.custom_minimum_size = Vector2(76,48)
	view_3d_button.pressed.connect(_next_view)
	switches.add_child(view_3d_button)
	start_button = _button("START",Color("#3fd174"))
	start_button.custom_minimum_size.y = 64
	start_button.add_theme_font_size_override("font_size",22)
	start_button.pressed.connect(_start)
	column.add_child(start_button)
	var leave := _button("BACK",Color("#34506e"))
	leave.name = "Leave"
	leave.pressed.connect(_leave)
	column.add_child(leave)

# A stray back swipe or tap never throws a round away: it pauses first, leaving is a second step.
func _build_pause_layer() -> void:
	pause_layer = Control.new()
	add_child(pause_layer)
	pause_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var scrim := ColorRect.new()
	scrim.color = Color(0.02,0.04,0.08,0.62)
	pause_layer.add_child(scrim)
	scrim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scrim.add_to_group(SafeArea.BEHIND)
	var center := CenterContainer.new()
	pause_layer.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel := PanelContainer.new()
	panel.custom_minimum_size.x = 380
	panel.add_theme_stylebox_override("panel",Art.panel(Color("#13243a"),Color("#4f9be0"),20,2))
	center.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",12)
	panel.add_child(column)
	pause_title = _label("",30)
	column.add_child(pause_title)
	resume_button = _button("",Color("#3fd174"))
	resume_button.custom_minimum_size.y = 64
	resume_button.pressed.connect(resume)
	column.add_child(resume_button)
	quit_button = _button("",Color("#e3604f"))
	quit_button.custom_minimum_size.y = 56
	quit_button.pressed.connect(_leave)
	column.add_child(quit_button)
	pause_note = _label("",17)
	column.add_child(pause_note)
	pause_layer.hide()

func pause() -> void:
	if not run.running or pause_layer.visible:
		return
	set_process(false)
	pause_title.text = say("PAUSED","PAUSE")
	resume_button.text = say("RESUME","WEITER")
	quit_button.text = say("LEAVE ROUND","RUNDE VERLASSEN")
	pause_note.text = say("Cleared waves are still paid.","Geschaffte Wellen werden trotzdem belohnt.")
	pause_layer.show()

func resume() -> void:
	pause_layer.hide()
	set_process(true)

# Back button on screen and back key of the phone.
func back_step() -> void:
	if run.running:
		pause()
	else:
		_leave()

func _build_result_panel() -> void:
	result_panel = PanelContainer.new()
	result_panel.add_theme_stylebox_override("panel",Art.panel(Color("#13243a"),Color("#e6bc69"),20,2))
	add_child(result_panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",10)
	result_panel.add_child(column)
	result_title = _label("",28)
	column.add_child(result_title)
	result_stars = StarRow.new(44)
	result_stars.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	column.add_child(result_stars)
	result_text = _label("",16)
	column.add_child(result_text)
	next_button = _button("",Color("#3fd174"))
	next_button.custom_minimum_size.y = 60
	next_button.pressed.connect(_next_map)
	column.add_child(next_button)
	retry_button = _button("",Color("#34506e"))
	retry_button.pressed.connect(_start)
	column.add_child(retry_button)
	endless_button = _button("",Color("#34506e"))
	endless_button.pressed.connect(_start_endless)
	column.add_child(endless_button)
	menu_button = _button("",Color("#34506e"))
	menu_button.pressed.connect(_show_start)
	column.add_child(menu_button)

func _label(value: String, extent: int) -> Label:
	extent = maxi(extent,17) # about 12 dp on a phone, see game_base.gd
	var label := Label.new()
	label.text = value
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",extent)
	return label

func _button(value: String, accent: Color) -> Button:
	var button := Button.new()
	button.text = value
	button.custom_minimum_size = Vector2(88,48)
	button.add_theme_font_size_override("font_size",17)
	button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	button.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	Art.action(button,accent)
	button.pressed.connect(func() -> void: sfx.play("click"))
	return button

# Opened by the game with the saved progress (stars per map, open maps, endless records).
func enter(progress: Dictionary, low_effects: bool, is_german: bool) -> void:
	state = Rules.clean(progress)
	reduced = low_effects
	german = is_german
	set_view_3d(view_3d)
	map_pick = clampi(int(state.open)-1,0,Rules.MAPS.size()-1)
	show()
	_show_start()

func set_progress(progress: Dictionary) -> void:
	state = Rules.clean(progress)

func map_name(index: int) -> String:
	return [say("SCRAPYARD","SCHROTTPLATZ"),say("REACTOR","REAKTOR"),say("HARBOR","HAFEN"),say("FROST FOUNDRY","FROSTWERK"),say("MAGMA FORGE","MAGMASCHMIEDE"),say("NEON CITY","NEON-STADT")][clampi(index,0,5)]

# One line about what makes the world different.
func map_twist(index: int) -> String:
	return [say("Classic road, good for learning.","Klassische Straße, gut zum Lernen."),
		say("Long zigzag, enemies are tougher.","Lange Zickzack-Straße, zähere Gegner."),
		say("Wide loop, strong waves.","Weite Schleife, starke Wellen."),
		say("Ice: enemies slide 15% faster.","Eis: Gegner rutschen 15 % schneller."),
		say("Magma: enemies wear armor (+3). Cannons and lasers help.","Magma: Gegner gepanzert (+3). Kanonen und Laser helfen."),
		say("Two entrances that merge. Guard both sides.","Zwei Eingänge, die sich treffen. Beide Seiten sichern.")][clampi(index,0,5)]

func tower_name(type: int) -> String:
	return [say("CANNON","KANONE"),"TESLA",say("FROST","FROST"),"LASER"][clampi(type,0,3)]

func tower_help(type: int) -> String:
	return [say("Cannon: heavy shells, area damage.","Kanone: schwere Granaten, Flächenschaden."),
		say("Tesla: lightning jumps to 3 enemies.","Tesla: Blitz springt auf 3 Gegner."),
		say("Frost: slows everything in range.","Frost: verlangsamt alles in Reichweite."),
		say("Laser: long beam, heats up on one target.","Laser: lange Reichweite, heizt sich am Ziel auf.")][clampi(type,0,3)]

func _show_start() -> void:
	set_process(false)
	result_panel.hide()
	play_column.hide()
	_set_wide(false)
	start_art.show()
	start_panel.show()
	start_hint.text = say("Enemies walk the road to your core. Tap a build spot to place towers. Kills pay money. 15 waves, up to 3 stars.","Gegner laufen die Straße entlang zu deinem Kern. Tippe auf einen Bauplatz für Türme. Besiegte Gegner bringen Geld. 15 Wellen, bis zu 3 Sterne.")
	_pick_map(map_pick)
	for node in find_children("*","Button",true,false):
		if node.name in ["Back","Leave"]:
			node.text = say("BACK","ZURÜCK")
	_place_panels()
	call_deferred("_place_panels")

func _pick_map(index: int) -> void:
	map_pick = clampi(index,0,Rules.MAPS.size()-1)
	if map_pick>=int(state.open):
		map_pick = int(state.open)-1
	for i in range(map_buttons.size()):
		var open := i<int(state.open)
		map_buttons[i].disabled = not open
		map_buttons[i].button_pressed = i==map_pick
		var record := int(state.endless[i])
		map_buttons[i].text = "%d  %s" % [i+1,map_name(i)] if open else "%d  %s\n%s" % [i+1,map_name(i),say("WIN MAP %d","KARTE %d GEWINNEN") % i]
		Art.action(map_buttons[i],Color("#3d7fc4") if i==map_pick else Color("#34506e"))
		map_stars[i].set_stars(int(state.stars[i]))
	var endless_open := int(state.stars[map_pick])>0
	endless_toggle.disabled = not endless_open
	if not endless_open:
		endless_toggle.button_pressed = false
	endless_toggle.text = say("ENDLESS (no wave limit)","ENDLOS (ohne Wellenlimit)") if endless_open else say("ENDLESS • win this map first","ENDLOS • erst diese Karte gewinnen")
	start_button.text = say("START","STARTEN")+" • "+map_name(map_pick)
	var best := int(state.endless[map_pick])
	map_trait.text = map_twist(map_pick)+((" "+say("Endless record: wave %d.","Endlos-Rekord: Welle %d.") % best) if best>0 else "")
	map_preview.queue_redraw()
	if is_inside_tree():
		call_deferred("_place_panels")

func _start() -> void:
	_begin(endless_toggle.button_pressed and int(state.stars[map_pick])>0)

func _start_endless() -> void:
	endless_toggle.button_pressed = true
	_begin(true)

func _begin(endless_mode: bool) -> void:
	run.start(map_pick,endless_mode)
	selected = -1
	strike_armed = false
	fx.clear()
	shake = 0.0
	flash = 0.0
	acc = 0.0
	speed = 1
	announced = false
	low_warned = false
	_make_props()
	round_new = true
	start_panel.hide()
	result_panel.hide()
	start_art.hide()
	play_column.show()
	_show_banner(map_name(map_pick)+(" • "+say("ENDLESS","ENDLOS") if endless_mode else ""),Color("#ffe39a"))
	_refresh_bar()
	set_process(true)

func _make_props() -> void:
	props.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = 4242+map_pick
	var names: Array = PROPS[map_pick]
	var tries := 0
	while props.size()<14 and tries<400:
		tries += 1
		var at := Vector2(rng.randf_range(30,Rules.FIELD.x-30),rng.randf_range(40,Rules.FIELD.y-40))
		var near_road := false
		for route_points in Rules.map_routes(map_pick):
			if Rules.distance_to_path(at,route_points)<80.0:
				near_road = true
		if near_road or at.distance_to(run.core_position())<110.0:
			continue
		var clear := true
		for spot in Rules.MAPS[map_pick].spots:
			if at.distance_to(spot)<70.0:
				clear = false
		for other in props:
			if at.distance_to(other.p)<70.0:
				clear = false
		if clear:
			props.append({"p":at,"name":names[rng.randi()%names.size()],"s":rng.randf_range(44,64)})

func _process(delta: float) -> void:
	clock += delta
	tower_3d_delta += delta
	frame_average = lerpf(frame_average,clampf(delta,0.0,0.1),0.03)
	fx_lite = frame_average>FX_LITE
	if run.running:
		acc += minf(delta,0.1)*float(speed)
		var steps := 0
		while acc>=STEP and steps<12:
			run.step(STEP)
			acc -= STEP
			steps += 1
	_consume_events()
	for i in range(fx.size()-1,-1,-1):
		fx[i].t = float(fx[i].t)+delta
		if float(fx[i].t)>=float(fx[i].life):
			fx.remove_at(i)
	shake = maxf(0.0,shake-delta*30.0)
	flash = maxf(0.0,flash-delta*2.5)
	if run.running and run.lives<=LOW_LIVES:
		# Critical core: a heartbeat, faster with fewer lives.
		sfx.play("heartbeat")
	banner_time = maxf(0.0,banner_time-delta)
	_refresh_bar()
	field.queue_redraw()
	if not run.running and not announced and (run.won or run.lost):
		announced = true
		selected = -1
		round_ended.emit()

func _consume_events() -> void:
	for event in run.take_events():
		var at: Vector2 = event.p
		match str(event.kind):
			"cannon":
				sfx.play("turret")
				for tower in run.towers:
					if Vector2(tower.p)==at:
						var level_size := 66.0*(1.0+0.12*float(int(tower.level)-1))
						fx.append({"kind":"muzzle","p":at+Vector2.from_angle(float(tower.aim))*level_size*0.5,"a":float(tower.aim),"t":0.0,"life":0.12})
						break
			"boom":
				fx.append({"kind":"boom","p":at,"r":float(event.v),"t":0.0,"life":0.42})
				sfx.play("explosive")
				shake = maxf(shake,3.0)
			"tesla":
				fx.append({"kind":"tesla","links":event.links,"t":0.0,"life":0.18,"seed":randi()})
				sfx.play("zap")
			"frost":
				fx.append({"kind":"frost","p":at,"r":float(event.v),"t":0.0,"life":0.45})
				sfx.play("frost")
			"kill":
				fx.append({"kind":"kill","p":at,"v":int(Rules.ENEMIES[int(event.v)].bounty),"big":int(event.v)==Rules.BOSS,"t":0.0,"life":0.8})
				sfx.play("kill")
				if int(event.v)==Rules.BOSS:
					shake = 16.0
					flash = 0.6
					sfx.play("boss_down")
					_buzz(90)
			"leak":
				if run.lives>0 and run.lives<=LOW_LIVES and not low_warned:
					low_warned = true
					_show_banner(say("CORE CRITICAL","KERN KRITISCH"),Color("#ff6a5a"))
				flash = 0.9
				shake = maxf(shake,8.0+2.0*float(event.v))
				sfx.play("hurt")
				_buzz(40)
			"build":
				fx.append({"kind":"build","p":at,"t":0.0,"life":0.5})
				sfx.play("build")
			"upgrade":
				fx.append({"kind":"upgrade","p":at,"v":int(event.v),"t":0.0,"life":0.75})
				sfx.play("levelup")
				_buzz(25)
			"sell":
				fx.append({"kind":"build","p":at,"t":0.0,"life":0.35})
				sfx.play("sell")
			"wave":
				var bonus := int(event.v)
				var record := int(state.endless[run.map_index]) if run.map_index<state.endless.size() else 0
				if run.endless and record>0 and run.wave==record+1:
					_show_banner(say("NEW RECORD • WAVE %d","NEUER REKORD • WELLE %d") % run.wave,Color("#e6bc69"))
					sfx.play("unlock")
				else:
					_show_banner(say("WAVE %d","WELLE %d") % run.wave+(" +%d" % bonus if bonus>0 else ""),Color("#ffe39a"))
				sfx.play("wave")
			"boss":
				_show_banner(say("BOSS INCOMING","BOSS KOMMT"),Color("#ff6a5a"))
				sfx.play("boss_alarm")
				shake = maxf(shake,10.0)
			"cleared":
				sfx.play("wave_clear")
				_show_banner(say("WAVE CLEAR +%d","WELLE GESCHAFFT +%d") % int(event.v),Color("#8ff0a8"))
			"strike":
				fx.append({"kind":"strike","p":at,"r":float(event.v),"t":0.0,"life":1.1})
				fx.append({"kind":"scorch","p":at,"r":float(event.v),"t":0.0,"life":5.0})
				# Whistle while the shell falls, then the blast as it lands.
				sfx.play("whistle")
				if is_inside_tree():
					get_tree().create_timer(0.2).timeout.connect(func() -> void:
						sfx.play("impact_big"))
				shake = 18.0
				flash = 0.25
				_buzz(70)
			"won":
				sfx.play("victory")
			"lost":
				sfx.play("defeat")

func _show_banner(text: String, color: Color) -> void:
	banner = text
	banner_color = color
	banner_time = 1.6

func _buzz(ms: int) -> void:
	if haptics and not reduced and OS.has_feature("mobile"):
		Input.vibrate_handheld(ms)

func _toggle_speed() -> void:
	speed = 2 if speed==1 else 3 if speed==2 else 1
	speed_button.text = "%dx" % speed

func _call_wave() -> void:
	if run.call_wave():
		selected = selected

func _build(type: int) -> void:
	if run.build(selected,type):
		_refresh_bar()

func _upgrade() -> void:
	run.upgrade(selected)

func _sell() -> void:
	if run.sell(selected):
		selected = -1

func _field_input(event: InputEvent) -> void:
	# A finger arrives twice: as a touch and as an imitated mouse. Counting both would select a spot and
	# let go of it at once.
	if event is InputEventMouse and event.device==InputEvent.DEVICE_ID_EMULATION:
		return
	var pressed := false
	var at := Vector2.ZERO
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		pressed = true
		at = event.position
	elif event is InputEventScreenTouch and event.pressed:
		pressed = true
		at = event.position
	if chase_view and tower_3d!=null:
		# Low camera: a drag moves over the board, a short tap still means the place under the finger.
		if pressed:
			press_at = at
			dragged = false
			return
		if (event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_LEFT) or event is InputEventScreenDrag:
			if press_at!=Vector2.INF and event.position.distance_to(press_at)>16.0:
				dragged = true
			if dragged:
				var fine: Vector2 = tower_3d.ground(event.position-event.relative,field.size)-tower_3d.ground(event.position,field.size)
				tower_3d.push(fine.limit_length(160.0))
			return
		var let_go: bool = (event is InputEventMouseButton and not event.pressed and event.button_index==MOUSE_BUTTON_LEFT) or (event is InputEventScreenTouch and not event.pressed)
		if not let_go or press_at==Vector2.INF:
			return
		press_at = Vector2.INF
		if dragged:
			return
		pressed = true
		at = event.position
	if not pressed or not run.running:
		return
	# Towers stand up: a finger on the head means the tower, not the ground behind it.
	var world := tower_3d.ground(at,field.size,0.0 if strike_armed else 22.0) if tower_3d!=null else (at-view_origin)/maxf(view_scale,0.001)
	if strike_armed:
		drop_strike(world)
		return
	tap_world(world)

func _toggle_strike() -> void:
	if not run.strike_ready():
		strike_armed = false
		return
	strike_armed = not strike_armed
	if strike_armed:
		selected = -1
		_show_banner(say("TAP THE ROAD","TIPPE AUF DIE STRASSE"),Color("#ffb15a"))
	_refresh_bar()

func drop_strike(world: Vector2) -> void:
	strike_armed = false
	run.strike(world)
	_refresh_bar()

# Tap in board coordinates: pick the nearest build spot, or clear the selection.
func tap_world(world: Vector2) -> void:
	var best := -1
	var best_distance := Rules.SPOT_RADIUS*1.5
	for i in range(run.towers.size()):
		var distance := world.distance_to(run.towers[i].p)
		if distance<best_distance:
			best = i
			best_distance = distance
	selected = -1 if best==selected else best
	if best>=0:
		sfx.play("click")
	_refresh_bar()

# What a tap on the board can do right now: build while a spot is free, afterwards improve.
func _idle_hint() -> String:
	if chase_view and tower_3d!=null and run.wave==0:
		return say("Drag to move over the board. Tap (+) to build.","Ziehen: Sicht verschieben. Tippen auf (+): bauen.")
	for tower in run.towers:
		if int(tower.type)<0:
			return say("Tap a build spot (+) to place a tower.","Tippe auf einen Bauplatz (+), um einen Turm zu bauen.")
	return say("Tap a tower to upgrade or sell it.","Tippe auf einen Turm, um ihn zu verbessern oder zu verkaufen.")

func _refresh_bar() -> void:
	if not is_instance_valid(hud_label):
		return
	var wave_text := ("%d" % run.wave) if run.endless else ("%d/%d" % [run.wave,Rules.WAVES])
	hud_label.text = "%s %d   •   %s %d   •   %s %s" % [say("LIVES","LEBEN"),run.lives,say("MONEY","GELD"),run.money,say("WAVE","WELLE"),wave_text]
	var danger := run.running and run.lives<=LOW_LIVES
	if danger!=hud_danger:
		# Only on change: a theme override every frame would re-layout the bar each frame.
		hud_danger = danger
		if danger:
			hud_label.add_theme_color_override("font_color",Color("#ff7a6a"))
		else:
			hud_label.remove_theme_color_override("font_color")
	var tower: Dictionary = run.towers[selected] if selected>=0 and selected<run.towers.size() else {}
	var empty_spot := not tower.is_empty() and int(tower.type)<0
	build_grid.visible = empty_spot
	tower_row.visible = not tower.is_empty() and int(tower.type)>=0
	if empty_spot:
		info_label.text = say("Choose a tower:","Turm wählen:")
		for type in range(build_buttons.size()):
			var cost := Rules.build_cost(type)
			build_buttons[type].text = "%s\n%d" % [tower_name(type),cost]
			build_buttons[type].disabled = run.money<cost
	elif tower_row.visible:
		var type := int(tower.type)
		info_label.text = tower_help(type)+"  Lv%d" % int(tower.level)
		var cost := run.tower_cost(selected)
		upgrade_button.text = say("MAX LEVEL","MAX. STUFE") if cost<0 else "%s Lv%d • %d" % [say("UPGRADE","VERBESSERN"),int(tower.level)+1,cost]
		upgrade_button.disabled = cost<0 or run.money<cost
		sell_button.text = "%s +%d" % [say("SELL","VERKAUFEN"),run.sell_value(selected)]
	else:
		info_label.text = _idle_hint() if run.running else ""
	var strike_label := say("AIRSTRIKE","LUFTSCHLAG")
	var look := "armed" if strike_armed else "ready" if run.strike_ready() else "wait"
	if strike_armed:
		strike_button.text = say("PICK TARGET","ZIEL WÄHLEN")
	elif run.strike_ready():
		strike_button.text = strike_label
	else:
		strike_button.text = strike_label+("\n%ds" % int(ceil(run.strike_cd)) if run.wave>0 and run.running else "")
	if look!=strike_look:
		strike_look = look
		Art.action(strike_button,Color("#d9573f") if look=="armed" else Color("#e6bc69") if look=="ready" else Color("#34506e"))
	strike_button.disabled = not run.strike_ready() and not strike_armed
	if run.can_call_wave():
		var bonus := int(ceil(run.break_left*2.0)) if run.break_left>0.0 else (10+run.wave if not run.enemies.is_empty() else 0)
		wave_button.text = say("START WAVE 1","WELLE 1 STARTEN") if run.wave==0 else "%s %d »%s" % [say("WAVE","WELLE"),run.wave+1,(" +%d" % bonus) if bonus>0 and run.wave>0 else ""]
		if run.break_left>0.0:
			wave_button.text += "  (%ds)" % int(ceil(run.break_left))
		wave_button.disabled = false
	else:
		wave_button.text = say("WAVE %s RUNNING","WELLE %s LÄUFT") % wave_text if run.running else say("ROUND OVER","RUNDE VORBEI")
		wave_button.disabled = true

func _notification(what: int) -> void:
	if what==NOTIFICATION_RESIZED:
		_place_panels()
	elif what in [NOTIFICATION_APPLICATION_PAUSED,NOTIFICATION_APPLICATION_FOCUS_OUT] and visible:
		pause()

func _place_panels() -> void:
	var width := minf(size.x-32.0,560.0)
	for panel in [start_panel,result_panel]:
		if is_instance_valid(panel):
			panel.custom_minimum_size = Vector2(width,0)
			panel.size = Vector2(width,0)
	# The map preview takes what is left (big on phones, small on landscape tablets or large text).
	if is_instance_valid(map_preview) and is_instance_valid(start_panel) and size.y>0.0:
		var shown := map_preview.custom_minimum_size.y if map_preview.visible else 0.0
		var others := start_panel.get_combined_minimum_size().y-shown
		var room := size.y-24.0-others-40.0
		if others>=size.y and place_retries<4:
			# Wrapped labels are measured at a stale width right after a resize: measure again next frame.
			place_retries += 1
			call_deferred("_place_panels")
		else:
			place_retries = 0
			map_preview.custom_minimum_size.y = clampf(room,0.0,PREVIEW_MAX)
			map_preview.visible = room>=60.0
	for panel in [start_panel,result_panel]:
		if not is_instance_valid(panel):
			continue
		panel.reset_size()
		panel.position = Vector2((size.x-panel.size.x)*0.5,maxf(12.0,(size.y-panel.size.y)*0.5))

# Shown by the game after settle() and saving. reward holds coins, stars, opened map, records.
func report(reward: Dictionary, progress: Dictionary, message: String = "") -> void:
	state = Rules.clean(progress)
	set_process(true)
	result_panel.show()
	var won := run.won
	result_title.text = (say("VICTORY","SIEG") if won else say("CORE DESTROYED","KERN ZERSTÖRT")) if not run.endless else say("ENDLESS OVER","ENDLOS VORBEI")
	result_title.add_theme_color_override("font_color",Color("#8ff0a8") if won else Color("#ffb08a"))
	result_stars.visible = won
	result_stars.pop(int(reward.get("stars",0)),not reduced)
	var lines: Array[String] = []
	if run.endless:
		lines.append(say("Reached wave %d","Welle %d erreicht") % run.wave+(say(" • NEW RECORD"," • NEUER REKORD") if bool(reward.get("endless_record",false)) else ""))
	else:
		lines.append(say("Waves %d/%d • Lives %d","Wellen %d/%d • Leben %d") % [run.waves_cleared(),Rules.WAVES,run.lives])
	var coin_index := lines.size()
	var coins := int(reward.get("coins",0))
	var xp_text := ("  +%d XP" % int(reward.get("xp",0))) if int(reward.get("xp",0))>0 else ""
	lines.append("+%d %s%s" % [coins,say("coins","Münzen"),xp_text])
	if int(reward.get("opened",-1))>=0:
		lines.append(say("New map: %s","Neue Karte: %s") % map_name(int(reward.opened)))
	if won and int(reward.get("stars",0))<3:
		lines.append(say("3 stars: lose at most 2 lives.","3 Sterne: höchstens 2 Leben verlieren."))
	if message!="":
		lines.append(message)
	if coin_tween!=null and coin_tween.is_valid():
		coin_tween.kill()
	result_text.text = "\n".join(lines)
	if not reduced and coins>0:
		# Coins count up while the stars land; the final text is the same as without the animation.
		coin_tween = create_tween()
		coin_tween.tween_method(func(v: float) -> void:
			lines[coin_index] = "+%d %s%s" % [int(round(v)),say("coins","Münzen"),xp_text]
			result_text.text = "\n".join(lines), 0.0, float(coins), 0.9).set_delay(0.2)
	if won and not reduced:
		for k in range(int(reward.get("stars",0))):
			get_tree().create_timer(0.38+0.22*float(k)).timeout.connect(sfx.play.bind("pickup",k))
	var next_map := map_pick+1
	next_button.visible = won and not run.endless and next_map<Rules.MAPS.size() and next_map<int(state.open)
	next_button.text = say("NEXT MAP: %s »","NÄCHSTE KARTE: %s »") % map_name(next_map) if next_map<Rules.MAPS.size() else ""
	retry_button.text = say("PLAY %s AGAIN","%s NOCHMAL") % map_name(map_pick) if run.endless or won else say("TRY AGAIN","NOCHMAL VERSUCHEN")
	Art.action(retry_button,Color("#34506e") if next_button.visible else Color("#3fd174"))
	endless_toggle.button_pressed = run.endless
	endless_button.visible = int(state.stars[map_pick])>0 and not run.endless
	endless_button.text = say("ENDLESS ON %s","ENDLOS AUF %s") % map_name(map_pick)
	menu_button.text = say("MAP CHOICE","KARTENWAHL")
	_place_panels()
	call_deferred("_place_panels")

func _next_map() -> void:
	map_pick = mini(map_pick+1,int(state.open)-1)
	endless_toggle.button_pressed = false
	_begin(false)

func _leave() -> void:
	if run.running:
		# Leaving mid-round ends it like a loss: waves already cleared still pay their small reward.
		run.running = false
		run.lost = true
		announced = true
		round_ended.emit()
	pause_layer.hide()
	set_process(false)
	hide()
	closed.emit()

# ---------------------------------------------------------------- drawing

# Small picture of the chosen map: floor, road, build spots and the core, plus its boss.
func _draw_preview() -> void:
	var area := map_preview.size
	var map: Dictionary = Rules.MAPS[map_pick]
	var fit := minf(area.x/Rules.FIELD.x,area.y/Rules.FIELD.y)
	var board := Rules.FIELD*fit
	var at := Vector2((area.x-board.x)*0.5,0)
	map_preview.draw_set_transform(at,0.0,Vector2.ONE*fit)
	map_preview.draw_texture_rect(FLOORS[map_pick],Rect2(Vector2.ZERO,Rules.FIELD),true,FLOOR_TINT[map_pick])
	for route_points in Rules.map_routes(map_pick):
		map_preview.draw_polyline(PackedVector2Array(route_points),ROAD_COLORS[map_pick].darkened(0.35),96.0)
	for route_points in Rules.map_routes(map_pick):
		map_preview.draw_polyline(PackedVector2Array(route_points),ROAD_COLORS[map_pick],80.0)
	for spot in map.spots:
		map_preview.draw_arc(spot,Rules.SPOT_RADIUS,0,TAU,24,Color("#e6bc69"),8.0)
	var core: Vector2 = map.path[map.path.size()-1]
	map_preview.draw_circle(core,Rules.CORE_RADIUS,Color("#5fd4ff"))
	map_preview.draw_set_transform(Vector2.ZERO,0.0,Vector2.ONE)
	var boss := _art(BOSS_ART[map_pick])
	if boss!=null:
		var extent := minf(area.y*0.8,(area.x-board.x)*0.5-8.0)
		if extent>40.0:
			var tex_size := boss.get_size()
			var draw_size := tex_size*(extent/maxf(tex_size.x,tex_size.y))
			map_preview.draw_texture_rect(boss,Rect2(Vector2(at.x+board.x+8.0,(area.y-draw_size.y)*0.5),draw_size),false)
			var enemy := AtlasSkin.art(ENEMY_ART[map_pick%ENEMY_ART.size()])
			if enemy!=null:
				var small := enemy.get_size()*(extent*0.7/maxf(enemy.get_size().x,enemy.get_size().y))
				map_preview.draw_texture_rect(enemy,Rect2(Vector2(at.x-8.0-small.x,(area.y-small.y)*0.5),small),false)

# Small picture of a tower (plate + head) for the build buttons.
static func tower_icon(type: int, extent: int) -> Texture2D:
	var base: Image = TOWER_BASES[type].get_image()
	var head: Image = TOWER_HEADS[type].get_image()
	base.convert(Image.FORMAT_RGBA8)
	head.convert(Image.FORMAT_RGBA8)
	base.resize(extent,extent,Image.INTERPOLATE_LANCZOS)
	var head_size := int(round(extent*0.82))
	head.resize(head_size,head_size,Image.INTERPOLATE_LANCZOS)
	var offset := (extent-head_size)/2
	base.blend_rect(head,Rect2i(0,0,head_size,head_size),Vector2i(offset,offset))
	return ImageTexture.create_from_image(base)

func _art(name: String) -> Texture2D:
	return GLITCH_TYRANT if name=="glitch_tyrant" else AtlasSkin.art(name)

func _sprite(name: String, at: Vector2, extent: float, tint: Color = Color.WHITE, flip: bool = false) -> bool:
	var tex := _art(name)
	if tex==null:
		return false
	var tex_size := tex.get_size()
	var ratio := extent/maxf(tex_size.x,tex_size.y)
	var draw_size := tex_size*ratio
	var rect := Rect2(at-draw_size*0.5,draw_size)
	if flip:
		rect = Rect2(at+Vector2(draw_size.x*0.5,-draw_size.y*0.5),Vector2(-draw_size.x,draw_size.y))
	field.draw_texture_rect(tex,rect,false,tint)
	return true

func _bar(at: Vector2, width: float, fraction: float, color: Color) -> void:
	field.draw_rect(Rect2(at-Vector2(width*0.5,0),Vector2(width,7)),Color(0,0,0,0.65))
	field.draw_rect(Rect2(at-Vector2(width*0.5-1,-1),Vector2((width-2)*clampf(fraction,0,1),5)),color)

func _rotated_box(center: Vector2, angle: float, length: float, width: float, color: Color) -> void:
	var forward := Vector2.from_angle(angle)
	var side := forward.orthogonal()*width*0.5
	var tail := center
	var tip := center+forward*length
	field.draw_colored_polygon(PackedVector2Array([tail+side,tip+side,tip-side,tail-side]),color)

func _next_view() -> void:
	if not view_3d:
		view_chase_changed.emit(true)
		view_3d_changed.emit(true)
	elif chase_view:
		view_chase_changed.emit(false)
	else:
		view_3d_changed.emit(false)

func set_view_chase(on: bool) -> void:
	chase_view = on
	_name_view()
	if field!=null: field.queue_redraw()

func _name_view() -> void:
	if view_3d_button==null:
		return
	view_3d_button.text = "3D" if not view_3d else say("ABOVE","OBEN") if chase_view else "2D"
	view_3d_button.tooltip_text = say("On the board in 3D","In 3D mitten auf dem Spielfeld") if not view_3d else say("3D from above","3D von oben") if chase_view else say("Flat picture","Flache Ansicht")

func set_view_3d(on: bool) -> void:
	view_3d = on
	if on and tower_3d==null:
		tower_3d = Tower3D.new()
		add_child(tower_3d)
		tower_3d.picture_empty.connect(_no_3d)
	elif not on and tower_3d!=null:
		_set_wide(false)
		tower_3d.queue_free()
		tower_3d = null
	_name_view()
	if field!=null:
		field.queue_redraw()

func _no_3d() -> void:
	view_3d_changed.emit(false)
	_show_banner(say("NO 3D ON THIS DEVICE","KEIN 3D AUF DIESEM GERÄT"),Color("#ffb15a"))

func fills_screen() -> bool:
	return chase_view and tower_3d!=null and start_panel!=null and not start_panel.visible

func _set_wide(on: bool) -> void:
	if wide_picture==null or wide_picture.visible==on:
		return
	wide_picture.visible = on
	wide_picture.texture = tower_3d.get_texture() if on and tower_3d!=null else null
	for label in [title_label,hud_label,info_label]:
		if on:
			label.add_theme_constant_override("outline_size",7)
			label.add_theme_color_override("font_outline_color",Color(0.03,0.06,0.1,0.95))
		else:
			label.remove_theme_constant_override("outline_size")
			label.remove_theme_color_override("font_outline_color")

func _draw_wide() -> void:
	var area := wide_picture.size
	# Dark at the top and at the bottom, so that numbers and hints stay readable on every world.
	if shade==null:
		var ramp := Gradient.new()
		ramp.offsets = PackedFloat32Array([0.0,1.0])
		ramp.colors = PackedColorArray([Color(0.02,0.04,0.08,0.78),Color(0.02,0.04,0.08,0.0)])
		shade = GradientTexture2D.new()
		shade.gradient = ramp
		shade.width = 4
		shade.height = 64
		shade.fill_to = Vector2(0,1)
	wide_picture.draw_texture_rect(shade,Rect2(0,0,area.x,minf(150.0,area.y*0.24)),false)
	var deep := minf(200.0,area.y*0.30)
	wide_picture.draw_texture_rect(shade,Rect2(0,area.y-deep,area.x,-deep),false)
	_draw_edges(wide_picture,area)

func _draw_field_3d() -> void:
	var whole := fills_screen()
	if whole!=wide_picture.visible:
		_set_wide.call_deferred(whole)
	tower_3d.frame = Rect2(field.get_global_transform().affine_inverse()*wide_picture.global_position,wide_picture.size) if whole else Rect2()
	if whole:
		wide_picture.queue_redraw()
	tower_3d.paint_field(self,tower_3d_delta)
	tower_3d_delta = 0.0
	# Bars and numbers stay flat so that they can always be read.
	for unit in run.enemies:
		var boss := int(unit.type)==Rules.BOSS
		if float(unit.hp)<float(unit.max) or boss:
			var top := tower_3d.spot(unit.p,float(Rules.ENEMIES[int(unit.type)].size)*3.0,field.size)
			_bar(top,(90.0 if boss else 40.0)*maxf(0.7,view_scale),float(unit.hp)/float(unit.max),Color("#ff5e57") if boss else Color("#7dff8a"))
	var font := ThemeDB.fallback_font
	for effect in fx:
		var t := float(effect.t)/float(effect.life)
		var text := "+%d" % int(effect.v) if str(effect.kind)=="kill" else ("MAX" if int(effect.v)>=Rules.MAX_LEVEL else "LV %d" % int(effect.v)) if str(effect.kind)=="upgrade" else ""
		if text=="":
			continue
		var big: bool = str(effect.kind)=="upgrade" or bool(effect.get("big",false))
		var tone := Color(1.0,0.85,0.3) if str(effect.kind)=="kill" or int(effect.v)>=Rules.MAX_LEVEL else Color("#8ff0ff")
		var at := tower_3d.spot(effect.p,100.0 if str(effect.kind)=="upgrade" else 40.0,field.size)-Vector2(50,30.0*t)
		field.draw_string_outline(font,at,text,HORIZONTAL_ALIGNMENT_CENTER,100,26 if big else 17,5,Color(0,0,0,1.0-t))
		field.draw_string(font,at,text,HORIZONTAL_ALIGNMENT_CENTER,100,26 if big else 17,Color(tone,1.0-t))

func _draw_field() -> void:
	if run.path.is_empty():
		return
	var area := field.size
	if tower_3d!=null:
		view_scale = minf(area.x/Rules.FIELD.x,area.y/Rules.FIELD.y)
		_draw_field_3d()
	else:
		_draw_field_2d(area)
	_draw_overlay(area)

func _draw_field_2d(area: Vector2) -> void:
	view_scale = minf(area.x/Rules.FIELD.x,area.y/Rules.FIELD.y)
	view_origin = (area-Rules.FIELD*view_scale)*0.5
	var offset := view_origin
	if shake>0.0 and not reduced:
		offset += Vector2(sin(clock*83.0),cos(clock*71.0))*shake
	field.draw_rect(Rect2(Vector2.ZERO,area),Color("#0b1420"))
	board_xform = Transform2D(0.0,Vector2.ONE*view_scale,0.0,offset)
	field.draw_set_transform_matrix(board_xform)
	var board := Rect2(Vector2.ZERO,Rules.FIELD)
	field.draw_texture_rect(FLOORS[run.map_index],board,true,FLOOR_TINT[run.map_index])
	for prop in props:
		_sprite(str(prop.name),prop.p,float(prop.s),Color(0.82,0.86,0.92))
	_draw_road()
	_draw_gates()
	_draw_core()
	_draw_spots()
	_draw_towers()
	for effect in fx:
		if str(effect.kind)=="scorch":
			var fade := 1.0-float(effect.t)/float(effect.life)
			field.draw_circle(effect.p,float(effect.r)*0.7,Color(0.05,0.04,0.03,0.45*fade))
			field.draw_circle(effect.p,float(effect.r)*0.4,Color(0.35,0.12,0.03,0.35*fade))
	_draw_enemies()
	for shell in run.shells:
		var at: Vector2 = shell.p
		var heading := (Vector2(shell.last)-at).normalized()
		if not reduced and heading!=Vector2.ZERO:
			field.draw_line(at-heading*34.0,at,Color(1.0,0.6,0.2,0.35),10.0,true)
			field.draw_line(at-heading*20.0,at,Color(1.0,0.85,0.5,0.7),5.0,true)
		field.draw_circle(at,10.0,Color("#3a2a1a"))
		field.draw_circle(at,8.0,Color("#ffcf6b"))
		field.draw_circle(at+Vector2(-2,-2),3.5,Color("#fff4cf"))
	_draw_fx()
	if strike_armed:
		var pulse := 0.5+0.5*sin(clock*8.0)
		for route in run.routes:
			field.draw_polyline(PackedVector2Array(route.points),Color(1.0,0.45,0.3,0.18+0.12*pulse),110.0,true)
	field.draw_set_transform(Vector2.ZERO,0.0,Vector2.ONE)

# Flash, red frame and the dimmed board: on the field, or on the whole screen.
func _draw_edges(on: Control, area: Vector2) -> void:
	if flash>0.0 and not reduced:
		on.draw_rect(Rect2(Vector2.ZERO,area),Color(1.0,0.15,0.1,0.22*flash))
	if run.running and run.lives<=LOW_LIVES:
		# Core almost gone: red frame that pulses (steady when effects are reduced).
		var beat := 0.6 if reduced else 0.45+0.35*absf(sin(clock*3.2))
		var edge := clampf(area.x*0.05,14.0,34.0)
		for k in range(4):
			var inset := edge*float(k)/4.0
			on.draw_rect(Rect2(Vector2.ONE*inset,area-Vector2.ONE*inset*2.0),Color(1.0,0.12,0.08,beat*0.22*(1.0-float(k)/4.0)),false,edge/4.0)
	if result_panel.visible:
		# Dim the board so the result reads first.
		on.draw_rect(Rect2(Vector2.ZERO,area),Color(0.02,0.04,0.08,0.6))

# What lies on the screen and not on the board: the same in 2D and 3D.
func _draw_overlay(area: Vector2) -> void:
	if run.running and run.can_call_wave():
		_draw_wave_preview(area)
	if not fills_screen():
		_draw_edges(field,area)
	if banner_time>0.0 and not result_panel.visible:
		var font := ThemeDB.fallback_font
		var alpha := clampf(banner_time/0.4,0.0,1.0)
		var font_size := int(clampf(area.x/14.0,22.0,40.0))
		var y := area.y*0.36
		field.draw_rect(Rect2(0,y-font_size*1.1,area.x,font_size*1.6),Color(0,0,0,0.45*alpha))
		field.draw_string_outline(font,Vector2(0,y),banner,HORIZONTAL_ALIGNMENT_CENTER,area.x,font_size,6,Color(0,0,0,alpha))
		field.draw_string(font,Vector2(0,y),banner,HORIZONTAL_ALIGNMENT_CENTER,area.x,font_size,Color(banner_color,alpha))

# Strip at the top of the board: which enemies the next wave brings.
func _draw_wave_preview(area: Vector2) -> void:
	var counts := run.next_wave_counts()
	if counts.is_empty():
		return
	var font := ThemeDB.fallback_font
	var cell := clampf(area.x/9.0,30.0,52.0)
	var title := say("NEXT WAVE","NÄCHSTE WELLE")
	var title_width := font.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x+12.0
	var width := title_width+float(counts.size())*cell*1.55+8.0
	var origin := Vector2(maxf(4.0,(area.x-width)*0.5),6.0)
	field.draw_rect(Rect2(origin,Vector2(width,cell+8.0)),Color(0.03,0.06,0.1,0.78))
	field.draw_rect(Rect2(origin,Vector2(width,cell+8.0)),Color("#3a5578"),false,2.0)
	field.draw_string(font,origin+Vector2(8,cell*0.5+9),title,HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color("#b9cbe0"))
	var x := origin.x+title_width
	for subtype in [Rules.RUNNER,Rules.GRUNT,Rules.TANK,Rules.SWARM,Rules.BOSS]:
		if not counts.has(subtype):
			continue
		var name: String = BOSS_ART[run.map_index] if subtype==Rules.BOSS else ENEMY_ART[subtype]
		var tex := _art(name)
		var center := Vector2(x+cell*0.5,origin.y+4.0+cell*0.5)
		if tex!=null:
			var scale_to := cell/maxf(tex.get_size().x,tex.get_size().y)
			field.draw_texture_rect(tex,Rect2(center-tex.get_size()*scale_to*0.5,tex.get_size()*scale_to),false)
		var label := "x%d" % int(counts[subtype])
		var color := Color("#ff6a5a") if subtype==Rules.BOSS else Color.WHITE
		field.draw_string_outline(font,Vector2(x+cell*0.55,origin.y+cell+4.0),label,HORIZONTAL_ALIGNMENT_LEFT,-1,15,4,Color.BLACK)
		field.draw_string(font,Vector2(x+cell*0.55,origin.y+cell+4.0),label,HORIZONTAL_ALIGNMENT_LEFT,-1,15,color)
		x += cell*1.55

func _draw_road() -> void:
	var road: Color = ROAD_COLORS[run.map_index]
	var glow: Color = ROAD_GLOW[run.map_index]
	var pulse := 0.75+0.25*sin(clock*(0.0 if reduced else 2.5))
	# Layered so a second road merges cleanly into the first: shadows, rims, glow, then surfaces.
	for route in run.routes:
		field.draw_polyline(PackedVector2Array(route.points),Color(0,0,0,0.35),104.0,true)
	for route in run.routes:
		field.draw_polyline(PackedVector2Array(route.points),road.darkened(0.35),94.0,true)
		if glow.a>0.0:
			field.draw_polyline(PackedVector2Array(route.points),Color(glow,0.55*pulse),88.0,true)
	for route in run.routes:
		field.draw_polyline(PackedVector2Array(route.points),road,80.0,true)
		for point in route.points:
			field.draw_circle(point,40.0,road)
	# Moving arrows show the direction the enemies take.
	var spacing := 110.0
	var shift := fmod(clock*(0.0 if reduced else 55.0),spacing)
	for r in range(run.routes.size()):
		var distance := shift
		while distance<run.route_length(r)-40.0:
			var at := run.point_at(distance,r)
			var forward := run.direction_at(distance,r)
			var side := forward.orthogonal()
			var arrow := Color(glow,0.45) if glow.a>0.0 else Color(1,1,1,0.18)
			field.draw_polyline(PackedVector2Array([at-forward*10+side*14,at+forward*8,at-forward*10-side*14]),arrow,5.0,true)
			distance += spacing

# Spawn gates where the roads enter the board; the rift spins and flares while a wave pours out.
func _draw_gates() -> void:
	var busy := not run.queue.is_empty()
	for r in range(run.routes.size()):
		var at := run.point_at(100.0,r)
		var swirl := 0.0 if reduced else clock*(2.4 if busy else 0.8)
		var flare := (0.85+0.15*sin(clock*9.0)) if busy and not reduced else (1.0 if busy else 0.7)
		field.draw_circle(at,70.0,Color(1.0,0.3,0.45,(0.22 if busy else 0.1)*flare))
		field.draw_set_transform_matrix(board_xform*Transform2D(swirl,at))
		field.draw_texture_rect(GATE_CORE,Rect2(Vector2(-46,-46),Vector2(92,92)),false,Color(1,1,1,flare))
		field.draw_set_transform_matrix(board_xform)
		field.draw_texture_rect(GATE_FRAME,Rect2(at-Vector2(56,56),Vector2(112,112)),false)

func _draw_core() -> void:
	var core := run.core_position()
	var fraction := float(run.lives)/float(Rules.START_LIVES)
	var color := Color("#5fd4ff") if fraction>0.5 else Color("#ffb34d") if fraction>0.25 else Color("#ff5e4d")
	var pulse := 1.0+0.06*sin(clock*4.0)
	field.draw_circle(core,Rules.CORE_RADIUS*1.9*pulse,Color(color,0.10))
	field.draw_circle(core,Rules.CORE_RADIUS*1.35,Color(color,0.16))
	if not _sprite("reactor_core",core,Rules.CORE_RADIUS*2.3):
		field.draw_circle(core,Rules.CORE_RADIUS,color.darkened(0.3))
	field.draw_arc(core,Rules.CORE_RADIUS+14.0,-PI*0.5,-PI*0.5+TAU*fraction,48,color,7.0,true)

func _draw_spots() -> void:
	for i in range(run.towers.size()):
		var tower: Dictionary = run.towers[i]
		var at: Vector2 = tower.p
		var chosen := i==selected
		if int(tower.type)>=0:
			if chosen:
				var reach := run.tower_range(tower)
				field.draw_circle(at,reach,Color(TOWER_COLORS[int(tower.type)],0.10))
				field.draw_arc(at,reach,0,TAU,72,Color(TOWER_COLORS[int(tower.type)],0.7),3.0,true)
			continue
		var affordable := run.money>=Rules.build_cost(Rules.CANNON)
		var edge := Color("#ffd24d") if chosen else Color("#e6bc69") if affordable and run.running else Color("#7d8fa8")
		field.draw_circle(at,Rules.SPOT_RADIUS,Color(0.05,0.08,0.12,0.72))
		field.draw_arc(at,Rules.SPOT_RADIUS,0,TAU,40,edge,4.0 if chosen else 3.0,true)
		field.draw_line(at-Vector2(12,0),at+Vector2(12,0),edge,4.0)
		field.draw_line(at-Vector2(0,12),at+Vector2(0,12),edge,4.0)
		if chosen:
			field.draw_arc(at,Rules.SPOT_RADIUS+8.0+3.0*sin(clock*6.0),0,TAU,40,Color(edge,0.6),3.0,true)

func _draw_towers() -> void:
	for i in range(run.towers.size()):
		var tower: Dictionary = run.towers[i]
		var type := int(tower.type)
		if type<0:
			continue
		var at: Vector2 = tower.p
		var level := int(tower.level)
		var color: Color = TOWER_COLORS[type]
		var aim := float(tower.aim)
		# Base plate (type colour) and a head that grows with the level.
		var tier := 1.0+0.12*float(level-1)
		field.draw_texture_rect(TOWER_BASES[type],Rect2(at-Vector2(48,48),Vector2(96,96)),false)
		if level>=Rules.MAX_LEVEL:
			var glow := 0.5 if reduced else 0.35+0.25*sin(clock*4.0+float(i))
			field.draw_arc(at,46.0,0,TAU,40,Color(color,glow),4.0,true)
		var spin := aim
		if type==Rules.TESLA:
			spin = 0.0 if reduced else clock*1.6
		elif type==Rules.FROST:
			spin = 0.0 if reduced else clock*0.5
		var head: Texture2D = CANNON_MK3 if type==Rules.CANNON and level>=Rules.MAX_LEVEL else TOWER_HEADS[type]
		var extent := 74.0*tier
		# Recoil: the head kicks back right after a shot (cooldown just reset).
		var kick := 0.0
		if type==Rules.CANNON and not reduced:
			kick = clampf(float(tower.cd)-0.6,0.0,0.3)*28.0
		field.draw_set_transform_matrix(board_xform*Transform2D(spin,at-Vector2.from_angle(spin)*kick))
		field.draw_texture_rect(head,Rect2(-Vector2(extent,extent)*0.5,Vector2(extent,extent)),false)
		field.draw_set_transform_matrix(board_xform)
		for pip in range(level):
			var pip_at := at+Vector2(-12.0+12.0*float(pip),50.0)
			field.draw_circle(pip_at,5.0,Color("#1c2735"))
			field.draw_circle(pip_at,3.5,Color("#ffd24d"))
		if type==Rules.LASER and int(tower.target)>=0:
			var target := run._enemy_index(int(tower.target))
			if target>=0:
				var to: Vector2 = run.enemies[target].p
				var heat := float(tower.heat)/2.0
				var from := at+Vector2.from_angle(aim)*extent*0.46
				field.draw_line(from,to,Color(color,0.35),14.0+10.0*heat,true)
				field.draw_line(from,to,color,5.0+4.0*heat,true)
				field.draw_line(from,to,Color("#fff0f4"),2.0+1.5*heat,true)
				field.draw_circle(to,8.0+8.0*heat,Color(color,0.6))

func _draw_enemies() -> void:
	for unit in run.enemies:
		var type := int(unit.type)
		var stats: Dictionary = Rules.ENEMIES[type]
		var at: Vector2 = unit.p
		var extent := float(stats.size)*2.4
		var forward := run.direction_at(float(unit.d),int(unit.get("r",0)))
		var bob := 0.0 if reduced else sin(clock*10.0+float(unit.id))*2.0
		field.draw_circle(at+Vector2(0,extent*0.32),extent*0.32,Color(0,0,0,0.3))
		var tint := Color.WHITE
		if float(unit.slow)>0.0:
			tint = Color("#9fe8ff")
		if float(unit.hit)>0.0:
			tint = Color(1.6,1.6,1.6)
		var name: String = BOSS_ART[run.map_index] if type==Rules.BOSS else ENEMY_ART[type]
		if not _sprite(name,at+Vector2(0,bob),extent,tint,forward.x<-0.1):
			field.draw_circle(at,float(stats.size),Color("#d45b5b"))
		if float(unit.slow)>0.0:
			field.draw_arc(at,float(stats.size)+4.0,0,TAU,24,Color("#bff6ff",0.7),2.0,true)
		if float(unit.hp)<float(unit.max) or type==Rules.BOSS:
			var width := 90.0 if type==Rules.BOSS else 40.0
			_bar(at-Vector2(0,extent*0.55+8.0),width,float(unit.hp)/float(unit.max),Color("#ff5e57") if type==Rules.BOSS else Color("#7dff8a"))

func _draw_fx() -> void:
	var font := ThemeDB.fallback_font
	for effect in fx:
		var t := float(effect.t)/float(effect.life)
		match str(effect.kind):
			"boom":
				var at: Vector2 = effect.p
				var radius := float(effect.r)
				field.draw_circle(at,radius*(0.35+0.65*t),Color(1.0,0.62,0.2,0.45*(1.0-t)))
				field.draw_arc(at,radius*(0.5+0.6*t),0,TAU,32,Color(1.0,0.9,0.6,1.0-t),4.0,true)
				if not reduced and t<0.6:
					_sprite("explosion_small",at,radius*1.6*(0.6+t),Color(1,1,1,1.0-t/0.6))
			"tesla":
				var links: Array = effect.links
				var rng := RandomNumberGenerator.new()
				rng.seed = int(effect.seed)
				for k in range(links.size()-1):
					var a: Vector2 = links[k]
					var b: Vector2 = links[k+1]
					var bolt := PackedVector2Array([a])
					for s in range(1,6):
						var mid := a.lerp(b,float(s)/6.0)+(b-a).orthogonal().normalized()*rng.randf_range(-14,14)
						bolt.append(mid)
					bolt.append(b)
					field.draw_polyline(bolt,Color(0.5,0.7,1.0,0.5*(1.0-t)),9.0,true)
					field.draw_polyline(bolt,Color(0.9,0.96,1.0,1.0-t),3.0,true)
					field.draw_circle(b,10.0*(1.0-t),Color(0.8,0.9,1.0,0.8))
			"frost":
				var at: Vector2 = effect.p
				field.draw_arc(at,float(effect.r)*(0.3+0.7*t),0,TAU,48,Color(0.7,0.97,1.0,0.8*(1.0-t)),5.0,true)
				field.draw_circle(at,float(effect.r)*(0.3+0.7*t),Color(0.6,0.95,1.0,0.10*(1.0-t)))
			"strike":
				var at: Vector2 = effect.p
				var radius := float(effect.r)
				var fall := 0.22
				var time := float(effect.t)
				if time<fall:
					# The shell falls in from the top right.
					var start := at+Vector2(260,-900)
					var head := start.lerp(at,time/fall)
					field.draw_line(start.lerp(at,maxf(0.0,time/fall-0.25)),head,Color(1.0,0.8,0.4,0.5),16.0,true)
					field.draw_line(start.lerp(at,maxf(0.0,time/fall-0.25)),head,Color(1.0,1.0,0.85),5.0,true)
					field.draw_arc(at,radius*(1.0-time/fall*0.3),0,TAU,48,Color(1.0,0.3,0.2,0.8),4.0,true)
				else:
					var k := (time-fall)/(float(effect.life)-fall)
					field.draw_circle(at,radius*(0.4+0.8*k),Color(1.0,0.55,0.15,0.5*(1.0-k)))
					field.draw_arc(at,radius*(0.6+1.2*k),0,TAU,64,Color(1.0,0.95,0.7,1.0-k),8.0*(1.0-k)+2.0,true)
					if not reduced:
						_sprite("explosion_large",at,radius*2.6*(0.7+0.5*k),Color(1,1,1,1.0-k))
						_sprite("shockwave",at,radius*3.2*k,Color(1,1,1,0.8*(1.0-k)))
			"build":
				var at: Vector2 = effect.p
				field.draw_arc(at,30.0+40.0*t,0,TAU,40,Color(1.0,0.85,0.35,1.0-t),5.0,true)
			"muzzle":
				var at: Vector2 = effect.p
				var forward := Vector2.from_angle(float(effect.a))
				var side := forward.orthogonal()
				var reach := 30.0*(1.0-t)+10.0
				field.draw_colored_polygon(PackedVector2Array([at+side*12.0,at+forward*reach,at-side*12.0]),Color(1.0,0.75,0.3,0.9*(1.0-t)))
				field.draw_circle(at,12.0*(1.0-t)+4.0,Color(1.0,0.95,0.7,1.0-t))
			"upgrade":
				# Level up: a column of light, two rings and the new level rising above the tower.
				var at: Vector2 = effect.p
				var level := int(effect.v)
				var glow := Color("#8ff0ff") if level<Rules.MAX_LEVEL else Color("#e6bc69")
				field.draw_rect(Rect2(at.x-18.0*(1.0-t),at.y-160.0,36.0*(1.0-t),160.0),Color(glow,0.35*(1.0-t)))
				field.draw_arc(at,28.0+56.0*t,0,TAU,40,Color(glow,1.0-t),6.0,true)
				field.draw_arc(at,20.0+30.0*t,0,TAU,40,Color(1,1,1,0.8*(1.0-t)),3.0,true)
				if not reduced:
					for k in range(6):
						var a := float(k)*TAU/6.0+t*2.0
						field.draw_circle(at+Vector2.from_angle(a)*(30.0+70.0*t),5.0*(1.0-t),glow)
				var label := ("MAX" if level>=Rules.MAX_LEVEL else "LV %d" % level)
				var rise := at-Vector2(40,46+50.0*t)
				field.draw_string_outline(font,rise,label,HORIZONTAL_ALIGNMENT_CENTER,80,24,5,Color(0,0,0,1.0-t))
				field.draw_string(font,rise,label,HORIZONTAL_ALIGNMENT_CENTER,80,24,Color(glow,1.0-t))
			"kill":
				var at: Vector2 = effect.p
				var big := bool(effect.big)
				if big and not reduced:
					field.draw_circle(at,200.0*t,Color(1.0,0.5,0.2,0.4*(1.0-t)))
					_sprite("explosion_large",at,260.0*(0.5+t),Color(1,1,1,1.0-t))
				else:
					field.draw_circle(at,10.0+26.0*t,Color(1.0,0.8,0.4,0.35*(1.0-t)))
				var text := "+%d" % int(effect.v)
				var lift := at-Vector2(30,24+40.0*t)
				var size_px := 30 if big else 20
				field.draw_string_outline(font,lift,text,HORIZONTAL_ALIGNMENT_CENTER,60,size_px,5,Color(0,0,0,1.0-t))
				field.draw_string(font,lift,text,HORIZONTAL_ALIGNMENT_CENTER,60,size_px,Color(1.0,0.85,0.3,1.0-t))
