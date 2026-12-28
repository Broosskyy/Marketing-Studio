class_name Macht extends Node3D
# Goldmodus: Treffer laden die Kraftleiste, voll verwandelt sich der Affe. Dann doppelter Schaden, freies Fliegen und der Bassstrahl
const DAUER := 22.0
var s: Node; var kraft := 0.0; var an := false; var t := 0.0; var laedt := 0.0; var strahl := 0.0; var tick_t := 0.0; var aura: MeshInstance3D; var rohr: MeshInstance3D; var kern: MeshInstance3D; var ende: MeshInstance3D; var licht := OmniLight3D.new(); var klang := 0.0
func _init(spiel: Node) -> void:
	s = spiel; var c := CapsuleMesh.new(); c.radius = 0.95; c.height = 3.1; c.rings = 24; c.radial_segments = 40; aura = Bau.effekt(c, "aura", Color("#ffb010")); aura.visible = false; add_child(aura)
	var z := CylinderMesh.new(); z.top_radius = 1; z.bottom_radius = 1; z.height = 1; z.radial_segments = 24; z.rings = 1; z.cap_top = false; z.cap_bottom = false
	rohr = Bau.effekt(z, "kraft", Color("#ffb010")); kern = Bau.effekt(z, "kraft", Color("#fff0b0")); var k := SphereMesh.new(); k.radius = 1; k.height = 2; ende = Bau.effekt(k, "kraft", Color("#ff8010"))
	for m: MeshInstance3D in [rohr, kern, ende]: m.visible = false; add_child(m)
	licht.light_color = Color(1, 0.72, 0.2); licht.omni_range = 11; licht.light_energy = 0; add_child(licht)
func lade(n: float) -> void:
	if an or s.einsatz.an in ["online", "kaefig"]: return
	var v := kraft; kraft = minf(100, kraft + n); if v < 100 and kraft >= 100: s.ui.toast("Kraft voll: %s für den Goldmodus" % ("Gold" if s.ui.touch else "Taste " + s.ui.E.name_("gold"))); s.ton.fx("beat")
func geht() -> bool: return kraft >= 100 and not an and laedt <= 0 and not s.auto and not s.mit and not s.kaefig.an and s.einsatz.an != "online" and s.kampf.tot <= 0
func taste() -> void:
	if geht(): laedt = 1.15; s.ton.fx("laden"); s.me.emote = -1
	elif an: _aus()
func _an() -> void:
	an = true; t = DAUER * (1 + 0.1 * s.beute.talent.gold); kraft = 100; s.beben = 1; s.ton.fx("super"); s.ton.fx("donner", -4); s.kampf.leben = s.kampf.voll(); s.ui.gross_text("GOLDMODUS", "Doppelte Kraft · Springen in der Luft fliegt · Schlag halten: Bassstrahl"); _fell(1.0)
	s.kampf.knall(s._p3_abs() + Vector3(0, 1, 0), 9, 70, false, Color("#ffc030")); s.kampf.laden = 0
func _aus() -> void: an = false; kraft = 0; t = 0; strahl = 0; _fell(0.0); if s.schwebt and s.kampf.hand != "kraft": s.schwebt = false; s.gleit = s.me.y > 9
func _fell(g: float) -> void:
	if not is_instance_valid(s.affe): return
	for c: Node in s.affe.sk.get_children(): if c is MeshInstance3D: c.set_instance_shader_parameter("gold", g)
func schlaegt() -> bool: return an and s.kampf.hand in ["faust", "kraft"]
func tick(dt: float) -> void:
	var p: Vector3 = s._p3_abs(); var weg: bool = s.auto != null or s.mit or s.kampf.tot > 0; klang -= dt
	if laedt > 0:
		laedt -= dt; s.beben = maxf(s.beben, 0.5); if randf() < dt * 40: s.splitter.los(p, 1, 5, [Bau.GELB, Bau.WEISS])
		if weg: laedt = 0
		elif laedt <= 0: _an()
	if an:
		t -= dt; kraft = 100 * t / (DAUER * (1 + 0.1 * s.beute.talent.gold)); _fell(1.0)
		if t <= 0 or s.kampf.tot > 0 or s.kaefig.an: _aus()
	aura.visible = (an or laedt > 0) and not weg; aura.position = p + Vector3(0, 1.0, 0); aura.scale = Vector3.ONE * (1.0 if an else 0.6 + 0.8 * (1.15 - laedt)); if s.schwebt: aura.rotation = s.aura.rotation; aura.rotation_order = EULER_ORDER_YXZ
	else: aura.rotation = Vector3.ZERO
	licht.position = p + Vector3(0, 1.6, 0); licht.light_energy = (2.2 + 1.5 * pow(1 - fposmod(s.beat, 1), 2)) if aura.visible else 0.0
	_strahl(dt, p, weg)
func _strahl(dt: float, p: Vector3, weg: bool) -> void:
	var will: bool = schlaegt() and s.kampf.gedrueckt and not weg and s.spielt and not s.ui.menu; strahl = minf(1, strahl + dt * 3) if will else 0.0
	for m: MeshInstance3D in [rohr, kern, ende]: m.visible = strahl > 0.3
	if not will: return
	t -= dt * 1.6; s.beben = maxf(s.beben, 0.35); if klang <= 0: klang = 0.95; s.ton.fx("strahl", -3)
	if strahl <= 0.3: return
	var z: Array = s.kampf.ziel(); var o: Vector3 = s.kampf.lauf() + Vector3(0, 0.05, 0); var vor: float = (z[0] as Vector3).distance_to(p + Vector3(0, 1.2, 0)); var h: Dictionary = s.kampf.strahl(z[0] + z[1] * vor * 0.95, z[1], 130); var e: Vector3 = h.p; var l := o.distance_to(e); var d := (e - o) / maxf(l, 0.01); var r := (0.34 + 0.07 * sin(s.beat * TAU * 2)) * strahl
	var y := d; var x := (Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT).cross(d).normalized(); rohr.transform = Transform3D(Basis(x * r, y * l, x.cross(y) * -r), (o + e) / 2); kern.transform = Transform3D(Basis(x * r * 0.45, y * l, x.cross(y) * -r * 0.45), (o + e) / 2); ende.position = e; ende.scale = Vector3.ONE * r * 2.4
	s.me.a = s.blick.x; tick_t -= dt
	if tick_t <= 0:
		tick_t = 0.12; var n: float = 26.0 * s.kampf.staerke(); s.splitter.los(e, 5, 6, [Bau.GELB, Bau.WEISS, Color("#ff8010")])
		if h.get("art", "") in ["gegner", "auto", "teil"]: s.kampf._wirkung(h, n)
		for g in s.kampf.opfer().duplicate(): if g != h.get("g") and (s.kampf._pos(g) + Vector3(0, 1, 0)).distance_to(e) < 2.6: s.kampf.verletze(g, n * 0.6, s.kampf._pos(g) + Vector3(0, 1.2, 0))
