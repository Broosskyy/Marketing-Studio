extends RefCounted

# Original synthesized audio, no external samples or paid services.
# Every sound is layered from a few simple parts (tone sweep, filtered noise, sub thump),
# shaped by its own envelope, and soft-clipped so nothing distorts harshly.

const RATE := 22050
const DURATIONS := {
	"hit":0.10, "laser":0.13, "kill":0.20, "zap":0.16, "turret":0.12, "metal":0.16,
	"explosive":0.55, "pulse":0.34, "dash":0.18, "frost":0.36, "repair":0.30, "reward":0.34,
	"click":0.05, "claim":0.45, "chest":0.70, "unlock":0.60,
	"boss_alarm":1.10, "boss_down":1.40, "combo":0.42, "evolve":0.80, "wave":0.70,
	"build":0.32, "levelup":0.62, "sell":0.40, "whistle":0.30, "victory":1.60, "defeat":1.30,
	"heartbeat":0.42, "grid":0.50, "steam":0.55,
}

static func make_sound(kind: String, frequency: float = 440.0) -> AudioStreamWAV:
	var duration: float = DURATIONS.get(kind,0.12)
	var length := int(duration * RATE)
	var samples := PackedByteArray()
	samples.resize(length * 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = 713 + kind.hash() % 1000
	var low := 0.0
	var low2 := 0.0
	var phase := 0.0
	var phase2 := 0.0
	var sub_phase := 0.0
	for i in range(length):
		var t := float(i) / RATE
		var k := t / duration
		var decay := pow(maxf(0.0, 1.0 - k), 2.2)
		var attack := clampf(t / 0.002, 0.0, 1.0)
		var noise := rng.randf_range(-1, 1)
		low = lerpf(low, noise, 0.20)
		low2 = lerpf(low2, low, 0.08)
		var high := noise - low
		var wave := 0.0
		match kind:
			"hit":
				# Short punchy thud plus a bright tick.
				sub_phase += (180.0 - 900.0 * t) / RATE
				wave = sin(TAU * sub_phase) * 0.55 * exp(-t * 30.0) + high * 0.35 * exp(-t * 60.0) + low * 0.3
			"laser":
				# Downward zap with a slight chorus: the main weapon.
				var f := 1900.0 * exp(-t * 18.0) + 260.0
				phase += f / RATE
				phase2 += f * 1.012 / RATE
				var saw := 2.0 * fmod(phase, 1.0) - 1.0
				wave = (saw * 0.35 + sin(TAU * phase2) * 0.35) * exp(-t * 14.0) + high * 0.08 * exp(-t * 50.0)
			"kill":
				# Crunch: noise burst, falling tone and a sub thump.
				sub_phase += (120.0 * exp(-t * 9.0) + 40.0) / RATE
				phase += (900.0 * exp(-t * 20.0) + 120.0) / RATE
				wave = sin(TAU * sub_phase) * 0.55 * exp(-t * 12.0) + low * 0.55 * exp(-t * 18.0) + (2.0 * fmod(phase, 1.0) - 1.0) * 0.18 * exp(-t * 25.0)
			"zap":
				# Electric crackle: jittered square tone gated by random bursts.
				phase += (1400.0 + rng.randf_range(-500, 500)) / RATE
				var gate := 1.0 if rng.randf() < 0.55 else 0.25
				wave = (1.0 if fmod(phase, 1.0) < 0.5 else -1.0) * 0.28 * gate + high * 0.32
			"turret":
				# Dry cannon pop.
				sub_phase += (220.0 * exp(-t * 25.0) + 70.0) / RATE
				wave = sin(TAU * sub_phase) * 0.6 * exp(-t * 22.0) + low * 0.45 * exp(-t * 35.0)
			"wood":
				wave = low * 0.65 + sin(TAU * 120.0 * t) * 0.28
			"crystal":
				wave = sin(TAU * 1180.0 * t) * 0.40 + sin(TAU * 1730.0 * t) * 0.23 + noise * 0.15
			"metal":
				wave = sin(TAU * 620.0 * t) * 0.26 + sin(TAU * 937.0 * t) * 0.24 + sin(TAU * 1531.0 * t) * 0.12 * exp(-t * 20.0) + low * 0.25
			"explosive":
				# Boom: sub drop, rumbling body, crackle tail.
				sub_phase += (90.0 * exp(-t * 6.0) + 32.0) / RATE
				var crackle := (rng.randf_range(-1, 1) if rng.randf() < 0.08 else 0.0) * exp(-t * 4.0)
				wave = sin(TAU * sub_phase) * 0.75 * exp(-t * 5.0) + low2 * 2.2 * exp(-t * 4.5) + low * 0.35 * exp(-t * 12.0) + crackle * 0.5
			"pulse":
				phase += (240.0 + 1900.0 * t) / RATE
				sub_phase += 70.0 / RATE
				wave = sin(TAU * phase) * 0.42 + sin(TAU * sub_phase) * 0.35 * exp(-t * 6.0) + low * 0.18
			"dash":
				phase += (1300.0 - 3200.0 * t) / RATE
				wave = low * 0.55 * sin(PI * k) + sin(TAU * phase) * 0.22 * exp(-t * 10.0)
			"frost":
				wave = sin(TAU * 1320.0 * t) * 0.22 + sin(TAU * 1777.0 * t) * 0.2 + sin(TAU * 2637.0 * t) * 0.1 * exp(-t * 8.0) + high * 0.3 * exp(-t * 6.0) + low * 0.25
			"repair":
				phase += (550.0 + 840.0 * t) / RATE
				wave = sin(TAU * phase) * 0.32 + sin(TAU * phase * 2.0) * 0.12 + sin(TAU * phase * 1.5) * 0.08
			"reward":
				var note := mini(3, int(t / 0.065))
				var pitch: float = frequency * float([1.0, 1.25, 1.5, 2.0][note])
				wave = sin(TAU * pitch * t) * 0.42 + sin(TAU * pitch * 2 * t) * 0.14 + sin(TAU * pitch * 3 * t) * 0.06
			"boss_alarm":
				# Two-tone siren with a low drone underneath.
				var siren := 520.0 if fmod(t, 0.5) < 0.25 else 390.0
				phase += siren / RATE
				sub_phase += 55.0 / RATE
				var sq := 1.0 if fmod(phase, 1.0) < 0.5 else -1.0
				wave = sq * 0.22 + sin(TAU * phase) * 0.18 + sin(TAU * sub_phase) * 0.35 + low2 * 0.6
				decay = clampf((1.0 - k) * 3.0, 0.0, 1.0)
			"boss_down":
				# Huge layered explosion with a long rumble and a rising shimmer.
				sub_phase += (70.0 * exp(-t * 2.5) + 26.0) / RATE
				phase += (300.0 + 900.0 * k) / RATE
				var crack := (rng.randf_range(-1, 1) if rng.randf() < 0.05 else 0.0) * exp(-t * 2.0)
				wave = sin(TAU * sub_phase) * 0.8 * exp(-t * 2.2) + low2 * 2.6 * exp(-t * 2.0) + low * 0.4 * exp(-t * 6.0) + crack * 0.6 + sin(TAU * phase) * 0.06 * sin(PI * k)
				decay = pow(maxf(0.0, 1.0 - k), 1.4)
			"combo":
				# Quick rising major arpeggio with a bright top.
				var step := mini(3, int(t / 0.06))
				var pitch: float = 660.0 * float([1.0, 1.26, 1.5, 2.0][step])
				phase += pitch / RATE
				wave = (2.0 * fmod(phase, 1.0) - 1.0) * 0.22 + sin(TAU * phase) * 0.3 + sin(TAU * phase * 2.0) * 0.1
			"evolve":
				# Power-up riser that opens up, then a soft chord.
				phase += (180.0 + 900.0 * k * k) / RATE
				phase2 += (270.0 + 1350.0 * k * k) / RATE
				wave = (2.0 * fmod(phase, 1.0) - 1.0) * 0.2 + sin(TAU * phase2) * 0.25 + high * 0.15 * k
				decay = sin(PI * minf(1.0, k * 1.15))
			"wave":
				# Horn-like call: two notes, the second higher.
				var pitch: float = 220.0 if t < 0.28 else 330.0
				phase += pitch / RATE
				phase2 += pitch * 1.005 / RATE
				wave = (2.0 * fmod(phase, 1.0) - 1.0) * 0.25 + (2.0 * fmod(phase2, 1.0) - 1.0) * 0.25 + sin(TAU * phase * 0.5) * 0.2
				decay = clampf((1.0 - k) * 2.5, 0.0, 1.0) * clampf(fmod(t, 0.28) / 0.02, 0.0, 1.0)
			"click":
				# Soft, short UI tick.
				phase += (1800.0 * exp(-t * 60.0) + 700.0) / RATE
				wave = sin(TAU * phase) * 0.35 * exp(-t * 90.0) + high * 0.12 * exp(-t * 200.0)
			"claim":
				# Coin jingle: three quick bright notes with a metallic overtone.
				var coin := mini(2, int(t / 0.07))
				var pitch: float = [1318.5, 1567.98, 2093.0][coin]
				var since := t - float(coin) * 0.07
				wave = (sin(TAU * pitch * t) * 0.32 + sin(TAU * pitch * 2.76 * t) * 0.12) * exp(-since * 14.0)
				decay = clampf((1.0 - k) * 4.0, 0.0, 1.0)
			"chest":
				# Lid creak, thump, then a sparkle rising.
				if t < 0.18:
					phase += (160.0 + 90.0 * sin(t * 60.0)) / RATE
					wave = (2.0 * fmod(phase, 1.0) - 1.0) * 0.18 + low * 0.2
				else:
					var s := t - 0.18
					sub_phase += (110.0 * exp(-s * 20.0) + 50.0) / RATE
					phase2 += (900.0 + 1400.0 * s) / RATE
					wave = sin(TAU * sub_phase) * 0.5 * exp(-s * 18.0) + sin(TAU * phase2) * 0.22 * exp(-s * 4.0) + high * 0.12 * exp(-s * 8.0)
				decay = clampf((1.0 - k) * 3.0, 0.0, 1.0)
			"unlock":
				# Short fanfare: root, fifth, octave together, then a bright hold.
				var chord := 523.25 if t < 0.15 else 784.0
				phase += chord / RATE
				phase2 += chord * 1.5 / RATE
				wave = (2.0 * fmod(phase, 1.0) - 1.0) * 0.18 + sin(TAU * phase2) * 0.22 + sin(TAU * phase * 2.0) * 0.12
				decay = clampf((1.0 - k) * 2.5, 0.0, 1.0)
			"build":
				# Mechanical placement: heavy clunk, then two servo ticks locking in.
				sub_phase += (150.0 * exp(-t * 30.0) + 55.0) / RATE
				var lock := 0.0
				for tick in [0.12, 0.2]:
					if t >= tick:
						lock += sin(TAU * 1450.0 * (t - float(tick))) * exp(-(t - float(tick)) * 70.0)
				wave = sin(TAU * sub_phase) * 0.6 * exp(-t * 18.0) + low * 0.4 * exp(-t * 40.0) + lock * 0.3
			"levelup":
				# Sparkling rise: a fast arpeggio over a growing shimmer, ending on a bright chord.
				var step := mini(4, int(t / 0.07))
				var pitch: float = 523.25 * float([1.0, 1.25, 1.5, 2.0, 2.5][step])
				phase += pitch / RATE
				phase2 += pitch * 2.0 / RATE
				var shimmer := sin(TAU * (2600.0 + 1200.0 * sin(t * 40.0)) * t) * 0.08 * k
				wave = sin(TAU * phase) * 0.34 + sin(TAU * phase2) * 0.12 + (2.0 * fmod(phase, 1.0) - 1.0) * 0.08 + shimmer
				decay = clampf((1.0 - k) * 2.2, 0.0, 1.0)
			"sell":
				# Coins dropping: three falling metallic plinks.
				var coin := mini(2, int(t / 0.09))
				var since := t - float(coin) * 0.09
				var pitch: float = [1760.0, 1480.0, 1245.0][coin]
				wave = (sin(TAU * pitch * since) * 0.3 + sin(TAU * pitch * 2.4 * since) * 0.12) * exp(-since * 22.0) + low * 0.08 * exp(-t * 20.0)
			"whistle":
				# Incoming shell: falling whistle with air noise.
				phase += (2400.0 - 1700.0 * k) / RATE
				wave = sin(TAU * phase) * 0.3 * sin(PI * minf(1.0, k * 1.4)) + high * 0.12 * k
				decay = 1.0
			"victory":
				# Fanfare: three rising chord stabs and a held major chord.
				var notes := [[523.25, 659.25, 784.0], [587.33, 739.99, 880.0], [659.25, 830.61, 987.77], [783.99, 987.77, 1174.66]]
				var stab := mini(3, int(t / 0.16))
				var chord: Array = notes[stab]
				var since := t - float(stab) * 0.16
				for note in chord:
					wave += sin(TAU * float(note) * t) * 0.16 + (2.0 * fmod(float(note) * t, 1.0) - 1.0) * 0.05
				wave *= 1.0 if stab == 3 else clampf(1.2 - since * 4.0, 0.4, 1.0)
				sub_phase += 65.0 / RATE
				wave += sin(TAU * sub_phase) * 0.2 * exp(-t * 3.0)
				decay = clampf((1.0 - k) * 2.0, 0.0, 1.0)
			"defeat":
				# Power-down: a sinking tone that slows, with a low rumble.
				phase += (420.0 * pow(1.0 - k, 1.6) + 40.0) / RATE
				sub_phase += 45.0 / RATE
				wave = (2.0 * fmod(phase, 1.0) - 1.0) * 0.22 + sin(TAU * phase) * 0.2 + sin(TAU * sub_phase) * 0.25 * exp(-t * 2.0) + low2 * 0.8
				decay = pow(maxf(0.0, 1.0 - k), 1.2)
			"heartbeat":
				# Two low thumps (lub-dub) for a critical core.
				var beat := 0.0
				for start in [0.0, 0.16]:
					if t >= start:
						var s2: float = t - float(start)
						beat += sin(TAU * (70.0 - 25.0 * s2) * s2) * exp(-s2 * 22.0)
				wave = beat * 0.9
				decay = 1.0
			"grid":
				# Neon laser grid arming: rising electric hum with crackle.
				phase += (110.0 + 140.0 * k) / RATE
				var buzz := (2.0 * fmod(phase, 1.0) - 1.0) * 0.3 + (2.0 * fmod(phase * 2.01, 1.0) - 1.0) * 0.15
				var crack := high * (0.35 if rng.randf() < 0.1 else 0.05)
				wave = (buzz + crack) * clampf(t / 0.08, 0.0, 1.0)
				decay = clampf((1.0 - k) * 3.0, 0.0, 1.0)
			"steam":
				# Vent eruption: hiss that swells and fades.
				wave = high * 0.45 * sin(PI * minf(1.0, k * 1.3)) + low * 0.25 * exp(-t * 4.0)
				decay = 1.0 - k
			_:
				wave = sin(TAU * frequency * t) * 0.45 + low * 0.15
		# Soft clip keeps layered sounds loud but never harsh.
		var shaped := tanh(wave * decay * attack * 1.3)
		var value := int(clampf(shaped, -1.0, 1.0) * 24000)
		samples.encode_s16(i * 2, value)
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = RATE
	stream.data = samples
	return stream
