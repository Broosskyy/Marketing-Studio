class_name Splitter extends MultiMeshInstance3D
# Fliegende Truemmer und Funken, ein Zeichenaufruf
const N := 160
var teil: Array[Dictionary] = []; var i := 0; var lebt := 0
func _init() -> void:
	var m := BoxMesh.new(); m.size = Vector3.ONE * 0.26; var s := StandardMaterial3D.new(); s.vertex_color_use_as_albedo = true; s.vertex_color_is_srgb = true; s.roughness = 0.5; m.material = s; multimesh = MultiMesh.new(); multimesh.transform_format = MultiMesh.TRANSFORM_3D; multimesh.use_colors = true; multimesh.mesh = m; multimesh.instance_count = N; custom_aabb = AABB(Vector3(-9e3, -1e3, -9e3), Vector3(18e3, 2e3, 18e3)); visible = false
	for n in N: teil.append({l = 0.0, p = Vector3.ZERO, v = Vector3.ZERO, s = 1.0}); multimesh.set_instance_transform(n, Transform3D(Basis().scaled(Vector3.ZERO), Vector3.ZERO))
func los(p: Vector3, n: int, kraft: float, farben: Array) -> void:
	visible = true
	for q in n: teil[i] = {l = randf_range(0.7, 1.4), p = p + Vector3(randf_range(-0.5, 0.5), randf_range(0, 1), randf_range(-0.5, 0.5)), v = Vector3(randf_range(-1, 1), randf_range(0.5, 1.4), randf_range(-1, 1)) * kraft, s = randf_range(0.4, 1.4)}; multimesh.set_instance_color(i, Color(3, 1.6, 0.4) if randf() < 0.3 else farben.pick_random()); i = (i + 1) % N
func tick(dt: float) -> void:
	if not visible: return
	lebt = 0
	for n in N:
		var t := teil[n]; if t.l <= 0: continue
		t.l -= dt; lebt += 1; t.v.y -= 22 * dt; t.p += t.v * dt; var y := Geo.ground(t.p.x, t.p.z) + 0.12; if t.p.y < y: t.p.y = y; t.v *= Vector3(0.7, -0.4, 0.7)
		multimesh.set_instance_transform(n, Transform3D(Basis(Vector3(0.6, 0.8, 0), t.l * 9).scaled(Vector3.ONE * maxf(0.001, minf(1, t.l * 2)) * t.s if t.l > 0 else Vector3.ONE * 0.001), t.p))
	if lebt == 0: visible = false
