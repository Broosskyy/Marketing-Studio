extends Button

const Art = preload("res://ui/arcade_art.gd")
var artwork: Texture2D
var object_name := ""
var health := 0
var maximum := 1
var is_boss := false
var explosive := false
var hit_time := 0.0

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
	add_theme_stylebox_override("normal", Art.panel(Color("#24374d"), edge.darkened(0.25), 13, 3))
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
	var title_size := clampi(int(w / 8.3), 12, 19)
	var art_size := maxf(12, minf(w - 18, h - 39))
	var punch := 1.0 + 0.12 * sin(hit_time / 0.19 * PI)
	var extent := art_size * punch
	if artwork != null:
		var position := Vector2(w / 2.0 - extent / 2.0, 3.0 + (art_size - extent) / 2.0)
		draw_texture_rect(artwork, Rect2(position, Vector2(extent, extent)), false)
	var label := object_name
	draw_string(font, Vector2(3, h - 20), label, HORIZONTAL_ALIGNMENT_CENTER, w - 6, title_size, Color("#f4f3e7"))
	var bar := Rect2(9, h - 13, maxf(1, w - 18), 6)
	draw_rect(bar, Color("#111c2c"))
	var fraction := clampf(float(health) / maximum, 0, 1)
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * fraction, bar.size.y)), Color("#7ce49d") if fraction > 0.35 else Color("#ff985e"))
	if is_boss or explosive:
		var tag := "BOSS" if is_boss else "BOOM"
		var color := Color("#ffcf66") if is_boss else Color("#ff9166")
		draw_rect(Rect2(7, 7, 48, 19), Color("#152036"))
		draw_string(font, Vector2(8, 21), tag, HORIZONTAL_ALIGNMENT_CENTER, 46, 12, color)
	if health > 1:
		draw_string_outline(font, Vector2(w - 45, 20), str(health), HORIZONTAL_ALIGNMENT_RIGHT, 38, 15, 4, Color("#162135"))
		draw_string(font, Vector2(w - 45, 20), str(health), HORIZONTAL_ALIGNMENT_RIGHT, 38, 15, Color.WHITE)
