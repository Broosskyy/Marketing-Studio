class_name Aufgabe extends Node3D
# Geschichte "Der gestohlene Drop": Affen mit Ausrufezeichen geben Auftraege quer durch Mendig
const WER := {
	"dj": {n = "DJ Kokos", look = "shades", p = Vector2(22, -62), a = 0.0}, "rudi": {n = "Schaffner Rudi", look = "bucket", p = Vector2(-1478, -690), a = 2.4},
	"toni": {n = "Tower-Toni", look = "tactic", p = Vector2(-12, 214), a = PI}, "carla": {n = "Camp-Carla", look = "white", p = Vector2(152, 46), a = 0.0}, "jupp": {n = "Kellermeister Jupp", look = "circus", p = Vector2(-1853, -1651), a = -0.62}}
const TEIL := [
	{wer = "dj", text = ["Affe, gut dass du da bist! Jemand hat den Drop geklaut.", "Ohne Drop kein Festival. Schaffner Rudi am Bahnhof hat was gesehen.", "Schnapp dir ein Auto oder den Heli auf dem Landeplatz."], ziel = "Fahr zu Schaffner Rudi am Bahnhof", art = "rede", zu = "rudi", lohn = 40},
	{wer = "rudi", text = ["Der Drop? Block-Affen haben ihn aus dem Zug geworfen!", "Ein paar lungern noch hinter dem Bahnhof rum. Verjag sie.", "Hier, nimm die Bassklinge. Damit geht es im Takt."], ziel = "Vertreibe die Block-Affen", art = "kampf", zahl = 6, gibt = "klinge", lohn = 80},
	{wer = "rudi", text = ["Sauber! Einer hat was von Flugringen über dem Flugplatz erzählt.", "Frag Tower-Toni. Der sieht von oben alles."], ziel = "Sprich mit Tower-Toni am Flugplatz", art = "rede", zu = "toni", lohn = 40},
	{wer = "toni", text = ["Die Bande hat Signalringe in die Luft gehängt.", "Flieg mit dem Heli durch alle sechs, dann finden wir ihre Spur.", "Der Heli steht drüben auf dem Landeplatz, gelb und laut."], ziel = "Flieg durch die Ringe", art = "ringe", zahl = 6, gibt = "werfer", lohn = 120},
	{wer = "toni", text = ["Die Spur führt zum Campingplatz. Carla vermisst da ihre Boxen."], ziel = "Sprich mit Camp-Carla", art = "rede", zu = "carla", lohn = 40},
	{wer = "carla", text = ["Acht kleine Boxen sind weg, überall im Gras verteilt.", "Sammel sie ein, dann hör ich, wo der Bass herkommt."], ziel = "Sammle die Boxen auf dem Campingplatz", art = "sammeln", zahl = 8, gibt = "fern", lohn = 120},
	{wer = "carla", text = ["Hörst du das? Der Bass kommt von unten. Aus den Lavakellern!", "Tief unter Mendig, wo früher das Bier lag. Kellermeister Jupp kennt den Eingang."], ziel = "Sprich mit Kellermeister Jupp", art = "rede", zu = "jupp", lohn = 60},
	{wer = "jupp", text = ["Da unten haust der Basstitan. Der hat euren Drop verschluckt.", "Ich hab dir was beigebracht: die Affenkraft. Taste halten, laden, loslassen.", "Runter geht es hier am Schacht. Komm heil wieder hoch."], ziel = "Besiege den Basstitan im Lavakeller", art = "boss", gibt = "kraft", lohn = 300},
	{wer = "jupp", text = ["Unglaublich, du hast den Drop! Ab damit zu DJ Kokos auf die Käfig Stage."], ziel = "Bring den Drop zu DJ Kokos", art = "rede", zu = "dj", lohn = 100},
	{wer = "dj", text = ["DU HAST IHN! Mendig, seid ihr bereit?", "Drei, zwei, eins ..."], ziel = "", art = "finale", lohn = 500}]
var s: Node; var stand := 0; var laeuft := false; var zahl := 0; var leute := {}; var ruf: Label3D; var ruf2: Label3D; var dialog := {}; var nahe := ""; var ringe: Array[Node3D] = []; var dinge: Array[Node3D] = []
func _init(spiel: Node) -> void:
	s = spiel; stand = s.stand.get_value("s", "aufgabe", 0); laeuft = s.stand.get_value("s", "laeuft", false)
	for id: String in WER:
		var w: Dictionary = WER[id]; var q := Geo.push(w.p.x, w.p.y, 0.8); var o := Affe.new(w.look); o.scale = Vector3.ONE * 0.86; o.position = Vector3(q.x, Geo.ground(q.x, q.y), q.y); o.rotation.y = w.a; add_child(o); leute[id] = o
		var l := Label3D.new(); l.text = w.n; l.font_size = 40; l.outline_size = 12; l.pixel_size = 0.007; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.position.y = 2.75; l.visibility_range_end = 40; o.add_child(l)
	ruf = _zeichen("!"); ruf2 = _zeichen("?"); weiter()
func _zeichen(t: String) -> Label3D: var l := Label3D.new(); l.text = t; l.font = load("res://schrift/bowlby.woff2"); l.font_size = 160; l.outline_size = 40; l.pixel_size = 0.008; l.modulate = Color("#ffb80a"); l.outline_modulate = Color("#3a1a06"); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; add_child(l); return l
func teil() -> Dictionary: return TEIL[stand] if stand < TEIL.size() else {}
func ort() -> Variant: # wohin es gerade geht
	var t := teil(); if t.is_empty(): return null
	if not laeuft: return Vector2(leute[t.wer].position.x, leute[t.wer].position.z)
	match t.art:
		"rede": return Vector2(leute[t.zu].position.x, leute[t.zu].position.z)
		"boss": return Keller.EIN
		"ringe": return Vector2(ringe[0].position.x, ringe[0].position.z) if ringe.size() and s.auto and s.auto.fly else Vector2(-285, 63)
		"sammeln": return Vector2(dinge[0].position.x, dinge[0].position.z) if dinge.size() else null
	return Vector2(s.kampf.gegner[0].x, s.kampf.gegner[0].z) if t.art == "kampf" and s.kampf.gegner.size() else null
func text() -> String:
	var t := teil(); if t.is_empty() or s.einsatz.an: return ""
	if not laeuft: return "Sprich mit %s" % WER[t.wer].n
	return t.ziel + ("  %d / %d" % [zahl, t.zahl] if t.has("zahl") else "")
func weiter() -> void: # Aufbau nach Laden oder Fortschritt
	for r in ringe + dinge: r.queue_free()
	ringe.clear(); dinge.clear(); zahl = 0; var t := teil(); if t.is_empty() or not laeuft: return
	match t.art:
		"ringe":
			var m := TorusMesh.new(); m.inner_radius = 6.2; m.outer_radius = 7.0; m.rings = 40; m.ring_segments = 10
			for i in 6: var o := Bau.effekt(m, "kraft", Color("#ffb020")); var w := i * 0.75 + 2.6; o.position = Vector3(sin(w) * 300 - 60, 0, cos(w) * 210 - 40); o.position.y = Geo.ground(o.position.x, o.position.z) + 26 + (i % 3) * 14; o.basis = Basis(Vector3.UP, w + PI / 2) * Basis(Vector3.RIGHT, PI / 2); add_child(o); ringe.append(o)
		"sammeln":
			for i in 8:
				var w := i * 2.4; var p := Vector2(158 + sin(w) * (14 + i * 4.5), 66 + cos(w) * (12 + i * 4)); var v: Vector3 = s.stosse(p.x, p.y, 1.0); var q := Quader.new(); q.kiste(Vector3(0.7, 0.95, 0.55), Vector3(0, 0.5, 0), "17171b", 0.5); q.kiste(Vector3(0.5, 0.5, 0.03), Vector3(0, 0.38, 0.28), "ff3018", 0.4, -2.5); q.kiste(Vector3(0.24, 0.24, 0.03), Vector3(0, 0.78, 0.28), "ffb80a", 0.4, 1.0)
				var o := q.bau(300); o.position = Vector3(v.x, Geo.ground(v.x, v.y), v.y); add_child(o); dinge.append(o)
func reden(id: String) -> void:
	var t := teil(); var n: String = WER[id].n; s.ton.fx("tick")
	if laeuft and t.get("art") == "rede" and t.zu == id: _fertig(); t = teil()
	if not laeuft and t.get("wer") == id: dialog = {n = n, z = t.text, i = 0, start = true}
	elif t.is_empty(): dialog = {n = n, z = ["Du bist eine Legende, Affe. Ganz Mendig tanzt!"], i = 0}
	else: dialog = {n = n, z = ["Na, Affe? Schau bei %s vorbei, da geht was." % WER[t.wer].n if not laeuft else "Du hast noch was zu tun: %s." % t.ziel], i = 0}
	leute[id].rotation.y = atan2(s.me.x - leute[id].position.x, s.me.z - leute[id].position.z)
func klick() -> void: # naechste Zeile
	if dialog.is_empty(): return
	dialog.i += 1; s.ton.fx("tick")
	if dialog.i < dialog.z.size(): return
	var los: bool = dialog.has("start"); dialog = {}; if not los: return
	laeuft = true; var t := teil()
	if t.has("gibt"): s.kampf.hat[t.gibt] = true; s.kampf.nimm(t.gibt); s.ui.gross_text("NEUE WAFFE", Kampf.W[t.gibt].n)
	weiter()
	match t.art:
		"kampf": for i in int(t.zahl): var w := i * 1.05; var q: Vector2 = s.einsatz._frei(Vector2(-1500 + sin(w) * 20, -668 + cos(w) * 16), 0, 9); var g: Dictionary = s.kampf.neuer(q.x, q.y, "block", 55); g.tot = func() -> void: zahl += 1
		"finale": _finale()
	if ort() != null: s.setz_ziel(ort())
	s.sichern()
func _finale() -> void:
	s.himmel.uhr = 560; for i in 5: s.fest.zuende()
	s.fest.knall = s.beat; s.ton.fx("drop"); s.beben = 1; _fertig(); s.ui.gross_text("DER DROP IST ZURÜCK", "Du hast das Festival gerettet")
func _fertig() -> void:
	var l: int = teil().lohn; stand += 1; laeuft = false; s.bananen += l; s.gesamt += l; s.erfahrung(l); s.ton.fx("super"); s.ui.gross_text("ERLEDIGT", "+%d Bananen" % l); weiter(); s.setz_ziel(ort()); s.sichern()
func boss_tot() -> void: if laeuft and teil().get("art") == "boss": _fertig()
func tick(dt: float) -> void:
	var P: Vector2 = s._p(); nahe = ""; var t := teil(); visible = Geo.tief == null
	if not visible: return
	for id: String in leute:
		var o: Affe = leute[id]; var d := P.distance_to(Vector2(o.position.x, o.position.z)); o.visible = d < 220
		if d < 220: o.dance(s.beat, 2) if d > 6 else o.run(0, 0)
		if d < 3.4 and not s.auto and s.me.y < 2: nahe = id
	var wer: String = "" if t.is_empty() else t.wer if not laeuft else t.zu if t.art == "rede" else ""; ruf.visible = wer != "" and not laeuft; ruf2.visible = wer != "" and laeuft
	if wer: for r: Label3D in [ruf, ruf2]: r.position = leute[wer].position + Vector3(0, 3.5 + sin(s.beat * PI) * 0.12, 0)
	if nahe == "" and dialog.size(): dialog = {}
	if t.is_empty() or not laeuft: return
	match t.art:
		"kampf":
			if zahl >= t.zahl: _fertig()
			elif s.kampf.gegner.is_empty(): laeuft = false; zahl = 0; s.ui.toast("Die Block-Affen sind weg. Sprich nochmal mit Rudi"); s.setz_ziel(ort())
		"ringe":
			for r in ringe.duplicate():
				r.rotate_object_local(Vector3.UP, dt); if s._p3_abs().distance_to(r.position) < 9.5: ringe.erase(r); s.kampf.knall(r.position, 7, 0, false, Color("#ffd040")); r.queue_free(); zahl += 1; s.erfahrung(10); s.setz_ziel(ort())
			if zahl >= t.zahl: _fertig()
		"sammeln":
			for r in dinge.duplicate():
				r.rotation.y += dt * 1.5; if P.distance_to(Vector2(r.position.x, r.position.z)) < 2.2: dinge.erase(r); r.queue_free(); zahl += 1; s.ton.fx("coin"); s.erfahrung(5); s.setz_ziel(ort())
			if zahl >= t.zahl: _fertig()
