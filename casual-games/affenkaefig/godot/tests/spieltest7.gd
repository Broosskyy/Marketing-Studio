extends Node
# Siebter Teil: belebte Stadt mit Laeden, Moebeln, Hecken, Parkplaetzen, Bahnhofsvorplatz und Shuttlebus. probe=test7
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.5); s.ui.los(); seed(3); var g: Gassen = s.gassen
	ok("genug Laeden", g.L.size() >= 28, g.L.size()); var zu := []
	for d: Dictionary in g.L: var p: Vector2 = d.tuer + d.n * 1.1; if Geo.solid(p.x, p.y, 0.5): zu.append(d.name)
	ok("jede Ladentuer erreichbar", zu.is_empty(), zu); var kn := 0; var sp := []
	for q in Geo.P.size():
		if not Rect2(-2950, -2050, 2050, 1850).has_point(Geo.P[q]): continue
		for k in range(0, Geo.E[q].size(), 3):
			if Geo.E[q][k + 1] > 4 or Geo.E[q][k] < q: continue
			var z := Geo.P[Geo.E[q][k]]; var l := Geo.P[q].distance_to(z); kn += 1
			for t in range(0, int(l) + 1, 2): var m := Geo.P[q].lerp(z, t / maxf(l, 0.1)); if Geo.solid(m.x, m.y, 0.6): sp.append([Geo.street(m.x, m.y), m.round()]); break
	ok("Strassen im Ort frei", sp.size() <= 13, "%d von %d Stuecken zu %s" % [sp.size(), kn, sp.slice(0, 5)])
	await laeden(g); await bus(g); await platz_(g)
	print("ERGEBNIS Teil 7: ", n - schlecht, " von ", n); get_tree().quit(1 if schlecht else 0)
func laeden(g: Gassen) -> void:
	var fehl := []; var arten := {}
	for d: Dictionary in g.L:
		if arten.has(d.art) and d.name != "BANANENBUDE": continue
		arten[d.art] = 1; s.hin(d.tuer.x + d.n.x * 1.1, d.tuer.y + d.n.y * 1.1, atan2(-d.n.x, -d.n.y)); g.T0 = 0; g.zins = 0; await warte(0.1); s.bananen = 50; s.kampf.leben = 20; s.kampf.schild = 0; s.laden.schub = 0; var x0: int = s.xp; var look: String = s.look
		var t: String = s.tat(); if t != d.A.g: fehl.append([d.name, "Taste", t]); continue
		s.benutzen(); var w: String = d.A.w; var gut := false
		match w:
			"kaffee", "energy": gut = s.laden.schub > 10
			"wurst", "obst", "wasser", "brot": gut = s.kampf.leben > 20
			"mate", "bier": gut = s.kampf.schild > 0
			"look", "brille": gut = s.look != look or w == "brille"
			"xp": gut = s.xp != x0
			"zins": gut = s.bananen == 65 and g.tat() == ""
			"glueck": gut = s.bananen in [45, 57]
			"reise": gut = s._p().distance_to(d.p) > 100
			_: gut = true
		if not gut or (w not in ["zins", "glueck"] and s.bananen != 50 - d.A.p): fehl.append([d.name, w, s.bananen])
	ok("jede Ladenart wirkt", fehl.is_empty(), "%d Arten %s" % [arten.size(), fehl]); var d0: Dictionary = g.L[1]; s.hin(d0.tuer.x + d0.n.x * 1.1, d0.tuer.y + d0.n.y * 1.1, 0); g.T0 = 0; await warte(0.1); s.bananen = 0; s.benutzen(); ok("ohne Bananen gibt es nichts", s.bananen == 0)
	s.hin(-2060, -968, 0.5); await warte(3); ok("Kacheln der Gassen geladen", g.kacheln.size() > 3, g.kacheln.size()); ok("viele geparkte Autos", s.autos.size() >= 10, s.autos.size()); ok("mehr Leute im Ort", g.belebt)
	var k0 := g.kacheln.keys(); s.hin(400, 1500, 0); await warte(3); ok("alte Kacheln wieder weg", not k0.any(func(k: Variant) -> bool: return g.kacheln.has(k)), "%d vorher, %d draussen" % [k0.size(), g.kacheln.size()])
	ok("echte Hecken und Dachaufbauten geladen", FileAccess.get_file_as_bytes("res://data/laser.bin").decode_u32(0) > 10000 and FileAccess.get_file_as_bytes("res://data/laser.bin").decode_u32(4) > 3000)
	var w: Wahrzeichen = g.zeichen; s.hin(-1744, -1790, 0); await warte(2.5); var da := {}; for d: Dictionary in w.D: if d.o: da[d.art] = 1
	ok("Museumslay steht", da.has_all(["lok", "goepel", "bagger", "kran"]), da.keys()); s.hin(-2098, -1003, 0); await warte(2.5); ok("Museumslay weit weg wieder abgebaut", not w.D.any(func(d: Dictionary) -> bool: return d.o != null and d.p.distance_to(s._p()) > 720))
func bus(g: Gassen) -> void:
	var b := g.bus; ok("Linie mit Halten", b.halte.size() >= 8 and b.laenge > 5000, "%d Halte, %d m" % [b.halte.size(), b.laenge]); s.set_process(false); s.me.x = 900.0; s.me.z = 1500.0
	var da := {}; var vm := 0.0; var knick := 0.0; var weg := 0.0; var nah := 1e9; var alt := [b.B[0].m, b.B[0].a]
	for i in 12000: # zehn Minuten Linienbetrieb
		b.tick(0.05); var o := b.B[0]; vm = maxf(vm, o.v); knick = maxf(knick, absf(angle_difference(alt[1], o.a))); weg += o.m.distance_to(alt[0]); alt = [o.m, o.a]
		for e in b.B: if e.halt != null: da[e.halt.s] = 1
		if i % 20 == 0: for e in 4: for f in e: nah = minf(nah, b.B[e].m.distance_to(b.B[f].m) if absf(angle_difference(b.B[e].a, b.B[f].a)) < 1 else 99.0)
		if i % 1500 == 0: await get_tree().process_frame
	ok("alle Halte bedient", da.size() == b.halte.size(), da.size()); ok("Bus faehrt gleichmaessig", vm < 16 and weg > 4000 and knick < 0.13, "hoechstens %.1f m/s, %d m, Knick %.3f" % [vm, weg, knick]); ok("Busse fahren nicht ineinander", nah > 10.5, "%.1f m" % nah)
	s.set_process(true); var h: Dictionary = b.halte[0]; var o := b.B[1]; o.s = h.s - 25; o.v = 4.0; o.war = {}; o.warte = 0.0; o.halt = null; s.hin(h.p.x - 0.5, h.p.y - 0.4, 0)
	for i in b.B.size(): if i != 1: b.B[i].s = fposmod(o.s + b.laenge * (0.25 + 0.2 * i), b.laenge) # kein anderer Bus soll den Halt belegen
	for i in 30: # kommt ein Fussgaenger dazwischen, wartet der Bus kurz
		if o.halt == null: await warte(1)
	ok("Bus haelt", o.halt != null and o.v == 0, o.s - h.s)
	o.warte = 20.0; var si := sin(o.a); var co := cos(o.a); s.hin(o.m.x - co * 2.0, o.m.y + si * 2.0, 0); await warte(0.4); ok("Mitfahren angeboten", s.tat() == "Mitfahren", s.tat()); s.benutzen(); o.warte = 0.1; var p0: Vector2 = s._p()
	for i in 30: if s._p().distance_to(p0) < 30: await warte(1)
	ok("man faehrt oben mit", s.mit and s._p().distance_to(p0) > 25 and s.me.y > 1.8, "%.0f m, %.1f m hoch" % [s._p().distance_to(p0), s.me.y]); s.benutzen(); await warte(1); ok("Aussteigen", not s.mit and not Geo.solid(s.me.x, s.me.z, 0.5) and s.me.y < 0.1)
	var p := Vector3(o.m.x + 0.4, o.m.y + 0.3, 0); var q: Vector3 = b.stosse(p, 0.55, 0); ok("Bus ist fest", absf(b.lokal(o, Vector2(q.x, q.y)).x) > 1.7 or absf(b.lokal(o, Vector2(q.x, q.y)).y) > 5.6)
	s.hin(o.m.x + sin(o.a) * 18, o.m.y + cos(o.a) * 18, 0); s.set_process(false); var vorn: Vector2 = b.punkt(o.s + 20); s.me.x = vorn.x; s.me.z = vorn.y; o.warte = 0.0; o.frei = 0.0; for i in 100: b.tick(0.05)
	ok("Bus bremst vor Leuten", o.v < 0.3 and b._hindernis(o, s._p()) > 0.0 or b._hindernis(o, s._p()) > 90, "%.1f m/s, %.1f m" % [o.v, b._hindernis(o, s._p())]); s.set_process(true)
func platz_(g: Gassen) -> void:
	s.hin(Vorplatz.M.x, Vorplatz.M.y - 6, 0); await warte(6); ok("Vorplatz steht mit Leuten", g.vorplatz.da and g.vorplatz.leute.size() >= 6); var taxi := 0
	for c: Auto in s.autos: if c.spot and c.spot.r >= 2: taxi += 1
	ok("zwei Taxis", taxi == 2, taxi); var tf := g.vorplatz.get_node_or_null("Tafel0") as Label3D; ok("Abfahrtstafel", tf != null and tf.text.contains("Shuttle"), tf.text.replace("\n", " | ") if tf else "")
