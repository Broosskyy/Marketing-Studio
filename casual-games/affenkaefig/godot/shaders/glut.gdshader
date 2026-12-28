shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform, fog_disabled;
// Ascheflocken und Funken um die Kamera, dasselbe Netz wie der Regen
#include "common.gdshaderinc"
uniform float menge = 0.;
varying float al; varying vec2 q; varying flat float heiss;
void vertex() { vec3 z = CUSTOM0.xyz, k = CAMERA_POSITION_WORLD, B = vec3(34., 18., 34.), w; q = VERTEX.xy; heiss = step(.62, z.y * .7 + z.x * .3); vec3 v = vec3(1.4, mix(-.7 - z.y, .5 + z.x, heiss), .9); w = (fract(z + (v * TIME + .5 * vec3(sin(TIME * .9 + z.x * 40.), 0., cos(TIME * .7 + z.y * 40.)) - k) / B) - .5) * B + k; float l = distance(w, k); al = step(z.z, menge) * smoothstep(.8, 2., l) * smoothstep(17., 10., l);
	float s = mix(.022 + .03 * z.x, .014 + .016 * z.x, heiss); vec4 m = VIEW_MATRIX * vec4(w, 1.); float a = TIME * (z.x - .5) * 6.; VERTEX = m.xyz + vec3(mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * VERTEX.xy * s, 0.); if (al < .01 || CUSTOM0.w > .5) VERTEX = vec3(0., 0., 99.); }
void fragment() { float d = length(q); ALBEDO = mix(vec3(.17, .15, .15), vec3(5., 1.5, .25), heiss); ALPHA = al * smoothstep(1., .3, d) * mix(.75, 1., heiss); }
