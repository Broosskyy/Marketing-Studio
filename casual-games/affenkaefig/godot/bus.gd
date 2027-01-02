class_name Bus extends Node3D
# Offener Doppeldecker im Pendelverkehr: Bahnhof, Innenstadt, Lava-Dome, Supermarkt, Festival. Man faehrt oben mit. Strecke: tools/gassen.gd
const LANG := 10.4; const BREIT := 2.5; const DECK := 2.42; const ANZAHL := 4; const HALTEZEIT := 8.0
var s: Node; var W := PackedVector2Array(); var halte := []; var laenge := 0.0; var B: Array[Dictionary] = []; var schrift_t := 0.0; var naechst: Dictionary = {}
func _init(spiel: Node, D: Dictionary) -> void:
	s = spiel; for i in range(0, D.weg.size(), 2): W.append(Vector2(D.weg[i], D.weg[i + 1]))
	laenge = W.size() * 1.5
	for h: Array in D.halte: halte.append({s = h[0] * 1.5, n = h[1], p = Vector2(h[2], h[3]), w = h[4], haus = h[5] > 0})
	var neu := Autonetz.da(); var netz := MeshInstance3D.new() if neu else _korpus(); for i in ANZAHL:
		var g := Node3D.new(); add_child(g); var m := MeshInstance3D.new(); m.mesh = netz.mesh; m.material_override = netz.material_override; m.visibility_range_end = 700; g.add_child(m); var rl: Array[Node3D] = []; if neu: m.add_child(Autonetz.baue("bus", 0, rl, m))
		for e: Array in [["AFFENKÄFIG SHUTTLE", 6.2, Vector3(1.29, 2.08, 0.4), PI / 2], ["AFFENKÄFIG SHUTTLE", 6.2, Vector3(-1.29, 2.08, 0.4), -PI / 2]]: _wort(g, e[0], e[1], e[2], e[3])
		var ziel := _wort(g, "FESTIVAL", 1.7, Vector3(0, 2.14, 5.25), 0); var hinten := _wort(g, "FESTIVAL", 1.7, Vector3(0, 2.14, -5.25), PI); B.append({o = g, s = 20.0 + laenge * i / ANZAHL, rad = rl, v = 0.0, warte = 0.0, a = 0.0, m = Vector2.ZERO, blockt = 0.0, frei = 0.0, halt = null, war = {}, schild = [ziel, hinten], gaeste = [], y = 0.0})
	netz.free(); for b in B: _stelle(b, 0)
func _wort(g: Node3D, t: String, br: float, p: Vector3, w: float) -> Label3D: var l := Bau.schrift_label(t, br, Bau.GELB, 130); l.position = p; l.rotation.y = w; g.add_child(l); return l
func _korpus() -> MeshInstance3D: # Nase nach +z
	var q := Quader.new(); var L := LANG / 2; var r := "c01a22"; var d := "17171b"
	q.kiste(Vector3(2.5, 0.95, LANG), Vector3(0, 0.82, 0), r, 0.25); q.kiste(Vector3(2.42, 0.62, LANG - 0.1), Vector3(0, 1.55, 0), "1c242c", 0.05); q.kiste(Vector3(2.5, 0.48, LANG), Vector3(0, 2.08, 0), d, 0.3); q.kiste(Vector3(2.52, 0.09, LANG + 0.02), Vector3(0, 1.26, 0), "ffb80a", 0.3)
	for z in 8: for e: float in [-1.23, 1.23]: q.kiste(Vector3(0.05, 0.64, 0.12), Vector3(e, 1.55, -L + 0.1 + z * (LANG - 0.2) / 7), r, 0.3)
	q.kiste(Vector3(2.2, 0.95, 0.06), Vector3(0, 1.4, L + 0.01), "10161c", 0.04); q.kiste(Vector3(1.9, 0.34, 0.05), Vector3(0, 2.14, L + 0.01), "0a0a0c", 0.3); q.kiste(Vector3(1.9, 0.34, 0.05), Vector3(0, 2.14, -L - 0.01), "0a0a0c", 0.3)
	for e: float in [-0.92, 0.92]: q.kiste(Vector3(0.36, 0.2, 0.06), Vector3(e, 0.72, L + 0.02), "fff0d0", 0.2, 2.2); q.kiste(Vector3(0.2, 0.36, 0.06), Vector3(e * 1.15, 0.85, -L - 0.02), "ff2020", 0.3, 1.4); q.stab(Vector3(e * 1.3, 1.9, L - 0.1), Vector3(e * 1.62, 1.75, L + 0.25), 0.04, d); q.kiste(Vector3(0.2, 0.34, 0.08), Vector3(e * 1.66, 1.58, L + 0.25), d)
	q.kiste(Vector3(2.44, 0.1, LANG - 0.1), Vector3(0, DECK - 0.05, 0), "5a5c60", 0.8, 0, 2); q.kiste(Vector3(2.4, 0.3, LANG - 0.4), Vector3(0, 0.32, 0), d, 0.8)
	for z: float in [-L + 0.04, L - 0.04]: q.kiste(Vector3(2.5, 0.75, 0.07), Vector3(0, DECK + 0.38, z), r, 0.25)
	for e: float in [-1.22, 1.22]:
		q.kiste(Vector3(0.06, 0.5, LANG), Vector3(e, DECK + 0.25, 0), r, 0.25); q.stab(Vector3(e, DECK + 0.95, -L), Vector3(e, DECK + 0.95, L), 0.05, "e8e8ea", 0.2)
		for z in 7: q.stab(Vector3(e, DECK + 0.4, -L + z * LANG / 6), Vector3(e, DECK + 0.95, -L + z * LANG / 6), 0.04, "e8e8ea", 0.2)
		for z in 5: var o := Vector3(e * 0.66, DECK, -3.9 + z * 1.0); q.kiste(Vector3(0.8, 0.1, 0.44), o + Vector3(0, 0.42, 0), "ffb80a", 0.6); q.kiste(Vector3(0.8, 0.55, 0.08), o + Vector3(0, 0.72, -0.24), "ffb80a", 0.6); q.kiste(Vector3(0.1, 0.4, 0.3), o + Vector3(0, 0.2, 0), d)
	for z: float in [-3.1, 3.2]: for e: float in [-1.12, 1.12]: q.rohr(Vector3(e - 0.16, 0.48, z), Vector3(e + 0.16, 0.48, z), 0.48, 0.48, "141416", 0.85, 20); q.rohr(Vector3(e - 0.17, 0.48, z), Vector3(e + 0.17, 0.48, z), 0.26, 0.26, "b8bec4", 0.3, 12)
	for e: float in [-0.8, 0.8]: q.kiste(Vector3(0.55, 0.95, 0.5), Vector3(e, DECK + 0.48, L - 0.45), d, 0.7); q.rohr(Vector3(e, DECK + 0.6, L - 0.72), Vector3(e, DECK + 0.6, L - 0.69), 0.2, 0.2, "ffb80a", 0.4, 16)
	return q.bau(700)
func punkt(x: float) -> Vector2: x = fposmod(x, laenge) / 1.5; var i := int(x); return W[i % W.size()].lerp(W[(i + 1) % W.size()], x - i)
func _stelle(b: Dictionary, dt: float) -> void:
	var v := punkt(b.s + 3.1); var h := punkt(b.s - 3.1); b.m = (v + h) / 2; b.a = atan2(v.x - h.x, v.y - h.y); var yv := Geo.ground(v.x, v.y); var yh := Geo.ground(h.x, h.y); b.y = (yv + yh) / 2 + 0.02; b.o.position = Vector3(b.m.x, b.y, b.m.y)
	for w: Node3D in b.rad: w.rotation.x = fposmod(b.s / 0.48, TAU)
	var n := -atan2(yv - yh, 6.2); b.o.rotation = Vector3(n if dt == 0 else lerpf(b.o.rotation.x, n, minf(1, dt * 6)), b.a, 0)
func lokal(b: Dictionary, p: Vector2) -> Vector2: var d: Vector2 = p - b.m; var si := sin(b.a); var co := cos(b.a); return Vector2(d.x * co - d.y * si, d.x * si + d.y * co) # quer, laengs
func stosse(e: Vector3, r: float, y: float) -> Vector3: # niemand laeuft oder faehrt durch den Bus
	if y > 2.6: return e
	for b in B:
		if absf(e.x - b.m.x) > 9 or absf(e.y - b.m.y) > 9: continue
		var q := lokal(b, Vector2(e.x, e.y)); var qx := BREIT / 2 + r - absf(q.x); var qz := LANG / 2 + r - absf(q.y); if qx <= 0 or qz <= 0: continue
		var si := sin(b.a); var co := cos(b.a); var n := Vector2(co, -si) * signf(q.x) if qx < qz else Vector2(si, co) * signf(q.y); if n == Vector2.ZERO: n = Vector2(co, -si)
		var t := minf(qx, qz); Geo.n = n; e = Vector3(e.x + n.x * t, e.y + n.y * t, maxf(e.z, t))
	return e
func bremse(x: float, z: float, si: float, co: float) -> float: # fuer den Verkehr dahinter
	var m := 99.0
	for b in B:
		if absf(b.m.x - x) > 18 or absf(b.m.y - z) > 18: continue
		for d: float in [-4.5, 0.0, 4.5]: var ax: float = b.m.x + sin(b.a) * d - x; var az: float = b.m.y + cos(b.a) * d - z; var f := ax * si + az * co; if f > 0 and f < 10 and absf(ax * co - az * si) < 2.0: m = minf(m, maxf(0, (f - 5) * 2))
	return m
func _hindernis(b: Dictionary, p: Vector2) -> float: # freie Strecke vor dem Bus, in Kurven entlang der Linie statt geradeaus
	var q := lokal(b, p); var m: float = q.y - LANG / 2 if q.y > 3 and q.y < 8 and absf(q.x) < 1.95 else 99.0
	if q.y < 0 or q.length() > 24: return m
	for i in 8: if punkt(b.s + 7.0 + i * 2.2).distance_squared_to(p) < 4.6: return minf(m, 6.0 + i * 2.2 - LANG / 2)
	return m
func tick(dt: float) -> void:
	var P: Vector2 = s._p(); naechst = {}; var nd := 99.0; schrift_t -= dt
	for i in ANZAHL:
		var b := B[i]; var weit: float = P.distance_to(b.m); b.o.visible = weit < 650; b.frei = maxf(0, b.frei - dt)
		if b.warte > 0:
			b.warte -= dt; b.v = 0.0; if b.warte <= 0: b.halt = null
		else:
			var kr := absf(angle_difference(b.a, _richt(b.s + 14))); var ziel := lerpf(15.0, 3.6, clampf(kr / 1.1, 0, 1)); var rest := 1e9; var hi: Dictionary
			for h: Dictionary in halte: var d := fposmod(h.s - b.s, laenge); if d < rest and not (h == b.war and d < 5): rest = d; hi = h
			if rest < 90: ziel = minf(ziel, sqrt(2 * 1.5 * maxf(0, rest - 0.4)) + 0.5)
			var eng := 99.0
			if weit < 420 and b.frei <= 0:
				if not s.mit and s.me.y < 2.5 and not (s.auto and s.auto.fly and s.auto.y > 3): eng = _hindernis(b, P)
				for c: Auto in s.alle(): if c.y < 2 and absf(c.x - b.m.x) < 28: eng = minf(eng, _hindernis(b, c.pos()) - 2)
				for l: Dictionary in s.leute: if absf(l.x - b.m.x) < 28: eng = minf(eng, _hindernis(b, Vector2(l.x, l.z)))
				for o: Dictionary in B: if o != b and o.m.distance_to(b.m) < 30: eng = minf(eng, _bushinter(b, o))
			if eng < 90: ziel = minf(ziel, maxf(0, eng - 1.6) * 0.9)
			if ziel < 0.4 and eng < 90: b.blockt += dt
			else: b.blockt = 0.0
			if b.blockt > 7: b.frei = 5.0; b.blockt = 0.0 # nach Hupen vorsichtig weiter, geparkte Autos sollen die Linie nicht aufhalten
			if b.blockt > 3 and b.blockt - dt <= 3 and weit < 60: s.ton.fx("horn", -8)
			b.v = move_toward(b.v, minf(ziel, 3.0) if b.frei > 0 else ziel, dt * (7.0 if ziel < b.v else 1.9)); b.s = fposmod(b.s + b.v * dt, laenge)
			if rest < 0.5 + b.v * dt: b.war = hi; b.warte = HALTEZEIT; b.halt = hi; if s.mit and s.mit_wo == b.o: s.ui.toast("Halt: %s" % hi.n)
			elif hi.n.to_upper() != b.schild[0].text: for l: Label3D in b.schild: l.text = hi.n.to_upper(); l.pixel_size = 1.7 / maxf(300, Bau.schrift.get_string_size(l.text, 0, -1, 64).x)
		_stelle(b, dt); _gaeste(b, weit)
		if not s.auto and not s.mit and s.me.y < 1.5 and b.v < 3.0: var q := lokal(b, P); if absf(q.x) < 3.4 and absf(q.y) < 6.6 and weit < nd: nd = weit; naechst = b
func _bushinter(b: Dictionary, o: Dictionary) -> float: # anderer Bus voraus in gleicher Richtung
	return _hindernis(b, o.m) - LANG / 2 - 1 if absf(angle_difference(b.a, o.a)) < 1.2 else 99.0
func _richt(x: float) -> float: var a := punkt(x); var b := punkt(x + 3); return atan2(b.x - a.x, b.y - a.y)
func _gaeste(b: Dictionary, weit: float) -> void: # Partyvolk auf dem Oberdeck
	if weit < 90 and b.gaeste.is_empty() and s.stufe > 0:
		for i in 3: var o := Affe.new(Affe.jemand()); o.scale = Vector3.ONE * 0.78; o.position = Vector3([-0.55, 0.6, 0.1][i], DECK, [-1.0 + 3.4, 1.4, 3.3][i]); o.rotation.y = [0.4, -0.5, PI][i]; b.o.add_child(o); b.gaeste.append(o)
	elif weit > 130 and b.gaeste.size():
		for o: Node in b.gaeste: o.queue_free()
		b.gaeste = []
	if weit < 90: for i in b.gaeste.size(): b.gaeste[i].dance(s.beat + i * 0.3, i)
func ankunft(h: Dictionary) -> float: # Sekunden bis zum naechsten Bus, grob
	var m := 1e9; for b in B: m = minf(m, 0.0 if b.halt != null and b.halt == h else fposmod(h.s - b.s, laenge) / 9.5)
	return m
func sitz(o: Node3D) -> Vector3: return o.transform * Vector3(0, DECK + 0.02, -0.1)
func absteigen(o: Node3D) -> Vector2: return Vector2(o.position.x, o.position.z) + Vector2(cos(o.rotation.y), -sin(o.rotation.y)) * -2.4 # rechts, zum Gehweg
