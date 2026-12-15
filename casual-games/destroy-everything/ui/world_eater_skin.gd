extends RefCounted
# Optional full-resolution atlas kit and a bundled, checksum-verified compact UI.
const ROOT = "res://art/world_eater/"
const Manifest = preload("res://art/asset_manifest.gd")
const BLUE = preload("res://art/world_eater/preview_button.webp")
const ACTIONS = preload("res://art/world_eater/preview_actions.webp")
const BOSSES = preload("res://art/world_eater/preview_bosses.webp")
const EVOLUTION = preload("res://art/world_eater/preview_evolution.webp")
const EVOLUTION_NAMES = ["player_mk2","player_mk3","player_mk4","truck"]
const BOSS_NAMES = ["player_mk1","colossus","sentinel","leviathan"]
const WORLD_ATLASES = [preload("res://art/world_eater/world_props.webp"), preload("res://art/world_eater/world_structures.webp")]
const WORLD_RECTS = {
	"crate": [0,7,4,242,248],
	"tire": [0,267,4,233,248],
	"soda": [0,556,4,167,248],
	"explosive": [0,811,4,169,248],
	"toolbox": [0,4,288,248,192],
	"engine": [0,260,277,248,214],
	"barrel": [0,557,260,165,248],
	"dumpster": [0,772,280,248,208],
	"battery": [0,4,528,248,224],
	"gears": [0,260,525,248,230],
	"scrap": [0,516,529,248,222],
	"shipping_crate": [0,776,516,239,248],
	"bollard": [0,4,790,248,211],
	"fuel_tank": [0,260,798,248,196],
	"buoy": [0,551,772,177,248],
	"chest_legendary": [0,772,787,248,218],
	"console": [1,4,16,248,223],
	"coolant": [1,260,24,248,208],
	"plasma_battery": [1,542,4,196,248],
	"hazard_barrel": [1,813,4,166,248],
	"reactor_core": [1,1028,10,248,235],
	"cables": [1,14,260,228,248],
	"beam_emitter": [1,260,269,248,229],
	"containment": [1,516,282,248,204],
	"reactor_wall": [1,772,271,248,225],
	"pillar": [1,1075,260,153,248],
	"shack": [1,4,521,248,237],
	"crusher": [1,265,516,238,248],
	"workshop": [1,516,516,248,247],
	"container_blue": [1,794,516,204,248],
	"container_red": [1,1055,516,194,248],
	"warehouse": [1,4,825,248,141],
	"hit": [1,262,772,243,248]
}
const UI_FX_ATLASES = [preload("res://art/world_eater/ui_frames.webp"),preload("res://art/world_eater/ui_icons.webp"),preload("res://art/world_eater/combat_fx.webp")]
const UI_FX_RECTS = {
	"button_blue": [0,4,79,248,97],
	"button_green": [0,260,75,248,105],
	"button_gold": [0,516,69,248,117],
	"tab_purple": [0,772,107,248,42],
	"button_disabled": [0,1028,85,248,86],
	"menu_panel": [0,4,315,248,138],
	"slot_common": [0,260,267,248,234],
	"slot_rare": [0,516,266,248,235],
	"slot_epic": [0,772,268,248,232],
	"slot_legendary": [0,1028,266,248,235],
	"slot_locked": [0,4,522,248,236],
	"product_card": [0,271,516,226,248],
	"free_cell": [0,516,572,248,136],
	"premium_cell": [0,772,563,248,154],
	"chest_panel": [0,1028,545,248,189],
	"popup": [0,4,826,248,139],
	"hp_fill": [0,260,882,248,27],
	"energy_fill": [0,516,882,248,28],
	"boss_fill": [0,772,881,248,30],
	"victory_banner": [0,1028,828,248,135],
	"defeat_banner": [0,4,1088,248,128],
	"stat_capsule": [0,260,1108,248,88],
	"slot_empty": [0,516,1034,248,235],
	"slot_selected": [0,772,1032,248,239],
	"nav_home": [1,9,4,174,184],
	"nav_collection": [1,196,5,184,182],
	"nav_missions": [1,388,5,184,181],
	"nav_shop": [1,584,4,176,184],
	"nav_records": [1,772,4,183,184],
	"nav_settings": [1,9,196,174,184],
	"nav_close": [1,200,196,176,184],
	"dash_icon": [1,388,200,184,176],
	"pulse_icon": [1,580,200,184,175],
	"overdrive_icon": [1,772,201,184,174],
	"pass_badge": [1,4,389,184,182],
	"loot_coins": [1,196,388,184,183],
	"loot_scrap": [1,388,392,184,176],
	"loot_xp": [1,580,405,184,150],
	"loot_crystals": [1,772,388,183,184],
	"chest_common": [1,4,597,184,149],
	"chest_rare": [1,196,593,184,158],
	"chest_epic": [1,388,593,184,157],
	"boss_token": [1,580,580,184,183],
	"combo_capsule": [1,772,633,184,78],
	"minimap_ring": [1,4,772,183,184],
	"plasma": [2,4,51,184,90],
	"lightning": [2,196,38,184,115],
	"rocket": [2,388,46,184,99],
	"overdrive": [2,580,8,184,176],
	"pulse": [2,772,5,184,182],
	"orbit": [2,4,224,184,128],
	"muzzle": [2,196,211,184,154],
	"meteor_impact": [2,388,211,184,153],
	"meteor_warning": [2,580,211,184,153],
	"exhaust": [2,772,241,184,94],
	"critical": [2,4,400,184,159],
	"sparks": [2,214,388,148,184],
	"smoke": [2,388,391,184,178],
	"debris": [2,580,407,184,146],
	"shockwave": [2,772,399,184,162],
	"dust": [2,4,615,184,113],
	"levelup": [2,196,591,184,161],
	"explosion_small": [2,388,588,184,167],
	"explosion_large": [2,580,598,184,147],
	"beam_charge": [2,772,583,184,177]
}
const ACTION_NAMES = ["dash_icon","pulse_icon","overdrive_icon","nav_home"]
static var cache: Dictionary = {}
static var styles: Dictionary = {}

static func art(name: String, fallback: Texture2D = null) -> Texture2D:
	if not cache.has(name):
		var path := ROOT+name+".png"
		var tex: Texture2D = null
		var managed := manifest_path(name)
		if managed!="":
			tex = load(managed) as Texture2D
		elif ResourceLoader.exists(path):
			tex = load(path) as Texture2D
		elif ResourceLoader.exists(ROOT+name+".webp"):
			tex = load(ROOT+name+".webp") as Texture2D
		elif name in UI_FX_RECTS:
			var coords: Array = UI_FX_RECTS[name]
			var atlas := AtlasTexture.new()
			atlas.atlas = UI_FX_ATLASES[int(coords[0])]
			atlas.region = Rect2(coords[1],coords[2],coords[3],coords[4])
			atlas.filter_clip = true
			tex = atlas
		elif name in WORLD_RECTS:
			var coords: Array = WORLD_RECTS[name]
			var atlas := AtlasTexture.new()
			atlas.atlas = WORLD_ATLASES[int(coords[0])]
			atlas.region = Rect2(coords[1],coords[2],coords[3],coords[4])
			atlas.filter_clip = true
			tex = atlas
		elif name=="button_blue":
			tex = BLUE
		elif name in ACTION_NAMES:
			var index := ACTION_NAMES.find(name)
			var atlas := AtlasTexture.new()
			atlas.atlas = ACTIONS
			atlas.region = Rect2((index%2)*48,int(index/2)*48,48,48)
			atlas.filter_clip = true
			tex = atlas
		elif name in BOSS_NAMES:
			var index := BOSS_NAMES.find(name)
			var atlas := AtlasTexture.new()
			atlas.atlas = BOSSES
			atlas.region = Rect2((index%2)*56,int(index/2)*56,56,56)
			atlas.filter_clip = true
			tex = atlas
		elif name in EVOLUTION_NAMES:
			var index := EVOLUTION_NAMES.find(name)
			var atlas := AtlasTexture.new()
			atlas.atlas = EVOLUTION
			atlas.region = Rect2((index%2)*56,int(index/2)*56,56,56)
			atlas.filter_clip = true
			tex = atlas
		cache[name] = tex
	var result: Texture2D = cache[name]
	return result if result!=null else fallback

# Pipeline-managed asset for a key (tools/asset_pipeline.py), or "" to use the built-in art.
static func manifest_path(name: String) -> String:
	if not Manifest.ENTRIES.has(name):
		return ""
	var path: String = Manifest.ENTRIES[name]["path"]
	return path if ResourceLoader.exists(path) else ""

static func manifest_anchor(name: String) -> Vector2:
	return Manifest.ENTRIES[name]["anchor"] if Manifest.ENTRIES.has(name) else Vector2(0.5,0.5)

static func replace_set(original: Array[Texture2D], names: Array[String]) -> Array[Texture2D]:
	var result: Array[Texture2D] = []
	for i in range(original.size()):
		result.append(art(names[i],original[i]) if i<names.size() else original[i])
	return result

static func complete_set(prefix: String, count: int) -> Array[Texture2D]:
	var result: Array[Texture2D] = []
	for i in range(count):
		var tex := art("%s_%02d" % [prefix,i])
		if tex==null:
			result.clear()
			return result
		result.append(tex)
	return result

static func _slice(tex: Texture2D, tint: Color, panel_mode: bool = false) -> StyleBoxTexture:
	var style := StyleBoxTexture.new()
	style.texture = tex
	style.modulate_color = tint
	for side in [SIDE_LEFT,SIDE_RIGHT]:
		style.set_texture_margin(side,16.0 if panel_mode else 13.0)
		style.set_content_margin(side,10.0 if not panel_mode else 15.0)
	for side in [SIDE_TOP,SIDE_BOTTOM]:
		style.set_texture_margin(side,13.0 if panel_mode else 11.0)
		style.set_content_margin(side,6.0 if not panel_mode else 15.0)
	return style

static func _resized(tex: Texture2D, extent: Vector2i) -> ImageTexture:
	var img: Image
	if tex is AtlasTexture:
		var region_texture := tex as AtlasTexture
		img = region_texture.atlas.get_image()
		if img.is_compressed():
			img.decompress()
		img = img.get_region(Rect2i(region_texture.region))
	else:
		img = tex.get_image()
		if img.is_compressed():
			img.decompress()
	img.resize(extent.x,extent.y,Image.INTERPOLATE_LANCZOS)
	return ImageTexture.create_from_image(img)

# Unified flat "casual arcade" design system. Buttons are chunky rounded slabs with a
# darker base edge that collapses when pressed; panels are calm navy cards. Colors come
# from one fixed palette so every screen reads as the same game.
const PALETTE = {
	"green": [Color("#3fd174"), Color("#1d8a45")],
	"gold": [Color("#ffb52e"), Color("#c46f06")],
	"blue": [Color("#3d9bff"), Color("#1a5bc2")],
	"purple": [Color("#9b6dff"), Color("#5a35bd")],
	"red": [Color("#ff5d62"), Color("#b3263a")],
	"slate": [Color("#2f3f60"), Color("#1a2439")],
	"disabled": [Color("#566279"), Color("#363f52")],
}

static func family_for(accent: Color) -> String:
	if accent.s<=0.23 or accent.v<0.45:
		return "slate"
	var h := accent.h
	if h<0.045 or h>0.93:
		return "red"
	if h<0.17:
		return "gold"
	if h<0.46:
		return "green"
	if h>0.69:
		return "purple"
	return "blue"

static func _slab(top: Color, base: Color, depth: int, radius: int = 16) -> StyleBoxFlat:
	var st := StyleBoxFlat.new()
	st.bg_color = top
	st.border_color = base
	st.set_border_width_all(0)
	st.border_width_bottom = depth
	st.set_corner_radius_all(radius)
	st.anti_aliasing = true
	st.shadow_color = Color(0,0,0,0.28)
	st.shadow_size = 2
	st.shadow_offset = Vector2(0,2)
	st.content_margin_left = 14
	st.content_margin_right = 14
	st.content_margin_top = 6 + (6-depth)
	st.content_margin_bottom = 6
	return st

static func button(button_node: Button, accent: Color) -> void:
	var family := family_for(accent)
	var key := "slab:"+family
	if not styles.has(key):
		var c: Array = PALETTE[family]
		var d: Array = PALETTE["disabled"]
		styles[key] = [_slab(c[0],c[1],6),_slab(Color(c[0]).lightened(0.1),c[1],6),_slab(Color(c[0]).darkened(0.08),c[1],2),_slab(d[0],d[1],4),_slab(c[0],c[1],6)]
		var focus: StyleBoxFlat = styles[key][4].duplicate()
		focus.draw_center = false
		focus.set_border_width_all(3)
		focus.border_color = Color(1,1,1,0.3)
		focus.shadow_size = 0
		styles[key][4] = focus
	var group: Array = styles[key]
	for i in range(5):
		button_node.add_theme_stylebox_override(["normal","hover","pressed","disabled","focus"][i],group[i])

static func card(fill: Color = Color("#172238"), edge: Color = Color("#2c3d5f"), radius: int = 20) -> StyleBoxFlat:
	var st := StyleBoxFlat.new()
	st.bg_color = fill
	st.border_color = edge
	st.set_border_width_all(2)
	st.set_corner_radius_all(radius)
	st.anti_aliasing = true
	st.shadow_color = Color(0,0,0,0.35)
	st.shadow_size = 6
	st.shadow_offset = Vector2(0,4)
	for side in [SIDE_LEFT,SIDE_RIGHT,SIDE_TOP,SIDE_BOTTOM]:
		st.set_content_margin(side,14.0)
	return st

static func frame(name: String, _fallback: StyleBox) -> StyleBox:
	var key := "card:"+name
	if not styles.has(key):
		match name:
			"menu_panel","popup":
				styles[key] = card(Color("#121b2e"),Color("#2a3a5c"),26)
			"victory_banner":
				styles[key] = card(Color("#1d3a2a"),Color("#3fd174"),22)
			"defeat_banner":
				styles[key] = card(Color("#3a1d24"),Color("#ff5d62"),22)
			"slot_rare":
				styles[key] = card(Color("#16264a"),Color("#3d9bff"),16)
			"slot_epic":
				styles[key] = card(Color("#24184a"),Color("#9b6dff"),16)
			"slot_legendary":
				styles[key] = card(Color("#3a2a10"),Color("#ffb52e"),16)
			"slot_selected":
				styles[key] = card(Color("#1c2c48"),Color("#ffffff"),16)
			"slot_common","slot_empty","slot_locked","free_cell","stat_capsule":
				styles[key] = card(Color("#1a2640"),Color("#2c3d5f"),16)
			"premium_cell","product_card","chest_panel":
				styles[key] = card(Color("#2a2140"),Color("#ffb52e"),18)
			_:
				styles[key] = card()
	return styles[key]

static func icon(button_node: Button, name: String, extent: int = 28) -> void:
	var tex := art(name)
	if tex==null:
		return
	button_node.icon = tex
	button_node.expand_icon = true
	button_node.add_theme_constant_override("icon_max_width",extent)

# Progress values remain controlled by the ProgressBar, not painted into the background.
static func bar_fill(name: String, _fallback: StyleBox) -> StyleBox:
	var key := "bar:"+name
	if not styles.has(key):
		var st := StyleBoxFlat.new()
		st.bg_color = {"hp_fill":Color("#ff4f5e"),"energy_fill":Color("#35c8ff"),"boss_fill":Color("#ffb52e")}.get(name,Color("#3fd174"))
		st.set_corner_radius_all(8)
		st.anti_aliasing = true
		st.border_color = Color(1,1,1,0.22)
		st.border_width_top = 2
		styles[key] = st
	return styles[key]

# Fonts (SIL OFL, see ui/fonts/OFL-*.txt): Lilita One for buttons, titles and numbers
# that should punch; Nunito Black for readable body text. The engine font stays as
# fallback for symbols neither font has.
static var display_font: Font

static func install_font() -> void:
	if display_font!=null:
		return
	var lilita: FontFile = load("res://ui/fonts/LilitaOne-Regular.ttf")
	var nunito_file: FontFile = load("res://ui/fonts/Nunito.ttf")
	if lilita==null or nunito_file==null:
		return
	var fallbacks: Array[Font] = [ThemeDB.fallback_font]
	lilita.fallbacks = fallbacks
	var body := FontVariation.new()
	body.base_font = nunito_file
	body.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 900}
	body.fallbacks = fallbacks
	display_font = lilita
	var theme := ThemeDB.get_default_theme()
	theme.default_font = body
	ThemeDB.fallback_font = body
	for type in ["Button","OptionButton","CheckButton"]:
		theme.set_font("font",type,lilita)
	for type in ["Window","AcceptDialog","ConfirmationDialog"]:
		theme.set_font("title_font",type,lilita)

static func display(node: Control) -> void:
	if display_font!=null:
		node.add_theme_font_override("font",display_font)
