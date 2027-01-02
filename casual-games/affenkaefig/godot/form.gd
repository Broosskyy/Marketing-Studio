class_name Form
# Laedt modellierte Netze samt Texturen aus data/form/*.bin (gebaut mit tools/form)
static var lager := {}; static var auftrag := {} # auftrag: laufende Ladevorgaenge im Hintergrund
var kopf: Dictionary; var teile := {}; var roh: Array[PackedByteArray] = []; var bilder := {}; var vorrat := {}; var fertig := {}; var fell: ArrayMesh; var haare := {}; var nah := false; var name_: String
static func lade(n: String) -> Form:
	if auftrag.has(n): WorkerThreadPool.wait_for_task_completion(auftrag[n][0]); lager[n] = auftrag[n][1]; auftrag.erase(n)
	if not lager.has(n): var f := Form.new(); f._lies(n); lager[n] = f
	return lager[n]
static func waerme_vor(namen: Array) -> void: # Dateien lesen und Bilder entpacken, waehrend das Spiel schon laeuft
	for n: String in namen:
		if lager.has(n) or auftrag.has(n) or not FileAccess.file_exists("res://data/form/%s.bin" % n): continue
		var f := Form.new(); auftrag[n] = [WorkerThreadPool.add_task(f._vor.bind(n)), f]
static func fertige() -> void: # erledigte Auftraege einsammeln
	for n: String in auftrag.keys(): if WorkerThreadPool.is_task_completed(auftrag[n][0]): lade(n)
func _vor(n: String) -> void:
	_lies(n); for k: String in teile: if k.begins_with("n1") and (k == "n1" + n or k == "n1rel"): vorrat[k] = _auspacken(k)
func _lies(n: String) -> void: name_ = n; kopf = _datei("res://data/form/%s.bin" % n)
func _datei(p: String) -> Dictionary: # Datei: Laenge, JSON-Kopf, Rohdaten
	var r := FileAccess.get_file_as_bytes(p); var o := 4 + r.decode_u32(0); var j: Dictionary = JSON.parse_string(r.slice(4, o).get_string_from_utf8())
	for k: String in j.teile: teile[k] = [roh.size(), o + int(j.teile[k][0]), int(j.teile[k][1])]
	roh.append(r); return j
func _hol() -> void:
	if nah: return
	nah = true; var p := "res://data/form/%s_nah.bin" % name_; if kopf.get("mensch", false) and FileAccess.file_exists(p): _datei(p) # feinste Stufe liegt in einer eigenen Datei
func stufe(n: int) -> int: # beste vorhandene Stufe ab n
	if n == 0: _hol()
	return n if hat("n%dv" % n) else n + 1
func netz(n: int) -> ArrayMesh:
	if not fertig.has(n): fertig[n] = _netz("n%d" % n)
	return fertig[n]
func teil(k: String) -> PackedByteArray: var t: Array = teile[k]; return roh[t[0]].slice(t[1], t[1] + t[2])
func hat(k: String) -> bool: return teile.has(k)
func _auspacken(k: String) -> Image: var im := Image.new(); im.load_webp_from_buffer(teil(k)); im.generate_mipmaps(); return im
func bild(k: String) -> Texture2D:
	if not bilder.has(k): bilder[k] = ImageTexture.create_from_image(vorrat[k] if vorrat.has(k) else _auspacken(k)); vorrat.erase(k)
	return bilder[k]
func _felder(p: String) -> Array:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = teil(p + "v").to_vector3_array(); a[Mesh.ARRAY_NORMAL] = teil(p + "n").to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = teil(p + "uv").to_vector2_array()
	a[Mesh.ARRAY_INDEX] = teil(p + "t").to_int32_array()
	if hat(p + "k"): a[Mesh.ARRAY_BONES] = PackedInt32Array(Array(teil(p + "k"))); a[Mesh.ARRAY_WEIGHTS] = teil(p + "w").to_float32_array()
	return a
func haar(st: int) -> ArrayMesh: # Haarstreifen der Stufe, Laengsrichtung steht in der Tangente
	if not hat("n%dhv" % st): return null
	if not haare.has(st):
		var p := "n%dh" % st; var a := _felder(p); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var U: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]; var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var T := PackedFloat32Array(); T.resize(V.size() * 4)
		for i in range(0, I.size(), 3):
			var d := V[I[i + 2]] - V[I[i]] if U[I[i + 2]].y > U[I[i]].y else V[I[i]] - V[I[i + 2]]; d = d.normalized()
			for j in 3: var q := I[i + j] * 4; T[q] = d.x; T[q + 1] = d.y; T[q + 2] = d.z; T[q + 3] = 1
		a[Mesh.ARRAY_TANGENT] = T; a[Mesh.ARRAY_CUSTOM0] = teil(p + "z").to_float32_array(); var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); haare[st] = m
	return haare[st]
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
