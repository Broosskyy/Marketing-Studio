shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
#include "common.gdshaderinc"
uniform vec3 c = vec3(1.);
varying vec3 q;
void vertex() { q = VERTEX; float h = clamp((VERTEX.y + 1.3) / 2.6, 0., 1.); VERTEX.xz *= 1. - .35 * h; VERTEX += NORMAL * (n3(vec3(q.xz * 3., q.y * 2.5 - TIME * 7.)) - .3) * .3 * (.4 + h); VERTEX.y += h * .35; }
void fragment() { float f = 1. - abs(dot(NORMAL, VIEW)), n = n3(vec3(q.xz * 5., q.y * 3. - TIME * 9.)); ALBEDO = (c * 1.3 + vec3(.25)) * pow(max(f, 0.), 1.6) * smoothstep(.2, .75, n + f * .35) * (.7 + .5 * beatk(beat)); }
