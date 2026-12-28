extends Control
# Block City: loads the save, sets up sound and fonts, and shows the one screen of the game (ui/city_view.gd).
const Progress = preload("res://core/progress.gd")
const CityView = preload("res://ui/city_view.gd")
const Look = preload("res://ui/look.gd")
const Music = preload("res://core/music_player.gd")
const SafeArea = preload("res://core/safe_area.gd")
const WebAway = preload("res://core/web_away.gd")
const BACK_GAP := 250        # Android 16 reports one press of the back key twice
var data := {}
var view: Control
var safe_margin := Vector4.ZERO
var last_back := -BACK_GAP
var unsaved := false

func _ready() -> void:
	get_tree().set_quit_on_go_back(false)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	Look.fonts()
	data = Progress.load_state()
	_sound()
	var music := Music.new()
	# No sound output in the build checks: music still running at the end is reported as a leak by the engine.
	music.enabled = DisplayServer.get_name()!="headless"
	add_child(music)
	add_child(WebAway.new())
	view = CityView.new()
	view.data = data
	add_child(view)
	view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	view.changed.connect(save)
	view.volume_changed.connect(_volume)
	view.quit_wished.connect(_leave)
	get_window().size_changed.connect(_safe)
	var clock := Timer.new()
	clock.wait_time = 2.0
	clock.autostart = true
	clock.timeout.connect(_tick)
	add_child(clock)
	view.open()
	_safe()

# Tried again every two seconds when the storage was full or busy.
func _tick() -> void:
	_safe()
	if unsaved: save()

func save() -> void:
	unsaved = not Progress.save_state(data)

func _leave() -> void:
	if OS.has_feature("web"): return
	save()
	get_tree().quit()

func _notification(what: int) -> void:
	if view==null: return
	if what in [NOTIFICATION_APPLICATION_PAUSED,NOTIFICATION_WM_CLOSE_REQUEST]: save()
	elif what==NOTIFICATION_WM_GO_BACK_REQUEST:
		var now := Time.get_ticks_msec()
		if now-last_back>=BACK_GAP:
			last_back = now
			view.back_step()

func _safe() -> void:
	var margin := SafeArea.margin(get_window())
	if margin==safe_margin: return
	safe_margin = margin
	SafeArea.stretch(self,-margin)
	for node in get_tree().get_nodes_in_group(SafeArea.BEHIND):
		if node is Control and is_ancestor_of(node): SafeArea.stretch(node,margin)
	view._fit()

func _sound() -> void:
	for title in ["Music","SFX"]:
		if AudioServer.get_bus_index(title)>=0: continue
		AudioServer.add_bus()
		var index := AudioServer.bus_count-1
		AudioServer.set_bus_name(index,title)
		AudioServer.set_bus_send(index,"Master")
		if title=="SFX":
			var limiter := AudioEffectHardLimiter.new()
			limiter.ceiling_db = -1.0
			AudioServer.add_bus_effect(index,limiter)
	_volume()

func _volume() -> void:
	for pair in [["Music","music_volume"],["SFX","sound_volume"]]:
		var index := AudioServer.get_bus_index(pair[0])
		var much := clampf(float(data[pair[1]])/100.0,0.0,1.0)
		AudioServer.set_bus_mute(index,much<=0.001)
		AudioServer.set_bus_volume_db(index,linear_to_db(maxf(much,0.001)))
