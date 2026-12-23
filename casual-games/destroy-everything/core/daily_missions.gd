extends RefCounted
# Three missions a day. Seven sets take turns, so tomorrow asks for something else. Every set has a
# quick one (about one run), one for won stages and one for a skill, and all of them can be done
# from the very first run on. The day alone decides the set: nothing random, nothing to buy.

# kind: what is counted. "best" keeps the highest value of a single run, the others add up.
const KINDS := {
	"smash": {"label":"Smash %d objects", "art":"crate"},
	"enemies": {"label":"Defeat %d enemies", "art":"enemy_swarm"},
	"chain": {"label":"Reach a chain of %d", "art":"hazard_barrel", "best":true},
	"stages": {"label":"Clear %d stages or arenas", "art":"icon_boss_emblem"},
	"stars": {"label":"Earn %d stars", "art":"chest_rare"},
	"specials": {"label":"Use %d specials or Overdrives", "art":"overdrive_icon"},
	"elites": {"label":"Defeat %d elites", "art":"shield_guard"},
	"vaults": {"label":"Crack %d golden vaults", "art":"chest_legendary"}}
const SETS := [
	[["smash",80],["stages",3],["specials",3]],
	[["enemies",60],["stages",3],["vaults",2]],
	[["smash",120],["stars",5],["elites",3]],
	[["chain",8],["stages",3],["specials",6]],
	[["enemies",80],["stars",4],["specials",4]],
	[["smash",100],["stages",4],["vaults",2]],
	[["chain",10],["stages",3],["elites",3]]]
const COUNT := 3
# Worth about half a won run together; the coins grow with the best stage (ArenaLevels.growth).
const COINS := [1000, 2000, 1500]
const CRYSTALS := [0, 1, 0]
const SCRAP := [0, 0, 10]

static func today(day: int) -> Array:
	return SETS[posmod(day, SETS.size())]

static func kind(day: int, slot: int) -> String:
	return String(today(day)[slot][0])

static func goal(day: int, slot: int) -> int:
	return int(today(day)[slot][1])

static func goals(day: int) -> Array:
	return today(day).map(func(entry: Array) -> int: return int(entry[1]))

# Adds what one run (or one tap in the classic mode) brought. amounts: {kind: amount}
static func add(counts: Array, day: int, amounts: Dictionary) -> void:
	for slot in range(COUNT):
		var id := kind(day, slot)
		var amount := clampi(int(amounts.get(id, 0)), 0, goal(day, slot))
		var value := maxi(int(counts[slot]), amount) if KINDS[id].has("best") else int(counts[slot]) + amount
		counts[slot] = mini(goal(day, slot), value)
