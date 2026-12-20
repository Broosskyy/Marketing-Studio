extends Node
# Optional "new version available" hint for the main menu (never a popup).
#
# OFF in this build: URL is empty, so no network request is ever made.
# To switch it on (needs the owner's approval and a privacy-policy update, because it
# contacts a server): publish a version.json next to the web build, e.g.
#   {"latest_code": 11, "latest_version": "1.0.0-beta.2",
#    "urls": {"android": "https://play.google.com/store/apps/details?id=com.broosskyy.destroyeverything",
#             "web": "https://broosskyy.github.io/Marketing-Studio/"}}
# and put its https address into URL. Google Play itself installs updates; this only tells
# players that one exists and opens the store page when they tap it.
const URL := ""
const TIMEOUT := 6.0

signal checked(info: Dictionary)

var request: HTTPRequest

static func enabled() -> bool:
	return URL.begins_with("https://")

static func platform() -> String:
	if OS.has_feature("web"):
		return "web"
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

func start(local_code: int) -> bool:
	if not enabled() or request != null:
		return false
	request = HTTPRequest.new()
	request.timeout = TIMEOUT
	add_child(request)
	request.request_completed.connect(func(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
		var info := none()
		if result == HTTPRequest.RESULT_SUCCESS and code == 200:
			var json := JSON.new()
			if json.parse(body.get_string_from_utf8()) == OK:
				info = evaluate(json.data, local_code, platform())
		request.queue_free()
		checked.emit(info))
	if request.request(URL) != OK:
		request.queue_free()
		request = null
		return false
	return true
