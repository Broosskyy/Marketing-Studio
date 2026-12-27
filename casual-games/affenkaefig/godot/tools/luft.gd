# Packt die Luftbilder in eine eigene Datei, die nach dem Spielstart nachgeladen wird: godot --headless --path . -s tools/luft.gd -- <ziel.pck>
extends SceneTree
func _init():
	var p := PCKPacker.new(); p.pck_start(OS.get_cmdline_user_args()[0])
	for d in ["res://data/a/", "res://data/f/"]: for f in DirAccess.get_files_at(d): p.add_file(d + f, d + f)
	print("Luftbilder ", error_string(p.flush())); quit()
