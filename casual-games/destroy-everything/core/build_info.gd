extends RefCounted
# Single source for the visible version. Keep in sync with export_presets.cfg
# (version/name and version/code); a gameplay check enforces this.
const VERSION := "1.0.0-beta.4"
const CODE := 13
const CHANNEL := "Beta"
# Two editions of the same app (same package id, same save):
#   offline - the normal export presets: no ONLINE entry, no network use, no internet permission
#   online  - the "Online" presets carry the feature tag "online_edition"; the server address comes from
#             the project setting destroy_online/base_url, which the build workflow fills in
# A later online build is a normal update of the offline app, so nobody loses progress.
const ONLINE_TAG := "online_edition"

# Local test server (online/README.md): start the desktop game with
#   godot --path . -- --online=http://127.0.0.1:8080
static func test_url(args: PackedStringArray = OS.get_cmdline_user_args()) -> String:
	# On Android any other app could start the game with options, so the finished app ignores this one.
	if OS.has_feature("android"):
		return _device_test_url() if OS.is_debug_build() else ""
	for arg in args:
		if arg.begins_with("--online="):
			return arg.substr(9).strip_edges().trim_suffix("/")
	return ""

# Test builds on a phone read the address from a file (tools/android_billing_check.py): Android does not hand
# start options from outside to the game.
static var device_url := "?"

static func _device_test_url() -> String:
	if device_url=="?":
		device_url = FileAccess.get_file_as_string("user://test_server.txt").strip_edges() if FileAccess.file_exists("user://test_server.txt") else ""
	return device_url

static func online_url(args: PackedStringArray = OS.get_cmdline_user_args(), online_build: bool = OS.has_feature(ONLINE_TAG)) -> String:
	var local := test_url(args)
	if local!="" or not online_build:
		return local
	var address := String(ProjectSettings.get_setting("destroy_online/base_url","")).strip_edges().trim_suffix("/")
	return address if address.begins_with("https://") else ""

static func online_available(args: PackedStringArray = OS.get_cmdline_user_args(), online_build: bool = OS.has_feature(ONLINE_TAG)) -> bool:
	return online_url(args,online_build)!=""
