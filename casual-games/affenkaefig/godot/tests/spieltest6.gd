extends Node
# Sechster Teil: ruhige Kamera und Steuerung. Laeuft und faehrt quer durchs Gelaende und zaehlt Spruenge. probe=test6
const WEGE := [["Festival Buden", 40, 60, 2.4], ["Zaun entlang", -60, 168, -1.5], ["Buehne", 0, -20, 3.1], ["Bahnhof", -1440, -690, 1.2], ["Rathaus", -2187, -1000, 0.4], ["Hangar", -9, 405, 0.2], ["Markt", -1186, -350, -2.4], ["Camp", 150, 60, 0.8]]
var s: Node; var n := 0; var schlecht := 0; var ges := {ort = 0, nah = 0, neig = 0, dreh = 0}; var c0 := {}; var dach := 0; var folge := 0
func im_dach() -> bool: # steckt die Kamera in einem Koerper oder klebt sie knapp ueber einem flachen Dach?
	var k: Vector3 = s.cam.global_position
	for i: int in Geo.cells.get(Vector2i(floori(k.x / Geo.CS), floori(k.z / Geo.CS)), PackedInt32Array()):
		var q := i * 4; if k.x < Geo.bb[q] or k.x > Geo.bb[q + 1] or k.z < Geo.bb[q + 2] or k.z > Geo.bb[q + 3] or minf(Geo.bb[q + 1] - Geo.bb[q], Geo.bb[q + 3] - Geo.bb[q + 2]) < 1.8: continue
		var o: int = Geo.bo[i]; if Geo.B[o + 2] > 1.4 and k.y < Geo.B[o + 3] + Geo.B[o + 2] + 0.25 and Geo.inside(o, k.x, k.z) and not Geo.solid(s.me.x, s.me.z, s.me.y): return true
	return false
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func bild() -> Dictionary: var f: Vector3 = -s.cam.global_basis.z; var p: Vector3 = s._p3(); return {p = Vector2(p.x, p.z), d = s.cam.global_position.distance_to(p), h = asin(clampf(f.y, -1, 1)), a = atan2(f.x, f.z) - s.blick.x, b = s.blick.x}
func zaehle(z: Dictionary, vmax: float) -> void:
	var c := bild()
	if c0.size():
		if c.p.distance_to(c0.p) > vmax: z.ort += 1
		if absf(c.d - c0.d) > 0.22: z.nah += 1
		if absf(c.h - c0.h) > 0.03: z.neig += 1
		if absf(angle_difference(c.a, c0.a)) > 0.03: z.dreh += 1
	c0 = c
func bilder(i: int) -> float: return [0.0166, 0.0333, 0.0166, 0.05, 0.0166, 0.0166, 0.0333, 0.025][i % 8] # so ungleichmaessig wie ein Handy
func schritt(i: int) -> void: s._process(bilder(i)) # die Uhr stellt der Test selbst
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.5); s.ui.los(); seed(5); s.set_process(false); var hk: bool = s.probe.get("nur") == "hoch"; if hk: s.ui.modus(true); s.get_window().size = Vector2i(480, 900); s.ui._masse(); await warte(0.1)
	var bm := s.get_viewport().get_visible_rect().size as Vector2; print("Bildmass ", bm)
	for w: Array in WEGE:
		s.hin(w[1], w[2], w[3]); for i in 60: schritt(i)
		var z := {ort = 0, nah = 0, neig = 0, dreh = 0}; c0 = {}; s.ui.knueppel = {an = true, id = 1, start = Vector2.ZERO, jetzt = Vector2(0, -90)}; var start: Vector2 = s._p(); var weit := 0.0; var zit := 0.0; var alt := 0.0
		for i in 600:
			if i % 80 < 20: s.drehen(Vector2([4, -7, 9, -5][i / 80 % 4], 0))
			schritt(i); if i % 40 == 0: await get_tree().process_frame
			zaehle(z, 0.75); weit = maxf(weit, start.distance_to(s._p())); if i % 80 > 45: zit = maxf(zit, absf(c0.d - alt)) if s.kd > 5 else zit
			alt = c0.d; if i % 5 == 0 and im_dach():
				folge += 1; if folge < 2: continue # ein einzelnes Bild beim Umbiegen um eine Ecke darf sein
				dach += 1; print("Dachstelle ", w[0], " Bild ", i, " Kamera ", s.cam.global_position, " Figur ", s._p3(), " kd ", s.kd, " hoch ", s.hoch)
			elif i % 5 == 0: folge = 0
		s.ui.knueppel.an = false; for k: String in ges: ges[k] += z[k]
		ok(w[0] + ": ruhig", z.ort + z.dreh == 0 and z.neig < 2 and z.nah < 10, "%s  gelaufen bis %.0f m, Abstand schwankt %.3f m je Bild" % [z, weit, zit])
	ok("Kamera nie im oder dicht ueber dem Dach", dach == 0, dach)
	if hk: ok("Hochformat", bm.y > bm.x); print("Teil 6 fertig: ", n, " Pruefungen, Fehler: ", schlecht); get_tree().quit(); return
	for id: String in ["fest", "camp", "bahnhof", "bahn", "rathaus", "keller", "halle", "platz", "drift", "kaefig", "getraenke", "bananen", "abtei", "see", "wand"]:
		s.reise(id); for i in 40: schritt(i)
		ok("Direkt hin " + id, not Geo.solid(s.me.x, s.me.z, 0.5) and s.kd > 3.5, "Kamera %.1f m, Dreh %.2f" % [s.kd, s.blick.x])
	var zu := []; for a: Auto in s.autos: if Geo.solid(a.x, a.z, 0.5): zu.append([a.art, a.x, a.z])
	ok("Autos stehen frei", zu.is_empty(), "%d Autos, eingemauert: %s" % [s.autos.size(), zu])
	# Auto mit Vollgas geradeaus: der Abstand darf nicht zittern
	var q := Geo.near(-300, -120, true); var c: Auto = s.neu("sport", -420, -88, 1.826); s._einsteigen(c); s.probe.gas = "1"; var m := 0.0; var a0 := 0.0
	for i in 420:
		schritt(i); var d := bild()
		if i > 200 and c.v > 15: m = maxf(m, absf(d.d - a0))
		a0 = d.d
	s.probe.erase("gas"); ok("Auto: Abstand ruhig", m < 0.12, "%.3f m je Bild bei %d km/h" % [m, c.v * 3.6]); s.benutzen(); s.hin(20, 60, 0.0)
	# Eingaben: Ausreisser und Nachzuegler
	var u: Oberflaeche = s.ui; u.modus(false); u.maus_zieht = true; var b0: float = s.blick.x
	for i in 10: var e := InputEventMouseMotion.new(); e.screen_relative = Vector2(3, 0); u._input(e)
	var normal: float = absf(s.blick.x - b0); b0 = s.blick.x; var gross := InputEventMouseMotion.new(); gross.screen_relative = Vector2(900, 0); u._input(gross); ok("Maus dreht", normal > 0.1, normal); ok("Maus-Ausreisser verworfen", absf(s.blick.x - b0) < 0.01, s.blick.x - b0); u.maus_zieht = false
	var t := InputEventScreenTouch.new(); t.pressed = true; t.index = 7; t.position = Vector2(100, u.size.y * 0.7); u._input(t); var gr: Vector2i = s.get_window().content_scale_size; var mk := InputEventMouseButton.new(); mk.pressed = true; mk.button_index = MOUSE_BUTTON_LEFT; mk.position = t.position; u._input(mk)
	ok("Nachgereichter Mausklick schaltet nicht um", u.touch and s.get_window().content_scale_size == gr and u.knueppel.an); t.pressed = false; u._input(t); ok("Knueppel losgelassen", not u.knueppel.an)
	# eingeklemmt: nicht zur Strasse springen
	s.hin(-9, 405, 0.2); schritt(0); schritt(1); var P: Vector2 = s._p(); s.frei_da = P; var h: int = 0
	for i in Geo.bo.size(): if Geo.B[Geo.bo[i] + 2] > 5: h = i; break
	var o: int = Geo.bo[h]; var mitte := Vector2((Geo.bb[h * 4] + Geo.bb[h * 4 + 1]) / 2, (Geo.bb[h * 4 + 2] + Geo.bb[h * 4 + 3]) / 2); s.frei_da = mitte + Vector2(3, 0); s.me.x = mitte.x; s.me.z = mitte.y; s.klemmt = 0.0; schritt(0); ok("Eingeklemmt: kein Sprung zur Strasse", s._p().distance_to(mitte) < 40, "%.1f m" % s._p().distance_to(mitte))
	print("Teil 6 Summe: ", ges); print("Teil 6 fertig: ", n, " Pruefungen, Fehler: ", schlecht); get_tree().quit()
