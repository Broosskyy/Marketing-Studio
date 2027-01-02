class_name Kaefig extends Node3D
# Kaefigkampf: eins gegen eins im Achteck, Seitenansicht, zwei Gewinnrunden, sechs Gegner
const ORT := Vector2(-138, 88); const RAND := 6.2
const GEGNER := [{n = "Banden-Benno", look = "bucket", hp = 90.0, mut = 0.35}, {n = "Neon-Nele", look = "cyber", hp = 105.0, mut = 0.5}, {n = "Zirkus-Zarko", look = "circus", hp = 120.0, mut = 0.62}, {n = "Basalt-Bruno", look = "tactic", hp = 132.0, mut = 0.7, zug = ["kopfstoss"]}, {n = "Käfigmeister", look = "storm", hp = 150.0, mut = 0.78, zug = ["feger"]}, {n = "Goldener Großvater", look = "gold", hp = 175.0, mut = 0.88, gold = 1.0, zug = ["feger", "kopfstoss"]}]
# dauer, Treffermoment, Reichweite, Schaden, Rueckstoss, Hub
const ZUG := {"schlag": [0.30, 0.10, 1.75, 6.0, 2.5, 0.0], "schlag2": [0.30, 0.10, 1.8, 7.0, 3.0, 0.0], "haken": [0.46, 0.18, 1.8, 13.0, 5.5, 5.0], "tritt": [0.52, 0.22, 2.2, 11.0, 7.0, 0.0], "sprungtritt": [0.5, 0.12, 2.1, 12.0, 7.0, 2.0], "wurf": [0.95, 0.22, 1.4, 17.0, 7.5, 7.0], "feger": [0.62, 0.3, 2.1, 9.0, 2.0, 4.2], "kopfstoss": [0.6, 0.34, 1.7, 15.0, 8.0, 0.0], "spezial": [1.0, 0.55, 14.0, 30.0, 9.0, 5.0]}
var s: Node; var an := false; var K: Array[Dictionary] = []; var runde := 0; var siege := [0, 0]; var stufe := 0; var phase := ""; var t := 0.0; var zeit := 60.0; var strahl: MeshInstance3D; var st := 0.0; var y0 := 0.0; var druck := {}; var lichter: Array[OmniLight3D] = []; var schein: Array[MeshInstance3D] = []
func _init(spiel: Node) -> void:
	s = spiel; y0 = -99; for i in 8: y0 = maxf(y0, Geo.ground(ORT.x + sin(i * 0.785) * 9, ORT.y + cos(i * 0.785) * 9))
	y0 += 0.9; position = Vector3(ORT.x, y0, ORT.y); _bauen()
func _bauen() -> void:
	var q := Quader.new(); q.rohr(Vector3(0, -2.4, 0), Vector3(0, 0, 0), 9.4, 9.0, "17171b", 0.6, 8); q.rohr(Vector3(0, -0.02, 0), Vector3(0, 0.02, 0), 8.3, 8.3, "8a1218", 0.75, 8); q.rohr(Vector3(0, 0.0, 0), Vector3(0, 0.03, 0), 3.0, 3.0, "ffb80a", 0.7, 40); q.rohr(Vector3(0, 0.0, 0), Vector3(0, 0.035, 0), 2.6, 2.6, "8a1218", 0.7, 40)
	for i in 8:
		var a := (i + 0.0) * TAU / 8; var b := (i + 1) * TAU / 8; var A := Vector3(cos(a), 0, sin(a)) * 8.4; var B := Vector3(cos(b), 0, sin(b)) * 8.4
		q.rohr(A, A + Vector3(0, 4.6, 0), 0.13, 0.13, "d8a020", 0.3, 10); q.stab(A + Vector3(0, 4.6, 0), B + Vector3(0, 4.6, 0), 0.16, "d8a020", 0.3); q.stab(A + Vector3(0, 0.15, 0), B + Vector3(0, 0.15, 0), 0.2, "ff2818", 0.4, -2.2)
		for k in range(1, 9):
			var p := A.lerp(B, k / 9.0); if p.z < 5.5: q.rohr(p, p + Vector3(0, 4.6, 0), 0.035, 0.035, "aab2ba", 0.3, 6, 0, false)
		var bo := A; for k in range(1, 6): var w := k / 5.0 * PI / 2; var n := Vector3(cos(a) * cos(w), 0, sin(a) * cos(w)) * 8.4 + Vector3(0, 4.6 + sin(w) * 3.4, 0); q.rohr(bo, n, 0.09, 0.09, "d8a020", 0.3, 6, 0, false); bo = n
	for x: float in [-1.0, 1.0]:
		for z: float in [-9.5, 9.5]: q.traverse(Vector3(x * 11, -0.9 - 2, z), Vector3(x * 11, 8.5, z), 0.6); q.kiste(Vector3(1.6, 0.5, 0.6), Vector3(x * 11, 8.6, z), "26262b", 0.5); q.kiste(Vector3(1.4, 0.36, 0.05), Vector3(x * 10.75, 8.4, z * 0.96), "fff0d0", 0.3, 4)
	for i in 5: q.kiste(Vector3(2.4, 0.2, 0.5), Vector3(0, -0.12 - i * 0.2, -9.3 - i * 0.45), "3a3d42", 0.6)
	add_child(q.bau(700)); var sch := Bau.schild("KÄFIGKAMPF", 9, Color("#8a1218")); sch.position = Vector3(0, 6.4, -8.8); add_child(sch)
	for x: float in [-4.0, 4.0]: var l := OmniLight3D.new(); l.position = Vector3(x, 5.5, 3); l.light_color = Color(1, 0.75, 0.5) if x < 0 else Color(1, 0.35, 0.25); l.omni_range = 15; l.light_energy = 2.5; add_child(l); lichter.append(l)
	var c := CylinderMesh.new(); c.top_radius = 1; c.bottom_radius = 1; c.height = 1; c.radial_segments = 16; c.rings = 1; c.cap_top = false; c.cap_bottom = false; strahl = Bau.effekt(c, "kraft", Color("#40c8ff")); strahl.visible = false; add_child(strahl)
	var P := []; for i in 8: P.append(ORT + Vector2(cos(i * TAU / 8), sin(i * TAU / 8)) * 9.4)
	Geo.koerper(ORT, 12, y0 - 2, P)
	var g := {g = Node3D.new(), menge = []}; (g.g as Node3D).position = Vector3(ORT.x, y0 - 1.5, ORT.y); s.add_child(g.g); s.fest.call("_menge", g, -19, 19, -20, -11.5, 1.2, func(p: Vector3) -> bool: return absf(p.x) > 2.4); s.fest.call("_menge", g, -22, -12.5, -10, 12, 0.9, Callable()); s.fest.call("_menge", g, 12.5, 22, -10, 12, 0.9, Callable())
	for m: MultiMeshInstance3D in g.menge: # zum Kaefig drehen
		if m.has_meta("wo"): var W: Array = m.get_meta("wo"); for i in W.size(): var V: Transform3D = W[i]; W[i] = Transform3D(Basis(Vector3.UP, atan2(-V.origin.x, -V.origin.z)).scaled(Vector3.ONE * 0.8), V.origin)
		else: for i in m.multimesh.instance_count: var T := m.multimesh.get_instance_transform(i); T.basis = Basis(Vector3.UP, atan2(-T.origin.x, -T.origin.z)).scaled(Vector3.ONE * 0.8); m.multimesh.set_instance_transform(i, T)
func _neu(name_: String, look: String, x: float, hp: float) -> Dictionary: var o := Affe.new(look, true); o.scale = Vector3.ONE * 0.95; add_child(o); return {o = o, n = name_, x = x, y = 0.0, vx = 0.0, vy = 0.0, hp = hp, max = hp, kraft = 0.0, tat = "", tt = 0.0, traf = false, starr = 0.0, block = false, kombo = 0, kt = 0.0, folge = "", ph = 0.0, denk = 0.0, will = 0.0, boden = 0.0}
func los() -> void: an = true; stufe = 0; s.affe.visible = false; s.auto = null; s.schirm.visible = false; s.kampf.nimm("faust"); _paarung()
func _paarung() -> void: siege = [0, 0]; runde = 0; _runde()
func _runde() -> void:
	for k in K: k.o.queue_free()
	K.clear(); var g: Dictionary = GEGNER[stufe]; K.append(_neu("Du", s.look, -1.9, 100.0 + 4 * (s.stufe_xp() - 1))); K.append(_neu(g.n, g.look, 1.9, g.hp)); if g.has("gold"): (K[1].o as Affe).gold(1.0); K[1].o.scale = Vector3.ONE * 1.08
	runde += 1; phase = "ansage"; t = 1.6; zeit = 60; st = 0; s.ui.gross_text("RUNDE %d" % runde, "Du gegen %s" % g.n); s.ton.fx("beat")
func ende(gut: bool) -> void:
	an = false; for k in K: k.o.queue_free()
	K.clear(); strahl.visible = false; s.hin(ORT.x, ORT.y - 15, 0.0); s.einsatz.ende(gut, "Komm wieder, wenn du dich traust")
func taste(a: String) -> void: druck[a] = 0.18 # kurz merken, damit Kombos leicht gehen
func _start(k: Dictionary, a: String) -> void:
	if k.starr > 0 or k.boden > 0 or phase != "kampf": return
	if a == "sprung":
		if k.y <= 0 and k.tat == "": k.vy = 8.4; k.y = 0.02; s.ton.fx("jump")
		return
	if k.tat != "" and not (k.tat in ["schlag", "schlag2"] and k.traf and k.tt > 0.16): return
	if a == "spezial" and k.kraft < 100: a = "wurf" # nah dran: packen und werfen, dagegen hilft kein Block
	if a == "wurf" and (k.y > 0 or absf(K[0].x - K[1].x) > 2.2): return
	if a == "spezial":
		if k.y > 0: return
		k.kraft = 0.0; s.ton.fx("super")
	elif a == "schlag": a = k.folge if k.kt > 0.65 and k.folge != "" else "schlag"; if k.y > 0.1: a = "sprungtritt"
	elif a == "tritt" and k.y > 0.1: a = "sprungtritt"
	k.tat = a; k.tt = 0.0; k.traf = false
	if a == "wurf": s.ton.fx("tick"); return
	if a != "spezial": s.ton.fx("tick"); var z: Dictionary = K[1] if k == K[0] else K[0]; if absf(z.x - k.x) > 1.15: k.vx = signf(z.x - k.x) * 4.5 # Schritt nach vorn
func _treffer(k: Dictionary, z: Dictionary) -> void:
	var g: Array = ZUG[k.tat]; k.traf = true; var d: float = signf(z.x - k.x); if d == 0: d = 1.0
	if absf(z.x - k.x) > g[2] or absf(z.y - k.y) > 1.5 or z.boden > 0: k.kombo = 0; return
	var p := position + Vector3(z.x - d * 0.35, 1.35 + z.y, 0.3); var n: float = g[3]
	if k.tat == "wurf":
		if z.y > 0.1: return
		if z.tat == "wurf" and z.tt < 0.35: k.vx = -d * 7; z.vx = d * 7; k.tat = ""; z.tat = ""; s.ton.fx("smash"); s.splitter.los(p, 10, 4, [Bau.WEISS]); s.ui.zahl(p, 0); return # beide packen zu: abgewehrt
		z.x = clampf(k.x - d * 0.9, -RAND, RAND); z.block = false; d = -d; s.ui.plus("WURF")
	if z.block and z.y <= 0 and not (k.tat in ["wurf", "feger"]): n *= 0.15; z.vx = d * g[4] * 0.5; z.starr = 0.12; s.ton.fx("tick"); s.splitter.los(p, 4, 3, [Bau.WEISS]); z.kraft = minf(100, z.kraft + 6)
	else:
		k.kombo += 1; k.kt = 1.3; k.folge = {"schlag": "schlag2", "schlag2": "haken"}.get(k.tat, ""); n *= 1.0 + 0.08 * minf(5, k.kombo - 1); z.vx = d * g[4]; z.starr = 0.3; z.tat = ""; if g[5] > 0: z.vy = g[5]; z.y = 0.02; z.boden = 0.75
		s.ton.fx("smash" if n > 9 else "hurt"); s.splitter.los(p, int(5 + n), 3 + n * 0.25, [Bau.GELB, Bau.ROT, Bau.WEISS]); st = 0.06 + n * 0.004; s.beben = maxf(s.beben, n * 0.022); s.ui.zahl(p + Vector3(0, 0.5, 0), roundi(n)); k.kraft = minf(100, k.kraft + n * 1.5); z.kraft = minf(100, z.kraft + n * 0.9)
	z.hp = maxf(0, z.hp - n)
func _denke(k: Dictionary, z: Dictionary, dt: float) -> void: # Gegner
	k.denk -= dt; var l := absf(z.x - k.x); var mut: float = GEGNER[stufe].mut
	if k.denk <= 0:
		k.denk = randf_range(0.12, 0.42) * (1.35 - mut); k.will = 0.0; k.block = false
		if z.tat != "" and l < 2.6 and randf() < mut * 0.75: k.block = true; k.denk = 0.35
		elif l > 1.6:
			k.will = signf(z.x - k.x) * (1.0 if randf() < 0.55 + mut * 0.4 else -0.5)
			if l < 3.4 and randf() < 0.14: _start(k, "sprung")
		elif z.block and randf() < mut * 0.7 or randf() < mut * 0.07: _start(k, "wurf")
		elif GEGNER[stufe].has("zug") and randf() < 0.2: _start(k, GEGNER[stufe].zug.pick_random())
		elif randf() < mut + 0.1: _start(k, "tritt" if randf() < 0.35 else "schlag")
		else: k.will = -signf(z.x - k.x)
		if k.kraft >= 100 and l > 2 and randf() < mut * 0.5: _start(k, "spezial")
func _bewege(k: Dictionary, z: Dictionary, dt: float) -> void:
	k.starr = maxf(0, k.starr - dt); k.kt -= dt; if k.kt <= 0: k.kombo = 0
	if k.y > 0 or k.vy > 0:
		k.vy -= 22 * dt; k.y = maxf(0, k.y + k.vy * dt)
		if k.y == 0: k.vy = 0.0
	elif k.boden > 0: k.boden = maxf(0, k.boden - dt)
	var frei: bool = k.starr <= 0 and k.boden <= 0 and k.tat == "" and k.hp > 0
	var v: float = k.will * (4.6 if signf(k.will) == signf(z.x - k.x) else 3.4) if frei and not k.block and phase == "kampf" else 0.0; k.vx = lerpf(k.vx, v, minf(1, dt * (12 if frei else 5))); k.x = clampf(k.x + k.vx * dt, -RAND, RAND); k.ph += absf(k.vx) * dt * 2.2
	if absf(k.x - z.x) < 1.05 and absf(k.y - z.y) < 1.3: var w: float = (1.05 - absf(k.x - z.x)) / 2 * (signf(k.x - z.x) if k.x != z.x else 1.0); k.x = clampf(k.x + w, -RAND, RAND); z.x = clampf(z.x - w, -RAND, RAND)
	if k.tat != "":
		k.tt += dt; var g: Array = ZUG[k.tat]; if not k.traf and k.tt >= g[1]: _treffer(k, z)
		if k.tt >= g[0]: k.tat = ""
	_pose(k, z)
func _pose(k: Dictionary, z: Dictionary) -> void:
	var o: Affe = k.o; var d: float = signf(z.x - k.x) if z.x != k.x else 1.0; o.position = Vector3(k.x, k.y, 0); o.rotation = Vector3(0, lerp_angle(o.rotation.y, PI / 2 * d, 0.35), 0); var u: float = clampf(k.tt / ZUG[k.tat][1], 0, 1) if k.tat != "" else 0.0; if k.tat != "" and k.tt > ZUG[k.tat][1]: u = 1 - clampf((k.tt - ZUG[k.tat][1]) / (ZUG[k.tat][0] - ZUG[k.tat][1]), 0, 1)
	if k.hp <= 0 or k.boden > 0 and k.y <= 0.05: o.reset(-1.45, 0.25); o.arms(0, -0.4, 0, -0.4); return
	if absf(k.vx) > 0.8 and k.tat == "" and k.y <= 0: o.run(k.ph, minf(0.7, absf(k.vx) / 5))
	else: o.reset(0.1, -0.06 + absf(sin(s.beat * PI)) * 0.04); o.legs(-0.45, 0.3, 0.7, 0.45)
	o.arms(-1.25, 0.55, -1.05, 0.55); o.elbow(1.5, 1.5) # Deckung
	if k.starr > 0: o.r(Affe.HEAD, -0.5); o.r(Affe.CHEST, -0.35); o.arms(-0.4, 0.1, -0.4, 0.1)
	if k.block: o.arms(-1.75, 0.75, -1.75, 0.75); o.elbow(1.9, 1.9); o.r(Affe.CHEST, 0.15)
	if k.y > 0.05 and k.tat == "": o.legs(-1.1, -0.6, 1.4, 1.0)
	match k.tat:
		"schlag": o.r(Affe.ARMR, -1.05 - 0.5 * u, 0, -0.55); o.sk.set_bone_pose_rotation(Affe.FORER, Quaternion(o.AR, 1.5 - 1.45 * u)); o.r(Affe.CHEST, 0.05, -0.5 * u)
		"schlag2": o.r(Affe.ARML, -1.25 - 0.3 * u, 0, 0.55); o.sk.set_bone_pose_rotation(Affe.FOREL, Quaternion(o.AL, 1.5 - 1.45 * u)); o.r(Affe.CHEST, 0.05, 0.6 * u)
		"haken": o.r(Affe.ARMR, -0.3 - 2.3 * u, 0, -0.45); o.sk.set_bone_pose_rotation(Affe.FORER, Quaternion(o.AR, 1.2)); o.r(Affe.CHEST, -0.25 * u, -0.8 * u); o.sk.position.y = 0.25 * u
		"tritt": o.r(Affe.LEGR, -1.75 * u); o.r(Affe.SHINR, 0.9 * (1 - u)); o.r(Affe.CHEST, -0.35 * u); o.sk.rotation.x = -0.25 * u
		"sprungtritt": o.r(Affe.LEGR, -1.5); o.r(Affe.SHINR, 0.1); o.r(Affe.LEGL, -0.4); o.r(Affe.SHINL, 1.6); o.sk.rotation.x = -0.35
		"wurf": o.arms(-1.5 - 1.3 * u, 0.35, -1.5 - 1.3 * u, 0.35); o.elbow(0.4, 0.4); o.r(Affe.CHEST, -0.5 * u)
		"feger": o.r(Affe.LEGR, -1.35, 0, 0.2); o.r(Affe.SHINR, 0.05); o.r(Affe.LEGL, -1.5); o.r(Affe.SHINL, 2.2); o.sk.position.y = -0.45; o.rotation.y += -1.1 + 2.0 * u
		"kopfstoss": o.r(Affe.CHEST, -0.55 + 1.35 * u); o.r(Affe.HEAD, 0.4 * u); o.arms(0.6, 0.5, 0.6, 0.5)
		"spezial": o.arms(-1.5, 0.75, -1.5, 0.75); o.elbow(0.15, 0.15); o.r(Affe.CHEST, 0.12)
func tick(dt: float) -> void:
	for i in lichter.size(): lichter[i].light_energy = 1.8 + pow(1 - fposmod(s.beat + i * 0.5, 1), 2) * 2.5
	visible = s._p().distance_to(ORT) < 700
	if not an: return
	for a: String in druck.keys(): druck[a] -= dt; if druck[a] <= 0: druck.erase(a)
	if st > 0: st -= dt; dt *= 0.12 # Trefferstopp
	var P := K[0]; var G := K[1]; t -= dt
	match phase:
		"ansage":
			if t <= 0: phase = "kampf"; s.ui.gross_text("KAMPF!", ""); s.ton.fx("drop")
		"kampf":
			zeit -= dt; var i: Vector2 = s.ui.eingabe(); P.will = i.x if absf(i.x) > 0.25 else 0.0; P.block = i.y > 0.5 or absf(P.will) > 0.2 and signf(P.will) != signf(G.x - P.x) and G.tat != "" and absf(G.x - P.x) < 3.2
			for a: String in ["spezial", "tritt", "schlag", "sprung"]: if druck.has(a): var vor: String = P.tat; var y: float = P.vy; _start(P, a); if P.tat != vor or P.vy != y: druck.erase(a)
			_denke(G, P, dt)
			if P.hp <= 0 or G.hp <= 0 or zeit <= 0: var w := 0 if P.hp / P.max >= G.hp / G.max else 1; siege[w] += 1; phase = "aus"; t = 2.2; st = 0.5; s.ui.gross_text("K. O." if zeit > 0 else "ZEIT UM", "Runde an %s" % K[w].n); s.ton.fx("super" if w == 0 else "hurt")
		"aus":
			P.will = 0.0; G.will = 0.0
			if t <= 0:
				if siege[1] >= 2: ende(false); return
				if siege[0] >= 2:
					stufe += 1; s.erfahrung(40); s.bananen += 30
					if stufe >= GEGNER.size(): ende(true); return
					_paarung(); return
				_runde(); return
	_bewege(P, G, dt); _bewege(G, P, dt)
	if phase == "aus": var w := 0 if P.hp / P.max >= G.hp / G.max else 1; if K[w].hp > 0: K[w].o.dance(s.beat, 0)
	strahl.visible = false # Energiestrahl
	for k in K: if k.tat == "spezial" and k.tt > 0.5: var z: Dictionary = K[1] if k == K[0] else K[0]; var d: float = signf(z.x - k.x); var a: float = k.x + d * 1.0; var b := RAND * 1.3 * d; strahl.visible = true; strahl.position = Vector3((a + b) / 2, 1.4, 0); strahl.rotation.z = PI / 2; var r: float = 0.42 * sin(clampf((k.tt - 0.5) / 0.5, 0, 1) * PI); strahl.scale = Vector3(r + 0.02, absf(b - a), r + 0.02); s.beben = maxf(s.beben, 0.3)
	s.me.x = ORT.x; s.me.z = ORT.y; s.me.y = 0.0; s.affe.visible = false
func kamera(dt: float) -> void:
	var m: float = (K[0].x + K[1].x) / 2; var l := absf(K[0].x - K[1].x); var gr := s.get_viewport().get_visible_rect().size as Vector2; var hk := gr.x / gr.y; var d := maxf(4.1, l * 0.62 + 2.1) * (1.0 if hk > 1.2 else 1.55 if hk < 0.8 else 1.2); var c: Camera3D = s.cam; var b: float = s.beben
	var soll := position + Vector3(m + randf_range(-0.12, 0.12) * b, 1.55 + randf_range(-0.1, 0.1) * b, d); c.position = c.position.lerp(soll, 1.0 if c.position.distance_to(soll) > 12 else minf(1, dt * 7)); c.look_at(Vector3(c.position.x, position.y + 1.3, position.z)); c.fov = 52
