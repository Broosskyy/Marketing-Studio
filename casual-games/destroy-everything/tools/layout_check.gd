# Layout check: opens every screen in EN and DE at normal and large interface size and reports
# visible controls that stick out of their window (text that does not wrap, rows that are too wide).
# Run under a display (font metrics):
# xvfb-run -a -s "-screen 0 1280x1024x24" godot --path . --rendering-driver opengl3 --resolution 360x780 --script res://tools/layout_check.gd
# Writes to the local user:// save of the machine it runs on (language / interface size).
# With "-- cutout=0,48,0,16" these pixels (left, top, right, bottom) stand for a camera cutout and
# a gesture bar.
# With "-- new" every screen opens with the save of a player after two wins: hardly any coins or gear,
# so hints like "low on scrap" show up that a richer save never sees.
# With "-- turn" the phone is turned after a screen has opened (browsers do that, the app stays upright),
# and only then the screen is measured.
# With "-- lang" it instead reports English words still visible on German screens.
# With "-- online" the online pages are checked instead, filled with example answers (tools/online_demo.gd).
extends SceneTree

var game
var n := 0
var cases: Array = []
var case_i := 0
var screen_i := 0
var wait := 0
var problems := 0
const SCREENS := ["menu","eater","eater_stage","eater_stage_lost","eater_mode_stage","eater_master","eater_master_won","mode_sheet","eater_run","eater_skills","eater_pause","eater_upgrade","eater_revive","eater_supply","dungeon","dungeon_relic","dungeon_run","weekly_boss","defense","defense_run","duel_handover","adventure_route","eater_result","eater_levelup","eater_first_win","workshop","workshop_master","shop","shop_forge","wardrobe","wardrobe_aura","wardrobe_master","hero","hero_skills","hero_chests","hero_found","hero_found_double","hero_better","forge_late","hero_inventory","talents","pass","pass_rounds","pass_round_done","wardrobe_crystal","wardrobe_emerald","collection","trophies","trophies_bosses","trophies_objects","records","settings","transfer","transfer_found","about","missions","missions_late","weekly_late","menu_daily","weekly","daily_challenges","rewards","mastery","career","login","event","rush","rush_run","daily_rush","classic","tower_defense","tower_defense_run","tower_defense_pause","tower_defense_result"]

var screens: Array = SCREENS
var lang_mode := false
var new_player := false
var turn := false
var upright := Vector2i.ZERO
var english_words: Dictionary = {}
var lang_hits: Dictionary = {}

const SafeArea = preload("res://core/safe_area.gd")
const OnlineDemo = preload("res://tools/online_demo.gd")

static func read_cutout(args: PackedStringArray) -> void:
	for arg in args:
		if arg.begins_with("cutout="):
			var parts := arg.trim_prefix("cutout=").split(",")
			SafeArea.forced = Vector4(float(parts[0]),float(parts[1]),float(parts[2]),float(parts[3]))

func _initialize():
	read_cutout(OS.get_cmdline_user_args())
	new_player = "new" in OS.get_cmdline_user_args()
	turn = "turn" in OS.get_cmdline_user_args()
	if "online" in OS.get_cmdline_user_args():
		screens = OnlineDemo.SCREENS.map(func(name): return "online_"+name)
	lang_mode = "lang" in OS.get_cmdline_user_args() or "lang_en" in OS.get_cmdline_user_args()
	if "lang_en" in OS.get_cmdline_user_args():
		cases.append(["en",1])
		_collect_german_words()
	elif lang_mode:
		cases.append(["de",1])
		_collect_english_words()
	else:
		for lang in ["en","de"]:
			for ui_size in [1,2]:
				cases.append([lang,ui_size])
	# "-- case=0" … "-- case=3" checks one language/size only, so the four can run side by side
	# (each with its own XDG_DATA_HOME).
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("case="):
			cases = [cases[clampi(int(arg.trim_prefix("case=")),0,cases.size()-1)]]
	game = load("res://main.tscn").instantiate()
	root.add_child(game)

# Words that occur in English source texts but in no German translation.
func _collect_english_words():
	var Localization = load("res://ui/localization.gd")
	var de_words := {}
	var en_list: Array = []
	var regex := RegEx.create_from_string("[A-Za-zÄÖÜäöüß]{4,}")
	for key in Localization.GERMAN.keys():
		for m in regex.search_all(str(Localization.GERMAN[key])):
			de_words[m.get_string().to_lower()] = true
		for m in regex.search_all(str(key)):
			en_list.append(m.get_string().to_lower())
	for w in en_list:
		if not de_words.has(w):
			english_words[w] = true
	# Names that stay English on purpose.
	for keep in ["world","eater","destroy","everything","destroyer","rush","online","boss","bosse","standard","phantom","frost","magma","combo","shop","level","prestige","pass","classic","english","deutsch","beta","expert","hardcore","kits","start","dungeon","elite","event","block","tower","defense","laser","tesla"]:
		english_words.erase(keep)

# Reverse check for English screens: words only found in German translations.
func _collect_german_words():
	var Localization = load("res://ui/localization.gd")
	var en_words := {}
	var de_list: Array = []
	var regex := RegEx.create_from_string("[A-Za-zÄÖÜäöüß]{4,}")
	for key in Localization.GERMAN.keys():
		for m in regex.search_all(str(key)):
			en_words[m.get_string().to_lower()] = true
		for m in regex.search_all(str(Localization.GERMAN[key])):
			de_list.append(m.get_string().to_lower())
	for w in de_list:
		if not en_words.has(w):
			english_words[w] = true
	for keep in ["kits","start","standard","phantom","frost","magma","overdrive"]:
		english_words.erase(keep)

func _scan_language(label: String):
	var regex := RegEx.create_from_string("[A-Za-zÄÖÜäöüß]{4,}")
	for node in game.find_children("*","Control",true,false):
		var c := node as Control
		if not c.is_visible_in_tree() or c.has_meta("foreign"):
			continue
		var raw = c.get("text")
		if raw==null or str(raw)=="":
			continue
		var shown: String = c.tr(str(raw)) if c.auto_translate_mode!=Node.AUTO_TRANSLATE_MODE_DISABLED else str(raw)
		# Names stay as they are.
		for m in regex.search_all(shown.replace("Godot Engine","")):
			if english_words.has(m.get_string().to_lower()):
				var key := shown.substr(0,70).replace("\n"," / ")
				if not lang_hits.has(key):
					lang_hits[key] = label
					print("ENGLISH %s [%s]: %s" % [label,m.get_string(),key])
				break

var restore_data: Dictionary = {}

func _close_all():
	if not restore_data.is_empty():
		game.data = restore_data
		restore_data = {}
	for w in game.find_children("*","AcceptDialog",true,false):
		w.hide()
	if game.eater_view.visible:
		game.eater_view.paused_run = false
		game.eater_view.pause_card.hide()
		game.eater_view.run.choosing = false
		game.eater_view.run.revive_offer = false
		game.eater_view.run.expedition_pending = false
		game.eater_view.run.settled = true
		game.eater_view.run.cancel()
		game.eater_view._hide_result_card()
		game.eater_view.hide()
	if game.online_view.visible:
		game.online_view.hide()
	if game.rush_view.visible:
		game.rush_view._leave()
	if game.td_view.visible:
		game.td_view._leave()
	if not game.menu_layer.visible:
		game._show_menu()

# After two won runs: the first coins and chests, no gear, nothing upgraded.
func _beginner(lang: String, ui_size: int) -> void:
	var fresh: Dictionary = game.Store.defaults()
	fresh.language = lang
	fresh.ui_size = ui_size
	fresh.coins = 24450
	fresh.eater_wins = 2
	fresh.eater_best = 34023
	fresh.eater_career.runs = 2
	fresh.hero.xp = 700
	fresh.hero.scrap = 16
	fresh.hero.crystals = 4
	fresh.hero.chests = 2
	fresh.hero.cores = 2
	fresh.destroyer_pass.xp = 50
	game.data = fresh
	game._refresh()

func _open(screen: String):
	if screen.begins_with("online_"):
		game.menu_layer.hide()
		OnlineDemo.show(game,screen.trim_prefix("online_"))
		return
	match screen:
		"eater": game._open_eater()
		"eater_stage","eater_stage_lost","eater_mode_stage":
			# A high stage with a rule of its own, asking for more power than the player has.
			for region in range(6):
				game.data.arena_levels[str(region)] = {"open":14,"stars":[3,3,3,2,2,3,3,1,2,2,3,2,1]}
			for mode in range(6,12):
				game.data.arena_levels[str(mode)] = {"open":7,"stars":[3,3,2,3,1,1]}
			game._open_eater()
			var pick: int = 13 if screen=="eater_mode_stage" else 5
			game.eater_view.region_picker.select(pick)
			game.eater_view._preview_region(pick)
			if screen=="eater_stage_lost":
				game.eater_view._start()
				game.eater_view.run.revive_available = false
				game.eater_view.run.hp = 0.0
				game.eater_view._process(0.05)
		"eater_master","eater_master_won":
			# After the last stage: two rules at once. Winning stage 20 opens them.
			var done: Array = []
			done.resize(20 if screen=="eater_master" else 19)
			done.fill(3)
			for region in range(6):
				game.data.arena_levels[str(region)] = {"open":done.size()+1,"stars":done.duplicate()}
			game._open_eater()
			game.eater_view.region_picker.select(5)
			game.eater_view._preview_region(5)
			if screen=="eater_master_won":
				game.eater_view._start()
				var last = game.eater_view.run
				last.running = false
				last.won = true
				last.score = 123456
				last.mass = 90
				game.eater_view._finish()
				game._settle_eater()
		"eater_skills":
			# Everything a long-time player sees at once: all skills, a shiny skin and an aura.
			game.data.hero.xp = game.Hero.level_xp(50)
			game.data.destroyer_pass.skin_mask = 15
			game.data.cosmetics.mech = "mech_gold"
			game.data.cosmetics.aura = "aura_hero"
			game.data.cosmetics.wins = {"mech_gold":10}
			game._open_eater()
			game.eater_view._start()
			var fight = game.eater_view.run
			fight.meteor_skill_cd = 0.4
			for n in range(5):
				fight.add_actor(fight.pos+Vector2.from_angle(float(n)*1.25)*190.0,24.0,260.0,1,n%3)
		"mode_sheet":
			for region in range(12):
				game.data.arena_levels[str(region)] = {"open":10 if region>5 else 14,"stars":[3,3,2,3,1,1]}
			game._open_eater()
			game.eater_view._open_mode_sheet()
		"eater_run":
			game._open_eater()
			game.eater_view._start()
		"eater_pause":
			game._open_eater()
			game.eater_view._start()
			game.eater_view._menu_pressed()
		"eater_upgrade":
			game._open_eater()
			game.eater_view._start()
			game.eater_view.run.choosing = true
			# Longest real option texts (plain, fusion, evolution).
			game.eater_view.run.offers.assign([1,12,14])
			game.eater_view._show_choices()
		"eater_revive":
			game._open_eater()
			game.eater_view._start()
			game.eater_view.run.revive_offer = true
			game.eater_view._show_revive()
		"adventure_route":
			game._open_eater()
			game.eater_view.region_picker.select(3)
			game.eater_view._start()
			var ar = game.eater_view.run
			ar.running = false
			ar.expedition_pending = true
			ar.expedition_clears = 1
			ar.score = 40000
			game.eater_view._finish()
		"eater_supply":
			game._open_eater()
			game.eater_view.region_picker.select(6)
			game.eater_view._start()
			var r = game.eater_view.run
			r.running = false
			r.expedition_pending = true
			r.expedition_clears = 2
			r.score = 90000
			game.eater_view._finish()
		"dungeon":
			game._open_eater()
			game.eater_view._pick_mode(11)
		"dungeon_run":
			game._open_eater()
			game.eater_view.region_picker.select(11)
			game.eater_view._start()
			var r = game.eater_view.run
			r.region = 3
			r.relics.assign([1,6,2,0])
			game.eater_view._refresh()
		"weekly_boss":
			game._open_eater()
			game.eater_view._pick_mode(12)
		"duel_handover":
			game._open_eater()
			game.eater_view.region_picker.select(15)
			game.eater_view._start()
			game.eater_view.run.score = 123456
			game.eater_view.run.running = false
			game.eater_view._finish()
		"defense":
			game._open_eater()
			game.eater_view._pick_mode(13)
		"defense_run":
			game._open_eater()
			game.eater_view.region_picker.select(13)
			game.eater_view._start()
			var dr = game.eater_view.run
			dr.defense_wave = 4
			dr.defense_parts = 3
			dr.pos = dr.defense_pads[1].p
			dr.defense_focus = 1
			dr.defense_pads[0].level = 3
			dr.defense_pads[1].level = 2
			game.eater_view._refresh()
		"dungeon_relic":
			game._open_eater()
			game.eater_view.region_picker.select(11)
			game.eater_view._start()
			var r = game.eater_view.run
			r.relics.assign([1,6])
			r.running = false
			r.expedition_pending = true
			r.expedition_clears = 2
			r.relic_offer.assign([2,4,0])
			r.score = 90000
			game.eater_view._finish()
		"eater_result":
			game._open_eater()
			game.eater_view._start()
			var r = game.eater_view.run
			r.running = false
			r.won = true
			r.score = 123456
			game.eater_view._finish()
		"eater_levelup":
			# A real settled win that lifts the hero from level 5 to 6.
			game.data.hero.xp = game.Hero.level_xp(6)-20
			game._open_eater()
			game.eater_view._start()
			var up = game.eater_view.run
			up.running = false
			up.won = true
			up.score = 98765
			up.mass = 90
			game.eater_view._finish()
			game._settle_eater()
		"eater_first_win":
			# The fullest card there is: first win, level up with a new skill, new modes, a long chain.
			_first_win()
		"event": game._open_event()
		"workshop","workshop_master":
			game.data.eater_workshop = [10,10,10,10,10] if screen=="workshop_master" else [10,9,6,4,3]
			game.data.eater_master = 37 if screen=="workshop_master" else 0
			if screen=="workshop_master":
				game.data.coins = 1234567
				game.data.hero.cores = 5
			game._open_workshop()
		"shop": game._open_shop()
		"shop_forge":
			game._open_shop()
			game._select_shop_page(1)
		"wardrobe":
			game.wardrobe_kind = "mech"
			game._open_wardrobe()
		"wardrobe_aura":
			game._open_wardrobe()
			game._select_wardrobe_kind("aura")
			game._try_look("aura_storm")
		"wardrobe_master":
			# The looks for master stages, tried on together.
			var masters: Array = []
			masters.resize(33)
			masters.fill(2)
			game.data.arena_levels["0"] = {"open":34,"stars":masters}
			game._open_wardrobe()
			game._select_wardrobe_kind("aura")
			game._try_look("aura_master")
			game._select_wardrobe_kind("mech")
			game._try_look("mech_master")
		"hero_skills":
			game._open_hero()
			game._select_hero_section(3)
		"hero_chests":
			game._open_hero()
			game._select_hero_section(1)
		"hero_found","hero_found_double","hero_better","forge_late":
			# Weeks later: an upgraded Epic, then a Legendary from a chest.
			var hero: Dictionary = game.data.hero
			hero.owned = [15,15,7] if screen!="hero_better" else [31,15,7]
			hero.gear = [2,3,2]
			for tier in range(4):
				for slot in range(3):
					hero.ranks[game.Hero.item_index(slot,tier)] = [10,9,10,7][tier] if (int(hero.owned[slot])&(1<<tier))!=0 else 0
			hero.sockets = [17,16,15]
			game.data.hero = game.Hero.clean(hero)
			game.data.hero.chests = 13
			if screen=="forge_late":
				game._open_shop()
				game._select_forge_slot(2)
				game._select_shop_page(1)
				return
			if screen!="hero_better":
				if screen=="hero_found": game.data.hero.gear = [3,3,2]
				game.last_loot = {"slot":0,"tier":3,"pity":true,"duplicate":false,"rank_up":false,"coins":2300,"scrap":46,"opened":14,"fresh":1,"levels":9,"was":37,"worn":true} if screen=="hero_found" else {"slot":1,"tier":2,"pity":false,"duplicate":true,"rank_up":true,"coins":300,"scrap":6,"opened":1,"fresh":0,"levels":1,"was":44,"worn":false}
			game._open_hero()
			if screen!="hero_better": game._select_hero_section(1)
		"hero_inventory":
			game._open_hero()
			game._select_hero_section(2)
		"hero": game._open_hero()
		"talents": game._open_talents()
		"pass": game._open_pass()
		"pass_rounds":
			game.data.destroyer_pass = game.Pass.clean({"season":1,"xp":3000,"claimed":(1<<30)-1,"bonus_xp":7950,"bonus_claimed":53})
			game._open_pass()
		"pass_round_done":
			game.data.destroyer_pass = game.Pass.clean({"season":1,"xp":3000,"claimed":(1<<30)-1,"bonus_xp":3000,"bonus_claimed":19})
			game._open_pass()
			game._claim_all_pass()
		"wardrobe_crystal","wardrobe_emerald":
			game.data.hero.crystals = 260
			game.data.destroyer_pass = game.Pass.clean({"season":1,"xp":3000,"claimed":(1<<30)-1,"bonus_xp":7950,"bonus_claimed":53})
			var set_name := String(screen).trim_prefix("wardrobe_")
			game._open_wardrobe()
			for kind in ["mech","blast","beam","aura"]:
				game._select_wardrobe_kind(kind)
				game._try_look(kind+"_"+set_name)
		"collection":
			game._open_collection()
			game._select_collection_tab(3)
		"trophies","trophies_bosses","trophies_objects":
			game.data.trophies = {"foe_0":993,"foe_1":4100,"foe_2":575,"foe_6":205,"foe_7":12000,"foe_9":44,"foe_3":9,"foe_5":193,"foe_8":82,"elite_0":41,"elite_1":1050,"elite_2":2,"boss_0":47,"boss_1":111,"boss_2":8,"boss_3":300,"boss_4":14,"prop_0":965,"prop_1":13350,"prop_2":1186,"prop_3":36017,"prop_4":40,"building":687,"truck":43,"vault":182}
			game._open_collection()
			game._select_collection_tab(["trophies","trophies_bosses","trophies_objects"].find(screen))
		"records": game._open_records()
		"settings": game._open_settings()
		"transfer": game._open_transfer()
		"about": game._open_about()
		"transfer_found":
			game._open_transfer()
			var other: Dictionary = game.data.duplicate(true)
			other.coins = 88000
			game.transfer_page.field.text = load("res://core/save_code.gd").encode(other)
			game.transfer_page._read(game.transfer_page.field.text)
		"missions": game._open_daily()
		"missions_late","weekly_late","menu_daily":
			# Weeks later: grown rewards, one mission nearly done, and the menu points at it.
			var won: Array = []
			won.resize(45)
			won.fill(3)
			game.data.arena_levels["0"] = {"open":46,"stars":won}
			game.data.eater_career.runs = 200
			# The day itself, not daily_sync: the prepared save may carry a later date than this computer.
			game.data.daily_day = game._day()
			var goals: Array = game.Store.Daily.goals(game._day())
			game.data.daily_counts = [goals[0],goals[1]-1,1]
			game.data.daily_claimed = [false,false,false]
			game.Store.weekly_sync(game.data,game._day())
			game.data.weekly.claimed = [false,false,false,false,false,false]
			game.data.weekly.bonus_claimed = false
			if screen=="missions_late": game._open_daily()
			elif screen=="weekly_late": game._open_weekly()
			else:
				game.next_goal_button.text = game.tr("TODAY: %s") % game._daily_label(1)+" • %d/%d" % [goals[1]-1,goals[1]]
		"weekly": game._open_weekly()
		"daily_challenges": game._open_daily_challenges()
		"rewards": game._open_reward_center()
		"mastery": game._open_mastery()
		"career": game._open_career()
		"login": game._open_login()
		"rush": game._open_rush()
		"rush_run":
			game._open_boss_rush()
			game.rush_view._start()
		"daily_rush": game._open_daily_rush()
		"classic": game._start_play()
		"tower_defense": game._open_tower_defense()
		"tower_defense_run":
			game._open_tower_defense()
			game.td_view._start()
			game.td_view.run.build(0,0)
			game.td_view.tap_world(game.td_view.run.towers[1].p)
		"tower_defense_pause":
			game._open_tower_defense()
			game.td_view._start()
			game.td_view.pause()
		"tower_defense_result":
			game._open_tower_defense()
			game.td_view._start()
			game.td_view.run.running = false
			game.td_view.run.won = true
			game.td_view.run.wave = 15
			game.td_view.announced = true
			game.td_view.report({"coins":3300,"xp":120,"stars":3,"opened":1},{"open":2,"stars":[3,0,0],"endless":[0,0,0],"wins":1})

func _first_win() -> void:
	var kept: Dictionary = game.data
	game.data = game.Store.defaults()
	game.data.language = kept.language
	game.data.ui_size = kept.ui_size
	game._open_eater()
	game.eater_view._start()
	var first = game.eater_view.run
	first.running = false
	first.won = true
	first.boss_spawned = true
	first.score = 35702
	first.mass = 90
	first.best_chain = 9
	first.tally = {"foe_0":160,"prop_0":420,"boss_0":1}
	game.eater_view._finish()
	restore_data = kept

func _inside_scroll(node: Node) -> bool:
	var p := node.get_parent()
	while p!=null:
		if p is ScrollContainer:
			return true
		p = p.get_parent()
	return false

var word_break := RegEx.create_from_string("[^\\s\\-–/•…]+")
var broken: Dictionary = {}

# A box too narrow for a word breaks it in the middle ("Reaktorwächt-er"). Looks into scroll areas as well.
func _scan_words(label: String) -> void:
	for node in game.find_children("*","Control",true,false):
		var c := node as Control
		if not (c is Label or c is Button) or not c.is_visible_in_tree() or c.size.x<=1.0 or int(c.get("autowrap_mode"))==TextServer.AUTOWRAP_OFF:
			continue
		var raw := str(c.get("text"))
		var shown: String = c.tr(raw) if c.auto_translate_mode!=Node.AUTO_TRANSLATE_MODE_DISABLED else raw
		var box := c.get_theme_stylebox("normal")
		var room := c.size.x-(box.get_minimum_size().x if box!=null else 0.0)
		var font := c.get_theme_font("font")
		for m in word_break.search_all(shown):
			var wide := font.get_string_size(m.get_string(),HORIZONTAL_ALIGNMENT_LEFT,-1,c.get_theme_font_size("font_size")).x
			if wide>room+1.0:
				var key := "%s|%s" % [label,m.get_string()]
				if not broken.has(key):
					broken[key] = true
					problems += 1
					print("BROKEN WORD %s %s: %.0f > %.0f in \"%s\"" % [label,m.get_string(),wide,room,shown.substr(0,50).replace("\n"," / ")])

func _scan(label: String):
	_scan_words(label)
	var reported := 0
	for node in game.find_children("*","Control",true,false):
		var c := node as Control
		if not c.is_visible_in_tree() or _inside_scroll(c) or c.size.x<=0 or c.is_in_group(SafeArea.BEHIND):
			continue
		var bounds: Rect2 = c.get_viewport().get_visible_rect()
		if c.get_viewport()==root and c.get_canvas_layer_node()==null:
			bounds = Rect2(game._usable_rect())
		var r := c.get_global_rect()
		# A label that is popping for a moment (score jump) counts with its resting size.
		if not c.scale.is_equal_approx(Vector2.ONE):
			r = Rect2(r.get_center()-c.size*0.5,c.size)
		if r.position.x < bounds.position.x-2.0 or r.end.x > bounds.end.x+2.0 or r.position.y < bounds.position.y-2.0 or r.end.y > bounds.end.y+2.0:
			var text: String = str(c.get("text")) if c.get("text")!=null else ""
			print("OVERFLOW %s %s %s x=[%.0f..%.0f] y=[%.0f..%.0f] bound=%s %s" % [label,c.get_class(),c.name,r.position.x,r.end.x,r.position.y,r.end.y,bounds.size,text.substr(0,60)])
			reported += 1
			problems += 1
			if reported>=6:
				return
		# Text that an area cuts off (the arena cuts everything that hangs over its edge).
		if (c is Label or c is Button) and str(c.get("text")).strip_edges()!="":
			var around := c.get_parent()
			while around!=null and not (around is Control and (around as Control).clip_contents):
				around = around.get_parent()
			if around!=null:
				var area := (around as Control).get_global_rect().grow(2.0)
				if r.size.y>0.0 and not area.encloses(r):
					print("CUT OFF %s %s y=[%.0f..%.0f] area=[%.0f..%.0f] %s" % [label,c.name,r.position.y,r.end.y,area.position.y,area.end.y,str(c.get("text")).substr(0,50)])
					reported += 1
					problems += 1
	for w in game.find_children("*","AcceptDialog",true,false):
		if w.visible:
			var main_rect: Rect2 = root.get_visible_rect()
			# The title bar sits above the window itself.
			var usable: Rect2i = game._usable_rect()
			if w.position.x < -2 or w.position.x+w.size.x > int(main_rect.size.x)+2 or w.position.y-w.get_theme_constant("title_height")<usable.position.y-2 or w.position.y+w.size.y>usable.end.y+2:
				print("OVERFLOW %s dialog %s pos=%s size=%s screen=%s" % [label,w.title,w.position,w.size,main_rect.size])
				problems += 1

func _process(_d):
	n += 1
	if n<8:
		return false
	if n==8:
		upright = root.size
		# Self-test: a deliberately too-wide label must be reported, otherwise the window
		# metrics are not real (e.g. headless) and a clean result would mean nothing.
		var probe := Label.new()
		probe.text = "LAYOUT SELFTEST " + "W".repeat(200)
		game.add_child(probe)
		var before := problems
		_scan("selftest")
		var caught := problems>before
		problems = before
		probe.queue_free()
		print("LAYOUT selftest %s (viewport %s)" % ["ok" if caught else "FAILED",root.get_visible_rect().size])
		if not caught:
			problems += 1
		return false
	if wait>0:
		wait -= 1
		if turn and wait==6 and screen_i>1 and screen_i%2==0:
			root.size = Vector2i(upright.y,upright.x)
		return false
	if case_i>=cases.size():
		if lang_mode:
			print("LANG english texts: %d" % lang_hits.size())
		print("LAYOUT problems: %d" % problems)
		quit()
		return false
	var lang: String = cases[case_i][0]
	var ui_size: int = cases[case_i][1]
	if screen_i==0:
		game.data.language = lang
		game._change_language(1 if lang=="de" else 0)
		game._change_ui_size(ui_size)
		_close_all()
		screen_i = 1
		wait = 6
		return false
	var idx := screen_i-1
	if idx>=screens.size()*2:
		_close_all()
		case_i += 1
		screen_i = 0
		return false
	var screen: String = screens[idx/2]
	if idx%2==0:
		_close_all()
		if turn and root.size!=upright:
			root.size = upright
		if new_player:
			_beginner(lang,ui_size)
		_open(screen)
		wait = 45 if screen in ["eater_result","eater_levelup","eater_master_won"] else 14 if turn else 8
	else:
		if lang_mode:
			_scan_language(screen)
		else:
			_scan("%s/%s/%s" % [lang,"large" if ui_size==2 else "normal",screen])
	screen_i += 1
	return false
