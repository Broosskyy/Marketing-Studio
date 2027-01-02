extends SceneTree
# Strassenmoebel im Studio: godot --path . -s tools/schau_moebel.gd -- <bild.png> bank,tonne,...
func _init() -> void: _los.call_deferred()
func _los() -> void:
	create_timer(100).timeout.connect(quit); var M: GDScript = load("res://moebel.gd"); var a := OS.get_cmdline_user_args(); var w := Node3D.new(); root.add_child(w); var u := Environment.new(); u.background_mode = Environment.BG_COLOR; u.background_color = Color("#aab4c0"); u.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; u.ambient_light_color = Color(0.75, 0.82, 0.95); u.ambient_light_energy = 0.5; u.tonemap_mode = Environment.TONE_MAPPER_ACES
	var e := WorldEnvironment.new(); e.environment = u; w.add_child(e); var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.8, 0.6, 0); l.light_energy = 1.3; l.shadow_enabled = true; w.add_child(l); var b := MeshInstance3D.new(); var p := PlaneMesh.new(); p.size = Vector2(60, 60); b.mesh = p; w.add_child(b)
	var L: PackedStringArray = a[1].split(","); var x := 0.0; var s := ceili(L.size() / 2.0)
	for i in L.size():
		var q: Array = M.lade(L[i]); var o := MeshInstance3D.new(); o.mesh = q[0]; o.material_override = q[1]; var g: AABB = o.mesh.get_aabb(); if i == s: x = 0
		x += g.size.x / 2 + 0.3; o.position = Vector3(x, 0, -2.6 * (i / s)); x += g.size.x / 2 + 0.3; w.add_child(o); print(L[i], " ", g.size)
	var c := Camera3D.new(); w.add_child(c); c.fov = 32; c.position = Vector3(6, 4.6, 12); c.look_at(Vector3(5.2, 0.4, -1.2)); c.current = true
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(a[0]); quit()
