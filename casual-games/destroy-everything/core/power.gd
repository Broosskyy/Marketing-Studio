extends RefCounted
# Combat power: one number for everything that makes the World Eater mech stronger. Only for the
# player's overview; no mode, reward or ranking reads it. Looks and purchases never add to it.
const Hero = preload("res://core/hero_progress.gd")
const Career = preload("res://core/eater_career.gd")
const Rules = preload("res://core/world_eater.gd")
const Skills = preload("res://core/skills.gd")
const Trophies = preload("res://core/trophies.gd")

static func parts(data: Dictionary) -> Dictionary:
	var gear: Dictionary = Rules.gear_effect(data.hero)
	var workshop := 0
	for level in data.eater_workshop:
		workshop += int(level)
	if Rules.master_open(data.eater_workshop):
		workshop += int(data.get("eater_master",0))
	var skill_ranks := 0
	for value in Skills.ranks(data.hero):
		skill_ranks += value
	var talents := 0
	for branch in range(Hero.TALENT_NAMES.size()):
		talents += Hero.talent_rank(data.hero,branch)
	var kits := 0
	for id in range(Career.KIT_COUNT):
		kits = maxi(kits,8*(Career.kit_level(data.eater_career,id)-1)+30*int(data.eater_career.kit_stars[id]))
	return {"level":10*Hero.level(data.hero),"skills":40*skill_ranks,"gear":6*int(gear.damage)+8*int(gear.guard)+2*int(gear.coins),
		"workshop":15*workshop,"talents":15*talents,"kit":kits,"trophies":roundi(600.0*Trophies.damage_bonus(data.get("trophies")))}

static func total(data: Dictionary) -> int:
	var sum := 90
	for value in parts(data).values():
		sum += int(value)
	return sum

# What the worn gear is worth in combat power, unrounded, so that small steps count too.
static func gear_worth(hero: Dictionary) -> float:
	var gear := Rules.gear_percent(hero)
	return 6.0*float(gear.damage)+8.0*float(gear.guard)+2.0*float(gear.coins)

# The strongest combination of owned items, set bonuses included. What is worn stays unless
# something is really better.
static func best_gear(hero: Dictionary) -> Array[int]:
	var best: Array[int] = [int(hero.gear[0]),int(hero.gear[1]),int(hero.gear[2])]
	var worth := gear_worth(hero)+0.01
	var trial := {"gear":[-1,-1,-1],"owned":hero.owned,"ranks":hero.ranks,"sockets":hero.get("sockets",[0,0,0])}
	var choices: Array = []
	for slot in range(3):
		var own: Array[int] = [-1]
		for tier in range(Hero.RARITY.size()):
			if (int(hero.owned[slot])&(1<<tier))!=0:
				own.append(tier)
		choices.append(own)
	for a in choices[0]:
		for b in choices[1]:
			for c in choices[2]:
				trial.gear = [a,b,c]
				var value := gear_worth(trial)
				if value>worth:
					worth = value
					best = [a,b,c]
	return best

static func wear_best(hero: Dictionary) -> bool:
	var best := best_gear(hero)
	var changed := false
	for slot in range(3):
		if best[slot]>=0 and best[slot]!=int(hero.gear[slot]):
			Hero.equip(hero,slot,best[slot])
			changed = true
	return changed
