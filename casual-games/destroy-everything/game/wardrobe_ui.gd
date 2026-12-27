extends "res://game/classic_board.gd"
# Layer 3/6: wardrobe (mech skins, explosions, lasers, auras), hero skills and combat power.
const Cosmetics = preload("res://core/cosmetics.gd")
const Look = preload("res://ui/cosmetic_art.gd")
const Skills = preload("res://core/skills.gd")
const ArenaLevels = preload("res://core/arena_levels.gd")
const StyleStage = preload("res://ui/style_stage.gd")
const KIND_NAMES := {"mech":"MECHS","blast":"BLASTS","beam":"LASERS","aura":"AURAS"}
const WARDROBE_PAGE := 2
var wardrobe_kind := "mech"
# What the preview shows per kind; starts with what is worn.
var wardrobe_try := {}
var style_stage: Control

func _open_online_shop(_offer: String = "") -> void:
	pass


# The worn looks go to every place that shows the mech.
func _apply_looks() -> void:
	var mech := Cosmetics.worn(data,"mech")
	var beam := Cosmetics.worn(data,"beam")
	if is_instance_valid(eater_view):
		eater_view.set_looks(mech,Cosmetics.worn(data,"blast"),beam,Cosmetics.worn(data,"aura"),Cosmetics.shiny(data,mech))
	if is_instance_valid(menu_showcase):
		menu_showcase.blast_look = Cosmetics.worn(data,"blast")
		menu_showcase.set_looks(mech,beam,Cosmetics.worn(data,"aura"),Cosmetics.shiny(data,mech))


var wardrobe_grid: GridContainer

func _wardrobe_columns() -> int:
	return 6 if size.x>=1000 else 3


func _open_wardrobe() -> void:
	wardrobe_try = {}
	shop_page = WARDROBE_PAGE
	_build_shop_cards()
	_popup(shop_dialog,Vector2i(850,850))


func _select_wardrobe_kind(kind: String) -> void:
	wardrobe_kind = kind
	_build_shop_cards()


func _try_look(id: String) -> void:
	wardrobe_try[Cosmetics.ITEMS[id].kind] = id
	_build_shop_cards()


func _tried(kind: String) -> String:
	return String(wardrobe_try.get(kind,Cosmetics.worn(data,kind)))


func _wear_look(id: String) -> void:
	_change_looks(func() -> bool: return Cosmetics.equip(data,id),"equip")


# Buying wears it at once: that is why the player bought it.
func _buy_look(id: String) -> void:
	_change_looks(func() -> bool: return Cosmetics.buy(data,id) and Cosmetics.equip(data,id),"purchase")


func _change_looks(change: Callable, sound: String) -> void:
	var previous: Dictionary = data.duplicate(true)
	if not change.call():
		data = previous
		return
	if not Store.save_state(data):
		data = previous
		return
	dirty = false
	_play_impact(sound)
	_apply_looks()
	_build_shop_cards()
	_refresh()


# Where a look comes from, in one short line.
func _look_source(id: String) -> String:
	var item: Dictionary = Cosmetics.ITEMS[id]
	if BuildInfo.online_available():
		if item.has("season"):
			return tr("%s: a set in the shop, one part as a gift") % tr(String(Cosmetics.SEASONS[item.season]))
		match String(item.how):
			"store": return tr("From the online shop, a code or a gift")
			"premium": return tr("Premium Pass from the online shop, tier %d") % int(item.tier)
	match String(item.how):
		"goal": return tr(String(Cosmetics.GOALS[item.goal].text))
		"rounds": return tr("Destroyer Pass: finish round %d after tier 30") % int(item.round)
		"pass": return tr("Free in the Destroyer Pass at tier %d") % int(item.tier)
	return ""


# Where the shop page should open for a look.
func _offer_of(id: String) -> String:
	return Cosmetics.PASS_PREMIUM if Cosmetics.ITEMS[id].how=="premium" else String(Cosmetics.ITEMS[id].get("product",""))


# Looks that only the online shop will hand out stay out of sight in the offline edition, unless owned.
func _shown_looks(kind: String) -> Array[String]:
	var shown := Cosmetics.of_kind(kind)
	if not BuildInfo.online_available():
		shown = shown.filter(func(id: String) -> bool: return not Cosmetics.ITEMS[id].how in ["store","premium"] or Cosmetics.owned(data,id))
	return shown


func _build_wardrobe() -> void:
	var id := _tried(wardrobe_kind)
	_build_wardrobe_head(id)
	var ids := _shown_looks(wardrobe_kind)
	var grid := GridContainer.new()
	wardrobe_grid = grid
	grid.columns = _wardrobe_columns()
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation",8)
	grid.add_theme_constant_override("v_separation",8)
	shop_rows.add_child(grid)
	for look in ids:
		grid.add_child(_look_tile(look,look==id))
	var note := _label(tr("Looks change nothing but looks.") if BuildInfo.online_available() else tr("Looks change nothing but looks. This version has no real-money purchases."),16)
	note.add_theme_color_override("font_color",Color("#a9bdd6"))
	shop_rows.add_child(note)


# Fixed part above the list: live preview, name, source and the one button that fits.
func _build_wardrobe_head(id: String) -> void:
	if not is_instance_valid(style_stage):
		style_stage = StyleStage.new()
		style_stage.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		shop_head.add_child(style_stage)
	style_stage.custom_minimum_size.y = 120.0 if size.x>size.y else 250.0 if size.y>=1000 else 170.0
	# The turning machine needs more room than the flat picture.
	if StyleStage.Showroom.allowed and size.x<=size.y: style_stage.custom_minimum_size.y *= 1.35
	var mech := _tried("mech")
	style_stage.show_look(mech,_tried("blast"),_tried("beam"),_tried("aura"),Cosmetics.shiny(data,mech),bool(data.effects))
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation",10)
	shop_head.add_child(bar)
	var text := VBoxContainer.new()
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	text.add_theme_constant_override("separation",2)
	bar.add_child(text)
	var item: Dictionary = Cosmetics.ITEMS[id]
	var owned := Cosmetics.owned(data,id)
	var title := _label(tr(String(item.name)),24)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	title.add_theme_color_override("font_color",Color("#ffe39a"))
	text.add_child(title)
	if owned and item.kind=="mech":
		var wins := Cosmetics.skin_wins(data,id)
		if Cosmetics.shiny(data,id):
			_head_line(text,tr("SHINY: this skin sparkles for good"),Color("#fff3b8"))
		else:
			_head_line(text,tr("Shiny after %d wins with this skin") % Cosmetics.SHINY_WINS,Color("#cfe0f4"))
			text.add_child(_count_bar(wins,Cosmetics.SHINY_WINS,Color("#f2c94c")))
	elif not owned:
		var source := _look_source(id)
		if source!="":
			_head_line(text,source,Color("#cfe0f4"))
		if item.how=="goal":
			text.add_child(_count_bar(Cosmetics.goal_value(data,String(item.goal)),int(Cosmetics.GOALS[item.goal].target),MENU_SPEND))
		elif item.how in ["coins","crystals"]:
			var price := _chips({String(item.how):int(item.cost)},"",32,22,Color("#ffe39a") if Cosmetics.can_buy(data,id) else Color("#ff9d8f"))
			text.add_child(price)
	var button: Button
	if owned:
		var worn := Cosmetics.worn(data,String(item.kind))==id
		button = _button(tr("WORN") if worn else tr("WEAR"),_wear_look.bind(id))
		button.disabled = worn
		Art.action(button,MENU_NEUTRAL if worn else MENU_CLAIM)
	elif item.how in ["coins","crystals"]:
		button = _button(tr("GET IT"),_buy_look.bind(id))
		button.disabled = not Cosmetics.can_buy(data,id)
		Art.action(button,MENU_SPEND)
	elif item.how in ["pass","rounds"]:
		button = _button(tr("TO THE PASS"),_open_pass_from_shop)
		Art.action(button,MENU_NEUTRAL)
	elif item.how in ["store","premium"] and BuildInfo.online_available():
		button = _button(tr("ONLINE SHOP"),_open_online_shop.bind(_offer_of(id)))
		Art.action(button,MENU_SPEND)
	else:
		button = _button(tr("LOCKED"),_try_look.bind(id))
		button.disabled = true
		Art.action(button,MENU_NEUTRAL)
	button.size_flags_horizontal = Control.SIZE_SHRINK_END
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	button.custom_minimum_size = Vector2(178,62)
	button.set_meta("look_action",id)
	bar.add_child(button)
	var kinds := HBoxContainer.new()
	kinds.add_theme_constant_override("separation",6)
	shop_head.add_child(kinds)
	for kind in Cosmetics.KINDS:
		var tab := _button(tr(String(KIND_NAMES[kind])),_select_wardrobe_kind.bind(kind))
		tab.custom_minimum_size.y = 50
		tab.add_theme_font_size_override("font_size",16)
		tab.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		Art.action(tab,MENU_SPEND if kind==wardrobe_kind else MENU_NEUTRAL)
		kinds.add_child(tab)


func _head_line(parent: Control, text: String, ink: Color) -> void:
	var line := _label(text,16)
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	line.add_theme_color_override("font_color",ink)
	parent.add_child(line)


func _look_tile(id: String, selected: bool) -> Button:
	var item: Dictionary = Cosmetics.ITEMS[id]
	var owned := Cosmetics.owned(data,id)
	var worn := Cosmetics.worn(data,String(item.kind))==id
	var tile := Button.new()
	tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tile.custom_minimum_size = Vector2(110,176)
	tile.clip_contents = true
	tile.set_meta("look",id)
	tile.pressed.connect(_play_impact.bind("click"))
	tile.pressed.connect(_try_look.bind(id))
	for state in ["normal","hover","pressed","focus"]:
		var box: StyleBoxFlat = AtlasSkin.card(Color("#22406a") if selected else Color("#182640"),MENU_SPEND if selected else Color("#7fd6a4") if worn else Color("#2f4364"),16)
		box.set_border_width_all(4 if selected else 2)
		tile.add_theme_stylebox_override(state,box)
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_theme_constant_override("separation",0)
	tile.add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT,Control.PRESET_MODE_MINSIZE,8)
	var picture := _badge_picture(Look.picture(id,"player_mk3"),0)
	picture.size_flags_vertical = Control.SIZE_EXPAND_FILL
	picture.modulate = Color.WHITE if owned else Color(0.78,0.80,0.86)
	column.add_child(picture)
	var title := _label(tr(String(item.name)),18)
	title.autowrap_mode = TextServer.AUTOWRAP_OFF
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(title)
	if not owned and item.how in ["coins","crystals"]:
		var price := _chips({String(item.how):int(item.cost)},"",24,17,Color("#ffe39a"))
		price.alignment = FlowContainer.ALIGNMENT_CENTER
		price.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for chip in price.get_children():
			chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		column.add_child(price)
	else:
		var state_text := tr("WORN") if worn else tr("SHINY") if owned and Cosmetics.shiny(data,id) else tr("OWNED")
		if not owned:
			match String(item.how):
				"goal": state_text = "%d/%d" % [mini(Cosmetics.goal_value(data,String(item.goal)),int(Cosmetics.GOALS[item.goal].target)),int(Cosmetics.GOALS[item.goal].target)]
				"pass": state_text = tr("Pass tier %d") % int(item.tier)
				"rounds": state_text = tr("Pass round %d") % int(item.round)
				_: state_text = tr("SHOP")
		var state := _label(state_text,16)
		state.autowrap_mode = TextServer.AUTOWRAP_OFF
		state.mouse_filter = Control.MOUSE_FILTER_IGNORE
		state.add_theme_color_override("font_color",Color("#8fe8b4") if worn else Color("#cfe0f4") if owned else Color("#e6bc69") if item.how in ["goal","pass","rounds"] else Color("#9fb0c8"))
		column.add_child(state)
	return tile


# ---------- skills ----------

# One line about a skill with the number the run really uses.
func _skill_text(id: int, at_rank: int) -> String:
	var text := tr(String(Skills.LIST[id].text))
	var amount := Skills.value(id,at_rank)
	var line := text % amount if id==Skills.RAGE else text % int(amount)
	return line.replace(".",",") if id==Skills.RAGE and data.language=="de" else line


func _build_skills_page(page: VBoxContainer) -> void:
	var level := Hero.level(data.hero)
	var next := Skills.upcoming(level)
	var hint := _label(tr("Skills come with the hero level and work in every World Eater run except the daily endless run and the duel.") if next[0]<0 else tr("Hero level %d brings: %s") % [next[1],tr(String(Skills.LIST[next[0]].name))],19)
	hint.add_theme_color_override("font_color",Color("#ffe39a"))
	page.add_child(hint)
	page.add_child(_level_bar())
	for id in range(Skills.COUNT):
		page.add_child(_skill_card(id,level))
	var note := _label(tr("Skills are earned by playing. They cannot be bought. Not active in the daily endless run and in the duel."),16)
	note.add_theme_color_override("font_color",Color("#a9bdd6"))
	page.add_child(note)


func _skill_card(id: int, level: int) -> PanelContainer:
	var now := Skills.rank(level,id)
	var open := now>0
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel",Art.panel(Color("#1d3553") if open else Color("#141f33"),Color("#4f86bf") if open else Color("#33445f"),14,2))
	card.set_meta("skill",id)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",10)
	card.add_child(row)
	var picture := _badge_picture(AtlasSkin.art(String(Skills.LIST[id].art)),64)
	picture.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	picture.modulate = Color.WHITE if open else Color(0.45,0.5,0.6)
	row.add_child(picture)
	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.add_theme_constant_override("separation",2)
	row.add_child(column)
	var head := HBoxContainer.new()
	column.add_child(head)
	var title := _label(tr(String(Skills.LIST[id].name)),20)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.add_theme_color_override("font_color",Color.WHITE if open else Color("#a9b8cc"))
	head.add_child(title)
	var pips := HBoxContainer.new()
	pips.add_theme_constant_override("separation",4)
	pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for i in range(Skills.MAX_RANK):
		var pip := Panel.new()
		pip.custom_minimum_size = Vector2(14,14)
		pip.add_theme_stylebox_override("panel",Art.panel(Color("#ffd257") if i<now else Color("#26364f"),Color("#fff0b0") if i<now else Color("#4a5d80"),7,1))
		pips.add_child(pip)
	head.add_child(pips)
	var detail := _label(_skill_text(id,maxi(1,now)),16)
	detail.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	detail.add_theme_color_override("font_color",Color("#d5e2f2") if open else Color("#93a4bb"))
	column.add_child(detail)
	var at := Skills.next_level(level,id)
	var step := _label(tr("Fully upgraded") if at==0 else tr("Unlocks at hero level %d") % at if not open else tr("Stronger at hero level %d") % at,16)
	step.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	step.add_theme_color_override("font_color",Color("#e6bc69"))
	column.add_child(step)
	return card


func _level_bar() -> ProgressBar:
	var level := Hero.level(data.hero)
	var from := Hero.level_xp(level)
	return _count_bar(int(data.hero.xp)-from,Hero.level_xp(level+1)-from,Color("#7fbcf6")) if level<100 else _count_bar(1,1,Color("#7fbcf6"))


# ---------- combat power ----------
const POWER_NAMES := {"level":"Level","skills":"Skills","gear":"Equipment","workshop":"Workshop","talents":"Talents","kit":"Kit","trophies":"Trophies"}

# Big number plus what it is made of. The smallest useful overview: where does my strength come from?
func _power_card() -> PanelContainer:
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel",Art.panel(Color("#2a2030"),Color("#d59a4a"),16,2))
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",4)
	card.add_child(column)
	var head := HBoxContainer.new()
	head.alignment = BoxContainer.ALIGNMENT_CENTER
	head.add_theme_constant_override("separation",10)
	column.add_child(head)
	head.add_child(_badge_picture(AtlasSkin.art("critical"),40))
	var name := _label(tr("COMBAT POWER"),20)
	name.autowrap_mode = TextServer.AUTOWRAP_OFF
	head.add_child(name)
	var number := _label(str(Power.total(data)),36)
	number.autowrap_mode = TextServer.AUTOWRAP_OFF
	number.add_theme_color_override("font_color",Color("#ffd257"))
	AtlasSkin.display(number)
	number.set_meta("power",true)
	head.add_child(number)
	var flow := HFlowContainer.new()
	flow.alignment = FlowContainer.ALIGNMENT_CENTER
	flow.add_theme_constant_override("h_separation",14)
	column.add_child(flow)
	var parts := Power.parts(data)
	for key in POWER_NAMES:
		var part := _label("%s %d" % [tr(String(POWER_NAMES[key])),int(parts[key])],16)
		part.autowrap_mode = TextServer.AUTOWRAP_OFF
		part.add_theme_color_override("font_color",Color("#e4d6c4") if int(parts[key])>0 else Color("#8d8494"))
		flow.add_child(part)
	return card
