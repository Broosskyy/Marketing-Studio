class_name Flieger
# Eigene Flugzeuge und Hubschrauber aus glatten Huellen, Nase zeigt nach +z
static func _glas(ab: float, bis: float, f: String, bauch: String, w0 := 0.45) -> Callable: # Kanzel oben zwischen zwei z-Werten
	return func(w: float, z: float) -> Color:
		if z > ab and z < bis and sin(w) > w0: return Color(0.03, 0.07, 0.1, 0.0)
		return Color(bauch) if sin(w) < -0.35 else Color(f)
static func bau(art: String, f := "ffb80a", g := "17171b") -> Node3D: # Kinder mit Metadatum dreh laufen als Rotor
	var o := Node3D.new(); var q := Quader.new()
	match art:
		"heli":
			q.huelle([[-1.9, 1.75, 0.3, 0.35], [-1.6, 1.72, 0.62, 0.68], [-0.9, 1.6, 0.92, 0.92], [0.0, 1.52, 1.02, 1.0], [0.55, 1.5, 1.02, 1.0], [0.6, 1.5, 1.02, 1.0], [1.3, 1.42, 0.92, 0.9], [1.9, 1.3, 0.72, 0.68], [2.3, 1.2, 0.45, 0.42], [2.5, 1.15, 0.08, 0.08]], func(w: float, z: float) -> Color: return Color(0.03, 0.07, 0.1, 0.0) if z > 0.55 and sin(w) > -0.25 else Color(g) if sin(w) < -0.3 or z < -1.7 else Color(f), 0.25, 2.5, 26)
			q.huelle([[-6.2, 2.2, 0.1, 0.12], [-4.0, 2.05, 0.16, 0.2], [-2.0, 1.85, 0.26, 0.34], [-1.4, 1.8, 0.4, 0.45]], f, 0.25, 2, 12); q.huelle([[-1.5, 2.62, 0.05, 0.05], [-1.2, 2.62, 0.4, 0.26], [0.3, 2.62, 0.45, 0.28], [0.8, 2.55, 0.05, 0.05]], g, 0.35, 2.6, 14)
			q.platte([Vector3(0.02, 2.1, -5.6), Vector3(0.02, 2.1, -6.3), Vector3(0.02, 3.5, -6.9), Vector3(0.02, 3.5, -6.45)], 0.07, g); q.platte([Vector3(-1.0, 2.1, -4.7), Vector3(1.0, 2.1, -4.7), Vector3(1.0, 2.1, -5.1), Vector3(-1.0, 2.1, -5.1)], 0.06, g)
			for s: float in [-1.0, 1.0]:
				q.rohr(Vector3(s * 1.1, 0.12, -1.5), Vector3(s * 1.1, 0.12, 1.7), 0.06, 0.06, "3a3d42"); q.rohr(Vector3(s * 1.1, 0.12, 1.7), Vector3(s * 1.1, 0.32, 2.05), 0.06, 0.05, "3a3d42")
				for z: float in [-0.9, 0.9]: q.rohr(Vector3(s * 1.1, 0.12, z), Vector3(s * 0.55, 0.85, z), 0.045, 0.045, "3a3d42", 0.4, 8)
				q.kiste(Vector3(0.03, 0.9, 0.8), Vector3(s * 1.0, 1.55, -0.25), "0a141a", 0.05)
			q.rohr(Vector3(0, 2.8, -0.35), Vector3(0, 3.35, -0.35), 0.09, 0.07, "6a6e74"); q.kiste(Vector3(0.24, 0.14, 0.24), Vector3(0, 0.62, 1.2), "fff4d8", 0.2, 3)
			var r := Quader.new(); r.rohr(Vector3(0, -0.1, 0), Vector3(0, 0.12, 0), 0.2, 0.16, "3a3d42")
			for i in 4: var b := Basis(Vector3.UP, i * PI / 2); r.kiste(Vector3(0.24, 0.035, 4.6), b * Vector3(0, 0.04, 2.45), "1b1b1f", 0.6, 0, 0, b); r.kiste(Vector3(0.245, 0.037, 0.4), b * Vector3(0, 0.04, 4.6), "ffb80a", 0.5, 0, 0, b)
			var rn := r.bau(700); rn.position = Vector3(0, 3.36, -0.35); rn.set_meta("dreh", Vector3.UP); o.add_child(rn); var h := Quader.new()
			for i in 2: h.kiste(Vector3(0.03, 1.5, 0.14), Vector3.ZERO, "1b1b1f", 0.6, 0, 0, Basis(Vector3.RIGHT, i * PI / 2))
			var hn := h.bau(400); hn.position = Vector3(0.2, 2.75, -6.5); hn.set_meta("dreh", Vector3.RIGHT); o.add_child(hn)
		"jet":
			q.huelle([[-4.6, 1.75, 0.32, 0.32], [-4.4, 1.75, 0.38, 0.38], [-3.0, 1.7, 0.55, 0.58], [-1.0, 1.62, 0.72, 0.74], [0.8, 1.55, 0.7, 0.72], [2.2, 1.5, 0.58, 0.56], [3.6, 1.42, 0.38, 0.34], [4.7, 1.36, 0.16, 0.14], [5.1, 1.34, 0.02, 0.02]], func(w: float, z: float) -> Color: return Color(g) if sin(w) < -0.4 or z > 4.2 else Color(f), 0.22, 2.1, 24)
			q.huelle([[-0.6, 2.0, 0.05, 0.1], [0.0, 2.1, 0.36, 0.42], [1.0, 2.05, 0.42, 0.52], [2.0, 1.86, 0.36, 0.42], [2.8, 1.66, 0.05, 0.06]], func(_w: float, _z: float) -> Color: return Color(0.03, 0.07, 0.1, 0.0), 0.05, 2, 20); q.huelle([[-4.75, 1.75, 0.24, 0.24], [-4.62, 1.75, 0.3, 0.3]], "101012", 0.6, 2, 16)
			for s: float in [-1.0, 1.0]:
				q.platte([Vector3(s * 0.6, 1.45, 1.2), Vector3(s * 0.6, 1.45, -1.5), Vector3(s * 4.3, 1.62, -1.7), Vector3(s * 4.3, 1.62, -0.6)], 0.12, f); q.platte([Vector3(s * 3.4, 1.59, -0.2), Vector3(s * 3.4, 1.59, -1.68), Vector3(s * 4.32, 1.64, -1.72), Vector3(s * 4.32, 1.64, -0.6)], 0.135, g)
				q.platte([Vector3(s * 0.2, 2.0, -3.3), Vector3(s * 0.2, 2.0, -4.5), Vector3(s * 1.8, 2.05, -4.7), Vector3(s * 1.8, 2.05, -4.1)], 0.08, f); q.kiste(Vector3(0.3, 0.5, 0.5), Vector3(s * 0.72, 1.75, 0.6), "101012", 0.7); q.rohr(Vector3(s * 1.5, 0.35, -0.6), Vector3(s * 1.3, 1.4, -0.6), 0.06, 0.07, "9aa0a6"); q.rohr(Vector3(s * 1.6, 0.3, -0.6), Vector3(s * 1.42, 0.3, -0.6), 0.3, 0.3, "17171a", 0.8, 14)
			q.platte([Vector3(0, 2.1, -2.9), Vector3(0, 2.1, -4.5), Vector3(0, 3.9, -5.2), Vector3(0, 3.9, -4.4)], 0.1, g); q.rohr(Vector3(0, 0.3, 3.2), Vector3(0, 1.2, 3.1), 0.05, 0.06, "9aa0a6"); q.rohr(Vector3(-0.08, 0.28, 3.2), Vector3(0.08, 0.28, 3.2), 0.28, 0.28, "17171a", 0.8, 14)
		_: # Doppeldecker und Museumsflugzeuge (hoch = Schulterdecker)
			var hoch := art == "hoch"
			q.huelle([[-3.7, 1.75, 0.04, 0.16], [-2.6, 1.62, 0.2, 0.34], [-1.2, 1.5, 0.4, 0.52], [0.2, 1.42, 0.5, 0.58], [1.4, 1.38, 0.5, 0.55], [2.1, 1.36, 0.5, 0.52], [2.15, 1.36, 0.54, 0.54], [2.75, 1.35, 0.5, 0.5], [2.85, 1.35, 0.2, 0.2]], func(w: float, z: float) -> Color: return Color(g) if z > 2.12 else Color(0.03, 0.07, 0.1, 0.0) if hoch and z > -0.9 and z < 1.0 and sin(w) > 0.2 else Color(f), 0.3, 2.4, 22)
			for h: float in ([2.15] if hoch else [0.98, 2.62]):
				for s: float in [-1.0, 1.0]: q.platte([Vector3(0, h, 1.35), Vector3(0, h, -0.1), Vector3(s * 4.6, h + 0.18, -0.15), Vector3(s * 4.6, h + 0.18, 1.2)], 0.13, f); q.platte([Vector3(s * 3.9, h + 0.16, 1.24), Vector3(s * 3.9, h + 0.16, -0.16), Vector3(s * 4.62, h + 0.19, -0.17), Vector3(s * 4.62, h + 0.19, 1.22)], 0.145, "f2ead8")
			for s: float in [-1.0, 1.0]:
				if hoch: q.stab(Vector3(s * 0.45, 1.2, 0.6), Vector3(s * 2.3, 2.2, 0.6), 0.07, g)
				else:
					for x: float in [1.1, 3.2]:
						for z: float in [0.15, 1.05]: q.stab(Vector3(s * x, 1.0, z), Vector3(s * x, 2.7, z), 0.06, "8a5a30")
					q.stab(Vector3(s * 1.1, 1.0, 1.05), Vector3(s * 3.2, 2.7, 1.05), 0.02, "c8ccd2")
				q.platte([Vector3(0, 1.8, -2.8), Vector3(0, 1.8, -3.7), Vector3(s * 1.5, 1.85, -3.75), Vector3(s * 1.5, 1.85, -3.1)], 0.07, f); q.rohr(Vector3(s * 0.35, 1.0, 1.3), Vector3(s * 0.95, 0.36, 1.4), 0.05, 0.05, "3a3d42"); q.rohr(Vector3(s * 0.88, 0.36, 1.4), Vector3(s * 1.04, 0.36, 1.4), 0.36, 0.36, "17171a", 0.8, 16)
			q.platte([Vector3(0, 1.8, -2.8), Vector3(0, 1.8, -3.75), Vector3(0, 2.75, -3.95), Vector3(0, 2.75, -3.45)], 0.07, g if art == "plane" else f); q.rohr(Vector3(-0.05, 0.9, -3.5), Vector3(0.05, 0.9, -3.5), 0.14, 0.14, "17171a", 0.8, 10); q.stab(Vector3(0, 0.95, -3.5), Vector3(0, 1.6, -3.3), 0.05, "3a3d42")
			if not hoch: q.huelle([[-0.75, 1.98, 0.3, 0.05], [-0.72, 2.02, 0.32, 0.07], [0.2, 1.98, 0.32, 0.05]], "2a1a12", 0.8, 3, 14); q.platte([Vector3(-0.3, 1.95, 0.35), Vector3(0.3, 1.95, 0.35), Vector3(0.24, 2.3, 0.15), Vector3(-0.24, 2.3, 0.15)], 0.02, "b8d4e0", 0.05)
			var p := Quader.new(); p.huelle([[-0.1, 0, 0.2, 0.2], [0.1, 0, 0.17, 0.17], [0.32, 0, 0.02, 0.02]], "c01a22", 0.25, 2, 14)
			for i in 2: p.kiste(Vector3(0.18, 1.15, 0.05), Vector3(0, 0.62 * (1 - 2 * i), 0.05), "6a4020", 0.4, 0, 3, Basis(Vector3.UP, 0.35))
			var pn := p.bau(500); pn.position = Vector3(0, 1.35, 2.9); pn.set_meta("dreh", Vector3.BACK); o.add_child(pn)
	o.add_child(q.bau(900)); return o
static func gleiter() -> Node3D: # Gleitschirm in Bananenform
	var q := Quader.new(); var n := 13
	for i in n:
		var w := (i - (n - 1) / 2.0) / n * 2.1; var b := Basis(Vector3.BACK, -w); q.kiste(Vector3(0.62, 0.16, 1.5 - absf(w) * 0.45), Vector3(sin(w) * 3.3, 1.6 + cos(w) * 2.4, -absf(w) * 0.25), "ffb80a" if absf(w) < 0.85 else "4a2a12", 0.6, 0, 0, b)
		if i % 3 == 0: for z: float in [-0.5, 0.5]: q.stab(Vector3(sin(w) * 3.3, 1.55 + cos(w) * 2.4, z), Vector3(signf(w + 0.001) * 0.3, 1.5, 0), 0.02, "f2ead8")
	return q.bau(400, false)
