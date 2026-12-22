extends Control

signal closed
signal round_ended
const Art = preload("res://ui/arcade_art.gd")
const Rules = preload("res://core/destroyer_rush.gd")
const Audio = preload("res://core/arcade_audio.gd")
var run := Rules.new()
# Feedback (set by the game when the round opens): sounds on the SFX bus, short vibrations.
var sound_on := true
var haptics := true
var sound_players := {}
var last_sound := ""
var target_art: Array[Texture2D] = []
var hazard_art: Texture2D
var boss_art: Texture2D
var hit_art: Texture2D
var reduced := false
var boss_mode := false
var challenge_day := -1
var challenge_claimed := false
var boss_lineup: Array[Texture2D] = []
var title_label: Label
var arena: Control
var boss_picture: TextureRect
var hit_picture: TextureRect
var target_button: Button
var hazard_button: Button
var status: Label
var scoreboard: Label
var feedback: Label
var record: Label
var clock: ProgressBar
var start_button: Button
var hit_tween: Tween
var announced := false
var saved_best := 0
var saved_wins := 0
var choice_panel: VBoxContainer
var choice_buttons: Array[Button] = []
var buff_label: Label
var arena_panel: PanelContainer
var layout_margin: MarginContainer
var layout_column: VBoxContainer
var layout_choices: BoxContainer

func _ready() -> void:
	var shade := ColorRect.new()
	shade.color = Color(0.035,0.07,0.13,0.94)
	add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var margin := MarginContainer.new()
	layout_margin = margin
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["top","bottom","left","right"]:
		margin.add_theme_constant_override("margin_" + side, 18)
	var column := VBoxContainer.new()
	layout_column = column
	column.add_theme_constant_override("separation", 9)
	margin.add_child(column)
	var header := HBoxContainer.new()
	column.add_child(header)
	title_label = _label("DESTROYER RUSH", 29)
	title_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_label.add_theme_color_override("font_color", Color("#ffe39a"))
	header.add_child(title_label)
	var close := _button("BACK", Color("#7899bf"))
	close.pressed.connect(_leave)
	header.add_child(close)
	record = _label("", 16)
	column.add_child(record)
	status = _label("", 21)
	column.add_child(status)
	clock = ProgressBar.new()
	clock.max_value = Rules.DURATION
	clock.show_percentage = false
	clock.custom_minimum_size.y = 18
	clock.add_theme_stylebox_override("background", Art.panel(Color("#142337"), Color("#435b75"), 8))
	clock.add_theme_stylebox_override("fill", Art.panel(Color("#e8aa45"), Color("#ffe5a0"), 8))
	column.add_child(clock)
	scoreboard = _label("", 20)
	column.add_child(scoreboard)
	buff_label = _label("", 15)
	column.add_child(buff_label)
	var panel := PanelContainer.new()
	arena_panel = panel
	panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	panel.add_theme_stylebox_override("panel", Art.panel(Color("#11263d"), Color("#688eac"), 20, 3))
	column.add_child(panel)
	arena = Control.new()
	arena.custom_minimum_size = Vector2(280, 300)
	arena.clip_contents = true
	panel.add_child(arena)
	arena.resized.connect(_position_targets)
	arena.gui_input.connect(_arena_input)
	arena.draw.connect(_draw_arena)
	arena.resized.connect(arena.queue_redraw)
	boss_picture = _picture()
	arena.add_child(boss_picture)
	boss_picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	boss_picture.modulate = Color(0.60,0.75,0.90,0.48)
	boss_picture.hide()
	target_button = _button("", Color("#4bcda5"))
	target_button.expand_icon = true
	target_button.add_theme_constant_override("icon_max_width", 78)
	target_button.pressed.connect(_tap_target)
	arena.add_child(target_button)
	hazard_button = _button("!", Color("#d46b68"))
	hazard_button.expand_icon = true
	hazard_button.add_theme_constant_override("icon_max_width", 60)
	hazard_button.pressed.connect(_tap_hazard)
	arena.add_child(hazard_button)
	hit_picture = _picture()
	arena.add_child(hit_picture)
	hit_picture.hide()
	feedback = _label("", 18)
	column.add_child(feedback)
	choice_panel = VBoxContainer.new()
	choice_panel.add_theme_constant_override("separation", 12)
	choice_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(choice_panel)
	var choice_title := _label("CHOOSE YOUR UPGRADE", 26)
	choice_title.add_theme_color_override("font_color", Color("#ffe39a"))
	choice_panel.add_child(choice_title)
	layout_choices = BoxContainer.new()
	layout_choices.vertical = true
	layout_choices.size_flags_vertical = Control.SIZE_EXPAND_FILL
	layout_choices.add_theme_constant_override("separation",8)
	choice_panel.add_child(layout_choices)
	for index in range(3):
		var choice := _button("", [Color("#56bcd8"),Color("#85c987"),Color("#c293f4")][index])
		choice.custom_minimum_size.y = 76
		choice.size_flags_vertical = Control.SIZE_EXPAND_FILL
		choice.pressed.connect(_choose.bind(index))
		choice.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		choice.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		layout_choices.add_child(choice)
		choice_buttons.append(choice)
	choice_panel.hide()
	start_button = _button("START 45s RUSH", Color("#6ed18d"))
	start_button.custom_minimum_size.y = 58
	start_button.pressed.connect(_start)
	column.add_child(start_button)
	resized.connect(_responsive_layout)
	_responsive_layout()
	set_process(false)
	_show_intro()

func _draw_arena() -> void:
	var cell := arena.size / 3.0
	for i in range(9):
		var origin := Vector2(float(i % 3), float(int(i / 3))) * cell
		var rect := Rect2(origin + Vector2(4,4), cell - Vector2(8,8))
		arena.draw_rect(rect, Color("#1c344b"), true)
		arena.draw_rect(rect, Color("#3d5874"), false, 1.5)
		var center := origin + cell * 0.5
		arena.draw_circle(center, minf(cell.x, cell.y) * 0.19, Color(0.38,0.64,0.85,0.08))
		arena.draw_arc(center, minf(cell.x, cell.y) * 0.19, 0.0, TAU, 28, Color(0.38,0.64,0.85,0.16), 1.0, true)
	if not run.running:
		_draw_preview(cell)

# Before the start the board shows what a round looks like: targets with a green ring (hit),
# one trap with a red ring (avoid), instead of nine empty boxes.
func _draw_preview(cell: Vector2) -> void:
	var radius := minf(cell.x, cell.y) * 0.34
	var picks := [[1, true, 0], [3, true, 1], [5, false, 0], [7, true, 2]]
	for pick in picks:
		var slot: int = pick[0]
		var good: bool = pick[1]
		var center := Vector2(float(slot % 3), float(int(slot / 3))) * cell + cell * 0.5
		var ring := Color("#3fd174") if good else Color("#e3504a")
		arena.draw_circle(center, radius, Color(ring, 0.14))
		arena.draw_arc(center, radius, 0.0, TAU, 40, ring, 3.0, true)
		var art: Texture2D = (target_art[pick[2]] if target_art.size() == 3 else null) if good else hazard_art
		if art != null:
			var extent := Vector2.ONE * radius * 1.3
			arena.draw_texture_rect(art, Rect2(center - extent * 0.5, extent), false)

func _show_choices() -> void:
	arena_panel.hide()
	choice_panel.show()
	var choices := ["TIME CELL\n+8 seconds", "SHIELD\nBlock two traps", "BREAKER\nArmor needs one hit"] if run.phase == 1 else ["TIME CELL\n+8 seconds", "SLOW FIELD\nWeak points stay longer", "SCORE BOOST\n+50% hit points"]
	for i in range(3):
		choice_buttons[i].text = tr(choices[i])
		choice_buttons[i].icon = target_art[i] if target_art.size() == 3 else null
		choice_buttons[i].expand_icon = true
		choice_buttons[i].add_theme_constant_override("icon_max_width", 48)
	feedback.text = tr("Timer paused. Choose one upgrade.")

func _choose(index: int) -> void:
	if not run.choose(index):
		return
	choice_panel.hide()
	arena_panel.show()
	feedback.text = tr("Upgrade activated!")
	_update_targets()
	_refresh()

func _picture() -> TextureRect:
	var picture := TextureRect.new()
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return picture

func _label(value: String, extent: int) -> Label:
	extent = maxi(extent,17) # about 12 dp on a phone, see game_base.gd
	var label := Label.new()
	label.text = value # raw key: auto-translation follows later language switches
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size", extent)
	return label

func _button(value: String, accent: Color) -> Button:
	var button := Button.new()
	button.text = value # raw key: auto-translation follows later language switches
	button.custom_minimum_size = Vector2(88, 46)
	button.add_theme_font_size_override("font_size", 17)
	Art.action(button, accent)
	return button

func enter(best: int, wins: int, low_effects: bool, bosses: bool = false, day: int = -1, claimed: bool = false) -> void:
	challenge_day = day
	challenge_claimed = claimed
	boss_mode = bosses and day<0
	saved_best = best
	saved_wins = wins
	reduced = low_effects
	show()
	_show_intro()

func _show_intro() -> void:
	run.cancel()
	set_process(false)
	choice_panel.hide()
	arena_panel.show()
	buff_label.text = ""
	target_button.hide()
	hazard_button.hide()
	boss_picture.hide()
	hit_picture.hide()
	start_button.show()
	title_label.text = tr("BOSS RUSH") if boss_mode else tr("DESTROYER RUSH")
	start_button.text = tr("START 60s BOSS RUSH") if boss_mode else tr("START 45s RUSH")
	status.text = tr("3 bosses • 60 seconds • no drones") if boss_mode else tr("3 waves • 45 seconds • no drones")
	clock.max_value = Rules.BOSS_DURATION if boss_mode else Rules.DURATION
	if challenge_day>=0:
		title_label.text = tr("DAILY RUSH")
		start_button.text = tr("START 55s DAILY RUSH")
		status.text = tr("3 waves • 55 seconds • fixed daily layout")
		clock.max_value = Rules.DAILY_DURATION
	clock.value = clock.max_value
	scoreboard.text = tr("SCORE 0")
	feedback.text = tr("Defeat three armored bosses. Avoid traps and choose tactical upgrades.") if boss_mode else tr("Hit green targets. Avoid red traps. Crack armor twice, then hit the boss weak points.")
	if challenge_day>=0:
		feedback.text = tr("Daily reward already earned. Practice or improve your record.") if challenge_claimed else tr("Win once today for 2 chests, 3 crystals, 15 scrap and bonus XP.")
	record.text = tr("BEST %d  •  WINS %d") % [saved_best,saved_wins]
	arena.queue_redraw()

var paused := false

# Leaving the app mid-round (call, app switch) pauses the 45-second clock instead of burning it.
func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_PAUSED,NOTIFICATION_APPLICATION_FOCUS_OUT] and visible and run.running and not paused:
		pause()

func pause() -> void:
	paused = true
	set_process(false)
	start_button.text = tr("CONTINUE")
	start_button.show()
	feedback.text = tr("Paused")

func _start() -> void:
	if paused:
		paused = false
		start_button.hide()
		feedback.text = tr("SMASH!")
		set_process(true)
		return
	run.start(int(Time.get_ticks_usec()), boss_mode, challenge_day)
	announced = false
	arena.queue_redraw()
	start_button.hide()
	feedback.text = tr("SMASH!")
	set_process(true)
	_update_targets()
	_refresh()

func _process(delta: float) -> void:
	var previous := run.serial
	run.tick(delta)
	if previous != run.serial:
		feedback.text = tr("Boss counterattack! -1 second") if run.phase == 2 or boss_mode else tr("Target escaped!")
		_update_targets()
	_refresh()
	if not run.running:
		_finish()

func _position_targets() -> void:
	if not is_instance_valid(target_button) or not run.running or run.choosing:
		return
	var cell := arena.size / 3.0
	var extent := Vector2(minf(160.0, cell.x - 8.0), minf(128.0, cell.y - 8.0))
	extent = extent.max(Vector2(50,50))
	for pair in [[target_button, run.target], [hazard_button, run.hazard]]:
		var button: Button = pair[0]
		var slot: int = pair[1]
		button.size = extent
		button.position = Vector2(float(slot % 3), float(int(slot / 3))) * cell + (cell - extent) * 0.5

func _update_targets() -> void:
	if not run.running:
		return
	if run.choosing:
		_show_choices()
		return
	target_button.icon = target_art[run.phase] if target_art.size() == 3 else null
	target_button.text = tr(["SMASH","ARMOR %d","WEAK POINT"][run.phase])
	if run.armored() and not run.armor_breaker:
		target_button.text = tr("ARMOR %d") % run.armor
	elif boss_mode or run.phase == 1:
		target_button.text = tr("WEAK POINT")
	hazard_button.icon = hazard_art
	boss_picture.texture = boss_lineup[run.phase] if boss_mode and boss_lineup.size() == 3 else boss_art
	boss_picture.visible = boss_mode or run.phase == 2
	target_button.show()
	hazard_button.show()
	_position_targets()

func _tap_target() -> void:
	_tap(run.target)

func _tap_hazard() -> void:
	_tap(run.hazard)

func _arena_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		_tap(-1)

func _tap(slot: int) -> void:
	if not run.running:
		return
	var at := target_button.position + target_button.size * 0.5
	var result := run.tap(slot)
	match result:
		"shield":
			feedback.text = tr("SHIELD BLOCK!")
		"hazard":
			feedback.text = tr("TRAP! -2 seconds")
		"miss":
			feedback.text = tr("MISS! -0.5 seconds")
		"armor":
			feedback.text = tr("ARMOR CRACKED! Hit again.")
		"hit", "win":
			feedback.text = tr("GREAT HIT! x%d") % run.streak
	_feedback_for(result)
	if result in ["armor","hit","win","choice"] and not reduced:
		_impact(at)
	_update_targets()
	_refresh()
	if not run.running:
		_finish()

const RESULT_SOUNDS := {"hit":"hit","armor":"metal","shield":"metal","hazard":"explosive","win":"reward","choice":"reward"}
const RESULT_BUZZ := {"hit":12,"armor":20,"shield":20,"hazard":60,"win":80}

func _feedback_for(result: String) -> void:
	last_sound = str(RESULT_SOUNDS.get(result,""))
	if sound_on and last_sound!="":
		if not sound_players.has(last_sound):
			var player := AudioStreamPlayer.new()
			player.stream = Audio.make_sound(last_sound,520.0)
			player.bus = "SFX"
			player.volume_db = -13.0
			player.max_polyphony = 4
			add_child(player)
			sound_players[last_sound] = player
		var voice: AudioStreamPlayer = sound_players[last_sound]
		voice.pitch_scale = 0.85 if result=="shield" else randf_range(0.92,1.1)
		voice.play()
	if haptics and not reduced and RESULT_BUZZ.has(result) and OS.has_feature("mobile"):
		Input.vibrate_handheld(int(RESULT_BUZZ[result]))

func _impact(at: Vector2) -> void:
	if hit_tween != null and hit_tween.is_valid():
		hit_tween.kill()
	hit_picture.texture = hit_art
	hit_picture.size = Vector2(138,138)
	hit_picture.position = at - hit_picture.size * 0.5
	hit_picture.pivot_offset = hit_picture.size * 0.5
	hit_picture.scale = Vector2(0.5,0.5)
	hit_picture.modulate = Color.WHITE
	hit_picture.show()
	hit_tween = create_tween().set_parallel(true)
	hit_tween.tween_property(hit_picture, "scale", Vector2(1.3,1.3), 0.24)
	hit_tween.tween_property(hit_picture, "modulate:a", 0.0, 0.24)

func _refresh() -> void:
	clock.value = run.remaining
	var buffs := tr("SHIELDS %d") % run.shields
	if run.armor_breaker:
		buffs += " • " + tr("BREAKER")
	if run.slow_targets:
		buffs += " • " + tr("SLOW FIELD")
	if run.bonus_score:
		buffs += " • " + tr("SCORE BOOST")
	buff_label.text = buffs
	var wave_name := tr(["SCRAP PRESS","CRYSTAL TITAN","FACTORY MECH"][run.phase]) if boss_mode else tr(["DEMOLITION","ARMORED TARGETS","BOSS WEAK POINTS"][run.phase])
	status.text = tr("WAVE %d / 3  •  %s  •  %d / %d") % [run.phase + 1,wave_name,run.completed,run.goal()]
	scoreboard.text = tr("%d s  •  SCORE %d  •  COMBO x%d") % [ceili(run.remaining),run.score,run.streak]

func _finish() -> void:
	set_process(false)
	choice_panel.hide()
	arena_panel.show()
	target_button.hide()
	hazard_button.hide()
	boss_picture.hide()
	start_button.show()
	start_button.text = tr("PLAY AGAIN")
	status.text = tr("DAILY CHALLENGE COMPLETE!" if challenge_day>=0 else "ALL BOSSES DEFEATED!" if boss_mode else "BOSS DEFEATED!") if run.won else tr("TIME UP!")
	if not announced:
		announced = true
		round_ended.emit()

func report(text: String, best: int, wins: int) -> void:
	saved_best = best
	saved_wins = wins
	record.text = tr("BEST %d  •  WINS %d") % [best,wins]
	feedback.text = text

func _leave() -> void:
	paused = false
	run.cancel()
	set_process(false)
	hide()
	closed.emit()

func _responsive_layout() -> void:
	if not is_instance_valid(layout_choices):
		return
	var compact := size.y<760
	layout_choices.vertical = not (size.x>=900 and size.x>size.y*1.1)
	layout_column.add_theme_constant_override("separation",5 if compact else 9)
	for edge in ["left","right","top","bottom"]:
		layout_margin.add_theme_constant_override("margin_"+edge,8 if compact else 18)
	arena.custom_minimum_size.y = 180 if compact else 300
	title_label.add_theme_font_size_override("font_size",23 if compact else 29)
	feedback.add_theme_font_size_override("font_size",15 if compact else 18)
