class_name Festival extends Node3D
# Festivalgelaende auf dem Flugplatz: sieben Buehnen, Menschenmenge, Essensmeile, Riesenrad, Feuerwerk
const FEST := [[-62, 66, 6.0], [0, -34, 3.4]] # runde Hindernisse: Riesenrad, Technikturm
const SZENEN := {"kaefig": [Vector2(0, -82), 0.0, "KÄFIG STAGE"], "zirkus": [Vector2(-128, 6), PI / 2, "ZIRKUS FLOOR"], "container": [Vector2(124, -36), -PI / 2, "CONTAINER YARD"], "hangar": [Vector2(-74.95, -422.43), 0.0, "MUSIK DIE MICH ANTREIBT"], "jubel": [Vector2(-240, 28), PI / 2, "JUBILÄUM 2027"], "rhein": [Vector2(-104, -138), PI / 2, "RHEINAUDIO STAGE"], "bunker": [Vector2(88, -162), -PI / 2, "BUNKER"]}
var stufe := 1; var fern: Array[MeshInstance3D] = []; var szenen := {}; var rad := Node3D.new(); var kabinen: Array[MeshInstance3D] = []; var knall := -9.0; var tor: MeshInstance3D; var raketen: Array[Dictionary] = []; var naechste := 0.0; var fahnen: Array[Node3D] = []
static var fan := {}
func _init(st: int) -> void:
	stufe = st; _riesenrad(); _gelaende()
	for id: String in SZENEN: _szene(id)
	_feuerwerk(); _riese()
static func rahmen(id: String) -> Transform3D:
	if id == "hangar": return Hallen.rahmen(10)
	var s: Array = SZENEN[id]; var y := -99.0; var b := Basis(Vector3.UP, s[1])
	for x: float in [-22, 0, 22]: for z: float in [-10, 0, 10]: var p := b * Vector3(x, 0, z); y = maxf(y, Geo.ground(s[0].x + p.x, s[0].y + p.z))
	return Transform3D(b, Vector3(s[0].x, y, s[0].y))
static func block(t: Transform3D, x0: float, x1: float, z0: float, z1: float, h: float) -> void: # festes Rechteck
	var P := []; for q: Vector2 in [Vector2(x0, z0), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1)]: var p := t * Vector3(q.x, 0, q.y); P.append(Vector2(p.x, p.z))
	var m := t * Vector3((x0 + x1) / 2, 0, (z0 + z1) / 2); Geo.koerper(Vector2(m.x, m.z), h, t.origin.y, P)
var riese: Koloss; var maulfeuer: Array[MeshInstance3D] = []; var augen: Array[MeshInstance3D] = []; var rauch_t := 0.0
func _riese() -> void: # 47 Meter hoher Kaefig-Affe hinter der Hauptbuehne, tanzt im Takt
	var y := Geo.ground(0, -118); riese = Koloss.new("affe"); riese.scale = Vector3.ONE * 5.2; riese.position = Vector3(0, y, -118); add_child(riese)
	block(Transform3D(Basis(), Vector3(0, y, -118)), -10, 10, -6, 7, 17)
	for e: float in [-0.21, 0.21]: var l := Bau.strahl(Color("#40d8ff")); l.position = Vector3(e, 0.2, 0.72); l.rotation.x = PI / 2 + 0.25; l.scale = Vector3(0.5, 0.9, 0.5); riese.kopf.add_child(l); augen.append(l)
	for i in 3: var f := QuadMesh.new(); f.size = Vector2(1.6, 4.2); var m := Bau.effekt(f, "flamme"); m.set_instance_shader_parameter("o", 50.0 + i * 9); m.position = Vector3(0, -0.1, 3.25); m.basis = Basis(Vector3.RIGHT, PI / 2) * Basis(Vector3.UP, i * PI / 3); riese.kopf.add_child(m); maulfeuer.append(m)
func _tanz(b: float, nacht: float, k: float) -> void:
	var o := riese; var ph := fposmod(b, 64); var s := sin(b * PI / 2); var h := 1 - k; o.steh(0, 0); o.beuge(0.3 + 0.22 * k); o.huefte.rotation = Vector3(0, s * 0.1, s * 0.035); o.brust.rotation = Vector3(0.12 + 0.14 * k, -s * 0.16, -s * 0.05); o.kopf.rotation = Vector3(-0.1 + 0.42 * k, s * 0.12, 0)
	if finale > 0 or ph < 16: for i in 2: o.arme(i, 2.75 + 0.2 * h, 0.35 + 0.22 * s * (1 if i else -1), 0.25 + 0.3 * k) # Haende hoch
	elif ph < 32: for i in 2: var p := k if (floori(b) + i) % 2 == 0 else 0.0; o.arme(i, 1.7 + 1.1 * p, 0.25, 1.5 - 1.2 * p) # Faeuste abwechselnd
	elif ph < 48: for i in 2: var p := pow(1 - fposmod(b * 2 + i * 0.5, 1), 2.0); o.arme(i, 0.75, 0.55, 1.9 + 0.35 * p); o.elle[i].rotation.y = (1 if i else -1) * -0.95 # Brust trommeln
	else: o.arme(0, 1.2 + 0.5 * h, 0.9, 0.7); o.arme(1, 2.6 + 0.3 * k, 0.15, 0.4)
	var q := b - knall; var p := clampf(minf(q * 2.0, (3.2 - q) * 1.2), 0, 1) if q > 0 else 0.0; o.maul(maxf(0.2 * k, p)); for m in maulfeuer: m.visible = p > 0.02; m.set_instance_shader_parameter("p", p)
	for l in augen: l.visible = nacht > 0.3; l.set_instance_shader_parameter("a", 0.25 + 0.35 * k)
func _licht(s: Dictionary, p: Vector3, c: Color, vorn: bool, lang := 1.0) -> void: (s.vorn if vorn else s.hinten).append([p, Vector3(0.8, lang, 0.8), Bau.lin(c)])
func _laser(s: Dictionary, p: Vector3, n: int, c: Color, breit: float, tief: float, ab: int) -> void:
	s.laser.append([p, n, breit, tief, ab, Bau.lin(c)])
func _buendel(s: Dictionary) -> void: # alle Strahler und alle Laser einer Buehne in je einem Zeichenaufruf
	var nl := 0; for l: Array in s.laser: nl += l[1]
	Bau.strahl(Color.WHITE); var lm := BoxMesh.new(); lm.size = Vector3(0.045, 0.045, 70)
	for e: Array in [["strahlen", Bau.kegel, "strahl", s.hinten.size() + s.vorn.size()], ["laserbund", lm, "laser_", nl]]:
		if e[3] == 0: continue
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = e[1]; mm.instance_count = e[3]; mm.custom_aabb = AABB(Vector3(-85, -30, -85), Vector3(170, 120, 170)); var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if not Bau.stoffe.has(e[0]): var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % e[0]); Bau.stoffe[e[0]] = m
		o.material_override = Bau.stoffe[e[0]]; s.g.add_child(o); s[e[2]] = mm
func _wand(s: Dictionary, p: Vector3, gr: Vector2, art: float, dreh := 0.0) -> void:
	var f := QuadMesh.new(); f.size = gr; var m := MeshInstance3D.new(); m.mesh = f; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var ma := ShaderMaterial.new(); ma.shader = load("res://shaders/leinwand.gdshader"); ma.set_shader_parameter("s", art); ma.set_shader_parameter("r", gr); m.material_override = ma; m.position = p; m.rotation.y = dreh; s.g.add_child(m)
func _flamme(s: Dictionary, p: Vector3, gr := 1.0) -> void: var f := QuadMesh.new(); f.size = Vector2(4, 8) * gr; var m := Bau.effekt(f, "flamme"); m.position = p + Vector3(0, 4 * gr, 0); m.set_instance_shader_parameter("o", s.feuer.size() * 7.3); s.g.add_child(m); s.feuer.append(m)
func _dj(s: Dictionary, q: Quader, p: Vector3, look: String) -> void:
	q.kiste(Vector3(4.4, 1.05, 1.0), p + Vector3(0, 0.52, 0.9), "121216", 0.4); q.kiste(Vector3(4.2, 0.85, 0.04), p + Vector3(0, 0.5, 1.42), "ff3018", 0.4, -2.2); for x: float in [-1.35, -0.45, 0.45, 1.35]: q.kiste(Vector3(0.75, 0.1, 0.62), p + Vector3(x, 1.1, 0.85), "2a2a30", 0.3); q.kiste(Vector3(0.4, 0.02, 0.4), p + Vector3(x, 1.16, 0.85), "30c8ff" if x < 0 else "ffb020", 0.3, 1.6)
	var d := Affe.new(look); d.position = p; s.g.add_child(d); s.dj.append(d); var l := OmniLight3D.new(); l.light_color = Color(1, 0.35, 0.12); l.omni_range = 16; l.position = p + Vector3(0, 3, 4); s.g.add_child(l); s.licht.append(l)
func _boxen(q: Quader, p: Vector3, n: int, neig := 0.05) -> void: # gebogenes Line-Array
	var y := p.y; var z := p.z; var w := 0.0
	for i in n: q.kiste(Vector3(1.5, 0.52, 0.8), Vector3(p.x, y, z), "17171b", 0.75, 0, 0, Basis(Vector3.RIGHT, w)); q.kiste(Vector3(1.4, 0.42, 0.02), Vector3(p.x, y, z + 0.41), "26262b", 0.9, 0, 0, Basis(Vector3.RIGHT, w)); y -= 0.55; z -= sin(w) * 0.5; w += neig
func _gitter(q: Quader, a: Vector3, b: Vector3, h := 1.15, boden := true) -> void: # Absperrung
	var n := maxi(1, roundi(a.distance_to(b) / 2.4)); var w := atan2(b.x - a.x, b.z - a.z) + PI / 2
	for i in n:
		var m := a.lerp(b, (i + 0.5) / n); if boden: var W := q.T * m; m.y += Geo.ground(W.x, W.z) - q.T.origin.y - a.y
		q.kiste(Vector3(2.3, h - 0.25, 0.03), m + Vector3(0, h / 2, 0), "8d949c", 0.5, 0, 5, Basis(Vector3.UP, w)); q.kiste(Vector3(2.36, 0.06, 0.06), m + Vector3(0, h, 0), "aab2ba", 0.35, 0, 0, Basis(Vector3.UP, w)); q.kiste(Vector3(2.36, 0.06, 0.06), m + Vector3(0, 0.18, 0), "aab2ba", 0.35, 0, 0, Basis(Vector3.UP, w))
func _szene(id: String) -> void:
	var T := rahmen(id); var g := Node3D.new(); g.transform = T; add_child(g); var s := {g = g, hinten = [], vorn = [], laser = [], feuer = [], dj = [], licht = [], menge = [], kegel = [], id = id, o = Vector2(T.origin.x, T.origin.z)}; szenen[id] = s; var q := Quader.new(); q.T = T; q.T = Transform3D(); var qq := q
	match id:
		"kaefig":
			var B := 30.0; block(T, -B, B, -12, 7, 15); qq.kiste(Vector3(B * 2, 1.9, 18), Vector3(0, 0.95, -3), "141418", 0.7); qq.kiste(Vector3(B * 2, 0.08, 18), Vector3(0, 1.92, -3), "2b2b30", 0.5); qq.kiste(Vector3(B * 2, 1.5, 0.06), Vector3(0, 0.95, 6.04), "8a1218", 0.6, -0.8)
			for x: float in [-29, -14.5, 14.5, 29]: for z: float in [-10.5, 5]: qq.traverse(Vector3(x, 0, z), Vector3(x, 16.5, z), 0.9)
			for z: float in [-10.5, 5]: qq.traverse(Vector3(-29, 16.5, z), Vector3(29, 16.5, z), 0.9)
			for x: float in [-29, -14.5, 0, 14.5, 29]: qq.traverse(Vector3(x, 16.5, -10.5), Vector3(x, 16.5, 5), 0.7)
			qq.kiste(Vector3(61, 0.15, 18.5), Vector3(0, 17.3, -2.8), "101014", 0.8); qq.kiste(Vector3(61, 1.6, 0.1), Vector3(0, 17.2, 6.4), "141418", 0.6)
			for i in 23: # riesiger Affenkaefig aus Leuchtstaeben
				var w := (i - 11) / 11.0 * 1.42; var a := Vector3(sin(w) * 12.5, 1.95, cos(w) * 7.0 - 8.5); var o := Vector3(a.x, 10.0, a.z); if absf(w) > 0.42: qq.rohr(a, o, 0.14, 0.14, "d8a020", 0.25, 6, -0.5)
				var vor := o; for k in range(1, 7): var h := k / 6.0 * PI / 2; var n := Vector3(sin(w) * 12.5 * cos(h), 10 + sin(h) * 5.4, cos(w) * 7.0 * cos(h) - 8.5); qq.rohr(vor, n, 0.14, 0.14, "d8a020", 0.25, 6, -0.5, false); vor = n
			for y: float in [10.0]: for i in 22: var a := (i - 11) / 11.0 * 1.42; var b := (i - 10) / 11.0 * 1.42; qq.stab(Vector3(sin(a) * 12.5, y, cos(a) * 7 - 8.5), Vector3(sin(b) * 12.5, y, cos(b) * 7 - 8.5), 0.36, "ff2818", 0.4, -3.0)
			var st := Affe.new("classic", false); st.scale = Vector3.ONE * 5.4; st.position = Vector3(0, 1.0, -8.6); st.arms(0, -1.7, 0, -1.7); st.elbow(0.5, 0.5); g.add_child(st); s.statue = st
			_dj(s, qq, Vector3(0, 1.95, 1.5), "shades"); for x: float in [-1.0, 1.0]: _wand(s, Vector3(x * 21.7, 9.2, -2.4), Vector2(13.4, 12.2), 0.0 if x < 0 else 1.0); _boxen(qq, Vector3(x * 27.5, 15.4, 7.2), 13); _boxen(qq, Vector3(x * 15.5, 15.4, 6.6), 8)
			for i in 20: qq.kiste(Vector3(1.4, 1.5, 1.1), Vector3(-27 + i * 2.84, 0.76, 7.9), "101013", 0.8); qq.kiste(Vector3(1.1, 1.1, 0.03), Vector3(-27 + i * 2.84, 0.76, 8.46), "2a2a30", 0.95)
			_gitter(qq, Vector3(-32, 0, 11.5), Vector3(32, 0, 11.5)); block(T, -32, 32, 11.2, 11.8, 1.2)
			for i in 14: _licht(s, Vector3(-26 + i * 4, 2.1, -9.6), Bau.ROT if i % 2 else Bau.GELB, false, 1.5)
			for i in 12: _licht(s, Vector3(-27.5 + i * 5, 16.0, 5.4), Color("#fff0d0") if i % 2 else Bau.ROT, true, 1.25)
			for x: float in [-1.0, 1.0]: _laser(s, Vector3(x * 14.5, 14.8, 5.5), 10, Color.RED if x < 0 else Color("#18ff9a"), 1.5, 0.16, 8); _laser(s, Vector3(x * 6, 9, 5.5), 4, Color("#ff2010"), 0.8, 0.2, 20)
			for x: float in [-22, -13, 13, 22]: _flamme(s, Vector3(x, 1.95, 5.2), 1.15)
			_menge(s, -29, 29, 13, 78, 1.0, func(p: Vector3) -> bool: return Vector2(p.x, p.z - 48).length() > 5.5 and absf(p.x) > 1.6)
			var tq := Vector3(0, 0, 48); for x: float in [-2.6, 2.6]: for z: float in [-2, 2]: qq.traverse(tq + Vector3(x, 0, z), tq + Vector3(x, 6.6, z), 0.4)
			qq.kiste(Vector3(6, 0.2, 4.8), tq + Vector3(0, 2.6, 0), "1a1a1e", 0.6); qq.kiste(Vector3(6.6, 0.2, 5.4), tq + Vector3(0, 6.7, 0), "1a1a1e", 0.6); qq.kiste(Vector3(5.6, 1.0, 0.1), tq + Vector3(0, 3.2, -2.3), "26262b", 0.6); qq.kiste(Vector3(4.4, 0.7, 0.9), tq + Vector3(0, 3.1, -1.4), "2f3036", 0.4); qq.kiste(Vector3(4.2, 0.03, 0.7), tq + Vector3(0, 3.47, -1.4), "30a0ff", 0.3, 0.9)
		"zirkus":
			var R := 23.0; var z0 := 14.0; block(T, -9, 9, -7, 1, 9); qq.kiste(Vector3(18, 1.4, 8), Vector3(0, 0.7, -3), "3a1a1c", 0.7, 0, 3); _dj(s, qq, Vector3(0, 1.4, -2.6), "circus"); _wand(s, Vector3(0, 5.6, -6.6), Vector2(16, 7), 2.0); for x: float in [-1.0, 1.0]: _boxen(qq, Vector3(x * 9.6, 8.2, 0.6), 7); for k in 3: qq.kiste(Vector3(1.6, 1.4, 1.1), Vector3(x * 9.6, 0.7 + k * 1.42, 1.2), "141418", 0.8)
			var zelt := SurfaceTool.new(); zelt.begin(Mesh.PRIMITIVE_TRIANGLES); var N := 48; var RY := [[0.0, 19.0], [3.0, 15.6], [9.0, 11.2], [16.0, 8.0], [R, 6.0], [R + 0.3, 5.2]]
			for r: Array in RY: for i in N + 1: var w := i * TAU / N; zelt.set_uv(Vector2(i / float(N) * 24, r[0] / R)); zelt.add_vertex(Vector3(sin(w) * r[0], r[1] - 0.35 * absf(sin(w * 12)) * r[0] / R, z0 + cos(w) * r[0]))
			for j in RY.size() - 1: for i in N: var u := j * (N + 1) + i; for k: int in [u, u + 1, u + N + 1, u + 1, u + N + 2, u + N + 1]: zelt.add_index(k)
			zelt.generate_normals(); var zm := MeshInstance3D.new(); zm.mesh = zelt.commit(); var m := ShaderMaterial.new(); m.shader = load("res://shaders/plane.gdshader"); zm.material_override = m; g.add_child(zm)
			var l := []
			for i in 24: var w := i * TAU / 24; var a := Vector3(sin(w) * R, 0, z0 + cos(w) * R); var gy := Geo.ground((T * a).x, (T * a).z) - T.origin.y; qq.stab(a + Vector3(0, gy, 0), a + Vector3(0, 5.9, 0), 0.14, "c8a040", 0.4); qq.stab(a + Vector3(0, 5.9, 0), Vector3(sin(w) * (R + 5), gy, z0 + cos(w) * (R + 5)), 0.03, "d8d0c0"); for k in 3: l.append([a + Vector3(sin(w + 0.0), 0, 0) * 0 + Vector3(0, 5.3 - k * 0.0, 0).rotated(Vector3.UP, 0) + (Vector3(sin(w + k * 0.087), 0, cos(w + k * 0.087)) - Vector3(sin(w), 0, cos(w))) * R, [Bau.GELB, Bau.ROT, Bau.WEISS][k], i * 0.2 + k])
			for i in 8: for k in range(1, 9): var w := i * TAU / 8; var t := k / 9.0; l.append([Vector3(sin(w) * R * t, 18.2 - 11.6 * pow(t, 0.62), z0 + cos(w) * R * t), Bau.GELB, k * 0.25])
			for a: Vector3 in [Vector3(-8, 0, z0), Vector3(8, 0, z0)]: qq.traverse(a, a + Vector3(0, 13.6, 0), 0.6, "c8a040"); block(T, a.x - 0.5, a.x + 0.5, a.z - 0.5, a.z + 0.5, 13)
			g.add_child(Bau.birnen(l, 0.75)); for i in 8: _licht(s, Vector3(-8 + i * 2.3, 1.6, -5.8), [Bau.ROT, Bau.GELB, Color("#40a0ff"), Color("#c040ff")][i % 4], false, 0.7)
			for i in 6: _licht(s, Vector3(sin(i * 1.05) * 8, 12.4, z0 + cos(i * 1.05) * 8), [Bau.GELB, Color("#ff40a0"), Bau.WEISS][i % 3], true, 0.55)
			_menge(s, -19, 19, 4, 32, 0.9, func(p: Vector3) -> bool: return Vector2(p.x, p.z - z0).length() < 20 and absf(absf(p.x) - 8) + absf(p.z - z0) > 2)
		"container":
			var F := ["b03a24", "2a5c8a", "c8921a", "3c6b48", "8a8d90", "7a2430"]; var c := func(p: Vector3, w: float, f: int) -> void: qq.kiste(Vector3(12.2, 2.6, 2.44), p, F[f], 0.55, 0, 1, Basis(Vector3.UP, w)); qq.kiste(Vector3(12.3, 0.14, 2.54), p + Vector3(0, 1.28, 0), F[f], 0.5, 0, 0, Basis(Vector3.UP, w)); qq.kiste(Vector3(12.3, 0.14, 2.54), p - Vector3(0, 1.26, 0), "2a2a2c", 0.5, 0, 0, Basis(Vector3.UP, w))
			for k in 3: c.call(Vector3(-6.3, 1.32 + k * 2.62, -3), 0.0, k); c.call(Vector3(6.3, 1.32 + k * 2.62, -3), 0.0, (k + 3) % 6)
			c.call(Vector3(0, 9.2, -3), 0.0, 1); block(T, -12.6, 12.6, -4.3, -1.7, 8)
			for x: float in [-1.0, 1.0]:
				for k in 3: for j in 2: var p := T * Vector3(x * 21, 0, 6 + k * 13.5); c.call(Vector3(x * 21, Geo.ground(p.x, p.z) - T.origin.y + 1.32 + j * 2.62, 6 + k * 13.5), PI / 2, (k + j * 2 + (3 if x > 0 else 0)) % 6)
				block(T, x * 21 - 1.3, x * 21 + 1.3, -0.5, 39.5, 5.2); _boxen(qq, Vector3(x * 10.5, 7.6, -1.2), 6); for k in 2: qq.kiste(Vector3(2.6, 1.3, 1.2), Vector3(x * 9, 0.65 + k * 1.32, -0.9), "141418", 0.8)
				for k in 4: qq.stab(Vector3(x * 19.6, 5.6, 1 + k * 10), Vector3(x * 19.6, 5.6, 9 + k * 10), 0.12, "18e8ff" if k % 2 else "ff2a9a", 0.3, -4.5)
			qq.kiste(Vector3(9, 1.8, 4), Vector3(0, 0.9, 0.4), "26282c", 0.7, 0, 1); block(T, -4.5, 4.5, -1.7, 2.4, 1.8); _dj(s, qq, Vector3(0, 1.8, 0.1), "nova"); _wand(s, Vector3(0, 6.6, -1.6), Vector2(11, 3.6), 3.0)
			for i in 5: qq.stab(Vector3(-12 + i * 6, 10.6, -1.7), Vector3(-9 + i * 6, 5.2, -1.7), 0.14, "ff2a9a" if i % 2 else "18e8ff", 0.3, -5.0)
			for i in 8: _licht(s, Vector3(-11 + i * 3.1, 10.7, -2.6), [Color("#18e8ff"), Color("#ff2a9a")][i % 2], i > 3, 1.1)
			_laser(s, Vector3(0, 10.9, -2), 12, Color("#18e8ff"), 2.0, 0.22, 4); for x: float in [-7, 7]: _flamme(s, Vector3(x, 1.8, 1.5), 0.8)
			_menge(s, -17, 17, 5, 36, 0.9, Callable())
		"hangar":
			var h := Hangar.new(self, s, qq, T); g.add_child(h); s.halle = h
		"jubel": # Jubilaeumsbuehne: Strahlenkranz, goldener Gorilla, runde Leinwand
			block(T, -24, 24, -9, 6, 10); qq.kiste(Vector3(48, 1.8, 15), Vector3(0, 0.9, -1.5), "141418", 0.7); qq.kiste(Vector3(48, 1.4, 0.06), Vector3(0, 0.9, 6.04), "8a1218", 0.6, -1.0); qq.kiste(Vector3(48.4, 0.12, 15.4), Vector3(0, 1.8, -1.5), "2b2b30", 0.5)
			for i in 25:
				var w := (i - 12) / 12.0 * 1.5; var r0 := 9.0; var r1 := 19.0 + 3.0 * float(i % 2); var c := Vector3(0, 3.5, -7.5); qq.stab(c + Vector3(sin(w) * r0, cos(w) * r0, 0), c + Vector3(sin(w) * r1, cos(w) * r1, 0), 0.34, "ffb80a" if i % 2 else "ff3018", 0.3, -4.5)
			for k in 18:
				var a := (k - 9) / 9.0 * PI / 2; var b := (k - 8) / 9.0 * PI / 2
				for r: Array in [[21.0, 4.5, 0.8], [9.0, -7.3, 0.5]]: qq.traverse(Vector3(sin(a) * r[0], 2.2 + cos(a) * r[0], r[1]), Vector3(sin(b) * r[0], 2.2 + cos(b) * r[0], r[1]), r[2], "d8a020" if r[0] < 10 else "9aa0a6")
				if k % 3 == 0: qq.traverse(Vector3(sin(a) * 21, 2.2 + cos(a) * 21, 4.5), Vector3(sin(a) * 21, 2.2 + cos(a) * 21, -7.3), 0.5)
			_wand(s, Vector3(0, 7.6, -7.6), Vector2(16, 11), 2.0); for x: float in [-1.0, 1.0]: _wand(s, Vector3(x * 16.5, 6.4, -4.4), Vector2(7, 9), 1.0 + x, -x * 0.35); _boxen(qq, Vector3(x * 22, 13.5, 6.2), 12); _boxen(qq, Vector3(x * 12, 17.0, 5.4), 7)
			var st := Affe.new("gold", false); st.scale = Vector3.ONE * 4.4; st.position = Vector3(0, 1.8, -5.2); st.arms(0, -1.7, 0, -1.7); st.elbow(0.4, 0.4); g.add_child(st); s.statue = st; _dj(s, qq, Vector3(0, 1.8, 2.0), "super"); _dj(s, qq, Vector3(-7, 1.8, 2.4), "lena"); _dj(s, qq, Vector3(7, 1.8, 2.4), "malik")
			for i in 14: qq.kiste(Vector3(1.4, 1.5, 1.1), Vector3(-21 + i * 3.23, 0.76, 7.4), "101013", 0.8); qq.kiste(Vector3(1.1, 1.1, 0.03), Vector3(-21 + i * 3.23, 0.76, 7.96), "2a2a30", 0.95)
			_gitter(qq, Vector3(-25, 0, 10.5), Vector3(25, 0, 10.5)); block(T, -25, 25, 10.2, 10.8, 1.2)
			for i in 14: _licht(s, Vector3(-19.5 + i * 3, 2.0, -6.4), [Bau.GELB, Bau.ROT, Bau.WEISS][i % 3], false, 1.5)
			for i in 11: var w := (i - 5) / 5.0 * 1.2; _licht(s, Vector3(sin(w) * 21, 1.8 + cos(w) * 21, 4.5), Bau.GELB if i % 2 else Color("#fff0d0"), true, 1.2)
			for x: float in [-14, 0, 14]: _laser(s, Vector3(x, 2.4 if x else 20.0, 4.8), 9, Color("#ffb020") if x else Color("#18ff9a"), 1.7, -0.25 if x else 0.2, 4 if x else 12)
			for x: float in [-20, -15, -10, 10, 15, 20]: _flamme(s, Vector3(x, 1.8, 5.0), 1.25)
			_menge(s, -25, 25, 12, 62, 0.95, func(p: Vector3) -> bool: return absf(p.x) > 1.6)
		"rhein": # RheinAudio: Pegelwand in Blau
			block(T, -16, 16, -6, 5, 10); qq.kiste(Vector3(32, 1.6, 11), Vector3(0, 0.8, -0.5), "0c141e", 0.6); qq.kiste(Vector3(32, 1.1, 0.06), Vector3(0, 0.8, 5.04), "1a6aa8", 0.5, -0.9)
			for i in 33: var x := (i - 16) * 0.96; var h := 3.0 + 6.2 * absf(sin(i * 0.62) * cos(i * 0.23)) + 1.2 * float(i % 3); qq.kiste(Vector3(0.62, h, 0.3), Vector3(x, 1.6 + 5.0, -5.4), "38b8ff" if i % 2 else "c8f0ff", 0.3, -3.2)
			for x: float in [-15.6, 15.6]: for z: float in [-5.6, 4.6]: qq.traverse(Vector3(x, 0, z), Vector3(x, 12.4, z), 0.6)
			for z: float in [-5.6, 4.6]: qq.traverse(Vector3(-15.6, 12.4, z), Vector3(15.6, 12.4, z), 0.6)
			qq.kiste(Vector3(33, 0.14, 12), Vector3(0, 12.9, -0.5), "0e1016", 0.8); for x: float in [-1.0, 1.0]: _wand(s, Vector3(x * 11.4, 6.6, -4.6), Vector2(7, 7.4), 1.0, -x * 0.2); _boxen(qq, Vector3(x * 14.4, 11.6, 5.4), 9); for k in 3: qq.kiste(Vector3(1.7, 1.4, 1.1), Vector3(x * (9.0 + k * 1.9), 0.72, 6.0), "101013", 0.8)
			_dj(s, qq, Vector3(0, 1.6, 0.6), "storm"); _dj(s, qq, Vector3(5.4, 1.6, 0.8), "mia"); _gitter(qq, Vector3(-17, 0, 9), Vector3(17, 0, 9)); block(T, -17, 17, 8.7, 9.3, 1.2)
			for i in 10: _licht(s, Vector3(-13.5 + i * 3, 1.8, -4.6), Color("#40b8ff") if i % 2 else Bau.WEISS, false, 1.1)
			for i in 8: _licht(s, Vector3(-14 + i * 4, 12.0, 4.6), Color("#3090ff") if i % 2 else Bau.WEISS, true, 0.95)
			for x: float in [-8, 8]: _laser(s, Vector3(x, 11.6, 4.4), 8, Color("#20a0ff"), 1.5, 0.2, 4)
			for x: float in [-13, 13]: _flamme(s, Vector3(x, 1.6, 4.2), 0.9)
			_menge(s, -20, 20, 10.5, 48, 0.85, Callable())
		"bunker": # alter Flugzeugbunker: Betontonne mit Erde drauf
			var R := 9.5; var len := 24.0
			for k in 16:
				var a := (k - 8) / 8.0 * PI / 2; var b := (k - 7) / 8.0 * PI / 2; var p := Vector3(sin(a) * R, cos(a) * 7.6, 0); var n := Vector3(sin(b) * R, cos(b) * 7.6, 0); var m := (p + n) / 2; var w := atan2(n.y - p.y, n.x - p.x)
				qq.kiste(Vector3(p.distance_to(n) + 0.12, 0.8, len), m + Vector3(0, 0, 4) + Vector3(-sin(w), cos(w), 0) * 0.4, "8a8880", 0.95, 0, 2, Basis(Vector3.BACK, w)); if k % 2 == 0: qq.kiste(Vector3(p.distance_to(n) * 1.8, 0.1, 0.24), m * 0.985 + Vector3(0, 0, 14 - k), "ff2010", 0.3, -3.5, 0, Basis(Vector3.BACK, w))
			for i in 6: for x: float in [-1.0, 1.0]: qq.kiste(Vector3(0.08, 0.08, 20), Vector3(x * (R - 0.3 - i * 0.08), 0.6 + i * 0.9, 4), "ff2010" if i % 2 else "ffffff", 0.3, -2.6)
			qq.kiste(Vector3(R * 2, 7.6, 0.7), Vector3(0, 3.8, -7.8), "76746c", 0.95, 0, 2); qq.kiste(Vector3(12, 1.2, 4), Vector3(0, 0.6, -5.2), "17171b", 0.7); _dj(s, qq, Vector3(0, 1.2, -5.0), "rave"); _wand(s, Vector3(0, 4.4, -7.3), Vector2(13, 4.6), 4.0)
			for x: float in [-1.0, 1.0]: block(T, x * R - 0.9, x * R + 0.9, -8, 16, 7); for k in 3: qq.kiste(Vector3(1.6, 1.3, 1.1), Vector3(x * 7.0, 0.66 + k * 1.32, -4.4), "101013", 0.8); qq.kiste(Vector3(1.2, 1.0, 0.03), Vector3(x * 7.0, 0.66 + k * 1.32, -3.84), "2c2c32", 0.95)
			block(T, -R, R, -8.4, -7.4, 7); block(T, -6, 6, -7.4, -3.2, 1.2); for i in 6: _licht(s, Vector3(-6 + i * 2.4, 6.4, 1 + (i % 3) * 4), Bau.ROT if i % 2 else Bau.WEISS, true, 0.42)
			for z: float in [2, 9]: _laser(s, Vector3(0, 6.6, z), 7, Color.RED, 1.8, 0.5, 0)
			for i in 2: var l := OmniLight3D.new(); l.omni_range = 18; l.light_color = Color(1, 0.12, 0.06); l.position = Vector3(0, 5, 1 + i * 9); g.add_child(l); s.licht.append(l)
			_menge(s, -7.6, 7.6, -2, 15, 1.1, func(p: Vector3) -> bool: return absf(p.x) > 1.0); _menge(s, -14, 14, 18, 40, 0.35, Callable())
	if id != "hangar":
		var schild := Bau.schild(SZENEN[id][2], {"kaefig": 20.0, "zirkus": 12.0, "container": 11.0, "jubel": 17.0, "rhein": 14.0, "bunker": 8.0}[id], {"container": Color("#14141c"), "rhein": Color("#0c2a48"), "bunker": Color("#17171b")}.get(id, Color("#8a1218")), false)
		schild.position = {"kaefig": Vector3(0, 17.3, 6.6), "zirkus": Vector3(0, 10.2, -6.4), "container": Vector3(0, 9.2, -1.6), "jubel": Vector3(0, 21.6, 5.2), "rhein": Vector3(0, 12.6, 5.6), "bunker": Vector3(0, 9.6, 16.2)}[id]; g.add_child(schild)
	g.add_child(qq.bau(1100)); _buendel(s); Quader.sammle(g)
# Menschenmenge: leichte Affen, die im Shader tanzen
static func tanz_netz(form: String, st: String) -> ArrayMesh: # Netz mit den zwei staerksten Knochen je Punkt, fuer Taenze im Shader
	var F := Form.lade(form); var a := F._felder(st); var K: PackedInt32Array = a[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]; var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: int = V.size(); var c := PackedByteArray(); c.resize(n * 4); var G := Affe.gelenke(form)
	for i in n: # die zwei staerksten Knochen, ihr Verhaeltnis und wie weit der Punkt Richtung Hand liegt
		var q := [0, 1, 2, 3]; q.sort_custom(func(x: int, y: int) -> bool: return W[i * 4 + x] > W[i * 4 + y]); var w0 := W[i * 4 + q[0]]; var w1 := W[i * 4 + q[1]]; var b0 := K[i * 4 + q[0]]
		c[i * 4] = b0; c[i * 4 + 1] = K[i * 4 + q[1]]; c[i * 4 + 2] = roundi(255 * w0 / maxf(0.001, w0 + w1)); c[i * 4 + 3] = int(255 * clampf((V[i].distance_to(G[b0]) - 0.24) * 6, 0, 1)) if b0 in [Affe.FOREL, Affe.FORER] else 0
	a[Mesh.ARRAY_BONES] = null; a[Mesh.ARRAY_WEIGHTS] = null; a[Mesh.ARRAY_CUSTOM0] = c; var netz := ArrayMesh.new(); netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); return netz
static func fan_netz(form: String, st: String) -> Array: # Netz und Material je Figur und Stufe
	if fan.has(form + st): return fan[form + st]
	var F := Form.lade(form); var netz := tanz_netz(form, st)
	var L: Array[Image] = []
	for id: String in Bau.D.looks:
		if F.hat(st + id): var im := F.bild(st + id).get_image(); im.convert(Image.FORMAT_RGBA8); L.append(im) # Bilder ohne Maske kommen ohne Alpha an
	var ta := Texture2DArray.new(); ta.create_from_images(L); var menge_mat := ShaderMaterial.new(); menge_mat.shader = load("res://shaders/menge.gdshader"); menge_mat.set_shader_parameter("lagen", ta); menge_mat.set_shader_parameter("grund", Color(F.kopf.hemd if F.kopf.get("hemd", "") else "808080", 0.0 if form == "affe" else 1.0)); menge_mat.set_shader_parameter("relief", F.bild(st + "rel")); menge_mat.set_shader_parameter("tanz", Affe.tanz_bild(form)); fan[form + st] = [netz, menge_mat, L.size()]; return fan[form + st]
func _menge(s: Dictionary, x0: float, x1: float, z0: float, z1: float, dicht: float, frei: Callable) -> void:
	var T: Transform3D = s.g.transform; var ziel: float = [0.14, 0.34, 0.72][stufe] * dicht; var breit := 14.0 if stufe == 0 else 28.0; var nx := maxi(1, roundi((x1 - x0) / breit)); var nz := maxi(1, roundi((z1 - z0) / breit))
	var fern_ := {}
	for i in nx:
		for j in nz:
			var l := []; var bx := (x1 - x0) / nx; var bz := (z1 - z0) / nz; var d := ziel * lerpf(1.35, 0.55, j / maxf(1, nz - 1))
			for k in int(bx * bz * d): var p := Vector3(x0 + (i + randf()) * bx, 0, z0 + (j + randf()) * bz); if frei.is_null() or frei.call(p): var W := T * p; p.y = Geo.ground(W.x, W.z) - T.origin.y; l.append(p)
			if l.is_empty(): continue
			var gr := {}; var arten := Einwohner.FORMEN.slice(0, 5 if stufe == 0 else 13); if stufe == 0: arten.shuffle(); arten = arten.slice(0, 2)
			for p: Vector3 in l:
				var ar: String = arten.pick_random()
				if not gr.has(ar): gr[ar] = []
				gr[ar].append(p)
			for ar: String in gr: _gruppe(s, ar, gr[ar], fern_, "%s %d %d" % [ar, i * int(breit) / 42, j * int(breit) / 42])
	for k: String in fern_: _traube(s, k.get_slice(" ", 0), fern_[k][0], fern_[k][1], "n3")
const RUHIG := [6, 6, 6, 5, 11, 11, 8, 7, 12, 13, 1, 2, 9, 4]; const WILD := [10, 10, 10, 10, 4, 4, 0, 5, 9, 8, 8, 12, 3] # Taenze im ruhigen und im lauten Teil
func _gruppe(s: Dictionary, form: String, l: Array, sammel: Dictionary, key: String) -> void: # nah je Feld ein feines Netz, fern neun Felder zusammen ein leichtes
	var wo: Array[Transform3D] = []; var was: Array[Color] = []; var anz: int = fan_netz(form, "n2")[2]
	for k in l.size(): wo.append(Transform3D(Basis(Vector3.UP, PI + randf_range(-0.35, 0.35)).scaled(Vector3.ONE * (randf_range(0.7, 0.88) if form == "affe" else randf_range(0.76, 0.86))), l[k])); was.append(Color(randi() % anz if form == "affe" else Affe.hemd(form, randi() % 1000), randf(), RUHIG.pick_random() + 16 * WILD.pick_random(), float(randf() < 0.12)))
	_traube(s, form, wo, was, "n2"); if stufe == 2 and Form.lade(form).hat("n4v"): _traube(s, form, wo, was, "n4")
	if not sammel.has(key): sammel[key] = [[], []]
	sammel[key][0].append_array(wo); sammel[key][1].append_array(was)
func _traube(s: Dictionary, form: String, wo: Array, was: Array, st: String) -> void: # n4 ganz nah (nur PC), n2 nah, n3 fern und fuer alle Schatten
	var e := st == "n3"; var nah: float = [18.0, 30.0, 45.0][stufe] * (1.6 if Himmel.ultra else 1.0); var ganz := (11.0 if not Himmel.ultra else 24.0) if stufe == 2 and Form.lade(form).hat("n4v") else -1.0; var f := fan_netz(form, st); f[1].set_shader_parameter("grenze", Vector2(nah, 1e5) if e else Vector2(-1, ganz) if st == "n4" else Vector2(ganz, nah)); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.use_colors = true; mm.mesh = f[0]; mm.instance_count = wo.size()
	var mi := Vector3.ZERO; for k in wo.size(): mm.set_instance_transform(k, wo[k]); mm.set_instance_custom_data(k, was[k]); mm.set_instance_color(k, Color.WHITE); mi += (wo[k] as Transform3D).origin / wo.size()
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = f[1]; if e: o.visibility_range_end = [150.0, 260.0, 440.0][stufe]
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if stufe == 2 and e else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.g.add_child(o); s.menge.append(o)
	if e: o.set_meta("fern", true); return
	var r := 0.0; for T: Transform3D in wo: r = maxf(r, T.origin.distance_to(mi))
	o.custom_aabb = AABB(mi - Vector3(r + 2, 6, r + 2), Vector3(2 * r + 4, 14, 2 * r + 4)); mm.visible_instance_count = 0; o.visible = false; o.set_meta("wo", wo); nahe.append({o = o, wo = wo, was = was, mi = mi, r = r, weit = ganz if st == "n4" else nah})
# Feine Netze bekommen nur die Leute in Reichweite, sonst rechnet die Grafikkarte im Gedraenge Millionen Dreiecke umsonst
var nahe: Array[Dictionary] = []; var zeiger := 0; var spieler := Vector3.ZERO
func _naehe(P: Vector2) -> void:
	for _i in mini(nahe.size(), 40 + nahe.size() / 12):
		zeiger = (zeiger + 1) % nahe.size(); var h: Dictionary = nahe[zeiger]
		if not is_instance_valid(h.o):
			nahe.remove_at(zeiger); zeiger = 0
			if nahe.is_empty(): return
		elif (h.o as Node3D).is_inside_tree():
			var o: MultiMeshInstance3D = h.o; var p3: Vector3 = o.global_transform.affine_inverse() * Vector3(P.x, o.global_position.y, P.y); var p := Vector2(p3.x, p3.z); var d := p.distance_to(Vector2(h.mi.x, h.mi.z)); var w: float = h.weit + 5.0
			if d > h.r + w: o.visible = false; continue
			var mm := o.multimesh; var z := 0
			for k: int in h.wo.size(): var T: Transform3D = h.wo[k]; if Vector2(T.origin.x, T.origin.z).distance_to(p) < w: mm.set_instance_transform(z, T); mm.set_instance_custom_data(z, h.was[k]); z += 1
			mm.visible_instance_count = z; o.visible = z > 0
func _riesenrad() -> void:
	var F: Dictionary = Bau.D.ferris; var r := Bau.prop(F.base); r.position = Vector3(-62, 0, 66); r.scale = Vector3.ONE * 1.35; r.rotation.y = 0.9; add_child(r); rad.position.y = F.y; r.add_child(rad); Bau.prop(F.wheel, rad); var l := []
	for i in 84: var w := i / 84.0 * TAU; l.append([Vector3(cos(w) * 14, sin(w) * 14, 0.95), Bau.ROT if i % 3 else Bau.WEISS, i / 6.0])
	for i in 14: for j in range(1, 9): var w := i / 14.0 * TAU; l.append([Vector3(cos(w), sin(w), 0) * 14 * j / 9.0 + Vector3(0, 0, 0.95), Bau.GELB if i % 2 else Bau.ROT, j / 9.0])
	rad.add_child(Bau.birnen(l, 0.85)); for p: Vector3 in F.cabs: var c := Bau.netz(F.cab, "ding"); c.position = p; rad.add_child(c); kabinen.append(c)
func _bude(q: Quader, x: float, z: float, w: float, name_: String, f: String) -> void: # Verkaufsstand mit Markise und Theke
	var y := Geo.ground(x, z); var T := Transform3D(Basis(Vector3.UP, w), Vector3(x, y, z)); q.T = T; block(T, -2.6, 2.6, -1.4, 1.2, 3.2)
	q.kiste(Vector3(5.2, 3.0, 0.1), Vector3(0, 1.5, -1.35), f, 0.6, 0, 1); for s: float in [-1.0, 1.0]: q.kiste(Vector3(0.1, 3.0, 2.6), Vector3(s * 2.55, 1.5, -0.1), f, 0.6, 0, 1)
	q.kiste(Vector3(5.3, 0.12, 2.8), Vector3(0, 3.0, -0.1), "d8d4cc", 0.6); q.kiste(Vector3(5.2, 1.05, 0.12), Vector3(0, 0.52, 1.15), f, 0.6, 0, 3); q.kiste(Vector3(5.3, 0.08, 0.6), Vector3(0, 1.08, 1.2), "8a5a30", 0.5, 0, 3); q.kiste(Vector3(4.6, 0.1, 0.12), Vector3(0, 2.86, 0.9), "fff0c8", 0.3, 2.4); q.kiste(Vector3(4.6, 0.7, 0.3), Vector3(0, 1.9, -1.15), "3a2a1c", 0.7, 0, 3)
	for i in 9: q.kiste(Vector3(0.22, 0.32, 0.16), Vector3(-2 + i * 0.5, 2.42, -1.1), ["c01a22", "ffb80a", "2f7fd0", "2f9a58"][i % 4], 0.3)
	for i in 8: q.kiste(Vector3(0.66, 0.05, 1.5), Vector3(-2.31 + i * 0.66, 2.95, 1.9), f if i % 2 else "f2ead8", 0.7, 0, 0, Basis(Vector3.RIGHT, 0.32))
	var s := Bau.schild(name_, 4.6, Color(f).darkened(0.35), false); s.position = T * Vector3(0, 3.75, 1.0); s.rotation.y = w; add_child(s); var a := Affe.new(Affe.jemand(0.4)); a.scale = Vector3.ONE * 0.82; a.position = T * Vector3(randf_range(-1, 1), 0, 0.1); a.rotation.y = w; a.run(0, 0); add_child(a)
	for k in 2: # Stehtische davor
		var p := Vector3(-1.6 + k * 3.2, 0, 4.4 + k * 0.6); q.rohr(p, p + Vector3(0, 1.08, 0), 0.05, 0.05, "3a3d42"); q.rohr(p + Vector3(0, 1.06, 0), p + Vector3(0, 1.12, 0), 0.42, 0.42, "d8d4cc", 0.5, 14); q.rohr(p, p + Vector3(0, 0.04, 0), 0.3, 0.3, "3a3d42", 0.5, 12)
	q.T = Transform3D()
func _gelaende() -> void:
	var q := Quader.new(); var B := [["BANANEN-BAR", "ffb80a"], ["POMMES", "c01a22"], ["AFFENKÄFIG MERCH", "1b1b20"], ["KÖLSCH", "2f6a3a"], ["BURGER", "8a3a1c"], ["KAFFEE", "5a3a24"], ["COCKTAILS", "a02a7a"], ["PIZZA", "2f9a58"], ["CHILL", "2f7fd0"], ["EIS", "e87aa0"]]
	for i in B.size(): var s := i / 2; _bude(q, 52 + (i % 2) * 19, 12 + s * 13, (PI / 2 if i % 2 == 0 else -PI / 2), B[i][0], B[i][1])
	for i in 14: # Toiletten
		var x := -40.0 + i * 1.45; var y := Geo.ground(x, 108); q.kiste(Vector3(1.2, 2.3, 1.2), Vector3(x, y + 1.15, 108), "2a6cb0" if i % 7 else "8a8d90", 0.5); q.kiste(Vector3(0.9, 1.9, 0.04), Vector3(x, y + 1.05, 107.38), "e8ecf0", 0.5); q.kiste(Vector3(1.26, 0.12, 1.26), Vector3(x, y + 2.35, 108), "f0f0f0", 0.6)
	block(Transform3D(Basis(), Vector3(-30, 0, 108)), -10.6, 10.6, -0.7, 0.7, 2.4)
	# Eingang: Bogen aus Kaefigstaeben
	for i in 25: var w := i / 24.0 * PI; q.rohr(Vector3(cos(w) * 9.5, 0 if i in [0, 24] else 6 + sin(w) * 4, 118), Vector3(cos(w) * 8.2, 6 + sin(w) * 2.6, 118), 0.11, 0.11, "d8a020", 0.3, 6)
	for r: float in [8.2, 9.5]: for i in 24: var a := i / 24.0 * PI; var b := (i + 1) / 24.0 * PI; var k := 2.6 if r < 9 else 4.0; q.stab(Vector3(cos(a) * r, 6 + sin(a) * k, 118), Vector3(cos(b) * r, 6 + sin(b) * k, 118), 0.3, "c01a22", 0.4, -1.4)
	for x: float in [-8.85, 8.85]: q.traverse(Vector3(x, Geo.ground(x, 118), 118), Vector3(x, 6, 118), 1.2)
	var e := Bau.schild("AFFENKÄFIG FESTIVAL", 15, Color("#8a1218")); e.position = Vector3(0, 5.6, 118); add_child(e); var e2 := Bau.schild("11. – 12. JUNI", 7, Color("#1b1b20")); e2.position = Vector3(0, 3.95, 118); add_child(e2)
	var l := [] # Lichterketten ueber dem Weg, Masten, Fahnen
	for i in 6:
		var z := 14.0 + i * 17; for x: float in [-36, 36]: var y := Geo.ground(x, z); q.rohr(Vector3(x, y, z), Vector3(x, 8.2, z), 0.1, 0.07, "3a2a1c", 0.8, 8); q.kiste(Vector3(0.7, 0.3, 0.4), Vector3(x, 8.2, z), "26262b", 0.5); q.kiste(Vector3(0.5, 0.05, 0.3), Vector3(x, 8.03, z), "fff0d0", 0.3, 2.5)
		l.append_array(Bau.kette(Vector3(-36, 8, z), Vector3(36, 8, z), 44, 2.6, [Bau.GELB])); if i < 5: for x: float in [-36, 36]: l.append_array(Bau.kette(Vector3(x, 8, z), Vector3(x, 8, z + 17), 12, 1.6, [Bau.GELB, Bau.WEISS, Bau.ROT]))
	add_child(Bau.birnen(l, 0.7))
	for i in 16: var x := -44.0 if i % 2 else 44.0; var z := -40.0 + i * 9.6; var y := Geo.ground(x, z); q.rohr(Vector3(x, y, z), Vector3(x, y + 9, z), 0.07, 0.04, "c8ccd0", 0.3, 6); var f := Bau.effekt(_fahne(), "fahne", [Bau.ROT, Bau.GELB, Color("#17171b"), Bau.WEISS][i % 4]); f.position = Vector3(x, y + 7.6, z); f.set_instance_shader_parameter("o", i * 1.3); add_child(f)
	for i in 12: # Sitzgruppen und Heuballen
		var a := i * 2.4; var p := Vector3(-22 + fmod(i * 17.0, 44), 0, 84 + fmod(i * 7.0, 24)); q.kiste(Vector3(2.2, 0.08, 0.8), p + Vector3(0, 0.75, 0), "a87040", 0.7, 0, 3, Basis(Vector3.UP, a))
		for sb: float in [-0.75, 0.75]: q.kiste(Vector3(2.2, 0.07, 0.3), p + Basis(Vector3.UP, a) * Vector3(0, 0.45, sb), "a87040", 0.7, 0, 3, Basis(Vector3.UP, a))
		for sb: float in [-0.9, 0.9]: q.kiste(Vector3(0.08, 0.75, 1.5), p + Basis(Vector3.UP, a) * Vector3(sb, 0.37, 0), "3a3d42", 0.6, 0, 0, Basis(Vector3.UP, a))
	add_child(q.bau(1200)); var tm := TorusMesh.new(); tm.inner_radius = 3; tm.outer_radius = 3.3; tor = MeshInstance3D.new(); tor.mesh = tm; tor.scale.y = 0.2; tor.position = Vector3(0, 0.05, 66); var ts := StandardMaterial3D.new(); ts.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; ts.albedo_color = Color(1, 0.75, 0.1); tor.material_override = ts; add_child(tor)
	# lockere Gruppen auf dem Gelaende
	var gr := {g = Node3D.new(), menge = []}; add_child(gr.g); _menge(gr, -34, 34, 20, 112, 0.1, Callable()); _menge(gr, 46, 76, 6, 74, 0.16, func(p: Vector3) -> bool: return absf(p.x - 61.5) < 5)
static var _ft: Mesh
static func _fahne() -> Mesh:
	if not _ft: var p := PlaneMesh.new(); p.size = Vector2(1.1, 3.0); p.subdivide_width = 6; p.subdivide_depth = 6; p.orientation = PlaneMesh.FACE_Z; p.center_offset = Vector3(0.6, 0, 0); _ft = p
	return _ft
var laut := Callable(); var bunt := Callable(); var finale := 0.0; var folge := 0.0
func _feuerwerk() -> void:
	for i in [6, 10, 16][stufe]:
		var l := []
		for k in 90: l.append([Vector3.ZERO, Color.WHITE, 0.0])
		var m := Bau.birnen(l, 2.6 if i else 2.7); m.custom_aabb = AABB(Vector3(-50, -100, -50), Vector3(100, 150, 100)); m.visible = false; add_child(m); raketen.append({m = m, t = -1.0, c = Color.WHITE, c2 = Color.WHITE, p = Vector3.ZERO, art = 0, dreh = Basis()})
func grosse_show() -> void: finale = 26.0; folge = 0.0
func zuende(ort := Vector3.INF) -> void: # eine Rakete in den Himmel
	for r in raketen:
		if r.t >= 0: continue
		var F := [Bau.ROT, Bau.GELB, Color("#40c0ff"), Color("#ff60c0"), Color("#60ff80"), Bau.WEISS]; r.t = 0.0; r.p = ort if ort != Vector3.INF else Vector3(randf_range(-90, 90), randf_range(60, 110), randf_range(-190, -110)); r.c = Bau.lin(F.pick_random()) * 2.5; r.c2 = Bau.lin(F.pick_random()) * 2.5; r.art = randi() % 6; r.dreh = Basis.from_euler(Vector3(randf_range(-0.6, 0.6), randf_range(-0.6, 0.6), 0)); r.m.visible = true; r.laut = false
		if laut.is_valid(): laut.call("rakete", r.p, -8.0)
		return
func _funke(k: int, art: int, D: Basis) -> Vector3: # Richtung der Sterne je Art
	var u := k / 90.0 * TAU; var y := 1 - 2 * (k + 0.5) / 90.0; var w := k * 2.39996; var q := sqrt(1 - y * y); var d := Vector3(cos(w) * q, y, sin(w) * q)
	match art:
		1: return D * Vector3(cos(u) * 1.1, 0.12 * sin(u * 9), sin(u) * 1.1)
		2: return Vector3(pow(sin(u), 3), (13 * cos(u) - 5 * cos(2 * u) - 2 * cos(3 * u) - cos(4 * u)) / 16.0, 0) * 1.05
		3: return Vector3(d.x * 0.55, 0.55 + absf(d.y) * 0.75, d.z * 0.55)
		4: return d * (1.15 if k % 2 else 0.5)
		5: var a := floorf(k / 11.25) * TAU / 8; return D * Vector3(cos(a), sin(a), 0) * (0.35 + fmod(k, 11.25) / 11.25 * 0.95)
	return d * (0.8 + 0.4 * fmod(k * 0.37, 1.0))
func _raketen(dt: float, nacht: float) -> void:
	naechste -= dt
	if naechste <= 0:
		naechste = randf_range(0.5, 2.2) if fmod(knall, 64) < 32 else randf_range(3, 7)
		if nacht > 0.5: zuende()
	if finale > 0:
		finale -= dt; folge -= dt
		if folge <= 0: folge = randf_range(0.12, 0.4) if finale < 6 else randf_range(0.35, 0.9); zuende()
	for r in raketen:
		if r.t < 0: continue
		r.t += dt; var mm: MultiMesh = r.m.multimesh; r.m.position = r.p; var steig: float = r.t / 0.9; var t: float = r.t - 0.9; var h := maxf(0, 1 - t / 2.6); var fl := 0.55 + 0.45 * float(randf() < 0.6) if t > 1.5 else 1.0
		if steig >= 1 and not r.laut:
			r.laut = true; if laut.is_valid(): laut.call("boeller", r.p, 2.0)
		for k in 90:
			if steig < 1: mm.set_instance_transform(k, Transform3D(Basis().scaled(Vector3.ONE * 0.35), Vector3(sin(k * 1.7) * 0.02 * k, -(1 - steig) * r.p.y - k * 0.16, cos(k * 2.1) * 0.02 * k))); mm.set_instance_custom_data(k, Color(2, 1.4, 0.6, 0) * maxf(0.0, 1 - k / 90.0))
			else: var c: Color = r.c.lerp(r.c2, 1.0 if r.art == 4 and k % 2 else clampf(t - 0.6, 0, 1)); mm.set_instance_transform(k, Transform3D(Basis().scaled(Vector3.ONE * (0.3 + h * 0.8)), _funke(k, r.art, r.dreh) * 28 * (1 - exp(-t * 2.2)) - Vector3(0, t * t * (4.5 if r.art == 3 else 2.4), 0))); mm.set_instance_custom_data(k, Color(c.r * h * fl, c.g * h * fl, c.b * h * fl, 0))
		if r.t > 3.6: r.t = -1.0; r.m.visible = false
func tick(b: float, nacht: float, nah: bool) -> void:
	var dt := get_process_delta_time(); var k := pow(1 - fposmod(b, 1), 2.2); _raketen(dt, nacht)
	for i in fern.size(): fern[i].rotation = Vector3(sin(b * 0.12 + i * 1.7) * 0.4, 0, cos(b * 0.1 + i) * 0.4); fern[i].set_instance_shader_parameter("a", (0.1 + k * 0.22) * minf(1, nacht)); fern[i].visible = nacht > 0.02
	var kam := get_viewport().get_camera_3d() if is_inside_tree() else null; var kp := Vector2(kam.global_position.x, kam.global_position.z) if kam else Vector2.ZERO; var ph := fposmod(b, 32)
	if fposmod(ph, 16) < 0.1 and b - knall > 8:
		knall = b
		for id: String in szenen: var w: Dictionary = szenen[id]; if bunt.is_valid() and kp.distance_to(w.o) < 95 and id != "bunker": bunt.call(w.g.global_transform * Vector3(0, 9, 14))
	if kam and not nahe.is_empty(): _naehe(Vector2(spieler.x, spieler.z))
	for id: String in szenen:
		var s: Dictionary = szenen[id]; var d := kp.distance_to(s.o); s.g.visible = d < 1100; if d > (90 if id == "hangar" else 330): continue
		var hell := (0.3 + 0.7 * minf(1, nacht)) if id != "hangar" else 0.9; for j in s.dj.size(): s.dj[j].dance(b, 0 if floori(b / 16) % 2 else 1); s.dj[j].position.y = s.dj[j].position.y
		for l: OmniLight3D in s.licht: l.light_energy = (0.6 + k * 3.4) * (1.0 if id != "hangar" else 2.2)
		if s.has("statue"): s.statue.r(Affe.HEAD, k * 0.12, sin(b * PI / 8) * 0.35); s.statue.arms(0, -1.7 - k * 0.12, 0, -1.7 - k * 0.12)
		var mm: MultiMesh = s.get("strahl"); var nh: int = s.hinten.size()
		for i in nh: var e: Array = s.hinten[i]; mm.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(0.12 + 0.25 * sin(b * 0.2 + i), 0, sin(b * 0.39 + i * 0.7) * 0.75)) * Basis.from_scale(e[1]), e[0])); mm.set_instance_custom_data(i, Color(e[2], (0.14 + k * 0.45) * hell))
		for i in s.vorn.size(): var e: Array = s.vorn[i]; mm.set_instance_transform(nh + i, Transform3D(Basis.from_euler(Vector3(2.1 + sin(b * 0.4 + i) * 0.25, 0, sin(b * 0.5 + i * 1.3) * 0.5)) * Basis.from_scale(e[1]), e[0])); mm.set_instance_custom_data(nh + i, Color(e[2], (0.12 if (floori(b) + i) % 3 else 0.45) * hell))
		mm = s.get("laser_"); var o := 0
		for j in s.laser.size():
			var q: Array = s.laser[j]; var B: float = b + j * 2; var sw := 0.35 + 0.65 * absf(sin(B * PI / 8)); var n: int = q[1]; var a: float = (0.22 + k * 0.7) * hell if ph >= q[4] else 0.0
			for i in n: var D := Basis.from_euler(Vector3(q[3] + sin(B * 0.7 + (i % 2) * 1.5) * 0.1, ((i + 0.5) / n - 0.5) * q[2] * sw + sin(B * 0.4) * 0.25, 0)); mm.set_instance_transform(o, Transform3D(D if a > 0 else Basis.from_scale(Vector3.ZERO), q[0] + D.z * 35)); mm.set_instance_custom_data(o, Color(q[5], a)); o += 1
		if s.has("halle"): s.halle.tick(b, k)
		for i in s.feuer.size(): var q: float = b - knall - (i % 2) * 0.5; var p: float = pow(sin(q / 2 * PI), 0.6) if q > 0 and q < 2 else 0.0; s.feuer[i].visible = p > 0.02; s.feuer[i].set_instance_shader_parameter("p", p)
	if riese.visible and kp.distance_to(Vector2(0, -113)) < 750: _tanz(b, nacht, k)
	if not nah: return
	rad.rotation.z = b * 0.03; for c in kabinen: c.rotation.z = -rad.rotation.z
