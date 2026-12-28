class_name Cyber extends Node3D
# Scanner und Hacken: eine Welle laeuft ueber den Boden und zeigt Gegner, Beute und Verstecke durch Waende; waehrend des Scans lassen sich Autos, Crew und Streifen stoeren
const WEIT := 150.0; const DAUER := 9.0
var s: Node; var an := 0.0; var akku := 3.0; var radius := 0.0; var mitte := Vector2.ZERO; var ziel := {}; var bild := []; var taub: Array[Dictionary] = []
func _init(spiel: Node) -> void: s = spiel
func voll() -> float: return 3.0
func taste() -> void:
	if s.kaefig.an or Geo.tief == s.laden: return
	if an > 0 and ziel.size(): _hacke(); return
	if an > 0: return
	an = DAUER; radius = 0; mitte = s._p(); s.ton.fx("hack")
func name_() -> String: return "Hack" if an > 0 and ziel.size() else "Scan"
func _hacke() -> void:
	if akku < 1: s.ui.toast("Akku leer, lädt gleich wieder"); return
	akku -= 1; s.ton.fx("hack", 2, 1.4); var z := ziel; ziel = {}; s.splitter.los(z.p, 16, 5, [Color("#20e0ff"), Color("#ff30b0")])
	match z.art:
		"auto":
			var c: Auto = z.o; if s.polizei.has(c): s.polizei.erase(c); s.alarm = maxf(0, s.alarm - 1.0); s.ui.plus("Streife lahmgelegt, Alarm sinkt"); s.kampf._explosion(c); s.autos.append(c); c.keep = false
			else: s.ui.plus("Auto überladen"); s.kampf._explosion(c); s.kampf.knall(c.position + Vector3(0, 0.8, 0), 7, 95, false, Color("#20e0ff"))
		"crew": # Waffe klemmt, der Kurzschluss springt auf die Nachbarn ueber
			var n := 0; for g in s.kampf.gegner.duplicate(): if Vector2(g.x, g.z).distance_to(Vector2(z.g.x, z.g.z)) < 11: g.taub = 5.0; taub.append({g = g, t = 5.0}); n += 1; s.kampf.verletze(g, 34 * s.kampf.staerke(), s.kampf._pos(g) + Vector3(0, 1.4, 0))
			s.ui.plus("Kurzschluss: %d getroffen" % n)
func tick(dt: float) -> void:
	akku = minf(voll(), akku + dt / (12.0 - 1.4 * s.beute.talent.akku)); an = maxf(0, an - dt); bild.clear(); ziel = {}
	for q in taub.duplicate(): q.t -= dt; if q.t <= 0 or not s.kampf.gegner.has(q.g): taub.erase(q); continue
	for q in taub: if randf() < dt * 8: s.splitter.los(s.kampf._pos(q.g) + Vector3(0, 1.4, 0), 1, 3, [Color("#20e0ff")])
	radius = minf(WEIT, radius + dt * 85); RenderingServer.global_shader_parameter_set("scan", Vector4(mitte.x, mitte.y, radius, smoothstep(0.0, 1.2, an) if Geo.tief == null else 0.0))
	if an <= 0 or s.ui.menu: return
	for g in s.kampf.opfer(): _zeig(s.kampf._pos(g) + Vector3(0, 1.0 * g.get("gr", 1.0), 0), g.get("n", "%d" % ceili(g.hp)), Color("#ff3a4a"), 1.0)
	if Geo.tief == null:
		var w: Welt = s.welt
		for q in w.platten: if not w.gefunden.has(str(q.i)): _zeig(q.m.position, "Goldplatte", Color("#ffc22a"), 0.7)
		for a in w.adern: if a.weg <= 0: _zeig(a.o.position + Vector3(0, 0.8, 0), Welt.ERZ[a.a][0], Color("#" + Welt.ERZ[a.a][1]), 0.6)
		for id: String in Welt.SCHREINE: if not w.geloest.has(id): _zeig(w.schrein[id].o.position + Vector3(0, 2, 0), Welt.SCHREINE[id].n, Color("#c080ff"), 1.0)
		for l in s.beute.liegt: _zeig(l.o.position + Vector3(0, 0.8, 0), l.i.n, Color(Beute.GRAD[l.i.g][1]), 0.8)
	for k in s.kampf.kisten: _zeig(k.o.position + Vector3(0, 0.5, 0), "Kiste", Bau.GELB, 0.8)
	_suche()
func _zeig(p: Vector3, t: String, c: Color, g: float) -> void: var d: float = p.distance_to(s._p3_abs()); if d < radius and d < WEIT: bild.append([p, t, c, g, d])
func _suche() -> void: # was naeher an der Bildmitte liegt, ist das Ziel zum Hacken
	if s.auto and s.auto.fly: return
	var c: Camera3D = s.cam; var o := c.global_position; var d := -c.global_basis.z; var best := 0.3
	for a: Auto in s.alle():
		if a == s.auto or a.k > 0: continue
		var r := a.position + Vector3(0, 0.8, 0) - o; var l := r.length(); if l > 45: continue
		var w := r.normalized().angle_to(d); if w < best: best = w; ziel = {art = "auto", o = a, p = a.position + Vector3(0, 0.8, 0), n = "Streife abschalten" if s.polizei.has(a) else "Auto überladen"}
	for g in s.kampf.gegner:
		if g.hp <= 0 or g.art == "boss": continue
		var p: Vector3 = s.kampf._pos(g) + Vector3(0, 1.1, 0); var r := p - o; if r.length() > 50: continue
		var w := r.normalized().angle_to(d) * 0.7; if w < best: best = w; ziel = {art = "crew", g = g, p = p, n = "Kurzschluss"}
