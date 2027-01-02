class_name Gassen extends Node3D
# Belebt den Ort: Geschaefte an echten Hauswaenden (eigene Namen), Wimpelketten, Hecken, Mauern, Strassenschilder. Planung: tools/gassen.gd
# n: Name, f: Farbe, g: was es gibt, p: Preis, w: Wirkung (wie in laden.gd), innen: Bild im Schaufenster
const ARTEN := {
	"cafe": {n = ["CAFÉ BANANE", "CAFÉ LAVATROPFEN", "BIMS & BOHNE", "KAFFEEKRATER", "CAFÉ WUNDERAFFE"], f = "7a3e1c", g = "Kaffee", p = 2, w = "kaffee"}, "eis": {n = ["EISDIELE MAGMA", "EIS-AFFE"], f = "e86a9a", g = "Eis", p = 1, w = "brot"},
	"imbiss": {n = ["DÖNER DSCHUNGEL", "LAVAGRILL", "HÄHNCHEN HORST", "POMMES PRIMAT"], f = "c0301c", g = "Döner", p = 3, w = "wurst"}, "pizza": {n = ["PIZZERIA VULKANO"], f = "1a6a34", g = "Pizza", p = 4, w = "wurst"},
	"friseur": {n = ["KOPFGORILLA", "BART & BASS", "SALON MÄHNE", "SCHNITTAFFE", "HAARVULKAN", "LOCKE & LAVA"], f = "1c1c22", g = "Neuer Look", p = 5, w = "look"}, "kiosk": {n = ["SPÄTI NACHTAFFE", "KIOSK 11. JUNI"], f = "d9a400", g = "Mate", p = 3, w = "mate"},
	"blumen": {n = ["BLUMEN LIANE", "GRÜNER DAUMEN"], f = "2a7a4a", g = "Blumen", p = 2, w = "blumen"}, "kneipe": {n = ["ZUR LAVAGRUBE", "BASALTSTUBE", "ZUM GOLDENEN AFFEN", "BIMSKELLER", "RATSAFFE", "TANDOORI TROMMEL", "PENSION PRIMAT", "KRATERBLICK", "ZUM GAMBRINUS"], f = "5a2a14", g = "Basaltbräu", p = 3, w = "bier"},
	"mode": {n = ["SECONDHAND PELZ", "MODE MONA", "AFFENSTOLZ", "GLITZERFELL", "HERR SILBERRÜCKEN", "TANZFLÄCHE"], f = "3a3a7a", g = "Neuer Look", p = 5, w = "look"}, "platten": {n = ["PLATTENLADEN RILLE", "GALERIE GROOVE"], f = "17171b", g = "Mixtape", p = 4, w = "energy"},
	"rad": {n = ["RAD & AFFE", "FLIESEN-FRITZ"], f = "1f5aa8", g = "Reifenöl", p = 3, w = "kaffee"}, "apo": {n = ["APOTHEKE ZUM AFFEN", "SANITÄTSAFFE"], f = "b01018", g = "Salbe", p = 3, w = "wasser"}, "buch": {n = ["BUCHAFFE", "PAPIER & STIFT", "VULKANLADEN"], f = "6a2a4a", g = "Comic", p = 2, w = "xp"},
	"metzger": {n = ["METZGEREI BASALT"], f = "8a1a1a", g = "Fleischwurst", p = 2, w = "obst"}, "bank": {n = ["BANANENBANK", "KOKOSKASSE"], f = "0e3a6a", g = "Zinsen", p = 0, w = "zins"}, "musik": {n = ["MUSIKHAUS BASSLINE", "HÖR MAL HIN"], f = "2a2a30", g = "Hörprobe", p = 1, w = "energy"},
	"tattoo": {n = ["NADEL & BASS"], f = "2a1a2a", g = "Glücksaffe", p = 6, w = "bier"}, "optik": {n = ["OPTIK WEITBLICK", "GOLDZAHN", "JUWEL & UHR", "LAPILLI"], f = "1a7a8a", g = "Sonnenbrille", p = 5, w = "brille"}, "spiel": {n = ["SPIELHALLE LEVEL 2", "SPIELZEUGKISTE"], f = "5a1a9a", g = "Glücksspiel", p = 5, w = "glueck"}, "reise": {n = ["REISEBÜRO FERNWEH", "POSTAFFE", "FAHRSCHULE VOLLGAS", "MAKLER MAKAK", "SICHER & CO"], f = "e07a10", g = "Ticket", p = 4, w = "reise"}}
var s: Node; var bus: Bus; var L := []; var je := {}; var kacheln := {}; var vorplatz: Vorplatz; var zeichen: Wahrzeichen; var nahe := {}; var belebt := false; var zins := 0.0; var T0 := 0.0
func _init(spiel: Node) -> void:
	s = spiel; var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/gassen.json")); var zahl := {}
	for l: Array in D.laeden:
		var n := Vector2(sin(l[2]), cos(l[2])); var A: Dictionary = ARTEN[l[6]]; var i: int = zahl.get(l[6], 0); zahl[l[6]] = i + 1; var p := Vector2(l[0], l[1]); var seite := -1.0 if (int(absf(l[0]) * 7) % 2) else 1.0
		var tuer: Vector2 = p + Vector2(n.y, -n.x) * seite * (l[3] / 2 - 1.15); var d := {p = p, n = n, w = l[2], b = l[3], h = l[4], art = l[6], A = A, name = A.n[i % A.n.size()], tuer = tuer, seite = seite, nr = i}
		L.append(d); _zu(p).laeden.append(d); _koerper(d)
	for k: Array in D.ketten: _zu(Vector2(k[0], k[1])).ketten.append(k)
	_laser()
	for t: Array in D.schilder: _zu(Vector2(t[0], t[1])).schilder.append(t)
	var M: Array = D.moebel
	for i in range(0, M.size(), 4):
		var p := Vector2(M[i], M[i + 1]); _zu(p).moebel.append([p, M[i + 2], int(M[i + 3])]); var gr: Vector2 = [Vector2(0.95, 0.4), Vector2.ZERO, Vector2(0.5, 0.5), Vector2(0.3, 0.25), Vector2(0.5, 0.25), Vector2(0.95, 0.6), Vector2(0.6, 0.6), Vector2(0.25, 0.25), Vector2(0.15, 0.15), Vector2(1.7, 0.7), Vector2(0.7, 0.1), Vector2(0.9, 0.75), Vector2(0.3, 0.2), Vector2(0.3, 0.2), Vector2(0.5, 0.45)][int(M[i + 3])]
		if gr.x > 0: _klotz(p, M[i + 2], gr, [0.8, 0.0, 0.75, 1.5, 1.3, 1.0, 3.3, 0.9, 0.9, 1.6, 1.8, 0.75, 1.6, 1.7, 0.7][int(M[i + 3])])
	var meta: Dictionary = s.stadt.meta; var A: Array = D.autos
	for i in range(0, A.size(), 4): var k := "%d_%d" % [floori(A[i] / 256), floori(A[i + 1] / 256)]; if meta.has(k): meta[k].s.append([A[i], A[i + 1], A[i + 2], A[i + 3]])
	bus = Bus.new(s, D.bus); add_child(bus); var da := {}
	for h: Dictionary in bus.halte: if not da.has(h.p): da[h.p] = true; _zu(h.p).halte.append(h); if h.haus: var v := Vector2(cos(h.w), -sin(h.w)); var n := Vector2(sin(h.w), cos(h.w)); _klotz(h.p + v * 2.2 - n * 1.55, h.w, Vector2(1.7, 0.12), 2.5)
	vorplatz = Vorplatz.new(self); add_child(vorplatz); zeichen = Wahrzeichen.new(s); add_child(zeichen)
	s.stadt.gebaut.connect(_kommt); s.stadt.weg_damit.connect(_geht)
	for k: Vector2i in s.stadt.teile: _kommt(k, [])
func _zu(p: Vector2) -> Dictionary:
	var k := Vector2i((p / 256).floor()); if not je.has(k): je[k] = {laeden = [], ketten = [], hecken = [], schilder = [], moebel = [], halte = [], dach = []}
	return je[k]
func _klotz(p: Vector2, w: float, gr: Vector2, h: float) -> void: var v := Vector2(cos(w), -sin(w)) * gr.x; var n := Vector2(sin(w), cos(w)) * gr.y; Geo.koerper(p, h, Geo.ground(p.x, p.y), [p + v + n, p + v - n, p - v - n, p - v + n])
func _koerper(d: Dictionary) -> void: # Tische, Kuebel und Aufsteller
	for t: Vector2 in _moebel(d): var p: Vector2 = d.p + Vector2(d.n.y, -d.n.x) * t.x + d.n * t.y; Geo.koerper(p, 0.8, Geo.ground(p.x, p.y), [p + Vector2(0.4, 0), p + Vector2(0, 0.4), p - Vector2(0.4, 0), p - Vector2(0, 0.4)])
func _moebel(d: Dictionary) -> Array: # Ort je Moebelstueck: laengs der Wand (von der Tuer weg), davor
	var x: float = -d.seite; if d.art in ["cafe", "eis", "kneipe", "imbiss", "pizza"]: return [Vector2(x * (d.b / 2 - 0.9), 2.0), Vector2(x * (d.b / 2 - 3.1), 2.0)] if d.b > 6 else [Vector2(x * (d.b / 2 - 1.0), 2.0)]
	return [Vector2(x * (d.b / 2 - 0.3), 0.75)]
func _geht(k: Vector2i) -> void: if kacheln.has(k): kacheln[k].queue_free(); kacheln.erase(k)
func _kommt(k: Vector2i, _spots: Array) -> void: # in kleinen Schritten, damit nichts ruckelt
	if not je.has(k) or kacheln.has(k): return
	var g := Node3D.new(); add_child(g); kacheln[k] = g; var E: Dictionary = je[k]; var st: Stadt = s.stadt; var q := Quader.new(); var q2 := Quader.new(); var q3 := Quader.new()
	for d: Dictionary in E.laeden: st.arbeit.append([k, func() -> void: _laden(g, q, d)]); st.arbeit.append([k, func() -> void: _vor(q, d)])
	if E.laeden.size(): st.arbeit.append([k, func() -> void: var o := q.bau(420); g.add_child(o)])
	if E.laeden.size() and st.teile.has(k): # Schaufenster werfen nachts Licht auf den Gehweg
		var li := PackedVector3Array(); var fa := []; for d: Dictionary in E.laeden: var p: Vector2 = d.p + d.n * 1.9; li.append(Vector3(p.x, Geo.ground(p.x, p.y) + 3.1, p.y)); fa.append(Bau.lin(NEON[d.nr % NEON.size()]) * 1.5 + Color(0.35, 0.22, 0.1))
		var ln := Node3D.new(); ln.set_meta("licht", li); ln.set_meta("kraft", 0.36); ln.set_meta("farbe", fa); g.add_child(ln); st.teile[k].nacht.append(ln)
	for i in range(0, E.hecken.size(), 24): st.arbeit.append([k, func() -> void: for h: Array in E.hecken.slice(i, i + 24): _hecke(q2, h)])
	if E.hecken.size(): st.arbeit.append([k, func() -> void: var o := q2.bau([300, 380, 520][s.stufe], s.stufe > 1); g.add_child(o)])
	if E.hecken.size() and Natur.da(): # in Stuecken von 64 m, damit weit weg nichts gezeichnet wird
		var fe := {}
		for h: Array in E.hecken: if h[3] == 0: var f := Vector2i((h[0] / 64).floor()); if not fe.has(f): fe[f] = []
		for h: Array in E.hecken: if h[3] == 0: fe[Vector2i((h[0] / 64).floor())].append(h)
		for f: Vector2i in fe: st.arbeit.append([k, func() -> void: var o := Natur.hecken(fe[f].map(func(h: Array) -> Array: return [_heckenlage(h), h[2], h[4], h[5]]), s.stufe); if o: g.add_child(o)])
	var alt: Array = E.moebel; if Moebel.da(): alt = []; var neu := {}; _gescannt(E, neu, alt); st.arbeit.append([k, func() -> void: Moebel.setze(g, neu, [70.0, 110.0, 180.0][s.stufe] * Himmel.mal(1.6)); _gruen(g, neu)])
	for i in range(0, alt.size(), 12): st.arbeit.append([k, func() -> void: for m: Array in alt.slice(i, i + 12): _moebelstueck(g, q3, m)])
	for h: Dictionary in E.halte: st.arbeit.append([k, func() -> void: _haltestelle(g, q3, h)])
	if E.moebel.size() + E.halte.size(): st.arbeit.append([k, func() -> void: if q3.V.size(): var o := q3.bau([160, 230, 320][s.stufe], s.stufe > 1); g.add_child(o)])
	var q4 := Quader.new(); for i in range(0, E.dach.size(), 24): st.arbeit.append([k, func() -> void: for d: Array in E.dach.slice(i, i + 24): _dachding(q4, d)])
	if E.dach.size(): st.arbeit.append([k, func() -> void: var o := q4.bau([260, 420, 640][s.stufe], s.stufe > 1); g.add_child(o)])
	if E.schilder.size(): st.arbeit.append([k, func() -> void: _tafeln(g, E.schilder)])
	if E.ketten.size(): st.arbeit.append([k, func() -> void: _wimpel(g, k, E.ketten)])
func _lage(d: Dictionary) -> Transform3D: var p: Vector2 = d.p + d.n; return Transform3D(Basis(Vector3.UP, d.w), Vector3(d.p.x, Geo.ground(p.x, p.y), d.p.y))
func _fenster(q: Quader, x0: float, x1: float, y0: float, y1: float, sorte: int, zufall: int) -> void: # ein Schaufenster mit Rahmen
	var m := (x0 + x1) / 2; var w := x1 - x0; q.kiste(Vector3(w, y1 - y0, 0.06), Vector3(m, (y0 + y1) / 2, 0.13), "%02x%02x40" % [sorte, zufall % 200], 0.06, 0, 6)
	for y: float in [y0, y1]: q.kiste(Vector3(w, 0.08, 0.14), Vector3(m, y, 0.16), "e4e2dc", 0.4)
	var n := maxi(1, roundi(w / 1.7)); for i in n + 1: q.kiste(Vector3(0.07, y1 - y0, 0.14), Vector3(lerpf(x0, x1, i / float(n)), (y0 + y1) / 2, 0.16), "e4e2dc", 0.4)
func _laden(g: Node3D, q: Quader, d: Dictionary) -> void:
	var T := _lage(d); q.T = T; var b: float = d.b; var f: String = d.A.f; var x := b / 2; var so := ARTEN.keys().find(d.art); var z := int(absf(d.p.x * 3 + d.p.y)); var te: float = d.seite * (x - 1.15); var hell := Color(f).lightened(0.25).to_html(false)
	q.kiste(Vector3(b, 0.78, 0.36), Vector3(0, 3.42, 0.18), f, 0.5); q.kiste(Vector3(b + 0.16, 0.09, 0.5), Vector3(0, 3.85, 0.22), hell, 0.4); q.kiste(Vector3(b - 0.5, 0.05, 0.1), Vector3(0, 2.99, 0.32), "fff0cc", 0.3, 1.6)
	for e: float in [-x + 0.17, x - 0.17, te - d.seite * 0.75]: q.kiste(Vector3(0.34 if absf(e) > x - 0.3 else 0.2, 3.7, 0.28), Vector3(e, 1.35, 0.14), f if d.nr % 2 == 0 else "d8d2c4", 0.55)
	var a: float = -d.seite * (x - 0.34); var c: float = te - d.seite * 0.85; q.kiste(Vector3(absf(c - a), 1.15, 0.24), Vector3((a + c) / 2, -0.1, 0.12), "4a4844", 0.9, 0, 8); _fenster(q, minf(a, c), maxf(a, c), 0.5, 2.92, so, z)
	q.kiste(Vector3(1.24, 2.25, 0.06), Vector3(te, 1.2, 0.1), "%02x%02x40" % [so, (z + 9) % 200], 0.06, 0, 6); q.kiste(Vector3(1.24, 0.66, 0.05), Vector3(te, 2.62, 0.1), "%02x%02x40" % [so, z % 90], 0.06, 0, 6)
	for e: float in [-0.6, 0.6]: q.kiste(Vector3(0.09, 2.9, 0.12), Vector3(te + e, 1.5, 0.15), hell, 0.4)
	for y: float in [0.1, 2.32]: q.kiste(Vector3(1.2, 0.1, 0.12), Vector3(te, y, 0.15), hell, 0.4)
	q.stab(Vector3(te - d.seite * 0.42, 0.85, 0.24), Vector3(te - d.seite * 0.42, 1.45, 0.24), 0.045, "e8e8ea", 0.2); q.kiste(Vector3(1.4, 0.7, 0.7), Vector3(te, -0.29, 0.35), "77756f", 0.9, 0, 2)
	if d.art in ["cafe", "eis", "blumen", "imbiss", "metzger", "pizza", "kiosk", "kneipe"]: # Markise mit Streifen
		var n := maxi(4, int(b / 0.55)); var m := Basis(Vector3.RIGHT, 0.42)
		for i in n: var fa := f if i % 2 else "f2ecdf"; var px := lerpf(-x + 0.2, x - 0.2, (i + 0.5) / n); q.kiste(Vector3((b - 0.4) / n, 0.04, 1.75), Vector3(px, 2.72, 1.12), fa, 0.85, 0, 0, m); q.kiste(Vector3((b - 0.4) / n, 0.24, 0.03), Vector3(px, 2.24, 1.92), fa, 0.85)
	else: # Ausleger mit eigenem Zeichen
		var e: float = -d.seite * (x - 0.3); q.stab(Vector3(e, 3.95, 0.1), Vector3(e, 3.95, 1.3), 0.05, "2a2a2e"); q.kiste(Vector3(0.1, 0.85, 0.85), Vector3(e, 3.4, 0.85), f, 0.4, 0.25); q.kiste(Vector3(0.12, 0.42, 0.42), Vector3(e, 3.4, 0.85), "ffb80a" if d.nr % 2 == 0 else "f6efe4", 0.4, 0.5, 0, Basis(Vector3.RIGHT, PI / 4))
	var l := Label3D.new(); l.text = d.name; l.font = Bau.schrift; l.font_size = 72; l.outline_size = 0; l.pixel_size = minf((b - 0.8) / Bau.schrift.get_string_size(d.name, 0, -1, 72).x, 0.0068); l.modulate = Bau.WEISS; l.shaded = false; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; l.visibility_range_end = 150; l.transform = T * Transform3D(Basis(), Vector3(0, 3.42, 0.38)); g.add_child(l)
	_neon(g, q, d, T)
const NEON := [Color("#ff2a8a"), Color("#18d8ff"), Color("#ffb020"), Color("#8a4aff"), Color("#30ff9a"), Color("#ff4a20")]
const WORT := {"cafe": "CAFE", "eis": "EIS", "imbiss": "GRILL", "pizza": "PIZZA", "friseur": "HAAR", "kiosk": "MATE", "blumen": "FLORA", "kneipe": "BAR", "mode": "STYLE", "platten": "VINYL", "rad": "RAD", "apo": "APO", "buch": "BUCH", "metzger": "WURST", "bank": "GELD", "musik": "BASS", "tattoo": "TATTOO", "optik": "OPTIK", "spiel": "ARCADE", "reise": "LOS"}
func _neon(g: Node3D, q: Quader, d: Dictionary, T: Transform3D) -> void: # senkrechtes Neonschild ueber dem Laden
	var w: String = WORT.get(d.art, "AFFE"); var c: Color = NEON[d.nr % NEON.size()]; var hx := c.to_html(false); var h := w.length() * 0.52 + 0.3; var x: float = d.seite * (d.b / 2 - 0.35); var y := 4.15; var zm := 0.72
	q.kiste(Vector3(0.16, h, 0.72), Vector3(x, y + h / 2, zm), "101014", 0.35); for e: float in [0.4, h - 0.4]: q.kiste(Vector3(0.05, 0.05, 0.4), Vector3(x, y + e, 0.2), "2a2a2e", 0.4)
	for e: float in [-0.11, 0.11]:
		for z: float in [zm - 0.33, zm + 0.33]: q.kiste(Vector3(0.03, h - 0.06, 0.035), Vector3(x + e, y + h / 2, z), hx, 0.2, 2.6)
		for v: float in [0.03, h - 0.03]: q.kiste(Vector3(0.03, 0.035, 0.68), Vector3(x + e, y + v, zm), hx, 0.2, 2.6)
		var l := Label3D.new(); l.text = "\n".join(w.split("")); l.font = Bau.schrift; l.font_size = 64; l.line_spacing = -22; l.outline_size = 0; l.pixel_size = 0.0062; l.modulate = Color(c.r * 1.9 + 0.25, c.g * 1.9 + 0.25, c.b * 1.9 + 0.25); l.shaded = false; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; l.visibility_range_end = 110; l.transform = T * Transform3D(Basis(Vector3.UP, signf(e) * PI / 2), Vector3(x + e * 0.8, y + h / 2, zm)); g.add_child(l)
func _vor(q: Quader, d: Dictionary) -> void: # was auf dem Gehweg steht
	var T := _lage(d); q.T = T; var f: String = d.A.f; var i := 0
	for t: Vector2 in _moebel(d):
		var w: Vector3 = T * Vector3(t.x, 0, t.y); var o := Vector3(t.x, Geo.ground(w.x, w.z) - T.origin.y, t.y); i += 1
		if d.art in ["cafe", "eis", "pizza", "kneipe"] and Moebel.da(): pass # kommt aus _gescannt
		elif d.art in ["cafe", "eis", "pizza", "kneipe"]:
			q.rohr(o, o + Vector3(0, 0.72, 0), 0.04, 0.04, "2a2a2e", 0.4, 8); q.rohr(o + Vector3(0, 0.72, 0), o + Vector3(0, 0.76, 0), 0.42, 0.42, "d8cbb0" if d.art != "kneipe" else "6a4526", 0.5, 14); q.rohr(o, o + Vector3(0, 0.03, 0), 0.26, 0.24, "2a2a2e", 0.5, 10)
			for e: float in [-0.75, 0.75]: var r := o + Vector3(e, 0, 0.05); q.kiste(Vector3(0.44, 0.05, 0.44), r + Vector3(0, 0.46, 0), f, 0.6); q.kiste(Vector3(0.05, 0.5, 0.42), r + Vector3(signf(e) * 0.22, 0.72, 0), f, 0.6); for u: Vector2 in [Vector2(-0.18, -0.18), Vector2(0.18, -0.18), Vector2(-0.18, 0.18), Vector2(0.18, 0.18)]: q.stab(r + Vector3(u.x, 0, u.y), r + Vector3(u.x, 0.45, u.y), 0.03, "b8bec4")
			q.rohr(o + Vector3(0.1, 0.76, 0.1), o + Vector3(0.1, 0.87, 0.1), 0.035, 0.045, "ffffff", 0.3, 8); q.rohr(o + Vector3(-0.12, 0.76, -0.05), o + Vector3(-0.12, 0.92, -0.05), 0.035, 0.04, ["ffb80a", "e86a9a", "c0301c"][i % 3], 0.2, 8)
		elif d.art == "imbiss": q.rohr(o, o + Vector3(0, 1.08, 0), 0.05, 0.05, "8a9096", 0.3, 8); q.rohr(o + Vector3(0, 1.08, 0), o + Vector3(0, 1.12, 0), 0.36, 0.36, "e8e8ea", 0.3, 14); q.rohr(o, o + Vector3(0, 0.04, 0), 0.3, 0.28, "4a4c50", 0.5, 12)
		elif d.art == "blumen":
			for u in 7: var r := o + Vector3((u % 4) * 0.36 * d.seite, 0, (u / 4) * 0.42 - 0.15); q.rohr(r, r + Vector3(0, 0.34, 0), 0.12, 0.16, "8a9096", 0.4, 9); for y in 5: var h := r + Vector3(sin(y * 2.4 + u) * 0.1, 0.44 + (y % 3) * 0.07, cos(y * 2.4 + u) * 0.1); q.kiste(Vector3(0.13, 0.12, 0.13), h, ["ff4a6a", "ffd020", "ff7ad0", "f6efe4", "b060ff", "ff7a20", "40a040"][(u + y) % 7], 0.9, 0, 0, Basis(Vector3.UP, y))
		elif d.art == "rad":
			for u in 3: _rad(q, o + Vector3(u * 0.62 * d.seite, 0, 0.3), ["c0301c", "1f5aa8", "2a7a4a"][u])
		elif d.art == "platten" or d.art == "buch" or d.art == "mode": q.kiste(Vector3(0.8, 0.5, 0.55), o + Vector3(0, 0.55, 0), "7a5230", 0.8, 0, 3); for u in 9: q.kiste(Vector3(0.05, 0.36, 0.42), o + Vector3(-0.32 + u * 0.08, 0.72, 0), ["c0301c", "ffb80a", "1f5aa8", "f6efe4", "2a7a4a"][u % 5], 0.5)
		else: # Buchsbaum im Kuebel
			q.rohr(o, o + Vector3(0, 0.45, 0), 0.24, 0.32, "4a4844", 0.9, 12); for u in 3: q.kiste(Vector3(0.52 - u * 0.09, 0.4, 0.52 - u * 0.09), o + Vector3(0, 0.62 + u * 0.33, 0), "2a5a24", 0.95, 0, 7, Basis(Vector3.UP, u * 0.7))
	var te := Vector3(d.seite * (d.b / 2 + 0.55), 0, 1.0); q.kiste(Vector3(0.6, 0.95, 0.04), te + Vector3(0, 0.48, 0.13), "2a2a2e", 0.7, 0, 0, Basis(Vector3.RIGHT, -0.2)); q.kiste(Vector3(0.6, 0.95, 0.04), te + Vector3(0, 0.48, -0.13), "2a2a2e", 0.7, 0, 0, Basis(Vector3.RIGHT, 0.2)); q.kiste(Vector3(0.44, 0.2, 0.05), te + Vector3(0, 0.72, 0.1), f, 0.6, 0.2, 0, Basis(Vector3.RIGHT, -0.2)); q.kiste(Vector3(0.36, 0.05, 0.05), te + Vector3(0, 0.5, 0.15), "f6efe4", 0.6, 0, 0, Basis(Vector3.RIGHT, -0.2))
func _rad(q: Quader, o: Vector3, f: String) -> void: # Fahrrad, quer zur Wand
	for z: float in [-0.5, 0.5]:
		var m := o + Vector3(0, 0.34, z); for i in 12: var a := i * TAU / 12; var b := (i + 1) * TAU / 12; q.stab(m + Vector3(0, sin(a), cos(a)) * 0.33, m + Vector3(0, sin(b), cos(b)) * 0.33, 0.035, "17171b", 0.8)
	var t := o + Vector3(0, 0.38, -0.02); var sa := o + Vector3(0, 0.86, -0.18); var le := o + Vector3(0, 0.92, 0.36)
	for p: Array in [[t, sa], [t, le], [sa + Vector3(0, -0.12, 0), le + Vector3(0, -0.1, 0)], [t, o + Vector3(0, 0.34, -0.5)], [o + Vector3(0, 0.34, 0.5), le]]: q.stab(p[0], p[1], 0.04, f, 0.3)
	q.kiste(Vector3(0.14, 0.06, 0.26), sa + Vector3(0, 0.03, 0), "17171b", 0.8); q.stab(le + Vector3(-0.26, 0.06, 0), le + Vector3(0.26, 0.06, 0), 0.035, "17171b")
func _laser() -> void: # Hecken, Mauern und Dachaufbauten, wie der Laserscan sie gemessen hat
	var f := FileAccess.open("res://data/laser.bin", FileAccess.READ); var n := f.get_32(); var m := f.get_32(); var b := f.get_buffer(n * 8 + m * 10)
	for i in n:
		var o := i * 8; var p := Vector2(b.decode_s16(o), b.decode_s16(o + 2)) / 10; var w := b[o + 4] / 255.0 * PI; var l := b[o + 5] / 5.0; var h := b[o + 6] / 50.0; var br := (b[o + 7] & 127) / 50.0; var art := b[o + 7] >> 7
		_zu(p).hecken.append([p, w, l, art, h, br]); var v := Vector2(sin(w), cos(w)) * l / 2; var q := v.orthogonal().normalized() * maxf(0.14, br * 0.42); Geo.koerper(p, h * 0.93, Geo.ground(p.x, p.y), [p + v + q, p + v - q, p - v - q, p - v + q])
	for i in m: var o := n * 8 + i * 10; var p := Vector2(b.decode_s16(o), b.decode_s16(o + 2)) / 10; _zu(p).dach.append([p, b.decode_s16(o + 4) / 10.0, b[o + 6] / 50.0, b[o + 7] / 255.0 * TAU, b[o + 8] / 20.0, b[o + 9] / 20.0])
func _heckenlage(h: Array) -> Transform3D: var p: Vector2 = h[0]; var v: Vector2 = Vector2(sin(h[1]), cos(h[1])) * h[2] / 2; var a := Geo.ground(p.x - v.x, p.y - v.y); var b := Geo.ground(p.x + v.x, p.y + v.y); return Transform3D(Basis(Vector3.UP, h[1]) * Basis(Vector3.RIGHT, -atan2(b - a, h[2])), Vector3(p.x, (a + b) / 2, p.y))
func _hecke(q: Quader, h: Array) -> void:
	var p: Vector2 = h[0]; var v: Vector2 = Vector2(sin(h[1]), cos(h[1])) * h[2] / 2; var a := Geo.ground(p.x - v.x, p.y - v.y); var b := Geo.ground(p.x + v.x, p.y + v.y); q.T = Transform3D(Basis(Vector3.UP, h[1]) * Basis(Vector3.RIGHT, -atan2(b - a, h[2])), Vector3(p.x, (a + b) / 2, p.y)); var l: float = h[2]; var y: float = h[4]; var br: float = h[5]; var z := int(absf(p.x * 3 + p.y * 7))
	if h[3] == 0: q.hecke(l, y, br, (["33481f", "3a4e22", "2e421c"] if Natur.da() and Himmel.stark() else ["3e5e20", "4c6826", "35541e"])[z % 3], z, s.stufe > 0 and not Natur.da())
	elif y > 1.35 and z % 3 == 0: # Sichtschutz aus Holz
		q.kiste(Vector3(0.05, y - 0.05, l), Vector3(0, y / 2 + 0.02, 0), "8a6238", 0.9, 0, 3); for i in int(l / 1.8) + 1: q.kiste(Vector3(0.1, y + 0.1, 0.1), Vector3(0, y / 2, -l / 2 + minf(l, i * 1.8)), "5a3f22", 0.9)
	else:
		var f: String = ["5a5854", "d8d0c0", "8a8378"][z % 3]; q.kiste(Vector3(maxf(0.26, br * 0.6), y + 0.3, l), Vector3(0, y / 2 - 0.2, 0), f, 0.95, 0, 2 if z % 3 == 1 else 8); q.kiste(Vector3(maxf(0.36, br * 0.6 + 0.1), 0.08, l + 0.06), Vector3(0, y - 0.03, 0), "4a4947", 0.9, 0, 2)
static func _dach_da(p: Vector2, unten: float) -> bool: # steht hier wirklich ein Haus, das bis dort hinauf reicht?
	for id: int in Geo.cells.get(Vector2i(floori(p.x / Geo.CS), floori(p.y / Geo.CS)), PackedInt32Array()): var o: int = Geo.bo[id]; if Geo.inside(o, p.x, p.y) and Geo.B[o + 3] + Geo.B[o + 2] > unten - 0.6: return true
	return false
func _dachding(q: Quader, d: Array) -> void: # Schornstein oder Gaube an gemessener Stelle und Hoehe
	if not _dach_da(d[0], d[1] - d[2] - 0.5): return
	var p: Vector2 = d[0]; var t: float = d[1]; var h: float = d[2]; q.T = Transform3D(Basis(Vector3.UP, d[3]), Vector3(p.x, t, p.y)); var z := int(absf(p.x * 3 + p.y * 7))
	if d[4] == 0: q.kiste(Vector3(0.52, h + 0.5, 0.6), Vector3(0, -(h + 0.5) / 2, 0), ["6a3a2a", "4a4644", "7a5a48"][z % 3], 0.9, 0, 8); q.kiste(Vector3(0.62, 0.08, 0.7), Vector3(0, 0, 0), "3a3836", 0.8); q.rohr(Vector3(0, 0, 0), Vector3(0, 0.2, 0), 0.12, 0.1, "7a4a36", 0.8, 8); return
	var b: float = d[4]; var e: float = d[5]; var wand: String = ["e8e2d4", "d8d0c0", "3e3e44", "b8a890"][z % 4]; q.kiste(Vector3(b, h + 0.5, e), Vector3(0, -(h + 0.5) / 2 - 0.12, 0), wand, 0.9, 0, 2); q.kiste(Vector3(b + 0.4, 0.14, e + 0.5), Vector3(0, -0.05, 0.08), "3a3a40", 0.8, 0, 0, Basis(Vector3.RIGHT, 0.08))
	var n := maxi(1, int(b / 1.6)); var fh := minf(1.15, h * 0.75)
	if fh > 0.45: for i in n: var x := (i + 0.5) / n * b - b / 2; q.kiste(Vector3(minf(1.1, b / n - 0.25), fh, 0.05), Vector3(x, -0.2 - fh / 2, e / 2 + 0.01), "f2f0ea", 0.4); q.kiste(Vector3(minf(1.1, b / n - 0.25) - 0.14, fh - 0.14, 0.06), Vector3(x, -0.2 - fh / 2, e / 2 + 0.02), "18222c", 0.06)
func _tafeln(g: Node3D, S: Array) -> void: # blaue Strassenschilder mit den echten Namen
	var q := Quader.new()
	for t: Array in S:
		var o := Vector3(t[0], Geo.ground(t[0], t[1]), t[1]); q.T = Transform3D(Basis(), o); q.stab(Vector3(0, -0.2, 0), Vector3(0, 2.95, 0), 0.07, "9aa0a6", 0.35)
		for i in 2:
			var w: float = t[2 + i * 2]; var name_: String = t[3 + i * 2]; var br := clampf(Bau.schrift.get_string_size(name_, 0, -1, 32).x * 0.0052 + 0.2, 0.8, 2.6); var B := Basis(Vector3.UP, w - PI / 2); var m := B * Vector3(br / 2 + 0.05, 0, 0) + Vector3(0, 2.75 - i * 0.36, 0); q.kiste(Vector3(br + 0.05, 0.33, 0.025), m, "f4f4f0", 0.4, 0, 0, B); q.kiste(Vector3(br, 0.28, 0.035), m, "143c8c", 0.4, 0.15, 0, B)
			for e in 2: var l := Label3D.new(); l.text = name_; l.font_size = 40; l.outline_size = 0; l.pixel_size = (br - 0.14) / maxf(1, ThemeDB.fallback_font.get_string_size(name_, 0, -1, 40).x); l.pixel_size = minf(l.pixel_size, 0.0052); l.shaded = false; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; l.visibility_range_end = 45; l.transform = Transform3D(B * Basis(Vector3.UP, e * PI), o + m + B * Vector3(0, 0, 0.024 * (1 - e * 2))); g.add_child(l)
	g.add_child(q.bau(200, false))
func _gescannt(E: Dictionary, neu: Dictionary, alt: Array) -> void: # verteilt die Moebel: gescanntes Modell, wo es eins gibt, sonst das gebaute
	var dazu := func(n: String, p: Vector2, w: float, v := Vector3.ZERO, gr := 1.0) -> void:
		var q := p + Vector2(cos(w) * v.x + sin(w) * v.z, -sin(w) * v.x + cos(w) * v.z); if not neu.has(n): neu[n] = []
		neu[n].append(Transform3D(Basis(Vector3.UP, w).scaled(Vector3.ONE * gr), Vector3(q.x, Geo.ground(q.x, q.y) + v.y, q.y)))
	for m: Array in E.moebel:
		var p: Vector2 = m[0]; var w: float = m[1]; var z := int(absf(p.x * 7 + p.y * 3))
		match m[2]:
			0: dazu.call("bank", p, w); dazu.call("tonne", p, w + 0.4, Vector3(-1.5, 0, 0).rotated(Vector3.UP, -0.4), 0.9)
			2: dazu.call("kuebel" if z % 2 else "kuebel2", p, w)
			4:
				dazu.call("kasten" if z % 3 else "kasten2", p, w); if z % 5 == 0: dazu.call("sack", p, w + z, Vector3(0.9, 0, 0.1).rotated(Vector3.UP, -z))
			7: dazu.call("tonne", p, w, Vector3.ZERO, 0.9)
			14: dazu.call("fels1" if z % 2 else "fels2", p, w + z, Vector3(0, -0.15, 0), 0.6)
			_: alt.append(m)
	for d: Dictionary in E.laeden:
		if d.art in ["cafe", "eis", "pizza", "kneipe"]: for t: Vector2 in _moebel(d): dazu.call("tisch", d.p, d.w, Vector3(t.x, 0, t.y)); var l: Array = neu.tisch; l[-1].basis = l[-1].basis * Basis(Vector3.UP, PI / 2)
func _gruen(g: Node3D, neu: Dictionary) -> void: # Pflanzen in den Kuebeln
	var l := []; for n: String in ["kuebel", "kuebel2"]: for T: Transform3D in neu.get(n, []): l.append([Transform3D(T.basis * Basis(Vector3.UP, PI / 2), T.origin + Vector3(0, 0.34, 0)), 1.0 if n == "kuebel" else 0.72, 0.34, 0.26])
	if l.size() and Natur.da(): var o := Natur.hecken(l, s.stufe); if o: g.add_child(o)
func _moebelstueck(g: Node3D, q: Quader, m: Array) -> void:
	var p: Vector2 = m[0]; q.T = Transform3D(Basis(Vector3.UP, m[1]), Vector3(p.x, Geo.ground(p.x, p.y), p.y)); var z := int(absf(p.x * 7 + p.y * 3))
	match m[2]:
		0: bank(q, Vector3(0.1, 0, 0)); q.rohr(Vector3(-1.05, 0.25, 0), Vector3(-1.05, 0.85, 0), 0.2, 0.23, "3a4a3a", 0.5, 12); q.rohr(Vector3(-1.05, 0.85, 0), Vector3(-1.05, 0.88, 0), 0.25, 0.25, "17171b", 0.5, 12); q.stab(Vector3(-1.05, 0, -0.2), Vector3(-1.05, 1.0, -0.2), 0.06, "17171b")
		1: for i in 3: var o := Vector3((i - 1) * 1.5, -0.05, 0); q.rohr(o, o + Vector3(0, 0.92, 0), 0.06, 0.06, "2a2a2e", 0.4, 10); q.rohr(o + Vector3(0, 0.7, 0), o + Vector3(0, 0.8, 0), 0.065, 0.065, "f6efe4", 0.3, 10); q.rohr(o + Vector3(0, 0.92, 0), o + Vector3(0, 0.99, 0), 0.08, 0.03, "2a2a2e", 0.4, 10)
		2:
			q.kiste(Vector3(1.0, 0.5, 1.0), Vector3(0, 0.22, 0), "6e6c68", 0.9, 0, 8); q.kiste(Vector3(0.86, 0.06, 0.86), Vector3(0, 0.48, 0), "2a1c12", 0.95)
			if z % 3 == 0: q.rohr(Vector3(0, 0.4, 0), Vector3(0, 1.5, 0), 0.05, 0.04, "5a4028", 0.9, 8); for i in 3: q.kiste(Vector3(0.8, 0.75, 0.8), Vector3(0, 1.8, 0), "2a5a24", 0.95, 0, 7, Basis.from_euler(Vector3(i * 0.6, i * 1.1, i * 0.4)))
			else: for i in 16: var w := i * 2.4; var r := 0.09 * sqrt(i); q.kiste(Vector3(0.15, 0.13, 0.15), Vector3(cos(w) * r, 0.56 + (i % 3) * 0.05, sin(w) * r), ["ff4a6a", "ffd020", "f6efe4", "b060ff", "ff7a20", "2f7a2a", "2f7a2a"][(i + z) % 7], 0.9, 0, 0, Basis(Vector3.UP, w))
		3: q.stab(Vector3(0, 0, 0), Vector3(0, 0.75, 0), 0.09, "2a2a2e"); q.kiste(Vector3(0.52, 0.72, 0.4), Vector3(0, 1.08, 0), "f0b400", 0.4); q.kiste(Vector3(0.56, 0.08, 0.46), Vector3(0, 1.47, 0), "f0b400", 0.4); q.kiste(Vector3(0.36, 0.04, 0.03), Vector3(0, 1.28, 0.21), "17171b"); q.kiste(Vector3(0.3, 0.22, 0.02), Vector3(0, 1.0, 0.21), "f6efe4")
		4: q.kiste(Vector3(0.96, 1.2, 0.42), Vector3(0, 0.58, 0), "9a9c94", 0.8, 0, 2); q.kiste(Vector3(1.02, 0.06, 0.48), Vector3(0, 1.21, 0), "7a7c76", 0.8); q.kiste(Vector3(0.02, 1.1, 0.02), Vector3(0, 0.6, 0.22), "5a5c58"); q.kiste(Vector3(0.26, 0.2, 0.012), Vector3(-0.2, 0.85, 0.215), ["ffb80a", "c01a22", "17171b"][z % 3], 0.5); q.kiste(Vector3(0.15, 0.15, 0.014), Vector3(0.2, 0.62, 0.215), ["f6efe4", "38d6ff", "ff7ad0"][z % 3], 0.5, 0, 0, Basis(Vector3(0, 0, 1), 0.3))
		5: for i in 3: var x := (i - 1) * 0.75; q.stab(Vector3(x, 0, -0.4), Vector3(x, 0.8, -0.4), 0.05, "b8bec4"); q.stab(Vector3(x, 0, 0.4), Vector3(x, 0.8, 0.4), 0.05, "b8bec4"); q.stab(Vector3(x, 0.8, -0.42), Vector3(x, 0.8, 0.42), 0.05, "b8bec4"); if (z + i) % 3: _rad(q, Vector3(x + 0.18, 0, 0), ["c0301c", "1f5aa8", "2a7a4a", "e8e8e4", "17171b"][(z + i) % 5])
		6: saeule(g, q, z)
		7: q.rohr(Vector3(0, 0.2, 0), Vector3(0, 0.85, 0), 0.2, 0.23, "3a4a3a", 0.5, 12); q.rohr(Vector3(0, 0.85, 0), Vector3(0, 0.88, 0), 0.25, 0.25, "17171b", 0.5, 12); q.stab(Vector3(0, 0, -0.24), Vector3(0, 1.05, -0.24), 0.06, "17171b")
		8: q.rohr(Vector3(0, -0.1, 0), Vector3(0, 0.72, 0), 0.1, 0.1, "b01c1c", 0.4, 12); q.rohr(Vector3(0, 0.72, 0), Vector3(0, 0.86, 0), 0.13, 0.05, "b01c1c", 0.4, 12); q.rohr(Vector3(-0.2, 0.55, 0), Vector3(0.2, 0.55, 0), 0.06, 0.06, "d8d8d8", 0.3, 10); q.rohr(Vector3(0, 0.3, 0), Vector3(0, 0.36, 0), 0.115, 0.115, "f6efe4", 0.4, 12)
		9: for i in 3: var x := (i - 1) * 1.15; q.kiste(Vector3(1.05, 1.25, 1.2), Vector3(x, 0.65, 0), ["2a7a3a", "e8e6e0", "6a4a2a"][i], 0.45); q.kiste(Vector3(0.95, 0.3, 1.0), Vector3(x, 1.4, 0), ["2a7a3a", "e8e6e0", "6a4a2a"][i], 0.45); q.rohr(Vector3(x, 1.2, 0.58), Vector3(x, 1.2, 0.63), 0.16, 0.16, "101012", 0.7, 14)
		10:
			for e: float in [-0.6, 0.6]: q.stab(Vector3(e, 0, 0), Vector3(e, 1.9, 0), 0.08, "6a4526")
			q.kiste(Vector3(1.4, 0.95, 0.07), Vector3(0, 1.35, 0), "6a4526", 0.8, 0, 3); q.kiste(Vector3(1.2, 0.78, 0.09), Vector3(0, 1.35, 0), "e8e0c8", 0.5); q.kiste(Vector3(0.5, 0.4, 0.1), Vector3(-0.28, 1.4, 0), ["8a3a1a", "2a5a7a", "3a6a2a"][z % 3], 0.5); for i in 5: q.kiste(Vector3(0.42, 0.03, 0.1), Vector3(0.28, 1.62 - i * 0.1, 0), "4a4a4a", 0.6)
		11: q.kiste(Vector3(1.8, 0.07, 0.8), Vector3(0, 0.74, 0), "8a5a30", 0.8, 0, 3); for e: float in [-0.72, 0.72]: q.kiste(Vector3(1.8, 0.05, 0.28), Vector3(0, 0.45, e), "8a5a30", 0.8, 0, 3); q.stab(Vector3(e, 0, -0.7), Vector3(e, 0.72, 0.1), 0.08, "6a4526"); q.stab(Vector3(e, 0, 0.7), Vector3(e, 0.72, -0.1), 0.08, "6a4526")
		12: q.kiste(Vector3(0.55, 1.6, 0.35), Vector3(0, 0.8, 0), "e8eaec", 0.3); q.kiste(Vector3(0.4, 0.28, 0.02), Vector3(0, 1.3, 0.18), "1a6ad0", 0.2, 0.8); q.stab(Vector3(0.2, 0.9, 0.2), Vector3(0.1, 0.25, 0.32), 0.04, "17171b"); q.kiste(Vector3(0.56, 0.08, 0.36), Vector3(0, 1.55, 0), "2ac060", 0.3, 0.6)
		13: q.kiste(Vector3(0.6, 1.7, 0.35), Vector3(0, 0.95, 0), ["c01a22", "2a4a8a", "d8a020"][z % 3], 0.4); q.kiste(Vector3(0.44, 0.9, 0.02), Vector3(0, 1.2, 0.18), "20242a", 0.1, 0.25); for i in 9: q.kiste(Vector3(0.1, 0.16, 0.03), Vector3((i % 3 - 1) * 0.14, 1.48 - (i / 3) * 0.27, 0.19), ["ffb80a", "e8e8e8", "ff4a6a", "2a9a4a"][(i + z) % 4], 0.3, 0.3)
		14: q.kiste(Vector3(1.0, 0.7, 0.8), Vector3(0, 0.28, 0), "57565a", 0.95, 0, 8, Basis(Vector3.UP, z % 7)); q.kiste(Vector3(0.7, 0.3, 0.6), Vector3(0.05, 0.6, 0), "57565a", 0.95, 0, 8, Basis(Vector3.UP, z % 5))
static func bank(q: Quader, o: Vector3) -> void:
	for i in 4: q.kiste(Vector3(1.7, 0.045, 0.1), o + Vector3(0, 0.45, 0.2 - i * 0.125), "8a5a30", 0.75, 0, 3)
	for i in 3: q.kiste(Vector3(1.7, 0.1, 0.045), o + Vector3(0, 0.6 + i * 0.13, -0.25 - i * 0.03), "8a5a30", 0.75, 0, 3)
	for e: float in [-0.7, 0.7]: q.kiste(Vector3(0.07, 0.45, 0.45), o + Vector3(e, 0.2, 0), "2a2a2e", 0.5); q.stab(o + Vector3(e, 0.4, -0.22), o + Vector3(e, 0.92, -0.33), 0.06, "2a2a2e")
static func saeule(g: Node3D, q: Quader, z: int) -> void: # Litfasssaeule mit vier Plakaten
	q.rohr(Vector3(0, -0.1, 0), Vector3(0, 0.35, 0), 0.68, 0.66, "4a4844", 0.9, 20); q.rohr(Vector3(0, 0.35, 0), Vector3(0, 3.0, 0), 0.58, 0.58, "d8d2c4", 0.8, 20); q.rohr(Vector3(0, 3.0, 0), Vector3(0, 3.15, 0), 0.75, 0.75, "1c3a2a", 0.5, 20); q.rohr(Vector3(0, 3.15, 0), Vector3(0, 3.6, 0), 0.72, 0.05, "1c3a2a", 0.5, 20)
	var m := Marken.new(-1); var mo := [Marken.P_AFFE, Marken.P_BAR, Marken.P_RAUS, Marken.P_WELLE, Marken.P_PLATTE, Marken.P_BUEHNE, Marken.P_TON]
	for i in 4: m.tafel(q.T * Transform3D(Basis(Vector3.UP, i * PI / 2), Vector3(sin(i * PI / 2), 0, cos(i * PI / 2)) * 0.585 + Vector3(0, 1.72, 0)), 0.86, 1.3, mo[(z + i) % mo.size()], 0.3, false)
	g.add_child(m.fertig(160)); m.free()
func _haltestelle(g: Node3D, q: Quader, h: Dictionary) -> void: # Mast mit Tafel, bei Platz ein Wartehaus
	var T := Transform3D(Basis(Vector3.UP, h.w), Vector3(h.p.x, Geo.ground(h.p.x, h.p.y), h.p.y)); q.T = T # Blick (+z) zur Strasse
	q.stab(Vector3(0, -0.1, 0), Vector3(0, 2.9, 0), 0.07, "9aa0a6", 0.35); q.kiste(Vector3(0.05, 0.5, 0.62), Vector3(0, 2.65, 0.3), "ffb80a", 0.4, 0.2); q.kiste(Vector3(0.4, 0.55, 0.04), Vector3(0, 1.45, 0.05), "f6efe4", 0.5); q.kiste(Vector3(0.4, 0.1, 0.045), Vector3(0, 1.68, 0.052), "c01a22", 0.5); for i in 5: q.kiste(Vector3(0.3, 0.02, 0.045), Vector3(0, 1.58 - i * 0.06, 0.052), "4a4a50", 0.5)
	for e: float in [-1.0, 1.0]: var l := Bau.schrift_label("BUS", 0.52, Color("#17171b"), 90); l.transform = T * Transform3D(Basis(Vector3.UP, e * PI / 2), Vector3(e * 0.03, 2.65, 0.3)); g.add_child(l)
	if not h.haus: return
	q.T = T * Transform3D(Basis(), Vector3(2.2, 0, -1.55))
	for e: float in [-1.65, 1.65]: q.stab(Vector3(e, 0, 0), Vector3(e, 2.4, 0), 0.08, "17171b"); q.stab(Vector3(e, 0, 1.2), Vector3(e, 2.4, 1.2), 0.08, "17171b"); q.kiste(Vector3(0.03, 1.7, 1.1), Vector3(e, 1.3, 0.6), "9ab4bc", 0.08)
	q.kiste(Vector3(3.3, 1.7, 0.03), Vector3(0, 1.3, 0), "9ab4bc", 0.08); q.kiste(Vector3(3.7, 0.1, 1.7), Vector3(0, 2.45, 0.55), "c01a22", 0.4); q.kiste(Vector3(3.7, 0.3, 0.06), Vector3(0, 2.5, 1.42), "17171b", 0.4); bank(q, Vector3(-0.5, 0, 0.38))
	var n := Bau.schrift_label(h.n.to_upper(), minf(2.8, 0.2 * h.n.length()), Bau.GELB, 130); n.transform = q.T * Transform3D(Basis(), Vector3(0, 2.5, 1.46)); g.add_child(n)
	var m := Marken.new(-1); m.tafel(q.T * Transform3D(Basis(), Vector3(1.0, 1.35, 0.04)), 0.95, 1.4, [Marken.P_BAHN, Marken.P_AFFE, Marken.P_PARTNER][int(absf(h.p.x)) % 3], 0.6); g.add_child(m.fertig(160)); m.free()
func _wimpel(g: Node3D, k: Vector2i, K: Array) -> void: # Festivalfarben quer ueber die Strasse, nachts mit Lichterkette
	var q := Quader.new(); var li := []; var F := ["ffb80a", "e0262c", "17171b", "f6efe4"]
	for e: Array in K:
		var a := Vector3(e[0], e[2], e[1]); var b := Vector3(e[3], e[2], e[4]); var n := int(a.distance_to(b) / 0.42); var v := a
		for i in n:
			var t := (i + 1.0) / n; var w := a.lerp(b, t) - Vector3(0, sin(t * PI) * 0.75, 0); q.stab(v, w, 0.018, "2a2a2e", 0.8); var c := Color(F[i % 4]); c.a = 0; var m := (v + w) / 2 - Vector3(0, 0.36, 0)
			for r in 2: var o := q.V.size(); var no := (w - v).cross(Vector3.UP).normalized() * (1 - r * 2); for z: Vector3 in ([v, w, m] if r else [w, v, m]): q.V.append(z); q.N.append(no); q.C.append(c); q.U.append(Vector2.ZERO); q.Z.append(Vector2(0.8, 0.0))
			for r in 2: var o := q.V.size() - 6 + r * 3; q.I.append_array([o, o + 1, o + 2])
			if i % 3 == 0: li.append([w - Vector3(0, 0.05, 0), Color(1, 0.75, 0.4), i / 3.0])
			v = w
	g.add_child(q.bau(260, false)); if li.size(): var z := Bau.birnen(li, 0.7); g.add_child(z); z.visible = s.stadt.nacht > 0.05; s.stadt.teile[k].nacht.append(z)
func tick(dt: float) -> void:
	bus.tick(dt); vorplatz.tick(dt); zeichen.tick(dt); zins = maxf(0, zins - dt); T0 -= dt; if T0 > 0: return
	T0 = 0.2; nahe = {}; belebt = false; if Geo.tief: return
	var p: Vector2 = s._p()
	for d: Dictionary in L:
		var w: float = p.distance_to(d.p); if w < 90: belebt = true
		if w < 9 and not s.auto and s.me.y < 1 and p.distance_to(d.tuer + d.n * 1.1) < 1.9: nahe = d
func tat() -> String:
	if nahe.is_empty() or s.auto or s.mit or Geo.tief: return ""
	return nahe.A.g if nahe.A.w != "zins" or zins <= 0 else ""
func text() -> Array: return [] if nahe.is_empty() or tat() == "" else [nahe.name, "%s: %s" % [nahe.A.g, "%d Bananen" % nahe.A.p if nahe.A.p else "gratis abheben"]]
func benutze() -> void:
	var A: Dictionary = nahe.A
	if s.bananen < A.p: s.ui.toast("Dafür brauchst du %d Bananen" % A.p); return
	s.bananen -= A.p; s.ton.fx("coin")
	match A.w:
		"zins": s.bananen += 15; zins = 180; s.ui.toast("15 Bananen Zinsen. In drei Minuten gibt es mehr")
		"glueck":
			if randf() < 0.45: s.bananen += 12; s.ui.toast("Gewonnen! 12 Bananen")
			else: s.ui.toast("Leider nichts. Der Automat gewinnt meistens")
		"reise": s.ui.toast("Gute Reise!"); s.reise(["see", "abtei", "wand", "fest", "camp"].pick_random())
		_: s.laden._wirkt(A.w); s.ui.toast("%s: %s" % [nahe.name.capitalize(), {"look": "steht dir!", "blumen": "Die Security ist besänftigt", "xp": "+40 Erfahrung", "brille": "Sonnenbrille sitzt", "wasser": "Leben voll", "obst": "Leben voll", "wurst": "Leben und Schild voll", "brot": "+30 Leben", "mate": "+50 Schild", "bier": "Schild voll, etwas wackelig", "energy": "90 Sekunden schneller", "kaffee": "45 Sekunden schneller"}.get(A.w, "Danke!")])
