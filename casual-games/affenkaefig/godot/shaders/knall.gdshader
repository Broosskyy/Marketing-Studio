shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
#include "common.gdshaderinc"
uniform vec3 c = vec3(1.); instance uniform float k = 0.; instance uniform vec3 ton = vec3(1., .6, .2);
varying vec3 q;
void vertex() { q = VERTEX; VERTEX *= .85 + .3 * n3(VERTEX * 3. + k * 2.); }
void fragment() { float n = n3(q * 4. + k * 3.) * .6 + n3(q * 9. - k * 4.) * .4, f = pow(clamp(dot(NORMAL, VIEW), 0., 1.), .7), a = smoothstep(k * 1.1 - .15, k * 1.1 + .1, n) * f; ALBEDO = mix(ton * ton * 3., vec3(2., 1.5, .8), pow(max(1. - k, 0.), 5.)) * a * (1. - k) * .55; }
