extends Control
signal closed
var request: HTTPRequest
var endpoint: LineEdit
var username: LineEdit
var password: LineEdit
var guild_name: LineEdit
var guild_id: LineEdit
var output: Label
var status: Label
var token := ""
var connected_base := ""
var active_path := ""
var match_data: Dictionary = {}
var german := false
var actions: Array[Button] = []
var tabs: Array[Button] = []
var pages: Array[VBoxContainer] = []
var current_page := 0
var poll: Timer
var hp_bars: Array[ProgressBar] = []
var move_buttons: Array[Button] = []
var member_id: LineEdit
var friend_name: LineEdit
var friend_id: LineEdit
var invite_id: LineEdit
var lobby_id: LineEdit
var lobby_data: Dictionary = {}
const ArenaField=preload("res://ui/online_arena_field.gd")
var arena_field: Control
var arena_data: Dictionary={}
var arena_seq:=0
var arena_timer: Timer
var arena_hold: Dictionary={}
var arena_hud: Label
var arena_pulse: ProgressBar
var arena_dash: ProgressBar
const BuildInfo=preload("res://core/build_info.gd")
# Cloud save: main.gd provides the current progress and applies a downloaded one.
var save_provider: Callable
var save_applier: Callable
var cloud_rev := 0
var news_label: Label
var confirm_action := ""
var confirm_until := 0

func say(en: String,de: String) -> String:
	return de if german else en

func _label(value: String,points: int=20) -> Label:
	var label := Label.new()
	label.text=value
	label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",points)
	return label

func _button(parent: Container,en: String,de: String,callback: Callable) -> Button:
	var button := Button.new()
	button.text=en
	button.set_meta("en",en)
	button.set_meta("de",de)
	button.custom_minimum_size.y=54
	button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	button.add_theme_font_size_override("font_size",18)
	button.pressed.connect(callback)
	parent.add_child(button)
	actions.append(button)
	return button

func _make_input(parent: Container,hint: String,secret: bool=false) -> LineEdit:
	var field := LineEdit.new()
	field.placeholder_text=hint
	field.secret=secret
	field.custom_minimum_size.y=52
	field.add_theme_font_size_override("font_size",19)
	parent.add_child(field)
	return field

func _ready() -> void:
	var bg := ColorRect.new()
	bg.color=Color("#101b2c")
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var scroll := ScrollContainer.new()
	add_child(scroll)
	scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	var margin := MarginContainer.new()
	margin.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	for side in ["top","bottom","left","right"]:
		margin.add_theme_constant_override("margin_"+side,14)
	scroll.add_child(margin)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation",10)
	margin.add_child(column)
	column.add_child(_label("DESTROY EVERYTHING • ONLINE",25))
	status=_label("",17)
	column.add_child(status)
	endpoint=_make_input(column,"https://your-online-server.example")
	endpoint.text=BuildInfo.online_url() if BuildInfo.online_url()!="" else String(ProjectSettings.get_setting("destroy_online/base_url",""))
	endpoint.text_changed.connect(_endpoint_changed)
	var nav := GridContainer.new()
	nav.columns=2
	column.add_child(nav)
	for id in range(7):
		var button := _button(nav,["ACCOUNT","RANKINGS","GUILDS","PVP","FRIENDS","LOBBY","ARENA"][id],["KONTO","RANGLISTEN","GILDEN","PVP","FREUNDE","LOBBY","ARENA"][id],_select_page.bind(id))
		tabs.append(button)
		var page := VBoxContainer.new()
		page.add_theme_constant_override("separation",8)
		column.add_child(page)
		pages.append(page)
	username=_make_input(pages[0],"Name (3–20)")
	password=_make_input(pages[0],"Password / Passwort (10+)",true)
	_button(pages[0],"REGISTER","REGISTRIEREN",_auth.bind("/register"))
	_button(pages[0],"SIGN IN","ANMELDEN",_auth.bind("/login"))
	_button(pages[0],"PROFILE","PROFIL",_send.bind("/me",{},false))
	_button(pages[0],"SIGN OUT","ABMELDEN",_send.bind("/logout",{},true))
	_button(pages[0],"SAVE TO CLOUD","IN CLOUD SPEICHERN",_cloud_upload)
	_button(pages[0],"LOAD FROM CLOUD","AUS CLOUD LADEN",_cloud_download)
	_button(pages[0],"DELETE ACCOUNT","KONTO LÖSCHEN",_delete_account)
	news_label=_label("",17)
	news_label.add_theme_color_override("font_color",Color("#ffd45a"))
	news_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	pages[0].add_child(news_label)
	_button(pages[1],"SEASON RANKING","SAISONRANGLISTE",_send.bind("/ranked",{},false))
	_button(pages[1],"REFRESH RANKINGS","RANGLISTEN AKTUALISIEREN",_send.bind("/leaderboards",{},false))
	guild_name=_make_input(pages[2],"Guild / Gildenname")
	_button(pages[2],"CREATE GUILD","GILDE GRÜNDEN",_create_guild)
	guild_id=_make_input(pages[2],"Guild ID / Gilden-ID")
	_button(pages[2],"JOIN GUILD","GILDE BEITRETEN",_join_guild)
	_button(pages[2],"LIST GUILDS","GILDEN ANZEIGEN",_send.bind("/guilds",{},false))
	_button(pages[2],"MY GUILD ROSTER","MEINE MITGLIEDER",_send.bind("/guild/roster",{},false))
	member_id=_make_input(pages[2],"Player ID / Spieler-ID")
	var roles := HBoxContainer.new()
	pages[2].add_child(roles)
	_button(roles,"PROMOTE","BEFÖRDERN",_guild_role.bind("promote"))
	_button(roles,"DEMOTE","ABSTUFEN",_guild_role.bind("demote"))
	_button(roles,"KICK","ENTFERNEN",_guild_role.bind("kick"))
	_button(pages[2],"LEAVE GUILD","GILDE VERLASSEN",_send.bind("/guild/leave",{},true))
	_button(pages[3],"FIND OPPONENT","GEGNER SUCHEN",_send.bind("/match/find",{},true))
	_button(pages[3],"REFRESH MATCH","MATCH AKTUALISIEREN",_send.bind("/match/current",{},false))
	for i in range(2):
		var bar:=ProgressBar.new()
		bar.max_value=100
		bar.custom_minimum_size.y=26
		bar.show_percentage=true
		pages[3].add_child(bar)
		hp_bars.append(bar)
	var moves := HBoxContainer.new()
	pages[3].add_child(moves)
	move_buttons.append(_button(moves,"ATTACK","ANGRIFF",_move.bind("attack")))
	move_buttons.append(_button(moves,"GUARD","BLOCK",_move.bind("guard")))
	move_buttons.append(_button(moves,"CHARGE","LADEN",_move.bind("charge")))
	_button(pages[3],"CLAIM TIMEOUT","ZEITLIMIT PRÜFEN",_match_command.bind("/match/timeout"))
	_button(pages[3],"LEAVE / FORFEIT","VERLASSEN / AUFGEBEN",_match_command.bind("/match/leave"))
	friend_name=_make_input(pages[4],"Player name / Spielername")
	_button(pages[4],"FIND PLAYER","SPIELER SUCHEN",_search_friend)
	friend_id=_make_input(pages[4],"Player ID / Spieler-ID")
	_button(pages[4],"SEND FRIEND REQUEST","FREUNDSCHAFTSANFRAGE",_friend_action.bind("request"))
	_button(pages[4],"ACCEPT REQUEST","ANFRAGE ANNEHMEN",_friend_action.bind("accept"))
	_button(pages[4],"REMOVE / DECLINE","ENTFERNEN / ABLEHNEN",_friend_action.bind("remove"))
	_button(pages[4],"FRIENDS & REQUESTS","FREUNDE & ANFRAGEN",_send.bind("/friends",{},false))
	_button(pages[5],"CREATE PRIVATE LOBBY","PRIVATE LOBBY ERSTELLEN",_send.bind("/lobby/create",{},true))
	invite_id=_make_input(pages[5],"Friend ID / Freund-ID")
	_button(pages[5],"INVITE FRIEND","FREUND EINLADEN",_invite_friend)
	lobby_id=_make_input(pages[5],"Lobby ID / Lobby-ID")
	_button(pages[5],"JOIN INVITED LOBBY","EINLADUNG ANNEHMEN",_join_lobby)
	_button(pages[5],"LOBBY & INVITATIONS","LOBBY & EINLADUNGEN",_send.bind("/lobby/current",{},false))
	var ready_row:=HBoxContainer.new()
	pages[5].add_child(ready_row)
	_button(ready_row,"READY","BEREIT",_send.bind("/lobby/ready",{"ready":true},true))
	_button(ready_row,"NOT READY","NICHT BEREIT",_send.bind("/lobby/ready",{"ready":false},true))
	_button(pages[5],"START PRIVATE DUEL","PRIVATES DUELL STARTEN",_send.bind("/lobby/start",{},true))
	_button(pages[5],"LEAVE LOBBY","LOBBY VERLASSEN",_send.bind("/lobby/leave",{},true))
	_button(pages[5],"START LIVE FFA","ECHTZEIT FFA STARTEN",_send.bind("/lobby/arena",{"mode":"pvp"},true))
	_button(pages[5],"START CO-OP","KOOP STARTEN",_send.bind("/lobby/arena",{"mode":"coop"},true))
	_button(pages[5],"START 2V2 TDM","2 GEGEN 2 STARTEN",_send.bind("/lobby/arena",{"mode":"tdm"},true))
	arena_field=ArenaField.new()
	pages[6].add_child(arena_field)
	arena_hud=_label("",19)
	pages[6].add_child(arena_hud)
	var ability_row:=HBoxContainer.new()
	pages[6].add_child(ability_row)
	arena_pulse=ProgressBar.new()
	arena_dash=ProgressBar.new()
	for bar in [arena_pulse,arena_dash]:
		bar.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		bar.custom_minimum_size.y=22
		ability_row.add_child(bar)
	arena_pulse.max_value=7
	arena_dash.max_value=3
	var arena_controls:=GridContainer.new()
	arena_controls.columns=3
	pages[6].add_child(arena_controls)
	for key in ["left","up","right","down","attack","pulse","dash"]:
		var control:=Button.new()
		control.text={"left":"<","up":"^","right":">","down":"v","attack":"HIT","pulse":"PULSE / Q","dash":"DASH / E"}[key]
		control.custom_minimum_size=Vector2(60,55)
		control.add_theme_font_size_override("font_size",18)
		control.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		control.button_down.connect(_arena_hold.bind(key,true))
		control.button_up.connect(_arena_hold.bind(key,false))
		arena_controls.add_child(control)
	_button(pages[6],"REFRESH ARENA","ARENA AKTUALISIEREN",_send.bind("/arena/current",{},false))
	_button(pages[6],"LEAVE ARENA","ARENA VERLASSEN",_send.bind("/arena/leave",{},true))
	output=_label("",18)
	column.add_child(output)
	_button(column,"BACK","ZURÜCK",_back)
	request=HTTPRequest.new()
	request.timeout=12.0
	request.max_redirects=0
	request.body_size_limit=65536
	add_child(request)
	request.request_completed.connect(_completed)
	poll=Timer.new()
	poll.wait_time=3.0
	add_child(poll)
	poll.timeout.connect(_poll_match)
	poll.start()
	arena_timer=Timer.new()
	arena_timer.wait_time=0.15
	add_child(arena_timer)
	arena_timer.timeout.connect(_arena_poll)
	arena_timer.start()
	_select_page(0)
	_set_busy(false)

func open(language: String) -> void:
	german=language=="de"
	for button in actions:
		button.text=String(button.get_meta("de" if german else "en"))
	_select_page(current_page)
	show()

func _select_page(id: int) -> void:
	arena_hold.clear()
	current_page=clampi(id,0,6)
	for i in range(pages.size()):
		pages[i].visible=i==current_page
		tabs[i].modulate=Color("#a8e8ff") if i==current_page else Color.WHITE
	output.text=""
	status.text=say("Test server required • local progress is separate","Testserver erforderlich • lokaler Fortschritt bleibt getrennt") if token.is_empty() else say("Signed in","Angemeldet")
	if not token.is_empty() and is_instance_valid(request):
		if id==4:
			_send("/friends",{},false)
		elif id==5:
			_send("/lobby/current",{},false)
		elif id==3:
			_send("/match/current",{},false)
		elif id==6:
			_send("/arena/current",{},false)

func valid_endpoint(value: String) -> bool:
	var regex:=RegEx.new()
	regex.compile("^(https://[A-Za-z0-9.-]+(:[0-9]+)?|http://(localhost|127\\.0\\.0\\.1)(:[0-9]+)?)/?$")
	return regex.search(value)!=null

func _endpoint_changed(_value: String) -> void:
	token=""
	cloud_rev=0
	match_data.clear()
	lobby_data.clear()
	arena_data.clear()
	arena_hold.clear()
	if is_instance_valid(arena_field):
		arena_field.update_state({})
	if is_instance_valid(request):
		request.cancel_request()
		active_path=""
		_set_busy(false)
	status.text=say("Server changed • sign in again","Server geändert • erneut anmelden")

func _set_busy(busy: bool) -> void:
	for button in actions:
		button.disabled=busy
	for button in move_buttons:
		button.disabled=busy or token.is_empty() or match_data.get("status","")!="active" or match_data.get("you",-1)!=match_data.get("next",-2)

func _poll_match() -> void:
	if not visible or token.is_empty() or not active_path.is_empty():
		return
	if current_page==3:
		_send("/match/current",{},false)
	elif current_page==5:
		_send("/lobby/current",{},false)
	elif current_page==6 and arena_data.get("status","")!="active":
		_send("/arena/current",{},false)

func _arena_hold(key: String,held: bool) -> void:
	arena_hold[key]=held

func _arena_poll() -> void:
	if not visible or current_page!=6 or token.is_empty() or not active_path.is_empty() or arena_data.get("status","")!="active":
		return
	var dx:=float(int(arena_hold.get("right",false) or Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT))-int(arena_hold.get("left",false) or Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)))
	var dy:=float(int(arena_hold.get("down",false) or Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN))-int(arena_hold.get("up",false) or Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
	arena_seq+=1
	_send("/arena/input",{"id":int(arena_data.id),"seq":arena_seq,"x":dx,"y":dy,"attack":arena_hold.get("attack",false) or Input.is_physical_key_pressed(KEY_SPACE),"pulse":arena_hold.get("pulse",false) or Input.is_physical_key_pressed(KEY_Q),"dash":arena_hold.get("dash",false) or Input.is_physical_key_pressed(KEY_E)},true)

func _search_friend() -> void:
	_send("/friends/search",{"name":friend_name.text.strip_edges()},true)

func _friend_action(action: String) -> void:
	if not friend_id.text.is_valid_int():
		status.text=say("Enter a player ID","Spieler-ID eingeben")
		return
	_send("/friends/"+action,{"player":friend_id.text.to_int()},true)

func _invite_friend() -> void:
	if invite_id.text.is_valid_int():
		_send("/lobby/invite",{"player":invite_id.text.to_int()},true)

func _join_lobby() -> void:
	if lobby_id.text.is_valid_int():
		_send("/lobby/join",{"id":lobby_id.text.to_int()},true)

func _guild_role(action: String) -> void:
	if not member_id.text.is_valid_int():
		status.text=say("Enter a player ID","Spieler-ID eingeben")
		return
	_send("/guild/"+action,{"player":member_id.text.to_int()},true)

func _auth(path: String) -> void:
	var payload: Dictionary={"name":username.text.strip_edges(),"password":password.text}
	password.clear()
	_send(path,payload,true)

# Two taps for anything that replaces or deletes data; the second tap must come within 8 s.
func _confirmed(action: String) -> bool:
	var now:=int(Time.get_unix_time_from_system())
	if confirm_action==action and now<=confirm_until:
		confirm_action=""
		return true
	confirm_action=action
	confirm_until=now+8
	return false

func _cloud_upload() -> void:
	if token.is_empty():
		status.text=say("Sign in first","Zuerst anmelden")
		return
	if not save_provider.is_valid():
		return
	var data: Dictionary=save_provider.call()
	data.version=int(data.get("version",1))
	var force:=confirm_action=="overwrite" and int(Time.get_unix_time_from_system())<=confirm_until
	if force:
		confirm_action=""
	_send("/save",{"data":data,"base_rev":cloud_rev,"device":OS.get_name(),"force":force},true)

func _cloud_download() -> void:
	if token.is_empty():
		status.text=say("Sign in first","Zuerst anmelden")
		return
	if not _confirmed("load"):
		status.text=say("Tap again: replaces the progress on this device (a backup is kept)","Nochmal tippen: ersetzt den Fortschritt auf diesem Gerät (eine Sicherung bleibt)")
		return
	_send("/save",{},false)

func _delete_account() -> void:
	if token.is_empty():
		status.text=say("Sign in first","Zuerst anmelden")
		return
	if password.text.is_empty():
		status.text=say("Enter your password, then tap DELETE ACCOUNT twice","Passwort eingeben, dann zweimal KONTO LÖSCHEN tippen")
		return
	if not _confirmed("delete"):
		status.text=say("Tap again to delete your online account for good. Progress on this device stays.","Nochmal tippen, um dein Online-Konto endgültig zu löschen. Der Fortschritt auf diesem Gerät bleibt.")
		return
	var payload:={"password":password.text}
	password.clear()
	_send("/account/delete",payload,true)

func _cloud_result(path: String,raw: Dictionary) -> void:
	if path=="/save" and raw.has("data"):
		if raw.data==null:
			status.text=say("No cloud save yet","Noch kein Cloud-Spielstand")
			return
		if not raw.data is Dictionary or not save_applier.is_valid() or not bool(save_applier.call(raw.data)):
			status.text=say("Cloud save could not be read • nothing changed","Cloud-Spielstand nicht lesbar • nichts geändert")
			return
		cloud_rev=int(raw.rev)
		status.text=say("Cloud save loaded (rev %d)","Cloud-Spielstand geladen (Rev. %d)") % cloud_rev
	elif path=="/save":
		cloud_rev=int(raw.rev)
		status.text=say("Saved to cloud (rev %d)","In der Cloud gespeichert (Rev. %d)") % cloud_rev
	elif path=="/account/delete":
		token=""
		cloud_rev=0
		output.text=""
		status.text=say("Online account deleted • progress on this device stays","Online-Konto gelöscht • Fortschritt auf diesem Gerät bleibt")
	elif path=="/config":
		var news: Variant=raw.get("news",{})
		news_label.text=str(news.get("de" if german else "en","")) if news is Dictionary else ""

func _create_guild() -> void:
	_send("/guild/create",{"name":guild_name.text.strip_edges()},true)

func _join_guild() -> void:
	if not guild_id.text.is_valid_int():
		status.text=say("Enter a guild ID","Gilden-ID eingeben")
		return
	_send("/guild/join",{"id":guild_id.text.to_int()},true)

func _move(action: String) -> void:
	if match_data.get("status","")!="active" or match_data.get("you",-1)!=match_data.get("next",-2):
		status.text=say("Refresh the match or wait for your turn","Match aktualisieren oder auf deinen Zug warten")
		return
	_send("/match/action",{"id":int(match_data.id),"turn":int(match_data.turn),"action":action},true)

func _match_command(path: String) -> void:
	if not match_data.has("id"):
		return
	_send(path,{"id":int(match_data.id)},true)

func _send(path: String,body: Dictionary,post: bool) -> void:
	if not active_path.is_empty():
		return
	var address:=endpoint.text.strip_edges().trim_suffix("/")
	if not valid_endpoint(address):
		status.text=say("Set a valid HTTPS server address first","Zuerst eine gültige HTTPS-Serveradresse einstellen")
		return
	if address!=connected_base:
		token=""
		match_data.clear()
		connected_base=address
	var headers:=PackedStringArray(["Content-Type: application/json"])
	if not token.is_empty():
		headers.append("Authorization: Bearer "+token)
	active_path=path
	if path!="/arena/input":
		_set_busy(true)
		status.text=say("Connecting…","Verbinde…")
	var err:=request.request(address+path,headers,HTTPClient.METHOD_POST if post else HTTPClient.METHOD_GET,JSON.stringify(body) if post else "")
	if err!=OK:
		active_path=""
		_set_busy(false)
		status.text=say("Connection failed","Verbindung fehlgeschlagen")

func _completed(result: int,code: int,_headers: PackedStringArray,body: PackedByteArray) -> void:
	var path:=active_path
	active_path=""
	_set_busy(false)
	var raw: Variant=JSON.parse_string(body.get_string_from_utf8())
	if result!=HTTPRequest.RESULT_SUCCESS or not raw is Dictionary:
		status.text=say("Server unavailable","Server nicht erreichbar")
		return
	if code==409 and path=="/save" and raw.has("rev"):
		confirm_action="overwrite"
		confirm_until=int(Time.get_unix_time_from_system())+8
		status.text=say("The cloud has a newer save (rev %d). Load it, or tap SAVE TO CLOUD again to overwrite it.","Die Cloud hat einen neueren Stand (Rev. %d). Lade ihn oder tippe nochmal IN CLOUD SPEICHERN zum Überschreiben.") % int(raw.rev)
		return
	if code!=200:
		status.text=str(raw.get("error","HTTP "+str(code)))
		if code==401:
			token=""
			match_data.clear()
			arena_data.clear()
			arena_hold.clear()
			arena_field.update_state({})
			_set_busy(false)
		return
	status.text=say("Updated","Aktualisiert")
	if path=="/save" or path=="/account/delete" or path=="/config":
		_cloud_result(path,raw)
		return
	if raw.has("token"):
		token=str(raw.token)
		cloud_rev=0
		_send("/me",{},false)
	elif path=="/logout":
		token=""
		match_data.clear()
		arena_data.clear()
		arena_hold.clear()
		arena_field.update_state({})
		_set_busy(false)
		output.text=""
	elif raw.has("arena"):
		arena_data=raw.arena if raw.arena is Dictionary else {}
		if path=="/lobby/arena":
			lobby_data.clear()
			current_page=6
			for i in range(pages.size()):
				pages[i].visible=i==6
				tabs[i].modulate=Color("#a8e8ff") if i==6 else Color.WHITE
		arena_field.update_state(arena_data)
		if arena_data.is_empty():
			output.text=say("No active arena","Keine Arena")
			return
		var own_team:=-1
		for player in arena_data.players:
			if player.id==arena_data.you:
				arena_seq=maxi(arena_seq,int(player.seq))
				own_team=int(player.get("team",-1))
				arena_pulse.value=7.0-float(player.get("pulse_cd",0))
				arena_dash.value=3.0-float(player.get("dash_cd",0))
				arena_hud.text=say("HP %d • K/D %d/%d","LP %d • K/D %d/%d") % [int(player.hp),int(player.get("kills",0)),int(player.get("deaths",0))]
				if float(player.get("respawn",0))>0:
					arena_hud.text+=" • "+say("Respawn %ds","Wiederbelebung %ds") % ceili(float(player.respawn))
		if arena_data.mode=="tdm":
			output.text="TDM • %ds • BLUE %d : %d ORANGE" % [int(arena_data.remaining),int(arena_data.team_scores[0]),int(arena_data.team_scores[1])]
		elif arena_data.mode=="coop":
			output.text="CO-OP • %ds • %s %d/3 • Kills %d" % [int(arena_data.remaining),say("Wave","Welle"),int(arena_data.wave),int(arena_data.kills)]
		else:
			output.text="FFA • %ds" % int(arena_data.remaining)
		if arena_data.status=="done":
			var victory: bool=arena_data.success or arena_data.winner==arena_data.you or (arena_data.mode=="tdm" and arena_data.get("winner_team")!=null and int(arena_data.winner_team)==own_team)
			output.text+="\n"+(say("Victory","Sieg") if victory else say("Arena ended","Arena beendet"))
	elif raw.has("match"):
		match_data=raw.match if raw.match is Dictionary else {}
		if path=="/lobby/start" and not match_data.is_empty():
			lobby_data.clear()
			current_page=3
			for i in range(pages.size()):
				pages[i].visible=i==3
				tabs[i].modulate=Color("#a8e8ff") if i==3 else Color.WHITE
		_set_busy(false)
		for i in range(hp_bars.size()):
			hp_bars[i].value=float(match_data.get("hp_a" if i==0 else "hp_b",0))
		if match_data.is_empty():
			output.text=say("No match","Kein Match")
			return
		output.text="%s • %s\n%s: %d LP | %s: %d LP\n%s %d • %s" % [say("Match","Match"),str(match_data.status),match_data.name_a,int(match_data.hp_a),match_data.name_b,int(match_data.hp_b),say("Turn","Zug"),int(match_data.turn)+1,say("Your turn","Dein Zug") if match_data.you==match_data.next else say("Waiting","Warten")]
		if match_data.get("private",false):
			output.text+="\n"+say("Private duel • no ranking points","Privates Duell • keine Ranglistenpunkte")
		if match_data.status=="done":
			output.text+="\n"+(say("DRAW","UNENTSCHIEDEN") if match_data.winner==null else say("VICTORY","SIEG") if match_data.winner==match_data.you else say("DEFEAT","NIEDERLAGE"))
	elif raw.has("player"):
		if path=="/me" and news_label.text.is_empty():
			_send.call_deferred("/config",{},false)
		var player: Dictionary=raw.player
		output.text="%s • %d W / %d L\n%s: %s" % [player.name,int(player.wins),int(player.losses),say("Guild","Gilde"),raw.guild.name if raw.guild is Dictionary else "—"]
		if raw.has("rank"):
			output.text+="\n%s • %s • %d ELO" % [raw.season,raw.rank.league,int(raw.rank.rating)]
	elif raw.has("found"):
		if raw.found is Dictionary:
			friend_id.text=str(int(raw.found.id))
			output.text="#%d • %s" % [int(raw.found.id),raw.found.name]
		else:
			output.text=say("Player not found","Spieler nicht gefunden")
	elif raw.has("friends"):
		var friend_lines:=PackedStringArray([say("FRIENDS & REQUESTS","FREUNDE & ANFRAGEN")])
		for friend in raw.friends:
			var state:=say("Friend","Freund") if friend.state=="accepted" else say("Incoming","Eingehend") if friend.state=="incoming" else say("Outgoing","Gesendet")
			friend_lines.append("#%d • %s • %s" % [int(friend.id),friend.name,state])
		output.text="\n".join(friend_lines)
	elif raw.has("lobby"):
		lobby_data=raw.lobby if raw.lobby is Dictionary else {}
		if raw.get("arena_active",false):
			_select_page(6)
			return
		var lobby_lines:=PackedStringArray()
		if not lobby_data.is_empty():
			lobby_lines.append("LOBBY #%d • %d/4" % [int(lobby_data.id),lobby_data.members.size()])
			for member in lobby_data.members:
				lobby_lines.append("%s%s • %s" % [member.name," (Host)" if member.id==lobby_data.owner else "",say("Ready","Bereit") if int(member.ready)==1 else say("Not ready","Nicht bereit")])
			lobby_lines.append(say("Private duel: exactly two ready players","Privates Duell: genau zwei bereite Spieler"))
		else:
			lobby_lines.append(say("No active lobby","Keine aktive Lobby"))
		for invite in raw.invites:
			lobby_lines.append(say("Invitation","Einladung")+" #%d • %s" % [int(invite.id),invite.name])
		output.text="\n".join(lobby_lines)
	elif raw.has("ranked"):
		var ranked_lines:=PackedStringArray([say("SEASON ","SAISON ")+str(raw.season)])
		var rank:=0
		for player in raw.ranked:
			rank+=1
			ranked_lines.append("%d. %s • %d ELO • %s" % [rank,player.name,int(player.rating),player.league])
		output.text="\n".join(ranked_lines)
	elif raw.has("roster"):
		var roster_lines:=PackedStringArray([str(raw.guild.name)])
		for member in raw.roster:
			roster_lines.append("#%d • %s • %s • %d W" % [int(member.id),member.name,member.role,int(member.wins)])
		output.text="\n".join(roster_lines)
	elif raw.has("guilds"):
		var lines:=PackedStringArray()
		if raw.has("players"):
			lines.append(say("PLAYER RANKING","SPIELERRANGLISTE"))
			var rank:=0
			for player in raw.players:
				rank+=1
				lines.append("%d. %s • %d P • %d W / %d L" % [rank,player.name,int(player.points),int(player.wins),int(player.losses)])
		lines.append(say("GUILDS","GILDEN"))
		for guild in raw.guilds:
			lines.append("#%d • %s • %d %s%s" % [int(guild.id),guild.name,int(guild.members),say("members","Mitglieder")," • "+str(int(guild.get("wins",0)))+" W" if guild.has("wins") else ""])
		output.text="\n".join(lines)
	else:
		if path.begins_with("/friends/"):
			_send("/friends",{},false)
		else:
			_send("/me",{},false)

func _back() -> void:
	request.cancel_request()
	active_path=""
	_set_busy(false)
	password.clear()
	arena_hold.clear()
	hide()
	closed.emit()
