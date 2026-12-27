class_name Auto extends Node3D
# Fahrzeuge samt Fahrphysik. Eigene Formen, Nase zeigt nach +z.
const T := {
	"kombi": {n = "Dorf-Flitzer", max = 33.0, acc = 13.0, turn = 2.1, len = 4.2, w = 1.85, off = 0.62}, "sport": {n = "Silberrücken GT", max = 52.0, acc = 21.0, turn = 2.35, len = 4.4, w = 1.95, off = 0.62}, "van": {n = "Festival-Van", max = 28.0, acc = 10.0, turn = 1.8, len = 4.8, w = 2.05, off = 0.62},
	"trecker": {n = "Eifel-Trecker", max = 17.0, acc = 11.0, turn = 1.9, len = 3.6, w = 2.0, off = 1.15}, "patrol": {n = "Security", max = 40.0, acc = 16.0, turn = 2.3, len = 4.4, w = 1.95, off = 0.62}, "plane": {n = "Bananen-Doppeldecker", max = 62.0, acc = 13.0, turn = 1.3, len = 6.5, w = 2.4, off = 0.62}}
var art: String
var t: Dictionary
var x := 0.0; var y := 0.0; var z := 0.0; var a := 0.0; var v := 0.0; var vx := 0.0; var vz := 0.0; var vy := 0.0; var gy := 0.0
var steer := 0.0; var spin := 0.0; var tilt := 0.0; var pitch := 0.0; var slip := 0.0; var on := false; var fly := false
var k := 0.0; var kx := 0.0; var kz := 0.0; var ks := 0.0; var fall := false; var keep := false; var spot := {}
var von := -1; var zu := -1; var lane := 9; var rt := 0.0; var pfad := PackedVector2Array(); var pi := 0; var stuck := 0.0
var korpus := Node3D.new(); var raeder: Array[MeshInstance3D] = []; var prop: MeshInstance3D
func _init(typ: String, r := -1.0) -> void:
	art = typ; t = T[typ]; fly = typ == "plane"; var L: Array = Bau.D.cars[typ]; r = r if r >= 0 else randf(); var q: Dictionary = L[int(r * L.size()) % L.size()]; add_child(korpus); var rund: bool = Karosse.F.has(typ)
	if rund: korpus.add_child(Karosse.baue(typ, r))
	else: Bau.prop(q.body, korpus)
	Bau.prop(q.extra, korpus)
	for w: Array in q.wheels: var m := Bau.netz(w[0], "ding"); m.position = w[1] - Vector3(signf(w[1].x) * (0.09 if rund else 0.0), 0, 0); add_child(m); raeder.append(m)
	if q.prop: prop = Bau.netz(q.prop, "ding", false); prop.position = Vector3(0, 1.35, 2.95); add_child(prop)
func place(px: float, pz: float, pa: float) -> void: x = px; y = 0; z = pz; a = pa; v = 0; vx = 0; vz = 0; sync(0)
func pos() -> Vector2: return Vector2(x, z)
func sync(dt: float) -> void: # Raeder folgen dem Hang
	var s := sin(a); var c := cos(a); var l: float = t.len * 0.33; var q: float = t.w * 0.45; var px := 0.0; var rz := 0.0
	if y < 0.5: var f := Geo.ground(x + s * l, z + c * l); var b := Geo.ground(x - s * l, z - c * l); var r := Geo.ground(x + c * q, z - s * q); var e := Geo.ground(x - c * q, z + s * q); gy = maxf((f + b) / 2, (r + e) / 2) + y; px = -atan2(f - b, 2 * l); rz = atan2(r - e, 2 * q)
	else: gy = Geo.alt(x, z, y)
	position = Vector3(x, gy, z); basis = Basis.from_euler(Vector3(px, a, rz), EULER_ORDER_YXZ); korpus.rotation = Vector3(-pitch, 0, tilt); spin += v * dt
	for i in raeder.size(): raeder[i].basis = Basis.from_euler(Vector3(spin / raeder[i].position.y, steer * 0.45 if i < 2 else 0.0, 0), EULER_ORDER_YXZ)
	if prop: prop.rotation.z += dt * (45.0 if v > 1 else 12.0 if on else 0.0)
func drive(gas: float, st: float, brake: bool, climb: float, dt: float, push: Callable) -> float: # Rueckgabe: Aufprallstaerke
	var lim: float = t.max * (1.0 if y > 0.5 or Geo.road(x, z) else t.off); var s := sin(a); var c := cos(a); on = true
	if gas > 0.05: v += (26.0 if v < 0 else t.acc * (1 - maxf(0, v) / lim)) * gas * dt
	elif gas < -0.05: v += (30.0 if v > 0 else 9.0 if v > -9 else 0.0) * gas * dt
	else: v -= v * dt * 0.5
	if v > lim: v -= (v - lim) * dt * 1.6
	if brake and y < 0.5: v -= v * dt * 1.1
	steer += (st - steer) * minf(1, dt * 9); var sp := absf(v)
	if fly and (y > 0.05 or v > 24): # Fliegen: Gas halten, Knueppel hoch steigt
		v = maxf(20.0 if y > 0.5 else 0.0, minf(t.max, v + (-14.0 if brake else 9.0) * dt)); vy += (climb * 15 - vy) * minf(1, dt * 2.5); y = clampf(y + vy * dt, 0, 190); a -= steer * t.turn * dt; tilt += (steer * 0.75 - tilt) * minf(1, dt * 4); pitch += (vy * 0.03 - pitch) * minf(1, dt * 4); vx = s * v; vz = c * v
	else:
		a -= steer * t.turn * minf(1, sp / 7) / (1 + sp / 45) * (-1.0 if v < 0 else 1.0) * (1.35 if brake else 1.0) * dt; var g := minf(1, dt * (1.8 if brake else 7.0)); vx += (s * v - vx) * g; vz += (c * v - vz) * g; tilt += (-steer * minf(1, sp / 25) * 0.07 - tilt) * minf(1, dt * 6); pitch += (gas * -0.02 - pitch) * minf(1, dt * 5); y = 0; vy = 0
	x += vx * dt; z += vz * dt; var crash := 0.0
	for d: float in [1.0, -1.0]:
		var o: float = t.len * 0.32 * d; var ox := x + sin(a) * o; var oz := z + cos(a) * o; var p: Vector3 = push.call(ox, oz, 1.0, y)
		if p.z > 0:
			x += p.x - ox; z += p.y - oz; var n := Geo.n; var vn := vx * n.x + vz * n.y
			if vn < 0: crash = maxf(crash, -vn); vx -= n.x * vn * 1.25; vz -= n.y * vn * 1.25; v = vx * sin(a) + vz * cos(a); if y > 0.5: vy = 4
	slip = absf(vx * cos(a) - vz * sin(a)); sync(dt); return crash
