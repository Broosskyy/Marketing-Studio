class_name Karosse
# Eigene runde Karosserien ohne echte Marken: glatte Huelle aus Seitenlinie und Querschnitt, Scheiben, Fugen und Lichter zeichnet shaders/auto.gdshader
const LACK := ["a8141c", "e9e9e6", "17181d", "1f4f9c", "8a9199", "d98a06", "1f5a3a", "4a2358"]
# dach: [z, Hoehe] von hinten nach vorn; guertel: Unterkante der Scheiben; dachH: hoechster Punkt
const F := {
	"kombi": {b = 0.92, guertel = 0.94, dachH = 1.53, art = 0, rad = Vector3(1.3, -1.25, 0.34), dach = [[-2.12, 0.9], [-2.05, 1.02], [-1.78, 1.38], [-1.55, 1.48], [-0.8, 1.53], [-0.2, 1.52], [0.2, 1.44], [0.62, 1.2], [0.98, 1.0], [1.5, 0.93], [1.95, 0.84], [2.16, 0.7]]},
	"sport": {b = 0.97, guertel = 0.83, dachH = 1.24, art = 1, rad = Vector3(1.4, -1.35, 0.36), dach = [[-2.2, 0.84], [-2.1, 0.95], [-1.75, 0.97], [-1.2, 1.09], [-0.65, 1.22], [-0.25, 1.24], [0.1, 1.18], [0.55, 0.99], [0.92, 0.84], [1.5, 0.76], [1.95, 0.68], [2.24, 0.6]]},
	"van": {b = 1.0, guertel = 1.16, dachH = 2.16, art = 2, rad = Vector3(1.5, -1.45, 0.38), dach = [[-2.42, 1.95], [-2.34, 2.1], [-1.9, 2.15], [0.4, 2.16], [1.05, 2.1], [1.35, 1.96], [1.72, 1.55], [1.98, 1.22], [2.2, 1.1], [2.42, 0.92]]},
	"patrol": {b = 0.95, guertel = 0.98, dachH = 1.6, art = 3, rad = Vector3(1.35, -1.3, 0.38), dach = [[-2.2, 0.95], [-2.12, 1.08], [-1.9, 1.42], [-1.68, 1.55], [-0.8, 1.6], [-0.2, 1.58], [0.2, 1.5], [0.66, 1.24], [1.02, 1.05], [1.55, 0.98], [2.0, 0.88], [2.2, 0.74]]}}
static var netze := {}
static var stoffe := {}
static func _dach(p: Array, z: float) -> float:
	for i in p.size() - 1:
		if z <= p[i + 1][0]:
			var b: Array = p[i]; var c: Array = p[i + 1]
			return lerpf(b[1], c[1], clampf((z - b[0]) / (c[0] - b[0]), 0, 1))
	return p[-1][1]
static func netz(typ: String) -> ArrayMesh:
	if netze.has(typ): return netze[typ]
	var f: Dictionary = F[typ]; var z0: float = f.dach[0][0]; var z1: float = f.dach[-1][0]; var ringe := []; var N := 56; var Q := 15
	for i in N + 1: # Ringe laengs, an den Enden dichter und rund eingezogen
		var k := i / float(N); var z := lerpf(z0, z1, k); var rand := minf(z - z0, z1 - z); var r := 0.16; var ein := 0.0 if rand > r else r - sqrt(maxf(0, r * r - (r - rand) * (r - rand)))
		var top := 0.0
		for q in 5: top += _dach(f.dach, clampf(z + (q - 2) * 0.045, z0, z1)) / 5
		var bug := smoothstep(0.55, 1.0, absf(z) / maxf(z1, -z0)); var W: float = f.b * (1 - 0.1 * bug * bug) - ein * 0.8; for zr: float in [f.rad.x, f.rad.y]: W += 0.035 * smoothstep(f.rad.z + 0.26, f.rad.z + 0.02, absf(z - zr)) # ausgestellte Radhaeuser
		var g := minf(f.guertel, top - 0.06); var unten := 0.24 + ein * 0.5 + 0.05 * bug
		top -= ein * 0.35; ringe.append(_ring(z, W, g, top, unten, f.dachH, Q))
	for e in 2: # Stirnflaechen leicht gewoelbt schliessen
		var basis: Array = ringe[0] if e == 0 else ringe[-1]; var mitte := Vector3(0, basis[0][0].y, basis[0][0].z)
		for s: float in [0.82, 0.5, 0.0]:
			var neu := []
			for v: Array in basis: var p: Vector3 = mitte + (v[0] - mitte) * s; p.z += (-1.0 if e == 0 else 1.0) * 0.05 * (1 - s * s); neu.append([p, v[1]])
			if e == 0: ringe.push_front(neu)
			else: ringe.append(neu)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0); var m: int = ringe[0].size()
	for R: Array in ringe: for v: Array in R: st.set_uv(v[1]); st.add_vertex(v[0])
	for i in ringe.size() - 1: for j in m - 1: var a := i * m + j; for q: int in [a, a + m, a + 1, a + 1, a + m, a + m + 1]: st.add_index(q)
	st.generate_normals(); netze[typ] = st.commit(); return netze[typ]
static func _ring(z: float, W: float, g: float, top: float, unten: float, dachH: float, Q: int) -> Array: # Halber Querschnitt, dann gespiegelt
	var P := []
	for i in 7: var k := i / 6.0; var y := lerpf(unten, g, k); var x := W * (1 - 0.1 * pow(1 - k, 3) - 0.045 * pow(k, 4) + 0.012 * sin(k * PI)); P.append([Vector3(x, y, z), Vector2(0, top - g)])
	var X: float = P[-1][0].x; var h := top - g
	for i in range(1, Q): var w := i / float(Q - 1) * PI / 2; var y := pow(sin(w), 0.62); var x := pow(maxf(0, cos(w)), 0.42 if h > 0.2 else 0.5) * (1 - 0.3 * minf(1, h / 0.55) * y * (0.62 if dachH > 2 else 1.0) ); P.append([Vector3(X * x, g + h * y, z), Vector2(y, h)])
	var R := []
	for p: Array in P: R.append([Vector3(p[0].x, p[0].y, p[0].z), p[1]])
	for i in range(P.size() - 2, -1, -1): R.append([Vector3(-P[i][0].x, P[i][0].y, P[i][0].z), P[i][1]])
	return R
static func baue(typ: String, r: float) -> Node3D:
	if Autonetz.da(): var l: Array[Node3D] = []; return Autonetz.baue(typ, r, l, null)
	var g := Node3D.new(); var f: Dictionary = F[typ]; var farbe: String = "e8a400" if typ == "patrol" else "a8141c" if typ == "van" else LACK[int(r * LACK.size()) % LACK.size()]; var key := typ + farbe
	if not stoffe.has(key): var m := ShaderMaterial.new(); m.shader = load("res://shaders/auto.gdshader"); m.set_shader_parameter("lack", Color(farbe)); m.set_shader_parameter("rad", f.rad); m.set_shader_parameter("mass", Vector4(f.b, f.guertel, f.dachH, f.art)); m.set_shader_parameter("ende", Vector2(f.dach[0][0], f.dach[-1][0])); stoffe[key] = m
	var h := MeshInstance3D.new(); h.mesh = netz(typ); h.material_override = stoffe[key]; g.add_child(h); var lang: float = f.dach[-1][0] - f.dach[0][0]
	_kiste(g, Vector3(f.b * 1.35, 0.42, lang * 0.93), Vector3(0, 0.46, 0), "0b0b0d", 0.9)
	for s: float in [-1, 1]: _spiegel(g, Vector3(s * (f.b + 0.08), f.guertel + 0.1, 0.72 if f.art != 2 else 1.55), s, farbe if f.art != 2 else "17171a")
	if typ == "sport": _kiste(g, Vector3(1.66, 0.04, 0.3), Vector3(0, 1.17, -2.0), "121215", 0.35); for s: float in [-0.62, 0.62]: _kiste(g, Vector3(0.05, 0.22, 0.16), Vector3(s, 1.06, -1.97), "121215", 0.4)
	if typ == "patrol": _kiste(g, Vector3(1.1, 0.07, 0.26), Vector3(0, 1.64, -0.5), "121215", 0.4); for s: float in [-0.32, 0.32]: _kiste(g, Vector3(0.42, 0.11, 0.22), Vector3(s, 1.72, -0.5), "ffb000", 0.2, 5.0)
	return g
static func _spiegel(g: Node3D, p: Vector3, s: float, farbe: String) -> void: # runde Schale auf einem Fuss, hinten das Glas
	_kiste(g, Vector3(0.12, 0.03, 0.05), p + Vector3(-s * 0.07, -0.07, 0), "121215", 0.4); var k := "schale" + farbe; if not stoffe.has(k): var m := StandardMaterial3D.new(); m.albedo_color = Color(farbe); m.roughness = 0.18; stoffe[k] = m
	var o := MeshInstance3D.new(); var b := SphereMesh.new(); b.radius = 0.5; b.height = 1; b.radial_segments = 14; b.rings = 7; b.is_hemisphere = false; o.mesh = b; o.material_override = stoffe[k]; o.scale = Vector3(0.21, 0.145, 0.15); o.position = p; g.add_child(o); _kiste(g, Vector3(0.165, 0.1, 0.02), p + Vector3(0, 0, -0.062), "8a97a4", 0.05)
static func _kiste(g: Node3D, gr: Vector3, p: Vector3, farbe: String, rauh: float, licht := 0.0) -> void:
	var k := "%s %s %s" % [farbe, rauh, licht]; if not stoffe.has(k): var m := StandardMaterial3D.new(); m.albedo_color = Color(farbe); m.roughness = rauh; m.metallic_specular = 0.4; m.emission_enabled = licht > 0; m.emission = Color(farbe); m.emission_energy_multiplier = licht; stoffe[k] = m
	var o := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = gr; o.mesh = b; o.material_override = stoffe[k]; o.position = p; g.add_child(o)
