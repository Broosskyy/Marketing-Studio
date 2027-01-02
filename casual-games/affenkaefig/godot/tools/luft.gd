# Packt die Luftbilder in eine eigene Datei, die nach dem Spielstart nachgeladen wird: godot --headless --path . -s tools/luft.gd -- <ziel.pck> <Ordner …>
extends SceneTree
func _init():
	var A := OS.get_cmdline_user_args(); var p := PCKPacker.new(); p.pck_start(A[0])
	for d in A.slice(1):
		if not d.ends_with("/"): p.add_file(d, d); continue
		for f in DirAccess.get_files_at(d):
			if d.ends_with("form/") and (f in ["affe.bin", "putz.bin"] or f.ends_with("_nah.bin")): continue # Affe steckt im Paket welt, seine feinste Stufe in foto, die der Menschen nur in den Apps
			p.add_file(d + f, d + f)
	print("Paket ", error_string(p.flush())); quit()
