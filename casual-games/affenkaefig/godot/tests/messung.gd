extends Node
# Misst Zeichenaufrufe, Dreiecke und Rechenzeit je Baustein: probe=messung&q=0..2 (mit Bildschirm starten, headless zaehlt nichts)
const ORTE := {"Festival Tag": [0, 70, 3.14, 60], "Festival Nacht": [0, 70, 3.14, 600], "Bahnhof": [-1430, -655, 1.0, 60], "Rathaus": [-2187, -990, 2.0, 60], "Vorfeld": [92, 175, 3.3, 60]}
var s: Node
func _ready() -> void:
	s = get_parent(); await get_tree().create_timer(0.5).timeout; s.ui.los(); print("MESS start %.1f s, Speicher %.0f MB" % [Time.get_ticks_msec() / 1000.0, Performance.get_monitor(Performance.MEMORY_STATIC) / 1e6])
	if s.probe.has("fahrt"): await _fahrt(); get_tree().quit(); return
	for id: String in ORTE:
		if s.probe.has("ort") and not id.begins_with(s.probe.ort): continue
		var o: Array = ORTE[id]; s.himmel.uhr = o[3]; s.hin(o[0], o[1], o[2]); RenderingServer.render_loop_enabled = false
		for i in 150: await get_tree().process_frame
		RenderingServer.render_loop_enabled = true
		for i in 4: await get_tree().process_frame
		var R := func(m: int) -> float: return Performance.get_monitor(m)
		print("MESS %-15s Aufrufe %5d  Dreiecke %5.2f Mio  Objekte %5d  Textur %4.0f MB  Puffer %4.0f MB" % [id, R.call(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), R.call(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, R.call(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), R.call(Performance.RENDER_TEXTURE_MEM_USED) / 1e6, R.call(Performance.RENDER_BUFFER_MEM_USED) / 1e6])
		if s.probe.has("zerlege"): _zerlege(); continue
		if s.probe.has("bildzeit"): # Dauer ganzer Bilder; ohne Grafikkarte nur als Vergleich zweier Staende brauchbar
			var l := []
			for i in 14: var a := Time.get_ticks_usec(); await RenderingServer.frame_post_draw; l.append((Time.get_ticks_usec() - a) / 1000.0)
			l.sort(); print("MESS Bildzeit %s  Mitte %.0f ms  schnellstes %.0f ms" % [id, l[7], l[0]]); continue
		var teile := {"alles": func() -> void: s._process(0.0166), "stadt": func() -> void: s.stadt.update(s._p3(), 1), "fest": func() -> void: s.fest.tick(s.beat, s.himmel.nacht, true), "leben": func() -> void: s._leben(0.0166, s._p(), 1.0), "marken": func() -> void: s.marken.tick(s.beat * 0.45, 0.0166, s.himmel.nacht), "kampf": func() -> void: s.kampf.tick(0.0166), "bahn": func() -> void: s.bahn.tick(0.0166), "orte": func() -> void: s.orte.tick(s._p(), s.beat, 0.0166), "rennen": func() -> void: s.rennen.tick(0.0166), "einsatz": func() -> void: s.einsatz.tick(0.0166), "aufgabe": func() -> void: s.aufgabe.tick(0.0166), "laden": func() -> void: s.laden.tick(0.0166), "himmel": func() -> void: s.himmel.tick(0.0166, s._p3()) if s.himmel.has_method("tick") else null}
		var t := "MESS    ms:"
		for n: String in teile:
			var a := Time.get_ticks_usec()
			for i in 120: teile[n].call()
			t += "  %s %.2f" % [n, (Time.get_ticks_usec() - a) / 120000.0]
		print(t)
	get_tree().quit()
func _zerlege() -> void: # Welche Netze liegen im Blick? Gezaehlt nach Baustein und Material
	var kosten := {}; var E: Array[Plane] = s.cam.get_frustum(); var P: Vector3 = s.cam.global_position; var summe := 0
	for g: GeometryInstance3D in s.find_children("*", "GeometryInstance3D", true, false):
		if not g.is_visible_in_tree(): continue
		var b: AABB = g.global_transform * (g.custom_aabb if g.custom_aabb.size != Vector3.ZERO else g.get_aabb()); var d := b.get_center().distance_to(P)
		if g.visibility_range_end > 0 and d > g.visibility_range_end or d < g.visibility_range_begin: continue
		if E.any(func(e: Plane) -> bool: return e.distance_to(b.get_support(-e.normal)) > 0): continue
		var m: Mesh = g.mesh if g is MeshInstance3D else g.multimesh.mesh if g is MultiMeshInstance3D else null; var n := m.get_surface_count() if m else 1; var k: Node = g
		while k.get_parent() != s: k = k.get_parent()
		var h: Node = g.get_parent(); while h and not h.get_script(): h = h.get_parent()
		var mat: Material = g.material_override; if not mat and m and n: mat = m.surface_get_material(0)
		var name_ := "%s < %s  %s  %s" % [k.get_script().get_global_name() if k.get_script() else k.get_class(), h.get_script().get_global_name() if h else "", g.get_class(), mat.shader.resource_path.get_file() if mat is ShaderMaterial else str(mat.get_class()) if mat else "-"]; var dr := 0
		for i in n: if m: var sf := RenderingServer.mesh_get_surface(m.get_rid(), i); dr += int(sf.get("index_count", 0) if sf.get("index_count", 0) else sf.vertex_count) / 3
		if g is MultiMeshInstance3D: dr *= g.multimesh.visible_instance_count if g.multimesh.visible_instance_count >= 0 else g.multimesh.instance_count
		kosten[name_] = kosten.get(name_, Vector3i.ZERO) + Vector3i(n, 1, dr); summe += n
	var t := kosten.keys(); t.sort_custom(func(a, b): return kosten[a].x > kosten[b].x); print("MESS    im Blick: ", summe)
	for n in t.slice(0, 10): print("MESS      %4d  %s (%d Netze, %d Tsd Dreiecke)" % [kosten[n].x, n, kosten[n].y, kosten[n].z / 1000])
	t.sort_custom(func(a, b): return kosten[a].z > kosten[b].z)
	for n in t.slice(0, 7): print("MESS      %5d Tsd  %s (%d)" % [kosten[n].z / 1000, n, kosten[n].x])
func _fahrt() -> void: # 25 m/s von Westen bis zum Flugplatz: welche Bilder dauern zu lange?
	s.set_process(false); s.hin(-2600, -1200, 1.8); var l := []; var teil := {}
	for i in 2400:
		s.me.x += 0.83 * 1.1; s.me.z += 0.83 * 0.42; s.me.y = 60.0; var a := Time.get_ticks_usec(); s.stadt.update(s._p3(), 1); var b := Time.get_ticks_usec(); s._process(0.033); var c := Time.get_ticks_usec(); l.append((c - a) / 1000.0)
		if b - a > 3000: teil[i] = (b - a) / 1000.0
		await get_tree().process_frame
	var g := l.duplicate(); g.sort(); print("MESS Fahrt: Mitte %.1f ms, 99%% %.1f ms, laengstes %.1f ms, Bilder ueber 8 ms: %d" % [g[1200], g[2376], g[-1], g.filter(func(x: float) -> bool: return x > 8).size()]); print("MESS Stadt ueber 3 ms: ", teil.size(), "  ", teil.values().slice(0, 14))
