class_name Rucksack extends Node3D
# Raketenrucksack: liegt an vier Orten, danach dauerhaft dabei. In der Luft Springen halten
const ORTE := [Vector2(-346, -226), Vector2(-24, 84), Vector2(-2176, -1000), Vector2(-1436, -660)]
var s: Node; var da := false; var tank := 1.0; var halt := 0.0; var an := false; var modell := Node3D.new(); var flammen: Array[MeshInstance3D] = []; var liegt: Array[Node3D] = []; var klang := 0.0
func _init(spiel: Node) -> void:
	s = spiel; da = s.stand.get_value("s", "rucksack", false); var netz := _bau(); var a := MeshInstance3D.new(); a.mesh = netz; a.material_override = Quader.mat; modell.add_child(a); modell.position = Vector3(0, 1.42, -0.34)
	for e: float in [-0.17, 0.17]: var f := Bau.effekt(Bau.rohr(0.1, 0.01, 0.95, 10), "kraft", Color("#ff8a20")); f.position = Vector3(e, -0.36, 0); f.rotation.x = PI; f.visible = false; modell.add_child(f); flammen.append(f)
	if da: return
	for o: Vector2 in ORTE:
		var v: Vector3 = s.stosse(o.x, o.y, 1.2); var g := Node3D.new(); g.position = Vector3(v.x, Geo.ground(v.x, v.y), v.y); add_child(g); var m := MeshInstance3D.new(); m.mesh = netz; m.material_override = Quader.mat; m.scale = Vector3.ONE * 1.6; m.position.y = 1.3; g.add_child(m); var l := Bau.strahl(Color("#40c8ff")); l.scale = Vector3(0.45, 0.4, 0.45); g.add_child(l); var t := Bau.schild("JETPACK", 1.7, Color("#1b1b20")); t.position.y = 2.6; g.add_child(t); g.set_meta("dreh", m); liegt.append(g)
func _bau() -> Mesh:
	var q := Quader.new(); if not Quader.mat: q.bau(1).free()
	for e: float in [-0.17, 0.17]: q.rohr(Vector3(e, -0.24, 0), Vector3(e, 0.24, 0), 0.125, 0.125, "ffb80a", 0.28, 16); q.rohr(Vector3(e, 0.24, 0), Vector3(e, 0.38, 0), 0.125, 0.03, "c01a22", 0.3, 16); q.rohr(Vector3(e, -0.36, 0), Vector3(e, -0.24, 0), 0.12, 0.07, "3a3d42", 0.3, 14); q.kiste(Vector3(0.02, 0.36, 0.22), Vector3(e * 1.85, -0.1, -0.04), "c01a22", 0.4); q.rohr(Vector3(e, -0.05, 0), Vector3(e, 0.02, 0), 0.131, 0.131, "40c8ff", 0.2, 16, 1.6)
	q.kiste(Vector3(0.2, 0.42, 0.14), Vector3(0, 0, 0.03), "26282e", 0.5); return q.netz()
func geht() -> bool: return da and Geo.tief == null and not s.einsatz.an in ["royale", "online", "kaefig"] and not s.schwebt and s.kampf.tot <= 0
func schub(dt: float) -> void: # aus _laufen, vor der Schwerkraft
	an = false; var luft: bool = s.me.y > s.stand_h + 0.2; halt = halt + dt if s.ui.hoch_an() and s.spielt else 0.0
	if not luft: tank = minf(1, tank + dt / 1.8); return
	if not geht() or halt < 0.22 or tank <= 0: return
	an = true; tank = maxf(0, tank - dt / 3.6); s.gleit = false; var ziel := 13.0 if s.me.y < 95 else 0.0; s.me.vy += (ziel - s.me.vy) * minf(1, dt * 4) + 22 * dt
func tick(dt: float) -> void:
	for g in liegt.duplicate():
		var P: Vector3 = s._p3_abs(); var d: float = g.position.distance_to(P); g.visible = d < 260 and Geo.tief == null; if d > 260: continue
		g.get_meta("dreh").rotation.y += dt * 1.6; if d < 2.2 and not s.auto and Geo.tief == null: nimm(); return
	if not s.affe or not da: return
	if modell.get_parent() != s.affe:
		if modell.get_parent(): modell.get_parent().remove_child(modell)
		s.affe.add_child(modell)
	modell.visible = geht() or an; if s.auto or s.mit: an = false
	for f in flammen: f.visible = an; f.scale = Vector3(1, randf_range(0.7, 1.25), 1)
	klang -= dt; if an: s.beben = maxf(s.beben, 0.08); if klang <= 0: klang = 0.5; s.ton.fx("strahl", -14, 0.8)
	if an and randf() < dt * 20: s.splitter.los(s._p3_abs() + Vector3(0, 0.4, 0), 1, 2, [Color("#ff8a20"), Bau.GELB])
func nimm() -> void:
	da = true; for g in liegt: g.queue_free()
	liegt.clear(); s.ton.fx("fund"); s.ui.fund("Jetpack", "Springen, dann in der Luft " + ("die Taste halten" if s.ui.touch else s.ui.E.name_("sprung") + "-Taste halten"), Color("#40c8ff")); s.stand.set_value("s", "rucksack", true); s.sichern()
