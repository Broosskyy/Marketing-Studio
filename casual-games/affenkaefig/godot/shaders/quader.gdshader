shader_type spatial;
render_mode cull_back;
#include "ding.gdshaderinc"
#include "stoff.gdshaderinc"
varying vec3 wn; varying flat float art; varying flat vec2 rl;
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.)).xyz; art = floor(COLOR.a * 8. + .5); rl = UV2; lp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() {
	float d = length(VERTEX), nr = 1. - smoothstep(20., 80., d), ro = rl.x, me = step(rl.x, .45) * .35; vec3 c = lin(COLOR.rgb), n = NORMAL, em = vec3(0.), T = normalize(vec3(-wn.z, 1e-4, wn.x) + vec3(1e-3, 0., 0.)), B = normalize(cross(wn, T)); float v = n3(lp * .9), f = n3(lp * 7.); vec2 re = vec2(0.);
	if (art == 1.) { float r = fract(UV.x * 3.2); re.x = (smoothstep(0., .2, r) - smoothstep(.5, .7, r) - .5) * .6 * nr; c *= .86 + .2 * v; c *= 1. - .25 * smoothstep(.55, .9, n3(vec3(lp.x * 2.5, lp.y * .25, lp.z * 2.5))); me = .2; }
	else if (art == 2.) { vec2 u = abs(wn.y) > .6 ? lp.xz : vec2(dot(lp.xz, vec2(wn.z, -wn.x)), lp.y); c *= mix(vec3(1.), stoff(PUTZ, u / 2.), .85) * (.75 + .5 * v); re = rel(PUTZ, u / 2.).xy * .8; vec2 q = abs(fract(u / 4.) - .5); c *= 1. - .35 * smoothstep(.495, .5, max(q.x, q.y)) * nr; }
	else if (art == 3.) { c *= (.7 + .5 * n3(vec3(UV.x * 24., UV.y * 1.3, 3.))) * (1. - .5 * smoothstep(.46, .5, abs(fract(UV.x * 5.) - .5)) * nr); }
	else if (art == 4.) { c = mix(vec3(.02), vec3(.75, .45, .02), step(.5, fract((UV.x + UV.y) * 1.6))) * (.8 + .3 * f); }
	else if (art == 5.) { vec2 q = abs(fract(vec2(UV.x + UV.y, UV.x - UV.y) * 7.) - .5); if (d < 45. && max(q.x, q.y) < .43) discard; }
	else c *= .88 + .2 * v;
	if (abs(rl.y) > .01) em = c * (rl.y < 0. ? -rl.y * (.25 + beatk(beat)) : rl.y);
	vec3 vw = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.)).xyz), rf = reflect(vw, normalize(wn)); float fr = pow(1. - clamp(dot(n, VIEW), 0., 1.), 5.), gl = (1. - ro) * (1. - ro) * (art == 2. ? .12 : 1.); em += mix(vec3(.08), mix(vec3(.6, .66, .72), vec3(.2, .35, .6), smoothstep(.0, .7, rf.y)), smoothstep(-.05, .1, rf.y)) * max(.04, 1. - night) * gl * (.05 + .6 * fr + me * c * 1.5);
	ALBEDO = c; ROUGHNESS = clamp(ro + (f - .5) * .15, .05, 1.); METALLIC = me; SPECULAR = .4; EMISSION = em + c * abend(n, VERTEX, INV_VIEW_MATRIX) * 1.2; NORMAL = kipp(n, T, B, re, VIEW_MATRIX);
}
