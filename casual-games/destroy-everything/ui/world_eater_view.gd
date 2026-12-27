extends Control

signal closed
signal round_ended
signal fullscreen_requested
signal workshop_requested
signal double_requested
signal tips_changed(mask: int)
signal classic_td_requested
const SafeArea = preload("res://core/safe_area.gd")
const Ads = preload("res://core/ads.gd")
const Rules = preload("res://core/world_eater.gd")
const Career = preload("res://core/eater_career.gd")
const ArenaLevels = preload("res://core/arena_levels.gd")
const StarRow = preload("res://ui/star_row.gd")
const SkillMeter = preload("res://ui/skill_meter.gd")
const Art = preload("res://ui/arcade_art.gd")
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const Look = preload("res://ui/cosmetic_art.gd")
# Worn looks (core/cosmetics.gd): pictures and colours only.
const Skills = preload("res://core/skills.gd")
const Hero = preload("res://core/hero_progress.gd")
const Power = preload("res://core/power.gd")
var drone_art: Texture2D
var look_mech := "mech_original"
var look_blast := "blast_original"
var look_beam := "beam_original"
var look_aura := "aura_original"
var look_shiny := false
const Sfx = preload("res://core/sfx_player.gd")
var run := Rules.new()
var props: Array[Texture2D] = []
var enemy_art: Texture2D
var boss_art: Texture2D
var player_art: Texture2D
var impact_art: Texture2D
var ground_art: Texture2D
const REGION_FLOORS = [preload("res://art/arena_v060/scrapyard_floor.svg"),preload("res://art/arena_v060/reactor_floor.svg"),preload("res://art/arena_v060/harbor_floor.svg"),preload("res://art/arena_v060/frost_floor.svg"),preload("res://art/arena_v062/magma_floor.svg"),preload("res://art/arena_v070/neon_floor.svg")]
const MAGMA_BOSS_ART = preload("res://art/arena_v062/magma_titan.svg")
const MAGMA_RELAY_ART = preload("res://art/arena_v062/cooling_relay.svg")
const MAGMA_TOWER_ART = preload("res://art/arena_v062/magma_tower.svg")
const NEON_BOSS_ART = preload("res://art/arena_v070/glitch_tyrant.svg")
const NEON_TOWER_ART = preload("res://art/arena_v070/neon_tower.svg")
const NEON_RELAY_ART = preload("res://art/arena_v070/neon_relay.svg")
# Neon City: picker index NEON_MODE, run region 5.
const NEON_MODE := 16
const REGION_NAMES_DE := ["Schrottplatz","Reaktorkomplex","Frachthafen","Frostgießerei","Magmaschmiede","Neon-Stadt"]
const FROST_WARDEN_ART = preload("res://art/arena_v060/frost_warden.svg")
const REPAIR_DRONE_ART = preload("res://art/arena_v060/repair_drone.svg")
const GUARD_ART = preload("res://art/expansion_v070/shield_guard.svg")
const MORTAR_ART = preload("res://art/expansion_v070/mortar_unit.svg")
const FROST_RELAY_ART = preload("res://art/arena_v060/frost_relay.svg")
const FROST_CRYSTAL_ART = preload("res://art/arena_v060/frost_crystal.svg")
const FROST_TOWER_ART = preload("res://art/arena_v060/frost_tower.svg")
const REGION_LIGHTS = [Color("#e9bf81"),Color("#69d5ff"),Color("#ffd098"),Color("#a3e6ff"),Color("#ff9a54"),Color("#ff4fd8")]
var vault_art: Texture2D
var hud: PanelContainer
var contract_label: Label
var reduced := false
var field: Control
var layout_margin: MarginContainer
var layout_column: VBoxContainer
var layout_choices: BoxContainer
var layout_title: Label
var status: Label
var stats: Label
var feedback: Label
var health: ProgressBar
var energy_bar: ProgressBar
var boss_bar: ProgressBar
var boss_title: Label
var boss_hud: PanelContainer
var hp_text: Label
var energy_text: Label
var minimap_art: Texture2D
var combo_art: Texture2D
var result_card: PanelContainer
var result_image: TextureRect
var result_headline: Label
var result_reward: Label
var result_dim: ColorRect
var result_score: Label
var result_best_badge: Label
# A grid (max 3 columns) instead of a flow: a flow reports one row per chip as its minimum
# height, which made the card look full and pushed the picture out on phones.
var result_chips: GridContainer
# Why the run ended and one concrete tip, so a loss always says what to try next.
var result_reason: Label
# Newly unlocked modes as small picture cards on the result card.
var result_unlocks: HBoxContainer
var action_box: BoxContainer
var result_level: VBoxContainer
const RouteMap = preload("res://ui/route_map.gd")
var route_map: RouteMap
var result_new_best := false
var enemy_variants: Array[Texture2D] = []
var shake := 0.0
var damage_flash := 0.0
var pulse_button: Button
var dash_button: Button
var overdrive_button: Button
var skill_row: HBoxContainer
var skill_corner: GridContainer
var pause_look: Button
var overdrive_key := false
var form_art: Array[Texture2D] = []
var dash_key := false
var pulse_key := false
var building_art: Array[Texture2D] = []
var debris: Array[Dictionary] = []
var fx_rng := RandomNumberGenerator.new()
var start_button: Button
var workshop_button: Button
var double_button: Button
var workshop_levels: Array = [0,0,0,0,0]
# Game feel: brief hit-stop on heavy kills, slow-motion outro after a boss win, haptics.
var hitstop_left := 0.0
var outro_left := -1.0
# Boss moments: red alarm when the boss arrives, white burst where it falls.
var boss_alarm := 0.0
var boss_burst := 0.0
var boss_burst_at := Vector2.ZERO
var boss_last_pos := Vector2.ZERO
var boss_was_alive := false
# Combo milestones (x10/x25/x50/x100) and evolutions get a big callout / shockwave.
const COMBO_MILESTONES := [10,25,50,100]
var seen_combo := 0
var callout_text := ""
var callout_left := 0.0
var callout_color := Color.WHITE
var evo_wave := 0.0
var haptics := true
# Coaching for the first runs: short contextual hints and a glow on the relevant button.
var coaching := false
var endless_best := 0
var daily_best := 0
var daily_score := 0
var daily_day := 0
var endless_score := 0
var paused_run := false
var coach_step := -1
# First-run tutorial card: big, numbered, pops in on every new step, points at the button to press.
var coach_text := ""
var coach_since := 0.0
var coach_overdrive := false
var coach_pop := 0.0
# One-time tips for systems beyond the basics. Bit per tip, stored in the save.
var tips_seen := 0
const TIP_CHAIN := 0
const TIP_BLITZ := 1
const TIP_ROUTE := 2
const TIP_MUTATOR := 3
const TIP_DANGER := 4
const TIP_ABILITY := 5
var choice_box: VBoxContainer
# In-run choices (upgrades, revive) float centred over the dimmed arena; between sectors the same
# box sits in the column under the map so the extract button stays reachable.
var choice_overlay: Control
var choice_panel: PanelContainer
var choice_panel_col: VBoxContainer
var choice_hint: Label
var card_tags: Array[Label] = []
var choice_home: Container
var choice_home_index := 0
var pulse_meter
var dash_meter
var overdrive_meter
var pulse_full := 1.0
var dash_full := 1.0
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
# The run drawn in 3D (ui/arena_3d.gd). Only the picture and the steering differ, never the rules.
const Arena3D = preload("res://ui/arena_3d.gd")
# The 3D arena is a mode of its own: entered from the menu, with its own steering. Everything else is flat.
signal no_3d
signal look_speed_changed(step: int)
var arena_3d: Arena3D
var arena_3d_delta := 0.0
var german := false
var region_picker: OptionButton
var mode_sheet: PanelContainer
var mode_cards: Dictionary = {}
var pause_card: PanelContainer
var pause_info: Label
var pause_resume: Button
var pause_title: Label
var pause_hint: Label
var pause_leave: Button
var magma_boss_art: Texture2D = MAGMA_BOSS_ART
var neon_boss_art: Texture2D = NEON_BOSS_ART
var neon_props: Array[Texture2D] = []
var frost_warden_art: Texture2D = FROST_WARDEN_ART
var guard_art: Texture2D = GUARD_ART
var mortar_art: Texture2D = MORTAR_ART
var overlord_art: Texture2D
var new_enemy_art: Dictionary = {}
var loadout_picker: OptionButton
var kit_preview: PanelContainer
# HP/energy only matter during a run; hidden on the start screen to keep it short.
var meter_row: HBoxContainer
var kit_picture: TextureRect
var kit_description: Label
const KIT_KEYS = ["scout","bulwark","engineer","demolisher","reactor","phantom"]
const KIT_ART = [preload("res://art/kits_v076/scout.svg"),preload("res://art/kits_v076/bulwark.svg"),preload("res://art/kits_v076/engineer.svg"),preload("res://art/kits_v076/demolisher.svg"),preload("res://art/kits_v076/reactor.svg"),preload("res://art/kits_v076/phantom.svg")]
const KIT_COLORS = [Color("#82e9ca"),Color("#69cfff"),Color("#e6bd77"),Color("#91e4aa"),Color("#ff9f69"),Color("#bba4ff"),Color("#e59ee9")]
var expert_toggle: CheckButton
var danger_button: Button
var danger_level := 0
var career: Dictionary = Career.defaults()
# Arena stages (core/arena_levels.gd): chosen before a run, stars after it.
var arena_levels: Dictionary = ArenaLevels.defaults()
var stage_pick := 1
var stage_row: HBoxContainer
var stage_label: Label
var stage_power: Label
var stage_stars: Control
var stage_prev: Button
var stage_next: Button
var result_stars: Control
var next_stage_button: Button
var classic_td_button: Button
var result_stage: Dictionary = {}
var expedition_best := 0
var expedition_wins := 0
var grand_best := 0
var grand_wins := 0
var hunt_best := 0
var hero_state: Dictionary = {}
var hunt_wins := 0
var dungeon_best := 0
var dungeon_wins := 0
var dungeon_floors := 0
var weekly_state: Dictionary = {"week":-1,"best":0,"tiers":0}
# The save (set by the game) to decide what a new player already unlocked.
var progress: Dictionary = {}
const Unlocks = preload("res://core/unlocks.gd")
var survival_best := 0
var survival_wins := 0
var survival_boss_best := 0
var defense_best := 0
var defense_wins := 0
var defense_wave_best := 0
var defense_endless_best := 0
# Local duel (2 players, one device): same arena and seed, one after the other, higher score wins.
const DUEL_MODE := 15
const DUEL_ARENAS := [0,1,2,4,5,16]
var duel_turn := 0
var duel_seed := 0
var duel_arena := 0
var duel_scores: Array[int] = [0,0]
# Both players get the setup from the start of the duel (player 1's rewards must not help player 2).
var duel_career: Dictionary = {}
var duel_hero: Dictionary = {}
var choice_heading: Label
var reactor_art: Texture2D
var harbor_art: Texture2D
var cargo_art: Texture2D
var harbor_buildings: Array[Texture2D] = []
var reactor_buildings: Array[Texture2D] = []
var sound_on := true:
	set(on):
		sound_on = on
		if sfx!=null:
			sfx.enabled = on
var sfx: Node
var hud_refresh_left := 0.0
const HUD_INTERVAL := 1.0/15.0
var visible_world := Rect2()
var fx_art: Dictionary = {}
var victory_art: Texture2D
var defeat_art: Texture2D
var run_frames: Array[Texture2D] = []
var dash_frames: Array[Texture2D] = []
var blast_frames: Array[Texture2D] = []
var reactor_props: Array[Texture2D] = []
var harbor_props: Array[Texture2D] = []
var joystick_base: Texture2D
var joystick_knob: Texture2D
var repair_art: Texture2D
var vent_art: Texture2D
var loot_core_art: Texture2D
var player_moving := false
var player_facing := 1.0
# Presentation-only state. It never advances or modifies the combat model.
const MAX_SCARS = 32
const MAX_SMOKE = 18
var scars: Array[Dictionary] = []
var smoke_puffs: Array[Dictionary] = []
var floor_details: Array[Dictionary] = []
var intro_left := 0.0
var intro_title := ""
var intro_subtitle := ""
var seen_boss := false
var seen_phase := 1
var seen_form := 0
var intro_art: Texture2D
var light_texture: Texture2D
var vignette_texture: Texture2D

func say(en: String, de: String) -> String:
	return de if german else en

func _ready() -> void:
	var bg := ColorRect.new()
	bg.color = Color("#101d2c")
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.add_to_group(SafeArea.BEHIND)
	# Camera behind the mech: the arena fills the whole screen, the displays lie on top of it.
	wide_picture = TextureRect.new()
	wide_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wide_picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wide_picture.draw.connect(_draw_wide)
	wide_picture.hide()
	add_child(wide_picture)
	wide_picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	wide_picture.add_to_group(SafeArea.BEHIND)
	var margin := MarginContainer.new()
	layout_margin = margin
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for edge in ["left","right","top","bottom"]:
		margin.add_theme_constant_override("margin_" + edge,12)
	var col := VBoxContainer.new()
	layout_column = col
	col.add_theme_constant_override("separation",7)
	margin.add_child(col)
	var header := HBoxContainer.new()
	col.add_child(header)
	var title := _label("WORLD EATER",30)
	AtlasSkin.display(title)
	layout_title = title
	title.autowrap_mode = TextServer.AUTOWRAP_OFF
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.add_theme_color_override("font_color",Color("#ffe09b"))
	header.add_child(title)
	var back := _button("MENU",Color("#7192b5"))
	header.add_child(back)
	back.pressed.connect(_menu_pressed)
	AtlasSkin.icon(back,"nav_home",32)
	var fullscreen := _button("",Color("#65bdf4"))
	fullscreen.icon = Art.fullscreen_icon()
	fullscreen.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	fullscreen.custom_minimum_size = Vector2(64,54)
	fullscreen.tooltip_text = "Fullscreen / window"
	fullscreen.pressed.connect(func(): fullscreen_requested.emit())
	header.add_child(fullscreen)
	fullscreen.visible = not OS.has_feature("mobile")
	region_picker = OptionButton.new()
	region_picker.custom_minimum_size.y = 60
	region_picker.add_theme_font_size_override("font_size",20)
	region_picker.size_flags_stretch_ratio = 1.35
	region_picker.get_popup().add_theme_font_size_override("font_size",24)
	region_picker.add_item("Scrapyard")
	region_picker.add_item("Reactor Complex")
	region_picker.add_item("Cargo Harbor")
	region_picker.add_item("Adventure • world map")
	region_picker.add_item("Frost Foundry")
	region_picker.add_item("Magma Forge")
	region_picker.add_item("Grand Expedition • 5 arenas")
	region_picker.add_item("Survival • 180s")
	region_picker.add_item("Endless • grow forever")
	region_picker.add_item("Daily Endless")
	region_picker.add_item("Boss Hunt • 5 bosses")
	region_picker.add_item("Dungeon • 5 floors")
	region_picker.add_item("Weekly Boss")
	region_picker.add_item("Defense • 5 waves")
	region_picker.add_item("Endless Defense")
	region_picker.add_item("Duel • 2 players")
	region_picker.add_item("Neon City")
	region_picker.item_selected.connect(_preview_region)
	# Tapping the picker opens the illustrated mode sheet instead of a plain list.
	region_picker.get_popup().about_to_popup.connect(_open_mode_sheet)
	var selection_row := HBoxContainer.new()
	selection_row.add_theme_constant_override("separation",8)
	col.add_child(selection_row)
	region_picker.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	region_picker.clip_text = true
	region_picker.fit_to_longest_item = false
	selection_row.add_child(region_picker)
	loadout_picker = OptionButton.new()
	loadout_picker.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	loadout_picker.custom_minimum_size.y = 60
	loadout_picker.clip_text = true
	loadout_picker.fit_to_longest_item = false
	loadout_picker.add_theme_font_size_override("font_size",20)
	loadout_picker.get_popup().add_theme_font_size_override("font_size",22)
	loadout_picker.item_selected.connect(_preview_loadout)
	selection_row.add_child(loadout_picker)
	stage_row = HBoxContainer.new()
	stage_row.add_theme_constant_override("separation",8)
	stage_row.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_child(stage_row)
	stage_prev = _button("«",Color("#34506e"))
	stage_prev.custom_minimum_size = Vector2(64,52)
	stage_prev.pressed.connect(_step_stage.bind(-1))
	stage_row.add_child(stage_prev)
	# Name, stars and power flow: beside each other where there is room, otherwise in two lines.
	var stage_box := HFlowContainer.new()
	stage_box.alignment = FlowContainer.ALIGNMENT_CENTER
	stage_box.add_theme_constant_override("h_separation",12)
	stage_box.add_theme_constant_override("v_separation",0)
	stage_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	stage_box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	stage_row.add_child(stage_box)
	stage_label = _label("",20)
	stage_stars = StarRow.new(22.0)
	stage_stars.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	stage_power = _label("",TEXT_MIN)
	for part in [stage_label,stage_stars,stage_power]:
		stage_box.add_child(part)
		if part is Label:
			part.autowrap_mode = TextServer.AUTOWRAP_OFF
	stage_next = _button("»",Color("#34506e"))
	stage_next.custom_minimum_size = Vector2(64,52)
	stage_next.pressed.connect(_step_stage.bind(1))
	stage_row.add_child(stage_next)
	region_picker.visibility_changed.connect(_refresh_stage_row)
	# Defense here is the free-roam variant; the classic road-and-build-spot game has its own
	# screen. The link takes the stage row's place (Defense has no stages).
	classic_td_button = _button("",Color("#34506e"))
	classic_td_button.custom_minimum_size.y = 44
	classic_td_button.add_theme_font_size_override("font_size",16)
	classic_td_button.pressed.connect(func() -> void: classic_td_requested.emit())
	classic_td_button.hide()
	col.add_child(classic_td_button)
	kit_preview = PanelContainer.new()
	kit_preview.add_theme_stylebox_override("panel",Art.panel(Color("#142337"),Color("#59778e"),12))
	col.add_child(kit_preview)
	var kit_row := HBoxContainer.new()
	kit_preview.add_child(kit_row)
	kit_picture = TextureRect.new()
	kit_picture.custom_minimum_size = Vector2(70,68)
	kit_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	kit_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	kit_row.add_child(kit_picture)
	kit_description = _label("",16)
	kit_description.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kit_description.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	kit_row.add_child(kit_description)
	loadout_picker.visibility_changed.connect(_sync_kit_preview)
	expert_toggle = CheckButton.new()
	expert_toggle.custom_minimum_size.y = 54
	expert_toggle.add_theme_font_size_override("font_size",22)
	# Long danger texts (German) must wrap instead of widening the whole view past the screen.
	expert_toggle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	expert_toggle.toggled.connect(func(_value: bool): _refresh_mastery_preview(); _refresh_danger(); _refresh_stage_power())
	col.add_child(expert_toggle)
	danger_button = _button("",Color("#8a2b3a"))
	danger_button.pressed.connect(_cycle_danger)
	danger_button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	danger_button.hide()
	col.add_child(danger_button)
	_refresh_loadouts()
	hud = PanelContainer.new()
	hud.add_theme_stylebox_override("panel",AtlasSkin.card(Color("#121b2e"),Color("#2a3a5c"),18))
	col.add_child(hud)
	var hud_col := VBoxContainer.new()
	hud_col.add_theme_constant_override("separation",2)
	hud.add_child(hud_col)
	status = _label("",36)
	AtlasSkin.display(status)
	hud_col.add_child(status)
	stats = _label("",17)
	stats.add_theme_color_override("font_color",Color("#ffb52e"))
	hud_col.add_child(stats)
	contract_label = _label("",16)
	contract_label.add_theme_color_override("font_color",Color("#ffd78a"))
	hud_col.add_child(contract_label)
	meter_row = HBoxContainer.new()
	meter_row.add_theme_constant_override("separation",10)
	hud_col.add_child(meter_row)
	var hp_column := VBoxContainer.new()
	hp_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	meter_row.add_child(hp_column)
	hp_text = _label("",14)
	hp_column.add_child(hp_text)
	health = ProgressBar.new()
	health.max_value = 100
	health.show_percentage = false
	health.custom_minimum_size.y = 18
	health.add_theme_stylebox_override("background",Art.panel(Color("#542b36"),Color("#7e4c59"),5))
	health.add_theme_stylebox_override("fill",AtlasSkin.bar_fill("hp_fill",Art.panel(Color("#63d6a0"),Color("#a8f3c1"),5)))
	hp_column.add_child(health)
	var energy_column := VBoxContainer.new()
	energy_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	meter_row.add_child(energy_column)
	energy_text = _label("",14)
	energy_column.add_child(energy_text)
	energy_bar = ProgressBar.new()
	energy_bar.max_value = 100
	energy_bar.show_percentage = false
	energy_bar.custom_minimum_size.y = 18
	energy_bar.add_theme_stylebox_override("background",Art.panel(Color("#1b2944"),Color("#635982"),4))
	energy_bar.add_theme_stylebox_override("fill",AtlasSkin.bar_fill("energy_fill",Art.panel(Color("#ab83ec"),Color("#e4c1ff"),4)))
	energy_column.add_child(energy_bar)
	boss_title = _label("",16)
	boss_title.add_theme_color_override("font_color",Color("#ffb56f"))
	boss_bar = ProgressBar.new()
	boss_bar.max_value = 850.0
	boss_bar.show_percentage = false
	boss_bar.custom_minimum_size.y = 12
	boss_bar.add_theme_stylebox_override("background",Art.panel(Color("#422632"),Color("#79434b"),5))
	boss_bar.add_theme_stylebox_override("fill",AtlasSkin.bar_fill("boss_fill",Art.panel(Color("#e67b47"),Color("#ffd387"),5)))
	boss_title.hide()
	boss_bar.hide()
	field = Control.new()
	field.size_flags_vertical = Control.SIZE_EXPAND_FILL
	field.custom_minimum_size = Vector2(260,200)
	field.clip_contents = true
	field.mouse_filter = Control.MOUSE_FILTER_STOP
	col.add_child(field)
	field.draw.connect(_draw_field)
	field.gui_input.connect(_field_input)
	field.resized.connect(field.queue_redraw)
	field.resized.connect(func() -> void: _fit_result_card.call_deferred())
	# Overlay the boss HUD without resizing the arena or intercepting touch input.
	boss_hud = PanelContainer.new()
	boss_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	boss_hud.add_theme_stylebox_override("panel",Art.panel(Color(0.08,0.12,0.2,0.93),Color("#b95a47"),10))
	field.add_child(boss_hud)
	boss_hud.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	boss_hud.offset_left = 8
	boss_hud.offset_right = -134
	boss_hud.offset_top = 8
	var boss_col := VBoxContainer.new()
	boss_col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	boss_hud.add_child(boss_col)
	boss_title.add_theme_font_size_override("font_size",TEXT_MIN)
	boss_title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	boss_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	boss_col.add_child(boss_title)
	boss_col.add_child(boss_bar)
	boss_hud.hide()
	pause_card = PanelContainer.new()
	pause_card.add_theme_stylebox_override("panel",AtlasSkin.card(Color(0.05,0.08,0.15,0.97),Color("#3d9bff"),22))
	field.add_child(pause_card)
	pause_card.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	pause_card.offset_left = -170
	pause_card.offset_right = 170
	pause_card.offset_top = -150
	pause_card.offset_bottom = 150
	var pause_col := VBoxContainer.new()
	pause_col.add_theme_constant_override("separation",12)
	pause_card.add_child(pause_col)
	pause_title = Label.new()
	pause_title.text = say("PAUSED","PAUSE")
	pause_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pause_title.add_theme_font_size_override("font_size",34)
	pause_title.add_theme_color_override("font_color",Color("#ffe09b"))
	AtlasSkin.display(pause_title)
	pause_col.add_child(pause_title)
	pause_info = Label.new()
	pause_info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pause_info.add_theme_font_size_override("font_size",18)
	pause_col.add_child(pause_info)
	pause_resume = _button(say("RESUME","WEITER"),Color("#3fd174"))
	pause_resume.custom_minimum_size.y = 70
	pause_resume.pressed.connect(_start)
	pause_col.add_child(pause_resume)
	pause_look = _button("",Color("#34506e"))
	pause_look.custom_minimum_size.y = 56
	pause_look.pressed.connect(func() -> void:
		set_look_speed((look_step+1)%3)
		look_speed_changed.emit(look_step))
	pause_look.hide()
	pause_col.add_child(pause_look)
	pause_leave = _button(say("LEAVE RUN","RUNDE VERLASSEN"),Color("#ff5d62"))
	pause_leave.custom_minimum_size.y = 56
	pause_leave.pressed.connect(_leave)
	pause_col.add_child(pause_leave)
	pause_hint = Label.new()
	pause_hint.text = say("Leaving ends the run without rewards.","Verlassen beendet die Runde ohne Belohnung.")
	pause_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pause_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	pause_hint.add_theme_font_size_override("font_size",TEXT_MIN)
	pause_hint.add_theme_color_override("font_color",Color("#9fb0cf"))
	pause_col.add_child(pause_hint)
	pause_card.hide()
	result_dim = ColorRect.new()
	result_dim.color = Color(0.02,0.04,0.08,0.62)
	result_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	field.add_child(result_dim)
	result_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	result_dim.hide()
	result_card = PanelContainer.new()
	result_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_card.add_theme_stylebox_override("panel",AtlasSkin.card(Color(0.05,0.08,0.15,0.97),Color("#d5aa64"),24))
	field.add_child(result_card)
	result_card.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	result_card.offset_left = -280
	result_card.offset_right = 280
	result_card.offset_top = -205
	result_card.offset_bottom = 175
	var result_col := VBoxContainer.new()
	result_col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_col.add_theme_constant_override("separation",8)
	result_card.add_child(result_col)
	result_image = TextureRect.new()
	result_image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	result_image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	result_image.custom_minimum_size = Vector2(300,96)
	result_image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_col.add_child(result_image)
	result_headline = _label("",32)
	result_headline.mouse_filter = Control.MOUSE_FILTER_IGNORE
	AtlasSkin.display(result_headline)
	result_col.add_child(result_headline)
	result_stars = StarRow.new(40.0)
	result_stars.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	result_stars.hide()
	result_col.add_child(result_stars)
	result_reason = _label("",16)
	result_reason.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_reason.add_theme_color_override("font_color",Color("#d5e2f2"))
	result_col.add_child(result_reason)
	result_score = _label("0",52)
	result_score.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_score.add_theme_color_override("font_color",Color("#fff6df"))
	AtlasSkin.display(result_score)
	result_col.add_child(result_score)
	result_best_badge = _label(say("NEW BEST!","NEUER REKORD!"),22)
	result_best_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_best_badge.add_theme_color_override("font_color",Color("#ffb52e"))
	AtlasSkin.display(result_best_badge)
	result_best_badge.hide()
	result_col.add_child(result_best_badge)
	result_chips = GridContainer.new()
	result_chips.columns = 3
	result_chips.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	result_chips.add_theme_constant_override("h_separation",10)
	result_chips.add_theme_constant_override("v_separation",8)
	result_chips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_col.add_child(result_chips)
	result_level = VBoxContainer.new()
	result_level.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_level.add_theme_constant_override("separation",4)
	result_level.hide()
	result_col.add_child(result_level)
	result_unlocks = HBoxContainer.new()
	result_unlocks.alignment = BoxContainer.ALIGNMENT_CENTER
	result_unlocks.add_theme_constant_override("separation",6)
	result_unlocks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_col.add_child(result_unlocks)
	result_reward = _label("",17)
	result_reward.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_reward.add_theme_color_override("font_color",Color("#b9c6e0"))
	result_col.add_child(result_reward)
	_hide_result_card()
	# The result gets the room of the panel above the arena; the card says everything itself.
	result_card.visibility_changed.connect(func() -> void: hud.visible = not result_card.visible)
	route_map = RouteMap.new()
	route_map.hide()
	col.add_child(route_map)
	choice_box = VBoxContainer.new()
	choice_box.size_flags_vertical = Control.SIZE_SHRINK_END
	col.add_child(choice_box)
	choice_heading = _label("UPGRADE",26)
	AtlasSkin.display(choice_heading)
	choice_box.add_child(choice_heading)
	layout_choices = BoxContainer.new()
	layout_choices.vertical = true
	layout_choices.add_theme_constant_override("separation",8)
	choice_box.add_child(layout_choices)
	for i in range(3):
		var b := _button("",Color("#bf98f0"))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size.y = 108
		b.pressed.connect(_choose.bind(i))
		layout_choices.add_child(b)
		choice_buttons.append(b)
		# Small category badge in the card's top-left corner (weapon, stats, skill, fusion).
		var tag := Label.new()
		tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tag.add_theme_font_size_override("font_size",TEXT_MIN)
		tag.add_theme_color_override("font_color",Color("#fff6df"))
		tag.add_theme_color_override("font_outline_color",Color(0,0,0,0.7))
		tag.add_theme_constant_override("outline_size",4)
		# Top right: the picture sits on the left and used to be covered by the badge.
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		b.add_child(tag)
		tag.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
		tag.offset_right = -14
		tag.offset_top = 3
		card_tags.append(tag)
	choice_box.hide()
	choice_home = col
	choice_home_index = choice_box.get_index()
	choice_box.visibility_changed.connect(func() -> void:
		if not choice_box.visible:
			route_map.hide()
			if is_instance_valid(choice_overlay):
				choice_overlay.hide())
	feedback = _label("",19)
	col.add_child(feedback)
	pulse_button = _button("PULSE",Color("#6ccce9"))
	pulse_button.custom_minimum_size.y = 84
	pulse_button.pressed.connect(_pulse)
	var actions := HBoxContainer.new()
	skill_row = actions
	col.add_child(actions)
	# The corner of the 3D arena: overdrive above, impulse and dash below.
	skill_corner = GridContainer.new()
	skill_corner.columns = 2
	skill_corner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	field.add_child(skill_corner)
	var gap := Control.new()
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	skill_corner.add_child(gap)
	skill_corner.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT,Control.PRESET_MODE_MINSIZE,8)
	skill_corner.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	skill_corner.grow_vertical = Control.GROW_DIRECTION_BEGIN
	skill_corner.hide()
	pulse_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	actions.add_child(pulse_button)
	dash_button = _button("DASH",Color("#e9ad58"))
	dash_button.custom_minimum_size.y = 84
	dash_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dash_button.pressed.connect(_dash)
	actions.add_child(dash_button)
	overdrive_button = _button("OVERDRIVE",Color("#cf8df7"))
	overdrive_button.custom_minimum_size.y = 84
	overdrive_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	overdrive_button.add_theme_font_size_override("font_size",20)
	overdrive_button.pressed.connect(_overdrive)
	actions.add_child(overdrive_button)
	pulse_meter = SkillMeter.new(Color("#9fe8ff"))
	dash_meter = SkillMeter.new(Color("#ffd08a"))
	overdrive_meter = SkillMeter.new(Color("#e9c2ff"))
	for pair in [[pulse_button,pulse_meter],[dash_button,dash_meter],[overdrive_button,overdrive_meter]]:
		pair[0].add_child(pair[1])
		pair[1].set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# Below each other on an upright phone, beside each other where the screen is wide and low.
	action_box = BoxContainer.new()
	action_box.vertical = true
	col.add_child(action_box)
	next_stage_button = _button("",Color("#7ad59f"))
	next_stage_button.custom_minimum_size.y = 76
	next_stage_button.pressed.connect(_play_next_stage)
	next_stage_button.hide()
	next_stage_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	action_box.add_child(next_stage_button)
	start_button = _button("START",Color("#7ad59f"))
	start_button.custom_minimum_size.y = 76
	start_button.pressed.connect(_start)
	start_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	action_box.add_child(start_button)
	double_button = _button("",Color("#ffb52e"))
	double_button.custom_minimum_size.y = 64
	double_button.pressed.connect(_double_reward)
	double_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	action_box.add_child(double_button)
	double_button.hide()
	workshop_button = _button("",Color("#2f3f60"))
	workshop_button.custom_minimum_size.y = 60
	workshop_button.pressed.connect(func() -> void: workshop_requested.emit())
	workshop_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	action_box.add_child(workshop_button)
	_build_choice_overlay()
	_build_landmarks()
	_build_forms()
	_build_enemies()
	_build_reactor_art()
	_build_harbor_art()
	_apply_asset_kit()
	_preview_loadout(loadout_picker.selected)
	_build_lighting()
	sfx = Sfx.new()
	sfx.enabled = sound_on
	add_child(sfx)
	# Sounds are synthesised in code. Building all of them here held the loading screen for a
	# noticeable time on phones; now they are built one per frame after start, or on first use.
	resized.connect(_responsive_layout)
	_responsive_layout()
	set_process(false)

func _build_lighting() -> void:
	var glow := Gradient.new()
	glow.colors = PackedColorArray([Color(1,1,1,0.28),Color(1,1,1,0.08),Color(1,1,1,0)])
	glow.offsets = PackedFloat32Array([0.0,0.48,1.0])
	var tex := GradientTexture2D.new()
	tex.gradient = glow
	tex.width = 128
	tex.height = 128
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5,0.5)
	tex.fill_to = Vector2(1,0.5)
	light_texture = tex
	var shade := Gradient.new()
	shade.colors = PackedColorArray([Color(0,0,0,0),Color(0,0,0,0),Color(0.015,0.025,0.06,0.37)])
	shade.offsets = PackedFloat32Array([0.0,0.60,1.0])
	var edge := GradientTexture2D.new()
	edge.gradient = shade
	edge.width = 256
	edge.height = 256
	edge.fill = GradientTexture2D.FILL_RADIAL
	edge.fill_from = Vector2(0.5,0.5)
	edge.fill_to = Vector2(1,1)
	vignette_texture = edge

func _reset_scene_fx() -> void:
	scars.clear()
	smoke_puffs.clear()
	floor_details.clear()
	hud_refresh_left = 0.0
	visible_world = Rect2()
	seen_boss = false
	_music("battle")
	seen_phase = 1
	seen_form = run.form
	intro_left = 0.0
	intro_title = ""
	intro_subtitle = ""
	intro_art = null
	# Separate deterministic RNG: floor decoration cannot change gameplay randomness.
	var layout_rng := RandomNumberGenerator.new()
	layout_rng.seed = 4200+run.region
	for i in range(90):
		var at := Vector2(layout_rng.randf_range(45,run.map_size.x-45),layout_rng.randf_range(45,run.map_size.y-45))
		floor_details.append({"p":at,"angle":layout_rng.randf_range(0,TAU),"size":layout_rng.randf_range(10,32),"variant":i%3})

func _notice(title_text: String, subtitle_text: String, tex: Texture2D, duration: float = 2.2) -> void:
	intro_title = title_text
	intro_subtitle = subtitle_text
	intro_art = tex
	intro_left = duration

func _update_scene_fx(dt: float) -> void:
	intro_left = maxf(0.0,intro_left-dt)
	if run.survival and not run.boss_spawned:
		if seen_boss:
			_music("battle")
		seen_boss=false
		seen_phase=1
	if run.boss_spawned and run.running and not seen_boss:
		seen_boss = true
		_music("boss")
		var art := neon_boss_art if run.region==5 else magma_boss_art if run.region==4 else frost_warden_art if run.region==3 else harbor_art if run.region==2 else reactor_art if run.region==1 else boss_art
		var name := say("GLITCH TYRANT","GLITCH-TYRANN") if run.region==5 else say("MAGMA TITAN","MAGMATITAN") if run.region==4 else say("FROST WARDEN","FROSTWÄCHTER") if run.region==3 else say("HARBOR LEVIATHAN","HAFENLEVIATHAN") if run.region==2 else say("REACTOR SENTINEL","REAKTORWÄCHTER") if run.region==1 else say("IRON COLOSSUS","EISENKOLOSS")
		if run.overlord:
			art = overlord_art
			name = say("THE OVERLORD","DER OVERLORD")
		_notice(name,say("BOSS INCOMING • KEEP MOVING","BOSS KOMMT • BLEIB IN BEWEGUNG"),art,2.4)
		sfx.play("boss_alarm")
		if not reduced:
			boss_alarm = 1.8
			shake = maxf(shake,10.0)
			_buzz(90)
	elif run.boss_phase>seen_phase and run.running:
		_notice(say("BOSS PHASE %d","BOSS-PHASE %d") % run.boss_phase,say("New attack pattern","Neues Angriffsmuster"),null,1.7)
	elif run.form>seen_form and run.running and intro_left<=0:
		_notice(say("EVOLUTION MK %d","EVOLUTION MK %d") % (run.form+1),say("More power • larger frame","Mehr Kraft • größerer Körper"),Look.mech(look_mech,"player_mk%d" % (run.form+1),form_art[run.form-1]),1.6)
	if run.form>seen_form and run.running:
		sfx.play("evolve")
	if run.form>seen_form and run.running and not reduced:
		evo_wave = 1.0
		shake = maxf(shake,8.0)
	seen_phase = run.boss_phase
	seen_form = run.form
	_track_boss(dt)
	_track_combo(dt)
	for i in range(smoke_puffs.size()-1,-1,-1):
		var puff: Dictionary = smoke_puffs[i]
		puff.life -= dt
		puff.p += Vector2(puff.v)*dt
		if puff.life<=0:
			smoke_puffs.remove_at(i)

func _track_boss(dt: float) -> void:
	boss_alarm = maxf(0.0,boss_alarm-dt)
	boss_burst = maxf(0.0,boss_burst-dt*0.8)
	var alive := false
	if run.boss_spawned:
		for actor in run.actors:
			if int(actor.kind)==2:
				alive = true
				boss_last_pos = actor.p
				break
	if boss_was_alive and not alive and run.boss_spawned:
		sfx.play("boss_down")
	if boss_was_alive and not alive and run.boss_spawned and not reduced:
		# The boss just fell: big burst at its last position.
		boss_burst = 1.0
		boss_burst_at = boss_last_pos
		shake = maxf(shake,18.0)
		hitstop_left = maxf(hitstop_left,0.09)
		_buzz(160)
	boss_was_alive = alive

func _track_combo(dt: float) -> void:
	callout_left = maxf(0.0,callout_left-dt)
	evo_wave = maxf(0.0,evo_wave-dt*1.4)
	var combo := run.combo if run.running else 0
	for milestone in COMBO_MILESTONES:
		if combo>=milestone and seen_combo<milestone:
			var labels := {10:say("RAMPAGE","RASEREI"),25:say("UNSTOPPABLE","UNAUFHALTSAM"),50:say("DEVASTATION","VERWÜSTUNG"),100:say("WORLD EATER","WELTENFRESSER")}
			callout_text = "x%d %s" % [milestone,labels[milestone]]
			callout_color = Color("#ffd24d") if milestone==10 else Color("#ff8a3c") if milestone==25 else Color("#ff4a5a") if milestone==50 else Color("#c77dff")
			callout_left = 1.3
			sfx.play("combo",COMBO_MILESTONES.find(milestone))
			if not reduced:
				shake = maxf(shake,6.0+float(milestone)*0.06)
			_buzz(50)
	seen_combo = combo

func _draw_callout() -> void:
	if callout_left<=0.0 or not run.running:
		return
	var age := 1.3-callout_left
	var pop := 0.0 if reduced else clampf(1.0-age/0.18,0.0,1.0)
	var fade := minf(1.0,callout_left*2.5)
	var size := roundi((30.0 if field.size.x>=360 else 24.0)*(1.0+0.6*pop))
	var at := Vector2(0,field.size.y*(0.31 if arena_3d!=null else 0.40)-age*14.0)
	var font := ThemeDB.fallback_font
	var text_width := font.get_string_size(callout_text,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x
	if text_width>field.size.x-24.0:
		size = maxi(12,floori(float(size)*(field.size.x-24.0)/text_width))
	field.draw_string_outline(font,at,callout_text,HORIZONTAL_ALIGNMENT_CENTER,field.size.x,size,9,Color(0.05,0.03,0.08,fade))
	field.draw_string(font,at,callout_text,HORIZONTAL_ALIGNMENT_CENTER,field.size.x,size,Color(callout_color,fade))

func _draw_evo_wave() -> void:
	if evo_wave<=0.0 or reduced:
		return
	var t := 1.0-evo_wave
	field.draw_arc(run.pos,run.radius+20.0+t*260.0,0,TAU,56,Color(0.55,1.0,0.9,evo_wave*0.9),14.0*evo_wave+2.0,not fx_lite)
	if not fx_lite:
		field.draw_arc(run.pos,run.radius+10.0+t*170.0,0,TAU,48,Color(1.0,0.95,0.6,evo_wave*0.7),8.0*evo_wave+1.0,true)
		field.draw_circle(run.pos,run.radius+30.0,Color(0.6,1.0,0.9,evo_wave*0.25))

func _draw_boss_burst() -> void:
	if boss_burst<=0.0 or reduced:
		return
	var t := 1.0-boss_burst
	var rings := 2 if fx_lite else 4
	for i in range(rings):
		var k := clampf(t*1.25-float(i)*0.12,0.0,1.0)
		if k<=0.0 or k>=1.0:
			continue
		var r := 40.0+k*(520.0+float(i)*90.0)
		var col := Color("#fff2c2") if i==0 else Color("#ffb347") if i==1 else Color("#ff5a3c") if i==2 else Color("#7fe8ff")
		field.draw_arc(boss_burst_at,r,0,TAU,64,Color(col,(1.0-k)*0.9),18.0*(1.0-k)+3.0,not fx_lite)
	if t<0.35:
		field.draw_circle(boss_burst_at,90.0+t*400.0,Color(1,0.95,0.8,(0.35-t)*1.6))
	if not fx_lite:
		for i in range(10):
			var dir := Vector2.from_angle(float(i)*TAU/10.0+0.3)
			var a := boss_burst_at+dir*(60.0+t*300.0)
			field.draw_line(a,a+dir*(80.0*(1.0-t)+10.0),Color(1,0.85,0.5,(1.0-t)*0.9),6.0*(1.0-t)+1.0)

func _draw_alarm_edges(on: Control, whole: Rect2) -> void:
	if reduced:
		return
	if arena_3d!=null:
		# Short here: the explosion itself is worth seeing.
		if boss_burst>0.9: on.draw_rect(Rect2(Vector2.ZERO,whole.size),Color(1,1,1,(boss_burst-0.9)*6.0))
	elif boss_burst>0.6:
		# White flash on the boss kill.
		on.draw_rect(Rect2(Vector2.ZERO,whole.size),Color(1,1,1,(boss_burst-0.6)*1.4))
	if boss_alarm<=0.0:
		return
	var pulse := absf(sin(boss_alarm*9.0))
	var fade := minf(1.0,boss_alarm*2.0)
	on.draw_rect(Rect2(Vector2.ZERO,whole.size),Color(1.0,0.1,0.08,0.16*pulse*fade))
	# Scrolling hazard stripes at the top and bottom edge.
	var band := 18.0
	var scroll := fmod((1.8-boss_alarm)*120.0,40.0)
	for y in [0.0,whole.size.y-band]:
		on.draw_rect(Rect2(0,y,whole.size.x,band),Color(0.08,0.02,0.02,0.85*fade))
		var x := -40.0+scroll
		while x<whole.size.x+40.0:
			var stripe := PackedVector2Array([Vector2(x,y),Vector2(x+20,y),Vector2(x+20-band,y+band),Vector2(x-band,y+band)])
			on.draw_colored_polygon(stripe,Color(1.0,0.22,0.12,0.85*fade))
			x += 40.0

func _draw_boss_alarm() -> void:
	if reduced:
		return
	if not fills_screen():
		_draw_alarm_edges(field,Rect2(Vector2.ZERO,field.size))
	if boss_alarm<=0.0:
		return
	var pulse := absf(sin(boss_alarm*9.0))
	var fade := minf(1.0,boss_alarm*2.0)
	var font := ThemeDB.fallback_font
	var label := say("WARNING","WARNUNG")
	var size := 44 if field.size.x>=360 else 34
	var at := Vector2(0,field.size.y*0.30)
	var grow := 1.0+0.25*clampf((boss_alarm-1.5)/0.3,0.0,1.0)
	size = roundi(size*grow)
	field.draw_string_outline(font,at,label,HORIZONTAL_ALIGNMENT_CENTER,field.size.x,size,8,Color(0.1,0.0,0.0,fade))
	field.draw_string(font,at,label,HORIZONTAL_ALIGNMENT_CENTER,field.size.x,size,Color(1.0,0.3+0.5*pulse,0.2,fade))

func _remember_destruction(event: Dictionary) -> void:
	if reduced:
		return
	var kind := int(event.kind)
	if kind!=1 and kind!=2 and kind!=6:
		return
	if event.get("fx","")=="pulse":
		return
	var extent := clampf(float(event.r),12.0,150.0)
	var at: Vector2 = event.p
	if scars.size()>=MAX_SCARS:
		scars.pop_front()
	scars.append({"p":at,"r":extent*0.52,"angle":fx_rng.randf_range(0,TAU)})
	if kind in [2,6]:
		for i in range(3):
			if smoke_puffs.size()>=MAX_SMOKE:
				smoke_puffs.pop_front()
			smoke_puffs.append({"p":at+Vector2.from_angle(float(i)*TAU/3.0)*extent*0.18,"v":Vector2(fx_rng.randf_range(-18,18),-24),"r":extent,"life":1.4+float(i)*0.15,"max_life":1.4+float(i)*0.15})

func _draw_floor_detail() -> void:
	var region_color := Color("#b48bff") if run.region==5 else Color("#d49c76") if run.region==4 else Color("#a5d5ef") if run.region==3 else Color("#6a8189") if run.region==2 else Color("#557e9e") if run.region==1 else Color("#68726c")
	for detail in floor_details:
		var at: Vector2 = detail.p
		if not Rect2(-Vector2.ONE*45,field.size+Vector2.ONE*90).has_point(at*zoom+camera):
			continue
		var r: float = detail.size
		var axis := Vector2.from_angle(float(detail.angle))
		match int(detail.variant):
			0:
				field.draw_line(at-axis*r,at+axis*r,Color(region_color,0.23),2,true)
				field.draw_line(at+axis.orthogonal()*4-axis*r*0.7,at+axis.orthogonal()*4+axis*r*0.7,Color(0.02,0.04,0.05,0.22),2,true)
			1:
				field.draw_rect(Rect2(at-Vector2(r,r*0.5),Vector2(r*2,r)),Color(region_color,0.13),false,2)
				for k in range(3):
					field.draw_line(at+Vector2(-r+5,-r*0.33+k*r*0.3),at+Vector2(r-5,-r*0.33+k*r*0.3),Color(region_color,0.18),2)
			2:
				field.draw_circle(at,3.0,Color(region_color,0.35))
				field.draw_arc(at,6.0,0,TAU,12,Color(0.05,0.08,0.1,0.33),2)
	if not reduced:
		for scar in scars:
			var at: Vector2 = scar.p
			var r: float = scar.r
			if not _in_view(at,r*3.0):
				continue
			field.draw_circle(at,r,Color(0.025,0.035,0.045,0.30))
			field.draw_arc(at,r,0,TAU,24,Color(0.10,0.12,0.13,0.24),3,true)
			_fx_direction("dust",at,float(scar.angle),r*2.7,0.18)

func _light(at: Vector2, extent: float, color: Color) -> void:
	if not reduced and light_texture!=null:
		_sprite(light_texture,at,extent,color)

func _draw_notice() -> void:
	if intro_left<=0 or not run.running:
		return
	var alpha := minf(1.0,intro_left*3.0)
	var above := arena_3d!=null
	var width := minf(field.size.x-(170.0 if above else 24.0),400.0)
	# With the camera in the arena: at the top beside the map, where it hides neither the mech nor the fight.
	var box := Rect2(Vector2(10,54) if above else Vector2((field.size.x-width)*0.5,field.size.y*0.62),Vector2(width,86))
	field.draw_rect(box,Color(0.035,0.07,0.12,0.90*alpha))
	field.draw_rect(box,Color(0.91,0.67,0.34,alpha),false,2)
	var inset := 12.0
	if intro_art!=null:
		_sprite(intro_art,box.position+Vector2(39,43),66,Color(1,1,1,alpha))
		inset = 76.0
	var font := ThemeDB.fallback_font
	var text_width := width-inset-8
	var title_size := 21 if text_width>=280 else 16
	field.draw_string(font,box.position+Vector2(inset,32),intro_title,HORIZONTAL_ALIGNMENT_LEFT,text_width,title_size,Color(1,0.86,0.57,alpha))
	# Narrow arenas: smaller letters instead of a sentence that is cut off.
	var needed := font.get_string_size(intro_subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1,TEXT_MIN).x
	var small := TEXT_MIN if needed<=text_width else maxi(13,floori(float(TEXT_MIN)*text_width/needed))
	field.draw_string(font,box.position+Vector2(inset,58),intro_subtitle,HORIZONTAL_ALIGNMENT_LEFT,text_width,small,Color(0.81,0.9,1,alpha))

func _apply_asset_kit() -> void:
	# The original model and its IDs remain unchanged; only the artwork is replaced.
	props = AtlasSkin.replace_set(props,["crate","tire","soda","explosive","toolbox","engine","barrel","dumpster","battery","gears","scrap","scrap"])
	reactor_props = AtlasSkin.replace_set(props,["console","coolant","plasma_battery","hazard_barrel","reactor_core","cables","beam_emitter","containment","battery","gears","reactor_wall","pillar"])
	harbor_props = AtlasSkin.replace_set(props,["shipping_crate","tire","bollard","fuel_tank","buoy","engine","barrel","dumpster","battery","gears","scrap","scrap"])
	neon_props = AtlasSkin.replace_set(props,["console","plasma_battery","beam_emitter","cables","battery","container_red","console","plasma_battery","gears","containment","battery","cables"])
	building_art = AtlasSkin.replace_set(building_art,["shack","crusher","workshop"])
	reactor_buildings = AtlasSkin.replace_set(reactor_buildings,["reactor_core","containment","pillar"])
	harbor_buildings = AtlasSkin.replace_set(harbor_buildings,["container_blue","container_red","warehouse"])
	enemy_variants = AtlasSkin.replace_set(enemy_variants,["scout","shooter","heavy"])
	form_art = AtlasSkin.replace_set(form_art,["player_mk2","player_mk3","player_mk4"])
	player_art = AtlasSkin.art("player_mk1",player_art)
	boss_art = AtlasSkin.art("colossus",boss_art)
	reactor_art = AtlasSkin.art("sentinel",reactor_art)
	harbor_art = AtlasSkin.art("leviathan",harbor_art)
	cargo_art = AtlasSkin.art("truck",cargo_art)
	vault_art = AtlasSkin.art("chest_legendary",vault_art)
	impact_art = AtlasSkin.art("hit",impact_art)
	repair_art = AtlasSkin.art("repair")
	vent_art = AtlasSkin.art("vent")
	loot_core_art = AtlasSkin.art("loot_energy")
	joystick_base = AtlasSkin.art("joystick_base")
	magma_boss_art = AtlasSkin.art("magma_titan",MAGMA_BOSS_ART)
	frost_warden_art = AtlasSkin.art("frost_warden",FROST_WARDEN_ART)
	guard_art = AtlasSkin.art("shield_guard",GUARD_ART)
	mortar_art = AtlasSkin.art("mortar_unit",MORTAR_ART)
	drone_art = AtlasSkin.art("gear_drone")
	overlord_art = AtlasSkin.art("boss_overlord",boss_art)
	# Wave-1 enemy types fall back to existing sprites if their art is missing.
	new_enemy_art = {6:AtlasSkin.art("enemy_bomber",enemy_art),7:AtlasSkin.art("enemy_swarm",enemy_art),8:AtlasSkin.art("enemy_carrier",enemy_art),9:AtlasSkin.art("enemy_runner",enemy_art)}
	joystick_knob = AtlasSkin.art("joystick_knob")
	run_frames = AtlasSkin.complete_set("run",8)
	dash_frames = AtlasSkin.complete_set("dash",4)
	if AtlasSkin.manifest_path("player_mk2")!="":
		# Old run/dash frames show the previous mech design; the new wave art animates in code.
		run_frames.clear()
		dash_frames.clear()
	blast_frames = AtlasSkin.complete_set("blast",12)
	for fx_name in ["plasma","lightning","rocket","overdrive","pulse","orbit","muzzle","meteor_impact","meteor_warning","exhaust","critical","sparks","smoke","debris","shockwave","dust","levelup","explosion_small","explosion_large","beam_charge"]:
		fx_art[fx_name] = AtlasSkin.art(fx_name)
	minimap_art = AtlasSkin.art("minimap_ring")
	combo_art = AtlasSkin.art("combo_capsule")
	victory_art = AtlasSkin.art("victory_banner")
	defeat_art = AtlasSkin.art("defeat_banner")
	AtlasSkin.icon(dash_button,"dash_icon")
	AtlasSkin.icon(pulse_button,"pulse_icon")
	AtlasSkin.icon(overdrive_button,"overdrive_icon")
	for button in [dash_button,pulse_button,overdrive_button]:
		button.add_theme_font_size_override("font_size",20)

func _build_reactor_art() -> void:
	reactor_art = Art.texture('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><defs><radialGradient id="c"><stop stop-color="#f8ffff"/><stop offset=".45" stop-color="#83f7ff"/><stop offset="1" stop-color="#317fc6"/></radialGradient></defs><g stroke="#14283b" stroke-width="6" stroke-linejoin="round"><path d="M25 105 53 33 104 66H152L203 33 231 105 210 197 164 229H92L46 197Z" fill="#47627f"/><path d="M11 96 48 73 66 103 43 171 12 160Z M245 96 208 73 190 103 213 171 244 160Z" fill="#5f9cb5"/><path d="M72 91 128 53 184 91 175 163 128 203 81 163Z" fill="#263a56"/><circle cx="128" cy="128" r="44" fill="url(#c)"/><path d="M60 187 97 209M196 187 159 209M82 42 128 16 174 42" stroke="#90fbff" fill="none"/></g></svg>')
	for i in range(3):
		var accent: String = ["#6ce0f7","#b29af8","#f4bb69"][i]
		var source := '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><g stroke="#142638" stroke-width="6" stroke-linejoin="round"><path d="M36 68 128 24 220 68V191L128 237 36 191Z" fill="#30495d"/><path d="M36 68 128 112 220 68 128 24Z" fill="#718a9f"/><path d="M128 112V237M36 191 128 237 220 191" fill="none"/><path d="M54 95 108 122V198L54 171Z M148 122 202 95V171L148 198Z" fill="%s"/><path d="M88 64 128 45 168 64 128 83Z" fill="%s"/><path d="M54 132 108 159 M148 159 202 132" fill="none" stroke="#e8ffff" stroke-width="5"/><path d="M36 68 128 112 220 68" fill="none" stroke="#b5dcea"/></g></svg>' % [accent,accent]
		reactor_buildings.append(Art.texture(source))

func _build_harbor_art() -> void:
	harbor_art = Art.texture('<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="0 0 320 320"><defs><linearGradient id="a" x2="0.9" y2="1"><stop stop-color="#f8c36c"/><stop offset="1" stop-color="#73473e"/></linearGradient><radialGradient id="b"><stop stop-color="#fffad5"/><stop offset=".5" stop-color="#ffad54"/><stop offset="1" stop-color="#cb5738"/></radialGradient></defs><g stroke="#192a39" stroke-width="8" stroke-linejoin="round"><path d="M75 91 160 25 245 91 267 208 212 285H108L53 208Z" fill="url(#a)"/><path d="M15 90 66 64 105 109 88 232 33 264 13 206Z M305 90 254 64 215 109 232 232 287 264 307 206Z" fill="#728491"/><path d="M25 108 73 91 82 121 32 146Z M295 108 247 91 238 121 288 146Z" fill="#ffd185"/><path d="M95 110 160 72 225 110 206 222 160 254 114 222Z" fill="#31465c"/><circle cx="160" cy="158" r="52" fill="url(#b)"/><path d="M121 55 160 13 199 55M31 175 66 157 57 210M289 175 254 157 263 210" stroke="#ffe0a2" fill="none"/></g></svg>')
	cargo_art = Art.texture('<svg xmlns="http://www.w3.org/2000/svg" width="320" height="200" viewBox="0 0 320 200"><g stroke="#172c3c" stroke-width="7" stroke-linejoin="round"><path d="M12 47H219L242 68 305 88V159H12Z" fill="#344c60"/><rect x="17" y="34" width="196" height="105" rx="8" fill="#b85b39"/><path d="M35 42V130M58 42V130M81 42V130M104 42V130M127 42V130M150 42V130M173 42V130M196 42V130" stroke="#df9563" stroke-width="5"/><path d="M222 59H264L300 93V139H222Z" fill="#e7b45b"/><path d="M240 69H262L287 95H240Z" fill="#90dbef"/><circle cx="57" cy="157" r="24" fill="#1e2b37"/><circle cx="182" cy="157" r="24" fill="#1e2b37"/><circle cx="270" cy="157" r="24" fill="#1e2b37"/><circle cx="57" cy="157" r="9" fill="#9bb3c1"/><circle cx="182" cy="157" r="9" fill="#9bb3c1"/><circle cx="270" cy="157" r="9" fill="#9bb3c1"/></g></svg>')
	for i in range(3):
		var accent: String = ["#d2934d","#538b9d","#8f8276"][i]
		var source := '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><g stroke="#263641" stroke-width="5" stroke-linejoin="round"><path d="M20 88 126 27 236 84V184L126 241 20 183Z" fill="#344c58"/><path d="M20 88 126 145 236 84 126 27Z" fill="%s"/><path d="M126 145V241M36 103V178M57 114V189M78 126V201M99 137V212M146 144V218M168 132V207M190 120V196M212 108V184" stroke="#73919a" fill="none"/><path d="M20 88 126 145 236 84" fill="none" stroke="#d4d7be"/><path d="M62 64 126 101 194 64" fill="none" stroke="#ede2bf" stroke-width="4"/></g></svg>' % accent
		harbor_buildings.append(Art.texture(source))

func _mode_headline(index: int) -> String:
	match index:
		3: return say("Adventure • 4 stages","Abenteuer • 4 Etappen")
		6: return say("Grand Expedition • 5 arenas","Großexpedition • 5 Arenen")
		7: return say("180 seconds • survive the waves","180 Sekunden • überlebe die Wellen")
		8: return say("Endless • grow forever","Endlos • wachse für immer")
		9: return say("Daily Endless • today's map","Täglich Endlos • heutige Karte")
		10: return say("Boss Hunt • 5 bosses","Bossjagd • 5 Bosse")
		11: return say("Dungeon • 5 floors","Dungeon • 5 Etagen")
		12: return say("120 seconds • weekly boss","120 Sekunden • Wochenboss")
		13: return say("5 waves • defend the core","5 Wellen • verteidige den Kern")
		14: return say("Endless waves • best %d","Endlose Wellen • Rekord %d") % defense_endless_best
		15: return say("2 players • one device","2 Spieler • ein Gerät")
	return say("90 seconds • defeat the arena boss","90 Sekunden • besiege den Arena-Boss")

func _selected_region(index: int) -> int:
	return 5 if index==NEON_MODE else -1 if index in [3,6,7,8,9,10,11,12,13,14,15] else index-1 if index>=4 else index

func _preview_region(index: int) -> void:
	if run.running:
		return
	_hide_result_card()
	_refresh_expert()
	_pick_newest_stage()
	next_stage_button.hide()
	classic_td_button.visible = index in [13,14]
	_responsive_layout()
	classic_td_button.text = say("CLASSIC TOWER DEFENSE »","KLASSISCHER TOWER DEFENSE »")
	Art.action(start_button,Color("#7ad59f"))
	duel_turn = 0
	status.text = _mode_headline(index)
	if index in [13,14]:
		run.start_defense(123,index==14)
	else:
		run.start(123,maxi(0,_selected_region(index)))
	run.running = false
	run.settled = true
	_reset_scene_fx()
	contract_label.text = say("Reactor: repair pads and dangerous energy vents.","Reaktor: Reparaturstationen und gefährliche Energiezonen.") if index==1 else say("Scrapyard: demolish buildings and hunt the Colossus.","Schrottplatz: Gebäude zerstören und den Koloss jagen.")
	if index==NEON_MODE:
		contract_label.text = say("Neon City: laser grids switch on and off. Hack stations, dodge the Glitch Tyrant's crossing beams.","Neon-Stadt: Lasergitter schalten an und aus. Stationen hacken, den Kreuzstrahlen des Glitch-Tyrannen ausweichen.")
	if index==2:
		contract_label.text = say("Harbor: intercept supply trucks and dodge shockwaves.","Hafen: Versorgungstransporter abfangen und Schockwellen ausweichen.")
	if index==4:
		contract_label.text = say("Frost Foundry: freezing vents, heat relays and the Frost Warden.","Frostgießerei: Eisfontänen, Wärmerelais und der Frostwächter.")
	if index==5:
		contract_label.text = say("Magma Forge: cool the vents and defeat the Magma Titan.","Magmaschmiede: Lavazonen kühlen und Magmatitan besiegen.")
	if index==3:
		contract_label.text = say("Adventure: four stages on a branching map. After each boss pick battle, elite, rest, forge or treasure.","Abenteuer: vier Etappen auf einer verzweigten Karte. Nach jedem Boss Kampf, Elite, Rast, Schmiede oder Schatz wählen.")
		stats.text = say("ADVENTURE BEST %d • WINS %d","ABENTEUERREKORD %d • SIEGE %d") % [expedition_best,expedition_wins]
	elif index==12:
		var tiers_now := _weekly_tiers_now()
		contract_label.text = say("Weekly Boss: huge boss, 120 s. Damage unlocks 3 weekly rewards: 20%, 50%, kill.","Wochenboss: Riesenboss, 120 s. Schaden schaltet 3 Wochenbelohnungen frei: 20%, 50%, Sieg.")
		stats.text = say("THIS WEEK %d/3 • NEW BOSS IN %d DAYS","DIESE WOCHE %d/3 • NEU IN %d TAGEN") % [tiers_now,_days_to_new_week()]
	elif index==11:
		contract_label.text = say("Dungeon: 5 floors, each harder. After each boss pick a relic. More scrap and crystals.","Dungeon: 5 Etagen, jede härter. Nach jedem Boss ein Relikt wählen. Mehr Schrott und Kristalle.")
		stats.text = say("DUNGEON BEST %d • DEEPEST FLOOR %d/5 • CLEARS %d","DUNGEONREKORD %d • TIEFSTE ETAGE %d/5 • GESCHAFFT %d") % [dungeon_best,dungeon_floors,dungeon_wins]
	elif index==6:
		contract_label.text = say("Grand Expedition: five bosses, four supply drops. Extract after each sector.","Großexpedition: fünf Bosse, vier Nachschubstopps. Nach jedem Sektor extrahieren.")
		stats.text = say("GRAND BEST %d • WINS %d","GROSSREKORD %d • SIEGE %d") % [grand_best,grand_wins]
	elif index==10:
		contract_label.text = say("Boss Hunt: all five bosses in a row. Each one arrives after 6 s. Extract after any boss.","Bossjagd: alle fünf Bosse hintereinander. Jeder kommt nach 6 s. Nach jedem Boss extrahieren.")
		stats.text = say("HUNT BEST %d • WINS %d","JAGDREKORD %d • SIEGE %d") % [hunt_best,hunt_wins]
	elif index==9:
		contract_label.text = say("Daily Endless: everyone gets today's sectors. No workshop bonuses. New map every day.","Täglich Endlos: Alle spielen heute dieselben Sektoren. Ohne Werkstatt-Boni. Jeden Tag neu.")
		stats.text = say("TODAY: SECTOR %d • SCORE %d","HEUTE: SEKTOR %d • PUNKTE %d") % [daily_best if daily_day==today() else 0,daily_score if daily_day==today() else 0]
	elif index==8:
		contract_label.text = say("Endless: boss after boss, every sector bigger. You keep growing. Extract any time after a boss.","Endlos: Boss für Boss, jeder Sektor größer. Du wächst immer weiter. Nach jedem Boss extrahieren.")
		stats.text = say("BEST SECTOR %d • BEST SCORE %d","BESTER SEKTOR %d • REKORD %d") % [endless_best,endless_score]
	elif index==DUEL_MODE:
		contract_label.text = say("Duel: two players, one device. Player 1 plays, then player 2 plays the same arena with the same start. Higher score wins.","Duell: zwei Spieler, ein Gerät. Erst spielt Spieler 1, dann Spieler 2 dieselbe Arena mit demselben Start. Mehr Punkte gewinnen.")
		stats.text = say("Rewards go to this save as in a normal run.","Belohnungen gehen wie bei einem normalen Lauf an diesen Spielstand.")
	elif index==14:
		contract_label.text = say("Endless Defense: the waves never stop and grow every time. Brutes every 5th wave. How long does your core hold?","Endlose Verteidigung: Die Wellen hören nie auf und werden immer stärker. Brecher jede 5. Welle. Wie lange hält dein Kern?")
		stats.text = say("BEST WAVE %d","BESTE WELLE %d") % defense_endless_best
	elif index==13:
		contract_label.text = say("Protect the reactor core. Kills give parts: stand on a pad to build a turret. Cannons hit hard, teslas hit 3 at once.","Schütze den Reaktorkern. Gegner geben Teile: Stell dich auf ein Feld und baue Geschütze. Kanonen treffen hart, Teslas 3 auf einmal.")
		stats.text = say("BEST %d • WINS %d • BEST WAVE %d/5","REKORD %d • SIEGE %d • BESTE WELLE %d/5") % [defense_best,defense_wins,defense_wave_best]
	elif index==7:
		contract_label.text = say("Survival: last 180 s and defeat all three bosses. Supply drops every 30 s.","Überleben: 180 s durchhalten und drei Bosse besiegen. Nachschub alle 30 s.")
		stats.text = say("BEST %d • WINS %d • BOSSES %d/3","REKORD %d • SIEGE %d • BOSSE %d/3") % [survival_best,survival_wins,survival_boss_best]
	else:
		_refresh_mastery_preview()
	region_text = contract_label.text
	_describe_stage()
	field.queue_redraw()

# What an event of the rules sounds like ("" = nothing).
const FX_SOUNDS := {
	"defense_wave":"wave","turret_built":"build","turret":"turret","core_hit":"hurt","frost_blast":"frost","magma_blast":"explosive",
	"repair_drone":"repair","dash":"dash","pulse":"pulse","fusion":"reward","station":"upgrade","elite_spawn":"elite_alarm","elite_volley":"zap",
	"elite_defeated":"elite_down","boss_summon":"elite_alarm","mutator":"elite_alarm","carrier":"gift","carrier_caught":"claim","carrier_escaped":"denied",
	"blitz_start":"fight","blitz_won":"reward","blitz_lost":"denied","chain":"explosive","bomber":"explosive","mortar":"explosive","rocket":"explosive",
	"siege":"impact_big","orbital":"explosive","meteor":"impact_big","skill_blast":"explosive","thunder":"thunder","arc":"zap",
	"cyclone":"blade","orbit":"blade","halo":"blade","drone":"laser","shield":"shield","second_wind":"shield","surge":"upgrade","crit":"crit"}
const KIND_SOUNDS := {0:"laser",1:"kill",2:"explosive",3:"hurt",4:"zap",5:"pickup",6:"explosive",7:"hit",8:"explosive",9:"impact_big"}
const LOW_HP := 30.0
var heartbeat_at := 0.0

func _event_sound(event: Dictionary) -> String:
	var fx := String(event.get("fx",""))
	return String(FX_SOUNDS[fx]) if FX_SOUNDS.has(fx) else String(KIND_SOUNDS.get(int(event.kind),""))

func _build_enemies() -> void:
	var bodies: Array[String] = [
		'<path d="M56 137 28 85 61 48 94 82 162 82 195 48 228 85 200 137 169 196 128 218 87 196Z" fill="#b65c39"/><path d="M39 86 13 61 24 113 55 139M217 86 243 61 232 113 201 139" fill="#efb06b"/>',
		'<path d="M28 117 62 47 104 70 152 70 194 47 228 117 203 181 128 222 53 181Z" fill="#754ac0"/><path d="M29 117 17 95 17 49 48 33 68 61 58 110Z M227 117 239 95 239 49 208 33 188 61 198 110Z" fill="#bca2ed"/><circle cx="128" cy="170" r="22" fill="#f2bcff"/>',
		'<path d="M25 67 70 38 186 38 231 67 239 183 204 217 52 217 17 183Z" fill="#676f76"/><path d="M20 88H64V201H30Z M236 88H192V201H226Z" fill="#c6a463"/><path d="M73 151H183V202H73Z" fill="#404b54"/>']
	for i in range(bodies.size()):
		var source := '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><g stroke="#172330" stroke-width="7" stroke-linejoin="round">%s<path d="M76 84 99 62H157L180 84 166 130H90Z" fill="#24354c"/><path d="M96 91H160L149 107H107Z" fill="%s"/><path d="M88 137H168L155 151H101Z" fill="#273949"/></g></svg>' % [bodies[i],["#ffce87","#f2bbff","#fff0aa"][i]]
		enemy_variants.append(Art.texture(source))

func _build_forms() -> void:
	for colors in [["#4ea5c9","#baf9ff","#f0b65e"],["#8b5ed4","#e0baff","#71e2cb"],["#d37638","#fff3ab","#ff7b5c"]]:
		var source := '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><defs><linearGradient id="m" x2="0.8" y2="1"><stop stop-color="%s"/><stop offset="1" stop-color="#293b52"/></linearGradient><radialGradient id="c"><stop stop-color="#fff"/><stop offset=".45" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient></defs><g stroke="#162335" stroke-width="5" stroke-linejoin="round"><path d="M37 180 19 99 59 48 93 71 163 71 197 48 237 99 219 180 185 214 159 181 97 181 71 214Z" fill="url(#m)"/><path d="M29 115 56 82 75 110 67 166 48 185Z M227 115 200 82 181 110 189 166 208 185Z" fill="%s"/><path d="M74 95 96 53 160 53 182 95 164 161 92 161Z" fill="#435a70"/><path d="M91 85 105 68 151 68 165 85 153 115 103 115Z" fill="#17283c"/><path d="M106 86H150L144 99H112Z" fill="%s"/><path d="M99 143 128 127 157 143 150 178 128 191 106 178Z" fill="url(#c)"/><path d="M30 102 51 77 63 89 M226 102 205 77 193 89 M89 199 128 223 167 199" fill="none" stroke="%s" stroke-width="6"/></g></svg>' % [colors[0],colors[1],colors[2],colors[0],colors[1],colors[2]]
		form_art.append(Art.texture(source))

func _build_landmarks() -> void:
	for palette in [["#665d61","#cf8c50","#ffd69b"],["#385a68","#6cb4c5","#c2f5ee"],["#4a465b","#9a8ec7","#e8cdf5"]]:
		var source := '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240"><defs><linearGradient id="r" x2="0.8" y2="1"><stop stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs><g stroke="#172632" stroke-width="5" stroke-linejoin="round"><path d="M22 83L119 24 218 75 218 170 120 222 22 169Z" fill="%s"/><path d="M22 83 120 140 218 75 119 24Z" fill="url(#r)"/><path d="M120 140V222L22 169V83Z" fill="#35414b"/><path d="M218 75V170L120 222V140Z" fill="#263741"/><path d="M43 101 43 150 66 164 66 114Z M83 124 83 172 105 185 105 137Z M139 149 139 196 166 181 166 135Z M181 123 181 171 201 159 201 111Z" fill="%s"/><path d="M65 82 119 50 176 80 120 112Z" fill="#304653"/><path d="M65 82 65 65 119 34 176 64 176 80 120 112Z" fill="#718996"/><path d="M91 67 119 50 147 66 120 83Z" fill="%s"/><path d="M23 83 120 140 218 75" stroke="%s" stroke-width="4" fill="none"/></g></svg>' % [palette[2],palette[1],palette[0],palette[1],palette[2],palette[2]]
		building_art.append(Art.texture(source))

const TEXT_MIN := 17 # about 12 dp on a phone, see game_base.gd

func _label(value: String, extent: int) -> Label:
	extent = maxi(extent,TEXT_MIN)
	var label := Label.new()
	label.text = value
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",extent)
	return label

func _button(value: String, color: Color) -> Button:
	var button := Button.new()
	button.text = value
	button.custom_minimum_size = Vector2(84,54)
	button.add_theme_font_size_override("font_size",22)
	Art.action(button,color)
	button.pressed.connect(func() -> void: sfx.play("click"))
	return button

func set_career(profile: Dictionary) -> void:
	career = Career.clean(profile)
	_refresh_loadouts()
	_refresh_expert()

func _refresh_loadouts() -> void:
	var selected := maxi(0,loadout_picker.selected)
	loadout_picker.clear()
	var names: Array = Career.KIT_NAMES_DE if german else Career.KIT_NAMES
	for i in range(Career.KIT_COUNT):
		var unlocked := Career.unlocked(career,i)
		var tag := " • Lv %d%s" % [Career.kit_level(career,i),say(" • %d stars"," • %d Sterne") % Career.kit_stars(career,i) if Career.kit_stars(career,i)>0 else ""]
		loadout_picker.add_item(names[i]+tag if unlocked else names[i]+say(" • locked"," • gesperrt"),i)
		loadout_picker.set_item_disabled(i,not unlocked)
	loadout_picker.select(selected if Career.unlocked(career,selected) else 0)
	_preview_loadout(loadout_picker.selected)

func _refresh_expert() -> void:
	var index := _selected_region(region_picker.selected)
	var unlocked := Career.expert_unlocked(career,index)
	# Only shown once usable: a locked "defeat boss first" switch is clutter for new players.
	expert_toggle.visible = region_picker.visible and index>=0 and index<6 and unlocked and not result_card.visible
	expert_toggle.disabled = not unlocked
	if not unlocked:
		expert_toggle.set_pressed_no_signal(false)
	expert_toggle.text = say("EXPERT • +15% damage taken • +30% rewards","EXPERTE • +15% erlittener Schaden • +30% Belohnung") if unlocked else say("EXPERT • defeat boss first","EXPERTE • zuerst Boss besiegen")
	_refresh_danger()

func _refresh_danger() -> void:
	var index := _selected_region(region_picker.selected)
	var allowed := Career.danger_unlocked(career,index)
	danger_level = mini(danger_level,allowed)
	danger_button.visible = expert_toggle.visible and expert_toggle.button_pressed
	var names := [say("DANGER: EXPERT","GEFAHR: EXPERTE"),say("DANGER: HARDCORE • no revive • +25% dmg • +60%","GEFAHR: HARDCORE • keine Wiederbelebung • +25% Schaden • +60%"),say("DANGER: NIGHTMARE • +40% dmg • +100%","GEFAHR: ALBTRAUM • +40% Schaden • +100%")]
	danger_button.text = names[danger_level]
	if allowed<2:
		danger_button.text += say(" • win to unlock next"," • Sieg schaltet nächste Stufe frei") if danger_level==allowed else ""

func _cycle_danger() -> void:
	_tip(TIP_DANGER)
	var allowed := Career.danger_unlocked(career,_selected_region(region_picker.selected))
	danger_level = 0 if danger_level>=allowed else danger_level+1
	_refresh_danger()

func _refresh_mastery_preview() -> void:
	if run.running or not region_picker.visible:
		return
	var index := _selected_region(region_picker.selected)
	if index<0 or index>=career.regions.size():
		return
	var record: Dictionary = career.regions[index]
	stats.text = say("MEDALS %d/4 • BEST %d","MEDAILLEN %d/4 • REKORD %d") % [Career.medal_count(record),int(record.expert_best if expert_toggle.button_pressed else record.best)]

func _sync_kit_preview() -> void:
	if is_instance_valid(kit_preview):
		kit_preview.visible = loadout_picker.visible and not (result_card!=null and result_card.visible)

func set_looks(mech: String, blast: String, beam: String, aura: String, shiny: bool) -> void:
	look_mech = mech
	look_blast = blast
	look_beam = beam
	look_aura = aura
	look_shiny = shiny
	if kit_picture!=null:
		kit_picture.texture = _kit_texture(maxi(0,loadout_picker.selected))
	field.queue_redraw()

func _kit_texture(index: int) -> Texture2D:
	if look_mech!="mech_original":
		return Look.mech(look_mech,"kit_"+KIT_KEYS[index-1] if index>0 and index<Career.KIT_COUNT else "player_mk1",player_art)
	return AtlasSkin.art("kit_"+KIT_KEYS[index-1],KIT_ART[index-1]) if index>0 and index<Career.KIT_COUNT else player_art

func _preview_loadout(index: int) -> void:
	if not is_instance_valid(kit_description):
		return
	var id := clampi(index,0,Career.KIT_COUNT-1)
	var descriptions := [say("Balanced starting build","Ausgewogener Start"),say("+40 speed • −3 damage","+40 Tempo • −3 Schaden"),say("+10 damage • −35 speed","+10 Schaden • −35 Tempo"),say("Orbit blades • −5 damage","Orbit-Klingen • −5 Schaden"),say("Rockets • −30 speed • −3 damage","Raketen • −30 Tempo • −3 Schaden"),say("Pulse+ • −4 damage","Impuls+ • −4 Schaden"),say("Dash+ • +20 speed • −6 damage","Sprint+ • +20 Tempo • −6 Schaden")]
	var requirements := [say("Available","Verfügbar"),say("3 runs","3 Runden"),say("3 elites","3 Elitegegner"),say("5 stations","5 Stationen"),say("5 bosses","5 Bosse"),say("1 expedition victory","1 Expeditionssieg"),say("100 best mass","100 Rekordmasse")]
	var unlocked_count := 0
	for i in range(Career.KIT_COUNT):
		unlocked_count += int(Career.unlocked(career,i))
	kit_picture.texture = _kit_texture(id)
	# Short: what the kit does and how many are open. Detailed career numbers live in Records.
	kit_description.text = descriptions[id]+"\n"+say("Kits %d/7","Kits %d/7") % unlocked_count
	if not Career.unlocked(career,id):
		kit_description.text += " • "+say("Unlocked by: ","Freigeschaltet durch: ")+requirements[id]
	var mastery := Career.mastery_available(career,id)
	if mastery>0:
		kit_description.text += "\n"+say("Mastery rewards: %d","Meisterschaftsbelohnungen: %d") % mastery
	kit_preview.add_theme_stylebox_override("panel",Art.panel(Color("#142337"),KIT_COLORS[id],12))
	if is_instance_valid(field):
		field.queue_redraw()

func enter(record: int, victories: int, low_effects: bool, locale: String) -> void:
	best = record
	wins = victories
	reduced = low_effects
	german = locale == "de"
	# Built in _ready before the language is known: set these texts again here.
	pause_title.text = say("PAUSED","PAUSE")
	pause_resume.text = say("RESUME","WEITER")
	pause_leave.text = say("LEAVE RUN","RUNDE VERLASSEN")
	set_look_speed(look_step)
	layout_title.text = say("3D ARENA","3D-ARENA") if arena_3d!=null else "WORLD EATER"
	pause_hint.text = say("Leaving ends the run without rewards.","Verlassen beendet die Runde ohne Belohnung.")
	result_best_badge.text = say("NEW BEST!","NEUER REKORD!")
	_refresh_loadouts()
	run.cancel()
	region_picker.set_item_text(0,say("Scrapyard","Schrottplatz"))
	region_picker.set_item_text(1,say("Reactor Complex","Reaktorkomplex"))
	region_picker.set_item_text(2,say("Cargo Harbor","Frachthafen"))
	region_picker.set_item_text(3,say("Expedition • 3 arenas","Expedition • 3 Arenen"))
	region_picker.set_item_text(4,say("Frost Foundry","Frostgießerei"))
	region_picker.set_item_text(5,say("Magma Forge","Magmaschmiede"))
	region_picker.set_item_text(6,say("Grand Expedition • 5 arenas","Großexpedition • 5 Arenen"))
	region_picker.set_item_text(7,say("Survival • 180s","Überleben • 180s"))
	region_picker.set_item_text(8,say("ENDLESS • grow forever","ENDLOS • wachse für immer"))
	region_picker.set_item_text(9,say("DAILY ENDLESS • same map for all","TÄGLICH ENDLOS • gleiche Karte für alle"))
	region_picker.set_item_text(13,say("Defense • 5 waves","Verteidigung • 5 Wellen"))
	region_picker.set_item_text(14,say("Endless Defense","Endlose Verteidigung"))
	region_picker.set_item_text(15,say("Duel • 2 players","Duell • 2 Spieler"))
	region_picker.set_item_text(NEON_MODE,say("Neon City","Neon-Stadt"))
	region_picker.show()
	loadout_picker.show()
	_refresh_expert()
	if region_picker.selected in [13,14]:
		run.start_defense(123,region_picker.selected==14)
	else:
		run.start(123,maxi(0,_selected_region(region_picker.selected)))
	run.running = false
	visuals.clear()
	debris.clear()
	_reset_scene_fx()
	_reset_input()
	show()
	field.show()
	field.modulate = Color.WHITE
	choice_box.hide()
	start_button.show()
	start_button.text = say("START RUN","RUN STARTEN")
	_refresh_workshop_button()
	workshop_button.show()
	_apply_newcomer()
	double_button.hide()
	pulse_button.hide()
	dash_button.hide()
	overdrive_button.hide()
	status.text = _mode_headline(region_picker.selected)
	stats.text = say("BEST %d • WINS %d","REKORD %d • SIEGE %d") % [best,wins]
	stats.show()
	contract_label.text = say("Complete a contract to summon the boss early.","Erfülle den Auftrag, um den Boss frühzeitig zu rufen.")
	var touch := OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()
	feedback.text = say("Drag to move. Ram targets with Dash. Find the golden vault!","Ziehen zum Bewegen. Mit Sprint rammen. Finde den goldenen Tresor!") if touch else say("Drag / WASD to move. Ram targets with Dash. Find the golden vault!","Ziehen / WASD: bewegen. Mit Sprint rammen. Finde den goldenen Tresor!")
	if arena_3d!=null:
		feedback.text = _steering_hint()
	health.value = 100
	energy_bar.value = 0
	hp_text.text = say("HP 100/100","LP 100/100")
	energy_text.text = say("ENERGY 0%","ENERGIE 0%")
	meter_row.hide()
	boss_hud.hide()
	_hide_result_card()
	boss_title.hide()
	boss_bar.hide()
	shake = 0.0
	damage_flash = 0.0
	field.queue_redraw()
	set_process(false)
	_preview_region(region_picker.selected)

func _notification(what: int) -> void:
	# Mobile: leaving the app pauses a live run instead of losing it.
	if what in [NOTIFICATION_APPLICATION_PAUSED,NOTIFICATION_APPLICATION_FOCUS_OUT]:
		_pause_live_run()

func _pause_live_run() -> void:
	if visible and run.running and not run.choosing and not run.revive_offer and is_processing():
		_pause_run()

# Back key of the phone.
func back_step() -> void:
	_pause_live_run()
	if run.running or run.expedition_pending:
		return
	if mode_sheet!=null and mode_sheet.visible:
		mode_sheet.hide()
	else:
		_leave()

func _music(track: String) -> void:
	var player = get_tree().get_first_node_in_group("music") if is_inside_tree() else null
	if player!=null:
		player.play(track)

func _pause_run() -> void:
	paused_run = true
	set_process(false)
	_reset_input()
	pulse_button.hide()
	dash_button.hide()
	overdrive_button.hide()
	start_button.hide()
	choice_box.hide()
	pause_info.text = say("%ds left • %d points • MK%d","Noch %ds • %d Punkte • MK%d") % [maxi(0,ceili(run.time_limit()-run.elapsed)),run.score,run.form+1]
	pause_card.show()
	feedback.text = say("Paused","Pausiert")

func _start() -> void:
	if paused_run:
		paused_run = false
		pause_card.hide()
		start_button.hide()
		pulse_button.show()
		dash_button.show()
		overdrive_button.show()
		feedback.text = ""
		set_process(true)
		return
	if run.expedition_pending:
		if run.extract_expedition():
			_finish()
		return
	if region_picker.selected==7:
		run.start_survival(int(Time.get_ticks_usec()))
	elif region_picker.selected==8:
		run.start_endless(int(Time.get_ticks_usec()))
	elif region_picker.selected==9:
		run.start_endless(0,today())
	elif region_picker.selected==10:
		run.start_boss_hunt(int(Time.get_ticks_usec()))
	elif region_picker.selected==3:
		run.start_adventure(int(Time.get_ticks_usec()))
	elif region_picker.selected==6:
		run.start_expedition(int(Time.get_ticks_usec()),true)
	elif region_picker.selected==11:
		run.start_dungeon(int(Time.get_ticks_usec()))
	elif region_picker.selected==12:
		run.start_weekly_boss(this_week())
	elif region_picker.selected in [13,14]:
		run.start_defense(int(Time.get_ticks_usec()),region_picker.selected==14)
	elif region_picker.selected==DUEL_MODE:
		if duel_turn==0:
			_new_duel(int(Time.get_ticks_usec()))
		run.start(duel_seed,_selected_region(duel_arena))
	else:
		run.start(int(Time.get_ticks_usec()),_selected_region(region_picker.selected))
		run.apply_stage(stage_pick,wins==0)
	if STAGE_MODES.has(region_picker.selected):
		run.apply_mode_stage(stage_pick)
	var setup_career: Dictionary = duel_career if region_picker.selected==DUEL_MODE else career
	var setup_hero: Variant = duel_hero if region_picker.selected==DUEL_MODE else hero_state
	if expert_toggle.button_pressed and not run.weekly_boss:
		run.apply_expert(setup_career)
		if danger_level>0:
			run.apply_danger(danger_level,setup_career)
	run.apply_loadout(loadout_picker.selected,setup_career)
	run.apply_workshop(workshop_levels,int(progress.get("eater_master",0)))
	if setup_hero is Dictionary and not (setup_hero as Dictionary).is_empty():
		run.apply_gear(setup_hero)
		if region_picker.selected!=DUEL_MODE:
			run.apply_skills(setup_hero)
	if region_picker.selected!=DUEL_MODE:
		run.apply_trophies(progress.get("trophies"))
	if run.ability>=0:
		_tip(TIP_ABILITY)
	_steady_message(true)
	workshop_button.hide()
	double_button.hide()
	field.show()
	_hide_result_card()
	choice_box.hide()
	region_picker.hide()
	loadout_picker.hide()
	expert_toggle.hide()
	danger_button.hide()
	next_stage_button.hide()
	classic_td_button.hide()
	_responsive_layout()
	Art.action(start_button,Color("#7ad59f"))
	result_sent = false
	hitstop_left = 0.0
	boss_alarm = 0.0
	boss_burst = 0.0
	boss_was_alive = false
	seen_combo = 0
	callout_left = 0.0
	evo_wave = 0.0
	outro_left = -1.0
	paused_run = false
	coaching = wins==0 and best<3000 and region_picker.selected==0
	coach_step = -1
	coach_text = ""
	coach_overdrive = false
	shake = 0.0
	damage_flash = 0.0
	visuals.clear()
	debris.clear()
	_reset_scene_fx()
	_reset_input()
	start_button.hide()
	pulse_button.show()
	dash_button.show()
	overdrive_button.show()
	feedback.text = say("Stand on a pad to build a turret. Kills give parts.","Stell dich auf ein Feld, um ein Geschütz zu bauen. Besiegte Gegner geben Teile.") if run.defense else say("Hold a station for 2s without enemies nearby.","Station 2s halten, ohne Gegner in der Nähe.")
	if arena_3d!=null:
		look_angle = 0.0
		look_tilt = 0.0
		has_looked = false
		feedback.text = _steering_hint()
	set_process(true)
	_refresh()

# Steering in the 3D arena: the left thumb walks, the right thumb turns the view. Nothing else ever turns it.
# The mech walks relative to the view: up on the stick is always straight ahead. The rules only get a direction.
const LOOK_SPEEDS := [0.0048,0.0074,0.0108]
const LOOK_KEYS := 2.2
const STICK_REACH := 70.0
const STICK_REST := 0.10
var look_step := 1
var look_angle := 0.0
var look_tilt := 0.0
var look_pointer := -2
var has_looked := false

var wide_picture: TextureRect

# The arena behind everything, from the start of a run until the next choice of a run.
func fills_screen() -> bool:
	return arena_3d!=null and not start_button.visible

func _set_wide(on: bool) -> void:
	if wide_picture.visible==on:
		return
	wide_picture.visible = on
	wide_picture.texture = arena_3d.get_texture() if on and arena_3d!=null else null
	hud.self_modulate.a = 0.62 if on else 1.0
	layout_title.self_modulate.a = 0.0 if on else 1.0
	if on:
		feedback.add_theme_constant_override("outline_size",7)
		feedback.add_theme_color_override("font_outline_color",Color(0.03,0.06,0.1,0.95))
	else:
		feedback.remove_theme_constant_override("outline_size")
		feedback.remove_theme_color_override("font_outline_color")

func _draw_wide() -> void:
	var whole := Rect2(Vector2.ZERO,wide_picture.size)
	_draw_edges(wide_picture,whole)
	_draw_alarm_edges(wide_picture,whole)

func _steering_hint() -> String:
	if OS.has_feature("mobile") or DisplayServer.is_touchscreen_available():
		return say("Left thumb: walk. Right thumb: turn the view.","Linker Daumen: laufen. Rechter Daumen: umsehen.")
	return say("WASD: walk. Drag on the right or arrow keys: turn the view.","WASD: laufen. Rechts ziehen oder Pfeiltasten: umsehen.")

func _turned(direction: Vector2) -> Vector2:
	return direction.rotated(look_angle) if arena_3d!=null else direction

func _look(by: Vector2) -> void:
	var speed: float = LOOK_SPEEDS[look_step]
	look_angle = wrapf(look_angle+by.x*speed,-PI,PI)
	look_tilt = clampf(look_tilt+by.y*speed*0.6,Arena3D.TILT_LOW,Arena3D.TILT_HIGH)
	has_looked = has_looked or by.length()>2.0

# Two thumbs at once. The half of the screen where a finger comes down decides what it does until it is lifted.
func _input_3d(event: InputEvent) -> void:
	# A finger arrives twice: as a touch and as an imitated mouse.
	if event is InputEventMouse and event.device==InputEvent.DEVICE_ID_EMULATION:
		return
	if event is InputEventScreenTouch:
		if event.pressed: _grab(event.index,event.position)
		else: _let_go(event.index)
	elif event is InputEventScreenDrag:
		_drag(event.index,event.position,event.relative)
	elif event is InputEventMouseButton and event.button_index in [MOUSE_BUTTON_LEFT,MOUSE_BUTTON_RIGHT]:
		# The right mouse button turns the view everywhere.
		if not event.pressed: _let_go(-1)
		elif event.button_index==MOUSE_BUTTON_RIGHT:
			if look_pointer==-2: look_pointer = -1
		else: _grab(-1,event.position)
	elif event is InputEventMouseMotion:
		_drag(-1,event.position,event.relative)

func _grab(finger: int, at: Vector2) -> void:
	if at.x<field.size.x*0.5:
		if pointer==-2:
			pointer = finger
			touch_origin = at
			touch_point = at
			stick = Vector2.ZERO
	elif look_pointer==-2:
		look_pointer = finger

func _let_go(finger: int) -> void:
	if look_pointer==finger: look_pointer = -2
	if pointer==finger: _reset_stick()

func _drag(finger: int, at: Vector2, by: Vector2) -> void:
	if finger==look_pointer:
		_look(by)
	elif finger==pointer:
		touch_point = at
		var pull := touch_point-touch_origin
		if pull.length()>STICK_REACH*1.3:
			# The stick follows a thumb that slides away, so turning round is always a short way.
			touch_origin = touch_point-pull.normalized()*STICK_REACH*1.3
			pull = touch_point-touch_origin
		var strength := clampf((pull.length()/STICK_REACH-STICK_REST)/(1.0-STICK_REST),0.0,1.0)
		stick = pull.normalized()*strength

func _reset_stick() -> void:
	pointer = -2
	stick = Vector2.ZERO

func _reset_input() -> void:
	_reset_stick()
	look_pointer = -2

func _input(event: InputEvent) -> void:
	# A release can occur outside the arena (e.g. on an ability button).
	if not visible:
		return
	if arena_3d!=null:
		if event is InputEventScreenTouch and not event.pressed: _let_go(event.index)
		elif event is InputEventMouseButton and not event.pressed and event.device!=InputEvent.DEVICE_ID_EMULATION: _let_go(-1)
		return
	if event is InputEventScreenTouch and not event.pressed and pointer==event.index:
		_reset_input()
	elif event is InputEventMouseButton and not event.pressed and event.button_index==MOUSE_BUTTON_LEFT and pointer==-1:
		_reset_input()

func _field_input(event: InputEvent) -> void:
	if not run.running or run.choosing:
		return
	if arena_3d!=null:
		_input_3d(event)
		field.accept_event()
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
	_track_frame(delta)
	arena_3d_delta += delta*(0.5 if outro_left>0.0 else 1.0)
	var direction := stick
	if arena_3d!=null:
		# Arrow keys turn the view, W A S D walks.
		look_angle = wrapf(look_angle+(float(Input.is_physical_key_pressed(KEY_RIGHT))-float(Input.is_physical_key_pressed(KEY_LEFT)))*LOOK_KEYS*delta,-PI,PI)
		look_tilt = clampf(look_tilt+(float(Input.is_physical_key_pressed(KEY_UP))-float(Input.is_physical_key_pressed(KEY_DOWN)))*0.8*delta,Arena3D.TILT_LOW,Arena3D.TILT_HIGH)
	if pointer == -1 and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_reset_input()
		direction = Vector2.ZERO
	if pointer==-2 and arena_3d!=null:
		direction = Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W))).limit_length(1.0)
	elif pointer == -2:
		direction = Vector2(float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)),float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
	var next_dash := Input.is_physical_key_pressed(KEY_SHIFT)
	var next_pulse := Input.is_physical_key_pressed(KEY_SPACE)
	if next_dash and not dash_key:
		run.dash()
	if next_pulse and not pulse_key:
		run.pulse()
	var next_overdrive := Input.is_physical_key_pressed(KEY_E)
	if next_overdrive and not overdrive_key:
		run.activate_overdrive()
	overdrive_key = next_overdrive
	dash_key = next_dash
	pulse_key = next_pulse
	player_moving = direction.length_squared()>0.05 or run.dash_time>0
	if absf(direction.x)>0.1:
		player_facing = 1.0 if direction.x>0 else -1.0
	var sim_delta := delta
	if hitstop_left>0.0:
		hitstop_left -= delta
		sim_delta = 0.0
	# The last moment of a won run in slow motion.
	var slow := 0.3
	if outro_left>0.0:
		delta *= slow
	var hazard_was_hot := _hazard_hot()
	run.tick(sim_delta,_turned(direction))
	_update_scene_fx(delta)
	if _hazard_hot() and not hazard_was_hot and _hazard_near():
		# Grids / vents switching on near the player get their own warning sound.
		sfx.play("grid" if run.region==5 else "steam")
	sfx.play_all(run.events.map(_event_sound))
	if run.running and run.hp<LOW_HP and sfx.clock-heartbeat_at>0.5+0.018*run.hp:
		# Nearly destroyed: a heartbeat, faster with less health.
		heartbeat_at = sfx.clock
		sfx.play("heartbeat")
	shake = maxf(0.0,shake-delta*36.0)
	damage_flash = maxf(0.0,damage_flash-delta*2.6)
	for e in run.events:
		if e.get("fx","")=="station":
			feedback.text = _station_name()+" • "+_station_reward()
		if e.get("fx","")=="elite_spawn":
			feedback.text = say("Elite detected • bonus loot","Elite entdeckt • Bonusbeute")
		elif e.get("fx","")=="elite_defeated":
			feedback.text = say("Elite defeated • +650 bonus score","Elite besiegt • +650 Bonuspunkte")
		elif e.get("fx","")=="carrier":
			feedback.text = say("Loot drone spotted • catch it before it flies off!","Beutedrohne entdeckt • fang sie, bevor sie abhaut!")
		elif e.get("fx","")=="carrier_caught":
			feedback.text = say("Loot drone caught • +700 score, repair","Beutedrohne gefangen • +700 Punkte, Reparatur")
		elif e.get("fx","")=="mutator":
			if run.arena_stage>0:
				feedback.text = twist_name(run.mutator)+" • "+twist_text(run.mutator) if run.mutator_two<0 else twist_name(run.mutator)+" + "+twist_name(run.mutator_two)
			else:
				feedback.text = say("MUTATOR: ","MUTATOR: ")+twist_name(run.mutator)+" • "+twist_text(run.mutator)
				_tip(TIP_MUTATOR)
		elif e.get("fx","")=="boss_summon":
			feedback.text = say("The boss calls escorts!","Der Boss ruft Verstärkung!")
		elif e.get("fx","")=="surge":
			feedback.text = say("POWER SURGE • +50% damage for 10s","ENERGIESCHUB • 10 s lang +50% Schaden")
		elif e.get("fx","")=="second_wind":
			feedback.text = say("SECOND WIND • +35 HP","ZWEITER ATEM • +35 LP")
		elif e.get("fx","")=="defense_wave":
			feedback.text = say("WAVE %d/5 INCOMING","WELLE %d/5 KOMMT") % run.defense_wave
		elif e.get("fx","")=="turret_built":
			feedback.text = say("TURRET READY","GESCHÜTZ BEREIT")
		elif e.get("fx","")=="core_hit":
			feedback.text = say("THE CORE IS HIT!","DER KERN WIRD GETROFFEN!")
		elif e.get("fx","")=="blitz_start":
			feedback.text = say("BLITZ CHALLENGE • bonus for a quick goal","BLITZ-HERAUSFORDERUNG • Bonus für ein schnelles Ziel")
			_tip(TIP_BLITZ)
		elif e.get("fx","")=="blitz_won":
			feedback.text = say("Blitz complete • +400 score, energy","Blitz geschafft • +400 Punkte, Energie")
		elif e.get("fx","")=="blitz_lost":
			feedback.text = say("Blitz missed • next one soon","Blitz verpasst • bald kommt der nächste")
		elif e.get("fx","")=="chain":
			feedback.text = say("CHAIN REACTION ×%d","KETTENREAKTION ×%d") % run.chain_length
			_tip(TIP_CHAIN)
		elif e.get("fx","")=="carrier_escaped":
			feedback.text = say("The loot drone escaped","Die Beutedrohne ist entkommen")
		_remember_destruction(e)
		if int(e.kind)==3:
			damage_flash = 0.75
			_buzz(45)
		elif int(e.kind)==1 and float(e.r)>=38.0 and not reduced:
			hitstop_left = maxf(hitstop_left,0.045)
			_buzz(20)
		elif int(e.kind)==9:
			_buzz(70)
		if not reduced and int(e.kind) in [2,3,6,9]:
			shake = maxf(shake,7.0 if int(e.kind)!=3 else 10.0)
		_add_combat_visual(e)
		if arena_3d!=null and _in_view(e.p,float(e.r)*2.0):
			arena_3d.event(e,_blast_color())
		if int(e.kind)==1 and not reduced and _in_view(e.p,float(e.r)*2.0):
			_spawn_debris(e.p,float(e.r))
	run.events.clear()
	for i in range(visuals.size()-1,-1,-1):
		visuals[i].life -= delta
		if float(visuals[i].life) <= 0:
			visuals.remove_at(i)
	for i in range(debris.size()-1,-1,-1):
		var part: Dictionary = debris[i]
		part.life -= delta
		part.p += Vector2(part.v)*delta
		part.v = Vector2(part.v).move_toward(Vector2.ZERO,300.0*delta)
		part.angle += float(part.spin)*delta
		if float(part.life)<=0:
			debris.remove_at(i)
	if coaching:
		_coach()
	hud_refresh_left -= delta
	if hud_refresh_left<=0.0 or run.choosing or not run.running:
		_refresh()
		hud_refresh_left = HUD_INTERVAL
		_score_punch()
	field.queue_redraw()
	if run.revive_offer:
		_show_revive()
	elif run.choosing:
		_show_choices()
	elif not run.running:
		if outro_left<0.0 and run.won and not reduced and not run.expedition_pending:
			outro_left = 1.1
			shake = maxf(shake,12.0)
			_buzz(120)
		if outro_left>0.0:
			outro_left -= delta/slow
			if outro_left>0.0:
				return
			outro_left = 0.0
		# Natural end of a round (not leaving through the menu): fanfare or power-down.
		sfx.play("victory" if run.won or run.expedition_pending else "defeat")
		_finish()

func _hazard_hot() -> bool:
	return run.region in [1,3,4,5] and run.vent_shutdown<=0.0 and run.vent_clock>=3.0

func _hazard_near() -> bool:
	for at in run.vent_centers:
		if run.pos.distance_to(at)<720.0:
			return true
	return false

func _tip(id: int) -> bool:
	if (tips_seen & (1<<id))!=0:
		return false
	tips_seen |= 1<<id
	feedback.text = [
		say("TIP • Explosive and electric objects set off their neighbours. Line them up for big chain bonuses!","TIPP • Explosive und elektrische Objekte reißen Nachbarn mit. Kettenreaktionen bringen große Boni!"),
		say("TIP • Blitz: a quick goal for score, energy and repair. Missing it costs nothing.","TIPP • Blitz: Kurzziel für Punkte, Energie und Reparatur. Verpassen kostet nichts."),
		say("TIP • Pick your next stop. Elite is harder but pays more; rest and forge make you stronger.","TIPP • Wähle deinen nächsten Halt. Elite ist härter, zahlt aber mehr; Rast und Schmiede machen dich stärker."),
		say("TIP • Each new sector has a mutator that changes the rules. You see it at the top.","TIPP • Jeder neue Sektor hat einen Mutator, der die Regeln ändert. Er steht oben."),
		say("TIP • Danger levels: Hardcore and Nightmare pay far more and give extra boss cores. No revive on Hardcore!","TIPP • Gefahrenstufen: Hardcore und Albtraum zahlen viel mehr und geben extra Bosskerne. Keine Wiederbelebung auf Hardcore!"),
		say("TIP • Your hero's ability is active this run. See it in the hero mastery card.","TIPP • Die Fähigkeit deines Helden ist in diesem Lauf aktiv. Details auf der Heldenkarte.")][id]
	tips_changed.emit(tips_seen)
	return true

# First run: five steps in a fixed order. A step ends when the player has done it (or after a while),
# so the numbers never jump. Overdrive waits for full energy, the boss step for the boss.
func _coach() -> void:
	var now := run.elapsed
	if coach_step<0:
		_coach_step(0)
	var shown := now-coach_since
	if run.boss_spawned:
		if coach_step<4:
			_coach_step(4)
		elif shown>=12.0:
			coach_text = ""
			coaching = false
	elif coach_step==0 and now>=5.0:
		_coach_step(1)
	elif coach_step==1 and (shown>=9.0 or shown>=1.5 and run.dash_cd>0.0):
		_coach_step(2)
	elif coach_step==2 and (shown>=9.0 or shown>=1.5 and run.pulse_cd>0.0):
		coach_step = 3
		coach_text = ""
	if coach_step==3:
		if coach_text=="" and run.energy>=100 and not coach_overdrive:
			_coach_step(3)
			coach_overdrive = true
		elif coach_text!="" and (now-coach_since>=10.0 or now-coach_since>=1.5 and run.overdrive_left>0.0):
			coach_text = ""
	var glow_on: Button = [null,dash_button,pulse_button,overdrive_button,null][coach_step] if coach_text!="" else null
	var pulse := 1.0+0.35*(0.5+0.5*sin(now*8.0))
	for button in [dash_button,pulse_button,overdrive_button]:
		button.modulate = Color(pulse,pulse,pulse) if button==glow_on else Color.WHITE

func _coach_step(step: int) -> void:
	coach_step = step
	coach_since = run.elapsed
	coach_pop = 1.0
	coach_text = [
		_steering_hint() if arena_3d!=null else say("Drag anywhere to move • smash everything to grow!","Irgendwo ziehen zum Bewegen • zerstöre alles, um zu wachsen!"),
		say("Tap DASH to ram through enemies","Tippe SPRINT, um Gegner zu rammen"),
		say("Surrounded? PULSE blasts everything nearby","Umzingelt? IMPULS sprengt alles in der Nähe"),
		say("Energy full! OVERDRIVE doubles your damage","Energie voll! OVERDRIVE verdoppelt deinen Schaden"),
		say("BOSS! Dodge the red zones, hit it when it's exposed","BOSS! Weiche roten Zonen aus, triff ihn, wenn er verwundbar ist")][step]
	feedback.text = coach_text

# Everything at the top left of the arena, one below the other: boss bar, tutorial, short-lived extras.
func _draw_top_left() -> void:
	if not run.running or run.choosing:
		return
	var y := 8.0
	if boss_hud.visible:
		y = boss_hud.position.y+boss_hud.size.y+6.0
	# Further down the combo plate needs its place on the right.
	var width := clampf(field.size.x-(200.0 if boss_hud.visible else 142.0),180.0,420.0)
	if coaching and coach_text!="":
		y += _draw_coach_card(y,width)+6.0
	var extras := _extras()
	for i in range(mini(extras.size(),1 if coaching else 3)):
		_draw_extra(extras[i],y,width)
		y += EXTRA_HEIGHT+5.0

const EXTRA_HEIGHT := 34.0

# Events, quick goals, stations: they come and go, so they lie on the arena. In the panel above they
# changed its height, and the whole arena jumped. Each entry: text, share of the time left, colour.
func _extras() -> Array:
	var list := []
	if run.defense and run.defense_focus>=0:
		var pad: Dictionary = run.defense_pads[run.defense_focus]
		var pad_cost := run.defense_pad_cost(run.defense_focus)
		var verb := (say("BUILD","BAUEN") if int(pad.level)==0 else say("UPGRADE","VERBESSERN"))+" "+(say("TESLA (hits 3)","TESLA (trifft 3)") if int(pad.get("type",0))==Rules.DEFENSE_TESLA else say("CANNON","KANONE"))
		list.append([say("%s: %d parts","%s: %d Teile") % [verb,pad_cost] if run.defense_parts>=pad_cost else say("%s: %d of %d parts","%s: %d von %d Teilen") % [verb,run.defense_parts,pad_cost],minf(1.0,float(run.defense_parts)/maxf(1.0,float(pad_cost))),Color("#ffd24d")])
	if run.blitz_kind>=0:
		var goal: int = 3 if run.blitz_kind==1 else int(Rules.BLITZ_GOALS[run.blitz_kind])
		var goal_text: String = [say("Smash %d/%d","Zerstöre %d/%d") % [mini(run.blitz_progress(),goal),goal] if run.blitz_kind==0 else "",say("Chain ×%d","Kette ×%d") % goal,say("Enemies %d/%d","Gegner %d/%d") % [mini(run.blitz_progress(),goal),goal] if run.blitz_kind==2 else "",say("No damage","Kein Schaden")][run.blitz_kind]
		list.append(["BLITZ • %s • %ds" % [goal_text,ceili(run.blitz_left)],run.blitz_left/float(Rules.BLITZ_TIME[run.blitz_kind]),Color("#7fd6ff")])
	if run.event_left>0:
		list.append([[say("METEOR STORM","METEORITENSTURM"),say("GOLD RUSH","GOLDRAUSCH"),say("POWER SURGE +50%","ENERGIESCHUB +50%"),say("BOUNTY +120/KILL","KOPFGELD +120")][clampi(run.event_type,0,3)]+" • %ds" % ceili(run.event_left),run.event_left/10.0,Color("#ffb347")])
	if run.station_focus>=0:
		var share := float(run.stations[run.station_focus].progress)/Rules.STATION_HOLD
		list.append([_station_name()+" • "+(say("CONTESTED","UMKÄMPFT") if run.station_contested else "%d%%" % roundi(100.0*share)),share,Color("#ff856d") if run.station_contested else _station_color()])
	if run.vault_until>0:
		list.append([say("VAULT • %ds","TRESOR • %ds") % ceili(run.vault_until-run.elapsed),(run.vault_until-run.elapsed)/20.0,Color("#ffd24d")])
	if run.vent_shutdown>0:
		list.append([say("VENTS OFF • %ds","ENERGIEZONEN AUS • %ds") % ceili(run.vent_shutdown),run.vent_shutdown/18.0,Color("#84ffc1")])
	elif run.cargo_jam>0:
		list.append([say("CARGO SLOW • %ds","LKW LANGSAM • %ds") % ceili(run.cargo_jam),run.cargo_jam/14.0,Color("#84ffc1")])
	return list

func _draw_extra(entry: Array, y: float, width: float) -> void:
	var font := ThemeDB.fallback_font
	var text := String(entry[0])
	var color: Color = entry[2]
	var text_size := TEXT_MIN
	var needed := font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,text_size).x
	if needed>width-22.0:
		text_size = maxi(13,floori(float(text_size)*(width-22.0)/needed))
		needed = width-22.0
	var box := Rect2(Vector2(8.0,y),Vector2(needed+22.0,EXTRA_HEIGHT))
	field.draw_rect(box,Color(0.03,0.06,0.10,0.86))
	field.draw_rect(Rect2(box.position,Vector2(4.0,box.size.y)),color)
	field.draw_rect(Rect2(box.position+Vector2(4.0,box.size.y-4.0),Vector2((box.size.x-4.0)*clampf(float(entry[1]),0.0,1.0),4.0)),color)
	field.draw_string(font,box.position+Vector2(13.0,22.0),text,HORIZONTAL_ALIGNMENT_LEFT,-1,text_size,Color.WHITE)

# Returns its height.
func _draw_coach_card(y: float, width: float) -> float:
	coach_pop = maxf(0.0,coach_pop-get_process_delta_time()*3.0)
	var font := ThemeDB.fallback_font
	var grow := 1.0+(0.0 if reduced else 0.08*coach_pop)
	var text_size := 19 if width>=260 else TEXT_MIN
	var text := coach_text.replace(" • ","\n")
	var text_height := font.get_multiline_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,width-24.0,text_size).y
	var height := 38.0+text_height
	var box := Rect2(Vector2(8.0,y),Vector2(width,height*grow))
	field.draw_rect(box,Color(0.03,0.06,0.10,0.92))
	field.draw_rect(box,Color(0.43,0.82,0.55,1.0),false,3.0)
	field.draw_string(font,box.position+Vector2(12,22),say("TUTORIAL %d/5","TUTORIAL %d/5") % (coach_step+1),HORIZONTAL_ALIGNMENT_LEFT,-1,15,Color("#6ed18d"))
	# Progress dots: done steps filled.
	for i in range(5):
		var dot := box.position+Vector2(box.size.x-14.0-float(4-i)*13.0,17.0)
		field.draw_circle(dot,4.0,Color("#6ed18d") if i<=coach_step else Color(1,1,1,0.25))
	field.draw_multiline_string(font,box.position+Vector2(12,30.0+font.get_ascent(text_size)),text,HORIZONTAL_ALIGNMENT_LEFT,box.size.x-24,text_size,-1,Color.WHITE)
	# Point down at the action button this step is about.
	var target: Button = [null,dash_button,pulse_button,overdrive_button,null][coach_step]
	if target!=null and target.visible:
		var tip_x := target.get_global_rect().get_center().x-field.get_global_rect().position.x
		var bob := 0.0 if reduced else 6.0*sin(run.elapsed*7.0)
		var tip := Vector2(tip_x,(field.size.y if arena_3d==null else target.get_global_rect().position.y-field.get_global_rect().position.y)-8.0+bob)
		field.draw_colored_polygon(PackedVector2Array([tip,tip+Vector2(-16,-22),tip+Vector2(16,-22)]),Color("#6ed18d"))
		field.draw_rect(Rect2(tip+Vector2(-6,-46),Vector2(12,26)),Color("#6ed18d"))
	return height

static func this_week() -> int:
	return int((today()+3)/7)

func _days_to_new_week() -> int:
	return 7-posmod(today()+3,7)

func _weekly_tiers_now() -> int:
	if int(weekly_state.get("week",-1))!=this_week():
		return 0
	var mask := int(weekly_state.get("tiers",0))
	return int(mask&1!=0)+int(mask&2!=0)+int(mask&4!=0)

static func today() -> int:
	return int(Time.get_unix_time_from_system()/86400.0)

func _buzz(ms: int) -> void:
	if haptics and not reduced and OS.has_feature("mobile"):
		Input.vibrate_handheld(ms)

func _in_view(at: Vector2, extent: float = 0.0) -> bool:
	# Presentation-only culling. Never modify simulation events or actors.
	if arena_3d!=null and visible_world.size!=Vector2.ZERO:
		return arena_3d.shows(at,extent)
	return visible_world.grow(maxf(0.0,extent)).has_point(at) or visible_world.size==Vector2.ZERO

func _visual_in_view(event: Dictionary) -> bool:
	var at: Vector2 = event.p
	var origin: Vector2 = event.get("from",at)
	var extent := maxf(32.0,float(event.r)*2.0)
	var bounds := Rect2(at,Vector2.ZERO).expand(origin).grow(extent)
	return visible_world.size==Vector2.ZERO or visible_world.intersects(bounds,true)

func _add_combat_visual(event: Dictionary) -> void:
	var kind := int(event.kind)
	# Essential combat feedback stays visible in low-effects mode.
	if reduced and kind not in [0,2,3,4,6,8,9]:
		return
	if not _visual_in_view(event):
		return
	var budget := 20 if reduced else 48
	if visuals.size()>=budget:
		visuals.pop_front()
	var copy: Dictionary = event.duplicate()
	copy.life = 0.65 if kind==7 or kind==2 or kind==6 else 0.32
	copy.max_life = copy.life
	visuals.append(copy)

func _spawn_debris(at: Vector2, extent: float) -> void:
	for i in range(4):
		if debris.size()>=56:
			debris.pop_front()
		var direction := Vector2.from_angle(fx_rng.randf_range(0,TAU))
		debris.append({"p":at,"v":direction*fx_rng.randf_range(90,240),"life":0.65,"angle":fx_rng.randf_range(0,TAU),"spin":fx_rng.randf_range(-6,6),"r":clampf(extent*0.12,4,11),"color":Color("#b7c8ce") if i%2==0 else Color("#dcaa6a")})

func _overdrive() -> void:
	run.activate_overdrive()
	_refresh()

func _dash() -> void:
	run.dash()
	_refresh()

func _pulse() -> void:
	run.pulse()
	_refresh()

func _compact(value: int) -> String:
	if value>=1000000:
		return "%.1fM" % (value/1000000.0)
	if value>=10000:
		return "%.1fK" % (value/1000.0)
	return str(value)

func _refresh() -> void:
	# Compact HUD: one punchy headline (time • score • form), one short line for extras.
	status.text = "%ds  •  %s" % [ceili(run.time_limit()-run.elapsed),say("%s POINTS","%s PUNKTE") % _compact(run.score)]
	stats.text = say("DODGE!","AUSWEICHEN!") if run.boss_warning>0 else ""
	dash_button.disabled = not run.running or run.choosing or run.dash_cd>0
	dash_button.text = say("DASH\nREADY","SPRINT\nBEREIT") if run.dash_cd<=0 else say("DASH\n%.1fs","SPRINT\n%.1fs") % run.dash_cd
	_bar_feedback()
	health.value = run.hp
	energy_bar.value = run.energy
	meter_row.visible = run.running or run.choosing or run.revive_offer
	hp_text.text = say("HP %d","LP %d") % ceili(run.hp)
	energy_text.text = say("ENERGY %d%%","ENERGIE %d%%") % run.energy
	var show_boss := run.boss_spawned and run.running and run.boss_health>0
	boss_hud.visible = show_boss
	boss_bar.visible = show_boss
	boss_title.visible = show_boss
	if show_boss:
		boss_bar.max_value = run.boss_max_health
		boss_bar.value = run.boss_health
		boss_title.text = say("THE OVERLORD • %d/3","DER OVERLORD • %d/3") % run.boss_phase if run.overlord else (say("GLITCH TYRANT • %d/3","GLITCH-TYRANN • %d/3") if run.region==5 else say("MAGMA TITAN • %d/3","MAGMATITAN • %d/3") if run.region==4 else say("FROST WARDEN • %d/3","FROSTWÄCHTER • %d/3") if run.region==3 else say("HARBOR LEVIATHAN • %d/3","HAFENLEVIATHAN • %d/3") if run.region==2 else say("REACTOR SENTINEL • %d/3","REAKTORWÄCHTER • %d/3") if run.region==1 else say("IRON COLOSSUS • %d/3","EISENKOLOSS • %d/3")) % run.boss_phase
		if run.weekly_boss:
			boss_title.text = say("WEEKLY BOSS • %d%%","WOCHENBOSS • %d%%") % roundi(100.0*run.weekly_fraction())
		if run.boss_recover>0:
			boss_title.text += say(" • EXPOSED"," • VERWUNDBAR")
		elif run.boss_warning>0:
			boss_title.text += say(" • DODGE"," • AUSWEICHEN")
	var names := [say("DEMOLISH BUILDINGS","GEBÄUDE ZERSTÖREN"),say("SMASH OBJECTS","OBJEKTE ZERSTÖREN"),say("DEFEAT ENEMIES","GEGNER BESIEGEN"),say("COLLECT REPAIR CELLS","REPARATURZELLEN SAMMELN"),say("INTERCEPT CARGO TRUCKS","TRANSPORTER ABFANGEN")]
	contract_label.text = say("CONTRACT COMPLETE • BOSS UNLOCKED","AUFTRAG ERFÜLLT • BOSS FREI") if run.contract_done else "%s %d/%d" % [names[run.contract],mini(run.contract_progress(),int(Rules.CONTRACT_GOALS[run.contract])),Rules.CONTRACT_GOALS[run.contract]]
	if run.dungeon:
		var relic_names: Array[String] = []
		for r in run.relics:
			relic_names.append(_relic_text(int(r)).get_slice("\n",0))
		contract_label.text += "\n" + say("FLOOR %d/%d","ETAGE %d/%d") % [run.region+1,run.expedition_length] + (" • " + ", ".join(relic_names) if not relic_names.is_empty() else "")
	if run.mutator>=0:
		contract_label.text += "\n" + twist_name(run.mutator) + (" + "+twist_name(run.mutator_two) if run.mutator_two>=0 else "")
	if run.combo>=3:
		stats.text = ("COMBO x%d" % run.combo) + ("   " + stats.text if stats.text!="" else "")
	if run.form>0:
		status.text += "  •  MK%d" % (run.form+1)
	if run.expert:
		status.text = say("EXPERT • ","EXPERTE • ")+status.text
	if run.survival:
		status.text = say("WAVE %d/6 • ","WELLE %d/6 • ") % run.survival_wave+status.text
		stats.text = say("BOSSES %d/3   %s","BOSSE %d/3   %s") % [run.survival_bosses,stats.text]
	if region_picker.selected==DUEL_MODE and run.running:
		status.text = say("PLAYER %d • ","SPIELER %d • ") % (duel_turn+1)+status.text
	if run.defense:
		status.text = (say("WAVE %d • ","WELLE %d • ") % maxi(1,run.defense_wave) if run.defense_endless else say("WAVE %d/5 • ","WELLE %d/5 • ") % maxi(1,run.defense_wave))+status.text
		contract_label.text = say("CORE %d%% • PARTS %d • ENEMIES %d","KERN %d%% • TEILE %d • GEGNER %d") % [ceili(run.defense_core_hp),run.defense_parts,run.defense_enemies_left()]
	if run.expedition:
		status.text = (say("SECTOR %d   ","SEKTOR %d   ") % (run.endless_depth+1) if run.endless else say("SECTOR %d/%d • ","SEKTOR %d/%d • ") % [run.stage()+1,run.expedition_length])+status.text
	# Combo and warning are shown on the arena. As a line up here they came and went and moved everything below.
	stats.visible = run.survival or not run.running
	overdrive_button.disabled = not run.running or run.choosing or run.energy<100 or run.overdrive_left>0.0
	overdrive_button.text = say("POWER %.1fs","POWER %.1fs") % run.overdrive_left if run.overdrive_left>0 else ("OVERDRIVE!" if run.energy>=100 else "OVERDRIVE\n%d%%" % run.energy)
	pulse_button.disabled = not run.running or run.choosing or run.pulse_cd > 0
	pulse_button.text = say("PULSE\nREADY","IMPULS\nBEREIT") if run.pulse_cd <= 0 else say("PULSE\n%.1fs","IMPULS\n%.1fs") % run.pulse_cd
	_refresh_meters()

func _refresh_meters() -> void:
	if pulse_meter==null:
		return
	# The full cooldown is taken from the moment it starts, so upgrades that shorten it show correctly.
	if run.pulse_cd<=0.0:
		pulse_full = 0.0
	elif run.pulse_cd>pulse_full:
		pulse_full = run.pulse_cd
	if run.dash_cd<=0.0:
		dash_full = 0.0
	elif run.dash_cd>dash_full:
		dash_full = run.dash_cd
	for meter in [pulse_meter,dash_meter,overdrive_meter]:
		meter.reduced = reduced
	pulse_meter.set_charge(1.0 if pulse_full<=0.0 else 1.0-run.pulse_cd/pulse_full)
	dash_meter.set_charge(1.0 if dash_full<=0.0 else 1.0-run.dash_cd/dash_full)
	if run.overdrive_left>0.0:
		overdrive_meter.set_charge(run.overdrive_left/maxf(run.OVERDRIVE_TIME,0.1),true)
	else:
		overdrive_meter.set_charge(float(run.energy)/100.0)

func _build_choice_overlay() -> void:
	choice_overlay = Control.new()
	choice_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(choice_overlay)
	choice_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var scrim := ColorRect.new()
	scrim.color = Color(0.02,0.04,0.08,0.55)
	scrim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	choice_overlay.add_child(scrim)
	scrim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scrim.add_to_group(SafeArea.BEHIND)
	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	choice_overlay.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	choice_panel = PanelContainer.new()
	choice_panel.add_theme_stylebox_override("panel",Art.panel(Color("#13233a"),Color("#7d6bd6"),20,3))
	center.add_child(choice_panel)
	choice_panel_col = VBoxContainer.new()
	choice_panel_col.add_theme_constant_override("separation",10)
	choice_panel.add_child(choice_panel_col)
	choice_hint = _label("",16)
	choice_hint.add_theme_color_override("font_color",Color("#b9c6e0"))
	choice_panel_col.add_child(choice_hint)
	choice_overlay.hide()

# on: choices float centred over the arena. off: back into the column (between sectors).
func _float_choices(on: bool) -> void:
	var parent: Container = choice_panel_col if on else choice_home
	if choice_box.get_parent()!=parent:
		choice_box.get_parent().remove_child(choice_box)
		parent.add_child(choice_box)
		parent.move_child(choice_box,0 if on else mini(choice_home_index,parent.get_child_count()-1))
	choice_box.size_flags_vertical = Control.SIZE_SHRINK_CENTER if on else Control.SIZE_SHRINK_END
	if not on:
		_clear_card_tags()
	if on:
		_fit_choice_panel()
		choice_hint.text = feedback.text
		choice_hint.visible = feedback.text!=""
	choice_overlay.visible = on and choice_box.visible

func _fit_choice_panel() -> void:
	var wide := size.x>=900 and size.x>size.y*1.1
	choice_panel.custom_minimum_size.x = minf(size.x-28.0,860.0 if wide else 520.0)

func _offer_tag(id: int) -> String:
	if id in range(8,14):
		return "FUSION"
	if id>=14:
		return say("EVOLUTION","EVOLUTION")
	if id in [0,1,6,7]:
		return say("WEAPON","WAFFE")
	if id==5:
		return say("SKILL","FÄHIGKEIT")
	return say("STATS","WERTE")

# Stat cards show what changes: current value and the value after picking.
func _offer_preview(id: int) -> String:
	match id:
		2: return "\n"+say("now %d » %d","jetzt %d » %d") % [roundi(run.damage),roundi(run.damage+12.0)]
		3: return "\n"+say("HP %d » %d","LP %d » %d") % [ceili(run.hp),ceili(minf(100.0,run.hp+40.0))]
		4: return "\n"+say("now %d » %d","jetzt %d » %d") % [roundi(run.speed),roundi(run.speed+38.0)]
		5: return ("\n"+say("ready in %.1fs » now","bereit in %.1fs » sofort") % run.pulse_cd) if run.pulse_cd>0.0 else ""
	return ""

func _clear_card_tags() -> void:
	for tag in card_tags:
		tag.text = ""

func _show_choices() -> void:
	choice_heading.text = say("CHOOSE UPGRADE","UPGRADE WÄHLEN")
	_reset_input()
	# Keep the paused arena visible above the cards so the choice has context.
	field.show()
	field.modulate = Color(0.55,0.55,0.62)
	choice_box.show()
	# Skills stay in place (disabled) so the arena does not jump in size behind the cards.
	for skill in [pulse_button,dash_button,overdrive_button]:
		skill.disabled = true
	set_process(false)
	var german_names := ["Plasma-Fächer • 3 Ziele","Kettenblitz • springt zwischen Zielen","Schwere Munition • +12 Schaden","Reparatur • +40 LP","Turbo • +Tempo","Impuls sofort laden","Orbit-Klingen • Nahbereich","Raketen • Flächenschaden","FUSION: Ionensturm\n4 Ziele • 3 Blitzsprünge","FUSION: Belagerungsraketen\nGrößere Explosionen • Gebäudebonus","FUSION: Klingenzyklon\nSchnellere Klingen • größerer Radius","FUSION: Plasma-Halo\nZusätzlicher Schadensring","FUSION: Donnerraketen\nBis zu 3 Ziele außerhalb der Explosion","FUSION: Orbitalsalve\nRaketen erzeugen zweite Druckwelle","Impulsreaktor • 5s • 115 Schaden • größerer Radius","Sprintmodul • 2,5s Abklingzeit"]
	var english_names := ["Plasma spread • 3 targets","Chain lightning • jumps between targets","Heavy rounds • +12 damage","Repair • +40 HP","Turbo • faster movement","Recharge pulse now","Orbit blades • close range","Rockets • splash damage","FUSION: Ion storm\n4 targets • 3 chain jumps","FUSION: Siege rockets\nLarger blasts • structure bonus","FUSION: Blade cyclone\nFaster blades • wider radius","FUSION: Plasma halo\nExtra outer damage ring","FUSION: Thunder rockets\nUp to 3 targets outside the blast","FUSION: Orbital salvo\nRockets trigger a second shockwave","Pulse reactor • 5s • 115 damage • larger radius","Dash module • 2.5s cooldown"]
	var icons := ["plasma","lightning","critical","repair","exhaust","pulse","orbit","rocket","lightning","rocket","orbit","plasma","lightning","shockwave","pulse","exhaust"]
	for shown in choice_buttons:
		shown.show()
	for i in range(3):
		var id: int = run.offers[i]
		choice_buttons[i].text = (german_names[id] if german else english_names[id])+_offer_preview(id)
		card_tags[i].text = _offer_tag(id)
		choice_buttons[i].icon = null
		AtlasSkin.icon(choice_buttons[i],icons[id],64)
		Art.action(choice_buttons[i],Color("#e9bf65") if id in range(8,14) else Color("#65bdf4") if id>=14 else Color("#bf98f0"))
		choice_buttons[i].add_theme_font_size_override("font_size",22)
	feedback.text = say("Choose one upgrade. Time paused.","Wähle ein Upgrade. Zeit pausiert.")
	_float_choices(true)
	_pop_choice_cards()
	sfx.play("levelup")

# Upgrade cards slide in one after another with a little overshoot (process is paused, tweens run).
func _pop_choice_cards() -> void:
	if reduced:
		return
	for i in range(3):
		var card: Button = choice_buttons[i]
		card.modulate.a = 0.0
		card.pivot_offset = card.size*0.5
		card.scale = Vector2(0.7,0.7)
		var tween := create_tween().set_parallel(true)
		tween.tween_property(card,"modulate:a",1.0,0.14).set_delay(0.06*i)
		tween.tween_property(card,"scale",Vector2.ONE,0.32).set_delay(0.06*i).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _show_revive() -> void:
	_reset_input()
	set_process(false)
	field.show()
	field.modulate = Color(0.5,0.42,0.45)
	choice_box.show()
	for skill in [pulse_button,dash_button,overdrive_button]:
		skill.disabled = true
	choice_heading.text = say("SECOND CHANCE?","ZWEITE CHANCE?")
	_clear_card_tags()
	# Without an ad provider the revive is simply free once per run; never claim an ad is shown.
	choice_buttons[0].text = say("REVIVE • WATCH AD","WIEDERBELEBEN • WERBUNG") if Ads.provider_ready() else say("REVIVE • once per run","WIEDERBELEBEN • einmal pro Lauf")
	choice_buttons[0].icon = null
	AtlasSkin.icon(choice_buttons[0],"pulse_icon",56)
	Art.action(choice_buttons[0],Color("#3fd174"))
	choice_buttons[1].text = say("NO THANKS","NEIN DANKE")
	choice_buttons[1].icon = null
	Art.action(choice_buttons[1],Color("#2f3f60"))
	choice_buttons[2].hide()
	feedback.text = say("Optional • you keep your loot either way.","Freiwillig • deine Beute behältst du so oder so.")
	_float_choices(true)

func _resume_after_revive() -> void:
	field.modulate = Color.WHITE
	choice_box.hide()
	for shown in choice_buttons:
		shown.show()
	if run.running:
		pulse_button.show()
		dash_button.show()
		overdrive_button.show()
		feedback.text = say("Back in action!","Zurück im Kampf!")
	set_process(true)

func _double_reward() -> void:
	double_button.disabled = true
	Ads.show_rewarded("double_coins",func(ok: bool) -> void:
		if ok:
			double_requested.emit()
		else:
			double_button.disabled = false)

func offer_double(coins: int) -> void:
	# Doubling is an ad reward only; without a provider it is not offered at all.
	if coins<=0 or not Ads.provider_ready():
		double_button.hide()
		return
	double_button.text = say("x2 COINS • WATCH AD (+%d)","x2 MÜNZEN • WERBUNG (+%d)") % coins
	double_button.disabled = false
	double_button.show()

func _choose(index: int) -> void:
	if run.revive_offer:
		if index==0:
			Ads.show_rewarded("revive",func(ok: bool) -> void:
				if ok:
					run.revive()
				else:
					run.decline_revive()
				_resume_after_revive())
		else:
			run.decline_revive()
			_resume_after_revive()
		return
	field.modulate = Color.WHITE
	if run.expedition_pending:
		if not run.advance_expedition(index):
			return
		visuals.clear()
		debris.clear()
		_reset_scene_fx()
		shake = 0.0
		damage_flash = 0.0
		start_button.hide()
		region_picker.hide()
		loadout_picker.hide()
		expert_toggle.hide()
		danger_button.hide()
		choice_box.hide()
		field.show()
		pulse_button.show()
		dash_button.show()
		overdrive_button.show()
		feedback.text = say("Floor %d: %s","Etage %d: %s") % [run.region+1,say(Rules.REGION_NAMES[run.region],REGION_NAMES_DE[run.region])] if run.dungeon else say("Sector %d: %s","Sektor %d: %s") % [run.region+1,say(Rules.REGION_NAMES[run.region],REGION_NAMES_DE[run.region])]
		_refresh()
		field.queue_redraw()
		set_process(true)
		return
	var selected: int = run.offers[index] if index>=0 and index<run.offers.size() else -1
	if not run.choose(index):
		return
	choice_box.hide()
	field.show()
	pulse_button.show()
	dash_button.show()
	overdrive_button.show()
	feedback.text = say("Weapon fusion active!","Waffenfusion aktiv!") if selected in range(8,14) else say("Upgrade equipped!","Upgrade aktiv!")
	_refresh()
	set_process(true)

const NODE_COLORS := {"fight":"#65bdf4","elite":"#e2556a","rest":"#3fd174","forge":"#e9bf65","treasure":"#bf98f0"}

func _node_text(node: Dictionary) -> String:
	var kinds := {"fight":say("BATTLE • +15 HP, +20 speed","KAMPF • +15 LP, +20 Tempo"),"elite":say("ELITE • harder, +1200, +10 dmg","ELITE • härter, +1200, +10 Schaden"),"rest":say("REST • +50 HP","RAST • +50 LP"),"forge":say("FORGE • +16 damage","SCHMIEDE • +16 Schaden"),"treasure":say("TREASURE • +900, energy","SCHATZ • +900, Energie")}
	var region_name: String = say(Rules.REGION_NAMES[int(node.region)],REGION_NAMES_DE[int(node.region)])
	return "%s\n%s" % [kinds[String(node.kind)],region_name]

func _choice_icon(index: int, art_name: String) -> void:
	choice_buttons[index].icon = null
	AtlasSkin.icon(choice_buttons[index],art_name,64)

# Endless has no end to draw a way to; every other multi-arena run shows where you are.
func _show_route() -> void:
	if run.endless:
		route_map.hide()
		return
	var kinds := {"fight":say("BATTLE","KAMPF"),"elite":say("ELITE","ELITE"),"rest":say("REST","RAST"),"forge":say("FORGE","SCHMIEDE"),"treasure":say("TREASURE","SCHATZ"),"boss":say("FINAL BOSS","ENDBOSS")}
	if run.adventure:
		route_map.show_route(run.adventure_map,Vector2i(run.adventure_row,run.adventure_col),run.adventure_options(),kinds)
		return
	var bosses: Array[Texture2D] = [boss_art,reactor_art,harbor_art,frost_warden_art,magma_boss_art,neon_boss_art]
	var steps: Array = []
	for i in range(run.expedition_length):
		steps.append([{"kind":"boss","art":bosses[i%bosses.size()]}])
	var next_region: int = mini(run.region+1,Rules.REGION_NAMES.size()-1)
	kinds["next"] = say("NEXT: %s","ALS NÄCHSTES: %s") % String(say(Rules.REGION_NAMES[next_region],REGION_NAMES_DE[next_region])).to_upper()
	route_map.show_route(steps,Vector2i(run.region,0),[0] as Array[int],kinds)

const RELIC_ART := ["icon_crystal_epic","gear_weapon","loot_coins","gear_thrusters","gear_shield","loot_energy","gear_armor","gear_reactor"]
const RELIC_COLORS := ["#e2556a","#ff9b54","#e9bf65","#65bdf4","#8fb6d9","#bf98f0","#3fd174","#ffd36b"]

func _relic_text(id: int) -> String:
	match id:
		0: return say("VAMPIRE FANG\n+3 HP per enemy kill","VAMPIRZAHN\n+3 LP pro besiegtem Gegner")
		1: return say("GLASS CANNON\n+35% damage, -20 HP","GLASKANONE\n+35% Schaden, -20 LP")
		2: return say("TREASURE LENS\n+20% coins, +50% dungeon loot","SCHATZLINSE\n+20% Münzen, +50% Dungeon-Beute")
		3: return say("SWIFT BOOTS\n+40 speed","FLINKE STIEFEL\n+40 Tempo")
		4: return say("GUARDIAN PLATE\n+10% protection","WÄCHTERPLATTE\n+10% Schutz")
		5: return say("OVERCHARGE\nFull energy, +8 damage","ÜBERLADUNG\nVolle Energie, +8 Schaden")
		6: return say("GIANT BELT\nGrow 12%, +15 HP","RIESENGÜRTEL\n12% größer, +15 LP")
		7: return say("PHOENIX FEATHER\nHeal to full","PHÖNIXFEDER\nVoll heilen")
	return ""

func _show_relic_choices() -> void:
	choice_heading.text = say("FLOOR %d CLEARED • CHOOSE A RELIC","ETAGE %d GESCHAFFT • RELIKT WÄHLEN") % run.expedition_clears
	for i in range(3):
		choice_buttons[i].visible = i<run.relic_offer.size()
		if i<run.relic_offer.size():
			choice_buttons[i].text = _relic_text(int(run.relic_offer[i]))
			_choice_icon(i,RELIC_ART[int(run.relic_offer[i])])
			Art.action(choice_buttons[i],Color(RELIC_COLORS[int(run.relic_offer[i])]))
	var owned: Array[String] = []
	for r in run.relics:
		owned.append(_relic_text(int(r)).get_slice("\n",0))
	feedback.text = say("Next floor is more dangerous. Each relic lasts the whole run.","Die nächste Etage ist gefährlicher. Jedes Relikt hält den ganzen Lauf.")
	if not owned.is_empty():
		feedback.text += "\n" + say("Your relics: %s","Deine Relikte: %s") % ", ".join(owned)

func _show_adventure_choices() -> void:
	var options: Array[int] = run.adventure_options()
	choice_heading.text = say("CHOOSE YOUR ROUTE • STAGE %d/%d","ROUTE WÄHLEN • ETAPPE %d/%d") % [run.adventure_row+2,run.expedition_length]
	for i in range(3):
		choice_buttons[i].visible = i<options.size()
		if i<options.size():
			var node: Dictionary = run.adventure_map[run.adventure_row+1][options[i]]
			choice_buttons[i].text = _node_text(node)
			_choice_icon(i,RouteMap.ICONS[String(node.kind)])
			Art.action(choice_buttons[i],Color(NODE_COLORS[String(node.kind)]))
	feedback.text = say("Choose your next stop.","Wähle deinen nächsten Halt.")
	_tip(TIP_ROUTE)

# During a run the message below the arena always takes two lines, so a longer tip does not move the arena.
func _steady_message(on: bool) -> void:
	var font := feedback.get_theme_font("font")
	feedback.custom_minimum_size.y = ceilf(2.0*font.get_height(feedback.get_theme_font_size("font_size"))) if on else 0.0
	feedback.vertical_alignment = VERTICAL_ALIGNMENT_CENTER if on else VERTICAL_ALIGNMENT_TOP

func _finish() -> void:
	set_process(false)
	_steady_message(false)
	_music("menu")
	for b in [dash_button,pulse_button,overdrive_button]:
		b.modulate = Color.WHITE
	_reset_input()
	boss_hud.hide()
	boss_bar.hide()
	boss_title.hide()
	pulse_button.hide()
	dash_button.hide()
	overdrive_button.hide()
	start_button.show()
	if run.expedition_pending:
		region_picker.hide()
		loadout_picker.hide()
		expert_toggle.hide()
		danger_button.hide()
		field.hide()
		_float_choices(false)
		choice_box.show()
		choice_heading.text = say("SECTOR %d CLEARED • SUPPLY DROP","SEKTOR %d GESCHAFFT • NACHSCHUB") % (run.region+1)
		var options := [say("REPAIR • +40 HP","REPARATUR • +40 LP"),say("HEAVY AMMO • +12 damage","SCHWERE MUNITION • +12 Schaden"),say("TURBO • +38 speed","TURBO • +38 Tempo")]
		for i in range(3):
			choice_buttons[i].show()
			choice_buttons[i].text = options[i]
			_choice_icon(i,["repair","critical","fx_thruster"][i])
			Art.action(choice_buttons[i],Color("#bf98f0"))
		_show_route()
		start_button.text = say("EXTRACT • BANK LOOT","EXTRAHIEREN • BEUTE SICHERN")
		status.text = say("SECTOR %d CLEARED • NEXT MAP +%d%%","SEKTOR %d GESCHAFFT • NÄCHSTE KARTE +%d%%") % [run.expedition_clears,roundi((Rules.endless_scale(run.endless_depth+1)-1.0)*100.0)] if run.endless else say("BOSS DEFEATED • %d/%d","BOSS BESIEGT • %d/%d") % [run.expedition_clears,run.expedition_length]
		stats.text = say("MASS %d • SCORE %d","MASSE %d • PUNKTE %d") % [run.mass,run.score]
		feedback.text = say("Choose supplies and continue, or secure your loot now.","Nachschub wählen und weiterkämpfen oder Beute jetzt sichern.")
		if run.endless:
			feedback.text = say("Next sector: bigger map, stronger enemies, you grow too. Or bank your loot."," Nächster Sektor: größere Karte, stärkere Gegner, du wächst mit. Oder Beute sichern.").strip_edges()
		if run.adventure:
			_show_adventure_choices()
		if run.dungeon:
			_show_relic_choices()
			status.text = say("FLOOR %d/%d CLEARED","ETAGE %d/%d GESCHAFFT") % [run.expedition_clears,run.expedition_length]
		feedback.text += say("\nExtract now: %s coins","\nJetzt extrahieren: %s Münzen") % _grouped(run.coin_payout())
		if run.dungeon:
			var loot_now: Dictionary = run.dungeon_loot()
			feedback.text += say(" • +%d scrap / +%d crystals"," • +%d Schrott / +%d Kristalle") % [int(loot_now.scrap)+run.expedition_clears*5,int(loot_now.crystals)+run.expedition_clears]
		elif run.expedition_length==5:
			feedback.text += say(" • %d crystals / %d scrap"," • %d Kristalle / %d Schrott") % [run.expedition_clears,run.expedition_clears*5]
		return
	choice_box.hide()
	field.show()
	region_picker.show()
	loadout_picker.show()
	_refresh_expert()
	start_button.text = say("PLAY AGAIN","NOCH EINMAL")
	workshop_button.show()
	_apply_newcomer()
	status.text = say("WEEKLY BOSS DEFEATED!","WOCHENBOSS BESIEGT!") if run.weekly_boss and run.won else say("WEEKLY BOSS: %d%% DAMAGE","WOCHENBOSS: %d%% SCHADEN") % roundi(100.0*run.weekly_fraction()) if run.weekly_boss else say("DUNGEON CLEARED!","DUNGEON GESCHAFFT!") if run.dungeon and run.won else say("SURVIVAL COMPLETE!","ÜBERLEBEN GESCHAFFT!") if run.survival and run.won else say("10 MINUTES HELD!","10 MINUTEN GEHALTEN!") if run.defense_endless and run.won else say("CORE FELL IN WAVE %d","KERN FIEL IN WELLE %d") % maxi(1,run.defense_wave) if run.defense_endless else say("CORE DEFENDED!","KERN VERTEIDIGT!") if run.defense and run.won else say("CORE DESTROYED","KERN ZERSTÖRT") if run.defense and run.defense_core_hp<=0.0 else say("EXPEDITION COMPLETE!","EXPEDITION ABGESCHLOSSEN!") if run.expedition and run.won else say("BOSS DEFEATED!","BOSS BESIEGT!") if run.won else say("LOOT SECURED!","BEUTE GESICHERT!") if run.expedition and run.extracted else say("RUN OVER","RUN BEENDET")
	if not result_sent:
		result_sent = true
		# Once per finished run: record the duel score and switch players.
		if region_picker.selected==DUEL_MODE:
			_duel_finish()
		# A boss win shows the boss you just beat; everything else keeps the banner.
		var region_boss: Texture2D = neon_boss_art if run.region==5 else magma_boss_art if run.region==4 else frost_warden_art if run.region==3 else harbor_art if run.region==2 else reactor_art if run.region==1 else boss_art
		var beaten: Texture2D = region_boss if run.won and run.boss_spawned and not run.defense else null
		if run.won and run.overlord:
			beaten = overlord_art
		result_image.texture = beaten if beaten!=null else victory_art if run.won or run.extracted else defeat_art
		for unlock in result_unlocks.get_children():
			unlock.queue_free()
		result_level.hide()
		result_stars.hide()
		result_stage = {}
		result_headline.text = status.text
		result_headline.add_theme_color_override("font_color",Color("#5ee38c") if run.won or run.extracted else Color("#ff7a7e"))
		result_new_best = run.score>best and run.score>0
		result_best_badge.text = say("NEW BEST!","NEUER REKORD!")
		result_best_badge.visible = result_new_best
		result_reward.text = say("MASS %d","MASSE %d") % run.mass
		result_reason.text = _result_reason()
		# The in-run lines (contract, blitz, vault) are stale now: show the record instead.
		contract_label.text = ""
		stats.text = say("BEST %d • WINS %d","REKORD %d • SIEGE %d") % [maxi(best,run.score),wins]
		for chip in result_chips.get_children():
			chip.queue_free()
		_show_result_card()
		# The result gets the room: settings for the next run come back with "Menu" or the mode picker.
		meter_row.hide()
		stage_row.hide()
		kit_preview.hide()
		expert_toggle.hide()
		danger_button.hide()
		field.queue_redraw()
		round_ended.emit()

func _new_duel(seed_value: int) -> void:
	duel_seed = seed_value
	duel_scores = [0,0]
	duel_career = career.duplicate(true)
	duel_hero = (hero_state as Dictionary).duplicate(true) if hero_state is Dictionary else {}
	var open: Array[int] = []
	for index in DUEL_ARENAS:
		if _mode_open(index):
			open.append(index)
	duel_arena = open[posmod(seed_value,open.size())] if not open.is_empty() else 0

func _duel_finish() -> void:
	duel_scores[duel_turn] = run.score
	if duel_turn==0:
		duel_turn = 1
		status.text = say("PLAYER 1: %s POINTS","SPIELER 1: %s PUNKTE") % _grouped(run.score)
		start_button.text = say("PLAYER 2: START","SPIELER 2: STARTEN")
		return
	duel_turn = 0
	var first: int = duel_scores[0]
	var second: int = duel_scores[1]
	status.text = say("PLAYER 1 WINS!","SPIELER 1 GEWINNT!") if first>second else say("PLAYER 2 WINS!","SPIELER 2 GEWINNT!") if second>first else say("DRAW!","UNENTSCHIEDEN!")
	start_button.text = say("NEW DUEL","NEUES DUELL")

func duel_arena_name() -> String:
	return String(_mode_info(duel_arena)[1])

func _result_reason() -> String:
	if region_picker.selected==DUEL_MODE:
		if duel_turn==1:
			return say("Hand the device to player 2: same arena (%s), same start.","Gib das Gerät an Spieler 2: gleiche Arena (%s), gleicher Start.") % duel_arena_name()
		return say("Player 1: %s • Player 2: %s","Spieler 1: %s • Spieler 2: %s") % [_grouped(duel_scores[0]),_grouped(duel_scores[1])]
	if run.weekly_boss:
		return say("Damage counts for this week's reward tiers. Better gear = more damage.","Schaden zählt für die Wochenstufen. Bessere Ausrüstung = mehr Schaden.")
	if run.defense_endless and not run.won:
		return say("Waves held: %d. Best: %d. Tip: max out teslas for crowds, cannons for brutes.","Gehaltene Wellen: %d. Rekord: %d. Tipp: Teslas gegen Massen, Kanonen gegen Brecher.") % [run.defense_waves_held(),maxi(defense_endless_best,run.defense_waves_held())]
	if run.defense and not run.won:
		if run.defense_core_hp<=0.0:
			return say("The core fell in wave %d. Tip: build turrets early and upgrade the ones facing the most enemies.","Der Kern fiel in Welle %d. Tipp: Früh Geschütze bauen und die an der Hauptseite verbessern.") % maxi(1,run.defense_wave)
		if run.hp<=0.0:
			return say("Destroyed! Let the turrets fight and dash out of crowds.","Zerstört! Lass die Geschütze kämpfen und sprinte aus Gedränge heraus.")
	var asked := ArenaLevels.recommended(maxi(run.arena_stage,run.mode_stage),run.mode_row) if run.arena_stage>0 or run.mode_stage>0 else 0
	if not run.won and not run.extracted and not run.expert and not progress.is_empty() and Power.total(progress)<asked:
		return say("Your power: %d, recommended: %d. Workshop and hero make you stronger for good.","Deine Kampfkraft: %d, empfohlen: %d. Werkstatt und Held machen dich dauerhaft stärker.") % [Power.total(progress),asked]
	if run.won and wins==0:
		return say("Tip: collect your rewards in the menu and get stronger for good in the workshop.","Tipp: Hol dir im Menü deine Belohnungen und werde in der Werkstatt dauerhaft stärker.")
	if run.won and not progress.is_empty() and not Unlocks.mode_unlocked(progress,11):
		return say("Next: the enemies of the next stage are tougher and pay more.","Weiter: Die nächste Stufe hat stärkere Gegner und zahlt mehr.")
	if run.won or run.extracted:
		return say("Next: try Expert, another arena or the Dungeon.","Weiter: Experte, eine andere Arena oder den Dungeon probieren.")
	if run.hp<=0.0:
		return say("Destroyed! Tip: dash through attacks and grab repair kits.","Zerstört! Tipp: Mit Sprint durch Angriffe und Reparaturen einsammeln.")
	if not run.boss_spawned:
		return say("Time up, the boss never came. Tip: finish the contract to call it early.","Zeit abgelaufen, der Boss kam nicht. Tipp: Auftrag erfüllen ruft ihn früher.")
	var left := roundi(100.0*run.boss_health/maxf(1.0,run.boss_max_health))
	return say("Time up, boss had %d%% left. Tip: upgrade your gear (Hero).","Zeit abgelaufen, Boss hatte noch %d%%. Tipp: Ausrüstung verbessern (Held).") % left


# Blue, the colour for buying, as soon as the coins are enough for the next level of any line.
func _refresh_workshop_button() -> void:
	var ready := false
	for level in progress.get("eater_workshop",[]):
		ready = ready or int(level)<Rules.WORKSHOP_MAX and int(progress.get("coins",0))>=Rules.workshop_cost(int(level))
	ready = ready or not progress.is_empty() and Rules.master_ready(progress)
	workshop_button.text = say("WORKSHOP • UPGRADE READY","WERKSTATT • UPGRADE BEREIT") if ready else say("WORKSHOP • PERMANENT UPGRADES","WERKSTATT • DAUERHAFTE UPGRADES")
	Art.action(workshop_button,Color("#3d9bff") if ready else Color("#2f3f60"))

func report(text: String, record: int, victories: int, reward: Dictionary = {}) -> void:
	_refresh_workshop_button()
	best = record
	wins = victories
	feedback.text = text
	if result_card.visible:
		if reward.is_empty():
			result_reward.text = text
		else:
			feedback.text = ""
			_fill_result_chips(reward)
			_fill_result_level(int(reward.get("xp_before",-1)),int(reward.get("xp_after",-1)))
			_fill_result_unlocks(reward.get("new_modes",[]))
			_show_stage_result(reward.get("stage",{}))
			# keep only extra lines (unlocks, medals); amounts are shown as chips
			var extra: PackedStringArray = []
			for line in text.split("\n"):
				if not line.begins_with("+"):
					extra.append(line)
			result_reward.text = "\n".join(extra)
		call_deferred("_fit_result_card")
		# Flow rows (chips) settle their height a frame later: measure again once they have.
		if is_inside_tree():
			get_tree().create_timer(0.12).timeout.connect(_fit_result_card)
	stats.text = say("BEST %d • WINS %d","REKORD %d • SIEGE %d") % [best,wins]

func _show_result_card() -> void:
	result_dim.show()
	result_card.show()
	_fit_result_card()
	result_card.pivot_offset = result_card.size*0.5
	result_card.scale = Vector2(0.82,0.82)
	result_card.modulate.a = 0.0
	var tween := create_tween().set_parallel(true)
	tween.tween_property(result_card,"scale",Vector2.ONE,0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_property(result_card,"modulate:a",1.0,0.2)
	tween.tween_method(func(v: float) -> void: result_score.text = _grouped(int(v)),0.0,float(run.score),0.9 if not reduced else 0.01).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)

# Small phones: the arena is short, so shrink and then drop the banner image before any line of
# the card (unlocks, event progress) would be cut off by the arena's clipping.
func _fit_result_card() -> void:
	if not result_card.visible:
		return
	var room := field.size.y-12.0
	# Never wider than the view (large interface on a small phone). Measured here and not once when
	# the card opens: the arena may get its final size a frame later or after a rotation.
	var half_width := minf(280.0,(result_card.get_parent() as Control).size.x*0.5-10.0)
	result_card.grow_horizontal = Control.GROW_DIRECTION_BOTH
	result_card.offset_left = -half_width
	result_card.offset_right = half_width
	var inner := maxf(120.0,(result_card.offset_right-result_card.offset_left)-40.0)
	for line in [result_headline,result_reason,result_best_badge,result_reward]:
		line.custom_minimum_size.x = inner
	# Start from the full card every time, so a second measurement can bring parts back.
	result_best_badge.visible = result_new_best
	_whole_reward_text()
	result_reward.visible = true
	result_image.visible = true
	result_level.visible = result_level.get_child_count()>0
	result_image.custom_minimum_size.y = 96
	result_reason.visible = result_reason.text!=""
	result_headline.visible = true
	_size_unlock_pictures(56.0)
	result_headline.add_theme_font_size_override("font_size",32)
	result_score.add_theme_font_size_override("font_size",52)
	if chain_chip!=null and is_instance_valid(chain_chip):
		chain_chip.visible = true
	# In a duel the hand-over line matters more than the record badge.
	var duel := region_picker.selected==DUEL_MODE
	if duel:
		result_best_badge.visible = false
	if _card_height(inner)>room:
		result_image.custom_minimum_size.y = 48
	if _card_height(inner)>room:
		result_image.visible = false
	if _card_height(inner)>room:
		result_headline.add_theme_font_size_override("font_size",24)
		result_score.add_theme_font_size_override("font_size",38)
	# Nice to know, but it opens a row of its own.
	if _card_height(inner)>room and chain_chip!=null and is_instance_valid(chain_chip):
		chain_chip.visible = false
	# The level row stays longest when something was gained; without a level-up it is the first to go.
	if _card_height(inner)>room and result_level.visible and not bool(result_level.get_meta("level_up",false)):
		result_level.visible = false
	if _card_height(inner)>room and not duel:
		result_reason.visible = false
	# Still too tall (small phone, many lines): fewer text lines first, then the record badge.
	var lines := result_reward.text.split("\n")
	for count in range(lines.size()-1,0,-1):
		if _card_height(inner)<=room:
			break
		_cut_reward_text(lines.slice(0,count))
	if _card_height(inner)>room:
		result_best_badge.visible = false
	if _card_height(inner)>room and not result_chips.get_children().is_empty():
		result_reward.visible = false
	# Phone on its side with large text: smaller pictures of the new modes, then no headline (stars and score stay).
	if _card_height(inner)>room:
		_size_unlock_pictures(34.0)
	if _card_height(inner)>room and not duel:
		result_headline.visible = false
	# Stars, level-up and new modes at once: the names of the modes have to do.
	if _card_height(inner)>room:
		_size_unlock_pictures(0.0)
	result_card.grow_vertical = Control.GROW_DIRECTION_BOTH
	var half := minf(_card_height(inner),room)*0.5
	result_card.offset_top = -half
	result_card.offset_bottom = half
	result_card.pivot_offset = result_card.size*0.5

# Lines are really taken out of the text: a label that only hides them (max_lines_visible) can keep
# reporting its old height, and the card then grew over the edge of the arena.
var reward_full := ""
var reward_cut := ""
func _cut_reward_text(lines: PackedStringArray) -> void:
	reward_cut = "\n".join(lines)
	result_reward.text = reward_cut

func _whole_reward_text() -> void:
	if reward_cut!="" and result_reward.text==reward_cut:
		result_reward.text = reward_full
	reward_cut = ""
	reward_full = result_reward.text

func _size_unlock_pictures(tall: float) -> void:
	for cell in result_unlocks.get_children():
		if cell is VBoxContainer:
			(cell.get_child(0) as Control).custom_minimum_size.y = tall
			(cell.get_child(0) as Control).visible = tall>0.0

# Height the card needs, measured from the fonts. Label minimum sizes are only refreshed while
# a label is visible and laid out, so a just-shown wrapped label reports a stale (huge) height.
func _card_height(inner: float) -> float:
	var col := result_card.get_child(0) as VBoxContainer
	var total := 0.0
	var shown := 0
	for child in col.get_children():
		var item := child as Control
		if item==null or not item.visible:
			continue
		total += _wrapped_height(item as Label,inner) if item is Label else _chips_height() if item==result_chips else item.get_combined_minimum_size().y
		shown += 1
	total += float(col.get_theme_constant("separation"))*float(maxi(0,shown-1))
	var panel := result_card.get_theme_stylebox("panel")
	return total+(panel.get_minimum_size().y if panel!=null else 0.0)

# Counted here as well: a grid only notices a frame later that one of its chips was hidden.
func _chips_height() -> float:
	var count := 0
	var tallest := 0.0
	for chip in result_chips.get_children():
		if not chip.is_queued_for_deletion() and (chip as Control).visible:
			count += 1
			tallest = maxf(tallest,(chip as Control).get_combined_minimum_size().y)
	var rows := ceili(float(count)/float(maxi(1,result_chips.columns)))
	return tallest*float(rows)+float(result_chips.get_theme_constant("v_separation"))*float(maxi(0,rows-1))

func _wrapped_height(label: Label, width: float) -> float:
	var font := label.get_theme_font("font")
	var font_size := label.get_theme_font_size("font_size")
	var line_height := font.get_height(font_size)
	if label.text=="":
		return line_height
	var height := font.get_multiline_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,width,font_size).y
	if label.max_lines_visible>0:
		height = minf(height,line_height*float(label.max_lines_visible))
	height += float(label.get_theme_constant("line_spacing"))*maxf(0.0,roundf(height/line_height)-1.0)
	return maxf(height,line_height)

func _hide_result_card() -> void:
	result_card.hide()
	if result_dim!=null:
		result_dim.hide()

static func _grouped(value: int) -> String:
	var digits := str(absi(value))
	var out := ""
	while digits.length()>3:
		out = " "+digits.substr(digits.length()-3)+out
		digits = digits.substr(0,digits.length()-3)
	return ("-" if value<0 else "")+digits+out

# Row in the stage table for the picked mode: the arena, a challenge mode, or -1 without stages.
const STAGE_MODES := {3:"adventure",6:"grand",10:"hunt",11:"dungeon",7:"survival",13:"defense"}
func _stage_region(index: int = -1) -> int:
	if index<0:
		index = region_picker.selected
	if STAGE_MODES.has(index):
		return ArenaLevels.REGIONS+ArenaLevels.MODES.find(STAGE_MODES[index])
	return _selected_region(index) if index in [0,1,2,4,5,NEON_MODE] else -1

func _refresh_stage_row() -> void:
	if stage_row==null:
		return
	var region := _stage_region()
	stage_row.visible = region_picker.visible and region>=0 and not result_card.visible
	if classic_td_button!=null:
		var show_link := region_picker.visible and region_picker.selected in [13,14] and not run.running
		if show_link!=classic_td_button.visible:
			classic_td_button.visible = show_link
			_responsive_layout()
	if region<0:
		return
	var open := ArenaLevels.open_stage(arena_levels,region)
	stage_pick = clampi(stage_pick,1,open)
	var twist := ArenaLevels.twist(region,stage_pick)
	stage_label.text = stage_name(stage_pick,true) if ArenaLevels.master(stage_pick)>0 else say("STAGE %d/%d","STUFE %d/%d") % [stage_pick,_shown_last(region)] + (" • "+twist_name(twist) if twist>=0 else "")
	_refresh_stage_power()
	stage_stars.set_stars(ArenaLevels.stars(arena_levels,region,stage_pick))
	stage_prev.disabled = stage_pick<=1
	stage_next.disabled = stage_pick>=open

# Own strength next to what the stage asks for: the reason to visit the workshop and the hero.
func _refresh_stage_power() -> void:
	stage_power.visible = not progress.is_empty() and not expert_toggle.button_pressed
	if not stage_power.visible:
		return
	var own := Power.total(progress)
	var asked := ArenaLevels.recommended(stage_pick,_stage_region())
	stage_power.text = say("Power %d • recommended %d","Kampfkraft %d • empfohlen %d") % [own,asked]
	stage_power.add_theme_color_override("font_color",Color("#8ff0b0") if own>=asked else Color("#ffd37c") if own*4>=asked*3 else Color("#ff9d7a"))

# "Stage 7", or "Master 3" for the stages after the last regular one.
func stage_name(stage: int, loud: bool = false) -> String:
	var master := ArenaLevels.master(stage)
	var text := say("Master %d","Meister %d") % master if master>0 else say("Stage %d","Stufe %d") % stage
	return text.to_upper() if loud else text

func _shown_last(row: int) -> int:
	return mini(ArenaLevels.last(row),ArenaLevels.MAX_STAGE)

# One rule per line, name and meaning.
func _rules_text(rules: Array) -> String:
	return "\n".join(rules.map(func(id) -> String: return twist_name(int(id))+": "+twist_text(int(id))))

# Rules of an arena stage or an endless sector (mutator numbers of core/world_eater.gd).
func twist_name(id: int) -> String:
	return [say("POWDER KEG","PULVERFASS"),say("STORM CELLS","GEWITTERZELLEN"),say("GIANTS","GIGANTEN"),say("FRENZY","RASEREI"),say("ELITE HUNT","ELITEJAGD"),say("METEOR RAIN","METEORREGEN"),"TURBO"][clampi(id,0,6)]

func twist_text(id: int) -> String:
	return [say("explosives everywhere","überall Sprengstoff"),say("batteries arc in chains","Batterien blitzen in Ketten"),say("bigger enemies, more mass","größere Gegner, mehr Masse"),say("more enemies, +50% kill score","mehr Gegner, +50% Punkte"),say("elites come early and often","Elitegegner kommen früh und oft"),say("lure enemies under the meteors","locke Gegner unter die Meteore"),say("everything is faster, you too","alles ist schneller, du auch")][clampi(id,0,6)]

# The line about the arena makes room for the rule of the stage, if it has one.
var region_text := ""
func _describe_stage() -> void:
	var region := _stage_region()
	var rules: Array = ArenaLevels.twists(region,stage_pick) if region>=0 else []
	contract_label.text = region_text if rules.is_empty() else _rules_text(rules)

func _step_stage(delta: int) -> void:
	stage_pick += delta
	_refresh_stage_row()
	_describe_stage()

func set_arena_levels(levels: Dictionary) -> void:
	arena_levels = ArenaLevels.clean(levels)
	_refresh_stage_row()

# Newest open stage when switching arenas: players usually want to push forward.
func _pick_newest_stage() -> void:
	var region := _stage_region()
	if region>=0:
		stage_pick = ArenaLevels.open_stage(arena_levels,region)
	_refresh_stage_row()

func _show_stage_result(stage_result: Dictionary) -> void:
	result_stage = stage_result
	if stage_result.is_empty():
		result_stars.hide()
		next_stage_button.hide()
		return
	# The big moment of an arena belongs into the headline, not into the small print.
	if ArenaLevels.master(int(stage_result.get("opened",0)))==1:
		result_headline.text = say("ARENA MASTERED!","ARENA GEMEISTERT!")
		result_headline.add_theme_color_override("font_color",Color("#ffd45a"))
	result_stars.show()
	result_stars.pop(int(stage_result.get("stars",0)),not reduced)
	var stage := int(stage_result.get("stage",1))
	var region := _stage_region()
	var has_next := int(stage_result.get("stars",0))>0 and region>=0 and stage<ArenaLevels.last(region) and ArenaLevels.open_stage(arena_levels,region)>stage
	next_stage_button.visible = has_next
	next_stage_button.text = stage_name(stage+1,true)+" »"
	# With a next stage waiting, "play again" steps back to a neutral colour.
	Art.action(start_button,Color("#34506e") if has_next else Color("#7ad59f"))
	start_button.text = say("RETRY %s","%s NOCHMAL") % stage_name(stage,true) if has_next or int(stage_result.get("stars",0))<3 else say("PLAY AGAIN","NOCH EINMAL")
	call_deferred("_fit_result_card")

func _play_next_stage() -> void:
	stage_pick += 1
	_refresh_stage_row()
	_start()

func _fill_result_unlocks(modes: Array) -> void:
	for unlock in result_unlocks.get_children():
		unlock.queue_free()
	if modes.is_empty():
		return
	var title := _label(say("NEW","NEU"),15)
	title.autowrap_mode = TextServer.AUTOWRAP_OFF
	title.custom_minimum_size.x = 34
	title.add_theme_color_override("font_color",Color("#ffcf5c"))
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result_unlocks.add_child(title)
	var shown := 0
	# A name may be as wide as its share of the row: one or two new modes need no small print.
	var card_width := minf(560.0,(result_card.get_parent() as Control).size.x-20.0)-40.0
	var name_room := maxf(92.0,(card_width-46.0)/float(clampi(modes.size(),1,4))-8.0)
	for index in modes:
		if shown>=4:
			break
		var info := _mode_info(int(index))
		var cell := VBoxContainer.new()
		cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cell.add_theme_constant_override("separation",0)
		var pic := TextureRect.new()
		pic.texture = info[0]
		pic.custom_minimum_size = Vector2(46,56)
		pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cell.add_child(pic)
		# Always the full name (a clipped "Frachthaf..." tells nobody what is new); long ones shrink.
		cell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var name := _label(String(info[1]),TEXT_MIN)
		name.autowrap_mode = TextServer.AUTOWRAP_OFF
		var name_width := name.get_theme_font("font").get_string_size(name.text,HORIZONTAL_ALIGNMENT_LEFT,-1,TEXT_MIN).x
		name.add_theme_font_size_override("font_size",clampi(int(TEXT_MIN*name_room/maxf(name_width,1.0)),12,TEXT_MIN))
		name.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cell.add_child(name)
		result_unlocks.add_child(cell)
		shown += 1
	if modes.size()>shown:
		var more := _label("+%d" % (modes.size()-shown),15)
		more.autowrap_mode = TextServer.AUTOWRAP_OFF
		more.custom_minimum_size = Vector2.ZERO
		more.mouse_filter = Control.MOUSE_FILTER_IGNORE
		result_unlocks.add_child(more)

# Hero level on the result card: the bar fills up, and a level-up names what it brought.
func _fill_result_level(before: int, after: int) -> void:
	for child in result_level.get_children():
		result_level.remove_child(child)
		child.queue_free()
	result_level.hide()
	if before<0 or after<=before:
		return
	var old_level := Hero.level({"xp":before})
	var level := Hero.level({"xp":after})
	var up := level>old_level
	result_level.set_meta("level_up",up)
	var title := _label(say("LEVEL UP! Hero level %d","LEVEL UP! Heldenstufe %d") % level if up else say("Hero level %d","Heldenstufe %d") % level,22 if up else 17)
	# One short line: a wrapping label reports a huge height until its first layout.
	title.autowrap_mode = TextServer.AUTOWRAP_OFF
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title.add_theme_color_override("font_color",Color("#ffd257") if up else Color("#cfe0f4"))
	if up:
		AtlasSkin.display(title)
	result_level.add_child(title)
	var bar := ProgressBar.new()
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(300,16)
	bar.max_value = 1.0
	bar.step = 0.001
	bar.add_theme_stylebox_override("background",_bar_box(Color("#192638"),Color("#58728a")))
	bar.add_theme_stylebox_override("fill",_bar_box(Color("#ffcf4d") if up else Color("#5aa9f5"),Color("#fff0b0") if up else Color("#c7e7ff")))
	result_level.add_child(bar)
	var floor_xp := Hero.level_xp(level)
	var share := 1.0 if level>=100 else float(after-floor_xp)/float(maxi(1,Hero.level_xp(level+1)-floor_xp))
	var from := 0.0 if up else clampf(float(before-floor_xp)/float(maxi(1,Hero.level_xp(level+1)-floor_xp)),0.0,1.0)
	bar.value = share
	if not reduced and is_inside_tree():
		bar.value = from
		bar.create_tween().tween_property(bar,"value",share,0.9).set_delay(0.5).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	for id in Skills.gained(old_level,level).slice(0,2):
		var line := HBoxContainer.new()
		line.alignment = BoxContainer.ALIGNMENT_CENTER
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		line.set_meta("skill",id)
		var icon := TextureRect.new()
		icon.texture = AtlasSkin.art(String(Skills.LIST[id].art))
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.custom_minimum_size = Vector2(36,36)
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		line.add_child(icon)
		var at_rank := Skills.rank(level,id)
		var name := _label((say("New skill: %s","Neue Fähigkeit: %s") % tr(String(Skills.LIST[id].name))) if at_rank==1 else (say("%s is now rank %d","%s ist jetzt Rang %d") % [tr(String(Skills.LIST[id].name)),at_rank]),18)
		name.autowrap_mode = TextServer.AUTOWRAP_OFF
		name.mouse_filter = Control.MOUSE_FILTER_IGNORE
		name.add_theme_color_override("font_color",Color("#8fe8b4"))
		line.add_child(name)
		result_level.add_child(line)
	result_level.show()

func _bar_box(fill: Color, edge: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.border_color = edge
	box.set_border_width_all(1)
	box.set_corner_radius_all(8)
	return box

var chain_chip: PanelContainer

func _fill_result_chips(reward: Dictionary) -> void:
	chain_chip = null
	for chip in result_chips.get_children():
		chip.queue_free()
	var chest_count := (2 if bool(reward.get("bonus_chest",false)) else 1) if bool(reward.get("chest",false)) else 0
	var rows := [["loot_coins",int(reward.get("coins",0)),Color("#ffd36b")],["loot_xp",int(reward.get("xp",0)),Color("#9ad7ff")],["chest_common",chest_count,Color("#e9eefb")],["loot_crystals",int(reward.get("crystals",0)),Color("#b9a4ff")],["loot_scrap",int(reward.get("scrap",0)),Color("#c9d3e6")],["boss_token",int(reward.get("cores",0)),Color("#ff9a5c")]]
	for row in rows:
		if int(row[1])<=0:
			continue
		var chip := PanelContainer.new()
		chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		chip.add_theme_stylebox_override("panel",AtlasSkin.card(Color("#18243d"),Color("#2f3f60"),14))
		var line := HBoxContainer.new()
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		chip.add_child(line)
		var tex: Texture2D = AtlasSkin.art(String(row[0])) if String(row[0])!="" else null
		if tex!=null:
			var icon := TextureRect.new()
			icon.texture = tex
			icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			icon.custom_minimum_size = Vector2(34,34)
			icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
			line.add_child(icon)
		var amount := _label("+"+_grouped(int(row[1])),20)
		amount.add_theme_color_override("font_color",row[2])
		amount.autowrap_mode = TextServer.AUTOWRAP_OFF
		amount.custom_minimum_size = Vector2.ZERO
		line.add_child(amount)
		result_chips.add_child(chip)
	if run.best_chain>=3:
		chain_chip = PanelContainer.new()
		chain_chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		chain_chip.add_theme_stylebox_override("panel",AtlasSkin.card(Color("#2a1d14"),Color("#ff9a3d"),14))
		var chain_label := _label(say("Best chain ×%d","Beste Kette ×%d") % run.best_chain,20)
		chain_label.add_theme_color_override("font_color",Color("#ffb766"))
		chain_label.autowrap_mode = TextServer.AUTOWRAP_OFF
		chain_label.custom_minimum_size = Vector2.ZERO
		chain_chip.add_child(chain_label)
		result_chips.add_child(chain_chip)
	var live := 0
	for chip in result_chips.get_children():
		if not chip.is_queued_for_deletion():
			live += 1
	result_chips.columns = clampi(live,1,3)
	_pop_chips()

# Reward chips pop in one after another instead of appearing all at once.
# The score line punches up on big jumps (boss hits, kills in a combo, cargo).
var shown_score := 0
# Bars react: losing HP flashes the bar red, every chunk of boss damage flashes the boss bar.
var shown_hp := 100.0
var shown_boss := 0.0
func _bar_feedback() -> void:
	if reduced or not run.running:
		shown_hp = run.hp
		shown_boss = run.boss_health
		return
	if run.hp<shown_hp-0.5:
		health.modulate = Color(2.2,0.6,0.6)
		hp_text.add_theme_color_override("font_color",Color("#ff6a5a"))
		var tween := create_tween().set_parallel(true)
		tween.tween_property(health,"modulate",Color.WHITE,0.35)
		tween.tween_callback(hp_text.remove_theme_color_override.bind("font_color")).set_delay(0.35)
	if run.boss_spawned and run.boss_max_health>0.0 and shown_boss-run.boss_health>run.boss_max_health*0.012:
		boss_bar.modulate = Color(1.9,1.9,1.9)
		create_tween().tween_property(boss_bar,"modulate",Color.WHITE,0.2)
	shown_hp = run.hp
	shown_boss = run.boss_health
# Automatic effect level: if a device stays below ~33 FPS, the costly glow/pop layers switch off
# until it is smooth again (hysteresis, so it does not flip every second).
const FX_LITE_ON := 0.030
const FX_LITE_OFF := 0.021
var fx_lite := false
var frame_average := 0.016
func _track_frame(delta: float) -> void:
	frame_average = lerpf(frame_average,clampf(delta,0.0,0.1),0.03)
	if not fx_lite and frame_average>FX_LITE_ON:
		fx_lite = true
	elif fx_lite and frame_average<FX_LITE_OFF:
		fx_lite = false
func _score_punch() -> void:
	if not run.running:
		shown_score = run.score
		return
	if run.score-shown_score>=400 and not reduced:
		status.pivot_offset = status.size*0.5
		status.scale = Vector2(1.0,1.0)*(1.0+clampf(float(run.score-shown_score)/4000.0,0.08,0.28))
		var tween := create_tween()
		tween.tween_property(status,"scale",Vector2.ONE,0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	shown_score = run.score

func _pop_chips() -> void:
	if reduced:
		return
	var i := 0
	for chip in result_chips.get_children():
		if chip.is_queued_for_deletion():
			continue
		var c := chip as Control
		c.modulate.a = 0.0
		c.scale = Vector2(0.4,0.4)
		c.pivot_offset = c.get_combined_minimum_size()*0.5
		var tween := create_tween().set_parallel(true)
		tween.tween_property(c,"modulate:a",1.0,0.18).set_delay(0.35+0.12*i)
		tween.tween_property(c,"scale",Vector2.ONE,0.4).set_delay(0.35+0.12*i).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		i += 1

# Mode sheet: big illustrated cards, grouped. region_picker stays the single source of the choice.
const MODE_GROUPS := [[0,1,2,4,5,16],[13,14,15,12,11,8,9,10,7,3,6]]

func _mode_info(index: int) -> Array:
	match index:
		0: return [boss_art,say("Scrapyard","Schrottplatz"),say("Boss: Iron Colossus","Boss: Eisenkoloss")]
		1: return [reactor_art,say("Reactor Complex","Reaktorkomplex"),say("Boss: Reactor Sentinel","Boss: Reaktorwächter")]
		2: return [harbor_art,say("Cargo Harbor","Frachthafen"),say("Boss: Harbor Leviathan","Boss: Hafenleviathan")]
		3: return [form_art[0] if not form_art.is_empty() else player_art,say("Adventure","Abenteuer"),say("Pick your route • 4 stages • best %d","Route wählen • 4 Etappen • Rekord %d") % expedition_best]
		4: return [frost_warden_art,say("Frost Foundry","Frostgießerei"),say("Boss: Frost Warden","Boss: Frostwächter")]
		5: return [magma_boss_art,say("Magma Forge","Magmaschmiede"),say("Boss: Magma Titan","Boss: Magmatitan")]
		16: return [neon_boss_art,say("Neon City","Neon-Stadt"),say("Boss: Glitch Tyrant","Boss: Glitch-Tyrann")]
		6: return [form_art[2] if form_art.size()>2 else player_art,say("Grand Expedition","Großexpedition"),say("5 arenas • best %d","5 Arenen • Rekord %d") % grand_best]
		13: return [AtlasSkin.art("reactor_core",reactor_art),say("Defense","Verteidigung"),say("Tower defense • 5 waves • best wave %d/5","Tower Defense • 5 Wellen • beste Welle %d/5") % defense_wave_best]
		15: return [form_art[1] if form_art.size()>1 else player_art,say("Duel","Duell"),say("2 players • one device • same arena","2 Spieler • ein Gerät • gleiche Arena")]
		14: return [AtlasSkin.art("beam_emitter",reactor_art),say("Endless Defense","Endlose Verteidigung"),say("Waves never stop • best wave %d","Wellen ohne Ende • beste Welle %d") % defense_endless_best]
		7: return [guard_art,say("Survival","Überleben"),say("180 s of waves • best %d","180 s Wellen • Rekord %d") % survival_best]
		8: return [overlord_art if overlord_art!=null else boss_art,say("Endless","Endlos"),say("Grow forever • best sector %d","Wachse ewig • bester Sektor %d") % endless_best]
		10: return [magma_boss_art,say("Boss Hunt","Bossjagd"),say("5 bosses back to back • best %d","5 Bosse am Stück • Rekord %d") % hunt_best]
		12: return [[boss_art,reactor_art,harbor_art,frost_warden_art,magma_boss_art][Rules.weekly_boss_region(this_week())],say("Weekly Boss","Wochenboss"),say("Rewards this week %d/3","Belohnungen diese Woche %d/3") % _weekly_tiers_now()]
		11: return [vault_art if vault_art!=null else boss_art,say("Dungeon","Dungeon"),say("5 floors • relics • deepest %d/5","5 Etagen • Relikte • tiefste %d/5") % dungeon_floors]
		9: return [AtlasSkin.art("icon_boss_emblem",boss_art),say("Daily Endless","Täglich Endlos"),say("Same map for everyone today","Heute für alle dieselbe Karte")]
	return [null,"",""]

func _build_mode_sheet() -> void:
	mode_sheet = PanelContainer.new()
	mode_sheet.add_theme_stylebox_override("panel",AtlasSkin.card(Color(0.04,0.06,0.11,0.98),Color("#2f3f60"),0))
	add_child(mode_sheet)
	mode_sheet.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	mode_sheet.add_child(scroll)
	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.add_theme_constant_override("separation",12)
	scroll.add_child(column)
	var top := HBoxContainer.new()
	column.add_child(top)
	var heading := Label.new()
	heading.text = say("CHOOSE MODE","MODUS WÄHLEN")
	heading.add_theme_font_size_override("font_size",32)
	heading.add_theme_color_override("font_color",Color("#ffe09b"))
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	AtlasSkin.display(heading)
	top.add_child(heading)
	var close := _button("",Color("#e3504a"))
	close.icon = Art.close_icon()
	close.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	close.pressed.connect(_close_mode_sheet)
	top.add_child(close)
	for g in range(MODE_GROUPS.size()):
		var section := Label.new()
		section.text = say("ARENAS • defeat the boss","ARENEN • besiege den Boss") if g==0 else say("CHALLENGES","HERAUSFORDERUNGEN")
		section.add_theme_font_size_override("font_size",18)
		section.add_theme_color_override("font_color",Color("#9fb0cf"))
		column.add_child(section)
		var grid := GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation",10)
		grid.add_theme_constant_override("v_separation",10)
		column.add_child(grid)
		for index in MODE_GROUPS[g]:
			var card := Button.new()
			card.custom_minimum_size = Vector2(0,176)
			card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			card.pressed.connect(_pick_mode.bind(index))
			grid.add_child(card)
			var inner := VBoxContainer.new()
			inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
			inner.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT,Control.PRESET_MODE_MINSIZE,10)
			card.add_child(inner)
			var picture := TextureRect.new()
			picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			picture.custom_minimum_size = Vector2(0,64)
			picture.size_flags_vertical = Control.SIZE_EXPAND_FILL
			picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
			inner.add_child(picture)
			var title := Label.new()
			title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			title.add_theme_font_size_override("font_size",22)
			title.mouse_filter = Control.MOUSE_FILTER_IGNORE
			AtlasSkin.display(title)
			inner.add_child(title)
			var sub := Label.new()
			sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			sub.add_theme_font_size_override("font_size",TEXT_MIN)
			sub.add_theme_color_override("font_color",Color("#b9c6e0"))
			sub.mouse_filter = Control.MOUSE_FILTER_IGNORE
			inner.add_child(sub)
			# Which stage is open here, in the corner of the picture.
			var reached := Label.new()
			reached.add_theme_font_size_override("font_size",TEXT_MIN)
			reached.add_theme_color_override("font_color",Color("#e6bc69"))
			reached.mouse_filter = Control.MOUSE_FILTER_IGNORE
			reached.position = Vector2(12,8)
			card.add_child(reached)
			mode_cards[index] = [card,picture,title,sub,reached]
	mode_sheet.hide()

func _open_mode_sheet() -> void:
	region_picker.get_popup().call_deferred("hide")
	if run.running:
		return
	if mode_sheet==null:
		_build_mode_sheet()
	for index in mode_cards:
		var parts: Array = mode_cards[index]
		parts[0].visible = arena_3d==null or index in MODES_3D
		var info := _mode_info(index)
		parts[1].texture = info[0]
		parts[2].text = info[1]
		parts[3].text = info[2]
		var open := _mode_open(index)
		parts[0].disabled = not open
		parts[0].modulate = Color.WHITE if open else Color(1,1,1,0.45)
		if not open:
			var need := Unlocks.mode_requirement(index)
			parts[3].text = say("Unlocks after %d wins","Frei nach %d Siegen") % need if need>1 else say("Unlocks after your first win","Frei nach deinem ersten Sieg")
			if index==14:
				parts[3].text = say("Win Defense once to unlock","Gewinne einmal Verteidigung")
		var row := _stage_region(index)
		parts[4].visible = open and row>=0
		if row>=0:
			var open_now := ArenaLevels.open_stage(arena_levels,row)
			parts[4].text = stage_name(open_now,true) if ArenaLevels.master(open_now)>0 else "%d/%d" % [open_now,_shown_last(row)]
		var selected: bool = index==region_picker.selected
		var accent := Color("#3fd174") if selected else Color("#2f3f60")
		for state in ["normal","hover","pressed","focus"]:
			parts[0].add_theme_stylebox_override(state,AtlasSkin.card(Color("#1b2a45") if selected else Color("#16213a"),accent,18))
	mode_sheet.show()
	mode_sheet.move_to_front()

func _mode_open(index: int) -> bool:
	return progress.is_empty() or Unlocks.mode_unlocked(progress,index)

# First runs: hide kits, expert and workshop until they mean something.
func _apply_newcomer() -> void:
	if progress.is_empty():
		return
	if not Unlocks.feature_unlocked(progress,"kits"):
		loadout_picker.hide()
	if not Unlocks.feature_unlocked(progress,"workshop"):
		workshop_button.hide()
	if Unlocks.wins(progress)==0:
		expert_toggle.hide()
		danger_button.hide()

func _close_mode_sheet() -> void:
	if mode_sheet!=null:
		mode_sheet.hide()

func _pick_mode(index: int) -> void:
	region_picker.select(index)
	_preview_region(index)
	_close_mode_sheet()

# MENU during a live run pauses first, so a stray tap never throws a run away.
# Upgrade cards and the revive offer count as live too: they pause instead of ending the run.
func _menu_pressed() -> void:
	if visible and run.running and not paused_run and (is_processing() or run.choosing or run.revive_offer):
		_pause_run()
		return
	_leave()

func _leave() -> void:
	# Never drop earned rewards on the way out: a won run still in its slow-motion outro is
	# finished and paid, and loot between arenas is secured like the extract button does.
	if visible and not run.running and not run.settled:
		if run.expedition_pending:
			run.extract_expedition()
		outro_left = 0.0
		_finish()
	paused_run = false
	duel_turn = 0
	if pause_card!=null:
		pause_card.hide()
	run.cancel()
	set_process(false)
	sfx.stop()
	_reset_input()
	hide()
	closed.emit()

func _fx(name: String, at: Vector2, extent: float, opacity: float = 1.0) -> void:
	var tex: Texture2D = fx_art.get(name)
	if tex!=null:
		_sprite(tex,at,extent,Color(1,1,1,clampf(opacity,0,1)))

func _fx_direction(name: String, at: Vector2, angle: float, extent: float, opacity: float = 1.0) -> void:
	var tex: Texture2D = fx_art.get(name)
	if tex==null:
		return
	field.draw_set_transform(camera+at*zoom,angle,Vector2.ONE*zoom)
	_sprite(tex,Vector2.ZERO,extent,Color(1,1,1,clampf(opacity,0,1)))
	field.draw_set_transform(camera,0,Vector2.ONE*zoom)

func _sprite(tex: Texture2D, at: Vector2, extent: float, tint: Color = Color.WHITE) -> void:
	if tex==null:
		return
	var source_size := tex.get_size()
	if source_size.x<=0 or source_size.y<=0:
		return
	var display := source_size*(extent/maxf(source_size.x,source_size.y))
	field.draw_texture_rect(tex,Rect2(at-display*0.5,display),false,tint)

# Neon City hazard: a square laser cage. Dim posts while off, blinking outline as a warning,
# bright crossing beams while it burns.
func _draw_laser_grid(at: Vector2, hot: bool, warning: bool) -> void:
	var r := Rules.VENT_RADIUS
	var corners := [at+Vector2(-r,-r),at+Vector2(r,-r),at+Vector2(r,r),at+Vector2(-r,r)]
	var blink := warning and int(run.elapsed*8.0)%2==0
	field.draw_rect(Rect2(at-Vector2(r,r),Vector2(r,r)*2.0),Color(1.0,0.31,0.85,0.16 if hot else 0.06))
	if hot:
		for k in range(5):
			var t := -r+float(k)*r*0.5
			var wobble := 0.0 if reduced else sin(run.elapsed*30.0+float(k))*2.0
			field.draw_line(at+Vector2(-r,t+wobble),at+Vector2(r,t-wobble),Color(1.0,0.35,0.85,0.45),10.0,true)
			field.draw_line(at+Vector2(-r,t+wobble),at+Vector2(r,t-wobble),Color("#ffd6f6"),3.0,true)
			field.draw_line(at+Vector2(t-wobble,-r),at+Vector2(t+wobble,r),Color(0.2,0.85,1.0,0.45),10.0,true)
			field.draw_line(at+Vector2(t-wobble,-r),at+Vector2(t+wobble,r),Color("#d6f8ff"),3.0,true)
	else:
		var edge := Color("#ffce69") if blink else Color("#5a4a9a")
		for i in range(4):
			field.draw_line(corners[i],corners[(i+1)%4],edge,3.0,true)
	for corner in corners:
		field.draw_circle(corner,11.0,Color("#2a2148"))
		field.draw_circle(corner,6.0,Color("#ff4fd8") if hot else Color("#2fd8ff") if warning else Color("#4a3f7a"))

func _station_name() -> String:
	match run.region:
		0: return say("RECYCLER","RECYCLER")
		1: return say("POWER RELAY","ENERGIERELAIS")
		3: return say("HEAT RELAY","WÄRMERELAIS")
		4: return say("COOLING RELAY","KÜHLRELAIS")
		5: return say("GRID HACK","GITTER-HACK")
		_: return say("CARGO CONTROL","FRACHTKONTROLLE")

func _station_reward() -> String:
	match run.region:
		0: return say("+6 damage • +20 energy","+6 Schaden • +20 Energie")
		1: return say("Vents off 12s • +35 energy","Energiezonen 12s aus • +35 Energie")
		3: return say("Freeze vents off 15s • +15 HP","Eisfontänen 15s aus • +15 LP")
		4: return say("Vents off 18s • +25 energy","Lavazonen 18s aus • +25 Energie")
		5: return say("Laser grids off 16s • +4 damage • +30 energy","Lasergitter 16s aus • +4 Schaden • +30 Energie")
		_: return say("Trucks slowed 14s • +20 HP","LKW 14s langsamer • +20 LP")

func _station_color() -> Color:
	return Color("#ff8be8") if run.region==5 else Color("#ffd179") if run.region in [0,3] else Color("#81e5ff") if run.region==1 else Color("#b2ffc0")

# Text in the world: always the same size on the screen, however far the camera is away.
func _world_caption(at: Vector2, text: String, color: Color) -> void:
	# The preview before a run is a small picture; captions would only run into each other there.
	if not run.running and not paused_run:
		return
	var font := ThemeDB.fallback_font
	var text_size := roundi(float(TEXT_MIN)/maxf(zoom,0.3))
	var width := font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,text_size).x
	at.x -= width*0.5
	field.draw_string_outline(font,at,text,HORIZONTAL_ALIGNMENT_LEFT,-1,text_size,6,Color("#12202a"))
	field.draw_string(font,at,text,HORIZONTAL_ALIGNMENT_LEFT,-1,text_size,color)

func _station_caption(i: int) -> String:
	return say("USED","BENUTZT") if bool(run.stations[i].used) else say("OFFLINE","OFFLINE") if run.elapsed<6.0 else say("CONTESTED","UMKÄMPFT") if run.station_focus==i and run.station_contested else _station_name()

func _pad_caption(i: int) -> String:
	var pad: Dictionary = run.defense_pads[i]
	var level := int(pad.level)
	var kind_name := say("TESLA","TESLA") if int(pad.get("type",0))==Rules.DEFENSE_TESLA else say("CANNON","KANONE")
	return kind_name+" "+(say("MAX","MAX") if level>=Rules.DEFENSE_COSTS.size() else ("%s %d" % [say("BUILD","BAUEN") if level==0 else "Lv%d»%d" % [level,level+1],run.defense_pad_cost(i)]))

func _draw_stations() -> void:
	var color := _station_color()
	var art: Texture2D = NEON_RELAY_ART if run.region==5 else MAGMA_RELAY_ART if run.region==4 else FROST_RELAY_ART if run.region==3 else AtlasSkin.art("crusher" if run.region==0 else "console" if run.region==1 else "shipping_crate")
	var font := ThemeDB.fallback_font
	for i in range(run.stations.size()):
		var station: Dictionary = run.stations[i]
		var at: Vector2 = station.p
		if not Rect2(-Vector2.ONE*100,field.size+Vector2.ONE*200).has_point(at*zoom+camera):
			continue
		var used: bool = station.used
		var ready := run.elapsed>=6.0
		var active_color := Color("#72858b") if used or not ready else color
		var focus := run.station_focus==i
		if ready and not used:
			_light(at,Rules.STATION_RADIUS*3.0,active_color)
		field.draw_circle(at,Rules.STATION_RADIUS,Color(active_color,0.12))
		field.draw_arc(at,Rules.STATION_RADIUS,0,TAU,40,Color(active_color,0.85),3,true)
		if focus:
			field.draw_arc(at,Rules.STATION_RADIUS+7,-PI*0.5,-PI*0.5+TAU*float(station.progress)/Rules.STATION_HOLD,40,Color("#ff856d") if run.station_contested else color,6,true)
		_sprite(art,at,58,Color(0.65,0.72,0.76) if used else Color.WHITE)
		var caption := _station_caption(i)
		_world_caption(at+Vector2(0,Rules.STATION_RADIUS+4.0+17.0/maxf(zoom,0.3)),caption,active_color)

func _draw_defense() -> void:
	var font := ThemeDB.fallback_font
	var core_color := Color("#5fd4ff") if run.defense_core_hp>35.0 else Color("#ff6f5e")
	_light(run.defense_core,Rules.DEFENSE_CORE_RADIUS*4.0,core_color)
	field.draw_circle(run.defense_core,Rules.DEFENSE_CORE_RADIUS+18.0,Color(core_color,0.14))
	field.draw_arc(run.defense_core,Rules.DEFENSE_CORE_RADIUS+18.0,-PI*0.5,-PI*0.5+TAU*run.defense_core_hp/Rules.DEFENSE_CORE_HP,48,core_color,7,true)
	_sprite(AtlasSkin.art("reactor_core",reactor_art),run.defense_core,Rules.DEFENSE_CORE_RADIUS*1.6)
	for i in range(run.defense_pads.size()):
		var pad: Dictionary = run.defense_pads[i]
		var at: Vector2 = pad.p
		var level := int(pad.level)
		var focus := run.defense_focus==i
		var cost := run.defense_pad_cost(i)
		var affordable := level<Rules.DEFENSE_COSTS.size() and run.defense_parts>=cost
		var color := Color("#ffd24d") if affordable else (Color("#8fb8ff") if int(pad.get("type",0))==Rules.DEFENSE_TESLA else Color("#62d28a")) if level>0 else Color("#7d8fa8")
		if level>0 and (focus or not run.running):
			field.draw_arc(at,run.defense_turret_range(level),0,TAU,64,Color(color,0.28),2,true)
		field.draw_circle(at,Rules.DEFENSE_PAD_RADIUS,Color(color,0.14))
		field.draw_arc(at,Rules.DEFENSE_PAD_RADIUS,0,TAU,40,Color(color,0.9),4 if affordable else 3,true)
		if focus and float(pad.progress)>0.0:
			field.draw_arc(at,Rules.DEFENSE_PAD_RADIUS+8,-PI*0.5,-PI*0.5+TAU*float(pad.progress)/Rules.DEFENSE_BUILD_TIME,40,Color("#ffffff"),6,true)
		if level>0:
			_sprite(AtlasSkin.art("beam_emitter",reactor_art),at,44.0+8.0*float(level))
			for star in range(level):
				field.draw_circle(at+Vector2(-14.0+14.0*float(star),-Rules.DEFENSE_PAD_RADIUS+10.0),5.0,Color("#ffd24d"))
		var caption := _pad_caption(i)
		_world_caption(at+Vector2(0,Rules.DEFENSE_PAD_RADIUS+4.0+17.0/maxf(zoom,0.3)),caption,color)

func _elite_name(subtype: int) -> String:
	return [say("RAMMER","RAMMBOT"),say("BARRAGE","SALVENBOT"),say("BULWARK","BASTION")][clampi(subtype,0,2)]

func _draw_elite_warning(unit: Dictionary) -> void:
	if float(unit.get("warning",0.0))<=0.0:
		return
	var at: Vector2 = unit.p
	var aim: Vector2 = unit.aim
	var subtype: int = unit.art
	var color := Color(1.0,0.42,0.24,0.42)
	match subtype:
		0:
			var end := (at+(aim-at).normalized()*minf(300.0,at.distance_to(aim)+55.0)).clamp(Vector2(30,30),run.map_size-Vector2(30,30))
			field.draw_line(at,end,color,48,true)
			field.draw_line(at,end,Color("#ffc586"),3,true)
		1:
			var angle := (aim-at).angle()
			for i in range(5):
				var direction := Vector2.from_angle(angle+float(i-2)*0.20)
				field.draw_line(at,at+direction*360.0,color,4,true)
		2:
			field.draw_circle(at,120.0,Color(1.0,0.35,0.16,0.20))
			field.draw_arc(at,120.0,0,TAU,40,Color("#ffb16b"),4,true)
			field.draw_arc(at,120.0*(1.0-float(unit.warning)/0.85),0,TAU,40,Color("#ffe3a2"),3,true)

# Enters or leaves the 3D arena. World Eater and the 3D arena each remember what was chosen there.
const MODES_3D := [0,1,2,4,5,16,10,8]
var other_choice := {"mode":0,"stage":1}

func set_mode_3d(on: bool) -> void:
	if on==(arena_3d!=null):
		return
	var here := {"mode":region_picker.selected,"stage":stage_pick}
	region_picker.select(int(other_choice.mode))
	stage_pick = int(other_choice.stage)
	other_choice = here
	if on:
		arena_3d = Arena3D.new()
		add_child(arena_3d)
		arena_3d.picture_empty.connect(func() -> void: no_3d.emit())
	else:
		_set_wide(false)
		arena_3d.queue_free()
		arena_3d = null
		visible_world = Rect2()
	layout_title.text = say("3D ARENA","3D-ARENA") if on else "WORLD EATER"
	_place_skills(on)
	pause_look.visible = on
	_responsive_layout()
	field.queue_redraw()

# 3D arena: the three abilities stand under the right thumb, in the corner of the arena.
func _place_skills(in_corner: bool) -> void:
	for button in [overdrive_button,pulse_button,dash_button]:
		button.get_parent().remove_child(button)
	if in_corner:
		for button in [overdrive_button,pulse_button,dash_button]:
			skill_corner.add_child(button)
	else:
		for button in [pulse_button,dash_button,overdrive_button]:
			skill_row.add_child(button)
			button.custom_minimum_size = Vector2(0,84)
	skill_corner.visible = in_corner
	skill_row.visible = not in_corner

func set_look_speed(step: int) -> void:
	look_step = clampi(step,0,2)
	pause_look.text = say("TURNING: ","DREHEN: ")+[say("SLOW","LANGSAM"),say("NORMAL","NORMAL"),say("FAST","SCHNELL")][look_step]

# Colour of explosions in 3D: the look you wear.
func _blast_color() -> Color:
	var how: Variant = Arena3D.BURSTS.get(look_blast.trim_prefix("blast_"))
	return Color(how[1][0]) if how!=null else Color("#ff9a3a")

func _draw_field_3d() -> void:
	var whole := fills_screen()
	if whole!=wide_picture.visible:
		_set_wide.call_deferred(whole)
	arena_3d.frame = Rect2(field.get_global_transform().affine_inverse()*wide_picture.global_position,wide_picture.size) if whole else Rect2()
	if whole:
		wide_picture.queue_redraw()
	arena_3d.paint_field(self,arena_3d_delta)
	arena_3d_delta = 0.0
	visible_world = arena_3d.seen()
	# Bars, names and numbers stay flat so that they can always be read.
	for a in run.actors:
		var kind := int(a.kind)
		var r: float = _boss_view_radius(float(a.r)) if kind==2 else float(a.r)
		if kind==5 or not _in_view(a.p,r):
			continue
		if kind in [1,2,3,4,6] or float(a.hp)<float(a.max_hp):
			var top := arena_3d.spot(a.p,r*(2.9 if kind in [1,2] else 2.5),field.size)
			var wide := clampf(r*zoom,14.0,70.0)
			if arena_3d!=null:
				wide = clampf(arena_3d.measure(a.p,r,field.size),5.0,70.0)
			field.draw_rect(Rect2(top+Vector2(-wide-1,-1),Vector2(wide*2+2,6)),Color(0.06,0.05,0.09,0.85))
			field.draw_rect(Rect2(top+Vector2(-wide,0),Vector2(wide*2*clampf(float(a.hp)/float(a.max_hp),0,1),4)),Color("#f18b76") if kind>0 else Color("#81dfb4"))
		if bool(a.get("elite",false)):
			_caption_3d(a.p,r*3.3,_elite_name(int(a.art)),Color("#acffd4") if float(a.get("recovery",0.0))>0.0 else Color("#ffe083"))
		elif kind==1 and int(a.art)==3:
			_caption_3d(a.p,r*3.3,say("REPAIR","REPARATUR"),Color("#a8ffce"))
	for i in range(run.stations.size()):
		var station: Dictionary = run.stations[i]
		if _in_view(station.p,60.0):
			_caption_3d(station.p+Vector2(0,Rules.STATION_RADIUS+26.0),0.0,_station_caption(i),_station_color() if run.elapsed>=6.0 and not bool(station.used) else Color("#9fb0b6"))
	if run.defense:
		for i in range(run.defense_pads.size()):
			var pad: Dictionary = run.defense_pads[i]
			if _in_view(pad.p,60.0):
				_caption_3d(pad.p+Vector2(0,Rules.DEFENSE_PAD_RADIUS+26.0),0.0,_pad_caption(i),Color("#ffd24d") if int(pad.level)<Rules.DEFENSE_COSTS.size() and run.defense_parts>=run.defense_pad_cost(i) else Color("#c4d2e6"))
	for e in visuals:
		if int(e.kind)==7:
			field.draw_set_transform(arena_3d.spot(e.p,26.0,field.size)-Vector2(e.p)*zoom,0,Vector2.ONE*zoom)
			_draw_damage_number(e.p,float(e.r),float(e.life),e.get("fx","")=="crit")
	field.draw_set_transform(Vector2.ZERO,0,Vector2.ONE)

func _caption_3d(at: Vector2, height: float, text: String, color: Color) -> void:
	if arena_3d!=null and at.distance_to(run.pos)>760.0:
		return
	field.draw_set_transform(arena_3d.spot(at,height,field.size)-at*zoom,0,Vector2.ONE*zoom)
	_world_caption(at,text,color)
	field.draw_set_transform(Vector2.ZERO,0,Vector2.ONE)

# Where a point of the arena is on the field, in 2D and in 3D.
func _on_field(at: Vector2) -> Vector2:
	return arena_3d.spot(at,20.0,field.size) if arena_3d!=null else at*zoom+camera

func _draw_field() -> void:
	zoom = clampf(minf(field.size.x,field.size.y)/640.0,0.42,1.3)
	# Pull the camera back as the mech outgrows the screen.
	if run.radius>60.0:
		zoom *= clampf(sqrt(60.0/run.radius),0.45,1.0)
	if arena_3d!=null:
		_draw_field_3d()
		_draw_overlay()
		return
	camera = field.size*0.5-run.pos*zoom
	# Keep the camera inside the arena so map edges never show empty space.
	var world_px: Vector2 = run.map_size*zoom
	for axis in 2:
		if world_px[axis] <= field.size[axis]:
			camera[axis] = (field.size[axis]-world_px[axis])*0.5
		else:
			camera[axis] = clampf(camera[axis],field.size[axis]-world_px[axis],0.0)
	if not reduced and shake>0:
		camera += Vector2(sin(run.elapsed*79.0),cos(run.elapsed*61.0))*shake
	visible_world = Rect2(-camera/zoom,field.size/zoom)
	# Fill cost matters on phones: the dark surround is only drawn when the map does not cover
	# the field, and the floor textures are opaque (checked by a test), so nothing goes under them.
	if not Rect2(camera,world_px).encloses(Rect2(Vector2.ZERO,field.size)):
		field.draw_rect(Rect2(Vector2.ZERO,field.size),Color("#142d36"))
	field.draw_set_transform(camera,0,Vector2.ONE*zoom)
	field.draw_texture_rect(REGION_FLOORS[clampi(run.region,0,REGION_FLOORS.size()-1)],Rect2(Vector2.ZERO,run.map_size),true)
	if run.region==0:
		# Roads and industrial yards give the scrolling map distinct silhouettes.
		for y in [535,770]:
			field.draw_rect(Rect2(0,y,run.map_size.x,90),Color("#344952"))
			for x in range(20,int(run.map_size.x),95):
				field.draw_rect(Rect2(x,y+43,44,4),Color("#b4a779"))
		for x in [565,1190]:
			field.draw_rect(Rect2(x,0,80,run.map_size.y),Color("#344952"))
			for y in range(20,int(run.map_size.y),95):
				field.draw_rect(Rect2(x+39,y,4,44),Color("#b4a779"))
	elif run.region in [1,3,4,5]:
		if run.region==5:
			# Neon avenues: dark lanes with glowing edges, pulsing slowly.
			var glow := 0.55+0.25*sin(run.elapsed*(0.0 if reduced else 2.2))
			for y in [450,1300]:
				field.draw_rect(Rect2(0,y-50,run.map_size.x,100),Color("#221b40"))
				field.draw_line(Vector2(0,y-50),Vector2(run.map_size.x,y-50),Color(0.18,0.85,1.0,glow),4)
				field.draw_line(Vector2(0,y+50),Vector2(run.map_size.x,y+50),Color(1.0,0.31,0.85,glow),4)
			for x in [1200]:
				field.draw_rect(Rect2(x-50,0,100,run.map_size.y),Color("#221b40"))
				field.draw_line(Vector2(x-50,0),Vector2(x-50,run.map_size.y),Color(0.18,0.85,1.0,glow),4)
				field.draw_line(Vector2(x+50,0),Vector2(x+50,run.map_size.y),Color(1.0,0.31,0.85,glow),4)
		if run.region==3:
			for x in [450,1750]:
				field.draw_rect(Rect2(x-30,0,60,run.map_size.y),Color(0.32,0.56,0.71,0.4))
				field.draw_line(Vector2(x,0),Vector2(x,run.map_size.y),Color(0.65,0.86,1.0,0.38),3)
			for y in [390,1210]:
				field.draw_rect(Rect2(0,y-18,run.map_size.x,36),Color(0.42,0.69,0.82,0.30))
		if run.region==4:
			for y in [520,1250]:
				field.draw_rect(Rect2(0,y-48,run.map_size.x,96),Color("#573429"))
				field.draw_line(Vector2(0,y-48),Vector2(run.map_size.x,y-48),Color("#dd8650"),4)
				field.draw_line(Vector2(0,y+48),Vector2(run.map_size.x,y+48),Color("#dd8650"),4)
		for at in run.vent_centers:
			var hot := run.vent_clock>=3.0 and run.vent_shutdown<=0.0
			var warning := run.vent_clock>=2.0 and run.vent_shutdown<=0.0
			var color := (Color("#b7ecff") if hot else Color("#75b5ff") if warning else Color("#425c8c")) if run.region==3 else Color("#ff8054") if hot else Color("#ffce69") if warning else Color("#527fba")
			if run.region==5:
				_draw_laser_grid(at,hot,warning)
				continue
			if vent_art!=null:
				_sprite(vent_art,at,Rules.VENT_RADIUS*1.1)
			field.draw_circle(at,Rules.VENT_RADIUS,Color(color,0.20))
			field.draw_arc(at,Rules.VENT_RADIUS,0,TAU,32,color,4,true)
			for i in range(5):
				field.draw_line(at+Vector2(-45,-42+i*21),at+Vector2(45,-42+i*21),Color(color,0.45),3)
		for at in run.repair_pads:
			if repair_art!=null:
				_sprite(repair_art,at,68)
			field.draw_circle(at,30,Color(0.35,1.0,0.67,0.22))
			field.draw_arc(at,32,0,TAU,32,Color("#82ffc1"),3,true)
			field.draw_rect(Rect2(at+Vector2(-5,-19),Vector2(10,38)),Color("#c6ffe0"))
			field.draw_rect(Rect2(at+Vector2(-19,-5),Vector2(38,10)),Color("#c6ffe0"))
	else:
		for y in [580,1120]:
			field.draw_rect(Rect2(0,y-58,run.map_size.x,116),Color("#48575b"))
			for x in range(30,int(run.map_size.x),115):
				field.draw_rect(Rect2(x,y-2,58,4),Color("#e4c47f"))
		for x in range(0,int(run.map_size.x),200):
			field.draw_line(Vector2(x,0),Vector2(x,run.map_size.y),Color(0.7,0.83,0.86,0.09),2)
		for y in [64,run.map_size.y-64]:
			field.draw_rect(Rect2(0,y-16,run.map_size.x,32),Color("#34647a"))
			for x in range(30,int(run.map_size.x),85):
				field.draw_rect(Rect2(x,y-4,38,8),Color("#e0aa63"))
	_draw_floor_detail()
	_draw_stations()
	if run.defense:
		_draw_defense()
	for unit in run.actors:
		if bool(unit.get("elite",false)) and float(unit.hp)>0.0:
			_draw_elite_warning(unit)
	for meteor in run.meteors:
		var at: Vector2 = meteor.p
		if not reduced:
			_fx("meteor_warning",at,250.0,0.52)
		field.draw_circle(at,125.0,Color(1.0,0.3,0.12,0.23))
		field.draw_arc(at,125.0,0,TAU,36,Color("#ffac66"),4,true)
		field.draw_arc(at,125.0*(1.0-float(meteor.left)/1.1),0,TAU,36,Color("#ffdc99"),3,true)
	if run.boss_warning>0:
		if not reduced:
			_fx("beam_charge",run.boss_origin,112.0,0.70)
			_light(run.boss_origin,240.0,Color("#ff8b69"))
		if run.boss_pattern==8:
			for at in run.magma_blast_sites():
				field.draw_circle(at,72.0,Color(1.0,0.28,0.04,0.25))
				field.draw_arc(at,72.0,0,TAU,36,Color("#ffba72"),4,true)
				field.draw_arc(at,72.0*(1.0-run.boss_warning/0.95),0,TAU,36,Color("#ffe1a0"),3,true)
		if run.boss_pattern==7:
			for at in run.frost_blast_sites():
				field.draw_circle(at,78.0,Color(0.35,0.68,1.0,0.24))
				field.draw_arc(at,78.0,0,TAU,40,Color("#98dfff"),4,true)
				field.draw_arc(at,78.0*(1.0-run.boss_warning/0.95),0,TAU,40,Color("#ebf9ff"),3,true)
		if run.boss_pattern in [5,6]:
			for r in range(96,271,14):
				field.draw_arc(run.boss_origin,float(r),0,TAU,48,Color(1.0,0.48,0.16,0.23),14,true)
			field.draw_arc(run.boss_origin,90.0,0,TAU,48,Color("#a9ffce"),4,true)
			field.draw_arc(run.boss_origin,270.0,0,TAU,48,Color("#ffbc72"),5,true)
		if run.boss_pattern in [3,4]:
			var beam := Vector2.from_angle(run.beam_angle)*650.0
			field.draw_line(run.boss_origin-beam,run.boss_origin+beam,Color(0.8,0.3,1.0,0.25),50,true)
			field.draw_line(run.boss_origin-beam,run.boss_origin+beam,Color("#e8b3ff"),4,true)
			if run.boss_pattern==4:
				beam = beam.orthogonal()
				field.draw_line(run.boss_origin-beam,run.boss_origin+beam,Color(0.8,0.3,1.0,0.25),50,true)
				field.draw_line(run.boss_origin-beam,run.boss_origin+beam,Color("#e8b3ff"),4,true)
		if run.boss_pattern in [0,2]:
			var extent := 165.0 if run.boss_pattern==2 else 135.0
			field.draw_circle(run.boss_aim,extent,Color(0.96,0.22,0.14,0.23))
			field.draw_arc(run.boss_aim,extent,0,TAU,48,Color("#ff765e"),5,true)
			field.draw_arc(run.boss_aim,extent*(1.0-run.boss_warning/0.95),0,TAU,48,Color("#ffd38b"),4,true)
		if run.boss_pattern==10:
			var charge_end: Vector2 = run.boss_charge_end()
			field.draw_line(run.boss_origin,charge_end,Color(1.0,0.25,0.15,0.25),run.BOSS_CHARGE_WIDTH*2.0,true)
			field.draw_line(run.boss_origin,run.boss_origin.lerp(charge_end,1.0-run.boss_warning/0.95),Color("#ffd38b"),6,true)
			field.draw_arc(charge_end,run.BOSS_CHARGE_WIDTH,0,TAU,32,Color("#ff765e"),4,true)
		if run.boss_pattern==9:
			field.draw_arc(run.boss_origin,120.0,0,TAU,40,Color(0.75,0.45,1.0,0.6),4,true)
		if run.boss_pattern in [1,2,6]:
			var count := 12 if run.boss_pattern in [2,6] else 8
			var angle := (run.boss_aim-run.boss_origin).angle()
			for i in range(count):
				var direction := Vector2.from_angle(angle+float(i)*TAU/float(count))
				field.draw_line(run.boss_origin+direction*56.0,run.boss_origin+direction*420.0,Color(1.0,0.47,0.22,0.50),4,true)
	field.draw_rect(Rect2(Vector2.ZERO,run.map_size),Color("#e9b86c"),false,5)
	for a in run.actors:
		var at: Vector2 = a.p
		var kind: int = a.kind
		var r: float = _boss_view_radius(float(a.r)) if kind==2 else float(a.r)
		if not _in_view(at,r*2.7+40.0):
			continue
		field.draw_set_transform(camera+(at+Vector2(0,r*0.32))*zoom,0,Vector2(1.18,0.56)*zoom)
		field.draw_circle(Vector2.ZERO,r*1.15,Color(0,0,0,0.30))
		field.draw_set_transform(camera,0,Vector2.ONE*zoom)
		if kind in [2,4,5]:
			_light(at,r*4.3,REGION_LIGHTS[clampi(run.region,0,REGION_LIGHTS.size()-1)] if kind==2 else Color("#ffe18a"))
		var tex: Texture2D = vault_art if kind==4 or kind==5 else building_art[int(a.art)%building_art.size()] if kind==3 and not building_art.is_empty() else boss_art if kind == 2 else enemy_variants[int(a.art)%enemy_variants.size()] if kind==1 and not enemy_variants.is_empty() else enemy_art if kind == 1 else props[int(a.art)%props.size()] if not props.is_empty() else null
		if run.region==1 and kind==3 and reactor_buildings.size()==3:
			tex = reactor_buildings[int(a.art)%3]
		elif run.region==1 and kind==2:
			tex = reactor_art
		if run.region==2 and kind==3 and harbor_buildings.size()==3:
			tex = harbor_buildings[int(a.art)%3]
		elif run.region==2 and kind==2:
			tex = harbor_art
		elif kind==6:
			tex = cargo_art
		if run.region==5 and kind==2:
			tex = neon_boss_art
		elif run.region==5 and kind==3:
			tex = NEON_TOWER_ART
		if run.region==4 and kind==2:
			tex = magma_boss_art
		elif run.region==4 and kind==3:
			tex = MAGMA_TOWER_ART
		elif run.region==3 and kind==2:
			tex = frost_warden_art
		elif run.region==3 and kind==3:
			tex = FROST_TOWER_ART if int(a.art)%2==0 else FROST_RELAY_ART
		elif run.region==3 and kind==0 and int(a.art)%3==0:
			tex = FROST_CRYSTAL_ART
		if kind==2 and run.overlord and overlord_art!=null:
			tex = overlord_art
		if kind==1 and int(a.art)>=6 and new_enemy_art.has(int(a.art)):
			tex = new_enemy_art[int(a.art)]
		if kind==1 and int(a.art)==3:
			tex = REPAIR_DRONE_ART
		elif kind==1 and int(a.art)==4:
			tex = guard_art
		elif kind==1 and int(a.art)==5:
			tex = mortar_art
		if kind==0 and run.region==1 and not reactor_props.is_empty():
			tex = reactor_props[int(a.art)%reactor_props.size()]
		elif kind==0 and run.region==2 and not harbor_props.is_empty():
			tex = harbor_props[int(a.art)%harbor_props.size()]
		elif kind==0 and run.region==5 and not neon_props.is_empty():
			tex = neon_props[int(a.art)%neon_props.size()]
		elif kind==5 and loot_core_art!=null:
			tex = loot_core_art
		var tint := Color("#ffc276") if kind==1 and int(a.art)==2 else Color("#da9bff") if kind==1 and int(a.art)==1 else Color.WHITE
		if bool(a.get("elite",false)):
			tint = Color("#fff0a1") if float(a.get("recovery",0.0))<=0 else Color("#b5ffe0")
		if kind==1 and int(a.art)==3:
			tint = Color("#82ffbd")
		if kind==2 and run.boss_phase==3:
			tint = Color("#ffb18a")
		if run.region==3 and kind==0 and int(a.art)%3!=0:
			tint = Color("#b5e3ff")
		elif run.region==5 and kind==0:
			tint = Color("#e2d4ff")
		if kind==6 and tex!=null:
			# Source truck faces left; flip only for rightward travel.
			field.draw_set_transform(camera+at*zoom,0,Vector2((-1.0 if int(a.art)==0 else 1.0)*zoom,zoom))
			_sprite(tex,Vector2.ZERO,r*3.4,tint)
			field.draw_set_transform(camera,0,Vector2.ONE*zoom)
			field.draw_arc(at,r*1.6,0,TAU,24,Color("#ffe08c"),2,true)
		else:
			_sprite(tex,at,r*2.7,tint)
		if kind==2 and run.boss_recover>0:
			field.draw_arc(at,r*1.35,0,TAU,32,Color("#a8ffd2"),4,true)
		if kind==4 or kind==5:
			field.draw_arc(at,r*1.6,0,TAU,32,Color("#ffdc75"),4,true)
		if bool(a.get("elite",false)):
			var ring_color := Color("#acffd4") if float(a.get("recovery",0.0))>0.0 else Color("#ffe083")
			field.draw_arc(at,r*1.35,0,TAU,32,ring_color,4,true)
			var caption := _elite_name(int(a.art))
			_world_caption(at+Vector2(0,-r-24),caption,ring_color)
		if kind==1 and int(a.art)==3:
			field.draw_arc(at,r*1.35,0,TAU,24,Color("#82ffbd"),3,true)
			_world_caption(at+Vector2(0,-r-24),say("REPAIR","REPARATUR"),Color("#a8ffce"))
		if kind==1 and int(a.art)==4:
			var guard_color := Color("#6edbff") if float(a.attack)<=0.0 else Color("#ffcf85")
			field.draw_arc(at,r*1.35,0,TAU,24,guard_color,3,true)
		if kind==1 and int(a.art)==1:
			field.draw_arc(at,r*1.1,0,TAU,20,Color("#d49aff"),2,true)
		if kind==3 and float(a.hp)<float(a.max_hp)*0.65:
			if not reduced and float(a.hp)<float(a.max_hp)*0.30:
				_fx("smoke",at+Vector2(0,-r*0.65),r*1.45,0.2+0.07*sin(run.elapsed*3.0))
			field.draw_polyline(PackedVector2Array([at+Vector2(-r*0.6,-r*0.5),at+Vector2(0,-r*0.1),at+Vector2(-r*0.12,r*0.3),at+Vector2(r*0.48,r*0.63)]),Color("#17232c"),5,true)
		if kind!=5 and (kind > 0 or float(a.hp)<float(a.max_hp)):
			field.draw_rect(Rect2(at+Vector2(-r,-r-12),Vector2(r*2,5)),Color("#342331"))
			field.draw_rect(Rect2(at+Vector2(-r,-r-12),Vector2(r*2*clampf(float(a.hp)/float(a.max_hp),0,1),5)),Color("#f18b76") if kind>0 else Color("#81dfb4"))
		if kind == 0 and run.radius >= r*1.12:
			field.draw_arc(at,r*1.15,0,TAU,20,Color(0.45,0.95,0.72,0.5),1.5,true)
	# Draw mortar warnings independently of the shooter being in view.
	for actor in run.actors:
		if int(actor.kind)==1 and int(actor.art)==5 and float(actor.get("windup",0.0))>0.0:
			var aim: Vector2 = actor.aim
			if _in_view(aim,100.0):
				field.draw_circle(aim,75.0,Color(1.0,0.28,0.10,0.22))
				field.draw_arc(aim,75.0,0,TAU,32,Color("#ffb66c"),4,true)
				field.draw_arc(aim,75.0*(1.0-float(actor.windup)/0.9),0,TAU,32,Color("#ffe6b0"),3,true)
	for shot in run.shots:
		var at: Vector2 = shot.p
		if not _in_view(at,60.0):
			continue
		var shot_color := Color("#ff974f") if shot.get("boss",false) else Color("#ed85ff")
		field.draw_line(at-Vector2(shot.v).normalized()*20,at,shot_color,5,true)
		field.draw_circle(at,7,shot_color.lightened(0.45))
		if not reduced and not shot.get("boss",false):
			_fx_direction("plasma",at,Vector2(shot.v).angle(),34.0)
	_light(run.pos,run.radius*5.0,Color("#70e7db"))
	field.draw_circle(run.pos,run.radius*1.3,Color(0.12,0.92,0.8,0.13))
	field.draw_arc(run.pos,run.radius*1.12,0,TAU,40,Color("#82e9ca"),2.5,true)
	if run.overdrive_left>0:
		if not reduced:
			_fx("overdrive",run.pos,run.radius*4.4,0.75)
		field.draw_circle(run.pos,run.radius*1.7,Color(0.9,0.46,1.0,0.20))
		field.draw_arc(run.pos,run.radius*1.6,run.elapsed*4.0,run.elapsed*4.0+TAU*0.82,36,Color("#edb2ff"),5,true)
	if run.orbit_blades:
		var cyclone: bool = run.has_fusion(Rules.FUSION_CYCLONE)
		if run.has_fusion(Rules.FUSION_HALO):
			var halo_radius: float = run.radius+(180.0 if cyclone else 140.0)
			field.draw_arc(run.pos,halo_radius,0,TAU,48,Color(0.35,0.84,1.0,0.45),3,true)
		var blades := 5 if cyclone else 3
		for i in range(blades):
			var angle := run.elapsed*(6.0 if cyclone else 4.0)+float(i)*TAU/float(blades)
			var at := run.pos+Vector2.from_angle(angle)*(run.radius+(84.0 if cyclone else 44.0))
			if not reduced:
				_fx_direction("orbit",at,angle+PI*0.5,50.0)
			field.draw_circle(at,10.0,Color("#95f5ff"))
			field.draw_line(at-Vector2.from_angle(angle)*12,at+Vector2.from_angle(angle)*12,Color("#fff5d5"),5,true)
	if run.dash_time>0 and not reduced:
		_fx_direction("exhaust",run.pos-run.dash_dir*run.radius*1.8,run.dash_dir.angle()+PI,run.radius*2.7,0.8)
	var selected_kit := int(run.loadout) if run.running or result_card.visible else maxi(0,loadout_picker.selected)
	var hero_texture: Texture2D = Look.mech(look_mech,"player_mk%d" % (run.form+1),form_art[run.form-1]) if run.form>0 and run.form<=form_art.size() else _kit_texture(selected_kit)
	var own_beam := look_beam!="beam_original"
	var beam_color := Look.beam(look_beam,run.elapsed)
	var own_blast := Look.blast(look_blast)
	if selected_kit>0 and selected_kit<Career.KIT_COUNT:
		field.draw_arc(run.pos,run.radius*1.35,0,TAU,32,KIT_COLORS[selected_kit],3,true)
	if look_mech!="mech_original":
		# Dark skins would sink into a dark floor: a soft light behind the mech keeps the outline clear.
		field.draw_circle(run.pos,run.radius*1.45,Color(0.92,0.96,1.0,0.13))
		field.draw_circle(run.pos,run.radius*1.15,Color(0.92,0.96,1.0,0.13))
	Look.draw_aura(field,look_aura,run.pos,run.radius,run.elapsed,reduced or fx_lite)
	var animated := false
	if run.form==2 and run.dash_time>0 and not dash_frames.is_empty():
		hero_texture = dash_frames[mini(3,int((0.22-run.dash_time)*18.0))]
		animated = true
	elif run.form==2 and player_moving and not run_frames.is_empty():
		hero_texture = run_frames[int(run.elapsed*12.0)%run_frames.size()]
		animated = true
	if animated and hero_texture!=null:
		field.draw_set_transform(camera+run.pos*zoom,0,Vector2(player_facing*zoom,zoom))
		_sprite(hero_texture,Vector2.ZERO,run.radius*2.8)
		field.draw_set_transform(camera,0,Vector2.ONE*zoom)
	else:
		# Procedural motion for all four forms, without borrowing another form's frames.
		var bob := sin(run.elapsed*15.0)*3.0 if player_moving and run.running and not reduced else 0.0
		var tilt := sin(run.elapsed*7.5)*0.035*player_facing if player_moving and not reduced else 0.0
		if run.dash_time>0 and not reduced:
			tilt = player_facing*0.15
			for i in range(3,0,-1):
				_sprite(hero_texture,run.pos-run.dash_dir*float(i)*18.0,run.radius*2.8,Color(beam_color.lightened(0.35),0.12*float(4-i)) if own_beam else Color(0.55,0.86,1.0,0.10*float(4-i)))
		field.draw_set_transform(camera+(run.pos+Vector2(0,bob))*zoom,tilt,Vector2(player_facing*zoom,zoom))
		_sprite(hero_texture,Vector2.ZERO,run.radius*2.8)
		if look_shiny:
			Look.draw_shiny(field,hero_texture,Vector2.ZERO,run.radius*2.8,run.elapsed,reduced or fx_lite)
		field.draw_set_transform(camera,0,Vector2.ONE*zoom)
	_draw_skills()
	for e in visuals:
		if not _visual_in_view(e):
			continue
		var alpha := clampf(float(e.life)/float(e.get("max_life",0.32)),0,1)
		var at: Vector2 = e.p
		var extent: float = e.r
		if int(e.kind)==7:
			_draw_damage_number(at,extent,float(e.life),e.get("fx","")=="crit")
		elif int(e.kind)==4:
			var from: Vector2 = e.from
			var line: PackedVector2Array = [from,from.lerp(at,0.33)+Vector2(8,-12),from.lerp(at,0.66)+Vector2(-8,12),at]
			var bolt_color := Color(0.4,1.0,0.65) if e.get("fx","")=="repair_drone" else Color(1.0,0.85,0.35) if e.get("fx","")=="thunder" else Color(0.75,0.7,1.0)
			if not reduced and not fx_lite:
				# Re-jag the bolt every frame and add a soft glow under it: it crackles instead of sitting still.
				var jitter := 14.0*sin(float(e.life)*97.0)
				line = PackedVector2Array([from,from.lerp(at,0.33)+Vector2(8+jitter,-12),from.lerp(at,0.66)+Vector2(-8,12-jitter),at])
				field.draw_polyline(line,Color(bolt_color,alpha*0.28),18,false)
			field.draw_polyline(line,Color(bolt_color,alpha),6,true)
			field.draw_polyline(line,Color(1,1,1,alpha*0.9),2,true)
			if reduced:
				continue
			if e.get("fx","") in ["orbit","cyclone"]:
				_fx("orbit",at,75.0 if e.get("fx","")=="cyclone" else 55.0,alpha)
			elif e.get("fx","")=="dash":
				_fx_direction("exhaust",from,(from-at).angle(),80.0,alpha)
			else:
				_fx_direction("lightning",(from+at)*0.5,(at-from).angle(),minf(from.distance_to(at),180.0),alpha)
		elif int(e.kind)==0:
			var shot_color := Color(1.0,0.85,0.4) if e.get("fx","")=="arc" else Color(1.0,0.55,0.25) if e.get("fx","")=="turret" else Color(0.55,1.0,0.7) if e.get("fx","")=="drone" else beam_color if own_beam else Color(0.35,0.9,1.0)
			_draw_beam(e.from,at,shot_color,9.0 if e.get("fx","")=="arc" else 7.0,alpha)
			if not reduced:
				var origin: Vector2 = e.from
				var heading := (at-origin).angle()
				if own_beam and e.get("fx","") not in ["arc","turret","drone"]:
					# The plasma pictures are blue: other colours draw the bolt themselves.
					var bolt := origin.lerp(at,1.0-alpha)
					field.draw_circle(bolt,15.0,Color(shot_color,alpha*0.35))
					field.draw_circle(bolt,7.0,Color(1,1,1,alpha))
					field.draw_circle(origin,13.0*alpha,Color(shot_color,alpha*0.7))
				else:
					_fx_direction("plasma",origin.lerp(at,1.0-alpha),heading,42.0,alpha)
					_fx_direction("muzzle",origin,heading,36.0,alpha)
		elif int(e.kind)==9:
			field.draw_arc(at,extent*(1.1-alpha*0.45),0,TAU,48,Color(1.0,0.67,0.22,alpha),18,true)
			field.draw_arc(at,90.0,0,TAU,48,Color(0.6,1.0,0.75,alpha),4,true)
			if not reduced:
				_fx("shockwave",at,extent*2.0,alpha*0.65)
		elif int(e.kind)==8:
			_draw_beam(e.from,at,Color(0.69,0.35,1.0),14.0,alpha)
		elif int(e.kind)==6:
			field.draw_arc(at,extent*(0.6+0.65*(1.0-alpha)),0,TAU,32,Color(1.0,0.65,0.3,alpha),5,true)
			if reduced:
				continue
			if e.get("fx","")=="meteor":
				_fx("meteor_impact",at,extent*2.0,alpha)
			else:
				var origin: Vector2 = e.from
				_fx_direction("rocket",origin.lerp(at,1.0-alpha),(at-origin).angle(),68.0,alpha)
				if own_blast.is_empty():
					_fx("explosion_large",at,extent*2.0,1.0-alpha)
				else:
					_sprite(own_blast.burst,at,extent*2.0,Color(1,1,1,1.0-alpha))
			if own_blast.is_empty():
				_sprite(impact_art,at,extent*1.4,Color(1.0,0.65,0.3,alpha*0.5))
			elif not fx_lite:
				Look.draw_shards(field,look_blast,at,extent*0.8,1.0-alpha)
		elif int(e.kind)==5:
			field.draw_arc(at,extent*(1.15-alpha*0.5),0,TAU,32,Color(1.0,0.83,0.32,alpha),6,true)
			_fx("levelup",at,extent*1.4,alpha)
		elif int(e.kind)==2:
			if e.get("fx","")=="orbital":
				field.draw_arc(at,extent*(0.6+0.65*(1.0-alpha)),0,TAU,40,Color(1.0,0.75,0.28,alpha),6,true)
				field.draw_arc(at,extent*(0.4+0.6*(1.0-alpha)),0,TAU,40,Color(0.5,0.85,1.0,alpha),3,true)
				continue
			if e.get("fx","")=="magma_blast":
				field.draw_circle(at,extent*(0.6+0.4*(1.0-alpha)),Color(1.0,0.30,0.04,alpha*0.4))
				field.draw_arc(at,extent*(0.6+0.75*(1.0-alpha)),0,TAU,36,Color(1.0,0.70,0.25,alpha),6,true)
				continue
			if e.get("fx","")=="frost_blast":
				field.draw_circle(at,extent*(0.7+0.3*(1.0-alpha)),Color(0.58,0.85,1.0,alpha*0.32))
				field.draw_arc(at,extent*(0.6+0.75*(1.0-alpha)),0,TAU,36,Color(0.78,0.95,1.0,alpha),5,true)
				if not reduced:
					for shard in range(6):
						var axis := Vector2.from_angle(float(shard)*TAU/6.0)
						var point := at+axis*extent*(0.35+0.7*(1.0-alpha))
						field.draw_line(point,point+axis*18.0,Color(0.8,0.96,1.0,alpha),4,true)
				continue
			if reduced:
				field.draw_arc(at,extent*(1.15-alpha*0.7),0,TAU,32,Color(0.5,0.95,1,alpha),4,true)
				continue
			if e.get("fx","")=="pulse":
				_fx("pulse",at,extent*2.0,alpha*0.85)
			elif not blast_frames.is_empty():
				var index := clampi(int((0.65-float(e.life))*18.0),0,11)
				_sprite(own_blast.frames[index] if not own_blast.is_empty() else blast_frames[index],at,extent*2.0)
				if not own_blast.is_empty() and not fx_lite:
					Look.draw_shards(field,look_blast,at,extent*0.8,1.0-alpha)
			field.draw_arc(at,extent*(1.15-alpha*0.7),0,TAU,48,Color(0.5,0.95,1,alpha),5,true)
		else:
			if reduced:
				field.draw_arc(at,extent,0,TAU,16,Color(1.0,0.65,0.45,alpha),3,true)
			elif int(e.kind)==3:
				# A hit on you: red ring and sparks around the mech. Never a picture on top of it,
				# so you always see where you stand.
				var open := 1.0-alpha
				field.draw_circle(at,extent*0.62,Color(1.0,0.16,0.10,alpha*0.30))
				field.draw_arc(at,extent*(0.62+0.42*open),0,TAU,32,Color(1.0,0.30,0.18,alpha),3.0+6.0*alpha,true)
				for spark in range(7):
					var way := Vector2.from_angle(float(spark)*TAU/7.0+at.x*0.05)
					var from := at+way*extent*(0.62+0.55*open)
					field.draw_line(from,from+way*extent*0.24*alpha,Color(1.0,0.82,0.40,alpha),4,true)
			else:
				if int(e.kind)==1 and not fx_lite:
					# Kill pop: white flash first, then an expanding shockwave ring.
					var age := 1.0-alpha
					if age<0.35:
						field.draw_circle(at,extent*(0.5+age*2.0),Color(1,0.97,0.85,(0.35-age)*2.2))
					field.draw_arc(at,extent*(0.6+age*1.9),0,TAU,32,Color(1.0,0.78,0.38,alpha*0.9),4.0+6.0*alpha,true)
				if int(e.kind)==1 and not own_blast.is_empty():
					_sprite(own_blast.burst,at,extent*2.2,Color(1,1,1,alpha))
					if not fx_lite:
						Look.draw_shards(field,look_blast,at,extent,1.0-alpha)
				else:
					_sprite(impact_art,at,extent*2.0,Color(1,0.8,0.6,alpha))
					_fx("sparks",at,extent*1.6,alpha)
	for puff in smoke_puffs:
		if not _in_view(puff.p,float(puff.r)*3.0):
			continue
		var ratio := clampf(float(puff.life)/float(puff.max_life),0,1)
		_fx("smoke",puff.p,float(puff.r)*(1.2+(1.0-ratio)*1.1),ratio*0.24)
	for part in debris:
		var r: float = part.r
		var center: Vector2 = part.p
		if not _in_view(center,r*3.0):
			continue
		var alpha := clampf(float(part.life)/0.65,0,1)
		var points := PackedVector2Array()
		for k in range(4):
			points.append(center+Vector2.from_angle(float(part.angle)+k*TAU/4.0)*r)
		field.draw_colored_polygon(points,Color(part.color,alpha))
		if not reduced:
			_fx_direction("debris",center,float(part.angle),r*2.5,alpha*0.8)
	if run.overdrive_left>0.0 and not reduced and not fx_lite:
		# Overdrive: two counter-rotating energy rings around the mech.
		var spin := run.elapsed*6.0
		var aura := run.radius+26.0+4.0*sin(run.elapsed*18.0)
		field.draw_arc(run.pos,aura,spin,spin+PI*1.3,40,Color(0.45,0.95,1.0,0.85),6,true)
		field.draw_arc(run.pos,aura+12.0,-spin*1.4,-spin*1.4+PI*1.1,40,Color(0.85,0.5,1.0,0.75),4,true)
		field.draw_circle(run.pos,aura,Color(0.45,0.9,1.0,0.08))
	_draw_boss_burst()
	_draw_evo_wave()
	field.draw_set_transform(Vector2.ZERO,0,Vector2.ONE)
	_draw_overlay()

# Everything that belongs to the screen and not to the arena; the same in 2D and 3D.
# Glow, frame and flashes at the edge of the picture: on the field, or on the whole screen.
func _draw_edges(on: Control, whole: Rect2) -> void:
	if not reduced and run.overdrive_left>0.0:
		# Screen edges pulse while Overdrive is active.
		var edge := (0.22+0.12*sin(run.elapsed*14.0))*(0.4 if on==wide_picture else 1.0)
		_edge_glow(on,whole,Color(0.45,0.9,1.0,edge),10.0)
	if not reduced and vignette_texture!=null:
		on.draw_texture_rect(vignette_texture,Rect2(Vector2.ZERO,whole.size),false,Color(1,1,1,0.45 if arena_3d!=null else 1.0))
	if not reduced and damage_flash>0:
		on.draw_rect(Rect2(Vector2.ZERO,whole.size),Color(1.0,0.18,0.13,damage_flash*0.14))
	if run.running and run.hp<LOW_HP:
		# Low health: red edges beat like a heartbeat, faster the lower it gets.
		var beat := absf(sin(run.elapsed*(5.0+(30.0-run.hp)*0.25)))
		var danger_alpha := (0.18+0.32*beat) if not reduced else 0.3
		_edge_glow(on,whole,Color(1.0,0.15,0.12,danger_alpha),14.0)

# On the field a strip, on the whole screen a soft glow that runs inwards.
func _edge_glow(on: Control, whole: Rect2, tone: Color, strip: float) -> void:
	var soft := on==wide_picture
	var deep := minf(whole.size.x,whole.size.y)*0.16 if soft else strip
	var none := Color(tone,0.0 if soft else tone.a)
	var strong := Color(tone,minf(1.0,tone.a*1.5) if soft else tone.a)
	var out := [Vector2.ZERO,Vector2(whole.size.x,0),whole.size,Vector2(0,whole.size.y)]
	var way := [Vector2(1,1),Vector2(-1,1),Vector2(-1,-1),Vector2(1,-1)]
	for i in range(4):
		var j := (i+1)%4
		on.draw_polygon(PackedVector2Array([out[i],out[j],out[j]+way[j]*deep,out[i]+way[i]*deep]),PackedColorArray([strong,strong,none,none]))

func _draw_overlay() -> void:
	_draw_boss_alarm()
	_draw_callout()
	if not fills_screen():
		_draw_edges(field,Rect2(Vector2.ZERO,field.size))
	_draw_objective_arrow()
	_draw_behind()
	_draw_top_left()
	_draw_notice()
	# Round minimap uses a shared coordinate transform, keeping all markers inside its frame.
	var map_center := Vector2(field.size.x-65,65)
	field.draw_circle(map_center,52,Color(0.04,0.10,0.15,0.92))
	field.draw_arc(map_center,50,0,TAU,48,Color("#7194a1"),2,true)
	for actor in run.actors:
		if bool(actor.get("elite",false)):
			field.draw_circle(_minimap_point(actor.p,map_center),4.5,Color("#ffdb68"))
		elif int(actor.kind) in [2,3,4,5,6]:
			field.draw_circle(_minimap_point(actor.p,map_center),4.0 if int(actor.kind)==4 else 3.0,Color("#ff785a") if int(actor.kind)==2 else Color("#fff18a") if int(actor.kind)==4 else Color("#dbb171"))
	for pad in run.repair_pads:
		field.draw_circle(_minimap_point(pad,map_center),3.0,Color("#84ffc1"))
	for station in run.stations:
		if not bool(station.used):
			var marker := _minimap_point(station.p,map_center)
			field.draw_rect(Rect2(marker-Vector2(2.5,2.5),Vector2(5,5)),_station_color())
	var own := _minimap_point(run.pos,map_center)
	field.draw_circle(own,3.5,Color("#93ffe3"))
	if arena_3d!=null:
		field.draw_colored_polygon(PackedVector2Array([own,own+Vector2(-9,-20),own+Vector2(9,-20)]),Color(0.58,1.0,0.89,0.35))
	_sprite(minimap_art,map_center,124.0)
	if run.running and run.combo>=3 and combo_art!=null:
		# Pops on every kill (combo_time was just reset to 2.8) and grows with the combo.
		var pop := clampf((run.combo_time-2.45)/0.35,0.0,1.0) if not reduced else 0.0
		var combo_scale := 1.0+0.35*pop+0.012*float(mini(run.combo,30))
		# The plate grows with the combo and stays inside the arena.
		var combo_at := Vector2(field.size.x-maxf(70.0,61.0*combo_scale+4.0),136)
		_sprite(combo_art,combo_at,122.0*combo_scale)
		var combo_label := "x%d" % run.combo
		var combo_size := roundi((18.0+float(mini(run.combo,30))*0.4)*(1.0+0.3*pop))
		var combo_color := Color.WHITE.lerp(Color("#ffd24d"),clampf(float(run.combo-3)/10.0,0,1)).lerp(Color("#ff5a3c"),clampf(float(run.combo-13)/15.0,0,1))
		field.draw_string_outline(ThemeDB.fallback_font,combo_at+Vector2(-4,7),combo_label,HORIZONTAL_ALIGNMENT_LEFT,-1,combo_size,5,Color(0.05,0.07,0.12))
		field.draw_string(ThemeDB.fallback_font,combo_at+Vector2(-4,7),combo_label,HORIZONTAL_ALIGNMENT_LEFT,-1,combo_size,combo_color)
	if arena_3d!=null and run.running and not run.choosing:
		_draw_thumbs()
	if pointer != -2:
		if joystick_base!=null and joystick_knob!=null:
			_sprite(joystick_base,touch_origin,120,Color(1,1,1,0.72))
			_sprite(joystick_knob,touch_origin+stick*44,44)
		else:
			field.draw_circle(touch_origin,56,Color(0.6,0.85,1,0.16))
			field.draw_circle(touch_origin+stick*44,20,Color(0.65,0.9,1,0.65))

# Where the thumbs belong: a faint stick on the left until it is used, and two arrows on the right
# until the view was turned for the first time.
func _draw_thumbs() -> void:
	if pointer==-2 and joystick_base!=null and joystick_knob!=null:
		var rest := Vector2(110.0,field.size.y-120.0)
		_sprite(joystick_base,rest,120,Color(1,1,1,0.30))
		_sprite(joystick_knob,rest,44,Color(1,1,1,0.40))
	if has_looked:
		return
	var at := Vector2(field.size.x*0.75,field.size.y-250.0)
	var slide := 0.0 if reduced else sin(run.elapsed*3.0)*8.0
	for way in [-1.0,1.0]:
		var tip := at+Vector2(way*62.0+slide,0)
		field.draw_line(at+Vector2(way*16.0+slide,0),tip,Color(1,1,1,0.75),7.0,true)
		field.draw_colored_polygon(PackedVector2Array([tip+Vector2(way*22.0,0),tip+Vector2(0,-17),tip+Vector2(0,17)]),Color(1,1,1,0.75))
	field.draw_circle(at+Vector2(slide,0),13.0,Color(1,1,1,0.75))

# Layered energy beam: wide soft glow, coloured body, white-hot core, flicker and a glowing hit point.
# Hero-level skills you can see: the ready shield, the blocked hit, and the drone.
func _draw_skills() -> void:
	if not run.running:
		return
	if run.shield_left>0.0:
		var push := run.shield_left/Rules.SHIELD_TIME
		field.draw_circle(run.pos,run.radius*1.75,Color(0.45,0.85,1.0,0.28*push))
		field.draw_arc(run.pos,run.radius*(1.75+0.5*(1.0-push)),0,TAU,40,Color(0.8,0.97,1.0,push),6,true)
	elif run.shield_ready():
		var glint: float = 0.0 if reduced else run.elapsed*1.3
		field.draw_arc(run.pos,run.radius*1.7,0,TAU,40,Color(0.45,0.85,1.0,0.22),2,true)
		for i in range(3):
			field.draw_arc(run.pos,run.radius*1.7,glint+float(i)*TAU/3.0,glint+float(i)*TAU/3.0+0.6,8,Color(0.75,0.95,1.0,0.75),4,true)
	if run.skills[Skills.DRONE]>0:
		var at: Vector2 = run.drone_position()
		field.draw_circle(at,17.0,Color(0.45,1.0,0.65,0.18))
		_sprite(drone_art,at,38.0)

# A boss always towers over your mech, however big you have grown. Picture only: where it can be
# hit and where its attacks land stays exactly as the rules say.
const BOSS_TOWER := 1.32
func _boss_view_radius(rule_radius: float) -> float:
	var wanted: float = run.radius*2.8*BOSS_TOWER/2.7
	return maxf(rule_radius,minf(wanted,field.size.x*0.66/(2.7*maxf(zoom,0.1))))

func _draw_beam(from: Vector2, to: Vector2, color: Color, width: float, alpha: float) -> void:
	var rich := not reduced and not fx_lite
	var flicker := 0.85+0.3*absf(sin(alpha*53.0+from.x*0.01)) if rich else 1.0
	if rich:
		# The soft glow needs no edge smoothing: cheaper, looks the same.
		field.draw_line(from,to,Color(color,alpha*0.18),width*4.2*flicker,false)
	field.draw_line(from,to,Color(color,alpha*0.85),width*1.6*flicker,true)
	field.draw_line(from,to,Color(1,1,1,alpha),maxf(2.0,width*0.55),true)
	if rich:
		field.draw_circle(to,width*2.2*flicker,Color(color,alpha*0.45))
		field.draw_circle(to,width*1.1,Color(1,1,1,alpha*0.9))
		field.draw_circle(from,width*1.3,Color(color,alpha*0.6))

# Damage numbers pop in big, then float up; bigger hits are larger and hotter.
func _draw_damage_number(at: Vector2, amount: float, life: float, critical: bool = false) -> void:
	var font := ThemeDB.fallback_font
	var fade := clampf(life/0.65,0,1)
	var pop := 0.0 if reduced or fx_lite else clampf((life-0.47)/0.18,0.0,1.0)
	var heavy := clampf(amount/90.0,0.0,1.0)
	var size := roundi((20.0+16.0*heavy)*(1.0+0.55*pop)*(1.3 if critical else 1.0))
	var color := Color(1.0,0.95,0.75).lerp(Color(1.0,0.72,0.2),heavy).lerp(Color(1.0,0.32,0.2),clampf((amount-90.0)/120.0,0,1))
	var label := str(roundi(amount))+("!" if amount>=90.0 or critical else "")
	if critical:
		color = Color("#ffe14a")
		if not reduced and not fx_lite:
			Look.draw_spark(field,at+Vector2(4,-44-(0.65-life)*60),34.0*fade+18.0*pop,Color(1.0,0.45,0.12,0.75*fade))
	var label_at := at+Vector2(-10-6.0*pop,-34-(0.65-life)*60)
	field.draw_string_outline(font,label_at,label,HORIZONTAL_ALIGNMENT_LEFT,-1,size,6,Color(0.05,0.1,0.17,fade))
	field.draw_string(font,label_at,label,HORIZONTAL_ALIGNMENT_LEFT,-1,size,Color(color,fade))

func _minimap_point(world_point: Vector2, center: Vector2) -> Vector2:
	# Behind the mech the map turns too: up is always where you look.
	return center+((world_point/run.map_size-Vector2(0.5,0.5)).clamp(Vector2(-0.5,-0.5),Vector2(0.5,0.5))*64.0).rotated(-look_angle if arena_3d!=null else 0.0)

# Behind the mech you do not see everything: enemies close by but out of the picture show at the edge.
func _draw_behind() -> void:
	if arena_3d==null or not run.running:
		return
	var shown := 0
	var middle := field.size*0.5
	for a in run.actors:
		if int(a.kind) not in [1,2] or float(a.hp)<=0.0 or shown>=8:
			continue
		var way: Vector2 = a.p-run.pos
		var reach := way.length()
		if reach>520.0 or _in_view(a.p,0.0):
			continue
		shown += 1
		var direction := way.rotated(-look_angle).normalized()
		var at := middle+direction*minf((middle.x-20.0)/maxf(0.05,absf(direction.x)),(middle.y-20.0)/maxf(0.05,absf(direction.y)))
		var side := direction.orthogonal()
		var near := 1.0-reach/520.0
		var big := (9.0+9.0*near)*(1.5 if int(a.kind)==2 else 1.0)
		field.draw_colored_polygon(PackedVector2Array([at+direction*big*0.7,at-direction*big*0.5+side*big,at-direction*big*0.5-side*big]),Color(1.0,0.32,0.24,0.45+0.5*near))

func _draw_objective_arrow() -> void:
	var target := Vector2.ZERO
	var found := false
	var color := Color("#ffd978")
	var best_distance := INF
	for actor in run.actors:
		if (int(actor.kind) not in [2,4,6] and not bool(actor.get("elite",false))) or float(actor.hp)<=0:
			continue
		var distance := run.pos.distance_squared_to(actor.p)
		if int(actor.kind)==2:
			distance -= 10000000.0
		if distance<best_distance:
			best_distance = distance
			target = actor.p
			found = true
			color = Color("#ff8e69") if int(actor.kind)==2 else Color("#ffdd73")
	if not found and run.defense:
		for i in range(run.defense_pads.size()):
			var pad: Dictionary = run.defense_pads[i]
			if int(pad.level)>=Rules.DEFENSE_COSTS.size() or run.defense_parts<run.defense_pad_cost(i):
				continue
			var distance := run.pos.distance_squared_to(pad.p)
			if distance<best_distance:
				best_distance = distance
				target = pad.p
				found = true
				color = Color("#ffd24d")
	if not found and run.elapsed>=6.0:
		for station in run.stations:
			if bool(station.used):
				continue
			var distance := run.pos.distance_squared_to(station.p)
			if distance<best_distance:
				best_distance = distance
				target = station.p
				found = true
				color = _station_color()
	if not found:
		return
	var screen := _on_field(target)
	var bounds := Rect2(Vector2(24,24),field.size-Vector2(48,48))
	if bounds.has_point(screen):
		return
	var direction := (screen-field.size*0.5).normalized()
	var at := screen.clamp(Vector2(24,24),field.size-Vector2(24,24))
	var side := direction.orthogonal()
	field.draw_colored_polygon(PackedVector2Array([at+direction*12.0,at-direction*10.0+side*9.0,at-direction*10.0-side*9.0]),color)

func _responsive_layout() -> void:
	if not is_instance_valid(layout_choices):
		return
	var compact := size.y<760
	var wide := size.x>=900 and size.x>size.y*1.1
	layout_choices.vertical = not wide
	_fit_choice_panel()
	action_box.vertical = not wide
	action_box.add_theme_constant_override("separation",7 if wide or not compact else 4)
	workshop_button.custom_minimum_size.y = 76 if wide else 60
	layout_column.add_theme_constant_override("separation",4 if compact else 7)
	for edge in ["left","right","top","bottom"]:
		layout_margin.add_theme_constant_override("margin_"+edge,6 if compact else 12)
	layout_title.add_theme_font_size_override("font_size",24 if compact else 30)
	status.add_theme_font_size_override("font_size",18 if compact else 22)
	stats.add_theme_font_size_override("font_size",15 if compact else 18)
	contract_label.add_theme_font_size_override("font_size",15 if compact else 19)
	feedback.add_theme_font_size_override("font_size",16 if compact else 19)
	field.custom_minimum_size.y = (110 if compact else 170)-(48 if classic_td_button!=null and classic_td_button.visible else 0)
	if arena_3d!=null:
		# Big enough for a thumb, on an upright phone never wider than its half of the screen.
		for skill in [overdrive_button,pulse_button,dash_button]:
			skill.custom_minimum_size = Vector2(minf(150.0,(size.x-40.0)*0.25),104) if size.x<=size.y else Vector2(176,124)
	kit_picture.custom_minimum_size = Vector2(48,48) if size.y<1000 else Vector2(70,68)
	kit_description.add_theme_font_size_override("font_size",15 if size.y<1000 else 18)
	for b in choice_buttons:
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		# Short screens (tablets with large text): smaller cards keep the extract button on screen.
		b.custom_minimum_size.y = 72 if compact else (84 if size.y<1000 else 96)
