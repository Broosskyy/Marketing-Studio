shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, fog_disabled, shadows_disabled;
#include "common.gdshaderinc"
varying flat vec4 q; varying float h; varying vec3 w;
void vertex() { q = INSTANCE_CUSTOM; h = VERTEX.z / 70. + .5; w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() { ALBEDO = q.rgb * 5. * q.a * (1. - h) * (.35 + .9 * n3(w * .8 + TIME)); }
