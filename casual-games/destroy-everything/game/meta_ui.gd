extends "res://game/wardrobe_ui.gd"
# Layer 4/6: meta progression UI (hero, inventory, forge, shop, pass, rewards, career).

func _open_daily() -> void:
	if Store.daily_sync(data, _day()):
		dirty = true
		_save()
	_refresh_daily()
	daily_dialog.title = tr("Daily missions") + " • " + _new_in()
	_popup(daily_dialog, Vector2i(720,650))


const WEEKLY_ART := ["dumpster","icon_boss_emblem","overdrive_icon","rocket","player_mk3","colossus"]

func _daily_label(slot: int) -> String:
	var day := int(data.daily_day)
	return tr(String(Store.Daily.KINDS[Store.Daily.kind(day,slot)].label)) % Store.Daily.goal(day,slot)

func _refresh_daily() -> void:
	for child in daily_rows.get_children():
		daily_rows.remove_child(child)
		child.queue_free()
	for i in range(3):
		var reward: Dictionary = Store.daily_reward(data,i)
		reward["pass_xp"] = 40
		var goal: int = Store.Daily.goal(int(data.daily_day),i)
		daily_rows.add_child(_task_card(AtlasSkin.art(String(Store.Daily.KINDS[Store.Daily.kind(int(data.daily_day),i)].art)),_daily_label(i),int(data.daily_counts[i]),goal,reward,data.daily_claimed[i],Store.daily_done(data,i),_claim_daily.bind(i)))
	var grows := _label("New missions every day. The higher your best stage, the more coins.",17)
	grows.add_theme_color_override("font_color",Color("#b9c6e0"))
	daily_rows.add_child(grows)
	var weekly := _button("WEEKLY MISSIONS", _open_weekly)
	Art.action(weekly, MENU_NEUTRAL)
	AtlasSkin.icon(weekly,"chest_rare",40)
	daily_rows.add_child(weekly)
	var challenge := _button("DAILY RUSH",_open_daily_rush)
	Art.action(challenge,MENU_NEUTRAL)
	AtlasSkin.icon(challenge,"nav_missions",40)
	daily_rows.add_child(challenge)
	daily_rows.add_child(_page_art(AtlasSkin.art("kit_scout")))


func _open_weekly() -> void:
	daily_dialog.hide()
	if Store.weekly_sync(data, _day()):
		dirty = true
		_save()
	weekly_page = _first_ready_weekly_page()
	_refresh_weekly()
	weekly_dialog.title = tr("Weekly missions") + " • " + _new_in(true)
	_popup(weekly_dialog, Vector2i(720, 790))


# Open where something can be claimed, so the player never has to page through to find it.
func _first_ready_weekly_page() -> int:
	for i in range(Store.WEEKLY_GOALS.size()):
		if not data.weekly.claimed[i] and int(data.weekly.counts[i])>=Store.WEEKLY_GOALS[i]:
			return int(i/3)
	return 0


func _first_career_page() -> int:
	var values := Store.career_values(data)
	for id in range(Store.CAREER_GOALS.size()):
		if not Store.career_claimed(data,id) and values[id]>=Store.CAREER_GOALS[id]:
			return int(id/3)
	# Nothing to collect: the goal that is closest to done, if one is at least half done. Otherwise
	# the World Eater page.
	var best := 2
	var share := 0.5
	for id in range(Store.CAREER_GOALS.size()):
		var part := float(values[id])/float(Store.CAREER_GOALS[id])
		if not Store.career_claimed(data,id) and part>share:
			best = int(id/3)
			share = part
	return best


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
		var card := _task_card(AtlasSkin.art(WEEKLY_ART[i]),tr(WEEKLY_LABELS[i]),int(data.weekly.counts[i]),int(Store.WEEKLY_GOALS[i]),{"coins":Store.weekly_coins(data,i),"crystals":Store.WEEKLY_CRYSTALS[i],"chests":1,"xp":100,"pass_xp":100},claimed,ready,_claim_weekly.bind(i))
		weekly_rows.add_child(card)
		weekly_cards.append(card)
	weekly_summary.text = tr("%d / 6 rewards claimed") % claimed_count
	for child in weekly_bonus_box.get_children():
		weekly_bonus_box.remove_child(child)
		child.queue_free()
	var bonus := _chips({"coins":Store.weekly_bonus_coins(data),"crystals":5,"scrap":40,"chests":1,"xp":250,"pass_xp":150})
	bonus.alignment = FlowContainer.ALIGNMENT_CENTER
	weekly_bonus_box.add_child(bonus)
	weekly_bonus_button.text = tr("WEEKLY BONUS CLAIMED" if data.weekly.bonus_claimed else "CLAIM ALL-MODE BONUS")
	weekly_bonus_button.disabled = not Store.weekly_bonus_ready(data)
	Art.action(weekly_bonus_button,MENU_CLAIM)
	_apply_weekly_page()


func _apply_weekly_page() -> void:
	weekly_page = clampi(weekly_page,0,1)
	for i in range(weekly_cards.size()):
		weekly_cards[i].visible = int(i/3)==weekly_page
	weekly_page_label.text = tr("Play missions") if weekly_page==0 else tr("Mode victories")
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
	_play_impact("claim")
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
	_play_impact("claim")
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
	pass_progress.custom_minimum_size.y = 24
	pass_progress.add_theme_stylebox_override("background", Art.panel(Color("#192638"), Color("#58728a"), 5))
	pass_progress.add_theme_stylebox_override("fill", AtlasSkin.bar_fill("energy_fill",Art.panel(Color("#e7ad45"), Color("#ffe4a0"), 5)))
	content.add_child(pass_progress)
	content.add_child(_label("Earn pass XP by playing. Season 1 has no deadline.", 17))
	pass_claim_all = _button("CLAIM ALL FREE REWARDS",_claim_all_pass)
	Art.action(pass_claim_all,MENU_CLAIM)
	content.add_child(pass_claim_all)
	# The offline edition sells nothing, so it does not show what it cannot give.
	pass_premium_box = VBoxContainer.new()
	pass_premium_box.add_theme_constant_override("separation",6)
	pass_premium_box.visible = online_shown
	content.add_child(pass_premium_box)
	var page_nav := HBoxContainer.new()
	content.add_child(page_nav)
	pass_previous = _button("‹",_change_pass_page.bind(-1))
	pass_next = _button("›",_change_pass_page.bind(1))
	pass_page_label = _label("",22)
	pass_page_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for button in [pass_previous,pass_next]:
		button.custom_minimum_size = Vector2(80,54)
		Art.action(button,MENU_NEUTRAL)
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
	# Everything collected: straight to the rounds that go on after the last tier.
	var tier := Pass.unlocked(data.destroyer_pass)
	pass_page = _pass_pages()-1 if tier>=Pass.TIERS and Pass.claimable_count(data.destroyer_pass)==Pass.bonus_ready(data.destroyer_pass) else int(maxi(0,tier-1)/PASS_PAGE_SIZE)
	_refresh_pass()
	_popup(pass_dialog, Vector2i(900,850))


func _change_pass_page(delta: int) -> void:
	pass_page = clampi(pass_page+delta,0,_pass_pages()-1)
	_apply_pass_page()


# The tiers in pages, plus one page for the rounds after them.
func _pass_pages() -> int:
	return ceili(float(Pass.TIERS)/PASS_PAGE_SIZE)+1


func _apply_pass_page() -> void:
	var pages := _pass_pages()
	for i in range(pass_rows.get_child_count()):
		pass_rows.get_child(i).visible = (int(i/PASS_PAGE_SIZE) if i<Pass.TIERS else pages-1)==pass_page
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
	if String(reward.get("item",""))!="":
		result = tr(String(Cosmetics.ITEMS[reward.item].name))
	elif premium:
		result = ""
	return result


func _pass_reward_chips(tier: int, premium: bool) -> VBoxContainer:
	var reward := Pass.reward(tier,premium)
	var column := VBoxContainer.new()
	var look := String(reward.get("item","")) if premium else String(Cosmetics.PASS_SKINS[int(reward.skin)]) if int(reward.skin)>0 else ""
	if premium:
		# The premium track is planned to hold looks only, on every fifth tier.
		column.add_child(_look_preview(look,74) if look!="" else _label("–",20))
		return column
	var chips := _chips({"coins":reward.coins,"chests":reward.chests,"xp":reward.hero_xp},"+",32,20)
	chips.alignment = FlowContainer.ALIGNMENT_CENTER
	column.add_child(chips)
	if int(reward.skin)>0:
		column.add_child(_look_preview(look,84))
	return column


# "Laser: Emerald": some names stand for a whole set, so the kind goes with them.
func _look_title(id: String) -> String:
	var kinds := {"mech":"Skin: %s","blast":"Explosion: %s","beam":"Laser: %s","aura":"Aura: %s"}
	return tr(String(kinds[Cosmetics.ITEMS[id].kind])) % tr(String(Cosmetics.ITEMS[id].name))


func _look_preview(id: String, extent: int) -> VBoxContainer:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",0)
	column.add_child(_badge_picture(Look.picture(id,"player_mk3"),extent))
	var title := _label(_look_title(id),17)
	title.add_theme_color_override("font_color",Color("#ffe39a"))
	column.add_child(title)
	return column


func _refresh_pass() -> void:
	var state: Dictionary = data.destroyer_pass
	var level := Pass.unlocked(state)
	pass_summary.text = tr("Tier %d / %d • %d / %d pass XP") % [level, Pass.TIERS, state.xp, Pass.MAX_XP]
	pass_progress.max_value = Pass.MAX_XP
	pass_progress.value = state.xp
	if level>=Pass.TIERS:
		# All tiers reached: the bar now fills towards the next bonus chest.
		var towards := int(state.get("bonus_xp",0))%Pass.BONUS_XP
		pass_summary.text = tr("Pass round %d • next chest %d / %d") % [Pass.rounds(state)+1,towards,Pass.BONUS_XP]
		pass_progress.max_value = Pass.BONUS_XP
		pass_progress.value = towards
	var available := Pass.claimable_count(state)
	pass_claim_all.text = tr("CLAIM ALL FREE REWARDS (%d)") % available
	pass_claim_all.disabled = available==0
	_refresh_pass_premium(level)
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
		var claimed := Pass.is_claimed(state,tier)
		var reachable := tier<=level
		# Tier number as a medal: gold = ready, green = taken, grey = still ahead.
		var medal := PanelContainer.new()
		medal.custom_minimum_size = Vector2(62,62)
		medal.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		medal.add_theme_stylebox_override("panel",Art.panel(Color("#2f7a52") if claimed else Color("#c98a1c") if reachable else Color("#2b3a55"),Color("#6ed18d") if claimed else Color("#ffe39a") if reachable else Color("#4a5d80"),31,2))
		var rank := _label(str(tier),26)
		rank.autowrap_mode = TextServer.AUTOWRAP_OFF
		rank.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		medal.add_child(rank)
		row.add_child(medal)
		var free_column := VBoxContainer.new()
		free_column.add_theme_constant_override("separation",8)
		free_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(free_column)
		free_column.add_child(_pass_reward_chips(tier,false))
		var claim := _button("Claimed" if claimed else "Claim" if reachable else "Locked", _claim_pass.bind(tier))
		claim.custom_minimum_size.y = 58
		claim.disabled = not reachable or claimed
		Art.action(claim, MENU_CLAIM)
		free_column.add_child(claim)
		var premium := String(Pass.reward(tier,true).item)
		if premium=="" or not online_shown:
			continue
		var premium_panel := PanelContainer.new()
		premium_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		premium_panel.add_theme_stylebox_override("panel",AtlasSkin.frame("premium_cell",Art.panel(Color("#33260f"),MENU_CLAIM,10)))
		row.add_child(premium_panel)
		pass_premium_cards.append(premium_panel)
		var paid_column := VBoxContainer.new()
		premium_panel.add_child(paid_column)
		paid_column.add_child(_illustrated_label(generated_rewards[2], tr("PREMIUM"), 17))
		paid_column.add_child(_look_preview(premium,84))
		var locked := _label(_premium_note(premium,tier), 17)
		locked.add_theme_color_override("font_color", Color("#e6bc69"))
		paid_column.add_child(locked)
	_add_pass_rounds()
	_apply_pass_page()


# After the last tier the pass goes on in rounds: a chest on the way every few runs, a bigger reward
# at the end and, for the first rounds, a look that cannot be had any other way.
func _add_pass_rounds() -> void:
	var state: Dictionary = data.destroyer_pass
	var open := Pass.unlocked(state)>=Pass.TIERS
	var done := Pass.rounds(state)
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel",Art.panel(Color("#2a2030") if open else Color("#192c43"),Color("#d59a4a") if open else Color("#4a5d80"),16,2))
	pass_rows.add_child(card)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",7)
	card.add_child(column)
	var title := _label(tr("PASS ROUND %d") % (done+1),26)
	title.add_theme_color_override("font_color",Color("#ffe39a"))
	column.add_child(title)
	column.add_child(_label(tr("A chest every %d pass XP. At the end of the round:") % Pass.BONUS_XP if open else tr("The pass goes on after tier %d: endless rounds with chests, crystals and looks.") % Pass.TIERS,17))
	column.add_child(_count_bar(Pass.round_xp(state),Pass.round_goal(),Color("#e7ad45")))
	var chips := _chips(Pass.round_reward(data),"+",32,20)
	chips.alignment = FlowContainer.ALIGNMENT_CENTER
	column.add_child(chips)
	var number := 1
	var look := Cosmetics.round_look(number)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation",8)
	grid.add_theme_constant_override("v_separation",8)
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pass_rows.add_child(grid)
	while look!="":
		var owned := Cosmetics.owned(data,look)
		var tile := PanelContainer.new()
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tile.add_theme_stylebox_override("panel",Art.panel(Color("#172c2a") if owned else Color("#192c43"),Color("#4f9f78") if owned else MENU_CLAIM if number==done+1 and open else Color("#4a5d80"),14,2))
		tile.set_meta("round",number)
		grid.add_child(tile)
		var inner := VBoxContainer.new()
		tile.add_child(inner)
		inner.add_child(_look_preview(look,92))
		var note := _label(tr("Yours") if owned else tr("Pass round %d") % number,17)
		note.add_theme_color_override("font_color",Color("#8fe8b4") if owned else Color("#c3cede"))
		inner.add_child(note)
		number += 1
		look = Cosmetics.round_look(number)


func _premium_note(item: String, tier: int) -> String:
	if Cosmetics.owned(data,item):
		return tr("Yours")
	if Cosmetics.PASS_PREMIUM in Cosmetics.entitled:
		return tr("From tier %d") % tier
	return tr("With Premium Pass") if BuildInfo.online_available() else tr("Not available")


# The premium looks in one row above the tiers, with one button: to the offer, or to the wardrobe.
func _refresh_pass_premium(level: int) -> void:
	pass_premium_box.visible = online_shown
	if not online_shown:
		return
	for child in pass_premium_box.get_children():
		pass_premium_box.remove_child(child)
		child.queue_free()
	var bought := Cosmetics.PASS_PREMIUM in Cosmetics.entitled
	var title := _label(tr("PREMIUM TRACK: YOURS") if bought else tr("PREMIUM TRACK: %d extra looks, no end date") % Cosmetics.premium_looks().size(),19)
	title.add_theme_color_override("font_color",Color("#ffe39a"))
	pass_premium_box.add_child(title)
	ShopPage.pass_strip(pass_premium_box,level,bought,data.language=="de",true)
	pass_shop_button = _button("TO THE WARDROBE" if bought else "SEE THE PREMIUM PASS",func() -> void:
		pass_dialog.hide()
		if bought:
			_open_wardrobe()
		else:
			_open_online_shop(Cosmetics.PASS_PREMIUM))
	Art.action(pass_shop_button,MENU_NEUTRAL if bought else MENU_SPEND)
	pass_premium_box.add_child(pass_shop_button)


func _claim_all_pass() -> void:
	var previous: Dictionary = data.duplicate(true)
	var looks_before := Cosmetics.owned_ids(data)
	var reward := Pass.claim_all(data)
	if int(reward.count)==0:
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_play_impact("unlock" if int(reward.rounds)>0 else "claim")
	_refresh_pass()
	if int(reward.rounds)>0:
		pass_summary.text = tr("ROUND %d DONE! +%d coins • +%d chests") % [Pass.rounds(data.destroyer_pass),int(reward.coins),int(reward.chests)]+_new_looks_line(looks_before)
	_refresh()


# One line for everything that was not owned before, "" when there is nothing.
func _new_looks_line(before: Array) -> String:
	var line := ""
	for look in Cosmetics.owned_ids(data):
		if not before.has(look):
			line += "\n" + tr("New look: %s") % _look_title(look)
	return line


func _claim_pass(tier: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward: Dictionary = Pass.claim(data, tier)
	if reward.is_empty():
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_play_impact("tier")
	_refresh_pass()
	_refresh()


func _select_hero_section(index: int) -> void:
	if chest_revealing and index!=1:
		return
	hero_section = clampi(index,0,3)
	for i in range(hero_pages.size()):
		hero_pages[i].visible = i==hero_section
	for i in range(hero_tabs.size()):
		# Active tab lit up like the shop tabs; the others stay calm (a greyed active tab looked disabled).
		hero_tabs[i].disabled = chest_revealing and i!=hero_section
		Art.action(hero_tabs[i],MENU_SPEND if i==hero_section else MENU_NEUTRAL)
	hero_scroll.scroll_vertical = 0


func _open_hero() -> void:
	if not chest_revealing:
		hero_section = 0
		_refresh_hero()
	_popup(hero_dialog, Vector2i(760, 850))


func _open_wardrobe_from_hero() -> void:
	if chest_revealing:
		return
	hero_dialog.hide()
	_open_wardrobe()


func _refresh_hero() -> void:
	for child in hero_rows.get_children():
		hero_rows.remove_child(child)
		child.queue_free()
	hero_pages.clear()
	for i in range(4):
		var page := VBoxContainer.new()
		page.add_theme_constant_override("separation",8)
		hero_rows.add_child(page)
		hero_pages.append(page)
	var profile := hero_pages[0]
	var chests := hero_pages[1]
	var inventory := hero_pages[2]
	_build_skills_page(hero_pages[3])
	# Your real mech with the skin you wear, not a separate hero picture.
	var picture := TextureRect.new()
	var worn := Cosmetics.worn(data,"mech")
	picture.texture = Look.mech(worn,"player_mk3")
	# Tall phone pages have room: a bigger hero on a lit stage instead of empty space below.
	var tall := size.y>=1100 and size.y>size.x
	picture.custom_minimum_size = Vector2(120, 280) if tall else Vector2(120, 190)
	picture.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var stage := PanelContainer.new()
	var stage_style := Art.panel(Color("#14243a"), Color("#3a5578"), 18, 2)
	stage_style.shadow_color = Color(Look.color(Cosmetics.worn(data,"beam")), 0.18)
	stage_style.shadow_size = 14
	stage.add_theme_stylebox_override("panel", stage_style)
	profile.add_child(stage)
	var hero_display := HBoxContainer.new()
	hero_display.alignment = BoxContainer.ALIGNMENT_CENTER
	hero_display.add_theme_constant_override("separation", 10)
	stage.add_child(hero_display)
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
	var looks := _button(tr("SKINS & EFFECTS"),_open_wardrobe_from_hero)
	_decorate_button(looks,Look.picture(worn,"player_mk1"),40)
	Art.action(looks,MENU_NEUTRAL)
	looks.visible = Unlocks.feature_unlocked(data,"shop")
	profile.add_child(looks)
	profile.add_child(_power_card())
	if Power.best_gear(data.hero)!=[int(data.hero.gear[0]),int(data.hero.gear[1]),int(data.hero.gear[2])]:
		var best := _button("PUT ON YOUR BEST GEAR",_wear_best_gear)
		best.disabled = chest_revealing
		Art.action(best,MENU_CLAIM)
		profile.add_child(best)
	profile.add_child(_illustrated_label(badge_art[1], tr("HERO LEVEL %d   •   %d XP") % [Hero.level(data.hero), data.hero.xp], 23))
	var hero_level := Hero.level(data.hero)
	var xp_bar := ProgressBar.new()
	xp_bar.max_value = Hero.level_xp(hero_level+1)-Hero.level_xp(hero_level)
	xp_bar.value = xp_bar.max_value if hero_level >= 100 else int(data.hero.xp)-Hero.level_xp(hero_level)
	xp_bar.custom_minimum_size.y = 12
	xp_bar.show_percentage = false
	xp_bar.add_theme_stylebox_override("background", Art.panel(Color("#192638"), Color("#58728a"), 5))
	xp_bar.add_theme_stylebox_override("fill", AtlasSkin.bar_fill("energy_fill",Art.panel(Color("#7fbcf6"), Color("#c7e7ff"), 5)))
	profile.add_child(xp_bar)
	var talents := _button(tr("TALENTS • 1 point available") if Hero.talent_points(data.hero)==1 else tr("TALENTS • %d points available") % Hero.talent_points(data.hero), _open_talents)
	_decorate_button(talents, badge_art[1], 32)
	Art.action(talents, MENU_CLAIM if Hero.talent_points(data.hero)>0 else MENU_NEUTRAL)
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
	var gear_now: Dictionary = EaterRules.gear_effect(data.hero)
	var gear_hint := _label(tr("Your gear in World Eater: +%d%% damage • +%d%% guard • +%d%% coins") % [gear_now.damage,gear_now.guard,gear_now.coins] + "\n" + tr("Scrap and crystals upgrade and forge gear (Inventory, Forge). Boss cores reinforce sockets."),15)
	gear_hint.add_theme_color_override("font_color", Color("#bcd3ea"))
	profile.add_child(gear_hint)
	# Inventory and chests are the tabs above; only a waiting chest gets a gold shortcut here.
	if int(data.hero.chests)>0:
		var loot := _button(tr("LOOT") + " %d" % int(data.hero.chests),_select_hero_section.bind(1))
		Art.action(loot,MENU_CLAIM)
		profile.add_child(loot)
	var loot_panel := PanelContainer.new()
	loot_panel.add_theme_stylebox_override("panel", AtlasSkin.frame("chest_panel",Art.panel(Color("#1b2b42"), Color("#cf9e49"), 18, 3)))
	chests.add_child(loot_panel)
	var loot_column := VBoxContainer.new()
	loot_panel.add_child(loot_column)
	loot_picture = TextureRect.new()
	loot_picture.texture = chest_art[0] if last_loot.is_empty() or chest_revealing else gear_art[int(last_loot.slot) * 4 + int(last_loot.tier)]
	loot_picture.custom_minimum_size = Vector2(150, 380) if tall else Vector2(150, 164)
	loot_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	loot_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	loot_column.add_child(loot_picture)
	if not last_loot.is_empty() and not chest_revealing:
		var result_label := _label("%s • %s" % [tr(Hero.RARITY[last_loot.tier]), tr(Hero.SLOTS[last_loot.slot])], 20)
		result_label.add_theme_color_override("font_color", Color(LootArt.COLORS[last_loot.tier]))
		loot_column.add_child(result_label)
		if bool(last_loot.get("pity",false)):
			loot_column.add_child(_label(tr("Guaranteed by the pity counter"), 15))
		if bool(last_loot.get("worn",false)):
			var better := _label(tr("PUT ON: %s (before +%d)") % [_gear_bonus_text(int(last_loot.slot),int(last_loot.tier)),int(last_loot.was)],20)
			better.add_theme_color_override("font_color",Color("#6ee08a"))
			loot_column.add_child(better)
		elif bool(last_loot.get("rank_up",false)):
			loot_column.add_child(_label(tr("DUPLICATE: now Lv %d") % Hero.rank(data.hero,int(last_loot.slot),int(last_loot.tier)) + " • " + _gear_bonus_text(int(last_loot.slot),int(last_loot.tier)),18))
		elif not last_loot.duplicate:
			loot_column.add_child(_label(_gear_bonus_text(int(last_loot.slot),int(last_loot.tier)) + " • " + tr("in your inventory, what you wear is worth more"),18))
		if int(last_loot.get("coins",0))>0 or int(last_loot.get("scrap",0))>0:
			var paid := _chips({"coins":int(last_loot.coins),"scrap":int(last_loot.get("scrap",0))})
			paid.alignment = FlowContainer.ALIGNMENT_CENTER
			loot_column.add_child(paid)
		if int(last_loot.get("opened",1))>1:
			loot_column.add_child(_label(tr("%d chests: %d new items, %d levels gained") % [int(last_loot.opened),int(last_loot.fresh),int(last_loot.levels)],18))
	var chest := _button(tr("OPEN EARNED CHEST  •  %d") % data.hero.chests, _open_earned_chest)
	chest.disabled = int(data.hero.chests) <= 0 or chest_revealing
	Art.action(chest, Color("#e6bc69"))
	loot_column.add_child(chest)
	if int(data.hero.chests)>=3:
		var all_chests := _button(tr("OPEN ALL %d") % int(data.hero.chests),_open_all_chests)
		all_chests.disabled = chest_revealing
		Art.action(all_chests,MENU_NEUTRAL)
		loot_column.add_child(all_chests)
	var odds := HBoxContainer.new()
	odds.add_theme_constant_override("separation",4)
	chests.add_child(odds)
	for tier in range(4):
		var odd := PanelContainer.new()
		odd.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		odd.add_theme_stylebox_override("panel",Art.panel(Color("#192c43"),Color(LootArt.COLORS[tier]),12,2))
		var odd_text := _label("%s\n%d%%" % [tr(Hero.RARITY[tier]),[60,30,8,2][tier]],17)
		odd_text.add_theme_color_override("font_color",Color(LootArt.COLORS[tier]).lightened(0.25))
		odd.add_child(odd_text)
		odds.add_child(odd)
	chests.add_child(_label("One chest per cleared stage. Extra chest for bosses.", 18))
	var pity_left: Array[int] = Hero.pity_left(data.hero)
	# The guarantee as two bars that fill with every chest: visible progress instead of a sentence.
	for i in range(2):
		var limit: int = [Hero.PITY_EPIC,Hero.PITY_LEGENDARY][i]
		var tint := Color(LootArt.COLORS[2+i])
		var pity_card := PanelContainer.new()
		pity_card.add_theme_stylebox_override("panel",Art.panel(Color("#192c43"),tint,14,2))
		chests.add_child(pity_card)
		var pity_row := HBoxContainer.new()
		pity_row.add_theme_constant_override("separation",12)
		pity_card.add_child(pity_row)
		pity_row.add_child(_badge_picture(AtlasSkin.art(["chest_epic","chest_legendary"][i]),64))
		var pity_column := VBoxContainer.new()
		pity_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pity_column.alignment = BoxContainer.ALIGNMENT_CENTER
		pity_row.add_child(pity_column)
		var pity_title := _label(tr("%s guaranteed in %d chests at the latest") % [tr("Epic or better") if i==0 else tr(Hero.RARITY[3]),pity_left[i]],18)
		pity_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		pity_column.add_child(pity_title)
		pity_column.add_child(_count_bar(limit-pity_left[i],limit,tint))
	inventory_set_toggle = _button("EQUIPMENT SETS −" if inventory_sets_expanded else "EQUIPMENT SETS +",_toggle_inventory_sets)
	inventory_set_toggle.custom_minimum_size.y = 52
	Art.action(inventory_set_toggle,MENU_NEUTRAL)
	inventory.add_child(inventory_set_toggle)
	var workshop := _button(tr("OPEN FORGE"),_open_forge_from_inventory)
	Art.action(workshop,MENU_NEUTRAL)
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
		Art.action(filter, MENU_SPEND if inventory_filter == index else MENU_NEUTRAL)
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
	_popup(talent_dialog, Vector2i(760, 850))


func _refresh_talents() -> void:
	for child in talent_rows.get_children():
		talent_rows.remove_child(child)
		child.queue_free()
	talent_rows.add_child(_label(tr("1 talent point available") if Hero.talent_points(data.hero)==1 else tr("%d talent points available") % Hero.talent_points(data.hero), 24))
	talent_rows.add_child(_label("Earn one point every two hero levels. Talents survive prestige.", 16))
	var descriptions := ["+%d manual damage • +%d special damage", "+%d drone damage", "+%d%% object coins"]
	var in_eater := ["World Eater: +%d%% damage","World Eater: +%d%% damage for rockets, blades and drone","World Eater: +%d%% coins"]
	var eater_step := [EaterRules.TALENT_DAMAGE,EaterRules.TALENT_AUX,EaterRules.TALENT_COINS]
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
		var step := 100.0*float(eater_step[branch])
		var effect := _label(tr(String(in_eater[branch])) % roundi(step*float(current))+("" if cost==0 else "  »  +%d%%" % roundi(step*float(current+1))),18)
		effect.add_theme_color_override("font_color",Color("#ffe39a"))
		content.add_child(effect)
		content.add_child(_label(tr("Classic:")+" "+tr(descriptions[branch]) % ([amount, amount * 2] if branch == 0 else [amount]), 16))
		var buy := _button(tr("MAX RANK") if cost == 0 else (tr("NEXT RANK • 1 point") if cost==1 else tr("NEXT RANK • %d points") % cost), _buy_talent.bind(branch))
		buy.disabled = cost == 0 or Hero.talent_points(data.hero) < cost
		Art.action(buy, MENU_SPEND)
		content.add_child(buy)
	var back := _button("BACK TO HERO", _return_from_talents)
	Art.action(back, MENU_NEUTRAL)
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
	_play_impact("upgrade")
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
	# Wide enough for "Legendär" and "+20 Spezialschaden"; wrap only between words so a phone
	# never shows broken words like "Legend / är".
	card.custom_minimum_size.x = 154
	column.add_child(_label(tr(Hero.SLOTS[slot]), 17))
	column.add_child(_label(tr(Hero.RARITY[tier]) if tier>=0 else tr("Empty"),14))
	column.add_child(_label(_gear_bonus_text(slot,tier) if tier>=0 else "—",13))
	for slot_label in column.get_children():
		if slot_label is Label:
			slot_label.autowrap_mode = TextServer.AUTOWRAP_WORD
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


# Half points as a player reads them: 3 levels are "1.5" (German "1,5").
func _half(steps: int) -> String:
	return str(steps/2)+("" if steps%2==0 else ",5" if data.language=="de" else ".5")

func _gear_bonus_text(slot: int, tier: int) -> String:
	var amount: int = Hero.preview_bonus(data.hero, slot, tier)
	if slot == 0:
		return tr("+%d DMG") % amount
	if slot == 1:
		return tr("+%d special DMG") % amount
	return tr("+%d%% coins") % amount


func _toggle_inventory_sets() -> void:
	inventory_sets_expanded = not inventory_sets_expanded
	inventory_set_card.visible = inventory_sets_expanded
	inventory_set_toggle.text = tr("EQUIPMENT SETS −" if inventory_sets_expanded else "EQUIPMENT SETS +")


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
			equip.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			equip.disabled = not owned or equipped or chest_revealing
			Art.action(equip, MENU_NEUTRAL)
			column.add_child(equip)
			if tier==4 and not owned:
				var craft := _button("FORGE MYTHIC", _craft_mythic.bind(slot))
				craft.custom_minimum_size.y = 62
				craft.add_theme_font_size_override("font_size",18)
				craft.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				craft.disabled = chest_revealing or not Hero.can_craft(data,slot)
				Art.action(craft,MENU_SPEND)
				column.add_child(_label("Legendary Lv 5 • 25k coins • 120 scrap • 15 crystals • 6 boss cores",15))
				column.add_child(craft)
			if owned:
				var cost: Dictionary = Hero.upgrade_cost(data.hero, slot, tier)
				var enhance := _button(tr("MAX") if cost.is_empty() else tr("Upgrade\n%d scrap / %s coins") % [cost.scrap, _short_number(int(cost.coins))], _upgrade_gear.bind(slot,tier))
				enhance.custom_minimum_size.y = 62
				enhance.add_theme_font_size_override("font_size",17)
				enhance.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				enhance.disabled = cost.is_empty() or chest_revealing or int(data.hero.scrap) < int(cost.get("scrap",0)) or int(data.coins) < int(cost.get("coins",0))
				Art.action(enhance, MENU_SPEND)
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
	_open_chests(1)

func _open_all_chests() -> void:
	if not chest_revealing:
		_open_chests(int(data.hero.chests))

# Opens this many chests and shows the best find. A better item is put on right away.
func _open_chests(count: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	var result: Dictionary = {}
	var sum := {"coins":0,"scrap":0,"fresh":0,"levels":0,"opened":0}
	for i in range(count):
		var found: Dictionary = Hero.open_chest(data.hero, randi_range(0,99), randi_range(0,2))
		if found.is_empty():
			break
		sum.opened += 1
		sum.coins += int(found.coins)
		sum.scrap += int(found.scrap)
		sum.fresh += int(not found.duplicate)
		sum.levels += int(found.rank_up)
		if result.is_empty() or int(found.tier)>int(result.tier) or (int(found.tier)==int(result.tier) and result.duplicate and not found.duplicate):
			result = found
	if result.is_empty():
		return
	result.merge(sum,true)
	result["was"] = Hero.item_bonus(previous.hero,int(result.slot),int(previous.hero.gear[int(result.slot)]))
	Power.wear_best(data.hero)
	result["worn"] = int(data.hero.gear[int(result.slot)])==int(result.tier) and int(previous.hero.gear[int(result.slot)])!=int(result.tier)
	_credit(int(sum.coins))
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_play_impact("chest")
	if int(result.tier)>=3 and bool(result.worn):
		_play_impact("unlock")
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
	_play_impact("upgrade")
	_refresh_hero()
	_refresh()


func _wear_best_gear() -> void:
	var previous: Dictionary = data.duplicate(true)
	if not Power.wear_best(data.hero):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_play_impact("equip")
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
	_play_impact("equip")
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
	_play_impact("purchase")
	_build_shop_cards()
	_refresh()


func _socket_up(slot: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	if not Hero.socket_up(data,slot):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_play_impact("upgrade")
	_build_shop_cards()
	_refresh()


func _salvage_item(slot: int, tier: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	if Hero.salvage(data.hero,slot,tier)<=0:
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_build_shop_cards()
	if hero_dialog.visible:
		_refresh_hero()
	_refresh()

func _forge_item(slot: int,tier: int) -> void:
	if chest_revealing:
		return
	var previous: Dictionary = data.duplicate(true)
	if not Hero.forge(data,slot,tier):
		return
	Power.wear_best(data.hero)
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_play_impact("upgrade")
	_build_shop_cards()
	if hero_dialog.visible:
		_refresh_hero()
	_refresh()


func _open_forge_from_inventory() -> void:
	hero_dialog.hide()
	shop_page = 1
	_build_shop_cards()
	_popup(shop_dialog,Vector2i(850,850))


# One offer = one card: what you get (big), what it costs, and a button that either buys or
# says how many coins are still missing, instead of a greyed-out bar.
func _material_offer_card(id: int) -> PanelContainer:
	var offer: Dictionary = Hero.MATERIAL_OFFERS[id]
	var affordable := Hero.can_buy_materials(data,id)
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel",Art.panel(Color("#1a2e45"),Color("#6ed18d") if affordable else Color("#4a5d80"),14,3 if affordable else 2))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",10)
	card.add_child(row)
	var picture := TextureRect.new()
	picture.texture = badge_art[0] if int(offer.scrap)>0 else final_art[2]
	picture.custom_minimum_size = Vector2(92,92)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	row.add_child(picture)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(info)
	var gains: Array[String] = []
	if int(offer.scrap)>0:
		gains.append(tr("+%d SCRAP") % int(offer.scrap))
	if int(offer.crystals)>0:
		gains.append(tr("+%d CRYSTALS") % int(offer.crystals))
	var title := _label(" • ".join(gains),25)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	title.add_theme_color_override("font_color",Color("#ffe39a"))
	info.add_child(title)
	info.add_child(_chips({"coins":int(offer.coins)},"",30,21,Color("#ffe39a") if affordable else Color("#a9b8d0")))
	var missing := maxi(0,int(offer.coins)-int(data.coins))
	var buy := _button(tr("BUY") if affordable else (tr("%s coins missing") % _short_number(missing) if missing>0 else tr("FULL")),_buy_materials.bind(id))
	buy.size_flags_horizontal = Control.SIZE_SHRINK_END
	buy.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	buy.custom_minimum_size = Vector2(156,68)
	buy.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	buy.add_theme_font_size_override("font_size",22 if affordable else 17)
	# Spending is blue everywhere: green is PLAY, gold is "collect for free".
	Art.action(buy,MENU_SPEND)
	buy.disabled = not affordable
	row.add_child(buy)
	return card


# Costs without zero entries ("1500 coins • 10 scrap" instead of "… • 0 crystals").
func _cost_text(cost: Dictionary) -> String:
	var parts: Array[String] = []
	if int(cost.get("coins",0))>0: parts.append(tr("%s coins") % _short_number(int(cost.coins)))
	if int(cost.get("scrap",0))>0: parts.append(tr("%d scrap") % int(cost.scrap))
	if int(cost.get("crystals",0))>0: parts.append(tr("%d crystals") % int(cost.crystals))
	if int(cost.get("cores",0))>0: parts.append(tr("%d boss cores") % int(cost.cores))
	return " • ".join(parts)


# Why the forge button is off, in words, so a grey button never leaves the player guessing.
func _forge_block_reason(slot: int, tier: int) -> String:
	var cost := Hero.recipe(tier)
	var hero: Dictionary = data.hero
	if (int(hero.owned[slot])&(1<<tier))!=0:
		return tr("Already owned")
	if (int(hero.owned[slot])&(1<<(tier-1)))==0:
		return tr("First get %s") % tr(Hero.RARITY[tier-1])
	var current := Hero.rank(hero,slot,tier-1)
	if current<int(cost.rank):
		return tr("Upgrade %s to Lv %d (now %d)") % [tr(Hero.RARITY[tier-1]),int(cost.rank),current]
	var missing := {"coins":maxi(0,int(cost.coins)-int(data.coins)),"scrap":maxi(0,int(cost.scrap)-int(hero.scrap)),"crystals":maxi(0,int(cost.crystals)-int(hero.crystals)),"cores":maxi(0,int(cost.get("cores",0))-int(hero.get("cores",0)))}
	var text := _cost_text(missing)
	return "" if text=="" else tr("Missing: %s") % text


func _build_shop_cards() -> void:
	for child in shop_rows.get_children():
		shop_rows.remove_child(child)
		child.queue_free()
	for child in shop_head.get_children():
		if child!=style_stage:
			shop_head.remove_child(child)
			child.queue_free()
	shop_head.visible = shop_page==WARDROBE_PAGE
	for child in shop_wallet.get_children():
		shop_wallet.remove_child(child)
		child.queue_free()
	var wallet := _chips({"show_zero":true,"coins":int(data.coins),"crystals":int(data.hero.crystals),"scrap":int(data.hero.scrap),"cores":int(data.hero.get("cores",0))},"",32,22,Color("#ffe39a"))
	wallet.alignment = FlowContainer.ALIGNMENT_CENTER
	wallet.add_theme_constant_override("h_separation",20)
	shop_wallet.add_child(wallet)
	for i in range(shop_tabs.size()):
		shop_tabs[i].text = tr(["MATERIALS","FORGE","SKINS"][i])
		Art.action(shop_tabs[i],MENU_SPEND if shop_page==i else MENU_NEUTRAL)
	if shop_page==0:
		shop_rows.add_child(_label(tr("Scrap and crystals upgrade your gear. Paid with earned coins only."),17))
		for id in range(Hero.MATERIAL_OFFERS.size()):
			shop_rows.add_child(_material_offer_card(id))
		var exchange := _button(tr("5 crystals » 10 scrap • Balance: %d") % int(data.hero.crystals), _exchange_crystals)
		_decorate_button(exchange,final_art[2],40)
		Art.action(exchange,MENU_NEUTRAL)
		exchange.disabled = int(data.hero.crystals)<5 or int(data.hero.scrap)>Hero.LIMIT-10
		shop_rows.add_child(exchange)
		var pass_offer := _button(tr("DESTROYER PASS"),_open_pass_from_shop)
		Art.action(pass_offer,MENU_NEUTRAL)
		AtlasSkin.icon(pass_offer,"pass_badge",40)
		shop_rows.add_child(pass_offer)
		shop_rows.add_child(_page_art(AtlasSkin.art("workshop")))
		return
	if shop_page==1:
		shop_rows.add_child(_label(tr("Craft the next rarity. Keep your previous gear."),18))
		var socket_card := PanelContainer.new()
		socket_card.add_theme_stylebox_override("panel",Art.panel(Color("#21183a"),Color("#ff9a5c"),12,2))
		shop_rows.add_child(socket_card)
		var socket_col := VBoxContainer.new()
		socket_card.add_child(socket_col)
		var socket_level := Hero.socket_level(data.hero,shop_forge_slot)
		socket_col.add_child(_label(tr("CORE SOCKET • %s • Lv %d/%d • +%s bonus") % [tr(Hero.SLOTS[shop_forge_slot]),socket_level,Hero.SOCKET_MAX,_half(socket_level)],19))
		var socket_cost := Hero.socket_cost(data.hero,shop_forge_slot)
		if not socket_cost.is_empty():
			var socket_price := _chips(socket_cost,"")
			socket_price.alignment = FlowContainer.ALIGNMENT_CENTER
			socket_col.add_child(socket_price)
		var socket_button := _button(tr("MAXED") if socket_cost.is_empty() else tr("REINFORCE SOCKET"),_socket_up.bind(shop_forge_slot))
		socket_button.custom_minimum_size.y = 52
		socket_button.disabled = socket_cost.is_empty() or int(data.coins)<int(socket_cost.get("coins",0)) or int(data.hero.scrap)<int(socket_cost.get("scrap",0)) or int(data.hero.get("cores",0))<int(socket_cost.get("cores",0))
		if socket_button.disabled and not socket_cost.is_empty():
			socket_button.text = tr("Missing: %s") % _cost_text({"coins":maxi(0,int(socket_cost.coins)-int(data.coins)),"scrap":maxi(0,int(socket_cost.scrap)-int(data.hero.scrap)),"cores":maxi(0,int(socket_cost.cores)-int(data.hero.get("cores",0)))})
			socket_button.add_theme_font_size_override("font_size",16)
		Art.action(socket_button,MENU_SPEND)
		socket_col.add_child(socket_button)
		if int(data.hero.scrap)<120 and int(data.coins)>=int(Hero.MATERIAL_OFFERS[0].coins):
			var scrap_shortcut := _button(tr("LOW ON SCRAP? TRADE COINS FOR SCRAP"),_select_shop_page.bind(0))
			scrap_shortcut.custom_minimum_size.y = 48
			scrap_shortcut.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			Art.action(scrap_shortcut,MENU_NEUTRAL)
			shop_rows.add_child(scrap_shortcut)
		var slots := HBoxContainer.new()
		shop_rows.add_child(slots)
		for slot in range(3):
			var button := _button(tr(Hero.SLOTS[slot]),_select_forge_slot.bind(slot))
			button.add_theme_font_size_override("font_size",18)
			Art.action(button,MENU_SPEND if slot==shop_forge_slot else MENU_NEUTRAL)
			slots.add_child(button)
		# What can still be made comes first, finished items (only good for scrap) after it.
		var order: Array = range(1,Hero.RARITY.size())
		var have := func(tier: int) -> bool: return (int(data.hero.owned[shop_forge_slot])&(1<<tier))!=0
		order = order.filter(func(tier: int) -> bool: return not have.call(tier))+order.filter(have)
		for tier: int in order:
			var cost := Hero.recipe(tier)
			var owned: bool = have.call(tier)
			var accent := Color(LootArt.COLORS[tier])
			var card := PanelContainer.new()
			card.add_theme_stylebox_override("panel",Art.panel(Color("#192c43"),accent,12,2))
			shop_rows.add_child(card)
			var row := HBoxContainer.new()
			card.add_child(row)
			var art := TextureRect.new()
			art.texture = gear_art[Hero.item_index(shop_forge_slot,tier)]
			art.custom_minimum_size = Vector2(110,120)
			art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			row.add_child(art)
			var col := VBoxContainer.new()
			col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(col)
			var title := _label(tr(Hero.RARITY[tier])+" • "+tr(Hero.SLOTS[shop_forge_slot]),21)
			title.add_theme_color_override("font_color",accent)
			col.add_child(title)
			# What the item is worth on the day it is forged, next to what is worn now.
			var worth := _label(_gear_bonus_text(shop_forge_slot,tier) + ("" if owned or int(data.hero.gear[shop_forge_slot])<0 else " • " + tr("now +%d") % Hero.item_bonus(data.hero,shop_forge_slot,int(data.hero.gear[shop_forge_slot]))),17)
			worth.add_theme_color_override("font_color",Color("#6ee08a"))
			col.add_child(worth)
			col.add_child(_label(tr("Requires %s Lv %d (now %d)") % [tr(Hero.RARITY[tier-1]),cost.rank,Hero.rank(data.hero,shop_forge_slot,tier-1)],15))
			var forge_price := _chips(cost,"")
			forge_price.alignment = FlowContainer.ALIGNMENT_CENTER
			col.add_child(forge_price)
			if (int(data.hero.owned[shop_forge_slot])&(1<<(tier-1)))!=0 and Hero.salvage_value(data.hero,shop_forge_slot,tier-1)>0 and owned:
				var salvage_button := _button(tr("SALVAGE %s • +%d scrap") % [tr(Hero.RARITY[tier-1]),Hero.salvage_value(data.hero,shop_forge_slot,tier-1)],_salvage_item.bind(shop_forge_slot,tier-1))
				salvage_button.custom_minimum_size.y = 48
				salvage_button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				salvage_button.add_theme_font_size_override("font_size",17)
				Art.action(salvage_button,MENU_NEUTRAL)
				col.add_child(salvage_button)
			var blocked := _forge_block_reason(shop_forge_slot,tier)
			var craft := _button(tr("FORGE ITEM") if blocked=="" else blocked,_forge_item.bind(shop_forge_slot,tier))
			craft.custom_minimum_size.y = 54
			craft.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			if blocked!="":
				craft.add_theme_font_size_override("font_size",16)
			Art.action(craft,MENU_SPEND)
			craft.disabled = owned or not Hero.can_forge(data,shop_forge_slot,tier)
			col.add_child(craft)
		return
	_build_wardrobe()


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
	reward_login_button=_button("DAILY LOGIN",_reward_navigate.bind(_open_login))
	reward_login_button.custom_minimum_size.y=68
	reward_login_button.add_theme_font_size_override("font_size",22)
	Art.action(reward_login_button,MENU_NEUTRAL)
	AtlasSkin.icon(reward_login_button,"loot_coins",40)
	content.add_child(reward_login_button)
	var names := ["DAILY MISSIONS","WEEKLY MISSIONS","CAREER CHALLENGES","DESTROYER PASS","CHARACTER MASTERY"]
	var callbacks := [_open_daily,_open_weekly,_open_career,_open_pass,_open_mastery]
	for i in range(5):
		var button := _button(names[i],_reward_navigate.bind(callbacks[i]))
		button.custom_minimum_size.y=68
		button.add_theme_font_size_override("font_size",22)
		Art.action(button,MENU_NEUTRAL)
		AtlasSkin.icon(button,["nav_missions","chest_rare","nav_records","pass_badge","player_mk2"][i],40)
		content.add_child(button)
		reward_category_buttons.append(button)
	reward_claim_button=_button("CLAIM ALL REWARDS",_claim_reward_center)
	reward_claim_button.custom_minimum_size.y=64
	Art.action(reward_claim_button,MENU_CLAIM)
	content.add_child(reward_claim_button)
	reward_status=_label("",16)
	content.add_child(reward_status)
	# Decorative chest fills the empty lower part of the page (picture only, no text).
	var reward_art := TextureRect.new()
	reward_art.texture = AtlasSkin.art("chest_legendary",AtlasSkin.art("chest_epic"))
	# Takes only the free space: on short landscape screens it simply shrinks away.
	reward_art.custom_minimum_size = Vector2.ZERO
	reward_art.size_flags_vertical = Control.SIZE_EXPAND_FILL
	reward_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	reward_art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	reward_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	content.add_child(reward_art)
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
	Art.action(back,MENU_NEUTRAL)
	AtlasSkin.icon(back,"pass_badge",40)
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
	var accents := [Color("#65bdf4"),Color("#bd91ed"),Color("#6ed18d"),Color("#e6bc69"),Color("#f098c1")]
	var total := 0
	for i in range(counts.size()):
		total+=counts[i]
		# Stars are free as well but a choice of their own, so CLAIM ALL leaves them alone.
		_reward_row(reward_category_buttons[i],tr(names[i]),counts[i],accents[i])
		if i==4 and counts[i]==0 and not Career.stars_ready(data.eater_career).is_empty():
			reward_category_buttons[i].text = tr(names[i])+" • "+tr("STAR READY")
			Art.action(reward_category_buttons[i],MENU_SPEND)
			reward_category_buttons[i].modulate = Color.WHITE
	var login_open := int(Login.available(data.get("login",{}),_day()))
	_reward_row(reward_login_button,tr("DAILY LOGIN"),login_open,Color("#e88f5c"))
	center_summary.text=tr("1 reward ready") if total+login_open==1 else tr("%d rewards ready") % (total+login_open)
	reward_claim_button.disabled=total==0
	reward_claim_button.text=tr("CLAIM ALL REWARDS")+" • "+str(total)


# Rows with something to claim are bright and say how much; empty rows are muted, so the eye
# goes straight to what is waiting.
func _reward_row(button: Button, title: String, count: int, accent: Color) -> void:
	button.text = title + (" • %d" % count if count>0 else "")
	Art.action(button,MENU_CLAIM if count>0 else MENU_NEUTRAL)
	button.modulate = Color.WHITE if count>0 else Color(1,1,1,0.75)


func _claim_reward_center() -> void:
	var previous: Dictionary=data.duplicate(true)
	var looks_before := Cosmetics.owned_ids(data)
	var reward := Store.claim_all_rewards(data,_day())
	if int(reward.count)==0:
		_refresh_reward_center()
		return
	if not Store.save_state(data):
		data=previous
		reward_status.text=tr("Save failed. No reward granted.")
		return
	dirty=false
	_play_impact("claim")
	reward_status.text=tr("Claimed %d rewards • +%d coins • +%d crystals • +%d scrap • +%d chests • +%d XP") % [reward.count,reward.coins,reward.crystals,reward.scrap,reward.chests,reward.xp]+_new_looks_line(looks_before)
	_refresh_reward_center()
	_refresh()


func _open_mastery() -> void:
	mastery_picker.clear()
	var names: Array=Career.KIT_NAMES_DE if data.language=="de" else Career.KIT_NAMES
	for id in range(Career.KIT_COUNT):
		mastery_picker.add_item(names[id],id)
	# Opens at the character with something to do: a star or a reward, else the one played last.
	var shown := clampi(int(eater_view.loadout_picker.selected),0,Career.KIT_COUNT-1)
	for id in range(Career.KIT_COUNT-1,-1,-1):
		if Career.mastery_available(data.eater_career,id)>0:
			shown = id
	var stars := Career.stars_ready(data.eater_career)
	mastery_picker.select(stars[0] if not stars.is_empty() else shown)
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
	var level := Career.kit_level(data.eater_career,kit)
	var stars := Career.kit_stars(data.eater_career,kit)
	var power := Career.hero_power(data.eater_career,kit)
	var hero_card := PanelContainer.new()
	hero_card.add_theme_stylebox_override("panel",Art.panel(Color("#1d2440"),Color("#9b6dff"),12,2))
	mastery_rows.add_child(hero_card)
	var hero_row := HBoxContainer.new()
	hero_row.add_theme_constant_override("separation",12)
	hero_card.add_child(hero_row)
	hero_row.add_child(_badge_picture(eater_view._kit_texture(kit),104))
	var hero_col := VBoxContainer.new()
	hero_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hero_row.add_child(hero_col)
	var xp_now := int(data.eater_career.kit_xp[kit])
	hero_col.add_child(_label(tr("CHARACTER LEVEL %d") % level,20))
	var progress := tr("Stars %d/%d") % [stars,Career.MAX_STARS]
	if level<Career.LEVEL_CAP:
		progress = tr("%d/%d XP") % [xp_now,Career.level_threshold(level+1)]+" • "+progress
	hero_col.add_child(_label(progress,17))
	hero_col.add_child(_label(tr("+%d damage • +%d speed") % [roundi(power.damage),roundi(power.speed)],17))
	var german_ui: bool = data.language=="de"
	var ability_name: String = (Career.ABILITY_NAMES_DE if german_ui else Career.ABILITY_NAMES)[kit]
	var ability_text: String = (Career.ABILITY_TEXT_DE if german_ui else Career.ABILITY_TEXT)[kit]
	var ability_label := _label(("%s: %s" % [ability_name,ability_text]) if level>=10 else (tr("Ability at character level 10: %s") % ability_name)+" • "+ability_text,15)
	ability_label.add_theme_color_override("font_color",Color("#ffd36b") if level>=10 else Color("#8fa3c4"))
	hero_col.add_child(ability_label)
	var cost := Career.star_cost(data.eater_career,kit)
	var star_button := _button(tr("MAX STARS") if cost==0 else tr("STAR UP • %d/%d shards") % [int(data.eater_career.kit_shards[kit]),cost],_star_up.bind(kit))
	star_button.custom_minimum_size.y=60
	star_button.add_theme_font_size_override("font_size",19)
	star_button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	star_button.disabled=cost==0 or int(data.eater_career.kit_shards[kit])<cost or not Career.unlocked(data.eater_career,kit)
	Art.action(star_button,MENU_SPEND)
	hero_col.add_child(star_button)
	hero_col.add_child(_label(tr("Shards: +1 per run, +3 per win with this character"),14))
	for tier in range(Career.MASTERY_GOALS.size()):
		var claimed := (int(data.eater_career.kit_mastery[kit])&(1<<tier))!=0
		var ready := wins>=int(Career.MASTERY_GOALS[tier])
		mastery_rows.add_child(_task_card(AtlasSkin.art(["chest_common","chest_rare","chest_legendary"][tier]),tr(["BRONZE","SILVER","GOLD"][tier]),wins,int(Career.MASTERY_GOALS[tier]),{"coins":Career.MASTERY_COINS[tier],"crystals":Career.MASTERY_CRYSTALS[tier],"scrap":Career.MASTERY_SCRAP[tier],"chests":1,"xp":100*(tier+1),"pass_xp":Store.MASTERY_PASS_XP*(tier+1)},claimed,ready,_claim_mastery.bind(kit,tier)))


func _star_up(kit: int) -> void:
	var previous: Dictionary=data.duplicate(true)
	if not Career.star_up(data.eater_career,kit):
		return
	if not Store.save_state(data):
		data=previous
		return
	dirty=false
	_play_impact("upgrade")
	_refresh_mastery()
	_refresh()


func _claim_mastery(kit: int,tier: int) -> void:
	var previous: Dictionary=data.duplicate(true)
	if not Store.claim_kit_mastery(data,kit,tier):
		return
	if not Store.save_state(data):
		data=previous
		return
	dirty=false
	_play_impact("tier")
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
		Art.action(button,MENU_NEUTRAL)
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
	career_rows.size_flags_vertical = Control.SIZE_EXPAND_FILL
	career_rows.add_theme_constant_override("separation",8)
	scroll.add_child(career_rows)
	var back := _button("RECORDS",_return_records)
	Art.action(back,MENU_NEUTRAL)
	AtlasSkin.icon(back,"nav_records",40)
	content.add_child(back)


func _open_career() -> void:
	records_dialog.hide()
	career_page = _first_career_page()
	_refresh_career()
	_popup(career_dialog,Vector2i(760,780))


func _change_career_page(delta: int) -> void:
	career_page = clampi(career_page+delta,0,Store.CAREER_GOALS.size()/3-1)
	_refresh_career()


const CAREER_ART := ["crate","dumpster","nav_records","levelup","rocket","boss_token","colossus","beam_emitter","player_mk3","icon_boss_emblem","chest_epic","gear_weapon",
	"toolbox","engine","nav_collection","nav_missions","chest_common","chest_rare","kit_scout","kit_engineer","kit_phantom","sentinel","enemy_swarm","shield_guard",
	"explosive","hazard_barrel","explosion_large","critical","fx_lightning","overdrive_icon","colossus","leviathan","boss_overlord","enemy_bomber","magma_titan","frost_warden",
	"kit_bulwark","hero_titan","levelup","player_mk2","player_mk4","hero_ranger","icon_boss_core","icon_boss_core","chest_legendary","icon_chip","gear_module","gear_reactor","icon_boss_emblem","hero_titan","boss_overlord"]

func _refresh_career() -> void:
	for child in career_rows.get_children():
		career_rows.remove_child(child)
		child.queue_free()
	var values := Store.career_values(data)
	var count := 0
	for i in range(Store.CAREER_GOALS.size()):
		count += int(Store.career_claimed(data,i))
	var pages: int = Store.CAREER_GOALS.size()/3
	career_summary.text = tr("%d / %d career rewards claimed") % [count,Store.CAREER_GOALS.size()]
	career_page_label.text = "%s • %d/%d" % [tr(["CLASSIC","RUSH & BOSSES","WORLD EATER","MASTERY","COLLECTION","DAILY RUSH","CHARACTERS","SURVIVAL","CHAIN REACTIONS","BLITZ","BOSS HUNT","DANGER","HERO LEVELS","HERO STARS","BOSS CORES","SOCKETS","MASTER STAGES"][career_page]),career_page+1,pages]
	career_previous.disabled = career_page==0
	career_next.disabled = career_page==pages-1
	for id in range(career_page*3,career_page*3+3):
		var claimed := Store.career_claimed(data,id)
		var ready: bool = values[id]>=Store.CAREER_GOALS[id]
		career_rows.add_child(_task_card(AtlasSkin.art(CAREER_ART[id]),tr(CAREER_LABELS[id]),values[id],int(Store.CAREER_GOALS[id]),{"coins":Store.CAREER_COINS[id],"crystals":Store.CAREER_CRYSTALS[id],"scrap":Store.CAREER_SCRAP[id],"chests":1,"xp":150,"pass_xp":Store.CAREER_PASS_XP},claimed,ready,_claim_career.bind(id)))
	career_rows.add_child(_page_art(AtlasSkin.art(CAREER_ART[career_page*3+2]),Color(1,1,1,0.9)))
	(career_rows.get_parent() as ScrollContainer).scroll_vertical = 0


func _claim_career(id: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	if not Store.claim_career(data,id):
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_play_impact("claim")
	_refresh_career()
	_refresh()


func _collection_count(id: int) -> int:
	return int(data.collection.get(str(id), 0))


func _open_collection() -> void:
	_select_collection_tab(collection_tab)
	_popup(collection_dialog, Vector2i(850,850))


func _collection_columns() -> int:
	return (4 if size.x>=900 else 3) if collection_tab==3 else (4 if size.x>=900 else 2)


func _select_collection_tab(tab: int) -> void:
	collection_tab = tab
	for i in range(collection_tabs.size()):
		Art.action(collection_tabs[i],MENU_SPEND if i==tab else MENU_NEUTRAL)
	for child in collection_grid.get_children():
		collection_grid.remove_child(child)
		child.queue_free()
	collection_grid.columns = _collection_columns()
	collection_pages.visible = tab==3
	if tab==3:
		collection_note.text = "Objects from the Classic minigame."
		_fill_classic_collection()
		return
	(collection_grid.get_parent() as ScrollContainer).scroll_vertical = 0
	collection_summary.text = tr("TROPHIES %d / %d • +%s %% damage") % [Trophies.levels(data.trophies),Trophies.max_levels(),_tenths(100.0*Trophies.damage_bonus(data.trophies))]
	collection_note.text = tr("Every level: +%s %% damage for good, plus coins. Counts in every World Eater run.") % _tenths(100.0*Trophies.DAMAGE_PER_LEVEL)
	for id in Trophies.of_page(Trophies.PAGES[tab]):
		collection_grid.add_child(_trophy_card(id))


# One decimal as a player reads it, "14.6" or in German "14,6".
func _tenths(value: float) -> String:
	var text := "%.1f" % value
	return text.replace(".",",") if data.language=="de" else text


const TROPHY_PICTURES := {"foe_0":"scout","foe_1":"shooter","foe_2":"heavy","foe_4":"shield_guard","foe_5":"mortar_unit","foe_6":"enemy_bomber","foe_7":"enemy_swarm","foe_8":"enemy_carrier","foe_9":"enemy_runner",
	"elite_0":"scout","elite_1":"shooter","elite_2":"heavy","boss_0":"colossus","boss_1":"sentinel","boss_2":"leviathan","boss_3":"frost_warden","boss_4":"magma_titan","boss_overlord":"boss_overlord",
	"prop_0":"crate","prop_1":"plasma_battery","prop_2":"buoy","prop_4":"barrel","prop_5":"console","building":"workshop","truck":"truck","vault":"chest_legendary","station":"beam_emitter"}
const TROPHY_COLORS := [Color("#4a5d80"),Color("#c98652"),Color("#b9c7da"),Color("#e6bc69"),Color("#59d6ff"),Color("#bf8cff"),Color("#ff7596")]

func _trophy_picture(id: String) -> Texture2D:
	match id:
		"foe_3": return preload("res://art/arena_v060/repair_drone.svg")
		"boss_5": return preload("res://art/arena_v070/glitch_tyrant.svg")
		"prop_3": return preload("res://art/arena_v060/frost_crystal.svg")
	return AtlasSkin.art(String(TROPHY_PICTURES[id]))


# Picture, name, six level dots and the way to the next level. Not met yet: only the outline.
func _trophy_card(id: String) -> PanelContainer:
	var have := Trophies.count(data.trophies,id)
	var level := Trophies.level(data.trophies,id)
	var color: Color = TROPHY_COLORS[level]
	var card := PanelContainer.new()
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.add_theme_stylebox_override("panel",Art.panel(Color("#192c43").lerp(color,0.08*float(mini(level,3))),color,14,2))
	card.set_meta("trophy",id)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",4)
	card.add_child(column)
	var picture := _badge_picture(_trophy_picture(id),88)
	if have==0:
		picture.modulate = Color(0.18,0.21,0.29,0.9)
	elif id.begins_with("elite_"):
		picture.modulate = Color("#fff0a1")
	column.add_child(picture)
	var title := _label(tr(String(Trophies.ENTRIES[id].name)),18)
	title.add_theme_color_override("font_color",color if level>0 else Color("#c3cede"))
	column.add_child(title)
	var dots := HBoxContainer.new()
	dots.alignment = BoxContainer.ALIGNMENT_CENTER
	dots.add_theme_constant_override("separation",5)
	column.add_child(dots)
	for step in range(1,Trophies.LEVELS+1):
		var dot := Panel.new()
		dot.custom_minimum_size = Vector2(16,16)
		dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		dot.add_theme_stylebox_override("panel",Art.panel(TROPHY_COLORS[step] if step<=level else Color("#101b2b"),TROPHY_COLORS[step] if step<=level else Color("#4a5d80"),8,2))
		dots.add_child(dot)
	var goal := Trophies.next_goal(data.trophies,id)
	if goal>0:
		column.add_child(_count_bar(have,goal,TROPHY_COLORS[level+1]))
	else:
		column.add_child(_label(tr("MAX")+" • "+_short_number(have),17))
	return card


func _fill_classic_collection() -> void:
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
		picture.custom_minimum_size = Vector2(100, 128) if size.y>=1100 and size.y>size.x else Vector2(100, 92)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.texture = boss_icons[world] if is_boss else icons[int(spec[1])]
		if count == 0:
			picture.modulate = Color(0.18, 0.21, 0.29, 0.85)
		else:
			unlocked += 1
		card.add_child(picture)
		card.add_child(_label((BOSS_NAMES[world] if is_boss else String(spec[0])) if count > 0 else "???", 14))
		if count>0:
			card.add_child(_label("x%d" % count,17))
	collection_summary.text = tr("%d / 46 discovered") % unlocked
	_apply_collection_page()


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


func _apply_offline_reward() -> void:
	var now := int(Time.get_unix_time_from_system())
	var amount: int = Store.offline_reward(data, now)
	var previous_coins := int(data.classic_coins)
	var previous_time := int(data.last_seen)
	data.last_seen = maxi(now, previous_time)
	_credit_classic(amount)
	if Store.save_state(data):
		dirty = false
		if amount > 0:
			fx.celebrate(tr("WELCOME BACK!"), tr("+%d coins from drones") % (int(data.classic_coins) - previous_coins), Color("#8ee7bb"))
	else:
		data.classic_coins = previous_coins
		data.last_seen = previous_time
		dirty = true
		hint.text = tr("Save unavailable; offline reward not claimed.")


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


# 7-day login calendar dialog (built on first use).
var event_banner: PanelContainer
var event_picture: TextureRect
const Login = preload("res://core/login_calendar.gd")

func _login_reward_text(reward: Dictionary) -> String:
	var parts: Array[String] = []
	if int(reward.get("coins",0))>0: parts.append(tr("+%d coins") % int(reward.coins))
	if int(reward.get("scrap",0))>0: parts.append(tr("+%d scrap") % int(reward.scrap))
	if int(reward.get("crystals",0))>0: parts.append(tr("+%d crystals") % int(reward.crystals))
	if int(reward.get("cores",0))>0: parts.append(tr("%s boss cores") % ("+"+str(int(reward.cores))))
	if int(reward.get("chests",0))>0: parts.append(tr("+%d chests") % int(reward.chests))
	return "\n".join(parts)

func _build_login_dialog() -> void:
	login_dialog = AcceptDialog.new()
	login_dialog.title = tr("DAILY LOGIN")
	login_dialog.ok_button_text = "Close"
	add_child(login_dialog)
	_style_dialog(login_dialog)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",10)
	login_dialog.add_child(column)
	login_today = _label("",26)
	login_today.add_theme_color_override("font_color",Color("#ffd36b"))
	column.add_child(login_today)
	column.add_child(_label("Come back any day. Breaks never reset your calendar.",16))
	# Flow instead of a grid: the last row (days 5 to 7) stretches over the full width.
	login_tiles = HFlowContainer.new()
	login_tiles.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	login_tiles.add_theme_constant_override("h_separation",8)
	login_tiles.add_theme_constant_override("v_separation",8)
	column.add_child(login_tiles)
	login_claim = _button(tr("CLAIM TODAY'S REWARD"),_claim_login)
	login_claim.custom_minimum_size.y = 64
	Art.action(login_claim,MENU_CLAIM)
	column.add_child(login_claim)
	login_status = _label("",16)
	column.add_child(login_status)

func _refresh_login() -> void:
	for child in login_tiles.get_children():
		login_tiles.remove_child(child)
		child.queue_free()
	var login: Dictionary = data.get("login",Login.defaults())
	var ready := Login.available(login,_day())
	for i in range(Login.DAYS):
		var done := i<int(login.step)
		var today := i==int(login.step) and ready
		# Today is a solid gold tile, done days green, later days muted: readable at a glance.
		var accent := Color("#6ed18d") if done else Color("#ffd36b") if today else Color("#4a5d80")
		var fill := Color("#ffcf5a") if today else Color("#1f5a3c") if done else Color("#18233a")
		var tile := PanelContainer.new()
		tile.custom_minimum_size = Vector2(100,136)
		tile.add_theme_stylebox_override("panel",Art.panel(fill,Color("#fff1b8") if today else accent,12,4 if today else 2))
		tile.modulate.a = 1.0 if done or today else 0.7
		var box := VBoxContainer.new()
		tile.add_child(box)
		var head := _label(tr("TODAY") if today else tr("DAY %d") % (i+1),18 if today else 17)
		head.add_theme_color_override("font_color",Color("#2a1a05") if today else accent)
		box.add_child(head)
		box.alignment = BoxContainer.ALIGNMENT_CENTER
		var reward: Dictionary = Login.reward_for(data,i)
		var kinds: Array = CHIPS.filter(func(entry: Array) -> bool: return int(reward.get(entry[0],0))>0)
		# One reward: big picture and number. Several (days 6 and 7): every reward with its picture.
		if kinds.size()==1 or done:
			var gift := _badge_picture(AtlasSkin.art(String(kinds[0][1])),58)
			gift.modulate.a = 0.45 if done else 1.0
			box.add_child(gift)
		if done:
			var tick := _label(tr("Claimed"),17)
			tick.add_theme_color_override("font_color",accent)
			box.add_child(tick)
		else:
			var amounts := _chips(reward,"+",28,18,Color("#2a1a05") if today else Color("#f4f8ff"))
			if kinds.size()==1:
				(amounts.get_child(0).get_child(0) as Control).hide()
			amounts.alignment = FlowContainer.ALIGNMENT_CENTER
			amounts.add_theme_constant_override("h_separation",10)
			box.add_child(amounts)
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		login_tiles.add_child(tile)
	login_claim.disabled = not ready
	login_claim.text = tr("CLAIM TODAY'S REWARD") if ready else tr("COME BACK TOMORROW")
	var step := int(login.step)
	login_today.text = (tr("TODAY: DAY %d") % (step+1) + "\n" + _login_reward_text(Login.reward_for(data,step)).replace("\n"," • ")) if ready else tr("Today's reward claimed. See you tomorrow!")

func _open_login() -> void:
	if login_dialog==null:
		_build_login_dialog()
	login_status.text = ""
	_refresh_login()
	_popup(login_dialog,Vector2i(560,620))

func _claim_login() -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward := Login.claim(data,_day())
	if reward.is_empty():
		return
	if not Store.save_state(data):
		data = previous
		login_status.text = tr("Save failed. No reward granted.")
		return
	dirty = false
	_play_impact("gift")
	login_status.text = tr("Day %d claimed!") % int(reward.day) + "\n" + _login_reward_text(reward)
	_refresh_login()
	_refresh()


# Event of the week (core/weekly_event.gd): banner on the menu, one page with goal and three tiers.
func _event_name(event: Dictionary) -> String:
	match String(event.id):
		"scrap_festival": return "SCRAP FESTIVAL"
		"tower_week": return "TOWER WEEK"
		"boss_week": return "BOSS WEEK"
	return "ELITE WEEK"

func _event_goal_text(event: Dictionary) -> String:
	match String(event.stat):
		"destroyed": return tr("Smash %d objects in World Eater") % int(event.target)
		"kills": return tr("Defeat %d enemies in World Eater") % int(event.target)
		"bosses": return tr("Defeat %d bosses in World Eater") % int(event.target)
	return tr("Defeat %d elites in World Eater") % int(event.target)

func _event_mode_name(event: Dictionary) -> String:
	return tr(Unlocks.MODE_NAMES.get(int(event.mode),"Scrapyard"))

func _refresh_event_button(ready: int) -> void:
	if not is_instance_valid(event_button):
		return
	var today := _day()
	var event := WeeklyEvent.current(today)
	var state: Dictionary = data.get("event",{})
	var progress := int(state.get("progress",0)) if int(state.get("week",-1))==WeeklyEvent.week_for_day(today) else 0
	if ready>0:
		event_button.text = tr("EVENT: %s • CLAIM %d") % [tr(_event_name(event)),ready]
	else:
		event_button.text = tr("EVENT: %s • %d/%d • %d days left") % [tr(_event_name(event)),progress,int(event.target),WeeklyEvent.days_left(today)]
	Art.action(event_button,MENU_CLAIM if ready>0 else MENU_NEUTRAL)

func _build_event_dialog() -> void:
	event_dialog = AcceptDialog.new()
	event_dialog.title = tr("Event of the week")
	event_dialog.ok_button_text = "Close"
	add_child(event_dialog)
	_style_dialog(event_dialog)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",10)
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# Scrolls on short screens (landscape, large interface).
	var event_scroll := ScrollContainer.new()
	event_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	event_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	event_scroll.add_child(column)
	event_dialog.add_child(event_scroll)
	event_banner = PanelContainer.new()
	var banner_style := Art.panel(Color("#2b2140"),Color("#ffd36b"),18,3)
	event_banner.add_theme_stylebox_override("panel",banner_style)
	column.add_child(event_banner)
	event_picture = _badge_picture(null,0)
	event_picture.custom_minimum_size = Vector2(0,200) if size.y>=1100 and size.y>size.x else Vector2(0,96)
	event_banner.add_child(event_picture)
	event_title = _label("",30)
	event_title.add_theme_color_override("font_color",Color("#ffd36b"))
	AtlasSkin.display(event_title)
	column.add_child(event_title)
	event_goal = _label("",18)
	column.add_child(event_goal)
	event_bar = ProgressBar.new()
	event_bar.custom_minimum_size.y = 30
	event_bar.show_percentage = false
	event_bar.add_theme_stylebox_override("background",Art.panel(Color("#192638"),Color("#58728a"),8))
	event_bar.add_theme_stylebox_override("fill",Art.panel(Color("#ffb547"),Color("#ffe09b"),8))
	column.add_child(event_bar)
	event_rows = VBoxContainer.new()
	event_rows.add_theme_constant_override("separation",8)
	column.add_child(event_rows)
	event_play = _button("",Callable(self,"_play_event"))
	event_play.custom_minimum_size.y = 64
	event_play.add_theme_font_size_override("font_size",22)
	Art.action(event_play,Color("#6ed18d"))
	column.add_child(event_play)
	event_status = _label("",16)
	column.add_child(event_status)

func _open_event() -> void:
	if event_dialog==null:
		_build_event_dialog()
	event_status.text = ""
	_refresh_event()
	_popup(event_dialog,Vector2i(640,700))

func _refresh_event() -> void:
	var today := _day()
	WeeklyEvent.sync(data,today)
	var event := WeeklyEvent.current(today)
	var progress := int(data.event.progress) if int(data.event.week)==WeeklyEvent.week_for_day(today) else 0
	event_title.text = tr(_event_name(event))
	event_picture.texture = AtlasSkin.art({"scrap_festival":"crusher","tower_week":"kit_engineer","boss_week":"colossus"}.get(String(event.id),"shield_guard"))
	var mode_open := Unlocks.mode_unlocked(data,int(event.mode))
	event_goal.text = _event_goal_text(event) + "\n" + (tr("%s counts double") % _event_mode_name(event) if mode_open else tr("%s counts double once unlocked") % _event_mode_name(event)) + "\n" + tr("%d/%d • %d days left") % [progress,int(event.target),WeeklyEvent.days_left(today)]
	event_bar.max_value = int(event.target)
	event_bar.value = progress
	for child in event_rows.get_children():
		event_rows.remove_child(child)
		child.queue_free()
	for tier in range(3):
		var goal := WeeklyEvent.tier_goal(event,tier)
		var claimed := (int(data.event.claimed) & (1<<tier))!=0
		var ready := WeeklyEvent.tier_ready(data,today,tier)
		event_rows.add_child(_task_card(AtlasSkin.art(["chest_common","chest_rare","chest_legendary"][tier]),tr("Stage %d") % (tier+1),progress,goal,{"coins":WeeklyEvent.tier_coins(data,tier),"crystals":int(WeeklyEvent.TIER_CRYSTALS[tier]),"scrap":int(WeeklyEvent.TIER_SCRAP[tier]),"chests":1 if tier==2 else 0,"pass_xp":60},claimed,ready,_claim_event.bind(tier)))
	event_play.text = tr("PLAY %s") % (_event_mode_name(event) if mode_open else tr("World Eater"))

func _claim_event(tier: int) -> void:
	var previous: Dictionary = data.duplicate(true)
	var reward := WeeklyEvent.claim(data,_day(),tier)
	if reward.is_empty():
		return
	if not Store.save_state(data):
		data = previous
		event_status.text = tr("Save failed. No reward granted.")
		return
	dirty = false
	_play_impact("tier")
	event_status.text = tr("+%d coins • +%d crystals • +%d scrap") % [reward.coins,reward.crystals,reward.scrap] + (" • " + tr("+1 chest") if int(reward.chests)>0 else "")
	_refresh_event()
	_refresh()
