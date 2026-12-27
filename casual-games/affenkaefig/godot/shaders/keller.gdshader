shader_type spatial;
#include "common.gdshaderinc"
#include "stoff.gdshaderinc"
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; wn = NORMAL; }
void fragment() {
	vec3 n = normalize(wn), g = pow(abs(n), vec3(4.)); g /= g.x + g.y + g.z; vec3 a = stoff(STEIN, wp.zy / 3.1) * g.x + stoff(SCHOTTER, wp.xz / 2.6) * g.y + stoff(STEIN, wp.xy / 3.1) * g.z, r = rel(STEIN, wp.zy / 3.1) * g.x + rel(SCHOTTER, wp.xz / 2.6) * g.y + rel(STEIN, wp.xy / 3.1) * g.z;
	float v = n3(wp * .6), sp = n3(wp * vec3(1.3, .5, 1.3) + 4.), ri = 1. - smoothstep(.0, .045, abs(n3(wp * vec3(.45, .45, .45) + n3(wp * 2.3) * .5 + 9.) - .5)); vec3 c = mix(vec3(.17, .16, .165), vec3(.30, .26, .23), v) * mix(vec3(1.), a, .75); c *= .7 + .6 * sp; float na = smoothstep(.62, .78, n3(vec3(wp.xz * .35, 2.))) * step(.6, n.y);
	vec3 t = normalize(vec3(-n.z, 1e-3, n.x) + vec3(1e-3, 0., 0.)); ALBEDO = c * (1. - .5 * na); ROUGHNESS = mix(.85, .3, na); SPECULAR = .5; NORMAL = kipp(NORMAL, t, normalize(cross(n, t)), r.xy * (1. - na) * 1.3, VIEW_MATRIX);
	EMISSION = vec3(1.6, .28, .03) * ri * smoothstep(1.6, .2, wp.y + 46.) * smoothstep(.45, .7, n3(vec3(wp.xz * .1, 5.))) * (.6 + .7 * beatk(beat)) + c * .05;
}
