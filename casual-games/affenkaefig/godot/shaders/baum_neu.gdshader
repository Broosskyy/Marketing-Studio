shader_type spatial;
render_mode cull_disabled, skip_vertex_transform, diffuse_burley, alpha_to_coverage;
#include "baum.gdshaderinc"
#include "laub.gdshaderinc"
uniform vec4 nahk = vec4(0.); // Mitte des Bereichs mit Einzelbaeumen, Radius, 1 = diese hier sind die einzelnen
varying float eb; varying vec3 zx; varying vec3 zy;
void vertex() {
	vec4 p; float art; vec3 bt; baum(int(INSTANCE_CUSTOM.x + .5) + int(INSTANCE_CUSTOM.y + .5) * 1024, p, art, bt); float an = step(length(p.xz - nahk.xy), nahk.z); an = nahk.w > .5 ? 1. : 1. - an;
	float con = step(.5, art) * step(art, 1.5), h = p.w * an, rw = mix(clamp(h * .36, 1.2, 6.2), clamp(h * .215, 1., 3.8), con); if (art > 1.5) rw = max(.7, h * .62); rw *= an; float z = fract(sin(p.x * 12.9 + p.z * 78.2) * 43758.5), a = z * 6.28;
	vec3 q = VERTEX, n = NORMAL; q.xz = dreh(a) * q.xz; n.xz = dreh(a) * n.xz; q.x *= .9 + .22 * fract(z * 7.); float st = COLOR.g;
	vec3 w = q * vec3(rw, h, rw); if (COLOR.a > .5) w = vec3(q.x * mix(rw, h * .34, .5), q.y * h, q.z * mix(rw, h * .34, .5)); float wind = .6 + .4 * sin(TIME * .37 + p.x * .013 + p.z * .009);
	w.xz += (sin(TIME * 1.1 + p.x * .3) * .010 + sin(TIME * 2.3 + p.z) * .004) * q.y * q.y * h * wind; if (COLOR.a < .5) w += vec3(sin(TIME * 3.1 + q.x * 9. + a), sin(TIME * 2.7 + q.z * 11.), cos(TIME * 2.9 + q.y * 13.)) * .035 * st * wind;
	tint = clamp(bt / (con > .5 ? vec3(.066, .088, .056) : vec3(.10, .115, .062)), .6, 1.6); ao = COLOR.r; tk = COLOR.a; eb = floor(COLOR.b * 8.); if (tk > .5) UV *= vec2(1., h * .5); UV2 = vec2(z, h);
	VERTEX = (VIEW_MATRIX * vec4(w + p.xyz, 1.)).xyz; NORMAL = normalize(mat3(VIEW_MATRIX) * n);
}
void fragment() {
	float d = length(VERTEX); if (d < 4.5 && fract(sin(dot(floor(FRAGCOORD.xy), vec2(12.9898, 78.233))) * 43758.5) > smoothstep(2.6, 4.5, d)) discard;
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX); vec2 ux = dFdx(UV), uy = dFdy(UV); float de = ux.x * uy.y - uy.x * ux.y; vec3 T = normalize((dx * uy.y - dy * ux.y) * sign(de) + 1e-6), B = normalize((dy * ux.x - dx * uy.x) * sign(de) + 1e-6);
	if (tk > .5) {
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	ALPHA = 1.; ALPHA_SCISSOR_THRESHOLD = .4; ALPHA_ANTIALIASING_EDGE = .25; ALPHA_TEXTURE_COORDINATE = UV;
#endif
	vec3 c = hell(texture(rinde, vec3(UV, 0.)).rgb), r = texture(rinde, vec3(UV, 1.)).rgb * 2. - 1.; ALBEDO = mix(vec3(dot(c, vec3(.33))), c, .7) * vec3(.95, .93, .9) * ao; NORMAL = normalize(NORMAL + (T * r.x - B * r.y) * .9); ROUGHNESS = .92; SPECULAR = .2; }
	else { vec4 t = zweig(UV, eb); 
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	if (t.a < .5) discard;
#else
	ALPHA = clamp(t.a, 0., 1.); ALPHA_SCISSOR_THRESHOLD = .4; ALPHA_ANTIALIASING_EDGE = .25; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(karten, 0).xy);
#endif
	vec3 r = texture(karten_n, vec3(UV, eb)).rgb * 2. - 1.; NORMAL = normalize((FRONT_FACING ? NORMAL : -NORMAL) + (T * r.x - B * r.y) * .55); t.rgb = mix(vec3(dot(t.rgb, vec3(.3, .59, .11))), t.rgb, .72) * vec3(1.06, .96, .92); ALBEDO = t.rgb * tint * mix(.36, 1.05, ao); ROUGHNESS = .58; SPECULAR = .28 * ao; BACKLIGHT = t.rgb * tint * vec3(.8, .9, .3) * (.2 + .6 * ao);
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	AO = mix(.35, 1., ao); AO_LIGHT_AFFECT = .35;
#endif
	 }
}
