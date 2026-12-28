extends Node
# Zwoelfter Teil: Steuerung und Oberflaeche. Tastenbelegung, Rennen, Zielen, Touch, Linkshaender, Menue in allen Groessen. probe=test12
var s: Node; var u: Oberflaeche; var n := 0; var schlecht := 0
func ok(t: String, v: bool, d = "") -> void: n += 1; schlecht += 0 if v else 1; print(("ok   " if v else "FEHLT "), t, "  ", d)
func warte(sek: float) -> void: for i in int(sek * 60): await get_tree().process_frame
func taste(k: Key, an: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = an; Input.parse_input_event(e); Input.flush_buffered_events()
func tipp(id: int, p: Vector2, an: bool) -> void: var e := InputEventScreenTouch.new(); e.index = id; e.pressed = an; e.position = p; u._input(e)
func zieh(id: int, p: Vector2, d: Vector2) -> void: var e := InputEventScreenDrag.new(); e.index = id; e.position = p; e.relative = d; u._input(e)
func maus(k: MouseButton, an: bool) -> void: var e := InputEventMouseButton.new(); e.button_index = k; e.pressed = an; e.position = u.size * Vector2(0.5, 0.45); u._input(e)
func weg(sek: float) -> float: var a: Vector2 = s._p(); await warte(sek); return a.distance_to(s._p())
func _ready() -> void:
	s = get_parent(); u = s.ui; s.himmel.uhr = 60; await warte(0.5); u.los(); u.modus(false); u.E.zurueck(); s.vulkan.naechste = 1e9; s.hin(-342, -190, 0.0); await warte(0.3); await _pc(); await _touch(); await _menue(); u.E.zurueck(); print("FERTIG %d/%d" % [n - schlecht, n]); get_tree().quit()
func _pc() -> void:
	taste(KEY_W, true); await warte(0.5); var a: float = await weg(1.0); taste(KEY_SHIFT, true); await warte(0.5); var b: float = await weg(1.0); taste(KEY_SHIFT, false); taste(KEY_W, false); ok("Umschalt rennt", b > a * 1.35 and b < a * 1.65, [a, b]); await warte(0.5)
	ok("Taste neu belegt", u.E.belege("vor", KEY_Z)); taste(KEY_W, true); a = await weg(0.6); taste(KEY_W, false); await warte(0.3); taste(KEY_Z, true); b = await weg(0.6); taste(KEY_Z, false); ok("neue Taste laeuft, alte nicht", a < 0.3 and b > 2, [a, b]); u.E.belege("vor", KEY_E); ok("doppelte Tasten tauschen", u.E.t.nutzen == KEY_Z and u.E.t.vor == KEY_E); ok("Esc bleibt fest", not u.E.belege("vor", KEY_ESCAPE)); var e2 := Einstellung.new(s.stand); ok("Belegung wird gespeichert", e2.t.vor == KEY_E); u.E.zurueck(); ok("zuruecksetzen", u.E.t.vor == KEY_W and u.E.t.nutzen == KEY_E); await warte(0.4)
	taste(KEY_X, true); taste(KEY_X, false); a = await weg(1.0); ok("laeuft von allein", u.fest and a > 5, a); taste(KEY_S, true); await warte(0.1); taste(KEY_S, false); await warte(0.5); ok("Taste beendet es", not u.fest)
	s.kampf.hat.sturm = true; s.kampf.nimm("sturm"); await warte(0.6); var f0: float = s.cam.fov; maus(MOUSE_BUTTON_RIGHT, true); await warte(0.8); ok("rechte Maustaste zielt", u.zielt and s.cam.fov < f0 * 0.8, [f0, s.cam.fov]); var x0: float = s.blick.x; u.dreh(Vector2(100, 0), 1.0); var lang: float = absf(s.blick.x - x0); maus(MOUSE_BUTTON_RIGHT, false); x0 = s.blick.x; u.dreh(Vector2(100, 0), 1.0); ok("beim Zielen langsamer", absf(lang / absf(s.blick.x - x0) - 0.6) < 0.05, lang); await warte(0.8); ok("losgelassen", not u.zielt and absf(s.cam.fov - f0) < 2)
	u.E.w.umgekehrt = true; var y0: float = s.blick.y; u.dreh(Vector2(0, 20), 1.0); ok("umgekehrt", s.blick.y < y0); u.E.w.umgekehrt = false
	for a_: String in ["", "kombi", "heli", "plane", "mech"]:
		var c: Auto = null
		if a_: c = s.neu(a_, s.me.x, s.me.z, 0.0); s._einsteigen(c)
		ok("Tastenhilfe " + (a_ if a_ else "zu Fuss"), u.hilfe(c).size() >= 4 and u.hilfe(c).all(func(h: Array) -> bool: return h.size() == 2 and h[0] != "" and h[1] != "")); await warte(0.1)
		if c: s._aussteigen(); s.autos.erase(c); c.queue_free(); await warte(0.1)
	s.me.y = 0.0; s.hin(-342, -190, 0.0); await warte(0.2)
func _touch() -> void:
	u.modus(true); s.kampf.nimm("faust"); await warte(0.4); var m := Vector2(u.size.x * 0.2, u.size.y * 0.75); tipp(1, m, true); zieh(1, m - Vector2(0, 70), Vector2(0, -70)); await warte(0.5); var a: float = await weg(0.8); ok("Stick laeuft", a > 4 and not u.rennt(), a); zieh(1, m - Vector2(0, 116), Vector2(0, -46)); await warte(0.4); var b: float = await weg(0.8); ok("ganz durchgedrueckt rennt", u.rennt() and b > a * 1.3, [a, b])
	for i in 6: zieh(1, m - Vector2(0, 116 + i * 30), Vector2(0, -30))
	tipp(1, m, false); ok("weit gezogen: laeuft weiter", u.fest); a = await weg(0.6); ok("und zwar wirklich", a > 5, a); tipp(1, m, true); tipp(1, m, false); await warte(0.6); a = await weg(0.4); ok("antippen haelt an", not u.fest and a < 0.3, a)
	var kn: Dictionary = u.knopf; var x0: float = s.blick.x; tipp(2, kn.sprung.mitte, true); zieh(2, kn.sprung.mitte + Vector2(40, 0), Vector2(40, 0)); tipp(2, kn.sprung.mitte, false); ok("vom Sprungknopf aus umsehen", absf(s.blick.x - x0) > 0.1 and s.me.vy > 0); await warte(1.2)
	var p := Vector2(u.size.x * 0.52, u.size.y * 0.4); tipp(3, p, true); tipp(4, p + Vector2(60, 0), true); x0 = s.blick.x; zieh(4, p + Vector2(160, 0), Vector2(100, 0)); ok("zwei Finger holen naeher", u.E.w.weite < 0.75 and s.blick.x == x0, u.E.w.weite); tipp(4, p, false); tipp(3, p, false); ok("und bleiben gemerkt", s.stand.get_value("k", "weite") < 0.75 and u.zwei.is_empty()); u.E.setze("weite", 1.0)
	s.kampf.nimm("sturm"); s.kampf.mag.sturm = 12; await warte(0.3); ok("Zielen und Laden da", kn.zielen.visible and kn.laden.visible); tipp(5, kn.zielen.mitte, true); tipp(5, kn.zielen.mitte, false); await warte(0.2); ok("Zielknopf rastet ein", u.zielt); tipp(5, kn.laden.mitte, true); tipp(5, kn.laden.mitte, false); await warte(2.2); ok("Ladeknopf laedt", s.kampf.mag.sturm == 30, s.kampf.mag.sturm); tipp(5, kn.zielen.mitte, true); tipp(5, kn.zielen.mitte, false)
	s.kampf.raeume(); s.blick = Vector2(0, 0.1); await warte(0.6); var c: Vector3 = s.cam.global_position; var d: Vector3 = -s.cam.global_basis.z; var g: Dictionary = s.kampf.neuer(c.x + d.x * 18, c.z + d.z * 18, "block", 900.0); g.art = "geist"; g.geist = func(_g: Dictionary, _d: float) -> void: pass
	s.blick.x += 0.0; var r: Vector3 = Kampf._pos(g) + Vector3(0, 1.15, 0) - c; s.blick.y += clampf(d.normalized().angle_to(r.normalized()), 0, 0.3) * signf(d.y / d.length() - r.y / r.length()); await warte(0.4); var mg: int = s.kampf.mag.sturm; ok("ohne Schalter schiesst nichts", mg == 30, mg); u.E.w.autofeuer = true; await warte(1.0); ok("schiesst von allein", s.kampf.mag.sturm < mg and g.hp < 900, [s.kampf.mag.sturm, g.hp, s.kampf.im_visier()]); s.kampf.raeume(); await warte(0.4); mg = s.kampf.mag.sturm; await warte(0.6); ok("hoert von allein auf", s.kampf.mag.sturm == mg and not s.kampf.gedrueckt); u.E.w.autofeuer = false
	u.E.w.links = true; u._ordnen(); ok("Linkshaender: Knoepfe links", kn.sprung.mitte.x < u.size.x * 0.4); m = Vector2(u.size.x * 0.8, u.size.y * 0.75); tipp(6, m, true); ok("und der Stick rechts", u.knueppel.an); tipp(6, m, false); u.E.w.links = false; u._ordnen()
	var hatte: Dictionary = s.kampf.hat.duplicate(); for w: String in Kampf.REIHE: s.kampf.hat[w] = true
	for gr: Vector2i in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(1024, 768), Vector2i(360, 640), Vector2i(640, 360), Vector2i(800, 480)]:
		get_window().size = gr; await warte(0.3); var alle := kn.keys().filter(func(k: String) -> bool: return kn[k].visible); var gut := true; var eng := ""
		for k: String in alle:
			var q: Oberflaeche.Rund = kn[k]; if not Rect2(Vector2.ZERO, u.size).encloses(Rect2(q.mitte - Vector2.ONE * q.r, Vector2.ONE * q.r * 2)): gut = false; eng += k + " ragt raus "
			for k2: String in alle: if k2 != k and kn[k2].mitte.distance_to(q.mitte) < q.r + kn[k2].r - 2: gut = false; eng += k + "/" + k2 + " "
			for i in u.anzeige.waffen().size(): if u.anzeige.platz(i, u.anzeige.waffen().size()).grow(q.r * 0.9).has_point(q.mitte): gut = false; eng += k + " auf Waffe "
		ok("Knoepfe frei bei %s" % gr, gut, eng)
	s.kampf.hat = hatte; u.modus(false)
func _menue() -> void:
	for t: bool in [false, true]:
		for gr: Vector2i in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(1280, 720)]:
			u.modus(t); get_window().size = gr; await warte(0.15); u.menue(); await warte(0.1); var gut := true; var wo := ""
			for r: Array in Menue.REITER: u.menu.wechsle(r[0]); await warte(0.08); var k: Control = u.menu.inhalt; if k.size.x > u.menu.rolle.size.x + 1 or u.menu.rolle.get_global_rect().end.x > u.size.x + 1 or u.menu.rolle.size.y < 150: gut = false; wo += "%s %s in %s  " % [r[0], k.size, u.menu.rolle.size]
			ok("Menue passt bei %s %s" % [gr, "Touch" if t else "PC"], gut, wo); u.los()
	u.modus(false); u.menue(); u.menu.wechsle("steuerung"); await warte(0.1); u.menu.warte = "sprung"; var e := InputEventKey.new(); e.keycode = KEY_J; e.pressed = true; u._input(e); ok("Belegen im Menue", u.E.t.sprung == KEY_J and u.menu != null and u.menu.warte == ""); u.menu.stelle("maus", 1.5); ok("Regler wirkt", u.E.w.maus == 1.5); e = InputEventKey.new(); e.keycode = KEY_ESCAPE; e.pressed = true; u._input(e); ok("Esc schliesst", u.menu == null); Menue.seite = "spielen"
