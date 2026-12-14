extends Control

# Rarity-coloured loot reveal. Decorative only; the reward is saved first.
var tint := Color("#ffd15f")
var rays: Texture2D
var elapsed := 0.0
const DURATION = 0.70

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	show_behind_parent = true

func _process(delta: float) -> void:
	elapsed = minf(DURATION, elapsed + delta)
	queue_redraw()
	if elapsed >= DURATION:
		set_process(false)

func _draw() -> void:
	var progress := clampf(elapsed / DURATION, 0, 1)
	var alpha := sin(progress * PI)
	var center := size * 0.5
	var extent := minf(size.y * 1.10, size.x * 0.85)
	if rays != null:
		draw_texture_rect(rays, Rect2(center - Vector2.ONE * extent / 2.0, Vector2.ONE * extent), false, Color(tint, alpha * 0.72))
	for i in range(12):
		var direction := Vector2.from_angle(float(i) * TAU / 12.0 + progress * 0.35)
		var point := center + direction * extent * (0.25 + 0.32 * progress)
		draw_line(center + direction * extent * 0.12, point, Color(tint, alpha * 0.65), 2.0, true)
		draw_circle(point, 2.5, Color(tint, alpha))
	draw_arc(center, extent * (0.20 + progress * 0.32), 0.0, TAU, 48, Color(tint, alpha * 0.85), 3.0, true)
