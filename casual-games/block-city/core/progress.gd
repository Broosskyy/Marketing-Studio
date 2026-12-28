extends RefCounted
# Save file, level, tasks of the day and looks. Everything stays on the device.
const Fight = preload("res://core/city_fight.gd")
const PATH := "user://block_city.json"
const BACKUP := "user://block_city.backup.json"
const TEMP := "user://block_city.tmp"
# Written by a newer game: kept untouched, so an older game can never destroy it.
const FUTURE := "user://block_city.future.json"
const VERSION := 1
const MOST := 1000000000
const TOP_LEVEL := 50

# Paint 0 to 7 belong to the fighters of the city, these follow after them (ui/city_models.gd).
# Looks change colours only, never strength.
const LOOKS := [
	{"key":"blue","name":["Blue","Blau"],"price":0,"level":1,"paint":"#3f7fd0","scarf":"#d8432c"},
	{"key":"ember","name":["Ember","Glut"],"price":2500,"level":1,"paint":"#c8502f","scarf":"#f2c14e"},
	{"key":"forest","name":["Forest","Wald"],"price":5000,"level":2,"paint":"#4f8a4a","scarf":"#f1ead8"},
	{"key":"sun","name":["Sun","Sonne"],"price":9000,"level":4,"paint":"#d9a52c","scarf":"#2b4fae"},
	{"key":"violet","name":["Violet","Violett"],"price":15000,"level":6,"paint":"#7a52c0","scarf":"#4ee0c0"},
	{"key":"ice","name":["Ice","Eis"],"price":24000,"level":9,"paint":"#c6dfee","scarf":"#2f7fe0"},
	{"key":"night","name":["Night","Nacht"],"price":36000,"level":12,"paint":"#3a4152","scarf":"#e0325a"},
	{"key":"rose","name":["Rose","Rose"],"price":60000,"level":16,"paint":"#e07a9c","scarf":"#fff4d6"}]
# Tasks of the day: what, how often, coins.
const TASKS := [
	{"key":"kills","goal":10,"pay":900,"text":["Knock out %d fighters","Schlage %d Kämpfer k.o."]},
	{"key":"broken","goal":250,"pay":700,"text":["Break %d blocks","Zerstöre %d Blöcke"]},
	{"key":"wins","goal":1,"pay":1200,"text":["Win %d match","Gewinne %d Runde"]}]

static func defaults() -> Dictionary:
	return {"version":VERSION,"language":"de" if OS.get_locale_language().begins_with("de") else "en","coins":0,"xp":0,
		"look_speed":1,"effects":true,"vibration":true,"music_volume":80,"sound_volume":100,"helped":false,
		"looks":["blue"],"look":"blue","tasks":{"day":0,"kills":0,"broken":0,"wins":0,"paid":[]},"city":Fight.clean({})}

static func number(value: Variant, other: int, least: int, most: int) -> int:
	return clampi(int(value),least,most) if (value is int or value is float) and is_finite(float(value)) else other

static func clean(raw: Variant) -> Dictionary:
	var data := defaults()
	if not raw is Dictionary: return data
	if raw.get("language") in ["en","de"]: data.language = raw.language
	data.coins = number(raw.get("coins"),0,0,MOST)
	data.xp = number(raw.get("xp"),0,0,MOST)
	data.look_speed = number(raw.get("look_speed"),1,0,2)
	for key in ["music_volume","sound_volume"]: data[key] = number(raw.get(key),data[key],0,100)
	for key in ["effects","vibration","helped"]:
		if raw.get(key) is bool: data[key] = raw[key]
	if raw.get("looks") is Array:
		for one in LOOKS:
			if one.key in raw.looks and not one.key in data.looks: data.looks.append(one.key)
	if raw.get("look") in data.looks: data.look = raw.look
	var tasks: Variant = raw.get("tasks")
	if tasks is Dictionary:
		data.tasks.day = number(tasks.get("day"),0,0,MOST)
		for one in TASKS:
			data.tasks[one.key] = number(tasks.get(one.key),0,0,one.goal)
			if tasks.get("paid") is Array and one.key in tasks.paid: data.tasks.paid.append(one.key)
	data.city = Fight.clean(raw.get("city",{}))
	return data

static func _read(path: String) -> Variant:
	if not FileAccess.file_exists(path): return null
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path))!=OK or not json.data is Dictionary: return null
	var version := number(json.data.get("version"),0,0,MOST)
	if version<1: return null
	if version>VERSION:
		if not FileAccess.file_exists(FUTURE): DirAccess.copy_absolute(ProjectSettings.globalize_path(path),ProjectSettings.globalize_path(FUTURE))
		return null
	return json.data

static func load_state() -> Dictionary:
	for path in [PATH,BACKUP]:
		var raw: Variant = _read(path)
		if raw!=null: return clean(raw)
	return defaults()

# First a new file, then the old one becomes the backup: a break at any moment leaves one good save.
static func save_state(data: Dictionary) -> bool:
	var file := FileAccess.open(TEMP,FileAccess.WRITE)
	if file==null: return false
	file.store_string(JSON.stringify(data))
	file.close()
	if file.get_error()!=OK or _read(TEMP)==null: return false
	var at := func(path: String) -> String: return ProjectSettings.globalize_path(path)
	if _read(PATH)!=null: DirAccess.copy_absolute(at.call(PATH),at.call(BACKUP))
	return DirAccess.rename_absolute(at.call(TEMP),at.call(PATH))==OK

# --- level
static func xp_for(level: int) -> int:
	return (level-1)*150+(level-1)*(level-2)*30

static func level(xp: int) -> int:
	var at := 1
	while at<TOP_LEVEL and xp>=xp_for(at+1): at += 1
	return at

# --- looks
static func look_number(key: String) -> int:
	for i in LOOKS.size():
		if LOOKS[i].key==key: return i
	return 0

static func can_buy(data: Dictionary, index: int) -> bool:
	return not LOOKS[index].key in data.looks and int(data.coins)>=int(LOOKS[index].price) and level(data.xp)>=int(LOOKS[index].level)

static func take_look(data: Dictionary, index: int) -> bool:
	var key: String = LOOKS[index].key
	if not key in data.looks:
		if not can_buy(data,index): return false
		data.coins = int(data.coins)-int(LOOKS[index].price)
		data.looks.append(key)
	data.look = key
	return true

# --- after a match
static func today() -> int:
	var now := Time.get_datetime_dict_from_system()
	return int(Time.get_unix_time_from_datetime_dict({"year":now.year,"month":now.month,"day":now.day,"hour":0,"minute":0,"second":0})/86400)

static func new_day(data: Dictionary, day: int) -> void:
	# A clock that was turned back does not bring the tasks back.
	if day>int(data.tasks.day): data.tasks = {"day":day,"kills":0,"broken":0,"wins":0,"paid":[]}

# Adds everything of a finished match. Returns what was earned, empty when there is nothing (free building, second call).
static func settle(data: Dictionary, fight, day: int) -> Dictionary:
	var got: Dictionary = fight.settle(data)
	if got.is_empty(): return got
	var before := level(data.xp)
	data.xp = mini(MOST,int(data.xp)+int(got.xp))
	new_day(data,day)
	got.tasks = []
	for one in TASKS:
		var more: int = {"kills":fight.me.kills,"broken":fight.broken,"wins":int(fight.won)}[one.key]
		data.tasks[one.key] = mini(int(one.goal),int(data.tasks[one.key])+more)
		if int(data.tasks[one.key])>=int(one.goal) and not one.key in data.tasks.paid:
			data.tasks.paid.append(one.key)
			got.tasks.append(one.key)
			got.coins = int(got.coins)+int(one.pay)
			data.coins = mini(MOST,int(data.coins)+int(one.pay))
	got.level = level(data.xp)
	got.level_pay = 0
	for step in range(before+1,int(got.level)+1): got.level_pay += 200*step
	data.coins = mini(MOST,int(data.coins)+int(got.level_pay))
	got.level_up = int(got.level)>before
	return got
