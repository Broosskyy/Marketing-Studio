class_name Dienst extends Node3D
# Nebenjobs und Verfolgung: Affentaxi mit Fahrgaesten, Zielbahn auf Zeit, Suchhubschrauber bei Alarm drei
const LEUTE := ["Zur ersten Reihe, aber zackig!", "Ich hab meine Ohrstöpsel vergessen.", "Fahr wie im Traum, nicht wie im Stau.", "Mein DJ-Set fängt gleich an!", "Einmal ohne Kurven bitte.", "Bei Trinkgeld bin ich großzügig.", "Der Drop wartet nicht!", "Ich muss mal. Dringend."]
var s: Node; var taxi: Auto; var gast: Affe; var art := ""; var phase := 0; var ort := Vector2.ZERO; var frist := 0.0; var fahrt := 0; var verdient := 0; var ruck := 0; var alt_v := 0.0; var ring: MeshInstance3D
var heli: Node3D; var kegel: MeshInstance3D; var licht := SpotLight3D.new(); var hp := Vector3.ZERO; var gesehen := 0.0; var blatt: Array[Node3D] = []
var scheiben: Array[Dictionary] = []; var punkte := 0; var schuss := 0; var kopf := 0; var zt := 0.0
func _init(spiel: Node) -> void:
	s = spiel; var p := PlaneMesh.new(); p.size = Vector2(2, 2); p.subdivide_width = 8; p.subdivide_depth = 8; p.custom_aabb = AABB(Vector3(-1, -20, -1), Vector3(2, 40, 2)); ring = Bau.effekt(p, "zone"); ring.scale = Vector3(6, 1, 6); ring.set_instance_shader_parameter("ton", Vector3(1, 0.72, 0.04)); ring.visible = false; add_child(ring)
	licht.spot_range = 90; licht.spot_angle = 9; licht.light_energy = 0; licht.light_color = Color(0.85, 0.93, 1); add_child(licht)
# --- Taxi
func taxi_los() -> void:
	var q := Geo.near(-2169, -984, true); art = "taxi"; phase = 0; fahrt = 0; verdient = 0; s.hin(Geo.P[q].x + 3, Geo.P[q].y, 0); taxi = s.neu("kombi", Geo.P[q].x, Geo.P[q].y, Geo.dir_of(q)); Vorplatz.taxi(taxi); taxi.set_meta("hp", 400.0); s._einsteigen(taxi); s.ui.gross_text("AFFENTAXI", "Drei Fahrgäste, wer sanft fährt, kriegt Trinkgeld"); _naechster()
func _naechster() -> void:
	phase = 0; var n := -1
	for i in 20: n = Geo.ring(taxi.pos(), 110, 320); if n >= 0 and Geo.edge(n, 0, 4).x >= 0: break
	if n < 0: n = Geo.near(taxi.x + 150, taxi.z, true)
	ort = Geo.P[n]; gast = Affe.new(Affe.jemand(0.4)); gast.scale = Vector3.ONE * 0.82; add_child(gast); var v: Vector3 = s.stosse(ort.x + 3.4, ort.y + 1.0, 0.6); gast.position = Vector3(v.x, Geo.ground(v.x, v.y), v.y); s.setz_ziel(ort); _ring()
func _ring() -> void: ring.visible = true; ring.position = Vector3(ort.x, Geo.ground(ort.x, ort.y), ort.y)
func _taxi(dt: float) -> void:
	if not is_instance_valid(taxi) or taxi.get_meta("hp", 1.0) <= 0: s.einsatz.ende(false, "Das Taxi ist Schrott"); return
	var d := taxi.pos().distance_to(ort); ring.set_instance_shader_parameter("fuell", 0.5 + 0.5 * sin(s.beat * PI)); var steht: bool = s.auto == taxi and absf(taxi.v) < 1.5 and d < 7.0; frist -= dt
	if phase == 0:
		s.einsatz.text = "Fahrgast %d von 3 abholen  ·  %d m" % [fahrt + 1, int(d)]; if is_instance_valid(gast): gast.dance(s.beat, 8 if d < 60 else 13); gast.rotation.y = atan2(taxi.x - gast.position.x, taxi.z - gast.position.z)
		if steht:
			gast.queue_free(); gast = null; phase = 1; var n := -1; for i in 12: n = Geo.ring(taxi.pos(), 380, 900); if n >= 0 and Geo.edge(n, 0, 4).x >= 0 and Geo.route(taxi.pos(), Geo.P[n]).size() > 3: break
			if n < 0: n = Geo.near(-1455, -690, true)
			ort = Geo.P[n]; var w := 0.0; var weg := Geo.route(taxi.pos(), ort); for i in weg.size() - 1: w += weg[i].distance_to(weg[i + 1])
			frist = w / 11.5 + 14; ruck = 0; alt_v = 0; s.setz_ziel(ort); _ring(); s.ton.fx("coin"); s.ui.toast("„%s“" % LEUTE.pick_random())
	else:
		s.einsatz.text = "Nach %s  ·  %s  ·  %s" % [Geo.street(ort.x, ort.y) if Geo.street(ort.x, ort.y) else "nebenan", Einsatz.mmss(frist), ["Fahrgast glücklich", "Fahrgast wackelt", "Fahrgast wird grün"][mini(2, ruck / 2)]]
		if absf(alt_v - taxi.v) > 6: ruck += 1; s.ui.plus("Autsch!")
		alt_v = taxi.v
		if steht:
			var lohn := 20 + int(maxf(0, frist)) + maxi(0, 15 - ruck * 5); fahrt += 1; verdient += lohn; s.bananen += lohn; s.gesamt += lohn; s.ton.fx("super"); s.ui.gross_text("+%d BANANEN" % lohn, "Sanft gefahren, dickes Trinkgeld" if ruck < 2 else "Der Fahrgast steigt schwankend aus")
			if fahrt >= 3: s.einsatz.ende(true)
			else: _naechster()
		elif frist < -20: s.einsatz.ende(false, "Der Fahrgast ist ausgestiegen")
# --- Zielbahn
func ziel_los() -> void:
	art = "ziel"; punkte = 0; schuss = 0; kopf = 0; zt = 0.0; s.kampf.hat.sturm = true; s.kampf.nimm("sturm"); s.kampf.muni = maxi(s.kampf.muni, 240); s.hin(-342, -242, 0.0); s.ui.gross_text("ZIELBAHN", "60 Sekunden, Kopftreffer zählen doppelt")
func _scheibe() -> void:
	var a: float = randf_range(-1.05, 1.05); var r := randf_range(12, 38); var g: Dictionary = s.kampf.neuer(-342 + sin(a) * r, -242 + cos(a) * r, "royal", 30.0); g.o.queue_free(); var o := Node3D.new(); s.kampf.add_child(o); var q := Quader.new(); q.kiste(Vector3(0.7, 0.9, 0.08), Vector3(0, 0.95, 0), "e0262c", 0.6); q.kiste(Vector3(0.42, 0.5, 0.1), Vector3(0, 0.98, 0), "f6efe4", 0.6); q.kiste(Vector3(0.4, 0.42, 0.08), Vector3(0, 1.62, 0), "ffb80a", 0.5, 0.6); q.kiste(Vector3(0.08, 0.6, 0.08), Vector3(0, 0.3, 0), "3a3d42"); o.add_child(q.bau(200))
	g.merge({o = o, art = "geist", geist = _brett, t = randf_range(1.9, 3.0), u = 0.0, vx = randf_range(-3, 3) if randf() < 0.4 else 0.0, st = 1e9}, true); g.tot = func() -> void: scheiben.erase(g); var k: bool = g.get("kopf", false); punkte += 2 if k else 1; kopf += int(k); s.ui.plus("Kopf! +2" if k else "+1")
	scheiben.append(g)
func _brett(g: Dictionary, dt: float) -> void:
	g.t -= dt; g.u = minf(1, g.u + dt * 6) if g.t > 0.2 else maxf(0, g.u - dt * 6); g.x += g.vx * dt; g.o.position = s.kampf._pos(g); g.o.rotation = Vector3(-PI / 2 * (1 - g.u), atan2(s.me.x - g.x, s.me.z - g.z), 0)
	if g.t <= 0: scheiben.erase(g); s.kampf.gegner.erase(g); g.o.queue_free()
func _ziel(dt: float) -> void:
	s.einsatz.zeit += dt; var r: float = 60 - s.einsatz.zeit; zt -= dt; s.kampf.muni = maxi(s.kampf.muni, 90); s.einsatz.text = "Punkte %d  ·  Köpfe %d  ·  %s" % [punkte, kopf, Einsatz.mmss(r)]
	if zt <= 0 and scheiben.size() < 5: zt = lerpf(1.0, 0.45, minf(1, s.einsatz.zeit / 60)); _scheibe()
	if s._p().distance_to(Vector2(-342, -242)) > 14: s.me.x = -342.0; s.me.z = -242.0
	if r <= 0:
		var rang := "Silberrücken" if punkte >= 45 else "Gold-Affe" if punkte >= 32 else "Silber-Affe" if punkte >= 20 else "Bronze-Affe" if punkte >= 10 else "Bananenwerfer"; var gut := punkte >= 20; s.einsatz.ende(gut, "%d Punkte: %s. Ab 20 gibt es Beute" % [punkte, rang])
		if gut: s.ui.gross_text(rang.to_upper(), "%d Punkte, %d Kopftreffer" % [punkte, kopf]); s.beute.lege(s._p3_abs(), Beute.mach(3 if punkte >= 45 else 2 if punkte >= 32 else 1))
func ende() -> void:
	if is_instance_valid(gast): gast.queue_free()
	gast = null; ring.visible = false; scheiben.clear(); art = ""; if is_instance_valid(taxi): taxi.keep = false
	taxi = null
# --- Suchhubschrauber
func _heli(dt: float) -> void:
	var soll: bool = s.alarm > 2.0 and Geo.tief == null and s.einsatz.an == ""; var P: Vector3 = s._p3_abs()
	if soll and not heli:
		heli = Flieger.bau("heli", "26282e", "e8e8e4"); add_child(heli); blatt.clear(); for c in heli.get_children(): if c.has_meta("dreh"): blatt.append(c)
		hp = P + Vector3(150, 60, -120); var m := Bau.rohr(5.2, 0.15, 38, 24); kegel = Bau.effekt(m, "strahl", Color(0.75, 0.85, 1)); add_child(kegel); s.ui.toast("Suchhubschrauber! Raus aus dem Lichtkegel")
	if not heli: return
	var w: float = s.beat * 0.16; var h := P + Vector3(sin(w) * 20, 34, cos(w) * 20) if soll else hp + Vector3(80, 50, 80); var v := (h - hp).limit_length(34.0); hp += v * minf(1, dt * 0.9); heli.position = hp; heli.rotation = Vector3(clampf(v.length() * 0.012, 0, 0.3), lerp_angle(heli.rotation.y, atan2(P.x - hp.x, P.z - hp.z), minf(1, dt * 2)), 0); for b in blatt: b.rotate_object_local(b.get_meta("dreh"), dt * 31)
	if not soll and hp.distance_to(P) > 220: heli.queue_free(); heli = null; kegel.queue_free(); kegel = null; licht.light_energy = 0; return
	var z: Vector3 = licht.get_meta("z", P); z = z.lerp(P, minf(1, dt * 1.5)); z.y = Geo.ground(z.x, z.z); licht.set_meta("z", z); licht.position = hp + Vector3(0, 0.6, 0); licht.look_at(z); licht.light_energy = 14.0 if soll else 0.0; var l := hp.distance_to(z); var d := (z - hp) / maxf(l, 0.1); var x := Vector3.RIGHT.cross(d).normalized(); kegel.transform = Transform3D(Basis(x, -d * l / 38.0, -d.cross(x)), z); kegel.visible = soll
	gesehen = 0.4 if soll and z.distance_to(P) < 6.5 else maxf(0, gesehen - dt); if soll and gesehen > 0: s.alarm = maxf(s.alarm, 2.3)
func tick(dt: float) -> void:
	_heli(dt)
	match art:
		"taxi": _taxi(dt)
		"ziel": _ziel(dt)
