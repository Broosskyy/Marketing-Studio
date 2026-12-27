class_name Kampf extends Node3D
# Waffen, Gegner, Leben und Schild. Eigene Spasswaffen, alles zerplatzt in Bananen
const W := {
	"faust": {n = "Tanzen", sym = "Tanz"},
	"blaster": {n = "Bananen-Blaster", sym = "Blaster", dmg = 24.0, mag = 12, takt = 0.24, lad = 1.1, streu = 0.008, reich = 90.0, auto = false, kick = 0.012, f = "ffb80a"},
	"sturm": {n = "Taktik-Sturm", sym = "Sturm", dmg = 17.0, mag = 30, takt = 0.1, lad = 1.8, streu = 0.012, reich = 140.0, auto = true, kick = 0.009, f = "5f6b4a"},
	"pumpe": {n = "Kokos-Pumpe", sym = "Pumpe", dmg = 13.0, mag = 6, takt = 0.8, lad = 2.0, streu = 0.055, reich = 32.0, auto = false, kick = 0.04, f = "7a4524", n_ = 8},
	"hammer": {n = "Abrisshammer", sym = "Hammer", dmg = 34.0, takt = 0.42, reich = 3.4, auto = true},
	"bauen": {n = "Bauen", sym = "Bauen", takt = 0.16, auto = true}}
const REIHE := ["faust", "blaster", "sturm", "pumpe", "hammer", "bauen"]
var s: Node; var hat := {"faust": true, "blaster": true, "hammer": true, "bauen": true}; var hand := "faust"; var mag := {"blaster": 12, "sturm": 30, "pumpe": 6}; var muni := 90; var stoff := 60
var leben := 100.0; var schild := 0.0; var pause := 0.0; var laden := 0.0; var sperre := 0.0; var gedrueckt := false; var neu_gedrueckt := false; var hieb := 0.0; var teil := 0; var tot := 0.0; var abschuesse := 0; var kreuz := 0.0; var treffer_t := 0.0; var gebaut := 0
var gegner: Array[Dictionary] = []; var kisten: Array[Dictionary] = []; var modell: Node3D; var spuren: Array[MeshInstance3D] = []; var spur_i := 0; var blitz := MeshInstance3D.new(); var kugel := StandardMaterial3D.new(); var balken := {}
func _init(spiel: Node) -> void:
	s = spiel; kugel.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; kugel.albedo_color = Color(4, 2.6, 0.7); var b := BoxMesh.new(); b.size = Vector3(0.05, 0.05, 1)
	for i in 14: var m := MeshInstance3D.new(); m.mesh = b; m.material_override = kugel; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.visible = false; m.set_meta("t", 0.0); spuren.append(m); add_child(m)
	var q := SphereMesh.new(); q.radius = 0.16; q.height = 0.32; q.radial_segments = 8; q.rings = 4; blitz.mesh = q; blitz.material_override = kugel; blitz.visible = false; add_child(blitz)
func bewaffnet() -> bool: return hand != "faust"
func schiesst() -> bool: return mag.has(hand)
func nimm(w: String) -> void:
	if not hat.has(w): return
	if w == "bauen" and hand == "bauen": teil = (teil + 1) % 4
	hand = w; laden = 0; sperre = 0.15; s.me.emote = -1; _modell(); s.ton.fx("tick")
	if w == "bauen": s.ui.toast(Bauen.NAMEN[Bauen.TEILE[teil]] + " · nochmal tippen wechselt")
	elif w != "faust": s.ui.toast(W[w].n)
static func _waffe(w: String) -> Node3D:
	var g := Node3D.new(); var f: String = W[w].get("f", "8a5a30")
	match w:
		"blaster": Karosse._kiste(g, Vector3(0.12, 0.16, 0.5), Vector3(0, 0, 0.1), f, 0.35); Karosse._kiste(g, Vector3(0.09, 0.26, 0.13), Vector3(0, -0.17, -0.06), "1b1b1f", 0.6); Karosse._kiste(g, Vector3(0.07, 0.07, 0.14), Vector3(0, 0.02, 0.4), "1b1b1f", 0.4)
		"sturm": Karosse._kiste(g, Vector3(0.11, 0.17, 0.62), Vector3(0, 0, 0.05), f, 0.6); Karosse._kiste(g, Vector3(0.06, 0.06, 0.5), Vector3(0, 0.03, 0.58), "17171a", 0.4); Karosse._kiste(g, Vector3(0.08, 0.34, 0.14), Vector3(0, -0.22, 0.14), "17171a", 0.5); g.get_child(-1).rotation.x = -0.25; Karosse._kiste(g, Vector3(0.09, 0.2, 0.34), Vector3(0, -0.03, -0.4), "17171a", 0.6); Karosse._kiste(g, Vector3(0.05, 0.09, 0.2), Vector3(0, 0.13, 0.06), "17171a", 0.4)
		"pumpe": Karosse._kiste(g, Vector3(0.12, 0.15, 0.5), Vector3(0, 0, -0.1), f, 0.7); Karosse._kiste(g, Vector3(0.09, 0.09, 0.7), Vector3(0, 0.04, 0.42), "2a2a2e", 0.35); Karosse._kiste(g, Vector3(0.14, 0.12, 0.24), Vector3(0, -0.04, 0.4), f, 0.7)
		"hammer": Karosse._kiste(g, Vector3(0.07, 0.07, 1.0), Vector3(0, 0, 0.3), "8a5a30", 0.8); Karosse._kiste(g, Vector3(0.2, 0.46, 0.22), Vector3(0, 0, 0.8), "c01a22", 0.35)
		"bauen": Karosse._kiste(g, Vector3(0.42, 0.03, 0.56), Vector3(0, 0, 0.3), "2f7fd0", 0.7); Karosse._kiste(g, Vector3(0.36, 0.035, 0.5), Vector3(0, 0.003, 0.3), "dbe8f4", 0.7)
	return g
func _modell() -> void:
	if modell: modell.queue_free(); modell = null
	if hand == "faust" or not s.affe: return
	modell = _waffe(hand); modell.position = Vector3(0.16, 1.42, 0.78); s.affe.add_child(modell)
func halte() -> void: # nach der Laufpose: Arme an die Waffe
	if not bewaffnet() or s.me.emote >= 0: return
	if not is_instance_valid(modell): modell = null; _modell()
	var a: Affe = s.affe; var w: float = -s.blick.y * 0.6 + 0.17
	a.r(Affe.ARMR, -1.5 - w, 0, -0.62); a.sk.set_bone_pose_rotation(Affe.FORER, Quaternion(a.AR, 0.05)); a.r(Affe.ARML, -1.25 - w, 0.5, 0.62); a.sk.set_bone_pose_rotation(Affe.FOREL, Quaternion(a.AL, 0.6))
	if hand == "hammer" and hieb > 0: var h := sin((1 - hieb / 0.42) * PI); a.r(Affe.ARMR, -2.6 + h * 2.0, 0, -0.3); modell.rotation.x = -1.1 + h * 1.9
	else: modell.rotation.x = -w - (0.35 if laden > 0 else 0.0) - kreuz * 0.12
func ziel() -> Array: # Kamerastrahl; am Handy hilft das Zielen etwas mit
	var c: Camera3D = s.cam; var o := c.global_position; var d := -c.global_basis.z; var grenze := 0.065 if s.ui.touch else 0.012; var best := 0.0; var p := Vector3.ZERO
	for g in gegner:
		if g.hp <= 0: continue
		var m: Vector3 = _pos(g) + Vector3(0, 1.15, 0); var r := m - o; var l := r.length(); var w := r.normalized().angle_to(d); if l > 95 or w > grenze + 0.55 / l or l < 3: continue
		var wert := 1 / (w + 0.01) / l; if wert > best: best = wert; p = m
	if best > 0 and s.ui.touch: d = (p - o).normalized()
	return [o, d]
static func _pos(g: Dictionary) -> Vector3: return Vector3(g.x, Geo.ground(g.x, g.z) + g.y, g.z)
func strahl(o: Vector3, d: Vector3, weit: float, von := {}) -> Dictionary: # schrittweise, trifft Gegner, Autos, Bauteile, Haeuser und Boden
	var ende := weit; var was := {}
	for g in gegner:
		if g.hp <= 0 or g == von: continue
		var m := _pos(g); var t := (m + Vector3(0, 1, 0) - o).dot(d); if t < 0 or t > ende: continue
		var p := o + d * t; var h := p.y - m.y; if h > -0.1 and h < 1.95 and Vector2(p.x - m.x, p.z - m.z).length() < 0.62: ende = t; was = {art = "gegner", g = g, kopf = h > 1.32}
	if von.is_empty():
		for c: Auto in s.alle():
			var m: Vector3 = c.position + Vector3(0, 0.8, 0); var t := (m - o).dot(d); if t > 0 and t < ende and (o + d * t).distance_to(m) < 1.25 and c != s.auto: ende = t; was = {art = "auto", c = c}
		for p: Dictionary in s.leute: var m := Vector3(p.x, Geo.ground(p.x, p.z) + 1, p.z); var t := (m - o).dot(d); if t > 0 and t < ende and (o + d * t).distance_to(m) < 0.7: ende = t; was = {art = "leute", p = p}
	var t := 0.4
	while t < ende:
		var p := o + d * t; var gr := Geo.ground(p.x, p.z)
		if p.y < gr: ende = t; was = {art = "boden"}; break
		var k: String = s.bau.treffer(p)
		if k: ende = t; was = {art = "teil", k = k}; break
		if Geo.solid(p.x, p.z, p.y - gr): ende = t; was = {art = "haus"}; break
		t += 0.3 if t < 40 else 0.8
	was.p = o + d * ende; was.t = ende; return was
func _spur(a: Vector3, b: Vector3) -> void:
	var l := a.distance_to(b)
	if l < 0.6: return
	var m := spuren[spur_i]; spur_i = (spur_i + 1) % spuren.size(); m.visible = true; m.set_meta("t", 0.06); var hoch := Vector3.UP if absf((b - a).normalized().y) < 0.98 else Vector3.RIGHT; m.look_at_from_position((a + b) / 2, b, hoch); m.scale = Vector3(1, 1, l)
func lauf() -> Vector3: var a: float = s.blick.x; return s.affe.position + Vector3(sin(a) * 1.2 - cos(a) * 0.14, 1.2, cos(a) * 1.2 + sin(a) * 0.14)
func druck(an: bool) -> void: gedrueckt = an; neu_gedrueckt = neu_gedrueckt or an
func nachladen() -> void:
	if mag.has(hand) and laden <= 0 and mag[hand] < W[hand].mag and muni > 0: laden = W[hand].lad; s.ton.fx("tick")
func _schuss() -> void:
	var w: Dictionary = W[hand]
	if mag[hand] <= 0:
		nachladen()
		if muni <= 0:
			s.ui.toast("Keine Munition")
			sperre = 0.5
			return
	else: pass
	if mag[hand] <= 0: return
	mag[hand] -= 1; sperre = w.takt; s.ton.fx("shot"); var z := ziel(); var o: Vector3 = z[0]; var vor: float = o.distance_to(s.affe.position + Vector3(0, 1.2, 0)); blitz.visible = true; blitz.position = lauf(); blitz.set_meta("t", 0.045); var getroffen := false
	for i: int in w.get("n_", 1):
		var st: float = w.streu * (1 + kreuz * 2.2); var d: Vector3 = (z[1] as Vector3).rotated(Vector3.UP, randfn(0, st)).rotated(s.cam.global_basis.x, randfn(0, st)); var h := strahl(o + d * vor * 0.9, d, w.reich); _spur(lauf(), h.p); getroffen = _wirkung(h, w.dmg) or getroffen
	kreuz = minf(1, kreuz + 0.25); s.blick.y -= w.kick; s.blick.x += randf_range(-1, 1) * w.kick * 0.5; s.beben = maxf(s.beben, 0.12)
	if getroffen: treffer_t = 0.16
func _wirkung(h: Dictionary, dmg: float) -> bool:
	match h.get("art", ""):
		"gegner": verletze(h.g, dmg * (2.0 if h.kopf else 1.0), h.p); return true
		"auto":
			var c: Auto = h.c; c.set_meta("hp", c.get_meta("hp", 160.0) - dmg); s.splitter.los(h.p, 2, 2, [Color("#c8ccd2")]); if s.verkehr.has(c) or s.polizei.has(c): s.melde(0.08)
			if c.get_meta("hp") <= 0: _explosion(c); return true
			return true
		"leute":
			var p: Dictionary = h.p_ if h.has("p_") else {}
			for q: Dictionary in s.leute: if Vector2(q.x - h.p.x, q.z - h.p.z).length() < 1.2: p = q
			if p.is_empty(): return false
			p.fly = 2.0; p.vy = 6.0; s.splitter.los(h.p, 10, 4, [Bau.GELB, Bau.WEISS]); s.melde(0.5); return true
		"teil": if s.bau.schaden(h.k, dmg): s.splitter.los(h.p, 12, 4, [Color("#8a5a30")]); s.ton.fx("smash")
		"boden", "haus": s.splitter.los(h.p, 2, 1.6, [Color("#8f8b84"), Color("#5a5148")])
	return false
func _explosion(c: Auto) -> void:
	var p := c.position; s.splitter.los(p + Vector3(0, 0.6, 0), 40, 9, [Color("#1d1a20"), Bau.GELB, Bau.ROT, Color("#ff7a18")]); s.ton.fx("smash"); s.beben = 1.0; c.set_meta("hp", 160.0); c.k = 2.6; c.kx = randf_range(-6, 6); c.kz = randf_range(-6, 6); c.ks = 5
	for g in gegner.duplicate(): if _pos(g).distance_to(p) < 6: verletze(g, 90, p)
	if s._p3_abs().distance_to(p) < 5: schade(45)
func verletze(g: Dictionary, n: float, p: Vector3) -> void:
	if g.hp <= 0: return
	g.hp -= n; g.wach = true; g.zuck = 0.12; s.splitter.los(p, 4, 2.5, [Bau.GELB, Bau.WEISS]); s.ui.zahl(p, roundi(n))
	if g.hp > 0: return
	abschuesse += 1; s.splitter.los(_pos(g) + Vector3(0, 0.8, 0), 26, 6, [Bau.GELB, Bau.GELB, Bau.ROT, Bau.WEISS]); s.ton.fx("super"); muni = mini(300, muni + 8); s.bananen += 3; s.gesamt += 3; g.o.queue_free(); gegner.erase(g)
	if g.get("tot"): g.tot.call()
func neuer(x: float, z: float, art := "taktik", hp := 70.0) -> Dictionary: # art: taktik schiesst, block laeuft an und schlaegt
	var look: String = {"taktik": ["tactic", "cyber", "storm"].pick_random(), "block": "block" if Bau.D.looks.has("block") else Bau.D.looks.keys()[7], "royal": Bau.D.looks.keys().pick_random()}[art]; var o := Affe.new(look); o.scale = Vector3.ONE * 0.82; add_child(o)
	if art != "block": var w := _waffe("sturm"); w.position = Vector3(0.16, 1.42, 0.78); o.add_child(w)
	var g := {o = o, x = x, z = z, y = 0.0, a = randf() * TAU, hp = hp, max = hp, art = art, ph = 0.0, wach = false, zuck = 0.0, t = randf_range(0.5, 1.8), seite = 1.0, wt = 0.0, sicht = false, st = randf()}; gegner.append(g); return g
func raeume() -> void:
	for g in gegner: g.o.queue_free()
	gegner.clear()
	for k in kisten: k.o.queue_free()
	kisten.clear()
func kiste(x: float, z: float) -> void:
	var g := Node3D.new(); Karosse._kiste(g, Vector3(1.1, 0.62, 0.7), Vector3(0, 0.31, 0), "3a4a5c", 0.4); Karosse._kiste(g, Vector3(1.16, 0.2, 0.76), Vector3(0, 0.7, 0), "e8a400", 0.3, 0.7); Karosse._kiste(g, Vector3(0.18, 0.22, 0.06), Vector3(0, 0.55, 0.38), "fff0d0", 0.3, 3.0); var l := Bau.strahl(Bau.GELB); l.scale = Vector3(0.5, 0.35, 0.5); g.add_child(l); g.position = Vector3(x, Geo.ground(x, z), z); g.rotation.y = randf() * TAU; add_child(g); kisten.append({o = g, x = x, z = z})
func oeffne(k: Dictionary) -> void:
	k.o.queue_free(); kisten.erase(k); s.ton.fx("coin"); s.splitter.los(Vector3(k.x, Geo.ground(k.x, k.z) + 0.7, k.z), 14, 4, [Bau.GELB, Bau.WEISS]); muni = mini(300, muni + 45); stoff = mini(999, stoff + 40); var fehlt := []
	for w: String in ["sturm", "pumpe"]: if not hat.has(w): fehlt.append(w)
	if fehlt.size(): var w: String = fehlt.pick_random(); hat[w] = true; nimm(w); s.ui.toast("%s gefunden" % W[w].n)
	else: schild = minf(100, schild + 50); s.ui.toast("Schild +50, Munition und Material")
func schade(n: float) -> void:
	if tot > 0 or n <= 0: return
	pause = 0; var a := minf(schild, n); schild -= a; leben -= n - a; s.ui.rot = minf(1, s.ui.rot + 0.12 + n * 0.012)
	if n >= 8: s.ton.fx("hurt")
	if leben <= 0: leben = 0; tot = 2.6; s.gestorben()
func _hieb() -> void:
	sperre = W.hammer.takt; hieb = 0.42; var z := ziel(); var fuss: Vector3 = s._p3_abs(); var voll := false
	for g in gegner.duplicate(): var d := _pos(g) - fuss; if d.length() < 3.4 and absf(angle_difference(s.blick.x, atan2(d.x, d.z))) < 0.9: verletze(g, W.hammer.dmg, _pos(g) + Vector3(0, 1.1, 0)); voll = true
	var h := strahl(fuss + Vector3(0, 1.2, 0), Vector3(sin(s.blick.x), 0, cos(s.blick.x)), 3.4); var gut := 4
	match h.get("art", ""):
		"haus": gut = 12
		"auto": gut = 14; _wirkung(h, 20)
		"teil": s.bau.schaden(h.k, 60); gut = 8
	if h.get("art", "") in ["boden", ""] and s.stadt.baum_nah(fuss.x, fuss.z, 3.6): gut = 15
	stoff = mini(999, stoff + gut); s.splitter.los(h.p, 5, 2.5, [Color("#8a5a30"), Color("#8f8b84")]); s.ton.fx("smash" if voll or gut > 4 else "tick"); s.ui.plus("+%d Material" % gut)
func _baue() -> void:
	var q: Dictionary = s.bau.platz(Bauen.TEILE[teil], s._p3_abs(), s._p3_abs().y, s.blick)
	if stoff < 10: s.ui.toast("Kein Material. Mit dem Hammer sammeln"); sperre = 0.8; return
	if s.bau.setze(q): stoff -= 10; gebaut += 1; s.ton.fx("build"); sperre = W.bauen.takt
	else: sperre = 0.06
func tick(dt: float) -> void:
	for m in spuren: if m.visible: m.set_meta("t", m.get_meta("t") - dt); m.visible = m.get_meta("t") > 0
	if blitz.visible: blitz.set_meta("t", blitz.get_meta("t") - dt); blitz.visible = blitz.get_meta("t") > 0
	sperre -= dt; hieb = maxf(0, hieb - dt); kreuz = maxf(0, kreuz - dt * 2.4); treffer_t -= dt; pause += dt
	if tot > 0:
		tot -= dt
		if tot <= 0: leben = 100; schild = 0; s.neustart()
	elif pause > 6 and leben < 100: leben = minf(100, leben + dt * 12)
	if laden > 0:
		laden -= dt
		if laden <= 0: var n: int = mini(W[hand].mag - mag[hand], muni); mag[hand] += n; muni -= n
	var frei: bool = s.spielt and not s.auto and tot <= 0 and not s.ui.menu and not s.ui.gross
	if frei and sperre <= 0 and laden <= 0 and hand != "faust" and (neu_gedrueckt or gedrueckt and W[hand].auto):
		if hand == "hammer": _hieb()
		elif hand == "bauen": _baue()
		else: _schuss()
	neu_gedrueckt = false; s.bau.zeige(s.bau.platz(Bauen.TEILE[teil], s._p3_abs(), s._p3_abs().y, s.blick) if frei and hand == "bauen" else null)
	for g in gegner.duplicate(): _gegner(g, dt)
	for k in kisten.duplicate(): if frei and Vector2(k.x - s.me.x, k.z - s.me.z).length() < 2.0 and s.me.y < 2: oeffne(k)
func _gegner(g: Dictionary, dt: float) -> void:
	var P: Vector3 = s._p3_abs(); var m := _pos(g); var d := Vector2(P.x - g.x, P.z - g.z); var l := d.length(); g.o.visible = l < 260
	if l > 320: return
	g.t -= dt; g.wt -= dt; g.st -= dt; g.zuck -= dt; var w := atan2(d.x, d.y); var lebt := tot <= 0
	if g.st <= 0: # Sicht nur ein paar Mal je Sekunde pruefen
		g.st = randf_range(0.25, 0.45); var o := m + Vector3(0, 1.4, 0); var r := P + Vector3(0, 1.1, 0) - o; var h := strahl(o, r.normalized(), r.length() - 0.5, g) if r.length() < 75 else {art = "weit"}; g.sicht = lebt and not h.has("art")
		if g.sicht and l < 48: g.wach = true
	if g.wt <= 0: g.wt = randf_range(0.8, 2.2); g.seite = [-1.0, 1.0, 0.0].pick_random()
	var v := 0.0; var lauf_a: float = g.a
	if g.wach and lebt:
		if g.art == "block": lauf_a = w; v = 5.6 if l > 1.5 else 0.0
		elif l > 24 or not g.sicht: lauf_a = w + g.seite * 0.35; v = 4.6
		elif l < 8: lauf_a = w + PI; v = 3.6
		else: lauf_a = w + PI / 2 * g.seite; v = 3.0 * absf(g.seite)
		g.a = lerp_angle(g.a, w, minf(1, dt * 8))
	elif g.has("um"): var z := Vector2(g.um.x - g.x, g.um.y - g.z); if z.length() < 3 or g.wt == 0: g.um = g.heim + Vector2(randf_range(-14, 14), randf_range(-14, 14)); lauf_a = atan2(z.x, z.y); v = 1.6; g.a = lerp_angle(g.a, lauf_a, minf(1, dt * 4))
	var vx := g.x as float; var vz := g.z as float
	if v > 0:
		g.x += sin(lauf_a) * v * dt; g.z += cos(lauf_a) * v * dt; var p: Vector3 = s.stosse(g.x, g.z, 0.5, 0.0); p = s.bau.stosse(p, 0.5, m.y); g.x = p.x; g.z = p.y
		if p.z > 0.01:
			g.seite = -g.seite if g.seite else 1.0
			if g.art == "block" and g.t <= 0: var k: String = s.bau.treffer(m + Vector3(sin(w) * 1.0, 1.2, cos(w) * 1.0)); if k: g.t = 0.8; s.ton.fx("tick"); if s.bau.schaden(k, 38): s.ton.fx("smash")
		if Geo.water(g.x, g.z): g.x = vx; g.z = vz
	g.ph += dt * v * 1.9
	if g.art == "block":
		g.o.run(g.ph, minf(1, v / 5)); g.o.arms(-1.5, 0.2, -1.5, 0.2)
		if l < 1.9 and absf(P.y - m.y) < 1.6 and g.t <= 0 and lebt: g.t = 0.9; schade(11)
	else:
		g.o.aim(g.ph, minf(1, v / 5)) if g.wach else g.o.run(g.ph, minf(1, v / 5))
		if g.sicht and g.t <= 0 and g.wach and l < 60:
			g.salve = g.get("salve", 0) + 1; g.t = 0.16 if g.salve % 4 else randf_range(1.1, 2.2); var o := m + Vector3(sin(g.a) * 0.9, 1.2, cos(g.a) * 0.9); var gut := randf() < clampf(0.5 - l * 0.007 - Vector2(s.me.vx, s.me.vz).length() * 0.022, 0.07, 0.5); _spur(o, P + Vector3(0, 1.1, 0) if gut else P + Vector3(randf_range(-1.5, 1.5), randf_range(0.2, 2.6), randf_range(-1.5, 1.5)))
			if l < 60 and g.salve % 2: s.ton.fx("shot")
			if gut: schade(5.0 if not s.auto else 2.0)
	g.o.position = _pos(g); g.o.rotation = Vector3(-0.25 if g.zuck > 0 else 0.0, g.a, 0)
	if s.auto and absf(s.auto.v) > 6 and s.auto.y < 1 and l < 2.2: verletze(g, absf(s.auto.v) * 9, m + Vector3(0, 1, 0))
