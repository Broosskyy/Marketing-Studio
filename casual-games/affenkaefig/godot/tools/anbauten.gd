extends SceneTree
# Baut data/anbauten.bin: Grundrisse fuer sichtbare Haeuser und Anbauten, die in haeuser.bin fehlen.
# Aufruf im Ordner godot: godot --headless --path . -s tools/anbauten.gd
const RAND := 0.06
var knoten := {}
func _init() -> void:
	Geo.load_height(); Geo.load_houses(true); Geo.load_roads(); var out := PackedFloat32Array(); var n := 0; var fl := 0.0
	for q in Geo.P: var z := Vector2i(floori(q.x / 64), floori(q.y / 64)); knoten[z] = knoten.get(z, []) + [q]
	for ord: String in ["t", "f"]:
		for f in DirAccess.get_files_at("res://data/" + ord):
			if not f.ends_with(".haus.res"): continue
			var k := f.get_slice(".", 0).split("_"); var c := Vector3(int(k[0]) * 256, 0, int(k[1]) * 256); var F := (load("res://data/%s/%s" % [ord, f]) as Mesh).get_faces()
			for g: Array in _gruppen(F, c):
				if g[1] < 3.0 or g[1] < g[2] * 0.12: continue # schon abgedeckt
				for p: PackedVector2Array in _umriss(g[0]):
					var m := Vector2.ZERO; for q in p: m += q
					m /= p.size(); if Hallen.drin(m) >= 0: continue
					var b := Geo.ground(m.x, m.y); var lo: float = g[3]; var hi: float = g[4]; var h := (hi if hi - lo < 0.8 else lerpf(lo, hi, 0.75)) - b
					if h < 1.6 or _flaeche(p) < 2.5 or _durchfahrt(p): continue
					out.append_array([m.x, m.y, h, b, p.size()]); n += 1
					for q in p: out.append_array([q.x - m.x, q.y - m.y])
				fl += g[1]
	var d := FileAccess.open("res://data/anbauten.bin", FileAccess.WRITE); d.store_buffer(out.to_byte_array()); d.close(); print("Anbauten ", n, ", ", int(fl), " m2, ", out.size() * 4 / 1000, " kB"); quit()
func _gruppen(F: PackedVector3Array, c: Vector3) -> Array: # Dachdreiecke, die Eckpunkte teilen: [Dreiecke, offene Flaeche, Flaeche, tiefster, hoechster Punkt]
	var chef := PackedInt32Array(); var ecke := {}; var T := []; var frei := []
	for i in range(0, F.size(), 3):
		var nn := (F[i + 2] - F[i]).cross(F[i + 1] - F[i]); var a := nn.length() / 2; if a < 0.05 or absf(nn.y) / (a * 2) < 0.2: continue
		var m := (F[i] + F[i + 1] + F[i + 2]) / 3 + c; if m.y - Geo.ground(m.x, m.z) < 1.6: continue
		var id := T.size(); chef.append(id); T.append([F[i] + c, F[i + 1] + c, F[i + 2] + c, a * absf(nn.y) / (a * 2)]); frei.append(not Geo.solid(m.x, m.z, 0.5))
		for j in 3:
			var e := Vector3i((F[i + j] * 20).round())
			if ecke.has(e): chef[_top(chef, id)] = _top(chef, ecke[e])
			else: ecke[e] = id
	var G := {}
	for id in T.size():
		var w := _top(chef, id); if not G.has(w): G[w] = [[], 0.0, 0.0, 1e9, -1e9]
		var g: Array = G[w]; var t: Array = T[id]; g[0].append(PackedVector2Array([Vector2(t[0].x, t[0].z), Vector2(t[1].x, t[1].z), Vector2(t[2].x, t[2].z)])); g[2] += t[3]; if frei[id]: g[1] += t[3]
		for j in 3: g[3] = minf(g[3], t[j].y); g[4] = maxf(g[4], t[j].y)
	return G.values()
func _flaeche(p: PackedVector2Array) -> float:
	var a := 0.0; for i in p.size(): a += p[i - 1].cross(p[i])
	return absf(a) / 2
func _durchfahrt(p: PackedVector2Array) -> bool: # fuehrt ein Weg hindurch, bleibt es offen
	var a := p[0]; var b := p[0]; for q in p: a = a.min(q); b = b.max(q)
	for i in range(floori(a.x / 64), floori(b.x / 64) + 1): for j in range(floori(a.y / 64), floori(b.y / 64) + 1): for q: Vector2 in knoten.get(Vector2i(i, j), []): if Geometry2D.is_point_in_polygon(q, p) and not Geo.solid(q.x, q.y, 0.5): return true
	return false
func _top(chef: PackedInt32Array, i: int) -> int:
	while chef[i] != i: i = chef[i]
	return i
func _umriss(D: Array) -> Array: # Dreiecke zu Umrissen verschmelzen
	var L: Array[PackedVector2Array] = []
	for d: PackedVector2Array in D:
		if Geometry2D.is_polygon_clockwise(d): d.reverse()
		var o := Geometry2D.offset_polygon(d, RAND); if o.is_empty(): continue
		var p: PackedVector2Array = o[0]; var i := 0
		while i < L.size():
			var r := Geometry2D.merge_polygons(L[i], p).filter(func(q: PackedVector2Array) -> bool: return not Geometry2D.is_polygon_clockwise(q))
			if r.size() == 1: p = r[0]; L.remove_at(i); i = 0
			else: i += 1
		L.append(p)
	var out := []
	for p in L:
		for q: PackedVector2Array in Geometry2D.offset_polygon(p, -RAND): var s := _glatt(q); if s.size() > 2: out.append(s)
	return out
func _glatt(p: PackedVector2Array) -> PackedVector2Array: # Punkte auf einer Geraden weglassen
	var i := 0
	while i < p.size() and p.size() > 3:
		var a := p[i - 1]; var b := p[(i + 1) % p.size()]
		if Geometry2D.get_closest_point_to_segment(p[i], a, b).distance_to(p[i]) < 0.12: p.remove_at(i)
		else: i += 1
	return p
