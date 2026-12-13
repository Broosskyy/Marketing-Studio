extends Control

const Store = preload("res://core/progress_store.gd")
const RewardFX = preload("res://core/reward_fx.gd")
const COLORS = [Color("#8ee7bb"), Color("#75c7ff"), Color("#ffc66b"), Color("#eea6ff"), Color("#ff8b87")]
const WORLDS = ["Junkyard", "Crystal cave", "Robot factory", "Moon base", "Cosmic scrapyard"]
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

func _ready() -> void:
	data = Store.load_state()
	var margin := MarginContainer.new()
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 22)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	margin.add_child(column)
	heading = _label("DESTROY EVERYTHING", 32)
	column.add_child(heading)
	status = _label("", 23)
	column.add_child(status)
	hint = _label("Tap or click the blocks. Break everything!", 19)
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
		block.add_theme_font_size_override("font_size", 22)
		block.custom_minimum_size = Vector2(44, 44)
		block.pressed.connect(_hit.bind(i, false))
		board.add_child(block)
		blocks.append(block)
		hp.append(0)
	var upgrades := HBoxContainer.new()
	column.add_child(upgrades)
	power_button = _button("Power", _upgrade_power)
	auto_button = _button("Auto", _upgrade_auto)
	upgrades.add_child(power_button)
	upgrades.add_child(auto_button)
	var options := HBoxContainer.new()
	column.add_child(options)
	var effects := CheckButton.new()
	effects.text = "Particles"
	effects.button_pressed = data.effects
	effects.toggled.connect(_toggle_effects)
	options.add_child(effects)
	var sound := CheckButton.new()
	sound.text = "Sound"
	sound.button_pressed = true
	sound.toggled.connect(func(on: bool): sound_enabled = on)
	options.add_child(sound)
	fx = RewardFX.new()
	add_child(fx)
	fx.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fx.enabled = data.effects
	tone = AudioStreamPlayer.new()
	tone.volume_db = -20
	add_child(tone)
	_new_board()
	_refresh()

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
	for i in range(blocks.size()):
		hp[i] = base + (2 if i % 7 == 0 else 0)
		blocks[i].disabled = false
		_update_block(i)

func _update_block(i: int) -> void:
	var color: Color = COLORS[(i + int(data.stage)) % COLORS.size()]
	var style := StyleBoxFlat.new()
	style.bg_color = color.darkened(0.59 if hp[i] <= 0 else 0.28)
	style.border_color = color
	style.set_border_width_all(2)
	style.set_corner_radius_all(10)
	blocks[i].add_theme_stylebox_override("normal", style)
	blocks[i].add_theme_stylebox_override("disabled", style)
	blocks[i].text = ("BREAK\n%d HP" % hp[i]) if hp[i] > 0 else "·"
	blocks[i].disabled = hp[i] <= 0

func _hit(i: int, automatic: bool) -> void:
	if i < 0 or i >= hp.size() or hp[i] <= 0:
		return
	hp[i] = maxi(0, hp[i] - (maxi(1, int(data.power / 2)) if automatic else int(data.power)))
	_update_block(i)
	if hp[i] == 0:
		_destroy(i)
		# Every fifth break triggers one extra break, no random paid rewards.
		if combo > 0 and combo % 5 == 0 and remaining > 0:
			for j in range(hp.size()):
				if hp[j] > 0:
					hp[j] = 0
					_update_block(j)
					_destroy(j)
					break
		if remaining == 0:
			var bonus := 25 * int(data.stage)
			_credit(bonus)
			data.stage = mini(1000, data.stage + 1)
			fx.burst(board.get_global_rect().get_center() - fx.global_position, "STAGE CLEAR  +%d" % bonus, Color("#ffe28a"), true)
			_beep(780.0)
			_new_board()
	_refresh()

func _destroy(i: int) -> void:
	combo += 1
	combo_timer = 3.0
	remaining -= 1
	data.broken = mini(Store.MAX_COINS, int(data.broken) + 1)
	data.best_combo = mini(Store.MAX_COINS, maxi(data.best_combo, combo))
	var multiplier := mini(10, 1 + int(combo / 5))
	var reward := 5 * int(data.stage) * multiplier
	_credit(reward)
	var at: Vector2 = blocks[i].get_global_rect().get_center() - fx.global_position
	var big := combo % 5 == 0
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
	data.coins -= _power_cost()
	data.power += 1
	dirty = true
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
	var world := mini(WORLDS.size() - 1, int((data.stage - 1) / 5))
	heading.text = "DESTROY EVERYTHING"
	status.text = "%s  |  Stage %d\nCoins %d  ·  Combo %d  ·  Best %d" % [WORLDS[world], data.stage, data.coins, combo, data.best_combo]
	power_button.text = "Power %d\n%d coins" % [data.power, _power_cost()] if data.power < 200 else "Power MAX"
	auto_button.text = "Drone %d\n%d coins" % [data.auto, _auto_cost()] if data.auto < 100 else "Drone MAX"
	power_button.disabled = data.power >= 200 or data.coins < _power_cost()
	auto_button.disabled = data.auto >= 100 or data.coins < _auto_cost()

func _beep(freq: float) -> void:
	if not sound_enabled:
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
	if dirty:
		if Store.save_state(data):
			dirty = false
		else:
			hint.text = "Save failed. Keep the game open."

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED:
		if data != null:
			_save()
