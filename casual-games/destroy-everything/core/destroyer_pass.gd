extends RefCounted

# First permanent season: no expiration or pay-to-skip. Premium is a preview
# until a server-verified entitlement provider is integrated.
const SEASON = 1
const TIERS = 30
const XP_PER_TIER = 100
const MAX_XP = TIERS * XP_PER_TIER
# A run adds this share of its points, so 30 tiers last one to two weeks of daily play, not one evening.
const RUN_SHARE := 0.25
# After the last tier every BONUS_XP pass XP give a chest, without end.
const BONUS_XP := 150
# These chests go on in rounds of Cosmetics.ROUND_CHESTS. The end of a round pays this on top; the first
# rounds also bring a look (Cosmetics.round_look). Coins grow with the best stage.
const ROUND_REWARD := {"coins":10000,"chests":3,"crystals":15,"cores":5}
const Cosmetics = preload("res://core/cosmetics.gd")
const HERO = preload("res://core/hero_progress.gd")
const ArenaLevels = preload("res://core/arena_levels.gd")
const MAX_COINS = 1000000000000

static func defaults() -> Dictionary:
	return {"season": SEASON, "xp": 0, "claimed": 0, "skin": 0, "skin_mask": 1, "bonus_xp": 0, "bonus_claimed": 0}

static func clean(raw: Variant) -> Dictionary:
	var result := defaults()
	if not raw is Dictionary or raw.get("season", 0) != SEASON:
		return result
	for key in ["xp", "claimed", "skin", "skin_mask"]:
		var value: Variant = raw.get(key, result[key])
		if (value is int or value is float) and is_finite(float(value)):
			result[key] = int(clampf(float(value), 0.0, float((1 << TIERS) - 1)))
	for key in ["bonus_xp", "bonus_claimed"]:
		var value: Variant = raw.get(key, 0)
		if (value is int or value is float) and is_finite(float(value)):
			result[key] = int(clampf(float(value), 0.0, 1000000000.0))
	result.bonus_claimed = mini(int(result.bonus_claimed), int(int(result.bonus_xp) / BONUS_XP))
	result.xp = mini(MAX_XP, result.xp)
	result.claimed = int(result.claimed) & ((1 << unlocked(result)) - 1)
	result.skin_mask = 1
	for tier in [10, 20, 30]:
		if is_claimed(result, tier):
			result.skin_mask |= 1 << int(tier / 10)
	if result.skin > 3 or (int(result.skin_mask) & (1 << int(result.skin))) == 0:
		result.skin = 0
	return result

static func unlocked(state: Dictionary) -> int:
	return clampi(int(state.xp) / XP_PER_TIER, 0, TIERS)

static func earn(state: Dictionary, xp: int) -> void:
	var total := int(state.xp) + maxi(0, xp)
	state.xp = mini(MAX_XP, total)
	if total > MAX_XP:
		state["bonus_xp"] = mini(1000000000, int(state.get("bonus_xp", 0)) + total - MAX_XP)

# Points of a finished run (any mode).
static func earn_run(state: Dictionary, xp: int) -> void:
	if xp > 0:
		earn(state, maxi(5, roundi(xp * RUN_SHARE)))

# Bonus chests waiting after the last tier.
static func bonus_ready(state: Dictionary) -> int:
	return maxi(0, int(int(state.get("bonus_xp", 0)) / BONUS_XP) - int(state.get("bonus_claimed", 0)))

# Rounds finished and collected.
static func rounds(state: Dictionary) -> int:
	return int(int(state.get("bonus_claimed", 0)) / Cosmetics.ROUND_CHESTS)

static func round_goal() -> int:
	return Cosmetics.ROUND_CHESTS * BONUS_XP

# Points in the round that is running (full while its end waits to be collected).
static func round_xp(state: Dictionary) -> int:
	return clampi(int(state.get("bonus_xp", 0)) - rounds(state) * round_goal(), 0, round_goal())

static func round_reward(data: Dictionary) -> Dictionary:
	var grant := ROUND_REWARD.duplicate()
	grant.coins = ArenaLevels.grown(int(grant.coins), data.get("arena_levels", {}))
	return grant

static func is_claimed(state: Dictionary, tier: int) -> bool:
	return tier >= 1 and tier <= TIERS and (int(state.claimed) & (1 << (tier - 1))) != 0

static func reward(tier: int, premium: bool = false) -> Dictionary:
	if tier < 1 or tier > TIERS:
		return {}
	if premium:
		# Planned premium track: looks only, no coins or XP, so money never buys strength.
		return {"coins": 0, "hero_xp": 0, "chests": 0, "skin": 0, "item": Cosmetics.premium_item(tier)}
	return {"coins": 100 * tier, "hero_xp": 15 * tier, "chests": 1 if tier % 5 == 0 else 0, "skin": int(tier / 10) if tier % 10 == 0 else 0}

static func claim(data: Dictionary, tier: int, premium: bool = false) -> Dictionary:
	# Never trust a client-side flag or award premium via local save edits.
	if premium or tier < 1 or tier > unlocked(data.destroyer_pass) or is_claimed(data.destroyer_pass, tier):
		return {}
	var grant := reward(tier)
	data.destroyer_pass.claimed |= 1 << (tier - 1)
	data.coins = mini(MAX_COINS, int(data.coins) + int(grant.coins))
	HERO.earn(data.hero, int(grant.hero_xp))
	data.hero.chests = mini(HERO.LIMIT, int(data.hero.chests) + int(grant.chests))
	if int(grant.skin) > 0:
		data.destroyer_pass.skin_mask |= 1 << int(grant.skin)
	return grant

static func equip_skin(state: Dictionary, skin: int) -> bool:
	if skin < 0 or skin > 3 or (int(state.skin_mask) & (1 << skin)) == 0:
		return false
	state.skin = skin
	return true

static func premium_enabled() -> bool:
	return false

# Free rewards only; use the existing claim validation for each tier.
static func claimable_count(state: Dictionary) -> int:
	var count := 0
	for tier in range(1,unlocked(state)+1):
		if not is_claimed(state,tier):
			count += 1
	return count + bonus_ready(state)

static func claim_all(data: Dictionary) -> Dictionary:
	var total := {"count":0,"coins":0,"hero_xp":0,"chests":0,"rounds":0}
	for tier in range(1,unlocked(data.destroyer_pass)+1):
		var grant := claim(data,tier)
		if grant.is_empty():
			continue
		total.count += 1
		for key in ["coins","hero_xp","chests"]:
			total[key] += int(grant[key])
	var bonus := bonus_ready(data.destroyer_pass)
	if bonus > 0:
		data.hero.chests = mini(HERO.LIMIT, int(data.hero.chests) + bonus)
		total.count += bonus
		total.chests += bonus
	var before := rounds(data.destroyer_pass)
	if bonus > 0:
		data.destroyer_pass["bonus_claimed"] = int(data.destroyer_pass.get("bonus_claimed", 0)) + bonus
	for number in range(rounds(data.destroyer_pass) - before):
		var grant := round_reward(data)
		data.coins = mini(MAX_COINS, int(data.coins) + int(grant.coins))
		data.hero.chests = mini(HERO.LIMIT, int(data.hero.chests) + int(grant.chests))
		HERO.add_crystals(data.hero, int(grant.crystals))
		HERO.add_cores(data.hero, int(grant.cores))
		total.rounds += 1
		total.coins += int(grant.coins)
		total.chests += int(grant.chests)
	return total
