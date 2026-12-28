extends Control
# Screen of the block city: picture, buttons, marks and pages. The rules are in core/city_fight.gd.
# The camera turns only when the player turns it: left thumb walks, right thumb looks.
const Fight = preload("res://core/city_fight.gd")
const World = preload("res://core/block_world.gd")
const City3D = preload("res://ui/city_3d.gd")
const Look = preload("res://ui/look.gd")
const Progress = preload("res://core/progress.gd")
const Stage = preload("res://ui/figure_stage.gd")
const About = preload("res://ui/about.gd")
const SafeArea = preload("res://core/safe_area.gd")
const Sfx = preload("res://core/sfx_player.gd")
const Music = preload("res://core/music_player.gd")
const LOOK_SPEEDS := [0.0032,0.0050,0.0074]
const STICK_REACH := 62.0
const TOUCH_AIM := 0.075     # how far a shot is pulled on a touch screen
const MOST_PIXELS := 1300.0
const MAP := 128.0
enum Page { START, LOADING, FIGHT, PAUSE, END, HELP, FIGURE, PROGRESS, SETTINGS, ABOUT, NO_3D }
const GUN_NAMES := [["Fists","Fäuste"],["Pistol","Pistole"],["Rifle","Gewehr"],["Shotgun","Schrotflinte"],["Rocket launcher","Raketenwerfer"],["Energy","Energie"]]
const PIECE_NAMES := [["Wall","Wand"],["Ramp","Rampe"],["Floor","Boden"],["Block","Block"]]
signal changed             # something in data was changed and has to be saved
signal volume_changed
signal quit_wished

var fight := Fight.new()
var picture: SubViewport
var shown := TextureRect.new()
const START_WIDE := preload("res://art/city/start_wide.webp")
const START_TALL := preload("res://art/city/start.webp")
var title_picture := TextureRect.new()
var marks := Control.new()
var sheet_back := ColorRect.new()
var sheet := PanelContainer.new()
var column := VBoxContainer.new()
var sfx := Sfx.new()
var page := Page.START
var german := false
var haptics := true
var calm := false
var data := Progress.defaults()
var reward_lines: Array[String] = []
var look_step := 1
var touch := true
var build := -1
var last_build := 0
var map_picture: ImageTexture
var clock := 0.0
var fingers := {}            # finger -> what it does: "walk", "look", "" or the name of a button (turns the view too)
var last_at := {}
var stick_from := Vector2.ZERO
var stick := Vector2.ZERO
var keys := {}
var numbers: Array = []      # {p, text, left, tone, big}
var feed: Array = []         # {text, left, tone}
var hit_mark := 0.0
var hit_head := false
var hurt_flash := 0.0
var hurt_from := 0.0
var notice := ""
var notice_left := 0.0
var picture_looked := false
var stage: SubViewport
var stage_shown := TextureRect.new()
var look_seen := 0            # the look on the stage
var tested_seed := -1
var font: Font

func say(english: String, german_text: String) -> String:
	return german_text if german else english

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(sfx)
	shown.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shown.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shown.stretch_mode = TextureRect.STRETCH_SCALE
	shown.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shown.add_to_group(SafeArea.BEHIND)
	add_child(shown)
	title_picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	title_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	title_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	title_picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_picture.add_to_group(SafeArea.BEHIND)
	add_child(title_picture)
	stage_shown.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stage_shown.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stage_shown.stretch_mode = TextureRect.STRETCH_SCALE
	stage_shown.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage_shown.add_to_group(SafeArea.BEHIND)
	stage_shown.hide()
	add_child(stage_shown)
	marks.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	marks.draw.connect(_draw_marks)
	add_child(marks)
	sheet_back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sheet_back.color = Color(0.03,0.05,0.09,0.78)
	sheet_back.add_to_group(SafeArea.BEHIND)
	add_child(sheet_back)
	sheet.add_theme_stylebox_override("panel",Look.card())
	add_child(sheet)
	column.add_theme_constant_override("separation",12)
	sheet.add_child(column)
	font = get_theme_default_font()
	resized.connect(_fit)
	set_process(false)
	set_process_input(false)

func set_look_speed(step: int) -> void:
	look_step = clampi(step,0,2)

func _wide() -> bool:
	return size.x>size.y*1.2

# Sideways the short side of the screen is the height, so buttons keep the size a thumb needs.
var upright_scale := Vector2i(int(ProjectSettings.get_setting("display/window/size/viewport_width")),int(ProjectSettings.get_setting("display/window/size/viewport_height")))

func _measure() -> void:
	var window := get_window()
	if window==null: return
	var goal := Vector2i(upright_scale.y,upright_scale.x) if touch and window.size.x>window.size.y*1.2 else upright_scale
	if window.content_scale_size!=goal: window.content_scale_size = goal

func open() -> void:
	german = data.language=="de"
	haptics = data.vibration
	calm = not data.effects
	set_look_speed(data.look_speed)
	fight.level = clampi(int(data.city.level),0,2)
	fight.mode = clampi(int(data.city.mode),0,3)
	touch = DisplayServer.is_touchscreen_available()
	_measure()
	_music("menu")
	_show_page(Page.START)
	set_process(true)
	set_process_input(true)

# Back key of the phone.
func back_step() -> void:
	if page==Page.FIGHT: pause()
	elif page==Page.ABOUT: _show_page(Page.SETTINGS)
	elif page==Page.START: quit_wished.emit()
	elif page==Page.LOADING: _stop_loading()
	elif page==Page.PAUSE: resume()
	else: _show_page(Page.START)

func _stop_loading() -> void:
	loads += 1
	building = false
	_show_page(Page.START)

func pause() -> void:
	if page!=Page.FIGHT: return
	_drop_fingers()
	_free_mouse()
	_show_page(Page.PAUSE)

func _music(track: String) -> void:
	var player := Music.find(get_tree())
	if player!=null: player.play(track)

func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_PAUSED,NOTIFICATION_APPLICATION_FOCUS_OUT] and page==Page.FIGHT and is_visible_in_tree(): pause()

# ---------------------------------------------------------------- pages
func _title(text: String, extent: int, tone := Color.WHITE) -> Label:
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",extent)
	label.add_theme_color_override("font_color",tone)
	column.add_child(label)
	return label

func _button(text: String, accent: Color, tall: int, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(0,tall)
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.add_theme_font_size_override("font_size",24)
	Look.action(button,accent)
	button.pressed.connect(func() -> void:
		sfx.play("click")
		action.call())
	column.add_child(button)
	return button

var play_button: Button
var level_button: Button
var mode_buttons: Array[Button] = []
var built_wide := false
var motor: AudioStreamPlayer
var steps := 0.0

func _mode_row() -> void:
	var grid := GridContainer.new()
	grid.columns = 4 if _wide() else 2
	grid.add_theme_constant_override("h_separation",10)
	grid.add_theme_constant_override("v_separation",10)
	mode_buttons.clear()
	for i in 4:
		var one := _button([say("LAST ONE","LETZTER STEHT"),say("TEAM 5 vs 5","TEAM 5 GEGEN 5"),say("DUEL","DUELL"),say("FREE BUILD","FREI BAUEN")][i],Color("#3d9bff") if fight.mode==i else Color("#34506e"),58,func() -> void:
			fight.mode = i
			_show_page(Page.START))
		column.remove_child(one)
		one.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		one.add_theme_font_size_override("font_size",18)
		if fight.mode==i:
			for state in ["font_color","font_hover_color","font_pressed_color","font_focus_color"]: one.add_theme_color_override(state,Color.WHITE)
			one.add_theme_color_override("font_outline_color",Color("#123a66"))
			one.add_theme_constant_override("outline_size",6)
		grid.add_child(one)
		mode_buttons.append(one)
	column.add_child(grid)

# The motor of your car, higher with speed; steps while you walk.
func _own_sounds(delta: float) -> void:
	var me = fight.me
	var drives: bool = page==Page.FIGHT and me!=null and me.car>=0 and sfx.enabled
	if drives and motor==null:
		motor = AudioStreamPlayer.new()
		var loop: AudioStreamWAV = Sfx.Bank.stream("motor").duplicate()
		loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
		loop.loop_begin = loop.mix_rate/2
		loop.loop_end = loop.mix_rate
		motor.stream = loop
		motor.bus = "SFX"
		add_child(motor)
	if motor!=null:
		if drives and not motor.playing: motor.play()
		elif not drives and motor.playing: motor.stop()
		if drives:
			var pace: float = absf(fight.cars[me.car].speed)
			motor.pitch_scale = 0.75+pace*0.045+0.10*sin(minf(PI,fmod(pace,7.5)/7.5*PI))
			motor.volume_db = -13.0+minf(5.0,pace*0.25)
	if page!=Page.FIGHT or me==null or not me.alive or me.car>=0 or not me.on_ground or me.speed_now<1.0: return
	steps -= delta*me.speed_now
	if steps<=0.0:
		steps = 2.3
		sfx.play("step")
func _show_page(next: Page) -> void:
	if next==Page.FIGURE and page!=Page.FIGURE: look_seen = Progress.look_number(data.look)
	page = next
	for child in column.get_children():
		column.remove_child(child)
		child.queue_free()
	sheet.visible = next!=Page.FIGHT
	sheet_back.visible = next!=Page.FIGHT
	title_picture.visible = not next in [Page.FIGHT,Page.PAUSE,Page.END,Page.FIGURE]
	_show_stage(next==Page.FIGURE)
	sheet_back.color = Color(0.03,0.05,0.09,0.25 if title_picture.visible else 0.62)
	if next==Page.FIGURE: sheet_back.color.a = 0.0
	marks.visible = next in [Page.FIGHT,Page.PAUSE]
	match next:
		Page.START:
			var level := Progress.level(data.xp)
			_title(say("BLOCK CITY","BLOCK-STADT"),38)
			_title(say("Level %d  •  %s coins","Level %d  •  %s Münzen") % [level,_count(data.coins)],19,Color("#e6bc69"))
			_mode_row()
			_title([say("You against 14 computer fighters. The zone shrinks, the last one standing wins.","Du gegen 14 Computer-Kämpfer. Die Zone schrumpft, wer als Letzter steht, gewinnt."),
				say("Five against five, all others are computer fighters. The first team with 20 knockouts wins. You come back after 3 seconds.","Fünf gegen fünf, alle anderen sind Computer-Kämpfer. Das erste Team mit 20 K.o. gewinnt. Nach 3 Sekunden bist du wieder da."),
				say("One against one with fists and energy, against the computer. Two rounds win.","Eins gegen eins mit Fäusten und Energie, gegen den Computer. Zwei Runden gewinnen."),
				say("No enemies, no zone, endless material and all weapons. Build, fly, drive, tear down. No reward.","Keine Gegner, keine Zone, endlos Material und alle Waffen. Bauen, fliegen, fahren, abreißen. Keine Belohnung.")][fight.mode],19,Color("#c4d2e6")).custom_minimum_size.y = 56 if _wide() else 84      # three lines, so nothing jumps between the modes
			var record := " "
			if int(data.city.get("games",0))>0:
				match fight.mode:
					Fight.LAST:
						if int(data.city.get("place",0))>0: record = say("Best place %d  •  Wins %d  •  Most knockouts %d","Bester Platz %d  •  Siege %d  •  Meiste K.o. %d") % [data.city.get("place",0),data.city.get("wins",0),data.city.get("kills",0)]
					Fight.TEAM: record = say("Wins %d","Siege %d") % data.city.get("team_wins",0)
					Fight.DUEL: record = say("Duels won %d","Gewonnene Duelle %d") % data.city.get("duel_wins",0)
			_title(record,18,Color("#e6bc69"))
			var names := [say("DIFFICULTY: EASY  •  REWARD x0.6","SCHWIERIGKEIT: LEICHT  •  BELOHNUNG x0,6"),say("DIFFICULTY: NORMAL","SCHWIERIGKEIT: NORMAL"),say("DIFFICULTY: HARD  •  REWARD x1.5","SCHWIERIGKEIT: SCHWER  •  BELOHNUNG x1,5")]
			level_button = _button(names[fight.level],Color("#34506e"),56,func() -> void:
				fight.level = (fight.level+1)%3
				level_button.text = names[fight.level])
			# Building has no levels; the place stays empty, PLAY does not move.
			level_button.disabled = fight.mode==Fight.FREE
			level_button.modulate.a = 0.0 if fight.mode==Fight.FREE else 1.0
			play_button = _button(say("PLAY","SPIELEN"),Color("#3fbf6f"),76,_play)
			_row([[say("FIGURE","FIGUR"),func() -> void: _show_page(Page.FIGURE)],[say("PROGRESS","FORTSCHRITT"),func() -> void: _show_page(Page.PROGRESS)],[say("SETTINGS","EINSTELLUNGEN"),func() -> void: _show_page(Page.SETTINGS)]])
		Page.HELP:
			_title(say("CONTROLS","STEUERUNG"),34)
			for line in ([say("Left thumb: walk. Push far to run.","Linker Daumen: laufen. Weit drücken: rennen."),say("Right thumb: look around. The view never turns by itself.","Rechter Daumen: umsehen. Die Sicht dreht sich nie von selbst."),
				say("Keep the thumb on the fire button and pull: aim while firing.","Daumen auf dem Feuerknopf halten und ziehen: beim Feuern zielen."),
				say("Jump twice: fly. Hold the shield: block and charge energy.","Zweimal springen: fliegen. Schild halten: blocken und Energie aufladen."),
				say("Fists: the third blow throws. From a jump: uppercut.","Fäuste: der dritte Schlag schleudert. Aus dem Sprung: Aufwärtshaken."),
				say("Break blocks for material, then build walls and ramps.","Blöcke abbauen bringt Material für Wände und Rampen."),
				say("Car button near a car: get in. Moving cars work too.","Auto-Knopf neben einem Auto: einsteigen. Auch fahrende.")] if touch else
				[say("WASD walk, Shift run, Space jump, twice: fly","WASD laufen, Umschalt rennen, Leertaste springen, zweimal: fliegen"),say("Mouse look, left button fire, right button aim","Maus umsehen, linke Taste feuern, rechte Taste zielen"),
				say("Q block and charge, E beam, X power, R reload, F car","Q blocken und aufladen, E Strahl, X Kraft, R nachladen, F Auto"),say("1 to 6 weapons, B build, V view, P pause","1 bis 6 Waffen, B bauen, V Ansicht, P Pause")]):
				_title(line,20,Color("#c4d2e6"))
			# Before the very first match this page comes by itself, with PLAY.
			if data.helped: _button(say("BACK","ZURÜCK"),Color("#34506e"),64,func() -> void: _show_page(Page.SETTINGS))
			else: play_button = _button(say("PLAY","SPIELEN"),Color("#3fbf6f"),70,func() -> void:
				data.helped = true
				changed.emit()
				start_match())
		Page.FIGURE: _figure_page()
		Page.PROGRESS: _progress_page()
		Page.SETTINGS: _settings_page()
		Page.ABOUT:
			_title(say("PRIVACY & LICENCES","DATENSCHUTZ & LIZENZEN"),30)
			var about := About.new()
			column.add_child(about)
			about.setup(self)
			_button(say("BACK","ZURÜCK"),Color("#34506e"),60,func() -> void: _show_page(Page.SETTINGS))
		Page.NO_3D:
			_title(say("THIS DEVICE CANNOT DRAW THE CITY","DIESES GERÄT KANN DIE STADT NICHT ZEICHNEN"),28)
			_title(say("Block City is a 3D game, and the graphics driver of this device shows nothing in 3D. An update of the device or another browser may help.","Block-Stadt ist ein 3D-Spiel, und der Grafiktreiber dieses Geräts zeigt in 3D nichts an. Eine Aktualisierung des Geräts oder ein anderer Browser kann helfen."),20,Color("#c4d2e6"))
			_button(say("BACK","ZURÜCK"),Color("#34506e"),64,func() -> void: _show_page(Page.START))
		Page.LOADING:
			_title(say("The city is being built","Die Stadt wird gebaut"),28)
			var bar := ProgressBar.new()
			bar.custom_minimum_size = Vector2(300,26)
			bar.max_value = 1.0
			bar.step = 0.001
			bar.show_percentage = false
			column.add_child(bar)
		Page.PAUSE:
			_title(say("PAUSE","PAUSE"),34)
			_button(say("CONTINUE","WEITER"),Color("#3fbf6f"),72,resume)
			var speed := _button("",Color("#34506e"),60,func() -> void: pass)
			var name_it := func() -> void: speed.text = say("TURNING: ","DREHEN: ")+[say("SLOW","LANGSAM"),say("NORMAL","NORMAL"),say("FAST","SCHNELL")][look_step]
			name_it.call()
			speed.pressed.connect(func() -> void:
				set_look_speed((look_step+1)%3)
				data.look_speed = look_step
				changed.emit()
				name_it.call())
			_button(say("GIVE UP","AUFGEBEN") if fight.mode!=Fight.FREE else say("END","BEENDEN"),Color("#34506e"),60,func() -> void: _show_page(Page.START))
		Page.END:
			_title(say("YOU WIN","GEWONNEN") if fight.won else say("PLACE %d","PLATZ %d") % fight.place if fight.mode==Fight.LAST else say("LOST","VERLOREN"),40,Color("#e6bc69") if fight.won else Color.WHITE)
			_title(say("Knockouts %d  •  Blocks broken %d  •  Longest combo %d","K.o. %d  •  Blöcke zerstört %d  •  Längste Schlagfolge %d") % [fight.me.kills,fight.broken,fight.best_combo],20,Color("#c4d2e6"))
			if fight.mode!=Fight.LAST: _title("%d : %d" % fight.points,44)
			if fight.mode==Fight.LAST and not fight.won and fight.me.last_hit>0:
				_title(say("Knocked out by %s (computer)","K.o. durch %s (Computer)") % fight.men[fight.me.last_hit].name,18,Color("#9fb2cc"))
			for line in reward_lines: _title(line,21,Color("#e6bc69"))
			_button(say("PLAY AGAIN","NOCH EINMAL"),Color("#3fbf6f"),72,start_match)
			_button(say("CHANGE MODE","MODUS WECHSELN"),Color("#34506e"),60,func() -> void: _show_page(Page.START))
	_fit()

func resume() -> void:
	_show_page(Page.FIGHT)
	_grab_mouse()

func _settle() -> void:
	var got := Progress.settle(data,fight,Progress.today())
	if got.is_empty(): return
	changed.emit()
	reward_lines.append(say("+%s coins  •  +%d XP","+%s Münzen  •  +%d EP") % [_count(got.coins),got.xp])
	for key in got.tasks: reward_lines.append(say("Task of the day done: ","Tagesaufgabe geschafft: ")+_task_text(key))
	if got.level_up: reward_lines.append(say("LEVEL %d!  +%s coins","LEVEL %d!  +%s Münzen") % [got.level,_count(got.level_pay)])
	if got.level_up or not got.tasks.is_empty(): sfx.play("levelup" if got.level_up else "claim")

# 12345 -> 12,345 or 12.345
func _count(much: int) -> String:
	var text := str(much)
	for at in range(text.length()-3,0,-3): text = text.insert(at,"." if german else ",")
	return text

func _task_text(key: String) -> String:
	for one in Progress.TASKS:
		if one.key==key: return say(one.text[0],one.text[1]) % one.goal
	return ""

func _row(list: Array) -> Array[Button]:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",10)
	var made: Array[Button] = []
	for one in list:
		var button := _button(one[0],Color("#34506e"),56,one[1])
		column.remove_child(button)
		button.add_theme_font_size_override("font_size",19)
		row.add_child(button)
		made.append(button)
	column.add_child(row)
	return made

func _play() -> void:
	if data.helped: start_match()
	else: _show_page(Page.HELP)

# ---------------------------------------------------------------- figure, progress, settings
var look_button: Button
func _figure_page() -> void:
	var one: Dictionary = Progress.LOOKS[look_seen]
	var own: bool = one.key in data.looks
	_title(say("FIGURE","FIGUR"),32)
	_title(say("%s coins","%s Münzen") % _count(data.coins),20,Color("#e6bc69"))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",12)
	for way in [-1,0,1]:
		if way==0:
			var name_it := _title(say(one.name[0],one.name[1]),28)
			column.remove_child(name_it)
			name_it.autowrap_mode = TextServer.AUTOWRAP_OFF
			name_it.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(name_it)
		else:
			var turn := _button("<" if way<0 else ">",Color("#34506e"),60,func() -> void:
				look_seen = posmod(look_seen+way,Progress.LOOKS.size())
				_show_page(Page.FIGURE))
			column.remove_child(turn)
			turn.size_flags_horizontal = Control.SIZE_FILL
			turn.custom_minimum_size.x = 84
			row.add_child(turn)
	column.add_child(row)
	var why := say("Yours","Gehört dir")
	if not own: why = say("%s coins, from level %d","%s Münzen, ab Level %d") % [_count(one.price),one.level]
	_title(why,20,Color("#c4d2e6"))
	var words := say("CHOSEN","AUSGEWÄHLT") if data.look==one.key else say("CHOOSE","AUSWÄHLEN") if own else say("BUY","KAUFEN")
	look_button = _button(words,Color("#3d9bff"),68,func() -> void:
		if Progress.take_look(data,look_seen):
			sfx.play("equip" if own else "purchase")
			changed.emit()
		_show_page(Page.FIGURE))
	look_button.disabled = data.look==one.key or (not own and not Progress.can_buy(data,look_seen))
	_title(say("Colours only, no advantage. Coins come from matches.","Nur Farben, kein Vorteil. Münzen gibt es für Runden."),17,Color("#9fb2cc"))
	_button(say("BACK","ZURÜCK"),Color("#34506e"),60,func() -> void: _show_page(Page.START))
	if stage!=null: stage.dress(Models.PAINTS.size()+look_seen,Color(one.scarf))

const Models = preload("res://ui/city_models.gd")

func _show_stage(on: bool) -> void:
	stage_shown.visible = on
	if on and stage==null:
		stage = Stage.new()
		add_child(stage)
		stage_shown.texture = stage.get_texture()
	elif not on and stage!=null:
		stage.queue_free()
		stage = null
		stage_shown.texture = null

func _level_bar(part: float) -> void:
	var bar := ProgressBar.new()
	bar.custom_minimum_size = Vector2(0,18)
	bar.max_value = 1.0
	bar.step = 0.0
	bar.show_percentage = false
	bar.value = part
	column.add_child(bar)

func _progress_page() -> void:
	var level := Progress.level(data.xp)
	Progress.new_day(data,Progress.today())
	_title("LEVEL %d" % level,32)
	if level<Progress.TOP_LEVEL:
		var from := Progress.xp_for(level)
		var goal := Progress.xp_for(level+1)
		_level_bar(float(data.xp-from)/(goal-from))
		_title("%s / %s %s" % [_count(data.xp-from),_count(goal-from),say("XP","EP")],17,Color("#c4d2e6"))
	_title(say("TASKS OF THE DAY","TAGESAUFGABEN"),22,Color("#e6bc69"))
	for one in Progress.TASKS:
		var done: bool = one.key in data.tasks.paid
		_title("%s   %d / %d   %s" % [_task_text(one.key),data.tasks[one.key],one.goal,say("done","geschafft") if done else say("+%d coins","+%d Münzen") % one.pay],18,Color("#8fd6a4") if done else Color("#c4d2e6"))
	_title(say("RECORDS","REKORDE"),22,Color("#e6bc69"))
	var best: Dictionary = data.city
	_title(say("Matches %d  •  Wins: last one %d, team %d, duel %d","Runden %d  •  Siege: Letzter steht %d, Team %d, Duell %d") % [best.games,best.wins,best.team_wins,best.duel_wins],18,Color("#c4d2e6"))
	_title(say("Most knockouts %d  •  Most blocks broken %d","Meiste K.o. %d  •  Meiste Blöcke zerstört %d") % [best.kills,best.broken],18,Color("#c4d2e6"))
	_button(say("BACK","ZURÜCK"),Color("#34506e"),60,func() -> void: _show_page(Page.START))

func _settings_page() -> void:
	_title(say("SETTINGS","EINSTELLUNGEN"),32)
	for one in [["music_volume",say("Music","Musik")],["sound_volume",say("Sounds","Geräusche")]]:
		var row := HBoxContainer.new()
		var name_it := _title(one[1],20)
		column.remove_child(name_it)
		name_it.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		name_it.autowrap_mode = TextServer.AUTOWRAP_OFF
		name_it.custom_minimum_size.x = 150
		row.add_child(name_it)
		var slider := HSlider.new()
		slider.max_value = 100
		slider.step = 5
		slider.value = data[one[0]]
		slider.custom_minimum_size.y = 44
		slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		slider.value_changed.connect(func(value: float) -> void:
			data[one[0]] = int(value)
			volume_changed.emit())
		slider.drag_ended.connect(func(_moved: bool) -> void:
			sfx.play("click")
			changed.emit())
		row.add_child(slider)
		column.add_child(row)
	var on := say("ON","AN")
	var off := say("OFF","AUS")
	var again := func() -> void:
		changed.emit()
		_show_page(Page.SETTINGS)
	_row([[say("TURNING: ","DREHEN: ")+[say("SLOW","LANGSAM"),say("NORMAL","NORMAL"),say("FAST","SCHNELL")][look_step],func() -> void:
			set_look_speed((look_step+1)%3)
			data.look_speed = look_step
			again.call()],
		[say("EFFECTS: ","EFFEKTE: ")+(say("FULL","VOLL") if data.effects else say("CALM","RUHIG")),func() -> void:
			data.effects = not data.effects
			calm = not data.effects
			if picture!=null: picture.calm = calm
			again.call()]])
	_row([[say("VIBRATION: ","VIBRATION: ")+(on if data.vibration else off),func() -> void:
			data.vibration = not data.vibration
			haptics = data.vibration
			again.call()],
		["LANGUAGE: ENGLISH" if not german else "SPRACHE: DEUTSCH",func() -> void:
			german = not german
			data.language = "de" if german else "en"
			again.call()]])
	_row([[say("CONTROLS","STEUERUNG"),func() -> void: _show_page(Page.HELP)],[say("PRIVACY & LICENCES","DATENSCHUTZ & LIZENZEN"),func() -> void: _show_page(Page.ABOUT)]])
	_button(say("BACK","ZURÜCK"),Color("#34506e"),60,func() -> void: _show_page(Page.START))

func _fit() -> void:
	if sheet==null: return
	_measure()
	if visible and page==Page.START and _wide()!=built_wide: _lay_out_again.call_deferred()
	built_wide = _wide()
	var wide := minf(660.0 if _wide() and touch else 560.0,size.x-28.0)
	sheet.custom_minimum_size = Vector2(wide,0)
	sheet.reset_size()
	sheet.size = Vector2(wide,0)
	_place_sheet()
	_place_sheet.call_deferred()
	# Sideways only a strip of the title picture is visible: a little further up, so the figure keeps its head.
	if stage!=null: stage.fit(size,sheet.position.x if _wide() else size.x,_wide())
	title_picture.texture = START_WIDE if size.x>size.y*1.1 else START_TALL
	if picture!=null:
		var real := size*float(get_window().size.x)/maxf(1.0,get_window().get_visible_rect().size.x)
		var shrink := minf(1.0,MOST_PIXELS/maxf(1.0,maxf(real.x,real.y)))
		picture.size = Vector2i((real*shrink).max(Vector2(64,64)))

# The match may have been started meanwhile.
func _lay_out_again() -> void:
	if visible and page==Page.START: _show_page(Page.START)

func _place_sheet() -> void:
	sheet.reset_size()
	sheet.position = ((size-sheet.size)*0.5).max(Vector2(4,4))
	# Upright, the first page leaves the picture free above it.
	if (title_picture.visible or stage_shown.visible) and size.y>size.x*1.3: sheet.position.y = size.y-sheet.size.y-24.0
	elif (title_picture.visible or stage_shown.visible) and size.x>size.y*1.3: sheet.position.x = size.x-sheet.size.x-40.0

# ---------------------------------------------------------------- the match
func start_match() -> void:
	reward_lines.clear()
	if picture==null:
		picture = City3D.new()
		add_child(picture)
		picture.calm = calm
		shown.texture = picture.get_texture()
		picture.finish = ShaderMaterial.new()
		picture.finish.shader = Shader.new()
		picture.finish.shader.code = City3D.FINISH
		shown.material = picture.finish
	var look := Progress.look_number(data.look)
	picture.own_paint = Models.PAINTS.size()+look
	picture.own_scarf = Color(Progress.LOOKS[look].scarf)
	fight.start(tested_seed if tested_seed>=0 else randi()%1000000)
	picture.show_fight(fight)
	_draw_map()
	build = -1
	numbers.clear(); feed.clear()
	hit_mark = 0.0; hurt_flash = 0.0
	_drop_fingers()
	_show_page(Page.LOADING)
	_load()

# Can this device draw it at all, then the city, then the first pictures behind the page.
var loads := 0
var building := false
func _load() -> void:
	loads += 1
	var mine := loads
	building = false
	if not picture_looked:
		var fine: bool = await picture.can_draw()
		if mine!=loads or page!=Page.LOADING: return
		if not fine:
			_show_page(Page.NO_3D)
			return
		picture_looked = true
	building = true

func _built() -> void:
	building = false
	var mine := loads
	# A device that is slow with a still page gets the simple picture from the start.
	if Engine.get_frames_per_second()>0.0 and Engine.get_frames_per_second()<12.0:
		picture.detail = 0.5
		picture.scaling_3d_scale = 0.5
		picture.set_lite(true)
	await picture.warm_up()
	if mine==loads and page==Page.LOADING: _begin()

func _begin() -> void:
	_show_page(Page.FIGHT)
	_grab_mouse()
	_music("battle")
	sfx.play("fight")
	picture.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	picture.detail_wait = 4.0
	_tell([say("The last one standing wins","Wer als Letzter steht, gewinnt"),say("Your team is blue","Dein Team ist blau"),say("Round 1","Runde 1"),say("Build what you like","Bau, was du willst")][fight.mode],3.0)

func _process(delta: float) -> void:
	clock += delta
	_own_sounds(delta)
	if page==Page.LOADING and picture!=null:
		if not building: return
		picture.blocks.work(14.0,8)
		Sfx.Bank.warm()
		var part: float = picture.blocks.done_part()
		for child in column.get_children():
			if child is ProgressBar: child.value = part
		if part>=1.0: _built()
		return
	if page==Page.FIGHT and picture!=null:
		_read_input()
		# Fixed small steps, so a slow picture never changes the rules.
		var left := minf(delta,0.1)
		while left>0.0001:
			var step := minf(left,1.0/40.0)
			fight.tick(step)
			left -= step
		_take_events()
		picture.update_picture(minf(delta,0.1),build)
		_age(delta)
		marks.queue_redraw()

func _read_input() -> void:
	var want = fight.want
	var walk := stick
	if keys.get(KEY_W,false) or keys.get(KEY_UP,false): walk.y -= 1.0
	if keys.get(KEY_S,false) or keys.get(KEY_DOWN,false): walk.y += 1.0
	if keys.get(KEY_A,false) or keys.get(KEY_LEFT,false): walk.x -= 1.0
	if keys.get(KEY_D,false) or keys.get(KEY_RIGHT,false): walk.x += 1.0
	walk = walk.limit_length(1.0)
	want.move = Vector2(walk.x,-walk.y)
	want.run = keys.get(KEY_SHIFT,false) or stick.length()>0.96
	want.fire = _held("fire") or keys.get("fire",false)
	want.aim = aiming or keys.get("aim",false)
	want.up = _held("jump") or keys.get(KEY_SPACE,false)
	want.down = _held("down") or keys.get(KEY_C,false)
	want.charge = _held("charge") or keys.get(KEY_Q,false)
	want.build = build
	want.assist = TOUCH_AIM if touch else 0.0

var aiming := false

func _held(what: String) -> bool:
	return what in fingers.values()

func _drop_fingers() -> void:
	fingers.clear()
	last_at.clear()
	keys.clear()
	stick = Vector2.ZERO
	aiming = false

# One press of a button, from a finger or a key.
func act(what: String) -> void:
	var me = fight.me
	match what:
		"jump": fight.want.jump = true
		"aim": aiming = not aiming
		"reload": fight.want.reload = true
		"use": fight.want.use = true
		"power": fight.want.power = true
		"beam":
			if not fight.start_beam(me):
				sfx.play("denied")
				_tell(say("Not enough energy: hold the shield to charge","Zu wenig Energie: Schild halten zum Aufladen"),1.6)
		"view": fight.ego = not fight.ego
		"build":
			build = -1 if build>=0 else last_build
			sfx.play("tab")
		"pause": pause()
		_:
			if what.begins_with("slot"):
				var n := int(what.trim_prefix("slot"))
				if build>=0:
					if n<4:
						build = n
						last_build = n
						sfx.play("tab")
				elif n<6: fight.want.gun = n

func _look(by: Vector2, speed: float) -> void:
	var slow := 0.6 if fight.want.aim else 1.0
	fight.want.yaw = wrapf(fight.want.yaw-by.x*speed*slow,-PI,PI)
	fight.want.pitch = clampf(fight.want.pitch-by.y*speed*slow*0.85,-1.35,1.45)

# ---------------------------------------------------------------- buttons on the screen
# name -> [centre, radius]
func buttons() -> Dictionary:
	var w := size.x
	var h := size.y
	var me = fight.me
	var list := {"pause":[Vector2(w-36,36),28.0]}
	if not touch: return list
	list["view"] = [Vector2(w-36,104),28.0]
	if me.car>=0:
		list["jump"] = [Vector2(w-82,h-150),54.0]
		list["use"] = [Vector2(w-82,h-290),44.0]
		return list
	list["fire"] = [Vector2(w-104,h-186),58.0]
	list["jump"] = [Vector2(w-56,h-66),44.0]
	list["charge"] = [Vector2(w-160,h-58),44.0]
	list["beam"] = [Vector2(w-52,h-300),42.0]
	list["build"] = [Vector2(w-206,h-262),38.0]
	if me.gun!=Fight.FISTS and build<0: list["aim"] = [Vector2(w-216,h-152),40.0]
	if me.flying: list["down"] = [Vector2(w-262,h-58),40.0]
	if me.energy>=100.0 and me.power<=0.0: list["power"] = [Vector2(w-150,h-322),42.0]
	if fight.near_car()>=0: list["use"] = [Vector2(w-52,h-398),40.0]
	if build<0 and Fight.GUNS[me.gun][2]>0 and me.loaded[me.gun]<Fight.GUNS[me.gun][2] and (me.spare[me.gun]>0): list["reload"] = [Vector2(w-296,h-206),34.0]
	return list

func slots() -> Array[Rect2]:
	var list: Array[Rect2] = []
	for i in 4 if build>=0 else 6: list.append(Rect2(12+i*66,MAP+24,60,52))
	return list

func _grab_mouse() -> void:
	if not touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _free_mouse() -> void:
	if Input.mouse_mode==Input.MOUSE_MODE_CAPTURED: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _input(event: InputEvent) -> void:
	if page!=Page.FIGHT or not is_visible_in_tree():
		if page==Page.PAUSE and event is InputEventKey and event.pressed and not event.echo and event.physical_keycode in [KEY_P,KEY_ESCAPE]:
			resume()
			get_viewport().set_input_as_handled()
		return
	# A finger arrives twice: as a touch and as an imitated mouse.
	if event is InputEventMouse and event.device==InputEvent.DEVICE_ID_EMULATION: return
	if event is InputEventScreenTouch:
		touch = true
		var at := _local(event.position)
		if event.pressed: _down(event.index,at)
		else: _up(event.index)
	elif event is InputEventScreenDrag: _drag(event.index,_local(event.position))
	elif event is InputEventMouseButton:
		if Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED:
			if event.button_index==MOUSE_BUTTON_LEFT:
				# A browser gives the mouse only right after a click.
				if event.pressed and not touch and _local(event.position).distance_to(buttons().pause[0])>40.0: _grab_mouse()
				elif event.pressed: _down(-1,_local(event.position))
				else: _up(-1)
			return
		if event.button_index==MOUSE_BUTTON_LEFT: keys["fire"] = event.pressed
		elif event.button_index==MOUSE_BUTTON_RIGHT: keys["aim"] = event.pressed
		elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]: _next_slot(1 if event.button_index==MOUSE_BUTTON_WHEEL_DOWN else -1)
	elif event is InputEventMouseMotion:
		if Input.mouse_mode==Input.MOUSE_MODE_CAPTURED: _look(event.relative,LOOK_SPEEDS[look_step]*0.6)
		elif fingers.has(-1): _drag(-1,_local(event.position))
	elif event is InputEventKey and not event.echo:
		var key: int = event.physical_keycode
		keys[key] = event.pressed
		if event.pressed:
			var what: String = {KEY_SPACE:"jump",KEY_R:"reload",KEY_F:"use",KEY_X:"power",KEY_E:"beam",KEY_V:"view",KEY_B:"build",KEY_P:"pause",KEY_ESCAPE:"pause"}.get(key,"")
			if key>=KEY_1 and key<=KEY_6: what = "slot%d" % (key-KEY_1)
			if what!="": act(what)
		get_viewport().set_input_as_handled()

func _next_slot(way: int) -> void:
	if build>=0:
		act("slot%d" % posmod(build+way,4))
		return
	for i in range(1,6):
		var n: int = posmod(fight.me.gun+way*i,6)
		if fight.me.has[n]:
			fight.want.gun = n
			return

func _local(at: Vector2) -> Vector2:
	return get_global_transform_with_canvas().affine_inverse()*at

func _down(finger: int, at: Vector2) -> void:
	last_at[finger] = at
	var list := buttons()
	var best := ""
	var near := INF
	for what in list:
		var far: float = at.distance_to(list[what][0])/float(list[what][1])
		if far<1.18 and far<near:
			near = far
			best = what
	if best!="":
		fingers[finger] = best
		if haptics and touch and best!="fire": Input.vibrate_handheld(12)
		if not best in ["fire","charge","down"]: act(best)
		return
	var row := slots()
	for i in row.size():
		if row[i].grow(4).has_point(at):
			fingers[finger] = ""
			act("slot%d" % i)
			return
	if at.x<size.x*0.45 and not _held("walk"):
		fingers[finger] = "walk"
		stick_from = at
		stick = Vector2.ZERO
	else: fingers[finger] = "look"

func _up(finger: int) -> void:
	if fingers.get(finger,"")=="walk": stick = Vector2.ZERO
	fingers.erase(finger)
	last_at.erase(finger)

func _drag(finger: int, at: Vector2) -> void:
	if not fingers.has(finger): return
	var by: Vector2 = at-(last_at.get(finger,at) as Vector2)
	last_at[finger] = at
	var what: String = fingers[finger]
	if what=="walk":
		var pull := at-stick_from
		if pull.length()>STICK_REACH*1.3:
			stick_from = at-pull.normalized()*STICK_REACH*1.3
			pull = at-stick_from
		stick = (pull/STICK_REACH).limit_length(1.0)
		if stick.length()<0.12: stick = Vector2.ZERO
	# A thumb on a button can still turn the view: hold fire and aim at once.
	elif what!="" and what!="pause": _look(by,LOOK_SPEEDS[look_step])

# ---------------------------------------------------------------- what happened
func _tell(text: String, time: float) -> void:
	notice = text
	notice_left = time

func _who(id: int) -> String:
	return say("You","Du") if id==0 else fight.men[id].name if id>0 else say("The zone","Die Zone")

func _take_events() -> void:
	var me = fight.me
	var list: Array = fight.events.duplicate()
	fight.events.clear()
	for event in list:
		picture.take(event)
		match event.kind:
			"shot":
				if event.by==0 or picture._near(event.p,45.0): sfx.play(["blade","pistol","rifle","shotgun","launcher","zap"][event.gun])
			"chip": if picture._near(event.p,12.0): sfx.play("metal" if event.what in [World.STEEL,World.SHEET,World.BARREL] else "wood" if event.what in [World.WOOD,World.TRUNK,World.CRATE,World.BUILT] else "hit")
			"break": if picture._near(Vector3(event.cell),25.0): sfx.play("crystal" if event.what in [World.WINDOW,World.WINDOW_LIT] else "kill")
			"fall": if (event.cells as Array).size()>10: sfx.play("impact_big")
			"boom": sfx.play("zap" if event.what==Fight.ENERGY else "explosive")
			"swing": if event.by==0: sfx.play("blade")
			"blow": if picture._near(event.p,20.0): sfx.play("shield" if event.guard else "impact_big" if event.strong else "hit")
			"crash": if picture._near(event.p,40.0): sfx.play("metal")
			"jump": sfx.play("dash",0)
			"fly": sfx.play("dash",1)
			"land": sfx.play("hit",0)
			"beam": if event.by==0 or picture._near(fight.men[event.by].pos,60.0): sfx.play("pulse")
			"power":
				sfx.play("evolve")
				_buzz(60)
			"empty": sfx.play("denied")
			"reload": sfx.play("magazine")
			"horn": if picture._near(event.p,30.0): sfx.play("horn")
			"back": if event.man==0: fight.want.pitch = 0.0
			"round":
				sfx.play("fight")
				_tell(say("Round %d","Runde %d") % fight.duel_round,2.0)
			"switch","door": sfx.play("tab")
			"build": sfx.play("build")
			"zone":
				sfx.play("wave")
				_tell(say("The zone is closing","Die Zone schließt sich"),2.5)
			"hit":
				if event.man==0 and not event.zone:
					hurt_flash = minf(1.0,hurt_flash+0.35)
					if event.by>=0:
						var to: Vector3 = fight.men[event.by].pos-me.pos
						hurt_from = atan2(-to.x,-to.z)
					sfx.play("shield" if event.guard else "hurt")
					_buzz(18)
				elif event.by==0 and event.man!=0:
					hit_mark = 0.18
					hit_head = event.head
					if numbers.size()<24:
						var last: Dictionary = numbers.back() if not numbers.is_empty() else {}
						if not last.is_empty() and last.man==event.man and last.left>0.75 and not event.head: last.much += event.much
						else: numbers.append({"p":event.p,"much":event.much,"left":0.9,"man":event.man,"big":event.head,"off":randf_range(-14,14)})
					if event.head: sfx.play("crit")
			"down":
				if fight.mode==Fight.DUEL:
					_tell(say("Round won","Runde gewonnen") if event.man!=0 else say("Round lost","Runde verloren"),2.0)
				feed.append({"text":say("%s  >  %s","%s  >  %s") % [_who(event.by),_who(event.man)],"left":5.0,"mine":event.by==0 or event.man==0})
				if feed.size()>4: feed.pop_front()
				if event.by==0 and event.man!=0:
					if fight.mode!=Fight.DUEL: _tell(say("%s is out","%s ist raus") % fight.men[event.man].name,1.8)
					sfx.play("elite_down")
					_buzz(40)
			"found":
				sfx.play("chest")
				var parts: PackedStringArray = []
				for got in event.got:
					match got[0]:
						"gun": parts.append(say(GUN_NAMES[got[1]][0],GUN_NAMES[got[1]][1]))
						"ammo": parts.append(say("ammo","Munition"))
						"heal": parts.append(say("repair","Reparatur"))
						"armor": parts.append(say("armour","Panzerung"))
				_tell(say("Found: ","Gefunden: ")+", ".join(parts),2.6)
			"end":
				_drop_fingers()
				_free_mouse()
				sfx.play("victory" if event.won else "defeat")
				_music("menu")
				_settle()
				_show_page(Page.END)

func _buzz(time: int) -> void:
	if haptics and touch: Input.vibrate_handheld(time)

func _age(delta: float) -> void:
	hit_mark = maxf(0.0,hit_mark-delta)
	hurt_flash = maxf(0.0,hurt_flash-delta*1.6)
	notice_left = maxf(0.0,notice_left-delta)
	for i in range(numbers.size()-1,-1,-1):
		numbers[i].left -= delta
		numbers[i].p += Vector3(0,delta*0.9,0)
		if numbers[i].left<=0.0: numbers.remove_at(i)
	for i in range(feed.size()-1,-1,-1):
		feed[i].left -= delta
		if feed[i].left<=0.0: feed.remove_at(i)

# ---------------------------------------------------------------- drawing
func _draw_map() -> void:
	var image := Image.create_empty(World.W,World.D,false,Image.FORMAT_RGB8)
	for z in World.D:
		for x in World.W:
			var y := World.H-1
			while y>0 and fight.world.cells[World.at(x,y,z)]==0: y -= 1
			var tone := Color(City3D.TONES[fight.world.cells[World.at(x,y,z)]])
			image.set_pixel(x,z,tone.darkened(0.25) if y<World.GROUND else tone.lightened(minf(0.45,(y-3)*0.018)))
	map_picture = ImageTexture.create_from_image(image)

func _text(at: Vector2, text: String, extent: int, tone: Color, align := HORIZONTAL_ALIGNMENT_LEFT, wide := -1.0) -> void:
	marks.draw_string_outline(font,at,text,align,wide,extent,6,Color(0,0,0,0.75*tone.a))
	marks.draw_string(font,at,text,align,wide,extent,tone)

func _bar(area: Rect2, part: float, tone: Color) -> void:
	marks.draw_rect(area.grow(2),Color(0,0,0,0.55))
	marks.draw_rect(Rect2(area.position,Vector2(area.size.x*clampf(part,0.0,1.0),area.size.y)),tone)

func _draw_marks() -> void:
	if fight.me==null or picture==null: return
	var me = fight.me
	var w := size.x
	var h := size.y
	if hurt_flash>0.0:
		for i in 6: marks.draw_rect(Rect2(Vector2.ONE*i*7,size-Vector2.ONE*i*14),Color(0.9,0.08,0.05,hurt_flash*0.30*(1.0-i/6.0)),false,8)
		var a: float = fight.want.yaw-hurt_from
		marks.draw_arc(size*0.5,96,a-PI*0.5-0.3,a-PI*0.5+0.3,12,Color(1.0,0.25,0.15,hurt_flash),7,true)
	if not fight.in_zone(me.pos): marks.draw_rect(Rect2(Vector2.ZERO,size),Color(0.15,0.35,1.0,0.16+0.05*sin(clock*5.0)))
	_draw_numbers()
	_draw_cross(size*0.5)
	# Map
	var place := Vector2(12,12)
	marks.draw_rect(Rect2(place-Vector2.ONE*3,Vector2.ONE*(MAP+6)),Color(0,0,0,0.6))
	marks.draw_texture_rect(map_picture,Rect2(place,Vector2.ONE*MAP),false)
	var k := MAP/World.W
	_map_ring(place,Vector2(fight.zone_at.x,fight.zone_at.z)*k,fight.zone_r*k,Color("#5aa0ff"),3.0)
	if fight.zone_step<Fight.ZONES.size(): _map_ring(place,Vector2(fight.zone_to.x,fight.zone_to.z)*k,float(Fight.ZONES[fight.zone_step][2])*k,Color.WHITE,1.5)
	for man in fight.men:
		if man.bot and man.alive and (man.shot_age<1.5 or man.team==0): marks.draw_circle(place+Vector2(man.pos.x,man.pos.z)*k,3.0,Color("#6fb6ff") if man.team==0 else Color("#ff5a3c"))
	var here := place+Vector2(me.pos.x,me.pos.z)*k
	var nose := Vector2(-sin(fight.want.yaw),-cos(fight.want.yaw))
	marks.draw_colored_polygon(PackedVector2Array([here+nose*9,here+nose.orthogonal()*5-nose*5,here-nose.orthogonal()*5-nose*5]),Color("#5ee6ff"))
	# Health, armour, energy
	var x := MAP+28
	var wide := clampf(w-x-190.0,110.0,280.0)
	_bar(Rect2(x,16,wide,18),me.hp/me.full,Color("#57c46a") if me.hp>35.0 else Color("#e0483a"))
	_text(Vector2(x+6,31),str(ceili(me.hp)),16,Color.WHITE)
	_bar(Rect2(x,41,wide,9),me.armor/100.0,Color("#a9b8c8"))
	_bar(Rect2(x,57,wide,14),me.energy/100.0,Color("#ffc83d") if me.power>0.0 or me.energy>=100.0 else Color("#3fb4ff"))
	_text(Vector2(x,96),say("Material %d","Material %d") % fight.material,18,Color("#f0d9a8"))
	if me.car>=0: _text(Vector2(x,122),"%d km/h" % roundi(absf(fight.cars[me.car].speed)*3.6*1.4),22,Color.WHITE)
	elif Fight.GUNS[me.gun][2]>0: _text(Vector2(x,122),(say("Reloading","Lädt nach") if me.reload>0.0 else "%d / %d" % [me.loaded[me.gun],me.spare[me.gun]]),24,Color.WHITE if me.loaded[me.gun]>0 else Color("#ff8a6a"))
	else: _text(Vector2(x,122),say(GUN_NAMES[me.gun][0],GUN_NAMES[me.gun][1]),20,Color.WHITE)
	# Who is left, zone
	var right := w-74.0
	if fight.mode in [Fight.TEAM,Fight.DUEL]:
		# Points of both sides at the top, the time below.
		_text(Vector2(right-120,34),"%d" % fight.points[0],28,Color("#6fb6ff"),HORIZONTAL_ALIGNMENT_RIGHT,58)
		_text(Vector2(right-62,34),":",28,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,14)
		_text(Vector2(right-46,34),"%d" % fight.points[1],28,Color("#ff7a62"),HORIZONTAL_ALIGNMENT_LEFT,58)
	elif fight.mode==Fight.LAST: _text(Vector2(right-120,32),say("%d left","Noch %d") % fight.alive_count(),22,Color.WHITE,HORIZONTAL_ALIGNMENT_RIGHT,120)
	if fight.mode==Fight.TEAM:
		var left := maxi(0,ceili(Fight.TEAM_TIME-fight.elapsed))
		_text(Vector2(right-120,84),"%d:%02d" % [left/60,left%60],18,Color("#9cc4ff"),HORIZONTAL_ALIGNMENT_RIGHT,120)
	elif fight.mode==Fight.DUEL: _text(Vector2(right-120,84),say("Round %d","Runde %d") % fight.duel_round,18,Color("#9cc4ff"),HORIZONTAL_ALIGNMENT_RIGHT,120)
	if not me.alive and fight.mode==Fight.TEAM: _text(Vector2(0,h*0.42),say("Back in %d","Zurück in %d") % ceili(me.back),30,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,w)
	if fight.mode in [Fight.LAST,Fight.TEAM]: _text(Vector2(right-120,58),say("K.o. %d","K.o. %d") % me.kills,18,Color("#e6bc69"),HORIZONTAL_ALIGNMENT_RIGHT,120)
	if fight.zone_step<Fight.ZONES.size(): _text(Vector2(right-120,84),say("Zone %d s","Zone %d s") % ceili(fight.zone_left()),18,Color("#ff9a6a") if fight.zone_closing() else Color("#9cc4ff"),HORIZONTAL_ALIGNMENT_RIGHT,120)
	for i in feed.size(): _text(Vector2(w-330,MAP+44+i*24),feed[i].text,16,Color(1.0,0.85,0.5,minf(1.0,feed[i].left)) if feed[i].mine else Color(0.85,0.9,1.0,minf(1.0,feed[i].left)*0.85),HORIZONTAL_ALIGNMENT_RIGHT,318)
	if me.combo>1 and me.combo_left>0.0 and me.gun==Fight.FISTS: _text(Vector2(0,h*0.36),say("%d HITS","%d TREFFER") % me.combo,34,Color("#ffd35a"),HORIZONTAL_ALIGNMENT_CENTER,w)
	if notice_left>0.0: _text(Vector2(0,h*0.27),notice,22,Color(1,1,1,minf(1.0,notice_left*2.0)),HORIZONTAL_ALIGNMENT_CENTER,w)
	if not touch and me.car<0 and fight.near_car()>=0: _text(Vector2(0,h*0.62),say("F: get in","F: einsteigen"),20,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,w)
	if fight.mode==Fight.DUEL and fight.men.size()>1:
		var other = fight.men[1]
		# On a wide screen between the own bars and the points, never on top of them.
		var from_x := x+wide+24.0
		var free := right-132.0-from_x
		var beside := _wide() and free>=150.0
		var broad := minf(free,420.0) if beside else minf(w*0.62,420.0)
		var start := from_x+(free-broad)*0.5 if beside else (w-broad)*0.5
		var top := 40.0 if beside else MAP+128.0
		_bar(Rect2(start,top,broad,16),other.hp/other.full,Color("#ff6a4a"))
		_text(Vector2(start,top-7),say("%s  (computer)","%s  (Computer)") % other.name,17,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,broad)
	if me.car<0: _draw_slots()
	var list := buttons()
	for what in list: _draw_button(what,list[what][0],list[what][1])
	if touch:
		var from := stick_from if _held("walk") else Vector2(112,h-140)
		var strong := 1.0 if _held("walk") else 0.45
		marks.draw_circle(from,STICK_REACH,Color(1,1,1,0.10*strong))
		marks.draw_arc(from,STICK_REACH,0,TAU,40,Color(1,1,1,0.45*strong),2.5,true)
		marks.draw_circle(from+stick*STICK_REACH,26,Color(1,1,1,0.45*strong))

func _map_ring(place: Vector2, middle: Vector2, r: float, tone: Color, thick: float) -> void:
	var area := Rect2(Vector2.ZERO,Vector2.ONE*MAP)
	var last := middle+Vector2(r,0)
	for i in range(1,49):
		var next := middle+Vector2.from_angle(TAU*i/48.0)*r
		if area.has_point(last) and area.has_point(next): marks.draw_line(place+last,place+next,tone,thick)
		last = next

func on_screen(p: Vector3) -> Vector2:
	return picture.eye.unproject_position(p)*size/Vector2(picture.size)

func _draw_numbers() -> void:
	for n in numbers:
		if picture.eye.is_position_behind(n.p): continue
		var at := on_screen(n.p)+Vector2(n.off-40,0)
		_text(at,str(ceili(n.much)),30 if n.big else 22,Color(1.0,0.35,0.2,minf(1.0,n.left*3.0)) if n.big else Color(1,1,1,minf(1.0,n.left*3.0)),HORIZONTAL_ALIGNMENT_CENTER,80)
	# A small arrow above everybody on your side.
	if fight.mode==Fight.TEAM:
		for man in fight.men:
			if man==fight.me or man.team!=0 or not man.alive: continue
			var above: Vector3 = man.pos+Vector3(0,2.2,0)
			if picture.eye.is_position_behind(above): continue
			var c := on_screen(above)
			# Far beside the picture the three corners fall together, and a triangle without an area is an error.
			if not Rect2(Vector2.ZERO,size).grow(20).has_point(c): continue
			marks.draw_colored_polygon(PackedVector2Array([c+Vector2(-8,-10),c+Vector2(8,-10),c]),Color("#6fb6ff"))
	# Health above fighters you hit a moment ago.
	for man in fight.men:
		if not man.bot or not man.alive or man.last_hit!=0 or man.hurt_time>3.0 or fight.mode==Fight.DUEL or man.car>=0: continue
		var top: Vector3 = man.pos+Vector3(0,2.1,0)
		if picture.eye.is_position_behind(top): continue
		_bar(Rect2(on_screen(top)-Vector2(32,0),Vector2(64,6)),man.hp/man.full,Color("#ff6a4a"))

func _draw_cross(c: Vector2) -> void:
	var me = fight.me
	if me.car>=0 or not me.alive: return
	var tone := Color(1,1,1,0.92)
	if me.gun==Fight.FISTS or build>=0: marks.draw_circle(c,3.5,tone)
	else:
		var g: Array = Fight.GUNS[me.gun]
		var spread: float = (g[4] if fight.want.aim else g[3])*(1.0+me.bloom*2.2)+(0.012 if me.speed_now>1.0 and not fight.want.aim else 0.0)
		var gap := 5.0+spread/deg_to_rad(picture.zoom)*size.y
		for way in [Vector2.UP,Vector2.DOWN,Vector2.LEFT,Vector2.RIGHT]:
			marks.draw_line(c+way*(gap-1),c+way*(gap+13),Color(0,0,0,0.55),5)
			marks.draw_line(c+way*gap,c+way*(gap+12),tone,2.5)
		marks.draw_circle(c,2.0,tone)
	if hit_mark>0.0:
		for way in [Vector2(1,1),Vector2(1,-1),Vector2(-1,1),Vector2(-1,-1)]: marks.draw_line(c+way*9,c+way*20,Color("#ff4a30") if hit_head else Color.WHITE,4)

func _draw_slots() -> void:
	var me = fight.me
	var row := slots()
	for i in row.size():
		var area := row[i]
		var on: bool = build==i if build>=0 else me.gun==i
		var there: bool = build>=0 or me.has[i]
		marks.draw_rect(area,Color(0.24,0.61,1.0,0.75) if on else Color(0.05,0.08,0.13,0.62))
		marks.draw_rect(area,Color(1,1,1,0.85 if on else 0.25),false,2)
		var tone := Color(1,1,1,1.0 if there else 0.22)
		if build>=0: _piece(i,area.get_center(),tone)
		else: _gun_mark(i,area.get_center(),tone)
	_text(Vector2(14,MAP+96),say(PIECE_NAMES[build][0],PIECE_NAMES[build][1]) if build>=0 else say(GUN_NAMES[me.gun][0],GUN_NAMES[me.gun][1]),16,Color("#c4d2e6"))

func _piece(i: int, c: Vector2, tone: Color) -> void:
	match i:
		Fight.WALL: for r in 3: marks.draw_rect(Rect2(c+Vector2(-18,-17+r*12),Vector2(36,10)),tone)
		Fight.RAMP: marks.draw_colored_polygon(PackedVector2Array([c+Vector2(-20,16),c+Vector2(20,16),c+Vector2(20,-16)]),tone)
		Fight.FLOOR: marks.draw_colored_polygon(PackedVector2Array([c+Vector2(-22,8),c+Vector2(0,-8),c+Vector2(22,8),c+Vector2(0,20)]),tone)
		Fight.BLOCK: marks.draw_rect(Rect2(c-Vector2(11,11),Vector2(22,22)),tone)

func _gun_mark(i: int, c: Vector2, tone: Color) -> void:
	match i:
		Fight.FISTS:
			marks.draw_rect(Rect2(c+Vector2(-13,-10),Vector2(26,17)),tone)
			for f in 3: marks.draw_line(c+Vector2(-6+f*7,-10),c+Vector2(-6+f*7,-1),Color(0,0,0,0.6),2)
			marks.draw_rect(Rect2(c+Vector2(-8,9),Vector2(16,8)),tone)
		Fight.PISTOL:
			marks.draw_rect(Rect2(c+Vector2(-14,-9),Vector2(28,8)),tone)
			marks.draw_rect(Rect2(c+Vector2(-13,-1),Vector2(9,14)),tone)
		Fight.RIFLE:
			marks.draw_rect(Rect2(c+Vector2(-24,-6),Vector2(34,8)),tone)
			marks.draw_rect(Rect2(c+Vector2(10,-4),Vector2(14,3)),tone)
			marks.draw_rect(Rect2(c+Vector2(-2,2),Vector2(7,13)),tone)
			marks.draw_rect(Rect2(c+Vector2(-13,2),Vector2(6,8)),tone)
		Fight.SHOTGUN:
			marks.draw_rect(Rect2(c+Vector2(-8,-6),Vector2(32,4)),tone)
			marks.draw_rect(Rect2(c+Vector2(-4,0),Vector2(18,5)),tone)
			marks.draw_colored_polygon(PackedVector2Array([c+Vector2(-8,-6),c+Vector2(-8,4),c+Vector2(-24,11),c+Vector2(-24,1)]),tone)
		Fight.ROCKET:
			marks.draw_rect(Rect2(c+Vector2(-22,-8),Vector2(34,12)),tone)
			marks.draw_colored_polygon(PackedVector2Array([c+Vector2(12,-10),c+Vector2(12,6),c+Vector2(25,-2)]),tone)
			marks.draw_rect(Rect2(c+Vector2(-6,4),Vector2(6,10)),tone)
		Fight.ENERGY:
			marks.draw_circle(c,8,tone)
			marks.draw_arc(c,15,0,TAU,24,tone,2.5,true)

func _draw_button(what: String, c: Vector2, r: float) -> void:
	var on := _held(what) or (what=="aim" and aiming) or (what=="build" and build>=0)
	var fill := Color(0.10,0.16,0.25,0.55)
	if what=="fire": fill = Color(0.72,0.20,0.14,0.62)
	elif what=="power": fill = Color(0.85,0.62,0.10,0.75)
	elif what=="beam" and fight.me.energy>=Fight.BEAM_COST: fill = Color(0.12,0.45,0.80,0.68)
	if on: fill = fill.lightened(0.35)
	marks.draw_circle(c,r,fill)
	marks.draw_arc(c,r,0,TAU,40,Color(1,1,1,0.9 if on else 0.5),2.5,true)
	var t := Color(1,1,1,0.95)
	var s := r/44.0
	match what:
		"pause": for x in [-9,3]: marks.draw_rect(Rect2(c+Vector2(x,-10),Vector2(6,20)),t)
		"view":
			marks.draw_arc(c+Vector2(0,7),17,PI*1.2,PI*1.8,16,t,3,true)
			marks.draw_arc(c+Vector2(0,-7),17,PI*0.2,PI*0.8,16,t,3,true)
			marks.draw_circle(c,5,t)
		"fire":
			if build>=0: _piece(build,c,t)
			else: _gun_mark(fight.me.gun,c,t)
		"jump":
			if fight.me.car>=0: _text(c+Vector2(-50,8),say("BRAKE","BREMSE"),20,t,HORIZONTAL_ALIGNMENT_CENTER,100)
			else: _arrow(c,Vector2.UP,s,t)
		"down": _arrow(c,Vector2.DOWN,s,t)
		"aim":
			marks.draw_arc(c,15*s,0,TAU,24,t,3,true)
			for way in [Vector2.UP,Vector2.DOWN,Vector2.LEFT,Vector2.RIGHT]: marks.draw_line(c+way*9*s,c+way*24*s,t,3)
		"charge": marks.draw_colored_polygon(PackedVector2Array([c+Vector2(0,-23)*s,c+Vector2(18,-15)*s,c+Vector2(16,6)*s,c+Vector2(0,23)*s,c+Vector2(-16,6)*s,c+Vector2(-18,-15)*s]),t)
		"beam":
			marks.draw_circle(c+Vector2(-13,0)*s,9*s,t)
			for y in [-7,0,7]: marks.draw_line(c+Vector2(-6,y)*s,c+Vector2(25,y)*s,t,4)
		"power": marks.draw_colored_polygon(PackedVector2Array([c+Vector2(6,-26)*s,c+Vector2(-15,4)*s,c+Vector2(-2,4)*s,c+Vector2(-6,26)*s,c+Vector2(15,-5)*s,c+Vector2(2,-5)*s]),t)
		"build":
			for y in 3:
				for x in 2: marks.draw_rect(Rect2(c+Vector2(-20+x*21+(5 if y==1 else 0)-(3 if y==1 else 0),-17+y*12)*s,Vector2(18,10)*s),t)
		"reload":
			marks.draw_arc(c,14,0.4,TAU-0.6,24,t,4,true)
			marks.draw_colored_polygon(PackedVector2Array([c+Vector2(20,-12),c+Vector2(18,4),c+Vector2(5,-5)]),t)
		"use":
			marks.draw_rect(Rect2(c+Vector2(-23,-3)*s,Vector2(46,13)*s),t)
			marks.draw_colored_polygon(PackedVector2Array([c+Vector2(-14,-3)*s,c+Vector2(-8,-14)*s,c+Vector2(9,-14)*s,c+Vector2(16,-3)*s]),t)
			for x in [-13,13]: marks.draw_circle(c+Vector2(x,11)*s,6*s,t)

func _arrow(c: Vector2, way: Vector2, s: float, tone: Color) -> void:
	var across := way.orthogonal()
	marks.draw_colored_polygon(PackedVector2Array([c+way*21*s,c+across*18*s,c-across*18*s]),tone)
	marks.draw_line(c+way*2*s,c-way*20*s,tone,11*s)
