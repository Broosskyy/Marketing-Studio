class_name Hallen extends Node3D
# Die 14 Hangars des Flugplatzes: Schiebetore, Schilder und zwei begehbare Hallen
static var L: Array = []
const OFFEN := {10: "MUSIK DIE MICH ANTREIBT", 9: "FLUGMUSEUM", 7: "KARTBAHN"}
const NR := [6, 0, 6, 7, 8, 10, 11, 9, 0, 4, 5, 3, 2, 1] # Nummern wie auf dem echten Platz, 0: ohne Schild
const DICK := 0.6
static func lade() -> void: L = JSON.parse_string(FileAccess.get_file_as_string("res://data/hallen.json")).hallen
static func rahmen(i: int) -> Transform3D: # Hallenmitte auf Bodenhoehe, +z zeigt zum Tor
	var h: Dictionary = L[i]; var n := Vector3(h.n[0], 0, h.n[1]); return Transform3D(Basis(Vector3.UP.cross(n), Vector3.UP, n), Vector3(h.c[0], Geo.ground(h.c[0] + n.x * (h.tief + 3), h.c[1] + n.z * (h.tief + 3)), h.c[1]))
static func tor(i: int) -> Vector2: var h: Dictionary = L[i]; return Vector2(h.breit * 0.78, clampf(h.hoch * 0.56, 4.2, 7.4)) # halbe Breite, Hoehe
# Boden in den begehbaren Hallen ebnen und ihren Grundriss durch ein U aus Waenden ersetzen
static func ebne(hb: PackedByteArray) -> void:
	for i: int in OFFEN:
		var h: Dictionary = L[i]; var c := Vector2(h.c[0], h.c[1]); var n := Vector2(h.n[0], h.n[1]); var a := Vector2(-n.y, n.x); var y := Geo.ground(c.x + n.x * (h.tief + 3), c.y + n.y * (h.tief + 3)); var R := 50.0
		for gx in range(int((c.x - R - Geo.X0) / 4), int((c.x + R - Geo.X0) / 4)):
			for gz in range(int((c.y - R - Geo.Z0) / 4), int((c.y + R - Geo.Z0) / 4)):
				var d := Vector2(Geo.X0 + gx * 4, Geo.Z0 + gz * 4) - c; var aus := maxf(absf(d.dot(n)) - h.tief - 6, absf(d.dot(a)) - h.breit - 4)
				if aus < 14: var alt := Geo.hq(gx, gz); var v := roundi(lerpf(y, alt, smoothstep(0, 14, aus)) * 10); var k := (gz * Geo.GW + gx) * 2; v &= 0xFFFF; hb[k] = v >> 8; hb[k + 1] = v & 255
static func waende() -> void:
	for i: int in OFFEN:
		var h: Dictionary = L[i]; var c := Vector2(h.c[0], h.c[1]); var n := Vector2(h.n[0], h.n[1]); var a := Vector2(-n.y, n.x); var t := h.tief as float; var b := h.breit as float; var w := tor(i).x
		for k: Vector2i in Geo.cells.keys(): # alten Koerper abmelden
			var neu := PackedInt32Array()
			for id: int in Geo.cells[k]: var o := Geo.bo[id]; var d := Vector2(Geo.B[o], Geo.B[o + 1]) - c; if not (absf(d.dot(n)) < t + 2 and absf(d.dot(a)) < b + 2): neu.append(id)
			Geo.cells[k] = neu
		var P := [Vector2(w, t), Vector2(b, t), Vector2(b, -t), Vector2(-b, -t), Vector2(-b, t), Vector2(-w, t), Vector2(-w, t - DICK), Vector2(-b + DICK, t - DICK), Vector2(-b + DICK, -t + DICK), Vector2(b - DICK, -t + DICK), Vector2(b - DICK, t - DICK), Vector2(w, t - DICK)].map(func(q: Vector2) -> Vector2: return c + a * q.x + n * q.y); Geo.koerper(c, h.hoch, Geo.ground(c.x, c.y), P)
static func drin(p: Vector2) -> int: # in welcher offenen Halle steht man
	for i: int in OFFEN: var h: Dictionary = L[i]; var d := p - Vector2(h.c[0], h.c[1]); var n := Vector2(h.n[0], h.n[1]); if absf(d.dot(n)) < h.tief and absf(d.dot(Vector2(-n.y, n.x))) < h.breit: return i
	return -1
static func fuer(m: ShaderMaterial, k: Vector2i) -> void:
	var A := []; var B := []; var C := []
	for i in L.size():
		var h: Dictionary = L[i]
		if absf(h.c[0] - (k.x + 0.5) * 256) < 200 and absf(h.c[1] - (k.y + 0.5) * 256) < 200 and A.size() < 8: var t := tor(i); A.append(Vector4(h.c[0], h.c[1], h.n[0], h.n[1])); B.append(Vector4(h.tief, h.breit, t.x if OFFEN.has(i) else 0.0, t.y)); C.append(rahmen(i).origin.y)
	m.set_shader_parameter("hn", A.size())
	while A.size() < 8: A.append(Vector4.ZERO); B.append(Vector4.ZERO); C.append(0.0)
	m.set_shader_parameter("ha", A); m.set_shader_parameter("hb", B); m.set_shader_parameter("hc", C)
func _init() -> void:
	for i in L.size(): _halle(i)
	var M := rahmen(9)
	for a: Array in [["hoch", "2f6a3a", "17171b", Vector3(-9, 0.08, -4), 0.5], ["plane", "2f7fd0", "f2ead8", Vector3(9, 0.08, -6), -0.4], ["heli", "4a5a3a", "2a2c26", Vector3(1, 0.08, 7), 2.6]]: _stelle(a, M)
	var F := Transform3D()
	for a: Array in [["hoch", "f2ead8", "c01a22", Vector2(-130, -352), 2.9], ["hoch", "ffb80a", "17171b", Vector2(-112, -348), 2.9], ["jet", "2a3a5a", "ffb80a", Vector2(-40, -356), 3.3], ["hoch", "c8ccd2", "2f7fd0", Vector2(-150, -356), 2.9], ["plane", "17171b", "ffb80a", Vector2(-20, -360), 3.3]]: var y := Geo.ground(a[3].x, a[3].y); _stelle([a[0], a[1], a[2], Vector3(a[3].x, y, a[3].y), a[4]], F)
func _halle(i: int) -> void:
	var h: Dictionary = L[i]; var g := Node3D.new(); g.transform = rahmen(i); add_child(g); var q := Quader.new(); var t := tor(i); var z: float = h.tief + 0.12; var auf := OFFEN.has(i); var n := maxi(4, roundi(t.x * 2 / 5.8)); var b := t.x * 2 / n; var farbe: String = ["5f7a70", "6d7f8c", "7a8a5c", "8a8d90", "4f6a80"][i % 5]
	for k in n: # Torfluegel, bei offenen Hallen seitlich zusammengeschoben
		var x := -t.x + (k + 0.5) * b; var zz := z + (k % 2) * 0.16
		if auf: x = (-1.0 if k < n / 2 else 1.0) * (t.x + b * 0.5 + (k % (n / 2)) * 0.25); zz = z + (k % (n / 2)) * 0.16 + 0.1; if absf(x) + b / 2 > h.breit: x = signf(x) * (h.breit - b / 2)
		q.kiste(Vector3(b - 0.05, t.y, 0.1), Vector3(x, t.y / 2, zz), farbe, 0.55, 0, 1); q.kiste(Vector3(b - 0.05, 0.14, 0.16), Vector3(x, 0.1, zz), "33373a", 0.5); q.kiste(Vector3(0.12, t.y, 0.16), Vector3(x - b / 2 + 0.08, t.y / 2, zz), "3a4044", 0.5); q.kiste(Vector3(0.12, t.y, 0.16), Vector3(x + b / 2 - 0.08, t.y / 2, zz), "3a4044", 0.5); q.kiste(Vector3(b - 0.5, t.y * 0.17, 0.14), Vector3(x, t.y * 0.74, zz), "1c2a33", 0.08)
		for s in 3: q.kiste(Vector3(0.06, t.y * 0.17, 0.17), Vector3(x - b / 4 + s * b / 4, t.y * 0.74, zz), "3a4044", 0.5)
	q.kiste(Vector3(h.breit * 1.94, 0.35, 0.7), Vector3(0, t.y + 0.25, z + 0.2), "4a5054", 0.45); q.kiste(Vector3(h.breit * 1.94, 0.06, 0.5), Vector3(0, 0.02, z + 0.25), "2a2c2e", 0.4)
	for s: float in [-1.0, 1.0]: q.kiste(Vector3(0.35, 1.3, 0.35), Vector3(s * (t.x - 0.1 if not auf else t.x + 0.3), 0.65, z + 0.75), "e8b000", 0.6, 0, 4)
	for k in 5: var x: float = (k - 2) * h.breit * 0.38; q.kiste(Vector3(0.5, 0.18, 0.5), Vector3(x, t.y + 1.0, z + 0.4), "2a2c2e", 0.5); q.kiste(Vector3(0.4, 0.04, 0.4), Vector3(x, t.y + 0.9, z + 0.4), "fff0cc", 0.3, 3.5)
	if NR[i]: var nr := Bau.schild("HANGAR %d" % NR[i], 5.0, Color("#2a3238"), false); nr.position = Vector3(-h.breit * 0.6, t.y + 1.75, z + 0.3); g.add_child(nr)
	if auf: var s := Bau.schild(OFFEN[i], 13.0, Color("#8a1218") if i == 10 else Color("#17367a"), false); s.position = Vector3(h.breit * 0.12, t.y + 1.9, z + 0.35); g.add_child(s); _innen(g, h, t)
	g.add_child(q.bau(900))
func _innen(g: Node3D, h: Dictionary, t: Vector2) -> void:
	var q := Quader.new(); var b: float = h.breit - DICK; var ti: float = h.tief - DICK; var e := t.y + 1.2; var f: float = h.hoch - 0.7 # Traufe, First
	q.kiste(Vector3(b * 2, 0.1, ti * 2 + DICK), Vector3(0, 0.0, 0), "75736e", 0.35, 0, 2)
	q.kiste(Vector3(0.1, e, ti * 2), Vector3(b, e / 2, 0), "8d9490", 0.7, 0, 1); q.kiste(Vector3(0.1, e, ti * 2), Vector3(-b, e / 2, 0), "8d9490", 0.7, 0, 1); q.kiste(Vector3(b * 2, f, 0.1), Vector3(0, f / 2, -ti), "8d9490", 0.7, 0, 1)
	for s: float in [-1.0, 1.0]: q.kiste(Vector3(b - t.x, e, 0.1), Vector3(s * (b + t.x) / 2, e / 2, ti), "8d9490", 0.7, 0, 1); var l := Vector2(b, f - e).length(); q.kiste(Vector3(l + 0.3, 0.12, ti * 2 + 0.2), Vector3(s * b / 2, (e + f) / 2, 0), "6a706c", 0.8, 0, 1, Basis(Vector3.BACK, -s * atan2(f - e, b)))
	q.kiste(Vector3(t.x * 2, e - t.y, 0.1), Vector3(0, (e + t.y) / 2, ti), "8d9490", 0.7, 0, 1)
	for k in 6:
		var z := -ti + 1.0 + k * (ti * 2 - 2) / 5; for s: float in [-1.0, 1.0]: q.kiste(Vector3(0.4, e, 0.4), Vector3(s * (b - 0.3), e / 2, z), "3c4a44", 0.5); q.kiste(Vector3(0.44, 1.4, 0.44), Vector3(s * (b - 0.3), 0.7, z), "e8b000", 0.6, 0, 4); q.traverse(Vector3(s * (b - 0.4), e - 0.4, z), Vector3(0, f - 0.7, z), 0.6, "4a5a54")
		q.traverse(Vector3(-b + 0.4, e - 0.5, z), Vector3(b - 0.4, e - 0.5, z), 0.5, "4a5a54")
		if g.get_index() != 10: for x: float in [-0.55, 0.0, 0.55]: q.kiste(Vector3(0.7, 0.22, 0.7), Vector3(x * b, e - 0.95, z), "e8f0ff", 0.3, 2.6)
	g.add_child(q.bau(260))
func _stelle(a: Array, T: Transform3D) -> void: # abgestelltes Flugzeug mit festem Umriss
	var n := Flieger.bau(a[0], a[1], a[2]); n.transform = T * Transform3D(Basis(Vector3.UP, a[4]), a[3]); add_child(n); Festival.block(n.transform, -1.0, 1.0, -3.6, 2.8, 2.4)
