extends SceneTree
# Autos im Studio: godot --path . -s tools/schau_auto.gd -- <bild.png> <typ:r,...> [winkel] [nah] [grob]
func _init() -> void: _los.call_deferred()
func _los() -> void:
	create_timer(100).timeout.connect(quit); load("res://bau.gd").load_all(); var a := OS.get_cmdline_user_args(); var w := Node3D.new(); root.add_child(w); var u := Environment.new(); var sk := Sky.new(); var pm := ProceduralSkyMaterial.new(); pm.sky_top_color = Color("#2f62a8"); pm.sky_horizon_color = Color("#b9c8d4"); pm.ground_horizon_color = Color("#8a8880"); pm.ground_bottom_color = Color("#3a3833"); sk.sky_material = pm
	u.background_mode = Environment.BG_SKY; u.sky = sk; u.tonemap_mode = Environment.TONE_MAPPER_ACES; u.ssao_enabled = true; var e := WorldEnvironment.new(); e.environment = u; w.add_child(e); var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.8, 0.75, 0); l.light_energy = 1.7; l.shadow_enabled = true; l.directional_shadow_max_distance = 30; w.add_child(l)
	var b := MeshInstance3D.new(); var p := PlaneMesh.new(); p.size = Vector2(80, 80); b.mesh = p; var m := StandardMaterial3D.new(); m.albedo_color = Color("#5a5a5c"); m.roughness = 0.9; b.material_override = m; w.add_child(b); var L := a[1].split(","); var wi := float(a[2]) if a.size() > 2 else 0.6; var nah := float(a[3]) if a.size() > 3 else 1.0; var s := ceili(sqrt(L.size()))
	for i in L.size():
		var q := L[i].split(":"); var o := Node3D.new(); w.add_child(o); o.position = Vector3((i % s - (s - 1) / 2.0) * 3.6, 0, -(i / s) * 6.4); o.rotation.y = wi; var r: Array[Node3D] = []; var g: Node3D = load("res://autonetz.gd").baue(q[0], float(q[1]), r, o); o.add_child(g)
		if a.size() > 4: for c in o.find_children("*", "MeshInstance3D", true, false): c.visibility_range_begin = 0; c.visibility_range_end = 0; if c.get_index() == 0: c.visible = false
	var c := Camera3D.new(); w.add_child(c); c.fov = 30; c.position = Vector3(0, 1.1 + s * 0.9, (4.6 + s * 4.2) * nah); c.look_at(Vector3(0, 0.55, -(s - 1) * 2.4)); c.current = true
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(a[0]); quit()
