extends SceneTree
# Autos aus tools/modell/auto.py zu Godot-Netzen backen: godot --headless --path . -s tools/autobacken.gd -- <zwischenordner>
func _init() -> void:
	var q: String = OS.get_cmdline_user_args()[0]; DirAccess.make_dir_recursive_absolute("res://data/autos")
	for f in DirAccess.get_files_at(q):
		if f.ends_with(".bin"): var r := Resource.new(); r.set_meta("n", hol(q + "/" + f)); ResourceSaver.save(r, "res://data/autos/%s.res" % f.get_basename(), ResourceSaver.FLAG_COMPRESS); print(f)
	quit()
func hol(n: String) -> Array: # [Karosserie fein, grob, Rad fein, grob], Raeder je [links, rechts]
	var b := FileAccess.get_file_as_bytes(n).decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP); var o := 0; var R := []
	for i in 4:
		var e := b.decode_u32(o); var k := b.decode_u32(o + 4); o += 8; var P := b.slice(o, o + e * 12).to_vector3_array(); o += e * 12; var N := PackedVector3Array(); var U := PackedVector2Array(); N.resize(e); U.resize(e)
		for j in e: var u := o + j * 4; N[j] = Vector3(b[u] / 127.5 - 1, b[u + 1] / 127.5 - 1, b[u + 2] / 127.5 - 1).normalized(); U[j] = Vector2(b[u + 3], 0)
		o += e * 4; var I := b.slice(o, o + k * 4).to_int32_array(); o += k * 4
		if i < 2:
			var blech := PackedInt32Array(); var scheibe := PackedInt32Array()
			for t in range(0, k, 3):
				var m := int(U[I[t]].x); if i == 0 and (m == 4 or m == 14): scheibe.append_array(I.slice(t, t + 3))
				else: blech.append_array(I.slice(t, t + 3))
			var a := _netz(ArrayMesh.new(), P, N, U, blech); if scheibe.size(): _netz(a, P, N, U, scheibe)
			R.append(a)
		else:
			var l := _netz(ArrayMesh.new(), P, N, U, I); for j in e: P[j].x = -P[j].x; N[j].x = -N[j].x
			I.reverse(); R.append([_netz(ArrayMesh.new(), P, N, U, I), l])
	return R
func _netz(m: ArrayMesh, P: PackedVector3Array, N: PackedVector3Array, U: PackedVector2Array, I: PackedInt32Array) -> ArrayMesh: # nur die benutzten Ecken
	var neu := PackedInt32Array(); neu.resize(P.size()); neu.fill(-1); var p := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var J := PackedInt32Array(); J.resize(I.size())
	for i in I.size():
		var v := I[i]; if neu[v] < 0: neu[v] = p.size(); p.append(P[v]); n.append(N[v]); u.append(U[v])
		J[i] = neu[v]
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = p; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_INDEX] = J; m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); return m
