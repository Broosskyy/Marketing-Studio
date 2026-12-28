class_name Einsatz extends Node3D
# Einsaetze in der offenen Welt, an gelben Lichtsaeulen: Bassbombe, Letzter Affe, Blocknacht, Drop-Fahrt
const ORTE := {
	"bombe": {n = "Bassbombe", ort = Vector2(-1500, -700), text = "Taktik am Bahnhof: Crew ausschalten, Bass platzieren, Drop verteidigen", lohn = 150},
	"royale": {n = "Letzter Affe", ort = Vector2(-250, -160), text = "Absprung über dem Flugplatz: Beute sammeln, bauen, als Letzter stehen", lohn = 250},
	"block": {n = "Blocknacht", ort = Vector2(118, 66), text = "Campingplatz bei Nacht: Bau dir eine Festung und halte drei Wellen durch", lohn = 180},
	"kaefig": {n = "Käfigkampf", ort = Vector2(-138, 73.5), text = "Eins gegen eins: sechs Gegner, zwei Gewinnrunden, am Ende der Goldene Großvater", lohn = 200},
	"halle": {n = "Kartrennen Hangar 9", ort = Vector2(-9.4, 414.6), text = "Drei Runden in der Halle gegen vier Karts. Die ersten drei zählen", lohn = 160},
	"platz": {n = "Kartrennen draußen", ort = Vector2(100.7, 175.4), text = "Zwei schnelle Runden auf dem Vorfeld gegen vier Karts", lohn = 160},
	"drift": {n = "Drift-Prüfung", ort = Vector2(65.7, 214.2), text = "Nasse Fläche der TEA: 2500 Driftpunkte in 60 Sekunden", lohn = 180},
	"einkauf": {n = "Festival-Einkauf", ort = Vector2(-1190.5, -346.7), text = "Vorräte fürs Camp: in den Märkten einkaufen und mit dem Van hinfahren", lohn = 140},
	"himmel": {n = "Himmelsduell", ort = Vector2(248, 138), text = "Hoch über dem Flugplatz: Fliege gegen Donner-Dieter und schieß ihn vom Himmel", lohn = 220},
	"taxi": {n = "Affentaxi", ort = Vector2(-2169, -984), text = "Drei Fahrgäste quer durch Mendig, je sanfter, desto mehr Trinkgeld", lohn = 80},
	"ziel": {n = "Zielbahn", ort = Vector2(-342, -242), text = "60 Sekunden Klappscheiben am Rollfeld, Kopftreffer zählen doppelt", lohn = 120},
	"vulkan": {n = "Der Berg erwacht", ort = Vector2(-478, -78), text = "Der Laacher See bricht aus und Magmor steigt aus dem Boden: 60 Meter Lava. Nimm den Mech", lohn = 500},
	"set": {n = "DJ-Set Hangar 5", ort = Vector2(-76.1, -428.0), text = "Du stehst am Pult: Triff die Farben im Takt und halte die Tanzfläche voll", lohn = 180},
	"fahrt": {n = "Drop-Fahrt", ort = Vector2(-1420, -655), text = "Bring den DJ vom Bahnhof zum Festival, bevor der Drop kommt", lohn = 120}}
var s: Node; var an := ""; var phase := 0; var zeit := 0.0; var text := ""; var nahe := ""; var saeulen := {}; var P0 := Vector2.ZERO; var fort := 0.0; var welle := 0; var kreis := {c = Vector2.ZERO, r = 0.0, zr = 0.0}; var sturm: MeshInstance3D; var box: Node3D; var wagen: Auto; var uebrig := 0; var platz := 0; var stat := 0.0; var merk := {}
func _init(spiel: Node) -> void:
	s = spiel
	for id: String in ORTE:
		var o: Vector2 = ORTE[id].ort; var m := Bau.effekt(Bau.rohr(1.1, 1.1, 14), "saeule"); (m.mesh as ArrayMesh).custom_aabb = AABB(Vector3(-2, 0, -2), Vector3(4, 14, 4)); m.set_instance_shader_parameter("k", 1.0); m.position = Vector3(o.x, Geo.ground(o.x, o.y), o.y); add_child(m); var l := Bau.schild(ORTE[id].n, 3.4, Color("#1b1b20")); l.position = Vector3(0, 3.4, 0); m.add_child(l); saeulen[id] = [m, l]
	var r := CylinderMesh.new(); r.top_radius = 1; r.bottom_radius = 1; r.height = 1; r.radial_segments = 64; r.rings = 0; r.cap_top = false; r.cap_bottom = false; sturm = MeshInstance3D.new(); sturm.mesh = r; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/sturm.gdshader"); sturm.material_override = sm; sturm.visible = false; sturm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(sturm)
func starte(id: String) -> void:
	if id == "royale" and s.netz.online(): s.netz.runde.melde(); return # online gegen echte Leute
	s.kampf.raeume(); s.bau.leeren(); an = id; phase = 0; zeit = 0; fort = 0; welle = 0; stat = 0; s.kampf.leben = s.kampf.voll(); s.kampf.schild = 0; s.kampf.abschuesse = 0; s.alarm = 0; s._ruhe(); s.setz_ziel(null); s.ton.fx("drop"); s.kampf.muni = maxi(s.kampf.muni, 60); P0 = ORTE[id].ort
	if s.auto: s._aussteigen()
	match id:
		"bombe":
			s.kampf.hat.sturm = true; s.kampf.nimm("sturm"); s.kampf.muni = maxi(s.kampf.muni, 120); s.hin(-1512, -698, PI / 2); s.kampf.schild = 50
			for p: Vector2 in [Vector2(-1470, -690), Vector2(-1445, -735), Vector2(-1420, -690), Vector2(-1405, -735), Vector2(-1385, -688), Vector2(-1370, -728), Vector2(-1350, -700)]: _wache(p)
			for x: float in [-1484, -1462, -1436, -1410, -1384]: s.bau.setze({t = "block", z = Bauen.zelle(x, -684.0 - fmod(absf(x), 7.0)), e = 0, d = 0, k = "b%d" % int(x)})
			_kasten(Vector2(-1375, -690)); s.ui.gross_text("BASSBOMBE", "Schalte die Taktik-Crew aus")
		"royale":
			kreis = {c = Vector2(-150, 60), r = 260.0, zr = 150.0}; sturm.visible = true; uebrig = 19; merk = s.kampf.hat; s.kampf.hat = {"faust": true, "hammer": true, "bauen": true}; s.kampf.nimm("hammer"); s.kampf.stoff = 30; s.hin(-150, -40, 0); s.me.y = 150.0; s.me.vy = 0
			for i in 22: var p := _frei(kreis.c, 20, 235); s.kampf.kiste(p.x, p.y)
			for i in 9: var p := _frei(kreis.c, 60, 230); _royal(p)
			s.ui.gross_text("LETZTER AFFE", "Lande bei einer Kiste und hol dir Waffen")
		"block":
			s.himmel.uhr = 545; s.kampf.stoff = maxi(s.kampf.stoff, 300); s.kampf.hat.pumpe = true; s.hin(112, 66, PI / 2); s.kampf.nimm("bauen"); zeit = 40; s.ui.gross_text("BLOCKNACHT", "40 Sekunden zum Bauen")
		"himmel": s.ui.gross_text("HIMMELSDUELL", "Blick lenkt, Schlag halten und loslassen feuert Kraftkugeln"); s.hin(248, 148, 0.0); s.welt.duell()
		"vulkan": s.hin(-486, -72, -PI / 2); s.kampf.hat.sturm = true; s.kampf.nimm("sturm"); s.kampf.muni = maxi(s.kampf.muni, 200); s.kampf.schild = 50; s.vulkan.kampf_los()
		"taxi": s.dienst.taxi_los()
		"ziel": s.dienst.ziel_los()
		"kaefig": s.kaefig.los()
		"set": s.pult.los()
		"halle", "platz", "drift": s.rennen.los(id)
		"einkauf":
			s.bananen += 25; merk = s.laden.gekauft.duplicate(); zeit = 360; var q := Geo.near(-1180, -345, true); wagen = s.neu("van", Geo.P[q].x, Geo.P[q].y, Geo.dir_of(q)); s.ui.gross_text("EINKAUFSZETTEL", "Carla gibt dir 25 Bananen. Los, in die Läden!")
		"fahrt":
			s.hin(-1420, -650, 0); wagen = s.neu("sport", Geo.P[Geo.near(-1420, -640, true)].x, Geo.P[Geo.near(-1420, -640, true)].y, Geo.dir_of(Geo.near(-1420, -640, true))); wagen.set_meta("hp", 260.0); s._einsteigen(wagen); s.setz_ziel(Vector2(0, 76)); zeit = 150; s.ui.gross_text("DROP-FAHRT", "2:30 Minuten bis zum Festival")
func _wache(p: Vector2, hp := 70.0) -> Dictionary: var q: Vector3 = s.stosse(p.x, p.y, 1.0); var g: Dictionary = s.kampf.neuer(q.x, q.y, "taktik", hp); g.heim = p; g.um = p; return g
func _royal(p: Vector2) -> void: var g: Dictionary = s.kampf.neuer(p.x, p.y, "royal", 80); g.heim = p; g.um = p
func _frei(c: Vector2, lo: float, hi: float) -> Vector2:
	for i in 30:
		var a := randf() * TAU; var p := c + Vector2(sin(a), cos(a)) * randf_range(lo, hi)
		if not Geo.solid(p.x, p.y, 0) and not Geo.water(p.x, p.y) and s.stosse(p.x, p.y, 1.0).z < 0.01: return p
	return c
func _kasten(p: Vector2) -> void: # Zielflaeche fuer den Bass
	if box: box.queue_free()
	box = Node3D.new(); box.position = Vector3(p.x, Geo.ground(p.x, p.y), p.y); add_child(box); var r := TorusMesh.new(); r.inner_radius = 3.6; r.outer_radius = 4.0; var m := MeshInstance3D.new(); m.mesh = r; m.scale.y = 0.3; m.position.y = 0.12; var t := StandardMaterial3D.new(); t.albedo_color = Bau.ROT; t.emission_enabled = true; t.emission = Bau.ROT; t.emission_energy_multiplier = 2; m.material_override = t; box.add_child(m)
func _bass() -> void: for y: Array in [[0.55, "17171b"], [1.65, "17171b"]]: Karosse._kiste(box, Vector3(1.5, 1.05, 1.0), Vector3(0, y[0], 0), y[1], 0.5); Karosse._kiste(box, Vector3(0.8, 0.8, 0.06), Vector3(0, y[0], 0.52), "c01a22", 0.4, 2.0); Karosse._kiste(box, Vector3(0.8, 0.8, 0.06), Vector3(0, y[0], -0.52), "c01a22", 0.4, 2.0)
func ende(gut: bool, grund := "") -> void:
	var id := an; an = ""; text = ""; s.kampf.raeume(); sturm.visible = false; s.alarm = 0; s._ruhe(); s.setz_ziel(null)
	if box: box.queue_free(); box = null
	if id in ["halle", "platz", "drift"]: s.rennen.ende()
	s.dienst.ende(); s.welt.duell_ende(); s.vulkan.ende(); s.pult.ende()
	if id in ["royale", "online"]: merk.merge(s.kampf.hat); s.kampf.hat = merk
	if gut: var l: int = ORTE[id].lohn if ORTE.has(id) else 250; s.bananen += l; s.gesamt += l; s.erfahrung(l); s.sichern(); s.ton.fx("super"); s.ui.gross_text("GESCHAFFT", "+%d Bananen" % l)
	else: s.ton.fx("hurt"); s.ui.gross_text("VORBEI", grund if grund else "Nochmal an der Lichtsäule")
static func mmss(t: float) -> String: return "%d:%02d" % [int(maxf(0, t)) / 60, int(maxf(0, t)) % 60]
func tick(dt: float) -> void:
	var P: Vector2 = s._p(); nahe = ""
	for id: String in saeulen:
		var d: float = P.distance_to(ORTE[id].ort); saeulen[id][0].visible = an == "" and d < 900
		if an == "" and d < 40: saeulen[id][1].rotation.y = s.blick.x + PI; saeulen[id][1].visible = d > 9 # aus der Naehe steht der Name schon unten im Bild
		if an == "" and d < 4.5 and not (s.auto and s.auto.v > 4) and s._p3().y < 3: nahe = id
	if an == "": return
	match an:
		"bombe": _bombe(P, dt)
		"royale": _royale(P, dt)
		"block": _block(P, dt)
		"halle", "platz", "drift": s.rennen._rennen(dt)
		"himmel": text = "Donner-Dieter in der Luft  ·  %d m" % int(s._p3_abs().distance_to(s.kampf._pos(s.welt.rivale))) if s.welt.rivale.size() else ""
		"vulkan":
			text = s.vulkan.text(); if P.distance_to(P0) > 520: ende(false, "Magmor stampft davon")
		"einkauf": _einkauf(P, dt)
		"fahrt":
			zeit -= dt; text = "DJ zum Festival  ·  %s" % mmss(zeit)
			if zeit < 135 and s.alarm < 0.9: s.alarm = 1.4 if zeit > 60 else 2.4
			if P.length() < 85 or P.distance_to(Vector2(0, 76)) < 16: ende(true)
			elif zeit <= 0: ende(false, "Der Drop kam ohne DJ")
	if an != "" and an != "royale" and an != "online" and an != "fahrt" and not an in ["kaefig", "einkauf", "taxi", "vulkan"] and P.distance_to(P0) > 330: ende(false, "Du hast den Einsatz verlassen")
const ZETTEL := ["mate", "wurst", "obst", "holz", "feuer"]
func _einkauf(P: Vector2, dt: float) -> void:
	zeit -= dt; var fehlt := []
	for w: String in ZETTEL: if s.laden.gekauft.get(w, 0) <= merk.get(w, 0): fehlt.append(Laden.WARE[w].n)
	if phase == 0:
		text = "Noch: %s  ·  %s" % [", ".join(fehlt), mmss(zeit)]
		if fehlt.is_empty(): phase = 1; s.ui.gross_text("ALLES DABEI", "Ab zum Campingplatz"); s.setz_ziel(Vector2(140, 60))
	else:
		text = "Bring alles zum Campingplatz  ·  %s" % mmss(zeit)
		if P.distance_to(Vector2(140, 60)) < 16 and Geo.tief == null: ende(true)
	if an and zeit <= 0: ende(false, "Das Camp ist verhungert")
func _bombe(P: Vector2, dt: float) -> void:
	var d := P.distance_to(Vector2(box.position.x, box.position.z)); var n: int = s.kampf.gegner.size()
	match phase:
		0:
			text = "Crew ausschalten: noch %d" % n
			if n == 0: phase = 1; s.ui.gross_text("BAHNHOF FREI", "Platziere den Bass im roten Kreis"); s.setz_ziel(Vector2(box.position.x, box.position.z))
		1:
			fort = minf(1, fort + dt / 4) if d < 4 and s.me.y < 1.5 else 0.0; text = "Bass platzieren  %d %%" % int(fort * 100) if fort > 0 else "Zum roten Kreis"
			if fort >= 1: phase = 2; zeit = 40; _bass(); s.setz_ziel(null); s.kampf.hat.pumpe = true; s.kampf.muni += 60; s.ui.gross_text("BASS STEHT", "Verteidige ihn 40 Sekunden")
		2:
			zeit -= dt; stat -= dt; text = "Drop in %s  ·  Bass %d %%" % [mmss(zeit), 100 - int(fort)]
			if phase == 2 and welle == 0: fort = 0; welle = 1
			if stat <= 0 and zeit > 6 and n < 7: stat = 4.2; var a := randf() * TAU; var q := _frei(Vector2(box.position.x, box.position.z) + Vector2(sin(a), cos(a)) * 36, 0, 8); var g := _wache(q, 60); g.wach = true
			for g: Dictionary in s.kampf.gegner: if Vector2(g.x - box.position.x, g.z - box.position.z).length() < 9: fort += dt * 5
			if fort >= 100: ende(false, "Die Crew hat den Bass zerlegt")
			elif zeit <= 0: s.splitter.los(box.position + Vector3(0, 1, 0), 60, 13, [Bau.ROT, Bau.GELB, Bau.WEISS]); s.beben = 1; ende(true)
func zeig_sturm() -> void: sturm.position = Vector3(kreis.c.x, Geo.ground(kreis.c.x, kreis.c.y) + 40, kreis.c.y); sturm.scale = Vector3(maxf(0.1, kreis.r), 170, maxf(0.1, kreis.r))
func _royale(P: Vector2, dt: float) -> void:
	zeit += dt; var lebende: int = s.kampf.gegner.size(); var runde := 38.0
	if zeit > 25: kreis.r = move_toward(kreis.r, kreis.zr, dt * 3.4)
	if zeit > 25 + runde * (welle + 1): welle += 1; kreis.zr = maxf(14, kreis.zr * 0.58); s.ui.toast("Der Bass-Sturm zieht zu")
	var draussen: bool = P.distance_to(kreis.c) > kreis.r; zeig_sturm()
	if draussen and s.me.y < 40: s.kampf.schade(dt * (3 + welle * 2)); s.kampf.pause = 0
	stat -= dt # Kaempfe der anderen untereinander
	if stat <= 0:
		stat = randf_range(6, 11)
		if uebrig > lebende and zeit > 14: uebrig -= 1
		elif lebende > 2 and zeit > 70: var w: Dictionary = s.kampf.gegner.pick_random(); if Vector2(w.x, w.z).distance_to(P) > 70: s.kampf.gegner.erase(w); w.o.queue_free()
	if lebende < 5 and uebrig > lebende: _royal(_frei(kreis.c, kreis.r * 0.4, kreis.r * 0.9))
	uebrig = maxi(s.kampf.gegner.size(), uebrig - _neu_tot())
	for g: Dictionary in s.kampf.gegner:
		if Vector2(g.x, g.z).distance_to(kreis.c) > kreis.r * 0.92: g.heim = kreis.c; g.um = kreis.c + Vector2(randf_range(-8, 8), randf_range(-8, 8)); if not g.wach: var z: Vector2 = kreis.c - Vector2(g.x, g.z); g.x += z.normalized().x * 4 * dt; g.z += z.normalized().y * 4 * dt
	text = "Noch %d Affen  ·  %s" % [uebrig + 1, "ZURÜCK IN DEN KREIS" if draussen else "Abschüsse %d" % s.kampf.abschuesse]
	if uebrig <= 0 and zeit > 3: ende(true)
var _alt := 0
func _neu_tot() -> int: var n: int = s.kampf.abschuesse - _alt; _alt = s.kampf.abschuesse; return maxi(0, n)
func _block(P: Vector2, dt: float) -> void:
	zeit -= dt; s.himmel.uhr = clampf(s.himmel.uhr, 545, 640); var n: int = s.kampf.gegner.size()
	if phase == 0: # bauen
		text = "Bauzeit %s  ·  Welle %d von 3" % [mmss(zeit), welle + 1]
		if zeit <= 0:
			phase = 1; welle += 1; s.ui.gross_text("WELLE %d" % welle, "Die Block-Affen kommen"); s.ton.fx("drop")
			for i in 5 + welle * 3: var a := randf() * TAU; var q := _frei(P + Vector2(sin(a), cos(a)) * randf_range(38, 52), 0, 6); var g: Dictionary = s.kampf.neuer(q.x, q.y, "block", 40.0 + welle * 12); g.wach = true
	else:
		text = "Welle %d von 3  ·  noch %d Block-Affen" % [welle, n]
		if n == 0:
			if welle >= 3: ende(true)
			else: phase = 0; zeit = 18; s.kampf.stoff = mini(999, s.kampf.stoff + 80); s.kampf.muni += 30; s.ui.gross_text("ÜBERSTANDEN", "+80 Material, 18 Sekunden Pause")
