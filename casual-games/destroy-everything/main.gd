extends "res://game/modes.gd"
# Layer 6/6: scene entry, main menu, frame loop.
const UpdateCheck = preload("res://core/update_check.gd")
const Clip = preload("res://core/clipboard.gd")
const SaveTransfer = preload("res://ui/save_transfer.gd")

# Filled by core/update_check.gd (no network use in the offline edition).
var update_info: Dictionary = UpdateCheck.none()
var update_checker: Node

func _ready() -> void:
	get_tree().set_quit_on_go_back(false)
	AtlasSkin.install_font()
	OnlineClient.load_entitled(BuildInfo.online_available())
	data = Store.load_state()
	_apply_ui_scale()
	_setup_audio_buses()
	music = load("res://core/music_player.gd").new()
	add_child(music)
	music.enabled = bool(data.music) and DisplayServer.get_name()!="headless"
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
	backdrop_layers = [backdrop, world_art, ambient, shade]
	for layer in backdrop_layers:
		layer.add_to_group(SafeArea.BEHIND)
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
	settings.add_theme_font_size_override("font_size", 17)
	Art.action(settings, Color("#7192b5"))
	var rush_button := _button("RUSH", _open_rush)
	rush_button.custom_minimum_size = Vector2(82, 42)
	rush_button.size_flags_horizontal = Control.SIZE_SHRINK_END
	rush_button.add_theme_font_size_override("font_size", 17)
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
	# Inside an HBox a wrapping label gets no width and stacks one letter per line.
	(combo_caption as Label).autowrap_mode = TextServer.AUTOWRAP_OFF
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
	hint.add_theme_font_size_override("font_size",15) # one line next to the drone switch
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
	drone_toggle.add_theme_font_size_override("font_size", 14)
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
	settings_dialog.title = tr("Settings") + " • V" + BuildInfo.VERSION
	settings_dialog.ok_button_text = "Done"
	add_child(settings_dialog)
	_style_dialog(settings_dialog)
	var options := VBoxContainer.new()
	options.add_theme_constant_override("separation", 14)
	options.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# Scrolls on short screens (landscape, large interface) instead of running off the dialog.
	var options_scroll := ScrollContainer.new()
	options_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	options_scroll.add_child(options)
	settings_dialog.add_child(options_scroll)
	var effects := CheckButton.new()
	effects.custom_minimum_size.y = 68
	effects.add_theme_font_size_override("font_size",22)
	effects.text = "Particles and impact animations"
	effects.button_pressed = data.effects
	effects.toggled.connect(_toggle_effects)
	options.add_child(effects)
	view_3d_toggle = CheckButton.new()
	view_3d_toggle.custom_minimum_size.y = 68
	view_3d_toggle.add_theme_font_size_override("font_size",22)
	view_3d_toggle.text = "World Eater and Tower Defense in 3D"
	view_3d_toggle.button_pressed = data.view_3d
	view_3d_toggle.toggled.connect(_toggle_view_3d)
	options.add_child(view_3d_toggle)
	view_chase_toggle = CheckButton.new()
	view_chase_toggle.custom_minimum_size.y = 68
	view_chase_toggle.add_theme_font_size_override("font_size",22)
	view_chase_toggle.text = "3D: camera inside the game"
	view_chase_toggle.button_pressed = data.view_chase
	view_chase_toggle.toggled.connect(_toggle_view_chase)
	view_chase_toggle.visible = data.view_3d
	options.add_child(view_chase_toggle)
	var sound := CheckButton.new()
	sound.custom_minimum_size.y = 68
	sound.add_theme_font_size_override("font_size",22)
	sound.text = "Sound effects"
	sound.button_pressed = sound_enabled
	sound.toggled.connect(_toggle_sound)
	options.add_child(sound)
	var music_toggle := CheckButton.new()
	music_toggle.custom_minimum_size.y = 68
	music_toggle.add_theme_font_size_override("font_size",22)
	music_toggle.text = "Music"
	music_toggle.button_pressed = data.music
	music_toggle.toggled.connect(_toggle_music)
	options.add_child(music_toggle)
	options.add_child(_volume_slider("Music volume","music_volume"))
	options.add_child(_volume_slider("Sound volume","sound_volume"))
	var vibration_toggle := CheckButton.new()
	vibration_toggle.custom_minimum_size.y = 68
	vibration_toggle.add_theme_font_size_override("font_size",22)
	vibration_toggle.text = "Vibration"
	vibration_toggle.button_pressed = data.vibration
	vibration_toggle.toggled.connect(_toggle_vibration)
	options.add_child(vibration_toggle)
	options.add_child(_label("Interface size", 20))
	var ui_size := OptionButton.new()
	ui_size.custom_minimum_size.y = 64
	ui_size.add_theme_font_size_override("font_size",22)
	for item in ["Auto","Normal","Large"]:
		ui_size.add_item(item)
	ui_size.select(int(data.get("ui_size",0)))
	ui_size.item_selected.connect(_change_ui_size)
	options.add_child(ui_size)
	options.add_child(_label("Language / Sprache", 20))
	var language := OptionButton.new()
	language_picker = language
	language.custom_minimum_size.y = 64
	language.add_theme_font_size_override("font_size",22)
	language.add_item("English")
	language.add_item("Deutsch")
	language.select(1 if data.language == "de" else 0)
	language.item_selected.connect(_change_language)
	options.add_child(language)
	var full := _button("FULLSCREEN / WINDOW",_toggle_fullscreen)
	full.visible = not OS.has_feature("mobile")
	Art.action(full,Color("#65bdf4"))
	options.add_child(full)
	Art.action(full,MENU_NEUTRAL)
	var transfer := _button("TAKE YOUR SAVE ALONG",_open_transfer)
	Art.action(transfer,MENU_NEUTRAL)
	options.add_child(transfer)
	report_button = _button(REPORT_TEXT,_copy_report)
	Art.action(report_button,MENU_NEUTRAL)
	options.add_child(report_button)
	transfer_dialog = AcceptDialog.new()
	transfer_dialog.title = "Take your save along"
	transfer_dialog.ok_button_text = "Close"
	add_child(transfer_dialog)
	_style_dialog(transfer_dialog)
	transfer_scroll = ScrollContainer.new()
	transfer_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	transfer_dialog.add_child(transfer_scroll)
	var about := _button("PRIVACY & LICENCES",_open_about)
	Art.action(about,MENU_NEUTRAL)
	options.add_child(about)
	about_dialog = AcceptDialog.new()
	about_dialog.title = "Privacy & licences"
	about_dialog.ok_button_text = "Close"
	add_child(about_dialog)
	_style_dialog(about_dialog)
	about_scroll = ScrollContainer.new()
	about_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	about_dialog.add_child(about_scroll)
	# Long text: keeps clear of the scroll bar.
	about_frame = MarginContainer.new()
	about_frame.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	about_frame.add_theme_constant_override("margin_right",16)
	about_frame.add_theme_constant_override("margin_left",6)
	about_scroll.add_child(about_frame)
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
	sfx = Sfx.new()
	add_child(sfx)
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
	_build_tower_defense()
	_build_eater()
	_build_online()
	# These modes paint their own opaque full-screen background. While one is open the menu
	# backdrop behind it is hidden: four full-screen layers less for the phone GPU to fill.
	for view in [td_view, eater_view, online_view]:
		view.visibility_changed.connect(_sync_backdrop)
	_show_menu()
	# Settings and other changes outside a run are saved after a moment: a browser tab can be closed
	# without any warning.
	var saver := Timer.new()
	saver.wait_time = 1.0
	saver.autostart = true
	saver.timeout.connect(_save_quietly)
	saver.timeout.connect(_apply_safe_area)
	add_child(saver)
	get_window().size_changed.connect(_apply_safe_area)
	get_window().size_changed.connect(_screen_changed)
	web_away = WebAway.new()
	add_child(web_away)
	_apply_safe_area()
	update_checker = UpdateCheck.new()
	add_child(update_checker)
	update_checker.checked.connect(_on_update_checked)
	update_checker.start(BuildInfo.CODE,BuildInfo.online_url())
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
	var full := _button("",_toggle_fullscreen)
	full.visible = not OS.has_feature("mobile") # the phone app always fills the screen
	full.icon = Art.fullscreen_icon()
	full.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	full.tooltip_text = tr("FULLSCREEN / WINDOW")
	full.size_flags_horizontal = Control.SIZE_SHRINK_END
	full.custom_minimum_size = Vector2(58,54)
	Art.action(full,Color("#65bdf4"))
	settings_icon_button = _button("",_open_settings)
	settings_icon_button.tooltip_text = tr("SETTINGS")
	settings_icon_button.size_flags_horizontal = Control.SIZE_SHRINK_END
	settings_icon_button.custom_minimum_size = Vector2(58,54)
	Art.action(settings_icon_button,Color("#79acd8"))
	AtlasSkin.icon(settings_icon_button,"nav_settings",34)
	var help_button := _button("?",_open_help)
	help_button.tooltip_text = tr("HELP")
	help_button.size_flags_horizontal = Control.SIZE_SHRINK_END
	help_button.custom_minimum_size = Vector2(54,54)
	help_button.add_theme_font_size_override("font_size",28)
	Art.action(help_button,MENU_NEUTRAL)
	top_actions.add_child(help_button)
	top_actions.add_child(settings_icon_button)
	top_actions.add_child(full)
	menu_showcase = load("res://ui/menu_showcase.gd").new()
	column.add_child(menu_showcase)
	# The mech up there wears your look, so the way to change it sits right on it.
	wardrobe_button = _button("SKINS",_open_wardrobe)
	Art.action(wardrobe_button,MENU_NEUTRAL)
	wardrobe_button.custom_minimum_size = Vector2(128,46)
	wardrobe_button.add_theme_font_size_override("font_size",18)
	menu_showcase.add_child(wardrobe_button)
	wardrobe_button.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT,Control.PRESET_MODE_MINSIZE,10)
	menu_record = _label("",20)
	column.add_child(menu_record)
	var wallet := HBoxContainer.new()
	wallet.add_theme_constant_override("separation",6)
	column.add_child(wallet)
	menu_wallet = wallet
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
	var play_main := _button("PLAY",_play_pressed)
	play_main.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	play_main.size_flags_stretch_ratio = 1.6
	play_main.custom_minimum_size.y = 88
	play_main.add_theme_font_size_override("font_size",32)
	Art.action(play_main,Color("#6ed18d"))
	AtlasSkin.icon(play_main,"player_mk3",64)
	hero_row.add_child(play_main)
	if BuildInfo.online_available():
		var online_main := _button("ONLINE",_open_online)
		online_button = online_main
		online_main.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		online_main.custom_minimum_size.y = 88
		online_main.add_theme_font_size_override("font_size",24)
		Art.action(online_main,Color("#9b6dff"))
		AtlasSkin.icon(online_main,"nav_records",36)
		hero_row.add_child(online_main)
	# One quiet line for a gift, an event, a promotion or a new set. Never a window, gone once seen.
	offer_button = _button("",func() -> void: _open_online_shop(offer_shown))
	offer_button.custom_minimum_size.y = 56
	offer_button.add_theme_font_size_override("font_size",18)
	offer_button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	offer_button.hide()
	menu_feature.add_child(offer_button)
	next_goal_button = _button("",_follow_next_goal)
	next_goal_button.custom_minimum_size.y = 52
	next_goal_button.add_theme_font_size_override("font_size",18)
	next_goal_button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Art.action(next_goal_button,MENU_NEUTRAL)
	menu_feature.add_child(next_goal_button)
	event_button = _button("",_open_event)
	event_button.custom_minimum_size.y = 60
	event_button.add_theme_font_size_override("font_size",18)
	event_button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Art.action(event_button,MENU_NEUTRAL)
	AtlasSkin.icon(event_button,"boss_token",36)
	menu_feature.add_child(event_button)
	minigames_dialog = AcceptDialog.new()
	minigames_dialog.title = "Minigames"
	minigames_dialog.ok_button_text = "Close"
	add_child(minigames_dialog)
	_style_dialog(minigames_dialog)
	var minigames_column := VBoxContainer.new()
	minigames_column.add_theme_constant_override("separation",10)
	minigames_dialog.add_child(minigames_column)
	minigames_column.add_child(menu_modes)
	_add_mode_card("WORLD EATER","DUNGEON • WEEKLY BOSS • ENDLESS",AtlasSkin.art("player_mk3",hero_art),Color("#6ed18d"),_open_eater)
	_add_mode_card("CLASSIC","SMASH • UPGRADE • PRESTIGE",weapon_icons[2],Color("#65bdf4"),_start_play)
	_add_mode_card("DESTROYER RUSH","45 SECONDS • 3 WAVES",generated_objects[3],Color("#f0a755"),_open_rush)
	_add_mode_card("BOSS RUSH","60 SECONDS • 3 BOSSES",AtlasSkin.art("colossus",boss_icons[0]),Color("#de8075"),_open_boss_rush)
	_add_mode_card("TOWER DEFENSE","6 MAPS • 15 WAVES • ENDLESS",TowerDefenseView.tower_icon(0,128),Color("#6fb6ff"),_open_tower_defense)
	daily_rush_button = _button("DAILY CHALLENGES",_open_daily_challenges)
	daily_rush_button.custom_minimum_size.y=60
	Art.action(daily_rush_button,Color("#bd91ed"))
	AtlasSkin.icon(daily_rush_button,"nav_missions",36)
	minigames_column.add_child(daily_rush_button)
	# World Eater is PLAY on the menu; the page only lists the side games.
	menu_modes.get_child(0).hide()
	# Boss Rush felt flat next to World Eater's bosses (player feedback): off the page; its weekly
	# mission now counts Boss Hunt and Dungeon wins instead.
	menu_modes.get_child(3).hide()
	for card_button in menu_mode_buttons:
		card_button.pressed.connect(minigames_dialog.hide)
	daily_rush_button.pressed.connect(minigames_dialog.hide)
	reward_button = _button("REWARDS",_open_reward_center)
	reward_button.custom_minimum_size.y=60
	Art.action(reward_button,MENU_NEUTRAL)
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
		["TROPHIES",_open_collection,"nav_collection",Color("#e58bb8")],
		["DESTROYER PASS",_open_pass,"pass_badge",Color("#dba84a")],
		["RECORDS",_open_records,"nav_records",Color("#4fc3b0")],
		["MINIGAMES",_open_minigames,"nav_missions",Color("#5fc49a")]]:
		var entry := _button(entry_data[0],entry_data[1])
		entry.custom_minimum_size.y = 68
		entry.add_theme_font_size_override("font_size",22)
		entry.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		# Each tile keeps its own colour (darkened) so the six are told apart at a glance.
		Art.action(entry,MENU_NEUTRAL)
		AtlasSkin.icon(entry,entry_data[2],46)
		menu_nav.add_child(entry)
		entry.set_meta("label",entry_data[0])
		entry.pressed.connect(_mark_feature_seen.bind(MENU_FEATURES[menu_navigation_buttons.size()]))
		menu_navigation_buttons.append(entry)
		entry.resized.connect(_fit_nav_button.bind(entry))
	_build_rpg_dialogs()
	_build_pass_dialog()
	_build_reward_center()
	version_label = _label("",13)
	column.add_child(version_label)
	_resize_menu()
	collection_dialog = AcceptDialog.new()
	collection_dialog.title = "Trophies & collection"
	collection_dialog.ok_button_text = "Close"
	add_child(collection_dialog)
	_style_dialog(collection_dialog)
	var content := VBoxContainer.new()
	collection_dialog.add_child(content)
	collection_summary = _label("",24)
	content.add_child(collection_summary)
	collection_note = _label("",17)
	content.add_child(collection_note)
	var kinds := HBoxContainer.new()
	content.add_child(kinds)
	for i in range(4):
		var tab := _button(["ENEMIES","BOSSES","OBJECTS","CLASSIC"][i],_select_collection_tab.bind(i))
		tab.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tab.custom_minimum_size.y = 58
		tab.add_theme_font_size_override("font_size",17)
		kinds.add_child(tab)
		collection_tabs.append(tab)
	var pages := HBoxContainer.new()
	collection_pages = pages
	content.add_child(pages)
	collection_previous = _button("‹",_change_collection_page.bind(-1))
	collection_next = _button("›",_change_collection_page.bind(1))
	collection_page_label = _label("",22)
	collection_page_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for button in [collection_previous,collection_next]:
		button.custom_minimum_size = Vector2(80,54)
		Art.action(button,MENU_NEUTRAL)
	pages.add_child(collection_previous)
	pages.add_child(collection_page_label)
	pages.add_child(collection_next)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0,240)
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	content.add_child(scroll)
	collection_grid = GridContainer.new()
	collection_grid.add_theme_constant_override("h_separation",8)
	collection_grid.add_theme_constant_override("v_separation",8)
	collection_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(collection_grid)
	daily_dialog = AcceptDialog.new()
	daily_dialog.title = "Daily missions"
	daily_dialog.ok_button_text = "Close"
	add_child(daily_dialog)
	_style_dialog(daily_dialog)
	daily_rows = VBoxContainer.new()
	daily_rows.add_theme_constant_override("separation", 14)
	daily_dialog.add_child(daily_rows)
	weekly_dialog = AcceptDialog.new()
	weekly_dialog.title = "Weekly missions"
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
		Art.action(button,MENU_NEUTRAL)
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
	weekly_bonus_label = _label("Bonus for all 6 missions",18)
	weekly_content.add_child(weekly_bonus_label)
	weekly_bonus_box = VBoxContainer.new()
	weekly_content.add_child(weekly_bonus_box)
	weekly_bonus_button = _button("CLAIM ALL-MODE BONUS",_claim_weekly_bonus)
	Art.action(weekly_bonus_button,MENU_CLAIM)
	weekly_content.add_child(weekly_bonus_button)
	var back := _button("DAILY MISSIONS",_return_daily)
	Art.action(back,MENU_NEUTRAL)
	AtlasSkin.icon(back,"nav_missions",40)
	weekly_content.add_child(back)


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


func _refresh_menu_summary() -> void:
	if is_instance_valid(menu_showcase):
		var arenas_open := 0
		for arena in [0,1,2,4,5,16]:
			if Unlocks.mode_unlocked(data,arena):
				arenas_open += 1
		Showroom.allow(bool(data.view_3d))
		menu_showcase.setup(bool(data.effects),arenas_open)
		wardrobe_button.visible = Unlocks.feature_unlocked(data,"shop")
	_apply_looks()
	if is_instance_valid(version_label):
		version_label.text = "V%s  •  %s  •  %s" % [BuildInfo.VERSION,tr(BuildInfo.CHANNEL),tr("Online") if BuildInfo.online_available() else tr("No purchases")]
	if is_instance_valid(online_button) and is_instance_valid(online_client):
		online_button.text = "ONLINE"+(" (%d)" % online_client.unread() if online_client.unread()>0 else "")
	_refresh_offer_line()
	if menu_mode_stats.size()!=5 or menu_resource_labels.size()!=4:
		return
	var tier := Pass.unlocked(data.destroyer_pass)
	menu_record.text = tr("Power %d • Hero Lv %d • Pass %d/30") % [Power.total(data),Hero.level(data.hero),tier] if tier<Pass.TIERS else tr("Power %d • Hero Lv %d • Pass round %d") % [Power.total(data),Hero.level(data.hero),Pass.rounds(data.destroyer_pass)+1]
	menu_record.visible = Unlocks.feature_unlocked(data,"hero")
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
	var td_state: Dictionary = data.get("tower_defense",{})
	menu_mode_stats[4].text = tr("%d/%d stars • %d wins") % [TowerDefenseView.Rules.total_stars(td_state),TowerDefenseView.Rules.MAPS.size()*3,int(td_state.get("wins",0))]
	var available := 0
	var today := _day()
	daily_rush_button.text = tr("DAILY CHALLENGES") + " • " + (tr("%d open") % _daily_challenges_open(today) if _daily_challenges_open(today)>0 else tr("Practice"))
	if int(data.daily_day)==today:
		available += Store.daily_available(data,today)
	if int(data.weekly.week)==Store.week_for_day(today):
		for i in range(Store.WEEKLY_GOALS.size()):
			available += int(not data.weekly.claimed[i] and int(data.weekly.counts[i])>=Store.WEEKLY_GOALS[i])
		available += int(Store.weekly_bonus_ready(data))
	var pass_count := Pass.claimable_count(data.destroyer_pass)
	menu_navigation_buttons[3].text = tr("DESTROYER PASS")
	menu_navigation_buttons[3].set_meta("count",pass_count)
	var career_count := Store.career_available(data)
	menu_navigation_buttons[4].text = tr("RECORDS")
	menu_navigation_buttons[4].set_meta("count",career_count)
	var total := 0
	for count in Store.reward_counts(data,today):
		total += count
	total += int(_login_ready())
	var event_ready := WeeklyEvent.ready_count(data,today)
	total += event_ready
	_refresh_event_button(event_ready)
	reward_button.text = tr("REWARDS")+" • "+str(total)
	_refresh_next_goal(total)
	_apply_menu_unlocks()
	Art.action(reward_button,MENU_CLAIM if total>0 else MENU_NEUTRAL)
	call_deferred("_fit_nav_text")


# Shrink long navigation labels (e.g. "ZERSTÖRER-PASS • 3") instead of cutting them off.
func _fit_nav_text() -> void:
	for button in menu_navigation_buttons:
		_fit_nav_button(button)


func _fit_nav_button(button: Button) -> void:
	if not is_instance_valid(button) or button.size.x<=0:
		return
	var font: Font = button.get_theme_font("font")
	# icon (46) + icon gap + the button's own content margins
	var available := button.size.x-46.0-float(button.get_theme_constant("h_separation"))-button.get_theme_stylebox("normal").get_minimum_size().x-6.0
	# Two-line labels (locked Minigames) are measured by their longest line.
	var lines := button.text.split("\n")
	var font_size := 22 if lines.size()==1 else 18
	while font_size>15 and Array(lines).any(func(line: String) -> bool: return font.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x>available):
		font_size -= 1
	if button.get_theme_font_size("font_size")!=font_size:
		button.add_theme_font_size_override("font_size",font_size)


func _resize_menu() -> void:
	if not is_instance_valid(menu_panel):
		return
	call_deferred("_fit_nav_text")
	var wide := size.x>size.y*1.1 and size.x>=1000
	menu_panel.custom_minimum_size.x = clampf(size.x-24.0,320.0,1120.0 if wide else 760.0)
	menu_body.vertical = not wide
	menu_nav.columns = 2 if size.x>=440 else 1
	var compact := size.y<760
	# Minigames page: one big card per row on phones, all side by side on wide screens.
	var portrait := size.y>size.x
	menu_modes.columns = 1 if portrait or size.x<440 else (3 if size.x>=1000 else 2)
	for button in menu_mode_buttons:
		button.custom_minimum_size.y = 58 if compact else 64
		button.add_theme_font_size_override("font_size",18 if compact else 20)
	for label in menu_mode_descriptions:
		label.add_theme_font_size_override("font_size",15 if compact else TEXT_MIN)
	for label in menu_mode_stats:
		label.add_theme_font_size_override("font_size",15 if compact else TEXT_MIN)
	menu_title.add_theme_font_size_override("font_size",28 if size.x<540 else 36)
	menu_record.add_theme_font_size_override("font_size",16 if compact else 20)
	for picture in menu_art:
		picture.custom_minimum_size = Vector2(64,56) if compact else Vector2(64,150) if portrait and size.y>=880 else Vector2(64,90) if size.y>=880 else Vector2(64,72)
	if is_instance_valid(reward_button):
		reward_button.custom_minimum_size.y=54 if compact else 60
		daily_rush_button.custom_minimum_size.y=54 if compact else 60
	if is_instance_valid(inventory_grid):
		inventory_grid.columns = 3 if size.x>=900 else 2
	if is_instance_valid(collection_grid):
		collection_grid.columns = _collection_columns()
	if is_instance_valid(wardrobe_grid):
		wardrobe_grid.columns = _wardrobe_columns()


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
		if not parent.is_visible_in_tree():
			continue
		for child in parent.get_children():
			if child is Control and child.visible:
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
	if music!=null:
		music.play("menu")
	if started_once:
		_save()
	playing = false
	root_column.hide()
	_apply_menu_backdrop()
	_refresh_menu_summary()
	menu_layer.show()
	_animate_menu()


# The login calendar never pops up by itself (feedback: windows over windows). Once rewards are
# unlocked, an open day shows as the next goal and as a row in the rewards page.
func _login_ready() -> bool:
	return Unlocks.feature_unlocked(data,"rewards") and Login.available(data.get("login",{}),_day())


func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_F11:
		_toggle_fullscreen()
		get_viewport().set_input_as_handled()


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
	coins_value.text = _short_number(int(data.classic_coins))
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


func _sync_backdrop() -> void:
	var covered := false
	for view in [td_view, eater_view, online_view]:
		if is_instance_valid(view) and view.visible:
			covered = true
	for layer in backdrop_layers:
		layer.visible = not covered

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


func _save_quietly() -> void:
	if dirty and not playing:
		_save()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		if data != null and (started_once or dirty):
			_save()
	if OS.is_debug_build() and OS.has_feature("android") and what in [NOTIFICATION_WM_GO_BACK_REQUEST,NOTIFICATION_APPLICATION_PAUSED,NOTIFICATION_APPLICATION_RESUMED,NOTIFICATION_APPLICATION_FOCUS_OUT,NOTIFICATION_APPLICATION_FOCUS_IN]:
		print("Device event %d at %d ms, frame %d" % [what,Time.get_ticks_msec(),Engine.get_process_frames()])
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_instance_valid(menu_layer):
		# Android 16 reports one press twice, about 20 ms apart.
		var now := Time.get_ticks_msec()
		if now-last_back>=BACK_GAP:
			last_back = now
			_back_step()


const BACK_GAP := 250
var last_back := -BACK_GAP

# Back key of the phone, one step at a time: a running round pauses, an open window closes,
# a screen returns to the menu, and only the menu leaves the game.
func _back_step() -> void:
	if _close_top_dialog():
		return
	if is_instance_valid(eater_view) and eater_view.visible:
		eater_view.back_step()
	elif is_instance_valid(rush_view) and rush_view.visible:
		rush_view.back_step()
	elif is_instance_valid(td_view) and td_view.visible:
		td_view.back_step()
	elif is_instance_valid(online_view) and online_view.visible:
		online_view._back()
	elif menu_layer.visible:
		if data != null:
			_save()
		get_tree().quit()
	else:
		_show_menu()


# Daily Rush and Daily Endless share one menu entry ("Daily challenges").
func _daily_rush_open(today: int) -> bool:
	return today>int(data.daily_rush_day) or (today==int(data.daily_rush_day) and not data.daily_rush_claimed)


func _daily_endless_open(today: int) -> bool:
	return int(data.eater_daily_day)!=today


func _daily_challenges_open(today: int) -> int:
	return int(_daily_rush_open(today))+int(_daily_endless_open(today))


func _open_daily_challenges() -> void:
	if challenge_dialog==null:
		challenge_dialog = AcceptDialog.new()
		challenge_dialog.title = tr("Daily challenges")
		challenge_dialog.ok_button_text = "Close"
		add_child(challenge_dialog)
		_style_dialog(challenge_dialog)
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation",14)
		challenge_dialog.add_child(column)
		daily_choice_note = _label("",17)
		column.add_child(daily_choice_note)
		for i in range(2):
			var button := _button("",_start_daily_challenge.bind(i))
			button.custom_minimum_size.y = 96
			button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			Art.action(button,Color("#bd91ed") if i==0 else Color("#3d9bff"))
			column.add_child(button)
			daily_choice_buttons.append(button)
	var today := _day()
	daily_choice_note.text = tr("The same map for everyone today.") + " " + tr("New challenges") + ": " + _new_in()
	daily_choice_buttons[0].text = tr("DAILY RUSH") + "\n" + tr("Reward available" if _daily_rush_open(today) else "Practice")
	daily_choice_buttons[1].text = tr("DAILY ENDLESS") + "\n" + (tr("Not played today") if _daily_endless_open(today) else tr("Today: sector %d") % int(data.eater_daily_best))
	_popup(challenge_dialog,Vector2i(560,420))


func _start_daily_challenge(index: int) -> void:
	challenge_dialog.hide()
	if index==0:
		_open_daily_rush()
		return
	_open_eater()
	eater_view.region_picker.select(9)
	eater_view._preview_region(9)


# One clear next step on the main menu, tapping it goes straight there.
func _next_goal(rewards_ready: int) -> Array:
	if bool(update_info.get("available",false)):
		return ["update",tr("UPDATE: version %s is ready") % String(update_info.version) if String(update_info.version)!="" else tr("UPDATE: a new version is ready")]
	if _login_ready():
		return ["login",tr("NEXT: claim today's login bonus")]
	if WeeklyEvent.ready_count(data,_day())>0:
		return ["event",tr("NEXT: claim your event reward")]
	if rewards_ready>0:
		return ["rewards",tr("NEXT: collect %d rewards") % rewards_ready]
	if int(data.hero.chests)>0:
		return ["hero",tr("NEXT: open %d chests") % int(data.hero.chests)]
	var fresh := _new_feature()
	if fresh!="":
		return ["new:"+fresh,tr("NEW • %s") % tr(Unlocks.FEATURE_HELP[fresh])]
	if Unlocks.wins(data)==0:
		return ["play",tr("NEXT: defeat the Iron Colossus in the Scrapyard")]
	if Power.best_gear(data.hero)!=[int(data.hero.gear[0]),int(data.hero.gear[1]),int(data.hero.gear[2])]:
		return ["hero",tr("NEXT: put on better gear")]
	for slot in range(3):
		var tier := int(data.hero.gear[slot])
		if tier<0:
			continue
		var cost := Hero.upgrade_cost(data.hero,slot,tier)
		if not cost.is_empty() and int(data.hero.scrap)>=int(cost.scrap) and int(data.coins)>=int(cost.coins):
			return ["hero",tr("NEXT: upgrade your %s (enough scrap)") % tr(Hero.SLOTS[slot])]
	for branch in range(Hero.TALENT_NAMES.size()):
		var points := Hero.talent_cost(data.hero,branch)
		if points>0 and Hero.talent_points(data.hero)>=points:
			return ["talents",tr("NEXT: spend your talent points (%d)") % Hero.talent_points(data.hero)]
	var stars := Career.stars_ready(data.eater_career)
	if not stars.is_empty():
		return ["mastery",tr("NEXT: star up %s (shards ready)") % (Career.KIT_NAMES_DE if data.language=="de" else Career.KIT_NAMES)[stars[0]]]
	if Unlocks.feature_unlocked(data,"workshop"):
		for part in data.eater_workshop:
			if int(part)<EaterRules.WORKSHOP_MAX and int(data.coins)>=EaterRules.workshop_cost(int(part)):
				return ["workshop",tr("NEXT: improve your mech in the workshop")]
		if EaterRules.master_ready(data):
			return ["workshop",tr("NEXT: raise your master core")]
	if not Unlocks.mode_unlocked(data,12) or not Unlocks.mode_unlocked(data,11):
		var target := 12 if not Unlocks.mode_unlocked(data,12) else 11
		var missing := Unlocks.mode_requirement(target)-Unlocks.wins(data)
		return ["play",tr("NEXT: %d more wins unlock %s") % [missing,tr(Unlocks.MODE_NAMES[target])] if missing>1 else tr("NEXT: one more win unlocks %s") % tr(Unlocks.MODE_NAMES[target])]
	var weekly: Dictionary = data.get("weekly_boss",{})
	var week := Store.week_for_day(_day())
	var mask := int(weekly.get("tiers",0)) if int(weekly.get("week",-1))==week else 0
	var tiers := int(mask&1!=0)+int(mask&2!=0)+int(mask&4!=0)
	# The last reward takes a strong hero: do not point there all week in vain.
	if int(data.eater_wins)>0 and (tiers==0 or tiers<3 and Power.total(data)>=WEEKLY_KILL_POWER):
		return ["weekly",tr("NEXT: Weekly Boss • rewards %d/3") % tiers]
	if int(data.eater_wins)>0 and int(data.get("eater_dungeon_wins",0))==0:
		return ["dungeon",tr("NEXT: Dungeon • deepest floor %d/5") % int(data.get("eater_dungeon_floors",0))]
	# A new skill within the next two hero levels is worth waiting for.
	var hero_level := Hero.level(data.hero)
	var skill := Skills.upcoming(hero_level)
	if skill[0]>=0 and skill[1]-hero_level<=2:
		return ["skills",tr("NEXT: hero level %d brings %s") % [skill[1],tr(String(Skills.LIST[skill[0]].name))]]
	# One mission of today, the one that is closest to done. Then the stage goal takes over again.
	var mission := _open_mission()
	if mission>=0:
		return ["daily",tr("TODAY: %s") % _daily_label(mission)+" • %d/%d" % [int(data.daily_counts[mission]),Store.Daily.goal(int(data.daily_day),mission)]]
	var stage := _stage_goal()
	if not stage.is_empty():
		var place := tr("Scrapyard") if stage[0]==0 else tr(Unlocks.MODE_NAMES[stage[0]])
		var master := ArenaLevels.master(stage[1]) if stage[0] not in eater_view.STAGE_MODES else 0
		return ["stage:%d" % stage[0],tr("NEXT: %s • master stage %d") % [place,master] if master>0 else tr("NEXT: %s • stage %d") % [place,stage[1]]]
	return ["play",tr("NEXT: beat your World Eater best (%s)") % _short_number(int(data.eater_best))]

# The unfinished mission of today with the most progress, -1 when all are done.
func _open_mission() -> int:
	if int(data.daily_day)!=_day() or not Unlocks.feature_unlocked(data,"rewards"):
		return -1
	var best := -1
	var share := -1.0
	for i in range(Store.Daily.COUNT):
		var part := float(data.daily_counts[i])/float(Store.Daily.goal(int(data.daily_day),i))
		if part<1.0 and part>share:
			best = i
			share = part
	return best

# Combat power with which the weekly boss usually falls (tools/career_bot.gd modes).
const WEEKLY_KILL_POWER := 2200

# [mode, stage] that fits the player's power best: the hardest open stage that is still recommended,
# otherwise the easiest one. Empty when every open stage is won.
func _stage_goal() -> Array:
	var own := Power.total(data)
	var best: Array = []
	var best_asked := 0
	for mode in [0,1,2,4,5,16]+eater_view.STAGE_MODES.keys():
		if not Unlocks.mode_unlocked(data,mode):
			continue
		var row: int = eater_view._stage_region(mode)
		var stage := ArenaLevels.open_stage(data.arena_levels,row)
		if ArenaLevels.stars(data.arena_levels,row,stage)>0:
			continue
		var asked := ArenaLevels.recommended(stage,row)
		var fits := asked<=own
		if best.is_empty() or (asked>best_asked if fits and best_asked<=own else asked<best_asked):
			best = [mode,stage]
			best_asked = asked
	return best

const CLOUD_TEMP := "user://progress.cloud.json"
const CLOUD_BACKUP := "user://progress.before-cloud.json"

# Cloud save (only with a local test server, see core/build_info.gd): the online view uploads this.
func _cloud_save_data() -> Dictionary:
	_save()
	return data.duplicate(true)

# A save from elsewhere, cleaned and migrated like a save file on disk. Empty when it is unusable.
func checked_save(raw: Dictionary) -> Dictionary:
	var file := FileAccess.open(CLOUD_TEMP, FileAccess.WRITE)
	if file == null:
		return {}
	file.store_string(JSON.stringify(raw))
	file.close()
	var loaded: Dictionary = Store._read(CLOUD_TEMP)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(CLOUD_TEMP))
	return loaded

# How the game looks and sounds belongs to the device, not to the progress.
const DEVICE_SETTINGS := ["language","ui_size","effects","view_3d","view_chase","sound","music","music_volume","sound_volume","vibration"]
var transfer_dialog: AcceptDialog
var transfer_scroll: ScrollContainer
var transfer_page: SaveTransfer

func _open_transfer() -> void:
	settings_dialog.hide()
	# Built when opened, so it always shows the current language and progress.
	if is_instance_valid(transfer_page):
		transfer_page.free()
	transfer_page = SaveTransfer.new()
	transfer_scroll.add_child(transfer_page)
	transfer_page.setup(self)
	_popup(transfer_dialog,Vector2i(600,760))

const AboutPage = preload("res://ui/about_page.gd")
var about_dialog: AcceptDialog
var about_scroll: ScrollContainer
var about_frame: MarginContainer
var about_page: AboutPage

func _open_about() -> void:
	settings_dialog.hide()
	if is_instance_valid(about_page):
		about_page.free()
	about_page = AboutPage.new()
	about_frame.add_child(about_page)
	about_page.setup(self)
	about_scroll.scroll_vertical = 0
	_popup(about_dialog,Vector2i(600,760))

func replace_save(raw: Dictionary) -> bool:
	var wanted := raw.duplicate(true)
	for key in DEVICE_SETTINGS:
		wanted[key] = data[key]
	return _apply_cloud_save(wanted)

func has_replaced_save() -> bool:
	return FileAccess.file_exists(CLOUD_BACKUP)

# Swaps back: the save that is active now becomes the one kept aside.
func restore_replaced_save() -> bool:
	var before: Dictionary = Store._read(CLOUD_BACKUP)
	return not before.is_empty() and replace_save(before)

const REPORT_TEXT := "COPY INFO FOR A BUG REPORT"
var report_button: Button

# What helps to find a fault, and nothing about the person. It only goes to the clipboard.
func bug_report() -> String:
	var area := DisplayServer.screen_get_size()
	var lines := ["Destroy Everything %s (%d)%s" % [BuildInfo.VERSION,BuildInfo.CODE," online" if BuildInfo.online_available() else ""],
		"%s %s, %s" % [OS.get_distribution_name(),OS.get_version(),OS.get_model_name()],
		"%dx%d, %d dpi, %d Hz, %s" % [area.x,area.y,DisplayServer.screen_get_dpi(),roundi(DisplayServer.screen_get_refresh_rate()),RenderingServer.get_video_adapter_name()],
		"%d fps, %d MB, %d min" % [roundi(Engine.get_frames_per_second()),int(OS.get_static_memory_usage()/1048576.0),Time.get_ticks_msec()/60000],
		"hero %d, wins %d, stage %d, size %d, %s" % [Hero.level(data.hero),int(data.eater_wins),int(data.stage),int(data.ui_size),String(data.language)]]
	return "\n".join(lines)

func _copy_report() -> void:
	Clip.copy(bug_report(),"destroy-everything-info.txt",_report_copied)

func _report_copied(result: int) -> void:
	report_button.text = ["COPYING DID NOT WORK","COPIED: PASTE IT INTO YOUR MESSAGE","SAVED AS A FILE IN YOUR DOWNLOADS"][result]
	if is_inside_tree():
		await get_tree().create_timer(3.0).timeout
	report_button.text = REPORT_TEXT

# A downloaded save goes through the same checks and migration as a save file on disk. This
# device's progress is kept in CLOUD_BACKUP first; nothing changes if any step fails.
func _apply_cloud_save(raw: Dictionary) -> bool:
	var loaded := checked_save(raw)
	if loaded.is_empty():
		return false
	var backup := FileAccess.open(CLOUD_BACKUP, FileAccess.WRITE)
	if backup == null:
		return false
	backup.store_string(JSON.stringify(data))
	backup.close()
	if not Store.save_state(loaded):
		return false
	data = loaded
	dirty = false
	# Rebuild every screen from the new progress.
	if is_inside_tree() and get_tree().current_scene == self and DisplayServer.get_name() != "headless":
		get_tree().reload_current_scene.call_deferred()
	return true

func _on_update_checked(info: Dictionary) -> void:
	update_info = info
	online_client.update = info
	if is_instance_valid(next_goal_button):
		_refresh_menu_summary()

func _refresh_offer_line() -> void:
	# New players first get to know the game.
	if not is_instance_valid(offer_button) or not is_instance_valid(online_client):
		return
	var offer: Dictionary = online_client.spotlight() if online_shown and Unlocks.wins(data)>0 else {}
	offer_button.visible = not offer.is_empty()
	offer_shown = str(offer.get("id",""))
	if offer.is_empty():
		return
	var gift: bool = offer.get("why","")=="gift"
	var front: String = {"gift":tr("GIFT"),"event":tr("EVENT"),"promo":tr("SALE")}.get(str(offer.get("why","")),tr("NEW"))
	var ends := int(offer.get("ends",0))
	offer_button.text = "%s • %s" % [front,str(offer.get("title_de" if data.language=="de" else "title_en",""))]
	if ends>0:
		online_view.german = data.language=="de"
		offer_button.text += " • "+tr("until %s") % online_view.date_text(ends)
	Art.action(offer_button,MENU_CLAIM if gift else MENU_SPEND)
	var shown: Array = offer.items.filter(func(id): return Cosmetics.ITEMS.has(id))
	offer_button.icon = Look.picture(shown[0],"player_mk3") if not shown.is_empty() else AtlasSkin.art("pass_badge")
	offer_button.expand_icon = true
	offer_button.add_theme_constant_override("icon_max_width",44)


func _refresh_next_goal(rewards_ready: int) -> void:
	var goal := _next_goal(rewards_ready)
	next_goal_kind = String(goal[0])
	next_goal_button.text = String(goal[1])

# PLAY shows every World Eater mode as a picture card first (arenas, dungeon, weekly boss,
# endless...), so the content is visible instead of hidden in a dropdown. Brand-new players
# skip the choice and start in the Scrapyard.
func _play_pressed() -> void:
	_open_eater()
	if Unlocks.wins(data)>0:
		eater_view._open_mode_sheet()


func _open_minigames() -> void:
	_refresh_menu_summary()
	_popup(minigames_dialog,Vector2i(760,820))


func _follow_next_goal() -> void:
	if next_goal_kind.begins_with("new:"):
		var feature := next_goal_kind.substr(4)
		var index := MENU_FEATURES.find(feature)
		if index>=0 and index<menu_navigation_buttons.size():
			menu_navigation_buttons[index].pressed.emit()
		return
	if next_goal_kind.begins_with("stage:"):
		_open_eater()
		eater_view._pick_mode(int(next_goal_kind.substr(6)))
		return
	match next_goal_kind:
		"update":
			_save()
			UpdateCheck.follow(update_info)
		"rewards": _open_reward_center()
		"login": _open_login()
		"event": _open_event()
		"daily": _open_daily()
		"hero": _open_hero()
		"talents": _open_talents()
		"mastery": _open_mastery()
		"workshop": _open_workshop()
		"skills":
			_open_hero()
			_select_hero_section(3)
		"weekly":
			_open_eater()
			eater_view._pick_mode(12)
		"dungeon":
			_open_eater()
			eater_view._pick_mode(11)
		_: _open_eater()

# New players see PLAY and the next goal; everything else appears as they progress (core/unlocks.gd).
func _apply_menu_unlocks() -> void:
	menu_wallet.visible = Unlocks.feature_unlocked(data,"hero")
	reward_button.visible = Unlocks.feature_unlocked(data,"rewards")
	event_button.visible = Unlocks.feature_unlocked(data,"rewards")
	var features := MENU_FEATURES
	for i in range(mini(features.size(),menu_navigation_buttons.size())):
		var nav: Button = menu_navigation_buttons[i]
		nav.visible = features[i]=="" or Unlocks.feature_unlocked(data,features[i])
		# Newly opened areas are gold with "NEW" until the player looks inside once.
		var is_new := _feature_is_new(features[i])
		nav.text = tr(String(nav.get_meta("label","")))
		# Pass and Records count what can be claimed there (set by _refresh_menu_summary).
		var count := int(nav.get_meta("count",0))
		_corner_tag(nav,tr("NEW") if is_new else str(count) if count>0 else "")
		# Only the area the next-goal line explains is gold; other new ones just say NEW.
		Art.action(nav,MENU_CLAIM if is_new and features[i]==_new_feature() else MENU_NEUTRAL)
	# Minigames stay visible from the start, locked with the requirement, so players know they exist.
	if menu_navigation_buttons.size()>5:
		var minigames_button: Button = menu_navigation_buttons[5]
		var minigames_open := Unlocks.feature_unlocked(data,"minigames")
		minigames_button.visible = Unlocks.feature_unlocked(data,"hero")
		minigames_button.disabled = not minigames_open
		if not minigames_open:
			minigames_button.text = (tr("MINIGAMES • %d WINS") % int(Unlocks.FEATURES["minigames"][1])).replace(" • ","\n")

# A small gold tag on the corner of the button. Next to the name it cut long names off.
func _corner_tag(nav: Button, text: String) -> void:
	var tag := nav.get_node_or_null("NewTag") as Label
	if tag==null:
		if text=="":
			return
		tag = _label("",17)
		tag.name = "NewTag"
		tag.autowrap_mode = TextServer.AUTOWRAP_OFF
		tag.custom_minimum_size = Vector2.ZERO
		tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tag.add_theme_color_override("font_color",Color("#33210a"))
		var plate := StyleBoxFlat.new()
		plate.bg_color = Color("#ffd15c")
		plate.set_corner_radius_all(8)
		plate.content_margin_left = 8
		plate.content_margin_right = 8
		tag.add_theme_stylebox_override("normal",plate)
		nav.add_child(tag)
		tag.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		tag.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		tag.offset_right = -4
		tag.offset_top = -4
	tag.text = text
	tag.visible = text!=""

func _play_event() -> void:
	var event := WeeklyEvent.current(_day())
	event_dialog.hide()
	_open_eater()
	if Unlocks.mode_unlocked(data,int(event.mode)):
		eater_view._pick_mode(int(event.mode))


const MENU_FEATURES := ["hero","shop","collection","pass","records","minigames"]

func _feature_is_new(feature: String) -> bool:
	return Unlocks.feature_unlocked(data,feature) and not feature in data.get("unlocks_seen",[])

func _new_feature() -> String:
	for feature in MENU_FEATURES:
		if _feature_is_new(feature):
			return feature
	return ""

func _mark_feature_seen(feature: String) -> void:
	if not data.has("unlocks_seen") or not data.unlocks_seen is Array:
		data.unlocks_seen = []
	if feature in data.unlocks_seen or not Unlocks.feature_unlocked(data,feature):
		return
	data.unlocks_seen.append(feature)
	_save()
	_refresh_menu_summary()

# "?" in the menu: one short line per area, only for the areas the player can already see.
func _open_help() -> void:
	if help_dialog==null:
		help_dialog = AcceptDialog.new()
		help_dialog.ok_button_text = tr("Close")
		add_child(help_dialog)
		_style_dialog(help_dialog)
		help_list = VBoxContainer.new()
		help_list.add_theme_constant_override("separation",10)
		help_dialog.add_child(help_list)
	help_dialog.title = tr("HELP")
	for child in help_list.get_children():
		child.queue_free()
	var areas := ["play"]
	if Unlocks.feature_unlocked(data,"rewards"):
		areas += ["event","rewards"]
	for feature in MENU_FEATURES:
		if Unlocks.feature_unlocked(data,feature):
			areas.append(feature)
	for area in areas:
		var line := _label(tr(Unlocks.FEATURE_HELP[area]),17)
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		line.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		line.custom_minimum_size.x = 280
		help_list.add_child(line)
	if areas.size()<9:
		var more := _label(tr("More areas open as you play."),15)
		more.add_theme_color_override("font_color",Color("#9fb4cc"))
		more.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		help_list.add_child(more)
	_popup(help_dialog,Vector2i(560,620))
