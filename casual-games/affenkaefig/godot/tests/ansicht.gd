extends Node
# Vergleichsbilder an festen Orten in einem Lauf: probe=ansicht aus=<ordner/praefix> [orte=1,2,..]. Uhr, Ort, Blick, Hoehe, Neigung
const O := {"1": [60, -1470, -690, 2.4], "2": [395, -1000, -560, 1.2], "3": [60, -2187, -1012, 0.6], "4": [620, -2020, -980, 1.9], "5": [290, -640, -40, 1.4], "6": [200, -2440, -880, 2.0], "7": [200, -1700, -760, 1.0], "8": [60, -30, 60, 3.0], "9": [120, -2412, -893, 2.0], "10": [320, -2412, -893, 1.0], "11": [200, -2085, -960, 1.4], "12": [60, -100, 90, 2.6], "13": [600, -40, 40, 3.1]}
func _autos(s: Node) -> void: # Fuhrpark vor die Kamera stellen: autos=1
	var v := Vector2(sin(s.blick.x), cos(s.blick.x)) * (-1.0 if s.probe.autos == "2" else 1.0); var q := Vector2(-v.y, v.x); var p := Vector2(s._p3().x, s._p3().z); var i := 0
	for t: Array in [["kombi", 0.02, -2.6, 7.0], ["sport", 0.35, 2.4, 6.5], ["kombi", 0.4, -3.0, 13.0], ["kombi", 0.14, 2.8, 13.5], ["van", 0.0, -3.2, 20.0], ["patrol", 0.0, 2.8, 20.0]]:
		var c := Auto.new(t[0], t[1]); var o: Vector2 = p + v * float(t[3]) + q * float(t[2]); c.place(o.x, o.y, atan2(-v.x, -v.y) + (0.35 if i % 2 == 0 else -0.35)); c.keep = true; s.add_child(c); s.autos.append(c); i += 1
func _zaehl(s: Node) -> void: # zaehl=1: welche Netze wie viele Dreiecke ins Bild und in die Schatten bringen (ohne Sichtpruefung)
	var k := get_viewport().get_camera_3d().global_position; var su := {}
	for n: GeometryInstance3D in s.find_children("*", "GeometryInstance3D", true, false):
		if not n.is_visible_in_tree(): continue
		var d := n.global_position.distance_to(k); if n.visibility_range_end > 0 and d > n.visibility_range_end + n.visibility_range_end_margin or d < n.visibility_range_begin: continue
		var m: Mesh = n.multimesh.mesh if n is MultiMeshInstance3D and n.multimesh else n.mesh if n is MeshInstance3D else null; if not m is ArrayMesh: continue
		var z := 0; for o in m.get_surface_count(): z += (m.surface_get_array_index_len(o) if m.surface_get_array_index_len(o) > 0 else m.surface_get_array_len(o)) / 3
		if n is MultiMeshInstance3D: z *= n.multimesh.visible_instance_count if n.multimesh.visible_instance_count >= 0 else n.multimesh.instance_count
		var ma := n.material_override; var na: String = (ma.shader.resource_path.get_file() if ma is ShaderMaterial and ma.shader else "?") + (" S" if n.cast_shadow else "")
		su[na] = su.get(na, Vector2i()) + Vector2i(z, 1)
	var w := su.keys(); w.sort_custom(func(a: String, b: String) -> bool: return su[a].x > su[b].x); for n: String in w.slice(0, 16): print("BILD zaehl: %.2f Mio in %d Netzen: %s" % [su[n].x / 1e6, su[n].y, n])
func _ready() -> void:
	var s := get_parent(); s.ui.visible = false; s.vulkan.naechste = 1e9; s.wetter.fest_ = true; var L: PackedStringArray = str(s.probe.get("orte", "1,2,3,4")).split(",")
	for n in L:
		var t := Time.get_ticks_msec(); var o: Array = O.get(n, Array(str(s.probe.get("hier", "")).split_floats(","))); # hier=Uhr,x,z,Blick als Ort 0
		if s.probe.has("nass"): s.wetter.nass = float(s.probe.nass)
		s.himmel.uhr = o[0]; s.himmel.letzte = -99.0; s.hin(o[1], o[2], o[3]); s.ui.visible = false; s.stadt.update(s._p3(), 3); while s.stadt.update(s._p3(), 3) > 0: pass
		if s.probe.has("autos"): _autos(s)
		for i in 50: await get_tree().process_frame
		for k: String in ['tonemap_agx_contrast', 'adjustment_saturation']: if s.probe.has(k): s.himmel.env.set(k, float(s.probe[k]))
		s.himmel.uhr = o[0]; RenderingServer.render_loop_enabled = true
		for i in int(s.probe.get("bilder", 4)): await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s%s.png" % [s.probe.aus, n])
		if s.probe.has("zaehl"): _zaehl(s)
		RenderingServer.render_loop_enabled = false; print("BILD %s %d ms, Grafikspeicher %d MB (Texturen %d, Puffer %d), Aufrufe %d, Dreiecke %d" % [n, Time.get_ticks_msec() - t, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1e6, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1e6, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
	get_tree().quit()
