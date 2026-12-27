extends SceneTree
# Modell-Schau: godot --path . -s tools/schau.gd -- <bild.png> <looks,…> [pose] [nah]
func _init() -> void: _los.call_deferred()
func _los() -> void:
	load("res://bau.gd").load_all()
	var a := OS.get_cmdline_user_args(); var w := Node3D.new(); root.add_child(w); var e := WorldEnvironment.new(); var u := Environment.new(); u.background_mode = Environment.BG_COLOR; u.background_color = Color(0.42, 0.5, 0.6); u.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; u.ambient_light_color = Color(0.75, 0.82, 0.95); u.ambient_light_energy = 0.75; u.tonemap_mode = Environment.TONE_MAPPER_AGX; e.environment = u; w.add_child(e)
	var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.75, 0.65, 0); l.light_energy = 2.3; l.light_color = Color(1, 0.94, 0.85); l.shadow_enabled = true; l.directional_shadow_max_distance = 20; w.add_child(l); var b := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(40, 40); b.mesh = pm; var bm := StandardMaterial3D.new(); bm.albedo_color = Color(0.25, 0.27, 0.25); b.material_override = bm; w.add_child(b); var c := Camera3D.new(); w.add_child(c); c.fov = 30
	var nah := a.size() > 3; var L := a[1].split(","); var n := L.size()
	for i in n:
		var f = load("res://affe.gd").new(L[i].trim_suffix("*").trim_suffix("-"), not L[i].ends_with("-")); w.add_child(f); f.position.x = (i - (n - 1) / 2.0) * (2.0 if not nah else 1.0); f.rotation.y = PI * 0.92 if L[i].ends_with("*") else -0.35; match a[2] if a.size() > 2 else "run":
			"run": f.run(1.0, 1)
			"steh": f.run(0, 0)
			"aim": f.aim(1, 0.5)
			"tanz": f.dance(0.4, 1)
	if nah: c.fov = 14; c.position = Vector3(0, 1.95, 5.6); c.look_at(Vector3(0, 1.72, 0))
	else: c.position = Vector3(0, 1.7, 1.7 * n + 1.8); c.look_at(Vector3(0, 1.0, 0)); c.fov = 32
	for i in 4: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(a[0]); quit()
