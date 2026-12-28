extends Node
# Dreizehnter Teil: Hangar 5 mit Buehne, Theke und DJ-Set. probe=test13
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func taste(k: Key) -> void:
	for an: bool in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = an; Input.parse_input_event(e); Input.flush_buffered_events()
func tipp(p: Vector2) -> void:
	for an: bool in [true, false]: var e := InputEventScreenTouch.new(); e.index = 1; e.pressed = an; e.position = p; if s.pult.feld: s.pult.feld._input(e) # Lage in Bildpunkten der Oberflaeche
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 600; await warte(0.5); s.ui.los(); s.vulkan.naechste = 1e9; s.stand.set_value("s", "set", 0); var P: Pult = s.pult; var h: Hangar = s.fest.szenen.hangar.halle; var t: float = Hallen.L[10].tief
	s.reise("set"); await warte(0.6); ok("Lichtsaeule in der Halle", s.einsatz.nahe == "set" and Hallen.drin(s._p()) == 10, [s.einsatz.nahe, s._p()]); ok("Platz ist frei", not Geo.solid(s.me.x, s.me.z, 0.3))
	ok("eigener Track laeuft", s.ton.hangar.playing and s.ton.hangar.volume_db > -8 and s.ton.fern.volume_db < -30, [s.ton.hangar.volume_db, s.ton.fern.volume_db]); ok("Track so lang wie der grosse", absf(s.ton.hangar.stream.get_length() - s.ton.fest.stream.get_length()) < 0.02, s.ton.hangar.stream.get_length())
	var am: float = -99.0; for i in 120: await get_tree().process_frame; am = maxf(am, h.co2[0].get_instance_shader_parameter("p") if h.co2[0].visible else 0.0)
	h.puste(s.beat); await warte(0.4); ok("CO2 schiesst hoch", h.co2[0].visible); ok("Riese nickt", h.riese.kopf.rotation.length() > 0.02); var o := Hangar.stelle(0, 0, 15 - t); ok("Gang bis zur Buehne", not Geo.solid(o.x, o.z, 0.3)); o = Hangar.stelle(10, 0, 4 - t); ok("Buehne ist fest", Geo.solid(o.x, o.z, 0.3)); o = Hangar.stelle(0, 0, t + 15); ok("Einlass ist offen", not Geo.solid(o.x, o.z, 0.3))
	# Laufweg vom Einlass bis vor die Buehne
	o = Hangar.stelle(0, 0, t + 34); s.hin(o.x, o.z, atan2(-Hallen.L[10].n[0], -Hallen.L[10].n[1])); s.blick = Vector2(s.me.a, 0.2); s.probe["gas"] = "1"; await warte(9.0); s.probe.erase("gas"); var d: Vector2 = s._p() - Vector2(h.global_position.x, h.global_position.z); ok("zu Fuss durch die Schlange hinein", Hallen.drin(s._p()) == 10, d)
	# Theke
	o = Hangar.stelle(-24.9, 0, 0.5); s.hin(o.x, o.z, 0.0); await warte(0.3); ok("Theke bietet Trinken an", s.tat() == "Trinken", [s.tat(), s._p()]); s.bananen = 10; s.kampf.leben = 20; s.benutzen(); ok("Mate heilt und kostet", s.bananen == 7 and s.kampf.leben == s.kampf.voll(), s.bananen)
	# Set mit Tasten, alles getroffen
	s.reise("set"); await warte(0.3); var geld: int = s.bananen; s.benutzen(); await warte(0.3); ok("Set beginnt", P.an and s.einsatz.an == "set" and s.ui.gross == P.feld); ok("Affe steht am Pult", s.affe.position.distance_to(Hangar.stelle(0, 2.4, Hangar.PULT - t)) < 0.3 and not s.fest.szenen.hangar.dj[0].visible, s.affe.position); ok("dichter werdende Noten", P.noten.size() > 60 and P.noten.filter(func(q: Array) -> bool: return q[0] < 16).size() * 2 < P.noten.filter(func(q: Array) -> bool: return q[0] >= 48).size(), P.noten.size())
	var K := [KEY_D, KEY_F, KEY_J, KEY_K]; var nr := 0; var beide := false
	while P.an:
		for q: Array in P.noten: if q[2] == 0 and absf(s.beat - P.von - q[0]) < 0.08: taste(K[q[1]] if nr % 2 else [KEY_LEFT, KEY_DOWN, KEY_UP, KEY_RIGHT][q[1]]); nr += 1
		await get_tree().process_frame; if P.kombo >= 20 and s.beben > 0: beide = true
	ok("alle Noten getroffen", P.treffer == P.noten.size() and P.beste == P.treffer, [P.treffer, P.noten.size()]); ok("Halle feiert mit", beide and h.b_co2 > P.von); ok("Belohnung", s.bananen >= geld + 180, s.bananen - geld); ok("danach wieder normal", s.ui.gross == null and s.einsatz.an == "" and not Geo.solid(s.me.x, s.me.z, 0.3) and s.fest.szenen.hangar.dj[0].visible); ok("Rekord gemerkt", s.stand.get_value("s", "set", 0) == P.punkte, P.punkte)
	# nichts tun: Halle leer
	await warte(0.5); s.einsatz.starte("set"); var z0: float = s.beat; while P.an and s.beat - z0 < 90: await get_tree().process_frame
	ok("ohne Treffer ist die Halle leer", s.beat - z0 < 60 and s.einsatz.an == "", s.beat - z0)
	# Finger: Spur antippen, dann abbrechen
	s.ui.modus(true); s.einsatz.starte("set"); while s.beat < P.von + P.noten[0][0]: await get_tree().process_frame
	var m := P.feld.masse(); tipp(Vector2(m[0] + m[1] * (P.noten[0][1] + 0.5), m[2])); ok("Finger trifft", P.treffer == 1, P.treffer); tipp(P.feld.zu().get_center()); await warte(0.2); ok("Kreuz bricht ab", not P.an and s.ui.gross == null and s.ui.menu == null, [P.an, s.ui.gross, s.ui.menu, s.ui.rand, s.ui.size]); s.einsatz.starte("set"); await warte(0.2); taste(KEY_M); ok("Karte stoert das Set nicht", P.an and s.ui.gross == P.feld); taste(KEY_ESCAPE); await warte(0.2); ok("Esc bricht ab", not P.an and s.ui.menu == null)
	s.einsatz.starte("set"); await warte(0.2); s.reise("fest"); await warte(0.3); ok("Reisen beendet das Set", not P.an, P.an); print("FERTIG %d/%d" % [n - schlecht, n]); get_tree().quit()
