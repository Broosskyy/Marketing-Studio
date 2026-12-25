extends Node
# Connection to the online server: one request after the other, session, purchased looks, live events.
# Exists in every build, but makes no request unless BuildInfo.online_available() (online edition or a
# local test server). Nothing here is part of the save file, so a cloud save never contains a session.
const BuildInfo = preload("res://core/build_info.gd")
const Cosmetics = preload("res://core/cosmetics.gd")
const FILE := "user://online.json"
const QUEUE_LIMIT := 24
const BONUS_LIMIT := 100

signal session_changed
signal state_changed
signal busy_changed(busy: bool)

# A session without "stay signed in" lives as long as the app runs, also when the scene is rebuilt.
static var live := {"base":"","token":"","name":""}

var base := ""
var cloud_rev := 0
var token := ""
var stay := true
var player_name := ""
var device := ""
var me: Dictionary = {}
var config: Dictionary = {}
var update: Dictionary = {}
var sent_look: Dictionary = {}
var seen: Array = []            # offers the player has already looked at (id and end), so the menu stays quiet
var request: HTTPRequest
var queue: Array[Dictionary] = []
var active: Dictionary = {}

# ---------- small file: device key, optional session, looks bought on this account ----------
static func read_file(path: String = FILE) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK or not json.data is Dictionary:
		return {}
	return json.data

# Before the save is loaded: worn purchased looks must be known as owned by then.
static func load_entitled(available: bool) -> void:
	Cosmetics.entitled = Cosmetics.clean_entitled(read_file().get("owned",[])) if available else []

func setup(address: String) -> void:
	base = address
	var stored := read_file()
	device = str(stored.get("device",""))
	if not _valid_device(device):
		device = "app-" + Crypto.new().generate_random_bytes(16).hex_encode()
	stay = stored.get("stay",true) == true
	if stored.get("seen") is Array:
		seen = stored.seen.filter(func(key): return key is String).slice(-SEEN_LIMIT)
	if str(stored.get("server","")) == base:
		token = str(stored.get("token","")).left(128)
		player_name = str(stored.get("name","")).left(20)
		cloud_rev = maxi(0,int(stored.get("rev",0)))
		if token=="" and live.base==base:
			token = live.token
			player_name = live.name
	else:
		Cosmetics.entitled = []

static func _valid_device(value: String) -> bool:
	var regex := RegEx.create_from_string("^[A-Za-z0-9_-]{8,64}$")
	return regex.search(value) != null

func store() -> void:
	live = {"base":base,"token":token,"name":player_name}
	var file := FileAccess.open(FILE, FileAccess.WRITE)
	if file == null:
		return
	file.store_string(JSON.stringify({"device":device,"server":base,"stay":stay,"token":token if stay else "","name":player_name if stay else "","owned":Cosmetics.entitled,"rev":cloud_rev,"seen":seen}))
	file.close()

func set_cloud_rev(value: int) -> void:
	cloud_rev = value
	store()

func signed_in() -> bool:
	return not token.is_empty()

func set_session(value: String, keep: bool) -> void:
	token = value
	stay = keep
	cloud_rev = 0
	me = {}
	sent_look = {}
	store()
	session_changed.emit()

func sign_out() -> void:
	token = ""
	player_name = ""
	cloud_rev = 0
	me = {}
	sent_look = {}
	queue = queue.filter(func(job): return not job.auth)
	Cosmetics.entitled = []
	store()
	session_changed.emit()

# ---------- requests ----------
static func valid_endpoint(value: String) -> bool:
	var regex := RegEx.create_from_string("^(https://[A-Za-z0-9.-]+(:[0-9]+)?|http://(localhost|127\\.0\\.0\\.1)(:[0-9]+)?)/?$")
	return regex.search(value) != null

func available() -> bool:
	return valid_endpoint(base)

func busy() -> bool:
	return not active.is_empty()

# body null = GET. done(code: int, answer: Dictionary); code 0 = no connection. Always called exactly once.
func send(path: String, body: Variant = null, done: Callable = Callable(), quiet: bool = false) -> bool:
	if not available() or queue.size() >= QUEUE_LIMIT:
		if done.is_valid():
			done.call_deferred(0,{"error":"No connection"})
		return false
	queue.append({"path":path,"body":body,"done":done,"quiet":quiet,"auth":not token.is_empty(),"token":token})
	_next()
	return true

func waiting_for(path: String) -> bool:
	return str(active.get("path","")) == path or queue.any(func(job): return job.path == path)

func _next() -> void:
	if not active.is_empty() or queue.is_empty() or not is_inside_tree():
		return
	if request == null:
		request = HTTPRequest.new()
		request.timeout = 12.0
		request.max_redirects = 0
		request.body_size_limit = 524288
		add_child(request)
		request.request_completed.connect(_completed)
	active = queue.pop_front()
	if not active.quiet:
		busy_changed.emit(true)
	var headers := PackedStringArray(["Content-Type: application/json"])
	if active.token != "":
		headers.append("Authorization: Bearer " + active.token)
	var post: bool = active.body != null
	if request.request(base.trim_suffix("/")+active.path,headers,HTTPClient.METHOD_POST if post else HTTPClient.METHOD_GET,JSON.stringify(active.body) if post else "") != OK:
		_finish(0,{"error":"No connection"})

func _completed(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	var json := JSON.new()
	if result != HTTPRequest.RESULT_SUCCESS or json.parse(body.get_string_from_utf8()) != OK or not json.data is Dictionary:
		_finish(0,{"error":"No connection"})
		return
	_finish(code,json.data)

func _finish(code: int, answer: Dictionary) -> void:
	var job := active
	active = {}
	if not job.quiet:
		busy_changed.emit(false)
	# Only the session that asked can be ended by a 401 (an old answer must not sign out a new session).
	if code == 401 and str(answer.get("error","")) == "Sign in required" and job.token != "" and job.token == token:
		sign_out()
	if code == 200:
		if answer.get("owned") is Array and job.token == token and token != "":
			set_owned(answer.owned)
		if job.path == "/me":
			me = answer
			if answer.get("player") is Dictionary:
				player_name = str(answer.player.get("name",""))
			store()
		elif job.path == "/config":
			config = answer
	if job.done.is_valid():
		job.done.call(code,answer)
	if code == 200:
		state_changed.emit()
	_next()

func set_owned(items: Array) -> void:
	var clean := Cosmetics.clean_entitled(items)
	if clean == Cosmetics.entitled:
		return
	Cosmetics.entitled = clean
	store()
	session_changed.emit()

# ---------- things the game asks ----------
func refresh() -> void:
	if not available():
		return
	send("/config",null,Callable(),true)
	if signed_in():
		send("/me",null,Callable(),true)

func unread() -> int:
	return int(me.get("inbox",0)) if signed_in() else 0

func running_events(now: int = int(Time.get_unix_time_from_system())) -> Array:
	var events: Variant = config.get("events",[])
	return (events as Array).filter(func(e): return e is Dictionary and int(e.get("starts",0)) <= now and int(e.get("ends",0)) > now) if events is Array else []

# ---------- what the shop wants to point out ----------
const SEEN_LIMIT := 60

static func offer_key(offer: Dictionary) -> String:
	return "%s:%d" % [str(offer.get("id","")).left(40),int(offer.get("promo_ends",offer.get("ends",0)))]

# One offer for the line on the menu, or nothing. Gifts stay until they are collected, everything else
# is shown until the player has seen the shop once. Owned looks never show up.
func spotlight(now: int = int(Time.get_unix_time_from_system())) -> Dictionary:
	var list: Variant = config.get("spotlight",[])
	if not list is Array or too_old():
		return {}
	for offer in list:
		if not offer is Dictionary or not offer.get("items") is Array:
			continue
		var ends := int(offer.get("ends",0))
		if (ends>0 and ends<=now) or offer.items.all(func(id): return id in Cosmetics.entitled) and not offer.items.is_empty():
			continue
		if offer.get("why","")=="gift" or not offer_key(offer) in seen:
			return offer
	return {}

func offers_seen(offers: Array) -> void:
	var fresh := offers.map(func(offer): return offer_key(offer)).filter(func(key): return key not in seen)
	if fresh.is_empty():
		return
	seen = (seen+fresh).slice(-SEEN_LIMIT)
	store()

# Extra coins in percent for signed-in players while an event runs.
func coin_bonus(now: int = int(Time.get_unix_time_from_system())) -> int:
	var best := 0
	if signed_in():
		for event in running_events(now):
			best = maxi(best,clampi(int(event.get("coin_bonus",0)),0,BONUS_LIMIT))
	return best

# The server can demand a newer app before online pages may be used.
func too_old() -> bool:
	return int(config.get("min_code",0)) > BuildInfo.CODE

func report_score(board: String, value: int) -> void:
	if signed_in() and value > 0 and not too_old():
		send("/scores",{"board":board,"value":value},Callable(),true)

func report_boss(damage: int, done: Callable = Callable()) -> void:
	if signed_in() and damage > 0 and not too_old():
		send("/worldboss/hit",{"damage":mini(damage,50000)},done,true)
