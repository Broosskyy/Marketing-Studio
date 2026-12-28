shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform, fog_disabled;
// Regen um die Kamera: Tropfenstriche (CUSTOM0.w 0) und Ringe am Boden (1); CUSTOM0.xyz ist der Zufall je Tropfen
#include "common.gdshaderinc"
global uniform vec4 wetter;
varying float al; varying vec2 q; varying flat float art;
void vertex() { vec3 z = CUSTOM0.xyz, k = CAMERA_POSITION_WORLD, w; art = CUSTOM0.w; q = VERTEX.xy; al = step(z.x * .98 + .01, wetter.y);
	if (art < .5) { vec3 B = vec3(20., 14., 20.), v = vec3(1.6, -13. - z.y * 4., .7); w = (fract(z + (v * TIME - k) / B) - .5) * B + k; vec3 d = normalize(v), s = normalize(cross(d, w - k + vec3(1e-3))); float l = distance(w, k); w += d * VERTEX.y * .38 + s * VERTEX.x * (.004 + l * .0007); al *= smoothstep(.6, 2., l) * smoothstep(10., 6., l) * .34; }
	else { float t = TIME * 1.8 + z.y * 7., f = fract(t), n = floor(t); vec2 p = fract(z.xz + vec2(h21(vec2(n, z.x * 91.)), h21(vec2(z.z * 77., n)))), g = (fract(p - k.xz / 18.) - .5) * 18. + k.xz; w = vec3(g.x, hgt(g) + .045, g.y); w.xz += VERTEX.xy * (.03 + .13 * f); al *= (1. - f) * .5 * smoothstep(9., 5., distance(g, k.xz)); }
	if (al < .003) w = k - vec3(0., 50., 0.); VERTEX = (VIEW_MATRIX * vec4(w, 1.)).xyz; }
void fragment() { float r = length(q), a = art < .5 ? 1. - abs(q.y) : smoothstep(.55, .85, r) * smoothstep(1., .9, r); ALBEDO = mix(vec3(.72, .78, .86), vec3(.55, .6, .8), min(night, 1.)) + wetter.z; ALPHA = al * a; }
