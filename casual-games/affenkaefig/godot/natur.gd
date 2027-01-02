class_name Natur
# Baeume, Buesche und Gras aus gescannten Zweigen (tools/modell): Netze und Kartenebenen
static var bilder := {}; static var netze := {}
static func da() -> bool: return FileAccess.file_exists("res://data/natur/karten_k.bin") # im Browserpaket nicht dabei
static func ebenen(n: String) -> Texture2DArray:
	if bilder.has(n): return bilder[n]
	var b := FileAccess.get_file_as_bytes("res://data/natur/%s.bin" % n); var i := 0; var l: Array[Image] = []
	while i < b.size():
		var g := b.decode_u32(i); var im := Image.new(); im.load_webp_from_buffer(b.slice(i + 4, i + 4 + g)); im.convert(Image.FORMAT_RGBA8); im.generate_mipmaps(); l.append(im); i += 4 + g
	var t := Texture2DArray.new(); t.create_from_images(l); bilder[n] = t; return t
static func netz(n: String) -> ArrayMesh:
	if netze.has(n): return netze[n]
	var b := FileAccess.get_file_as_bytes("res://data/natur/%s.bin" % n); var e := b.decode_u32(0); var k := b.decode_u32(4); var o := 8; var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = b.slice(o, o + e * 12).to_vector3_array(); o += e * 12; a[Mesh.ARRAY_NORMAL] = b.slice(o, o + e * 12).to_vector3_array(); o += e * 12; a[Mesh.ARRAY_TEX_UV] = b.slice(o, o + e * 8).to_vector2_array(); o += e * 8
	var c := PackedColorArray(); c.resize(e)
	for i in e: var u := o + i * 4; c[i] = Color8(b[u], b[u + 1], b[u + 2], b[u + 3])
	o += e * 4; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = b.slice(o, o + k * 4).to_int32_array(); var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); netze[n] = m; return m
static func bueschel() -> ArrayMesh: # drei gekreuzte Streifen Gras, 0,6 m breit
	var P := PackedVector3Array(); var U := PackedVector2Array(); var N := PackedVector3Array()
	for i in 3:
		var a := i * PI / 3; var d := Vector3(cos(a), 0, sin(a)) * 0.32; var v := Vector3(-d.z, 0, d.x) * 0.25
		for q: Vector2 in [Vector2(-1, 0), Vector2(1, 1), Vector2(1, 0), Vector2(-1, 0), Vector2(-1, 1), Vector2(1, 1)]: P.append(d * q.x + v + Vector3(0, q.y * 0.62 - 0.02, 0)); U.append(Vector2((q.x + 1) / 2, 1 - q.y)); N.append(Vector3.UP)
	return _flach(P, N, U)
static func blattkarte() -> ArrayMesh: # eine geknickte Zweigkarte, Fuss am Ursprung, zeigt nach +y
	var P := PackedVector3Array(); var U := PackedVector2Array(); var N := PackedVector3Array()
	for s: float in [-1.0, 1.0]:
		for q: Vector2 in [Vector2(0, 0), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0), Vector2(0, 1), Vector2(1, 1)]: P.append(Vector3(s * q.x * 0.5, q.y, -q.x * 0.12)); U.append(Vector2(0.5 + s * q.x * 0.5, 1 - q.y)); N.append(Vector3(s * q.x * 0.5, 0.5, 0.9).normalized())
	return _flach(P, N, U)
static func _flach(P: PackedVector3Array, N: PackedVector3Array, U: PackedVector2Array) -> ArrayMesh: var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
static var laub_mat: ShaderMaterial
static func hecken(l: Array, stufe: int) -> MultiMeshInstance3D: # l: [Lage, Laenge, Hoehe, Breite]; Zweige ueber alle Flaechen
	var T: Array[Transform3D] = []; var C: Array[Color] = []; var z := RandomNumberGenerator.new(); z.seed = 7; var dicht: float = [6.0, 12.0, 16.0][stufe]; var w := AABB()
	for h: Array in l:
		var o: Transform3D = h[0]; var b: float = maxf(0.16, h[3] / 2); var um: float = h[2] * 2 + b * 2; var gr := z.randf()
		for i in int(h[1] * um * dicht): # Umfang abrollen: links hoch, oben, rechts
			var u := z.randf() * um; var n := Vector3(-1, 0.1, 0) if u < h[2] else Vector3(0, 1, 0) if u < h[2] + b * 2 else Vector3(1, 0.1, 0); var p := Vector3(-b, u, 0) if u < h[2] else Vector3(u - h[2] - b, h[2], 0) if u < h[2] + b * 2 else Vector3(b, u - h[2] - b * 2, 0)
			p.z = (z.randf() - 0.5) * h[1]
			if z.randf() < b * 2 / (h[1] + b * 2) and h[1] > 0.5: var e := signf(z.randf() - 0.5); n = Vector3(0, 0.1, e); p = Vector3(z.randf_range(-b, b), z.randf() * h[2], e * h[1] / 2) # Stirnseiten
			var hoch := (n * 0.55 + Vector3(z.randf_range(-0.5, 0.5), z.randf_range(0.0, 0.9), z.randf_range(-0.8, 0.8))).normalized(); var quer := hoch.cross(n).normalized(); if quer.length() < 0.5: quer = Vector3.BACK
			var g := z.randf_range(0.34, 0.52); var ba := Basis(quer * g, hoch * g, quer.cross(hoch) * g); if ba.z.dot(n) < 0: ba = Basis(-ba.x, ba.y, -ba.z)
			T.append(o * Transform3D(ba, p - n * 0.02 - hoch * g * 0.4)); C.append(Color(z.randi_range(0, 3), gr * 0.7 + z.randf() * 0.3, lerpf(0.55, 1.05, clampf(p.y / maxf(0.5, h[2]), 0, 1)), 0)); w = AABB(T[0].origin, Vector3.ZERO) if T.size() == 1 else w.expand(T[-1].origin)
	if T.is_empty(): return null
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = blattkarte(); mm.instance_count = T.size()
	for i in T.size(): mm.set_instance_transform(i, T[i]); mm.set_instance_custom_data(i, C[i])
	if not laub_mat: laub_mat = ShaderMaterial.new(); laub_mat.shader = load("res://shaders/blatt.gdshader"); stoff(laub_mat, stufe == 2)
	var o2 := MultiMeshInstance3D.new(); o2.multimesh = mm; o2.material_override = laub_mat; o2.custom_aabb = w.grow(1); o2.visibility_range_end = [60.0, 90.0, 190.0][stufe] * Himmel.mal(1.6); return o2
static func stoff(m: ShaderMaterial, fein: bool) -> void: m.set_shader_parameter("karten", ebenen("karten" if fein else "karten_k")); m.set_shader_parameter("karten_n", ebenen("karten_n")); m.set_shader_parameter("rinde", ebenen("rinde"))
