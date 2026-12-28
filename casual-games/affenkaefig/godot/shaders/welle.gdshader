shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Druckwelle als Wand, die nach aussen laeuft: Radius 1, folgt dem Boden
#include "common.gdshaderinc"
instance uniform vec3 ton = vec3(1., .35, .06); instance uniform float staerk = 1.;
varying vec3 q;
void vertex() { q = VERTEX; vec3 w = (MODEL_MATRIX * vec4(VERTEX.x, 0., VERTEX.z, 1.)).xyz; w.y = hgt(w.xz) + VERTEX.y * 2.6 - .1; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.)).xyz; }
void fragment() { float n = n3(vec3(atan(q.x, q.z) * 40., q.y * 3. - TIME * 5., 1.)); ALBEDO = mix(ton * 2., vec3(3.5, 2.2, .9), smoothstep(.5, 0., q.y)) * smoothstep(1., .1, q.y + n * .5) * staerk; }
