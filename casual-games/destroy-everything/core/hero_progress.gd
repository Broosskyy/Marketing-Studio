extends RefCounted

# Earned chests only. Purchases never buy randomized loot.
const RARITY = ["Common", "Rare", "Epic", "Legendary"]
const SLOTS = ["Weapon", "Armor", "Amulet"]
const BONUS = [2, 5, 10, 20]
const LIMIT = 1000000000
const CATALOG = [
	{"id":"starter_pack","name":"Starter pack","detail":"5000 coins + 250 XP","price_hint":"1.99 EUR","coins":5000,"xp":250},
	{"id":"coin_pack","name":"Coin pack","detail":"25000 coins","price_hint":"4.99 EUR","coins":25000,"xp":0},
	{"id":"hero_pack","name":"Hero pack","detail":"100000 coins + 1500 XP","price_hint":"9.99 EUR","coins":100000,"xp":1500}
]

static func defaults() -> Dictionary:
	return {"xp":0,"chests":0,"opened":0,"gear":[-1,-1,-1],"owned":[0,0,0],"best_stage":1,"ranked_score":0}

static func clean(raw: Variant) -> Dictionary:
	var result := defaults()
	if not raw is Dictionary:
		return result
	for key in ["xp","chests","opened","best_stage","ranked_score"]:
		var value: Variant = raw.get(key, result[key])
		if (value is int or value is float) and is_finite(float(value)):
			result[key] = int(clampf(float(value), 0.0, float(LIMIT)))
	result.best_stage = maxi(1, result.best_stage)
	var owned: Variant = raw.get("owned", [])
	var gear: Variant = raw.get("gear", [])
	if owned is Array and owned.size() == 3:
		for i in range(3):
			if owned[i] is int or owned[i] is float:
				result.owned[i] = clampi(int(owned[i]),0,15)
	if gear is Array and gear.size() == 3:
		for i in range(3):
			if gear[i] is int or gear[i] is float:
				var tier := clampi(int(gear[i]),-1,3)
				if tier >= 0 and (int(result.owned[i]) & (1 << tier)) != 0:
					result.gear[i] = tier
	return result

static func level(hero: Dictionary) -> int:
	return mini(100, 1 + int(sqrt(float(hero.xp) / 50.0)))

static func bonus(hero: Dictionary, slot: int) -> int:
	var tier := int(hero.gear[slot])
	return int(BONUS[tier]) if tier >= 0 else 0

static func earn(hero: Dictionary, xp: int, chest: bool = false) -> void:
	hero.xp = mini(LIMIT, int(hero.xp) + maxi(0,xp))
	if chest:
		hero.chests = mini(LIMIT, int(hero.chests) + 1)

static func rarity_for(roll: int) -> int:
	if roll < 60:
		return 0
	if roll < 90:
		return 1
	if roll < 98:
		return 2
	return 3

static func open_chest(hero: Dictionary, roll: int, slot: int) -> Dictionary:
	if int(hero.chests) <= 0 or roll < 0 or roll >= 100 or slot < 0 or slot >= 3:
		return {}
	var tier := rarity_for(roll)
	hero.chests -= 1
	hero.opened = mini(LIMIT, int(hero.opened) + 1)
	var duplicate := (int(hero.owned[slot]) & (1 << tier)) != 0
	hero.owned[slot] = int(hero.owned[slot]) | (1 << tier)
	return {"slot":slot,"tier":tier,"duplicate":duplicate,"coins":100 * (tier + 1) if duplicate else 0}

static func equip(hero: Dictionary, slot: int, tier: int) -> bool:
	if slot < 0 or slot >= 3 or tier < 0 or tier > 3 or (int(hero.owned[slot]) & (1 << tier)) == 0:
		return false
	hero.gear[slot] = tier
	return true

# These are local personal records, never a trusted global leaderboard.
# Future competitive runs must be server-authoritative with normalized gear.
static func record_stage(hero: Dictionary, stage: int) -> void:
	hero.best_stage = maxi(int(hero.best_stage), stage)

# No client-side paid entitlements: disabled until verified providers exist.
static func commerce_enabled() -> bool:
	return false
