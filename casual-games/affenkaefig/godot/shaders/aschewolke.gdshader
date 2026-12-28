shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_back;
// Eruptionssaeule: quellende Wolken, unten von der Glut beleuchtet, innen Blitze. UV.y ist die Hoehe 0..1
#include "common.gdshaderinc"
uniform float kraft = 0.; uniform vec3 dunst = vec3(.5); uniform float strom = 0.;
varying vec3 q; varying float hoehe; varying float bl;
void vertex() { hoehe = UV.y; vec3 p = VERTEX; float r = length(p.xz); vec3 d = vec3(p.x, 0., p.z) / max(r, 1.); vec3 o = p * .0031 - vec3(0., TIME * .07, 0.); float n = n3(o * 1.3) - .5, m = n3(o * 3.1 + 5.) - .5, l = n3(o * 6.5 + 9.) - .5; float e = 1. - smoothstep(250., 800., r), g = n3(o * .55 + 2.) - .5; /* aussen ist das Netz grob: nur noch breite Wellen, sonst stehen Zacken heraus */ p += NORMAL * (mix(g * 1.3 + n * .35, n * 1.5, e) + (m * .8 + l * .2) * e) * (120. + r * .14); p.xz *= smoothstep(0., .25, kraft); p.y *= smoothstep(0., .7, kraft); q = p; bl = step(.93, h21(vec2(floor(TIME * 5.), 3.))) * smoothstep(.35, .0, abs(hoehe - h21(vec2(floor(TIME * 1.3), 1.)))); VERTEX = p; }
void fragment() { vec3 d = normalize(vec3(q.x, 0., q.z) + 1e-3), p = q * .0031 - vec3(0., TIME * .07, 0.); float a = n3(p * 3.1 + 5.), b = n3(p * 6.5 + 9.), c = n3(p * 17. + 9.), n = a * .5 + b * .32 + c * .18, rand = pow(clamp(dot(NORMAL, VIEW), 0., 1.), .6), tag = 1. - min(night, 1.);
	vec3 s = normalize(vec3(-.6, .55, .4)), w = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).xyz); float l = .35 + .65 * clamp(dot(w, s) * .6 + .4 + (n - .5) * 1.5, 0., 1.); vec3 f = mix(vec3(.028, .024, .028), mix(vec3(.05, .04, .038), vec3(.4, .34, .31), l * l), .25 + .75 * tag) * (.45 + 1.1 * n);
	float g = exp(-hoehe * 5.) + .35 * exp(-hoehe * 1.6) * smoothstep(.45, .8, n); f += vec3(3.2, .62, .08) * g * smoothstep(.62, .3, n) * 1.6 + vec3(.9, .16, .03) * exp(-hoehe * 3.) * .5; f += bl * vec3(1.4, 1.2, 2.2) * smoothstep(.35, .7, b);
	ALBEDO = mix(f * (.55 + .45 * rand), dunst, .3 * tag); }
