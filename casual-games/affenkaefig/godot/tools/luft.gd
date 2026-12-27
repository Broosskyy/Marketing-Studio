# Packt die Luftbilder in eine eigene Datei, die nach dem Spielstart nachgeladen wird: godot --headless --path . -s tools/luft.gd -- <ziel.pck> <Ordner …>
extends SceneTree
func _init():
	var A := OS.get_cmdline_user_args(); var p := PCKPacker.new(); p.pck_start(A[0])
	for d in A.slice(1): for f in DirAccess.get_files_at(d): p.add_file(d + f, d + f)
	print("Paket ", error_string(p.flush())); quit()
