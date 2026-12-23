extends RefCounted
# Trophies: what the World Eater mech has smashed, over all runs. Every enemy, elite, boss and kind of
# object has six levels; each level gives a little damage for good. Nothing to claim, no deadline.
# The save holds only the counts ("trophies"), levels and bonus are always worked out from them.
const PAGES := ["foes","bosses","objects"]
const LEVELS := 6
const LIMIT := 1000000000
const DAMAGE_PER_LEVEL := 0.002
const COINS := [500,1000,2000,4000,8000,16000]
# How often something shows up in a run decides its goals.
const GOALS := {
	"common": [20,100,400,1200,3500,10000],
	"some": [10,50,200,600,1800,5000],
	"rare": [3,15,50,150,400,1000],
	"boss": [1,5,15,40,100,250],
	"object": [50,300,1200,4000,12000,35000]}
const ENTRIES := {
	"foe_0": {"page":"foes","goal":"common","name":"Scout bot"},
	"foe_1": {"page":"foes","goal":"common","name":"Gunner bot"},
	"foe_2": {"page":"foes","goal":"common","name":"Brute"},
	"foe_6": {"page":"foes","goal":"some","name":"Bomber"},
	"foe_7": {"page":"foes","goal":"some","name":"Swarm drone"},
	"foe_9": {"page":"foes","goal":"some","name":"Runner"},
	"foe_3": {"page":"foes","goal":"some","name":"Repair drone"},
	"foe_4": {"page":"foes","goal":"some","name":"Shield guard"},
	"foe_5": {"page":"foes","goal":"some","name":"Mortar"},
	"foe_8": {"page":"foes","goal":"rare","name":"Loot drone"},
	"elite_0": {"page":"bosses","goal":"rare","name":"Elite: Rammer"},
	"elite_1": {"page":"bosses","goal":"rare","name":"Elite: Barrage"},
	"elite_2": {"page":"bosses","goal":"rare","name":"Elite: Bulwark"},
	"boss_0": {"page":"bosses","goal":"boss","name":"Iron Colossus"},
	"boss_1": {"page":"bosses","goal":"boss","name":"Reactor Sentinel"},
	"boss_2": {"page":"bosses","goal":"boss","name":"Harbor Leviathan"},
	"boss_3": {"page":"bosses","goal":"boss","name":"Frost Warden"},
	"boss_4": {"page":"bosses","goal":"boss","name":"Magma Titan"},
	"boss_5": {"page":"bosses","goal":"boss","name":"Glitch Tyrant"},
	"boss_overlord": {"page":"bosses","goal":"boss","name":"Overlord"},
	"prop_0": {"page":"objects","goal":"object","name":"Scrapyard"},
	"prop_1": {"page":"objects","goal":"object","name":"Reactor Complex"},
	"prop_2": {"page":"objects","goal":"object","name":"Cargo Harbor"},
	"prop_3": {"page":"objects","goal":"object","name":"Frost Foundry"},
	"prop_4": {"page":"objects","goal":"object","name":"Magma Forge"},
	"prop_5": {"page":"objects","goal":"object","name":"Neon City"},
	"building": {"page":"objects","goal":"common","name":"Buildings"},
	"truck": {"page":"objects","goal":"rare","name":"Trucks"},
	"vault": {"page":"objects","goal":"rare","name":"Vaults"},
	"station": {"page":"objects","goal":"rare","name":"Stations"}}

# Key of something that was just destroyed in the arena. Pickups count for nothing.
static func key(actor: Dictionary, region: int, overlord: bool) -> String:
	var art := int(actor.art)
	match int(actor.kind):
		0: return "prop_%d" % region
		1: return ("elite_%d" if bool(actor.get("elite",false)) else "foe_%d") % art
		2: return "boss_overlord" if overlord else "boss_%d" % region
		3: return "building"
		4: return "vault"
		6: return "truck"
	return ""

static func clean(raw: Variant, career: Dictionary) -> Dictionary:
	var result := {}
	if not raw is Dictionary:
		# Saves from before the trophies: the bosses beaten per region were already counted.
		for region in range((career.regions as Array).size()):
			var stats: Dictionary = career.regions[region]
			var beaten := mini(LIMIT,int(stats.wins)+int(stats.expert_wins))
			if beaten>0:
				result["boss_%d" % region] = beaten
		return result
	for id in ENTRIES:
		var value: Variant = raw.get(id,0)
		if (value is int or value is float) and is_finite(float(value)) and float(value)>=1.0:
			result[id] = int(minf(float(value),float(LIMIT)))
	return result

static func count(state: Dictionary, id: String) -> int:
	return int(state.get(id,0))

static func goals(id: String) -> Array:
	return GOALS[ENTRIES[id].goal]

static func level(state: Dictionary, id: String) -> int:
	var have := count(state,id)
	var reached := 0
	for goal in goals(id):
		reached += int(have>=int(goal))
	return reached

# Count needed for the next level, 0 when everything is reached.
static func next_goal(state: Dictionary, id: String) -> int:
	var at := level(state,id)
	return 0 if at>=LEVELS else int(goals(id)[at])

static func levels(state: Dictionary) -> int:
	var sum := 0
	for id in ENTRIES:
		sum += level(state,id)
	return sum

static func max_levels() -> int:
	return ENTRIES.size()*LEVELS

# Share of damage on top, 0.05 = +5 %.
static func damage_bonus(state: Variant) -> float:
	return DAMAGE_PER_LEVEL*float(levels(state)) if state is Dictionary else 0.0

static func of_page(page: String) -> Array[String]:
	var ids: Array[String] = []
	for id in ENTRIES:
		if ENTRIES[id].page==page:
			ids.append(id)
	return ids

# Adds what a run destroyed. Returns the trophies that rose and the coins for it.
static func add(data: Dictionary, tally: Dictionary) -> Dictionary:
	var risen: Array[Dictionary] = []
	var coins := 0
	var state: Dictionary = data.trophies
	for id in tally:
		if not ENTRIES.has(id):
			continue
		var before := level(state,id)
		state[id] = mini(LIMIT,count(state,id)+maxi(0,int(tally[id])))
		var after := level(state,id)
		for step in range(before,after):
			coins += int(COINS[step])
		if after>before:
			risen.append({"id":id,"level":after,"steps":after-before})
	return {"risen":risen,"coins":coins}
