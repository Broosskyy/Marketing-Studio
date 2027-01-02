extends SceneTree
# Figuren im Studio: godot --path . -s tools/schau_leute.gd -- <bild.png> posen|<look,look,..> [Zeit 0..1] [Nahaufnahme 0|1]; lena:2 zeigt die Fernstufe 2
func _init() -> void: _los.call_deferred()
func _los() -> void:
	create_timer(100).timeout.connect(quit); load("res://bau.gd").load_all(); var A: GDScript = load("res://affe.gd"); A.melde_an(); var a := OS.get_cmdline_user_args(); var w := Node3D.new(); root.add_child(w); var u := Environment.new(); var sk := Sky.new(); sk.sky_material = ProceduralSkyMaterial.new()
	u.background_mode = Environment.BG_SKY; u.sky = sk; u.tonemap_mode = Environment.TONE_MAPPER_ACES; u.ssao_enabled = true; var e := WorldEnvironment.new(); e.environment = u; w.add_child(e); var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.8, 0.6, 0); l.light_energy = 0.8; u.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; u.ambient_light_color = Color(0.72, 0.8, 0.95); u.ambient_light_energy = 0.35; u.tonemap_mode = Environment.TONE_MAPPER_AGX; l.shadow_enabled = true; l.directional_shadow_max_distance = 40; w.add_child(l)
	var b := MeshInstance3D.new(); var p := PlaneMesh.new(); p.size = Vector2(120, 120); b.mesh = p; var m := StandardMaterial3D.new(); m.albedo_color = Color("#4a4a4c"); b.material_override = m; w.add_child(b); var f := float(a[2]) if a.size() > 2 else 0.3; var nah := a.size() > 3 and a[3] == "1"
	var posen := a[1] == "posen"; var L: PackedStringArray = ["jonas", "lena", "classic"] if posen else a[1].split(","); var n := 24 if posen else L.size(); var s := 12 if posen else mini(6, n)
	for i in n:
		var wer := L[i % L.size()].split(":"); var o: Node3D = A.new(wer[0], not posen); w.add_child(o); if wer.size() > 1: _fern(o, wer[1])
		o.position = Vector3((i % s - (s - 1) / 2.0) * (1.75 if posen else 0.62 if nah else 1.15), 0, -(i / s) * 2.2); o.rotation.y = 0.35
		if posen and i >= 22: o.dance(f * 4, 12 + i % 2)
		else: o.tu(14 + i if posen else int(a[4]) if a.size() > 4 else 16, f)
	var c := Camera3D.new(); w.add_child(c); c.fov = 30; c.position = Vector3(0, 3.6 if posen else 2.1 if nah else 1.5, 20.5 if posen else (0.4 + s * 0.85 if nah else 3.2 + s * 1.3)); c.look_at(Vector3(0, 1.0 if posen else 2.02 if nah else 1.06, 0)); c.current = true
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(a[0]); quit()

func _fern(o: Node3D, n: String) -> void:
	var F = load("res://form.gd").lade(o.art); var q: ShaderMaterial = o.koerper.material_override.duplicate(); q.set_shader_parameter("farbe", F.bild("n" + n + o.id_)); q.set_shader_parameter("relief", F.bild("n%srel" % n)); o.koerper.mesh = F.netz(int(n)); o.koerper.material_override = q
	if o.haar: o.haar.visible = false
