class_name Einwohner extends Node3D
# 100.000 Einwohner und Gaeste. Wo jemand ist und was er tut, folgt allein aus seiner Nummer und der Uhrzeit des Servers: alle Spieler sehen dasselbe, ohne dass etwas uebertragen wird.
# Jeder wohnt an einem Nest (Strassenknoten oder Stueck Wiese) und hat eine Runde aus Wegen und Taetigkeiten. Gerechnet wird nur ringsum: je Wegstueck einmal, das Gehen selbst macht der Shader.
const ZAHL := 100000; const ZELLE := 128.0; const FORMEN := ["affe", "lena", "jonas", "aylin", "emre", "zoe", "malik", "mia", "finn", "nova", "rave", "ida", "security"]; static var wenige := false # wenige: auf schwachen Geraeten nur fuenf Gestalten
const DICHTE := [0.5, 1.5, 1.5, 1.1, 1.0, 0.3, 0.0, 1.5, 1.0] # Leute je Meter und Strassenart, wird auf die Gesamtzahl umgerechnet
const WIESEN := [[Rect2(-300, -190, 520, 310), 15000], [Rect2(-980, -500, 1500, 300), 11000], [Rect2(105, 5, 130, 115), 2500], [Rect2(-700, -190, 400, 330), 3500]] # Festival, Vorfeld und Bahn, Camping, Westwiese
const SPERRE := [Rect2(25, 125, 230, 110)] # Kartbahn und Driftplatz bleiben frei
enum { BUMMELN, JOGGEN, PLAUDERN, FEIERN, ARBEITEN, SCHAUEN, SPORT, SITZEN }
const T_ := {gehen = 14, joggen = 15, stehen = 16, umsehen = 17, telefon = 18, tippen = 19, erzaehlen = 20, lachen = 21, winken = 22, trinken = 23, zeigen = 24, schuh = 25, dehnen = 26, knie = 27, hampel = 28, boxen = 29, kehren = 30, gitarre = 31, verbeugen = 32, uhr = 33, sitzen = 34, handstand = 35}
const TUN := { # welche Gruppe was tut, wenn sie stehen bleibt
	BUMMELN: [16, 17, 17, 18, 19, 19, 12, 22, 25, 23, 33, 24, 13], JOGGEN: [26, 26, 27, 16, 33], PLAUDERN: [20, 20, 20, 13, 13, 21, 21, 6, 23, 7, 24, 32], FEIERN: [0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 31, 31, 21, 23, 35], ARBEITEN: [30, 30, 30, 24, 17, 18], SCHAUEN: [12, 12, 24, 17, 19, 12], SPORT: [26, 27, 28, 28, 29, 29, 35], SITZEN: [34, 34, 34]}
var ruhe := false # fuer Tests, die freie Bahn brauchen
var s: Node; var ab := PackedInt32Array(); var ort := PackedVector2Array(); var art := PackedInt32Array() # je Nest: erste Nummer, Lage, Strassenknoten oder -1 - Wiese
var felder := {}; var aktiv := {}; var bauen: Array = []; var wer := {}; var faellig := {}; var t := 0.0; var nullt := 0.0; var bis := 0; var weit := 240.0; var nah := 60.0; var voll := 30.0; var viele := 18
var stoffe: Array[ShaderMaterial] = []; var laeufer: Array = []; var zeiger := 0; var takt := 0.0; var versatz := 0.0; var sicht := 240.0; var nr := 0
func _init(spiel: Node) -> void: s = spiel; _verteile(); stufe(s.stufe); t = Time.get_unix_time_from_system(); nullt = t; bis = int(t * 4)
func stufe(q: int) -> void:
	weit = [110.0, 210.0, 340.0][mini(q, 2)]; nah = [22.0, 40.0, 50.0][mini(q, 2)]; voll = [20.0, 32.0, 48.0][mini(q, 2)]; viele = [8, 18, 40][mini(q, 2)]; sicht = weit
	if Himmel.ultra: weit = 520.0; nah = 90.0; voll = 62.0; viele = 70; sicht = weit
	leer()
func leer() -> void:
	for k: Vector2i in aktiv.keys(): _schliesse(k)
	bauen.clear(); faellig.clear()

func _verteile() -> void: # Nester anlegen und die Nummern darauf aufteilen
	var w := PackedFloat32Array(); var summe := 0.0; var rest := ZAHL; for W: Array in WIESEN: rest -= int(W[1])
	for i in Geo.P.size():
		if not Geo.weg.has_point(i): continue
		var e := Geo.E[i]; var g := 0.0; var p := Geo.P[i]; for k in range(0, e.size(), 3): g += p.distance_to(Geo.P[e[k]]) * 0.5 * float(DICHTE[e[k + 1]])
		if _gesperrt(p): g = 0.0
		for o: Array in [["rathaus", 260.0, 1.2], ["bahnhof", 200.0, 1.0], ["dome", 160.0, 1.0], ["fest", 420.0, 1.5]]: g *= 1.0 + float(o[2]) * clampf(1.6 - p.distance_to(Geo.ort(o[0])) / float(o[1]), 0, 1)
		g = minf(g, 90); ort.append(p); art.append(i); w.append(g); summe += g
	var c := 0.0; for i in w.size(): ab.append(roundi(c)); c += w[i] / summe * rest
	for j in WIESEN.size():
		var R: Rect2 = WIESEN[j][0]; var nx := ceili(R.size.x / 22); var nz := ceili(R.size.y / 22); var l := PackedVector2Array()
		for a in nx: for b in nz: var p := R.position + Vector2((a + 0.5) * R.size.x / nx, (b + 0.5) * R.size.y / nz); if not Geo.water(p.x, p.y) and not _gesperrt(p): l.append(p)
		for k in l.size(): ort.append(l[k]); art.append(-1 - j); ab.append(rest + roundi(float(WIESEN[j][1]) * k / l.size()))
		rest += int(WIESEN[j][1])
	ab.append(ZAHL)
	for n in ort.size(): if ab[n + 1] > ab[n]: var k := Vector2i((ort[n] / ZELLE).floor()); felder.get_or_add(k, PackedInt32Array()); felder[k].append(n)
static func _gesperrt(p: Vector2) -> bool: return SPERRE.any(func(r: Rect2) -> bool: return r.has_point(p))
static func form(i: int) -> int: return 0 if i % 10 == 0 else 1 + (i * 7 + i / 10) % (4 if wenige else 12) # jeder Zehnte ist ein Affe

# Alle Gruppen eines Nests. Nur eigener Zufall, damit es bei allen gleich ausgeht.
func plane(n: int) -> Array:
	var w := RandomNumberGenerator.new(); w.seed = 7919 * n + 2027; var L := []; var i := ab[n]
	while i < ab[n + 1]:
		var z := w.randf(); var A := BUMMELN if z < 0.5 else JOGGEN if z < 0.56 else PLAUDERN if z < 0.74 else FEIERN if z < 0.84 else ARBEITEN if z < 0.87 else SCHAUEN if z < 0.93 else SPORT if z < 0.96 else SITZEN
		if art[n] < 0 and A == BUMMELN and w.randf() < 0.4: A = FEIERN
		z = w.randf(); var zahl := mini(ab[n + 1] - i, 1 if A in [JOGGEN, ARBEITEN, SPORT] else (2 if z < 0.5 else 3 if z < 0.8 else 4) if A in [PLAUDERN, FEIERN, SITZEN] else 1 if z < 0.55 else 2 if z < 0.9 else 3)
		var steht := A in [PLAUDERN, FEIERN, SPORT, SITZEN] or A == ARBEITEN and w.randf() < 0.5; var W := _weg(n, w, 1.0 if steht else w.randf_range(45, 130) * (1.6 if A == JOGGEN else 1.0)); var v := w.randf_range(2.5, 3.3) if A == JOGGEN else w.randf_range(0.95, 1.55); var ph := w.randf() * 1000.0
		for m in zahl: L.append(_mensch(i + m, m, zahl, A, W, v, ph, w)); 
		i += zahl
	return L
func _weg(n: int, w: RandomNumberGenerator, lang: float) -> PackedVector2Array:
	var W := PackedVector2Array(); var k := art[n]
	if k < 0: # Wiese: freie Punkte mit freier Sicht dazwischen
		var R: Rect2 = WIESEN[-1 - k][0]; var l := 0.0
		for versuch in 24:
			var p := ort[n] + Vector2(w.randf_range(-12, 12), w.randf_range(-12, 12)) if W.is_empty() else W[-1] + Vector2.from_angle(w.randf() * TAU) * w.randf_range(8, 30)
			if not R.has_point(p) or _gesperrt(p) or p.distance_to(ort[n]) > 60 or not _frei(W[-1] if W.size() else p, p): continue
			if W.size(): l += W[-1].distance_to(p)
			W.append(p); if l >= lang or W.size() > 8 or lang < 2: break
		if W.is_empty(): W.append(ort[n])
		return W
	var von := -1; var l := 0.0; var seite := 1.0 if w.randf() < 0.5 else -1.0; var anfang := true
	for schritt in 9:
		var e := Geo.E[k]; var m: int = e.size() / 3; var j := w.randi() % m; if e[j * 3] == von and m > 1: j = (j + 1) % m
		var q := e[j * 3]; var a := Geo.P[k]; var b := Geo.P[q]; var d := b - a; var la := d.length(); if la < 0.1: von = k; k = q; continue
		d /= la; var breit: float = Geo.BREIT[e[j * 3 + 1]]; var r := Vector2(-d.y, d.x) * seite * (breit * 0.5 + 0.9 if e[j * 3 + 1] < 5 else w.randf_range(0.2, breit * 0.4)); var f0 := w.randf() if anfang else 0.0; var f1 := minf(1, f0 + (lang - l) / la); if lang < 2: f1 = f0
		var st := maxi(1, ceili((f1 - f0) * la / 13))
		for x in range(0 if anfang else 1, st + 1):
			var p := a.lerp(b, lerpf(f0, f1, x / float(st))) + r; if Geo.solid(p.x, p.y, 0): var g := Geo.push(p.x, p.y, 0.5); p = Vector2(g.x, g.y)
			W.append(p); if lang < 2: break
		anfang = false; l += (f1 - f0) * la; if l >= lang - 0.5 or q == von or _gesperrt(b): break
		von = k; k = q
	return W
static func _frei(a: Vector2, b: Vector2) -> bool:
	var n := ceili(a.distance_to(b) / 2.0); for i in n + 1: var p := a.lerp(b, i / maxf(1, n)); if Geo.solid(p.x, p.y, 0) or Geo.water(p.x, p.y): return false
	return true
static func _h(p: Vector2) -> Vector3: return Vector3(p.x, Geo.ground(p.x, p.y), p.y)
# Die Runde eines Einzelnen: Stuecke aus Anfang, Ende, Taetigkeit, Blickrichtung
func _mensch(i: int, m: int, zahl: int, A: int, W: PackedVector2Array, v: float, ph: float, w: RandomNumberGenerator) -> Dictionary:
	var e := {i = i, f = form(i), gr = w.randf_range(0.76, 0.86), ph = ph, v = v, k = -1, slot = -1, ns = -1, zelle = null, voll = false, tot = false, t0 = 0.0, zt = PackedFloat32Array([0.0]), a = PackedVector3Array(), b = PackedVector3Array(), tu = PackedByteArray(), dr = PackedFloat32Array()}
	var tun: Array = TUN[A]; var mitte := W[0]; var kreis := 0.45 + 0.2 * zahl if zahl > 1 else 0.0; var u := TAU * m / zahl + ph
	if W.size() < 2: # bleibt am Ort: im Kreis um die Gruppe, wechselt alle paar Sekunden
		var p := mitte + Vector2(sin(u), cos(u)) * kreis; if Geo.solid(p.x, p.y, 0): p = mitte
		var q := _h(p); for j in 3 + w.randi() % 4: _tue(e, q, tun[w.randi() % tun.size()], u + PI + w.randf_range(-0.25, 0.25) if zahl > 1 else w.randf() * TAU, w.randf_range(7, 26))
		return e
	var n := W.size(); var seit := (m - (zahl - 1) * 0.5) * 0.8; var halt := {}; halt[n - 1] = true; halt[0] = true; if A != JOGGEN: for j in 1 + n / 5: halt[w.randi() % n] = true
	var P := PackedVector3Array(); for j in n: var d := (W[mini(j + 1, n - 1)] - W[maxi(j - 1, 0)]).normalized(); var p := W[j] + Vector2(-d.y, d.x) * seit; P.append(_h(W[j] if seit != 0 and Geo.solid(p.x, p.y, 0) else p))
	var dauer := PackedFloat32Array(); var zuf := RandomNumberGenerator.new(); zuf.seed = int(ph * 1e6); for j in 2 * n: dauer.append(zuf.randf_range(5, 18) * (0.6 if A == JOGGEN else 1.0)) # die Gruppe wartet aufeinander
	var gang: int = T_.joggen if A == JOGGEN else T_.gehen
	for r in 2:
		for x in n - 1:
			var j := x if r == 0 else n - 1 - x; var z := j + 1 if r == 0 else j - 1; var la := maxf(0.05, W[j].distance_to(W[z])) / v # Nebenleute brauchen gleich lang
			if halt.has(j) and (x == 0 or r == 0 or j % 2): var D := W[z] - W[j]; var blick := atan2(D.x, D.y); _tue(e, P[j], tun[w.randi() % tun.size()] if zahl == 1 or A != BUMMELN else [20, 13, 21, 12, 17, 23, 24][w.randi() % 7], blick + (PI / 2 if m % 2 == 0 else -PI / 2) if zahl > 1 else w.randf() * TAU, dauer[r * n + j])
			e.a.append(P[j]); e.b.append(P[z]); e.tu.append(gang); e.dr.append(atan2(P[z].x - P[j].x, P[z].z - P[j].z)); e.zt.append(e.zt[-1] + la)
	return e
static func _tue(e: Dictionary, p: Vector3, was: int, blick: float, dauer: float) -> void: e.a.append(p); e.b.append(p); e.tu.append(was); e.dr.append(blick); e.zt.append(e.zt[-1] + dauer)
static func stueck(e: Dictionary, zeit: float) -> int: # laufendes Stueck; t0 ist sein Beginn
	var T: float = e.zt[-1]; var u := fposmod(zeit + e.ph, T); var k: int = clampi(e.zt.bsearch(u, false) - 1, 0, e.tu.size() - 1); e.t0 = zeit - (u - e.zt[k]); return k
static func wo(e: Dictionary, zeit: float) -> Vector3: var k: int = e.k; return e.a[k].lerp(e.b[k], clampf((zeit - e.t0) / (e.zt[k + 1] - e.zt[k]), 0, 1))

func _oeffne(k: Vector2i) -> void: # Platz in der Menge fuer ein Feld anlegen, gefuellt wird nach und nach
	var zahl := []; zahl.resize(FORMEN.size()); zahl.fill(0); for n: int in felder[k]: for i in range(ab[n], ab[n + 1]): zahl[form(i)] += 1
	var z := {k = k, mm = [], frei = zahl.map(func(_x: int) -> int: return 0), l = [], o = [], nahe = zahl.map(func(_x: int) -> Array: return [])}; aktiv[k] = z
	for f in FORMEN.size():
		var paar := []; z.mm.append(paar); if zahl[f] == 0: continue
		for j in 2:
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Festival.fan_netz(FORMEN[f], ["n2", "n3"][j])[0]; mm.instance_count = zahl[f]; for i in zahl[f]: mm.set_instance_transform(i, Transform3D(Basis(Vector3.ZERO, Vector3.ZERO, Vector3.ZERO), Vector3.ZERO)); mm.set_instance_color(i, Color.WHITE)
			var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = _stoff(f, j); var m := (Vector2(k) + Vector2(0.5, 0.5)) * ZELLE; var y := Geo.ground(m.x, m.y); o.custom_aabb = AABB(Vector3(m.x - 200, y - 40, m.y - 200), Vector3(400, 90, 400))
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if s.stufe >= 2 and j == 1 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; if j == 0: mm.visible_instance_count = 0
			o.visible = false; add_child(o); paar.append(mm); z.o.append([o, j])
	for n: int in felder[k]: bauen.append([z, n])
func _stoff(f: int, j: int) -> ShaderMaterial:
	if stoffe.is_empty():
		for a in FORMEN.size() * 2:
			var q: ShaderMaterial = Festival.fan_netz(FORMEN[a / 2], ["n2", "n3"][a % 2])[1]; var m := ShaderMaterial.new(); m.shader = load("res://shaders/einwohner.gdshader"); for p: String in ["lagen", "relief", "tanz", "grund"]: m.set_shader_parameter(p, q.get_shader_parameter(p))
			m.set_shader_parameter("dauer", Affe.DAUER); stoffe.append(m)
	stoffe[f * 2 + j].set_shader_parameter("grenze", Vector2(nah, weit) if j else Vector2(-1, nah)); return stoffe[f * 2 + j]
func _schliesse(k: Vector2i) -> void:
	var z: Dictionary = aktiv[k]; aktiv.erase(k); for e: Dictionary in z.l: e.tot = true; wer.erase(e.i); if e.voll: _entlasse(e)
	for o: Array in z.o: o[0].queue_free()
	z.l.clear()
func _rein(z: Dictionary, n: int) -> void:
	for e: Dictionary in plane(n): e.zelle = z; e.slot = z.frei[e.f]; z.frei[e.f] += 1; z.l.append(e); wer[e.i] = e; _stelle(e)
func _stelle(e: Dictionary) -> void: # aktuelles Stueck in die Menge schreiben und den naechsten Wechsel vormerken
	e.k = stueck(e, t); var k: int = e.k; var ende: float = e.t0 + e.zt[k + 1] - e.zt[k]; faellig.get_or_add(maxi(bis + 1, ceili(ende * 4)), []).append(e); _schreibe(e)
func _schreibe(e: Dictionary) -> void:
	var k: int = e.k; var a: Vector3 = e.a[k]; var d: Vector3 = e.b[k] - a; var la := d.length(); var dauer: float = e.zt[k + 1] - e.zt[k]; var r: Vector3 = d / la if la > 0.01 else Vector3(sin(e.dr[k]), 0, cos(e.dr[k]))
	# Die Matrix ist keine Drehung, sondern traegt: (Beginn, Tempo, Groesse), (Richtung), (Laenge, Taetigkeit, Zufall), (Anfang). Siehe einwohner.gdshader
	var T := Transform3D(Basis(Vector3(e.t0 - nullt, la / dauer, 0.0 if e.voll else e.gr), r, Vector3(la, e.tu[k], fposmod(e.i * 0.6180339, 1))), a); var c := Color(_kleid(e), 0, 0, 0)
	var mm: MultiMesh = e.zelle.mm[e.f][1]; mm.set_instance_transform(e.slot, T); mm.set_instance_custom_data(e.slot, c)
	if e.ns >= 0: mm = e.zelle.mm[e.f][0]; mm.set_instance_transform(e.ns, T); mm.set_instance_custom_data(e.ns, c)
# Das feinere Netz bekommen nur Leute in der Naehe, sonst rechnet die Grafikkarte im Gedraenge Millionen Dreiecke umsonst
var reihe := []; var stelle_ := 0
func _naehe(P: Vector2) -> void:
	if stelle_ >= reihe.size():
		stelle_ = 0; reihe.clear(); for z: Dictionary in aktiv.values(): if _abstand(z.k, P) < nah + 30: reihe.append_array(z.l)
	var bis_ := mini(reihe.size(), stelle_ + maxi(150, reihe.size() / 16))
	while stelle_ < bis_:
		var e: Dictionary = reihe[stelle_]; stelle_ += 1; if e.tot: continue
		var p := wo(e, t); var d := Vector2(p.x, p.z).distance_squared_to(P); var L: Array = e.zelle.nahe[e.f]
		if e.ns < 0 and d < (nah + 10) * (nah + 10): e.ns = L.size(); L.append(e); e.zelle.mm[e.f][0].visible_instance_count = L.size(); _schreibe(e)
		elif e.ns >= 0 and d > (nah + 16) * (nah + 16):
			var h: Dictionary = L.pop_back()
			if h.i != e.i: h.ns = e.ns; L[h.ns] = h; _schreibe(h)
			e.ns = -1; e.zelle.mm[e.f][0].visible_instance_count = L.size()
static func _kleid(e: Dictionary) -> int: return e.i * 7 % Festival.fan_netz(FORMEN[e.f], "n2")[2] if e.f == 0 else Affe.hemd(FORMEN[e.f], e.i * 11 + e.i / 120) # Affen: Nummer des Kostuems, Menschen: Farbe des Oberteils
static func look(e: Dictionary) -> String: # dieselbe Kleidung wie in der Menge
	if e.f > 0: return FORMEN[e.f]
	var F := Form.lade(FORMEN[e.f]); var l := []; for id: String in Bau.D.looks: if F.hat("n2" + id): l.append(id)
	return l[e.i * 7 % l.size()]

func _nimm(e: Dictionary) -> void: # nahe: als volle Figur, ansprechbar fuer Autos, Treffer und Spieler
	var o := Affe.new(look(e)); o.scale = Vector3.ONE * e.gr; if e.f > 0: o.faerbe(_kleid(e))
	add_child(o); e.voll = true; _schreibe(e); var p := wo(e, t); e.p = {o = o, e = e, x = p.x, z = p.z, y = 0.0, fly = 0.0, vy = 0.0, fx = 0.0, fz = 0.0, ab = false, gruss = 0.0, gesagt = false}; s.leute.append(e.p)
func _entlasse(e: Dictionary) -> void:
	e.p.o.queue_free(); s.leute.erase(e.p); e.erase("p"); e.voll = false; if not e.tot: _schreibe(e)
func fern(i: int, _was: int, von: Vector3) -> void: # ein Mitspieler hat jemanden umgeworfen
	var e: Dictionary = wer.get(i, {}); if e.is_empty(): return
	if not e.voll: if s._p().distance_to(Vector2(wo(e, t).x, wo(e, t).z)) > voll * 1.5: return
	if not e.voll: _nimm(e)
	var p: Dictionary = e.p; if p.fly > 0: return
	var d := Vector2(p.x - von.x, p.z - von.z).normalized() * 4; p.fly = 2.4; p.vy = 7.0; p.fx = d.x; p.fz = d.y; p.gesagt = true

func tick(dt: float, P: Vector2) -> void:
	visible = Geo.tief == null and not s.kaefig.an and not ruhe; if not visible: return
	t += dt; if s.netz and s.netz.online(): var soll: float = Time.get_unix_time_from_system() + versatz; var f := soll - t; t = soll if absf(f) > 0.7 else t + f * minf(1, dt)
	if absf(t * 4 - bis) > 40: bis = int(t * 4); faellig.clear(); for z: Dictionary in aktiv.values(): for e: Dictionary in z.l: _stelle(e)
	while bis < int(t * 4):
		bis += 1; if faellig.has(bis): var l: Array = faellig[bis]; faellig.erase(bis); for e: Dictionary in l: if not e.tot: _stelle(e)
	RenderingServer.global_shader_parameter_set("volk", t - nullt); takt -= dt
	if takt <= 0:
		takt = 0.3; var m := Vector2i((P / ZELLE).floor()); var n := ceili(weit / ZELLE)
		for k: Vector2i in aktiv.keys(): if _abstand(k, P) > weit + 90: _schliesse(k)
		for i in range(-n, n + 1): for j in range(-n, n + 1): var k := m + Vector2i(i, j); if felder.has(k) and not aktiv.has(k) and _abstand(k, P) < weit: _oeffne(k)
		var zahl := 0; for z: Dictionary in aktiv.values(): if _abstand(z.k, P) < 70: zahl += z.l.size() # im dichten Gedraenge endet die Menge frueher, sonst wird es fuer schwache Geraete zu viel
		var flaeche := 0; for z: Dictionary in aktiv.values(): if _abstand(z.k, P) < 70: flaeche += 1
		var r := sqrt([900.0, 3200.0, 16000.0][mini(s.stufe, 2)] * Himmel.mal(2) / PI / maxf(zahl / maxf(1, flaeche) / (ZELLE * ZELLE), 1e-5)); sicht = lerpf(sicht, clampf(r, 55, weit), 0.25); for x in stoffe.size(): stoffe[x].set_shader_parameter("grenze", Vector2(minf(nah, sicht - 15), sicht) if x % 2 else Vector2(-1, minf(nah, sicht - 15)))
		for z: Dictionary in aktiv.values(): var d := _abstand(z.k, P); for o: Array in z.o: o[0].visible = z.l.size() > 0 and d < (nah if o[1] == 0 else sicht)
		if bauen.size() > 1: bauen.sort_custom(func(a: Array, b: Array) -> bool: return ort[a[1]].distance_squared_to(P) > ort[b[1]].distance_squared_to(P))
		laeufer.clear(); for z: Dictionary in aktiv.values(): if _abstand(z.k, P) < voll + 60: laeufer.append_array(z.l)
	var ende := Time.get_ticks_usec() + (1500 if s.probe.is_empty() else 6000)
	while bauen.size() and Time.get_ticks_usec() < ende: var b: Array = bauen.pop_back(); if aktiv.get(b[0].k) == b[0]: _rein(b[0], b[1])
	_auswahl(P); _naehe(P)
func _abstand(k: Vector2i, P: Vector2) -> float: var a := Vector2(k) * ZELLE; return P.distance_to(P.clamp(a, a + Vector2(ZELLE, ZELLE)))
func _auswahl(P: Vector2) -> void: # reihum die Leute ringsum pruefen, wer als volle Figur drankommt
	for p: Dictionary in s.leute.duplicate(): if p.fly <= 0 and Vector2(p.x, p.z).distance_to(P) > voll + 8: _entlasse(p.e)
	var neu := 0
	for x in mini(120, laeufer.size()):
		zeiger = (zeiger + 1) % laeufer.size(); var e: Dictionary = laeufer[zeiger]; if e.voll or e.tot: continue
		var p := wo(e, t); var d := Vector2(p.x, p.z).distance_to(P); if d > voll: continue
		if s.leute.size() >= viele: # voll: den Fernsten tauschen, wenn es sich lohnt
			var w: Dictionary = {}; var wd := d + 6.0; for q: Dictionary in s.leute: var qd := Vector2(q.x, q.z).distance_to(P); if qd > wd and q.fly <= 0: wd = qd; w = q
			if w.is_empty(): continue
			_entlasse(w.e)
		_nimm(e); neu += 1; if neu >= 2: return

func lebe(p: Dictionary, dt: float, P: Vector2) -> void: # volle Figur: folgt ihrer Runde, weicht dem Spieler aus, gruesst
	var e: Dictionary = p.e; var k: int = e.k; var q := wo(e, t); var o: Affe = p.o; var was: int = e.tu[k]; var w: float = e.dr[k]; p.gesagt = false
	var d := Vector2(q.x - p.x, q.z - p.z); var weg := d.length(); var ph := phase(e, t)
	if weg > 0.35 or p.ab: # aus der Bahn geworfen: zurueckgehen
		p.ab = weg > 0.1; var v := minf(weg / maxf(dt, 0.001), 2.6 if weg > 1.5 else 1.6) * dt; d = d / maxf(weg, 0.001) * v; p.x += d.x; p.z += d.y; w = atan2(d.x, d.y); was = T_.joggen if weg > 1.5 else T_.gehen; ph = fposmod(t * 1.3, 1)
	else: p.x = q.x; p.z = q.z
	var n := Vector2(p.x - P.x, p.z - P.y); var l := n.length()
	if l < 0.85 and not s.auto and s.me.y < 1.5: n = n / maxf(l, 0.01) * (0.85 - l); p.x += n.x; p.z += n.y; p.ab = true
	p.eng = weg > 1.6 or p.get("eng", false) and weg > 0.1 # zwischen zwei Autos haengen geblieben: dann hindurch
	if not p.eng: for c: Auto in s.autos: # um stehende Autos herum
		if absf(c.position.x - p.x) > 4.0 or absf(c.position.z - p.z) > 4.0: continue
		var r := Vector2(p.x - c.position.x, p.z - c.position.z).rotated(c.rotation.y); if absf(r.y) > 3.4 or absf(r.x) > 1.3: continue
		var h := Vector2((1.0 if r.x >= 0 else -1.0) * minf(4.0 * dt, 1.3 - absf(r.x)), 0).rotated(-c.rotation.y); p.x += h.x; p.z += h.y; p.ab = true
	if l < 7 and s.me.emote >= 0 and not s.auto: o.dance(s.beat, s.me.emote); w = atan2(P.x - p.x, P.y - p.z) # feiert mit
	else:
		if l < 4 and p.gruss <= -20 and e.i % 3 == 0 and was in [14, 16, 17, 13, 20]: p.gruss = 1.8
		p.gruss -= dt; if p.gruss > 0: w = atan2(P.x - p.x, P.y - p.z); o.tu(T_.winken, fposmod(t / Affe.DAUER[T_.winken], 1))
		elif was < Affe.TAENZE: o.dance(s.beat + floorf(fposmod(e.i * 0.618, 1) * 7), was)
		else: o.tu(was, ph)
	o.rotation = Vector3(0, lerp_angle(o.rotation.y, w, minf(1, dt * 7)), 0); o.position = Vector3(p.x, Geo.ground(p.x, p.z) if p.ab else q.y, p.z)
static func phase(e: Dictionary, zeit: float) -> float: # Anteil im Bewegungsablauf, wie im Shader
	var k: int = e.k; var was: int = e.tu[k]; var zu := fposmod(e.i * 0.6180339, 1); return fposmod((zeit - e.t0) * (e.a[k].distance_to(e.b[k]) / (e.zt[k + 1] - e.zt[k])) / (float(Affe.DAUER[was]) * e.gr) + zu, 1) if was in [14, 15] else fposmod((zeit - e.t0) / float(Affe.DAUER[was]) + zu, 1)
