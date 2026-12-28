class_name Oberflaeche extends Control
# Anzeigen, Touch-Steuerung, Karte und Menue. Laeuft im Browser, als App und am PC gleich.
var spiel: Node; var stand := 0.0; var bremse := false; var rot := 0.0; var anzeige := Anzeige.new(); var schrift: Font
var mini := MiniKarte.new(); var knopf := {}; var texte := {}; var knueppel := {an = false, id = 0, start = Vector2.ZERO, jetzt = Vector2.ZERO}; var blickId := 0; var blick_an := false; var maus_zieht := false; var maus_weg := 0.0; var hinweis := 0.0; var menu: Control; var gross: Control; var touch := false; var lade_feld: Control; var balken := ProgressBar.new(); var plan: ImageTexture
const HUB := 95.0; const LEER := -999999 # Fingernummern koennen am iPhone auch negativ sein
const DUNKEL := Color(0.078, 0.047, 0.07, 0.72)
func _init() -> void: set_anchors_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; schrift = load("res://schrift/bowlby.woff2")
static func kasten(c: Color, r := 14, rand := 12.0) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(r); s.content_margin_left = rand; s.content_margin_right = rand; s.content_margin_top = rand * 0.6; s.content_margin_bottom = rand * 0.6; return s
func text(t: String, gr := 26, c := Color("#f6efe4"), titel := false) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", gr); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.65)); l.add_theme_constant_override("outline_size", 6); l.mouse_filter = MOUSE_FILTER_IGNORE
	if titel: l.add_theme_font_override("font", schrift)
	return l
func taste(t: String, f: Callable, gr := 30, c := Color("#e0262c")) -> Button:
	var b := Button.new(); b.text = t; b.add_theme_font_size_override("font_size", gr); b.add_theme_font_override("font", schrift); b.focus_mode = FOCUS_NONE
	for s: String in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(s, kasten(c.darkened(0.2) if s == "pressed" else c.lightened(0.08) if s == "hover" else c, 16, 24))
	for s: String in ["font_color", "font_hover_color", "font_pressed_color"]: b.add_theme_color_override(s, Color("#1d1a20") if c.get_luminance() > 0.45 else Color("#f6efe4"))
	b.pressed.connect(f); return b
func _ready() -> void:
	touch = DisplayServer.is_touchscreen_available() or spiel.probe.has("touch"); _masse(); lade_feld = ColorRect.new(); lade_feld.color = Color("#140c12"); lade_feld.set_anchors_preset(PRESET_FULL_RECT); add_child(lade_feld); var v := VBoxContainer.new(); v.set_anchors_and_offsets_preset(PRESET_CENTER); v.grow_horizontal = GROW_DIRECTION_BOTH; v.grow_vertical = GROW_DIRECTION_BOTH; v.add_theme_constant_override("separation", 22); lade_feld.add_child(v)
	var t := text("AFFENKÄFIG", 74, Color("#ffb80a"), true); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t); balken.custom_minimum_size = Vector2(420, 16); balken.max_value = 1; balken.show_percentage = false; balken.add_theme_stylebox_override("background", kasten(Color(1, 1, 1, 0.12), 8, 0)); balken.add_theme_stylebox_override("fill", kasten(Color("#e0262c"), 8, 0)); v.add_child(balken); texte.lade = text("", 24); texte.lade.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(texte.lade)
func lade(k: float, t: String) -> void: stand = k; balken.value = k; texte.lade.text = t
func _hud() -> void:
	anzeige.ui = self; add_child(anzeige); mini.ui = self; add_child(mini); for k: Array in [["links", 34], ["alarm", 34], ["strasse", 26], ["ziel", 26], ["toast", 30]]: var l := text("", k[1]); texte[k[0]] = l; add_child(l)
	texte.toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; texte.toast.add_theme_stylebox_override("normal", kasten(DUNKEL, 14, 20)); texte.toast.add_theme_constant_override("outline_size", 0); texte.toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; texte.strasse.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; texte.alarm.add_theme_color_override("font_color", Color("#ff5a5f"))
	for q: Array in [["sprung", "Springen", Color("#ffb80a")], ["feuer", "Tanzen", Color("#e0262c")], ["nutzen", "Einsteigen", Color("#f6efe4")], ["hupe", "Hupe", Color("#f6efe4")], ["pause", "Menü", Color(0.12, 0.08, 0.11, 0.8)], ["gold", "Gold", Color("#ff9a10")], ["scan", "Scan", Color("#20d0f0")], ["tasche", "Tasche", Color(0.12, 0.08, 0.11, 0.8)]]: var b := Rund.new(); b.farbe = q[2]; b.text = q[1]; add_child(b); knopf[q[0]] = b
	var h := text("WASD laufen/fahren  ·  Maus schauen  ·  E ein-/aussteigen  ·  Leertaste springen/driften  ·  F tanzen/hupen  ·  M Karte", 20); add_child(h); texte.hilfe = h; h.visible = not touch; texte.recht = text("Geodaten © GeoBasis-DE / LVermGeoRP, dl-de/by-2-0 (bearbeitet) · Karte © OpenStreetMap", 13, Color(1, 1, 1, 0.55)); texte.recht.add_theme_constant_override("outline_size", 3); add_child(texte.recht); texte.recht.visible = not touch
	resized.connect(_ordnen); _ordnen()
func _ordnen() -> void:
	if not knopf.size(): return
	var s := size; var r := minf(1.0, s.x / 720); var R := 84.0 * r; mini.gr = (118 if s.y > s.x else 88) * r; mini.position = Vector2(20, 24); mini.size = Vector2.ONE * mini.gr * 2
	for q: Array in [["sprung", Vector2(-1.25, -1.35), 1.0], ["feuer", Vector2(-3.05, -1.0), 0.72], ["nutzen", Vector2(-1.1, -3.4), 0.86], ["hupe", Vector2(-3.0, -2.95), 0.6], ["pause", Vector2(-0.8, 0), 0.6], ["gold", Vector2(-4.35, -2.35), 0.52], ["scan", Vector2(-2.72, -4.3), 0.5], ["tasche", Vector2(-2.1, 0), 0.5]]: var b: Rund = knopf[q[0]]; b.r = R * q[2]; b.mitte = Vector2(s.x, s.y) + q[1] * R if not q[0] in ["pause", "tasche"] else Vector2(s.x - (70 if q[0] == "pause" or s.y > s.x else 182) * r, (76 if q[0] == "pause" or s.y <= s.x else 190) * r); b.queue_redraw()
	texte.links.add_theme_font_size_override("font_size", 25 if s.y > s.x else 34); texte.links.position = Vector2(mini.gr * 2 + 40, 30); texte.alarm.position = Vector2(mini.gr * 2 + 40, 140); texte.ziel.position = Vector2(mini.gr * 2 + 40, 180); texte.strasse.position = Vector2(20, mini.gr * 2 + 34); texte.strasse.custom_minimum_size.x = mini.gr * 2; texte.toast.size.x = minf(560, s.x - 60); texte.toast.position = Vector2((s.x - texte.toast.size.x) / 2, s.y * 0.26); texte.hilfe.position = Vector2(24, s.y - 58); texte.recht.position = Vector2(24, s.y - 26)
func toast(t: String) -> void: if texte.has("toast"): texte.toast.text = t; texte.toast.visible = true; hinweis = 2.4
var ort_text := ""
func strasse(t: String) -> void: ort_text = t
func zeige() -> void:
	if not knopf.size(): return
	var a: Auto = spiel.auto; texte.links.text = "%d km/h" % roundi(absf(a.v) * 3.6) if a else "%d Bananen  ·  Level %d" % [spiel.bananen, spiel.stufe_xp()]; texte.alarm.text = "Alarm " + "★".repeat(ceili(spiel.alarm)) if spiel.alarm > 0 else ""; hinweis -= get_process_delta_time(); texte.toast.visible = hinweis > 0 and not menu; texte.toast.position.y = size.y * (0.26 if anzeige.gross[2] <= 0 or size.y > size.x else 0.46)
	if spiel.ziel != null: var d: float = spiel.ziel.distance_to(spiel._p()); texte.ziel.text = ("%.1f km" % (d / 1000)).replace(".", ",") if d > 950 else "%d m" % d
	else: texte.ziel.text = ""
	var tat: String = spiel.tat(); knopf.nutzen.visible = tat != "" and not menu; knopf.nutzen.setze(tat); knopf.nutzen.farbe = Color("#ffb80a") if tat == "Start" else Color("#f6efe4"); knopf.hupe.setze("Abwurf" if a and a.fly else "Hupe"); knopf.sprung.setze(("Hoch" if a.art == "heli" else "Düsen" if a.art == "mech" else "Gas") if a else ("Gleiter" if spiel.me.y > 3 else "Springen")); knopf.feuer.setze(("Runter" if a.art == "heli" else "Raketen" if a.art == "mech" else "Bremse") if a else {"faust": "Tanzen", "hammer": "Schlag", "klinge": "Schlag", "kraft": "Laden", "fern": "Zielen", "bauen": "Setzen"}.get(spiel.kampf.hand, "Feuer")); anzeige.queue_redraw(); knopf.hupe.visible = touch and (a != null and a.art != "mech" or spiel.kaefig.an) and not menu
	texte.strasse.text = "\n".join([ort_text, spiel.netz.zeile()].filter(func(t: String) -> bool: return t != "")) # unter der Minikarte
	if spiel.kaefig.an: knopf.hupe.setze("Tritt"); knopf.feuer.setze("Schlag"); knopf.sprung.setze("Springen")
	elif spiel.schwebt: knopf.sprung.setze("Landen")
	elif not a and (spiel.kampf.hand == "kraft" or spiel.macht.an) and spiel.me.y > 0.5: knopf.sprung.setze("Fliegen")
	var ht := hilfe(a).get_slice("  ·  ", 0); if ht != hilfe_art: hilfe_art = ht; hilfe_t = 22.0 # Tastenhilfe blendet aus, bis sich die Lage aendert
	if not menu: hilfe_t -= get_process_delta_time()
	texte.hilfe.modulate.a = clampf(hilfe_t, 0, 1); texte.hilfe.text = hilfe(a); mini.visible = not spiel.kaefig.an
	for w: String in ["links", "alarm", "ziel", "strasse"]: texte[w].visible = not spiel.kaefig.an
	for k: String in ["sprung", "feuer"]: knopf[k].visible = touch and not menu
	var lauf: bool = touch and not menu and not spiel.kaefig.an; knopf.scan.visible = lauf and Geo.tief != spiel.laden; knopf.scan.setze(spiel.cyber.name_()); knopf.gold.visible = lauf and (spiel.macht.geht() or spiel.macht.an); knopf.gold.setze("Aus" if spiel.macht.an else "Gold"); knopf.tasche.visible = lauf
	if spiel.macht.schlaegt() and not a: knopf.feuer.setze("Strahl")
	bremse = Input.is_key_pressed(KEY_SPACE) or touch and a != null and knopf.feuer.finger != LEER and (a.fly or knopf.sprung.finger != LEER)
var hilfe_art := ""; var hilfe_t := 0.0
func hilfe(a: Auto) -> String: return _hilfe(a) + ("  ·  T rufen, Duell, Royale" if spiel.netz.online() else "")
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
func _hilfe(a: Auto) -> String:
	if spiel.kaefig.an: return "A D bewegen, weg vom Gegner = Block  ·  F oder Maus Schlag (3x = Kombo)  ·  R Tritt  ·  Leertaste springen  ·  E Wurf, bei voller Kraft Spezial"
	var m := "Maus schauen" if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED else "Maus ziehen: umsehen"
	if a and a.art == "mech": return "WASD stapfen  ·  Maus zielt  ·  Klick oder F halten: Raketen  ·  Leertaste halten: Düsen, von oben stampfen  ·  E aussteigen  ·  %s" % m
	if a and a.art == "heli": return "Leertaste hoch  ·  C runter  ·  W A S D fliegen  ·  F Kokosnuss abwerfen  ·  E abspringen  ·  %s" % m
	if a and a.fly: return "W Gas und steigen  ·  S sinken  ·  A D lenken  ·  Leertaste bremsen  ·  E abspringen  ·  %s" % m
	if a: return "W Gas  ·  S Bremse/rückwärts  ·  A D lenken  ·  Leertaste Drift  ·  F Hupe  ·  E aussteigen  ·  %s" % m
	return "WASD laufen  ·  %s  ·  Leertaste springen  ·  E benutzen  ·  1-0 Waffen  ·  V Scan  ·  G Gold  ·  I Tasche  ·  M Karte" % m
func eingabe() -> Vector2:
	if menu or gross: return Vector2.ZERO
	var v := Vector2(float(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - float(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)), float(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)) - float(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)))
	if knueppel.an: v += _knueppel()
	if pad and Input.get_connected_joypads().size(): # erst nach einem Knopfdruck, manche Geraete melden ein Gamepad mit schiefer Mittelstellung
		var j := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
		if j.length() > 0.2: v += j.normalized() * (minf(j.length(), 1) - 0.2) / 0.8
	return v.limit_length(1)
func _knueppel() -> Vector2: # Tote Zone in der Mitte, danach sanft ansteigend
	var d: Vector2 = (knueppel.jetzt - knueppel.start) / HUB; var l := minf(1, d.length())
	return d.normalized() * smoothstep(0.1, 0.85, l) if l > 0.1 else Vector2.ZERO
func hoch_an() -> bool: return not menu and not gross and (Input.is_key_pressed(KEY_SPACE) or touch and knopf.sprung.finger != LEER or pad and Input.is_joy_button_pressed(0, JOY_BUTTON_A)) # Duesen: Sprungtaste halten
func fahren() -> Vector3: # x lenken, y Gas (minus = Bremse/rueckwaerts), z steigen
	var i := eingabe()
	if menu or gross: return Vector3.ZERO
	if spiel.auto and spiel.auto.art == "heli": # eigene Tasten fuer hoch und runter
		var h := float(knopf.sprung.finger != LEER) - float(knopf.feuer.finger != LEER) if touch else float(Input.is_key_pressed(KEY_SPACE)) - float(Input.is_key_pressed(KEY_SHIFT) or Input.is_key_pressed(KEY_C)); return Vector3(i.x, h, -i.y)
	if not touch: return Vector3(i.x, -i.y, -i.y)
	var g := float(knopf.sprung.finger != LEER) - float(knopf.feuer.finger != LEER)
	if g == 0 and absf(i.y) > 0.55: g = -i.y # Wer nur das Steuerkreuz nutzt, faehrt auch
	return Vector3(signf(i.x) * pow(absf(i.x), 1.4), g, -i.y)
func loslassen() -> void: # Menue, Karte oder Fensterwechsel: kein Finger darf haengen bleiben
	knueppel.an = false; blick_an = false; maus_zieht = false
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
	touch = finger; _masse(); if texte.has("hilfe"): texte.hilfe.visible = not touch; texte.recht.visible = not touch
func _masse() -> void: # Knoepfe bleiben hochkant, quer und am PC gleich gross
	var n := 720 if touch else 1000; get_window().content_scale_size = Vector2i(n, n)
func _druck(k: String) -> void:
	match k:
		"sprung": spiel.springen()
		"hupe":
			if spiel.kaefig.an: spiel.kaefig.taste("tritt")
			else: spiel.feuer()
		"feuer": if not spiel.auto or spiel.mech(): spiel.feuer(); spiel.kampf.druck(true)
		"nutzen": spiel.benutzen()
		"gold": spiel.macht.taste()
		"scan": spiel.cyber.taste()
		"tasche": get_viewport().set_input_as_handled(); tasche()
		"pause": get_viewport().set_input_as_handled(); menue()
var finger_t := -9999; var maus_mittel := 0.0; var maus_still := 0; var pad := false
func _input(e: InputEvent) -> void:
	if e is InputEventJoypadButton and e.pressed: _pad(e.button_index); return
	if e is InputEventJoypadButton and e.button_index in [JOY_BUTTON_B, JOY_BUTTON_RIGHT_SHOULDER] or e is InputEventKey and not e.pressed and e.keycode == KEY_F: if spiel.kampf: spiel.kampf.druck(false); return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F11 and not OS.has_feature("web"): _vollbild(); return
	if e is InputEventScreenTouch or e is InputEventScreenDrag: finger_t = Time.get_ticks_msec()
	elif e is InputEventMouse and Time.get_ticks_msec() - finger_t < 900: return # Browser schicken nach jeder Beruehrung noch ein Maus-Ereignis hinterher
	if e is InputEventScreenTouch and e.pressed: modus(true)
	elif (e is InputEventMouseButton and e.pressed and e.device != InputEvent.DEVICE_ID_EMULATION) or (e is InputEventKey and e.pressed and e.keycode in [KEY_W, KEY_A, KEY_S, KEY_D, KEY_UP, KEY_DOWN]): modus(false)
	if e is InputEventScreenTouch and not e.pressed:
		_finger_weg(e.index)
	if not spiel.spielt or menu or gross:
		if e is InputEventKey and e.pressed and not e.echo and spiel.spielt and e.keycode in [KEY_ESCAPE, KEY_M, KEY_I, KEY_TAB]:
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
		elif blick_an and e.index == blickId or e.index == knopf.feuer.finger and (not spiel.auto or spiel.mech()): spiel.drehen(e.relative * (0.55 if spiel.kampf.schiesst() else 0.8))
	elif e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION: _maus(e)
	elif e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION:
		var d: Vector2 = e.screen_relative; var l := d.length(); var t := Time.get_ticks_msec(); var frisch: bool = t - maus_still > 400; maus_still = t
		if l > 90 and (frisch or l > maus_mittel * 6): maus_mittel += 6; return # Ausreisser: Browser melden bei gesperrter Maus manchmal riesige Spruenge
		maus_mittel = lerpf(maus_mittel, l, 0.2); d = d.limit_length(160)
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: spiel.drehen(d * 0.45)
		elif maus_zieht: maus_weg += l; spiel.drehen(d * 0.9)
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E: spiel.benutzen()
			KEY_SPACE: spiel.springen()
			KEY_F: spiel.feuer(); spiel.kampf.druck(spiel.macht.schlaegt() and not spiel.auto or spiel.mech())
			KEY_G: spiel.macht.taste()
			KEY_V: spiel.cyber.taste()
			KEY_I, KEY_TAB: get_viewport().set_input_as_handled(); tasche()
			KEY_B: spiel.welt.stelle_pilz()
			KEY_M: karte_auf()
			KEY_T: funk()
			KEY_R: spiel.kampf.nachladen(); spiel.kaefig.taste("tritt")
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9: spiel.kampf.nimm(Kampf.REIHE[e.keycode - KEY_1])
			KEY_0: spiel.kampf.nimm("bauen")
			KEY_Q: spiel.kampf.nimm("bauen")
			KEY_ESCAPE: menue()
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
	if l > 0.2: spiel.drehen(r.normalized() * pow((minf(l, 1) - 0.2) / 0.8, 1.6) * dt * 430)
func _finger_da(id: int, p: Vector2) -> void:
	_finger_weg(id) # dieselbe Nummer kann nach einem verlorenen Loslassen wiederkommen
	var best := ""; var bd := 1.25
	for k: String in knopf:
		var d: float = knopf[k].mitte.distance_to(p) / knopf[k].r
		if knopf[k].visible and d < bd: bd = d; best = k
	if best == "" and anzeige.tippe(p): return
	if best: knopf[best].finger = id; knopf[best].queue_redraw(); _druck(best)
	elif mini.get_rect().has_point(p): get_viewport().set_input_as_handled(); karte_auf()
	elif p.x < size.x * 0.45 and not knueppel.an: knueppel = {an = true, id = id, start = p, jetzt = p}; queue_redraw()
	elif not blick_an: blick_an = true; blickId = id
func _finger_weg(id: int) -> void:
	if knopf.has("feuer") and knopf.feuer.finger == id: spiel.kampf.druck(false)
	for k: String in knopf: if knopf[k].finger == id: knopf[k].finger = LEER; knopf[k].queue_redraw()
	if knueppel.an and id == knueppel.id: knueppel.an = false; queue_redraw()
	if blick_an and id == blickId: blick_an = false
func _maus(e: InputEventMouseButton) -> void:
	if spiel.kaefig.an and e.pressed and knopf.pause.mitte.distance_to(e.position) > knopf.pause.r * 1.2: spiel.kaefig.taste("schlag" if e.button_index == MOUSE_BUTTON_LEFT else "tritt"); return
	# Ohne Maussperre (eingebettete Seite) dreht Ziehen die Kamera
	var waffe: bool = spiel.kampf.bewaffnet() and not spiel.auto or spiel.mech()
	if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: anzeige.weiter(1 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1); return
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
	if knueppel.an: draw_circle(knueppel.start, HUB, Color(1, 1, 1, 0.12)); draw_arc(knueppel.start, HUB, 0, TAU, 48, Color(1, 1, 1, 0.35), 3, true); draw_circle(knueppel.start + (knueppel.jetzt - knueppel.start).limit_length(HUB), 42, Color(1, 0.72, 0.04, 0.85))
	elif touch and spiel.spielt and not menu and not gross: var m := Vector2(150, size.y - 170); draw_arc(m, HUB, 0, TAU, 48, Color(1, 1, 1, 0.22), 3, true); draw_circle(m, 30, Color(1, 1, 1, 0.14))
func los() -> void:
	if menu: menu.queue_free(); menu = null
	if not knopf.size(): _hud()
	if not spiel.spielt and (spiel.probe.has("raum") or spiel.probe.has("online")): spiel.netz.rein(spiel.netz.raum) # Einladungslink
	spiel.spielt = true; spiel.ton.los(); if not touch and not spiel.probe.has("probe"): Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func menue() -> void:
	loslassen()
	if lade_feld: lade_feld.queue_free(); lade_feld = null
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; menu = ColorRect.new(); menu.color = Color(0.078, 0.047, 0.07, 0.45); menu.set_anchors_preset(PRESET_FULL_RECT); add_child(menu); var c := CenterContainer.new(); c.size_flags_horizontal = SIZE_EXPAND_FILL; c.size_flags_vertical = SIZE_EXPAND_FILL; var ro := ScrollContainer.new(); ro.set_anchors_preset(PRESET_FULL_RECT); ro.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; menu.add_child(ro); ro.add_child(c); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 14); c.add_child(v); var br := minf(size.x - 60, 560); v.custom_minimum_size.x = br
	var t := text("AFFENKÄFIG", int(minf(76, br / 7.4)), Color("#ffb80a"), true); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t); t = text("Mendig, 11. und 12. Juni 2027", 26); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t); v.add_child(taste("Weiter" if spiel.spielt else "Los geht's", los, 38))
	_online(v, br)
	v.add_child(text("Direkt hin", 22)); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 12); g.add_theme_constant_override("v_separation", 12); v.add_child(g)
	for id: String in ["fest", "camp", "bahnhof", "bahn", "rathaus", "keller", "halle", "platz", "drift", "kaefig", "koloss", "waechter", "trommel", "himmel", "ziel", "taxi", "getraenke", "bananen", "abtei", "see", "wand", "vulkan"]: var b := taste({"vulkan": "Der Berg erwacht", "fest": "Festival", "halle": "Kart-Halle", "platz": "Kart draußen", "drift": "Driftplatz", "kaefig": "Käfigkampf", "getraenke": "Getränke-Käfig", "bananen": "Bananenmarkt", "koloss": "Basaltkoloss", "waechter": "Kristallwächter", "trommel": "Klangschrein", "himmel": "Himmelsduell", "ziel": "Zielbahn", "taxi": "Affentaxi"}.get(id, Geo.ORTE[id][0] if Geo.ORTE.has(id) else id), func() -> void: spiel.reise(id); los(), 22, Color("#2b2229")); b.custom_minimum_size.x = br / 2 - 6; g.add_child(b)
	v.add_child(text("Deine Figur", 22)); var f := HFlowContainer.new(); f.add_theme_constant_override("h_separation", 10); f.add_theme_constant_override("v_separation", 10); v.add_child(f); for id: String in Bau.D.looks: var i: Dictionary = Bau.D.looks[id].info; f.add_child(taste(i.name, func() -> void: spiel.neuer_look(id); los(), 17, Color("#ffb80a") if id == spiel.look else Color("#2b2229")))
	var z := HBoxContainer.new(); z.add_theme_constant_override("separation", 12); v.add_child(z); var to := taste("Ton: an" if spiel.ton.an else "Ton: aus", func() -> void: pass, 20, Color("#2b2229")); to.pressed.connect(func() -> void: spiel.ton.stumm(spiel.ton.an); to.text = "Ton: an" if spiel.ton.an else "Ton: aus"); z.add_child(to)
	var gr := taste("Grafik: " + ["sparsam", "mittel", "hoch"][spiel.stufe], func() -> void: spiel.stufe = (spiel.stufe + 1) % 3; spiel.sichern(); get_tree().reload_current_scene(), 20, Color("#2b2229")); z.add_child(gr)
	if not OS.has_feature("web"):
		if not OS.has_feature("mobile"): z.add_child(taste("Vollbild", _vollbild, 20, Color("#2b2229")))
		z.add_child(taste("Beenden", _ende, 20, Color("#2b2229")))
	var q := text("Geodaten © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de (Daten bearbeitet). Kartendaten © OpenStreetMap-Mitwirkende, ODbL. Oberflächen und Himmel zum Teil von Poly Haven, CC0. Godot Engine, MIT-Lizenz. Festival, RheinAudio, EVT Media und TEA Mendig: Schriftzüge im Spiel sind eigene Entwürfe, keine offiziellen Logos.", 15, Color(1, 1, 1, 0.75)); q.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; q.custom_minimum_size.x = br; q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(q)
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
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; gross = GrosseKarte.new(); gross.ui = self; gross.set_anchors_preset(PRESET_FULL_RECT); add_child(gross)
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
	func platz(i: int, n: int) -> Rect2: # hochkant links untereinander, am PC unten rechts, damit die Figur frei steht
		if size.y > size.x: return Rect2(20, 360 + i * (F + 8), F, F)
		var g := minf(F, (size.x - (600.0 if ui.touch else 40.0)) / n - 6); return Rect2(size.x / 2 - n * (g + 6) / 2 + i * (g + 6), size.y - g - 18, g, g) if ui.touch else Rect2(size.x - 24 - (n - i) * (g + 6), size.y - g - 66, g, g)
	func tippe(p: Vector2) -> bool:
		if ui.spiel.aufgabe.dialog.size() and feld().has_point(p): ui.spiel.aufgabe.klick(); return true
		if ui.spiel.auto or ui.spiel.kaefig.an or not ui.spiel.spielt: return false
		var l := waffen()
		for i in l.size(): if platz(i, l.size()).grow(3).has_point(p): ui.spiel.kampf.nimm(l[i]); return true
		return false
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
			var t: String = y.ziel.n + ("" if ui.touch else "  ·  V"); var w := f.get_string_size(t, 0, -1, 20).x; draw_string_outline(f, m + Vector2(-w / 2, g + 28), t, 0, -1, 20, 6, Color(0, 0, 0, 0.8)); draw_string(f, m + Vector2(-w / 2, g + 28), t, 0, -1, 20, c); for i in 3: draw_rect(Rect2(m.x - 33 + i * 23, m.y + g + 36, 20, 7), c if y.akku >= i + 1 else Color(0, 0, 0, 0.5))
	func _draw() -> void:
		var s: Node = ui.spiel; var k: Kampf = s.kampf; var dt := get_process_delta_time(); var f := get_theme_default_font(); var hoch := size.y > size.x
		if ui.rot > 0: ui.rot = maxf(0, ui.rot - dt * 1.3); for i in 7: draw_rect(Rect2(Vector2.ONE * i * 7, size - Vector2.ONE * i * 14), Color(0.9, 0.05, 0.08, ui.rot * (0.5 - i * 0.07)), false, 14)
		if ui.menu or ui.gross: return
		if s.kaefig.an: _kampf(s.kaefig, dt); return
		var x := ui.mini.gr * 2 + 40; var b := minf(300, size.x - x - 170) # Leben gruen, Schild blau
		for q: Array in [[86.0, 100 * k.leben / k.voll(), Color("#5ad04a")], [106.0, k.schild, Color("#3fa4ff")]]: draw_rect(Rect2(x, q[0], b, 14), Color(0, 0, 0, 0.5)); draw_rect(Rect2(x, q[0], b * q[1] / 100, 14), q[2] if q[1] > 30 or q[0] > 90 else Color("#ff4a3a"))
		var st: int = s.stufe_xp(); var xa := 60.0 * (st - 1) * (st - 1); draw_rect(Rect2(x, 124, b, 5), Color(0, 0, 0, 0.5)); draw_rect(Rect2(x, 124, b * clampf((s.xp - xa) / (60.0 * st * st - xa), 0, 1), 5), Bau.GELB)
		var mk: float = s.macht.kraft; draw_rect(Rect2(x, 131, b, 7), Color(0, 0, 0, 0.5)); draw_rect(Rect2(x, 131, b * mk / 100, 7), Color("#ff8a10").lerp(Color.WHITE, 0.5 + 0.5 * sin(s.beat * TAU) if mk >= 100 or s.macht.an else 0.0))
		_scan(s, f)
		var bo: Dictionary = s.keller.titan if s.keller.titan.size() else s.welt.balken()
		if bo.size(): var bb := minf(620, size.x - 60) if hoch else clampf(size.x - 1120, 320, 620); var by := 330.0 if hoch else 60.0; draw_rect(Rect2((size.x - bb) / 2 - 3, by - 3, bb + 6, 26), Color(0, 0, 0, 0.7)); draw_rect(Rect2((size.x - bb) / 2, by, bb * maxf(0, bo.hp / bo.max), 20), Color("#ff3a1a")); mitte(bo.get("n", "Basstitan").to_upper(), by - 12, 26, Color.WHITE, ui.schrift)
		elif s.welt.text() and not s.einsatz.an: mitte(s.welt.text(), 330 if hoch else 44, 26, Color("#d8b0ff"))
		elif s.aufgabe.text() and not s.einsatz.an: mitte(s.aufgabe.text(), 330 if hoch else 44, 24, Color("#ffd98a"))
		if s.aufgabe.dialog.size():
			var D: Dictionary = s.aufgabe.dialog; var r := feld(); draw_style_box(Oberflaeche.kasten(Color(0.06, 0.035, 0.05, 0.93), 18), r); draw_rect(Rect2(r.position + Vector2(18, 0), Vector2(90, 5)), Bau.GELB); draw_string(ui.schrift, r.position + Vector2(24, 40), D.n, 0, -1, 26, Bau.GELB); draw_multiline_string(f, r.position + Vector2(24, 76), D.z[D.i], 0, r.size.x - 48, 24, 3); var wt := "Tippen" if ui.touch else "E weiter"; draw_string(f, r.end - Vector2(120, 16), wt, 0, -1, 18, Color(1, 1, 1, 0.6))
		if s.einsatz.an: mitte(s.einsatz.text, 330 if hoch else 44 if bo.is_empty() else 116, 28, Color.WHITE)
		elif s.gassen.text().size(): var gt: Array = s.gassen.text(); mitte(gt[0], size.y * 0.27, 40, Bau.GELB, ui.schrift); mitte(gt[1] + ("" if ui.touch else "  ·  E"), size.y * 0.27 + 36, 23, Color.WHITE)
		elif s.einsatz.nahe: var e: Dictionary = Einsatz.ORTE[s.einsatz.nahe]; mitte(e.n, size.y * 0.27, 46, Bau.GELB, ui.schrift); mitte(e.text, size.y * 0.27 + 40, 23, Color.WHITE); mitte("%d Bananen Belohnung%s" % [e.lohn, "" if ui.touch else "  ·  E starten"], size.y * 0.27 + 74, 21, Color(1, 1, 1, 0.8))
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
			var r := platz(i, l.size()); var an: bool = l[i] == k.hand; draw_rect(r, Color(1, 0.72, 0.04, 0.92) if an else Color(0.08, 0.05, 0.08, 0.66)); draw_rect(r, Color(1, 1, 1, 0.55 if an else 0.2), false, 2); var t: String = Kampf.W[l[i]].sym; var g := 17 if r.size.x > 66 else 13; var w := f.get_string_size(t, 0, -1, g).x; draw_string(f, r.position + Vector2((r.size.x - w) / 2, r.size.x / 2 + (6 if l[i] == "faust" or l[i] == "hammer" else -2)), t, 0, -1, g, Color("#1d1a20") if an else Color.WHITE)
			var u: String = str(k.mag[l[i]]) if k.mag.has(l[i]) else str(k.stoff) if l[i] == "bauen" else ""; w = f.get_string_size(u, 0, -1, 20).x; draw_string(f, r.position + Vector2((r.size.x - w) / 2, r.size.x - 12), u, 0, -1, 20, Color("#1d1a20") if an else Bau.GELB)
			if not ui.touch: draw_string(f, r.position + Vector2(5, 16), str((Kampf.REIHE.find(l[i]) + 1) % 10), 0, -1, 14, Color(1, 1, 1, 0.7) if not an else Color("#1d1a20"))
		if k.bewaffnet():
			var m := size / 2; var w := 7 + k.kreuz * 16
			if k.schiesst(): for d: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]: draw_line(m + d * w, m + d * (w + 11), Color(0, 0, 0, 0.6), 5); draw_line(m + d * w, m + d * (w + 11), Color.WHITE, 2.5)
			draw_circle(m, 2.5, Color.WHITE)
			if k.treffer_t > 0: for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]: draw_line(m + d * 9, m + d * 18, Color("#ffcf3a"), 4)
			if k.schiesst(): var t := "lädt …" if k.laden > 0 else "%d / %d" % [k.mag[k.hand], k.muni]; draw_string_outline(f, m + Vector2(26, 34), t, 0, -1, 20, 5, Color(0, 0, 0, 0.6)); draw_string(f, m + Vector2(26, 34), t, 0, -1, 20, Color.WHITE)
		if zusatz[1] > 0: zusatz[1] -= dt; mitte(zusatz[0], size.y / 2 + 70, 24, Color(1, 0.8, 0.3, minf(1, zusatz[1] * 3)))
class Rund extends Control:
	var r := 60.0; var mitte := Vector2.ZERO; var farbe := Color.WHITE; var text := ""; var finger := LEER
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func setze(t: String) -> void: if t != text: text = t; queue_redraw()
	func _draw() -> void:
		var c := farbe
		if finger != LEER:
			c = c.lightened(0.3)
		c.a *= 0.88; draw_circle(mitte, r, c, true, -1, true); draw_arc(mitte, r - 3, 0, TAU, 48, Color(1, 1, 1, 0.3), 3, true); var f := get_theme_default_font(); var g := int(minf(26, r * 1.6 / maxf(1, f.get_string_size(text, 0, -1, 100).x) * 100)); var w := f.get_string_size(text, 0, -1, g); draw_string(f, mitte + Vector2(-w.x / 2, g * 0.35), text, 0, -1, g, Color("#1d1a20") if farbe.get_luminance() > 0.45 and farbe.a > 0.85 else Color.WHITE)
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
