shader_type spatial;
render_mode blend_mix, depth_draw_never;
#include "common.gdshaderinc"
uniform vec2 h = vec2(80., 18.);
varying vec2 q;
void vertex() { q = UV; }
void fragment() { float n = fbm(vec3(q * .22, 3.)), m = fbm(vec3(q * 1.3, 8.)), e = min(h.x - abs(q.x), h.y - abs(q.y)), p = smoothstep(.36, .62, n) , l = smoothstep(.22, .16, abs(e - .5)) * step(.35, fract((q.x + q.y) * .12));
	ALBEDO = mix(mix(vec3(.05, .052, .055), vec3(.03, .035, .042), p), vec3(.78, .55, .03), l); ROUGHNESS = mix(mix(.42 + .2 * m, .04, p), .6, l); METALLIC = mix(0., .25, p) * (1. - l); SPECULAR = .6; ALPHA = mix(mix(.55, .86, p), .95, l) * smoothstep(0., .4, e);
	float t = TIME * .5; NORMAL_MAP = vec3(.5 + (n3(vec3(q * 1.6 + t, t)) - .5) * .05 * p, .5 + (n3(vec3(q * 1.6 - t, t + 4.)) - .5) * .05 * p, 1.); }
