shader_type spatial;
#include "common.gdshaderinc"
// Regalfronten: 0 Packungen, 1 Flaschen, 3 Brot, 4 Kuehlregal mit Glas
varying vec2 q; varying flat vec2 a; varying flat float r;
void vertex() { q = UV; a = UV2; r = COLOR.r; }
vec3 bunt(float h) { vec3 c = .5 + .5 * cos(6.283 * (h + vec3(0., .33, .67))); return mix(c, vec3(dot(c, vec3(.33))), .42) * (.55 + .6 * fract(h * 17.)); }
void fragment() {
	float hh = (a.y - .14) / 5., reihe = floor(q.y / hh), v = fract(q.y / hh), art = a.x, br = art == 1. ? .115 : art == 3. ? .34 : art == 4. ? .17 : .16 + .1 * h21(vec2(reihe, r * 50.)); float i = floor(q.x / br), u = fract(q.x / br), gruppe = floor(i / (3. + floor(h21(vec2(reihe, r)) * 4.))), h = h21(vec2(gruppe + r * 91., reihe + 3.)); vec3 c; float ro = .45, da = 1., hoch = .62 + .28 * h21(vec2(gruppe, reihe + r * 7.));
	float x = abs(u - .5) * 2.;
	if (art == 1.) { float hals = mix(.78, .26, smoothstep(.55, .72, v / .92)); da = step(x, hals) * step(v, .92); c = h < .3 ? vec3(.05, .16, .05) : h < .6 ? vec3(.2, .08, .02) : h < .8 ? vec3(.35, .5, .6) : bunt(h) * .8; float et = step(.18, v) * step(v, .44); c = mix(c, bunt(h * 3.1) * 1.1, et); c = mix(c, vec3(.8), et * step(.28, v) * step(v, .33)); c = mix(c, vec3(.7, .1, .05), step(.86, v)); ro = .12; c *= .55 + .6 * (1. - x * x); }
	else if (art == 3.) { vec2 p = vec2((u - .5) * 2., (v - .34) * 2.6); float d = length(p * vec2(.95, 1.)); da = step(d, .92); float k = sin(p.x * 9. + p.y * 3.); c = mix(vec3(.5, .24, .07), vec3(.75, .48, .2), smoothstep(-.2, .9, p.y + .3 * k)) * (.7 + .4 * h); c *= 1. - .5 * d * d * .6; ro = .7; }
	else { da = step(x, .93) * step(v, hoch); c = bunt(h); float t = v / hoch; vec3 z = bunt(h * 5.3 + .2); c = mix(c, z, step(.35, t) * step(t, .72) * step(.5, fract(h * 13.))); c = mix(c, vec3(.88), step(abs(t - .55), .07 + .05 * fract(h * 29.)) * step(x, .7)); c = mix(c, z * 1.2, step(length(vec2((u - .5) * br, (t - .28) * hh * hoch)), .032)); c *= .82 + .25 * (1. - x); }
	c = mix(vec3(.012), c, da); float leiste = step(v, .09); c = mix(c, vec3(.75), leiste); c = mix(c, vec3(.8, .55, .02), leiste * step(fract(q.x / .42), .3)); c *= mix(.45, 1., smoothstep(1., .55, v)); 
	ALBEDO = c; ROUGHNESS = ro; SPECULAR = .5; EMISSION = c * .16;
	if (art == 4.) { float g = fract(q.x / 1.1); EMISSION = c * vec3(.55, .7, .85); if (abs(g - .5) > .475) { ALBEDO = vec3(.6); EMISSION = vec3(0.); } ROUGHNESS = .08; }
}
