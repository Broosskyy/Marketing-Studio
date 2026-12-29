extends Node
# Vergleichsbilder an festen Orten in einem Lauf: probe=ansicht aus=<ordner/praefix> [orte=1,2,..]. Uhr, Ort, Blick, Hoehe, Neigung
const O := {"1": [60, -1470, -690, 2.4], "2": [395, -1000, -560, 1.2], "3": [60, -2187, -1012, 0.6], "4": [620, -2020, -980, 1.9], "5": [290, -640, -40, 1.4], "6": [200, -2440, -880, 2.0], "7": [200, -1700, -760, 1.0], "8": [60, -30, 60, 3.0], "9": [120, -2412, -893, 2.0], "10": [320, -2412, -893, 1.0]}
func _ready() -> void:
	var s := get_parent(); s.ui.visible = false; s.vulkan.naechste = 1e9; s.wetter.fest_ = true; var L: PackedStringArray = str(s.probe.get("orte", "1,2,3,4")).split(",")
	for n in L:
		var t := Time.get_ticks_msec(); var o: Array = O[n]; if s.probe.has("nass"): s.wetter.nass = float(s.probe.nass)
		s.himmel.uhr = o[0]; s.himmel.letzte = -99.0; s.hin(o[1], o[2], o[3]); s.ui.visible = false; s.stadt.update(s._p3(), 3); while s.stadt.update(s._p3(), 3) > 0: pass
		for i in 50: await get_tree().process_frame
		s.himmel.uhr = o[0]; RenderingServer.render_loop_enabled = true
		for i in int(s.probe.get("bilder", 4)): await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s%s.png" % [s.probe.aus, n]); RenderingServer.render_loop_enabled = false; print("BILD %s %d ms" % [n, Time.get_ticks_msec() - t])
	get_tree().quit()
