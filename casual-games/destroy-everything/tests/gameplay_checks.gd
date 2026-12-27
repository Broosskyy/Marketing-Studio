extends SceneTree

var failures := 0

func _start_mode(run: RefCounted, mode: String) -> void:
	match mode:
		"adventure": run.start_adventure(7)
		"grand": run.start_expedition(7,true)
		"hunt": run.start_boss_hunt(7)
		"dungeon": run.start_dungeon(7)
		"survival": run.start_survival(7)
		"defense": run.start_defense(7)
		"defense_endless": run.start_defense(7,true)
		"endless": run.start_endless(7)
		"weekly": run.start_weekly_boss(2930)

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
	check(game.remaining == 20 and game.icons.size() == 32, "initial board and artwork")
	var bank_steps := 0
	while game.ArcadeAudio.warm() and bank_steps<200:
		bank_steps += 1
	check(game.ArcadeAudio.bank.size()==106 and not game.ArcadeAudio.warm(), "The loading screen fills the sound bank step by step")
	var art_ok := true
	for texture in game.icons:
		if texture == null:
			art_ok = false
	for texture in game.boss_icons:
		if texture == null:
			art_ok = false
	check(art_ok and game.boss_icons.size() == 8, "all object and boss textures loaded")
	var backgrounds_ok := true
	var column_was_visible: bool = game.root_column.visible
	game.root_column.hide()
	game._apply_menu_backdrop()
	var menu_kept := true
	for world in range(6):
		game.data.stage = 1 + world * 5
		game._apply_menu_backdrop()
		game._new_board()
		if game.world_art.texture != game.MENU_BACKGROUND:
			menu_kept = false
		game._apply_world_backdrop()
		if game.world_art.texture == null or game.world_art.texture == game.MENU_BACKGROUND:
			backgrounds_ok = false
	check(backgrounds_ok and game.background_cache.size() == 6, "six illustrated worlds loaded")
	check(menu_kept, "Menu keeps its own picture while the classic board changes world behind it")
	game.root_column.visible = column_was_visible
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
	var old_circuit_classic: int = game.data.classic_coins
	game.remaining = 0
	game._finish_board()
	check(game.data.stage == 56 and game._world() == 4 and game.data.hero.crystals == old_crystals + 3 and game.data.hero.scrap == old_scrap + 10 and game.data.hero.chests == old_chests + 2 and game.data.coins == old_circuit_coins + 5000 and game.data.classic_coins == old_circuit_classic + 2750, "circuit clear grants bonus once and advances (circuit coins to the shared wallet, stage bonus to Classic)")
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
	check(game._short_number(25000) == "25K" and game._short_number(25400) == "25.4K", "large coin totals fit")
	check(game.menu_layer.visible and not game.root_column.visible and not game.playing, "main menu shown before playing")
	var weapons_ok := true
	for texture in game.weapon_icons:
		if texture == null:
			weapons_ok = false
	check(weapons_ok and game.weapon_icons.size() == 6, "six illustrated weapons")
	game.menu_layer.hide()
	game.root_column.show()
	check(game._weapon_tier() == 0, "starting weapon")
	game.data.classic_coins = 100000
	game.data.power = 2
	var cost: int = game._power_cost()
	game._upgrade_power()
	check(game.data.power == 3 and game._weapon_tier() == 1 and game.data.classic_coins == 100000 - cost, "weapon unlock and purchase cost")
	game.data.power = 20
	game.data.broken = 24
	var coins: int = game.data.coins
	game.weak_target = -1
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
	game.data.classic_coins = 0
	var old_power: int = game.data.power
	game._upgrade_power()
	check(game.data.power == old_power, "unaffordable upgrade rejected")
	var bulk_save: Dictionary = game.Store.defaults()
	bulk_save.classic_coins = 350
	var bulk_quote: Dictionary = game.Store.upgrade_quote(bulk_save, false, 10)
	check(bulk_quote.count == 3 and bulk_quote.cost == 350 and bulk_save.power == 1, "bulk quote is exact and nonmutating")
	var purchase: Dictionary = game.Store.buy_upgrades(bulk_save, false, 10)
	check(purchase.count == 3 and bulk_save.power == 4 and bulk_save.classic_coins == 0, "bulk purchase spends exact affordable amount")
	check(game.Store.buy_upgrades(bulk_save, false, 0).count == 0, "bulk max cannot overspend")
	bulk_save.auto = 99
	bulk_save.classic_coins = 2000000
	purchase = game.Store.buy_upgrades(bulk_save, true, 0)
	check(purchase.count == 1 and bulk_save.auto == 100 and bulk_save.classic_coins == 1000000, "drone max respects cap")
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
	sample.classic_coins = 4321
	sample.power = 12
	check(game.Store.prestige_reset(sample), "eligible prestige accepted")
	check(sample.stage == 1 and sample.power == 1 and sample.classic_coins == 0 and sample.coins == 1234 and sample.auto == 0 and sample.prestige == 2, "prestige reset and permanent multiplier (keeps shared coins)")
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
	game.Store.daily_sync(daily, 105)
	check(game.Store.daily_claim(daily, 0, 105) == 0, "unfinished daily mission cannot be claimed")
	for i in range(85):
		game.Store.daily_record(daily, 0, 105)
	check(daily.daily_counts[0] == 80, "daily progress capped at goal")
	check(game.Store.daily_claim(daily, 0, 105) == 1000 and daily.coins == 1000, "daily reward granted exactly")
	check(game.Store.daily_claim(daily, 0, 105) == 0, "daily reward cannot be claimed twice")
	check(not game.Store.daily_sync(daily, 104) and daily.daily_claimed[0], "daily clock rollback rejected")
	check(game.Store.daily_sync(daily, 106) and daily.daily_counts[0] == 0 and not daily.daily_claimed[0], "new UTC day resets missions")
	var weekly_save: Dictionary = game.Store.defaults()
	check(game.Store.week_for_day(3) == 0 and game.Store.week_for_day(4) == 1 and game.Store.week_for_day(10) == 1 and game.Store.week_for_day(11) == 2, "weekly boundaries are Monday UTC")
	check(game.Store.weekly_claim(weekly_save, 0, 4).is_empty(), "unfinished weekly cannot claim")
	for i in range(260):
		game.Store.daily_record(weekly_save, 0, 7)
	check(weekly_save.weekly.counts[0] == 250 and weekly_save.daily_counts[0] == 80, "weekly counts continue beyond daily cap")
	game.Store.daily_record(weekly_save, 1, 8)
	game.Store.daily_record(weekly_save, 2, 8)
	game.Store.weekly_record(weekly_save, 3, 5)
	check(weekly_save.weekly.counts == [250,1,1,1,0,0], "all weekly event types counted")
	var weekly_grant: Dictionary = game.Store.weekly_claim(weekly_save, 0, 5)
	check(weekly_grant.coins == 2500 and weekly_save.hero.crystals == 1 and weekly_save.hero.chests == 1 and weekly_save.hero.xp == 100 and weekly_save.destroyer_pass.xp == 100, "weekly reward exact contents")
	check(game.Store.weekly_claim(weekly_save, 0, 5).is_empty(), "weekly reward cannot repeat")
	check(game.Store.clean_weekly(weekly_save.weekly).claimed[0], "weekly claim persists")
	check(game.Store.clean_weekly({}).week == -1, "legacy weekly migration")
	game.Store.weekly_record(weekly_save, 3, 3)
	check(weekly_save.weekly.counts[3] == 1, "weekly clock rollback rejected")
	check(not game.Store.weekly_sync(weekly_save, 10) and game.Store.weekly_sync(weekly_save, 11) and weekly_save.weekly.counts == [0,0,0,0,0,0] and not weekly_save.weekly.claimed[0], "only Monday resets weekly")
	game._refresh_weekly()
	# Rewards as pictures: what a card shows must be exactly what claiming pays out.
	var chip_kinds := func(node: Node) -> Dictionary:
		var found := {}
		for chip in node.find_children("*","HBoxContainer",true,false):
			if chip.has_meta("kind"):
				found[chip.get_meta("kind")] = String((chip.get_child(1) as Label).text)
		return found
	var chip_data: Dictionary = game.Store.defaults()
	game.Store.weekly_sync(chip_data,20000)
	chip_data.weekly.counts[1] = game.Store.WEEKLY_GOALS[1]
	var chip_before := [int(chip_data.hero.chests),int(chip_data.hero.xp),int(chip_data.destroyer_pass.xp)]
	var chip_paid: Dictionary = game.Store.weekly_claim(chip_data,1,20000)
	var chip_shown: Dictionary = chip_kinds.call(game.weekly_cards[1])
	check(chip_shown=={"coins":"+%d" % chip_paid.coins,"crystals":"+%d" % chip_paid.crystals,"chests":"+%d" % (int(chip_data.hero.chests)-chip_before[0]),"xp":"+%d" % (int(chip_data.hero.xp)-chip_before[1]),"pass_xp":"+%d" % (int(chip_data.destroyer_pass.xp)-chip_before[2])}, "Weekly card pictures match the real payout")
	var mastery_data: Dictionary = game.Store.defaults()
	mastery_data.eater_career.kit_wins[0] = 99
	var mastery_ok := true
	game._refresh_mastery()
	for m_tier in range(3):
		var m_before := {"coins":int(mastery_data.coins),"crystals":int(mastery_data.hero.crystals),"scrap":int(mastery_data.hero.scrap),"chests":int(mastery_data.hero.chests),"xp":int(mastery_data.hero.xp),"pass_xp":int(mastery_data.destroyer_pass.xp)}
		mastery_ok = game.Store.claim_kit_mastery(mastery_data,0,m_tier) and mastery_ok
		var m_after := {"coins":int(mastery_data.coins),"crystals":int(mastery_data.hero.crystals),"scrap":int(mastery_data.hero.scrap),"chests":int(mastery_data.hero.chests),"xp":int(mastery_data.hero.xp),"pass_xp":int(mastery_data.destroyer_pass.xp)}
		var m_shown: Dictionary = chip_kinds.call(game.mastery_rows.get_child(m_tier+1))
		for m_key in m_after:
			mastery_ok = mastery_ok and m_shown.get(m_key,"")=="+"+String(game._short_number(m_after[m_key]-m_before[m_key]))
	check(mastery_ok, "Mastery card pictures match the real payout")
	var route_ok := true
	var route_rules = load("res://core/world_eater.gd").new()
	var route_view = load("res://ui/route_map.gd")
	for route_seed in range(20):
		route_rules.start_adventure(route_seed)
		for r_col in range(3):
			route_rules.adventure_row = 1
			route_rules.adventure_col = r_col
			for r_next in range((route_rules.adventure_map[2] as Array).size()):
				route_ok = route_ok and route_view.linked(r_col,(route_rules.adventure_map[1] as Array).size(),r_next,(route_rules.adventure_map[2] as Array).size())==(r_next in route_rules.adventure_options())
	check(route_ok, "The drawn route shows exactly the ways the game allows")
	check(game.weekly_rows.get_child_count() == 6 and game.weekly_cards[0].visible and not game.weekly_cards[3].visible, "weekly menu renders three missions per page")
	check(range(3).all(func(i: int) -> bool: return int(game.data.weekly.counts[i]) > 0), "gameplay records all three mission types")
	TranslationServer.set_locale("de")
	game._refresh()
	check(game.tr("COINS") == "MÜNZEN" and game.status.text.begins_with("SCHROTTPLATZ"), "German translations and dynamic HUD")
	TranslationServer.set_locale("en")
	check(["wood","crystal","metal","explosive"].all(func(kind): return game.ArcadeAudio.TAKES[kind]>=3), "Every material breaks with its own sound in several takes")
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
	check(game.Hero.set_pieces(set_hero, -1) == 0 and game.Hero.set_pieces(set_hero, 5) == 0, "invalid set IDs rejected")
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
	check(game.pass_rows.get_child_count() == 32, "pass UI renders both tracks")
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
	game.prestige_dialog.dialog_text = "Reset stage, Classic coins, weapon and drones. Your shared coins, gear and records stay. Permanently add +1 to the Classic coin multiplier."
	game._popup(game.prestige_dialog, Vector2i(580,280))
	await process_frame
	check(game.prestige_dialog.get_label().autowrap_mode == TextServer.AUTOWRAP_WORD_SMART and game._dialog_open(), "prestige dialog wraps and pauses simulation")
	game.prestige_dialog.hide()
	for i in range(20):
		game.fx.burst(Vector2(100,100), "test", Color.WHITE, true)
	check(game.fx.notices.size() <= 3 and game.fx.particles.size() <= 100 and game.fx.rings.size() <= 4, "reward visual clutter capped")
	var loot_art_ok: bool = game.gear_art.size() == 15 and game.chest_art.size() == 2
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
	check(game.inventory_grid.get_child_count() == 15, "complete inventory grid")
	game._filter_inventory(0)
	check(game.inventory_grid.get_child_count() == 5, "weapon inventory filter")
	game._filter_inventory(2)
	check(game.inventory_grid.get_child_count() == 5 and game._gear_bonus_text(2, 3) == "+20% coins", "amulet filter and real stat label")
	game._filter_inventory(-1)
	check(game.inventory_grid.get_child_count() == 15, "all items restored")
	check(game.shop_rows.find_children("*","Button",true,false).size() == game.Hero.MATERIAL_OFFERS.size()+2 and game.shop_tabs.size()==3, "earned material shop and three tabs")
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
	check(duplicate.rank_up and game.Hero.rank(upgrade_save.hero, 0, 3) == 2, "a duplicate raises the item by one level")
	upgrade_save.hero.ranks[3] = 1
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
	check(game.generated_rewards.size() == 4 and game.chest_art[0] == game.AtlasSkin.art("chest_common") and game.pass_button.icon == game.generated_rewards[2], "generated reward art in menus")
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
	check(game._reveal_chest_texture(1) == game.AtlasSkin.art("chest_rare") and game._reveal_chest_texture(3) == game.AtlasSkin.art("chest_legendary"), "rare and legendary chest art selected after roll")
	check(game._reveal_chest_texture(0) == game.AtlasSkin.art("chest_common") and game._reveal_chest_texture(2) == game.AtlasSkin.art("chest_epic"), "common and epic chest reveal art")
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
	game._select_collection_tab(3)
	check(game.collection_grid.get_child_count() == 46, "expanded collection contains 36 entries")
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
	check(boss_grant.coins > 4000 and boss_save.hero.chests == 2 and boss_save.hero.crystals == 2 and boss_save.hero.scrap == 10 and boss_save.hero.xp == 200 and boss_save.destroyer_pass.xp == 35 and int(boss_grant.pass_xp) == 35, "boss rush rewards")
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
	var eater = load("res://core/world_eater.gd").new()
	eater.start(81)
	check(eater.actors.size() == 71 and eater.running, "world eater populated free arena")
	var start_position: Vector2 = eater.pos
	eater.tick(0.05,Vector2.RIGHT)
	check(eater.pos.x > start_position.x, "world eater moves freely")
	eater.actors.clear()
	var eater_mass_before: int = eater.mass
	var eater_destroyed_before: int = eater.destroyed
	var eater_radius_before: float = eater.radius
	eater.add_actor(eater.pos,14,14,0)
	eater.tick(0.05,Vector2.ZERO)
	check(eater.mass == eater_mass_before + 1 and eater.destroyed == eater_destroyed_before + 1 and eater.radius > eater_radius_before, "consume grows hero")
	eater.add_actor(eater.pos + Vector2(100,0),30,100,0)
	check(eater.pulse() and not eater.pulse(), "pulse has cooldown")
	check(float(eater.actors[0].hp) == 15, "pulse damages objects")
	eater.mass = 12
	eater.tick(0.05,Vector2.ZERO)
	check(eater.choosing and eater.offers.size() == 3, "roguelite choice opens")
	var eater_time: float = eater.elapsed
	eater.tick(0.05,Vector2.RIGHT)
	check(eater.elapsed == eater_time and eater.choose(0), "upgrade pauses time and resumes")
	eater.actors.clear()
	eater.elapsed = eater.BOSS_TIME
	eater.tick(0.05,Vector2.ZERO)
	check(eater.boss_spawned and eater.actors.size() > 0, "boss spawns")
	eater.running = false
	eater.won = true
	var eater_save: Dictionary = game.Store.defaults()
	var eater_reward: Dictionary = eater.settle(eater_save)
	check(eater_reward.chest and eater_save.hero.chests == 1 and eater_save.eater_wins == 1, "world eater earns persistent loot")
	check(eater.settle(eater_save).is_empty(), "world eater cannot double claim")
	check(is_instance_valid(game.eater_view) and game.eater_view.props.size() == 12, "world eater uses existing generated sprites")
	game._open_eater()
	check(game.eater_view.visible and not game.playing and not game.root_column.visible, "world eater opens and pauses Classic")
	game.eater_view._start()
	await process_frame
	check(game.eater_view.run.running and game.eater_view.field.visible and game.eater_view.pulse_button.visible, "world eater active arena renders")
	var co_field_h: float = game.eater_view.field.size.y
	game.eater_view.run.mass = 12
	game.eater_view._process(0.01)
	check(game.eater_view.choice_box.visible and game.eater_view.field.visible, "world eater choice screen reachable")
	await process_frame
	var co_view = game.eater_view
	var co_panel: Rect2 = co_view.choice_panel.get_global_rect()
	var co_mid: float = co_view.get_global_rect().get_center().y
	check(co_view.choice_overlay.visible and co_view.choice_box.get_parent()==co_view.choice_panel_col and absf(co_panel.get_center().y-co_mid)<co_view.size.y*0.1, "Upgrade cards float centred on the screen over the arena")
	check(co_view.pulse_button.visible and co_view.pulse_button.disabled and co_view.dash_button.disabled and co_view.overdrive_button.disabled and absf(co_view.field.size.y-co_field_h)<1.0, "Skills stay in place (locked) while choosing, the arena keeps its size")
	var co_tags_ok := true
	for co_i in range(3):
		if co_view.card_tags[co_i].text=="":
			co_tags_ok = false
	check(co_tags_ok, "Upgrade cards carry a category badge")
	co_view.run.hp = 47.0
	var co_damage: int = roundi(co_view.run.damage)
	check(co_view._offer_preview(3).contains("47") and co_view._offer_preview(3).contains("87") and co_view._offer_preview(2).contains(str(co_damage+12)) and co_view._offer_preview(0)=="" and co_view._offer_tag(9)=="FUSION", "Stat upgrades preview the value before and after")
	game.eater_view._choose(0)
	check(game.eater_view.field.visible and not game.eater_view.choice_box.visible and not co_view.choice_overlay.visible, "world eater returns to arena")
	co_view.run.pulse_cd = 0.0
	co_view.run.dash_cd = 0.0
	co_view._refresh()
	var co_ready: bool = is_equal_approx(co_view.pulse_meter.ratio,1.0) and is_equal_approx(co_view.dash_meter.ratio,1.0)
	co_view.run.pulse_cd = 4.0
	co_view._refresh()
	co_view.run.pulse_cd = 1.0
	co_view._refresh()
	var co_mid_charge: float = co_view.pulse_meter.ratio
	co_view.run.pulse_cd = 0.0
	co_view._refresh()
	check(co_ready and absf(co_mid_charge-0.75)<0.01 and is_equal_approx(co_view.pulse_meter.ratio,1.0) and (co_view.pulse_meter.flash>0.0 or co_view.reduced), "Skill buttons show their charge and flash when ready")
	co_view.run.energy = 50
	co_view.run.overdrive_left = 0.0
	co_view._refresh()
	check(absf(co_view.overdrive_meter.ratio-0.5)<0.01 and not co_view.overdrive_meter.active, "Overdrive meter follows energy")
	game.eater_view._leave()
	check(not game.eater_view.visible and game.menu_layer.visible, "world eater returns to menu")
	var demolition = load("res://core/world_eater.gd").new()
	demolition.start(52)
	var building_count := 0
	for actor in demolition.actors:
		if actor.kind == 3:
			building_count += 1
	check(building_count == 6, "six multi-part buildings in world")
	demolition.actors.clear()
	demolition.add_actor(demolition.pos+Vector2(100,0),58,20,3)
	demolition.pulse()
	demolition.tick(0.01,Vector2.ZERO)
	check(demolition.structures == 1 and demolition.actors.size() == 4 and demolition.mass == 5, "building collapse creates four collectible moving pieces")
	demolition.actors.clear()
	demolition.add_actor(demolition.pos+Vector2(90,0),58,200,3)
	var before_wall: Vector2 = demolition.pos
	demolition._move_player(0.5,Vector2.RIGHT)
	check(demolition.pos == before_wall, "solid building blocks movement")
	check(demolition.dash() and not demolition.dash(), "dash cooldown prevents repeated invulnerability")
	demolition.actors.clear()
	demolition.add_actor(demolition.pos+Vector2(200,0),52,850,2)
	demolition.boss_attack_cd = 0
	demolition._boss_tick(demolition.actors[0],0.01)
	check(demolition.boss_warning>0, "boss telegraphs target position")
	demolition.dash_time = 0
	var before_slam: float = demolition.hp
	demolition._boss_tick(demolition.actors[0],1.0)
	check(demolition.hp == before_slam-28 and demolition.boss_recover>0, "boss slam damage and recovery")
	check(game.eater_view.building_art.size() == 3, "three original building textures loaded")
	var action_run = load("res://core/world_eater.gd").new()
	action_run.start(77)
	action_run.actors.clear()
	action_run.contract = 0
	action_run.structures = 3
	action_run.hp = 60
	action_run.elapsed = action_run.BOSS_TIME_CONTRACT
	action_run.tick(0.01,Vector2.ZERO)
	check(action_run.contract_done and action_run.boss_spawned and action_run.hp == 80, "contract summons early boss and heals")
	action_run.actors.clear()
	action_run.vault_spawned = false
	action_run.elapsed = 15
	action_run._vault_tick()
	check(action_run.vault_spawned and action_run.actors.size()==1 and action_run.actors[0].kind==4, "timed vault appears")
	action_run.actors[0].hp = 0
	action_run.tick(0.01,Vector2.ZERO)
	check(action_run.vault_opened and action_run.hp==100 and action_run.mass>=8, "vault destruction grants loot and healing")
	action_run.start(78)
	action_run.actors.clear()
	action_run.elapsed=15
	action_run._vault_tick()
	action_run.elapsed=36
	action_run._vault_tick()
	check(action_run.actors.is_empty() and not action_run.vault_opened, "unopened vault expires without loot")
	action_run.start(79)
	action_run.actors.clear()
	action_run.add_actor(action_run.pos+Vector2(70,0),20,100,0)
	action_run.dash()
	action_run._move_player(0.05,Vector2.RIGHT)
	var ram_health: float = action_run.actors[0].hp
	action_run._move_player(0.02,Vector2.RIGHT)
	check(ram_health<100 and action_run.actors[0].hp==ram_health, "dash ram hits a target only once")
	action_run.start(80)
	action_run.actors.clear()
	action_run.add_actor(action_run.pos+Vector2(230,0),20,100,1,1)
	action_run._enemy_tick(action_run.actors[0],0.01)
	check(action_run.shots.size()==1, "ranged enemy launches projectile")
	action_run.shots[0].p = action_run.pos+Vector2(10,0)
	action_run._tick_shots(0.05)
	check(action_run.hp==89 and action_run.shots.is_empty(), "enemy projectile collision")
	action_run.shots.append({"p":action_run.pos+Vector2(10,0),"v":Vector2(-285,0),"life":1.0})
	action_run.dash_time=0.2
	action_run._tick_shots(0.05)
	check(action_run.hp==89 and action_run.shots.is_empty(), "dash evades projectile")
	var evolution_run = load("res://core/world_eater.gd").new()
	evolution_run.start(90)
	evolution_run.mass=20
	evolution_run._grow()
	check(evolution_run.form==1 and evolution_run.damage==26 and evolution_run.radius>40, "first evolution changes power and size")
	evolution_run.mass=95
	evolution_run._grow()
	check(evolution_run.form==3 and evolution_run.damage==42 and evolution_run.radius>60, "all three evolution stages applied exactly once")
	evolution_run._grow()
	check(evolution_run.damage==42, "evolution cannot grant stats twice")
	evolution_run.choosing=true
	evolution_run.offers.assign([0,1,6])
	evolution_run.choose(0)
	evolution_run.choosing=true
	evolution_run.choose(1)
	check(evolution_run.weapon==3, "plasma and lightning stack")
	evolution_run.choosing=true
	evolution_run.choose(2)
	check(evolution_run.orbit_blades, "orbit blades selectable")
	evolution_run.energy=100
	check(evolution_run.activate_overdrive() and not evolution_run.activate_overdrive() and evolution_run.energy==0, "overdrive consumes earned energy once")
	evolution_run.actors.clear()
	evolution_run.add_actor(evolution_run.pos+Vector2(100,0),25,100,0)
	evolution_run._damage_actor(evolution_run.actors[0],10)
	check(evolution_run.actors[0].hp==80, "overdrive doubles damage")
	evolution_run.start(91)
	evolution_run.actors.clear()
	evolution_run.elapsed=24
	evolution_run.event_type=1
	evolution_run._world_event(0.01)
	check(evolution_run.event_started and evolution_run.actors.size()==6, "gold rush spawns six collectable cores")
	evolution_run.actors[0].p=evolution_run.pos
	evolution_run.tick(0.01,Vector2.ZERO)
	var remaining_cores := 0
	for actor in evolution_run.actors:
		if actor.kind==5:
			remaining_cores += 1
	check(evolution_run.mass>=4 and remaining_cores==5 and evolution_run.vault_spawned, "gold core rewards active collection alongside timed vault")
	evolution_run.start(92)
	evolution_run.actors.clear()
	evolution_run.elapsed=24
	evolution_run.event_type=0
	evolution_run._world_event(0.01)
	check(evolution_run.meteors.size()==1 and evolution_run.meteors[0].left>1.0, "meteor visibly telegraphed")
	evolution_run.meteors[0].p=evolution_run.pos
	evolution_run.meteors[0].left=0.01
	evolution_run._world_event(0.02)
	check(evolution_run.hp==82 and evolution_run.meteors.is_empty(), "meteor impact has gameplay damage")
	check(game.eater_view.form_art.size()==3 and is_instance_valid(game.eater_view.overdrive_button), "evolution artwork and active control loaded")
	var colossus = load("res://core/world_eater.gd").new()
	colossus.start(111)
	colossus.actors.clear()
	colossus.add_actor(colossus.pos+Vector2(200,0),52,850,2)
	colossus.actors[0].hp=500
	colossus.boss_attack_cd=0.0
	colossus.boss_cycle=1
	colossus._boss_tick(colossus.actors[0],0.01)
	check(colossus.boss_phase==2 and colossus.boss_pattern==1 and colossus.boss_warning>0, "colossus phase two telegraphs radial volley")
	colossus._boss_tick(colossus.actors[0],1.0)
	check(colossus.shots.size()==8 and colossus.hp==100 and colossus.boss_recover>0, "radial volley creates eight dodgeable projectiles")
	colossus.shots.clear()
	colossus.actors[0].hp=200
	colossus.boss_recover=0.0
	colossus.boss_attack_cd=0.0
	colossus._boss_tick(colossus.actors[0],0.01)
	check(colossus.boss_phase==3 and colossus.boss_pattern==2, "colossus final phase combines attack patterns")
	colossus._boss_tick(colossus.actors[0],1.0)
	check(colossus.hp==72 and colossus.shots.size()==12, "final phase slam and radial volley")
	colossus.start(112)
	colossus.actors.clear()
	colossus.spawn_cd=100.0
	colossus.tick(0.2,Vector2.RIGHT)
	check(is_equal_approx(colossus.elapsed,0.2) and is_equal_approx(colossus.pos.x,945.0), "low frame rate simulates bounded substeps")
	check(game.eater_view.enemy_variants.size()==3 and is_instance_valid(game.eater_view.boss_bar), "distinct enemy artwork and boss HUD loaded")
	var reactor_run = load("res://core/world_eater.gd").new()
	reactor_run.start(123,1)
	check(reactor_run.region==1 and reactor_run.repair_pads.size()==3 and reactor_run.vent_centers.size()==4, "reactor region has unique hazards and pickups")
	reactor_run.hp=50
	reactor_run.pos=reactor_run.repair_pads[0]
	reactor_run._region_tick(0.01)
	check(reactor_run.hp==75 and reactor_run.repair_used==1 and reactor_run.repair_pads.size()==2, "repair pad heals exactly once")
	reactor_run._region_tick(0.01)
	check(reactor_run.hp==75, "used repair pad cannot heal again")
	reactor_run.pos=reactor_run.vent_centers[0]
	reactor_run.vent_clock=3.0
	reactor_run._region_tick(0.01)
	check(reactor_run.hp==66, "active reactor vent damages player")
	reactor_run._region_tick(0.01)
	check(reactor_run.hp==66, "vent damage cooldown")
	reactor_run.actors.clear()
	reactor_run.add_actor(reactor_run.pos+Vector2(200,0),52,1000,2)
	reactor_run.boss_attack_cd=0.0
	reactor_run._boss_tick(reactor_run.actors[0],0.01)
	check(reactor_run.boss_pattern==3 and reactor_run.boss_warning>0, "sentinel telegraphs laser")
	var before_beam: float = reactor_run.hp
	reactor_run._boss_tick(reactor_run.actors[0],1.0)
	check(reactor_run.hp==before_beam-32 and reactor_run.boss_recover>0, "sentinel laser hits line only")
	reactor_run.start(124,0)
	check(reactor_run.repair_pads.is_empty() and reactor_run.vent_centers.is_empty(), "region reset preserves scrapyard rules")
	check(game.eater_view.reactor_buildings.size()==3 and game.eater_view.region_picker.item_count==17, "region graphics audio and picker loaded")
	var expedition_run = load("res://core/world_eater.gd").new()
	expedition_run.start_expedition(135)
	expedition_run.actors.clear()
	expedition_run.mass=30
	expedition_run._grow()
	expedition_run.weapon=3
	expedition_run.orbit_blades=true
	expedition_run.hp=30
	expedition_run.elapsed=31
	expedition_run.add_actor(expedition_run.pos+Vector2(200,0),52,850,2)
	expedition_run._kill(0)
	var expedition_save: Dictionary = game.Store.defaults()
	check(expedition_run.expedition_pending and not expedition_run.won and expedition_run.expedition_clears==1, "first expedition boss opens intermission")
	check(expedition_run.settle(expedition_save).is_empty(), "intermission cannot duplicate rewards")
	var carried_mass: int = expedition_run.mass
	var carried_score: int = expedition_run.score
	var carried_power: float = expedition_run.damage
	check(expedition_run.advance_expedition(0), "expedition continues into reactor")
	check(expedition_run.region==1 and expedition_run.mass==carried_mass and expedition_run.score==carried_score and expedition_run.weapon==3 and expedition_run.orbit_blades and expedition_run.damage==carried_power and expedition_run.form==1, "evolved arsenal and score carry between arenas")
	check(expedition_run.hp==70 and expedition_run.elapsed==0 and expedition_run.expedition_time==31 and not expedition_run.advance_expedition(0), "supply choice once and stage clock reset")
	expedition_run.actors.clear()
	expedition_run.add_actor(expedition_run.pos+Vector2(200,0),52,1000,2)
	expedition_run._kill(0)
	check(expedition_run.expedition_pending and not expedition_run.won and expedition_run.expedition_clears==2, "second boss opens harbor intermission")
	check(expedition_run.advance_expedition(1) and expedition_run.region==2 and expedition_run.map_size==Vector2(2400,1700), "third expedition sector expands map")
	expedition_run.actors.clear()
	expedition_run.add_actor(expedition_run.pos+Vector2(200,0),52,1450,2)
	expedition_run._kill(0)
	check(expedition_run.won and expedition_run.expedition_clears==3, "third boss completes expedition")
	var expedition_reward: Dictionary = expedition_run.settle(expedition_save)
	check(expedition_reward.chest and expedition_save.eater_expedition_wins==1 and expedition_run.settle(expedition_save).is_empty(), "expedition victory rewards settle once")
	expedition_run.start_expedition(136)
	expedition_run.actors.clear()
	expedition_run.add_actor(expedition_run.pos+Vector2(200,0),52,850,2)
	expedition_run._kill(0)
	check(expedition_run.extract_expedition() and not expedition_run.extract_expedition(), "early extraction allowed only once")
	check(expedition_run.settle(expedition_save).chest and expedition_save.eater_expedition_wins==1, "extraction banks loot but not campaign victory")
	game._open_eater()
	game.eater_view.region_picker.select(3)
	game.eater_view._start()
	game.eater_view.run.actors.clear()
	game.eater_view.run.add_actor(game.eater_view.run.pos+Vector2(200,0),52,850,2)
	game.eater_view.run._kill(0)
	game.eater_view._finish()
	check(game.eater_view.choice_box.visible and not game.eater_view.result_sent, "expedition intermission UI shows without reward settlement")
	check(game.eater_view.choice_box.get_parent()!=game.eater_view.choice_panel_col and not game.eater_view.choice_overlay.visible, "Between sectors the choices sit in the column, the extract button stays reachable")
	var hz_run = load("res://core/world_eater.gd").new()
	var hz_view = game.eater_view
	var hz_saved = hz_view.run
	hz_run.start(4800,5)
	hz_view.run = hz_run
	hz_run.vent_clock = 3.2
	var hz_hot: bool = hz_view._hazard_hot()
	hz_run.vent_clock = 1.0
	var hz_cold: bool = hz_view._hazard_hot()
	hz_run.pos = hz_run.vent_centers[0]
	var hz_near: bool = hz_view._hazard_near()
	hz_view.run = hz_saved
	check(hz_hot and not hz_cold and hz_near, "Laser grids and vents warn with a sound when they switch on nearby; rounds end with fanfare or power-down")
	game.eater_view._choose(1)
	check(game.eater_view.run.adventure and game.eater_view.run.adventure_row==1 and game.eater_view.run.region>=1 and game.eater_view.field.visible and game.eater_view.run.running, "Adventure UI advances into the chosen arena")
	game.eater_view._leave()
	var harbor_run = load("res://core/world_eater.gd").new()
	harbor_run.start(140,2)
	var harbor_trucks := 0
	var harbor_structures := 0
	for actor in harbor_run.actors:
		if actor.kind==6:
			harbor_trucks += 1
		elif actor.kind==3:
			harbor_structures += 1
	check(harbor_trucks==4 and harbor_structures==8 and harbor_run.map_size==Vector2(2400,1700), "harbor expands world with mobile cargo and eight structures")
	harbor_run.actors.clear()
	harbor_run.add_actor(Vector2(100,580),34,115,6,0)
	harbor_run.tick(0.05,Vector2.ZERO)
	check(harbor_run.actors[0].p.x>100.0, "cargo truck moves along lane")
	harbor_run._kill(0)
	check(harbor_run.cargo_destroyed==1 and harbor_run.contract_progress()==1 and harbor_run.mass==7, "cargo truck grants objective and loot")
	harbor_run.actors.clear()
	harbor_run.pos=Vector2(1200,850)
	harbor_run.add_actor(harbor_run.pos+Vector2(200,0),52,1450,2)
	harbor_run.boss_attack_cd=0.0
	harbor_run._boss_tick(harbor_run.actors[0],0.01)
	check(harbor_run.boss_pattern==5 and harbor_run.boss_warning>0, "harbor leviathan telegraphs shockwave ring")
	harbor_run._boss_tick(harbor_run.actors[0],1.0)
	check(harbor_run.hp==70, "shockwave damages player in ring")
	harbor_run.hp=100
	harbor_run.pos=harbor_run.boss_origin
	harbor_run.boss_warning=0.1
	harbor_run._boss_tick(harbor_run.actors[0],1.0)
	check(harbor_run.hp==100, "shockwave safe center is safe")
	harbor_run.start(141,0)
	check(harbor_run.map_size==Vector2(1800,1300) and harbor_run.cargo_destroyed==0, "harbor reset restores original map")
	check(game.eater_view.harbor_buildings.size()==3 and game.eater_view.harbor_art!=null and game.eater_view.cargo_art!=null, "five new harbor textures loaded")
	var atlas_skin = load("res://ui/world_eater_skin.gd")
	check(atlas_skin.art("button_blue")!=null, "generated blank button imported")
	check(atlas_skin.art("dash_icon")!=null and atlas_skin.art("pulse_icon")!=null and atlas_skin.art("overdrive_icon")!=null and atlas_skin.art("nav_home")!=null, "generated combat and navigation icons imported")
	check(game.eater_view.dash_button.icon!=null and game.eater_view.pulse_button.icon!=null and game.eater_view.overdrive_button.icon!=null, "new art assigned to actual combat buttons")
	check(game.eater_view.dash_button.get_theme_stylebox("normal") is StyleBoxFlat and game.eater_view.dash_button.get_theme_stylebox("pressed").border_width_bottom < game.eater_view.dash_button.get_theme_stylebox("normal").border_width_bottom, "slab button press states")
	check(game.eater_view.props.size()==12 and game.eater_view.reactor_props.size()==12 and game.eater_view.harbor_props.size()==12, "asset kit mapping preserves object IDs and fallbacks")
	check(atlas_skin.art("nonexistent_test_asset",game.eater_view.player_art)==game.eater_view.player_art, "missing optional art uses existing fallback")
	check(atlas_skin.art("player_mk1")==game.eater_view.player_art and atlas_skin.art("colossus")==game.eater_view.boss_art and atlas_skin.art("sentinel")==game.eater_view.reactor_art and atlas_skin.art("leviathan")==game.eater_view.harbor_art, "generated player and all three boss sprites assigned")
	check(atlas_skin.art("player_mk2")==game.eater_view.form_art[0] and atlas_skin.art("player_mk3")==game.eater_view.form_art[1] and atlas_skin.art("player_mk4")==game.eater_view.form_art[2], "generated evolution forms assigned")
	check(atlas_skin.art("truck")==game.eater_view.cargo_art, "generated cargo sprite assigned")
	var daily_today: int = game._day()
	game.data.daily_rush_day = daily_today-1
	game.data.eater_daily_day = daily_today-1
	check(game._daily_challenges_open(daily_today)==2, "daily challenges: both open on a new day")
	game.data.daily_rush_day = daily_today
	game.data.daily_rush_claimed = true
	game.data.eater_daily_day = daily_today
	check(game._daily_challenges_open(daily_today)==0, "daily challenges: none open after both played")
	game._open_daily_challenges()
	var copy_results := []
	var note_copy := func(result: int) -> void: copy_results.append(result)
	var copy_start := Time.get_ticks_msec()
	await game.Clip.copy("DE copy test","x.txt",note_copy)
	var copy_works := DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD) and DisplayServer.clipboard_get()=="DE copy test"
	check(copy_results==[game.Clip.COPIED if copy_works else game.Clip.FAILED] and Time.get_ticks_msec()-copy_start<3000, "copying answers exactly once and says what really happened")
	var language_before := TranslationServer.get_locale()
	TranslationServer.set_locale("en")
	# 1970-01-05 was a Monday (day 4).
	check(game._new_in(false,4*86400.0+3600.0)=="new in 23 h" and game._new_in(false,5*86400.0-600.0)=="new in 10 min" and game._new_in(false,5*86400.0-0.5)=="new in 1 min", "reset time: hours and minutes until the next day")
	check(game._new_in(true,4*86400.0)=="new in 7 days" and game._new_in(true,6*86400.0+3600.0)=="new in 5 days" and game._new_in(true,10*86400.0+7200.0)=="new in 22 h" and game._new_in(true,9*86400.0+3600.0)=="new in 47 h", "reset time: days until Monday, hours at the end")
	TranslationServer.set_locale(language_before)
	check(game.challenge_dialog.visible and game.daily_choice_buttons.size()==2, "daily challenges: one entry offers Daily Rush and Daily Endless")
	game._start_daily_challenge(1)
	check(not game.challenge_dialog.visible and game.eater_view.visible and game.eater_view.region_picker.selected==9, "daily challenges: Daily Endless opens World Eater on the daily seed")
	game._show_menu()
	var wave_run = load("res://core/world_eater.gd").new()
	wave_run.start(501,0)
	wave_run.actors.clear()
	wave_run.add_actor(wave_run.pos+Vector2(60,0),22.0,50.0,1,6)
	var bomber: Dictionary = wave_run.actors[0]
	var hp_before: float = wave_run.hp
	for i in range(80):
		wave_run._enemy_tick(bomber,1.0/60.0)
	check(bool(bomber.get("exploded",false)) and wave_run.hp<hp_before, "bomber: lights a fuse near the player and explodes")
	var kills_before: int = wave_run.kills
	wave_run._kill(0)
	check(wave_run.kills==kills_before, "bomber: self-detonation gives no kill credit")
	wave_run.actors.clear()
	wave_run.elapsed = 40.0
	wave_run.rng.seed = 7
	var swarm_found := false
	for i in range(200):
		wave_run.actors.clear()
		wave_run._spawn_enemy()
		if wave_run.actors.size()==3 and wave_run.actors.all(func(a): return int(a.art)==7):
			swarm_found = true
			break
	check(swarm_found, "swarm: spawns as a group of three")
	wave_run.actors.clear()
	wave_run.boss_spawned = false
	wave_run.carrier_spawned = false
	wave_run._carrier_tick()
	var carrier: Dictionary = wave_run.actors[0]
	var gap_before: float = wave_run.pos.distance_to(carrier.p)
	for i in range(30):
		wave_run._enemy_tick(carrier,1.0/60.0)
	check(int(carrier.art)==8 and wave_run.pos.distance_to(carrier.p)>gap_before, "carrier: one loot drone per run that flees")
	wave_run._carrier_tick()
	check(wave_run.actors.size()==1, "carrier: never more than one per run")
	var score_before: int = wave_run.score
	wave_run._kill(0)
	check(wave_run.carriers_caught==1 and wave_run.score>=score_before+700, "carrier: catching it pays out")
	wave_run.add_actor(wave_run.pos+Vector2(500,0),26.0,90.0,1,8)
	wave_run.actors[0].leave = wave_run.elapsed
	wave_run._enemy_tick(wave_run.actors[0],0.016)
	score_before = wave_run.score
	wave_run._kill(0)
	check(wave_run.score==score_before and wave_run.carriers_caught==1, "carrier: escaping gives nothing")
	wave_run.add_actor(wave_run.pos+Vector2(300,0),21.0,48.0,1,9)
	var runner: Dictionary = wave_run.actors[0]
	var start_gap: float = wave_run.pos.distance_to(runner.p)
	wave_run._enemy_tick(runner,0.016)
	for i in range(20):
		wave_run._enemy_tick(runner,0.016)
	check(float(runner.lunge)>0.0 and wave_run.pos.distance_to(runner.p)<start_gap-90.0, "runner: lunges toward the player")
	check(not wave_run.is_overlord_sector(false,2) and not wave_run.is_overlord_sector(true,0) and wave_run.is_overlord_sector(true,2) and wave_run.is_overlord_sector(true,5), "overlord: every third endless sector only")
	var lord_run = load("res://core/world_eater.gd").new()
	lord_run.start_endless(77)
	lord_run.endless_depth = 2
	lord_run.elapsed = lord_run.BOSS_TIME+0.1
	lord_run.tick(0.016,Vector2.ZERO)
	var lord_boss_hp := 0.0
	for a in lord_run.actors:
		if int(a.kind)==2:
			lord_boss_hp = float(a.max_hp)
	check(lord_run.overlord and lord_run.boss_max_health>0.0 and is_equal_approx(lord_boss_hp,lord_run.boss_max_health), "overlord: takes the boss slot with +25% health on the boss itself")
	check(game.eater_view.overlord_art!=null and game.eater_view.new_enemy_art.size()==4, "wave 1 art for overlord and four new enemies loaded")
	var music_node = game.music
	check(music_node!=null and music_node.is_in_group("music") and music_node.TRACKS.size()==3, "music: player with menu, battle and boss loops")
	for track_name in music_node.TRACKS:
		var track: AudioStreamOggVorbis = music_node.TRACKS[track_name]
		check(track!=null and track.get_length()>=19.0, "music: loop "+track_name+" loaded ("+str(snappedf(track.get_length(),0.1))+"s)")
	music_node.enabled = true
	music_node.current = ""
	music_node.play("battle")
	check(music_node.current=="battle" and music_node.players[music_node.active].stream==music_node.TRACKS["battle"], "music: switching track crossfades to the new loop")
	music_node.play("nonexistent")
	check(music_node.current=="battle", "music: unknown track is ignored")
	game._toggle_music(false)
	check(not game.data.music and not music_node.enabled and not music_node.players[0].playing and not music_node.players[1].playing, "music: setting off stops playback and is saved")
	game._toggle_music(true)
	check(game.data.music and music_node.current=="battle", "music: setting on resumes the current track")
	music_node.set_enabled(false)
	check(game.Store._read("user://__none__.json").is_empty() and game.Store.defaults().music==true, "music: default on for new and old saves")
	# Headless fonts are narrower than real ones, so check the cause directly:
	# OptionButtons sized to their longest item pushed the view 32 px past 640.
	check(not game.eater_view.region_picker.fit_to_longest_item and not game.eater_view.loadout_picker.fit_to_longest_item, "World Eater pickers do not grow to their longest item (no overflow on narrow phones)")
	var view_cards = game.eater_view
	view_cards._open_mode_sheet()
	check(view_cards.mode_sheet.visible and view_cards.mode_cards.size()==17, "Mode sheet opens with a card for all 17 modes")
	view_cards._pick_mode(8)
	check(view_cards.region_picker.selected==8 and not view_cards.mode_sheet.visible, "Picking a mode card selects it and closes the sheet")
	view_cards._pick_mode(0)
	var chain_run = load("res://core/world_eater.gd").new()
	chain_run.start(4242,0)
	chain_run.actors.clear()
	check(chain_run.prop_material(3)==chain_run.PropMaterial.EXPLOSIVE and chain_run.prop_material(8)==chain_run.PropMaterial.ELECTRIC and chain_run.prop_material(0)==chain_run.PropMaterial.PLAIN, "Props have materials by art type")
	for k in range(4):
		chain_run.add_actor(Vector2(300+k*70,300),15.0,15.0,0,3)
	chain_run.add_actor(Vector2(900,900),15.0,15.0,0,0)
	chain_run.actors[0].hp = 0.0
	chain_run.pos = Vector2(1500,1100)
	for f in range(10):
		chain_run.tick(0.05,Vector2.ZERO)
	check(chain_run.best_chain>=3 and chain_run.chains_triggered>=1, "A row of explosive props sets off a chain reaction (best %d)" % chain_run.best_chain)
	check(chain_run.actors.size()==1, "The far plain prop survives the chain")
	var arc_run = load("res://core/world_eater.gd").new()
	arc_run.start(4243,0)
	arc_run.actors.clear()
	arc_run.add_actor(Vector2(300,300),15.0,15.0,0,8)
	for k in range(5):
		arc_run.add_actor(Vector2(360+k*30,300),15.0,60.0,0,0)
	arc_run.pos = Vector2(1500,1100)
	arc_run.actors[0].hp = 0.0
	arc_run.tick(0.05,Vector2.ZERO)
	var arced := 0
	for prop in arc_run.actors:
		if float(prop.hp)<60.0: arced += 1
	check(arced==3, "A battery arcs into exactly three nearby props")
	var blitz_run = load("res://core/world_eater.gd").new()
	blitz_run.start(777,0)
	blitz_run.elapsed = 19.99
	blitz_run.tick(0.05,Vector2.ZERO)
	check(blitz_run.blitz_kind>=0 and blitz_run.blitz_left>0.0, "A blitz challenge starts after 20 s")
	blitz_run.blitz_kind = 0
	blitz_run.blitz_base = blitz_run.destroyed
	blitz_run.blitz_left = 10.0
	var blitz_score: int = blitz_run.score
	blitz_run.destroyed += 12
	blitz_run._blitz_tick(0.05)
	check(blitz_run.blitz_done==1 and blitz_run.blitz_kind==-1 and blitz_run.score>=blitz_score+400, "Completing a blitz pays a bonus and ends it")
	blitz_run.blitz_next = 0.0
	blitz_run._blitz_tick(0.05)
	blitz_run.blitz_kind = 3
	blitz_run.blitz_left = 5.0
	blitz_run.blitz_last_hp = blitz_run.hp
	blitz_run.hp -= 5.0
	blitz_run._blitz_tick(0.05)
	check(blitz_run.blitz_done==1 and blitz_run.blitz_kind==-1, "Taking damage fails a no-damage blitz without other penalty")
	var hunt = load("res://core/world_eater.gd").new()
	hunt.start_boss_hunt(99)
	check(hunt.boss_hunt and hunt.expedition and hunt.expedition_length==5, "Boss Hunt is a five-boss expedition")
	for f in range(140):
		if hunt.choosing:
			hunt.choose(0)
		hunt.tick(0.05,Vector2.ZERO)
	check(hunt.boss_spawned and hunt.blitz_kind==-1, "Boss Hunt opens into the boss after 6 s, without blitz goals")
	hunt.expedition_pending = true
	hunt.running = false
	hunt.hp = 80.0
	check(hunt.advance_expedition(0) and hunt.boss_hunt and hunt.region==1, "Boss Hunt carries over to the next arena")
	var hunt_save: Dictionary = load("res://core/progress_store.gd").defaults() if load("res://core/progress_store.gd").has_method("defaults") else {}
	check(hunt_save.is_empty() or hunt_save.has("eater_hunt_best"), "Save has Boss Hunt records")
	check(game.eater_view._selected_region(10)==-1, "Boss Hunt is not a single region")
	var CareerT = load("res://core/eater_career.gd")
	var danger_profile: Dictionary = CareerT.defaults()
	danger_profile.regions[0].wins = 1
	var danger_run = load("res://core/world_eater.gd").new()
	danger_run.start(55,0)
	check(danger_run.apply_expert(danger_profile) and not danger_run.apply_danger(1,danger_profile), "Hardcore stays locked without an Expert win")
	CareerT.record_region(danger_profile,0,{"won":true,"expert":true,"danger":0,"score":100})
	check(CareerT.danger_unlocked(danger_profile,0)==1, "An Expert win unlocks Hardcore")
	danger_run.start(56,0)
	danger_run.apply_expert(danger_profile)
	check(danger_run.apply_danger(1,danger_profile) and not danger_run.revive_available and not danger_run.apply_danger(2,danger_profile), "Hardcore disables revive; Nightmare still locked")
	CareerT.record_region(danger_profile,0,{"won":true,"expert":true,"danger":1,"score":100})
	check(CareerT.danger_unlocked(danger_profile,0)==2 and int(danger_profile.regions[0].hardcore_wins)==1, "A Hardcore win unlocks Nightmare")
	var old_career: Dictionary = CareerT.clean({"regions":[{"wins":2,"expert_wins":1}]})
	check(int(old_career.regions[0].hardcore_wins)==0 and CareerT.danger_unlocked(old_career,0)==1, "Old career saves gain danger fields safely")
	var nm = load("res://core/world_eater.gd").new()
	nm.start(57,0)
	nm.apply_expert(danger_profile)
	nm.apply_danger(2,danger_profile)
	nm.add_actor(Vector2(50,50),30.0,100.0,1,0)
	check(is_equal_approx(float(nm.actors[-1].max_hp),100.0*1.4*1.6), "Nightmare enemies are tougher than Expert")
	var amap: Array = load("res://core/world_eater.gd").build_adventure_map(31)
	var amap_ok: bool = amap.size()==4 and (amap[0] as Array).size()==1
	for r in range(1,amap.size()):
		var has_help := false
		for node in amap[r]:
			has_help = has_help or node.kind in ["rest","forge"]
			amap_ok = amap_ok and int(node.region)>=r and int(node.region)<=4
		amap_ok = amap_ok and has_help
	check(amap_ok, "Adventure map: 4 rows, rising regions, a rest or forge in every row")
	check(str(amap)==str(load("res://core/world_eater.gd").build_adventure_map(31)), "Adventure map is deterministic per seed")
	var adv = load("res://core/world_eater.gd").new()
	adv.start_adventure(31)
	check(adv.adventure and adv.expedition_length==4 and adv.adventure_options().size()>=2, "Adventure starts with at least two route choices")
	adv.expedition_pending = true
	adv.running = false
	adv.hp = 40.0
	var adv_pick: int = adv.adventure_options()[0]
	var adv_node: Dictionary = adv.adventure_map[1][adv_pick]
	check(adv.advance_expedition(0) and adv.adventure and adv.adventure_row==1 and adv.region==int(adv_node.region) and adv.adventure_col==adv_pick, "Choosing a route moves to that node and its arena")
	check(adv.stage()==1 and not adv.advance_expedition(0), "Cannot advance twice without clearing the boss")
	adv.expedition_pending = true
	adv.running = false
	adv.adventure_row = 2
	adv.adventure_col = 0
	var last_options: Array = adv.adventure_options()
	check(last_options.size()<=2 and not adv.advance_expedition(2), "A route choice outside the reachable nodes is refused")
	var HeroT = load("res://core/hero_progress.gd")
	var pity_hero: Dictionary = HeroT.defaults()
	pity_hero.chests = 60
	var tiers: Array = []
	for n in range(40):
		tiers.append(int(HeroT.open_chest(pity_hero,0,n%3).tier))
	check(tiers.slice(0,11).max()==0 and tiers[11]==2, "Twelfth unlucky chest is guaranteed Epic")
	check(tiers[23]==2 and tiers[39]==3, "Epic pity repeats; fortieth chest is guaranteed Legendary")
	var lucky: Dictionary = HeroT.defaults()
	lucky.chests = 2
	HeroT.open_chest(lucky,95,0)
	check(int(lucky.pity[0])==0 and int(lucky.pity[1])==1, "A natural Epic resets the Epic counter only")
	var old_hero: Dictionary = HeroT.clean({"xp":10,"pity":[999,-5]})
	check(old_hero.pity==[HeroT.PITY_EPIC,0] and HeroT.clean({"xp":1}).pity==[0,0], "Pity counters are sanitized; old saves start at zero")
	var core_save: Dictionary = load("res://core/progress_store.gd").defaults()
	core_save.coins = 100000
	core_save.hero.scrap = 500
	core_save.hero.crystals = 50
	core_save.hero.owned[0] = 15
	core_save.hero.ranks[HeroT.item_index(0,2)] = 5
	core_save.hero.owned[0] = 7
	check(not HeroT.can_forge(core_save,0,3), "Legendary forge needs boss cores")
	HeroT.add_cores(core_save.hero,3)
	check(HeroT.can_forge(core_save,0,3) and HeroT.forge(core_save,0,3) and int(core_save.hero.cores)==0, "Three boss cores forge a Legendary")
	var salvage_hero: Dictionary = HeroT.defaults()
	salvage_hero.owned[1] = 3
	salvage_hero.ranks[HeroT.item_index(1,1)] = 4
	salvage_hero.gear[1] = 0
	check(HeroT.salvage_value(salvage_hero,1,0)==0, "Equipped items cannot be salvaged")
	check(HeroT.salvage(salvage_hero,1,1)==32 and (int(salvage_hero.owned[1])&2)==0 and int(salvage_hero.scrap)==32, "Salvaging a Rare Lv4 returns 32 scrap and removes it")
	var core_run = load("res://core/world_eater.gd").new()
	core_run.start(5,0)
	core_run.won = true
	core_run.expert = true
	core_run.danger = 1
	check(core_run.boss_cores()==3, "Hardcore boss win pays 3 boss cores")
	check(HeroT.clean({"cores":-4}).cores==0 and HeroT.clean({}).cores==0, "Boss cores are sanitized; old saves start at zero")
	var hero_profile: Dictionary = CareerT.defaults()
	check(CareerT.kit_level(hero_profile,0)==1 and CareerT.level_threshold(2)==120, "Heroes start at level 1")
	CareerT.record(hero_profile,{"kit":0,"won":true,"hero_xp":400})
	check(CareerT.kit_level(hero_profile,0)==3 and int(hero_profile.kit_shards[0])==3, "Hero XP levels the played hero; a win gives 3 shards")
	hero_profile.kit_xp[0] = 10000000
	check(CareerT.kit_level(hero_profile,0)==CareerT.LEVEL_CAP, "Hero level is capped")
	hero_profile.kit_shards[0] = 4
	check(not CareerT.star_up(hero_profile,0), "Not enough shards for a star")
	hero_profile.kit_shards[0] = 17
	check(CareerT.star_up(hero_profile,0) and CareerT.star_up(hero_profile,0) and CareerT.kit_stars(hero_profile,0)==2 and int(hero_profile.kit_shards[0])==0, "Stars cost 5 then 12 shards")
	var powered = load("res://core/world_eater.gd").new()
	powered.start(9,0)
	var hero_base_damage: float = powered.damage
	powered.apply_loadout(0,hero_profile)
	check(is_equal_approx(powered.damage,hero_base_damage+0.5*19.0+4.0), "Hero level and stars add damage in a run")
	var daily_hero = load("res://core/world_eater.gd").new()
	daily_hero.start_endless(0,20000)
	var daily_hero_damage: float = daily_hero.damage
	daily_hero.apply_loadout(0,hero_profile)
	check(is_equal_approx(daily_hero.damage,daily_hero_damage), "Daily Endless ignores hero power")
	var veteran: Dictionary = CareerT.clean({"runs":10,"kit_runs":[10,0,0,0,0,0,0],"kit_wins":[4,0,0,0,0,0,0]})
	check(int(veteran.kit_xp[0])==1040 and int(veteran.kit_shards[0])==18 and int(veteran.kit_xp[1])==0, "Old saves get hero XP and shards credited from past runs once")
	check(int(CareerT.clean(veteran).kit_xp[0])==1040, "Credit is not applied twice")
	var old_profile: Dictionary = CareerT.clean({"runs":3,"kit_stars":[99]})
	check(int(old_profile.kit_stars[0])==CareerT.MAX_STARS and int(old_profile.kit_xp[0])==0, "Old careers gain hero fields; stars are capped")
	var ab_profile: Dictionary = CareerT.defaults()
	for k in range(7):
		ab_profile.kit_xp[k] = CareerT.level_threshold(10)
	ab_profile.runs = 99; ab_profile.elites = 99; ab_profile.stations = 99; ab_profile.bosses = 99; ab_profile.expeditions = 9; ab_profile.best_mass = 999
	var low_profile: Dictionary = CareerT.defaults()
	var ab = load("res://core/world_eater.gd").new()
	ab.start(70,0)
	ab.apply_loadout(0,low_profile)
	check(ab.ability==-1, "No ability below hero level 10")
	ab.start(71,0)
	ab.apply_loadout(0,ab_profile)
	ab.hp = 30.0
	var before_hit: float = ab.hp
	ab.hp -= 10.0
	ab._ability_guard(before_hit)
	check(ab.ability==0 and ab.second_wind_used and is_equal_approx(ab.hp,55.0), "Second Wind heals once below 25 HP")
	ab.hp = 10.0
	ab._ability_guard(12.0)
	check(is_equal_approx(ab.hp,10.0), "Second Wind triggers only once per run")
	ab.start(72,0)
	ab.apply_loadout(2,ab_profile)
	ab.hp = 80.0
	ab._ability_guard(100.0)
	check(is_equal_approx(ab.hp,83.0), "Iron Hide reduces damage by 15%")
	ab.start(73,0)
	ab.apply_loadout(6,ab_profile)
	ab.dash()
	ab.hp = 70.0
	ab._ability_guard(100.0)
	check(is_equal_approx(ab.hp,100.0), "Phase Shift blocks damage right after a dash")
	ab.start(74,0)
	ab.apply_loadout(1,ab_profile)
	ab.dash()
	check(ab.dash_cd<3.5*0.71, "Quickstep shortens the dash cooldown")
	var gear_hero: Dictionary = HeroT.defaults()
	gear_hero.owned = [16,16,16]
	gear_hero.gear = [4,4,4]
	for gslot in range(3):
		gear_hero.ranks[HeroT.item_index(gslot,4)] = 10
	var geared = load("res://core/world_eater.gd").new()
	geared.start(81,0)
	var plain_damage: float = geared.damage
	check(geared.apply_gear(gear_hero) and not geared.apply_gear(gear_hero), "Gear applies once per run")
	check(geared.damage>plain_damage+10.0 and geared.gear_guard>0.25 and geared.gear_guard<=0.32 and geared.coin_bonus>0.3, "Mythic gear adds damage, armor and coins in World Eater")
	var gear_shown: Dictionary = load("res://core/world_eater.gd").gear_effect(gear_hero)
	check(gear_shown.damage==roundi(100.0*(geared.damage-plain_damage)/18.0) and gear_shown.guard==roundi(100.0*geared.gear_guard) and gear_shown.coins==roundi(100.0*(geared.coin_bonus-0.06*float(geared.workshop_levels[3] if "workshop_levels" in geared else 0))), "Hero screen shows the real World Eater gear effect (%s)" % str(gear_shown))
	check(load("res://core/world_eater.gd").gear_effect(HeroT.defaults()).damage==0, "Hero screen shows no gear effect without gear")
	geared.hp = 70.0
	geared._ability_guard(100.0)
	check(geared.hp>70.0+30.0*0.1, "Armor reduces damage taken")
	var geared_daily = load("res://core/world_eater.gd").new()
	geared_daily.start_endless(0,20001)
	check(not geared_daily.apply_gear(gear_hero), "Daily Endless ignores gear")
	var carry_run = load("res://core/world_eater.gd").new()
	carry_run.start_adventure(5)
	carry_run.apply_gear(gear_hero)
	var carried_guard: float = carry_run.gear_guard
	carry_run.expedition_pending = true
	carry_run.running = false
	carry_run.advance_expedition(0)
	check(is_equal_approx(carry_run.gear_guard,carried_guard) and carry_run.coin_bonus>0.3, "Armor and coin bonus carry into the next stage")
	var sock_save: Dictionary = load("res://core/progress_store.gd").defaults()
	sock_save.coins = 20000
	sock_save.hero.scrap = 100
	check(not HeroT.socket_up(sock_save,0), "Socket needs a boss core")
	HeroT.add_cores(sock_save.hero,2)
	check(HeroT.socket_up(sock_save,0) and HeroT.socket_up(sock_save,0) and HeroT.socket_bonus(sock_save.hero,0)==1, "Two socket levels add +1 bonus")
	check(HeroT.socket_level(sock_save.hero,0)==2 and int(sock_save.hero.scrap)==100-30-45 and int(sock_save.hero.cores)==0 and int(sock_save.coins)==20000-4000-8000, "Socket costs coins, scrap and cores exactly")
	check(HeroT.socket_cost(sock_save.hero,0).cores==1 and HeroT.socket_cost({"sockets":[49,0,0]},0).cores==13 and HeroT.socket_cost({"sockets":[50,0,0]},0).is_empty(), "Socket cost rises and stops at 50")
	check(HeroT.clean({"sockets":[99,-1,"x"]}).sockets==[50,0,0] and HeroT.clean({}).sockets==[0,0,0], "Sockets are sanitized; old saves start at zero")
	var StoreT = load("res://core/progress_store.gd")
	var ach: Dictionary = StoreT.defaults()
	check(StoreT.CAREER_GOALS.size()==51 and StoreT.CAREER_COINS.size()==51 and StoreT.CAREER_CRYSTALS.size()==51 and StoreT.CAREER_SCRAP.size()==51 and StoreT.career_values(ach).size()==51 and game.CAREER_LABELS.size()==51, "51 career challenges with matching rewards and labels")
	CareerT.record(ach.eater_career,{"kit":0,"won":true,"best_chain":6,"blitz":5,"cores":30,"hero_xp":0})
	var ach_values: Array = StoreT.career_values(ach)
	check(ach_values[24]==6 and ach_values[27]==5 and ach_values[42]==30, "Chains, blitz and boss cores feed career challenges")
	check(StoreT.claim_career(ach,24) and StoreT.claim_career(ach,25) and not StoreT.claim_career(ach,26), "Chain ×4 and ×6 claimable, ×8 not yet")
	check(StoreT.clean_career_claimed(float(1<<50))==(1<<50), "Claimed mask keeps the new high bits")
	game.career_page = 0
	game._change_career_page(99)
	check(game.career_page==16 and game.career_next.disabled, "Career pages reach the last of 17 pages")
	game._change_career_page(-99)
	var LoginT = load("res://core/login_calendar.gd")
	var login_save: Dictionary = StoreT.defaults()
	var login_coins: int = login_save.coins
	check(not LoginT.claim(login_save,100).is_empty() and int(login_save.coins)==login_coins+2000, "Day 1 login pays 2000 coins")
	check(LoginT.claim(login_save,100).is_empty(), "Only one login claim per day")
	check(not LoginT.claim(login_save,130).is_empty() and int(login_save.login.step)==2 and int(login_save.hero.scrap)>=25, "A long break continues with day 2, no reset")
	for d in range(131,136):
		LoginT.claim(login_save,d)
	check(int(login_save.login.step)==0 and int(login_save.login.total)==7 and int(login_save.hero.cores)>=5, "After day 7 the calendar loops")
	check(LoginT.clean({"step":99,"last_day":"x"}).step==6 and LoginT.clean({}).last_day==-1 and StoreT.defaults().has("login"), "Login data is sanitized; old saves start fresh")
	game._open_login()
	check(game.login_dialog.visible and game.login_tiles.get_child_count()==7, "Login dialog shows seven days")
	var orphans_before: int = Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	game._refresh_login()
	await process_frame
	await process_frame
	check(int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))<=orphans_before, "Rebuilding the login page leaves no unused pictures behind")
	game.login_dialog.hide()
	var mut = load("res://core/world_eater.gd").new()
	mut.start_endless(42)
	check(mut.mutator==-1, "First endless sector has no mutator")
	mut.expedition_pending = true
	mut.running = false
	mut.advance_expedition(0)
	check(mut.mutator>=0 and mut.mutator<4, "Later endless sectors roll a mutator")
	var keg = load("res://core/world_eater.gd").new()
	keg.start(43,0)
	var plain_before := 0
	for a in keg.actors:
		plain_before += int(int(a.kind)==0 and int(a.art)==3)
	keg._apply_mutator(0)
	var kegs_after := 0
	for a in keg.actors:
		kegs_after += int(int(a.kind)==0 and int(a.art)==3)
	check(kegs_after>plain_before+5, "Powder Keg turns many props explosive (%d -> %d)" % [plain_before,kegs_after])
	keg._apply_mutator(2)
	keg.add_actor(Vector2(100,100),30.0,100.0,1,0)
	check(is_equal_approx(float(keg.actors[-1].max_hp),160.0) and is_equal_approx(float(keg.actors[-1].r),37.5), "Giants are bigger and tougher")
	var single = load("res://core/world_eater.gd").new()
	single.start(44,0)
	check(single.mutator==-1, "Single arenas have no mutator")
	var tip_view = game.eater_view
	tip_view.tips_seen = 0
	check(tip_view._tip(tip_view.TIP_CHAIN) and not tip_view._tip(tip_view.TIP_CHAIN) and tip_view.tips_seen==1, "A tip shows only once")
	check(int(game.data.tips_seen)==1, "Seen tips are written to the save")
	check(StoreT.defaults().tips_seen==0, "Fresh saves have no tips seen")
	var BuildT = load("res://core/build_info.gd")
	var presets := FileAccess.get_file_as_string("res://export_presets.cfg")
	check(presets.contains('version/name="%s"' % BuildT.VERSION) and presets.contains("version/code=%d" % BuildT.CODE), "Android preset version matches build info")
	game.eater_view.offer_double(500)
	check(not game.eater_view.double_button.visible, "No x2 ad offer while no ad provider is integrated")
	var surge_run = load("res://core/world_eater.gd").new()
	surge_run.start(4401)
	surge_run.actors.clear()
	surge_run.elapsed=24
	surge_run.event_type=2
	var surge_base: float = surge_run.damage
	surge_run._world_event(0.01)
	check(is_equal_approx(surge_run.damage,surge_base*1.5), "Power surge raises damage by half")
	surge_run._world_event(11.0)
	check(is_equal_approx(surge_run.damage,surge_base) and surge_run.event_surge==0.0, "Power surge damage returns to normal afterwards")
	var bounty_run = load("res://core/world_eater.gd").new()
	bounty_run.start(4402)
	bounty_run.actors.clear()
	bounty_run.elapsed=24
	bounty_run.event_type=3
	bounty_run._world_event(0.01)
	bounty_run.add_actor(bounty_run.pos+Vector2(300,0),20,1,1,0)
	var bounty_score: int = bounty_run.score
	bounty_run._kill(bounty_run.actors.size()-1)
	check(bounty_run.event_bounties==1 and bounty_run.score-bounty_score>=260, "Bounty event pays extra per enemy kill")
	var charge_run = load("res://core/world_eater.gd").new()
	charge_run.start(4501)
	charge_run.actors.clear()
	charge_run.add_actor(charge_run.pos+Vector2(200,0),52.0,1000.0,2,0)
	var charger: Dictionary = charge_run.actors[-1]
	charger.hp = 200.0
	charge_run.boss_phase = 3
	charge_run.boss_final_attacks = 2
	charge_run.boss_attack_cd = 0.0
	charge_run.boss_recover = 0.0
	charge_run.boss_warning = 0.0
	charge_run._boss_tick(charger,0.01)
	check(charge_run.boss_pattern==10 and charge_run.boss_warning>0, "Final phase boss telegraphs a charge")
	var charge_hp: float = charge_run.hp
	var charge_from: Vector2 = charger.p
	charge_run._boss_tick(charger,1.0)
	check(charge_run.hp<charge_hp and Vector2(charger.p).distance_to(charge_from)>200.0, "Boss charge moves the boss and hits a player in its path")
	var summon_run = load("res://core/world_eater.gd").new()
	summon_run.start(4502)
	summon_run.danger = 1
	summon_run.actors.clear()
	summon_run.add_actor(summon_run.pos+Vector2(200,0),52.0,1000.0,2,0)
	var summoner: Dictionary = summon_run.actors[-1]
	summoner.hp = 500.0
	summon_run.boss_phase = 2
	summon_run.boss_cycle = 3
	summon_run.boss_attack_cd = 0.0
	summon_run.boss_recover = 0.0
	summon_run.boss_warning = 0.0
	summon_run._boss_tick(summoner,0.01)
	summon_run._boss_tick(summoner,1.0)
	check(summon_run.boss_pattern==9 and summon_run.actors.size()==3, "Hardcore boss summons two escorts")
	var calm_run = load("res://core/world_eater.gd").new()
	calm_run.start(4503)
	calm_run.boss_phase = 2
	calm_run.boss_cycle = 3
	calm_run.actors.clear()
	calm_run.add_actor(calm_run.pos+Vector2(200,0),52.0,1000.0,2,0)
	calm_run.actors[-1].hp = 500.0
	calm_run.boss_attack_cd = 0.0
	calm_run._boss_tick(calm_run.actors[-1],0.01)
	check(calm_run.boss_pattern!=9, "Normal danger bosses never summon escorts")
	var frost_spawn = load("res://core/world_eater.gd").new()
	frost_spawn.start(4601,3)
	var frost_clear := true
	for vent_at in frost_spawn.vent_centers:
		if frost_spawn.pos.distance_to(vent_at)<frost_spawn.VENT_RADIUS+frost_spawn.radius+60.0:
			frost_clear = false
	check(frost_clear and frost_spawn.vent_centers.size()==5, "Frost run never starts on top of a vent")
	var hurt_expert = load("res://core/world_eater.gd").new()
	hurt_expert.start(4602)
	hurt_expert.expert = true
	hurt_expert.danger = 2
	hurt_expert.hp = 90.0
	hurt_expert._ability_guard(100.0)
	check(is_equal_approx(hurt_expert.hp,100.0-10.0*hurt_expert.DANGER_HURT[2]), "Nightmare scales incoming damage")
	var hurt_std = load("res://core/world_eater.gd").new()
	hurt_std.start(4603)
	hurt_std.hp = 90.0
	hurt_std._ability_guard(100.0)
	check(is_equal_approx(hurt_std.hp,90.0), "Standard runs take unscaled damage")
	var online_buttons: Array = game.menu_layer.find_children("*","Button",true,false).filter(func(node): return (node as Button).text=="ONLINE")
	check(game.BuildInfo.online_available() or online_buttons.is_empty(), "No ONLINE entry in the menu while no server exists")
	var vib_save: Dictionary = game.Store.defaults()
	check(vib_save.vibration==true, "Vibration is on by default")
	game._toggle_vibration(false)
	check(game.data.vibration==false and game.eater_view.haptics==false, "Vibration can be switched off")
	game._toggle_vibration(true)
	check(int(game.Store.defaults().ui_size)==0, "Interface size defaults to auto")
	check(is_equal_approx(game._ui_scale(2),1.25) and is_equal_approx(game._ui_scale(1),1.0) and is_equal_approx(game._ui_scale(0),1.0), "Interface size: large scales up, auto stays 1.0 off mobile")
	var ui_probe_path := "user://ui_size_probe.json"
	var ui_probe := FileAccess.open(ui_probe_path,FileAccess.WRITE)
	ui_probe.store_string(JSON.stringify({"version":game.Store.SAVE_VERSION,"coins":5,"ui_size":7}))
	ui_probe.close()
	check(int(game.Store._read(ui_probe_path).ui_size)==2, "Out-of-range interface size is clamped on load")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(ui_probe_path))
	var ui_before: int = int(game.data.get("ui_size",0))
	game._change_ui_size(2)
	await process_frame
	check(is_equal_approx(game.get_window().content_scale_factor,1.25) and int(game.data.ui_size)==2, "Choosing Large scales the interface")
	game._change_ui_size(ui_before)
	await process_frame
	check(is_equal_approx(game.get_window().content_scale_factor,1.0), "Back to auto restores the normal scale")
	game.menu_navigation_buttons[3].text = "ZERSTÖRER-PASS • 12"
	game.menu_navigation_buttons[3].size.x = 200
	game._fit_nav_text()
	var nav_font: Font = game.menu_navigation_buttons[3].get_theme_font("font")
	var nav_size: int = game.menu_navigation_buttons[3].get_theme_font_size("font_size")
	check(nav_size<22 and (nav_font.get_string_size("ZERSTÖRER-PASS • 12",HORIZONTAL_ALIGNMENT_LEFT,-1,nav_size).x<=200-80 or nav_size==15), "Long menu labels shrink instead of being cut off")
	game._refresh_menu_summary()
	game._change_language(1)
	check(game.settings_dialog.title.begins_with("Einstellungen"), "Settings title follows a language switch")
	check(game.version_label.text.ends_with("Keine Käufe"), "Menu footer follows a language switch")
	game._change_language(0)
	check(int(game.Store.defaults().music_volume)==80 and int(game.Store.defaults().sound_volume)==100, "Volume defaults: music 80, sound 100")
	var vol_path := "user://volume_probe.json"
	var vol_file := FileAccess.open(vol_path,FileAccess.WRITE)
	vol_file.store_string(JSON.stringify({"version":game.Store.SAVE_VERSION,"coins":5,"music_volume":250,"sound_volume":"loud"}))
	vol_file.close()
	var vol_loaded: Dictionary = game.Store._read(vol_path)
	check(int(vol_loaded.music_volume)==100 and int(vol_loaded.sound_volume)==100, "Broken volume values are clamped or reset on load")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(vol_path))
	var music_bus := AudioServer.get_bus_index("Music")
	var sfx_bus := AudioServer.get_bus_index("SFX")
	check(music_bus>0 and sfx_bus>0, "Music and SFX buses exist")
	var vol_before: int = int(game.data.sound_volume)
	game._change_volume(0.0,"sound_volume")
	check(AudioServer.is_bus_mute(sfx_bus) and int(game.data.sound_volume)==0, "Sound volume 0 mutes the SFX bus")
	game._change_volume(50.0,"sound_volume")
	check(not AudioServer.is_bus_mute(sfx_bus) and is_equal_approx(AudioServer.get_bus_volume_db(sfx_bus),linear_to_db(0.5)), "Sound volume 50 sets half level")
	game._change_volume(float(vol_before),"sound_volume")
	check(game.music.players.size()==0 or game.music.players[0].bus=="Music", "Music plays on the Music bus")
	game.eater_view.sound_on = true
	var dip_music: bool = game.music.enabled
	game.music.enabled = true
	check(game.eater_view.sfx.play("boss_down") and game.eater_view.sfx.voices["boss_down:0"].bus=="SFX" and not game.eater_view.sfx.play("boss_down"), "World Eater sounds play on the SFX bus, equal ones keep a short distance")
	check(AudioServer.get_bus_effect_count(sfx_bus)==1, "A limiter keeps many explosions clean")
	# Frame by frame, because a busy machine can draw a few very long frames.
	var deepest := 0.0
	for i in range(240):
		await process_frame
		deepest = minf(deepest,game.music.dip_db)
		if deepest<-5.0:
			break
	check(deepest<-5.0 and game.music.levels.size()==2, "The music steps back for a big moment")
	# Menu to battle within one fade: the battle music keeps playing.
	game.music.play("menu")
	game.music.play("boss")
	game.music.play("battle")
	await create_timer(1.1).timeout
	check(game.music.players[game.music.active].playing and game.music.levels[game.music.active]>-10.0 and not game.music.players[1-game.music.active].playing, "Two quick music changes end with the last track playing")
	for dip_player in game.music.players:
		dip_player.stop()
	game.music.enabled = dip_music
	game.eater_view.sound_on = false
	check(not game.eater_view.sfx.play("laser"), "Switched off means silent")
	game._open_rush()
	check(game.rush_view.sound_on==game.sound_enabled and game.rush_view.haptics==bool(game.data.vibration), "Rush takes the sound and vibration settings")
	game.rush_view._start()
	game.rush_view.sound_on = true
	var rush_tries := 0
	game.rush_view.sfx.last_played = ""
	while game.rush_view.sfx.last_played in ["","click"] and rush_tries<20 and game.rush_view.run.running:
		if game.rush_view.run.choosing:
			game.rush_view._choose(0)
		game.rush_view._tap(game.rush_view.run.target)
		rush_tries += 1
	check(not game.rush_view.sfx.last_played in ["","click"], "Rush hits play a sound on the SFX bus")
	game.rush_view._leave()
	game.last_buzz_ms = 0
	game._destroy(0)
	check(game.last_buzz_ms==10, "Classic block break requests a short vibration")
	# Unreadable save: the damaged file is kept once before a fresh save replaces it.
	var corrupt_store = game.Store
	var had_save: bool = FileAccess.file_exists(corrupt_store.PATH)
	var old_save: String = FileAccess.get_file_as_string(corrupt_store.PATH) if had_save else ""
	var had_corrupt: bool = FileAccess.file_exists(corrupt_store.CORRUPT)
	var old_corrupt: String = FileAccess.get_file_as_string(corrupt_store.CORRUPT) if had_corrupt else ""
	if had_corrupt:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(corrupt_store.CORRUPT))
	var broken := FileAccess.open(corrupt_store.PATH,FileAccess.WRITE)
	broken.store_string("{\"coins\": 12345, \"stage\": 7")
	broken.close()
	check(corrupt_store.save_state(corrupt_store.defaults()) and FileAccess.get_file_as_string(corrupt_store.CORRUPT).begins_with("{\"coins\": 12345"), "An unreadable save is kept as progress.corrupt.json before it is replaced")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(corrupt_store.CORRUPT))
	if had_corrupt:
		var restore_corrupt := FileAccess.open(corrupt_store.CORRUPT,FileAccess.WRITE)
		restore_corrupt.store_string(old_corrupt)
		restore_corrupt.close()
	if had_save:
		var restore_save := FileAccess.open(corrupt_store.PATH,FileAccess.WRITE)
		restore_save.store_string(old_save)
		restore_save.close()
	else:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(corrupt_store.PATH))
	game.eater_view.enter(0,0,false,"de")
	check(game.eater_view.pause_title.text=="PAUSE" and game.eater_view.pause_resume.text=="WEITER" and game.eater_view.pause_leave.text=="RUNDE VERLASSEN", "Pause menu is German for German players")
	game.eater_view.enter(0,0,false,"en")
	check(game.eater_view.pause_title.text=="PAUSED", "Pause menu switches back to English")
	game.eater_view.hide()
	# Double taps: every reward must pay exactly once, even if its button is pressed again before the screen refreshes.
	var tap_store = load("res://core/progress_store.gd")
	var tap_login = load("res://core/login_calendar.gd")
	var tap_day := 400
	var tap_wallet := func(d: Dictionary) -> String:
		return "%d/%d/%d/%d/%d/%d/%d" % [int(d.coins),int(d.hero.crystals),int(d.hero.scrap),int(d.hero.chests),int(d.hero.xp),int(d.hero.get("cores",0)),int(d.destroyer_pass.xp)]
	var tap_rich := func() -> Dictionary:
		var d: Dictionary = tap_store.defaults()
		d.daily_day = tap_day
		d.daily_counts = [999,999,999]
		tap_store.weekly_sync(d,tap_day)
		for i in range(d.weekly.counts.size()):
			d.weekly.counts[i] = 9999
		for key in ["runs","bosses","elites","stations","expeditions","best_mass","best_chain","blitz","cores_total"]:
			d.eater_career[key] = 99999
		for key in ["kit_runs","kit_wins","kit_xp","kit_stars"]:
			for k in range(d.eater_career[key].size()):
				d.eater_career[key][k] = 99999
		d.destroyer_pass.xp = 1000000
		return d
	var tap_data: Dictionary = tap_rich.call()
	var tap_before: String = tap_wallet.call(tap_data)
	check(not tap_store.weekly_claim(tap_data,0,tap_day).is_empty() and tap_wallet.call(tap_data)!=tap_before, "Double tap probe: weekly mission pays the first time")
	var tap_after: String = tap_wallet.call(tap_data)
	check(tap_store.weekly_claim(tap_data,0,tap_day).is_empty() and tap_wallet.call(tap_data)==tap_after, "Double tap: weekly mission pays only once")
	for i in range(1,tap_data.weekly.counts.size()):
		tap_store.weekly_claim(tap_data,i,tap_day)
	check(tap_store.weekly_bonus_claim(tap_data,tap_day), "Double tap probe: weekly bonus ready after all missions")
	tap_after = tap_wallet.call(tap_data)
	check(not tap_store.weekly_bonus_claim(tap_data,tap_day) and tap_wallet.call(tap_data)==tap_after, "Double tap: weekly bonus pays only once")
	check(not tap_login.claim(tap_data,tap_day).is_empty(), "Double tap probe: login reward pays the first time")
	tap_after = tap_wallet.call(tap_data)
	check(tap_login.claim(tap_data,tap_day).is_empty() and tap_wallet.call(tap_data)==tap_after, "Double tap: login reward pays only once per day")
	var tap_goal := -1
	var tap_values: Array[int] = tap_store.career_values(tap_data)
	for i in range(tap_values.size()):
		if tap_values[i]>=tap_store.CAREER_GOALS[i] and not tap_store.career_claimed(tap_data,i):
			tap_goal = i
			break
	check(tap_goal>=0 and tap_store.claim_career(tap_data,tap_goal), "Double tap probe: career goal pays the first time")
	tap_after = tap_wallet.call(tap_data)
	check(not tap_store.claim_career(tap_data,tap_goal) and tap_wallet.call(tap_data)==tap_after, "Double tap: career goal pays only once")
	check(tap_store.claim_kit_mastery(tap_data,0,0), "Double tap probe: kit mastery pays the first time")
	tap_after = tap_wallet.call(tap_data)
	check(not tap_store.claim_kit_mastery(tap_data,0,0) and tap_wallet.call(tap_data)==tap_after, "Double tap: kit mastery pays only once")
	check(not game.Pass.claim(tap_data,1).is_empty(), "Double tap probe: pass tier pays the first time")
	tap_after = tap_wallet.call(tap_data)
	check(game.Pass.claim(tap_data,1).is_empty() and tap_wallet.call(tap_data)==tap_after, "Double tap: pass tier pays only once")
	var tap_all: Dictionary = tap_rich.call()
	check(int(tap_store.claim_all_rewards(tap_all,tap_day).count)>3, "Double tap probe: reward center collects several rewards")
	tap_after = tap_wallet.call(tap_all)
	check(int(tap_store.claim_all_rewards(tap_all,tap_day).count)==0 and tap_wallet.call(tap_all)==tap_after, "Double tap: reward center pays only once")
	# Spending fuzz: 3000 random purchases/upgrades/forges on small random wallets never drive a currency negative.
	var fuzz_hero = load("res://core/hero_progress.gd")
	var fuzz_rng := RandomNumberGenerator.new()
	fuzz_rng.seed = 20261216
	var fuzz_bad := ""
	var fuzz_spent := 0
	for round_id in range(30):
		var fd: Dictionary = load("res://core/progress_store.gd").defaults()
		fd.coins = fuzz_rng.randi_range(0,60000)
		fd.hero.crystals = fuzz_rng.randi_range(0,30)
		fd.hero.scrap = fuzz_rng.randi_range(0,200)
		fd.hero.chests = fuzz_rng.randi_range(0,5)
		fd.hero.cores = fuzz_rng.randi_range(0,5)
		fd.hero.xp = fuzz_rng.randi_range(0,40000)
		for step_id in range(100):
			var before_total := int(fd.coins)+int(fd.hero.crystals)+int(fd.hero.scrap)
			var slot := fuzz_rng.randi_range(0,2)
			var tier := fuzz_rng.randi_range(0,4)
			match fuzz_rng.randi_range(0,7):
				0: fuzz_hero.buy_materials(fd,fuzz_rng.randi_range(0,2))
				1: fuzz_hero.socket_up(fd,slot)
				2: fuzz_hero.forge(fd,slot,tier)
				3: fuzz_hero.upgrade(fd,slot,tier)
				4: fuzz_hero.exchange_scrap(fd.hero)
				5: fuzz_hero.spend_talent(fd.hero,fuzz_rng.randi_range(0,2))
				6: fuzz_hero.salvage(fd.hero,slot,tier)
				7: fuzz_hero.open_chest(fd.hero,fuzz_rng.randi_range(0,99),slot)
			if int(fd.coins)+int(fd.hero.crystals)+int(fd.hero.scrap) < before_total:
				fuzz_spent += 1
			for pair in [["coins",int(fd.coins)],["crystals",int(fd.hero.crystals)],["scrap",int(fd.hero.scrap)],["chests",int(fd.hero.chests)],["cores",int(fd.hero.cores)]]:
				if pair[1] < 0 and fuzz_bad == "":
					fuzz_bad = "%s=%d in round %d step %d" % [pair[0],pair[1],round_id,step_id]
	check(fuzz_bad == "" and fuzz_spent > 100, "Spending fuzz: no currency ever goes negative (%s, %d spends)" % [fuzz_bad if fuzz_bad != "" else "ok", fuzz_spent])
	# Dungeon: five floors, relic choice after each floor, rising threat, extra scrap/crystal loot.
	var dg = load("res://core/world_eater.gd").new()
	dg.start_dungeon(4242)
	check(dg.dungeon and dg.expedition and dg.expedition_length==5 and dg.elite_next<=6.0, "Dungeon starts as a 5-floor run with an early elite")
	var dg_threats: Array[float] = []
	var dg_seen_relics := {}
	for dg_floor in range(5):
		dg.actors.clear()
		dg.hp = 90.0
		dg.add_actor(dg.pos+Vector2(200,0),52,900,2)
		dg._kill(0)
		if dg_floor<4:
			check(dg.expedition_pending and dg.relic_offer.size()==3, "Dungeon floor %d cleared: three relics offered" % (dg_floor+1))
			var dg_unique := {}
			for r in dg.relic_offer:
				dg_unique[r] = true
				check(r==7 or not dg.relics.has(r), "Dungeon never offers a relic you already own (%d)" % r)
			check(dg_unique.size()==3, "Dungeon relic offer has no duplicates")
			check(dg.settle(game.Store.defaults()).is_empty(), "Dungeon cannot be settled between floors")
			var dg_pick: int = dg.relic_offer[0]
			check(dg.advance_expedition(0) and dg.dungeon and dg.region==dg_floor+1, "Dungeon goes down to floor %d" % (dg_floor+2))
			check(dg_pick==7 or dg.relics.has(dg_pick), "Picked relic is kept for the rest of the run")
			dg_seen_relics[dg_pick] = true
			dg_threats.append(dg.threat)
	check(dg.won and not dg.expedition_pending, "Clearing floor 5 wins the dungeon")
	check(dg_threats[0]<dg_threats[1] and dg_threats[2]<dg_threats[3], "Each dungeon floor is more dangerous (%s)" % str(dg_threats))
	var dg_save: Dictionary = game.Store.defaults()
	var dg_reward: Dictionary = dg.settle(dg_save)
	var dg_loot: Dictionary = dg.dungeon_loot()
	check(int(dg_save.eater_dungeon_wins)==1 and int(dg_save.eater_dungeon_floors)==5 and int(dg_save.eater_dungeon_best)==dg.score, "Dungeon records best score, floors and wins")
	check(int(dg_save.eater_grand_wins)==0, "Dungeon does not count as a Grand Expedition")
	check(int(dg_reward.scrap)>=40+int(dg_loot.scrap) and int(dg_loot.scrap)>=90 and int(dg_reward.crystals)>=9+int(dg_loot.crystals), "Full dungeon pays extra scrap and crystals (%s)" % str(dg_loot))
	# Relic effects.
	var rl = load("res://core/world_eater.gd").new()
	rl.start_dungeon(7)
	rl.hp = 50.0
	rl._apply_relic(0)
	rl.add_actor(rl.pos+Vector2(300,0),20,10,1)
	rl._kill(rl.actors.size()-1)
	check(rl.hp>=53.0, "Vampire Fang heals on enemy kills")
	var rl_damage: float = rl.damage
	rl._apply_relic(1)
	check(is_equal_approx(rl.damage,rl_damage*1.35) and rl.hp>=30.0, "Glass Cannon: +35 % damage, never below 30 HP")
	rl._apply_relic(4)
	check(rl.gear_guard<=0.40 and rl.gear_guard>=0.10, "Guardian Plate adds protection, capped at 40 %")
	rl.hp = 20.0
	rl._apply_relic(7)
	check(rl.hp==100.0 and not rl.relics.has(7), "Phoenix Feather heals fully and can show up again")
	# Leaving after two floors keeps partial loot.
	var dx = load("res://core/world_eater.gd").new()
	dx.start_dungeon(99)
	for dx_floor in range(2):
		dx.actors.clear()
		dx.add_actor(dx.pos+Vector2(200,0),52,900,2)
		dx._kill(0)
		if dx_floor==0:
			dx.advance_expedition(1)
	check(dx.extract_expedition(), "Dungeon can be left between floors")
	var dx_save: Dictionary = game.Store.defaults()
	var dx_reward: Dictionary = dx.settle(dx_save)
	check(int(dx_reward.scrap)>=24 and int(dx_save.eater_dungeon_wins)==0 and int(dx_save.eater_dungeon_floors)==2, "Leaving the dungeon after 2 floors pays partial loot, no win")
	var dl = load("res://core/progress_store.gd")
	check(int(dl.defaults().eater_dungeon_best)==0, "New saves start with empty dungeon records")
	# Weekly boss: same boss for the whole week, 5x health, 120 s, three reward tiers once per week.
	var wk_rules = load("res://core/world_eater.gd")
	var wk = wk_rules.new()
	wk.start_weekly_boss(2930)
	check(wk.weekly_boss and wk.time_limit()==120.0 and wk.region==wk_rules.weekly_boss_region(2930), "Weekly boss: 120 s in this week's arena")
	var wk_guard := 0
	while not wk.boss_spawned and wk_guard<400:
		wk.hp = 100.0
		wk._step(0.05,Vector2.ZERO)
		wk_guard += 1
	check(wk.boss_spawned and wk.elapsed<=6.5, "Weekly boss arrives after about 6 s (%.1f s)" % wk.elapsed)
	var wk_normal = wk_rules.new()
	wk_normal.start(1,wk.region)
	check(wk.boss_max_health>=wk_normal.boss_base()*wk_rules.BOSS_VITALITY*wk_rules.WEEKLY_BOSS_HEALTH*0.99, "Weekly boss has far more health than an arena boss")
	var wk_full = wk_rules.new()
	for wk_n in range(5):
		wk_full.start_weekly_boss(2930+wk_n)
		wk_full.boss_spawned = true
		wk_full.won = true
		wk_full.boss_max_health = wk_full.boss_base()*wk_rules.BOSS_VITALITY*wk_rules.WEEKLY_BOSS_HEALTH
		check(wk_full.world_boss_points()>0 and wk_full.world_boss_points()<=50000, "A full weekly boss kill stays within the server cap")
	wk.boss_health = wk.boss_max_health*0.45
	wk.running = false
	var wk_save: Dictionary = load("res://core/progress_store.gd").defaults()
	var wk_coins_before := int(wk_save.coins)
	var wk_reward: Dictionary = wk.settle(wk_save)
	check(roundi(100.0*wk.weekly_fraction())==55 and wk_reward.weekly_tiers==[0,1] and int(wk_save.weekly_boss.tiers)==3 and int(wk_save.weekly_boss.week)==2930, "55% damage unlocks tiers 1 and 2")
	check(int(wk_save.coins)-wk_coins_before>=12000 and int(wk_reward.scrap)==45 and int(wk_reward.cores)==1, "Weekly boss tiers pay coins, scrap and a boss core")
	var wk2 = wk_rules.new()
	wk2.start_weekly_boss(2930)
	wk2.boss_spawned = true
	wk2.boss_max_health = 1000.0
	wk2.boss_health = 400.0
	wk2.running = false
	var wk2_reward: Dictionary = wk2.settle(wk_save)
	check(wk2_reward.weekly_tiers.is_empty() and int(wk2_reward.scrap)==0, "Same tiers do not pay twice in one week")
	var wk3 = wk_rules.new()
	wk3.start_weekly_boss(2930)
	wk3.boss_spawned = true
	wk3.boss_max_health = 1000.0
	wk3.won = true
	wk3.running = false
	var wk3_reward: Dictionary = wk3.settle(wk_save)
	check(wk3_reward.weekly_tiers==[2] and wk3_reward.chest and int(wk_save.weekly_boss.tiers)==7, "Killing the weekly boss unlocks the top tier with a chest")
	var wk4 = wk_rules.new()
	wk4.start_weekly_boss(2931)
	wk4.boss_spawned = true
	wk4.boss_max_health = 1000.0
	wk4.boss_health = 700.0
	wk4.running = false
	var wk4_reward: Dictionary = wk4.settle(wk_save)
	check(wk4_reward.weekly_tiers==[0] and int(wk_save.weekly_boss.week)==2931 and int(wk_save.weekly_boss.tiers)==1, "A new week starts fresh rewards")
	check(wk_rules.weekly_boss_region(2930)!=wk_rules.weekly_boss_region(2931), "The weekly boss changes every week")
	var wk_dead = wk_rules.new()
	wk_dead.start_weekly_boss(2932)
	wk_dead.running = false
	check(wk_dead.settle(load("res://core/progress_store.gd").defaults()).weekly_tiers.is_empty(), "Dying before the boss arrives pays no tier")
	var wk_clean: Dictionary = wk_rules.weekly_boss_clean({"week":"x","best":-5,"tiers":255})
	check(int(wk_clean.week)==-1 and int(wk_clean.best)==0 and int(wk_clean.tiers)==7, "Damaged weekly boss save data is cleaned")
	# Main menu: one clear next goal that leads to the right screen.
	var goal_save: Dictionary = game.data.duplicate(true)
	game.data = game.Store.defaults()
	check(String(game._next_goal(3)[0])=="rewards", "Next goal: ready rewards come first")
	game.data.hero.chests = 2
	check(String(game._next_goal(0)[0])=="hero", "Next goal: unopened chests")
	game.data.hero.chests = 0
	game.data.eater_wins = 1
	game.data.unlocks_seen = game.Store.SEEN_FEATURES.duplicate()
	check(String(game._next_goal(0)[0])=="play" and String(game._next_goal(0)[1]).length()>10, "Next goal: after the first win, the next unlock (never a locked mode)")
	game.data.eater_wins = 4
	check(String(game._next_goal(0)[0])=="weekly", "Next goal: weekly boss once it is open")
	game.data.weekly_boss = {"week":game.Store.week_for_day(game._day()),"best":1,"tiers":7}
	check(String(game._next_goal(0)[0])=="dungeon", "Next goal: dungeon once the weekly boss is done")
	game.data.eater_dungeon_wins = 1
	check(String(game._next_goal(0)[0])=="skills", "Next goal: a new skill is close")
	game.data.hero.xp = 50*99*99
	game.data.hero.talents = [5,5,5]
	game.data.login.last_day = game._day()
	# A strong hero gets the hardest open stage that suits the combat power.
	game.data.arena_levels = game.ArenaLevels.clean({"0":{"open":2,"stars":[3]},"1":{"open":6,"stars":[3,3,3,3,3]},"11":{"open":10,"stars":[3,3,3,3,3,3,3,3,3]}})
	var goal_power: int = game.Power.total(game.data)
	var goal_stage: Array = game._stage_goal()
	check(goal_power>=1800 and goal_power<3750 and goal_stage==[1,6] and String(game._next_goal(0)[0])=="stage:1" and String(game._next_goal(0)[1]).contains("6"), "Next goal: the hardest open stage within reach")
	game.data.hero.xp = 0
	game.data.hero.talents = [0,0,0]
	check(game._stage_goal()[1]==1, "Next goal: a weaker hero gets an easy stage")
	game.data.hero.xp = 50*99*99
	game.data.hero.talents = [5,5,5]
	game.data.weekly_boss.tiers = 3
	check((String(game._next_goal(0)[0])=="weekly")==(goal_power>=game.WEEKLY_KILL_POWER), "Next goal: the last weekly reward is only suggested to strong heroes")
	game.data.weekly_boss.tiers = 7
	for goal_row in range(game.ArenaLevels.ROWS):
		var goal_full: Array = []
		goal_full.resize(game.ArenaLevels.last(goal_row))
		goal_full.fill(1)
		game.data.arena_levels[str(goal_row)] = {"open":game.ArenaLevels.last(goal_row),"stars":goal_full}
	check(String(game._next_goal(0)[0])=="play", "Next goal: beat your best when everything is done")
	game.data.hero.owned = [1,0,0]
	game.data.hero.gear = [0,-1,-1]
	game.data.hero.ranks[0] = 1
	game.data.hero.scrap = 500
	game.data.coins = 100000
	check(String(game._next_goal(0)[0])=="hero" and String(game._next_goal(0)[1]).length()>5, "Next goal: affordable gear upgrade")
	game.data.hero.scrap = 0
	game.data.eater_career.runs = 1
	check(String(game._next_goal(0)[0])=="workshop", "Next goal: affordable workshop upgrade")
	game.data.hero.talents = [0,0,0]
	check(String(game._next_goal(0)[0])=="talents", "Next goal: unspent talent points")
	game.data = goal_save
	game._refresh_menu_summary()
	var nav_names: Array[String] = []
	for b in game.menu_navigation_buttons:
		nav_names.append(b.text)
	check(not " ".join(nav_names).contains("MISSION"), "Missions live in the reward center, not as a separate menu button")
	# Saves from before the dungeon / weekly boss update load with empty new records and keep everything else.
	var old_store = load("res://core/progress_store.gd")
	var old_had: bool = FileAccess.file_exists(old_store.PATH)
	var old_text: String = FileAccess.get_file_as_string(old_store.PATH) if old_had else ""
	var old_backup_had: bool = FileAccess.file_exists(old_store.BACKUP)
	var old_backup_text: String = FileAccess.get_file_as_string(old_store.BACKUP) if old_backup_had else ""
	var legacy_save: Dictionary = old_store.defaults()
	legacy_save.coins = 123456
	legacy_save.eater_wins = 9
	legacy_save.hero.scrap = 77
	for new_key in ["weekly_boss","eater_dungeon_best","eater_dungeon_wins","eater_dungeon_floors","ui_size","music_volume","sound_volume"]:
		legacy_save.erase(new_key)
	var legacy_file := FileAccess.open(old_store.PATH,FileAccess.WRITE)
	legacy_file.store_string(JSON.stringify(legacy_save))
	legacy_file.close()
	var loaded_legacy: Dictionary = old_store.load_state()
	check(int(loaded_legacy.coins)==123456 and int(loaded_legacy.eater_wins)==9 and int(loaded_legacy.hero.scrap)==77, "Old save keeps coins, wins and scrap after the update")
	check(int(loaded_legacy.weekly_boss.week)==-1 and int(loaded_legacy.weekly_boss.tiers)==0 and int(loaded_legacy.eater_dungeon_floors)==0, "Old save gets empty dungeon and weekly boss records")
	check(old_store.save_state(loaded_legacy) and int(old_store.load_state().coins)==123456, "Updated old save saves and loads again")
	if old_had:
		var restore_file := FileAccess.open(old_store.PATH,FileAccess.WRITE)
		restore_file.store_string(old_text)
		restore_file.close()
	else:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(old_store.PATH))
	if old_backup_had:
		var restore_backup := FileAccess.open(old_store.BACKUP,FileAccess.WRITE)
		restore_backup.store_string(old_backup_text)
		restore_backup.close()
	elif FileAccess.file_exists(old_store.BACKUP):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(old_store.BACKUP))
	# Progressive unlocks: a new player sees PLAY and one arena; wins open more; old progress is never locked away.
	var ul = load("res://core/unlocks.gd")
	var ul_new: Dictionary = load("res://core/progress_store.gd").defaults()
	check(ul.mode_unlocked(ul_new,0) and not ul.mode_unlocked(ul_new,1) and not ul.mode_unlocked(ul_new,11) and not ul.mode_unlocked(ul_new,12), "New player: only the Scrapyard is open")
	check(not ul.feature_unlocked(ul_new,"shop") and not ul.feature_unlocked(ul_new,"minigames") and not ul.feature_unlocked(ul_new,"hero"), "New player: shop, hero and mini-games come later")
	ul_new.eater_career.runs = 1
	check(ul.feature_unlocked(ul_new,"hero") and ul.feature_unlocked(ul_new,"rewards") and not ul.feature_unlocked(ul_new,"shop"), "After the first run: hero and rewards")
	ul_new.eater_wins = 1
	check(ul.mode_unlocked(ul_new,1) and ul.feature_unlocked(ul_new,"shop") and not ul.mode_unlocked(ul_new,11), "First win: Reactor Complex and the shop open")
	ul_new.eater_wins = 4
	check(ul.mode_unlocked(ul_new,11) and ul.mode_unlocked(ul_new,12) and not ul.mode_unlocked(ul_new,10), "Four wins: Dungeon and Weekly Boss open, Boss Hunt still locked")
	ul_new.eater_wins = 5
	var ul_all := true
	for ul_mode in ul.MODE_WINS.keys():
		ul_all = ul_all and ul.mode_unlocked(ul_new,ul_mode)
	check(ul_all, "Five wins open every World Eater mode")
	var ul_old: Dictionary = load("res://core/progress_store.gd").defaults()
	ul_old.stage = 40
	ul_old.survival_best = 5000
	ul_old.collection = {"3":2}
	check(ul.feature_unlocked(ul_old,"minigames") and ul.mode_unlocked(ul_old,7) and ul.feature_unlocked(ul_old,"collection"), "Old saves keep access to everything they already played")
	var ul_a: Dictionary = load("res://core/progress_store.gd").defaults()
	var ul_before: Array[String] = ul.open_ids(ul_a)
	ul_a.eater_wins = 2
	ul_a.eater_career.runs = 2
	var ul_new_ids: Array[String] = []
	for ul_id in ul.open_ids(ul_a):
		if not ul_before.has(ul_id):
			ul_new_ids.append(ul_id)
	check(ul_new_ids.has("mode:2") and ul_new_ids.has("feature:minigames") and ul.display_name("mode:2")=="Cargo Harbor", "Newly opened modes and features are announced by name")
	# Menu: a brand-new save shows PLAY, the goal and settings only.
	var ul_menu_save: Dictionary = game.data.duplicate(true)
	game.data = load("res://core/progress_store.gd").defaults()
	game._refresh_menu_summary()
	var ul_visible_nav := 0
	for b in game.menu_navigation_buttons:
		ul_visible_nav += int(b.visible)
	check(ul_visible_nav==0 and game.settings_icon_button.visible and not game.reward_button.visible and not game.menu_wallet.visible and game.next_goal_button.text.length()>5, "New player menu: PLAY, next goal and settings only")
	game.data.eater_wins = 3
	game.data.eater_career.runs = 3
	game._refresh_menu_summary()
	ul_visible_nav = 0
	for b in game.menu_navigation_buttons:
		ul_visible_nav += int(b.visible)
	check(ul_visible_nav==6 and game.menu_navigation_buttons[5].visible and game.reward_button.visible, "After a few wins the full menu is there")
	game._open_minigames()
	check(game.minigames_dialog.visible and game.menu_modes.is_visible_in_tree() and not game.menu_modes.get_child(0).visible and game.daily_rush_button.is_visible_in_tree(), "Minigames page holds the side games and their challenges")
	game.minigames_dialog.hide()
	check(not game.menu_modes.is_visible_in_tree() and not game.daily_rush_button.is_visible_in_tree(), "Side games are off the main menu")
	game.data = ul_menu_save
	game._refresh_menu_summary()
	# World Eater: locked modes are greyed out in the mode sheet.
	var ul_view = game.eater_view
	var ul_progress_before: Dictionary = ul_view.progress
	ul_view.progress = load("res://core/progress_store.gd").defaults()
	ul_view._open_mode_sheet()
	check(not ul_view.mode_cards[0][0].disabled and ul_view.mode_cards[11][0].disabled and String(ul_view.mode_cards[11][3].text).contains("4"), "Mode sheet: Dungeon is locked with its requirement shown")
	ul_view._close_mode_sheet()
	ul_view.progress = ul_progress_before
	# World Eater fills every play mission: arenas count as stages, Overdrives as specials.
	var mission_save: Dictionary = game.Store.defaults()
	game.Store.record_eater_missions(mission_save,42,12,true,2,5)
	check(mission_save.daily_counts==[12,2,3] and mission_save.weekly.counts[1]==2 and mission_save.weekly.counts[2]==5 and mission_save.weekly.counts[4]==1,"world eater arenas and overdrives count for missions")
	game.Store.record_eater_missions(mission_save,42,0,false,-4,-9)
	check(mission_save.daily_counts==[12,2,3] and mission_save.weekly.counts[1]==2,"negative mission amounts ignored")
	game.Store.record_eater_missions(mission_save,42,0,false,999,999)
	check(mission_save.weekly.counts[1]==15 and mission_save.weekly.counts[2]==20 and mission_save.daily_counts==[12,3,3],"mission amounts capped")
	# Three different missions every day, all of them possible from the first run on.
	var dm = game.Store.Daily
	var dm_ok: bool = dm.COINS.size()==3 and dm.CRYSTALS.size()==3 and dm.SCRAP.size()==3
	var dm_german: Dictionary = load("res://ui/localization.gd").GERMAN
	for dm_day in range(14):
		var dm_kinds: Array = range(3).map(func(i: int) -> String: return dm.kind(dm_day,i))
		dm_ok = dm_ok and dm.today(dm_day).size()==3 and dm_kinds[0]!=dm_kinds[1] and dm_kinds[1]!=dm_kinds[2] and dm_kinds[0]!=dm_kinds[2] and dm.today(dm_day)!=dm.today(dm_day+1)
		for i in range(3):
			dm_ok = dm_ok and dm.goal(dm_day,i)>0 and dm_german.has(dm.KINDS[dm_kinds[i]].label) and game.AtlasSkin.art(dm.KINDS[dm_kinds[i]].art)!=null
			# Every kind really arrives from a settled World Eater run.
			var dm_run: Dictionary = game._daily_summary(game.EaterRules.new(),{})
			dm_ok = dm_ok and (dm_run.has(dm_kinds[i]) or dm_kinds[i] in ["smash","stages","specials"])
	check(dm_ok, "daily missions: seven sets take turns, every kind has a text, a picture and a counter")
	var dm_save: Dictionary = game.Store.defaults()
	game.Store.record_eater_missions(dm_save,45,0,false,0,2,{"chain":5})
	game.Store.record_eater_missions(dm_save,45,0,false,0,2,{"chain":6})
	check(dm.kind(45,0)=="chain" and dm_save.daily_counts==[6,0,4] and not game.Store.daily_done(dm_save,0), "daily chain mission keeps the best run and does not add up")
	game.Store.record_eater_missions(dm_save,45,0,true,3,9,{"chain":20})
	check(dm_save.daily_counts==dm.goals(45) and game.Store.daily_available(dm_save,45)==3, "daily missions stop at their goals and wait to be claimed")
	var dm_loaded: Dictionary = game.checked_save(dm_save)
	check(dm_loaded.daily_counts==dm.goals(45), "daily mission progress survives saving")
	dm_save.daily_counts = [1e18,-5,"x"]
	check(game.checked_save(dm_save).daily_counts==[8,0,0], "damaged mission counters are cleaned")
	# Rewards outside of runs are worth as much later on as on the first day.
	var dm_levels: Dictionary = {}
	check(game.ArenaLevels.growth(dm_levels)==1.0 and game.ArenaLevels.growth({"0":{"open":5,"stars":[1,1,0,0]},"7":{"open":9,"stars":[3,3,3,3,3,3,3,3]}})==game.ArenaLevels.reward_factor(2) and game.ArenaLevels.growth(null)==1.0 and game.ArenaLevels.growth({"0":7,"1":{"stars":3}})==1.0, "mission coins grow with the best arena stage won, damaged data counts as none")
	var dm_stars: Array = []
	dm_stars.resize(20)
	dm_stars.fill(1)
	var dm_rich: Dictionary = game.Store.defaults()
	dm_rich.arena_levels = game.ArenaLevels.clean({"3":{"open":21,"stars":dm_stars}})
	game.Store.daily_sync(dm_rich,42)
	dm_rich.daily_counts = dm.goals(42)
	var dm_shown: Array = range(3).map(func(i: int) -> Dictionary: return game.Store.daily_reward(dm_rich,i))
	var dm_paid := int(game.Store.daily_claim(dm_rich,0,42))+int(game.Store.daily_claim(dm_rich,1,42))+int(game.Store.daily_claim(dm_rich,2,42))
	check(dm_shown[0].coins==3300 and dm_paid==dm_shown[0].coins+dm_shown[1].coins+dm_shown[2].coins and int(dm_rich.coins)==dm_paid and int(dm_rich.hero.crystals)==1 and int(dm_rich.hero.scrap)==10, "daily missions pay exactly what the card shows, three times as much at stage 20")
	check(game.Store.weekly_coins(dm_rich,0)==8200 and game.Store.weekly_bonus_coins(dm_rich)==32800 and game.WeeklyEvent.tier_coins(dm_rich,0)==13100 and load("res://core/login_calendar.gd").reward_for(dm_rich,0).coins==6600 and load("res://core/login_calendar.gd").REWARDS[0].coins==2000, "weekly missions, event and login bonus grow the same way")
	# The menu points at the mission that is closest to done; with all done the stage goal is back.
	var dm_data_before: Dictionary = game.data
	game.data = dm_rich
	game.data.hero.xp = 100
	game.data.eater_wins = 60
	game.Store.daily_sync(game.data,game._day())
	game.data.daily_counts = [0,1,0]
	check(game._open_mission()==1, "the mission with the most progress is the goal of the day")
	game.data.daily_counts = dm.goals(game._day())
	check(game._open_mission()==-1, "finished missions are no goal any more")
	game._open_daily()
	check(game.daily_rows.get_child(0).find_children("*","Label",true,false).any(func(l: Label) -> bool: return l.text==game._daily_label(0)), "mission page names today's mission")
	game.daily_dialog.hide()
	game.data = dm_data_before
	var overdrive_run = load("res://core/world_eater.gd").new()
	overdrive_run.start(901)
	overdrive_run.energy = 100
	check(overdrive_run.activate_overdrive() and overdrive_run.overdrives_used==1,"overdrive use counted")
	overdrive_run.start(902)
	check(overdrive_run.overdrives_used==0,"overdrive count resets per run")
	var page_backup: Dictionary = game.data.duplicate(true)
	game.data.weekly = game.Store.clean_weekly({"week":game.Store.week_for_day(game._day()),"counts":[0,0,0,0,5,0],"claimed":[false,false,false,false,false,false]})
	check(game._first_ready_weekly_page()==1,"weekly opens on the claimable page")
	game.data.weekly.counts[4] = 0
	check(game._first_ready_weekly_page()==0,"weekly opens on first page otherwise")
	game.data = game.Store.defaults()
	check(game._first_career_page()==2,"career opens on world eater page")
	game.data = page_backup
	# Windows stand out: dark backdrop while one is open, red close circle, bright close button.
	for dim_window in game.styled_dialogs:
		dim_window.hide()
	game._open_settings()
	check(game.dialog_dim!=null and game.dialog_dim.visible, "Backdrop dims the game while a window is open")
	check(game.settings_dialog.get_theme_icon("close")==game._close_icon() and game._close_icon().get_width()==40, "Windows use the large close circle")
	game.settings_dialog.hide()
	check(not game.dialog_dim.visible, "Backdrop disappears when the window closes")
	# Shop explains every disabled button instead of leaving it grey.
	var shop_backup: Dictionary = game.data.duplicate(true)
	game.data = game.Store.defaults()
	game.data.coins = 3000
	var offer_cheap: PanelContainer = game._material_offer_card(0)
	var offer_big: PanelContainer = game._material_offer_card(2)
	check(offer_cheap.find_children("*","Button",true,false)[0].text==game.tr("BUY"), "Affordable offer shows BUY")
	check(offer_big.find_children("*","Button",true,false)[0].text.contains("15"), "Unaffordable offer names the missing coins")
	offer_cheap.free()
	offer_big.free()
	check(game._cost_text({"coins":1500,"scrap":10,"crystals":0})==game.tr("%s coins") % game._short_number(1500)+" • "+game.tr("%d scrap") % 10, "Costs skip zero entries")
	check(game._forge_block_reason(0,2)==game.tr("First get %s") % game.tr(game.Hero.RARITY[1]), "Forge names the missing previous item")
	game.data = shop_backup
	# Every non-ASCII character in game code must exist in both bundled fonts: phones and the
	# browser have no system fallback, a missing glyph shows as an empty box.
	var glyph_fonts := [load("res://ui/fonts/Nunito.ttf"),load("res://ui/fonts/LilitaOne-Regular.ttf")]
	var glyph_missing: Array[String] = []
	for glyph_dir in ["res://game","res://ui","res://core","res://"]:
		for glyph_file in DirAccess.get_files_at(glyph_dir):
			if not glyph_file.ends_with(".gd"):
				continue
			var glyph_path: String = glyph_dir.path_join(glyph_file)
			for glyph_line in FileAccess.get_file_as_string(glyph_path).split("\n"):
				if glyph_line.strip_edges().begins_with("#"):
					continue
				for glyph_i in range(glyph_line.length()):
					var glyph_code := glyph_line.unicode_at(glyph_i)
					if glyph_code>127:
						for glyph_font in glyph_fonts:
							if not glyph_font.has_char(glyph_code):
								glyph_missing.append("%s %s" % [glyph_file,String.chr(glyph_code)])
								break
	check(glyph_missing.is_empty(), "All UI characters exist in the bundled fonts %s" % str(glyph_missing.slice(0,5)))
	# PLAY shows the mode cards (dungeon, weekly boss...) once the player has a win.
	var play_backup: Dictionary = game.data.duplicate(true)
	game.data = game.Store.defaults()
	game._play_pressed()
	check(game.eater_view.visible and (game.eater_view.mode_sheet==null or not game.eater_view.mode_sheet.visible), "New player PLAY goes straight to the Scrapyard")
	game.eater_view._leave()
	game.data.eater_wins = 2
	game.data.eater_career.runs = 3
	game._play_pressed()
	check(game.eater_view.mode_sheet!=null and game.eater_view.mode_sheet.visible and game.eater_view.mode_cards.has(11) and game.eater_view.mode_cards.has(12), "PLAY shows all modes incl. dungeon and weekly boss")
	game.eater_view._close_mode_sheet()
	game.eater_view._leave()
	game.data = play_backup
	game._show_menu()
	check(not game.menu_modes.get_child(3).visible and game.menu_modes.get_child(1).visible and game.menu_modes.get_child(2).visible, "Boss Rush is off the minigames page")
	var bosshunt_week: Dictionary = game.Store.defaults()
	game.Store.weekly_record(bosshunt_week,5,game._day())
	check(bosshunt_week.weekly.counts[5]==1, "Boss Hunt/Dungeon wins fill the former Boss Rush mission")
	# Records: career page as labelled cards, arena pages as text.
	game._open_records()
	game.records_tabs.select(0)
	game._refresh_records(0)
	check(game.records_cards.visible and game.records_cards.get_child_count()==5 and not game.records_text.visible, "Career records shown as five cards")
	game._refresh_records(1)
	check(not game.records_cards.visible and game.records_text.visible and game.records_text.text.length()>20, "Arena records stay a short text page")
	game.records_dialog.hide()
	# The result card says why a run ended and what to try next.
	var reason_view = game.eater_view
	reason_view.run.start(5)
	reason_view.run.hp = 0.0
	check(reason_view._result_reason().length()>10 and reason_view._result_reason()!=(func(): reason_view.run.hp=50.0; reason_view.run.boss_spawned=false; return reason_view._result_reason()).call(), "Result reason differs for destroyed and time-up runs")
	reason_view.run.won = true
	check(reason_view._result_reason().length()>10, "Win shows a next step")
	reason_view.run.won = false
	reason_view.run.cancel()
	# Defense (tower defense): core, pads, waves, parts, turrets, settle and save.
	var td_rules = load("res://core/world_eater.gd")
	var td = td_rules.new()
	td.start_defense(77)
	var td_props := 0
	for a in td.actors:
		if int(a.kind)==0:
			td_props += 1
	check(td.defense and td.defense_pads.size()==4 and td.stations.is_empty() and td.defense_parts==td_rules.DEFENSE_START_PARTS and is_equal_approx(td.time_limit(),td_rules.DEFENSE_LIMIT) and td.defense_core==td.map_size*0.5 and td_props<=td_rules.DEFENSE_MAX_PROPS+4, "Defense starts with a core, 4 empty pads, start parts and thinned props")
	var td_w1: Array[int] = td_rules.defense_wave_units(1)
	var td_w5: Array[int] = td_rules.defense_wave_units(5)
	check(td_w1.size()==12 and not td_w1.has(4) and td_w5.count(4)==5 and td_w5.has(2) and td_w5.has(7), "Defense waves grow and the last one brings brutes")
	td.running = true
	td.pos = td.defense_pads[0].p
	for i in range(24):
		td.tick(0.05,Vector2.ZERO)
	check(int(td.defense_pads[0].level)==1 and td.defense_parts==0 and td.defense_focus==0, "Standing on a pad with enough parts builds a turret")
	for i in range(24):
		td.tick(0.05,Vector2.ZERO)
	check(int(td.defense_pads[0].level)==1, "No upgrade without enough parts")
	td.actors = td.actors.filter(func(a): return int(a.kind)!=1)
	td.pos = td.defense_core+Vector2(0,400)
	td._defense_spawn(0)
	var td_enemy: Dictionary = td.actors[-1]
	td_enemy.p = Vector2(td.defense_pads[0].p)+Vector2(-120,0)
	var td_hp_before := float(td_enemy.hp)
	td.defense_pads[0].cd = 0.0
	td.tick(0.05,Vector2.ZERO)
	check(bool(td_enemy.get("td",false)) and float(td_enemy.hp)<td_hp_before and td.defense_turret_shots>=1, "A turret shoots invaders in range")
	var td_parts_before: int = td.defense_parts
	td_enemy.hp = 0.0
	td.tick(0.05,Vector2.ZERO)
	check(td.defense_parts==td_parts_before+1 and not td.actors.has(td_enemy), "Defeated invaders pay one part")
	td._defense_spawn(2)
	var td_heavy: Dictionary = td.actors[-1]
	td_heavy.p = td.defense_core+Vector2(10,0)
	var td_parts_mid: int = td.defense_parts
	td.tick(0.05,Vector2.ZERO)
	check(is_equal_approx(td.defense_core_hp,td_rules.DEFENSE_CORE_HP-14.0) and td.defense_leaks==1 and td.defense_parts==td_parts_mid and not td.actors.has(td_heavy), "Invaders that reach the core damage it and pay nothing")
	td.defense_core_hp = 0.0
	td.tick(0.05,Vector2.ZERO)
	check(not td.running and not td.won, "Defense is lost when the core falls")
	var td_save: Dictionary = game.Store.defaults()
	var td_coins: int = int(td_save.coins)
	var td_lost: Dictionary = td.settle(td_save)
	check(not td_lost.is_empty() and int(td_save.coins)>td_coins and int(td_save.defense_wins)==0 and int(td_save.defense_best)==td.score and int(td_save.defense_wave_best)==td.defense_waves_held(), "Lost defense still pays and records the best wave")
	var td_bot = td_rules.new()
	td_bot.start_defense(5)
	td_bot.running = true
	var td_steps := 0
	while td_bot.running and td_steps<4000:
		var td_dir := Vector2.ZERO
		var td_goal := Vector2.INF
		for i in range(td_bot.defense_pads.size()):
			if int(td_bot.defense_pads[i].level)<3 and td_bot.defense_parts>=td_bot.defense_pad_cost(i):
				td_goal = td_bot.defense_pads[i].p
				break
		if td_goal==Vector2.INF:
			var td_near := INF
			for a in td_bot.actors:
				if bool(a.get("td",false)) and Vector2(a.p).distance_to(td_bot.defense_core)<td_near:
					td_near = Vector2(a.p).distance_to(td_bot.defense_core)
					td_goal = a.p
		if td_goal!=Vector2.INF and td_bot.pos.distance_to(td_goal)>20.0:
			td_dir = (td_goal-td_bot.pos).normalized()
		if td_bot.choosing:
			td_bot.choose(0)
		td_bot.tick(0.05,td_dir)
		td_steps += 1
	check(not td_bot.running and td_bot.won and td_bot.defense_wave==5 and td_bot.defense_core_hp>0.0 and td_bot.defense_enemies_left()==0, "A builder bot defends the core through all 5 waves")
	var td_idle = td_rules.new()
	td_idle.start_defense(1)
	td_idle.running = true
	var td_idle_steps := 0
	while td_idle.running and td_idle_steps<4000:
		if td_idle.choosing:
			td_idle.choose(0)
		td_idle.tick(0.05,Vector2.ZERO)
		td_idle_steps += 1
	check(not td_idle.won and td_idle.defense_core_hp<=0.0, "Without turrets the core falls")
	var td_win_save: Dictionary = game.Store.defaults()
	var td_won_reward: Dictionary = td_bot.settle(td_win_save)
	check(bool(td_won_reward.chest) and int(td_win_save.defense_wins)==1 and int(td_win_save.defense_wave_best)==5 and game.Unlocks.wins(td_win_save)==1 and game.Unlocks.mode_unlocked(td_win_save,13), "Defense win counts as a win and is saved")
	var td_new: Dictionary = game.Store.defaults()
	check(not game.Unlocks.mode_unlocked(td_new,13) and game.Unlocks.mode_requirement(13)==2 and int(td_new.defense_best)==0 and int(td_new.defense_wave_best)==0, "Defense unlocks after 2 wins, new saves start at zero")
	var td_old_save := FileAccess.open("user://zz_td_old.json",FileAccess.WRITE)
	td_old_save.store_string(JSON.stringify({"version":game.Store.SAVE_VERSION,"coins":40,"defense_wave_best":99}))
	td_old_save.close()
	var td_loaded: Dictionary = game.Store._read("user://zz_td_old.json")
	check(int(td_loaded.coins)==40 and int(td_loaded.defense_wave_best)==5 and int(td_loaded.defense_wins)==0, "Old saves load with defense defaults and a clamped wave record")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://zz_td_old.json"))
	game.eater_view.region_picker.select(13)
	game.eater_view._preview_region(13)
	check(game.eater_view.run.defense and game.eater_view._selected_region(13)==-1 and game.eater_view.MODE_GROUPS[1][0]==13 and game.eater_view.status.text==game.eater_view._mode_headline(13) and game.eater_view._mode_headline(13)!=game.eater_view._mode_headline(0) and game.eater_view._mode_headline(7)!=game.eater_view._mode_headline(0), "Defense preview shows the base, its own headline and sits first among challenges")
	game.eater_view.region_picker.select(0)
	game.eater_view._preview_region(0)
	# Event of the week: rotates by week, counts real runs, featured mode doubles, 3 tiers once each.
	var ev_rules = load("res://core/weekly_event.gd")
	var ev_day := 7*400-3
	check(ev_rules.week_for_day(ev_day)==400 and ev_rules.days_left(ev_day)==7 and ev_rules.days_left(ev_day+6)==1 and ev_rules.current(ev_day).id!=ev_rules.current(ev_day+7).id and ev_rules.current(ev_day).id==ev_rules.current(ev_day+7*ev_rules.EVENTS.size()).id, "Event rotates every week and repeats after all events")
	var ev_save: Dictionary = game.Store.defaults()
	ev_save.eater_wins = 10
	var ev_event: Dictionary = ev_rules.current(ev_day)
	var ev_stat := String(ev_event.stat)
	var ev_summary := {"mode":int(ev_event.mode)+1 if int(ev_event.mode)!=13 else 0,"destroyed":0,"kills":0,"bosses":0,"elites":0}
	ev_summary[ev_stat] = 2
	check(ev_rules.record(ev_save,ev_day,ev_summary)==2 and int(ev_save.event.week)==400, "Event counts a run in any World Eater mode")
	ev_summary.mode = int(ev_event.mode)
	check(ev_rules.record(ev_save,ev_day,ev_summary)==4, "Featured mode counts double when unlocked")
	var ev_locked: Dictionary = game.Store.defaults()
	check(int(ev_event.mode)==0 or ev_rules.record(ev_locked,ev_day,ev_summary)==2, "Locked featured mode gives no double")
	check(not ev_rules.tier_ready(ev_save,ev_day,0) and ev_rules.claim(ev_save,ev_day,0).is_empty(), "Event tier cannot be claimed early")
	ev_save.event.progress = ev_rules.tier_goal(ev_event,1)
	var ev_coins := int(ev_save.coins)
	var ev_reward: Dictionary = ev_rules.claim(ev_save,ev_day,0)
	check(not ev_reward.is_empty() and int(ev_save.coins)==ev_coins+int(ev_rules.TIER_COINS[0]) and ev_rules.claim(ev_save,ev_day,0).is_empty() and ev_rules.ready_count(ev_save,ev_day)==1, "Event tier pays once")
	ev_save.event.progress = int(ev_event.target)+500
	ev_rules.record(ev_save,ev_day,ev_summary)
	check(int(ev_save.event.progress)==int(ev_event.target), "Event progress is capped at the target")
	var ev_chests := int(ev_save.hero.chests)
	ev_rules.claim(ev_save,ev_day,2)
	check(int(ev_save.hero.chests)==ev_chests+1 and ev_rules.ready_count(ev_save,ev_day)==1, "Final event tier adds a chest")
	check(ev_rules.record(ev_save,ev_day-7,ev_summary)==0 and int(ev_save.event.week)==400, "A clock set back never rewinds the event")
	ev_rules.record(ev_save,ev_day+7,{"mode":-1})
	check(int(ev_save.event.week)==401 and int(ev_save.event.progress)==0 and int(ev_save.event.claimed)==0, "A new week starts a fresh event")
	var ev_clean: Dictionary = ev_rules.clean({"week":400,"progress":-5,"claimed":7})
	var ev_clean2: Dictionary = ev_rules.clean({"week":400,"progress":999999,"claimed":99})
	check(int(ev_clean.progress)==0 and int(ev_clean.claimed)==0 and int(ev_clean2.progress)==int(ev_rules.for_week(400).target) and int(ev_clean2.claimed)==7 and ev_rules.clean("x").week==-1, "Damaged event data is cleaned")
	var ev_file := FileAccess.open("user://zz_ev_old.json",FileAccess.WRITE)
	ev_file.store_string(JSON.stringify({"version":game.Store.SAVE_VERSION,"coins":12}))
	ev_file.close()
	var ev_loaded: Dictionary = game.Store._read("user://zz_ev_old.json")
	check(int(ev_loaded.coins)==12 and int(ev_loaded.event.week)==-1 and int(ev_loaded.event.progress)==0, "Old saves load with an empty event")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://zz_ev_old.json"))
	var ev_run = load("res://core/world_eater.gd").new()
	ev_run.start_defense(3)
	ev_run.kills = 7
	ev_run.destroyed = 5
	var ev_sum: Dictionary = game._event_summary(ev_run,13)
	check(int(ev_sum.kills)==7 and int(ev_sum.destroyed)==5 and int(ev_sum.bosses)==0 and int(ev_sum.mode)==13, "Run summary for the event uses the real run numbers")
	game.data = game.Store.defaults()
	game.data.eater_wins = 3
	game.data.eater_career.runs = 3
	game.data.event = {"week":ev_rules.week_for_day(game._day()),"progress":ev_rules.tier_goal(ev_rules.current(game._day()),0),"claimed":0}
	game._refresh_menu_summary()
	check(game.event_button.visible and game.event_button.text.contains("EVENT") and game.next_goal_kind in ["login","event"], "Menu shows the event banner and points at a ready tier")
	game._open_event()
	check(game.event_dialog.visible and game.event_rows.get_child_count()==3 and not (game.event_rows.get_child(0).get_child(0).get_child(1) as Button).disabled, "Event page shows 3 tiers with the ready one claimable")
	var ev_menu_coins := int(game.data.coins)
	game._claim_event(0)
	check(int(game.data.coins)>ev_menu_coins and (int(game.data.event.claimed)&1)==1, "Claiming on the event page pays and saves")
	game.event_dialog.hide()
	game.data = game.Store.defaults()
	game._refresh_menu_summary()
	check(not game.event_button.visible, "New players do not see the event yet")
	# Short arena on small phones: the result card drops the banner and tip before cutting lines.
	game._open_eater()
	var fit_view = game.eater_view
	fit_view.field.size = Vector2(320,60)
	fit_view.result_headline.text = "RUN"
	fit_view.result_reason.text = "Tip line one that is fairly long and wraps on a phone"
	fit_view.result_reward.text = "Event X: +188\nNEW: A, B, C"
	for old_chip in fit_view.result_chips.get_children(): old_chip.free()
	fit_view.result_card.show()
	fit_view._fit_result_card()
	check(not fit_view.result_image.visible and not fit_view.result_reason.visible and fit_view.result_reward.visible, "Short arena: result card drops banner and tip, keeps the reward lines")
	fit_view.field.size = Vector2(700,20000)
	fit_view._fit_result_card()
	check(fit_view.result_image.visible and fit_view.result_reason.visible, "Result card keeps banner and tip when there is room")
	# Measuring twice must give the same card, whatever was measured before, and the picture goes before any line.
	fit_view._fill_result_unlocks([1,15])
	var unlock_sizes: Array = fit_view.result_unlocks.get_children().filter(func(part: Node) -> bool: return part is VBoxContainer and not part.is_queued_for_deletion()).map(func(part: Node) -> int: return (part.get_child(1) as Label).get_theme_font_size("font_size"))
	check(unlock_sizes==[fit_view.TEXT_MIN,fit_view.TEXT_MIN], "Result card: two new modes have room for full-size names")
	fit_view._fill_result_level(0,900)
	fit_view.result_reward.text = "NEW: A, B, C\nTrophy: level 1\nUnlocked: D\nMission done\n1 medal"
	check(fit_view.result_level.get_combined_minimum_size().y<200.0,"Result card: the level row knows its height at once")
	var fit_same := true
	var fit_order := true
	for tall in range(300,1000,20):
		var looks: Array = []
		for first in [60,20000]:
			fit_view.field.size = Vector2(700,first)
			fit_view._fit_result_card()
			fit_view.field.size = Vector2(700,tall)
			fit_view._fit_result_card()
			looks.append([fit_view.result_image.visible,fit_view.result_image.custom_minimum_size.y,fit_view.result_headline.visible,fit_view.result_reward.text])
		fit_same = fit_same and looks[0]==looks[1]
		fit_order = fit_order and not (fit_view.result_image.visible and fit_view.result_reward.text.count("\n")<4)
	check(fit_same and fit_order,"Result card: a second measurement gives the same card, and lines go only after the picture")
	for old_part in fit_view.result_unlocks.get_children(): old_part.free()
	fit_view._fill_result_level(-1,-1)
	fit_view._hide_result_card()
	# Defense turret types: pads 0/3 cannons (one strong hit), pads 1/2 teslas (arc hits 3).
	var tt = load("res://core/world_eater.gd").new()
	tt.start_defense(9)
	tt.running = true
	tt.pos = tt.defense_core+Vector2(0,420)
	check(int(tt.defense_pads[0].type)==tt.DEFENSE_CANNON and int(tt.defense_pads[1].type)==tt.DEFENSE_TESLA and int(tt.defense_pads[2].type)==tt.DEFENSE_TESLA and int(tt.defense_pads[3].type)==tt.DEFENSE_CANNON, "Defense has two cannon and two tesla pads")
	tt.defense_pads[1].level = 1
	tt.defense_pads[0].level = 1
	var tt_tesla: Array = []
	for i in range(3):
		tt._defense_spawn(0)
		tt.actors[-1].p = Vector2(tt.defense_pads[1].p)+Vector2(-40.0+40.0*float(i),-60)
		tt.actors[-1].hp = 500.0
		tt_tesla.append(tt.actors[-1])
	tt.defense_pads[1].cd = 0.0
	tt.defense_pads[0].cd = 99.0
	tt.tick(0.05,Vector2.ZERO)
	check(tt_tesla.all(func(a): return float(a.hp)<500.0) and tt_tesla.all(func(a): return float(a.hp)>500.0-17.0), "Tesla arc hits 3 enemies with reduced damage")
	tt.actors = tt.actors.filter(func(a): return int(a.kind)!=1)
	var tt_cannon: Array = []
	for i in range(3):
		tt._defense_spawn(0)
		tt.actors[-1].p = Vector2(tt.defense_pads[0].p)+Vector2(-40.0+40.0*float(i),-60)
		tt.actors[-1].hp = 500.0
		tt_cannon.append(tt.actors[-1])
	tt.defense_pads[1].cd = 99.0
	tt.defense_pads[0].cd = 0.0
	tt.tick(0.05,Vector2.ZERO)
	check(tt_cannon.filter(func(a): return float(a.hp)<500.0).size()==1 and tt_cannon.any(func(a): return is_equal_approx(float(a.hp),483.0)), "Cannon hits one enemy for full damage")
	# Personal top runs: own real scores only, sorted, capped at 10, cleaned on load.
	var top_save: Dictionary = game.Store.defaults()
	check(top_save.top_runs.is_empty() and game.Store.record_top_run(top_save,0,0,5)==-1, "Top runs start empty and ignore zero scores")
	for i in range(12):
		game.Store.record_top_run(top_save,i%14,1000*(i+1),5)
	check(top_save.top_runs.size()==10 and int(top_save.top_runs[0].score)==12000 and int(top_save.top_runs[9].score)==3000, "Top runs keep the best 10, highest first")
	check(game.Store.record_top_run(top_save,13,50000,6)==0 and game.Store.record_top_run(top_save,1,10,6)==-1, "A new best goes to place 1, a low score is not listed")
	var top_clean: Array = game.Store.clean_top_runs([{"mode":99,"score":5,"day":1},{"mode":2,"score":-4,"day":1},"x",{"mode":3,"score":700,"day":2},{"mode":1,"score":900,"day":2}])
	check(top_clean.size()==2 and int(top_clean[0].score)==900 and game.Store.clean_top_runs("bad").is_empty(), "Damaged top run data is cleaned")
	game.data = game.Store.defaults()
	game.data.top_runs = [{"mode":13,"score":4200,"day":1}]
	game._refresh_records(0)
	var top_text := ""
	for lbl in game.records_cards.find_children("*","Label",true,false):
		top_text += (lbl as Label).text+"|"
	check(top_text.contains("4200") or top_text.contains("4 200") or top_text.contains("4.2K"), "Records show the personal top runs card")
	# Endless Defense: waves keep coming and escalate; best wave saved; opens after a Defense win.
	var ed = load("res://core/world_eater.gd").new()
	ed.start_defense(4,true)
	check(ed.defense and ed.defense_endless and is_equal_approx(ed.time_limit(),ed.DEFENSE_ENDLESS_LIMIT), "Endless Defense starts with the long limit")
	check(ed.defense_wave_units(10).count(4)==7 and ed.defense_wave_units(6).count(4)==0 and ed.defense_wave_units(30).size()<=ed.DEFENSE_MAX_WAVE_UNITS+15, "Endless waves escalate: brutes every 5th wave, unit count capped")
	ed.running = true
	ed.elapsed = ed.defense_wave_time(6)+0.01
	ed.defense_wave = 6
	ed.defense_queue.clear()
	ed.actors = ed.actors.filter(func(a): return int(a.kind)!=1)
	ed.tick(0.05,Vector2.ZERO)
	check(ed.running and ed.defense_wave==7, "Endless Defense keeps sending waves after wave 5")
	ed.defense_core_hp = 0.0
	ed.tick(0.05,Vector2.ZERO)
	var ed_save: Dictionary = game.Store.defaults()
	ed.settle(ed_save)
	check(not ed.running and not ed.won and int(ed_save.defense_endless_best)==6 and int(ed_save.defense_wins)==0 and int(ed_save.defense_wave_best)==0, "Endless Defense saves the best wave, not a Defense win")
	var ed_new: Dictionary = game.Store.defaults()
	ed_new.eater_wins = 50
	check(not game.Unlocks.mode_unlocked(ed_new,14), "Endless Defense stays locked without a Defense win")
	ed_new.defense_wins = 1
	check(game.Unlocks.mode_unlocked(ed_new,14), "A Defense win opens Endless Defense")
	# Local duel: two players on one device, same arena and seed, higher score wins.
	game.data = game.Store.defaults()
	game.data.eater_wins = 1
	game._open_eater()
	var dv = game.eater_view
	dv.progress = game.data
	dv.region_picker.select(dv.DUEL_MODE)
	dv._preview_region(dv.DUEL_MODE)
	dv._start()
	var duel_first_seed: int = dv.duel_seed
	var duel_first_region: int = dv.run.region
	check(dv.run.running and dv.duel_turn==0 and dv.duel_arena in dv.DUEL_ARENAS and dv._mode_open(dv.duel_arena), "Duel starts player 1 in an unlocked arena")
	var duel_setup: Dictionary = dv.duel_career.duplicate(true)
	dv.career["runs"] = int(dv.career.get("runs",0))+50
	dv.run.score = 5000
	dv.run.running = false
	dv._finish()
	check(dv.duel_turn==1 and dv.duel_scores[0]==5000 and dv.start_button.text!="" and dv.result_reason.text!="", "After player 1 the duel hands over to player 2")
	dv._finish()
	check(dv.duel_turn==1 and dv.duel_scores[1]==0, "Finishing the same run twice never counts twice")
	dv._start()
	check(dv.duel_seed==duel_first_seed and dv.run.region==duel_first_region and dv.run.running and dv.duel_career==duel_setup and int(dv.duel_career.get("runs",0))!=int(dv.career.get("runs",0)), "Player 2 gets the same arena, start and setup")
	dv.run.score = 7000
	dv.run.running = false
	dv._finish()
	check(dv.duel_turn==0 and dv.duel_scores[1]==7000 and dv.result_headline.text==dv.say("PLAYER 2 WINS!","SPIELER 2 GEWINNT!"), "Higher score wins the duel")
	dv._start()
	check(dv.duel_turn==0 and dv.duel_scores==[0,0], "A new duel starts fresh")
	dv.run.cancel()
	dv._hide_result_card()
	check(not game.Unlocks.mode_unlocked(game.Store.defaults(),15) and game.Unlocks.mode_requirement(15)==1, "Duel opens after the first win")
	dv.region_picker.select(0)
	dv._preview_region(0)
	_check_3d(game)
	await _check_city(game)
	_check_tower_tap(game)
	# Automatic effect level: slow frames switch the glow layers off, smooth frames back on.
	var fxv = game.eater_view
	fxv.fx_lite = false
	fxv.frame_average = 0.016
	for i in range(200):
		fxv._track_frame(0.05)
	var fx_went_lite: bool = fxv.fx_lite
	for i in range(30):
		fxv._track_frame(0.016)
	var fx_stayed: bool = fxv.fx_lite
	for i in range(300):
		fxv._track_frame(0.016)
	check(fx_went_lite and fx_stayed and not fxv.fx_lite, "Slow devices drop costly effects automatically and get them back when smooth")
	fxv.frame_average = 0.016
	# Boss moments: alarm on arrival, burst where the boss falls.
	var bmv = game.eater_view
	var bm_reduced: bool = bmv.reduced
	bmv.reduced = false
	bmv.boss_was_alive = false
	bmv.boss_alarm = 0.0
	bmv.boss_burst = 0.0
	bmv.run.boss_spawned = true
	var bm_boss := {"kind":2,"p":Vector2(300,320)}
	bmv.run.actors.append(bm_boss)
	bmv._track_boss(0.016)
	var bm_alive: bool = bmv.boss_was_alive
	bmv.run.actors.erase(bm_boss)
	bmv._track_boss(0.016)
	check(bm_alive and bmv.boss_burst>0.9 and bmv.boss_burst_at==Vector2(300,320), "A falling boss triggers a burst at its position")
	bmv._track_boss(2.0)
	check(bmv.boss_burst==0.0, "The boss burst fades out")
	bmv.reduced = bm_reduced
	bmv.run.boss_spawned = false
	bmv.boss_was_alive = false
	# Combo milestones: crossing x10 shows one callout, staying above does not repeat it.
	var cmv = game.eater_view
	var cm_running: bool = cmv.run.running
	cmv.run.running = true
	cmv.seen_combo = 9
	cmv.callout_left = 0.0
	cmv.run.combo = 10
	cmv._track_combo(0.016)
	var cm_first: bool = cmv.callout_left>1.0 and cmv.callout_text.begins_with("x10")
	cmv.callout_left = 0.0
	cmv.run.combo = 12
	cmv._track_combo(0.016)
	var cm_quiet: bool = cmv.callout_left==0.0
	cmv.run.combo = 27
	cmv._track_combo(0.016)
	check(cm_first and cm_quiet and cmv.callout_text.begins_with("x25"), "Combo milestones x10/x25 show a callout once each")
	cmv.run.combo = 0
	cmv._track_combo(0.016)
	cmv.callout_left = 0.0
	cmv.run.running = cm_running
	# Sound overhaul: laser, kill and tesla get their own sounds; every moment sound is distinct and not silent.
	var sv = game.eater_view
	check(sv._event_sound({"kind":0}) == "laser" and sv._event_sound({"kind":1}) == "kill" and sv._event_sound({"kind":4}) == "zap" and sv._event_sound({"kind":7}) == "hit" and sv._event_sound({"kind":3}) == "hurt" and sv._event_sound({"kind":5,"fx":"defense_wave"}) == "wave", "Shots, hits, kills, damage and tesla bolts use their own sounds")
	var bank: Script = game.ArcadeAudio
	var rules_code := FileAccess.get_file_as_string("res://core/world_eater.gd")
	var fx_named := RegEx.create_from_string("_event\\([^\n]*\"([a-z_]+)\"")
	var fx_silent := []
	for fx_match in fx_named.search_all(rules_code):
		if fx_match.get_string(1)!="escaped" and not sv.FX_SOUNDS.has(fx_match.get_string(1)):
			fx_silent.append(fx_match.get_string(1))
	check(fx_silent.is_empty() and sv.FX_SOUNDS.values().all(func(kind): return bank.TAKES.has(kind)) and sv.KIND_SOUNDS.values().all(func(kind): return bank.TAKES.has(kind)), "Every named event of the rules has a sound %s" % [fx_silent])
	sv.sound_on = true
	sv.sfx.last_time.clear()
	sv.sfx.play_all(["laser","kill","laser","hit","crit","hurt"])
	check(sv.sfx.last_time.has("hurt") and sv.sfx.last_time.has("crit") and sv.sfx.last_time.has("kill") and not sv.sfx.last_time.has("laser"), "At most three new sounds per frame, the important ones first")
	sv.sound_on = false
	# Every kind a screen asks for exists in the bank.
	var asked := RegEx.create_from_string("(?:sfx\\.play|_play_impact|sound\\.emit|_play_impact\\.bind)\\(\"([a-z_]+)\"")
	var unknown := []
	for code_file in ["ui/world_eater_view.gd","ui/tower_defense_view.gd","ui/destroyer_rush_view.gd","ui/online_view.gd","ui/online_arena_field.gd","game/game_base.gd","game/meta_ui.gd","game/modes.gd","game/classic_board.gd","game/wardrobe_ui.gd","main.gd"]:
		for found in asked.search_all(FileAccess.get_file_as_string("res://"+code_file)):
			if not bank.TAKES.has(found.get_string(1)):
				unknown.append(found.get_string(1))
	check(unknown.is_empty(), "All requested sounds exist %s" % [unknown])
	var snd_ok := true
	var snd_seen := {}
	for snd_key in bank.TAKES:
		for snd_take in range(int(bank.TAKES[snd_key])):
			var snd: AudioStreamWAV = bank.stream(snd_key,snd_take)
			if snd==null or snd.get_length()<0.05 or snd.get_length()>4.0 or snd_seen.has(hash(snd.data)):
				snd_ok = false
				print("bad sound: ", snd_key, " ", snd_take)
				continue
			snd_seen[hash(snd.data)] = true
	check(snd_ok and snd_seen.size()==106, "All %d sounds load, are short and distinct" % snd_seen.size())
	# Calm menu: neutral secondary buttons, minigames visible but locked until 2 wins; tutorial card text.
	var cm_data: Dictionary = game.data.duplicate(true)
	game.data.eater_career.runs = 1
	game.data.eater_wins = 0
	game.data.survival_wins = 0
	game.data.defense_wins = 0
	game._apply_menu_unlocks()
	var cm_mini: Button = game.menu_navigation_buttons[5]
	var cm_locked: bool = cm_mini.visible and cm_mini.disabled and cm_mini.text.contains("2")
	game.data.eater_wins = 2
	game._apply_menu_unlocks()
	check(cm_locked and not cm_mini.disabled and cm_mini.text.contains(game.tr("MINIGAMES")) and not cm_mini.text.contains("2"), "Minigames show up locked with their requirement and open after 2 wins")
	game.data.unlocks_seen = []
	game._apply_menu_unlocks()
	var nf_new: bool = cm_mini.get_node("NewTag").visible and cm_mini.text==game.tr("MINIGAMES") and game._new_feature()=="hero"
	var nf_goal: Array = game._next_goal(0)
	game._mark_feature_seen("minigames")
	game._apply_menu_unlocks()
	check(nf_new and (String(nf_goal[0])=="new:hero" or String(nf_goal[0]) in ["login","event","rewards","hero"]) and cm_mini.text==game.tr("MINIGAMES") and not cm_mini.get_node("NewTag").visible and "minigames" in game.data.unlocks_seen, "Newly opened areas show NEW and explain themselves until opened once")
	check(game.Store.clean_unlocks_seen(["hero","hero","bogus",5]) == ["hero"] and game.Store.defaults().unlocks_seen == [], "Seen-areas list is cleaned on load")
	var mig_path := "user://__unlock_migration.json"
	var mig_file := FileAccess.open(mig_path, FileAccess.WRITE)
	mig_file.store_string(JSON.stringify({"version":game.Store.SAVE_VERSION,"eater_wins":3,"eater_career":{"runs":5}}))
	mig_file.close()
	var mig_loaded: Dictionary = game.Store._read(mig_path)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(mig_path))
	check("hero" in mig_loaded.unlocks_seen and "minigames" in mig_loaded.unlocks_seen and not "nothing" in mig_loaded.unlocks_seen, "Old saves count already-open areas as seen (no NEW wall after an update)")
	game._open_help()
	check(game.help_list.get_child_count()>=3, "Help page lists the visible areas")
	game.help_dialog.hide()
	game.data = cm_data
	game._apply_menu_unlocks()
	var tv = game.eater_view
	tv.coach_step = -1
	tv._coach()
	check(tv.coach_step==0 and tv.coach_text!="" and tv.feedback.text==tv.coach_text, "First run shows a numbered tutorial card")
	tv.coach_step = -1
	tv.coach_text = ""
	var ui_click: Button = game._button("x", func(): pass)
	check(ui_click.pressed.get_connections().size()==2, "Every menu button plays a click")
	ui_click.free()
	# Menu key art: animated strip, rotates only through bosses the player has unlocked.
	var sc = game.menu_showcase
	check(sc!=null and sc.get_parent()!=null and sc.custom_minimum_size.y>=200, "Main menu shows a big key-art strip")
	sc.setup(true,1)
	sc.t = 9.0
	var sc_one: int = sc.current_boss()
	sc.setup(true,3)
	sc.t = 9.0
	var sc_three: int = sc.current_boss()
	sc.setup(true,6)
	sc.t = 21.0
	check(sc.current_boss()==5 and sc.BOSS_GLOW.size()==sc.boss_tex.size(), "Key art includes the Neon City boss with its own glow")
	sc.setup(false,5)
	check(sc_one==0 and sc_three==2 and sc.current_boss()==0 and not sc.is_processing(), "Key art rotates through unlocked bosses only and stays still without effects")
	game._refresh_menu_summary()
	# Result card: new modes as picture cards (max 4 + "+n"), the beaten boss as the picture.
	var rv = game.eater_view
	rv._fill_result_unlocks([1,2,7,13,12,15])
	var ru_count: int = rv.result_unlocks.get_child_count()
	var ru_last: Label = rv.result_unlocks.get_child(ru_count-1)
	check(ru_count==6 and ru_last.text=="+2", "New modes show as up to 4 picture cards plus a remainder count")
	rv._fill_result_unlocks([])
	for ru_child in rv.result_unlocks.get_children():
		ru_child.free()
	check(rv.result_unlocks.get_child_count()==0, "No new modes: no unlock row")
	# Arena stages: stars, next stage, save cleaning, tougher stages pay more.
	var AL = load("res://core/arena_levels.gd")
	check(AL.stars_for(false,true,1.0)==0 and AL.stars_for(true,false,1.0)==1 and AL.stars_for(true,true,0.3)==2 and AL.stars_for(true,true,0.6)==3, "Stars: win 1, plus contract 2, plus half HP 3")
	var al_levels: Dictionary = AL.defaults()
	var al_first: Dictionary = AL.record(al_levels,0,1,2)
	var al_again: Dictionary = AL.record(al_levels,0,1,1)
	var al_lost: Dictionary = AL.record(al_levels,0,2,0)
	check(int(al_first.opened)==2 and AL.open_stage(al_levels,0)==2 and AL.stars(al_levels,0,1)==2 and not bool(al_again.improved) and int(al_lost.opened)==0, "A win opens the next stage, best stars are kept, a loss opens nothing")
	check(AL.clean({"0":{"open":99,"stars":[5,-2,"x",2]},"3":"bad"})["0"]["open"]==AL.MAX_STAGE and AL.clean({"0":{"open":99,"stars":[5,-2,"x",2]}})["0"]["stars"]==[3,0,0,2] and AL.clean("junk")["4"]["open"]==1, "Stage data is clamped and cleaned on load")
	# Saves from the time with ten stages go on at stage 11 and keep every star.
	var al_old: Dictionary = AL.clean({"1":{"open":10,"stars":[3,3,2,3,1,3,2,2,3,2]},"2":{"open":10,"stars":[3,3,2,3,1,3,2,2,3,0]}})
	check(al_old["1"].open==11 and al_old["1"].stars==[3,3,2,3,1,3,2,2,3,2] and al_old["2"].open==10, "a finished stage 10 opens stage 11, an unfinished one does not")
	var al_rising: bool = AL.hurt(1)==1.0 and AL.threat(1)==1.0 and AL.spawn_factor(1)==1.0
	var al_twists := {}
	for al_stage in range(2,AL.MAX_STAGE+1):
		al_rising = al_rising and AL.hurt(al_stage)>AL.hurt(al_stage-1) and AL.threat(al_stage)>AL.threat(al_stage-1) and AL.spawn_factor(al_stage)<AL.spawn_factor(al_stage-1) and AL.recommended(al_stage)>AL.recommended(al_stage-1) and AL.reward_factor(al_stage)>AL.reward_factor(al_stage-1) and AL.cores(al_stage)>=AL.cores(al_stage-1)
	check(al_rising and AL.POWER.size()==AL.MAX_STAGE, "every stage is harder, asks for more power and pays more than the one before")
	var al_changes := true
	for al_region in range(AL.REGIONS):
		check(AL.twist(al_region,1)==-1 and AL.twist(al_region,2)==-1, "the first two stages of arena %d are plain" % al_region)
		for al_stage in range(3,AL.MAX_STAGE+1):
			al_twists[AL.twist(al_region,al_stage)] = true
			al_changes = al_changes and AL.twist(al_region,al_stage)!=AL.twist(al_region,al_stage-1)
	check(al_twists.size()==AL.TWISTS and al_changes, "all stage rules appear and never twice in a row")
	# Master stages: an arena goes on after stage 20, with two different rules and always tougher.
	var ma_old: Array = []
	ma_old.resize(20)
	ma_old.fill(2)
	var ma_levels: Dictionary = AL.clean({"0":{"open":20,"stars":ma_old}})
	check(AL.open_stage(ma_levels,0)==21 and AL.master(21)==1 and AL.master(20)==0 and AL.masters_won(ma_levels)==0 and AL.total_stars(ma_levels,0)==40, "a finished stage 20 opens master stage 1")
	var ma_won: Dictionary = AL.record(ma_levels,0,21,3)
	check(int(ma_won.opened)==22 and AL.masters_won(ma_levels)==1 and AL.stars(ma_levels,0,21)==3 and AL.clean(JSON.parse_string(JSON.stringify(ma_levels)))["0"].open==22, "a won master stage counts, opens the next one and survives saving")
	var ma_fine := true
	for ma_region in range(AL.REGIONS):
		for ma_stage in range(21,AL.LAST_STAGE+1):
			var ma_rules: Array = AL.twists(ma_region,ma_stage)
			ma_fine = ma_fine and ma_rules.size()==2 and ma_rules[0]!=ma_rules[1] and ma_rules.min()>=0 and ma_rules.max()<AL.TWISTS and AL.threat(ma_stage)>AL.threat(ma_stage-1) and AL.hurt(ma_stage)>AL.hurt(ma_stage-1) and AL.reward_factor(ma_stage)>AL.reward_factor(ma_stage-1) and AL.recommended(ma_stage)>AL.recommended(ma_stage-1) and AL.cores(ma_stage)>=AL.cores(ma_stage-1)
	check(ma_fine and AL.twists(0,1).is_empty() and AL.twists(0,5).size()==1, "every master stage has two rules, is harder and pays more")
	check(AL.last(0)==AL.LAST_STAGE and AL.last(AL.REGIONS)==AL.MODE_STAGES and is_equal_approx(AL.threat(20),AL.THREAT_TOP) and is_equal_approx(AL.hurt(20),AL.HURT_TOP), "stages 1 to 20 and the challenge modes keep their values")
	for ma_stage in range(21,34):
		var ma_run = game.EaterRules.new()
		ma_run.start(ma_stage,0)
		var ma_speed: float = ma_run.speed
		ma_run.apply_stage(ma_stage)
		var ma_rules: Array = AL.twists(0,ma_stage)
		check(ma_run.mutator==ma_rules[0] and ma_run.mutator_two==ma_rules[1] and ma_run._rule(ma_rules[0]) and ma_run._rule(ma_rules[1]) and (ma_run.speed>ma_speed)==(6 in ma_rules) and (ma_run.elite_next==10.0)==(4 in ma_rules), "master stage %d plays by both rules" % (ma_stage-20))
		for ma_step in range(150):
			if ma_run.choosing: ma_run.choose(0)
			ma_run.tick(0.1,Vector2.RIGHT)
	# Master core: only after all five lines, paid with coins and boss cores, capped, kept in the save.
	var mc_save: Dictionary = game.Store.defaults() if game.Store.has_method("defaults") else game.data.duplicate(true)
	mc_save.eater_workshop = [10,10,10,10,9]
	mc_save.eater_master = 0
	mc_save.coins = 50000
	mc_save.hero.cores = 4
	check(not game.EaterRules.master_buy(mc_save) and int(mc_save.coins)==50000, "the master core stays closed until every line is finished")
	mc_save.eater_workshop = [10,10,10,10,10]
	var mc_power: int = game.Power.total(mc_save)
	check(game.EaterRules.master_buy(mc_save) and int(mc_save.coins)==0 and int(mc_save.hero.cores)==0 and int(mc_save.eater_master)==1 and game.Power.total(mc_save)==mc_power+15 and not game.EaterRules.master_buy(mc_save), "a level of the master core costs coins and boss cores and adds power")
	mc_save.coins = 1000000000
	mc_save.hero.cores = 3
	check(not game.EaterRules.master_ready(mc_save), "coins alone do not buy the master core")
	mc_save.hero.cores = 1000
	mc_save.eater_master = game.EaterRules.MASTER_MAX
	check(not game.EaterRules.master_buy(mc_save), "the master core ends at its last level")
	var mc_values := []
	for mc_level in [0,50,100,999]:
		var mc_run = game.EaterRules.new()
		mc_run.start(5,0)
		mc_run.apply_workshop([10,10,10,10,10],mc_level)
		mc_values.append([mc_run.damage,mc_run.workshop_guard])
	check(is_equal_approx(mc_values[1][0],mc_values[0][0]*1.75) and is_equal_approx(mc_values[0][1],0.25) and is_equal_approx(mc_values[1][1],0.5) and mc_values[2]==mc_values[3] and mc_values[3][1]<0.65, "the master core gives damage and protection, both limited")
	var mc_closed = game.EaterRules.new()
	mc_closed.start(5,0)
	var mc_plain: float = mc_closed.damage
	mc_closed.apply_workshop([0,0,0,0,0],50)
	check(mc_closed.damage==mc_plain and mc_closed.workshop_guard==0.0, "an edited save gets nothing from a master core without the workshop")
	# The same hit hurts more on a high stage and less with armor plating.
	var hit_loss := func(stage: int, plating: int) -> float:
		var hit_run = game.EaterRules.new()
		hit_run.start(5,0)
		hit_run.apply_stage(stage)
		hit_run.apply_workshop([0,0,0,0,plating])
		hit_run.hp = 80.0
		hit_run._ability_guard(100.0)
		return 100.0-hit_run.hp
	check(is_equal_approx(hit_loss.call(1,0),20.0) and is_equal_approx(hit_loss.call(20,0),20.0*AL.hurt(20)) and is_equal_approx(hit_loss.call(20,10),20.0*AL.hurt(20)*0.75), "hits hurt more on high stages, armor plating takes a quarter off")
	var plated = game.EaterRules.new()
	plated.start_expedition(5)
	plated.apply_workshop([0,0,0,0,8])
	plated.expedition_pending = true
	plated.running = false
	plated.won = true
	check(plated.advance_expedition(0) and is_equal_approx(plated.workshop_guard,0.2), "armor plating stays on in the next arena of an expedition")
	var newcomer = game.EaterRules.new()
	newcomer.start(5,0)
	newcomer.apply_stage(1,true)
	newcomer.hp = 80.0
	newcomer._ability_guard(100.0)
	check(is_equal_approx(newcomer.hp,100.0-20.0*newcomer.FIRST_WIN_HURT), "hits hurt less until the first win")
	# Stage rules at work.
	var rule_stage := func(rule: int) -> Array:
		for rule_region in range(AL.REGIONS):
			for candidate in range(3,AL.MAX_STAGE+1):
				if AL.twist(rule_region,candidate)==rule: return [rule_region,candidate]
		return []
	var hunt_at: Array = rule_stage.call(4)
	var elite_run = game.EaterRules.new()
	elite_run.start(7,hunt_at[0])
	elite_run.apply_stage(hunt_at[1])
	var elites_met := 0
	for hunt_tick in range(700):
		elite_run.hp = 100.0
		elite_run.choosing = false
		if elite_run.boss_spawned or not elite_run.running: break
		elite_run.tick(0.1,Vector2.RIGHT.rotated(float(hunt_tick)*0.07))
		for unit in elite_run.actors:
			if bool(unit.get("elite",false)) and float(unit.hp)>0.0:
				unit.hp = 0.0
				elites_met += 1
	check(elites_met>=3, "Elite Hunt brings more than the usual two elites: %d" % elites_met)
	var rain_at: Array = rule_stage.call(5)
	var rain_run = game.EaterRules.new()
	rain_run.start(7,rain_at[0])
	rain_run.apply_stage(rain_at[1])
	var rain_drops := 0
	for rain_tick in range(150):
		rain_run.hp = 100.0
		rain_run.choosing = false
		var falling: int = rain_run.meteors.size()
		rain_run.tick(0.1,Vector2.ZERO)
		rain_drops += maxi(0,rain_run.meteors.size()-falling)
	check(rain_drops>=3 and rain_run.elapsed<24.0, "Meteor Rain falls from the start, not only during the event")
	var turbo_at: Array = rule_stage.call(6)
	var turbo_run = game.EaterRules.new()
	turbo_run.start(7,turbo_at[0])
	var plain_speed: float = turbo_run.speed
	turbo_run.apply_stage(turbo_at[1])
	check(is_equal_approx(turbo_run.speed,plain_speed*1.15), "Turbo makes the player faster too")
	turbo_run.start(7,0)
	check(turbo_run.mutator==-1 and turbo_run.stage_hurt==1.0 and turbo_run.stage_spawn==1.0 and turbo_run.workshop_guard==0.0, "a new run starts without the last stage's rules")
	# Pass: a run counts a share, and after the last tier the points lead to bonus chests.
	var bonus_save: Dictionary = game.Store.defaults()
	game.Pass.earn_run(bonus_save.destroyer_pass,100)
	check(int(bonus_save.destroyer_pass.xp)==roundi(100*game.Pass.RUN_SHARE), "a run adds its share to the pass")
	game.Pass.earn(bonus_save.destroyer_pass,game.Pass.MAX_XP+2*game.Pass.BONUS_XP)
	game.Pass.claim_all(bonus_save)
	var chests_after_tiers: int = int(bonus_save.hero.chests)
	check(int(bonus_save.destroyer_pass.xp)==game.Pass.MAX_XP and int(bonus_save.destroyer_pass.bonus_claimed)==2 and game.Pass.claimable_count(bonus_save.destroyer_pass)==0 and chests_after_tiers==6+2, "after the last tier the pass pays bonus chests, each one once")
	game.Pass.earn(bonus_save.destroyer_pass,game.Pass.BONUS_XP)
	var bonus_clean: Dictionary = game.Pass.clean(bonus_save.destroyer_pass)
	check(game.Pass.bonus_ready(bonus_clean)==1 and game.Pass.unlocked(bonus_clean)==30, "bonus progress survives saving")
	check(game.Pass.bonus_ready(game.Pass.clean({"season":1,"xp":3000,"claimed":0,"bonus_xp":"x","bonus_claimed":-5}))==0 and game.Pass.bonus_ready(game.Pass.clean({"season":1,"xp":3000,"claimed":0}))==0, "old or broken pass data has no bonus waiting")
	check(AL.threat(1)==1.0 and AL.threat(10)>2.5 and AL.reward_factor(5)>1.4, "Higher stages: tougher enemies, bigger rewards")
	var st_run = load("res://core/world_eater.gd").new()
	st_run.start(5,0)
	st_run.apply_stage(4)
	var st_threat: float = st_run.threat
	st_run.running = false
	st_run.won = true
	st_run.contract_done = true
	st_run.hp = 80.0
	var st_data: Dictionary = game.Store.defaults()
	var st_reward: Dictionary = st_run.settle(st_data)
	check(st_threat>1.5 and int(st_reward.stage.stars)==3 and int(st_reward.stage.stage)==4 and AL.stars(st_data.arena_levels,0,4)==3, "A stage run is tougher and records its stars in the save")
	var sv2 = game.eater_view
	sv2.set_arena_levels({"0":{"open":3,"stars":[3,2]}})
	sv2.region_picker.select(0)
	sv2._preview_region(0)
	check(sv2.stage_pick==3 and sv2.stage_next.disabled and not sv2.stage_prev.disabled, "Picking an arena jumps to its newest open stage")
	sv2._show_stage_result({"stars":2,"stage":2,"opened":0})
	check(sv2.next_stage_button.visible and sv2.next_stage_button.text.contains("3") and sv2.result_stars.visible, "After a won stage: stars and a NEXT STAGE button")
	sv2._show_stage_result({})
	check(not sv2.next_stage_button.visible and not sv2.result_stars.visible, "Non-stage runs show no stars")
	sv2._show_stage_result({"stars":1,"stage":20,"opened":21})
	check(sv2.result_headline.text==sv2.say("ARENA MASTERED!","ARENA GEMEISTERT!") and sv2.stage_name(21)==sv2.say("Master 1","Meister 1") and sv2.stage_name(20)==sv2.say("Stage 20","Stufe 20"), "opening the master stages is the headline of the result card")
	sv2._show_stage_result({})
	sv2.set_arena_levels({})
	sv2._preview_region(0)
	# The picture guard (Android): acts only when nothing was drawn during the current stay in the game.
	var pg = load("res://core/picture_guard.gd").new()
	pg.start()
	check(pg.clock==null and not pg.active, "picture guard sleeps outside Android")
	pg.active = true
	pg.turn = 3
	pg.seen_frame = Engine.get_process_frames()
	check(pg._stands_still(3) and not pg._stands_still(2), "picture guard notices a picture that stands still")
	pg.seen_frame -= 1
	check(not pg._stands_still(3), "picture guard leaves a running game alone")
	pg.seen_frame += 1
	pg.notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	check(not pg._stands_still(3) and not pg.active and pg.turn==4, "picture guard rests while the game is in the background")
	pg.active = true
	pg.asked = true
	var rests: Array[int] = []
	for i in range(5):
		pg._give_time()
		rests.append(pg.rest_ms)
	check(rests==[4000,8000,16000,16000,16000] and pg.turn==9 and not pg.asked and not pg._stands_still(4) and not pg._stands_still(9), "picture guard waits longer after every attempt")
	pg.free()
	# The workshop button calls when the coins are enough.
	var wb_view = game.eater_view
	var wb_kept: Dictionary = wb_view.progress
	wb_view.progress = {"coins":1499,"eater_workshop":[0,0,0,0,0]}
	wb_view._refresh_workshop_button()
	var wb_quiet: String = wb_view.workshop_button.text
	wb_view.progress = {"coins":1500,"eater_workshop":[10,10,0,10,10]}
	wb_view._refresh_workshop_button()
	var wb_loud: String = wb_view.workshop_button.text
	wb_view.progress = {"coins":900000,"eater_workshop":[10,10,10,10,10]}
	wb_view._refresh_workshop_button()
	check(wb_loud!=wb_quiet and wb_view.workshop_button.text==wb_quiet, "workshop button shows when an upgrade can be paid")
	wb_view.progress = wb_kept
	wb_view._refresh_workshop_button()
	# Challenge modes have stages of their own.
	var ms_names: Array = AL.MODES
	check(ms_names.size()==AL.ROWS-AL.REGIONS and AL.MODE_THREAT.size()==ms_names.size() and AL.MODE_HURT.size()==ms_names.size() and AL.MODE_SPAWN.size()==ms_names.size() and AL.MODE_POWER.size()==AL.MODE_STAGES, "every challenge mode has its stage values")
	for ms_n in range(ms_names.size()):
		var ms_row: int = AL.REGIONS+ms_n
		var ms_rising := true
		for ms_stage in range(2,AL.MODE_STAGES+1):
			ms_rising = ms_rising and AL.mode_threat(ms_row,ms_stage)>AL.mode_threat(ms_row,ms_stage-1) and AL.mode_hurt(ms_row,ms_stage)>AL.mode_hurt(ms_row,ms_stage-1) and AL.recommended(ms_stage,ms_row)>AL.recommended(ms_stage-1,ms_row) and AL.mode_reward(ms_stage)>AL.mode_reward(ms_stage-1)
		check(ms_rising and is_equal_approx(AL.mode_threat(ms_row,1),1.0) and is_equal_approx(AL.mode_hurt(ms_row,1),1.0) and is_equal_approx(AL.mode_spawn(ms_row,1),1.0), "%s: stage 1 plays as before, every next one is harder and pays more" % ms_names[ms_n])
		var ms_run = game.EaterRules.new()
		_start_mode(ms_run,ms_names[ms_n])
		ms_run.apply_mode_stage(4)
		check(ms_run.mode_row==ms_row and ms_run.mode_stage==4 and ms_run.level_threat>1.5 and ms_run.stage_hurt>1.0, "%s: stage 4 is set" % ms_names[ms_n])
		ms_run.running = false
		ms_run.expedition_pending = false
		ms_run.won = true
		ms_run.hp = 50.0
		if ms_run.defense:
			ms_run.defense_core_hp = ms_run.DEFENSE_CORE_HP*0.5
		var ms_low = game.EaterRules.new()
		_start_mode(ms_low,ms_names[ms_n])
		for ms_key in ["score","mass","expedition_clears","survival_bosses"]:
			ms_run.set(ms_key,{"score":60000,"mass":300,"expedition_clears":3,"survival_bosses":3}[ms_key])
			ms_low.set(ms_key,ms_run.get(ms_key))
		ms_low.running = false
		ms_low.expedition_pending = false
		ms_low.won = true
		var ms_save: Dictionary = game.Store.defaults()
		var ms_low_save: Dictionary = game.Store.defaults()
		var ms_gain: Dictionary = ms_run.settle(ms_save)
		var ms_low_gain: Dictionary = ms_low.settle(ms_low_save)
		check(int(ms_gain.stage.stars)==2 and int(ms_gain.stage.opened)==0 and int(ms_gain.stage.stage)==4 and AL.stars(ms_save.arena_levels,ms_row,4)==2, "%s: stars land in the save" % ms_names[ms_n])
		check(int(ms_gain.coins)>int(ms_low_gain.coins) and int(ms_gain.xp)>int(ms_low_gain.xp) and int(ms_gain.crystals)>=int(ms_low_gain.crystals) and (ms_low_gain.get("stage",{}) as Dictionary).is_empty(), "%s: higher stages pay more" % ms_names[ms_n])
	var ms_carry = game.EaterRules.new()
	ms_carry.start_dungeon(7)
	ms_carry.apply_mode_stage(5)
	ms_carry.running = false
	ms_carry.expedition_pending = true
	ms_carry.expedition_clears = 1
	ms_carry._roll_relics()
	check(ms_carry.advance_expedition(0) and ms_carry.mode_stage==5 and ms_carry.level_threat>1.5 and ms_carry.stage_hurt>1.0, "the stage stays through all arenas of a run")
	for ms_free in ["endless","weekly","defense_endless"]:
		var ms_none = game.EaterRules.new()
		_start_mode(ms_none,ms_free)
		ms_none.apply_mode_stage(5)
		check(ms_none.mode_stage==0 and is_equal_approx(ms_none.level_threat,1.0), "%s has no stages" % ms_free)
	var ms_old: Dictionary = AL.clean({"0":{"open":4,"stars":[3,2,1]}})
	check(ms_old.size()==AL.ROWS and int(ms_old["0"].open)==4 and int(ms_old["11"].open)==1 and int(AL.clean({"9":{"open":50,"stars":[]}})["9"].open)==AL.MODE_STAGES, "old saves get the new rows, arena progress stays")
	sv2.set_arena_levels({"9":{"open":3,"stars":[3,2]}})
	sv2.region_picker.select(11)
	sv2._preview_region(11)
	var ms_picker_shown: bool = sv2.region_picker.visible
	sv2.region_picker.show()
	sv2._refresh_stage_row()
	check(sv2.stage_row.visible and sv2.stage_pick==3 and sv2.stage_label.text.contains("3/10"), "The dungeon offers its stages before the start")
	sv2.region_picker.select(8)
	sv2._preview_region(8)
	check(not sv2.stage_row.visible, "Endless has no stage choice")
	sv2.region_picker.visible = ms_picker_shown
	sv2.set_arena_levels({})
	sv2.region_picker.select(0)
	sv2._preview_region(0)
	# Neon City: sixth World Eater arena.
	var neon_rules = load("res://core/world_eater.gd")
	var neon_run = neon_rules.new()
	neon_run.start(5,5)
	check(neon_run.region==5 and neon_run.map_size==neon_rules.NEON_MAP and neon_run.stations.size()==3 and neon_run.vent_centers.size()==5 and neon_run.repair_pads.size()==3 and neon_run.boss_base()>2000.0, "Neon City starts with its own map, laser grids, stations and a tougher boss")
	neon_run.vent_clock = 3.5
	neon_run.vent_damage_cd = 0.0
	neon_run.vent_shutdown = 0.0
	neon_run.pos = neon_run.vent_centers[0]
	var neon_hp: float = neon_run.hp
	neon_run._region_tick(0.01)
	check(neon_run.hp<neon_hp, "Neon laser grids hurt while they burn")
	var neon_endless = neon_rules.new()
	neon_endless.start_endless(5)
	for neon_i in range(5):
		neon_endless.expedition_pending = true
		neon_endless.running = false
		neon_endless.advance_expedition(0)
	check(neon_endless.region==5 and neon_endless.endless, "Endless reaches Neon City as its sixth sector")
	var neon_unlock: Dictionary = game.Store.defaults()
	check(not game.Unlocks.mode_unlocked(neon_unlock,16), "Neon City starts locked")
	neon_unlock.eater_wins = 5
	check(game.Unlocks.mode_unlocked(neon_unlock,16) and game.Unlocks.display_name("mode:16")=="Neon City", "Neon City opens with 5 wins")
	var neon_career: Dictionary = load("res://core/eater_career.gd").clean({"runs":3,"regions":[{"runs":1},{},{},{},{}]})
	check(neon_career.regions.size()==6 and int(neon_career.regions[0].runs)==1 and int(neon_career.regions[5].runs)==0, "Old five-arena careers gain an empty Neon City record")
	var nv = game.eater_view
	nv.show()
	nv.region_picker.select(16)
	nv._preview_region(16)
	check(nv.run.region==5 and nv._stage_region()==5 and nv.stage_pick==1 and nv._mode_info(16)[0]!=null, "Neon City in the picker previews its arena with stages")
	nv.region_picker.select(0)
	nv._preview_region(0)
	nv.hide()
	# Classic path tower defense.
	var TDR = load("res://core/tower_defense.gd")
	var ctd_layout_ok := true
	for ctd_map in TDR.MAPS:
		for ctd_spot in ctd_map.spots:
			var ctd_road := INF
			for ctd_route in [ctd_map.path,ctd_map.get("alt",ctd_map.path)]:
				ctd_road = minf(ctd_road,TDR.distance_to_path(ctd_spot,ctd_route))
			if ctd_road<TDR.SPOT_RADIUS+40.0 or ctd_road>175.0 or ctd_spot.x<0 or ctd_spot.y<0 or ctd_spot.x>TDR.FIELD.x or ctd_spot.y>TDR.FIELD.y:
				ctd_layout_ok = false
			for ctd_other in ctd_map.spots:
				if ctd_other!=ctd_spot and Vector2(ctd_other).distance_to(ctd_spot)<2.0*TDR.SPOT_RADIUS:
					ctd_layout_ok = false
	check(ctd_layout_ok, "Tower defense build spots sit beside the road (in tower reach), inside the board, without overlap")
	var ctd_run = TDR.new()
	ctd_run.start(0)
	check(ctd_run.money==TDR.START_MONEY and ctd_run.lives==TDR.START_LIVES and ctd_run.towers.size()==TDR.MAPS[0].spots.size() and ctd_run.total_length>2000.0, "A tower defense round starts with money, lives and empty build spots")
	check(ctd_run.build(0,TDR.CANNON) and ctd_run.money==TDR.START_MONEY-TDR.build_cost(TDR.CANNON) and not ctd_run.build(0,TDR.TESLA), "Building a tower costs money and blocks the spot")
	var ctd_before: int = ctd_run.money
	check(ctd_run.upgrade(0) and int(ctd_run.towers[0].level)==2 and ctd_run.money<ctd_before, "Towers upgrade for money")
	ctd_run.money = 0
	check(not ctd_run.upgrade(0) and not ctd_run.build(1,TDR.CANNON), "No money: no building, no upgrade")
	var ctd_sell: int = ctd_run.sell_value(0)
	check(ctd_run.sell(0) and ctd_run.money==ctd_sell and int(ctd_run.towers[0].type)==-1 and ctd_sell<TDR.build_cost(TDR.CANNON)+int(TDR.TOWERS[0].cost[1]), "Selling refunds part of the spent money")
	check(TDR.wave_units(5).has(TDR.BOSS) and TDR.wave_units(15).has(TDR.BOSS) and not TDR.wave_units(4).has(TDR.BOSS) and TDR.wave_units(6).has(TDR.SWARM) and TDR.wave_units(12).size()>TDR.wave_units(2).size(), "Waves grow, swarms and bosses arrive on fixed waves")
	var ctd_idle = TDR.new()
	ctd_idle.start(0)
	ctd_idle.call_wave()
	for ctd_i in range(60*240):
		ctd_idle.step(1.0/60.0)
		if not ctd_idle.running:
			break
	check(ctd_idle.lost and ctd_idle.lives==0 and not ctd_idle.won and ctd_idle.leaked>0, "Without towers the enemies reach the core and the round is lost")
	var ctd_win = TDR.new()
	ctd_win.start(0)
	ctd_win.call_wave()
	var ctd_plan := [0,0,0,0,0,0,0,0,0,0,0,0]
	var ctd_built := 0
	for ctd_i in range(60*1200):
		if ctd_built<ctd_plan.size():
			if ctd_win.build(ctd_built,ctd_plan[ctd_built]):
				ctd_built += 1
		else:
			for ctd_k in range(ctd_win.towers.size()):
				if ctd_win.upgrade(ctd_k):
					break
		ctd_win.step(1.0/60.0)
		ctd_win.take_events()
		if not ctd_win.running:
			break
	check(ctd_win.won and ctd_win.wave==TDR.WAVES and ctd_win.stars()>=2 and ctd_win.kills>200, "A solid tower plan beats all 15 waves of the first map")
	var ctd_kinds := {}
	var ctd_tesla = TDR.new()
	ctd_tesla.start(0)
	ctd_tesla.money = 9999
	for ctd_k in range(4):
		ctd_tesla.build(ctd_k,[TDR.FROST,TDR.TESLA,TDR.CANNON,TDR.LASER][ctd_k])
	ctd_tesla.call_wave()
	for ctd_i in range(60*90):
		if ctd_tesla.wave<4:
			ctd_tesla.call_wave()
		ctd_tesla.step(1.0/60.0)
		for ctd_e in ctd_tesla.take_events():
			ctd_kinds[ctd_e.kind] = true
	check(ctd_kinds.has("tesla") and ctd_kinds.has("frost") and ctd_kinds.has("cannon") and ctd_kinds.has("kill") and ctd_kinds.has("cleared"), "All tower types fire and waves clear with a bonus")
	var ctd_data := {"coins":0,"hero":load("res://core/hero_progress.gd").defaults(),"destroyer_pass":load("res://core/destroyer_pass.gd").defaults()}
	var ctd_reward: Dictionary = ctd_win.settle(ctd_data)
	check(int(ctd_reward.coins)>=2500 and int(ctd_data.tower_defense.open)==2 and int(ctd_data.tower_defense.stars[0])==ctd_win.stars() and int(ctd_reward.opened)==1 and int(ctd_data.coins)==int(ctd_reward.coins), "Winning pays coins, saves the stars and opens the next map")
	check(ctd_win.settle(ctd_data).is_empty(), "A round pays only once")
	var ctd_clean: Dictionary = TDR.clean({"open":99,"stars":[7,-2,"x"],"endless":[5],"wins":-4})
	check(int(ctd_clean.open)==TDR.MAPS.size() and ctd_clean.stars==[3,0,0,0,0,0] and ctd_clean.endless==[5,0,0,0,0,0] and int(ctd_clean.wins)==0 and TDR.clean(null)==TDR.defaults(), "Tower defense save data is cleaned on load")
	var ctd_end = TDR.new()
	ctd_end.start(0,true)
	ctd_end.wave = 16
	check(ctd_end.can_call_wave() and TDR.hp_scale(20,0)>TDR.hp_scale(15,0)*1.5, "Endless keeps sending stronger waves after wave 15")
	var ctd_strike = TDR.new()
	ctd_strike.start(0)
	check(not ctd_strike.strike(Vector2(300,150)), "The airstrike waits for the first wave")
	ctd_strike.call_wave()
	for ctd_i in range(60*int(TDR.STRIKE_FIRST+1.0)):
		ctd_strike.step(1.0/60.0)
	var ctd_target: Vector2 = ctd_strike.enemies[0].p
	var ctd_count: int = ctd_strike.enemies.size()
	check(ctd_strike.strike_ready() and ctd_strike.strike(ctd_target) and ctd_strike.enemies.size()<ctd_count and ctd_strike.strike_cd==TDR.STRIKE_COOLDOWN and not ctd_strike.strike(ctd_target), "The airstrike destroys enemies around the target, then recharges")
	var ctd_next: Dictionary = ctd_strike.next_wave_counts()
	check(int(ctd_next.get(TDR.RUNNER,0))>0 and not ctd_next.has(TDR.BOSS) and TDR.new().next_wave_counts().is_empty()==false, "The next wave preview lists its enemy types")
	var ctd_neon = TDR.new()
	ctd_neon.start(5)
	ctd_neon.money = 9999
	ctd_neon.call_wave()
	for ctd_i in range(60*4):
		ctd_neon.step(1.0/60.0)
	var ctd_routes := {}
	for ctd_e in ctd_neon.enemies:
		ctd_routes[int(ctd_e.r)] = true
	check(ctd_neon.routes.size()==2 and ctd_routes.size()==2 and ctd_neon.point_at(ctd_neon.route_length(1),1)==ctd_neon.core_position(), "Neon City sends enemies through two entrances to the same core")
	var ctd_ice = TDR.new()
	ctd_ice.start(3)
	var ctd_lava = TDR.new()
	ctd_lava.start(4)
	check(ctd_ice.map_speed()>1.0 and ctd_lava.map_armor()>0.0 and TDR.defaults().stars.size()==TDR.MAPS.size() and TDR.MAPS.size()==6, "Six maps; ice speeds enemies up, magma armors them")
	var tdv = game.td_view
	game._open_tower_defense()
	check(tdv.visible and tdv.start_panel.visible and not tdv.map_buttons[0].disabled and tdv.map_buttons[1].disabled == (int(game.data.tower_defense.open)<2), "The tower defense screen opens on the map choice; later maps stay locked")
	tdv._start()
	check(tdv.run.running and tdv.play_column.visible and not tdv.start_panel.visible, "Starting a map shows the board")
	tdv.tap_world(tdv.run.towers[2].p)
	check(tdv.selected==2 and tdv.build_grid.visible, "Tapping a build spot opens the tower choice")
	tdv._build(1)
	check(int(tdv.run.towers[2].type)==1 and tdv.tower_row.visible and tdv.sell_button.text.contains("+"), "Building from the bar places the tower and shows upgrade/sell")
	tdv._toggle_strike()
	check(not tdv.strike_armed and tdv.strike_button.disabled, "The airstrike button is locked until it is ready")
	var hint_types := []
	var hint_free: String = tdv._idle_hint()
	for tower in tdv.run.towers:
		hint_types.append(tower.type)
		tower.type = 0
	var hint_full: String = tdv._idle_hint()
	for i in range(hint_types.size()):
		tdv.run.towers[i].type = hint_types[i]
	check(hint_free.contains("+") and not hint_full.contains("+") and hint_full!=hint_free, "The hint stops asking for a new tower once every spot is taken")
	# Tower art and sounds: drawn plates/heads, build-button pictures, own sounds per action.
	var twa_ok: bool = tdv.TOWER_BASES.size()==4 and tdv.TOWER_HEADS.size()==4 and tdv.build_buttons[0].icon!=null and tdv.build_buttons[0].icon.get_size()==Vector2(30,30)
	check(twa_ok, "Towers have drawn art and the build buttons show the tower")
	var snd_was: bool = tdv.sound_on
	tdv.sound_on = true
	tdv.sfx.last_time.clear()
	tdv.run._event("build",tdv.run.towers[0].p,0)
	tdv.run._event("upgrade",tdv.run.towers[0].p,2)
	tdv.run._event("sell",tdv.run.towers[0].p,0)
	tdv._consume_events()
	check(tdv.sfx.last_time.has("build") and tdv.sfx.last_time.has("levelup") and tdv.sfx.last_time.has("sell"), "Building, upgrading and selling each play their own sound")
	tdv.sound_on = snd_was
	tdv.run.money = 999
	tdv.run.build(5,0)
	tdv.run.take_events()
	tdv.run._event("cannon",tdv.run.towers[5].p,1)
	tdv._consume_events()
	var mz_ok := false
	for mz_fx in tdv.fx:
		if str(mz_fx.kind)=="muzzle":
			mz_ok = true
	check(mz_ok and tdv.GATE_FRAME!=null and tdv.GATE_CORE!=null, "Cannon shots flash at the muzzle; spawn gates have art")
	# Polish: level-up effect, core-critical warning, endless record banner.
	var pol_money: int = tdv.run.money
	tdv.run.money = 999
	tdv._upgrade()
	tdv._consume_events()
	var pol_up := false
	for pol_fx in tdv.fx:
		if str(pol_fx.kind)=="upgrade" and int(pol_fx.v)==2:
			pol_up = true
	check(pol_up and int(tdv.run.towers[2].level)==2, "Upgrading a tower plays its own level-up effect")
	var pol_lives: int = tdv.run.lives
	tdv.run.lives = 4
	tdv.run._event("leak",tdv.run.towers[0].p,1)
	tdv._consume_events()
	var pol_low: bool = tdv.banner_time>0.0 and tdv.low_warned and (tdv.banner.contains("KERN") or tdv.banner.contains("CORE"))
	tdv.banner_time = 0.0
	tdv.run._event("leak",tdv.run.towers[0].p,1)
	tdv._consume_events()
	check(pol_low and tdv.banner_time==0.0, "Losing the core down to a few lives warns once")
	var pol_wave: int = tdv.run.wave
	var pol_record: int = int(tdv.state.endless[tdv.run.map_index])
	tdv.state.endless[tdv.run.map_index] = 3
	tdv.run.endless = true
	tdv.run.wave = 4
	tdv.run._event("wave",tdv.run.towers[0].p,0)
	tdv._consume_events()
	var pol_rec_banner: String = tdv.banner
	tdv.run.wave = 5
	tdv.run._event("wave",tdv.run.towers[0].p,0)
	tdv._consume_events()
	check((pol_rec_banner.contains("REKORD") or pol_rec_banner.contains("RECORD")) and not (tdv.banner.contains("REKORD") or tdv.banner.contains("RECORD")), "Endless shows a record banner exactly when the best wave is beaten")
	tdv.run.endless = false
	tdv.run.wave = pol_wave
	tdv.run.lives = pol_lives
	tdv.run.money = pol_money
	tdv.state.endless[tdv.run.map_index] = pol_record
	# Result: board dimmed behind the card, final coin text right away when effects are reduced.
	var pol_reduced: bool = tdv.reduced
	tdv.reduced = true
	tdv.report({"coins":1234,"xp":0,"stars":0},game.data.get("tower_defense",{}))
	check(tdv.result_panel.visible and tdv.result_text.text.contains("+1234"), "Tower defense result shows the coins (no count-up with reduced effects)")
	tdv.reduced = false
	tdv.report({"coins":900,"xp":0,"stars":0},game.data.get("tower_defense",{}))
	var pol_tween_ok: bool = tdv.coin_tween!=null and tdv.coin_tween.is_valid()
	tdv.report({"coins":50,"xp":0,"stars":0},game.data.get("tower_defense",{}))
	tdv.coin_tween.custom_step(5.0)
	check(pol_tween_ok and tdv.result_text.text.contains("+50 ") and not tdv.result_text.text.contains("+900"), "Coins count up to the final amount; a new result replaces a running count")
	tdv.reduced = pol_reduced
	tdv.result_panel.hide()
	var ctd_coins_before: int = int(game.data.coins)
	tdv._leave()
	check(not tdv.visible and not tdv.run.running and int(game.data.coins)>=ctd_coins_before and game.menu_layer.visible, "Leaving mid-round settles safely and returns to the menu")
	game.eater_view.show()
	game.eater_view.region_picker.select(13)
	game.eater_view._preview_region(13)
	check(game.eater_view.classic_td_button.visible, "World Eater Defense links to the classic tower defense")
	game.eater_view._preview_region(0)
	check(not game.eater_view.classic_td_button.visible, "Other modes hide the classic tower defense link")
	game.eater_view.hide()
	var presets_text := FileAccess.get_file_as_string("res://export_presets.cfg")
	check(presets_text.contains("gradle_build/target_sdk=\"36\""), "Android export targets API 36 (Google Play requirement for new apps since 31.08.2026)")
	check(presets_text.count("permissions/vibrate=true")==2, "Both Android presets request the vibrate permission")
	var other_permissions := 0
	for preset_line in presets_text.split("\n"):
		if preset_line.begins_with("permissions/") and preset_line.ends_with("=true") and not preset_line.begins_with("permissions/vibrate="):
			other_permissions += 1
	var policy_text := FileAccess.get_file_as_string("res://docs/store/DATENSCHUTZ.md")
	check(other_permissions==0 and not presets_text.contains("permissions/custom_permissions=PackedStringArray(\"") and not game.BuildInfo.online_available() and policy_text.contains("keine Verbindungen zu Servern"), "Release asks for vibration only and stays offline, as the privacy policy says (change DATENSCHUTZ.md first)")
	var floors_opaque := true
	for floor_tex in game.eater_view.REGION_FLOORS:
		var floor_img: Image = floor_tex.get_image()
		if floor_img.is_compressed(): floor_img.decompress()
		for fy in range(0,floor_img.get_height(),4):
			for fx in range(0,floor_img.get_width(),4):
				if floor_img.get_pixel(fx,fy).a<0.999: floors_opaque = false
	check(floors_opaque, "Arena floors are opaque (the map draws nothing underneath them)")
	game.eater_view.hide()
	game.td_view.hide()
	game.online_view.hide()
	var backdrop_shown: bool = game.backdrop_layers.size()==4 and game.backdrop_layers.all(func(layer): return layer.visible)
	game._open_eater()
	var backdrop_hidden: bool = game.backdrop_layers.all(func(layer): return not layer.visible)
	game.eater_view.hide()
	game._show_menu()
	check(backdrop_shown and backdrop_hidden and game.backdrop_layers.all(func(layer): return layer.visible), "Menu backdrop is hidden behind World Eater and back on the menu")
	var spawn_safe := true
	var spawn_probe = load("res://core/world_eater.gd").new()
	for region_probe in range(6):
		spawn_probe.start(4700+region_probe,region_probe)
		for vent_at in spawn_probe.vent_centers:
			if spawn_probe.pos.distance_to(vent_at)<spawn_probe.VENT_RADIUS+spawn_probe.radius+60.0:
				spawn_safe = false
	spawn_probe.start_endless(4710)
	for depth_probe in range(1,21):
		spawn_probe.hp = 100.0
		spawn_probe.running = false
		spawn_probe.expedition_pending = true
		spawn_probe.advance_expedition(0)
		for vent_at in spawn_probe.vent_centers:
			if spawn_probe.pos.distance_to(vent_at)<spawn_probe.VENT_RADIUS+spawn_probe.radius+60.0:
				spawn_safe = false
	check(spawn_safe and spawn_probe.endless_depth==20, "No region or endless sector spawns the player on a vent")
	var scaled_vents: bool = true
	for vent_at in spawn_probe.vent_centers:
		if vent_at.x>spawn_probe.map_size.x or vent_at.y>spawn_probe.map_size.y:
			scaled_vents = false
	check(scaled_vents and spawn_probe.map_size.x>3000.0, "Endless hazards stay inside the scaled map")
	var roomy = load("res://core/world_eater.gd").new()
	roomy.start_endless(4720)
	var roomy_ok := true
	for depth_room in range(1,13):
		roomy.hp = 100.0
		roomy.running = false
		roomy.expedition_pending = true
		roomy.advance_expedition(0)
		var landmarks := 0
		for actor in roomy.actors:
			if int(actor.kind)==3:
				landmarks += 1
		if landmarks==0 or roomy.actors.size()>roomy.MAX_ACTORS-5:
			roomy_ok = false
	check(roomy_ok, "Deep endless sectors keep their buildings and room for enemies")
	roomy.actors.clear()
	var wallet_dir := "user://wallet_probe.json"
	var legacy_wallet := FileAccess.open(wallet_dir,FileAccess.WRITE)
	legacy_wallet.store_string(JSON.stringify({"version":game.Store.SAVE_VERSION,"coins":777777,"stage":12}))
	legacy_wallet.close()
	var migrated_wallet: Dictionary = game.Store._read(wallet_dir)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(wallet_dir))
	check(int(migrated_wallet.coins)==777777 and int(migrated_wallet.classic_coins)==777777, "Saves from before the wallet split keep their coins and seed the Classic wallet")
	var split_save: Dictionary = game.Store.defaults()
	game.data = split_save
	game.data.stage = 20
	var shared_before: int = int(game.data.coins)
	game._credit_classic(5000)
	check(int(game.data.coins)==shared_before and int(game.data.classic_coins)==5000, "Classic rewards do not inflate the shared wallet")
	game.data = game.Store.defaults()
	game._open_eater()
	game.eater_view.region_picker.select(0)
	game.eater_view._start()
	var outro_run = game.eater_view.run
	var outro_wins_before: int = int(game.data.eater_wins)
	outro_run.running = false
	outro_run.won = true
	game.eater_view.outro_left = 0.8
	game.eater_view._menu_pressed()
	check(outro_run.settled and int(game.data.eater_wins)==outro_wins_before+1, "Leaving during the victory outro still pays the win")
	game._open_eater()
	game.eater_view.region_picker.select(6)
	game.eater_view._start()
	var leave_run = game.eater_view.run
	leave_run.running = false
	leave_run.won = true
	leave_run.expedition_pending = true
	leave_run.expedition_clears = 1
	var leave_coins: int = int(game.data.coins)
	game.eater_view._menu_pressed()
	check(leave_run.settled and leave_run.extracted and int(game.data.coins)>leave_coins, "Leaving between expedition arenas secures the loot")
	game._open_eater()
	game.eater_view.region_picker.select(0)
	game.eater_view._start()
	var card_run = game.eater_view.run
	card_run.choosing = true
	card_run.offers.assign([0,1,2])
	game.eater_view._menu_pressed()
	check(card_run.running and game.eater_view.paused_run and game.eater_view.visible, "MENU on the upgrade cards pauses instead of ending the run")
	game.eater_view._leave()
	game._open_rush()
	game.rush_view._start()
	game.rush_view._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	var rush_left: float = game.rush_view.run.remaining
	game.rush_view._process(0.0)
	check(game.rush_view.paused and not game.rush_view.is_processing() and game.rush_view.run.running, "Rush pauses when the app loses focus")
	game.rush_view._start()
	check(not game.rush_view.paused and game.rush_view.is_processing() and is_equal_approx(game.rush_view.run.remaining,rush_left), "Rush continues where it paused")
	game._back_step()
	check(game.rush_view.visible and game.rush_view.paused and game.rush_view.run.running, "Android Back pauses a running Rush round first")
	game._back_step()
	check(not game.rush_view.visible and not game.rush_view.run.running and game.menu_layer.visible, "Android Back leaves Rush cleanly to the menu")
	game.data = game.Store.defaults()
	check(not game._login_ready() and game._next_goal(0)[0]=="play", "No login bonus before the first World Eater run")
	game.data.eater_career.runs = 1
	check(game._login_ready() and game._next_goal(0)[0]=="login", "Open login day is the next goal once rewards unlock")
	game._show_menu()
	check(not game.login_dialog or not game.login_dialog.visible, "Login calendar never pops up by itself")
	game._refresh_reward_center()
	check(game.reward_login_button.text.ends_with("1") and game.reward_button.text.ends_with("1"), "Login day shows in the rewards page and menu badge")
	var login_before: int = game.data.coins
	game._open_login()
	game._claim_login()
	check(not game._login_ready() and game.data.coins>login_before and game._next_goal(0)[0]!="login", "Claimed login day leaves the next goal")
	game.login_dialog.hide()
	# Expedition rewards scale with progress: an early loss pays like one region, a win the full cap.
	var cap_rules = load("res://core/world_eater.gd").new()
	var cap_data: Dictionary = load("res://core/progress_store.gd").defaults()
	cap_rules.start_expedition(11)
	cap_rules.expedition = true
	cap_rules.expedition_length = 4
	cap_rules.running = false
	cap_rules.settled = false
	cap_rules.expedition_pending = false
	cap_rules.won = false
	cap_rules.expedition_clears = 0
	cap_rules.score = 150000
	var cap_loss: Dictionary = cap_rules.settle(cap_data)
	check(int(cap_loss.coins)<=roundi(10000*(1.0+cap_rules.coin_bonus)), "first-arena expedition loss pays no more than a region win")
	cap_rules.settled = false
	cap_rules.expedition_clears = 2
	var cap_half: Dictionary = cap_rules.settle(cap_data)
	check(int(cap_half.coins)==roundi(18750*(1.0+cap_rules.coin_bonus)), "expedition loss after half the arenas pays half way to the cap")
	cap_rules.settled = false
	cap_rules.won = true
	cap_rules.expedition_clears = 4
	var cap_win: Dictionary = cap_rules.settle(cap_data)
	check(int(cap_win.coins)==roundi(30000*(1.0+cap_rules.coin_bonus)), "finished expedition pays the full cap")
	var preview_rules = load("res://core/world_eater.gd").new()
	preview_rules.start_expedition(12,true)
	preview_rules.running = false
	preview_rules.expedition_pending = true
	preview_rules.expedition_clears = 2
	preview_rules.score = 80000
	var preview_coins: int = preview_rules.coin_payout()
	preview_rules.extract_expedition()
	var preview_reward: Dictionary = preview_rules.settle(load("res://core/progress_store.gd").defaults())
	check(preview_coins>0 and int(preview_reward.coins)==preview_coins, "extract preview shows exactly the coins extraction pays")
	var region_loss = load("res://core/world_eater.gd").new()
	region_loss.start(21)
	region_loss.running = false
	region_loss.won = false
	region_loss.score = 60000
	var region_win = load("res://core/world_eater.gd").new()
	region_win.start(21)
	region_win.running = false
	region_win.won = true
	region_win.score = 60000
	check(region_win.coin_payout()>region_loss.coin_payout() and region_loss.coin_payout()==7500, "A won region pays more coins than a lost one")
	var surv_cap = load("res://core/world_eater.gd").new()
	surv_cap.start_survival(13)
	surv_cap.running = false
	surv_cap.won = false
	surv_cap.survival_bosses = 1
	surv_cap.score = 120000
	var surv_cap_reward: Dictionary = surv_cap.settle(load("res://core/progress_store.gd").defaults())
	check(int(surv_cap_reward.coins)==18333, "survival loss after one boss pays a third of the way to the cap")
	game._open_settings()
	game._fit_dialog_height(game.settings_dialog, 1200)
	check(game.settings_dialog.size.y < 900, "Short dialogs shrink to their content instead of filling the screen")
	game.settings_dialog.hide()
	var view = game.eater_view
	check(view._grouped(18130)=="18 130" and view._grouped(83)=="83" and view._grouped(1000000)=="1 000 000", "result: score shown with digit groups")
	view._fill_result_chips({"coins":10000,"xp":109,"chest":true,"bonus_chest":false,"crystals":2,"scrap":0})
	await process_frame
	check(view.result_chips.get_child_count()==4, "result: one chip per reward, zero amounts hidden")
	view._fill_result_chips({"coins":83,"xp":6})
	await process_frame
	check(view.result_chips.get_child_count()==2, "result: chips rebuilt for each run")
	var store_script = load("res://core/progress_store.gd")
	var bump := func(d: Dictionary) -> Dictionary:
		d["new_field"] = int(d.coins)*2
		return d
	var migrated_save: Dictionary = store_script.migrate({"version":1,"coins":21,"custom":"kept"},2,{1:bump})
	check(migrated_save.version==2 and migrated_save.new_field==42 and migrated_save.custom=="kept" and migrated_save.coins==21, "save migration runs steps in order and keeps unknown data")
	check(store_script.migrate({"version":1,"coins":1},3,{1:bump}).is_empty(), "save migration refuses a gap instead of guessing")
	check(store_script.migrate({"version":1,"coins":5}).coins==5, "current saves pass migration unchanged")
	var had_future := FileAccess.file_exists(store_script.FUTURE)
	var probe := FileAccess.open("user://zz_future_probe.json",FileAccess.WRITE)
	probe.store_string(JSON.stringify({"version":store_script.SAVE_VERSION+1,"coins":999}))
	probe.close()
	check(store_script._read("user://zz_future_probe.json").is_empty(), "save from a newer build is not misread")
	check(FileAccess.file_exists(store_script.FUTURE), "save from a newer build is preserved as a copy")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://zz_future_probe.json"))
	if not had_future:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(store_script.FUTURE))
	var manifest = load("res://art/asset_manifest.gd")
	var manifest_ok := true
	for key in manifest.ENTRIES:
		var entry: Dictionary = manifest.ENTRIES[key]
		var tex: Texture2D = atlas_skin.art(key)
		if not ResourceLoader.exists(entry["path"]) or tex==null or tex.get_width()!=tex.get_height():
			manifest_ok = false
			push_error("asset manifest entry broken: "+key)
	check(manifest_ok, "asset manifest: every pipeline asset loads, square, ("+str(manifest.ENTRIES.size())+" entries)")
	check(atlas_skin.manifest_path("nonexistent_test_asset")=="" and atlas_skin.manifest_anchor("nonexistent_test_asset")==Vector2(0.5,0.5), "asset manifest: unknown keys fall back to built-in art")
	game.eater_view.run.energy=67
	game.eater_view._refresh()
	check(game.eater_view.energy_bar.value==67, "energy bar displays live model value")
	for sprite_name in ["player_mk1","player_mk2","player_mk3","player_mk4","scout","shooter","heavy","colossus","sentinel","leviathan","truck","repair","vent","loot_energy","joystick_base","joystick_knob"]:
		var texture_path: String = "res://art/world_eater/"+sprite_name+".webp"
		var expected: String = atlas_skin.manifest_path(sprite_name) if atlas_skin.manifest_path(sprite_name)!="" else texture_path
		check(ResourceLoader.exists(texture_path) and atlas_skin.art(sprite_name)==load(expected), "high-resolution imported sprite "+sprite_name+" (manifest first, original kept as fallback)")
	check(game.eater_view.joystick_base!=null and game.eater_view.joystick_knob!=null and game.eater_view.repair_art!=null and game.eater_view.vent_art!=null, "new touch and reactor sprites assigned")
	check(game.eater_view.enemy_variants[0]==atlas_skin.art("scout") and game.eater_view.enemy_variants[1]==atlas_skin.art("shooter") and game.eater_view.enemy_variants[2]==atlas_skin.art("heavy"), "distinct high-resolution enemy art assigned")
	var new_mech: bool = atlas_skin.manifest_path("player_mk2")!=""
	check(game.eater_view.blast_frames.size()==12 and (game.eater_view.run_frames.size()==(0 if new_mech else 8)) and (game.eater_view.dash_frames.size()==(0 if new_mech else 4)), "animation frames: blast loaded; old run/dash frames only with the old mech")
	for frames in [game.eater_view.run_frames,game.eater_view.dash_frames,game.eater_view.blast_frames]:
		for frame in frames:
			check(frame!=null and frame.get_width()>96 and frame.get_height()>96, "high-resolution animation texture")
	for atlas_name in ["crate","tire","soda","explosive","toolbox","engine","barrel","dumpster","battery","gears","scrap","shipping_crate","bollard","fuel_tank","buoy","chest_legendary","console","coolant","plasma_battery","hazard_barrel","reactor_core","cables","beam_emitter","containment","reactor_wall","pillar","shack","crusher","workshop","container_blue","container_red","warehouse","hit"]:
		var packed_texture: Texture2D = atlas_skin.art(atlas_name)
		check(packed_texture is AtlasTexture or (atlas_skin.manifest_path(atlas_name)!="" and packed_texture==load(atlas_skin.manifest_path(atlas_name))), "environment art "+atlas_name+" (atlas or wave asset)")
		if packed_texture is AtlasTexture:
			var packed_region: Rect2 = packed_texture.region
			check(Rect2(Vector2.ZERO,packed_texture.atlas.get_size()).encloses(packed_region), "atlas crop bounds "+atlas_name)
	check(game.eater_view.props[0]==atlas_skin.art("crate") and game.eater_view.reactor_props[0]==atlas_skin.art("console") and game.eater_view.harbor_props[0]==atlas_skin.art("shipping_crate"), "all three regions use generated environment textures")
	check(game.eater_view.building_art[0]==atlas_skin.art("shack") and game.eater_view.reactor_buildings[0]==atlas_skin.art("reactor_core") and game.eater_view.harbor_buildings[0]==atlas_skin.art("container_blue"), "all three regions use generated structure textures")
	check(game.eater_view.impact_art==atlas_skin.art("hit") and game.eater_view.vault_art==atlas_skin.art("chest_legendary"), "generated impact and vault textures assigned")
	for ui_name in atlas_skin.UI_FX_RECTS:
		var ui_texture: Texture2D = atlas_skin.art(ui_name)
		check(ui_texture is AtlasTexture or (atlas_skin.manifest_path(ui_name)!="" and ui_texture==load(atlas_skin.manifest_path(ui_name))), "UI and VFX "+ui_name+" (atlas or wave asset)")
		if ui_texture is AtlasTexture:
			check(Rect2(Vector2.ZERO,ui_texture.atlas.get_size()).encloses(ui_texture.region), "UI and VFX crop bounds "+ui_name)
	check(game.eater_view.fx_art.size()==20 and game.eater_view.fx_art["plasma"]==atlas_skin.art("plasma"), "combat texture bank loaded")
	check(game.eater_view.health.get_theme_stylebox("fill") is StyleBoxFlat and game.eater_view.energy_bar.get_theme_stylebox("fill") is StyleBoxFlat and game.eater_view.boss_bar.get_theme_stylebox("fill") is StyleBoxFlat, "styled dynamic bar fills")
	game.eater_view.run.hp=47
	game.eater_view.run.energy=23
	game.eater_view._refresh()
	check(game.eater_view.health.value==47 and game.eater_view.energy_bar.value==23, "live meters remain tied to model")
	check(game.eater_view.victory_art==atlas_skin.art("victory_banner") and game.eater_view.defeat_art==atlas_skin.art("defeat_banner"), "result artwork assigned")
	check(game.chest_art[0]==atlas_skin.art("chest_common") and game.chest_art[1]==atlas_skin.art("chest_rare"), "generated reward chest artwork assigned")
	check(game.menu_layer is ScrollContainer and game.menu_nav.get_child_count()==6,"scrollable main menu contains all six secondary destinations (missions live in the reward center)")
	check(game.menu_panel.custom_minimum_size.x<=1120,"main menu panel bounded on wide screens")
	game._open_eater()
	game.eater_view._start()
	game.eater_view.run.hp=63
	game.eater_view.run.energy=45
	game.eater_view.run.boss_spawned=true
	game.eater_view.run.boss_health=500
	game.eater_view._refresh()
	check(game.eater_view.hp_text.text.contains("63") and game.eater_view.energy_text.text.contains("45"),"compact HUD shows live meter numbers")
	check(game.eater_view.boss_hud.visible and game.eater_view.boss_hud.get_parent()==game.eater_view.field and game.eater_view.boss_hud.mouse_filter==Control.MOUSE_FILTER_IGNORE,"boss HUD overlays arena without blocking input")
	var map_corner: Vector2 = game.eater_view._minimap_point(game.eater_view.run.map_size,Vector2.ZERO)
	check(map_corner.length()<50.0 and game.eater_view.minimap_art==atlas_skin.art("minimap_ring"),"minimap coordinates stay inside generated frame")
	game.eater_view.run.running=false
	game.eater_view.run.settled=true
	game.eater_view._finish()
	check(game.eater_view.result_card.visible and game.eater_view.result_dim.visible and game.eater_view.result_image.texture==game.eater_view.defeat_art,"result overlay presents actual outcome art over a dimmed field")
	check(game.eater_view.result_best_badge.visible==game.eater_view.result_new_best, "result: new-best badge matches the record check")
	game.eater_view._start()
	check(not game.eater_view.result_card.visible and not game.eater_view.result_dim.visible,"new run clears result overlay")
	game.eater_view._leave()
	game._refresh_daily()
	check(game.daily_rows.get_children().filter(func(c): return c is PanelContainer).size()==3 and game.daily_rows.get_children().filter(func(c): return c is Button).size()==2,"daily missions include challenge shortcut and graphic cards")
	game._open_eater()
	game.eater_view._start()
	var presentation = game.eater_view
	check(presentation.floor_details.size()==90 and presentation.light_texture!=null and presentation.vignette_texture!=null,"arena detail and lighting textures initialized")
	var rng_before: int = presentation.run.rng.state
	presentation._reset_scene_fx()
	check(presentation.run.rng.state==rng_before,"decoration uses independent randomness")
	presentation.reduced=false
	for i in range(60):
		presentation._remember_destruction({"kind":2,"p":Vector2(200,200),"r":100.0})
	check(presentation.scars.size()==32 and presentation.smoke_puffs.size()==18,"destruction visuals bounded")
	presentation.reduced=true
	presentation._reset_scene_fx()
	presentation._remember_destruction({"kind":2,"p":Vector2(200,200),"r":100.0})
	check(presentation.scars.is_empty() and presentation.smoke_puffs.is_empty(),"reduced effects skip optional debris")
	presentation.run.boss_spawned=true
	var elapsed_before: float = presentation.run.elapsed
	presentation._update_scene_fx(0.01)
	check(presentation.intro_left>0 and presentation.seen_boss and presentation.run.elapsed==elapsed_before,"boss announcement does not change model clock")
	presentation.run.boss_phase=2
	presentation._update_scene_fx(0.01)
	check(presentation.seen_phase==2 and presentation.intro_title.contains("2"),"boss phase notification")
	presentation._leave()
	var tactical = load("res://core/world_eater.gd").new()
	tactical.start(451,0)
	tactical.actors.clear()
	tactical.pos=tactical.stations[0].p
	tactical._station_tick(2.0)
	check(tactical.stations_captured==0,"stations activate after initial six seconds")
	tactical.elapsed=6.0
	tactical.add_actor(tactical.pos,20,50,1)
	tactical._station_tick(2.0)
	check(tactical.station_contested and tactical.stations_captured==0,"enemy proximity contests tactical station")
	tactical.actors.clear()
	tactical._station_tick(1.0)
	check(tactical.station_focus==0 and tactical.stations[0].progress==1.0,"station capture tracks hold time")
	tactical.pos=Vector2(900,650)
	tactical._station_tick(1.0)
	check(tactical.stations[0].progress<1.0,"abandoned station loses partial progress")
	tactical.pos=tactical.stations[0].p
	tactical._station_tick(2.0)
	check(tactical.damage==24.0 and tactical.energy==20 and tactical.stations_captured==1 and tactical.score==250,"scrapyard recycler grants run damage and energy")
	tactical._station_tick(5.0)
	check(tactical.damage==24.0 and tactical.score==250,"captured station cannot pay twice")
	tactical.start(452,1)
	tactical.elapsed=6.0
	tactical.actors.clear()
	tactical.pos=tactical.stations[0].p
	tactical._station_tick(2.0)
	check(tactical.vent_shutdown==12.0 and tactical.energy==35,"reactor relay shuts down vents")
	tactical.pos=tactical.vent_centers[0]
	tactical.vent_clock=3.0
	tactical._region_tick(0.01)
	check(tactical.hp==100.0,"disabled vent deals no damage")
	tactical._station_tick(12.0)
	tactical._region_tick(0.01)
	check(tactical.hp==91.0,"vent hazard resumes after shutdown")
	tactical.start(453,2)
	tactical.elapsed=6.0
	tactical.actors.clear()
	tactical.hp=50
	tactical.pos=tactical.stations[0].p
	tactical._station_tick(2.0)
	check(tactical.cargo_jam==14.0 and tactical.hp==70.0,"harbor station slows cargo and repairs hero")
	tactical.add_actor(Vector2(100,580),34,115,6,0)
	tactical._step(0.05,Vector2.ZERO)
	check(tactical.actors[0].p.x>100.0 and tactical.actors[0].p.x<102.0,"cargo actually moves at reduced speed")
	tactical.start(454,0)
	check(tactical.stations.size()==2 and tactical.stations_captured==0 and tactical.cargo_jam==0.0 and tactical.vent_shutdown==0.0,"station effects reset between arenas")
	var elite = load("res://core/world_eater.gd").new()
	elite.start(461,0)
	elite.actors.clear()
	elite.elapsed=27.0
	elite._elite_spawn_tick()
	check(elite.actors.is_empty(),"elite does not spawn early")
	elite.elapsed=28.0
	elite._elite_spawn_tick()
	check(elite.actors.size()==1 and elite.actors[0].elite and elite.actors[0].art==0,"scrapyard elite rammer spawns")
	elite.elapsed=53.0
	elite._elite_spawn_tick()
	check(elite.actors.size()==1,"only one living elite at a time")
	var rammer: Dictionary = elite.actors[0]
	rammer.p=Vector2(500,500)
	elite.pos=Vector2(700,500)
	rammer.attack=0.0
	elite._elite_tick(rammer,0.01)
	check(rammer.warning>0.0,"rammer telegraphs charge")
	elite._elite_tick(rammer,1.0)
	check(elite.hp==82.0 and rammer.recovery>0,"rammer damages along warned lane")
	elite._kill(0)
	check(elite.elite_kills==1 and elite.mass==8 and elite.score==795 and elite.hp==94.0,"elite defeat grants bonus loot once")
	elite._elite_spawn_tick()
	check(elite.elite_spawned==2 and elite.actors[0].art==1,"second elite variation available")
	elite.start(462,1)
	elite.actors.clear()
	elite.elapsed=28.0
	elite._elite_spawn_tick()
	var barrage: Dictionary = elite.actors[0]
	barrage.p=Vector2(500,500)
	elite.pos=Vector2(700,500)
	barrage.attack=0.0
	elite._elite_tick(barrage,0.01)
	elite._elite_tick(barrage,1.0)
	check(elite.shots.size()==5 and barrage.recovery>0,"reactor elite fires five spread shots")
	elite.start(463,2)
	elite.actors.clear()
	elite.elapsed=28.0
	elite._elite_spawn_tick()
	var bulwark: Dictionary = elite.actors[0]
	bulwark.p=Vector2(500,500)
	elite.pos=Vector2(580,500)
	elite._damage_actor(bulwark,20.0)
	check(is_equal_approx(float(bulwark.hp),207.0),"bulwark armor reduces incoming damage")
	bulwark.attack=0.0
	elite._elite_tick(bulwark,0.01)
	elite.dash_time=0.1
	elite._elite_tick(bulwark,1.0)
	check(elite.hp==100.0 and bulwark.recovery>0,"dash avoids elite slam")
	elite._damage_actor(bulwark,20.0)
	check(is_equal_approx(float(bulwark.hp),177.0),"bulwark vulnerable after attack")
	elite.start(464,0)
	check(elite.elite_kills==0 and elite.elite_spawned==0,"elite tracking resets for new arena")
	game._show_menu()
	game.size = Vector2(640,900)
	await process_frame
	await process_frame
	check(game.menu_body.vertical and game.menu_nav.columns==2,"portrait menu uses two-column navigation")
	check(game.menu_nav.get_child(0).custom_minimum_size.y>=68,"main menu has enlarged touch targets")
	game.size = Vector2(1280,900)
	await process_frame
	await process_frame
	check(not game.menu_body.vertical and game.menu_panel.custom_minimum_size.x>760,"landscape menu uses available width")
	game._refresh_hero()
	game._select_hero_section(2)
	check(game.hero_pages.size()==4 and game.hero_pages[2].visible and not game.hero_pages[0].visible and not game.hero_pages[1].visible,"hero inventory directly reachable without profile scrolling")
	game._select_hero_section(1)
	check(game.hero_pages[1].visible and not game.hero_pages[2].visible,"chest page directly accessible")
	game._refresh_pass()
	var visible_pass := 0
	for child in game.pass_rows.get_children():
		if child.visible:
			visible_pass += 1
	check(visible_pass==game.PASS_PAGE_SIZE,"pass displays one page of tiers")
	game.pass_page=0
	game._change_pass_page(1)
	check(game.pass_page==1 and game.pass_rows.get_child(game.PASS_PAGE_SIZE).visible and not game.pass_rows.get_child(0).visible,"pass page navigation")
	game._open_collection()
	game._select_collection_tab(3)
	game._change_collection_page(1)
	check(game.collection_page==1 and game.collection_grid.get_child(12).visible and not game.collection_grid.get_child(0).visible,"collection page navigation")
	game.collection_dialog.hide()
	check(game.eater_view.dash_button.custom_minimum_size.y>=84 and game.eater_view.region_picker.custom_minimum_size.y>=60,"larger gameplay touch controls")
	var career_rules = load("res://core/eater_career.gd")
	var career_save: Dictionary = game.Store.defaults()
	var career_model = load("res://core/world_eater.gd").new()
	check(career_save.eater_career.runs==0 and not career_rules.unlocked(career_save.eater_career,1),"new career starts with standard kit only")
	var clean_career: Dictionary = career_rules.clean({"runs":-9,"elites":"bad","stations":5})
	check(clean_career.runs==0 and clean_career.elites==0 and career_rules.unlocked(clean_career,3),"career data validated and unlock derived")
	career_model.start(481,0)
	check(not career_model.apply_loadout(1,career_save.eater_career),"locked kit rejected in simulation")
	career_model.cancel()
	check(career_model.settle(career_save).is_empty() and career_save.eater_career.runs==0,"cancel does not grant career progress")
	for i in range(3):
		career_model.start(482+i,0)
		career_model.running=false
		career_model.elite_kills=1
		career_model.stations_captured=2
		career_model.mass=15+i
		career_model.settle(career_save)
		check(career_model.settle(career_save).is_empty(),"career settlement cannot repeat")
	check(career_save.eater_career.runs==3 and career_save.eater_career.elites==3 and career_save.eater_career.stations==6 and career_save.eater_career.best_mass==17,"career progress accumulates across runs")
	check(career_rules.unlocked(career_save.eater_career,1) and career_rules.unlocked(career_save.eater_career,2) and career_rules.unlocked(career_save.eater_career,3),"three distinct kits unlocked")
	career_model.start(486,0)
	check(career_model.apply_loadout(1,career_save.eater_career) and career_model.speed==265.0 and career_model.damage==15.0 and not career_model.apply_loadout(2,career_save.eater_career),"scout tradeoff and one kit per run")
	career_model.start_expedition(487)
	check(career_model.apply_loadout(3,career_save.eater_career) and career_model.orbit_blades and career_model.damage==13.0,"engineer starts with orbit blades and damage tradeoff")
	career_model.elite_kills=1
	career_model.stations_captured=2
	career_model.expedition_pending=true
	career_model.expedition_clears=1
	career_model.running=false
	check(career_model.advance_expedition(0) and career_model.loadout==3 and career_model.loadout_applied and career_model.expedition_elites==1 and career_model.expedition_stations==2,"expedition carries kit and career activity")
	game.eater_view.set_career(career_save.eater_career)
	check(game.eater_view.loadout_picker.item_count==7 and not game.eater_view.loadout_picker.is_item_disabled(3),"unlocked starting kits available in picker")
	var fusion = load("res://core/world_eater.gd").new()
	fusion.start(491,0)
	check(fusion.available_fusions().is_empty(),"weapon fusion needs prerequisites")
	fusion.choosing=true
	fusion.offers.assign([8,2,3])
	check(not fusion.choose(0) and fusion.fusions==0,"invalid fusion rejected")
	fusion.weapon=3
	fusion.orbit_blades=true
	fusion.rocket_launcher=true
	check(fusion.available_fusions()==[8,9,10,11,12,13],"all six weapon recipes recognized")
	fusion.choose(0)
	check(fusion.has_fusion(1) and not fusion.available_fusions().has(8),"ion storm acquired only once")
	fusion.actors.clear()
	for i in range(5):
		fusion.add_actor(fusion.pos+Vector2(70+i*60,0),20,500,0)
	fusion._attack()
	var damaged := 0
	for actor in fusion.actors:
		if actor.hp<500:
			damaged+=1
	check(damaged==5,"evolved plasma hits four targets and chains onward")
	fusion.choosing=true
	fusion.offers.assign([9,10,2])
	check(fusion.choose(0) and fusion.has_fusion(2),"siege fusion equipped")
	fusion.actors.clear()
	fusion.orbit_cd=100.0
	fusion.rocket_cd=0.0
	fusion.add_actor(fusion.pos+Vector2(250,0),20,500,3)
	fusion.add_actor(fusion.pos+Vector2(390,0),20,500,0)
	fusion._aux_weapons(0.01)
	check(fusion.actors[0].hp<460.0 and fusion.actors[1].hp<500.0 and fusion.rocket_cd==1.8,"siege rocket deals structure bonus and wider splash")
	fusion.choosing=true
	fusion.offers.assign([10,2,3])
	check(fusion.choose(0) and fusion.fusions==7,"all three fusions can coexist")
	fusion.actors.clear()
	fusion.orbit_cd=0
	fusion.rocket_cd=100
	fusion.add_actor(fusion.pos+Vector2(115,0),20,500,1)
	fusion._aux_weapons(0.01)
	check(fusion.actors[0].hp<500.0 and fusion.orbit_cd==0.32,"cyclone extends range and attack speed")
	fusion.start_expedition(492)
	fusion.weapon=3
	fusion.orbit_blades=true
	fusion.fusions=5
	fusion.expedition_pending=true
	fusion.expedition_clears=1
	fusion.running=false
	check(fusion.advance_expedition(0) and fusion.fusions==5,"expedition carries acquired weapon fusions")
	fusion.start(493,0)
	fusion.weapon=3
	fusion.mass=12
	fusion.actors.clear()
	fusion._step(0.01,Vector2.ZERO)
	check(fusion.fusions==0 and fusion.choosing and fusion.offers.size()==3 and fusion.offers.has(8),"new run resets fusions and guarantees available evolution choice")
	var new_fusion = load("res://core/world_eater.gd").new()
	new_fusion.start(603,0)
	new_fusion.weapon=3
	new_fusion.orbit_blades=true
	new_fusion.rocket_launcher=true
	new_fusion.choosing=true
	new_fusion.offers.assign([11,12,2])
	check(new_fusion.choose(0) and new_fusion.has_fusion(8),"plasma halo unlock")
	new_fusion.choosing=true
	check(new_fusion.choose(1) and new_fusion.has_fusion(16) and new_fusion.fusion_count()==2,"thunder rockets unlock")
	check(not new_fusion.available_fusions().has(11) and not new_fusion.available_fusions().has(12),"new fusions cannot repeat")
	new_fusion.actors.clear()
	new_fusion.rocket_cd=100
	new_fusion.orbit_cd=0
	new_fusion.add_actor(new_fusion.pos+Vector2(50,0),20,500,0)
	new_fusion.add_actor(new_fusion.pos+Vector2(130,0),20,500,0)
	new_fusion.add_actor(new_fusion.pos+Vector2(210,0),20,500,0)
	new_fusion._aux_weapons(0.01)
	check(is_equal_approx(new_fusion.actors[0].hp,487.4) and is_equal_approx(new_fusion.actors[1].hp,490.1) and new_fusion.actors[2].hp==500,"halo hits outer ring without stacking inner damage")
	new_fusion.actors.clear()
	new_fusion.rocket_cd=0
	new_fusion.orbit_cd=100
	for i in range(5):
		new_fusion.add_actor(new_fusion.pos+Vector2(150+i*35,0),20,500,0)
	new_fusion.add_actor(new_fusion.pos+Vector2(150,180),20,500,0)
	new_fusion.add_actor(new_fusion.pos+Vector2(150,-180),20,500,0)
	new_fusion.add_actor(new_fusion.pos+Vector2(150,220),20,500,0)
	new_fusion._aux_weapons(0.01)
	check(is_equal_approx(new_fusion.actors[0].hp,475.7) and is_equal_approx(new_fusion.actors[4].hp,484.7) and new_fusion.actors[7].hp==500,"thunder rockets strike three extra targets without double blast damage")
	new_fusion.start(604)
	check(new_fusion.fusion_count()==0,"new fusion flags reset on new run")
	var mastery_save: Dictionary = game.Store.defaults()
	var mastery_run = load("res://core/world_eater.gd").new()
	mastery_run.start(501,0)
	check(not mastery_run.apply_expert(mastery_save.eater_career),"expert requires regional normal win")
	mastery_run.running=false
	mastery_run.won=true
	mastery_run.score=4000
	mastery_run.elite_kills=2
	mastery_run.stations_captured=3
	var first_mastery: Dictionary = mastery_run.settle(mastery_save)
	check(first_mastery.medals.size()==3 and first_mastery.mastery_coins==3000 and mastery_save.eater_career.regions[0].best==4000,"three mastery rewards earned once")
	check(mastery_run.settle(mastery_save).is_empty(),"mastery cannot double settle")
	check(career_rules.expert_unlocked(mastery_save.eater_career,0) and not career_rules.expert_unlocked(mastery_save.eater_career,1),"expert unlock is region specific")
	mastery_run.start(502,0)
	check(mastery_run.apply_expert(mastery_save.eater_career),"expert mode enabled after normal victory")
	mastery_run.actors.clear()
	mastery_run.add_actor(mastery_run.pos+Vector2(200,0),20,100,1)
	check(is_equal_approx(float(mastery_run.actors[0].hp),140.0),"expert enemy health increased")
	mastery_run.running=false
	mastery_run.won=true
	mastery_run.score=5000
	var expert_reward: Dictionary = mastery_run.settle(mastery_save)
	check(expert_reward.medals==[3] and expert_reward.mastery_coins==2500 and expert_reward.coins==10950,"expert reward and final mastery medal")
	check(mastery_save.eater_career.regions[0].best==4000 and mastery_save.eater_career.regions[0].expert_best==5000 and mastery_save.eater_wins==1,"expert and normal records separate")
	mastery_run.start(503,0)
	mastery_run.running=false
	mastery_run.won=true
	var repeat_mastery: Dictionary = mastery_run.settle(mastery_save)
	check(repeat_mastery.medals.is_empty() and repeat_mastery.mastery_coins==0,"repeat victories cannot farm mastery bonus")
	mastery_run.start_expedition(504)
	check(not mastery_run.apply_expert(mastery_save.eater_career),"expert restricted to individual arenas")
	var migrated_career: Dictionary = career_rules.clean({"runs":7})
	check(migrated_career.runs==7 and migrated_career.regions.size()==6 and career_rules.medal_count(migrated_career.regions[0])==0,"existing career migration preserves old counters")
	game.eater_view.set_career(mastery_save.eater_career)
	game.eater_view.region_picker.select(0)
	game.eater_view._refresh_expert()
	check(not game.eater_view.expert_toggle.disabled,"expert control unlocks")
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
	var frost_run = load("res://core/world_eater.gd").new()
	frost_run.start(601,3)
	check(frost_run.region==3 and frost_run.map_size==Vector2(2200,1600) and frost_run.stations.size()==3 and frost_run.vent_centers.size()==5 and frost_run.repair_pads.size()==3,"frost arena unique layout")
	check(frost_run.actors.size()==92,"frost destructible population")
	frost_run.pos = frost_run.vent_centers[0]
	frost_run.vent_clock = 3.0
	frost_run._region_tick(0.01)
	check(frost_run.hp==88.0,"frost vents damage player")
	frost_run.actors.clear()
	frost_run._spawn_enemy(true)
	check(frost_run.actors[-1].hp==1750.0*frost_run.BOSS_VITALITY,"frost boss distinct health")
	var frost_profile: Dictionary = career_rules.defaults()
	check(not career_rules.expert_unlocked(frost_profile,3),"frost expert locked")
	var frost_medal: Dictionary = career_rules.record_region(frost_profile,3,{"won":true,"score":3000})
	check(frost_medal.coins==1000 and career_rules.expert_unlocked(frost_profile,3),"frost mastery and expert unlock")
	check(game.eater_view._selected_region(3)==-1 and game.eater_view._selected_region(4)==3,"expedition selector remains compatible")
	var forge_save: Dictionary = game.Store.defaults()
	forge_save.coins = 75000
	forge_save.hero.scrap = 360
	forge_save.hero.crystals = 45
	forge_save.hero.cores = 18
	check(not game.Hero.craft_mythic(forge_save,0),"forge requires legendary prerequisite")
	for slot in range(3):
		game.Hero.earn(forge_save.hero,0,true)
		game.Hero.open_chest(forge_save.hero,99,slot)
		forge_save.hero.ranks[game.Hero.item_index(slot,3)] = 5
		check(game.Hero.craft_mythic(forge_save,slot),"mythic crafted for slot "+str(slot))
		check(game.Hero.equip(forge_save.hero,slot,4),"mythic equips "+str(slot))
	check(forge_save.coins==0 and forge_save.hero.scrap==0 and forge_save.hero.crystals==0 and int(forge_save.hero.cores)==0,"forge exact material costs incl. boss cores")
	check(not game.Hero.craft_mythic(forge_save,0) and game.Hero.rank(forge_save.hero,0,3)==5,"no duplicate craft and legendary preserved")
	check(game.Hero.set_bonuses(forge_save.hero).coins==25 and game.Hero.bonus(forge_save.hero,0)==40,"mythic gear and full set bonuses")
	var forge_clean: Dictionary = game.Hero.clean(forge_save.hero)
	check(forge_clean.gear==[4,4,4] and forge_clean.ranks.size()==15 and game.Hero.rank(forge_clean,2,4)==2,"mythic save round trip")
	# A rarer item always beats the ones below it, however it was gained.
	var cr_hero: Dictionary = game.Hero.defaults()
	cr_hero.owned = [7,0,0]
	cr_hero.gear = [2,-1,-1]
	cr_hero.ranks[2] = 10
	cr_hero.chests = 60
	check(game.Hero.preview_bonus(cr_hero,0,3)==40 and game.Hero.preview_bonus(cr_hero,1,3)==20, "the forge shows what an item will really be worth")
	var cr_found: Dictionary = game.Hero.open_chest(cr_hero,99,0)
	check(cr_found.tier==3 and game.Hero.rank(cr_hero,0,3)==6 and game.Hero.item_bonus(cr_hero,0,3)>game.Hero.item_bonus(cr_hero,0,2), "a found Legendary is stronger than the maxed Epic")
	check(game.Hero.salvage_value(cr_hero,0,3)==16, "levels that came with an item bring no scrap back")
	var cr_all := true
	for cr_seed in range(40):
		var cr_test: Dictionary = game.Hero.defaults()
		for i in range(60):
			cr_test.chests = 1
			game.Hero.open_chest(cr_test,(cr_seed*37+i*53)%100,(cr_seed+i*7)%3)
		for slot in range(3):
			var cr_last := 0
			for tier in range(5):
				if (int(cr_test.owned[slot])&(1<<tier))!=0:
					cr_all = cr_all and game.Hero.item_bonus(cr_test,slot,tier)>cr_last and game.Hero.rank(cr_test,slot,tier)<=game.Hero.MAX_RANK
					cr_last = game.Hero.item_bonus(cr_test,slot,tier)
		cr_all = cr_all and JSON.stringify(game.Hero.clean(cr_test))==JSON.stringify(cr_test)
	check(cr_all, "40 loot careers: every rarer item beats the one below, saving changes nothing")
	var cr_old: Dictionary = game.Hero.clean({"owned":[31,0,0],"gear":[3,-1,-1],"ranks":[1,7,1,10,0,0,0,0,0,0,0,0,1,0,0]})
	check(game.Hero.rank(cr_old,0,4)==6 and game.Hero.item_bonus(cr_old,0,4)==60 and int(cr_old.gear[0])==3, "old saves: the forgotten Mythic catches up, what is worn stays")
	check(game.Power.best_gear(cr_old)==[4,-1,-1] and game.Power.wear_best(cr_old) and not game.Power.wear_best(cr_old) and int(cr_old.gear[0])==4, "best gear is found and put on once")
	# Topped out: the chest pays more instead of raising a level.
	cr_hero.ranks[3] = 10
	var cr_top: Dictionary = game.Hero.open_chest(cr_hero,99,0)
	check(cr_top.duplicate and not cr_top.rank_up and cr_top.scrap==20 and cr_top.coins==2000 and game.Hero.rank(cr_hero,0,3)==10, "a duplicate of a maxed item pays more")
	# Sets: a slightly better single piece does not break a set that is worth more.
	var cr_set: Dictionary = game.Hero.defaults()
	cr_set.owned = [4,4,6]
	cr_set.gear = [2,2,2]
	for slot in range(3):
		cr_set.ranks[game.Hero.item_index(slot,2)] = 3
	cr_set.ranks[game.Hero.item_index(2,1)] = 9
	check(game.Hero.item_bonus(cr_set,2,1)>game.Hero.item_bonus(cr_set,2,2) and game.Power.best_gear(cr_set)==[2,2,2], "best gear counts the set bonus")
	# No upgrade without effect: every socket level and Mythic armor above the mark add something.
	var cr_cap: Dictionary = game.Hero.defaults()
	cr_cap.owned = [31,31,31]
	cr_cap.gear = [3,3,3]
	for slot in range(3):
		for tier in range(5):
			cr_cap.ranks[game.Hero.item_index(slot,tier)] = 10
	var cr_grow := true
	var cr_before: Dictionary = game.EaterRules.gear_percent(cr_cap)
	for level in range(1,51):
		cr_cap.sockets = [level,level,level]
		var cr_now: Dictionary = game.EaterRules.gear_percent(cr_cap)
		cr_grow = cr_grow and cr_now.damage>cr_before.damage and cr_now.guard>cr_before.guard and cr_now.coins>cr_before.coins
		cr_before = cr_now
	cr_cap.gear = [4,4,4]
	var cr_top_gear: Dictionary = game.EaterRules.gear_percent(cr_cap)
	check(cr_grow and cr_top_gear.guard>cr_before.guard and cr_top_gear.coins>cr_before.coins and cr_top_gear.guard<=32.0 and cr_top_gear.coins<=90.0, "every socket level and Mythic gear have an effect, within limits")
	# Character stars: free once the shards are there, so the menu points at them.
	var st_before: Dictionary = game.data
	var st_save: Dictionary = game.Store.defaults()
	check(game.Career.stars_ready(st_save.eater_career).is_empty(), "no shards, no star")
	st_save.eater_wins = 40
	st_save.eater_career.stations = 5
	st_save.eater_career.kit_shards[3] = 5
	st_save.eater_career.kit_shards[6] = 99999
	check(game.Career.stars_ready(st_save.eater_career)==[3], "a star needs the shards and an unlocked character")
	st_save.login = {"last_day":game._day(),"step":1,"total":1}
	st_save.unlocks_seen = game.Unlocks.FEATURES.keys()
	game.data = st_save
	check(String(game._next_goal(0)[0])=="mastery" and String(game._next_goal(3)[0])=="rewards", "next goal: a ready star, but rewards come first")
	game._open_reward_center()
	var st_row: Button = game.reward_category_buttons[4]
	check(st_row.text.contains(game.tr("STAR READY")) and not st_row.disabled and game.reward_claim_button.disabled, "rewards page: the star is shown but CLAIM ALL leaves it alone")
	game.reward_dialog.hide()
	game._open_mastery()
	check(game.mastery_picker.selected==3, "mastery opens at the character that can get a star")
	game._star_up(3)
	check(int(game.data.eater_career.kit_stars[3])==1 and game.Career.stars_ready(game.data.eater_career).is_empty(), "the star is spent once")
	check(String(game._next_goal(0)[0])!="mastery", "next goal moves on once the star is set")
	game.mastery_dialog.hide()
	game.data = st_before
	# A browser tab in the background pauses a run like the app does.
	game._open_eater()
	game.eater_view._start()
	game.web_away.tell(true)
	check(game.eater_view.paused_run and game.eater_view.pause_card.visible, "browser: another app on top pauses the run")
	game.web_away.tell(false)
	check(game.eater_view.paused_run and game.eater_view.run.running, "browser: the run waits for CONTINUE after the return")
	game.eater_view.paused_run = false
	game.eater_view.pause_card.hide()
	game.eater_view.run.settled = true
	game.eater_view.run.cancel()
	game.eater_view.hide()
	game._show_menu()
	# Turning the phone: an open window takes the new shape, its close button stays on the screen.
	var shape_before: Vector2i = root.size
	var game_before: Vector2 = game.size
	root.size = Vector2i(640,1137)
	game.size = Vector2(640,1137)
	await process_frame
	game._open_wardrobe()
	for i in range(6): await process_frame
	check(bool(game.shop_dialog.get_meta("page")) and game.wardrobe_grid.columns==3, "upright: the wardrobe is a full page")
	for shape in [Vector2i(1947,900),Vector2i(640,1137)]:
		root.size = shape
		game.size = Vector2(shape)
		for i in range(6): await process_frame
		var frame := Rect2i(game.shop_dialog.position,game.shop_dialog.size)
		check(Rect2i(Vector2i.ZERO,Vector2i(game.get_viewport_rect().size)).encloses(frame) and frame.position.y>=48, "a window follows the turned phone: %s in %s" % [frame,shape])
	game.shop_dialog.hide()
	root.size = shape_before
	game.size = game_before
	await process_frame
	# Pictures ship as small WebP. Lossless copies made the first visit in the browser twice as large.
	var heavy: Array[String] = []
	var folders: Array[String] = ["res://art"]
	var pictures_seen := 0
	while not folders.is_empty():
		var folder: String = folders.pop_back()
		for sub in DirAccess.get_directories_at(folder): folders.append(folder.path_join(sub))
		for file in DirAccess.get_files_at(folder):
			if not file.ends_with(".webp.import"): continue
			pictures_seen += 1
			var settings := ConfigFile.new()
			if settings.load(folder.path_join(file))!=OK or int(settings.get_value("params","compress/mode",0))!=1: heavy.append(file)
	check(pictures_seen>300 and heavy.is_empty(), "every picture is imported as small WebP: "+", ".join(heavy.slice(0,3)))
	# Pass rounds after tier 30: chests on the way, a bigger reward and a look at the end.
	var pr_save: Dictionary = game.Store.defaults()
	game.Pass.earn(pr_save.destroyer_pass,game.Pass.MAX_XP)
	game.Pass.claim_all(pr_save)
	pr_save.coins = 0
	pr_save.hero.chests = 0
	game.Pass.earn(pr_save.destroyer_pass,game.Pass.round_goal()-1)
	var pr_first: Dictionary = game.Pass.claim_all(pr_save)
	check(pr_first.rounds==0 and int(pr_save.hero.chests)==19 and game.Pass.rounds(pr_save.destroyer_pass)==0 and game.Pass.round_xp(pr_save.destroyer_pass)==2999 and not game.Cosmetics.owned(pr_save,"beam_emerald"), "one point before the end the round is not done")
	game.Pass.earn(pr_save.destroyer_pass,1)
	check(game.Pass.round_xp(pr_save.destroyer_pass)==game.Pass.round_goal() and game.Pass.claimable_count(pr_save.destroyer_pass)==1, "the full round waits to be collected")
	var pr_end: Dictionary = game.Pass.claim_all(pr_save)
	check(pr_end.rounds==1 and pr_end.coins==10000 and int(pr_save.coins)==10000 and int(pr_save.hero.chests)==19+1+3 and int(pr_save.hero.crystals)==15 and int(pr_save.hero.cores)==5, "the end of a round pays once, in full")
	check(game.Cosmetics.owned(pr_save,"beam_emerald") and not game.Cosmetics.owned(pr_save,"blast_emerald") and game.Pass.round_xp(pr_save.destroyer_pass)==0 and game.Pass.claim_all(pr_save).count==0, "the first round brings its look, the next one starts at zero")
	game.Pass.earn(pr_save.destroyer_pass,3*game.Pass.round_goal())
	check(game.Pass.claim_all(pr_save).rounds==3 and ["beam_emerald","blast_emerald","aura_emerald","mech_emerald"].all(func(id: String) -> bool: return game.Cosmetics.owned(pr_save,id)) and game.Cosmetics.round_look(5)=="", "four rounds, four looks")
	var pr_clean: Dictionary = game.Pass.clean(JSON.parse_string(JSON.stringify(pr_save.destroyer_pass)))
	check(game.Pass.rounds(pr_clean)==4 and game.Pass.rounds(game.Pass.clean({"season":1,"xp":3000,"bonus_xp":100,"bonus_claimed":900}))==0, "rounds survive saving and cannot be made up")
	var pr_before: Dictionary = game.data
	game.data = pr_save
	game._open_pass()
	check(game.pass_page==game._pass_pages()-1 and game.pass_rows.get_child(30).visible and not game.pass_rows.get_child(0).visible, "after the last tier the pass opens at its rounds")
	# The player is told about the round and its look, on the pass page and in the reward list.
	pr_save.destroyer_pass = game.Pass.clean({"season":1,"xp":3000,"claimed":(1<<30)-1,"bonus_xp":3000,"bonus_claimed":19})
	game._refresh_pass()
	game._claim_all_pass()
	check(game.pass_summary.text.contains(game._look_title("beam_emerald")) and game.pass_summary.text.contains("10000"), "a finished round says what it brought")
	pr_save = game.data
	pr_save.destroyer_pass = game.Pass.clean({"season":1,"xp":3000,"claimed":(1<<30)-1,"bonus_xp":6000,"bonus_claimed":39})
	game._claim_reward_center()
	check(game.reward_status.text.contains(game._look_title("blast_emerald")) and game.Pass.rounds(game.data.destroyer_pass)==2, "the reward list names the look as well")
	game.pass_dialog.hide()
	game.data = pr_before
	# Trophies: every enemy, boss and object of World Eater counts, levels give damage for good.
	var tr_rules: Variant = game.Trophies
	check(tr_rules.ENTRIES.size()==30 and tr_rules.max_levels()==180 and tr_rules.PAGES.all(func(page: String) -> bool: return tr_rules.of_page(page).size()==10), "30 trophies on three pages")
	var tr_goals := true
	for id in tr_rules.ENTRIES:
		var tr_list: Array = tr_rules.goals(id)
		for i in range(1,tr_list.size()):
			tr_goals = tr_goals and int(tr_list[i])>=2*int(tr_list[i-1])
		tr_goals = tr_goals and tr_list.size()==tr_rules.LEVELS and game._trophy_picture(id)!=null
	check(tr_goals, "every trophy has six growing goals and a picture")
	var tr_kinds := {"prop_4":{"kind":0,"art":3},"foe_7":{"kind":1,"art":7},"elite_2":{"kind":1,"art":2,"elite":true},"boss_4":{"kind":2,"art":0},"building":{"kind":3,"art":1},"vault":{"kind":4,"art":0},"":{"kind":5,"art":0},"truck":{"kind":6,"art":1}}
	check(tr_kinds.keys().all(func(id: String) -> bool: return tr_rules.key(tr_kinds[id],4,false)==id) and tr_rules.key({"kind":2,"art":0},4,true)=="boss_overlord", "everything smashed has its trophy, pickups have none")
	var tr_known := true
	for tr_region in range(6):
		for tr_art in range(10):
			for tr_unit in [{"kind":0,"art":tr_art},{"kind":1,"art":tr_art},{"kind":2,"art":tr_art},{"kind":3,"art":tr_art},{"kind":1,"art":tr_art%3,"elite":true}]:
				tr_known = tr_known and tr_rules.ENTRIES.has(tr_rules.key(tr_unit,tr_region,false))
	check(tr_known, "no actor of any region is left without a trophy")
	var tr_save: Dictionary = game.Store.defaults()
	var tr_gain: Dictionary = tr_rules.add(tr_save,{"foe_0":19,"boss_0":1,"nonsense":5})
	check(tr_gain.risen.size()==1 and tr_gain.risen[0].id=="boss_0" and tr_gain.coins==500 and not tr_save.trophies.has("nonsense"), "first boss is a level, 19 of 20 is not")
	tr_gain = tr_rules.add(tr_save,{"foe_0":81})
	check(tr_gain.risen[0].level==2 and tr_gain.risen[0].steps==2 and tr_gain.coins==1500 and tr_rules.levels(tr_save.trophies)==3 and tr_rules.next_goal(tr_save.trophies,"foe_0")==400, "two levels at once pay both")
	check(tr_rules.add(tr_save,{"foe_0":1}).coins==0, "a level pays only once")
	tr_rules.add(tr_save,{"boss_1":999999})
	check(tr_rules.next_goal(tr_save.trophies,"boss_1")==0 and tr_rules.level(tr_save.trophies,"boss_1")==6, "the last level is the end")
	check(tr_rules.clean({"foe_0":50.0,"foe_1":-3,"foe_2":"x","foe_3":INF,"bad":7},tr_save.eater_career)=={"foe_0":50}, "broken trophy counts are dropped")
	var tr_old: Dictionary = game.Career.defaults()
	tr_old.regions[2].wins = 5
	tr_old.regions[2].expert_wins = 2
	check(tr_rules.clean(null,tr_old)=={"boss_2":7} and tr_rules.clean({},tr_old)=={}, "old saves keep the bosses they have beaten, once")
	var tr_run: Variant = load("res://core/world_eater.gd").new()
	tr_run.start(5,0)
	var tr_plain: float = tr_run.damage
	tr_run.apply_trophies(tr_save.trophies)
	tr_run.apply_trophies(tr_save.trophies)
	check(is_equal_approx(tr_run.damage,tr_plain*(1.0+0.002*tr_rules.levels(tr_save.trophies))), "trophy damage applies once per run")
	tr_run.start_endless(5,3000)
	tr_plain = tr_run.damage
	tr_run.apply_trophies(tr_save.trophies)
	check(tr_run.damage==tr_plain, "Daily Endless ignores trophies")
	# Counts of all arenas of an expedition arrive together.
	tr_run.start_expedition(9)
	tr_run.add_actor(tr_run.pos+Vector2(300,0),20.0,1.0,1,9)
	tr_run._kill(tr_run.actors.size()-1)
	tr_run.boss_spawned = true
	tr_run.add_actor(tr_run.pos+Vector2(300,0),50.0,1.0,2,0)
	tr_run._kill(tr_run.actors.size()-1)
	check(tr_run.expedition_pending and tr_run.advance_expedition(0), "trophy probe reaches the second arena")
	tr_run.add_actor(tr_run.pos+Vector2(300,0),20.0,1.0,1,9)
	tr_run._kill(tr_run.actors.size()-1)
	check(int(tr_run.tally.get("foe_9",0))==2 and int(tr_run.tally.get("boss_0",0))==1, "the count goes on in the next arena")
	tr_run.start(6,1)
	check(tr_run.tally.is_empty(), "a new run starts counting at zero")
	tr_run.add_actor(tr_run.pos+Vector2(300,0),50.0,1.0,2,0)
	tr_run._kill(tr_run.actors.size()-1)
	var tr_pay: Dictionary = game.Store.defaults()
	var tr_reward: Dictionary = tr_run.settle(tr_pay)
	check(int(tr_pay.trophies.get("boss_1",0))==1 and int(tr_reward.trophies.coins)==500 and int(tr_reward.coins)==int(tr_pay.coins), "a run brings its trophies, shown coins are the paid ones")
	check(game.Power.total(tr_save)-game.Power.total(game.Store.defaults())==roundi(1.2*tr_rules.levels(tr_save.trophies)), "trophies count into combat power")
	var tr_before: Dictionary = game.data
	game.data = tr_save
	for tr_tab in range(3):
		game._select_collection_tab(tr_tab)
		check(game.collection_grid.get_child_count()==10 and not game.collection_pages.visible, "trophy page %d shows ten cards" % tr_tab)
	check(game._tenths(14.6)==("14,6" if game.data.language=="de" else "14.6"), "decimals follow the language")
	game.data = tr_before
	# The career page opens at the goal that is closest to done.
	var ca_before: Dictionary = game.data
	game.data = game.Store.defaults()
	game.data.boss_rush_wins = 9
	check(game._first_career_page()==int(game.Store.career_values(game.data).find(9)/3), "career opens where the next goal is almost done")
	game.data = ca_before
	# In the game: a better find is put on at once, all chests together keep the best one.
	var cr_data_before: Dictionary = game.data
	game.data = game.Store.defaults()
	game.data.hero.chests = 14
	game._open_all_chests()
	check(int(game.data.hero.chests)==0 and int(game.data.hero.opened)==14 and int(game.last_loot.opened)==14 and game.Power.best_gear(game.data.hero)==[int(game.data.hero.gear[0]),int(game.data.hero.gear[1]),int(game.data.hero.gear[2])] and int(game.last_loot.coins)+int(game.last_loot.fresh)>0, "opening all chests at once puts the best finds on")
	check(int(game.data.coins)==int(game.last_loot.coins) and int(game.data.hero.scrap)==int(game.last_loot.scrap), "all chests: the shown coins and scrap are the paid ones")
	game.chest_revealing = false
	game.last_loot = {}
	game.data = cr_data_before
	var legacy_ranks: Dictionary = game.Hero.defaults()
	legacy_ranks.owned=[8,8,8]
	legacy_ranks.ranks=[0,0,0,3,0,0,0,4,0,0,0,5]
	var legacy_gear: Dictionary = game.Hero.clean(legacy_ranks)
	check(game.Hero.rank(legacy_gear,0,3)==3 and game.Hero.rank(legacy_gear,1,3)==4 and game.Hero.rank(legacy_gear,2,3)==5,"original rank indices preserved")
	var repair_run = load("res://core/world_eater.gd").new()
	repair_run.start(701,3)
	repair_run.actors.clear()
	repair_run.add_actor(repair_run.pos+Vector2(250,0),23,55,1,3)
	repair_run.add_actor(repair_run.pos+Vector2(275,0),20,50,1,0)
	repair_run.add_actor(repair_run.pos+Vector2(300,0),20,50,1,1)
	repair_run.actors[1].hp = 20.0
	repair_run.actors[2].hp = 35.0
	repair_run._enemy_tick(repair_run.actors[0],0.01)
	check(repair_run.actors[1].hp==38.0 and repair_run.actors[2].hp==35.0,"repair drone heals most injured ally")
	repair_run._enemy_tick(repair_run.actors[0],0.01)
	check(repair_run.actors[1].hp==38.0,"repair drone cooldown")
	repair_run.actors[0].attack = 0.0
	repair_run.actors[1].hp = 45.0
	repair_run.actors[2].hp = 49.0
	repair_run._enemy_tick(repair_run.actors[0],0.01)
	check(repair_run.actors[1].hp==50.0,"repair drone cannot exceed max health")
	repair_run.actors.clear()
	repair_run.add_actor(repair_run.pos+Vector2(200,0),52,1750,2)
	var frost_boss: Dictionary = repair_run.actors[0]
	frost_boss.hp = 700.0
	repair_run.boss_attack_cd = 0.0
	repair_run._boss_tick(frost_boss,0.01)
	check(repair_run.boss_phase==2 and repair_run.boss_pattern==7 and repair_run.frost_blast_sites().size()==3,"frost boss telegraphs triple strike")
	repair_run._boss_tick(frost_boss,1.0)
	check(repair_run.hp==74.0 and repair_run.boss_recover>0,"frost strike damages once")
	repair_run.boss_pattern = 7
	repair_run.boss_warning = 0.1
	repair_run.dash_time = 0.2
	repair_run._boss_tick(frost_boss,0.2)
	check(repair_run.hp==74.0,"dash avoids frost strike")
	var shared_save: Dictionary = game.Store.defaults()
	shared_save.weekly = game.Store.clean_weekly({"week":1,"counts":[250,15,20,3],"claimed":[true,true,true,true]})
	check(shared_save.weekly.counts==[250,15,20,3,0,0] and shared_save.weekly.claimed==[true,true,true,true,false,false],"old weekly progress preserved")
	check(not game.Store.weekly_bonus_claim(shared_save,5),"all-mode bonus locked until all six claims")
	game.Store.record_eater_missions(shared_save,7,45,true)
	check(shared_save.daily_counts[0]==45 and shared_save.weekly.counts[4]==1,"world eater destruction and victory count")
	game.Store.weekly_record(shared_save,4,5,4)
	game.Store.weekly_record(shared_save,5,5,2)
	game.Store.weekly_claim(shared_save,4,5)
	game.Store.weekly_claim(shared_save,5,5)
	check(game.Store.weekly_bonus_ready(shared_save),"all-mode reward unlocks")
	var shared_coins: int = shared_save.coins
	check(game.Store.weekly_bonus_claim(shared_save,5) and shared_save.coins==shared_coins+10000 and shared_save.hero.scrap==40 and shared_save.hero.crystals==12,"all-mode reward correct")
	check(not game.Store.weekly_bonus_claim(shared_save,5) and game.Store.clean_weekly(shared_save.weekly).bonus_claimed,"bonus once and persists")
	check(game.Store.weekly_sync(shared_save,11) and not shared_save.weekly.bonus_claimed,"weekly bonus resets")
	var shared_run = load("res://core/world_eater.gd").new()
	shared_run.start(802)
	shared_run.won=true
	shared_run.running=false
	shared_run.destroyed=17
	var shared_reward: Dictionary = shared_run.settle(shared_save)
	check(shared_reward.crystals==2 and shared_reward.scrap==8 and shared_reward.destroyed==17,"world eater grants forge materials")
	check(shared_run.settle(shared_save).is_empty(),"forge rewards cannot duplicate")
	shared_run.start_expedition(803)
	shared_run.destroyed=19
	shared_run.expedition_pending=true
	shared_run.running=false
	shared_run.expedition_clears=1
	check(shared_run.advance_expedition(0) and shared_run.expedition_destroyed==19,"expedition destruction carries over")
	game.size = Vector2(1280,900)
	game._resize_board()
	check(not game.classic_body.vertical and game.classic_upgrades.vertical and game.action_panel.custom_minimum_size.x>=280,"classic landscape action sidebar")
	game.size = Vector2(640,900)
	game._resize_board()
	check(game.classic_body.vertical and not game.classic_upgrades.vertical and game.action_panel.custom_minimum_size.x==0,"classic portrait returns to stacked controls")
	game.data = game.Store.defaults()
	game._refresh_hero()
	game._filter_inventory(-1)
	game._toggle_inventory_owned(true)
	check(game.inventory_grid.get_child_count()==0,"owned inventory filter empty state")
	game.Hero.earn(game.data.hero,0,true)
	game.Hero.open_chest(game.data.hero,99,0)
	game._populate_inventory()
	check(game.inventory_grid.get_child_count()==1,"owned inventory filter shows collected gear")
	game._toggle_inventory_owned(false)
	check(game.inventory_grid.get_child_count()==15,"all inventory cards restore")
	game._toggle_inventory_sets()
	check(game.inventory_set_card.visible,"equipment sets expand on demand")
	game.eater_view.size=Vector2(1280,700)
	game.eater_view._responsive_layout()
	check(not game.eater_view.layout_choices.vertical and game.eater_view.field.custom_minimum_size.y==110,"world eater compact landscape layout")
	game.rush_view.size=Vector2(1280,700)
	game.rush_view._responsive_layout()
	check(not game.rush_view.layout_choices.vertical and game.rush_view.arena.custom_minimum_size.y==180,"rush compact landscape layout")
	game._refresh_weekly()
	game._change_weekly_page(1)
	check(game.weekly_cards[3].visible and not game.weekly_cards[0].visible and game.weekly_next.disabled,"weekly second page")
	game._change_weekly_page(-1)
	check(game.weekly_cards[0].visible and game.weekly_previous.disabled,"weekly page back")
	var all_pass_save: Dictionary = game.Store.defaults()
	game.Pass.earn(all_pass_save.destroyer_pass,1000)
	game.Pass.claim(all_pass_save,1)
	check(game.Pass.claimable_count(all_pass_save.destroyer_pass)==9,"claim all ignores claimed tier")
	var all_pass_reward: Dictionary = game.Pass.claim_all(all_pass_save)
	check(all_pass_reward.count==9 and all_pass_save.coins==5500 and all_pass_save.hero.xp==825 and all_pass_save.hero.chests==2 and all_pass_save.destroyer_pass.skin_mask==3,"bulk pass rewards and skin exact")
	check(game.Pass.claim_all(all_pass_save).count==0 and game.Pass.claimable_count(all_pass_save.destroyer_pass)==0,"bulk pass cannot double claim")
	game._refresh_pass()
	check(game.pass_premium_cards.is_empty() and not game.pass_premium_box.visible and game.pass_premium_box.get_child_count()==0 and not game.offer_button.visible,"offline edition: the pass shows no premium track it cannot give")
	var strip_home := VBoxContainer.new()
	game.add_child(strip_home)
	var strip: Container = game.ShopPage.pass_strip(strip_home,10,false,true)
	check(strip.get_child_count()==8 and strip.find_children("*","Label",true,false).map(func(label): return label.text)==["Stufe 1","Stufe 5","Stufe 10","Stufe 15","Stufe 18","Stufe 22","Stufe 26","Stufe 30"],"premium track: eight looks with their tiers, the first one at once")
	strip_home.free()
	game.data = game.Store.defaults()
	game.data.coins = 1234
	game.data.stage = 12
	game.data.rush_wins = 7
	game.data.boss_rush_wins = 4
	game.data.hero.crystals = 15
	game.Pass.earn(game.data.destroyer_pass,300)
	game.Store.daily_sync(game.data,game._day())
	game.data.daily_counts[0]=game.Store.Daily.goal(int(game.data.daily_day),0)
	game._refresh_menu_summary()
	check(game.menu_modes.get_child_count()==6 and game.menu_mode_buttons.size()==6 and game.menu_art.size()==6,"six illustrated mode cards")
	check(game.menu_mode_stats[1].text.contains("12") and game.menu_mode_stats[2].text.contains("7") and game.menu_mode_stats[3].text.contains("4"),"mode cards reflect independent records")
	check(game.menu_resource_labels[1].text=="15" and game.menu_navigation_buttons[3].get_node("NewTag").text in ["3",game.tr("NEW")] and int(game.menu_navigation_buttons[3].get_meta("count"))==3 and game.reward_button.text.ends_with("4") and game.next_goal_button.text.contains("4"),"wallet, reward notifications and next goal")
	game.size = Vector2(640,900)
	game._resize_menu()
	check(game.menu_modes.columns==1 and game.menu_mode_buttons[0].custom_minimum_size.y>=64 and game.menu_art[0].custom_minimum_size.y>=150,"portrait mode cards: one big card per row")
	game.size = Vector2(1280,720)
	game._resize_menu()
	var mc_wide: int = game.menu_modes.columns
	game.size = Vector2(640,900)
	game._resize_menu()
	check(mc_wide==3,"wide screens show the minigame cards side by side")
	game.size = Vector2(1280,700)
	game._resize_menu()
	check(not game.menu_body.vertical and game.menu_mode_buttons[0].custom_minimum_size.y>=58,"compact landscape mode cards")
	var arena_art_check = game.eater_view
	check(arena_art_check.REGION_FLOORS.size()==6 and arena_art_check.REGION_FLOORS[0]!=arena_art_check.REGION_FLOORS[3] and arena_art_check.REGION_FLOORS[5]!=arena_art_check.REGION_FLOORS[4],"six independent arena floor textures")
	for tex in arena_art_check.REGION_FLOORS:
		check(tex!=null and tex.get_size()==Vector2(256,256),"arena tile loaded at full size")
	check(arena_art_check.FROST_WARDEN_ART!=null and arena_art_check.REPAIR_DRONE_ART!=null and arena_art_check.FROST_WARDEN_ART!=arena_art_check.REPAIR_DRONE_ART,"distinct frost boss and repair drone textures")
	check(arena_art_check.FROST_TOWER_ART!=null and arena_art_check.FROST_CRYSTAL_ART!=null and arena_art_check.FROST_RELAY_ART!=null,"frost structures and crystal props loaded")
	var combat_view = game.eater_view
	combat_view.visible_world = Rect2(0,0,500,500)
	combat_view.visuals.clear()
	combat_view.reduced = false
	var frost_event := {"kind":2,"p":Vector2(200,200),"r":78.0,"from":Vector2.ZERO,"fx":"frost_blast"}
	var offscreen_event := {"kind":1,"p":Vector2(1500,1500),"r":10.0,"from":Vector2(1500,1500),"fx":""}
	check(combat_view._event_sound(frost_event)=="frost","frost blast sounds like frost")
	combat_view._add_combat_visual(offscreen_event)
	check(combat_view.visuals.is_empty(),"offscreen particles culled")
	check(combat_view._visual_in_view({"p":Vector2(900,200),"from":Vector2(100,200),"r":10.0}),"cross-screen beam preserved")
	for i in range(60):
		combat_view._add_combat_visual(frost_event)
	check(combat_view.visuals.size()==48,"full effects budget")
	combat_view.visuals.clear()
	combat_view.reduced=true
	for i in range(30):
		combat_view._add_combat_visual(frost_event)
	check(combat_view.visuals.size()==20 and combat_view.visuals[0].fx=="frost_blast","reduced effects preserve essential frost feedback")
	combat_view.visuals.clear()
	combat_view._add_combat_visual({"kind":1,"p":Vector2(200,200),"from":Vector2(200,200),"r":10.0})
	check(combat_view.visuals.is_empty(),"reduced effects omit optional fragments")
	combat_view.reduced=false
	combat_view.visible_world=Rect2()
	var magma_run = load("res://core/world_eater.gd").new()
	magma_run.start(962,4)
	check(magma_run.region==4 and magma_run.map_size==Vector2(2600,1800) and magma_run.actors.size()==91,"magma arena population")
	check(magma_run.vent_centers.size()==6 and magma_run.repair_pads.size()==3 and magma_run.stations.size()==3,"magma hazards and stations")
	magma_run.pos=magma_run.vent_centers[0]
	magma_run.vent_clock=3.0
	magma_run._region_tick(0.01)
	check(magma_run.hp==85.0,"magma vent damage")
	magma_run.actors.clear()
	magma_run.elapsed=10.0
	magma_run.pos=magma_run.stations[0].p
	magma_run._station_tick(2.1)
	check(magma_run.vent_shutdown==18.0 and magma_run.energy==25,"magma cooling relay")
	magma_run.add_actor(magma_run.pos+Vector2(200,0),52,2000,2)
	magma_run.boss_attack_cd=0.0
	magma_run._boss_tick(magma_run.actors[0],0.01)
	check(magma_run.boss_pattern==8 and magma_run.magma_blast_sites().size()==5,"magma titan telegraph")
	magma_run._boss_tick(magma_run.actors[0],1.0)
	check(magma_run.hp==55.0,"magma eruption damages once")
	var magma_profile: Dictionary = career_rules.defaults()
	career_rules.record_region(magma_profile,4,{"won":true,"score":4000})
	check(career_rules.expert_unlocked(magma_profile,4) and game.eater_view._selected_region(5)==4,"magma records and picker")
	var challenge_save: Dictionary = game.Store.defaults()
	check(game.Store.career_available(challenge_save)==0 and not game.Store.claim_career(challenge_save,0),"career starts locked")
	challenge_save.broken=10000
	check(game.Store.career_available(challenge_save)==2,"old destruction statistics unlock career rewards")
	check(game.Store.claim_career(challenge_save,0) and challenge_save.coins==2500 and challenge_save.hero.crystals==1 and challenge_save.hero.scrap==10 and challenge_save.hero.xp==150 and challenge_save.hero.chests==1 and challenge_save.destroyer_pass.xp==25,"career reward exact")
	check(not game.Store.claim_career(challenge_save,0) and not game.Store.claim_career(challenge_save,-1) and not game.Store.claim_career(challenge_save,24),"career claim duplicate and invalid ids rejected")
	check(game.Store.clean_career_claimed(challenge_save.career_claimed)==1 and game.Store.clean_career_claimed(null)==0,"career migration and persisted mask")
	challenge_save.hero.owned=[16,16,16]
	for record in challenge_save.eater_career.regions:
		record.wins=1
		record.expert_wins=1
		record.elites=2
		record.stations=3
	check(game.Store.career_values(challenge_save)[10]==24 and game.Store.career_values(challenge_save)[11]==3,"all six arenas and mythic collection counted")
	game.data=challenge_save
	game.career_page=0
	game._refresh_career()
	check(game.career_rows.find_children("*","Button",true,false).size()==3 and game.career_previous.disabled,"career UI paginated")
	game._change_career_page(3)
	check(game.career_page==3 and not game.career_next.disabled and game.career_rows.find_children("*","Button",true,false).size()==3,"career mastery page")
	var grand_run = load("res://core/world_eater.gd").new()
	var grand_save: Dictionary = game.Store.defaults()
	grand_run.start_expedition(1064,true)
	check(grand_run.expedition_length==5 and grand_run.region==0,"grand expedition route")
	for sector in range(5):
		check(grand_run.region==sector and grand_run.expedition_length==5,"grand expedition sector "+str(sector))
		grand_run.actors.clear()
		grand_run.add_actor(grand_run.pos+Vector2(100,0),52,1,2)
		grand_run._kill(0)
		if sector<4:
			check(grand_run.expedition_pending and not grand_run.won and grand_run.settle(grand_save).is_empty(),"grand intermediate reward locked")
			check(grand_run.advance_expedition(1),"grand next sector")
	check(grand_run.won and grand_run.expedition_clears==5,"grand expedition fifth boss wins")
	var grand_reward: Dictionary = grand_run.settle(grand_save)
	check(grand_reward.crystals==9 and grand_reward.scrap==40 and grand_reward.bonus_chest and grand_save.hero.chests==2,"grand reward materials and two chests")
	check(grand_save.eater_grand_wins==1 and grand_save.eater_expedition_wins==0 and grand_run.settle(grand_save).is_empty(),"grand separate records and once-only reward")
	grand_run.start_expedition(1065,true)
	grand_run.actors.clear()
	grand_run.add_actor(grand_run.pos+Vector2(100,0),52,1,2)
	grand_run._kill(0)
	check(grand_run.extract_expedition(),"grand extraction first sector")
	var extracted_grand: Dictionary = grand_run.settle(grand_save)
	check(extracted_grand.crystals==1 and extracted_grand.scrap==5 and not extracted_grand.bonus_chest and grand_save.eater_grand_wins==1,"grand extraction no victory")
	check(game.eater_view._selected_region(6)==-1 and game.eater_view._selected_region(5)==4,"grand selector isolated from arena IDs")
	var evolved_run = load("res://core/world_eater.gd").new()
	evolved_run.start_expedition(1066,true)
	evolved_run.orbit_blades=true
	evolved_run.rocket_launcher=true
	evolved_run.choosing=true
	evolved_run.offers.assign([13,14,15])
	check(evolved_run.available_fusions().has(13) and evolved_run.choose(0) and evolved_run.fusion_count()==1,"orbital fusion prerequisites")
	evolved_run.actors.clear()
	evolved_run.orbit_cd=100
	evolved_run.rocket_cd=0
	evolved_run.add_actor(evolved_run.pos+Vector2(70,0),20,500,0)
	evolved_run.add_actor(evolved_run.pos+Vector2(-80,0),20,500,0)
	evolved_run._aux_weapons(0.01)
	check(is_equal_approx(evolved_run.actors[0].hp,475.7) and is_equal_approx(evolved_run.actors[1].hp,484.7),"orbital salvo excludes primary blast victims")
	evolved_run.choosing=true
	check(evolved_run.choose(1) and evolved_run.pulse_evolved,"pulse upgrade")
	evolved_run.actors.clear()
	evolved_run.add_actor(evolved_run.pos+Vector2(240,0),20,500,0)
	check(evolved_run.pulse() and evolved_run.pulse_cd==5.0 and evolved_run.actors[0].hp==385.0,"evolved pulse range damage cooldown")
	evolved_run.choosing=true
	check(evolved_run.choose(2) and evolved_run.dash() and evolved_run.dash_cd==2.5,"evolved dash cooldown")
	evolved_run.choosing=true
	check(not evolved_run.choose(1) and not evolved_run.choose(2),"ability upgrades cannot repeat")
	evolved_run.choosing=false
	evolved_run.running=false
	evolved_run.expedition_pending=true
	evolved_run.expedition_clears=1
	check(evolved_run.advance_expedition(0) and evolved_run.pulse_evolved and evolved_run.dash_evolved and evolved_run.has_fusion(32),"new upgrades carry into expedition")
	evolved_run.start(1067)
	check(not evolved_run.pulse_evolved and not evolved_run.dash_evolved and evolved_run.fusions==0,"ability upgrades reset with new run")
	var workshop_save: Dictionary = game.Store.defaults()
	check(not game.Hero.buy_materials(workshop_save,0) and not game.Hero.buy_materials(workshop_save,-1),"shop rejects unavailable offers")
	workshop_save.coins=100000
	check(game.Hero.buy_materials(workshop_save,0) and workshop_save.coins==97500 and workshop_save.hero.scrap==10,"fixed scrap purchase")
	check(game.Hero.buy_materials(workshop_save,1) and workshop_save.coins==93500 and workshop_save.hero.crystals==2,"fixed crystal purchase")
	check(not game.Hero.forge(workshop_save,0,1),"forge requires prior rarity")
	game.Hero.earn(workshop_save.hero,0,true)
	game.Hero.open_chest(workshop_save.hero,0,0)
	workshop_save.hero.scrap=300
	workshop_save.hero.crystals=30
	check(not game.Hero.forge(workshop_save,0,1),"forge requires prior rank")
	game.Hero.upgrade(workshop_save,0,0)
	check(game.Hero.forge(workshop_save,0,1) and game.Hero.rank(workshop_save.hero,0,1)==1 and game.Hero.rank(workshop_save.hero,0,0)==2,"rare forge keeps source gear")
	check(not game.Hero.forge(workshop_save,0,1),"duplicate forge rejected")
	game.Hero.add_cores(workshop_save.hero,game.Hero.CORE_COST[3])
	for tier in [1,2]:
		game.Hero.upgrade(workshop_save,0,tier)
		game.Hero.upgrade(workshop_save,0,tier)
		check(game.Hero.forge(workshop_save,0,tier+1),"deterministic forge rarity "+str(tier+1))
	check(game.Hero.clean(workshop_save.hero).owned[0]==15,"crafted gear persists")
	game.data=workshop_save
	game._select_shop_page(1)
	check(game.shop_rows.get_child_count()==7,"forge shows socket card, four recipes and slot picker")
	game._select_shop_page(2)
	check(not game.Hero.commerce_enabled(),"no real purchases in this build")
	await _wardrobe_checks(game)
	game._select_shop_page(0)
	check(game.LootArt.WEAPON_FORMS.size()==5 and game.LootArt.ARMOR_FORMS.size()==5 and game.LootArt.AMULET_FORMS.size()==5,"five distinct designs per equipment slot")
	var forms_seen: Dictionary = {}
	for designs in [game.LootArt.WEAPON_FORMS,game.LootArt.ARMOR_FORMS,game.LootArt.AMULET_FORMS]:
		for design in designs:
			forms_seen[design]=true
	check(forms_seen.size()==15,"all equipment silhouettes unique")
	for texture in game.gear_art:
		check(texture!=null and texture.get_size()==Vector2(192,192),"gear art loads at full resolution")
	game.data.effects=false
	game._animate_menu()
	check(game.menu_layer.modulate==Color.WHITE and game._gear_frame(4,true,true).shadow_size==0,"reduced effects disables menu animation and frame glow")
	check(game._gear_frame(4,true,true).border_color!=game._gear_frame(3,true,true).border_color,"mythic and legendary frames distinct")
	game.data.effects=true
	game._animate_menu()
	check(is_instance_valid(game.menu_fade) and game.menu_layer.modulate.a<1.0,"short menu transition")
	game._toggle_effects(false)
	check(game.menu_layer.modulate==Color.WHITE,"disabling effects restores menu opacity")
	check(game.Store.world_for_stage(81)==6 and game.Store.world_for_stage(86)==7 and game.Store.world_for_stage(91)==4,"expanded classic circuit route")
	check(game.Store.circuit_reward(115).coins==15000 and game.Store.circuit_length(81)==35,"expanded circuit reward and length")
	var new_world_save: Dictionary = game.Store.defaults()
	game.data=new_world_save
	game.data.stage=81
	game.legacy_world_stage=-1
	game._new_board()
	check(game._world()==6 and game._collection_id(0)==37 and game.icons[24]!=null,"magma works actual board")
	game.data.stage=90
	game._new_board()
	check(game._world()==7 and game._collection_id(19)==45 and game.blocks[19].artwork==game.boss_icons[7],"sunken laboratory boss")
	var previous_board: Dictionary = game.data.board_state.duplicate(true)
	previous_board.world=game.Store.legacy_endgame_world(90)
	check(not game.Store.clean_board(previous_board,90).is_empty(),"old circuit board remains loadable")
	for id in range(46):
		new_world_save.collection[str(id)]=1
	check(game.Store.career_values(new_world_save)[14]==46 and game.Store.claim_career(new_world_save,14),"collection career reward")
	var enemy_pack = load("res://core/world_eater.gd").new()
	enemy_pack.start(1070,4)
	enemy_pack.actors.clear()
	enemy_pack.add_actor(enemy_pack.pos+Vector2(120,0),29,100,1,4)
	enemy_pack._damage_actor(enemy_pack.actors[0],20.0)
	check(enemy_pack.actors[0].hp==90.0,"guard shield mitigates damage")
	enemy_pack.actors[0].attack=1.0
	enemy_pack._damage_actor(enemy_pack.actors[0],20.0)
	check(enemy_pack.actors[0].hp==70.0,"guard exposed during cooldown")
	enemy_pack.actors.clear()
	enemy_pack.add_actor(enemy_pack.pos+Vector2(300,0),24,65,1,5)
	enemy_pack._enemy_tick(enemy_pack.actors[0],0.01)
	check(enemy_pack.actors[0].windup==0.9,"mortar telegraph")
	enemy_pack._enemy_tick(enemy_pack.actors[0],1.0)
	check(enemy_pack.hp==82.0,"mortar impact")
	enemy_pack.actors[0].attack=0.0
	enemy_pack._enemy_tick(enemy_pack.actors[0],0.01)
	enemy_pack.pos+=Vector2(150,0)
	enemy_pack._enemy_tick(enemy_pack.actors[0],1.0)
	check(enemy_pack.hp==82.0,"mortar warning can be dodged")
	var daily_challenge_run = load("res://core/destroyer_rush.gd").new()
	var daily_challenge_copy = load("res://core/destroyer_rush.gd").new()
	var daily_challenge_save: Dictionary = game.Store.defaults()
	daily_challenge_run.start(123,false,21000)
	daily_challenge_copy.start(987,false,21000)
	check(daily_challenge_run.remaining==55.0 and daily_challenge_run.goal()==8 and daily_challenge_run.target==daily_challenge_copy.target and daily_challenge_run.hazard==daily_challenge_copy.hazard,"daily seeded challenge")
	for wave in range(3):
		while daily_challenge_run.running and not daily_challenge_run.choosing:
			daily_challenge_run.tap(daily_challenge_run.target)
		if daily_challenge_run.choosing:
			daily_challenge_run.choose(2)
	check(daily_challenge_run.won,"daily challenge can finish all waves")
	var daily_challenge_reward: Dictionary = daily_challenge_run.settle(daily_challenge_save,21000)
	check(daily_challenge_reward.coins>6000 and daily_challenge_save.hero.crystals==3 and daily_challenge_save.hero.scrap==15 and daily_challenge_save.hero.chests==2 and daily_challenge_save.daily_rush_wins==1,"daily exact reward")
	check(daily_challenge_save.rush_wins==0 and daily_challenge_save.boss_rush_wins==0,"daily isolated mode records")
	daily_challenge_copy.running=false
	daily_challenge_copy.won=true
	daily_challenge_copy.score=daily_challenge_run.score+100
	check(daily_challenge_copy.settle(daily_challenge_save,21000).coins==0 and daily_challenge_save.daily_rush_best==daily_challenge_copy.score,"daily replay improves record without extra reward")
	daily_challenge_copy.start(1,false,20999)
	daily_challenge_copy.running=false
	daily_challenge_copy.won=true
	check(daily_challenge_copy.settle(daily_challenge_save,20999).coins==0 and daily_challenge_save.daily_rush_day==21000,"daily rollback rejected")
	daily_challenge_copy.start(1,false,21001)
	daily_challenge_copy.running=false
	daily_challenge_copy.won=true
	check(daily_challenge_copy.settle(daily_challenge_save,21002).coins==0,"expired daily run rejected")
	daily_challenge_copy.start(1,false,21002)
	daily_challenge_copy.running=false
	daily_challenge_copy.won=true
	check(daily_challenge_copy.settle(daily_challenge_save,21002).coins>0 and daily_challenge_save.daily_rush_wins==2,"next day unlocks reward")
	daily_challenge_save.daily_rush_wins=30
	check(game.Store.career_values(daily_challenge_save)[17]==30 and game.Store.claim_career(daily_challenge_save,17),"daily career rewards")
	game.rush_view.enter(0,0,true,false,21002,true)
	check(game.rush_view.challenge_day==21002 and game.rush_view.clock.max_value==55,"daily rush UI")
	game.rush_view.hide()
	var kit_save: Dictionary = game.Store.defaults()
	var kit_model = load("res://core/world_eater.gd").new()
	kit_model.start(1076)
	check(not kit_model.apply_loadout(4,kit_save.eater_career) and not kit_model.apply_loadout(5,kit_save.eater_career) and not kit_model.apply_loadout(6,kit_save.eater_career),"advanced kits locked")
	kit_save.eater_career.runs=3
	kit_save.eater_career.elites=3
	kit_save.eater_career.stations=5
	kit_save.eater_career.bosses=5
	kit_save.eater_career.expeditions=1
	kit_save.eater_career.best_mass=100
	check(kit_model.apply_loadout(4,kit_save.eater_career) and kit_model.rocket_launcher and kit_model.speed==195.0 and kit_model.damage==15.0,"demolisher starts with rockets")
	kit_model.start(1077)
	check(kit_model.apply_loadout(5,kit_save.eater_career) and kit_model.pulse_evolved and kit_model.damage==14.0,"reactor starts with evolved pulse")
	kit_model.start_expedition(1078,true)
	check(kit_model.apply_loadout(6,kit_save.eater_career) and kit_model.dash_evolved and kit_model.speed==245.0 and kit_model.damage==12.0,"phantom starts with evolved dash")
	kit_model.running=false
	kit_model.expedition_pending=true
	kit_model.expedition_clears=1
	check(kit_model.advance_expedition(0) and kit_model.loadout==6 and kit_model.dash_evolved,"character kit carries across sectors")
	kit_model.running=false
	kit_model.won=true
	kit_model.settle(kit_save)
	check(kit_save.eater_career.kit_runs[6]==1 and kit_save.eater_career.kit_wins[6]==1 and kit_model.settle(kit_save).is_empty(),"kit wins recorded once")
	var kit_legacy: Dictionary = game.Career.clean({"runs":12,"kit_runs":[4],"kit_wins":[9]})
	check(kit_legacy.runs==12 and kit_legacy.kit_runs.size()==7 and kit_legacy.kit_wins[0]==4 and kit_legacy.kit_wins[6]==0,"legacy kit migration clamps wins")
	for id in range(7):
		kit_save.eater_career.kit_runs[id]=1
		kit_save.eater_career.kit_wins[id]=1
	check(game.Store.career_values(kit_save)[18]==7 and game.Store.career_values(kit_save)[20]==7 and game.Store.claim_career(kit_save,20),"all-kit mastery reward")
	game.eater_view.set_career(kit_save.eater_career)
	check(game.eater_view.loadout_picker.item_count==7 and not game.eater_view.loadout_picker.is_item_disabled(6),"advanced kit picker")
	game.eater_view.loadout_picker.select(6)
	game.eater_view._preview_loadout(6)
	check(game.eater_view.kit_picture.texture==game.eater_view.AtlasSkin.art("kit_phantom",game.eater_view.KIT_ART[5]) and game.eater_view.kit_picture.texture!=null and game.eater_view.kit_description.text.contains("7/7"),"kit portrait and progress")
	for tex in game.eater_view.KIT_ART:
		check(tex!=null and tex.get_size()==Vector2(192,192),"kit portrait texture loaded")
	var survival_model = load("res://core/world_eater.gd").new()
	var survival_save: Dictionary = game.Store.defaults()
	survival_model.start_survival(1080)
	check(survival_model.survival and survival_model.time_limit()==180.0 and survival_model.survival_wave==1,"survival starts")
	survival_model.hp=50
	survival_model.elapsed=30
	survival_model._survival_tick()
	check(survival_model.survival_wave==2 and survival_model.hp==62,"wave supplies")
	for boss_number in range(3):
		survival_model.actors.clear()
		survival_model.elapsed=float(survival_model.SURVIVAL_BOSS_TIMES[boss_number])
		survival_model._survival_tick()
		check(survival_model.boss_spawned and survival_model.actors[-1].hp==(850+250*boss_number)*survival_model.BOSS_VITALITY,"survival escalating boss "+str(boss_number))
		survival_model._kill(survival_model.actors.size()-1)
		check(survival_model.running and not survival_model.won and survival_model.survival_bosses==boss_number+1,"survival continues after boss")
	survival_model.elapsed=179.99
	survival_model.tick(0.02,Vector2.ZERO)
	check(survival_model.won and not survival_model.running,"survive full time and three bosses")
	var survival_reward: Dictionary = survival_model.settle(survival_save)
	check(survival_reward.crystals==6 and survival_reward.scrap==30 and survival_save.hero.chests==2 and survival_save.survival_wins==1 and survival_save.eater_wins==0,"survival reward and separate records")
	check(survival_save.eater_career.bosses==3 and survival_model.settle(survival_save).is_empty(),"survival career recorded once")
	survival_model.start_survival(1081)
	survival_model.elapsed=179.99
	survival_model.tick(0.02,Vector2.ZERO)
	check(not survival_model.won and survival_model.settle(survival_save).crystals==0,"survival requires all bosses")
	survival_model.start(1082)
	check(not survival_model.survival and survival_model.time_limit()==90.0,"normal arena unchanged")
	check(game.Store.career_values(survival_save)[21]==3 and game.Store.claim_career(survival_save,21),"survival achievement")
	check(game.eater_view._selected_region(7)==-1 and game.eater_view.region_picker.item_count==17 and game.eater_view._selected_region(8)==-1 and game.eater_view._selected_region(16)==5,"survival, endless and Neon City selectors")
	var reward_center_save: Dictionary = game.Store.defaults()
	var day_center := 21000
	game.Store.daily_sync(reward_center_save,day_center)
	reward_center_save.daily_counts=game.Store.Daily.goals(day_center)
	game.Store.weekly_sync(reward_center_save,day_center)
	reward_center_save.weekly.counts=game.Store.WEEKLY_GOALS.duplicate()
	reward_center_save.broken=1000
	reward_center_save.eater_career.kit_runs[0]=25
	reward_center_save.eater_career.kit_wins[0]=25
	check(game.Career.mastery_available(reward_center_save.eater_career)==3,"three kit mastery rewards")
	check(not game.Store.claim_kit_mastery(reward_center_save,1,0) and not game.Store.claim_kit_mastery(reward_center_save,0,3),"locked and invalid mastery rewards")
	check(game.Store.reward_counts(reward_center_save,day_center)==[3,7,1,0,3],"combined reward categories and weekly bonus")
	var center_grant: Dictionary = game.Store.claim_all_rewards(reward_center_save,day_center)
	check(center_grant.count>=14 and reward_center_save.weekly.bonus_claimed and reward_center_save.eater_career.kit_mastery[0]==7,"bulk reward claims all categories and earned pass tiers")
	check(center_grant.coins==reward_center_save.coins and center_grant.crystals==reward_center_save.hero.crystals and center_grant.chests==reward_center_save.hero.chests,"reward center reports actual balance differences")
	check(game.Store.claim_all_rewards(reward_center_save,day_center).count==0,"reward center cannot duplicate grants")
	var migrated_mastery: Dictionary=game.Career.clean({"kit_runs":[3],"kit_wins":[3],"kit_mastery":[7]})
	check(migrated_mastery.kit_mastery[0]==1 and migrated_mastery.kit_mastery.size()==7,"mastery migration clamps claim flags")
	var expired_center: Dictionary=game.Store.defaults()
	game.Store.daily_sync(expired_center,day_center)
	expired_center.daily_counts=game.Store.Daily.goals(day_center)
	check(game.Store.claim_all_rewards(expired_center,day_center+1).count==0,"old daily rewards not claimed")
	game.data=reward_center_save
	game._refresh_reward_center()
	check(game.reward_category_buttons.size()==5 and game.reward_claim_button.disabled,"reward center empty state")
	game._open_mastery()
	check(game.mastery_picker.item_count==7 and game.mastery_rows.get_child_count()==4,"mastery selector, hero card and three tier cards")
	game.mastery_dialog.hide()
	# Online pages. This build has no server: the pages exist, but nothing is ever requested.
	var net = game.online_client
	var ov = game.online_view
	check(ov.tabs.size()==6 and net.base=="" and not net.available() and not net.send("/config") and net.request==null, "online pages exist, but without a server address no request is made")
	check(net.valid_endpoint("https://example.com") and net.valid_endpoint("http://127.0.0.1:8080") and not net.valid_endpoint("http://example.com") and not net.valid_endpoint("https://example.com/path"),"online addresses: https only, plus the local test server")
	game._open_online()
	check(ov.visible and not game.menu_layer.visible,"online screen opens")
	ov._back()
	check(game.menu_layer.visible and not ov.visible,"online back navigation")
	check(ov.poll.wait_time==3.0 and ov.arena_timer.wait_time==0.15,"online polling and arena input timer")
	# Fill every page with answers as the server sends them (no network) and look at the result.
	var texts := func() -> String:
		var found := PackedStringArray()
		for node in ov.find_children("*","Control",true,false):
			if (node is Label or node is Button) and node.is_visible_in_tree():
				found.append(node.text)
			elif node is LineEdit:
				found.append(node.placeholder_text)
		return "\n".join(found)
	net.base = "http://127.0.0.1:9"
	ov.german = true
	ov.show()
	ov._select_page(ov.SHOP)
	check(texts.call().contains("Melde dich an") and net.queue.is_empty() and net.active.is_empty(),"signed-out pages ask for sign-in and send nothing")
	ov._select_page(ov.HOME)
	net.config = {"news":{"de":"Neuigkeit A","en":"News A"},"events":[{"title_de":"Münzfest","title_en":"Coin fest","text_de":"","text_en":"","starts":1,"ends":4102444800,"coin_bonus":50},{"title_de":"Später","title_en":"Later","starts":4102444000,"ends":4102444800,"coin_bonus":90}],"min_code":0}
	ov._refresh()
	var home_text: String = texts.call()
	check(home_text.contains("Neuigkeit A") and home_text.contains("Münzfest") and not home_text.contains("Später") and home_text.contains("KONTO ERSTELLEN") and net.coin_bonus()==0,"start page shows news, running events and sign-in; no bonus while signed out")
	ov._auth("/register")
	check(net.queue.is_empty() and net.active.is_empty() and ov.status.text.contains("Haken"),"an account needs the tick for age and rules")
	# A dead address would answer later; the pages below are fed by hand, so stop the network completely.
	net.request = HTTPRequest.new()
	net.active = {"path":"/blocked","quiet":true,"token":"","auth":false,"done":Callable()}
	net.token = "test-session"
	net.player_name = "Tester"
	check(net.coin_bonus()==50,"signed-in players get the bonus of the running event")
	ov.state = {"inbox":{"gifts":[{"id":7,"title_de":"Willkommen","title_en":"Welcome","text_de":"Hallo","text_en":"Hi","items":["mech_frost"],"coins":1000,"crystals":5,"scrap":0},{"id":8,"title_de":"Nur Text","title_en":"Text","text_de":"","text_en":"","items":[],"coins":0,"crystals":0,"scrap":0}]}}
	ov._select_page(ov.HOME)
	home_text = texts.call()
	check(home_text.contains("Willkommen") and home_text.contains("+1.000") and home_text.contains("ABHOLEN") and home_text.contains("GELESEN") and home_text.contains("Gutscheincode") and home_text.contains("JETZT SICHERN"),"signed-in start page: inbox, code, cloud save")
	var offers := [{"id":"a","title_de":"Paket A","title_en":"Pack A","text_de":"","text_en":"","pay":"eur","price":299,"items":["mech_frost","aura_ice"],"coins":0,"crystals":0,"scrap":0,"badge":"new","ends":0,"left":1,"owned":false},{"id":"b","title_de":"Kiste B","title_en":"Crate B","text_de":"","text_en":"","pay":"coins","price":999999999,"items":[],"coins":0,"crystals":0,"scrap":50,"badge":"","ends":0,"left":1,"owned":false},{"id":"c","title_de":"Paket C","title_en":"Pack C","text_de":"","text_en":"","pay":"eur","price":199,"items":["mech_neon"],"coins":0,"crystals":0,"scrap":0,"badge":"","ends":0,"left":0,"owned":true}]
	ov.state.shop = {"enabled":true,"test_payments":false,"payments":"","products":offers}
	ov.shop_page.singles_open = true
	ov._select_page(ov.SHOP)
	var shop_text: String = texts.call()
	var shop_off: int = ov.actions.filter(func(button): return button.disabled).size()
	check(shop_text.contains("2,99 € • NOCH NICHT VERFÜGBAR") and shop_text.contains("ZU WENIG") and shop_text.contains("IM BESITZ") and shop_off==3,"shop never offers a purchase that cannot happen")
	ov.state.shop.test_payments = true
	ov._refresh()
	check(texts.call().contains("TESTKAUF • 2,99 €") and texts.call().contains("Es wird kein echtes Geld abgebucht"),"test purchases are labelled as tests")
	# Sections, true price comparisons, and nothing called cheaper that is not.
	var shop_offer := func(id: String, price: int, items: Array, more: Dictionary = {}) -> Dictionary:
		var entry := {"id":id,"play_id":id,"title_de":id.to_upper(),"title_en":id,"text_de":"","text_en":"","pay":"eur","price":price,"items":items,"coins":0,"crystals":0,"scrap":0,"badge":"","ends":0,"left":1,"owned":false,"theme":"","promo":false,"was":0,"separately":[]}
		entry.merge(more,true)
		return entry
	var parts := [shop_offer.call("skin_neon",199,["mech_neon"]),shop_offer.call("fx_neon",199,["blast_neon"]),shop_offer.call("glow_neon",199,["beam_neon","aura_neon"])]
	var neon: Dictionary = shop_offer.call("set_neon",399,["mech_neon","blast_neon","beam_neon","aura_neon"],{"separately":["skin_neon","fx_neon","glow_neon"]})
	ov.state.shop = {"enabled":true,"test_payments":true,"payments":"test","products":[neon,shop_offer.call("pass_premium_s1",499,["pass_premium_s1"])]+parts+[shop_offer.call("event_winter",399,["mech_winter","blast_winter","aura_winter"],{"theme":"winter","ends":4102444800}),shop_offer.call("gift_winter",0,["beam_winter"],{"theme":"winter","pay":"free","ends":4102444800})]}
	ov.shop_page.singles_open = false
	ov._refresh()
	shop_text = texts.call()
	check(shop_text.contains("NUR FÜR KURZE ZEIT") and shop_text.find("EVENT_WINTER")<shop_text.find("PASS_PREMIUM_S1") and shop_text.find("PASS_PREMIUM_S1")<shop_text.find("SET_NEON") and shop_text.contains("ABHOLEN • GRATIS") and shop_text.contains("EINZELTEILE (3)") and not shop_text.contains("SKIN_NEON"),"shop: events first, then pass and sets; single parts wait behind one button")
	check(shop_text.contains("Einzeln gekauft: 5,97 €") and ov.find_children("*","Control",true,false).filter(func(node): return node.has_method("show_look") and node.is_inside_tree()).size()==1,"shop: a set names the price of its parts and one set shows itself in action")
	ov.shop_page.wanted = "fx_neon"
	ov._refresh()
	check(texts.call().contains("SKIN_NEON") and ov.shop_page.wanted=="","shop: opens the single parts when somebody comes for one")
	neon.merge({"promo":true,"price":299,"was":399,"promo_ends":4102444800},true)
	ov._refresh()
	shop_text = texts.call()
	check(shop_text.contains("AKTION") and shop_text.contains("TESTKAUF • 2,99 €") and ov.find_children("*","RichTextLabel",true,false).any(func(node): return node.text.contains("[s]3,99 €[/s]")),"shop: a promotion shows the old price if the server vouches for it")
	neon.was = 0
	ov._refresh()
	check(ov.find_children("*","RichTextLabel",true,false).is_empty() and texts.call().contains("AKTION"),"shop: no crossed-out price without 30 days at the old one")
	# With Google the price on the button is Google's: a promotion that Google does not know is none.
	var own_billing: Node = ov.billing
	var play = load("res://tests/fake_billing.gd").new()
	play.known = {"set_neon":"3,99 €","skin_neon":"1,99 €","fx_neon":"1,99 €","glow_neon":"1,99 €"}
	var with_google: Node = game.Billing.new()
	game.add_child(with_google)
	with_google.setup(net,play)
	ov.billing = with_google
	ov.state.shop.merge({"test_payments":false,"payments":"google"},true)
	neon.was = 399
	with_google.ask_prices(["set_neon","skin_neon","fx_neon","glow_neon"])
	for i in range(4):
		await process_frame
	with_google.prices.set_neon.micros = 3990000
	ov._refresh()
	shop_text = texts.call()
	check(shop_text.contains("KAUFEN • 3,99 €") and not shop_text.contains("AKTION") and ov.find_children("*","RichTextLabel",true,false).is_empty() and shop_text.contains("Einzeln gekauft: 6,57 €"),"shop: a promotion Google does not charge is not shown as one")
	with_google.prices.set_neon.micros = 2990000
	ov._refresh()
	check(texts.call().contains("AKTION") and not ov.find_children("*","RichTextLabel",true,false).is_empty(),"shop: once Google charges less, it is")
	with_google.prices.skin_neon.currency = "CHF"
	check(ov.shop_page.separate_text(neon)=="","shop: prices in different currencies are never added up")
	ov.billing = own_billing
	with_google.queue_free()
	ov.state.shop.merge({"test_payments":true,"payments":"test"},true)
	game.Cosmetics.entitled = ["mech_neon"]
	ov._refresh()
	net.queue.clear()
	ov.shop_page._buy_test(neon)
	check(texts.call().contains("1 von 4 Teilen hast du schon") and net.queue.is_empty() and ov.status.text.contains("Tippe nochmal"),"shop: whoever owns a part is asked again before paying")
	ov.shop_page._buy_test(neon)
	check(net.queue.size()==1 and net.queue[0].path=="/shop/order","shop: the second tap orders")
	net.queue.clear()
	# The line on the menu: gift until collected, the rest until the shop was seen, owned things never.
	net.seen = []
	net.config.spotlight = [{"id":"gift_winter","pay":"free","items":["beam_winter"],"ends":4102444800,"why":"gift"},{"id":"set_solar","items":["mech_solar"],"ends":0,"why":"new"}]
	var first_hint: String = net.spotlight().get("id","")
	net.offers_seen([{"id":"gift_winter","ends":4102444800}])
	var gift_hint: String = net.spotlight().get("id","")
	game.Cosmetics.entitled = ["beam_winter"]
	var next_hint: String = net.spotlight().get("id","")
	net.offers_seen([{"id":"set_solar","ends":0}])
	check(first_hint=="gift_winter" and gift_hint=="gift_winter" and next_hint=="set_solar" and net.spotlight().is_empty(),"menu line: gift first, then what is new, then silence")
	net.seen = []
	net.config.spotlight = [{"id":"late","items":["mech_solar"],"ends":5,"why":"event"}]
	check(net.spotlight().is_empty(),"menu line: nothing that is over")
	net.config.erase("spotlight")
	game.Cosmetics.entitled = []
	ov.state.friends = {"friends":[{"id":3,"name":"Anna","state":"incoming"},{"id":4,"name":"Ben","state":"accepted"}]}
	ov._select_page(ov.FRIENDS)
	ov.opened_person = 4
	ov._refresh()
	var friend_text: String = texts.call()
	check(friend_text.contains("Anna") and friend_text.contains("ANNEHMEN") and friend_text.contains("IN LOBBY EINLADEN") and friend_text.contains("MELDEN") and friend_text.contains("BLOCKIEREN"),"friends: accept, invite, report and block without typing an ID")
	ov._report("player",4,"Ben")
	check(texts.call().contains("„Ben“ melden") and texts.call().contains("Beleidigung"),"reporting asks for a reason")
	ov.state.guild = {"guild":{"id":1,"name":"Abriss","role":"leader","you":9,"about":"Los","approval":true},"roster":[{"id":9,"name":"Tester","role":"leader","damage":500,"active_today":true},{"id":10,"name":"Cleo","role":"member","damage":0,"active_today":false}],"posts":[{"id":5,"player":10,"name":"Cleo","at":1700000000,"text":"Heute Boss?"}],"requests":[{"id":11,"name":"Dan"}],"week":{"damage":70000,"goals":[60000,200000,500000],"rewards":[{"coins":1000},{"crystals":3},{"crystals":6}],"claimed":[false,false,false],"ready":[true,false,false]}}
	ov._select_page(ov.GUILD)
	var guild_text: String = texts.call()
	check(guild_text.contains("Heute Boss?") and guild_text.contains("Dan möchte beitreten") and guild_text.contains("Mitglieder (2)") and guild_text.contains("60.000 / 60.000") and guild_text.contains("SPEICHERN"),"guild home: week goal, requests, board, members, settings")
	ov.state.guild = {"guild":null,"asked":null}
	ov.state.guild_list = [{"id":2,"name":"Offen","about":"Alle willkommen","approval":false,"members":3,"size":30},{"id":3,"name":"Wahl","about":"","approval":true,"members":5,"size":30}]
	ov._refresh()
	check(texts.call().contains("BEITRETEN") and texts.call().contains("ANFRAGEN") and texts.call().contains("GRÜNDEN"),"guild search: join, ask or found one")
	ov.match_data = {"id":1,"status":"active","turn":2,"you":9,"next":9,"hp_a":80,"hp_b":55,"name_a":"Tester","name_b":"Rival","winner":null,"private":false}
	ov.fight_tab = "duel"
	ov._select_page(ov.FIGHT)
	check(ov.hp_bars.size()==2 and ov.hp_bars[1].value==55 and ov.move_buttons.size()==3 and not ov.move_buttons[0].disabled and texts.call().contains("Du bist dran!"),"duel: health bars and moves on the own turn")
	ov._got_match({"match":{"id":1,"status":"active","turn":3,"you":9,"next":12,"hp_a":80,"hp_b":35,"name_a":"Tester","name_b":"Rival","winner":null,"private":false}})
	check(ov.move_buttons.all(func(button): return button.disabled) and texts.call().contains("Der Gegner überlegt"),"duel: moves are locked on the other turn")
	ov.fight_tab = "lobby"
	ov._got_lobby({"lobby":{"id":4,"code":"K7M2Q","owner":9,"you":9,"members":[{"id":9,"name":"Tester","ready":1}]},"invites":[]})
	check(texts.call().contains("Lobby • 1/4") and texts.call().contains("KOOP") and texts.call().contains("EINLADEN"),"lobby: host starts modes and invites friends from a list")
	check(texts.call().contains("Code: K7M2Q"),"lobby: the code to join without being friends")
	# The host may wish for a place; the button goes round and starts again with the surprise.
	var wishes := []
	for i in range(ov.PLACES.size()+1):
		var wish_button: Button = ov.actions.filter(func(button): return is_instance_valid(button) and button.text.begins_with("SCHAUPLATZ"))[-1]
		wishes.append(wish_button.text)
		wish_button.pressed.emit()
	check(wishes[0]=="SCHAUPLATZ: ÜBERRASCHUNG" and wishes.has("SCHAUPLATZ: MAGMASCHMIEDE") and ov.lobby_place=="","lobby: the host picks the place: "+str(wishes))
	# Live arena: the server's rules and the picture in the game must use the same field.
	var arena_source := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://online/arena.py"))
	# Places: the server sends the plan, the game has a floor, a name and a hint for each of them, and walks across it
	# exactly like the server does (tests/arena_places.json comes from online/dev/arena_places.py).
	var places: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/arena_places.json"))
	var walker: Control = ov.arena_field
	check(places.size()>=4 and places.keys().all(func(id): return walker.FLOORS.has(id) and ov.PLACES.has(id) and walker.words.places.has(id)) and ov.PLACES.size()==places.size(),"arena: every place of the server has a floor, a name and a hint")
	var unknown_art := []
	var astray := []
	for id in places:
		for cover in places[id].place.cover:
			if walker.art.get(cover[3])==null:
				unknown_art.append(cover[3])
		walker.plan = places[id].place
		for walk in places[id].walks:
			var at := Vector2(walk.from[0],walk.from[1])
			for step in range(60):
				at = walker.walk(at,Vector2(walk.steer[0],walk.steer[1]).limit_length(1.0),false,0.05)
				if step%10==9 and at.distance_to(Vector2(walk.at[floori(step/10.0)][0],walk.at[floori(step/10.0)][1]))>0.1:
					astray.append("%s %s step %d" % [id,walk.from,step])
					break
	check(unknown_art.is_empty(),"arena: art for every obstacle "+str(unknown_art))
	check(astray.is_empty(),"arena: the own mech walks like on the server, on belts and in snow too "+str(astray))
	check(arena_source.contains("SIGNS = %d " % ov.SIGN_WORDS.size()) and ov.arena_sign_list.get_child_count()==ov.SIGN_WORDS.size() and walker.words.signs.size()==ov.SIGN_WORDS.size(),"arena: as many signs as the server knows")
	walker.plan = {}
	check(arena_source.contains("SPEED, DASH_SPEED, RADIUS = %d, %d, %d" % [ov.ArenaField.SPEED,ov.ArenaField.DASH_SPEED,ov.ArenaField.RADIUS]) and ov.ArenaField.FOES.keys().all(func(kind): return arena_source.contains('"%s":(' % kind)),"arena: same speeds and enemies as the server")
	# Search page
	ov.lobby_data = {}
	ov.fight_tab = "arena"
	ov._got_search({"searching":{"pvp":0,"tdm":0,"coop":2},"search":null})
	var search_page: String = texts.call()
	check(search_page.contains("SPIELER SUCHEN") and search_page.contains("ALLEIN SPIELEN") and search_page.contains("Suchen gerade: 2") and search_page.contains("JEDER GEGEN JEDEN"),"live arena: three modes, honest numbers, co-op also alone")
	ov._got_search({"searching":{"pvp":0,"tdm":0,"coop":0},"search":{"mode":"pvp","seconds":0,"need":2}})
	check(texts.call().contains("Außer dir sucht gerade niemand.") and texts.call().contains("SUCHE BEENDEN") and ov._searching(),"live arena: says so when nobody else is searching")
	# Match
	var arena_state := func(step: int, me: Dictionary, others: Array, more: Dictionary = {}) -> Dictionary:
		var own := {"id":1,"name":"Tester","x":100,"y":200,"hp":90,"seq":step}
		own.merge(me,true)
		var value := {"id":44,"tick":step,"status":"active","mode":"pvp","source":"search","wait":0,"goal":8,"you":1,"remaining":60,"players":[own]+others,"place":places.scrapyard.place}
		value.merge(more,true)
		return {"arena":value}
	var far_enemy := {"id":2,"name":"Rival","x":700,"y":500,"hp":80,"seq":4}
	ov._got_arena(arena_state.call(300,{},[far_enemy]))
	check(ov.arena_box.is_visible_in_tree() and ov.arena_field.display_positions[1]==Vector2(100,200) and ov.arena_hud.text.contains("LP 90") and not ov._searching() and not ov.scroll.visible,"live arena opens by itself and starts at the server position")
	# The mech fires by itself once somebody is near; a hit becomes a beam and a number.
	var alone: bool = ov.arena_field.target_in_range()
	var near_enemy := {"id":2,"name":"Rival","x":180,"y":200,"hp":80,"seq":4}
	ov._got_arena(arena_state.call(303,{},[near_enemy]))
	var in_range: bool = ov.arena_field.target_in_range()
	near_enemy = near_enemy.duplicate()
	near_enemy.hp = 62
	var struck := {"events":[{"n":5,"t":304,"k":"shot","a":1,"v":2,"x":180,"y":200,"d":18,"z":false}]}
	ov._got_arena(arena_state.call(304,{},[near_enemy],struck))
	ov._got_arena(arena_state.call(305,{},[near_enemy],struck))
	var kinds: Array = ov.arena_field.effects.map(func(e): return e.kind)
	check(not alone and in_range and kinds.count("beam")==1 and ov.arena_field.effects.any(func(e): return e.get("text","")=="18"),"arena: fires in range and shows each hit of the server once")
	ov._got_arena(arena_state.call(302,{"x":500},[near_enemy]))
	check(float(ov.arena_data.players[0].x)==100.0,"arena: an overtaken answer is ignored")
	# Own mech: moves at once, the server's position plus the steps it does not know yet.
	var field: Control = ov.arena_field
	field.steered(306,Vector2.RIGHT,false)
	field._move_own(0.05)
	var ahead: float = field.own_at.x
	ov._got_arena(arena_state.call(306,{"seq":305},[near_enemy]))
	check(is_equal_approx(ahead,111.0) and field.own_fix.length()<0.01,"arena: the own mech answers at once and the server agrees")
	ov._got_arena(arena_state.call(307,{"x":160,"seq":306},[near_enemy]))
	for i in range(60):
		field._move_own(1.0/60.0) if i==0 else field._move_own(0.0)
	var pulled: float = field.own_at.x
	field.steer = Vector2.ZERO
	for i in range(60):
		field._move_own(1.0/60.0)
	check(pulled<130.0 and absf(field.own_at.x-160.0)<6.0,"arena: a wrong guess is corrected softly")
	check(field.push_out(Vector2(400,300)).distance_to(Vector2(400,300))>=55.9 and field.push_out(Vector2(-50,900))==Vector2(18,582),"arena: obstacles and the edge stop the own mech")
	field.play_step = 303.5
	check((field._place("p2",Vector2.ZERO) as Vector2)==Vector2(180,200) and field.tracks.has("p2"),"arena: others move between known positions")
	var touch := InputEventScreenTouch.new()
	touch.pressed = true
	touch.position = Vector2(200,200)
	ov.arena_field._gui_input(touch)
	var drag := InputEventScreenDrag.new()
	drag.position = Vector2(300,200)
	ov.arena_field._gui_input(drag)
	var steered: Vector2 = ov.arena_field.stick
	ov.arena_field.release()
	check(steered==Vector2(1,0) and ov.arena_field.stick==Vector2.ZERO,"arena: floating touch stick")
	# Quick signs: one tap opens them, one sends; the server's answer becomes a bubble over the right mech.
	ov.arena_signs.pressed.emit()
	var signs_open: bool = ov.arena_sign_list.visible
	(ov.arena_sign_list.get_child(1) as Button).pressed.emit()
	var sign_waits: int = ov.arena_sign
	ov._give_sign(3)
	check(signs_open and not ov.arena_sign_list.visible and sign_waits==1 and ov.arena_sign==1,"arena: a sign is chosen with two taps, the next one has to wait")
	ov._got_arena(arena_state.call(308,{},[near_enemy],{"events":[{"n":6,"t":308,"k":"sign","a":2,"w":1},{"n":7,"t":308,"k":"sign","a":2,"w":0},{"n":8,"t":308,"k":"sign","a":1,"w":77}]}))
	var bubbles: Array = field.effects.filter(func(e): return e.kind=="sign")
	check(bubbles.size()==1 and bubbles[0].text==walker.words.signs[0] and bubbles[0].from==2 and ov.arena_signs.visible and ov.arena_signs.disabled,"arena: signs show up as one bubble per mech, unknown ones do not")
	ov._got_arena(arena_state.call(309,{},[]))
	check(not ov.arena_signs.visible,"arena: no signs when nobody else is there")
	ov._got_arena(arena_state.call(310,{},[near_enemy],{"events":[{"n":9,"t":310,"k":"boom","x":200,"y":200,"size":62,"fire":true}]}))
	check(field.effects.any(func(e): return e.kind=="fire") and bank.TAKES.has("eruption") and bank.TAKES.has("signal"),"arena: an eruption is fire, not a blast")
	ov._arena_hold("attack",true)
	check(ov.arena_hold.get("attack",false),"arena touch input")
	ov._select_page(ov.RANKS)
	check(ov.arena_hold.is_empty() and ov.arena_sign==-1 and not ov.arena_box.visible,"arena controls reset on page switch")
	check(ov.arena_pulse.max_value==7 and ov.arena_dash.max_value==3,"arena ability HUD")
	# Result
	ov._select_page(ov.FIGHT)
	var table := [{"id":1,"name":"Tester","team":0,"kills":8,"deaths":2,"damage":812,"rescues":0,"left":false,"points":10,"took_part":true},{"id":2,"name":"Rival","team":0,"kills":3,"deaths":8,"damage":300,"rescues":0,"left":true,"points":0,"took_part":false}]
	ov._got_arena(arena_state.call(400,{},[near_enemy],{"status":"done","winner":1,"winner_team":null,"result":table}))
	check(ov.arena_box.visible and field.effects.any(func(e): return e.get("text","")=="SIEG!"),"arena: the last moment stays visible")
	ov.arena_result = true
	ov.arena_gift = true
	ov._refresh()
	var result_page: String = texts.call()
	check(not ov.arena_box.visible and result_page.contains("SIEG!") and result_page.contains("1. Tester") and result_page.contains("8 K.o. • 2 Tode • 812 Schaden") and result_page.contains("+10") and result_page.contains("Rival (weg)") and result_page.contains("NÄCHSTE RUNDE") and result_page.contains("ZUM POSTFACH"),"arena: result table, points, reward and next round")
	ov._got_arena({"arena":null})
	check(not ov.arena_data.is_empty(),"arena: the result stays until it is closed")
	ov._close_arena()
	ov._got_arena(arena_state.call(399,{},[near_enemy]))
	check(ov.arena_data.is_empty() and ov.arena_field.display_positions.is_empty(),"arena: what was closed stays closed")
	# The server went away in the middle of a fight and came back without it.
	ov.arena_closed = -1
	ov._got_arena(arena_state.call(410,{},[near_enemy]))
	ov._arena_hold("attack",true)
	ov._got_arena({"arena":null})
	check(ov.arena_data.is_empty() and not ov.arena_box.visible and ov.arena_hold.is_empty() and ov.status.text.contains("neu gestartet"),"arena: a fight the server lost is explained: "+ov.status.text)
	var restarting := RegEx.create_from_string('RESTARTING = "([^"]+)"').search(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://online/arena.py")))
	check(restarting!=null and ov.ERRORS_DE.has(restarting.get_string(1)),"arena: the restart notice is translated")
	# Every refusal the server can answer in lobby and arena has German words.
	var refusals := RegEx.create_from_string('fail\\((?:403|404|409|503),"([^"]+)"').search_all(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://online/server.py"))).map(func(hit): return hit.get_string(1)).filter(func(line): return ["obby","rena","search","ready","riend required","Invitation","Host"].any(func(part): return line.contains(part)) and not line.contains("endpoint"))
	check(refusals.size()>=12 and refusals.all(func(line): return ov.ERRORS_DE.has(line)),"arena and lobby refusals are translated: "+str(refusals.filter(func(line): return not ov.ERRORS_DE.has(line))))
	# Purchases: every refusal has German words, every state a button text, and this edition cannot buy anything.
	var shop_refusals := []
	for shop_file in ["res://online/services.py","res://online/google_api.py"]:
		for hit in RegEx.create_from_string('fail\\((?:402|403|404|409|501|503),"([^"%]+)"').search_all(FileAccess.get_file_as_string(ProjectSettings.globalize_path(shop_file))):
			shop_refusals.append(hit.get_string(1))
	shop_refusals = shop_refusals.filter(func(line): return not line.begins_with("Only") and ["urchase","Payment","Already owned","this offer","rice has","Shop","product"].any(func(part): return line.contains(part)))
	check(shop_refusals.size()>=12 and shop_refusals.all(func(line): return ov.ERRORS_DE.has(line)),"purchase refusals are translated: "+str(shop_refusals.filter(func(line): return not ov.ERRORS_DE.has(line))))
	check(not game.billing.available() and game.billing.offer_state("skin_neon")=="app" and not DirAccess.dir_exists_absolute(ProjectSettings.globalize_path("res://addons/GodotGooglePlayBilling")),"offline edition: no purchase plugin")
	# The live connection only runs while a fight can start or is running.
	check(not ov._link_wanted() and not ov.link.wanted and ov.link.socket==null,"no live connection without a reason")
	var linked := ov.link._complete({"id":1,"players":[{"id":7,"name":"Ida","look":{"mech":"mech_neon"},"x":1,"y":1}]}) as Dictionary
	linked = ov.link._complete({"id":1,"players":[{"id":7,"x":2,"y":1}]})
	check(linked.players[0].name=="Ida" and linked.players[0].look.mech=="mech_neon","live connection puts names and looks back in")
	ov._select_page(ov.RANKS)
	ov.state.boss = {"damage":1500000,"max_hp":5000000,"my_damage":42000,"hits_left_today":2,"tier_percent":[25,50,100],"tier_rewards":[{"crystals":2},{"crystals":4},{"crystals":6,"coins":2000}],"eligible_tiers":[true,false,false],"claimed_tiers":[false,false,false],"defeated":false}
	ov.state["board_score_week"] = {"you":9,"scores":[{"id":9,"name":"Tester","value":98765}]}
	ov._refresh()
	check(texts.call().contains("1.500.000 / 5.000.000") and texts.call().contains("1. Tester") and texts.call().contains("98.765") and texts.call().contains("WOCHENBOSS BEKÄMPFEN"),"rankings and world boss")
	net.config.min_code = 9999
	ov._refresh()
	check(net.too_old() and texts.call().contains("Bitte aktualisiere das Spiel"),"an outdated app gets a clear update page online")
	net.config = {}
	net.request.free()
	net.request = null
	net.active = {}
	net.queue.clear()
	# Purchased looks: only while the server confirms them, and taken off afterwards.
	var looks_save: Dictionary = game.data.duplicate(true)
	game.data.cosmetics.mech = "mech_original"
	var before_owned: bool = game.Cosmetics.owned(game.data,"mech_neon") or game.Cosmetics.equip(game.data,"mech_neon")
	net.set_owned(["mech_neon","unknown",5,"pass_premium_s1"])
	var premium_ok: bool = game.Cosmetics.owned(game.data,"aura_void")==(int(game.data.destroyer_pass.xp)>=1500)
	var wears: bool = game.Cosmetics.equip(game.data,"mech_neon")
	var kept: Dictionary = game.Cosmetics.clean(JSON.parse_string(JSON.stringify(game.data.cosmetics)),game.data)
	net.sign_out()
	check(not before_owned and wears and premium_ok and kept.mech=="mech_neon" and game.data.cosmetics.mech=="mech_original" and game.Cosmetics.entitled.is_empty(),"purchased looks need the server's word and come off after signing out")
	game.data = looks_save
	# Gifts: exactly once per save, inside the server's limits, remembered across save and load.
	var gift_data: Dictionary = game.Store.defaults()
	gift_data.online.pending = [7]
	var first_gift: bool = game.Store.add_gift(gift_data,7,{"coins":1500,"crystals":5,"scrap":9999999})
	var second_gift: bool = game.Store.add_gift(gift_data,7,{"coins":1500,"crystals":5,"scrap":10})
	var gift_clean: Dictionary = game.Store.clean_online(JSON.parse_string(JSON.stringify({"pending":[1,1,"x",-3,2.0],"done":gift_data.online.done})))
	check(first_gift and not second_gift and int(gift_data.coins)==1500 and int(gift_data.hero.crystals)==5 and int(gift_data.hero.scrap)==1000 and gift_data.online=={"pending":[],"done":[7]} and gift_clean=={"pending":[1,2],"done":[7]},"a gift is added once and survives save and load")
	var gift_file: Dictionary = game.OnlineClient.read_file()
	check(gift_file.get("token","")=="" and str(gift_file.get("device","")).length()>=8 and not game.data.has("token"),"no session is left behind after signing out, and none is ever in the save")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(game.OnlineClient.FILE))
	net.base = ""
	ov.state = {}
	ov.match_data = {}
	ov.lobby_data = {}
	ov.german = false
	ov.hide()
	game._show_menu()
	# The dashboard and website use the same list of looks as the game.
	var looks_file: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://online/looks.json"))
	var looks_same := true
	for look_id in game.Cosmetics.ITEMS:
		if game.Cosmetics.ITEMS[look_id].how!="start" and (not looks_file.has(look_id) or looks_file[look_id].kind!=game.Cosmetics.ITEMS[look_id].kind or looks_file[look_id].how!=game.Cosmetics.ITEMS[look_id].how):
			looks_same = false
	check(looks_same,"online/looks.json matches the looks of the game")
	# V1.06 revive, workshop and double reward.
	var second = load("res://core/world_eater.gd").new()
	second.start(901)
	second.hp = 0
	second.tick(0.05,Vector2.ZERO)
	check(second.running and second.revive_offer, "death offers one revive instead of ending")
	var revive_pause: float = second.elapsed
	second.tick(0.5,Vector2.RIGHT)
	check(second.elapsed==revive_pause, "revive offer pauses the run")
	check(second.revive() and second.hp==70.0 and not second.revive_offer and not second.revive_available, "revive restores health once")
	second.hp = 0
	second.tick(0.05,Vector2.ZERO)
	check(not second.running and not second.revive_offer, "second death ends the run")
	var declined = load("res://core/world_eater.gd").new()
	declined.start(902)
	declined.hp = 0
	declined.tick(0.05,Vector2.ZERO)
	declined.decline_revive()
	check(not declined.running and not declined.won, "declining revive ends the run without penalty")
	var shop_run = load("res://core/world_eater.gd").new()
	shop_run.start(903)
	var base_damage: float = shop_run.damage
	var base_speed: float = shop_run.speed
	shop_run.apply_workshop([2,10,5,3])
	check(is_equal_approx(shop_run.damage,base_damage*1.1) and is_equal_approx(shop_run.speed,base_speed*1.3) and shop_run.energy==40 and is_equal_approx(shop_run.coin_bonus,0.18), "workshop levels apply at run start")
	shop_run.apply_workshop([99,99,99,99])
	check(is_equal_approx(shop_run.damage,base_damage*1.1), "workshop cannot be reapplied")
	check(shop_run.workshop_cost(0)==1500 and shop_run.workshop_cost(1)==2400, "workshop cost curve")
	var bonus_data: Dictionary = load("res://core/progress_store.gd").defaults()
	var plain_data: Dictionary = bonus_data.duplicate(true)
	var bonus_run = load("res://core/world_eater.gd").new()
	bonus_run.start(904)
	bonus_run.apply_workshop([0,0,0,10])
	bonus_run.score = 5000
	bonus_run.cancel()
	bonus_run.settled = false
	var plain_run = load("res://core/world_eater.gd").new()
	plain_run.start(904)
	plain_run.score = 5000
	plain_run.cancel()
	plain_run.settled = false
	var with_bonus: int = int(bonus_run.settle(bonus_data).get("coins",0))
	var without_bonus: int = int(plain_run.settle(plain_data).get("coins",0))
	check(with_bonus==roundi(without_bonus*1.6), "salvage scanner raises coin reward")
	game.data.coins = 1500
	game.data.eater_workshop = [0,0,0,0,0]
	game._open_workshop()
	game._buy_workshop(0)
	check(int(game.data.eater_workshop[0])==1 and int(game.data.coins)==0 and game.eater_view.workshop_levels[0]==1, "buying a workshop level spends coins")
	game._buy_workshop(0)
	check(int(game.data.eater_workshop[0])==1, "workshop purchase requires coins")
	game.workshop_dialog.hide()
	game.last_eater_coins = 700
	var coins_before: int = int(game.data.coins)
	game._grant_eater_double()
	game._grant_eater_double()
	check(int(game.data.coins)==coins_before+700, "double reward grants exactly once")
	game._open_eater()
	game.eater_view.reduced = false
	game.eater_view._start()
	game.eater_view.run.won = true
	game.eater_view.run.running = false
	game.eater_view._process(0.1)
	check(not game.eater_view.result_card.visible and game.eater_view.outro_left>0.0, "boss win plays slow-motion outro first")
	for i in range(20):
		if game.eater_view.is_processing():
			game.eater_view._process(0.1)
	check(game.eater_view.result_card.visible and not game.eater_view.is_processing(), "outro ends in result screen")
	game.eater_view._leave()
	game.eater_view.wins = 0
	game.eater_view.best = 0
	game.eater_view.region_picker.selected = 0
	game.eater_view._start()
	game.eater_view.run.elapsed = 7.0
	game.eater_view._coach()
	check(game.eater_view.coaching and game.eater_view.coach_step==1 and game.eater_view.dash_button.modulate!=Color.WHITE, "first run coaches dash with glowing button")
	# The tutorial goes step by step: full energy early on does not jump ahead, the boss step comes last.
	var cv = game.eater_view
	cv._start()
	var coach_order := [cv.coach_step]
	cv.run.energy = 100
	for tick in range(260):
		cv.run.elapsed += 0.1
		cv._coach()
		if coach_order[-1]!=cv.coach_step and cv.coach_text!="":
			coach_order.append(cv.coach_step)
	cv.run.boss_spawned = true
	cv._coach()
	coach_order.append(cv.coach_step)
	check(coach_order==[-1,0,1,2,3,4], "tutorial steps come in order: %s" % str(coach_order))
	cv.run.elapsed += 13.0
	cv._coach()
	check(not cv.coaching and cv.dash_button.modulate==Color.WHITE and cv.overdrive_button.modulate==Color.WHITE, "tutorial ends after the boss hint")
	# Events and quick goals lie on the arena, the panel above keeps its height.
	cv._refresh()
	var calm := String(cv.contract_label.text)
	cv.run.event_left = 8.0
	cv.run.event_type = 1
	cv.run.blitz_kind = 3
	cv.run.blitz_left = 6.0
	cv._refresh()
	var extra_lines: Array = cv._extras()
	check(cv.contract_label.text==calm and extra_lines.size()>=2 and String(extra_lines[0][0]).begins_with("BLITZ") and extra_lines.all(func(entry: Array) -> bool: return float(entry[1])>=0.0 and float(entry[1])<=1.0), "events and quick goals do not change the panel above the arena")
	cv.run.event_left = 0.0
	cv.run.blitz_kind = -1
	cv.result_card.show()
	var room_made: bool = not cv.hud.visible
	cv._hide_result_card()
	check(room_made and cv.hud.visible, "the result card takes the place of the panel")
	game.eater_view.wins = 3
	game.eater_view._start()
	check(not game.eater_view.coaching, "experienced players get no coaching")
	game.eater_view._leave()
	game._open_eater()
	game.eater_view._start()
	game.eater_view._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	var frozen: float = game.eater_view.run.elapsed
	check(game.eater_view.paused_run and not game.eater_view.is_processing() and game.eater_view.pause_card.visible and game.eater_view.pause_info.text!="", "leaving the app pauses a live run and shows the pause menu")
	game.eater_view._start()
	check(not game.eater_view.paused_run and not game.eater_view.pause_card.visible and game.eater_view.is_processing() and game.eater_view.run.elapsed==frozen and game.eater_view.run.running, "resume continues the same run")
	game.eater_view._menu_pressed()
	check(game.eater_view.visible and game.eater_view.paused_run and game.eater_view.run.running, "MENU during a run pauses instead of quitting")
	game.eater_view.pause_resume.pressed.emit()
	check(not game.eater_view.paused_run and game.eater_view.run.running, "pause menu: resume button continues")
	game.eater_view._menu_pressed()
	game.eater_view.pause_leave.pressed.emit()
	check(not game.eater_view.visible and not game.eater_view.run.running and not game.eater_view.pause_card.visible, "pause menu: leave ends the run")
	game._open_eater()
	game.eater_view._leave()
	var deep = load("res://core/world_eater.gd").new()
	deep.start_endless(77)
	deep.expedition_clears = 1
	deep.expedition_pending = true
	deep.running = false
	var small_map: Vector2 = deep.map_size
	var start_radius: float = deep.radius
	check(deep.advance_expedition(1) and deep.endless and deep.endless_depth==1 and deep.region==1, "endless advances to next region")
	check(deep.map_size.x>small_map.x and deep.threat>1.0 and deep.radius>=start_radius, "endless sector grows map, threat and player")
	for i in range(6):
		deep.expedition_pending = true
		deep.running = false
		deep.advance_expedition(0)
	check(deep.endless_depth==7 and deep.region==1 and deep.expedition, "endless cycles all six regions past the last arena")
	deep.expedition_pending = true
	deep.running = false
	check(deep.extract_expedition() and deep.extracted, "endless can bank loot after a sector")
	var endless_data: Dictionary = load("res://core/progress_store.gd").defaults()
	deep.expedition_clears = 7
	deep.score = 90000
	var endless_reward: Dictionary = deep.settle(endless_data)
	check(int(endless_data.eater_endless_best)==7 and int(endless_reward.coins)==mini(10000+12000*7,90000+2500*7) and endless_reward.chest, "endless records best sector and scales rewards")
	var daily_a = load("res://core/world_eater.gd").new()
	var daily_b = load("res://core/world_eater.gd").new()
	daily_a.start_endless(1,20500)
	daily_b.start_endless(999,20500)
	check(daily_a.endless_daily and daily_a.actors.size()==daily_b.actors.size() and daily_a.actors[3].p==daily_b.actors[3].p, "daily endless gives everyone the same map")
	var daily_damage: float = daily_a.damage
	daily_a.apply_workshop([10,10,10,10])
	check(daily_a.damage==daily_damage and daily_a.coin_bonus==0.0, "daily endless ignores workshop bonuses")
	daily_a.expedition_clears = 1
	daily_a.expedition_pending = true
	daily_a.running = false
	check(daily_a.advance_expedition(0) and daily_a.endless_daily, "daily flag survives sector change")
	var daily_data: Dictionary = load("res://core/progress_store.gd").defaults()
	daily_data.eater_daily_day = 20499
	daily_data.eater_daily_best = 9
	daily_a.expedition_clears = 2
	daily_a.score = 5000
	daily_a.expedition_pending = false
	daily_a.cancel()
	daily_a.settled = false
	daily_a.settle(daily_data)
	check(int(daily_data.eater_daily_day)==20500 and int(daily_data.eater_daily_best)==2, "daily best resets on a new day")
	# A changed setting is on disk shortly after, without starting a run (browser tabs just close).
	var quiet_playing: bool = game.playing
	var quiet_vibration: bool = bool(game.data.vibration)
	game.playing = false
	game._toggle_vibration(not quiet_vibration)
	game._save_quietly()
	var quiet_saved: bool = bool(game.Store.load_state().vibration)==(not quiet_vibration) and not game.dirty
	game._toggle_vibration(quiet_vibration)
	game._save_quietly()
	game.playing = quiet_playing
	check(quiet_saved,"settings are saved without starting a run")
	# Update hint: switched off (no network), pure version compare, shown as the next goal only.
	var UpdateCheck = load("res://core/update_check.gd")
	check(game.update_checker!=null and game.update_checker.request==null and not game.update_checker.start(10,OS.get_environment("NO_SUCH_ADDRESS")) and not UpdateCheck.switch_on_waiting_web_build(), "offline edition never asks for updates (Google Play does that)")
	var upd_remote := {"latest_code":11,"latest_version":"1.0.0-beta.2","urls":{"android":"https://play.google.com/store/apps/details?id=com.broosskyy.destroyeverything","web":"https://example.org/"}}
	var upd_new: Dictionary = UpdateCheck.evaluate(upd_remote,10,"android")
	var upd_same: Dictionary = UpdateCheck.evaluate(upd_remote,11,"android")
	var upd_http: Dictionary = UpdateCheck.evaluate({"latest_code":12,"urls":{"web":"http://example.org/"}},10,"web")
	var upd_missing: Dictionary = UpdateCheck.evaluate(upd_remote,10,"desktop")
	var upd_junk: Dictionary = UpdateCheck.evaluate("nonsense",10,"web")
	var upd_bad_code: Dictionary = UpdateCheck.evaluate({"latest_code":"99","urls":{"web":"https://example.org/"}},10,"web")
	check(upd_new.available and upd_new.version=="1.0.0-beta.2" and upd_new.url.begins_with("https://play.google.com/") and not upd_same.available and not upd_http.available and not upd_missing.available and not upd_junk.available and not upd_bad_code.available, "update compare needs a newer build and a safe link")
	var upd_before: String = game.next_goal_kind
	game._on_update_checked(upd_new)
	var upd_kind: String = game.next_goal_kind
	var upd_text: String = game.next_goal_button.text
	game._on_update_checked(UpdateCheck.none())
	check(upd_kind=="update" and upd_text.contains("1.0.0-beta.2") and game.next_goal_kind==upd_before, "available update becomes the menu's next goal, not a popup")
	# Online test server: only with a start option; cloud saves pass the normal save checks.
	var OnlineInfo = load("res://core/build_info.gd")
	check(OnlineInfo.online_url(PackedStringArray([]),true)=="" and not ProjectSettings.has_setting("destroy_online/base_url"), "the repository holds the offline edition: even with the online tag there is no server address")
	ProjectSettings.set_setting("destroy_online/base_url","https://server.example/")
	var online_address: String = OnlineInfo.online_url(PackedStringArray([]),true)
	var offline_address: String = OnlineInfo.online_url(PackedStringArray([]),false)
	ProjectSettings.set_setting("destroy_online/base_url","http://server.example")
	var plain_address: String = OnlineInfo.online_url(PackedStringArray([]),true)
	ProjectSettings.set_setting("destroy_online/base_url",null)
	check(online_address=="https://server.example" and offline_address=="" and plain_address=="", "online edition: address only with the tag, and only https")
	check(OnlineInfo.online_url(PackedStringArray(["--online=http://127.0.0.1:8080/"]))=="http://127.0.0.1:8080" and not OnlineInfo.online_available(PackedStringArray([])) and OnlineInfo.online_url(PackedStringArray(["--other"]))=="", "online needs an explicit local server option")
	var cloud_before: Dictionary = game.data.duplicate(true)
	check(not game._apply_cloud_save({"coins":5}) and not game._apply_cloud_save({"version":99,"coins":5}) and game.data==cloud_before, "broken or newer cloud saves change nothing")
	var cloud_good: Dictionary = game.Store.defaults()
	cloud_good.coins = 31337
	cloud_good.eater_workshop = [3,99,-4,"x"]
	var cloud_applied: bool = game._apply_cloud_save(JSON.parse_string(JSON.stringify(cloud_good)))
	var cloud_backup: Variant = JSON.parse_string(FileAccess.get_file_as_string(game.CLOUD_BACKUP))
	check(cloud_applied and int(game.data.coins)==31337 and game.data.eater_workshop==[3,10,0,0,0] and cloud_backup is Dictionary and int(cloud_backup.coins)==int(cloud_before.coins) and not FileAccess.file_exists(game.CLOUD_TEMP), "cloud save is cleaned like a file, device progress backed up")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(game.CLOUD_BACKUP))
	game.data = cloud_before
	game.Store.save_state(game.data)
	var online_ui = game.online_view
	online_ui.confirm_action = ""
	var tap_one: bool = online_ui._confirmed("load")
	var tap_two: bool = online_ui._confirmed("load")
	online_ui.confirm_action = "load"
	online_ui.confirm_until = 0
	check(not tap_one and tap_two and not online_ui._confirmed("load"), "cloud load and account delete need two quick taps")
	online_ui._cloud_upload()
	online_ui._delete_account()
	check(not online_ui.client.busy() and online_ui.client.queue.is_empty(), "cloud actions do nothing while signed out")
	online_ui.confirm_action = ""
	# Loading screen: entry scene, honest step list, read-only language probe, hand-over to the menu.
	check(str(ProjectSettings.get_setting("application/run/main_scene"))=="res://boot.tscn", "boot screen is the entry scene")
	var BootLoader = load("res://ui/boot_loader.gd")
	var boot_steps_ok: bool = BootLoader.STEPS.size()>=10 and BootLoader.STEPS[-1]=="res://main.tscn"
	for boot_path in BootLoader.STEPS:
		if not ResourceLoader.exists(boot_path):
			boot_steps_ok = false
	check(boot_steps_ok, "boot steps exist and end with the main scene")
	var boot_probe := "user://boot_language_probe.json"
	var boot_file := FileAccess.open(boot_probe, FileAccess.WRITE)
	boot_file.store_string(JSON.stringify({"language":"de","coins":5}))
	boot_file.close()
	var boot_de: String = BootLoader.saved_language(boot_probe)
	var boot_after := FileAccess.get_file_as_string(boot_probe)
	boot_file = FileAccess.open(boot_probe, FileAccess.WRITE)
	boot_file.store_string("{broken")
	boot_file.close()
	var boot_broken: String = BootLoader.saved_language(boot_probe)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(boot_probe))
	check(boot_de=="de" and boot_after==JSON.stringify({"language":"de","coins":5}) and boot_broken=="en" and BootLoader.saved_language("user://boot_missing_probe.json")==game.Store.device_language(), "boot reads the language without touching the save")
	check(game.Store.device_language("de")=="de" and game.Store.device_language("DE")=="de" and game.Store.device_language("en")=="en" and game.Store.device_language("fr")=="en" and game.Store.device_language("")=="en", "A new save starts in the device language (German or English)")
	var splash_path := str(ProjectSettings.get_setting("application/boot_splash/image"))
	var splash_image := Image.load_from_file(splash_path)
	var splash_bg: Texture2D = load(BootLoader.BACKGROUND)
	check(splash_path.ends_with(".png") and splash_image!=null and splash_image.get_size()==Vector2i(BootLoader.ART_SIZE) and splash_bg!=null and splash_bg.get_size()==BootLoader.ART_SIZE and int(ProjectSettings.get_setting("application/boot_splash/stretch_mode"))==1, "start picture and loading background match in size and placement")
	var phone_rect: Rect2 = BootLoader.art_rect(Vector2(390, 844))
	var wide_rect: Rect2 = BootLoader.art_rect(Vector2(1280, 720))
	check(is_equal_approx(phone_rect.size.x, 390.0) and is_equal_approx(phone_rect.position.y, (844.0-phone_rect.size.y)*0.5) and is_equal_approx(wide_rect.size.y, 720.0) and is_equal_approx(wide_rect.position.x, (1280.0-wide_rect.size.x)*0.5), "loading picture is fitted and centred like the engine splash")
	var boot_fail = load("res://boot.tscn").instantiate()
	boot_fail.set_process(false)
	root.add_child(boot_fail)
	boot_fail._fail("res://missing.gd")
	boot_fail._set_status()
	check(boot_fail.stage=="failed" and boot_fail.status.text.contains("restart") and boot_fail.packed==null, "boot shows a clear message when loading fails")
	boot_fail.free()
	var boot = load("res://boot.tscn").instantiate()
	root.add_child(boot)
	var boot_frames := 0
	while is_instance_valid(boot) and boot_frames<240:
		await process_frame
		boot_frames += 1
	var boot_main: Node = current_scene
	check(not is_instance_valid(boot) and boot_main!=null and boot_main.get_script()!=null and boot_main.get_script().resource_path=="res://main.gd", "boot screen loads and hands over to the menu")
	if boot_main!=null and boot_main!=game and boot_main.get_script()!=null and boot_main.get_script().resource_path=="res://main.gd":
		boot_main.dirty = false
		boot_main.free()
	game.dirty = false
	game.free()
	print("Gameplay checks complete: %d failures" % failures)
	# Silence before leaving: a sound that still plays would be reported as a leak.
	for noisy in root.find_children("*","AudioStreamPlayer",true,false):
		noisy.stop()
	await create_timer(0.2).timeout
	quit(0 if failures == 0 else 1)

# Wardrobe, shiny, skills and combat power (core/cosmetics.gd, core/skills.gd, core/power.gd).
func _wardrobe_checks(game) -> void:
	var Items = game.Cosmetics
	var Skills = game.Skills
	var kept: Dictionary = game.data
	var save: Dictionary = game.Store.defaults()
	game.data = save
	var ids: Array = Items.ITEMS.keys()
	check(ids.size()>=30 and Items.KINDS.all(func(k): return Items.of_kind(k).size()>=6),"wardrobe: at least six looks per kind")
	var pictures := true
	for id in ids:
		if game.Look.picture(id,"player_mk3")==null:
			pictures = false
			print("no picture: ",id)
	check(pictures,"wardrobe: every look has a picture")
	var skins_complete := true
	for id in Items.of_kind("mech"):
		if id=="mech_original":
			continue
		for key in ["player_mk1","player_mk2","player_mk3","player_mk4","kit_scout","kit_bulwark","kit_engineer","kit_demolisher","kit_reactor","kit_phantom"]:
			if not ResourceLoader.exists("res://art/skins/%s/%s.webp" % [Items.ITEMS[id].art,key]):
				skins_complete = false
	check(skins_complete,"wardrobe: every skin fits every mech")
	# A picture that only the drawing code asks for has to stay loaded, or the mech turns into a white box.
	var held := true
	for id in Items.of_kind("mech"):
		for key in ["player_mk1","player_mk2","player_mk3","player_mk4","kit_phantom"]:
			var weak: WeakRef = weakref(game.Look.mech(id,key))
			held = held and weak.get_ref()!=null
	check(held and game.Look.mechs.size()<=game.Look.KEEP,"wardrobe: skin pictures stay loaded while they are drawn, and only a few of them")
	save.coins = 1000000000
	save.hero.crystals = 100000
	save.hero.xp = 50*99*99
	save.eater_wins = 5000
	save.eater_dungeon_wins = 50
	save.eater_career.bosses = 5000
	save.eater_career.elites = 5000
	var all_masters: Array = []
	all_masters.resize(60)
	all_masters.fill(1)
	save.arena_levels = game.ArenaLevels.clean({"0":{"open":61,"stars":all_masters}})
	game.Pass.earn(save.destroyer_pass,game.Pass.MAX_XP)
	game.Pass.claim_all(save)
	# Four pass rounds as well, without what they pay, so the prices below stay easy to follow.
	save.destroyer_pass.bonus_xp = 4*game.Pass.round_goal()
	save.destroyer_pass.bonus_claimed = 4*Items.ROUND_CHESTS
	var paid := ids.filter(func(id): return Items.ITEMS[id].how in ["store","premium"])
	check(paid.size()>=38 and paid.all(func(id): return not Items.owned(save,id) and not Items.buy(save,id) and not Items.equip(save,id)),"wardrobe: paid looks cannot be obtained in this build, not even with a full save")
	var earned := ids.filter(func(id): return Items.ITEMS[id].how not in ["store","premium"])
	for id in earned:
		if not Items.owned(save,id):
			Items.buy(save,id)
	check(earned.all(func(id): return Items.owned(save,id) and Items.equip(save,id)),"wardrobe: every other look can be earned by playing")
	check(save.coins==1000000000-10000-25000-15000-8000-12000+46500 and save.hero.crystals==100000-60-40-30-50-300-140-90-180,"wardrobe: exact prices in earned currency")
	var cheat: Dictionary = JSON.parse_string(JSON.stringify(save))
	cheat.cosmetics.bought = ["mech_neon","mech_void","aura_crown","mech_rust","mech_rust",7,"nonsense"]
	cheat.cosmetics.mech = "mech_neon"
	cheat.cosmetics.aura = "beam_toxic"
	cheat.cosmetics.wins = {"mech_rust":99,"beam_toxic":10,"mech_gold":"x"}
	var cleaned: Dictionary = Items.clean(cheat.cosmetics,save)
	check(cleaned.bought==["mech_rust"] and cleaned.mech=="mech_original" and cleaned.aura=="aura_original" and cleaned.wins=={"mech_rust":10},"wardrobe: an edited save cannot turn into a purchase")
	var old_save: Dictionary = game.Store.defaults()
	old_save.destroyer_pass.skin_mask = 3
	old_save.destroyer_pass.skin = 1
	check(Items.clean(null,old_save).mech=="mech_frost","wardrobe: old saves keep the pass skin they wore")
	# Shiny is earned per skin, once, by winning.
	save.cosmetics.mech = "mech_rust"
	save.cosmetics.wins = {}
	var turned := 0
	for i in range(Items.SHINY_WINS+3):
		turned += int(Items.record_win(save))
	check(turned==1 and Items.shiny(save,"mech_rust") and not Items.shiny(save,"mech_gold") and Items.skin_wins(save,"mech_rust")==Items.SHINY_WINS,"shiny: earned once by winning with the skin")
	# The page itself.
	save.effects = true
	game._open_wardrobe()
	await process_frame
	check(game.shop_dialog.visible and game.shop_head.visible and game.style_stage.is_visible_in_tree(),"wardrobe: page opens with the live preview")
	for kind in Items.KINDS:
		game._select_wardrobe_kind(kind)
		var tiles: Array = game.shop_rows.find_children("*","Button",true,false).filter(func(b): return b.has_meta("look"))
		check(tiles.size()==game._shown_looks(kind).size() and tiles.size()>=4 and game._shown_looks(kind).all(func(id): return not Items.ITEMS[id].how in ["store","premium"]),"wardrobe: one tile per look that can be had in this edition ("+kind+")")
	game._try_look("mech_neon")
	var act: Array = game.shop_head.find_children("*","Button",true,false).filter(func(b): return b.has_meta("look_action"))
	check(act.size()==1 and act[0].disabled and game.style_stage.mech=="mech_neon" and save.cosmetics.mech=="mech_rust","wardrobe: a paid look can be tried on, not bought")
	save = game.Store.defaults()
	game.data = save
	save.coins = 10000
	game.wardrobe_try = {}
	game._select_wardrobe_kind("mech")
	game._try_look("mech_rust")
	act = game.shop_head.find_children("*","Button",true,false).filter(func(b): return b.has_meta("look_action"))
	check(not act[0].disabled,"wardrobe: affordable look can be bought")
	act[0].pressed.emit()
	check(int(game.data.coins)==0 and game.data.cosmetics.mech=="mech_rust" and game.eater_view.look_mech=="mech_rust" and game.menu_showcase.player_tex==game.Look.mech("mech_rust","player_mk3"),"wardrobe: bought look is worn in the run and in the menu")
	check(game.Store.load_state().cosmetics.mech=="mech_rust","wardrobe: look is saved")
	game._select_shop_page(1)
	check(not game.shop_head.visible,"wardrobe: preview only on its own page")
	game.shop_dialog.hide()
	# Looks never touch the numbers of a run.
	var Rules = game.EaterRules
	var plain = Rules.new()
	plain.start(77,0)
	plain.apply_skills(game.data.hero)
	var dressed = Rules.new()
	dressed.start(77,0)
	game.data.cosmetics.aura = "aura_storm"
	dressed.apply_skills(game.data.hero)
	check(plain.damage==dressed.damage and plain.speed==dressed.speed and plain.hp==dressed.hp,"wardrobe: looks give no strength")
	# Skills: exact unlock levels, ranks and limits.
	var order := true
	for id in range(Skills.COUNT):
		var opens := int(Skills.LIST[id].level)
		if Skills.rank(opens-1,id)!=0 or Skills.rank(opens,id)!=1 or Skills.rank(opens+5,id)!=2 or Skills.rank(100,id)!=Skills.MAX_RANK or game.AtlasSkin.art(String(Skills.LIST[id].art))==null:
			order = false
	check(order,"skills: unlock at their level, grow every five levels, stop at rank five")
	check(Skills.upcoming(1)==([0,3] as Array[int]) and Skills.upcoming(100)==([-1,0] as Array[int]) and Skills.gained(2,3)==([0] as Array[int]) and Skills.gained(3,3).is_empty(),"skills: next step and level-up gains")
	var hero_max: Dictionary = game.Hero.defaults()
	hero_max.xp = 50*99*99
	hero_max.talents = [5,5,5]
	var strong = Rules.new()
	strong.start(77,0)
	var base_damage: float = strong.damage
	check(strong.apply_skills(hero_max) and not strong.apply_skills(hero_max) and is_equal_approx(strong.damage,base_damage*1.1) and is_equal_approx(strong.coin_bonus,0.1),"skills: talents count in World Eater, only once")
	strong.elapsed = 1.0
	var late = Rules.new()
	late.start(77,0)
	late.elapsed = 1.0
	check(not late.apply_skills(hero_max) and late.skills==Skills.NONE,"skills: cannot be added during a run")
	var daily = Rules.new()
	daily.start(77,0)
	daily.endless_daily = true
	check(not daily.apply_skills(hero_max) and daily.skills==Skills.NONE,"skills: daily endless run stays equal for everyone")
	# Shield: blocks one hit fully, then has to recharge.
	strong.hp = 60.0
	strong._ability_guard(100.0)
	check(is_equal_approx(strong.hp,100.0) and not strong.shield_ready() and strong.shield_left>0.0,"skills: shield blocks a hit")
	strong.shield_left = 0.0
	strong.hp = 60.0
	strong._ability_guard(100.0)
	check(strong.hp<100.0,"skills: shield needs time to recharge")
	# Drone and meteor really hit something; the magnet pulls debris.
	var field = Rules.new()
	field.start(77,0)
	field.apply_skills(hero_max)
	field.actors.clear()
	field.add_actor(field.pos+Vector2(150,0),20.0,100000.0,1,0)
	field.add_actor(field.pos+Vector2(0,120),10.0,50.0,0,0)
	var target_hp: float = field.actors[0].hp
	var debris: Vector2 = field.actors[1].p
	for i in range(140):
		field._skill_tick(0.05)
	check(field.actors[0].hp<target_hp-50.0,"skills: drone and meteor deal damage")
	check(field.pos.distance_to(field.actors[1].p)<field.pos.distance_to(debris)-20.0,"skills: magnet pulls small objects")
	# Combat power only grows, and only with real progress.
	var weak: Dictionary = game.Store.defaults()
	var before: int = game.Power.total(weak)
	weak.cosmetics.bought = ["mech_rust"]
	weak.cosmetics.mech = "mech_rust"
	check(before==100 and game.Power.total(weak)==before,"power: starts at 100, looks add nothing")
	weak.hero.xp = 50*9*9
	var leveled: int = game.Power.total(weak)
	weak.eater_workshop[0] = 3
	check(leveled>before and game.Power.total(weak)>leveled,"power: grows with level and workshop")
	# Bosses tower over the mech at every size and never fill the whole screen.
	var view = game.eater_view
	var kept_radius: float = view.run.radius
	var towers := true
	for size_now in [28.0,60.0,90.0,110.0]:
		view.run.radius = size_now
		var shown: float = view._boss_view_radius(52.0)*2.7
		if shown<minf(size_now*2.8*1.3,view.field.size.x*0.65/view.zoom)-1.0 or shown<52.0*2.7-0.1:
			towers = false
	view.run.radius = kept_radius
	check(towers,"boss: always drawn bigger than the mech")
	# Result card: level-up is named with the skill it brought.
	game.eater_view._fill_result_level(50*1*1,50*2*2)
	var named: Array = game.eater_view.result_level.find_children("*","HBoxContainer",true,false).filter(func(n): return n.has_meta("skill"))
	check(game.eater_view.result_level.get_meta("level_up") and named.size()==1 and int(named[0].get_meta("skill"))==Skills.CRIT,"result: level-up names the new skill")
	game.eater_view._fill_result_level(100,100)
	check(not game.eater_view.result_level.visible,"result: no level row without XP")
	# Camera cutout and gesture bar: everything moves inside, backgrounds still reach the edge.
	var SafeArea = game.SafeArea
	check(SafeArea.from_rects(Rect2i(0,130,1080,2210),Vector2i(1080,2340))==Vector4(0,130,0,0),"cutout: top margin from the phone's report")
	check(SafeArea.from_rects(Rect2i(),Vector2i(1080,2340))==Vector4.ZERO and SafeArea.from_rects(Rect2i(0,2000,1080,300),Vector2i(1080,2340)).y<300.0,"cutout: a nonsense report cannot hide the game")
	game.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	SafeArea.forced = Vector4(0,4,0,2)
	game._apply_safe_area()
	await process_frame
	var whole: Rect2 = game.get_viewport_rect()
	var unit := whole.size.x/float(root.size.x)
	check(absf(game.get_global_rect().position.y-ceil(4*unit))<1.5 and absf(whole.end.y-game.get_global_rect().end.y-ceil(2*unit))<1.5,"cutout: the interface stays inside")
	var edge_to_edge := true
	for node in get_nodes_in_group(SafeArea.BEHIND):
		if node.is_visible_in_tree() and not node.get_global_rect().grow(1.0).encloses(whole):
			edge_to_edge = false
	check(edge_to_edge,"cutout: backgrounds reach the edge")
	game._popup(game.settings_dialog,Vector2i(600,760))
	await process_frame
	var page: Window = game.settings_dialog
	check(page.position.y-page.get_theme_constant("title_height")>=game._usable_rect().position.y and page.position.y+page.size.y<=game._usable_rect().end.y,"cutout: windows stay inside, close button reachable")
	page.hide()
	SafeArea.forced = Vector4.ZERO
	game._apply_safe_area()
	await process_frame
	check(game.get_global_rect().is_equal_approx(whole),"cutout: phones without one use the whole screen")
	# Android back key: closes what is on top, one thing at a time, and never the game by surprise.
	game._show_menu()
	game._open_shop()
	game.last_back = -game.BACK_GAP
	game.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	game.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	check(not game._dialog_open() and game.menu_layer.visible,"back key: one press closes only the open window, even when Android 16 reports it twice")
	game._open_eater()
	game._popup(game.settings_dialog,Vector2i(600,760))
	game._back_step()
	check(not game._dialog_open() and game.eater_view.visible,"back key: a window over World Eater closes alone")
	if game.eater_view.mode_sheet==null:
		game.eater_view._build_mode_sheet()
	game.eater_view.mode_sheet.show()
	game._back_step()
	check(not game.eater_view.mode_sheet.visible and game.eater_view.visible,"back key: the mode list closes alone")
	game.eater_view._start()
	game._back_step()
	game._back_step()
	check(game.eater_view.visible and game.eater_view.paused_run and game.eater_view.run.running,"back key: a run pauses and is never lost")
	game.eater_view._leave()
	game._open_eater()
	game._back_step()
	check(not game.eater_view.visible and game.menu_layer.visible,"back key: then World Eater returns to the menu")
	# Tower defense: back pauses the round, leaving is a second, clear step.
	game._open_tower_defense()
	game.td_view._start()
	game._back_step()
	game._back_step()
	check(game.td_view.visible and game.td_view.run.running and game.td_view.pause_layer.visible and not game.td_view.is_processing(),"back key: a tower defense round pauses and is never lost")
	game.td_view.resume_button.pressed.emit()
	check(game.td_view.is_processing() and not game.td_view.pause_layer.visible and game.td_view.run.running,"tower defense: continues where it paused")
	game.td_view._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	check(game.td_view.pause_layer.visible,"tower defense: a phone call pauses the round")
	game.td_view.quit_button.pressed.emit()
	check(not game.td_view.visible and not game.td_view.run.running and not game.td_view.pause_layer.visible and game.menu_layer.visible,"tower defense: leaving from the pause returns to the menu")
	# Save code: to another device and back, nothing lost, nothing replaced by accident.
	var SaveCode = load("res://core/save_code.gd")
	var code_before: Dictionary = game.data.duplicate(true)
	var travel: Dictionary = game.data.duplicate(true)
	travel.coins = 77123
	travel.eater_wins = 41
	travel.language = "de"
	travel.ui_size = 2
	var travel_code: String = SaveCode.encode(travel)
	var arrived: Dictionary = SaveCode.decode("Hallo, mein Code:\n"+travel_code.substr(0,120)+"\n"+travel_code.substr(120)+"\nviel Spaß")
	check(int(arrived.get("coins",0))==77123 and int(arrived.get("eater_wins",0))==41,"save code: survives a message with greeting and line breaks (%d characters)" % travel_code.length())
	check(SaveCode.decode("").is_empty() and SaveCode.decode("hello").is_empty() and SaveCode.decode(travel_code.left(-1)).is_empty() and SaveCode.decode(travel_code.substr(0,200)).is_empty() and SaveCode.decode(travel_code.replace(travel_code.substr(40,6),"AAAAAA")).is_empty(),"save code: cut off or changed codes are refused")
	game._open_settings()
	game._open_transfer()
	var page_t = game.transfer_page
	check(not game.settings_dialog.visible and game.transfer_dialog.visible and not page_t.load_button.visible,"save transfer: own page, nothing to load without a code")
	page_t._read("DE1:kaputt")
	check(not page_t.load_button.visible and page_t.found_label.text!="" and page_t.found.is_empty(),"save transfer: a broken code explains itself and offers nothing")
	travel.version = 99
	page_t._read(SaveCode.encode(travel))
	check(not page_t.load_button.visible and page_t.found_label.text.contains("newer"),"save transfer: a save from a newer version asks for an update")
	travel.version = game.Store.SAVE_VERSION
	page_t._read(travel_code)
	check(page_t.load_button.visible and page_t.found_label.text.contains("41") and game.data==code_before,"save transfer: shows what is in the code before anything changes")
	page_t._load()
	check(int(game.data.coins)==77123 and int(game.data.eater_wins)==41 and game.data.language==code_before.language and game.data.ui_size==code_before.ui_size,"save transfer: loads the progress and keeps the settings of this device")
	page_t.reset()
	check(page_t.undo_button.visible and game.restore_replaced_save() and int(game.data.coins)==int(code_before.coins) and int(game.data.eater_wins)==int(code_before.eater_wins),"save transfer: the save from before comes back")
	game.transfer_dialog.hide()
	var report: String = game.bug_report()
	check(report.contains(load("res://core/build_info.gd").VERSION) and report.split("\n").size()==5 and not report.contains("@"),"bug report: version, device and progress in five lines")
	game.data = code_before
	game._save()
	# Privacy text and licences inside the app (Google Play and the licences ask for both).
	game._open_settings()
	game._open_about()
	var about = game.about_page
	var empty_licences := 0
	for i in range(about.picker.item_count):
		about._show_licence(i)
		if about.licence.text.length()<100:
			empty_licences += 1
	check(game.about_dialog.visible and not game.settings_dialog.visible and about.picker.item_count>8 and empty_licences==0,"about page: every one of the %d licence entries has its text" % about.picker.item_count)
	check("\n".join(about.privacy(false,false)).contains("collects no data") and not "\n".join(about.privacy(false,false)).contains("server") and "\n".join(about.privacy(true,false)).contains("server stores") and "\n".join(about.privacy(false,true)).contains("IP address"),"about page: the privacy text fits the edition and the platform")
	check(about.policy_address("https://game.example","")=="https://game.example/datenschutz" and about.policy_address("","https://me.example/p")=="https://me.example/p" and about.policy_address("","")=="" and about.policy_address("http://127.0.0.1:8080","")=="","about page: links only a real https address")
	check(FileAccess.get_file_as_string("res://export_presets.cfg").count("include_filter=\"ui/fonts/*.txt\"")==4,"exports: the font licences travel with every build")
	about.picker.show_popup()
	game._back_step()
	check(not about.picker.get_popup().visible and game.about_dialog.visible,"back key: an open selection list closes alone")
	game._back_step()
	check(not game.about_dialog.visible,"back key: then the page closes")
	# Server catalogue and game catalogue must offer the same things for the same price.
	var text := FileAccess.get_file_as_string("res://online/store.py").get_slice("STARTER = [",1).get_slice("\n]",0)
	var same := text!=""
	for product in Items.PRODUCTS:
		var line := text.get_slice('("%s",' % product,1).get_slice("\n",0)
		if not text.contains('("%s",' % product) or not line.contains(',%d,[' % int(Items.PRODUCTS[product].cents)):
			same = false
	check(same,"shop: server and game list the same products and prices")
	game.data = kept
	game._apply_looks()

# World Eater in 3D: another picture of the same game.
func _check_3d(game) -> void:
	var v = game.eater_view
	var kept_run = v.run
	game._open_eater()
	check(v.arena_3d==null and v.layout_title.text=="WORLD EATER" and v.dash_button.get_parent()==v.skill_row,"3D arena: World Eater stays flat")
	v._pick_mode(2)
	v._leave()
	var Arena = load("res://ui/arena_3d.gd")
	var broken: Array[String] = []
	var all: Array = Arena.Models.names()
	for skin in Arena.Models.SKINS:
		for form in range(4): all.append("mech:%s:%d" % [skin,form])
	for id in all:
		var parts: Array = Arena.Models.get_model(id)
		var corners := 0
		for part in parts: corners += part[1].surface_get_array_len(0)
		if parts.is_empty() or corners<30: broken.append(id)
	check(broken.is_empty(),"3D view: all %d models are complete %s" % [all.size(),broken])
	var bare: Array[String] = []
	for id in game.Cosmetics.ITEMS:
		var item: Dictionary = game.Cosmetics.ITEMS[id]
		if item.kind=="mech" and item.art!="" and not Arena.Models.SKINS.has(item.art): bare.append(id)
	check(bare.is_empty(),"3D view: every mech look has its colours %s" % [bare])
	game.menu_mode_buttons[5].pressed.emit()
	check(v.visible and v.arena_3d!=null and v.region_picker.selected==0 and v.layout_title.text in ["3D ARENA","3D-ARENA"] and v.dash_button.get_parent()==v.skill_corner and v.skill_corner.visible and not v.skill_row.visible,"3D arena: opens from the menu as a mode of its own")
	v._open_mode_sheet()
	var offered: Array = v.mode_cards.keys().filter(func(id): return v.mode_cards[id][0].visible)
	offered.sort()
	var expected: Array = v.MODES_3D.duplicate()
	expected.sort()
	check(offered==expected,"3D arena: offers six arenas, Boss Hunt and Endless %s" % [offered])
	v._close_mode_sheet()
	# The same seed and the same steps with and without the 3D picture must end in the same state.
	var ends: Array = []
	var missing := 0
	for with_picture in [false,true]:
		var trace: Array = []
		for place in range(6):
			var r = game.eater_view.Rules.new()
			r.start(4711,place)
			v.run = r
			for i in range(500):
				if r.choosing: r.choose(0)
				if r.revive_offer: r.revive()
				if i==200:
					r._spawn_enemy(true)
					r.boss_spawned = true
				if i%60==0: r.dash()
				r.pulse()
				r.tick(0.05,Vector2.from_angle(float(i)*0.03))
				if with_picture and i%4==0:
					for e in r.events: v.arena_3d.event(e,Color.ORANGE)
					v.arena_3d.show_run(v,0.05)
				r.events.clear()
			trace.append([r.pos,r.hp,r.score,r.destroyed,r.actors.size(),r.rng.state])
			if with_picture:
				v.arena_3d.show_run(v,0.05)
				var shown: Array = v.arena_3d.actors
				if shown.size()!=r.actors.size(): missing += 1
				for i in range(mini(shown.size(),r.actors.size())):
					if not is_same(shown[i].data,r.actors[i]): missing += 1
		ends.append(trace)
	check(ends[0]==ends[1],"3D view: six arenas end exactly as without it")
	var no_shape: Array[String] = []
	var source := FileAccess.get_file_as_string("res://ui/arena_3d.gd")
	for look in Arena.Look.Items.ITEMS:
		var short := String(look).get_slice("_",1)
		if short=="original": continue
		if String(look).begins_with("blast_") and not Arena.BURSTS.has(short): no_shape.append(look)
		if String(look).begins_with("aura_") and not source.contains("\n\t\t\"%s\":\n" % short): no_shape.append(look)
	for id in range(1,v.Career.KIT_COUNT):
		if Arena.Models.get_model("kit_%d" % id).is_empty(): no_shape.append("kit_%d" % id)
	check(no_shape.is_empty(),"3D view: every explosion, aura and kit has its own shape %s" % [no_shape])
	var worn: Array = [v.look_mech,v.look_blast,v.look_beam,v.look_aura,v.look_shiny]
	var kept_kit := [v.loadout_picker.selected,v.run.loadout]
	v.loadout_picker.select(3)
	v.run.loadout = 3
	v.set_looks("mech_frost","blast_emerald","beam_original","aura_royal",true)
	v.arena_3d.show_run(v,0.02)
	var with_gear: int = v.arena_3d.player.made.meshes.size()
	v.arena_3d.event({"kind":2,"p":v.run.pos,"r":90.0,"fx":""},v._blast_color())
	check(v.arena_3d.bits.any(func(b): return b[0]==7),"3D view: the emerald explosion throws cut stones")
	v.loadout_picker.select(0)
	v.run.loadout = 0
	v.arena_3d.show_run(v,0.02)
	check(v.arena_3d.player.made.meshes.size()<with_gear,"3D view: the mech wears the gear of its kit")
	v.loadout_picker.select(kept_kit[0])
	v.run.loadout = kept_kit[1]
	v.set_looks(worn[0],worn[1],worn[2],worn[3],worn[4])
	var blank := Image.create(64,64,false,Image.FORMAT_RGB8)
	blank.fill(Color("#101d2c"))
	var drawn: Image = blank.duplicate()
	drawn.fill_rect(Rect2i(20,20,20,20),Color.ORANGE)
	check(Arena.flat_picture(blank) and not Arena.flat_picture(drawn) and not Arena.flat_picture(null),"3D view: an empty picture is recognised")
	check(missing==0,"3D view: every object of the rules has exactly one model")
	v.run = kept_run
	_check_behind(game)
	_check_thumbs(game)
	v._pick_mode(4)
	v._leave()
	check(v.arena_3d==null and v.region_picker.selected==2 and not v.wide_picture.visible and v.dash_button.get_parent()==v.skill_row and v.skill_row.visible and game.menu_layer.visible,"3D arena: World Eater is as it was afterwards")
	game.menu_mode_buttons[5].pressed.emit()
	check(v.region_picker.selected==4,"3D arena: remembers its own arena")
	v.arena_3d.picture_empty.emit()
	check(v.arena_3d==null and not v.visible and game.menu_layer.visible and game.no_3d_dialog.visible,"3D arena: a device that cannot draw it goes back to the menu and says so")
	game.no_3d_dialog.hide()
	v._open_mode_sheet()
	check(v.mode_cards[3][0].visible and v.mode_cards[12][0].visible,"3D arena: World Eater still offers every mode")
	v._close_mode_sheet()
	var stored: Dictionary = game.Store.defaults()
	stored.look_speed = 2
	stored.view_3d = true
	stored.view_chase = false
	var file := FileAccess.open("user://view3d.json",FileAccess.WRITE)
	file.store_string(JSON.stringify(stored))
	file.close()
	var read_back: Dictionary = game.Store._read("user://view3d.json")
	check(read_back.look_speed==2 and not read_back.has("view_3d") and not read_back.has("view_chase"),"3D arena: the turning speed is kept, the old switches are gone and harm nothing")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://view3d.json"))

func _touch_3d(v, finger: int, at: Vector2, down: bool) -> void:
	var touch := InputEventScreenTouch.new()
	touch.index = finger
	touch.position = at
	touch.pressed = down
	v._field_input(touch)
	if finger==0:
		# The first finger also arrives as an imitated mouse.
		var mouse := InputEventMouseButton.new()
		mouse.device = InputEvent.DEVICE_ID_EMULATION
		mouse.button_index = MOUSE_BUTTON_LEFT
		mouse.position = at
		mouse.pressed = down
		v._field_input(mouse)

func _slide_3d(v, finger: int, to: Vector2, by: Vector2) -> void:
	var slide := InputEventScreenDrag.new()
	slide.index = finger
	slide.position = to
	slide.relative = by
	v._field_input(slide)

# Left thumb walks, right thumb turns, both at once and in any order. Nothing else ever moves the view.
func _check_thumbs(game) -> void:
	var v = game.eater_view
	var kept = v.run
	v.run = v.Rules.new()
	v.run.start(99,0)
	v._reset_input()
	v.look_angle = 0.0
	v.look_tilt = 0.0
	var wide: float = v.field.size.x
	for first in [0,1]:
		var walker: int = first
		var looker: int = 1-first
		v._reset_input()
		v.look_angle = 0.0
		for finger in [0,1]:
			_touch_3d(v,finger,Vector2(wide*(0.2 if finger==walker else 0.8),200),true)
		_slide_3d(v,walker,Vector2(wide*0.2,130),Vector2(0,-70))
		check(v.stick.distance_to(Vector2.UP)<0.01 and v.look_angle==0.0,"3D steering: the left thumb walks and does not turn (finger %d)" % walker)
		_slide_3d(v,looker,Vector2(wide*0.8+60,200),Vector2(60,0))
		check(v.look_angle>0.3 and v.stick.distance_to(Vector2.UP)<0.01,"3D steering: the right thumb turns while the left one walks (finger %d)" % looker)
		check(v._turned(v.stick).distance_to(Vector2.UP.rotated(v.look_angle))<0.01,"3D steering: up on the stick is always straight ahead")
		_touch_3d(v,looker,Vector2(wide*0.8+60,200),false)
		check(v.pointer==walker and v.look_pointer==-2 and v.stick.length()>0.9,"3D steering: lifting the right thumb does not stop the mech")
		# A thumb stays what it was, even when it slides to the other half.
		_slide_3d(v,walker,Vector2(wide*0.7,200),Vector2(wide*0.5,0))
		check(v.pointer==walker and v.stick.x>0.9,"3D steering: the walking thumb may slide across the middle")
		_slide_3d(v,walker,Vector2(wide*0.7-150,200),Vector2(-150,0))
		check(v.stick.x<-0.3,"3D steering: turning round is a short way for the thumb")
		_touch_3d(v,walker,Vector2(wide*0.7,200),false)
		check(v.pointer==-2 and v.stick==Vector2.ZERO,"3D steering: letting go stops")
	_touch_3d(v,0,Vector2(wide*0.2,200),true)
	_slide_3d(v,0,Vector2(wide*0.2+5,200),Vector2(5,0))
	check(v.stick==Vector2.ZERO,"3D steering: a thumb that only trembles does not walk")
	_touch_3d(v,0,Vector2(wide*0.2,200),false)
	_touch_3d(v,1,Vector2(wide*0.8,200),true)
	for i in range(40): _slide_3d(v,1,Vector2(wide*0.8,200),Vector2(0,60))
	var highest: float = v.look_tilt
	for i in range(80): _slide_3d(v,1,Vector2(wide*0.8,200),Vector2(0,-60))
	var Arena = v.Arena3D
	check(is_equal_approx(highest,Arena.TILT_HIGH) and is_equal_approx(v.look_tilt,Arena.TILT_LOW),"3D steering: up and down has limits")
	_touch_3d(v,1,Vector2(wide*0.8,200),false)
	# A whole fight with a boss, dashes, hits and walking in circles: the view never turns or tilts by itself.
	v.look_angle = 0.7
	v.look_tilt = 0.1
	v.arena_3d.size = Vector2i(400,860)
	v.arena_3d.focus_set = false
	v.arena_3d.show_run(v,0.05)
	var sees: Basis = v.arena_3d.eye.global_basis
	var turned: Array = []
	v.run.pos = v.run.map_size*0.5
	for i in range(400):
		if v.run.choosing: v.run.choose(0)
		if v.run.revive_offer: v.run.revive()
		if i==100:
			v.run._spawn_enemy(true)
			v.run.boss_spawned = true
			v.boss_burst = 1.0
		if i%50==0: v.run.dash()
		v.run.tick(0.05,v._turned(Vector2.from_angle(float(i)*0.05)))
		v.run.events.clear()
		v.shake = 9.0
		v.arena_3d.show_run(v,0.05)
		if v.look_angle!=0.7 or v.look_tilt!=0.1 or v.arena_3d.eye.fov!=62.0: turned.append(i)
		if absf(wrapf(atan2(v.arena_3d.eye.global_basis.z.x,v.arena_3d.eye.global_basis.z.z)-atan2(sees.z.x,sees.z.z),-PI,PI))>0.001: turned.append([i,"yaw"])
	check(turned.is_empty(),"3D camera: only the player turns it, no swing, no shaking, no zoom %s" % [turned.slice(0,4)])
	v.shake = 0.0
	v.boss_burst = 0.0
	var steps: Array = []
	for step in [0,1,2]:
		v.set_look_speed(step)
		v.look_angle = 0.0
		v._look(Vector2(50,0))
		steps.append(v.look_angle)
	check(steps[0]<steps[1] and steps[1]<steps[2],"3D steering: three turning speeds")
	v.pause_look.pressed.emit()
	check(v.look_step==0 and game.data.look_speed==0,"3D steering: the speed is chosen in the pause and kept")
	v.set_look_speed(1)
	game.data.look_speed = 1
	v._reset_input()
	v.look_angle = 0.0
	v.look_tilt = 0.0
	v.run = kept

# A finger arrives as a touch and as an imitated mouse: one tap must select a spot once and keep it.
func _check_tower_tap(game) -> void:
	var v = game.td_view
	var kept: Dictionary = game.data.duplicate(true)
	game._open_tower_defense()
	v.map_pick = 0
	v._begin(false)
	v.set_process(false)
	v.view_scale = 1.0
	v.view_origin = Vector2.ZERO
	for down in [true,false]:
		var mouse := InputEventMouseButton.new()
		mouse.device = InputEvent.DEVICE_ID_EMULATION
		mouse.button_index = MOUSE_BUTTON_LEFT
		mouse.pressed = down
		mouse.position = v.run.towers[2].p
		v._field_input(mouse)
		var touch := InputEventScreenTouch.new()
		touch.pressed = down
		touch.position = v.run.towers[2].p
		v._field_input(touch)
	check(v.selected==2,"tower defense: one tap with a finger selects a spot and keeps it")
	v.run.running = false
	v.fx.clear()
	v.hide()
	v.closed.emit()
	game.data = kept
	game._refresh()

func _check_behind(game) -> void:
	var v = game.eater_view
	var kept = v.run
	v.run = v.Rules.new()
	v.run.start(99,0)
	v.look_tilt = 0.0
	v.arena_3d.size = Vector2i(400,600)
	var field := Vector2(400,600)
	var wrong: Array = []
	for i in range(8):
		v.look_angle = wrapf(TAU*i/8.0,-PI,PI)
		v.arena_3d.focus_set = false
		v.arena_3d.show_run(v,0.05)
		var on: Vector2 = v._turned(Vector2.UP)
		var front: Vector2 = v.run.pos+on*300.0
		var back: Vector2 = v.run.pos-on*900.0
		var own: Vector2 = v.arena_3d.spot(v.run.pos,20.0,field)
		var far: Vector2 = v.arena_3d.spot(front,0.0,field)
		if not Rect2(Vector2.ZERO,field).has_point(own) or not v.arena_3d.shows(v.run.pos,10.0): wrong.append([i,"mech"])
		if absf(far.x-200.0)>12.0 or far.y>=own.y or not v.arena_3d.shows(front,10.0): wrong.append([i,"front",far])
		if v.arena_3d.shows(back,10.0) or v.arena_3d.spot(back,20.0,field).y<field.y: wrong.append([i,"back"])
		if v.arena_3d.spot(v.run.pos+on.rotated(PI*0.5)*60.0,20.0,field).x<=own.x: wrong.append([i,"right"])
		var up: Vector2 = v._minimap_point(v.run.map_size*0.5+on*200.0,Vector2.ZERO)
		if up.y>=0.0 or absf(up.x)>4.0: wrong.append([i,"map",up])
	check(wrong.is_empty(),"behind the mech: forward is ahead, right is right, nothing behind you is shown %s" % [wrong.slice(0,3)])
	# In every corner, with every line of sight, every tilt and both shapes of the screen the mech stays in the middle.
	var lost: Array = []
	for shape in [Vector2i(400,860),Vector2i(840,390)]:
		v.arena_3d.size = shape
		for corner in [Vector2(40,40),Vector2(v.run.map_size.x-40,40),Vector2(40,v.run.map_size.y-40),v.run.map_size-Vector2(40,40),v.run.map_size*0.5]:
			v.run.pos = corner
			for i in range(24):
				v.look_angle = wrapf(TAU*i/8.0+0.2,-PI,PI)
				v.look_tilt = [0.0,v.Arena3D.TILT_LOW,v.Arena3D.TILT_HIGH][i/8]
				v.arena_3d.focus_set = false
				v.arena_3d.show_run(v,0.05)
				var place: Vector2 = v.arena_3d.spot(corner,v.run.radius,Vector2(shape))/Vector2(shape)
				if absf(place.x-0.5)>0.03 or place.y<0.36 or place.y>0.84: lost.append([shape,corner,i,place])
	v.look_tilt = 0.0
	check(lost.is_empty(),"behind the mech: it stays in the middle in every corner, tall and wide %s" % [lost.slice(0,3)])
	v.run.pos = v.run.map_size*0.5
	v.look_angle = 0.3
	v.arena_3d.size = Vector2i(400,860)
	v.arena_3d.focus_set = false
	v.arena_3d.show_run(v,0.016)
	check(v.arena_3d.ahead.distance_to(Vector2.UP.rotated(0.3))<0.001,"3D: a run starts right behind the mech, without a flight")
	# A boss falls: the rules place it at once, the picture follows within a second.
	v.run._spawn_enemy(true)
	v.run.boss_spawned = true
	v.arena_3d.show_run(v,0.016)
	var foe: Array = v.arena_3d.actors.filter(func(e): return int(e.data.kind)==2)
	var high: float = 0.0 if foe.is_empty() else float(foe[0].fall)
	var stands: Vector2 = Vector2.ZERO if foe.is_empty() else foe[0].data.p
	for i in range(20): v.arena_3d.show_run(v,0.05)
	check(not foe.is_empty() and high>0.0 and foe[0].fall==0.0 and foe[0].data.p==stands and foe[0].made.root.position.y<0.01,"3D: a boss falls from the sky and lands where the rules put it")
	check(not v.fills_screen() or v.wide_picture!=null,"behind the mech: the arena may fill the screen")
	v.start_button.hide()
	v.arena_3d.frame = Rect2(-20,-100,440,900)
	var on_wide: Vector2 = v.arena_3d.spot(v.run.pos,v.run.radius,field)
	check(v.fills_screen() and absf(on_wide.x-200.0)<16.0 and on_wide.y>200.0,"behind the mech: marks follow the picture behind the whole screen %s" % [on_wide])
	v._set_wide(true)
	check(v.wide_picture.visible and v.wide_picture.texture!=null and v.hud.self_modulate.a<1.0,"behind the mech: the arena fills the screen during a run")
	var arena: Object = v.arena_3d
	arena.detail = 1.0
	arena.detail_wait = 0.0
	arena.ease_off(0.016,0.1)
	var stays: float = arena.detail
	for i in range(12): arena.ease_off(0.040,2.0)
	check(stays==1.0 and is_equal_approx(arena.detail,0.6),"3D: the picture gets coarser step by step on a slow device, never below 60 percent")
	arena.detail = 1.0
	check(arena.sky.sky!=null and arena.ground_look!=null,"3D: every world has its own sky and ground")
	arena.lite = true
	arena._simple()
	check(arena.ground_look.get_shader_parameter("simple")==true and arena.Kit.material(false).get_shader_parameter("gloss")==0.0,"3D: a slow device does without the costly surfaces")
	arena.lite = false
	arena._simple()
	v._set_wide(false)
	check(not v.wide_picture.visible and v.wide_picture.texture==null and v.hud.self_modulate.a==1.0,"behind the mech: everything is back after it")
	v.arena_3d.frame = Rect2()
	v.start_button.show()
	# However big the machine gets, it never fills the picture.
	v.arena_3d.size = Vector2i(400,860)
	for big in [28.0,60.0,95.0]:
		v.run.radius = big
		v.arena_3d.focus_set = false
		v.arena_3d.show_run(v,0.05)
		var share_of: float = v.arena_3d.measure(v.run.pos,big*3.0*v.arena_3d.bulk,Vector2(400,860))/860.0
		check(share_of>0.07 and share_of<0.27,"behind the mech: seen well at every size, radius %d takes %.2f of the height" % [big,share_of])
	v.run = kept

# ---------- block city ----------
const City = preload("res://core/city_fight.gd")
const CityWorld = preload("res://core/block_world.gd")

func _city_steps(f, n: int) -> void:
	for i in n: f.tick(0.025)

# A match on an empty square: everybody else stands far away and does nothing.
func _city_alone(number: int):
	var f = City.new()
	f.start(number)
	for man in f.men.slice(1): man.alive = false
	f.men[1].alive = true
	f.men[1].bot = false          # nobody steers it: it stands still
	f.me.pos = Vector3(10,3,10)
	f.men[1].pos = Vector3(130,3,130)
	f.zone_time = -10000.0
	f.want.yaw = 0.0
	f.want.pitch = 0.0
	return f

func _check_city(game) -> void:
	var W := CityWorld
	# --- the city itself
	for number in [1,2,3]:
		var w = CityWorld.new()
		w.build(number)
		var held := {}
		var stack: Array = []
		var solid := 0
		for i in w.cells.size():
			if w.cells[i]!=0 and i>=W.LAYER*2: solid += 1
			if i>=W.LAYER*2 and i<W.LAYER*3:
				held[i] = true
				stack.append(i)
		while not stack.is_empty():
			var here: int = stack.pop_back()
			for go in [1,-1,W.W,-W.W,W.LAYER,-W.LAYER]:
				var n: int = here+go
				if n>=W.LAYER*2 and n<w.cells.size() and w.cells[n]!=0 and not held.has(n):
					held[n] = true
					stack.append(n)
		var good: bool = held.size()==solid and w.chests.size()>=12 and w.parking.size()>=6
		for p in w.chests:
			if not w.room_for(p+Vector3(0,0.01,0),0.3,1.0) or not w.solid(floori(p.x),floori(p.y)-1,floori(p.z)):
				good = false
				print("chest ",p," ",w.kind(floori(p.x),floori(p.y),floori(p.z))," on ",w.kind(floori(p.x),floori(p.y)-1,floori(p.z)))
		for p in w.spawns: good = good and w.room_for(p+Vector3(0,0.01,0),0.3,1.78)
		check(good,"City %d: nothing hangs in the air, chests and starts are free (%d of %d held, %d chests)" % [number,held.size(),solid,w.chests.size()])
	var w = CityWorld.new()
	w.build(1)
	for y in range(3,9): w.change(10,y,10,W.BRICK)
	for x in range(11,15): w.change(x,8,10,W.BRICK)
	var hit: Dictionary = w.ray(Vector3(5.5,5.5,10.5),Vector3.RIGHT,20.0)
	check(hit.get("cell")==Vector3i(10,5,10) and hit.normal==Vector3i.LEFT and is_equal_approx(hit.far,4.5),"City: a line finds the first block and its side")
	check(w.strike(Vector3i(10,4,10),20.0)==0 and w.strike(Vector3i(10,4,10),500.0)==W.BRICK and w.strike(Vector3i(10,0,10),1e8)==0,"City: blocks break after enough damage, rock at the bottom never")
	var fallen: Array = w.collapse([Vector3i(10,4,10)])
	check(fallen.size()==8 and w.kind(12,8,10)==0 and w.kind(10,3,10)==W.BRICK,"City: what stands on nothing falls, the rest stays (%d)" % fallen.size())

	# --- walking, jumping, flying; the view belongs to the player
	var f = _city_alone(4)
	for z in range(4,16):
		for x in range(4,16):
			for y in range(3,20): f.world.put(x,y,z,0)
			f.world.put(x,2,z,W.ROAD)
	f.want.move = Vector2(0,1)
	var z0: float = f.me.pos.z
	_city_steps(f,20)
	check(f.me.pos.z<z0-1.5 and absf(f.me.pos.x-10.0)<0.01 and f.want.yaw==0.0 and f.want.pitch==0.0,"City: forward goes where you look, and walking never turns the view")
	f.me.pos = Vector3(10,3,10)
	f.me.vel = Vector3.ZERO
	for x in range(8,13): f.world.change(x,3,8,W.CONCRETE)
	_city_steps(f,30)
	check(f.me.pos.y>=3.99 or f.me.pos.z<7.5,"City: one block is a step")
	for x in range(6,15):
		for y in range(3,6): f.world.change(x,y,6,W.CONCRETE)
	f.me.pos = Vector3(10,3,7.6)
	f.me.vel = Vector3.ZERO
	_city_steps(f,40)
	check(f.me.pos.z>7.0 and f.me.pos.y<4.5,"City: a wall holds you")
	f.want.move = Vector2.ZERO
	f.me.pos = Vector3(10,3,12)
	f.me.energy = 100.0
	_city_steps(f,8)
	f.want.jump = true
	_city_steps(f,6)
	var jumped: bool = f.me.pos.y>3.5 and not f.me.flying
	f.want.jump = true
	f.want.up = true
	_city_steps(f,40)
	check(jumped and f.me.flying and f.me.pos.y>8.0 and f.me.energy<100.0,"City: jump, jump again and you fly, which costs energy (%.1f)" % f.me.pos.y)
	f.want.up = false
	f.me.energy = 0.1
	f.me.hp = 100.0
	_city_steps(f,80)
	check(not f.me.flying and f.me.on_ground and f.me.hp>60.0,"City: without energy you come down")
	f.me.energy = 0.0
	f.want.charge = true
	_city_steps(f,60)
	check(f.me.energy>40.0 and f.me.guard,"City: holding the shield charges energy")
	f.want.charge = false

	# --- guns
	f = _city_alone(4)
	for z in range(1,16):
		for x in range(4,16):
			for y in range(3,20): f.world.put(x,y,z,0)
	var foe = f.men[1]
	foe.pos = Vector3(10.5,3,4)
	f.me.pos = Vector3(10,3,13)
	_city_steps(f,2)
	f.want.aim = true
	var to: Vector3 = foe.pos+Vector3(0,1.62,0)-f.camera()
	f.want.yaw = atan2(-to.x,-to.z)
	f.want.pitch = atan2(to.y,Vector2(to.x,to.z).length())
	to = foe.pos+Vector3(0,1.62,0)-f.camera()
	f.want.yaw = atan2(-to.x,-to.z)
	f.want.pitch = atan2(to.y,Vector2(to.x,to.z).length())
	f.want.fire = true
	f.events.clear()
	_city_steps(f,1)
	var heads: Array = f.events.filter(func(e): return e.kind=="hit" and e.head and e.man==1)
	check(heads.size()==1 and f.me.loaded[2]==29 and heads[0].much>25.0 and f.want.pitch>atan2(to.y,Vector2(to.x,to.z).length()),"City: the shot hits what the cross hair shows, the head counts double, the gun kicks up")
	foe.hp = 1e6
	_city_steps(f,200)
	check(f.me.loaded[2]<30 and f.me.reload>0.0 or f.me.spare[2]<60,"City: an empty magazine is changed from the spare rounds")
	var all_rounds: int = f.me.loaded[2]+f.me.spare[2]
	_city_steps(f,1200)
	check(f.me.loaded[2]==0 and f.me.spare[2]==0 and all_rounds<90,"City: rounds run out")
	f.want.fire = false
	f.me.has[4] = true
	f.want.gun = 4
	f.want.pitch = 0.0
	f.want.yaw = PI*0.5
	for y in range(3,9):
		for z in range(8,19): f.world.change(2,y,z,W.BRICK)
	_city_steps(f,2)
	f.want.fire = true
	_city_steps(f,2)
	f.want.fire = false
	_city_steps(f,40)
	check(f.broken>8 and f.material>40,"City: a rocket tears a hole and leaves material (%d)" % f.broken)

	# --- fists, energy
	f = _city_alone(4)
	for z in range(1,24):
		for x in range(1,24):
			for y in range(3,20): f.world.put(x,y,z,0)
	foe = f.men[1]
	foe.pos = Vector3(10,3,8.4)
	foe.hp = 500.0
	f.want.gun = 0
	for y in range(3,7):
		for x in range(5,16): f.world.change(x,y,4,W.WOOD)
	f.want.fire = true
	_city_steps(f,28)
	f.want.fire = false
	_city_steps(f,40)
	check(f.best_combo>=3 and foe.hp<430.0 and foe.pos.z<6.5 and f.broken>0,"City: three blows in a row, the last one throws the enemy through the wall (combo %d, wall %d)" % [f.best_combo,f.broken])
	foe.pos = Vector3(10,3,8.4)
	foe.vel = Vector3.ZERO
	foe.guard = true
	var before: float = foe.hp
	f.harm(foe,40.0,0,false,foe.pos)
	check(is_equal_approx(before-foe.hp,10.0),"City: a block takes three quarters of the damage")
	foe.guard = false
	f.me.energy = 100.0
	before = foe.hp
	f.want.pitch = 0.0
	var began: bool = f.start_beam(f.me)
	check(began and not f.start_beam(f.me) and f.me.energy<60.0,"City: the beam costs energy and does not start twice")
	_city_steps(f,70)
	check(foe.hp<before-40.0 and f.me.beam==0.0,"City: the beam burns what stands in it (%d)" % int(before-foe.hp))
	f.me.energy = 100.0
	f.want.power = true
	_city_steps(f,2)
	var strong: bool = f.me.power>0.0
	_city_steps(f,ceili(City.POWER_TIME/0.025)+4)
	check(strong and f.me.power<=0.0 and f.me.energy<5.0,"City: the strong form lasts a while and empties the energy")

	# --- building
	f.material = 12
	f.me.pos = Vector3(10,3,16)
	f.want.yaw = 0.0
	_city_steps(f,4)
	var plan: Array = f.plan(City.WALL)
	var could: bool = f.can_build(City.WALL)
	f.want.build = City.WALL
	f.want.fire = true
	_city_steps(f,2)
	f.want.fire = false
	check(could and plan.size()==9 and f.material==3 and f.world.kind(plan[0].x,plan[0].y,plan[0].z)==W.BUILT,"City: a wall of nine blocks costs nine material")
	f.want.yaw = PI
	check(not f.can_build(City.RAMP),"City: without material nothing is built")
	f.material = 40
	f.want.build = City.RAMP
	f.want.fire = true
	_city_steps(f,10)
	f.want.fire = false
	f.want.build = -1
	f.want.move = Vector2(0,1)
	_city_steps(f,24)
	check(f.me.pos.y>4.9,"City: you walk up a ramp you built (%.1f)" % f.me.pos.y)
	f.want.move = Vector2.ZERO

	# --- cars
	f = _city_alone(4)
	for z in range(1,60):
		for x in range(1,20):
			for y in range(3,20): f.world.put(x,y,z,0)
			f.world.put(x,2,z,W.ROAD)
	f.cars = [City.Car.new()] as Array[City.Car]
	f.cars[0].pos = Vector3(10,3,40)
	f.me.pos = Vector3(12,3,40)
	for y in range(3,6):
		for x in range(7,14): f.world.change(x,y,14,W.WOOD)
	foe = f.men[1]
	foe.pos = Vector3(10,3,24)
	foe.hp = 500.0
	f.want.use = true
	f.want.move = Vector2(0,1)
	_city_steps(f,90)
	check(f.me.car==0 and f.cars[0].pos.z<24.0 and foe.hp<440.0,"City: you drive a car, and it runs an enemy over (%.0f, %d hp)" % [f.cars[0].pos.z,int(foe.hp)])
	_city_steps(f,50)
	check(f.broken>2,"City: a car at speed breaks through a wooden wall (%d)" % f.broken)
	f.want.move = Vector2.ZERO
	f.want.use = true
	_city_steps(f,3)
	check(f.me.car==-1 and f.cars[0].driver==-1 and f.world.room_for(f.me.pos,0.3,1.78),"City: you get out next to the car (%d, %s, %s)" % [f.me.car,f.me.pos,f.cars[0].pos])

	# --- zone, chests, the end, rewards
	f = _city_alone(4)
	f.me.hp = 50.0
	f.chests = [{"p":f.me.pos,"open":false}]
	_city_steps(f,2)
	check(f.chests[0].open and f.me.hp>90.0 and f.me.armor>0.0 and (f.me.has[1] or f.me.has[3] or f.me.has[4]),"City: a chest gives a gun, rounds, repair and armour, once")
	f.zone_at = Vector3(100,0,100)
	f.zone_r = 20.0
	f.me.armor = 100.0
	before = f.me.hp
	_city_steps(f,40)
	check(is_equal_approx(before-f.me.hp,1.0) and f.me.armor==100.0,"City: outside the zone you lose health, armour does not help")
	var state: Dictionary = game.Store.defaults()
	check(f.settle(state).is_empty() and state.city.games==0,"City: no reward while the match runs")
	f.harm(f.men[1],1e6,0,false,f.men[1].pos)
	_city_steps(f,1)
	check(f.won and f.place==1 and not f.running and f.me.kills==1,"City: the last one standing wins")
	var got: Dictionary = f.settle(state)
	check(int(got.coins)>2500 and int(state.coins)==int(got.coins) and state.city.wins==1 and state.city.place==1 and f.settle(state).is_empty() and state.city.games==1,"City: the reward is paid once (%d)" % int(got.coins))
	f = _city_alone(4)
	for man in f.men.slice(1,5): man.alive = true
	f.harm(f.me,1e6,2,false,f.me.pos)
	_city_steps(f,1)
	check(not f.won and f.place==5 and f.men[2].kills==1,"City: who falls gets the place that is left (%d)" % f.place)
	check(City.clean({"wins":"x","kills":NAN,"place":-4,"games":7.0,"other":1})=={"games":7,"wins":0,"kills":0,"broken":0,"place":0,"level":1,"mode":0,"team_wins":0,"duel_wins":0} and City.clean(null).games==0,"City: a broken entry in the save becomes a clean one")
	# Whole matches run to their end, with computer fighters that move and hit each other.
	for number in [11,12]:
		f = City.new()
		f.start(number)
		f.me.pos = Vector3(3,3,3)
		var places: Array = f.men.map(func(m): return m.pos)
		_city_steps(f,240)
		var moved := 0
		for i in range(1,f.men.size()): moved += int(f.men[i].pos.distance_to(places[i])>2.0)
		while f.running and f.elapsed<330.0:
			f.events.clear()
			f.tick(0.05)
		check(moved>=9 and not f.running and f.elapsed<300.0,"City: match %d comes to an end (%d of 14 moved, %d s, place %d)" % [number,moved,int(f.elapsed),f.place])

	# Traffic: drives by itself on the road, can be taken, cars hit each other.
	f = City.new()
	f.start(42)
	for man in f.men:
		man.hp = 1e9
		man.pos = Vector3(3,3,3)
	var driving: Array = f.cars.filter(func(c): return c.auto)
	var starts: Array = driving.map(func(c): return c.pos)
	var way_long := 0.0
	var off_road := 0
	for i in 600:
		f.events.clear()
		f._drive(0.05)
		for k in driving.size():
			way_long += driving[k].pos.distance_to(starts[k])
			starts[k] = driving[k].pos
			if driving[k].auto and not f.world.kind(floori(driving[k].pos.x),2,floori(driving[k].pos.z)) in [1,2,3,4,5]: off_road += 1
	check(driving.size()>=5 and way_long>400.0 and off_road==0,"City: the traffic drives by itself and stays on the road (%d cars, %d m, %d steps beside it)" % [driving.size(),int(way_long),off_road])
	var taxi = driving[0]
	taxi.speed = 0.0
	f.me.pos = taxi.pos+Vector3(1.5,0,0)
	for c in f.cars:
		if c!=taxi: c.pos = Vector3(120,3,3)
	f._enter_or_leave()
	check(f.me.car==f.cars.find(taxi) and not taxi.auto and taxi.driver==0,"City: a car of the traffic can be taken")
	taxi.pos = Vector3(41,3,100)
	taxi.yaw = 0.0
	var hit_one = f.cars[0] if f.cars[0]!=taxi else f.cars[1]
	hit_one.auto = false
	hit_one.speed = 0.0
	hit_one.pos = Vector3(41,3,90)
	hit_one.yaw = 0.0
	f.want.move = Vector2(0,1)
	var hp_was: float = hit_one.hp
	for i in 60: f._drive(0.05)
	check(hit_one.hp<hp_was and hit_one.pos.z<89.0 and taxi.pos.z-hit_one.pos.z>3.4,"City: a car pushes the other one away and never drives through it (%.1f m apart)" % (taxi.pos.z-hit_one.pos.z))
	# A fair start: nobody next to you, and nobody attacks you in the first seconds.
	var closest := INF
	var least := INF
	for number in 8:
		f = City.new()
		f.start(number*11+27)
		for man in f.men.slice(1): closest = minf(closest,man.pos.distance_to(f.me.pos))
		while f.elapsed<5.5: f.tick(0.05)
		least = minf(least,f.me.hp)
	check(closest>18.0 and least>55.0,"City: a fair start (nearest %.0f m, at least %d health after 5 s)" % [closest,int(least)])
	# The other modes.
	f = City.new()
	f.mode = City.TEAM
	f.start(8)
	check(f.men.size()==10 and f.men.filter(func(m): return m.team==0).size()==5 and f.men[1].pos.distance_to(f.men[6].pos)>60.0,"City team: five against five, each at its own end")
	f.harm(f.men[1],50.0,0,false,Vector3.ZERO)
	f.harm(f.men[6],1e6,0,false,Vector3.ZERO)
	check(f.men[1].hp==100.0 and not f.men[6].alive and f.points==[1,0],"City team: friends take no damage, a knockout counts")
	f.men[6].pos = Vector3(70,3,70)
	for i in 65: f._mode_step(0.05)
	check(f.men[6].alive and f.men[6].hp==100.0 and f.men[6].pos.z<20.0,"City team: who is out returns at the own end")
	while f.running and f.elapsed<260.0:
		f.events.clear()
		f.tick(0.05)
	check(not f.running and f.points[0]+f.points[1]>10,"City team: a match ends (%s after %d s)" % [f.points,int(f.elapsed)])
	f = City.new()
	f.mode = City.DUEL
	f.start(8)
	check(f.men.size()==2 and f.me.hp==160.0 and f.men[1].pos.distance_to(f.me.pos)>12.0,"City duel: one opponent, both with the same health")
	f.harm(f.men[1],1e6,0,false,Vector3.ZERO)
	for i in 60: f.tick(0.05)
	check(f.points==[1,0] and f.duel_round==2 and f.men[1].alive and f.running,"City duel: the next round starts")
	f.harm(f.men[1],1e6,0,false,Vector3.ZERO)
	for i in 60: f.tick(0.05)
	var duel_state: Dictionary = game.data.duplicate(true)
	var duel_wins := int(duel_state.city.duel_wins)
	check(not f.running and f.won and not f.settle(duel_state).is_empty() and int(duel_state.city.duel_wins)==duel_wins+1 and int(duel_state.city.wins)==int(game.data.city.wins),"City duel: two rounds win, and only the duels count it")
	var lost := 0
	for number in 3:
		f = City.new()
		f.mode = City.DUEL
		f.start(number+3)
		while f.running and f.elapsed<200.0:
			f.events.clear()
			f.tick(0.05)
		lost += int(not f.running and not f.won)
	check(lost==3,"City duel: the opponent attacks, who stands still loses (%d of 3)" % lost)
	f = City.new()
	f.mode = City.FREE
	f.start(8)
	f.harm(f.me,1e6,-1,false,Vector3.ZERO)
	for i in 100: f.tick(0.05)
	check(f.men.size()==1 and f.running and f.me.alive and f.material==999 and f.me.has[4] and f.settle(game.data.duplicate(true)).is_empty(),"City free building: no enemies, no end, no reward")
	# Levels and daytime.
	var hits: Array = []
	var pays: Array = []
	for step in 3:
		f = City.new()
		f.level = step
		f.start(5)
		f.harm(f.me,40.0,1,false,Vector3.ZERO)
		hits.append(100.0-f.me.hp)
		f.me.kills = 5
		f.place = 3
		pays.append(f.reward().coins)
	check(hits[0]<hits[1] and hits[1]<hits[2] and pays[0]<pays[1] and pays[1]<pays[2],"City: a harder level hits harder and pays more (%s, %s)" % [hits,pays])
	check(City.clean({"level":9}).level==2 and City.clean({}).level==1,"City: the level in the save stays between easy and hard")
	var seen_hours := {}
	for number in 40: seen_hours[City.hour_of(number)] = true
	check(seen_hours.size()==3,"City: day, evening and night all appear")

	# --- the screen
	game.data.look_speed = 1
	game.city_button.pressed.emit()
	var v = game.city_view
	check(v.visible and not game.menu_layer.visible and v.sheet.visible and v.play_button.text in ["PLAY","SPIELEN"],"City: opens from the menu with one page: what it is, how it is steered, play")
	var texts: Array = []
	for i in 4:
		v.mode_buttons[i].pressed.emit()
		texts.append(v.column.get_child(2).text)
	check(v.fight.mode==City.FREE and v.level_button.disabled and texts.size()==4 and texts[0]!=texts[1] and texts[1]!=texts[2] and texts[2]!=texts[3],"City: four modes on the first page, each explained")
	# Sideways and back: the menu must get its old measure while the window is still sideways.
	var phone: Window = game.get_window()
	var upright_size := phone.size
	var upright_measure := phone.content_scale_size
	var had_touch: bool = v.touch
	v.touch = true
	phone.size = Vector2i(1800,900)
	v._turn(true)
	await process_frame
	await process_frame
	var across: Vector2i = phone.content_scale_size
	# The test game keeps its size, so the view is told here that the window changed.
	phone.size_changed.connect(v._fit)
	v.leave()
	await process_frame
	phone.size_changed.disconnect(v._fit)
	check(across==Vector2i(upright_measure.y,upright_measure.x) and phone.content_scale_size==upright_measure,"City: sideways inside, the menu keeps its size afterwards (%s, %s)" % [across,phone.content_scale_size])
	phone.size = upright_size
	game.city_button.pressed.emit()
	v.touch = had_touch
	await process_frame
	v._show_page(v.Page.LOADING)
	v._lay_out_again()
	check(v.page==v.Page.LOADING,"City: turning the phone does not throw a starting match back")
	v._show_page(v.Page.START)
	v._show_page(v.Page.HELP)
	v.back_step()
	check(v.page==v.Page.START and v.visible,"City: the back key leaves the controls for the first page")
	v.mode_buttons[0].pressed.emit()
	v.level_button.pressed.emit()
	check(v.fight.level==2 and "1" in v.level_button.text,"City: the level is chosen on the first page")
	v.tested_seed = 4
	v.start_match()
	var waited := 0
	while v.page!=v.Page.FIGHT and waited<900:
		waited += 1
		await process_frame
	check(v.page==v.Page.FIGHT and v.picture.blocks.pieces.size()>80,"City: the pieces of the city are built (%d after %d frames)" % [v.picture.blocks.pieces.size(),waited])
	v.touch = true
	var yaw: float = v.fight.want.yaw
	v._down(0,Vector2(90,v.size.y-150))
	v._drag(0,Vector2(90,v.size.y-230))
	v._down(1,Vector2(v.size.x*0.7,v.size.y*0.45))
	for i in 4: await process_frame
	check(v.stick.y<-0.9 and v.fight.want.move.y>0.9 and v.fight.want.yaw==yaw,"City: the left thumb walks and does not turn the view")
	v._drag(1,Vector2(v.size.x*0.7+40,v.size.y*0.45))
	check(v.fight.want.yaw<yaw and v.stick.y<-0.9,"City: the right thumb turns the view while the left one walks")
	yaw = v.fight.want.yaw
	v._up(1)
	var where: Vector2 = v.buttons().fire[0]
	v._down(1,where)
	v._drag(1,where+Vector2(-30,0))
	await process_frame
	check(v.fight.want.fire and v.fight.want.yaw>yaw-0.2 and v.fight.want.yaw!=yaw,"City: the thumb on the fire button aims at the same time")
	v._up(1)
	v._up(0)
	await process_frame
	check(not v.fight.want.fire and v.fight.want.move==Vector2.ZERO,"City: lifted fingers stop everything")
	# No button covers another one, and all are on the screen, however big it is.
	var old_size: Vector2 = v.size
	var clear := true
	for screen in [Vector2(640,1138),Vector2(640,1400),Vector2(1600,740),Vector2(1200,900)]:
		v.size = screen
		for state_now in 3:
			v.fight.me.flying = state_now==1
			v.fight.me.energy = 100.0
			v.fight.me.loaded[2] = 3
			v.build = 0 if state_now==2 else -1
			var list: Dictionary = v.buttons()
			for a in list:
				var spot: Vector2 = list[a][0]
				if not Rect2(Vector2.ZERO,screen).grow(-list[a][1]).has_point(spot): clear = false
				for b in list:
					if a<b and spot.distance_to(list[b][0])<list[a][1]+list[b][1]: clear = false
				for slot in v.slots():
					if slot.grow(list[a][1]).has_point(spot): clear = false
	v.size = old_size
	v.build = -1
	v.fight.me.flying = false
	check(clear,"City: the buttons never cover each other")
	v.act("build")
	v.act("slot1")
	var picked: bool = v.build==1
	v.act("build")
	check(picked and v.build==-1,"City: the build button changes the row to walls and ramps and back")
	v.back_step()
	check(v.page==v.Page.PAUSE and v.sheet.visible,"City: the back key pauses")
	var stands: float = v.fight.elapsed
	for i in 3: await process_frame
	check(v.fight.elapsed==stands,"City: nothing moves in the pause")
	v.resume()
	var coins := int(game.data.coins)
	for man in v.fight.men.slice(1): man.alive = false
	for i in 3: await process_frame
	check(v.page==v.Page.END and v.reward_line!="" and int(game.data.coins)>coins and int(game.data.city.wins)>=1 and int(game.data.city.level)==2,"City: the end shows the reward, and it is stored")
	v.back_step()
	check(not v.visible and v.picture==null and game.menu_layer.visible,"City: closing goes back to the menu and frees the picture")
	game.city_button.pressed.emit()
	v.no_3d.emit()
	check(not v.visible and game.menu_layer.visible and game.no_3d_dialog.visible,"City: a device without 3D goes back to the menu and says so")
	game.no_3d_dialog.hide()
