class_name Auto extends Node3D
# Fahrzeuge samt Fahrphysik. Eigene Formen, Nase zeigt nach +z.
const T := {
	"kombi": {n = "Dorf-Flitzer", max = 33.0, acc = 13.0, turn = 2.1, len = 4.2, w = 1.85, off = 0.62}, "sport": {n = "Silberrücken GT", max = 52.0, acc = 21.0, turn = 2.35, len = 4.4, w = 1.95, off = 0.62}, "van": {n = "Festival-Van", max = 28.0, acc = 10.0, turn = 1.8, len = 4.8, w = 2.05, off = 0.62},
	"trecker": {n = "Eifel-Trecker", max = 17.0, acc = 11.0, turn = 1.9, len = 3.6, w = 2.0, off = 1.15}, "patrol": {n = "Security", max = 40.0, acc = 16.0, turn = 2.3, len = 4.4, w = 1.95, off = 0.62}, "plane": {n = "Bananen-Doppeldecker", max = 62.0, acc = 13.0, turn = 1.3, len = 6.5, w = 2.4, off = 0.62},
	"kart": {n = "Käfig-Kart", max = 23.0, acc = 11.0, turn = 2.9, len = 1.9, w = 1.3, off = 0.96}, "drift": {n = "TEA Drift-Taxi", max = 42.0, acc = 22.0, turn = 2.75, len = 4.4, w = 1.95, off = 0.9},
	"heli": {n = "Bananen-Heli", max = 42.0, acc = 14.0, turn = 1.7, len = 6.0, w = 2.6, off = 1.0}, "jet": {n = "Silberrücken-Jet", max = 105.0, acc = 24.0, turn = 1.5, len = 8.0, w = 2.6, off = 0.62}}
var art: String
var t: Dictionary
var x := 0.0; var y := 0.0; var z := 0.0; var a := 0.0; var v := 0.0; var vx := 0.0; var vz := 0.0; var vy := 0.0; var gy := 0.0
var steer := 0.0; var spin := 0.0; var tilt := 0.0; var pitch := 0.0; var slip := 0.0; var on := false; var fly := false
var k := 0.0; var kx := 0.0; var kz := 0.0; var ks := 0.0; var fall := false; var keep := false; var spot := {}
var von := -1; var zu := -1; var lane := 9; var rt := 0.0; var pfad := PackedVector2Array(); var pi := 0; var stuck := 0.0
var griff := 1.0; var grenze := 999.0; var korpus := Node3D.new(); var raeder: Array[MeshInstance3D] = []; var rotoren: Array[Node3D] = []; var dreh := 0.0
func _init(typ: String, r := -1.0) -> void:
	art = typ; t = T[typ]; fly = typ in ["plane", "heli", "jet"]; add_child(korpus)
	if fly:
		var m := Flieger.bau(typ, "c8ccd2" if typ == "jet" else "ffb80a" if typ == "heli" else "c01a22", "8a1218" if typ == "jet" else "17171b"); korpus.add_child(m)
		for c in m.get_children(): if c.has_meta("dreh"): rotoren.append(c)
		return
	if typ == "kart": _kart(r if r >= 0 else randf()); return
	if typ == "drift": typ = "sport"
	var L: Array = Bau.D.cars[typ]; r = r if r >= 0 else randf(); var q: Dictionary = L[int(r * L.size()) % L.size()]; var rund: bool = Karosse.F.has(typ)
	if rund: korpus.add_child(Karosse.baue(typ, r))
	else: Bau.prop(q.body, korpus)
	Bau.prop(q.extra, korpus)
	for w: Array in q.wheels: var m := Bau.netz(w[0], "ding"); m.position = w[1] - Vector3(signf(w[1].x) * (0.09 if rund else 0.0), 0, 0); add_child(m); raeder.append(m)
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
	position = Vector3(x, gy, z); basis = Basis.from_euler(Vector3(px, a, rz), EULER_ORDER_YXZ); korpus.rotation = Vector3(-pitch, 0, tilt); spin += v * dt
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
		a -= steer * t.turn * minf(1, sp / 7) / (1 + sp / 45) * (-1.0 if v < 0 else 1.0) * (1.35 if brake else 1.0) * dt; var g := minf(1, dt * (1.8 if brake else 7.0) * griff); vx += (s * v - vx) * g; vz += (c * v - vz) * g; tilt += (-steer * minf(1, sp / 25) * 0.07 - tilt) * minf(1, dt * 6); pitch += (gas * -0.02 - pitch) * minf(1, dt * 5); y = 0; vy = 0
	x += vx * dt; z += vz * dt; var crash := 0.0
	for d: float in [1.0, -1.0]:
		var o: float = t.len * 0.32 * d; var ox := x + sin(a) * o; var oz := z + cos(a) * o; var p: Vector3 = push.call(ox, oz, 1.0, y)
		if p.z > 0:
			x += p.x - ox; z += p.y - oz; var n := Geo.n; var vn := vx * n.x + vz * n.y
			if vn < 0: crash = maxf(crash, -vn); vx -= n.x * vn * 1.25; vz -= n.y * vn * 1.25; v = vx * sin(a) + vz * cos(a); if y > 0.5: vy = 4
	slip = absf(vx * cos(a) - vz * sin(a)); sync(dt); return crash
