extends RefCounted
# World Eater skills: unlocked by the hero level, then one rank stronger every five levels.
# Earned by playing only; there is no way to buy a skill, a rank or hero XP with money.
# Not active in the daily endless run (same start for everyone) and in the duel.
const Hero = preload("res://core/hero_progress.gd")
enum {CRIT, BLAST, MAGNET, SHIELD, DRONE, METEOR, RAGE}
const COUNT := 7
const MAX_RANK := 5
const LEVELS_PER_RANK := 5
const LIST := [
	{"level":3,"name":"Critical hits","art":"critical","text":"%d%% chance for double damage"},
	{"level":6,"name":"Chain blast","art":"explosion_large","text":"%d%% of defeated enemies explode and hit their neighbours"},
	{"level":10,"name":"Magnet field","art":"shockwave","text":"Pulls in small objects from %d steps away"},
	{"level":15,"name":"Energy shield","art":"gear_shield","text":"Blocks a hit every %d seconds"},
	{"level":20,"name":"Combat drone","art":"gear_drone","text":"A drone shoots with you for %d%% of your damage"},
	{"level":25,"name":"Meteor strike","art":"meteor_impact","text":"A meteor hits the strongest target every %d seconds"},
	{"level":30,"name":"Rage","art":"overdrive_icon","text":"Overdrive lasts %.1f seconds longer"}]
const NONE: Array[int] = [0,0,0,0,0,0,0]

static func rank(level: int, id: int) -> int:
	var opens := int(LIST[id].level)
	return 0 if level<opens else mini(MAX_RANK,1+int((level-opens)/LEVELS_PER_RANK))

static func ranks(hero: Dictionary) -> Array[int]:
	var result: Array[int] = []
	var level := Hero.level(hero)
	for id in range(COUNT):
		result.append(rank(level,id))
	return result

# The number shown to the player is the number the run uses.
static func value(id: int, at_rank: int) -> float:
	match id:
		CRIT: return 6.0+3.0*at_rank
		BLAST: return 10.0+5.0*at_rank
		MAGNET: return 60.0+20.0*at_rank
		SHIELD: return 24.0-2.0*at_rank
		DRONE: return 30.0+6.0*at_rank
		METEOR: return 15.0-1.0*at_rank
	return 0.5+0.5*at_rank

# Hero level at which this skill gains its next rank; 0 = finished.
static func next_level(level: int, id: int) -> int:
	var now := rank(level,id)
	return 0 if now>=MAX_RANK else int(LIST[id].level)+LEVELS_PER_RANK*now

# The next thing a level-up brings: [skill id, hero level]; [-1,0] when everything is maxed.
static func upcoming(level: int) -> Array[int]:
	var best: Array[int] = [-1,0]
	for id in range(COUNT):
		var at := next_level(level,id)
		if at>0 and (best[0]<0 or at<best[1]):
			best = [id,at]
	return best

# Skills that are new or stronger after going from one hero level to another.
static func gained(before: int, after: int) -> Array[int]:
	var result: Array[int] = []
	for id in range(COUNT):
		if rank(after,id)>rank(before,id):
			result.append(id)
	return result
