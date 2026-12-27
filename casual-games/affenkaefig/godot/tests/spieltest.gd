extends Node
# Spielt die offene Welt automatisch durch: godot --headless --path . --fixed-fps 60 -- probe=test
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.5); var ui: Oberflaeche = s.ui
	ok("Haeuser geladen", Geo.bo.size() > 13000, Geo.bo.size()); ok("Strassennetz", Geo.fahr.get_point_count() > 2000, Geo.fahr.get_point_count()); ok("Hoehe am Festival etwa null", absf(Geo.ground(0, 0)) < 3, Geo.ground(0, 0)); ok("Laacher See ist Wasser", Geo.water(-3700, -5000)); ok("Rathaus ist fest", Geo.cells.size() > 500)
	# Laufen
	s.hin(0, 90, 0); var a: Vector2 = s._p(); ui.knueppel = {an = true, id = 1, start = Vector2.ZERO, jetzt = Vector2(0, -85)}; await warte(2); var d: float = s._p().distance_to(a); ok("Laufen", d > 12 and d < 18, "%.1f m" % d); s.springen(); await warte(0.2); ok("Springen", s.me.y > 0.5, "%.1f" % s.me.y); ui.knueppel.an = false; await warte(1); ok("Landen", s.me.y == 0)
	# Steuerung: Finger wie am Handy
	s.hin(0, 90, 0); var tipp := func(id: int, p: Vector2, an: bool) -> void: var e := InputEventScreenTouch.new(); e.index = id; e.pressed = an; e.position = p; get_viewport().push_input(e, true)
	var zieh := func(id: int, p: Vector2, r: Vector2) -> void: var e := InputEventScreenDrag.new(); e.index = id; e.position = p; e.relative = r; get_viewport().push_input(e, true)
	var L := Vector2(150, ui.size.y - 300); tipp.call(-7, L, true); zieh.call(-7, L + Vector2(0, -90), Vector2(0, -90)); await warte(0.3); ok("Steuerkreuz auch mit negativer Fingernummer", ui.eingabe().y < -0.9, ui.eingabe())
	var b0: float = s.blick.x; tipp.call(4, Vector2(ui.size.x * 0.8, ui.size.y * 0.4), true); zieh.call(4, Vector2(ui.size.x * 0.7, ui.size.y * 0.4), Vector2(-70, 0)); ok("Laufen und umsehen zugleich", s.blick.x > b0 + 0.2 and ui.eingabe().y < -0.9); tipp.call(4, Vector2.ZERO, false)
	ui.menue(); await warte(0.1); tipp.call(-7, L, false); ui.los(); await warte(0.8); a = s._p(); await warte(0.5); ok("Nach dem Menue bleibt der Affe stehen", s._p().distance_to(a) < 0.1 and ui.eingabe() == Vector2.ZERO)
	for ri: Array in [[Vector2(90, 0), "rechts"], [Vector2(-90, 0), "links"], [Vector2(0, 90), "zurueck"]]: s.hin(0, 90, 0); tipp.call(2, L, true); zieh.call(2, L + ri[0], ri[0]); await warte(3); b0 = s.blick.x; d = s._p().distance_to(Vector2(0, 90)); tipp.call(2, L, false); ok("Geradeaus nach " + ri[1], absf(b0) < 0.01 and d > 18, "%.1f m" % d)
	# gegen Hauswaende
	var drin := 0; for q in 40: var k := Geo.near(-2187 + randf_range(-300, 300), -1012 + randf_range(-300, 300)); s.hin(Geo.P[k].x, Geo.P[k].y, randf() * TAU); s.me.merge({vx = randf_range(-8, 8), vz = randf_range(-8, 8)}, true); ui.knueppel = {an = true, id = 1, start = Vector2.ZERO, jetzt = Vector2(0, -85)}; await warte(0.6); drin += int(Geo.solid(s.me.x, s.me.z, 0.5))
	ui.knueppel.an = false; ok("Nie im Haus", drin == 0, drin)
	# Fahren
	s.hin(-263, -160, 1.826); var c: Auto = s.neu("sport", -260, -161, 1.826); await warte(0.2); ok("Auto in der Naehe", s.nah != null); s.benutzen(); ok("Einsteigen", s.auto != null); ui.knueppel = {an = true, id = 1, start = Vector2.ZERO, jetzt = Vector2(0, -85)}; await warte(3); ok("Fahren", s.auto.v > 15, "%.0f km/h" % (s.auto.v * 3.6)); ui.knueppel.an = false; s.benutzen(); ok("Aussteigen", s.auto == null)
	s.hin(-263, -160, 1.826); c = s.neu("kombi", -260, -161, 1.826); s._einsteigen(c); ui.modus(true); ui.knueppel = {an = true, id = 1, start = Vector2.ZERO, jetzt = Vector2(0, -95)}; await warte(1); ok("Gas auch mit Steuerkreuz", c.v > 5); ui.loslassen(); await warte(0.1); var gas: Vector2 = ui.knopf.sprung.mitte; var br: Vector2 = ui.knopf.feuer.mitte; tipp.call(1, gas, true); await warte(2.5); ok("Gas-Knopf", c.v > 10, "%.0f km/h" % (c.v * 3.6)); b0 = c.a; tipp.call(2, L, true); zieh.call(2, L + Vector2(80, 0), Vector2(80, 0)); await warte(0.6); ok("Lenken nach rechts", c.a < b0 - 0.2); tipp.call(2, L, false); tipp.call(1, gas, false); tipp.call(1, br, true); await warte(1.2); ok("Brems-Knopf", c.v < 3, "%.0f km/h" % (c.v * 3.6)); await warte(2); ok("Rueckwaerts", c.v < -3); tipp.call(1, br, false); s.benutzen(); ui.modus(false)
	# Fliegen
	c = s.neu("plane", -300, -146, 1.306); s._einsteigen(c); ui.knueppel = {an = true, id = 1, start = Vector2.ZERO, jetzt = Vector2(0, -85)}; await warte(9); ok("Fliegen", c.y > 40, "%.0f m" % c.y); s.benutzen(); await warte(0.2); ok("Absprung", s.auto == null and s.me.y > 30); ui.knueppel.an = false
	for i in 50: if s.me.y > 0: await warte(1)
	ok("Sicher gelandet", s.me.y == 0)
	# Navigation
	s.reise("rathaus"); await warte(0.3); s.setz_ziel(Geo.ort("fest")); await warte(0.3); ok("Route zum Festival", s.pfad.size() > 20, s.pfad.size()); ok("Strassenname", Geo.street(s._p().x, s._p().y) != "", Geo.street(s._p().x, s._p().y))
	# Leben in der Stadt
	await warte(12); ok("Verkehr", s.verkehr.size() > 2, s.verkehr.size()); ok("Fussgaenger", s.leute.size() > 2, s.leute.size()); ok("Parkende Autos", s.autos.size() > 5, s.autos.size()); var orte := {}; for v: Auto in s.verkehr: orte[v] = v.pos()
	await warte(6); var weit := 0; for v: Auto in s.verkehr: weit += int(orte.has(v) and v.pos().distance_to(orte[v]) > 8)
	ok("Verkehr faehrt", weit > 0, weit); s.melde(1.5); await warte(3); ok("Security kommt", s.polizei.size() > 0, s.polizei.size()); s.alarm = 0; s._ruhe()
	# Karte, Menue, Speichern
	s.setz_ziel(null)
	for druck: bool in [true, false]: var e := InputEventScreenTouch.new(); e.pressed = druck; e.position = ui.mini.get_rect().get_center(); get_viewport().push_input(e, true); await warte(0.2)
	ok("Karte bleibt offen", ui.gross != null and s.ziel == null); if ui.gross == null: ui.karte_auf()
	ui.gross.waehle(ui.size * 0.4); ok("Ziel ueber Karte", s.ziel != null and ui.gross == null); ui.menue(); await warte(0.2); ok("Menue haelt die Figur an", ui.eingabe() == Vector2.ZERO); ui.los(); for id: String in Bau.D.looks: s.neuer_look(id); await warte(0.05)
	ok("Alle Affen", s.affe != null); s.bananen = 77; s.sichern(); var f := ConfigFile.new(); f.load("user://stand.cfg"); ok("Spielstand", f.get_value("s", "bananen") == 77); for t in 5: s.reise(["fest", "abtei", "see", "bahn", "wand"][t]); await warte(0.6); ok("Reise " + ["fest", "abtei", "see", "bahn", "wand"][t], not Geo.water(s._p().x, s._p().y) and not Geo.solid(s._p().x, s._p().y, 1))
	# Rechenzeit der Spiellogik
	s.reise("rathaus"); await warte(3); var t0 := Time.get_ticks_usec(); for i in 200: s._process(1 / 60.0)
	var ms := (Time.get_ticks_usec() - t0) / 200000.0; ok("Rechenzeit je Bild", ms < 6, "%.2f ms" % ms); for i in 5: s.himmel.uhr = [60, 380, 500, 640, 760][i]; await warte(0.05)
	print("%d Pruefungen, %d Fehler" % [n, schlecht]); get_tree().quit(1 if schlecht else 0)
