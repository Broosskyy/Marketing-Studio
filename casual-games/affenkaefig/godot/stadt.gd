class_name Stadt extends Node3D
# Baut Mendig rund um den Spieler: Boden, Strassen, Haeuser, Baeume, Laternen
var meta: Dictionary
var stufe := 1
var teile := {} # Vector2i -> Kachel
var haeuser := {}
var rest: Array[Vector2i] = []
var luft := false
var boden := load("res://shaders/boden.gdshader") as Shader
var weg := load("res://shaders/weg.gdshader") as Shader
var haus := load("res://shaders/haus.gdshader") as Shader
var platte := _platte(256, 64)
var nah_mat := ShaderMaterial.new()
var fern_mat := ShaderMaterial.new()
var nah_netz: ArrayMesh
var start: PackedInt32Array
var gras := MultiMeshInstance3D.new()
var plain: ShaderMaterial
var lampe: Mesh
var lampen_mat: Material
var schein: Mesh
var nacht := 0.0
signal gebaut(k: Vector2i, spots: Array)
signal weg_damit(k: Vector2i)

static func _platte(g: float, n: int) -> PlaneMesh: var p := PlaneMesh.new(); p.size = Vector2(g, g); p.subdivide_width = n - 1; p.subdivide_depth = n - 1; return p
func mat(s: Shader, k: Vector2i, t: Texture2D, order := 0) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = s; m.render_priority = order; m.set_shader_parameter("org", Vector3(k.x * 256, k.y * 256, 1 if t else 0)); if t: m.set_shader_parameter("luft", t)
	m.set_shader_parameter("farbe", Bau.farbe); m.set_shader_parameter("relief", Bau.relief); m.set_shader_parameter("hoehe", Bau.hoehe)
	if s == haus and t: Hallen.fuer(m, k)
	return m
func setup(models: Dictionary) -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://data/town.json")); plain = mat(haus, Vector2i.ZERO, null); lampe = models.props.lamp.m.values()[0]
	var fm := mat(boden, Vector2i.ZERO, null, -2); fm.set_shader_parameter("weit", 1.0); var pm := _platte(1024, 32)
	for i in range(0, int(Geo.W), 1024):
		for j in range(0, int(Geo.H), 1024):
			var m := MeshInstance3D.new(); m.mesh = pm; m.material_override = fm; m.position = Vector3(Geo.X0 + i + 512, 0, Geo.Z0 + j + 512); m.custom_aabb = AABB(Vector3(-512, -80, -512), Vector3(1024, 480, 1024)); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m)
	_baeume(); _gras(); if Natur.da(): _natur()
	var q := PlaneMesh.new(); q.size = Vector2(15, 15); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/schein.gdshader"); q.material = sm; q.subdivide_width = 3; q.subdivide_depth = 3; schein = q
	for k: String in meta: if meta[k].has("h"): rest.append(_key(k))
static func _key(s: String) -> Vector2i: var a := s.split("_"); return Vector2i(int(a[0]), int(a[1]))
static func name_of(k: Vector2i) -> String: return "%d_%d" % [k.x, k.y]

func _baeume() -> void:
	var b := Geo.file("baeume"); var nc := 29 * 32; start = PackedInt32Array([0]); var s := 0
	for i in nc: s += b.decode_u32(i * 4); start.append(s)
	var rows := b.decode_u32(nc * 4 + 4); var o := nc * 4 + 8; var l := rows * 512 * 4; _frei(b, o, l); b = bdat; var t := [ImageTexture.create_from_image(Image.create_from_data(512, rows, false, Image.FORMAT_RGBA8, b.slice(o, o + l))), ImageTexture.create_from_image(Image.create_from_data(512, rows, false, Image.FORMAT_RGBA8, b.slice(o + l, o + l * 2)))]
	for q: Array in [[nah_mat, "baum_nah", "zweig"], [fern_mat, "baum_fern", "baumbild"]]:
		var im := Image.new(); im.load_png_from_buffer(Geo.file(q[2])); im.generate_mipmaps(); q[0].shader = load("res://shaders/%s.gdshader" % q[1]); q[0].set_shader_parameter("dat", t[0]); q[0].set_shader_parameter("dat2", t[1]); q[0].set_shader_parameter("bild", ImageTexture.create_from_image(im))
	nah_netz = _krone([35, 63, 91][stufe]); var x := ArrayMesh.new(); var a := []; a.resize(Mesh.ARRAY_MAX); var P := PackedVector3Array(); var U := PackedVector2Array(); var N := PackedVector3Array()
	for d: Vector2 in [Vector2(1, 0), Vector2(0, 1)]: for c: Vector2 in [Vector2(-1, 0), Vector2(1, 1), Vector2(1, 0), Vector2(-1, 0), Vector2(-1, 1), Vector2(1, 1)]: P.append(Vector3(d.x * c.x * 0.5, c.y, d.y * c.x * 0.5)); U.append(Vector2((c.x + 1) / 2, c.y)); N.append(Vector3.UP)
	a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_NORMAL] = N; x.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	for i in 29:
		for j in range(0, 32, 8):
			var u := start[i * 32 + j]; var n := start[i * 32 + j + 8] - u; var bx := AABB(Vector3(Geo.X0 + i * 256, -80, Geo.Z0 + j * 256), Vector3(256, 480, 2048))
			if n: ferne.append([_wald(self, x, fern_mat, u, n, bx, false), Rect2(bx.position.x, bx.position.z, 256, 2048), n, 0])
var ferne: Array[Array] = [] # Waldstreifen: Netz, Flaeche, Anzahl, Schritt
func _lichten(p: Vector3) -> void: # weit weg genuegt jeder zweite oder vierte Baum, dafuer breiter
	var q := Vector2(p.x, p.z); var hoch := p.y > 60
	for f in ferne:
		var r: Rect2 = f[1]; var d := q.distance_to(q.clamp(r.position, r.end)); var g: Array = [[250.0, 1300.0], [900.0, 2400.0], [1800.0, 4000.0]][stufe] if not Himmel.ultra else [3200.0, 7000.0]; var st := 1 if d < g[0] else 2 if d < g[1] or hoch and stufe == 2 else 4
		if stufe == 0 and st == 1: st = 2
		if st != f[3]: f[3] = st; f[0].set_instance_shader_parameter("schritt", st); f[0].multimesh.visible_instance_count = f[2] / st
var lichte := 0
var dat: PackedByteArray
func _baum(u: int) -> Vector2: return Vector2(Geo.X0 + dat[wo2 + u * 4] * 256 + dat[wo + u * 4] + 0.5, Geo.Z0 + dat[wo2 + u * 4 + 1] * 256 + dat[wo + u * 4 + 1] + 0.5)
var wo := 0; var wo2 := 0
func _frei(b: PackedByteArray, o: int, l: int) -> void: # keine Baeume auf Gleisen, Bahnsteig und Zeltplatz
	dat = b; wo = o; wo2 = o + l; var netz := {}; var fl := {}; var pu: Array = [[Orte.CAMP, 58.0], [(Orte.BAHNSTEIG[0] + Orte.BAHNSTEIG[1]) / 2, 26.0], [Orte.BAHNSTEIG[0], 14.0], [Orte.BAHNSTEIG[1], 14.0], [Vector2(-20, 225), 16.0]]; var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/gleise.json"))
	for g: Array in [D.strecke] + D.neben:
		for i in range(0, g.size() - 2, 2): var a := Vector2(g[i], g[i + 1]); var c := Vector2(g[i + 2], g[i + 3]); var n := ceili(a.distance_to(c) / 6) + 1; for k in n: netz[Vector2i((a.lerp(c, k / float(n)) / 6).round())] = true
	for k: Vector2i in netz: fl[Vector2i((Vector2(k) * 6 / 256).floor())] = true
	for p: Array in pu: for x in [-1, 1]: for z in [-1, 1]: fl[Vector2i(((p[0] + Vector2(x, z) * p[1]) / 256).floor())] = true
	for k: Vector2i in fl:
		var i := k.x + 21; var j := k.y + 27
		if i < 0 or j < 0 or i > 28 or j > 31: continue
		for u in range(start[i * 32 + j], start[i * 32 + j + 1]):
			var p := _baum(u); var q := Vector2i((p / 6).round()); var weg_: bool = netz.has(q) or netz.has(q + Vector2i(1, 0)) or netz.has(q - Vector2i(1, 0)) or netz.has(q + Vector2i(0, 1)) or netz.has(q - Vector2i(0, 1))
			for z: Array in pu: weg_ = weg_ or p.distance_to(z[0]) < z[1]
			if weg_: b[wo + u * 4 + 2] = 0; dat[wo + u * 4 + 2] = 0
	bdat = b
var bdat: PackedByteArray
func baum_nah(x: float, z: float, r: float) -> bool:
	var i := floori(x / 256) + 21; var j := floori(z / 256) + 27
	if i < 0 or j < 0 or i > 28 or j > 31: return false
	for u in range(start[i * 32 + j], start[i * 32 + j + 1]): if dat[wo + u * 4 + 2] > 0 and _baum(u).distance_to(Vector2(x, z)) < r: return true
	return false
func _wald(on: Node, m: Mesh, ma: Material, u: int, n: int, box: AABB, cast: bool) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = m; mm.instance_count = n; mm.custom_aabb = box; var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = ma; o.custom_aabb = box; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; on.add_child(o); o.set_instance_shader_parameter("start", u); return o
# --- Baeume aus gescannten Zweigen: ringsum einzeln und fein, dahinter je Kachel einfacher
const ARTEN := [["laub0", "laub1"], ["fichte"], ["busch"]]
var mittel_mat: ShaderMaterial; var fein_mat: ShaderMaterial; var feine: Array[MultiMeshInstance3D] = []; var fein_ort := Vector2(1e9, 0)
func _natur() -> void:
	mittel_mat = ShaderMaterial.new(); fein_mat = ShaderMaterial.new()
	for m: ShaderMaterial in [mittel_mat, fein_mat]: m.shader = load("res://shaders/baum_neu.gdshader"); m.set_shader_parameter("dat", nah_mat.get_shader_parameter("dat")); m.set_shader_parameter("dat2", nah_mat.get_shader_parameter("dat2")); Natur.stoff(m, stufe == 2)
	fein_mat.set_shader_parameter("nahk", Vector4(0, 0, 0, 1))
	for n: String in ["laub0", "laub1", "fichte", "busch"]: var o := _haufen(self, Natur.netz(n), fein_mat, PackedInt32Array([0]), AABB(Vector3(-1e4, -200, -1e4), Vector3(2e4, 700, 2e4))); o.visible = false; feine.append(o)
func _haufen(on: Node, m: Mesh, ma: Material, l: PackedInt32Array, box: AABB) -> MultiMeshInstance3D: # je Baum nur seine Nummer, den Rest liest der Shader
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m; _nummern(mm, l); mm.custom_aabb = box; var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = ma; o.custom_aabb = box; on.add_child(o); return o
func _nummern(mm: MultiMesh, l: PackedInt32Array) -> void:
	mm.instance_count = l.size(); var b := PackedFloat32Array(); b.resize(l.size() * 20) # Farbe ausdruecklich weiss: im Handy-Renderer ist sie sonst Zufall
	for i in l.size():
		var o := i * 20; b[o] = 1; b[o + 5] = 1; b[o + 10] = 1; b[o + 12] = 1; b[o + 13] = 1; b[o + 14] = 1; b[o + 15] = 1
		b[o + 16] = l[i] % 1024; b[o + 17] = l[i] / 1024
	if l.size(): mm.buffer = b
func _wald_neu(on: Node, u: int, n: int, box: AABB) -> Node3D:
	var g := Node3D.new(); on.add_child(g); var L := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
	for i in range(u, u + n): if dat[wo + i * 4 + 2] > 0: L[mini(2, dat[wo2 + i * 4 + 2])].append(i)
	for a in 3: if L[a].size(): _haufen(g, Natur.netz(ARTEN[a][0] + ("_m" if stufe == 2 else "_k")), mittel_mat, L[a], box)
	return g
func _feine(p: Vector3) -> void:
	var q := Vector2(p.x, p.z); if q.distance_to(fein_ort) < 12: return
	fein_ort = q; var R: float = [22.0, 45.0, 85.0][stufe] * Himmel.mal(1.7); var L := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
	for i in range(maxi(0, floori((q.x - R) / 256) + 21), mini(28, floori((q.x + R) / 256) + 21) + 1): for j in range(maxi(0, floori((q.y - R) / 256) + 27), mini(31, floori((q.y + R) / 256) + 27) + 1):
		for u in range(start[i * 32 + j], start[i * 32 + j + 1]): if dat[wo + u * 4 + 2] > 0 and _baum(u).distance_squared_to(q) <= R * R: var a := dat[wo2 + u * 4 + 2]; L[u % 2 if a == 0 else 2 if a == 1 else 3].append(u)
	for i in 4: feine[i].visible = L[i].size() > 0; if L[i].size(): _nummern(feine[i].multimesh, L[i])
	mittel_mat.set_shader_parameter("nahk", Vector4(q.x, q.y, R, 0))
func _krone(n: int) -> ArrayMesh: # Stamm und Blattkarten auf einer Kronenkugel
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var K := PackedVector2Array()
	for i in 5:
		var A := Vector3(cos(i / 5.0 * TAU), 0, sin(i / 5.0 * TAU)); var B := Vector3(cos((i + 1) / 5.0 * TAU), 0, sin((i + 1) / 5.0 * TAU)); var up := Vector3(0, 0.62, 0)
		for v: Array in [[A, 0], [B, 1], [B, 0], [A, 0], [A, 1], [B, 1]]: P.append(v[0] * (0.03 if v[1] else 0.075) + up * v[1]); N.append((v[0] + Vector3(0, 0.2, 0)).normalized()); U.append(Vector2(0.25, 0.5)); K.append(Vector2.ONE)
	var B := [[Vector3(0, 0.76, 0), 0.5], [Vector3(0.42, 0.60, 0.10), 0.46], [Vector3(-0.30, 0.64, 0.34), 0.44], [Vector3(-0.28, 0.52, -0.36), 0.46], [Vector3(0.22, 0.48, -0.44), 0.40], [Vector3(0.12, 0.42, 0.42), 0.36], [Vector3(-0.52, 0.45, -0.02), 0.34]] # mehrere Laubballen statt einer Kugel
	for i in n:
		var ba: Array = B[i % B.size()]; var j := i / B.size(); var nn := n / B.size() + 1; var y := 1 - 2 * (j + 0.35) / nn; var a := j * 2.39996 + i * 1.7; var r := sqrt(maxf(0, 1 - y * y)); var nr := Vector3(cos(a) * r, y, sin(a) * r).normalized(); var c: Vector3 = ba[0] + nr * ba[1] * Vector3(0.8, 0.36, 0.8); var rt := nr.cross(Vector3(sin(i * 7), cos(i * 3), sin(i * 5)).normalized()).normalized(); rt = (rt + nr * 0.35 * sin(i * 3.1)).normalized(); var u2 := rt.cross(nr).normalized(); var S: float = ba[1] * (0.62 + (i * 11 % 7) * 0.06); var nk := (nr * 0.7 + (c - Vector3(0, 0.5, 0)).normalized() * 0.5 + Vector3(0, 0.25, 0)).normalized()
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1), Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1)]: P.append(c + (rt * q.x + u2 * q.y) * S * Vector3(1, 0.46, 1)); N.append(nk); U.append(Vector2((q.x + 1) / 4, (q.y + 1) / 2)); K.append(Vector2.ZERO)
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = K; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func _gras() -> void:
	var P := PackedVector3Array()
	for i in 5: var a := i * 1.37; var c := cos(a); var s := sin(a); var l := 0.05 + i * 0.035; P.append_array([Vector3(c * -0.014 + s * l, 0, s * -0.014 + c * l), Vector3(s * l * 2.3, 0.13 + (i % 3) * 0.055, c * l * 2.3), Vector3(c * 0.014 + s * l, 0, s * 0.014 + c * l)])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = m; mm.instance_count = [0, 11000, 20000][stufe]; gras.multimesh = mm; var ma := ShaderMaterial.new(); ma.shader = load("res://shaders/gras.gdshader"); gras.material_override = ma; ma.set_shader_parameter("halle", Hallen.OFFEN.keys().map(func(i: int) -> Vector4: var h: Dictionary = Hallen.L[i]; return Vector4(h.c[0], h.c[1], h.n[0], h.n[1]))); ma.set_shader_parameter("halb", Hallen.OFFEN.keys().map(func(i: int) -> Vector2: return Vector2(Hallen.L[i].tief, Hallen.L[i].breit))); gras.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; gras.custom_aabb = AABB(Vector3(-9e3, -99, -9e3), Vector3(18e3, 999, 18e3)); add_child(gras)
	ma.shader = load("res://shaders/halm.gdshader"); var weit: float = [36.0, 42.0, 84.0][stufe] * Himmel.mal(1.35); ma.set_shader_parameter("S", weit); mm.mesh = _halme([4, 7, 14][stufe], 2 if stufe == 2 else 1); mm.instance_count = [0, 14000, 26000 if OS.has_feature("web") else 42000][stufe] * int(Himmel.mal(2)); ma.set_shader_parameter("R", 0.42 if stufe == 2 else 0.28); ma.set_shader_parameter("breit", 2.6)
	if stufe < 2: return
	var dicht := gras.duplicate() as MultiMeshInstance3D; var m2 := ma.duplicate() as ShaderMaterial; var b := mm.duplicate() as MultiMesh; b.mesh = _halme(22, 3 if Himmel.ultra else 2); b.instance_count = (14000 if OS.has_feature("web") else 24000) * int(Himmel.mal(2)); dicht.multimesh = b; dicht.material_override = m2; m2.set_shader_parameter("S", 22.0 * Himmel.mal(1.35)); m2.set_shader_parameter("R", 0.16); m2.set_shader_parameter("breit", 1.0); ma.set_shader_parameter("loch", Vector4(0, 0, 8.5 * Himmel.mal(1.35), 0)); gras.add_child(dicht) # vor den Fuessen dichter Rasen aus einzelnen Halmen
func gras_mitte(p: Vector2, blick: Vector2) -> void:
	gras.material_override.set_shader_parameter("mitte", p + blick * (17 if stufe == 2 else 10))
	for c: Node in gras.get_children(): (c as MultiMeshInstance3D).material_override.set_shader_parameter("mitte", p + blick * 6.0); gras.material_override.set_shader_parameter("innen", p + blick * 6.0)
func _halme(zahl: int, glied: int) -> ArrayMesh: # Bueschel aus einzelnen Halmen, jeder laeuft spitz zu
	var z := RandomNumberGenerator.new(); z.seed = 5; var V := PackedVector3Array(); var U := PackedVector2Array(); var W := PackedVector2Array(); var I := PackedInt32Array()
	for i in zahl:
		var r := Vector2.from_angle(z.randf() * TAU) * sqrt(z.randf()); var q := Vector2(z.randf(), z.randf()); var o := V.size()
		for g in glied: for s: float in [-1.0, 1.0]: V.append(Vector3(s, float(g) / glied, 0)); U.append(r); W.append(q)
		V.append(Vector3(0, 1, 0)); U.append(r); W.append(q)
		for g in glied - 1: var k := o + g * 2; I.append_array([k, k + 1, k + 2, k + 1, k + 3, k + 2])
		var e := o + glied * 2 - 2; I.append_array([e, e + 1, e + 2])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = W; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

func haus_da(k: Vector2i) -> void:
	if haeuser.has(k): return
	var m := MeshInstance3D.new(); m.mesh = load(Geo.kachel(k, "haus")); m.material_override = plain; m.position = Vector3(k.x * 256, 0, k.y * 256); m.visibility_range_end = [2200.0, 3600.0, 6000.0][stufe] * Himmel.mal(1.6); add_child(m); haeuser[k] = m; rest.erase(k)
func baue(k: Vector2i) -> void:
	var g := Node3D.new(); add_child(g); var e: Dictionary = meta.get(name_of(k), {l = [], s = []}); var t := {g = g, tex = null, wald = null, nacht = []}; teile[k] = t; var c := Vector3(k.x * 256, 0, k.y * 256)
	if k.x * 256 < Geo.X0 or k.y * 256 < Geo.Z0 or k.x * 256 >= Geo.X0 + Geo.W or k.y * 256 >= Geo.Z0 + Geo.H: return
	var da := luft or Geo.kachel(k, "").contains("/t/"); t.fehlt = not da
	if da and e.has("h"): arbeit.append([k, func() -> void: haus_da(k)])
	var b := MeshInstance3D.new(); b.mesh = platte; b.position = c + Vector3(128, 0, 128); b.custom_aabb = AABB(Vector3(-128, -80, -128), Vector3(256, 480, 256)); b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.add_child(b); t.boden = b
	if da and e.has("r"): arbeit.append([k, func() -> void: _wege(k, c)])
	if e.l.size(): arbeit.append([k, func() -> void: t.nacht.append(_lampen(g, e.l))])
	b.material_override = mat(boden, k, null, -1); bild(k); arbeit.append([k, func() -> void: gebaut.emit(k, e.s)])
var ruhig := 0
var arbeit: Array[Array] = [] # Bauschritte, je Bild einer, damit nichts ruckelt
func _schritt() -> bool:
	while arbeit.size():
		var a: Array = arbeit.pop_front()
		if teile.has(a[0]): a[1].call(); return true
	return false
func _wege(k: Vector2i, c: Vector3) -> void:
	var t: Dictionary = teile[k]; var g: Node3D = t.g; var r := MeshInstance3D.new(); r.mesh = load(Geo.kachel(k, "weg")); r.position = c; r.custom_aabb = AABB(Vector3(-20, -80, -20), Vector3(296, 480, 296)); r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.add_child(r); t.weg = r; _weg_mat(k)
func _weg_mat(k: Vector2i) -> void:
	var t: Dictionary = teile[k]; if t.has("weg"): for i: int in t.weg.mesh.get_surface_count(): t.weg.set_surface_override_material(i, mat(weg, k, t.tex, 0 if t.weg.mesh.surface_get_name(i) == "geh" else 1))
func _lampen(g: Node3D, L: Array) -> Node3D: # Eintrag: Lichtpunkt; der Mast steht 1,1 m daneben zum Strassenrand
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = lampe; mm.instance_count = L.size(); var li := []; var licht := PackedVector3Array(); var sm := MultiMesh.new(); sm.transform_format = MultiMesh.TRANSFORM_3D; sm.mesh = schein; sm.instance_count = L.size()
	for i in L.size():
		var x: float = L[i][0]; var z: float = L[i][1]; var a: float = L[i][2] if L[i].size() > 2 else 0.0; var d := Vector3(cos(a), 0, -sin(a)); var m := Vector3(x, 0, z) - d * 1.1; m.y = Geo.ground(m.x, m.z); mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a), m)); licht.append(m + d * 1.1 + Vector3(0, 5.3, 0)); li.append([m + d * 1.1 + Vector3(0, 5.48, 0), Color(1, 0.64, 0.33), 0.0]); sm.set_instance_transform(i, Transform3D(Basis(), Vector3(x + d.x * 0.7, m.y, z + d.z * 0.7)))
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = lampen_mat; g.add_child(o); var n := Node3D.new(); g.add_child(n); var s := MultiMeshInstance3D.new(); s.multimesh = sm; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.extra_cull_margin = 40; n.add_child(s); n.add_child(Bau.birnen(li, 1.1)); n.set_meta("licht", licht); n.visible = nacht > 0.05; return n
func bild(k: Vector2i) -> void: # Luftbild der Kachel, sobald es da ist
	var f := "res://data/%s/%s.bin" % ["a" if fein and stufe == 2 else "b", name_of(k)]; if fein and not FileAccess.file_exists(f): f = "res://data/b/%s.bin" % name_of(k)
	if not luft or not FileAccess.file_exists(f): return
	var im := Image.new()
	arbeit.append([k, func() -> void: im.load_webp_from_buffer(FileAccess.get_file_as_bytes(f))])
	arbeit.append([k, func() -> void: im.convert(Image.FORMAT_RGB8); im.generate_mipmaps()])
	arbeit.append([k, func() -> void: _bild_da(k, ImageTexture.create_from_image(im))])
func _bild_da(k: Vector2i, tx: Texture2D) -> void:
	var t: Dictionary = teile[k]; t.tex = tx; t.boden.material_override = mat(boden, k, tx, -1); _weg_mat(k)
	if haeuser.has(k): haeuser[k].material_override = mat(haus, k, tx)

var fein := false
func feiner() -> void: # drittes Paket: Luftbilder in voller Aufloesung
	fein = true; for k: Vector2i in teile: bild(k)
func nachgeladen() -> void: # zweites Paket ist da: Luecken neu bauen
	luft = true
	for k: Vector2i in teile.keys(): if teile[k].get("fehlt", false): teile[k].g.queue_free(); teile.erase(k); weg_damit.emit(k)
var lam_bild := Image.create_empty(16, 2, false, Image.FORMAT_RGBAF); var lam_tex: ImageTexture; var lam_zeit := 0
const LAMPE := Color(1.5, 0.92, 0.42)
func _laternen(p: Vector3) -> void: # die naechsten Laternen fuer laterne.gdshaderinc; am Rand der Auswahl weich ausgeblendet
	lam_zeit -= 1; if lam_zeit > 0 and lam_tex: return
	lam_zeit = 6; var A := []; var n: int = [6, 11, 16][stufe] * int(Himmel.mal(2))
	if nacht > 0.05: for k: Vector2i in teile: for o: Node3D in teile[k].get("nacht", []): if o.has_meta("licht"): for j: int in o.get_meta("licht").size(): var l: Vector3 = o.get_meta("licht")[j]; var d := Vector2(l.x - p.x, l.z - p.z).length(); if d < 95: A.append([d, l, o.get_meta("kraft", 1.0), o.get_meta("farbe")[j] if o.has_meta("farbe") else LAMPE])
	A.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); var rand: float = minf(95, A[n][0]) if A.size() > n else 95.0; lam_bild.fill(Color(0, 0, 0, 0))
	for i in mini(n, A.size()): var l: Vector3 = A[i][1]; lam_bild.set_pixel(i, 0, Color(l.x, l.y, l.z, maxf(0.0001, clampf((rand - A[i][0]) / 14, 0, 1) * A[i][2]))); lam_bild.set_pixel(i, 1, A[i][3])
	if lam_tex: lam_tex.update(lam_bild)
	else: lam_tex = ImageTexture.create_from_image(lam_bild); RenderingServer.global_shader_parameter_set("laternen", lam_tex)
func update(p: Vector3, max := 1) -> int:
	if Natur.da(): _feine(p)
	_laternen(p)
	lichte -= 1; if lichte < 0: lichte = 40; _lichten(p)
	var rad: int = [1, 2, 3][stufe]; var c := Vector2i(floori(p.x / 256), floori(p.z / 256)); var want := []; RenderingServer.global_shader_parameter_set("g_pl", Vector4(p.x, 0, p.z, (rad + 0.1) * 256))
	for i in range(-rad - 1, rad + 2):
		for j in range(-rad - 1, rad + 2):
			var k := c + Vector2i(i, j); var d := Vector2((k.x + 0.5) * 256 - p.x, (k.y + 0.5) * 256 - p.z).length(); if d < (rad + 0.75) * 256 and not teile.has(k): want.append([d, k])
	for k: Vector2i in teile.keys(): if Vector2((k.x + 0.5) * 256 - p.x, (k.y + 0.5) * 256 - p.z).length() > (rad + 1.3) * 256: teile[k].g.queue_free(); teile.erase(k); weg_damit.emit(k); if haeuser.has(k): haeuser[k].material_override = plain
	want.sort_custom(func(a, b): return a[0] < b[0]); var did := 0
	for w: Array in want:
		if did >= max or max == 1 and arbeit.size(): break
		baue(w[1]); did += 1
	if max > 1: while _schritt(): pass
	elif did == 0 and _schritt(): did = 1
	if did == 0 and luft: for k: Vector2i in teile: if teile[k].tex == null and teile[k].has("boden") and not teile[k].has("leer"): teile[k].leer = true; bild(k); did += 1; if did >= max: break
	ruhig += 1
	if did == 0 and luft and rest.size() and ruhig % 4 == 0: # ferne Haeuser nach und nach, naechste zuerst
		var b := rest[0]; for k in rest: if (k - c).length_squared() < (b - c).length_squared(): b = k
		haus_da(b)
	var nt := 1 if stufe else 0; RenderingServer.global_shader_parameter_set("g_pt", Vector4((c.x + 0.5) * 256, (nt + 0.5) * 256, (c.y + 0.5) * 256, 0))
	for k: Vector2i in teile:
		var t: Dictionary = teile[k]; var nah := maxi(absi(k.x - c.x), absi(k.y - c.y)) <= nt; var i := k.x + 21; var j := k.y + 27
		if nah and not t.wald and i >= 0 and j >= 0 and i < 29 and j < 32: var u := start[i * 32 + j]; var n := start[i * 32 + j + 1] - u; t.wald = _wald_neu(t.g, u, n, AABB(Vector3(k.x * 256 - 6, -80, k.y * 256 - 6), Vector3(268, 480, 268))) if n and Natur.da() else _wald(t.g, nah_netz, nah_mat, u, n, AABB(Vector3(k.x * 256 - 6, -80, k.y * 256 - 6), Vector3(268, 480, 268)), true) if n else Node3D.new()
		if t.wald: t.wald.visible = nah
		if stufe and nah and not t.has("zier") and haeuser.has(k): t.zier = true; arbeit.append([k, func() -> void: t.g.add_child(Zierde.bau(haeuser[k].mesh, haeuser[k].position, Himmel.stark(), [0.0, 70.0, 130.0][stufe] * Himmel.mal(1.8)))])
		for q: Node3D in t.nacht: q.visible = nacht > 0.05
	return want.size() - did
