extends Node
# Fuenfter Teil: Laeden, Pfand, Einkaufsauftrag, Feuerwerk, Drohnen, Buehnen. godot --headless --path . --fixed-fps 60 -- probe=test5
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func steh(l: Laden, p: Vector2) -> void: s.me.x = l.o.x + p.x; s.me.z = l.o.y + p.y; await warte(0.1)
func nimm(l: Laden, id: String) -> bool:
	for p in l.plaetze: if p.id == id: await steh(l, p.p); var alt := l.korb.size(); s.benutzen(); return l.korb.size() == alt + 1
	return false
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.5); s.ui.los(); var l: Laden = s.laden; ok("Fuenf Laeden mit Eingang", l.tueren.size() == 5, l.tueren.size()); s.bananen = 0
	for id: String in l.tueren:
		var t: Dictionary = l.tueren[id]; var v: Vector2 = t.p + t.n * 1.6; s.hin(v.x, v.y); await warte(0.2); ok(id + ": Tuer erreichbar", s.tat() == "Reingehen", s.tat()); s.benutzen(); await warte(0.3); ok(id + ": drinnen", Geo.tief == l and absf(s.affe.position.y - Laden.TIEFE) < 0.1 and not s.stadt.visible, s.affe.position.y)
		var schlimm := []
		for p in l.plaetze: var q := l.schiebe(l.o.x + p.p.x, l.o.y + p.p.y, 0.55); if Vector2(q.x, q.y).distance_to(l.o + p.p) > 0.7: schlimm.append(p.id)
		ok(id + ": alles erreichbar", schlimm.is_empty() and l.plaetze.size() >= 4, "%d Plaetze %s" % [l.plaetze.size(), schlimm]); var weg := 0.0; var h0: Vector2 = l.kunden[0].zu; await warte(3)
		for k in l.kunden: if l.schiebe(k.x + l.o.x, k.z + l.o.y, 0.2).z > 0.25: weg += 1
		ok(id + ": Kunden stehen nicht im Regal", weg == 0, weg)
		# gegen die Wand rennen
		s.me.x = l.o.x + 2; s.me.z = l.o.y + l.D - 2; s.ui.knueppel = {an = true, id = 1, start = Vector2.ZERO, jetzt = Vector2(0, -90)}; s.blick.x = 0.4; await warte(1.2); s.ui.knueppel.an = false; ok(id + ": Wand haelt", not l.fest(s.me.x, s.me.z), "%.1f %.1f" % [s.me.x - l.o.x, s.me.z - l.o.y])
		if id == "bananen":
			ok("Ware nehmen", await nimm(l, "obst")); ok("Dose nehmen", await nimm(l, "dose")); ok("Preis", l.preis() == 4, l.preis())
			for p in l.plaetze: if p.id == "kasse": await steh(l, p.p)
			ok("Kasse bietet Zahlen", s.tat() == "Zahlen", s.tat()); s.benutzen(); ok("Ohne Geld kein Einkauf", l.korb.size() == 2); s.bananen = 50; s.kampf.leben = 20; s.benutzen(); await warte(1); ok("Bezahlt und gegessen", l.korb.is_empty() and s.bananen == 46 and s.kampf.leben == 100, "%d %d" % [s.bananen, s.kampf.leben])
		if id == "getraenke":
			await nimm(l, "mate"); await nimm(l, "energy"); for p in l.plaetze: if p.id == "kasse": await steh(l, p.p)
			s.kampf.schild = 0; s.benutzen(); ok("Mate gibt Schild, Energy Tempo", s.kampf.schild == 50 and l.tempo() > 1, s.kampf.schild); ok("Leergut im Beutel", l.pfand == 2, l.pfand); var g: int = s.bananen
			for p in l.plaetze: if p.id == "pfand": await steh(l, p.p)
			ok("Automat nimmt Pfand", s.tat() == "Pfand", s.tat()); s.benutzen(); ok("Pfand ausgezahlt", s.bananen == g + 2 and l.pfand == 0)
		if id == "sparaffe": await nimm(l, "chips")
		await steh(l, Vector2(4.4 if Laden.ORTE[id].art != "brot" else l.W / 2, l.D - 1.4)); ok(id + ": Ausgang", s.tat() in ["Rausgehen", "Abhauen"], s.tat()); s.benutzen(); await warte(0.3); ok(id + ": wieder draussen", Geo.tief == null and s.stadt.visible and s._p().distance_to(t.p) < 8, s._p().distance_to(t.p))
		if id == "sparaffe": ok("Klauen ruft die Security", s.alarm > 0.5, s.alarm); s.alarm = 0; s._ruhe()
	# Auftrag
	var e: Vector2 = Einsatz.ORTE.einkauf.ort; s.hin(e.x, e.y); await warte(0.4); ok("Einkauf: Start", s.tat() == "Start", s.tat()); s.benutzen(); await warte(0.2); ok("Einkauf laeuft", s.einsatz.an == "einkauf" and "Mate" in s.einsatz.text, s.einsatz.text); l.hinein("getraenke"); await nimm(l, "mate"); l._zahlen(); l.hinauf(); l.hinein("dschungel")
	for w: String in ["wurst", "obst", "holz", "feuer"]: ok("Dschungel hat " + w, await nimm(l, w))
	s.bananen = maxi(s.bananen, 25); l._zahlen(); l.hinauf(); await warte(0.3); ok("Einkauf: alles da", s.einsatz.phase == 1, s.einsatz.text); ok("Batterie steht draussen", l.batterie.has("m")); await warte(3); var r := 0
	for k in s.fest.raketen: r += int(k.t >= 0)
	ok("Raketen fliegen", r > 0, r); var geld: int = s.bananen; s.hin(140, 60); await warte(0.4); ok("Einkauf geschafft", s.einsatz.an == "" and s.bananen >= geld + 140, s.bananen - geld)
	for id: String in ["keller", "halle", "platz", "drift", "kaefig", "getraenke", "bananen"]: s.reise(id); await warte(0.2); ok("Direkt hin: " + id, s.stosse(s.me.x, s.me.z, 0.4).z < 0.1 and s._p().length() > 5, s._p())
	s.ui.menue(); await warte(0.2); s.ui.los(); s.ui.karte_auf(); await warte(0.2); s.ui.karte_zu(); ok("Menue und Karte", s.ui.menu == null and s.ui.gross == null)
	# Pfandflaschen auf dem Festival
	s.hin(-30, 60); await warte(6); ok("Leergut liegt herum", l.leer.size() > 3, l.leer.size()); if l.leer.size(): s.hin(l.leer[0].p.x, l.leer[0].p.y); await warte(0.2); ok("Flasche aufgesammelt", l.pfand > 0, l.pfand)
	# Nacht: Drohnen und Feuerwerk
	s.himmel.uhr = 640; await warte(12); ok("Drohnenshow bei Nacht", s.marken.drohnen.visible); s.fest.grosse_show(); await warte(2); r = 0
	for k in s.fest.raketen: r += int(k.t >= 0)
	ok("Grosse Show", r >= 2, r); ok("Sieben Buehnen mit Publikum", s.fest.szenen.size() == 7 and s.fest.szenen.values().all(func(z: Dictionary) -> bool: return z.menge.size() > 0), s.fest.szenen.size()); var m := 0
	for z: Dictionary in s.fest.szenen.values(): for g: MultiMeshInstance3D in z.menge: if g.visibility_range_begin == 0: m += g.multimesh.instance_count
	ok("Viele Leute", m > 1500, m); print("Teil 5 fertig: ", n, " Pruefungen, Fehler: ", schlecht); get_tree().quit()
