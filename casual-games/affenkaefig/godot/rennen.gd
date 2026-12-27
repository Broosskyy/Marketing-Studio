class_name Rennen extends Node3D
# Kartbahn in Hangar 9, Kartbahn draussen auf dem Vorfeld und der Driftplatz der TEA Mendig
const HALLE := 7; const DREH := 0.2548; const PLATZ := Vector2(92, 158); const DRIFT := Vector2(147, 193); const DH := Vector2(80, 18.5); const RING := Vector2(56, 0)
const ART := {
	"halle": {n = "Kartbahn Hangar 9", b = 5.2, v = 16.7, runden = 3, luecke = [-16.0, -3.0], P = [[-28, 9.5], [-10, 9.5], [10, 9.5], [28, 9.5], [37, 4], [37.4, -6], [35, -14.5], [27.5, -14.5], [25.5, -5], [22.4, 0.4], [17.6, 0.4], [14.5, -5], [12.5, -14.5], [5, -16], [3, -7], [-0.4, 0], [-5.4, 0], [-9, -6], [-10.5, -15], [-18, -15.5], [-19.5, -5], [-22.4, 0.4], [-26, -0.6], [-28.4, -6], [-30, -14.5], [-36.5, -13.5], [-37.5, -4], [-36, 5]]},
	"platz": {n = "Kartbahn Vorfeld", b = 7.0, v = 23.0, runden = 2, luecke = [-24.0, -8.0], P = [[-52, 12], [-26, 12], [0, 12], [26, 12], [46, 12], [59, 7], [60, -4], [48, -8], [32, -3], [16, 1], [4, -5], [8, -15], [24, -17], [42, -17.2], [52, -21.5], [52, -29], [44, -31.5], [24, -30], [0, -29], [-16, -25], [-20, -12], [-26, -1], [-38, 0], [-43, -10], [-42, -24], [-54, -29], [-65, -20], [-67, -4], [-64, 8]]}}
class Strecke:
	var id := ""; var T := Transform3D(); var b := 5.0; var p := PackedVector2Array(); var q := PackedVector2Array(); var k := PackedFloat32Array(); var y := PackedFloat32Array(); var v := PackedFloat32Array(); var n := 0; var gitter := {}; var auf := Vector2i.ZERO
	func _init(i: String, t: Transform3D) -> void:
		id = i; T = t; var A: Dictionary = ART[id]; b = A.b; var P: Array = A.P; var roh := PackedVector2Array()
		for j in P.size():
			var a := _v(P[j - 1]); var c := _v(P[j]); var d := _v(P[(j + 1) % P.size()]); var e := _v(P[(j + 2) % P.size()])
			for m in 24: var u := m / 24.0; roh.append(0.5 * (2 * c + (d - a) * u + (2 * a - 5 * c + 4 * d - e) * u * u + (3 * c - a - 3 * d + e) * u * u * u))
		var L := 0.0; for j in roh.size(): L += roh[j].distance_to(roh[(j + 1) % roh.size()])
		n = int(L); var h := L / n; var weg := 0.0; var o := PackedVector2Array(); var j := 0; var s := 0.0
		while o.size() < n:
			var c := roh[j % roh.size()]; var d := roh[(j + 1) % roh.size()]; var l := c.distance_to(d)
			while weg <= s + l and o.size() < n: o.append(c.lerp(d, (weg - s) / maxf(l, 0.001))); weg += h
			s += l; j += 1
		var null_i := 0; for m in n: if o[m].distance_to(Vector2(6, P[0][1])) < o[null_i].distance_to(Vector2(6, P[0][1])): null_i = m
		for m in n: var c := o[(m + null_i) % n]; var w := T * Vector3(c.x, 0, c.y); p.append(Vector2(w.x, w.z)); if c.y > P[0][1] - 1 and c.x > A.luecke[0] and c.x < A.luecke[1]: auf = Vector2i(m, m) if auf == Vector2i.ZERO else Vector2i(mini(auf.x, m), maxi(auf.y, m))
		for m in n: var r := (p[(m + 1) % n] - p[m - 1]).normalized(); q.append(Vector2(-r.y, r.x)); y.append((T.origin.y + 0.07) if id == "halle" else Geo.ground(p[m].x, p[m].y) + 0.08)
		for m in n: k.append(q[(m + 2) % n].angle_to(q[m - 2]) / 4.0 * -1.0)
		for m in n: v.append(minf(A.v, sqrt(9.5 / maxf(0.012, absf((k[m] + k[m - 1] + k[(m + 1) % n]) / 3)))))
		for r in 2: for m in range(n - 1, -1, -1): v[m] = minf(v[m], sqrt(v[(m + 1) % n] ** 2 + 2 * 7.5))
		for m in n:
			for i1 in range(-2, 3):
				for j1 in range(-2, 3): var z := Vector2i(floori(p[m].x / 3) + i1, floori(p[m].y / 3) + j1); gitter[z] = gitter.get(z, PackedInt32Array()) + PackedInt32Array([m])
	static func _v(a: Array) -> Vector2: return Vector2(a[0], a[1])
	func fahrt(m: int) -> Vector2: return Vector2(q[m].y, -q[m].x)
	func nah(P: Vector2) -> int:
		var z := Vector2i(floori(P.x / 3), floori(P.y / 3)); if not gitter.has(z): return -1
		var b1 := -1; var d1 := 1e9
		for m: int in gitter[z]: var d := P.distance_squared_to(p[m]); if d < d1: d1 = d; b1 = m
		return b1
	func eng(P: Vector2) -> bool: var m := nah(P); return m >= 0 and P.distance_to(p[m]) < b / 2 + 0.6 # Innenkurve, da waere die Bande auf der Fahrbahn
	func folge(P: Vector2, i: int) -> int: # naechster Punkt in der Naehe des letzten
		var b1 := i; var d1 := 1e9
		for m in range(-5, 9): var j := posmod(i + m, n); var d := P.distance_squared_to(p[j]); if d < d1: d1 = d; b1 = j
		return b1
	func schiebe(e: Vector3, r: float, hoehe := 0.0) -> Vector3: # Banden links und rechts, mit Luecke zur Boxengasse
		if hoehe > 0.6: return e
		var P := Vector2(e.x, e.y); var m := nah(P); if m < 0: return e
		var s := (P - p[m]).dot(q[m]); var a := absf(s); var G := b / 2 + 0.8; if absf(a - G) >= r + 0.2: return e
		if s * seite() > 0 and m >= auf.x and m <= auf.y: return e
		var neu := G - 0.2 - r if a < G else G + 0.2 + r; var N := q[m] * signf(s); P += N * (neu - a); Geo.n = -N if a < G else N; return Vector3(P.x, P.y, maxf(e.z, absf(neu - a)))
	func stoss(x: float, z: float, r: float, h: float) -> Vector3: return schiebe(Vector3(x, z, 0), r, h)
	func seite() -> float: return signf(q[auf.x].dot(Vector2(T.basis.z.x, T.basis.z.z))) # auf welcher Seite die Boxengasse liegt
	func start(j: int) -> Array: var m := posmod(-5 - j * 3, n); var o := p[m] + q[m] * (b * 0.22 * (1 if j % 2 else -1)); var f := fahrt(m); return [o.x, o.y, atan2(f.x, f.y), m]
var s: Node; var S := {}; var best := {}; var wagen := {}; var gegner: Array[Dictionary] = []; var ich := {}; var art := ""; var phase := 0; var zeit := 0.0; var platz := 0; var frei := {}; var ampel := 4; var fertig := 0
var kegel: MultiMeshInstance3D; var K: Array[Dictionary] = []; var punkte := 0; var lauf := 0.0; var kette := 0; var kz := 0.0; var ruh := 0.0; var show_a: Auto; var show_w := 0.0; var gummi := Qualm.new(); var tafeln := {}; var zuschauer: Array[Affe] = []; var in_zone := false
static func form(o: Vector2) -> Transform3D: return Transform3D(Basis(Vector3.UP, DREH), Vector3(o.x, Geo.ground(o.x, o.y), o.y))
static func ortd(o: Vector2, l: Vector2) -> Vector2: return o + l.rotated(-DREH)
func _init(spiel: Node) -> void:
	s = spiel; best = s.stand.get_value("s", "best", {}); S.halle = Strecke.new("halle", Hallen.rahmen(HALLE)); S.platz = Strecke.new("platz", form(PLATZ)); add_child(gummi)
	for id: String in S: _bahn(S[id])
	_halle(); _platz(); _driftplatz()
func _piste(a: Strecke) -> void:
	var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var R := [-a.b / 2 - 0.55, -a.b / 2, 0.0, a.b / 2, a.b / 2 + 0.55]
	for m in a.n + 1:
		var i := m % a.n
		for e: float in R: var o := a.p[i] + a.q[i] * e; V.append(Vector3(o.x, a.y[i] if a.id == "halle" else Geo.ground(o.x, o.y) + (0.1 if absf(e) <= a.b / 2 else 0.07), o.y)); N.append(Vector3.UP); U.append(Vector2(e, m)); C.append(Color(clampf(absf(a.k[i]) * 6, 0, 1), 0, 0))
		if m < a.n: for j in 4: var o := m * 5 + j; I.append_array([o, o + 5, o + 1, o + 1, o + 5, o + 6])
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = V; A[Mesh.ARRAY_NORMAL] = N; A[Mesh.ARRAY_TEX_UV] = U; A[Mesh.ARRAY_COLOR] = C; A[Mesh.ARRAY_INDEX] = I
	var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); var o := MeshInstance3D.new(); o.mesh = me; var ma := ShaderMaterial.new(); ma.shader = load("res://shaders/piste.gdshader"); ma.set_shader_parameter("b", a.b); o.material_override = ma; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.visibility_range_end = 700; add_child(o)
func _bahn(a: Strecke) -> void:
	_piste(a); var q := Quader.new(); var r := Quader.new(); var F := ["e8e8e4", "d0161e"] if a.id == "halle" else ["e8e8e4", "1f6fd0"]; var se := a.seite()
	for m in range(0, a.n, 2):
		for e: float in [-1.0, 1.0]:
			if e == se and m >= a.auf.x and m <= a.auf.y: continue
			var g := e * (a.b / 2 + 0.8); var m2 := (m + 2) % a.n; var o := a.p[m] + a.q[m] * g; var o2 := a.p[m2] + a.q[m2] * g; if a.eng(o) or a.eng(o2) or o.distance_to(o2) < 0.7: continue
			var y := a.y[m] - 0.05; var y2 := a.y[m2] - 0.05
			if absf(a.k[m]) > 0.05 and a.k[m] * e < 0: # Reifenstapel aussen in den Kurven
				var nr := maxi(1, roundi(o.distance_to(o2) / 0.74))
				for u in nr:
					var w := o.lerp(o2, u / float(nr)); var yy := lerpf(y, y2, u / float(nr)); var bunt := (m / 2 + u) % 3 == 0
					for t in 3: r.rohr(Vector3(w.x, yy + t * 0.2, w.y), Vector3(w.x, yy + 0.19 + t * 0.2, w.y), 0.36, 0.36, F[1] if bunt else "17171a", 0.85, 10, 0.0, t == 2)
			else:
				var A := Vector3(o.x, y, o.y); var Z := Vector3(o2.x, y2, o2.y); var L := A.distance_to(Z); var B := Basis.looking_at(Z - A, Vector3.UP); var f: String = F[(m / 2) % 2]
				q.kiste(Vector3(0.34, 0.5, L + 0.06), (A + Z) / 2 + Vector3(0, 0.27, 0), f, 0.45, 0, 0, B); q.kiste(Vector3(0.2, 0.1, L + 0.06), (A + Z) / 2 + Vector3(0, 0.57, 0), f, 0.45, 0, 0, B)
	add_child(q.bau(420, false)); add_child(r.bau(260, false))
	# Start-Ziel-Bogen mit Ampel
	var f0 := a.fahrt(0); var T := Transform3D(Basis(Vector3.UP, atan2(f0.x, f0.y)), Vector3(a.p[0].x, a.y[0], a.p[0].y)); var g := Quader.new(); g.T = T; var br := a.b / 2 + 1.4; var h := 4.2
	for e: float in [-1.0, 1.0]: g.traverse(Vector3(e * br, 0, 0), Vector3(e * br, h, 0), 0.4); Festival.block(T, e * br - 0.3, e * br + 0.3, -0.3, 0.3, h)
	g.traverse(Vector3(-br, h, 0), Vector3(br, h, 0), 0.4); g.kiste(Vector3(2.3, 0.6, 0.2), Vector3(0, h - 0.7, -0.35), "101013", 0.4); g.kiste(Vector3(br * 2, 0.7, 0.08), Vector3(0, h + 0.55, -0.1), "f4f4f0", 0.5)
	for i in 14: g.kiste(Vector3(br / 7, 0.35, 0.1), Vector3(-br + (i + 0.5) * br / 7, h + (0.72 if i % 2 else 0.37), -0.1), "101013", 0.5)
	add_child(g.bau(400)); var l := []; for i in 4: l.append([T * Vector3(-0.8 + i * 0.53, h - 0.7, -0.5), Color.BLACK, 0.0])
	var li := Bau.birnen(l, 0.55); add_child(li); var ta := Label3D.new(); ta.font = Bau.schrift; ta.font_size = 60; ta.pixel_size = 0.007; ta.outline_size = 14; ta.modulate = Bau.GELB; ta.double_sided = true; ta.transform = T * Transform3D(Basis(Vector3.UP, PI), Vector3(0, h + 1.45, 0)); add_child(ta); tafeln[a.id] = [ta, li]; _licht_an(a.id, 0)
func _licht_an(id: String, n: int) -> void: # 0 aus, 1 bis 3 rot, 4 gruen
	for i in 4: var c := Color(0.05, 0.05, 0.05) if n == 0 or n < 4 and i >= n else Color(0.3, 4, 0.5) if n == 4 else Color(5, 0.2, 0.1); tafeln[id][1].multimesh.set_instance_custom_data(i, Color(c.r, c.g, c.b, 0))
	tafeln[id][0].text = "BESTE RUNDE  " + (uhr(best[id]) if best.has(id) else "–")
static func uhr(t: float) -> String: return ("%d:%04.1f" % [int(t) / 60, fmod(t, 60)]).replace(".", ",")
func _tafeln(T: Transform3D, l: Array) -> void: # x, z, Drehung, Breite, Hoehe ueber Boden, Motiv
	var k: Marken = Marken.new(-1); for e: Array in l: var m: int = e[5]; k.tafel(T * Transform3D(Basis(Vector3.UP, e[2]), Vector3(e[0], e[4], e[1])), e[3], e[3] / (4.0 if m < 8 else 0.8), m, 0.45)
	add_child(k.fertig(500)); k.free()
func _halle() -> void: # Einrichtung: Neon, Werbung, Theke, Tribuene
	var h: Dictionary = Hallen.L[HALLE]; var T := Hallen.rahmen(HALLE); var q := Quader.new(); q.T = T; var b: float = h.breit - 0.9; var t: float = h.tief - 0.9; var F := ["ff2a50", "ffb80a", "30c8ff", "60ff80", "c050ff"]
	for i in 14: var x := -b + 3 + i * (b * 2 - 6) / 13.0; q.stab(Vector3(x - 2.4, 4.6 + sin(i * 1.7) * 0.7, -t), Vector3(x + 2.4, 4.6 + sin(i * 1.7 + 1.7) * 0.7, -t), 0.1, F[i % 5], 0.3, -4.5)
	for e: float in [-1.0, 1.0]: for i in 6: var z := -t + 3 + i * (t * 2 - 6) / 5; q.stab(Vector3(e * b, 4.4 + float(i % 2), z - 2.6), Vector3(e * b, 4.4 + float((i + 1) % 2), z + 2.6), 0.1, F[(i + 2) % 5], 0.3, -4.5)
	q.kiste(Vector3(7, 1.1, 0.9), Vector3(27, 0.55, 17), "1c1c22", 0.4); q.kiste(Vector3(7.2, 0.08, 1.1), Vector3(27, 1.12, 17), "c8a060", 0.4, 0, 3); q.kiste(Vector3(7, 0.12, 0.06), Vector3(27, 0.3, 16.5), "ffb80a", 0.4, 3); Festival.block(T, 23.4, 30.6, 16.4, 17.6, 1.2)
	for i in 5: q.rohr(Vector3(24.4 + i * 1.3, 0, 15.6), Vector3(24.4 + i * 1.3, 0.75, 15.6), 0.2, 0.2, "c01a22", 0.5)
	for r in 3: q.kiste(Vector3(9, 0.4 + r * 0.4, 0.9), Vector3(-29, 0.2 + r * 0.2, 14.6 + r * 0.9), "5a6068", 0.6, 0, 1) # kleine Tribuene
	for i in 6: q.rohr(Vector3(-19 + i * 0.5, 1.5, 19.4), Vector3(-19 + i * 0.5, 1.82, 19.4), 0.16, 0.16, F[i % 5], 0.2)
	add_child(q.bau(200)); _tafeln(T, [[-28, -t + 0.1, 0.0, 9.0, 2.6, Marken.TEA], [-9.5, -t + 0.1, 0.0, 9.0, 2.6, Marken.EVT], [9.5, -t + 0.1, 0.0, 9.0, 2.6, Marken.FESTIVAL], [28, -t + 0.1, 0.0, 9.0, 2.6, Marken.RHEIN], [b - 0.1, -7, -PI / 2, 9.0, 2.6, Marken.TEA2], [-b + 0.1, -7, PI / 2, 9.0, 2.6, Marken.DATUM], [b - 0.1, 9, -PI / 2, 2.4, 2.3, Marken.P_GAS], [-b + 0.1, 9, PI / 2, 2.4, 2.3, Marken.P_BAHN]])
	for i in 7: _fan(T * Vector3(-32.5 + i * 1.2, 0.45 + (i % 3) * 0.4, 14.6 + (i % 3) * 0.9), T.basis.get_euler().y + PI)
	for x: float in [-24, 0, 24]: var l := OmniLight3D.new(); l.omni_range = 26; l.light_energy = 1.1; l.light_color = Color(1, 0.95, 0.88); l.position = T * Vector3(x, 6.4, -2); l.distance_fade_enabled = true; l.distance_fade_begin = 90; add_child(l)
func _fan(p: Vector3, a: float) -> void: var o := Affe.new(Affe.jemand()); o.scale = Vector3.ONE * 0.8; o.position = p; o.rotation.y = a; add_child(o); zuschauer.append(o)
func _platz() -> void:
	var T := form(PLATZ); var q := Quader.new(); var l := []
	for e: Vector2 in [Vector2(-60, 17), Vector2(0, -36), Vector2(66, 14), Vector2(-4, 18.5)]: var w := T * Vector3(e.x, 0, e.y); w.y = Geo.ground(w.x, w.z); q.rohr(w, w + Vector3(0, 11, 0), 0.16, 0.1, "8a9096", 0.4, 10); q.kiste(Vector3(1.8, 0.5, 0.5), w + Vector3(0, 11, 0), "fff4dc", 0.3, 3.0, 0, Basis(Vector3.UP, DREH)); l.append([w + Vector3(0, 11, 0), Color("#fff0d0") * 1.2, 0.0]); Geo.koerper(Vector2(w.x, w.z), 11, w.y, [Vector2(w.x - 0.2, w.z - 0.2), Vector2(w.x + 0.2, w.z - 0.2), Vector2(w.x + 0.2, w.z + 0.2), Vector2(w.x - 0.2, w.z + 0.2)])
	add_child(Bau.birnen(l, 5.0)); q.T = T
	for i in 3: q.kiste(Vector3(12, 0.45 + i * 0.45, 0.9), Vector3(24, 0.2 + i * 0.22, 18.4 + i * 0.9), "7a828a", 0.6, 0, 1)
	Festival.block(T, 18, 30, 18, 20.7, 1.2); add_child(q.bau(420)); var sch := Bau.schild("KARTBAHN", 6.0, Color("#17367a")); sch.transform = T * Transform3D(Basis(), Vector3(-16, 3.4, 20)); add_child(sch); var st := Quader.new(); st.T = T
	for x: float in [-18.6, -13.4]: st.kiste(Vector3(0.16, 4.2, 0.16), Vector3(x, 2.1, 20), "5a6068", 0.5)
	add_child(st.bau(420)); _tafeln(T, [[-40, 17.4, 0.0, 7.0, 1.0, Marken.TEA], [38, 17.4, 0.0, 7.0, 1.0, Marken.RHEIN], [47, 17.4, 0.0, 7.0, 1.0, Marken.EVT], [-49, 17.4, 0.0, 7.0, 1.0, Marken.FESTIVAL], [30, -23, 0.0, 6.0, 0.9, Marken.TEA2], [4, 5.7, 0.0, 6.0, 0.9, Marken.DATUM]])
	for i in 8: _fan(T * Vector3(18.8 + i * 1.5, 0.5 + (i % 3) * 0.45, 18.4 + (i % 3) * 0.9), DREH + PI)
func _driftplatz() -> void:
	var T := form(DRIFT); var N := 8; var M := 36; var V := PackedVector3Array(); var No := PackedVector3Array(); var U := PackedVector2Array(); var I := PackedInt32Array() # bewaesserte Flaeche
	for i in M + 1: for j in N + 1: var l := Vector2(lerpf(-DH.x, DH.x, i / float(M)), lerpf(-DH.y, DH.y, j / float(N))); var w := ortd(DRIFT, l); V.append(Vector3(w.x, Geo.ground(w.x, w.y) + 0.06, w.y)); No.append(Vector3.UP); U.append(l)
	for i in M: for j in N: var o := i * (N + 1) + j; I.append_array([o, o + N + 1, o + 1, o + 1, o + N + 1, o + N + 2])
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = V; A[Mesh.ARRAY_NORMAL] = No; A[Mesh.ARRAY_TEX_UV] = U; A[Mesh.ARRAY_INDEX] = I; var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); var o := MeshInstance3D.new(); o.mesh = me; var ma := ShaderMaterial.new(); ma.shader = load("res://shaders/nass.gdshader"); ma.set_shader_parameter("h", DH); o.material_override = ma; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.visibility_range_end = 700; add_child(o)
	for i in 12: _kegel(Vector2(-50, 0) + Vector2.from_angle(i * TAU / 12) * 5)
	for i in 12: _kegel(Vector2(-14, 0) + Vector2.from_angle(i * TAU / 12) * 5)
	for i in 5: _kegel(Vector2(8 + i * 7.0, 4 if i % 2 else -4))
	for i in 20: _kegel(RING + Vector2.from_angle(i * TAU / 20) * 17.4)
	var q := Quader.new(); q.kiste(Vector3(0.42, 0.04, 0.42), Vector3(0, 0.02, 0), "e85a10", 0.6); q.rohr(Vector3(0, 0.03, 0), Vector3(0, 0.62, 0), 0.17, 0.035, "f06010", 0.5, 12); q.rohr(Vector3(0, 0.26, 0), Vector3(0, 0.42, 0), 0.117, 0.078, "f4f4f0", 0.4, 12, 0, false); var m := q.bau(); kegel = MultiMeshInstance3D.new(); kegel.multimesh = MultiMesh.new(); kegel.multimesh.transform_format = MultiMesh.TRANSFORM_3D; kegel.multimesh.mesh = m.mesh; kegel.material_override = m.material_override; kegel.multimesh.instance_count = K.size(); m.free(); kegel.visibility_range_end = 260; add_child(kegel); _aufstellen()
	var g := Quader.new(); g.T = T
	for x: float in [-1.0, 1.0]: g.traverse(Vector3(-DH.x - 3, 0, x * 7), Vector3(-DH.x - 3, 5.6, x * 7), 0.5); Festival.block(T, -DH.x - 3.4, -DH.x - 2.6, x * 7 - 0.4, x * 7 + 0.4, 5.6)
	g.traverse(Vector3(-DH.x - 3, 5.6, -7), Vector3(-DH.x - 3, 5.6, 7), 0.5); add_child(g.bau(500)); _tafeln(T, [[-DH.x - 3.3, 0, -PI / 2, 10.0, 4.2, Marken.TEA], [-30, DH.y + 1.4, 0.0, 7.0, 1.0, Marken.TEA2], [0, DH.y + 1.4, 0.0, 7.0, 1.0, Marken.TEA], [30, DH.y + 1.4, 0.0, 7.0, 1.0, Marken.EVT], [-15, DH.y + 1.4, 0.0, 7.0, 1.0, Marken.FESTIVAL], [15, DH.y + 1.4, 0.0, 7.0, 1.0, Marken.RHEIN2]])
	Festival.block(T, -34, 34, DH.y + 1.2, DH.y + 1.6, 1.4)
	var sch := Bau.schild("DRIFTPLATZ", 7.0, Color("#17171b")); sch.transform = T * Transform3D(Basis(Vector3.UP, -PI / 2), Vector3(-DH.x - 3, 6.7, 0)); add_child(sch); show_a = Auto.new("drift", 0.4); add_child(show_a)
	for i in 6: _fan(T * Vector3(-33 + i * 1.4, 0, DH.y + 3.2), DREH + PI)
func _kegel(l: Vector2) -> void: var w := ortd(DRIFT, l); K.append({h = w, x = w.x, z = w.y, y = 0.0, vx = 0.0, vy = 0.0, vz = 0.0, t = -1.0, d = 0.0})
func _aufstellen() -> void:
	for i in K.size(): var k := K[i]; k.t = -1.0; k.x = k.h.x; k.z = k.h.y; k.y = 0.0; k.d = 0.0; _setz(i)
func _setz(i: int) -> void: var k := K[i]; kegel.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3(0.7, 0, 0.7).normalized(), k.d), Vector3(k.x, Geo.ground(k.x, k.z) + 0.06 + k.y, k.z)))
static func lokal(P: Vector2) -> Vector2: return (P - DRIFT).rotated(DREH)
func zone(P: Vector2) -> bool: var l := lokal(P); return absf(l.x) < DH.x and absf(l.y) < DH.y
func stosse(e: Vector3, r: float, y: float) -> Vector3:
	for id: String in S: e = S[id].schiebe(e, r, y)
	return e
func bahn(P: Vector2) -> String: # auf welcher Strecke steht man gerade
	for id: String in S: var m: int = S[id].nah(P); if m >= 0 and absf((P - S[id].p[m]).dot(S[id].q[m])) < S[id].b / 2 + 0.6: return id
	return ""
func darf(P: Vector2) -> bool: return in_zone or bahn(P) != "" # hier ruft niemand die Security
func _abstellen(P: Vector2) -> void: # Leihwagen stehen bereit, sobald man in der Naehe ist
	for a: Array in [["halle", "kart", 4], ["platz", "kart", 4], ["drift", "drift", 2]]:
		var o: Vector2 = Vector2(S[a[0]].T.origin.x, S[a[0]].T.origin.z) if a[0] != "drift" else ortd(DRIFT, Vector2(-DH.x, 0)); var d := P.distance_to(o)
		if d < 220 and not wagen.has(a[0]):
			wagen[a[0]] = []
			for i: int in a[2]:
				var w: Vector2 = ortd(DRIFT, Vector2(-DH.x - 8, -4 + i * 6)); var r := DREH + PI / 2
				if a[1] == "kart": var T: Transform3D = S[a[0]].T; var l := Vector3(-14.5 + i * 2.6, 0, 16.5) if a[0] == "halle" else Vector3(-22 + i * 2.8, 0, 20); var g := T * l; w = Vector2(g.x, g.z); r = T.basis.get_euler().y + PI
				var c: Auto = s.neu(a[1], w.x, w.y, r); if a[0] == "halle": c.grenze = 16.7
				wagen[a[0]].append(c)
		elif d > 300 and wagen.has(a[0]):
			for c: Auto in wagen[a[0]]:
				if c != s.auto and s.autos.has(c): s.autos.erase(c); c.queue_free()
			wagen.erase(a[0])
# --- Rennen ---
func los(id: String) -> void: # id: halle, platz oder drift
	ende(); art = id; phase = 0; zeit = 3.6; ampel = 0; fertig = 0
	if id == "drift":
		_aufstellen(); punkte = 0; lauf = 0; kette = 0; var o := ortd(DRIFT, Vector2(-DH.x + 6, 0)); var c: Auto = s.neu("drift", o.x, o.y, DREH + PI / 2); ich = {c = c}; s._einsteigen(c); return
	var a: Strecke = S[id]
	for j in 5:
		var g := a.start(j); var c: Auto; var k := {i = g[3], fort = float(-5 - j * 3), r0 = 0.0, spur = 0.0, mut = 1.0, n = "", da = 0}
		if j == 4: c = s.neu("kart", g[0], g[1], g[2]); s._einsteigen(c); s.blick.x = g[2]; ich = k; k.n = "Du"
		else:
			c = Auto.new("kart", j * 0.21 + 0.1); add_child(c); c.place(g[0], g[1], g[2]); var f := Affe.new(Affe.jemand()); f.scale = Vector3.ONE * 0.82; c.korpus.add_child(f); f.position = Vector3(0, -0.12, -0.28); f.kart(0); k.f = f; k.mut = [1.0, 0.95, 0.9, 0.84][j]; k.spur = [-0.7, 0.8, -0.3, 0.4][j]; k.n = ["Blitz-Berta", "Kurven-Kalle", "Vollgas-Vroni", "Bremsen-Bernd"][j]
		c.grenze = ART[id].v * (1.0 if j == 4 else 0.98); k.c = c; gegner.append(k)
func ende() -> void:
	for k in gegner: if k.c != s.auto and k.n != "Du": k.c.queue_free()
	if ich.has("c") and ich.c != s.auto and s.autos.has(ich.c): s.autos.erase(ich.c); ich.c.queue_free()
	if art in S: _licht_an(art, 0)
	gegner.clear(); art = ""; ich = {}
func _rang() -> int:
	var n := 1
	for k in gegner: if k.n != "Du" and (k.da if k.da else k.fort) > ich.fort: n += 1
	return n
var selbst := false # Selbstfahrer fuer Pruefungen
func _lenke(k: Dictionary, a: Strecke, tempo: float) -> Vector2: # x lenken, y Gas
	var c: Auto = k.c; var z: int = (int(k.i) + int(3 + c.v * 0.42)) % a.n; var q := a.p[z] + a.q[z] * float(k.spur); var w := angle_difference(c.a, atan2(q.x - c.x, q.y - c.z)); var soll: float = a.v[(int(k.i) + int(c.v * 0.22)) % a.n] * tempo
	return Vector2(clampf(-w * 2.6, -1, 1), 1.0 if c.v < soll else -0.8 if c.v > soll + 1.2 else 0.0)
func pilot() -> Vector3:
	if art in S and phase == 1: var l := _lenke(ich, S[art], 1.0); return Vector3(l.x, l.y, 0)
	if art == "drift" and phase == 1: # Kreise um die Kegel bei -32
		var c: Auto = s.auto; var l := lokal(c.pos()) - Vector2(-32, 0); var w := angle_difference(c.a - DREH, atan2(l.x, l.y) + PI / 2 + clampf((l.length() - 11) * 0.12, -0.7, 0.7)); return Vector3(clampf(-w * 2, -1, 1), 1.0 if c.v < 13 else 0.2, 0)
	return Vector3.ZERO
func gas() -> bool: return art == "" or phase > 0 # vor dem Gruen steht der Wagen
func _rennen(dt: float) -> void: # nur waehrend eines Einsatzes
	if s.auto != ich.c: s.einsatz.ende(false, "Du bist ausgestiegen"); return
	if phase == 0:
		zeit -= dt; var n := 0 if zeit > 3 else 3 if zeit < 1 else 2 if zeit < 2 else 1
		if n > ampel: ampel = n; s.ton.fx("ampel"); s.ui.gross_text(str(4 - n), "Gleich geht's los"); if art in S: _licht_an(art, n)
		if zeit <= 0: phase = 1; zeit = 0; s.ton.fx("gruen"); s.ui.gross_text("LOS!", ""); if art in S: _licht_an(art, 4)
		s.einsatz.text = "Zum Driften lenken und Leertaste oder beide Pedale halten" if art == "drift" else "%d Runden, fünf Karts" % ART[art].runden; return
	zeit += dt
	if art == "drift":
		s.einsatz.text = "Drift  %d Punkte  ·  Ziel 2500  ·  %s" % [punkte, Einsatz.mmss(60 - zeit)]
		if not in_zone and zeit > 4 and s.auto: s.einsatz.text = "Zurück auf die nasse Fläche!"
		if zeit >= 60:
			var g := punkte + int(lauf); var neu: bool = g > best.get("drift", 0); if neu: _merke("drift", g)
			s.einsatz.ende(g >= 2500, "%d Punkte, du brauchst 2500" % g); if g >= 2500: s.ui.gross_text("DRIFTKÖNIG" if neu else "GESCHAFFT", "%d Punkte" % g)
		return
	var a: Strecke = S[art]; var R: int = ART[art].runden
	for k in gegner:
		var c: Auto = k.c; var j := a.folge(c.pos(), k.i); var d := posmod(j - int(k.i) + 12, a.n) - 12; k.i = j; k.fort += d
		if k.n != "Du":
			var l := _lenke(k, a, k.mut * (1.0 + clampf((ich.fort - k.fort) / 160.0, -0.1, 0.12)))
			c.drive(l.y, l.x, false, 0, dt, a.stoss); if not k.da and k.fort >= R * a.n: fertig += 1; k.da = 100000 - fertig
			if Engine.get_process_frames() % 2: k.f.kart(c.steer)
		for o in gegner:
			if o == k: break
			var e: Vector2 = c.pos() - o.c.pos(); var l := e.length()
			if l < 1.5 and l > 0.01:
				var n := e / l; var h := (1.5 - l) / 2; c.x += n.x * h; c.z += n.y * h; o.c.x -= n.x * h; o.c.z -= n.y * h; var u := Vector2(c.vx - o.c.vx, c.vz - o.c.vz).dot(n)
				if u < -2.5 and (k.n == "Du" or o.n == "Du") and s.stoss <= 0: s.stoss = 0.4; s.ton.fx("reifen")
				if u < 0: c.vx -= n.x * u * 0.6; c.vz -= n.y * u * 0.6; o.c.vx += n.x * u * 0.6; o.c.vz += n.y * u * 0.6
	var ru := clampi(floori(ich.fort / a.n) + 1, 1, R); var pl := _rang()
	if ich.fort >= a.n * (ich.get("runde", 0) + 1): ich.runde = ich.get("runde", 0) + 1; _runde(art, zeit - ich.r0); ich.r0 = zeit; if ich.runde == R - 1: s.ui.gross_text("LETZTE RUNDE", "Platz %d" % pl); s.ton.fx("piep")
	s.einsatz.text = "Platz %d von 5  ·  Runde %d von %d  ·  %s" % [pl, ru, R, uhr(zeit - ich.r0)]
	if ich.fort >= R * a.n:
		var t := uhr(zeit); s.einsatz.ende(pl <= 3, "Platz %d, die ersten drei zählen" % pl)
		if pl <= 3: s.ui.gross_text("SIEG!" if pl == 1 else "PLATZ %d" % pl, "Gesamtzeit " + t); s.ton.fx("jubel"); s.fest.grosse_show()
	elif zeit > 240: s.einsatz.ende(false, "Die Bahn schließt")
func _runde(id: String, t: float) -> void:
	if not best.has(id) or t < best[id]: _merke(id, t); s.ui.toast("Bestzeit %s: %s" % [ART[id].n, uhr(t)]); s.ton.fx("super")
	else: s.ui.toast("Runde %s  ·  Bestzeit %s" % [uhr(t), uhr(best[id])]); s.ton.fx("piep")
	_licht_an(id, 4 if art == id else 0)
func _merke(id: String, w: float) -> void: best[id] = w; s.stand.set_value("s", "best", best); s.sichern()
func _freie_runde(dt: float) -> void: # Zeitmessung auch ohne Rennen
	var c: Auto = s.auto
	if art or c == null or c.art != "kart": frei = {}; return
	var id := bahn(c.pos()); if id == "": return
	var a: Strecke = S[id]
	if frei.get("id", "") != id: frei = {id = id, i = a.nah(c.pos()), fort = 0.0, t = -1.0}; return
	var j := a.folge(c.pos(), frei.i); var d := posmod(j - int(frei.i) + 12, a.n) - 12; var alt: int = frei.i; frei.i = j; frei.fort += d; if frei.t >= 0: frei.t += dt
	if d > 0 and j < alt:
		if frei.t < 0: s.ui.toast("Zeit läuft"); s.ton.fx("piep")
		elif frei.fort >= a.n * 0.97: _runde(id, frei.t)
		frei.t = 0.0; frei.fort = 0.0
func _driften(dt: float) -> void:
	var c: Auto = s.auto; in_zone = c != null and c.y < 0.3 and not c.fly and zone(c.pos())
	if c: c.griff = (0.36 if c.art == "drift" else 0.5) if in_zone else 0.75 if c.art == "drift" else 1.0
	var v := Vector2(c.vx, c.vz).length() if c else 0.0
	if in_zone and c.slip > 2.6 and v > 5:
		ruh = 0; kz += dt; lauf += minf(c.slip, 14) * dt * 11 * (1 + kette * 0.25); if kz > 1.3: kz = 0; kette = mini(8, kette + 1)
	elif lauf > 0:
		ruh += dt
		if ruh > 0.8 or c == null:
			punkte += int(lauf)
			if lauf > 60:
				s.ui.plus("+%d" % int(lauf)); s.ton.fx("coin")
				if art == "": s.erfahrung(int(lauf / 40))
			lauf = 0; kette = 0; kz = 0
	if lauf > 30 and ruh == 0: s.ui.plus("DRIFT %d%s" % [int(lauf), "  x%.2f" % (1 + kette * 0.25) if kette else ""])
	if c and c.y < 0.3 and not c.fly and c.slip > 3.2 and v > 5: var r := Vector3(sin(c.a), 0, cos(c.a)); var q := Vector3(r.z, 0, -r.x); for e: float in [-1.0, 1.0]: gummi.spur(Vector3(c.x, c.gy, c.z) - r * c.t.len * 0.32 + q * e * c.t.w * 0.42, int(e), minf(1, c.slip / 9), dt, c.art != "kart")
	if c and v > 1 and (in_zone or K.any(func(k: Dictionary) -> bool: return k.t >= 0)): _kegel_tick(dt, c, v)
func _kegel_tick(dt: float, c: Auto, v: float) -> void:
	for i in K.size():
		var k := K[i]
		if k.t < 0:
			if absf(k.x - c.x) < 3 and Vector2(k.x - c.x, k.z - c.z).length() < 1.5:
				k.t = 0.0; k.vx = c.vx * 0.9 + randf_range(-2, 2); k.vz = c.vz * 0.9 + randf_range(-2, 2); k.vy = randf_range(3, 6); s.ton.fx("reifen", -4.0); if art == "drift": punkte = maxi(0, punkte - 40)
			continue
		k.t += dt; if k.t > 9: K[i].t = -1.0; k.x = k.h.x; k.z = k.h.y; k.y = 0.0; k.d = 0.0; _setz(i); continue
		if k.t < 2.5:
			k.vy -= 16 * dt; k.x += k.vx * dt; k.z += k.vz * dt; k.y += k.vy * dt; k.d = lerpf(k.d + dt * 9, PI / 2, clampf(k.t - 1.5, 0, 1)); k.vx *= 1 - dt; k.vz *= 1 - dt
			if k.y < 0.1: k.y = 0.1; k.vy = absf(k.vy) * 0.4
			_setz(i)
func tick(dt: float) -> void:
	var P: Vector2 = s._p(); var nah := P.distance_to(PLATZ) < 420 or P.distance_to(Vector2(4, 402)) < 300; gummi.tick(dt); _abstellen(P); show_a.visible = P.distance_to(DRIFT) < 420
	if not nah: return
	if show_a.visible: # Drift-Taxi zieht Kreise
		show_w += dt * 1.05; var l := ortd(DRIFT, RING + Vector2(sin(show_w), cos(show_w)) * 11.5); show_a.x = l.x; show_a.z = l.y; show_a.a = show_w + DREH + PI / 2 + 0.62; show_a.v = 12.0; show_a.steer = 0.9; show_a.tilt = 0.05; show_a.sync(dt)
		if P.distance_to(l) < 160: var r := Vector3(sin(show_a.a), 0, cos(show_a.a)); for e: float in [-0.8, 0.8]: gummi.spur(Vector3(l.x, show_a.gy, l.y) - r * 1.4 + Vector3(r.z, 0, -r.x) * e, int(signf(e)) * 2, 0.8, dt, true, P.distance_to(l) < 90)
	for i in zuschauer.size(): var z := zuschauer[i]; var d := Vector2(z.position.x, z.position.z).distance_to(P); z.visible = d < 120; if d < 60 and (Engine.get_process_frames() + i) % 3 == 0: z.dance(s.beat + i * 0.2, i % 4)
	_driften(dt); _freie_runde(dt)
# Reifenqualm und Gummispuren
class Qualm extends Node3D:
	const N := 80; const M := 520
	var w := MultiMeshInstance3D.new(); var g := MultiMeshInstance3D.new(); var L: Array[Dictionary] = []; var i := 0; var j := 0; var rest := 0.0; var takt := 0.0
	func _init() -> void:
		for e: Array in [[w, N, "rauch"], [g, M, "gummi"]]:
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; var f: Mesh
			if e[2] == "rauch": f = QuadMesh.new()
			else: f = PlaneMesh.new(); f.size = Vector2(0.24, 1.0)
			m.mesh = f; m.instance_count = e[1]; e[0].multimesh = m; var ma := ShaderMaterial.new(); ma.shader = load("res://shaders/%s.gdshader" % e[2]); e[0].material_override = ma; e[0].custom_aabb = AABB(Vector3(-9e3, -1e3, -9e3), Vector3(2e4, 3e3, 2e4)); e[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(e[0])
			for k: int in e[1]: m.set_instance_transform(k, Transform3D(Basis().scaled(Vector3.ONE * 0.001), Vector3(0, -900, 0))); m.set_instance_custom_data(k, Color(0, 0, 0, 0))
		for k in N: L.append({t = 9.0, p = Vector3.ZERO, v = Vector3.ZERO, k = 0.0})
	var alt := {}
	func spur(p: Vector3, wer: int, k: float, dt: float, rauch: bool, mal := true) -> void: # wer: Kennung des Rades
		var v: Vector3 = alt.get(wer, p); var l := v.distance_to(p)
		if l > 0.45 and l < 3 and mal: g.multimesh.set_instance_transform(j, Transform3D(Basis(Vector3.UP, atan2(p.x - v.x, p.z - v.z)).scaled(Vector3(1, 1, l + 0.06)), (p + v) / 2 + Vector3(0, 0.075 + (j % 16) * 0.0006, 0))); g.multimesh.set_instance_custom_data(j, Color(k, 0, 0, 1)); j = (j + 1) % M
		if l > 0.45: alt[wer] = p
		if rauch and randf() < dt * 16 * k: L[i] = {t = 0.0, p = p + Vector3(0, 0.25, 0), v = Vector3(randf_range(-0.8, 0.8), randf_range(0.6, 1.4), randf_range(-0.8, 0.8)), k = k}; i = (i + 1) % N; w.visible = true
	func tick(dt: float) -> void:
		if not w.visible: return
		var lebt := false
		for k in N:
			var q := L[k]; if q.t > 1.9: continue
			q.t += dt; lebt = true; q.p += q.v * dt; q.v *= 1 - dt * 0.8; var u: float = q.t / 1.9; w.multimesh.set_instance_transform(k, Transform3D(Basis(), q.p)); w.multimesh.set_instance_custom_data(k, Color(0.7 + u * 3.4, k * 0.37, 0, maxf(0.0, (1 - u) * minf(1, u * 9) * 0.5 * q.k)))
		if not lebt: w.visible = false
