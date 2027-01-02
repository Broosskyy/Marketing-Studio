class_name Quader
# Sammelt viele Kaesten, Rohre und Platten in ein einziges Netz (ein Zeichenaufruf)
var V := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var U := PackedVector2Array(); var Z := PackedVector2Array(); var I := PackedInt32Array(); var T := Transform3D()
static var mat: ShaderMaterial
# art: 0 glatt, 1 Wellblech, 2 Beton, 3 Holz, 4 Streifen gelb-schwarz, 5 Gitter; licht < 0 pulsiert im Takt
func kiste(gr: Vector3, p: Vector3, f: String, rauh := 0.6, licht := 0.0, art := 0, dreh := Basis()) -> Quader: return flaeche_kiste(gr, Transform3D(dreh, p), Color(f), rauh, licht, art)
func flaeche_kiste(gr: Vector3, t: Transform3D, c: Color, rauh: float, licht: float, art: int) -> Quader:
	var h := gr / 2; var X := T * t; c.a = art / 8.0
	for a: Array in [[Vector3.RIGHT, Vector3.BACK, Vector3.UP, h.x, h.z, h.y], [Vector3.LEFT, Vector3.FORWARD, Vector3.UP, h.x, h.z, h.y], [Vector3.UP, Vector3.RIGHT, Vector3.BACK, h.y, h.x, h.z], [Vector3.DOWN, Vector3.RIGHT, Vector3.FORWARD, h.y, h.x, h.z], [Vector3.BACK, Vector3.LEFT, Vector3.UP, h.z, h.x, h.y], [Vector3.FORWARD, Vector3.RIGHT, Vector3.UP, h.z, h.x, h.y]]:
		var o := V.size(); var n: Vector3 = (X.basis * (a[0] as Vector3)).normalized()
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: V.append(X * (a[0] * a[3] + a[1] * a[4] * q.x + a[2] * a[5] * q.y)); N.append(n); C.append(c); U.append(Vector2(a[4] * q.x, a[5] * q.y)); Z.append(Vector2(rauh, licht))
		I.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
	return self
func stab(a: Vector3, b: Vector3, d: float, f: String, rauh := 0.4, licht := 0.0) -> Quader:
	var r := b - a; var l := r.length(); var z := r / maxf(l, 0.001); var x := (Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).cross(z).normalized(); return flaeche_kiste(Vector3(d, d, l), Transform3D(Basis(x, z.cross(x), z), (a + b) / 2), Color(f), rauh, licht, 0)
func rohr(a: Vector3, b: Vector3, r0: float, r1: float, f: String, rauh := 0.4, n := 12, licht := 0.0, deckel := true) -> Quader:
	var c := Color(f); c.a = 0; var z := (b - a).normalized(); var x := (Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).cross(z).normalized(); var y := z.cross(x); var o := V.size()
	for i in n + 1: var w := i * TAU / n; var q := x * cos(w) + y * sin(w); for e in 2: V.append(T * ((b if e else a) + q * (r1 if e else r0))); N.append((T.basis * q).normalized()); C.append(c); U.append(Vector2(w * r0, e)); Z.append(Vector2(rauh, licht))
	for i in n: var k := o + i * 2; I.append_array([k, k + 1, k + 2, k + 2, k + 1, k + 3])
	if deckel:
		for e in 2:
			var m := V.size(); var s := z if e else -z
			for i in n: var w := i * TAU / n; V.append(T * ((b if e else a) + (x * cos(w) + y * sin(w)) * (r1 if e else r0))); N.append((T.basis * s).normalized()); C.append(c); U.append(Vector2.ZERO); Z.append(Vector2(rauh, licht))
			for i in range(1, n - 1): I.append_array([m, m + i + 1, m + i] if e else [m, m + i, m + i + 1])
	return self
# Glatte Huelle laengs z aus Ringen [z, y, halbe Breite, halbe Hoehe]; farbe: Name oder Callable(Winkel, z) -> Color
func huelle(st: Array, farbe: Variant, rauh := 0.3, ex := 2.3, n := 22) -> Quader:
	var o := V.size(); var m := st.size()
	for j in m:
		var s: Array = st[j]; var a: Array = st[maxi(0, j - 1)]; var b: Array = st[mini(m - 1, j + 1)]; var dz: float = maxf(0.001, b[0] - a[0])
		for i in n + 1:
			var w := i * TAU / n; var c := cos(w); var q := sin(w); var x := signf(c) * pow(absf(c), 2 / ex); var y := signf(q) * pow(absf(q), 2 / ex)
			var nx := signf(c) * pow(absf(c), 2 - 2 / ex) / maxf(0.02, s[2]); var ny := signf(q) * pow(absf(q), 2 - 2 / ex) / maxf(0.02, s[3]); var l := sqrt(nx * nx + ny * ny); var nz: float = -((b[2] - a[2]) * absf(x) * absf(nx / l) + (b[3] - a[3]) * absf(y) * absf(ny / l) + (b[1] - a[1]) * ny / l) / dz
			var f: Color = Color(farbe) if farbe is String else farbe.call(w, s[0]); var glas := f.a < 0.5; f.a = 0; V.append(T * Vector3(x * s[2], s[1] + y * s[3], s[0])); N.append((T.basis * Vector3(nx / l, ny / l, nz)).normalized()); C.append(f); U.append(Vector2(w, s[0])); Z.append(Vector2(0.04 if glas else rauh, 0))
	for j in m - 1:
		for i in n:
			var k := o + j * (n + 1) + i; I.append_array([k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2])
	return self
func hecke(l: float, h: float, br: float, f: String, saat: int, locker: bool) -> Quader: # laengs z, Fuss bei y = 0
	var b := maxf(0.16, br / 2); var r := minf(0.16, b * 0.6); var R := [Vector2(-b * 0.92, -0.3), Vector2(-b, h * 0.45), Vector2(-b * 0.97, h - r), Vector2(-b + r, h), Vector2(b - r, h), Vector2(b * 0.97, h - r), Vector2(b, h * 0.45), Vector2(b * 0.92, -0.3)]; var n := maxi(2, roundi(l / 0.7)); var m := R.size(); var c := Color(f); c.a = 7 / 8.0
	for lage in 2 if locker else 1:
		var o := V.size(); var auf := 0.07 * lage
		for j in n + 3:
			var e: int = clampi(j - 1, 0, n); var kappe := j == 0 or j == n + 2; var z: float = (e / float(n) - 0.5) * (l + auf * 2)
			for i in m:
				var k: float = sin(e * 2.3 + i * 1.7 + saat) * 0.5 + sin(e * 5.1 - i * 2.9 + saat * 0.7) * 0.5; var q: Vector2 = R[i]; var a := Vector2(q.x / b, (q.y / h - 0.5) * 1.2).normalized(); if i in [0, 7]: a = Vector2(signf(q.x), 0)
				var p := q + a * (auf + k * 0.05); if kappe: p = Vector2(0, lerpf(h * 0.5, p.y, 0.9))
				var N0 := Vector3(a.x, a.y, 0); if e == 0 or e == n: N0 = Vector3(a.x * 0.6, a.y * 0.6, 1.0 if e else -1.0)
				V.append(T * Vector3(p.x, p.y, z + (0.05 * (1 if e else -1) if kappe else 0.0))); N.append((T.basis * N0).normalized()); C.append(c); U.append(Vector2(z, p.y)); Z.append(Vector2(1.0 if lage else 0.95, 0))
		for j in n + 2: for i in m - 1: var k := o + j * m + i; I.append_array([k, k + 1, k + m, k + 1, k + m + 1, k + m])
	return self
static var ico: Array
func brocken(p: Vector3, gr: Vector3, dreh: Basis, f: String, Z: RandomNumberGenerator) -> Quader: # Felsbrocken: einmal geteilter Zwanzigflaechner, verbeult, kantig
	if ico.is_empty():
		var g := (1 + sqrt(5.0)) / 2; var K := [Vector3(-1, g, 0), Vector3(1, g, 0), Vector3(-1, -g, 0), Vector3(1, -g, 0), Vector3(0, -1, g), Vector3(0, 1, g), Vector3(0, -1, -g), Vector3(0, 1, -g), Vector3(g, 0, -1), Vector3(g, 0, 1), Vector3(-g, 0, -1), Vector3(-g, 0, 1)].map(func(v: Vector3) -> Vector3: return v.normalized())
		for d: Array in [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]:
			var a: Vector3 = K[d[0]]; var b: Vector3 = K[d[1]]; var c: Vector3 = K[d[2]]; var ab := (a + b).normalized(); var bc := (b + c).normalized(); var ca := (c + a).normalized(); ico.append_array([a, ab, ca, ab, b, bc, ca, bc, c, ab, bc, ca])
	var o := Vector3(Z.randf(), Z.randf(), Z.randf()) * 40; var X := T * Transform3D(dreh * Basis.from_scale(gr), p); var c := Color(f); c.a = 1.0; var P: Array[Vector3] = []
	for v: Vector3 in ico: P.append(X * (v * (1 + 0.2 * sin(v.x * 3.1 + o.x) + 0.17 * sin(v.y * 4.3 + o.y) + 0.14 * sin(v.z * 5.7 + v.x * 2 + o.z))))
	for i in range(0, P.size(), 3):
		var n := (P[i + 2] - P[i]).cross(P[i + 1] - P[i]).normalized(); var k := V.size(); if n.dot(X.basis * (ico[i] + ico[i + 1] + ico[i + 2])) < 0: n = -n
		var h := c.lightened(0.08 * sin(i * 1.7 + o.x) + 0.08); h.a = 1.0
		for j in 3: V.append(P[i + j]); N.append(n); C.append(h); U.append(Vector2.ZERO); self.Z.append(Vector2(0.92, 0))
		if (P[i + 1] - P[i]).cross(P[i + 2] - P[i]).dot(n) > 0: I.append_array([k, k + 2, k + 1])
		else: I.append_array([k, k + 1, k + 2])
	return self
func platte(P: Array, d: float, f: String, rauh := 0.4) -> Quader: # duenne Flaeche aus vier Ecken, etwa ein Fluegel
	var n := ((P[1] - P[0]) as Vector3).cross(P[3] - P[0]).normalized() * d / 2; var c := Color(f); c.a = 0
	for e: Array in [[P[0] + n, P[1] + n, P[2] + n, P[3] + n], [P[3] - n, P[2] - n, P[1] - n, P[0] - n], [P[1] + n, P[0] + n, P[0] - n, P[1] - n], [P[2] + n, P[1] + n, P[1] - n, P[2] - n], [P[3] + n, P[2] + n, P[2] - n, P[3] - n], [P[0] + n, P[3] + n, P[3] - n, P[0] - n]]:
		var o := V.size(); var no: Vector3 = -((e[1] - e[0]) as Vector3).cross(e[2] - e[0]).normalized()
		if no.dot((e[0] + e[1] + e[2] + e[3]) / 4 - (P[0] + P[1] + P[2] + P[3]) / 4) < 0: no = -no
		for q: Vector3 in e: V.append(T * q); N.append((T.basis * no).normalized()); C.append(c); U.append(Vector2(q.x, q.z)); Z.append(Vector2(rauh, 0))
		var vorn: bool = ((e[1] - e[0]) as Vector3).cross(e[2] - e[0]).dot(no) < 0
		I.append_array([o, o + 1, o + 2, o, o + 2, o + 3] if vorn else [o, o + 2, o + 1, o, o + 3, o + 2])
	return self
func traverse(a: Vector3, b: Vector3, d := 0.45, f := "9aa0a6") -> Quader: # Dreigurt-Traverse wie im Buehnenbau
	var r := b - a; var l := r.length(); var z := r / l; var x := (Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).cross(z).normalized(); var y := z.cross(x); var E := [x * d / 2 + y * d / 2, -x * d / 2 + y * d / 2, x * d / 2 - y * d / 2, -x * d / 2 - y * d / 2]; for e: Vector3 in E: stab(a + e, b + e, 0.06, f, 0.35)
	var n := maxi(1, roundi(l / (d * 1.6)))
	for i in n: var p := a + z * l * i / n; var q := a + z * l * (i + 1) / n; stab(p + E[0], q + E[1], 0.035, f); stab(p + E[2], q + E[3], 0.035, f); stab(p + E[0], q + E[2], 0.035, f); stab(p + E[1], q + E[3], 0.035, f)
	return self
func netz() -> ArrayMesh: var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = Z; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func bau(weit := 0.0, schatten := true) -> MeshInstance3D:
	if not mat: mat = ShaderMaterial.new(); mat.shader = load("res://shaders/quader.gdshader"); mat.set_shader_parameter("farbe", Bau.farbe); mat.set_shader_parameter("relief", Bau.relief); mat.set_shader_parameter("hoehe", Bau.hoehe)
	var o := MeshInstance3D.new(); o.mesh = netz(); o.material_override = mat; o.visibility_range_end = weit; if not schatten: o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return o

static func sammle(ziel: Node3D, ausser: Array = []) -> void: # feste Einzelkaesten von Karosse._kiste zu einem Netz verschmelzen
	var q := Quader.new(); var weg: Array[Node] = []; _suche(ziel, Transform3D(), q, weg, ausser)
	for n in weg: n.get_parent().remove_child(n); n.free()
	if q.V.size(): ziel.add_child(q.bau())
static func _suche(n: Node3D, T0: Transform3D, q: Quader, weg: Array[Node], ausser: Array) -> void:
	for k in n.get_children():
		if not k is Node3D or k.get_script() or k in ausser: continue
		var t: Transform3D = T0 * k.transform
		if k is MeshInstance3D and k.mesh is BoxMesh and k.material_override is StandardMaterial3D and k.get_child_count() == 0: var m: StandardMaterial3D = k.material_override; q.flaeche_kiste(k.mesh.size, t, m.albedo_color, m.roughness, m.emission_energy_multiplier if m.emission_enabled else 0.0, 0); weg.append(k)
		else: _suche(k, t, q, weg, ausser)
