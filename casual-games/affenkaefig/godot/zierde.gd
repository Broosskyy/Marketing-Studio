class_name Zierde
# Plastische Teile an den Haeusern einer Kachel: Dachrinne und Fallrohr an jeder Traufe, Fensterbaenke und Klapplaeden an den Fenstern
static var rinne: ArrayMesh; static var rohr: CylinderMesh; static var fenster: ArrayMesh; static var zink: ShaderMaterial; static var holz: ShaderMaterial
static func _vorrat() -> void:
	if rinne: return
	var P := PackedVector3Array(); var N := PackedVector3Array(); var n := 7 # halbe Rinne, innen und aussen, laengs z von -0,5 bis 0,5
	for s in 2:
		var r := 0.075 - s * 0.012
		for i in n:
			var a := PI + PI * i / n; var b := PI + PI * (i + 1) / n; var u := Vector3(cos(a), sin(a), 0); var v := Vector3(cos(b), sin(b), 0); var f := 1.0 if s == 0 else -1.0; var z := Vector3(0, 0, 0.5)
			for q: Array in [[u, -z], [v, z], [v, -z], [u, -z], [u, z], [v, z]] if s == 0 else [[u, -z], [v, -z], [v, z], [u, -z], [v, z], [u, z]]: P.append(q[0] * r + q[1]); N.append(q[0] * f)
	for x: float in [-0.075, 0.063]: for q: Vector2 in [Vector2(0, -0.5), Vector2(1, 0.5), Vector2(1, -0.5), Vector2(0, -0.5), Vector2(0, 0.5), Vector2(1, 0.5)]: P.append(Vector3(x + q.x * 0.012, 0.0, q.y)); N.append(Vector3.UP)
	rinne = _netz(P, N, PackedVector2Array()); rohr = CylinderMesh.new(); rohr.top_radius = 0.045; rohr.bottom_radius = 0.045; rohr.height = 1; rohr.radial_segments = 8; rohr.rings = 0; rohr.cap_top = false; rohr.cap_bottom = false
	P = PackedVector3Array(); N = PackedVector3Array(); var U := PackedVector2Array() # Fenstersatz: 0 Bank, 1 linker, 2 rechter Laden; Ort je Teil von -0,5 bis 0,5
	for t in 3: for d in 5: # ohne Rueckseite
		var w: Vector3 = [Vector3.BACK, Vector3.UP, Vector3.DOWN, Vector3.LEFT, Vector3.RIGHT][d]; var u := Vector3.RIGHT if d < 3 else Vector3.UP; var v := u.cross(w)
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]: P.append((w + u * q.x + v * q.y) * 0.5); N.append(w); U.append(Vector2(t, d))
	fenster = _netz(P, N, U); zink = ShaderMaterial.new(); zink.shader = load("res://shaders/zink.gdshader"); holz = ShaderMaterial.new(); holz.shader = load("res://shaders/fenster.gdshader")
static func _netz(P: PackedVector3Array, N: PackedVector3Array, U: PackedVector2Array) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N
	if U.size(): a[Mesh.ARRAY_TEX_UV] = U
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
static var ur := Vector3.ZERO
static func bau(netz: Mesh, ursprung: Vector3, stark: bool, weit: float) -> Node3D: # netz: Haeuser der Kachel; Ergebnis im Kachelursprung
	_vorrat(); ur = ursprung; var g := Node3D.new(); g.position = ursprung; var fe := {}
	for f: int in netz.get_surface_count():
		var a := netz.surface_get_arrays(f); var V: PackedVector3Array = a[0]; var N: PackedVector3Array = a[1]; var A: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]; var E: PackedByteArray = a[Mesh.ARRAY_CUSTOM1]; var i := 0; var da := {}
		while i < V.size():
			var kd := A.decode_half(i * 8 + 4)
			if kd > 80 and kd < 90 and N[i].y > 0.25 and i + 3 < V.size() and N[i + 3].y > 0.25: # Dachueberstand: innen, aussen, innen, aussen
				var p := V[i + 1]; var q := V[i + 3]; var l := p.distance_to(q)
				if l > 1.2 and absf(p.y - q.y) < 0.12 and V[i].y - p.y > 0.05 and A.decode_half(i * 8 + 28) > 80: _rinne(fe, p, q, N[i], l)
				i += 4; continue
			if stark and kd < 9 and int(kd) not in [4, 6, 7]: _wand(fe, da, V[i], N[i], kd, A.decode_half(i * 8), A.decode_half(i * 8 + 2), A.decode_half(i * 8 + 6), Vector3(E.decode_half(i * 8), E.decode_half(i * 8 + 2), E.decode_half(i * 8 + 4)))
			i += 1
	for k: Vector2i in fe:
		var L: Dictionary = fe[k]
		for t: Array in [[L.r, rinne, zink], [L.f, rohr, zink], [L.w, fenster, holz]]:
			if t[0].is_empty(): continue
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = t[1]; var o := MultiMeshInstance3D.new()
			if t[1] == fenster:
				mm.use_colors = true; mm.use_custom_data = true; mm.instance_count = t[0].size(); for i in t[0].size(): var w: Array = t[0][i]; mm.set_instance_transform(i, w[0]); mm.set_instance_custom_data(i, w[1]); mm.set_instance_color(i, w[2])
			else: mm.instance_count = t[0].size(); for i in t[0].size(): mm.set_instance_transform(i, t[0][i])
			o.multimesh = mm; o.material_override = t[2]; o.visibility_range_end = weit; if t[1] != rinne: o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if t[1] == fenster else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.add_child(o)
	return g
static func _feld(fe: Dictionary, p: Vector3) -> Dictionary:
	var k := Vector2i((Vector2(p.x, p.z) / 64).floor()); if not fe.has(k): fe[k] = {r = [], f = [], w = []}
	return fe[k]
static func _rinne(fe: Dictionary, p: Vector3, q: Vector3, n: Vector3, l: float) -> void:
	var aus := Vector3(n.x, 0, n.z).normalized(); var m := (p + q) / 2 + aus * 0.06 - Vector3(0, 0.02, 0); var z := (q - p) / l; var x := Vector3.UP.cross(z).normalized(); _feld(fe, m).r.append(Transform3D(Basis(x, z.cross(x), z * (l + 0.1)), m))
	if l < 3.5: return
	var o := p + z * 0.35 - aus * 0.02; var u := o - aus * 0.27; _feld(fe, m).f.append(_zwischen(o - Vector3(0, 0.08, 0), u - Vector3(0, 0.42, 0))); _feld(fe, m).f.append(_zwischen(u - Vector3(0, 0.40, 0), Vector3(u.x, Geo.ground(ur.x + u.x, ur.z + u.z) - 0.1, u.z)))
static func _zwischen(a: Vector3, b: Vector3) -> Transform3D:
	var y := a - b; var x := y.cross(Vector3.UP).normalized() if Vector2(y.x, y.z).length() > 0.01 else Vector3.RIGHT; return Transform3D(Basis(x, y, x.cross(y).normalized()), (a + b) / 2)
static func _wand(fe: Dictionary, da: Dictionary, v: Vector3, n: Vector3, kd: float, px: float, py: float, sd: float, ext: Vector3) -> void:
	if ext.x < 2.4 or ext.z < 1.6: return
	var t := Vector3(-n.z, 0, n.x).normalized(); var o := v - t * px - Vector3(0, py, 0); var s := Vector3i((o * 10).round()); if da.has(s) or da.has(s + Vector3i(1, 0, 0)) or da.has(s + Vector3i(0, 0, 1)) or da.has(s - Vector3i(1, 0, 0)) or da.has(s - Vector3i(0, 0, 1)): return
	da[s] = true; var nx := maxi(1, int(ext.z / 2.75)); var w := ext.z / nx; var ba := Basis(t, Vector3.UP, t.cross(Vector3.UP)); if ba.z.dot(n) < 0: ba.z = -ba.z
	for fl in mini(9, int((ext.x + 0.35) / 2.85)): if fl * 2.85 + 2.45 <= ext.x: for cx in nx: var p := o + t * ((cx + 0.5) * w - ext.z / 2) + Vector3(0, fl * 2.85 + 0.15, 0); _feld(fe, p).w.append([Transform3D(ba, p), Color(cx, fl, kd, sd), Color(ext.x, ext.y, ext.z, 1)])
