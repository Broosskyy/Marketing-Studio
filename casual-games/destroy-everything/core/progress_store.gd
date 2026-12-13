extends RefCounted

# Per-title storage; no accounts or network. A backup survives a failed write.
const PATH = "user://progress.json"
const BACKUP = "user://progress.backup.json"
const TEMP = "user://progress.tmp"
const MAX_COINS = 1000000000000

static func defaults() -> Dictionary:
	return {"version": 1, "coins": 0, "power": 1, "auto": 0, "stage": 1,
		"broken": 0, "best_combo": 0, "effects": true}

static func _read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		return {}
	if parsed.get("version", 0) != 1:
		return {}
	var data = defaults()
	for key in ["coins", "power", "auto", "stage", "broken", "best_combo"]:
		var value: Variant = parsed.get(key, data[key])
		if value is int or value is float:
			if is_finite(float(value)):
				data[key] = int(clampf(float(value), 0.0, float(MAX_COINS)))
	data.power = clampi(data.power, 1, 200)
	data.auto = clampi(data.auto, 0, 100)
	data.stage = clampi(data.stage, 1, 1000)
	data.effects = parsed.get("effects", true) == true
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
