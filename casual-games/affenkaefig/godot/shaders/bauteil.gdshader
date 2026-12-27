shader_type spatial;
#include "common.gdshaderinc"
uniform float block = 0.;
varying vec3 lp; varying vec3 ln;
void vertex() { lp = VERTEX; ln = NORMAL; }
void fragment() {
	vec3 a = abs(ln); vec2 q = a.y > .6 ? lp.xz : a.x > .6 ? lp.zy : lp.xy; float d = length(VERTEX), nr = 1. - smoothstep(15., 60., d); vec3 c;
	if (block > .5) { vec2 p = floor((q + 1.5) * 16. / 3.); float h = h21(p + floor(ln.xy * 3.)), rand2 = floor(1.5 + 1.5 * h21(vec2(p.x, 3.))); bool gras = ln.y > .6 || (a.y < .6 && p.y > 15. - rand2); c = gras ? mix(vec3(.09, .22, .035), vec3(.17, .34, .06), h) : mix(vec3(.17, .09, .045), vec3(.29, .17, .09), h); }
	else { float b = q.y * 4., i = floor(b), f = fract(b), h = h21(vec2(i, 2.)); c = mix(vec3(.36, .21, .10), vec3(.55, .35, .18), h) * (.8 + .4 * n3(vec3(q.x * 1.5 + h * 9., q.y * 26., h))); c *= mix(1., .45 + .55 * smoothstep(.0, .07, min(f, 1. - f)), nr); vec2 r = 1.5 - abs(q); float k = step(min(r.x, r.y), .16); c = mix(c, vec3(.42, .27, .14) * (.85 + .3 * n3(vec3(q * 9., 1.))), k); c = mix(c, vec3(.5), step(length(r - .08), .035) * nr); }
	ALBEDO = c; ROUGHNESS = .85; SPECULAR = .25;
}
