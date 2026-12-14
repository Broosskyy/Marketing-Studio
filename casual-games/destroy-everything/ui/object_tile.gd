extends Button

const Art = preload("res://ui/arcade_art.gd")
var artwork: Texture2D
var boss_badge: Texture2D
var object_name := ""
var health := 0
var maximum := 1
var is_boss := false
var explosive := false
var hit_time := 0.0
var tile_accent := Color("#7590a8")
var styled := false
var weak_point := false

func set_weak_point(value: bool) -> void:
	if weak_point != value:
		weak_point = value
		queue_redraw()

func _ready() -> void:
	text = ""
	focus_mode = Control.FOCUS_NONE
	resized.connect(queue_redraw)
	set_process(false)

func set_object(texture: Texture2D, title: String, hp: int, max_hp: int, boss: bool, boom: bool, accent: Color) -> void:
	artwork = texture
	object_name = title
	health = hp
	maximum = maxi(1, max_hp)
	is_boss = boss
	explosive = boom
	disabled = hp <= 0
	tooltip_text = title + " • %d / %d HP" % [hp, maximum]
	var edge := Color("#ffd15f") if boss else accent
	if styled and tile_accent == edge:
		queue_redraw()
		return
	styled = true
	tile_accent = edge
	add_theme_stylebox_override("normal", Art.panel(Color("#20334a"), edge.darkened(0.35), 13, 4))
	add_theme_stylebox_override("hover", Art.panel(Color("#344e66"), edge, 13, 3))
	add_theme_stylebox_override("pressed", Art.panel(Color("#405575"), edge.lightened(0.2), 13))
	add_theme_stylebox_override("disabled", Art.panel(Color(0.08, 0.13, 0.20, 0.72), Color("#34485b"), 13))
	queue_redraw()

func impact() -> void:
	hit_time = 0.19
	set_process(true)
	queue_redraw()

func _process(delta: float) -> void:
	hit_time = maxf(0.0, hit_time - delta)
	queue_redraw()
	if hit_time <= 0:
		set_process(false)

func _draw() -> void:
	var font := ThemeDB.fallback_font
	var w := size.x
	var h := size.y
	if w < 8 or h < 8:
		return
	if health <= 0:
		var center := size * 0.5
		draw_circle(center, minf(w, h) * 0.17, Color("#294254"))
		draw_line(center + Vector2(-7, 0), center + Vector2(-2, 6), Color("#7db99d"), 4, true)
		draw_line(center + Vector2(-2, 6), center + Vector2(9, -7), Color("#7db99d"), 4, true)
		return
	var title_size := clampi(int(w / 9.0), 11, 17)
	while title_size > 10 and font.get_string_size(object_name, HORIZONTAL_ALIGNMENT_LEFT, -1, title_size).x > w - 12:
		title_size -= 1
	var art_size := maxf(12, minf(w - 12, h - 27))
	var center := Vector2(w / 2.0, (h - 22) / 2.0)
	var glow := tile_accent
	glow.a = 0.15 if not is_boss else 0.25
	draw_circle(center, art_size * 0.43, glow)
	draw_arc(center, art_size * 0.43, 0.0, TAU, 28, Color(glow, 0.34), 1.5, true)
	if is_boss:
		draw_arc(center, art_size * 0.48, 0.0, TAU, 32, Color("#ffcf66"), 2.0, true)
	var punch := 1.0 + 0.12 * sin(hit_time / 0.19 * PI)
	var highlight := tile_accent.lightened(0.35)
	highlight.a = 0.22
	draw_line(Vector2(15, 5), Vector2(w - 15, 5), highlight, 2.0, true)
	var extent := art_size * punch
	if artwork != null:
		var position := center - Vector2(extent, extent) / 2.0
		draw_texture_rect(artwork, Rect2(position, Vector2(extent, extent)), false)
	if health < maximum:
		var crack := Color("#dce8f9")
		crack.a = 0.25 + 0.35 * (1.0 - float(health) / maximum)
		var joint := center + Vector2(0, -extent * 0.10)
		draw_polyline(PackedVector2Array([joint + Vector2(-extent * 0.28, -extent * 0.23), joint, joint + Vector2(-extent * 0.05, extent * 0.16), joint + Vector2(extent * 0.27, extent * 0.30)]), crack, 2.0, true)
	var label := object_name
	draw_string_outline(font, Vector2(3, h - 13), label, HORIZONTAL_ALIGNMENT_CENTER, w - 6, title_size, 3, Color("#101a28"))
	draw_string(font, Vector2(3, h - 13), label, HORIZONTAL_ALIGNMENT_CENTER, w - 6, title_size, Color("#f4f3e7"))
	var bar := Rect2(9, h - 8, maxf(1, w - 18), 4)
	draw_rect(bar, Color("#111c2c"))
	var fraction := clampf(float(health) / maximum, 0, 1)
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * fraction, bar.size.y)), Color("#7ce49d") if fraction > 0.35 else Color("#ff985e"))
	if is_boss or explosive:
		var tag := "BOSS" if is_boss else "BOOM"
		var color := Color("#ffcf66") if is_boss else Color("#ff9166")
		draw_rect(Rect2(5, 5, 39, 15), Color("#152036"))
		draw_string(font, Vector2(5, 16), tag, HORIZONTAL_ALIGNMENT_CENTER, 39, 10, color)
	if is_boss and boss_badge != null:
		var badge_size := minf(26.0, h * 0.28)
		draw_texture_rect(boss_badge, Rect2(5, 23, badge_size, badge_size), false)
	if weak_point:
		var rim := Color("#73f7e0")
		draw_rect(Rect2(3,3,w-6,h-6), rim, false, 3.0)
		draw_circle(center, art_size * 0.48, Color(0.35,0.95,0.85,0.10))
		draw_string_outline(font, Vector2(4, h - 29), "x3", HORIZONTAL_ALIGNMENT_RIGHT, w - 10, 15, 4, Color("#102435"))
		draw_string(font, Vector2(4, h - 29), "x3", HORIZONTAL_ALIGNMENT_RIGHT, w - 10, 15, rim)
	if health > 1:
		draw_string_outline(font, Vector2(w - 45, 20), str(health), HORIZONTAL_ALIGNMENT_RIGHT, 38, 15, 4, Color("#162135"))
		draw_string(font, Vector2(w - 45, 20), str(health), HORIZONTAL_ALIGNMENT_RIGHT, 38, 15, Color.WHITE)
