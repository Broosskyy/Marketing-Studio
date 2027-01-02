extends "res://tests/spieltest14.gd"
# Fuenfzehnter Teil: mitten im Gedraenge. Braucht einen Server mit vielen Leuten: PORT=8092 node tests/online-last.mjs 1000 80 eng, dann probe=test15 server=ws://127.0.0.1:8092
func echt(sek: float) -> void: var ende := Time.get_ticks_msec() + int(sek * 1000); while Time.get_ticks_msec() < ende: await get_tree().process_frame
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; s.ui.los(); var z: Netz = s.netz; s.hin(-150, 60, 0); z.rein(); await echt(6.0); ok("in der Welt", z.online() and z.raum == "", z.welt)
	var da := 0; var voll := 0; for g: Dictionary in z.andere.values(): da += int(g.da); voll += int(g.o != null)
	ok("die Naechsten sind da", da >= 60 and da <= 90, da); ok("davon nur ein Teil als volle Figur", voll >= 15 and voll <= 24, voll); var m := 0; for o: MultiMeshInstance3D in z.schar: m += o.multimesh.visible_instance_count
	ok("der Rest als einfache Gestalten", m / 2 + voll >= da - 6 and z.schar.size() == Einwohner.FORMEN.size() * 2, [m / 2, voll, da]); ok("Zahl aller Spieler bekannt", z.welt >= 900 and z.dichte.size() >= 3, z.welt); ok("steht in der Anzeige", z.zeile().contains(str(z.welt) + " online"), z.zeile())
	var us := 0; var n0 := 0; var gr := 0.0; var vor := {}; var ende := Time.get_ticks_msec() + 5000; var t0 := Time.get_ticks_usec()
	while Time.get_ticks_msec() < ende:
		await get_tree().process_frame; var dt := (Time.get_ticks_usec() - t0) / 1e6; t0 = Time.get_ticks_usec(); z.tick(dt); us += Time.get_ticks_usec() - t0; n0 += 1
		for g: Dictionary in z.andere.values():
			var v := Vector2(g.x, g.z); if vor.has(g.id) and not g.frisch: gr = maxf(gr, v.distance_to(vor[g.id]) - 14.0 * dt)
			vor[g.id] = v
	ok("wenig Rechenzeit fuer alle Mitspieler", us / float(n0) < 3000, "%.2f ms je Bild" % (us / 1000.0 / n0)); ok("alle gleiten", gr < 1.5, "%.2f m" % gr)
	z.raus(); await echt(0.3); ok("raeumt auf", z.andere.is_empty() and z.schar.is_empty()); print("ERGEBNIS Teil 15: ", n - schlecht, " von ", n); get_tree().quit(1 if schlecht else 0)
