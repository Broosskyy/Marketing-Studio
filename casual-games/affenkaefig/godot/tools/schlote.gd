extends SceneTree
# Nimmt die erfundenen Schornsteine aus den Haeuserkacheln, wo der Laserscan (../daten/laser.json) die echten kennt. Nach tools/bake.gd ausfuehren; darf mehrfach laufen.
func _init() -> void:
	mach(); quit()
func utm(x: float, z: float) -> Vector2: return Vector2(379872.0 + 1.0013 * x - 0.0227 * z, 5580378.0 - z * 1.0002 - 0.0229 * x) # auf wenige Meter genau
func mach() -> void:
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../daten/laser.json"))); var K := {}; for k: Array in D.kacheln: K[Vector2i(int(k[0]), int(k[1]))] = true
	var weg := 0; var n := 0; var fl := Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES | (Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT); var T: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/town.json"))
	for t: String in T:
		if not T[t].get("h"): continue
		var g := t.split("_"); var o := Vector2(int(g[0]), int(g[1])) * 256; var da := false
		for e: Vector2 in [o, o + Vector2(256, 0), o + Vector2(0, 256), o + Vector2(256, 256)]: var u := utm(e.x, e.y); da = da or K.has(Vector2i((u / 1000).floor()))
		if not da: continue
		var pfad := Geo.kachel(Vector2i(int(g[0]), int(g[1])), "haus"); var m := load(pfad) as ArrayMesh; var a := m.surface_get_arrays(0); var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var C: PackedColorArray = a[Mesh.ARRAY_COLOR]; var V: PackedVector3Array = a[0]; var c: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]; var J := PackedInt32Array(); var alt := I.size()
		for i in range(0, alt, 3):
			var q := I[i]; var f := C[q].to_html(false)
			if (f == "3c3c3e" or f == "985a45") and c.decode_half(q * 8 + 4) > 80 and V[q].distance_to(V[I[i + 1]]) < 2.6 and V[q].distance_to(V[I[i + 2]]) < 2.6: var u := utm(o.x + V[q].x, o.y + V[q].z); if K.has(Vector2i((u / 1000).floor())): continue
			J.append_array([q, I[i + 1], I[i + 2]])
		if J.size() == alt: continue
		var um := {}; var neu := PackedInt32Array(); for q in J: # nur benutzte Ecken behalten
			if not um.has(q): um[q] = um.size()
			neu.append(um[q])
		var b := []; b.resize(Mesh.ARRAY_MAX); var nv := PackedVector3Array(); var nn := PackedVector3Array(); var nc := PackedColorArray(); var c0 := PackedByteArray(); var c1 := PackedByteArray(); var e1: PackedByteArray = a[Mesh.ARRAY_CUSTOM1]; var nm: PackedVector3Array = a[1]
		for q: int in um: nv.append(V[q]); nn.append(nm[q]); nc.append(C[q]); c0.append_array(c.slice(q * 8, q * 8 + 8)); c1.append_array(e1.slice(q * 8, q * 8 + 8))
		b[0] = nv; b[1] = nn; b[Mesh.ARRAY_COLOR] = nc; b[Mesh.ARRAY_CUSTOM0] = c0; b[Mesh.ARRAY_CUSTOM1] = c1; b[Mesh.ARRAY_INDEX] = neu; var r := ArrayMesh.new(); r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, fl); ResourceSaver.save(r, pfad, ResourceSaver.FLAG_COMPRESS); weg += (alt - J.size()) / 3; n += 1
	print("Kacheln geaendert ", n, ", Dreiecke entfernt ", weg)
