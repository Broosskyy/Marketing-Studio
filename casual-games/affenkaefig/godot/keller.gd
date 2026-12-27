class_name Keller extends Node3D
# Verlies: die echten Lavakeller unter Mendig, frei nachempfunden. Basalthallen, Bierfaesser, Glut und der Basstitan
const EIN := Vector2(-1854, -1656); const DREH := -0.62; const Z := 5.0; const TIEFE := -46.0; const HOCH := 7.5
const PLAN := [
	"##########################", "#######........###########", "##E....l.......####......#", "##.....##..#...###..K..l.#", "##..l..##......g....#....#", "########..g.b..####..g...#", "#####b...#...######......#",
	"####...g...l..####..##..##", "####.K..#....g..........##", "#####....b...####..l..g.##", "#######..#########......##", "######....#############.##", "#####..l..g############.##", "####..#....####......##..#",
	"####.....g.....l.......l.#", "#####..K..####..#..#.....#", "##########################", "##########################"]
const PLAN2 := [ # Thronsaal
	"##############", "####......####", "##..........##", "#..l......l..#", "#............#", "#.....B......#", "#............#", "#..l......l..#", "##..........##", "####......####", "######..######", "######..######"]
var s: Node; var feld: Array[String] = []; var o0 := Vector2.ZERO; var innen := Node3D.new(); var eingang := Node3D.new(); var nahe := ""; var lampen: Array[OmniLight3D] = []; var titan := {}; var ringe: Array[Dictionary] = []; var start := Vector2.ZERO; var thron := Vector2.ZERO; var glut: Array[Vector2] = []; var gewonnen := false; var rausch := FastNoiseLite.new()
func _init(spiel: Node) -> void:
	s = spiel; for z in PLAN.size() + PLAN2.size(): feld.append("")
	for i in PLAN.size(): feld[i] = PLAN[i]
	for i in PLAN2.size(): feld[PLAN.size() + i] = "#".repeat(12) + PLAN2[PLAN2.size() - 1 - i]
	for z: int in [15, 16, 17]: feld[z] = feld[z].substr(0, 18) + ".." + feld[z].substr(20)
	o0 = EIN - Vector2(12, 12); rausch.frequency = 0.16; rausch.fractal_octaves = 3; rausch.seed = 7; add_child(eingang); _eingang(); innen.visible = false; add_child(innen)
static func _w(z: Vector2i, o: Vector2) -> Vector2: return o + Vector2(z.x + 0.5, z.y + 0.5) * Z
func wand(x: int, z: int) -> bool: return z < 0 or z >= feld.size() or x < 0 or x >= feld[z].length() or feld[z][x] == "#"
func fest(px: float, pz: float) -> bool: return wand(floori((px - o0.x) / Z), floori((pz - o0.y) / Z))
func schiebe(px: float, pz: float, r: float) -> Vector3: # Kreis aus den Felswaenden
	r += 0.45; var x := (px - o0.x) / Z; var z := (pz - o0.y) / Z; var i := floori(x); var j := floori(z); var hit := 0.0; var q := r / Z
	for e: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		if not wand(i + e.x, j + e.y): continue
		if e.x:
			var g := (i + 1 - q) if e.x > 0 else (i + q)
			if (x > g) == (e.x > 0):
				hit = maxf(hit, absf(x - g) * Z)
				x = g
				Geo.n = Vector2(-e.x, 0)
		else: var g := (j + 1 - q) if e.y > 0 else (j + q); if (z > g) == (e.y > 0): hit = maxf(hit, absf(z - g) * Z); z = g; Geo.n = Vector2(0, -e.y)
	for ex: int in [-1, 1]:
		for ez: int in [-1, 1]:
			if not wand(i + ex, j + ez): continue
			var c := Vector2(i + (1 if ex > 0 else 0), j + (1 if ez > 0 else 0)); var d := Vector2(x, z) - c; var l := d.length()
			if l < q and l > 0.001: Geo.n = d / l; hit = maxf(hit, (q - l) * Z); x = c.x + Geo.n.x * q; z = c.y + Geo.n.y * q
	return Vector3(x * Z + o0.x, z * Z + o0.y, hit)
func _eingang() -> void: # Schachthaus aus Basalt mit Treppe
	var y := Geo.ground(EIN.x, EIN.y); eingang.position = Vector3(EIN.x, y, EIN.y); eingang.rotation.y = DREH; var q := Quader.new()
	for x: float in [-2.3, 2.3]: q.kiste(Vector3(0.9, 3.4, 4.6), Vector3(x, 1.7, -1.6), "4a484a", 0.9, 0, 2)
	q.kiste(Vector3(5.5, 0.9, 4.8), Vector3(0, 3.6, -1.6), "3a383a", 0.9, 0, 2); q.kiste(Vector3(3.8, 3.4, 0.4), Vector3(0, 1.7, -3.7), "0a0a0c", 0.95)
	for i in 5: q.kiste(Vector3(3.6, 0.2, 0.6), Vector3(0, 0.55 - i * 0.13, -0.2 - i * 0.62), "5a585a", 0.9, 0, 2)
	q.kiste(Vector3(3.7, 3.2, 0.1), Vector3(0, 1.6, -2.9), "ff5010", 0.8, 0.5)
	for x: float in [-1.5, 1.5]: q.rohr(Vector3(x * 2.4, 0.0, 1.6), Vector3(x * 2.4, 1.1, 1.6), 0.42, 0.42, "7a4a24", 0.7, 14); q.kiste(Vector3(0.3, 0.4, 0.3), Vector3(x * 1.05, 2.6, 0.85), "ffb040", 0.3, 4)
	eingang.add_child(q.bau(500)); var t := Bau.schild("LAVAKELLER", 4.6, Color("#5c0c12")); t.position = Vector3(0, 4.7, 0.6); eingang.add_child(t); Geo.koerper(EIN, 4, y, [Vector2(-2.8, -4), Vector2(2.8, -4), Vector2(2.8, -1.2), Vector2(-2.8, -1.2)].map(func(v: Vector2) -> Vector2: return EIN + v.rotated(-DREH)))
func _bieg(p: Vector3) -> Vector3: return p + Vector3(rausch.get_noise_3d(p.x, p.y, p.z), rausch.get_noise_3d(p.x + 90, p.y, p.z) * 0.6, rausch.get_noise_3d(p.x, p.y + 90, p.z)) * 1.7
func _gewoelbe(x: float, z: float) -> float: return HOCH + rausch.get_noise_2d(x * 0.35, z * 0.35) * 2.6
func _fels(w: Vector3, n: Vector3, v: int) -> Vector3: # Punkt auf der Felswand, v von 0 (Boden) bis 6 (Decke)
	var r := _bieg(Vector3(w.x, TIEFE + _gewoelbe(w.x, w.z) * v / 6.0, w.z)); if v == 0: r.y = TIEFE - 0.25
	return r + n * (0.35 * sin(v / 6.0 * PI))
func _bauen() -> void:
	if innen.get_child_count(): return
	var stoff := ShaderMaterial.new(); stoff.shader = load("res://shaders/keller.gdshader"); stoff.set_shader_parameter("farbe", Bau.farbe); stoff.set_shader_parameter("relief", Bau.relief); var q := Quader.new(); var T := TIEFE
	for bz in range(0, feld.size(), 4):
		for bx in range(0, 26, 4):
			var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0); var leer := true
			for z in range(bz, mini(bz + 4, feld.size())):
				for x in range(bx, mini(bx + 4, feld[z].length())):
					if wand(x, z): continue
					leer = false; var a := Vector3(o0.x + x * Z, T, o0.y + z * Z); var N := 4; var h := Z / N
					for i in N:
						for j in N:
							var p := a + Vector3(i * h, 0, j * h); var F := func(u: int, v: int) -> Vector3: var w := p + Vector3(u * h, 0, v * h); return w + Vector3(0, rausch.get_noise_2d(w.x * 2, w.z * 2) * 0.1 - 0.03, 0)
							for k: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]: st.add_vertex(F.call(k.x, k.y))
							var D := func(u: int, v: int) -> Vector3: var w := p + Vector3(u * h, 0, v * h); return _bieg(Vector3(w.x, T + _gewoelbe(w.x, w.z), w.z))
							for k: Vector2i in [Vector2i(0, 0), Vector2i(1, 1), Vector2i(1, 0), Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1)]: st.add_vertex(D.call(k.x, k.y))
					for e: Array in [[Vector2i(1, 0), Vector3(Z, 0, 0), Vector3(0, 0, 1)], [Vector2i(-1, 0), Vector3(0, 0, Z), Vector3(0, 0, -1)], [Vector2i(0, 1), Vector3(Z, 0, Z), Vector3(-1, 0, 0)], [Vector2i(0, -1), Vector3(0, 0, 0), Vector3(1, 0, 0)]]:
						if not wand(x + e[0].x, z + e[0].y): continue
						var n := Vector3(e[0].x, 0, e[0].y)
						var W := func(u: int, v: int) -> Vector3: return _fels(a + e[1] + e[2] * u * h, n, v)
						for i in N: for j in 6: for k: Vector2i in [Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(1, 0)]: st.add_vertex(W.call(i + k.x, j + k.y))
			if leer: continue
			st.index(); st.generate_normals(); var m := MeshInstance3D.new(); m.mesh = st.commit(); m.material_override = stoff; innen.add_child(m)
	for z in feld.size():
		for x in feld[z].length():
			var p := _w(Vector2i(x, z), o0); var P := Vector3(p.x, T, p.y)
			match feld[z][x]:
				"E": start = p
				"B": thron = p
				"l":
					q.rohr(P, P + Vector3(0, 2.3, 0), 0.05, 0.05, "2a2a2c", 0.6, 8); q.kiste(Vector3(0.34, 0.44, 0.34), P + Vector3(0, 2.5, 0), "ffa040", 0.3, 6); q.kiste(Vector3(0.44, 0.06, 0.44), P + Vector3(0, 2.76, 0), "2a2a2c", 0.6); var l := OmniLight3D.new(); l.position = P + Vector3(0, 2.6, 0); l.light_color = Color(1, 0.6, 0.28); l.light_energy = 5; l.omni_range = 17; l.omni_attenuation = 1.1; innen.add_child(l); lampen.append(l)
				"b":
					for i in 5: var u := Vector3(-1.6 + (i % 3) * 1.15, 0.52 + (i / 3) * 0.9, 0.0) + Vector3((i / 3) * 0.6, 0, 0); q.rohr(P + u + Vector3(0, 0, -0.65), P + u + Vector3(0, 0, 0.65), 0.5, 0.5, "6a4020", 0.7, 16); for k: float in [-0.5, 0.5]: q.rohr(P + u + Vector3(0, 0, k - 0.05), P + u + Vector3(0, 0, k + 0.05), 0.53, 0.53, "2a2a2c", 0.4, 16)
	for i in 7: var w := i * TAU / 7; var p := thron + Vector2(sin(w), cos(w)) * 17.5; if not fest(p.x, p.y): glut.append(p); q.rohr(Vector3(p.x, T - 0.1, p.y), Vector3(p.x, T + 0.07, p.y), 2.2, 1.9, "ff4a08", 0.5, 18, 2.6)
	for x: float in [-1.0, 1.0]: # Boxentuerme im Thronsaal
		for k in 4: q.kiste(Vector3(2.4, 1.6, 1.8), Vector3(thron.x + x * 9, T + 0.8 + k * 1.62, thron.y + 21), "101013", 0.8); q.kiste(Vector3(1.3, 1.3, 0.05), Vector3(thron.x + x * 9, T + 0.8 + k * 1.62, thron.y + 20.08), "ff2a10", 0.4, -2.4)
	innen.add_child(q.bau(0)); var hl := OmniLight3D.new(); hl.position = Vector3(thron.x, T + 5, thron.y); hl.light_color = Color(1, 0.25, 0.1); hl.light_energy = 4; hl.omni_range = 26; innen.add_child(hl); lampen.append(hl)
func hinab() -> void:
	_bauen(); s.kampf.raeume(); Geo.tief = self; s.stadt.visible = false; s.fest.visible = false; s.bahn.visible = false; s.orte.visible = false; s.saeule.visible = false; innen.visible = true; eingang.visible = false; s.himmel.innen = true; s.bau.leeren(); s.hin(start.x, start.y, PI / 2); s.me.a = PI / 2; gewonnen = false; titan = {}
	for n in ["autos", "verkehr", "polizei"]: for c: Auto in s.get(n): c.visible = false
	for p: Dictionary in s.leute: p.o.visible = false
	for z in feld.size():
		for x in feld[z].length():
			var p := _w(Vector2i(x, z), o0)
			match feld[z][x]:
				"K": s.kampf.kiste(p.x, p.y)
				"g":
					for i in 2: var g: Dictionary = s.kampf.neuer(p.x + i * 1.6 - 0.8, p.y, "block" if (x + i) % 3 else "taktik", 60.0 + 10 * s.stufe_xp()); g.heim = p; g.um = p
	s.ui.gross_text("LAVAKELLER", "Tief unter Mendig. Finde den Basstitan")
func hinauf() -> void:
	s.kampf.raeume(); Geo.tief = null; for n in [s.stadt, s.fest, s.bahn, s.orte, eingang]: n.visible = true
	innen.visible = false; s.himmel.innen = false; titan = {}; for r in ringe: r.m.queue_free()
	ringe.clear(); s.saeule.visible = s.ziel != null; for p: Dictionary in s.leute: p.o.visible = true
	var v := Vector2(0, 3.4).rotated(-DREH); s.hin(EIN.x + v.x, EIN.y + v.y, DREH)
func tat() -> String:
	if Geo.tief: return "Hinauf" if s._p().distance_to(start) < 3.2 or gewonnen and s._p().distance_to(thron) < 5 else ""
	var v := EIN + Vector2(0, 0.6).rotated(-DREH); return "Hinab" if not s.auto and s._p().distance_to(v) < 3.6 else ""
func benutze() -> void: hinauf() if Geo.tief else hinab()
func tick(dt: float) -> void:
	if Geo.tief == null: return
	var P: Vector2 = s._p(); var k := pow(1 - fposmod(s.beat, 1), 2.0)
	for l in lampen: l.visible = Vector2(l.position.x, l.position.z).distance_to(P) < 34
	lampen[-1].light_energy = 2 + k * 6; for g in glut: if P.distance_to(g) < 2.0 and s.me.y < 0.4: s.kampf.schade(dt * 28)
	if titan.is_empty() and not gewonnen and P.distance_to(thron) < 24: _erwache()
	for r in ringe.duplicate(): # Bodenwellen: drueberspringen
		r.r += dt * 13; r.m.scale = Vector3(r.r, 1 + 0.5 * sin(r.r), r.r); var d := P.distance_to(r.p); if not r.hit and absf(d - r.r) < 0.9 and s.me.y < 0.55: r.hit = true; s.kampf.schade(24); s.me.vy = 6.0; s.me.y += 0.1; s.beben = 1
		if r.r > 26: r.m.queue_free(); ringe.erase(r)
func _erwache() -> void:
	var g: Dictionary = s.kampf.neuer(thron.x, thron.y + 8, "royal", 1100.0 + 120 * s.stufe_xp()); g.o.queue_free(); g.o = Affe.new("super"); g.o.scale = Vector3.ONE * 2.5; s.kampf.add_child(g.o); var l := OmniLight3D.new(); l.light_color = Color(1, 0.3, 0.08); l.light_energy = 3; l.omni_range = 9; l.position.y = 1.4; g.o.add_child(l)
	for c in g.o.sk.get_children(): if c is BoneAttachment3D: c.queue_free() # eigener Kopfschmuck: Basalthoerner mit Glut
	var ho := BoneAttachment3D.new(); ho.bone_name = "head"; g.o.sk.add_child(ho); var q := Quader.new()
	for i in 9: var u := (i - 4) * 0.36; var hh := 0.34 + 0.2 * float(i % 2); var a := Vector3(sin(u) * 0.27, 0.26 + cos(u) * 0.13, -0.05); q.rohr(a, a + Vector3(sin(u) * hh, cos(u) * hh, -0.08), 0.085, 0.01, "2a2628", 0.8, 6); q.kiste(Vector3.ONE * 0.05, a + Vector3(sin(u), cos(u), 0) * 0.05 + Vector3(0, 0, 0.07), "ff5010", 0.4, 5)
	ho.add_child(q.bau(200))
	g.art = "boss"; g.gr = 2.9; g.t = 2.0; g.tat = ""; g.phase = 0; g.wach = true; g.tot = _sieg
	titan = g; s.ui.gross_text("BASSTITAN", "Spring über die Bodenwellen"); s.ton.fx("drop"); s.beben = 1
func _sieg() -> void:
	gewonnen = true; titan = {}; for g: Dictionary in s.kampf.gegner.duplicate(): if g.hp > 0: s.kampf.verletze(g, 9999, s.kampf._pos(g))
	s.kampf.kiste(thron.x + 3, thron.y); s.kampf.kiste(thron.x - 3, thron.y); s.erfahrung(200); s.ui.gross_text("BESIEGT", "Der Drop gehört wieder euch"); s.aufgabe.boss_tot()
func _welle(p: Vector2) -> void:
	var m := TorusMesh.new(); m.inner_radius = 0.93; m.outer_radius = 1.0; m.rings = 48; m.ring_segments = 8; var o := Bau.effekt(m, "kraft", Color("#ff5010")); o.position = Vector3(p.x, TIEFE + 0.25, p.y); add_child(o); ringe.append({m = o, r = 1.0, p = p, hit = false}); s.beben = maxf(s.beben, 0.8); s.ton.fx("smash")
func boss(g: Dictionary, dt: float) -> void: # Basstitan: Schlag mit Bodenwelle, Glutwurf, ruft bei halber Kraft Helfer
	var P: Vector2 = s._p(); var d := P - Vector2(g.x, g.z); var l := d.length(); var w := atan2(d.x, d.y); g.t -= dt; g.zuck -= dt; g.a = lerp_angle(g.a, w, minf(1, dt * 3)); var o: Affe = g.o; var v := 0.0; var wut: bool = g.hp < g.max * 0.5
	if g.tat == "":
		v = 3.4 if l > 5 else 0.0; if wut: v *= 1.35
		if g.t <= 0: g.tat = "schlag" if l < 11 or randf() < 0.35 else "wurf"; g.t = 0.85 if g.tat == "schlag" else 0.7
		if wut and g.phase == 0: g.phase = 1; s.ui.toast("Der Basstitan ruft Helfer"); for i in 4: var h: Dictionary = s.kampf.neuer(thron.x + (i - 1.5) * 5, thron.y - 14, "block", 50); h.wach = true
	elif g.t <= 0:
		if g.tat == "schlag":
			_welle(Vector2(g.x, g.z))
			if l < 5.5:
				s.kampf.schade(22)
		else:
			for i in (5 if wut else 3): var a := Vector3(g.x, TIEFE + 4.6, g.z) + Vector3(sin(g.a), 0, cos(g.a)) * 1.6; var z := Vector3(P.x + (i - 1) * 3.2 * float(i > 0), TIEFE + 0.6, P.y + (i % 2) * 2.4) - a; s.kampf.wirf("glut", a, z / 0.95 + Vector3(0, 9 * 0.95 / 2, 0), 60, true)
		g.tat = ""; g.t = randf_range(1.0, 1.8) * (0.7 if wut else 1.0)
	if v > 0: var p := schiebe(g.x + sin(g.a) * v * dt, g.z + cos(g.a) * v * dt, 1.6); g.x = p.x; g.z = p.y
	g.ph += dt * v * 0.9; o.run(g.ph, minf(1, v / 4))
	if g.tat == "schlag": var k := 1 - clampf(g.t / 0.85, 0, 1); o.arms(-2.9 * minf(1, k * 1.6), 0.2, -2.9 * minf(1, k * 1.6), 0.2); o.sk.position.y = sin(minf(1, k) * PI) * 0.5
	elif g.tat == "wurf": o.arms(-2.6, 0.3, -2.6, 0.3)
	o.position = Vector3(g.x, TIEFE, g.z); o.rotation = Vector3(-0.08 if g.zuck > 0 else 0.0, g.a, 0)
