shader_type spatial;
render_mode depth_draw_never, cull_disabled;
#include "common.gdshaderinc"
#include "stoff.gdshaderinc"
#include "laterne.gdshaderinc"
global uniform sampler2D karte : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D luft : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 org = vec3(0.);
varying vec3 rd; varying vec3 wp;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
const vec3 GRAU = vec3(.15, .151, .157);
#else
const vec3 GRAU = vec3(.098, .100, .107);
#endif
void vertex() { rd = CUSTOM0.xyz; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; w.y = hgt(w.xz) + .03; NORMAL = hnor(w.xz, 4.); wp = w; w = mix(w, CAMERA_POSITION_WORLD, .006); VERTEX = w - MODEL_MATRIX[3].xyz; }
void fragment() {
	float t = floor(rd.z + .5), ax = abs(rd.x), d = length(VERTEX), geh = step(8.5, t), n = n3(vec3(wp.xz * .13, 2.)), al; vec2 u = wp.xz / mix(4., 2.2, geh); float l = mix(ASPHALT, GEHWEG, geh), tk = 1. - smoothstep(8., 18., d); if (tk > 0.) u = tiefer(l, u, normalize(CAMERA_POSITION_WORLD - wp).xzy, tk);
	vec3 av = photo(org.z > .5 ? textureLod(luft, (wp.xz - org.xy) / 256., 5.).rgb : texture(karte, (wp.xz - BX.xy) / BX.zw).rgb), m = stoff2(l, u, n * (1. - geh)), r = rel(l, u), c; float hell = clamp(pow(max(dot(av, vec3(.3, .59, .11)) / .12, 0.), .3), .8, 1.2);
	if (geh > .5) { c = vec3(.27, .255, .235) * m * hell * mulde(l, u, tk); c = mix(c, vec3(.36, .35, .33) * mix(vec3(1.), stoff(PUTZ, wp.xz), .8), step(.93, ax)); c *= 1. - .45 * smoothstep(.918, .93, ax) * (1. - smoothstep(.93, .942, ax)); al = .97; }
	else { float flick = step(.86, h21(floor(vec2(rd.y / 6., rd.x * 1.5 + 2.)))) * step(ax, .88) * (1. - smoothstep(30., 60., d)), abr = .8 + .2 * smoothstep(.35, .6, n3(vec3(wp.xz * 2.3, 5.)));
		float riss = abs(n3(vec3(wp.xz * .55, 11.)) + .12 * n3(vec3(wp.xz * 5., 2.)) - .56), rm = smoothstep(.55, .7, n3(vec3(wp.xz * .06, 21.))) * (1. - smoothstep(25., 60., d)); c = GRAU * mix(vec3(1.), m, 1.35) * hell * (.88 + .24 * n); c *= 1. - .3 * flick; c *= 1. - .6 * rm * (1. - smoothstep(.008, .016, riss)); c *= 1. + .12 * smoothstep(.22, .0, abs(ax - .5)); c *= 1. - .3 * smoothstep(.9, 1., ax); al = .97;
		float wr = abr * clamp(m.g, .7, 1.2); if (t < 2.5 && t > .5) c = mix(c, vec3(.66), (1. - smoothstep(.014, .02, ax)) * step(.5, fract(rd.y / 9.)) * wr); if (t < 1.5) c = mix(c, vec3(.66), smoothstep(.925, .932, ax) * (1. - smoothstep(.955, .962, ax)) * wr); }
	al *= (1. - smoothstep(60., 170., d)) * (1. - smoothstep(.93, 1., ax) * (1. - geh) * .7);
	vec2 na = nass(wp.xz); na.y *= 1. - .8 * geh; c *= 1. - na.x * mix(.38, .6, na.y);
	EMISSION = c * laterne(wp, vec3(0., 1., 0.)) + spiegelung(wp, normalize(wp - CAMERA_POSITION_WORLD), na) * al + scannen(wp, vec3(0., 1., 0.)); ALBEDO = c; ALPHA = al; ROUGHNESS = mix(clamp(r.z, .55, .95), mix(.34, .05, na.y), na.x); SPECULAR = mix(.35, .55, na.x); NORMAL = kipp(NORMAL, vec3(1., 0., 0.), vec3(0., 0., -1.), r.xy * (1. - .5 * step(.93, ax)) * (1. - .75 * na.x) * (1. - na.y), VIEW_MATRIX);
	if (na.y > .1 && d < 30.) NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(ringe(wp.xz, .35 * na.y), 0.)).xyz);
}
