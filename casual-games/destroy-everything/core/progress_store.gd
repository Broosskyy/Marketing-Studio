extends RefCounted

# Per-title storage; no accounts or network. A backup survives a failed write.
const PATH = "user://progress.json"
const BACKUP = "user://progress.backup.json"
const TEMP = "user://progress.tmp"
const MAX_COINS = 1000000000000

static func defaults() -> Dictionary:
	return {"version": 1, "coins": 0, "power": 1, "auto": 0, "stage": 1,
		"broken": 0, "best_combo": 0, "effects": true, "sound": true,
		"prestige": 0, "last_seen": 0, "language": "en", "collection": {}}

static func _read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		return {}
	if parsed.get("version", 0) != 1:
		return {}
	var data = defaults()
	for key in ["coins", "power", "auto", "stage", "broken", "best_combo", "prestige", "last_seen"]:
		var value: Variant = parsed.get(key, data[key])
		if value is int or value is float:
			if is_finite(float(value)):
				data[key] = int(clampf(float(value), 0.0, float(MAX_COINS)))
	data.power = clampi(data.power, 1, 200)
	data.auto = clampi(data.auto, 0, 100)
	data.stage = clampi(data.stage, 1, 1000)
	data.prestige = clampi(data.prestige, 0, 100)
	data.effects = parsed.get("effects", true) == true
	data.sound = parsed.get("sound", true) == true
	data.language = "de" if parsed.get("language", "en") == "de" else "en"
		var collection: Variant = parsed.get("collection", {})
	if collection is Dictionary:
		for key in collection:
			var id := String(key)
			var count: Variant = collection[key]
			if id.is_valid_int() and int(id) >= 0 and int(id) < 25 and (count is int or count is float) and is_finite(float(count)):
				data.collection[id] = int(clampf(float(count), 0.0, float(MAX_COINS)))
	return data

static func load_state() -> Dictionary:
	var data = _read(PATH)
	if data.is_empty():
		data = _read(BACKUP)
	return defaults() if data.is_empty() else data

static func save_state(data: Dictionary) -> bool:
	var file = FileAccess.open(TEMP, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(data))
	file.flush()
	var error = file.get_error()
	file.close()
	if error != OK:
		return false
	var target = ProjectSettings.globalize_path(PATH)
	var backup = ProjectSettings.globalize_path(BACKUP)
	var temp = ProjectSettings.globalize_path(TEMP)
	if FileAccess.file_exists(PATH):
		if not _read(PATH).is_empty():
			if DirAccess.copy_absolute(target, backup) != OK:
				return false
	return DirAccess.rename_absolute(temp, target) == OK

# Pure calculation: at most 8 hours, no credit for clock rollback or old saves.
static func offline_reward(data: Dictionary, now: int) -> int:
	var previous := int(data.get("last_seen", 0))
	if previous <= 0 or now <= previous or int(data.get("auto", 0)) <= 0:
		return 0
	var seconds := mini(28800, now - previous)
	return mini(MAX_COINS, int(seconds / 10) * int(data.auto) * int(data.stage) * (1 + int(data.get("prestige", 0))))

static func prestige_requirement(data: Dictionary) -> int:
	return 25 + int(data.get("prestige", 0)) * 5

static func prestige_reset(data: Dictionary) -> bool:
	if int(data.get("prestige", 0)) >= 100 or int(data.stage) < prestige_requirement(data):
		return false
	data.prestige = int(data.get("prestige", 0)) + 1
	data.stage = 1
	data.power = 1
	data.auto = 0
	data.coins = 0
	return true
