class_name Wahrzeichen extends Node3D
# Was in Mendig wirklich steht, an seinem Ort aus OpenStreetMap: Museumslay mit Lok, Goepel, Bagger und Drehkran, Brunnen, Statuen, Spielplaetze, Fahnen. Eigene, vereinfachte Formen
const KLOTZ := {"lok": [Vector2(1.0, 6.4), 1.9], "goepel": [Vector2(1.6, 1.6), 5.0], "bagger": [Vector2(1.5, 2.2), 3.0], "kran": [Vector2(1.3, 1.3), 8.0], "schacht": [Vector2(1.5, 1.5), 1.2], "brunnen": [Vector2(1.7, 1.7), 0.7], "denkmal": [Vector2(0.7, 0.7), 2.6], "kunst": [Vector2(0.75, 0.75), 2.4], "kreuz": [Vector2(0.4, 0.4), 4.0], "schlot": [Vector2(1.3, 1.3), 26.0], "hahn": [Vector2(0.3, 0.3), 1.0]}
var s: Node; var D: Array[Dictionary] = []; var t := 0.0; var dreh: Array[Array] = []; var takt := 0.0
func _init(spiel: Node) -> void:
	s = spiel; var o: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/echt.json")); var i := 0
	for e: Array in o.dinge:
		if not KLOTZ.has(e[2]) and not e[2] in ["spielplatz", "fahne"]: continue
		var p := Vector2(e[0], e[1]); if e[2] != "spielplatz" and Geo.solid(p.x, p.y, 0.5): continue
		i += 1; var w: float = e[3] if e[3] != null else 0.3 if e[2] in ["lok", "spielplatz"] else _zur_strasse(p); D.append({p = p, art = e[2], w = w, o = null, nr = i})
		if KLOTZ.has(e[2]): var gr: Vector2 = KLOTZ[e[2]][0]; var v := Vector2(cos(w), -sin(w)) * gr.x; var n := Vector2(sin(w), cos(w)) * gr.y; Geo.koerper(p, KLOTZ[e[2]][1], Geo.ground(p.x, p.y), [p + v + n, p + v - n, p - v - n, p - v + n])
func _zur_strasse(p: Vector2) -> float: var q := Geo.P[Geo.near(p.x, p.y)]; return atan2(q.x - p.x, q.y - p.y)
func tick(dt: float) -> void:
	t += dt
	for d: Array in dreh:
		if is_instance_valid(d[0]) and d[0].is_visible_in_tree(): _bewege(d)
	takt -= dt; if takt > 0: return
	takt = 0.5; visible = Geo.tief == null; var P: Vector2 = s._p(); var neu := false
	for d in D:
		var w: float = P.distance_to(d.p); if w < 420 and d.o == null and not neu: neu = true; d.o = _baue(d); add_child(d.o); takt = 0.05
		elif d.o != null and w > 700: d.o.queue_free(); d.o = null; dreh = dreh.filter(func(e: Array) -> bool: return is_instance_valid(e[0]) and not e[0].is_queued_for_deletion() and e[3] != d)
		elif d.o != null: d.o.visible = w < 600
func _bewege(d: Array) -> void:
	match d[1]:
		"kran": d[0].rotation.y = sin(t * 0.11) * 1.7
		"schaukel": d[0].rotation.x = sin(t * 1.9 + d[2]) * 0.55
		"fahne": d[0].rotation.y = d[2] + sin(t * 0.9 + d[2]) * 0.22; d[0].rotation.z = sin(t * 1.7 + d[2] * 3) * 0.05
		"wasser": d[0].scale = Vector3(1, 0.9 + 0.12 * sin(t * 9.0 + d[2]) + 0.06 * sin(t * 23.0), 1)
func _teil(g: Node3D, q: Quader, p: Vector3, art: String, ph: float, d: Dictionary) -> void: var m := q.bau(300); m.position = p; g.add_child(m); dreh.append([m, art, ph, d])
func _baue(d: Dictionary) -> Node3D:
	var g := Node3D.new(); g.position = Vector3(d.p.x, Geo.ground(d.p.x, d.p.y), d.p.y); g.rotation.y = d.w; var q := Quader.new(); var nr: int = d.nr
	match d.art:
		"lok": _lok(g, q)
		"goepel":
			for x: float in [-1.4, 1.4]: for z: float in [-1.4, 1.4]: q.stab(Vector3(x, -0.2, z), Vector3(x * 0.35, 4.6, z * 0.35), 0.24, "6a4526", 0.9)
			for y: float in [1.5, 3.0]: var r := 1.4 - y * 0.2; for e: float in [-1.0, 1.0]: q.stab(Vector3(-r, y, r * e), Vector3(r, y, r * e), 0.16, "7a5230", 0.9); q.stab(Vector3(r * e, y, -r), Vector3(r * e, y, r), 0.16, "7a5230", 0.9)
			q.rohr(Vector3(0, 0.2, 0), Vector3(0, 4.9, 0), 0.16, 0.16, "5a3a1e", 0.9, 10); q.rohr(Vector3(0, 2.0, 0), Vector3(0, 2.7, 0), 0.75, 0.75, "7a5230", 0.9, 18); for i in 7: q.rohr(Vector3(0, 2.04 + i * 0.1, 0), Vector3(0, 2.1 + i * 0.1, 0), 0.79, 0.79, "b89a68", 0.9, 18)
			q.stab(Vector3(-4.2, 1.1, 0), Vector3(4.2, 1.1, 0), 0.2, "6a4526", 0.9); q.kiste(Vector3(3.6, 0.12, 3.6), Vector3(0, 5.0, 0), "4a3018", 0.9, 0, 3); for i in 4: q.kiste(Vector3(3.8 - i * 0.95, 0.35, 3.8 - i * 0.95), Vector3(0, 5.2 + i * 0.33, 0), "3a3a40", 0.9, 0, 3)
			q.kiste(Vector3(1.0, 0.8, 0.9), Vector3(2.9, 0.38, 1.5), "57565a", 0.95, 0, 8)
		"bagger":
			for x: float in [-1.15, 1.15]: q.huelle([[-1.9, 0.28, 0.42, 0.25], [-1.5, 0.28, 0.45, 0.42], [1.5, 0.28, 0.45, 0.42], [1.9, 0.28, 0.42, 0.25]], "26262a", 0.9, 3.5, 14); for i in range(q.V.size() - 4 * 15, q.V.size()): q.V[i].x += x
			q.kiste(Vector3(1.8, 0.3, 2.2), Vector3(0, 0.95, 0), "2a2a2e", 0.7); q.kiste(Vector3(2.5, 1.7, 3.0), Vector3(0, 2.0, -0.5), "c89010", 0.6); q.kiste(Vector3(2.6, 0.14, 3.2), Vector3(0, 2.9, -0.5), "8a6208", 0.6); q.kiste(Vector3(0.9, 0.8, 0.06), Vector3(-0.7, 2.3, 1.02), "18222c", 0.1); q.kiste(Vector3(0.06, 0.8, 0.9), Vector3(-1.26, 2.3, 0.3), "18222c", 0.1)
			q.traverse(Vector3(0.3, 1.5, 1.0), Vector3(0.3, 6.6, 6.0), 0.55, "c89010"); q.stab(Vector3(0.3, 2.9, -1.4), Vector3(0.3, 6.6, 6.0), 0.05, "17171b"); q.stab(Vector3(0.3, 6.5, 6.0), Vector3(0.3, 1.5, 5.4), 0.04, "17171b"); q.kiste(Vector3(1.2, 1.0, 1.0), Vector3(0.3, 1.0, 5.4), "6a5a3a", 0.8); for i in 4: q.kiste(Vector3(0.12, 0.35, 0.12), Vector3(-0.15 + i * 0.3, 0.4, 5.85), "3a3a3e", 0.5)
		"kran":
			q.kiste(Vector3(2.4, 0.9, 2.4), Vector3(0, 0.3, 0), "57565a", 0.95, 0, 8); q.rohr(Vector3(0, 0.7, 0), Vector3(0, 7.6, 0), 0.3, 0.2, "4a4c50", 0.5, 12); var o := Quader.new()
			o.traverse(Vector3(0, 0, 0), Vector3(0, 1.6, 7.5), 0.5, "8a3a20"); o.traverse(Vector3(0, 0, 0), Vector3(0, 0.4, -3.0), 0.5, "8a3a20"); o.stab(Vector3(0, 6.2, 0), Vector3(0, 1.7, 7.4), 0.06, "17171b"); o.stab(Vector3(0, 6.2, 0), Vector3(0, 0.5, -3.0), 0.06, "17171b"); o.kiste(Vector3(1.4, 1.2, 1.0), Vector3(0, -0.1, -3.0), "57565a", 0.95, 0, 8)
			o.stab(Vector3(0, 1.5, 7.2), Vector3(0, -0.4, 7.2), 0.04, "17171b"); o.kiste(Vector3(1.1, 0.8, 1.3), Vector3(0, -0.8, 7.2), "4a494c", 0.95, 0, 8); _teil(g, o, Vector3(0, 3.4, 0), "kran", 0, d)
			for i in 5: q.kiste(Vector3(0.9 + (i % 3) * 0.3, 0.7, 0.8), Vector3(3.0 + (i % 3) * 1.4, 0.3 + (i / 3) * 0.68, -1.5 + i * 0.3), "57565a", 0.95, 0, 8, Basis(Vector3.UP, i * 0.8))
			var l := Bau.schrift_label("MUSEUMSLAY", 3.4, Bau.WEISS, 160); l.position = Vector3(-4, 1.7, 2.07); g.add_child(l); var l2 := Bau.schrift_label("STEIN, SCHWEISS UND STAUB", 3.2, Bau.GELB, 100); l2.position = Vector3(-4, 1.25, 2.07); g.add_child(l2); q.kiste(Vector3(3.9, 1.3, 0.12), Vector3(-4, 1.5, 2), "2a2a2e", 0.7); for e: float in [-1.7, 1.7]: q.kiste(Vector3(0.3, 2.2, 0.3), Vector3(-4 + e, 1.0, 1.9), "57565a", 0.95, 0, 8)
		"schacht":
			q.rohr(Vector3(0, -0.2, 0), Vector3(0, 1.1, 0), 1.6, 1.5, "57565a", 0.95, 20); q.rohr(Vector3(0, 1.1, 0), Vector3(0, 1.14, 0), 1.3, 1.3, "0a0a0c", 0.9, 20); for i in 7: q.stab(Vector3(-1.3, 1.18, -1.05 + i * 0.35), Vector3(1.3, 1.18, -1.05 + i * 0.35), 0.05, "6a4a3a")
			for x: float in [-1.8, 1.8]: q.stab(Vector3(x, 0, -1.6), Vector3(x * 0.2, 4.6, 0), 0.18, "8a3a20"); q.stab(Vector3(x, 0, 1.6), Vector3(x * 0.2, 4.6, 0), 0.18, "8a3a20")
			q.rohr(Vector3(-0.1, 4.7, 0), Vector3(0.1, 4.7, 0), 0.6, 0.6, "2a2a2e", 0.5, 20); q.stab(Vector3(0, 4.7, 0.6), Vector3(0, 1.1, 0.4), 0.04, "17171b")
		"brunnen":
			q.rohr(Vector3(0, -0.2, 0), Vector3(0, 0.55, 0), 1.75, 1.7, "57565a", 0.95, 24); q.rohr(Vector3(0, 0.55, 0), Vector3(0, 0.6, 0), 1.45, 1.45, "2a6a80", 0.03, 24); q.rohr(Vector3(0, 0.5, 0), Vector3(0, 1.5, 0), 0.26, 0.2, "4a494c", 0.95, 12); q.rohr(Vector3(0, 1.5, 0), Vector3(0, 1.66, 0), 0.35, 0.8, "4a494c", 0.95, 20); q.rohr(Vector3(0, 1.64, 0), Vector3(0, 1.67, 0), 0.72, 0.72, "2a6a80", 0.03, 20)
			var o := Quader.new(); for i in 10: var a := i * TAU / 10; o.stab(Vector3(cos(a), 1.62, sin(a)) * Vector3(0.78, 1, 0.78), Vector3(cos(a) * 0.95, 0.6, sin(a) * 0.95), 0.035, "bfe6f4", 0.05, 0.25)
			o.rohr(Vector3(0, 1.6, 0), Vector3(0, 2.35, 0), 0.05, 0.02, "d8f2fa", 0.05, 8, 0.3); _teil(g, o, Vector3.ZERO, "wasser", nr, d)
		"denkmal": q.kiste(Vector3(1.5, 0.35, 1.5), Vector3(0, 0.1, 0), "57565a", 0.95, 0, 8); q.kiste(Vector3(1.0, 0.7, 1.0), Vector3(0, 0.6, 0), "4a494c", 0.95, 0, 8); for i in 5: q.kiste(Vector3(0.72 - i * 0.07, 0.42, 0.72 - i * 0.07), Vector3(0, 1.15 + i * 0.42, 0), "4a494c", 0.95, 0, 8); q.kiste(Vector3(0.6, 0.35, 0.04), Vector3(0, 0.62, 0.52), "b08a3a", 0.3)
		"kunst": _figur(q, nr)
		"kreuz": q.kiste(Vector3(1.0, 0.8, 1.0), Vector3(0, 0.3, 0), "57565a", 0.95, 0, 8); q.kiste(Vector3(0.36, 3.4, 0.32), Vector3(0, 2.3, 0), "4a494c", 0.95, 0, 8); q.kiste(Vector3(1.7, 0.36, 0.32), Vector3(0, 3.1, 0), "4a494c", 0.95, 0, 8)
		"schlot":
			for i in 13: q.rohr(Vector3(0, i * 2.0, 0), Vector3(0, i * 2.0 + 2.0, 0), 1.25 - i * 0.045, 1.205 - i * 0.045, "7a3a26" if i % 6 != 5 else "d8c8a0", 0.9, 18)
			q.rohr(Vector3(0, 25.6, 0), Vector3(0, 26.2, 0), 0.85, 0.85, "5a2a1c", 0.9, 18)
		"hahn": q.kiste(Vector3(0.4, 1.0, 0.4), Vector3(0, 0.45, 0), "57565a", 0.95, 0, 8); q.stab(Vector3(0, 0.8, 0.2), Vector3(0, 0.8, 0.4), 0.05, "b08a3a", 0.2)
		"fahne":
			q.rohr(Vector3.ZERO, Vector3(0, 8, 0), 0.07, 0.04, "d8dce0", 0.3, 10); q.rohr(Vector3(0, 8, 0), Vector3(0, 8.15, 0), 0.07, 0.07, "d9a400", 0.2, 8); var o := Quader.new(); var f: String = ["c01a22", "ffb80a", "17171b"][nr % 3]
			for i in 4: o.kiste(Vector3(0.03, 1.5, 0.62), Vector3(sin(i * 1.3) * 0.07, 0, 0.32 + i * 0.6), f, 0.8, 0, 0, Basis(Vector3.UP, cos(i * 1.3) * 0.18)); _teil(g, o, Vector3(0, 7.1, 0), "fahne", nr, d)
		"spielplatz": _spielplatz(g, q, d)
	g.add_child(q.bau(420)); return g
func _lok(g: Node3D, q: Quader) -> void: # Feldbahn mit zwei Loren voller Basalt
	for x: float in [-0.35, 0.35]: q.stab(Vector3(x, 0.12, -9), Vector3(x, 0.12, 9), 0.07, "6a5a50", 0.4)
	for i in 23: q.kiste(Vector3(1.2, 0.1, 0.2), Vector3(0, 0.05, -8.8 + i * 0.8), "4a3420", 0.95)
	var o := Vector3(0, 0.2, 3.6); q.kiste(Vector3(1.3, 0.35, 3.4), o + Vector3(0, 0.45, 0), "17171b", 0.6); q.kiste(Vector3(1.0, 0.85, 1.7), o + Vector3(0, 1.0, 0.7), "2a6a3a", 0.4); q.kiste(Vector3(1.3, 1.6, 1.2), o + Vector3(0, 1.4, -0.9), "2a6a3a", 0.4); q.kiste(Vector3(1.5, 0.1, 1.5), o + Vector3(0, 2.25, -0.9), "17171b", 0.5); q.kiste(Vector3(1.32, 0.55, 0.8), o + Vector3(0, 1.75, -0.9), "18222c", 0.08); q.kiste(Vector3(0.8, 0.5, 0.06), o + Vector3(0, 1.0, 1.56), "ffb80a", 0.4); q.rohr(o + Vector3(0.25, 1.4, 1.0), o + Vector3(0.25, 1.9, 1.0), 0.07, 0.07, "17171b", 0.5, 8); q.kiste(Vector3(0.24, 0.24, 0.1), o + Vector3(0, 1.55, 1.5), "fff0d0", 0.2, 1.0)
	for z: float in [4.5, 2.7, 0.2, -1.2, -3.8, -5.2]: for x: float in [-0.42, 0.42]: q.rohr(Vector3(x - 0.05, 0.42, z), Vector3(x + 0.05, 0.42, z), 0.27, 0.27, "3a3a3e", 0.5, 14)
	for k in 2: var z := -0.5 - k * 4.0; q.kiste(Vector3(0.9, 0.15, 2.0), Vector3(0, 0.62, z), "2a2a2e", 0.7); q.kiste(Vector3(1.0, 0.8, 1.8), Vector3(0, 1.1, z), "6a4a3a", 0.8); q.kiste(Vector3(1.25, 0.25, 2.0), Vector3(0, 1.5, z), "6a4a3a", 0.8); for i in 6: q.kiste(Vector3(0.42, 0.4, 0.45), Vector3(-0.3 + (i % 2) * 0.55, 1.68, z - 0.6 + (i / 2) * 0.55), "57565a", 0.95, 0, 8, Basis.from_euler(Vector3(i, i * 2, i * 3)))
	var l := Bau.schrift_label("LAVA-EXPRESS", 1.2, Bau.GELB, 80); l.position = o + Vector3(0.67, 0.45, 0.2); l.rotation.y = PI / 2; g.add_child(l)
func _figur(q: Quader, nr: int) -> void: # Basaltkunst: Affenkoenig mit Krug, Loewe, Stele
	var f := "4a494c"; q.kiste(Vector3(1.3, 0.9, 1.3), Vector3(0, 0.35, 0), "57565a", 0.95, 0, 8)
	match nr % 3:
		0:
			q.huelle([[-0.35, 1.35, 0.3, 0.45], [-0.1, 1.4, 0.42, 0.55], [0.2, 1.4, 0.38, 0.5], [0.35, 1.35, 0.25, 0.4]], f, 0.9, 2.4, 14); q.huelle([[-0.24, 2.12, 0.15, 0.18], [-0.05, 2.15, 0.27, 0.28], [0.18, 2.1, 0.24, 0.22], [0.32, 2.05, 0.12, 0.12]], f, 0.9, 2.2, 14)
			for e: float in [-1.0, 1.0]: q.rohr(Vector3(e * 0.24, 2.15, -0.02), Vector3(e * 0.36, 2.15, -0.02), 0.11, 0.11, f, 0.9, 10); q.stab(Vector3(e * 0.4, 1.7, 0), Vector3(e * 0.62, 1.35 if e < 0 else 2.0, 0.25), 0.17, f, 0.9); q.stab(Vector3(e * 0.2, 1.0, 0.1), Vector3(e * 0.24, 0.8, 0.35), 0.2, f, 0.9)
			q.rohr(Vector3(0.64, 2.0, 0.27), Vector3(0.64, 2.32, 0.27), 0.12, 0.13, "b08a3a", 0.3, 12); q.rohr(Vector3(0, 2.36, 0), Vector3(0, 2.46, 0), 0.22, 0.24, "b08a3a", 0.3, 12); for i in 6: var a := i * TAU / 6; q.kiste(Vector3(0.07, 0.16, 0.05), Vector3(sin(a) * 0.22, 2.52, cos(a) * 0.22), "b08a3a", 0.3, 0, 0, Basis(Vector3.UP, a))
		1:
			q.huelle([[-0.6, 1.25, 0.22, 0.28], [-0.2, 1.35, 0.28, 0.32], [0.3, 1.4, 0.3, 0.36], [0.5, 1.4, 0.2, 0.3]], f, 0.9, 2.3, 14); q.huelle([[0.28, 1.75, 0.3, 0.34], [0.45, 1.8, 0.4, 0.42], [0.62, 1.78, 0.3, 0.32], [0.85, 1.7, 0.16, 0.15]], f, 0.9, 2.1, 14); for x: float in [-0.18, 0.18]: for z: float in [-0.5, 0.42]: q.stab(Vector3(x, 1.2, z), Vector3(x, 0.8, z + 0.05), 0.15, f, 0.9)
			q.stab(Vector3(0, 1.35, -0.6), Vector3(0, 1.8, -0.85), 0.07, f, 0.9)
		2: for i in 6: q.kiste(Vector3(0.62 - i * 0.05, 0.46, 0.62 - i * 0.05), Vector3(0, 1.0 + i * 0.45, 0), f, 0.95, 0, 8, Basis(Vector3.UP, i * 0.28))
func _spielplatz(g: Node3D, q: Quader, d: Dictionary) -> void:
	var y := func(x: float, z: float) -> float: var p := g.transform * Vector3(x, 0, z); return Geo.ground(p.x, p.z) - g.position.y
	var h: float = y.call(-5, 0); for x: float in [-7.4, -2.6]: for e: float in [-1.0, 1.0]: q.stab(Vector3(x, h, e * 1.2), Vector3(x, h + 2.7, 0), 0.1, "c0301c")
	q.stab(Vector3(-7.4, h + 2.7, 0), Vector3(-2.6, h + 2.7, 0), 0.1, "c0301c")
	for i in 2:
		var o := Quader.new(); for e: float in [-0.25, 0.25]: o.stab(Vector3(e, 0, 0), Vector3(e, -2.1, 0), 0.025, "8a9096")
		o.kiste(Vector3(0.6, 0.05, 0.25), Vector3(0, -2.1, 0), "17171b", 0.8); _teil(g, o, Vector3(-6.2 + i * 2.4, h + 2.7, 0), "schaukel", i * 1.7, d)
	h = y.call(3, 0); for x: float in [2.2, 3.6]: for z: float in [-0.7, 0.7]: q.stab(Vector3(x, h - 0.2, z), Vector3(x, h + 3.1, z), 0.12, "8a6238", 0.9)
	q.kiste(Vector3(1.6, 0.1, 1.6), Vector3(2.9, h + 1.6, 0), "8a6238", 0.9, 0, 3); q.kiste(Vector3(1.9, 0.1, 1.0), Vector3(2.9, h + 3.25, -0.42), "ffb80a", 0.6, 0, 0, Basis(Vector3.RIGHT, 0.5)); q.kiste(Vector3(1.9, 0.1, 1.0), Vector3(2.9, h + 3.25, 0.42), "ffb80a", 0.6, 0, 0, Basis(Vector3.RIGHT, -0.5))
	q.kiste(Vector3(0.6, 0.06, 3.2), Vector3(2.9, h + 0.85, 2.2), "38a0d8", 0.2, 0, 0, Basis(Vector3.RIGHT, 0.52)); for e: float in [-0.3, 0.3]: q.kiste(Vector3(0.06, 0.25, 3.2), Vector3(2.9 + e, h + 0.95, 2.2), "38a0d8", 0.2, 0, 0, Basis(Vector3.RIGHT, 0.52))
	for i in 5: q.stab(Vector3(2.5, h + 0.3 + i * 0.3, -0.95), Vector3(3.3, h + 0.3 + i * 0.3, -0.95), 0.05, "b8bec4")
	h = y.call(0, 5); for i in 4: var a := i * PI / 2; q.kiste(Vector3(3.2, 0.3, 0.2), Vector3(sin(a) * 1.5, h + 0.1, 5 + cos(a) * 1.5), "8a5a30", 0.9, 0, 3, Basis(Vector3.UP, a))
	q.kiste(Vector3(2.9, 0.12, 2.9), Vector3(0, h + 0.08, 5), "d8c08a", 0.95, 0, 2)
