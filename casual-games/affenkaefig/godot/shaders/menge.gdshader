shader_type spatial;
#include "form.gdshaderinc"
uniform vec2 schulter = vec2(.43, 1.5); uniform float haupt = 1.76; uniform vec2 grenze = vec2(-1., 1e5); uniform sampler2DArray lagen : filter_linear_mipmap;
varying flat vec4 ic;
void vertex() {
	ic = INSTANCE_CUSTOM; float ph = ic.y, b = beat + ph * .14, k = abs(sin(3.14159 * b)), hoch = ic.z, w = COLOR.r, f = COLOR.g; vec3 v = VERTEX, n = NORMAL; float s = sign(v.x + 1e-4);
	float a = w * (hoch > .5 ? (fract(ph * 5.) < .4 && s > 0. ? .3 + .2 * k : 2.42 + .3 * k + .16 * sin(3.14159 * beat * .5 + ph * 6.)) : .35 + .5 * sin(3.14159 * b + s * 1.5)); if (hoch < .5) { float u = -w * (.9 + .5 * k); vec2 q = v.yz - vec2(schulter.y, 0.); v.yz = vec2(schulter.y, 0.) + vec2(q.x * cos(u) - q.y * sin(u), q.x * sin(u) + q.y * cos(u)); a *= .3; }
	vec2 p = vec2(abs(v.x) - schulter.x, v.y - schulter.y); p = vec2(p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a)); v.xy = mix(v.xy, vec2((p.x + schulter.x) * s, p.y + schulter.y), step(.01, w)); n.xy = vec2(n.x * cos(a * s) - n.y * sin(a * s), n.x * sin(a * s) + n.y * cos(a * s));
	float dr = .35 * sin(3.14159 * b * .5 + ph * 6.) * (1. - COLOR.a); v.xz = mat2(vec2(cos(dr), sin(dr)), vec2(-sin(dr), cos(dr))) * v.xz; v.yz += COLOR.b * vec2(0., .07 * k); v.y += k * (.06 + ph * .3) * step(.35, ph) ; v.x += sin(3.14159 * b * .5) * .06 * smoothstep(.2, 1.4, v.y);
	VERTEX = v * smoothstep(1.2, 2.0, distance(MODEL_MATRIX[3].xyz + vec3(0., 1.2, 0.), CAMERA_POSITION_WORLD)); float weit = distance(MODEL_MATRIX[3].xz, g_pl.xz); VERTEX *= step(grenze.x, weit) * step(weit, grenze.y - .001); NORMAL = n; lp = VERTEX;
}
void fragment() {
	vec3 c = texture(lagen, vec3(UV, floor(ic.x + .5))).rgb; float ao = texture(relief, UV).z; vec3 em = vec3(0.); ALBEDO = c * (.35 + .65 * ao); ROUGHNESS = .8; SPECULAR = .3; rand(NORMAL, VIEW, .8, em); EMISSION = em + c * abend(NORMAL, VERTEX, INV_VIEW_MATRIX) * 1.8 + step(.5, ic.w) * step(2.25, lp.y) * mix(vec3(.1, 2., 2.4), vec3(2.4, .4, .1), step(.5, fract(ic.y * 7.))) * min(night + .1, 1.);
}
