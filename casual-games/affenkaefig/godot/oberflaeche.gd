class_name Oberflaeche extends Control
# Anzeigen, Touch-Steuerung, Karte und Menue. Laeuft im Browser, als App und am PC gleich.
var spiel: Node; var stand := 0.0; var bremse := false; var schrift: Font
var mini := MiniKarte.new(); var knopf := {}; var texte := {}; var knueppel := {id = -1, start = Vector2.ZERO, jetzt = Vector2.ZERO}; var blickId := -1; var hinweis := 0.0; var menu: Control; var gross: Control; var touch := false; var lade_feld: Control; var balken := ProgressBar.new(); var plan: ImageTexture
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
	touch = DisplayServer.is_touchscreen_available() or spiel.probe.has("touch"); lade_feld = ColorRect.new(); lade_feld.color = Color("#140c12"); lade_feld.set_anchors_preset(PRESET_FULL_RECT); add_child(lade_feld); var v := VBoxContainer.new(); v.set_anchors_and_offsets_preset(PRESET_CENTER); v.grow_horizontal = GROW_DIRECTION_BOTH; v.grow_vertical = GROW_DIRECTION_BOTH; v.add_theme_constant_override("separation", 22); lade_feld.add_child(v)
	var t := text("AFFENKÄFIG", 74, Color("#ffb80a"), true); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t); balken.custom_minimum_size = Vector2(420, 16); balken.max_value = 1; balken.show_percentage = false; balken.add_theme_stylebox_override("background", kasten(Color(1, 1, 1, 0.12), 8, 0)); balken.add_theme_stylebox_override("fill", kasten(Color("#e0262c"), 8, 0)); v.add_child(balken); texte.lade = text("", 24); texte.lade.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(texte.lade)
func lade(k: float, t: String) -> void: stand = k; balken.value = k; texte.lade.text = t
func _hud() -> void:
	mini.ui = self; add_child(mini); for k: Array in [["links", 34], ["alarm", 34], ["strasse", 26], ["ziel", 26], ["toast", 30]]: var l := text("", k[1]); texte[k[0]] = l; add_child(l)
	texte.toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; texte.toast.add_theme_stylebox_override("normal", kasten(DUNKEL, 14, 20)); texte.toast.add_theme_constant_override("outline_size", 0); texte.toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; texte.strasse.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; texte.alarm.add_theme_color_override("font_color", Color("#ff5a5f"))
	for q: Array in [["sprung", "Springen", Color("#ffb80a")], ["feuer", "Tanzen", Color("#e0262c")], ["nutzen", "Einsteigen", Color("#f6efe4")], ["pause", "Menü", Color(0.12, 0.08, 0.11, 0.8)]]: var b := Rund.new(); b.farbe = q[2]; b.text = q[1]; add_child(b); knopf[q[0]] = b
	var h := text("WASD laufen/fahren  ·  Maus schauen  ·  E ein-/aussteigen  ·  Leertaste springen/driften  ·  F tanzen/hupen  ·  M Karte", 20); add_child(h); texte.hilfe = h; h.visible = not touch; texte.recht = text("Geodaten © GeoBasis-DE / LVermGeoRP, dl-de/by-2-0 (bearbeitet) · Karte © OpenStreetMap", 13, Color(1, 1, 1, 0.55)); texte.recht.add_theme_constant_override("outline_size", 3); add_child(texte.recht); texte.recht.visible = not touch
	resized.connect(_ordnen); _ordnen()
func _ordnen() -> void:
	if not knopf.size(): return
	var s := size; var r := minf(1.0, s.x / 720); var R := 84.0 * r; mini.gr = 118 * r; mini.position = Vector2(20, 24); mini.size = Vector2.ONE * mini.gr * 2
	for q: Array in [["sprung", Vector2(-1.25, -1.35), 1.0], ["feuer", Vector2(-3.05, -1.0), 0.72], ["nutzen", Vector2(-1.1, -3.4), 0.86], ["pause", Vector2(-0.8, 0), 0.52]]: var b: Rund = knopf[q[0]]; b.r = R * q[2]; b.mitte = Vector2(s.x, s.y) + q[1] * R if q[0] != "pause" else Vector2(s.x - 64 * r, 72 * r); b.queue_redraw()
	texte.links.position = Vector2(mini.gr * 2 + 40, 30); texte.alarm.position = Vector2(mini.gr * 2 + 40, 76); texte.ziel.position = Vector2(mini.gr * 2 + 40, 120); texte.strasse.position = Vector2(20, mini.gr * 2 + 34); texte.strasse.custom_minimum_size.x = mini.gr * 2; texte.toast.size.x = minf(560, s.x - 60); texte.toast.position = Vector2((s.x - texte.toast.size.x) / 2, s.y * 0.26); texte.hilfe.position = Vector2(24, s.y - 58); texte.recht.position = Vector2(24, s.y - 26)
func toast(t: String) -> void: if texte.has("toast"): texte.toast.text = t; texte.toast.visible = true; hinweis = 2.4
func strasse(t: String) -> void: if texte.has("strasse"): texte.strasse.text = t
func zeige() -> void:
	if not knopf.size(): return
	var a: Auto = spiel.auto; texte.links.text = "%d km/h" % roundi(absf(a.v) * 3.6) if a else "%d Bananen" % spiel.bananen; texte.alarm.text = "Alarm " + "★".repeat(ceili(spiel.alarm)) if spiel.alarm > 0 else ""; hinweis -= get_process_delta_time(); texte.toast.visible = hinweis > 0 and not menu
	if spiel.ziel != null: var d: float = spiel.ziel.distance_to(spiel._p()); texte.ziel.text = ("%.1f km" % (d / 1000)).replace(".", ",") if d > 950 else "%d m" % d
	else: texte.ziel.text = ""
	knopf.nutzen.visible = (a != null or spiel.nah != null) and not menu; knopf.nutzen.setze("Aussteigen" if a else "Einsteigen"); knopf.sprung.setze(("Bremse" if a.fly else "Drift") if a else "Springen"); knopf.feuer.setze("Hupe" if a else "Tanzen")
	for k: String in ["sprung", "feuer"]: knopf[k].visible = touch and not menu
	bremse = knopf.sprung.finger >= 0 or Input.is_key_pressed(KEY_SPACE)
func eingabe() -> Vector2:
	if menu or gross: return Vector2.ZERO
	var v := Vector2(float(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - float(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)), float(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)) - float(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)))
	if knueppel.id >= 0: v += (knueppel.jetzt - knueppel.start) / 85.0
	v += Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)) if Input.get_connected_joypads().size() else Vector2.ZERO; return v.limit_length(1) if v.length() > 0.12 else Vector2.ZERO
func _druck(k: String) -> void:
	match k:
		"sprung": spiel.springen()
		"feuer": spiel.feuer()
		"nutzen": spiel.benutzen()
		"pause": get_viewport().set_input_as_handled(); menue()
func _input(e: InputEvent) -> void:
	if not spiel.spielt or menu or gross:
		if e is InputEventKey and e.pressed and not e.echo and spiel.spielt and e.keycode in [KEY_ESCAPE, KEY_M]:
			if gross:
				karte_zu()
			elif menu: los()
		return
	if e is InputEventScreenTouch:
		touch = true; texte.hilfe.visible = false; var p: Vector2 = e.position
		if e.pressed:
			for k: String in knopf: if knopf[k].visible and knopf[k].mitte.distance_to(p) < knopf[k].r * 1.12: knopf[k].finger = e.index; knopf[k].queue_redraw(); _druck(k); return
			if mini.get_rect().has_point(p): get_viewport().set_input_as_handled(); karte_auf()
			elif p.x < size.x * 0.48 and knueppel.id < 0: knueppel = {id = e.index, start = p, jetzt = p}; queue_redraw()
			elif blickId < 0: blickId = e.index
		else:
			for k: String in knopf: if knopf[k].finger == e.index: knopf[k].finger = -1; knopf[k].queue_redraw()
			if e.index == knueppel.id: knueppel.id = -1; queue_redraw()
			if e.index == blickId: blickId = -1
	elif e is InputEventScreenDrag:
		if e.index == knueppel.id:
			var d: Vector2 = e.position - knueppel.start
			if d.length() > 85:
				knueppel.start = e.position - d.limit_length(85)
			knueppel.jetzt = e.position; queue_redraw()
		elif e.index == blickId: spiel.drehen(e.relative)
	elif e is InputEventMouseButton and not touch:
		if e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: spiel.feuer()
			elif mini.get_rect().has_point(e.position): get_viewport().set_input_as_handled(); karte_auf()
			elif knopf.pause.mitte.distance_to(e.position) < knopf.pause.r * 1.2: get_viewport().set_input_as_handled(); menue()
			else: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: spiel.drehen(e.relative * 0.55)
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E: spiel.benutzen()
			KEY_SPACE: spiel.springen()
			KEY_F: spiel.feuer()
			KEY_M: karte_auf()
			KEY_ESCAPE: menue()
func _draw() -> void:
	if knueppel.id >= 0: draw_circle(knueppel.start, 85, Color(1, 1, 1, 0.12)); draw_arc(knueppel.start, 85, 0, TAU, 48, Color(1, 1, 1, 0.35), 3, true); draw_circle(knueppel.jetzt, 38, Color(1, 0.72, 0.04, 0.85))
func los() -> void:
	if menu: menu.queue_free(); menu = null
	if not knopf.size(): _hud()
	spiel.spielt = true; spiel.ton.los(); if not touch and not spiel.probe.has("probe"): Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func menue() -> void:
	if lade_feld: lade_feld.queue_free(); lade_feld = null
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; menu = ColorRect.new(); menu.color = Color(0.078, 0.047, 0.07, 0.45); menu.set_anchors_preset(PRESET_FULL_RECT); add_child(menu); var c := CenterContainer.new(); c.set_anchors_preset(PRESET_FULL_RECT); menu.add_child(c); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 14); c.add_child(v); var br := minf(size.x - 60, 560); v.custom_minimum_size.x = br
	var t := text("AFFENKÄFIG", int(minf(76, br / 7.4)), Color("#ffb80a"), true); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t); t = text("Mendig, 11. und 12. Juni 2027", 26); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t); v.add_child(taste("Weiter" if spiel.spielt else "Los geht's", los, 38))
	v.add_child(text("Direkt hin", 22)); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 12); g.add_theme_constant_override("v_separation", 12); v.add_child(g)
	for id: String in ["fest", "rathaus", "abtei", "see", "bahn", "wand"]: var b := taste("Festival" if id == "fest" else Geo.ORTE[id][0], func() -> void: spiel.reise(id); los(), 22, Color("#2b2229")); b.custom_minimum_size.x = br / 2 - 6; g.add_child(b)
	v.add_child(text("Dein Affe", 22)); var f := HFlowContainer.new(); f.add_theme_constant_override("h_separation", 10); f.add_theme_constant_override("v_separation", 10); v.add_child(f); for id: String in Bau.D.looks: var i: Dictionary = Bau.D.looks[id].info; f.add_child(taste(i.name, func() -> void: spiel.neuer_look(id); los(), 17, Color("#ffb80a") if id == spiel.look else Color("#2b2229")))
	var z := HBoxContainer.new(); z.add_theme_constant_override("separation", 12); v.add_child(z); var to := taste("Ton: an" if spiel.ton.an else "Ton: aus", func() -> void: pass, 20, Color("#2b2229")); to.pressed.connect(func() -> void: spiel.ton.stumm(spiel.ton.an); to.text = "Ton: an" if spiel.ton.an else "Ton: aus"); z.add_child(to)
	var gr := taste("Grafik: " + ["sparsam", "mittel", "hoch"][spiel.stufe], func() -> void: spiel.stufe = (spiel.stufe + 1) % 3; spiel.sichern(); get_tree().reload_current_scene(), 20, Color("#2b2229")); z.add_child(gr)
	var q := text("Geodaten © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de (Daten bearbeitet). Kartendaten © OpenStreetMap-Mitwirkende, ODbL. Godot Engine, MIT-Lizenz.", 15, Color(1, 1, 1, 0.75)); q.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; q.custom_minimum_size.x = br; q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(q)
func karte_auf() -> void:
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

class Rund extends Control:
	var r := 60.0; var mitte := Vector2.ZERO; var farbe := Color.WHITE; var text := ""; var finger := -1
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func setze(t: String) -> void: if t != text: text = t; queue_redraw()
	func _draw() -> void:
		var c := farbe
		if finger >= 0:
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
		for c: Auto in s.polizei: draw_circle(rein.call(dr.call(c.pos())), 7, Color("#4aa8ff"))
		draw_circle(rein.call(dr.call(Vector2(0, 20))), 8, Bau.GELB); if s.ziel != null: draw_circle(rein.call(dr.call(s.ziel)), 8, Color("#ff2f4a"))
		var a: float = w - (s.auto.a if s.auto else s.me.a) + PI; draw_set_transform(m, a); draw_colored_polygon(PackedVector2Array([Vector2(0, -13), Vector2(9, 10), Vector2(0, 5), Vector2(-9, 10)]), Color.WHITE); draw_set_transform(Vector2.ZERO); draw_arc(m, gr - 2, 0, TAU, 64, Color("#f6efe4"), 4, true)
class GrosseKarte extends Control:
	var ui: Oberflaeche; var mitte: Vector2; var z := 0.35; var weg := 99.0; var finger := {}
	func _ready() -> void: mitte = ui.spiel._p(); mouse_filter = MOUSE_FILTER_STOP; var b := ui.taste("Zurück", ui.karte_zu, 26); b.position = Vector2(20, 20); add_child(b); var t := ui.text("Tippe auf die Karte, um ein Ziel zu setzen", 24); t.position = Vector2(200, 32); add_child(t)
	func bild(q: Vector2) -> Vector2: return size / 2 + (q - mitte) * z
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("#140c12")); draw_texture_rect(ui.plan_bild(), Rect2(bild(Vector2(Geo.X0, Geo.Z0)), Vector2(Geo.W, Geo.H) * z), false); var s: Node = ui.spiel; var l := PackedVector2Array(); for q: Vector2 in s.pfad: l.append(bild(q))
		if l.size() > 1: draw_polyline(l, Color("#ff2f4a"), 6, true)
		for id: String in Geo.ORTE: var q := bild(Geo.ort(id)); draw_circle(q, 9, Bau.GELB); draw_string_outline(ui.schrift, q + Vector2(14, 8), Geo.ORTE[id][0], 0, -1, 20, 6, Color(0, 0, 0, 0.8)); draw_string(ui.schrift, q + Vector2(14, 8), Geo.ORTE[id][0], 0, -1, 20)
		draw_circle(bild(s._p()), 11, Color.WHITE); draw_circle(bild(s._p()), 7, Color("#e0262c")); if s.ziel != null: draw_circle(bild(s.ziel), 11, Color("#ff2f4a"))
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventScreenDrag or e is InputEventMouseMotion and e.button_mask & 1: mitte -= e.relative / z / (maxi(1, finger.size()) if e is InputEventScreenDrag else 1); weg += e.relative.length(); 
		if e is InputEventScreenDrag:
			if finger.size() == 2 and finger.has(e.index): var o: Vector2 = finger[finger.keys()[0] if finger.keys()[1] == e.index else finger.keys()[1]]; zoom(e.position.distance_to(o) / maxf(1, finger[e.index].distance_to(o)))
			finger[e.index] = e.position
		if e is InputEventScreenTouch:
			if e.pressed: finger[e.index] = e.position; weg = 0.0 if finger.size() == 1 else 99.0
			else: finger.erase(e.index); if weg < 12 and finger.is_empty(): waehle(e.position)
		if e is InputEventMouseButton and not ui.touch:
			if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: zoom(1.15)
			elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: zoom(1 / 1.15)
			elif e.button_index == MOUSE_BUTTON_LEFT:
				if e.pressed:
					weg = 0
				elif weg < 8: waehle(e.position)
		queue_redraw()
	func zoom(k: float) -> void: z = clampf(z * k, 0.08, 1.6)
	func waehle(q: Vector2) -> void: ui.spiel.setz_ziel(mitte + (q - size / 2) / z); ui.karte_zu()
