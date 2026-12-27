class_name Vorplatz extends Node3D
# Bahnhofsvorplatz: Kiosk, Uhr, Fahrplan, Radstaender, Taxistand, Litfasssaeule, wartende Leute
const M := Vector2(-1449, -673) # Mitte, Blick zur Strasse ist -z
var g: Gassen; var da := false; var zeiger: Array[Node3D] = []; var leute: Array[Affe] = []; var tafel: Label3D; var t := 0.0; var weit := false
func _init(gassen: Gassen) -> void:
	g = gassen; var p := M + BUDE; g.L.append({p = p, n = Vector2(0, -1), w = PI, b = 3.6, h = 3.0, art = "imbiss", A = {n = [], f = "ffb80a", g = "Bananenwaffel", p = 2, w = "wurst"}, name = "BANANENBUDE", tuer = p + Vector2(0, -1.3), seite = 1.0, nr = 0})
	g._klotz(p, PI, Vector2(1.9, 1.3), 2.7); g._klotz(M + UHR, 0, Vector2(0.3, 0.3), 4.5); g._klotz(M + SAEULE, 0, Vector2(0.6, 0.6), 3.3)
	for b: Array in BAENKE: g._klotz(M + b[0], b[1], Vector2(0.9, 0.4), 0.8)
	var k: Dictionary = g.s.stadt.meta["%d_%d" % [floori(M.x / 256), floori(M.y / 256)]]; for x: float in [0.5, 6.3]: k.s.append([M.x + x, M.y - 4.7, -PI / 2, 2.0]) # Taxis
const BUDE := Vector2(-10.4, 0.2); const UHR := Vector2(-5.0, -2.4); const SAEULE := Vector2(-7.8, -2.6); const TAFEL := Vector2(-1.4, 0.2)
const BAENKE := [[Vector2(-6.6, 0), PI], [Vector2(-3.9, 0), PI]]
func _h(v: Vector2) -> float: return Geo.ground(M.x + v.x, M.y + v.y)
func _baue() -> void:
	da = true; var q := Quader.new(); var ort := func(v: Vector2, w: float) -> void: q.T = Transform3D(Basis(Vector3.UP, w), Vector3(M.x + v.x, _h(v), M.y + v.y))
	ort.call(BUDE, PI) # Bananenbude
	q.kiste(Vector3(3.6, 1.05, 2.4), Vector3(0, 0.52, 0), "ffb80a", 0.6, 0, 3); q.kiste(Vector3(3.4, 1.2, 0.1), Vector3(0, 1.7, -1.1), "f6efe4", 0.6); for e: float in [-1.72, 1.72]: q.kiste(Vector3(0.1, 1.5, 2.3), Vector3(e, 1.75, 0), "ffb80a", 0.6, 0, 3)
	q.kiste(Vector3(3.9, 0.08, 0.7), Vector3(0, 1.08, 1.2), "8a5a30", 0.6, 0, 3); q.kiste(Vector3(4.1, 0.14, 3.2), Vector3(0, 2.56, 0.25), "c01a22", 0.5, 0, 0, Basis(Vector3.RIGHT, 0.08)); q.kiste(Vector3(3.4, 0.05, 0.1), Vector3(0, 2.4, 1.0), "fff0cc", 0.3, 1.8)
	for i in 5: q.kiste(Vector3(0.4, 0.26, 0.3), Vector3(-1.3 + i * 0.65, 1.25, 0.95), ["ffd020", "8a4a1c", "ffd020", "f6efe4", "e86a9a"][i], 0.5)
	for i in 2: q.kiste(Vector3(3.2, 0.04, 0.3), Vector3(0, 1.5 + i * 0.42, -0.9), "8a5a30", 0.7); for x in 9: q.rohr(Vector3(-1.4 + x * 0.35, 1.52 + i * 0.42, -0.9), Vector3(-1.4 + x * 0.35, 1.76 + i * 0.42, -0.9), 0.06, 0.04, ["c0301c", "2a7a4a", "ffb80a", "1f5aa8"][(x + i) % 4], 0.3, 8)
	var bude := Bau.schrift_label("BANANENBUDE", 3.4, Bau.WEISS, 140); bude.transform = q.T * Transform3D(Basis(), Vector3(0, 2.86, 1.7)); add_child(bude); q.kiste(Vector3(3.8, 0.5, 0.08), Vector3(0, 2.86, 1.62), "17171b", 0.5)
	ort.call(UHR, PI) # Uhr
	q.rohr(Vector3(0, 0, 0), Vector3(0, 0.5, 0), 0.26, 0.2, "17171b", 0.5, 14); q.rohr(Vector3(0, 0.5, 0), Vector3(0, 3.7, 0), 0.08, 0.07, "17171b", 0.4, 12); q.rohr(Vector3(0, 4.15, -0.16), Vector3(0, 4.15, 0.16), 0.55, 0.55, "17171b", 0.4, 28); q.rohr(Vector3(0, 4.15, -0.17), Vector3(0, 4.15, 0.17), 0.48, 0.48, "fffaf0", 0.3, 28, 0.7)
	for e: float in [-1.0, 1.0]:
		for i in 12: var a := i * TAU / 12; q.kiste(Vector3(0.035, 0.1, 0.01), Vector3(sin(a) * 0.4, 4.15 + cos(a) * 0.4, e * 0.18), "17171b", 0.5, 0, 0, Basis(Vector3(0, 0, 1), -a))
		for l: float in [0.27, 0.39]: var z := Node3D.new(); z.transform = q.T * Transform3D(Basis(Vector3.UP, 0.0 if e > 0 else PI), Vector3(0, 4.15, e * 0.19)); add_child(z); var d := Node3D.new(); z.add_child(d); Karosse._kiste(d, Vector3(0.045 if l < 0.3 else 0.028, l, 0.012), Vector3(0, l / 2, 0), "c01a22" if l > 0.3 else "17171b", 0.5); zeiger.append(d)
	for b: Array in BAENKE: ort.call(b[0], b[1]); Gassen.bank(q, Vector3.ZERO)
	for e: float in [0.0, 8.0]: ort.call(Vector2(e, -2.6), 0.0); q.kiste(Vector3(1.6, 0.55, 1.0), Vector3(0, 0.25, 0), "5a5854", 0.9, 0, 8); q.kiste(Vector3(1.4, 0.5, 0.8), Vector3(0, 0.75, 0), "2a5a24", 0.95, 0, 7)
	ort.call(SAEULE, 0.0); Gassen.saeule(self, q, 0)
	ort.call(Vector2(4.0, 0.4), PI) # ueberdachte Radstaender
	for e: float in [-3.2, 3.2]: q.stab(Vector3(e, 0, 0.9), Vector3(e, 2.3, 0.9), 0.1, "4a4c50"); q.stab(Vector3(e, 2.3, 0.9), Vector3(e, 2.5, -1.0), 0.08, "4a4c50")
	q.kiste(Vector3(6.8, 0.07, 2.3), Vector3(0, 2.44, -0.1), "8a9aa0", 0.2, 0, 0, Basis(Vector3.RIGHT, 0.1))
	for i in 8: var x := -2.8 + i * 0.8; q.stab(Vector3(x, 0, 0.5), Vector3(x, 0.75, 0.5), 0.045, "b8bec4"); q.stab(Vector3(x, 0.75, 0.5), Vector3(x, 0.75, -0.3), 0.045, "b8bec4"); q.stab(Vector3(x, 0.75, -0.3), Vector3(x, 0, -0.3), 0.045, "b8bec4"); if i % 4 != 2: g._rad(q, Vector3(x + 0.17, 0, 0.05), ["c0301c", "1f5aa8", "2a7a4a", "e8e8e4", "ffb80a", "17171b"][i % 6])
	ort.call(TAFEL, PI) # Abfahrtstafel
	for e: float in [-0.9, 0.9]: q.stab(Vector3(e, 0, 0), Vector3(e, 2.5, 0), 0.08, "17171b")
	q.kiste(Vector3(2.0, 1.25, 0.12), Vector3(0, 1.9, 0), "0c1c4a", 0.3)
	for e: float in [0.0, PI]:
		var l := Label3D.new(); l.font_size = 40; l.outline_size = 0; l.pixel_size = 0.0036; l.shaded = false; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; l.visibility_range_end = 60; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; l.transform = q.T * Transform3D(Basis(Vector3.UP, e), Vector3(0, 1.9, 0.07 if e == 0 else -0.07)); add_child(l); l.name = "Tafel%d" % int(e)
	ort.call(Vector2(9.6, -3.2), PI); q.stab(Vector3.ZERO, Vector3(0, 2.7, 0), 0.07, "9aa0a6"); q.kiste(Vector3(0.8, 0.45, 0.05), Vector3(0, 2.5, 0), "f0d060", 0.4, 0.2)
	for e: float in [0.0, PI]: var l := Bau.schrift_label("TAXI", 0.66, Color("#17171b"), 90); l.transform = q.T * Transform3D(Basis(Vector3.UP, e), Vector3(0, 2.5, 0.03 if e == 0 else -0.03)); add_child(l)
	add_child(q.bau(330)); _tafeltext()
func _leute(an: bool) -> void:
	if not an: for o in leute: o.queue_free()
	if not an: leute.clear(); return
	for e: Array in [[Vector2(-10.2, -1.9), 0.1], [Vector2(-6.4, -0.08), PI], [Vector2(-4.1, -0.08), PI], [Vector2(-1.5, -1.9), 0.0], [Vector2(2.6, -2.2), 1.5], [Vector2(3.8, -2.1), -1.6]]:
		var o := Affe.new(Affe.jemand()); o.scale = Vector3.ONE * randf_range(0.72, 0.84); o.position = Vector3(M.x + e[0].x, _h(e[0]), M.y + e[0].y); o.rotation.y = e[1]; add_child(o); leute.append(o)
func _tafeltext() -> void: # echte Wartezeit der Busse; der Zug faehrt nach Gefuehl
	var z := "ABFAHRT\n"; for h: Dictionary in g.bus.halte: if h.n == "Bahnhof": var m := g.bus.ankunft(h); z += "Shuttle %s   %s\n" % ["Innenstadt" if h.s < 200 else "Umlauf", "jetzt" if m < 5 else "%d:%02d" % [int(m) / 60, int(m) % 60]]
	z += "Express Affenkäfig   %s" % ("jetzt" if absf(g.s.bahn.v) < 0.1 and g.s.bahn.ort > 0 and absf(g.s.bahn.ort - g.s.bahn.halt) < 3 else "unterwegs"); for e in [0, 3]: var l := get_node_or_null("Tafel%d" % e) as Label3D; if l: l.text = z
func tick(dt: float) -> void:
	var d: float = g.s._p().distance_to(M); visible = d < 340 and Geo.tief == null; if not visible: return
	if not da: _baue()
	if (d < 95 and Geo.tief == null) != weit: weit = not weit; _leute(weit)
	t -= dt; if t <= 0 and d < 90: t = 1.0; _tafeltext(); var u: float = 10.0 + g.s.himmel.uhr / 790.0 * 24.0; for i in zeiger.size(): zeiger[i].rotation.z = -(fposmod(u / 12.0, 1) if i % 2 == 0 else fposmod(u, 1)) * TAU
	if weit:
		for i in leute.size():
			if i in [1, 2]: leute[i].sit(); leute[i].sk.position.y = -0.42
			elif i > 3: leute[i].dance(g.s.beat * 0.5 + i, 0)
			else: leute[i].run(0, 0)
static func taxi(c: Auto) -> void: # Dachschild
	Karosse._kiste(c.korpus, Vector3(0.62, 0.2, 0.18), Vector3(0, 1.56, 0.0), "ffd020", 0.4, 0.8)
	for e: float in [0.0, PI]: var l := Bau.schrift_label("TAXI", 0.44, Color("#17171b"), 60); l.position = Vector3(0, 1.56, 0.1 if e == 0 else -0.1); l.rotation.y = e; c.korpus.add_child(l)
