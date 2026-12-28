extends Node
# Zehnter Teil: Goldmodus, Beute, Talente, Werkstatt, Weltbosse, Schreine, Scanner, Taxi, Zielbahn, Himmelsduell. probe=test10
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func halte(sek: float, k: Kampf) -> void: for i in int(sek * 60): k.leben = 100; await get_tree().process_frame
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.5); s.ui.los(); seed(5); var nur: String = s.probe.get("nur", ""); s.beute.an = {}; s.beute.talent = {"kraft": 0, "leben": 0, "gold": 0, "akku": 0}; s.welt.geloest = {}; s.welt.gefunden = {}
	for t: String in ["beute", "schrein", "gold", "boss", "cyber", "job", "heli", "duell"]: if nur == "" or t in nur.split("_"): await call("_" + t)
	print("FERTIG %d/%d" % [n - schlecht, n]); get_tree().quit()
func _davor(g: Dictionary) -> void: var r: Array = s.kampf.ziel(); var t: float = 16.0 / Vector2(r[1].x, r[1].z).length(); var p: Vector3 = r[0] + r[1] * t; g.x = p.x; g.z = p.z; g.y = p.y - 1.1 - Geo.ground(p.x, p.z) # genau ins Fadenkreuz
func _beute() -> void:
	var k: Kampf = s.kampf; var b: Beute = s.beute; var w: Welt = s.welt; var m: Macht = s.macht; var c: Cyber = s.cyber; var ui: Oberflaeche = s.ui; var g: Dictionary; var h0: float; var v0: float
	# Beute und Werte
	b.an = {}; b.tasche = []; b.stufe = {}; b.bonus = 0; b.talent = {"kraft": 0, "leben": 0, "gold": 0, "akku": 0}; b.erz = {"eisen": 0, "kristall": 0, "gold": 0}; w.gefunden = {}; w.geloest = {}; ok("ohne Ausruestung 100 Leben", k.voll() == 100, k.voll()); var grund: float = k.staerke()
	b.nimm({p = "kette", g = 2, n = "Testkette", w = {"kraft": 10, "leben": 30}}); ok("angelegt: mehr Schaden und Leben", absf(k.staerke() / grund - 1.1) < 0.001 and k.voll() == 130, [k.staerke(), k.voll()])
	b.nimm({p = "kette", g = 0, n = "Schwach", w = {"kraft": 1}}); ok("Schwaecheres kommt in die Tasche", b.an.kette.n == "Testkette" and b.tasche.size() == 1); b.lege_an(b.tasche[0]); ok("tauschen geht", b.an.kette.n == "Schwach" and b.tasche[0].n == "Testkette"); b.lege_an(b.tasche[0]); b.zerlege(b.tasche[0]); ok("zerlegen gibt Eisen", b.erz.eisen > 0 and b.tasche.is_empty())
	for i in 24: b.nimm(Beute.mach(1))
	ok("Tasche hoechstens 20", b.tasche.size() <= 20, b.tasche.size()); s.einsatz.an = "online"; ok("online ohne Ausruestung", k.voll() == 100 and b.wert("kraft") == 0); s.einsatz.an = ""
	s.xp = 60 * 9; ok("Talentpunkte je Level", b.frei() == s.stufe_xp() - 1 and b.frei() > 1, b.frei()); var f0: int = b.frei(); b.lerne("kraft"); ok("Talent gelernt", b.talent.kraft == 1 and b.frei() == f0 - 1)
	k.hat.sturm = true; b.erz = {"eisen": 9, "kristall": 9, "gold": 0}; k.hand = "sturm"; v0 = k.staerke(); ok("Waffe schmieden", b.schmiede("sturm") and k.staerke() > v0 * 1.1 and b.erz.eisen == 6, b.erz); ok("Pilz bauen", b.pilz() and b.pilze == 1); k.leben = 20; ok("Lavatrank heilt", b.brau() and k.leben == k.voll())
	s.sichern(); var b2 := Beute.new(s); ok("Beute wird gespeichert", b2.an.size() == b.an.size() and b2.stufe.get("sturm") == 1 and b2.talent.kraft == 1); b2.free(); ui.tasche(); await warte(0.2); ok("Tasche oeffnet", ui.menu != null); ui.los(); await warte(0.1); ok("Tasche schliesst", ui.menu == null)
	# Pilze und Erz
	s.hin(-342, -232, 0.0); await warte(0.4); k.nimm("faust"); var pz: int = w.pilze.size(); ok("Pilz aufgestellt", w.stelle_pilz() and w.pilze.size() == pz + 1 and b.pilze == 0); var P: Vector2 = w.pilze[-1].p; s.hin(P.x, P.y, 0.0); var hoch := 0.0
	for i in 90: await warte(0.017); hoch = maxf(hoch, s.me.y)
	ok("Sprungpilz wirft hoch", hoch > 8, hoch); var A: Dictionary = w.adern[0]; s.me.y = 0; s.hin(A.p.x, A.p.y + 2.2, PI); k.nimm("hammer"); var e0: int = b.erz[A.a]; for i in 3: s.hin(A.p.x, A.p.y + 2.2, PI); s.blick.x = PI; await warte(0.7); s.feuer(); k.druck(true); await warte(0.1); k.druck(false)
	await warte(0.5); ok("Erz abgebaut", b.erz[A.a] > e0, [A.a, b.erz[A.a] - e0]); var q: Dictionary = w.platten.filter(func(x: Dictionary) -> bool: return x.i % 3)[0]; s.hin(q.m.position.x, q.m.position.z); await warte(0.3); ok("Goldplatte gefunden", w.gefunden.size() == 1)
	var fest := []; for x: Dictionary in w.platten: if Geo.solid(x.m.position.x, x.m.position.z, 0.2): fest.append(x.i)
	ok("keine Goldplatte in der Wand", fest.is_empty(), fest)
func _schrein() -> void:
	var k: Kampf = s.kampf; var b: Beute = s.beute; var w: Welt = s.welt; var m: Macht = s.macht; var c: Cyber = s.cyber; var ui: Oberflaeche = s.ui; var g: Dictionary; var h0: float; var v0: float
	# Klangschreine
	for id: String in Welt.SCHREINE:
		var S: Dictionary = w.schrein[id]; s.hin(S.p.x, S.p.y + 2.0); await warte(0.2); ok("%s: Zuhoeren" % id, s.tat() == "Zuhören", s.tat()); s.benutzen(); if id == "trommel": await warte(8); ok("alle Toene vorgespielt", w.spiel.dran == 0)
		w.spiel.dran = 0; var frei := true
		for i: int in w.spiel.folge.duplicate(): var o: Vector2 = S.p + (S.steine[i].p - S.p).normalized() * 3.3; s.hin(o.x, o.y); await warte(0.12); frei = frei and s.tat() == "Berühren"; if s.tat() == "Berühren": s.benutzen()
		ok("%s geloest" % id, w.geloest.has(id) and frei); await warte(0.2)
	w.geloest = {"wind": true}; b.an = {}; b.talent.leben = 0; ok("Schrein gibt 20 Leben", k.voll() == 120, k.voll()); w.geloest = {}
func _gold() -> void:
	var k: Kampf = s.kampf; var b: Beute = s.beute; var w: Welt = s.welt; var m: Macht = s.macht; var c: Cyber = s.cyber; var ui: Oberflaeche = s.ui; var g: Dictionary; var h0: float; var v0: float
	# Goldmodus
	s.hin(-342, -232, 0.0); k.raeume(); k.nimm("faust"); m.kraft = 0; g = k.neuer(-342, -218, "block", 4000.0); g.art = "geist"; g.geist = func(_g: Dictionary, _d: float) -> void: pass
	k.verletze(g, 100, k._pos(g)); ok("Treffer laden die Kraft", m.kraft > 3, m.kraft); m.taste(); ok("ohne volle Kraft kein Gold", m.laedt <= 0); m.kraft = 100; v0 = k.staerke(); m.taste(); await warte(1.5); ok("Goldmodus an", m.an and k.staerke() > v0 * 1.9 and m.aura.visible)
	s.me.x = -342.0; s.me.z = -232.0; s.blick = Vector2(0, 0.24); await warte(0.6); _davor(g); h0 = g.hp; s.feuer(); k.druck(true); await warte(1.6); ok("Bassstrahl trifft", h0 - g.hp > 100 and m.rohr.visible, h0 - g.hp); k.druck(false); await warte(0.1); ok("Strahl aus", not m.rohr.visible); s.springen(); await warte(0.3); s.springen(); await warte(0.6); ok("Fliegen im Goldmodus", s.schwebt, s.me.y); m.t = 0.01; await warte(0.2); ok("Gold vorbei", not m.an and not s.schwebt and m.kraft == 0); await warte(2)
func _boss() -> void:
	var k: Kampf = s.kampf; var b: Beute = s.beute; var w: Welt = s.welt; var m: Macht = s.macht; var c: Cyber = s.cyber; var ui: Oberflaeche = s.ui; var g: Dictionary; var h0: float; var v0: float
	# Weltboss
	for id: String in Welt.BOSSE:
		k.raeume(); var o: Vector2 = Welt.BOSSE[id].ort; s.hin(o.x, o.y - 60); s.me.y = 0; await halte(0.3, k); print("LUFT ", s._p(), w.boss.keys(), s.einsatz.an, Geo.tief, w.tot, w.visible); ok("%s schlaeft" % id, w.boss.size() and not w.boss.wach); s.hin(o.x, o.y - 24); await halte(0.3, k); ok("%s wacht auf" % id, w.boss.wach); var B: Dictionary = w.boss; var gab := {}; var tr := 0.0
		for i in 900: var l0: float = k.leben; await get_tree().process_frame; tr += maxf(0, l0 - k.leben); k.leben = k.voll(); k.tot = 0; gab[B.tat] = true; if B.o == null: break
		ok("%s greift an" % id, gab.size() >= 3 and tr > 20, [gab.keys(), tr]); ok("%s bleibt im Gelaende" % id, Vector2(B.x, B.z).distance_to(o) < 70 and not Geo.solid(B.x, B.z, 0.3)); b.liegt.clear(); k.verletze(B, 1e6, k._pos(B)); await warte(0.2); ok("%s besiegt, Beute liegt da" % id, b.liegt.size() == Welt.BOSSE[id].zahl and w.boss.is_empty(), b.liegt.size())
func _cyber() -> void:
	var k: Kampf = s.kampf; var b: Beute = s.beute; var w: Welt = s.welt; var m: Macht = s.macht; var c: Cyber = s.cyber; var ui: Oberflaeche = s.ui; var g: Dictionary; var h0: float; var v0: float
	# Scanner
	k.raeume(); s.hin(-342, -232, 0.0); s.blick = Vector2(0, 0.05); g = k.neuer(-342, -222, "taktik", 500.0); g.st = 1e9; c.akku = 3; c.taste(); await halte(0.6, k); ok("Scan zeigt Gegner", c.bild.size() > 0 and c.ziel.get("art", "") == "crew", c.ziel.keys()); h0 = g.hp; c.taste(); await halte(0.2, k); ok("Kurzschluss", g.hp < h0 and c.akku < 2.2, [h0 - g.hp, c.akku]); k.raeume(); await warte(0.1)
	var au: Auto = s.neu("kombi", s.me.x, s.me.z + 14, 0.5); s.autos.append(au); await warte(0.1); s.me.a = 0; s.blick = Vector2(0, 0.05); c.an = 5; await warte(0.15); ok("Auto als Ziel", c.ziel.get("art", "") == "auto"); c.taste(); await warte(0.2); ok("Auto ueberladen", not is_instance_valid(au) or au.k > 0); c.an = 0.0
func _job() -> void:
	var k: Kampf = s.kampf; var b: Beute = s.beute; var w: Welt = s.welt; var m: Macht = s.macht; var c: Cyber = s.cyber; var ui: Oberflaeche = s.ui; var g: Dictionary; var h0: float; var v0: float
	# Zielbahn
	s.kampf.leben = k.voll(); s.einsatz.starte("ziel"); await warte(0.3); ok("Zielbahn laeuft", s.einsatz.an == "ziel")
	for i in 40: await warte(0.25); if s.dienst.scheiben.size(): var z: Dictionary = s.dienst.scheiben[0]; k._wirkung({art = "gegner", g = z, kopf = i % 2 == 0, p = k._pos(z)}, 60)
	ok("Punkte und Koepfe", s.dienst.punkte > s.dienst.kopf and s.dienst.kopf > 3, [s.dienst.punkte, s.dienst.kopf]); s.dienst.punkte = 33; s.einsatz.zeit = 59.9; b.liegt.clear(); await warte(0.4); ok("Rang und Beute", s.einsatz.an == "" and b.liegt.size() == 1, s.einsatz.an); await warte(1)
	# Taxi
	s.einsatz.starte("taxi"); await warte(0.4); var t: Auto = s.dienst.taxi; ok("Taxi steht bereit", s.auto == t)
	for i in 3:
		var o: Vector2 = s.dienst.ort; ok("Fahrgast %d an der Strasse" % (i + 1), Geo.P[Geo.near(o.x, o.y, true)].distance_to(o) < 1 and is_instance_valid(s.dienst.gast)); t.x = o.x; t.z = o.y; t.v = 0; await warte(0.2); ok("eingestiegen", s.dienst.phase == 1 and s.dienst.frist > 30, s.dienst.frist); o = s.dienst.ort; ok("Ziel erreichbar", Geo.route(t.pos(), o).size() > 2); t.x = o.x; t.z = o.y; t.v = 0; await warte(0.2)
	ok("Taxi fertig", s.einsatz.an == "" and s.dienst.verdient > 90, s.dienst.verdient); if s.auto: s.benutzen()
	await warte(1)
func _heli() -> void:
	var k: Kampf = s.kampf; var b: Beute = s.beute; var w: Welt = s.welt; var m: Macht = s.macht; var c: Cyber = s.cyber; var ui: Oberflaeche = s.ui; var g: Dictionary; var h0: float; var v0: float
	# Hubschrauber
	s.hin(-342, -232, 0.0); s.alarm = 2.9; for i in 600: s.alarm = maxf(s.alarm, 2.5); await halte(0.017, k)
	ok("Hubschrauber sucht", s.dienst.heli != null and s.dienst.gesehen > 0, s.dienst.hp.distance_to(s._p3_abs())); s.alarm = 0; s._ruhe(); await warte(12); ok("und fliegt ab", s.dienst.heli == null)
func _duell() -> void:
	var k: Kampf = s.kampf; var b: Beute = s.beute; var w: Welt = s.welt; var m: Macht = s.macht; var c: Cyber = s.cyber; var ui: Oberflaeche = s.ui; var g: Dictionary; var h0: float; var v0: float
	# Himmelsduell
	k.leben = k.voll(); s.einsatz.starte("himmel"); await halte(0.5, k); ok("Duell in der Luft", s.schwebt and w.rivale.size() and k.hand == "kraft", s.me.y); var ml := 1e9; var sch := 0.0
	for i in 900: var l0: float = k.leben; await get_tree().process_frame; sch += maxf(0, l0 - k.leben); k.leben = k.voll(); k.tot = 0; if w.rivale.size(): ml = minf(ml, k._pos(w.rivale).distance_to(s._p3_abs()))
	ok("Rivale kaempft", sch > 10 and ml < 25, [sch, ml]); k.verletze(w.rivale, 1e6, Vector3.ZERO); await warte(0.4); ok("Rivale besiegt", s.einsatz.an == "", s.einsatz.an)
