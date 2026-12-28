shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
#include "common.gdshaderinc"
varying flat vec4 q; varying float h; varying vec3 w;
void vertex() { q = INSTANCE_CUSTOM; h = VERTEX.y / 26.; w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() { float e = pow(abs(dot(NORMAL, VIEW)), 2.6); ALBEDO = q.rgb * 1.7 * q.a * e * (pow(max(1. - h, 0.), 1.5) + .9 * exp(-h * 14.)) * (.45 + 1.1 * n3(w * .45 + vec3(TIME * .5, 0., TIME * .3))); }
