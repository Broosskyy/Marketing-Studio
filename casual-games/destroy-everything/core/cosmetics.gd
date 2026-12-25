extends RefCounted
# Looks only: mech skins, explosions, laser colours and auras. Nothing here changes damage, speed, health,
# coins or rankings. Three ways to get one:
#   - by playing: earned coins or crystals, a goal, a free Destroyer Pass tier or a pass round after it
#   - "store": only with a purchase, code or gift the server confirmed (online edition, see entitled)
#   - "premium": premium track of the Destroyer Pass, same rule plus the earned tier
# The save only holds what was bought with earned currency and what is worn. Everything else is
# derived, so an edited save cannot turn into a purchase.
const KINDS := ["mech","blast","beam","aura"]
const Hero = preload("res://core/hero_progress.gd")
const ArenaLevels = preload("res://core/arena_levels.gd")
# Shiny: win this many World Eater runs in a skin and it starts to sparkle, for good.
const SHINY_WINS := 10
# Offers of the first catalogue with their proposed prices; the same list as STARTER in online/store.py.
const PRODUCTS := {
	"pass_premium_s1": {"cents":499},"supporter_pack": {"cents":399},
	"set_solar": {"cents":499},"set_neon": {"cents":399},"set_magma": {"cents":399},"set_chrome": {"cents":399},"collector_pack": {"cents":899},
	"skin_neon": {"cents":199},"skin_magma": {"cents":199},"skin_chrome": {"cents":199},
	"fx_neon": {"cents":199},"fx_magma": {"cents":199},"fx_chrome": {"cents":199},
	"glow_neon": {"cents":199},"glow_magma": {"cents":199},"glow_chrome": {"cents":199},
	"event_winter": {"cents":399},"event_blossom": {"cents":399},"event_summer": {"cents":399},"event_halloween": {"cents":399}}
# Looks that come with a live event: a set in the shop and one part of it as a gift.
const SEASONS := {"winter":"Winter event","blossom":"Spring event","summer":"Summer event","halloween":"Halloween event"}
# Rounds of the Destroyer Pass after its last tier: this many bonus chests make one round.
const ROUND_CHESTS := 20
# Goals: save counter and amount.
const GOALS := {
	"dungeon": {"text":"Clear the dungeon","target":1},
	"bosses": {"text":"Defeat 25 bosses in World Eater","target":25},
	"elites": {"text":"Defeat 30 elites","target":30},
	"wins": {"text":"Win 40 World Eater runs","target":40},
	"level": {"text":"Reach hero level 20","target":20},
	"masters": {"text":"Win 10 master stages","target":10},
	"grandmaster": {"text":"Win 40 master stages","target":40}}
const ITEMS := {
	"mech_original": {"kind":"mech","art":"","name":"Original","how":"start"},
	"mech_rust": {"kind":"mech","art":"rust","name":"Rust bucket","how":"coins","cost":10000},
	"mech_jungle": {"kind":"mech","art":"jungle","name":"Jungle","how":"coins","cost":25000},
	"mech_toxic": {"kind":"mech","art":"toxic","name":"Toxic","how":"crystals","cost":60},
	"mech_shadow": {"kind":"mech","art":"shadow","name":"Shadow","how":"goal","goal":"dungeon"},
	"mech_frost": {"kind":"mech","art":"frost","name":"Frost","how":"pass","tier":10},
	"mech_nova": {"kind":"mech","art":"nova","name":"Nova","how":"pass","tier":20},
	"mech_gold": {"kind":"mech","art":"gold","name":"Gold","how":"pass","tier":30},
	"mech_master": {"kind":"mech","art":"master","name":"Grandmaster","how":"goal","goal":"grandmaster"},
	"mech_crystal": {"kind":"mech","art":"crystal","name":"Crystal","how":"crystals","cost":300},
	"mech_emerald": {"kind":"mech","art":"emerald","name":"Emerald","how":"rounds","round":4},
	"mech_neon": {"kind":"mech","art":"neon","name":"Neon","how":"store","product":"skin_neon"},
	"mech_magma": {"kind":"mech","art":"magma","name":"Magma","how":"store","product":"skin_magma"},
	"mech_chrome": {"kind":"mech","art":"chrome","name":"Chrome","how":"store","product":"skin_chrome"},
	"mech_founder": {"kind":"mech","art":"founder","name":"Founder","how":"store","product":"supporter_pack"},
	"mech_solar": {"kind":"mech","art":"solar","name":"Solar","how":"store","product":"set_solar"},
	"mech_winter": {"kind":"mech","art":"winter","name":"Winter","how":"store","product":"event_winter","season":"winter"},
	"mech_blossom": {"kind":"mech","art":"blossom","name":"Cherry blossom","how":"store","product":"event_blossom","season":"blossom"},
	"mech_summer": {"kind":"mech","art":"summer","name":"Summer","how":"store","product":"event_summer","season":"summer"},
	"mech_halloween": {"kind":"mech","art":"halloween","name":"Halloween","how":"store","product":"event_halloween","season":"halloween"},
	"mech_void": {"kind":"mech","art":"void","name":"Void","how":"premium","tier":5},
	"mech_royal": {"kind":"mech","art":"royal","name":"Royal","how":"premium","tier":30},
	"blast_original": {"kind":"blast","art":"","name":"Original","how":"start"},
	"blast_plasma": {"kind":"blast","art":"plasma","name":"Plasma","how":"coins","cost":15000},
	"blast_frost": {"kind":"blast","art":"frost","name":"Ice shards","how":"crystals","cost":40},
	"blast_fireworks": {"kind":"blast","art":"fireworks","name":"Fireworks","how":"goal","goal":"bosses"},
	"blast_crystal": {"kind":"blast","art":"crystal","name":"Crystal","how":"crystals","cost":140},
	"blast_emerald": {"kind":"blast","art":"emerald","name":"Emerald","how":"rounds","round":2},
	"blast_neon": {"kind":"blast","art":"neon","name":"Neon","how":"store","product":"fx_neon"},
	"blast_magma": {"kind":"blast","art":"magma","name":"Magma","how":"store","product":"fx_magma"},
	"blast_chrome": {"kind":"blast","art":"chrome","name":"Chrome","how":"store","product":"fx_chrome"},
	"blast_solar": {"kind":"blast","art":"solar","name":"Solar","how":"store","product":"set_solar"},
	"blast_winter": {"kind":"blast","art":"winter","name":"Winter","how":"store","product":"event_winter","season":"winter"},
	"blast_blossom": {"kind":"blast","art":"blossom","name":"Cherry blossom","how":"store","product":"event_blossom","season":"blossom"},
	"blast_summer": {"kind":"blast","art":"summer","name":"Summer","how":"store","product":"event_summer","season":"summer"},
	"blast_halloween": {"kind":"blast","art":"halloween","name":"Halloween","how":"store","product":"event_halloween","season":"halloween"},
	"blast_void": {"kind":"blast","art":"void","name":"Void","how":"premium","tier":10},
	"blast_royal": {"kind":"blast","art":"royal","name":"Royal","how":"premium","tier":26},
	"beam_original": {"kind":"beam","art":"","name":"Original","how":"start","color":"#59e6ff"},
	"beam_toxic": {"kind":"beam","art":"toxic","name":"Toxic","how":"coins","cost":8000,"color":"#9dff2e"},
	"beam_gold": {"kind":"beam","art":"gold","name":"Gold","how":"crystals","cost":30,"color":"#ffd23c"},
	"beam_pink": {"kind":"beam","art":"pink","name":"Pink","how":"goal","goal":"elites","color":"#ff5fc4"},
	"beam_crystal": {"kind":"beam","art":"crystal","name":"Crystal","how":"crystals","cost":90,"color":"#b9a4ff"},
	"beam_emerald": {"kind":"beam","art":"emerald","name":"Emerald","how":"rounds","round":1,"color":"#2fe08c"},
	"beam_rainbow": {"kind":"beam","art":"rainbow","name":"Rainbow","how":"store","product":"supporter_pack","color":"#ff6a6a"},
	"beam_neon": {"kind":"beam","art":"neon","name":"Neon","how":"store","product":"glow_neon","color":"#ff2bd6"},
	"beam_magma": {"kind":"beam","art":"magma","name":"Magma","how":"store","product":"glow_magma","color":"#ff6a1e"},
	"beam_chrome": {"kind":"beam","art":"chrome","name":"Chrome","how":"store","product":"glow_chrome","color":"#e3efff"},
	"beam_solar": {"kind":"beam","art":"solar","name":"Solar","how":"store","product":"set_solar","color":"#ffc23c"},
	"beam_winter": {"kind":"beam","art":"winter","name":"Winter","how":"store","product":"gift_winter","season":"winter","color":"#ff5a5a"},
	"beam_blossom": {"kind":"beam","art":"blossom","name":"Cherry blossom","how":"store","product":"gift_blossom","season":"blossom","color":"#ff9cc8"},
	"beam_summer": {"kind":"beam","art":"summer","name":"Summer","how":"store","product":"gift_summer","season":"summer","color":"#2fe0d0"},
	"beam_halloween": {"kind":"beam","art":"halloween","name":"Halloween","how":"store","product":"gift_halloween","season":"halloween","color":"#ff8a1e"},
	"beam_void": {"kind":"beam","art":"void","name":"Void","how":"premium","tier":1,"color":"#9a5cff"},
	"beam_royal": {"kind":"beam","art":"royal","name":"Royal","how":"premium","tier":18,"color":"#5b9bff"},
	"aura_original": {"kind":"aura","art":"","name":"None","how":"start","color":"#59e6ff"},
	"aura_ember": {"kind":"aura","art":"ember","name":"Embers","how":"coins","cost":12000,"color":"#ff8a2e"},
	"aura_ice": {"kind":"aura","art":"ice","name":"Ice ring","how":"crystals","cost":50,"color":"#a6ecff"},
	"aura_storm": {"kind":"aura","art":"storm","name":"Storm","how":"goal","goal":"wins","color":"#8f9bff"},
	"aura_hero": {"kind":"aura","art":"hero","name":"Hero light","how":"goal","goal":"level","color":"#ffe07a"},
	"aura_master": {"kind":"aura","art":"master","name":"Master ring","how":"goal","goal":"masters","color":"#3dffb4"},
	"aura_crystal": {"kind":"aura","art":"crystal","name":"Crystal","how":"crystals","cost":180,"color":"#8feaf0"},
	"aura_emerald": {"kind":"aura","art":"emerald","name":"Emerald","how":"rounds","round":3,"color":"#2fe08c"},
	"aura_crown": {"kind":"aura","art":"crown","name":"Golden orbit","how":"store","product":"supporter_pack","color":"#ffc23c"},
	"aura_neon": {"kind":"aura","art":"neon","name":"Neon","how":"store","product":"glow_neon","color":"#2bf5ff"},
	"aura_magma": {"kind":"aura","art":"magma","name":"Magma","how":"store","product":"glow_magma","color":"#ff6a1e"},
	"aura_chrome": {"kind":"aura","art":"chrome","name":"Chrome","how":"store","product":"glow_chrome","color":"#c9dcf2"},
	"aura_solar": {"kind":"aura","art":"solar","name":"Solar","how":"store","product":"set_solar","color":"#ffb02e"},
	"aura_winter": {"kind":"aura","art":"winter","name":"Winter","how":"store","product":"event_winter","season":"winter","color":"#eaf6ff"},
	"aura_blossom": {"kind":"aura","art":"blossom","name":"Cherry blossom","how":"store","product":"event_blossom","season":"blossom","color":"#ffa8cf"},
	"aura_summer": {"kind":"aura","art":"summer","name":"Summer","how":"store","product":"event_summer","season":"summer","color":"#4fe3e0"},
	"aura_halloween": {"kind":"aura","art":"halloween","name":"Halloween","how":"store","product":"event_halloween","season":"halloween","color":"#b06bff"},
	"aura_void": {"kind":"aura","art":"void","name":"Void","how":"premium","tier":15,"color":"#9a5cff"},
	"aura_royal": {"kind":"aura","art":"royal","name":"Royal","how":"premium","tier":22,"color":"#ffd76a"}}
const PASS_SKINS := ["mech_original","mech_frost","mech_nova","mech_gold"]

# Looks and passes the server confirmed for the signed-in account (purchase, code, gift). Filled only by
# core/online_client.gd; always empty in the offline edition. Looks only, so nothing here adds strength.
static var entitled: Array = []
const PASS_PREMIUM := "pass_premium_s1"
const EXTRAS := ["supporter",PASS_PREMIUM]

static func clean_entitled(raw: Variant) -> Array:
	var result := []
	if raw is Array:
		for id in raw:
			if id is String and (ITEMS.has(id) or id in EXTRAS) and id not in result:
				result.append(id)
	return result

static func defaults() -> Dictionary:
	return {"bought":[],"mech":"mech_original","blast":"blast_original","beam":"beam_original","aura":"aura_original","wins":{}}

static func of_kind(kind: String) -> Array[String]:
	var ids: Array[String] = []
	for id in ITEMS:
		if ITEMS[id].kind==kind:
			ids.append(id)
	return ids

# data is the already cleaned save (pass, career and counters decide what is owned).
static func clean(raw: Variant, data: Dictionary) -> Dictionary:
	var result := defaults()
	if not raw is Dictionary:
		# Saves from before the wardrobe: keep wearing the pass skin that was chosen there.
		result.mech = PASS_SKINS[clampi(int(data.destroyer_pass.get("skin",0)),0,3)]
		return result
	var bought: Variant = raw.get("bought",[])
	if bought is Array:
		for id in bought:
			if id is String and ITEMS.has(id) and ITEMS[id].how in ["coins","crystals"] and id not in result.bought:
				result.bought.append(id)
	var wins: Variant = raw.get("wins",{})
	if wins is Dictionary:
		for id in wins:
			if id is String and ITEMS.has(id) and ITEMS[id].kind=="mech" and (wins[id] is int or wins[id] is float) and is_finite(float(wins[id])):
				result.wins[id] = clampi(int(wins[id]),0,SHINY_WINS)
	var view := data.duplicate()
	view.cosmetics = result
	for kind in KINDS:
		var id: Variant = raw.get(kind,"")
		if id is String and ITEMS.has(id) and ITEMS[id].kind==kind and owned(view,id):
			result[kind] = id
	return result

static func goal_value(data: Dictionary, goal: String) -> int:
	match goal:
		"dungeon": return int(data.get("eater_dungeon_wins",0))
		"bosses": return int(data.eater_career.get("bosses",0))
		"elites": return int(data.eater_career.get("elites",0))
		"wins": return int(data.get("eater_wins",0))
		"level": return Hero.level(data.hero)
		"masters","grandmaster": return ArenaLevels.masters_won(data.get("arena_levels",{}))
	return 0

static func pass_rounds(data: Dictionary) -> int:
	return int(int(data.destroyer_pass.get("bonus_claimed",0))/ROUND_CHESTS)

# The look a finished pass round brings, "" after the last one.
static func round_look(number: int) -> String:
	for id in ITEMS:
		if ITEMS[id].how=="rounds" and int(ITEMS[id].round)==number:
			return id
	return ""

static func owned(data: Dictionary, id: String) -> bool:
	if not ITEMS.has(id):
		return false
	var item: Dictionary = ITEMS[id]
	if id in entitled:
		return true
	match String(item.how):
		"start": return true
		"coins","crystals": return id in data.cosmetics.bought
		"goal": return goal_value(data,String(item.goal))>=int(GOALS[item.goal].target)
		"rounds": return pass_rounds(data)>=int(item.round)
		"pass": return (int(data.destroyer_pass.skin_mask)&(1<<int(int(item.tier)/10)))!=0
		# Premium track of the pass: the pass itself is checked by the server, the tier is earned by playing.
		"premium": return PASS_PREMIUM in entitled and int(int(data.destroyer_pass.xp)/100)>=int(item.tier)
	# Store items need a purchase the server has checked (see entitled).
	return false

# After signing out, a refund or a cloud save from another account: take off what is no longer owned.
static func undress(data: Dictionary) -> bool:
	var changed := false
	for kind in KINDS:
		if not owned(data,worn(data,kind)):
			data.cosmetics[kind] = kind+"_original"
			changed = true
	return changed

static func can_buy(data: Dictionary, id: String) -> bool:
	if not ITEMS.has(id) or owned(data,id):
		return false
	var item: Dictionary = ITEMS[id]
	return (item.how=="coins" and int(data.coins)>=int(item.cost)) or (item.how=="crystals" and int(data.hero.crystals)>=int(item.cost))

# Earned currency only.
static func buy(data: Dictionary, id: String) -> bool:
	if not can_buy(data,id):
		return false
	if ITEMS[id].how=="coins":
		data.coins = int(data.coins)-int(ITEMS[id].cost)
	else:
		data.hero.crystals = int(data.hero.crystals)-int(ITEMS[id].cost)
	data.cosmetics.bought.append(id)
	return true

static func equip(data: Dictionary, id: String) -> bool:
	if not owned(data,id):
		return false
	data.cosmetics[ITEMS[id].kind] = id
	if ITEMS[id].kind=="mech":
		# Older versions of the game read the skin from the pass.
		data.destroyer_pass.skin = maxi(0,PASS_SKINS.find(id))
	return true

static func worn(data: Dictionary, kind: String) -> String:
	return String(data.get("cosmetics",{}).get(kind,kind+"_original"))

static func skin_wins(data: Dictionary, id: String) -> int:
	return int(data.cosmetics.get("wins",{}).get(id,0))

static func shiny(data: Dictionary, id: String) -> bool:
	return skin_wins(data,id)>=SHINY_WINS

# A won run counts for the skin that was worn. True when the skin turns shiny with this win.
static func record_win(data: Dictionary) -> bool:
	var id := worn(data,"mech")
	var before := skin_wins(data,id)
	if before>=SHINY_WINS:
		return false
	data.cosmetics.wins[id] = before+1
	return before+1>=SHINY_WINS

# Everything owned now; compare before and after a run to announce new looks.
static func owned_ids(data: Dictionary) -> Array[String]:
	var ids: Array[String] = []
	for id in ITEMS:
		if owned(data,id):
			ids.append(id)
	return ids

# Every look on the premium track, in the order of its tiers.
static func premium_looks() -> Array[String]:
	var ids: Array[String] = []
	for id in ITEMS:
		if ITEMS[id].how=="premium":
			ids.append(id)
	ids.sort_custom(func(a: String, b: String) -> bool: return int(ITEMS[a].tier)<int(ITEMS[b].tier))
	return ids

# What the premium track of the pass holds: looks only.
static func premium_item(tier: int) -> String:
	for id in ITEMS:
		if ITEMS[id].how=="premium" and int(ITEMS[id].tier)==tier:
			return id
	return ""
