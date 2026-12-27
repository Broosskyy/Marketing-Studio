class_name Laden extends Node3D
# Begehbare Maerkte zwischen Bahnhof und Festival: echte Standorte, eigene Namen. Nehmen, zahlen oder klauen, Pfand abgeben.
const TIEFE := -46.0; const HOCH := 4.4
const ORTE := {
	"bananen": {n = "BANANENMARKT", an = "am Rewe-Standort", ort = Vector2(-1913, -934), W = 38.0, D = 28.0, art = "super", f = "c01a22"},
	"getraenke": {n = "GETRÄNKE-KÄFIG", ort = Vector2(-1210, -362), W = 34.0, D = 26.0, art = "trink", f = "17509a", vor = 4.3},
	"dschungel": {n = "DSCHUNGEL-DISCOUNT", ort = Vector2(-1390, -512), W = 34.0, D = 26.0, art = "super", f = "1a7a3a"},
	"sparaffe": {n = "SPARAFFE", ort = Vector2(-1082, -293), W = 32.0, D = 24.0, art = "super", f = "d9a400", tafel = "2a2410"},
	"brot": {n = "BÄCKEREI BROTAFFE", ort = Vector2(-1333, -465), W = 14.0, D = 11.0, art = "brot", f = "8a4a1c"}}
const WARE := { # preis in Bananen, was es bewirkt
	"wasser": {n = "Vulkanwasser", p = 1, w = "Leben voll", f = "3fa4ff"}, "mate": {n = "Käfig-Mate", p = 3, w = "+50 Schild", f = "ffb80a"}, "energy": {n = "Silberrücken Energy", p = 4, w = "90 s schneller", f = "40ff80"},
	"bier": {n = "Kiste Basaltbräu", p = 6, w = "+100 Schild, etwas wackelig", f = "8a4a1c"}, "obst": {n = "Bio-Bananen", p = 2, w = "Leben voll, +20 XP", f = "ffd020"}, "wurst": {n = "Grillpaket", p = 5, w = "Leben und Schild voll", f = "c0301c"},
	"dose": {n = "Ravioli-Dose", p = 2, w = "+40 Leben", f = "d03a20"}, "chips": {n = "Bass-Chips", p = 2, w = "+25 Schild", f = "ff7a20"}, "holz": {n = "Camping-Bausatz", p = 5, w = "+120 Material", f = "a0703c"}, "ballons": {n = "Wasserbomben", p = 4, w = "+90 Munition", f = "40c8ff"},
	"feuer": {n = "Feuerwerksbatterie", p = 8, w = "zündet draußen vor der Tür", f = "ff30a0"}, "brot": {n = "Affenbrötchen", p = 1, w = "+30 Leben", f = "d09040"}, "kaffee": {n = "Kaffee, schwarz", p = 2, w = "45 s schneller", f = "5a3018"}, "kuchen": {n = "Bananenkuchen", p = 3, w = "Leben voll", f = "ffe080"}}
var s: Node; var tueren := {}; var wo := ""; var innen: Node3D; var o := Vector2.ZERO; var W := 0.0; var D := 0.0; var R: Array[Array] = []; var plaetze: Array[Dictionary] = []; var korb: Array[String] = []; var nahe := {}; var kunden: Array[Dictionary] = []; var kassierer: Array[Affe] = []; var band := 0.0; var piept := 0; var schub := 0.0; var schwips := 0.0; var pfand := 0; var leer: Array[Dictionary] = []; var batterie := {}; var gekauft := {}; var marke: Label3D
func _init(spiel: Node) -> void: s = spiel; for id: String in ORTE: _aussen(id); if s.probe.has("tueren"): print("TUER ", id, tueren.get(id))
# --- draussen ---
func _aussen(id: String) -> void: # Eingang an die Hauswand setzen, die der Strasse am naechsten ist
	var A: Dictionary = ORTE[id]; var best := 1e9; var a0 := Vector2.ZERO; var b0 := Vector2.ZERO; var h := 6.0; var y0 := 0.0
	for i: int in Geo.cells.get(Vector2i(floori(A.ort.x / Geo.CS), floori(A.ort.y / Geo.CS)), PackedInt32Array()):
		var k := Geo.bo[i]; if not Geo.inside(k, A.ort.x, A.ort.y): continue
		var c := int(Geo.B[k + 4]); h = Geo.B[k + 2]; y0 = Geo.B[k + 3]
		for j in c:
			var a := Vector2(Geo.B[k + 5 + j * 2], Geo.B[k + 6 + j * 2]); var j2 := (j + 1) % c; var b := Vector2(Geo.B[k + 5 + j2 * 2], Geo.B[k + 6 + j2 * 2]); if a.distance_to(b) < 10: continue
			var m := (a + b) / 2; var n := (b - a).orthogonal().normalized(); if Geo.inside(k, m.x + n.x, m.y + n.y): n = -n
			var frei := true; for d: float in [0.7, 1.4, 2.1, 3.5, 6.0, 9.0]: frei = frei and Geo.push(m.x + n.x * d, m.y + n.y * d, minf(0.6 + d * 0.1, 1.3)).z < 0.01
			if not frei: continue
			var v := (m + n * 6).distance_to(Geo.P[Geo.near(m.x + n.x * 14, m.y + n.y * 14, true)]) - minf(20, a.distance_to(b)) * 0.8
			if v < best: best = v; a0 = m; b0 = n
	if best > 1e8: push_warning("Kein Eingang fuer " + id); return
	var vor: float = A.get("vor", 0.0)
	if vor: # Giebelvorbau, den nur das Hausmodell kennt
		var u := b0.orthogonal(); Geo.koerper(a0 + b0 * vor / 2, h, y0, [a0 - u * 10.2, a0 + u * 10.2, a0 + u * 10.2 + b0 * vor, a0 - u * 10.2 + b0 * vor]); a0 += b0 * vor
	var w := atan2(b0.x, b0.y); var y := Geo.ground(a0.x + b0.x * 2, a0.y + b0.y * 2); tueren[id] = {p = a0, n = b0, w = w}
	var g := Node3D.new(); g.transform = Transform3D(Basis(Vector3.UP, w), Vector3(a0.x, y, a0.y)); add_child(g); var q := Quader.new(); var f: String = A.f; var top := maxf(3.6, minf(y0 + h - y - 0.3, 6.5))
	q.kiste(Vector3(9.4, 0.7, 0.5), Vector3(0, 3.45, 0.3), f, 0.4); q.kiste(Vector3(9.4, 0.16, 2.6), Vector3(0, 3.1, 1.3), "d8dade", 0.4); q.kiste(Vector3(0.4, 3.1, 0.5), Vector3(-4.5, 1.55, 0.3), f, 0.4); q.kiste(Vector3(0.4, 3.1, 0.5), Vector3(4.5, 1.55, 0.3), f, 0.4)
	for i in 6: q.kiste(Vector3(1.36, 2.9, 0.06), Vector3(-3.5 + i * 1.4, 1.5, 0.32), "7a98a6" if i in [2, 3] else "5f7c8a", 0.05, 0.3); q.kiste(Vector3(0.07, 3.0, 0.12), Vector3(-4.2 + i * 1.4, 1.5, 0.34), "c8ccd0", 0.3)
	q.kiste(Vector3(2.7, 0.05, 1.6), Vector3(0, 0.03, 1.3), "2a2a2e", 0.9); q.kiste(Vector3(2.8, 0.06, 0.1), Vector3(0, 2.96, 0.36), "fff4d8", 0.3, 3)
	for e: float in [-3.4, 3.4]: q.rohr(Vector3(e, 0, 2.4), Vector3(e, 3.05, 2.4), 0.06, 0.06, "c8ccd0", 0.3, 8)
	for i in 5: # Einkaufswagen
		var p := Vector3(6.2 + i * 0.34, 0, 1.6); if A.art == "brot": break
		q.kiste(Vector3(0.9, 0.5, 0.52), p + Vector3(0, 0.75, 0), "b8bec4", 0.3, 0, 5); q.kiste(Vector3(0.06, 0.06, 0.56), p + Vector3(-0.5, 1.02, 0), f, 0.4); q.kiste(Vector3(0.8, 0.05, 0.46), p + Vector3(0, 0.3, 0), "8a9096", 0.4)
	g.add_child(q.bau(320)); var sch := Bau.schild(A.n, 9.0 if A.art != "brot" else 6.4, Color("#" + str(A.get("tafel", f))).darkened(0.35), false); sch.position = Vector3(0, top if top > 4.8 else 4.9, 0.62); g.add_child(sch)
	var T := g.transform; var m := Marken.new(-1); m.tafel(T * Transform3D(Basis(), Vector3(-6.2, 1.9, 0.35)), 1.7, 2.12, Marken.P_AFFE if id != "getraenke" else Marken.P_BAR, 0.4, false); add_child(m.fertig(240)); m.free()
	if id == "getraenke":
		var q2 := Quader.new()
		for i in 14: _kasten(q2, Vector3(-7.9 - (i % 3) * 0.48, (i / 6) * 0.34, 1.2 + (i % 6) / 3 * 0.4), i)
		g.add_child(q2.bau(200))
	for e: float in [-3.4, 3.4]: var p := T * Vector3(e, 0, 2.4); Geo.koerper(Vector2(p.x, p.z), 3, y, [Vector2(p.x - 0.1, p.z - 0.1), Vector2(p.x + 0.1, p.z - 0.1), Vector2(p.x + 0.1, p.z + 0.1), Vector2(p.x - 0.1, p.z + 0.1)])
func _kasten(q: Quader, p: Vector3, i: int) -> void: # Getraenkekasten mit Flaschenhaelsen
	var f: String = ["c01a22", "1f5aa8", "1a7a3a", "d98a06", "5a3018", "8a9096"][i % 6]; q.kiste(Vector3(0.42, 0.3, 0.32), p + Vector3(0, 0.16, 0), f, 0.5)
	if i % 2 == 0: for a in 3: for b in 2: q.rohr(p + Vector3(-0.13 + a * 0.13, 0.3, -0.07 + b * 0.14), p + Vector3(-0.13 + a * 0.13, 0.4, -0.07 + b * 0.14), 0.022, 0.018, ["2a5a2a", "6a3a14", "d8e8f0"][i % 3], 0.15, 5)
# --- drinnen ---
func fest(x: float, z: float, y := 0.0) -> bool:
	var p := Vector2(x, z) - o; if p.x < 0 or p.y < 0 or p.x > W or p.y > D: return true
	for r in R: if y < r[4] and p.x > r[0] and p.x < r[1] and p.y > r[2] and p.y < r[3]: return true
	return false
func decke() -> float: return HOCH + 0.9
func schiebe(x: float, z: float, r: float) -> Vector3:
	var p := Vector2(x, z) - o; var hit := 0.0; r += 0.12
	for e in R:
		var c := Vector2(clampf(p.x, e[0], e[1]), clampf(p.y, e[2], e[3])); var d := p - c; var l := d.length()
		if l >= r: continue
		if l > 0.001: Geo.n = d / l; p = c + Geo.n * r
		else:
			var t := [p.x - e[0], e[1] - p.x, p.y - e[2], e[3] - p.y]; var i := t.find(t.min()); Geo.n = [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN][i]; p += Geo.n * (t[i] + r)
		hit = maxf(hit, r - l)
	var q := Vector2(clampf(p.x, r, W - r), clampf(p.y, r, D - r)); if q != p: hit = maxf(hit, q.distance_to(p)); Geo.n = (q - p).normalized(); p = q
	return Vector3(p.x + o.x, p.y + o.y, hit)
func _regal(q: Quader, x0: float, x1: float, z0: float, z1: float, h: float, art: float, seiten: Array, st: SurfaceTool) -> void: # Regal mit gemalter Ware auf den genannten Seiten
	R.append([x0, x1, z0, z1, h]); var c := Vector3((x0 + x1) / 2, h / 2, (z0 + z1) / 2); q.kiste(Vector3(x1 - x0 - 0.06, h, z1 - z0 - 0.06), c, "868c92" if art != 4.0 else "e8ecee", 0.6); q.kiste(Vector3(x1 - x0, 0.12, z1 - z0), Vector3(c.x, 0.06, c.z), "26282c", 0.6)
	for d: String in seiten:
		var n: Vector3 = {"w": Vector3.LEFT, "o": Vector3.RIGHT, "n": Vector3.FORWARD, "s": Vector3.BACK}[d]; var r := Vector3.UP.cross(n); var b := (z1 - z0) if n.x else (x1 - x0); var m := c + n * ((x1 - x0) / 2 if n.x else (z1 - z0) / 2)
		for e: Vector2 in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1)]: st.set_normal(n); st.set_uv(Vector2((e.x + 1) / 2 * b, (e.y + 1) / 2 * (h - 0.14))); st.set_uv2(Vector2(art, h)); st.set_color(Color(fposmod(x0 * 0.137 + z0 * 0.071 + n.x * 0.31, 1), 0, 0)); st.add_vertex(m + r * e.x * b / 2 + Vector3(0, 0.07 + e.y * (h - 0.14) / 2, 0) + n * 0.02)
		for k in 5: if art < 3.5: q.kiste(Vector3(0.3 if n.x else b, 0.03, b if n.x else 0.3), m + n * 0.1 + Vector3(0, 0.14 + k * (h - 0.14) / 5 - h / 2, 0), "d8dade", 0.4)
func _platz(id: String, x: float, z: float, y := 1.25) -> void: # hier kann man etwas nehmen
	plaetze.append({id = id, p = Vector2(x, z), y = y})
func _hinweis(t: String, x: float, z: float, f: String, y := 3.75, dreh := 0.0) -> void:
	var sch := Bau.schild(t, 2.9, Color("#" + f)); sch.position = Vector3(x, y, z); sch.rotation.y = dreh; innen.add_child(sch)
func _bauen(id: String) -> void:
	if innen: innen.queue_free()
	innen = Node3D.new(); add_child(innen); R.clear(); plaetze.clear(); kunden.clear(); kassierer.clear(); var A: Dictionary = ORTE[id]; W = A.W; D = A.D; o = A.ort - Vector2(W, D) / 2; innen.position = Vector3(o.x, TIEFE, o.y); var q := Quader.new(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var f: String = A.f
	q.kiste(Vector3(W, 0.1, D), Vector3(W / 2, -0.05, D / 2), "b9b4a8" if A.art != "brot" else "a87a4c", 0.22, 0, 0 if A.art != "brot" else 3); q.kiste(Vector3(W, 0.1, D), Vector3(W / 2, HOCH, D / 2), "d8d8d4", 0.8)
	for e: Array in [[Vector3(W, HOCH, 0.1), Vector3(W / 2, HOCH / 2, 0)], [Vector3(W, HOCH, 0.1), Vector3(W / 2, HOCH / 2, D)], [Vector3(0.1, HOCH, D), Vector3(0, HOCH / 2, D / 2)], [Vector3(0.1, HOCH, D), Vector3(W, HOCH / 2, D / 2)]]: q.kiste(e[0], e[1], "e4e0d6", 0.8); q.kiste(Vector3(e[0].x + 0.02, 0.4, e[0].z + 0.02), e[1] + Vector3(0, HOCH / 2 - 0.55, 0), f, 0.5)
	for x in range(1, int(W / 4)): for z in range(0, int(D / 5)): q.kiste(Vector3(0.24, 0.06, 2.6), Vector3(x * 4.0, HOCH - 0.1, z * 5.0 + 3), "f4f8ff", 0.3, 2.4)
	var tx := 4.4 if A.art != "brot" else W / 2 # Eingang
	q.kiste(Vector3(3.0, 2.9, 0.12), Vector3(tx, 1.45, D - 0.05), "9ad0ee", 0.05, 1.1); q.kiste(Vector3(0.08, 2.9, 0.16), Vector3(tx, 1.45, D - 0.1), "c8ccd0", 0.3); q.kiste(Vector3(3.3, 0.16, 0.2), Vector3(tx, 2.98, D - 0.1), f, 0.4); q.kiste(Vector3(2.8, 0.03, 1.7), Vector3(tx, 0.02, D - 1.1), "26262a", 0.9); _hinweis("AUSGANG", tx, D - 0.3, "1a7a3a", 3.55, PI)
	match A.art:
		"super": _super(q, st, id, f)
		"trink": _trink(q, st, f)
		"brot": _brot(q, st, f)
	var m := MeshInstance3D.new(); m.mesh = st.commit(); var ma := ShaderMaterial.new(); ma.shader = load("res://shaders/regal.gdshader"); m.material_override = ma; innen.add_child(m); innen.add_child(q.bau()); marke = Label3D.new(); marke.font = Bau.schrift; marke.font_size = 44; marke.outline_size = 14; marke.pixel_size = 0.005; marke.billboard = BaseMaterial3D.BILLBOARD_ENABLED; marke.no_depth_test = true; innen.add_child(marke)
	var k := Marken.new(-1); k.tafel(Transform3D(Basis(Vector3.UP, -PI / 2), Vector3(W - 0.08, 2.9, D - 3.6)), 3.2, 0.8, Marken.FESTIVAL, 0.3, false); k.tafel(Transform3D(Basis(Vector3.UP, PI), Vector3(W - 4, 2.2, D - 0.1)), 1.5, 1.87, Marken.P_RAUS, 0.3, false); k.tafel(Transform3D(Basis(Vector3.UP, PI), Vector3(W - 6.2, 2.2, D - 0.1)), 1.5, 1.87, Marken.P_PARTNER, 0.3, false); innen.add_child(k.fertig()); k.free()
	for i in (5 if A.art != "brot" else 2): var a := Affe.new(Affe.jemand(0.3)); a.scale = Vector3.ONE * 0.8; innen.add_child(a); var z := _frei(); kunden.append({o = a, x = z.x, z = z.y, zu = _frei(), ph = randf() * 6, warte = randf() * 4, a = 0.0})
func _frei() -> Vector2:
	for i in 60: var p := Vector2(randf_range(1.5, W - 1.5), randf_range(1.5, D - 2)); if schiebe(p.x + o.x, p.y + o.y, 0.7).z == 0: return p
	return Vector2(W / 2, D - 2)
func _kasse(q: Quader, x: float, z: float, f: String, nr: int) -> void:
	R.append([x - 0.5, x + 0.5, z - 1.7, z + 1.7, 1.0]); q.kiste(Vector3(0.9, 0.86, 3.4), Vector3(x, 0.43, z), "d8dade", 0.4); q.kiste(Vector3(0.6, 0.05, 2.1), Vector3(x, 0.89, z + 0.5), "1c1c20", 0.5); q.kiste(Vector3(0.94, 0.14, 3.44), Vector3(x, 0.7, z), f, 0.4); q.kiste(Vector3(0.42, 0.34, 0.06), Vector3(x - 0.1, 1.26, z - 0.9), "16181c", 0.2, 0); q.kiste(Vector3(0.36, 0.26, 0.02), Vector3(x - 0.1, 1.26, z - 0.86), "60c8ff", 0.2, 1.2); q.kiste(Vector3(0.24, 0.02, 0.24), Vector3(x + 0.1, 0.93, z - 0.55), "ff3020", 0.1, 2.0)
	q.rohr(Vector3(x, 0.9, z - 1.5), Vector3(x, 2.5, z - 1.5), 0.03, 0.03, "8a9096", 0.4, 8); q.kiste(Vector3(0.44, 0.44, 0.12), Vector3(x, 2.6, z - 1.5), "60ff80" if nr == 1 else "c01a22", 0.4, 1.6)
	if nr == 1: var a := Affe.new(["aylin", "emre", "nova", "mia"].pick_random()); a.scale = Vector3.ONE * 0.8; a.position = Vector3(x + 0.95, 0, z - 0.7); a.rotation.y = -PI / 2; innen.add_child(a); kassierer.append(a); R.append([x + 0.7, x + 1.25, z - 1.1, z - 0.3, 1.6]); plaetze.append({id = "kasse", p = Vector2(x - 1.0, z - 0.2), y = 1.5})
func _automat(q: Quader, x: float, z: float) -> void: # Pfandautomat an der Rueckwand des Eingangs
	R.append([x - 0.7, x + 0.7, z - 0.5, z + 0.5, 2.0]); q.kiste(Vector3(1.4, 2.1, 0.9), Vector3(x, 1.05, z), "2a7a48", 0.4); q.kiste(Vector3(0.5, 0.36, 0.05), Vector3(x - 0.2, 1.5, z - 0.46), "60ffa0", 0.2, 1.4); q.rohr(Vector3(x, 1.05, z - 0.52), Vector3(x, 1.05, z - 0.44), 0.2, 0.2, "0a0a0c", 0.5, 20); q.kiste(Vector3(1.4, 0.24, 0.92), Vector3(x, 1.95, z), "f4f4f0", 0.4); _hinweis("PFAND", x, z - 0.48, "2a7a48", 2.5, PI); plaetze.append({id = "pfand", p = Vector2(x, z - 1.3), y = 1.7})
func _super(q: Quader, st: SurfaceTool, id: String, f: String) -> void:
	_regal(q, 0.1, 0.8, 1.5, D - 9, 2.1, 0.0, ["o"], st); _regal(q, 1.2, W - 8, 0.1, 0.9, 2.2, 4.0, ["s"], st); _regal(q, W - 0.8, W - 0.1, 1.5, D - 8, 2.1, 1.0, ["w"], st) # Trockenware, Kuehlung, Getraenke
	var n := int((W - 9) / 4.4); var schild := [["NUDELN & DOSEN", "dose", 0.0], ["SNACKS", "chips", 0.0], ["CAMPING", "holz", 0.0], ["ENERGY & MATE", "energy", 1.0], ["PARTY & FEUERWERK", "feuer", 0.0], ["BACKWAREN", "brot", 3.0]]
	for i in n:
		var x := 4.4 + i * 4.4; _regal(q, x, x + 1.1, 4.4, D - 9.6, 1.9, schild[i % 6][2], ["w", "o"], st); _regal(q, x, x + 1.1, D - 9.6, D - 9.0, 1.5, 0.0, ["s"], st); var a: Array = schild[i % 6]; _hinweis(a[0], x + 0.55, D - 9.8, f); _platz(a[1], x - 0.7, 9.0); if a[1] == "chips": _platz("dose", x + 1.8, 7.0)
		if a[1] == "energy": _platz("mate", x + 1.8, 7.5)
		if a[1] == "feuer": _platz("ballons", x + 1.8, 7.5)
	_platz("wurst", W * 0.35, 1.7); _platz("wasser", W - 1.5, 8.0); _platz("bier", W - 1.5, 13.0); _hinweis("KÜHLUNG", W * 0.4, 1.3, "2a7ab8", 3.4)
	for i in 3: # Obststand mit echten Fruechten
		var x := 2.4 + i * 2.2; var z := D - 6.6; q.kiste(Vector3(1.8, 0.7, 1.5), Vector3(x, 0.35, z), "8a5a30", 0.8, 0, 3); q.kiste(Vector3(1.9, 0.1, 1.6), Vector3(x, 0.75, z), "6a4422", 0.8, 0, 3); R.append([x - 0.95, x + 0.95, z - 0.8, z + 0.8, 0.9])
		for k in 26:
			var u := Vector3(x - 0.72 + (k % 6) * 0.29, 0.86 + float(k > 17) * 0.17, z - 0.55 + (k / 6 % 4) * 0.34); var c: String = [["ffd020", "ffc800"], ["e03020", "c02418"], ["6ab82a", "ff8a20"]][i][k % 2]
			if i == 0: q.rohr(u, u + Vector3(0.1, 0.03, 0.2), 0.045, 0.03, c, 0.5, 7)
			else: q.huelle([[-0.095, 0, 0.02, 0.02], [-0.06, 0, 0.075, 0.075], [0, 0, 0.1, 0.1], [0.06, 0, 0.075, 0.075], [0.095, 0, 0.02, 0.02]].map(func(e: Array) -> Array: return [e[0] + u.z, u.y, e[2], e[3]]), c, 0.4, 2.0, 8); for j in range(q.V.size() - 45, q.V.size()): q.V[j].x += u.x
	_platz("obst", 2.4, D - 8.0); _hinweis("OBST & GEMÜSE", 4.6, D - 7.8, "3a8a2a")
	for i in 3: _kasse(q, W - 5.0 - i * 3.6, D - 5.0, f, i)
	_automat(q, 8.6, D - 0.6)
func _trink(q: Quader, st: SurfaceTool, f: String) -> void: # Kistenstapel statt Regale
	_regal(q, 0.1, 0.8, 1.5, D - 8, 2.1, 1.0, ["o"], st); _regal(q, 1.2, W - 6, 0.1, 0.9, 2.2, 1.0, ["s"], st); _regal(q, W - 0.8, W - 0.1, 1.5, D - 8, 2.1, 4.0, ["w"], st); var T := [["WASSER", "wasser"], ["BIER", "bier"], ["MATE", "mate"], ["ENERGY", "energy"], ["LIMO", "wasser"]]
	for i in 5:
		var x := 4.6 + i * 5.4; if x > W - 4: break
		for e in 2:
			var z := 4.6 + e * 6.6; R.append([x - 1.3, x + 1.3, z - 1.7, z + 1.7, 1.6]); q.kiste(Vector3(2.7, 0.12, 3.5), Vector3(x, 0.06, z), "9a7444", 0.9, 0, 3)
			for a in 6: for b in 8: for c in 1 + (a * 3 + b * 5 + i) % 4: _kasten_grob(q, Vector3(x - 1.12 + a * 0.45, 0.12 + c * 0.33, z - 1.5 + b * 0.43), i + (b / 4) * 2 + e, c)
		_hinweis(T[i][0], x, 8.0, f); _platz(T[i][1], x - 1.9, 8.0)
	_platz("chips", 1.6, 9.0); _platz("ballons", W - 1.7, 8.0); for i in 2: _kasse(q, W - 5.0 - i * 3.6, D - 4.8, f, i)
	_automat(q, 8.6, D - 0.6)
func _kasten_grob(q: Quader, p: Vector3, i: int, c: int) -> void: q.kiste(Vector3(0.43, 0.31, 0.41), p + Vector3(0, 0.155, 0), ["c01a22", "1f5aa8", "1a7a3a", "d98a06", "5a3018", "8a9096"][i % 6], 0.45); q.kiste(Vector3(0.36, 0.05, 0.34), p + Vector3(0, 0.33, 0), ["2a4a2a", "5a3212", "b8c8d0"][i % 3], 0.2)
func _brot(q: Quader, st: SurfaceTool, f: String) -> void:
	_regal(q, 1.0, W - 1, 0.1, 0.7, 2.3, 3.0, ["s"], st); R.append([2, W - 2, 2.6, 3.6, 1.2]); q.kiste(Vector3(W - 4, 0.8, 1.0), Vector3(W / 2, 0.4, 3.1), "7a4a24", 0.6, 0, 3); q.kiste(Vector3(W - 4, 0.42, 0.9), Vector3(W / 2, 1.02, 3.1), "bcd8e4", 0.06, 0.25); q.kiste(Vector3(W - 3.9, 0.05, 1.1), Vector3(W / 2, 1.25, 3.1), "d8dade", 0.3)
	for i in 16: q.huelle([[-0.14, 0, 0.02, 0.02], [-0.08, 0, 0.09, 0.07], [0.08, 0, 0.09, 0.07], [0.14, 0, 0.02, 0.02]].map(func(e: Array) -> Array: return [e[0] + 3.62, 1.05, e[2], e[3]]), ["c88a40", "e0b060", "a8662c"][i % 3], 0.6, 2.0, 8); for j in range(q.V.size() - 36, q.V.size()): q.V[j].x += 2.6 + i * 0.58
	var a := Affe.new("lena"); a.scale = Vector3.ONE * 0.8; a.position = Vector3(W / 2 + 1, 0, 1.7); innen.add_child(a); kassierer.append(a); plaetze.append({id = "kasse", p = Vector2(W / 2 + 1, 4.5), y = 1.7}); _platz("brot", 3.4, 4.5, 1.4); _platz("kuchen", 5.6, 4.5, 1.4); _platz("kaffee", W - 3.2, 4.5, 1.4); _hinweis("HEUTE FRISCH", W / 2, 2.6, f, 3.4)
	for e: float in [2.4, W - 2.4]: q.rohr(Vector3(e, 0, D - 3), Vector3(e, 1.05, D - 3), 0.05, 0.05, "5a5a5e", 0.4, 8); q.rohr(Vector3(e, 1.05, D - 3), Vector3(e, 1.1, D - 3), 0.45, 0.45, "a87a4c", 0.5, 20); R.append([e - 0.4, e + 0.4, D - 3.4, D - 2.6, 1.1])
# --- Ablauf ---
func _tuer(id: String) -> Vector2: return tueren[id].p + tueren[id].n * 1.6
func hinein(id: String) -> void:
	_bauen(id); wo = id; korb.clear(); s.kampf.raeume(); Geo.tief = self; s.bau.leeren(); s.unter(true); s.himmel.innen = true; s.himmel.hell = true; var x := 4.4 if ORTE[id].art != "brot" else W / 2; s.hin(o.x + x, o.y + D - 2.4, PI); s.ton.fx("glocke"); s.ui.gross_text(ORTE[id].n, "Nimm, was du brauchst, und zahl an der Kasse")
func hinauf() -> void:
	var id := wo; var geklaut := korb.size(); wo = ""; Geo.tief = null; s.unter(false); s.himmel.innen = false; s.himmel.hell = false; innen.queue_free(); innen = null; var p: Vector2 = tueren[id].p + tueren[id].n * 3.4; s.hin(p.x, p.y, tueren[id].w); s.ton.fx("glocke")
	if geklaut: s.ui.gross_text("LADENDIEB!", "Nicht bezahlt, die Security kommt"); s.ton.fx("horn"); for w in korb: _wirkt(w)
	if geklaut: s.melde(minf(3, 1.2 + geklaut * 0.25))
	korb.clear()
	if batterie.get("n", 0) > 0: var q := Quader.new(); q.kiste(Vector3(0.8, 0.5, 0.6), Vector3(0, 0.25, 0), "ff30a0", 0.5, 0.3); q.kiste(Vector3(0.84, 0.1, 0.64), Vector3(0, 0.45, 0), "ffd020", 0.5, 0.5); var m := q.bau(200); var v: Vector2 = p + tueren[id].n * 7; m.position = Vector3(v.x, Geo.ground(v.x, v.y), v.y); add_child(m); batterie.merge({m = m, p = m.position, t = 1.5}, true); s.ui.toast("Die Batterie zündet: Abstand halten!")
func vor_tuer() -> Vector2: return tueren[wo].p + tueren[wo].n * 3.4
func titel() -> String: return ORTE[wo].n.capitalize()
func preis() -> int:
	var n := 0
	for w in korb: n += WARE[w].p
	return n
func tat() -> String:
	if Geo.tief == self:
		if s._p().distance_to(o + Vector2(4.4 if ORTE[wo].art != "brot" else W / 2, D - 1.0)) < 1.5: return "Rausgehen" if korb.is_empty() else "Abhauen"
		if nahe.is_empty(): return ""
		match nahe.id:
			"kasse": return "Zahlen" if korb.size() else ""
			"pfand": return "Pfand" if pfand else ""
		return "Nehmen"
	if Geo.tief or s.auto or s.mit or s.einsatz.nahe: return ""
	for id: String in tueren: if s._p().distance_to(_tuer(id)) < 3.0 and s.me.y < 2: return "Reingehen"
	return ""
func benutze() -> void:
	match tat():
		"Reingehen":
			for id: String in tueren: if s._p().distance_to(_tuer(id)) < 3.0: hinein(id); return
		"Rausgehen", "Abhauen": hinauf()
		"Zahlen": _zahlen()
		"Pfand": s.bananen += pfand; s.gesamt += pfand; s.ui.toast("%d Flaschen zurückgegeben: +%d Bananen" % [pfand, pfand]); pfand = 0; s.ton.fx("coin"); s.sichern()
		"Nehmen":
			if korb.size() >= 12: s.ui.toast("Der Korb ist voll"); return
			korb.append(nahe.id); s.ton.fx("dose" if nahe.id in ["wasser", "mate", "energy", "bier", "dose"] else "tick"); var w: Dictionary = WARE[nahe.id]; s.ui.toast("%s im Korb  ·  %s" % [w.n, w.w])
func _zahlen() -> void:
	var n := preis(); if s.bananen < n: s.ui.toast("Dir fehlen %d Bananen. Leergut bringt was!" % (n - s.bananen)); s.ton.fx("hurt"); return
	s.bananen -= n; piept = korb.size(); band = 0.1
	for w in korb: _wirkt(w); gekauft[w] = gekauft.get(w, 0) + 1
	pfand += korb.filter(func(w: String) -> bool: return w in ["wasser", "mate", "energy", "bier"]).size(); s.ui.toast("Bezahlt: %d Bananen. Schönes Festival!" % n); korb.clear(); s.sichern()
func _wirkt(w: String) -> void:
	var k: Kampf = s.kampf
	match w:
		"wasser", "kuchen": k.leben = 100
		"obst": k.leben = 100; s.erfahrung(20)
		"mate": k.schild = minf(100, k.schild + 50)
		"energy": schub = maxf(schub, 90)
		"kaffee": schub = maxf(schub, 45)
		"bier": k.schild = 100; schwips = 25
		"wurst": k.leben = 100; k.schild = 100
		"dose": k.leben = minf(100, k.leben + 40)
		"brot": k.leben = minf(100, k.leben + 30)
		"chips": k.schild = minf(100, k.schild + 25)
		"holz": k.stoff = mini(999, k.stoff + 120)
		"ballons": k.muni = mini(300, k.muni + 90)
		"look": s.neuer_look(Bau.D.looks.keys().filter(func(l: String) -> bool: return l != s.look).pick_random())
		"brille": s.neuer_look("shades")
		"xp": s.erfahrung(40)
		"blumen": s.alarm = 0.0
		"feuer": batterie.n = batterie.get("n", 0) + 14
func tempo() -> float: return 1.5 if schub > 0 else 1.0
func tick(dt: float) -> void:
	schub = maxf(0, schub - dt); schwips = maxf(0, schwips - dt)
	if schwips > 0: s.cam.rotate_object_local(Vector3.BACK, sin(s.beat * 0.8) * 0.05 * minf(1, schwips / 5))
	if piept > 0: band -= dt; if band <= 0: band = 0.28; piept -= 1; s.ton.fx("piep")
	if Geo.tief == self: _drin(dt); return
	if Geo.tief: return
	if batterie.has("t"):
		batterie.t -= dt
		if batterie.t <= 0: batterie.t = 0.55; batterie.n -= 1; s.fest.zuende(batterie.p + Vector3(randf_range(-14, 14), randf_range(45, 70), randf_range(-14, 14))); if batterie.n <= 0: batterie.m.queue_free(); batterie = {}
	_leergut(dt)
func _drin(dt: float) -> void:
	var P: Vector2 = s._p() - o; nahe = {}; var bd := 1.5
	for p in plaetze: var d := P.distance_to(p.p); if d < bd: bd = d; nahe = p
	marke.visible = nahe.size() > 0
	if nahe: marke.position = Vector3(nahe.p.x, nahe.y + 0.75, nahe.p.y); marke.text = "KASSE\n%s" % ("%d Bananen" % preis() if korb.size() else "Dein Korb ist leer") if nahe.id == "kasse" else "PFANDAUTOMAT\n%s" % ("%d Flaschen" % pfand if pfand else "Bring Leergut vom Festival mit") if nahe.id == "pfand" else "%s\n%d Bananen" % [WARE[nahe.id].n, WARE[nahe.id].p]; marke.modulate = Bau.GELB if not WARE.has(nahe.id) else Color("#" + WARE[nahe.id].f).lightened(0.35)
	for a in kassierer:
		if piept > 0: a.arms(-1.1 + sin(s.beat * 6) * 0.4, 0.5, -1.0 - sin(s.beat * 6) * 0.4, 0.5); a.elbow(0.8, 0.8)
		else: a.run(0, 0)
	for k in kunden:
		var a: Affe = k.o; var d: Vector2 = k.zu - Vector2(k.x, k.z)
		if k.warte > 0: k.warte -= dt; a.arms(-1.2, 0.4, -0.2, 0.4); a.elbow(0.7 + sin(s.beat + k.ph) * 0.2, 0.2)
		elif d.length() < 0.5: k.zu = _frei(); k.warte = randf_range(2, 6); a.run(0, 0)
		else:
			var v := d.normalized() * 1.3 * dt; var q := schiebe(k.x + o.x + v.x, k.z + o.y + v.y, 0.4); if q.z > 0.02: k.fest = k.get("fest", 0.0) + dt; if k.fest > 1.2: k.zu = _frei(); k.fest = 0.0
			k.x = q.x - o.x; k.z = q.y - o.y; k.a = lerp_angle(k.a, atan2(v.x, v.y), minf(1, dt * 6)); k.ph += dt * 3; a.run(k.ph, 0.4)
		a.position = Vector3(k.x, 0, k.z); a.rotation.y = k.a
var lt := 0.0
func _leergut(dt: float) -> void: # Pfandflaschen liegen auf dem Festival und am Camp
	var P: Vector2 = s._p(); lt -= dt
	if lt <= 0 and P.length() < 320 and leer.size() < 16:
		lt = 0.6; var a := randf() * TAU; var p := P + Vector2(sin(a), cos(a)) * randf_range(9, 45)
		if (p.length() < 240) and Geo.push(p.x, p.y, 0.6).z < 0.01 and s.stosse(p.x, p.y, 0.6).z < 0.01: var q := Quader.new(); var f: String = ["3a7a3a", "6a3a14", "c8e0ec"].pick_random(); q.rohr(Vector3(0, 0, 0), Vector3(0, 0.3, 0), 0.075, 0.075, f, 0.1, 10); q.rohr(Vector3(0, 0.3, 0), Vector3(0, 0.48, 0), 0.07, 0.028, f, 0.1, 10); q.kiste(Vector3(0.155, 0.12, 0.155), Vector3(0, 0.17, 0), "ffb80a", 0.5, 0.6); var m := q.bau(70); m.position = Vector3(p.x, Geo.ground(p.x, p.y) + 0.1, p.y); m.scale = Vector3.ONE * 1.5; m.rotation.z = 1.35 if randf() < 0.6 else 0.0; m.rotation.y = randf() * 6; add_child(m); leer.append({m = m, p = p})
	for e: Dictionary in leer.duplicate():
		var d: float = P.distance_to(e.p); if d < 1.5 and s.me.y < 1.5 and not s.auto: pfand += 1; s.ton.fx("dose"); s.ui.plus("+1 Pfand (%d)" % pfand); e.m.queue_free(); leer.erase(e)
		elif d > 70: e.m.queue_free(); leer.erase(e)
