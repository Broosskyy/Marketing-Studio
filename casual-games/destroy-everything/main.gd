extends Control

const Store = preload("res://core/progress_store.gd")
const RewardFX = preload("res://core/reward_fx.gd")
const COLORS = [Color("#8ee7bb"), Color("#75c7ff"), Color("#ffc66b"), Color("#eea6ff"), Color("#ff8b87")]
const WORLDS = ["Junkyard", "Crystal cave", "Robot factory", "Moon base", "Cosmic scrapyard"]
# Each world has its own objects, hit points and value. The final slot of every
# fifth stage is a reinforced boss object.
const ITEMS = [
	[["Crate",0,1,1],["Tire",1,2,2],["Soda can",2,1,1],["Boom barrel",3,2,3]],
	[["Quartz",4,1,2],["Ruby",5,2,3],["Geode",6,3,4],["Blast crystal",4,2,4]],
	[["Robot",7,2,3],["Battery",8,1,2],["Gear",9,2,3],["Overload core",5,3,5]],
	[["Satellite",10,2,4],["Moon rock",6,2,3],["Rocket",11,3,5],["Fuel tank",3,2,5]],
	[["Planet",12,3,6],["Comet",13,2,4],["Alien bot",7,2,5],["Nova core",5,3,7]]
]
const ART = [
	'<rect x="14" y="16" width="72" height="70" rx="8" fill="#c17a3b"/><path d="M22 24h56v54H22zM24 26l52 50m0-50L24 76" fill="none" stroke="#f4b76b" stroke-width="8"/><path d="M15 38h70M15 65h70" stroke="#754627" stroke-width="5"/>',
	'<circle cx="50" cy="50" r="37" fill="#394554"/><circle cx="50" cy="50" r="25" fill="#697887"/><circle cx="50" cy="50" r="15" fill="#182535"/><path d="M50 14v9M50 77v9M14 50h9m54 0h9M25 25l7 7m36 36 7 7m0-50-7 7M32 68l-7 7" stroke="#a1acb8" stroke-width="5"/>',
	'<rect x="28" y="14" width="44" height="72" rx="12" fill="#ec595c"/><ellipse cx="50" cy="17" rx="21" ry="7" fill="#d5e0e8"/><path d="M29 43l42-12v29L29 72z" fill="#ffe4ac"/><path d="M54 15h-9" stroke="#6b7884" stroke-width="4"/>',
	'<rect x="21" y="17" width="58" height="69" rx="12" fill="#ee833c"/><path d="M21 31h58M21 72h58" stroke="#773e29" stroke-width="8"/><path d="M43 40l-10 18h15l-5 16 24-25H51l6-9z" fill="#fff2a1"/>',
	'<path d="M13 68 27 35 40 45 52 10 69 29 73 51 84 41 90 72 57 88z" fill="#63d9f9" stroke="#baf4ff" stroke-width="4"/><path d="M52 10v68L27 35m25 43 17-49" fill="none" stroke="#378fc4" stroke-width="4"/>',
	'<path d="M50 10 85 34 78 71 50 91 22 71 15 34z" fill="#ed5d94" stroke="#ffb5d5" stroke-width="4"/><path d="M15 34h70L50 91z" fill="#bd3669"/><path d="M50 10 37 34l13 57 13-57z" fill="#ff9fc4"/>',
	'<path d="M15 35 42 13 74 20 90 48 76 81 39 88 12 67z" fill="#8073aa"/><path d="M29 36 49 24 72 37 73 63 48 78 27 60z" fill="#3e325c"/><path d="M35 63 42 37 53 51 61 33 67 67 50 74z" fill="#bba4ff"/>',
	'<rect x="20" y="24" width="60" height="55" rx="14" fill="#7cb6d5"/><path d="M50 24V10" stroke="#95c9dc" stroke-width="5"/><circle cx="50" cy="10" r="6" fill="#ffae56"/><rect x="30" y="36" width="40" height="25" rx="7" fill="#17283c"/><circle cx="41" cy="48" r="5" fill="#9effb9"/><circle cx="59" cy="48" r="5" fill="#9effb9"/><path d="M41 70h18" stroke="#24364a" stroke-width="4"/>',
	'<rect x="23" y="21" width="54" height="65" rx="8" fill="#71c7a6"/><rect x="39" y="12" width="22" height="10" rx="3" fill="#d5e4d8"/><path d="M54 32 36 56h15l-6 18 23-26H52z" fill="#fff09e"/>',
	'<path d="M41 9h18l3 13 10 5 12-5 9 16-10 10v10l10 10-9 16-13-5-9 5-3 10H41l-3-10-10-5-12 5-9-16 10-10V48L7 38l9-16 12 5 10-5z" fill="#9fa9ba"/><circle cx="50" cy="51" r="20" fill="#253346"/><circle cx="50" cy="51" r="11" fill="#566477"/>',
	'<path d="M39 23 62 35 57 76 34 64z" fill="#a5b4cf"/><path d="M8 32l23-8 9 25-23 8zM61 49l23-8 9 25-23 8z" fill="#518fe0" stroke="#a5d6ff" stroke-width="3"/><path d="M50 32 74 12m-5 2 17 10" stroke="#e0e6f4" stroke-width="5"/>',
	'<path d="M50 8C70 25 72 48 65 67H35C28 48 30 25 50 8z" fill="#e1e9f4"/><path d="M50 8 37 28h26zM35 55 21 78l18-6m26-17 14 23-18-6" fill="#ee7479"/><circle cx="50" cy="41" r="9" fill="#64c8ed"/><path d="M41 71l9 23 9-23" fill="#ffb64f"/>',
	'<circle cx="50" cy="50" r="34" fill="#9278e5"/><path d="M20 39c19 9 38 12 63 3M22 60c22 9 40 9 59-2" stroke="#e3b2ff" stroke-width="8" fill="none"/><ellipse cx="50" cy="50" rx="47" ry="15" transform="rotate(-26 50 50)" fill="none" stroke="#f4cd82" stroke-width="5"/>',
	'<path d="M13 13 74 34 87 59 65 84 37 78z" fill="#f3ab53"/><circle cx="63" cy="60" r="25" fill="#ec7655"/><circle cx="68" cy="64" r="10" fill="#b34747"/><path d="M19 19l43 28M30 43l25 13" stroke="#ffe59e" stroke-width="6"/>'
]
const WEAPONS = ["Hammer", "Sledgehammer", "Jackhammer", "Plasma cutter", "Laser cannon", "Nova blaster"]
const WEAPON_LEVELS = [1, 3, 6, 12, 24, 48]
const MILESTONES = [25, 100, 250, 500, 1000, 2500, 5000, 10000]
const WORLD_COLORS = [Color("#202d33"), Color("#24213e"), Color("#172e40"), Color("#252b43"), Color("#201b3e")]
var prestige_button: Button
var prestige_dialog: ConfirmationDialog
var focus_button: Button
var weapon_label: Label
var mission_label: Label
var backdrop: ColorRect
var icons: Array[Texture2D] = []
var max_hp: Array[int] = []
var item_specs: Array = []
var charge := 0
var manual_hits := 0
var blast_button: Button
var stage_bar: ProgressBar
var data: Dictionary
var blocks: Array[Button] = []
var hp: Array[int] = []
var board: GridContainer
var fx
var status: Label
var heading: Label
var hint: Label
var power_button: Button
var auto_button: Button
var combo := 0
var remaining := 0
var combo_timer := 0.0
var auto_timer := 0.0
var save_timer := 0.0
var dirty := false
var tone: AudioStreamPlayer
var sound_enabled := true
var tone_cache: Dictionary = {}

func _ready() -> void:
	data = Store.load_state()
	sound_enabled = data.sound
	_build_icons()
	backdrop = ColorRect.new()
	backdrop.color = Color("#142132")
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(backdrop)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	resized.connect(_resize_board)
	var margin := MarginContainer.new()
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 22)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	margin.add_child(column)
	heading = _label("DESTROY EVERYTHING  •  V0.4", 30)
	heading.add_theme_color_override("font_color", Color("#ffdf89"))
	column.add_child(heading)
	status = _label("", 23)
	column.add_child(status)
	weapon_label = _label("", 20)
	weapon_label.add_theme_color_override("font_color", Color("#9ff4ce"))
	column.add_child(weapon_label)
	mission_label = _label("", 16)
	column.add_child(mission_label)
	stage_bar = ProgressBar.new()
	stage_bar.max_value = 20
	stage_bar.show_percentage = false
	stage_bar.custom_minimum_size.y = 12
	column.add_child(stage_bar)
	hint = _label("Tap objects • charge the mega blast • clear the board!", 19)
	column.add_child(hint)
	board = GridContainer.new()
	board.columns = 4
	board.add_theme_constant_override("h_separation", 8)
	board.add_theme_constant_override("v_separation", 8)
	board.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(board)
	for i in range(20):
		var block := Button.new()
		block.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		block.size_flags_vertical = Control.SIZE_EXPAND_FILL
		block.add_theme_font_size_override("font_size", 18)
		block.add_theme_constant_override("icon_max_width", 64)
		block.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		block.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		block.expand_icon = true
		block.custom_minimum_size = Vector2(44, 44)
		block.pressed.connect(_hit.bind(i, false))
		board.add_child(block)
		blocks.append(block)
		hp.append(0)
		max_hp.append(0)
		item_specs.append([])
	var upgrades := HBoxContainer.new()
	column.add_child(upgrades)
	power_button = _button("Power", _upgrade_power)
	auto_button = _button("Auto", _upgrade_auto)
	upgrades.add_child(power_button)
	upgrades.add_child(auto_button)
	var abilities := HBoxContainer.new()
	column.add_child(abilities)
	blast_button = _button("MEGA BLAST", _mega_blast)
	abilities.add_child(blast_button)
	focus_button = _button("BOSS BUSTER", _boss_buster)
	abilities.add_child(focus_button)
	prestige_button = _button("Prestige", _request_prestige)
	prestige_button.custom_minimum_size.y = 48
	column.add_child(prestige_button)
	prestige_dialog = ConfirmationDialog.new()
	prestige_dialog.title = "Start a new run?"
	prestige_dialog.confirmed.connect(_confirm_prestige)
	add_child(prestige_dialog)
	var options := HBoxContainer.new()
	column.add_child(options)
	var effects := CheckButton.new()
	effects.text = "Particles"
	effects.button_pressed = data.effects
	effects.toggled.connect(_toggle_effects)
	options.add_child(effects)
	var sound := CheckButton.new()
	sound.text = "Sound"
	sound.button_pressed = sound_enabled
	sound.toggled.connect(_toggle_sound)
	options.add_child(sound)
	fx = RewardFX.new()
	add_child(fx)
	fx.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fx.enabled = data.effects
	tone = AudioStreamPlayer.new()
	tone.volume_db = -20
	add_child(tone)
	_resize_board()
	_new_board()
	_apply_offline_reward()
	_refresh()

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
			fx.celebrate("WELCOME BACK!", "+%d coins from drones" % (int(data.coins) - previous_coins), Color("#8ee7bb"))
	else:
		data.coins = previous_coins
		data.last_seen = previous_time
		dirty = true
		hint.text = "Save unavailable; offline reward not claimed."

func _toggle_sound(on: bool) -> void:
	sound_enabled = on
	data.sound = on
	dirty = true

func _request_prestige() -> void:
	if data.prestige >= 100 or data.stage < Store.prestige_requirement(data):
		return
	prestige_dialog.dialog_text = "Reset stage, coins, weapon and drones. Keep lifetime milestones and best combo. Permanently add +1 to the coin multiplier."
	prestige_dialog.popup_centered(Vector2i(430, 200))

func _confirm_prestige() -> void:
	var previous: Dictionary = data.duplicate(true)
	if not Store.prestige_reset(data):
		return
	data.last_seen = maxi(int(data.last_seen), int(Time.get_unix_time_from_system()))
	if not Store.save_state(data):
		data = previous
		hint.text = "Prestige not saved. Try again."
		return
	dirty = false
	combo = 0
	combo_timer = 0.0
	charge = 0
	manual_hits = 0
	auto_timer = 0.0
	_new_board()
	fx.celebrate("PRESTIGE!", "Permanent coin multiplier x%d" % (1 + int(data.prestige)), Color("#e0a6ff"))
	_refresh()

func _resize_board() -> void:
	if is_instance_valid(board):
		board.columns = 5 if size.x > size.y * 1.15 else 4

func _build_icons() -> void:
	for body in ART:
		var image := Image.new()
		var svg := '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">' + String(body) + "</svg>"
		if image.load_svg_from_string(svg) == OK:
			icons.append(ImageTexture.create_from_image(image))
		else:
			icons.append(null)

func _weapon_tier() -> int:
	var tier := 0
	for i in range(WEAPON_LEVELS.size()):
		if int(data.power) >= int(WEAPON_LEVELS[i]):
			tier = i
	return tier

func _world() -> int:
	return mini(WORLDS.size() - 1, int((data.stage - 1) / 5))

func _label(text: String, font_size: int) -> Label:
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size", font_size)
	return label

func _button(text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.custom_minimum_size.y = 68
	button.add_theme_font_size_override("font_size", 18)
	button.pressed.connect(action)
	return button

func _new_board() -> void:
	remaining = blocks.size()
	var base := 1 + int((data.stage - 1) / 3)
	var world := _world()
	backdrop.color = WORLD_COLORS[world]
	for i in range(blocks.size()):
		var spec: Array = ITEMS[world][(i + int(data.stage)) % 4]
		item_specs[i] = spec
		var boss := int(data.stage) % 5 == 0 and i == blocks.size() - 1
		hp[i] = base + int(spec[2]) - 1 + (base * 3 + 4 if boss else 0)
		max_hp[i] = hp[i]
		_update_block(i)

func _update_block(i: int) -> void:
	var spec: Array = item_specs[i]
	var boss := int(data.stage) % 5 == 0 and i == blocks.size() - 1
	var color: Color = Color("#ffd15f") if boss else COLORS[(i + int(data.stage)) % COLORS.size()]
	var style := StyleBoxFlat.new()
	style.bg_color = Color("#1b2939") if hp[i] <= 0 else color.darkened(0.76)
	style.border_color = color.darkened(0.55) if hp[i] <= 0 else color
	style.set_border_width_all(3 if boss else 2)
	style.set_corner_radius_all(12)
	blocks[i].add_theme_stylebox_override("normal", style)
	blocks[i].add_theme_stylebox_override("disabled", style)
	var hover := style.duplicate() as StyleBoxFlat
	hover.bg_color = color.darkened(0.60)
	blocks[i].add_theme_stylebox_override("hover", hover)
	var pressed := style.duplicate() as StyleBoxFlat
	pressed.bg_color = color.darkened(0.40)
	blocks[i].add_theme_stylebox_override("pressed", pressed)
	blocks[i].icon = icons[int(spec[1])] if hp[i] > 0 else null
	blocks[i].text = ("%s%s\n%d / %d" % ["BOSS " if boss else "", spec[0], hp[i], max_hp[i]]) if hp[i] > 0 else "SMASHED!"
	blocks[i].disabled = hp[i] <= 0

func _hit(i: int, automatic: bool) -> void:
	if i < 0 or i >= hp.size() or hp[i] <= 0:
		return
	var damage := maxi(1, int(data.power / 2)) if automatic else int(data.power)
	var critical := false
	if not automatic:
		manual_hits += 1
		charge = mini(12, charge + 1)
		critical = manual_hits % 7 == 0
		if critical:
			damage *= 3
		# Weapons are earned through power upgrades, not purchased separately.
		damage += _weapon_tier()
	var at: Vector2 = blocks[i].get_global_rect().get_center() - fx.global_position
	hp[i] = maxi(0, hp[i] - damage)
	_update_block(i)
	if critical or hp[i] > 0:
		fx.burst(at, ("CRITICAL -%d" if critical else "-%d") % damage, Color("#ffcf66") if critical else Color("#dce8f9"), critical)
		_beep(560.0 if critical else 240.0)
	if hp[i] == 0:
		_destroy(i)
		# Explosive objects and combo milestones trigger adjacent damage.
		var spec: Array = item_specs[i]
		var explosive := int(spec[1]) == 3 or (i + int(data.stage)) % 4 == 3
		if explosive or combo % 5 == 0:
			_chain(i, damage + int(data.stage), explosive)
	_finish_board()
	_refresh()

func _chain(i: int, damage: int, explosive: bool) -> void:
	var columns := board.columns
	var candidates := [i - columns, i + columns]
	if i % columns > 0:
		candidates.append(i - 1)
	if i % columns < columns - 1:
		candidates.append(i + 1)
	for value in candidates:
		var j := int(value)
		if j < 0 or j >= hp.size() or hp[j] <= 0:
			continue
		hp[j] = maxi(0, hp[j] - damage)
		_update_block(j)
		if hp[j] == 0:
			_destroy(j)
		if not explosive:
			break

func _mega_blast() -> void:
	if charge < 12:
		return
	charge = 0
	var center: Vector2 = board.get_global_rect().get_center() - fx.global_position
	fx.celebrate("MEGA BLAST!", "All objects take damage", Color("#ffb85c"))
	var damage := maxi(2, int(data.power) * 2)
	for i in range(hp.size()):
		if hp[i] <= 0:
			continue
		hp[i] = maxi(0, hp[i] - damage)
		_update_block(i)
		if hp[i] == 0:
			_destroy(i)
	_beep(880.0)
	_finish_board()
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
	var damage := maxi(6, int(data.power) * 8)
	hp[target] = maxi(0, hp[target] - damage)
	_update_block(target)
	fx.celebrate("BOSS BUSTER!", "-%d damage to strongest object" % damage, Color("#ff9a79"))
	if hp[target] == 0:
		_destroy(target)
	_finish_board()
	_refresh()

func _finish_board() -> void:
	if remaining != 0:
		return
	var bonus := 50 * int(data.stage) * (1 + int(data.prestige))
	_credit(bonus)
	var old_world := _world()
	data.stage = mini(1000, data.stage + 1)
	var message := "STAGE CLEAR  +%d" % bonus
	if _world() != old_world:
		message = "NEW WORLD: " + WORLDS[_world()].to_upper()
	fx.celebrate(message, "+%d coins" % bonus, Color("#ffe28a"))
	_beep(780.0)
	_new_board()

func _destroy(i: int) -> void:
	combo += 1
	combo_timer = 4.0
	remaining -= 1
	data.broken = mini(Store.MAX_COINS, int(data.broken) + 1)
	data.best_combo = mini(Store.MAX_COINS, maxi(data.best_combo, combo))
	if int(data.broken) in MILESTONES:
		var milestone_reward := int(data.broken) * 5
		_credit(milestone_reward)
		fx.celebrate("SMASH MILESTONE!", "%d objects  •  +%d coins" % [data.broken, milestone_reward], Color("#ffd15f"))
	var multiplier := mini(10, 1 + int(combo / 5))
	var spec: Array = item_specs[i]
	var reward := 5 * int(data.stage) * multiplier * int(spec[3]) * (1 + int(data.prestige))
	if int(data.stage) % 5 == 0 and i == blocks.size() - 1:
		reward *= 5
	_credit(reward)
	var at: Vector2 = blocks[i].get_global_rect().get_center() - fx.global_position
	var big := combo % 5 == 0 or reward >= 100
	fx.burst(at, ("COMBO x%d  +%d" % [multiplier, reward]) if big else "+%d" % reward, Color("#ffe28a") if big else COLORS[i % COLORS.size()], big)
	_beep(640.0 if big else 320.0 + multiplier * 30.0)

func _credit(amount: int) -> void:
	data.coins = mini(Store.MAX_COINS, int(data.coins) + amount)
	dirty = true

func _power_cost() -> int:
	return 25 * int(data.power) * int(data.power)

func _auto_cost() -> int:
	return 100 * (int(data.auto) + 1) * (int(data.auto) + 1)

func _upgrade_power() -> void:
	if data.power >= 200 or data.coins < _power_cost():
		return
	var old_tier := _weapon_tier()
	data.coins -= _power_cost()
	data.power += 1
	dirty = true
	if _weapon_tier() != old_tier:
		fx.celebrate("NEW WEAPON!", WEAPONS[_weapon_tier()], Color("#8ee7bb"))
	else:
		fx.burst(size / 2, "POWER UP!", Color("#8ee7bb"), true)
	_refresh()

func _upgrade_auto() -> void:
	if data.auto >= 100 or data.coins < _auto_cost():
		return
	data.coins -= _auto_cost()
	data.auto += 1
	dirty = true
	fx.burst(size / 2, "DRONE UPGRADED!", Color("#75c7ff"), true)
	_refresh()

func _toggle_effects(on: bool) -> void:
	data.effects = on
	fx.enabled = on
	dirty = true

func _refresh() -> void:
	var world := _world()
	stage_bar.value = blocks.size() - remaining
	var tier := _weapon_tier()
	weapon_label.text = "%s  •  %d damage" % [WEAPONS[tier], int(data.power) + tier]
	mission_label.text = "Total smashed: %d" % data.broken
	for goal in MILESTONES:
		if int(data.broken) < int(goal):
			mission_label.text = "Milestone: %d / %d  (+%d coins)" % [data.broken, goal, int(goal) * 5]
			break
	blast_button.text = "MEGA BLAST!  READY" if charge == 12 else "MEGA BLAST  %d / 12" % charge
	blast_button.disabled = charge < 12
	focus_button.text = "BOSS BUSTER  %d/12" % charge
	focus_button.disabled = charge < 12
	prestige_button.text = "Prestige %d • Coins x%d • unlock at stage %d" % [data.prestige, 1 + int(data.prestige), Store.prestige_requirement(data)] if data.prestige < 100 else "Prestige MAX • Coins x101"
	prestige_button.disabled = data.prestige >= 100 or data.stage < Store.prestige_requirement(data)
	status.text = "%s  |  Stage %d\nCoins %d  ·  Combo %d  ·  Best %d" % [WORLDS[world], data.stage, data.coins, combo, data.best_combo]
	power_button.text = "Power %d\n%d coins" % [data.power, _power_cost()] if data.power < 200 else "Power MAX"
	auto_button.text = "Drone %d\n%d coins" % [data.auto, _auto_cost()] if data.auto < 100 else "Drone MAX"
	power_button.disabled = data.power >= 200 or data.coins < _power_cost()
	auto_button.disabled = data.auto >= 100 or data.coins < _auto_cost()

func _beep(freq: float) -> void:
	if not sound_enabled:
		return
	var key := int(freq)
	if tone_cache.has(key):
		tone.stream = tone_cache[key]
		tone.play()
		return
	var samples := PackedByteArray()
	samples.resize(1323)
	for i in range(samples.size()):
		var wave := sin(TAU * freq * i / 22050.0) * (1.0 - float(i) / samples.size())
		samples[i] = int(wave * 52) & 255
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_8_BITS
	stream.mix_rate = 22050
	stream.data = samples
	tone_cache[key] = stream
	tone.stream = stream
	tone.play()

func _process(delta: float) -> void:
	if combo_timer > 0:
		combo_timer -= delta
		if combo_timer <= 0:
			combo = 0
			_refresh()
	if data.auto > 0:
		auto_timer += delta
		if auto_timer >= maxf(0.15, 2.0 / float(data.auto)):
			auto_timer = 0.0
			for i in range(hp.size()):
				if hp[i] > 0:
					_hit(i, true)
					break
	save_timer += delta
	if save_timer >= 5:
		save_timer = 0.0
		_save()

func _save() -> void:
	if dirty or data.auto > 0:
		data.last_seen = maxi(int(data.last_seen), int(Time.get_unix_time_from_system()))
		if Store.save_state(data):
			dirty = false
		else:
			hint.text = "Save failed. Keep the game open."

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED:
		if data != null:
			_save()
