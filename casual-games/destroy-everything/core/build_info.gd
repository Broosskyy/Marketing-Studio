extends RefCounted
# Single source for the visible version. Keep in sync with export_presets.cfg
# (version/name and version/code); a gameplay check enforces this.
const VERSION := "1.0.0-beta.2"
const CODE := 11
const CHANNEL := "Beta"
# Online play needs a hosted server (not chosen yet). Off: no ONLINE entry in the menu, no network use.
const ONLINE_ENABLED := false

# Local test server (online/README.md): start the desktop game with
#   godot --path . -- --online=http://127.0.0.1:8080
# Only then the ONLINE entry appears (account, cloud save, rankings). Release builds stay offline.
static func online_url(args: PackedStringArray = OS.get_cmdline_user_args()) -> String:
	for arg in args:
		if arg.begins_with("--online="):
			return arg.substr(9).strip_edges().trim_suffix("/")
	return ""

static func online_available(args: PackedStringArray = OS.get_cmdline_user_args()) -> bool:
	return ONLINE_ENABLED or online_url(args)!=""
