class_name Menue extends ColorRect
# Hauptmenue mit Reitern: hochkant oben Reiter und unten der Startknopf, quer und am PC eine Leiste links
const REITER := [["spielen", "Spielen", "start"], ["reisen", "Reisen", "reisen"], ["figur", "Figur", "figur"], ["steuerung", "Steuerung", "steuern"], ["bild", "Bild & Ton", "bild"]]
const GRAU := Color("#332831"); const GELB := Color("#ffb80a")
const ZIELE := [["Festival und Orte", ["fest", "camp", "bahnhof", "bahn", "rathaus", "abtei", "see", "wand"]], ["Musik, Rennen, Sport", ["set", "halle", "platz", "drift", "ziel", "taxi"]], ["Kämpfe und Abenteuer", ["vulkan", "kaefig", "koloss", "waechter", "himmel", "keller", "trommel"]], ["Einkaufen", ["getraenke", "bananen"]]]
const NAMEN := {"vulkan": "Der Berg erwacht", "fest": "Festival", "halle": "Kart-Halle", "platz": "Kart draußen", "drift": "Driftplatz", "kaefig": "Käfigkampf", "getraenke": "Getränke-Käfig", "bananen": "Bananenmarkt", "koloss": "Basaltkoloss", "waechter": "Kristallwächter", "trommel": "Klangschrein", "himmel": "Himmelsduell", "ziel": "Zielbahn", "taxi": "Affentaxi", "set": "DJ-Set Hangar 5"}
static var seite := "spielen"
var ui: Oberflaeche; var s: Node; var inhalt: VBoxContainer; var br := 500.0; var warte := ""; var hoch := false; var rolle: ScrollContainer
func _init(u: Oberflaeche) -> void: ui = u; s = u.spiel; color = Color(0.06, 0.035, 0.055, 0.86); set_anchors_preset(PRESET_FULL_RECT)
func _ready() -> void: ui.resized.connect(baue); baue()
func wechsle(n: String) -> void: seite = n; warte = ""; baue()
func neu() -> void: # nach einer Aenderung: gleiche Seite, gleiche Stelle
	var y := rolle.scroll_vertical; baue(); await get_tree().process_frame; if is_instance_valid(rolle): rolle.scroll_vertical = y
func baue() -> void:
	for k in get_children(): remove_child(k); k.queue_free()
	var g := ui.size; hoch = g.y > g.x; var R := ui.rand; var m := 22.0; var kopf := VBoxContainer.new(); kopf.add_theme_constant_override("separation", 6); add_child(kopf); var titel := ui.text("AFFENKÄFIG", 60 if hoch else 38, GELB, true); titel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if hoch else HORIZONTAL_ALIGNMENT_LEFT; kopf.add_child(titel); var u := ui.text("Mendig, 11. und 12. Juni 2027", 20 if hoch else 16, Color(1, 1, 1, 0.75)); u.horizontal_alignment = titel.horizontal_alignment; kopf.add_child(u)
	var los_ := ui.taste("Weiter" if s.spielt else "Los geht's", ui.los, 34 if hoch else 28); los_.icon = Zeichen.bild("start"); los_.expand_icon = false; los_.add_theme_constant_override("icon_max_width", 28); add_child(los_); var leiste: BoxContainer = HBoxContainer.new() if hoch else VBoxContainer.new(); leiste.add_theme_constant_override("separation", 8); add_child(leiste); rolle = ScrollContainer.new(); rolle.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; rolle.scroll_deadzone = 14; add_child(rolle); inhalt = VBoxContainer.new(); inhalt.add_theme_constant_override("separation", 12); rolle.add_child(inhalt)
	for r: Array in REITER:
		var b := ui.taste(r[1], wechsle.bind(r[0]), 15 if hoch else 21, GELB if r[0] == seite else GRAU); b.icon = Zeichen.bild(r[2]); b.add_theme_constant_override("icon_max_width", 30 if hoch else 26); b.size_flags_horizontal = SIZE_EXPAND_FILL
		if hoch: b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP; b.custom_minimum_size.y = 86; b.clip_text = false; for st: String in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(st, Oberflaeche.kasten(GELB if r[0] == seite else GRAU, 14, 4))
		else: b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.custom_minimum_size.y = 58
		b.add_theme_constant_override("h_separation", 12); for f_: String in ["icon_normal_color", "icon_hover_color", "icon_pressed_color"]: b.add_theme_color_override(f_, Color("#1d1a20") if r[0] == seite else GELB)
		leiste.add_child(b)
	if hoch:
		kopf.position = Vector2(m, R.y + 22); kopf.size = Vector2(g.x - 2 * m, 110); leiste.position = Vector2(m, R.y + 158); leiste.size = Vector2(g.x - 2 * m, 86); los_.position = Vector2(m, g.y - R.w - 108); los_.size = Vector2(g.x - 2 * m, 84); rolle.position = Vector2(m, R.y + 262); rolle.size = Vector2(g.x - 2 * m, los_.position.y - rolle.position.y - 16)
	else:
		var lb := 310.0; var x := maxf(R.x + m, (g.x - 1240) / 2); kopf.position = Vector2(x, R.y + 18); kopf.size = Vector2(lb, 80); leiste.position = Vector2(x, R.y + 124); leiste.size = Vector2(lb, 300); los_.position = Vector2(x, g.y - R.w - 96); los_.size = Vector2(lb, 74); rolle.position = Vector2(x + lb + 30, R.y + 24); rolle.size = Vector2(minf(g.x - R.z - m - rolle.position.x, 900), g.y - R.y - R.w - 48)
	br = rolle.size.x - 14; inhalt.custom_minimum_size.x = br; call("_" + seite)
func kopf_(t: String) -> void: inhalt.add_child(ui.text(t, 23, GELB))
func absatz(t: String, gr := 17) -> void: var l := ui.text(t, gr, Color(1, 1, 1, 0.8)); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = br; l.add_theme_constant_override("outline_size", 0); inhalt.add_child(l)
func gitter(n: int) -> GridContainer: var g := GridContainer.new(); g.columns = n; g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 10); inhalt.add_child(g); return g
func kachel(g: GridContainer, t: String, f: Callable, bild := "", c := GRAU, gr := 20) -> Button:
	var b := ui.taste(t, f, gr, c); b.custom_minimum_size = Vector2((br - 10 * (g.columns - 1)) / g.columns, 78 if hoch else 66); b.clip_text = true; if bild: b.icon = Zeichen.bild(bild); b.add_theme_constant_override("icon_max_width", 28); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_constant_override("h_separation", 12)
	for f_: String in ["icon_normal_color", "icon_hover_color", "icon_pressed_color"]: b.add_theme_color_override(f_, GELB if c == GRAU else Color("#1d1a20"))
	g.add_child(b); return b
func hin(id: String) -> void: s.reise(id); ui.los()
func name_(id: String) -> String: return NAMEN.get(id, Geo.ORTE[id][0] if Geo.ORTE.has(id) else id)
# --- Seiten
func _spielen() -> void:
	var st: int = s.stufe_xp(); var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", Oberflaeche.kasten(GRAU, 16, 18)); p.custom_minimum_size.x = br; inhalt.add_child(p); var v := VBoxContainer.new(); p.add_child(v); v.add_child(ui.text("Level %d  ·  %d Bananen" % [st, s.bananen], 24)); var z: String = s.aufgabe.text(); if z: var l := ui.text("Als Nächstes: " + z, 19, Color("#ffd98a")); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child(l)
	kopf_("Schnell rein"); var g := gitter(2 if hoch else 3)
	for q: Array in [["fest", "faust"], ["vulkan", "duesen"], ["kaefig", "schlag"], ["halle", "auto"], ["himmel", "fliegen"], ["set", "faust"]]: kachel(g, name_(q[0]), hin.bind(q[0]), q[1])
	var g2 := gitter(2); kachel(g2, "Karte", func() -> void: ui.los(); ui.karte_auf(), "karte"); kachel(g2, "Tasche", func() -> void: ui.tasche(), "tasche"); ui._online(inhalt, br)
func _reisen() -> void:
	for a: Array in ZIELE:
		kopf_(a[0]); var g := gitter(2 if br < 760 else 3); for id: String in a[1]: kachel(g, name_(id), hin.bind(id))
func _figur() -> void:
	kopf_("Deine Figur"); var g := gitter(2 if br < 620 else 3); for id: String in Bau.D.looks: kachel(g, Bau.D.looks[id].info.name, func() -> void: s.neuer_look(id); neu(), "figur", GELB if id == s.look else GRAU, 18)
func zeile(t: String, hilfe := "") -> HBoxContainer:
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", Oberflaeche.kasten(Color(GRAU, 0.75), 14, 14)); p.custom_minimum_size.x = br; p.mouse_filter = MOUSE_FILTER_PASS; inhalt.add_child(p); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 8); p.add_child(h); var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_child(v); var l := ui.text(t, 20); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child(l)
	if hilfe: var k := ui.text(hilfe, 15, Color(1, 1, 1, 0.65)); k.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; k.add_theme_constant_override("outline_size", 0); v.add_child(k)
	return h
func schalter(k: String, t: String, hilfe := "") -> void:
	var an: bool = ui.E.w[k]; var b := ui.taste("An" if an else "Aus", func() -> void: stelle(k, not an), 20, GELB if an else Color("#17111a")); b.custom_minimum_size = Vector2(104, 54); zeile(t, hilfe).add_child(b)
func regler(k: String, t: String, a: float, b: float, st: float, hilfe := "") -> void:
	var h := zeile(t, hilfe); var v: float = ui.E.w[k]; var w := ui.text("%d %%" % roundi(v * 100), 21); w.custom_minimum_size.x = 78; w.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; w.size_flags_vertical = SIZE_SHRINK_CENTER
	for d: float in [-st, st]:
		var q := ui.taste("–" if d < 0 else "+", func() -> void: stelle(k, clampf(snappedf(v + d, 0.01), a, b)), 26, Color("#17111a")); q.custom_minimum_size = Vector2(62, 54); h.add_child(q); if d < 0: h.add_child(w)
func stelle(k: String, v) -> void: ui.E.setze(k, v); s.sichern(); ui._ordnen(); neu()
func _steuerung() -> void:
	if ui.touch:
		kopf_("Knöpfe"); regler("groesse", "Knopfgröße", 0.7, 1.3, 0.1); regler("deckung", "Deckkraft", 0.3, 1.0, 0.1); schalter("schrift", "Wörter auf den Knöpfen"); schalter("links", "Für Linkshänder", "Laufen rechts, Knöpfe links"); schalter("brumm", "Vibration")
		kopf_("Umsehen und Zielen"); regler("blick", "Tempo beim Umsehen", 0.4, 2.5, 0.1); regler("zielen", "Tempo beim Zielen", 0.2, 1.2, 0.1); schalter("hilfe", "Zielhilfe"); schalter("autofeuer", "Von allein schießen", "sobald ein Gegner im Fadenkreuz ist"); schalter("umgekehrt", "Hoch und runter tauschen")
		kopf_("Laufen"); schalter("rennen", "Rennen", "Stick ganz durchdrücken. Weit nach oben ziehen: läuft von allein weiter")
	else:
		kopf_("Maus"); regler("maus", "Mausempfindlichkeit", 0.2, 3.0, 0.1); regler("zielen", "Tempo beim Zielen", 0.2, 1.2, 0.1, "rechte Maustaste halten"); schalter("umgekehrt", "Hoch und runter tauschen")
		kopf_("Tasten"); absatz("Anklicken und neue Taste drücken. Pfeiltasten, Zahlen (Waffen), Tab und Esc sind fest."); var g := gitter(2 if br > 700 else 1)
		for k: String in Einstellung.TASTEN: var b := kachel(g, "%s:  %s" % [Einstellung.TASTEN[k][0], "Taste drücken …" if warte == k else ui.E.name_(k)], func() -> void: warte = k; neu(), "", GELB if warte == k else GRAU, 18); b.custom_minimum_size.y = 52; b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	kopf_("Kamera"); regler("weite", "Kameraabstand", 0.7, 1.6, 0.1, "Geht im Spiel auch mit zwei Fingern" if ui.touch else ""); var g2 := gitter(1); kachel(g2, "Alles zurücksetzen", func() -> void: ui.E.zurueck(); s.sichern(); ui._ordnen(); neu(), "laden")
func _bild() -> void:
	kopf_("Ton"); var to := ui.taste("An" if s.ton.an else "Aus", func() -> void: s.ton.stumm(s.ton.an); neu(), 20, GELB if s.ton.an else Color("#17111a")); to.custom_minimum_size = Vector2(104, 54); zeile("Musik und Geräusche").add_child(to)
	kopf_("Grafik"); var jetzt: int = 3 if Himmel.ultra else s.stufe; var g := gitter(2 if br < 700 else 4)
	for i in 4: kachel(g, ["Sparsam", "Mittel", "Hoch", "Ultra"][i], func() -> void: if i != jetzt: s.stufe = mini(i, 2); s.stand.set_value("s", "ultra", i == 3); s.sichern(); get_tree().reload_current_scene(), "", GELB if i == jetzt else GRAU)
	absatz("Beim Wechsel lädt die Welt neu, dein Stand bleibt. Ultra braucht am PC eine starke Grafikkarte.")
	kopf_("Auflösung"); var ga := gitter(3); for a: float in s.AUFL: kachel(ga, s.AUFL[a], func() -> void: ui.E.setze("aufl", a); s.sichern(); s.bildwerte(); neu(), "", GELB if a == ui.E.w.aufl else GRAU)
	absatz("Automatisch: so scharf wie dein Bildschirm, bei Rucklern etwas weniger. Jede andere Wahl bleibt fest. Mehr als dein Bildschirm zeigt, glättet das Bild, höchstens doppelt so fein.")
	kopf_("Bilder pro Sekunde"); var gr_ := gitter(5 if br > 700 else 3); for a: float in s.RATEN: kachel(gr_, s.RATEN[a], func() -> void: ui.E.setze("rate", a); s.sichern(); s.bildwerte(); neu(), "", GELB if a == ui.E.w.rate else GRAU)
	absatz("Im Browser gibt der Bildschirm das Höchste vor." if OS.has_feature("web") else "Über der Bildrate deines Bildschirms (%d) kommen die Bilder ohne Warten, das kann leicht reißen." % roundi(maxf(0, DisplayServer.screen_get_refresh_rate()))); schalter("zeig", "Bildrate anzeigen")
	if not OS.has_feature("web"):
		var g2 := gitter(2); if not OS.has_feature("mobile"): kachel(g2, "Vollbild (F11)", ui._vollbild, "bild")
		kachel(g2, "Beenden", ui._ende, "raus")
	kopf_("Quellen"); absatz("Geodaten © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de (Daten bearbeitet). Kartendaten © OpenStreetMap-Mitwirkende, ODbL. Oberflächen und Himmel zum Teil von Poly Haven, CC0. Körper der Menschen auf Grundlage von MakeHuman, CC0. Godot Engine, MIT-Lizenz. Festival, RheinAudio, EVT Media und TEA Mendig: Schriftzüge im Spiel sind eigene Entwürfe, keine offiziellen Logos.", 15)
func nimm_taste(e: InputEventKey) -> bool: # Tastenbelegung: die naechste Taste gehoert der gewaehlten Aktion
	if warte == "" or not e.pressed or e.echo: return false
	if e.keycode != KEY_ESCAPE: if not ui.E.belege(warte, e.keycode): return true
	warte = ""; s.sichern(); neu(); return true
