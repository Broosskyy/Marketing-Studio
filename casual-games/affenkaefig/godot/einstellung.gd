class_name Einstellung extends RefCounted
# Was jeder fuer sich einstellt: Empfindlichkeit, Knoepfe, Tastenbelegung. Liegt in stand.cfg im Abschnitt "k"
const GRUND := {blick = 1.0, zielen = 0.6, maus = 1.0, umgekehrt = false, groesse = 1.0, deckung = 0.85, links = false, brumm = true, autofeuer = false, hilfe = true, weite = 1.0, rennen = true, tipps = false, schrift = true, aufl = 0.0, rate = 60.0, zeig = false} # aufl: Bildhoehe, 0 = von allein; rate: Bilder je Sekunde, 0 = offen
const TASTEN := {"vor": ["Vorwärts", KEY_W], "zurueck": ["Rückwärts", KEY_S], "links": ["Links", KEY_A], "rechts": ["Rechts", KEY_D], "sprung": ["Springen, Drift, Düsen", KEY_SPACE], "rennen": ["Rennen", KEY_SHIFT], "auto": ["Von allein laufen", KEY_X], "nutzen": ["Benutzen, Einsteigen", KEY_E], "aktion": ["Aktion, Hupe", KEY_F], "laden": ["Nachladen", KEY_R], "bauen": ["Bauen", KEY_Q], "gold": ["Goldmodus", KEY_G], "scan": ["Scan und Hack", KEY_V], "tasche": ["Tasche", KEY_I], "pilz": ["Sprungpilz", KEY_B], "karte": ["Karte", KEY_M], "rufen": ["Rufen (online)", KEY_T], "runter": ["Sinken (Hubschrauber)", KEY_C]}
const PFEIL := {"vor": KEY_UP, "zurueck": KEY_DOWN, "links": KEY_LEFT, "rechts": KEY_RIGHT}
const FEST: Array[Key] = [KEY_ESCAPE, KEY_TAB, KEY_F11, KEY_0, KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT]
var w := GRUND.duplicate(); var t := {}; var stand: ConfigFile
func _init(c: ConfigFile) -> void:
	stand = c; for k: String in TASTEN: t[k] = int(c.get_value("k", "taste_" + k, TASTEN[k][1]))
	for k: String in GRUND: var v = c.get_value("k", k, GRUND[k]); if typeof(v) == typeof(GRUND[k]): w[k] = v
func setze(k: String, v) -> void: w[k] = v; stand.set_value("k", k, v)
func belege(k: String, c: Key) -> bool: # doppelte Tasten tauschen die Plaetze
	if c in FEST: return false
	for a: String in t: if t[a] == c and a != k: t[a] = t[k]; stand.set_value("k", "taste_" + a, t[a])
	t[k] = c; stand.set_value("k", "taste_" + k, c); return true
func zurueck() -> void:
	for k: String in TASTEN: t[k] = TASTEN[k][1]; stand.set_value("k", "taste_" + k, t[k])
	for k: String in GRUND: if k != "tipps": setze(k, GRUND[k])
func an(k: String) -> bool: return Input.is_key_pressed(t[k]) or PFEIL.has(k) and Input.is_key_pressed(PFEIL[k])
func welche(c: Key) -> String: var k = t.find_key(int(c)); return k if k else ""
func name_(k: String) -> String: return {KEY_SPACE: "Leer", KEY_SHIFT: "Umschalt", KEY_CTRL: "Strg", KEY_ALT: "Alt", KEY_ENTER: "Enter", KEY_BACKSPACE: "Rück"}.get(t[k], OS.get_keycode_string(t[k]))
