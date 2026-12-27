extends SceneTree
# Plant die Innenstadt und schreibt data/gassen.json und data/laser.bin: Geschaefte, Moebel und Bushalte an ihren echten Orten, Hecken, Mauern, Gauben, Strassenschilder, Wimpelketten.
# Braucht data/echt.json (tools/pack-osm.py) und ../daten/laser.json (tools/pack-laser.py).
# Aufruf im Ordner godot: godot --headless --path . -s tools/gassen.gd   (nach tools/anbauten.gd, vorhandene gassen.json wird ersetzt)
const LADENSTRASSEN := {"Poststraße": 3.0, "Bahnstraße": 3.0, "Brauerstraße": 2.6, "Heidenstockstraße": 2.4, "Pellenzstraße": 2.0, "Kirchstraße": 1.6, "Niederstraße": 1.6, "Hauptstraße": 1.8, "Laacher-See-Straße": 1.4, "Am Bahnhof": 2.6, "Marktplatz": 3.0, "Thürer Straße": 1.4, "Poststrasse": 3.0}
const BREIT := [13.0, 8.0, 6.8, 6.0, 4.2, 3.2, 1.8, 32.0, 14.0]
const FELD := Rect2(-2950, -2050, 2050, 1850) # Mendig selbst
var W := {} # Hauswaende nach Zellen: [a, b, n, Hoehe ueber Boden]
func _init() -> void:
	mach(); quit()
func _r(z: float) -> float: return snappedf(z, 0.01)
func mach() -> void:
	seed(56743); Geo.load_height(); Geo.load_houses(); Geo.load_roads(); _waende(); _strassen(); var N := _bus(); var L := _laeden(); var K := _ketten(L); var M := _moebel(L); var A := _parken(L); _hecken(L); var S := _schilder()
	var d := FileAccess.open("res://data/gassen.json", FileAccess.WRITE); d.store_string(JSON.stringify({laeden = L, ketten = K, schilder = S, bus = N, moebel = M, autos = A})); d.close(); var n := {}
	for l: Array in L: n[l[6]] = n.get(l[6], 0) + 1
	print("Laeden ", L.size(), " ", n, "  Ketten ", K.size(), "  Schilder ", S.size(), "  Moebel ", M.size() / 4, "  Autos ", A.size() / 4, "  Bus ", N.weg.size() * 0.75, " m ", N.halte, "  ", FileAccess.get_file_as_bytes("res://data/gassen.json").size() / 1000, " kB")
func _waende() -> void:
	for i in Geo.bo.size():
		var o: int = Geo.bo[i]; var m := Vector2((Geo.bb[i * 4] + Geo.bb[i * 4 + 1]) / 2, (Geo.bb[i * 4 + 2] + Geo.bb[i * 4 + 3]) / 2); if not FELD.has_point(m): continue
		var c := int(Geo.B[o + 4])
		for j in c:
			var a := Vector2(Geo.B[o + 5 + j * 2], Geo.B[o + 6 + j * 2]); var k := (j + 1) % c; var b := Vector2(Geo.B[o + 5 + k * 2], Geo.B[o + 6 + k * 2]); if a.distance_to(b) < 4.5: continue
			var q := (a + b) / 2; var n := (b - a).orthogonal().normalized(); if Geo.inside(o, q.x + n.x * 0.4, q.y + n.y * 0.4): n = -n
			var z := Vector2i((q / 32).floor()); if not W.has(z): W[z] = []
			W[z].append([a, b, n, Geo.B[o + 3] + Geo.B[o + 2] - Geo.ground(q.x, q.y)])
func _frei(p: Vector2, n: Vector2, bis: float) -> bool:
	for d: float in [0.8, 1.6, 2.6, bis]: if Geo.solid(p.x + n.x * d, p.y + n.y * d, 0.6): return false
	return true
func _laeden() -> Array: # [x, z, Winkel, Breite, Wandhoehe, Strasse, Art]
	var C := []
	for r: Array in Geo.roads:
		if r[0] > 4 or r[1] < 0: continue
		var g: float = LADENSTRASSEN.get(Geo.names[r[1]], 0.0); if g == 0: continue
		var P: PackedVector2Array = r[2]
		for i in P.size() - 1:
			var l := P[i].distance_to(P[i + 1]); if l < 1: continue
			for t in range(0, int(l), 4):
				var p := P[i].lerp(P[i + 1], t / l); var z := Vector2i((p / 32).floor())
				for x in range(-1, 2): for y in range(-1, 2):
					for w: Array in W.get(z + Vector2i(x, y), []):
						var lw: float = w[0].distance_to(w[1]); var m: Vector2 = (w[0] + w[1]) / 2; var n: Vector2 = w[2]; var v := p - m; var ab := v.dot(n)
						if lw < 5.5 or w[3] < 3.9 or ab < 3.2 or ab > 14 or absf(v.dot(n.orthogonal())) > lw / 2 + 2: continue
						C.append([g * 4 - ab * 0.35 + minf(lw, 10) * 0.2, m, n, lw, w[3], Geo.names[r[1]], w[0], w[1]])
	C.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0]); var L := []; var A := _arten(); var je := {}
	for e: Array in echt.laeden: # zuerst dort, wo wirklich ein Geschaeft ist
		var p := Vector2(e[0], e[1]); var z := Vector2i((p / 32).floor()); var bd := 1e9; var best := []
		for x in range(-1, 2): for y in range(-1, 2):
			for w: Array in W.get(z + Vector2i(x, y), []):
				var lw: float = w[0].distance_to(w[1]); var m: Vector2 = (w[0] + w[1]) / 2; var n: Vector2 = w[2]; if lw < 4.6 or w[3] < 3.5 or m.distance_to(p) > 19: continue
				var str := 99.0; for d in range(1, 13): if _fahrbahn(m + n * d, 0): str = d; break
				if str > 12 or not _frei(m, n, 2.6): continue
				var u := n.orthogonal() * minf(lw - 0.5, 8.5) * 0.45; if not _frei(m + u, n, 1.8) or not _frei(m - u, n, 1.8) or absf(Geo.ground(m.x + u.x + n.x, m.y + u.y + n.y) - Geo.ground(m.x - u.x + n.x, m.y - u.y + n.y)) > 0.9: continue
				var d := m.distance_to(p) + str * 0.5; if d < bd: bd = d; best = [m, n, lw, w[3]]
		if best.is_empty(): continue
		var m: Vector2 = best[0]; var zu := false; for l: Array in L: if m.distance_to(Vector2(l[0], l[1])) < 9.5: zu = true
		for id: String in Laden.ORTE: if m.distance_to(Laden.ORTE[id].ort) < 32: zu = true
		if zu: continue
		var n: Vector2 = best[1]; L.append([_r(m.x), _r(m.y), _r(atan2(n.x, n.y)), _r(minf(best[2] - 0.5, 8.5)), _r(minf(best[3], 14)), Geo.street((m + n * 4).x, (m + n * 4).y), e[2]])
	print("An echten Geschaeften: ", L.size(), " von ", echt.laeden.size()); var ab := L.size()
	for c: Array in C:
		if L.size() - ab >= 16: break
		var m: Vector2 = c[1]; var n: Vector2 = c[2]; var zu := false
		for l: Array in L: if m.distance_to(Vector2(l[0], l[1])) < 10.5: zu = true; break
		for id: String in Laden.ORTE: if m.distance_to(Laden.ORTE[id].ort) < 32: zu = true
		if zu or m.distance_to(Geo.ort("keller")) < 25: continue
		var br := minf(c[3] - 0.5, 8.5); var u := n.orthogonal(); var h := [Geo.ground(m.x + n.x, m.y + n.y), Geo.ground(m.x + n.x + u.x * br / 2, m.y + n.y + u.y * br / 2), Geo.ground(m.x + n.x - u.x * br / 2, m.y + n.y - u.y * br / 2)]
		if je.get(c[5], 0) >= 9: continue
		if h.max() - h.min() > 0.55 or not _frei(m, n, 3.2) or not _frei(m + u * br * 0.45, n, 2.6) or not _frei(m - u * br * 0.45, n, 2.6): continue
		L.append([_r(m.x), _r(m.y), _r(atan2(n.x, n.y)), _r(br), _r(minf(c[4], 14)), c[5], A[L.size() - ab]]); je[c[5]] = je.get(c[5], 0) + 1
	return L
func _arten() -> Array: # haeufige zuerst doppelt, damit es wie ein Ort wirkt; die Reihenfolge ist gemischt
	var A := Gassen.ARTEN.keys(); var B := A + A.filter(func(a: String) -> bool: return a in ["cafe", "imbiss", "friseur", "eis", "kiosk", "blumen", "kneipe", "mode"]); B.shuffle(); return B
func _strahl(p: Vector2, r: Vector2, bis: float) -> float:
	var d := 1.0
	while d < bis:
		if Geo.solid(p.x + r.x * d, p.y + r.y * d, 5.4): return d
		d += 0.25
	return -1
func _ketten(L: Array) -> Array: # Wimpel ueber den Ladenstrassen von Hauswand zu Hauswand
	var K := []
	for r: Array in Geo.roads:
		if r[0] > 4 or r[1] < 0 or not LADENSTRASSEN.has(Geo.names[r[1]]): continue
		var P: PackedVector2Array = r[2]
		for i in P.size() - 1:
			var l := P[i].distance_to(P[i + 1]); var v := (P[i + 1] - P[i]).normalized()
			for t in range(2, int(l), 5):
				var p := P[i] + v * t; var zu := false; for k: Array in K: if p.distance_to(Vector2(k[0] + k[3], k[1] + k[4]) / 2) < 21: zu = true; break
				if zu: continue
				var s := v.orthogonal(); var a := _strahl(p, s, 13); var b := _strahl(p, -s, 13); if a < 0 or b < 0 or a + b < 7: continue
				var q := p + s * a; var w := p - s * b; var y := Geo.ground(p.x, p.y) + 5.6; K.append([_r(q.x), _r(q.y), _r(y), _r(w.x), _r(w.y)])
	return K
func _hecken(L: Array) -> void: # echte Gartenmauern und Hecken, Gauben und Schornsteine aus dem Laserscan (tools/pack-laser.py) -> data/laser.bin
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../daten/laser.json"))); var o := StreamPeerBuffer.new(); var n := 0; var raus := 0; var je := {}; var o2 := StreamPeerBuffer.new(); var m := 0
	for w: Array in D.waende: # x, z, Winkel, Laenge, Hoehe, Breite, Art
		var a := Vector2(w[0], w[1]); var b := Vector2(w[2], w[3]); var l := a.distance_to(b); var v := (b - a) / l; var ab := 0.0; var teile := []; var t := 0.0; var an := -1.0
		while t <= l + 0.01: # nur die Stuecke, die niemandem im Weg stehen
			var p := a + v * t; var frei := not Geo.solid(p.x, p.y, 0.3) and not _fahrbahn(p, 0.45 + w[5] / 2) and not _busnah(p, 1.9) and not VORPLATZ.grow(1).has_point(p) and not _ladennah(p, L, 1.2) and not _spielort(p)
			if frei and an < 0: an = t
			if an >= 0 and (not frei or t + 0.5 > l): var e := t if frei else t - 0.5; if e - an >= 2.0: teile.append([an, e])
			if not frei: an = -1.0
			t += 0.5
		if teile.is_empty(): raus += 1
		for e: Array in teile:
			var p: Vector2 = a + v * (e[0] + e[1]) / 2; o.put_16(roundi(p.x * 10)); o.put_16(roundi(p.y * 10)); o.put_u8(roundi(fposmod(atan2(v.x, v.y), PI) / PI * 255)); o.put_u8(mini(255, roundi((e[1] - e[0]) * 5))); o.put_u8(roundi(w[4] * 50)); o.put_u8(roundi(w[5] * 50) + 128 if w[6] == 1 and w[5] < 2.5 else roundi(w[5] * 50)); n += 1
	for g: Array in D.dach: # Art, x, z, Oberkante, Hoehe, Winkel, Breite, Tiefe
		var c := Vector2i((Vector2(g[1], g[2]) / 4).floor())
		if g[0] == 0:
			if g[4] < 0.65: continue
			var zu := false; for x in range(-1, 2): for y in range(-1, 2): if je.get(c + Vector2i(x, y), 0) > 0: zu = true
			if zu: continue
			je[c] = 1
		o2.put_16(roundi(g[1] * 10)); o2.put_16(roundi(g[2] * 10)); o2.put_16(roundi(g[3] * 10)); o2.put_u8(roundi(g[4] * 50)); o2.put_u8(roundi(fposmod(g[5], TAU) / TAU * 255) if g[0] else 0); o2.put_u8(roundi(g[6] * 20) if g[0] else 0); o2.put_u8(mini(255, roundi(g[7] * 20)) if g[0] else 0); m += 1
	var f := FileAccess.open("res://data/laser.bin", FileAccess.WRITE); f.store_32(n); f.store_32(m); f.store_buffer(o.data_array); f.store_buffer(o2.data_array); f.close(); print("Laserscan: ", n, " Mauern und Hecken (", raus, " weggelassen), ", m, " Dachaufbauten, ", (n * 8 + m * 10) / 1000, " kB")
func _spielort(p: Vector2) -> bool: # Festival, Camp, Rennstrecken und Flugplatz haben eigene Zaeune
	if p.length() < 260: return true
	for q: Array in [[-9, 405, 190], [170, 60, 90]]: if p.distance_to(Vector2(q[0], q[1])) < q[2]: return true
	return false
func _strahl2(p: Vector2, r: Vector2, bis: float) -> float:
	var d := 0.5
	while d < bis:
		if Geo.solid(p.x + r.x * d, p.y + r.y * d, 1.0): return d
		d += 0.5
	return -1
func _schilder() -> Array: # an Kreuzungen: x, z, Winkel, Name, dann Winkel und Name der Querstrasse
	var S := []
	for q in Geo.P.size():
		if not FELD.has_point(Geo.P[q]): continue
		var e: PackedInt32Array = Geo.E[q]; var N := {}
		for k in range(0, e.size(), 3): if e[k + 1] < 5 and e[k + 2] >= 0 and not Geo.names[e[k + 2]].substr(0, 2) in ["K ", "L ", "B ", "A "] and Geo.names[e[k + 2]] != "Festivalzufahrt" and not N.has(Geo.names[e[k + 2]]): var r := Geo.P[e[k]] - Geo.P[q]; N[Geo.names[e[k + 2]]] = atan2(r.x, r.y)
		if N.size() < 2: continue
		var zu := false; for s: Array in S: if Vector2(s[0], s[1]).distance_to(Geo.P[q]) < 22: zu = true; break
		if zu: continue
		var n := N.keys(); var a: float = N[n[0]]; var b: float = N[n[1]]; var w := a + angle_difference(a, b) / 2; var best := Vector2.INF
		for d: float in [5.5, 6.5, 7.5]: for g in [w, w + PI, w + PI / 2, w - PI / 2]: var p := Geo.P[q] + Vector2(sin(g), cos(g)) * d; if best == Vector2.INF and not Geo.road(p.x, p.y) and not Geo.solid(p.x, p.y, 0.5): best = p
		if best == Vector2.INF: continue
		S.append([_r(best.x), _r(best.y), _r(a), n[0], _r(b), n[1]])
	return S
const VORPLATZ := Rect2(-1463, -680, 25, 10) # Bahnhofsvorplatz, eingerichtet in vorplatz.gd
const HALTE := {"Bahnhof": Vector2(-1462, -684), "Poststraße": Vector2(-2060, -968), "Rathaus": Vector2(-2187, -1012), "Lava-Dome": Vector2(-2010, -1390), "Festival": Vector2(0, 76)}
static var echt: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/echt.json")) # aus tools/pack-osm.py
var weg := {}; var ps := {}; var spur := {} # Fahrbahn je Quadratmeter, belegte Plaetze, Buslinie
func _merke(p: Vector2) -> void: var c := Vector2i((p / 16).floor()); ps[c] = ps.get(c, []) + [p]
func _nah(p: Vector2, d: float) -> bool:
	for x in range(-1, 2): for y in range(-1, 2): for q: Vector2 in ps.get(Vector2i((p / 16).floor()) + Vector2i(x, y), []): if p.distance_to(q) < d: return true
	return false
func _fahrbahn(p: Vector2, d: float) -> bool: # liegt p auf einer Strasse oder naeher als d an ihrem Rand?
	for x in range(-6, 7): for y in range(-6, 7): var c := Vector2i(p.floor()) + Vector2i(x, y); if weg.has(c) and (Vector2(c) + Vector2(0.5, 0.5)).distance_to(p) < weg[c] + d: return true
	return false
func _busnah(p: Vector2, d: float) -> bool:
	for x in range(-2, 3): for y in range(-2, 3): for q: Vector2 in spur.get(Vector2i((p / 4).floor()) + Vector2i(x, y), []): if p.distance_to(q) < d: return true
	return false
func _strassen() -> void:
	var T: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/town.json"))
	for k: String in T: for e: Array in T[k].s: _merke(Vector2(e[0], e[1]))
	for q in Geo.P.size():
		if not FELD.has_point(Geo.P[q]): continue
		for k in range(0, Geo.E[q].size(), 3):
			var z := Geo.P[Geo.E[q][k]]; var n := ceili(Geo.P[q].distance_to(z) / 1.0) + 1; var b: float = BREIT[Geo.E[q][k + 1]] / 2
			for i in n: var p := Geo.P[q].lerp(z, i / float(n)); var c := Vector2i(p.floor()); weg[c] = maxf(weg.get(c, 0.0), b)
func _bus() -> Dictionary: # Rundkurs Bahnhof, Innenstadt, Lava-Dome, Festival und zurueck
	var A := AStar2D.new(); var B := PackedFloat32Array(); B.resize(Geo.P.size())
	for q in Geo.P.size(): for k in range(0, Geo.E[q].size(), 3): var t := Geo.E[q][k + 1]; if t < 5: B[q] = maxf(B[q], BREIT[t])
	for q in Geo.P.size(): if B[q] > 0: A.add_point(q, Geo.P[q], 1.0 + maxf(0, 6.5 - B[q]) * 0.6)
	for q in Geo.P.size(): for k in range(0, Geo.E[q].size(), 3): if Geo.E[q][k + 1] < 5 and Geo.E[q][k] > q: A.connect_points(q, Geo.E[q][k])
	var tour := ["Bahnhof", "Poststraße", "Rathaus", "Lava-Dome", "Festival", "Bahnhof"]; var R := PackedInt32Array()
	for i in tour.size() - 1:
		var a := R[-1] if R.size() else A.get_closest_point(HALTE[tour[i]]); var b := A.get_closest_point(HALTE[tour[i + 1]]) if i < tour.size() - 2 else R[0]; var vor := R[-2] if R.size() > 1 else -1; var alt := A.get_point_weight_scale(vor) if vor >= 0 else 1.0
		if vor >= 0: A.set_point_weight_scale(vor, 60)
		var w := A.get_id_path(a, b); if vor >= 0: A.set_point_weight_scale(vor, alt)
		for q in w: if R.is_empty() or R[-1] != q: R.append(q)
	if R[-1] == R[0]: R.resize(R.size() - 1)
	var D := PackedVector2Array(); var n := R.size() # rechts versetzt, alle 1,5 m ein Punkt
	for i in n:
		var a := Geo.P[R[i]]; var b := Geo.P[R[(i + 1) % n]]; var v := (b - a).normalized(); var m := maxi(1, int(a.distance_to(b) / 0.5)); var o := minf(1.6, minf(B[R[i]], B[R[(i + 1) % n]]) / 2 - 1.35)
		for e in m: D.append(a.lerp(b, e / float(m)) + Vector2(-v.y, v.x) * maxf(0, o))
		var c := Geo.P[R[(i + 2) % n]]; var re := Vector2(-v.y, v.x)
		if v.dot((c - b).normalized()) < -0.7: for e in 40: var t := e / 40.0; D.append(b + v * 8.0 * sin(PI * t) + re * (cos(PI * t) * 1.6 + sin(TAU * t) * 3.4)) # Wendeschleife
	for lauf in 3: # Ecken ausrunden
		var F := PackedVector2Array(); var k := D.size()
		for i in k:
			var su := Vector2.ZERO
			for e in range(-9, 10): su += D[posmod(i + e, k)]
			F.append(su / 19)
		D = F
	var W := PackedVector2Array([D[0]]); for p in D: if p.distance_to(W[-1]) >= 1.5: W.append(p)
	var hart_ := 0
	for p in W:
		_spur(p)
		if Geo.solid(p.x, p.y, 1.0): hart_ += 1
	print("Bus: Punkte in Haeusern ", hart_, " von ", W.size()); var H := []; HALTE_ = {"Bahnhof": HALTE.Bahnhof, "Rathaus": HALTE.Rathaus, "Festival": HALTE.Festival, "Lava-Dome": HALTE["Lava-Dome"]}; for h: Array in echt.halte: if not HALTE_.has(h[2]) and not "Bahnhof" in h[2] and not h[2].begins_with("B256"): HALTE_[h[2]] = Vector2(h[0], h[1])
	for name_: String in HALTE_:
		var ziel: Vector2 = HALTE_[name_]; var i := 0; var um := 70.0 if HALTE.has(name_) else 32.0
		while i < W.size(): # jede Vorbeifahrt bekommt einen eigenen Halt
			if W[i].distance_to(ziel) > um: i += 1; continue
			var best := i
			while i < W.size() and W[i].distance_to(ziel) <= um:
				if W[i].distance_to(ziel) < W[best].distance_to(ziel): best = i
				i += 1
			for e: int in [0, 6, -6, 12, -12, 18, -18, 24, -24, 30, -30]:
				var j := posmod(best + e, W.size()); var v := (W[(j + 4) % W.size()] - W[posmod(j - 4, W.size())]).normalized(); var s_ := Vector2(-v.y, v.x); var fertig := false
				if v.dot((W[(j + 9) % W.size()] - W[j]).normalized()) < 0.985: continue
				for d: float in [2.3, 2.7, 3.1, 3.6, 4.2, 5.0]:
					var p := W[j] + s_ * d; if _fahrbahn(p, 0.25) or Geo.solid(p.x, p.y, 0.8) or _busnah(p, 1.75): continue
					var haus := true; for u: Vector2 in [Vector2(-3.4, 0.6), Vector2(-3.4, 2.2), Vector2(-1, 2.2), Vector2(-1, 0.6)]: var z := p + v * u.x + s_ * u.y; if Geo.solid(z.x, z.y, 0.8) or _fahrbahn(z, 0.1): haus = false
					H.append([j, name_, _r(p.x), _r(p.y), _r(atan2(-s_.x, -s_.y)), int(haus)]); _merke(p); fertig = true; break
				if fertig: break
	H.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); var fl := []; for p in W: fl.append_array([snappedf(p.x, 0.1), snappedf(p.y, 0.1)])
	return {weg = fl, halte = H}
var HALTE_ := {}
func _spur(p: Vector2) -> void: var c := Vector2i((p / 4).floor()); spur[c] = spur.get(c, []) + [p]
func _ladennah(p: Vector2, L: Array, d: float) -> bool:
	for l: Array in L: var v := p - Vector2(l[0], l[1]); var n := Vector2(sin(l[2]), cos(l[2])); if absf(v.dot(n.orthogonal())) < l[3] / 2 + d and v.dot(n) > -1 and v.dot(n) < 5.5: return true
	return false
func _moebel(L: Array) -> Array: # x, z, Blickwinkel, Art: 0 Bank mit Eimer, 1 Poller, 2 Pflanzkuebel, 3 Briefkasten, 4 Stromkasten, 5 Raeder, 6 Litfasssaeule
	var M := []; var NR := {"bank": 0, "poller": 1, "post": 3, "strom": 4, "raeder": 5, "eimer": 7, "hydrant": 8, "glas": 9, "info": 10, "picknick": 11, "lader": 12, "automat": 13, "block": 14, "stein": 14}
	for e: Array in echt.dinge: # was wirklich dort steht
		var p := Vector2(e[0], e[1]); if not NR.has(e[2]) or Geo.solid(p.x, p.y, 0.5) or _busnah(p, 1.7) or VORPLATZ.grow(2).has_point(p) or _ladennah(p, L, 0.5): continue
		if _fahrbahn(p, 0.1) and not e[2] in ["poller", "block"]: continue
		var w: float = 0.0 if e[3] == null else e[3]
		if e[3] == null: var bd := 14.0; for u in 16: for d in range(1, 14): var q := p + Vector2.from_angle(u * PI / 8) * d; if d < bd and _fahrbahn(q, 0): bd = d; w = atan2(q.x - p.x, q.y - p.y)
		_merke(p); M.append_array([_r(p.x), _r(p.y), _r(w), NR[e[2]]])
	print("Echte Dinge: ", M.size() / 4); var folge := [2, 0, 1, 4, 2, 5, 3, 0, 1, 2, 6, 5]; var nr := 0
	for r: Array in Geo.roads:
		if r[0] > 4 or r[1] < 0 or not LADENSTRASSEN.has(Geo.names[r[1]]): continue
		var P: PackedVector2Array = r[2]
		for i in P.size() - 1:
			var l := P[i].distance_to(P[i + 1]); var v := (P[i + 1] - P[i]).normalized()
			for t in range(3, int(l), 4): for seite: float in [1.0, -1.0]:
				var art: int = folge[nr % folge.size()]; var gr: float = [1.1, 0.2, 0.7, 0.4, 0.6, 1.1, 0.8][art]; var s_ := v.orthogonal() * seite; var p: Vector2 = P[i] + v * t + s_ * (BREIT[r[0]] / 2 + gr + 0.35)
				if _nah(p, 13) or _fahrbahn(p, gr - 0.05) or _ladennah(p, L, 1.5) or _busnah(p, 1.6 + gr) or VORPLATZ.grow(2).has_point(p): continue
				var gut := true; for u in 8: var q: Vector2 = p + Vector2.from_angle(u * PI / 4) * (gr + 0.25); if Geo.solid(q.x, q.y, 0.6): gut = false
				if gut: nr += 1; _merke(p); M.append_array([_r(p.x), _r(p.y), _r(atan2(-s_.x, -s_.y)), art])
	return M
func _parken(L: Array) -> Array: # Autos halb auf dem Gehweg wie im Ort ueblich: x, z, Winkel, Zufall
	var A := []; var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../daten/laser.json")))
	for e: Array in D.autos: # so standen sie beim Ueberflug
		var p := Vector2(e[0], e[1]); if _nah(p, 3.0) or _fahrbahn(p, -0.4) or Geo.solid(p.x, p.y, 0.5) or _busnah(p, 2.4) or _ladennah(p, L, 1) or VORPLATZ.grow(3).has_point(p) or p.length() < 260: continue
		_merke(p); A.append_array([_r(p.x), _r(p.y), _r(e[2] + (PI if randf() < 0.5 else 0.0)), _r(0.7 if e[3] > 1.75 else randf() * 0.6)])
	print("Echte Parkplaetze: ", A.size() / 4)
	for r: Array in Geo.roads:
		if r[0] < 2 or r[0] > 4: continue
		var P: PackedVector2Array = r[2]
		for i in P.size() - 1:
			var m := (P[i] + P[i + 1]) / 2; if m.distance_to(Vector2(-2130, -1100)) > 620 and m.distance_to(Vector2(-1480, -700)) > 330: continue
			var l := P[i].distance_to(P[i + 1]); var v := (P[i + 1] - P[i]).normalized(); var t := randf_range(4, 12)
			while t < l - 4:
				var s_ := v.orthogonal() * (1.0 if randf() < 0.5 else -1.0); var p: Vector2 = P[i] + v * t + s_ * (BREIT[r[0]] / 2 + 0.75); t += 5.8 if randf() < 0.55 else randf_range(9, 26)
				if _nah(p, 5.4) or _ladennah(p, L, 3) or _busnah(p, 2.6) or VORPLATZ.grow(4).has_point(p) or _fahrbahn(p + s_ * 0.8, 0.9): continue
				var gut := true; for u: float in [-3.2, -1.6, 0.0, 1.6, 3.2]: for w: float in [-0.9, 0.0, 1.3]: var q: Vector2 = p + v * u + s_ * w; if Geo.solid(q.x, q.y, 0.5): gut = false
				if absf(Geo.ground(p.x + s_.x, p.y + s_.y) - Geo.ground(p.x - s_.x, p.y - s_.y)) > 0.4: gut = false
				if gut: _merke(p); A.append_array([_r(p.x), _r(p.y), _r(atan2(v.x, v.y) + (0.0 if s_.dot(Vector2(-v.y, v.x)) > 0 else PI)), _r(randf() * 0.9)])
	return A
