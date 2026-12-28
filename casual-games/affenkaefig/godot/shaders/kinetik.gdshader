shader_type spatial;
render_mode unshaded, shadows_disabled;
// Hallenlicht aus einem Guss: Kugeln (Art 0) an Seilen (Art 2) wogen im Takt, Boegen (Art 1) laufen als Lauflicht durch die Halle
#include "common.gdshaderinc"
varying flat vec4 q; varying flat float k; varying vec3 n;
float muster(vec2 p, float m, float b) { return m < 1. ? sin(p.x * 5. + b * .785) : m < 2. ? sin(length(p * vec2(1.4, 1.)) * 6. - b * 1.571) : m < 3. ? cos(p.x * 9.) * cos(p.y * 7.) * cos(b * .785) : abs(p.x) * 2. - 1. + sin(p.y * 4. + b * .785) * .5; }
float hoehe(vec2 p, float b) { float t = b / 16., m = mod(floor(t), 4.); return 5.7 + 1.05 * clamp(mix(muster(p, mod(m + 3., 4.), b), muster(p, m, b), smoothstep(0., .1, fract(t))), -1., 1.); }
void vertex() { q = INSTANCE_CUSTOM; n = NORMAL; k = beatk(beat);
	if (q.z < .5) VERTEX.y += hoehe(q.xy, beat); else if (q.z > 1.5 && VERTEX.y < .5) VERTEX.y = hoehe(q.xy, beat); }
void fragment() { float b4 = mod(floor(beat / 8.), 4.); vec3 rot = vec3(2.6, .1, .05), gold = vec3(2.4, 1.1, .08), kalt = vec3(.25, .9, 2.4), weiss = vec3(2., 1.8, 1.5);
	if (q.z > 1.5) ALBEDO = vec3(.03);
	else if (q.z > .5) { float l = fract(q.x * 2. - beat * .25 + q.y * .5), a = smoothstep(.55, 1., l); vec3 c = b4 < 2. ? mix(rot, gold, step(.5, fract(q.y * 2.))) : mix(rot, weiss, step(.5, fract(beat * .125 + q.y))); ALBEDO = c * (.08 + 1.1 * a + .5 * k * step(.5, fract(q.y * 2. + floor(beat) * .5))); }
	else { float w = .5 + .5 * sin(q.x * 4. - q.y * 3. + beat * .5); vec3 c = mix(rot, b4 < 1. ? gold : b4 < 2. ? weiss : b4 < 3. ? kalt : gold, w); ALBEDO = c * (.35 + .9 * k * step(.4, fract(q.w * 7. + floor(beat) * .37))) * (.3 + .75 * pow(abs(dot(NORMAL, VIEW)), 1.6)); } }
