extends Control
# Loading screen shown while the main scene and its art are loaded.
# It only reads the language from the save file; it never writes to it.
const BuildInfo = preload("res://core/build_info.gd")
const MAIN_SCENE := "res://main.tscn"
# Loaded one per frame, heaviest code first, so the bar shows real progress.
# Threaded loading is not used: compiling these scripts on a worker thread fails.
const STEPS := [
	"res://core/world_eater.gd", "res://core/tower_defense.gd", "res://core/progress_store.gd",
	"res://ui/world_eater_skin.gd", "res://ui/arcade_art.gd", "res://ui/tower_defense_view.gd",
	"res://ui/world_eater_view.gd", "res://core/online_client.gd", "res://ui/online_view.gd", "res://ui/localization.gd",
	"res://game/game_base.gd", "res://game/meta_ui.gd", "res://game/modes.gd", "res://main.gd", MAIN_SCENE,
]
const SAVE_PATH := "user://progress.json"
const BG := Color(0.055, 0.075, 0.12)
# Same picture as the Godot boot splash (art/boot_splash.png), without its sentence and the Godot logo,
# placed the same way (fit, centred), so the switch from the engine splash to this screen is seamless.
const BACKGROUND := "res://art/boot_background.webp"
const ART_SIZE := Vector2(900, 1600)
const TEXT_TOP := 0.755   # where the splash sentence sits, as a share of the picture height
const ACCENT := Color("#36c8ff")
const TIPS := [
	["Run upgrades only last for one run. Hero levels stay forever.", "Upgrades im Lauf gelten nur für diesen Lauf. Heldenstufen bleiben für immer."],
	["Surrounded? PULSE blasts everything nearby.", "Umzingelt? IMPULS sprengt alles in der Nähe."],
	["Tap DASH to ram straight through enemies.", "Tippe SPRINT, um Gegner zu rammen."],
	["Full energy? OVERDRIVE doubles your damage.", "Energie voll? OVERDRIVE verdoppelt deinen Schaden."],
	["Tower Defense: towers can be upgraded and sold.", "Tower Defense: Türme lassen sich aufwerten und verkaufen."],
	["The Weekly Boss has 3 rewards: 20%, 50% and the kill.", "Der Wochenboss hat 3 Belohnungen: 20 %, 50 % und den Sieg."],
	["Daily missions give Destroyer Pass XP.", "Tägliche Missionen geben Pass-XP."],
]
const TIP_TIME := 3.2

var update_check: Script = load("res://core/update_check.gd")
var sound_bank: Script = load("res://core/arcade_audio.gd")
var german := false
var bar: ProgressBar
var status: Label
var tip_label: Label
var art: TextureRect
var stage := "start"   # start » loading » starting » done
var shown := 0.0
var target := 0.0
var frames := 0
var tip_index := 0
var tip_clock := 0.0
var step := 0
var failed := ""
var packed: PackedScene
var main_node: Node

static func saved_language(path: String = SAVE_PATH) -> String:
	if not FileAccess.file_exists(path):
		# First start: the game will begin in the device language (core/progress_store.gd).
		return "de" if OS.get_locale_language().to_lower().begins_with("de") else "en"
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return "en"
	var json := JSON.new()
	if json.parse(file.get_as_text()) != OK:
		return "en"
	var parsed: Variant = json.data
	if parsed is Dictionary and str(parsed.get("language", "en")) == "de":
		return "de"
	return "en"

# Same body font as the game (Nunito, heavy). The heavy art atlases are not touched here.
func _install_fonts() -> void:
	var nunito: FontFile = load("res://ui/fonts/Nunito.ttf")
	if nunito == null:
		return
	var body := FontVariation.new()
	body.base_font = nunito
	body.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 900}
	var own := Theme.new()
	own.default_font = body
	theme = own

func say(en: String, de: String) -> String:
	return de if german else en

func _ready() -> void:
	get_tree().set_quit_on_go_back(false)
	_install_fonts()
	german = saved_language() == "de"
	tip_index = int(Time.get_ticks_msec() / 7) % TIPS.size()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var bg := ColorRect.new()
	bg.color = BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	art = TextureRect.new()
	art.name = "Art"
	art.texture = load(BACKGROUND)
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(art)
	var column := VBoxContainer.new()
	column.name = "Column"
	column.add_theme_constant_override("separation", 10)
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(column)
	bar = ProgressBar.new()
	bar.name = "Progress"
	bar.min_value = 0.0
	bar.max_value = 1.0
	bar.step = 0.0
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(0, 20)
	var back := StyleBoxFlat.new()
	back.bg_color = Color("#14243a")
	back.border_color = Color("#3a5578")
	back.set_border_width_all(2)
	back.set_corner_radius_all(8)
	var fill := StyleBoxFlat.new()
	fill.bg_color = ACCENT
	fill.set_corner_radius_all(8)
	bar.add_theme_stylebox_override("background", back)
	bar.add_theme_stylebox_override("fill", fill)
	column.add_child(bar)
	status = Label.new()
	status.name = "Status"
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status.add_theme_font_size_override("font_size", 22)
	status.add_theme_color_override("font_color", Color("#c4d4ea"))
	status.add_theme_color_override("font_outline_color", Color("#0a0f1a"))
	status.add_theme_constant_override("outline_size", 6)
	column.add_child(status)
	tip_label = Label.new()
	tip_label.name = "Tip"
	tip_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tip_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tip_label.add_theme_font_size_override("font_size", 24)
	tip_label.add_theme_color_override("font_color", Color("#e8f1ff"))
	tip_label.add_theme_color_override("font_outline_color", Color("#0a0f1a"))
	tip_label.add_theme_constant_override("outline_size", 8)
	tip_label.custom_minimum_size.y = 64
	column.add_child(tip_label)
	var version := Label.new()
	version.name = "Version"
	version.text = "v%s" % BuildInfo.VERSION
	version.add_theme_font_size_override("font_size", 14)
	version.add_theme_color_override("font_color", Color("#5f7896"))
	version.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 10)
	add_child(version)
	_show_tip()
	_set_status()
	resized.connect(_layout)
	_layout()

func _layout() -> void:
	var w := size.x
	var h := size.y
	if w <= 0.0 or h <= 0.0:
		return
	art.position = Vector2.ZERO
	art.size = size
	var picture := art_rect(size)
	var column: VBoxContainer = get_node("Column")
	var col_w := minf(minf(440.0, w - 48.0), picture.size.x * 0.8)
	column.position = Vector2((w - col_w) * 0.5, picture.position.y + picture.size.y * TEXT_TOP)
	column.size = Vector2(col_w, 0)

# The picture's place on screen: fitted and centred, exactly like the engine splash (stretch mode "keep").
static func art_rect(screen: Vector2) -> Rect2:
	var fit := minf(screen.x / ART_SIZE.x, screen.y / ART_SIZE.y)
	var shown_size := ART_SIZE * fit
	return Rect2((screen - shown_size) * 0.5, shown_size)

func _show_tip() -> void:
	var tip: Array = TIPS[tip_index % TIPS.size()]
	tip_label.text = tip[1] if german else tip[0]

func _set_status() -> void:
	if stage == "failed":
		return
	if stage == "starting" or stage == "done":
		status.text = say("Starting…", "Starte…")
	else:
		status.text = say("Loading… %d%%", "Lade… %d%%") % roundi(shown * 100.0)

func _process(delta: float) -> void:
	# Browser: a new build that is already downloaded starts now (the page reloads by itself).
	if stage in ["start","loading","sounds"] and update_check.switch_on_waiting_web_build():
		set_process(false)
		return
	frames += 1
	tip_clock += delta
	if tip_clock >= TIP_TIME:
		tip_clock = 0.0
		tip_index += 1
		_show_tip()
	match stage:
		"start":
			# Two frames so the screen is on display before any heavy work starts.
			if frames >= 2:
				stage = "loading"
		"loading":
			var res: Resource = load(STEPS[step])
			if res == null:
				_fail(STEPS[step])
				return
			step += 1
			target = 0.85 * float(step) / float(STEPS.size())
			if step >= STEPS.size():
				packed = res as PackedScene
				stage = "sounds"
		"sounds":
			# All effects, a few milliseconds per frame: no hitch at the first explosion.
			var until := Time.get_ticks_msec() + 12
			var more := true
			while more and Time.get_ticks_msec() < until:
				more = sound_bank.warm()
			if not more:
				stage = "starting"
				frames = 0
		"starting":
			# Draw "Starting…" once, then build the menu (its setup runs in one go).
			if frames >= 2:
				_start_main()
	shown = move_toward(shown, target, delta * 2.5)
	bar.value = shown
	_set_status()

func _fail(path: String) -> void:
	stage = "failed"
	failed = path
	printerr("Boot: could not load %s" % path)
	status.text = say("Loading failed. Please restart the game.", "Laden fehlgeschlagen. Bitte starte das Spiel neu.")
	status.add_theme_color_override("font_color", Color("#ff6b6b"))

func _start_main() -> void:
	stage = "done"
	main_node = packed.instantiate()
	var tree := get_tree()
	tree.root.add_child(main_node)
	tree.current_scene = main_node
	# Keep this screen on top for a short fade, without blocking input.
	tree.root.move_child(self, -1)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for child in get_children():
		if child is Control:
			(child as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	target = 1.0
	shown = 1.0
	bar.value = 1.0
	var fade := create_tween()
	fade.tween_property(self, "modulate:a", 0.0, 0.25)
	fade.tween_callback(queue_free)
