extends "res://game/meta_ui.gd"
# Layer 5/6: game modes (World Eater, Rush, workshop, settlement).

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
	eater_view.tips_changed.connect(_store_tips)
	eater_view.closed.connect(eater_view.set_mode_3d.bind(false))
	eater_view.no_3d.connect(_without_3d)
	eater_view.look_speed_changed.connect(func(step: int) -> void:
		data.look_speed = step
		dirty = true)
	eater_view.classic_td_requested.connect(_open_tower_defense_from_eater)
	eater_view.hide()


# ---------- online ----------
func _build_online() -> void:
	online_client = OnlineClient.new()
	add_child(online_client)
	online_client.setup(BuildInfo.online_url())
	online_client.session_changed.connect(_online_session_changed)
	online_client.state_changed.connect(_refresh_menu_summary)
	online_client.state_changed.connect(_send_look)
	online_view = OnlineView.new()
	online_view.client = online_client
	billing = Billing.new()
	add_child(billing)
	billing.setup(online_client)
	online_view.billing = billing
	add_child(online_view)
	online_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	online_view.closed.connect(_show_menu)
	online_view.sound.connect(_play_impact)
	online_view.save_provider = _cloud_save_data
	online_view.save_applier = _apply_cloud_save
	online_view.wallet_provider = func() -> Dictionary: return {"coins":int(data.coins),"crystals":int(data.hero.crystals),"pass_tier":Pass.unlocked(data.destroyer_pass)}
	online_view.gift_requested.connect(_claim_gift)
	online_view.pay_requested.connect(_pay_offer)
	online_view.wear_requested.connect(_wear_bought)
	online_view.boss_requested.connect(func() -> void:
		_open_eater()
		eater_view._pick_mode(12))
	online_view.hide()
	online_client.refresh()
	# A gift whose answer got lost (no signal, app closed) is asked for again.
	if online_client.signed_in():
		for id in data.online.pending.duplicate():
			_claim_gift(int(id))


func _cloud_save_data() -> Dictionary:
	return {}


func _apply_cloud_save(_raw: Dictionary) -> bool:
	return false


# Purchased looks changed (sign-in, sign-out, purchase, refund): show them, or take them off.
func _online_session_changed() -> void:
	if Cosmetics.undress(data):
		Store.save_state(data)
	_apply_looks()
	_refresh_menu_summary()


# Other players see the worn look (friends, lobby, duel, arena, rankings). Sent only when it changed.
func _send_look() -> void:
	if not online_client.signed_in() or online_client.me.is_empty():
		return
	var look := {}
	for kind in ["mech","beam","aura"]:
		look[kind] = Cosmetics.worn(data,kind)
	if look!=online_client.sent_look:
		online_client.sent_look = look
		online_client.send("/look",look,Callable(),true)


func _claim_gift(id: int) -> void:
	if id not in data.online.pending:
		data.online.pending.append(id)
		Store.save_state(data)
	online_client.send("/inbox/claim",{"id":id,"device":online_client.device},_gift_answer.bind(id))


func _gift_answer(code: int, answer: Dictionary, id: int) -> void:
	var reward: Dictionary = answer.reward if answer.get("reward") is Dictionary else {}
	if code==200:
		var previous: Dictionary = data.duplicate(true)
		Store.add_gift(data,id,reward)
		if not Store.save_state(data):
			data = previous
			return
		dirty = false
		online_client.refresh()
		_refresh()
	elif code in [409,410]:
		# Refused for good (expired, collected on another device): stop asking. Anything else (no
		# signal, signed in with another account) stays on the list and is asked for again later.
		data.online.pending.erase(id)
		Store.save_state(data)
	online_view.gift_done(code,answer,not reward.get("items",[]).is_empty() or int(reward.get("coins",0))+int(reward.get("crystals",0))+int(reward.get("scrap",0))>0)


# Offers for coins or crystals: the server notes the order, then the game takes the price.
func _pay_offer(offer: Dictionary) -> void:
	var price := int(offer.price) if offer.pay!="free" else 0
	if (offer.pay=="coins" and int(data.coins)<price) or (offer.pay=="crystals" and int(data.hero.crystals)<price):
		return
	online_client.send("/shop/claim",{"product":offer.id,"price":int(offer.price)},func(code: int, answer: Dictionary) -> void:
		if code!=200:
			online_view.gift_done(code,answer,false)
			return
		if offer.pay=="coins":
			data.coins = maxi(0,int(data.coins)-price)
		elif offer.pay=="crystals":
			data.hero.crystals = maxi(0,int(data.hero.crystals)-price)
		_play_impact("purchase")
		_claim_gift(int(answer.gift)))


# After a run was saved: tell the rankings. The server only keeps better values.
func _report_eater_online(run: RefCounted) -> void:
	if not online_client.signed_in():
		return
	if run.weekly_boss:
		online_client.report_boss(run.world_boss_points())
	elif run.endless_daily:
		online_client.report_score("endless_day",int(data.eater_daily_best))
	elif not run.endless:
		online_client.report_score("score_week",int(run.score))


# "Wear it" on an offer that is owned: puts on every part, one per kind.
func _wear_bought(items: Array) -> void:
	var worn := {}
	_change_looks(func() -> bool:
		for id in items:
			if Cosmetics.ITEMS.has(id) and not worn.has(Cosmetics.ITEMS[id].kind) and Cosmetics.equip(data,id):
				worn[Cosmetics.ITEMS[id].kind] = true
		return not worn.is_empty(),"purchase")
	if not worn.is_empty():
		online_view._tell("Done. Your mech wears it now.","Fertig. Dein Mech trägt es jetzt.")
		_send_look()


# offer: scrolls to this one.
func _open_online_shop(offer: String = "") -> void:
	online_view.shop_page.wanted = offer
	if is_instance_valid(shop_dialog):
		shop_dialog.hide()
	online_view.current_page = OnlineView.SHOP
	_open_online()


func _open_online() -> void:
	if started_once:
		_save()
	playing=false
	menu_layer.hide()
	root_column.hide()
	online_view.arena_field.calm = not bool(data.effects)
	online_view.effects_on = bool(data.effects)
	online_view.open(String(data.language))
	_send_look()


# The block city: fists, guns, energy, cars and building against computer fighters.
var city_view
func _open_city() -> void:
	if not is_instance_valid(city_view):
		city_view = CityView.new()
		add_child(city_view)
		city_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		city_view.closed.connect(_show_menu)
		city_view.round_ended.connect(_settle_city)
		city_view.no_3d.connect(func() -> void:
			city_view.leave()
			_tell_no_3d())
		city_view.look_speed_changed.connect(func(step: int) -> void:
			data.look_speed = step
			dirty = true)
	if started_once:
		_save()
	playing = false
	menu_layer.hide()
	root_column.hide()
	city_view.german = String(data.language)=="de"
	city_view.sfx.enabled = sound_enabled
	city_view.haptics = bool(data.get("vibration",true))
	city_view.calm = not bool(data.effects)
	city_view.stats = data.get("city",{})
	city_view.set_look_speed(int(data.get("look_speed",1)))
	city_view.open()


func _settle_city() -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward: Dictionary = city_view.fight.settle(data)
	if reward.is_empty():
		return
	if not Store.save_state(data):
		data = previous
		city_view.report({},data.get("city",{}),tr("Save failed. No reward granted."))
		return
	dirty = false
	city_view.report(reward,data.city)
	_refresh()


# The 3D arena: a mode of its own with the rules, stages and rewards of World Eater.
func _open_arena_3d() -> void:
	eater_view.set_mode_3d(true)
	_open_eater()


# Some graphics drivers draw nothing in 3D: back to the menu, and say why.
var no_3d_dialog: AcceptDialog
func _without_3d() -> void:
	if not eater_view.visible:
		return
	eater_view.run.cancel()
	eater_view._leave()
	_tell_no_3d()


func _tell_no_3d() -> void:
	if not is_instance_valid(no_3d_dialog):
		no_3d_dialog = AcceptDialog.new()
		no_3d_dialog.title = "3D"
		no_3d_dialog.ok_button_text = "Close"
		add_child(no_3d_dialog)
		_style_dialog(no_3d_dialog)
		no_3d_dialog.add_child(_label(tr("This device cannot draw the 3D modes. All other modes work as usual."),22))
	_popup(no_3d_dialog,Vector2i(560,300))


func _open_eater() -> void:
	if started_once:
		_save()
	playing = false
	menu_layer.hide()
	root_column.hide()
	eater_view.sound_on = sound_enabled
	eater_view.haptics = bool(data.get("vibration",true))
	eater_view.expedition_best = int(data.eater_expedition_best)
	eater_view.set_arena_levels(data.get("arena_levels",{}))
	eater_view.expedition_wins = int(data.eater_expedition_wins)
	eater_view.grand_best = int(data.eater_grand_best)
	eater_view.grand_wins = int(data.eater_grand_wins)
	eater_view.hunt_best = int(data.eater_hunt_best)
	eater_view.hero_state = data.hero
	eater_view.tips_seen = int(data.get("tips_seen",0))
	eater_view.hunt_wins = int(data.eater_hunt_wins)
	eater_view.dungeon_best = int(data.eater_dungeon_best)
	eater_view.dungeon_wins = int(data.eater_dungeon_wins)
	eater_view.dungeon_floors = int(data.eater_dungeon_floors)
	eater_view.weekly_state = data.weekly_boss.duplicate()
	eater_view.progress = data
	eater_view.survival_best = int(data.survival_best)
	eater_view.survival_wins = int(data.survival_wins)
	eater_view.survival_boss_best = int(data.survival_boss_best)
	eater_view.defense_best = int(data.get("defense_best",0))
	eater_view.defense_wins = int(data.get("defense_wins",0))
	eater_view.defense_wave_best = int(data.get("defense_wave_best",0))
	eater_view.defense_endless_best = int(data.get("defense_endless_best",0))
	eater_view.endless_best = int(data.eater_endless_best)
	eater_view.endless_score = int(data.eater_endless_score)
	eater_view.daily_best = int(data.eater_daily_best)
	eater_view.daily_score = int(data.eater_daily_score)
	eater_view.daily_day = int(data.eater_daily_day)
	eater_view.set_career(data.eater_career)
	eater_view.workshop_levels = data.eater_workshop.duplicate()
	_apply_looks()
	eater_view.set_look_speed(int(data.get("look_speed",1)))
	eater_view.enter(int(data.eater_best),int(data.eater_wins),not data.effects,String(data.language))


# What a settled run adds to the event of the week (real run numbers only).
static func _event_summary(r, mode: int) -> Dictionary:
	var bosses: int = int(r.survival_bosses) if r.survival else int(r.expedition_clears) if r.expedition else (0 if r.defense else int(r.won))
	return {"mode":mode,"destroyed":int(r.destroyed),"kills":int(r.kills),"bosses":bosses,"elites":int(r.elite_kills)}

# What only the daily missions count (core/daily_missions.gd).
static func _daily_summary(r, reward: Dictionary) -> Dictionary:
	return {"enemies":int(r.kills),"chain":int(r.best_chain),"elites":int(r.elite_kills),"vaults":int(r.vault_opened),"stars":int(reward.get("stage",{}).get("stars",0))}

func _settle_eater() -> void:
	var previous: Dictionary = data.duplicate(true)
	var open_before := Unlocks.open_ids(data)
	var looks_before := Cosmetics.owned_ids(data)
	var xp_before := int(data.hero.xp)
	var reward: Dictionary = eater_view.run.settle(data)
	if reward.is_empty():
		return
	var eater_stages: int = maxi(int(eater_view.run.expedition_clears),1 if eater_view.run.won else 0)
	Store.daily_sync(data,_day())
	var done_before := range(3).map(func(i: int) -> bool: return Store.daily_done(data,i))
	Store.record_eater_missions(data,_day(),int(reward.destroyed),bool(eater_view.run.won and not eater_view.run.survival),eater_stages,int(eater_view.run.overdrives_used),_daily_summary(eater_view.run,reward))
	if eater_view.run.won and (eater_view.run.boss_hunt or eater_view.run.dungeon):
		Store.weekly_record(data,5,_day())
	# Live event of the online edition: more coins for signed-in players.
	var event_coins := int(int(reward.coins)*online_client.coin_bonus()/100.0)
	data.coins = mini(Store.MAX_COINS,int(data.coins)+event_coins)
	var top_place := Store.record_top_run(data,eater_view.region_picker.selected,int(eater_view.run.score),_day())
	var event_gain := WeeklyEvent.record(data,_day(),_event_summary(eater_view.run,eater_view.region_picker.selected))
	var worn_skin := Cosmetics.worn(data,"mech")
	var turned_shiny: bool = eater_view.run.won and Cosmetics.record_win(data)
	if not Store.save_state(data):
		data = previous
		eater_view.report(tr("Save failed. No reward granted."),int(data.eater_best),int(data.eater_wins))
		return
	dirty = false
	_report_eater_online(eater_view.run)
	var message := "+%d coins • +%d XP" % [reward.coins,reward.xp]
	if data.language == "de":
		message = "+%d Münzen • +%d EP" % [reward.coins,reward.xp]
	if reward.chest:
		message += (" • +%d Truhen" if data.language == "de" else " • +%d chests") % (2 if reward.bonus_chest else 1)
	if event_coins>0:
		message += "\n" + tr("Live event: +%d coins") % event_coins
	if int(reward.crystals)>0 or int(reward.scrap)>0:
		message += "\n" + tr("+%d crystals • +%d scrap") % [reward.crystals,reward.scrap]
	var unlocked_names: Array[String] = []
	# New modes are shown as picture cards on the result card; only menu areas stay a text line.
	var new_modes: Array[int] = []
	for id in Unlocks.open_ids(data):
		if not open_before.has(id):
			if id.begins_with("mode:"):
				new_modes.append(int(id.get_slice(":",1)))
			else:
				unlocked_names.append(tr(Unlocks.display_name(id)))
	reward["new_modes"] = new_modes
	if not new_modes.is_empty():
		_play_impact("unlock")
	if not unlocked_names.is_empty():
		# Keep the result card compact: several modes can open with one win.
		var shown_names := unlocked_names.slice(0,3)
		var new_line := ", ".join(shown_names)
		if unlocked_names.size()>3:
			new_line += " " + tr("+%d more") % (unlocked_names.size()-3)
		message += "\n" + tr("NEW: %s") % new_line
	for look in Cosmetics.owned_ids(data):
		if not looks_before.has(look):
			message += "\n" + tr("New look: %s") % _look_title(look)
	var risen: Array = reward.get("trophies",{}).get("risen",[])
	if risen.size()==1:
		message += "\n" + tr("Trophy %s: level %d") % [tr(String(Trophies.ENTRIES[risen[0].id].name)),int(risen[0].level)]
	elif risen.size()>1:
		var steps := 0
		for entry in risen:
			steps += int(entry.steps)
		message += "\n" + tr("%d trophies gained a level: +%s %% damage") % [risen.size(),_tenths(100.0*Trophies.DAMAGE_PER_LEVEL*steps)]
	if turned_shiny:
		message += "\n" + tr("SHINY: your skin %s sparkles from now on!") % tr(String(Cosmetics.ITEMS[worn_skin].name))
		_play_impact("unlock")
	reward["xp_before"] = xp_before
	reward["xp_after"] = int(data.hero.xp)
	if Hero.level(data.hero)>Hero.level({"xp":xp_before}):
		_play_impact("levelup")
	_apply_looks()
	var stage_info: Dictionary = reward.get("stage",{})
	if ArenaLevels.master(int(stage_info.get("opened",0)))==1:
		_play_impact("unlock")
	# The next stage stands on the green button anyway; only the way into the master stages needs words.
	if ArenaLevels.master(int(stage_info.get("opened",0)))==1:
		message += "\n" + tr("Master stages are open: two rules at once, more coins and boss cores.")
	if reward.has("weekly_tiers"):
		for tier in reward.weekly_tiers:
			message += "\n" + tr("Weekly boss reward %d/3 unlocked!") % (int(tier)+1)
	if not reward.unlocks.is_empty():
		var kit_names: Array = Career.KIT_NAMES_DE if data.language=="de" else Career.KIT_NAMES
		message += "\n"+("Freigeschaltet: " if data.language=="de" else "Unlocked: ")+", ".join(reward.unlocks.map(func(id) -> String: return String(kit_names[int(id)])))
	if Unlocks.feature_unlocked(data,"rewards"):
		var finished: Array[String] = []
		for i in range(3):
			if Store.daily_done(data,i) and not done_before[i]:
				finished.append(_daily_label(i))
		if finished.size()==1:
			message += "\n" + tr("Daily mission done: %s") % finished[0]
		elif finished.size()>1:
			message += "\n" + tr("%d daily missions done!") % finished.size()
	# Nice to know, so together in one line at the end: a small screen drops the last line first.
	# Medal coins are part of the coins above.
	var notes: Array[String] = []
	var medal_count: int = reward.medals.size()
	if medal_count>0:
		notes.append(tr("1 medal") if medal_count==1 else tr("%d medals") % medal_count)
	if event_gain>0:
		notes.append(tr("Event +%d") % event_gain)
	if top_place>0 and top_place<3 or top_place==0 and not eater_view.result_new_best:
		notes.append(tr("Place %d of your top runs") % (top_place+1))
	if not notes.is_empty():
		message += "\n" + " • ".join(notes)
	eater_view.expedition_best = int(data.eater_expedition_best)
	eater_view.set_arena_levels(data.get("arena_levels",{}))
	eater_view.expedition_wins = int(data.eater_expedition_wins)
	eater_view.grand_best = int(data.eater_grand_best)
	eater_view.grand_wins = int(data.eater_grand_wins)
	eater_view.hunt_best = int(data.eater_hunt_best)
	eater_view.hero_state = data.hero
	eater_view.tips_seen = int(data.get("tips_seen",0))
	eater_view.hunt_wins = int(data.eater_hunt_wins)
	eater_view.dungeon_best = int(data.eater_dungeon_best)
	eater_view.dungeon_wins = int(data.eater_dungeon_wins)
	eater_view.dungeon_floors = int(data.eater_dungeon_floors)
	eater_view.weekly_state = data.weekly_boss.duplicate()
	eater_view.progress = data
	eater_view.survival_best = int(data.survival_best)
	eater_view.survival_wins = int(data.survival_wins)
	eater_view.survival_boss_best = int(data.survival_boss_best)
	eater_view.defense_best = int(data.get("defense_best",0))
	eater_view.defense_wins = int(data.get("defense_wins",0))
	eater_view.defense_wave_best = int(data.get("defense_wave_best",0))
	eater_view.defense_endless_best = int(data.get("defense_endless_best",0))
	eater_view.endless_best = int(data.eater_endless_best)
	eater_view.endless_score = int(data.eater_endless_score)
	eater_view.daily_best = int(data.eater_daily_best)
	eater_view.daily_score = int(data.eater_daily_score)
	eater_view.daily_day = int(data.eater_daily_day)
	eater_view.set_career(data.eater_career)
	eater_view.report(message,int(data.eater_best),int(data.eater_wins),reward)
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
		workshop_dialog.ok_button_text = "Close"
		add_child(workshop_dialog)
		_style_dialog(workshop_dialog)
		workshop_rows = VBoxContainer.new()
		workshop_rows.add_theme_constant_override("separation",10)
		workshop_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation",10)
		workshop_dialog.add_child(column)
		workshop_wallet = VBoxContainer.new()
		column.add_child(workshop_wallet)
		var scroll := ScrollContainer.new()
		scroll.custom_minimum_size = Vector2(0,220)
		scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
		scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		column.add_child(scroll)
		scroll.add_child(workshop_rows)
	_refresh_workshop()
	_popup(workshop_dialog,Vector2i(640,1000))


func _refresh_workshop() -> void:
	for child in workshop_rows.get_children()+workshop_wallet.get_children():
		child.get_parent().remove_child(child)
		child.queue_free()
	var german: bool = data.language=="de"
	var master_open: bool = EaterRules.master_open(data.eater_workshop)
	var wallet := _chips({"show_zero":true,"coins":int(data.coins),"cores":int(data.hero.cores)} if master_open else {"show_zero":true,"coins":int(data.coins)},"",36,28,Color("#ffd37c"))
	wallet.alignment = FlowContainer.ALIGNMENT_CENTER
	workshop_wallet.add_child(wallet)
	# Once it is open the master core is the only thing left to buy here, so it comes first.
	if master_open:
		_add_master_core(true)
	var names: Array = EaterRules.WORKSHOP_NAMES_DE if german else EaterRules.WORKSHOP_NAMES
	for i in range(EaterRules.WORKSHOP_LINES):
		var level: int = int(data.eater_workshop[i])
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel",AtlasSkin.card(Color("#1a2640"),Color("#2c3d5f"),16))
		workshop_rows.add_child(row)
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation",10)
		row.add_child(line)
		var badge := _badge_picture(AtlasSkin.art(["gear_weapon","gear_thrusters","gear_reactor","gear_module","gear_shield"][i]),76)
		badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		line.add_child(badge)
		var info := VBoxContainer.new()
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(info)
		var title := _label(String(names[i]),20)
		title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		info.add_child(title)
		var bar := ProgressBar.new()
		bar.max_value = EaterRules.WORKSHOP_MAX
		bar.value = level
		bar.show_percentage = false
		bar.custom_minimum_size.y = 16
		bar.add_theme_stylebox_override("background",AtlasSkin.card(Color("#0e1524"),Color("#2c3d5f"),6))
		bar.add_theme_stylebox_override("fill",AtlasSkin.bar_fill("energy_fill",null))
		info.add_child(bar)
		var level_text := _label(("Stufe %d/%d" if german else "Level %d/%d") % [level,EaterRules.WORKSHOP_MAX],14)
		level_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		level_text.add_theme_color_override("font_color",Color("#ffd37c") if level>=EaterRules.WORKSHOP_MAX else Color("#9fb4cc"))
		info.add_child(level_text)
		var buy: Button
		if level>=EaterRules.WORKSHOP_MAX:
			buy = _button("MAX",func() -> void: pass)
			buy.disabled = true
		else:
			var cost: int = EaterRules.workshop_cost(level)
			buy = _button(_short_number(cost),_buy_workshop.bind(i))
			buy.disabled = int(data.coins)<cost
			Art.action(buy,MENU_SPEND)
			AtlasSkin.icon(buy,"loot_coins",34)
		buy.custom_minimum_size = Vector2(140,72)
		buy.size_flags_horizontal = Control.SIZE_SHRINK_END
		buy.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		line.add_child(buy)
	var bought := 0
	for part in data.eater_workshop:
		bought += int(part)
	if not master_open and bought*2>=EaterRules.WORKSHOP_LINES*EaterRules.WORKSHOP_MAX:
		_add_master_core(false)


# The long-term upgrade after all five lines: more damage and less damage taken per level.
func _add_master_core(open: bool) -> void:
	var level: int = int(data.eater_master)
	var cost: Dictionary = EaterRules.master_cost(level)
	var row := PanelContainer.new()
	row.set_meta("master_core",open)
	row.add_theme_stylebox_override("panel",AtlasSkin.card(Color("#2a2340") if open else Color("#1a2640"),Color("#e6bc69") if open else Color("#2c3d5f"),16))
	workshop_rows.add_child(row)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation",10)
	row.add_child(line)
	var badge := _badge_picture(AtlasSkin.art("icon_boss_core"),76)
	badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	line.add_child(badge)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	line.add_child(info)
	var title := _label(tr("Master core • +1.5% damage, hits hurt 1% less"),20)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	info.add_child(title)
	if not open:
		row.modulate = Color(1,1,1,0.6)
		var hint := _label(tr("Opens when all five lines are at level 10"),17)
		hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		info.add_child(hint)
		return
	var bar := ProgressBar.new()
	bar.max_value = EaterRules.MASTER_MAX
	bar.value = level
	bar.show_percentage = false
	bar.custom_minimum_size.y = 16
	bar.add_theme_stylebox_override("background",AtlasSkin.card(Color("#0e1524"),Color("#2c3d5f"),6))
	bar.add_theme_stylebox_override("fill",AtlasSkin.bar_fill("energy_fill",null))
	info.add_child(bar)
	var level_text := _label(tr("Level %d/%d") % [level,EaterRules.MASTER_MAX],17)
	level_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	level_text.add_theme_color_override("font_color",Color("#ffd37c"))
	info.add_child(level_text)
	var side := VBoxContainer.new()
	side.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	side.add_theme_constant_override("separation",6)
	line.add_child(side)
	var buy: Button
	if level>=EaterRules.MASTER_MAX:
		buy = _button("MAX",func() -> void: pass)
		buy.disabled = true
	else:
		# Both prices in sight; the one that is missing turns red.
		var short: bool = int(data.hero.cores)<int(cost.cores)
		var price := _chips({"cores":int(cost.cores)},"",30,20,Color("#ff9d7a") if short else Color("#f4f8ff"))
		price.alignment = FlowContainer.ALIGNMENT_CENTER
		side.add_child(price)
		buy = _button(_short_number(int(cost.coins)),_buy_master_core)
		buy.disabled = not EaterRules.master_ready(data)
		Art.action(buy,MENU_SPEND)
		AtlasSkin.icon(buy,"loot_coins",34)
	buy.custom_minimum_size = Vector2(140,72)
	buy.set_meta("master_buy",true)
	side.add_child(buy)


func _buy_master_core() -> void:
	var previous: Dictionary = data.duplicate(true)
	if not EaterRules.master_buy(data):
		return
	if not Store.save_state(data):
		data = previous
		return
	_play_impact("upgrade")
	eater_view.progress = data
	eater_view._refresh_workshop_button()
	eater_view._refresh_stage_power()
	_refresh_workshop()
	_refresh()


func _buy_workshop(id: int) -> void:
	var level: int = int(data.eater_workshop[id])
	if level>=EaterRules.WORKSHOP_MAX:
		return
	var cost: int = EaterRules.workshop_cost(level)
	if int(data.coins)<cost:
		return
	var previous: Dictionary = data.duplicate(true)
	data.coins = int(data.coins)-cost
	data.eater_workshop[id] = level+1
	if not Store.save_state(data):
		data = previous
		return
	_play_impact("upgrade")
	eater_view.workshop_levels = data.eater_workshop.duplicate()
	eater_view.progress = data
	eater_view._refresh_workshop_button()
	eater_view._refresh_stage_power()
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
	rush_view.sound_on = sound_enabled
	rush_view.haptics = bool(data.get("vibration",true))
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
	if bosses and not daily_challenge:
		online_client.report_score("boss_rush_week",int(rush_view.run.score))
	var message := tr("New record saved. Try again!")
	if daily_challenge:
		rush_view.challenge_claimed = int(data.daily_rush_day)==rush_view.run.daily_day and data.daily_rush_claimed
		if int(reward.coins)>0:
			message = tr("+%d coins • +250 XP • +2 chests • +3 crystals • +15 scrap • +50 pass XP") % int(reward.coins)
		elif rush_view.run.daily_day!=_day():
			message=tr("Daily challenge expired. Return to the menu for today's run.")
		elif rush_view.challenge_claimed:
			message=tr("Daily reward already earned. Practice or improve your record.")
	elif reward.coins>0:
		message=tr("+%d coins • +200 XP • +2 chests • +2 crystals • +10 scrap • +35 pass XP") % int(reward.coins) if bosses else tr("+%d coins • +100 XP • +1 chest • +18 pass XP") % int(reward.coins)
	rush_view.report(message,int(data[best_key]),int(data[wins_key]))
	_refresh()


func _store_tips(mask: int) -> void:
	data.tips_seen = mask
	dirty = true


func _build_tower_defense() -> void:
	td_view = TowerDefenseView.new()
	add_child(td_view)
	td_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	td_view.closed.connect(_close_tower_defense)
	td_view.round_ended.connect(_settle_tower_defense)
	td_view.hide()


func _open_tower_defense() -> void:
	if is_instance_valid(minigames_dialog):
		minigames_dialog.hide()
	td_return_playing = playing
	if started_once:
		_save()
	playing = false
	root_column.hide()
	menu_layer.hide()
	td_view.sound_on = sound_enabled
	td_view.haptics = bool(data.get("vibration",true))
	td_view.enter(data.get("tower_defense",{}),not data.effects,str(data.get("language","en"))=="de")


func _close_tower_defense() -> void:
	if td_return_playing:
		root_column.show()
		playing = true
		_refresh()
	else:
		menu_layer.show()
	menu_layer.scroll_vertical = 0
	_refresh()


func _settle_tower_defense() -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward: Dictionary = td_view.run.settle(data)
	if reward.is_empty():
		return
	if not Store.save_state(data):
		data = previous
		td_view.report({},data.get("tower_defense",{}),tr("Save failed. No reward granted."))
		return
	dirty = false
	if int(reward.get("coins",0))>0:
		_play_impact("claim")
	td_view.report(reward,data.tower_defense)
	_refresh()


func _open_tower_defense_from_eater() -> void:
	eater_view._leave()
	_open_tower_defense()
