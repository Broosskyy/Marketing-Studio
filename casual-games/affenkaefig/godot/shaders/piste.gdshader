shader_type spatial;
#include "common.gdshaderinc"
uniform float b = 6.;
varying vec2 q; varying float k;
void vertex() { q = UV; k = COLOR.r; }
void fragment() { float a = abs(q.x), w = fwidth(q.x) + .001, n = fbm(vec3(q * 3., 2.)), f = h21(floor(q * 26.)); vec3 c = vec3(.052, .054, .06) * (.8 + .4 * n) + (f - .5) * .014; float r = .72;
	float g = exp(-pow(max((a - b * .11) / .34, 0.), 2.)) * (.35 + .65 * k) * (.6 + .4 * n); c *= 1. - .6 * g; r -= .25 * g;
	c = mix(c, vec3(.7), smoothstep(w, -w, abs(a - b * .5 + .12) - .06)); 
	float rand = smoothstep(-w, w, a - b * .5); vec3 e = mix(vec3(.2, .21, .2), mix(vec3(.62, .012, .02), vec3(.75), step(.5, fract(q.y * .5))), step(.22, k)); c = mix(c, e, rand); r = mix(r, .5, rand);
	float s = step(q.y, 1.8) * (1. - rand); c = mix(c, vec3(mod(floor(q.x / .6 + 60.) + floor(q.y / .6), 2.) < 1. ? .75 : .02), s);
	ALBEDO = c; ROUGHNESS = r; SPECULAR = .4; }
