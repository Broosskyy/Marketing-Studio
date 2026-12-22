extends Node
# How each edition gets new versions. Nothing here downloads or installs an app itself.
#   Android (both editions)  Google Play installs updates by itself.
#   Online edition           additionally asks its own server (/version.json) and shows
#                            "UPDATE" as the next goal in the main menu; the tap opens the store page.
#   Web build                the browser fetches a new build in the background (service worker). It is
#                            switched on at the next start, or at once when the player taps "UPDATE".
#   Offline edition          makes no request at all.
const TIMEOUT := 6.0
const WEB_INTERVAL := 1800.0

signal checked(info: Dictionary)

var request: HTTPRequest

static func platform() -> String:
	if OS.has_feature("web"):
		return "ios" if OS.has_feature("web_ios") else "web"
	if OS.has_feature("android"):
		return "android"
	return "desktop"

static func none() -> Dictionary:
	return {"available": false, "version": "", "url": ""}

# Pure check, used by tests: is the published build newer than this one, with a safe link?
static func evaluate(remote: Variant, local_code: int, where: String) -> Dictionary:
	if not (remote is Dictionary):
		return none()
	var code := int(remote.get("latest_code", 0)) if (remote.get("latest_code", 0) is int or remote.get("latest_code", 0) is float) else 0
	var urls: Variant = remote.get("urls", {})
	var link := str(urls.get(where, "")) if urls is Dictionary else ""
	if code <= local_code or not link.begins_with("https://"):
		return none()
	return {"available": true, "version": str(remote.get("latest_version", "")).left(24), "url": link}

# Web only, called by the loading screen before anything else runs: a build that was fetched during the
# last visit is switched on now. At most once a minute, so a failing update can never loop.
static func switch_on_waiting_web_build() -> bool:
	if not OS.has_feature("web") or not JavaScriptBridge.pwa_needs_update():
		return false
	if JavaScriptBridge.eval("(function(){try{var n=Date.now();if(n-Number(sessionStorage.getItem('de_update')||0)<60000)return 1;sessionStorage.setItem('de_update',String(n));return 0}catch(e){return 1}})()", true) != 0:
		return false
	return JavaScriptBridge.pwa_update() == OK

# address: the server of the online edition, empty in the offline edition.
func start(local_code: int, address: String = "") -> bool:
	if OS.has_feature("web"):
		if JavaScriptBridge.pwa_needs_update():
			_web_build_ready.call_deferred()
		else:
			JavaScriptBridge.pwa_update_available.connect(_web_build_ready)
			# A tab can stay open for days: look for a new build shortly after the start and every half hour.
			var clock := Timer.new()
			clock.timeout.connect(func() -> void:
				clock.wait_time = WEB_INTERVAL
				JavaScriptBridge.eval("navigator.serviceWorker&&navigator.serviceWorker.getRegistration().then(function(r){return r&&r.update()}).catch(function(){})", true))
			add_child(clock)
			clock.start(4.0)
		return false
	if address == "" or request != null:
		return false
	request = HTTPRequest.new()
	request.timeout = TIMEOUT
	request.max_redirects = 0
	add_child(request)
	request.request_completed.connect(func(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
		var info := none()
		if result == HTTPRequest.RESULT_SUCCESS and code == 200:
			var json := JSON.new()
			if json.parse(body.get_string_from_utf8()) == OK:
				info = evaluate(json.data, local_code, platform())
		request.queue_free()
		checked.emit(info))
	if request.request(address + "/version.json") != OK:
		request.queue_free()
		request = null
		return false
	return true

func _web_build_ready() -> void:
	checked.emit({"available": true, "version": "", "url": "", "web": true})

# The player tapped "UPDATE".
static func follow(info: Dictionary) -> void:
	if info.get("web", false):
		JavaScriptBridge.pwa_update()
	elif str(info.get("url", "")).begins_with("https://"):
		OS.shell_open(str(info.url))
