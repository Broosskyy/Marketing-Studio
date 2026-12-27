class_name Himmel extends Node3D
# Tageslauf: Sonne, Himmel, Nebel und Farben, 13 Minuten je Umlauf
const Z := [
	{top = "2f6cc0", hor = "b4cde2", stars = 0.0, moon = 0.0, sun = "fff0d6", sunI = 4.6, ambI = 0.6, rim = "2c2b28", amb = "e6e4e0", night = 0.0, disc = 1.0, env = 0.85, d = Vector3(-46, 62, 34)}, {top = "35589c", hor = "f0b98a", stars = 0.0, moon = 0.1, sun = "ffc488", sunI = 4.4, ambI = 0.55, rim = "6a4a30", amb = "c4bcd8", night = 0.25, disc = 1.0, env = 0.8, d = Vector3(-66, 30, 24)},
	{top = "1b2450", hor = "c0687a", stars = 0.4, moon = 0.7, sun = "ff9c86", sunI = 1.5, ambI = 0.75, rim = "6a3a34", amb = "8f98e8", night = 0.9, disc = 0.35, env = 0.8, d = Vector3(-66, 22, 26)}, {top = "050818", hor = "1c2244", stars = 1.0, moon = 1.0, sun = "a8bcff", sunI = 1.15, ambI = 0.95, rim = "1a2038", amb = "6a7ad0", night = 1.25, disc = 0.0, env = 0.9, d = Vector3(-28, 56, -56)},
	{top = "3a62ac", hor = "f0cdb0", stars = 0.0, moon = 0.0, sun = "ffd8ae", sunI = 3.6, ambI = 0.6, rim = "5a4a3c", amb = "b8c0e4", night = 0.2, disc = 1.0, env = 0.8, d = Vector3(54, 30, 34)}]
const LEN := [330.0, 130.0, 80.0, 170.0, 80.0]
var uhr := 60.0; var nacht := 0.0; var sonne := DirectionalLight3D.new(); var env := Environment.new(); var kuppel := MeshInstance3D.new(); var himmel := ShaderMaterial.new(); var licht := ShaderMaterial.new(); var we := WorldEnvironment.new(); var letzte := -99.0
func _init(stufe: int) -> void:
	sonne.shadow_enabled = true; sonne.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if stufe == 2 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sonne.directional_shadow_max_distance = [90.0, 170.0, 260.0][stufe]; sonne.directional_shadow_split_1 = 0.16; sonne.shadow_normal_bias = 1.4; sonne.shadow_bias = 0.05; sonne.directional_shadow_blend_splits = stufe == 2; sonne.directional_shadow_fade_start = 0.85; add_child(sonne)
	var s := Sky.new(); licht.shader = load("res://shaders/licht_himmel.gdshader"); s.sky_material = licht; s.radiance_size = Sky.RADIANCE_SIZE_128; s.process_mode = Sky.PROCESS_MODE_QUALITY; env.sky = s; env.background_mode = Environment.BG_SKY; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_sky_contribution = 0.55; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.adjustment_enabled = true; env.adjustment_saturation = 0.9; env.adjustment_brightness = 1.0; env.tonemap_white = 6.0; env.glow_enabled = true; env.glow_intensity = 0.5; env.glow_bloom = 0.0; env.glow_hdr_threshold = 1.1; env.glow_strength = 0.9
	env.ssao_enabled = stufe > 0; env.ssao_radius = 1.6; env.ssao_intensity = 2.4; env.ssao_power = 1.4; env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_depth_begin = 250; env.fog_depth_end = 7000; env.fog_depth_curve = 0.9; env.fog_sky_affect = 0; we.environment = env; add_child(we)
	himmel.shader = load("res://shaders/himmel.gdshader"); himmel.render_priority = -100; var m := SphereMesh.new(); m.radius = 7800; m.height = 15600; m.radial_segments = 48; m.rings = 24; kuppel.mesh = m; kuppel.material_override = himmel; kuppel.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; kuppel.custom_aabb = AABB(Vector3(-8e3, -8e3, -8e3), Vector3(16e3, 16e3, 16e3)); add_child(kuppel)
func setze(dt: float, kam: Vector3) -> void:
	uhr += dt; var t := fposmod(uhr, 790); var i := 0
	while t > LEN[i]: t -= LEN[i]; i += 1
	var a: Dictionary = Z[i]; var b: Dictionary = Z[(i + 1) % 5]; var f := smoothstep(0.45, 1.0, t / LEN[i])
	var g := func(k: String) -> float: return lerpf(a[k], b[k], f)
	var c := func(k: String) -> Color: return Color(a[k]).lerp(Color(b[k]), f)
	var d := (a.d as Vector3).lerp(b.d, f).normalized() * 95; d.y = maxf(d.y, 24); d = d.normalized(); nacht = g.call("night"); var so: Color = c.call("sun"); var hor: Color = c.call("hor"); var sl: Color = Bau.lin(so) * g.call("disc")
	kuppel.position = kam; sonne.basis = Basis.looking_at(-d); sonne.light_color = so; sonne.light_energy = g.call("sunI") * lerpf(0.42, 0.6, minf(1, nacht)); env.adjustment_saturation = lerpf(1.1, 0.95, minf(1, nacht)); env.tonemap_exposure = lerpf(1.14, 1.6, minf(1, nacht)); env.fog_light_color = hor; env.fog_light_energy = 1.0; env.ambient_light_energy = lerpf(1.75, 3.8, minf(1, nacht)) * g.call("env"); env.ambient_light_color = c.call("amb"); env.fog_sun_scatter = 0.12 * g.call("disc")
	for m: ShaderMaterial in ([himmel, licht] if absf(uhr - letzte) > 6 else [himmel]): m.set_shader_parameter("top", c.call("top")); m.set_shader_parameter("hor", hor); m.set_shader_parameter("sc", Vector4(sl.r, sl.g, sl.b, 0)); m.set_shader_parameter("sd", d)
	if absf(uhr - letzte) > 6: letzte = uhr
	himmel.set_shader_parameter("stars", g.call("stars")); himmel.set_shader_parameter("moon", g.call("moon")); RenderingServer.global_shader_parameter_set("night", nacht); RenderingServer.global_shader_parameter_set("rimc", c.call("rim"))
