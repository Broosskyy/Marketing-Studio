extends RefCounted
# Optional full-resolution atlas kit and a bundled, checksum-verified compact UI.
const ROOT = "res://art/world_eater/"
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
const ACTION_NAMES = ["dash_icon","pulse_icon","overdrive_icon","nav_home"]
static var cache: Dictionary = {}
static var styles: Dictionary = {}

static func art(name: String, fallback: Texture2D = null) -> Texture2D:
	if not cache.has(name):
		var path := ROOT+name+".png"
		var tex: Texture2D = null
		if ResourceLoader.exists(path):
			tex = load(path) as Texture2D
		elif ResourceLoader.exists(ROOT+name+".webp"):
			tex = load(ROOT+name+".webp") as Texture2D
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
	var img := tex.get_image()
	if img.is_compressed():
		img.decompress()
	img.resize(extent.x,extent.y,Image.INTERPOLATE_LANCZOS)
	return ImageTexture.create_from_image(img)

static func button(button_node: Button, accent: Color) -> void:
	var family := "button_blue"
	if accent.s>0.23:
		if accent.h<0.16 or accent.h>0.93:
			family = "button_gold"
		elif accent.h<0.46:
			family = "button_green"
		elif accent.h>0.65:
			family = "tab_purple"
	var key := family+":"+str(roundi(accent.h*24.0))
	if not styles.has(key):
		var source := art(family)
		var tex: Texture2D
		if source!=null:
			tex = _resized(source,Vector2i(112,44))
		else:
			var img := BLUE.get_image()
			if img.is_compressed():
				img.decompress()
			for y in range(img.get_height()):
				for x in range(img.get_width()):
					var c := img.get_pixel(x,y)
					if c.a>0 and c.s>0.32 and c.h>0.48 and c.h<0.73:
						img.set_pixel(x,y,Color.from_hsv(accent.h,c.s,c.v,c.a))
			tex = ImageTexture.create_from_image(img)
		var disabled_tex := art("button_disabled")
		var disabled_style := _slice(_resized(disabled_tex,Vector2i(112,44)) if disabled_tex!=null else tex,Color.WHITE if disabled_tex!=null else Color(0.52,0.57,0.64))
		styles[key] = [_slice(tex,Color.WHITE),_slice(tex,Color(1.13,1.13,1.13)),_slice(tex,Color(0.73,0.73,0.73)),disabled_style]
	var group: Array = styles[key]
	for i in range(4):
		button_node.add_theme_stylebox_override(["normal","hover","pressed","disabled"][i],group[i])

static func frame(name: String, fallback: StyleBox) -> StyleBox:
	var tex := art(name)
	if tex==null:
		return fallback
	var key := "frame:"+name
	if not styles.has(key):
		styles[key] = _slice(_resized(tex,Vector2i(128,96)),Color.WHITE,true)
	return styles[key]

static func icon(button_node: Button, name: String, extent: int = 28) -> void:
	var tex := art(name)
	if tex==null:
		return
	button_node.icon = tex
	button_node.expand_icon = true
	button_node.add_theme_constant_override("icon_max_width",extent)
