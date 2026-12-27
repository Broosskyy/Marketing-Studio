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
func traverse(a: Vector3, b: Vector3, d := 0.45, f := "9aa0a6") -> Quader: # Dreigurt-Traverse wie im Buehnenbau
	var r := b - a; var l := r.length(); var z := r / l; var x := (Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).cross(z).normalized(); var y := z.cross(x); var E := [x * d / 2 + y * d / 2, -x * d / 2 + y * d / 2, x * d / 2 - y * d / 2, -x * d / 2 - y * d / 2]; for e: Vector3 in E: stab(a + e, b + e, 0.06, f, 0.35)
	var n := maxi(1, roundi(l / (d * 1.6)))
	for i in n: var p := a + z * l * i / n; var q := a + z * l * (i + 1) / n; stab(p + E[0], q + E[1], 0.035, f); stab(p + E[2], q + E[3], 0.035, f); stab(p + E[0], q + E[2], 0.035, f); stab(p + E[1], q + E[3], 0.035, f)
	return self
func netz() -> ArrayMesh: var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = Z; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func bau(weit := 0.0, schatten := true) -> MeshInstance3D:
	if not mat: mat = ShaderMaterial.new(); mat.shader = load("res://shaders/quader.gdshader"); mat.set_shader_parameter("farbe", Bau.farbe); mat.set_shader_parameter("relief", Bau.relief)
	var o := MeshInstance3D.new(); o.mesh = netz(); o.material_override = mat; o.visibility_range_end = weit; if not schatten: o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return o
