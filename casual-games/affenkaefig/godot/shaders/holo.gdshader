shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_back;
// Riesiges Hologramm: tanzt mit den gebackenen Taenzen wie das Publikum, dazu Zeilen, Rand und Bildstoerungen
#include "common.gdshaderinc"
uniform sampler2D tanz : filter_nearest, repeat_disable; uniform sampler2D bild : source_color; uniform vec3 a = vec3(.1, .9, 1.); uniform vec3 b = vec3(1., .12, .75);
varying vec3 p;
void vertex() { float t = mod(floor(beat / 16.), 5.); t = t < 1. ? 4. : t < 2. ? 1. : t < 3. ? 5. : t < 4. ? 8. : 10.; int f = int(fract(beat * .25) * 64.) * 3, z = int(t + .5) * 11; ivec2 k = ivec2(CUSTOM0.xy * 255. + .5); mat4 A; float w = CUSTOM0.z; vec4 r[3];
	for (int i = 0; i < 3; i++) r[i] = mix(texelFetch(tanz, ivec2(f + i, z + k.y), 0), texelFetch(tanz, ivec2(f + i, z + k.x), 0), w);
	vec4 v = vec4(VERTEX, 1.); vec3 n = NORMAL; VERTEX = vec3(dot(r[0], v), dot(r[1], v), dot(r[2], v)); NORMAL = vec3(dot(r[0].xyz, n), dot(r[1].xyz, n), dot(r[2].xyz, n)); p = VERTEX;
	float g = step(.93, h21(vec2(floor(TIME * 9.), floor(VERTEX.y * 5.)))); VERTEX.x += g * .12 * (h21(vec2(floor(TIME * 20.), 4.)) - .5); }
void fragment() { float l = dot(texture(bild, UV).rgb, vec3(.4, .5, .1)), fr = pow(max(1. - abs(dot(NORMAL, VIEW)), 0.), 1.6), ze = .62 + .38 * smoothstep(.3, .6, abs(fract(p.y * 26. - TIME * 1.4) - .5) * 2.), ba = smoothstep(.0, .06, abs(fract(p.y * .28 - TIME * .23) - .5));
	vec3 c = mix(a, b, clamp(p.y * .5 + .15 * sin(TIME * .7), 0., 1.)); ALBEDO = c * (.12 + 1.1 * sqrt(l) + 1.5 * fr) * ze * (.65 + .6 * beatk(beat)) * mix(1.7, 1., ba) * (.93 + .07 * sin(TIME * 47.)) * smoothstep(.45, 1., night) * .62; }
