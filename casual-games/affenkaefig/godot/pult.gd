class_name Pult extends Node3D
# DJ-Set im Hangar 5: vier Spuren, Noten im Takt der Musik, die Halle geht mit. Dazu die Theke der Halle
const SCHLAEGE := 64; const GUT := 0.36; const PERFEKT := 0.17 # Fenster in Schlaegen
const FARBE: Array[Color] = [Color("#ff2a50"), Color("#ffb80a"), Color("#30c8ff"), Color("#c050ff")]
const TASTEN := {KEY_D: 0, KEY_F: 1, KEY_J: 2, KEY_K: 3, KEY_LEFT: 0, KEY_DOWN: 1, KEY_UP: 2, KEY_RIGHT: 3, KEY_1: 0, KEY_2: 1, KEY_3: 2, KEY_4: 3}
const PAD := {JOY_BUTTON_DPAD_LEFT: 0, JOY_BUTTON_DPAD_DOWN: 1, JOY_BUTTON_DPAD_UP: 2, JOY_BUTTON_DPAD_RIGHT: 3, JOY_BUTTON_X: 0, JOY_BUTTON_A: 1, JOY_BUTTON_Y: 2, JOY_BUTTON_B: 3}
var s: Node; var an := false; var noten: Array = []; var von := 0.0; var punkte := 0; var kombo := 0; var beste := 0; var energie := 0.5; var treffer := 0; var feld: Feld; var urteil := ["", 0.0, Color.WHITE]; var blitz := [0.0, 0.0, 0.0, 0.0]; var halle: Hangar
func _init(spiel: Node) -> void: s = spiel; halle = s.fest.szenen.hangar.halle
static func muster(saat: int) -> Array: # Noten [Schlag, Spur, Zustand]; wird alle 16 Schlaege dichter
	var z := RandomNumberGenerator.new(); z.seed = saat; var l := []; var alt := 0
	for b in SCHLAEGE:
		var teil := b / 16; if teil == 0 and b % 2: continue
		if b % 16 == 15: continue # kurz Luft holen
		var sp := z.randi_range(0, 3); if sp == alt and z.randf() < 0.7: sp = (sp + 1 + z.randi_range(0, 2)) % 4
		l.append([float(b), sp, 0]); alt = sp
		if teil >= 2 and z.randf() < (0.3 if teil == 2 else 0.42): sp = (sp + z.randi_range(1, 3)) % 4; l.append([b + 0.5, sp, 0]); alt = sp
		elif teil == 3 and b % 4 == 0: l.append([float(b), (sp + 2) % 4, 0])
	return l
func los() -> void:
	an = true; noten = muster(randi()); punkte = 0; kombo = 0; beste = 0; energie = 0.5; treffer = 0; urteil = ["", 0.0, Color.WHITE]; von = ceilf(s.beat / 4) * 4 + 8; halle.s.dj[0].visible = false; feld = Feld.new(); feld.p = self; feld.set_anchors_preset(Control.PRESET_FULL_RECT); s.ui.loslassen(); s.ui.gross = feld; s.ui.add_child(feld); s.ui.queue_redraw(); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
func ende() -> void: # raeumt auf, egal wie das Set ausging
	if not an: return
	an = false; halle.s.dj[0].visible = true; if s.ui.gross == feld: s.ui.gross = null; s.ui.los()
	feld.queue_free(); feld = null; var o := Hangar.ort(0, 13); var n: Array = Hallen.L[10].n; s.hin(o.x, o.y, atan2(n[0], n[1]) + PI)
func druck(sp: int) -> void:
	if not an: return
	blitz[sp] = 1.0; var jetzt: float = s.beat - von; var best := -1; var bd := GUT
	for i in noten.size(): var d: float = absf(noten[i][0] - jetzt); if noten[i][1] == sp and noten[i][2] == 0 and d < bd: bd = d; best = i
	if best < 0:
		if jetzt > -1: kombo = 0; energie -= 0.02
		return
	var gut := bd < PERFEKT; noten[best][2] = 1; treffer += 1; kombo += 1; beste = maxi(beste, kombo); punkte += (100 if gut else 50) * (1 + mini(3, kombo / 10)); energie = minf(1, energie + (0.035 if gut else 0.02)); urteil = ["PERFEKT" if gut else "GUT", 0.45, FARBE[sp]]; s.ui.brumm(10)
	if kombo % 10 == 0: halle.puste(s.beat); s.ton.fx("konfetti", -4); s.beben = maxf(s.beben, 0.35); if kombo % 20 == 0: s.ton.fx("jubel", -2); s.fest.bunt.call(Hangar.stelle(0, 5, 0))
func tick(dt: float) -> void:
	if not an: return
	var jetzt: float = s.beat - von; var o := Hangar.stelle(0, 2.4, Hangar.PULT - float(Hallen.L[10].tief)); var n: Array = Hallen.L[10].n; s.me.x = o.x; s.me.z = o.z; s.me.y = o.y - Geo.ground(o.x, o.z); s.me.vx = 0.0; s.me.vz = 0.0; s.me.vy = 0.0; s.me.a = atan2(n[0], n[1])
	s.affe.visible = true; s.affe.position = o; s.affe.rotation = Vector3(0, s.me.a, 0); s.affe.dance(s.beat, 0 if kombo < 10 else 1); s.kampf.halte(); s.alarm = 0.0
	for i in 4: blitz[i] = maxf(0, blitz[i] - dt * 5)
	urteil[1] = maxf(0, urteil[1] - dt)
	for q: Array in noten: if q[2] == 0 and jetzt - q[0] > GUT: q[2] = 2; kombo = 0; energie -= 0.055; urteil = ["VERPASST", 0.4, Color(1, 1, 1, 0.6)]
	s.einsatz.text = "" if jetzt > -4 else "Gleich geht es los"; feld.queue_redraw()
	if energie <= 0: s.einsatz.ende(false, "Die Tanzfläche ist leer"); return
	if jetzt > SCHLAEGE + 0.6:
		var q := float(treffer) / noten.size(); var rang := "Headliner" if q > 0.92 else "Hauptact" if q > 0.78 else "Resident" if q > 0.55 else "Warm-up"; var extra := punkte / 250; s.bananen += extra; s.gesamt += extra; var hoch: int = s.stand.get_value("s", "set", 0); if punkte > hoch: s.stand.set_value("s", "set", punkte)
		s.einsatz.ende(true); halle.puste(s.beat); s.fest.bunt.call(Hangar.stelle(0, 5, 2)); s.ton.fx("jubel"); s.ui.gross_text(rang.to_upper(), "%d Punkte%s, %d %% getroffen, +%d Bananen" % [punkte, " (Rekord)" if punkte > hoch else "", roundi(q * 100), Einsatz.ORTE.set.lohn + extra])
func kamera(dt: float) -> void: # wechselt alle 16 Schlaege: Frontal, seitlich ueber die Schulter, aus der Menge
	var c: Camera3D = s.cam; var T := Hallen.rahmen(10); var z: float = -float(Hallen.L[10].tief); var b: float = s.beat; var teil := floori((b - von) / 16) % 3 if b > von else 0; var u := fposmod(b - von, 16) / 16; var hk: bool = s.ui.size.y > s.ui.size.x; var B: Array = [[Vector3(-3 + u * 6, 5.0, z + 17.5 - u * 2), Vector3(0, 3.6, z + 5), 58], [Vector3(6.4 - u, 5.4, z + 4.6), Vector3(-3, 2.0, z + 17), 66], [Vector3(-8 + u * 4, 3.0, z + 15), Vector3(0, 4.4, z + 5), 60]][maxi(0, teil)]
	if hk: B = [B[0], B[1] - Vector3(0, 2.4, 0), B[2] + 12]
	c.position = T * (B[0] as Vector3) + Vector3(randf_range(-0.05, 0.05), randf_range(-0.05, 0.05), 0) * s.beben; c.look_at(T * (B[1] as Vector3)); c.fov = B[2]; s.beben = maxf(0, s.beben - dt * 1.8)
# --- Theke
func an_theke() -> bool: var p := Hangar.ort(-float(Hallen.L[10].breit) + 5.0, float(Hallen.L[10].tief) + 0.5); var d: Vector2 = s._p() - p; var n := Vector2(Hallen.L[10].n[0], Hallen.L[10].n[1]); return Geo.tief == null and not s.auto and absf(d.dot(n)) < 7.5 and absf(d.dot(Vector2(-n.y, n.x))) < 1.7
func tat() -> String: return "Trinken" if s.einsatz.an == "" and an_theke() else ""
func benutze() -> void:
	if s.bananen < 3: s.ui.toast("Eine Mate kostet 3 Bananen"); return
	s.bananen -= 3; s.kampf.leben = s.kampf.voll(); s.macht.lade(15); s.ton.fx("dose"); s.ui.toast("Mate auf ex: volles Leben, mehr Goldkraft")
class Feld extends Control: # Spuren, Noten und Eingabe
	var p: Pult; var hell := 0.0
	func _ready() -> void: mouse_filter = MOUSE_FILTER_STOP
	func masse() -> Array: # linke Kante, Spurbreite, Trefferlinie, oberes Ende
		var hk := size.y > size.x; var br := minf(size.x * 0.92, 560.0) if hk else minf(size.x * 0.44, 520.0); return [(size.x - br) / 2, br / 4, size.y - (250.0 if hk else maxf(120.0, size.y * 0.2)), size.y * (0.42 if hk else 0.3)]
	func _input(e: InputEvent) -> void:
		if not p or not p.an or p.s.ui.menu: return
		if e is InputEventKey:
			get_viewport().set_input_as_handled(); if not e.pressed or e.echo: return
			if e.keycode == KEY_ESCAPE: p.s.einsatz.ende(false, "Set abgebrochen")
			elif TASTEN.has(e.keycode): p.druck(TASTEN[e.keycode])
		elif e is InputEventJoypadButton:
			get_viewport().set_input_as_handled(); if e.pressed and PAD.has(e.button_index): p.druck(PAD[e.button_index])
			elif e.pressed and e.button_index == JOY_BUTTON_START: p.s.einsatz.ende(false, "Set abgebrochen")
		elif e is InputEventScreenTouch and e.pressed: p.s.ui.finger_t = Time.get_ticks_msec(); get_viewport().set_input_as_handled(); tippe(e.position)
		elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and Time.get_ticks_msec() - p.s.ui.finger_t > 900: get_viewport().set_input_as_handled(); tippe(e.position)
	func zu() -> Rect2: var r: Vector4 = p.s.ui.rand; return Rect2(size.x - r.z - 84, r.y + 20, 64, 64)
	func tippe(o: Vector2) -> void:
		if zu().grow(10).has_point(o): p.s.einsatz.ende(false, "Set abgebrochen"); return
		var m := masse(); if o.y > m[3]: p.druck(clampi(floori((o.x - m[0]) / m[1]), 0, 3)) # auch neben den Spuren zaehlt der naechste Knopf
	func _draw() -> void:
		var m := masse(); var x0: float = m[0]; var w: float = m[1]; var ziel: float = m[2]; var oben: float = m[3]; var jetzt: float = p.s.beat - p.von; var f: Font = p.s.ui.schrift; var k := pow(1 - fposmod(jetzt, 1), 2.0); var gr := minf(w * 0.4, 46)
		draw_polygon([Vector2(x0 + w * 0.7, oben), Vector2(x0 + w * 3.3, oben), Vector2(x0 + w * 4, size.y), Vector2(x0, size.y)], [Color(0.03, 0.01, 0.03, 0), Color(0.03, 0.01, 0.03, 0), Color(0.03, 0.01, 0.03, 0.82), Color(0.03, 0.01, 0.03, 0.82)])
		for i in 4:
			var c := FARBE[i]; var z := Vector2(x0 + w * (i + 0.5), ziel); draw_line(Vector2(_x(m, i, oben), oben), Vector2(z.x, size.y), Color(c, 0.22), 3, true); draw_circle(z, gr * (1.0 + 0.1 * k), Color(0.03, 0.01, 0.03, 0.75), true, -1, true); draw_circle(z, gr * (1.0 + 0.1 * k), Color(c, 0.35 + 0.65 * p.blitz[i]), p.blitz[i] > 0.02, -1 if p.blitz[i] > 0.02 else 5, true)
			if not p.s.ui.touch: _wort(["D", "F", "J", "K"][i], z + Vector2(0, gr + 34), 24, Color(1, 1, 1, 0.75), f)
		for q: Array in p.noten:
			var d: float = q[0] - jetzt; if q[2] or d > 4 or d < -0.5: continue
			var u := 1 - d / 4; var y := lerpf(oben, ziel, u * u * 0.45 + u * 0.55); var r := gr * lerpf(0.4, 0.92, clampf(u, 0, 1)); var o := Vector2(_x(m, q[1], y), y); draw_circle(o, r, Color(FARBE[q[1]], clampf(u * 5, 0, 1)), true, -1, true); draw_circle(o, r * 0.55, Color(1, 1, 1, clampf(u * 5, 0, 0.9)), true, -1, true)
		var mx := size.x / 2; var ob: float = p.s.ui.rand.y + 30; var bb := minf(size.x * 0.5, 420); draw_rect(Rect2(mx - bb / 2, ob, bb, 16), Color(0, 0, 0, 0.6)); draw_rect(Rect2(mx - bb / 2, ob, bb * clampf(p.energie, 0, 1), 16), Color("#ff3020").lerp(Color("#60ff80"), p.energie)); _wort("STIMMUNG", Vector2(mx, ob + 42), 18, Color(1, 1, 1, 0.8), f)
		_wort(str(p.punkte), Vector2(mx, ob + 88), 42, Color("#ffb80a"), f); if p.kombo > 2: _wort("%d x" % p.kombo, Vector2(mx, oben - 6), 34 + 10 * k, Color.WHITE, f)
		if p.urteil[1] > 0: _wort(p.urteil[0], Vector2(mx, oben - 52), 40, Color(p.urteil[2], minf(1, p.urteil[1] * 4)), f)
		if jetzt < 0: _wort("DEIN SET" if jetzt < -4 else str(ceili(-jetzt)), Vector2(mx, size.y * 0.36), 84, Color("#ffb80a"), f); _wort("Tipp die Farben im Takt" if p.s.ui.touch else "D F J K oder Pfeiltasten, im Takt", Vector2(mx, size.y * 0.36 + 44), 26, Color.WHITE, f)
		var e := zu(); draw_circle(e.get_center(), 32, Color(0.05, 0.03, 0.05, 0.65), true, -1, true); for v: Vector2 in [Vector2(1, 1), Vector2(1, -1)]: draw_line(e.get_center() - v * 11, e.get_center() + v * 11, Color.WHITE, 5, true)
	func _x(m: Array, i: int, y: float) -> float: var u := clampf((y - m[3]) / (size.y - m[3]), 0, 1); var a: float = m[0] + m[1] * (0.7 + (i + 0.5) * 0.65); return lerpf(a, m[0] + m[1] * (i + 0.5), clampf((y - m[3]) / (m[2] - m[3]), 0, 1) if y < m[2] else maxf(u, 1.0))
	func _wort(t: String, o: Vector2, gr: float, c: Color, f: Font) -> void: var g := int(gr); var x := f.get_string_size(t, 0, -1, g).x / 2; draw_string_outline(f, o - Vector2(x, 0), t, 0, -1, g, 8, Color(0, 0, 0, c.a * 0.8)); draw_string(f, o - Vector2(x, 0), t, 0, -1, g, c)
