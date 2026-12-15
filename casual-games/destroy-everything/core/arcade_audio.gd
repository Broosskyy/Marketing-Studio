extends RefCounted

# Original synthesized audio, no external samples or paid services.
static func make_sound(kind: String, frequency: float = 440.0) -> AudioStreamWAV:
	var rate := 22050
	var duration := 0.30 if kind in ["reward","frost"] else 0.24 if kind in ["explosive","pulse","repair"] else 0.14 if kind=="dash" else 0.12
	var length := int(duration * rate)
	var samples := PackedByteArray()
	samples.resize(length * 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = 713
	var filtered := 0.0
	for i in range(length):
		var t := float(i) / rate
		var decay := pow(maxf(0.0, 1.0 - t / duration), 2.2)
		var noise := rng.randf_range(-1, 1)
		filtered = lerpf(filtered, noise, 0.20)
		var wave := 0.0
		match kind:
			"wood":
				wave = filtered * 0.65 + sin(TAU * 120.0 * t) * 0.28
			"crystal":
				wave = sin(TAU * 1180.0 * t) * 0.40 + sin(TAU * 1730.0 * t) * 0.23 + noise * 0.15
			"metal":
				wave = sin(TAU * 620.0 * t) * 0.28 + sin(TAU * 937.0 * t) * 0.26 + filtered * 0.25
			"explosive":
				wave = filtered * 0.78 + sin(TAU * (100.0 - t * 170.0) * t) * 0.45
			"pulse":
				wave = sin(TAU*(240.0*t+950.0*t*t))*0.48 + sin(TAU*85.0*t)*0.20 + filtered*0.14
			"dash":
				wave = filtered*0.50 + sin(TAU*(700.0*t-1350.0*t*t))*0.27
			"frost":
				wave = sin(TAU*1320.0*t)*0.24 + sin(TAU*1777.0*t)*0.21 + filtered*0.42
			"repair":
				wave = sin(TAU*(550.0*t+420.0*t*t))*0.35 + sin(TAU*1100.0*t)*0.12
			"reward":
				var note := mini(3, int(t / 0.065))
				var pitch: float = frequency * float([1.0, 1.25, 1.5, 2.0][note])
				wave = sin(TAU * pitch * t) * 0.48 + sin(TAU * pitch * 2 * t) * 0.14
			_:
				wave = sin(TAU * frequency * t) * 0.45 + filtered * 0.15
		var value := int(clampf(wave * decay, -1.0, 1.0) * 22000)
		samples.encode_s16(i * 2, value)
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = rate
	stream.data = samples
	return stream
