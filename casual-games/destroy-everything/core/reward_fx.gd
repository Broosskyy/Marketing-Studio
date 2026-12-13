extends Control

# Bounded debris, coin showers and expanding shockwaves; no strobing.
var particles: Array[Dictionary] = []
var notices: Array[Dictionary] = []
var rings: Array[Dictionary] = []
var banner: Dictionary = {}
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
	var count := 48 if big else 12
	for i in range(count):
		if particles.size() >= 240:
			particles.pop_front()
		var angle := randf_range(0.0, TAU)
		particles.append({"at": at, "vel": Vector2.from_angle(angle) * randf_range(65, 340 if big else 180),
			"life": randf_range(0.35, 0.9), "color": color, "radius": randf_range(3, 8),
			"angle": angle, "spin": randf_range(-8, 8), "coin": big and i % 3 == 0})
	if rings.size() >= 8:
		rings.pop_front()
	rings.append({"at": at, "color": color, "life": 0.48, "extent": 140.0 if big else 50.0})

func celebrate(text: String, detail: String, color: Color) -> void:
	banner = {"text": text, "detail": detail, "color": color, "life": 2.2}
	if enabled:
		for i in range(3):
			burst(size * Vector2(0.25 + float(i) * 0.25, 0.38), "", color, true)

func _process(delta: float) -> void:
	if not enabled:
		particles.clear()
		rings.clear()
	for i in range(particles.size() - 1, -1, -1):
		var p = particles[i]
		p.life -= delta
		if p.life <= 0:
			particles.remove_at(i)
		else:
			p.vel += Vector2(0, 300) * delta
			p.at += p.vel * delta
			p.angle += p.spin * delta
	for i in range(rings.size() - 1, -1, -1):
		rings[i].life -= delta
		if rings[i].life <= 0:
			rings.remove_at(i)
	for i in range(notices.size() - 1, -1, -1):
		var n = notices[i]
		n.life -= delta
		if n.life <= 0:
			notices.remove_at(i)
		else:
			n.at.y -= delta * 35
	if not banner.is_empty():
		banner.life -= delta
		if banner.life <= 0:
			banner.clear()
	queue_redraw()

func _draw() -> void:
	for ring in rings:
		var color: Color = ring.color
		var progress := 1.0 - float(ring.life) / 0.48
		color.a = (1.0 - progress) * 0.6
		draw_arc(ring.at, 8.0 + progress * float(ring.extent), 0.0, TAU, 32, color, 3.0, true)
	for p in particles:
		var color: Color = p.color
		color.a = clampf(p.life * 2.5, 0, 1)
		var radius: float = p.radius
		var at: Vector2 = p.at
		if p.coin:
			draw_circle(at, radius, Color(1.0, 0.71, 0.16, color.a))
			draw_arc(at, radius * 0.67, 0.0, TAU, 12, Color(1.0, 0.94, 0.52, color.a), 1.5, true)
		else:
			var points := PackedVector2Array()
			for k in range(4):
				points.append(at + Vector2.from_angle(float(p.angle) + k * TAU / 4.0) * radius)
			draw_colored_polygon(points, color)
	var font := ThemeDB.fallback_font
	for n in notices:
		if String(n.text).is_empty():
			continue
		var color: Color = n.color
		color.a = clampf(n.life * 3, 0, 1)
		var width := font.get_string_size(n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, n.size).x
		var point: Vector2 = n.at - Vector2(width / 2.0, 12)
		point.x = clampf(point.x, 3, maxf(3, size.x - width - 3))
		point.y = clampf(point.y, n.size, maxf(n.size, size.y - 5))
		draw_string_outline(font, point, n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, n.size, 5, Color(0.04, 0.05, 0.1, color.a))
		draw_string(font, point, n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, n.size, color)
	if not banner.is_empty():
		var alpha := minf(1.0, float(banner.life) * 2.0)
		var color: Color = banner.color
		color.a = alpha
		var width := minf(size.x - 24, 620.0)
		if width > 0:
			var box := Rect2(Vector2((size.x - width) / 2.0, size.y * 0.33), Vector2(width, 92))
			draw_rect(box, Color(0.04, 0.07, 0.13, alpha * 0.92))
			draw_rect(box, color, false, 3.0)
			var title_size := 27 if size.x < 500 else 34
			draw_string(font, box.position + Vector2(6, 37), banner.text, HORIZONTAL_ALIGNMENT_CENTER, width - 12, title_size, color)
			draw_string(font, box.position + Vector2(6, 68), banner.detail, HORIZONTAL_ALIGNMENT_CENTER, width - 12, 19, Color(1, 1, 1, alpha))
