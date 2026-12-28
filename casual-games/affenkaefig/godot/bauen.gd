class_name Bauen extends Node3D
# Selbst gebaute Teile auf einem 3-m-Raster: Wand, Rampe, Boden und Block. Man kann darauf laufen und dahinter in Deckung gehen
const G := 3.0
const TEILE := ["wand", "rampe", "boden", "block"]
const NAMEN := {"wand": "Wand", "rampe": "Rampe", "boden": "Boden", "block": "Block"}
var netz: Netz; var teile := {}; var vorschau := MeshInstance3D.new(); var netze := {}; var stoffe := {}; var geist := StandardMaterial3D.new()
func _init() -> void:
	for t: String in TEILE: netze[t] = _netz(t)
	geist.albedo_color = Color(0.3, 0.75, 1, 0.38); geist.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; geist.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; geist.cull_mode = BaseMaterial3D.CULL_DISABLED; vorschau.material_override = geist; vorschau.visible = false; vorschau.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(vorschau)
	for t: String in ["holz", "block"]: var m := ShaderMaterial.new(); m.shader = load("res://shaders/bauteil.gdshader"); m.set_shader_parameter("block", 1.0 if t == "block" else 0.0); stoffe[t] = m
func _netz(t: String) -> Mesh:
	if t != "rampe":
		var b := BoxMesh.new(); b.size = {"wand": Vector3(G, G, 0.2), "boden": Vector3(G, 0.18, G), "block": Vector3(G, G, G)}[t]; return b
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(-1); var h := G / 2; var P := [Vector3(-h, -h, -h), Vector3(h, -h, -h), Vector3(h, h, h), Vector3(-h, h, h), Vector3(-h, -h - 0.2, -h), Vector3(h, -h - 0.2, -h), Vector3(h, h - 0.2, h), Vector3(-h, h - 0.2, h)]
	for f: Array in [[0, 1, 2, 3], [7, 6, 5, 4], [3, 2, 6, 7], [1, 0, 4, 5], [2, 1, 5, 6], [0, 3, 7, 4]]: for k: int in [0, 1, 2, 0, 2, 3]: st.add_vertex(P[f[k]])
	st.generate_normals(); return st.commit()
static func zelle(x: float, z: float) -> Vector2i: return Vector2i(floori(x / G), floori(z / G))
static func grund(z: Vector2i) -> float: return Geo.ground((z.x + 0.5) * G, (z.y + 0.5) * G)
# Wo ein Teil landet: Blickrichtung in 90-Grad-Schritten, Ebene nach Fusshoehe und Blickneigung
func platz(t: String, p: Vector3, fuss: float, blick: Vector2) -> Dictionary:
	var d := posmod(roundi(blick.x / (PI / 2)), 4); var r := Vector2i(roundi(sin(d * PI / 2)), roundi(cos(d * PI / 2))); var z := zelle(p.x, p.z)
	if t != "wand": z = zelle(p.x + r.x * 2.4, p.z + r.y * 2.4)
	var e := maxi(0, roundi((fuss - grund(z)) / G + (0.6 if blick.y < 0.0 else 0.0)))
	return {t = t, z = z, e = e, d = d, k = schluessel(t, z, e, d)}
static func schluessel(t: String, z: Vector2i, e: int, d: int) -> String: return "%s%d,%d,%d" % ["b" if t in ["block", "rampe"] else t + str(d) if t == "wand" else t, z.x, z.y, e] # wie in ../server/server.mjs
static func lage(q: Dictionary) -> Transform3D:
	var m := Vector3((q.z.x + 0.5) * G, grund(q.z) + q.e * G, (q.z.y + 0.5) * G); var b := Basis(Vector3.UP, q.d * PI / 2)
	match q.t:
		"wand": m += b * Vector3(0, G / 2, G / 2)
		"boden": m.y += 0.02
		_: m.y += G / 2
	return Transform3D(b, m)
func zeige(q) -> void:
	vorschau.visible = q != null
	if q != null: vorschau.mesh = netze[q.t]; vorschau.transform = lage(q); geist.albedo_color = Color(1, 0.25, 0.2, 0.38) if teile.has(q.k) else Color(0.3, 0.75, 1, 0.38)
func setze(q: Dictionary) -> bool:
	if teile.has(q.k) or teile.size() > 700: return false
	var o := MeshInstance3D.new(); o.mesh = netze[q.t]; o.transform = lage(q); o.material_override = stoffe["block" if q.t == "block" else "holz"]; add_child(o); q.o = o; q.hp = 150.0; teile[q.k] = q; return true
func schaden(k: String, n: float) -> bool: # wahr, wenn es zerbricht
	if not teile.has(k): return false
	if teile[k].get("fern", false): netz.bruch(k, n); return false # gemeinsame Teile zerbricht der Server
	teile[k].hp -= n
	if teile[k].hp > 0: return false
	teile[k].o.queue_free(); teile.erase(k); return true
func leeren(alle := false) -> void: # gemeinsame Teile bleiben stehen
	for k: String in teile.keys(): if alle or not teile[k].get("fern", false): weg(k)
func weg(k: String) -> bool:
	if not teile.has(k): return false
	teile[k].o.queue_free(); teile.erase(k); return true
func _um(x: float, z: float) -> Array:
	var l := []
	if teile.is_empty(): return l
	var c := zelle(x, z)
	for q: Dictionary in teile.values(): if absi(q.z.x - c.x) < 2 and absi(q.z.y - c.y) < 2: l.append(q)
	return l
# Hoechste Flaeche unter den Fuessen, absolute Hoehe
func boden(x: float, z: float, y: float) -> float:
	var h := -1e9
	for q: Dictionary in _um(x, z):
		if q.t == "wand": continue
		var l: Vector3 = lage(q).affine_inverse() * Vector3(x, 0, z); if absf(l.x) > G / 2 + 0.25 or absf(l.z) > G / 2 + 0.25: continue
		var o: float = grund(q.z) + q.e * G + (0.11 if q.t == "boden" else G if q.t == "block" else clampf(l.z + G / 2, 0, G))
		if o <= y + (1.0 if q.t == "rampe" else 0.6): h = maxf(h, o)
	return h
func stosse(p: Vector3, r: float, y: float) -> Vector3: # y absolut
	for q: Dictionary in _um(p.x, p.y):
		if q.t in ["boden", "rampe"]: continue
		var u: float = grund(q.z) + q.e * G
		if y > u + G - 0.65 or y + 1.6 < u: continue
		var T := lage(q); var l: Vector3 = T.affine_inverse() * Vector3(p.x, T.origin.y, p.y); var hx := G / 2; var hz := 0.1 if q.t == "wand" else G / 2; var c := Vector3(clampf(l.x, -hx, hx), 0, clampf(l.z, -hz, hz)); var d := Vector3(l.x - c.x, 0, l.z - c.z); var w := d.length()
		if w >= r: continue
		if w < 0.001: d = Vector3(signf(l.x) if hx - absf(l.x) < hz - absf(l.z) else 0.0, 0, 0.0 if hx - absf(l.x) < hz - absf(l.z) else (signf(l.z) if l.z != 0 else 1.0)); c = Vector3(hx * d.x if d.x else l.x, 0, hz * d.z if d.z else l.z); w = 0
		else: d /= w
		var n := T * (c + d * (r + 0.01)); var nd := T.basis * d; Geo.n = Vector2(nd.x, nd.z); p = Vector3(n.x, n.z, maxf(p.z, r - w))
	return p
func treffer(p: Vector3) -> String: # welches Teil liegt an diesem Punkt
	for q: Dictionary in _um(p.x, p.z):
		var l: Vector3 = lage(q).affine_inverse() * p; var h := G / 2 + 0.05
		if absf(l.x) > h or absf(l.y) > h or absf(l.z) > h: continue
		if q.t == "block" or q.t == "wand" and absf(l.z) < 0.35 or q.t == "boden" and absf(l.y) < 0.3 or q.t == "rampe" and absf(l.y - l.z) < 0.45: return q.k
	return ""
