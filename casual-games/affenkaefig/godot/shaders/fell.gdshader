shader_type spatial;
render_mode shadows_disabled;
#include "ding.gdshaderinc"
instance uniform vec3 fell = vec3(.1); instance uniform vec3 haut = vec3(.5); instance uniform float gold = 0.;
void vertex() { lp = VERTEX; float s = COLOR.a; vec3 f = normalize(NORMAL + vec3(sin(TIME * 2. + VERTEX.y * 4.) * .12, -.75 * s, -.12)); VERTEX += f * s * .085 * (1. - .55 * smoothstep(1.85, 2.05, VERTEX.y) * step(.1, VERTEX.z)); }
void fragment() { float s = COLOR.a; vec3 q = lp * 50. + 2.2 * vec3(n3(lp * 11.), n3(lp * 11. + 7.), n3(lp * 11. + 13.)), i = floor(q); float h = h31(i), d = length(fract(q) - .5 - .25 * (vec3(h31(i + 1.), h31(i + 2.), h31(i + 3.)) - .5)); if (d > .62 * (1. - s * .85) * (.55 + .6 * h)) discard;
	vec3 em = vec3(.54, .29, 0.) * gold * .7; ALBEDO = mix(lin(fell), lin(haut), COLOR.r * .5) * vec3(1.2, 1.9, 2.3) * (.35 + .65 * COLOR.g) * (.38 + 1.05 * s) * (.8 + .4 * h); ROUGHNESS = .8; SPECULAR = .3; rand(NORMAL, VIEW, 1.5 * (.3 + .7 * s), em); EMISSION = em + ALBEDO * abend(NORMAL, VERTEX, INV_VIEW_MATRIX) * 2.2; }
