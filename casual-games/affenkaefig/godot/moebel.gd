class_name Moebel
# Strassenmoebel aus gescannten Modellen (tools/modell/moebel.py): Netz mit selbst erzeugten Fernstufen, dazu Farbe und Relief
static var lager := {}
static func da() -> bool: return FileAccess.file_exists("res://data/moebel/bank.bin") # im Browser erst mit dem Paket welt
static func lade(n: String) -> Array: # [Netz, Material]
	if lager.has(n): return lager[n]
	var b := FileAccess.get_file_as_bytes("res://data/moebel/%s.bin" % n); var e := b.decode_u32(0); var k := b.decode_u32(4); var o := 8; var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = b.slice(o, o + e * 12).to_vector3_array(); o += e * 12; a[Mesh.ARRAY_NORMAL] = b.slice(o, o + e * 12).to_vector3_array(); o += e * 12; a[Mesh.ARRAY_TEX_UV] = b.slice(o, o + e * 8).to_vector2_array(); o += e * 8; a[Mesh.ARRAY_INDEX] = b.slice(o, o + k * 4).to_int32_array(); o += k * 4
	var t := SurfaceTool.new(); t.create_from_arrays(a); t.generate_tangents(); var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, t.commit_to_arrays()); im.generate_lods(60, 25, [])
	var B: Array[ImageTexture] = []
	for i in 2: var g := b.decode_u32(o); var q := Image.new(); q.load_webp_from_buffer(b.slice(o + 4, o + 4 + g)); q.generate_mipmaps(i == 1); B.append(ImageTexture.create_from_image(q)); o += 4 + g
	var m := StandardMaterial3D.new(); m.albedo_texture = B[0]; m.normal_enabled = true; m.normal_texture = B[1]; m.roughness_texture = B[1]; m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE; m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	lager[n] = [im.get_mesh(), m]; return lager[n]
static func setze(g: Node3D, l: Dictionary, weit: float) -> void: # l: {Name: [Lage, ..]}; in Stuecken von 64 m, damit weit weg nichts gezeichnet wird
	for n: String in l:
		var fe := {}
		for T: Transform3D in l[n]: var f := Vector2i((Vector2(T.origin.x, T.origin.z) / 64).floor()); if not fe.has(f): fe[f] = [] as Array[Transform3D]
		for T: Transform3D in l[n]: fe[Vector2i((Vector2(T.origin.x, T.origin.z) / 64).floor())].append(T)
		for f: Vector2i in fe:
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = lade(n)[0]; mm.instance_count = fe[f].size(); for i in mm.instance_count: mm.set_instance_transform(i, fe[f][i])
			var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = lade(n)[1]; o.visibility_range_end = weit; g.add_child(o)
