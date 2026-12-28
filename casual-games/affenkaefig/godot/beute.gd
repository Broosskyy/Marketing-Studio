class_name Beute extends Node3D
# Beute mit Seltenheit, vier Plaetze zum Anlegen, Talentpunkte je Level, Erze und Werkbank
const GRAD := [["einfach", "b8b8bc", 1.0], ["gut", "4ad05a", 1.6], ["selten", "3f8cff", 2.4], ["episch", "b05aff", 3.5], ["legendär", "ff9020", 5.0]]
const PLATZ := {"kette": "Kette", "handschuh": "Handschuhe", "schuhe": "Schuhe", "brille": "Brille"}
const FORM := {"kette": ["Goldkette", "Basskette", "Lavakette", "Backstage-Pass", "Medaillon"], "handschuh": ["Kletterhandschuhe", "Boxhandschuhe", "Steinfäuste", "DJ-Handschuhe"], "schuhe": ["Turnschuhe", "Rave-Stiefel", "Lavatreter", "Rollschuhe"], "brille": ["Sonnenbrille", "Schweißerbrille", "Neonbrille", "Fliegerbrille"]}
const VON := ["des Silberrückens", "aus dem Lavakeller", "der ersten Reihe", "vom Laacher See", "der Bassgötter", "des Käfigs", "der Nachtschicht", "aus Basalt"]
const WERTE := {"kraft": ["%d %% Schaden", 3.0], "leben": ["%d Leben", 6.0], "tempo": ["%d %% Tempo", 1.6], "schutz": ["%d %% Schutz", 2.6], "krit": ["%d %% Volltreffer", 2.4]}
const NEIGT := {"kette": ["kraft", "leben", "krit"], "handschuh": ["kraft", "krit", "schutz"], "schuhe": ["tempo", "tempo", "leben"], "brille": ["krit", "schutz", "kraft"]}
const TALENTE := {"kraft": ["Muskeln", "+4 % Schaden"], "leben": ["Dickes Fell", "+8 Leben"], "gold": ["Goldrausch", "+10 % Goldmodus"], "akku": ["Bastler", "Scanner lädt schneller"]}
const SCHMIEDE := {"blaster": 1, "sturm": 1, "pumpe": 1, "fern": 2, "werfer": 2, "klinge": 1, "hammer": 1, "kraft": 2}
var s: Node; var an := {}; var tasche: Array = []; var talent := {"kraft": 0, "leben": 0, "gold": 0, "akku": 0}; var erz := {"eisen": 0, "kristall": 0, "gold": 0}; var stufe := {}; var bonus := 0; var liegt: Array[Dictionary] = []; var pilze := 0
func _init(spiel: Node) -> void:
	s = spiel; var d: Dictionary = s.stand.get_value("s", "beute", {}); an = d.get("an", {}); tasche = d.get("tasche", []); stufe = d.get("stufe", {}); bonus = d.get("bonus", 0); pilze = d.get("pilze", 0); talent.merge(d.get("talent", {}), true); erz.merge(d.get("erz", {}), true)
func merke() -> void: s.stand.set_value("s", "beute", {an = an, tasche = tasche, talent = talent, erz = erz, stufe = stufe, bonus = bonus, pilze = pilze})
func fair() -> bool: return s.einsatz != null and s.einsatz.an == "online" # gegen echte Leute zaehlt keine Ausruestung
func wert(k: String) -> float:
	if fair(): return 0.0
	var n := 0.0; for p: String in an: n += an[p].w.get(k, 0)
	return n + (talent.kraft * 4.0 if k == "kraft" else talent.leben * 8.0 if k == "leben" else 0.0)
func waffe(w: String) -> float: return 1.0 if fair() else 1.0 + 0.15 * stufe.get(w, 0)
func frei() -> int: return maxi(0, s.stufe_xp() - 1 + bonus - talent.kraft - talent.leben - talent.gold - talent.akku)
func lerne(k: String) -> bool:
	if frei() <= 0 or talent[k] >= 5: return false
	talent[k] += 1; s.ton.fx("super"); s.sichern(); return true
static func mach(grad: int, platz := "") -> Dictionary: # ein neues Stueck wuerfeln
	var p: String = platz if platz else PLATZ.keys().pick_random(); var w := {}; var N: Array = NEIGT[p].duplicate(); N.shuffle(); var m: float = GRAD[grad][2]
	for i in mini(1 + grad / 2, N.size()): var k: String = N[i]; w[k] = int(maxf(1, w.get(k, 0) + round(WERTE[k][1] * m * randf_range(0.8, 1.2) * (1.0 if i == 0 else 0.6))))
	return {p = p, g = grad, n = FORM[p].pick_random() + (" " + VON.pick_random() if grad > 0 else ""), w = w}
static func punkte(i: Dictionary) -> float:
	var n := 0.0; for k: String in i.w: n += i.w[k] / WERTE[k][1]
	return n
static func text(i: Dictionary) -> String:
	var l := []; for k: String in i.w: l.append("+" + WERTE[k][0] % i.w[k])
	return ", ".join(l)
static func wuerfle(glueck: float) -> int: var r := randf() / maxf(0.2, glueck); return 4 if r < 0.012 else 3 if r < 0.06 else 2 if r < 0.2 else 1 if r < 0.55 else 0
func tropfen(p: Vector3, chance: float, glueck := 1.0, mind := 0) -> void: # nach einem Sieg etwas fallen lassen
	if s.einsatz.an in ["royale", "online"] or randf() > chance: return
	lege(p, mach(maxi(mind, wuerfle(glueck))))
func lege(p: Vector3, i: Dictionary) -> void:
	var c := Color(GRAD[i.g][1]); var o := Node3D.new(); var b := BoxMesh.new(); b.size = Vector3.ONE * 0.46; var m := MeshInstance3D.new(); m.mesh = b; var t := StandardMaterial3D.new(); t.albedo_color = c; t.metallic = 0.5; t.roughness = 0.25; t.emission_enabled = true; t.emission = c; t.emission_energy_multiplier = 0.9; m.material_override = t; m.position.y = 0.75; o.add_child(m)
	var l := Bau.effekt(Bau.rohr(0.16, 0.16, 7.0 + i.g * 3.0, 12), "saeule", c); (l.mesh as ArrayMesh).custom_aabb = AABB(Vector3(-1, 0, -1), Vector3(2, 24, 2)); l.set_instance_shader_parameter("k", 0.9 + i.g * 0.3); o.add_child(l); var w := randf() * TAU; var x := p.x + sin(w) * 0.8; var z := p.z + cos(w) * 0.8; o.position = Vector3(x, Geo.ground(x, z), z); add_child(o); liegt.append({o = o, m = m, i = i, t = 0.0}); s.ton.fx("coin", -4, 0.7)
	if liegt.size() > 14: liegt[0].o.queue_free(); liegt.pop_front()
func nimm(i: Dictionary) -> void:
	var c: Color = Color(GRAD[i.g][1]); var alt: Dictionary = an.get(i.p, {}); s.ton.fx("fund", 0 if i.g >= 3 else -6)
	if alt.is_empty() or punkte(i) > punkte(alt):
		an[i.p] = i; if alt.size(): _tasche(alt)
		s.ui.fund(i.n, "%s · %s · angelegt" % [GRAD[i.g][0], text(i)], c)
	else: _tasche(i); s.ui.fund(i.n, "%s · %s · in der Tasche" % [GRAD[i.g][0], text(i)], c)
	s.kampf.leben = minf(s.kampf.leben, s.kampf.voll()); s.sichern()
func _tasche(i: Dictionary) -> void:
	tasche.append(i); if tasche.size() > 20: tasche.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return punkte(a) > punkte(b)); zerlege(tasche[-1])
func lege_an(i: Dictionary) -> void:
	if not tasche.has(i): return
	tasche.erase(i); if an.has(i.p): tasche.append(an[i.p])
	an[i.p] = i; s.kampf.leben = minf(s.kampf.leben, s.kampf.voll()); s.ton.fx("tick"); s.sichern()
func zerlege(i: Dictionary) -> void: tasche.erase(i); erz.eisen += 1 + i.g; if i.g >= 2: erz.kristall += i.g - 1; if i.g == 4: erz.gold += 1
func preis(w: String) -> Dictionary: var n: int = stufe.get(w, 0) + 1; return {eisen = n * 3, kristall = n * SCHMIEDE[w], gold = maxi(0, n - 3)}
func kann(p: Dictionary) -> bool:
	for k: String in p: if erz[k] < p[k]: return false
	return true
func zahle(p: Dictionary) -> bool:
	if not kann(p): return false
	for k: String in p: erz[k] -= p[k]
	return true
func schmiede(w: String) -> bool:
	if stufe.get(w, 0) >= 5 or not s.kampf.hat.has(w) or not zahle(preis(w)): return false
	stufe[w] = stufe.get(w, 0) + 1; s.ton.fx("build"); s.ton.fx("super", -5); s.sichern(); return true
func brau() -> bool: # Lavatrank
	if not zahle({eisen = 2, kristall = 1}): return false
	s.kampf.leben = s.kampf.voll(); s.kampf.schild = 100; s.laden.schub = 30; s.ton.fx("dose"); s.sichern(); return true
func pilz() -> bool:
	if not zahle({eisen = 1, kristall = 2}): return false
	pilze += 1; s.ton.fx("build"); s.sichern(); return true
func tick(dt: float) -> void:
	visible = Geo.tief == null or liegt.size() > 0; var P: Vector3 = s._p3_abs()
	for l in liegt.duplicate():
		l.t += dt; l.m.rotation.y += dt * 2.2; l.m.position.y = 0.75 + sin(l.t * 2.4) * 0.12; var d: Vector3 = P - l.o.position
		if l.t > 0.5 and not s.auto and Vector2(d.x, d.z).length() < 1.7 and absf(d.y) < 2.5: liegt.erase(l); l.o.queue_free(); nimm(l.i)
		elif l.t > 180: liegt.erase(l); l.o.queue_free()
