extends Node
# Dreht Teaser und Trailer im Spiel. probe=film shot=<name> aus=<ordner> [stich=3 fuer Probebilder]; Ablauf siehe tools/film.sh
const BPM := 132.0; const FPS := 30.0
# Name: Laenge in Schlaegen, Uhrzeit (0-330 Tag, 330-460 Abend, 460-540 Daemmerung, 540-700 Nacht, 710-790 Morgen), Vorlauf in Sekunden
const SHOTS := {"stadt": [8, 752, 1.0], "see": [4, 60, 1.0], "gasse": [4, 40, 3.0], "affe": [8, 432, 1.5], "platz": [8, 500, 1.0], "buehne": [8, 600, 2.0], "menge": [4, 600, 2.0], "zirkus": [4, 600, 2.0], "jubel": [4, 590, 2.0],
	"strasse": [4, 590, 1.6], "drift": [4, 425, 8.0], "kart": [4, 60, 9.0], "bike": [4, 455, 2.0], "jet": [4, 415, 1.5], "kampf": [6, 600, 0.2], "gold": [6, 560, 0.5], "strahl": [4, 480, 2.4], "koloss": [4, 380, 1.0], "royale": [4, 200, 2.0], "feuer": [4, 60, 2.0], "keller": [4, 60, 1.5],
	"vulkan": [8, 465, 1.0], "magmor": [8, 395, 0.2], "mech": [8, 405, 1.0], "finale": [16, 600, 3.0], "monster": [4, 418, 0.6], "tanz": [4, 600, 1.0], "augen": [4, 600, 1.0], "tor": [4, 600, 1.5], "hangar": [8, 600, 1.5], "theke": [4, 600, 1.5], "pult": [4, 600, 1.5]}
var s: Node; var cam := Camera3D.new(); var kam: Callable; var je := Callable(); var t := -99.0; var N := 0; var i := -1; var hk := false; var aus := ""; var stich := 0; var name_ := ""; var P := Vector3.ZERO; var L := Vector3.ZERO; var weg := []; var g := {}; var nr := 0; var von := 0; var bis := 0; var voll := 1
func _ready() -> void:
	s = get_parent(); s.ui.visible = false; name_ = s.probe.shot; aus = s.probe.aus; stich = int(s.probe.get("stich", 0)); var d: Array = SHOTS[name_]; s.himmel.uhr = float(d[1]); s.himmel.letzte = -99.0; s.vulkan.naechste = 1e9; s.wetter.fest_ = true; seed(int(s.probe.get("saat", 7)))
	var gr := get_viewport().get_visible_rect().size; hk = gr.y > gr.x; cam.near = 0.2; cam.far = 9000; cam.fov = 55; add_child(cam); cam.make_current(); get_viewport().scaling_3d_scale = 1.0; N = roundi((d[0] + 0.5) * 60.0 / BPM * FPS); t = -float(d[2]); voll = N
	call("_" + name_); s.stadt.update(s._p3(), 3); while s.stadt.update(s._p3(), 3) > 0: pass
	for q in s.einsatz.saeulen.values(): q[0].visible = false; q[0].process_mode = PROCESS_MODE_DISABLED
	var vb: PackedStringArray = str(s.probe.get("vb", "0-99")).split("-"); von = roundi(float(vb[0]) * 60 / BPM * FPS); bis = mini(N, roundi((float(vb[1]) + 0.3) * 60 / BPM * FPS)); N = bis if stich == 0 else N; get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
	if s.probe.has("msaa"): get_viewport().msaa_3d = int(s.probe.msaa) as Viewport.MSAA
	RenderingServer.render_loop_enabled = false; RenderingServer.frame_post_draw.connect(_da); await get_tree().process_frame; nr = 1
func ab(o: Vector3, a: float, v: Vector3) -> Vector3: return o + Basis(Vector3.UP, a) * v
func boden(x: float, z: float, h := 0.0) -> Vector3: return Vector3(x, Geo.ground(x, z) + h, z)
func q(u: float) -> float: return u * u * (3 - 2 * u)
func _process(dt: float) -> void:
	if nr == 0: return
	t += dt; for e in s.einsatz.saeulen.values(): e[0].visible = false
	s.aufgabe.ruf.visible = false; s.aufgabe.ruf2.visible = false; s.saeule.visible = false; s.kampf.leben = s.kampf.voll()
	if i < 0 and t >= 0: i = 0; s.ton.b = float(g.get("b0", 48.0)); s.beat = s.ton.b
	elif i >= 0: i += 1
	if i >= N: get_tree().quit(); set_process(false); return
	if je.is_valid(): je.call(dt)
	var k: Array = kam.call(maxf(t, 0), clampf(t / (voll / FPS), 0, 1)); var p: Vector3 = k[0]; if not g.has("frei") and Geo.tief == null: p.y = maxf(p.y, Geo.ground(p.x, p.z) + 0.35)
	var b: float = minf(1, s.beben) * g.get("ruck", 0.1); p += Vector3(sin(t * 61) + sin(t * 37), sin(t * 53), cos(t * 47)) * b; cam.global_position = p; cam.look_at(k[1]); cam.fov = k[2] * (1.18 if hk else 1.0); if k.size() > 3: cam.rotate_object_local(Vector3.BACK, k[3])
	s.himmel.kuppel.position = p; var m := false
	if i >= 0: m = stich == 0 and i >= von and i < bis; if stich: for j in stich: var z := roundi((j + 0.5) / stich * N); m = m or i in [z - 1, z]
	RenderingServer.render_loop_enabled = m or i < 0 and t > -0.12
func _da() -> void:
	if i < 0 or i >= N or not RenderingServer.render_loop_enabled: return
	if stich and not range(stich).any(func(j: int) -> bool: return i == roundi((j + 0.5) / stich * N)): return
	var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.save_jpg("%s/%s_%04d.jpg" % [aus, name_, i], 0.96)
func fahr(typ: String, c: Vector2, r: float, v: float) -> void: # Wagen auf der laengsten geraden Strasse im Umkreis
	var best := []; for n in Geo.P.size():
		if Geo.P[n].distance_to(c) > r: continue
		for e in range(0, Geo.E[n].size(), 3):
			var l := [Geo.P[n], Geo.P[Geo.E[n][e]]]; var w: int = Geo.E[n][e]; var von := n; var gut := true; var lang: float = l[0].distance_to(l[1])
			while gut and lang < 400:
				gut = false; var d: Vector2 = (l[-1] - l[-2]).normalized()
				for f in range(0, Geo.E[w].size(), 3): var z: int = Geo.E[w][f]; if z != von and (Geo.P[z] - Geo.P[w]).normalized().dot(d) > 0.985: lang += Geo.P[w].distance_to(Geo.P[z]); l.append(Geo.P[z]); von = w; w = z; gut = true; break
			if lang > g.get("lang", 0.0): g.lang = lang; best = l
	weg = best; var a := atan2(weg[1].x - weg[0].x, weg[1].y - weg[0].y); var c_ := Auto.new(typ, 0.58); c_.place(weg[0].x, weg[0].y, a); c_.keep = true; s.add_child(c_); s.autos.append(c_); s._einsteigen(c_); c_.v = v; g.v = v; g.s = 0.0; print("STRASSE ", name_, " ", g.lang, " ", weg[0])
func auf_weg(d: float) -> Vector2:
	for j in weg.size() - 1:
		var l: float = weg[j].distance_to(weg[j + 1])
		if d <= l: return weg[j].lerp(weg[j + 1], d / l)
		d -= l
	return weg[-1]
func folge(dt: float) -> void: g.s += g.v * dt; var p := auf_weg(g.s); var w := auf_weg(g.s + 9); var c: Auto = s.auto; c.x = p.x; c.z = p.y; c.v = g.v; c.vx = sin(c.a) * g.v; c.vz = cos(c.a) * g.v; if w.distance_to(p) > 1: c.a = lerp_angle(c.a, atan2(w.x - p.x, w.y - p.y), minf(1, dt * 6))
func versteckt() -> void: je = func(_d: float) -> void: s.affe.visible = false
# --- Ruhiger Anfang
func _stadt() -> void:
	s.hin(-2420, -960, 0); versteckt(); kam = func(_t: float, u: float) -> Array: var h := Geo.ground(-2500, -934); return [Vector3(-2660, h + 40, -1090).lerp(Vector3(-2575, h + 21, -1010), q(u)), Vector3(-2500, h + 17, -934).lerp(Vector3(-2470, h + 12, -930), u), 46]
func _see() -> void:
	s.hin(-4100, -4330, 0); versteckt(); kam = func(_t: float, u: float) -> Array: var h := Geo.ground(-4161, -4360); return [Vector3(-4290, h + 34, -4260).lerp(Vector3(-4240, h + 40, -4290), u), Vector3(-4140, h + 14, -4380), 50]
func _gasse() -> void:
	fahr("kombi", Vector2(-2150, -960), 330, 0.0); var c: Auto = s.auto; s._aussteigen(); s.autos.erase(c); c.queue_free(); var p := auf_weg(40); s.hin(p.x, p.y, 0); versteckt()
	kam = func(_t: float, u: float) -> Array: var a := auf_weg(30 + u * 13); var b := auf_weg(62 + u * 10); return [boden(a.x, a.y, 1.5 + u * 0.9), boden(b.x, b.y, 3.2), 52]
func _affe() -> void:
	s.hin(-330, -120, atan2(330, 60)); s.ui.E.w.rennen = false; s.probe.gas = 1; s.me.x = -330; je = func(_d: float) -> void: s.me.vx *= 0.42; s.me.vz *= 0.42
	kam = func(_t: float, u: float) -> Array: var o: Vector3 = s._p3_abs(); var a: float = s.me.a; return [ab(o, a, Vector3(1.6 - u * 2.4, 0.55 + u * 0.75, 3.6 - u * 1.0)), ab(o, a, Vector3(0, 1.45 + u * 0.1, 0)), 42]
func _platz() -> void:
	s.hin(0, 60, PI); versteckt(); kam = func(_t: float, u: float) -> Array: return [boden(-20, 215, 3).lerp(boden(40, 150, 62), q(u)), boden(0, 0, 8).lerp(boden(-10, -90, 14), q(u)), 55]
# --- Festival
func _buehne() -> void:
	s.hin(0, 8, PI); s.fest.grosse_show(); versteckt(); kam = func(_t: float, u: float) -> Array: return [boden(-15, 20, 3.2).lerp(boden(9, -26, 13), q(u)), boden(0, -118, 26).lerp(boden(0, -118, 31), u), 62]
func _menge() -> void:
	s.hin(-16, -44, PI); versteckt(); kam = func(_t: float, u: float) -> Array: return [boden(-22, -60, 2.7).lerp(boden(-13, -62, 3.0), u), boden(4, -38, 1.8), 48]
func _zirkus() -> void:
	s.hin(-104, 6, PI / 2); versteckt(); kam = func(_t: float, u: float) -> Array: return [boden(-88, 16, 2.8).lerp(boden(-95, 2, 5.5), q(u)), boden(-128, 6, 6), 58]
func _jubel() -> void:
	s.hin(-205, 28, PI / 2); versteckt(); kam = func(_t: float, u: float) -> Array: return [boden(-196, 44, 7).lerp(boden(-204, 14, 4), q(u)), boden(-240, 28, 8), 58]
func _tanz() -> void:
	s.hin(0, -40, 0.0); s.me.emote = 10; kam = func(_t: float, u: float) -> Array: var o: Vector3 = s._p3_abs(); return [o + Vector3(1.2 - u * 2, 1.0, 3.6), o + Vector3(0, 1.9 , 0), 58]
func _augen() -> void:
	s.hin(0, -20, PI); versteckt(); kam = func(_t: float, u: float) -> Array: var o: Vector3 = s.fest.riese.kopf.global_position; return [o + Vector3(7 - u * 5, -5 + u * 3, 34 - u * 13), o + Vector3(0, 2, 0), 45]
func _finale() -> void:
	s.hin(0, 30, PI); s.fest.grosse_show()
	je = func(dt: float) -> void:
		s.affe.visible = false; if randf() < dt * 6: s.fest.zuende(Vector3(randf_range(-75, 75), randf_range(62, 100), randf_range(-175, -120)))
	kam = func(_t: float, u: float) -> Array: return [boden(-34, 34, 24).lerp(boden(16, -8, 11), q(u)), boden(-4, -118, 34).lerp(boden(0, -118, 40), u), 60]
# --- Tempo
func _strasse() -> void:
	s.wetter.regen = 0.35; s.wetter.nass = 1.0; s.wetter.soll = 0.3; fahr("sport", Vector2(-2100, -950), 620, 24.0); je = folge
	kam = func(_t: float, u: float) -> Array: var c: Auto = s.auto; var o := Vector3(c.x, c.gy, c.z); return [ab(o, c.a, Vector3(2.2 - u * 4.2, 0.55 + u * 0.4, 6.2 - u * 1.4)), ab(o, c.a, Vector3(0, 0.8, 0)), 50, 0.06 - u * 0.12]
func _bike() -> void:
	weg = [Vector2(-130, -262), Vector2(-520, -262)]; var c_: Auto = s.neu("motorrad", -130, -262, -PI / 2); s._einsteigen(c_); g.v = 38.0; g.s = 0.0; je = folge; kam = func(_t: float, u: float) -> Array: var c: Auto = s.auto; var o := Vector3(c.x, c.gy, c.z); return [ab(o, c.a, Vector3(2.9, 0.6 + u * 0.4, 2.6 - u * 3.4)), ab(o, c.a, Vector3(-0.3, 0.95, 0.2)), 58, -0.05]
func _drift() -> void:
	s.einsatz.starte("drift"); s.rennen.selbst = true; kam = func(_t: float, u: float) -> Array: var c: Auto = s.auto; var o := Vector3(c.x, c.gy, c.z); var m: Vector2 = s.rennen.ortd(Rennen.DRIFT, Vector2(-32, 0)); var n := (boden(m.x, m.y) - o).normalized(); return [o + n * (5.4 - u) + Vector3(0, 0.7 + u * 0.5, 0) + Vector3(sin(c.a), 0, cos(c.a)) * (2.6 - u * 5), o + Vector3(0, 0.6, 0), 56, 0.06]
func _kart() -> void:
	s.einsatz.starte("halle"); s.rennen.selbst = true; kam = func(_t: float, _u: float) -> Array: var c: Auto = s.auto; var o := Vector3(c.x, c.gy, c.z); return [ab(o, c.a, Vector3(0.9, 1.0, 3.4)), ab(o, c.a, Vector3(-0.2, 0.6, -3)), 66]
func _jet() -> void:
	s.hin(-420, 200, PI * 0.72); var c: Auto = s.neu("jet", -330, 170, 2.05); s._einsteigen(c); c.y = 62; c.v = 60; c.fly = true; je = func(dt: float) -> void: c.x += sin(c.a) * 60 * dt - c.vx * dt; c.z += cos(c.a) * 60 * dt - c.vz * dt; c.y = 62 - maxf(t, 0) * 6
	kam = func(_t: float, u: float) -> Array: var o := c.global_position; return [ab(o, c.a, Vector3(7 - u * 12, 2.4 + u, -11 + u * 2)), ab(o, c.a, Vector3(0, 0, 9)), 62, 0.25 - u * 0.4]
func _monster() -> void:
	weg = [Vector2(-300, -118), Vector2(-120, -150)]; var a := atan2(180, -32); var c_: Auto = s.neu("monster", -300, -118, a); s._einsteigen(c_); g.v = 19.0; g.s = 0.0; je = folge; g.ruck = 0.12
	for j in 5: var p := auf_weg(24 + j * 7.0); s.neu(["kombi", "van", "sport", "kombi", "patrol"][j], p.x, p.y, a + PI / 2 + (j % 2) * 0.3)
	var M := auf_weg(34); kam = func(_t: float, u: float) -> Array: var c: Auto = s.auto; return [ab(boden(M.x, M.y), a, Vector3(7.5 - u, 1.0 + u * 0.6, 6 + u * 9)), Vector3(c.x, c.gy + 1.8, c.z), 56]
# --- Halle "Musik die mich antreibt"
func _tor() -> void:
	var T := Hallen.rahmen(10); var z: float = Hallen.L[10].tief; var o := T * Vector3(0, 0, z + 8); s.hin(o.x, o.z, 0); versteckt(); g.frei = 1
	kam = func(_t: float, u: float) -> Array: return [T * (Vector3(-13, 2.2, z + 26).lerp(Vector3(-2, 2.6, z + 3), q(u))), T * (Vector3(0, 4.6, 0).lerp(Vector3(0, 4.2, -z), q(u))), 62]
func _hangar() -> void:
	var T := Hallen.rahmen(10); var z: float = Hallen.L[10].tief; var o := T * Vector3(0, 0, 4); s.hin(o.x, o.z, 0); versteckt(); g.frei = 1; g.b0 = 44.0
	kam = func(_t: float, u: float) -> Array: return [T * (Vector3(7, 3.4, z - 4).lerp(Vector3(-3, 4.4, -z + 17), q(u))), T * Vector3(0, 3.4, -z + 4), 66]
func _theke() -> void:
	var T := Hallen.rahmen(10); var o := T * Vector3(-20, 0, 2); s.hin(o.x, o.z, 0); versteckt(); g.frei = 1
	kam = func(_t: float, u: float) -> Array: return [T * Vector3(-19 + u * 2, 2.6, 10), T * Vector3(-28, 2.4, -3), 60]
func _pult() -> void:
	var T := Hallen.rahmen(10); var z: float = Hallen.L[10].tief; var o := T * Vector3(0, 0, 0); s.hin(o.x, o.z, 0); versteckt(); g.frei = 1
	kam = func(_t: float, u: float) -> Array: return [T * Vector3(-6.5 + u * 3, 3.6, -z + 16 - u * 2), T * Vector3(0, 4.6, -z + 5), 55]
# --- Kampf
func _kampf() -> void:
	s.einsatz.starte("kaefig"); s.kaefig.stufe = 4; s.kaefig._paarung(); s.kaefig.t = 0.05; s.kaefig.K[0].kraft = 100.0; var folge_ := ["schlag", "schlag", "schlag", "tritt", "spezial"]; var j := [0, 0.0]
	je = func(dt: float) -> void:
		s.kaefig.phase = "kampf" if s.kaefig.t < 0 or t > 0 else s.kaefig.phase; j[1] -= dt
		if t > 0.1 and j[1] <= 0 and j[0] < 5: s.kaefig.K[0].x = maxf(s.kaefig.K[0].x, s.kaefig.K[1].x - 1.5); s.kaefig.K[1].block = false; s.kaefig.K[0].starr = 0.0; s.kaefig.taste(folge_[j[0]]); j[0] += 1; j[1] = 0.36
	kam = func(_t: float, u: float) -> Array: var o: Vector3 = s.kaefig.position; var m: float = (s.kaefig.K[0].x + s.kaefig.K[1].x) / 2; return [o + Vector3(m - 2.2 + u * 3.2, 1.0 + u * 0.4, 4.4), o + Vector3(m, 1.35, 0), 52]
func _gold() -> void:
	s.hin(-150, -60, -1.2); s.macht.kraft = 100.0; var los := [false]; je = func(_d: float) -> void: if t > 0 and not los[0]: los[0] = true; s.macht.taste(); s.macht.laedt = 1.36
	g.ruck = 0.05; kam = func(_t: float, u: float) -> Array: var o: Vector3 = s._p3_abs(); return [ab(o, -0.75 - u * 0.9, Vector3(0, 0.6 + u * 0.4, 3.9 if t < 1.36 else 5.0)), o + Vector3(0, 1.45, 0), 50]
func _strahl() -> void:
	s.hin(-190, -40, -1.2); s.macht.an = true; s.macht.t = 99; s.kampf.nimm("faust"); s.blick.y = 0.24; s.macht._fell(1.0); for j in 7: var p := ab(Vector3(-190, 0, -40), -1.2, Vector3((j - 3) * 1.5, 0, 9.5 + randf() * 3)); var e: Dictionary = s.kampf.neuer(p.x, p.z, "block", 60); e.st = 99.0
	je = func(_d: float) -> void: s.kampf.gedrueckt = t > -0.4; s.blick.x = -1.2 + sin(t * 2.2) * 0.2
	kam = func(_t: float, u: float) -> Array: var o: Vector3 = s._p3_abs(); return [ab(o, -1.2, Vector3(2.7 - u * 0.6, 0.9 + u * 0.3, 5.2 - u * 1.2)), ab(o, -1.2, Vector3(0.3, 1.35, 0.6)), 58]
func _koloss() -> void:
	var b: Dictionary = Welt.BOSSE.koloss if Welt.BOSSE.has("koloss") else Welt.BOSSE.values()[0]; s.hin(b.ort.x, b.ort.y - 17, 0); s.kampf.hat.sturm = true; s.kampf.nimm("sturm"); s.kampf.mag.sturm = 30
	je = func(_d: float) -> void: s.kampf.gedrueckt = t > 0.2; if s.welt.boss.size() and not s.welt.boss.wach: s.welt.boss.wach = true; s.welt.boss.t = 0.5
	kam = func(_t: float, u: float) -> Array: var o: Vector3 = s._p3_abs(); var z: Vector3 = Kampf._pos(s.welt.boss) if s.welt.boss.size() else o + Vector3(0, 0, 17); var a := atan2(z.x - o.x, z.z - o.z); s.blick.x = a; return [ab(o, a, Vector3(-2.2 + u, 0.8, -3.6)), z.lerp(o, 0.35) + Vector3(0, 3.4, 0), 60]
func _royale() -> void:
	s.einsatz.starte("royale"); s.hin(-150, -40, 0.4); s.me.y = 96.0; s.gleit = true; s.probe.gas = 1; kam = func(_t: float, u: float) -> Array: var o: Vector3 = s._p3_abs(); return [ab(o, 0.4, Vector3(3.0 - u * 5, 2.6 - u, 5.6)) if hk else ab(o, 0.4, Vector3(2.4 - u * 4, 3.4 - u, -6.4)), ab(o, 0.4, Vector3(0, 1.2, 0)) if hk else ab(o, 0.4, Vector3(0, -1.5, 8)), 66]
func _feuer() -> void:
	s.hin(-300, -96, PI / 2); s.kampf.hat.sturm = true; s.kampf.nimm("sturm"); for j in 8: var e: Dictionary = s.kampf.neuer(-300 + 9 + j * 1.9, -96 + (j % 3 - 1) * 3.4 + randf_range(-1, 1), "taktik", 40); e.wach = true; e.a = -PI / 2
	je = func(_d: float) -> void:
		s.kampf.mag.sturm = 30; s.kampf.gedrueckt = t > -0.1; var z: Array = s.kampf.gegner.filter(func(e: Dictionary) -> bool: return e.hp > 0); if z.size(): s.blick.x = lerp_angle(s.blick.x, atan2(z[0].x - s.me.x, z[0].z - s.me.z), 0.25); s.blick.y = 0.24
	kam = func(_t: float, u: float) -> Array: var o: Vector3 = s._p3_abs(); return [ab(o, PI / 2, Vector3(1.5 - u * 0.4, 1.5, -2.7 + u * 0.4)), ab(o, PI / 2, Vector3(-0.6, 1.2, 10)), 52]
func _keller() -> void:
	s.keller.hinab(); s.me.x = s.keller.thron.x; s.me.z = s.keller.thron.y - 3; s.blick.x = 0; s.kampf.hat.hammer = true; s.kampf.nimm("hammer"); g.frei = 1; s.kampf.raeume(); s.keller._erwache()
	kam = func(_t: float, u: float) -> Array: var o: Vector3 = s._p3_abs(); var z: Vector3 = s.keller.titan.o.position; return [o + Vector3(2.4 - u * 0.6, 0.7, -2.4), z.lerp(o, 0.25) + Vector3(0.6, 2.6, 0), 56]
# --- Vulkan
func _vulkan() -> void:
	s.hin(-2187, -1012, 0); s.vulkan.los(9999); s.vulkan.k = 0.8; versteckt(); kam = func(_t: float, u: float) -> Array: var h := Geo.ground(-2187, -1012); return [Vector3(-2050, h + 34, -640).lerp(Vector3(-2110, h + 74, -760), q(u)), Vector3(-2874, h + 620, -5513).lerp(Vector3(-2874, h + 900, -5513), u), 50]
func _magmor() -> void:
	s.hin(-520, -34, -PI / 2); s.vulkan.kampf_los(); s.vulkan.k = 1.0; s.vulkan.u = 0.12; versteckt(); g.ruck = 0.14; je = func(dt: float) -> void: s.affe.visible = false; if s.vulkan.phase == "auf": s.vulkan.u = minf(0.99, s.vulkan.u + dt * 0.13)
	kam = func(_t: float, u: float) -> Array: return [boden(-538, 6, 1.8).lerp(boden(-532, -14, 4.0), u), boden(-606, -34, 14).lerp(boden(-606, -34, 34), q(u)), 64]
func _mech() -> void:
	s.hin(-470, -60, -PI / 2); s.vulkan.kampf_los(); s.vulkan.k = 1.0; s.vulkan.u = 0.999; var c: Auto = s.neu("mech", -486, -38, -PI / 2); s._einsteigen(c); s.probe.gas = 1; s.blick = Vector2(-PI / 2, -0.12); s.vulkan.pause = 9.0
	je = func(_d: float) -> void: s.blick = Vector2(-PI / 2, -0.12); s.kampf.gedrueckt = t > 0.5; if t > 1.6 and s.vulkan.tat == "" and s.vulkan.phase == "geht": s.vulkan.tat = "faust"; s.vulkan.u = 0.1; s.vulkan.tz = 1.5
	kam = func(_t: float, u: float) -> Array: var o := Vector3(c.x, c.gy, c.z); return [ab(o, -PI / 2, Vector3(-7 + u * 3, 2.0 + u * 2, -12)), ab(o, -PI / 2, Vector3(4, 13, 30)), 62]
