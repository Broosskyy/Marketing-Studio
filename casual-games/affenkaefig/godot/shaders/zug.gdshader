shader_type spatial;
render_mode cull_disabled;
#include "common.gdshaderinc"
uniform float lang = 10.;
varying vec3 lp; varying vec3 ln;
void vertex() { lp = VERTEX; ln = NORMAL; }
float kasten(vec2 p, vec2 h, float r, float e) { vec2 q = abs(p) - h + r; return 1. - smoothstep(-e, e, length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r); }
void fragment() {
	float d = length(VERTEX), e = clamp(d * .0011, .004, .08), seite = smoothstep(.4, .7, abs(ln.x)), nase = smoothstep(.02, .1, UV.y); vec3 c = vec3(.50, .018, .022); float gl = 0.;
	c = mix(c, vec3(.75), (1. - smoothstep(.05, .05 + e, abs(lp.y - 1.52))) * seite); c = mix(c, vec3(.22, .23, .25), smoothstep(3.28, 3.28 + e, lp.y) * (1. - seite * .6)); c = mix(c, vec3(.03), 1. - smoothstep(.98, .98 + e, lp.y));
	float zf = lp.z / 1.72, zi = floor(zf + .5); bool tuer = abs(abs(zi) - 3.) < .5; vec2 q = vec2((zf - zi) * 1.72, lp.y - 2.35);
	if (tuer) { float t = kasten(vec2(q.x, lp.y - 2.05), vec2(.72, 1.02), .06, e) * seite; c = mix(c, vec3(.62, .62, .6), t); gl = max(kasten(vec2(abs(q.x) - .34, lp.y - 2.35), vec2(.23, .55), .06, e) * seite, 0.); c *= 1. - .8 * (1. - smoothstep(.008, .008 + e, abs(q.x))) * t; }
	else gl = kasten(q, vec2(.72, .47), .1, e) * seite;
	gl *= 1. - nase; gl = max(gl, smoothstep(.25, .3, UV.y) * smoothstep(1.95, 1.95 + e, lp.y) * (1. - smoothstep(2.9, 2.9 + e, lp.y)));
	vec3 em = vec3(1., .85, .6) * gl * min(night, 1.) * .9 * seite; c = mix(c, vec3(.015, .02, .025), gl);
	vec3 vw = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.)).xyz), nw = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).xyz), rf = reflect(vw, nw); float fr = pow(max(1. - clamp(dot(NORMAL, VIEW), 0., 1.), 0.), 4.);
	em += mix(vec3(.07, .065, .06), mix(vec3(.7, .76, .82), vec3(.2, .36, .62), smoothstep(.05, .7, rf.y)), smoothstep(-.04, .1, rf.y)) * max(.03, 1. - night) * mix(.03 + .3 * fr, .14 + .6 * fr, gl); ALBEDO = c; ROUGHNESS = mix(.35, .05, gl); SPECULAR = .5; EMISSION = em;
}
