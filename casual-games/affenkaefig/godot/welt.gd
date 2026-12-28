class_name Welt extends Node3D
# Abenteuer in der offenen Welt: Weltbosse mit Warnkreisen, Klangschreine mit Tonraetsel, versteckte Goldplatten, Erzadern zum Abbauen, Sprungpilze und das Himmelsduell
const BOSSE := {
	"koloss": {n = "Basaltkoloss", ort = Vector2(-500, 100), gr = 3.6, hp = 1500.0, farbe = "ff5010", seed_ = 3, zahl = 3},
	"waechter": {n = "Kristallwächter", ort = Vector2(-1772, -1820), gr = 2.9, hp = 1100.0, farbe = "40d8ff", seed_ = 11, zahl = 3}}
const SCHREINE := {
	"trommel": {n = "Schrein der Trommel", ort = Vector2(-1567, -640), laenge = 4}, "wind": {n = "Schrein des Windes", ort = Vector2(-2309, -1192), laenge = 5},
	"weite": {n = "Schrein der Weite", ort = Vector2(-646, -309), laenge = 5}, "tiefe": {n = "Schrein der Tiefe", ort = Vector2(-1850, -1563), laenge = 6}}
const TON := [1.0, 1.189, 1.498, 1.782]; const BUNT := ["ff3a30", "ffc020", "40e070", "3aa0ff"]
const ERZ := {"eisen": ["Basalteisen", "b08a6a", 2], "kristall": ["Laacher Kristall", "40d8ff", 2], "gold": ["Affengold", "ffc020", 1]}
const PLATTEN := 30
var s: Node; var boss := {}; var tot := {}; var zonen: Array[Dictionary] = []; var schrein := {}; var geloest := {}; var platten: Array[Dictionary] = []; var gefunden := {}; var adern: Array[Dictionary] = []; var pilze: Array[Dictionary] = []; var spiel := {}; var rivale := {}; var kreis: Mesh; var steine: Array[Dictionary] = []; var hp_ := 0.0; var weg_t := 0.0
func _init(g: Node) -> void:
	s = g; gefunden = s.stand.get_value("s", "platten", {}); geloest = s.stand.get_value("s", "schreine", {}); var p := PlaneMesh.new(); p.size = Vector2(2, 2); p.subdivide_width = 14; p.subdivide_depth = 14; p.custom_aabb = AABB(Vector3(-1, -20, -1), Vector3(2, 40, 2)); kreis = p
	for id: String in SCHREINE: _schrein(id)
	var Z := RandomNumberGenerator.new(); Z.seed = 1127; var da: Array[Vector2] = []; var scheibe := _platte(); var knollen := _pilz()
	for i in PLATTEN: # jede dritte schwebt hoch ueber dem Boden
		var o := _stelle(Z, da, 130, i); var y := 1.3 if i % 3 else Z.randf_range(8, 17); var m := MeshInstance3D.new(); m.mesh = scheibe; m.material_override = _gold(); m.position = Vector3(o.x, Geo.ground(o.x, o.y) + y, o.y); m.visibility_range_end = 260; m.visible = not gefunden.has(str(i)); add_child(m); platten.append({m = m, i = i})
	da.clear(); var formen := {}; for a: String in ERZ: formen[a] = _ader(a, Z)
	for i in 44: var a: String = ["eisen", "kristall", "eisen", "gold", "eisen", "kristall"][i % 6]; var o := _stelle(Z, da, 70, i); var n: Node3D = MeshInstance3D.new(); n.mesh = formen[a]; n.material_override = Quader.mat; n.position = Vector3(o.x, Geo.ground(o.x, o.y), o.y); n.rotation.y = Z.randf() * TAU; n.visibility_range_end = 180; add_child(n); adern.append({o = n, a = a, hp = 3, p = o, weg = 0.0})
	da.clear(); for i in 22: _setz_pilz(_stelle(Z, da, 150, i), knollen)
	for o: Vector2 in [Vector2(-30, 40), Vector2(44, 58), Vector2(150, 84), Vector2(-2120, -1010), Vector2(-1440, -690)]: var v: Vector3 = s.stosse(o.x, o.y, 1.6); _setz_pilz(Vector2(v.x, v.y), knollen)
func merke() -> void: s.stand.set_value("s", "platten", gefunden); s.stand.set_value("s", "schreine", geloest)
func _stelle(Z: RandomNumberGenerator, da: Array[Vector2], ab: float, i: int) -> Vector2: # freier Ort abseits der Fahrbahn, mit Abstand zu den anderen
	var R: Rect2 = [Rect2(-2700, -1900, 1500, 1500), Rect2(-600, -500, 900, 950), Rect2(-2200, -1300, 1000, 800)][i % 3]; var q := Vector2.ZERO
	for n in 60:
		q = Geo.P[Geo.near(Z.randf_range(R.position.x, R.end.x), Z.randf_range(R.position.y, R.end.y))] + Vector2.from_angle(Z.randf() * TAU) * Z.randf_range(5, 15)
		if Geo.solid(q.x, q.y, 0.3) or Geo.water(q.x, q.y) or Geo.road(q.x, q.y) or da.any(func(o: Vector2) -> bool: return o.distance_to(q) < ab): continue
		if s.stosse(q.x, q.y, 1.2).z < 0.01: break
	da.append(q); return q
static var gold_: StandardMaterial3D
static func _gold() -> StandardMaterial3D:
	if not gold_: gold_ = StandardMaterial3D.new(); gold_.albedo_color = Color("#ffc22a"); gold_.metallic = 0.85; gold_.roughness = 0.22; gold_.emission_enabled = true; gold_.emission = Color("#ff9a10"); gold_.emission_energy_multiplier = 0.55
	return gold_
func _platte() -> Mesh:
	var q := Quader.new(); for r: Array in [[0.55, 0.03], [0.4, 0.036], [0.2, 0.045]]: q.rohr(Vector3(0, 0, -r[1]), Vector3(0, 0, r[1]), r[0], r[0], "ffc22a", 0.25, 28)
	return q.netz()
func _ader(a: String, Z: RandomNumberGenerator) -> Mesh: # Wuerfelhaufen, Erz steckt als leuchtende Bloecke darin
	var q := Quader.new(); var g := 0.5
	for i in 75:
		var x := i % 5 - 2; var z := i / 5 % 5 - 2; var y := i / 25; if absf(x) + absf(z) + y * 1.4 > 3.1 + Z.randf_range(-0.6, 0.5): continue
		var e := Z.randf() < 0.34; q.kiste(Vector3.ONE * g, Vector3(x * g, y * g + g / 2, z * g), ERZ[a][1] if e else ["5a5654", "4a4644", "68625e"][Z.randi() % 3], 0.35 if e else 0.95, (0.9 if a != "eisen" else 0.12) if e else 0.0, 0 if e else 2)
	if not Quader.mat: q.bau(1).free()
	return q.netz()
func _pilz() -> Mesh:
	var q := Quader.new(); q.rohr(Vector3.ZERO, Vector3(0, 0.75, 0), 0.42, 0.34, "efe2c8", 0.7, 14); var v := Vector3(0, 0.7, 0)
	for r: Array in [[1.35, 0.0, 1.42, 0.12], [1.42, 0.12, 1.2, 0.42], [1.2, 0.42, 0.72, 0.68], [0.72, 0.68, 0.05, 0.78]]: q.rohr(v + Vector3(0, r[1], 0), v + Vector3(0, r[3], 0), r[0], r[2], "e0262c", 0.35, 22, 0.12, false)
	q.rohr(v + Vector3(0, 0.02, 0), v + Vector3(0, 0.03, 0), 1.35, 1.35, "f6d8b0", 0.8, 22)
	for i in 7: var w := i * TAU / 7; q.kiste(Vector3(0.34, 0.1, 0.34), v + Vector3(sin(w) * 0.98, 0.52, cos(w) * 0.98), "fff4d8", 0.4, -1.4, 0, Basis.from_euler(Vector3(cos(w) * 0.65, 0, -sin(w) * 0.65)))
	return q.netz()
func _setz_pilz(o: Vector2, m: Mesh) -> void: var n := MeshInstance3D.new(); n.mesh = m; n.material_override = Quader.mat; n.position = Vector3(o.x, Geo.ground(o.x, o.y), o.y); n.visibility_range_end = 320; add_child(n); pilze.append({o = n, p = o, t = 0.0})
func stelle_pilz() -> bool: # aus der Werkstatt, vor die eigenen Fuesse
	if s.beute.pilze <= 0 or s.auto or Geo.tief: return false
	var a: float = s.blick.x; var v: Vector3 = s.stosse(s.me.x + sin(a) * 3, s.me.z + cos(a) * 3, 1.5); s.beute.pilze -= 1; _setz_pilz(Vector2(v.x, v.y), pilze[0].o.mesh); s.ton.fx("build"); return true
# --- Klangschreine
func _schrein(id: String) -> void:
	var o: Vector2 = SCHREINE[id].ort; var g := Node3D.new(); var y0 := Geo.ground(o.x, o.y); g.position = Vector3(o.x, y0, o.y); add_child(g); var hx := Vector3(12, Geo.ground(o.x + 6, o.y) - Geo.ground(o.x - 6, o.y), 0); var hz := Vector3(0, Geo.ground(o.x, o.y + 6) - Geo.ground(o.x, o.y - 6), 12); g.basis = Basis(Quaternion(Vector3.UP, hz.cross(hx).normalized())); var q := Quader.new(); var S := {o = g, p = o, steine = [], id = id}
	q.rohr(Vector3(0, -1.2, 0), Vector3(0, 0.16, 0), 7.4, 7.2, "5a5654", 0.9, 28); q.rohr(Vector3(0, 0.16, 0), Vector3(0, 0.18, 0), 3.1, 3.1, "8a8074", 0.8, 28); q.rohr(Vector3(0, 0.1, 0), Vector3(0, 0.7, 0), 1.1, 0.95, "3a3638", 0.8, 8); q.rohr(Vector3(0, 0.7, 0), Vector3(0, 0.78, 0), 1.2, 1.2, "ffb80a", 0.3, 8)
	for i in 12: var w := i * TAU / 12 + 0.13; q.kiste(Vector3(0.7, 0.5 + 0.5 * absf(sin(i * 2.3)), 0.5), Vector3(sin(w) * 6.9, 0.3, cos(w) * 6.9), ["4a4644", "5a5654", "3b3739"][i % 3], 0.9, 0, 8, Basis(Vector3.UP, w))
	g.add_child(q.bau(260)); var herz := MeshInstance3D.new(); herz.mesh = _platte(); herz.material_override = _gold(); herz.position.y = 1.7; g.add_child(herz); S.herz = herz
	for i in 4:
		var w := i * TAU / 4 + PI / 4; var p := Vector3(sin(w) * 4.9, 0.1, cos(w) * 4.9); var k := Quader.new(); k.kiste(Vector3(1.0, 2.5, 0.7), Vector3(0, 1.25, 0), "3b3739", 0.85, 0, 8); k.kiste(Vector3(0.72, 0.5, 0.52), Vector3(0, 2.62, 0), "4a4644", 0.9, 0, 8, Basis(Vector3.UP, 0.3)); var n := k.bau(200); n.position = p; n.rotation.y = w + PI; g.add_child(n)
		var r := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.62, 1.3, 0.06); r.mesh = b; var t := StandardMaterial3D.new(); t.albedo_color = Color("#" + BUNT[i]).darkened(0.35); t.emission_enabled = true; t.emission = Color("#" + BUNT[i]); t.emission_energy_multiplier = 0.25; r.material_override = t; r.position = Vector3(0, 1.45, 0.36); n.add_child(r)
		var P := o + Vector2(p.x, p.z); S.steine.append({p = P, t = t, an = 0.0}); Geo.koerper(P, 2.6, y0, [P + Vector2(0.45, 0), P + Vector2(0, 0.45), P - Vector2(0.45, 0), P - Vector2(0, 0.45)])
	Geo.koerper(o, 0.8, y0, [o + Vector2(1, 0), o + Vector2(0, 1), o - Vector2(1, 0), o - Vector2(0, 1)]); schrein[id] = S
func _nah_schrein() -> Array: # Schrein und Stein (-1: Altar, -2: nichts)
	if s.auto or s.mit or Geo.tief or s.me.y > 2: return ["", -2]
	var P: Vector2 = s._p()
	for id: String in schrein:
		var S: Dictionary = schrein[id]; if P.distance_to(S.p) > 8: continue
		if P.distance_to(S.p) < 2.5: return [id, -1]
		for i in 4: if P.distance_to(S.steine[i].p) < 2.3: return [id, i]
		return [id, -2]
	return ["", -2]
func tat() -> String:
	if s.einsatz.an: return ""
	var n := _nah_schrein(); if n[0] == "" or n[1] == -2: return ""
	if n[1] == -1: return "Zuhören" if not geloest.has(n[0]) else ""
	return "Berühren"
func benutze() -> void:
	var n := _nah_schrein(); var S: Dictionary = schrein[n[0]]
	if n[1] == -1:
		var f := []; for i in int(SCHREINE[n[0]].laenge): f.append(randi() % 4)
		spiel = {id = n[0], folge = f, i = 0, t = 0.5, dran = -1}; s.ui.gross_text(SCHREINE[n[0]].n.to_upper(), "Merk dir die Töne und berühre die Steine in dieser Reihenfolge")
		return
	_kling(S, n[1]); if spiel.get("id", "") != n[0] or spiel.dran < 0: return
	if spiel.folge[spiel.dran] == n[1]:
		spiel.dran += 1; if spiel.dran >= spiel.folge.size(): _geloest(n[0])
	else: spiel = {}; s.ton.fx("hurt"); s.ui.toast("Falscher Ton. Hör am Altar nochmal zu")
func _kling(S: Dictionary, i: int) -> void: S.steine[i].an = 1.0; s.ton.fx("note", 0.0, TON[i])
func _geloest(id: String) -> void:
	spiel = {}; geloest[id] = true; var o: Vector2 = SCHREINE[id].ort; s.ton.fx("fund"); s.kampf.leben = s.kampf.voll(); s.erfahrung(120); s.ui.gross_text("SCHREIN GELÖST", "+20 Leben für immer, und ein Stück epische Beute"); s.beute.lege(Vector3(o.x + 2.4, 0, o.y + 2.4), Beute.mach(3)); s.splitter.los(schrein[id].o.position + Vector3(0, 1.7, 0), 40, 7, [Bau.GELB, Bau.WEISS]); s.sichern()
func _schreine(dt: float, P: Vector2) -> void:
	for id: String in schrein:
		var S: Dictionary = schrein[id]; var d := P.distance_to(S.p); S.o.visible = d < 500; if d > 120: continue
		S.herz.visible = not geloest.has(id); S.herz.rotation.y += dt * 1.6; S.herz.position.y = 1.7 + sin(s.beat * 0.8) * 0.12
		for i in 4: var b: Dictionary = S.steine[i]; b.an = maxf(0, b.an - dt * 1.7); b.t.emission_energy_multiplier = (0.9 if geloest.has(id) else 0.25) + b.an * 5
	if spiel.is_empty(): return
	var S: Dictionary = schrein[spiel.id]; if P.distance_to(S.p) > 14: spiel = {}; return
	if spiel.dran < 0:
		spiel.t -= dt
		if spiel.t <= 0:
			if spiel.i < spiel.folge.size(): _kling(S, spiel.folge[spiel.i]); spiel.i += 1; spiel.t = 0.75
			else: spiel.dran = 0; s.ui.toast("Jetzt du")
func text() -> String: return "%s  ·  %s" % [SCHREINE[spiel.id].n, "Hör zu ..." if spiel.dran < 0 else "Ton %d von %d" % [spiel.dran + 1, spiel.folge.size()]] if spiel.size() else ""
# --- Sammeln und Abbauen
func _sammeln(dt: float, P: Vector3) -> void:
	for q in platten:
		if gefunden.has(str(q.i)): continue
		q.m.rotation.y += dt * 1.8; var d: float = q.m.position.distance_to(P + Vector3(0, 1.1, 0))
		if d < (3.6 if s.auto else 2.1): gefunden[str(q.i)] = true; q.m.visible = false; s.ton.fx("fund"); s.splitter.los(q.m.position, 24, 5, [Bau.GELB, Bau.WEISS]); s.bananen += 15; s.gesamt += 15; s.erfahrung(25); _platte_da()
	for a in adern:
		if a.weg > 0:
			a.weg -= dt; if a.weg <= 0: a.hp = 3; a.o.visible = true; a.o.scale = Vector3.ONE
	for q in pilze:
		q.t = maxf(0, q.t - dt); var f: float = sin(q.t * 22) * q.t * 0.6; q.o.scale = Vector3(1 + f * 0.4, 1 - f, 1 + f * 0.4)
		if not s.auto and not s.mit and q.t < 0.3 and Vector2(P.x - q.p.x, P.z - q.p.y).length() < 1.5 and s.me.y < 1.5 and s.me.vy <= 0.5: q.t = 0.8; s.me.vy = 25.0; s.me.y = maxf(s.me.y, s.stand_h + 0.3); s.schwebt = false; s.gleit = false; s.ton.fx("feder"); s.splitter.los(P, 10, 4, [Bau.ROT, Bau.WEISS])
func _platte_da() -> void:
	var n := gefunden.size(); var g := "+15 Bananen"
	if n % 6 == 0: s.beute.bonus += 1; g = "+1 Talentpunkt"
	if n >= PLATTEN: s.beute.nimm(Beute.mach(4)); g = "Alle gefunden! Legendäre Beute"
	s.ui.fund("Goldplatte %d von %d" % [n, PLATTEN], g, Bau.GELB); s.sichern()
func schlag(p: Vector3) -> bool: # Hammer auf Erz
	for a in adern:
		if a.weg > 0 or a.p.distance_to(Vector2(p.x, p.z)) > 2.9: continue
		a.hp -= 1; var c := Color("#" + ERZ[a.a][1]); a.o.scale = Vector3.ONE * (0.72 + 0.09 * a.hp); s.splitter.los(a.o.position + Vector3(0, 0.8, 0), 14, 4, [c, Color("#5a5654")]); s.ton.fx("smash"); var n: int = ERZ[a.a][2]; s.beute.erz[a.a] += n; s.ui.plus("+%d %s" % [n, ERZ[a.a][0]])
		if a.hp <= 0: a.weg = 240.0; a.o.visible = false; s.erfahrung(8)
		return true
	return false
# --- Weltbosse
func _bosse(dt: float, P: Vector2) -> void:
	if boss.size():
		if not s.kampf.gegner.has(boss): boss = {}
		elif P.distance_to(boss.heim) > 130 or s.einsatz.an: s.kampf.gegner.erase(boss); boss.o.queue_free(); boss = {}; _zonen_weg()
	for id: String in tot.keys(): tot[id] -= dt; if tot[id] <= 0: tot.erase(id)
	if boss.size() or s.einsatz.an or Geo.tief: return
	for id: String in BOSSE: if not tot.has(id) and P.distance_to(BOSSE[id].ort) < 120: _erschaffe(id)
func _erschaffe(id: String) -> void:
	var B: Dictionary = BOSSE[id]; var g: Dictionary = s.kampf.neuer(B.ort.x, B.ort.y, "royal", B.hp + 90 * (s.stufe_xp() - 1)); g.o.queue_free(); var o := Golem.new(B.farbe, B.seed_); o.scale = Vector3.ONE * B.gr; s.kampf.add_child(o); g.merge({o = o, gr = B.gr, art = "geist", geist = _golem, heim = B.ort, id = id, tat = "", u = 0.0, dauer = 1.0, t = 2.0, helfer = false, n = B.n, farbe = B.farbe, wach = false, st = 1e9, zx = 0.0, zz = 0.0, ax = 0.0, az = 0.0}, true); boss = g; g.o.position = s.kampf._pos(g); g.tot = func() -> void: _besiegt(id, g)
func _zonen_weg() -> void:
	for z in zonen: z.m.queue_free()
	zonen.clear()
func zone(p: Vector2, r: float, dauer: float, dmg: float, farbe: String) -> void: # Warnkreis: raus da, bevor er voll ist
	var m := Bau.effekt(kreis, "zone"); m.scale = Vector3(r, 1, r); m.position = Vector3(p.x, Geo.ground(p.x, p.y), p.y); var c := Color("#" + farbe); m.set_instance_shader_parameter("ton", Vector3(c.r, c.g, c.b)); add_child(m); zonen.append({m = m, p = p, r = r, t = 0.0, d = dauer, dmg = dmg, f = c})
func _zonen(dt: float) -> void:
	for z in zonen.duplicate():
		z.t += dt; z.m.set_instance_shader_parameter("fuell", clampf(z.t / z.d, 0, 1)); if z.t < z.d: continue
		zonen.erase(z); z.m.queue_free(); s.kampf.knall(z.m.position + Vector3(0, 0.8, 0), z.r * 0.9, 0, true, z.f)
		if s._p().distance_to(z.p) < z.r and s.me.y < 2.2 and not (s.auto and s.auto.y > 3): s.kampf.schade(z.dmg); if not s.auto: s.me.vy = 8.0; s.me.y += 0.1
func _golem(g: Dictionary, dt: float) -> void:
	var o: Golem = g.o; var P: Vector2 = s._p(); var d := P - Vector2(g.x, g.z); var l := d.length(); g.zuck -= dt; var v := 0.0; var wut: bool = g.hp < g.max * 0.4
	if not g.wach:
		if l < 34 and s.kampf.tot <= 0: g.wach = true; g.t = 1.6; s.ui.gross_text(g.n.to_upper(), "Raus aus den roten Kreisen"); s.ton.fx("drop"); s.beben = 1
		else: o.position = s.kampf._pos(g); o.pose(0, 0, "", 0, true, s.beat); return
	if l > 85 or s.kampf.tot > 0: # zurueck zum Schlafplatz
		weg_t += dt; if weg_t > 3: g.wach = false; g.hp = g.max; g.helfer = false; g.x = g.heim.x; g.z = g.heim.y; g.tat = ""; g.y = 0.0; weg_t = 0; _zonen_weg()
	else: weg_t = 0
	var w := atan2(d.x, d.y); g.t -= dt
	if g.tat == "":
		g.a = lerp_angle(g.a, w, minf(1, dt * 2.6)); v = (4.4 if wut else 3.2) if l > g.gr * 1.6 else 0.0
		if g.t <= 0:
			g.u = 0.0; g.tat = "stampf" if l < 11 else ["wurf", "sprung", "wurf"].pick_random(); g.dauer = {"stampf": 1.25, "wurf": 1.35, "sprung": 1.3}[g.tat] * (0.82 if wut else 1.0)
			match g.tat:
				"stampf": zone(Vector2(g.x, g.z), 11.5, g.dauer, 34, g.farbe)
				"wurf": for i in (6 if wut else 4): var q: Vector2 = P + Vector2(s.me.vx, s.me.vz) * 0.9 if i == 0 else P + Vector2.from_angle(randf() * TAU) * randf_range(4, 13); zone(q, 4.2, g.dauer + i * 0.16, 24, g.farbe)
				"sprung": var q: Vector2 = P - d / maxf(l, 0.1) * 2; g.ax = g.x; g.az = g.z; g.zx = q.x; g.zz = q.y; zone(q, 8.5, g.dauer, 38, g.farbe)
			if wut and not g.helfer: g.helfer = true; s.ui.toast(g.n + " ruft Helfer"); for i in 3: var h: Dictionary = s.kampf.neuer(g.x + sin(i * 2.1) * 9, g.z + cos(i * 2.1) * 9, "block", 45); h.wach = true
	else:
		g.u = minf(1, g.u + dt / g.dauer); if g.tat == "sprung": g.x = lerpf(g.ax, g.zx, g.u); g.z = lerpf(g.az, g.zz, g.u); g.y = sin(g.u * PI) * 11
		if g.u >= 1: g.y = 0.0; g.t = randf_range(0.7, 1.3) if wut else randf_range(1.3, 2.3); g.tat = ""; s.beben = maxf(s.beben, 0.7); s.ton.fx("smash")
	if v > 0: g.x += sin(g.a) * v * dt; g.z += cos(g.a) * v * dt; var p: Vector3 = s.stosse(g.x, g.z, 1.6); g.x = p.x; g.z = p.y; g.ph += dt * v * 0.9
	if l < g.gr * 0.75 and s.me.y < g.gr * 2 and g.y < 1 and not s.auto: s.me.x = g.x + d.x / maxf(l, 0.1) * g.gr * 0.75; s.me.z = g.z + d.y / maxf(l, 0.1) * g.gr * 0.75
	o.position = s.kampf._pos(g); o.rotation.y = g.a; o.pose(g.ph, minf(1, v / 3), g.tat, g.u, false, s.beat)
func _besiegt(id: String, g: Dictionary) -> void:
	tot[id] = 420.0; _zonen_weg(); boss = {}; var p: Vector3 = s.kampf._pos(g); s.kampf.knall(p + Vector3(0, 3, 0), 14, 0, true, Color("#" + g.farbe)); s.bananen += 120; s.gesamt += 120; s.erfahrung(220); s.beute.erz.kristall += 4; s.beute.erz.gold += 1; s.ui.gross_text("BOSS BESIEGT", "+120 Bananen und Beute"); s.ton.fx("fund")
	for i in int(BOSSE[id].zahl): s.beute.lege(p + Vector3(sin(i * 2.1) * 3, 0, cos(i * 2.1) * 3), Beute.mach(maxi(2, Beute.wuerfle(3.0)) if i else maxi(3, Beute.wuerfle(3.0))))
	s.sichern()
# --- Himmelsduell: ein fliegender Rivale
func duell() -> void:
	s.kampf.hat.kraft = true; s.kampf.nimm("kraft"); s.me.y = 22.0; s.schwebt = true; s.gleit = false; s.macht.kraft = maxf(s.macht.kraft, 60); var g: Dictionary = s.kampf.neuer(s.me.x, s.me.z + 34, "royal", 620.0 + 60 * s.stufe_xp()); g.o.queue_free(); g.o = Affe.new("storm", true); g.o.scale = Vector3.ONE * 0.95; s.kampf.add_child(g.o)
	var c := CapsuleMesh.new(); c.radius = 0.9; c.height = 2.8; c.rings = 20; c.radial_segments = 32; var a := Bau.effekt(c, "aura", Color("#c040ff")); a.position.y = 1.0; g.o.add_child(a)
	g.merge({art = "geist", geist = _rivale, y = 24.0, n = "Donner-Dieter", gr = 1.25, wach = true, t = 2.5, wt = 0.0, tat = "", u = 0.0, v = Vector3.ZERO, za = 0.0, wut = false, st = 1e9}, true); rivale = g; g.tot = func() -> void: rivale = {}; s.erfahrung(80); s.beute.lege(Vector3(s.me.x, 0, s.me.z), Beute.mach(maxi(2, Beute.wuerfle(2.5)))); s.einsatz.ende.call_deferred(true)
func _rivale(g: Dictionary, dt: float) -> void:
	var o: Affe = g.o; var P: Vector3 = s._p3_abs() + Vector3(0, 0.4, 0); var M: Vector3 = s.kampf._pos(g); var d := P - M; var l := d.length(); g.t -= dt; g.wt -= dt; g.zuck -= dt; g.u += dt; var wut: bool = g.hp < g.max * 0.45
	if wut and not g.wut: g.wut = true; s.ui.gross_text("DIETER DREHT AUF", "Jetzt wird er schnell"); s.ton.fx("laden"); s.kampf.knall(M, 6, 0, true, Color("#c040ff"))
	if g.wt <= 0: g.wt = randf_range(1.0, 2.2); g.za = [-1.0, 1.0].pick_random() * randf_range(0.5, 1.2)
	var n := d / maxf(l, 0.1); var quer := n.cross(Vector3.UP).normalized(); var soll: Vector3 = quer * 15.0 * g.za + n * (14.0 if l > 26 else -10.0 if l < 13 else 0.0) + Vector3(0, clampf(P.y + 3 + sin(g.u) * 5 - M.y, -9, 9), 0)
	match g.tat:
		"":
			if g.t <= 0 and s.kampf.tot <= 0: g.tat = "ansturm" if l < 30 and randf() < 0.4 else "salve"; g.t = 0.55 if g.tat == "ansturm" else 0.0; g.zahl = 0; if g.tat == "ansturm": s.ton.fx("laden", -4, 1.5)
		"ansturm":
			soll = Vector3.ZERO if g.t > 0 else n * (58.0 if g.wut else 46.0)
			if g.t < -0.75: g.tat = ""; g.t = randf_range(1.0, 1.8)
			elif g.t <= 0 and l < 2.6: s.kampf.schade(20); s.kampf.knall(P, 3, 0, true, Color("#c040ff")); s.me.vx += n.x * 22; s.me.vz += n.z * 22; s.me.vy += 6; g.tat = ""; g.t = randf_range(1.4, 2.4)
		"salve":
			if g.t <= 0:
				g.zahl += 1; g.t = 0.24; var zi: Vector3 = P + Vector3(s.me.vx, s.me.vy, s.me.vz) * minf(1.0, l / 34) * randf_range(0.3, 1.0) + Vector3(0, 0.6, 0) - (M + Vector3(0, 1.2, 0)); s.kampf.wirf("kraft", M + Vector3(0, 1.2, 0) + n * 1.6, zi.normalized() * 34, 48, true)
				if g.zahl >= (6 if g.wut else 3): g.tat = ""; g.t = randf_range(0.9, 1.7) if g.wut else randf_range(1.5, 2.6)
	g.v += (soll - g.v) * minf(1, dt * (9.0 if g.tat == "ansturm" else 2.4)); M += g.v * dt; g.x = M.x; g.z = M.z; g.y = clampf(M.y - Geo.ground(g.x, g.z), 3, 90); var t := clampf(g.v.length() / 34, 0, 1)
	g.a = atan2(d.x, d.z); o.reset(0.1 + t * 0.7); o.arms(-1.5 if g.tat == "salve" else 0.4 * t, 0.75 if g.tat == "salve" else 0.35, -1.5 if g.tat == "salve" else 0.4 * t, 0.75 if g.tat == "salve" else 0.35); o.elbow(0.3, 0.3); o.legs(0.15, -0.35, 0.3, 0.9); o.position = s.kampf._pos(g); o.rotation.y = g.a
func duell_ende() -> void: rivale = {}
func balken() -> Dictionary: return s.vulkan.balken() if s.vulkan.titan else rivale if rivale.size() else boss if boss.size() and boss.wach else {}
func tick(dt: float) -> void:
	visible = Geo.tief == null; if not visible: return
	var P: Vector2 = s._p(); _schreine(dt, P); _sammeln(dt, s._p3_abs()); _bosse(dt, P); _zonen(dt)
