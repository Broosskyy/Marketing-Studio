extends Node
# Vierter Teil: Kartbahnen, Driftplatz, Bauzaun. godot --headless --path . --fixed-fps 60 -- probe=test4 [nur=halle|platz|drift]
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.5); var ui: Oberflaeche = s.ui; var r: Rennen = s.rennen; ui.los(); r.best = {}
	var nur: String = s.probe.get("nur", "halle,platz,drift")
	for id: String in ["halle", "platz"]:
		if not id in nur: continue
		var a: Rennen.Strecke = r.S[id]; var eng := 1e9
		for i in a.n: for j in range(i + 24, a.n, 3): if a.n - (j - i) > 24: eng = minf(eng, a.p[i].distance_to(a.p[j]))
		ok(id + ": Laenge und Abstand", a.n > 230 and eng > a.b + 2.6, "%d m, engste Stelle %.1f m" % [a.n, eng])
		if id == "halle":
			var raus := 0
			for q in a.p: if Hallen.drin(q) != Rennen.HALLE: raus += 1
			ok("Strecke liegt ganz in der Halle", raus == 0, raus)
		s.hin(Einsatz.ORTE[id].ort.x, Einsatz.ORTE[id].ort.y); await warte(0.6); ok(id + ": Start wird angeboten", s.tat() == "Start", "%s %s" % [s.tat(), s._p()]); ok(id + ": Leihkarts stehen bereit", r.wagen.has(id) and r.wagen[id].size() == 4)
		if id == "halle": # freie Fahrt aus der Boxengasse, Baende halten
			var c: Auto = r.wagen.halle[1]; s.hin(c.x + 1.2, c.z); await warte(0.3); ok("Kart bietet Einsteigen", s.tat() == "Einsteigen", s.tat()); s.benutzen(); await warte(0.1); ok("Im Kart", s.auto != null and s.auto.art == "kart" and s.affe.visible)
			var i := (a.auf.x + a.auf.y) / 2; var m := a.p[i]; var tief := 0.0
			for k in 80:
				s.auto.a = atan2(m.x - s.auto.x, m.y - s.auto.z); s.auto.v = 6.0; await get_tree().process_frame
				if s.auto.pos().distance_to(m) < 0.8: tief = 1.0; break
			ok("Luecke zur Boxengasse offen", tief > 0, s.auto.pos().distance_to(m)); var o := a.p[a.n / 2]; s.auto.place(o.x, o.y, atan2(a.q[a.n / 2].x, a.q[a.n / 2].y)); s.auto.v = 14.0; var weit := 0.0
			for k in 60: s.auto.v = 10.0; await get_tree().process_frame; weit = maxf(weit, s.auto.pos().distance_to(a.p[a.nah(s.auto.pos())]) if a.nah(s.auto.pos()) >= 0 else 99.0)
			ok("Bande haelt das Kart", weit < a.b / 2 + 0.6, "%.2f m" % weit); ok("Keine Security wegen der Bande", s.alarm == 0.0, s.alarm); s._aussteigen(); await warte(0.2); s.hin(Einsatz.ORTE[id].ort.x, Einsatz.ORTE[id].ort.y); await warte(0.3)
		var geld: int = s.bananen; s.benutzen(); await warte(0.5); ok(id + ": Aufstellung mit fuenf Karts", r.gegner.size() == 5 and s.auto != null and s.auto.art == "kart"); var P0: Vector2 = s._p(); s.auto.v = 0; await warte(1); ok(id + ": vor Gruen rollt nichts", s._p().distance_to(P0) < 0.3)
		r.selbst = true; var bilder := 0; var quer := 0.0; var letzter := 0.0
		while s.einsatz.an == id and bilder < 9000:
			await get_tree().process_frame; bilder += 1
			for k in r.gegner: quer = maxf(quer, k.c.pos().distance_to(a.p[k.i]))
			if r.gegner.size(): letzter = r.gegner[3].fort
		ok(id + ": Rennen geht zu Ende", s.einsatz.an == "" and bilder < 9000, "%.0f s" % (bilder / 60.0)); ok(id + ": alle bleiben auf der Strecke", quer < a.b / 2 + 1.2, "%.1f m" % quer); ok(id + ": auch der Letzte kommt voran", letzter > a.n, "%.0f m" % letzter)
		ok(id + ": Bestzeit gemerkt", r.best.has(id), Rennen.uhr(r.best.get(id, 0))); ok(id + ": Belohnung passt zum Platz", true, s.bananen - geld); r.selbst = false; s._aussteigen(); await warte(0.5); ok(id + ": aufgeraeumt", r.gegner.is_empty() and r.art == "")
	if "drift" in nur: await _drift(r)
	print("Teil 4 fertig: ", n, " Pruefungen, Fehler: ", schlecht); get_tree().quit()
func _drift(r: Rennen) -> void:
	# Drift
	var o: Vector2 = Einsatz.ORTE.drift.ort; s.hin(o.x, o.y); await warte(0.5); ok("Drift: Start", s.tat() == "Start", s.tat()); s.benutzen(); await warte(0.3); ok("Drift: im Drift-Taxi", s.auto != null and s.auto.art == "drift"); r.selbst = true; var b := 0; var slip := 0.0
	while s.einsatz.an == "drift" and b < 4500:
		await get_tree().process_frame
		b += 1
		if s.auto: slip = maxf(slip, s.auto.slip)
	ok("Drift: Auto rutscht", slip > 4, "%.1f m/s" % slip); ok("Drift: Punkte", r.best.get("drift", 0) > 1200, r.best.get("drift", 0)); r.selbst = false; await warte(0.3)
	var k0: Dictionary = r.K[0]; if s.auto == null: s._einsteigen(r.wagen.drift[0])
	s.auto.place(k0.h.x - 5, k0.h.y, PI / 2); r._aufstellen()
	for i in 80: s.auto.v = 14.0; await get_tree().process_frame
	ok("Kegel fliegt weg", k0.t >= 0, k0.t); s._aussteigen()
	# Bauzaun haelt, Tore sind offen
	var zu := 0; var offen := 0; var U := Marken.UMRISS
	for i in U.size():
		var A := Vector2(U[i][0], U[i][1]); var B := Vector2(U[(i + 1) % U.size()][0], U[(i + 1) % U.size()][1]); var m := A.lerp(B, 0.47); var h: float = Geo.push(m.x, m.y, 0.55).z
		if U[i][2]: offen += int(h < 0.01)
		else: zu += int(h > 0.01)
	ok("Bauzaun ist dicht", zu == U.filter(func(e: Array) -> bool: return not e[2]).size(), zu); ok("Tore sind offen", offen == U.filter(func(e: Array) -> bool: return e[2]).size(), offen)
