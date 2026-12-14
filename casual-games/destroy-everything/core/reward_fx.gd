extends Control

# Bounded debris, coin showers and expanding shockwaves; no strobing.
var particles: Array[Dictionary] = []
var notices: Array[Dictionary] = []
var rings: Array[Dictionary] = []
var fragments: Array[Dictionary] = []
var sparks: Array[Dictionary] = []
var banner: Dictionary = {}
var enabled := true
var celebration_cooldown := 0.0
var sprite_art: Array[Texture2D] = []
var sprites: Array[Dictionary] = []
const MAX_SPRITES = 6

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func play_sprite(index: int, at: Vector2, extent: float, duration: float) -> void:
	if not enabled or index < 0 or index >= sprite_art.size() or sprite_art[index] == null:
		return
	if sprites.size() >= MAX_SPRITES:
		sprites.pop_front()
	var life := clampf(duration, 0.12, 0.8)
	sprites.append({"index":index, "at":at, "extent":clampf(extent, 24.0, 260.0), "life":life, "duration":life})

func burst(at: Vector2, text: String, color: Color, big := false) -> void:
	if not text.is_empty():
		if notices.size() >= 3:
			notices.pop_front()
		notices.append({"at": at, "text": text, "color": color, "life": 0.55,
			"size": 20 if big else 16})
	if not enabled:
		return
	var count := 22 if big else 6
	for i in range(count):
		if particles.size() >= 100:
			particles.pop_front()
		var angle := randf_range(0.0, TAU)
		particles.append({"at": at, "vel": Vector2.from_angle(angle) * randf_range(65, 340 if big else 180),
			"life": randf_range(0.35, 0.9), "color": color, "radius": randf_range(3, 8),
			"angle": angle, "spin": randf_range(-8, 8), "coin": big and i % 3 == 0})
	if rings.size() >= 4:
		rings.pop_front()
	rings.append({"at": at, "color": color, "life": 0.48, "extent": 76.0 if big else 32.0})

# Texture fragments use the actual destroyed sprite, not generic squares.
func shatter(texture: Texture2D, at: Vector2, extent: float, material: String, heavy: bool) -> void:
	if not enabled or texture == null:
		return
	var edge := 4 if heavy else 3
	var tex_size := texture.get_size()
	var cell := tex_size / float(edge)
	for y in range(edge):
		for x in range(edge):
			if fragments.size() >= 96:
				fragments.pop_front()
			var offset := Vector2(x + 0.5, y + 0.5) / float(edge) - Vector2(0.5, 0.5)
			var direction := (offset + Vector2(randf_range(-0.2, 0.2), randf_range(-0.2, 0.2))).normalized()
			fragments.append({"texture": texture, "source": Rect2(Vector2(x,y)*cell, cell), "at": at + offset * extent,
				"vel": direction * randf_range(70, 270 if heavy else 170) + Vector2(0,-70),
				"size": extent / float(edge), "life": randf_range(0.45,0.95),
				"angle": 0.0, "spin": randf_range(-9,9)})
	var spark_color := Color("#ffd18b") if material == "metal" else Color("#bcf7ff") if material == "crystal" else Color("#ff9860") if material == "explosive" else Color("#e6bc8b")
	for i in range(24 if heavy else 9):
		if sparks.size() >= 96:
			sparks.pop_front()
		sparks.append({"at": at, "vel": Vector2.from_angle(randf_range(0, TAU)) * randf_range(100, 380),
			"color": spark_color, "life": randf_range(0.14, 0.40)})

func celebrate(text: String, detail: String, color: Color) -> void:
	if celebration_cooldown > 0:
		return
	celebration_cooldown = 2.0
	banner = {"text": text, "detail": detail, "color": color, "life": 1.15}
	if enabled:
		for i in range(3):
			burst(size * Vector2(0.25 + float(i) * 0.25, 0.22), "", color, true)

func _process(delta: float) -> void:
	celebration_cooldown = maxf(0, celebration_cooldown - delta)
	if not enabled:
		particles.clear()
		rings.clear()
		fragments.clear()
		sparks.clear()
		sprites.clear()
	for i in range(sprites.size() - 1, -1, -1):
		sprites[i].life -= delta
		if sprites[i].life <= 0:
			sprites.remove_at(i)
	for i in range(fragments.size() - 1, -1, -1):
		var f = fragments[i]
		f.life -= delta
		if f.life <= 0:
			fragments.remove_at(i)
		else:
			f.vel += Vector2(0, 420) * delta
			f.at += f.vel * delta
			f.angle += f.spin * delta
	for i in range(sparks.size() - 1, -1, -1):
		var spark = sparks[i]
		spark.life -= delta
		if spark.life <= 0:
			sparks.remove_at(i)
		else:
			spark.at += spark.vel * delta
			spark.vel *= maxf(0, 1.0 - delta * 3.0)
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
	for effect in sprites:
		var progress := 1.0 - float(effect.life) / float(effect.duration)
		var extent: float = float(effect.extent) * (0.50 + progress * 0.65)
		var opacity := clampf((1.0 - progress) * 1.8, 0.0, 1.0) * minf(1.0, 0.4 + progress * 8.0)
		var center: Vector2 = effect.at
		draw_texture_rect(sprite_art[int(effect.index)], Rect2(center - Vector2.ONE * extent / 2.0, Vector2.ONE * extent), false, Color(1, 1, 1, opacity))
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
	for f in fragments:
		var extent: float = f.size
		var alpha := minf(1, float(f.life) * 3.5)
		draw_set_transform(f.at, f.angle)
		draw_texture_rect_region(f.texture, Rect2(Vector2(-extent/2,-extent/2), Vector2(extent,extent)), f.source, Color(1,1,1,alpha))
	draw_set_transform(Vector2.ZERO)
	for spark in sparks:
		var color: Color = spark.color
		color.a = minf(1, float(spark.life) * 4)
		var point: Vector2 = spark.at
		var velocity: Vector2 = spark.vel
		draw_line(point, point - velocity * 0.035, color, 2.5, true)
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
			var box := Rect2(Vector2((size.x - width) / 2.0, size.y * 0.18), Vector2(width, 68))
			draw_rect(box, Color(0.04, 0.07, 0.13, alpha * 0.92))
			draw_rect(box, color, false, 3.0)
			var title_size := 23
			while title_size > 13 and font.get_string_size(banner.text, HORIZONTAL_ALIGNMENT_LEFT, -1, title_size).x > width - 18:
				title_size -= 1
			draw_string(font, box.position + Vector2(6, 29), banner.text, HORIZONTAL_ALIGNMENT_CENTER, width - 12, title_size, color)
			draw_string(font, box.position + Vector2(6, 53), banner.detail, HORIZONTAL_ALIGNMENT_CENTER, width - 12, 19, Color(1, 1, 1, alpha))
