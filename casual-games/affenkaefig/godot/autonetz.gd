class_name Autonetz
# Autos aus tools/modell/auto.py: je Typ Karosserie und Rad, jeweils fein und grob
const ART := {"kombi": ["kombi", "klein", "limo", "suv"], "sport": ["sport"], "van": ["van"], "patrol": ["suv"], "bus": ["bus"]}
const LACK := ["8c0f16", "d9dad8", "101114", "17396f", "7d838a", "b9bec4", "1c4a33", "b06a08", "3a4046", "5a1a1e", "23506e", "c9c2b2"]
static var netze := {}; static var stoffe := {}; static var glas: ShaderMaterial
static func da() -> bool: return ResourceLoader.exists("res://data/autos/kombi.res") # im Browserpaket nicht dabei
static func hol(n: String) -> Array: # [Karosserie fein, grob, Rad fein, grob], Raeder je [links, rechts]
	if not netze.has(n): netze[n] = load("res://data/autos/%s.res" % n).get_meta("n")
	return netze[n]
static func stoff(farbe: String, zwei: String) -> ShaderMaterial:
	var k := farbe + zwei; if not stoffe.has(k): var m := ShaderMaterial.new(); m.shader = load("res://shaders/auto_neu.gdshader"); m.set_shader_parameter("lack", Color(farbe)); m.set_shader_parameter("lack2", Color(zwei)); stoffe[k] = m
	return stoffe[k]
static func _teil(g: Node3D, m: Mesh, s: Material, fein: bool, grenze: float) -> MeshInstance3D:
	var o := MeshInstance3D.new(); o.mesh = m; for i in m.get_surface_count(): o.set_surface_override_material(i, glas if i == 1 else s)
	if fein: o.visibility_range_end = grenze
	else: o.visibility_range_begin = grenze; o.visibility_range_end = 420
	g.add_child(o); return o
static func baue(typ: String, r: float, raeder: Array[Node3D], eltern: Node3D) -> Node3D: # Karosserie; Raeder kommen in eltern und in die Liste
	if not glas: glas = ShaderMaterial.new(); glas.shader = load("res://shaders/auto_glas.gdshader")
	var L: Array = ART[typ]; var n: String = L[int(r * 8) % L.size()]; var H := hol(n); var g := Node3D.new(); var grenze := 38.0 if Himmel.stark() else 20.0
	var farbe: String = "e39a00" if typ == "patrol" else "8c0f16" if typ in ["van", "bus"] else LACK[int(fposmod(r * 61.7, 1.0) * LACK.size())]; var s := stoff(farbe, "d8cfb8" if typ == "van" else "f0a000" if typ == "bus" else farbe)
	_teil(g, H[0], s, true, grenze); _teil(g, H[1], s, false, grenze)
	if typ == "patrol":
		Karosse._kiste(g, Vector3(1.1, 0.06, 0.26), Vector3(0, 1.72, -0.35), "121215", 0.4); for e: float in [-0.32, 0.32]: Karosse._kiste(g, Vector3(0.44, 0.1, 0.22), Vector3(e, 1.79, -0.35), "ffb000", 0.2, 5.0)
		for e: float in [-1.0, 1.0]: var t := Bau.schrift_label("SECURITY", 1.5, Color("#101013"), 130); t.position = Vector3(e * 0.975, 0.74, 0.0); t.rotation.y = e * PI / 2; t.visibility_range_end = 60; g.add_child(t)
	var f: Vector3 = RAD[n]
	if eltern: for z: float in [f.x, f.y]: for e: float in [-1.0, 1.0]:
		var w := Node3D.new(); w.rotation_order = EULER_ORDER_YXZ; w.position = Vector3(e * SPUR[n], f.z, z); eltern.add_child(w); raeder.append(w); _teil(w, H[2][0 if e < 0 else 1], s, true, grenze); _teil(w, H[3][0 if e < 0 else 1], s, false, grenze)
	return g
const RAD := {"kombi": Vector3(1.3, -1.25, 0.34), "klein": Vector3(1.2, -1.2, 0.33), "limo": Vector3(1.36, -1.34, 0.345), "suv": Vector3(1.35, -1.3, 0.38), "sport": Vector3(1.4, -1.35, 0.36), "van": Vector3(1.5, -1.45, 0.38), "bus": Vector3(3.2, -3.1, 0.48)}
const SPUR := {"kombi": 0.795, "klein": 0.765, "limo": 0.8, "suv": 0.83, "sport": 0.825, "van": 0.875, "bus": 1.1}
