extends Node3D
# Affenkaefig Mendig: offene Welt. Laedt die Stadt in Schritten und steuert Figur, Autos, Verkehr und Kamera.
const TANZ := 12
var stufe := 1
var probe := {}
var stadt := Stadt.new(); var himmel: Himmel; var fest: Festival; var ui: Oberflaeche; var ton := Ton.new(); var cam := Camera3D.new(); var affe: Affe; var kopf := SpotLight3D.new(); var saeule: MeshInstance3D; var splitter := Splitter.new()
var bereit := false; var spielt := false
var me := {x = 0.0, y = 0.0, z = 0.0, vx = 0.0, vy = 0.0, vz = 0.0, a = 0.0, ph = 0.0, emote = -1}
var auto: Auto; var autos: Array[Auto] = []; var verkehr: Array[Auto] = []; var polizei: Array[Auto] = []; var leute: Array[Dictionary] = []; var einwohner: Einwohner; var spots := {}
var blick := Vector2(0, 0.28); var ruhe := 9.0; var alarm := 0.0; var gefasst := 0.0; var beat := 0.0; var nah: Auto; var takt := 0.0; var strasse := 0.0; var karteT := 0.0; var pfadT := 0.0; var stoss := 0.0; var beben := 0.0; var gleiten := 0.0
var ziel = null; var pfad := PackedVector2Array(); var auge := Vector3.INF; var kd := 6.0; var hoch := 0.0
var kampf: Kampf; var bau := Bauen.new(); var bahn: Bahn; var orte: Orte; var einsatz: Einsatz; var mit := false; var mit_wo: Node3D; var gleit := false; var xp := 0; var marken: Marken; var rennen: Rennen; var laden: Laden; var netz: Netz; var gassen: Gassen; var kaefig: Kaefig; var schwebt := false; var aura: MeshInstance3D; var keller: Keller; var aufgabe: Aufgabe; var schirm: Node3D; var stand_h := 0.0; var schulter := 0.0; var wetter: Wetter; var macht: Macht; var beute: Beute; var welt: Welt; var cyber: Cyber; var dienst: Dienst; var vulkan: Vulkan; var rucksack: Rucksack; var pult: Pult
var bananen := 0; var gesamt := 0; var fruechte: Array[Dictionary] = []; var stand := ConfigFile.new(); var look := "classic"; var fps := 60.0; var fpsT := 0.0; var skala := 1.0

func _ready() -> void:
	randomize(); var q := ""; if OS.has_feature("web"): for p: String in ["/tmp/welt.pck", "/tmp/leute.pck"]: if FileAccess.file_exists(p): ProjectSettings.load_resource_pack(p) # Pflanzen, Autos und Menschen kommen im Browser als eigene Pakete
	if OS.has_feature("web"): q = str(JavaScriptBridge.eval("location.search.slice(1)"))
	else: for s in OS.get_cmdline_user_args(): q += s + "&"
	for s in q.split("&", false): var p := s.split("="); probe[p[0]] = p[1] if p.size() > 1 else "1"
	if probe.has("bild") or probe.get("probe") in ["messung", "film", "ansicht"]: RenderingServer.render_loop_enabled = false # Pruefbild ohne Grafikkarte: nur die letzten Bilder zeichnen (braucht --fixed-fps)
	stand.load("user://stand.cfg"); look = stand.get_value("s", "look", "classic"); bananen = stand.get_value("s", "bananen", 0); xp = stand.get_value("s", "xp", 0)
	var handy := DisplayServer.is_touchscreen_available(); stufe = int(probe.get("q", stand.get_value("s", "stufe", 1 if handy else 2)))
	Himmel.ultra = stufe == 2 and int(probe.get("ultra", int(stand.get_value("s", "ultra", false)))) > 0; Affe.fein = Himmel.ultra; Einwohner.wenige = stufe == 0; if not OS.has_feature("web"): Form.waerme_vor(["haar"] + Einwohner.FORMEN)
	_schatten(); add_child(ton); ui = Oberflaeche.new(); ui.spiel = self; var ebene := CanvasLayer.new(); add_child(ebene); ebene.add_child(ui); bildwerte(); ui.lade(0.02, "Höhen von Mendig …")
	cam.fov = 58; cam.near = 0.25; cam.far = 9000; add_child(cam); await _pause(); Bau.load_all(); Bau.stoff("ding"); Geo.load_height(); ui.lade(0.25, "13.535 Häuser …"); await _pause(); Geo.load_houses(); ui.lade(0.45, "Straßennetz …"); await _pause(); Geo.load_roads(); ui.lade(0.6, "145.804 Bäume …"); await _pause()
	RenderingServer.global_shader_parameter_set("tiefe", float(probe.get("tiefe", 1.0 if stufe == 2 else 0.0)))
	himmel = Himmel.new(stufe); add_child(himmel); stadt.stufe = stufe; stadt.lampen_mat = Bau.stoff("ding"); add_child(stadt); stadt.setup(Bau.D); stadt.gebaut.connect(func(k: Vector2i, s: Array) -> void: var l: Array[Dictionary] = []; for e: Array in s: l.append({x = e[0], z = e[1], a = e[2], r = e[3], c = null, weg = false}); spots[k] = l); stadt.weg_damit.connect(func(k: Vector2i) -> void: spots.erase(k))
	fest = Festival.new(stufe); add_child(fest); for i in 4: var b := Bau.strahl(Bau.ROT if i % 2 else Bau.GELB); b.scale = Vector3(5, 9, 5); b.position = Vector3(-30 + i * 20, 0, -34); add_child(b); fest.fern.append(b)
	fest.laut = func(n: String, p: Vector3, db: float) -> void: ton.fern_fx(n, cam.position.distance_to(p), db)
	fest.bunt = func(p: Vector3) -> void:
		for k in 3: splitter.los(p + Vector3(k * 7 - 7, 0, 0), 26, 9, [Bau.GELB, Bau.ROT, Bau.WEISS, Color("#40c0ff"), Color("#ff60c0")])
		ton.fern_fx("konfetti", cam.position.distance_to(p), -2.0); ton.fern_fx("jubel", cam.position.distance_to(p), -6.0)
	add_child(splitter); add_child(bau); bahn = Bahn.new(); add_child(bahn); orte = Orte.new(); add_child(orte); add_child(Hallen.new()); beute = Beute.new(self); add_child(beute); macht = Macht.new(self); add_child(macht); kampf = Kampf.new(self); add_child(kampf); cyber = Cyber.new(self); add_child(cyber); einsatz = Einsatz.new(self); add_child(einsatz); keller = Keller.new(self); add_child(keller); schirm = Flieger.gleiter(); schirm.visible = false; add_child(schirm); kopf.light_color = Color(1, 0.9, 0.75); kopf.spot_range = 60; kopf.spot_angle = 34; kopf.light_energy = 0; add_child(kopf); saeule = Bau.effekt(Bau.rohr(1.6, 1.6, 90), "saeule"); (saeule.mesh as ArrayMesh).custom_aabb = AABB(Vector3(-2, 0, -2), Vector3(4, 90, 4)); saeule.visible = false; add_child(saeule); _figur(); _schilder()
	ui.lade(0.75, "Rathaus und Umgebung …"); await _pause(); start(); while stadt.update(_p3(), 2) > 0: ui.lade(minf(0.98, ui.stand + 0.02), "Mendig entsteht …"); await _pause()
	aufgabe = Aufgabe.new(self); add_child(aufgabe); kaefig = Kaefig.new(self); add_child(kaefig); marken = Marken.new(stufe); add_child(marken); rennen = Rennen.new(self); add_child(rennen); laden = Laden.new(self); add_child(laden); gassen = Gassen.new(self); add_child(gassen); einwohner = Einwohner.new(self); add_child(einwohner); welt = Welt.new(self); add_child(welt); kampf.leben = kampf.voll(); dienst = Dienst.new(self); add_child(dienst); wetter = Wetter.new(self); add_child(wetter); netz = Netz.new(self); add_child(netz); vulkan = Vulkan.new(self); add_child(vulkan); rucksack = Rucksack.new(self); add_child(rucksack); pult = Pult.new(self); add_child(pult); bau.netz = netz; var am := CapsuleMesh.new(); am.radius = 0.85; am.height = 2.6; am.rings = 24; am.radial_segments = 40; aura = Bau.effekt(am, "aura", Color("#40c8ff")); aura.visible = false; add_child(aura); bereit = true; ui.menue(); if OS.has_feature("web"): JavaScriptBridge.eval("window.gameReady&&gameReady()"); _luftbilder()
	else:
		_luft_da("res://../luft.pck")
		if stufe == 2 and FileAccess.file_exists("res://data/g/stoff_farbe.bin"): Bau.foto("res://data/h/" if Himmel.stark() and FileAccess.file_exists("res://data/h/stoff_hoehe.bin") else "res://data/g/"); stadt.feiner() # in der Handy-App nicht dabei
	if probe.has("probe"): _probe()
func _pause() -> void: await get_tree().process_frame; await get_tree().process_frame
func _schatten() -> void:
	RenderingServer.directional_shadow_atlas_set_size([1024, 2048, 4096][stufe] * int(Himmel.mal(2)), true); var v := get_viewport(); v.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][stufe]; v.positional_shadow_atlas_size = 0; v.scaling_3d_scale = [0.7, 0.85, 1.0][stufe]; skala = v.scaling_3d_scale; v.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if stufe == 2 and Himmel.stark() else Viewport.SCREEN_SPACE_AA_DISABLED
const AUFL := {0.0: "Automatisch", 720.0: "HD", 1080.0: "Full HD", 1440.0: "WQHD", 2160.0: "4K", 4320.0: "8K"}
const RATEN := {30.0: "30", 60.0: "60", 120.0: "120", 240.0: "240", 0.0: "Offen"}
func bildwerte() -> void: # Aufloesung und Bildrate aus dem Menue
	var v := get_viewport(); var rate := int(ui.E.w.rate); Engine.max_fps = rate; var schirm := DisplayServer.screen_get_refresh_rate()
	if not OS.has_feature("web") and DisplayServer.get_name() != "headless": DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED if rate == 0 or schirm > 0 and rate > schirm + 1 else DisplayServer.VSYNC_ENABLED)
	skala = fest_skala() if ui.E.w.aufl > 0 else [0.7, 0.85, 1.0][stufe]; v.scaling_3d_scale = skala; v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if skala < 1 and Himmel.stark() else Viewport.SCALING_3D_MODE_BILINEAR
func fest_skala() -> float: var g := get_window().size; return clampf(ui.E.w.aufl / maxf(1, mini(g.x, g.y)), 0.25, 2.0) # ueber 1 wird feiner gerechnet als der Schirm zeigt
func _luftbilder() -> void: # Weitere Pakete holt die Webseite nach dem Start selbst, damit das Spiel schnell losgeht
	if await _paket("luft"): _luft_da("/tmp/luft.pck"); print("Luftbilder geladen")
	if stufe == 2 and await _paket("foto") and ProjectSettings.load_resource_pack("/tmp/foto.pck"): Bau.foto("res://data/g/"); stadt.feiner(); Form.lade("affe").nah = false; _figur(); print("Feine Texturen geladen")
func stufe_xp() -> int: return int(sqrt(xp / 60.0)) + 1
func erfahrung(n: int) -> void:
	var a := stufe_xp(); xp += n; if stufe_xp() > a: ui.gross_text("LEVEL %d" % stufe_xp(), "Mehr Kraft, mehr Schutz und ein Talentpunkt"); ton.fx("super"); kampf.leben = kampf.voll()
func _paket(n: String) -> bool:
	JavaScriptBridge.eval("window.ladePaket&&ladePaket('%s')" % n)
	while true:
		await get_tree().create_timer(0.5).timeout; var r := str(JavaScriptBridge.eval("window.paket['%s']||''" % n))
		if r == "da": return true
		if r == "fehlt": push_warning("Paket fehlt: " + n); return false
	return false
func _luft_da(f: String) -> void: if not OS.has_feature("web") or ProjectSettings.load_resource_pack(f): stadt.nachgeladen()
func sichern() -> void: stand.set_value("s", "look", look); stand.set_value("s", "bananen", bananen); stand.set_value("s", "stufe", stufe); stand.set_value("s", "xp", xp); stand.set_value("s", "aufgabe", aufgabe.stand); stand.set_value("s", "laeuft", aufgabe.laeuft); var hat: Dictionary = kampf.hat.duplicate(); hat.merge(einsatz.merk if einsatz.an in ["royale", "online"] else {}); stand.set_value("s", "waffen", hat.keys()); var p: Vector2 = _p() if Geo.tief == null else Geo.tief.vor_tuer(); stand.set_value("s", "ort", [p.x, p.y]); beute.merke(); welt.merke(); stand.save("user://stand.cfg")
func _figur() -> void:
	if rucksack and rucksack.modell.get_parent(): rucksack.modell.get_parent().remove_child(rucksack.modell)
	if kampf: kampf.modell = null
	if affe:
		affe.queue_free()
	affe = Affe.new(look, true); affe.scale = Vector3.ONE * 0.82; add_child(affe)
func neuer_look(id: String) -> void: look = id; _figur(); sichern(); netz.neuer_look()
func _schilder() -> void:
	var eisen := StandardMaterial3D.new(); eisen.albedo_color = Color(0.35, 0.37, 0.4); eisen.metallic = 0.6; eisen.roughness = 0.4
	for w: String in stand.get_value("s", "waffen", []): kampf.hat[w] = true
	for id: String in ["rathaus", "dome", "brau", "keller", "wand", "cyriakus", "abtei"]:
		var o := Geo.ort(id); var q := Geo.P[Geo.near(o.x, o.y, true)]; var a := atan2(o.x - q.x, o.y - q.y); var p := Geo.push(q.x + sin(a) * 6.5, q.y + cos(a) * 6.5, 1.2); var g := Node3D.new(); var s := Bau.schild(Geo.ORTE[id][0], 3.6, Color("#5c0c12") if id != "brau" else Color("#20262e")); s.position.y = 2.7; g.add_child(s)
		for x: float in [-1.6, 1.6]: var c := CylinderMesh.new(); c.top_radius = 0.05; c.bottom_radius = 0.05; c.height = 3.2; var m := MeshInstance3D.new(); m.mesh = c; m.position = Vector3(x, 1.6, -0.08); m.material_override = eisen; g.add_child(m)
		g.position = Vector3(p.x, Geo.ground(p.x, p.y), p.y); g.rotation.y = a + PI; add_child(g)
func start() -> void:
	var q := Geo.near(-2187, -1012, true); var p := Geo.P[q]; var d := Geo.dir_of(q); var o = stand.get_value("s", "ort", 0)
	if o is Array and not probe.has("probe"): hin(o[0], o[1])
	else: hin(p.x + 3, p.y, d); neu("kombi", p.x + sin(d) * 9, p.y + cos(d) * 9, d)
	neu("plane", -300, -146, 1.826); neu("jet", -330, -138, 1.826); neu("heli", -285, 63, 0.6); neu("heli", 92, 96, -2.2); neu("sport", 14, 74, 1.5); neu("van", -14, 74, -1.5); neu("mech", -462, -84, -1.5); neu("mech", 34, 92, PI); neu("monster", 60, 196, 0.4); neu("monster", -2130, -1003, 1.2); neu("motorrad", -352, -250, 0.3); neu("motorrad", -1436, -668, 1.0); neu("motorrad", 8, 84, 1.0)
	if not (o is Array): neu("motorrad", p.x + 3 + sin(d) * 4, p.y + cos(d) * 4, d + 0.4)
func neu(t: String, x: float, z: float, a: float) -> Auto: var c := Auto.new(t); c.place(x, z, a); c.keep = true; add_child(c); autos.append(c); return c
func hin(x: float, z: float, a := 0.0) -> void:
	auto = null; mit = false; schwebt = false; me.merge({x = x, y = 0.0, z = z, vx = 0.0, vz = 0.0, vy = 0.0, a = a}, true); blick.x = a; auge = Vector3.INF; _raus(0.6); if Geo.solid(me.x, me.z, 1) or Geo.water(me.x, me.z): var n := Geo.P[Geo.near(x, z, true)]; me.x = n.x; me.z = n.y
func reise(id: String) -> void:
	_reise(id); var a := blick.x; auge = Vector3(me.x, Geo.alt(me.x, me.z, me.y) + 1.7, me.z); var frei := _sicht(0.28, 6.5)
	for d: float in [0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.6, -1.6]: # steht hinter der Figur eine Wand, etwas drehen, damit die Kamera Platz hat
		if frei >= 5.0: break
		blick.x = a + d; var f := _sicht(0.28, 6.5); if f > frei + 0.5: frei = f; me.a = a + d
	blick.x = me.a; auge = Vector3.INF
func _reise(id: String) -> void:
	if Geo.tief: Geo.tief.hinauf()
	if pult.an: einsatz.ende(false, "Set abgebrochen")
	if laden.tueren.has(id): var t: Dictionary = laden.tueren[id]; var v: Vector2 = t.p + t.n * 5.0; hin(v.x, v.y, t.w + PI); stadt.update(_p3(), 4); setz_ziel(null); return
	if Welt.BOSSE.has(id): var b: Vector2 = Welt.BOSSE[id].ort; hin(b.x, b.y - 48, 0.0); stadt.update(_p3(), 4); setz_ziel(null); return
	if Welt.SCHREINE.has(id): var b: Vector2 = Welt.SCHREINE[id].ort; hin(b.x, b.y + 10, PI); stadt.update(_p3(), 4); setz_ziel(null); return
	if Einsatz.ORTE.has(id): var e: Vector2 = Einsatz.ORTE[id].ort; hin(e.x, e.y + 3, PI); stadt.update(_p3(), 4); setz_ziel(null); return
	var o := Geo.ort(id)
	if id == "fest":
		hin(0, 70, PI)
	else: var q := Geo.near(o.x, o.y, true); var p := Geo.P[q]; hin(p.x, p.y, atan2(o.x - p.x, o.y - p.y))
	stadt.update(_p3(), 4); setz_ziel(null)
func _p() -> Vector2: return auto.pos() if auto else Vector2(me.x, me.z)
func _p3() -> Vector3: return Vector3(auto.x, auto.y, auto.z) if auto else Vector3(me.x, me.y, me.z)
func stosse(x: float, z: float, r: float, y := 0.0) -> Vector3:
	var p := Geo.push(x, z, r, y)
	if y < 12 and absf(x) < 80 and absf(z) < 80:
		for s: Array in Festival.FEST: var d := Vector2(p.x - s[0], p.y - s[1]); var l := maxf(d.length(), 0.01); if l < s[2] + r: Geo.n = d / l; p = Vector3(s[0] + Geo.n.x * (s[2] + r), s[1] + Geo.n.y * (s[2] + r), maxf(p.z, s[2] + r - l))
	if y < 5: p = orte.stosse(p, r)
	if rennen: p = rennen.stosse(p, r, y)
	if gassen and Geo.tief == null: p = gassen.bus.stosse(p, r, y)
	if bau.teile.size(): p = bau.stosse(p, r, Geo.ground(p.x, p.y) + y)
	return p
func _raus(r: float) -> void:
	for i in 4: var p := stosse(me.x, me.z, r, me.y); me.x = p.x; me.z = p.y; if p.z < 0.02: break
func alle() -> Array[Auto]: var l: Array[Auto] = []; l.append_array(autos); l.append_array(verkehr); l.append_array(polizei); return l
func melde(v: float) -> void: var w := ceili(alarm); alarm = minf(3, alarm + v); if ceili(alarm) > w: ui.toast("Security-Alarm Stufe %d" % ceili(alarm)); ton.fx("tick")
func krach(x: float, z: float, s: float) -> void: splitter.los(Vector3(x, Geo.ground(x, z) + 0.6, z), mini(26, 6 + int(s)), 3 + s * 0.2, [Color("#8b9097"), Color("#1d1a20"), Bau.GELB]); ton.fx("smash"); beben = minf(1, beben + s * 0.03); if OS.has_feature("web"): Input.vibrate_handheld(30)
func unter(an: bool) -> void: # Welt oben aus- oder einblenden, solange man drinnen ist
	for n: Node3D in [stadt, fest, bahn, orte]: n.visible = not an
	saeule.visible = not an and ziel != null
	for l: Array in [autos, verkehr, polizei]: for c: Auto in l: c.visible = not an
	gassen.visible = not an
	einwohner.visible = not an
func setz_ziel(p) -> void: ziel = p; pfad = PackedVector2Array(); pfadT = 0; saeule.visible = p != null; if p != null: saeule.position = Vector3(p.x, Geo.ground(p.x, p.y), p.y)
func an_bahn() -> bool: var q := bahn.lokal(_p()); return absf(q.x) < 4.6 and absf(bahn.v) < 3
func tat() -> String: # was die Taste zum Einsteigen gerade tut
	if kaefig.an: return "Spezial" if kaefig.K[0].kraft >= 100 else "Wurf" if absf(kaefig.K[0].x - kaefig.K[1].x) < 2.2 else ""
	if auto: return "Abspringen" if auto.y > 2 else "Aussteigen"
	if aufgabe.nahe or aufgabe.dialog.size(): return "Weiter" if aufgabe.dialog.size() else "Reden"
	if keller.tat(): return keller.tat()
	if laden.tat(): return laden.tat()
	if gassen.tat(): return gassen.tat()
	if welt.tat(): return welt.tat()
	if pult.tat(): return pult.tat()
	if mit: return "Abspringen"
	if einsatz.nahe: return "Start"
	if gassen.bus.naechst.size(): return "Mitfahren"
	if nah: return "Einsteigen"
	return "Mitfahren" if an_bahn() or gassen.bus.naechst.size() else ""
func _mitfahren() -> void: # oben auf dem Zugdach
	var im_bus := mit_wo is Node3D and mit_wo != bahn; var d := gassen.bus.sitz(mit_wo) if im_bus else bahn.dach(); me.x = d.x; me.z = d.z; me.y = d.y - Geo.ground(d.x, d.z); me.vx = 0.0; me.vz = 0.0; me.vy = 0.0; me.a = mit_wo.rotation.y if im_bus else bahn.wagen[1].rotation.y + (0.0 if bahn.richtung > 0 else PI)
	if me.emote >= 0: affe.dance(beat, me.emote)
	else: affe.run(0, 0)
	kampf.halte(); affe.visible = true; affe.position = d; affe.rotation = Vector3(0, me.a, 0)
func _p3_abs() -> Vector3: return Vector3(auto.x, auto.gy, auto.z) if auto else Vector3(me.x, Geo.ground(me.x, me.z) + me.y, me.z)
func gestorben() -> void: ui.gross_text("GEBONKT", "Gleich geht es weiter"); splitter.los(_p3_abs() + Vector3(0, 1, 0), 40, 7, [Bau.GELB, Bau.ROT, Bau.WEISS]); affe.visible = false; ton.fx("hurt")
func neustart() -> void:
	if Geo.tief: Geo.tief.hinauf(); return
	mit = false; if einsatz.an: einsatz.ende(false, "Du wurdest gebonkt")
	kampf.raeume(); var q := Geo.P[Geo.near(me.x + 40, me.z + 40, true)]; hin(q.x, q.y, blick.x); _ruhe(); alarm = 0
func benutzen() -> void:
	if kaefig.an: kaefig.taste("spezial"); return
	if aufgabe.dialog.size(): aufgabe.klick(); return
	if not auto and aufgabe.nahe: aufgabe.reden(aufgabe.nahe); return
	if not auto and keller.tat(): keller.benutze(); return
	if not auto and laden.tat(): laden.benutze(); return
	if not auto and gassen.tat(): gassen.benutze(); return
	if not auto and welt.tat(): welt.benutze(); return
	if not auto and pult.tat(): pult.benutze(); return
	if mit and mit_wo != bahn: mit = false; var ab := gassen.bus.absteigen(mit_wo); me.x = ab.x; me.z = ab.y; me.y = 1.2; return
	if mit: mit = false; var w := bahn.wagen[1].rotation.y; me.x += cos(w) * 2.6; me.z -= sin(w) * 2.6; me.y = 3.0; return
	if not auto and einsatz.nahe: einsatz.starte(einsatz.nahe); return
	if not auto and gassen.bus.naechst.size(): mit = true; mit_wo = gassen.bus.naechst.o; ui.toast("Shuttle: %s oder Springen zum Aussteigen" % ui.E.name_("nutzen") if not ui.touch else "Shuttle: Springen zum Aussteigen"); return
	if not auto and not nah and an_bahn(): mit = true; mit_wo = bahn; ui.toast("Affenkäfig Express, Abfahrt!"); return
	if auto: _aussteigen()
	elif nah: _einsteigen(nah)
func _einsteigen(c: Auto) -> void:
	auto = c; c.k = 0; c.keep = true; if c.spot: c.spot.weg = true
	me.emote = -1; ui.toast(c.t.n + (" · Gas geben, dann hochziehen" if c.fly else ""))
	if c.art == "mech": blick.x = c.a; ton.fx("laden", -2, 0.7)
	if polizei.has(c): polizei.erase(c); autos.append(c); melde(1)
	if verkehr.has(c): verkehr.erase(c); autos.append(c); melde(0.5)
func _aussteigen() -> void:
	kampf.druck(false); kampf.neu_gedrueckt = false
	var c := auto; auto = null; var s: float = c.t.w / 2 + 0.9; me.x = c.x + cos(c.a) * s; me.z = c.z - sin(c.a) * s; me.y = c.y; me.vy = 0; me.vx = 0; me.vz = 0; me.a = c.a; c.on = false; if c.y < 1: _raus(0.6)
	else: c.v *= 0.5; c.fall = true
func springen() -> void:
	if kaefig.an: kaefig.taste("sprung"); return
	if schwebt: schwebt = false; gleit = me.y > stand_h + 9; return
	if (kampf.hand == "kraft" or macht.an) and not auto and not mit and Geo.tief == null and me.y > stand_h + 0.5: schwebt = true; gleit = false; me.vy = 4.0; me.emote = -1; ton.fx("super"); ui.toast("Kraftflug: Blick lenkt, Springen beendet"); return
	if mit:
		benutzen()
	elif not auto and me.y > stand_h + 2.5: gleit = not gleit; ton.fx("jump")
	elif not auto and me.y < stand_h + 0.05: me.vy = 12.5 if macht.an else 8.6; me.y = stand_h + 0.06; me.emote = -1; ton.fx("jump")
func feuer() -> void:
	if kaefig.an: kaefig.taste("schlag"); return
	if auto:
		if mech(): pass
		elif auto.fly and auto.y > 1: kampf.abwurf()
		else: ton.fx("horn")
	elif macht.schlaegt(): pass
	elif kampf.hand == "faust": me.emote = (me.emote + 1) % TANZ; ui.plus(Affe.NAMEN[me.emote])
	else: kampf.neu_gedrueckt = true
func drehen(d: Vector2) -> void: blick.x -= d.x * 0.0058; blick.y = clampf(blick.y + d.y * 0.004, -0.62 if kampf and (kampf.bewaffnet() or mech()) else -0.15, 1.1); ruhe = 0

var dt_glatt := 0.0166
func _process(dt: float) -> void:
	if not bereit: return
	dt = minf(dt, 0.05); dt_glatt += (dt - dt_glatt) * 0.18; beat = ton.schlag(dt); dt = dt_glatt # schwankende Bilddauer glaetten, sonst zittert jede Bewegung
	RenderingServer.global_shader_parameter_set("beat", fposmod(beat, 4096)); var inp := ui.eingabe() if spielt else Vector2.ZERO; ruhe += dt; stoss -= dt
	if probe.has("gas"): inp.y = -1
	if Geo.tief == null: bahn.tick(dt); orte.tick(_p(), beat, dt)
	aura.visible = schwebt and not macht.an and not auto and not mit and Geo.tief == null
	schirm.visible = gleit and not auto and not mit; if auto: gleit = false
	if kaefig.an or pult.an: pass
	elif auto: _fahren(dt, inp)
	elif mit: _mitfahren()
	else: _laufen(dt, inp if kampf.tot <= 0 else Vector2.ZERO)
	if Geo.tief == null: rennen.tick(dt)
	kaefig.tick(dt); kampf.tick(dt); macht.tick(dt); welt.tick(dt); beute.tick(dt); cyber.tick(dt); dienst.tick(dt); rucksack.tick(dt); einsatz.tick(dt); aufgabe.tick(dt); keller.tick(dt); if ui.gross == null: laden.tick(dt)
	gassen.tick(dt); netz.tick(dt); pult.tick(dt)
	var p := _p3(); stadt.update(p, 1); stadt.nacht = himmel.nacht; stadt.gras.visible = stufe > 0 and p.y < 25; stadt.gras_mitte(Vector2(p.x, p.z), Vector2(sin(blick.x), cos(blick.x))); var fern := Vector2(p.x, p.z).length(); fest.visible = fern < 900 and Geo.tief == null; fest.spieler = p; fest.tick(beat, himmel.nacht, fern < 500); splitter.tick(dt)
	rennen.visible = Geo.tief == null; marken.visible = rennen.visible; if marken.visible: marken.tick(beat * 60 / 132.0, dt, himmel.nacht)
	if Geo.tief == null: _leben(dt, Vector2(p.x, p.z), p.y); _wracks(dt); _fruechte(dt, Vector2(p.x, p.z))
	ton.ort(fern, auto, p.distance_to(Hangar.stelle(0, 0, 0)) if Geo.tief == null else 999.0)
	nah = null
	if not auto and not mit and Geo.tief == null: var bd := 3.6; for c in alle(): var d := c.pos().distance_to(_p()); if d < bd and c.k <= 0: bd = d; nah = c
	if ziel != null:
		var d := (ziel as Vector2).distance_to(_p()); saeule.set_instance_shader_parameter("k", clampf((d - 9) / 25, 0, 1)); pfadT -= dt; if d < 12: setz_ziel(null); ui.toast("Ziel erreicht"); ton.fx("beat")
		elif pfadT <= 0: pfadT = 1.6; pfad = Geo.route(_p(), ziel) if d > 60 and p.y < 5 else PackedVector2Array()
	strasse -= dt; if strasse <= 0: strasse = 1; var s := Geo.street(p.x, p.z); ui.strasse(Geo.tief.titel() if Geo.tief else s if s else "Festivalgelände" if fern < 170 else "")
	karteT -= dt; if karteT <= 0: karteT = 0.05; ui.mini.queue_redraw()
	ui.zeige()
	ui.pad_blick(dt)
	if kaefig.an: kaefig.kamera(dt); beben = maxf(0, beben - dt * 1.8)
	elif pult.an: pult.kamera(dt)
	else: _kamera(dt)
	wetter.tick(dt); vulkan.tick(dt); himmel.setze(dt, cam.position); _leistung(dt)
	if stufe and probe.is_empty(): takt += dt; if takt > 20: takt = 0; sichern()
var sperre := 0.0
func _leistung(dt: float) -> void: # Aufloesung faellt, wenn das Geraet nicht mitkommt
	fps += (1 / maxf(dt, 0.001) - fps) * 0.03; fpsT += dt
	if fpsT < 3 or probe.has("probe"): return
	if ui.E.w.aufl > 0: fpsT = 0; var q := fest_skala(); if absf(q - skala) > 0.01: bildwerte() # feste Wahl: wird nie heruntergeregelt
	if ui.E.w.aufl > 0: return
	var ziel_fps: float = ui.E.w.rate if ui.E.w.rate > 0 else 60.0; fpsT = 0; sperre -= 3; var hi: float = [0.7, 0.85, 1.0][stufe]; var n := skala
	if fps < ziel_fps * 0.55: n = maxf(0.5, skala - 0.1); sperre = 45.0 # danach lange nicht mehr hochdrehen, sonst pendelt das Bild
	elif fps > ziel_fps * 0.93 and sperre <= 0: n = minf(hi, skala + 0.05); sperre = 12.0
	if absf(n - skala) > 0.01: skala = n; get_viewport().scaling_3d_scale = n
func mech() -> bool: return auto != null and auto.art == "mech"
var salve := 0; var rohr_ := 1.0; var tritt := 1.0
func _mech(dt: float, i: Vector2) -> void: # laufen, Duesen, Raketen, alles zertreten
	var c := auto; var w := c.stapfe(dt, i, blick.x, ui.hoch_an(), stosse); me.x = c.x; me.y = c.y; me.z = c.z; me.a = c.a; kampf.sperre = maxf(kampf.sperre, 0)
	if c.treib > 0 and ui.hoch_an(): beben = maxf(beben, 0.12)
	if w > 9: kampf.knall(Vector3(c.x, c.gy + 0.5, c.z), 6.0 + w * 0.22, 60 + w * 5, false, Color("#ffb030")); beben = 1.0; ton.fx("smash", 3, 0.6)
	elif absf(c.v) > 2 and c.y < 0.1 and signf(cos(c.ph)) != tritt: tritt = signf(cos(c.ph)); ton.fx("boeller", -16, 1.3); beben = maxf(beben, 0.16)
	for o in alle(): # was unter die Fuesse kommt, wird flach
		if o == c or o.platt < 1 or c.y > 1 or o.fly or o.art == "mech" or o.pos().distance_to(c.pos()) > 2.9: continue
		_platt(o); melde(0.3)
	for p: Dictionary in leute: if p.fly <= 0 and c.y < 1 and Vector2(p.x - c.x, p.z - c.z).length() < 2.2: p.fly = 2.4; p.vy = 8.0; p.fx = (p.x - c.x) * 4; p.fz = (p.z - c.z) * 4; melde(0.3)
	for g in kampf.gegner.duplicate(): if g.get("gr", 1.0) < 2 and c.y < 1 and Vector2(g.x - c.x, g.z - c.z).length() < 2.4: kampf.verletze(g, 70, kampf._pos(g) + Vector3(0, 1, 0))
	if (kampf.gedrueckt or kampf.neu_gedrueckt) and kampf.sperre <= 0 and kampf.tot <= 0:
		salve += 1; rohr_ = -rohr_; kampf.sperre = 0.17 if salve % 12 else 1.3; var z := kampf.ziel(); var h := kampf.strahl(z[0] + z[1] * 17.0, z[1], 320); var o: Vector3 = c.kol.arm[0 if rohr_ < 0 else 1].global_transform * Vector3(rohr_ * 0.35, 1.3, 0.8); kampf.wirf("rakete", o, ((h.p as Vector3) - o).normalized() * 85, 68 * (1 + 0.05 * (stufe_xp() - 1))); beben = maxf(beben, 0.2); if salve % 12 == 0: ton.fx("laden", -8, 1.6)
	kampf.neu_gedrueckt = false; affe.visible = kampf.tot <= 0; c.fahrer(affe); kopf.light_energy = 6 * minf(1, himmel.nacht); var f := Vector3(sin(c.a), 0, cos(c.a)); kopf.position = Vector3(c.x, c.gy + 5, c.z) + f * 2; kopf.look_at(kopf.position + f * 14 - Vector3(0, 5, 0))
	if c.y < 0.3 and Geo.water(c.x, c.z): c.vy = 14.0; c.y = 0.4; c.treib = 1.0
func _platt(o: Auto) -> void: o.platt = 0.42; o.k = maxf(o.k, 1.6); o.ks = randf_range(-1, 1); o.sync(0); krach(o.x, o.z, 16)
func _fahren(dt: float, i: Vector2) -> void:
	if mech(): _mech(dt, i); return
	var f0: Vector3 = ui.fahren(); if probe.has("gas"): f0.y = 1
	if rennen.selbst: f0 = rennen.pilot()
	if not rennen.gas(): f0 = Vector3.ZERO
	var c := auto; var hit := c.drive(f0.y, f0.x, ui.bremse, f0.z, dt, stosse); if hit > 7 and stoss <= 0: stoss = 0.3; krach(c.x, c.z, hit); if hit > 15 and not rennen.darf(c.pos()): melde(0.15)
	for o in alle():
		if o == c or c.y > 2: continue
		var d := o.pos() - c.pos(); var l := d.length(); var R: float = (c.t.len + o.t.len) * 0.3
		if l < R and l > 0.01:
			var n := d / l; var ov := Vector2(o.kx, o.kz) if o.k > 0 else Vector2(o.vx, o.vz); var v := maxf(0, (Vector2(c.vx, c.vz) - ov).dot(n)); o.x += n.x * (R - l); o.z += n.y * (R - l)
			if v > 3 and c.art == "monster" and o.platt >= 1 and not o.fly and o.art != "monster" and o.art != "mech": _platt(o); o.kx = c.vx * 0.2; o.kz = c.vz * 0.2; c.hoppv = 4.5; beben = maxf(beben, 0.6); melde(0.2)
			elif v > 2 and not (c.art == "monster" and o.platt < 1):
				o.k = 2.6; o.kx = n.x * v * 0.95 + c.vx * 0.15; o.kz = n.y * v * 0.95 + c.vz * 0.15; o.ks = randf_range(-4, 4); c.vx -= n.x * v * 0.45; c.vz -= n.y * v * 0.45; c.v = c.vx * sin(c.a) + c.vz * cos(c.a)
				if v > 5 and stoss <= 0: stoss = 0.3; krach(c.x + n.x * 2, c.z + n.y * 2, v); if verkehr.has(o) or polizei.has(o): melde(0.3)
	if c.y < 0.3 and Geo.water(c.x, c.z): krach(c.x, c.z, 20); var q := Geo.near(c.x, c.z, true); c.place(Geo.P[q].x, Geo.P[q].y, Geo.dir_of(q)); ui.toast("Platsch! Zurück auf die Straße")
	me.x = c.x; me.y = c.y; me.z = c.z; me.a = c.a; if ruhe > 1.1 and not ui.blick_an and not ui.maus_zieht: var zug := clampf((ruhe - 1.1) / 1.4, 0, 1); blick.x += angle_difference(blick.x, c.a) * (1 - exp(-dt * 3.0 * zug)); blick.y += (0.24 - blick.y) * (1 - exp(-dt * 2 * zug))
	affe.visible = c.offen(); c.fahrer(affe)
	kopf.light_energy = 0.0 if c.fly else 7 * minf(1, himmel.nacht); var f := Vector3(sin(c.a), 0, cos(c.a)); kopf.position = Vector3(c.x, c.gy + 1.1, c.z) + f * 1.6; var zp := kopf.position + f * 12; zp.y = Geo.ground(zp.x, zp.z) + 0.2; kopf.look_at(zp)
var _vor := 0.0; var _seit := 0.0
func _schweben(dt: float, i: Vector2) -> void: # Kraftflug: dahin, wohin man schaut
	var n := clampf(-(blick.y - 0.22) * 1.3, -1, 1); var v := Vector3(sin(blick.x) * cos(n), sin(n), cos(blick.x) * cos(n)) * -i.y + Vector3(-cos(blick.x), 0, sin(blick.x)) * i.x; v *= 34.0; var f := minf(1, dt * 3.5); me.vx += (v.x - me.vx) * f; me.vz += (v.z - me.vz) * f; me.vy += (v.y - me.vy) * f; var y: float = Geo.ground(me.x, me.z) + me.y + me.vy * dt; me.x += me.vx * dt; me.z += me.vz * dt; me.y = clampf(y - Geo.ground(me.x, me.z), 0, 160)
	_raus(0.6); if me.y < 0.3 and me.vy < -1 or kampf.hand != "kraft" and not macht.an: schwebt = false; gleit = me.y > 9
	me.a += angle_difference(me.a, blick.x) * minf(1, dt * 10); var t := Vector3(me.vx, me.vy, me.vz).length() / 34; affe.visible = kampf.tot <= 0; affe.reset(0.15 + t * 1.05, sin(beat * PI / 2) * 0.08); affe.arms(0.5 * t, 0.35, 0.5 * t, 0.35); affe.elbow(0.3, 0.3); affe.legs(0.15, -0.35, 0.3, 0.9); affe.r(Affe.HEAD, -0.75 * t)
	if kampf.halt > 0: affe.arms(-1.5, 0.75, -1.5, 0.75)
	affe.position = Vector3(me.x, Geo.ground(me.x, me.z) + me.y, me.z); affe.rotation = Vector3(0, me.a, -i.x * 0.3); aura.position = affe.position + Vector3(0, 0.9, 0); aura.rotation = Vector3(0.15 + t * 1.05, me.a, 0); aura.rotation_order = EULER_ORDER_YXZ
	if t > 0.5 and randf() < dt * 14: splitter.los(affe.position, 1, 1.5, [Color("#40c8ff"), Bau.WEISS])
var frei_da := Vector2.INF; var klemmt := 0.0
func _laufen(dt: float, i: Vector2) -> void:
	if schwebt: _schweben(dt, i); return
	_vor = i.y; _seit = i.x
	kopf.light_energy = 0; affe.visible = true; var s := sin(blick.x); var c := cos(blick.x); var tempo: float = 17.0 if gleit else 8.4 * laden.tempo() * (1 + beute.wert("tempo") / 100) * (1.5 if macht.an else 1.0) * (1.5 if ui.rennt() else 0.6 if ui.zielt else 1.0); var wx := (s * -i.y - c * i.x) * tempo; var wz := (c * -i.y + s * i.x) * tempo; me.vx += (wx - me.vx) * minf(1, dt * 10); me.vz += (wz - me.vz) * minf(1, dt * 10); me.x += me.vx * dt; me.z += me.vz * dt
	var gr := Geo.ground(me.x, me.z); stand_h = maxf(0, bau.boden(me.x, me.z, gr + me.y) - gr) if bau.teile.size() else 0.0 # Gelaende oder gebaute Flaeche
	rucksack.schub(dt)
	if me.y > stand_h + 0.02:
		if me.vy <= 0 and me.y - stand_h < 0.4 and stand_h > 0: me.y = stand_h; me.vy = 0.0
		else: me.vy = maxf(me.vy - 22 * dt, -5.0 if gleit else -30.0); me.y = maxf(stand_h, me.y + me.vy * dt)
	else: me.y = stand_h; me.vy = 0.0
	if me.y - stand_h > 9 and me.vy < -6 and not gleit and Geo.tief == null: gleit = true; ton.fx("jump")
	if me.y < stand_h + 0.3: gleit = false
	var zug := bahn.lokal(_p()) # vom Zug weg
	if absf(zug.x) < 2.0 and me.y < 3.4: var w := bahn.wagen[0].rotation.y; var se := 1.0 if zug.x >= 0 else -1.0; me.x += cos(w) * se * (2.05 - absf(zug.x)); me.z -= sin(w) * se * (2.05 - absf(zug.x)); if absf(bahn.v) > 5 and stoss <= 0: stoss = 0.8; kampf.schade(45); me.vy = 7.0; me.y += 0.1; beben = 1
	_raus(0.55)
	if Geo.solid(me.x, me.z, me.y): # eingeklemmt: zurueck an die letzte freie Stelle, erst nach einer Sekunde zur Strasse
		klemmt += dt
		if klemmt < 1.0 and frei_da.distance_to(_p()) < 6: me.x = frei_da.x; me.z = frei_da.y; me.vx = 0.0; me.vz = 0.0
		else: var n := Geo.P[Geo.near(me.x, me.z)]; me.x = n.x; me.z = n.y; klemmt = 0.0
	else: frei_da = _p(); klemmt = 0.0
	if me.y < 0.2 and Geo.water(me.x, me.z): me.x -= me.vx * dt * 1.05; me.z -= me.vz * dt * 1.05
	for o in alle(): var d := _p() - o.pos(); var l := maxf(d.length(), 0.01); if l < 1.75 and me.y < 1.4: me.x = o.x + d.x / l * 1.75; me.z = o.z + d.y / l * 1.75
	var v := Vector2(me.vx, me.vz).length(); if kampf.bewaffnet(): me.a += angle_difference(me.a, blick.x) * minf(1, dt * 16)
	elif v > 0.5: me.a += angle_difference(me.a, atan2(me.vx, me.vz)) * minf(1, dt * 12)
	me.ph += dt * v * 1.75
	if gleit: affe.reset(0.35); affe.arms(-2.7, 0.35, -2.7, 0.35); affe.elbow(0.2, 0.2); affe.legs(0.35, 0.15, 0.5, 0.7)
	elif me.y > stand_h + 0.05: affe.air()
	elif v > 0.6: me.emote = -1; affe.run(me.ph, minf(1, v / 7))
	elif me.emote >= 0: affe.dance(beat, me.emote)
	else: affe.run(0, 0); affe.sk.position.y = pow(1 - fposmod(beat, 1), 2.2) * 0.03
	if not gleit: kampf.halte()
	affe.visible = kampf.tot <= 0; affe.position = Vector3(me.x, Geo.alt(me.x, me.z, me.y), me.z); affe.rotation = Vector3(0, me.a, 0); schirm.position = affe.position; schirm.rotation = Vector3(0, me.a, -_seit * 0.25)
var versatz := Vector3.ZERO; var zuletzt := Vector3.INF; var hochziel := 0.0; var eng := 0.0; var luft_t := 0.0; var weit_t := 0.0; var beb_t := 0.0
func _sicht(w: float, dist: float) -> float: # wie weit die Kamera bei Neigung w nach hinten darf
	var c := cos(w); var s := sin(w); var q := 0.6
	while q < dist + 0.45:
		if Geo.versperrt(auge.x - sin(blick.x) * c * q, auge.z - cos(blick.x) * c * q, auge.y + s * q): return maxf(0, q - 0.55)
		q += 0.28
	return dist
func _kamera(dt: float) -> void: # klebt waagerecht fest an der Figur, nur Hoehe, Abstand und Neigung laufen weich nach
	beben = maxf(0, beben - dt * 1.8); beb_t += dt; var gr := get_viewport().get_visible_rect().size; var hk := gr.x / gr.y < 0.8; var sp := absf(auto.v) if auto else 0.0; var p := _p3()
	var dist: float = ((12.0 if auto.fly else 17.0 if auto.art == "mech" else 10.5 if auto.art == "monster" else 5.4 if auto.art == "motorrad" else 4.6 if auto.art == "kart" else 7.4) + sp * 0.05 if auto else 11.0 if mit else 5.4) * (1.22 if hk else 1.0) * ui.E.w.weite * (0.72 if ui.zielt else 1.0); var soll := Vector3(p.x, (auto.gy + (1.0 if auto.art == "kart" else 5.2 if auto.art == "mech" else 2.6 if auto.art == "monster" else 1.5)) if auto else Geo.alt(p.x, p.z, p.y) + 1.7, p.z)
	if auge == Vector3.INF or zuletzt.distance_to(soll) > 30: auge = soll; zuletzt = soll; versatz = Vector3.ZERO; hoch = 0.0; hochziel = 0.0
	var ruck := Vector3(soll.x - zuletzt.x, 0, soll.z - zuletzt.z); if ruck.length() > maxf(sp, 36.0 if schwebt or gleit or mit else 14.0) * dt * 1.6 + 0.12: versatz -= ruck # wurde die Figur verschoben, zieht die Kamera sanft nach
	versatz *= exp(-dt * 7); zuletzt = soll; schulter += ((1.0 if kampf.bewaffnet() and not auto and not mit or mech() else 0.0) - schulter) * (1 - exp(-dt * 7)); var sm := smoothstep(0.0, 1.0, schulter)
	var y := lerpf(auge.y, soll.y, 1 - exp(-dt * 13)); y = clampf(y, soll.y - 1.2, soll.y + 1.2); auge = Vector3(soll.x, y, soll.z) + versatz; var fest_y := y
	auge += Vector3(-cos(blick.x), 0.35, sin(blick.x)) * 0.95 * sm; dist *= 1 - 0.22 * sm
	var frei := _sicht(minf(1.1, blick.y + hoch), dist)
	if frei < dist * 0.55: eng += dt
	else: eng = 0.0
	if eng > 0.3 and hochziel < 0.5: # dauerhaft eng: von weiter oben schauen, wenn das wirklich mehr zeigt
		eng = 0.0; for up: float in [0.3, 0.55]: if up > hochziel and _sicht(minf(1.1, blick.y + up), dist) > frei + 1.0: hochziel = up; break
	if hochziel > 0: luft_t = luft_t + dt if _sicht(blick.y, dist) > dist * 0.9 else 0.0; if luft_t > 0.7: hochziel = 0.0; luft_t = 0.0
	hoch += (hochziel - hoch) * (1 - exp(-dt * 2.2)); frei = maxf(0.6, frei)
	if frei < kd: kd += (frei - kd) * (1 - exp(-dt * 14)); weit_t = 0.35 if frei < dist * 0.95 else weit_t
	else:
		weit_t -= dt
		if weit_t <= 0: kd += (frei - kd) * (1 - exp(-dt * 3))
	if not auto and not mit and kd < 1.25: affe.visible = false # mit dem Ruecken zur Wand: durch die eigenen Augen
	var w := minf(1.1, blick.y + hoch); var vor := Vector3(sin(blick.x), 0, cos(blick.x)); var k := auge + (vor * -cos(w) + Vector3(0, sin(w), 0)) * kd
	k += Vector3(sin(beb_t * 61) + sin(beb_t * 37), 0.6 * sin(beb_t * 53), cos(beb_t * 47)) * 0.06 * beben; k.y = maxf(k.y, Geo.ground(k.x, k.z) + 0.45); cam.position = k
	var a := (auge + vor * 3 * (1 - hoch) + Vector3(0, 0.25 - (blick.y - 0.28) * 1.2, 0) - k).normalized(); var b := (auge + vor * 14 - Vector3(0, tan(clampf(blick.y - 0.22, -1.2, 1.1)) * 14.0, 0) - k).normalized(); cam.look_at(k + a.lerp(b, sm)); auge = Vector3(auge.x, fest_y, auge.z)
	cam.keep_aspect = Camera3D.KEEP_HEIGHT; cam.fov += (lerpf((66.0 if hk else 56.0) * (0.68 if ui.zielt else 1.0) + sp * 0.28 + (5.0 if ui.rennt() and not auto and Vector2(me.vx, me.vz).length() > 9 else 0.0), 17.0, kampf.zoom()) - cam.fov) * (1 - exp(-dt * (12 if kampf.zoom() > 0 or ui.zielt else 4))); if gleit: cam.fov += (68 - cam.fov) * minf(1, dt * 3)
func _wracks(dt: float) -> void:
	for o in alle():
		if o.k > 0:
			o.k -= dt
			o.x += o.kx * dt
			o.z += o.kz * dt
			o.a += o.ks * dt
			var f := exp(-dt * 1.7)
			o.kx *= f
			o.kz *= f
			o.ks *= f
			var p := stosse(o.x, o.z, 1.2)
			if p.z > 0:
				o.x = p.x
				o.z = p.y
				o.kx *= -0.3
				o.kz *= -0.3
		elif o.fall:
			o.y = maxf(0, o.y - 14 * dt)
			if o.y == 0:
				o.fall = false
				krach(o.x, o.z, 24)
		else: continue
		o.v = 0; o.vx = 0; o.vz = 0; o.sync(0)
var lt := 0.0
func _leben(dt: float, P: Vector2, py: float) -> void: # Parkende Autos, Verkehr, Fussgaenger, Security
	lt -= dt
	if lt <= 0:
		lt = 0.4
		var bd := 130.0; var b2 := 130.0; var s1 := {}; var s2 := {} # die zwei naechsten freien Parkplaetze zuerst
		for k: Vector2i in spots:
			for s: Dictionary in spots[k]:
				if s.c != null or s.weg: continue
				var d := absf(s.x - P.x) + absf(s.z - P.y)
				if d < bd: b2 = bd; s2 = s1; bd = d; s1 = s
				elif d < b2: b2 = d; s2 = s
		for s: Dictionary in [s1, s2]:
			if s.is_empty(): continue
			if autos.size() >= [30, 36, 46][stufe]: # voll: das fernste geparkte Auto macht Platz
				var fern: Auto = null; var fd := bd + 35.0
				for c: Auto in autos: if c != auto and c.spot and not c.keep and c.pos().distance_to(P) > fd: fd = c.pos().distance_to(P); fern = c
				if not fern: break
				autos.erase(fern); fern.spot.c = null; fern.queue_free()
			var c := Auto.new("kombi" if s.r < 0.6 or s.r >= 2 else "van" if s.r < 0.78 else "sport" if s.r < 0.92 else "trecker", 0.15 if s.r >= 2 else fposmod(s.r * 7.3, 1)); c.place(s.x, s.z, s.a); c.spot = s; s.c = c; add_child(c); autos.append(c); if s.r >= 2: Vorplatz.taxi(c)
		for c: Auto in autos.duplicate():
			var d := c.pos().distance_to(P)
			if c == auto or c.keep and d < 4000:
				c.visible = d < 420
			elif d > 170:
				autos.erase(c)
				if c.spot:
					c.spot.c = null
				c.queue_free()
		if verkehr.size() < [5, 9, 12][stufe]: var n := Geo.ring(P, 110, 330); var e := Geo.edge(n, 1, 4) if n >= 0 else Vector2i(-1, 0); if e.x >= 0: var c := Auto.new(["kombi", "kombi", "kombi", "sport", "van", "trecker"].pick_random()); c.von = n; c.zu = e.x; c.lane = e.y; var a := Geo.P[n]; var b := Geo.P[e.x]; c.place(a.x, a.y, atan2(b.x - a.x, b.y - a.y)); add_child(c); verkehr.append(c)
		for c: Auto in verkehr.duplicate(): if c.pos().distance_to(P) > 400: verkehr.erase(c); c.queue_free()
		var want := ceili(alarm); if polizei.size() < want: var n := Geo.ring(P, 90, 200); if n >= 0: var c := Auto.new("patrol"); c.place(Geo.P[n].x, Geo.P[n].y, 0); add_child(c); polizei.append(c)
		if want == 0: _ruhe()
	for c in verkehr:
		if c.k > 0: continue
		var a := Geo.P[c.von]; var b := Geo.P[c.zu]; var d := (b - a).normalized(); var q := b + Vector2(-d.y, d.x) * 1.55; var w := angle_difference(c.a, atan2(q.x - c.x, q.y - c.z)); var mx := 5.0 if absf(w) > 0.4 else 17.0 if c.lane < 2 else 11.0; var si := sin(c.a); var co := cos(c.a)
		var hind := func(x: float, z: float) -> float: var ax := x - c.x; var az := z - c.z; var f := ax * si + az * co; return maxf(0, (f - 5) * 2) if f > 0 and f < 9 and absf(ax * co - az * si) < 1.7 else 99.0
		if py < 3: mx = minf(mx, hind.call(P.x, P.y))
		mx = minf(mx, gassen.bus.bremse(c.x, c.z, si, co))
		for o in alle(): if o != c and absf(o.x - c.x) < 10: mx = minf(mx, hind.call(o.x, o.z))
		for o in leute: if absf(o.x - c.x) < 10: mx = minf(mx, hind.call(o.x, o.z))
		c.v += (mx - c.v) * minf(1, dt * 2.5); c.steer = -w; c.a += clampf(w * 4, -2.4, 2.4) * dt * minf(1, c.v / 3); c.vx = sin(c.a) * c.v; c.vz = cos(c.a) * c.v; c.x += c.vx * dt; c.z += c.vz * dt; c.sync(dt)
		if q.distance_to(c.pos()) < 3.4 or (q - c.pos()).dot(d) < 0:
			var e := Geo.edge(c.zu, 0, 4, c.von)
			if e.x < 0:
				e = Geo.edge(c.zu, 0, 9)
			c.von = c.zu; c.zu = e.x; c.lane = e.y
	einwohner.tick(dt, P)
	for p in leute:
		var o: Affe = p.o
		if p.fly > 0:
			if not p.gesagt: p.gesagt = true; p.ab = true; if netz.online(): netz._sag({t = "npc", i = p.e.i, w = 0})
			p.fly -= dt
			p.vy -= 20 * dt
			p.y = maxf(0, p.y + p.vy * dt)
			p.x += p.fx * dt
			p.z += p.fz * dt
			if p.y == 0:
				p.fx *= 0.9
				p.fz *= 0.9
			o.rotation.x = o.rotation.x - dt * 9 if p.y > 0 and p.fly > 0 else 0.0; o.position = Vector3(p.x, Geo.ground(p.x, p.z) + p.y, p.z); continue
		var d := Vector2(p.x, p.z).distance_to(P); var c := auto
		if c and absf(c.v) > 5 and c.y < 2:
			if d < 2: p.fly = 2.4; p.vy = 7.0; p.fx = c.vx * 0.55; p.fz = c.vz * 0.55; splitter.los(Vector3(p.x, Geo.ground(p.x, p.z) + 1, p.z), 14, 5, [Bau.GELB, Bau.WEISS, Bau.ROT]); ton.fx("hurt"); melde(0.5); continue
			var f: float = (p.x - c.x) * sin(c.a) + (p.z - c.z) * cos(c.a); var s: float = (p.x - c.x) * cos(c.a) - (p.z - c.z) * sin(c.a); if f > 0 and f < c.v * 0.9 and absf(s) < 2.6: var g := 8 * dt * (1 if s >= 0 else -1); p.x += cos(c.a) * g; p.z -= sin(c.a) * g; p.ab = true; o.air(); o.position = Vector3(p.x, Geo.ground(p.x, p.z) + 0.3, p.z); continue
		einwohner.lebe(p, dt, P)
	var dicht := false # Security verfolgt ueber das Strassennetz und stellt den Spieler, wenn er steht
	for c in polizei:
		if c.k > 0: continue
		var d := c.pos().distance_to(P); var q := P; if d < 80: dicht = true
		if d > 35:
			c.rt -= dt
			if c.rt <= 0:
				c.rt = randf_range(1.2, 2.2)
				c.pfad = Geo.route(c.pos(), P)
				c.pi = 1
			while c.pi < c.pfad.size() - 1 and c.pfad[c.pi].distance_to(c.pos()) < 9: c.pi += 1
			if c.pi < c.pfad.size(): q = c.pfad[c.pi]
		var e := angle_difference(c.a, atan2(q.x - c.x, q.y - c.z)); var weit := d > 5.5; c.drive((0.4 if absf(e) > 1.2 else 0.0 if c.v > (27 if d > 35 else 20) else 1.0) if weit else -0.6, clampf(-e * 2, -1, 1), false, 0, dt, stosse)
		if absf(c.v) < 1 and weit: c.stuck += dt; if c.stuck > 2: var n := Geo.P[Geo.near(c.x, c.z, true)]; c.place(n.x, n.y, atan2(P.x - n.x, P.y - n.y)); c.stuck = 0
		if d < 6 and (not auto or absf(auto.v) < 4) and py < 1: gefasst += dt
	if not dicht: alarm = maxf(0, alarm - dt * 0.055); gefasst = 0
	else: gefasst = maxf(0, gefasst - dt * 0.4)
	if gefasst > 1.5: gefasst = 0; alarm = 0; _ruhe(); var f := mini(50, bananen / 10); bananen -= f; ui.toast("Erwischt! %d Bananen Strafe" % f); ton.fx("hurt"); var n := Geo.P[Geo.near(-2187, -1012, true)]; hin(n.x + 2, n.y)
func _ruhe() -> void:
	for c in polizei:
		c.queue_free()
	polizei.clear()
func _fruechte(dt: float, P: Vector2) -> void: # Bananen am Strassenrand
	if fruechte.size() < 14: var n := Geo.ring(P, 20, 160); var e := Geo.edge(n, 1, 9) if n >= 0 else Vector2i(-1, 0); if e.x >= 0: var q := Geo.P[n].lerp(Geo.P[e.x], randf()); var m := Bau.netz(Bau.D.props.banana.m.values()[0], "ding", false); m.position = Vector3(q.x, Geo.ground(q.x, q.y) + 1.1, q.y); m.scale = Vector3.ONE * 1.5; add_child(m); fruechte.append({m = m, p = q})
	for f: Dictionary in fruechte.duplicate():
		f.m.rotation.y += dt * 2.5; var d := (f.p as Vector2).distance_to(P); if d < (2.6 if auto else 1.7) and _p3().y < 2: bananen += 1; gesamt += 1; ton.fx("coin"); splitter.los(f.m.position, 5, 3, [Bau.GELB]); f.m.queue_free(); fruechte.erase(f)
		elif d > 200: f.m.queue_free(); fruechte.erase(f)
func _probe() -> void: # nur fuer Pruefbilder: ?probe=auto&x=..&z=..&a=..&uhr=..
	ui.los(); himmel.uhr = float(probe.get("uhr", 60)); var x := float(probe.get("x", me.x)); var z := float(probe.get("z", me.z)); var a := float(probe.get("a", me.a)); hin(x, z, a); var t := str(probe.probe)
	if probe.has("kampf"): einsatz.starte("kaefig"); kaefig.stufe = int(probe.kampf); kaefig._paarung(); kaefig.t = 0.1
	if probe.has("rennen"): einsatz.starte(probe.rennen); rennen.selbst = true
	if probe.has("seite"): Menue.seite = probe.seite
	if probe.has("tipp"): ui.tipp_t = 1.0
	if probe.has("alle"): for w: String in Kampf.REIHE: kampf.hat[w] = true
	if probe.has("lh"): ui.E.w.links = true; ui._ordnen()
	if probe.has("zeig"): (ui.karte_auf if probe.zeig == "karte" else ui.menue).call_deferred()
	if probe.has("show"): fest.grosse_show()
	if probe.has("laden"): laden.hinein(probe.laden); me.x = laden.o.x + float(probe.get("lx", 5)); me.z = laden.o.y + float(probe.get("lz", 20)); blick.x = a
	if probe.has("gold"): macht.kraft = 100.0; macht.taste(); macht.laedt = 0.05; kampf.gedrueckt = probe.gold == "2"
	if probe.has("scan"): cyber.taste()
	if probe.has("tasche"): beute.nimm(Beute.mach(4)); beute.nimm(Beute.mach(3)); beute.nimm(Beute.mach(2)); beute.nimm(Beute.mach(1)); ui.tasche.call_deferred()
	if probe.has("start"): einsatz.starte(probe.start)
	if probe.has("titan"): vulkan.k = 1.0; vulkan.u = 1.0; vulkan._titan(0.01); vulkan.pause = 99.0; if probe.titan != "geht": vulkan.tat = probe.titan; vulkan.u = 0.35; vulkan.tz = 60.0; vulkan.von = Vector2(me.x + 9, me.z + 14) + Vector2(-9, 0); vulkan.bis = vulkan.von
	if probe.has("boss"): for i in 3: welt.zone(Vector2(me.x + 6 * (i - 1), me.z + 8 + i * 3), 4.5, 30.0 / (i + 1), 0, "ff5010")
	if probe.has("kraft"): kampf.hat.kraft = true; kampf.nimm("kraft"); me.y = 40.0; schwebt = true; kampf.gedrueckt = probe.kraft == "2"
	if t == "film": add_child(load("res://tests/film.gd").new()); return
	if t == "ansicht": add_child(load("res://tests/ansicht.gd").new()); return
	if t == "messung": add_child(load("res://tests/messung.gd").new()); return
	if t in ["test", "test2", "test3", "test4", "test5", "test6", "test7", "test8", "test9", "test10", "test11", "test12", "test13", "test14", "test15"]: add_child(load("res://tests/spieltest%s.gd" % t.substr(4)).new()); return
	if t in Auto.T: var c := neu(t, x, z, a); _einsteigen(c); if c.fly: c.y = float(probe.get("y", 60)); c.v = 30
	if probe.has("schau"): for i in 4: var au := Auto.new(["kombi", "sport", "van", "patrol"][i], i * 0.26 + 0.02); add_child(au); au.place(x - 4.5 + i * 3.1, z + 7, float(probe.schau)); autos.append(au)
	if probe.has("fov"): affe.visible = false; set_meta("fov", float(probe.fov))
	if probe.has("p"): blick.y = float(probe.p)
	if probe.has("ssao"): himmel.env.ssao_enabled = float(probe.ssao) > 0
	if probe.has("ton"): himmel.env.tonemap_mode = int(probe.ton); himmel.env.adjustment_brightness = float(probe.get("hell", 1))
	if probe.has("keller"):
		keller.hinab()
		if probe.keller == "boss": me.x = keller.thron.x; me.z = keller.thron.y - 14; blick.x = 0.0; kampf.leben = 1e5; himmel.innen = true
		elif probe.keller != "1": var kp: PackedStringArray = str(probe.keller).split(","); me.x = keller.o0.x + float(kp[0]) * 5; me.z = keller.o0.y + float(kp[1]) * 5; blick.x = a
	if probe.has("hand"): kampf.hat[probe.hand] = true; kampf.nimm(probe.hand)
	if probe.has("hoch"): me.y = float(probe.hoch); gleit = true
	if probe.has("tanz"): me.emote = int(probe.tanz)
	while stadt.update(_p3(), 3) > 0: pass
	for i in int(probe.get("warte", 40)): await get_tree().process_frame
	if has_meta("fov"): cam.fov = get_meta("fov"); affe.visible = false; set_process(false)
	RenderingServer.render_loop_enabled = true
	for i in 5: await get_tree().process_frame
	if probe.has("bild"): await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(probe.bild); get_tree().quit()
	print("LUFT ", stadt.luft)
	print("PROBE ", JSON.stringify({fps = Engine.get_frames_per_second(), rufe = Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), dreiecke = Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), skript_ms = Performance.get_monitor(Performance.TIME_PROCESS) * 1000, autos = autos.size(), verkehr = verkehr.size(), leute = leute.size()}))
