extends Control
# Online pages: start (account, inbox, codes, cloud save), shop, friends, guild, fight (duel, lobby, live
# arena) and rankings with the world boss. Everything is picked from lists; nobody types an ID.
# The connection itself is core/online_client.gd. Pages are rebuilt from the last server answers.
signal closed
signal sound(kind: String)
signal boss_requested
signal gift_requested(id: int)
signal pay_requested(offer: Dictionary)
signal rules_opened

const SafeArea = preload("res://core/safe_area.gd")
const BuildInfo = preload("res://core/build_info.gd")
const Client = preload("res://core/online_client.gd")
const Cosmetics = preload("res://core/cosmetics.gd")
const Art = preload("res://ui/arcade_art.gd")
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const Look = preload("res://ui/cosmetic_art.gd")
const ArenaField = preload("res://ui/online_arena_field.gd")
const LiveLink = preload("res://core/live_link.gd")
const Clip = preload("res://core/clipboard.gd")
const NEUTRAL := Color("#34506e")
const CLAIM := Color("#e6bc69")
const SPEND := Color("#3d9bff")
const DANGER := Color("#d9534f")
const INK := Color("#eef4fa")
const SOFT := Color("#a9bdd6")
const GOLD := Color("#ffe39a")
const HOME := 0
const SHOP := 1
const FRIENDS := 2
const GUILD := 3
const FIGHT := 4
const RANKS := 5
const TABS := [["START","START"],["SHOP","SHOP"],["FRIENDS","FREUNDE"],["GUILD","GILDE"],["FIGHT","KAMPF"],["RANKINGS","RANGLISTEN"]]
const FIGHT_TABS := [["arena","LIVE ARENA","LIVE-ARENA"],["lobby","LOBBY","LOBBY"],["duel","DUEL","DUELL"]]
# mode, name (en, de), what it is (en, de), picture
const ARENA_MODES := [
	["coop","CO-OP","KOOP","Together against five waves and a boss, up to four players","Zusammen gegen fünf Wellen und einen Boss, bis zu vier Spieler","boss_overlord"],
	["pvp","ALL VS ALL","JEDER GEGEN JEDEN","90 seconds, first to eight knockouts wins","90 Sekunden, wer zuerst acht K.o. hat, gewinnt","player_mk4"],
	["tdm","2 VS 2","2 GEGEN 2","Blue against orange, ten knockouts win","Blau gegen Orange, zehn K.o. gewinnen","sentinel"]]
const BOARDS := [["arena_week","ARENA","ARENA"],["score_week","SCORE","PUNKTE"],["endless_day","DAILY RUN","TAGESLAUF"],["boss_rush_week","BOSS RUSH","BOSS RUSH"],["season","DUELS","DUELLE"],["guilds","GUILDS","GILDEN"]]
const REASONS := [["name","Name","Name"],["insult","Insult","Beleidigung"],["cheating","Cheating","Betrug"],["spam","Spam","Spam"],["other","Other","Sonstiges"]]
const BOSS_ART := ["colossus","sentinel","leviathan","frost_warden","magma_titan"]   # weekly region 0-4
const TOPICS := [["account","Account","Konto"],["purchase","Purchase","Kauf"],["bug","Bug","Fehler"],["idea","Idea","Idee"],["other","Other","Anderes"]]
# Places of the live arena (MAPS in online/arena.py): name and what to look out for.
const PLACES := {
	"scrapyard":["Scrapyard","Schrottplatz","Obstacles stop every shot.","Hindernisse stoppen jeden Schuss."],
	"magma":["Magma Forge","Magmaschmiede","Red circles erupt, also under foes!","Rote Kreise brechen aus, auch unter Gegnern!"],
	"frost":["Frost Foundry","Frostgießerei","Snow slows you down. Use your dash!","Schnee bremst dich. Nutze deinen Dash!"],
	"reactor":["Reactor Complex","Reaktorkomplex","The belts carry you along.","Die Laufbänder tragen dich mit."]}
# Quick signs instead of a chat: fixed words, the server only knows their number (SIGNS in online/arena.py).
const SIGN_WORDS := [["HELLO!","HALLO!"],["HELP!","HILFE!"],["COME HERE!","ZU MIR!"],["WELL DONE!","STARK!"]]
const SIGN_PAUSE_MS := 2200
const ERRORS_DE := {
	"Unknown arena":"Diesen Schauplatz gibt es nicht",
	"No connection":"Keine Verbindung zum Server","Invalid credentials":"Name oder Passwort stimmt nicht","Name unavailable":"Diesen Namen gibt es schon",
	"Name: 3-20 letters/numbers/underscore; password: 10-128 characters":"Name: 3–20 Buchstaben, Zahlen oder _ • Passwort: mindestens 10 Zeichen",
	"Sign in required":"Bitte melde dich an","Account suspended":"Dieses Konto ist gesperrt","Code not found":"Diesen Code gibt es nicht","Invalid code":"Das ist kein gültiger Code",
	"This code has expired":"Dieser Code ist abgelaufen","You already used this code":"Diesen Code hast du schon benutzt","This code has been used up":"Dieser Code wurde schon zu oft benutzt",
	"Already collected on another device":"Schon auf einem anderen Gerät abgeholt","This gift has expired":"Dieses Geschenk ist abgelaufen","Shop is closed":"Der Shop ist geschlossen",
	"Payment is still pending":"Die Zahlung ist noch nicht eingegangen","This purchase was cancelled":"Dieser Kauf wurde abgebrochen","Google Play does not know this purchase":"Google Play kennt diesen Kauf nicht",
	"This purchase belongs to another account":"Dieser Kauf gehört zu einem anderen Spielkonto","This purchase was already used":"Dieser Kauf gehört zu einem anderen Spielkonto","This purchase was refunded":"Dieser Kauf wurde erstattet",
	"Google cannot be reached right now":"Google ist gerade nicht erreichbar","Google Play purchase verification is not configured":"Käufe mit echtem Geld sind noch nicht freigeschaltet","Unknown product":"Dieses Angebot gibt es nicht mehr",
	"Purchases are not available yet":"Käufe mit echtem Geld sind noch nicht freigeschaltet","Already owned":"Das hast du schon","Limit reached for this offer":"Dieses Angebot hast du schon genutzt",
	"The price has changed, please look again":"Der Preis hat sich geändert, bitte schau nochmal","Player not found":"Spieler nicht gefunden","Guild full":"Die Gilde ist voll","Already in a guild":"Du bist schon in einer Gilde",
	"Links are not allowed here":"Links sind hier nicht erlaubt","Too many messages, please wait an hour":"Zu viele Nachrichten, bitte warte eine Stunde","Already collected":"Schon abgeholt",
	"Goal not reached yet":"Das Ziel ist noch nicht erreicht","Fight the world boss for your guild first":"Kämpfe zuerst für deine Gilde gegen den Weltboss","Maintenance, please try again later":"Wartung • bitte später nochmal",
	"Too many open requests":"Du hast schon 5 offene Anfragen","Guild name unavailable":"Diesen Gildennamen gibt es schon","Invalid guild name":"Gildenname: 3–24 Buchstaben, Zahlen, Leerzeichen, _ oder -",
	"Transfer leadership before leaving":"Gib zuerst die Leitung ab","No world boss attempts left today":"Heute sind keine Weltboss-Treffer mehr übrig",
	"Match already ended":"Dieses Duell ist schon vorbei","World boss already defeated this week":"Der Weltboss ist diese Woche schon besiegt","Friend request already exists":"Die Anfrage gibt es schon",
	"Lobby not found":"Diese Lobby gibt es nicht","Lobby full":"Die Lobby ist voll","Already in a lobby":"Du bist schon in einer Lobby","Player already in a lobby":"Der Spieler ist schon in einer Lobby",
	"Stop searching first":"Beende zuerst die Suche","Leave the lobby first":"Verlasse zuerst die Lobby","Host required":"Das darf nur der Host","No lobby":"Du bist in keiner Lobby",
	"Friendship required":"Dafür müsst ihr befreundet sein","Accepted friend required":"Dafür müsst ihr befreundet sein","Invitation required":"Dafür brauchst du eine Einladung oder den Code","Invitation limit":"Mehr Einladungen gehen gerade nicht",
	"Player already in matchmaking or a match":"Es läuft noch ein Duell oder eine Duellsuche","Already in an arena":"Du bist noch in einer Arena","Arena unavailable or already active":"Gerade ist keine Arena frei",
	"Arena requires two to four ready players; TDM requires four":"Alle müssen bereit sein; 2 gegen 2 braucht vier Spieler","Private duel requires exactly two ready players":"Für ein Duell müssen genau zwei Spieler da und bereit sein",
	"Live arenas need the dedicated server":"Live-Arenen gibt es auf diesem Server noch nicht",
	"The server restarts in a moment, please try again in a few minutes":"Der Server startet gleich neu • bitte in ein paar Minuten noch einmal","Server busy, please try again":"Der Server ist gerade voll • bitte noch einmal","The arena clock has stopped":"Die Arenen stehen gerade still • bitte in einer Minute noch einmal"}

var client: Node
var german := false
var save_provider: Callable
var save_applier: Callable
var wallet_provider: Callable
var billing: Node:
	set(value):
		billing = value
		billing.changed.connect(_billing_changed)
		billing.told.connect(_tell)
		billing.refused.connect(_failed)
		billing.unlocked.connect(func() -> void:
			sound.emit("purchase")
			if visible and current_page==SHOP:
				_load_page())
var current_page := 0
var fight_tab := "arena"
var board := "score_week"
var friends_only := false
var tabs: Array[Button] = []
var body: VBoxContainer
var scroll: ScrollContainer
var status: Label
var title: Label
var tab_grid: GridContainer
var close_button: Button
var endpoint: LineEdit
# Last answers per topic; a page shows what is there and asks for the rest.
var state: Dictionary = {}
var drafts: Dictionary = {}
var fields: Dictionary = {}
var actions: Array[Button] = []
var opened_person := 0
var reporting: Dictionary = {}
var recovery_code := ""
var app_code: Dictionary = {}
var confirm_action := ""
var confirm_until := 0
var poll: Timer
var arena_timer: Timer
var arena_field: Control
var arena_hud: Label
var arena_info: Label
var arena_pulse: ProgressBar
var arena_dash: ProgressBar
var arena_box: VBoxContainer
var arena_buttons: Dictionary = {}
var arena_hold: Dictionary = {}
var arena_signs: Button        # opens the four quick signs
var arena_sign_list: VBoxContainer
var arena_sign := -1           # goes out with the next step
var arena_signed := -SIGN_PAUSE_MS
var lobby_place := ""          # wish of the host, "" = surprise
var arena_seq := 0
var arena_closed := -1
var arena_result := false      # the last hit has been seen, the table may come
var arena_gift := false        # the server has put a reward into the inbox
var arena_elsewhere := false   # opened on a second device
var arena_search: Dictionary = {}
var search_label: Label
var search_since := 0
var link: Node
var match_data: Dictionary = {}
var lobby_data: Dictionary = {}
var arena_data: Dictionary = {}
var hp_bars: Array[ProgressBar] = []
var move_buttons: Array[Button] = []

func say(en: String, de: String) -> String:
	return de if german else en

# ---------- small building blocks ----------
func _text(parent: Container, value: String, points: int = 18, ink: Color = INK) -> Label:
	var label := Label.new()
	label.text = value
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.add_theme_font_size_override("font_size",maxi(points,17))
	label.add_theme_color_override("font_color",ink)
	parent.add_child(label)
	return label

func _head(parent: Container, en: String, de: String) -> Label:
	var label := _text(parent,say(en,de),23,GOLD)
	AtlasSkin.display(label)
	return label

func _card(accent: Color = Color("#33445f"), fill: Color = Color("#17253b")) -> VBoxContainer:
	var card := PanelContainer.new()
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.add_theme_stylebox_override("panel",Art.panel(fill,accent,16,2))
	body.add_child(card)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",8)
	card.add_child(column)
	return column

func _row(parent: Container) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",8)
	parent.add_child(row)
	return row

func _act(parent: Container, en: String, de: String, action: Callable, accent: Color = NEUTRAL, points: int = 19) -> Button:
	var button := Button.new()
	button.text = say(en,de)
	button.custom_minimum_size.y = 54
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.add_theme_font_size_override("font_size",points)
	button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Art.action(button,accent)
	button.pressed.connect(func() -> void:
		status.text = ""
		sound.emit("click"))
	button.pressed.connect(action)
	parent.add_child(button)
	actions.append(button)
	return button

func _small(button: Button, width: float = 118.0) -> Button:
	button.size_flags_horizontal = Control.SIZE_SHRINK_END
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	button.custom_minimum_size = Vector2(width,50)
	button.add_theme_font_size_override("font_size",17)
	return button

# What was typed survives a rebuild of the page.
func _entry(parent: Container, key: String, hint: String, secret: bool = false, limit: int = 0) -> LineEdit:
	var field := LineEdit.new()
	field.placeholder_text = hint
	field.secret = secret
	field.max_length = limit
	field.text = str(drafts.get(key,""))
	field.custom_minimum_size.y = 54
	field.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	field.add_theme_font_size_override("font_size",19)
	field.text_changed.connect(func(value: String) -> void: drafts[key] = value)
	parent.add_child(field)
	fields[key] = field
	return field

func _typed(key: String) -> String:
	return str(drafts.get(key,"")).strip_edges()

func _clear(keys: Array) -> void:
	for key in keys:
		drafts.erase(key)
		if is_instance_valid(fields.get(key)):
			fields[key].text = ""

func _check(parent: Container, key: String, text: String, preset: bool = false) -> CheckBox:
	var box := CheckBox.new()
	box.text = text
	box.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_font_size_override("font_size",17)
	box.custom_minimum_size.y = 50
	for style in ["normal","hover","pressed","hover_pressed"]:
		box.add_theme_stylebox_override(style,StyleBoxEmpty.new())
	box.add_theme_icon_override("unchecked",_box_icon(false))
	box.add_theme_icon_override("checked",_box_icon(true))
	box.button_pressed = drafts.get(key,preset)
	drafts[key] = box.button_pressed
	box.toggled.connect(func(on: bool) -> void: drafts[key] = on)
	parent.add_child(box)
	return box

func _box_icon(ticked: bool) -> Texture2D:
	return Art.texture('<svg xmlns="http://www.w3.org/2000/svg" width="34" height="34" viewBox="0 0 34 34"><rect x="3" y="3" width="28" height="28" rx="7" fill="%s" stroke="#a9bdd6" stroke-width="3"/>%s</svg>' % ["#3d9bff" if ticked else "#0f1a2b",'<path d="M10 17l5 6 10-12" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>' if ticked else ""])

func _picture(parent: Container, texture: Texture2D, extent: int) -> TextureRect:
	var picture := TextureRect.new()
	picture.texture = texture
	picture.custom_minimum_size = Vector2(extent,extent)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(picture)
	return picture

func _bar(parent: Container, value: float, goal: float, accent: Color, text: String) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.max_value = maxf(1.0,goal)
	bar.value = value
	bar.show_percentage = false
	bar.custom_minimum_size.y = 30
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_theme_stylebox_override("fill",Art.panel(accent.darkened(0.15),accent,8))
	parent.add_child(bar)
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size",17)
	label.add_theme_constant_override("outline_size",5)
	label.add_theme_color_override("font_outline_color",Color("#0b1424"))
	bar.add_child(label)
	label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return bar

func number(value: Variant) -> String:
	var digits := str(int(value))
	var result := ""
	while digits.length()>3:
		result = (("." if german else ",")+digits.right(3))+result
		digits = digits.left(-3)
	return digits+result

func date_text(stamp: Variant) -> String:
	var local := int(stamp)+int(Time.get_time_zone_from_system().get("bias",0))*60
	var d := Time.get_datetime_dict_from_unix_time(local)
	return "%02d.%02d. %02d:%02d" % [d.day,d.month,d.hour,d.minute] if german else "%02d/%02d %02d:%02d" % [d.month,d.day,d.hour,d.minute]

func _words(entry: Dictionary, key: String) -> String:
	return str(entry.get(key+("_de" if german else "_en"),""))

# Pictures of looks plus coins, crystals and scrap: the content of a gift or an offer.
func _content(parent: Container, entry: Dictionary, extent: int = 72) -> void:
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation",8)
	flow.add_theme_constant_override("v_separation",6)
	flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(flow)
	var items: Array = entry.get("items",[]).duplicate()
	items.sort_custom(func(a, b): return Cosmetics.ITEMS.has(a) and not Cosmetics.ITEMS.has(b))
	for id in items:
		if Cosmetics.ITEMS.has(id):
			var column := VBoxContainer.new()
			column.add_theme_constant_override("separation",0)
			flow.add_child(column)
			_picture(column,Look.picture(id,"player_mk3"),extent).size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			var name := _text(column,tr(String(Cosmetics.ITEMS[id].name)),17,SOFT)
			name.autowrap_mode = TextServer.AUTOWRAP_OFF
			name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		elif id=="supporter":
			var badge := _text(flow,say("Supporter badge","Unterstützer-Abzeichen"),17,GOLD)
			badge.autowrap_mode = TextServer.AUTOWRAP_OFF
		elif id==Cosmetics.PASS_PREMIUM:
			var pass_name := _text(flow,say("Premium looks in the Destroyer Pass","Premium-Looks im Destroyer Pass"),17,GOLD)
			pass_name.custom_minimum_size.x = 260
	for entry_name in [["coins","loot_coins"],["crystals","loot_crystals"],["scrap","loot_scrap"]]:
		var amount := int(entry.get(entry_name[0],0))
		if amount>0:
			var chip := _row(flow)
			_picture(chip,AtlasSkin.art(entry_name[1]),34)
			var label := _text(chip,"+"+number(amount),20,GOLD)
			label.autowrap_mode = TextServer.AUTOWRAP_OFF
	if flow.get_child_count()==0:
		parent.remove_child(flow)
		flow.queue_free()

# ---------- frame ----------
func _ready() -> void:
	if client==null:
		client = Client.new()
		add_child(client)
	var bg := ColorRect.new()
	bg.color = Color("#101b2c")
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.add_to_group(SafeArea.BEHIND)
	var frame := MarginContainer.new()
	add_child(frame)
	frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["top","bottom","left","right"]:
		frame.add_theme_constant_override("margin_"+side,12)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",8)
	frame.add_child(column)
	var top := _row(column)
	title = _text(top,"ONLINE",27,GOLD)
	AtlasSkin.display(title)
	var x := Button.new()
	x.icon = Art.close_icon()
	x.flat = true
	x.custom_minimum_size = Vector2(52,52)
	x.pressed.connect(_back)
	top.add_child(x)
	endpoint = LineEdit.new()
	endpoint.custom_minimum_size.y = 48
	endpoint.text = client.base
	endpoint.visible = BuildInfo.test_url()!=""
	endpoint.text_changed.connect(_endpoint_changed)
	column.add_child(endpoint)
	tab_grid = GridContainer.new()
	tab_grid.columns = 3
	tab_grid.add_theme_constant_override("h_separation",6)
	tab_grid.add_theme_constant_override("v_separation",6)
	column.add_child(tab_grid)
	for id in range(TABS.size()):
		var tab := Button.new()
		tab.custom_minimum_size.y = 50
		tab.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tab.add_theme_font_size_override("font_size",18)
		tab.pressed.connect(func() -> void: sound.emit("tab"))
		tab.pressed.connect(_select_page.bind(id))
		tab_grid.add_child(tab)
		tabs.append(tab)
	status = _text(column,"",18,GOLD)
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	scroll = ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(scroll)
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation",10)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(body)
	_build_arena(column)
	close_button = Button.new()
	close_button.custom_minimum_size.y = 58
	close_button.add_theme_font_size_override("font_size",22)
	Art.action(close_button,DANGER)
	close_button.pressed.connect(_back)
	column.add_child(close_button)
	client.busy_changed.connect(_set_busy)
	client.session_changed.connect(_session_changed)
	poll = Timer.new()
	poll.wait_time = 3.0
	add_child(poll)
	poll.timeout.connect(_poll)
	poll.start()
	arena_timer = Timer.new()
	arena_timer.wait_time = 0.15
	add_child(arena_timer)
	arena_timer.timeout.connect(_arena_poll)
	arena_timer.start()
	link = LiveLink.new()
	add_child(link)
	link.arrived.connect(_got_live)
	link.changed.connect(_link_changed)
	_select_page(0)

func open(language: String) -> void:
	german = language=="de"
	tab_grid.columns = 6 if size.x>size.y else 3
	close_button.text = say("CLOSE","SCHLIESSEN")
	arena_buttons.pulse.text = say("SHOCKWAVE","SCHOCKWELLE")
	arena_buttons.dash.text = "DASH"
	arena_buttons.leave.text = say("LEAVE","VERLASSEN")
	arena_field.words = {"go":say("GO!","LOS!"),"help":say("HELP!","HILFE!"),"wave":say("WAVE %d","WELLE %d"),"boss":"BOSS!",
		"signs":SIGN_WORDS.map(func(pair): return say(pair[0],pair[1])),"places":{}}
	for id in PLACES:
		arena_field.words.places[id] = [say(PLACES[id][0],PLACES[id][1]).to_upper(),say(PLACES[id][2],PLACES[id][3])]
	for i in range(SIGN_WORDS.size()):
		(arena_sign_list.get_child(i) as Button).text = say(SIGN_WORDS[i][0],SIGN_WORDS[i][1])
	show()
	client.send("/config",null,func(_code: int, _answer: Dictionary) -> void: _refresh(),true)
	_select_page(current_page)

func _back() -> void:
	_release_controls()
	_stop_search()
	app_code = {}
	drafts.erase("password")
	drafts.erase("proof")
	hide()
	closed.emit()

func _tell(en: String, de: String, good: bool = true) -> void:
	status.text = say(en,de)
	status.add_theme_color_override("font_color",Color("#9fe8b8") if good else Color("#ffb0a0"))

func error_text(message: String) -> String:
	if message.begins_with("Too many attempts"):
		return say("Too many attempts • please wait a few minutes","Zu viele Versuche • bitte warte ein paar Minuten")
	return str(ERRORS_DE.get(message,message)) if german else message

func _failed(answer: Dictionary) -> void:
	var text := error_text(str(answer.get("error","?")))
	_tell(text,text,false)

# Sends and shows errors; done(answer) only runs when it worked.
func _ask(path: String, payload: Variant, done: Callable, quiet: bool = false) -> void:
	client.send(path,payload,func(code: int, answer: Dictionary) -> void:
		if code==200:
			done.call(answer)
		elif not quiet or code==401:
			_failed(answer),quiet)

func _set_busy(busy: bool) -> void:
	for button in actions:
		if is_instance_valid(button) and not button.has_meta("off"):
			button.disabled = busy
	# The last message ("Collected!") stays readable while the page reloads.
	if busy and status.text=="":
		_tell("One moment…","Einen Moment…")
	elif not busy and status.text==say("One moment…","Einen Moment…"):
		status.text = ""

func _off(button: Button) -> Button:
	button.disabled = true
	button.set_meta("off",true)
	return button

func _endpoint_changed(value: String) -> void:
	client.sign_out()
	client.base = value.strip_edges().trim_suffix("/")
	state.clear()
	_refresh()

func _session_changed() -> void:
	if not client.signed_in():
		state.clear()
		match_data = {}
		lobby_data = {}
		arena_data = {}
		arena_search = {}
		arena_elsewhere = false
		arena_closed = -1
		_release_controls()
		if arena_field!=null:
			arena_field.update_state({})
	if visible:
		_refresh()

func _select_page(id: int) -> void:
	_release_controls()
	if id!=FIGHT:
		_stop_search()
	current_page = clampi(id,0,TABS.size()-1)
	opened_person = 0
	reporting = {}
	status.text = ""
	scroll.scroll_vertical = 0
	_refresh()
	if visible and client.available():
		_load_page()

# Fresh data for the page that is open.
func _load_page() -> void:
	if not client.signed_in():
		return
	match current_page:
		HOME:
			client.send("/me",null,func(_c: int, _a: Dictionary) -> void: _refresh(),true)
			_fetch("/inbox","inbox")
		SHOP:
			_ask("/shop",null,func(answer: Dictionary) -> void:
				state.shop = answer
				if billing!=null and str(answer.get("payments",""))=="google":
					billing.ask_prices(answer.get("products",[]).filter(func(offer): return offer.pay=="eur").map(func(offer): return offer.play_id))
				_refresh())
		FRIENDS:
			_fetch("/friends","friends")
			_fetch("/blocks","blocks")
		GUILD:
			_ask("/guild/home",null,func(answer: Dictionary) -> void:
				state.guild = answer
				_refresh()
				if not answer.get("guild") is Dictionary and not state.has("guild_list"):
					_find_guilds())
		FIGHT:
			_ask("/match/current",null,_got_match,true)
			_ask("/lobby/current",null,_got_lobby,true)
			if _live_offered():
				_ask("/arena/current",null,_got_arena,true)
				_ask("/arena/search",null,_got_search,true)
		RANKS:
			_fetch("/worldboss","boss")
			_load_board()

func _fetch(path: String, key: String) -> void:
	_ask(path,null,func(answer: Dictionary) -> void:
		state[key] = answer
		_refresh())

func _writing() -> bool:
	var focus := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	return focus is LineEdit and is_ancestor_of(focus)

func _refresh() -> void:
	if body==null:
		return
	var at := scroll.scroll_vertical
	actions.clear()
	fields.clear()
	search_label = null
	hp_bars.clear()
	move_buttons.clear()
	for child in body.get_children():
		body.remove_child(child)
		child.queue_free()
	for i in range(tabs.size()):
		tabs[i].text = say(TABS[i][0],TABS[i][1])+(" (%d)" % client.unread() if i==HOME and client.unread()>0 else "")
		Art.action(tabs[i],SPEND if i==current_page else NEUTRAL)
	title.text = "ONLINE • "+client.player_name if client.signed_in() and client.player_name!="" else "ONLINE"
	var in_arena: bool = current_page==FIGHT and fight_tab=="arena" and client.signed_in()
	# A running arena gets the whole page; X and LEAVE stay in reach.
	var fighting: bool = in_arena and not arena_data.is_empty() and not arena_result
	arena_box.visible = fighting
	tab_grid.visible = not fighting
	scroll.visible = not fighting
	close_button.visible = not fighting
	status.visible = not fighting
	if not client.available():
		_text(_card(),say("Online play needs a server address.","Für Online fehlt eine Serveradresse."),19)
	elif client.too_old():
		_build_update()
	elif recovery_code!="":
		_build_recovery()
	elif not client.signed_in() and current_page!=HOME:
		var card := _card()
		_text(card,say("Sign in to use this page. Your progress on this device stays as it is.","Melde dich an, um diese Seite zu nutzen. Dein Fortschritt auf diesem Gerät bleibt, wie er ist."),19)
		_act(card,"TO SIGN IN","ZUR ANMELDUNG",_select_page.bind(HOME),SPEND)
	elif not reporting.is_empty():
		_build_report()
	else:
		match current_page:
			HOME: _build_home()
			SHOP: _build_shop()
			FRIENDS: _build_friends()
			GUILD: _build_guild()
			FIGHT: _build_fight()
			RANKS: _build_ranks()
	if client.busy() and not bool(client.active.get("quiet",false)):
		_set_busy(true)
	scroll.set_deferred("scroll_vertical",at)

func _build_update() -> void:
	var card := _card(CLAIM)
	_head(card,"Please update the game","Bitte aktualisiere das Spiel")
	_text(card,say("The online pages need a newer version. Offline play keeps working and your progress stays.","Die Online-Seiten brauchen eine neuere Version. Offline kannst du weiterspielen, dein Fortschritt bleibt."),19)
	var url := str(client.update.get("url",""))
	if url.begins_with("https://"):
		_act(card,"UPDATE","AKTUALISIEREN",func() -> void: OS.shell_open(url),CLAIM)

# ---------- start ----------
func _build_home() -> void:
	var news: Variant = client.config.get("news",{})
	var news_text := str(news.get("de" if german else "en","")) if news is Dictionary else ""
	if news_text!="":
		_text(_card(CLAIM,Color("#2d2616")),news_text,19,GOLD)
	for event in client.running_events():
		var event_card := _card(CLAIM,Color("#2d2616"))
		_head(event_card,_words(event,"title"),_words(event,"title"))
		if _words(event,"text")!="":
			_text(event_card,_words(event,"text"),18)
		var line := say("until %s","bis %s") % date_text(event.ends)
		if int(event.get("coin_bonus",0))>0:
			line += " • "+say("+%d%% coins in World Eater","+%d %% Münzen in World Eater") % int(event.coin_bonus)
			if not client.signed_in():
				line += " "+say("(signed in)","(angemeldet)")
		_text(event_card,line,17,SOFT)
	if not client.signed_in():
		_build_sign_in()
		return
	_build_inbox()
	var code_card := _card()
	_head(code_card,"Redeem a code","Code einlösen")
	var code_row := _row(code_card)
	_entry(code_row,"code",say("Voucher code","Gutscheincode"),false,40)
	_small(_act(code_row,"REDEEM","EINLÖSEN",_redeem,SPEND),140)
	_build_cloud()
	_build_support()
	_build_account()

func _build_sign_in() -> void:
	var card := _card(SPEND)
	_head(card,"Sign in or create an account","Anmelden oder Konto erstellen")
	_text(card,say("Free, without an e-mail address. For cloud save, gifts, codes, friends and guilds.","Kostenlos und ohne E-Mail-Adresse. Für Cloud-Speicher, Geschenke, Codes, Freunde und Gilden."),17,SOFT)
	_entry(card,"name",say("Player name (3–20 letters, numbers, _)","Spielername (3–20 Buchstaben, Zahlen, _)"),false,20)
	_entry(card,"password",say("Password (at least 10 characters)","Passwort (mindestens 10 Zeichen)"),true,128)
	_check(card,"stay",say("Stay signed in on this device","Auf diesem Gerät angemeldet bleiben"),true)
	_act(card,"SIGN IN","ANMELDEN",_auth.bind("/login"),SPEND)
	_check(card,"rules",say("New here: I am at least 16 or my parents agree, and I follow the rules","Neu hier: Ich bin mindestens 16 oder meine Eltern sind einverstanden, und ich halte mich an die Regeln"))
	var row := _row(card)
	_act(row,"CREATE ACCOUNT","KONTO ERSTELLEN",_auth.bind("/register"))
	_act(row,"READ THE RULES","REGELN LESEN",_open_site.bind("/regeln"))
	var web := _card()
	_head(web,"Google or forgotten password","Google oder Passwort vergessen")
	if app_code.is_empty():
		_text(web,say("Both work on our website. Afterwards the game signs in by itself.","Beides geht auf unserer Webseite. Danach meldet sich das Spiel von selbst an."),17,SOFT)
		_act(web,"SIGN IN WITH THE WEBSITE","MIT WEBSEITE ANMELDEN",_start_app_code)
	else:
		_text(web,say("Enter this code on the website:","Gib diesen Code auf der Webseite ein:"),18)
		var code := _text(web,str(app_code.code),36,GOLD)
		code.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_act(web,"OPEN WEBSITE","WEBSEITE ÖFFNEN",_open_site.bind("/konto?code="+str(app_code.code).uri_encode()),SPEND)
		_act(web,"CANCEL","ABBRECHEN",func() -> void:
			app_code = {}
			_refresh())

func _auth(path: String) -> void:
	if path=="/register" and not drafts.get("rules",false):
		_tell("Please tick the box about age and rules first","Bitte setze zuerst den Haken bei Alter und Regeln",false)
		return
	var keep: bool = drafts.get("stay",true)
	var payload := {"name":_typed("name"),"password":str(drafts.get("password","")),"remember":keep}
	_clear(["password"])
	client.send(path,payload,func(code: int, answer: Dictionary) -> void:
		if code!=200:
			_failed(answer)
			return
		recovery_code = str(answer.get("recovery_code",""))
		_entered(str(answer.token),keep))

func _entered(value: String, keep: bool) -> void:
	client.player_name = ""
	client.set_session(value,keep)
	app_code = {}
	sound.emit("unlock")
	_tell("Welcome!","Willkommen!")
	_load_page()

func _build_recovery() -> void:
	var card := _card(CLAIM,Color("#2d2616"))
	_head(card,"Your recovery code","Dein Wiederherstellungscode")
	_text(card,say("We do not ask for an e-mail address. If you forget your password, only this code gets you back in. Write it down or take a screenshot.","Wir fragen nicht nach einer E-Mail-Adresse. Wenn du dein Passwort vergisst, kommst du nur mit diesem Code wieder hinein. Schreib ihn auf oder mach einen Screenshot."),19)
	var code := _text(card,recovery_code,28,GOLD)
	code.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var row := _row(card)
	_act(row,"COPY","KOPIEREN",func() -> void:
		_copy(recovery_code,"destroy-everything-recovery.txt"))
	_act(row,"I SAVED IT","ICH HABE IHN GESICHERT",func() -> void:
		recovery_code = ""
		_refresh(),CLAIM)

# Says what really happened: some browsers refuse to copy.
func _copy(text: String, file_name: String) -> void:
	Clip.copy(text,file_name,_copied)

func _copied(result: int) -> void:
	match result:
		Clip.COPIED: _tell("Copied","Kopiert")
		Clip.SAVED_AS_FILE: _tell("Copying is blocked here • saved as a text file","Kopieren geht hier nicht • als Textdatei gespeichert",false)
		_: _tell("Copying is not possible here • please write it down","Kopieren geht hier nicht • bitte schreib es ab",false)

func _start_app_code() -> void:
	_ask("/auth/device/start",{},func(answer: Dictionary) -> void:
		app_code = answer
		_refresh())

func _open_site(path: String) -> void:
	OS.shell_open(client.base+path)

func _build_inbox() -> void:
	var card := _card(CLAIM if client.unread()>0 else Color("#33445f"))
	_head(card,"Inbox","Postfach")
	var gifts: Array = state.get("inbox",{}).get("gifts",[])
	if gifts.is_empty():
		_text(card,say("Gifts and messages arrive here. Nothing right now.","Hier landen Geschenke und Nachrichten. Gerade ist nichts da."),17,SOFT)
	for gift in gifts:
		_text(card,_words(gift,"title"),20,GOLD)
		if _words(gift,"text")!="":
			_text(card,_words(gift,"text"),17)
		_content(card,gift)
		var has_gift: bool = not gift.get("items",[]).is_empty() or int(gift.get("coins",0))+int(gift.get("crystals",0))+int(gift.get("scrap",0))>0
		_act(card,"COLLECT" if has_gift else "MARK AS READ","ABHOLEN" if has_gift else "GELESEN",func() -> void: gift_requested.emit(int(gift.id)),CLAIM if has_gift else NEUTRAL)

# The game adds the content to the save and reports back (game/modes.gd).
func gift_done(code: int, answer: Dictionary, content: bool) -> void:
	if code==200:
		if content:
			sound.emit("gift")
			_tell("Collected!","Abgeholt!")
		_load_page()
	else:
		_failed(answer)

func _redeem() -> void:
	if _typed("code")=="":
		return
	_ask("/voucher/redeem",{"code":_typed("code")},func(answer: Dictionary) -> void:
		_clear(["code"])
		sound.emit("voucher")
		_tell("“%s” is in your inbox" % answer.title,"„%s“ liegt im Postfach" % answer.title)
		_load_page())

func _build_cloud() -> void:
	var card := _card()
	_head(card,"Cloud save","Cloud-Speicher")
	_text(card,say("Keeps a copy of your progress on the server, for a new phone for example.","Sichert eine Kopie deines Fortschritts auf dem Server, zum Beispiel für ein neues Handy."),17,SOFT)
	var row := _row(card)
	_act(row,"SAVE NOW","JETZT SICHERN",_cloud_upload)
	_act(row,"LOAD","LADEN",_cloud_download)

func _build_support() -> void:
	var card := _card()
	_head(card,"Help","Hilfe")
	if not state.get("support_open",false):
		_act(card,"WRITE TO SUPPORT","SUPPORT SCHREIBEN",func() -> void:
			state.support_open = true
			_refresh()
			_fetch("/support","support"))
		return
	for ticket in state.get("support",{}).get("tickets",[]):
		_text(card,str(ticket.subject)+" • "+{"open":say("waiting","wartet"),"answered":say("answered","beantwortet"),"closed":say("closed","geschlossen")}.get(str(ticket.status),""),19,GOLD)
		for message in ticket.messages:
			_text(card,(say("You: ","Du: ") if message.author=="player" else "Support: ")+str(message.text),17,INK if message.author=="player" else Color("#a8d8ff"))
		if ticket.unread:
			_ask("/support/seen",{"id":int(ticket.id)},func(_a: Dictionary) -> void: pass,true)
	var topic: int = drafts.get("topic",0)
	_act(card,"Topic: %s" % TOPICS[topic][1],"Thema: %s" % TOPICS[topic][2],func() -> void:
		drafts.topic = (topic+1)%TOPICS.size()
		_refresh())
	_entry(card,"subject",say("Subject","Betreff"),false,80)
	_entry(card,"message",say("Your message","Deine Nachricht"),false,1000)
	_act(card,"SEND","ABSENDEN",func() -> void:
		_ask("/support/new",{"topic":TOPICS[topic][0],"subject":_typed("subject"),"text":_typed("message")},func(_a: Dictionary) -> void:
			_clear(["subject","message"])
			_tell("Sent. The answer appears here.","Gesendet. Die Antwort erscheint hier.")
			_fetch("/support","support")),SPEND)

func _build_account() -> void:
	var card := _card()
	_head(card,"Account","Konto")
	var row := _row(card)
	_act(row,"WEBSITE","WEBSEITE",_open_site.bind("/konto"))
	_act(row,"SIGN OUT","ABMELDEN",_logout)
	if not state.get("danger",false):
		_act(card,"DELETE ACCOUNT …","KONTO LÖSCHEN …",func() -> void:
			state.danger = true
			_refresh())
		return
	_text(card,say("Removes your online account with everything in it. Progress on this device stays.","Entfernt dein Online-Konto mit allem darin. Der Fortschritt auf diesem Gerät bleibt."),17,SOFT)
	_entry(card,"proof",say("Password (Google accounts: your player name)","Passwort (Google-Konten: dein Spielername)"),true,128)
	_act(card,"DELETE FOR GOOD","ENDGÜLTIG LÖSCHEN",_delete_account,DANGER)

func _logout() -> void:
	client.send("/logout",{},func(_code: int, _answer: Dictionary) -> void:
		client.sign_out()
		_tell("Signed out","Abgemeldet"))

# Two taps for anything that replaces or deletes data; the second tap must come within 8 s.
func _confirmed(action: String) -> bool:
	var now := int(Time.get_unix_time_from_system())
	if confirm_action==action and now<=confirm_until:
		confirm_action = ""
		return true
	confirm_action = action
	confirm_until = now+8
	return false

func _cloud_upload() -> void:
	if not client.signed_in() or not save_provider.is_valid():
		return
	var save: Dictionary = save_provider.call()
	save.version = int(save.get("version",1))
	var force := confirm_action=="overwrite" and int(Time.get_unix_time_from_system())<=confirm_until
	if force:
		confirm_action = ""
	client.send("/save",{"data":save,"base_rev":client.cloud_rev,"device":OS.get_name(),"force":force},func(code: int, answer: Dictionary) -> void:
		if code==200:
			client.set_cloud_rev(int(answer.rev))
			_tell("Saved to the cloud (version %d)" % client.cloud_rev,"In der Cloud gesichert (Stand %d)" % client.cloud_rev)
		elif code==409 and answer.has("rev"):
			confirm_action = "overwrite"
			confirm_until = int(Time.get_unix_time_from_system())+8
			_tell("The cloud has another save from %s. Load it, or tap SAVE NOW again to overwrite it." % date_text(answer.get("saved",0)),"In der Cloud liegt ein anderer Stand vom %s. Lade ihn oder tippe nochmal JETZT SICHERN zum Überschreiben." % date_text(answer.get("saved",0)),false)
		else:
			_failed(answer))

func _cloud_download() -> void:
	if not client.signed_in():
		return
	if not _confirmed("load"):
		_tell("Tap again: replaces the progress on this device (a backup is kept)","Nochmal tippen: ersetzt den Fortschritt auf diesem Gerät (eine Sicherung bleibt)",false)
		return
	_ask("/save",null,func(answer: Dictionary) -> void:
		if answer.get("data")==null:
			_tell("No cloud save yet","Noch kein Cloud-Spielstand",false)
		elif not answer.data is Dictionary or not save_applier.is_valid() or not bool(save_applier.call(answer.data)):
			_tell("Cloud save could not be read • nothing changed","Cloud-Spielstand nicht lesbar • nichts geändert",false)
		else:
			client.set_cloud_rev(int(answer.rev))
			_tell("Cloud save loaded (version %d)" % client.cloud_rev,"Cloud-Spielstand geladen (Stand %d)" % client.cloud_rev))

func _delete_account() -> void:
	if not client.signed_in():
		return
	var proof := str(drafts.get("proof",""))
	if proof=="":
		_tell("Enter your password first","Gib zuerst dein Passwort ein",false)
		return
	if not _confirmed("delete"):
		_tell("Tap again to delete your online account for good","Nochmal tippen, um dein Online-Konto endgültig zu löschen",false)
		return
	_clear(["proof"])
	_ask("/account/delete",{"password":proof,"confirm":proof},func(_answer: Dictionary) -> void:
		client.sign_out()
		_tell("Online account deleted • progress on this device stays","Online-Konto gelöscht • Fortschritt auf diesem Gerät bleibt"))

# ---------- shop ----------
func _build_shop() -> void:
	var shop: Dictionary = state.get("shop",{})
	if shop.is_empty():
		_text(_card(),say("Loading offers…","Angebote werden geladen…"),18,SOFT)
		return
	if wallet_provider.is_valid():
		var wallet: Dictionary = wallet_provider.call()
		var purse := _row(_card())
		for entry in [["coins","loot_coins"],["crystals","loot_crystals"]]:
			_picture(purse,AtlasSkin.art(entry[1]),36)
			_text(purse,number(wallet.get(entry[0],0)),21,GOLD)
	if shop.get("test_payments",false):
		_text(_card(DANGER,Color("#33201f")),say("TEST SERVER: purchases here are only a test. No real money is charged.","TESTSERVER: Käufe sind hier nur ein Test. Es wird kein echtes Geld abgebucht."),18,Color("#ffc9b8"))
	if not shop.get("enabled",false) or shop.get("products",[]).is_empty():
		_text(_card(),say("There are no offers right now.","Gerade gibt es keine Angebote."),19,SOFT)
		return
	for offer in shop.products:
		var done: bool = offer.get("owned",false) or int(offer.get("left",1))<=0
		var card := _card(SPEND if not done else Color("#33445f"))
		var head := _row(card)
		_head(head,_words(offer,"title"),_words(offer,"title"))
		var badge := {"new":say("NEW","NEU"),"popular":say("POPULAR","BELIEBT"),"limited":say("LIMITED","BEGRENZT")}.get(str(offer.get("badge","")),"") as String
		if badge!="":
			var ribbon := _text(head,badge,17,CLAIM)
			ribbon.size_flags_horizontal = Control.SIZE_SHRINK_END
			ribbon.autowrap_mode = TextServer.AUTOWRAP_OFF
		if _words(offer,"text")!="":
			_text(card,_words(offer,"text"),17,SOFT)
		_content(card,offer,88)
		if int(offer.get("ends",0))>0:
			_text(card,say("until %s","bis %s") % date_text(offer.ends),17,SOFT)
		_build_price(card,offer,done,shop)
	if billing!=null and billing.available() and str(shop.get("payments",""))=="google":
		var again := _card()
		_text(again,say("New phone or a purchase is missing?","Neues Handy oder ein Kauf fehlt?"),17,SOFT)
		_act(again,"RESTORE PURCHASES","KÄUFE WIEDERHERSTELLEN",billing.restore)
	_text(_card(),say("Purchases change your look only, never your strength. Prices include VAT.","Käufe ändern nur dein Aussehen, nie deine Stärke. Preise inklusive Mehrwertsteuer."),17,SOFT)

func price_text(offer: Dictionary) -> String:
	match str(offer.pay):
		"eur":
			var amount := "%d.%02d" % [int(offer.price)/100,int(offer.price)%100]
			return amount.replace(".",",")+" €" if german else "€"+amount
		"coins": return number(offer.price)+" "+say("coins","Münzen")
		"crystals": return number(offer.price)+" "+say("crystals","Kristalle")
	return say("FREE","GRATIS")

func _build_price(card: Container, offer: Dictionary, done: bool, shop: Dictionary) -> void:
	if done:
		var text := ["OWNED","IM BESITZ"] if offer.get("owned",false) else ["ALREADY USED","SCHON GENUTZT"]
		_off(_act(card,text[0],text[1],func() -> void: pass))
		return
	var price := price_text(offer)
	if offer.pay=="eur":
		if shop.get("test_payments",false):
			_act(card,"TEST PURCHASE • "+price,"TESTKAUF • "+price,_buy_test.bind(offer),SPEND)
		elif str(shop.get("payments",""))=="google" and billing!=null:
			_build_google_price(card,offer,price,str(shop.get("account_tag","")))
		else:
			# The server does not sell for real money yet: show the price, promise nothing.
			_off(_act(card,price+" • NOT YET AVAILABLE",price+" • NOCH NICHT VERFÜGBAR",func() -> void: pass))
		return
	var wallet: Dictionary = wallet_provider.call() if wallet_provider.is_valid() else {}
	var button := _act(card,price,price,func() -> void: pay_requested.emit(offer),CLAIM if offer.pay=="free" else SPEND)
	if offer.pay!="free" and int(wallet.get(offer.pay,0))<int(offer.price):
		button.text += " • "+say("NOT ENOUGH","ZU WENIG")
		_off(button)

# Google's own price is the one that is charged, so it is the one on the button.
const GOOGLE_STATES := {
	"app":["ONLY IN THE ANDROID APP","NUR IN DER ANDROID-APP"],"pending":["PAYMENT PENDING","ZAHLUNG AUSSTEHEND"],
	"checking":["CHECKING PAYMENT…","ZAHLUNG WIRD GEPRÜFT …"],"unreachable":["GOOGLE PLAY NOT AVAILABLE","GOOGLE PLAY NICHT VERFÜGBAR"],
	"unknown":["NOT AVAILABLE RIGHT NOW","GERADE NICHT VERFÜGBAR"],"loading":["LOADING PRICE…","PREIS WIRD GELADEN …"]}

func _build_google_price(card: Container, offer: Dictionary, price: String, account_tag: String) -> void:
	var play_id := str(offer.get("play_id",""))
	var now: String = billing.offer_state(play_id)
	if now=="buy":
		var real := str(billing.prices[play_id].text)
		_act(card,"BUY • "+real,"KAUFEN • "+real,_buy_google.bind(offer,account_tag),SPEND)
		return
	var words: Array = GOOGLE_STATES.get(now,GOOGLE_STATES.unknown)
	var front := price+" • " if now=="app" else ""
	_off(_act(card,front+words[0],front+words[1],func() -> void: pass))

# The order goes to our server first: it knows whether the offer still exists and is not owned yet.
func _buy_google(offer: Dictionary, account_tag: String) -> void:
	_ask("/shop/order",{"product":offer.id,"price":int(offer.price)},func(order: Dictionary) -> void:
		billing.buy(str(order.play_id),account_tag))

func _billing_changed() -> void:
	if visible and current_page==SHOP and state.has("shop") and not _writing():
		_refresh()

func _buy_test(offer: Dictionary) -> void:
	_ask("/shop/order",{"product":offer.id,"price":int(offer.price)},func(order: Dictionary) -> void:
		_ask("/shop/test/complete",{"order":order.order},func(_answer: Dictionary) -> void:
			sound.emit("purchase")
			_tell("Test purchase done. The look is ready to wear.","Testkauf fertig. Der Look liegt im Kleiderschrank.")
			_load_page()))

# ---------- friends ----------
# One player: name, a short line, and a fold-out with everything that can be done.
func _person(card: Container, id: int, name: String, line: String, choices: Array, look: Variant = null) -> void:
	var row := _row(card)
	if look is Dictionary:
		_picture(row,Look.mech(str(look.get("mech","")),"player_mk3"),52)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",0)
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(column)
	_text(column,name,20)
	if line!="":
		_text(column,line,17,SOFT)
	if choices.is_empty():
		return
	if choices.size()==1:
		_small(_act(row,choices[0][0],choices[0][1],choices[0][2]),150)
		return
	_small(_act(row,"LESS" if opened_person==id else "MORE","WENIGER" if opened_person==id else "MEHR",func() -> void:
		opened_person = 0 if opened_person==id else id
		_refresh()))
	if opened_person!=id:
		return
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation",8)
	grid.add_theme_constant_override("v_separation",8)
	card.add_child(grid)
	for choice in choices:
		_act(grid,choice[0],choice[1],choice[2],DANGER if choice.size()>3 else NEUTRAL,17)

func _safety(id: int, name: String) -> Array:
	return [["REPORT","MELDEN",_report.bind("player",id,name)],["BLOCK","BLOCKIEREN",_do.bind("/block",{"player":id},"Blocked. This player cannot reach you any more.","Blockiert. Dieser Spieler erreicht dich nicht mehr."),true]]

# Simple action, then reload the page.
func _do(path: String, payload: Dictionary, en: String, de: String) -> void:
	_ask(path,payload,func(_answer: Dictionary) -> void:
		opened_person = 0
		_tell(en,de)
		_load_page())

func _build_friends() -> void:
	var add := _card(SPEND)
	_head(add,"Add a friend","Freund hinzufügen")
	var row := _row(add)
	_entry(row,"friend",say("Player name","Spielername"),false,20)
	_small(_act(row,"ADD","HINZUFÜGEN",_add_friend,SPEND),150)
	var everyone: Array = state.get("friends",{}).get("friends",[])
	var incoming := everyone.filter(func(f): return f.state=="incoming")
	if not incoming.is_empty():
		var asked := _card(CLAIM)
		_head(asked,"Friend requests","Freundschaftsanfragen")
		for friend in incoming:
			var line := _row(asked)
			_text(line,str(friend.name),20)
			_small(_act(line,"ACCEPT","ANNEHMEN",_do.bind("/friends/accept",{"player":int(friend.id)},"You are friends now","Ihr seid jetzt Freunde"),CLAIM),130)
			_small(_act(line,"NO","NEIN",_do.bind("/friends/remove",{"player":int(friend.id)},"Declined","Abgelehnt")),90)
	var list := _card()
	_head(list,"My friends","Meine Freunde")
	var friends := everyone.filter(func(f): return f.state!="incoming")
	if friends.is_empty():
		_text(list,say("No friends yet. Ask for the player name and add it above.","Noch keine Freunde. Frag nach dem Spielernamen und trag ihn oben ein."),17,SOFT)
	for friend in friends:
		var id := int(friend.id)
		var choices: Array = []
		if friend.state=="accepted":
			choices.append(["INVITE TO LOBBY","IN LOBBY EINLADEN",_invite.bind(id)])
		choices.append(["REMOVE","ENTFERNEN",_do.bind("/friends/remove",{"player":id},"Removed","Entfernt")])
		_person(list,id,str(friend.name),"" if friend.state=="accepted" else say("Request sent","Anfrage gesendet"),choices+_safety(id,str(friend.name)),friend.get("look",{}))
	var blocked: Array = state.get("blocks",{}).get("blocked",[])
	if not blocked.is_empty():
		var card := _card()
		_head(card,"Blocked","Blockiert")
		for player in blocked:
			_person(card,int(player.id),str(player.name),"",[["UNBLOCK","FREIGEBEN",_do.bind("/unblock",{"player":int(player.id)},"Unblocked","Freigegeben")]])

func _add_friend() -> void:
	_ask("/friends/search",{"name":_typed("friend")},func(answer: Dictionary) -> void:
		if not answer.get("found") is Dictionary:
			_tell("Player not found","Spieler nicht gefunden",false)
			return
		_clear(["friend"])
		_do("/friends/request",{"player":int(answer.found.id)},"Request sent to %s" % answer.found.name,"Anfrage an %s gesendet" % answer.found.name))

# Opens a lobby first when there is none.
func _invite(id: int) -> void:
	var send_invite := func() -> void:
		_ask("/lobby/invite",{"player":id},func(answer: Dictionary) -> void:
			_got_lobby(answer)
			fight_tab = "lobby"
			_select_page(FIGHT)
			_tell("Invitation sent","Einladung gesendet"))
	_ask("/lobby/current",null,func(answer: Dictionary) -> void:
		if answer.get("lobby") is Dictionary:
			send_invite.call()
		else:
			_ask("/lobby/create",{},func(_a: Dictionary) -> void: send_invite.call()))

func _report(kind: String, id: int, name: String) -> void:
	reporting = {"kind":kind,"id":id,"name":name}
	_refresh()

func _build_report() -> void:
	var card := _card(DANGER)
	_head(card,"Report “%s”" % reporting.name,"„%s“ melden" % reporting.name)
	_text(card,say("What is wrong? We check every report.","Was stimmt nicht? Wir prüfen jede Meldung."),18)
	for reason in REASONS:
		_act(card,reason[1],reason[2],func() -> void:
			var payload := {"kind":reporting.kind,"target":int(reporting.id),"reason":reason[0]}
			reporting = {}
			_do("/report",payload,"Thank you, we will check it","Danke, wir prüfen das"))
	_act(card,"CANCEL","ABBRECHEN",func() -> void:
		reporting = {}
		_refresh(),SPEND)

# ---------- guild ----------
func _find_guilds() -> void:
	_ask("/guild/find",{"name":_typed("guild_search")},func(answer: Dictionary) -> void:
		state.guild_list = answer.guilds
		_refresh())

func _build_guild() -> void:
	if not state.has("guild"):
		_text(_card(),say("Loading…","Wird geladen…"),18,SOFT)
	elif state.guild.get("guild") is Dictionary:
		_build_my_guild(state.guild)
	else:
		_build_guild_search(state.guild)

func _build_guild_search(home: Dictionary) -> void:
	if home.get("asked") is Dictionary:
		_text(_card(CLAIM),say("You asked to join “%s”. The guild decides now.","Du hast bei „%s“ angefragt. Jetzt entscheidet die Gilde.") % home.asked.name,19)
	var search := _card(SPEND)
	_head(search,"Find a guild","Gilde finden")
	var row := _row(search)
	_entry(row,"guild_search",say("Name (empty = all)","Name (leer = alle)"),false,24)
	_small(_act(row,"SEARCH","SUCHEN",_find_guilds,SPEND),130)
	for guild in state.get("guild_list",[]):
		var line := "%d/%d" % [int(guild.members),int(guild.size)]+(" • "+say("on request","mit Anfrage") if guild.approval else "")
		_person(search,int(guild.id),str(guild.name),line+("\n"+str(guild.about) if str(guild.about)!="" else ""),[["ASK","ANFRAGEN",_join_guild.bind(int(guild.id))] if guild.approval else ["JOIN","BEITRETEN",_join_guild.bind(int(guild.id))]])
	var found := _card()
	_head(found,"Found your own guild","Eigene Gilde gründen")
	var create := _row(found)
	_entry(create,"guild_name",say("Guild name (3–24)","Gildenname (3–24)"),false,24)
	_small(_act(create,"FOUND","GRÜNDEN",func() -> void:
		_ask("/guild/create",{"name":_typed("guild_name")},func(_a: Dictionary) -> void:
			_clear(["guild_name"])
			sound.emit("unlock")
			_tell("Guild founded!","Gilde gegründet!")
			_load_page())),130)

func _join_guild(id: int) -> void:
	_ask("/guild/join",{"id":id},func(answer: Dictionary) -> void:
		if answer.get("asked",false):
			_tell("Request sent","Anfrage gesendet")
		else:
			sound.emit("unlock")
			_tell("Welcome to the guild!","Willkommen in der Gilde!")
		_load_page())

func _build_my_guild(home: Dictionary) -> void:
	var guild: Dictionary = home.guild
	var officer: bool = guild.role!="member"
	var head := _card(SPEND)
	_head(head,str(guild.name),str(guild.name))
	if str(guild.about)!="":
		_text(head,str(guild.about),18)
	var week: Dictionary = home.week
	var goals := _card(CLAIM if true in week.ready else Color("#33445f"))
	_head(goals,"Guild goal this week","Gildenziel der Woche")
	_text(goals,say("All world boss damage of the guild counts.","Jeder Weltboss-Schaden der Gilde zählt."),17,SOFT)
	for i in range(week.goals.size()):
		_bar(goals,float(week.damage),float(week.goals[i]),CLAIM if week.ready[i] else SPEND,"%s / %s" % [number(mini(int(week.damage),int(week.goals[i]))),number(week.goals[i])])
		var line := _row(goals)
		_content(line,week.rewards[i],40)
		if week.claimed[i]:
			_small(_off(_act(line,"COLLECTED","ABGEHOLT",func() -> void: pass)),140)
		else:
			var claim := _small(_act(line,"COLLECT","ABHOLEN",_claim_week.bind("/guild/week/claim",i),CLAIM if week.ready[i] else NEUTRAL),140)
			if not week.ready[i]:
				_off(claim)
	for asked in home.get("requests",[]):
		var request_card := _card(CLAIM)
		_text(request_card,say("%s wants to join","%s möchte beitreten") % asked.name,20)
		var answer_row := _row(request_card)
		_act(answer_row,"ACCEPT","ANNEHMEN",_do.bind("/guild/accept",{"player":int(asked.id)},"Accepted","Aufgenommen"),CLAIM)
		_act(answer_row,"DECLINE","ABLEHNEN",_do.bind("/guild/decline",{"player":int(asked.id)},"Declined","Abgelehnt"))
	var wall := _card()
	_head(wall,"Board","Pinnwand")
	var write := _row(wall)
	_entry(write,"post",say("Write to your guild","Schreib deiner Gilde"),false,200)
	_small(_act(write,"SEND","SENDEN",func() -> void:
		if _typed("post")=="": return
		_ask("/guild/post",{"text":_typed("post")},func(_a: Dictionary) -> void:
			_clear(["post"])
			_load_page()),SPEND),120)
	for post in home.posts:
		var own: bool = int(post.player)==int(guild.you)
		var choices: Array = []
		if own or officer:
			choices.append(["DELETE","LÖSCHEN",_do.bind("/guild/post/delete",{"id":int(post.id)},"Deleted","Gelöscht")])
		if not own:
			choices.append(["REPORT","MELDEN",_report.bind("post",int(post.id),str(post.name))])
		_person(wall,-int(post.id),str(post.text),"%s • %s" % [post.name,date_text(post.at)],choices)
	var roster := _card()
	_head(roster,"Members (%d)" % home.roster.size(),"Mitglieder (%d)" % home.roster.size())
	for member in home.roster:
		var id := int(member.id)
		var role := {"leader":say("Leader","Leitung"),"officer":say("Officer","Offizier"),"member":say("Member","Mitglied")}.get(str(member.role),"") as String
		var choices: Array = []
		if id!=int(guild.you):
			if guild.role=="leader" and member.role=="member":
				choices.append(["PROMOTE","BEFÖRDERN",_do.bind("/guild/promote",{"player":id},"Promoted","Befördert")])
			if guild.role=="leader" and member.role=="officer":
				choices.append(["DEMOTE","ABSTUFEN",_do.bind("/guild/demote",{"player":id},"Demoted","Abgestuft")])
			if officer and member.role=="member":
				choices.append(["REMOVE","ENTFERNEN",_do.bind("/guild/kick",{"player":id},"Removed","Entfernt")])
			choices += _safety(id,str(member.name))
		_person(roster,id,str(member.name),role+" • "+say("damage ","Schaden ")+number(member.get("damage",0))+(" • "+say("active today","heute aktiv") if member.active_today else ""),choices,member.get("look",{}))
	if guild.role=="leader":
		var settings := _card()
		_head(settings,"Settings","Einstellungen")
		if not drafts.has("about"):
			drafts.about = str(guild.about)
			drafts.approval = bool(guild.approval)
		_entry(settings,"about",say("Short description (120)","Kurze Beschreibung (120)"),false,120)
		_check(settings,"approval",say("New members need approval","Neue Mitglieder brauchen eine Zusage"),bool(guild.approval))
		_act(settings,"SAVE","SPEICHERN",func() -> void: _do("/guild/settings",{"about":_typed("about"),"approval":bool(drafts.approval)},"Saved","Gespeichert"))
	else:
		_act(_card(),"REPORT GUILD","GILDE MELDEN",_report.bind("guild",int(guild.id),str(guild.name)))
	_act(_card(),"LEAVE GUILD","GILDE VERLASSEN",func() -> void:
		if not _confirmed("leave_guild"):
			_tell("Tap again to leave","Nochmal tippen zum Verlassen",false)
			return
		drafts.erase("about")
		state.erase("guild_list")
		_do("/guild/leave",{},"You left the guild","Du hast die Gilde verlassen"))

func _claim_week(path: String, tier: int) -> void:
	_ask(path,{"tier":tier},func(_answer: Dictionary) -> void:
		sound.emit("tier")
		_tell("The reward is in your inbox","Die Belohnung liegt im Postfach")
		client.send("/me",null,func(_c: int, _a: Dictionary) -> void: _refresh(),true)
		_load_page())

# ---------- fight ----------
func _build_fight() -> void:
	var row := _row(body)
	for entry in FIGHT_TABS:
		var tab := _act(row,entry[1],entry[2],func() -> void:
			fight_tab = entry[0]
			_release_controls()
			_refresh()
			_load_page(),SPEND if fight_tab==entry[0] else NEUTRAL,17)
		# Something waits on another tab: an invitation or the own turn.
		if entry[0]=="lobby" and not state.get("invites",[]).is_empty():
			tab.text += " (%d)" % state.invites.size()
		elif entry[0]=="duel" and _my_turn():
			tab.text += " (1)"
	match fight_tab:
		"duel": _build_duel()
		"lobby": _build_lobby()
		"arena":
			_build_live()

func _got_match(answer: Dictionary) -> void:
	var next: Dictionary = answer.match if answer.get("match") is Dictionary else {}
	var changed := next!=match_data
	match_data = next
	if changed and current_page==FIGHT and not _writing():
		_refresh()

func _my_turn() -> bool:
	return match_data.get("status","")=="active" and match_data.get("you",-1)==match_data.get("next",-2)

func _build_duel() -> void:
	var running: bool = match_data.get("status","") in ["active","waiting"]
	if match_data.is_empty() or not running:
		var card := _card(SPEND)
		if match_data.get("status","")=="done":
			var result := say("DRAW","UNENTSCHIEDEN") if match_data.get("winner")==null else say("VICTORY!","SIEG!") if match_data.winner==match_data.you else say("DEFEAT","NIEDERLAGE")
			_head(card,result,result)
		_head(card,"Duel for ranking points","Duell um Ranglistenpunkte")
		_text(card,say("Turn by turn: ATTACK hits, GUARD halves the next hit, CHARGE makes your next attack stronger.","Zug um Zug: ANGRIFF trifft, BLOCK halbiert den nächsten Treffer, LADEN verstärkt deinen nächsten Angriff."),17,SOFT)
		_act(card,"FIND OPPONENT","GEGNER SUCHEN",func() -> void: _ask("/match/find",{},_got_match),SPEND,22)
	if match_data.is_empty() or match_data.get("status","")=="cancelled":
		return
	var fight := _card()
	var names := [str(match_data.get("name_a","–")),str(match_data.get("name_b","–"))]
	var stage := _row(fight)
	stage.alignment = BoxContainer.ALIGNMENT_CENTER
	for i in range(2):
		var look: Dictionary = match_data.get("look_a" if i==0 else "look_b",{})
		var mech := _picture(stage,Look.mech(str(look.get("mech","")),"player_mk3"),150)
		mech.flip_h = i==1
		mech.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if names[i]=="":
			names[i] = "?"
			mech.modulate = Color(0,0,0,0.5)
		elif int(match_data.get("hp_a" if i==0 else "hp_b",0))<=0:
			mech.modulate = Color(0.4,0.4,0.45)
		if i==0:
			var versus := _text(stage,"VS",34,CLAIM)
			versus.autowrap_mode = TextServer.AUTOWRAP_OFF
			versus.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			AtlasSkin.display(versus)
	for i in range(2):
		var hp := int(match_data.get("hp_a" if i==0 else "hp_b",0))
		hp_bars.append(_bar(fight,hp,100,Color("#ff5d62") if i==1 else Color("#3fd174"),"%s • %d" % [names[i],hp]))
	if match_data.get("status","")=="waiting":
		_text(fight,say("Waiting for an opponent. You can close this page; the search goes on.","Warte auf einen Gegner. Du kannst die Seite schließen, die Suche läuft weiter."),18)
	elif match_data.get("status","")=="active":
		_text(fight,say("Your turn!","Du bist dran!") if _my_turn() else say("The opponent is thinking…","Der Gegner überlegt…"),22,GOLD)
		var last := {"attack":["Last move: attack","Letzter Zug: Angriff"],"guard":["Last move: guard","Letzter Zug: Block"],"charge":["Last move: charge","Letzter Zug: Laden"]}.get(str(match_data.get("last","")),[]) as Array
		if not last.is_empty():
			_text(fight,say(last[0],last[1]),17,SOFT)
		if match_data.get("private",false):
			_text(fight,say("Private duel • no ranking points","Privates Duell • keine Ranglistenpunkte"),17,SOFT)
	if not running:
		return
	var moves := _row(fight)
	for move in [["attack","ATTACK","ANGRIFF"],["guard","GUARD","BLOCK"],["charge","CHARGE","LADEN"]]:
		var button := _act(moves,move[1],move[2],_move.bind(move[0]),SPEND)
		if not _my_turn():
			_off(button)
		move_buttons.append(button)
	var end := _row(fight)
	if match_data.status=="active":
		_act(end,"OPPONENT GONE?","GEGNER WEG?",_match_command.bind("/match/timeout"),NEUTRAL,17)
	_act(end,"GIVE UP" if match_data.status=="active" else "STOP SEARCHING","AUFGEBEN" if match_data.status=="active" else "SUCHE BEENDEN",func() -> void:
		if match_data.status=="waiting" or _confirmed("forfeit"):
			_match_command("/match/leave")
		else:
			_tell("Tap again to give up","Nochmal tippen zum Aufgeben",false),NEUTRAL,17)

func _move(action: String) -> void:
	if _my_turn():
		_ask("/match/action",{"id":int(match_data.id),"turn":int(match_data.turn),"action":action},_got_match)

func _match_command(path: String) -> void:
	if match_data.has("id"):
		_ask(path,{"id":int(match_data.id)},_got_match)

func _got_lobby(answer: Dictionary) -> void:
	var next: Dictionary = answer.lobby if answer.get("lobby") is Dictionary else {}
	var changed: bool = next!=lobby_data or answer.get("invites",[])!=state.get("invites",[])
	lobby_data = next
	state.invites = answer.get("invites",[])
	if answer.get("arena_active",false) and arena_data.is_empty():
		fight_tab = "arena"
		_ask("/arena/current",null,_got_arena,true)
	elif changed and current_page==FIGHT and not _writing():
		_refresh()

func _build_lobby() -> void:
	for invite in state.get("invites",[]):
		var card := _card(CLAIM)
		_text(card,say("%s invites you","%s lädt dich ein") % invite.name,20)
		_act(card,"JOIN","BEITRETEN",func() -> void: _ask("/lobby/join",{"id":int(invite.id)},_got_lobby),CLAIM)
	if lobby_data.is_empty():
		var empty := _card(SPEND)
		_head(empty,"Play with friends","Mit Freunden spielen")
		_text(empty,say("Open a lobby for up to four players: private duel, everyone against everyone, 2 vs 2 or together against waves.","Öffne eine Lobby für bis zu vier Spieler: privates Duell, jeder gegen jeden, 2 gegen 2 oder zusammen gegen Wellen."),18)
		_act(empty,"OPEN LOBBY","LOBBY ÖFFNEN",func() -> void: _ask("/lobby/create",{},_got_lobby),SPEND,22)
		var code_card := _card()
		_head(code_card,"Join with a code","Mit Code beitreten")
		_text(code_card,say("The host sees a five-character code in the lobby. You do not have to be friends.","Der Host sieht in der Lobby einen Code mit fünf Zeichen. Ihr müsst dafür nicht befreundet sein."),17,SOFT)
		var code_row := _row(code_card)
		_entry(code_row,"lobby_code",say("Lobby code","Lobby-Code"),false,7)
		_small(_act(code_row,"JOIN","BEITRETEN",func() -> void:
			var code := _typed("lobby_code")
			if code=="":
				_tell("Enter the code first","Gib zuerst den Code ein",false)
				return
			_ask("/lobby/code",{"code":code},func(answer: Dictionary) -> void:
				_clear(["lobby_code"])
				_got_lobby(answer)
				_refresh()),SPEND),140)
		return
	var members: Array = lobby_data.members
	var host: bool = lobby_data.owner==lobby_data.you
	var card := _card(SPEND)
	_head(card,"Lobby • %d/4" % members.size(),"Lobby • %d/4" % members.size())
	var ready := false
	for member in members:
		if member.id==lobby_data.you:
			ready = int(member.ready)==1
		var line := _row(card)
		_picture(line,Look.mech(str(member.get("look",{}).get("mech","")),"player_mk3"),56)
		_text(line,str(member.name)+(" • Host" if member.id==lobby_data.owner else "")+" • "+(say("ready","bereit") if int(member.ready)==1 else say("not ready","nicht bereit")),20,Color("#9fe8b8") if int(member.ready)==1 else INK)
	if members.size()<4 and str(lobby_data.get("code",""))!="":
		var code_line := _row(card)
		_text(code_line,"Code: "+str(lobby_data.code),26,GOLD)
		_small(_act(code_line,"COPY","KOPIEREN",func() -> void:
			_copy(str(lobby_data.get("code","")),"destroy-everything-lobby.txt")),140)
	_act(card,"NOT READY" if ready else "READY","NICHT BEREIT" if ready else "BEREIT",func() -> void: _ask("/lobby/ready",{"ready":not ready},_got_lobby),NEUTRAL if ready else CLAIM)
	if host:
		var start := _card()
		_head(start,"Start (everyone ready)","Starten (alle bereit)")
		var wish := _place_name(lobby_place) if lobby_place!="" else say("Surprise","Überraschung")
		_act(start,"PLACE: %s" % wish.to_upper(),"SCHAUPLATZ: %s" % wish.to_upper(),func() -> void:
			var choices := [""]+PLACES.keys()
			lobby_place = choices[(choices.find(lobby_place)+1)%choices.size()]
			_refresh(),NEUTRAL,17)
		var grid := GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation",8)
		grid.add_theme_constant_override("v_separation",8)
		start.add_child(grid)
		_act(grid,"DUEL (2)","DUELL (2)",func() -> void: _ask("/lobby/start",{},func(answer: Dictionary) -> void:
			fight_tab = "duel"
			lobby_data = {}
			_got_match(answer)),SPEND)
		for mode in [["pvp","ALL VS ALL","JEDER GEGEN JEDEN"],["tdm","2 VS 2","2 GEGEN 2"],["coop","CO-OP","KOOP"]]:
			_act(grid,mode[1],mode[2],func() -> void: _ask("/lobby/arena",{"mode":mode[0]} if lobby_place=="" else {"mode":mode[0],"map":lobby_place},func(answer: Dictionary) -> void:
				fight_tab = "arena"
				_got_arena(answer)),SPEND,17)
		var invite_card := _card()
		_head(invite_card,"Invite friends","Freunde einladen")
		var friends: Array = state.get("friends",{}).get("friends",[]).filter(func(f): return f.state=="accepted" and not members.any(func(m): return m.id==f.id))
		if not state.has("friends"):
			_ask("/friends",null,func(answer: Dictionary) -> void:
				state.friends = answer
				_refresh(),true)
		if friends.is_empty():
			_text(invite_card,say("Add friends first on the FRIENDS page.","Füge zuerst auf der Seite FREUNDE jemanden hinzu."),17,SOFT)
		for friend in friends:
			_person(invite_card,int(friend.id),str(friend.name),"",[["INVITE","EINLADEN",func() -> void: _ask("/lobby/invite",{"player":int(friend.id)},func(answer: Dictionary) -> void:
				_got_lobby(answer)
				_tell("Invitation sent","Einladung gesendet"))]])
	_act(_card(),"LEAVE LOBBY","LOBBY VERLASSEN",func() -> void: _ask("/lobby/leave",{},func(_a: Dictionary) -> void:
		lobby_data = {}
		_refresh()
		_load_page()))

func _build_arena(column: Container) -> void:
	arena_box = VBoxContainer.new()
	arena_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	arena_box.size_flags_stretch_ratio = 6.0
	arena_box.hide()
	column.add_child(arena_box)
	arena_info = _text(arena_box,"",19,GOLD)
	arena_info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	arena_field = ArenaField.new()
	arena_field.sound.connect(func(kind: String) -> void: sound.emit(kind))
	arena_field.size_flags_vertical = Control.SIZE_EXPAND_FILL
	arena_box.add_child(arena_field)
	_build_signs()
	arena_hud = _text(arena_box,"",18)
	arena_hud.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var cooldowns := _row(arena_box)
	arena_pulse = _bar(cooldowns,0,7,SPEND,"")
	arena_dash = _bar(cooldowns,0,3,CLAIM,"")
	var controls := GridContainer.new()
	controls.columns = 3
	controls.add_theme_constant_override("h_separation",6)
	controls.add_theme_constant_override("v_separation",6)
	arena_box.add_child(controls)
	for key in ["pulse","dash","leave"]:
		var button := Button.new()
		button.custom_minimum_size = Vector2(60,72)
		arena_buttons[key] = button
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.add_theme_font_size_override("font_size",20)
		Art.action(button,NEUTRAL if key=="leave" else SPEND)
		if key=="leave":
			button.pressed.connect(func() -> void:
				# Closed here at once; the live connection may confirm it before the answer comes.
				var id := int(arena_data.get("id",-1))
				_ask("/arena/leave",{},func(_a: Dictionary) -> void:
					arena_closed = maxi(arena_closed,id)
					_close_arena("arena" if lobby_data.is_empty() else "lobby")))
		else:
			button.button_down.connect(_arena_hold.bind(key,true))
			button.button_up.connect(_arena_hold.bind(key,false))
		controls.add_child(button)

# A small button in the corner of the field; the four signs open above it.
func _build_signs() -> void:
	arena_sign_list = VBoxContainer.new()
	arena_sign_list.add_theme_constant_override("separation",6)
	arena_field.add_child(arena_sign_list)
	arena_sign_list.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	arena_sign_list.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	arena_sign_list.grow_vertical = Control.GROW_DIRECTION_BEGIN
	arena_sign_list.offset_right = -8
	arena_sign_list.offset_bottom = -72
	arena_sign_list.hide()
	for i in range(SIGN_WORDS.size()):
		var button := Button.new()
		button.custom_minimum_size = Vector2(150,44)
		button.add_theme_font_size_override("font_size",18)
		Art.action(button,SPEND)
		button.pressed.connect(_give_sign.bind(i))
		arena_sign_list.add_child(button)
	arena_signs = Button.new()
	arena_signs.icon = Art.bubble_icon()
	arena_signs.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	Art.action(arena_signs,NEUTRAL)
	arena_field.add_child(arena_signs)
	arena_signs.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	arena_signs.offset_left = -68
	arena_signs.offset_top = -64
	arena_signs.offset_right = -8
	arena_signs.offset_bottom = -8
	arena_signs.pressed.connect(func() -> void:
		arena_sign_list.visible = not arena_sign_list.visible
		sound.emit("click"))

func _give_sign(which: int) -> void:
	arena_sign_list.hide()
	if Time.get_ticks_msec()-arena_signed>=SIGN_PAUSE_MS and arena_data.get("status","")=="active" and arena_data.get("players",[]).size()>1:
		arena_sign = which
		arena_signed = Time.get_ticks_msec()

func _place_name(id: String) -> String:
	return say(PLACES[id][0],PLACES[id][1]) if PLACES.has(id) else ""

func _release_controls() -> void:
	arena_hold.clear()
	arena_sign = -1
	if arena_sign_list!=null:
		arena_sign_list.hide()
	if arena_field!=null:
		arena_field.release()

func _arena_hold(key: String, held: bool) -> void:
	arena_hold[key] = held

func _held(key: String, codes: Array) -> bool:
	return arena_hold.get(key,false) or codes.any(func(code): return Input.is_physical_key_pressed(code))

# The live connection runs while a fight can start or is running, and only then.
func _link_wanted() -> bool:
	return is_visible_in_tree() and current_page==FIGHT and client.signed_in() and _live_offered() and not arena_elsewhere \
		and (_searching() or not lobby_data.is_empty() or arena_data.get("status","")=="active")

func _live_offered() -> bool:
	return client.config.get("live_arena",true)==true

func _searching() -> bool:
	return arena_search.get("search") is Dictionary

func _process(_delta: float) -> void:
	if _link_wanted():
		link.start(client.base,client.token)
	elif link.wanted:
		link.stop()
	_search_clock()

func _search_clock() -> void:
	if is_instance_valid(search_label) and _searching():
		var seconds := floori((Time.get_ticks_msec()-search_since)/1000.0)
		search_label.text = "%d:%02d" % [floori(seconds/60.0),seconds%60]

func _link_changed() -> void:
	arena_timer.wait_time = 0.05 if link.usable() else 0.15
	if link.replaced:
		arena_elsewhere = true
		arena_data = {}
		arena_field.update_state({})
		_release_controls()
		_refresh()

# One step of steering: over the live connection, or as a normal request while there is none.
func _arena_poll() -> void:
	if not visible or current_page!=FIGHT or fight_tab!="arena" or not client.signed_in() or arena_data.get("status","")!="active":
		return
	if not link.usable() and client.busy():
		return
	var dx := float(int(_held("right",[KEY_D,KEY_RIGHT]))-int(_held("left",[KEY_A,KEY_LEFT])))
	var dy := float(int(_held("down",[KEY_S,KEY_DOWN]))-int(_held("up",[KEY_W,KEY_UP])))
	var way := Vector2(dx,dy).limit_length(1.0)+arena_field.stick as Vector2
	way = way.limit_length(1.0)
	arena_seq += 1
	var dash := _held("dash",[KEY_E])
	var step := {"id":int(arena_data.id),"seq":arena_seq,"x":snappedf(way.x,0.001),"y":snappedf(way.y,0.001),"attack":_held("attack",[KEY_SPACE]) or arena_field.target_in_range(),"pulse":_held("pulse",[KEY_Q]),"dash":dash}
	if arena_sign>=0:
		step["sign"] = arena_sign
		arena_sign = -1
	arena_field.steered(arena_seq,way,dash)
	if link.usable():
		link.send(step)
	else:
		client.send("/arena/input",step,func(code: int, answer: Dictionary) -> void:
			if code==200:
				_got_arena(answer),true)

func _got_live(arena: Dictionary) -> void:
	_got_arena({"arena":arena if not arena.is_empty() else null})

func _got_arena(answer: Dictionary) -> void:
	var next: Dictionary = answer.arena if answer.get("arena") is Dictionary else {}
	if arena_elsewhere:
		return
	# What was left or closed here stays closed, also when an older answer still talks about it.
	if not next.is_empty() and int(next.id)<=arena_closed:
		next = {}
	# The server forgets a finished arena after two minutes; the result stays until it is closed.
	if next.is_empty() and arena_data.get("status","")=="done":
		return
	if not next.is_empty() and next.id==arena_data.get("id",-1) and int(next.get("tick",0))<int(arena_data.get("tick",0)):
		return
	var fresh: bool = next.get("id",-1)!=arena_data.get("id",-1)
	var was := str(arena_data.get("status",""))
	arena_data = next
	arena_field.update_state(arena_data)
	if fresh:
		arena_seq = 0
		arena_result = false
		arena_gift = false
		if not arena_data.is_empty():
			arena_search = {}
			if arena_data.status=="done":
				arena_result = true
			if current_page==FIGHT:
				fight_tab = "arena"
		_refresh()
	elif was=="active" and arena_data.get("status","")=="done":
		_arena_over()
	if fresh and was=="active" and arena_data.is_empty():
		_release_controls()
		_tell("This arena is gone: the server was restarted. It does not count.","Diese Arena gibt es nicht mehr: Der Server wurde neu gestartet. Sie zählt nicht.",false)
	if arena_data.is_empty():
		return
	_arena_words()

func _arena_words() -> void:
	var mode := str(arena_data.get("mode","pvp"))
	# Nobody to talk to when playing alone; after a sign there is a short pause.
	arena_signs.visible = arena_data.get("players",[]).size()>1 and arena_data.get("status","")=="active"
	arena_signs.disabled = Time.get_ticks_msec()-arena_signed<SIGN_PAUSE_MS
	if not arena_signs.visible or arena_signs.disabled:
		arena_sign_list.hide()
	var left := int(arena_data.get("remaining",0))
	match mode:
		"tdm": arena_info.text = say("BLUE %d : %d ORANGE • first to %d • %ds","BLAU %d : %d ORANGE • bis %d • %ds") % [int(arena_data.team_scores[0]),int(arena_data.team_scores[1]),int(arena_data.get("goal",10)),left]
		"coop": arena_info.text = say("Wave %d/%d • %d destroyed • %ds","Welle %d/%d • %d zerstört • %ds") % [int(arena_data.get("wave",0)),int(arena_data.get("waves",5)),int(arena_data.get("kills",0)),left]
		_: arena_info.text = say("Everyone against everyone • first to %d • %ds","Jeder gegen jeden • bis %d • %ds") % [int(arena_data.get("goal",8)),left]
	if link.lag_ms>=0:
		arena_info.text += " • %d ms" % link.lag_ms
	var own: Dictionary = arena_field.own_player()
	if own.is_empty():
		return
	arena_seq = maxi(arena_seq,int(own.seq))
	arena_pulse.value = 7.0-float(own.get("pulse_cd",0))
	arena_dash.value = 3.0-float(own.get("dash_cd",0))
	arena_hud.text = say("HP %d • K/D %d/%d","LP %d • K/D %d/%d") % [int(own.hp),int(own.get("kills",0)),int(own.get("deaths",0))]
	if float(own.get("power",0))>0:
		arena_hud.text += " • "+say("+50% damage","+50 % Schaden")
	if float(own.get("respawn",0))>0:
		arena_hud.text += " • "+say("Back in %ds","Zurück in %ds") % ceili(float(own.respawn))
	elif int(own.hp)<=0 and mode=="coop":
		var alone: bool = arena_data.players.size()<2
		arena_hud.text = say("Knocked out","Außer Gefecht") if alone else say("Knocked out • a team mate next to you gets you back up","Außer Gefecht • ein Mitspieler neben dir holt dich zurück")
	elif arena_data.status=="active" and arena_data.has("wait") and int(arena_data.get("tick",999))<200:
		arena_hud.text = say("Touch the field to steer. You fire by yourself when someone is close.","Tippe ins Feld zum Steuern. Geschossen wird von selbst, sobald jemand nah ist.")

func _arena_won() -> bool:
	if arena_data.get("mode")=="coop":
		return arena_data.get("success",false)
	if arena_data.get("mode")=="tdm":
		return arena_data.get("winner_team")!=null and int(arena_data.winner_team)==int(arena_field.own_player().get("team",-1))
	return arena_data.get("winner")!=null and arena_data.winner==arena_data.get("you")

func _arena_draw() -> bool:
	return arena_data.get("mode")!="coop" and arena_data.get("winner")==null and arena_data.get("winner_team")==null

func _verdict() -> String:
	if _arena_won():
		return say("VICTORY!","SIEG!")
	return say("DRAW","UNENTSCHIEDEN") if _arena_draw() else say("DEFEAT","NIEDERLAGE")

# The last hit stays on screen for a moment, then the result takes over.
func _arena_over() -> void:
	_release_controls()
	sound.emit("victory" if _arena_won() else "defeat")
	arena_field.finish(_verdict())
	var id := int(arena_data.id)
	var letters: int = client.unread()
	get_tree().create_timer(1.6).timeout.connect(func() -> void:
		if arena_data.get("status","")!="done" or int(arena_data.id)!=id:
			return
		arena_result = true
		_refresh()
		client.send("/me",null,func(_code: int, _answer: Dictionary) -> void:
			arena_gift = client.unread()>letters
			_refresh(),true))

func _close_arena(tab: String = "arena") -> void:
	arena_closed = maxi(arena_closed,int(arena_data.get("id",-1)))
	arena_data = {}
	arena_field.update_state({})
	fight_tab = tab
	_release_controls()
	_refresh()
	_load_page()

# ---------- live arena: search, result ----------
func _search(mode: String) -> void:
	_ask("/arena/search",{"mode":mode},func(answer: Dictionary) -> void:
		search_since = Time.get_ticks_msec()
		_got_search(answer)
		_refresh())

func _solo() -> void:
	_stop_search()
	_ask("/arena/solo",{},_got_arena)

func _stop_search() -> void:
	if _searching():
		arena_search = {}
		_ask("/arena/search/stop",{},_got_search,true)

func _got_search(answer: Dictionary) -> void:
	var was := _searching()
	var changed: bool = answer.get("searching",{})!=arena_search.get("searching",{}) or was!=(answer.get("search") is Dictionary)
	if _searching() or answer.get("search") is Dictionary or arena_data.is_empty():
		arena_search = answer
	if answer.get("arena_active",false) and arena_data.is_empty():
		_ask("/arena/current",null,_got_arena,true)
	elif was and not _searching() and arena_data.is_empty():
		_tell("The search has ended","Die Suche ist beendet",false)
	if changed and current_page==FIGHT and fight_tab=="arena" and arena_data.is_empty():
		_refresh()

func _others(mode: String) -> int:
	return int(arena_search.get("searching",{}).get(mode,0))

func _build_live() -> void:
	if arena_elsewhere:
		var other := _card(CLAIM)
		_head(other,"Opened on another device","Auf einem anderen Gerät geöffnet")
		_text(other,say("Your live arena runs on the device you used last.","Deine Live-Arena läuft auf dem Gerät, das du zuletzt benutzt hast."),18)
		_act(other,"PLAY HERE","HIER SPIELEN",func() -> void:
			arena_elsewhere = false
			link.stop()
			_refresh()
			_load_page(),SPEND)
		return
	if not arena_data.is_empty():
		if arena_result:
			_build_result()
		return
	if not _live_offered():
		_text(_card(),say("Live arenas are not available on this server yet. Duels, guilds and rankings work.","Live-Arenen gibt es auf diesem Server noch nicht. Duelle, Gilden und Ranglisten funktionieren."),19)
		return
	if _searching():
		var mode := str(arena_search.search.mode)
		var card := _card(SPEND)
		var name: Array = ARENA_MODES.filter(func(m): return m[0]==mode)[0]
		_head(card,"Searching: "+name[1],"Suche: "+name[2])
		search_label = _text(card,"",34,GOLD)
		search_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_search_clock()
		var others := _others(mode)
		_text(card,say("Nobody else is searching right now.","Außer dir sucht gerade niemand.") if others==0 else say("Others searching: %d","Außer dir suchen: %d") % others,19)
		_text(card,say("2 vs 2 starts as soon as four players are there.","2 gegen 2 startet, sobald vier Spieler da sind.") if mode=="tdm" else say("Starts with a second player; it waits a few seconds for a third and fourth.","Startet mit einem zweiten Spieler und wartet ein paar Sekunden auf den dritten und vierten."),17,SOFT)
		_text(card,say("Keep this page open while searching.","Lass diese Seite während der Suche offen."),17,SOFT)
		if mode=="coop":
			_act(card,"START ALONE","ALLEIN STARTEN",_solo,SPEND)
		_act(card,"STOP SEARCHING","SUCHE BEENDEN",func() -> void:
			_stop_search()
			_refresh())
		return
	if not lobby_data.is_empty():
		var waiting := _card(SPEND)
		_head(waiting,"You are in a lobby","Du bist in einer Lobby")
		_text(waiting,say("The host starts the arena there. Leave the lobby to search for players or to play alone.","Dort startet der Host die Arena. Verlasse die Lobby, um Spieler zu suchen oder allein zu spielen."),18)
		_act(waiting,"TO THE LOBBY","ZUR LOBBY",func() -> void:
			fight_tab = "lobby"
			_refresh(),SPEND)
		return
	for mode in ARENA_MODES:
		var card := _card()
		var line := _row(card)
		_picture(line,AtlasSkin.art(mode[5]),76)
		var words := VBoxContainer.new()
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.add_theme_constant_override("separation",2)
		line.add_child(words)
		_head(words,mode[1],mode[2])
		_text(words,say(mode[3],mode[4]),17,SOFT)
		if _others(mode[0])>0:
			_text(words,say("Searching now: %d","Suchen gerade: %d") % _others(mode[0]),17,GOLD)
		var buttons := _row(card)
		_act(buttons,"FIND PLAYERS","SPIELER SUCHEN",_search.bind(mode[0]),SPEND)
		if mode[0]=="coop":
			_act(buttons,"PLAY ALONE","ALLEIN SPIELEN",_solo,SPEND)
	var more := _card()
	_text(more,say("Four places take turns, each with its own danger. In a lobby the host can choose one.","Vier Schauplätze wechseln sich ab, jeder mit eigener Gefahr. In der Lobby kann der Host einen aussuchen."),17,SOFT)
	_text(more,say("Your first three arenas of a day bring a reward to your inbox. Points for the weekly ranking only count when you play with players found by the search.","Deine ersten drei Arenen am Tag bringen eine Belohnung ins Postfach. Punkte für die Wochen-Rangliste gibt es nur mit Spielern aus der Suche."),17,SOFT)
	var links := _row(more)
	_act(links,"WITH FRIENDS","MIT FREUNDEN",func() -> void:
		fight_tab = "lobby"
		_refresh()
		_load_page(),NEUTRAL,17)
	_act(links,"RANKING","RANGLISTE",func() -> void:
		board = "arena_week"
		_select_page(RANKS),NEUTRAL,17)

func _build_result() -> void:
	var won := _arena_won()
	var mode := str(arena_data.mode)
	var source := str(arena_data.get("source","lobby"))
	var card := _card(CLAIM if won else SPEND,Color("#2d2616") if won else Color("#17253b"))
	var verdict := _text(card,_verdict(),34,GOLD)
	verdict.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	AtlasSkin.display(verdict)
	var about := ""
	match mode:
		"coop": about = say("All waves and the boss destroyed","Alle Wellen und der Boss zerstört") if won else say("You reached wave %d of %d","Ihr habt Welle %d von %d erreicht") % [int(arena_data.get("wave",0)),int(arena_data.get("waves",5))]
		"tdm": about = say("Blue %d : %d Orange","Blau %d : %d Orange") % [int(arena_data.team_scores[0]),int(arena_data.team_scores[1])]
		_: about = say("Everyone against everyone","Jeder gegen jeden")
	if PLACES.has(str(arena_data.get("map",""))):
		about = _place_name(str(arena_data.map))+" • "+about
	_text(card,about,19).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var place := 0
	for row in arena_data.get("result",[]):
		place += 1
		var line := _row(card)
		var look: Dictionary = {}
		for player in arena_data.players:
			if player.id==row.id:
				look = player.get("look",{})
		_picture(line,Look.mech(str(look.get("mech","")),"player_mk3"),52)
		var words := VBoxContainer.new()
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.add_theme_constant_override("separation",0)
		line.add_child(words)
		var ink: Color = GOLD if row.id==arena_data.get("you") else INK
		if mode=="tdm" and row.id!=arena_data.get("you"):
			ink = ArenaField.BLUE if int(row.team)==0 else ArenaField.ORANGE
		_text(words,"%d. %s" % [place,row.name]+(say(" (left)"," (weg)") if row.left else ""),20,ink)
		var facts := say("%s damage • %d destroyed","%s Schaden • %d zerstört") % [number(row.damage),int(row.kills)] if mode=="coop" else say("%d knockouts • %d deaths • %s damage","%d K.o. • %d Tode • %s Schaden") % [int(row.kills),int(row.deaths),number(row.damage)]
		if int(row.get("rescues",0))>0:
			facts += " • "+say("%d rescued","%d gerettet") % int(row.rescues)
		_text(words,facts,17,SOFT)
		if int(row.points)>0:
			var points := _text(line,"+%d" % int(row.points),24,GOLD)
			points.autowrap_mode = TextServer.AUTOWRAP_OFF
			points.size_flags_horizontal = Control.SIZE_SHRINK_END
	if source=="search":
		_text(card,say("The points count for this week's arena ranking.","Die Punkte zählen für die Arena-Rangliste dieser Woche."),17,SOFT)
	if arena_gift:
		_act(card,"REWARD: TO THE INBOX","BELOHNUNG: ZUM POSTFACH",func() -> void:
			_close_arena()
			_select_page(HOME),CLAIM)
	var end := _row(card)
	match source:
		"search": _act(end,"NEXT ROUND","NÄCHSTE RUNDE",func() -> void:
			_close_arena()
			_search(mode),SPEND)
		"solo": _act(end,"NEXT ROUND","NÄCHSTE RUNDE",func() -> void:
			_close_arena()
			_solo(),SPEND)
		_: _act(end,"TO THE LOBBY","ZUR LOBBY",_close_arena.bind("lobby"),SPEND)
	_act(end,"OVERVIEW","ÜBERSICHT",_close_arena)

# ---------- rankings and world boss ----------
func _load_board() -> void:
	match board:
		"season": _fetch("/ranked","board_season")
		"guilds": _fetch("/leaderboards","board_guilds")
		_: _fetch("/scores?board=%s&friends=%d" % [board,int(friends_only)],"board_"+board)

func _build_ranks() -> void:
	if state.has("boss"):
		_build_boss(state.boss)
	var card := _card()
	_head(card,"Rankings","Bestenlisten")
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation",6)
	grid.add_theme_constant_override("v_separation",6)
	card.add_child(grid)
	for entry in BOARDS:
		_act(grid,entry[1],entry[2],func() -> void:
			board = entry[0]
			_refresh()
			_load_board(),SPEND if board==entry[0] else NEUTRAL,17)
	var answer: Dictionary = state.get("board_"+board,{})
	var rows: Array = []
	match board:
		"season": rows = answer.get("ranked",[]).map(func(r): return [r.name,"%d • %s" % [int(r.rating),r.league],false])
		"guilds": rows = answer.get("guilds",[]).map(func(r): return [r.name,say("%d wins","%d Siege") % int(r.wins),false])
		_:
			_act(card,"FRIENDS ONLY" if not friends_only else "SHOW EVERYONE","NUR FREUNDE" if not friends_only else "ALLE ZEIGEN",func() -> void:
				friends_only = not friends_only
				_load_board(),NEUTRAL,17)
			_text(card,{"arena_week":say("Points from live arenas with players from the search, this week","Punkte aus Live-Arenen mit Spielern aus der Suche, diese Woche"),"score_week":say("Best World Eater score this week (without endless)","Beste World-Eater-Punktzahl dieser Woche (ohne Endlos)"),"endless_day":say("Furthest sector in today's daily endless run","Weitester Sektor im heutigen Tageslauf"),"boss_rush_week":say("Best Boss Rush score this week","Beste Boss-Rush-Punktzahl dieser Woche")}[board],17,SOFT)
			rows = answer.get("scores",[]).map(func(r): return [r.name,number(r.value),r.id==answer.you,r.get("look",{})])
	if rows.is_empty():
		_text(card,say("No entries yet. First place is open.","Noch keine Einträge. Der erste Platz ist frei."),18,SOFT)
	for i in range(rows.size()):
		var line := _row(card)
		var ink: Color = GOLD if rows[i][2] else INK
		if rows[i].size()>3 and i<10:
			_picture(line,Look.mech(str(rows[i][3].get("mech","")),"player_mk3"),44)
		_text(line,"%d. %s" % [i+1,rows[i][0]],20,ink)
		var value := _text(line,str(rows[i][1]),20,ink)
		value.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		# The number takes what it needs, a long name gets the rest.
		value.autowrap_mode = TextServer.AUTOWRAP_OFF
		value.size_flags_horizontal = Control.SIZE_SHRINK_END

func _build_boss(boss: Dictionary) -> void:
	var card := _card(CLAIM,Color("#2b1c22"))
	_head(card,"World boss: everyone against one","Weltboss: alle gegen einen")
	var portrait := _picture(card,AtlasSkin.art(BOSS_ART[int(boss.get("region",0))%BOSS_ART.size()]),170)
	portrait.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bar(card,float(boss.damage),float(boss.max_hp),Color("#ff5d62"),"%s / %s" % [number(boss.damage),number(boss.max_hp)])
	_text(card,say("Your damage: %s • hits left today: %d","Dein Schaden: %s • Treffer heute übrig: %d") % [number(boss.my_damage),int(boss.hits_left_today)],18)
	for i in range(3):
		var row := _row(card)
		var percent := _text(row,"%d %%" % int(boss.tier_percent[i]),20,GOLD)
		percent.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		percent.custom_minimum_size.x = 80
		_content(row,boss.tier_rewards[i],40)
		var open: bool = boss.eligible_tiers[i] and not boss.claimed_tiers[i]
		var button := _small(_act(row,"COLLECTED" if boss.claimed_tiers[i] else "COLLECT","ABGEHOLT" if boss.claimed_tiers[i] else "ABHOLEN",_claim_week.bind("/worldboss/claim",i),CLAIM if open else NEUTRAL),140)
		if not open:
			_off(button)
	if boss.defeated:
		_text(card,say("Defeated! A new one comes on Monday.","Besiegt! Am Montag kommt ein neuer."),19,GOLD)
	else:
		_act(card,"FIGHT THE WEEKLY BOSS","WOCHENBOSS BEKÄMPFEN",func() -> void:
			hide()
			boss_requested.emit(),SPEND,21)

# ---------- polling ----------
func _poll() -> void:
	if not visible or client.busy():
		return
	if not app_code.is_empty() and not client.signed_in():
		if int(app_code.expires)<int(Time.get_unix_time_from_system()):
			app_code = {}
			_tell("The code has expired","Der Code ist abgelaufen",false)
			_refresh()
			return
		client.send("/auth/device/poll",{"secret":app_code.secret},func(code: int, answer: Dictionary) -> void:
			if code==200 and answer.has("token"):
				_entered(str(answer.token),drafts.get("stay",true))
			elif code not in [0,200]:
				app_code = {}
				_failed(answer)
				_refresh(),true)
	elif client.signed_in() and current_page==FIGHT:
		if _searching():
			_ask("/arena/search",null,_got_search,true)
		match fight_tab:
			"duel":
				if match_data.get("status","") in ["active","waiting"]:
					_ask("/match/current",null,_got_match,true)
			"lobby": _ask("/lobby/current",null,_got_lobby,true)
			"arena":
				if arena_data.is_empty() and not arena_elsewhere and not _searching():
					_ask("/arena/search",null,_got_search,true)
				elif arena_data.get("status","")=="active" and arena_field.quiet>1.0:
					_ask("/arena/current",null,_got_arena,true)
