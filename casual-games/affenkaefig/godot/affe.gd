class_name Affe extends Node3D
# Spielfigur mit Knochen; Posen werden berechnet, nicht abgespielt
const K := [["hips", -1, Vector3(0, 0.85, 0)], ["chest", 0, Vector3(0, 1.1, 0)], ["head", 1, Vector3(0, 1.76, 0)], ["armL", 1, Vector3(-0.43, 1.5, 0)], ["foreL", 3, Vector3(-0.8, 1.15, 0)], ["armR", 1, Vector3(0.43, 1.5, 0)], ["foreR", 5, Vector3(0.8, 1.15, 0)], ["legL", 0, Vector3(-0.21, 0.78, 0)], ["shinL", 7, Vector3(-0.27, 0.44, 0.05)], ["legR", 0, Vector3(0.21, 0.78, 0)], ["shinR", 9, Vector3(0.27, 0.44, 0.05)]]
enum { HIPS, CHEST, HEAD, ARML, FOREL, ARMR, FORER, LEGL, SHINL, LEGR, SHINR }
var sk := Skeleton3D.new()
var fell: MeshInstance3D; var koerper: MeshInstance3D; var haar: MeshInstance3D; static var fein := false # fein: auch Umstehende in voller Aufloesung
var AL := Vector3(-0.68, 0.73, 0).normalized()
var AR := Vector3(-0.68, -0.73, 0).normalized()
static var haeute := {}
# Menschen teilen Knochenfolge und Posen mit den Affen, haben aber eigene Gelenke (data/form/<name>.bin, gebaut mit tools/leute)
const MENSCH := {"lena": "Lena", "jonas": "Jonas", "aylin": "Aylin", "emre": "Emre", "zoe": "Zoe", "malik": "Malik", "mia": "Mia", "finn": "Finn", "nova": "Nova", "rave": "Raver", "ida": "Ida", "security": "Crew"}
var eng := 0.0; var art := "affe"; var G: Array[Vector3] = []; var HY := 0.85
# Oberteile der Menge: erst dunkle Farben (fuer hellen Aufdruck), dann helle; Nummer 0 ist die eigene Farbe
const HEMD := ["", "1b1c20", "7c1a1e", "27456a", "3b5439", "4a4d55", "5a2f5e", "8a4a22", "1f3a3c", "243028", "e8e4da", "c8a45a", "7fa3b5", "d8b8b4", "9aa58a", "b9bcc0", "c98f6a"]
static func hemd(f: String, n: int) -> int: # Farbe fuer Gestalt f aus einer Zufallszahl, passend zum Aufdruck
	if f == "affe": return 0
	var k: Dictionary = Form.lade(f).kopf; return 0 if k.hemd == "" or n % 4 == 0 else 1 + n / 4 % 9 if k.druck_hell else 10 + n / 4 % 7
func faerbe(n: int) -> void: if koerper and art != "affe": koerper.set_instance_shader_parameter("hemd", Color(Color(HEMD[n]), 1.0) if n > 0 else Color(0, 0, 0, 0))
static func melde_an() -> void: # als waehlbare Figuren eintragen
	for id: String in MENSCH: Bau.D.looks[id] = {"wear": {}, "info": {"id": id, "name": MENSCH[id], "cost": 0.0, "mensch": true}}
static func jemand(affen := 0.15) -> String: # gemischtes Volk
	return ["classic", "shades", "bucket", "tactic", "circus", "storm", "white", "cyber"].pick_random() if randf() < affen else MENSCH.keys().pick_random()
static func gelenke(a: String) -> Array[Vector3]:
	var L: Array[Vector3] = []
	if a == "affe":
		for b: Array in K: L.append(b[2])
	else:
		var j: Dictionary = Form.lade(a).kopf.gelenke; var v := func(k: String, s: float) -> Vector3: return Vector3(j[k][0] * s, j[k][1], j[k][2])
		L.assign([v.call("hips", 1), v.call("chest", 1), v.call("head", 1), v.call("arm", -1), v.call("fore", -1), v.call("arm", 1), v.call("fore", 1), v.call("leg", -1), v.call("shin", -1), v.call("leg", 1), v.call("shin", 1)])
	return L
func _init(id := "classic", held := false) -> void:
	var L: Dictionary = Bau.D.looks[id]; var i: Dictionary = L.info; add_child(sk); art = id if MENSCH.has(id) else "affe"; G = gelenke(art); HY = G[0].y
	for b: Array in K: var n := sk.add_bone(b[0]); if b[1] >= 0: sk.set_bone_parent(n, b[1]); 
	for n in K.size(): var p: Vector3 = G[n] - (G[K[n][1]] if K[n][1] >= 0 else Vector3.ZERO); sk.set_bone_rest(n, Transform3D(Basis(), p)); sk.set_bone_pose_position(n, p)
	if art != "affe": eng = -0.1 if Form.lade(art).kopf.get("frau", false) else 0.12
	if not i.get("block", false):
		if not haeute.has(art):
			haeute[art] = Skin.new()
			for n in K.size(): haeute[art].add_bind(n, Transform3D(Basis(), -G[n]))
		var F := Form.lade(art); id_ = id; var st := F.stufe(0 if held or fein and art != "affe" else 1); koerper = _netz(F.netz(st), "affe" if art == "affe" else "mensch", st)
		if F.haar(st): haar = _netz(F.haar(st), "haar", st); haar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if st == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if held and art == "affe": fell = _netz(F.pelz(9), "fell", 0); fell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for b: String in L.wear:
		var a := BoneAttachment3D.new(); a.bone_name = b; sk.add_child(a)
		if b != "head" and not i.get("block", false): continue
		var w := Node3D.new(); a.add_child(w); if not i.get("block", false): w.scale = Vector3(0.565, 0.565, 0.565); w.position = Vector3(0, -0.06, -0.005)
		for m: String in L.wear[b]: w.add_child(Bau.netz(_ohne_augen(L.wear[b][m]) if b == "head" and not i.get("block", false) else L.wear[b][m], m))
	if held and i.get("aura", false): var l := OmniLight3D.new(); l.light_color = Color(1, 0.7, 0.1); l.light_energy = 2; l.omni_range = 5; l.position.y = 1.4; add_child(l)
var id_ := ""; static var stoffe := {}
func _netz(m: Mesh, s: String, stufe: int) -> MeshInstance3D:
	var k := s + id_ + str(stufe)
	if not stoffe.has(k):
		var q := ShaderMaterial.new(); var F := Form.lade(art); q.shader = load("res://shaders/%s.gdshader" % s); stoffe[k] = q
		if s == "haar": q.set_shader_parameter("haar", Form.lade("haar").bild("haar")); q.set_shader_parameter("ton", Color(F.kopf.haar))
		else: q.set_shader_parameter("farbe", F.bild("n%d%s" % [stufe, id_])); q.set_shader_parameter("relief", F.bild("n%drel" % stufe)); q.set_shader_parameter("grund", Color(F.kopf.get("hemd", "") if F.kopf.get("hemd", "") else "808080"))
	var o := MeshInstance3D.new(); o.mesh = m; o.skin = haeute[art]; o.material_override = stoffe[k]; sk.add_child(o); o.skeleton = NodePath(".."); o.custom_aabb = AABB(Vector3(-2, -1, -2), Vector3(4, 5, 4)); return o
func r(n: int, x := 0.0, y := 0.0, z := 0.0) -> void: sk.set_bone_pose_rotation(n, Quaternion(Basis.from_euler(Vector3(x, y, z), EULER_ORDER_XYZ)))
func elbow(l: float, q: float) -> void: sk.set_bone_pose_rotation(FOREL, Quaternion(AL, l)); sk.set_bone_pose_rotation(FORER, Quaternion(AR, q))
func arms(a: float, b: float, c: float, d: float) -> void:
	if art != "affe": b += eng * smoothstep(0.1, 0.5, b); d += eng * smoothstep(0.1, 0.5, d) # Menschen halten die Arme naeher am Koerper
	r(ARML, a, 0, b); r(ARMR, c, 0, -d)
func legs(a: float, b: float, c: float, d: float) -> void: r(LEGL, a); r(LEGR, b); r(SHINL, c); r(SHINR, d)
func hip(x: float) -> void: sk.set_bone_pose_position(HIPS, Vector3(x, HY, 0))
func reset(bx := 0.0, y := 0.0) -> void: r(HIPS); r(CHEST); r(HEAD); hip(0); sk.rotation = Vector3(bx, 0, 0); sk.position.y = y
func run(p: float, a := 1.0) -> void:
	reset(0.2 * a, absf(cos(p) * a) * 0.14); var s := sin(p) * a; var c := cos(p) * a; arms(s * 1.05, 0.62 - 0.1 * a, -s * 1.05, 0.62 - 0.1 * a); elbow(0.25 + a * (0.8 - s * 0.35), 0.25 + a * (0.8 + s * 0.35)); legs(-s * 0.95 - 0.12 * a, s * 0.95 - 0.12 * a, a * (0.65 + 0.65 * maxf(0, -c)), a * (0.65 + 0.65 * maxf(0, c))); r(CHEST, 0, s * 0.28); r(HIPS, 0, -s * 0.22); r(HEAD, -0.14 * a, -s * 0.2)
func dance(b: float, st := 0) -> void:
	reset(); var k := absf(sin(b * PI)); var s := sin(b * PI); var h := 1 - k
	match posmod(st, TAENZE):
		0: arms(0, -1.9 - k * 0.3, 0, -1.9 - k * 0.3); elbow(0.5 - k * 0.4, 0.5 - k * 0.4); sk.position.y = k * 0.2; legs(-0.25 * h, -0.25 * h, 0.5 * h, 0.5 * h); r(HEAD, k * 0.25 - 0.1); r(CHEST, 0, 0, s * 0.1)
		1: var q := floori(b) % 2 != 0; arms(-1.2 if q else 0.4, 0.4, 0.4 if q else -1.2, 0.4); elbow(1.7, 1.7); hip(s * 0.16); r(HIPS, 0, s * 0.5); r(CHEST, 0, -s * 0.8); sk.position.y = k * 0.08; legs(-0.3 + s * 0.3, -0.3 - s * 0.3, 0.6, 0.6); r(HEAD, 0, s * 0.4)
		2: arms(-0.6 + k * 0.3, 0.1, -0.6 + k * 0.3, 0.1); elbow(2 + s * 0.5, 2 - s * 0.5); sk.position.y = -0.05; legs(-0.6, -0.6, 1.1, 1.1); r(CHEST, 0.3 - k * 0.25); r(HEAD, -0.2)
		3: var w := b * PI / 2; sk.rotation.y = w * 2 if floori(b / 4) % 2 else -w * 2; arms(0, -0.8 + sin(w * 2) * 0.5, 0, -0.8 - sin(w * 2) * 0.5); elbow(0.2, 0.2); legs(-0.5 * k, 0, 0.9 * k, 0); sk.position.y = k * 0.15; r(HEAD, 0, 0, s * 0.2)
		4: _hand(-2.55 + 0.45 * k, 0.45, 0.25 + 0.5 * h, -0.5 + s * 0.3, 0.55, 1.0); sk.position.y = k * 0.1; legs(-0.2 * h, -0.2 * h, 0.4 * h, 0.4 * h); r(CHEST, 0.08, s * 0.18); r(HEAD, -0.15 + 0.25 * h) # Faust in die Luft
		5: var c := cos(b * PI); sk.position.y = absf(c) * 0.12 - 0.04; legs(-0.75 * maxf(0, s) + 0.35 * maxf(0, -s), -0.75 * maxf(0, -s) + 0.35 * maxf(0, s), 0.4 + 0.8 * maxf(0, s), 0.4 + 0.8 * maxf(0, -s)); arms(-0.5 + s * 0.8, 0.5, -0.5 - s * 0.8, 0.5); elbow(1.3, 1.3); r(CHEST, 0.12, -s * 0.3); r(HEAD, -0.1) # Shuffle
		6: _hand(-0.75 + 0.1 * k, 0.42, 1.25, -0.15 + s * 0.12, 0.6, 0.35); hip(s * 0.05); sk.position.y = -0.05 * h; legs(-0.18 * h, -0.18 * h, 0.36 * h, 0.36 * h); r(HEAD, 0.28 * h, s * 0.12); r(CHEST, 0.05 * h, s * 0.08) # Becher in der Hand, Kopf nickt
		7: var kl := pow(1 - fposmod(b, 1), 2.0); arms(-1.75, 0.75 - 0.35 * (1 - kl), -1.75, 0.75 - 0.35 * (1 - kl)); elbow(0.75, 0.75); sk.position.y = k * 0.05; r(HEAD, -0.12); legs(-0.15 * h, -0.15 * h, 0.3 * h, 0.3 * h) # Klatschen
		8: var w := sin(b * PI / 2); arms(-2.85, 0.55 + w * 0.42, -2.85, 0.55 - w * 0.42); elbow(0.15, 0.15); hip(w * 0.1); r(HIPS, 0, 0, w * 0.06); r(CHEST, -0.08, 0, -w * 0.12); r(HEAD, -0.2, 0, -w * 0.1) # Arme winken
		9: arms(-0.5, 0.35, -0.5, 0.35); elbow(1.5, 1.5); r(CHEST, 0.28 + 0.22 * h); r(HEAD, 0.55 * h - 0.3); legs(-0.4, 0.2, 0.55 + 0.2 * h, 0.35); sk.position.y = -0.07 - 0.05 * h # Kopf schuetteln
		10: var l := absf(sin(b * PI)); arms(-2.7 + 0.2 * h, 0.35, -2.7 + 0.2 * h, 0.35); elbow(0.35 * h, 0.35 * h); sk.position.y = l * 0.42; legs(-0.45 * (1 - l) - 0.15 * l, -0.45 * (1 - l) + 0.15 * l, 0.9 * (1 - l) + 0.3 * l, 0.9 * (1 - l) + 0.4 * l); r(HEAD, -0.2) # Springen
		11: var w := sin(b * PI / 2); hip(w * 0.17); sk.rotation.z = -w * 0.05; arms(-0.35 - w * 0.5, 0.45, -0.35 + w * 0.5, 0.45); elbow(0.8 + 0.3 * k, 0.8 + 0.3 * k); legs(-0.25 - 0.25 * maxf(0, w), -0.25 - 0.25 * maxf(0, -w), 0.5 + 0.35 * maxf(0, w), 0.5 + 0.35 * maxf(0, -w)); r(CHEST, 0.05, w * 0.25); r(HEAD, 0.12 * h, -w * 0.2) # Zweierschritt
		12: _hand(-1.95 + 0.04 * s, 0.5, 0.7, -0.2, 0.6, 0.3); hip(s * 0.03); r(CHEST, -0.06, 0.15); r(HEAD, -0.2, -0.1) # Handy hoch
		13: var w := sin(b * PI / 4); hip(w * 0.06); arms(-0.75, 0.75, -0.6, 0.75); elbow(1.5, 1.4); r(CHEST, 0, w * 0.1); r(HEAD, 0.03, w * 0.35); legs(-0.05 + 0.1 * w, 0.05 + 0.1 * w, 0.05, 0.05) # Plaudern, Arme verschraenkt
const TAENZE := 14; const POSEN := 36
const DAUER := [4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 1.62, 2.7, 6.0, 9.0, 7.0, 5.0, 4.5, 1.8, 1.2, 6.0, 5.0, 7.0, 6.0, 2.4, 1.1, 1.3, 2.2, 1.6, 4.0, 6.0, 7.0, 5.0] # Sekunden je Ablauf, beim Gehen und Joggen Meter
func tu(n: int, f: float) -> void: # Alltag der Einwohner: Taetigkeit 14 bis 35 (Namen in einwohner.gd), f laeuft von 0 bis 1 im Kreis
	reset(); var w := f * TAU; var c := sin(w); var k := cos(w); arms(0.04 * c, 0.6, -0.04 * c, 0.6); elbow(0.25, 0.25); var an := smoothstep(0.08, 0.2, f) * smoothstep(0.92, 0.8, f) # an: hin und wieder zurueck
	match n:
		14: sk.position.y = absf(k) * 0.035 - 0.02; r(HIPS, 0, -c * 0.1); r(CHEST, 0.03, c * 0.16); r(HEAD, 0, -c * 0.07); arms(c * 0.42, 0.6, -c * 0.42, 0.6); elbow(0.3 - c * 0.14, 0.3 + c * 0.14); legs(-c * 0.44 - 0.04, c * 0.44 - 0.04, 0.12 + 0.75 * maxf(0, -k) * (0.55 + 0.45 * absf(k)), 0.12 + 0.75 * maxf(0, k) * (0.55 + 0.45 * absf(k)))
		15: run(w, 0.72)
		16: hip(c * 0.045); r(HIPS, 0, 0, c * 0.03); r(CHEST, 0, 0.04 * k, -c * 0.04); r(HEAD, 0.03, c * 0.12); legs(0, 0, 0.05 + 0.08 * maxf(0, c), 0.05 + 0.08 * maxf(0, -c))
		17: r(HEAD, -0.05 + 0.05 * k, c * 0.75); r(CHEST, 0, c * 0.25); hip(c * 0.03); arms(0.25, 0.75, 0.25, 0.75); elbow(1.2, 1.2) # Haende in die Hueften, umsehen
		18: _hand(-1.15, 0.35, 2.35, -0.1 + 0.15 * c, 0.6, 0.5 + 0.35 * maxf(0, sin(w * 3))); r(HEAD, 0.04, -0.12 + c * 0.25, -0.14); r(CHEST, 0, c * 0.2); hip(c * 0.06) # telefonieren
		19: arms(-0.62, 0.62, -0.62, 0.62); elbow(1.55 + 0.05 * sin(w * 6), 1.55 - 0.05 * sin(w * 7)); r(HEAD, 0.5, c * 0.05); r(CHEST, 0.1); hip(c * 0.02) # aufs Handy schauen
		20: arms(-0.55 - 0.35 * sin(w * 2), 0.5 - 0.2 * sin(w * 3), -0.55 + 0.4 * sin(w * 2 + 1), 0.5 - 0.25 * sin(w * 3 + 2)); elbow(1.2 + 0.3 * sin(w * 3), 1.2 - 0.35 * sin(w * 2)); r(HEAD, 0.05 * sin(w * 4), 0.15 * c); r(CHEST, 0.04, 0.12 * sin(w * 2)); hip(c * 0.03) # mit den Haenden reden
		21: var z := 0.5 + 0.5 * c; r(CHEST, -0.1 + 0.22 * z, 0, 0.03 * sin(w * 4)); r(HEAD, -0.28 + 0.3 * z); arms(-0.35, 0.45, -0.35, 0.45); elbow(1.5, 1.5); legs(-0.1 * z, -0.1 * z, 0.2 * z, 0.2 * z); sk.position.y = 0.012 * sin(w * 4) # lachen
		22: arms(0.05, 0.6, -2.75, 0.35 + 0.35 * sin(w * 2)); elbow(0.25, 0.35 + 0.35 * sin(w * 2)); r(HEAD, -0.1, 0, 0.08); r(CHEST, 0, 0, 0.05) # winken
		23: _hand(lerpf(-0.6, -1.35, an), lerpf(0.45, 0.2, an), lerpf(1.2, 2.05, an), 0.05, 0.6, 0.3); r(HEAD, -0.28 * an); hip(c * 0.03) # trinken
		24: _hand(-1.45 * an, lerpf(0.6, 0.15, an), lerpf(0.25, 0.08, an), 0.05, 0.6, 0.3); r(CHEST, 0, 0.3 * an); r(HEAD, -0.05, 0.2 * an) # zeigen
		25: sk.position.y = -0.5 * an; legs(-1.75 * an, -0.35 * an, 1.9 * an, 1.95 * an); r(CHEST, 0.75 * an); r(HEAD, 0.35 * an); arms(-0.9 * an, 0.62, -0.9 * an, 0.62); elbow(0.25 + 0.15 * sin(w * 8) * an, 0.25 - 0.15 * sin(w * 8) * an) # Schuh binden
		26:
			if f < 0.5: arms(0, -1.7, 0, 0.5); elbow(0.5, 0.9); r(CHEST, 0, 0, -0.32 * absf(sin(w))); r(HIPS, 0, 0, 0.05)
			else: arms(0, 0.5, 0, -1.7); elbow(0.9, 0.5); r(CHEST, 0, 0, 0.32 * absf(sin(w))); r(HIPS, 0, 0, -0.05) # dehnen
		27: var z := 0.5 - 0.5 * k; sk.position.y = -0.36 * z; legs(-1.35 * z, -1.35 * z, 1.75 * z, 1.75 * z); arms(-1.5 * z, 0.5, -1.5 * z, 0.5); elbow(0.1, 0.1); r(CHEST, 0.3 * z); r(HEAD, -0.15 * z) # Kniebeugen
		28: var z := 0.5 - 0.5 * k; sk.position.y = absf(c) * 0.16; arms(0, lerpf(0.62, -2.0, z), 0, lerpf(0.62, -2.0, z)); elbow(0.15, 0.15); r(LEGL, 0, 0, -0.38 * z); r(LEGR, 0, 0, 0.38 * z) # Hampelmann
		29: var a := maxf(0, c); var b := maxf(0, -c); arms(-1.0 - 0.5 * a, 0.35, -1.0 - 0.5 * b, 0.35); elbow(2.1 * (1 - a * 0.95), 2.1 * (1 - b * 0.95)); r(CHEST, 0.12, c * 0.4); sk.position.y = absf(sin(w * 2)) * 0.05 - 0.05; legs(-0.35, 0.15, 0.4, 0.35); r(HEAD, 0.05, -c * 0.25) # boxen
		30: arms(-0.75 + 0.2 * c, 0.15 + 0.3 * c, -0.55 + 0.2 * c, 0.55 - 0.35 * c); elbow(0.9, 0.55); r(CHEST, 0.3, c * 0.45); r(HEAD, 0.3, -c * 0.15); legs(-0.2, 0.1, 0.25, 0.1); hip(c * 0.05) # kehren
		31: arms(-0.65, 0.15, -0.35, 0.5); elbow(1.5, 1.45 + 0.4 * sin(w * 2)); r(CHEST, 0.18 + 0.12 * k, 0.25); r(HEAD, 0.25 * k, 0.1); legs(-0.35, 0.15, 0.55 + 0.15 * k, 0.3); sk.position.y = -0.06 + 0.02 * k # Luftgitarre
		32: r(CHEST, 0.75 * an); r(HIPS, 0.12 * an); r(HEAD, 0.25 * an); arms(-0.1, 0.6 - 0.2 * an, -0.7 * an, 0.6 - 0.35 * an); elbow(0.3, 0.25 + 1.6 * an) # verbeugen
		33: _hand(0.05, 0.6, 0.3, -0.85 * an, 0.6 - 0.35 * an, 0.25 + 1.5 * an); r(HEAD, 0.42 * an, -0.25 * an); hip(c * 0.04) # auf die Uhr sehen
		34: reset(-0.08, 0.13 - HY); arms(0.45, 0.5, -0.35 + 0.25 * maxf(0, c), 0.5); elbow(0.12, 0.9); legs(-1.5, -1.05 + 0.03 * c, 0.15, 1.1); r(HEAD, 0.08, c * 0.35) # auf dem Boden sitzen
		35: sk.rotation = Vector3(PI * an, 0, 0); sk.position.y = 2.28 * an * (0.8 + 0.2 * an); sk.position.z = -0.9 * sin(an * PI) * 0.4; arms(0, lerpf(0.6, -2.3, smoothstep(0.0, 0.5, an)), 0, lerpf(0.6, -2.3, smoothstep(0.0, 0.5, an))); elbow(0.05, 0.05); legs(0.25 * an * c, -0.25 * an * c, 0.3 * an, 0.3 * an) # Handstand
const NAMEN := ["Hände hoch", "Käfig-Twist", "Pumpen", "Kreisel", "Faust", "Shuffle", "Nicken", "Klatschen", "Winken", "Headbang", "Springen", "Zweierschritt"]
func _hand(ax: float, az: float, el: float, bx: float, bz: float, bl: float) -> void: arms(bx, bz, ax, az); elbow(bl, el) # rechte Hand oben, linke locker
func kart(st: float) -> void: reset(-0.12, 0.4 - HY); arms(-1.05 - st * 0.22, 0.82, -1.05 + st * 0.22, 0.82); elbow(0.45, 0.45); legs(-1.42, -1.42, 0.3, 0.3)
func sit() -> void: reset(0, 0.4 - HY); arms(-1, 0.55, -1, 0.55); elbow(0.4, 0.4); legs(-1.45, -1.45, 1.2, 1.2)
func aim(p: float, a: float) -> void: run(p, a); r(ARMR, -1.5, 0, -0.62); sk.set_bone_pose_rotation(FORER, Quaternion(AR, 0.05)); r(ARML, -1.25, 0.5, 0.62); sk.set_bone_pose_rotation(FOREL, Quaternion(AL, 0.6)); sk.rotation.x = 0.05
func air() -> void: reset(0.12); arms(-0.3, -1.2, -0.3, -1.6); elbow(0.5, 0.5); legs(-1.25, -0.5, 1.4, 0.9); r(HEAD, -0.15)

static var _rein := {}
static func _ohne_augen(m: Mesh) -> Mesh: # alte Kugelaugen stecken noch in der Kopfbedeckung
	if _rein.has(m): return _rein[m]
	var neu := ArrayMesh.new()
	for f in m.get_surface_count():
		var a := m.surface_get_arrays(f); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var J := PackedInt32Array(); if I.is_empty(): I = PackedInt32Array(range(V.size()))
		for i in range(0, I.size(), 3):
			var weg := true
			for j in 3: var p := V[I[i + j]]; if Vector3(absf(p.x) - 0.133, p.y - 2.136 + 1.76 * float(V[0].y < 1.5), p.z - 0.33).length() > 0.115: weg = false
			if not weg: for j in 3: J.append(I[i + j])
		if J.is_empty(): continue
		a[Mesh.ARRAY_INDEX] = J; neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, m.surface_get_format(f) & (Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM_BASE | 0xFFF << Mesh.ARRAY_FORMAT_CUSTOM_BASE))
	_rein[m] = neu; return neu

# Alle Taenze als Knochenmatrizen in einer Textur: Spalten 64 Bilder (4 Schlaege) x 3 Zeilen je Matrix, Zeilen Tanz x 11 Knochen
static var taenze := {}
static func tanz_bild(form: String) -> ImageTexture:
	if taenze.has(form): return taenze[form]
	var A := Affe.new("classic" if form == "affe" else form); var D := PackedFloat32Array(); D.resize(64 * 3 * 4 * POSEN * 11); var T: Array[Transform3D] = []; T.resize(11); var N := K.size()
	for t in POSEN:
		for f in 64:
			if t < TAENZE: A.dance(f / 16.0 + 0.0001, t)
			else: A.tu(t, f / 64.0)
			var W := Transform3D(Basis.from_euler(A.sk.rotation), A.sk.position)
			for n in N:
				var e: int = K[n][1]; T[n] = (T[e] if e >= 0 else W) * Transform3D(Basis(A.sk.get_bone_pose_rotation(n)), A.sk.get_bone_pose_position(n)); var M := T[n] * Transform3D(Basis(), -A.G[n]); var o := ((t * 11 + n) * 192 + f * 3) * 4
				for z in 3: D[o + z * 4] = M.basis.x[z]; D[o + z * 4 + 1] = M.basis.y[z]; D[o + z * 4 + 2] = M.basis.z[z]; D[o + z * 4 + 3] = M.origin[z]
	A.free(); taenze[form] = ImageTexture.create_from_image(Image.create_from_data(192, POSEN * 11, false, Image.FORMAT_RGBAF, D.to_byte_array())); return taenze[form]
