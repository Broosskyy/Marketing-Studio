class_name Auto extends Node3D
# Fahrzeuge samt Fahrphysik. Eigene Formen, Nase zeigt nach +z.
const T := {
	"kombi": {n = "Dorf-Flitzer", max = 33.0, acc = 13.0, turn = 2.1, len = 4.2, w = 1.85, off = 0.62}, "sport": {n = "Silberrücken GT", max = 52.0, acc = 21.0, turn = 2.35, len = 4.4, w = 1.95, off = 0.62}, "van": {n = "Festival-Van", max = 28.0, acc = 10.0, turn = 1.8, len = 4.8, w = 2.05, off = 0.62},
	"trecker": {n = "Eifel-Trecker", max = 17.0, acc = 11.0, turn = 1.9, len = 3.6, w = 2.0, off = 1.15}, "patrol": {n = "Security", max = 40.0, acc = 16.0, turn = 2.3, len = 4.4, w = 1.95, off = 0.62}, "plane": {n = "Bananen-Doppeldecker", max = 62.0, acc = 13.0, turn = 1.3, len = 6.5, w = 2.4, off = 0.62},
	"kart": {n = "Käfig-Kart", max = 23.0, acc = 11.0, turn = 2.9, len = 1.9, w = 1.3, off = 0.96}, "drift": {n = "TEA Drift-Taxi", max = 42.0, acc = 22.0, turn = 2.75, len = 4.4, w = 1.95, off = 0.9},
	"heli": {n = "Bananen-Heli", max = 42.0, acc = 14.0, turn = 1.7, len = 6.0, w = 2.6, off = 1.0}, "jet": {n = "Silberrücken-Jet", max = 105.0, acc = 24.0, turn = 1.5, len = 8.0, w = 2.6, off = 0.62},
	"mech": {n = "Affen-Mech", max = 13.0, acc = 30.0, turn = 2.2, len = 3.4, w = 3.6, off = 1.0}, "monster": {n = "Monstertruck Kong", max = 36.0, acc = 18.0, turn = 2.3, len = 5.0, w = 3.3, off = 1.0}, "motorrad": {n = "Blitz-Bike", max = 60.0, acc = 25.0, turn = 2.5, len = 2.2, w = 0.8, off = 0.75}}
var art: String
var t: Dictionary
var x := 0.0; var y := 0.0; var z := 0.0; var a := 0.0; var v := 0.0; var vx := 0.0; var vz := 0.0; var vy := 0.0; var gy := 0.0
var steer := 0.0; var spin := 0.0; var tilt := 0.0; var pitch := 0.0; var slip := 0.0; var on := false; var fly := false
var k := 0.0; var kx := 0.0; var kz := 0.0; var ks := 0.0; var fall := false; var keep := false; var spot := {}
var von := -1; var zu := -1; var lane := 9; var rt := 0.0; var pfad := PackedVector2Array(); var pi := 0; var stuck := 0.0
var griff := 1.0; var grenze := 999.0; var korpus := Node3D.new(); var raeder: Array[Node3D] = []; var rotoren: Array[Node3D] = []; var dreh := 0.0
var kol: Koloss; var ph := 0.0; var treib := 1.0; var platt := 1.0; var hopp := 0.0; var hoppv := 0.0; var duesen: Array[MeshInstance3D] = []
func _init(typ: String, r := -1.0) -> void:
	art = typ; t = T[typ]; fly = typ in ["plane", "heli", "jet"]; add_child(korpus)
	if fly:
		var m := Flieger.bau(typ, "c8ccd2" if typ == "jet" else "ffb80a" if typ == "heli" else "c01a22", "8a1218" if typ == "jet" else "17171b"); korpus.add_child(m)
		for c in m.get_children(): if c.has_meta("dreh"): rotoren.append(c)
		return
	if typ == "mech": _mech(); return
	if typ == "motorrad": _motorrad(r if r >= 0 else randf()); return
	if typ == "monster": _monster(); return
	if typ == "kart": _kart(r if r >= 0 else randf()); return
	if typ == "drift": typ = "sport"
	if Autonetz.da() and Autonetz.ART.has(typ): korpus.add_child(Autonetz.baue(typ, r if r >= 0 else randf(), raeder, self)); Bau.prop(Bau.D.cars[typ][0].extra, korpus); return
	var L: Array = Bau.D.cars[typ]; r = r if r >= 0 else randf(); var q: Dictionary = L[int(r * L.size()) % L.size()]; var rund: bool = Karosse.F.has(typ)
	if rund: korpus.add_child(Karosse.baue(typ, r))
	else: Bau.prop(q.body, korpus)
	Bau.prop(q.extra, korpus)
	for w: Array in q.wheels: var m := Bau.netz(w[0], "ding"); m.position = w[1] - Vector3(signf(w[1].x) * (0.09 if rund else 0.0), 0, 0); add_child(m); raeder.append(m)
func _mech() -> void:
	kol = Koloss.new("mech", 700.0); kol.scale = Vector3.ONE * 0.56; add_child(kol)
	for e: float in [-1.0, 1.0]: var f := Bau.effekt(Bau.rohr(0.42, 0.05, 3.6, 14), "kraft", Color("#40b0ff")); f.position = Vector3(e * 0.6, 0.95, -2.0); f.rotation.x = PI - 0.15; f.visible = false; kol.brust.add_child(f); duesen.append(f)
func _monster() -> void: # Kombi-Aufbau weit oben auf vier riesigen Raedern
	var o := Node3D.new(); o.position.y = 1.25; korpus.add_child(o); o.add_child(Karosse.baue("kombi", 0.3)); Bau.prop(Bau.D.cars.kombi[0].extra, o); var q := Quader.new()
	for x: float in [-0.55, 0.55]: q.kiste(Vector3(0.16, 0.2, 4.0), Vector3(x, 1.32, 0), "c01a22", 0.35)
	for z: float in [1.55, -1.55]: q.rohr(Vector3(-1.2, 0.95, z), Vector3(1.2, 0.95, z), 0.13, 0.13, "3a3d42", 0.4, 10); q.kiste(Vector3(0.5, 0.4, 0.5), Vector3(0, 0.95, z), "26282e", 0.4); for x: float in [-1.0, 1.0]: q.rohr(Vector3(x * 0.95, 1.0, z), Vector3(x * 0.5, 1.75, z * 0.8), 0.09, 0.09, "ffb80a", 0.3, 10); q.rohr(Vector3(x * 0.8, 1.0, z * 0.85), Vector3(x * 0.55, 1.6, z * 0.7), 0.14, 0.14, "c01a22", 0.4, 10)
	for x: float in [-0.62, 0.62]: q.rohr(Vector3(x, 2.4, -1.2), Vector3(x, 3.15, -1.0), 0.05, 0.05, "17171b", 0.4, 8); q.rohr(Vector3(x * 0.75, 1.9, -2.2), Vector3(x * 0.75, 3.3, -2.35), 0.1, 0.1, "c8ccd0", 0.2, 10)
	q.rohr(Vector3(-0.62, 3.15, -1.0), Vector3(0.62, 3.15, -1.0), 0.05, 0.05, "17171b", 0.4, 8); for i in 5: q.kiste(Vector3(0.2, 0.17, 0.1), Vector3((i - 2) * 0.27, 3.27, -0.98), "fff4d8", 0.2, 4.0)
	for i in 5: q.rohr(Vector3((i - 2) * 0.22, 1.75, 2.15), Vector3((i - 2) * 0.22, 2.1 - absf(i - 2) * 0.05, 2.3), 0.06, 0.01, "f2e6cc", 0.4, 6)
	korpus.add_child(q.bau(500)); var s := Bau.schild("KONG", 1.5, Color("#c01a22")); s.position = Vector3(0, 2.72, -2.0); s.rotation.y = PI; korpus.add_child(s)
	for w: Vector2 in [Vector2(1.3, 1.55), Vector2(-1.3, 1.55), Vector2(1.3, -1.55), Vector2(-1.3, -1.55)]:
		var k := Quader.new(); k.rohr(Vector3(-0.42, 0, 0), Vector3(0.42, 0, 0), 0.86, 0.86, "161618", 0.9, 22); for i in 22: for e: float in [-0.24, 0.24]: k.kiste(Vector3(0.42, 0.12, 0.13), Basis(Vector3.RIGHT, (i + (0.5 if e > 0 else 0.0)) * TAU / 22) * Vector3(e, 0.9, 0), "1e1e21", 0.95, 0, 0, Basis(Vector3.RIGHT, (i + (0.5 if e > 0 else 0.0)) * TAU / 22) * Basis(Vector3.UP, signf(e) * 0.4))
		for e: float in [-1.0, 1.0]: k.rohr(Vector3(e * 0.42, 0, 0), Vector3(e * 0.45, 0, 0), 0.46, 0.4, "ffb80a", 0.25, 16); for i in 5: k.kiste(Vector3(0.05, 0.1, 0.4), Basis(Vector3.RIGHT, i * TAU / 5) * Vector3(e * 0.46, 0, 0.2), "17171b", 0.4, 0, 0, Basis(Vector3.RIGHT, i * TAU / 5))
		var m := k.bau(500); m.position = Vector3(w.x, 0.95, w.y); add_child(m); raeder.append(m)
func _motorrad(r: float) -> void:
	var f: String = ["d0161e", "ffb80a", "1f6fd0", "17171b", "2a9a4a"][int(r * 5) % 5]; var q := Quader.new(); q.huelle([[-0.95, 0.98, 0.03, 0.03], [-0.85, 0.96, 0.11, 0.06], [-0.35, 0.82, 0.14, 0.07], [0.0, 0.84, 0.15, 0.1], [0.1, 0.92, 0.19, 0.17], [0.42, 0.95, 0.18, 0.17], [0.55, 0.88, 0.1, 0.1]], f, 0.25, 2.6, 18); q.huelle([[-0.8, 1.0, 0.12, 0.04], [-0.2, 0.91, 0.14, 0.05], [0.05, 0.93, 0.1, 0.04]], "17171a", 0.8, 3, 14)
	q.huelle([[0.45, 0.98, 0.16, 0.2], [0.62, 0.98, 0.2, 0.26], [0.85, 0.92, 0.15, 0.17], [0.95, 0.88, 0.05, 0.06]], f, 0.25, 2.4, 18); q.kiste(Vector3(0.2, 0.09, 0.05), Vector3(0, 0.93, 0.93), "fff4d8", 0.2, 3.5); q.platte([Vector3(-0.13, 1.14, 0.72), Vector3(0.13, 1.14, 0.72), Vector3(0.1, 1.36, 0.5), Vector3(-0.1, 1.36, 0.5)], 0.015, "7ab0c8", 0.05); q.kiste(Vector3(0.22, 0.04, 0.04), Vector3(0, 0.98, -0.95), "ff2010", 0.3, 2.5)
	q.kiste(Vector3(0.26, 0.34, 0.42), Vector3(0, 0.55, 0.12), "5a6068", 0.35); for i in 5: q.kiste(Vector3(0.34, 0.025, 0.3), Vector3(0, 0.6 + i * 0.05, 0.2), "8a9096", 0.3)
	for e: float in [-1.0, 1.0]: q.rohr(Vector3(e * 0.11, 0.33, 0.78), Vector3(e * 0.11, 1.08, 0.5), 0.028, 0.03, "c8ccd0", 0.2, 8); q.rohr(Vector3(e * 0.1, 0.33, -0.72), Vector3(e * 0.1, 0.6, -0.1), 0.03, 0.04, "3a3d42", 0.4, 8); q.rohr(Vector3(e * 0.1, 1.1, 0.48), Vector3(e * 0.36, 1.12, 0.36), 0.018, 0.022, "17171a", 0.6, 8); q.rohr(Vector3(e * 0.17, 0.4, 0.1), Vector3(e * 0.2, 0.62, -0.95), 0.045, 0.06, "c8ccd0", 0.2, 12)
	korpus.add_child(q.bau(260))
	for z: float in [0.78, -0.72]:
		var k := Quader.new(); var br := 0.07 if z > 0 else 0.1; for i in 20: var a0 := i * TAU / 20; var a1 := (i + 1) * TAU / 20; k.rohr(Vector3(0, sin(a0), cos(a0)) * 0.27, Vector3(0, sin(a1), cos(a1)) * 0.27, br, br, "141416", 0.85, 10, 0, false)
		for i in 5: k.kiste(Vector3(0.05, 0.03, 0.44), Vector3.ZERO, f, 0.3, 0, 0, Basis(Vector3.RIGHT, i * PI / 5)); k.rohr(Vector3(-0.07, 0, 0), Vector3(0.07, 0, 0), 0.12, 0.12, "8a9096", 0.25, 12)
		var m := k.bau(260); m.position = Vector3(0, 0.34, z); korpus.add_child(m); raeder.append(m)
func offen() -> bool: return art in ["kart", "trecker", "plane", "motorrad", "mech"]
func fahrer(u: Affe) -> void: # setzt den Affen auf seinen Platz
	u.sit(); var b := -0.35 if fly else -0.7; u.position = Vector3(x + sin(a) * b, gy + (0.95 if fly else 1.0), z + cos(a) * b); u.rotation = Vector3(0, a, tilt * 0.6)
	match art:
		"kart": u.kart(steer); u.position = Vector3(x - sin(a) * 0.28, gy - 0.12, z - cos(a) * 0.28)
		"mech": u.position = kol.kopf.global_transform * Vector3(0, 0.0, -0.62); u.rotation = Vector3(0, a, 0)
		"motorrad": var B := basis * korpus.basis.orthonormalized(); u.reset(0.42, 0.4 - u.HY); u.arms(-1.25, 0.5, -1.25, 0.5); u.elbow(0.3, 0.3); u.legs(-1.0, -1.0, 1.5, 1.5); u.r(Affe.HEAD, -0.3); u.position = position + B * Vector3(0, 0.6, -0.42); u.basis = B.scaled(Vector3.ONE * 0.82)
func _kart(r: float) -> void: # Leihkart: Rohrrahmen, Seitenkaesten, Nase, Sitz, Lenkrad
	var f: String = ["d0161e", "1f6fd0", "ffb80a", "2a9a4a", "e8e8e4", "7a30b0"][int(r * 6) % 6]; var q := Quader.new()
	for e: float in [-1.0, 1.0]:
		q.rohr(Vector3(e * 0.3, 0.12, -0.85), Vector3(e * 0.3, 0.12, 0.8), 0.022, 0.022, "2a2c30", 0.35, 8); q.huelle([[-0.46, 0.17, 0.05, 0.06], [-0.4, 0.18, 0.13, 0.1], [0.36, 0.18, 0.12, 0.1], [0.44, 0.17, 0.05, 0.06]].map(func(a: Array) -> Array: return a), f, 0.35, 3.5, 14)
		for i in range(q.V.size() - 4 * 15, q.V.size()): q.V[i].x += e * 0.52
		q.rohr(Vector3(e * 0.18, 0.2, 0.66), Vector3(e * 0.18, 0.34, 0.72), 0.014, 0.014, "aab0b6", 0.3, 6)
	q.kiste(Vector3(0.62, 0.02, 1.0), Vector3(0, 0.1, 0.25), "8a9096", 0.4); q.huelle([[0.72, 0.17, 0.5, 0.07], [0.84, 0.18, 0.52, 0.1], [0.96, 0.17, 0.44, 0.07]], f, 0.35, 3.5, 18); q.kiste(Vector3(1.05, 0.12, 0.08), Vector3(0, 0.2, -0.92), "17171a", 0.6)
	q.kiste(Vector3(0.42, 0.06, 0.42), Vector3(0, 0.16, -0.22), "17171a", 0.5); q.kiste(Vector3(0.42, 0.5, 0.06), Vector3(0, 0.4, -0.46), "17171a", 0.5, 0, 0, Basis(Vector3.RIGHT, -0.28)); for e: float in [-1.0, 1.0]: q.kiste(Vector3(0.05, 0.26, 0.4), Vector3(e * 0.22, 0.28, -0.26), "17171a", 0.5)
	q.kiste(Vector3(0.3, 0.26, 0.3), Vector3(0.33, 0.28, -0.6), "50565c", 0.3); q.kiste(Vector3(0.3, 0.2, 0.34), Vector3(-0.32, 0.25, -0.58), "e8b000", 0.5); q.rohr(Vector3(0, 0.14, 0.62), Vector3(0, 0.5, 0.26), 0.016, 0.016, "aab0b6", 0.3, 6)
	for i in 14: var a0 := i * TAU / 14; var a1 := (i + 1) * TAU / 14; var X := Vector3(1, 0, 0); var Y := Vector3(0, 0.72, 0.7); q.rohr(Vector3(0, 0.51, 0.25) + (X * cos(a0) + Y * sin(a0)) * 0.15, Vector3(0, 0.51, 0.25) + (X * cos(a1) + Y * sin(a1)) * 0.15, 0.014, 0.014, "101012", 0.6, 6, 0, false)
	q.kiste(Vector3(0.3, 0.26, 0.02), Vector3(0, 0.38, 0.5), "f4f4f0", 0.4, 0, 0, Basis(Vector3.RIGHT, -0.7)); korpus.add_child(q.bau(180)); var nr := Label3D.new(); nr.text = str(int(r * 89) + 7); nr.font = Bau.schrift; nr.font_size = 48; nr.pixel_size = 0.0042; nr.outline_size = 0; nr.modulate = Color("#101013"); nr.position = Vector3(0, 0.39, 0.515); nr.rotation.x = -0.7; korpus.add_child(nr)
	for w: Vector4 in [Vector4(0.52, 0.13, 0.6, 0.12), Vector4(-0.52, 0.13, 0.6, 0.12), Vector4(0.56, 0.14, -0.56, 0.2), Vector4(-0.56, 0.14, -0.56, 0.2)]:
		var k := Quader.new(); k.rohr(Vector3(-w.w / 2, 0, 0), Vector3(w.w / 2, 0, 0), w.y, w.y, "141416", 0.8, 18); k.rohr(Vector3(-w.w / 2 - 0.005, 0, 0), Vector3(w.w / 2 + 0.005, 0, 0), 0.07, 0.07, "c8ccd0", 0.3, 8); for e in 3: k.kiste(Vector3(w.w + 0.015, 0.03, 0.12), Vector3.ZERO, "6a7076", 0.4, 0, 0, Basis(Vector3.RIGHT, e * PI / 3))
		var m := k.bau(180); m.position = Vector3(w.x, w.y, w.z); add_child(m); raeder.append(m)
func place(px: float, pz: float, pa: float) -> void: x = px; y = 0; z = pz; a = pa; v = 0; vx = 0; vz = 0; sync(0)
func pos() -> Vector2: return Vector2(x, z)
func sync(dt: float) -> void: # Raeder folgen dem Hang
	var s := sin(a); var c := cos(a); var l: float = t.len * 0.33; var q: float = t.w * 0.45; var px := 0.0; var rz := 0.0
	if y < 0.5: var f := Geo.ground(x + s * l, z + c * l); var b := Geo.ground(x - s * l, z - c * l); var r := Geo.ground(x + c * q, z - s * q); var e := Geo.ground(x - c * q, z + s * q); gy = maxf((f + b) / 2, (r + e) / 2) + y; px = -atan2(f - b, 2 * l); rz = atan2(r - e, 2 * q)
	else: gy = Geo.alt(x, z, y)
	if kol: # Mech: laeuft, statt zu rollen
		position = Vector3(x, gy, z); rotation = Vector3(0, a, 0); ph += dt * absf(v) * 0.62; kol.steh(ph, clampf(absf(v) / 6, 0, 1) if y < 0.4 else 0.0); kol.brust.rotation.x += 0.1 * sin(ph * 2) * clampf(absf(v) / 8, 0, 1) + (0.25 if y > 0.5 else 0.0); kol.arme(0, 1.15, 0.12, 0.5); kol.arme(1, 1.15, 0.12, 0.5); if y > 0.5: kol.beuge(0.75)
		for f in duesen: f.visible = y > 0.3 and vy > -3; f.scale = Vector3(1, randf_range(0.7, 1.1), 1)
		return
	if hopp != 0 or hoppv != 0: hoppv += (-hopp * 90 - hoppv * 5) * dt; hopp += hoppv * dt; if absf(hopp) + absf(hoppv) < 0.01: hopp = 0.0; hoppv = 0.0
	position = Vector3(x, gy, z); basis = Basis.from_euler(Vector3(px, a, rz), EULER_ORDER_YXZ); korpus.rotation = Vector3(-pitch, 0, tilt); korpus.position.y = hopp; if platt < 1: korpus.scale = Vector3(1 + (1 - platt) * 0.2, platt, 1 + (1 - platt) * 0.1); spin += v * dt
	for i in raeder.size(): raeder[i].basis = Basis.from_euler(Vector3(spin / raeder[i].position.y, steer * 0.45 if i < 2 else 0.0, 0), EULER_ORDER_YXZ)
	if rotoren.size(): dreh = move_toward(dreh, (31.0 if art == "heli" else 45.0) if on else 0.0, dt * 14)
	for r in rotoren: r.rotate_object_local(r.get_meta("dreh"), dt * dreh)
func drive(gas: float, st: float, brake: bool, climb: float, dt: float, push: Callable) -> float: # Rueckgabe: Aufprallstaerke
	var lim: float = minf(grenze, t.max) * (1.0 if y > 0.5 or Geo.road(x, z) else t.off); var s := sin(a); var c := cos(a); on = true
	if gas > 0.05: v += (26.0 if v < 0 else t.acc * (1 - maxf(0, v) / lim)) * gas * dt
	elif gas < -0.05: v += (30.0 if v > 0 else 9.0 if v > -9 else 0.0) * gas * dt
	else: v -= v * dt * 0.5
	if v > lim: v -= (v - lim) * dt * 1.6
	if brake and y < 0.5: v -= v * dt * 1.1
	steer += (st - steer) * minf(1, dt * 9); var sp := absf(v)
	if art == "heli": # gas hebt und senkt, climb neigt nach vorn
		v += (climb * t.max - v) * minf(1, dt * 0.9); vy += (gas * 13 - vy) * minf(1, dt * 2.2); y = clampf(y + vy * dt, 0, 190); a -= steer * t.turn * dt
		if y < 0.05: v *= exp(-dt * 5); vy = maxf(0, vy)
		tilt += (steer * 0.35 - tilt) * minf(1, dt * 3); pitch += (-v * 0.011 - pitch) * minf(1, dt * 3); vx += (s * v - vx) * minf(1, dt * 2.4); vz += (c * v - vz) * minf(1, dt * 2.4)
	elif fly and (y > 0.05 or v > 24): # Fliegen: Gas halten, Knueppel hoch steigt
		v = maxf((20.0 if art == "plane" else 34.0) if y > 0.5 else 0.0, minf(t.max, v + (-14.0 if brake else 9.0) * dt)); vy += (climb * (15 if art == "plane" else 26) - vy) * minf(1, dt * 2.5); y = clampf(y + vy * dt, 0, 190); a -= steer * t.turn * dt; tilt += (steer * 0.75 - tilt) * minf(1, dt * 4); pitch += (vy * 0.03 - pitch) * minf(1, dt * 4); vx = s * v; vz = c * v
	else:
		a -= steer * t.turn * minf(1, sp / 7) / (1 + sp / 45) * (-1.0 if v < 0 else 1.0) * (1.35 if brake else 1.0) * dt; var g := minf(1, dt * (1.8 if brake else 7.0) * griff); vx += (s * v - vx) * g; vz += (c * v - vz) * g; tilt += (steer * minf(1, sp / 16) * 0.62 - tilt if art == "motorrad" else -steer * minf(1, sp / 25) * (0.16 if art == "monster" else 0.07) - tilt) * minf(1, dt * 6); pitch += ((0.34 * clampf(1 - sp / 14, 0, 1) if art == "motorrad" and gas > 0.5 and sp > 1.5 else gas * (0.07 if art == "monster" else -0.02)) - pitch) * minf(1, dt * 5); y = 0; vy = 0
	x += vx * dt; z += vz * dt; var crash := 0.0
	for d: float in [1.0, -1.0]:
		var o: float = t.len * 0.32 * d; var ox := x + sin(a) * o; var oz := z + cos(a) * o; var p: Vector3 = push.call(ox, oz, 1.6 if art == "monster" else 0.5 if art == "motorrad" else 1.0, y)
		if p.z > 0:
			x += p.x - ox; z += p.y - oz; var n := Geo.n; var vn := vx * n.x + vz * n.y
			if vn < 0: crash = maxf(crash, -vn); vx -= n.x * vn * 1.25; vz -= n.y * vn * 1.25; v = vx * sin(a) + vz * cos(a); if y > 0.5: vy = 4
	slip = absf(vx * cos(a) - vz * sin(a)); sync(dt); return crash
func stapfe(dt: float, i: Vector2, blick: float, duese: bool, push: Callable) -> float: # Mech: laeuft, wohin die Kamera zeigt. Rueckgabe: Wucht der Landung
	on = true; var s := sin(blick); var c := cos(blick); var wx: float = (s * -i.y - c * i.x) * t.max; var wz: float = (c * -i.y + s * i.x) * t.max; var f := minf(1, dt * (5.0 if y < 0.1 else 2.5)); vx += (wx - vx) * f; vz += (wz - vz) * f; a += angle_difference(a, blick) * minf(1, dt * 6); v = Vector2(vx, vz).length() * (-1.0 if vx * sin(a) + vz * cos(a) < -0.5 else 1.0); var wucht := 0.0
	if duese and treib > 0: vy += (15 - vy) * minf(1, dt * 3.5); treib = maxf(0, treib - dt / 2.4)
	else: vy -= 24 * dt; if y <= 0.01: treib = minf(1, treib + dt / 1.6)
	var y0 := Geo.ground(x, z) + y; x += vx * dt; z += vz * dt; var p: Vector3 = push.call(x, z, 1.7, y); x = p.x; z = p.y; y = clampf(y0 + vy * dt - Geo.ground(x, z), 0, 120)
	if y <= 0: wucht = maxf(0, -vy); vy = 0.0
	steer = 0; sync(dt); return wucht
