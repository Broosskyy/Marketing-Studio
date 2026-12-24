extends RefCounted

const LIMIT = 1000000000
const KEYS = ["runs","bosses","elites","stations","expeditions","best_mass","best_chain","blitz","cores_total"]
const KIT_NAMES = ["Standard","Scout","Bulwark","Engineer","Demolisher","Reactor","Phantom"]
const KIT_NAMES_DE = ["Standard","Späher","Bastion","Techniker","Sprengmeister","Reaktor","Phantom"]
const KIT_COUNT = 7
const MASTERY_GOALS = [3,10,25]
const MASTERY_COINS = [5000,15000,40000]
const MASTERY_CRYSTALS = [2,5,10]
const MASTERY_SCRAP = [10,30,70]
const MEDAL_REWARDS = [1000,750,1250,2500]
# Scrapyard, Reactor, Harbor, Frost, Magma, Neon City. Older saves with five regions gain the sixth.
const REGION_COUNT := 6
const REGION_KEYS = ["runs","wins","elites","stations","best","expert_best","expert_wins","hardcore_wins","nightmare_wins"]

static func defaults() -> Dictionary:
	return {"runs":0,"bosses":0,"elites":0,"stations":0,"expeditions":0,"best_mass":0,"best_chain":0,"blitz":0,"cores_total":0,"kit_runs":[0,0,0,0,0,0,0],"kit_wins":[0,0,0,0,0,0,0],"kit_mastery":[0,0,0,0,0,0,0],"kit_xp":[0,0,0,0,0,0,0],"kit_shards":[0,0,0,0,0,0,0],"kit_stars":[0,0,0,0,0,0,0],"regions":[region_defaults(),region_defaults(),region_defaults(),region_defaults(),region_defaults(),region_defaults()]}

static func region_defaults() -> Dictionary:
	return {"runs":0,"wins":0,"elites":0,"stations":0,"best":0,"expert_best":0,"expert_wins":0,"hardcore_wins":0,"nightmare_wins":0}

static func clean(raw: Variant) -> Dictionary:
	var result := defaults()
	if not raw is Dictionary:
		return result
	for key in KEYS:
		var value: Variant = raw.get(key,0)
		if (value is int or value is float) and is_finite(float(value)):
			result[key] = int(clampf(float(value),0.0,float(LIMIT)))
	for key in ["kit_runs","kit_wins","kit_xp","kit_shards","kit_stars"]:
		var values: Variant = raw.get(key,[])
		if values is Array:
			for i in range(mini(KIT_COUNT,values.size())):
				var count: Variant = values[i]
				if (count is int or count is float) and is_finite(float(count)):
					result[key][i] = int(clampf(float(count),0.0,float(LIMIT)))
	for i in range(KIT_COUNT):
		result.kit_wins[i] = mini(int(result.kit_wins[i]),int(result.kit_runs[i]))
		result.kit_stars[i] = mini(int(result.kit_stars[i]),MAX_STARS)
		# Saves from before heroes: credit past runs once, so veterans do not start from zero.
		if not raw.has("kit_xp"):
			result.kit_xp[i] = mini(LIMIT,int(result.kit_runs[i])*80+int(result.kit_wins[i])*60)
			result.kit_shards[i] = mini(LIMIT,int(result.kit_runs[i])+2*int(result.kit_wins[i]))
	var mastery: Variant = raw.get("kit_mastery",[])
	if mastery is Array:
		for i in range(mini(KIT_COUNT,mastery.size())):
			var mask: Variant = mastery[i]
			if (mask is int or mask is float) and is_finite(float(mask)):
				result.kit_mastery[i] = int(clampf(float(mask),0.0,7.0)) & mastery_mask(result,i)
	var regions: Variant = raw.get("regions",[])
	if regions is Array:
		for i in range(mini(REGION_COUNT,regions.size())):
			if not regions[i] is Dictionary:
				continue
			for key in REGION_KEYS:
				var value: Variant = regions[i].get(key,0)
				if (value is int or value is float) and is_finite(float(value)):
					result.regions[i][key] = int(clampf(float(value),0.0,float(LIMIT)))
	return result

static func expert_unlocked(profile: Dictionary, region: int) -> bool:
	return region>=0 and region<REGION_COUNT and int(profile.regions[region].wins)>0

# Danger levels above Expert: 1 Hardcore needs an Expert win, 2 Nightmare a Hardcore win, per region.
static func danger_unlocked(profile: Dictionary, region: int) -> int:
	if region<0 or region>=REGION_COUNT:
		return 0
	var stats: Dictionary = profile.regions[region]
	if int(stats.get("hardcore_wins",0))>0:
		return 2
	return 1 if int(stats.get("expert_wins",0))>0 else 0

static func medal_mask(stats: Dictionary) -> int:
	return int(int(stats.wins)>=1) | (int(int(stats.stations)>=3)<<1) | (int(int(stats.elites)>=2)<<2) | (int(int(stats.expert_wins)>=1)<<3)

static func medal_count(stats: Dictionary) -> int:
	var count := 0
	var mask := medal_mask(stats)
	for i in range(4):
		if (mask & (1<<i))!=0:
			count += 1
	return count

static func record_region(profile: Dictionary, region: int, summary: Dictionary) -> Dictionary:
	if region<0 or region>=REGION_COUNT:
		return {"coins":0,"medals":[]}
	var stats: Dictionary = profile.regions[region]
	var before := medal_mask(stats)
	stats.runs = mini(LIMIT,int(stats.runs)+1)
	stats.elites = mini(LIMIT,int(stats.elites)+maxi(0,int(summary.get("elites",0))))
	stats.stations = mini(LIMIT,int(stats.stations)+maxi(0,int(summary.get("stations",0))))
	var expert: bool = summary.get("expert",false)==true
	var won: bool = summary.get("won",false)==true
	if expert:
		stats.expert_best = mini(LIMIT,maxi(int(stats.expert_best),int(summary.get("score",0))))
		if won:
			stats.expert_wins = mini(LIMIT,int(stats.expert_wins)+1)
			var danger := int(summary.get("danger",0))
			if danger>=1:
				stats.hardcore_wins = mini(LIMIT,int(stats.get("hardcore_wins",0))+1)
			if danger>=2:
				stats.nightmare_wins = mini(LIMIT,int(stats.get("nightmare_wins",0))+1)
	else:
		stats.best = mini(LIMIT,maxi(int(stats.best),int(summary.get("score",0))))
		if won:
			stats.wins = mini(LIMIT,int(stats.wins)+1)
	var changed := medal_mask(stats) & ~before
	var medals: Array[int] = []
	var coins := 0
	for i in range(4):
		if (changed & (1<<i))!=0:
			medals.append(i)
			coins += int(MEDAL_REWARDS[i])
	return {"coins":coins,"medals":medals}

# Heroes: every kit is a hero with a level (XP from runs played with it) and stars
# (bought with that hero's shards, earned only by playing it). Small permanent bonuses.
const LEVEL_CAP := 20
const ABILITY_NAMES = ["Second Wind","Quickstep","Iron Hide","Overclock","Blast Expert","Fast Pulse","Phase Shift"]
const ABILITY_NAMES_DE = ["Zweiter Atem","Schnellschritt","Eisenhaut","Übertakten","Sprengexperte","Schnellimpuls","Phasensprung"]
const ABILITY_TEXT = ["Once per run: +35 HP when below 25 HP","Dash cooldown −30%","−15% damage taken","Orbit blades and rockets +40% damage","Explosive objects: +40% radius and damage","Pulse cooldown −25%","No damage for 0.6 s after a dash"]
const ABILITY_TEXT_DE = ["Einmal pro Lauf: +35 LP unter 25 LP","Dash-Abklingzeit −30%","−15% erlittener Schaden","Orbitklingen und Raketen +40% Schaden","Explosive Objekte: +40% Radius und Schaden","Impuls-Abklingzeit −25%","0,6 s kein Schaden nach einem Dash"]
const MAX_STARS := 5
const STAR_COST := [5,12,25,40,60]

static func level_threshold(level: int) -> int:
	return 60*(level-1)*level

static func kit_level(profile: Dictionary, kit: int) -> int:
	if kit<0 or kit>=KIT_COUNT:
		return 1
	var xp := int(profile.get("kit_xp",[0,0,0,0,0,0,0])[kit])
	var level := 1
	while level<LEVEL_CAP and xp>=level_threshold(level+1):
		level += 1
	return level

static func kit_stars(profile: Dictionary, kit: int) -> int:
	return int(profile.get("kit_stars",[0,0,0,0,0,0,0])[kit]) if kit>=0 and kit<KIT_COUNT else 0

static func star_cost(profile: Dictionary, kit: int) -> int:
	var stars := kit_stars(profile,kit)
	return int(STAR_COST[stars]) if stars<MAX_STARS else 0

# Unlocked characters whose shards are enough for the next star.
static func stars_ready(profile: Dictionary) -> Array[int]:
	var ready: Array[int] = []
	for kit in range(KIT_COUNT):
		var cost := star_cost(profile,kit)
		if cost>0 and unlocked(profile,kit) and int(profile.kit_shards[kit])>=cost:
			ready.append(kit)
	return ready

static func star_up(profile: Dictionary, kit: int) -> bool:
	var cost := star_cost(profile,kit)
	if cost<=0 or not unlocked(profile,kit) or int(profile.kit_shards[kit])<cost:
		return false
	profile.kit_shards[kit] = int(profile.kit_shards[kit])-cost
	profile.kit_stars[kit] = int(profile.kit_stars[kit])+1
	return true

# Flat bonuses on top of the kit's own trade-offs.
static func hero_power(profile: Dictionary, kit: int) -> Dictionary:
	var level := kit_level(profile,kit)
	var stars := kit_stars(profile,kit)
	return {"damage":0.5*float(level-1)+2.0*float(stars),"speed":0.8*float(level-1)+3.0*float(stars)}

static func unlocked(profile: Dictionary, kit: int) -> bool:
	match kit:
		0: return true
		1: return int(profile.get("runs",0))>=3
		2: return int(profile.get("elites",0))>=3
		3: return int(profile.get("stations",0))>=5
		4: return int(profile.get("bosses",0))>=5
		5: return int(profile.get("expeditions",0))>=1
		6: return int(profile.get("best_mass",0))>=100
		_: return false

static func record(profile: Dictionary, summary: Dictionary) -> Array[int]:
	var before: Array[int] = []
	for i in range(1,KIT_COUNT):
		if not unlocked(profile,i):
			before.append(i)
	profile.runs = mini(LIMIT,int(profile.get("runs",0))+1)
	for key in ["bosses","elites","stations","expeditions"]:
		profile[key] = mini(LIMIT,int(profile.get(key,0))+maxi(0,int(summary.get(key,0))))
	profile.best_mass = mini(LIMIT,maxi(int(profile.get("best_mass",0)),int(summary.get("best_mass",0))))
	profile.best_chain = mini(LIMIT,maxi(int(profile.get("best_chain",0)),int(summary.get("best_chain",0))))
	profile.blitz = mini(LIMIT,int(profile.get("blitz",0))+maxi(0,int(summary.get("blitz",0))))
	profile.cores_total = mini(LIMIT,int(profile.get("cores_total",0))+maxi(0,int(summary.get("cores",0))))
	var kit := int(summary.get("kit",-1))
	if kit>=0 and kit<KIT_COUNT and unlocked(profile,kit):
		profile.kit_runs[kit] = mini(LIMIT,int(profile.kit_runs[kit])+1)
		if summary.get("won",false)==true:
			profile.kit_wins[kit] = mini(LIMIT,int(profile.kit_wins[kit])+1)
		profile.kit_xp[kit] = mini(LIMIT,int(profile.kit_xp[kit])+maxi(0,int(summary.get("hero_xp",0))))
		profile.kit_shards[kit] = mini(LIMIT,int(profile.kit_shards[kit])+1+(2 if summary.get("won",false)==true else 0))
	var earned: Array[int] = []
	for i in before:
		if unlocked(profile,i):
			earned.append(i)
	return earned

static func kit_count(profile: Dictionary,key: String) -> int:
	if key not in ["kit_runs","kit_wins"]:
		return 0
	var count := 0
	for value in profile.get(key,[]):
		count += int(int(value)>0)
	return count

static func mastery_mask(profile: Dictionary,kit: int) -> int:
	if kit<0 or kit>=KIT_COUNT:
		return 0
	var mask := 0
	for tier in range(MASTERY_GOALS.size()):
		if int(profile.kit_wins[kit])>=MASTERY_GOALS[tier]:
			mask |= 1<<tier
	return mask

static func mastery_available(profile: Dictionary,kit: int = -1) -> int:
	var count := 0
	for id in range(KIT_COUNT):
		if kit>=0 and id!=kit:
			continue
		var ready := mastery_mask(profile,id) & ~int(profile.kit_mastery[id])
		for tier in range(MASTERY_GOALS.size()):
			count += int((ready & (1<<tier))!=0)
	return count

static func mastery_claim(profile: Dictionary,kit: int,tier: int) -> bool:
	if kit<0 or kit>=KIT_COUNT or tier<0 or tier>=MASTERY_GOALS.size():
		return false
	var bit := 1<<tier
	if (mastery_mask(profile,kit)&bit)==0 or (int(profile.kit_mastery[kit])&bit)!=0:
		return false
	profile.kit_mastery[kit] = int(profile.kit_mastery[kit]) | bit
	return true
