extends RefCounted
# Buttons and cards of all pages.
const PALETTE = {
	"green": [Color("#3fd174"), Color("#1d8a45")],
	"gold": [Color("#ffb52e"), Color("#c46f06")],
	"blue": [Color("#3d9bff"), Color("#1a5bc2")],
	"purple": [Color("#9b6dff"), Color("#5a35bd")],
	"red": [Color("#ff5d62"), Color("#b3263a")],
	"slate": [Color("#2f3f60"), Color("#1a2439")],
	"disabled": [Color("#566279"), Color("#363f52")],
}
static var styles := {}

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

static func button_look(button_node: Button, accent: Color) -> void:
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

static func action(button: Button, accent: Color) -> void:
	button_look(button,accent)
	button.add_theme_color_override("font_color", Color("#fff9e8"))
	button.add_theme_color_override("font_disabled_color", Color("#a2afc2"))
	button.add_theme_color_override("font_hover_color", Color.WHITE)
	button.add_theme_color_override("font_pressed_color", Color.WHITE)
	button.add_theme_constant_override("outline_size", 5)
	button.add_theme_color_override("font_outline_color", Color(0,0,0,0.38))
	button.add_theme_constant_override("h_separation", 10)
	_add_press_juice(button)

static func _add_press_juice(button: Button) -> void:
	if button.has_meta("juice"):
		return
	button.set_meta("juice", true)
	button.button_down.connect(func() -> void:
		button.pivot_offset = button.size * 0.5
		var tw := button.create_tween()
		tw.tween_property(button, "scale", Vector2(0.94, 0.94), 0.05))
	button.button_up.connect(func() -> void:
		button.pivot_offset = button.size * 0.5
		var tw := button.create_tween()
		tw.tween_property(button, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))

static func fonts() -> void:
	var lilita: FontFile = load("res://ui/fonts/LilitaOne-Regular.ttf")
	var body := FontVariation.new()
	body.base_font = load("res://ui/fonts/Nunito.ttf")
	body.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"):900}
	var fallbacks: Array[Font] = [ThemeDB.fallback_font]
	lilita.fallbacks = fallbacks
	body.fallbacks = fallbacks
	var all := ThemeDB.get_default_theme()
	all.default_font = body
	for type in ["Button","OptionButton"]: all.set_font("font",type,lilita)
	var back := StyleBoxFlat.new()
	back.bg_color = Color("#14243a")
	back.set_corner_radius_all(8)
	var fill := back.duplicate()
	fill.bg_color = Color("#3d9bff")
	all.set_stylebox("background","ProgressBar",back)
	all.set_stylebox("fill","ProgressBar",fill)
