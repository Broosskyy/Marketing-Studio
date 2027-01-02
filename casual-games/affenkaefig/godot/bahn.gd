class_name Bahn extends Node3D
# Eifelquerbahn auf der echten Strecke: Gleisbett, Schienen und ein Triebwagen, auf dessen Dach man mitfahren kann
const HALT := Vector2(-1425, -712)
const WAGEN := 21.0
var strecke := PackedVector2Array(); var lauf := PackedFloat32Array(); var laenge := 0.0
var wagen: Array[Node3D] = []; var ort := 0.0; var v := 0.0; var richtung := 1.0; var warte := 6.0; var halt := 0.0; var stopp := true
func _init() -> void:
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/gleise.json")); strecke = _punkte(D.strecke)
	lauf.append(0)
	for i in range(1, strecke.size()): laenge += strecke[i].distance_to(strecke[i - 1]); lauf.append(laenge)
	var bd := 1e9
	for i in int(laenge / 4):
		var d := punkt(i * 4.0).distance_to(HALT)
		if d < bd: bd = d; halt = i * 4.0
	ort = halt; var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/gleis.gdshader"); mat.set_shader_parameter("farbe", Bau.farbe); mat.set_shader_parameter("relief", Bau.relief); mat.set_shader_parameter("hoehe", Bau.hoehe)
	_gleis(strecke, mat)
	for q: Array in D.neben: _gleis(_punkte(q), mat)
	for i in 2: var w := _wagen(i); wagen.append(w); add_child(w)
static func _punkte(a: Array) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in range(0, a.size(), 2): p.append(Vector2(a[i], a[i + 1]))
	return p
func punkt(s: float) -> Vector2:
	s = clampf(s, 0, laenge); var i := clampi(lauf.bsearch(s), 1, strecke.size() - 1); return strecke[i - 1].lerp(strecke[i], (s - lauf[i - 1]) / maxf(0.01, lauf[i] - lauf[i - 1]))
static func hoehe(p: Vector2) -> float: # Bahndamm folgt dem Gelaende geglaettet
	var h := 0.0
	for d: Vector2 in [Vector2.ZERO, Vector2(9, 0), Vector2(-9, 0), Vector2(0, 9), Vector2(0, -9)]: h += Geo.ground(p.x + d.x, p.y + d.y) / 5
	return maxf(h, Geo.ground(p.x, p.y)) + 0.22
func _gleis(L: PackedVector2Array, mat: Material) -> void: # in Stuecke von etwa 240 m, damit Fernes nicht gezeichnet wird
	var fein := PackedVector2Array([L[0]])
	for i in range(1, L.size()):
		var n := maxi(1, ceili(L[i].distance_to(L[i - 1]) / 4))
		for k in range(1, n + 1): fein.append(L[i - 1].lerp(L[i], k / float(n)))
	var a := 0; var weg := 0.0
	while a < fein.size() - 1:
		var b := mini(fein.size() - 1, a + 60); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var o := fein[a]; var quer := [[-3.2, -0.9], [-1.9, 0.0], [-0.80, 0.0], [-0.80, 0.16], [-0.68, 0.16], [-0.68, 0.0], [0.68, 0.0], [0.68, 0.16], [0.80, 0.16], [0.80, 0.0], [1.9, 0.0], [3.2, -0.9]]; var m := quer.size()
		for i in range(a, b + 1):
			var r := (fein[mini(i + 1, fein.size() - 1)] - fein[maxi(i - 1, 0)]).normalized(); var h := hoehe(fein[i])
			if i > a: weg += fein[i].distance_to(fein[i - 1])
			for q: Array in quer: var p: Vector2 = fein[i] + Vector2(-r.y, r.x) * q[0]; st.set_uv(Vector2(q[0], weg)); st.add_vertex(Vector3(p.x - o.x, h + q[1], p.y - o.y))
		for i in b - a:
			for j in m - 1:
				var u := i * m + j
				for q: int in [u, u + 1, u + m, u + 1, u + m + 1, u + m]: st.add_index(q)
		st.generate_normals(); var n := MeshInstance3D.new(); n.mesh = st.commit(); n.material_override = mat; n.position = Vector3(o.x, 0, o.y); n.visibility_range_end = 900; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); a = b
func _wagen(i: int) -> Node3D:
	var g := Node3D.new(); var m := ShaderMaterial.new(); m.shader = load("res://shaders/zug.gdshader"); m.set_shader_parameter("lang", WAGEN / 2 - 0.4); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var N := 24; var M := 20; var L := WAGEN / 2 - 0.4
	for k in N + 1:
		var z := lerpf(-L, L, k / float(N)); var ende := (z if i == 1 else -z); var r := smoothstep(L - 2.2, L, ende); var br := 1.42 - 0.28 * r * r; var top := 3.75 - 0.75 * r * r
		for j in M + 1:
			var w := lerpf(-0.12, 1.12, j / float(M)) * PI; var x := signf(cos(w)) * pow(absf(cos(w)), 0.32) * br; var y := lerpf(0.75, top, clampf(0.5 + 0.5 * signf(sin(w)) * pow(absf(sin(w)), 0.4), 0, 1)) if sin(w) > 0 else 0.75
			if sin(w) > 0: y = 0.75 + (top - 0.75) * pow(sin(w), 0.42)
			st.set_uv(Vector2(z, r)); st.add_vertex(Vector3(x, y, z))
	for k in N: for j in M: var u := k * (M + 1) + j; for q: int in [u, u + M + 1, u + 1, u + 1, u + M + 1, u + M + 2]: st.add_index(q)
	st.generate_normals(); var h := MeshInstance3D.new(); h.mesh = st.commit(); h.material_override = m; g.add_child(h)
	Karosse._kiste(g, Vector3(2.5, 2.2, 0.1), Vector3(0, 1.9, L - 0.05 if i == 0 else -L + 0.05), "17181c", 0.7); var vorn := (L - 0.25) * (1 if i == 1 else -1); Karosse._kiste(g, Vector3(2.2, 0.5, 0.5), Vector3(0, 0.85, vorn), "17181c", 0.6)
	for x: float in [-0.75, 0.75]: Karosse._kiste(g, Vector3(0.28, 0.14, 0.1), Vector3(x, 1.25, vorn * 1.008 + signf(vorn) * 0.2), "fff0d0", 0.3, 4.0)
	for z: float in [-L + 3.4, L - 3.4]:
		Karosse._kiste(g, Vector3(2.0, 0.4, 3.2), Vector3(0, 0.62, z), "141416", 0.8)
		for q: float in [-1.1, 1.1]: for x: float in [-0.74, 0.74]: var c := CylinderMesh.new(); c.top_radius = 0.43; c.bottom_radius = 0.43; c.height = 0.13; c.radial_segments = 16; var rad := MeshInstance3D.new(); rad.mesh = c; rad.rotation.z = PI / 2; rad.position = Vector3(x, 0.46, z + q); rad.material_override = Karosse.stoffe["141416 0.8 0.0"]; g.add_child(rad)
	var s := Bau.schild("AFFENKÄFIG EXPRESS", 5.2, Color("#c01a22")); s.position = Vector3(1.45, 1.35, 0); s.rotation.y = PI / 2; s.scale = Vector3.ONE * 0.62; g.add_child(s); var s2 := s.duplicate() as Node3D; s2.position.x = -1.45; s2.rotation.y = -PI / 2; g.add_child(s2); return g
func tick(dt: float) -> void: # faehrt, haelt am Bahnhof und dreht an den Enden um
	if warte > 0:
		warte -= dt; v = 0; stopp = true
		if warte <= 0: stopp = false
	else:
		var vor := ort; var zielV := 24.0; var rest := (halt - ort) * richtung
		if rest > 0.5: zielV = minf(zielV, sqrt(2 * 1.6 * rest) + 0.4)
		var ende := (laenge - 30 - ort) if richtung > 0 else ort - 30
		zielV = minf(zielV, sqrt(2 * 1.6 * maxf(0, ende)) + 0.4); v = move_toward(v, zielV, dt * (3.0 if zielV < v else 1.3)); ort += v * richtung * dt
		if rest > 0 and (halt - ort) * richtung <= 0.3 and vor != halt: warte = 14.0
		if ende < 0.5: richtung *= -1; warte = 8.0
	for i in 2:
		var s := ort + (i - 0.5) * WAGEN; var a := punkt(s - 7); var b := punkt(s + 7); var m := (a + b) / 2; var ya := hoehe(a); var yb := hoehe(b); wagen[i].position = Vector3(m.x, (ya + yb) / 2 + 0.16, m.y); wagen[i].rotation = Vector3(-atan2(yb - ya, a.distance_to(b)), atan2(b.x - a.x, b.y - a.y), 0)
func mitte() -> Vector2: return punkt(ort)
func dach() -> Vector3: return wagen[1].position + Vector3(0, 3.75, 0)
# Abstand zum Zug: Rueckgabe (seitlich, laengs) im Wagen
func lokal(p: Vector2) -> Vector2:
	var best := Vector2(99, 99)
	for w in wagen:
		var d := Vector2(p.x - w.position.x, p.y - w.position.z); var s := sin(w.rotation.y); var c := cos(w.rotation.y); var q := Vector2(d.x * c - d.y * s, d.x * s + d.y * c)
		if absf(q.y) < WAGEN / 2 + 1 and absf(q.x) < absf(best.x): best = q
	return best
