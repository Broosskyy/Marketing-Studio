extends RefCounted

# Earned chests only. Purchases never buy randomized loot.
const RARITY = ["Common", "Rare", "Epic", "Legendary", "Mythic"]
const SLOTS = ["Weapon", "Armor", "Amulet"]
const BONUS = [2, 5, 10, 20, 35]
const SET_NAMES = ["Scrapper set", "Titanium set", "Plasma set", "Nova set", "Ascendant set"]
const LIMIT = 1000000000
const MAX_RANK = 10
const TALENT_MAX = 5
const TALENT_NAMES = ["Impact mastery", "Drone engineering", "Salvage expert"]
const TALENT_PER_RANK = [2, 2, 5]
static func defaults() -> Dictionary:
	return {"xp":0,"chests":0,"opened":0,"gear":[-1,-1,-1],"owned":[0,0,0],"best_stage":1,"ranked_score":0,"scrap":0,"crystals":0,"talents":[0,0,0],"pity":[0,0],"cores":0,"sockets":[0,0,0],"ranks":[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]}

static func clean(raw: Variant) -> Dictionary:
	var result := defaults()
	if not raw is Dictionary:
		return result
	for key in ["xp","chests","opened","best_stage","ranked_score","scrap","crystals","cores"]:
		var value: Variant = raw.get(key, result[key])
		if (value is int or value is float) and is_finite(float(value)):
			result[key] = int(clampf(float(value), 0.0, float(LIMIT)))
	result.best_stage = maxi(1, result.best_stage)
	var owned: Variant = raw.get("owned", [])
	var gear: Variant = raw.get("gear", [])
	if owned is Array and owned.size() == 3:
		for i in range(3):
			if owned[i] is int or owned[i] is float:
				result.owned[i] = clampi(int(owned[i]),0,31)
	if gear is Array and gear.size() == 3:
		for i in range(3):
			if gear[i] is int or gear[i] is float:
				var tier := clampi(int(gear[i]),-1,4)
				if tier >= 0 and (int(result.owned[i]) & (1 << tier)) != 0:
					result.gear[i] = tier
	var ranks: Variant = raw.get("ranks", [])
	for slot in range(3):
		for tier in range(RARITY.size()):
			if (int(result.owned[slot]) & (1 << tier)) == 0:
				continue
			var index := item_index(slot,tier)
			result.ranks[index] = 1
			if ranks is Array and ranks.size() in [12,15] and index < ranks.size():
				var rank: Variant = ranks[index]
				if (rank is int or rank is float) and is_finite(float(rank)):
					result.ranks[index] = int(clampf(float(rank), 1.0, float(MAX_RANK)))
		carry(result, slot)
	var sockets: Variant = raw.get("sockets", [])
	if sockets is Array and sockets.size() == 3:
		for i in range(3):
			if (sockets[i] is int or sockets[i] is float) and is_finite(float(sockets[i])):
				result.sockets[i] = clampi(int(sockets[i]), 0, SOCKET_MAX)
	var pity: Variant = raw.get("pity", [])
	if pity is Array and pity.size() == 2:
		for i in range(2):
			if (pity[i] is int or pity[i] is float) and is_finite(float(pity[i])):
				result.pity[i] = clampi(int(pity[i]), 0, [PITY_EPIC, PITY_LEGENDARY][i])
	var talents: Variant = raw.get("talents", [])
	if talents is Array and talents.size() == 3:
		for branch in range(3):
			var value: Variant = talents[branch]
			if not (value is int or value is float) or not is_finite(float(value)):
				continue
			var target := int(clampf(float(value), 0.0, float(TALENT_MAX)))
			for step in range(target):
				if not spend_talent(result, branch):
					break
	return result

# Hero XP at which this level starts.
static func level_xp(at: int) -> int:
	return 50*(at-1)*(at-1)

static func level(hero: Dictionary) -> int:
	return mini(100, 1 + int(sqrt(float(hero.xp) / 50.0)))

# Points are derived from lifetime XP, not a second mutable currency.
static func talent_rank(hero: Dictionary, branch: int) -> int:
	if branch < 0 or branch >= TALENT_NAMES.size():
		return 0
	return int(hero.get("talents", [0,0,0])[branch])

static func talent_points(hero: Dictionary) -> int:
	var spent := 0
	for branch in range(TALENT_NAMES.size()):
		var current := talent_rank(hero, branch)
		spent += int(current * (current + 1) / 2)
	return maxi(0, int((level(hero) - 1) / 2) - spent)

static func talent_cost(hero: Dictionary, branch: int) -> int:
	if branch < 0 or branch >= TALENT_NAMES.size():
		return 0
	var current := talent_rank(hero, branch)
	return 0 if current >= TALENT_MAX else current + 1

static func spend_talent(hero: Dictionary, branch: int) -> bool:
	var cost := talent_cost(hero, branch)
	if cost <= 0 or talent_points(hero) < cost:
		return false
	hero.talents[branch] = talent_rank(hero, branch) + 1
	return true

static func talent_bonus(hero: Dictionary, branch: int) -> int:
	if branch < 0 or branch >= TALENT_NAMES.size():
		return 0
	return talent_rank(hero, branch) * int(TALENT_PER_RANK[branch])

# Matching equipped rarity pieces form a set. Owned but unequipped gear never counts.
static func set_pieces(hero: Dictionary, tier: int) -> int:
	if tier < 0 or tier >= SET_NAMES.size():
		return 0
	var count := 0
	for slot in range(SLOTS.size()):
		if int(hero.gear[slot]) == tier and (int(hero.owned[slot]) & (1 << tier)) != 0:
			count += 1
	return count

static func set_bonuses(hero: Dictionary) -> Dictionary:
	for tier in range(SET_NAMES.size()):
		var pieces := set_pieces(hero, tier)
		if pieces >= 2:
			return {"tier":tier, "pieces":pieces, "damage":2 * (tier + 1), "special":4 * (tier + 1), "coins":5 * (tier + 1) if pieces == 3 else 0}
	return {"tier":-1, "pieces":0, "damage":0, "special":0, "coins":0}

static func bonus(hero: Dictionary, slot: int) -> int:
	var tier := int(hero.gear[slot])
	return (item_bonus(hero, slot, tier) if tier >= 0 else 0) + socket_bonus(hero, slot)

# Core sockets: the long-term sink. Each slot has a socket with 50 levels of rising cost
# (coins, scrap, boss cores). Every 2 levels add +1 to that slot's bonus.
const SOCKET_MAX := 50

static func socket_level(hero: Dictionary, slot: int) -> int:
	return int(hero.get("sockets",[0,0,0])[slot]) if slot>=0 and slot<3 else 0

static func socket_bonus(hero: Dictionary, slot: int) -> int:
	return int(socket_level(hero,slot)/2)

# World Eater counts the odd levels too, so that no paid level is without effect.
static func points(hero: Dictionary, slot: int) -> float:
	return float(bonus(hero,slot))+0.5*float(socket_level(hero,slot)%2)

static func socket_cost(hero: Dictionary, slot: int) -> Dictionary:
	var level := socket_level(hero,slot)
	if slot<0 or slot>=3 or level>=SOCKET_MAX:
		return {}
	return {"coins":4000*(level+1),"scrap":30+15*level,"cores":1+int(level/4)}

static func socket_up(data: Dictionary, slot: int) -> bool:
	var hero: Dictionary = data.hero
	var cost := socket_cost(hero,slot)
	if cost.is_empty() or int(data.coins)<int(cost.coins) or int(hero.scrap)<int(cost.scrap) or int(hero.get("cores",0))<int(cost.cores):
		return false
	data.coins -= int(cost.coins)
	hero.scrap -= int(cost.scrap)
	hero.cores = int(hero.cores)-int(cost.cores)
	if not hero.has("sockets"):
		hero["sockets"] = [0,0,0]
	hero.sockets[slot] = int(hero.sockets[slot])+1
	return true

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

# Pity: chests are only earned, never sold. After PITY_EPIC chests without Epic+ the next
# one is at least Epic; after PITY_LEGENDARY without Legendary the next is Legendary.
const PITY_EPIC := 12
const PITY_LEGENDARY := 40

static func pity_left(hero: Dictionary) -> Array[int]:
	var pity: Array = hero.get("pity",[0,0])
	return [maxi(1,PITY_EPIC-int(pity[0])),maxi(1,PITY_LEGENDARY-int(pity[1]))]

static func open_chest(hero: Dictionary, roll: int, slot: int) -> Dictionary:
	if int(hero.chests) <= 0 or roll < 0 or roll >= 100 or slot < 0 or slot >= 3:
		return {}
	var tier := rarity_for(roll)
	if not hero.has("pity"):
		hero["pity"] = [0,0]
	var pity_hit := false
	if int(hero.pity[1])+1>=PITY_LEGENDARY and tier<3:
		tier = 3
		pity_hit = true
	elif int(hero.pity[0])+1>=PITY_EPIC and tier<2:
		tier = 2
		pity_hit = true
	hero.pity[0] = 0 if tier>=2 else int(hero.pity[0])+1
	hero.pity[1] = 0 if tier>=3 else int(hero.pity[1])+1
	hero.chests -= 1
	hero.opened = mini(LIMIT, int(hero.opened) + 1)
	var duplicate := (int(hero.owned[slot]) & (1 << tier)) != 0
	hero.owned[slot] = int(hero.owned[slot]) | (1 << tier)
	# A second one makes the first one better; once it is at the top the chest pays more instead.
	var index := item_index(slot,tier)
	var topped := duplicate and int(hero.ranks[index]) >= MAX_RANK
	if not duplicate:
		hero.ranks[index] = 1
	elif not topped:
		hero.ranks[index] = int(hero.ranks[index]) + 1
	carry(hero, slot)
	var scrap := (5 if topped else 2) * (tier + 1) if duplicate else 0
	add_scrap(hero, scrap)
	return {"slot":slot,"tier":tier,"pity":pity_hit,"duplicate":duplicate,"rank_up":duplicate and not topped,"coins":(500 if topped else 100) * (tier + 1) if duplicate else 0,"scrap":scrap}

# A rarer item is never weaker than the ones below it: it starts at the rank that beats them. Before
# this a fresh Legendary (+20) was worse than an upgraded Epic (+37), and a Mythic worse than that.
static func carried_rank(hero: Dictionary, slot: int, tier: int) -> int:
	var below := 0
	for lower in range(tier):
		if (int(hero.owned[slot]) & (1 << lower)) != 0:
			below = maxi(below, item_bonus(hero, slot, lower))
	var needed := 1
	while needed < MAX_RANK and bonus_at(tier, needed) <= below:
		needed += 1
	return needed

static func carry(hero: Dictionary, slot: int) -> void:
	for tier in range(RARITY.size()):
		if (int(hero.owned[slot]) & (1 << tier)) != 0:
			var index := item_index(slot, tier)
			hero.ranks[index] = maxi(int(hero.ranks[index]), carried_rank(hero, slot, tier))

static func bonus_at(tier: int, at_rank: int) -> int:
	return int(BONUS[tier]) + maxi(0, at_rank - 1) * (tier + 1)

# What an item is worth, also for one that is not owned yet (forge, inventory).
static func preview_bonus(hero: Dictionary, slot: int, tier: int) -> int:
	return maxi(item_bonus(hero, slot, tier), bonus_at(tier, carried_rank(hero, slot, tier)))

static func equip(hero: Dictionary, slot: int, tier: int) -> bool:
	if slot < 0 or slot >= 3 or tier < 0 or tier >= RARITY.size() or (int(hero.owned[slot]) & (1 << tier)) == 0:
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

static func add_scrap(hero: Dictionary, amount: int) -> void:
	hero.scrap = mini(LIMIT, int(hero.scrap) + maxi(0, amount))

# Preserve the original twelve storage positions. Mythic items are appended.
static func item_index(slot: int, tier: int) -> int:
	return 12 + slot if tier == 4 else slot * 4 + tier

static func craft_cost() -> Dictionary:
	return {"coins":25000,"scrap":120,"crystals":15,"rank":5}

static func can_craft(data: Dictionary, slot: int) -> bool:
	if slot < 0 or slot >= 3:
		return false
	var hero: Dictionary = data.hero
	var cost := craft_cost()
	return (int(hero.owned[slot]) & 8) != 0 and (int(hero.owned[slot]) & 16) == 0 and rank(hero,slot,3)>=int(cost.rank) and int(data.coins)>=int(cost.coins) and int(hero.scrap)>=int(cost.scrap) and int(hero.crystals)>=int(cost.crystals) and int(hero.get("cores",0))>=CORE_COST[4]

static func craft_mythic(data: Dictionary, slot: int) -> bool:
	if not can_craft(data,slot):
		return false
	var cost := craft_cost()
	data.coins -= int(cost.coins)
	data.hero.scrap -= int(cost.scrap)
	data.hero.crystals -= int(cost.crystals)
	data.hero.cores = int(data.hero.get("cores",0)) - CORE_COST[4]
	data.hero.owned[slot] = int(data.hero.owned[slot]) | 16
	data.hero.ranks[item_index(slot,4)] = 1
	carry(data.hero,slot)
	return true

static func rank(hero: Dictionary, slot: int, tier: int) -> int:
	if slot < 0 or slot >= 3 or tier < 0 or tier >= RARITY.size():
		return 0
	return int(hero.ranks[item_index(slot,tier)])

static func item_bonus(hero: Dictionary, slot: int, tier: int) -> int:
	if slot < 0 or slot >= 3 or tier < 0 or tier >= RARITY.size():
		return 0
	return bonus_at(tier, rank(hero, slot, tier))

static func upgrade_cost(hero: Dictionary, slot: int, tier: int) -> Dictionary:
	var current := rank(hero, slot, tier)
	if current < 1 or current >= MAX_RANK:
		return {}
	return {"scrap": 2 * current * (tier + 1), "coins": 250 * current * current * (tier + 1)}

static func upgrade(data: Dictionary, slot: int, tier: int) -> bool:
	var hero: Dictionary = data.hero
	var cost := upgrade_cost(hero, slot, tier)
	if cost.is_empty() or (int(hero.owned[slot]) & (1 << tier)) == 0:
		return false
	if int(hero.scrap) < int(cost.scrap) or int(data.coins) < int(cost.coins):
		return false
	hero.scrap -= int(cost.scrap)
	data.coins -= int(cost.coins)
	hero.ranks[item_index(slot,tier)] += 1
	carry(hero, slot)
	return true

# Earned currency only; no cash value or live purchase path.
static func add_crystals(hero: Dictionary, amount: int) -> void:
	hero.crystals = mini(LIMIT, int(hero.crystals) + maxi(0, amount))

static func exchange_scrap(hero: Dictionary) -> bool:
	if int(hero.crystals) < 5 or int(hero.scrap) > LIMIT - 10:
		return false
	hero.crystals -= 5
	add_scrap(hero, 10)
	return true

# Deterministic crafting and fixed material purchases, earned coins only.
const MATERIAL_OFFERS = [{"coins":2500,"scrap":10,"crystals":0},{"coins":4000,"scrap":0,"crystals":2},{"coins":18000,"scrap":60,"crystals":0}]
static func can_buy_materials(data: Dictionary,id: int) -> bool:
	if id<0 or id>=MATERIAL_OFFERS.size():
		return false
	var offer: Dictionary = MATERIAL_OFFERS[id]
	return int(data.coins)>=int(offer.coins) and int(data.hero.scrap)<=LIMIT-int(offer.scrap) and int(data.hero.crystals)<=LIMIT-int(offer.crystals)

static func buy_materials(data: Dictionary,id: int) -> bool:
	if not can_buy_materials(data,id):
		return false
	var offer: Dictionary = MATERIAL_OFFERS[id]
	data.coins -= int(offer.coins)
	add_scrap(data.hero,int(offer.scrap))
	add_crystals(data.hero,int(offer.crystals))
	return true

# Boss cores: earned only by defeating World Eater bosses; needed for the top two rarities.
const CORE_COST := [0,0,0,3,6]

static func add_cores(hero: Dictionary, amount: int) -> void:
	hero.cores = mini(LIMIT, int(hero.get("cores",0)) + maxi(0, amount))

static func recipe(tier: int) -> Dictionary:
	match tier:
		1: return {"coins":1500,"scrap":10,"crystals":0,"rank":2,"cores":0}
		2: return {"coins":5000,"scrap":30,"crystals":2,"rank":3,"cores":0}
		3: return {"coins":12000,"scrap":60,"crystals":5,"rank":3,"cores":CORE_COST[3]}
		4:
			var cost := craft_cost()
			cost["cores"] = CORE_COST[4]
			return cost
	return {}

# Salvage: turn an owned, unequipped, non-Mythic item back into scrap. Higher rarity and
# rank return more. The item can be found or forged again later.
static func salvage_value(hero: Dictionary, slot: int, tier: int) -> int:
	if slot<0 or slot>=3 or tier<0 or tier>=4 or (int(hero.owned[slot])&(1<<tier))==0 or int(hero.gear[slot])==tier:
		return 0
	# Ranks that came with the item (carried_rank) cost nothing, so they bring nothing back.
	return 4*(tier+1)*maxi(1,rank(hero,slot,tier)-carried_rank(hero,slot,tier)+1)

static func salvage(hero: Dictionary, slot: int, tier: int) -> int:
	var value := salvage_value(hero,slot,tier)
	if value<=0:
		return 0
	hero.owned[slot] = int(hero.owned[slot]) & ~(1<<tier)
	hero.ranks[item_index(slot,tier)] = 0
	add_scrap(hero,value)
	return value

static func can_forge(data: Dictionary,slot: int,tier: int) -> bool:
	if slot<0 or slot>=3 or tier<1 or tier>=RARITY.size():
		return false
	var cost := recipe(tier)
	var hero: Dictionary = data.hero
	return (int(hero.owned[slot])&(1<<(tier-1)))!=0 and (int(hero.owned[slot])&(1<<tier))==0 and rank(hero,slot,tier-1)>=int(cost.rank) and int(data.coins)>=int(cost.coins) and int(hero.scrap)>=int(cost.scrap) and int(hero.crystals)>=int(cost.crystals) and int(hero.get("cores",0))>=int(cost.get("cores",0))

static func forge(data: Dictionary,slot: int,tier: int) -> bool:
	if not can_forge(data,slot,tier):
		return false
	var cost := recipe(tier)
	data.coins -= int(cost.coins)
	data.hero.scrap -= int(cost.scrap)
	data.hero.crystals -= int(cost.crystals)
	data.hero.cores = int(data.hero.get("cores",0)) - int(cost.get("cores",0))
	data.hero.owned[slot] = int(data.hero.owned[slot]) | (1<<tier)
	data.hero.ranks[item_index(slot,tier)] = 1
	carry(data.hero,slot)
	return true
