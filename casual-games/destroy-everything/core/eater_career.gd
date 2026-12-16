extends RefCounted

const LIMIT = 1000000000
const KEYS = ["runs","bosses","elites","stations","expeditions","best_mass"]
const KIT_NAMES = ["Standard","Scout","Bulwark","Engineer","Demolisher","Reactor","Phantom"]
const KIT_NAMES_DE = ["Standard","Späher","Bastion","Techniker","Sprengmeister","Reaktor","Phantom"]
const KIT_COUNT = 7
const MASTERY_GOALS = [3,10,25]
const MASTERY_COINS = [5000,15000,40000]
const MASTERY_CRYSTALS = [2,5,10]
const MASTERY_SCRAP = [10,30,70]
const MEDAL_REWARDS = [1000,750,1250,2500]
const REGION_KEYS = ["runs","wins","elites","stations","best","expert_best","expert_wins","hardcore_wins","nightmare_wins"]

static func defaults() -> Dictionary:
	return {"runs":0,"bosses":0,"elites":0,"stations":0,"expeditions":0,"best_mass":0,"kit_runs":[0,0,0,0,0,0,0],"kit_wins":[0,0,0,0,0,0,0],"kit_mastery":[0,0,0,0,0,0,0],"regions":[region_defaults(),region_defaults(),region_defaults(),region_defaults(),region_defaults()]}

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
	for key in ["kit_runs","kit_wins"]:
		var values: Variant = raw.get(key,[])
		if values is Array:
			for i in range(mini(KIT_COUNT,values.size())):
				var count: Variant = values[i]
				if (count is int or count is float) and is_finite(float(count)):
					result[key][i] = int(clampf(float(count),0.0,float(LIMIT)))
	for i in range(KIT_COUNT):
		result.kit_wins[i] = mini(int(result.kit_wins[i]),int(result.kit_runs[i]))
	var mastery: Variant = raw.get("kit_mastery",[])
	if mastery is Array:
		for i in range(mini(KIT_COUNT,mastery.size())):
			var mask: Variant = mastery[i]
			if (mask is int or mask is float) and is_finite(float(mask)):
				result.kit_mastery[i] = int(clampf(float(mask),0.0,7.0)) & mastery_mask(result,i)
	var regions: Variant = raw.get("regions",[])
	if regions is Array:
		for i in range(mini(5,regions.size())):
			if not regions[i] is Dictionary:
				continue
			for key in REGION_KEYS:
				var value: Variant = regions[i].get(key,0)
				if (value is int or value is float) and is_finite(float(value)):
					result.regions[i][key] = int(clampf(float(value),0.0,float(LIMIT)))
	return result

static func expert_unlocked(profile: Dictionary, region: int) -> bool:
	return region>=0 and region<5 and int(profile.regions[region].wins)>0

# Danger levels above Expert: 1 Hardcore needs an Expert win, 2 Nightmare a Hardcore win, per region.
static func danger_unlocked(profile: Dictionary, region: int) -> int:
	if region<0 or region>=5:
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
	if region<0 or region>=5:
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
	var kit := int(summary.get("kit",-1))
	if kit>=0 and kit<KIT_COUNT and unlocked(profile,kit):
		profile.kit_runs[kit] = mini(LIMIT,int(profile.kit_runs[kit])+1)
		if summary.get("won",false)==true:
			profile.kit_wins[kit] = mini(LIMIT,int(profile.kit_wins[kit])+1)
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
