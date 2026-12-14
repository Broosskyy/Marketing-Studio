extends RefCounted

const LIMIT = 1000000000
const KEYS = ["runs","bosses","elites","stations","expeditions","best_mass"]
const KIT_NAMES = ["Standard","Scout","Bulwark","Engineer"]
const KIT_NAMES_DE = ["Standard","Späher","Bastion","Techniker"]

static func defaults() -> Dictionary:
	return {"runs":0,"bosses":0,"elites":0,"stations":0,"expeditions":0,"best_mass":0}

static func clean(raw: Variant) -> Dictionary:
	var result := defaults()
	if not raw is Dictionary:
		return result
	for key in KEYS:
		var value: Variant = raw.get(key,0)
		if (value is int or value is float) and is_finite(float(value)):
			result[key] = int(clampf(float(value),0.0,float(LIMIT)))
	return result

static func unlocked(profile: Dictionary, kit: int) -> bool:
	match kit:
		0: return true
		1: return int(profile.get("runs",0))>=3
		2: return int(profile.get("elites",0))>=3
		3: return int(profile.get("stations",0))>=5
		_: return false

static func record(profile: Dictionary, summary: Dictionary) -> Array[int]:
	var before: Array[int] = []
	for i in range(1,4):
		if not unlocked(profile,i):
			before.append(i)
	profile.runs = mini(LIMIT,int(profile.get("runs",0))+1)
	for key in ["bosses","elites","stations","expeditions"]:
		profile[key] = mini(LIMIT,int(profile.get(key,0))+maxi(0,int(summary.get(key,0))))
	profile.best_mass = mini(LIMIT,maxi(int(profile.get("best_mass",0)),int(summary.get("best_mass",0))))
	var earned: Array[int] = []
	for i in before:
		if unlocked(profile,i):
			earned.append(i)
	return earned
