extends SceneTree
# Wie viel sichtbare Dachflaeche hat keinen Kollisionskoerper darunter? godot --headless --path . -s tools/dachluecken.gd
func _init() -> void:
	Geo.load_height(); Geo.load_houses(); var ges := 0.0; var ohne := 0.0; var L := []
	for ord: String in ["t", "f"]:
		for f in DirAccess.get_files_at("res://data/" + ord):
			if not f.ends_with(".haus.res"): continue
			var k := f.get_slice(".", 0).split("_"); var c := Vector3(int(k[0]) * 256, 0, int(k[1]) * 256); var F := (load("res://data/%s/%s" % [ord, f]) as Mesh).get_faces()
			for i in range(0, F.size(), 3):
				var n := (F[i + 2] - F[i]).cross(F[i + 1] - F[i]); var fl := n.length() / 2; if fl < 0.5 or absf(n.y) / (fl * 2) < 0.3: continue
				var m := (F[i] + F[i + 1] + F[i + 2]) / 3 + c; if m.y - Geo.ground(m.x, m.z) < 1.8: continue
				ges += fl
				if not Geo.solid(m.x, m.z, 0.5): ohne += fl; L.append([fl, m])
	L.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	print("Dachflaeche %d m2, ohne Koerper %d m2 (%.1f %%)" % [ges, ohne, ohne / ges * 100])
	for q: Array in L.slice(0, 12): print("%d m2 bei %.0f %.0f, %.1f m hoch" % [q[0], q[1].x, q[1].z, q[1].y - Geo.ground(q[1].x, q[1].z)])
	quit()
