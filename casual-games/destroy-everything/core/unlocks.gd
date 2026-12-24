extends RefCounted
# Progressive unlocks: a new player starts with one arena and the PLAY button; each World Eater win
# opens more. Anything a save already has progress in stays open, so no existing player loses access.

# World Eater mode index -> wins needed (indices as in the World Eater mode picker).
const MODE_WINS := {0:0, 1:1, 2:2, 4:3, 5:4, 16:5, 7:2, 13:2, 15:1, 12:2, 3:3, 8:3, 9:3, 11:4, 10:5, 6:5}
const MODE_NAMES := {1:"Reactor Complex", 2:"Cargo Harbor", 4:"Frost Foundry", 5:"Magma Forge", 16:"Neon City", 7:"Survival", 13:"Defense", 14:"Endless Defense", 15:"Duel", 12:"Weekly Boss", 3:"Adventure", 8:"Endless", 9:"Daily Endless", 11:"Dungeon", 10:"Boss Hunt", 6:"Grand Expedition"}
# Menu features: [counter, amount]. Counter "runs" = World Eater runs played, "wins" = World Eater wins.
const FEATURES := {
	"hero": ["runs",1], "rewards": ["runs",1], "workshop": ["runs",1],
	"shop": ["wins",1], "pass": ["wins",1], "kits": ["wins",1],
	"minigames": ["wins",2], "collection": ["wins",2], "records": ["wins",2]}
# One-line explanations for the menu help page and the "NEW" goal line.
const FEATURE_HELP := {
	"play": "PLAY: World Eater - smash everything, grow and beat the boss. More modes open with wins.",
	"event": "Event: a new goal every week with three reward tiers.",
	"rewards": "Rewards: everything ready to collect in one place.",
	"hero": "Hero: equip gear and open chests - stronger in every run.",
	"shop": "Shop: trade coins and crystals for upgrades.",
	"collection": "Trophies: everything you smash counts and gives lasting damage.",
	"pass": "Destroyer Pass: earn XP by playing and unlock 30 reward levels.",
	"records": "Records: your best runs and scores.",
	"minigames": "Minigames: Classic, Destroyer Rush and Tower Defense for a quick break."}
const FEATURE_NAMES := {"hero":"Hero", "rewards":"Rewards", "workshop":"Workshop", "shop":"Shop", "pass":"Destroyer Pass", "kits":"Starting kits", "minigames":"Minigames", "collection":"Trophies", "records":"Records"}

static func wins(data: Dictionary) -> int:
	return int(data.get("eater_wins",0))+int(data.get("survival_wins",0))+int(data.get("defense_wins",0))

static func runs(data: Dictionary) -> int:
	var career: Variant = data.get("eater_career",{})
	return int(career.get("runs",0)) if career is Dictionary else 0

static func mode_requirement(index: int) -> int:
	return int(MODE_WINS.get(index,0))

static func mode_unlocked(data: Dictionary, index: int) -> bool:
	if index==14:
		# Endless Defense opens with the first won Defense, not with a win count.
		return int(data.get("defense_wins",0))>0 or int(data.get("defense_endless_best",0))>0
	return wins(data)>=mode_requirement(index) or _mode_has_progress(data,index)

static func _mode_has_progress(data: Dictionary, index: int) -> bool:
	match index:
		1,2,4,5,16:
			var career: Variant = data.get("eater_career",{})
			var region := 5 if index==16 else index if index<3 else index-1
			if career is Dictionary and career.get("regions",[]) is Array and region<(career.regions as Array).size():
				var stats: Variant = career.regions[region]
				return stats is Dictionary and int(stats.get("runs",0))>0
			return false
		3: return int(data.get("eater_expedition_best",0))>0
		6: return int(data.get("eater_grand_best",0))>0
		7: return int(data.get("survival_best",0))>0
		13: return int(data.get("defense_best",0))>0
		8,9: return int(data.get("eater_endless_best",0))>0
		10: return int(data.get("eater_hunt_best",0))>0
		11: return int(data.get("eater_dungeon_floors",0))>0
		12:
			var weekly: Variant = data.get("weekly_boss",{})
			return weekly is Dictionary and int(weekly.get("best",0))>0
	return false

static func feature_unlocked(data: Dictionary, name: String) -> bool:
	var rule: Array = FEATURES.get(name,["runs",0])
	var have := runs(data) if rule[0]=="runs" else wins(data)
	return have>=int(rule[1]) or _feature_has_progress(data,name)

static func _feature_has_progress(data: Dictionary, name: String) -> bool:
	var hero: Variant = data.get("hero",{})
	match name:
		"hero","rewards": return hero is Dictionary and int(hero.get("xp",0))>0
		"workshop": return data.get("eater_workshop",[]) is Array and (data.eater_workshop as Array).any(func(level): return int(level)>0)
		"shop": return int(data.get("coins",0))>0 or (hero is Dictionary and int(hero.get("scrap",0))>0)
		"pass":
			var pass_state: Variant = data.get("destroyer_pass",{})
			return pass_state is Dictionary and int(pass_state.get("xp",0))>0
		"minigames": return int(data.get("stage",1))>1 or int(data.get("prestige",0))>0 or int(data.get("rush_best",0))>0 or int(data.get("boss_rush_best",0))>0 or int(data.get("daily_rush_wins",0))>0
		"collection": return data.get("collection",{}) is Dictionary and not (data.collection as Dictionary).is_empty()
	return false

# Everything currently open, as ids, to announce what a run just unlocked.
static func open_ids(data: Dictionary) -> Array[String]:
	var ids: Array[String] = []
	for index in MODE_NAMES.keys():
		if mode_unlocked(data,index):
			ids.append("mode:%d" % index)
	for name in FEATURES.keys():
		if feature_unlocked(data,name):
			ids.append("feature:"+name)
	return ids

static func display_name(id: String) -> String:
	var parts := id.split(":")
	return MODE_NAMES.get(int(parts[1]),"") if parts[0]=="mode" else FEATURE_NAMES.get(parts[1],"")
