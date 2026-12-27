class_name Geo
# Echte Daten von Mendig: Hoehen, Hausgrundrisse, Strassennetz. (c) GeoBasis-DE / LVermGeoRP, (c) OpenStreetMap-Mitwirkende
const X0 := -5376.0
const Z0 := -6912.0
const W := 7424.0
const H := 8192.0
const CH := 256
const GW := 1857
const GH := 2049
const CS := 48.0
const BREIT := [13.0, 8.0, 6.8, 6.0, 4.2, 3.2, 1.8, 32.0, 14.0]
const KOSTEN := [0.8, 0.85, 0.95, 1.15, 1.5, 2.4, 9.0, 1.3, 1.3]
const ORTE := {"fest": ["Affenkäfig Festival", 0, 20], "rathaus": ["Rathaus", -2187, -1012], "cyriakus": ["St. Cyriakus", -2500, -934], "dome": ["Lava-Dome", -2010, -1390], "brau": ["Vulkan Brauerei", -2052, -1579], "keller": ["Lavakeller", -1868, -1657], "wand": ["Wingertsbergwand", -2542, -3137], "abtei": ["Maria Laach", -4161, -4360], "see": ["Laacher See", -3300, -4600], "bahn": ["Landebahn", -300, -120], "bahnhof": ["Bahnhof", -1430, -655], "camp": ["Campingplatz", 112, 66]}
static var hb: PackedByteArray # je Punkt: Oberbyte, Unterbyte, Zehntelmeter
static var mb: PackedByteArray
static var B: PackedFloat32Array # Haeuser: x z h y n, dann Ecken relativ
static var bo: PackedInt32Array
static var bb: PackedFloat32Array # Grenzen je Haus
static var cells := {}
static var P: PackedVector2Array # Knoten im Strassennetz
static var E: Array[PackedInt32Array] # Nachbar, Art, Name
static var names: Array
static var gitter := {}
static var weg := AStar2D.new()
static var fahr := AStar2D.new()
static var roads: Array = []
static var n := Vector2.ZERO # letzte Stossrichtung
static var karte: Image

# Kacheln um Rathaus und Festival liegen im Startpaket, der Rest wird nachgeladen
static func kachel(k: Vector2i, art: String) -> String:
	var m := (Vector2(k) + Vector2(0.5, 0.5)) * 256; return "res://data/%s/%d_%d.%s.res" % ["t" if m.distance_to(ort("rathaus")) < 1000 or m.length() < 700 else "f", k.x, k.y, art]
static func file(f: String) -> PackedByteArray: return FileAccess.get_file_as_bytes("res://data/" + f + ".bin")
static func words(s: String) -> PackedByteArray: return Marshalls.base64_to_raw(s)

static func load_height() -> void:
	var im := Image.new(); im.load_png_from_buffer(file("hoehe")); hb = im.get_data(); Hallen.lade(); Hallen.ebne(hb); im = Image.create_from_data(im.get_width(), im.get_height(), false, im.get_format(), hb)
	var pl := Image.new(); pl.load_webp_from_buffer(file("platz")); pl.convert(Image.FORMAT_RGB8); RenderingServer.global_shader_parameter_set("platz", ImageTexture.create_from_image(pl))
	RenderingServer.global_shader_parameter_set("hmap", ImageTexture.create_from_image(im)); var m := Image.new(); m.load_png_from_buffer(file("maske")); m.convert(Image.FORMAT_RGB8); mb = m.get_data(); RenderingServer.global_shader_parameter_set("maske", ImageTexture.create_from_image(m))
	karte = Image.new(); karte.load_webp_from_buffer(file("karte")); karte.convert(Image.FORMAT_RGB8); var k := karte.duplicate() as Image; k.generate_mipmaps(); RenderingServer.global_shader_parameter_set("karte", ImageTexture.create_from_image(k))

static func load_houses(roh := false) -> void: # roh: ohne die nachtraeglich ergaenzten Anbauten
	B = file("haeuser").to_float32_array(); if not roh: B.append_array(file("anbauten").to_float32_array())
	var o := 0; var s := B.size(); bo.clear(); bb.clear()
	while o < s:
		var c := int(B[o + 4]); var x := B[o]; var z := B[o + 1]; var a := 1e9; var b := -1e9; var d := 1e9; var e := -1e9
		for i in range(o + 5, o + 5 + c * 2, 2):
			var u := B[i] + x; var v := B[i + 1] + z; B[i] = u; B[i + 1] = v
			a = minf(a, u); b = maxf(b, u); d = minf(d, v); e = maxf(e, v)
		var id := bo.size(); bo.append(o); bb.append_array([a, b, d, e])
		for i in range(floori((a - 3) / CS), floori((b + 3) / CS) + 1):
			for j in range(floori((d - 3) / CS), floori((e + 3) / CS) + 1):
				var k := Vector2i(i, j)
				if cells.has(k): cells[k].append(id)
				else: cells[k] = PackedInt32Array([id])
		o += 5 + c * 2
	Hallen.waende()

static func koerper(c: Vector2, h: float, y: float, p: Array) -> void: # zusaetzlicher Hindernis-Grundriss
	var o := B.size(); var id := bo.size(); bo.append(o); B.append_array([c.x, c.y, h, y, p.size()]); var a := Vector2(1e9, 1e9); var b := -a
	for q: Vector2 in p: B.append_array([q.x, q.y]); a = a.min(q); b = b.max(q)
	bb.append_array([a.x, b.x, a.y, b.y])
	for i in range(floori((a.x - 3) / CS), floori((b.x + 3) / CS) + 1): for j in range(floori((a.y - 3) / CS), floori((b.y + 3) / CS) + 1): var k := Vector2i(i, j); cells[k] = cells.get(k, PackedInt32Array()) + PackedInt32Array([id])
static func load_roads() -> void:
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/map.json")); names = D.names; var a := words(D.roads); var i := 0; var s := a.size()
	while i < s:
		var t := a.decode_s16(i); var nm := a.decode_s16(i + 2); var c := a.decode_s16(i + 4); i += 6; var p := PackedVector2Array(); p.resize(c)
		for k in c: p[k] = Vector2(a.decode_s16(i + k * 4) / 4.0, a.decode_s16(i + k * 4 + 2) / 4.0)
		i += c * 4; roads.append([t, nm, p])
	names.append("Festivalzufahrt")
	for ty: Array in [[2, 3, 4], [8]]:
		var best := Vector2.ZERO; var bd := 1e12
		for r: Array in roads: if r[0] in ty: for q: Vector2 in r[2]: if q.distance_squared_to(Vector2(0, 76)) < bd: bd = q.distance_squared_to(Vector2(0, 76)); best = q
		roads.append([4, names.size() - 1, PackedVector2Array([Vector2(0, 76), best])])
	var idx := {}; P = PackedVector2Array(); E = []
	for r: Array in roads:
		if r[0] == 6: continue
		var last := -1
		for q: Vector2 in r[2]:
			var k := Vector2i((q * 4).round()); var u: int = idx.get(k, -1)
			if u < 0: u = P.size(); idx[k] = u; P.append(q); E.append(PackedInt32Array())
			if last >= 0 and last != u: E[last].append_array([u, r[0], r[1]]); E[u].append_array([last, r[0], r[1]])
			last = u
	# groesstes zusammenhaengendes Netz
	var comp := PackedInt32Array(); comp.resize(P.size()); comp.fill(-1); var best := 0; var bc := 0
	for q in P.size():
		if comp[q] >= 0: continue
		var st := PackedInt32Array([q]); comp[q] = q; var c := 0
		while st.size():
			var u := st[st.size() - 1]; st.resize(st.size() - 1); c += 1; var e := E[u]
			for k in range(0, e.size(), 3): if comp[e[k]] < 0: comp[e[k]] = q; st.append(e[k])
		if c > best: best = c; bc = q
	weg.reserve_space(P.size()); fahr.reserve_space(P.size())
	for q in P.size():
		if comp[q] != bc: continue
		var e := E[q]; var w := 9.0; var ok := false
		for k in range(1, e.size(), 3): w = minf(w, KOSTEN[e[k]]); ok = ok or e[k] < 5
		weg.add_point(q, P[q], w)
		if ok: fahr.add_point(q, P[q]); var g := Vector2i((P[q] / 64).floor()); gitter.get_or_add(g, PackedInt32Array()); gitter[g].append(q)
	for q in P.size(): if comp[q] == bc: var e := E[q]; for k in range(0, e.size(), 3): if e[k] > q: weg.connect_points(q, e[k])

static var tief: Node3D = null # gesetzt, solange man im Lavakeller oder in einem Laden ist
static func hq(i: int, j: int) -> float:
	var k := (j * GW + i) * 2; var v := hb[k] << 8 | hb[k + 1]; return (v - 65536 if v > 32767 else v) * 0.1
static func ground(x: float, z: float) -> float:
	if tief: return Keller.TIEFE
	var fx := clampf((x - X0) / 4.0, 0.0, 1855.0); var fz := clampf((z - Z0) / 4.0, 0.0, 2047.0); var i := int(fx); var j := int(fz); var u := fx - i; var v := fz - j; var b := hq(i + 1, j); var c := hq(i, j + 1)
	if u + v < 1.0: var a := hq(i, j); return a + (b - a) * u + (c - a) * v
	var d := hq(i + 1, j + 1); return d + (c - d) * (1 - u) + (b - d) * (1 - v)
# Ruhige Flughoehe: hoch oben zaehlt nicht mehr jede Bodenwelle
static func alt(x: float, z: float, y: float) -> float:
	var h := ground(x, z)
	if y <= 0.0: return h
	var s := 0.0
	for i in 8: s += ground(x + sin(i * 0.785) * 130, z + cos(i * 0.785) * 130)
	return maxf(h + y * 0.35, h + (s / 8 - h) * clampf((y - 12) / 40, 0, 1) + y)
static func at(x: float, z: float) -> int:
	var i := int((x - X0) * 2048 / W); var j := int((z - Z0) * 2048 / H); return -1 if x < X0 or z < Z0 or i > 2047 or j > 2047 else (j * 2048 + i) * 3
static func water(x: float, z: float) -> bool:
	if tief: return false
	var i := at(x, z); return i < 0 or mb[i] > 128
static func road(x: float, z: float) -> bool: var i := at(x, z); return i >= 0 and mb[i + 2] > 110

static func inside(o: int, x: float, z: float) -> bool:
	var ins := false; var c := int(B[o + 4]) * 2; var j := o + 3 + c
	for i in range(o + 5, o + 5 + c, 2):
		var az := B[j + 1]; var cz := B[i + 1]
		if (az > z) != (cz > z) and x < (B[i] - B[j]) * (z - az) / (cz - az) + B[j]: ins = not ins
		j = i
	return ins
# Kreis aus Gebaeuden schieben, liefert Rueckgabe x, z, Eindringtiefe
static func push(x: float, z: float, r: float, y := 0.0) -> Vector3:
	if tief: return tief.schiebe(x, z, r)
	var hit := 0.0; var L: PackedInt32Array = cells.get(Vector2i(floori(x / CS), floori(z / CS)), PackedInt32Array())
	for id in L:
		var q := id * 4
		if x < bb[q] - r or x > bb[q + 1] + r or z < bb[q + 2] - r or z > bb[q + 3] + r: continue
		var o := bo[id]
		if y > 0 and y + ground(x, z) > B[o + 3] + B[o + 2]: continue
		var bd := 1e9; var bx := 0.0; var bz := 0.0; var c := int(B[o + 4]) * 2; var j := o + 3 + c
		for i in range(o + 5, o + 5 + c, 2):
			var ax := B[j]; var az := B[j + 1]; var ex := B[i] - ax; var ez := B[i + 1] - az; var l := ex * ex + ez * ez; var t := clampf(((x - ax) * ex + (z - az) * ez) / (l if l > 0 else 1.0), 0, 1); var dx := x - ax - ex * t; var dz := z - az - ez * t; var d := dx * dx + dz * dz
			if d < bd: bd = d; bx = ax + ex * t; bz = az + ez * t
			j = i
		var ins := inside(o, x, z); var d := sqrt(bd)
		if not ins and d >= r: continue
		n = Vector2(x - bx, z - bz) / (d if d > 0 else 1.0) * (-1.0 if ins else 1.0); x = bx + n.x * (r + 0.01); z = bz + n.y * (r + 0.01); hit = maxf(hit, r + d if ins else r - d)
	return Vector3(x, z, hit)
static func solid(x: float, z: float, y: float) -> bool:
	if tief: return y > tief.decke() - 1.6 or tief.fest(x, z, y)
	var L: PackedInt32Array = cells.get(Vector2i(floori(x / CS), floori(z / CS)), PackedInt32Array())
	for id in L:
		var q := id * 4
		if x < bb[q] or x > bb[q + 1] or z < bb[q + 2] or z > bb[q + 3]: continue
		var o := bo[id]
		if y + ground(x, z) <= B[o + 3] + B[o + 2] and inside(o, x, z): return true
	return false

static func versperrt(x: float, z: float, y: float) -> bool: # nimmt der Kamera etwas die Sicht? Pfosten, Zaeune und Banden zaehlen nicht; y ist eine absolute Hoehe
	if tief: var t := y - Keller.TIEFE; return t > tief.decke() - 0.25 or tief.fest(x, z, t)
	for id in cells.get(Vector2i(floori(x / CS), floori(z / CS)), PackedInt32Array()):
		var q: int = id * 4
		if x < bb[q] or x > bb[q + 1] or z < bb[q + 2] or z > bb[q + 3] or maxf(bb[q + 1] - bb[q], bb[q + 3] - bb[q + 2]) < 1.8: continue
		var flach := minf(bb[q + 1] - bb[q], bb[q + 3] - bb[q + 2]) > 1.6 # Haus, Container, Wagen: knapp ueber dem Dach laege es quer im Bild
		var o: int = bo[id]
		if (B[o + 2] > 2.8 or flach and B[o + 2] > 1.3) and y <= B[o + 3] + B[o + 2] + (0.7 if flach else 0.0) and inside(o, x, z): return true
	return false

static func near(x: float, z: float, drive := false) -> int: return (fahr if drive else weg).get_closest_point(Vector2(x, z))
static func route(a: Vector2, b: Vector2) -> PackedVector2Array: return weg.get_point_path(near(a.x, a.y), near(b.x, b.y))
static func dir_of(q: int) -> float: var d := P[E[q][0]] - P[q]; return atan2(d.x, d.y)
static func ring(p: Vector2, lo: float, hi: float) -> int: # zufaelliger Strassenknoten in einem Abstandsring
	for t in 14:
		var a := randf() * TAU; var q := p + Vector2(sin(a), cos(a)) * randf_range(lo, hi); var l: PackedInt32Array = gitter.get(Vector2i((q / 64).floor()), PackedInt32Array())
		if l.size(): var k := l[randi() % l.size()]; var d := P[k].distance_to(p); if d > lo and d < hi: return k
	return -1
static func edge(q: int, lo: int, hi: int, but := -1) -> Vector2i: # zufaellige Kante (Ziel, Art)
	var e := E[q]; var l: Array[Vector2i] = []
	for k in range(0, e.size(), 3): if e[k + 1] >= lo and e[k + 1] <= hi and e[k] != but: l.append(Vector2i(e[k], e[k + 1]))
	return l.pick_random() if l.size() else Vector2i(-1, 9)
static func street(x: float, z: float) -> String:
	var q := near(x, z, true); if q < 0 or P[q].distance_squared_to(Vector2(x, z)) > 1600: return ""
	var e := E[q]
	for k in range(0, e.size(), 3): if e[k + 1] < 5 and e[k + 2] >= 0 and names[e[k + 2]]: return names[e[k + 2]]
	return ""
static func ort(id: String) -> Vector2: return Vector2(ORTE[id][1], ORTE[id][2])
