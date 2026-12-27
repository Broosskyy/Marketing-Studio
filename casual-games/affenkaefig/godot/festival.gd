class_name Festival extends Node3D
# Hauptbuehne, Zelte, Riesenrad, Publikum auf dem Flugplatz
const FEST := [[0, -24, 15], [-38, 4, 9.5], [40, 8, 9.5], [-36, 34, 6.5], [38, 38, 6.5], [-52, -22, 6]]
var hinten: Array[MeshInstance3D] = []; var vorn: Array[MeshInstance3D] = []; var laser: Array[Node3D] = []; var feuer: Array[MeshInstance3D] = []; var fern: Array[MeshInstance3D] = []
var rad := Node3D.new(); var kabinen: Array[MeshInstance3D] = []; var dj: Affe; var licht := OmniLight3D.new(); var knall := -9.0; var tor: MeshInstance3D
func _init(stufe: int) -> void:
	var b := Bau.prop(Bau.D.props.stage); b.position.z = -24; add_child(b)
	dj = Affe.new("shades"); dj.position = Vector3(0, 2.75, 0.9); b.add_child(dj); licht.light_color = Color(1, 0.35, 0.12); licht.omni_range = 14; licht.position = Vector3(0, 5, 3.2); b.add_child(licht)
	for i in 8: var m := Bau.strahl(Bau.ROT if i % 2 else Bau.GELB); m.position = Vector3(-10.5 + i * 3, 3, -5); m.scale.y = 1.35; b.add_child(m); hinten.append(m)
	for i in 6: var m := Bau.strahl(Color("#fff0d0") if i % 2 else Bau.ROT); m.position = Vector3(-12 + i * 4.8, 14.2, 1.8); b.add_child(m); vorn.append(m)
	var lm := BoxMesh.new(); lm.size = Vector3(0.045, 0.045, 70)
	for q: Array in [[Vector3(-10.6, 11.8, 2), 9, Color.RED, 1.5, 0.16, 8], [Vector3(10.6, 11.8, 2), 9, Color("#18ff9a"), 1.5, 0.16, 8], [Vector3(-1.4, 8.5, 1.8), 3, Color("#ff2010"), 0.7, 0.24, 24], [Vector3(1.4, 8.5, 1.8), 3, Color("#ff2010"), 0.7, 0.24, 24]]:
		var g := Node3D.new(); g.position = q[0]; g.set_meta("q", q); b.add_child(g); laser.append(g)
		for i in q[1]: var p := Node3D.new(); g.add_child(p); var m := Bau.effekt(lm, "laser", q[2]); m.position.z = 35; p.add_child(m)
	for i in 4: var f := QuadMesh.new(); f.size = Vector2(4, 8); var m := Bau.effekt(f, "flamme"); m.position = Vector3([-12.5, -4.8, 4.8, 12.5][i], 5.7, 4); m.set_instance_shader_parameter("o", i * 7.3); b.add_child(m); feuer.append(m)
	for s in 2: var f := QuadMesh.new(); f.size = Vector2(6, 7.8); var m := Bau.effekt(f, "leinwand", s); var ma := m.material_override as ShaderMaterial; ma.set_shader_parameter("s", float(s)); m.position = Vector3(-10.6 + s * 21.2, 7, 1.25); b.add_child(m)
	for z: Array in [[-38, 4, 9], [40, 8, 9], [-36, 34, 6], [38, 38, 6]]:
		var t := Bau.prop(Bau.D.props["tent%d" % z[2]]); t.position = Vector3(z[0], 0, z[1]); t.rotation.y = 0.9 if z[0] < 0 else -0.9; add_child(t); var l := []; for i in 28: var w := i / 28.0 * TAU; l.append([Vector3(sin(w) * z[2] * 1.12, z[2] * 0.62 + 0.1, cos(w) * z[2] * 1.12), Bau.WEISS if i % 2 else Bau.GELB, i / 4.0]); 
		t.add_child(Bau.birnen(l, 0.7))
	# Riesenrad
	var F: Dictionary = Bau.D.ferris; var r := Bau.prop(F.base); r.position = Vector3(-52, 0, -22); r.rotation.y = 0.5; add_child(r); rad.position.y = F.y; r.add_child(rad); Bau.prop(F.wheel, rad); var l := []
	for i in 84: var w := i / 84.0 * TAU; l.append([Vector3(cos(w) * 14, sin(w) * 14, 0.95), Bau.ROT if i % 3 else Bau.WEISS, i / 6.0])
	for i in 14: for j in range(1, 9): var w := i / 14.0 * TAU; l.append([Vector3(cos(w), sin(w), 0) * 14 * j / 9.0 + Vector3(0, 0, 0.95), Bau.GELB if i % 2 else Bau.ROT, j / 9.0])
	rad.add_child(Bau.birnen(l, 0.85)); for p: Vector3 in F.cabs: var c := Bau.netz(F.cab, "ding"); c.position = p; rad.add_child(c); kabinen.append(c)
	add_child(Bau.prop(Bau.D.props.gate)); l = []
	for i in 4: var z := 4.0 + i * 15; l.append_array(Bau.kette(Vector3(-24, 7.4, z), Vector3(24, 7.4, z), 34, 3, [Bau.GELB])); if i < 3: for s: float in [-24, 24]: l.append_array(Bau.kette(Vector3(s, 7.4, z), Vector3(s, 7.4, z + 15), 14, 1.8, [Bau.GELB, Bau.WEISS, Bau.ROT]))
	add_child(Bau.birnen(l, 0.7))
	var n: int = [140, 300, 420][stufe]; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.use_colors = true; mm.mesh = Bau.D.props.fan.m.values()[0] if Bau.D.props.fan.m.size() else Bau.D.props.fan.inst[0][0]; mm.instance_count = n; var hemd := [Bau.ROT, Color("#26222b"), Bau.WEISS, Bau.GELB, Color("#3c3540"), Color("#7c1a20"), Color("#26222b")]
	for i in n:
		var x := randf_range(2.4, 20) * (1 if i % 2 else -1); var c := Bau.lin(hemd.pick_random()); mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, PI + randf_range(-0.3, 0.3)).scaled(Vector3.ONE * randf_range(0.82, 1.06)), Vector3(x, 0, randf_range(-11, 26)))); mm.set_instance_color(i, Color.WHITE); mm.set_instance_custom_data(i, c)
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = Bau.stoff("publikum"); add_child(o)
	var tm := TorusMesh.new(); tm.inner_radius = 3; tm.outer_radius = 3.3; tor = MeshInstance3D.new(); tor.mesh = tm; tor.scale.y = 0.2; tor.position = Vector3(0, 0.05, 66); var ts := StandardMaterial3D.new(); ts.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; ts.albedo_color = Color(1, 0.75, 0.1); tor.material_override = ts; add_child(tor)
func tick(b: float, nacht: float, nah: bool) -> void:
	var k := pow(1 - fposmod(b, 1), 2.2); var hell := 0.35 + 0.65 * minf(1, nacht)
	for i in fern.size(): fern[i].rotation = Vector3(sin(b * 0.12 + i * 1.7) * 0.4, 0, cos(b * 0.1 + i) * 0.4); fern[i].set_instance_shader_parameter("a", (0.1 + k * 0.22) * minf(1, nacht)); fern[i].visible = nacht > 0.02
	if not nah: return
	dj.dance(b, 0 if floori(b / 16) % 2 else 1); licht.light_energy = 1.5 + k * 3
	for i in hinten.size(): hinten[i].rotation = Vector3(0.12, 0, sin(b * 0.39 + i * 0.7) * 0.75); hinten[i].set_instance_shader_parameter("a", (0.16 + k * 0.5) * hell)
	for i in vorn.size(): vorn[i].rotation = Vector3(2.1 + sin(b * 0.4 + i) * 0.25, 0, sin(b * 0.5 + i * 1.3) * 0.5); vorn[i].set_instance_shader_parameter("a", (0.14 if (floori(b) + i) % 3 else 0.5) * hell)
	var ph := fposmod(b, 32)
	for j in laser.size():
		var g := laser[j]; var q: Array = g.get_meta("q"); g.visible = ph >= q[5]; var B := b + j * 2; var sw := 0.35 + 0.65 * absf(sin(B * PI / 8)); var n: int = q[1]
		for i in n: var p := g.get_child(i) as Node3D; p.rotation = Vector3(q[4] + sin(B * 0.7 + (i % 2) * 1.5) * 0.1, ((i + 0.5) / n - 0.5) * q[3] * sw + sin(B * 0.4) * 0.25, 0); p.get_child(0).set_instance_shader_parameter("a", (0.25 + k * 0.75) * hell)
	if fposmod(ph, 16) < 0.1 and b - knall > 8: knall = b
	for i in 4: var q := b - knall - (i % 2) * 0.5; var p := pow(sin(q / 2 * PI), 0.6) if q > 0 and q < 2 else 0.0; feuer[i].visible = p > 0.02; feuer[i].set_instance_shader_parameter("p", p)
	rad.rotation.z = b * 0.03; for c in kabinen: c.rotation.z = -rad.rotation.z
