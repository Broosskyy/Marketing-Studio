class_name Affe extends Node3D
# Spielfigur mit Knochen; Posen werden berechnet, nicht abgespielt
const K := [["hips", -1, Vector3(0, 0.85, 0)], ["chest", 0, Vector3(0, 1.1, 0)], ["head", 1, Vector3(0, 1.76, 0)], ["armL", 1, Vector3(-0.43, 1.5, 0)], ["foreL", 3, Vector3(-0.8, 1.15, 0)], ["armR", 1, Vector3(0.43, 1.5, 0)], ["foreR", 5, Vector3(0.8, 1.15, 0)], ["legL", 0, Vector3(-0.21, 0.78, 0)], ["shinL", 7, Vector3(-0.27, 0.44, 0.05)], ["legR", 0, Vector3(0.21, 0.78, 0)], ["shinR", 9, Vector3(0.27, 0.44, 0.05)]]
enum { HIPS, CHEST, HEAD, ARML, FOREL, ARMR, FORER, LEGL, SHINL, LEGR, SHINR }
var sk := Skeleton3D.new()
var fell: MeshInstance3D
var AL := Vector3(-0.68, 0.73, 0).normalized()
var AR := Vector3(-0.68, -0.73, 0).normalized()
static var haut_teile: Skin
func _init(id := "classic", held := false) -> void:
	var L: Dictionary = Bau.D.looks[id]; var i: Dictionary = L.info; add_child(sk)
	for b: Array in K: var n := sk.add_bone(b[0]); if b[1] >= 0: sk.set_bone_parent(n, b[1]); 
	for n in K.size(): var p: Vector3 = K[n][2] - (K[K[n][1]][2] if K[n][1] >= 0 else Vector3.ZERO); sk.set_bone_rest(n, Transform3D(Basis(), p)); sk.set_bone_pose_position(n, p)
	if not i.get("block", false):
		if not haut_teile:
			haut_teile = Skin.new()
			for n in K.size(): haut_teile.add_bind(n, Transform3D(Basis(), -K[n][2]))
		var f := Color.hex((int(i.fur) << 8) | 255); var h := Color.hex((int(i.get("skin", 0xd99b6c)) << 8) | 255)
		_netz(Bau.D.ape if held else Bau.D.mini, "affe", f, h); if held: fell = _netz(Bau.D.fur, "fell", f, h); fell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for b: String in L.wear:
		var a := BoneAttachment3D.new(); a.bone_name = b; sk.add_child(a)
		for m: String in L.wear[b]: a.add_child(Bau.netz(L.wear[b][m], m))
	if held and i.get("aura", false): var l := OmniLight3D.new(); l.light_color = Color(1, 0.7, 0.1); l.light_energy = 2; l.omni_range = 5; l.position.y = 1.4; add_child(l)
func _netz(m: Mesh, s: String, f: Color, h: Color) -> MeshInstance3D: var o := MeshInstance3D.new(); o.mesh = m; o.skin = haut_teile; o.material_override = Bau.stoff(s); sk.add_child(o); o.skeleton = NodePath(".."); o.set_instance_shader_parameter("fell", Vector3(f.r, f.g, f.b)); o.set_instance_shader_parameter("haut", Vector3(h.r, h.g, h.b)); o.custom_aabb = AABB(Vector3(-2, -1, -2), Vector3(4, 5, 4)); return o
func r(n: int, x := 0.0, y := 0.0, z := 0.0) -> void: sk.set_bone_pose_rotation(n, Quaternion(Basis.from_euler(Vector3(x, y, z), EULER_ORDER_XYZ)))
func elbow(l: float, q: float) -> void: sk.set_bone_pose_rotation(FOREL, Quaternion(AL, l)); sk.set_bone_pose_rotation(FORER, Quaternion(AR, q))
func arms(a: float, b: float, c: float, d: float) -> void: r(ARML, a, 0, b); r(ARMR, c, 0, -d)
func legs(a: float, b: float, c: float, d: float) -> void: r(LEGL, a); r(LEGR, b); r(SHINL, c); r(SHINR, d)
func hip(x: float) -> void: sk.set_bone_pose_position(HIPS, Vector3(x, 0.85, 0))
func reset(bx := 0.0, y := 0.0) -> void: r(HIPS); r(CHEST); r(HEAD); hip(0); sk.rotation = Vector3(bx, 0, 0); sk.position.y = y
func run(p: float, a := 1.0) -> void:
	reset(0.2 * a, absf(cos(p) * a) * 0.14); var s := sin(p) * a; var c := cos(p) * a; arms(s * 1.05, 0.62 - 0.1 * a, -s * 1.05, 0.62 - 0.1 * a); elbow(0.25 + a * (0.8 - s * 0.35), 0.25 + a * (0.8 + s * 0.35)); legs(-s * 0.95 - 0.12 * a, s * 0.95 - 0.12 * a, a * (0.65 + 0.65 * maxf(0, -c)), a * (0.65 + 0.65 * maxf(0, c))); r(CHEST, 0, s * 0.28); r(HIPS, 0, -s * 0.22); r(HEAD, -0.14 * a, -s * 0.2)
func dance(b: float, st := 0) -> void:
	reset(); var k := absf(sin(b * PI)); var s := sin(b * PI); var h := 1 - k
	match st % 4:
		0: arms(0, -1.9 - k * 0.3, 0, -1.9 - k * 0.3); elbow(0.5 - k * 0.4, 0.5 - k * 0.4); sk.position.y = k * 0.2; legs(-0.25 * h, -0.25 * h, 0.5 * h, 0.5 * h); r(HEAD, k * 0.25 - 0.1); r(CHEST, 0, 0, s * 0.1)
		1: var q := floori(b) % 2 != 0; arms(-1.2 if q else 0.4, 0.4, 0.4 if q else -1.2, 0.4); elbow(1.7, 1.7); hip(s * 0.16); r(HIPS, 0, s * 0.5); r(CHEST, 0, -s * 0.8); sk.position.y = k * 0.08; legs(-0.3 + s * 0.3, -0.3 - s * 0.3, 0.6, 0.6); r(HEAD, 0, s * 0.4)
		2: arms(-0.6 + k * 0.3, 0.1, -0.6 + k * 0.3, 0.1); elbow(2 + s * 0.5, 2 - s * 0.5); sk.position.y = -0.05; legs(-0.6, -0.6, 1.1, 1.1); r(CHEST, 0.3 - k * 0.25); r(HEAD, -0.2)
		3: var w := b * PI / 2; sk.rotation.y = w * 2 if floori(b / 4) % 2 else -w * 2; arms(0, -0.8 + sin(w * 2) * 0.5, 0, -0.8 - sin(w * 2) * 0.5); elbow(0.2, 0.2); legs(-0.5 * k, 0, 0.9 * k, 0); sk.position.y = k * 0.15; r(HEAD, 0, 0, s * 0.2)
func sit() -> void: reset(0, -0.45); arms(-1, 0.55, -1, 0.55); elbow(0.4, 0.4); legs(-1.45, -1.45, 1.2, 1.2)
func aim(p: float, a: float) -> void: run(p, a); r(ARMR, -1.5, 0, -0.62); sk.set_bone_pose_rotation(FORER, Quaternion(AR, 0.05)); r(ARML, -1.25, 0.5, 0.62); sk.set_bone_pose_rotation(FOREL, Quaternion(AL, 0.6)); sk.rotation.x = 0.05
func air() -> void: reset(0.12); arms(-0.3, -1.2, -0.3, -1.6); elbow(0.5, 0.5); legs(-1.25, -0.5, 1.4, 0.9); r(HEAD, -0.15)
