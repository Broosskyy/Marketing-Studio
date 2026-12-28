class_name Ton extends Node
# Musik im Takt (132 Schlaege), Geraeusche, Motor. Alles eigens erzeugt.
const BPM := 132.0
const LAUT := {"coin": 8.0, "jump": 10.0, "beat": 10.0, "tick": 8.0, "horn": 8.0, "hurt": 4.0, "smash": 3.0}
var fern := AudioStreamPlayer.new(); var fest := AudioStreamPlayer.new(); var motor := AudioStreamPlayer.new(); var kart := AudioStreamPlayer.new(); var reifen := AudioStreamPlayer.new(); var regen := AudioStreamPlayer.new(); var pool: Array[AudioStreamPlayer] = []; var i := 0; var b := 0.0; var an := true
func _ready() -> void:
	for q: Array in [[fern, "res://ton/fern.ogg"], [fest, "res://ton/fest.ogg"], [motor, "res://ton/motor.wav"], [kart, "res://ton/kart.wav"], [reifen, "res://ton/quietsch.wav"], [regen, "res://ton/regen.wav"]]:
		var s: AudioStream = load(q[1]); if s is AudioStreamOggVorbis: s.loop = true
		elif s is AudioStreamWAV: s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_begin = 0; s.loop_end = int(s.get_length() * s.mix_rate)
		q[0].stream = s; q[0].volume_db = -60; add_child(q[0])
	for n in 12: var p := AudioStreamPlayer.new(); add_child(p); pool.append(p)
func los() -> void: if not fern.playing: b = 0; fern.play(); fest.play(); motor.play(); kart.play(); reifen.play(); regen.play()
func schlag(dt: float) -> float: b += dt * BPM / 60; return b
func stumm(v: bool) -> void: an = not v; AudioServer.set_bus_mute(0, v)
const NAH := {"rakete": 420.0, "boeller": 700.0, "jubel": 160.0}
func fern_fx(n: String, weg: float, db := 0.0) -> void: # Klang aus der Entfernung, mit Schallverzug
	var r: float = NAH.get(n, 120.0); if weg > r * 1.4: return
	if weg > 40: await get_tree().create_timer(minf(1.2, weg / 343.0)).timeout
	fx(n, db - 26.0 * weg / r)
func fx(n: String, db := 0.0, hoehe := 1.0) -> void: var p := pool[i]; i = (i + 1) % 12; p.stream = load("res://ton/%s.wav" % n); p.volume_db = LAUT.get(n, 4.0) + db; p.pitch_scale = hoehe; p.play()
func ort(d: float, a: Auto) -> void: # nah am Festival volle Musik, sonst dumpf von weitem
	var n := clampf(1 - (d - 90) / 160, 0, 1); fest.volume_db = linear_to_db(maxf(0.0005, n * 0.8)); fern.volume_db = linear_to_db(maxf(0.0005, (1 - n) * 0.45)); var r: float = absf(a.v) / a.t.max if a else 0.0; motor.volume_db = linear_to_db(0.35) if a else -70.0; motor.pitch_scale = 0.7 + (0.6 + r * 0.8 if a and a.fly else fposmod(r * 3.3, 1) * 0.7 + r * 0.8)
	var ka := a != null and a.art == "kart"; if ka: motor.volume_db = -70.0
	kart.volume_db = linear_to_db(0.3 + r * 0.3) if ka else -70.0; kart.pitch_scale = 0.55 + r * 1.35; var q := clampf((a.slip - 2.6) / 6.0, 0, 1) if a and a.y < 0.3 and not a.fly else 0.0; reifen.volume_db = linear_to_db(maxf(0.0005, q * 0.5)); reifen.pitch_scale = 0.85 + q * 0.25
