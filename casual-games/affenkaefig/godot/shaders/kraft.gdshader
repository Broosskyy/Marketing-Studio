shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
#include "common.gdshaderinc"
uniform vec3 c = vec3(1.);
varying vec3 q;
void vertex() { q = VERTEX; }
void fragment() { float f = clamp(dot(NORMAL, VIEW), 0., 1.), n = n3(q * 5. + vec3(0., TIME * 6., 0.)); ALBEDO = c * (1.2 * pow(max(1. - f, 0.), 1.5) + n * .8) + vec3(3.) * pow(max(f, 0.), 6.) + c * pow(max(f, 0.), 2.); }
