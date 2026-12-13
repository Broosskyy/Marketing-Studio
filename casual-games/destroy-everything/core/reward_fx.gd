extends Control

# Reusable bounded, non-blocking reward layer. No flashing or screen shake.
var particles: Array[Dictionary] = []
var notices: Array[Dictionary] = []
var enabled := true

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func burst(at: Vector2, text: String, color: Color, big := false) -> void:
	if notices.size() >= 12:
		notices.pop_front()
	notices.append({"at": at, "text": text, "color": color, "life": 1.15,
		"size": 28 if big else 19})
	if not enabled:
		return
	var count := 36 if big else 9
	for i in range(count):
		if particles.size() >= 180:
			particles.pop_front()
		var angle := randf_range(0.0, TAU)
		particles.append({"at": at, "vel": Vector2.from_angle(angle) * randf_range(45, 230),
			"life": randf_range(0.35, 0.8), "color": color, "radius": randf_range(2, 6)})

func _process(delta: float) -> void:
	for i in range(particles.size() - 1, -1, -1):
		var p = particles[i]
		p.life -= delta
		if p.life <= 0:
			particles.remove_at(i)
		else:
			p.vel += Vector2(0, 180) * delta
			p.at += p.vel * delta
	for i in range(notices.size() - 1, -1, -1):
		var n = notices[i]
		n.life -= delta
		if n.life <= 0:
			notices.remove_at(i)
		else:
			n.at.y -= delta * 35
	queue_redraw()

func _draw() -> void:
	for p in particles:
		var color: Color = p.color
		color.a = clampf(p.life * 2.5, 0, 1)
		draw_circle(p.at, p.radius, color)
	var font = ThemeDB.fallback_font
	for n in notices:
		var color: Color = n.color
		color.a = clampf(n.life * 3, 0, 1)
		var width = font.get_string_size(n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, n.size).x
		var point: Vector2 = n.at - Vector2(width / 2.0, 12)
		point.x = clampf(point.x, 3, maxf(3, size.x - width - 3))
		point.y = clampf(point.y, n.size, maxf(n.size, size.y - 5))
		draw_string_outline(font, point, n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, n.size, 5, Color(0.04, 0.05, 0.1, color.a))
		draw_string(font, point, n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, n.size, color)
