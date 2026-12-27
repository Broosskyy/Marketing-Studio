class_name Form
# Laedt modellierte Netze samt Texturen aus data/form/*.bin (gebaut mit tools/form)
static var lager := {}
var kopf: Dictionary; var roh: PackedByteArray; var o := 0; var bilder := {}; var netze: Array[ArrayMesh] = []; var fell: ArrayMesh
static func lade(n: String) -> Form:
	if not lager.has(n): var f := Form.new(); f._lies(n); lager[n] = f
	return lager[n]
func _lies(n: String) -> void:
	roh = FileAccess.get_file_as_bytes("res://data/form/%s.bin" % n); o = 4 + roh.decode_u32(0); kopf = JSON.parse_string(roh.slice(4, o).get_string_from_utf8())
	for i in kopf.netze.size(): netze.append(_netz("n%d" % i))
func teil(k: String) -> PackedByteArray: var t: Array = kopf.teile[k]; return roh.slice(o + int(t[0]), o + int(t[0]) + int(t[1]))
func hat(k: String) -> bool: return kopf.teile.has(k)
func bild(k: String) -> Texture2D:
	if not bilder.has(k): var im := Image.new(); im.load_webp_from_buffer(teil(k)); im.generate_mipmaps(); bilder[k] = ImageTexture.create_from_image(im)
	return bilder[k]
func _felder(p: String) -> Array:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = teil(p + "v").to_vector3_array(); a[Mesh.ARRAY_NORMAL] = teil(p + "n").to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = teil(p + "uv").to_vector2_array()
	a[Mesh.ARRAY_INDEX] = teil(p + "t").to_int32_array()
	if hat(p + "k"): a[Mesh.ARRAY_BONES] = PackedInt32Array(Array(teil(p + "k"))); a[Mesh.ARRAY_WEIGHTS] = teil(p + "w").to_float32_array()
	return a
func _netz(p: String) -> ArrayMesh: var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _felder(p)); return m
func pelz(schichten: int) -> ArrayMesh: # Fellschichten nur dort, wo Fell waechst
	if fell: return fell
	var a := _felder("n0"); var f := teil("n0f").to_float32_array(); var T: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var neu := {}; var I := PackedInt32Array(); var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var K := PackedInt32Array(); var W := PackedFloat32Array(); var F := PackedFloat32Array()
	for i in range(0, T.size(), 3):
		if f[T[i]] + f[T[i + 1]] + f[T[i + 2]] < 0.6: continue
		for j in 3:
			var q := T[i + j]
			if not neu.has(q):
				neu[q] = V.size(); V.append(a[Mesh.ARRAY_VERTEX][q]); N.append(a[Mesh.ARRAY_NORMAL][q]); U.append(a[Mesh.ARRAY_TEX_UV][q]); F.append(f[q])
				for z in 4: K.append(a[Mesh.ARRAY_BONES][q * 4 + z]); W.append(a[Mesh.ARRAY_WEIGHTS][q * 4 + z])
			I.append(neu[q])
	var n := V.size(); var b := []; b.resize(Mesh.ARRAY_MAX); var X := [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedInt32Array(), PackedFloat32Array(), PackedColorArray(), PackedInt32Array()]
	for s in schichten:
		X[0].append_array(V); X[1].append_array(N); X[2].append_array(U); X[3].append_array(K); X[4].append_array(W)
		for i in n: X[5].append(Color(F[i], 0, 0, (s + 1.0) / schichten))
		for i in I: X[6].append(i + s * n)
	b[Mesh.ARRAY_VERTEX] = X[0]; b[Mesh.ARRAY_NORMAL] = X[1]; b[Mesh.ARRAY_TEX_UV] = X[2]; b[Mesh.ARRAY_BONES] = X[3]; b[Mesh.ARRAY_WEIGHTS] = X[4]; b[Mesh.ARRAY_COLOR] = X[5]; b[Mesh.ARRAY_INDEX] = X[6]; fell = ArrayMesh.new(); fell.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b); return fell
