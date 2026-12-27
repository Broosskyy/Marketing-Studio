shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, fog_disabled, shadows_disabled;
#include "common.gdshaderinc"
uniform vec3 c = vec3(1., 0., 0.); instance uniform float a = 1.;
varying float h; varying vec3 w;
void vertex() { h = VERTEX.z / 70. + .5; w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() { ALBEDO = c * 5. * a * (1. - h) * (.35 + .9 * n3(w * .8 + TIME)); }
