extends RefCounted
# Single source for the visible version. Keep in sync with export_presets.cfg
# (version/name and version/code); a gameplay check enforces this.
const VERSION := "1.0.0-beta.1"
const CODE := 10
const CHANNEL := "Beta"
# Online play needs a hosted server (not chosen yet). Off: no ONLINE entry in the menu, no network use.
const ONLINE_ENABLED := false
