extends Node
# Achter Teil: Online. Braucht den laufenden Server: probe=test8 server=ws://127.0.0.1:PORT. Ein zweiter Spieler kommt als nackte Verbindung dazu.
var s: Node; var n := 0; var schlecht := 0; var b := WebSocketPeer.new(); var log_: Array[Dictionary] = []; var bid := -1; var geht := false; var ort := [0.0, 0.0, 0.0, 0.0, 0.0, -1, -1, 1, 0, 0.0]
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func sag(m: Dictionary) -> void: b.send_text(JSON.stringify(m))
func warte(sek: float) -> void: # echte Zeit, denn der Server laeuft in echter Zeit
	var ende := Time.get_ticks_msec() + int(sek * 1000); var t := 0
	while Time.get_ticks_msec() < ende:
		await get_tree().process_frame; b.poll()
		while b.get_available_packet_count(): var q := b.get_packet(); var m: Dictionary = JSON.parse_string(q.get_string_from_utf8()) if b.was_string_packet() else {t = "s", p = Netz.stand(q)} if q[0] == 2 else {t = "karte"}; log_.append(m); if m.t == "you": bid = int(m.id)
		if geht and Time.get_ticks_msec() - t > 90 and b.get_ready_state() == WebSocketPeer.STATE_OPEN: t = Time.get_ticks_msec(); b.send(Netz.packe(ort))
func letzte(t: String) -> Dictionary:
	for i in range(log_.size() - 1, -1, -1): if log_[i].t == t: return log_[i]
	return {}
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; s.ui.los(); var z: Netz = s.netz
	ok("nur sichere Adressen", Netz.erlaubt("wss://a.example") and not Netz.erlaubt("ws://a.example") and not Netz.erlaubt("https://a.example") and not Netz.erlaubt("ws://localhost.example:1")); ok("Raumcode wird gesaeubert", Netz.sauber("ab-c 12!xyz") == "ABC12X")
	var echt := z.url; z.url = ""; z.rein(); ok("ohne Adresse bleibt es offline", not z.wunsch and s.ui.texte.toast.text.contains("noch nicht")); z.url = echt; ok("Testserver angegeben", echt != "")
	s.einwohner.ruhe = true; z.rein("test1"); await warte(1.5); ok("verbunden", z.online(), z.name_); ok("Raumcode steht im Bild", s.ui.texte.strasse.text.contains("TEST1"), s.ui.texte.strasse.text.replace("\n", " | "))
	b.connect_to_url(echt); await warte(0.6); sag({t = "hi", v = 3, look = "gold", raum = "TEST1"}); var p := Geo.P[Geo.near(0, 60, true)]; s.hin(p.x, p.y, 0); ort[0] = p.x; ort[2] = p.y + 9; geht = true; await warte(0.9); ok("zweiter Spieler da", bid > 0 and z.andere.has(bid), z.andere.keys())
	await warte(0.6); var g: Dictionary = z.andere.get(bid, {})
	ok("steht als Figur in der Welt", g.get("o") != null and g.o.position.distance_to(s._p3_abs() + Vector3(0, 0, 9)) < 2.5, g.o.position if g.get("o") else ""); ok("Name darueber", g.tafel.text == g.name, g.name); ok("mein Ort kommt an", letzte("s").size() and letzte("s").p.size() and absf(letzte("s").p[0][1] - s.me.x) < 1.0)
	var gross := 0.0; var alt: Vector3 = g.o.position; ort[4] = 6.0; 
	for i in 25: ort[0] += 0.6; await warte(0.1)
	ok("laeuft mit", g.o.position.distance_to(alt) > 12, "%.1f m" % g.o.position.distance_to(alt))
	alt = g.o.position
	for i in 40: # Bild fuer Bild: keine Spruenge
		var v0 := Time.get_ticks_msec(); if i % 3 == 0: ort[0] -= 0.3
		await warte(0.03); gross = maxf(gross, g.o.position.distance_to(alt) / maxf(0.03, (Time.get_ticks_msec() - v0) / 1000.0)); alt = g.o.position
	ok("gleitet ohne Spruenge", gross < 14, "hoechstens %.1f m/s" % gross); ort[4] = 0.0
	for c: String in Auto.T: ort[5] = Auto.T.keys().find(c); await warte(0.25); if g.auto == null or g.auto.art != c: ok("Fahrzeug " + c, false)
	ok("alle Fahrzeuge sichtbar", g.auto != null and g.auto.art == Auto.T.keys()[-1]); ok("auf dem Motorrad sichtbar", g.o.sk.visible and g.o.position.distance_to(g.auto.position) < 1.6); ort[3] = 1.2; ort[5] = Auto.T.keys().find("mech"); await warte(0.6); ok("im Mech sichtbar, sitzt oben", g.o.sk.visible and g.o.position.y - g.auto.gy > 3); ok("dreht sich mit", absf(angle_difference(g.o.rotation.y, 1.2)) < 0.1, g.o.rotation.y); ort[3] = 0.0; ort[5] = Auto.T.keys().find("kombi"); await warte(0.6)
	ok("im Wagen unsichtbar, Name bleibt", not g.o.sk.visible and g.tafel.is_visible_in_tree()); ort[5] = -1; for f: int in [1, 2, 8, 0]: ort[8] = f; await warte(0.25)
	ok("steigt wieder aus", g.auto == null); for h in Kampf.REIHE.size(): ort[7] = h; await warte(0.2)
	ort[7] = 1; ok("Waffen in der Hand", g.hat == "bauen", g.hat); ort[0] = s.me.x; ort[2] = s.me.z + 9; ort[8] = 4; await warte(0.5); ok("ohne mein Duell kein Ziel", z.ziele.is_empty())
	z.schalte_duell(); await warte(3.2); ok("im Duell anvisierbar", z.ziele.size() == 1 and s.kampf.opfer().size() == s.kampf.gegner.size() + 1); s.kampf.nimm("blaster"); s.blick = Vector2(0, 0.1); await warte(0.4)
	var o: Vector3 = s._p3_abs() + Vector3(0, 1.1, 0); var h: Dictionary = s.kampf.strahl(o, Vector3(0, 0, 1), 60); ok("Schuss trifft ihn", h.get("art") == "gegner" and h.g == g, h.get("art")); s.kampf._wirkung(h, 24); await warte(0.3)
	ok("Treffer kommt drueben an", letzte("hit").get("n", 0) == 24.0 and g.hp == 76, letzte("hit")); var hp: float = s.kampf.leben; sag({t = "hit", id = z.id, w = "blaster", n = 30}); await warte(0.3); ok("Gegentreffer kostet Leben", s.kampf.leben < hp, s.kampf.leben)
	s.kampf._schuss(); await warte(0.3); ok("Schussspur wird gemeldet", letzte("f").size() > 0); var bn: int = s.bananen; 
	for i in 4: s.kampf._wirkung(s.kampf.strahl(o, Vector3(0, 0, 1), 60), 24); await warte(0.25)
	ok("gebonkt bringt Punkt und Bananen", z.punkte == 1 and s.bananen == bn + 5 and g.aus, [z.punkte, s.bananen - bn]); await warte(4.4); ok("er kommt wieder", not g.aus and g.hp == 100)
	await warte(2.6); for i in 4: sag({t = "hit", id = z.id, w = "blaster", n = 60}); await warte(0.3)
	ok("ich werde gebonkt", s.kampf.tot > 0 and letzte("aus").get("id") == z.id); await warte(5.0); ok("und stehe wieder auf", s.kampf.tot <= 0 and s.kampf.leben > 50, s.kampf.leben)
	sag({t = "ruf", n = 2}); await warte(0.4); ok("Ruf ist zu sehen", g.get("sagt") == Netz.RUFE[2] and s.ui.texte.toast.text.contains(Netz.RUFE[2])); s.ui.funk(); ok("Rufmenue geht auf", s.ui.funk_feld != null); s.ui.funk(); ok("und zu", s.ui.funk_feld == null); z.ruf(5); await warte(0.3); ok("mein Ruf kommt an", letzte("ruf").get("n") == 5.0)
	s.ui.menue(); await warte(0.2); s.ui.los(); ok("Menue mit Online-Teil geht", s.ui.menu == null); b.close(); await warte(3.0); ok("Abmeldung raeumt auf", z.andere.is_empty() and z.get_child_count() == 0, z.get_child_count()); z.raus(); await warte(0.2); ok("offline ohne Reste", not z.wunsch and z.id < 0 and not s.ui.texte.strasse.text.contains("online"))
	print("ERGEBNIS Teil 8: ", n - schlecht, " von ", n); get_tree().quit(1 if schlecht else 0)
