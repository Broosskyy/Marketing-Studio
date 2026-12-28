shader_type spatial;
render_mode shadows_disabled, cull_disabled;
#include "form.gdshaderinc"
instance uniform float gold = 0.;
void vertex() { lp = VERTEX; float s = COLOR.a, l = COLOR.r * (.75 + .5 * n3(VERTEX * 14.)); vec3 f = normalize(NORMAL + vec3(sin(TIME * 2. + VERTEX.y * 4.) * .10, -.7 * s, -.25 * s)); f = normalize(f + vec3(0., 1.4 * gold, -.3 * gold)); VERTEX += f * s * .036 * l * (1. + gold * (1.5 + .5 * sin(TIME * 23. + VERTEX.x * 40.))); }
void fragment() { float s = COLOR.a; vec3 q = lp * 105. + 2.6 * vec3(n3(lp * 17.), n3(lp * 17. + 7.), n3(lp * 17. + 13.)), i = floor(q); float h = h31(i), d = length(fract(q) - .5 - .25 * (vec3(h31(i + 1.), h31(i + 2.), h31(i + 3.)) - .5)); if (d > .64 * (1. - s * .8) * (.55 + .6 * h) || COLOR.r < .08) discard;
	vec3 em = vec3(1., .5, .04) * gold * (.25 + .6 * s), c = mix(texture(farbe, UV).rgb, vec3(1., .66, .1), gold * .9) * (.45 + 1.15 * s) * (.8 + .45 * h); float ao = texture(relief, UV).z; ALBEDO = c * (.4 + .6 * ao); ROUGHNESS = .75; SPECULAR = .25; rand(NORMAL, VIEW, .9 * s * ao, em); EMISSION = em + c * abend(NORMAL, VERTEX, INV_VIEW_MATRIX) * 1.5; }
