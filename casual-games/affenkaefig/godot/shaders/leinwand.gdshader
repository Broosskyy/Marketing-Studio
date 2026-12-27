shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "common.gdshaderinc"
uniform float s = 0.; uniform vec2 r = vec2(6., 7.8);
void fragment() { vec2 v = vec2(UV.x, 1. - UV.y), g = v * r * 5., i = (floor(g) + .5) / r / 5., p = (i - .5) * r / min(r.x, r.y); float b = beat, k = beatk(b), m = mod(floor(b / 8.) + s, 5.), f = 0., e = 0.;
	if (m < 1.) { f = step(.5, fract(length(p) * 3. - b * .5)); e = step(.92, fract(length(p) * 3. - b * .5)); }
	else if (m < 2.) { float c = floor(i.x * 9.); f = step(i.y, .15 + .8 * h21(vec2(c, floor(b * 2.))) * (.45 + .55 * k)); e = step(.75, i.y) * f; }
	else if (m < 3.) { f = step(.55, fract((p.x + p.y * sign(p.x)) * 2. - b)); e = step(.5, fract(b * .5)) * step(abs(p.x), .12); }
	else if (m < 4.) { float a = atan(p.x, p.y) / 6.283; f = step(.5, fract(a * 10. + b * .25 + (length(p) > .45 ? .5 : 0.))); e = smoothstep(.12 + .1 * k, .1 + .1 * k, length(p)); }
	else { f = step(.5, fract(p.x * 5.)) * (.4 + .6 * k); e = step(.94, fract(i.y * 2. - b * .5)); }
	vec3 c = mix(vec3(.03, .004, .006), vec3(1.5, .05, .05), f); c = mix(c, mod(floor(b / 4.) + s, 2.) < 1. ? vec3(2.1, 1.35, .1) : vec3(1.9, 1.8, 1.6), e); vec2 q = fract(g) - .5; ALBEDO = c * smoothstep(.5, .3, max(abs(q.x), abs(q.y))) * (.55 + .7 * k); }
