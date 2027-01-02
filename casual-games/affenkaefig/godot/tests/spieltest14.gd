extends Node
# Vierzehnter Teil: 100.000 Einwohner. probe=test14
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.3); s.ui.los(); s.vulkan.naechste = 1e9; var v: Einwohner = s.einwohner
	ok("100.000 verteilt", v.ab[-1] == 100000 and v.ab[0] == 0 and v.ab.size() == v.ort.size() + 1, [v.ab[-1], v.ort.size()]); var hoch := 0; var steigt := true; 
	for i in v.ort.size(): hoch = maxi(hoch, v.ab[i + 1] - v.ab[i]); steigt = steigt and v.ab[i + 1] >= v.ab[i]
	ok("jede Nummer genau einmal, kein Nest ueberfuellt", steigt and hoch < 120, hoch); var je := {}; for o: Array in [["Festival", Vector2(-40, 0), 350.0], ["Marktplatz", Vector2(-2060, -968), 350.0], ["Bahnhof", Vector2(-1449, -640), 350.0], ["Wald", Vector2(-3300, -4000), 350.0]]:
		je[o[0]] = 0; for i in v.ort.size(): if v.ort[i].distance_to(o[1]) < o[2]: je[o[0]] += v.ab[i + 1] - v.ab[i]
	ok("am Festival und in der Stadt ist viel los", je.Festival > 5000 and je.Marktplatz > 1500 and je.Bahnhof > 700, je)
	# zwei Rechner, dieselbe Uhrzeit: gleiche Leute, gleicher Ort, gleiche Taetigkeit
	var z := Einwohner.new(s); var gleich := true; var anders := 0; var tun := {}; var im_haus := 0; var punkte := 0; var us := 0; var zahl := 0; var lang := 0.0; var arten := []; arten.resize(Einwohner.FORMEN.size()); arten.fill(0); var wasser := 0
	for k in 260:
		var nest := (k * 7919 + 13) % v.ort.size(); var a0 := Time.get_ticks_usec(); var A := v.plane(nest); us += Time.get_ticks_usec() - a0; var B := z.plane(nest); gleich = gleich and A.size() == B.size() and A.size() == v.ab[nest + 1] - v.ab[nest]
		for j in A.size():
			var e: Dictionary = A[j]; var f: Dictionary = B[j]; zahl += 1; arten[e.f] += 1; lang += e.zt[-1]
			for t: float in [1.798e9, 1.798e9 + 37.3]: e.k = Einwohner.stueck(e, t); f.k = Einwohner.stueck(f, t); gleich = gleich and e.i == f.i and e.k == f.k and Einwohner.wo(e, t) == Einwohner.wo(f, t); tun[e.tu[e.k]] = 1
			for x in e.a.size(): punkte += 1; im_haus += int(Geo.solid(e.a[x].x, e.a[x].z, 0)); wasser += int(Geo.water(e.a[x].x, e.a[x].z)); if x: anders += int(e.a[x].distance_to(e.b[x - 1]) > 0.02)
	ok("zwei Rechner sehen dasselbe", gleich and zahl > 800, zahl); ok("Runden ohne Spruenge", anders == 0, anders); ok("kaum jemand in Waenden oder im Wasser", im_haus < punkte * 0.01 and wasser < punkte * 0.02, "%d und %d von %d Punkten" % [im_haus, wasser, punkte])
	ok("viele verschiedene Taetigkeiten", tun.size() >= 30, tun.size()); ok("alle Gestalten kommen vor", arten[0] > zahl * 0.06 and arten.slice(1).min() > zahl * 0.03, arten); ok("Planung ist billig", us / float(zahl) < 400, "%.0f Mikrosekunden je Person, Runde im Mittel %.0f s" % [us / float(zahl), lang / zahl]); z.free()
	# in der Welt
	for o: Array in [["Marktplatz", -2060, -968], ["Festival", 0, 70]]:
		s.hin(o[1], o[2], 0); await warte(4.0); var da := 0; var P: Vector2 = s._p(); for e: Dictionary in v.wer.values(): var p := Einwohner.wo(e, v.t); da += int(Vector2(p.x, p.z).distance_to(P) < v.weit)
		ok(o[0] + ": Menge ringsum", da > 250 and v.bauen.is_empty(), "%d in Sicht, %d gerechnet, %d offen" % [da, v.wer.size(), v.bauen.size()]); ok(o[0] + ": nahe als volle Figuren", s.leute.size() >= 8 and s.leute.size() <= v.viele, s.leute.size())
		var a := Time.get_ticks_usec(); for i in 240: v.tick(1 / 60.0, P)
		ok(o[0] + ": wenig Rechenzeit", (Time.get_ticks_usec() - a) / 240.0 < 2500, "%.2f ms je Bild" % ((Time.get_ticks_usec() - a) / 240000.0))
	var weit := 0.0; var gr := 0.0; var vor := {}; for i in 300: # gleiten ohne zu springen
		await get_tree().process_frame; for p: Dictionary in s.leute: if vor.has(p.e.i) and p.fly <= 0: gr = maxf(gr, vor[p.e.i].distance_to(p.o.position)); weit += vor[p.e.i].distance_to(p.o.position)
		vor.clear(); for p: Dictionary in s.leute: vor[p.e.i] = p.o.position
	ok("gehen ohne Spruenge", weit > 5 and gr < 0.4, "%.0f m zusammen, hoechstens %.2f m je Bild" % [weit, gr])
	var p: Dictionary = s.leute[0]; var e: Dictionary = p.e; v.fern(e.i, 0, Vector3(p.x - 1, 0, p.z)); await warte(0.5); ok("umgeworfen", p.fly > 0 and p.y > 0.3, p.y); await warte(2.4); ok("steht auf und geht zurueck", p.fly <= 0 and p.ab); await warte(6); var q := Einwohner.wo(e, v.t); ok("macht dort weiter, wo alle ihn sehen", not e.voll or Vector2(q.x - p.x, q.z - p.z).length() < 0.9, Vector2(q.x - p.x, q.z - p.z).length())
	var viele: int = v.wer.size(); s.hin(-2060, -968); await warte(3.0); var alt := 0; for m: Dictionary in v.wer.values(): alt += int(Vector2(m.a[0].x, m.a[0].z).distance_to(Vector2(0, 70)) < 200)
	ok("zurueckgelassene Felder sind weg", alt == 0 and viele > 0, alt)
	v.versatz = 0; var b0: int = v.bis; v.t += 500; await warte(0.2); ok("Zeitsprung wird nachgeholt", v.bis > b0 + 1900 and v.faellig.size() > 10)
	print("ERGEBNIS Teil 14: ", n - schlecht, " von ", n); get_tree().quit(1 if schlecht else 0)
