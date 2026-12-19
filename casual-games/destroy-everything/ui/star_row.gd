extends Control
# Three drawn stars (the UI fonts have no star glyph). Filled stars are gold, empty ones dim.
# pop() lets the earned stars land one after another with an overshoot.

var stars := 0
var star_size := 22.0
var pops: Array[float] = [1.0, 1.0, 1.0]

func _init(size_px: float = 22.0) -> void:
	star_size = size_px
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(star_size * 3.4, star_size * 1.15)

func set_stars(count: int) -> void:
	stars = clampi(count, 0, 3)
	pops = [1.0, 1.0, 1.0]
	queue_redraw()

func pop(count: int, animated: bool) -> void:
	set_stars(count)
	if not animated or not is_inside_tree():
		return
	for i in range(3):
		pops[i] = 0.0
		var tween := create_tween()
		tween.tween_interval(0.25 + 0.22 * float(i))
		tween.tween_method(func(v: float) -> void: pops[i] = v; queue_redraw(), 0.0, 1.0, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

static func star_points(center: Vector2, outer: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	for k in range(10):
		var r := outer if k % 2 == 0 else outer * 0.45
		points.append(center + Vector2.from_angle(-PI / 2.0 + float(k) * PI / 5.0) * r)
	return points

func _draw() -> void:
	var step := size.x / 3.0
	for i in range(3):
		var center := Vector2(step * (float(i) + 0.5), size.y * 0.55)
		var filled := i < stars
		var scale := pops[i] if filled else 1.0
		var outer := star_size * 0.55 * maxf(scale, 0.01)
		var shape := star_points(center, outer)
		if filled:
			draw_colored_polygon(star_points(center, outer * 1.18), Color(0.35, 0.22, 0.02, 0.9))
			draw_colored_polygon(shape, Color("#ffcf3c"))
			draw_colored_polygon(star_points(center + Vector2(0, -outer * 0.12), outer * 0.45), Color(1, 0.95, 0.7, 0.85))
		else:
			draw_colored_polygon(shape, Color(1, 1, 1, 0.16))
