extends SceneTree

var failures := 0

func check(condition: bool, label: String) -> void:
	if condition:
		print("PASS: " + label)
	else:
		push_error("FAIL: " + label)
		failures += 1

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.set_process(false)
	game.sound_enabled = false
	game.data = game.Store.defaults()
	TranslationServer.set_locale("en")
	game._new_board()
	game._refresh()
	check(game.remaining == 20 and game.icons.size() == 24, "initial board and artwork")
	var art_ok := true
	for texture in game.icons:
		if texture == null:
			art_ok = false
	for texture in game.boss_icons:
		if texture == null:
			art_ok = false
	check(art_ok and game.boss_icons.size() == 6, "all object and boss textures loaded")
	var backgrounds_ok := true
	for world in range(6):
		game.data.stage = 1 + world * 5
		game._new_board()
		if game.world_art.texture == null:
			backgrounds_ok = false
	check(backgrounds_ok and game.background_cache.size() == 6, "six illustrated worlds loaded")
	game.data.stage = 26
	game._new_board()
	check(game._world() == 5 and game._collection_id(0) == 27, "winter stage and stable collection IDs")
	game.data.stage = 30
	game._new_board()
	check(game._collection_id(19) == 29 and game.blocks[19].artwork == game.boss_icons[5], "winter boss unique art")
	game.data.stage = 31
	game._new_board()
	check(game._world() == 4, "cosmic endgame resumes after winter")
	check(game.Store.world_for_stage(36) == 0 and game.Store.world_for_stage(41) == 1 and game.Store.world_for_stage(46) == 2 and game.Store.world_for_stage(51) == 3 and game.Store.world_for_stage(56) == 4, "endgame rotates five permanent worlds")
	check(game.Store.circuit_number(30) == 0 and game.Store.circuit_number(31) == 1 and game.Store.circuit_number(56) == 2, "circuit numbering boundaries")
	check(game.Store.circuit_reward(54).is_empty() and game.Store.circuit_reward(56).is_empty() and game.Store.circuit_reward(1000).is_empty(), "no reward outside circuit completion")
	check(game.Store.circuit_reward(55).coins == 5000 and game.Store.circuit_reward(80).crystals == 6, "circuit rewards scale")
	game.data.stage = 36
	game._new_board()
	check(game._world() == 0 and game.data.board_state.world == 0, "new endgame board records its world")
	var old_endgame: Dictionary = game.data.board_state.duplicate(true)
	old_endgame.erase("world")
	check(game.Store.clean_board(old_endgame, 36).world == 4, "legacy cosmic board remains cosmic")
	game.legacy_world_stage = 36
	game._new_board()
	var cosmic_board: Dictionary = game.data.board_state.duplicate(true)
	check(game._world() == 4 and game._restore_board(cosmic_board), "legacy board restored in original world")
	game.legacy_world_stage = -1
	game.data.stage = 55
	game._new_board()
	var old_crystals: int = game.data.hero.crystals
	var old_scrap: int = game.data.hero.scrap
	var old_chests: int = game.data.hero.chests
	var old_circuit_coins: int = game.data.coins
	game.remaining = 0
	game._finish_board()
	check(game.data.stage == 56 and game._world() == 4 and game.data.hero.crystals == old_crystals + 3 and game.data.hero.scrap == old_scrap + 10 and game.data.hero.chests == old_chests + 2 and game.data.coins == old_circuit_coins + 7750, "circuit clear grants bonus once and advances")
	game._finish_board()
	check(game.data.hero.crystals == old_crystals + 3, "circuit reward cannot repeat on fresh board")
	game.data = game.Store.defaults()
	game.data.stage = 5
	game._new_board()
	check(game.blocks[19].is_boss and game.blocks[19].artwork == game.boss_icons[0], "boss card has unique art")
	game.data.stage = 1
	game._new_board()
	game._refresh()
	check(game.stage_value.text == "1" and game.coins_value.text == "0", "HUD state binding")
	check(game._short_number(25000) == "25.0K", "large coin totals fit")
	check(game.menu_layer.visible and not game.root_column.visible and not game.playing, "main menu shown before playing")
	var weapons_ok := true
	for texture in game.weapon_icons:
		if texture == null:
			weapons_ok = false
	check(weapons_ok and game.weapon_icons.size() == 6, "six illustrated weapons")
	game.menu_layer.hide()
	game.root_column.show()
	check(game._weapon_tier() == 0, "starting weapon")
	game.data.coins = 100000
	game.data.power = 2
	var cost: int = game._power_cost()
	game._upgrade_power()
	check(game.data.power == 3 and game._weapon_tier() == 1 and game.data.coins == 100000 - cost, "weapon unlock and purchase cost")
	game.data.power = 20
	game.data.broken = 24
	var coins: int = game.data.coins
	game._hit(0, false)
	check(game.data.broken >= 25 and game.data.coins >= coins + 125, "earned milestone bonus")
	check(game.charge == 1, "manual charge")
	check(game._collection_count(1) > 0, "destroyed item enters collection")
	check(game.weapon_picture.texture == game.weapon_icons[game._weapon_tier()], "weapon HUD reflects tier")
	check(game.weapon_swings.size() <= 8, "weapon animations bounded")
	game.charge = 12
	game._mega_blast()
	check(game.charge == 0 and game.data.stage == 2, "mega blast clears board")
	check(game.remaining == 20 and game.hp[0] > 0, "next board reset")
	var old_hp: int = game.hp[0]
	game._hit(0, true)
	check(game.charge == 0 and game.hp[0] < old_hp, "automatic attack does not charge blast")
	game.data.coins = 0
	var old_power: int = game.data.power
	game._upgrade_power()
	check(game.data.power == old_power, "unaffordable upgrade rejected")
	var bulk_save: Dictionary = game.Store.defaults()
	bulk_save.coins = 350
	var bulk_quote: Dictionary = game.Store.upgrade_quote(bulk_save, false, 10)
	check(bulk_quote.count == 3 and bulk_quote.cost == 350 and bulk_save.power == 1, "bulk quote is exact and nonmutating")
	var purchase: Dictionary = game.Store.buy_upgrades(bulk_save, false, 10)
	check(purchase.count == 3 and bulk_save.power == 4 and bulk_save.coins == 0, "bulk purchase spends exact affordable amount")
	check(game.Store.buy_upgrades(bulk_save, false, 0).count == 0, "bulk max cannot overspend")
	bulk_save.auto = 99
	bulk_save.coins = 2000000
	purchase = game.Store.buy_upgrades(bulk_save, true, 0)
	check(purchase.count == 1 and bulk_save.auto == 100 and bulk_save.coins == 1000000, "drone max respects cap")
	game._cycle_bulk_mode()
	check(game.bulk_mode == 10 and game.bulk_button.text == "x10", "bulk UI selects ten")
	game._cycle_bulk_mode()
	check(game.bulk_mode == 0 and game.bulk_button.text == "MAX", "bulk UI selects max")
	game._cycle_bulk_mode()
	check(game.bulk_mode == 1, "bulk UI returns to single")
	game._toggle_effects(false)
	check(not game.fx.enabled and not game.data.effects, "effects setting")
	check(game.fx.particles.size() <= 240 and game.fx.rings.size() <= 8, "bounded effects")
	# New saves keep the legacy schema and default old fields safely.
	var legacy: Dictionary = game.Store.defaults()
	legacy.erase("last_seen")
	legacy.erase("prestige")
	check(game.Store.offline_reward(legacy, 1000) == 0, "legacy save no retroactive reward")
	var sample: Dictionary = game.Store.defaults()
	sample.last_seen = 1000
	sample.auto = 2
	sample.stage = 3
	sample.prestige = 1
	check(game.Store.offline_reward(sample, 1100) == 120, "offline income calculation")
	check(game.Store.offline_reward(sample, 999) == 0, "clock rollback no reward")
	check(game.Store.offline_reward(sample, 50000) == 34560, "offline income eight-hour cap")
	sample.drone_paused = true
	check(game.Store.offline_reward(sample, 1100) == 0, "paused drones do not earn offline coins")
	sample.drone_paused = false
	check(game.Store.offline_reward(sample, 1100) == 120, "resumed drones earn offline coins")
	var old_drone_save: Dictionary = sample.duplicate(true)
	old_drone_save.erase("drone_paused")
	check(game.Store.offline_reward(old_drone_save, 1100) == 120, "legacy drones retain offline income")
	check(not game.Store.prestige_reset(sample), "early prestige rejected")
	sample.stage = 30
	sample.broken = 500
	sample.best_combo = 40
	sample.coins = 1234
	sample.power = 12
	check(game.Store.prestige_reset(sample), "eligible prestige accepted")
	check(sample.stage == 1 and sample.power == 1 and sample.coins == 0 and sample.auto == 0 and sample.prestige == 2, "prestige reset and permanent multiplier")
	check(sample.broken == 500 and sample.best_combo == 40, "lifetime milestones preserved")
	sample.collection["2"] = 4
	sample.stage = 35
	game.Store.prestige_reset(sample)
	check(sample.collection.get("2", 0) == 4, "collection survives prestige")
	game.data.stage = 5
	game._new_board()
	game.charge = 12
	var boss_hp: int = game.hp[19]
	game._boss_buster()
	check(game.charge == 0 and game.hp[19] < boss_hp, "boss buster targets strongest object")
	check(game._collection_count(20) > 0, "boss recorded in collection")
	game._show_menu()
	check(game.menu_layer.visible and not game.playing, "return to menu pauses gameplay")
	var daily: Dictionary = game.Store.defaults()
	game.Store.daily_sync(daily, 100)
	check(game.Store.daily_claim(daily, 0, 100) == 0, "unfinished daily mission cannot be claimed")
	for i in range(35):
		game.Store.daily_record(daily, 0, 100)
	check(daily.daily_counts[0] == 30, "daily progress capped at goal")
	check(game.Store.daily_claim(daily, 0, 100) == 300 and daily.coins == 300, "daily reward granted exactly")
	check(game.Store.daily_claim(daily, 0, 100) == 0, "daily reward cannot be claimed twice")
	check(not game.Store.daily_sync(daily, 99) and daily.daily_claimed[0], "daily clock rollback rejected")
	check(game.Store.daily_sync(daily, 101) and daily.daily_counts[0] == 0 and not daily.daily_claimed[0], "new UTC day resets missions")
	var weekly_save: Dictionary = game.Store.defaults()
	check(game.Store.week_for_day(3) == 0 and game.Store.week_for_day(4) == 1 and game.Store.week_for_day(10) == 1 and game.Store.week_for_day(11) == 2, "weekly boundaries are Monday UTC")
	check(game.Store.weekly_claim(weekly_save, 0, 4).is_empty(), "unfinished weekly cannot claim")
	for i in range(260):
		game.Store.daily_record(weekly_save, 0, 4)
	check(weekly_save.weekly.counts[0] == 250 and weekly_save.daily_counts[0] == 30, "weekly counts continue beyond daily cap")
	game.Store.daily_record(weekly_save, 1, 5)
	game.Store.daily_record(weekly_save, 2, 5)
	game.Store.weekly_record(weekly_save, 3, 5)
	check(weekly_save.weekly.counts == [250,1,1,1], "all weekly event types counted")
	var weekly_grant: Dictionary = game.Store.weekly_claim(weekly_save, 0, 5)
	check(weekly_grant.coins == 2500 and weekly_save.hero.crystals == 1 and weekly_save.hero.chests == 1 and weekly_save.hero.xp == 100 and weekly_save.destroyer_pass.xp == 100, "weekly reward exact contents")
	check(game.Store.weekly_claim(weekly_save, 0, 5).is_empty(), "weekly reward cannot repeat")
	check(game.Store.clean_weekly(weekly_save.weekly).claimed[0], "weekly claim persists")
	check(game.Store.clean_weekly({}).week == -1, "legacy weekly migration")
	game.Store.weekly_record(weekly_save, 3, 3)
	check(weekly_save.weekly.counts[3] == 1, "weekly clock rollback rejected")
	check(not game.Store.weekly_sync(weekly_save, 10) and game.Store.weekly_sync(weekly_save, 11) and weekly_save.weekly.counts == [0,0,0,0] and not weekly_save.weekly.claimed[0], "only Monday resets weekly")
	game._refresh_weekly()
	check(game.weekly_rows.get_child_count() == 6, "weekly mission menu renders four cards")
	check(int(game.data.daily_counts[0]) > 0 and int(game.data.daily_counts[1]) > 0 and int(game.data.daily_counts[2]) > 0, "gameplay records all three mission types")
	TranslationServer.set_locale("de")
	game._refresh()
	check(game.tr("COINS") == "MÜNZEN" and game.status.text.begins_with("SCHROTTPLATZ"), "German translations and dynamic HUD")
	TranslationServer.set_locale("en")
	var audio = game.ArcadeAudio.make_sound("crystal")
	check(audio.data.size() > 0 and audio.mix_rate == 22050, "material audio generated")
	game.fx.enabled = true
	for i in range(20):
		game.fx.shatter(game.icons[0], Vector2(100, 100), 75, "wood", true)
	check(game.fx.fragments.size() == 96 and game.fx.sparks.size() == 96, "sprite fragments and sparks bounded")
	game.fx.enabled = false
	game.fx._process(0.1)
	check(game.fx.fragments.is_empty() and game.fx.sparks.is_empty(), "reduced effects clears fragments")
	var hero: Dictionary = game.Hero.defaults()
	check(game.Hero.level(hero) == 1, "new character level one")
	var set_hero: Dictionary = game.Hero.defaults()
	check(game.Hero.set_bonuses(set_hero).tier == -1, "empty equipment has no set")
	for slot in range(3):
		game.Hero.earn(set_hero, 0, true)
		game.Hero.open_chest(set_hero, 99, slot)
	check(game.Hero.set_pieces(set_hero, 3) == 0, "owned unequipped pieces do not count")
	game.Hero.equip(set_hero, 0, 3)
	check(game.Hero.set_bonuses(set_hero).damage == 0, "single piece has no bonus")
	game.Hero.equip(set_hero, 1, 3)
	check(game.Hero.set_bonuses(set_hero).damage == 8 and game.Hero.set_bonuses(set_hero).special == 16 and game.Hero.set_bonuses(set_hero).coins == 0, "two Nova pieces grant damage only")
	game.Hero.equip(set_hero, 2, 3)
	check(game.Hero.set_bonuses(set_hero).coins == 20 and game.Hero.set_bonuses(set_hero).pieces == 3, "full Nova set grants coin bonus")
	game.Hero.earn(set_hero, 0, true)
	game.Hero.open_chest(set_hero, 0, 2)
	game.Hero.equip(set_hero, 2, 0)
	check(game.Hero.set_bonuses(set_hero).coins == 0 and game.Hero.set_bonuses(set_hero).damage == 8, "mixed set removes full bonus")
	check(game.Hero.set_bonuses(game.Hero.clean(set_hero)).pieces == 2, "set derived from existing save")
	check(game.Hero.set_pieces(set_hero, -1) == 0 and game.Hero.set_pieces(set_hero, 4) == 0, "invalid set IDs rejected")
	var set_panel: PanelContainer = game._equipment_set_panel()
	check(set_panel.get_child_count() == 1, "equipment set panel builds")
	set_panel.free()
	var talent_save: Dictionary = game.Store.defaults()
	check(game.Hero.talent_points(talent_save.hero) == 0 and not game.Hero.spend_talent(talent_save.hero, 0), "talents require earned points")
	game.Hero.earn(talent_save.hero, 5000)
	check(game.Hero.level(talent_save.hero) == 11 and game.Hero.talent_points(talent_save.hero) == 5, "talent points follow lifetime levels")
	check(game.Hero.spend_talent(talent_save.hero, 0) and game.Hero.spend_talent(talent_save.hero, 0) and game.Hero.talent_points(talent_save.hero) == 2, "talent ranks cost increasing points")
	check(game.Hero.spend_talent(talent_save.hero, 1) and game.Hero.spend_talent(talent_save.hero, 2) and game.Hero.talent_points(talent_save.hero) == 0, "three branches share a point budget")
	check(game.Hero.talent_bonus(talent_save.hero, 0) == 4 and game.Hero.talent_bonus(talent_save.hero, 1) == 2 and game.Hero.talent_bonus(talent_save.hero, 2) == 5, "real talent bonuses")
	check(not game.Hero.spend_talent(talent_save.hero, -1) and not game.Hero.spend_talent(talent_save.hero, 3), "invalid talent branches rejected")
	check(game.Hero.clean(talent_save.hero).talents == [2,1,1], "talent ranks persist")
	check(game.Hero.clean({"xp":0,"talents":[5,5,5]}).talents == [0,0,0], "invalid overbudget save normalized")
	check(game.Hero.clean({"xp":5000}).talents == [0,0,0], "legacy hero gains unspent talent points")
	talent_save.stage = 25
	check(game.Store.prestige_reset(talent_save) and talent_save.hero.talents == [2,1,1], "prestige preserves talents")
	var max_talents: Dictionary = game.Hero.clean({"xp":1000000000,"talents":[5,5,5]})
	check(game.Hero.talent_rank(max_talents, 0) == 5 and not game.Hero.spend_talent(max_talents, 0), "max talent rank enforced")
	game._refresh_talents()
	check(game.talent_rows.get_child_count() == 6, "talent menu builds all three branches")
	check(game.Hero.open_chest(hero, 99, 0).is_empty(), "chest cannot open without earned token")
	game.Hero.earn(hero, 200, true)
	check(game.Hero.level(hero) == 3 and hero.chests == 1, "character XP and chest earned")
	check(game.Hero.rarity_for(59) == 0 and game.Hero.rarity_for(60) == 1 and game.Hero.rarity_for(90) == 2 and game.Hero.rarity_for(98) == 3, "declared loot probabilities")
	check(not game.Hero.equip(hero, 0, 3), "unowned equipment rejected")
	var loot: Dictionary = game.Hero.open_chest(hero, 99, 0)
	check(loot.tier == 3 and hero.chests == 0, "legendary earned chest consumes token")
	check(game.Hero.equip(hero, 0, 3) and game.Hero.bonus(hero, 0) == 20, "equipment grants actual bonus")
	game.Hero.earn(hero, 0, true)
	loot = game.Hero.open_chest(hero, 99, 0)
	check(loot.duplicate and loot.coins == 400, "duplicate gives fixed coin compensation")
	var loaded: Dictionary = game.Hero.clean(hero)
	check(loaded.gear[0] == 3 and loaded.xp == 200 and loaded.opened == 2, "character save validation")
	check(game.data.hero.xp > 0 and game.data.hero.chests > 0, "gameplay earns character XP and loot")
	check(not game.Hero.commerce_enabled(), "real purchases and ads disabled")
	var pass_save: Dictionary = game.Store.defaults()
	check(game.Pass.unlocked(pass_save.destroyer_pass) == 0, "pass starts at zero")
	check(game.Pass.claim(pass_save, 1).is_empty(), "locked pass reward rejected")
	game.Pass.earn(pass_save.destroyer_pass, 1000)
	check(game.Pass.unlocked(pass_save.destroyer_pass) == 10, "pass XP unlocks ten tiers")
	check(game.Pass.claim(pass_save, 1, true).is_empty() and not game.Pass.premium_enabled(), "premium cannot be granted by local client")
	var grant: Dictionary = game.Pass.claim(pass_save, 10)
	check(grant.coins == 1000 and pass_save.coins == 1000 and pass_save.hero.xp == 150 and pass_save.hero.chests == 1, "free pass grants exact contents")
	check(game.Pass.claim(pass_save, 10).is_empty(), "duplicate pass claim rejected")
	check(game.Pass.equip_skin(pass_save.destroyer_pass, 1) and not game.Pass.equip_skin(pass_save.destroyer_pass, 3), "earned cosmetic only")
	var clean_pass: Dictionary = game.Pass.clean(pass_save.destroyer_pass)
	check(clean_pass.skin == 1 and game.Pass.is_claimed(clean_pass, 10), "pass progress and skin persist")
	pass_save.stage = 25
	game.Store.prestige_reset(pass_save)
	check(game.Pass.is_claimed(pass_save.destroyer_pass, 10) and pass_save.destroyer_pass.xp == 1000, "pass survives prestige")
	game.Pass.earn(pass_save.destroyer_pass, 99999)
	check(game.Pass.unlocked(pass_save.destroyer_pass) == 30, "pass progression cap")
	check(int(game.data.destroyer_pass.xp) > 0, "gameplay grants pass XP")
	game._refresh_pass()
	check(game.pass_rows.get_child_count() == 30, "pass UI renders both tracks")
	# Reproduce mobile screenshot geometry, then check wide layout.
	game.menu_layer.hide()
	game.root_column.show()
	game.set_anchors_preset(Control.PRESET_TOP_LEFT)
	for dimensions in [Vector2(720, 960), Vector2(720, 1190), Vector2(1280, 960)]:
		game.size = dimensions
		game.data.power = 88
		game._refresh()
		await process_frame
		await process_frame
		await process_frame
		check(game.weapon_label.autowrap_mode == TextServer.AUTOWRAP_OFF and game.weapon_label.size.y < 55, "weapon label stays horizontal at " + str(dimensions))
		check(game.info_panel.size.y < 210 and game.board_panel.size.y > 280, "board retains space at " + str(dimensions))
		check(game.prestige_button.get_global_rect().end.y <= game.get_global_rect().end.y + 2, "bottom actions fit at " + str(dimensions))
	game.size = Vector2(720, 1190)
	await process_frame
	game.prestige_dialog.dialog_text = "Reset stage, coins, weapon and drones. Keep lifetime milestones and best combo. Permanently add +1 to the coin multiplier."
	game._popup(game.prestige_dialog, Vector2i(580,280))
	await process_frame
	check(game.prestige_dialog.get_label().autowrap_mode == TextServer.AUTOWRAP_WORD_SMART and game._dialog_open(), "prestige dialog wraps and pauses simulation")
	game.prestige_dialog.hide()
	for i in range(20):
		game.fx.burst(Vector2(100,100), "test", Color.WHITE, true)
	check(game.fx.notices.size() <= 3 and game.fx.particles.size() <= 100 and game.fx.rings.size() <= 4, "reward visual clutter capped")
	var loot_art_ok: bool = game.gear_art.size() == 12 and game.chest_art.size() == 2
	for texture in game.gear_art:
		if texture == null:
			loot_art_ok = false
	for texture in game.chest_art:
		if texture == null:
			loot_art_ok = false
	check(loot_art_ok, "illustrated loot and chest textures")
	check(game.navigation_row.get_index() > game.action_panel.get_index() and game.navigation_row.get_child_count() == 4, "bottom navigation has hero loot pass shop")
	game._refresh_hero()
	check(game.loot_picture.texture != null and not game.chest_revealing, "hero loot panel loaded")
	check(game.inventory_grid.get_child_count() == 12, "complete inventory grid")
	game._filter_inventory(0)
	check(game.inventory_grid.get_child_count() == 4, "weapon inventory filter")
	game._filter_inventory(2)
	check(game.inventory_grid.get_child_count() == 4 and game._gear_bonus_text(2, 3) == "+20% coins", "amulet filter and real stat label")
	game._filter_inventory(-1)
	check(game.inventory_grid.get_child_count() == 12, "all items restored")
	check(game.shop_rows.get_child_count() == 8, "illustrated shop contains fixed offers and disabled ads")
	var upgrade_save: Dictionary = game.Store.defaults()
	upgrade_save.coins = 100000
	check(not game.Hero.upgrade(upgrade_save, 0, 3), "unowned gear cannot upgrade")
	game.Hero.earn(upgrade_save.hero, 0, true)
	game.Hero.open_chest(upgrade_save.hero, 99, 0)
	check(game.Hero.rank(upgrade_save.hero, 0, 3) == 1, "new gear starts at rank one")
	check(not game.Hero.upgrade(upgrade_save, 0, 3), "insufficient scrap rejects upgrade")
	game.Hero.earn(upgrade_save.hero, 0, true)
	var duplicate: Dictionary = game.Hero.open_chest(upgrade_save.hero, 99, 0)
	check(duplicate.scrap == 8 and upgrade_save.hero.scrap == 8, "duplicate loot grants scrap")
	game.Hero.equip(upgrade_save.hero, 0, 3)
	check(game.Hero.upgrade(upgrade_save, 0, 3), "affordable equipment upgrade")
	check(upgrade_save.coins == 99000 and upgrade_save.hero.scrap == 0 and game.Hero.rank(upgrade_save.hero, 0, 3) == 2, "upgrade spends exact costs")
	check(game.Hero.bonus(upgrade_save.hero, 0) == 24, "upgrade changes equipped damage")
	var migrated: Dictionary = game.Hero.clean(upgrade_save.hero)
	check(game.Hero.rank(migrated, 0, 3) == 2, "upgrade persists")
	upgrade_save.hero.erase("ranks")
	migrated = game.Hero.clean(upgrade_save.hero)
	check(game.Hero.rank(migrated, 0, 3) == 1, "legacy equipment migrated")
	upgrade_save.hero = migrated
	upgrade_save.hero.ranks[3] = 10
	check(not game.Hero.upgrade(upgrade_save, 0, 3), "maximum rank cannot upgrade")
	check(game.ui_icons.size() == 6 and game.power_button.icon != null and game.loot_nav_button.icon != null, "illustrated HUD and actions")
	check(game.generated_objects.size() == 4 and game.icons[0] == game.generated_objects[0] and game.icons[3] == game.generated_objects[3], "real generated junkyard artwork in gameplay")
	check(game.generated_rewards.size() == 4 and game.chest_art[0] == game.generated_rewards[0] and game.pass_button.icon == game.generated_rewards[2], "generated reward art in menus")
	check(game.fx.sprite_art.size() == 13, "thirteen actual VFX sprites loaded")
	game.fx.enabled = true
	for i in range(20):
		game.fx.play_sprite(1, Vector2(100,100), 132, 0.42)
	check(game.fx.sprites.size() == game.fx.MAX_SPRITES, "sprite effects bounded")
	game.fx._process(0.5)
	check(game.fx.sprites.is_empty(), "sprite effects expire")
	game.fx.play_sprite(3, Vector2(100,100), 175, 0.5)
	game.fx.enabled = false
	game.fx._process(0.01)
	check(game.fx.sprites.is_empty(), "effects setting disables sprite effects")
	check(game.expansion_art.size() == 4 and game.icons[8] == game.expansion_art[0] and game.icons[9] == game.expansion_art[1], "generated factory sprites used")
	check(game._reveal_chest_texture(1) == game.expansion_art[2] and game._reveal_chest_texture(3) == game.expansion_art[3], "rare and legendary chest art selected after roll")
	check(game._reveal_chest_texture(0) == game.chest_art[1] and game._reveal_chest_texture(2) == game.reward_fx2_art[0], "common and epic chest reveal art")
	check(game.fx.sprite_art[5] == game.extra_fx_art[1] and game.fx.sprite_art[6] == game.extra_fx_art[2], "critical and coin effects wired")
	game.data.stage = 2
	game._new_board()
	var variants_ok := true
	for i in range(4,8):
		var art_id: int = int(game.item_specs[i][1])
		if art_id < 18 or art_id >= 22 or game._collection_id(i) != 30 + art_id - 18 or game.blocks[i].artwork != game.icons[art_id]:
			variants_ok = false
	check(variants_ok, "four new junkyard objects have stable collection IDs")
	check(game._collection_id(0) == 2, "original junkyard collection ID retained")
	game._open_collection()
	check(game.collection_grid.get_child_count() == 36, "expanded collection contains 36 entries")
	game.collection_dialog.hide()
	check(game.fx.sprite_art[8] == game.reward_fx2_art[1] and game.fx.sprite_art[9] == game.reward_fx2_art[2] and game.fx.sprite_art[10] == game.reward_fx2_art[3], "smoke shockwave and levelup sprites wired")
	check(game.aura_art.size() == 4 and game.badge_art.size() == 4, "eight new aura and badge textures loaded")
	check(game._rarity_aura(0) == game.extra_fx_art[3] and game._rarity_aura(1) == game.aura_art[0] and game._rarity_aura(2) == game.aura_art[1] and game._rarity_aura(3) == game.aura_art[2], "distinct aura per rarity")
	check(game.fx.sprite_art[11] == game.aura_art[3] and game.focus_button.icon == game.badge_art[3], "debris and boss icon wired")
	check(game.blocks[19].boss_badge == game.badge_art[3], "boss tile badge wired")
	check(game.final_art.size() == 4 and game.fx.sprite_art[12] == game.final_art[3], "final four generated sprites integrated")
	game.data.stage = 3
	game._new_board()
	check(game._collection_id(8) == 35 and game._collection_id(9) == 34 and game.blocks[8].artwork == game.final_art[1], "new steel beams and scrap pile in gameplay")
	var crystal_hero: Dictionary = game.Hero.defaults()
	check(not game.Hero.exchange_scrap(crystal_hero), "insufficient crystals rejected")
	game.Hero.add_crystals(crystal_hero, 5)
	check(game.Hero.exchange_scrap(crystal_hero) and crystal_hero.crystals == 0 and crystal_hero.scrap == 10, "fixed crystal exchange")
	check(game.Hero.clean({"crystals":7}).crystals == 7 and game.Hero.clean({}).crystals == 0, "crystal migration")
	game._toggle_effects(false)
	check(not game.ambient.enabled and not game.fx.enabled, "reduced effects disables ambient")
	game._toggle_effects(true)
	check(game.ambient.enabled and game.ambient.world == game._world(), "ambient world synchronized")
	var rush = load("res://core/destroyer_rush.gd").new()
	var rush_data: Dictionary = game.Store.defaults()
	rush.start(42)
	check(rush.running and rush.target != rush.hazard, "rush starts with separate target and trap")
	var before_target: int = rush.target
	rush.tick(3.0)
	check(rush.target != before_target and rush.streak == 0, "rush targets move on timer")
	var before_time: float = rush.remaining
	rush.tap(rush.hazard)
	check(is_equal_approx(rush.remaining, before_time - 2.0), "rush trap penalizes time")
	for i in range(6):
		rush.tap(rush.target)
	check(rush.phase == 1 and rush.choosing, "rush demolition wave completed; choice opens")
	var paused_time: float = rush.remaining
	rush.tick(10)
	check(rush.remaining == paused_time and rush.tap(rush.target) == "", "upgrade choice pauses time and input")
	check(rush.choose(1) and rush.shields == 2 and not rush.choose(0), "one tactical upgrade per wave")
	rush.tap(rush.target)
	check(rush.armor == 1 and rush.completed == 0, "armored target requires two hits")
	for i in range(7):
		rush.tap(rush.target)
	check(rush.phase == 2 and rush.choosing, "rush armored wave completed")
	check(rush.choose(2) and rush.bonus_score, "boss score upgrade selected")
	for i in range(6):
		rush.tap(rush.target)
	check(rush.won and not rush.running and rush.score > 0, "rush boss weak points defeated")
	var rush_reward: Dictionary = rush.settle(rush_data)
	check(rush_reward.coins > 2000 and rush_data.hero.chests == 1 and rush_data.rush_wins == 1, "rush successful reward")
	check(rush.settle(rush_data).is_empty() and rush_data.hero.chests == 1, "rush reward one time only")
	rush.start(43)
	rush.tick(46)
	check(not rush.won and rush.settle(rush_data).coins == 0, "timeout grants no win reward")
	rush.start(44)
	rush.cancel()
	check(rush.settle(rush_data).is_empty(), "abandon grants no reward")
	check(is_instance_valid(game.rush_view) and game.rush_view.target_art.size() == 3, "rush screen uses game artwork")
	var boss_run = load("res://core/destroyer_rush.gd").new()
	var boss_save: Dictionary = game.Store.defaults()
	boss_run.start(47, true)
	check(boss_run.remaining == 60.0 and boss_run.goal() == 4 and boss_run.armored(), "boss rush starts with armored bosses")
	boss_run.tap(boss_run.target)
	check(boss_run.armor == 1 and boss_run.completed == 0, "first boss requires two hits")
	for i in range(7):
		boss_run.tap(boss_run.target)
	check(boss_run.phase == 1 and boss_run.choosing, "first boss defeated")
	boss_run.choose(2)
	for i in range(5):
		boss_run.tap(boss_run.target)
	check(boss_run.phase == 2 and boss_run.choosing, "second boss defeated")
	boss_run.choose(1)
	for i in range(6):
		boss_run.tap(boss_run.target)
	check(boss_run.won, "third boss defeated")
	var boss_grant: Dictionary = boss_run.settle(boss_save)
	check(boss_grant.coins > 4000 and boss_save.hero.chests == 2 and boss_save.hero.crystals == 2 and boss_save.hero.scrap == 10 and boss_save.hero.xp == 200 and boss_save.destroyer_pass.xp == 100, "boss rush rewards")
	check(boss_save.boss_rush_wins == 1 and boss_save.boss_rush_best > 0 and boss_save.rush_wins == 0 and boss_save.rush_best == 0, "boss rush records independent")
	check(boss_run.settle(boss_save).is_empty(), "boss rush cannot settle twice")
	boss_run.start(48, true)
	boss_run.tick(61)
	check(boss_run.settle(boss_save).coins == 0 and boss_save.boss_rush_wins == 1, "boss timeout has no win reward")
	check(game.rush_view.boss_lineup.size() == 3, "three boss textures integrated")
	boss_run.start(49)
	check(not boss_run.boss_mode and boss_run.remaining == 45.0 and boss_run.goal() == 6, "normal rush remains unchanged")
	rush.start(45)
	var previous_slot: int = rush.target
	rush.tap(previous_slot)
	check(rush.target != previous_slot, "each destroyed target relocates")
	for i in range(5):
		rush.tap(rush.target)
	check(rush.choose(2) and rush.armor_breaker, "breaker upgrade")
	rush.tap(rush.target)
	check(rush.completed == 1, "breaker destroys armor in one hit")
	for i in range(3):
		rush.tap(rush.target)
	check(rush.choose(1) and rush.slow_targets and rush.move_left > 2.0, "slow field extends weak point duration")
	var old_time: float = rush.remaining
	rush.tick(3)
	check(is_equal_approx(rush.remaining, old_time - 4.0), "boss counterattack after missed target")
	rush.start(46)
	for i in range(6):
		rush.tap(rush.target)
	rush.choose(1)
	var shield_time: float = rush.remaining
	rush.tap(rush.hazard)
	check(rush.shields == 1 and rush.remaining == shield_time, "shield blocks trap")
	game.data = game.Store.defaults()
	game.data.stage = 3
	game._new_board()
	check(game.weak_target >= 0 and game.blocks[game.weak_target].weak_point, "classic has highlighted active target")
	var precision_slot: int = game.weak_target
	game.charge = 0
	var old_precision_hp: int = game.hp[precision_slot]
	game._hit(precision_slot, false)
	check(game.charge == 3 and game.hp[precision_slot] < old_precision_hp, "precision hits charge abilities faster")
	var board_snapshot: Dictionary = game.data.board_state.duplicate(true)
	var saved_health: Array = game.hp.duplicate()
	game._new_board()
	check(game._restore_board(board_snapshot) and game.hp == saved_health and game.charge == 3, "partial board and charge restored without replay")
	check(game.Store.clean_board(board_snapshot, 4).is_empty(), "wrong-stage snapshot rejected")
	var invalid_board: Dictionary = board_snapshot.duplicate(true)
	invalid_board.hp[0] = 99999
	check(game.Store.clean_board(invalid_board, 3).is_empty(), "invalid board HP rejected")
	game.data.stage = 3
	game._new_board()
	for index in range(game.item_specs.size()):
		if game.item_specs[index][0] == "Steel beams" or game.item_specs[index][0] == "Scrap pile":
			check(not game._is_explosive(index), "nonexplosive scrap cannot become a barrel")
	game.data.stage = 5
	game._new_board()
	check(game.weak_target == 19, "boss prioritized as weak point")
	var paused_sample: Dictionary = game.Store.defaults()
	paused_sample.stage = 25
	paused_sample.board_state = board_snapshot
	check(game.Store.prestige_reset(paused_sample) and paused_sample.board_state.is_empty(), "prestige discards old board snapshot")
	game.data = game.Store.defaults()
	game.data.stage = 100
	game.data.hero.xp = 5000
	game.Hero.spend_talent(game.data.hero, 0)
	game.Hero.spend_talent(game.data.hero, 0)
	game.Hero.spend_talent(game.data.hero, 1)
	game._new_board()
	game.manual_hits = 0
	var talent_hp: int = game.hp[0]
	game._hit(0, false)
	check(game.hp[0] == talent_hp - 7, "manual mastery changes real board damage")
	talent_hp = game.hp[0]
	game._hit(0, true)
	check(game.hp[0] == talent_hp - 3, "drone talent changes real board damage")
	game.data = game.Store.defaults()
	game.data.stage = 100
	for slot in range(3):
		game.Hero.earn(game.data.hero, 0, true)
		game.Hero.open_chest(game.data.hero, 0, slot)
		game.Hero.equip(game.data.hero, slot, 0)
	game._new_board()
	game.manual_hits = 0
	var set_hp: int = game.hp[0]
	game._hit(0, false)
	check(game.hp[0] == set_hp - 5, "two piece damage applied to board")
	game.charge = 12
	set_hp = game.hp[0]
	game._mega_blast()
	check(game.hp[0] == set_hp - 8, "set special damage applied to board")
	game.dirty = false
	game.free()
	print("Gameplay checks complete: %d failures" % failures)
	quit(0 if failures == 0 else 1)
