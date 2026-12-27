extends Control
# Layer 1/6 of the main scene script: shared state, constants and UI helpers.
# Split from main.gd; layers extend each other so behaviour and node paths are unchanged.

const Store = preload("res://core/progress_store.gd")
# Calm menu: only PLAY is green; claimable things are gold; everything else shares one neutral colour.
const MENU_NEUTRAL := Color("#34506e")
const MENU_CLAIM := Color("#e6bc69")
const MENU_SPEND := Color("#3d9bff")
const Career = preload("res://core/eater_career.gd")
const RewardFX = preload("res://core/reward_fx.gd")
const ArcadeAudio = preload("res://core/arcade_audio.gd")
const Sfx = preload("res://core/sfx_player.gd")
const WebAway = preload("res://core/web_away.gd")
const SafeArea = preload("res://core/safe_area.gd")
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
const TowerDefenseView = preload("res://ui/tower_defense_view.gd")
const EaterView = preload("res://ui/world_eater_view.gd")
const OnlineView = preload("res://ui/online_view.gd")
const ShopPage = preload("res://ui/online_shop.gd")
const OnlineClient = preload("res://core/online_client.gd")
const Billing = preload("res://core/billing.gd")
const BuildInfo = preload("res://core/build_info.gd")
var online_view: Control
var online_client: Node
var billing: Node
var online_button: Button
var offer_button: Button
var offer_shown := ""
var online_shown := BuildInfo.online_available()   # shop hints and premium track (tools/online_demo.gd switches them on)
var eater_view: Control
var rush_view: Control
var td_view: Control
var td_return_playing := false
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
# Fixed area between the shop tabs and the list; only the wardrobe page uses it.
var shop_head: VBoxContainer
var shop_forge_slot := 0
var shop_wallet: VBoxContainer
var language_picker: OptionButton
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
const SKIN_NAMES = ["Original", "Frost", "Nova", "Gold"]
var pass_dialog: AcceptDialog
var pass_rows: VBoxContainer
var pass_summary: Label
var pass_progress: ProgressBar
var pass_claim_all: Button
var pass_premium_box: VBoxContainer
var pass_shop_button: Button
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
var stat_values: Array[Label] = []
var version_label: Label
var records_tabs: OptionButton
var records_text: Label
var records_cards: VBoxContainer
var career_dialog: AcceptDialog
var career_rows: VBoxContainer
var career_summary: Label
var career_page_label: Label
var career_previous: Button
var career_next: Button
var career_page := 0
var career_open_button: Button
const CAREER_LABELS = ["Smash 1,000 Classic objects","Smash 10,000 Classic objects","Reach Classic stage 100","Prestige 5 times","Win 10 Destroyer Rush runs","Win 10 Boss Rush runs","Defeat 10 World Eater bosses","Capture 25 stations","Win 3 expeditions","Earn 10 arena medals","Earn 20 arena medals","Forge all 3 mythic items","Discover 20 objects","Discover 36 objects","Discover all 46 objects","Win Daily Rush on 5 days","Win Daily Rush on 15 days","Win Daily Rush on 30 days","Complete a run with every kit","Win with 3 different kits","Win with all 7 kits","Defeat 3 bosses in Survival","Win 5 Survival runs","Win 20 Survival runs","Chain reaction ×4","Chain reaction ×6","Chain reaction ×8","Complete 5 Blitz challenges","Complete 25 Blitz challenges","Complete 100 Blitz challenges","Win a Boss Hunt","Win 5 Boss Hunts","Win 20 Boss Hunts","Win on Hardcore","Win on Nightmare","Win 5 times on Nightmare","Reach character level 10","Reach character level 20","Earn 10 character stars","Max out a character (5 stars)","Max out 3 characters","Max out all 7 characters","Earn 25 boss cores","Earn 100 boss cores","Earn 500 boss cores","Reinforce sockets 10 times","Reinforce sockets 50 times","Reinforce sockets 150 times","Win your first master stage","Win 15 master stages","Win 60 master stages"]
var hero_button: Button
var hero_art: Texture2D
const Art = preload("res://ui/arcade_art.gd")
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const EaterRules = preload("res://core/world_eater.gd")
const Power = preload("res://core/power.gd")
const Trophies = preload("res://core/trophies.gd")
var workshop_dialog: AcceptDialog
var workshop_rows: VBoxContainer
var workshop_wallet: VBoxContainer
var last_eater_coins := 0
const Tile = preload("res://ui/object_tile.gd")
const Localization = preload("res://ui/localization.gd")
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
var weekly_bonus_box: VBoxContainer
var weekly_cards: Array[PanelContainer] = []
const WEEKLY_LABELS = ["Smash 250 objects", "Clear 15 stages or arenas", "Use 20 specials or Overdrives", "Win 3 Destroyer Rush runs","Win 5 World Eater runs","Win 2 Boss Hunts or Dungeons"]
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
# Menu background layers (colour, picture, ambient lights, shade); hidden behind full-screen modes.
var backdrop_layers: Array[CanvasItem] = []
# Left, top, right, bottom: kept free for the camera cutout and the gesture bar.
var safe_margin := Vector4.ZERO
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
# Classic, Destroyer Rush, Boss Rush and their daily challenges live on one page, so the
# menu itself stays short (feedback: too many buttons).
var minigames_dialog: AcceptDialog
var settings_icon_button: Button
var help_dialog: AcceptDialog
var menu_showcase: Control
var wardrobe_button: Button
var help_list: VBoxContainer
var challenge_dialog: AcceptDialog
var daily_choice_buttons: Array[Button] = []
var daily_choice_note: Label
var reward_button: Button
var reward_dialog: AcceptDialog
var center_summary: Label
var reward_status: Label
var reward_claim_button: Button
var reward_login_button: Button
var reward_category_buttons: Array[Button] = []
var next_goal_button: Button
var event_button: Button
var event_dialog: AcceptDialog
var event_title: Label
var event_goal: Label
var event_bar: ProgressBar
var event_rows: VBoxContainer
var event_play: Button
var event_status: Label
var menu_wallet: HBoxContainer
const Unlocks = preload("res://core/unlocks.gd")
const WeeklyEvent = preload("res://core/weekly_event.gd")
var next_goal_kind := "play"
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
const PASS_PAGE_SIZE = 5
const COLLECTION_PAGE_SIZE = 12
var collection_dialog: AcceptDialog
var login_dialog: AcceptDialog
var login_today: Label
var styled_dialogs: Array[AcceptDialog] = []
var dialog_dim: CanvasLayer
var login_tiles: HFlowContainer
var login_claim: Button
var login_status: Label
var collection_grid: GridContainer
# 0 to 2: trophies of World Eater, 3: objects of the Classic minigame.
var collection_tab := 0
var collection_tabs: Array[Button] = []
var collection_pages: HBoxContainer
var collection_note: Label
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
var sfx: Node
var sound_enabled := true
var music: Node

# Overridden in a later layer; declared here so earlier layers can call them.
func _refresh() -> void:
	pass

func _destroy(i: int) -> void:
	pass

func _refresh_daily() -> void:
	pass

func _refresh_hero() -> void:
	pass

func _open_daily_rush() -> void:
	pass

func _select_hero_section(index: int) -> void:
	pass

func _build_career_dialog() -> void:
	pass

func _open_career() -> void:
	pass

func _build_shop_cards() -> void:
	pass

func _open_pass_from_shop() -> void:
	pass

func _select_shop_page(page: int) -> void:
	pass

func _show_menu() -> void:
	pass

func _refresh_menu_summary() -> void:
	pass

func _apply_offline_reward() -> void:
	pass

func _resize_menu() -> void:
	pass

func _hit(i: int, automatic: bool) -> void:
	pass

func _material_color(art_id: int) -> Color:
	return Color()

func _material(art_id: int) -> String:
	return ""

func _collection_id(i: int) -> int:
	return 0

func _collection_count(id: int) -> int:
	return 0

func _weapon_tier() -> int:
	return 0


func _day() -> int:
	return int(Time.get_unix_time_from_system() / 86400.0)


# How long until the next change of day (or week), in words a player can use without knowing the time zone.
func _new_in(weekly := false, now := Time.get_unix_time_from_system()) -> String:
	var seconds := 86400.0 - fposmod(now,86400.0)
	if weekly:
		seconds += 86400.0 * (WeeklyEvent.days_left(int(now / 86400.0)) - 1)
	if seconds > 172800.0:
		return tr("new in %d days") % ceili(seconds / 86400.0)
	if seconds > 5400.0:
		return tr("new in %d h") % roundi(seconds / 3600.0)
	return tr("new in %d min") % maxi(1,ceili(seconds / 60.0))


func _change_language(index: int) -> void:
	data.language = "de" if index == 1 else "en"
	TranslationServer.set_locale(data.language)
	dirty = true
	for i in range(blocks.size()):
		_update_block(i)
	# Composite titles are not auto-translated; rebuild the one that is open right now.
	if is_instance_valid(settings_dialog):
		settings_dialog.title = tr("Settings") + " • V" + preload("res://core/build_info.gd").VERSION
	_refresh()
	_save()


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
	for i in range(4):
		var tab := _button(["PROFILE","CHESTS","INVENTORY","SKILLS"][i],_select_hero_section.bind(i),"tab")
		tab.custom_minimum_size.y = 62
		tab.add_theme_font_size_override("font_size",18)
		Art.action(tab,Color("#65bdf4"))
		tabs.add_child(tab)
		hero_tabs.append(tab)
	# Skills come right after the profile; the page numbers of the others stay as they were.
	tabs.move_child(hero_tabs[3],1)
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
	talent_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var talent_scroll := ScrollContainer.new()
	talent_scroll.custom_minimum_size = Vector2(0,220)
	talent_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	talent_dialog.add_child(talent_scroll)
	talent_scroll.add_child(talent_rows)
	shop_dialog = AcceptDialog.new()
	shop_dialog.title = "Shop"
	shop_dialog.ok_button_text = "Close"
	add_child(shop_dialog)
	_style_dialog(shop_dialog)
	var shop_content := VBoxContainer.new()
	shop_dialog.add_child(shop_content)
	shop_content.add_theme_constant_override("separation",10)
	shop_wallet = VBoxContainer.new()
	shop_content.add_child(shop_wallet)
	var shop_tab_row := HBoxContainer.new()
	shop_content.add_child(shop_tab_row)
	for i in range(3):
		var tab := _button(["MATERIALS","FORGE","SKINS"][i],_select_shop_page.bind(i),"tab")
		tab.custom_minimum_size.y = 56
		tab.add_theme_font_size_override("font_size",18)
		shop_tab_row.add_child(tab)
		shop_tabs.append(tab)
	shop_head = VBoxContainer.new()
	shop_head.add_theme_constant_override("separation",8)
	shop_content.add_child(shop_head)
	var shop_scroll := ScrollContainer.new()
	shop_scroll.custom_minimum_size = Vector2(0,150)
	shop_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	shop_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	shop_content.add_child(shop_scroll)
	shop_rows = VBoxContainer.new()
	shop_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	shop_rows.size_flags_vertical = Control.SIZE_EXPAND_FILL
	shop_rows.add_theme_constant_override("separation", 10)
	# Keeps the cards clear of the scroll bar.
	var shop_frame := MarginContainer.new()
	shop_frame.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	shop_frame.add_theme_constant_override("margin_right",12)
	shop_scroll.add_child(shop_frame)
	shop_frame.add_child(shop_rows)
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
	for name in ["CAREER","SCRAPYARD","REACTOR","HARBOR","FROST","MAGMA","NEON"]:
		records_tabs.add_item(name)
	records_tabs.item_selected.connect(_refresh_records)
	record_content.add_child(records_tabs)
	records_text = _label("",24)
	records_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# Long career lists scroll on short screens instead of pushing the button off the dialog.
	var records_scroll := ScrollContainer.new()
	records_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	records_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var records_body := VBoxContainer.new()
	records_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	records_scroll.add_child(records_body)
	records_cards = VBoxContainer.new()
	records_cards.add_theme_constant_override("separation",10)
	records_body.add_child(records_cards)
	records_body.add_child(records_text)
	record_content.add_child(records_scroll)
	career_open_button = _button("CAREER CHALLENGES",_open_career)
	Art.action(career_open_button,Color("#e6bc69"))
	record_content.add_child(career_open_button)
	_build_career_dialog()


func _open_loot() -> void:
	hero_section = 1
	if not chest_revealing:
		_refresh_hero()
	_popup(hero_dialog, Vector2i(760,850))


func _craft_mythic(slot: int) -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	if not Hero.craft_mythic(data,slot):
		return
	Power.wear_best(data.hero)
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_refresh_hero()
	_refresh()


func _return_records() -> void:
	career_dialog.hide()
	_open_records()


func _open_records() -> void:
	var german: bool = data.language=="de"
	var names := ["KARRIERE","SCHROTTPLATZ","REAKTOR","HAFEN","FROST","MAGMA","NEON"] if german else ["CAREER","SCRAPYARD","REACTOR","HARBOR","FROST","MAGMA","NEON"]
	for i in range(names.size()):
		records_tabs.set_item_text(i,names[i])
	_refresh_records(records_tabs.selected)
	var available := Store.career_available(data)
	career_open_button.text = tr("CAREER CHALLENGES") + (" • %d" % available if available>0 else "")
	Art.action(career_open_button,MENU_CLAIM if available>0 else MENU_NEUTRAL)
	AtlasSkin.icon(career_open_button,"nav_records",40)
	_popup(records_dialog, Vector2i(720,720))


func _refresh_records(index: int) -> void:
	var profile := Career.clean(data.eater_career)
	var german: bool = data.language=="de"
	records_cards.visible = index<=0
	records_text.visible = index>0
	if index<=0:
		_build_record_cards(profile,german)
		return
	var stats: Dictionary = profile.regions[clampi(index-1,0,profile.regions.size()-1)]
	records_text.text = ("MEDAILLEN %d/4\n\nBoss besiegen: %d/1 • 1000 Münzen\nStationen erobern: %d/3 • 750 Münzen\nElite besiegen: %d/2 • 1250 Münzen\nExperten-Sieg: %d/1 • 2500 Münzen\n\nRekord normal: %d\nRekord Experte: %d" if german else "MEDALS %d/4\n\nDefeat boss: %d/1 • 1000 coins\nCapture stations: %d/3 • 750 coins\nDefeat elites: %d/2 • 1250 coins\nExpert victory: %d/1 • 2500 coins\n\nNormal best: %d\nExpert best: %d") % [Career.medal_count(stats),mini(1,int(stats.wins)),mini(3,int(stats.stations)),mini(2,int(stats.elites)),mini(1,int(stats.expert_wins)),stats.best,stats.expert_best]


# Career records as a few labelled cards (label left, value right) instead of one text wall.
func _build_record_cards(profile: Dictionary, german: bool) -> void:
	for child in records_cards.get_children():
		records_cards.remove_child(child)
		child.queue_free()
	var pick := func(en: String, de: String) -> String: return de if german else en
	var this_week := int(data.weekly_boss.week)==Store.week_for_day(_day())
	records_cards.add_child(_record_card("WORLD EATER",Color("#6ed18d"),[
		[pick.call("Runs","Runden"),str(profile.runs)],
		[pick.call("Wins","Siege"),str(data.eater_wins)],
		[pick.call("Best score","Rekord"),_short_number(int(data.eater_best))],
		[pick.call("Bosses defeated","Bosse besiegt"),str(profile.bosses)],
		[pick.call("Elites defeated","Elite besiegt"),str(profile.elites)],
		[pick.call("Best mass","Beste Masse"),str(profile.best_mass)]]))
	records_cards.add_child(_record_card(pick.call("MODES","MODI"),Color("#e6bc69"),[
		[pick.call("Weekly Boss (this week)","Wochenboss (diese Woche)"),_short_number(int(data.weekly_boss.best) if this_week else 0)],
		[pick.call("Dungeon deepest floor","Dungeon tiefste Etage"),"%d/5" % int(data.eater_dungeon_floors)],
		[pick.call("Dungeon clears","Dungeon geschafft"),str(data.eater_dungeon_wins)],
		[pick.call("Endless best sector","Endlos bester Sektor"),str(data.eater_endless_best)],
		[pick.call("Boss Hunt wins","Bossjagd-Siege"),str(data.eater_hunt_wins)],
		[pick.call("Grand Expedition wins","Großexpedition-Siege"),str(data.eater_grand_wins)],
		[pick.call("Survival wins","Überleben-Siege"),str(data.survival_wins)],
		[pick.call("Defense wins","Verteidigung-Siege"),str(data.get("defense_wins",0))],
		[pick.call("Defense best wave","Verteidigung beste Welle"),"%d/5" % int(data.get("defense_wave_best",0))],
		[pick.call("Endless Defense best wave","Endlose Verteidigung beste Welle"),str(data.get("defense_endless_best",0))]]))
	var top_rows: Array = []
	var top_list: Array = data.get("top_runs",[])
	for i in range(top_list.size()):
		var entry: Dictionary = top_list[i]
		var mode_name: String = Unlocks.MODE_NAMES.get(int(entry.mode),"Scrapyard")
		top_rows.append(["%d. %s" % [i+1,tr(mode_name)],_short_number(int(entry.score))])
	if top_rows.is_empty():
		top_rows.append([pick.call("No runs yet","Noch keine Läufe"),"-"])
	records_cards.add_child(_record_card(pick.call("YOUR TOP RUNS","DEINE BESTEN LÄUFE"),Color("#ffb547"),top_rows))
	records_cards.add_child(_record_card(pick.call("STARTING KITS","STARTKITS"),Color("#bd91ed"),[
		[pick.call("Kits played","Kits gespielt"),"%d/7" % Career.kit_count(profile,"kit_runs")],
		[pick.call("Kits with a win","Kits mit Sieg"),"%d/7" % Career.kit_count(profile,"kit_wins")]]))
	records_cards.add_child(_record_card(pick.call("MINIGAMES","MINISPIELE"),Color("#65bdf4"),[
		[pick.call("Classic stage","Classic-Stufe"),str(data.hero.best_stage)],
		[pick.call("Classic best combo","Classic-Rekordcombo"),str(data.best_combo)],
		[pick.call("Destroyer Rush best","Destroyer Rush Rekord"),_short_number(int(data.rush_best))],
		[pick.call("Daily Rush rewarded days","Tages-Rush belohnte Tage"),str(data.daily_rush_wins)]]))


func _record_card(title: String, accent: Color, rows: Array) -> PanelContainer:
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel",Art.panel(Color("#192c43"),accent,14,2))
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",4)
	card.add_child(column)
	var heading := _label(title,20)
	heading.add_theme_color_override("font_color",accent)
	column.add_child(heading)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation",12)
	column.add_child(grid)
	for row in rows:
		var name := _label(String(row[0]),16)
		name.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		name.add_theme_color_override("font_color",Color("#b9c8dc"))
		grid.add_child(name)
		var value := _label(String(row[1]),18)
		value.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		value.autowrap_mode = TextServer.AUTOWRAP_OFF
		grid.add_child(value)
	return card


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


func _start_play() -> void:
	menu_layer.hide()
	root_column.show()
	playing = true
	if has_method("_apply_world_backdrop"):
		call("_apply_world_backdrop")
	# The board fits itself by measuring, which only works while it is visible.
	if has_method("_resize_board"):
		call("_resize_board")
	if not started_once:
		started_once = true
		_apply_offline_reward()
	_refresh()


# The part of the screen that buttons and texts may use.
func _usable_rect() -> Rect2i:
	var all := Vector2i(get_viewport_rect().size)
	return Rect2i(int(safe_margin.x),int(safe_margin.y),all.x-int(safe_margin.x+safe_margin.z),all.y-int(safe_margin.y+safe_margin.w))


# A page: full width below its title bar.
func _page_rect() -> Rect2i:
	var usable := _usable_rect()
	return Rect2i(usable.position+Vector2i(6,48),usable.size-Vector2i(12,54))


# In the middle, but never with the title bar above the edge.
func _centered(window_size: Vector2i) -> Vector2i:
	var usable := _usable_rect()
	var at := usable.position+(usable.size-window_size)/2
	return Vector2i(at.x,maxi(at.y,usable.position.y+48))


func _apply_safe_area() -> void:
	var margin: Vector4 = SafeArea.margin(get_window())
	if margin==safe_margin:
		return
	safe_margin = margin
	SafeArea.stretch(self,-margin)
	for node in get_tree().get_nodes_in_group(SafeArea.BEHIND):
		if node is Control and is_ancestor_of(node):
			SafeArea.stretch(node,margin)
	for dialog in styled_dialogs:
		if is_instance_valid(dialog) and dialog.visible and bool(dialog.get_meta("page",false)):
			_hold_page_rect(dialog)


func _popup(dialog: AcceptDialog, requested: Vector2i) -> void:
	dialog.set_meta("asked",requested)
	_place_dialog(dialog,requested,true)


# A phone turned in the browser gets a screen of a different shape: open windows follow it.
# Otherwise they stay as tall as before and their close button lies outside the screen.
var refit_queued := false
var web_away: Node

func _screen_changed() -> void:
	if not refit_queued:
		refit_queued = true
		_refit_dialogs.call_deferred()

func _refit_dialogs() -> void:
	refit_queued = false
	for dialog in styled_dialogs:
		if is_instance_valid(dialog) and dialog.visible and dialog.has_meta("asked"):
			_place_dialog(dialog,dialog.get_meta("asked"),false)


func _place_dialog(dialog: AcceptDialog, requested: Vector2i, opening: bool) -> void:
	var viewport_size := _usable_rect().size
	# Phones held upright: big screens open as full pages instead of windows over the menu,
	# so the player is always on exactly one screen (feedback: too many layers, hard to follow).
	var page := requested.y>=640 and viewport_size.y>viewport_size.x
	dialog.set_meta("page",page)
	if page:
		var page_size := _page_rect().size
		dialog.min_size = Vector2i(0,0)
		dialog.max_size = viewport_size
		dialog.get_label().autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		dialog.get_label().custom_minimum_size.x = maxi(200,page_size.x-46)
		dialog.size = page_size
		if opening:
			dialog.popup(_page_rect())
		_hold_page_rect(dialog)
		return
	var width := mini(requested.x, maxi(300, viewport_size.x - 24))
	var height := mini(requested.y, maxi(260, viewport_size.y - 64))
	dialog.min_size = Vector2i(0, 0)
	dialog.max_size = Vector2i(maxi(300, viewport_size.x - 24), maxi(260, viewport_size.y - 64))
	var text_label := dialog.get_label()
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text_label.custom_minimum_size.x = maxi(200, width - 46)
	dialog.size = Vector2i(width, height)
	if opening:
		dialog.popup_centered(Vector2i(width, height))
	dialog.position = _centered(dialog.size)
	_fit_dialog_height.call_deferred(dialog, height)
	_fit_dialog_settled(dialog, height)


# The engine clamps popups and content re-layout can grow them again; a page always keeps
# the same rect so every big screen has the same frame and its close button stays on screen.
func _hold_page_rect(dialog: AcceptDialog) -> void:
	for i in range(3):
		if not is_instance_valid(dialog) or not dialog.visible:
			return
		var page := _page_rect()
		dialog.max_size = _usable_rect().size
		dialog.size = page.size
		dialog.position = page.position
		if not is_inside_tree():
			return
		await get_tree().process_frame


# Autowrapped labels report a huge minimum height until they have their final width, which
# held the window at that height (e.g. Settings ran off-screen). Fit again once layout settled.
func _fit_dialog_settled(dialog: AcceptDialog, limit: int) -> void:
	if not is_inside_tree():
		return
	for i in range(2):
		await get_tree().process_frame
	if is_instance_valid(dialog) and dialog.visible:
		dialog.size.y = 0
		_fit_dialog_height(dialog, limit)


# Requested heights are upper bounds: a dialog with little content shrinks to it
# instead of filling the screen. Scroll containers report a small minimum, so
# their own content height is measured to keep long lists at full height.
func _fit_dialog_height(dialog: AcceptDialog, limit: int) -> void:
	if not is_instance_valid(dialog) or not dialog.visible or bool(dialog.get_meta("page",false)):
		return
	var needed := int(dialog.get_contents_minimum_size().y) + _scroll_overflow(dialog)
	var target := clampi(needed + 8, 220, limit)
	if target != dialog.size.y:
		dialog.size.y = target
		dialog.position.y = _centered(dialog.size).y


func _scroll_overflow(node: Node) -> int:
	var extra := 0
	for child in node.get_children():
		if child is ScrollContainer:
			var scroll: ScrollContainer = child
			var inner := 0
			for item in scroll.get_children():
				if item is Control:
					inner = maxi(inner, int(item.get_combined_minimum_size().y))
			extra += maxi(0, inner - int(scroll.get_combined_minimum_size().y))
		else:
			extra += _scroll_overflow(child)
	return extra


# Every window shares one clear look (feedback: windows blend into the menu, close is hard to
# find): gold frame, dark backdrop behind it, a big red close circle and a bright close button.
func _style_dialog(dialog: AcceptDialog) -> void:
	var panel := AtlasSkin.frame("popup",Art.panel(Color("#142337"), Color("#7799b5"), 15, 2))
	# The window border must also cover the title bar, otherwise underlying UI shows through.
	var border := StyleBoxFlat.new()
	border.bg_color = Color("#1c2f4d")
	border.border_color = Color("#e7b969")
	border.set_border_width_all(3)
	border.set_corner_radius_all(20)
	border.shadow_color = Color(0,0,0,0.55)
	border.shadow_size = 14
	border.expand_margin_top = 52
	border.expand_margin_left = 6
	border.expand_margin_right = 6
	border.expand_margin_bottom = 6
	dialog.add_theme_stylebox_override("embedded_border", border)
	dialog.add_theme_stylebox_override("embedded_unfocused_border", border)
	dialog.add_theme_stylebox_override("panel", panel)
	dialog.add_theme_color_override("title_color", Color("#ffe39a"))
	dialog.add_theme_color_override("font_color", Color("#eef4fa"))
	dialog.add_theme_font_size_override("title_font_size", 28)
	dialog.add_theme_constant_override("title_height", 48)
	var close_icon := _close_icon()
	dialog.add_theme_icon_override("close", close_icon)
	dialog.add_theme_icon_override("close_pressed", close_icon)
	dialog.add_theme_constant_override("close_h_offset", 46)
	dialog.add_theme_constant_override("close_v_offset", 46)
	dialog.get_label().autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Art.action(dialog.get_ok_button(), Color("#e3604f"))
	dialog.get_ok_button().custom_minimum_size = Vector2(240,64)
	if not styled_dialogs.has(dialog):
		styled_dialogs.append(dialog)
		dialog.visibility_changed.connect(_sync_dialog_dim)
		dialog.visibility_changed.connect(func() -> void: _play_impact("open" if dialog.visible else "close"))
	dialog.add_theme_constant_override("buttons_min_width",240)
	dialog.add_theme_constant_override("buttons_min_height",64)
	dialog.get_ok_button().add_theme_font_size_override("font_size",24)
	dialog.get_label().add_theme_font_size_override("font_size",22)
	if dialog is ConfirmationDialog:
		Art.action(dialog.get_cancel_button(), Color("#7192b5"))


static func _close_icon() -> ImageTexture:
	return Art.close_icon()


func _sync_dialog_dim() -> void:
	if not is_inside_tree():
		return
	if dialog_dim==null:
		dialog_dim = CanvasLayer.new()
		dialog_dim.layer = 90
		var shade := ColorRect.new()
		shade.color = Color(0.01,0.02,0.05,0.62)
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		shade.set_anchors_preset(Control.PRESET_FULL_RECT)
		dialog_dim.add_child(shade)
		add_child(dialog_dim)
	var open := false
	for dialog in styled_dialogs:
		if is_instance_valid(dialog) and dialog.visible:
			open = true
			break
	dialog_dim.visible = open


func _toggle_fullscreen() -> void:
	var mode := DisplayServer.window_get_mode()
	if mode in [DisplayServer.WINDOW_MODE_FULLSCREEN,DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)


func _open_settings() -> void:
	if is_instance_valid(language_picker):
		language_picker.select(1 if data.language=="de" else 0)
	_popup(settings_dialog, Vector2i(600, 760))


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
	# Single line that may shrink: four tiles share one row even on narrow phones.
	caption.autowrap_mode = TextServer.AUTOWRAP_OFF
	caption.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	column.add_child(caption)
	var value := _label("0", 25)
	value.add_theme_color_override("font_color", Color("#fff6df"))
	value.autowrap_mode = TextServer.AUTOWRAP_OFF
	value.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	column.add_child(value)
	stat_values.append(value)
	return value


func _toggle_sound(on: bool) -> void:
	sound_enabled = on
	_play_impact("reward")
	data.sound = on
	dirty = true


# Interface size: 0 auto (larger on phones), 1 normal, 2 large. The layout is built for a
# 640 px wide canvas; on a 360 dp phone that leaves body text around 8-10 dp, so phones get
# a 1.2x canvas scale. The arena keeps showing the same world width (its zoom follows).
const UI_SCALES := [1.0, 1.0, 1.25]
func _ui_scale(mode: int) -> float:
	if mode==1 or mode==2:
		return UI_SCALES[mode]
	var dpi := DisplayServer.screen_get_dpi()
	var window := get_window()
	if dpi<=0 or window==null or not (OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios")):
		return 1.0
	var short_dp := float(mini(window.size.x,window.size.y))*160.0/float(dpi)
	return 1.2 if short_dp<600.0 else 1.0

func _apply_ui_scale() -> void:
	var window := get_window()
	if window!=null:
		window.content_scale_factor = _ui_scale(int(data.get("ui_size",0)))
		if is_inside_tree():
			_apply_safe_area()

func _change_ui_size(index: int) -> void:
	data.ui_size = clampi(index,0,2)
	dirty = true
	_apply_ui_scale()
	# Refit the open settings dialog to the new canvas size.
	if is_instance_valid(settings_dialog) and settings_dialog.visible:
		call_deferred("_open_settings")

# Separate Music and SFX buses so both can be balanced in the settings.
func _setup_audio_buses() -> void:
	for bus_name in ["Music","SFX"]:
		if AudioServer.get_bus_index(bus_name)==-1:
			AudioServer.add_bus()
			var index := AudioServer.bus_count-1
			AudioServer.set_bus_name(index,bus_name)
			AudioServer.set_bus_send(index,"Master")
			if bus_name=="SFX":
				# Many explosions at once stay clean instead of crackling.
				var limiter := AudioEffectHardLimiter.new()
				limiter.ceiling_db = -1.0
				AudioServer.add_bus_effect(index,limiter)
	_apply_volume("music_volume")
	_apply_volume("sound_volume")

func _apply_volume(key: String) -> void:
	var index := AudioServer.get_bus_index("Music" if key=="music_volume" else "SFX")
	if index==-1:
		return
	var level := clampf(float(data.get(key,100))/100.0,0.0,1.0)
	AudioServer.set_bus_mute(index,level<=0.001)
	AudioServer.set_bus_volume_db(index,linear_to_db(maxf(level,0.001)))

func _change_volume(value: float, key: String) -> void:
	data[key] = clampi(roundi(value),0,100)
	dirty = true
	_apply_volume(key)

func _volume_slider(title: String, key: String) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",10)
	var inset := Control.new()
	inset.custom_minimum_size.x = 4
	row.add_child(inset)
	var caption := _label(title,20)
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	caption.autowrap_mode = TextServer.AUTOWRAP_OFF
	caption.custom_minimum_size.x = 180
	row.add_child(caption)
	var slider := HSlider.new()
	slider.min_value = 0
	slider.max_value = 100
	slider.step = 5
	slider.value = float(data.get(key,100))
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	slider.custom_minimum_size.y = 54
	slider.value_changed.connect(_change_volume.bind(key))
	row.add_child(slider)
	return row

func _toggle_vibration(on: bool) -> void:
	data.vibration = on
	dirty = true
	if is_instance_valid(eater_view):
		eater_view.haptics = on


func _toggle_music(on: bool) -> void:
	data.music = on
	dirty = true
	if music!=null:
		music.set_enabled(on)


func _dialog_open() -> bool:
	for child in get_children():
		if child is Window and child.visible:
			return true
	return false


func _close_top_dialog() -> bool:
	# An open selection list lies on top of its page.
	for list in find_children("*","PopupMenu",true,false):
		if list.visible:
			list.hide()
			return true
	var top: Window
	for child in get_children():
		if child is Window and child.visible and (top==null or not top.has_focus()):
			top = child
	if top==null:
		return false
	top.hide()
	return true


func _world() -> int:
	return legacy_world_id if int(data.stage) == legacy_world_stage else Store.world_for_stage(int(data.stage))


# Smallest body text on menus and pages: 17 canvas px are about 12 dp on a 390 dp wide phone.
const TEXT_MIN := 17

func _label(text: String, font_size: int) -> Label:
	font_size = maxi(font_size,TEXT_MIN)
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


# Amounts as picture + number ("coin 2500") instead of a sentence. Order and pictures are the
# same on every page, so a reward is recognised without reading. Long-press/hover names it.
const CHIPS := [["coins","loot_coins","Coins"],["crystals","loot_crystals","Crystals"],["scrap","loot_scrap","Scrap"],["cores","boss_token","Boss cores"],["chests","chest_common","Chests"],["xp","loot_xp","Hero XP"],["pass_xp","pass_badge","Pass XP"]]

func _chips(amounts: Dictionary, prefix: String = "+", extent: int = 28, font_size: int = 18, ink: Color = Color("#f4f8ff")) -> HFlowContainer:
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation",12)
	flow.add_theme_constant_override("v_separation",4)
	flow.mouse_filter = Control.MOUSE_FILTER_PASS
	for entry in CHIPS:
		var amount := int(amounts.get(entry[0],0))
		if amount<=0 and not amounts.get("show_zero",false):
			continue
		if not amounts.has(entry[0]):
			continue
		var chip := HBoxContainer.new()
		chip.add_theme_constant_override("separation",4)
		chip.tooltip_text = tr(String(entry[2]))
		chip.set_meta("kind",entry[0])
		chip.add_child(_badge_picture(AtlasSkin.art(String(entry[1])),extent))
		var value := _label(prefix+_short_number(amount),font_size)
		value.autowrap_mode = TextServer.AUTOWRAP_OFF
		value.add_theme_color_override("font_color",ink)
		chip.add_child(value)
		flow.add_child(chip)
	return flow


# One card for every kind of goal (daily, weekly, career, mastery, event): picture, title,
# bar with the count inside, reward pictures, and one button. Gold always means "take it".
func _task_card(picture: Texture2D, title: String, value: int, goal: int, reward: Dictionary, claimed: bool, ready: bool, on_claim: Callable) -> PanelContainer:
	var card := PanelContainer.new()
	var edge := MENU_CLAIM if ready and not claimed else Color("#4f9f78") if claimed else Color("#4a5d80")
	card.add_theme_stylebox_override("panel",Art.panel(Color("#3a2c12") if ready and not claimed else Color("#172c2a") if claimed else Color("#192c43"),edge,16,3 if ready and not claimed else 2))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",12)
	card.add_child(row)
	var info := HBoxContainer.new()
	info.add_theme_constant_override("separation",12)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(info)
	var badge := _badge_picture(picture,68)
	badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	info.add_child(badge)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",6)
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	info.add_child(column)
	var heading := _label(title,20)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	column.add_child(heading)
	column.add_child(_count_bar(value,goal,edge))
	column.add_child(_chips(reward))
	var claim := _button("Claimed" if claimed else "Claim",on_claim)
	claim.custom_minimum_size = Vector2(124,64)
	claim.size_flags_horizontal = Control.SIZE_SHRINK_END
	claim.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	claim.add_theme_font_size_override("font_size",20)
	claim.disabled = claimed or not ready
	Art.action(claim,MENU_CLAIM)
	row.add_child(claim)
	return card


func _count_bar(value: int, goal: int, accent: Color) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.max_value = maxi(1,goal)
	bar.value = mini(value,goal)
	bar.show_percentage = false
	bar.custom_minimum_size.y = 26
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_theme_stylebox_override("fill",Art.panel(accent.darkened(0.15),accent,8))
	var count := _label("%s / %s" % [_short_number(mini(value,goal)),_short_number(goal)],17)
	count.autowrap_mode = TextServer.AUTOWRAP_OFF
	count.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	count.add_theme_constant_override("outline_size",5)
	count.add_theme_color_override("font_outline_color",Color("#0b1424"))
	bar.add_child(count)
	count.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return bar


# Picture for the free lower part of a page. It only takes space that is left over, so on short
# screens it shrinks away instead of pushing content.
func _page_art(texture: Texture2D, tint: Color = Color.WHITE) -> TextureRect:
	var art := _badge_picture(texture,0)
	art.size_flags_vertical = Control.SIZE_EXPAND_FILL
	art.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	art.modulate = tint
	return art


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


func _button(text: String, action: Callable, sound: String = "click") -> Button:
	var button := Button.new()
	button.text = text
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.custom_minimum_size.y = 58
	button.add_theme_font_size_override("font_size",22)
	button.pressed.connect(_play_impact.bind(sound))
	button.pressed.connect(action)
	return button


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
	if playing and not _dialog_open() and not rush_view.visible and not (is_instance_valid(td_view) and td_view.visible):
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


func _credit(amount: int) -> void:
	data.coins = mini(Store.MAX_COINS, int(data.coins) + amount)
	dirty = true


# Classic wallet: per-object rewards, stage bonuses, weak points and drones. Spent on Classic upgrades.
func _credit_classic(amount: int) -> void:
	data.classic_coins = mini(Store.MAX_COINS, int(data.classic_coins) + amount)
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
	_play_impact("upgrade")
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
	_play_impact("upgrade")
	fx.burst(size / 2, tr("DRONE UPGRADED!"), Color("#75c7ff"), true)
	_refresh()


# World Eater and Tower Defense in 3D or flat: the switch in the settings and the button above the arena are the same thing.
var view_3d_toggle: CheckButton
var view_chase_toggle: CheckButton

func _toggle_view_chase(on: bool) -> void:
	data.view_chase = on
	view_chase_toggle.set_pressed_no_signal(on)
	eater_view.set_view_chase(on)
	td_view.set_view_chase(on)
	dirty = true

func _toggle_view_3d(on: bool) -> void:
	data.view_3d = on
	view_3d_toggle.set_pressed_no_signal(on)
	view_chase_toggle.visible = on
	eater_view.set_view_3d(on)
	_stages_in_3d(on)
	if td_view.visible: td_view.set_view_3d(on)
	dirty = true

# The mech in the menu and in the wardrobe follows the same switch.
const Showroom = preload("res://ui/showroom_3d.gd")

func _stages_in_3d(on: bool) -> void:
	Showroom.allow(on)
	for node in find_children("*","Control",true,false):
		if "room_delta" in node: node.queue_redraw()

func _toggle_effects(on: bool) -> void:
	data.effects = on
	fx.enabled = on
	ambient.enabled = on
	if not on and is_instance_valid(menu_layer):
		if is_instance_valid(menu_fade):
			menu_fade.kill()
		menu_layer.modulate = Color.WHITE
	dirty = true


func _short_number(value: int) -> String:
	if value >= 1000000000:
		return ("%.1fB" % (float(value) / 1000000000.0)).replace(".0B","B")
	if value >= 1000000:
		return ("%.1fM" % (float(value) / 1000000.0)).replace(".0M","M")
	if value >= 10000:
		return ("%.1fK" % (float(value) / 1000.0)).replace(".0K","K")
	return str(value)


func _play_impact(kind: String) -> void:
	if sfx!=null:
		sfx.enabled = sound_enabled
		sfx.play(kind)


func _save() -> void:
	if dirty or data.auto > 0:
		if started_once:
			data.last_seen = maxi(int(data.last_seen), int(Time.get_unix_time_from_system()))
		if Store.save_state(data):
			dirty = false
		else:
			hint.text = tr("Save failed. Keep the game open.")
