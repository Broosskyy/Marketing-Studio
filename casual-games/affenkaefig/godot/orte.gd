class_name Orte extends Node3D
# Bahnhof, Campingplatz und Flugplatz mit eigenen Bauten
const CAMP := Vector2(170, 60)
const BAHNSTEIG := [Vector2(-1469, -726), Vector2(-1365, -700)]
var gruppen: Array = [] # Knoten, Ort, Sichtweite
var affen: Array = []; var feuer: Array[Vector2] = []; var fahne: Node3D
var hart: Array = [] # Hindernisse: x, z, Radius
func _init() -> void: _bahnhof(); _camping(); _flugplatz(); for g: Array in gruppen: Quader.sammle(g[0], [fahne])
func _gruppe(p: Vector2, weit: float) -> Node3D: var g := Node3D.new(); g.position = Vector3(p.x, 0, p.y); add_child(g); gruppen.append([g, p, weit]); return g
static func _y(o: Vector2, x: float, z: float) -> float: return Geo.ground(o.x + x, o.y + z)
func _bahnhof() -> void:
	var a: Vector2 = BAHNSTEIG[0]; var b: Vector2 = BAHNSTEIG[1]; var o := (a + b) / 2; var g := _gruppe(o, 700); var w := atan2(b.x - a.x, b.y - a.y); var r := (b - a).normalized(); var q := Vector2(-r.y, r.x); var L := a.distance_to(b)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 26
	for i in n + 1: # Bahnsteigplatte folgt dem Gelaende
		var m := a.lerp(b, i / float(n)); var h := maxf(Geo.ground(m.x, m.y), Bahn.hoehe(m) - 0.2) + 0.1
		for s: Array in [[-2.4, -0.6], [-2.4, 0.0], [2.4, 0.0], [2.4, -0.6]]: var p: Vector2 = m + q * s[0] - o; st.set_uv(Vector2(s[0], i * L / n)); st.add_vertex(Vector3(p.x, h + s[1], p.y))
	for i in n: for j in 3: var u := i * 4 + j; for k: int in [u, u + 1, u + 4, u + 1, u + 5, u + 4]: st.add_index(k)
	st.generate_normals(); var platte := MeshInstance3D.new(); platte.mesh = st.commit(); var mat := StandardMaterial3D.new(); mat.albedo_color = Color("#8f8b84"); mat.roughness = 0.9; mat.cull_mode = BaseMaterial3D.CULL_DISABLED; platte.material_override = mat; g.add_child(platte)
	for i in 7:
		var m := a.lerp(b, 0.24 + i * 0.085) - o; var d := Node3D.new(); d.position = Vector3(m.x, _y(o, m.x, m.y) + 0.1, m.y); d.rotation.y = w; g.add_child(d); Karosse._kiste(d, Vector3(0.16, 3.1, 0.16), Vector3(0, 1.55, 0), "5c0c12", 0.5); Karosse._kiste(d, Vector3(4.4, 0.12, 9.1), Vector3(0, 3.2, 0), "3a3d42", 0.6); Karosse._kiste(d, Vector3(4.5, 0.22, 0.1), Vector3(0, 3.2, 4.4), "c01a22", 0.5); Karosse._kiste(d, Vector3(0.7, 0.05, 1.4), Vector3(0, 3.1, 2), "fff2d8", 0.4, 1.6); hart.append([o.x + m.x, o.y + m.y, 0.3])
		if i % 2 == 0: Karosse._kiste(d, Vector3(0.5, 0.07, 1.9), Vector3(0.7, 0.48, 3.6), "8a5a30", 0.7); Karosse._kiste(d, Vector3(0.06, 0.5, 1.9), Vector3(0.95, 0.78, 3.6), "8a5a30", 0.7); Karosse._kiste(d, Vector3(0.4, 0.46, 0.08), Vector3(0.7, 0.23, 3.0), "26282c", 0.6)
		if i in [1, 5]: var s := Bau.schild("Mendig", 3.4, Color("#17367a")); s.position = Vector3(0, 2.55, 2.2); g.get_child(-1).add_child(s)
	var t := Bau.schild("KAISERBAHNHOF MENDIG", 7.0, Color("#5c0c12")); t.position = Vector3(-1450 - o.x, Geo.ground(-1450, -700) + 5.2, -700.5 - o.y); t.rotation.y = w - PI / 2; g.add_child(t)
func _zelt(typ: int) -> ArrayMesh: # 0 Igluzelt, 1 Giebelzelt
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	if typ == 0:
		for i in 9: for j in 17: var u := i / 8.0 * PI / 2; var w := j / 16.0 * TAU; st.set_uv(Vector2(j / 16.0, i / 8.0)); st.add_vertex(Vector3(cos(u) * cos(w) * 1.6, sin(u) * 1.45, cos(u) * sin(w) * 1.9))
		for i in 8: for j in 16: var u := i * 17 + j; for k: int in [u, u + 1, u + 17, u + 1, u + 18, u + 17]: st.add_index(k)
	else:
		var P := [Vector3(-1.5, 0, -2), Vector3(0, 1.9, -2.2), Vector3(1.5, 0, -2), Vector3(-1.5, 0, 2), Vector3(0, 1.9, 2.2), Vector3(1.5, 0, 2)]; st.set_smooth_group(-1)
		for f: Array in [[0, 3, 1], [1, 3, 4], [2, 1, 5], [1, 4, 5], [0, 1, 2], [3, 5, 4]]: for k: int in f: st.set_uv(Vector2(0.3, P[k].y / 1.9)); st.add_vertex(P[k])
	st.generate_normals(); return st.commit()
func _camping() -> void:
	var g := _gruppe(CAMP, 650); var zuf := RandomNumberGenerator.new(); zuf.seed = 27; var farben := ["d8342c", "2f7fd0", "f0a81c", "2f9a58", "e8e2d4", "7a3fa8", "e06a1c", "18a0a8"]
	var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/zelt.gdshader"); var lager: Array = [[], []]
	for i in 9:
		for j in 7:
			var x := (i - 4) * 9.5 + zuf.randf_range(-1.6, 1.6); var z := (j - 3) * 10.5 + zuf.randf_range(-1.6, 1.6)
			if i == 4 or j == 3 or zuf.randf() < 0.1: continue
			lager[0 if zuf.randf() < 0.65 else 1].append([Transform3D(Basis(Vector3.UP, zuf.randf() * TAU).scaled(Vector3.ONE * zuf.randf_range(0.85, 1.25)), Vector3(x, _y(CAMP, x, z) - 0.03, z)), Color(farben[zuf.randi() % 8])]); hart.append([CAMP.x + x, CAMP.y + z, 1.7])
	for t in 2:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = _zelt(t); mm.instance_count = lager[t].size()
		for i in lager[t].size(): mm.set_instance_transform(i, lager[t][i][0]); mm.set_instance_color(i, lager[t][i][1])
		var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = mat; g.add_child(o)
	for i in 6: # Busse am Rand
		var x := -46.0 + i * 18.4; var z := -44.0; var l: Array[Node3D] = []; var b := Node3D.new(); b.add_child(Autonetz.baue("van", 0, l, b) if Autonetz.da() else Karosse.baue("van", 0)); b.position = Vector3(x, _y(CAMP, x, z), z); b.rotation.y = 0.3; g.add_child(b); hart.append([CAMP.x + x, CAMP.y + z, 2.0]); for q: float in ([] if Autonetz.da() else [-1.45, 1.5]): for s: float in [-0.88, 0.88]: Karosse._kiste(b, Vector3(0.24, 0.7, 0.7), Vector3(s, 0.36, q), "101013", 0.85)
	for p: Vector2 in [Vector2(0, 0), Vector2(-19, 0), Vector2(19, 0)]:
		feuer.append(CAMP + p); var y := _y(CAMP, p.x, p.y); hart.append([CAMP.x + p.x, CAMP.y + p.y, 0.9])
		for k in 5: Karosse._kiste(g, Vector3(0.22, 0.22, 1.5), Vector3(p.x, y + 0.14, p.y), "4a2f1a", 0.95); g.get_child(-1).rotation = Vector3(0.25, k * TAU / 5, 0)
		for k in 2: var f := QuadMesh.new(); f.size = Vector2(1.5, 2.6); var m := Bau.effekt(f, "flamme"); m.position = Vector3(p.x, y + 1.2, p.y); m.rotation.y = k * PI / 2; m.set_instance_shader_parameter("o", p.x + k * 3.1); g.add_child(m)
		for k in 5: var w := k * TAU / 5 + 0.4; var a := Affe.new(["classic", "shades", "bucket", "storm", "circus", "white"][(k + int(p.x)) % 6 if p.x >= 0 else k]); a.scale = Vector3.ONE * 0.78; a.position = Vector3(p.x + sin(w) * 3, 0, p.y + cos(w) * 3); a.position.y = _y(CAMP, a.position.x, a.position.z); a.rotation.y = w + PI; g.add_child(a); affen.append([a, k, k % 2])
	var l := []; # Lichterketten zwischen Masten
	for r in 4:
		var z := -34.0 + r * 22.0
		for i in 5: var x := -42.0 + i * 21.0; Karosse._kiste(g, Vector3(0.1, 4.2, 0.1), Vector3(x, _y(CAMP, x, z) + 2.1, z), "3a2a1c", 0.9)
		for i in 32: var k := i / 31.0 * 4; var x := -42.0 + k * 21; var f := fposmod(k, 1.0); l.append([Vector3(x, _y(CAMP, x, z) + 4.2 - 3.2 * f * (1 - f), z), [Bau.GELB, Bau.ROT, Bau.WEISS][i % 3] * 1.4, i * 0.3])
	g.add_child(Bau.birnen(l, 0.45)); var s := Bau.schild("AFFENCAMP", 7.5, Color("#8a1218")); s.position = Vector3(-50, _y(CAMP, -50, 0) + 4.6, 0); s.rotation.y = -PI / 2; g.add_child(s)
	for z: float in [-3.5, 3.5]: Karosse._kiste(g, Vector3(0.25, 5.2, 0.25), Vector3(-50, _y(CAMP, -50, z) + 2.6, z), "4a2f1a", 0.9)
func _flugplatz() -> void:
	var g := _gruppe(Vector2(-20, 225), 1400); var o := Vector2(-20, 225); var y := _y(o, 0, 0); Karosse._kiste(g, Vector3(5, 13, 5), Vector3(0, y + 6.5, 0), "cfcac0", 0.8); Karosse._kiste(g, Vector3(5.1, 1.2, 5.1), Vector3(0, y + 9, 0), "c01a22", 0.6); Karosse._kiste(g, Vector3(7.4, 2.4, 7.4), Vector3(0, y + 14.2, 0), "1b2733", 0.08); Karosse._kiste(g, Vector3(8, 0.35, 8), Vector3(0, y + 15.6, 0), "e9e6df", 0.6); Karosse._kiste(g, Vector3(8, 0.35, 8), Vector3(0, y + 12.9, 0), "e9e6df", 0.6); Karosse._kiste(g, Vector3(0.1, 3, 0.1), Vector3(0, y + 17.2, 0), "8a8d92", 0.4); Karosse._kiste(g, Vector3(0.35, 0.35, 0.35), Vector3(0, y + 18.8, 0), "ff2020", 0.3, 6.0); hart.append([o.x, o.y, 3.6])
	var s := Bau.schild("FLUGPLATZ MENDIG", 7, Color("#17367a")); s.position = Vector3(0, y + 10.9, -2.62); s.rotation.y = PI; g.add_child(s)
	fahne = Node3D.new(); fahne.position = Vector3(-330 - o.x, Geo.ground(-330, -95) + 5.4, -95 - o.y); g.add_child(fahne); Karosse._kiste(g, Vector3(0.12, 5.5, 0.12), fahne.position - Vector3(0, 2.7, 0), "d8d8d8", 0.5)
	for i in 5: Karosse._kiste(fahne, Vector3(0.9 - i * 0.1, 0.9 - i * 0.1, 0.62), Vector3(0, 0, 0.4 + i * 0.62), "e0401c" if i % 2 == 0 else "f2efe8", 0.8)
func stosse(p: Vector3, r: float) -> Vector3:
	for s: Array in hart:
		if absf(p.x - s[0]) > 6 or absf(p.y - s[1]) > 6: continue
		var d := Vector2(p.x - s[0], p.y - s[1]); var l := maxf(d.length(), 0.01)
		if l < s[2] + r: Geo.n = d / l; p = Vector3(s[0] + Geo.n.x * (s[2] + r), s[1] + Geo.n.y * (s[2] + r), maxf(p.z, s[2] + r - l))
	return p
func tick(P: Vector2, beat: float, dt: float) -> void:
	for g: Array in gruppen: g[0].visible = P.distance_to(g[1]) < g[2]
	if P.distance_to(CAMP) < 140:
		for a: Array in affen:
			if a[2] == 0: a[0].sit(); a[0].sk.position.y = -0.55
			else: a[0].dance(beat + a[1] * 0.25, a[1])
	fahne.rotation = Vector3(0.12 + 0.06 * sin(beat * 0.7), 1.9 + 0.25 * sin(beat * 0.23), 0)
