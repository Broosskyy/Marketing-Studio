extends RefCounted
# Combat power: one number for everything that makes the World Eater mech stronger. Only for the
# player's overview; no mode, reward or ranking reads it. Looks and purchases never add to it.
const Hero = preload("res://core/hero_progress.gd")
const Career = preload("res://core/eater_career.gd")
const Rules = preload("res://core/world_eater.gd")
const Skills = preload("res://core/skills.gd")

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
		"workshop":15*workshop,"talents":15*talents,"kit":kits}

static func total(data: Dictionary) -> int:
	var sum := 90
	for value in parts(data).values():
		sum += int(value)
	return sum
