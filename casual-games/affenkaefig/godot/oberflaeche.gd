class_name Oberflaeche extends Control
# Anzeigen, Touch-Steuerung, Karte und Menue. Laeuft im Browser, als App und am PC gleich.
var spiel: Node; var stand := 0.0; var bremse := false; var rot := 0.0; var anzeige := Anzeige.new(); var schrift: Font
var mini := MiniKarte.new(); var knopf := {}; var texte := {}; var knueppel := {an = false, id = 0, start = Vector2.ZERO, jetzt = Vector2.ZERO}; var blickId := 0; var blick_an := false; var maus_zieht := false; var maus_weg := 0.0; var hinweis := 0.0; var menu: Control; var gross: Control; var touch := false; var lade_feld: Control; var balken := ProgressBar.new(); var plan: ImageTexture
var E: Einstellung; var rand := Vector4.ZERO; var fest := false; var zielt := false; var sperre_war := false; var autodruck := false; var zwei := {}; var tipp_t := 0.0
const HUB := 95.0; const LEER := -999999 # Fingernummern koennen am iPhone auch negativ sein
const DUNKEL := Color(0.078, 0.047, 0.07, 0.72)
func _init() -> void: set_anchors_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; schrift = load("res://schrift/bowlby.woff2")
static func kasten(c: Color, r := 14, rand := 12.0) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(r); s.content_margin_left = rand; s.content_margin_right = rand; s.content_margin_top = rand * 0.6; s.content_margin_bottom = rand * 0.6; return s
func text(t: String, gr := 26, c := Color("#f6efe4"), titel := false) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", gr); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.65)); l.add_theme_constant_override("outline_size", 6); l.mouse_filter = MOUSE_FILTER_IGNORE
	if titel: l.add_theme_font_override("font", schrift)
	return l
func taste(t: String, f: Callable, gr := 30, c := Color("#e0262c")) -> Button:
	var b := Button.new(); b.text = t; b.add_theme_font_size_override("font_size", gr); b.add_theme_font_override("font", schrift); b.focus_mode = FOCUS_NONE; b.mouse_filter = MOUSE_FILTER_PASS # Wischen auf einem Knopf rollt die Liste
	for s: String in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(s, kasten(c.darkened(0.2) if s == "pressed" else c.lightened(0.08) if s == "hover" else c, 16, 24))
	for s: String in ["font_color", "font_hover_color", "font_pressed_color"]: b.add_theme_color_override(s, Color("#1d1a20") if c.get_luminance() > 0.45 else Color("#f6efe4"))
	b.pressed.connect(f); return b
func _ready() -> void:
	touch = DisplayServer.is_touchscreen_available() or spiel.probe.has("touch"); E = Einstellung.new(spiel.stand); _masse(); lade_feld = ColorRect.new(); lade_feld.color = Color("#140c12"); lade_feld.set_anchors_preset(PRESET_FULL_RECT); add_child(lade_feld); var v := VBoxContainer.new(); v.set_anchors_and_offsets_preset(PRESET_CENTER); v.grow_horizontal = GROW_DIRECTION_BOTH; v.grow_vertical = GROW_DIRECTION_BOTH; v.add_theme_constant_override("separation", 22); lade_feld.add_child(v)
	var t := text("AFFENKÄFIG", 74, Color("#ffb80a"), true); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t); balken.custom_minimum_size = Vector2(420, 16); balken.max_value = 1; balken.show_percentage = false; balken.add_theme_stylebox_override("background", kasten(Color(1, 1, 1, 0.12), 8, 0)); balken.add_theme_stylebox_override("fill", kasten(Color("#e0262c"), 8, 0)); v.add_child(balken); texte.lade = text("", 24); texte.lade.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(texte.lade)
func lade(k: float, t: String) -> void: stand = k; balken.value = k; texte.lade.text = t
func _hud() -> void:
	anzeige.ui = self; add_child(anzeige); mini.ui = self; add_child(mini); for k: Array in [["links", 34], ["alarm", 34], ["strasse", 26], ["ziel", 26], ["toast", 30]]: var l := text("", k[1]); texte[k[0]] = l; add_child(l)
	texte.toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; texte.toast.add_theme_stylebox_override("normal", kasten(DUNKEL, 14, 20)); texte.toast.add_theme_constant_override("outline_size", 0); texte.toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; texte.strasse.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; texte.alarm.add_theme_color_override("font_color", Color("#ff5a5f"))
	for q: Array in [["sprung", "Springen", Color("#ffb80a")], ["feuer", "Tanzen", Color("#e0262c")], ["nutzen", "Einsteigen", Color("#f6efe4")], ["hupe", "Hupe", Color("#f6efe4")], ["zielen", "Zielen", Color("#f6efe4")], ["laden", "Laden", Color("#f6efe4")], ["pause", "Menü", Color(0.12, 0.08, 0.11, 0.8)], ["gold", "Gold", Color("#ff9a10")], ["scan", "Scan", Color("#20d0f0")], ["tasche", "Tasche", Color(0.12, 0.08, 0.11, 0.8)]]: var b := Rund.new(); b.ui = self; b.was = q[0]; b.farbe = q[2]; b.text = q[1]; add_child(b); knopf[q[0]] = b
	texte.recht = text("Geodaten © GeoBasis-DE / LVermGeoRP, dl-de/by-2-0 (bearbeitet) · Karte © OpenStreetMap", 13, Color(1, 1, 1, 0.55)); texte.recht.add_theme_constant_override("outline_size", 3); add_child(texte.recht); texte.recht.visible = not touch
	resized.connect(_ordnen); _ordnen()
func schmal() -> bool: return size.x < size.y * 1.7 # hochkant und Tablet: Waffen in eigener Reihe unter den Knoepfen
func _spiegel(p: Vector2) -> Vector2: return Vector2(size.x - p.x, p.y) if E.w.links else p
func _ordnen() -> void:
	if not knopf.size(): return
	var s := size; var hk := s.y > s.x; var r := minf(1.0, s.x / 720); var g: float = E.w.groesse; var R := 84.0 * r * g; rand = Vector4.ZERO
	if OS.has_feature("mobile"): # Kerbe und runde Ecken frei lassen
		var w := Vector2(DisplayServer.window_get_size()); var f := Rect2(DisplayServer.get_display_safe_area()); if w.x > 0 and f.has_area(): var k := s / w; rand = Vector4(maxf(0, f.position.x) * k.x, maxf(0, f.position.y) * k.y, maxf(0, w.x - f.end.x) * k.x, maxf(0, w.y - f.end.y) * k.y)
	mini.gr = (104 if hk else 88) * r; mini.position = Vector2(20 + rand.x, 20 + rand.y); mini.size = Vector2.ONE * mini.gr * 2; var ecke := Vector2(s.x - maxf(rand.x, rand.z), s.y - rand.w - (96.0 if schmal() else 0.0))
	for q: Array in [["sprung", Vector2(-1.15, -1.2), 0.95], ["feuer", Vector2(-3.2, -1.15), 0.95], ["nutzen", Vector2(-1.1, -3.25), 0.82], ["zielen", Vector2(-2.8, -3.05), 0.6], ["hupe", Vector2(-2.8, -3.05), 0.6], ["laden", Vector2(-4.75, -0.8), 0.5], ["gold", Vector2(-4.3, -2.45), 0.54], ["scan", Vector2(-2.45, -4.45), 0.5]]: var b: Rund = knopf[q[0]]; b.r = R * q[2]; b.mitte = _spiegel(ecke + q[1] * R); b.queue_redraw()
	for q: Array in [["pause", 0], ["tasche", 1]]: var b: Rund = knopf[q[0]]; b.r = 44.0 * r; b.mitte = Vector2(s.x - rand.z - 64 * r - (0.0 if hk else q[1] * 104.0 * r), rand.y + 66 * r + (q[1] * 104.0 * r if hk else 0.0)); b.queue_redraw()
	var x := mini.position.x + mini.gr * 2 + 20; texte.links.visible = false; texte.alarm.position = Vector2(x, mini.position.y + 116); texte.alarm.add_theme_font_size_override("font_size", 26); texte.strasse.position = Vector2(mini.position.x - 6, mini.position.y + mini.gr * 2 + 6); texte.strasse.add_theme_font_size_override("font_size", 20); texte.strasse.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; texte.strasse.size.x = mini.gr * 2 + 12; texte.strasse.custom_minimum_size.x = mini.gr * 2 + 12; texte.toast.add_theme_font_size_override("font_size", 25); texte.toast.size.x = minf(560, s.x - 60); texte.toast.position = Vector2((s.x - texte.toast.size.x) / 2, s.y * 0.26); texte.recht.position = Vector2(20, s.y - 22)
func toast(t: String) -> void: if texte.has("toast"): texte.toast.text = t; texte.toast.visible = true; hinweis = 2.4
var ort_text := ""
func _weit() -> String:
	if spiel.ziel == null: return ""
	var d: float = spiel.ziel.distance_to(spiel._p()); return "Ziel " + (("%.1f km" % (d / 1000)).replace(".", ",") if d > 950 else "%d m" % d)
func _tat_bild(t: String) -> String: return {"Einsteigen": "auto", "Aussteigen": "raus", "Abspringen": "raus", "Reden": "reden", "Weiter": "start", "Start": "start", "Mitfahren": "auto"}.get(t, "nutzen")
var such_t := 0.0
func _autofeuer(schiesst: bool) -> void: # nur wenn im Menue eingeschaltet: schiesst, solange ein Gegner im Fadenkreuz ist
	var k: Kampf = spiel.kampf; such_t -= get_process_delta_time()
	if E.w.autofeuer and schiesst and k.hand != "fern" and such_t <= 0: such_t = 0.1; var an := k.im_visier(); if an: k.druck(true); autodruck = true
	elif autodruck and knopf.feuer.finger == LEER: k.druck(false); k.neu_gedrueckt = false; autodruck = false
func brumm(ms := 14) -> void: if touch and E.w.brumm: Input.vibrate_handheld(ms)
func dreh(d: Vector2, tempo: float) -> void: spiel.drehen(d * tempo * (E.w.zielen if zielt or spiel.kampf.zoom() > 0.3 else 1.0) * Vector2(1, -1 if E.w.umgekehrt else 1))
func strasse(t: String) -> void: ort_text = t
func zeige() -> void:
	if not knopf.size(): return
	var a: Auto = spiel.auto; var k: Kampf = spiel.kampf; texte.alarm.text = "★".repeat(ceili(spiel.alarm)) if spiel.alarm > 0 else ""; hinweis -= get_process_delta_time(); texte.toast.visible = hinweis > 0 and not menu; texte.toast.position.y = size.y * (0.26 if anzeige.gross[2] <= 0 or size.y > size.x else 0.46)
	var tat: String = spiel.tat(); var frei: bool = touch and not menu and not gross; var zu_fuss: bool = frei and not a and not spiel.mit and not spiel.kaefig.an
	knopf.nutzen.visible = frei and tat != ""; knopf.nutzen.setze(tat, _tat_bild(tat)); knopf.nutzen.farbe = Color("#ffb80a") if tat == "Start" else Color("#f6efe4")
	if a: knopf.sprung.setze("Hoch" if a.art == "heli" else "Düsen" if a.art == "mech" else "Gas", "hoch" if a.art == "heli" else "duesen" if a.art == "mech" else "gas"); knopf.feuer.setze("Runter" if a.art == "heli" else "Raketen" if a.art == "mech" else "Bremse", "runter" if a.art == "heli" else "rakete" if a.art == "mech" else "bremse")
	elif spiel.kaefig.an: knopf.sprung.setze("Springen", "sprung"); knopf.feuer.setze("Schlag", "schlag")
	else:
		var fl: bool = (k.hand == "kraft" or spiel.macht.an) and spiel.me.y > 0.5; knopf.sprung.setze("Landen" if spiel.schwebt else "Fliegen" if fl else "Gleiter" if spiel.me.y > 3 else "Springen", "landen" if spiel.schwebt else "fliegen" if fl else "gleiter" if spiel.me.y > 3 else "sprung"); knopf.feuer.setze("Strahl" if spiel.macht.schlaegt() else {"faust": "Tanzen", "hammer": "Schlag", "klinge": "Schlag", "kraft": "Laden", "fern": "Zielen", "bauen": "Setzen"}.get(k.hand, "Feuer"), "kraft" if spiel.macht.schlaegt() else k.hand)
	knopf.hupe.visible = frei and (a != null and a.art != "mech" or spiel.kaefig.an); knopf.hupe.setze("Tritt" if spiel.kaefig.an else "Abwurf" if a and a.fly else "Hupe", "tritt" if spiel.kaefig.an else "abwurf" if a and a.fly else "hupe")
	var schiesst: bool = zu_fuss and k.schiesst() and not spiel.macht.schlaegt(); knopf.zielen.visible = schiesst and k.hand != "fern"; knopf.zielen.setze("Zielen", "zielen"); knopf.zielen.fest = zielt; knopf.laden.visible = schiesst and k.muni > 0 and k.mag[k.hand] < Kampf.W[k.hand].mag; knopf.laden.setze("Laden", "laden")
	knopf.sprung.visible = frei; knopf.feuer.visible = frei; knopf.scan.visible = frei and not spiel.kaefig.an and Geo.tief != spiel.laden; knopf.scan.setze(spiel.cyber.name_(), "scan"); knopf.gold.visible = zu_fuss and (spiel.macht.kraft >= 15 or spiel.macht.an); knopf.gold.setze("Aus" if spiel.macht.an else "Gold", "gold"); knopf.gold.voll = spiel.macht.kraft / 100.0; knopf.gold.queue_redraw(); knopf.tasche.visible = frei and not spiel.kaefig.an; knopf.tasche.setze("Tasche", "tasche"); knopf.pause.setze("Menü", "pause"); knopf.pause.visible = not menu and not gross
	if touch: # am PC haelt die rechte Maustaste das Ziel
		if zielt and not knopf.zielen.visible: zielt = false
		_autofeuer(schiesst)
	elif pad: zielt = k.schiesst() and not a and Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT) > 0.4
	if fest and (a or spiel.mit or spiel.kaefig.an or k.tot > 0): fest = false
	texte.strasse.text = "\n".join([ort_text, _weit(), spiel.netz.zeile(), "%d Bilder/s" % Engine.get_frames_per_second() if E.w.zeig else ""].filter(func(t: String) -> bool: return t != "")); anzeige.queue_redraw(); mini.visible = not spiel.kaefig.an and not menu; for w: String in ["alarm", "strasse"]: texte[w].visible = mini.visible
	texte.recht.visible = not touch and not menu; var ht := str(hilfe(a)); if ht != hilfe_art: hilfe_art = ht; hilfe_t = 14.0 # Tastenhilfe blendet aus, bis sich die Lage aendert
	if not menu: hilfe_t -= get_process_delta_time()
	if sperre_war and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and not menu and not gross and not funk_feld and spiel.spielt and not touch: sperre_war = false; menue(); return # Esc im Browser gibt nur die Maus frei: dann gleich das Menue zeigen
	sperre_war = Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	if touch and spiel.spielt and not E.w.tipps and not menu and (spiel.probe.is_empty() or tipp_t > 0): tipp_t += get_process_delta_time(); queue_redraw(); if tipp_t > 9: E.setze("tipps", true)
	bremse = E.an("sprung") or touch and a != null and knopf.feuer.finger != LEER and (a.fly or knopf.sprung.finger != LEER)
var hilfe_art := ""; var hilfe_t := 0.0
func hilfe(a: Auto) -> Array: # [Taste, was sie tut]
	var t := func(k: String) -> String: return E.name_(k)
	var lauf: String = t.call("vor") + t.call("links") + t.call("zurueck") + t.call("rechts"); var h := []
	if spiel.kaefig.an: h = [[t.call("links") + " " + t.call("rechts"), "bewegen, weg = Block"], [t.call("aktion") + " / Klick", "Schlag"], [t.call("laden"), "Tritt"], [t.call("sprung"), "springen"], [t.call("nutzen"), "Wurf, Spezial"]]
	elif a and a.art == "mech": h = [[lauf, "stapfen"], ["Klick", "Raketen"], [t.call("sprung"), "Düsen halten"], [t.call("nutzen"), "aussteigen"]]
	elif a and a.art == "heli": h = [[t.call("sprung"), "hoch"], [t.call("runter"), "runter"], [lauf, "fliegen"], [t.call("aktion"), "Kokosnuss"], [t.call("nutzen"), "abspringen"]]
	elif a and a.fly: h = [[t.call("vor"), "Gas und steigen"], [t.call("zurueck"), "sinken"], [t.call("links") + " " + t.call("rechts"), "lenken"], [t.call("sprung"), "bremsen"], [t.call("nutzen"), "abspringen"]]
	elif a: h = [[lauf, "fahren"], [t.call("sprung"), "Drift"], [t.call("aktion"), "Hupe"], [t.call("nutzen"), "aussteigen"]]
	else:
		h = [[lauf, "laufen"], [t.call("rennen"), "rennen"], [t.call("sprung"), "springen"]]; if spiel.kampf.schiesst(): h.append_array([["Rechts", "zielen"], [t.call("laden"), "laden"]])
		h.append_array([["1-0", "Waffen"], [t.call("scan"), "Scan"], [t.call("tasche"), "Tasche"], [t.call("karte"), "Karte"]])
	if spiel.netz.online(): h.append([t.call("rufen"), "rufen, Duell, Royale"])
	return h
func _online(v: VBoxContainer, br: float) -> void: # Menue-Teil fuer das gemeinsame Spiel
	var n: Netz = spiel.netz
	if n.url == "": return # ohne Server keine toten Knoepfe
	v.add_child(text("Online", 22)); var g := HFlowContainer.new(); g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 10); g.custom_minimum_size.x = br; v.add_child(g); var grau := Color("#2b2229")
	if n.wunsch:
		var z := text(n.zeile(), 20); g.add_child(z); g.add_child(taste("Rufen, Duell, Royale", func() -> void: los(); funk(), 20, grau)); g.add_child(taste("Offline gehen", func() -> void: n.raus(); los(), 20, grau)); return
	g.add_child(taste("Mit allen spielen", func() -> void: los(); n.rein(), 22)); g.add_child(taste("Raum für Freunde", func() -> void: los(); n.rein(Netz.neuer_code()), 20, grau))
	var e := LineEdit.new(); e.placeholder_text = "Raumcode"; e.max_length = 6; e.custom_minimum_size = Vector2(170, 0); e.text = n.raum; e.add_theme_font_size_override("font_size", 22); g.add_child(e); var rein := func(_t := "") -> void:
		if e.text == "" and touch and OS.has_feature("web"): e.text = str(JavaScriptBridge.eval("prompt('Raumcode')||''")) # im Handy-Browser klappt sonst keine Tastatur auf
		if Netz.sauber(e.text) == "": return
		var c := e.text; los(); n.rein(c)
	e.text_submitted.connect(rein); g.add_child(taste("Beitreten", rein, 20, grau))
var funk_feld: Control
func funk() -> void: # feste Saetze statt freiem Chat, dazu der Duellschalter
	if funk_feld: funk_feld.queue_free(); funk_feld = null; if not touch and not menu: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED; return
	if not spiel.netz.online(): return
	loslassen(); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", kasten(DUNKEL, 18, 18)); p.set_anchors_and_offsets_preset(PRESET_CENTER); p.grow_horizontal = GROW_DIRECTION_BOTH; p.grow_vertical = GROW_DIRECTION_BOTH; var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 10); p.add_child(g)
	for i in Netz.RUFE.size(): g.add_child(taste(Netz.RUFE[i], func() -> void: funk(); spiel.netz.ruf(i), 20, Color("#2b2229")))
	g.add_child(taste("Duell ausschalten" if spiel.netz.duell else "Duell einschalten", func() -> void: funk(); spiel.netz.schalte_duell(), 20)); g.add_child(taste(spiel.netz.runde.knopf(), func() -> void: funk(); spiel.netz.runde.melde(), 20)); g.add_child(taste("Zurück", funk, 20, Color("#ffb80a"))); funk_feld = p; add_child(p)

func eingabe() -> Vector2:
	if menu or gross: return Vector2.ZERO
	var v := Vector2(float(E.an("rechts")) - float(E.an("links")), float(E.an("zurueck")) - float(E.an("vor")))
	if fest and v != Vector2.ZERO: fest = false
	if fest and not knueppel.an: v.y = -1
	if knueppel.an: v += _knueppel()
	if pad and Input.get_connected_joypads().size(): # erst nach einem Knopfdruck, manche Geraete melden ein Gamepad mit schiefer Mittelstellung
		var j := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
		if j.length() > 0.2: v += j.normalized() * (minf(j.length(), 1) - 0.2) / 0.8
	return v.limit_length(1)
func rennt() -> bool:
	if menu or gross or not spiel.spielt or zielt: return false
	if touch: return E.w.rennen and (fest or knueppel.an and knueppel.start.distance_to(knueppel.jetzt) > HUB * 1.1)
	return E.an("rennen") or fest or pad and Input.is_joy_button_pressed(0, JOY_BUTTON_LEFT_STICK)
func _knueppel() -> Vector2: # Tote Zone in der Mitte, danach sanft ansteigend
	var d: Vector2 = (knueppel.jetzt - knueppel.start) / HUB; var l := minf(1, d.length())
	return d.normalized() * smoothstep(0.1, 0.85, l) if l > 0.1 else Vector2.ZERO
func hoch_an() -> bool: return not menu and not gross and (E.an("sprung") or touch and knopf.sprung.finger != LEER or pad and Input.is_joy_button_pressed(0, JOY_BUTTON_A)) # Duesen: Sprungtaste halten
func fahren() -> Vector3: # x lenken, y Gas (minus = Bremse/rueckwaerts), z steigen
	var i := eingabe()
	if menu or gross: return Vector3.ZERO
	if spiel.auto and spiel.auto.art == "heli": # eigene Tasten fuer hoch und runter
		var h := float(knopf.sprung.finger != LEER) - float(knopf.feuer.finger != LEER) if touch else float(E.an("sprung")) - float(E.an("rennen") or E.an("runter")); return Vector3(i.x, h, -i.y)
	if not touch: return Vector3(i.x, -i.y, -i.y)
	var g := float(knopf.sprung.finger != LEER) - float(knopf.feuer.finger != LEER)
	if g == 0 and absf(i.y) > 0.55: g = -i.y # Wer nur das Steuerkreuz nutzt, faehrt auch
	return Vector3(signf(i.x) * pow(absf(i.x), 1.4), g, -i.y)
func loslassen() -> void: # Menue, Karte oder Fensterwechsel: kein Finger darf haengen bleiben
	knueppel.an = false; blick_an = false; maus_zieht = false; fest = false; zielt = false; autodruck = false; zwei.clear()
	if spiel and spiel.kampf: spiel.kampf.gedrueckt = false
	for k: String in knopf: knopf[k].finger = LEER; knopf[k].queue_redraw()
	queue_redraw()
func _notification(w: int) -> void:
	if w == NOTIFICATION_APPLICATION_FOCUS_OUT or w == NOTIFICATION_WM_WINDOW_FOCUS_OUT: loslassen()
	if w == NOTIFICATION_WM_GO_BACK_REQUEST: # Zurueck-Taste am Handy: Karte zu, Menue auf, im Menue beenden
		if gross: karte_zu()
		elif menu: _ende()
		elif spiel.bereit: menue()
	if w == NOTIFICATION_APPLICATION_PAUSED or w == NOTIFICATION_WM_CLOSE_REQUEST: if spiel and spiel.bereit: spiel.sichern()
func _ende() -> void: spiel.sichern(); get_tree().quit()
func _vollbild() -> void: var w := get_window(); w.mode = Window.MODE_WINDOWED if w.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
func modus(finger: bool) -> void: # Touch oder Maus/Tastatur, je nachdem was gerade benutzt wird
	if finger == touch: return
	touch = finger; _masse(); hilfe_t = 22.0; zielt = false; if texte.has("recht"): texte.recht.visible = not touch
func _masse() -> void: # Knoepfe bleiben hochkant, quer und am PC gleich gross
	var n := 720 if touch else 1000; get_window().content_scale_size = Vector2i(n, n)
func _druck(k: String) -> void:
	match k:
		"sprung": spiel.springen()
		"hupe":
			if spiel.kaefig.an: spiel.kaefig.taste("tritt")
			else: spiel.feuer()
		"zielen": zielt = not zielt
		"laden": spiel.kampf.nachladen()
		"feuer": if not spiel.auto or spiel.mech(): spiel.feuer(); spiel.kampf.druck(true)
		"nutzen": spiel.benutzen()
		"gold": spiel.macht.taste()
		"scan": spiel.cyber.taste()
		"tasche": get_viewport().set_input_as_handled(); tasche()
		"pause": get_viewport().set_input_as_handled(); menue()
var finger_t := -9999; var maus_mittel := 0.0; var maus_still := 0; var pad := false
func _input(e: InputEvent) -> void:
	if menu is Menue and e is InputEventKey and menu.nimm_taste(e): get_viewport().set_input_as_handled(); return
	if e is InputEventJoypadButton and e.pressed: _pad(e.button_index); return
	if e is InputEventJoypadButton and e.button_index in [JOY_BUTTON_B, JOY_BUTTON_RIGHT_SHOULDER] or e is InputEventKey and not e.pressed and e.keycode == E.t.aktion: if spiel.kampf: spiel.kampf.druck(false); return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F11 and not OS.has_feature("web"): _vollbild(); return
	if e is InputEventScreenTouch or e is InputEventScreenDrag: finger_t = Time.get_ticks_msec()
	elif e is InputEventMouse and Time.get_ticks_msec() - finger_t < 900: return # Browser schicken nach jeder Beruehrung noch ein Maus-Ereignis hinterher
	if e is InputEventScreenTouch and e.pressed: modus(true)
	elif (e is InputEventMouseButton and e.pressed and e.device != InputEvent.DEVICE_ID_EMULATION) or (e is InputEventKey and e.pressed and (e.keycode in [KEY_UP, KEY_DOWN] or E.welche(e.keycode) in ["vor", "zurueck", "links", "rechts"])): modus(false)
	if e is InputEventScreenTouch and not e.pressed:
		_finger_weg(e.index)
	if not spiel.spielt or menu or gross:
		if e is InputEventKey and e.pressed and not e.echo and spiel.spielt and (e.keycode in [KEY_ESCAPE, KEY_TAB] or E.welche(e.keycode) in ["karte", "tasche"]):
			if gross:
				karte_zu()
			elif menu: los()
		return
	if e is InputEventScreenTouch:
		if e.pressed: _finger_da(e.index, e.position)
	elif e is InputEventScreenDrag:
		if knueppel.an and e.index == knueppel.id:
			var d: Vector2 = e.position - knueppel.start
			if d.length() > HUB * 1.25: knueppel.start = e.position - d.limit_length(HUB * 1.25)
			knueppel.jetzt = e.position; queue_redraw()
		elif blick_an and e.index == blickId or e.index in [knopf.feuer.finger, knopf.sprung.finger, knopf.zielen.finger] and (not spiel.auto or spiel.mech()): # auch vom Knopf aus umsehen; schnelle Wischer drehen weiter
			if zwei.has(e.index) and zwei.size() == 2: _spreizen(e); return
			if zwei.has(e.index): zwei[e.index] = e.position
			dreh(e.relative * (1 + 0.6 * smoothstep(8, 45, e.relative.length())), 0.8 * E.w.blick)
		elif zwei.has(e.index): _spreizen(e)
	elif e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION: _maus(e)
	elif e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION:
		var d: Vector2 = e.screen_relative; var l := d.length(); var t := Time.get_ticks_msec(); var frisch: bool = t - maus_still > 400; maus_still = t
		if l > 90 and (frisch or l > maus_mittel * 6): maus_mittel += 6; return # Ausreisser: Browser melden bei gesperrter Maus manchmal riesige Spruenge
		maus_mittel = lerpf(maus_mittel, l, 0.2); d = d.limit_length(160)
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: dreh(d, 0.45 * E.w.maus)
		elif maus_zieht: maus_weg += l; dreh(d, 0.9 * E.w.maus)
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9: spiel.kampf.nimm(Kampf.REIHE[e.keycode - KEY_1]); return
			KEY_0: spiel.kampf.nimm("bauen"); return
			KEY_TAB: get_viewport().set_input_as_handled(); tasche(); return
			KEY_ESCAPE: menue(); return
		match E.welche(e.keycode):
			"nutzen": spiel.benutzen()
			"sprung": spiel.springen()
			"aktion": spiel.feuer(); spiel.kampf.druck(spiel.macht.schlaegt() and not spiel.auto or spiel.mech())
			"auto": fest = not fest
			"gold": spiel.macht.taste()
			"scan": spiel.cyber.taste()
			"tasche": get_viewport().set_input_as_handled(); tasche()
			"pilz": spiel.welt.stelle_pilz()
			"karte": karte_auf()
			"rufen": funk()
			"laden": spiel.kampf.nachladen(); spiel.kaefig.taste("tritt")
			"bauen": spiel.kampf.nimm("bauen")
func _spreizen(e: InputEventScreenDrag) -> void: # zwei Finger: Kamera naeher oder weiter weg
	if zwei.size() < 2: return
	var o: Vector2 = zwei[zwei.keys()[1] if zwei.keys()[0] == e.index else zwei.keys()[0]]; var alt: float = zwei[e.index].distance_to(o); zwei[e.index] = e.position; E.w.weite = clampf(E.w.weite * alt / maxf(30, e.position.distance_to(o)), 0.7, 1.6)
func _pad(b: int) -> void: # Gamepad: A springen, X nutzen, B Aktion, Y naechste Waffe, Start Menue, Ansicht Karte, Steuerkreuz Goldmodus und Scan
	pad = true
	if menu or not spiel.spielt:
		if b in [JOY_BUTTON_START, JOY_BUTTON_A]: los()
	elif b == JOY_BUTTON_START: menue()
	elif b == JOY_BUTTON_BACK:
		if gross: karte_zu()
		else: karte_auf()
	elif gross: karte_zu()
	else:
		match b:
			JOY_BUTTON_A: spiel.springen()
			JOY_BUTTON_X: spiel.benutzen()
			JOY_BUTTON_B, JOY_BUTTON_RIGHT_SHOULDER: spiel.feuer(); spiel.kampf.druck(spiel.macht.schlaegt() and not spiel.auto or spiel.mech())
			JOY_BUTTON_DPAD_UP: spiel.macht.taste()
			JOY_BUTTON_DPAD_DOWN: spiel.cyber.taste()
			JOY_BUTTON_DPAD_RIGHT: spiel.welt.stelle_pilz()
			JOY_BUTTON_Y: anzeige.weiter(1)
			JOY_BUTTON_LEFT_SHOULDER: spiel.kampf.nachladen(); spiel.kaefig.taste("tritt")
func pad_blick(dt: float) -> void:
	if not pad or menu or gross: return
	var r := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)); var l := r.length()
	if l > 0.2: dreh(r.normalized() * pow((minf(l, 1) - 0.2) / 0.8, 1.6) * dt * 430, E.w.maus)
func _finger_da(id: int, p: Vector2) -> void:
	_finger_weg(id) # dieselbe Nummer kann nach einem verlorenen Loslassen wiederkommen
	var best := ""; var bd := 1.25
	for k: String in knopf:
		var d: float = knopf[k].mitte.distance_to(p) / knopf[k].r
		if knopf[k].visible and d < bd: bd = d; best = k
	if best == "" and anzeige.tippe(p): brumm(); return
	if best: knopf[best].finger = id; knopf[best].queue_redraw(); brumm(); _druck(best)
	elif mini.get_rect().has_point(p): get_viewport().set_input_as_handled(); karte_auf()
	elif (_spiegel(p).x < size.x * 0.45) and not knueppel.an: fest = false; knueppel = {an = true, id = id, start = p, jetzt = p, da = p}; queue_redraw()
	elif not blick_an: blick_an = true; blickId = id; zwei = {id: p}
	elif zwei.size() == 1: zwei = {blickId: zwei.get(blickId, p), id: p}
func _schloss() -> bool: return touch and E.w.rennen and not spiel.auto and not spiel.mit and not spiel.kaefig.an and knueppel.has("da") and knueppel.da.y - knueppel.jetzt.y > HUB * 2.6 and absf(knueppel.jetzt.x - knueppel.da.x) < HUB * 1.6 # weit nach oben gezogen: laeuft von allein weiter
func _finger_weg(id: int) -> void:
	if knopf.has("feuer") and knopf.feuer.finger == id: spiel.kampf.druck(false)
	for k: String in knopf: if knopf[k].finger == id: knopf[k].finger = LEER; knopf[k].queue_redraw()
	if knueppel.an and id == knueppel.id: fest = _schloss(); knueppel.an = false; queue_redraw(); if fest: brumm(30)
	if zwei.erase(id) and E.w.weite != spiel.stand.get_value("k", "weite", 1.0): E.setze("weite", E.w.weite)
	if blick_an and id == blickId: blick_an = false
func _maus(e: InputEventMouseButton) -> void:
	if spiel.kaefig.an and e.pressed and knopf.pause.mitte.distance_to(e.position) > knopf.pause.r * 1.2: spiel.kaefig.taste("schlag" if e.button_index == MOUSE_BUTTON_LEFT else "tritt"); return
	# Ohne Maussperre (eingebettete Seite) dreht Ziehen die Kamera
	var waffe: bool = spiel.kampf.bewaffnet() and not spiel.auto or spiel.mech()
	if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: anzeige.weiter(1 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1); return
	if e.button_index == MOUSE_BUTTON_RIGHT and not touch: zielt = e.pressed and spiel.kampf.schiesst() and not spiel.auto
	if not e.pressed:
		if e.button_index == MOUSE_BUTTON_LEFT: spiel.kampf.druck(false); spiel.kampf.neu_gedrueckt = false
		if maus_zieht and maus_weg < 5 and e.button_index == MOUSE_BUTTON_LEFT and not waffe: spiel.feuer()
		maus_zieht = false
	elif Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if e.button_index == MOUSE_BUTTON_LEFT: spiel.feuer(); spiel.kampf.druck(waffe)
	elif e.button_index > MOUSE_BUTTON_MIDDLE: pass
	elif anzeige.tippe(e.position): pass
	elif mini.get_rect().has_point(e.position): get_viewport().set_input_as_handled(); karte_auf()
	elif touch and knopf.tasche.mitte.distance_to(e.position) < knopf.tasche.r: tasche()
	elif knopf.pause.mitte.distance_to(e.position) < knopf.pause.r * 1.2: get_viewport().set_input_as_handled(); menue()
	else: maus_zieht = true; maus_weg = 0.0; spiel.kampf.druck(waffe and e.button_index == MOUSE_BUTTON_LEFT)
func schaut() -> bool: return blick_an or maus_zieht or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
func _draw() -> void:
	if not touch or menu or gross or not spiel.spielt: return
	var de: float = E.w.deckung
	if knueppel.an:
		var schnell := rennt(); var q := (knueppel.jetzt - knueppel.start).limit_length(HUB) as Vector2; draw_circle(knueppel.start, HUB, Color(0.05, 0.03, 0.05, 0.28 * de), true, -1, true); draw_arc(knueppel.start, HUB, 0, TAU, 56, Color(1, 0.72, 0.04, 0.9) if schnell else Color(1, 1, 1, 0.4), 5 if schnell else 3, true); draw_circle(knueppel.start + q, 44, Color(1, 0.72, 0.04, 0.95 * de), true, -1, true)
		if schnell and not spiel.auto: var m := Vector2(knueppel.da.x, knueppel.da.y - HUB * 3.1); var an := _schloss(); draw_circle(m, 36, Color("#ffb80a") if an else Color(0.05, 0.03, 0.05, 0.5), true, -1, true); Zeichen.male(self, "schloss", m, 36, Color("#1d1a20") if an else Color.WHITE)
	else:
		var m := _spiegel(Vector2(150 + rand.x, size.y - 160 - rand.w - (96 if schmal() else 0))); draw_circle(m, HUB, Color(0.05, 0.03, 0.05, 0.2 * de), true, -1, true); draw_arc(m, HUB, 0, TAU, 56, Color("#ffb80a") if fest else Color(1, 1, 1, 0.3 * de), 3, true); draw_circle(m, 34, Color(1, 1, 1, 0.2 * de), true, -1, true); if fest: Zeichen.male(self, "schloss", m, 38, Color("#ffb80a"))
	if tipp_t > 0 and not E.w.tipps: # beim allerersten Mal kurz zeigen, wo was ist
		var al := clampf(minf(tipp_t, 9 - tipp_t), 0, 1); var y := size.y * 0.55
		for t: Array in [[Vector2(size.x * 0.25, y), "Hier laufen", "ganz durchdrücken = rennen"], [Vector2(size.x * 0.75, y), "Hier umsehen", "zwei Finger = näher, weiter"]]: var p := _spiegel(t[0]); for j in 2: var gr: int = [27, 18][j]; var w := get_theme_default_font().get_string_size(t[1 + j], 0, -1, gr).x; draw_string_outline(get_theme_default_font(), p + Vector2(-w / 2, j * 28), t[1 + j], 0, -1, gr, 8, Color(0, 0, 0, 0.8 * al)); draw_string(get_theme_default_font(), p + Vector2(-w / 2, j * 28), t[1 + j], 0, -1, gr, Color(1, 1, 1, al))
func los() -> void:
	queue_redraw(); if menu: menu.queue_free(); menu = null
	if not knopf.size(): _hud()
	if not spiel.spielt and (spiel.probe.has("raum") or spiel.probe.has("online")): spiel.netz.rein(spiel.netz.raum) # Einladungslink
	spiel.spielt = true; spiel.ton.los(); if not touch and not spiel.probe.has("probe"): Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func menue() -> void:
	loslassen(); if menu: menu.queue_free()
	if lade_feld: lade_feld.queue_free(); lade_feld = null
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; menu = Menue.new(self); add_child(menu); queue_redraw()
func tasche(rolle := 0) -> void: # Ausruestung, Talente, Werkstatt
	loslassen(); if menu: menu.queue_free()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; var b: Beute = spiel.beute; var grau := Color("#2b2229"); menu = ColorRect.new(); menu.color = Color(0.05, 0.03, 0.06, 0.72); menu.set_anchors_preset(PRESET_FULL_RECT); add_child(menu); var ro := ScrollContainer.new(); ro.set_anchors_preset(PRESET_FULL_RECT); ro.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; menu.add_child(ro); var c := CenterContainer.new(); c.size_flags_horizontal = SIZE_EXPAND_FILL; c.size_flags_vertical = SIZE_EXPAND_FILL; ro.add_child(c); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); c.add_child(v); var br := minf(size.x - 50, 760); v.custom_minimum_size.x = br
	var neu := func(f: Callable) -> Callable:
		return func() -> void:
			if f.call() == false: spiel.ton.fx("tick")
			tasche(ro.scroll_vertical)
	var kopf := HBoxContainer.new(); v.add_child(kopf); var t := text("Tasche", 46, Bau.GELB, true); t.size_flags_horizontal = SIZE_EXPAND_FILL; kopf.add_child(t); kopf.add_child(taste("Zurück", los, 24)); v.add_child(text("Level %d  ·  %d Leben  ·  %d %% Schaden  ·  %d von %d Goldplatten" % [spiel.stufe_xp(), spiel.kampf.voll(), roundi(100 * (1 + 0.05 * (spiel.stufe_xp() - 1)) * (1 + b.wert("kraft") / 100)), spiel.welt.gefunden.size(), Welt.PLATTEN], 19))
	for p: String in Beute.PLATZ: v.add_child(_stueck(b.an.get(p, {}), Beute.PLATZ[p], br, []))
	v.add_child(text("Dabei (%d von 20)" % b.tasche.size(), 24, Bau.GELB)); if b.tasche.is_empty(): v.add_child(text("Beute gibt es von Gegnern, Kisten, Schreinen und Weltbossen.", 18))
	for i: Dictionary in b.tasche.duplicate(): v.add_child(_stueck(i, "", br, [taste("Anlegen", neu.call(func() -> void: b.lege_an(i)), 17), taste("Zerlegen", neu.call(func() -> void: b.zerlege(i)), 17, grau)]))
	v.add_child(text("Talente  ·  %d Punkte frei" % b.frei(), 24, Bau.GELB)); var g := HFlowContainer.new(); g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 10); g.custom_minimum_size.x = br; v.add_child(g)
	for k: String in Beute.TALENTE: g.add_child(taste("%s %d/5: %s" % [Beute.TALENTE[k][0], b.talent[k], Beute.TALENTE[k][1]], neu.call(func() -> bool: return b.lerne(k)), 17, Color("#ffb80a") if b.frei() > 0 and b.talent[k] < 5 else grau))
	v.add_child(text("Werkstatt  ·  %d Eisen, %d Kristall, %d Gold" % [b.erz.eisen, b.erz.kristall, b.erz.gold], 24, Bau.GELB)); var er := text("Erzadern stehen überall in Mendig. Mit dem Hammer draufhauen, der Scanner zeigt sie.", 17); er.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; er.custom_minimum_size.x = br; v.add_child(er); var w := HFlowContainer.new(); w.add_theme_constant_override("h_separation", 10); w.add_theme_constant_override("v_separation", 10); w.custom_minimum_size.x = br; v.add_child(w)
	for k: String in Beute.SCHMIEDE:
		if not spiel.kampf.hat.has(k): continue
		var st: int = b.stufe.get(k, 0); w.add_child(taste("%s +%d  (%s)" % [Kampf.W[k].sym, st + 1, _kosten(b.preis(k))] if st < 5 else "%s +5 fertig" % Kampf.W[k].sym, neu.call(func() -> bool: return b.schmiede(k)), 17, Color("#ffb80a") if st < 5 and b.kann(b.preis(k)) else grau))
	w.add_child(taste("Lavatrank  (2 Eisen, 1 Kristall)", neu.call(b.brau), 17, Color("#ffb80a") if b.kann({eisen = 2, kristall = 1}) else grau)); w.add_child(taste("Sprungpilz  (1 Eisen, 2 Kristall)", neu.call(b.pilz), 17, Color("#ffb80a") if b.kann({eisen = 1, kristall = 2}) else grau))
	if b.pilze: w.add_child(taste("Pilz aufstellen (%d)%s" % [b.pilze, "" if touch else "  ·  B"], func() -> void: los(); spiel.welt.stelle_pilz(), 17))
	if rolle: await get_tree().process_frame; if is_instance_valid(ro): ro.scroll_vertical = rolle
static func _kosten(p: Dictionary) -> String: return ", ".join(p.keys().filter(func(k: String) -> bool: return p[k] > 0).map(func(k: String) -> String: return "%d %s" % [p[k], k.capitalize()]))
func _stueck(i: Dictionary, platz: String, br: float, tasten: Array) -> Control: # eine Zeile mit Farbstreifen der Seltenheit
	var p := PanelContainer.new(); var k := kasten(Color(0.12, 0.08, 0.12, 0.9), 12, 12); k.border_width_left = 7; k.border_color = Color(Beute.GRAD[i.g][1]) if i.size() else Color(1, 1, 1, 0.15); p.add_theme_stylebox_override("panel", k); p.custom_minimum_size.x = br; var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 8); p.add_child(h); var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(v)
	var n := text(i.n if i.size() else "%s: noch leer" % platz, 21, k.border_color if i.size() else Color(1, 1, 1, 0.5)); n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child(n); if i.size(): v.add_child(text("%s%s  ·  %s" % [platz + "  ·  " if platz else Beute.PLATZ[i.p] + "  ·  ", Beute.GRAD[i.g][0], Beute.text(i)], 16, Color(1, 1, 1, 0.8)))
	for b: Control in tasten: b.size_flags_vertical = SIZE_SHRINK_CENTER; h.add_child(b)
	return p
func karte_auf() -> void:
	loslassen()
	queue_redraw(); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; gross = GrosseKarte.new(); gross.ui = self; gross.set_anchors_preset(PRESET_FULL_RECT); add_child(gross)
func karte_zu() -> void: gross.queue_free(); gross = null; los()
func plan_bild() -> ImageTexture: # Uebersicht: Luftbild mit Strassen
	if plan: return plan
	var im := Geo.karte.duplicate() as Image; im.resize(1024, 1024, Image.INTERPOLATE_BILINEAR); im.adjust_bcs(0.72, 0.9, 0.8)
	for r: Array in Geo.roads:
		if r[0] > 4 or r[0] < 0: continue
		var c := Color("#ffb52e") if r[0] == 0 else Color("#ffe0a0") if r[0] == 1 else Color("#efe6d8"); var p: PackedVector2Array = r[2]
		for i in p.size() - 1: var a := (p[i] - Vector2(Geo.X0, Geo.Z0)) * Vector2(1024 / Geo.W, 1024 / Geo.H); var b := (p[i + 1] - Vector2(Geo.X0, Geo.Z0)) * Vector2(1024 / Geo.W, 1024 / Geo.H); var n := ceili(maxf(absf(b.x - a.x), absf(b.y - a.y))) + 1; for k in n + 1: var q := a.lerp(b, float(k) / n); if q.x >= 0 and q.y >= 0 and q.x < 1023 and q.y < 1023: im.set_pixel(int(q.x), int(q.y), c); if r[0] < 3: im.set_pixel(int(q.x) + 1, int(q.y), c)
	im.generate_mipmaps(); plan = ImageTexture.create_from_image(im); return plan

func zahl(p: Vector3, n: int) -> void: anzeige.zahlen.append([p, str(n), 0.7]); if anzeige.zahlen.size() > 14: anzeige.zahlen.pop_front()
func plus(t: String) -> void: anzeige.zusatz = [t, 0.9]
func fund(t: String, u: String, c: Color) -> void: anzeige.karte = [t, u, c, 3.4]
func gross_text(t: String, u := "") -> void: anzeige.gross = [t, u, 3.2]
class Anzeige extends Control: # Leben, Waffen, Fadenkreuz, Einsatztext
	var ui: Oberflaeche; var zahlen := []; var zusatz := ["", 0.0]; var gross := ["", "", 0.0]; var karte := ["", "", Color.WHITE, 0.0]; const F := 74.0
	func _init() -> void: set_anchors_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
	func waffen() -> Array: return Kampf.REIHE.filter(func(w: String) -> bool: return ui.spiel.kampf.hat.has(w))
	func platz(i: int, n: int) -> Rect2: # unten in der Mitte, am PC unten rechts; ist es zu eng, rueckt ein Fenster um die Waffe in der Hand
		var hk := ui.schmal(); var breit := size.x - (40.0 if not ui.touch else 32.0 if hk else 900.0 * float(ui.E.w.groesse)); var m := clampi(int(breit / 74), 1, n); var g := minf(F, breit / m - 6); var ab := clampi(waffen().find(ui.spiel.kampf.hand) - m / 2, 0, n - m); i -= ab
		if i < 0 or i >= m: return Rect2()
		var y := size.y - ui.rand.w - g - 16; return Rect2(size.x / 2 - m * (g + 6) / 2 + i * (g + 6), y, g, g) if ui.touch or size.y > size.x else Rect2(size.x - 24 - (m - i) * (g + 6), y - 14, g, g)
	func tippe(p: Vector2) -> bool:
		if ui.spiel.aufgabe.dialog.size() and feld().has_point(p): ui.spiel.aufgabe.klick(); return true
		if ui.spiel.auto or ui.spiel.kaefig.an or not ui.spiel.spielt: return false
		var l := waffen()
		for i in l.size():
			var r := platz(i, l.size()); if not r.has_area() or not r.grow(4).has_point(p): continue
			if l[i] == ui.spiel.kampf.hand and l[i] != "bauen": ui.spiel.kampf.nachladen()
			else: ui.spiel.kampf.nimm(l[i])
			return true
		return false
	func fl(r: Rect2, c: Color, rund := 10, kante := Color.TRANSPARENT) -> void: # Feld mit runden Ecken
		var k := StyleBoxFlat.new(); k.bg_color = c; k.set_corner_radius_all(rund); if kante.a > 0: k.set_border_width_all(2); k.border_color = kante
		draw_style_box(k, r)
	func balk(r: Rect2, v: float, c: Color) -> void: fl(r, Color(0.05, 0.03, 0.05, 0.62), int(r.size.y / 2)); if v > 0.02: fl(Rect2(r.position + Vector2(2, 2), Vector2(maxf(r.size.y - 4, (r.size.x - 4) * minf(1, v)), r.size.y - 4)), c, int(r.size.y / 2))
	func pille(t: String, y: float, g: int, c: Color) -> void: # Text auf dunklem Feld, bricht nie aus dem Bild
		var f := get_theme_default_font(); var hk := size.y > size.x; var platz_ := size.x - (40.0 if hk else 2 * maxf(330 + ui.mini.gr * 2, 0)); platz_ = maxf(platz_, 360); var w := f.get_string_size(t, 0, -1, g).x; if w > platz_ - 36: g = maxi(15, int(g * (platz_ - 36) / w)); w = f.get_string_size(t, 0, -1, g).x
		fl(Rect2(size.x / 2 - w / 2 - 18, y - g - 6, w + 36, g * 1.55 + 6), Color(0.05, 0.03, 0.05, 0.62), 16); draw_string(f, Vector2(size.x / 2 - w / 2, y), t, 0, -1, g, c)
	func kappe(p: Vector2, t: String, g := 17) -> float: # gezeichnete Taste, Rueckgabe: Breite
		var f := get_theme_default_font(); var w := maxf(g * 1.7, f.get_string_size(t, 0, -1, g).x + 16); fl(Rect2(p, Vector2(w, g * 1.7)), Color(0.96, 0.94, 0.89, 0.92), 7); draw_string(f, p + Vector2(0, g * 1.22), t, HORIZONTAL_ALIGNMENT_CENTER, w, g, Color("#1d1a20")); return w
	func _tasten(f: Font) -> void: # am PC: was gerade geht
		var s: Node = ui.spiel; var tat: String = s.tat(); var al := clampf(ui.hilfe_t, 0, 1)
		if tat and not s.auto and not s.aufgabe.dialog.size(): var t: String = ui.E.name_("nutzen"); var w := f.get_string_size(tat, 0, -1, 24).x; var kw := maxf(34, f.get_string_size(t, 0, -1, 20).x + 16); var p := Vector2(size.x / 2 - (w + kw + 12) / 2, size.y * 0.72); fl(Rect2(p - Vector2(14, 8), Vector2(w + kw + 40, 50)), Color(0.05, 0.03, 0.05, 0.62), 14); kappe(p, t, 20); draw_string(f, p + Vector2(kw + 12, 26), tat, 0, -1, 24)
		if al <= 0: return
		var x := 20.0; draw_set_transform(Vector2.ZERO); var gx: float = size.x - 60 - (0 if s.auto or s.kaefig.an else waffen().size() * 80)
		for h: Array in ui.hilfe(s.auto):
			var w := f.get_string_size(h[1], 0, -1, 17).x; var kb := maxf(29, f.get_string_size(h[0], 0, -1, 17).x + 16); if x + kb + w + 8 > gx: break
			kappe(Vector2(x, size.y - 62), h[0]); draw_string_outline(f, Vector2(x + kb + 7, size.y - 41), h[1], 0, -1, 17, 5, Color(0, 0, 0, 0.6)); draw_string(f, Vector2(x + kb + 7, size.y - 41), h[1], 0, -1, 17); x += kb + w + 24
	func _tacho(a: Auto, f: Font) -> void:
		var v := absf(a.v) * 3.6; var t := str(roundi(v)); var r := 62.0; var m := Vector2(size.x / 2, size.y - 84); var k := clampf(absf(a.v) / a.t.max, 0, 1); draw_circle(m, r + 8, Color(0.05, 0.03, 0.05, 0.55), true, -1, true); draw_arc(m, r - 2, PI * 0.75, PI * 2.25, 48, Color(1, 1, 1, 0.18), 9, true); if k > 0.01: draw_arc(m, r - 2, PI * 0.75, PI * (0.75 + 1.5 * k), 48, Bau.GELB.lerp(Color("#ff3a1a"), smoothstep(0.6, 1.0, k)), 9, true)
		draw_string(ui.schrift, m + Vector2(-r, 10), t, HORIZONTAL_ALIGNMENT_CENTER, r * 2, 36); draw_string(f, m + Vector2(-r, 34), "km/h", HORIZONTAL_ALIGNMENT_CENTER, r * 2, 15, Color(1, 1, 1, 0.7))
	func _stand(s: Node, k: Kampf, f: Font) -> void: # Karte neben der Minikarte: Level, Bananen, Leben, Schild
		var p := ui.mini.position + Vector2(ui.mini.gr * 2 + 14, 0); var b := minf(300, ui.knopf.tasche.mitte.x - ui.knopf.tasche.r - 14 - p.x) if size.y <= size.x else minf(320, ui.knopf.pause.mitte.x - ui.knopf.pause.r - 12 - p.x); fl(Rect2(p, Vector2(b, 106)), Color(0.05, 0.03, 0.05, 0.5), 18)
		var st: int = s.stufe_xp(); var xa := 60.0 * (st - 1) * (st - 1); var m := p + Vector2(31, 29); draw_circle(m, 19, Color(0, 0, 0, 0.5), true, -1, true); draw_arc(m, 20, -PI / 2, PI * 1.5, 32, Color(1, 1, 1, 0.2), 4, true); draw_arc(m, 20, -PI / 2, -PI / 2 + TAU * clampf((s.xp - xa) / (60.0 * st * st - xa), 0.01, 1), 32, Bau.GELB, 4, true); draw_string(ui.schrift, m + Vector2(-19, 7), str(st), HORIZONTAL_ALIGNMENT_CENTER, 38, 19)
		if s.auto and size.y > size.x: Zeichen.male(self, "gas", p + Vector2(76, 29), 24, Bau.GELB); draw_string(ui.schrift, p + Vector2(96, 38), "%d km/h" % roundi(absf(s.auto.v) * 3.6), 0, -1, 25)
		else: Zeichen.male(self, "banane", p + Vector2(76, 29), 24, Bau.GELB); draw_string(f, p + Vector2(94, 37), str(s.bananen), 0, -1, 22)
		if not ui.touch: Zeichen.male(self, "gold", p + Vector2(b - 82, 29), 22, Color("#ff9a10")); balk(Rect2(p + Vector2(b - 66, 23), Vector2(52, 12)), s.macht.kraft / 100, Color("#ff8a10").lerp(Color.WHITE, 0.5 + 0.5 * sin(s.beat * TAU) if s.macht.kraft >= 100 or s.macht.an else 0.0))
		var lv: float = clampf(k.leben / k.voll(), 0, 1); Zeichen.male(self, "herz", p + Vector2(24, 66), 20, Color("#ff5a5a")); balk(Rect2(p + Vector2(42, 56), Vector2(b - 56, 20)), lv, Color("#5ad04a") if lv > 0.3 else Color("#ff4a3a")); draw_string(f, p + Vector2(42, 72), str(ceili(maxf(0, k.leben))), HORIZONTAL_ALIGNMENT_CENTER, b - 56, 15); Zeichen.male(self, "schild", p + Vector2(24, 90), 17, Color("#5ab4ff")); balk(Rect2(p + Vector2(42, 84), Vector2(b - 56, 11)), k.schild / 100, Color("#3fa4ff"))
	func feld() -> Rect2: var b := minf(size.x - 40, 760); return Rect2((size.x - b) / 2, size.y * (0.5 if size.y > size.x else 0.56), b, 150)
	func weiter(d: int) -> void: var l := waffen(); ui.spiel.kampf.nimm(l[posmod(l.find(ui.spiel.kampf.hand) + d, l.size())])
	func mitte(t: String, y: float, g: int, c: Color, f: Font = null) -> void:
		f = f if f else get_theme_default_font(); var w := f.get_string_size(t, 0, -1, g).x
		if w > size.x - 40: g = int(g * (size.x - 40) / w); w = f.get_string_size(t, 0, -1, g).x
		draw_string_outline(f, Vector2((size.x - w) / 2, y), t, 0, -1, g, 8, Color(0, 0, 0, 0.7)); draw_string(f, Vector2((size.x - w) / 2, y), t, 0, -1, g, c)
	func _kampf(k: Kaefig, dt: float) -> void: # Balken wie am Kampfautomaten
		var rand: float = size.x - ui.knopf.pause.mitte.x + ui.knopf.pause.r + 18 if size.x > size.y else 24.0; var b := size.x / 2 - 42 - rand; var y := 34.0 if size.x > size.y else 190.0
		for i in 2:
			var p: Dictionary = k.K[i]; var x := rand if i == 0 else size.x - rand - b; var v: float = p.hp / p.max; draw_rect(Rect2(x - 4, y - 4, b + 8, 34), Color(0, 0, 0, 0.75)); draw_rect(Rect2(x, y, b, 26), Color("#5a0c10")); draw_rect(Rect2(x + (b * (1 - v) if i == 0 else 0.0), y, b * v, 26), Color("#ffb80a") if v > 0.3 else Color("#ff4a2a"))
			var kx := x if i == 0 else x + b * 0.4; var kb: float = b * 0.6 * p.kraft / 100; draw_rect(Rect2(kx, y + 36, b * 0.6, 9), Color(0, 0, 0, 0.6)); draw_rect(Rect2(kx if i == 0 else x + b - kb, y + 36, kb, 9), Color("#40c8ff") if p.kraft < 100 else Color.WHITE)
			var w := ui.schrift.get_string_size(p.n, 0, -1, 24).x; var tx := x if i == 0 else x + b - w; draw_string_outline(ui.schrift, Vector2(tx, y + 72), p.n, 0, -1, 24, 7, Color(0, 0, 0, 0.8)); draw_string(ui.schrift, Vector2(tx, y + 72), p.n, 0, -1, 24)
			for j in 2: draw_circle(Vector2(x + (b - 14 - j * 26 if i == 0 else 14 + j * 26), y + 62), 9, Color("#ffb80a") if k.siege[i] > j else Color(0, 0, 0, 0.6))
			if p.kombo > 1: mitte("%d TREFFER" % p.kombo, y + 120, 34, Color("#ffcf3a") if i == 0 else Color("#ff5a3a"), ui.schrift)
		mitte(str(ceili(maxf(0, k.zeit))), y + 28, 40, Color.WHITE, ui.schrift)
		if gross[2] > 0: gross[2] -= dt; var a := clampf(gross[2] * 1.5, 0, 1); mitte(gross[0], size.y * 0.42, 96, Color(1, 0.72, 0.04, a), ui.schrift); mitte(gross[1], size.y * 0.42 + 46, 28, Color(1, 1, 1, a))
		_zahlen(ui.spiel, dt)
	func _zahlen(s: Node, dt: float) -> void:
		for z: Array in zahlen.duplicate():
			z[2] -= dt
			if z[2] <= 0: zahlen.erase(z); continue
			var p: Vector3 = z[0] + Vector3(0, (0.7 - z[2]) * 1.6 + 0.4, 0)
			if not s.cam.is_position_behind(p): var q: Vector2 = s.cam.unproject_position(p); draw_string_outline(ui.schrift, q, z[1], 0, -1, 30, 7, Color(0, 0, 0, 0.7)); draw_string(ui.schrift, q, z[1], 0, -1, 30, Color(1, 0.85, 0.2, minf(1, z[2] * 3)))
	func _scan(s: Node, f: Font) -> void: # Marken durch die Waende und das Ziel zum Hacken
		var y: Cyber = s.cyber; if y.an <= 0: return
		for q: Array in y.bild:
			if s.cam.is_position_behind(q[0]): continue
			var m: Vector2 = s.cam.unproject_position(q[0]); if not Rect2(Vector2.ZERO, size).has_point(m): continue
			var a: float = minf(1, y.an) * clampf(1.2 - q[4] / 160, 0.3, 1); var c := Color(q[2], a); var g: float = clampf(220 / maxf(4, q[4]), 5, 26) * q[3]; var P := PackedVector2Array([m + Vector2(0, -g), m + Vector2(g, 0), m + Vector2(0, g), m + Vector2(-g, 0), m + Vector2(0, -g)]); draw_polyline(P, c, 2.5, true); if q[4] < 70 or q[3] >= 1: draw_string_outline(f, m + Vector2(g + 6, 5), "%s  %d m" % [q[1], q[4]], 0, -1, 15, 5, Color(0, 0, 0, a * 0.7)); draw_string(f, m + Vector2(g + 6, 5), "%s  %d m" % [q[1], q[4]], 0, -1, 15, c)
		if y.ziel.size() and not s.cam.is_position_behind(y.ziel.p):
			var m: Vector2 = s.cam.unproject_position(y.ziel.p); var g := 34 + 4 * sin(s.beat * TAU); var c := Color("#ff30b0") if y.akku >= 1 else Color(0.7, 0.7, 0.7)
			for e: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]: draw_line(m + e * g, m + e * g - Vector2(e.x * 14, 0), c, 4); draw_line(m + e * g, m + e * g - Vector2(0, e.y * 14), c, 4)
			var t: String = y.ziel.n + ("" if ui.touch else "  ·  " + ui.E.name_("scan")); var w := f.get_string_size(t, 0, -1, 20).x; draw_string_outline(f, m + Vector2(-w / 2, g + 28), t, 0, -1, 20, 6, Color(0, 0, 0, 0.8)); draw_string(f, m + Vector2(-w / 2, g + 28), t, 0, -1, 20, c); for i in 3: draw_rect(Rect2(m.x - 33 + i * 23, m.y + g + 36, 20, 7), c if y.akku >= i + 1 else Color(0, 0, 0, 0.5))
	func _draw() -> void:
		var s: Node = ui.spiel; var k: Kampf = s.kampf; var dt := get_process_delta_time(); var f := get_theme_default_font(); var hoch := size.y > size.x
		if ui.rot > 0: ui.rot = maxf(0, ui.rot - dt * 1.3); for i in 7: draw_rect(Rect2(Vector2.ONE * i * 7, size - Vector2.ONE * i * 14), Color(0.9, 0.05, 0.08, ui.rot * (0.5 - i * 0.07)), false, 14)
		if ui.menu or ui.gross: return
		if s.kaefig.an: _kampf(s.kaefig, dt); return
		_stand(s, k, f); if s.auto and not hoch: _tacho(s.auto, f)
		if not ui.touch: _tasten(f)
		var oben: float = ui.rand.y + (290.0 if hoch else 48.0)
		_scan(s, f)
		var bo: Dictionary = s.keller.titan if s.keller.titan.size() else s.welt.balken()
		if bo.size(): var bb := minf(620, size.x - 60) if hoch else clampf(size.x - 1120, 320, 620); var by := oben + 14; balk(Rect2((size.x - bb) / 2, by, bb, 24), maxf(0, bo.hp / bo.max), Color("#ff3a1a")); mitte(bo.get("n", "Basstitan").to_upper(), by - 12, 26, Color.WHITE, ui.schrift)
		elif s.welt.text() and not s.einsatz.an: pille(s.welt.text(), oben, 23, Color("#d8b0ff"))
		elif s.aufgabe.text() and not s.einsatz.an: pille(s.aufgabe.text(), oben, 22, Color("#ffd98a"))
		if s.aufgabe.dialog.size():
			var D: Dictionary = s.aufgabe.dialog; var r := feld(); draw_style_box(Oberflaeche.kasten(Color(0.06, 0.035, 0.05, 0.93), 18), r); draw_rect(Rect2(r.position + Vector2(18, 0), Vector2(90, 5)), Bau.GELB); draw_string(ui.schrift, r.position + Vector2(24, 40), D.n, 0, -1, 26, Bau.GELB); draw_multiline_string(f, r.position + Vector2(24, 76), D.z[D.i], 0, r.size.x - 48, 24, 3); var wt := "Tippen" if ui.touch else ui.E.name_("nutzen") + " weiter"; draw_string(f, r.end - Vector2(120, 16), wt, 0, -1, 18, Color(1, 1, 1, 0.6))
		if s.einsatz.an and s.einsatz.text: pille(s.einsatz.text, oben if bo.is_empty() else oben + 78, 24, Color.WHITE)
		elif s.gassen.text().size(): var gt: Array = s.gassen.text(); mitte(gt[0], size.y * 0.27, 40, Bau.GELB, ui.schrift); mitte(gt[1] + ("" if ui.touch else "  ·  " + ui.E.name_("nutzen")), size.y * 0.27 + 36, 23, Color.WHITE)
		elif s.einsatz.nahe: var e: Dictionary = Einsatz.ORTE[s.einsatz.nahe]; mitte(e.n, size.y * 0.27, 46, Bau.GELB, ui.schrift); mitte(e.text, size.y * 0.27 + 40, 23, Color.WHITE); mitte("%d Bananen Belohnung%s" % [e.lohn, "" if ui.touch else "  ·  %s starten" % ui.E.name_("nutzen")], size.y * 0.27 + 74, 21, Color(1, 1, 1, 0.8))
		if gross[2] > 0: gross[2] -= dt; var a := clampf(gross[2] * 1.5, 0, 1); var gy := size.y * (0.5 if hoch else 0.36); mitte(gross[0], gy, 84, Color(1, 0.72, 0.04, a), ui.schrift); mitte(gross[1], gy + 46, 28, Color(1, 1, 1, a))
		_zahlen(s, dt)
		if karte[3] > 0: # Fundkarte in der Farbe der Seltenheit
			karte[3] -= dt; var ka := clampf(karte[3] * 2, 0, 1); var kf: Color = karte[2]; var kb := minf(size.x - 40, maxf(330, ui.schrift.get_string_size(karte[0], 0, -1, 24).x + 60)); var kr := Rect2((size.x - kb) / 2, size.y * 0.17 - (1 - ka) * 20, kb, 76); draw_rect(kr, Color(0.06, 0.035, 0.05, 0.88 * ka)); draw_rect(Rect2(kr.position, Vector2(8, kr.size.y)), Color(kf, ka)); draw_rect(kr, Color(kf, 0.7 * ka), false, 2)
			draw_string(ui.schrift, kr.position + Vector2(26, 34), karte[0], 0, kb - 40, 24, Color(kf.lightened(0.25), ka)); draw_string(f, kr.position + Vector2(26, 62), karte[1], 0, kb - 40, 18, Color(1, 1, 1, ka))
		var ko: Array[String] = s.laden.korb
		if ko.size(): # Einkaufskorb
			var r := Rect2(size.x - 330, 150 if not hoch else 380, 310, 54 + ko.size() * 26); draw_style_box(Oberflaeche.kasten(Color(0.06, 0.035, 0.05, 0.85), 14), r); draw_string(ui.schrift, r.position + Vector2(18, 32), "Korb: %d" % s.laden.preis(), 0, -1, 22, Bau.GELB)
			for i in ko.size(): var w: Dictionary = Laden.WARE[ko[i]]; draw_string(f, r.position + Vector2(18, 60 + i * 26), w.n, 0, 230, 18, Color("#" + w.f).lightened(0.4)); draw_string(f, r.position + Vector2(262, 60 + i * 26), str(w.p), 0, -1, 18)
		if s.mech(): # Fadenkreuz und Treibstoff
			var m := size / 2; for i in 4: draw_arc(m, 24, i * PI / 2 + 0.25, (i + 1) * PI / 2 - 0.25, 10, Color("#40d8ff"), 3)
			draw_circle(m, 2.5, Color.WHITE); draw_rect(Rect2(m.x - 60, m.y + 44, 120, 7), Color(0, 0, 0, 0.5)); draw_rect(Rect2(m.x - 60, m.y + 44, 120 * s.auto.treib, 7), Color("#40d8ff")); var fr: int = 12 - s.salve % 12; for i in 12: draw_rect(Rect2(m.x - 60 + i * 10.2, m.y + 56, 7, 9), Color("#ffb80a") if i < fr and k.sperre < 0.5 else Color(0, 0, 0, 0.5))
		if s.auto or s.mit: return
		if s.rucksack.tank < 1 and s.rucksack.da: var m := size / 2; draw_rect(Rect2(m.x - 60, m.y + 120, 120, 8), Color(0, 0, 0, 0.5)); draw_rect(Rect2(m.x - 60, m.y + 120, 120 * s.rucksack.tank, 8), Color("#40c8ff"))
		var l := waffen()
		for i in l.size():
			var r := platz(i, l.size()); if not r.has_area(): continue
			var an: bool = l[i] == k.hand; var c := Color("#1d1a20") if an else Color.WHITE; fl(r, Color(1, 0.72, 0.04, 0.95) if an else Color(0.05, 0.03, 0.05, 0.6), 14, Color(1, 1, 1, 0.7 if an else 0.16)); var u: String = str(k.mag[l[i]]) if k.mag.has(l[i]) else str(k.stoff) if l[i] == "bauen" else ""; Zeichen.male(self, l[i], r.get_center() - Vector2(0, r.size.y * (0.12 if u else 0.0)), r.size.x * 0.52, c)
			if u: draw_string(f, r.position + Vector2(0, r.size.y - 8), u, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 18, c if an else Bau.GELB)
			if not ui.touch: draw_string(f, r.position + Vector2(7, 17), str((Kampf.REIHE.find(l[i]) + 1) % 10), 0, -1, 13, Color(c, 0.7))
		if k.bewaffnet():
			var m := size / 2; var w := (3 if ui.zielt else 7) + k.kreuz * 16
			if k.schiesst(): for d: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]: draw_line(m + d * w, m + d * (w + 11), Color(0, 0, 0, 0.6), 5); draw_line(m + d * w, m + d * (w + 11), Color.WHITE, 2.5)
			draw_circle(m, 2.5, Color.WHITE)
			if k.treffer_t > 0: for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]: draw_line(m + d * 9, m + d * 18, Color("#ffcf3a"), 4)
			if k.schiesst(): var t := "lädt …" if k.laden > 0 else "%d / %d" % [k.mag[k.hand], k.muni]; draw_string_outline(f, m + Vector2(26, 34), t, 0, -1, 20, 5, Color(0, 0, 0, 0.6)); draw_string(f, m + Vector2(26, 34), t, 0, -1, 20, Color.WHITE)
		if zusatz[1] > 0: zusatz[1] -= dt; mitte(zusatz[0], size.y / 2 + 70, 24, Color(1, 0.8, 0.3, minf(1, zusatz[1] * 3)))
class Rund extends Control: # runder Knopf mit Symbol, dazu klein das Wort
	var r := 60.0; var mitte := Vector2.ZERO; var farbe := Color.WHITE; var text := ""; var finger := LEER; var ui: Oberflaeche; var was := ""; var bild := ""; var fest := false; var voll := -1.0
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func setze(t: String, b := "") -> void: if t != text or b != bild: text = t; bild = b; queue_redraw()
	func _draw() -> void:
		var an := finger != LEER or fest; var de: float = ui.E.w.deckung if not was in ["pause", "tasche"] else 0.9; var g := r * (0.94 if finger != LEER else 1.0); var haupt := was in ["sprung", "feuer", "nutzen"] or an or voll >= 1; var c := farbe if haupt else Color(0.08, 0.05, 0.08); c.a = de * (1.0 if haupt else 0.72); if an: c = c.lightened(0.25)
		draw_circle(mitte + Vector2(0, 3), g, Color(0, 0, 0, 0.25 * de), true, -1, true); draw_circle(mitte, g, c, true, -1, true); draw_arc(mitte, g - 2, 0, TAU, 56, Color(1, 1, 1, 0.35 * de), 2.5, true); if voll >= 0 and voll < 1: draw_arc(mitte, g - 3, -PI / 2, -PI / 2 + TAU * voll, 48, farbe, 6, true)
		var f := get_theme_default_font(); var s := Color("#1d1a20") if haupt and farbe.get_luminance() > 0.45 else Color.WHITE; if not haupt and farbe.get_luminance() < 0.9 and not was in ["pause", "tasche"]: s = farbe.lightened(0.2)
		var wort: bool = ui.E.w.schrift and text != "" or bild == ""; var gr := int(clampf(r * 0.34, 14, 22)); var w := f.get_string_size(text, 0, -1, gr).x; if w > r * 1.62: gr = int(gr * r * 1.62 / w)
		if bild: Zeichen.male(self, bild, mitte - Vector2(0, r * 0.2 if wort else 0.0), r * (0.82 if wort else 1.05), s)
		if wort: draw_string(f, mitte + Vector2(-r, r * 0.56 if bild else gr * 0.35), text, HORIZONTAL_ALIGNMENT_CENTER, r * 2, gr, s)
class MiniKarte extends Control:
	var gr := 118.0; var ui: Oberflaeche; var tex: Texture2D
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func _draw() -> void:
		if not tex: tex = ui.plan_bild()
		var s: Node = ui.spiel; var p: Vector2 = s._p(); var m := Vector2.ONE * gr; var z := (0.34 if s.auto else 0.6) * gr / 118; var w := s.blick.x + PI as float; var uv := PackedVector2Array(); var P := PackedVector2Array(); var dr := func(q: Vector2) -> Vector2: return m + ((q - p) * z).rotated(w)
		for i in 40: var d := Vector2.from_angle(i / 40.0 * TAU) * (gr - 4); P.append(m + d); uv.append((p + d.rotated(-w) / z - Vector2(Geo.X0, Geo.Z0)) / Vector2(Geo.W, Geo.H))
		draw_circle(m, gr, Color("#140c12")); draw_colored_polygon(P, Color.WHITE, uv, tex); var rein := func(q: Vector2) -> Vector2: return m + (q - m).limit_length(gr - 12)
		if s.pfad.size() > 1:
			var l := PackedVector2Array([m])
			for q: Vector2 in s.pfad:
				var u: Vector2 = dr.call(q)
				l.append(rein.call(u))
				if u.distance_to(m) > gr - 12:
					break
			if l.size() > 1: draw_polyline(l, Color("#ff2f4a"), 5, true)
		for id: String in s.rennen.S:
			var S0: Rennen.Strecke = s.rennen.S[id]
			if p.distance_to(S0.p[0]) < 260:
				var l := PackedVector2Array()
				for i in range(0, S0.n + 3, 3):
					var u: Vector2 = dr.call(S0.p[i % S0.n])
					if u.distance_to(m) < gr - 8: l.append(u)
					elif l.size() > 1: draw_polyline(l, Color(1, 1, 1, 0.75), 3); l = PackedVector2Array()
					else: l = PackedVector2Array()
				if l.size() > 1: draw_polyline(l, Color(1, 1, 1, 0.75), 3)
		for g: Dictionary in s.rennen.gegner: if g.n != "Du": var u: Vector2 = dr.call(g.c.pos()); if u.distance_to(m) < gr - 8: draw_circle(u, 5, Color("#ff6a3a"))
		for c: Auto in s.polizei: draw_circle(rein.call(dr.call(c.pos())), 7, Color("#4aa8ff"))
		draw_circle(rein.call(dr.call(Vector2(0, 20))), 8, Bau.GELB)
		var D: PackedByteArray = s.netz.dichte # wo gerade wie viele Mitspieler sind
		for i in range(0, D.size() - 2, 3): var u: Vector2 = dr.call(Vector2(-5400 + D[i] * 64 + 32, -6900 + D[i + 1] * 64 + 32)); if u.distance_to(m) < gr - 8: draw_circle(u, 5 + 3 * log(1 + D[i + 2]), Color(0.69, 0.44, 1, 0.3))
		for g: Dictionary in s.netz.andere.values(): if g.da: draw_circle(rein.call(dr.call(Vector2(g.x, g.z))), 7, Color("#ff5a5f") if g.get("rot", false) else Color("#b070ff")); draw_arc(rein.call(dr.call(Vector2(g.x, g.z))), 7, 0, TAU, 20, Color.WHITE, 2)
		for g: Dictionary in s.kampf.gegner: if Vector2(g.x, g.z).distance_to(p) * z < gr: draw_circle(dr.call(Vector2(g.x, g.z)), 5, Color("#ff3a3a"))
		for id: String in Aufgabe.WER: var ao: Vector2 = dr.call(Aufgabe.WER[id].p); if ao.distance_to(m) < gr - 8: draw_circle(ao, 6, Color("#ffe07a")); draw_circle(ao, 2.5, Color("#3a1a06"))
		if s.einsatz.an == "": for id: String in Einsatz.ORTE: var eo: Vector2 = dr.call(Einsatz.ORTE[id].ort); if eo.distance_to(m) < gr - 8: draw_circle(eo, 7, Color("#38d6ff"))
		for id: String in Welt.SCHREINE: var so: Vector2 = dr.call(Welt.SCHREINE[id].ort); if so.distance_to(m) < gr - 8: draw_circle(so, 6, Color("#ffc22a") if s.welt.geloest.has(id) else Color("#c080ff"))
		for id: String in Welt.BOSSE: var so: Vector2 = dr.call(Welt.BOSSE[id].ort); if so.distance_to(m) < gr - 8 and not s.welt.tot.has(id): draw_circle(so, 9, Color("#ff3010")); draw_circle(so, 4, Color("#300000"))
		for id: String in s.laden.tueren: var lo: Vector2 = dr.call(s.laden.tueren[id].p); if lo.distance_to(m) < gr - 8: draw_circle(lo, 6, Color("#60e080"))
		if s.einsatz.an == "royale" or s.netz.runde.laeuft: draw_arc(dr.call(s.einsatz.kreis.c), s.einsatz.kreis.r * z, 0, TAU, 64, Color("#ff5a3a"), 3)
		for b: Dictionary in s.gassen.bus.B: var u: Vector2 = dr.call(b.m); if u.distance_to(m) < gr - 8: draw_rect(Rect2(u - Vector2(7, 5), Vector2(14, 10)), Color("#ff3a3a")); draw_rect(Rect2(u - Vector2(7, 5), Vector2(14, 10)), Color.WHITE, false, 2)
		draw_circle(dr.call(s.bahn.mitte()), 7, Color.WHITE) if dr.call(s.bahn.mitte()).distance_to(m) < gr - 8 else null; if s.ziel != null: draw_circle(rein.call(dr.call(s.ziel)), 8, Color("#ff2f4a"))
		var a: float = w - (s.auto.a if s.auto else s.me.a) + PI; draw_set_transform(m, a); draw_colored_polygon(PackedVector2Array([Vector2(0, -13), Vector2(9, 10), Vector2(0, 5), Vector2(-9, 10)]), Color.WHITE); draw_set_transform(Vector2.ZERO); draw_arc(m, gr - 2, 0, TAU, 64, Color("#f6efe4"), 4, true)
class GrosseKarte extends Control:
	var ui: Oberflaeche; var mitte: Vector2; var z := 0.35; var weg := 99.0; var finger := {}
	func _ready() -> void: mitte = ui.spiel._p(); mouse_filter = MOUSE_FILTER_STOP; var b := ui.taste("Zurück", ui.karte_zu, 26); b.position = Vector2(20, 20); add_child(b); var t := ui.text("Tippe auf die Karte, um ein Ziel zu setzen", 24); t.position = Vector2(200, 32); add_child(t)
	func bild(q: Vector2) -> Vector2: return size / 2 + (q - mitte) * z
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("#140c12")); draw_texture_rect(ui.plan_bild(), Rect2(bild(Vector2(Geo.X0, Geo.Z0)), Vector2(Geo.W, Geo.H) * z), false); var s: Node = ui.spiel; var l := PackedVector2Array(); for q: Vector2 in s.pfad: l.append(bild(q))
		if l.size() > 1: draw_polyline(l, Color("#ff2f4a"), 6, true)
		var feld: Array[Rect2] = [Rect2(0, 0, size.x, 70)]; var worte := []
		for id: String in Geo.ORTE: var q := bild(Geo.ort(id)); draw_circle(q, 9, Bau.GELB); worte.append([q, Geo.ORTE[id][0], 20, Color.WHITE])
		for id: String in Einsatz.ORTE: var q := bild(Einsatz.ORTE[id].ort); draw_circle(q, 13, Color("#38d6ff")); draw_circle(q, 7, Color("#0b2c3a")); worte.append([q, Einsatz.ORTE[id].n, 19, Color("#8be8ff")])
		for id: String in Welt.SCHREINE: var q := bild(Welt.SCHREINE[id].ort); draw_circle(q, 10, Color("#ffc22a") if s.welt.geloest.has(id) else Color("#c080ff")); worte.append([q, Welt.SCHREINE[id].n, 18, Color("#e0c0ff")])
		for id: String in Welt.BOSSE: var q := bild(Welt.BOSSE[id].ort); draw_circle(q, 13, Color("#ff3010")); draw_circle(q, 6, Color("#300000")); worte.append([q, Welt.BOSSE[id].n, 20, Color("#ff9a80")])
		for id: String in s.laden.tueren: var q := bild(s.laden.tueren[id].p); draw_circle(q, 9, Color("#60e080")); worte.append([q, Laden.ORTE[id].n.capitalize(), 17, Color("#b0ffc0")])
		if z > 0.35: for d: Dictionary in s.gassen.L: var q := bild(d.p); draw_circle(q, 6, Color("#ff9ad0")); worte.append([q, d.name.capitalize(), 15, Color("#ffd0ea")])
		for h: Dictionary in s.gassen.bus.halte: var q := bild(h.p); draw_rect(Rect2(q - Vector2(5, 5), Vector2(10, 10)), Color("#ffb80a")); if z > 0.2: worte.append([q, "Bus " + h.n, 15, Color("#ffe07a")])
		for b: Dictionary in s.gassen.bus.B: var q := bild(b.m); draw_rect(Rect2(q - Vector2(8, 6), Vector2(16, 12)), Color("#c01a22")); draw_rect(Rect2(q - Vector2(8, 6), Vector2(16, 12)), Color.WHITE, false, 2)
		for w: Array in worte: _wort(w, feld)
		draw_circle(bild(s._p()), 11, Color.WHITE); draw_circle(bild(s._p()), 7, Color("#e0262c")); if s.ziel != null: draw_circle(bild(s.ziel), 11, Color("#ff2f4a"))
	func _wort(w: Array, feld: Array[Rect2]) -> void: # Beschriftung dort, wo Platz ist, sonst erst beim Hineinzoomen
		var b: Vector2 = ui.schrift.get_string_size(w[1], 0, -1, w[2]); var q: Vector2 = w[0]
		for d: Vector2 in [Vector2(16, -b.y / 2), Vector2(-16 - b.x, -b.y / 2), Vector2(-b.x / 2, 14), Vector2(-b.x / 2, -14 - b.y), Vector2(12, 12), Vector2(12, -12 - b.y)]:
			var r := Rect2(q + d, b).grow(1); if feld.any(func(o: Rect2) -> bool: return o.intersects(r)): continue
			feld.append(r); var p := q + d + Vector2(0, ui.schrift.get_ascent(w[2])); draw_string_outline(ui.schrift, p, w[1], 0, -1, w[2], 6, Color(0, 0, 0, 0.8)); draw_string(ui.schrift, p, w[1], 0, -1, w[2], w[3]); return
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventScreenDrag or e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION and e.button_mask & 1: mitte -= e.relative / z / (maxi(1, finger.size()) if e is InputEventScreenDrag else 1); weg += e.relative.length(); 
		if e is InputEventScreenDrag:
			if finger.size() == 2 and finger.has(e.index): var o: Vector2 = finger[finger.keys()[0] if finger.keys()[1] == e.index else finger.keys()[1]]; zoom(e.position.distance_to(o) / maxf(1, finger[e.index].distance_to(o)))
			finger[e.index] = e.position
		if e is InputEventScreenTouch:
			if e.pressed: finger[e.index] = e.position; weg = 0.0 if finger.size() == 1 else 99.0
			else: finger.erase(e.index); if weg < 12 and finger.is_empty(): waehle(e.position)
		if e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION:
			if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: zoom(1.15)
			elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: zoom(1 / 1.15)
			elif e.button_index == MOUSE_BUTTON_LEFT:
				if e.pressed:
					weg = 0
				elif weg < 8: waehle(e.position)
		queue_redraw()
	func zoom(k: float) -> void: z = clampf(z * k, 0.08, 1.6)
	func waehle(q: Vector2) -> void: ui.spiel.setz_ziel(mitte + (q - size / 2) / z); ui.karte_zu()
