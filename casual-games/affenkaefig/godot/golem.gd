class_name Golem extends Node3D
# Weltboss aus Basaltbrocken mit gluehenden Fugen; Glieder haengen an eigenen Gelenken, etwa zwei Meter hoch bei Massstab 1
var rumpf := Node3D.new(); var kopf := Node3D.new(); var arme: Array[Node3D] = []; var beine: Array[Node3D] = []; var licht := OmniLight3D.new()
func _init(farbe: String, seed_ := 3) -> void:
	var Z := RandomNumberGenerator.new(); Z.seed = seed_; var st := ["3b3739", "4a4548", "2e2b2d"]
	var brocken := func(q: Quader, p: Vector3, gr: Vector3, n: int) -> void:
		for i in n: var g := gr * Z.randf_range(0.62, 1.0); q.kiste(g, p + Vector3(Z.randf_range(-0.5, 0.5) * gr.x, Z.randf_range(-0.5, 0.5) * gr.y, Z.randf_range(-0.5, 0.5) * gr.z) * 0.55, st[Z.randi() % 3], 0.9, 0, 8, Basis.from_euler(Vector3(Z.randf_range(-0.5, 0.5), Z.randf_range(-0.8, 0.8), Z.randf_range(-0.5, 0.5))))
	add_child(rumpf); rumpf.position.y = 0.95; var q := Quader.new(); brocken.call(q, Vector3(0, 0.42, 0), Vector3(0.95, 0.62, 0.62), 7); brocken.call(q, Vector3(0, 0.02, 0), Vector3(0.6, 0.4, 0.45), 4)
	q.kiste(Vector3(0.3, 0.3, 0.3), Vector3(0, 0.42, 0.33), farbe, 0.4, -5.0, 0, Basis.from_euler(Vector3(0.6, 0.6, 0.2))); for i in 8: q.kiste(Vector3(0.05, 0.2 + Z.randf() * 0.2, 0.05), Vector3(Z.randf_range(-0.5, 0.5), Z.randf_range(0.0, 0.75), 0.3 + Z.randf() * 0.12), farbe, 0.4, 2.6, 0, Basis(Vector3.BACK, Z.randf_range(-1, 1)))
	for e: float in [-1.0, 1.0]: for i in 3: q.rohr(Vector3(e * (0.3 + i * 0.12), 0.72, -0.1), Vector3(e * (0.42 + i * 0.2), 1.1 + 0.12 * (i % 2), -0.3), 0.09, 0.012, farbe if i == 1 else "4a4548", 0.5, 6, 2.0 if i == 1 else 0.0)
	rumpf.add_child(q.bau(400)); rumpf.add_child(kopf); kopf.position = Vector3(0, 0.82, 0.12); var k := Quader.new(); brocken.call(k, Vector3(0, 0.12, 0), Vector3(0.36, 0.3, 0.34), 5); for e: float in [-0.09, 0.09]: k.kiste(Vector3(0.1, 0.045, 0.06), Vector3(e, 0.14, 0.21), farbe, 0.3, 6.0)
	k.kiste(Vector3(0.22, 0.03, 0.05), Vector3(0, 0.01, 0.21), farbe, 0.3, 3.0); kopf.add_child(k.bau(400))
	for e: float in [-1.0, 1.0]:
		var a := Node3D.new(); a.position = Vector3(e * 0.6, 0.62, 0); rumpf.add_child(a); arme.append(a); var w := Quader.new(); brocken.call(w, Vector3(e * 0.06, -0.05, 0), Vector3(0.36, 0.36, 0.36), 3); brocken.call(w, Vector3(e * 0.12, -0.42, 0.04), Vector3(0.24, 0.42, 0.24), 4); brocken.call(w, Vector3(e * 0.14, -0.88, 0.1), Vector3(0.42, 0.42, 0.42), 5); w.kiste(Vector3(0.07, 0.5, 0.07), Vector3(e * 0.12, -0.5, 0.16), farbe, 0.4, 2.6, 0, Basis(Vector3.BACK, 0.2)); a.add_child(w.bau(400))
		var b := Node3D.new(); b.position = Vector3(e * 0.26, 0.92, 0); add_child(b); beine.append(b); var x := Quader.new(); brocken.call(x, Vector3(0, -0.3, 0), Vector3(0.3, 0.46, 0.3), 4); brocken.call(x, Vector3(0, -0.72, 0.05), Vector3(0.38, 0.32, 0.44), 4); b.add_child(x.bau(400))
	licht.light_color = Color(farbe); licht.omni_range = 5; licht.light_energy = 2; licht.position = Vector3(0, 1.3, 0.8); add_child(licht)
func pose(ph: float, lauf: float, tat: String, u: float, schlaeft: bool, beat: float) -> void: # u: 0..1 Ausholen
	var s := sin(ph) * lauf; beine[0].rotation.x = -s * 0.7; beine[1].rotation.x = s * 0.7; arme[0].rotation = Vector3(s * 0.6, 0, -0.12); arme[1].rotation = Vector3(-s * 0.6, 0, 0.12); rumpf.position.y = 0.95 + absf(cos(ph)) * 0.05 * lauf + sin(beat * PI) * 0.015; rumpf.rotation = Vector3(0.12, s * 0.12, 0); kopf.rotation = Vector3.ZERO; licht.light_energy = 1.5 + 2 * pow(1 - fposmod(beat, 1), 2)
	match tat:
		"stampf": for a in arme: a.rotation.x = -3.0 * smoothstep(0.0, 0.75, u) + 2.6 * smoothstep(0.88, 1.0, u)
		"wurf": arme[1].rotation.x = -2.9 * smoothstep(0.0, 0.7, u) + 2.2 * smoothstep(0.8, 1.0, u); rumpf.rotation.y = 0.5 * u
		"sprung": for b in beine: b.rotation.x = -0.9 * sin(u * PI)
	if tat == "sprung": for a in arme: a.rotation.x = -2.6 * sin(u * PI * 0.9)
	if schlaeft: rumpf.position.y = 0.5; rumpf.rotation.x = 0.75; kopf.rotation.x = 0.4; licht.light_energy = 0.4; for b in beine: b.rotation.x = -1.3
