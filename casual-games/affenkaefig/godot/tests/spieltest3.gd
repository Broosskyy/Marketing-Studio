extends Node
# Dritter Teil: Kaefigkampf und Kraftflug. godot --headless --path . --fixed-fps 60 -- probe=test3
var s: Node; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func stell(k: Kaefig, l: float) -> void: # beide ruhig in Reichweite
	for i in 2: var p: Dictionary = k.K[i]; p.x = (i - 0.5) * l; p.y = 0.0; p.vx = 0.0; p.vy = 0.0; p.starr = 0.0; p.boden = 0.0; p.tat = ""; p.traf = false; p.block = false; p.will = 0.0; p.kombo = 0; p.folge = ""; p.hp = p.max
	k.K[1].denk = 99.0; k.st = 0.0; k.druck.clear()
func _ready() -> void:
	s = get_parent(); s.himmel.uhr = 60; await warte(0.5); var ui: Oberflaeche = s.ui; var k: Kaefig = s.kaefig; ui.los()
	s.hin(Kaefig.ORT.x, 73.5); await warte(0.3); ok("Start am Kaefig", s.tat() == "Start", s.tat()); s.benutzen(); await warte(0.2); ok("Kampf beginnt", k.an and k.K.size() == 2 and k.phase == "ansage"); await warte(1.8); ok("Runde laeuft", k.phase == "kampf")
	ok("Karte ist im Kampf weg", not ui.mini.visible)
	var P := func() -> Dictionary: return k.K[0]
	var G := func() -> Dictionary: return k.K[1]
	# Jeder Angriff ueber die echten Knoepfe
	stell(k, 1.4); s.feuer(); await warte(0.5); ok("Schlag trifft", G.call().hp < G.call().max, "%.0f" % (G.call().max - G.call().hp)); var a: float = G.call().hp
	stell(k, 1.3)
	for i in 3: s.feuer(); await warte(0.34)
	await warte(0.4); ok("Dreier-Kombo wirft um", G.call().max - G.call().hp > a * 0.0 + 20, "%.0f Schaden" % (G.call().max - G.call().hp))
	stell(k, 1.6); k.taste("tritt"); await warte(0.7); ok("Tritt trifft", G.call().hp < G.call().max)
	stell(k, 1.5); s.springen(); await warte(0.15); ok("Sprung", P.call().y > 0.3, "%.1f m" % P.call().y); s.feuer(); await warte(0.5); ok("Sprungtritt trifft", G.call().hp < G.call().max)
	stell(k, 1.4); G.call().block = true; s.feuer(); await warte(0.4); var b: float = G.call().max - G.call().hp; ok("Block haelt ab", b > 0 and b < 2, "%.1f" % b)
	stell(k, 1.4); P.call().kraft = 0.0; G.call().block = true; var gx: float = G.call().x; ok("Wurf wird angeboten", s.tat() == "Wurf"); s.benutzen(); await warte(0.9); ok("Wurf geht durch den Block und nach hinten", G.call().max - G.call().hp > 12 and G.call().x < gx - 1, [G.call().max - G.call().hp, gx, G.call().x])
	stell(k, 5.0); P.call().kraft = 0.0; s.benutzen(); await warte(0.4); ok("Spezial nur mit Kraft", P.call().tat == ""); P.call().kraft = 100.0; ok("Spezial wird angeboten", s.tat() == "Spezial"); s.benutzen(); await warte(1.4); ok("Energiestrahl trifft weit", G.call().max - G.call().hp > 25 and P.call().kraft < 60, "%.0f" % (G.call().max - G.call().hp))
	# Laufen, Rand, Durchdringen
	stell(k, 4.0); ui.knueppel = {an = true, id = 5, start = Vector2.ZERO, jetzt = Vector2(90, 0)}; await warte(2.5); ok("Nicht durch den Gegner", P.call().x < G.call().x and absf(P.call().x - G.call().x) > 0.9 and G.call().x <= Kaefig.RAND, "%.1f / %.1f" % [P.call().x, G.call().x]); ui.knueppel.jetzt = Vector2(-90, 0); await warte(3); ok("Am Kaefigrand ist Schluss", P.call().x >= -Kaefig.RAND, "%.1f" % P.call().x); ui.knueppel.an = false
	# Der Gegner greift selbst an
	stell(k, 2.0); G.call().denk = 0.0; await warte(6); ok("Gegner greift an", P.call().hp < P.call().max or k.phase != "kampf", "%.0f" % P.call().hp)
	# Alle vier Gegner besiegen
	var geld: int = s.bananen; var stufen := {}; var bilder := 0
	while k.an and bilder < 9000:
		stufen[k.stufe] = true; if k.phase == "kampf": k.K[0].hp = k.K[0].max; k.K[1].hp = 0.0
		await get_tree().process_frame; bilder += 1
	ok("Alle sechs Gegner geschlagen", stufen.size() == 6 and not k.an, stufen.size()); ok("Belohnung", s.bananen >= geld + 200, s.bananen - geld); await warte(0.3); ok("Wieder draussen", s.affe.visible and s.einsatz.an == "" and s._p().distance_to(Kaefig.ORT) > 9, s.einsatz.an); ok("Karte wieder da", ui.mini.visible)
	# Niederlage
	s.einsatz.starte("kaefig"); bilder = 0
	while k.an and bilder < 3000:
		if k.phase == "kampf": k.K[0].hp = 0.0
		await get_tree().process_frame; bilder += 1
	ok("Niederlage beendet sauber", not k.an and s.einsatz.an == ""); await warte(0.3)
	# Kaefig ist draussen fest
	var drin := 0
	for i in 12: var w := i * TAU / 12; s.hin(Kaefig.ORT.x + sin(w) * 14, Kaefig.ORT.y + cos(w) * 14); s.blick.x = w + PI; ui.knueppel = {an = true, id = 5, start = Vector2.ZERO, jetzt = Vector2(0, -90)}; await warte(1.6); drin += int(s._p().distance_to(Kaefig.ORT) < 8)
	ui.knueppel.an = false; ok("Nicht durch die Gitter", drin == 0, drin)
	# Kraftflug
	s.hin(0, 100, 0); s.kampf.hat.kraft = true; s.kampf.nimm("kraft"); await warte(0.2); s.springen(); await warte(0.2); s.springen(); ok("Kraftflug an", s.schwebt); s.blick = Vector2(0, -0.4); ui.knueppel = {an = true, id = 5, start = Vector2.ZERO, jetzt = Vector2(0, -90)}; var p0: Vector2 = s._p(); await warte(3); ok("Fliegt schnell und hoch", s.me.y > 25 and s._p().distance_to(p0) > 45, "%.0f m hoch, %.0f m weit" % [s.me.y, s._p().distance_to(p0)]); ok("Aura leuchtet", s.aura.visible)
	ui.knueppel.an = false; await warte(1.5); var y: float = s.me.y; await warte(1.5); ok("Schwebt still", absf(s.me.y - y) < 1, "%.1f" % (s.me.y - y)); s.springen(); ok("Kraftflug aus", not s.schwebt)
	for i in 40: if s.me.y > 0: await warte(1)
	ok("Gleitet zu Boden", s.me.y == 0 and s.kampf.leben > 90)
	s.springen(); await warte(0.2); s.springen(); s.blick = Vector2(0, -0.4); ui.knueppel.an = true; await warte(2); s.blick.y = 1.2; await warte(4); ui.knueppel.an = false; await warte(1); ok("Landet im Sinkflug", not s.schwebt and s.me.y < 1, "%.1f" % s.me.y); s.kampf.nimm("faust")
	print("%d Pruefungen, %d Fehler" % [n, schlecht]); get_tree().quit(1 if schlecht else 0)
