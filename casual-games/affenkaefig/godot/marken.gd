class_name Marken extends Node3D
# Werbung im Spiel: Banner, Plakatwaende, Bauzaun mit Sichtschutz, Jahrgangs-Allee, Luftschiff, Drohnenshow.
# Eigene Schriftzuege aus tools/marken.py, keine offiziellen Logos.
enum { FESTIVAL, DATUM, RHEIN, RHEIN2, EVT, EVT2, TEA, TEA2, P_AFFE, P_RAUS, P_PLATTE, P_WELLE, P_BUEHNE, P_TON, P_BAHN, P_GAS, P_BAR, P_PARTNER, J24, J25, J26, J27 }
const DURCH := [["south", Vector2(-8, 121), Vector2(8, 121)]]
# Umriss des Festivals; true heisst: ab hier ein offenes Tor bis zum naechsten Punkt
const UMRISS := [[8, 121, false], [100, 121, false], [104, 70, true], [104.6, 60, false], [107, 16, false], [165, 8, false], [165, -78, false], [122, -120, false], [118, -212, false], [34, -196, true], [20, -193, false], [-125, -166, false], [-266, -116, false], [-266, 14, true], [-266, 26, false], [-266, 96, false], [-180, 121, false], [-8, 121, true]]
static var bild: Texture2D; static var mat: ShaderMaterial; static var zaun: ShaderMaterial
var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var I := PackedInt32Array(); var L := PackedColorArray()
var luftschiff := Node3D.new(); var drohnen: MultiMeshInstance3D; var punkte := PackedByteArray(); var show_t := 0.0; const ND := 400
var props: Array[Node3D] = []
static func atlas() -> Texture2D:
	if not bild: var im := Image.new(); im.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://data/marken.bin")); im.generate_mipmaps(); bild = ImageTexture.create_from_image(im)
	return bild
static func feld(m: int) -> Rect2: # Lage im Atlas 2048 x 2560
	if m < 8: return Rect2((m % 2) * 0.5, (m / 2) * 0.1, 0.5, 0.1)
	if m < 18: var i := m - 8; return Rect2((i % 5) * 409 / 2048.0, 0.4 + (i / 5) * 0.2, 409 / 2048.0, 0.2)
	return Rect2((m - 18) * 0.25, 0.8, 0.25, 0.2)
func tafel(T: Transform3D, b: float, h: float, m: int, hell := 0.25, beide := true) -> void: # Mitte, Blick nach +z
	var r := feld(m).grow(-0.0006)
	for s: float in ([1.0, -1.0] if beide else [1.0]):
		var o := V.size(); var n := T.basis * Vector3(0, 0, s)
		for e: Vector2 in [Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			V.append(T * Vector3(e.x * b / 2 * s, e.y * h / 2, 0.02 * s)); N.append(n.normalized()); L.append(Color(hell, 0, 0)); U.append(r.position + Vector2((e.x + 1) / 2 * r.size.x, (1 - e.y) / 2 * r.size.y))
		for k: int in [0, 1, 2, 0, 2, 3]: I.append(o + k)
func fertig(weit := 0.0) -> MeshInstance3D: # gesammelte Tafeln zu einem Netz
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_COLOR] = L; a[Mesh.ARRAY_INDEX] = I
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); V = PackedVector3Array(); N = PackedVector3Array(); U = PackedVector2Array(); L = PackedColorArray(); I = PackedInt32Array()
	if not mat: mat = ShaderMaterial.new(); mat.shader = load("res://shaders/marke.gdshader"); mat.set_shader_parameter("bild", atlas())
	var o := MeshInstance3D.new(); o.mesh = m; o.material_override = mat; o.visibility_range_end = weit; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return o
static func steh(x: float, z: float, w: float, y := 0.0) -> Transform3D: return Transform3D(Basis(Vector3.UP, w), Vector3(x, Geo.ground(x, z) + y, z))
func _init(stufe: int) -> void:
	if stufe < 0: return # nur als Werkzeug fuer Tafeln
	_zaun(stufe); _allee(); _plakate(); _schiff(); _drohnen(); _wagen()
func _zaun(stufe: int) -> void: # Bauzaun: verzinkte Felder 3,5 x 2 m auf Betonfuessen, dazwischen Werbeplanen
	var folge := [FESTIVAL, -1, RHEIN, EVT, -1, TEA, DATUM, -1, EVT2, RHEIN2, TEA2, -1]; var nr := 0
	for i in UMRISS.size():
		var A: Array = UMRISS[i]; var B: Array = UMRISS[(i + 1) % UMRISS.size()]
		if A[2]: _tor(Vector2(A[0], A[1]), Vector2(B[0], B[1])); continue
		var a := Vector2(A[0], A[1]); var b := Vector2(B[0], B[1]); var n := maxi(1, roundi(a.distance_to(b) / 3.5)); var d := (b - a) / n; var w := atan2(d.x, d.y) - PI / 2; var q := Quader.new()
		for k in n:
			var p := a + d * (k + 0.5); var T := steh(p.x, p.y, w); var br := d.length() - 0.06; q.T = T
			q.kiste(Vector3(br, 1.86, 0.02), Vector3(0, 1.07, 0), "9aa2a8", 0.45, 0, 5)
			for s: float in [-1.0, 1.0]: q.rohr(Vector3(s * br / 2, 0.08, 0), Vector3(s * br / 2, 2.06, 0), 0.022, 0.022, "b4bcc2", 0.35, 5, 0, false)
			for h: float in [0.14, 2.02]: q.rohr(Vector3(-br / 2, h, 0), Vector3(br / 2, h, 0), 0.022, 0.022, "b4bcc2", 0.35, 5, 0, false)
			q.kiste(Vector3(0.22, 0.14, 0.7), Vector3(-d.length() / 2, 0.07, 0), "6a6a66", 0.9, 0, 2)
			if k % 2 == 0 and k + 1 < n:
				var m: int = folge[nr % folge.size()]; nr += 1; var e := a + d * (k + 1); var h1 := Geo.ground(a.x + d.x * k, a.y + d.y * k); var h2 := Geo.ground(a.x + d.x * (k + 2), a.y + d.y * (k + 2)); var X := Vector3(d.x * 2, h2 - h1, d.y * 2).normalized(); var Z := X.cross(Vector3.UP).normalized() * 1.0
				var bas := Basis(X, Z.cross(X).normalized() * 1.0, Z); bas.y = bas.z.cross(bas.x).normalized(); var ort := Vector3(e.x, (h1 + h2) / 2 + 1.08, e.y)
				if m >= 0: tafel(Transform3D(bas, ort), d.length() * 2 - 0.2, 1.7, m, 0.12)
			if k % 4 == 0: var c1 := a + d * k; var c2 := a + d * mini(n, k + 4); var qd := (c2 - c1).orthogonal().normalized() * 0.15; Geo.koerper((c1 + c2) / 2, 2.05, Geo.ground(p.x, p.y), [c1 + qd, c2 + qd, c2 - qd, c1 - qd])
		q.T = Transform3D(); var o := q.bau(420, false); add_child(o); add_child(fertig(700))
func _tor(a: Vector2, b: Vector2) -> void: # Durchlass mit Masten und Werbebalken
	var m := (a + b) / 2; var w := atan2(b.x - a.x, b.y - a.y) - PI / 2; var l := a.distance_to(b); var q := Quader.new(); var T := steh(m.x, m.y, w); q.T = T
	if m.distance_to(Vector2(0, 121)) < 3: return # Haupteingang hat seinen eigenen Bogen
	for s: float in [-1.0, 1.0]: q.traverse(Vector3(s * l / 2, 0, 0), Vector3(s * l / 2, 5.4, 0), 0.45); q.kiste(Vector3(1.1, 0.5, 1.1), Vector3(s * l / 2, 0.25, 0), "6a6a66", 0.9, 0, 2)
	q.traverse(Vector3(-l / 2, 5.4, 0), Vector3(l / 2, 5.4, 0), 0.45); add_child(q.bau(600)); tafel(T * Transform3D(Basis(), Vector3(0, 4.2, 0)), minf(l - 1, 8.0), minf(l - 1, 8.0) / 4, FESTIVAL, 0.6)
func _allee() -> void: # vom Eingang aus: vier Boegen, einer je Jahrgang
	var q := Quader.new(); var farben := ["78e68c", "5abeff", "ff6ebe", "ffb80a"]
	for i in 4:
		var z := 176.0 - i * 13; var T := steh(0, z, 0); q.T = T; var br := 6.0 + (1.6 if i == 3 else 0.0); var h := 6.4 + (1.4 if i == 3 else 0.0)
		for s: float in [-1.0, 1.0]:
			q.traverse(Vector3(s * br, 0, 0), Vector3(s * br, h, 0), 0.6); q.kiste(Vector3(1.3, 0.35, 1.3), Vector3(s * br, 0.17, 0), "26262b", 0.7); q.stab(Vector3(s * br, 0.4, 0.36), Vector3(s * br, h, 0.36), 0.1, farben[i], 0.3, -4.0)
			tafel(T * Transform3D(Basis(), Vector3(s * br, 2.4, 0.45)), 2.3, 2.3, J24 + i, 0.55); Festival.block(T, s * br - 0.7, s * br + 0.7, -0.7, 0.7, h)
		q.traverse(Vector3(-br, h, 0), Vector3(br, h, 0), 0.6); q.stab(Vector3(-br, h + 0.4, 0.3), Vector3(br, h + 0.4, 0.3), 0.12, farben[i], 0.3, -4.0)
		var t := Bau.schild(["2024", "2025", "2026", "JUBILÄUM 2027"][i], 3.8 if i < 3 else 8.6, Color("#17171b")); t.position = T * Vector3(0, h - 0.9 - (0.5 if i == 3 else 0.0), 0); add_child(t)
	q.T = Transform3D(); add_child(q.bau(700)); add_child(fertig(600))
func _wand(q: Quader, x: float, z: float, w: float, motiv: int) -> void: # Grossflaeche am Strassenrand
	var T := steh(x, z, w); q.T = T; var breit := motiv < 8; var b := 8.4 if breit else 3.0; var h := 2.1 if breit else 3.75; var y := 1.5 + h / 2
	for s: float in [-0.7, 0.7]: q.kiste(Vector3(0.16, y + h / 2, 0.16), Vector3(s * b / 2, (y + h / 2) / 2, -0.12), "5a6068", 0.5)
	q.kiste(Vector3(b + 0.24, h + 0.24, 0.12), Vector3(0, y, -0.02), "2a2e34", 0.5); tafel(T * Transform3D(Basis(), Vector3(0, y, 0.05)), b, h, motiv, 0.35, false)
	for s: float in [-0.5, 0.0, 0.5]: q.kiste(Vector3(0.3, 0.08, 0.14), Vector3(s * b * 0.8, y + h / 2 + 0.3, 0.5), "fff0d0", 0.3, 2.2)
	q.T = Transform3D(); Festival.block(T, -b / 2, b / 2, -0.25, 0.15, y + h / 2)
func _plakate() -> void: # am Weg vom Bahnhof zum Festival und im Ort
	var q := Quader.new(); var n := 0; var motive := [P_AFFE, TEA2, P_PLATTE, FESTIVAL, P_BUEHNE, P_RAUS, RHEIN, P_BAHN, P_PARTNER, EVT, P_WELLE, P_GAS, DATUM, P_TON, P_BAR]
	for weg: Array in [[Vector2(-1446, -690), Vector2(0, 150), 118.0], [Vector2(-2187, -1000), Vector2(-1460, -690), 150.0], [Vector2(-1860, -1640), Vector2(-2187, -1000), 190.0]]:
		var R := Geo.route(weg[0], weg[1]); var rest := 40.0
		for i in range(1, R.size()):
			var d := R[i] - R[i - 1]; rest -= d.length(); if rest > 0 or d.length() < 3: continue
			var r := d.normalized(); var s := Vector2(-r.y, r.x) # rechte Seite
			for v: float in [7.5, 9.0, 11.0, -8.5, -10.5]:
				var p := R[i] + s * v; var frei := not Geo.road(p.x, p.y) and Geo.push(p.x, p.y, 4.0).z < 0.01 and not Geo.water(p.x, p.y)
				for e: float in [-4.2, 4.2]: var c := p + Vector2(-s.x, -s.y).rotated(0.5) * e; frei = frei and not Geo.road(c.x, c.y)
				if frei: var blick := -r + s * (-0.55 if v > 0 else 0.55); _wand(q, p.x, p.y, atan2(blick.x, blick.y), motive[n % motive.size()]); n += 1; rest = weg[2]; props.append(null); break
	add_child(q.bau(500)); add_child(fertig(520))
func _schiff() -> void: # Luftschiff mit Laufwerbung
	var q := Quader.new(); var st := []
	for i in 15: var u := i / 14.0; var r := 4.6 * sqrt(maxf(0.0, 1 - pow(u * 2 - 1, 2))) * (1.0 if u > 0.5 else 1 - (0.5 - u) * 0.35); st.append([u * 30 - 15, 0.0, maxf(0.12, r), maxf(0.12, r)])
	q.huelle(st, "c01a22", 0.45, 2.0, 24); q.huelle([[-4.0, -4.9, 0.3, 0.3], [-3.0, -5.0, 1.0, 0.8], [3.0, -5.0, 1.0, 0.8], [4.0, -4.9, 0.3, 0.3]], "26262b", 0.35, 3.0, 14)
	for w in 4: var b := Basis(Vector3.BACK, w * PI / 2 + PI / 4); q.platte([b * Vector3(1.6, 0, -9.5), b * Vector3(5.6, 0, -12.5), b * Vector3(5.6, 0, -15.5), b * Vector3(1.0, 0, -14.5)], 0.22, "ffb80a", 0.5)
	luftschiff.add_child(q.bau(0.0)); var l := []
	for i in 20: l.append([Vector3(0, -4.55, 9.5 - i), Bau.GELB if i % 2 else Bau.WEISS, i * 0.1])
	luftschiff.add_child(Bau.birnen(l, 0.7))
	for s: float in [-1.0, 1.0]: var m := QuadMesh.new(); m.size = Vector2(19, 4.75); var o := MeshInstance3D.new(); o.mesh = m; var ma := ShaderMaterial.new(); ma.shader = load("res://shaders/laufwerbung.gdshader"); ma.set_shader_parameter("bild", atlas()); o.material_override = ma; o.position = Vector3(s * 4.75, 0.2, 0.5); o.rotation.y = s * PI / 2; luftschiff.add_child(o)
	add_child(luftschiff)
func _drohnen() -> void:
	punkte = FileAccess.get_file_as_bytes("res://data/drohnen.bin"); var l := []
	for i in ND: l.append([Vector3.ZERO, Color.WHITE, 0.0])
	drohnen = Bau.birnen(l, 0.95); drohnen.custom_aabb = AABB(Vector3(-90, -10, -50), Vector3(180, 150, 100)); drohnen.position = Vector3(0, Geo.ground(0, -150) + 6, -165); drohnen.visible = false; add_child(drohnen)
func _punkt(b: int, i: int) -> Vector3: var o := (b * ND + i) * 2; return Vector3((punkte[o] / 255.0 - 0.5) * 120, 92 - punkte[o + 1] / 127.0 * 60, 0)
const FARBEN := ["ffb80a", "ff5030", "78e68c", "5abeff", "ff6ebe", "ffb80a", "ff3020", "50c8ff", "ffffff", "ff4040", "ffe040"]
func _show(dt: float, nacht: float) -> void: # je Bild 9 s: 2,5 s Umbau, dann stehen
	drohnen.visible = nacht > 0.55; if not drohnen.visible: show_t = 0.0; return
	show_t += dt; var n := punkte.size() / (ND * 2); var b := int(show_t / 9) % n; var vor := (b + n - 1) % n; var u := fposmod(show_t, 9) / 2.6; if u > 1.25 and Engine.get_process_frames() % 3: return
	var mm := drohnen.multimesh; var c0 := Bau.lin(Color(FARBEN[vor])); var c1 := Bau.lin(Color(FARBEN[b])); var erst := show_t < 9
	for i in ND:
		var k := smoothstep(0.0, 1.0, clampf(u * 1.25 - (i % 40) / 160.0, 0, 1)); var a := _punkt(vor, i) if not erst else Vector3((i % 20 - 10) * 3.0, 0, (i / 20 - 10) * 2.0); var p := a.lerp(_punkt(b, i), k); p.z += sin(k * PI) * (14 + (i % 7) * 3) * (1 if i % 2 else -1); p += Vector3(sin(show_t * 1.3 + i), cos(show_t * 1.1 + i * 2), 0) * 0.14
		var c := c0.lerp(c1, k); mm.set_instance_transform(i, Transform3D(Basis(), p)); mm.set_instance_custom_data(i, Color(c.r * 2.2, c.g * 2.2, c.b * 2.2, fposmod(i * 0.01, 2.0)))
func _lkw(q: Quader, x: float, z: float, w: float, f: String, motiv: int) -> void: # Sattelzug der Technik
	var T := steh(x, z, w); q.T = T; q.kiste(Vector3(2.5, 2.8, 10.5), Vector3(0, 2.45, -1.5), f, 0.45, 0, 0); q.kiste(Vector3(2.4, 0.3, 10.6), Vector3(0, 0.95, -1.5), "1c1c20", 0.7)
	q.kiste(Vector3(2.4, 2.3, 2.0), Vector3(0, 1.9, 5.2), f, 0.35); q.kiste(Vector3(2.2, 0.9, 0.06), Vector3(0, 2.35, 6.22), "10161c", 0.1); q.kiste(Vector3(2.3, 0.5, 0.2), Vector3(0, 0.75, 6.2), "2a2a2e", 0.6)
	for s: float in [-1.0, 1.0]:
		q.kiste(Vector3(0.06, 0.8, 1.0), Vector3(s * 1.21, 2.3, 5.4), "10161c", 0.1); q.kiste(Vector3(0.4, 0.18, 0.06), Vector3(s * 0.85, 1.0, 6.32), "fff4d8", 0.3, 1.0)
		for r: float in [4.6, -3.4, -4.6, -5.8]: q.rohr(Vector3(s * 0.85, 0.5, r), Vector3(s * 1.25, 0.5, r), 0.5, 0.5, "141416", 0.8, 16); q.rohr(Vector3(s * 1.2, 0.5, r), Vector3(s * 1.27, 0.5, r), 0.26, 0.26, "aab0b6", 0.3, 12)
		tafel(T * Transform3D(Basis(Vector3.UP, s * PI / 2), Vector3(s * 1.28, 2.5, -1.5)), 9.6, 2.4, motiv, 0.1, false)
	Festival.block(T, -1.35, 1.35, -6.9, 6.4, 3.8); q.T = Transform3D()
func _wagen() -> void: # Technik von EVT Media und Kollegen hinter den Buehnen
	var q := Quader.new(); _lkw(q, -24, -104, 1.35, "e8e8e4", EVT2); _lkw(q, 22, -106, -1.75, "1c1c22", EVT); _lkw(q, 70, -98, 0.4, "e8e8e4", EVT2); _lkw(q, -100, -148, 2.9, "10243c", RHEIN); add_child(q.bau(600)); add_child(fertig(600))
func tick(t: float, dt: float, nacht: float) -> void:
	var w := t * 0.045; luftschiff.position = Vector3(sin(w) * 300 - 40, 112 + sin(w * 2.7) * 7, cos(w) * 210 - 20); luftschiff.rotation = Vector3(sin(t * 0.3) * 0.02, atan2(cos(w) * 300, -sin(w) * 210), sin(t * 0.21) * 0.03); _show(dt, nacht)
