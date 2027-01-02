class_name Bau
# Gemeinsame Bauteile: Modelle, Materialien, Lichter, Schilder, Effekte
static var D: Dictionary
static var stoffe := {}
const MAT := {"0.351": "ding", "lit": "ding", "two0.351": "ding_zwei", "king0.91": "koenig", "crowd1.30": "publikum", "pix0.10": "pixel"}
const ROT := Color("#e0262c")
const GELB := Color("#ffb80a")
const WEISS := Color("#f6efe4")
static var schrift: Font
static func load_all() -> void: D = load("res://data/models.res").get_meta("d"); schrift = load("res://schrift/bowlby.woff2"); foto("res://data/"); Affe.melde_an()
static var farbe: Texture2DArray; static var relief: Texture2DArray; static var hoehe: Texture2DArray
static func foto(ordner: String) -> void: # Material-Ebenen: 512er im Startpaket, 1024er kommen am PC nach
	for n: String in ["farbe", "relief", "hoehe"]:
		var b := FileAccess.get_file_as_bytes(ordner + "stoff_%s.bin" % n); var i := 0; var l: Array[Image] = []
		while i < b.size():
			var g := b.decode_u32(i); var im := Image.new(); im.load_webp_from_buffer(b.slice(i + 4, i + 4 + g)); im.convert(Image.FORMAT_L8 if n == "hoehe" else Image.FORMAT_RGB8); im.generate_mipmaps(n == "relief"); l.append(im); i += 4 + g
		if l.is_empty(): return
		var t: Texture2DArray = farbe if n == "farbe" else relief if n == "relief" else hoehe
		if not t: t = Texture2DArray.new()
		t.create_from_images(l)
		if n == "farbe": farbe = t
		elif n == "relief": relief = t
		else: hoehe = t
static func stoff(n: String) -> ShaderMaterial:
	n = MAT.get(n, n)
	if not stoffe.has(n): var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n); stoffe[n] = m
	return stoffe[n]
static func netz(m: Mesh, mat: String, schatten := true) -> MeshInstance3D:
	var o := MeshInstance3D.new()
	o.mesh = m
	o.material_override = stoff(mat)
	if not schatten:
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return o
static func lin(c: Color) -> Color: return c.srgb_to_linear()
static func prop(q: Dictionary, into: Node3D = null) -> Node3D:
	var g := into if into else Node3D.new()
	for k: String in q.m: g.add_child(netz(q.m[k], k))
	for s: Array in q.sign: g.add_child(_schild(s))
	if q.halo.size(): var l := []; for h: Array in q.halo: l.append([h[0], Color(h[2].r, h[2].g, h[2].b) * h[3] * 0.5, 0.0]); g.add_child(birnen(l, 3.0))
	return g
static func _schild(s: Array) -> MeshInstance3D: var o := MeshInstance3D.new(); var p := QuadMesh.new(); p.size = Vector2(s[1], s[2]); o.mesh = p; o.transform = s[0]; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var m := StandardMaterial3D.new(); m.albedo_texture = s[3]; m.emission_enabled = true; m.emission_texture = s[3]; m.emission_energy_multiplier = 0.5; m.roughness = 0.5; o.material_override = m; return o
# Schild mit Text, von beiden Seiten lesbar
static func schild(t: String, w := 3.6, bg := Color("#8a1218"), beide := true) -> Node3D:
	var g := Node3D.new(); var h := w * 0.24; var b := MeshInstance3D.new(); var m := BoxMesh.new(); m.size = Vector3(w, h, 0.08); b.mesh = m; var s := StandardMaterial3D.new(); s.albedo_color = bg; s.roughness = 0.5; b.material_override = s; g.add_child(b)
	for v in ([0, 1] if beide else [0]): var l := Label3D.new(); l.text = t; l.font = schrift; l.font_size = 64; l.outline_size = 0; l.pixel_size = minf(w * 0.86 / maxf(1, schrift.get_string_size(t, 0, -1, 64).x), h * 0.0085); l.modulate = WEISS; l.position.z = 0.05 - v * 0.1; l.rotation.y = v * PI; l.shaded = false; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; g.add_child(l)
	return g
static func birnen(l: Array, gr := 0.5) -> MultiMeshInstance3D: # Eintrag: Ort, Farbe, Phase
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = QuadMesh.new(); mm.instance_count = l.size(); var b := AABB(l[0][0], Vector3.ZERO)
	for i in l.size(): var c := lin(l[i][1]); mm.set_instance_transform(i, Transform3D(Basis(), l[i][0])); mm.set_instance_custom_data(i, Color(c.r, c.g, c.b, fposmod(l[i][2], 2.0))); b = b.expand(l[i][0])
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.custom_aabb = b.grow(2); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var k := "birne%.1f" % gr
	if not stoffe.has(k): var m := ShaderMaterial.new(); m.shader = load("res://shaders/birne.gdshader"); m.set_shader_parameter("gr", gr); stoffe[k] = m
	o.material_override = stoffe[k]; return o
static func kette(a: Vector3, b: Vector3, n: int, sag: float, col: Array) -> Array:
	var l := []
	for i in n + 1:
		var t := float(i) / n
		l.append([a.lerp(b, t) - Vector3(0, sin(t * PI) * sag, 0), col[i % col.size()], i / 5.0])
	return l
static func effekt(mesh: Mesh, sh: String, c: Variant = null) -> MeshInstance3D:
	var o := MeshInstance3D.new(); o.mesh = mesh; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var k := sh + str(c)
	if not stoffe.has(k):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % sh)
		if c is Color:
			var q := lin(c)
			m.set_shader_parameter("c", Vector3(q.r, q.g, q.b))
		stoffe[k] = m
	o.material_override = stoffe[k]; return o
static func rohr(r0: float, r1: float, h: float, n := 20) -> ArrayMesh: # offener Kegelmantel von y 0 bis h
	var c := CylinderMesh.new(); c.bottom_radius = r0; c.top_radius = r1; c.height = h; c.radial_segments = n; c.rings = 1; c.cap_top = false; c.cap_bottom = false; var a := c.get_mesh_arrays(); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	for i in v.size(): v[i].y += h / 2
	a[Mesh.ARRAY_VERTEX] = v; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
static var kegel: Mesh
static func strahl(c: Color) -> MeshInstance3D:
	if not kegel:
		kegel = rohr(0.12, 2.3, 26)
	return effekt(kegel, "strahl", c)
static func schrift_label(t: String, br: float, f: Color, weit := 120.0) -> Label3D: # einzelnes Wort in Hausschrift, br Meter breit
	var l := Label3D.new(); l.text = t; l.font = schrift; l.font_size = 64; l.outline_size = 0; l.pixel_size = br / schrift.get_string_size(t, 0, -1, 64).x; l.modulate = f; l.shaded = false; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; l.visibility_range_end = weit; return l
