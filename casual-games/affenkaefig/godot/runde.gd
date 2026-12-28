class_name Runde extends RefCounted
# Battle Royale gegen echte Leute. Kreis, Leben und Kisten fuehrt der Server, hier steht nur, was man davon sieht. Laeuft als Einsatz "online".
const KISTEN_MITTE := 20.0
var s: Node; var z: Netz; var warte: Array = []; var zeit := -1.0; var laeuft := false; var dabei := false; var lebt := {}; var gestartet := 0; var abschuesse := 0; var naechste := 0.0; var welle := 0; var sperre := 0.0
func _init(spiel: Node, netz: Netz) -> void: s = spiel; z = netz
func angemeldet() -> bool: return z.id in warte
func melde() -> void: # an- oder abmelden, mitten in der Runde aufgeben
	var an := not (dabei or angemeldet()); z._sag({t = "royal", an = an})
	if dabei: s.einsatz.ende(false, "Du hast aufgegeben"); dabei = false
	elif an and laeuft: s.ui.toast("Es läuft gerade eine Runde. Du bist bei der nächsten dabei")
func knopf() -> String: return "Royale aufgeben" if dabei else "Royale abmelden" if angemeldet() else "Royale mitmachen"
func feind(g: Dictionary) -> bool: return dabei and lebt.has(g.id) and not g.aus
func zeile() -> String:
	if dabei: return ""
	if laeuft: return "Royale: noch %d" % lebt.size()
	if warte.is_empty(): return ""
	return "Royale startet in %d s  ·  %d dabei" % [ceili(zeit), warte.size()] if zeit >= 0 else "Royale: %d wartet" % warte.size() if warte.size() == 1 else "Royale: %d warten" % warte.size()
func leer() -> void:
	if dabei: dabei = false; s.einsatz.ende(false, "Verbindung verloren")
	warte = []; zeit = -1; laeuft = false; lebt.clear(); _wand(false)
func _wand(an: bool) -> void: s.einsatz.sturm.visible = an

func lies(m: Dictionary) -> void:
	match m.t:
		"rw":
			var alt := warte.size(); warte = (m.l as Array).map(func(i: float) -> int: return int(i)); zeit = float(m.in)
			if alt == 0 and warte.size() == 1 and not angemeldet(): s.ui.toast("Jemand will Royale spielen. Mach mit: Menü oder " + s.ui.E.name_("rufen") if not s.ui.touch else "Jemand will Royale spielen. Mach mit: Menü, dann „Rufen, Duell, Royale“")
		"rs": _los(m)
		"rl": laeuft = true; _setz_kreis(m.k); _wer(m.l); _wand(true)
		"rk":
			var k: Dictionary = s.einsatz.kreis; if not laeuft: return
			k.sr = float(m.r); k.zr = float(m.zr); naechste = float(m.in); if int(m.w) > welle and dabei: s.ui.toast("Der Bass-Sturm zieht zu")
			welle = int(m.w)
		"kiste":
			for k: Dictionary in s.kampf.kisten.duplicate():
				if k.get("nr", -1) != int(m.i): continue
				if int(m.von) == z.id: s.kampf.oeffne(k); s.kampf.schild = float(m.s)
				else: k.o.queue_free(); s.kampf.kisten.erase(k)
		"re": _aus(m)
func _wer(l: Array) -> void: lebt.clear(); for i: float in l: lebt[int(i)] = true
func _setz_kreis(k: Array) -> void: s.einsatz.kreis = {c = Vector2(k[0], k[1]), r = float(k[2]), sr = float(k[2]), zr = float(k[3])}
func _los(m: Dictionary) -> void:
	laeuft = true; warte = []; zeit = -1; welle = 0; naechste = 25; _wer(m.l); gestartet = lebt.size(); abschuesse = 0
	if not lebt.has(z.id):
		if s.einsatz.an != "royale": _setz_kreis(m.k); _wand(true)
		return
	if s.kaefig.an or Geo.tief: z._sag({t = "royal", an = false}); s.ui.toast("Die Royale-Runde ist ohne dich gestartet"); return
	if s.einsatz.an: s.einsatz.ende(false, "Die Royale-Runde startet")
	if s.ui.gross: s.ui.karte_zu()
	if s.ui.funk_feld: s.ui.funk()
	if s.auto: s._aussteigen()
	dabei = true; _setz_kreis(m.k); var e: Einsatz = s.einsatz; var c: Vector2 = e.kreis.c; var nr: int = (m.l as Array).find(float(z.id)); var a := TAU * nr / gestartet; var k: Kampf = s.kampf
	k.raeume(); s.bau.leeren(); s.mit = false; e.an = "online"; e.merk = k.hat; k.hat = {"faust": true, "hammer": true, "bauen": true}; k.nimm("hammer"); k.stoff = 30; k.muni = 60; k.leben = 100; k.schild = 0; k.tot = 0; s.alarm = 0; s._ruhe(); s.setz_ziel(null)
	s.hin(c.x + sin(a) * 90, c.y + cos(a) * 90, a + PI); s.me.y = 150.0; s.me.vy = 0; _wand(true); s.ui.hinweis = 0.0; s.ton.fx("drop"); s.ui.gross_text("ROYALE ONLINE", "%d Affen. Lande bei einer Kiste und hol dir Waffen" % gestartet)
	for i in int(m.kisten): var p := kistenort(int(m.saat), i, c); k.kiste(p.x, p.y); k.kisten[-1].nr = i
static func kistenort(saat: int, i: int, c: Vector2) -> Vector2: # bei allen gleich, darum nur feste Hindernisse und je Kiste eigener Zufall
	var w := RandomNumberGenerator.new(); w.seed = saat + i * 7919
	for v in 40:
		var a := w.randf() * TAU; var p := c + Vector2(sin(a), cos(a)) * w.randf_range(KISTEN_MITTE, 235); if Geo.water(p.x, p.y) or Geo.solid(p.x, p.y, 0): continue
		if [Vector2(1.2, 0), Vector2(-1.2, 0), Vector2(0, 1.2), Vector2(0, -1.2)].all(func(d: Vector2) -> bool: return not Geo.solid(p.x + d.x, p.y + d.y, 0)): return p
	return c
func oeffne(k: Dictionary) -> void:
	if sperre > 0: return
	sperre = 0.75; z._sag({t = "kiste", i = k.nr})
func raus(i: int, platz: int) -> void: # jemand ist ausgeschieden
	lebt.erase(i); if i == z.id and dabei: dabei = false; s.einsatz.ende(false, "Platz %d von %d  ·  %d gebonkt" % [platz, gestartet, abschuesse])
func _aus(m: Dictionary) -> void:
	laeuft = false; lebt.clear(); var wer := int(m.sieger)
	if dabei: dabei = false; s.einsatz.ende(wer == z.id); if wer == z.id: s.ui.gross_text("LETZTER AFFE", "Du hast gewonnen  ·  %d gebonkt" % abschuesse)
	elif s.einsatz.an != "royale": _wand(false); s.ui.toast("%s gewinnt die Royale-Runde" % z.andere.get(wer, {}).get("name", "Niemand"))
func tick(dt: float) -> void:
	sperre -= dt; if zeit >= 0: zeit = maxf(0, zeit - dt)
	if not laeuft: return
	naechste = maxf(0, naechste - dt); var e: Einsatz = s.einsatz; if e.an == "royale": return
	var k := e.kreis; k.r = lerpf(k.r, k.get("sr", k.r), minf(1, dt * 3)); e.zeig_sturm(); if not dabei: return
	var P: Vector2 = s._p(); e.text = "Noch %d Affen  ·  %s" % [lebt.size(), "ZURÜCK IN DEN KREIS" if P.distance_to(k.c) > k.r else "%d gebonkt  ·  Sturm in %s" % [abschuesse, Einsatz.mmss(naechste)]]
