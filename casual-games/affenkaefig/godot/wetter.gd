class_name Wetter extends Node3D
# Wetter: alle paar Minuten ein Schauer, nasse Strassen trocknen langsam ab, nachts mit Gewitter
var s: Node; var regen := 0.0; var nass := 0.0; var blitz := 0.0; var soll := 0.0; var zeit := 200.0; var bt := 6.0; var fest_ := false; var tropfen: MeshInstance3D; var holos: Array[Node3D] = []
func _init(spiel: Node) -> void:
	s = spiel; var n: int = [260, 700, 1300][s.stufe]; var V := PackedVector3Array(); var Z := PackedFloat32Array(); var I := PackedInt32Array()
	for i in n * 5 / 4:
		var o := V.size(); var z := [randf(), randf(), randf(), 0.0 if i < n else 1.0]
		for q: Vector3 in [Vector3(-1, -1, 0), Vector3(1, -1, 0), Vector3(1, 1, 0), Vector3(-1, 1, 0)]: V.append(q); Z.append_array(z)
		I.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_CUSTOM0] = Z; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); m.custom_aabb = AABB(Vector3(-9e3, -1e3, -9e3), Vector3(18e3, 2e3, 18e3))
	tropfen = Bau.effekt(m, "regen"); tropfen.visible = false; add_child(tropfen)
	_holo(Vector2(-2088.5, -1012.5), 9.0, 0.9, Color(0.05, 0.85, 1), Color(1, 0.1, 0.7)); _holo(Vector2(-52, -72), 30.0, 0.25, Color(1, 0.55, 0.05), Color(1, 0.08, 0.2)); _holo(Vector2(-1478, -676), 9.0, 2.4, Color(0.3, 1, 0.5), Color(0.1, 0.5, 1))
	if s.probe.has("regen"): beginne(float(s.probe.regen)); regen = soll; nass = soll; fest_ = true
func _holo(o: Vector2, h: float, w: float, a: Color, b: Color) -> void: # tanzendes Hologramm mit Sockel
	var F := Form.lade("affe"); var g := Node3D.new(); g.position = Vector3(o.x, Geo.ground(o.x, o.y), o.y); g.rotation.y = w; add_child(g); var m := ShaderMaterial.new(); m.shader = load("res://shaders/holo.gdshader"); m.set_shader_parameter("tanz", Affe.tanz_bild("affe")); m.set_shader_parameter("bild", F.bild("n1classic")); m.set_shader_parameter("a", Vector3(a.r, a.g, a.b)); m.set_shader_parameter("b", Vector3(b.r, b.g, b.b))
	var f := MeshInstance3D.new(); f.mesh = Festival.tanz_netz("affe", "n1"); f.material_override = m; f.scale = Vector3.ONE * h / 2.1; f.position.y = 1.2 if h < 20 else 6.0; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; f.custom_aabb = AABB(Vector3(-2, -1, -2), Vector3(4, 5, 4)); g.add_child(f); g.set_meta("figur", f); holos.append(g)
	var q := Quader.new(); var r := h * 0.09
	if h < 20:
		q.rohr(Vector3.ZERO, Vector3(0, 0.5, 0), r + 0.25, r, "17171b", 0.35, 18); q.rohr(Vector3(0, 0.5, 0), Vector3(0, 0.55, 0), r * 0.8, r * 0.8, a.to_html(false), 0.2, 18, 1.4)
		for i in 6: var u := i * TAU / 6; q.kiste(Vector3(0.12, 0.34, 0.05), Vector3(sin(u) * (r + 0.16), 0.24, cos(u) * (r + 0.16)), b.to_html(false), 0.3, 1.6, 0, Basis(Vector3.UP, u))
		g.add_child(q.bau(260)); Geo.koerper(o, 0.55, g.position.y, [o + Vector2(r, 0), o + Vector2(0, r), o - Vector2(r, 0), o - Vector2(0, r)])
	var st := Bau.effekt(Bau.rohr(r * 0.8, h * 0.34, h * 0.55, 28), "saeule", a); st.set_instance_shader_parameter("k", 0.3); st.position.y = 0.5 if h < 20 else 0.0; st.set_meta("nur_nachts", true); g.add_child(st); g.set_meta("strahl", st)
func beginne(k := 1.0) -> void: soll = k; zeit = randf_range(75, 140) if k > 0 else randf_range(240, 420)
func tick(dt: float) -> void:
	if not fest_:
		zeit -= dt; if zeit <= 0: beginne(0.0 if soll > 0 else randf_range(0.45, 1.0))
	regen = move_toward(regen, soll, dt * 0.09); nass = move_toward(nass, 1.0 if regen > 0.15 else 0.0, dt * (0.06 if regen > 0.15 else 0.011)); blitz = maxf(0, blitz - dt * 3.2)
	if regen > 0.7:
		bt -= dt
		if bt < 0: bt = randf_range(9, 24); blitz = 1.0; _donner()
	var drin: bool = Geo.tief != null; tropfen.visible = regen > 0.02 and not drin; s.himmel.regen = 0.0 if drin else regen; s.himmel.nass = nass; s.himmel.blitz = blitz * blitz * (0.6 + 0.4 * sin(blitz * 40)); RenderingServer.global_shader_parameter_set("wetter", Vector4(nass, regen, s.himmel.blitz, 0))
	s.ton.regen.volume_db = linear_to_db(maxf(0.0005, regen * (0.12 if drin else 0.5)))
	for g in holos: var d: float = s._p3().distance_to(g.position); g.visible = not drin and d < 900; var n: bool = s.himmel.nacht > 0.45; g.get_meta("figur").visible = n; g.get_meta("strahl").visible = n
func _donner() -> void: await get_tree().create_timer(randf_range(0.4, 2.2)).timeout; s.ton.fx("donner", randf_range(-9, -2), randf_range(0.8, 1.1))
