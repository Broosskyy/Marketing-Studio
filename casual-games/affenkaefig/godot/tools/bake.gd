# Macht aus den Zwischendateien Godot-Netze: godot --headless --path . -s tools/bake.gd -- <Ordner mit town/ models.json tex/>
extends SceneTree
const CMP := Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
var src: String
var M: Dictionary
var built := {}
func _init():
	src = OS.get_cmdline_user_args()[0]
	if OS.get_cmdline_user_args().size() < 2: town()
	models()
	quit()
func rd(f: FileAccess, n: int) -> PackedFloat32Array: return f.get_buffer(n * 4).to_float32_array()
func v3(a: PackedFloat32Array) -> PackedVector3Array:
	return a.to_byte_array().to_vector3_array()
func town():
	DirAccess.make_dir_recursive_absolute("res://data/t"); DirAccess.make_dir_recursive_absolute("res://data/f")
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(src + "/town/meta.json")); var o := {}
	for k: String in meta:
		var t := k.replace(",", "_"); var m := ArrayMesh.new(); var used := false; var e := {l = meta[k].lamps, s = meta[k].spots}
		for kind in ["h", "r"]:
			var p := "%s/town/%s.%sp" % [src, t, kind]
			if not FileAccess.file_exists(p): continue
			var f := FileAccess.open(p, FileAccess.READ); var n := f.get_32(); var ni := f.get_32(); var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v3(rd(f, n * 3)); m = ArrayMesh.new(); var rr := PackedFloat32Array()
			if kind == "h":
				a[Mesh.ARRAY_NORMAL] = v3(rd(f, n * 3)); var c := rd(f, n * 3); var col := PackedColorArray(); col.resize(n)
				for i in n: col[i] = Color(c[i * 3], c[i * 3 + 1], c[i * 3 + 2])
				a[Mesh.ARRAY_COLOR] = col; a[Mesh.ARRAY_CUSTOM0] = half(rd(f, n * 4), 4); a[Mesh.ARRAY_CUSTOM1] = half(rd(f, n * 3), 3)
			else:
				rr = rd(f, n * 3); a[Mesh.ARRAY_CUSTOM0] = half(rr, 3)
			var ix := f.get_buffer(ni * 4).to_int32_array(); a[Mesh.ARRAY_INDEX] = ix
			var fl := CMP | (Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | ((Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) if kind == "h" else 0)
			if kind == "r": fl = Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
			if kind == "r": # Gehweg und Fahrbahn getrennt, damit die Fahrbahn immer oben liegt
				var g := PackedInt32Array(); var w := PackedInt32Array()
				for i in range(0, ix.size(), 3): (g if rr[ix[i] * 3 + 2] > 8.5 else w).append_array(ix.slice(i, i + 3))
				if g.size(): a[Mesh.ARRAY_INDEX] = g; m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, fl); m.surface_set_name(0, "geh")
				if w.size(): a[Mesh.ARRAY_INDEX] = w; m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, fl); m.surface_set_name(m.get_surface_count() - 1, "weg")
			else: m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, fl)
			var kk := k.split(","); ResourceSaver.save(m, load("res://geo.gd").kachel(Vector2i(int(kk[0]), int(kk[1])), "haus" if kind == "h" else "weg"), ResourceSaver.FLAG_COMPRESS); e[kind] = 1; used = true
		o[t] = e
	FileAccess.open("res://data/town.json", FileAccess.WRITE).store_string(JSON.stringify(o)); print("Kacheln ", o.size())
func half(a: PackedFloat32Array, w: int) -> PackedByteArray:
	var n := a.size() / w; var b := PackedByteArray(); b.resize(n * 8)
	for i in n:
		for j in w: b.encode_half(i * 8 + j * 2, a[i * w + j])
	return b
# ---- Modelle
func raw(id: String) -> Dictionary:
	if built.has(id): return built[id]
	var q: Dictionary = M.meshes[id]; var n := int(q.n); var c := Marshalls.base64_to_raw(q.col); var col := PackedColorArray(); col.resize(n)
	for i in n: col[i] = Color8(c[i * 4], c[i * 4 + 1], c[i * 4 + 2])
	var ix := Marshalls.base64_to_raw(q.idx).to_int32_array() if q.idx else PackedInt32Array()
	if ix.is_empty(): ix = PackedInt32Array(range(n))
	built[id] = {n = n, v = Marshalls.base64_to_raw(q.pos).to_vector3_array(), nn = Marshalls.base64_to_raw(q.nor).to_vector3_array(), c = col, s = Marshalls.base64_to_raw(q.surf).to_float32_array(), i = ix}; return built[id]
func xf(o: Dictionary) -> Transform3D: return Transform3D(Basis(Quaternion(o.q[0], o.q[1], o.q[2], o.q[3])).scaled_local(Vector3(o.s[0], o.s[1], o.s[2])), Vector3(o.p[0], o.p[1], o.p[2]))
# Baum flach machen: gleiche Materialien werden ein Netz, Lichter und Schilder kommen in Listen
func flat(o: Dictionary, x: Transform3D, r: Dictionary, skip_root := false):
	var t := x if skip_root else x * xf(o)
	if o.has("halo"): r.halo.append([t.origin, t.basis.get_scale().x, Color(o.halo.c[0], o.halo.c[1], o.halo.c[2]), o.halo.o])
	elif o.has("sign"): r.sign.append([t, o.w, o.h, load_tex(o.sign)])
	elif o.has("inst"):
		var f := Marshalls.base64_to_raw(o.inst).to_float32_array(); var c := Marshalls.base64_to_raw(o.icol).to_float32_array(); var l := []
		for i in f.size() / 16: l.append([t * Transform3D(Basis(Vector3(f[i * 16], f[i * 16 + 1], f[i * 16 + 2]), Vector3(f[i * 16 + 4], f[i * 16 + 5], f[i * 16 + 6]), Vector3(f[i * 16 + 8], f[i * 16 + 9], f[i * 16 + 10])), Vector3(f[i * 16 + 12], f[i * 16 + 13], f[i * 16 + 14])), Color(c[i * 3], c[i * 3 + 1], c[i * 3 + 2]) if c else Color.WHITE])
		r.inst.append([build([[o.mesh, Transform3D()]]) if o.mat != "onBeforeComp" else null, o.mat, l])
	elif o.has("mesh"): r.m.get_or_add(o.mat, []).append([o.mesh, t])
	for c in o.c: flat(c, t, r)
func build(l: Array) -> ArrayMesh:
	var v := PackedVector3Array(); var nn := PackedVector3Array(); var c := PackedColorArray(); var s := PackedFloat32Array(); var ix := PackedInt32Array()
	for e in l:
		var q := raw(e[0]); var t: Transform3D = e[1]; var b := v.size(); v.append_array(t * q.v); var nb := t.basis.inverse().transposed()
		for w in q.nn: nn.append((nb * w).normalized())
		c.append_array(q.c); s.append_array(q.s); var flip := t.basis.determinant() < 0
		for i in range(0, q.i.size(), 3): ix.append_array([b + q.i[i], b + q.i[i + (1 if flip else 2)], b + q.i[i + (2 if flip else 1)]])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = nn; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_CUSTOM0] = half(s, 4); a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); return m
func fin(r: Dictionary) -> Dictionary:
	var m := {}
	for k in r.m: m[k] = build(r.m[k])
	r.m = m; return r
func prop(o: Dictionary, skip := false) -> Dictionary: var r := {m = {}, halo = [], sign = [], inst = []}; flat(o, Transform3D(), r, skip); return fin(r)
var texs := {}
func load_tex(id: String) -> Texture2D:
	if not texs.has(id): var i := Image.load_from_file(src + "/tex/" + id + ".png"); i.generate_mipmaps(); var t := PortableCompressedTexture2D.new(); t.keep_compressed_buffer = true; t.create_from_image(i, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, false, 0.9); texs[id] = t
	return texs[id]
func skin(d: Dictionary) -> ArrayMesh:
	var n := int(d.n); var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = Marshalls.base64_to_raw(d.pos).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = Marshalls.base64_to_raw(d.nor).to_vector3_array(); var k := Marshalls.base64_to_raw(d.kind).to_float32_array(); var c := PackedColorArray(); c.resize(n)
	for i in n: c[i] = Color(k[i * 3], k[i * 3 + 1], k[i * 3 + 2], 0)
	a[Mesh.ARRAY_COLOR] = c; var si := Marshalls.base64_to_raw(d.si); var b := PackedInt32Array(); b.resize(n * 4)
	for i in n * 4: b[i] = si.decode_u16(i * 2)
	a[Mesh.ARRAY_BONES] = b; a[Mesh.ARRAY_WEIGHTS] = Marshalls.base64_to_raw(d.sw).to_float32_array(); a[Mesh.ARRAY_INDEX] = swap(Marshalls.base64_to_raw(d.idx).to_int32_array())
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func swap(i: PackedInt32Array) -> PackedInt32Array:
	for q in range(0, i.size(), 3): var t := i[q + 1]; i[q + 1] = i[q + 2]; i[q + 2] = t
	return i
func fur(d: Dictionary, layers: int) -> ArrayMesh: # Fell: Schalen uebereinander, nur wo Fell waechst
	var f := swap(Marshalls.base64_to_raw(d.fur).to_int32_array()); var mp := {}; var ids := PackedInt32Array(); var loc := PackedInt32Array()
	for i in f:
		if not mp.has(i): mp[i] = ids.size(); ids.append(i)
		loc.append(mp[i])
	var P := Marshalls.base64_to_raw(d.pos).to_vector3_array(); var N := Marshalls.base64_to_raw(d.nor).to_vector3_array(); var k := Marshalls.base64_to_raw(d.kind).to_float32_array(); var si := Marshalls.base64_to_raw(d.si); var sw := Marshalls.base64_to_raw(d.sw).to_float32_array()
	var v := PackedVector3Array(); var nn := PackedVector3Array(); var c := PackedColorArray(); var b := PackedInt32Array(); var w := PackedFloat32Array(); var ix := PackedInt32Array()
	for l in layers:
		var o := v.size()
		for i in ids:
			v.append(P[i]); nn.append(N[i]); c.append(Color(k[i * 3], k[i * 3 + 1], k[i * 3 + 2], float(l + 1) / layers))
			for j in 4: b.append(si.decode_u16((i * 4 + j) * 2)); w.append(sw[i * 4 + j])
		for i in loc: ix.append(o + i)
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = nn; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_BONES] = b; a[Mesh.ARRAY_WEIGHTS] = w; a[Mesh.ARRAY_INDEX] = ix; print("Fell-Ecken ", v.size())
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func models():
	M = JSON.parse_string(FileAccess.get_file_as_string(src + "/models.json")); var D := {cars = {}, looks = {}, props = {}, ape = skin(M.ape), mini = skin(M.mini), fur = fur(M.ape, 12)}
	for t in M.cars:
		var l := []
		for o in M.cars[t]:
			var e := {body = prop(o.c[0]), wheels = [], extra = {m = {}, halo = [], sign = [], inst = []}, prop = null}
			for i in range(1, o.c.size()):
				if i < 5: e.wheels.append([build([[o.c[i].mesh, Transform3D()]]), Vector3(o.c[i].p[0], o.c[i].p[1], o.c[i].p[2])])
				elif t == "plane": e.prop = build([[o.c[i].mesh, Transform3D()]])
				else: flat(o.c[i], Transform3D(), e.extra)
			e.extra = fin(e.extra); l.append(e)
		D.cars[t] = l
	for k in M.looks:
		var L: Dictionary = M.looks[k]; var w := {}
		for q in L.wear: w.get_or_add(q.bone, []).append(q.node)
		var o := {}
		for bn in w:
			var r := {m = {}, halo = [], sign = [], inst = []}
			for nd in w[bn]: flat(nd, Transform3D(), r)
			o[bn] = fin(r).m
		L.erase("wear"); D.looks[k] = {info = L, wear = o}
	var F: Dictionary = M.props.ferris; var W: Dictionary = F.c[0]; var cabs := []
	for i in range(2, W.c.size()): cabs.append(Vector3(W.c[i].p[0], W.c[i].p[1], W.c[i].p[2]))
	D.ferris = {y = W.p[1], wheel = prop({p = [0, 0, 0], q = [0, 0, 0, 1], s = [1, 1, 1], c = [W.c[0], W.c[1]]}), cab = build([[W.c[2].mesh, Transform3D()]]), cabs = cabs, base = prop(F.c[1])}; M.props.erase("ferris")
	for k in M.props: D.props[k] = prop(M.props[k], true) if k != "banana" else prop(M.props[k])
	var res := Resource.new(); res.set_meta("d", D); print("Modelle ", error_string(ResourceSaver.save(res, "res://data/models.res", ResourceSaver.FLAG_COMPRESS)))
