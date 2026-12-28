class_name Vulkan extends Node3D
# Der Laacher See bricht aus: Aschesaeule, roter Himmel, Glutregen, Lavabomben. Der Einsatz dazu ist der Kampf gegen Magmor, einen 60 Meter hohen Riesen aus Lava
const SEE := Vector2(-2874, -5513); const GR := 6.2; const START := Vector2(-606, -34); const KRISTALL := "50e0ff"
var s: Node; var an := false; var k := 0.0; var t := 0.0; var dauer := 0.0; var naechste := 540.0; var saeule := MeshInstance3D.new(); var wolke := ShaderMaterial.new(); var see := MeshInstance3D.new(); var flocken := MeshInstance3D.new(); var glut := ShaderMaterial.new(); var komet: Array[Dictionary] = []; var brand: Array[Dictionary] = []; var bt := 4.0; var grollen := 0.0
var titan: Koloss; var punkte: Array[Dictionary] = []; var x := 0.0; var z := 0.0; var a := 0.0; var ph := 0.0; var phase := ""; var u := 0.0; var tat := ""; var tz := 0.0; var pause := 2.0; var letzte := ""; var welle: Dictionary = {}; var strahl: MeshInstance3D; var kern: MeshInstance3D; var von := Vector2.ZERO; var bis := Vector2.ZERO; var biss := 0.0; var gross_hp := 1.0; var schritt := 1.0
func _init(spiel: Node) -> void:
	s = spiel; wolke.shader = load("res://shaders/aschewolke.gdshader"); saeule.mesh = _saeule(); saeule.material_override = wolke; saeule.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; saeule.custom_aabb = AABB(Vector3(-2500, -100, -2500), Vector3(5e3, 4e3, 5e3)); saeule.position = Vector3(SEE.x, Geo.ground(SEE.x, SEE.y) - 20, SEE.y); saeule.visible = false; add_child(saeule)
	var c := CylinderMesh.new(); c.top_radius = 330; c.bottom_radius = 330; c.height = 1; c.radial_segments = 48; see.mesh = c; see.material_override = Koloss.lava(); see.set_instance_shader_parameter("mass", 0.05); see.position = saeule.position + Vector3(0, 21, 0); see.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; see.visible = false; add_child(see)
	glut.shader = load("res://shaders/glut.gdshader"); flocken.mesh = s.wetter.tropfen.mesh; flocken.material_override = glut; flocken.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; flocken.visible = false; add_child(flocken)
	var q := Quader.new(); var Z := RandomNumberGenerator.new(); Z.seed = 4; q.brocken(Vector3.ZERO, Vector3.ONE, Basis(), "2e2320", Z); var stein := q.netz(); var kugel := SphereMesh.new(); kugel.radius = 0.93; kugel.height = 1.86; kugel.radial_segments = 14; kugel.rings = 7; var schweif := Bau.rohr(0.95, 0.05, 9.0, 14)
	for i in 14:
		var g := Node3D.new(); g.visible = false; add_child(g); var m := MeshInstance3D.new(); m.mesh = stein; m.material_override = Quader.mat; g.add_child(m); var l := MeshInstance3D.new(); l.mesh = kugel; l.material_override = Koloss.lava(); l.set_instance_shader_parameter("glut", 1.6); g.add_child(l); var f := Bau.effekt(schweif, "kraft", Color("#ff6a10")); g.add_child(f); komet.append({o = g, d = -1.0, t = 0.0, p = Vector3.ZERO, z = Vector3.ZERO, r = 1.0})
	for i in 10: var f := QuadMesh.new(); f.size = Vector2(4, 6); var m := Bau.effekt(f, "flamme"); m.visible = false; m.set_instance_shader_parameter("o", i * 3.7); add_child(m); brand.append({m = m, t = 0.0})
	var cy := CylinderMesh.new(); cy.top_radius = 1; cy.bottom_radius = 1; cy.height = 1; cy.radial_segments = 24; cy.rings = 1; cy.cap_top = false; cy.cap_bottom = false; strahl = Bau.effekt(cy, "kraft", Color("#ff4a08")); kern = Bau.effekt(cy, "kraft", Color("#ffe090")); for m: MeshInstance3D in [strahl, kern]: m.visible = false; add_child(m)
	var w := Bau.rohr(1, 1, 1, 96); w.custom_aabb = AABB(Vector3(-1, -30, -1), Vector3(2, 60, 2)); welle = {m = Bau.effekt(w, "welle"), r = -1.0, p = Vector2.ZERO, traf = false}; welle.m.visible = false; add_child(welle.m)
	if s.probe.has("vulkan"): los(9999); k = 1.0
static func _saeule() -> ArrayMesh: # schlanker Stamm, oben ein breiter Schirm
	var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var I := PackedInt32Array(); var n := 110; var m := 110; var P := []
	for j in m + 1: var h := j / float(m); var r := 210.0 + 190.0 * h + 1500.0 * pow(smoothstep(0.6, 0.93, h), 1.6) - 900.0 * pow(maxf(0, h - 0.93) / 0.07, 2.0); P.append(Vector2(r + 60 * exp(-h * 30) * 5, 2500.0 * h + 260 * smoothstep(0.86, 1.0, h)))
	for j in m + 1:
		var e: Vector2 = (P[mini(m, j + 1)] - P[maxi(0, j - 1)]).normalized()
		for i in n + 1: var w := i * TAU / n; var d := Vector3(sin(w), 0, cos(w)); V.append(d * P[j].x + Vector3(0, P[j].y, 0)); N.append((d * e.y + Vector3(0, -e.x, 0)).normalized()); U.append(Vector2(i / float(n), j / float(m)))
	for j in m: for i in n: var o := j * (n + 1) + i; I.append_array([o, o + n + 1, o + 1, o + 1, o + n + 1, o + n + 2])
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = V; A[Mesh.ARRAY_NORMAL] = N; A[Mesh.ARRAY_TEX_UV] = U; A[Mesh.ARRAY_INDEX] = I; var o := ArrayMesh.new(); o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); return o
# --- Ausbruch
func los(wie_lang: float) -> void:
	an = true; t = 0; dauer = wie_lang; bt = 7.0; s.beben = 1; s.ton.fx("donner", 2, 0.55); s.ton.fx("drop", 0, 0.6); s.ui.gross_text("DER VULKAN ERWACHT", "Schau zum Laacher See. Vorsicht, Lavabomben!")
func aus() -> void: an = false; naechste = randf_range(900, 1300)
func erlaubt() -> bool: return Geo.tief == null and not s.netz.online() and not s.kaefig.an
func wirf(p: Vector2, r: float, d: float, dmg: float) -> void: # Lavabombe mit Warnkreis
	s.welt.zone(p, r, d, dmg, "ff4a08")
	for q in komet:
		if q.d > 0: continue
		var y := Geo.ground(p.x, p.y); q.d = d; q.t = 0.0; q.r = r; q.z = Vector3(p.x, y + 0.5, p.y); q.p = q.z + Vector3(-34 - randf() * 20, 90, -46 + randf() * 30) if titan == null or phase == "auf" else titan.kopf.global_position; q.o.visible = true; q.o.scale = Vector3.ONE * r * 0.3; return
func _kometen(dt: float) -> void:
	for q in komet:
		if q.d <= 0: continue
		q.t += dt; var f: float = q.t / q.d; var h: float = 0.0 if titan == null else sin(minf(f, 1) * PI) * 32; var p: Vector3 = (q.p as Vector3).lerp(q.z, f) + Vector3(0, h, 0); var v: Vector3 = p - q.o.position; q.o.position = p
		if v.length() > 0.01 and f > 0.02: var y := -v.normalized(); var x_ := (Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).cross(y).normalized(); q.o.basis = Basis(x_, y, x_.cross(y)).scaled(Vector3.ONE * q.r * 0.3)
		if f < 1: continue
		q.d = -1.0; q.o.visible = false; _feuer(q.z, q.r * 0.34); s.ton.fern_fx("boeller", s.cam.position.distance_to(q.z), 2.0)
		if titan == null and s.einsatz.an == "" and randf() < 0.45: s.beute.lege(q.z, Beute.mach(Beute.wuerfle(1.6)))
func _feuer(p: Vector3, gr: float) -> void:
	for b in brand: if b.t <= 0: b.t = 6.0; b.m.visible = true; b.m.position = p + Vector3(0, 2.6 * gr, 0); b.m.scale = Vector3.ONE * gr; return
func tick(dt: float) -> void:
	var darf := erlaubt(); if probe_fest(): darf = true
	if an:
		t += dt; if (t > dauer and titan == null) or not darf: aus()
		elif s.einsatz.an == "": # Ausbruch als Schauspiel, Bomben nie direkt auf den Kopf
			bt -= dt; if bt <= 0 and s.kampf.tot <= 0: bt = randf_range(3.5, 8); var q: Vector2 = s._p() + Vector2.from_angle(randf() * TAU) * randf_range(16, 55); if not Geo.solid(q.x, q.y, 0.5) and not Geo.water(q.x, q.y): wirf(q, randf_range(4, 6.5), 2.6, 26)
	elif darf and s.einsatz.an == "" and s.probe.is_empty() and s.aufgabe.dialog.is_empty(): naechste -= dt; if naechste <= 0: los(170)
	k = move_toward(k, 1.0 if an else 0.0, dt / (12.0 if an else 9.0)); s.himmel.asche = k if Geo.tief == null else 0.0; visible = Geo.tief == null; saeule.visible = k > 0.01; see.visible = k > 0.4; flocken.visible = k > 0.05
	if k > 0:
		wolke.set_shader_parameter("kraft", k); var hc: Color = s.himmel.env.fog_light_color; wolke.set_shader_parameter("dunst", Vector3(hc.r, hc.g, hc.b)); glut.set_shader_parameter("menge", k * 0.9); grollen -= dt; if grollen <= 0 and an: grollen = randf_range(4, 9); s.ton.fx("donner", -6, randf_range(0.45, 0.7)); s.beben = maxf(s.beben, 0.35)
	_kometen(dt)
	for b in brand: if b.t > 0: b.t -= dt; b.m.set_instance_shader_parameter("p", minf(1, b.t * 0.6)); b.m.visible = b.t > 0
	if titan: _titan(dt)
func probe_fest() -> bool: return s.probe.has("vulkan")
# --- Magmor
func kampf_los() -> void:
	if not s.alle().any(func(c: Auto) -> bool: return c.art == "mech" and c.pos().distance_to(Vector2(-462, -84)) < 90): s.neu("mech", -462, -84, -1.5) # ein Mech steht immer bereit
	los(9999); k = maxf(k, 0.35); x = START.x; z = START.y; a = PI / 2; phase = "auf"; u = 0; tat = ""; pause = 2.5; titan = Koloss.new("lava"); titan.scale = Vector3.ONE * GR; add_child(titan); gross_hp = 1.0 + 0.07 * (s.stufe_xp() - 1); punkte.clear(); titan.position = Vector3(x, Geo.ground(x, z) - 66, z)
func _punkt(knoten: Node3D, off: Vector3, gr: float, hp: float, art: String) -> void: # leuchtender Kristall, nur dort ist Magmor verwundbar
	var m := Node3D.new(); m.position = off; knoten.add_child(m); var q := Quader.new(); var Z := RandomNumberGenerator.new(); Z.seed = punkte.size() + 3; var e := gr / GR * 0.5
	for i in 11: var d := Vector3(Z.randf_range(-1, 1), Z.randf_range(-1, 1), Z.randf_range(0.1, 1.2)).normalized(); var l := e * Z.randf_range(0.7, 1.35); q.rohr(d * e * 0.2, d * l * 0.75, e * 0.2, e * 0.17, KRISTALL, 0.12, 6, 1.7); q.rohr(d * l * 0.75, d * l, e * 0.17, 0.01, "d8fbff", 0.1, 6, 2.4)
	m.add_child(q.bau(0)); var g: Dictionary = s.kampf.neuer(x, z, "royal", hp * gross_hp); g.o.queue_free(); g.merge({o = m, gr = gr, art = "geist", geist = _punkt_tick, st = 1e9, teil = art, mitte = m}, true); g.tot = _gebrochen.bind(art); punkte.append(g); _punkt_tick(g, 0)
func _punkt_tick(g: Dictionary, dt: float) -> void: var p: Vector3 = g.mitte.global_position; g.x = p.x; g.z = p.z; g.y = p.y - Geo.ground(p.x, p.z) - 0.98 * g.gr; g.zuck -= dt; g.o.scale = Vector3.ONE * (1.25 if g.zuck > 0 else 1.0 + 0.06 * sin(s.beat * PI))
func _gebrochen(art: String) -> void:
	s.beben = 1; s.ton.fx("smash", 4, 0.6); s.ton.fx("fund", -4); tat = ""; pause = 3.4; var n := {"knie": 0, "faust": 0, "herz": 0}; for g in punkte: if g.hp > 0: n[g.teil] += 1
	punkte = punkte.filter(func(g: Dictionary) -> bool: return g.hp > 0)
	match art:
		"knie":
			if n.knie: s.ui.gross_text("EIN KNIE GEBROCHEN", "Noch eins, dann fällt er")
			else: phase = "faellt"; u = 0; s.ui.gross_text("ER FÄLLT", "Schieß auf das Herz in seiner Brust")
		"faust": s.ui.gross_text("FAUST ZERTRÜMMERT", "Sie schlägt nicht mehr so hart")
		"herz": phase = "tot"; u = 0; s.ui.gross_text("MAGMOR ZERBRICHT", "")
func _zahl(art: String) -> int: return punkte.filter(func(g: Dictionary) -> bool: return g.teil == art).size()
func balken() -> Dictionary:
	if titan == null or phase in ["auf", "tot"]: return {}
	var hp := 0.0; for g in punkte: hp += maxf(0, g.hp)
	if phase != "knie" and phase != "faellt": hp += 1500 * gross_hp
	elif phase == "faellt": hp = maxf(hp, 1500 * gross_hp)
	return {hp = hp, max = 3300.0 * gross_hp, n = "Magmor"}
func text() -> String: return {"auf": "Etwas bricht aus dem Boden ...", "geht": "Zerschlage die Kristalle an Knien und Fäusten", "faellt": "Er fällt!", "knie": "Jetzt auf das Herz in der Brust!", "tot": ""}.get(phase, "")
func ende() -> void:
	if titan: titan.queue_free(); titan = null
	punkte.clear(); phase = ""; tat = ""; strahl.visible = false; kern.visible = false; welle.r = -1.0; welle.m.visible = false; if an: aus()
func _brumm(db := 3.0) -> void: s.ton.fx("donner", db, 0.42); s.ton.fx("strahl", -6, 0.4)
func _titan(dt: float) -> void:
	var o := titan; var P: Vector2 = s._p(); var d := P - Vector2(x, z); var l := maxf(d.length(), 0.01); var y := Geo.ground(x, z); var lebt: bool = s.kampf.tot <= 0; _welle(dt); for m: MeshInstance3D in o.kerne: m.set_instance_shader_parameter("glut", 1.0 + (1.5 * u if phase == "tot" else 0.0))
	match phase:
		"auf":
			u = minf(1, u + dt / 5.5); s.beben = maxf(s.beben, 0.6); o.knoechel(0, 0); var e := smoothstep(0.0, 1.0, u); o.position = Vector3(x, y - 58 * (1 - e), z); o.rotation = Vector3(0, a, 0); if randf() < dt * 7: var w := randf() * TAU; s.kampf.knall(Vector3(x + sin(w) * 16, y + 1, z + cos(w) * 16), randf_range(5, 9), 0, true, Color("#ff6a10"))
			if u >= 1:
				phase = "geht"; _brumm(6); s.beben = 1; s.ui.gross_text("MAGMOR", "Triff die blauen Kristalle an Knien und Fäusten")
				for i in 2: _punkt(o.wade[i], Vector3(0, 0.05, 0.72), 5.0, 420, "knie"); _punkt(o.elle[i], Vector3(0, -1.6, 0.75), 4.6, 480, "faust")
			return
		"faellt":
			u = minf(1, u + dt / 1.6); o.knoechel(ph, 0); o.knie(u); o.position = Vector3(x, y, z); if u >= 1: phase = "knie"; pause = 2.5; s.beben = 1; s.ton.fx("smash", 6, 0.5); _stoss(26); _punkt(o.brust, Vector3(0, 2.15, 1.75), 7.5, 1500, "herz")
			return
		"tot":
			u = minf(1, u + dt / 6.0); strahl.visible = false; kern.visible = false; o.knie(1); o.maul(1); o.kopf.rotation.x = -0.7 * smoothstep(0.0, 0.3, u); for i in 2: o.arme(i, 2.4 * smoothstep(0.0, 0.35, u), 0.7, 0.5)
			o.position = Vector3(x + sin(u * 220) * 0.4, y - 48 * pow(smoothstep(0.55, 1.0, u), 2.0), z); s.beben = maxf(s.beben, 0.5); if randf() < dt * 9: s.kampf.knall(o.brust.global_position + Vector3(randf_range(-14, 14), randf_range(-16, 14), randf_range(-10, 10)), randf_range(6, 13), 0, true, Color("#ff8a20"))
			if u >= 1: _sieg()
			return
	# laufen, zielen, zuschlagen
	var knie := phase == "knie"; pause -= dt; var v := 0.0; o.rotation = Vector3(0, a, 0); if tat == "": a = rotate_toward(a, atan2(d.x, d.y), dt * (0.35 if knie else 0.6)); if not knie and l > 44 and lebt: v = 8.5 if l > 90 else 6.0
	if v > 0: x += sin(a) * v * dt; z += cos(a) * v * dt; var S := Vector2(x, z) - START; if S.length() > 170: S = S.limit_length(170); x = START.x + S.x; z = START.y + S.y
	ph += dt * v * 0.21; if v > 0 and signf(cos(ph)) != schritt: schritt = signf(cos(ph)); s.ton.fern_fx("boeller", l, 4.0); s.beben = maxf(s.beben, clampf(1.1 - l / 160, 0.1, 0.5))
	if knie: o.knoechel(0, 0); o.knie(1)
	else: o.knoechel(ph, minf(1, v / 5))
	o.maul(0.25 + 0.15 * sin(s.beat * PI)); o.position = Vector3(x, Geo.ground(x, z), z)
	if tat == "":
		if pause <= 0 and lebt: _waehle(P, l, knie)
	else: _schlag(dt, P, l, knie)
	if l < 9 and s.me.y < 30 and not s.auto: s.me.x = x + d.x / l * 9; s.me.z = z + d.y / l * 9
func _waehle(P: Vector2, l: float, knie: bool) -> void:
	var w := ["bomben", "strahl", "welle"]; if _zahl("faust") > 0 and l < 62 and not knie: w.append_array(["faust", "faust"])
	w.erase(letzte); tat = w.pick_random(); letzte = tat; u = 0; tz = {"bomben": 2.2, "strahl": 3.6, "welle": 1.9, "faust": 1.7}[tat]; var seit := Vector2(-cos(a), sin(a)) * (1.0 if randf() < 0.5 else -1.0)
	match tat:
		"faust": s.welt.zone(P, 13.0, tz, 42, "ff4a08")
		"bomben":
			_brumm(); for i in (9 if knie else 6): wirf(P + Vector2(s.me.vx, s.me.vz) * 0.8 if i == 0 else P + Vector2.from_angle(randf() * TAU) * randf_range(7, 26), randf_range(4.5, 7), 2.0 + i * 0.28, 28)
		"strahl": von = P + seit * 30; bis = P - seit * 34; s.ton.fx("laden", 4, 0.6)
		"welle": s.ton.fx("laden", 0, 0.5)
func _schlag(dt: float, P: Vector2, l: float, knie: bool) -> void:
	var o := titan; u = minf(1, u + dt / tz)
	match tat:
		"faust": var h := smoothstep(0.0, 0.7, u) - smoothstep(0.86, 1.0, u); o.brust.rotation.x = 0.78 - 0.55 * h; for i in 2: o.arme(i, 0.3 + 2.6 * h, 0.12, 0.5 * h)
		"bomben": var h := sin(minf(1, u * 1.3) * PI); o.brust.rotation.x -= 0.5 * h; o.kopf.rotation.x = -0.5 - 0.4 * h; o.maul(1)
		"welle":
			var h := smoothstep(0.0, 0.75, u) - smoothstep(0.9, 1.0, u); if not knie: o.brust.rotation.x = 0.78 - 0.7 * h
			for i in 2: o.arme(i, 0.3 + 2.5 * h, 0.35, 0.4 * h)
		"strahl":
			o.maul(1); var f := clampf((u - 0.3) / 0.7, 0, 1); var q := von.lerp(bis, f); var zi := Vector3(q.x, Geo.ground(q.x, q.y), q.y); var m: Vector3 = o.kopf.global_transform * Vector3(0, 0.12, 1.2); var auf := u > 0.3; strahl.visible = auf; kern.visible = auf; o.kopf.rotation.y = clampf(angle_difference(a, atan2(q.x - x, q.y - z)), -0.9, 0.9); o.kopf.rotation.x = -0.35
			if auf:
				var g := (zi - m).normalized(); var n := (Vector3.UP if absf(g.y) < 0.95 else Vector3.RIGHT).cross(g).normalized(); var r := 1.5 + 0.25 * sin(s.beat * TAU * 3); var ln := m.distance_to(zi); strahl.global_transform = Transform3D(Basis(n * r, g * ln, n.cross(g) * r), (m + zi) / 2); kern.global_transform = Transform3D(Basis(n * r * 0.45, g * ln, n.cross(g) * r * 0.45), (m + zi) / 2); s.beben = maxf(s.beben, 0.4); biss -= dt
				if biss <= 0: biss = 0.16; s.splitter.los(zi, 6, 9, [Color("#ff6a10"), Bau.GELB]); _feuer(zi, 0.8); if P.distance_to(q) < 5.0 and s.me.y < 6: s.kampf.schade(15)
	if u < 1: return
	if tat == "faust": s.beben = 1; _stoss(18)
	elif tat == "welle": s.beben = 1; s.ton.fx("smash", 6, 0.45); _stoss(30)
	strahl.visible = false; kern.visible = false; tat = ""; pause = randf_range(1.0, 1.9) if knie else randf_range(1.5, 2.7)
func _stoss(dmg: float) -> void: welle.r = 6.0; welle.p = Vector2(x + sin(a) * 14, z + cos(a) * 14); welle.traf = false; welle.dmg = dmg
func _welle(dt: float) -> void: # laeuft ueber den Boden, drueberspringen
	if welle.r < 0: return
	welle.r += dt * 27; var m: MeshInstance3D = welle.m; m.visible = true; m.position = Vector3(welle.p.x, Geo.ground(welle.p.x, welle.p.y), welle.p.y); m.scale = Vector3(welle.r, 1, welle.r); m.set_instance_shader_parameter("staerk", clampf((135 - welle.r) / 40, 0, 1.4)); var l: float = s._p().distance_to(welle.p)
	if not welle.traf and absf(l - welle.r) < 1.6 and s.me.y < 1.1: welle.traf = true; s.kampf.schade(welle.dmg); if not s.auto: s.me.vy = 9.0; s.me.y += 0.1
	if welle.r > 135: welle.r = -1.0; m.visible = false
func _sieg() -> void:
	var p := Vector3(x, 0, z); var P: Vector3 = s._p3_abs(); var q := P + (p - P).limit_length(9); for i in 5: s.beute.lege(Vector3(q.x + sin(i * 1.26) * 3, 0, q.z + cos(i * 1.26) * 3), Beute.mach(4 if i == 0 else maxi(2, Beute.wuerfle(3.0))))
	s.beute.erz.gold += 3; s.beute.erz.kristall += 6; s.erfahrung(400); s.fest.grosse_show(); s.einsatz.ende.call_deferred(true); ende()
