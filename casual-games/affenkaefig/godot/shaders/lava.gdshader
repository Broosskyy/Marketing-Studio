shader_type spatial;
render_mode shadows_disabled;
// Gluehende Lava: dunkle Kruste treibt auf hellem Fluss. Riesen, Krater und See benutzen sie
#include "common.gdshaderinc"
instance uniform float glut = 1.; instance uniform float mass = 1.;
varying vec3 q;
void vertex() { q = VERTEX * mass; }
void fragment() { vec3 p = q + vec3(0., -TIME * .12, 0.); p += .35 * vec3(n3(p * 1.7 + TIME * .1), n3(p * 1.7 + 7.), n3(p * 1.7 + 13.)); float a = n3(p * 2.1), b = n3(p * 5.3 + 3.), r = 1. - abs(a * 2. - 1.), k = smoothstep(.55, .98, r * .8 + b * .3), f = pow(clamp(dot(NORMAL, VIEW), 0., 1.), .5);
	vec3 h = mix(vec3(.55, .035, .004), vec3(3.4, .75, .06), k); h = mix(h, vec3(7., 3.6, .7), smoothstep(.75, 1., k)); ALBEDO = vec3(.02); ROUGHNESS = .8; EMISSION = h * glut * (.55 + .45 * f) * (.85 + .3 * beatk(beat)); }
