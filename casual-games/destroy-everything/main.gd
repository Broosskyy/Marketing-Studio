extends Control

const Store = preload("res://core/progress_store.gd")
const Career = preload("res://core/eater_career.gd")
const RewardFX = preload("res://core/reward_fx.gd")
const ArcadeAudio = preload("res://core/arcade_audio.gd")
const Hero = preload("res://core/hero_progress.gd")
const LootArt = preload("res://ui/loot_art.gd")
const GeneratedArt = preload("res://ui/generated_art.gd")
var generated_objects: Array[Texture2D] = []
var generated_rewards: Array[Texture2D] = []
var expansion_art: Array[Texture2D] = []
var extra_fx_art: Array[Texture2D] = []
var junk_art: Array[Texture2D] = []
var reward_fx2_art: Array[Texture2D] = []
var aura_art: Array[Texture2D] = []
var badge_art: Array[Texture2D] = []
var final_art: Array[Texture2D] = []
const AmbientArt = preload("res://ui/ambient_art.gd")
const RushView = preload("res://ui/destroyer_rush_view.gd")
const EaterView = preload("res://ui/world_eater_view.gd")
const OnlineView = preload("res://ui/online_view.gd")
var online_view: Control
var eater_view: Control
var rush_view: Control
var rush_return_playing := false
var weak_target := -1
var legacy_world_stage := -1
var legacy_world_id := 4
const EXTRA_CLASSIC = preload("res://ui/classic_expansion.gd")
var drone_toggle: Button
var ambient: Control
const JUNK_FINAL = [["Steel beams",22,3,3],["Scrap pile",23,2,2]]
const JUNK_EXTRA = [["Car door",18,2,2],["Engine block",19,3,3],["Toolbox",20,2,2],["Dumpster",21,3,3]]
const RevealAura = preload("res://ui/reveal_aura.gd")
var gear_art: Array[Texture2D] = []
var chest_art: Array[Texture2D] = []
var last_loot: Dictionary = {}
var loot_picture: TextureRect
var chest_revealing := false
var inventory_filter := -1
var inventory_grid: GridContainer
var inventory_stats: Label
var shop_rows: VBoxContainer
var shop_tabs: Array[Button] = []
var shop_page := 0
var shop_forge_slot := 0
var shop_wallet: Label
var loot_nav_button: Button
var ui_icons: Array[Texture2D] = []
const UI_ICON_SOURCES = [
	"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"72\" height=\"72\" viewBox=\"0 0 64 64\"><defs><linearGradient id=\"a\" x2=\".6\" y2=\"1\"><stop stop-color=\"#fff5a6\"/><stop offset=\".46\" stop-color=\"#ffbf48\"/><stop offset=\"1\" stop-color=\"#a56a24\"/></linearGradient><linearGradient id=\"b\" x2=\".8\" y2=\"1\"><stop stop-color=\"#e4faff\"/><stop offset=\".45\" stop-color=\"#72d6ff\"/><stop offset=\"1\" stop-color=\"#345d9b\"/></linearGradient></defs><g stroke=\"#172b42\" stroke-width=\"2.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\"><path d=\"m8 34 24-20 24 20-8 9-16-13-16 13Z M8 18 32 2l24 16-8 9-16-11-16 11Z\" fill=\"#9cf9a0\"/></g></svg>",
	"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"72\" height=\"72\" viewBox=\"0 0 64 64\"><defs><linearGradient id=\"a\" x2=\".6\" y2=\"1\"><stop stop-color=\"#fff5a6\"/><stop offset=\".46\" stop-color=\"#ffbf48\"/><stop offset=\"1\" stop-color=\"#a56a24\"/></linearGradient><linearGradient id=\"b\" x2=\".8\" y2=\"1\"><stop stop-color=\"#e4faff\"/><stop offset=\".45\" stop-color=\"#72d6ff\"/><stop offset=\"1\" stop-color=\"#345d9b\"/></linearGradient></defs><g stroke=\"#172b42\" stroke-width=\"2.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\"><path d=\"M17 25h30l8 13-9 13H18L9 38Z\" fill=\"url(#b)\"/><path d=\"M19 30 8 15m37 15 11-15\" stroke=\"#abdfff\" stroke-width=\"5\"/><ellipse cx=\"9\" cy=\"12\" rx=\"8\" ry=\"3\" fill=\"#b9ddff\"/><ellipse cx=\"55\" cy=\"12\" rx=\"8\" ry=\"3\" fill=\"#b9ddff\"/><circle cx=\"32\" cy=\"38\" r=\"9\" fill=\"#214d9c\"/><circle cx=\"32\" cy=\"38\" r=\"5\" fill=\"#a5ffff\"/></g></svg>",
	"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"72\" height=\"72\" viewBox=\"0 0 64 64\"><defs><linearGradient id=\"a\" x2=\".6\" y2=\"1\"><stop stop-color=\"#fff5a6\"/><stop offset=\".46\" stop-color=\"#ffbf48\"/><stop offset=\"1\" stop-color=\"#a56a24\"/></linearGradient><linearGradient id=\"b\" x2=\".8\" y2=\"1\"><stop stop-color=\"#e4faff\"/><stop offset=\".45\" stop-color=\"#72d6ff\"/><stop offset=\"1\" stop-color=\"#345d9b\"/></linearGradient></defs><g stroke=\"#172b42\" stroke-width=\"2.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\"><path d=\"m32 3 6 16 16-9-5 18 13 5-15 9 7 15-17-7-5 12-6-12-17 7 7-15L2 33l13-5-5-18 16 9Z\" fill=\"url(#a)\"/><circle cx=\"32\" cy=\"32\" r=\"12\" fill=\"#fff1b1\"/></g></svg>",
	"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"72\" height=\"72\" viewBox=\"0 0 64 64\"><defs><linearGradient id=\"a\" x2=\".6\" y2=\"1\"><stop stop-color=\"#fff5a6\"/><stop offset=\".46\" stop-color=\"#ffbf48\"/><stop offset=\"1\" stop-color=\"#a56a24\"/></linearGradient><linearGradient id=\"b\" x2=\".8\" y2=\"1\"><stop stop-color=\"#e4faff\"/><stop offset=\".45\" stop-color=\"#72d6ff\"/><stop offset=\"1\" stop-color=\"#345d9b\"/></linearGradient></defs><g stroke=\"#172b42\" stroke-width=\"2.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\"><path d=\"m17 18-8-13 18 7h10L55 5l-8 13 8 17-11 13-4 12H24l-4-12L9 35Z\" fill=\"#ff86a3\"/><path d=\"m17 29 11 4-6 7Zm30 0-11 4 6 7Z\" fill=\"#672b4f\"/><path d=\"M29 48h6\" stroke=\"#6b3255\" stroke-width=\"4\"/></g></svg>",
	"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"72\" height=\"72\" viewBox=\"0 0 64 64\"><defs><linearGradient id=\"a\" x2=\".6\" y2=\"1\"><stop stop-color=\"#fff5a6\"/><stop offset=\".46\" stop-color=\"#ffbf48\"/><stop offset=\"1\" stop-color=\"#a56a24\"/></linearGradient><linearGradient id=\"b\" x2=\".8\" y2=\"1\"><stop stop-color=\"#e4faff\"/><stop offset=\".45\" stop-color=\"#72d6ff\"/><stop offset=\"1\" stop-color=\"#345d9b\"/></linearGradient></defs><g stroke=\"#172b42\" stroke-width=\"2.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\"><path d=\"M7 17h50v32H7l5-8-5-8 5-8Z\" fill=\"url(#a)\"/><path d=\"m32 22 4 8 9 1-7 6 2 9-8-5-8 5 2-9-7-6 9-1Z\" fill=\"#fff2b5\"/></g></svg>",
	"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"72\" height=\"72\" viewBox=\"0 0 64 64\"><defs><linearGradient id=\"a\" x2=\".6\" y2=\"1\"><stop stop-color=\"#fff5a6\"/><stop offset=\".46\" stop-color=\"#ffbf48\"/><stop offset=\"1\" stop-color=\"#a56a24\"/></linearGradient><linearGradient id=\"b\" x2=\".8\" y2=\"1\"><stop stop-color=\"#e4faff\"/><stop offset=\".45\" stop-color=\"#72d6ff\"/><stop offset=\"1\" stop-color=\"#345d9b\"/></linearGradient></defs><g stroke=\"#172b42\" stroke-width=\"2.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\"><path d=\"M4 13h8l6 30h32l8-23H15\" fill=\"url(#b)\" stroke-width=\"4\"/><circle cx=\"23\" cy=\"52\" r=\"6\" fill=\"#a6eaff\"/><circle cx=\"47\" cy=\"52\" r=\"6\" fill=\"#a6eaff\"/></g></svg>"
]
const Pass = preload("res://core/destroyer_pass.gd")
const SKIN_COLORS = [Color.WHITE, Color("#9deaff"), Color("#f0aaff"), Color("#ffda82")]
const SKIN_NAMES = ["Original", "Frost", "Nova", "Gold"]
var pass_dialog: AcceptDialog
var pass_rows: VBoxContainer
var pass_summary: Label
var pass_progress: ProgressBar
var pass_claim_all: Button
var pass_show_premium := false
var pass_premium_cards: Array[PanelContainer] = []
var pass_button: Button
var info_panel: PanelContainer
var board_panel: PanelContainer
var action_panel: PanelContainer
var classic_body: BoxContainer
var classic_upgrades: BoxContainer
var classic_abilities: BoxContainer
var inventory_owned_only := false
var inventory_sets_expanded := false
var inventory_set_card: PanelContainer
var inventory_set_toggle: Button
var menu_title: Label
var reward_summary: Label
var navigation_row: HBoxContainer
var reward_coins := 0
var reward_count := 0
var reward_timer := 0.0
var hero_dialog: AcceptDialog
var talent_dialog: AcceptDialog
var talent_rows: VBoxContainer
var hero_rows: VBoxContainer
var shop_dialog: AcceptDialog
var records_dialog: AcceptDialog
var records_tabs: OptionButton
var records_text: Label
var career_dialog: AcceptDialog
var career_rows: VBoxContainer
var career_summary: Label
var career_page_label: Label
var career_previous: Button
var career_next: Button
var career_page := 0
var career_open_button: Button
const CAREER_LABELS = ["Smash 1,000 Classic objects","Smash 10,000 Classic objects","Reach Classic stage 100","Prestige 5 times","Win 10 Destroyer Rush runs","Win 10 Boss Rush runs","Defeat 10 World Eater bosses","Capture 25 stations","Win 3 expeditions","Earn 10 arena medals","Earn 20 arena medals","Forge all 3 mythic items","Discover 20 objects","Discover 36 objects","Discover all 46 objects","Win Daily Rush on 5 days","Win Daily Rush on 15 days","Win Daily Rush on 30 days","Complete a run with every kit","Win with 3 different kits","Win with all 7 kits","Defeat 3 bosses in Survival","Win 5 Survival runs","Win 20 Survival runs"]
var hero_button: Button
var hero_art: Texture2D
const Art = preload("res://ui/arcade_art.gd")
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const EaterRules = preload("res://core/world_eater.gd")
var workshop_dialog: AcceptDialog
var workshop_rows: VBoxContainer
var last_eater_coins := 0
const Tile = preload("res://ui/object_tile.gd")
const Localization = preload("res://ui/localization.gd")
const DAILY_LABELS = ["Smash 30 objects", "Clear 3 stages", "Use 3 special attacks"]
var daily_dialog: AcceptDialog
var daily_rows: VBoxContainer
var weekly_dialog: AcceptDialog
var weekly_rows: VBoxContainer
var weekly_page := 0
var weekly_page_label: Label
var weekly_previous: Button
var weekly_next: Button
var weekly_summary: Label
var weekly_bonus_button: Button
var weekly_bonus_label: Label
var weekly_cards: Array[PanelContainer] = []
const WEEKLY_LABELS = ["Smash 250 objects", "Clear 15 stages", "Use 20 special attacks", "Win 3 Destroyer Rush runs","Win 5 World Eater runs","Win 2 Boss Rush runs"]
const COLORS = [Color("#8ee7bb"), Color("#75c7ff"), Color("#ffc66b"), Color("#eea6ff"), Color("#ff8b87")]
const WORLDS = ["Junkyard", "Crystal cave", "Robot factory", "Moon base", "Cosmic scrapyard", "Winter workshop", "Magma works", "Sunken laboratory"]
# Each world has its own objects, hit points and value. The final slot of every
# fifth stage is a reinforced boss object.
const ITEMS = [
	[["Crate",0,1,1],["Tire",1,2,2],["Soda can",2,1,1],["Boom barrel",3,2,3]],
	[["Quartz",4,1,2],["Ruby",5,2,3],["Geode",6,3,4],["Blast crystal",4,2,4]],
	[["Robot",7,2,3],["Battery",8,1,2],["Gear",9,2,3],["Overload core",5,3,5]],
	[["Satellite",10,2,4],["Moon rock",6,2,3],["Rocket",11,3,5],["Fuel tank",3,2,5]],
	[["Planet",12,3,6],["Comet",13,2,4],["Alien bot",7,2,5],["Nova core",5,3,7]],
	[["Snowman",14,2,5],["Gift box",15,2,6],["Candy cane",16,1,4],["Boom ornament",17,3,8]],
	[["Lava crystal",24,3,7],["Forge anvil",25,4,8],["Heat cell",26,2,6],["Magma barrel",27,3,9]],
	[["Diving pod",28,3,8],["Coral cluster",29,2,6],["Research console",30,3,8],["Pressure tank",31,4,10]]
]
const WEAPONS = ["Hammer", "Sledgehammer", "Jackhammer", "Plasma cutter", "Laser cannon", "Nova blaster"]
const WEAPON_LEVELS = [1, 3, 6, 12, 24, 48]
const MILESTONES = [25, 100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000, 250000, 500000, 1000000]
const WORLD_COLORS = [Color("#202d33"), Color("#24213e"), Color("#172e40"), Color("#252b43"), Color("#201b3e"), Color("#254c4e"),Color("#462a26"),Color("#173c46")]
var prestige_button: Button
var prestige_dialog: ConfirmationDialog
var focus_button: Button
var weapon_label: Label
var mission_label: Label
const BOSS_NAMES = ["Scrap press", "Crystal titan", "Factory mech", "Space shuttle", "Solar titan", "Gift mech", "Forge guardian", "Abyssal sentinel"]
var backdrop: ColorRect
var world_art: TextureRect
var background_cache: Dictionary = {}
var boss_icons: Array[Texture2D] = []
var coins_value: Label
var stage_value: Label
var combo_value: Label
var prestige_value: Label
var settings_dialog: AcceptDialog
var root_column: VBoxContainer
var menu_layer: ScrollContainer
var menu_fade: Tween
var menu_panel: PanelContainer
var menu_nav: GridContainer
var menu_record: Label
var daily_rush_button: Button
var reward_button: Button
var reward_dialog: AcceptDialog
var center_summary: Label
var reward_status: Label
var reward_claim_button: Button
var reward_category_buttons: Array[Button] = []
var mastery_dialog: AcceptDialog
var mastery_picker: OptionButton
var mastery_rows: VBoxContainer
var mastery_info: Label
var menu_body: BoxContainer
var menu_feature: VBoxContainer
var menu_art: Array[TextureRect] = []
var menu_modes: GridContainer
var menu_mode_buttons: Array[Button] = []
var menu_mode_stats: Array[Label] = []
var menu_mode_descriptions: Array[Label] = []
var menu_resource_labels: Array[Label] = []
var menu_navigation_buttons: Array[Button] = []
var hero_section := 0
var hero_pages: Array[VBoxContainer] = []
var hero_tabs: Array[Button] = []
var hero_scroll: ScrollContainer
var pass_page := 0
var pass_page_label: Label
var pass_previous: Button
var pass_next: Button
var collection_page := 0
var collection_page_label: Label
var collection_previous: Button
var collection_next: Button
const PASS_PAGE_SIZE = 3
const COLLECTION_PAGE_SIZE = 12
var collection_dialog: AcceptDialog
var collection_grid: GridContainer
var collection_summary: Label
var weapon_picture: TextureRect
var weapon_icons: Array[Texture2D] = []
var weapon_swings: Array[TextureRect] = []
var playing := false
var started_once := false
var icons: Array[Texture2D] = []
var max_hp: Array[int] = []
var item_specs: Array = []
var charge := 0
var manual_hits := 0
var blast_button: Button
var stage_bar: ProgressBar
var data: Dictionary
var blocks: Array[Tile] = []
var hp: Array[int] = []
var board: GridContainer
var fx
var status: Label
var heading: Label
var hint: Label
var power_button: Button
var auto_button: Button
var bulk_button: Button
var bulk_mode := 1
var combo := 0
var remaining := 0
var combo_timer := 0.0
var auto_timer := 0.0
var save_timer := 0.0
var dirty := false
var tone: AudioStreamPlayer
var sound_enabled := true
var tone_cache: Dictionary = {}
var impact_players: Array[AudioStreamPlayer] = []
var impact_cursor := 0

func _ready() -> void:
	get_tree().set_quit_on_go_back(false)
	AtlasSkin.install_font()
	data = Store.load_state()
	Hero.record_stage(data.hero, int(data.stage))
	hero_art = Art.texture('<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="0 0 160 160"><defs><linearGradient id="gold" x2=".8" y2="1"><stop stop-color="#fff5a6"/><stop offset=".35" stop-color="#ffbf3e"/><stop offset="1" stop-color="#a96015"/></linearGradient><linearGradient id="metal" x2=".8" y2="1"><stop stop-color="#b9ddf9"/><stop offset=".35" stop-color="#527aa2"/><stop offset="1" stop-color="#1b2b48"/></linearGradient><radialGradient id="glow"><stop stop-color="#36c8ff" stop-opacity=".45"/><stop offset="1" stop-color="#36c8ff" stop-opacity="0"/></radialGradient></defs><circle cx="80" cy="79" r="77" fill="url(#glow)"/><ellipse cx="80" cy="150" rx="54" ry="7" fill="#121d32"/><g stroke="#17243a" stroke-width="3" stroke-linejoin="round"><path d="M56 108 50 145h26l6-33 7 33h26l-8-37Z" fill="url(#metal)"/><path d="M48 139h29v13H43Z M89 139h28l6 13H89Z" fill="#324b69"/><path d="m43 66-17 8-11 38 16 15 18-21 7-26m58-14 17 8 14 36-16 17-18-22-9-24" fill="url(#metal)"/><path d="M22 76 41 61 57 77 48 92 20 90Z M103 77l16-16 20 15 2 14-29 2Z" fill="url(#gold)"/><path d="M51 62 80 54 109 62 114 103 97 120H63l-17-17Z" fill="url(#metal)"/><path d="M51 64 66 66 71 106 54 100Z M109 64 94 66 89 106 106 100Z" fill="url(#gold)"/><circle cx="80" cy="89" r="16" fill="#182c49" stroke="#f8c454" stroke-width="5"/><circle cx="80" cy="89" r="9" fill="#7cf6ff"/><path d="M48 38Q48 12 80 12t32 26v14L100 67H60L48 52Z" fill="url(#metal)"/><path d="M45 36Q47 8 80 8t35 28l-9 5H54Z" fill="url(#gold)"/><path d="M74 10h12l4 24H70Z" fill="#fff1a7"/><path d="M55 42h50v14l-9 5H64l-9-5Z" fill="#10243c"/><path d="m62 48 13 3m10 0 13-3" stroke="#7cf6ff" stroke-width="5" stroke-linecap="round"/><path d="M27 107l13-5 7 12-10 15-14-6Z M133 107l-13-5-7 12 10 15 14-6Z" fill="url(#gold)"/></g></svg>')
	Localization.install()
	TranslationServer.set_locale(data.language)
	Store.daily_sync(data, _day())
	Store.weekly_sync(data, _day())
	sound_enabled = data.sound
	generated_objects = GeneratedArt.load_set(GeneratedArt.OBJECTS, GeneratedArt.OBJECT_NAMES)
	generated_rewards = GeneratedArt.load_set(GeneratedArt.REWARDS, GeneratedArt.REWARD_NAMES)
	expansion_art = GeneratedArt.load_set(GeneratedArt.EXPANSION, GeneratedArt.EXPANSION_NAMES)
	extra_fx_art = GeneratedArt.load_set(GeneratedArt.EXTRA_FX, GeneratedArt.EXTRA_FX_NAMES)
	junk_art = GeneratedArt.load_set(GeneratedArt.JUNK_VARIANTS, GeneratedArt.JUNK_NAMES)
	reward_fx2_art = GeneratedArt.load_set(GeneratedArt.REWARD_FX2, GeneratedArt.REWARD_FX2_NAMES)
	aura_art = GeneratedArt.load_set(GeneratedArt.AURAS, GeneratedArt.AURA_NAMES)
	badge_art = GeneratedArt.load_set(GeneratedArt.BADGES, GeneratedArt.BADGE_NAMES)
	final_art = GeneratedArt.load_set(GeneratedArt.FINAL_ART, GeneratedArt.FINAL_NAMES)
	_build_icons()
	for slot in range(3):
		for tier in range(4):
			gear_art.append(LootArt.texture(slot, tier))
	for slot in range(3):
		gear_art.append(LootArt.texture(slot,4))
	chest_art = [AtlasSkin.art("chest_common",generated_rewards[0]),AtlasSkin.art("chest_rare",generated_rewards[1])]
	badge_art[0] = AtlasSkin.art("loot_scrap",badge_art[0])
	badge_art[1] = AtlasSkin.art("loot_xp",badge_art[1])
	badge_art[3] = AtlasSkin.art("boss_token",badge_art[3])
	for source in UI_ICON_SOURCES:
		ui_icons.append(Art.texture(source))
	backdrop = ColorRect.new()
	backdrop.color = Color("#142132")
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(backdrop)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	world_art = TextureRect.new()
	world_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	world_art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	world_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(world_art)
	world_art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ambient = AmbientArt.new()
	ambient.enabled = data.effects
	add_child(ambient)
	ambient.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.035, 0.06, 0.10, 0.12)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	resized.connect(_resize_board)
	var margin := MarginContainer.new()
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 14)
	var column := VBoxContainer.new()
	root_column = column
	column.add_theme_constant_override("separation", 7)
	margin.add_child(column)
	var title_row := HBoxContainer.new()
	column.add_child(title_row)
	heading = _label("DESTROY EVERYTHING", 26)
	heading.autowrap_mode = TextServer.AUTOWRAP_OFF
	heading.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	heading.add_theme_color_override("font_color", Color("#ffe39a"))
	heading.add_theme_constant_override("outline_size", 7)
	heading.add_theme_color_override("font_outline_color", Color("#101c30"))
	title_row.add_child(heading)
	var settings := _button("MENU", _show_menu)
	settings.size_flags_horizontal = Control.SIZE_SHRINK_END
	settings.custom_minimum_size = Vector2(102, 42)
	settings.add_theme_font_size_override("font_size", 14)
	Art.action(settings, Color("#7192b5"))
	var rush_button := _button("RUSH", _open_rush)
	rush_button.custom_minimum_size = Vector2(82, 42)
	rush_button.size_flags_horizontal = Control.SIZE_SHRINK_END
	rush_button.add_theme_font_size_override("font_size", 14)
	Art.action(rush_button, Color("#f0a755"))
	title_row.add_child(rush_button)
	title_row.add_child(settings)
	navigation_row = HBoxContainer.new()
	navigation_row.add_theme_constant_override("separation", 6)
	column.add_child(navigation_row)
	hero_button = _button("HERO", _open_hero)
	hero_button.custom_minimum_size = Vector2(116, 42)
	hero_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hero_button.add_theme_font_size_override("font_size", 15)
	Art.action(hero_button, Color("#c9a0f4"))
	_decorate_button(hero_button, hero_art, 24)
	navigation_row.add_child(hero_button)
	pass_button = _button("PASS", _open_pass)
	pass_button.custom_minimum_size = Vector2(90, 42)
	pass_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pass_button.add_theme_font_size_override("font_size", 15)
	Art.action(pass_button, Color("#dba84a"))
	_decorate_button(pass_button, generated_rewards[2], 24)
	navigation_row.add_child(pass_button)
	var store_button := _button("SHOP", _open_shop)
	store_button.custom_minimum_size = Vector2(90, 42)
	store_button.add_theme_font_size_override("font_size", 15)
	Art.action(store_button, Color("#65bdf4"))
	_decorate_button(store_button, ui_icons[5], 24)
	navigation_row.add_child(store_button)
	var hud := HBoxContainer.new()
	hud.add_theme_constant_override("separation", 6)
	column.add_child(hud)
	coins_value = _stat(hud, "COINS", Color("#ffcf66"))
	stage_value = _stat(hud, "STAGE", Color("#9addff"))
	combo_value = _stat(hud, "COMBO", Color("#f9a273"))
	var combo_column := combo_value.get_parent()
	var combo_caption := combo_column.get_child(0)
	combo_column.remove_child(combo_caption)
	var combo_header := HBoxContainer.new()
	combo_header.alignment = BoxContainer.ALIGNMENT_CENTER
	combo_header.add_theme_constant_override("separation", 3)
	combo_column.add_child(combo_header)
	combo_column.move_child(combo_header, 0)
	combo_header.add_child(_badge_picture(badge_art[2], 18))
	combo_header.add_child(combo_caption)
	prestige_value = _stat(hud, "PRESTIGE", Color("#d3afff"))
	info_panel = PanelContainer.new()
	info_panel.add_theme_stylebox_override("panel", Art.panel(Color(0.06, 0.12, 0.20, 0.94), Color("#5d7a93"), 14))
	column.add_child(info_panel)
	var info := VBoxContainer.new()
	info.add_theme_constant_override("separation", 2)
	info_panel.add_child(info)
	var info_row := HBoxContainer.new()
	info.add_child(info_row)
	status = _label("", 18)
	status.autowrap_mode = TextServer.AUTOWRAP_OFF
	status.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	info_row.add_child(status)
	weapon_label = _label("", 17)
	weapon_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	weapon_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	weapon_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	weapon_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	weapon_label.add_theme_color_override("font_color", Color("#a3f6cc"))
	weapon_picture = TextureRect.new()
	weapon_picture.custom_minimum_size = Vector2(36, 36)
	weapon_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	weapon_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	weapon_picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	info_row.add_child(weapon_picture)
	info_row.add_child(weapon_label)
	stage_bar = ProgressBar.new()
	stage_bar.max_value = 20
	stage_bar.show_percentage = false
	stage_bar.custom_minimum_size.y = 10
	stage_bar.add_theme_stylebox_override("background", Art.panel(Color("#0c1727"), Color("#354c60"), 5))
	stage_bar.add_theme_stylebox_override("fill", AtlasSkin.bar_fill("energy_fill",Art.panel(Color("#ffbe55"), Color("#ffeaa2"), 5)))
	info.add_child(stage_bar)
	mission_label = _label("", 14)
	mission_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	mission_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	mission_label.add_theme_color_override("font_color", Color("#c2d2e8"))
	info.add_child(mission_label)
	hint = _label("SMASH  •  EARN  •  UPGRADE", 14)
	hint.add_theme_color_override("font_color", Color("#ffdc99"))
	hint.autowrap_mode = TextServer.AUTOWRAP_OFF
	hint.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var hint_row := HBoxContainer.new()
	info.add_child(hint_row)
	hint_row.add_child(hint)
	drone_toggle = _button("DRONE ON", _toggle_drone_pause)
	drone_toggle.custom_minimum_size = Vector2(106, 34)
	drone_toggle.size_flags_horizontal = Control.SIZE_SHRINK_END
	drone_toggle.add_theme_font_size_override("font_size", 13)
	Art.action(drone_toggle, Color("#65bdf4"))
	hint_row.add_child(drone_toggle)
	reward_summary = _label("", 18)
	reward_summary.autowrap_mode = TextServer.AUTOWRAP_OFF
	reward_summary.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	reward_summary.add_theme_color_override("font_color", Color("#ffe28a"))
	info.add_child(reward_summary)
	reward_summary.text = "+0"
	classic_body = BoxContainer.new()
	classic_body.vertical = true
	classic_body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	classic_body.add_theme_constant_override("separation",8)
	column.add_child(classic_body)
	board_panel = PanelContainer.new()
	board_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	board_panel.add_theme_stylebox_override("panel", Art.panel(Color(0.06, 0.11, 0.18, 0.81), Color("#7590a8"), 19))
	board_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	classic_body.add_child(board_panel)
	board = GridContainer.new()
	board.columns = 4
	board.add_theme_constant_override("h_separation", 6)
	board.add_theme_constant_override("v_separation", 6)
	board.size_flags_vertical = Control.SIZE_EXPAND_FILL
	board_panel.add_child(board)
	for i in range(20):
		var block := Tile.new()
		block.boss_badge = badge_art[3]
		block.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		block.size_flags_vertical = Control.SIZE_EXPAND_FILL
		block.custom_minimum_size = Vector2(44, 58)
		block.pressed.connect(_manual_input.bind(i))
		board.add_child(block)
		blocks.append(block)
		hp.append(0)
		max_hp.append(0)
		item_specs.append([])
	action_panel = PanelContainer.new()
	action_panel.add_theme_stylebox_override("panel", Art.panel(Color(0.07, 0.12, 0.20, 0.96), Color("#607d96"), 16))
	classic_body.add_child(action_panel)
	var controls := VBoxContainer.new()
	controls.add_theme_constant_override("separation", 6)
	action_panel.add_child(controls)
	var upgrades := BoxContainer.new()
	classic_upgrades = upgrades
	upgrades.add_theme_constant_override("separation", 6)
	controls.add_child(upgrades)
	power_button = _button("Power", _upgrade_power)
	auto_button = _button("Auto", _upgrade_auto)
	Art.action(power_button, Color("#67cb8c"))
	_decorate_button(power_button, ui_icons[0])
	Art.action(auto_button, Color("#65bdf4"))
	_decorate_button(auto_button, ui_icons[1])
	upgrades.add_child(power_button)
	upgrades.add_child(auto_button)
	bulk_button = _button("x1", _cycle_bulk_mode)
	bulk_button.size_flags_horizontal = Control.SIZE_SHRINK_END
	bulk_button.custom_minimum_size.x = 76
	bulk_button.tooltip_text = "Upgrade amount: x1, x10 or MAX"
	Art.action(bulk_button, Color("#d9b36b"))
	upgrades.add_child(bulk_button)
	var abilities := BoxContainer.new()
	classic_abilities = abilities
	abilities.add_theme_constant_override("separation", 6)
	controls.add_child(abilities)
	blast_button = _button("MEGA BLAST", _mega_blast)
	Art.action(blast_button, Color("#f6ac4f"))
	_decorate_button(blast_button, ui_icons[2])
	abilities.add_child(blast_button)
	focus_button = _button("BOSS BUSTER", _boss_buster)
	Art.action(focus_button, Color("#ed7c72"))
	_decorate_button(focus_button, badge_art[3])
	abilities.add_child(focus_button)
	prestige_button = _button("Prestige", _request_prestige)
	_decorate_button(prestige_button, generated_rewards[3], 24)
	prestige_button.custom_minimum_size.y = 39
	prestige_button.add_theme_font_size_override("font_size", 15)
	Art.action(prestige_button, Color("#bd91ed"))
	controls.add_child(prestige_button)
	column.move_child(navigation_row, -1)
	var loot_nav := _button("LOOT", _open_loot)
	loot_nav_button = loot_nav
	loot_nav.custom_minimum_size = Vector2(70, 42)
	loot_nav.add_theme_font_size_override("font_size", 15)
	Art.action(loot_nav, Color("#e6bc69"))
	_decorate_button(loot_nav, chest_art[0], 24)
	navigation_row.add_child(loot_nav)
	navigation_row.move_child(loot_nav, 1)
	prestige_dialog = ConfirmationDialog.new()
	prestige_dialog.title = "Start a new run?"
	prestige_dialog.confirmed.connect(_confirm_prestige)
	add_child(prestige_dialog)
	_style_dialog(prestige_dialog)
	settings_dialog = AcceptDialog.new()
	settings_dialog.title = "Settings • V1.06"
	settings_dialog.ok_button_text = "Done"
	add_child(settings_dialog)
	_style_dialog(settings_dialog)
	var options := VBoxContainer.new()
	options.add_theme_constant_override("separation", 14)
	settings_dialog.add_child(options)
	var effects := CheckButton.new()
	effects.custom_minimum_size.y = 54
	effects.add_theme_font_size_override("font_size",20)
	effects.text = "Particles and impact animations"
	effects.button_pressed = data.effects
	effects.toggled.connect(_toggle_effects)
	options.add_child(effects)
	var sound := CheckButton.new()
	sound.custom_minimum_size.y = 54
	sound.add_theme_font_size_override("font_size",20)
	sound.text = "Sound effects"
	sound.button_pressed = sound_enabled
	sound.toggled.connect(_toggle_sound)
	options.add_child(sound)
	options.add_child(_label("Language / Sprache", 16))
	var language := OptionButton.new()
	language.custom_minimum_size.y = 54
	language.add_theme_font_size_override("font_size",22)
	language.add_item("English")
	language.add_item("Deutsch")
	language.select(1 if data.language == "de" else 0)
	language.item_selected.connect(_change_language)
	options.add_child(language)
	var full := _button("FULLSCREEN / WINDOW",_toggle_fullscreen)
	Art.action(full,Color("#65bdf4"))
	options.add_child(full)
	fx = RewardFX.new()
	fx.sprite_art = GeneratedArt.load_set(GeneratedArt.EFFECTS, GeneratedArt.FX_NAMES)
	fx.sprite_art.append_array(extra_fx_art)
	for index in range(1,4):
		fx.sprite_art.append(reward_fx2_art[index])
	fx.sprite_art.append(aura_art[3])
	fx.sprite_art.append(final_art[3])
	add_child(fx)
	fx.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fx.enabled = data.effects
	tone = AudioStreamPlayer.new()
	tone.volume_db = -20
	add_child(tone)
	for i in range(4):
		var player := AudioStreamPlayer.new()
		player.volume_db = -22
		add_child(player)
		impact_players.append(player)
	_resize_board()
	var saved_board: Dictionary = data.board_state.duplicate(true)
	if not saved_board.is_empty() and int(saved_board.world)!=Store.world_for_stage(int(data.stage)):
		legacy_world_stage = int(data.stage)
		legacy_world_id = int(saved_board.world)
	_new_board()
	_restore_board(saved_board)
	_refresh()
	_build_menu()
	_build_rush()
	_build_eater()
	online_view=OnlineView.new()
	add_child(online_view)
	online_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	online_view.closed.connect(_show_menu)
	online_view.hide()
	_show_menu()
	# First launch: drop new players straight into the core mode instead of a menu wall.
	if int(data.eater_wins)==0 and int(data.eater_best)==0 and DisplayServer.get_name()!="headless":
		_open_eater.call_deferred()

func _build_menu() -> void:
	menu_layer = ScrollContainer.new()
	add_child(menu_layer)
	menu_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	menu_layer.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var center := CenterContainer.new()
	center.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	menu_layer.add_child(center)
	menu_panel = PanelContainer.new()
	menu_panel.custom_minimum_size.x = 560
	menu_panel.add_theme_stylebox_override("panel", AtlasSkin.frame("menu_panel",Art.panel(Color(0.055,0.095,0.16,0.97),Color("#e7b969"),26,5)))
	center.add_child(menu_panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",8)
	menu_panel.add_child(column)
	var title := _label("DESTROY EVERYTHING",36)
	AtlasSkin.display(title)
	menu_title = title
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.autowrap_mode = TextServer.AUTOWRAP_OFF
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	title.add_theme_color_override("font_color",Color("#ffe39a"))
	title.add_theme_constant_override("outline_size",6)
	title.add_theme_color_override("font_outline_color",Color("#26314c"))
	var top_actions := HBoxContainer.new()
	column.add_child(top_actions)
	top_actions.add_child(title)
	var full := _button("⛶",_toggle_fullscreen)
	full.tooltip_text = tr("FULLSCREEN / WINDOW")
	full.size_flags_horizontal = Control.SIZE_SHRINK_END
	full.custom_minimum_size = Vector2(58,54)
	Art.action(full,Color("#65bdf4"))
	top_actions.add_child(full)
	menu_record = _label("",20)
	column.add_child(menu_record)
	var wallet := HBoxContainer.new()
	wallet.add_theme_constant_override("separation",6)
	column.add_child(wallet)
	menu_resource_labels.append(_menu_resource(wallet,AtlasSkin.art("loot_coins",badge_art[0]),Color("#ffd37c")))
	menu_resource_labels.append(_menu_resource(wallet,final_art[2],Color("#94d8ff")))
	menu_resource_labels.append(_menu_resource(wallet,badge_art[0],Color("#b4c6df")))
	menu_resource_labels.append(_menu_resource(wallet,chest_art[0],Color("#e6bc69")))
	menu_body = BoxContainer.new()
	menu_body.vertical = true
	menu_body.add_theme_constant_override("separation",12)
	column.add_child(menu_body)
	menu_feature = VBoxContainer.new()
	menu_feature.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	menu_feature.add_theme_constant_override("separation",8)
	menu_body.add_child(menu_feature)
	menu_modes = GridContainer.new()
	menu_modes.columns = 2
	menu_modes.add_theme_constant_override("h_separation",8)
	menu_modes.add_theme_constant_override("v_separation",8)
	var hero_row := HBoxContainer.new()
	hero_row.add_theme_constant_override("separation",8)
	menu_feature.add_child(hero_row)
	var play_main := _button("▶  PLAY",_open_eater)
	play_main.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	play_main.size_flags_stretch_ratio = 1.6
	play_main.custom_minimum_size.y = 88
	play_main.add_theme_font_size_override("font_size",32)
	Art.action(play_main,Color("#6ed18d"))
	hero_row.add_child(play_main)
	var online_main := _button("ONLINE",_open_online)
	online_main.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	online_main.custom_minimum_size.y = 88
	online_main.add_theme_font_size_override("font_size",24)
	Art.action(online_main,Color("#9b6dff"))
	AtlasSkin.icon(online_main,"nav_records",36)
	hero_row.add_child(online_main)
	menu_feature.add_child(menu_modes)
	_add_mode_card("WORLD EATER","5 ARENAS • ENDLESS MODE",AtlasSkin.art("player_mk3",hero_art),Color("#6ed18d"),_open_eater)
	_add_mode_card("CLASSIC","SMASH • UPGRADE • PRESTIGE",weapon_icons[2],Color("#65bdf4"),_start_play)
	_add_mode_card("DESTROYER RUSH","45 SECONDS • 3 WAVES",generated_objects[3],Color("#f0a755"),_open_rush)
	_add_mode_card("BOSS RUSH","60 SECONDS • 3 BOSSES",AtlasSkin.art("colossus",boss_icons[0]),Color("#de8075"),_open_boss_rush)
	daily_rush_button = _button("DAILY RUSH",_open_daily_rush)
	daily_rush_button.custom_minimum_size.y=60
	Art.action(daily_rush_button,Color("#bd91ed"))
	AtlasSkin.icon(daily_rush_button,"nav_missions",36)
	menu_feature.add_child(daily_rush_button)
	reward_button = _button("REWARDS",_open_reward_center)
	reward_button.custom_minimum_size.y=60
	Art.action(reward_button,Color("#e6bc69"))
	AtlasSkin.icon(reward_button,"pass_badge",36)
	menu_feature.add_child(reward_button)
	menu_nav = GridContainer.new()
	menu_nav.columns = 2
	menu_nav.add_theme_constant_override("h_separation",8)
	menu_nav.add_theme_constant_override("v_separation",6)
	menu_nav.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	menu_body.add_child(menu_nav)
	for entry_data in [
		["HERO",_open_hero,"player_mk1",Color("#a2a3ef")],
		["SHOP",_open_shop,"nav_shop",Color("#65bdf4")],
		["COLLECTION",_open_collection,"nav_collection",Color("#e7b969")],
		["MISSIONS",_open_daily,"nav_missions",Color("#cf91ef")],
		["DESTROYER PASS",_open_pass,"pass_badge",Color("#dba84a")],
		["RECORDS",_open_records,"nav_records",Color("#a2a3ef")],
		["SETTINGS",_open_settings,"nav_settings",Color("#79acd8")]]:
		var entry := _button(entry_data[0],entry_data[1])
		entry.custom_minimum_size.y = 68
		entry.add_theme_font_size_override("font_size",22)
		entry.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		Art.action(entry,Color("#2f3f60"))
		AtlasSkin.icon(entry,entry_data[2],36)
		menu_nav.add_child(entry)
		menu_navigation_buttons.append(entry)
	_build_rpg_dialogs()
	_build_pass_dialog()
	_build_reward_center()
	column.add_child(_label("V1.06  •  Local test  •  Purchases disabled",13))
	_resize_menu()
	collection_dialog = AcceptDialog.new()
	collection_dialog.title = "Smash collection"
	collection_dialog.ok_button_text = "Close"
	add_child(collection_dialog)
	_style_dialog(collection_dialog)
	var content := VBoxContainer.new()
	collection_dialog.add_child(content)
	collection_summary = _label("",24)
	content.add_child(collection_summary)
	var pages := HBoxContainer.new()
	content.add_child(pages)
	collection_previous = _button("‹",_change_collection_page.bind(-1))
	collection_next = _button("›",_change_collection_page.bind(1))
	collection_page_label = _label("",22)
	collection_page_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for button in [collection_previous,collection_next]:
		button.custom_minimum_size = Vector2(80,54)
		Art.action(button,Color("#65bdf4"))
	pages.add_child(collection_previous)
	pages.add_child(collection_page_label)
	pages.add_child(collection_next)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0,240)
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	content.add_child(scroll)
	collection_grid = GridContainer.new()
	collection_grid.columns = 4 if size.x>=900 else 3
	collection_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(collection_grid)
	daily_dialog = AcceptDialog.new()
	daily_dialog.title = "Daily missions • UTC reset"
	daily_dialog.ok_button_text = "Close"
	add_child(daily_dialog)
	_style_dialog(daily_dialog)
	daily_rows = VBoxContainer.new()
	daily_rows.add_theme_constant_override("separation", 14)
	daily_dialog.add_child(daily_rows)
	weekly_dialog = AcceptDialog.new()
	weekly_dialog.title = "Weekly missions • Monday UTC"
	weekly_dialog.ok_button_text = "Close"
	add_child(weekly_dialog)
	_style_dialog(weekly_dialog)
	var weekly_content := VBoxContainer.new()
	weekly_content.add_theme_constant_override("separation",8)
	weekly_dialog.add_child(weekly_content)
	weekly_summary = _label("",19)
	weekly_content.add_child(weekly_summary)
	var weekly_nav := HBoxContainer.new()
	weekly_content.add_child(weekly_nav)
	weekly_previous = _button("‹",_change_weekly_page.bind(-1))
	weekly_next = _button("›",_change_weekly_page.bind(1))
	weekly_page_label = _label("",20)
	weekly_page_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for button in [weekly_previous,weekly_next]:
		button.custom_minimum_size = Vector2(70,48)
		button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		Art.action(button,Color("#65bdf4"))
	weekly_nav.add_child(weekly_previous)
	weekly_nav.add_child(weekly_page_label)
	weekly_nav.add_child(weekly_next)
	var weekly_scroll := ScrollContainer.new()
	weekly_scroll.custom_minimum_size = Vector2(0,240)
	weekly_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	weekly_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	weekly_content.add_child(weekly_scroll)
	weekly_rows = VBoxContainer.new()
	weekly_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	weekly_rows.add_theme_constant_override("separation", 6)
	weekly_scroll.add_child(weekly_rows)
	weekly_bonus_label = _label("All 6 missions: 10k coins • 40 scrap • 5 crystals • 1 chest • 250 XP • 150 pass XP",15)
	weekly_content.add_child(weekly_bonus_label)
	weekly_bonus_button = _button("CLAIM ALL-MODE BONUS",_claim_weekly_bonus)
	Art.action(weekly_bonus_button,Color("#6ed18d"))
	weekly_content.add_child(weekly_bonus_button)
	var back := _button("DAILY MISSIONS",_return_daily)
	Art.action(back,Color("#79acd8"))
	weekly_content.add_child(back)

func _day() -> int:
	return int(Time.get_unix_time_from_system() / 86400.0)

func _change_language(index: int) -> void:
	data.language = "de" if index == 1 else "en"
	TranslationServer.set_locale(data.language)
	dirty = true
	for i in range(blocks.size()):
		_update_block(i)
	_refresh()
	_save()

func _open_daily() -> void:
	if Store.daily_sync(data, _day()):
		dirty = true
		_save()
	_refresh_daily()
	_popup(daily_dialog, Vector2i(720,650))

func _refresh_daily() -> void:
	for child in daily_rows.get_children():
		daily_rows.remove_child(child)
		child.queue_free()
	for i in range(3):
		var mission_card := PanelContainer.new()
		mission_card.add_theme_stylebox_override("panel",AtlasSkin.frame("free_cell",Art.panel(Color("#142337"),Color("#e6bc69"),12)))
		daily_rows.add_child(mission_card)
		var mission_content := VBoxContainer.new()
		mission_card.add_child(mission_content)
		var label := _label(tr(DAILY_LABELS[i])+"  %d / %d" % [data.daily_counts[i],Store.DAILY_GOALS[i]],18)
		mission_content.add_child(label)
		var meter := ProgressBar.new()
		meter.max_value = Store.DAILY_GOALS[i]
		meter.value = mini(int(data.daily_counts[i]),int(Store.DAILY_GOALS[i]))
		meter.show_percentage = false
		meter.custom_minimum_size.y = 10
		meter.add_theme_stylebox_override("fill",AtlasSkin.bar_fill("energy_fill",Art.panel(Color("#65bdf4"),Color("#aadfff"),4)))
		mission_content.add_child(meter)
		var claim := _button(tr("Claimed") if data.daily_claimed[i] else tr("Claim +%d coins") % Store.DAILY_REWARDS[i], _claim_daily.bind(i))
		Art.action(claim, Color("#e6bc69"))
		claim.disabled = data.daily_claimed[i] or int(data.daily_counts[i]) < Store.DAILY_GOALS[i]
		mission_content.add_child(claim)
	var weekly := _button("WEEKLY MISSIONS", _open_weekly)
	Art.action(weekly, Color("#bd91ed"))
	daily_rows.add_child(weekly)
	var challenge := _button("DAILY RUSH",_open_daily_rush)
	Art.action(challenge,Color("#65bdf4"))
	daily_rows.add_child(challenge)

func _open_weekly() -> void:
	daily_dialog.hide()
	if Store.weekly_sync(data, _day()):
		dirty = true
		_save()
	weekly_page = 0
	_refresh_weekly()
	_popup(weekly_dialog, Vector2i(720, 790))

func _refresh_weekly() -> void:
	for child in weekly_rows.get_children():
		weekly_rows.remove_child(child)
		child.queue_free()
	weekly_cards.clear()
	var claimed_count := 0
	for i in range(Store.WEEKLY_GOALS.size()):
		var claimed: bool = data.weekly.claimed[i]
		var ready: bool = int(data.weekly.counts[i])>=Store.WEEKLY_GOALS[i]
		claimed_count += int(claimed)
		var accent := Color("#6ed18d") if claimed else Color("#e6bc69") if ready else Color("#7899bf")
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", Art.panel(Color("#192c43"),accent,12,2))
		weekly_rows.add_child(card)
		weekly_cards.append(card)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation",8)
		card.add_child(row)
		var column := VBoxContainer.new()
		column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(column)
		var label := _label(tr(WEEKLY_LABELS[i]) + "  %d/%d" % [data.weekly.counts[i],Store.WEEKLY_GOALS[i]],18)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		column.add_child(label)
		var progress := ProgressBar.new()
		progress.max_value = Store.WEEKLY_GOALS[i]
		progress.value = int(data.weekly.counts[i])
		progress.show_percentage = false
		progress.custom_minimum_size.y = 12
		progress.add_theme_stylebox_override("fill",Art.panel(accent,accent.lightened(0.25),4))
		column.add_child(progress)
		var reward := _label(tr("+%d coins • +%d crystals • +1 chest • +100 XP") % [Store.WEEKLY_COINS[i],Store.WEEKLY_CRYSTALS[i]],15)
		reward.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		column.add_child(reward)
		var claim := _button("Claimed" if claimed else "Claim",_claim_weekly.bind(i))
		claim.custom_minimum_size = Vector2(112,54)
		claim.size_flags_horizontal = Control.SIZE_SHRINK_END
		claim.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		claim.add_theme_font_size_override("font_size",18)
		claim.disabled = claimed or not ready
		Art.action(claim,accent)
		row.add_child(claim)
	weekly_summary.text = tr("%d / 6 rewards claimed") % claimed_count + " • " + tr("Resets Monday at 00:00 UTC")
	weekly_bonus_button.text = tr("WEEKLY BONUS CLAIMED" if data.weekly.bonus_claimed else "CLAIM ALL-MODE BONUS")
	weekly_bonus_button.disabled = not Store.weekly_bonus_ready(data)
	_apply_weekly_page()

func _apply_weekly_page() -> void:
	weekly_page = clampi(weekly_page,0,1)
	for i in range(weekly_cards.size()):
		weekly_cards[i].visible = int(i/3)==weekly_page
	weekly_page_label.text = tr("Classic missions") if weekly_page==0 else tr("Mode victories")
	weekly_page_label.text += "  %d/2" % (weekly_page+1)
	weekly_previous.disabled = weekly_page==0
	weekly_next.disabled = weekly_page==1
	(weekly_rows.get_parent() as ScrollContainer).scroll_vertical = 0

func _change_weekly_page(delta: int) -> void:
	weekly_page = clampi(weekly_page+delta,0,1)
	_apply_weekly_page()

func _return_daily() -> void:
	weekly_dialog.hide()
	_open_daily()

func _claim_weekly_bonus() -> void:
	var previous: Dictionary = data.duplicate(true)
	if Store.weekly_bonus_claim(data,_day()):
		if not Store.save_state(data):
			data = previous
		else:
			dirty = false
	_refresh_weekly()
	_refresh()

func _claim_weekly(id: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward := Store.weekly_claim(data, id, _day())
	if reward.is_empty():
		_refresh_weekly()
		return
	if not Store.save_state(data):
		data = previous
		_refresh_weekly()
		return
	dirty = false
	_refresh_weekly()
	_refresh()

func _claim_daily(id: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward: int = Store.daily_claim(data, id, _day())
	if reward <= 0:
		data = previous
		_refresh_daily()
		return
	Pass.earn(data.destroyer_pass, 40)
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_daily()
	_refresh()

func _build_pass_dialog() -> void:
	pass_dialog = AcceptDialog.new()
	pass_dialog.title = "Destroyer Pass • Season 1"
	pass_dialog.ok_button_text = "Close"
	add_child(pass_dialog)
	_style_dialog(pass_dialog)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 8)
	pass_dialog.add_child(content)
	pass_summary = _label("", 20)
	content.add_child(pass_summary)
	pass_progress = ProgressBar.new()
	pass_progress.max_value = Pass.MAX_XP
	pass_progress.show_percentage = false
	pass_progress.custom_minimum_size.y = 18
	pass_progress.add_theme_stylebox_override("background", Art.panel(Color("#192638"), Color("#58728a"), 5))
	pass_progress.add_theme_stylebox_override("fill", AtlasSkin.bar_fill("energy_fill",Art.panel(Color("#e7ad45"), Color("#ffe4a0"), 5)))
	content.add_child(pass_progress)
	content.add_child(_label("Earn pass XP by playing. Season 1 has no deadline.", 15))
	pass_claim_all = _button("CLAIM ALL FREE REWARDS",_claim_all_pass)
	Art.action(pass_claim_all,Color("#6ed18d"))
	content.add_child(pass_claim_all)
	var premium_toggle := CheckButton.new()
	premium_toggle.text = tr("Show premium preview (purchases disabled)")
	premium_toggle.custom_minimum_size.y = 46
	premium_toggle.add_theme_font_size_override("font_size",18)
	premium_toggle.set_pressed_no_signal(pass_show_premium)
	premium_toggle.toggled.connect(_toggle_pass_premium)
	content.add_child(premium_toggle)
	var page_nav := HBoxContainer.new()
	content.add_child(page_nav)
	pass_previous = _button("‹",_change_pass_page.bind(-1))
	pass_next = _button("›",_change_pass_page.bind(1))
	pass_page_label = _label("",22)
	pass_page_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for button in [pass_previous,pass_next]:
		button.custom_minimum_size = Vector2(80,54)
		Art.action(button,Color("#65bdf4"))
	page_nav.add_child(pass_previous)
	page_nav.add_child(pass_page_label)
	page_nav.add_child(pass_next)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0,220)
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	content.add_child(scroll)
	pass_rows = VBoxContainer.new()
	pass_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pass_rows.add_theme_constant_override("separation", 7)
	scroll.add_child(pass_rows)

func _open_pass_from_shop() -> void:
	shop_dialog.hide()
	_open_pass()

func _open_pass() -> void:
	pass_page = clampi(int(maxi(0,Pass.unlocked(data.destroyer_pass)-1)/PASS_PAGE_SIZE),0,ceili(float(Pass.TIERS)/PASS_PAGE_SIZE)-1)
	_refresh_pass()
	_popup(pass_dialog, Vector2i(900,850))

func _change_pass_page(delta: int) -> void:
	pass_page = clampi(pass_page+delta,0,ceili(float(Pass.TIERS)/PASS_PAGE_SIZE)-1)
	_apply_pass_page()

func _apply_pass_page() -> void:
	var pages := ceili(float(Pass.TIERS)/PASS_PAGE_SIZE)
	for i in range(pass_rows.get_child_count()):
		pass_rows.get_child(i).visible = int(i/PASS_PAGE_SIZE)==pass_page
	pass_page_label.text = "%d / %d" % [pass_page+1,pages]
	pass_previous.disabled = pass_page==0
	pass_next.disabled = pass_page>=pages-1
	var scroll := pass_rows.get_parent() as ScrollContainer
	scroll.scroll_vertical = 0

func _pass_reward_text(tier: int, premium: bool) -> String:
	var reward := Pass.reward(tier, premium)
	var result := tr("%d coins / %d hero XP") % [reward.coins, reward.hero_xp]
	if reward.chests > 0:
		result += "\n" + tr("+1 earned chest")
	if reward.skin > 0:
		result += "\n" + tr("Skin: %s") % tr(SKIN_NAMES[reward.skin])
	return result

func _refresh_pass() -> void:
	var state: Dictionary = data.destroyer_pass
	var level := Pass.unlocked(state)
	pass_summary.text = tr("Tier %d / %d • %d / %d pass XP") % [level, Pass.TIERS, state.xp, Pass.MAX_XP]
	pass_progress.value = state.xp
	var available := Pass.claimable_count(state)
	pass_claim_all.text = tr("CLAIM ALL FREE REWARDS (%d)") % available
	pass_claim_all.disabled = available==0
	pass_premium_cards.clear()
	for child in pass_rows.get_children():
		pass_rows.remove_child(child)
		child.queue_free()
	for tier in range(1, Pass.TIERS + 1):
		var panel := PanelContainer.new()
		panel.add_theme_stylebox_override("panel", AtlasSkin.frame("free_cell",Art.panel(Color("#22364d"), Color("#59718b"), 12)))
		pass_rows.add_child(panel)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 7)
		panel.add_child(row)
		var rank := _label("%02d" % tier, 23)
		rank.custom_minimum_size.x = 40
		row.add_child(rank)
		var free_column := VBoxContainer.new()
		free_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(free_column)
		free_column.add_child(_illustrated_label(chest_art[0] if tier % 5 == 0 else badge_art[1], tr("FREE"), 15))
		free_column.add_child(_label(_pass_reward_text(tier, false), 15))
		var claim := _button("Claimed" if Pass.is_claimed(state, tier) else "Claim" if tier <= level else "Locked", _claim_pass.bind(tier))
		claim.custom_minimum_size.y = 54
		claim.disabled = tier > level or Pass.is_claimed(state, tier)
		Art.action(claim, Color("#67cb8c"))
		free_column.add_child(claim)
		var premium_panel := PanelContainer.new()
		premium_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		premium_panel.add_theme_stylebox_override("panel",AtlasSkin.frame("premium_cell",Art.panel(Color("#192c43"),Color("#b28ae6"),10)))
		row.add_child(premium_panel)
		pass_premium_cards.append(premium_panel)
		premium_panel.visible = pass_show_premium
		var paid_column := VBoxContainer.new()
		premium_panel.add_child(paid_column)
		paid_column.add_child(_illustrated_label(generated_rewards[2], tr("PREMIUM"), 15))
		paid_column.add_child(_label(_pass_reward_text(tier, true), 15))
		var locked := _label("Not available", 15)
		locked.add_theme_color_override("font_color", Color("#e6bc69"))
		paid_column.add_child(locked)
	_apply_pass_page()

func _toggle_pass_premium(enabled: bool) -> void:
	pass_show_premium = enabled
	for panel in pass_premium_cards:
		panel.visible = enabled

func _claim_all_pass() -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward := Pass.claim_all(data)
	if int(reward.count)==0:
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_pass()
	_refresh()

func _claim_pass(tier: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward: Dictionary = Pass.claim(data, tier)
	if reward.is_empty():
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_pass()
	_refresh()

func _equip_skin(index: int) -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	if not Pass.equip_skin(data.destroyer_pass, index):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_hero()

func _build_rpg_dialogs() -> void:
	hero_dialog = AcceptDialog.new()
	hero_dialog.title = "Hero & loot"
	hero_dialog.ok_button_text = "Close"
	add_child(hero_dialog)
	_style_dialog(hero_dialog)
	var hero_content := VBoxContainer.new()
	hero_dialog.add_child(hero_content)
	var tabs := HBoxContainer.new()
	hero_content.add_child(tabs)
	for i in range(3):
		var tab := _button(["PROFILE","CHESTS","INVENTORY"][i],_select_hero_section.bind(i))
		tab.custom_minimum_size.y = 62
		tab.add_theme_font_size_override("font_size",20)
		Art.action(tab,Color("#65bdf4"))
		tabs.add_child(tab)
		hero_tabs.append(tab)
	hero_scroll = ScrollContainer.new()
	hero_scroll.custom_minimum_size = Vector2(0,220)
	hero_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	hero_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	hero_content.add_child(hero_scroll)
	hero_rows = VBoxContainer.new()
	hero_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hero_rows.add_theme_constant_override("separation",8)
	hero_scroll.add_child(hero_rows)
	talent_dialog = AcceptDialog.new()
	talent_dialog.title = "Permanent talents"
	talent_dialog.ok_button_text = "Close"
	add_child(talent_dialog)
	_style_dialog(talent_dialog)
	talent_rows = VBoxContainer.new()
	talent_rows.add_theme_constant_override("separation", 10)
	talent_dialog.add_child(talent_rows)
	shop_dialog = AcceptDialog.new()
	shop_dialog.title = "Workshop & shop"
	shop_dialog.ok_button_text = "Close"
	add_child(shop_dialog)
	_style_dialog(shop_dialog)
	var shop_content := VBoxContainer.new()
	shop_dialog.add_child(shop_content)
	shop_wallet = _label("",19)
	shop_content.add_child(shop_wallet)
	var shop_tab_row := HBoxContainer.new()
	shop_content.add_child(shop_tab_row)
	for i in range(3):
		var tab := _button(["MATERIALS","FORGE","PREVIEW"][i],_select_shop_page.bind(i))
		tab.custom_minimum_size.y = 56
		tab.add_theme_font_size_override("font_size",18)
		shop_tab_row.add_child(tab)
		shop_tabs.append(tab)
	var shop_scroll := ScrollContainer.new()
	shop_scroll.custom_minimum_size = Vector2(0,220)
	shop_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	shop_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	shop_content.add_child(shop_scroll)
	shop_rows = VBoxContainer.new()
	shop_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	shop_rows.add_theme_constant_override("separation", 10)
	shop_scroll.add_child(shop_rows)
	_build_shop_cards()
	records_dialog = AcceptDialog.new()
	records_dialog.title = "Personal records • local"
	records_dialog.ok_button_text = "Close"
	add_child(records_dialog)
	_style_dialog(records_dialog)
	var record_content := VBoxContainer.new()
	records_dialog.add_child(record_content)
	records_tabs = OptionButton.new()
	records_tabs.custom_minimum_size.y = 60
	records_tabs.add_theme_font_size_override("font_size",22)
	for name in ["CAREER","SCRAPYARD","REACTOR","HARBOR","FROST","MAGMA"]:
		records_tabs.add_item(name)
	records_tabs.item_selected.connect(_refresh_records)
	record_content.add_child(records_tabs)
	records_text = _label("",24)
	record_content.add_child(records_text)
	career_open_button = _button("CAREER CHALLENGES",_open_career)
	Art.action(career_open_button,Color("#e6bc69"))
	record_content.add_child(career_open_button)
	_build_career_dialog()

func _select_hero_section(index: int) -> void:
	if chest_revealing and index!=1:
		return
	hero_section = clampi(index,0,2)
	for i in range(hero_pages.size()):
		hero_pages[i].visible = i==hero_section
	for i in range(hero_tabs.size()):
		hero_tabs[i].disabled = i==hero_section or chest_revealing
	hero_scroll.scroll_vertical = 0

func _open_hero() -> void:
	if not chest_revealing:
		hero_section = 0
		_refresh_hero()
	_popup(hero_dialog, Vector2i(760, 850))

func _open_loot() -> void:
	hero_section = 1
	if not chest_revealing:
		_refresh_hero()
	_popup(hero_dialog, Vector2i(760,850))

func _refresh_hero() -> void:
	for child in hero_rows.get_children():
		hero_rows.remove_child(child)
		child.queue_free()
	hero_pages.clear()
	for i in range(3):
		var page := VBoxContainer.new()
		page.add_theme_constant_override("separation",8)
		hero_rows.add_child(page)
		hero_pages.append(page)
	var profile := hero_pages[0]
	var chests := hero_pages[1]
	var inventory := hero_pages[2]
	var picture := TextureRect.new()
	picture.texture = hero_art
	picture.modulate = SKIN_COLORS[int(data.destroyer_pass.skin)]
	picture.custom_minimum_size = Vector2(180, 190)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var hero_display := HBoxContainer.new()
	hero_display.alignment = BoxContainer.ALIGNMENT_CENTER
	profile.add_child(hero_display)
	var left_gear := VBoxContainer.new()
	left_gear.alignment = BoxContainer.ALIGNMENT_CENTER
	hero_display.add_child(left_gear)
	left_gear.add_child(_equipped_badge(0))
	left_gear.add_child(_equipped_badge(2))
	hero_display.add_child(picture)
	var right_gear := VBoxContainer.new()
	right_gear.alignment = BoxContainer.ALIGNMENT_CENTER
	hero_display.add_child(right_gear)
	right_gear.add_child(_equipped_badge(1))
	var skins := GridContainer.new()
	skins.columns = 4 if size.x>=900 else 2
	profile.add_child(skins)
	for index in range(4):
		var skin := _button(SKIN_NAMES[index], _equip_skin.bind(index))
		skin.custom_minimum_size.y = 54
		skin.add_theme_font_size_override("font_size",20)
		skin.disabled = (int(data.destroyer_pass.skin_mask) & (1 << index)) == 0 or int(data.destroyer_pass.skin) == index
		Art.action(skin, SKIN_COLORS[index].darkened(0.25))
		skins.add_child(skin)
	profile.add_child(_illustrated_label(badge_art[1], tr("HERO LEVEL %d   •   %d XP") % [Hero.level(data.hero), data.hero.xp], 23))
	var hero_level := Hero.level(data.hero)
	var xp_bar := ProgressBar.new()
	xp_bar.max_value = 50 * hero_level * hero_level - 50 * (hero_level - 1) * (hero_level - 1)
	xp_bar.value = xp_bar.max_value if hero_level >= 100 else int(data.hero.xp) - 50 * (hero_level - 1) * (hero_level - 1)
	xp_bar.custom_minimum_size.y = 12
	xp_bar.show_percentage = false
	xp_bar.add_theme_stylebox_override("background", Art.panel(Color("#192638"), Color("#58728a"), 5))
	xp_bar.add_theme_stylebox_override("fill", AtlasSkin.bar_fill("energy_fill",Art.panel(Color("#7fbcf6"), Color("#c7e7ff"), 5)))
	profile.add_child(xp_bar)
	var talents := _button(tr("TALENTS • %d points available") % Hero.talent_points(data.hero), _open_talents)
	_decorate_button(talents, badge_art[1], 32)
	Art.action(talents, Color("#bd91ed"))
	talents.disabled = chest_revealing
	profile.add_child(talents)
	var resources := HBoxContainer.new()
	profile.add_child(resources)
	var scrap_label := _illustrated_label(badge_art[0],tr("SCRAP %d") % int(data.hero.scrap),19)
	scrap_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	resources.add_child(scrap_label)
	var crystal_label := _illustrated_label(final_art[2],tr("CRYSTALS %d") % int(data.hero.crystals),19)
	crystal_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	resources.add_child(crystal_label)
	var shortcuts := HBoxContainer.new()
	profile.add_child(shortcuts)
	var inv := _button("INVENTORY",_select_hero_section.bind(2))
	Art.action(inv,Color("#65bdf4"))
	shortcuts.add_child(inv)
	var loot := _button(tr("LOOT") + " %d" % int(data.hero.chests),_select_hero_section.bind(1))
	Art.action(loot,Color("#e6bc69"))
	shortcuts.add_child(loot)
	var loot_panel := PanelContainer.new()
	loot_panel.add_theme_stylebox_override("panel", AtlasSkin.frame("chest_panel",Art.panel(Color("#1b2b42"), Color("#cf9e49"), 18, 3)))
	chests.add_child(loot_panel)
	var loot_column := VBoxContainer.new()
	loot_panel.add_child(loot_column)
	loot_picture = TextureRect.new()
	loot_picture.texture = chest_art[0] if last_loot.is_empty() or chest_revealing else gear_art[int(last_loot.slot) * 4 + int(last_loot.tier)]
	loot_picture.custom_minimum_size = Vector2(150, 164)
	loot_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	loot_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	loot_column.add_child(loot_picture)
	if not last_loot.is_empty() and not chest_revealing:
		var result_label := _label("%s • %s" % [tr(Hero.RARITY[last_loot.tier]), tr(Hero.SLOTS[last_loot.slot])], 20)
		result_label.add_theme_color_override("font_color", Color(LootArt.COLORS[last_loot.tier]))
		loot_column.add_child(result_label)
		if last_loot.duplicate:
			loot_column.add_child(_label(tr("+%d coins") % int(last_loot.coins) + " • " + tr("+%d scrap") % int(last_loot.get("scrap",0)), 15))
	var chest := _button(tr("OPEN EARNED CHEST  •  %d") % data.hero.chests, _open_earned_chest)
	chest.disabled = int(data.hero.chests) <= 0 or chest_revealing
	Art.action(chest, Color("#e6bc69"))
	loot_column.add_child(chest)
	chests.add_child(_label("Common 60% • Rare 30% • Epic 8% • Legendary 2%\nOne chest per cleared stage. Extra chest for bosses.", 15))
	inventory_set_toggle = _button("EQUIPMENT SETS ▾" if inventory_sets_expanded else "EQUIPMENT SETS ▸",_toggle_inventory_sets)
	inventory_set_toggle.custom_minimum_size.y = 52
	Art.action(inventory_set_toggle,Color("#bd91ed"))
	inventory.add_child(inventory_set_toggle)
	var workshop := _button(tr("OPEN FORGE"),_open_forge_from_inventory)
	Art.action(workshop,Color("#e6bc69"))
	inventory.add_child(workshop)
	inventory_set_card = _equipment_set_panel()
	inventory_set_card.visible = inventory_sets_expanded
	inventory.add_child(inventory_set_card)
	inventory_stats = _label("", 16)
	inventory.add_child(inventory_stats)
	var owned_filter := CheckButton.new()
	owned_filter.text = tr("Owned items only")
	owned_filter.custom_minimum_size.y = 48
	owned_filter.add_theme_font_size_override("font_size",20)
	owned_filter.set_pressed_no_signal(inventory_owned_only)
	owned_filter.toggled.connect(_toggle_inventory_owned)
	inventory.add_child(owned_filter)
	var filters := GridContainer.new()
	filters.columns = 2
	inventory.add_child(filters)
	for index in range(-1, 3):
		var filter := _button("ALL" if index == -1 else Hero.SLOTS[index], _filter_inventory.bind(index))
		filter.add_theme_font_size_override("font_size",20)
		filter.custom_minimum_size.y = 54
		Art.action(filter, Color("#e6bc69") if inventory_filter == index else Color("#7092b3"))
		filters.add_child(filter)
	inventory_grid = GridContainer.new()
	inventory_grid.columns = 3 if size.x>=900 else 2
	inventory_grid.add_theme_constant_override("h_separation", 6)
	inventory_grid.add_theme_constant_override("v_separation", 8)
	inventory.add_child(inventory_grid)
	_populate_inventory()
	_select_hero_section(hero_section)

func _open_talents() -> void:
	if chest_revealing:
		return
	hero_dialog.hide()
	_refresh_talents()
	_popup(talent_dialog, Vector2i(530, 560))

func _refresh_talents() -> void:
	for child in talent_rows.get_children():
		talent_rows.remove_child(child)
		child.queue_free()
	talent_rows.add_child(_label(tr("%d talent points available") % Hero.talent_points(data.hero), 24))
	talent_rows.add_child(_label("Earn one point every two hero levels. Talents survive prestige.", 16))
	var descriptions := ["+%d manual damage • +%d special damage", "+%d drone damage", "+%d%% object coins"]
	for branch in range(Hero.TALENT_NAMES.size()):
		var current := Hero.talent_rank(data.hero, branch)
		var cost := Hero.talent_cost(data.hero, branch)
		var amount := Hero.talent_bonus(data.hero, branch)
		var panel := PanelContainer.new()
		panel.add_theme_stylebox_override("panel", Art.panel(Color("#192c43"), Color("#bd91ed"), 12, 2))
		talent_rows.add_child(panel)
		var content := VBoxContainer.new()
		panel.add_child(content)
		content.add_child(_illustrated_label(ui_icons[0] if branch == 0 else (ui_icons[1] if branch == 1 else badge_art[0]), tr(Hero.TALENT_NAMES[branch]) + "  %d/%d" % [current, Hero.TALENT_MAX], 19))
		content.add_child(_label(tr(descriptions[branch]) % ([amount, amount * 2] if branch == 0 else [amount]), 16))
		var buy := _button(tr("MAX RANK") if cost == 0 else tr("NEXT RANK • %d points") % cost, _buy_talent.bind(branch))
		buy.disabled = cost == 0 or Hero.talent_points(data.hero) < cost
		Art.action(buy, Color("#bd91ed"))
		content.add_child(buy)
	var back := _button("BACK TO HERO", _return_from_talents)
	Art.action(back, Color("#79acd8"))
	talent_rows.add_child(back)

func _return_from_talents() -> void:
	talent_dialog.hide()
	_open_hero()

func _buy_talent(branch: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	if not Hero.spend_talent(data.hero, branch):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_talents()
	_refresh()

func _gear_frame(tier: int,owned: bool,equipped: bool) -> StyleBoxFlat:
	var accent := Color(LootArt.COLORS[clampi(tier,0,4)]) if owned else Color("#405168")
	var style := Art.panel(Color("#18283d").lerp(accent,0.10 if owned else 0.02),accent,12,2)
	style.shadow_color = Color(accent,0.22 if owned and data.effects else 0.0)
	style.shadow_size = 5 if owned and data.effects else 0
	if equipped:
		style.set_border_width_all(3)
		style.border_color = accent.lightened(0.35)
	return style

func _equipped_badge(slot: int) -> PanelContainer:
	var tier := int(data.hero.gear[slot])
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel",_gear_frame(maxi(0,tier),tier>=0,tier>=0))
	var column := VBoxContainer.new()
	card.add_child(column)
	var picture := _badge_picture(gear_art[Hero.item_index(slot,maxi(0,tier))], 54)
	picture.modulate = Color.WHITE if tier >= 0 else Color("#526478")
	column.add_child(picture)
	column.add_child(_label(tr(Hero.SLOTS[slot]), 12))
	column.add_child(_label(tr(Hero.RARITY[tier]) if tier>=0 else tr("Empty"),14))
	column.add_child(_label(_gear_bonus_text(slot,tier) if tier>=0 else "—",15))
	return card

func _equipment_set_panel() -> PanelContainer:
	var bonuses := Hero.set_bonuses(data.hero)
	var active := int(bonuses.tier)
	var panel := PanelContainer.new()
	var accent := Color(LootArt.COLORS[active]) if active >= 0 else Color("#607d96")
	panel.add_theme_stylebox_override("panel", Art.panel(Color("#192c43"), accent, 14, 2))
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 6)
	panel.add_child(column)
	column.add_child(_label("EQUIPMENT SETS", 20))
	if active >= 0:
		column.add_child(_illustrated_label(gear_art[Hero.item_index(0,active)], tr(Hero.SET_NAMES[active]) + "  %d/3" % int(bonuses.pieces), 19))
		column.add_child(_label(tr("+%d manual DMG • +%d special DMG") % [bonuses.damage, bonuses.special], 16))
		column.add_child(_label(tr("+%d%% object coins") % int(bonuses.coins), 16))
	else:
		column.add_child(_label("No active set", 18))
	column.add_child(_label("Equip two matching pieces for damage, three for extra coins.", 15))
	for tier in range(Hero.SET_NAMES.size()):
		var pieces := Hero.set_pieces(data.hero, tier)
		var row := HBoxContainer.new()
		column.add_child(row)
		row.add_child(_badge_picture(gear_art[Hero.item_index(0,tier)], 32))
		var label := _label(tr(Hero.SET_NAMES[tier]) + "  %d/3" % pieces, 15)
		label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		row.add_child(label)
		var progress := ProgressBar.new()
		progress.max_value = 3
		progress.value = pieces
		progress.show_percentage = false
		progress.custom_minimum_size = Vector2(70, 12)
		progress.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		progress.add_theme_stylebox_override("fill", Art.panel(Color(LootArt.COLORS[tier]), Color(LootArt.COLORS[tier]), 4))
		row.add_child(progress)
	return panel

func _gear_bonus_text(slot: int, tier: int) -> String:
	var amount: int = Hero.item_bonus(data.hero, slot, tier)
	if slot == 0:
		return tr("+%d DMG") % amount
	if slot == 1:
		return tr("+%d special DMG") % amount
	return tr("+%d%% coins") % amount

func _toggle_inventory_sets() -> void:
	inventory_sets_expanded = not inventory_sets_expanded
	inventory_set_card.visible = inventory_sets_expanded
	inventory_set_toggle.text = tr("EQUIPMENT SETS ▾" if inventory_sets_expanded else "EQUIPMENT SETS ▸")

func _toggle_inventory_owned(enabled: bool) -> void:
	inventory_owned_only = enabled
	_populate_inventory()

func _filter_inventory(slot: int) -> void:
	if chest_revealing:
		return
	inventory_filter = clampi(slot, -1, 2)
	_refresh_hero()

func _populate_inventory() -> void:
	for child in inventory_grid.get_children():
		inventory_grid.remove_child(child)
		child.queue_free()
	var owned_count := 0
	for slot in range(3):
		for tier in range(Hero.RARITY.size()):
			var owned := (int(data.hero.owned[slot]) & (1 << tier)) != 0
			if owned:
				owned_count += 1
			if inventory_filter != -1 and slot != inventory_filter:
				continue
			if inventory_owned_only and not owned:
				continue
			var equipped := int(data.hero.gear[slot]) == tier
			var card := PanelContainer.new()
			card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			var accent := Color(LootArt.COLORS[tier]) if owned else Color("#405168")
			card.add_theme_stylebox_override("panel",_gear_frame(tier,owned,equipped))
			inventory_grid.add_child(card)
			var column := VBoxContainer.new()
			card.add_child(column)
			var art := TextureRect.new()
			art.texture = gear_art[Hero.item_index(slot,tier)]
			art.custom_minimum_size = Vector2(90, 110)
			art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			art.modulate = Color.WHITE if owned else Color("#485368")
			column.add_child(art)
			var rarity := _label(tr(Hero.RARITY[tier]), 18)
			rarity.add_theme_color_override("font_color", accent)
			column.add_child(rarity)
			column.add_child(_label(tr(Hero.SLOTS[slot]) + (" • Lv %d" % Hero.rank(data.hero,slot,tier) if owned else ""), 16))
			if owned:
				var rank_meter := ProgressBar.new()
				rank_meter.max_value = Hero.MAX_RANK
				rank_meter.value = Hero.rank(data.hero,slot,tier)
				rank_meter.show_percentage = false
				rank_meter.custom_minimum_size.y = 8
				rank_meter.add_theme_stylebox_override("fill",Art.panel(accent,accent.lightened(0.2),3))
				column.add_child(rank_meter)
			column.add_child(_label(_gear_bonus_text(slot,tier), 17))
			var equip := _button("Equipped" if equipped else "Equip" if owned else "Locked", _equip_loot.bind(slot,tier))
			equip.custom_minimum_size.y = 54
			equip.add_theme_font_size_override("font_size",18)
			equip.disabled = not owned or equipped or chest_revealing
			Art.action(equip, accent)
			column.add_child(equip)
			if tier==4 and not owned:
				var craft := _button("FORGE MYTHIC", _craft_mythic.bind(slot))
				craft.custom_minimum_size.y = 62
				craft.add_theme_font_size_override("font_size",18)
				craft.disabled = chest_revealing or not Hero.can_craft(data,slot)
				Art.action(craft,Color("#ff7596"))
				column.add_child(_label("Legendary Lv 5 • 25k coins • 120 scrap • 15 crystals",15))
				column.add_child(craft)
			if owned:
				var cost: Dictionary = Hero.upgrade_cost(data.hero, slot, tier)
				var enhance := _button(tr("MAX") if cost.is_empty() else tr("Upgrade\n%d scrap / %s coins") % [cost.scrap, _short_number(int(cost.coins))], _upgrade_gear.bind(slot,tier))
				enhance.custom_minimum_size.y = 62
				enhance.add_theme_font_size_override("font_size",17)
				enhance.disabled = cost.is_empty() or chest_revealing or int(data.hero.scrap) < int(cost.get("scrap",0)) or int(data.coins) < int(cost.get("coins",0))
				Art.action(enhance, Color("#6ed18d"))
				column.add_child(enhance)
	inventory_stats.text = tr("INVENTORY • %d / 15 discovered") % owned_count
	if inventory_grid.get_child_count()==0:
		inventory_stats.text += "\n" + tr("No owned items in this filter")


func _reveal_chest_texture(tier: int) -> Texture2D:
	match tier:
		1: return AtlasSkin.art("chest_rare",expansion_art[2])
		2: return AtlasSkin.art("chest_epic",reward_fx2_art[0])
		3: return AtlasSkin.art("chest_legendary",expansion_art[3])
		_: return chest_art[0]

func _open_earned_chest() -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	var result: Dictionary = Hero.open_chest(data.hero, randi_range(0,99), randi_range(0,2))
	if result.is_empty():
		return
	_credit(int(result.coins))
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	last_loot = result
	chest_revealing = true
	hero_section = 1
	_refresh_hero()
	_refresh()
	loot_picture.texture = _reveal_chest_texture(int(result.tier))
	if data.effects:
		var aura := RevealAura.new()
		aura.tint = Color(LootArt.COLORS[int(result.tier)])
		aura.rays = _rarity_aura(int(result.tier))
		loot_picture.add_child(aura)
		aura.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var reveal := create_tween()
		loot_picture.pivot_offset = loot_picture.size * 0.5
		loot_picture.scale = Vector2(0.72, 0.72)
		reveal.tween_property(loot_picture, "scale", Vector2.ONE, 0.70).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		await reveal.finished
	else:
		await get_tree().process_frame
	chest_revealing = false
	_refresh_hero()

func _craft_mythic(slot: int) -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	if not Hero.craft_mythic(data,slot):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_hero()
	_refresh()

func _upgrade_gear(slot: int, tier: int) -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	if not Hero.upgrade(data, slot, tier):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_hero()
	_refresh()

func _equip_loot(slot: int, tier: int) -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	if not Hero.equip(data.hero, slot, tier):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_hero()
	_refresh()

func _select_shop_page(page: int) -> void:
	shop_page = clampi(page,0,2)
	_build_shop_cards()

func _select_forge_slot(index: int) -> void:
	shop_forge_slot = clampi(index,0,2)
	_build_shop_cards()

func _buy_materials(id: int) -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	if not Hero.buy_materials(data,id):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_build_shop_cards()
	_refresh()

func _forge_item(slot: int,tier: int) -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	if not Hero.forge(data,slot,tier):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_build_shop_cards()
	if hero_dialog.visible:
		_refresh_hero()
	_refresh()

func _open_forge_from_inventory() -> void:
	hero_dialog.hide()
	shop_page = 1
	_build_shop_cards()
	_popup(shop_dialog,Vector2i(850,850))

func _build_shop_cards() -> void:
	for child in shop_rows.get_children():
		shop_rows.remove_child(child)
		child.queue_free()
	shop_wallet.text = tr("%s coins • %s scrap • %s crystals") % [_short_number(int(data.coins)),_short_number(int(data.hero.scrap)),_short_number(int(data.hero.crystals))]
	for i in range(shop_tabs.size()):
		shop_tabs[i].text = tr(["MATERIALS","FORGE","PREVIEW"][i])
		Art.action(shop_tabs[i],Color("#e6bc69") if shop_page==i else Color("#7092b3"))
	if shop_page==0:
		shop_rows.add_child(_label(tr("Earned coins only • fixed rewards"),19))
		for id in range(Hero.MATERIAL_OFFERS.size()):
			var offer: Dictionary = Hero.MATERIAL_OFFERS[id]
			var buy := _button(tr("%d scrap • %d crystals / %s coins") % [offer.scrap,offer.crystals,_short_number(int(offer.coins))],_buy_materials.bind(id))
			buy.custom_minimum_size.y = 72
			buy.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			_decorate_button(buy,badge_art[0] if int(offer.scrap)>0 else final_art[2],44)
			Art.action(buy,Color("#6ed18d"))
			buy.disabled = not Hero.can_buy_materials(data,id)
			shop_rows.add_child(buy)
		var exchange := _button(tr("5 crystals → 10 scrap • Balance: %d") % int(data.hero.crystals), _exchange_crystals)
		_decorate_button(exchange,final_art[2],40)
		Art.action(exchange,Color("#b68aff"))
		exchange.disabled = int(data.hero.crystals)<5 or int(data.hero.scrap)>Hero.LIMIT-10
		shop_rows.add_child(exchange)
		var pass_offer := _button(tr("DESTROYER PASS"),_open_pass_from_shop)
		Art.action(pass_offer,Color("#dba84a"))
		shop_rows.add_child(pass_offer)
		return
	if shop_page==1:
		shop_rows.add_child(_label(tr("Craft the next rarity. Keep your previous gear."),18))
		var slots := HBoxContainer.new()
		shop_rows.add_child(slots)
		for slot in range(3):
			var button := _button(tr(Hero.SLOTS[slot]),_select_forge_slot.bind(slot))
			button.add_theme_font_size_override("font_size",18)
			Art.action(button,Color("#e6bc69") if slot==shop_forge_slot else Color("#7092b3"))
			slots.add_child(button)
		for tier in range(1,Hero.RARITY.size()):
			var cost := Hero.recipe(tier)
			var owned := (int(data.hero.owned[shop_forge_slot])&(1<<tier))!=0
			var accent := Color(LootArt.COLORS[tier])
			var card := PanelContainer.new()
			card.add_theme_stylebox_override("panel",Art.panel(Color("#192c43"),accent,12,2))
			shop_rows.add_child(card)
			var row := HBoxContainer.new()
			card.add_child(row)
			var art := TextureRect.new()
			art.texture = gear_art[Hero.item_index(shop_forge_slot,tier)]
			art.custom_minimum_size = Vector2(90,106)
			art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			row.add_child(art)
			var col := VBoxContainer.new()
			col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(col)
			var title := _label(tr(Hero.RARITY[tier])+" • "+tr(Hero.SLOTS[shop_forge_slot]),21)
			title.add_theme_color_override("font_color",accent)
			col.add_child(title)
			col.add_child(_label(tr("Requires %s Lv %d • Current Lv %d") % [tr(Hero.RARITY[tier-1]),cost.rank,Hero.rank(data.hero,shop_forge_slot,tier-1)],15))
			col.add_child(_label(tr("%d coins • %d scrap • %d crystals") % [cost.coins,cost.scrap,cost.crystals],15))
			var craft := _button(tr("Already owned") if owned else tr("FORGE ITEM"),_forge_item.bind(shop_forge_slot,tier))
			craft.custom_minimum_size.y = 54
			Art.action(craft,accent)
			craft.disabled = owned or not Hero.can_forge(data,shop_forge_slot,tier)
			col.add_child(craft)
		return
	shop_rows.add_child(_label(tr("No real purchases or ads in this preview."),18))
	for i in range(Hero.CATALOG.size()):
		var product: Dictionary = Hero.CATALOG[i]
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", AtlasSkin.frame("product_card",Art.panel(Color("#1a2e45"), Color("#c39749"), 16, 3)))
		shop_rows.add_child(card)
		var row := HBoxContainer.new()
		card.add_child(row)
		var art := TextureRect.new()
		art.texture = [chest_art[0], chest_art[1], hero_art][i]
		art.custom_minimum_size = Vector2(95, 105)
		art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		row.add_child(art)
		var detail := VBoxContainer.new()
		detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(detail)
		detail.add_child(_label(tr(product.name), 21))
		detail.add_child(_label(tr(product.detail), 16))
		var price := _button(product.price_hint + " • " + tr("Preview"), _open_shop)
		price.disabled = true
		price.custom_minimum_size.y = 54
		price.add_theme_font_size_override("font_size",20)
		Art.action(price, Color("#dba84a"))
		detail.add_child(price)
	var ad := _button("Optional rewarded video: +250 coins\nUnavailable in this preview", _open_shop)
	ad.disabled = true
	Art.action(ad, Color("#65bdf4"))
	shop_rows.add_child(ad)
	shop_rows.add_child(_label("Earn all equipment through play. Purchases would grant fixed contents only.", 15))

func _exchange_crystals() -> void:
	var previous: Dictionary = data.duplicate(true)
	if not Hero.exchange_scrap(data.hero):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_build_shop_cards()
	_refresh()

func _open_shop() -> void:
	shop_page = 0
	_build_shop_cards()
	_popup(shop_dialog, Vector2i(850,850))

func _build_reward_center() -> void:
	reward_dialog=AcceptDialog.new()
	reward_dialog.title="Rewards"
	reward_dialog.ok_button_text="Close"
	add_child(reward_dialog)
	_style_dialog(reward_dialog)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation",7)
	reward_dialog.add_child(content)
	center_summary=_label("",21)
	content.add_child(center_summary)
	var names := ["DAILY MISSIONS","WEEKLY MISSIONS","CAREER CHALLENGES","DESTROYER PASS","CHARACTER MASTERY"]
	var callbacks := [_open_daily,_open_weekly,_open_career,_open_pass,_open_mastery]
	var accents := [Color("#65bdf4"),Color("#bd91ed"),Color("#6ed18d"),Color("#e6bc69"),Color("#f098c1")]
	for i in range(5):
		var button := _button(names[i],_reward_navigate.bind(callbacks[i]))
		button.custom_minimum_size.y=56
		button.add_theme_font_size_override("font_size",19)
		Art.action(button,accents[i])
		content.add_child(button)
		reward_category_buttons.append(button)
	reward_claim_button=_button("CLAIM ALL REWARDS",_claim_reward_center)
	reward_claim_button.custom_minimum_size.y=64
	Art.action(reward_claim_button,Color("#6ed18d"))
	content.add_child(reward_claim_button)
	reward_status=_label("",16)
	content.add_child(reward_status)
	mastery_dialog=AcceptDialog.new()
	mastery_dialog.title="Character mastery"
	mastery_dialog.ok_button_text="Close"
	add_child(mastery_dialog)
	_style_dialog(mastery_dialog)
	var mastery_content := VBoxContainer.new()
	mastery_dialog.add_child(mastery_content)
	mastery_picker=OptionButton.new()
	mastery_picker.custom_minimum_size.y=58
	mastery_picker.add_theme_font_size_override("font_size",20)
	mastery_picker.item_selected.connect(func(_id: int): _refresh_mastery())
	mastery_content.add_child(mastery_picker)
	mastery_info=_label("",20)
	mastery_content.add_child(mastery_info)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y=200
	scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	mastery_content.add_child(scroll)
	mastery_rows=VBoxContainer.new()
	mastery_rows.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	scroll.add_child(mastery_rows)
	var back := _button("REWARDS",_return_reward_center)
	mastery_content.add_child(back)

func _reward_navigate(callback: Callable) -> void:
	reward_dialog.hide()
	callback.call()

func _return_reward_center() -> void:
	mastery_dialog.hide()
	_open_reward_center()

func _open_reward_center() -> void:
	reward_status.text=""
	_refresh_reward_center()
	_popup(reward_dialog,Vector2i(700,720))

func _refresh_reward_center() -> void:
	var counts := Store.reward_counts(data,_day())
	var names := ["DAILY MISSIONS","WEEKLY MISSIONS","CAREER CHALLENGES","DESTROYER PASS","CHARACTER MASTERY"]
	var total := 0
	for i in range(counts.size()):
		total+=counts[i]
		reward_category_buttons[i].text=tr(names[i])+" • "+str(counts[i])
	center_summary.text=tr("%d rewards ready") % total
	reward_claim_button.disabled=total==0
	reward_claim_button.text=tr("CLAIM ALL REWARDS")+" • "+str(total)

func _claim_reward_center() -> void:
	var previous: Dictionary=data.duplicate(true)
	var reward := Store.claim_all_rewards(data,_day())
	if int(reward.count)==0:
		_refresh_reward_center()
		return
	if not Store.save_state(data):
		data=previous
		reward_status.text=tr("Save failed. No reward granted.")
		return
	dirty=false
	reward_status.text=tr("Claimed %d rewards • +%d coins • +%d crystals • +%d scrap • +%d chests • +%d XP") % [reward.count,reward.coins,reward.crystals,reward.scrap,reward.chests,reward.xp]
	_refresh_reward_center()
	_refresh()

func _open_mastery() -> void:
	mastery_picker.clear()
	var names: Array=Career.KIT_NAMES_DE if data.language=="de" else Career.KIT_NAMES
	for id in range(Career.KIT_COUNT):
		mastery_picker.add_item(names[id],id)
	mastery_picker.select(0)
	_refresh_mastery()
	_popup(mastery_dialog,Vector2i(720,740))

func _refresh_mastery() -> void:
	var kit := clampi(mastery_picker.selected,0,Career.KIT_COUNT-1)
	var wins := int(data.eater_career.kit_wins[kit])
	var names: Array=Career.KIT_NAMES_DE if data.language=="de" else Career.KIT_NAMES
	mastery_info.text=names[kit]+" • "+tr("%d victories • %d rewards ready") % [wins,Career.mastery_available(data.eater_career,kit)]
	for child in mastery_rows.get_children():
		mastery_rows.remove_child(child)
		child.queue_free()
	for tier in range(Career.MASTERY_GOALS.size()):
		var claimed := (int(data.eater_career.kit_mastery[kit])&(1<<tier))!=0
		var ready := wins>=int(Career.MASTERY_GOALS[tier])
		var accent := Color("#6ed18d") if claimed else Color("#e6bc69") if ready else Color("#7899bf")
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel",Art.panel(Color("#192c43"),accent,12,2))
		mastery_rows.add_child(card)
		var col := VBoxContainer.new()
		card.add_child(col)
		col.add_child(_label(tr(["BRONZE","SILVER","GOLD"][tier])+" • %d/%d" % [mini(wins,int(Career.MASTERY_GOALS[tier])),Career.MASTERY_GOALS[tier]],20))
		var meter := ProgressBar.new()
		meter.max_value=Career.MASTERY_GOALS[tier]
		meter.value=mini(wins,int(Career.MASTERY_GOALS[tier]))
		meter.show_percentage=false
		meter.custom_minimum_size.y=10
		meter.add_theme_stylebox_override("fill",Art.panel(accent,accent.lightened(0.2),4))
		col.add_child(meter)
		col.add_child(_label(tr("+%d coins • +%d crystals • +%d scrap") % [Career.MASTERY_COINS[tier],Career.MASTERY_CRYSTALS[tier],Career.MASTERY_SCRAP[tier]],16))
		var claim := _button("Claimed" if claimed else "Claim",_claim_mastery.bind(kit,tier))
		claim.custom_minimum_size.y=52
		claim.disabled=claimed or not ready
		Art.action(claim,accent)
		col.add_child(claim)

func _claim_mastery(kit: int,tier: int) -> void:
	var previous: Dictionary=data.duplicate(true)
	if not Store.claim_kit_mastery(data,kit,tier):
		return
	if not Store.save_state(data):
		data=previous
		return
	dirty=false
	_refresh_mastery()
	_refresh()

func _build_career_dialog() -> void:
	career_dialog = AcceptDialog.new()
	career_dialog.title = "Career challenges"
	career_dialog.ok_button_text = "Close"
	add_child(career_dialog)
	_style_dialog(career_dialog)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation",8)
	career_dialog.add_child(content)
	career_summary = _label("",20)
	content.add_child(career_summary)
	var nav := HBoxContainer.new()
	content.add_child(nav)
	career_previous = _button("‹",_change_career_page.bind(-1))
	career_next = _button("›",_change_career_page.bind(1))
	career_page_label = _label("",20)
	career_page_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for button in [career_previous,career_next]:
		button.custom_minimum_size = Vector2(70,50)
		button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		Art.action(button,Color("#65bdf4"))
	nav.add_child(career_previous)
	nav.add_child(career_page_label)
	nav.add_child(career_next)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0,240)
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	content.add_child(scroll)
	career_rows = VBoxContainer.new()
	career_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	career_rows.add_theme_constant_override("separation",8)
	scroll.add_child(career_rows)
	content.add_child(_label("Every goal also grants 1 chest • 150 hero XP • 100 pass XP",15))
	var back := _button("RECORDS",_return_records)
	content.add_child(back)

func _return_records() -> void:
	career_dialog.hide()
	_open_records()

func _open_career() -> void:
	records_dialog.hide()
	career_page = 0
	_refresh_career()
	_popup(career_dialog,Vector2i(760,780))

func _change_career_page(delta: int) -> void:
	career_page = clampi(career_page+delta,0,7)
	_refresh_career()

func _refresh_career() -> void:
	for child in career_rows.get_children():
		career_rows.remove_child(child)
		child.queue_free()
	var values := Store.career_values(data)
	var count := 0
	for i in range(Store.CAREER_GOALS.size()):
		count += int(Store.career_claimed(data,i))
	career_summary.text = tr("%d / 24 career rewards claimed") % count
	career_page_label.text = "%s • %d/8" % [tr(["CLASSIC","RUSH & BOSSES","WORLD EATER","MASTERY","COLLECTION","DAILY RUSH","CHARACTERS","SURVIVAL"][career_page]),career_page+1]
	career_previous.disabled = career_page==0
	career_next.disabled = career_page==7
	for id in range(career_page*3,career_page*3+3):
		var claimed := Store.career_claimed(data,id)
		var ready: bool = values[id]>=Store.CAREER_GOALS[id]
		var accent := Color("#6ed18d") if claimed else Color("#e6bc69") if ready else Color("#7899bf")
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel",Art.panel(Color("#192c43"),accent,12,2))
		career_rows.add_child(card)
		var col := VBoxContainer.new()
		card.add_child(col)
		col.add_child(_label(tr(CAREER_LABELS[id])+"  %d/%d" % [mini(values[id],Store.CAREER_GOALS[id]),Store.CAREER_GOALS[id]],19))
		var meter := ProgressBar.new()
		meter.max_value = Store.CAREER_GOALS[id]
		meter.value = mini(values[id],Store.CAREER_GOALS[id])
		meter.custom_minimum_size.y = 12
		meter.show_percentage = false
		meter.add_theme_stylebox_override("fill",Art.panel(accent,accent.lightened(0.25),4))
		col.add_child(meter)
		col.add_child(_label(tr("+%d coins • +%d crystals • +%d scrap") % [Store.CAREER_COINS[id],Store.CAREER_CRYSTALS[id],Store.CAREER_SCRAP[id]],15))
		var claim := _button("Claimed" if claimed else "Claim",_claim_career.bind(id))
		claim.disabled = claimed or not ready
		claim.custom_minimum_size.y = 54
		Art.action(claim,accent)
		col.add_child(claim)
	(career_rows.get_parent() as ScrollContainer).scroll_vertical = 0

func _claim_career(id: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	if not Store.claim_career(data,id):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_career()
	_refresh()

func _open_records() -> void:
	var german: bool = data.language=="de"
	var names := ["KARRIERE","SCHROTTPLATZ","REAKTOR","HAFEN","FROST","MAGMA"] if german else ["CAREER","SCRAPYARD","REACTOR","HARBOR","FROST","MAGMA"]
	for i in range(names.size()):
		records_tabs.set_item_text(i,names[i])
	_refresh_records(records_tabs.selected)
	var available := Store.career_available(data)
	career_open_button.text = tr("CAREER CHALLENGES") + (" • %d" % available if available>0 else "")
	_popup(records_dialog, Vector2i(720,720))

func _refresh_records(index: int) -> void:
	var profile := Career.clean(data.eater_career)
	var german: bool = data.language=="de"
	if index<=0:
		records_text.text = ("Runs: %d • Bosse: %d\nElite: %d • Stationen: %d\nExpeditionssiege: %d • Beste Masse: %d\n\nSTARTAUSRÜSTUNGEN\nSpäher: %d/3 Runs\nBastion: %d/3 Elite\nTechniker: %d/5 Stationen\n\nCLASSIC • Stufe %d • Rekordcombo %d" if german else "Runs: %d • Bosses: %d\nElites: %d • Stations: %d\nExpedition wins: %d • Best mass: %d\n\nSTARTING LOADOUTS\nScout: %d/3 runs\nBulwark: %d/3 elites\nEngineer: %d/5 stations\n\nCLASSIC • Stage %d • Best combo %d") % [profile.runs,profile.bosses,profile.elites,profile.stations,profile.expeditions,profile.best_mass,mini(3,profile.runs),mini(3,profile.elites),mini(5,profile.stations),data.hero.best_stage,data.best_combo]
		records_text.text += "\n" + tr("Demolisher %d/5 bosses • Reactor %d/1 expedition • Phantom %d/100 mass") % [mini(5,int(profile.bosses)),mini(1,int(profile.expeditions)),mini(100,int(profile.best_mass))]
		records_text.text += "\n" + tr("Kits played %d/7 • Kits victorious %d/7") % [Career.kit_count(profile,"kit_runs"),Career.kit_count(profile,"kit_wins")]
		records_text.text += "\n" + tr("Grand expedition: %d best score • %d wins") % [data.eater_grand_best,data.eater_grand_wins]
		records_text.text += "\n" + tr("Survival: %d best score • %d wins • %d/3 bosses") % [data.survival_best,data.survival_wins,data.survival_boss_best]
		records_text.text += "\n" + tr("BEST %d  •  WINS %d") % [data.rush_best, data.rush_wins] + "\n" + tr("Boss Rush: %d best score • %d wins") % [data.boss_rush_best, data.boss_rush_wins]
		records_text.text += "\n" + tr("Daily Rush: %d best score • %d rewarded days") % [data.daily_rush_lifetime_best,data.daily_rush_wins]
		return
	var stats: Dictionary = profile.regions[clampi(index-1,0,4)]
	records_text.text = ("MEDAILLEN %d/4\n\nBoss besiegen: %d/1 • 1000 Münzen\nStationen erobern: %d/3 • 750 Münzen\nElite besiegen: %d/2 • 1250 Münzen\nExperten-Sieg: %d/1 • 2500 Münzen\n\nRekord normal: %d\nRekord Experte: %d" if german else "MEDALS %d/4\n\nDefeat boss: %d/1 • 1000 coins\nCapture stations: %d/3 • 750 coins\nDefeat elites: %d/2 • 1250 coins\nExpert victory: %d/1 • 2500 coins\n\nNormal best: %d\nExpert best: %d") % [Career.medal_count(stats),mini(1,int(stats.wins)),mini(3,int(stats.stations)),mini(2,int(stats.elites)),mini(1,int(stats.expert_wins)),stats.best,stats.expert_best]

func _build_eater() -> void:
	eater_view = EaterView.new()
	var sprites: Array[Texture2D] = []
	sprites.append_array(generated_objects)
	sprites.append_array(junk_art)
	sprites.append_array(expansion_art.slice(0,2))
	sprites.append(final_art[0])
	sprites.append(final_art[1])
	eater_view.props = sprites
	eater_view.player_art = hero_art
	eater_view.enemy_art = boss_icons[1]
	eater_view.boss_art = boss_icons[0]
	eater_view.impact_art = extra_fx_art[1]
	eater_view.vault_art = expansion_art[3]
	eater_view.ground_art = world_art.texture
	add_child(eater_view)
	eater_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	eater_view.closed.connect(_show_menu)
	eater_view.fullscreen_requested.connect(_toggle_fullscreen)
	eater_view.round_ended.connect(_settle_eater)
	eater_view.workshop_requested.connect(_open_workshop)
	eater_view.double_requested.connect(_grant_eater_double)
	eater_view.hide()

func _open_online() -> void:
	if started_once:
		_save()
	playing=false
	menu_layer.hide()
	root_column.hide()
	online_view.open(String(data.language))

func _open_eater() -> void:
	if started_once:
		_save()
	playing = false
	menu_layer.hide()
	root_column.hide()
	eater_view.sound_on = sound_enabled
	eater_view.expedition_best = int(data.eater_expedition_best)
	eater_view.expedition_wins = int(data.eater_expedition_wins)
	eater_view.grand_best = int(data.eater_grand_best)
	eater_view.grand_wins = int(data.eater_grand_wins)
	eater_view.survival_best = int(data.survival_best)
	eater_view.survival_wins = int(data.survival_wins)
	eater_view.survival_boss_best = int(data.survival_boss_best)
	eater_view.endless_best = int(data.eater_endless_best)
	eater_view.endless_score = int(data.eater_endless_score)
	eater_view.daily_best = int(data.eater_daily_best)
	eater_view.daily_score = int(data.eater_daily_score)
	eater_view.daily_day = int(data.eater_daily_day)
	eater_view.set_career(data.eater_career)
	eater_view.workshop_levels = data.eater_workshop.duplicate()
	eater_view.enter(int(data.eater_best),int(data.eater_wins),not data.effects,String(data.language))

func _settle_eater() -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward: Dictionary = eater_view.run.settle(data)
	if reward.is_empty():
		return
	Store.record_eater_missions(data,_day(),int(reward.destroyed),bool(eater_view.run.won and not eater_view.run.survival))
	if not Store.save_state(data):
		data = previous
		eater_view.report(tr("Save failed. No reward granted."),int(data.eater_best),int(data.eater_wins))
		return
	dirty = false
	var message := "+%d coins • +%d XP" % [reward.coins,reward.xp]
	if data.language == "de":
		message = "+%d Münzen • +%d EP" % [reward.coins,reward.xp]
	if reward.chest:
		message += (" • +%d Truhen" if data.language == "de" else " • +%d chests") % (2 if reward.bonus_chest else 1)
	if int(reward.crystals)>0 or int(reward.scrap)>0:
		message += "\n" + tr("+%d crystals • +%d scrap") % [reward.crystals,reward.scrap]
	eater_view.expedition_best = int(data.eater_expedition_best)
	eater_view.expedition_wins = int(data.eater_expedition_wins)
	eater_view.grand_best = int(data.eater_grand_best)
	eater_view.grand_wins = int(data.eater_grand_wins)
	eater_view.survival_best = int(data.survival_best)
	eater_view.survival_wins = int(data.survival_wins)
	eater_view.survival_boss_best = int(data.survival_boss_best)
	eater_view.endless_best = int(data.eater_endless_best)
	eater_view.endless_score = int(data.eater_endless_score)
	eater_view.daily_best = int(data.eater_daily_best)
	eater_view.daily_score = int(data.eater_daily_score)
	eater_view.daily_day = int(data.eater_daily_day)
	eater_view.set_career(data.eater_career)
	if not reward.medals.is_empty():
		message += "\n"+ ("%d Medaillen • +%d Bonusmünzen" if data.language=="de" else "%d medals • +%d bonus coins") % [reward.medals.size(),reward.mastery_coins]
	for id in reward.unlocks:
		message += "\n"+("Freigeschaltet: "+Career.KIT_NAMES_DE[id] if data.language=="de" else "Unlocked: "+Career.KIT_NAMES[id])
	eater_view.report(message,int(data.eater_best),int(data.eater_wins))
	last_eater_coins = int(reward.coins)
	eater_view.offer_double(last_eater_coins)
	_refresh()

# Rewarded double: grants the coins of the last settled run exactly once.
func _grant_eater_double() -> void:
	if last_eater_coins<=0:
		return
	var amount := last_eater_coins
	last_eater_coins = 0
	data.coins = mini(1000000000000,int(data.coins)+amount)
	Store.save_state(data)
	eater_view.double_button.hide()
	eater_view.feedback.text = tr("+%d coins") % amount if data.language!="de" else "+%d Münzen" % amount
	_refresh()

func _open_workshop() -> void:
	if not is_instance_valid(workshop_dialog):
		workshop_dialog = AcceptDialog.new()
		workshop_dialog.title = tr("Workshop")
		workshop_dialog.ok_button_text = tr("Close")
		add_child(workshop_dialog)
		_style_dialog(workshop_dialog)
		workshop_rows = VBoxContainer.new()
		workshop_rows.add_theme_constant_override("separation",10)
		workshop_dialog.add_child(workshop_rows)
	_refresh_workshop()
	_popup(workshop_dialog,Vector2i(560,620))

func _refresh_workshop() -> void:
	for child in workshop_rows.get_children():
		child.queue_free()
	var german: bool = data.language=="de"
	var wallet := _label(("%s Münzen" if german else "%s coins") % _short_number(int(data.coins)),26)
	wallet.add_theme_color_override("font_color",Color("#ffd37c"))
	workshop_rows.add_child(wallet)
	var names: Array = EaterRules.WORKSHOP_NAMES_DE if german else EaterRules.WORKSHOP_NAMES
	for i in range(4):
		var level: int = int(data.eater_workshop[i])
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel",AtlasSkin.card(Color("#1a2640"),Color("#2c3d5f"),16))
		workshop_rows.add_child(row)
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation",10)
		row.add_child(line)
		var info := VBoxContainer.new()
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(info)
		var title := _label(String(names[i]),19)
		title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		info.add_child(title)
		var bar := ProgressBar.new()
		bar.max_value = EaterRules.WORKSHOP_MAX
		bar.value = level
		bar.show_percentage = false
		bar.custom_minimum_size.y = 12
		bar.add_theme_stylebox_override("background",AtlasSkin.card(Color("#0e1524"),Color("#0e1524"),6))
		bar.add_theme_stylebox_override("fill",AtlasSkin.bar_fill("energy_fill",null))
		info.add_child(bar)
		var buy: Button
		if level>=EaterRules.WORKSHOP_MAX:
			buy = _button("MAX",func() -> void: pass)
			buy.disabled = true
		else:
			var cost: int = EaterRules.workshop_cost(level)
			buy = _button(_short_number(cost),_buy_workshop.bind(i))
			buy.disabled = int(data.coins)<cost
			Art.action(buy,Color("#3fd174"))
		buy.custom_minimum_size = Vector2(130,60)
		line.add_child(buy)

func _buy_workshop(id: int) -> void:
	var level: int = int(data.eater_workshop[id])
	if level>=EaterRules.WORKSHOP_MAX:
		return
	var cost: int = EaterRules.workshop_cost(level)
	if int(data.coins)<cost:
		return
	data.coins = int(data.coins)-cost
	data.eater_workshop[id] = level+1
	Store.save_state(data)
	eater_view.workshop_levels = data.eater_workshop.duplicate()
	_refresh_workshop()
	_refresh()

func _build_rush() -> void:
	rush_view = RushView.new()
	var rush_art: Array[Texture2D] = [generated_objects[0], junk_art[1], extra_fx_art[1]]
	rush_view.target_art = rush_art
	rush_view.hazard_art = generated_objects[3]
	rush_view.boss_art = boss_icons[_world()]
	var lineup: Array[Texture2D] = [boss_icons[0], boss_icons[1], boss_icons[2]]
	rush_view.boss_lineup = lineup
	rush_view.hit_art = extra_fx_art[1]
	add_child(rush_view)
	rush_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rush_view.closed.connect(_close_rush)
	rush_view.round_ended.connect(_settle_rush)
	rush_view.hide()

func _open_boss_rush() -> void:
	_enter_rush(true)

func _open_rush() -> void:
	_enter_rush(false)

func _open_daily_rush() -> void:
	if is_instance_valid(daily_dialog):
		daily_dialog.hide()
	_enter_rush(false,true)

func _enter_rush(bosses: bool,daily_challenge: bool = false) -> void:
	rush_return_playing = playing
	if started_once:
		_save()
	playing = false
	root_column.hide()
	menu_layer.hide()
	rush_view.boss_art = boss_icons[_world()]
	if daily_challenge:
		var today := _day()
		var same_day := int(data.daily_rush_day)==today
		rush_view.enter(int(data.daily_rush_best) if same_day else 0,int(data.daily_rush_wins),not data.effects,false,today,today<int(data.daily_rush_day) or (same_day and data.daily_rush_claimed))
	else:
		rush_view.enter(int(data.boss_rush_best if bosses else data.rush_best),int(data.boss_rush_wins if bosses else data.rush_wins),not data.effects,bosses)

func _close_rush() -> void:
	if rush_return_playing:
		root_column.show()
		playing = true
		_refresh()
	else:
		menu_layer.show()
	menu_layer.scroll_vertical = 0

func _settle_rush() -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward: Dictionary = rush_view.run.settle(data,_day())
	if reward.is_empty():
		return
	var bosses: bool = rush_view.run.boss_mode
	var daily_challenge: bool = rush_view.run.daily_day>=0
	var best_key := "daily_rush_best" if daily_challenge else "boss_rush_best" if bosses else "rush_best"
	var wins_key := "daily_rush_wins" if daily_challenge else "boss_rush_wins" if bosses else "rush_wins"
	if rush_view.run.won and not daily_challenge:
		Store.weekly_record(data,5 if bosses else 3,_day())
	if not Store.save_state(data):
		data=previous
		rush_view.report(tr("Save failed. No reward granted."),int(data[best_key]),int(data[wins_key]))
		return
	dirty=false
	var message := tr("New record saved. Try again!")
	if daily_challenge:
		rush_view.challenge_claimed = int(data.daily_rush_day)==rush_view.run.daily_day and data.daily_rush_claimed
		if int(reward.coins)>0:
			message = tr("+%d coins • +250 XP • +2 chests • +3 crystals • +15 scrap • +150 pass XP") % int(reward.coins)
		elif rush_view.run.daily_day!=_day():
			message=tr("Daily challenge expired. Return to the menu for today's run.")
		elif rush_view.challenge_claimed:
			message=tr("Daily reward already earned. Practice or improve your record.")
	elif reward.coins>0:
		message=tr("+%d coins • +200 XP • +2 chests • +2 crystals • +10 scrap • +100 pass XP") % int(reward.coins) if bosses else tr("+%d coins • +100 XP • +1 chest • +50 pass XP") % int(reward.coins)
	rush_view.report(message,int(data[best_key]),int(data[wins_key]))
	_refresh()

func _menu_resource(parent: HBoxContainer,texture: Texture2D,accent: Color) -> Label:
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	panel.add_theme_stylebox_override("panel",Art.panel(Color("#142337"),accent.darkened(0.55),10))
	parent.add_child(panel)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation",4)
	panel.add_child(row)
	row.add_child(_badge_picture(texture,24))
	var value := _label("0",18)
	value.autowrap_mode = TextServer.AUTOWRAP_OFF
	value.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	value.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	value.add_theme_color_override("font_color",accent)
	row.add_child(value)
	return value

func _add_mode_card(title: String,description: String,texture: Texture2D,accent: Color,action: Callable) -> void:
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	panel.add_theme_stylebox_override("panel",Art.panel(Color("#192c43").lerp(accent,0.06),accent.darkened(0.3),16,2))
	menu_modes.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",4)
	panel.add_child(column)
	var picture := TextureRect.new()
	picture.texture = texture
	picture.custom_minimum_size = Vector2(64,92)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(picture)
	menu_art.append(picture)
	var sub := _label(description,14)
	sub.add_theme_color_override("font_color",accent.lightened(0.2))
	column.add_child(sub)
	menu_mode_descriptions.append(sub)
	var stats := _label("",16)
	stats.add_theme_color_override("font_color",Color("#dce8f7"))
	column.add_child(stats)
	menu_mode_stats.append(stats)
	var play := _button(title,action)
	play.custom_minimum_size.y = 64
	accent = Color("#3d9bff")
	play.add_theme_font_size_override("font_size",20)
	play.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Art.action(play,accent)
	column.add_child(play)
	menu_mode_buttons.append(play)

func _refresh_menu_summary() -> void:
	if menu_mode_stats.size()!=4 or menu_resource_labels.size()!=4:
		return
	menu_record.text = tr("Hero Lv %d • Pass %d/30") % [Hero.level(data.hero),Pass.unlocked(data.destroyer_pass)]
	var amounts := [int(data.coins),int(data.hero.crystals),int(data.hero.scrap),int(data.hero.chests)]
	var names := ["COINS","Crystals","Scrap","CHESTS"]
	for i in range(4):
		menu_resource_labels[i].text = _short_number(amounts[i])
		menu_resource_labels[i].tooltip_text = tr(names[i]) + ": " + str(amounts[i])
	menu_mode_stats[0].text = tr("%d wins • Best %s") % [data.eater_wins,_short_number(int(data.eater_best))]
	if int(data.eater_endless_best)>0:
		menu_mode_stats[0].text += "\n" + (tr("Endless: sector %d") % int(data.eater_endless_best))
	menu_mode_stats[1].text = tr("Stage %d • Prestige %d") % [data.stage,data.prestige]
	menu_mode_stats[2].text = tr("%d wins • Best %s") % [data.rush_wins,_short_number(int(data.rush_best))]
	menu_mode_stats[3].text = tr("%d wins • Best %s") % [data.boss_rush_wins,_short_number(int(data.boss_rush_best))]
	var available := 0
	var today := _day()
	daily_rush_button.text = tr("DAILY RUSH") + " • " + tr("Reward available" if today>int(data.daily_rush_day) or (today==int(data.daily_rush_day) and not data.daily_rush_claimed) else "Practice")
	if int(data.daily_day)==today:
		for i in range(Store.DAILY_GOALS.size()):
			available += int(not data.daily_claimed[i] and int(data.daily_counts[i])>=Store.DAILY_GOALS[i])
	if int(data.weekly.week)==Store.week_for_day(today):
		for i in range(Store.WEEKLY_GOALS.size()):
			available += int(not data.weekly.claimed[i] and int(data.weekly.counts[i])>=Store.WEEKLY_GOALS[i])
		available += int(Store.weekly_bonus_ready(data))
	menu_navigation_buttons[3].text = tr("MISSIONS") + (" • %d" % available if available>0 else "")
	var pass_count := Pass.claimable_count(data.destroyer_pass)
	menu_navigation_buttons[4].text = tr("DESTROYER PASS") + (" • %d" % pass_count if pass_count>0 else "")
	var career_count := Store.career_available(data)
	menu_navigation_buttons[5].text = tr("RECORDS") + (" • %d" % career_count if career_count>0 else "")
	var total := 0
	for count in Store.reward_counts(data,today):
		total += count
	reward_button.text = tr("REWARDS")+" • "+str(total)
	Art.action(reward_button,Color("#e6bc69") if total>0 else Color("#7192b5"))

func _resize_menu() -> void:
	if not is_instance_valid(menu_panel):
		return
	var wide := size.x>size.y*1.1 and size.x>=1000
	menu_panel.custom_minimum_size.x = clampf(size.x-24.0,320.0,1120.0 if wide else 760.0)
	menu_body.vertical = not wide
	menu_nav.columns = 2 if size.x>=440 else 1
	var compact := size.y<760
	menu_modes.columns = 2 if size.x>=440 else 1
	for button in menu_mode_buttons:
		button.custom_minimum_size.y = 58 if compact else 64
		button.add_theme_font_size_override("font_size",18 if compact else 20)
	for label in menu_mode_descriptions:
		label.add_theme_font_size_override("font_size",12 if compact else 14)
	for label in menu_mode_stats:
		label.add_theme_font_size_override("font_size",14 if compact else 16)
	menu_title.add_theme_font_size_override("font_size",28 if size.x<540 else 36)
	menu_record.add_theme_font_size_override("font_size",16 if compact else 20)
	for picture in menu_art:
		picture.custom_minimum_size = Vector2(64,56) if compact else Vector2(64,90) if size.y>=880 else Vector2(64,72)
	if is_instance_valid(reward_button):
		reward_button.custom_minimum_size.y=54 if compact else 60
		daily_rush_button.custom_minimum_size.y=54 if compact else 60
	if is_instance_valid(inventory_grid):
		inventory_grid.columns = 3 if size.x>=900 else 2
	if is_instance_valid(collection_grid):
		collection_grid.columns = 4 if size.x>=900 else 3

func _animate_menu() -> void:
	if is_instance_valid(menu_fade):
		menu_fade.kill()
	menu_layer.modulate = Color.WHITE
	if not data.effects:
		return
	menu_layer.modulate.a = 0.65
	menu_fade = create_tween()
	menu_fade.tween_property(menu_layer,"modulate:a",1.0,0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	# Staggered pop-in so the menu feels alive instead of appearing as a static wall.
	var items: Array[Control] = []
	for parent in [menu_modes,menu_nav]:
		for child in parent.get_children():
			if child is Control:
				items.append(child)
	for i in items.size():
		var item: Control = items[i]
		item.pivot_offset = item.size*0.5
		item.scale = Vector2(0.86,0.86)
		item.modulate.a = 0.0
		var tw := item.create_tween().set_parallel(true)
		tw.tween_property(item,"scale",Vector2.ONE,0.28).set_delay(0.03*i).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(item,"modulate:a",1.0,0.18).set_delay(0.03*i)

func _show_menu() -> void:
	if started_once:
		_save()
	playing = false
	root_column.hide()
	_refresh_menu_summary()
	menu_layer.show()
	_animate_menu()

func _start_play() -> void:
	menu_layer.hide()
	root_column.show()
	playing = true
	if not started_once:
		started_once = true
		_apply_offline_reward()
	_refresh()

func _collection_count(id: int) -> int:
	return int(data.collection.get(str(id), 0))

func _open_collection() -> void:
	for child in collection_grid.get_children():
		collection_grid.remove_child(child)
		child.queue_free()
	var unlocked := 0
	for id in range(46):
		var is_boss := (id >= 20 and id < 25) or id == 29
		var world := 0 if id >= 30 else (5 if id >= 25 else (id - 20 if is_boss else int(id / 4)))
		var spec: Array = ITEMS[0][0] if id>=36 else JUNK_FINAL[id - 34] if id >= 34 else (JUNK_EXTRA[id - 30] if id >= 30 else ITEMS[world][(id - 25) % 4 if id >= 25 and not is_boss else id % 4])
		if id>=36:
			world = 6+int((id-36)/5)
			is_boss = (id-36)%5==4
			spec = ITEMS[world][(id-36)%5] if not is_boss else ITEMS[world][0]
		var count := _collection_count(id)
		var card := VBoxContainer.new()
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		collection_grid.add_child(card)
		var picture := TextureRect.new()
		picture.custom_minimum_size = Vector2(100, 92)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.texture = boss_icons[world] if is_boss else icons[int(spec[1])]
		if count == 0:
			picture.modulate = Color(0.18, 0.21, 0.29, 0.85)
		else:
			unlocked += 1
		card.add_child(picture)
		card.add_child(_label((BOSS_NAMES[world] if is_boss else String(spec[0])) if count > 0 else "???", 14))
		card.add_child(_label("x%d" % count if count > 0 else "Locked", 13))
	collection_summary.text = tr("%d / 46 discovered") % unlocked
	_apply_collection_page()
	_popup(collection_dialog, Vector2i(850,850))

func _change_collection_page(delta: int) -> void:
	collection_page = clampi(collection_page+delta,0,3)
	_apply_collection_page()

func _apply_collection_page() -> void:
	for i in range(collection_grid.get_child_count()):
		collection_grid.get_child(i).visible = int(i/COLLECTION_PAGE_SIZE)==collection_page
	collection_page_label.text = "%d / 4" % (collection_page+1)
	collection_previous.disabled = collection_page==0
	collection_next.disabled = collection_page==3
	var scroll := collection_grid.get_parent() as ScrollContainer
	scroll.scroll_vertical = 0

func _weapon_swing(at: Vector2) -> void:
	if not data.effects:
		return
	if weapon_swings.size() >= 8:
		var old: TextureRect = weapon_swings.pop_front()
		if is_instance_valid(old):
			old.queue_free()
	var swing := TextureRect.new()
	swing.texture = weapon_icons[_weapon_tier()]
	swing.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	swing.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	swing.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fx.add_child(swing)
	swing.size = Vector2(90, 90)
	swing.pivot_offset = Vector2(45, 70)
	swing.position = at - Vector2(48, 90)
	swing.rotation = -0.75
	weapon_swings.append(swing)
	var animation := swing.create_tween().set_parallel(true)
	animation.tween_property(swing, "rotation", 0.8, 0.18)
	animation.tween_property(swing, "position", at - Vector2(45, 38), 0.18)
	animation.tween_property(swing, "modulate:a", 0.0, 0.23)
	animation.chain().tween_callback(func():
		weapon_swings.erase(swing)
		swing.queue_free()
	)

func _popup(dialog: AcceptDialog, requested: Vector2i) -> void:
	var viewport_size := Vector2i(get_viewport_rect().size)
	var width := mini(requested.x, maxi(300, viewport_size.x - 24))
	var height := mini(requested.y, maxi(260, viewport_size.y - 64))
	dialog.min_size = Vector2i(0, 0)
	dialog.max_size = Vector2i(maxi(300, viewport_size.x - 24), maxi(260, viewport_size.y - 64))
	var text_label := dialog.get_label()
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text_label.custom_minimum_size.x = maxi(200, width - 46)
	dialog.popup_centered(Vector2i(width, height))

func _style_dialog(dialog: AcceptDialog) -> void:
	var panel := AtlasSkin.frame("popup",Art.panel(Color("#142337"), Color("#7799b5"), 15, 2))
	# The window border must also cover the title bar, otherwise underlying UI shows through.
	var border: StyleBoxFlat = AtlasSkin.card(Color("#121b2e"),Color("#2a3a5c"),26).duplicate()
	border.expand_margin_top = 48
	border.expand_margin_left = 6
	border.expand_margin_right = 6
	border.expand_margin_bottom = 6
	dialog.add_theme_stylebox_override("embedded_border", border)
	dialog.add_theme_stylebox_override("embedded_unfocused_border", border)
	dialog.add_theme_stylebox_override("panel", panel)
	dialog.add_theme_color_override("title_color", Color("#ffe39a"))
	dialog.add_theme_color_override("font_color", Color("#eef4fa"))
	dialog.add_theme_font_size_override("title_font_size", 28)
	dialog.add_theme_constant_override("title_height", 44)
	dialog.get_label().autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Art.action(dialog.get_ok_button(), Color("#2f3f60"))
	dialog.get_ok_button().custom_minimum_size = Vector2(240,64)
	dialog.add_theme_constant_override("buttons_min_width",240)
	dialog.add_theme_constant_override("buttons_min_height",64)
	dialog.get_ok_button().add_theme_font_size_override("font_size",24)
	dialog.get_label().add_theme_font_size_override("font_size",22)
	if dialog is ConfirmationDialog:
		Art.action(dialog.get_cancel_button(), Color("#7192b5"))

func _toggle_fullscreen() -> void:
	var mode := DisplayServer.window_get_mode()
	if mode in [DisplayServer.WINDOW_MODE_FULLSCREEN,DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)

func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_F11:
		_toggle_fullscreen()
		get_viewport().set_input_as_handled()

func _open_settings() -> void:
	_popup(settings_dialog, Vector2i(600, 450))

func _cycle_bulk_mode() -> void:
	bulk_mode = 10 if bulk_mode == 1 else (0 if bulk_mode == 10 else 1)
	_refresh()

func _stat(parent: HBoxContainer, title: String, accent: Color) -> Label:
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	panel.add_theme_stylebox_override("panel", AtlasSkin.frame("stat_capsule",Art.panel(Color("#142337"), accent.darkened(0.22), 13, 2)))
	parent.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 0)
	panel.add_child(column)
	var caption := _label(title, 13)
	caption.add_theme_color_override("font_color", accent)
	column.add_child(caption)
	var value := _label("0", 25)
	value.add_theme_color_override("font_color", Color("#fff6df"))
	column.add_child(value)
	return value

func _apply_offline_reward() -> void:
	var now := int(Time.get_unix_time_from_system())
	var amount: int = Store.offline_reward(data, now)
	var previous_coins := int(data.coins)
	var previous_time := int(data.last_seen)
	data.last_seen = maxi(now, previous_time)
	_credit(amount)
	if Store.save_state(data):
		dirty = false
		if amount > 0:
			fx.celebrate(tr("WELCOME BACK!"), tr("+%d coins from drones") % (int(data.coins) - previous_coins), Color("#8ee7bb"))
	else:
		data.coins = previous_coins
		data.last_seen = previous_time
		dirty = true
		hint.text = tr("Save unavailable; offline reward not claimed.")

func _toggle_sound(on: bool) -> void:
	sound_enabled = on
	data.sound = on
	dirty = true

func _request_prestige() -> void:
	if data.prestige >= 100 or data.stage < Store.prestige_requirement(data):
		return
	prestige_dialog.dialog_text = tr("Reset stage, coins, weapon and drones. Keep lifetime milestones and best combo. Permanently add +1 to the coin multiplier.")
	_popup(prestige_dialog, Vector2i(580, 280))

func _confirm_prestige() -> void:
	var previous: Dictionary = data.duplicate(true)
	if not Store.prestige_reset(data):
		return
	data.last_seen = maxi(int(data.last_seen), int(Time.get_unix_time_from_system()))
	if not Store.save_state(data):
		data = previous
		hint.text = tr("Prestige not saved. Try again.")
		return
	dirty = false
	combo = 0
	combo_timer = 0.0
	charge = 0
	manual_hits = 0
	auto_timer = 0.0
	legacy_world_stage = -1
	_new_board()
	fx.celebrate(tr("PRESTIGE!"), tr("Permanent coin multiplier x%d") % (1 + int(data.prestige)), Color("#e0a6ff"))
	_refresh()

func _resize_board() -> void:
	_resize_menu()
	if is_instance_valid(board) and is_instance_valid(classic_abilities):
		var wide := size.x>=1000 and size.x>size.y*1.1
		var compact := size.y<760
		classic_body.vertical = not wide
		classic_upgrades.vertical = wide
		classic_abilities.vertical = wide
		action_panel.custom_minimum_size.x = 280 if wide else 0
		action_panel.size_flags_horizontal = Control.SIZE_SHRINK_END if wide else Control.SIZE_EXPAND_FILL
		bulk_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL if wide else Control.SIZE_SHRINK_END
		board.columns = 5 if wide else 4
		root_column.add_theme_constant_override("separation",4 if compact else 7)
		for tile in blocks:
			tile.custom_minimum_size.y = 44 if compact else 58 if size.y<980 else 72
		for button in [power_button,auto_button,blast_button,focus_button]:
			button.custom_minimum_size.y = 50 if compact else 62
			button.add_theme_font_size_override("font_size",18 if compact else 22)

func _dialog_open() -> bool:
	for child in get_children():
		if child is Window and child.visible:
			return true
	return false

func _build_icons() -> void:
	for source in Art.OBJECTS:
		icons.append(Art.texture(source))
	for i in range(generated_objects.size()):
		icons[i] = generated_objects[i]
	icons[8] = expansion_art[0]
	icons[9] = expansion_art[1]
	for source in Art.BOSSES:
		boss_icons.append(Art.texture(source))
	for source in Art.WINTER_OBJECTS:
		icons.append(Art.texture(source))
	boss_icons.append(Art.texture(Art.WINTER_BOSS))
	icons.append_array(junk_art)
	icons.append(final_art[0])
	icons.append(final_art[1])
	for source in EXTRA_CLASSIC.OBJECTS:
		icons.append(Art.texture(source))
	for source in EXTRA_CLASSIC.BOSSES:
		boss_icons.append(Art.texture(source))
	for source in Art.WEAPONS:
		weapon_icons.append(Art.texture(source))

func _weapon_tier() -> int:
	var tier := 0
	for i in range(WEAPON_LEVELS.size()):
		if int(data.power) >= int(WEAPON_LEVELS[i]):
			tier = i
	return tier

func _world() -> int:
	return legacy_world_id if int(data.stage) == legacy_world_stage else Store.world_for_stage(int(data.stage))

func _label(text: String, font_size: int) -> Label:
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size", font_size)
	return label

func _badge_picture(texture: Texture2D, extent: int) -> TextureRect:
	var picture := TextureRect.new()
	picture.texture = texture
	picture.custom_minimum_size = Vector2(extent, extent)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return picture

func _illustrated_label(texture: Texture2D, title: String, font_size: int) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(_badge_picture(texture, 32))
	var label := _label(title, font_size)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(label)
	return row

func _rarity_aura(tier: int) -> Texture2D:
	if tier >= 1 and tier <= 3:
		return aura_art[tier - 1]
	return extra_fx_art[3]

func _decorate_button(button: Button, texture: Texture2D, width: int = 36) -> void:
	button.icon = texture
	button.expand_icon = true
	button.add_theme_constant_override("icon_max_width", width)
	button.add_theme_constant_override("h_separation", 6)

func _button(text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.custom_minimum_size.y = 58
	button.add_theme_font_size_override("font_size",22)
	button.pressed.connect(action)
	return button

func _new_board() -> void:
	remaining = blocks.size()
	var base := 1 + int((data.stage - 1) / 3)
	var world := _world()
	backdrop.color = WORLD_COLORS[world]
	if not background_cache.has(world):
		background_cache[world] = Art.texture(EXTRA_CLASSIC.BACKGROUNDS[world-6] if world>=6 else Art.WINTER_BACKGROUND if world == 5 else Art.BACKGROUNDS[world])
	world_art.texture = background_cache[world]
	ambient.world = world
	ambient.queue_redraw()
	for i in range(blocks.size()):
		var spec: Array = ITEMS[world][(i + int(data.stage)) % 4]
		if world == 0 and int(data.stage) >= 2 and int(i / 4) % 2 == 1:
			spec = JUNK_EXTRA[(i + int(data.stage)) % 4]
		if world == 0 and int(data.stage) >= 3 and i >= 8 and i < 12:
			spec = JUNK_FINAL[(i + int(data.stage)) % 2]
		item_specs[i] = spec
		var boss := int(data.stage) % 5 == 0 and i == blocks.size() - 1
		hp[i] = base + int(spec[2]) - 1 + (base * 3 + 4 if boss else 0)
		max_hp[i] = hp[i]
		_update_block(i)
	_select_weak_target()
	_snapshot_board()

func _snapshot_board() -> void:
	data.board_state = {"stage":int(data.stage), "hp":hp.duplicate(), "charge":charge, "world":_world()}

func _restore_board(raw: Dictionary) -> bool:
	var saved := Store.clean_board(raw, int(data.stage))
	if saved.is_empty() or int(saved.world) != _world():
		return false
	for i in range(hp.size()):
		if int(saved.hp[i]) > max_hp[i]:
			return false
	remaining = 0
	for i in range(hp.size()):
		hp[i] = int(saved.hp[i])
		if hp[i] > 0:
			remaining += 1
		_update_block(i)
	charge = int(saved.charge)
	_select_weak_target()
	_snapshot_board()
	return true

func _select_weak_target() -> void:
	weak_target = -1
	if int(data.stage) >= 2:
		if int(data.stage) % 5 == 0 and hp[hp.size() - 1] > 0:
			weak_target = hp.size() - 1
		else:
			var start := (int(data.stage) * 7 + int(data.broken)) % hp.size()
			for offset in range(hp.size()):
				var index := (start + offset) % hp.size()
				if hp[index] > 0:
					weak_target = index
					break
	for i in range(blocks.size()):
		blocks[i].set_weak_point(i == weak_target)

func _manual_input(i: int) -> void:
	if playing and not _dialog_open() and not rush_view.visible:
		_hit(i, false)

func _toggle_drone_pause() -> void:
	data.drone_paused = not data.drone_paused
	auto_timer = 0.0
	dirty = true
	_save()
	_refresh()

func _is_explosive(i: int) -> bool:
	if int(data.stage) % 5 == 0 and i == blocks.size() - 1:
		return false
	return String(item_specs[i][0]) in ["Boom barrel", "Blast crystal", "Overload core", "Fuel tank", "Nova core", "Boom ornament", "Magma barrel", "Pressure tank"]

func _update_block(i: int) -> void:
	var spec: Array = item_specs[i]
	var boss := int(data.stage) % 5 == 0 and i == blocks.size() - 1
	var color: Color = COLORS[(i + int(data.stage)) % COLORS.size()]
	var boom := _is_explosive(i) and not boss
	var artwork: Texture2D = boss_icons[_world()] if boss else icons[int(spec[1])]
	blocks[i].set_object(artwork, tr(BOSS_NAMES[_world()] if boss else String(spec[0])), hp[i], max_hp[i], boss, boom, color)

func _hit(i: int, automatic: bool) -> void:
	if i < 0 or i >= hp.size() or hp[i] <= 0:
		return
	var damage := maxi(1, int(data.power / 2)) + Hero.talent_bonus(data.hero, 1) if automatic else int(data.power)
	var critical := false
	var precision := not automatic and i == weak_target
	if not automatic:
		manual_hits += 1
		charge = mini(12, charge + (3 if precision else 1))
		critical = manual_hits % 7 == 0
		if critical:
			damage *= 3
		# Weapons are earned through power upgrades, not purchased separately.
		damage += _weapon_tier() + Hero.bonus(data.hero, 0) + int((Hero.level(data.hero) - 1) / 5) + Hero.talent_bonus(data.hero, 0) + int(Hero.set_bonuses(data.hero).damage)
	if precision:
		damage *= 3
	dirty = true
	var at: Vector2 = blocks[i].get_global_rect().get_center() - fx.global_position
	if not automatic:
		_weapon_swing(at)
		fx.play_sprite(5 if critical else (2 if _weapon_tier() >= 3 else 4), at, 125 if critical else 82, 0.30)
	hp[i] = maxi(0, hp[i] - damage)
	_update_block(i)
	if data.effects:
		blocks[i].impact()
	if precision:
		fx.play_sprite(5, at, 125, 0.30)
	if critical or hp[i] > 0:
		fx.burst(at, (tr("CRITICAL -%d") if critical else "-%d") % damage, Color("#ffcf66") if critical else Color("#dce8f9"), critical)
		_beep(560.0 if critical else 240.0)
	if hp[i] == 0:
		_destroy(i)
		# Explosive objects and combo milestones trigger adjacent damage.
		var explosive := _is_explosive(i)
		if precision:
			var bonus := 100 * int(data.stage) * (1 + int(data.prestige))
			_credit(bonus)
			reward_summary.text = tr("WEAK POINT! +%d coins") % bonus
			Pass.earn(data.destroyer_pass, 3)
		if explosive or combo % 5 == 0 or precision:
			_chain(i, damage + int(data.stage), explosive)
	if weak_target >= 0 and hp[weak_target] <= 0:
		_select_weak_target()
	_finish_board()
	_snapshot_board()
	_refresh()

func _chain(i: int, damage: int, explosive: bool) -> void:
	# Bounded cascade: an exploded object is never awarded twice.
	var pending: Array[int] = [i]
	var visited: Dictionary = {}
	var columns := board.columns
	while not pending.is_empty():
		var origin: int = pending.pop_front()
		if visited.has(origin):
			continue
		visited[origin] = true
		var splash := explosive if origin == i else true
		var candidates := [origin - columns, origin + columns]
		if origin % columns > 0:
			candidates.append(origin - 1)
		if origin % columns < columns - 1:
			candidates.append(origin + 1)
		for value in candidates:
			var j := int(value)
			if j < 0 or j >= hp.size() or hp[j] <= 0:
				continue
			hp[j] = maxi(0, hp[j] - damage)
			_update_block(j)
			if hp[j] == 0:
				_destroy(j)
				if _is_explosive(j):
					pending.append(j)
			if not splash:
				break

func _mega_blast() -> void:
	if charge < 12:
		return
	charge = 0
	Store.daily_record(data, 2, _day())
	dirty = true
	var center: Vector2 = board.get_global_rect().get_center() - fx.global_position
	fx.play_sprite(9, center, 260, 0.55)
	fx.play_sprite(1, center, 220, 0.45)
	fx.celebrate(tr("MEGA BLAST!"), tr("All objects take damage"), Color("#ffb85c"))
	var damage := maxi(2, int(data.power) * 2 + Hero.bonus(data.hero, 1) + 2 * Hero.talent_bonus(data.hero, 0) + int(Hero.set_bonuses(data.hero).special))
	for i in range(hp.size()):
		if hp[i] <= 0:
			continue
		hp[i] = maxi(0, hp[i] - damage)
		_update_block(i)
		if hp[i] == 0:
			_destroy(i)
	_beep(880.0)
	if weak_target >= 0 and hp[weak_target] <= 0:
		_select_weak_target()
	_finish_board()
	_snapshot_board()
	_refresh()

func _boss_buster() -> void:
	if charge < 12:
		return
	var target := -1
	for i in range(hp.size()):
		if hp[i] > 0 and (target == -1 or hp[i] > hp[target]):
			target = i
	if target == -1:
		return
	charge = 0
	Store.daily_record(data, 2, _day())
	dirty = true
	var damage := maxi(6, int(data.power) * 8 + Hero.bonus(data.hero, 1) + 2 * Hero.talent_bonus(data.hero, 0) + int(Hero.set_bonuses(data.hero).special))
	hp[target] = maxi(0, hp[target] - damage)
	_update_block(target)
	fx.play_sprite(3, blocks[target].get_global_rect().get_center() - fx.global_position, 175, 0.50)
	fx.celebrate(tr("BOSS BUSTER!"), tr("-%d damage to strongest object") % damage, Color("#ff9a79"))
	if hp[target] == 0:
		_destroy(target)
	if weak_target >= 0 and hp[weak_target] <= 0:
		_select_weak_target()
	_finish_board()
	_snapshot_board()
	_refresh()

func _finish_board() -> void:
	if remaining != 0:
		return
	Store.daily_record(data, 1, _day())
	var bonus := 50 * int(data.stage) * (1 + int(data.prestige))
	_credit(bonus)
	var old_world := _world()
	var previous_level := Hero.level(data.hero)
	Hero.earn(data.hero, 25, true)
	if Hero.level(data.hero) > previous_level:
		fx.play_sprite(10, board.get_global_rect().get_center() - fx.global_position, 140, 0.65)
	Pass.earn(data.destroyer_pass, 20)
	var circuit := Store.circuit_reward(int(data.stage))
	if not circuit.is_empty():
		_credit(int(circuit.coins))
		Hero.add_crystals(data.hero, int(circuit.crystals))
		Hero.add_scrap(data.hero, int(circuit.scrap))
		Hero.earn(data.hero, 0, true)
	legacy_world_stage = -1
	data.stage = mini(1000, data.stage + 1)
	Hero.record_stage(data.hero, int(data.stage))
	var message := tr("STAGE CLEAR  +%d") % bonus
	if _world() != old_world:
		message = tr("NEW WORLD: ") + tr(WORLDS[_world()]).to_upper()
	if not circuit.is_empty():
		fx.celebrate(tr("CIRCUIT COMPLETE!"), tr("+%d coins • +%d crystals • +%d scrap • +1 chest") % [bonus + int(circuit.coins), circuit.crystals, circuit.scrap], Color("#e0a6ff"))
	else:
		fx.celebrate(message, tr("+%d coins") % bonus, Color("#ffe28a"))
	_beep(780.0)
	_new_board()

func _collection_id(i: int) -> int:
	var boss := int(data.stage) % 5 == 0 and i == blocks.size() - 1
	var world := _world()
	if world == 0 and not boss and int(item_specs[i][1]) >= 18:
		return 30 + int(item_specs[i][1]) - 18
	if world>=6:
		return 36+(world-6)*5+(4 if boss else (i+int(data.stage))%4)
	if world == 5:
		return 29 if boss else 25 + (i + int(data.stage)) % 4
	return 20 + world if boss else world * 4 + (i + int(data.stage)) % 4

func _material(art_id: int) -> String:
	if art_id in [0, 15, 16]:
		return "wood"
	if art_id in [4, 5, 6, 12, 14,24,29]:
		return "crystal"
	if art_id in [3, 13, 17,27,31]:
		return "explosive"
	return "metal"

func _material_color(art_id: int) -> Color:
	if art_id in [0, 15, 16]:
		return Color("#f0ba79")
	if art_id in [4, 5, 6, 12, 14,24,29]:
		return Color("#a6edff")
	if art_id in [3, 13, 17,27,31]:
		return Color("#ff8754")
	return Color("#adbad8")

func _destroy(i: int) -> void:
	combo += 1
	combo_timer = 4.0
	remaining -= 1
	Store.daily_record(data, 0, _day())
	data.broken = mini(Store.MAX_COINS, int(data.broken) + 1)
	data.best_combo = mini(Store.MAX_COINS, maxi(data.best_combo, combo))
	Hero.earn(data.hero, 2, int(data.stage) % 5 == 0 and i == blocks.size() - 1)
	if int(data.stage) % 5 == 0 and i == blocks.size() - 1:
		Hero.add_scrap(data.hero, 5 + int(data.stage / 5))
		Hero.add_crystals(data.hero, 1)
	Pass.earn(data.destroyer_pass, 16 if int(data.stage) % 5 == 0 and i == blocks.size() - 1 else 1)
	var collection_id := _collection_id(i)
	data.collection[str(collection_id)] = mini(Store.MAX_COINS, _collection_count(collection_id) + 1)
	if int(data.broken) in MILESTONES:
		var milestone_reward := int(data.broken) * 5
		_credit(milestone_reward)
		fx.celebrate(tr("SMASH MILESTONE!"), tr("%d objects  •  +%d coins") % [data.broken, milestone_reward], Color("#ffd15f"))
	var multiplier := mini(10, 1 + int(combo / 5))
	var spec: Array = item_specs[i]
	var reward := 5 * int(data.stage) * multiplier * int(spec[3]) * (1 + int(data.prestige))
	if int(data.stage) % 5 == 0 and i == blocks.size() - 1:
		reward *= 5
	reward += int(float(reward) * (Hero.bonus(data.hero, 2) + Hero.talent_bonus(data.hero, 2) + int(Hero.set_bonuses(data.hero).coins)) / 100.0)
	_credit(reward)
	var at: Vector2 = blocks[i].get_global_rect().get_center() - fx.global_position
	var big := combo % 5 == 0 or reward >= 100
	reward_coins += reward
	reward_count += 1
	reward_timer = 0.85
	reward_summary.text = "+%s  •  %d %s" % [_short_number(reward_coins), reward_count, tr("objects")]
	var material := "explosive" if _is_explosive(i) else _material(int(spec[1]))
	if _is_explosive(i):
		fx.play_sprite(8, at, 110, 0.70)
		fx.play_sprite(1, at, 132, 0.42)
	elif combo % 5 == 0:
		fx.play_sprite(2 if material == "crystal" else 0, at, 86, 0.30)
	if combo % 5 == 0 or blocks[i].is_boss:
		fx.play_sprite(11, at, 108, 0.40)
	fx.shatter(blocks[i].artwork, at, clampf(minf(blocks[i].size.x, blocks[i].size.y) * 0.75, 35, 100), material, big)
	_play_impact(material)
	fx.burst(at, "", Color("#ffe28a") if big else _material_color(int(spec[1])), big and combo % 10 == 0)
	if combo % 10 == 0:
		fx.play_sprite(6, at, 94, 0.40)
	if combo % 25 == 0:
		fx.play_sprite(12, at, 112, 0.50)
	if big:
		_beep(640.0)

func _credit(amount: int) -> void:
	data.coins = mini(Store.MAX_COINS, int(data.coins) + amount)
	dirty = true

func _power_cost() -> int:
	return 25 * int(data.power) * int(data.power)

func _auto_cost() -> int:
	return 100 * (int(data.auto) + 1) * (int(data.auto) + 1)

func _upgrade_power() -> void:
	var old_tier := _weapon_tier()
	var quote := Store.buy_upgrades(data, false, bulk_mode)
	if int(quote.count) == 0:
		return
	dirty = true
	if _weapon_tier() != old_tier:
		fx.celebrate(tr("NEW WEAPON!"), tr(WEAPONS[_weapon_tier()]), Color("#8ee7bb"))
	else:
		fx.burst(size / 2, tr("POWER UP!"), Color("#8ee7bb"), true)
	_refresh()

func _upgrade_auto() -> void:
	var quote := Store.buy_upgrades(data, true, bulk_mode)
	if int(quote.count) == 0:
		return
	dirty = true
	fx.burst(size / 2, tr("DRONE UPGRADED!"), Color("#75c7ff"), true)
	_refresh()

func _toggle_effects(on: bool) -> void:
	data.effects = on
	fx.enabled = on
	ambient.enabled = on
	if not on and is_instance_valid(menu_layer):
		if is_instance_valid(menu_fade):
			menu_fade.kill()
		menu_layer.modulate = Color.WHITE
	dirty = true

func _refresh() -> void:
	var world := _world()
	stage_bar.value = blocks.size() - remaining
	drone_toggle.text = tr("DRONE OFF") if data.drone_paused else tr("DRONE ON")
	drone_toggle.disabled = int(data.auto) == 0
	hint.text = tr("TARGET: %s • x3 DMG") % tr(String(item_specs[weak_target][0])) if weak_target >= 0 else tr("SMASH  •  EARN  •  UPGRADE")
	var tier := _weapon_tier()
	weapon_picture.texture = weapon_icons[tier]
	hero_button.text = tr("HERO %d") % Hero.level(data.hero)
	if is_instance_valid(loot_nav_button):
		loot_nav_button.text = tr("LOOT") + " %d" % int(data.hero.chests)
	pass_button.text = "PASS %d" % Pass.unlocked(data.destroyer_pass)
	weapon_label.text = tr("%s  •  %d DMG") % [tr(WEAPONS[tier]), int(data.power) + tier + Hero.bonus(data.hero, 0) + int((Hero.level(data.hero) - 1) / 5) + Hero.talent_bonus(data.hero, 0) + int(Hero.set_bonuses(data.hero).damage)]
	mission_label.text = tr("Total smashed: %d") % data.broken
	for goal in MILESTONES:
		if int(data.broken) < int(goal):
			mission_label.text = tr("Milestone: %d / %d  (+%d coins)") % [data.broken, goal, int(goal) * 5]
			break
	blast_button.text = tr("MEGA BLAST!  READY") if charge == 12 else tr("MEGA BLAST  %d / 12") % charge
	blast_button.disabled = charge < 12
	focus_button.text = tr("BOSS BUSTER  %d/12") % charge
	focus_button.disabled = charge < 12
	prestige_button.text = tr("Prestige %d • Coins x%d • unlock at stage %d") % [data.prestige, 1 + int(data.prestige), Store.prestige_requirement(data)] if data.prestige < 100 else tr("Prestige MAX • Coins x101")
	prestige_button.disabled = data.prestige >= 100 or data.stage < Store.prestige_requirement(data)
	status.text = tr(WORLDS[world]).to_upper() + (" • BOSS" if int(data.stage) % 5 == 0 else "")
	if int(data.stage) > 30:
		var cycle := Store.circuit_number(int(data.stage))
		var step := Store.circuit_step(int(data.stage))
		mission_label.text = tr("Circuit %d • Stage %d/%d • %d bonus coins") % [cycle,step,Store.circuit_length(int(data.stage)),5000*cycle]
	coins_value.text = _short_number(int(data.coins))
	stage_value.text = str(data.stage)
	combo_value.text = "x%d" % combo
	prestige_value.text = "x%d" % (1 + int(data.prestige))
	var power_quote := Store.upgrade_quote(data, false, bulk_mode)
	var auto_quote := Store.upgrade_quote(data, true, bulk_mode)
	var power_count := int(power_quote.count)
	var auto_count := int(auto_quote.count)
	power_button.text = tr("POWER %d  •  +%d DMG\n%d coins") % [data.power, maxi(1, power_count), int(power_quote.cost) if power_count > 0 else _power_cost()] if data.power < 200 else tr("Power MAX")
	auto_button.text = tr("DRONE %d  •  +%d AUTO\n%d coins") % [data.auto, maxi(1, auto_count), int(auto_quote.cost) if auto_count > 0 else _auto_cost()] if data.auto < 100 else tr("Drone MAX")
	power_button.disabled = power_count == 0
	auto_button.disabled = auto_count == 0
	bulk_button.text = "MAX" if bulk_mode == 0 else "x%d" % bulk_mode
	_refresh_menu_summary()


func _short_number(value: int) -> String:
	if value >= 1000000000:
		return "%.1fB" % (float(value) / 1000000000.0)
	if value >= 1000000:
		return "%.1fM" % (float(value) / 1000000.0)
	if value >= 10000:
		return "%.1fK" % (float(value) / 1000.0)
	return str(value)

func _play_impact(kind: String) -> void:
	if not sound_enabled or impact_players.is_empty():
		return
	if not tone_cache.has(kind):
		tone_cache[kind] = ArcadeAudio.make_sound(kind)
	var player := impact_players[impact_cursor]
	impact_cursor = (impact_cursor + 1) % impact_players.size()
	player.stream = tone_cache[kind]
	player.play()

func _beep(freq: float) -> void:
	if not sound_enabled:
		return
	var key := int(freq)
	if not tone_cache.has(key):
		tone_cache[key] = ArcadeAudio.make_sound("reward" if freq >= 640.0 else "hit", freq)
	tone.stream = tone_cache[key]
	tone.play()

func _process(delta: float) -> void:
	if not playing or _dialog_open():
		return
	if reward_timer > 0:
		reward_timer -= delta
		if reward_timer <= 0:
			reward_coins = 0
			reward_count = 0
			reward_summary.text = "—"
	if combo_timer > 0:
		combo_timer -= delta
		if combo_timer <= 0:
			combo = 0
			_refresh()
	if data.auto > 0 and not data.drone_paused:
		auto_timer += delta
		if auto_timer >= maxf(0.15, 2.0 / float(data.auto)):
			auto_timer = 0.0
			var target := -1
			for i in range(hp.size()):
				if hp[i] > 0 and i != weak_target:
					target = i
					break
			if target < 0:
				target = weak_target
			if target >= 0:
				_hit(target, true)
	save_timer += delta
	if save_timer >= 5:
		save_timer = 0.0
		_save()

func _save() -> void:
	if dirty or data.auto > 0:
		if started_once:
			data.last_seen = maxi(int(data.last_seen), int(Time.get_unix_time_from_system()))
		if Store.save_state(data):
			dirty = false
		else:
			hint.text = tr("Save failed. Keep the game open.")

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED:
		if data != null and (started_once or dirty):
			_save()
	# Android Back: World Eater handles itself; other screens return to the menu; menu quits.
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_instance_valid(menu_layer):
		if is_instance_valid(eater_view) and eater_view.visible:
			return
		if is_instance_valid(online_view) and online_view.visible:
			online_view.hide()
			_show_menu()
		elif menu_layer.visible:
			if data != null:
				_save()
			get_tree().quit()
		else:
			_show_menu()
