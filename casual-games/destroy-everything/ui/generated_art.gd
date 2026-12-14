extends RefCounted

# Actual generated PNG artwork, downsampled into lossily compressed, alpha-bearing
# WebP atlases for the mobile build. High-resolution individual PNG overrides
# can be supplied under art/generated/ without changing gameplay code.
const OBJECTS = preload("res://art/generated/objects.webp")
const EFFECTS = preload("res://art/generated/effects.webp")
const REWARDS = preload("res://art/generated/rewards.webp")
const EXPANSION = preload("res://art/generated/expansion.webp")
const EXTRA_FX = preload("res://art/generated/extra_fx.webp")
const EXPANSION_NAMES = ["battery", "gear", "chest_rare", "chest_legendary"]
const EXTRA_FX_NAMES = ["hammer", "critical", "coins", "chest_rays"]
const JUNK_VARIANTS = preload("res://art/generated/junk_variants.webp")
const REWARD_FX2 = preload("res://art/generated/reward_fx2.webp")
const AURAS = preload("res://art/generated/auras.webp")
const BADGES = preload("res://art/generated/badges.webp")
const AURA_NAMES = ["rare_aura", "epic_aura", "legendary_aura", "debris"]
const BADGE_NAMES = ["scrap_icon", "xp", "flame", "boss_token"]
const FINAL_ART = preload("res://art/generated/final_art.webp")
const FINAL_NAMES = ["beams", "scrap", "crystals", "combo"]
const JUNK_NAMES = ["car_door", "engine", "toolbox", "dumpster"]
const REWARD_FX2_NAMES = ["chest_epic", "smoke", "shockwave", "level_up"]
const OBJECT_NAMES = ["crate", "tire", "soda", "barrel"]
const FX_NAMES = ["hit", "explosion", "electric", "boss_buster"]
const REWARD_NAMES = ["chest_closed", "chest_open", "pass", "prestige"]

static func sprite(atlas: Texture2D, index: int, name: String) -> Texture2D:
	var path := "res://art/generated/" + name + ".png"
	if ResourceLoader.exists(path):
		var full: Texture2D = load(path) as Texture2D
		if full != null:
			return full
	var image := atlas.get_image()
	var tile := image.get_width() / 2
	var region := Rect2i((index % 2) * tile, int(index / 2) * tile, tile, tile)
	return ImageTexture.create_from_image(image.get_region(region))

static func load_set(atlas: Texture2D, names: Array) -> Array[Texture2D]:
	var result: Array[Texture2D] = []
	for i in range(names.size()):
		result.append(sprite(atlas, i, String(names[i])))
	return result
