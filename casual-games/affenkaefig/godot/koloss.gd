class_name Koloss extends Node3D
# Riesenaffe aus einem Gelenkgeruest, etwa zehn Einheiten hoch, Blick nach +z.
# Haut "affe": der Festival-Affe selbst, ins Riesige vergroessert; das Geruest fuehrt nur seine Knochen. "lava": Titan aus Felsbrocken mit gluehendem Kern. "stahl": Festival-Riese aus Panzerplatten. "mech": fahrbar, mit Sitz statt Kopf
var haut: String; var huefte := Node3D.new(); var brust := Node3D.new(); var kopf := Node3D.new(); var kiefer := Node3D.new(); var arm: Array[Node3D] = []; var elle: Array[Node3D] = []; var bein: Array[Node3D] = []; var wade: Array[Node3D] = []; var fuss: Array[Node3D] = []
var kerne: Array[MeshInstance3D] = []; var Z := RandomNumberGenerator.new(); var weit := 0.0; var grund := "1c1c21"; var zier := "ffb80a"; var led := "ff3018"
const H := 4.0 # Hoehe der Huefte im Stand
func _init(art: String, sicht := 0.0) -> void:
	haut = art; weit = sicht; Z.seed = 7; if art == "mech": grund = "d89a10"; zier = "26282e"; led = "40d8ff"
	if art == "affe": _affe()
	add_child(huefte); huefte.position.y = H; huefte.add_child(brust); brust.position.y = 0.6; brust.add_child(kopf); kopf.position = Vector3(0, 3.2, 0.95); kopf.add_child(kiefer); kiefer.position = Vector3(0, 0.3, 0.35)
	_haut(huefte, [[Vector3(-0.6, 0.1, 0), Vector3(0.6, 0.1, 0), 1.05, 1.05, 0], [Vector3(0, 0.1, 0), Vector3(0, 0.9, 0.05), 1.15, 1.25, 0]])
	_haut(brust, [[Vector3(0, 0.3, 0.1), Vector3(0, 1.4, 0.15), 1.35, 1.65, 0], [Vector3(-0.75, 2.1, 0.0), Vector3(0.75, 2.1, 0.0), 1.45, 1.45, 0], [Vector3(-1.75, 2.85, 0.05), Vector3(-0.7, 3.0, -0.1), 0.98, 1.05, 1], [Vector3(1.75, 2.85, 0.05), Vector3(0.7, 3.0, -0.1), 0.98, 1.05, 1], [Vector3(-0.8, 2.15, 1.0), Vector3(-0.75, 2.2, 1.15), 0.85, 0.8, 1], [Vector3(0.8, 2.15, 1.0), Vector3(0.75, 2.2, 1.15), 0.85, 0.8, 1]])
	if art == "mech": _sitz()
	else:
		_haut(kopf, [[Vector3(0, 0.6, -0.1), Vector3(0, 0.75, 0.05), 0.9, 0.92, 0], [Vector3(0, 1.25, -0.35), Vector3(0, 1.45, -0.1), 0.6, 0.55, 1], [Vector3(-0.5, 0.92, 0.72), Vector3(0.5, 0.92, 0.72), 0.27, 0.27, 1], [Vector3(-0.22, 0.42, 0.8), Vector3(0.22, 0.42, 0.8), 0.5, 0.5, 0] if art == "lava" else [Vector3(0, 0.22, 0.5), Vector3(0, 0.2, 0.95), 0.5, 0.4, 0]]); _haut(kiefer, [[Vector3(-0.2, -0.22, 0.4), Vector3(0.2, -0.22, 0.4), 0.38, 0.38, 0]]); _gesicht()
	for e: float in [-1.0, 1.0]:
		var a := Node3D.new(); a.position = Vector3(e * 2.15, 2.75, 0.1); brust.add_child(a); arm.append(a); var u := Node3D.new(); u.position = Vector3(e * 0.3, -2.3, 0); a.add_child(u); elle.append(u); var b := Node3D.new(); b.position = Vector3(e * 0.95, 0, 0); huefte.add_child(b); bein.append(b); var w := Node3D.new(); w.position = Vector3(e * 0.12, -1.85, 0); b.add_child(w); wade.append(w); var f := Node3D.new(); f.position = Vector3(0, -1.75, 0); w.add_child(f); fuss.append(f)
		_haut(a, [[Vector3(e * 0.1, -0.1, 0), Vector3(e * 0.15, -0.3, 0), 0.95, 0.85, 1], [Vector3(e * 0.12, -0.5, 0), Vector3(e * 0.28, -2.0, 0), 0.72, 0.6, 0]]); _haut(u, [[Vector3(0, -0.1, 0), Vector3(0, -1.9, 0.05), 0.66, 0.78, 0], [Vector3(-0.2, -2.45, 0.15), Vector3(0.2, -2.45, 0.15), 0.72, 0.72, 1]])
		_haut(b, [[Vector3(0, -0.1, 0), Vector3(0, -1.6, 0.05), 0.86, 0.66, 0]]); _haut(w, [[Vector3(0, 0, 0.12), Vector3(0, -0.05, 0.12), 0.62, 0.6, 1], [Vector3(0, -0.2, 0), Vector3(0, -1.5, 0), 0.58, 0.5, 0]]); _haut(f, [[Vector3(0, 0.1, -0.2), Vector3(0, 0.05, 0.95), 0.45, 0.42, 1]])
		if art == "mech": _waffen(e, u, a)
	if gorilla: kopf.position = Vector3(0, gorilla.G[Affe.HEAD].y * GS - H - 0.6, gorilla.G[Affe.HEAD].z * GS)
	steh(0, 0)
const GS := 4.15; var gorilla: Affe # Groesse des Affen, damit seine Huefte zum Geruest passt
func _affe() -> void:
	gorilla = Affe.new("classic", true); gorilla.scale = Vector3.ONE * GS; add_child(gorilla); set_process(true)
	for o: Node in gorilla.find_children("*", "MeshInstance3D", true, false): (o as MeshInstance3D).custom_aabb = AABB(Vector3(-3, -3, -3), Vector3(6, 7, 6))
func _process(_dt: float) -> void: # Haltung des Geruests auf die Knochen uebertragen; die Arme haengen im Ruhezustand schraeg
	if not gorilla or not is_visible_in_tree(): return
	var k := gorilla.sk; k.set_bone_pose_position(Affe.HIPS, Vector3(huefte.position.x / GS, gorilla.HY + (huefte.position.y - H) / GS, huefte.position.z / GS)); k.set_bone_pose_rotation(Affe.HIPS, huefte.quaternion); k.set_bone_pose_rotation(Affe.CHEST, brust.quaternion); k.set_bone_pose_rotation(Affe.HEAD, kopf.quaternion)
	for i in 2:
		var w := 0.74 if i == 0 else -0.74; var z := Quaternion(Vector3.BACK, w); k.set_bone_pose_rotation([Affe.ARML, Affe.ARMR][i], arm[i].quaternion * z); k.set_bone_pose_rotation([Affe.FOREL, Affe.FORER][i], z.inverse() * elle[i].quaternion * Quaternion(Vector3.BACK, w * 1.3)); k.set_bone_pose_rotation([Affe.LEGL, Affe.LEGR][i], bein[i].quaternion); k.set_bone_pose_rotation([Affe.SHINL, Affe.SHINR][i], wade[i].quaternion)
func _farbe(i: int) -> String: return ["3b3739", "4a4548", "2e2b2d", "554c4a"][i % 4]
func _haut(k: Node3D, teile: Array) -> void: # Teil: von, bis, Radius unten, Radius oben, 1 = Zierfarbe
	if gorilla: return
	var q := Quader.new(); var g := Quader.new()
	for t: Array in teile:
		var a: Vector3 = t[0]; var b: Vector3 = t[1]; var l := a.distance_to(b); var z := (b - a) / maxf(l, 0.001); var x := (Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).cross(z).normalized(); var T := Transform3D(Basis(x, z.cross(x), z), a); var r0: float = t[2]; var r1: float = t[3]
		if haut == "lava": # gluehender Kern, darauf Schollen
			g.T = T; g.huelle(_ringe(l, r0 * 0.84, r1 * 0.84), "ff6010", 0.5, 2.0, 16); g.T = Transform3D(); var n := int(clampf((l + (r0 + r1) * 0.9) * (r0 + r1) * 7.0, 16, 48))
			for i in n:
				var y := 1 - 2 * (i + 0.5) / n; var w := i * 2.39996; var s := sqrt(1 - y * y); var d := Vector3(cos(w) * s, sin(w) * s, y); var r := lerpf(r0, r1, y * 0.5 + 0.5); var p := T * (d * r * 0.86 + Vector3(0, 0, l * (0.5 + 0.5 * clampf(y * 1.5, -1, 1)))); var h := r * Z.randf_range(0.34, 0.56)
				q.brocken(p, Vector3(h * 1.15, h, h * 0.62), Basis(T.basis.get_rotation_quaternion() * Quaternion(Vector3.BACK, d.normalized())) if d.normalized().dot(Vector3.BACK) > -0.99 else T.basis, _farbe(Z.randi()), Z)
		else:
			var f := zier if t[4] == 1 else grund
			if l < 1.05: q.T = T; q.huelle([[-r0 * 0.76, 0, 0.01, 0.01], [-r0 * 0.75, 0, r0 * 0.45, r0 * 0.4], [-r0 * 0.7, 0, r0 * 0.62, r0 * 0.58], [-r0 * 0.3, 0, r0 * 0.98, r0 * 0.95], [l + r1 * 0.3, 0, r1 * 0.98, r1 * 0.95], [l + r1 * 0.7, 0, r1 * 0.62, r1 * 0.58], [l + r1 * 0.75, 0, r1 * 0.45, r1 * 0.4], [l + r1 * 0.76, 0, 0.01, 0.01]], f, 0.3, 5.0, 24)
			else: # zwei Panzerschalen, dazwischen ein Leuchtring
				var m := lerpf(r0, r1, 0.5); q.T = T; q.huelle([[-r0 * 0.36, 0, 0.01, 0.01], [-r0 * 0.35, 0, r0 * 0.5, r0 * 0.5], [-r0 * 0.1, 0, r0 * 0.95, r0 * 0.95], [l * 0.2, 0, r0 * 1.02, r0 * 1.02], [l * 0.44, 0, m, m], [l * 0.46, 0, m * 0.7, m * 0.7]], f, 0.3, 5.0, 24); q.huelle([[l * 0.54, 0, m * 0.7, m * 0.7], [l * 0.56, 0, m, m], [l * 0.85, 0, r1 * 1.02, r1 * 1.02], [l + r1 * 0.1, 0, r1 * 0.95, r1 * 0.95], [l + r1 * 0.35, 0, r1 * 0.5, r1 * 0.5], [l + r1 * 0.36, 0, 0.01, 0.01]], f, 0.3, 5.0, 24)
				q.T = Transform3D(); q.rohr(T * Vector3(0, 0, l * 0.44), T * Vector3(0, 0, l * 0.56), m * 0.86, m * 0.86, led, 0.3, 20, -3.0); for i in 4: var w := i * PI / 2 + 0.4; q.rohr(T * Vector3(cos(w) * r0 * 1.02, sin(w) * r0 * 1.02, l * 0.12), T * Vector3(cos(w) * r1 * 1.02, sin(w) * r1 * 1.02, l * 0.9), 0.05, 0.05, "8a9096", 0.25, 6)
			q.T = Transform3D()
	if q.V.size(): k.add_child(q.bau(weit))
	if g.V.size(): var m := MeshInstance3D.new(); m.mesh = g.netz(); m.material_override = lava(); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; k.add_child(m); kerne.append(m)
static var lava_: ShaderMaterial
static func lava() -> ShaderMaterial:
	if not lava_: lava_ = ShaderMaterial.new(); lava_.shader = load("res://shaders/lava.gdshader")
	return lava_
static func _ringe(l: float, r0: float, r1: float) -> Array: # Kapsel laengs z
	var R := []
	for i in 5: var w := i / 4.0 * PI / 2; R.append([-cos(w) * r0, 0, maxf(0.02, sin(w) * r0), maxf(0.02, sin(w) * r0)])
	for i in 5: var w := i / 4.0 * PI / 2; R.append([l + 0.01 + sin(w) * r1, 0, maxf(0.02, cos(w) * r1), maxf(0.02, cos(w) * r1)])
	return R
func _gesicht() -> void:
	if gorilla: return
	var q := Quader.new(); var lv := haut == "lava"; var f := "ffb020" if lv else "40d8ff"
	for e: float in [-1.0, 1.0]:
		q.kiste(Vector3(0.36, 0.17, 0.16), Vector3(e * 0.36, 0.68, 0.86 if lv else 0.93), f, 0.2, 9.0 if lv else 5.0, 0, Basis(Vector3.BACK, e * 0.28)); q.kiste(Vector3(0.13, 0.1, 0.1), Vector3(e * 0.16, 0.55 if lv else 0.36, 1.27 if lv else 1.24), "140a08", 0.9)
		if not lv: q.rohr(Vector3(e * 0.82, 0.66, -0.05), Vector3(e * 1.12, 0.66, -0.05), 0.46, 0.4, "c01a22", 0.3, 20); q.rohr(Vector3(e * 1.12, 0.66, -0.05), Vector3(e * 1.15, 0.66, -0.05), 0.3, 0.3, "ffb80a", 0.3, 20, -4.0) # Kopfhoerer
	if not lv:
		for i in 14: var a := (i / 14.0 - 0.5) * PI; var b := ((i + 1) / 14.0 - 0.5) * PI; q.stab(Vector3(sin(a) * 1.0, 0.8 + cos(a) * 1.25, -0.05), Vector3(sin(b) * 1.0, 0.8 + cos(b) * 1.25, -0.05), 0.24, "17171b")
	for i in 6: var x := (i - 2.5) * 0.15; q.rohr(Vector3(x, 0.16, 1.16 - absf(x) * 0.5), Vector3(x, -0.04 if i in [1, 4] else 0.04, 1.2 - absf(x) * 0.5), 0.06, 0.015, "f2e6cc" if not lv else "ffd060", 0.4, 6, 0.0 if not lv else 3.0)
	kopf.add_child(q.bau(weit)); var k := Quader.new()
	for i in 5: var x := (i - 2) * 0.15; k.rohr(Vector3(x, 0.05, 0.74 - absf(x) * 0.4), Vector3(x, 0.26 if i in [0, 4] else 0.15, 0.77 - absf(x) * 0.4), 0.055, 0.012, "f2e6cc" if not lv else "ffd060", 0.4, 6, 0.0 if not lv else 3.0)
	k.kiste(Vector3(0.62, 0.04, 0.62), Vector3(0, 0.08, 0.38), "ff5010" if lv else "8a1218", 0.4, 6.0 if lv else 0.6); kiefer.add_child(k.bau(weit))
func _sitz() -> void: # Kanzel mit Ueberrollkaefig
	var q := Quader.new(); q.kiste(Vector3(1.5, 0.2, 1.4), Vector3(0, 0.15, -0.7), "26282e", 0.4); q.kiste(Vector3(1.1, 1.3, 0.2), Vector3(0, 0.8, -1.25), "17171a", 0.6); q.kiste(Vector3(1.4, 0.5, 0.25), Vector3(0, 0.4, 0.15), "d89a10", 0.35); q.kiste(Vector3(1.1, 0.3, 0.05), Vector3(0, 0.55, 0.0), "40d8ff", 0.2, 2.0)
	for e: float in [-1.0, 1.0]:
		q.rohr(Vector3(e * 0.85, 0.2, -1.3), Vector3(e * 0.8, 2.5, -1.2), 0.08, 0.08, "d89a10", 0.3, 8); q.rohr(Vector3(e * 0.85, 0.2, 0.1), Vector3(e * 0.8, 2.5, -0.35), 0.08, 0.08, "d89a10", 0.3, 8); q.rohr(Vector3(e * 0.8, 2.5, -1.2), Vector3(e * 0.8, 2.5, -0.35), 0.08, 0.08, "d89a10", 0.3, 8); q.kiste(Vector3(0.3, 0.25, 0.2), Vector3(e * 0.55, 2.6, -0.3), "fff4d8", 0.2, 5.0)
	for z: float in [-1.2, -0.35]: q.rohr(Vector3(-0.8, 2.5, z), Vector3(0.8, 2.5, z), 0.08, 0.08, "d89a10", 0.3, 8)
	kopf.position = Vector3(0, 3.15, 0.75); kopf.add_child(q.bau(weit)); var r := Quader.new(); for e: float in [-1.0, 1.0]: r.kiste(Vector3(0.9, 1.5, 0.8), Vector3(e * 0.6, 2.2, -1.75), "26282e", 0.4); r.rohr(Vector3(e * 0.6, 1.5, -1.85), Vector3(e * 0.6, 0.95, -2.0), 0.3, 0.46, "8a9096", 0.25, 16); r.rohr(Vector3(e * 0.6, 1.0, -1.98), Vector3(e * 0.6, 0.98, -1.98), 0.4, 0.4, "40d8ff", 0.2, 16, 3.0)
	brust.add_child(r.bau(weit))
func _waffen(e: float, u: Node3D, a: Node3D) -> void:
	var q := Quader.new(); q.kiste(Vector3(1.1, 0.95, 1.3), Vector3(e * 0.35, 1.25, -0.1), "26282e", 0.4); for x in 3: for y in 2: q.rohr(Vector3(e * 0.35 + (x - 1) * 0.32, 1.05 + y * 0.4, 0.5), Vector3(e * 0.35 + (x - 1) * 0.32, 1.05 + y * 0.4, 0.62), 0.13, 0.13, "c01a22", 0.4, 10); q.rohr(Vector3(e * 0.35 + (x - 1) * 0.32, 1.05 + y * 0.4, 0.62), Vector3(e * 0.35 + (x - 1) * 0.32, 1.05 + y * 0.4, 0.8), 0.13, 0.01, "f4f4f0", 0.4, 10)
	q.kiste(Vector3(0.4, 0.5, 0.4), Vector3(e * 0.25, 0.75, 0), "17171a", 0.5); a.add_child(q.bau(weit)); var k := Quader.new(); k.kiste(Vector3(0.5, 1.2, 0.5), Vector3(e * 0.75, -1.4, 0.1), "26282e", 0.4); for w: float in [0.0, 2.1, 4.2]: k.rohr(Vector3(e * 0.75 + cos(w) * 0.13, -2.0, 0.1 + sin(w) * 0.13), Vector3(e * 0.75 + cos(w) * 0.13, -3.2, 0.1 + sin(w) * 0.13), 0.08, 0.08, "8a9096", 0.25, 8)
	u.add_child(k.bau(weit))
# --- Posen. Alle setzen das ganze Geruest
func beuge(t: float) -> void: # Knie beugen, Fuesse bleiben flach unter der Huefte
	var a := clampf(t, 0, 1.35); huefte.position.y = H - 3.6 * (1 - cos(a)); for i in 2: bein[i].rotation = Vector3(-a, 0, 0); wade[i].rotation = Vector3(2 * a, 0, 0); fuss[i].rotation = Vector3(-a, 0, 0)
func arme(i: int, vor: float, seit: float, knick: float) -> void: arm[i].rotation = Vector3(-vor - brust.rotation.x, 0, (1 if i else -1) * seit); elle[i].rotation = Vector3(-knick, 0, 0) # vor: 0 haengt senkrecht, PI ueber dem Kopf
func maul(k: float) -> void: kiefer.rotation.x = k * 0.75
func steh(ph: float, k: float) -> void: # aufrecht, k: Laufstaerke 0..1
	beuge(0.32); var s := sin(ph) * k; brust.rotation = Vector3(0.18, -s * 0.12, 0); kopf.rotation = Vector3(-0.15, 0, 0)
	for i in 2: var v := s if i else -s; bein[i].rotation.x -= v * 0.55; wade[i].rotation.x += maxf(0, cos(ph) * (-1 if i else 1)) * 0.6 * k; arme(i, 0.15 - v * 0.45, 0.16, 0.45)
	huefte.position.y += absf(cos(ph)) * 0.16 * k; huefte.rotation = Vector3(0, 0, sin(ph) * 0.03 * k)
func knoechel(ph: float, k: float) -> void: # Knoechelgang auf allen vieren
	beuge(0.62); var s := sin(ph) * k; huefte.rotation = Vector3(0, s * 0.07, 0); brust.rotation = Vector3(0.78, -s * 0.12, s * 0.04); kopf.rotation = Vector3(-0.72, 0, 0)
	for i in 2: var v := s if i else -s; bein[i].rotation.x -= v * 0.45; wade[i].rotation.x += maxf(0, cos(ph) * (-1 if i else 1)) * 0.5 * k; arme(i, 0.12 + v * 0.5, 0.1, 0.1 + maxf(0, cos(ph) * (1 if i else -1)) * 0.5 * k)
func knie(t: float) -> void: # getroffen: auf die Knie gesunken, Brust offen
	huefte.position.y = lerpf(huefte.position.y, 1.55, t); huefte.rotation = Vector3.ZERO; brust.rotation = Vector3(0.12, sin(Time.get_ticks_msec() * 0.0011) * 0.12, 0); kopf.rotation = Vector3(0.25, 0, 0)
	for i in 2: bein[i].rotation = Vector3(-1.0 * t, 0, (1 if i else -1) * 0.25 * t); wade[i].rotation = Vector3(2.5 * t, 0, 0); fuss[i].rotation = Vector3(0.4, 0, 0); arme(i, 0.35, 0.5, 0.3)
