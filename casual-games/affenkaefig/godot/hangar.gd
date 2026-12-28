class_name Hangar extends Node3D
# Hangar 5, "Musik die mich antreibt": Stahlgorilla hinter dem Pult, schwebende Lichtkugeln, Lichtboegen, CO2, Theke, Lounge und Einlass
const PULT := 6.8 # Abstand des DJs von der Rueckwand
var s: Dictionary; var riese: Koloss; var co2: Array[MeshInstance3D] = []; var taenzer: Array = []; var b_co2 := -99.0; var gast: Affe; var t := 18.68; var b := 29.58
static func stelle(x: float, y: float, z: float) -> Vector3: return Hallen.rahmen(10) * Vector3(x, y, z) # Ort in der Halle, z von der Rueckwand aus
static func ort(x: float, z: float) -> Vector2: var v := stelle(x, 0, z - float(Hallen.L[10].tief)); return Vector2(v.x, v.z)
func _init(f: Festival, sz: Dictionary, q: Quader, T: Transform3D) -> void:
	s = sz; t = Hallen.L[10].tief; b = Hallen.L[10].breit; _buehne(f, q, T); _decke(f, q); _saal(f, q, T); _einlass(f, q, T)
func _buehne(f: Festival, q: Quader, T: Transform3D) -> void:
	var h := 1.5; Festival.block(T, -17, 17, -t + 0.6, -t + 9.0, h); Festival.block(T, -3.6, 3.6, -t + 0.6, -t + 8.6, 4.2); q.kiste(Vector3(34, h, 8.4), Vector3(0, h / 2, -t + 4.8), "121216", 0.6); q.kiste(Vector3(34, 0.06, 8.4), Vector3(0, h, -t + 4.8), "2b2b30", 0.4)
	for i in 17: q.kiste(Vector3(1.8, 1.15, 0.06), Vector3(-16 + i * 2.0, 0.72, -t + 9.04), "ff2010" if i % 2 else "ffb80a", 0.4, -2.6)
	for e: float in [-1.0, 1.0]: # Treppen, Boxentuerme, haengende Boxen
		for k in 4: q.kiste(Vector3(2.4, 0.375 * (k + 1), 0.45), Vector3(e * 18.3, 0.1875 * (k + 1), -t + 7.6 - k * 0.45), "2a2c30", 0.6)
		for k in 3: Festival.block(T, e * 18.3 - 1.2, e * 18.3 + 1.2, -t + 1.0, -t + 7.8 - k * 0.45, 0.375 * (k + 1))
		for i in 3: for j in 4: var p := Vector3(e * (21.4 + i * 1.65), 0.68 + j * 1.34, -t + 5.6 + i * 0.5); q.kiste(Vector3(1.58, 1.3, 1.2), p, "101013", 0.8); q.rohr(p + Vector3(0, 0, 0.58), p + Vector3(0, 0, 0.64), 0.52, 0.52, "2c2c32", 0.9, 16); q.rohr(p + Vector3(0, 0, 0.6), p + Vector3(0, 0, 0.67), 0.2, 0.16, "ffb80a" if j == 2 else "17171b", 0.4, 12, -1.6 if j == 2 else 0.0)
		Festival.block(T, e * 23 - 2.6, e * 23 + 2.6, -t + 4.6, -t + 7.6, 5.4); f._boxen(q, Vector3(e * 13.2, 6.9, -t + 8.8), 5, 0.07)
		f._wand(s, Vector3(e * 11.6, 4.7, -t + 1.2), Vector2(11.4, 6.0), 4.0, -e * 0.12); f._wand(s, Vector3(e * 23.2, 6.6, -t + 1.2), Vector2(9.6, 2.2), 1.0)
	f._wand(s, Vector3(0, 5.0, -t + 0.9), Vector2(12, 6.6), 0.0)
	# Podest und Kaefigbogen um das Pult
	q.kiste(Vector3(6.4, 0.9, 3.2), Vector3(0, h + 0.45, -t + PULT + 0.2), "17171b", 0.5); q.kiste(Vector3(6.4, 0.1, 0.05), Vector3(0, h + 0.5, -t + PULT + 1.82), "ffb80a", 0.3, -4.0); f._dj(s, q, Vector3(0, h + 0.9, -t + PULT), "rave")
	for e: float in [-1.0, 1.0]: for i in 5: var w := i / 4.0; q.stab(Vector3(e * (3.5 + w * 1.6), h, -t + 7.6 - w * 5.2), Vector3(e * (3.5 + w * 1.6), 6.9 - w * 0.6, -t + 7.0 - w * 5.2), 0.13, "d8a020", 0.3, -1.4)
	riese = Koloss.new("stahl"); riese.position = Vector3(0, -1.5, -t + 3.4); add_child(riese); var k := Quader.new()
	for r: Array in [[1.02, 1.42, "17171b", 0.0], [0.6, 1.5, "ff3018", -4.0], [0.36, 1.54, "ffb80a", -5.0]]: k.rohr(Vector3(0, 1.0, r[1] - 0.2), Vector3(0, 1.0, r[1] + 0.4), r[0], r[0] * 0.96, r[2], 0.35, 24, r[3])
	riese.brust.add_child(k.bau(120))
	for x: float in [-15.0, -10.5, -6.0, 6.0, 10.5, 15.0]: var qu := QuadMesh.new(); qu.size = Vector2(2.2, 6.4); var m := Bau.effekt(qu, "nebel"); m.position = Vector3(x, h + 3.2, -t + 8.5); m.set_instance_shader_parameter("o", x * 1.7); add_child(m); co2.append(m); q.rohr(Vector3(x, h, -t + 8.5), Vector3(x, h + 0.35, -t + 8.5), 0.2, 0.12, "3a3d42", 0.4, 10)
	for i in 4: # Taenzer auf leuchtenden Podesten
		var x: float = [-10.5, 10.5, -8.5, 8.5][i]; var z: float = -t + 5.6 if i < 2 else 3.0; var y := h if i < 2 else 0.0; q.rohr(Vector3(x, y, z), Vector3(x, y + 1.0, z), 1.25, 1.25, "17171b", 0.4, 24); q.rohr(Vector3(x, y + 0.78, z), Vector3(x, y + 0.92, z), 1.29, 1.29, "ff2a50" if i % 2 else "30c8ff", 0.3, 24, -4.0, false)
		var a := Affe.new(["nova", "gold", "cyber", "circus"][i]); a.position = Vector3(x, y + 1.0, z); a.scale = Vector3.ONE * 0.9; add_child(a); taenzer.append(a); Festival.block(T, x - 1.0, x + 1.0, z - 1.0, z + 1.0, y + 1.0)
func _decke(f: Festival, q: Quader) -> void:
	var l: Array = []; var ku: Array = []; var se: Array = []; var nx := 13; var nz := 6
	for i in nx: for j in nz: var u := Vector2(i / (nx - 1.0), j / (nz - 1.0)) * 2 - Vector2.ONE; var p := Vector3(u.x * 18, 0, lerpf(-t + 12, t - 7, (u.y + 1) / 2)); var c := Color(u.x, u.y, 0, fposmod(i * 0.37 + j * 0.61, 1)); ku.append([Transform3D(Basis(), p), c]); se.append([Transform3D(Basis(), p), Color(c.r, c.g, 2, 0)])
	for a in 5: # Boegen: Pfosten, Schraege, Decke
		var z := lerpf(-t + 11, t - 1.6, a / 4.0); var W := [Vector3(-22.2, 0.2, z), Vector3(-22.2, 5.6, z), Vector3(-20.2, 7.25, z), Vector3(20.2, 7.25, z), Vector3(22.2, 5.6, z), Vector3(22.2, 0.2, z)]; var lang := 0.0
		for k in 5: lang += (W[k] as Vector3).distance_to(W[k + 1])
		var weg := 0.0
		for k in 5:
			var d: Vector3 = W[k + 1] - W[k]; var n := maxi(1, roundi(d.length() / 1.1)); var r := Basis(Vector3.BACK, atan2(d.y, d.x))
			for i in n: l.append([Transform3D(r.scaled_local(Vector3(d.length() / n * 0.93, 1, 1)), W[k] + d * ((i + 0.5) / n)), Color((weg + d.length() * (i + 0.5) / n) / lang, a / 5.0, 1, 0)])
			weg += d.length()
	var kugel := SphereMesh.new(); kugel.radius = 0.21; kugel.height = 0.42; kugel.radial_segments = 14; kugel.rings = 7; var seil := BoxMesh.new(); seil.size = Vector3(0.018, 1, 0.018); var A := seil.get_mesh_arrays(); var v: PackedVector3Array = A[Mesh.ARRAY_VERTEX]
	for i in v.size(): v[i].y = 7.6 if v[i].y > 0 else 0.0
	A[Mesh.ARRAY_VERTEX] = v; var sm := ArrayMesh.new(); sm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); var stab := BoxMesh.new(); stab.size = Vector3(1, 0.17, 0.17)
	for e: Array in [[kugel, ku], [sm, se], [stab, l]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = e[0]; mm.instance_count = e[1].size(); mm.custom_aabb = AABB(Vector3(-24, 0, -20), Vector3(48, 9, 40))
		for i in e[1].size(): mm.set_instance_transform(i, e[1][i][0]); mm.set_instance_custom_data(i, e[1][i][1])
		var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; if not Bau.stoffe.has("kinetik"): var ma := ShaderMaterial.new(); ma.shader = load("res://shaders/kinetik.gdshader"); Bau.stoffe.kinetik = ma
		o.material_override = Bau.stoffe.kinetik; o.visibility_range_end = 220; add_child(o)
	for i in 10: f._licht(s, Vector3(-18 + i * 4, 7.6, -t + 10), [Bau.ROT, Bau.WEISS, Color("#4060ff")][i % 3], true, 0.42)
	for i in 8: f._licht(s, Vector3(-14 + i * 4, 1.6, -t + 2.4), Bau.ROT if i % 2 else Bau.GELB, false, 0.36)
	for x: float in [-11, 0, 11]: f._laser(s, Vector3(x, 6.9, -t + 8.4), 8, Color.RED if x else Color("#18ff9a"), 1.7, 0.1, 0 if x else 8)
	for i in 3: var o := OmniLight3D.new(); o.omni_range = 26; o.light_color = Color(1, 0.16, 0.08); o.position = Vector3((i - 1) * 17, 6, 1); add_child(o); s.licht.append(o)
func _saal(f: Festival, q: Quader, T: Transform3D) -> void:
	# Theke links
	var x := -b + 3.4; Festival.block(T, x - 0.5, x + 0.5, -7, 8, 1.2); q.kiste(Vector3(0.9, 1.1, 15), Vector3(x, 0.55, 0.5), "1c1c22", 0.4); q.kiste(Vector3(1.15, 0.08, 15.2), Vector3(x, 1.12, 0.5), "c8a060", 0.35, 0, 3); q.kiste(Vector3(0.05, 0.12, 15), Vector3(x + 0.48, 0.3, 0.5), "ffb80a", 0.4, 3.4); q.kiste(Vector3(0.05, 0.12, 15), Vector3(x + 0.48, 0.92, 0.5), "ff2a50", 0.4, -3.4)
	for r in 3: q.kiste(Vector3(0.4, 0.06, 14), Vector3(-b + 0.95, 0.75 + r * 0.55, 0.5), "3a2a1c", 0.6, 0, 3); q.kiste(Vector3(0.05, 0.05, 14), Vector3(-b + 1.16, 0.72 + r * 0.55, 0.5), "fff0c8", 0.3, 2.0)
	for i in 84: var fa: String = ["c01a22", "ffb80a", "2f7fd0", "2f9a58", "e8e2d4", "8a3a1c"][(i * 5 + i / 28) % 6]; var p := Vector3(-b + 0.95, 0.78 + (i / 28) * 0.55, -6.2 + (i % 28) * 0.5); q.rohr(p, p + Vector3(0, 0.24, 0), 0.055, 0.055, fa, 0.15, 7, 0.35); q.rohr(p + Vector3(0, 0.24, 0), p + Vector3(0, 0.36, 0), 0.02, 0.02, fa, 0.15, 5)
	for i in 9: var z := -5.6 + i * 1.5; q.rohr(Vector3(x + 1.25, 0, z), Vector3(x + 1.25, 0.72, z), 0.04, 0.04, "8a9096", 0.3, 6); q.rohr(Vector3(x + 1.25, 0.72, z), Vector3(x + 1.25, 0.82, z), 0.22, 0.22, "c01a22", 0.5, 12)
	for z: float in [-3.5, 3.0]: var a := Affe.new("classic" if z < 0 else "lena"); a.scale = Vector3.ONE * 0.84; a.position = Vector3(x - 0.95, 0, z); a.rotation.y = PI / 2; a.run(0, 0); add_child(a); taenzer.append(a)
	_neon("MATE & BASS", 7.0, Color("#ffb80a"), Vector3(-b + 1.5, 4.7, 0.5), PI / 2)
	# Lounge rechts
	var r := b - 2.2; for i in 3:
		var z := -5.0 + i * 5.4; Festival.block(T, r - 1.0, r + 1.0, z - 1.8, z + 1.8, 0.9); q.kiste(Vector3(1.5, 0.45, 3.4), Vector3(r + 0.4, 0.23, z), "7a1420", 0.8); q.kiste(Vector3(0.4, 1.1, 3.4), Vector3(r + 1.2, 0.55, z), "8a1a26", 0.8); q.kiste(Vector3(1.0, 0.42, 1.6), Vector3(r - 1.5, 0.21, z), "1c1c22", 0.3); q.kiste(Vector3(1.02, 0.05, 1.62), Vector3(r - 1.5, 0.44, z), "30c8ff" if i % 2 else "ff2a9a", 0.3, 1.5)
		for k in 2: var a := Affe.new(Affe.jemand(0.4)); a.scale = Vector3.ONE * 0.8; a.position = Vector3(r + 0.45, 0.06, z - 0.8 + k * 1.6); a.rotation.y = -PI / 2; a.sit(); add_child(a)
	_neon("CHILL", 4.2, Color("#ff2a9a"), Vector3(b - 1.5, 4.7, 0.5), -PI / 2)
	for e: float in [-1.0, 1.0]: f._wand(s, Vector3(e * (b - 1.0), 6.4, 0), Vector2(t * 1.5, 1.5), 1.0, -e * PI / 2)
	var L: Array = [Vector2(-8.5, 3), Vector2(8.5, 3)]
	f._menge(s, -20.5, 20.5, -t + 11, t - 3, 1.5, func(p: Vector3) -> bool: return absf(p.x) > 1.5 and L.all(func(v: Vector2) -> bool: return v.distance_to(Vector2(p.x, p.z)) > 2.1))
func _einlass(f: Festival, q: Quader, T: Transform3D) -> void: # Torrahmen aus Licht, Gitter, Schlange, Scheinwerfer in den Himmel
	var w := Hallen.tor(10); var z := t + 0.95
	for e: float in [-1.0, 1.0]:
		q.stab(Vector3(e * (w.x - 0.25), 0.2, z), Vector3(e * (w.x - 0.25), w.y - 0.1, z), 0.2, "ff2010", 0.3, -4.0); f._gitter(q, Vector3(e * 2.4, 0, t + 5), Vector3(e * 2.4, 0, t + 29)); f._gitter(q, Vector3(e * 2.4, 0, t + 5), Vector3(e * 17, 0, t + 5)); Festival.block(T, minf(e * 2.4, e * 17), maxf(e * 2.4, e * 17), t + 4.85, t + 5.15, 1.2); Festival.block(T, e * 2.4 - 0.12, e * 2.4 + 0.12, t + 5, t + 29, 1.2)
		q.traverse(Vector3(e * 3.6, 0, t + 29), Vector3(e * 3.6, 5.6, t + 29), 0.6); Festival.block(T, e * 3.6 - 0.4, e * 3.6 + 0.4, t + 28.6, t + 29.4, 5.6)
		for i in 3: q.stab(Vector3(e * (3.6 + i * 0.0), 1.2 + i * 1.5, t + 29.45), Vector3(e * 3.6, 2.2 + i * 1.5, t + 29.45), 0.22, "ffb80a", 0.3, -4.0)
		for k in 2: f._licht(s, Vector3(e * (20 + k * 5), 0.4, t + 6), Bau.ROT if k else Bau.WEISS, false, 2.4)
	q.stab(Vector3(-w.x + 0.25, w.y - 0.1, z), Vector3(w.x - 0.25, w.y - 0.1, z), 0.2, "ff2010", 0.3, -4.0); q.traverse(Vector3(-3.6, 5.6, t + 29), Vector3(3.6, 5.6, t + 29), 0.6)
	var sch := Bau.schild("HANGAR 5", 6.0, Color("#8a1218")); sch.position = Vector3(0, 4.75, t + 29); add_child(sch); var l := Bau.kette(Vector3(-3.6, 5.6, t + 29), Vector3(-w.x, w.y + 1, z), 26, 1.8, [Bau.GELB]); l.append_array(Bau.kette(Vector3(3.6, 5.6, t + 29), Vector3(w.x, w.y + 1, z), 26, 1.8, [Bau.GELB])); add_child(Bau.birnen(l, 0.7))
	var tuer := Affe.new("tactic"); tuer.scale = Vector3.ONE * 0.95; tuer.position = Vector3(3.3, 0, t + 4.2); tuer.run(0, 0); add_child(tuer)
	f._menge(s, -1.9, 1.9, t + 8, t + 28, 0.75, func(p: Vector3) -> bool: return absf(p.x) > 0.75)
func _neon(txt: String, br: float, c: Color, p: Vector3, dreh: float) -> void: var l := Bau.schrift_label(txt, br, Color(c.r, c.g, c.b) * 1.6, 130.0); l.position = p; l.rotation.y = dreh; add_child(l)
func puste(beat: float) -> void: if beat - b_co2 > 1.5: b_co2 = beat
func tick(beat: float, k: float) -> void: # Riese, Taenzer und CO2 im Takt
	var o := riese; var h := 1 - k; var w := sin(beat * PI / 2); var ph := fposmod(beat, 64); o.steh(0, 0); o.beuge(0.2 + 0.12 * k); o.brust.rotation = Vector3(0.1 + 0.1 * k, -w * 0.14, -w * 0.04); o.kopf.rotation = Vector3(0.1 + 0.4 * k, w * 0.12, 0); o.maul(0.25 * k)
	if ph < 32: for i in 2: var p := k if (floori(beat) + i) % 2 == 0 else 0.0; o.arme(i, 1.0 + 0.5 * p, 0.5, 1.2 - 0.7 * p)
	else: for i in 2: o.arme(i, 0.75, 0.55, 1.9 + 0.35 * k); o.elle[i].rotation.y = (1 if i else -1) * -0.95
	if gast: gast.dance(beat, 0)
	for i in taenzer.size(): taenzer[i].dance(beat + i * 0.5, [10, 4, 8, 9, 12, 6][i])
	if fposmod(beat, 16) < 0.1: puste(beat)
	var q := beat - b_co2; var p := clampf(minf(q * 5, (2.4 - q) * 1.4), 0, 1); for i in co2.size(): co2[i].visible = p > 0.02; co2[i].set_instance_shader_parameter("p", p)
