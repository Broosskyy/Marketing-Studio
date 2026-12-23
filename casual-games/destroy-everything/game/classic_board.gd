extends "res://game/game_base.gd"
# Layer 2/6: classic destruction board (hits, chains, blasts, prestige).
# Main menu picture (burning city at night), made by tools/splash/render.js from menu.html.
const MENU_BACKGROUND = preload("res://art/menu_background.webp")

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


func _request_prestige() -> void:
	if data.prestige >= 100 or data.stage < Store.prestige_requirement(data):
		return
	prestige_dialog.dialog_text = tr("Reset stage, Classic coins, weapon and drones. Your shared coins, gear and records stay. Permanently add +1 to the Classic coin multiplier.")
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


var board_fit_pass := 0
var last_buzz_ms := 0

func _resize_board() -> void:
	_resize_menu()
	if is_instance_valid(board) and is_instance_valid(classic_abilities):
		# Measure instead of guessing by aspect ratio: start roomy and tighten step by step
		# until the board fits (4:3 tablets, foldables, large interface on small phones).
		board_fit_pass += 1
		_layout_board(0)
		_fit_board(board_fit_pass)


# Container minimum sizes settle a frame later, so each step is measured after layout.
func _fit_board(pass_id: int) -> void:
	if not is_inside_tree():
		return
	for level in range(1,4):
		await get_tree().process_frame
		await get_tree().process_frame
		if pass_id!=board_fit_pass or not is_instance_valid(root_column) or not root_column.is_visible_in_tree():
			return
		var outer := root_column.get_parent() as Control
		if outer==null or outer.size.y<=size.y+1.0:
			return
		_layout_board(level)


# level 0 = roomy, 1 = compact, 2 = tight (five columns, slimmer rows, smaller margins),
# 3 = tight without the informational last-gain line
func _layout_board(level: int) -> void:
	var wide := size.x>=1000 and size.x>size.y*1.1
	var compact := level>=1 or size.y<760
	var tight := level>=2
	var narrow := size.x<560
	reward_summary.visible = level<3
	classic_body.vertical = not wide
	classic_upgrades.vertical = wide
	classic_abilities.vertical = wide
	action_panel.custom_minimum_size.x = 280 if wide else 0
	action_panel.size_flags_horizontal = Control.SIZE_SHRINK_END if wide else Control.SIZE_EXPAND_FILL
	bulk_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL if wide else Control.SIZE_SHRINK_END
	# Five columns save a whole row of height when space is tight.
	board.columns = 5 if wide or tight else 4
	root_column.add_theme_constant_override("separation",4 if compact else 7)
	var outer := root_column.get_parent() as MarginContainer
	if outer!=null:
		for side in ["left","right","top","bottom"]:
			outer.add_theme_constant_override("margin_"+side,8 if tight else 14)
	for tile in blocks:
		tile.custom_minimum_size.y = (40 if tight else 44) if compact else 58 if size.y<980 else 72
	for value in stat_values:
		value.add_theme_font_size_override("font_size",20 if narrow or tight else 25)
	for button in [power_button,auto_button,blast_button,focus_button]:
		button.custom_minimum_size.y = (44 if wide or tight else 50) if compact else 62
		button.add_theme_font_size_override("font_size",17 if narrow else 18 if compact else 22)
		# Long German labels wrap instead of pushing the board past the screen edge.
		button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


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


# Classic mode shows the picture of its current world; the menu has its own (MENU_BACKGROUND).
func _apply_world_backdrop() -> void:
	var world := _world()
	backdrop.color = WORLD_COLORS[world]
	if not background_cache.has(world):
		background_cache[world] = Art.texture(EXTRA_CLASSIC.BACKGROUNDS[world-6] if world>=6 else Art.WINTER_BACKGROUND if world == 5 else Art.BACKGROUNDS[world])
	world_art.texture = background_cache[world]
	ambient.world = world
	ambient.queue_redraw()


func _apply_menu_backdrop() -> void:
	backdrop.color = Color(0.055, 0.075, 0.12)
	world_art.texture = MENU_BACKGROUND
	ambient.world = 0
	ambient.queue_redraw()


func _new_board() -> void:
	remaining = blocks.size()
	var base := 1 + int((data.stage - 1) / 3)
	var world := _world()
	if root_column.visible or menu_layer==null:
		_apply_world_backdrop()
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
		_play_impact("crit" if critical else "hit")
	if hp[i] == 0:
		_destroy(i)
		# Explosive objects and combo milestones trigger adjacent damage.
		var explosive := _is_explosive(i)
		if precision:
			var bonus := 100 * int(data.stage) * (1 + int(data.prestige))
			_credit_classic(bonus)
			reward_summary.text = tr("WEAK POINT! +%d coins") % bonus
			Pass.earn(data.destroyer_pass, 1)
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
	_play_impact("impact_big")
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
	_credit_classic(bonus)
	var old_world := _world()
	var previous_level := Hero.level(data.hero)
	Hero.earn(data.hero, 25, true)
	if Hero.level(data.hero) > previous_level:
		fx.play_sprite(10, board.get_global_rect().get_center() - fx.global_position, 140, 0.65)
	Pass.earn(data.destroyer_pass, 8)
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
	_play_impact("stage_clear")
	_buzz(70)
	_new_board()


# Short vibration, only for breaks and clears (never per tap) and only when enabled.
func _buzz(ms: int) -> void:
	last_buzz_ms = ms
	if bool(data.get("vibration",true)) and data.effects and OS.has_feature("mobile"):
		Input.vibrate_handheld(ms)


func _destroy(i: int) -> void:
	_buzz(10)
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
	# A point for every fifth object, so tapping fills the pass no faster than World Eater runs.
	Pass.earn(data.destroyer_pass, 8 if int(data.stage) % 5 == 0 and i == blocks.size() - 1 else 1 if int(data.broken) % 5 == 0 else 0)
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
	_credit_classic(reward)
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
		_play_impact("reward")
