extends SceneTree
# Figuren im Studio: godot --path . -s tools/schau_leute.gd -- <bild.png> posen|<look,look,..> [Zeit 0..1] [Nahaufnahme 0|1]
func _init() -> void: _los.call_deferred()
func _los() -> void:
	create_timer(100).timeout.connect(quit); load("res://bau.gd").load_all(); var A: GDScript = load("res://affe.gd"); A.melde_an(); var a := OS.get_cmdline_user_args(); var w := Node3D.new(); root.add_child(w); var u := Environment.new(); var sk := Sky.new(); sk.sky_material = ProceduralSkyMaterial.new()
	u.background_mode = Environment.BG_SKY; u.sky = sk; u.tonemap_mode = Environment.TONE_MAPPER_ACES; u.ssao_enabled = true; var e := WorldEnvironment.new(); e.environment = u; w.add_child(e); var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.8, 0.6, 0); l.light_energy = 1.6; l.shadow_enabled = true; l.directional_shadow_max_distance = 40; w.add_child(l)
	var b := MeshInstance3D.new(); var p := PlaneMesh.new(); p.size = Vector2(120, 120); b.mesh = p; var m := StandardMaterial3D.new(); m.albedo_color = Color("#6a6a6c"); b.material_override = m; w.add_child(b); var f := float(a[2]) if a.size() > 2 else 0.3; var nah := a.size() > 3 and a[3] == "1"
	var posen := a[1] == "posen"; var L: PackedStringArray = ["jonas", "lena", "classic"] if posen else a[1].split(","); var n := 24 if posen else L.size(); var s := 12 if posen else mini(6, n)
	for i in n:
		var o: Node3D = A.new(L[i % L.size()], not posen); w.add_child(o); o.position = Vector3((i % s - (s - 1) / 2.0) * (1.75 if posen else 1.25), 0, -(i / s) * 2.2); o.rotation.y = 0.35
		if posen and i >= 22: o.dance(f * 4, 12 + i % 2)
		else: o.tu(14 + i if posen else 16, f)
	var c := Camera3D.new(); w.add_child(c); c.fov = 30; c.position = Vector3(0, 3.6 if posen else 1.75, 20.5 if posen else (1.5 if nah else 4.2 + s * 1.4)); c.look_at(Vector3(0, 1.0 if posen else 1.75 if nah else 1.0, -1)); c.current = true
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(a[0]); quit()
