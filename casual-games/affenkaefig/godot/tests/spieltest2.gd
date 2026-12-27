extends Node
# Zweiter Teil: Hubschrauber, Gleiter, Waffen, Geschichte und Lavakeller. godot --headless --path . --fixed-fps 60 -- probe=test2
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func klick() -> void: # Gespraech ganz durchlesen
	for i in 8: if s.aufgabe.dialog.size(): s.benutzen()
func zu(id: String) -> void: var o: Vector3 = s.aufgabe.leute[id].position; s.hin(o.x + 1.6, o.z + 1.0); await warte(0.2); ok("Reden mit " + id, s.tat() == "Reden", s.tat()); s.benutzen()
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.5); var ui: Oberflaeche = s.ui; var k: Kampf = s.kampf
	# Hubschrauber
	var c: Auto = s.neu("heli", -285, 63, 0.6); s._einsteigen(c); ui.modus(true); await warte(0.1); var hoch: Vector2 = ui.knopf.sprung.mitte; var runter: Vector2 = ui.knopf.feuer.mitte
	var tipp := func(id: int, p: Vector2, an: bool) -> void: var e := InputEventScreenTouch.new(); e.index = id; e.pressed = an; e.position = p; get_viewport().push_input(e, true)
	tipp.call(1, hoch, true); await warte(4); ok("Heli steigt", c.y > 25, "%.0f m" % c.y); tipp.call(1, hoch, false); await warte(1.5); var y0 := c.y; await warte(2); ok("Heli schwebt", absf(c.y - y0) < 1.5, "%.1f m" % (c.y - y0)); var p0 := c.pos()
	ui.knueppel = {an = true, id = 5, start = Vector2.ZERO, jetzt = Vector2(0, -90)}; await warte(3); ok("Heli fliegt vorwaerts", c.pos().distance_to(p0) > 50, "%.0f m" % c.pos().distance_to(p0)); ui.knueppel.an = false; s.feuer(); ok("Kokosnuss faellt", k.kugeln.size() == 1); await warte(4); ok("Kokosnuss platzt", k.kugeln.is_empty()); tipp.call(1, runter, true); await warte(9); ok("Heli landet", c.y < 0.1, "%.1f m" % c.y); tipp.call(1, runter, false); s.benutzen(); ui.modus(false)
	# Gleiter
	s.hin(0, 100, 0); s.me.y = 60.0; await warte(1.2); ok("Gleiter geht auf", s.gleit); var a: Vector2 = s._p(); ui.knueppel = {an = true, id = 5, start = Vector2.ZERO, jetzt = Vector2(0, -90)}; await warte(4); ok("Gleiter traegt weit", s._p().distance_to(a) > 45 and s.me.y > 25, "%.0f m, noch %.0f m hoch" % [s._p().distance_to(a), s.me.y]); ui.knueppel.an = false; await warte(14); ok("Gleiter landet", s.me.y == 0 and not s.gleit and k.leben > 99)
	# Waffen gegen ein stehendes Ziel
	s.hin(-150, 60, 0)
	for w: String in Kampf.REIHE:
		if w in ["faust", "bauen"]: continue
		k.hat[w] = true; k.raeume(); k.leben = 100; s.hin(-150, 60, 0); var nah: bool = w in ["hammer", "klinge"]; var g := k.neuer(-150, 62.4 if nah else 74.0, "block", 5000.0); g.art = "block"; k.nimm(w); await warte(0.6); g.t = 99.0
		g.x = -150.0; g.z = s.me.z + (2.4 if nah else 14.0); g.wach = false; await warte(0.1); s.blick = Vector2(0, 0.24); await warte(0.6)
		if not nah: var r := k.ziel(); var t: float = 16.0 / Vector2(r[1].x, r[1].z).length(); var p: Vector3 = r[0] + r[1] * t; g.x = p.x; g.z = p.z; g.y = p.y - 1.1 - Geo.ground(p.x, p.z) # genau ins Fadenkreuz
		seed(11); k.kreuz = 0.0; k.druck(true); await warte(1.0 if w in ["kraft", "fern"] else 0.3); k.druck(false); await warte(1.2); ok("Waffe " + w, g.hp < 5000, "%.0f Schaden" % (5000 - g.hp))
	k.raeume(); k.nimm("faust"); k.leben = 100
	# Einsatz Letzter Affe behaelt die Waffen
	k.hat.klinge = true; s.einsatz.starte("royale"); await warte(0.3); s.einsatz.ende(false); ok("Waffen bleiben nach dem Einsatz", k.hat.has("klinge") and k.hat.has("blaster")); s.me.y = 0.0
	# Geschichte
	var q: Aufgabe = s.aufgabe; q.stand = 0; q.laeuft = false; q.weiter(); var b0: int = s.bananen; var x0: int = s.xp
	await zu("dj"); klick(); ok("Auftrag laeuft", q.laeuft and s.ziel != null); await zu("rudi"); klick(); ok("Block-Affen da", k.gegner.size() == 6, k.gegner.size()); ok("Bassklinge erhalten", k.hand == "klinge")
	for g in k.gegner.duplicate(): k.verletze(g, 999, Vector3.ZERO)
	await warte(0.2); ok("Kampfauftrag fertig", q.stand == 2, q.stand); await zu("rudi"); klick(); await zu("toni"); klick(); ok("Ringe haengen", q.ringe.size() == 6 and q.stand == 3)
	c = s.neu("heli", -285, 63, 0); s._einsteigen(c); for i in 6: c.x = q.ringe[0].position.x; c.z = q.ringe[0].position.z; c.y = q.ringe[0].position.y - Geo.ground(c.x, c.z); c.vy = 0; c.sync(0); await warte(0.1)
	ok("Durch alle Ringe", q.stand == 4, q.stand); s.auto = null; await zu("toni"); klick(); await zu("carla"); klick(); ok("Boxen liegen da", q.dinge.size() == 8 and q.stand == 5)
	for i in 8: var d: Vector3 = q.dinge[0].position; s.hin(d.x, d.z); s.me.x = d.x; s.me.z = d.z; await warte(0.1)
	ok("Boxen gesammelt", q.stand == 6, q.stand); await zu("carla"); klick(); await zu("jupp"); klick(); ok("Affenkraft gelernt", k.hat.has("kraft") and q.stand == 7)
	# Lavakeller
	var v := Keller.EIN + Vector2(0, 1.5).rotated(-Keller.DREH); s.hin(v.x, v.y); await warte(0.2); ok("Eingang", s.tat() == "Hinab", s.tat()); s.benutzen(); await warte(0.3); ok("Im Keller", Geo.tief != null and absf(Geo.ground(0, 0) - Keller.TIEFE) < 0.1); var K: Keller = s.keller
	var z0 := Vector2i(((K.start - K.o0) / 5).floor()); var z1 := Vector2i(((K.thron - K.o0) / 5).floor()); var offen := [z0]; var weg := {z0: true}
	while offen.size(): var u: Vector2i = offen.pop_back(); for e: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]: if not weg.has(u + e) and not K.wand(u.x + e.x, u.y + e.y): weg[u + e] = true; offen.append(u + e)
	ok("Weg zum Thronsaal", weg.has(z1), "%d Felder" % weg.size()); ok("Gegner und Kisten im Keller", k.gegner.size() > 10 and k.kisten.size() == 3, "%d, %d" % [k.gegner.size(), k.kisten.size()]); var drin := 0
	for i in 30: s.me.x = K.start.x; s.me.z = K.start.y; s.blick.x = randf() * TAU; ui.knueppel = {an = true, id = 5, start = Vector2.ZERO, jetzt = Vector2(0, -90)}; k.leben = 100; await warte(0.8); drin += int(K.fest(s.me.x, s.me.z))
	ui.knueppel.an = false; ok("Nie im Fels", drin == 0, drin); s.me.x = K.thron.x; s.me.z = K.thron.y - 14; await warte(0.3); var bosse := 0; for g in k.gegner: bosse += int(g.art == "boss")
	ok("Genau ein Basstitan", bosse == 1, bosse); k.leben = 1e6; await warte(12); ok("Basstitan greift an", k.leben < 1e6, "%.0f Schaden" % (1e6 - k.leben)); k.leben = 100; k.verletze(K.titan, 1e5, Vector3.ZERO); await warte(0.2); ok("Basstitan besiegt", K.gewonnen and q.stand == 8, q.stand); s.me.x = K.thron.x; s.me.z = K.thron.y; ok("Ausgang offen", s.tat() == "Hinauf", s.tat()); s.benutzen(); await warte(0.3); ok("Wieder oben", Geo.tief == null and s.stadt.visible)
	await zu("jupp"); klick(); await zu("dj"); klick(); await warte(0.3); ok("Geschichte zu Ende", q.stand == Aufgabe.TEIL.size() and q.teil().is_empty(), q.stand); ok("Belohnung", s.bananen > b0 + 1000 and s.xp > x0 + 1000, "%d Bananen, Level %d" % [s.bananen, s.stufe_xp()])
	# Tod im Keller bringt nach oben
	s.hin(v.x, v.y); await warte(0.2); s.benutzen(); await warte(0.2); k.schade(9999); await warte(3.2); ok("Nach dem Tod wieder oben", Geo.tief == null and k.leben > 90)
	s.sichern(); var f := ConfigFile.new(); f.load("user://stand.cfg"); ok("Fortschritt gespeichert", f.get_value("s", "aufgabe") == q.stand and f.get_value("s", "xp") == s.xp)
	print("%d Pruefungen, %d Fehler" % [n, schlecht]); get_tree().quit(1 if schlecht else 0)
