extends RefCounted
# 7-day login calendar. One claim per UTC day. A break never resets progress:
# the next visit simply continues with the next calendar day. After day 7 it loops.
# Rewards are earned resources only; nothing here can be bought.

const Hero = preload("res://core/hero_progress.gd")
const ArenaLevels = preload("res://core/arena_levels.gd")
const DAYS := 7
const REWARDS := [
	{"coins":2000},
	{"scrap":25},
	{"crystals":3},
	{"chests":1},
	{"cores":2},
	{"scrap":50,"coins":5000},
	{"chests":2,"crystals":10,"cores":3},
]
const LIMIT := 1000000000

static func defaults() -> Dictionary:
	return {"last_day":-1,"step":0,"total":0}

static func clean(raw: Variant) -> Dictionary:
	var result := defaults()
	if not raw is Dictionary:
		return result
	for key in ["last_day","step","total"]:
		var value: Variant = raw.get(key,result[key])
		if (value is int or value is float) and is_finite(float(value)):
			result[key] = int(clampf(float(value),-1.0,float(LIMIT)))
	result.step = clampi(int(result.step),0,DAYS-1)
	result.total = maxi(0,int(result.total))
	return result

static func available(login: Dictionary, day: int) -> bool:
	return day>=0 and day>int(login.get("last_day",-1))

# Coins grow with the best stage won, the rest stays the same.
static func reward_for(data: Dictionary, step: int) -> Dictionary:
	var reward: Dictionary = REWARDS[step].duplicate()
	if reward.has("coins"):
		reward.coins = ArenaLevels.grown(int(reward.coins),data.get("arena_levels",{}))
	return reward

static func claim(data: Dictionary, day: int) -> Dictionary:
	var login: Dictionary = data.get("login",defaults())
	if not available(login,day):
		return {}
	var step := int(login.step)
	var reward := reward_for(data,step)
	data.coins = mini(LIMIT*1000,int(data.coins)+int(reward.get("coins",0)))
	Hero.add_scrap(data.hero,int(reward.get("scrap",0)))
	Hero.add_crystals(data.hero,int(reward.get("crystals",0)))
	Hero.add_cores(data.hero,int(reward.get("cores",0)))
	for i in range(int(reward.get("chests",0))):
		Hero.earn(data.hero,0,true)
	login.last_day = day
	login.step = (step+1)%DAYS
	login.total = mini(LIMIT,int(login.total)+1)
	data.login = login
	var result := reward.duplicate()
	result["day"] = step+1
	return result
