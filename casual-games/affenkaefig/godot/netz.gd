class_name Netz extends Node3D
# Online: gemeinsam durch Mendig. Gegenstelle ist ../server/server.mjs (Fassung 3): eine Welt fuer alle, Orte binaer, jeder bekommt seine Umgebung.
# Adresse: ?server=wss://..., im Web <meta name="game-server">, in der App die Projekteinstellung affenkaefig/server. Raum mit Freunden: ?raum=CODE
const RUFE := ["Los geht's!", "Folgt mir!", "Treffpunkt Festival", "Treffpunkt Bahnhof", "Wer will ein Rennen?", "Duell?", "Stark!", "Affengeil!"]
const TAKT := 0.1
const SPRUNG := 60.0 # weiter weg: nicht gleiten, sondern umsetzen
var s: Node; var ws: WebSocketPeer; var id := -1; var name_ := ""; var raum := ""; var duell := false; var punkte := 0; var tanz := 0
var andere := {}; var ziele: Array[Dictionary] = []; var versuche := 0; var warten := 0.0; var sende := 0.0; var schaden := {}; var wunsch := false; var runde: Runde; var brueche := {}; var url := ""; var still := 0.0
var welt := 0; var dichte := PackedByteArray(); var vorher := PackedByteArray(); var ruhig := 0; var rang := 0.0 # Spieler insgesamt, Karte aller Spieler, letzte eigene Meldung

func _init(spiel: Node) -> void:
	s = spiel; runde = Runde.new(spiel, self); url = adresse(s.probe); raum = sauber(str(s.probe.get("raum", "")))
static func erlaubt(u: String) -> bool: # nur verschluesselt, unverschluesselt nur auf dem eigenen Rechner
	return u.begins_with("wss://") or u.begins_with("ws://127.0.0.1:") or u.begins_with("ws://localhost:")
static func adresse(probe: Dictionary) -> String:
	var u := str(probe.get("server", "")).uri_decode()
	if u == "" and OS.has_feature("web"): u = str(JavaScriptBridge.eval("document.querySelector('meta[name=\"game-server\"]')?.content||''"))
	if u == "": u = str(ProjectSettings.get_setting("affenkaefig/server", ""))
	return u if erlaubt(u) else ""
static func sauber(t: String) -> String:
	var r := ""
	for z in t.to_upper(): if z in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" and r.length() < 6: r += z
	return r
static func neuer_code() -> String:
	var r := ""
	for i in 5: r += "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"[randi() % 32]
	return r
func online() -> bool: return ws != null and id >= 0
func zeile() -> String:
	if not wunsch: return ""
	if not online(): return "Verbinde …"
	return "%s%d online%s" % ["%s  ·  " % raum if raum else "", maxi(welt, andere.size() + 1) if raum == "" else andere.size() + 1, "\n" + runde.zeile() if runde.zeile() else "\nDuell  ·  %d Punkte" % punkte if duell else ""]

func rein(code := "") -> void:
	raus(); raum = sauber(code)
	if url == "": s.ui.toast("Der Online-Server ist noch nicht geschaltet"); return
	wunsch = true; versuche = 0; _verbinde()
func raus() -> void:
	wunsch = false; duell = false; punkte = 0
	if ws: ws.close()
	_leer()
func _leer() -> void:
	if s.netz == self: runde.leer(); s.bau.leeren(true)
	ws = null; id = -1; welt = 0; dichte.clear(); vorher.clear(); schaden.clear(); brueche.clear()
	for i: int in andere.keys(): _weg(i)
	for o: Node in schar: o.queue_free()
	schar.clear()
func _verbinde() -> void:
	ws = WebSocketPeer.new(); ws.inbound_buffer_size = 1 << 18; warten = 0.0; still = 0.0
	if ws.connect_to_url(url) != OK: _abbruch()
func _abbruch() -> void:
	_leer()
	if not wunsch: return
	versuche += 1
	if versuche > 6: wunsch = false; s.ui.toast("Keine Verbindung zum Online-Server"); return
	warten = minf(12, 1.5 * versuche); s.ui.toast("Verbindung weg, neuer Versuch …")
func _sag(m: Dictionary) -> void: if online() and ws.get_ready_state() == WebSocketPeer.STATE_OPEN: ws.send_text(JSON.stringify(m))

func tick(dt: float) -> void:
	if not wunsch: return
	if ws == null:
		warten -= dt; if warten <= 0: _verbinde()
		return
	ws.poll(); still += dt; var st := ws.get_ready_state()
	if st == WebSocketPeer.STATE_CLOSED or st == WebSocketPeer.STATE_CONNECTING and still > 10: _abbruch(); return
	if st != WebSocketPeer.STATE_OPEN: return
	if id < 0 and not ws.has_meta("hi"): ws.set_meta("hi", true); ws.send_text(JSON.stringify({t = "hi", v = 3, look = s.look, raum = raum}))
	while ws != null and ws.get_available_packet_count() > 0:
		var b := ws.get_packet(); if not ws.was_string_packet(): _bytes(b); continue
		var m: Variant = JSON.parse_string(b.get_string_from_utf8()); if m is Dictionary: _lies(m)
	if not online(): return
	sende -= dt; if sende <= 0: sende = TAKT; _melde()
	for q: int in schaden: _sag({t = "hit", id = q, w = schaden[q][0], n = snappedf(schaden[q][1], 0.1)})
	for k: String in brueche: _sag({t = "bruch", k = k, n = snappedf(brueche[k], 0.1)})
	brueche.clear(); runde.tick(dt)
	schaden.clear(); ziele.clear(); visible = Geo.tief == null and not s.kaefig.an
	rang -= dt; if rang <= 0: rang = 0.4; _ordne()
	for g: Dictionary in andere.values(): _bewege(g, dt)
	_schar()
func _melde() -> void: # wer unten im Keller oder im Kaefig ist, bleibt fuer die anderen vor der Tuer stehen
	if Geo.tief or s.kaefig.an: return
	var me: Dictionary = s.me; var c: Auto = s.auto; var fl := (1 if s.gleit else 0) + (2 if s.schwebt else 0) + (4 if duell else 0) + (8 if s.mit else 0)
	var v: float = c.v if c else Vector2(me.vx, me.vz).length(); var l := [me.x, me.y, me.z, fposmod(c.a if c else me.a, TAU), v, Auto.T.keys().find(c.art) if c else -1, me.emote, Kampf.REIHE.find(s.kampf.hand), fl, clampf(s.blick.y, -1.5, 1.5)]
	var b := packe(l); ruhig = ruhig + 1 if b == vorher else 0; if ruhig % 10 and ruhig > 3: return # wer stillsteht, meldet sich nur einmal je Sekunde
	vorher = b; if online() and ws.get_ready_state() == WebSocketPeer.STATE_OPEN: ws.send(b)
static func packe(l: Array) -> PackedByteArray: # x y z Richtung Tempo Auto Tanz Waffe Schalter Neigung -> 22 Bytes, siehe server/leitung.mjs
	var b := PackedByteArray(); b.resize(22); b[0] = 1; for i in 3: b.encode_float(1 + i * 4, l[i])
	b.encode_s16(13, int(wrapf(l[3], -PI, PI) * 10000)); b.encode_s16(15, int(clampf(l[4], -30, 120) * 100)); for i in 4: b.encode_s8(17 + i, l[5 + i])
	b.encode_s8(21, int(l[9] * 80)); return b
static func stand(b: PackedByteArray) -> Array: # Umgebung: je Mitspieler [Nummer, x, y, z, Richtung, Tempo, Auto, Tanz, Waffe, Schalter, Neigung, draussen]
	var L := []; var o := Vector3(b.decode_float(1), b.decode_float(5), b.decode_float(9))
	for i in range(13, b.size() - 19, 20): L.append([b.decode_u32(i), o.x + b.decode_s16(i + 4) / 64.0, o.y + b.decode_s16(i + 6) / 20.0, o.z + b.decode_s16(i + 8) / 64.0, b.decode_s16(i + 10) / 5000.0, b.decode_s16(i + 12) / 100.0, b.decode_s8(i + 14), b.decode_s8(i + 15), b.decode_s8(i + 16), b.decode_s8(i + 17), b.decode_s8(i + 18) / 80.0, b.decode_s8(i + 19)])
	return L
func _bytes(b: PackedByteArray) -> void:
	if b.size() >= 13 and b[0] == 2: for e: Array in stand(b): if andere.has(e[0]): _stand(andere[e[0]], e)
	if b.size() >= 5 and b[0] == 3: welt = b.decode_u32(1); dichte = b.slice(5) # je Feld von 64 m: x, z, Anzahl
func _ordne() -> void: # die Naechsten als volle Figur, der Rest als einfache Gestalt in der Menge
	var P: Vector2 = s._p(); var l := andere.values().filter(func(g: Dictionary) -> bool: return g.da); for g: Dictionary in l: g.weit = Vector2(g.x, g.z).distance_to(P)
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.weit < b.weit); var voll: int = [10, 20, 48][s.stufe]; for i in l.size(): l[i].voll = i < voll or l[i].car >= 0 and i < voll * 2

func _lies(m: Dictionary) -> void:
	match m.get("t"):
		"you":
			id = int(m.id); name_ = str(m.name).left(24); versuche = 0; s.himmel.uhr = fposmod(float(m.get("zeit", 0)), 790.0); s.einwohner.versatz = float(m.get("zeit", 0)) - Time.get_unix_time_from_system(); s.ui.toast("Online als %s%s" % [name_, "  ·  Raum %s" % raum if raum else ""]) # gleiche Tageszeit fuer alle
		"alt": wunsch = false; s.ui.toast("Bitte das Spiel aktualisieren, der Server ist neuer"); _leer()
		"welt": welt = int(m.n); if int(m.rw) and not runde.dabei: s.ui.toast("Battle Royale: %d warten. Mach mit über das Menü" % int(m.rw))
		"npc": if visible: s.einwohner.fern(int(m.i), int(m.w), _ort(andere[int(m.von)]) if andere.has(int(m.von)) else Vector3.ZERO)
		"bauleer":
			for k: String in s.bau.teile.keys(): var q: Dictionary = s.bau.teile[k]; if q.get("fern", false) and floori(q.z.x * 3 / 64.0) == int(m.f[0]) and floori(q.z.y * 3 / 64.0) == int(m.f[1]): s.bau.weg(k)
		"full": wunsch = false; s.ui.toast("Der Server ist gerade voll"); _leer()
		"da":
			for e: Array in m.l: if int(e[0]) != id: _da(int(e[0]), str(e[1]).left(24), str(e[2]))
		"bye": for i: float in m.l: _weg(int(i))
		"bau": for q: Array in m.l: _teil(q)
		"bauweg":
			for k: String in m.l:
				if s.bau.teile.has(k) and visible: var ort: Vector3 = s.bau.teile[k].o.position; if ort.distance_to(s._p3_abs()) < 90: s.splitter.los(ort, 12, 4, [Color("#8a5a30")]); s.ton.fx("smash")
				s.bau.weg(k)
		"rw", "rs", "rl", "rk", "re", "kiste": runde.lies(m)
		"ruf": var g: Dictionary = andere.get(int(m.id), {}); if g.size() and int(m.n) in range(RUFE.size()): g.ruf = 4.0; g.sagt = RUFE[int(m.n)]; _schild(g); s.ui.toast("%s: %s" % [g.name, g.sagt])
		"f": if visible: var a := _vek(m.a); s.kampf._spur(a, _vek(m.b)); if a.distance_to(s._p3_abs()) < 80: s.ton.fx("shot")
		"hit": # Leben fuehrt der Server
			var k: Kampf = s.kampf; if k.tot > 0: return
			k.pause = 0; k.leben = maxf(1, float(m.hp)); k.schild = float(m.get("s", 0)); s.ui.rot = minf(1, s.ui.rot + 0.12 + float(m.n) * 0.012); if m.n >= 8: s.ton.fx("hurt")
		"traf": var g: Dictionary = andere.get(int(m.id), {}); if g.size(): g.hp = float(m.hp); s.ui.zahl(_ort(g) + Vector3(0, 1.4, 0), roundi(float(m.n)))
		"aus": _aus(int(m.id), int(m.von), int(m.punkte), int(m.get("platz", 0)), m.has("auf"))
		"neu": if s.kampf.tot <= 0: s.kampf.leben = 100.0
static func _vek(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
func _teil(q: Array) -> void: # Bauteil von jemand anderem
	var t: String = Bauen.TEILE[int(q[0])]; var z := Vector2i(int(q[1]), int(q[2])); var k := Bauen.schluessel(t, z, int(q[3]), int(q[4])); if s.bau.setze({t = t, z = z, e = int(q[3]), d = int(q[4]), k = k}): s.bau.teile[k].fern = true
func _aus(wer: int, von: int, n: int, platz: int, auf: bool) -> void:
	var a: String = "Du" if von == id else andere.get(von, {}).get("name", "Der Sturm")
	if platz: if von == id: runde.abschuesse = n
	if wer == id and not auf: s.kampf.schild = 0; s.kampf.schade(9999); s.ui.toast("%s hat dich gebonkt" % a)
	if platz: runde.raus(wer, platz)
	if auf or wer == id: return
	var g: Dictionary = andere.get(wer, {}); if g.is_empty(): return
	s.splitter.los(_ort(g) + Vector3(0, 0.8, 0), 26, 6, [Bau.GELB, Bau.GELB, Bau.ROT, Bau.WEISS])
	if von == id: punkte = punkte if platz else n; s.bananen += 5; s.gesamt += 5; s.erfahrung(20); s.ton.fx("super"); s.ui.toast("Du hast %s gebonkt  ·  %d Punkte" % [g.name, n])
	else: s.ui.toast("%s hat %s gebonkt" % [a, g.name])

func _da(i: int, n: String, look: String) -> void:
	var neu := not andere.has(i); if not neu: if andere[i].look == look: return
	if not neu: _weg(i)
	andere[i] = {id = i, name = n, look = look if Bau.D.looks.has(look) else "classic", o = null, auto = null, waffe = null, schirm = null, tafel = null, x = 0.0, y = 0.0, z = 0.0, a = 0.0, v = 0.0, car = -1, emo = -1, hand = 0, fl = 0, neig = 0.0, aus = false, hp = 100.0, ph = 0.0, t = 0.0, da = false, von = Vector4.ZERO, nach = Vector4.ZERO, ruf = 0.0, sagt = "", art = "spieler", takt = TAKT, voll = true, weit = 0.0, frisch = true}
	if neu and id >= 0 and s.spielt and raum: s.ui.toast("%s ist da" % n)
func _weg(i: int) -> void:
	var g: Dictionary = andere.get(i, {}); if g.is_empty(): return
	_nackt(g); andere.erase(i)
func _nackt(g: Dictionary) -> void:
	for k: String in ["o", "auto", "schirm"]: if g[k]: g[k].queue_free(); g[k] = null
	g.waffe = null; g.tafel = null; g.erase("hat")
func _stand(g: Dictionary, e: Array) -> void: # Zwischen zwei Meldungen wird geglitten
	var n := Vector4(e[1], e[2], e[3], e[4]); var ab := Vector2(n.x - g.x, n.z - g.z).length(); g.frisch = not g.da or ab > SPRUNG or g.t > 0.9 and ab > 2.0 # war kurz ausser Sicht: umsetzen statt rutschen
	if g.da: g.takt = clampf(lerpf(g.takt, g.t, 0.5), TAKT, 0.8)
	g.von = n if g.frisch else Vector4(g.x, g.y, g.z, g.a); g.nach = n; g.t = 0.0; g.da = true
	g.v = float(e[5]); g.car = int(e[6]); g.emo = int(e[7]); g.hand = clampi(int(e[8]), 0, Kampf.REIHE.size() - 1); g.fl = int(e[9]); g.neig = float(e[10]); g.aus = int(e[11]) == 1; if not g.aus and g.hp <= 0: g.hp = 100.0
func _ort(g: Dictionary) -> Vector3: return Vector3(g.x, Geo.alt(g.x, g.z, g.y), g.z)

func _bewege(g: Dictionary, dt: float) -> void:
	if not g.da: return
	g.t += dt; var k: float = minf(1.6, g.t / (g.takt * 1.25)); g.x = lerpf(g.von.x, g.nach.x, k); g.y = maxf(0, lerpf(g.von.y, g.nach.y, k)); g.z = lerpf(g.von.z, g.nach.z, k); g.a = lerp_angle(g.von.w, g.nach.w, minf(1, k))
	var d := Vector2(g.x, g.z).distance_to(s._p())
	if d > 420 or not g.voll:
		if g.o: _nackt(g)
		g.ph += dt * g.v * (3.9 if g.v < 2.2 else 2.3); return
	if g.o == null:
		if d > 380: return
		g.o = Affe.new(g.look); g.o.scale = Vector3.ONE * 0.82; add_child(g.o); g.tafel = Label3D.new(); g.tafel.font = Bau.schrift; g.tafel.font_size = 40; g.tafel.outline_size = 12; g.tafel.pixel_size = 0.009; g.tafel.billboard = BaseMaterial3D.BILLBOARD_ENABLED; g.tafel.no_depth_test = false; g.tafel.position.y = 2.55; g.tafel.visibility_range_end = 90; g.o.add_child(g.tafel); _schild(g)
	if g.ruf > 0: g.ruf -= dt; if g.ruf <= 0: _schild(g)
	var o: Affe = g.o; var art: String = Auto.T.keys()[g.car] if g.car >= 0 and g.car < Auto.T.size() else ""
	if (g.auto.art if g.auto else "") != art:
		if g.auto: g.auto.queue_free(); g.auto = null
		if art: g.auto = Auto.new(art, fposmod(g.id * 0.381, 1)); add_child(g.auto)
	var hand: String = Kampf.REIHE[g.hand] if art == "" and not g.fl & 8 else "faust"
	if g.get("hat", "faust") != hand:
		if g.waffe: g.waffe.queue_free(); g.waffe = null
		g.hat = hand
		if hand not in ["faust", "kraft"]: g.waffe = Kampf._waffe(hand); g.waffe.position = Vector3(0.16, 1.42, 0.78); o.add_child(g.waffe)
	var im_duell: bool = runde.feind(g) or not runde.dabei and not runde.lebt.has(g.id) and duell and g.fl & 4 and not g.aus; if g.get("rot", false) != im_duell: g.rot = im_duell; g.tafel.modulate = Color("#ff6a5a") if im_duell else Color.WHITE
	var gleitet: bool = g.fl & 1 and art == ""; if gleitet and g.schirm == null: g.schirm = Flieger.gleiter(); add_child(g.schirm)
	if g.schirm: g.schirm.visible = gleitet
	o.visible = not g.aus; o.sk.visible = g.auto == null or g.auto.offen(); o.position = _ort(g); o.rotation = Vector3(0, g.a, 0) # in geschlossenen Wagen sieht man niemanden, der Name bleibt
	if g.auto:
		var c: Auto = g.auto; c.x = g.x; c.y = g.y; c.z = g.z; c.a = g.a; c.v = g.v; c.on = true; c.vy = 0.0 if g.y > 0.3 else -9.0; c.sync(dt); c.fahrer(o); return
	if g.fl & 8: o.sit(); return
	g.ph += dt * g.v * 1.75
	if g.fl & 2: var t := minf(1, g.v / 34.0); o.reset(0.15 + t * 1.05); o.arms(0.5 * t, 0.35, 0.5 * t, 0.35); o.elbow(0.3, 0.3); o.legs(0.15, -0.35, 0.3, 0.9)
	elif gleitet: o.reset(0.35); o.arms(-2.7, 0.35, -2.7, 0.35); o.elbow(0.2, 0.2); o.legs(0.35, 0.15, 0.5, 0.7); g.schirm.position = o.position; g.schirm.rotation = Vector3(0, g.a, 0)
	elif g.emo >= 0 and g.v < 1: o.dance(s.beat, g.emo)
	elif g.waffe and g.hat not in ["hammer", "klinge", "bauen"]: o.aim(g.ph, minf(1, g.v / 7)); g.waffe.rotation.x = g.neig * 0.6 - 0.17
	else: o.run(g.ph, minf(1, g.v / 7))
	if im_duell: ziele.append(g)
# Wer nicht unter den Naechsten ist, laeuft als einfache Gestalt mit: je Koerperform zwei Netze, selber Shader wie die Einwohner
var schar: Array = []; static var wahl := {}
static func gestalt(look: String) -> Vector2i: # Koerperform und Nummer der Kleidung
	if not wahl.has(look):
		wahl[look] = Vector2i(0, 0)
		for f in Einwohner.FORMEN.size():
			var F := Form.lade(Einwohner.FORMEN[f]); var l := []; for id: String in Bau.D.looks: if F.hat("n2" + id): l.append(id)
			if look in l: wahl[look] = Vector2i(f, l.find(look))
	return wahl[look]
func _schar() -> void:
	var je := Einwohner.FORMEN.map(func(_x: String) -> Array: return []); for g: Dictionary in andere.values(): if g.da and not g.voll and not g.aus and g.car < 0: je[gestalt(g.look).x].append(g)
	if schar.is_empty():
		if je.all(func(l: Array) -> bool: return l.is_empty()): return
		for f in je.size(): for j in 2: schar.append(_netz_schar(f, j))
	var jetzt: float = s.einwohner.t - s.einwohner.nullt
	for f in je.size():
		var l: Array = je[f]; var n := mini(l.size(), 64)
		for j in 2: var mm: MultiMesh = schar[f * 2 + j].multimesh; mm.visible_instance_count = n; for i in n: var g: Dictionary = l[i]; var was: int = g.emo if g.emo >= 0 and g.v < 1 else 16 if g.v < 0.3 else 14 if g.v < 2.2 else 15; mm.set_instance_transform(i, Transform3D(Basis(Vector3(jetzt, 0, 0.82), Vector3(sin(g.a), 0, cos(g.a)), Vector3(0, was, fposmod(g.ph / TAU, 1))), _ort(g))); mm.set_instance_custom_data(i, Color(gestalt(g.look).y, 0, 0, 0))
func _netz_schar(f: int, j: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Festival.fan_netz(Einwohner.FORMEN[f], ["n2", "n3"][j])[0]; mm.instance_count = 64; for i in 64: mm.set_instance_color(i, Color.WHITE)
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; var m: ShaderMaterial = s.einwohner._stoff(f, j).duplicate(); m.set_shader_parameter("grenze", Vector2(s.einwohner.nah, 1e5) if j else Vector2(-1, s.einwohner.nah)); o.material_override = m; o.custom_aabb = AABB(Vector3(-6000, -100, -7500), Vector3(9000, 2000, 9500)); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(o); return o
func _schild(g: Dictionary) -> void: if g.tafel: g.tafel.text = "%s\n%s" % [g.sagt, g.name] if g.ruf > 0 else g.name

# Aufrufe aus dem Spiel
func treffer(g: Dictionary, n: float, p: Vector3) -> void: # aus Kampf.verletze: sammeln, einmal je Bild melden
	s.splitter.los(p, 4, 2.5, [Bau.GELB, Bau.WEISS]); var w: String = s.kampf.hand
	if schaden.has(g.id): schaden[g.id][1] += n
	else: schaden[g.id] = [w, n]
func gebaut(q: Dictionary) -> void: if online(): s.bau.teile[q.k].fern = true; _sag({t = "bau", q = [Bauen.TEILE.find(q.t), q.z.x, q.z.y, q.e, q.d]})
func bruch(k: String, n: float) -> void: brueche[k] = brueche.get(k, 0.0) + n
func schuss(a: Vector3, b: Vector3) -> void: _sag({t = "f", a = [a.x, a.y, a.z].map(func(w: float) -> float: return snappedf(w, 0.01)), b = [b.x, b.y, b.z].map(func(w: float) -> float: return snappedf(w, 0.01))})
func ruf(n: int) -> void: _sag({t = "ruf", n = n}); s.ui.toast(RUFE[n])
func neuer_look() -> void: _sag({t = "look", look = s.look})
func schalte_duell() -> void:
	duell = not duell; s.ui.toast("Duell an: Wer es auch anhat, kann dich treffen" if duell else "Duell aus")
